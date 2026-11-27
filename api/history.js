// Vercel function (WRAPPED): reads one page of a wallet's 2026 transactions from Helius and returns a compact,
// read-only summary per transaction: SOL change, token changes, SOL sent out, network fee.
// Needs the env var HELIUS_API_KEY (free key from dashboard.helius.dev).
// It only ever takes a public address. It never takes, stores or forwards a private key.
const ADDR = /^[1-9A-HJ-NP-Za-km-z]{32,44}$/;
const SIG = /^[1-9A-HJ-NP-Za-km-z]{60,100}$/;
const PTOK = /^\d{1,12}:\d{1,6}$/;
const WSOL = "So11111111111111111111111111111111111111112";

// full jsonParsed transaction (getTransactionsForAddress / getTransaction) -> compact row
function fromRpc(e, w) {
  const tx = e && e.transaction, m = e && e.meta;
  if (!tx || !m || !tx.message) return null;
  const ak = tx.message.accountKeys || [];
  const keys = ak.map(k => (typeof k === "string" ? k : k.pubkey));
  if (keys.length < (m.preBalances || []).length && m.loadedAddresses) keys.push(...(m.loadedAddresses.writable || []), ...(m.loadedAddresses.readonly || []));
  const i = keys.indexOf(w);
  if (i < 0) return null;
  const signer = !!(ak[i] && ak[i].signer);
  let d = (m.postBalances[i] || 0) - (m.preBalances[i] || 0);
  const k = {}, tokAcc = new Set();
  const add = (list, s) => {
    for (const x of list || []) {
      tokAcc.add(keys[x.accountIndex]);
      if (x.owner !== w || !x.uiTokenAmount) continue;
      const raw = Number(x.uiTokenAmount.amount || 0) * s;
      if (x.mint === WSOL) d += raw;
      else k[x.mint] = (k[x.mint] || 0) + raw / Math.pow(10, x.uiTokenAmount.decimals || 0);
    }
  };
  add(m.postTokenBalances, 1); add(m.preTokenBalances, -1);
  for (const x in k) if (Math.abs(k[x]) < 1e-12) delete k[x];
  const o = [];
  const scan = ix => {
    if (!ix || ix.program !== "system" || !ix.parsed || !/^transfer/.test(ix.parsed.type || "")) return;
    const p = ix.parsed.info || {};
    if (p.source === w && p.destination !== w && !tokAcc.has(p.destination)) o.push([p.destination, Number(p.lamports) || 0]);
  };
  (tx.message.instructions || []).forEach(scan);
  (m.innerInstructions || []).forEach(g => (g.instructions || []).forEach(scan));
  const sigs = tx.signatures || [];
  return { s: sigs[0], t: e.blockTime || 0, e: m.err ? 1 : 0, f: keys[0] === w ? (m.fee || 0) : 0, n: sigs.length || 1, d, k, o, g: signer ? 1 : 0 };
}

// Helius enhanced transaction -> the same compact row (fallback when getTransactionsForAddress is not on the plan)
function fromEnh(t, w) {
  let d = 0;
  const k = {}, tokAcc = new Set();
  for (const a of t.accountData || []) {
    if (a.account === w) d += a.nativeBalanceChange || 0;
    for (const b of a.tokenBalanceChanges || []) {
      tokAcc.add(b.tokenAccount);
      if (b.userAccount !== w) continue;
      const r = b.rawTokenAmount || {}, raw = Number(r.tokenAmount || 0);
      if (b.mint === WSOL) d += raw;
      else k[b.mint] = (k[b.mint] || 0) + raw / Math.pow(10, r.decimals || 0);
    }
  }
  for (const x of t.tokenTransfers || []) { tokAcc.add(x.fromTokenAccount); tokAcc.add(x.toTokenAccount); }
  const o = (t.nativeTransfers || []).filter(x => x.fromUserAccount === w && x.toUserAccount !== w && !tokAcc.has(x.toUserAccount)).map(x => [x.toUserAccount, Number(x.amount) || 0]);
  const payer = t.feePayer === w;
  return { s: t.signature, t: t.timestamp || 0, e: t.transactionError ? 1 : 0, f: payer ? (t.fee || 0) : 0, n: 1, d, k, o, g: payer ? 1 : 0 };
}

async function call(url, opt, ms) {
  const c = new AbortController(), timer = setTimeout(() => c.abort(), ms);
  try { return await fetch(url, Object.assign({ signal: c.signal, headers: { accept: "application/json", "content-type": "application/json" } }, opt)); }
  finally { clearTimeout(timer); }
}

module.exports = async (req, res) => {
  res.setHeader("content-type", "application/json; charset=utf-8");
  const rpcKey = ((process.env.RPC_URL || "").match(/api-key=([A-Za-z0-9-]+)/) || [])[1];
  const key = (process.env.HELIUS_API_KEY || rpcKey || "").trim();
  const q = req.query || {};
  if (q.ping !== undefined) {
    res.setHeader("cache-control", "no-store");
    res.status(200).json({ ok: true, helius: !!key });
    return;
  }
  const address = String(q.address || ""), cursor = String(q.cursor || ""), mode = q.mode === "enh" ? "enh" : "gtfa";
  const since = Math.max(0, parseInt(q.since, 10) || 0), until = Math.max(0, parseInt(q.until, 10) || 0);
  if (!ADDR.test(address)) { res.status(400).json({ error: "bad address" }); return; }
  if (!key) { res.status(503).json({ error: "no-key" }); return; }
  const cache = cursor ? "s-maxage=86400, stale-while-revalidate=604800" : "s-maxage=300, stale-while-revalidate=600";

  try {
    if (mode === "gtfa") {
      if (cursor && !PTOK.test(cursor)) { res.status(400).json({ error: "bad cursor" }); return; }
      let j = null;
      for (const ver of [1, 0]) {
        const opts = { transactionDetails: "full", sortOrder: "desc", limit: 1000, encoding: "jsonParsed", maxSupportedTransactionVersion: ver, filters: { blockTime: Object.assign({ gte: since }, until ? { lt: until } : {}) } };
        if (cursor) opts.paginationToken = cursor;
        const r = await call(`https://mainnet.helius-rpc.com/?api-key=${encodeURIComponent(key)}`, { method: "POST", body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "getTransactionsForAddress", params: [address, opts] }) }, 55000);
        if (r.status === 401 || r.status === 403) { res.status(409).json({ error: "gtfa-unavailable", status: r.status }); return; }
        if (r.status === 429) { res.status(429).json({ error: "rate" }); return; }
        if (!r.ok) { res.status(409).json({ error: "gtfa-unavailable", status: r.status }); return; }
        j = await r.json();
        if (j && j.error && /version/i.test(j.error.message || "") && ver === 1) continue;
        break;
      }
      if (!j || j.error || !j.result) { res.status(409).json({ error: "gtfa-unavailable", msg: j && j.error && j.error.message }); return; }
      const txs = (j.result.data || []).map(e => fromRpc(e, address)).filter(Boolean);
      res.setHeader("cache-control", cache);
      res.status(200).json({ src: "gtfa", txs, next: j.result.paginationToken || null });
      return;
    }

    if (cursor && !SIG.test(cursor)) { res.status(400).json({ error: "bad cursor" }); return; }
    const qs = new URLSearchParams({ "api-key": key, limit: "100" });
    if (since) qs.set("gte-time", String(since));
    if (until) qs.set("lt-time", String(until));
    if (cursor) qs.set("before-signature", cursor);
    let r = null;
    for (const host of ["https://api-mainnet.helius-rpc.com", "https://api.helius.xyz"]) {
      try { r = await call(`${host}/v0/addresses/${address}/transactions?${qs}`, {}, 25000); } catch (e) { r = null; continue; }
      if (r.ok || r.status === 429 || r.status === 401 || r.status === 403) break;
    }
    if (!r) { res.status(504).json({ error: "upstream" }); return; }
    if (r.status === 401 || r.status === 403) { res.status(502).json({ error: "helius-auth" }); return; }
    if (r.status === 429) { res.status(429).json({ error: "rate" }); return; }
    if (!r.ok) { res.status(502).json({ error: "upstream", status: r.status }); return; }
    const arr = await r.json();
    if (!Array.isArray(arr)) { res.status(502).json({ error: "upstream" }); return; }
    const txs = arr.map(t => fromEnh(t, address));
    res.setHeader("cache-control", cache);
    res.status(200).json({ src: "enh", txs, next: arr.length >= 100 ? arr[arr.length - 1].signature : null });
  } catch (e) {
    res.status(504).json({ error: "upstream" });
  }
};

module.exports.fromRpc = fromRpc;
module.exports.fromEnh = fromEnh;

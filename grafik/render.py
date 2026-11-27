#!/usr/bin/env python3
"""WRAPPED graphics. Uses the built site's own cards, fonts and colours.
python3 grafik/render.py   -> grafik/out/pfp.png (2000²), banner.png (3000×1000), launch.png (3200×1800), og.png (1200×630), fav.png (180²)
"""
import os, subprocess, sys, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(os.path.dirname(HERE), "site"); OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

ART = r"""
() => {
  document.body.innerHTML = ""; document.body.style.background = "#555";
  const css = document.createElement("style");
  css.textContent = `
  .art{position:relative;overflow:hidden;margin:0 0 40px;background:var(--bg);color:var(--ink);font-family:var(--sans)}
  .art .story{position:absolute}
  .art .nomark .s-top svg{display:none}
  .hl{font-family:var(--head);font-weight:600;letter-spacing:-.04em;line-height:.98}
  .hl em{font-style:normal;color:var(--accent)}
  .wm{font-family:var(--head);font-weight:600;letter-spacing:.12em}
  .mono{font-family:var(--mono)}
  .live{display:inline-flex;align-items:center;gap:12px;font-family:var(--mono);text-transform:uppercase;letter-spacing:.08em;color:var(--ink-2)}
  .live::before{content:"";width:.6em;height:.6em;border-radius:50%;background:var(--up);box-shadow:0 0 0 .3em color-mix(in srgb,var(--up) 22%,transparent)}`;
  document.head.appendChild(css);
  const mk = (id, w, h, bg) => { const d = document.createElement("div"); d.className = "art"; d.id = id; d.style.width = w + "px"; d.style.height = h + "px"; if (bg) d.style.background = bg; document.body.appendChild(d); return d; };
  const put = (host, i, x, y, w, cls = "", extra = "") => { const c = card(DEMO, i, false); host.insertAdjacentHTML("beforeend", `<div class="story ${cls} t-${c.tone}" style="left:${x}px;top:${y}px;width:${w}px;border-radius:${Math.round(w * .06)}px;${extra}">${c.html}</div>`); };

  /* pixel pfp: the card mark as pixel art, with a second card behind it (the deck) */
  const pix = (cell, bg) => {
    const A = "#2B36F0", P = "#F1ECE2", I = "#100E0B", D = "#8F94EC";
    const r = []; const box = (x0, y0, w, h, c) => { for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++){ const corner = (x === x0 || x === x0 + w - 1) && (y === y0 || y === y0 + h - 1); if (!corner) r.push([x, y, c]); } };
    box(3, 1, 12, 20, I);                 // back card
    box(0, 0, 12, 20, P);                 // front card
    [[2, 2, A], [3, 2, A], [5, 2, D], [6, 2, D], [8, 2, D], [9, 2, D]].forEach(p => r.push(p));   // story segments
    [[2, 11, 6], [5, 7, 10], [8, 13, 4]].forEach(([x, y, h]) => { for (let k = 0; k < h; k++){ r.push([x, y + k, A]); r.push([x + 1, y + k, A]); } });  // bars
    const W = 15 * cell, H = 21 * cell;
    return { W, H, svg: `<svg width="${W}" height="${H}" viewBox="0 0 15 21" shape-rendering="crispEdges">${r.map(([x, y, c]) => `<rect x="${x}" y="${y}" width="1.02" height="1.02" fill="${c}"/>`).join("")}</svg>` };
  };
  const pfp = mk("pfp", 1000, 1000, "#2B36F0"); { const p = pix(30); pfp.innerHTML = `<div style="position:absolute;left:${(1000 - p.W) / 2}px;top:${(1000 - p.H) / 2}px">${p.svg}</div>`; }
  const fav = mk("fav", 180, 180, "#2B36F0"); { const p = pix(7); fav.innerHTML = `<div style="position:absolute;left:${(180 - p.W) / 2}px;top:${(180 - p.H) / 2}px">${p.svg}</div>`; }

  /* banner: headline top-left, the deck on the right. Bottom-left stays empty (X puts the pfp there). No logo mark. */
  const bn = mk("banner", 1500, 500);
  bn.innerHTML = `<div class="wm" style="position:absolute;left:84px;top:62px;font-size:22px">WRAPPED</div>
    <div class="hl" style="position:absolute;left:84px;top:108px;width:620px;font-size:56px">Your year in <em>the trenches.</em></div>
    <div class="mono" style="position:absolute;left:86px;top:252px;font-size:16px;color:var(--ink-3)">Paste a wallet. Get your 2026 as story cards.</div>`;
  [[3, 780], [4, 945], [7, 1110], [9, 1275]].forEach(([i, x], k) => put(bn, i, x, 58 + (k % 2) * 26, 150, "nomark"));

  /* launch image: status always Live */
  const BRAND = `<svg width="44" height="44" viewBox="0 0 24 24" fill="none"><rect x="4" y="1.5" width="16" height="21" rx="3.5" fill="#2B36F0"/><path d="M7 5h2.6" stroke="#F1ECE2" stroke-width="1.6" stroke-linecap="round"/><path d="M11.2 5h1.6M14.4 5h2.6" stroke="#F1ECE2" stroke-width="1.6" stroke-linecap="round" opacity=".45"/><rect x="7" y="12.5" width="2.6" height="6.5" rx=".6" fill="#F1ECE2"/><rect x="10.7" y="9" width="2.6" height="10" rx=".6" fill="#F1ECE2"/><rect x="14.4" y="15" width="2.6" height="4" rx=".6" fill="#F1ECE2"/></svg>`;
  const stack = (host, i, x, y, w) => {
    const t1 = card(DEMO, (i + 1) % 10, false).tone, t2 = card(DEMO, (i + 2) % 10, false).tone, h = w * 16 / 9, r = Math.round(w * .065);
    host.insertAdjacentHTML("beforeend", `<div class="story t-${t2}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:${r}px;transform:translateX(${w * .15}px) scale(.9)"></div><div class="story t-${t1}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:${r}px;transform:translateX(${w * .08}px) scale(.95)"></div>`);
    put(host, i, x, y, w);
  };
  const ln = mk("launch", 1600, 900);
  ln.innerHTML = `<div style="position:absolute;left:96px;top:90px;display:flex;align-items:center;gap:14px">${BRAND}<div class="wm" style="font-size:30px">WRAPPED</div></div>
    <div class="hl" style="position:absolute;left:96px;top:232px;width:860px;font-size:94px">Your year in<br><em>the trenches.</em></div>
    <div style="position:absolute;left:98px;top:490px;width:660px;font-size:26px;line-height:1.45;color:var(--ink-2)">Paste any Solana wallet. Get your 2026 as ten story cards: PnL, fees, best and worst trade, rugs survived.</div>
    <div class="live" style="position:absolute;left:98px;bottom:92px;font-size:20px">Live · $WRAPPED on Raydium LaunchLab</div>`;
  stack(ln, 3, 1050, 96, 400);

  /* og: link preview */
  const og = mk("og", 1200, 630);
  og.innerHTML = `<div style="position:absolute;left:72px;top:64px;display:flex;align-items:center;gap:12px">${BRAND.replace(/44/g, "34")}<div class="wm" style="font-size:24px">WRAPPED</div></div>
    <div class="hl" style="position:absolute;left:72px;top:160px;width:600px;font-size:76px">Your year in <em>the trenches.</em></div>
    <div class="mono" style="position:absolute;left:74px;bottom:72px;font-size:18px;color:var(--ink-3)">${DOMAIN || "Public address only. No keys, ever."}</div>`;
  stack(og, 3, 800, 60, 286);
}
"""

def main():
    domain = sys.argv[1] if len(sys.argv) > 1 else ""
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8766"], cwd=SITE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
            for name, scale in (("pfp", 2), ("banner", 2), ("launch", 2), ("og", 1), ("fav", 1)):
                pg = b.new_page(viewport={"width": 1700, "height": 1100}, device_scale_factor=scale)
                pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith("http://localhost:8766") else r.abort())
                pg.goto("http://localhost:8766/index.html"); pg.wait_for_timeout(900)
                pg.evaluate("d => { window.DOMAIN = d; clearTimeout(stage && stage.t); }", domain)
                pg.evaluate(ART); pg.wait_for_timeout(500)
                pg.locator("#" + name).screenshot(path=os.path.join(OUT, name + ".png")); pg.close()
                print("saved", name)
            b.close()
    finally:
        srv.terminate()

if __name__ == "__main__":
    main()

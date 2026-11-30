#!/usr/bin/env python3
"""WRAPPED launch video, 1920x1080, 30 fps. Draws every frame with the site's own cards and fonts."""
import os, subprocess, sys, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(os.path.dirname(HERE), "site")
FPS, W, H = 30, 1920, 1080
SCENES = [("s1", 3.0), ("s2", 3.6), ("s3", 9.4), ("s4", 3.4)]

SETUP = r"""
() => {
  clearTimeout(stage.t); clearTimeout(viewer.t);
  document.body.innerHTML = ""; document.body.style.cssText = "margin:0;overflow:hidden;background:var(--bg)";
  const css = document.createElement("style");
  css.textContent = `
  #v{position:relative;width:1920px;height:1080px;overflow:hidden;background:var(--bg);color:var(--ink);font-family:var(--sans)}
  .L{position:absolute;will-change:transform,opacity}
  .hl{font-family:var(--head);font-weight:600;letter-spacing:-.04em;line-height:.98}
  .hl em{font-style:normal;color:var(--accent)}
  .mo{font-family:var(--mono)}
  .wm{font-family:var(--head);font-weight:600;letter-spacing:.12em;display:flex;align-items:center;gap:16px}
  .box{display:flex;gap:12px;padding:10px;border:1.5px solid var(--line-2);border-radius:18px;background:var(--panel);width:820px}
  .box .in{flex:1;height:72px;display:flex;align-items:center;padding:0 18px;font-family:var(--mono);font-size:20px;color:var(--ink);white-space:nowrap;overflow:hidden}
  .box .in.ph{color:var(--ink-3)}
  .box .go{height:72px;padding:0 30px;border-radius:12px;background:var(--accent);color:#fff;font-weight:600;font-size:24px;display:flex;align-items:center}
  .caret{display:inline-block;width:2px;height:30px;background:var(--ink);margin-left:2px}
  .pb{width:820px;padding:20px 22px;border:1px solid var(--line);border-radius:16px;background:var(--panel)}
  .pb .t{display:flex;justify-content:space-between;font-size:22px;color:var(--ink-2)}
  .pb .t b{color:var(--ink);font-weight:500}
  .pb .bar{height:8px;margin-top:14px;border-radius:6px;background:var(--line);overflow:hidden}
  .pb .bar i{display:block;height:100%;background:var(--accent)}
  .live{display:inline-flex;align-items:center;gap:14px;font-family:var(--mono);text-transform:uppercase;letter-spacing:.08em;color:var(--ink-2)}
  .live::before{content:"";width:.6em;height:.6em;border-radius:50%;background:var(--up);box-shadow:0 0 0 .3em color-mix(in srgb,var(--up) 22%,transparent)}
  .sf{display:flex;align-items:center;gap:12px;font-size:22px;color:var(--ink-3)}
  .sf b{color:var(--ink-2);font-weight:500}`;
  document.head.appendChild(css);
  const v = document.createElement("div"); v.id = "v"; document.body.appendChild(v);
  window.BRAND = s => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none"><rect x="4" y="1.5" width="16" height="21" rx="3.5" fill="#2B36F0"/><path d="M7 5h2.6" stroke="#F1ECE2" stroke-width="1.6" stroke-linecap="round"/><path d="M11.2 5h1.6M14.4 5h2.6" stroke="#F1ECE2" stroke-width="1.6" stroke-linecap="round" opacity=".45"/><rect x="7" y="12.5" width="2.6" height="6.5" rx=".6" fill="#F1ECE2"/><rect x="10.7" y="9" width="2.6" height="10" rx=".6" fill="#F1ECE2"/><rect x="14.4" y="15" width="2.6" height="4" rx=".6" fill="#F1ECE2"/></svg>`;
  window.E = t => 1 - Math.pow(1 - Math.max(0, Math.min(1, t)), 3);
  window.seg = (t, a, b) => E((t - a) / (b - a));
  window.set = (el, o, dy = 0, dx = 0, s = 1) => { el.style.opacity = o; el.style.transform = `translate(${dx}px,${dy}px) scale(${s})`; };
  window.SC = {};
  /* scene 1: the hook */
  SC.s1 = () => {
    v.innerHTML = `<div class="L mo" id="k" style="left:0;right:0;top:300px;text-align:center;font-size:30px;letter-spacing:.1em;text-transform:uppercase;color:var(--ink-3)">Memecoin market cap in 2026</div>
      <div class="L hl" id="n" style="left:0;right:0;top:360px;text-align:center;font-size:270px;color:var(--down)">−0.0%</div>
      <div class="L hl" id="q" style="left:0;right:0;top:690px;text-align:center;font-size:84px">How did you do?</div>`;
    return t => {
      const o = t > 2.65 ? 1 - seg(t, 2.65, 3.0) : 1;
      set($("k"), seg(t, 0, .4) * o, 20 * (1 - seg(t, 0, .4)));
      set($("n"), seg(t, .25, .6) * o, 30 * (1 - seg(t, .25, .6)));
      $("n").textContent = "−" + (48.4 * seg(t, .3, 1.5)).toFixed(1) + "%";
      set($("q"), seg(t, 1.55, 2.0) * o, 26 * (1 - seg(t, 1.55, 2.0)));
    };
  };
  /* scene 2: paste a wallet */
  SC.s2 = () => {
    const addr = "7Fq2Vb9kRrTzW3mXnQpLs8dYcHjE4uAoKiNg5tBvkP9w";
    v.innerHTML = `<div class="L wm" id="w" style="left:200px;top:150px;font-size:34px">${BRAND(52)}WRAPPED</div>
      <div class="L hl" id="h" style="left:200px;top:260px;font-size:120px">Your year in<br><em>the trenches.</em></div>
      <div class="L box" id="b" style="left:200px;top:560px"><div class="in ph" id="in">Paste a public Solana wallet address</div><div class="go" id="go">Wrap my 2026</div></div>
      <div class="L pb" id="p" style="left:200px;top:680px"><div class="t"><b id="pt">Reading your 2026…</b><span class="mo" id="pc">0 transactions</span></div><div class="bar"><i id="pi" style="width:0"></i></div></div>
      <div class="L sf" id="s" style="left:204px;top:830px;width:900px"><svg width="26" height="26" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"><path d="M8 1.6 2.8 3.7v4c0 3.1 2.2 5.6 5.2 6.7 3-1.1 5.2-3.6 5.2-6.7v-4z"/><path d="m5.7 8 1.6 1.6 3-3.1" stroke-linecap="round"/></svg><span><b>Public address only.</b> No keys, no wallet connect, nothing to sign.</span></div>`;
    const r = document.createElement("div"); r.className = "L"; r.style.cssText = "left:1180px;top:110px;width:480px"; v.appendChild(r);
    const c = card(DEMO, 0, false); r.innerHTML = `<div class="story t-${c.tone}" style="width:480px;border-radius:30px">${c.html}</div>`;
    return t => {
      set($("w"), seg(t, 0, .35), 16 * (1 - seg(t, 0, .35)));
      set($("h"), seg(t, .1, .5), 30 * (1 - seg(t, .1, .5)));
      set($("b"), seg(t, .35, .7), 24 * (1 - seg(t, .35, .7)));
      set($("s"), seg(t, .5, .85));
      const k = Math.floor(addr.length * seg(t, .8, 1.7));
      const inp = $("in");
      if (k > 0){ inp.className = "in"; inp.innerHTML = addr.slice(0, k) + (t < 1.9 ? '<span class="caret"></span>' : ""); }
      $("go").style.background = t > 1.85 && t < 2.0 ? "var(--accent-hi)" : "var(--accent)";
      $("go").style.transform = t > 1.85 && t < 2.0 ? "scale(.96)" : "none";
      set($("p"), seg(t, 1.95, 2.15), 14 * (1 - seg(t, 1.95, 2.15)));
      const f = seg(t, 2.05, 3.3); $("pi").style.width = (f * 100).toFixed(1) + "%"; $("pc").textContent = Math.round(f * 12840).toLocaleString("en-US") + " transactions";
      if (f >= .99) $("pt").textContent = "Your deck is ready";
      set(r, seg(t, 3.05, 3.45), 0, 120 * (1 - seg(t, 3.05, 3.45)));
    };
  };
  /* scene 3: the deck flips like a story */
  SC.s3 = () => {
    v.innerHTML = `<div class="L mo" id="lb" style="left:200px;top:300px;font-size:26px;letter-spacing:.1em;text-transform:uppercase;color:var(--ink-3)">Your deck · 10 cards</div>
      <div class="L hl" id="nm" style="left:200px;top:350px;width:820px;font-size:110px"></div>
      <div class="L mo" id="ix" style="left:204px;top:600px;font-size:30px;color:var(--accent)"></div>
      <div class="L" id="ln" style="left:204px;top:680px;font-size:30px;line-height:1.4;color:var(--ink-2);width:760px">Counted from your own on-chain trades. Download as 9:16 or 1:1 and post it.</div>
      <div class="L" id="st" style="left:1180px;top:110px;width:480px;height:853px"></div>`;
    const st = $("st"), D = 9.4 / 10;
    st.innerHTML = `<div class="story ghost" id="g2" style="position:absolute;inset:0;border-radius:30px;transform:translateX(70px) scale(.9)"></div><div class="story ghost" id="g1" style="position:absolute;inset:0;border-radius:30px;transform:translateX(38px) scale(.95)"></div><div id="fr" style="position:absolute;inset:0"></div>`;
    let shown = -1;
    return t => {
      const i = Math.min(9, Math.floor(t / D)), lt = t - i * D;
      if (i !== shown){
        shown = i;
        const c = card(DEMO, i, true);
        $("fr").innerHTML = `<div class="story t-${c.tone}" style="width:480px;border-radius:30px;--dur:${Math.round(D * 1000)}ms">${c.html}</div>`;
        $("g1").className = "story ghost t-" + card(DEMO, (i + 1) % 10, false).tone; $("g2").className = "story ghost t-" + card(DEMO, (i + 2) % 10, false).tone;
        $("nm").textContent = CARDS[i][0]; $("ix").textContent = String(i + 1).padStart(2, "0") + " / 10";
        const a = $("fr").querySelector(".s-seg i.on"); if (a) a.style.setProperty("animation", "none");
      }
      const on = $("fr").querySelector(".s-seg i.on"); if (on) on.style.background = `linear-gradient(90deg,var(--s-ink) ${(lt / D * 100).toFixed(1)}%,var(--s-line) 0)`;
      set($("fr"), seg(lt, 0, .16), 0, i ? 60 * (1 - seg(lt, 0, .16)) : 0);
      set($("nm"), seg(lt, 0, .18), i ? 18 * (1 - seg(lt, 0, .18)) : 0);
      set($("lb"), seg(t, 0, .3)); set($("ix"), 1); set($("ln"), seg(t, .2, .6));
      if (t > 9.1){ const o = 1 - seg(t, 9.1, 9.4); [$("lb"), $("nm"), $("ix"), $("ln"), st].forEach(e => e.style.opacity = Math.min(+e.style.opacity || 1, o)); }
    };
  };
  /* scene 4: end card, always Live */
  SC.s4 = () => {
    v.innerHTML = `<div class="L wm" id="w" style="left:0;right:0;top:170px;justify-content:center;font-size:46px">${BRAND(72)}WRAPPED</div>
      <div class="L hl" id="h" style="left:0;right:0;top:300px;text-align:center;font-size:128px">Your year in<br><em>the trenches.</em></div>
      <div class="L" id="sub" style="left:0;right:0;top:620px;text-align:center;font-size:36px;color:var(--ink-2)">Paste any Solana wallet. Get your 2026 as story cards.</div>
      <div class="L" id="lv" style="left:0;right:0;top:740px;text-align:center"><span class="live" style="font-size:28px">Live · $WRAPPED on pump.fun</span></div>`;
    return t => {
      set($("w"), seg(t, 0, .4), 20 * (1 - seg(t, 0, .4)));
      set($("h"), seg(t, .15, .6), 30 * (1 - seg(t, .15, .6)));
      set($("sub"), seg(t, .45, .85), 20 * (1 - seg(t, .45, .85)));
      set($("lv"), seg(t, .75, 1.1));
    };
  };
}
"""

def main():
    os.makedirs(os.path.join(HERE, "parts"), exist_ok=True)
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8768"], cwd=SITE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    only = sys.argv[1:]  # e.g. "frames" to only draw check frames
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
            pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith("http://localhost:8768") else r.abort())
            pg.goto("http://localhost:8768/index.html"); pg.wait_for_timeout(1200)
            pg.evaluate(SETUP)
            for name, dur in SCENES:
                if only and only[0] != "frames" and name not in only: continue
                pg.evaluate(f"() => {{ window.R = SC.{name}(); }}")
                if only and only[0] == "frames":
                    for t in ([1.6, 2.5] if name == "s1" else [2.6, 3.5] if name == "s2" else [0.5, 3.4, 4.3] if name == "s3" else [2.5]):
                        pg.evaluate(f"() => R({t})"); pg.wait_for_timeout(60)
                        pg.screenshot(path=os.path.join(HERE, f"check-{name}-{t}.jpg"), type="jpeg", quality=85)
                    continue
                tmp, out = os.path.join(HERE, "parts", f"{name}.tmp.mp4"), os.path.join(HERE, "parts", f"{name}.mp4")
                ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
                n = round(dur * FPS)
                for f in range(n):
                    pg.evaluate(f"() => R({f / FPS})")
                    ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
                ff.stdin.close()
                if ff.wait() == 0: os.replace(tmp, out); print("scene", name, n, "frames")
                else: sys.exit("ffmpeg failed on " + name)
            b.close()
    finally:
        srv.terminate()
    if only and only[0] == "frames": return
    lst = os.path.join(HERE, "parts", "list.txt")
    open(lst, "w").write("".join(f"file '{n}.mp4'\n" for n, _ in SCENES))
    out = os.path.join(HERE, "wrapped-launch.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", out], check=True)
    print("video", out)

if __name__ == "__main__":
    main()

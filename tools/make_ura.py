import sys, json, html, base64
from playwright.sync_api import sync_playwright

data = json.load(open(sys.argv[1], encoding="utf-8"))
outdir = sys.argv[2]

import os
_B64 = base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "oni_640.png"), "rb").read()).decode()
MASK = '<img src="data:image/png;base64,' + _B64 + '" style="width:{w}px;height:{w}px;border-radius:50%;border:6px solid #e2b53e;box-shadow:0 0 60px rgba(226,181,62,.35)">'

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#060607;color:#fff;font-family:'Noto Sans CJK JP',sans-serif;position:relative;overflow:hidden}
.bg{position:absolute;inset:0;background:
 radial-gradient(800px 600px at 80% 0%,rgba(217,169,46,.20),transparent 62%),
 radial-gradient(700px 600px at 0% 100%,rgba(217,169,46,.10),transparent 60%),#060607}
.scan{position:absolute;inset:0;opacity:.10;background:repeating-linear-gradient(0deg,#fff 0 1px,transparent 1px 5px)}
.wrap{position:absolute;inset:0;padding:72px;display:flex;flex-direction:column}
.brand{display:flex;align-items:center;gap:14px;font-weight:900;letter-spacing:.14em;font-size:32px}
.dot{width:20px;height:20px;border-radius:50%;background:#e2b53e;box-shadow:0 0 18px #e2b53e}
.tag{margin-left:auto;font-size:24px;color:#999;font-weight:700;letter-spacing:.1em}
.kicker{font-size:32px;font-weight:900;color:#e2b53e;letter-spacing:.14em}
h1{font-size:94px;line-height:1.25;font-weight:900;margin-top:18px}
h2{font-size:70px;line-height:1.28;font-weight:900;margin:10px 0 34px}
.sub{font-size:38px;color:#cfcfcf;line-height:1.6;margin-top:30px}
.lab{display:inline-block;font-size:28px;font-weight:900;letter-spacing:.2em;padding:6px 18px;margin-bottom:18px}
.omote .lab{background:#fff;color:#000}
.ura .lab{background:#e61e28;color:#fff}
.omote{margin-bottom:34px}
.omote p{font-size:35px;line-height:1.55;color:#e6e6e6;padding-left:34px;position:relative;margin-bottom:12px}
.omote p:before{content:"";position:absolute;left:0;top:21px;width:14px;height:14px;background:#888}
.ura{background:rgba(230,30,40,.10);border:2px solid #e61e28;padding:30px 34px}
.ura div.t{font-size:40px;line-height:1.6;font-weight:700}
.note{font-size:24px;color:#8c8c8c;margin-top:16px}
.chk{font-size:42px;line-height:1.5;font-weight:700;padding:28px 0 28px 84px;position:relative;border-bottom:1px solid #333}
.chk:before{content:"";position:absolute;left:0;top:34px;width:48px;height:48px;border:4px solid #e2b53e}
.src{font-size:30px;color:#aaa;line-height:1.8}
.rule{height:6px;background:#e2b53e;width:130px;margin:34px 0}
.pbox{background:rgba(226,181,62,.07);border:2px solid #e2b53e;padding:28px 36px;position:relative;margin-top:6px}
.pbox .cp{position:absolute;right:0;top:-44px;background:#e2b53e;color:#000;font-size:24px;font-weight:900;letter-spacing:.12em;padding:6px 18px}
.pbox .p{font-size:31px;line-height:1.56;font-weight:500;white-space:pre-wrap;color:#fff}
.spacer{flex:1}
.foot{display:flex;justify-content:space-between;font-size:27px;color:#aaa;font-weight:700}
.foot span:last-child{color:#fff}
"""

def br(s): return html.escape(s).replace("\n", "<br>")

def page(body, w=1080, h=1350):
    return f'<html><head><meta charset="utf-8"><style>{CSS}body{{width:{w}px;height:{h}px}}</style></head><body><div class="bg"></div><div class="scan"></div>{body}</body></html>'

def slide(s, i, n):
    top = f'<div class="brand"><div class="dot"></div>{html.escape(data["brand"])}<span class="tag">{html.escape(data["tag"])}</span></div>'
    last = i == n
    foot = f'<div class="foot"><span>{i}/{n}</span><span>{"保存して、また来い" if last else "スワイプして裏を見る →"}</span></div>'
    t = s["type"]
    if t == "cover":
        body = f'<div style="display:flex;justify-content:center;margin:0 0 20px">{MASK.format(w=460)}</div><div class="kicker">{br(s["kicker"])}</div><h1>{br(s["title"])}</h1><div class="sub">{br(s["sub"])}</div><div class="spacer"></div>'
    elif t == "news":
        facts = "".join(f"<p>{br(x)}</p>" for x in s["facts"])
        note = f'<div class="note">{br(s["note"])}</div>' if s.get("note") else ""
        body = f'<div class="kicker" style="margin-top:56px">{html.escape(s.get("kicker", "FILE " + s["no"]))}</div><h2>{br(s["title"])}</h2><div class="omote"><span class="lab">表</span>{facts}{note}</div><div class="ura"><span class="lab">裏</span><div class="t">{br(s["ura"])}</div></div><div class="spacer"></div>'
    elif t == "prompt":
        note = f'<div class="note">{br(s["note"])}</div>' if s.get("note") else ""
        body = f'<div class="kicker" style="margin-top:56px">{br(s["kicker"])}</div><h2>{br(s["title"])}</h2><div class="pbox"><span class="cp">{br(s.get("label","COPY"))}</span><div class="p">{html.escape(s["prompt"])}</div></div>{note}<div class="spacer"></div>'
    elif t == "check":
        items = "".join(f'<div class="chk">{br(x)}</div>' for x in s["items"])
        body = f'<div class="spacer"></div><div class="kicker">{br(s["kicker"])}</div><h2>{br(s["title"])}</h2>{items}<div class="spacer"></div>'
    else:
        srcs = "<br>".join("・" + html.escape(x) for x in s["sources"])
        body = f'<div class="spacer"></div><div style="display:flex;align-items:center;gap:30px">{MASK.format(w=210)}<div><div class="kicker">SOURCES</div><div class="src" style="margin-top:14px">{srcs}</div></div></div><div class="rule"></div><h2>{br(s["cta"])}</h2><div class="spacer"></div>'
    return page(f'<div class="wrap">{top}{body}{foot}</div>')


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    n = len(data["slides"])
    for i, s in enumerate(data["slides"], 1):
        pg.set_content(slide(s, i, n)); pg.screenshot(path=f"{outdir}/ura_{i:02d}.png")
    b.close()
print("done")

# 生成済みHTMLのはみ出しを検査: python3 -I tools/check_layout.py data/<file>.json
# make_ura.py の slide() を流用し、フッターが下端の余白内に収まり、各ブロックが重ならないかを見る。
import sys, json, runpy, os
from playwright.sync_api import sync_playwright

here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "make_ura.py"), encoding="utf-8").read()
src = src.split("with sync_playwright() as p:")[0]
bad = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width":1080,"height":1350})
    for f in sys.argv[1:]:
        g = {"__file__": os.path.join(here, "make_ura.py")}
        sys.argv_backup = sys.argv; sys.argv = ["x", f, "/tmp"]
        exec(src, g); sys.argv = sys.argv_backup
        data = g["data"]; n = len(data["slides"])
        for i, s in enumerate(data["slides"], 1):
            pg.set_content(g["slide"](s, i, n))
            r = pg.evaluate("""() => {
              const foot = document.querySelector('.foot').getBoundingClientRect();
              const kids = [...document.querySelector('.wrap').children].filter(e=>!e.classList.contains('spacer')).map(e=>e.getBoundingClientRect());
              let overlap=false; for(let k=1;k<kids.length;k++){ if(kids[k].top < kids[k-1].bottom-1) overlap=true; }
              const wide=[...document.querySelectorAll('.wrap *')].some(e=>e.getBoundingClientRect().right>1010);
              const chk=[...document.querySelectorAll('.chk')].map(e=>Math.round(e.getBoundingClientRect().height));
              return {footBottom: foot.bottom, overlap, wide, chk};
            }""")
            ok = r["footBottom"] <= 1280 and not r["overlap"] and not r["wide"] and all(h < 140 for h in r["chk"])
            if not ok: bad += 1
            print(("OK " if ok else "NG ") + f"{os.path.basename(f)} #{i} {r}")
    b.close()
sys.exit(1 if bad else 0)

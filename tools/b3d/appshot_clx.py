# -*- coding: utf-8 -*-
"""コレクションの画面（サンプルのマイページ。架空の人・本番には触らない）。 python3 tools/b3d/appshot_clx.py <出力フォルダ>"""
import functools, http.server, json, os, sys, threading
MJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safe import VW, VH, SHOT_JS
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8852), functools.partial(Q, directory=MJ)); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=780 / VW, locale="ja-JP", timezone_id="Asia/Tokyo"); c.add_init_script(SHOT_JS); g = c.new_page(); g.goto("http://127.0.0.1:8852/index.html?sample=me"); g.wait_for_timeout(2500)
    g.add_style_tag(content="#toast, .toast, .ft, .smp { display: none !important; }"); g.evaluate("() => { const e = [...document.querySelectorAll('button')].filter(x => x.offsetParent && x.textContent.trim() === 'コレクション')[0]; e.click(); }"); g.wait_for_timeout(1200)
    R = "s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [r.top, r.bottom]; }"; y = g.evaluate("() => { const e = document.querySelector('.clx-mat'); const y = e.getBoundingClientRect().top + window.scrollY - 118; window.scrollTo({top: y, behavior: 'instant'}); return y; }"); g.wait_for_timeout(700); g.screenshot(path=os.path.join(OUT, "clx0.png")); M = {"vw": VW, "mat": g.evaluate(R, ".clx-mat"), "hero": g.evaluate(R, "#clx-hero")}
    g.evaluate("y => window.scrollTo({top: y + 330, behavior: 'instant'})", y); g.wait_for_timeout(600); g.screenshot(path=os.path.join(OUT, "clx1.png")); M["mat1"] = g.evaluate(R, ".clx-mat"); json.dump(M, open(os.path.join(OUT, "meta.json"), "w")); print(M); b.close()

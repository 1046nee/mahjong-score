# -*- coding: utf-8 -*-
"""「ログインすると見られる、自分の成績」の画面（サンプルのマイページ。架空の人・本番には触らない）。 python3 tools/b3d/appshot_me.py <出力フォルダ>"""
import functools, http.server, os, sys, threading
MJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safe import VW, VH, SHOT_JS
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8851), functools.partial(Q, directory=MJ)); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=780 / VW, locale="ja-JP", timezone_id="Asia/Tokyo"); c.add_init_script(SHOT_JS); g = c.new_page(); g.goto("http://127.0.0.1:8851/index.html?sample=me"); g.wait_for_timeout(2500)
    g.add_style_tag(content="#toast, .toast, .ft { display: none !important; }"); print(g.evaluate("() => [...document.body.children].filter(e => e.offsetParent || getComputedStyle(e).position === 'fixed').map(e => e.tagName + '#' + e.id + '.' + e.className + ' ' + e.getBoundingClientRect().height)"))
    g.evaluate("() => { for (const e of document.querySelectorAll('[id*=sample],[class*=sample],[id^=smp],[class^=smp]')) e.style.display = 'none'; }"); g.wait_for_timeout(300)
    for i, y in enumerate((0, 300, 620)): g.evaluate("y => window.scrollTo({top: y, behavior: 'instant'})", y); g.wait_for_timeout(250); g.screenshot(path=os.path.join(OUT, f"me{i}.png"))
    g.evaluate("() => window.scrollTo(0, 0)"); g.screenshot(path=os.path.join(OUT, "me_all.png"), full_page=True); b.close()

# -*- coding: utf-8 -*-
"""動画の最後に出すアプリの画面を、本物をスタブで動かして撮る（本番には触らない・架空の4人）。python tools/b3d/jansoucut_appshot.py <出力フォルダ>"""
import functools, http.server, os, random, sys, threading
MJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MJ, "tools"))
from smoke_test import FIREBASE_STUB
from account_test import AUTH_STUB
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from safe import VW, VH
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); PORT = 8812
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ)); srv.handle_error = lambda *a: None; threading.Thread(target=srv.serve_forever, daemon=True).start()
ADD = """async ([who, pts, go]) => { openSheet(-1); await new Promise(r => setTimeout(r, 90)); const on = [...document.querySelectorAll('[id^="si-"]')].filter(e => e.offsetParent).length; if (!on) { who.forEach(i => toggleSheetMember(i)); await new Promise(r => setTimeout(r, 90)); }
  const ids = [...document.querySelectorAll('[id^="si-"]')].filter(e => e.offsetParent).map(e => e.id); if (!go) return ids; ids.forEach((id, k) => { document.getElementById(id).value = String(pts[k] / 100); }); autoFill(); await new Promise(r => setTimeout(r, 70)); submitRound(); await new Promise(r => setTimeout(r, 170)); return ids; }"""
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=780 / VW, locale="ja-JP")
    c.route("https://www.gstatic.com/firebasejs/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=(FIREBASE_STUB + AUTH_STUB) if "firebase-app-compat" in r.request.url else "/* stub */"))
    c.route(lambda u: not u.startswith(f"http://127.0.0.1:{PORT}") and not u.startswith("https://www.gstatic.com/firebasejs"), lambda r: r.abort())
    g = c.new_page(); g.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); g.wait_for_timeout(600); cap = lambda n: g.screenshot(path=os.path.join(OUT, n + ".png"))
    g.evaluate("showView('setup')"); g.evaluate("a => { setupMembers = a; renderMembers(); document.getElementById('s-name').value = '金曜の麻雀'; }", ["ゆう", "さと", "けん", "みさ"]); g.wait_for_timeout(200); g.evaluate("startGame()")
    g.wait_for_function("() => document.querySelector('#view-share').classList.contains('active')", timeout=10000); g.evaluate("showView('game')"); g.wait_for_timeout(400)
    for pts in ([42300, 28100, 18600, 11000], [31200, 38900, 9800, 20100], [25600, 14300, 44700, 15400], [48100, 22400, 20300, 9200], [19800, 33600, 28900, 17700], [36700, 24100, 8200, 31000], [27400, 29900, 31800, 10900]): g.evaluate(ADD, [[0, 1, 2, 3], pts, True])
    g.wait_for_timeout(500); g.evaluate("window.scrollTo(0,0)"); g.add_style_tag(content=".fab, .toast { visibility: hidden !important; }"); g.wait_for_timeout(300); cap("rank")
    for n, s in (("stats", "#rank-card"), ("ichart", "#chart-card")): g.evaluate("s => { document.querySelector(s).scrollIntoView({block:'start'}); window.scrollBy(0,-20); }", s); g.wait_for_timeout(500); cap(n)
    g.evaluate("window.scrollTo(0,0)"); ids = g.evaluate(ADD, [[0, 1, 2, 3], [0, 0, 0, 0], False]); g.wait_for_timeout(400); cap("in0")
    for k, v in enumerate(("402", "175", "251")): g.evaluate("([id, v]) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", [ids[k], v]); g.wait_for_timeout(200); cap(f"in{k + 1}")
    g.evaluate("autoFill()"); g.wait_for_timeout(350); cap("in4"); g.evaluate("submitRound()"); g.wait_for_timeout(900); g.evaluate("window.scrollTo(0,0)"); g.wait_for_timeout(200); cap("done")
    g.evaluate("() => { document.querySelector('#rank-card').scrollIntoView({block:'start'}); window.scrollBy(0,-20); }"); g.wait_for_timeout(400); cap("stats2"); g.evaluate("() => { document.querySelector('#chart-card').scrollIntoView({block:'start'}); window.scrollBy(0,-20); }"); g.wait_for_timeout(500); cap("ichart"); g.evaluate("window.scrollTo(0,0)"); g.evaluate("openSheet(2)"); g.wait_for_timeout(500); cap("edit"); b.close()      # 3試合目の点数を直す画面
print("ok", sorted(os.listdir(OUT)))

# -*- coding: utf-8 -*-
"""「8人集まったら」の最後に出すアプリの画面（スタブで動かす・本番には触らない・架空の8人、2人ずつの4チーム）。python tools/b3d/hachinin_appshot.py <出力フォルダ>"""
import functools, http.server, os, sys, threading
MJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MJ, "tools"))
from smoke_test import FIREBASE_STUB
from account_test import AUTH_STUB
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); PORT = 8813
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ)); srv.handle_error = lambda *a: None; threading.Thread(target=srv.serve_forever, daemon=True).start()
IDS = "() => [...document.querySelectorAll('[id^=\"si-\"]')].filter(e => e.offsetParent).map(e => e.id)"
NAMES = ["ゆう", "さと", "けん", "みさ", "こう", "あや", "りく", "なお"]; PTS = [[42300, 28100, 18600, 11000], [31200, 38900, 9800, 20100], [25600, 14300, 44700, 15400], [48100, 22400, 20300, 9200], [19800, 33600, 28900, 17700], [36700, 24100, 8200, 31000]]
TABLES = [[0, 1, 2, 3], [4, 5, 6, 7], [4, 1, 6, 3], [0, 5, 2, 7], [0, 1, 6, 7], [4, 5, 2, 3]]      # 同じチーム（0と4・1と5・2と6・3と7）は同じ卓に入らない
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ja-JP")
    c.route("https://www.gstatic.com/firebasejs/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=(FIREBASE_STUB + AUTH_STUB) if "firebase-app-compat" in r.request.url else "/* stub */"))
    c.route(lambda u: not u.startswith(f"http://127.0.0.1:{PORT}") and not u.startswith("https://www.gstatic.com/firebasejs"), lambda r: r.abort())
    g = c.new_page(); g.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); g.wait_for_timeout(500); cap = lambda n: g.screenshot(path=os.path.join(OUT, n + ".png"))
    g.evaluate("showView('setup')"); g.evaluate("a => { setupMembers = a; renderMembers(); document.getElementById('s-name').value = 'お正月の麻雀'; }", NAMES); g.wait_for_timeout(150)
    g.evaluate("""() => { setMatchType(true);
      setupTeams = ['赤チーム', '青チーム', '緑チーム', 'オレンジチーム'].map((name, k) => ({ name, members: [k, k + 4] })); initSetupTeamEditor(); }"""); g.wait_for_timeout(200)
    g.evaluate("startGame()"); g.wait_for_function("() => document.querySelector('#view-share').classList.contains('active')", timeout=10000); g.evaluate("showView('game')"); g.wait_for_timeout(300)
    g.add_style_tag(content=".fab, .toast { visibility: hidden !important; }")
    def pick(t, shots=False):
        g.evaluate("openSheet(-1)"); g.wait_for_timeout(250)
        on = g.evaluate("() => [...sheetSelected]")
        for i in on: g.evaluate("i => toggleSheetMember(i)", i)
        if shots: g.wait_for_timeout(200); cap("pick0")
        for n, i in enumerate(t): g.evaluate("i => toggleSheetMember(i)", i); g.wait_for_timeout(60); (cap(f"pick{n + 1}") if shots else None)
        g.wait_for_timeout(120); return g.evaluate(IDS)
    for t, pt in zip(TABLES, PTS):
        ids = pick(t); assert len(ids) == 4, ids
        g.evaluate("([ids, p]) => { ids.forEach((d, k) => { document.getElementById(d).value = String(p[k] / 100); }); autoFill(); }", [ids, pt]); g.wait_for_timeout(60); g.evaluate("submitRound()"); g.wait_for_timeout(180)
    ids = pick([0, 1, 2, 3], True)
    for k, v in enumerate(("402", "175", "251")): g.evaluate("([id, v]) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", [ids[k], v])
    g.evaluate("autoFill()"); g.wait_for_timeout(250); cap("filled"); g.evaluate("submitRound()"); g.wait_for_timeout(700); g.evaluate("window.scrollTo(0,0)"); g.wait_for_timeout(200); cap("top")
    print(g.evaluate("() => [...document.querySelectorAll('#view-game .card, #view-game [id$=\"-card\"]')].filter(e => e.offsetParent).map(e => e.id + ':' + e.innerText.slice(0, 24).replace(/\\n/g, '/'))"))
    for n, s in (("team", "#team-card"), ("rank", "#team-card + .card")):
        assert g.evaluate("s => { const e = document.querySelector(s); if (!e || !e.offsetParent) return false; e.scrollIntoView({block: 'start'}); window.scrollBy(0, -20); return true; }", s), s
        g.wait_for_timeout(300); cap(n)
    b.close()
print("ok", sorted(os.listdir(OUT)))

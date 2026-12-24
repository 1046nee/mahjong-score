# -*- coding: utf-8 -*-
"""動画の最後に出すアプリの画面を、本物をスタブで動かして撮る（本番には触らない・架空の4人）。python tools/b3d/jansoucut_appshot.py <出力フォルダ>"""
import functools, http.server, json, os, random, sys, threading
MJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MJ, "tools"))
from smoke_test import FIREBASE_STUB
from account_test import AUTH_STUB
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from safe import VW, VH, SHOT_JS
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); PORT = 8812
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ)); srv.handle_error = lambda *a: None; threading.Thread(target=srv.serve_forever, daemon=True).start()
ADD = """async ([who, pts, go]) => { openSheet(-1); await new Promise(r => setTimeout(r, 90)); const on = [...document.querySelectorAll('[id^="si-"]')].filter(e => e.offsetParent).length; if (!on) { who.forEach(i => toggleSheetMember(i)); await new Promise(r => setTimeout(r, 90)); }
  const ids = [...document.querySelectorAll('[id^="si-"]')].filter(e => e.offsetParent).map(e => e.id); if (!go) return ids; ids.forEach((id, k) => { document.getElementById(id).value = String(pts[k] / 100); }); autoFill(); await new Promise(r => setTimeout(r, 70)); submitRound(); await new Promise(r => setTimeout(r, 170)); return ids; }"""
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=780 / VW, locale="ja-JP"); c.add_init_script(SHOT_JS)
    c.route("https://www.gstatic.com/firebasejs/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=(FIREBASE_STUB + AUTH_STUB) if "firebase-app-compat" in r.request.url else "/* stub */"))
    c.route(lambda u: not u.startswith(f"http://127.0.0.1:{PORT}") and not u.startswith("https://www.gstatic.com/firebasejs"), lambda r: r.abort())
    g = c.new_page(); g.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); g.wait_for_timeout(600); cap = lambda n: g.screenshot(path=os.path.join(OUT, n + ".png"))
    def full(n):
        """全体の絵と、総合順位の行の (名前, 上, 高さ)"""
        g.add_style_tag(content=".gnav, .fnav { visibility: hidden !important; }"); g.evaluate("window.scrollTo(0,0)"); g.wait_for_timeout(300); g.screenshot(path=os.path.join(OUT, n + ".png"), full_page=True); META[n] = g.evaluate("""() => { const N = ['ゆう', 'さと', 'けん', 'みさ'], H = [...document.querySelectorAll('.card, section, div')].filter(e => e.offsetParent && e.innerText.trim().startsWith('総合順位') && e.getBoundingClientRect().height < 600 && e.getBoundingClientRect().height > 180).sort((a, b) => a.getBoundingClientRect().height - b.getBoundingClientRect().height).pop();
          const w = H.getBoundingClientRect(); let L = [...H.querySelectorAll('*')].filter(e => { const r = e.getBoundingClientRect(), t = e.innerText || ''; return /pts/.test(t) && N.filter(n => t.includes(n)).length === 1 && r.width > w.width * .8 && r.height < 90; }); L = L.filter(e => !L.some(q => q !== e && q.contains(e)));
          return { top: w.top + scrollY, h: w.height, rows: L.map(e => { const r = e.getBoundingClientRect(); return [N.find(n => e.innerText.includes(n)), r.top + scrollY, r.height]; }) }; }""")
    g.evaluate("showView('setup')"); g.evaluate("a => { setupMembers = a; renderMembers(); document.getElementById('s-name').value = '金曜の麻雀'; }", ["ゆう", "さと", "けん", "みさ"]); g.wait_for_timeout(200); g.evaluate("startGame()")
    g.wait_for_function("() => document.querySelector('#view-share').classList.contains('active')", timeout=10000); g.evaluate("showView('game')"); g.wait_for_timeout(400)
    for pts in ([18600, 28100, 11000, 42300], [31200, 38900, 9800, 20100], [15400, 14300, 44700, 25600], [48100, 9200, 22400, 20300], [28900, 19800, 33600, 17700], [8200, 36700, 24100, 31000], [29900, 31800, 10900, 27400]): g.evaluate(ADD, [[0, 1, 2, 3], pts, True])
    g.wait_for_timeout(500); g.evaluate("window.scrollTo(0,0)"); g.add_style_tag(content=".fab, .toast { visibility: hidden !important; }"); g.wait_for_timeout(300); cap("rank"); META = {}; full("rk0")
    for n, s in (("stats", "#rank-card"), ("ichart", "#chart-card")): g.evaluate("s => { document.querySelector(s).scrollIntoView({block:'start'}); window.scrollBy(0,-20); }", s); g.wait_for_timeout(500); cap(n)
    g.evaluate("window.scrollTo(0,0)"); ids = g.evaluate(ADD, [[0, 1, 2, 3], [0, 0, 0, 0], False]); g.wait_for_timeout(400); cap("in0")
    for k, v in enumerate(("402", "175", "251")): g.evaluate("([id, v]) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", [ids[k], v]); g.wait_for_timeout(200); cap(f"in{k + 1}")
    RC = "s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }"; META["field"] = [g.evaluate(RC, "#" + i) for i in ids]; META["auto"] = g.evaluate(RC, "#auto-btn"); g.evaluate("autoFill()"); g.wait_for_timeout(350); META["dock"] = g.evaluate(RC, "#sheet-dock"); META["ok"] = g.evaluate(RC, "#confirm-btn"); cap("in4"); g.evaluate("submitRound()"); g.wait_for_timeout(900); g.evaluate("window.scrollTo(0,0)"); g.wait_for_timeout(200); cap("done"); full("rk1")
    g.evaluate("() => { document.querySelector('#rank-card').scrollIntoView({block:'start'}); window.scrollBy(0,-20); }"); g.wait_for_timeout(400); cap("stats2"); g.evaluate("() => { document.querySelector('#chart-card').scrollIntoView({block:'start'}); window.scrollBy(0,-20); }"); g.wait_for_timeout(500); cap("ichart"); g.evaluate("window.scrollTo(0,0)"); g.evaluate("openSheet(2)"); g.wait_for_timeout(500); cap("edit")      # 3試合目の、2人の点数の打ちまちがいを直す（直すと、順位がもう一度入れ替わる）
    ids = g.evaluate("() => [...document.querySelectorAll('[id^=\"si-\"]')].filter(e => e.offsetParent).map(e => e.id)")
    for k, (n, v) in enumerate(((0, "143"), (1, "154"))): g.evaluate("([id, v]) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", [ids[n], v]); g.wait_for_timeout(250); cap(f"edit{k + 1}")
    g.evaluate("submitRound()"); g.wait_for_timeout(900); g.evaluate("window.scrollTo(0,0)"); g.wait_for_timeout(200); full("rk2"); META["rounds"] = g.evaluate("() => { const r = document.querySelector('#view-game .rounds-table').getBoundingClientRect(); return [r.left, r.top + scrollY, r.right, r.bottom + scrollY]; }"); cap("done3")
    for n, q in (("stats3", "#rank-card"), ("ichart3", "#chart-card")): g.evaluate("s => { document.querySelector(s).scrollIntoView({block:'start'}); window.scrollBy(0,-20); }", q); g.wait_for_timeout(500); cap(n)
    json.dump(META, open(os.path.join(OUT, "meta.json"), "w")); b.close()      # 3試合目の点数を直す画面
print("ok", sorted(os.listdir(OUT)))

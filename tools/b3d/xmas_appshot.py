# -*- coding: utf-8 -*-
"""クリスマスの動画の、アプリの画面（スタブで動かす・本番には触らない・架空の4人）。python tools/b3d/xmas_appshot.py <出力フォルダ>
in0〜＝点数を打つ・done＝入力完了・all＝仲間ページ（すべての期間）・y2026＝期間を2026年に"""
import functools, http.server, json, os, random, sys, threading
MJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MJ, "tools"))
from smoke_test import FIREBASE_STUB
from account_test import AUTH_STUB
from playwright.sync_api import sync_playwright
from safe import VW, VH, SHOT_JS
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); PORT = 8817; META = {"vw": VW}; NAMES = ["ゆう", "さと", "けん", "みさ"]; BASE = f"http://127.0.0.1:{PORT}"
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ)); srv.handle_error = lambda *a: None; threading.Thread(target=srv.serve_forever, daemon=True).start()
# 2025年は「けん」が強く、2026年は「ゆう」が強い（期間を選ぶと、1位が変わる）
def pts(R, y):
    w = {2025: (-38, 4, 52, -2), 2026: (24, 12, -4, -12)}[y]
    while True:
        a = [R.randrange(100, 400) + w[i] for i in range(4)]; d = 1000 - sum(a); a = [v + d // 4 for v in a]; a[0] += 1000 - sum(a)
        if min(a) > 30 and len(set(a)) == 4: return a
LAST = (412, 268, 187)
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=780 / VW, locale="ja-JP"); c.add_init_script(SHOT_JS); c.add_init_script("localStorage.setItem('__smoke_user', JSON.stringify({ uid: 'uidSHOT01', displayName: 'ゆう' }))")
    c.route("https://www.gstatic.com/firebasejs/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=(FIREBASE_STUB + AUTH_STUB) if "firebase-app-compat" in r.request.url else "/* stub */")); c.route(lambda u: not u.startswith(BASE) and not u.startswith("https://www.gstatic.com/firebasejs"), lambda r: r.abort())
    g = c.new_page(); g.goto(BASE + "/", wait_until="load"); g.wait_for_timeout(500); R = random.Random(5); made = []; cap = lambda n: g.screenshot(path=os.path.join(OUT, n + ".png"))
    DAYS = [f"{y}-{m:02d}-{d:02d}T13:00" for y in (2025, 2026) for m, d in ((1, 3), (2, 11), (3, 20), (4, 12), (5, 4), (6, 21), (7, 19), (8, 14), (9, 22), (10, 11), (11, 3), (12, 25))]
    for n, day in enumerate(DAYS):
        last = n == len(DAYS) - 1; g.evaluate("showView('setup')"); g.evaluate("applyMode(4)"); g.evaluate("a => { setupMembers = a.m; renderMembers(); document.getElementById('s-name').value = a.n; }", {"m": NAMES, "n": "クリスマス麻雀" if last else "いつもの麻雀"}); g.evaluate("startGame()"); g.wait_for_function("() => document.querySelector('#view-share').classList.contains('active')", timeout=10000); g.evaluate("showView('game')")
        for k in range(5):
            if last and k == 4:
                g.evaluate("setTag(sessionId, 'play', 0)"); g.wait_for_timeout(300); g.add_style_tag(content=".fab, .toast, #toast { visibility: hidden !important; }"); g.evaluate("openSheet(-1)"); g.wait_for_timeout(350); ids = g.evaluate("() => [...document.querySelectorAll('[id^=\"si-\"]')].filter(e => e.offsetParent).map(e => e.id)"); cap("in0"); q = 1
                for i, v in enumerate(LAST):
                    for z in range(3): g.evaluate("([id, v]) => { const e = document.getElementById(id); e.focus({preventScroll: true}); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", [ids[i], str(v)[:z + 1]]); g.wait_for_timeout(50); cap(f"in{q}"); q += 1
                g.evaluate("autoFill()"); g.evaluate("document.activeElement && document.activeElement.blur()"); g.wait_for_timeout(200); cap(f"in{q}"); META["n"] = q
                META["ok"] = g.evaluate("() => { const e = [...document.querySelectorAll('button')].filter(x => x.offsetParent && x.textContent.trim() === '入力完了').pop().getBoundingClientRect(); return [e.x + e.width / 2, e.y + e.height / 2]; }"); g.evaluate("submitRound()"); g.wait_for_timeout(700); g.evaluate("window.scrollTo(0, 0)"); g.wait_for_timeout(200); cap("done"); continue
            a = pts(R, int(day[:4])); g.evaluate("async a => { openSheet(-1); await new Promise(r => setTimeout(r, 15)); a.forEach((v, i) => { document.getElementById('si-' + i).value = v; }); autoFill(); submitRound(); await new Promise(r => setTimeout(r, 40)); }", [str(v) for v in a[:3]])
        made.append(g.evaluate("sessionId")); g.evaluate("leaveGame()"); g.evaluate(f"setTag('{made[-1]}', 'play', 0)")
        g.evaluate("""async ([gid, at]) => { const g = appState.games.find(x => x.id === gid);
          for (let i = 0; i < g.rounds.length; i++) { const t = new Date(at + ':00+09:00'); t.setMinutes(t.getMinutes() + i * 40); g.rounds[i].at = t.toISOString(); await firebase.database().ref('sessions/' + gid + '/rounds/' + i + '/at').set(g.rounds[i].at); }
          g.createdAt = g.rounds[0].at; await firebase.database().ref('sessions/' + gid + '/createdAt').set(g.createdAt); const lk = Date.now() - 1000; g.lockAt = lk; await firebase.database().ref('sessions/' + gid + '/lockAt').set(lk); saveStorage(); }""", [made[-1], day])
    g.reload(wait_until="load"); g.wait_for_function("() => typeof currentUser !== 'undefined' && currentUser && !accountBusy", timeout=15000); g.wait_for_timeout(500); g.add_style_tag(content="#toast, .toast, .fab, .fnav, .gnav { display: none !important; }")
    g.evaluate("openCreateCircle(); document.getElementById('cc-name').value = 'いつもの4人'; document.getElementById('cc-me').value = 'ゆう';"); g.evaluate("runCreateCircle()"); g.wait_for_function("() => document.querySelector('#view-circle').classList.contains('active') && circleData", timeout=10000)
    g.evaluate("t => { openCircleAddGames(); document.querySelectorAll('.cadd-pick').forEach(e => { e.checked = false; }); document.getElementById('cadd-text').value = t; }", "\n".join("https://majasco.jp/#" + x for x in made)); g.evaluate("runCircleAddGames()"); g.wait_for_function(f"() => circleData && circleData.games && Object.keys(circleData.games).length >= {len(made)}", timeout=20000); g.wait_for_timeout(700); g.evaluate("closeFormModal()"); g.set_viewport_size({"width": VW, "height": 1500})
    for n, per in (("all", "all"), ("y2026", "y2026")):
        g.evaluate(f"setMpPeriod('{per}'); circleTab = 'rank'; circleMetric = 'score'; renderCircle(); window.scrollTo(0, 0)"); g.wait_for_timeout(600); g.evaluate("() => document.querySelectorAll('.mc-scroll').forEach(e => { e.scrollLeft = 99999; })"); g.wait_for_timeout(200); cap(n)
        META[n] = g.evaluate("() => { const f = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }; return { pill: f('#circle-top .mp-pwrap'), rank: f('#circle-body .rank-card'), text: document.querySelector('#circle-body').innerText.slice(0, 260) }; }")
    META["row"] = g.evaluate("() => { const c = document.querySelector('#circle-body .rank-card'), w = c.getBoundingClientRect().width; const L = [...c.querySelectorAll('*')].filter(e => { const r = e.getBoundingClientRect(); return e.innerText && /ゆう/.test(e.innerText) && !/さと/.test(e.innerText) && r.width > w * .8 && r.height > 25 && r.height < 90; }); const r = L[0].getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }")
    json.dump(META, open(os.path.join(OUT, "meta.json"), "w"), ensure_ascii=False, indent=1); b.close(); print(META["y2026"], META["all"]["text"])

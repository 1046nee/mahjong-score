# -*- coding: utf-8 -*-
"""「8人集まったら」の最後に出すアプリの画面（スタブで動かす・本番には触らない・架空の8人、2人ずつの4チーム）。python tools/b3d/hachinin_appshot.py <出力フォルダ>"""
import functools, http.server, json, os, sys, threading
MJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MJ, "tools"))
from smoke_test import FIREBASE_STUB
from account_test import AUTH_STUB
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); PORT = 8814 if "--circle" in sys.argv else 8813; META = {}; from safe import VW, VH, SHOT_JS; META["vw"] = VW      # 画面は幅340で撮る（スマホの絵が小さくても字が読める。safe.py）
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ)); srv.handle_error = lambda *a: None; threading.Thread(target=srv.serve_forever, daemon=True).start()
IDS = "() => [...document.querySelectorAll('[id^=\"si-\"]')].filter(e => e.offsetParent).map(e => e.id)"
NAMES = [c + "さん" for c in "ABCDEFGH"]      # 3Dの印・表の A〜H と同じ人（2026-12-22 ユーザーの指定）。1文字の「A」はアプリが仮の名前とみなし、仲間ページの名簿に入らないので「さん」を付ける
TABLES = [[0, 1, 2, 3], [4, 5, 6, 7], [4, 1, 6, 3], [0, 5, 2, 7], [4, 5, 6, 7]]      # 同じチーム（0と4・1と5・2と6・3と7）は同じ卓に入らない。赤=0,4 青=1,5 緑=2,6 オレンジ=3,7
PTS = [[31200, 38900, 18800, 11100], [24600, 41300, 20300, 13800], [31800, 35200, 9800, 23200], [36700, 22400, 31500, 9400], [27300, 25100, 34400, 13200]]
LAST = ("452", "158", "231")      # 最後の1試合（赤のゆうがトップ → 赤チームが1位に）
PTS2 = []      # 仲間ページの最後の集まりは、この試合とまったく同じ結果（席は名前の順に並べ直す）
for t, p_ in zip(TABLES + [[0, 1, 2, 3]], PTS + [[int(x) * 100 for x in LAST] + [100000 - sum(int(x) * 100 for x in LAST)]]): PTS2.append([p_[t.index(i)] // 100 for i in sorted(t)])
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=780 / VW, locale="ja-JP"); c.add_init_script(SHOT_JS); c.add_init_script("localStorage.setItem('__smoke_user', JSON.stringify({ uid: 'uidSHOT01', displayName: 'Aさん' }))")      # ログインしている人も「A」
    c.route("https://www.gstatic.com/firebasejs/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=(FIREBASE_STUB + AUTH_STUB) if "firebase-app-compat" in r.request.url else "/* stub */"))
    c.route(lambda u: not u.startswith(f"http://127.0.0.1:{PORT}") and not u.startswith("https://www.gstatic.com/firebasejs"), lambda r: r.abort())
    def circle():      # 仲間ページ: 集まりを1つずつ足すたびに撮る（記録がたまっていく絵）
        import random
        R = random.Random(23); g = c.new_page(); g.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); g.wait_for_timeout(500); made = []
        DAYS = [f"{y}-{m:02d}-{d:02d}T18:00" for y in (2024, 2025, 2026) for m, d in ((1, 2), (2, 11), (3, 20), (5, 3), (6, 15), (8, 14), (9, 22), (11, 3), (12, 30))][:-1] + ["2026-12-22T18:00"]      # 3年分・27回
        for n_, day in enumerate(DAYS):
            name = {1: "お正月の麻雀", 5: "ゴールデンウィーク", 8: "お盆の麻雀", 12: "お正月の麻雀"}.get(int(day[5:7]), "いつもの麻雀"); LASTG = n_ == len(DAYS) - 1; g.evaluate("showView('setup')"); g.evaluate("applyMode(4)"); g.evaluate("a => { setupMembers = a.m; renderMembers(); document.getElementById('s-name').value = a.n; }", {"m": NAMES, "n": name}); g.evaluate("startGame()")
            g.wait_for_function("() => document.querySelector('#view-share').classList.contains('active')", timeout=10000); g.evaluate("showView('game')")
            for k in range(6):
                if LASTG: a = PTS2[k][:3]
                while not LASTG:
                    a = [R.randrange(80, 480) for _ in range(3)]; z = 1000 - sum(a)
                    if 60 < z < 480 and len({*a, z}) == 4: break
                g.evaluate("async a => { openSheet(-1); await new Promise(r => setTimeout(r, 15)); sheetSelected = a.s; renderSheetMembers(); renderSheetInputs(); a.p.forEach((v, i) => { document.getElementById('si-' + i).value = v; }); autoFill(); submitRound(); await new Promise(r => setTimeout(r, 40)); }", {"s": sorted((TABLES + [[0, 1, 2, 3]])[k]) if LASTG else [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 4, 5], [2, 3, 6, 7], [0, 1, 6, 7], [2, 3, 4, 5]][k], "p": [str(v) for v in a]})
            made.append(g.evaluate("sessionId")); g.evaluate("leaveGame()"); g.evaluate(f"setTag('{made[-1]}', 'play', 0)")
            g.evaluate("""async ([gid, at]) => { const g = appState.games.find(x => x.id === gid);
              for (let i = 0; i < g.rounds.length; i++) { const t = new Date(at + ':00+09:00'); t.setMinutes(t.getMinutes() + i * 40); g.rounds[i].at = t.toISOString(); await firebase.database().ref('sessions/' + gid + '/rounds/' + i + '/at').set(g.rounds[i].at); }
              g.createdAt = g.rounds[0].at; await firebase.database().ref('sessions/' + gid + '/createdAt').set(g.createdAt); const lk = Date.now() - 1000; g.lockAt = lk; await firebase.database().ref('sessions/' + gid + '/lockAt').set(lk); saveStorage(); }""", [made[-1], day])
        g.reload(wait_until="load"); g.wait_for_function("() => typeof currentUser !== 'undefined' && currentUser && !accountBusy", timeout=15000); g.wait_for_timeout(500)
        g.add_style_tag(content="#toast, .toast, .fab, .fnav, .gnav { display: none !important; }")
        g.evaluate("openCreateCircle(); document.getElementById('cc-name').value = '地元の麻雀'; document.getElementById('cc-me').value = 'Aさん';"); g.evaluate("runCreateCircle()"); g.wait_for_function("() => document.querySelector('#view-circle').classList.contains('active') && circleData", timeout=10000)
        for n, i in enumerate((made[:-1], made)):
            g.evaluate("t => { openCircleAddGames(); document.querySelectorAll('.cadd-pick').forEach(e => { e.checked = false; }); document.getElementById('cadd-text').value = t; }", "\n".join("https://majasco.jp/#" + x for x in (i if n == 0 else i[-1:]))); g.evaluate("runCircleAddGames()")
            g.wait_for_function(f"() => circleData && circleData.games && Object.keys(circleData.games).length >= {len(i)}", timeout=20000); g.wait_for_timeout(700); g.evaluate("closeFormModal()"); g.evaluate("setMpPeriod('all'); circleTab = 'rank'; circleMetric = 'score'; renderCircle(); window.scrollTo(0, 0)"); g.wait_for_timeout(400); g.set_viewport_size({"width": VW, "height": 1990}); g.wait_for_timeout(500); g.evaluate("() => document.querySelectorAll('.mc-scroll').forEach(e => { e.scrollLeft = 99999; })"); g.wait_for_timeout(200); g.screenshot(path=os.path.join(OUT, f"circle{n}.png")); print(g.evaluate("() => [...document.querySelectorAll('.mc-scroll')].map(e => e.scrollLeft)")); g.set_viewport_size({"width": VW, "height": VH})      # グラフは最新の所まで横に送っておく; print(n, g.evaluate("() => { const e = document.querySelector('#circle-body .rank-card'); return e && e.getBoundingClientRect().top; }"))
        t_ = g.evaluate("""() => { const y = e => e ? (e.closest('.card') || e).getBoundingClientRect().top + scrollY : null; return { chart: y(document.querySelector('#view-circle .mc-scroll')), rank: y(document.querySelector('#circle-body .rank-card')) }; }"""); print(t_); g.close(); return t_
    if "--circle" in sys.argv: json.dump(circle(), open(os.path.join(OUT, "circle.json"), "w")); b.close(); sys.exit(0)
    g = c.new_page(); g.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); g.wait_for_timeout(500); cap = lambda n: g.screenshot(path=os.path.join(OUT, n + ".png"))
    g.evaluate("showView('setup')"); g.evaluate("a => { setupMembers = a; renderMembers(); document.getElementById('s-name').value = 'お正月の麻雀'; }", NAMES); g.wait_for_timeout(150)
    g.evaluate("""() => { setMatchType(true);
      setupTeams = ['赤牌', '青天井', '緑一色', '大蜜柑'].map((name, k) => ({ name, members: [k, k + 4] })); initSetupTeamEditor(); }"""); g.wait_for_timeout(200)
    g.evaluate("startGame()"); g.wait_for_function("() => document.querySelector('#view-share').classList.contains('active')", timeout=10000); g.evaluate("setTag(sessionId, 'play', 0)"); g.evaluate("showView('game')"); g.wait_for_timeout(300)
    g.add_style_tag(content=".fab, .toast { visibility: hidden !important; }")
    def pick(t, shots=False):
        g.evaluate("openSheet(-1)"); g.wait_for_timeout(250)
        on = g.evaluate("() => [...sheetSelected]")
        for i in on: g.evaluate("i => toggleSheetMember(i)", i)
        if shots: g.wait_for_timeout(200); cap("pick0")
        for n, i in enumerate(t): g.evaluate("i => toggleSheetMember(i)", i); g.wait_for_timeout(60); (cap(f"pick{n + 1}") if shots else None)
        g.wait_for_timeout(120); return g.evaluate(IDS)
    for n_, (t, pt) in enumerate(zip(TABLES, PTS)):
        if n_ == 4:      # 2卓のスマホ: 同じ画面 → それぞれの卓の4人の点数を入れ終わった所（「どちらの卓からでも」）
            g.evaluate("window.scrollTo(0, 0)"); g.wait_for_timeout(200); g.add_style_tag(content=".gnav, .fnav { visibility: hidden !important; }"); g.wait_for_timeout(100); cap("two")
            for q_, tb, pv in (("a", [0, 1, 2, 3], [int(x) * 100 for x in LAST] + [100000 - sum(int(x) * 100 for x in LAST)]), ("b", t, pt)):
                ids = pick(tb); g.evaluate("([ids, p]) => { ids.forEach((d, k) => { const e = document.getElementById(d); e.value = String(p[k] / 100); e.dispatchEvent(new Event('input', {bubbles: true})); }); document.activeElement && document.activeElement.blur(); }", [ids, pv]); g.wait_for_timeout(150); cap("two_" + q_); g.evaluate("closeSheet()"); g.wait_for_timeout(350)
        ids = pick(t); assert len(ids) == 4, ids
        g.evaluate("([ids, p]) => { ids.forEach((d, k) => { document.getElementById(d).value = String(p[k] / 100); }); autoFill(); }", [ids, pt]); g.wait_for_timeout(60); g.evaluate("submitRound()"); g.wait_for_timeout(180)
    order = "() => teamOrder()"; ROWS_JS = """() => { const c = document.querySelector('#team-card'), w = c.getBoundingClientRect().width; let L = [...c.querySelectorAll('*')].filter(e => e.offsetParent && /^(1|2|3|4)/.test(e.innerText.trim()) && /(赤牌|青天井|緑一色|大蜜柑|お父さん|お母さん|高校生|祖父母)/.test(e.innerText) && e.getBoundingClientRect().height < 90 && e.getBoundingClientRect().width > w * .8); L = L.filter(e => !L.some(q => q !== e && q.contains(e))); return L.map(e => { const r = e.getBoundingClientRect(); return [r.top + scrollY, r.height]; }); }"""
    g.add_script_tag(content="function teamOrder() { return document.querySelector('#team-card').innerText.replace(/\\n+/g, '/').slice(0, 160); }")
    def full(n):      # 画面全体を1枚の長い絵に（クリップの側で切り出して、指でめくるように動かす）
        g.add_style_tag(content=".gnav, .fnav { visibility: hidden !important; }"); g.evaluate("window.scrollTo(0,0)"); g.wait_for_timeout(500); g.screenshot(path=os.path.join(OUT, n + ".png"), full_page=True)
    full("before"); print("前", g.evaluate(order)); top = "() => { const f = s => { const e = document.querySelector(s); return e && e.offsetParent ? e.getBoundingClientRect().top + scrollY : null; }; return { team: f('#team-card'), rank: f('#team-card + .card'), chart: f('#chart-card') }; }"
    ids = pick([0, 1, 2, 3], True); n = 0; rc = lambda s: g.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }", s); META["field"] = [rc("#" + i) for i in ids]
    for k, v in enumerate(LAST):
        for q in range(len(v)): g.evaluate("([id, v]) => { const e = document.getElementById(id); e.focus({preventScroll: true}); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", [ids[k], v[:q + 1]]); g.wait_for_timeout(60); cap(f"type{n:02d}"); n += 1
    g.evaluate("autoFill()"); g.evaluate("() => [...document.querySelectorAll('button')].filter(x => x.offsetParent && x.textContent.trim() === '入力完了').pop().scrollIntoView({block: 'end'})"); g.wait_for_timeout(300); cap("filled"); META.update({"ok": g.evaluate("() => { const e = [...document.querySelectorAll('button')].filter(x => x.offsetParent && x.textContent.trim() === '入力完了').pop().getBoundingClientRect(); return [e.x + e.width / 2, e.y + e.height / 2]; }"), "chip": g.evaluate("a => a.map(n => { const e = [...document.querySelectorAll('#sheet-members *, .sheet *')].filter(x => x.offsetParent && x.children.length < 3 && x.textContent.trim() === n)[0]; if (!e) return null; const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })", NAMES[:4])}); g.evaluate("submitRound()"); g.wait_for_timeout(1500); full("after"); META["rows"] = g.evaluate(ROWS_JS); print("後", g.evaluate(order)); META["top"] = g.evaluate(top); json.dump(META, open(os.path.join(OUT, "meta.json"), "w")); print(META)
    b.close()
print("ok", sorted(os.listdir(OUT)))

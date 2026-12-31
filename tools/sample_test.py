# -*- coding: utf-8 -*-
"""サンプル（/sample/game・team・me・circle ＝ assets/sample.js）の確かめ（python3 tools/sample_test.py・約20秒）。
いちばん大事なこと: 本物の保存（localStorage・IndexedDB）を1つも読み書きしない・本番のデータベースに1つも届かない。
ほか: 3つのタブと仲間ページが開く・点数を入れて直せる・スコアがアプリの計算と同じ・320pxではみ出さない・LPにボタンがある・サンプルでないページは今までどおり"""
import functools, http.server, os, socketserver, sys, threading
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def translate_path(self, path):  # 本番の rewrites（firebase.json）と同じ
        return super().translate_path("/index.html" if path.startswith("/sample/") else path)
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f"http://127.0.0.1:{srv.server_address[1]}"
WANT = {"game": "view-game", "team": "view-game", "me": "view-history", "circle": "view-circle"}

def one(k):
    out = []; ok = lambda n, c, i="": out.append((bool(c), f"{k}: {n}", i))
    with sync_playwright() as p:
        b = p.chromium.launch(); c = b.new_context(viewport={"width": 320, "height": 640}); pg = c.new_page(); er = []; db = []
        # 先に、本物の記録がある端末にしておく
        pg.goto(B + "/404.html"); pg.evaluate("localStorage.setItem('mahjong-v3', '{\"players\":[],\"games\":[]}'); localStorage.setItem('mahjong-tags-v1', '{\"REAL\":1}')")
        before = pg.evaluate("JSON.stringify(Object.entries(localStorage).sort())")
        pg.on("pageerror", lambda e: er.append(str(e)[:160])); pg.on("request", lambda r: db.append(r.url) if any(x in r.url for x in ("firebasedatabase", "identitytoolkit", "securetoken")) else None)
        pg.on("websocket", lambda w: db.append(w.url)); pg.on("dialog", lambda d: (er.append("dialog " + d.message), d.dismiss()))
        pg.goto(f"{B}/sample/{k}"); pg.wait_for_timeout(1800)
        ok("画面が開く", pg.evaluate("document.querySelector('.view.active').id") == WANT[k], pg.evaluate("document.querySelector('.view.active').id"))
        ok("案内と切り替えがある", pg.evaluate("document.querySelectorAll('.smp .seg a').length === 3 && ((document.querySelector('.smp .on') || {}).textContent || '')") == {"game": "ゲーム画面個人戦", "team": "ゲーム画面チーム戦", "me": "マイページログイン後", "circle": ""}[k])
        ok("横にはみ出さない", pg.evaluate("document.documentElement.scrollWidth") <= 320)
        ok("余計な知らせ・シートが開かない", pg.evaluate("!document.querySelector('.toast.show, .modal-backdrop.open, .clx-ov, .sheet.open')"), pg.evaluate("(document.querySelector('.toast.show, .modal-backdrop.open, .clx-ov, .sheet.open')||{}).textContent"))
        if k in ("game", "team"):
            ok("個人戦・チーム戦のとおり", pg.evaluate("!!(activeGame.settings.teams || activeGame.teams)") == (k == "team"))
            ok("スコアがアプリの計算と同じ・点数の合計が合う", pg.evaluate("appState.games.every(g => g.rounds.every(r => JSON.stringify(roundScores(r, g.settings)) === JSON.stringify(r.scores) && r.points.reduce((a, b) => a + b, 0) === g.settings.startPoints * r.points.length))"))
            n = pg.evaluate("activeGame.rounds.length")
            pg.evaluate("""async () => { openSheet(-1); await new Promise(r => setTimeout(r, 200)); sheetSelected = [0,1,2,3]; renderSheetMembers(); renderSheetInputs(); ['450','280','190'].forEach((v, i) => { document.getElementById('si-' + i).value = v; }); autoFill(); await new Promise(r => setTimeout(r, 150)); submitRound(); }"""); pg.wait_for_timeout(900)
            ok("点数を入れられる", pg.evaluate("activeGame.rounds.length") == n + 1)
            ok("共有のURLはサンプルのURL", pg.evaluate("shareUrlOf('x')").endswith("/sample/game"))
        if k == "me":  # タブの切り替え（ページを読み直さない・入れた点数が残る・住所と印が合う・「戻る」でも合う）
            pg.evaluate("window.__keep = 1"); T = lambda x: (pg.click(f".smp .seg a[data-k={x}]"), pg.evaluate("""({v: activeViewName(), id: sessionId, name: activeGame && activeGame.name, h: (document.getElementById('view-game').innerText.match(/チーム戦 .の陣/) || [''])[0], on: [...document.querySelectorAll('.smp .on')].map(a => a.dataset.k).join(), u: location.pathname, keep: window.__keep, n: activeGame && activeGame.rounds.length, y: scrollY})"""))[1]
            a = T("team"); ok("チーム戦へすぐ変わる", a["v"] == "game" and a["h"] and a["on"] == "team" and a["u"] == "/sample/team" and a["keep"], a)
            a = T("game"); n = a["n"]; ok("個人戦へすぐ変わる", a["v"] == "game" and a["name"] == "金曜の麻雀" and not a["h"] and a["on"] == "game" and a["u"] == "/sample/game" and a["keep"], a)
            pg.evaluate("""async () => { openSheet(-1); await new Promise(r => setTimeout(r, 200)); sheetSelected = [0,1,2,3]; renderSheetMembers(); renderSheetInputs(); ['450','280','190'].forEach((v, i) => { document.getElementById('si-' + i).value = v; }); autoFill(); await new Promise(r => setTimeout(r, 150)); submitRound(); }"""); pg.wait_for_timeout(900)
            a = T("me"); ok("マイページへすぐ変わる", a["v"] == "history" and a["on"] == "me" and a["u"] == "/sample/me" and a["keep"], a)
            a = T("game"); ok("入れた点数が残る", a["n"] == n + 1, a); T("me")
            pg.evaluate("joinSession('SampLeGm23')"); pg.wait_for_timeout(400); ok("アプリの中から開いてもタブの印が合う", pg.evaluate("document.querySelector('.smp .on').dataset.k") == "team")
            pg.go_back(); pg.wait_for_timeout(400); ok("「戻る」でマイページへ", pg.evaluate("activeViewName() + document.querySelector('.smp .on').dataset.k + window.__keep") == "historyme1")
            y = pg.evaluate("gameYears().length")
            ty = pg.evaluate("Object.values(appState.games.filter(g => g.settings.teamMode).reduce((o, g) => { const k = new Date(g.createdAt).getFullYear(); o[k] = (o[k] || 0) + 1; return o; }, {}))")
            ok("チーム戦が毎年何回かある", len(ty) >= 4 and sum(n >= 2 for n in ty) >= 4, ty)
            ok("成績が出る・4年分以上・はじめは全部の期間", "通算スコア" in pg.evaluate("document.getElementById('mp-me').innerText") and pg.evaluate("mpPeriod") == "all" and y >= 4, y)
        if k == "circle": ok("8人の名簿・60ゲーム", pg.evaluate("Object.keys(circleData.roster).length === 8 && Object.keys(circleSess).length === 60"))
        ok("本番のデータベース・ログインに1つも届かない", not db, db[:3]); ok("エラーなし", not er, er[:3])
        pg.goto(B + "/404.html"); ok("本物の保存は1文字も変わらない", pg.evaluate("JSON.stringify(Object.entries(localStorage).sort())") == before)
        ok("IndexedDBを作らない", pg.evaluate("indexedDB.databases().then(d => d.length)") == 0)
        if k == "game":
            pg.goto(B + "/sample/game"); pg.wait_for_timeout(1500); ok("開き直すと元のサンプルに戻る", pg.evaluate("activeGame.rounds.length") == n)
            pg.goto(B + "/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(600); ok("LPの入り口は1つで、ふつうのページはサンプルにならない", pg.evaluate("document.querySelectorAll('a.lp-try[href=\"/sample/game\"]').length === 1 && !window.MJ_SAMPLE && !document.querySelector('.smp')"))
        b.close()
    return out

with ThreadPoolExecutor(4) as ex: res = [x for r in ex.map(one, WANT) for x in r]
for c, n, i in res: print("PASS" if c else "FAIL", n, "" if c else i)
bad = [r for r in res if not r[0]]; print("SAMPLE TEST: ALL PASS" if not bad else f"SAMPLE TEST: {len(bad)} FAIL"); sys.exit(1 if bad else 0)

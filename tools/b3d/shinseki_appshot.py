# -*- coding: utf-8 -*-
"""「親戚16人でチーム戦」の最後に出すアプリの画面（スタブで動かす・本番には触らない・架空の16人、4人ずつの4チーム）。python tools/b3d/shinseki_appshot.py <出力フォルダ>"""
import json, functools, http.server, os, sys, threading
MJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MJ, "tools"))
from smoke_test import FIREBASE_STUB
from account_test import AUTH_STUB
from playwright.sync_api import sync_playwright
ROWJS = """() => { const c = document.querySelector('#team-card'), w = c.getBoundingClientRect().width; let L = [...c.querySelectorAll('*')].filter(e => e.offsetParent && /^(1|2|3|4)/.test(e.innerText.trim()) && /(赤牌|青天井|緑一色|大蜜柑|お父さん|お母さん|高校生|祖父母)/.test(e.innerText) && e.getBoundingClientRect().height < 90 && e.getBoundingClientRect().width > w * .8); L = L.filter(e => !L.some(q => q !== e && q.contains(e))); return L.map(e => { const r = e.getBoundingClientRect(); return [r.top + scrollY, r.height]; }); }"""      # チーム順位の行の (上, 高さ)
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); PORT = 8815; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from safe import VW, VH
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ)); srv.handle_error = lambda *a: None; threading.Thread(target=srv.serve_forever, daemon=True).start()
IDS = "() => [...document.querySelectorAll('[id^=\"si-\"]')].filter(e => e.offsetParent).map(e => e.id)"
NAMES = ["父", "けんじ", "たかし", "まさお", "母", "ゆみ", "さちこ", "りえ", "しょう", "みく", "だいち", "あかり", "ゆうと", "はな", "じいじ", "ばあば"]; PTS = [[23900, 32000, 25200, 18900], [32600, 5900, 37300, 24200], [24000, 35200, 16400, 24400], [16000, 24900, 33400, 25700], [23400, 13300, 15600, 47700], [11000, 51100, 20200, 17700], [35400, 33700, 12300, 18600], [46600, 22200, 19900, 11300], [35100, 36000, 10700, 18200], [18000, 26900, 27300, 27800], [19400, 28600, 26800, 25200], [34600, 2000, 30200, 33200], [25000, 6500, 30900, 37600], [27100, 18300, 30600, 24000], [2600, 33300, 39900, 24200]]
LAST = ("118", "247", "183")      # 最後の1試合（じいじがトップ → 中学生と祖父母のチームが1位に）
GF4 = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2)); FIN = [0, 7, 9, 14]
TABLES = [t for r in range(4) for t in [[4 * j + (m ^ GF4[j][r]) for j in range(4)] for m in range(4)] if t != FIN]      # 4試合×4卓。shinseki3d.py の seat_r と同じ組み方（ほかのチームの12人と1回ずつ当たる）。動画の4試合目の卓を最後に打つ
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=780 / VW, locale="ja-JP"); c.add_init_script("localStorage.setItem('__smoke_user', JSON.stringify({ uid: 'uidSHOT01', displayName: 'じいじ' }))")      # ログインしているのは、じいじ
    c.route("https://www.gstatic.com/firebasejs/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=(FIREBASE_STUB + AUTH_STUB) if "firebase-app-compat" in r.request.url else "/* stub */"))
    c.route(lambda u: not u.startswith(f"http://127.0.0.1:{PORT}") and not u.startswith("https://www.gstatic.com/firebasejs"), lambda r: r.abort())
    g = c.new_page(); g.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); g.wait_for_timeout(500); cap = lambda n: g.screenshot(path=os.path.join(OUT, n + ".png"))
    g.add_style_tag(content="#toast, .toast { display: none !important; }"); g.evaluate("showView('setup')"); g.evaluate("a => { setupMembers = a; renderMembers(); document.getElementById('s-name').value = 'お正月の親戚麻雀'; }", NAMES); g.wait_for_timeout(150)
    g.evaluate("""() => { setMatchType(true);
      setupTeams = ['お父さんチーム', 'お母さんチーム', '高校生チーム', '中学生と祖父母チーム'].map((name, k) => ({ name, members: [0, 1, 2, 3].map(m => k * 4 + m) })); initSetupTeamEditor(); }"""); g.wait_for_timeout(200); g.evaluate("() => { document.querySelector('#vs-team').scrollIntoView({block: 'start'}); window.scrollBy(0, -20); }"); g.wait_for_timeout(250); cap("teams")
    BOX = g.evaluate("""a => { const el = n => [...document.querySelectorAll('#s-team-editor *')].filter(e => e.offsetParent && e.textContent.trim() === n).sort((x, y) => y.getBoundingClientRect().height - x.getBoundingClientRect().height)[0]; return [0, 1, 2, 3].map(k => { const r = a.slice(k * 4, k * 4 + 4).map(n => el(n).getBoundingClientRect()), L = f => r.map(f); return [Math.min(...L(q => q.top)) - 3, Math.max(...L(q => q.bottom)) + 3, Math.min(...L(q => q.left)) - 3, Math.max(...L(q => q.right)) + 6]; }); }""", NAMES)      # 4チームの、名前が入る所（上・下・左・右）
    q = c.new_page(); q.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); q.wait_for_timeout(500); q.add_style_tag(content="#toast, .toast, .gnav, .fnav, .fab { display: none !important; }"); q.evaluate("showView('setup')")      # 家族と友人の8チーム（「何チームでも作れます」の場面）
    q.evaluate("a => { setupMembers = a; renderMembers(); }", "父 けんじ たかし 母 ゆみ りえ しょう みく だいち ゆうと はな じいじ そら かいと なお まゆ りく あおい さとし ともや えり ひろき かな しゅん".split()); q.evaluate("""() => { setMatchType(true); setupTeams = ['お父さんチーム', 'お母さんチーム', '高校生チーム', '中学生と祖父母チーム', '幼なじみチーム', '同級生チーム', 'サークルチーム', '職場の友人チーム'].map((name, k) => ({ name, members: [0, 1, 2].map(m => k * 3 + m) })); initSetupTeamEditor(); }"""); q.wait_for_timeout(300)
    y0 = q.evaluate("() => document.querySelector('#vs-team').getBoundingClientRect().top + scrollY - 20"); y1 = q.evaluate("() => { const e = [...document.querySelectorAll('button')].filter(x => x.offsetParent && x.textContent.includes('ランダム編成')).pop().getBoundingClientRect(); return e.bottom + scrollY + 60; }"); q.screenshot(path=os.path.join(OUT, "teams8.png"), full_page=True, clip={"x": 0, "y": y0, "width": VW, "height": y1 - y0}); q.close()
    g.evaluate("startGame()"); g.wait_for_function("() => document.querySelector('#view-share').classList.contains('active')", timeout=10000); g.evaluate("setTag(sessionId, 'play', 14)"); g.evaluate("showView('game')"); g.wait_for_timeout(300)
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
    def full(n): g.add_style_tag(content=".gnav, .fnav { visibility: hidden !important; }"); g.evaluate("window.scrollTo(0,0)"); g.wait_for_timeout(500); g.screenshot(path=os.path.join(OUT, n + ".png"), full_page=True); print(n, g.evaluate("() => document.querySelector('#team-card').innerText.replace(/\\n+/g, '/').slice(0, 170)"))
    g.add_style_tag(content="#team-card *{word-break:auto-phrase}")      # 長いチーム名が「チ／ーム」で折れないように（撮る時だけ。言葉の切れ目で折る）
    full("before"); rows0 = g.evaluate(ROWJS); ids = pick(FIN, True); CHIP = g.evaluate("a => a.map(n => { const e = [...document.querySelectorAll('#sheet-members *, .sheet *')].filter(x => x.offsetParent && x.children.length < 3 && x.textContent.trim() === n)[0]; if (!e) return null; const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })", [NAMES[i] for i in FIN]); n = 0; SCB = "document.querySelector('#score-sheet .sheet-box')"; mx = g.evaluate(f"() => {SCB}.scrollHeight - {SCB}.clientHeight")      # 打つ欄が4人とも見えるように、下まで送る（送る途中の絵も2枚撮る）
    for k in (1, 2, 3): g.evaluate(f"v => {{ {SCB}.scrollTop = v; }}", mx * k / 3); g.wait_for_timeout(80); (cap(f"scr{k}") if k < 3 else None)
    rc = lambda s: g.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }", s)
    META = {"box": BOX, "field": [rc("#" + i) for i in ids], "chip": CHIP}
    for k, v in enumerate(LAST):
        for q in range(len(v)): g.evaluate("([id, v]) => { const e = document.getElementById(id); e.focus({preventScroll: true}); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", [ids[k], v[:q + 1]]); g.wait_for_timeout(60); cap(f"type{n:02d}"); n += 1
    META["auto"] = rc("#auto-btn"); g.evaluate("autoFill()"); g.evaluate("() => [...document.querySelectorAll('button')].filter(x => x.offsetParent && x.textContent.trim() === '入力完了').pop().scrollIntoView({block: 'end'})"); g.wait_for_timeout(300); cap("filled"); META["ok"] = g.evaluate("() => { const e = [...document.querySelectorAll('button')].filter(x => x.offsetParent && x.textContent.trim() === '入力完了').pop().getBoundingClientRect(); return [e.x + e.width / 2, e.y + e.height / 2]; }"); g.evaluate("submitRound()"); g.wait_for_timeout(1500); full("after"); META["vw"] = VW; META["rows0"] = rows0; META["rows"] = g.evaluate(ROWJS); META["top"] = g.evaluate("() => { const f = s => { const e = document.querySelector(s); return e && e.offsetParent ? e.getBoundingClientRect().top + scrollY : null; }; return { team: f('#team-card'), rank: f('#team-card + .card'), chart: f('#chart-card') }; }"); json.dump(META, open(os.path.join(OUT, "meta.json"), "w")); print(META)
    print(g.evaluate("() => [...document.querySelectorAll('#view-game .card, #view-game [id$=\"-card\"]')].filter(e => e.offsetParent).map(e => e.id + ':' + e.innerText.slice(0, 24).replace(/\\n/g, '/'))"))
    for n, s in (("team", "#team-card"), ("rank", "#team-card + .card"), ("stats", "#rank-card")):
        assert g.evaluate("s => { const e = document.querySelector(s); if (!e || !e.offsetParent) return false; e.scrollIntoView({block: 'start'}); window.scrollBy(0, -20); return true; }", s), s
        g.wait_for_timeout(300); cap(n)
    b.close()
print("ok", sorted(os.listdir(OUT)))

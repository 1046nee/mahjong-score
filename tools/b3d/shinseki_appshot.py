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
NAMES = ["父", "けんじ", "たかし", "まさお", "母", "ゆみ", "さちこ", "りえ", "しょう", "みく", "だいち", "あかり", "ゆうと", "はな", "じいじ", "ばあば"]; PTS = [[42300, 28100, 18600, 11000], [9800, 31200, 38900, 20100], [25600, 14300, 15400, 44700], [22400, 48100, 20300, 9200], [19800, 17700, 28900, 33600], [36700, 24100, 8200, 31000], [27400, 10900, 31800, 29900], [21500, 30200, 35400, 12900]]
LAST = ("118", "247", "183")      # 最後の1試合（じいじがトップ → 中学生と祖父母のチームが1位に）
TABLES = [[(m + k * r) % 4 + 4 * k for k in range(4)] for r in (0, 1) for m in range(4)]      # どの卓も、4チームから1人ずつ
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=780 / VW, locale="ja-JP"); c.add_init_script("localStorage.setItem('__smoke_user', JSON.stringify({ uid: 'uidSHOT01', displayName: 'じいじ' }))")      # ログインしているのは、じいじ
    c.route("https://www.gstatic.com/firebasejs/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=(FIREBASE_STUB + AUTH_STUB) if "firebase-app-compat" in r.request.url else "/* stub */"))
    c.route(lambda u: not u.startswith(f"http://127.0.0.1:{PORT}") and not u.startswith("https://www.gstatic.com/firebasejs"), lambda r: r.abort())
    g = c.new_page(); g.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); g.wait_for_timeout(500); cap = lambda n: g.screenshot(path=os.path.join(OUT, n + ".png"))
    g.add_style_tag(content="#toast, .toast { display: none !important; }"); g.evaluate("showView('setup')"); g.evaluate("a => { setupMembers = a; renderMembers(); document.getElementById('s-name').value = 'お正月の親戚麻雀'; }", NAMES); g.wait_for_timeout(150)
    g.evaluate("""() => { setMatchType(true);
      setupTeams = ['お父さんチーム', 'お母さんチーム', '高校生チーム', '中学生と祖父母チーム'].map((name, k) => ({ name, members: [0, 1, 2, 3].map(m => k * 4 + m) })); initSetupTeamEditor(); }"""); g.wait_for_timeout(200); g.evaluate("() => { document.querySelector('#vs-team').scrollIntoView({block: 'start'}); window.scrollBy(0, -20); }"); g.wait_for_timeout(250); cap("teams")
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
    full("before"); rows0 = g.evaluate(ROWJS); ids = pick([0, 6, 8, 14], True); n = 0; rc = lambda s: g.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }", s)
    META = {"field": [rc("#" + i) for i in ids], "chip": g.evaluate("a => a.map(n => { const e = [...document.querySelectorAll('#sheet-members *, .sheet *')].filter(x => x.offsetParent && x.children.length < 3 && x.textContent.trim() === n)[0]; if (!e) return null; const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })", [NAMES[i] for i in (0, 6, 8, 14)])}
    for k, v in enumerate(LAST):
        for q in range(len(v)): g.evaluate("([id, v]) => { const e = document.getElementById(id); e.focus({preventScroll: true}); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", [ids[k], v[:q + 1]]); g.wait_for_timeout(60); cap(f"type{n:02d}"); n += 1
    g.evaluate("autoFill()"); g.evaluate("() => [...document.querySelectorAll('button')].filter(x => x.offsetParent && x.textContent.trim() === '入力完了').pop().scrollIntoView({block: 'end'})"); g.wait_for_timeout(300); cap("filled"); META["ok"] = g.evaluate("() => { const e = [...document.querySelectorAll('button')].filter(x => x.offsetParent && x.textContent.trim() === '入力完了').pop().getBoundingClientRect(); return [e.x + e.width / 2, e.y + e.height / 2]; }"); g.evaluate("submitRound()"); g.wait_for_timeout(1500); full("after"); META["vw"] = VW; META["rows0"] = rows0; META["rows"] = g.evaluate(ROWJS); META["top"] = g.evaluate("() => { const f = s => { const e = document.querySelector(s); return e && e.offsetParent ? e.getBoundingClientRect().top + scrollY : null; }; return { team: f('#team-card'), rank: f('#team-card + .card'), chart: f('#chart-card') }; }"); json.dump(META, open(os.path.join(OUT, "meta.json"), "w")); print(META)
    print(g.evaluate("() => [...document.querySelectorAll('#view-game .card, #view-game [id$=\"-card\"]')].filter(e => e.offsetParent).map(e => e.id + ':' + e.innerText.slice(0, 24).replace(/\\n/g, '/'))"))
    for n, s in (("team", "#team-card"), ("rank", "#team-card + .card"), ("stats", "#rank-card")):
        assert g.evaluate("s => { const e = document.querySelector(s); if (!e || !e.offsetParent) return false; e.scrollIntoView({block: 'start'}); window.scrollBy(0, -20); return true; }", s), s
        g.wait_for_timeout(300); cap(n)
    b.close()
print("ok", sorted(os.listdir(OUT)))

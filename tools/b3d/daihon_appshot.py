# -*- coding: utf-8 -*-
"""「そこで、まじゃすこ」シリーズ（daihon.py の台本）に出すアプリの画面。本物をスタブで動かして撮る（本番には触らない・名前は架空）。
  python3 tools/b3d/daihon_appshot.py <shokuba|gonin|sasou|line|machine|saikyo|chip|shukei> <出力フォルダ>
shokuba=10チーム×4人（10卓×2試合）／gonin=5人／sasou=8人＋仲間ページ／line=仲間ページ（ログインなしで開く人の目線）。名前と点数は、動画の手書きの表（sheet_hook）と同じ物を使う
"""
import datetime, functools, http.server, json, os, random, sys, threading
MJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MJ, "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smoke_test import FIREBASE_STUB
from account_test import AUTH_STUB
from playwright.sync_api import sync_playwright
from safe import VW, VH, SHOT_JS
KIND, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True); PORT = 8820 + ["shokuba", "gonin", "sasou", "line", "machine", "saikyo", "chip", "shinka", "hai", "tenbo", "shukei", "tabi", "sekai"].index(KIND)
TEAMS = [("若手チーム", "小林 中村 山本 加藤"), ("課長チーム", "吉田課長 山田課長 松本課長 井上課長"), ("部長チーム", "木村部長 林部長 斎藤部長 清水部長"), ("社長・副社長チーム", "社長 専務 副社長 常務"), ("総務チーム", "山崎 森 阿部 池田"), ("営業チーム", "橋本 山下 石川 中島"), ("開発チーム", "前田 藤田 小川 岡田"), ("経理チーム", "後藤 長谷川 村上 近藤"), ("広報チーム", "石井 坂本 遠藤 青木"), ("人事チーム", "藤井 西村 福田 太田")]
NAMES = {"shokuba": [n for _, m in TEAMS for n in m.split()], "gonin": "はると みさき けんた あおい りく".split(), "sasou": "そうた れん ひまり ゆうま さくら だいき ほのか いつき".split(), "line": "ゆうすけ まなみ こうへい りさ".split(), "machine": "はるか ゆうと みなみ そうた".split(), "shinka": "はるか ゆうと みなみ そうた".split(), "hai": "あなた みなみ ゆうと そうた".split(), "tenbo": "あなた みなみ ゆうと そうた".split(), "tabi": "あなた みなみ ゆうと そうた".split(), "sekai": "Emma あなた ルーカス Mei".split(), "shukei": "けいた みなみ ゆうと そうた".split(), "saikyo": "小林 森 吉田課長 木村部長".split(), "chip": "もも たくみ れん ひなた".split()}[KIND]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ)); srv.handle_error = lambda *a: None; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = random.Random(11)
def sc(p):      # アプリの標準（25,000点持ち・30,000点返し・順位点10-30）のスコア
    o = sorted(range(4), key=lambda i: -p[i]); return [(p[i] - 300) / 10 + (50, 10, -10, -30)[o.index(i)] for i in range(4)]
def search(make, ok, n=6000):
    """動画の話に合う結果になる点数の並びを、種を変えながら探す。make()＝[(卓, 点), …]・ok(その並び)＝合うか"""
    global R
    for q in range(n):
        R = random.Random(q); L = make()
        if ok(L): print("種", q); return L
    raise SystemExit("合う並びが無い")
def total(L, key=lambda i: i):
    o = {}
    for T, p in L:
        for i, v in zip(T, sc(p)): o[key(i)] = o.get(key(i), 0) + v
    return o
def four_pts(bias=(0, 0, 0, 0)):
    """合計 100,000 点の、それらしい4人の点数（百点単位で返す）。bias＝勝ちやすさ"""
    while True:
        a = [R.gauss(250 + b, 95) for b in bias]; k = 1000 / sum(a); a = [round(x * k) for x in a]; a[3] += 1000 - sum(a)
        if len({*a}) == 4 and min(a) > 15 and max(a) < 560: return a
ROUND = "async a => { openSheet(-1); await new Promise(r => setTimeout(r, 15)); sheetSelected = a.s; renderSheetMembers(); renderSheetInputs(); a.p.forEach((v, i) => { document.getElementById('si-' + i).value = v; }); autoFill(); submitRound(); await new Promise(r => setTimeout(r, 30)); }"
def play(g, table, pts):      # 席は名前の順に並ぶので、点もその順に並べ直す
    s = sorted(table); g.evaluate(ROUND, {"s": s, "p": [str(pts[table.index(i)]) for i in s[:3]]})
def at(g, sel, name, dy=-20):
    assert g.evaluate("([s, dy]) => { const e = document.querySelector(s); if (!e || !e.offsetParent) return false; window.scrollTo({top: e.getBoundingClientRect().top + window.scrollY + dy, behavior: 'instant'}); return true; }", [sel, dy]), sel
    g.wait_for_timeout(350); g.screenshot(path=os.path.join(OUT, name + ".png"))
def setup(g, names, title, teams=None):
    g.evaluate("showView('setup')"); g.evaluate("applyMode(4)"); g.evaluate("a => { setupMembers = a.m; renderMembers(); document.getElementById('s-name').value = a.n; }", {"m": names, "n": title}); g.wait_for_timeout(150)
    if teams: g.evaluate("t => { setMatchType(true); setupTeams = t; initSetupTeamEditor(); }", teams); g.wait_for_timeout(200)
def start(g, me=0):
    g.evaluate("startGame()"); g.wait_for_function("() => document.querySelector('#view-share').classList.contains('active')", timeout=10000); g.evaluate("m => setTag(sessionId, 'play', m)", me); g.evaluate("showView('game')"); g.wait_for_timeout(300)
MT = {"vw": VW}      # 押す所・行の場所（アプリの画面の px）。meta.json に残し、クリップの側で指の丸と枠を置く
RC = "s => { const e = typeof s === 'string' ? document.querySelector(s) : s, r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }"
ROWS_ = "s => [...document.querySelectorAll(s)].filter(e => e.offsetParent).slice(0, 8).map(e => { const r = e.getBoundingClientRect(); return [r.top, r.height]; })"
def typed(g, table, pts, name="in"):
    """点数を入れる画面を、選ぶ前・4人を選んだ所・3人分を入れた所・計算ずみの4枚に"""
    cap = lambda n: g.screenshot(path=os.path.join(OUT, n + ".png")); g.evaluate("openSheet(-1)"); g.wait_for_timeout(300); [g.evaluate("i => toggleSheetMember(i)", i) for i in g.evaluate("() => [...sheetSelected]")]; g.wait_for_timeout(200); cap(name + "_pick0")
    MT[name + "_chip"] = g.evaluate("a => a.map(n => { const e = [...document.querySelectorAll('#sheet-members *, .sheet *')].filter(x => x.offsetParent && x.children.length < 3 && x.textContent.trim() === n)[0]; if (!e) return null; const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })", [NAMES[i] for i in table])
    for n_, i in enumerate(table): g.evaluate("i => toggleSheetMember(i)", i); g.wait_for_timeout(120); (cap(f"{name}_pick{n_ + 1}") if n_ < 3 else None)
    g.wait_for_timeout(150); cap(name + "_pick4"); ids = g.evaluate("() => [...document.querySelectorAll('[id^=\"si-\"]')].filter(e => e.offsetParent).map(e => e.id)"); s = sorted(table); p = [pts[table.index(i)] for i in s]; assert len(ids) == 4, ids
    MT[name + "_field"] = [g.evaluate(RC, "#" + i) for i in ids]; n_ = 0
    for k in range(3):      # 1字ずつ（クリップの側で、打っているように見せる）
        for q in range(len(str(p[k]))): g.evaluate("([id, v]) => { const e = document.getElementById(id); e.focus({preventScroll: true}); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", [ids[k], str(p[k])[:q + 1]]); g.wait_for_timeout(50); cap(f"{name}_t{n_:02d}"); n_ += 1
    MT[name + "_n"] = n_; g.wait_for_timeout(250); cap(name + "_typed"); g.evaluate("autoFill()"); g.wait_for_timeout(300); g.evaluate("() => { const b = [...document.querySelectorAll('button')].filter(x => x.offsetParent && x.textContent.trim() === '入力完了').pop(); if (b) b.scrollIntoView({block: 'end'}); }"); g.wait_for_timeout(250); MT[name + "_ok"] = g.evaluate("() => { const e = [...document.querySelectorAll('button')].filter(x => x.offsetParent && x.textContent.trim() === '入力完了').pop().getBoundingClientRect(); return [e.x + e.width / 2, e.y + e.height / 2]; }"); cap(name + "_filled"); g.evaluate("submitRound()"); g.wait_for_timeout(700)
HIDE = "#toast, .toast, .fab, .fnav, .gnav, .ft { display: none !important; }"      # .ft＝サイト共通の足もと（外のアイコンが読めず、壊れた画像の印が出る）
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=780 / VW, locale="ja-JP", timezone_id="Asia/Tokyo"); c.add_init_script(SHOT_JS)
    c.add_init_script("if (!localStorage.getItem('__nologin')) localStorage.setItem('__smoke_user', JSON.stringify({ uid: 'uidSHOT01', displayName: %s }))" % json.dumps(NAMES[0]))
    c.route("https://www.gstatic.com/firebasejs/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=(FIREBASE_STUB + AUTH_STUB) if "firebase-app-compat" in r.request.url else "/* stub */"))
    c.route(lambda u: not u.startswith(f"http://127.0.0.1:{PORT}") and not u.startswith("https://www.gstatic.com/firebasejs"), lambda r: r.abort())
    g = c.new_page(); g.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); g.wait_for_timeout(500); g.add_style_tag(content=HIDE); log = lambda s: g.evaluate("s => { const e = document.querySelector(s); return e ? e.innerText.replace(/\\n+/g, '/').slice(0, 230) : null; }", s)
    if KIND in ("machine", "shinka", "hai", "tenbo", "shukei", "tabi", "sekai"):      # 点数計算マシン: 4人・1試合。45,000・30,000・17,000・8,000 → +65.0・+10.0・-23.0・-52.0
        setup(g, NAMES, "世界の友達と" if KIND == "sekai" else "いつもの麻雀"); start(g, 0); g.add_style_tag(content=HIDE); typed(g, [0, 1, 2, 3], [450, 300, 170, 80] if KIND == "machine" else [506, 154, 198, 142] if KIND == "hai" else [326, 312, 189, 173] if KIND == "tenbo" else [380, 260, 200, 160] if KIND == "tabi" else [402, 287, 198, 113] if KIND == "sekai" else [287, 412, 98, 203] if KIND == "shukei" else [312, 243, 185, 260]); MT["rows"] = g.evaluate(ROWS_, "#view-game .score-card"); json.dump(MT, open(os.path.join(OUT, "meta.json"), "w"), ensure_ascii=False); g.wait_for_timeout(500); g.evaluate("window.scrollTo(0, 0)"); g.wait_for_timeout(300); g.screenshot(path=os.path.join(OUT, "rank.png")); KIND == "shukei" and ([typed(g, [0, 1, 2, 3], q) for q in ([352, 181, 264, 203], [198, 305, 421, 76], [244, 268, 155, 333], [391, 222, 97, 290], [263, 347, 188, 202])], g.wait_for_timeout(500), g.evaluate("window.scrollTo(0, 0)"), g.wait_for_timeout(300), g.screenshot(path=os.path.join(OUT, "rireki.png"), full_page=True)); print(g.evaluate("() => document.querySelector('.view.active, #view-game').innerText.slice(0, 600)")); b.close(); sys.exit(0)
    if KIND == "chip":      # チップありの麻雀: スコア1位＝たくみ・チップ1位＝れん（スコアはラス）・合わせた1位＝もも（どちらも2位）。スコア1pt＝50G・チップ1枚＝100G（アプリのはじめの値）
        AT = lambda sel, n, dy=-150: at(g, sel, n, dy); g.evaluate("showView('setup')"); g.evaluate("applyMode(4)"); g.evaluate("a => { setupMembers = a; renderMembers(); document.getElementById('s-name').value = 'いつもの4人'; }", NAMES); g.wait_for_timeout(200)
        g.evaluate("() => { let e = document.getElementById('s-bonus'); while (e && e !== document.body) { if (e.tagName === 'DETAILS') e.open = true; if (getComputedStyle(e).display === 'none') e.style.display = 'block'; e = e.parentElement; } }"); AT("#s-bonus", "new0") if g.evaluate("!!document.getElementById('s-bonus').offsetParent") else None
        for i in ("s-bonus", "s-g"): g.evaluate("i => { const e = document.getElementById(i); if (!e.checked) e.click(); }", i); g.wait_for_timeout(250)
        print("設定", g.evaluate("() => ['s-g-rate', 's-g-chip'].map(i => document.getElementById(i).value)")); g.evaluate("() => { document.getElementById('s-g').closest('.opt-item').id = 'optg'; }"); AT("#s-bonus", "new"); AT("#s-g-rate-seg", "omosa", -330); MT["seg"] = g.evaluate("() => ['s-g-rate-seg', 's-g-chip-seg'].map(i => { const r = document.getElementById(i).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })")
        start(g, 0); g.add_style_tag(content=HIDE); L = search(lambda: [([0, 1, 2, 3], four_pts([20, 45, -55, -10])) for _ in range(6)], lambda L: (lambda t: 26 < t[0] < 44 and 12 < t[1] - t[0] < 25 and -34 < t[3] < -14 and t[2] < -44)(total(L)), 200000)
        G_ = [9, -7, 14, -16]; C = []      # 6試合の、チップの増減（合計 もも+9・たくみ-7・れん+14・ひなた-16。1試合ごとに合計0）
        for r in range(6): q = [round(v * (r + 1) / 6) - round(v * r / 6) + (R.randrange(-2, 3) if r < 5 else 0) for v in G_]; C.append(q)
        for q in C[:5]: q[3] -= sum(q)
        C[5] = [G_[k] - sum(q[k] for q in C[:5]) for k in range(4)]; assert sum(C[5]) == 0 and all(sum(q) == 0 for q in C); print("チップの増減", C)
        CH = "async a => { openSheet(-1); await new Promise(r => setTimeout(r, 30)); a.p.forEach((v, i) => { const e = document.getElementById('si-' + i); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }); autoFill(); setSheetTab('chips'); a.c.forEach((d, k) => { const e = document.getElementById('ce-' + k); e.value = chipBaseline(sheetOrder[k]) + d; onChipEndInput(k); }); if (a.go) { submitRound(); await new Promise(r => setTimeout(r, 60)); } }"
        for n_, ((T, p_), q) in enumerate(zip(L, C)):
            if n_ == 5: g.evaluate(CH, {"p": [str(v) for v in p_[:3]], "c": q, "go": False}); g.wait_for_timeout(300); g.screenshot(path=os.path.join(OUT, "in_chip.png")); g.evaluate("submitRound()"); g.wait_for_timeout(600)
            else: g.evaluate(CH, {"p": [str(v) for v in p_[:3]], "c": q, "go": True})
        g.evaluate("window.scrollTo(0, 0)")
        for m_, n_ in (("score", "g_score"), ("chips", "g_chip"), ("g", "g_all")): g.evaluate("m => { const b = [...document.querySelectorAll('#view-game .seg button, #view-game [role=tab]')].filter(e => e.offsetParent && e.textContent.trim() === ({score: 'スコア', chips: 'チップ', g: 'G'})[m])[0]; b.click(); }", m_); g.wait_for_timeout(450); g.evaluate("window.scrollTo(0, 0)"); g.wait_for_timeout(150); g.screenshot(path=os.path.join(OUT, n_ + ".png")); MT[n_] = g.evaluate(ROWS_, "#view-game .score-card"); print(m_, g.evaluate("() => [...document.querySelectorAll('#view-game .score-card')].filter(e => e.offsetParent).map(e => e.innerText.replace(/\\n+/g, '/')).join(' | ').slice(0, 400)"))
        json.dump(MT, open(os.path.join(OUT, "meta.json"), "w"), ensure_ascii=False); b.close(); sys.exit(0)
    if KIND == "shokuba":
        g.evaluate("() => { const st = document.createElement('style'); st.textContent = '#team-card *{word-break:auto-phrase}'; document.head.appendChild(st); }")
        setup(g, NAMES, "社内麻雀大会", [{"name": n, "members": [k * 4 + m for m in range(4)]} for k, (n, _) in enumerate(TEAMS)]); at(g, "#vs-team", "calc"); start(g)
        # 卓: 3D（shokuba3d.py）と同じ席。1試合目は t=(k-o)%10、2試合目は t=(k-3o)%10 ＝ どの卓も4チームから1人ずつ
        PM = {3: (3, 0, 1, 2)}; T1 = [[((t + o) % 10) * 4 + o for o in range(4)] for t in range(10)]; T2 = [[((t + 3 * o) % 10) * 4 + PM.get((t + 3 * o) % 10, (0, 1, 2, 3))[o] for o in range(4)] for t in range(10)]; T2 = T2[1:] + T2[:1]      # 最後の1卓に、新人の小林と社長が同席する
        bias = {0: 45, 3: 45, 4: 0, 1: 8}; star = 16; tm = lambda i: i // 4      # 若手が社長チームを最後に抜く・個人の1位は、総務の山崎
        def ok(L): x, y, k = total(L[:-1], tm), total(L, tm), total(L); return max(x, key=x.get) == 3 and max(y, key=y.get) == 0 and sorted(y, key=y.get)[-2] == 3 and max(k, key=k.get) == star and y[0] - y[3] < 40
        L = search(lambda: [(T, four_pts([bias.get(i // 4, 0) + (110 if i == star else 0) for i in T])) for T in T1 + T2], ok)
        for T, p_ in L[:-1]: play(g, T, p_)
        g.evaluate("window.scrollTo(0, 0)"); g.wait_for_timeout(300); print("前", log("#team-card")); META = {"vw": VW}; ROWS = "s => [...document.querySelectorAll(s)].slice(0, 5).map(e => { const r = e.getBoundingClientRect(); return [r.top, r.height]; })"; at(g, "#team-card", "team0"); META["team0"] = g.evaluate(ROWS, "#team-card .score-card"); typed(g, *L[-1]); print("後", log("#team-card")); at(g, "#team-card", "team"); META["team"] = g.evaluate(ROWS, "#team-card .score-card"); print("個人", log("#team-card + .card")); at(g, "#team-card + .card", "kojin")
        # 前のスクリーンに映す順位（本物の画面の部品を、横長で撮る。1600x850。字は、スクリーンが画面の幅の8割に映る時に読める大きさ）
        d_ = b.new_context(viewport={"width": 440, "height": 234}, device_scale_factor=1600 / 440); d_.add_init_script(SHOT_JS); w_ = d_.new_page(); w_.set_content(g.evaluate("""() => '<base href="' + location.origin + '/">' + [...document.querySelectorAll('style')].map(e => e.outerHTML).join('') + '<style>.edit-tab, .card-toggle, .cd-tg, #team-card button { display: none !important; }</style><body style="background:#fff;padding:0"><div style="display:flex;align-items:center;gap:8px;padding:5px 14px;border-bottom:3px solid #177083"><img src="/assets/favicon.png" width=26 height=26><b style="font-size:20px;color:#177083">まじゃすこ</b><span style="font-size:15px;font-weight:800;margin-left:auto">社内麻雀大会</span></div><div id="view-game" class="view zone active" style="display:block;min-height:0"><div class="game-body" style="margin-top:0;padding:0;border-radius:0;box-shadow:none">' + document.querySelector('#team-card').outerHTML + '</div></div></body>'""")); w_.wait_for_timeout(600); w_.screenshot(path=os.path.join(OUT, "mj_rank.png")); d_.close()
        # 同じチームの2人目を選んだ時の知らせ（隠している toast を、最後の1枚だけ出す）: 選ぶ前 → 小林 → 中村を押すと断られる
        g.evaluate("window.scrollTo(0, 0)"); g.evaluate("openSheet(-1)"); g.wait_for_timeout(300); [g.evaluate("i => toggleSheetMember(i)", i) for i in g.evaluate("() => [...sheetSelected]")]; g.wait_for_timeout(150); META["chip"] = g.evaluate("() => ['小林', '中村'].map(n => { const r = [...document.querySelectorAll('#sheet-members button, #sheet-members .sel-chip, .member-chip')].concat([...document.querySelectorAll('button')]).find(e => e.offsetParent && e.textContent.trim() === n).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })"); g.screenshot(path=os.path.join(OUT, "same0.png"))
        g.evaluate("toggleSheetMember(0)"); g.wait_for_timeout(200); g.screenshot(path=os.path.join(OUT, "same1.png")); g.evaluate("toggleSheetMember(1)"); print("選べた人", g.evaluate("() => [...sheetSelected]")); g.add_style_tag(content="#toast, .toast { display: block !important; }"); g.wait_for_timeout(350); META["toast"] = g.evaluate("() => { const r = document.getElementById('toast').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }"); g.screenshot(path=os.path.join(OUT, "same2.png")); g.evaluate("closeSheet && closeSheet()")
        # 同点: 35,000点が2人（表計算の画面 ss_tie と同じ点数）。別のゲームに1試合だけ入れて、4人のスコアを大きく見せる
        g = c.new_page(); g.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); g.wait_for_timeout(500); g.add_style_tag(content=HIDE); setup(g, ["小林", "吉田課長", "木村部長", "社長"], "社内麻雀大会 1卓"); start(g); play(g, [0, 1, 2, 3], [350, 350, 200, 100]); g.wait_for_timeout(400); g.evaluate("window.scrollTo(0, 0)"); g.wait_for_timeout(200); g.screenshot(path=os.path.join(OUT, "tie.png")); META["tie"] = g.evaluate(ROWS, "#view-game .score-card"); print("同点", log("#view-game")); json.dump(META, open(os.path.join(OUT, "meta.json"), "w"), ensure_ascii=False)
        q = c.new_page(); q.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); q.wait_for_timeout(400); open(os.path.join(OUT, "qr.svg"), "w", encoding="utf-8").write(q.evaluate("qrSvg('https://majasco.jp/')"))
    if KIND == "gonin":
        setup(g, NAMES, "いつもの5人"); at(g, "#s-name", "calc", -120); start(g, 4)
        def ok(L): x, y = total(L[:-1]), total(L); z = sorted(y.values()); return max(y, key=y.get) == 4 and z[-1] - z[-2] < 25 and z[-1] < 75 and z[0] > -75
        L = search(lambda: [([i for i in range(5) if i != (r + 1) % 5], four_pts([18 if i == 4 else 0 for i in range(5) if i != (r + 1) % 5])) for r in range(10)], ok)      # 1人ずつ交代で見る（10試合＝全員が8回打つ）。最後の1試合を、画面に打ちこむ
        for T, p_ in L[:-1]: play(g, T, p_)
        typed(g, *L[-1]); g.evaluate("window.scrollTo(0, 0)"); g.wait_for_timeout(300); g.screenshot(path=os.path.join(OUT, "rank.png")); MT["rank"] = g.evaluate(ROWS_, "#view-game .score-card"); print(log("#view-game")); at(g, "#rank-card", "seiseki"); print(log("#rank-card"))
    if KIND in ("sasou", "line", "saikyo"):
        made = []; n = len(NAMES); DAYS = [f"{y}-{m:02d}-{d:02d}T18:00" for y, m, d in ((2025, 1, 11), (2025, 2, 22), (2025, 4, 5), (2025, 5, 17), (2025, 6, 28), (2025, 8, 9), (2025, 9, 20), (2025, 11, 1), (2025, 12, 13), (2026, 1, 24), (2026, 3, 7), (2026, 4, 18), (2026, 5, 30), (2026, 7, 11), (2026, 8, 22), (2026, 10, 3), (2026, 11, 14), (2026, 12, 20))]
        if KIND == "line": DAYS = [f"{datetime.date(2025, 4, 13) + datetime.timedelta(days=14 * k)}T18:00" for k in range(45)]      # 写真の枚数（talk_shot.py の many）と同じ45ゲーム
        if KIND == "saikyo": DAYS = [f"2026-{m:02d}-{d:02d}T19:00" for m, d in ((1, 17), (2, 28), (4, 11), (5, 30), (7, 18), (9, 5), (10, 24), (12, 12))]
        def hajime():      # いちばん強いのは、だれ？: 部長は 1着12・3着2・ラス16（30試合）で、ちょうど -128.0。小林はラスが少なくて通算1位。トップ率は部長が1番
            K = [k for k in range(8) for _ in range(4 if k < 7 else 2)]; me = [0] * 12 + [2] * 2 + [3] * 16; R.shuffle(me); o = []
            for k, r_ in zip(K, me):
                q = [r for r in range(4) if r != r_]; w = [0, 1, 2]; R.shuffle(w)
                if r_ != 3 and w[2] == 0 and R.random() < .8: w[2], w[1] = w[1], w[2]      # 小林は、ラスになりにくい
                rk = [q[w.index(i)] for i in range(3)] + [r_]
                while True:
                    v = sorted((max(20, R.gauss(m_, 45)) for m_ in (410, 290, 200, 100)), reverse=True); t = sum(v); v = [round(x * 1000 / t) for x in v]; v[1] += 1000 - sum(v)
                    if v[0] > v[1] > v[2] > v[3] > 0: break
                o.append([k, [0, 1, 2, 3], [v[r] for r in rk]])
            d = round((-128.0 - sum(sc(p)[3] for _, _, p in o)) * 10)      # ずれを、部長の点を100点ずつ動かして合わせる（順位は変えない）
            for _ in range(4000):
                if d == 0: break
                p = R.choice(o)[2]; e = 1 if d > 0 else -1; j = R.randrange(3); n_ = p[:]; n_[3] += e; n_[j] -= e; same = sorted(range(4), key=lambda i: -p[i]) == sorted(range(4), key=lambda i: -n_[i])
                if same and len({*n_}) == 4 and min(n_) > 0 and max(n_) < 620: p[:] = n_; d -= e
            return o
        def plan():
            if KIND == "saikyo": return hajime()
            o = []
            for k in range(len(DAYS)):
                L = 4 if KIND == "line" or k < 4 else min(n, 4 + (k - 3)); T8 = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 4, 5], [2, 3, 6, 7], [0, 2, 5, 7], [1, 3, 4, 6]]
                for r in range(6 if L == 8 else 4): T = T8[r] if L == 8 else [i for i in range(L) if i not in [(r + q) % L for q in range(L - 4)]]; w = 75 if k > 18 else 30; o.append((k, T, four_pts(((w - 10, 0, 85, 0) if R.random() < .8 else (w + 10, 0, -110, 0)) if KIND == "line" else (0,) * 4)))      # LINE: 主役は平均着順が1位で、こうへいにだけ少し負け越す
            return o
        def ok(L):      # LINE の話: 主役（ゆうすけ）は平均着順が1位で2.3着より良い・ここ1年はもっと良い・こうへいにだけ負け越し
            if KIND == "saikyo": t = total([(T, p) for _, T, p in L]); top = [sum(p[i] == max(p) for _, _, p in L) for i in range(4)]; las = [sum(p[i] == min(p) for _, _, p in L) for i in range(4)]; return abs(t[3] + 128) < .05 and sorted(t, key=t.get)[::-1] == [0, 1, 2, 3] and 60 < t[0] < 190 and t[2] < t[1] - 8 and t[2] > -70 and top[3] == 12 and max(top[:3]) <= 8 and las[0] == min(las) and max(p[3] for _, _, p in L) < max(max(p[:3]) for _, _, p in L)
            if KIND != "line": return True
            rk = lambda p, j: 1 + sum(v > p[j] for v in p); av = lambda i, X: sum(rk(p, T.index(i)) for _, T, p in X) / len(X); Y = [x for x in L if DAYS[x[0]] > "2025-12-23"]; w = [sum(p[0] > p[j] for _, T, p in L) for j in (1, 2, 3)]; N = len(L); A = [av(i, L) for i in range(4)]
            return A[0] == min(A) and 2.10 < A[0] < 2.28 and av(0, Y) < A[0] - .08 and w[1] < N * .48 and w[0] > N * .54 and w[2] > N * .54 and max(A) < 2.95
        PL = search(plan, ok)
        for k, day in enumerate(DAYS):
            mem = list(range(4)) if KIND in ("line", "saikyo") or k < 4 else list(range(min(n, 4 + (k - 3)))); T8 = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 4, 5], [2, 3, 6, 7], [0, 2, 5, 7], [1, 3, 4, 6]]; L = len(mem)      # さそう方法は、4人から始まって、少しずつ8人に増える
            setup(g, [NAMES[i] for i in mem], "いつもの麻雀"); start(g, 0); g.add_style_tag(content=HIDE)
            for r in range(6 if L == 8 else len([x for x in PL if x[0] == k]) if KIND == "saikyo" else 4):
                _, T, p_ = [x for x in PL if x[0] == k][r]; play(g, T, p_)
            made.append(g.evaluate("sessionId")); g.evaluate("leaveGame()"); g.evaluate(f"setTag('{made[-1]}', 'play', 0)")
            g.evaluate("""async ([gid, at]) => { const g = appState.games.find(x => x.id === gid), D = firebase.database();
              for (let i = 0; i < g.rounds.length; i++) { const t = new Date(at + ':00+09:00'); t.setMinutes(t.getMinutes() + i * 45); g.rounds[i].at = t.toISOString(); await D.ref('sessions/' + gid + '/rounds/' + i + '/at').set(g.rounds[i].at); }
              g.createdAt = g.rounds[0].at; await D.ref('sessions/' + gid + '/createdAt').set(g.createdAt); const lk = Date.now() - 1000; g.lockAt = lk; await D.ref('sessions/' + gid + '/lockAt').set(lk); saveStorage(); }""", [made[-1], day])
        g.reload(wait_until="load"); g.wait_for_function("() => typeof currentUser !== 'undefined' && currentUser && !accountBusy", timeout=15000); g.wait_for_timeout(400); g.add_style_tag(content=HIDE)
        g.evaluate("a => { openCreateCircle(); document.getElementById('cc-name').value = a[0]; document.getElementById('cc-me').value = a[1]; }", ["いつもの麻雀", NAMES[0]]); g.evaluate("runCreateCircle()"); g.wait_for_function("() => document.querySelector('#view-circle').classList.contains('active') && circleData", timeout=10000)
        g.evaluate("t => { openCircleAddGames(); document.querySelectorAll('.cadd-pick').forEach(e => { e.checked = false; }); document.getElementById('cadd-text').value = t; }", "\n".join("https://majasco.jp/#" + x for x in made)); g.evaluate("runCircleAddGames()"); g.wait_for_function(f"() => circleData && circleData.games && Object.keys(circleData.games).length >= {len(made)}", timeout=25000); g.wait_for_timeout(700); g.evaluate("closeFormModal()"); cid = g.evaluate("circleId")
        if KIND == "saikyo":      # 今日の試合を入れる画面（8,000点の部長）→ 仲間ページの、通算スコアとトップ率の順位。長い画面（_long）は、下から送って見せる
            setup(g, NAMES, "いつもの麻雀"); start(g, 0); g.add_style_tag(content=HIDE); typed(g, [0, 1, 2, 3], [410, 288, 222, 80]); g.evaluate("window.scrollTo(0, 0)"); g.wait_for_timeout(300); g.screenshot(path=os.path.join(OUT, "rank.png")); MT["rank"] = g.evaluate(ROWS_, "#view-game .score-card"); g.evaluate("leaveGame()"); g.evaluate("c => openCircle(c)", cid); g.wait_for_function("() => document.querySelector('#view-circle').classList.contains('active') && circleData", timeout=10000); g.wait_for_timeout(500)
            for m_ in ("score", "top", "las", "avg", "pmax", "pmin"): g.evaluate("m => { setMpPeriod('all'); circleTab = 'rank'; circleMetric = m; renderCircle(); }", m_); g.wait_for_timeout(500); at(g, "#circle-body .rank-card", f"c_{m_}", -64); print(m_, log("#circle-body .rank-card")); MT["c_" + m_] = g.evaluate("() => [...document.querySelectorAll('#circle-body .rank-card *')].filter(e => ['小林', '森', '吉田課長', '木村部長'].includes(e.textContent.trim()) && !e.children.length).map(e => { const r = e.getBoundingClientRect(); return [e.textContent.trim(), r.top, r.height, r.left]; })")
            g.evaluate("() => { setMpPeriod('all'); circleTab = 'games'; renderCircle(); window.scrollTo(0, 0); }"); g.wait_for_timeout(500); at(g, "#circle-body > *", "c_games", -64); g.evaluate("window.scrollBy(0, 330)"); g.wait_for_timeout(250); g.screenshot(path=os.path.join(OUT, "c_games2.png"))      # これまでの試合の一覧（管理できることを見せる）
            g.evaluate("() => { circleTab = 'grid'; circleMetric = 'score'; renderCircle(); window.scrollTo(0, 0); }"); g.wait_for_timeout(500); at(g, "#circle-body .card", "c_grid", -64); g.evaluate("() => { for (const e of document.querySelectorAll('#circle-body *')) if (e.scrollWidth > e.clientWidth + 20 && e.querySelector('td.sticky-col')) e.scrollLeft = 9999; }"); g.wait_for_timeout(250); g.screenshot(path=os.path.join(OUT, "c_grid2.png")); g.evaluate("window.scrollBy(0, 330)"); g.wait_for_timeout(250); g.screenshot(path=os.path.join(OUT, "c_grid3.png")); print("成績表", g.evaluate("() => [...document.querySelectorAll('#circle-body td.sticky-col')].map(e => e.innerText).join('・')"))
        elif KIND == "sasou":
            setup(g, NAMES, "いつもの麻雀"); start(g, 0); g.add_style_tag(content=HIDE)
            for T in ([0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 4, 5], [2, 3, 6, 7]): play(g, T, four_pts([30 if i == 1 else 0 for i in T]))
            typed(g, [0, 1, 6, 7], four_pts((10, 40, 0, 0))); g.evaluate("window.scrollTo(0, 0)"); g.wait_for_timeout(300); g.screenshot(path=os.path.join(OUT, "rank.png")); g.evaluate("leaveGame()"); g.evaluate("c => openCircle(c)", cid); g.wait_for_function("() => document.querySelector('#view-circle').classList.contains('active') && circleData", timeout=10000); g.wait_for_timeout(500)
            g.evaluate("setMpPeriod('all'); circleTab = 'rank'; circleMetric = 'score'; renderCircle(); window.scrollTo(0, 0)"); g.wait_for_timeout(500); g.screenshot(path=os.path.join(OUT, "circle.png")); print(log("#circle-body .rank-card")); at(g, "#circle-body .rank-card", "circle_rank")
        else:      # ログインしていない友達が、仲間のリンクを開いた時の見え方
            g.evaluate("localStorage.setItem('__nologin', '1'); localStorage.removeItem('__smoke_user');"); q = c.new_page(); q.goto(f"http://127.0.0.1:{PORT}/#c={cid}", wait_until="load"); q.wait_for_function("() => document.querySelector('#view-circle').classList.contains('active') && circleData && Object.keys(circleSess).length", timeout=20000); q.wait_for_timeout(900); q.add_style_tag(content=HIDE); g = q
            print("ログイン:", g.evaluate("!!currentUser")); g.evaluate("setMpPeriod('all'); window.scrollTo(0, 0)"); g.wait_for_timeout(500); g.screenshot(path=os.path.join(OUT, "open.png"))
            g.evaluate("circleTab = 'rank'; circleMetric = 'avg'; renderCircle()"); print("平均着順", log("#circle-body .rank-card")); at(g, "#circle-body .rank-card", "avg"); g.evaluate("circleTab = 'h2h'; renderCircle()"); g.wait_for_timeout(300); print("対戦", g.evaluate("() => [...document.querySelectorAll('#circle-body .card')].map(e => e.innerText.replace(/\\n+/g, '/').slice(0, 120))"))
            g.evaluate("() => { const e = [...document.querySelectorAll('#circle-body .card')].filter(x => x.innerText.includes('総当たり表'))[0]; e.id = 'mxcard'; }"); at(g, "#mxcard", "mx")
            g.evaluate("circleTab = 'rank'; circleMetric = 'avg'; setMpPeriod('r1y')"); g.wait_for_timeout(400); print("直近1年", log("#circle-body .rank-card")); at(g, "#circle-body .rank-card", "year")      # 期間は、上の帯の「直近1年」に出る
    if KIND != "shokuba": json.dump(MT, open(os.path.join(OUT, "meta.json"), "w")); print(MT)
    b.close()
print("ok", sorted(os.listdir(OUT)))

# -*- coding: utf-8 -*-
"""点数入力の画面の確かめ（python tools/sheet_test.py [画像を残すフォルダ]）。スタブ＝本番DBに書かない。
下のボタンは1つだけ（残り1人を自動入力 → 同じ場所がすぐ入力完了。ほかの間は「入力完了」のまま）。入力中に、画面に付いて動く帯が出ない・画面が勝手に動かない。それが、どの設定でも正しく動くか:
  4人ぴったり・5人以上・三麻・チーム戦・チップ・焼き鳥・チョンボ・トビ賞・スコアで入れる・修正／幅 320〜390px／キーボードが出ている間／2回続けて押しても送られない"""
import functools, http.server, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
from smoke_test import FIREBASE_STUB
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = sys.argv[1] if len(sys.argv) > 1 else ""; NG = []
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT)); srv.handle_error = lambda *a: None; BASE = f"http://127.0.0.1:{srv.server_address[1]}/"; threading.Thread(target=srv.serve_forever, daemon=True).start()
def ok(name, cond, info=""):
    print(("PASS " if cond else "FAIL ") + name + (f" … {info}" if info != "" and not cond else ""), flush=True)
    if not cond: NG.append(name)
NAMES = ["そうた", "れん", "ひまり", "ゆうま", "さくら", "だいき", "ほのか", "いつき"]
STATE = """() => { const d = document.getElementById('sheet-dock'), v = [...d.querySelectorAll('button:not(.modal-cancel)')].filter(b => b.offsetParent), t = document.getElementById('total-check'), c = document.getElementById('chip-check');
  return { act: d.dataset.act, n: v.length, id: v[0] && v[0].id, tx: v[0] && v[0].textContent, on: v[0] && !v[0].disabled, total: t.textContent, cls: t.className.replace('total-check', '').trim(), chip: c.offsetParent ? c.textContent : '', top: document.getElementById('confirm-btn-top').disabled }; }"""
SEE = """() => { const b = [...document.querySelectorAll('#sheet-dock > button:not(.modal-cancel)')].find(x => x.offsetParent), t = document.querySelector('.sheet-dock .dk-t'), d = getComputedStyle(document.getElementById('sheet-dock')).position; b.scrollIntoView({ block: 'nearest' }); const q = b.getBoundingClientRect();
  return { 見える: q.top >= 0 && q.bottom <= innerHeight + 1, 右: q.right <= innerWidth, 重なり: t.getBoundingClientRect().bottom <= q.top + 1 && d === 'static', 字の欠け: [...t.children].some(e => e.scrollWidth > e.clientWidth + 1), 横: document.querySelector('.sheet-box').scrollWidth <= document.querySelector('.sheet-box').clientWidth + 1 }; }"""


def game(g, s, names=6):
    """設定 s のゲームを1つ作って、画面を開く"""
    base = dict(playerNames=NAMES[:names], numPlayers=4, startPoints=25000, returnPoints=30000, uma=[30, 10, -10, -30], rate=0, teamMode=False); base.update(s)
    if base["numPlayers"] == 3: base.update(startPoints=35000, returnPoints=40000, uma=[20, 0, -20])
    g.evaluate("s => { createGame('点数入力の確かめ', s, { toGame: true, saveNames: false }); }", base); g.wait_for_function("n => activeGame && activeGame.settings.playerNames.length === n && document.querySelector('#view-game').classList.contains('active')", arg=names, timeout=9000); g.wait_for_timeout(150)
def opened(g, who=()):
    g.evaluate("openSheet(-1)"); g.wait_for_timeout(150)
    for i in who: g.locator("#sheet-members .sel-chip").nth(i).click()
def put(g, i, v): g.fill(f"#si-{i}", str(v))
def shot(g, n):
    if OUT: os.makedirs(OUT, exist_ok=True); g.wait_for_timeout(120); g.screenshot(path=os.path.join(OUT, n + ".png"))
def rounds(g): return g.evaluate("activeGame.rounds.length")


def flow(g, tag, k, vals, who=()):
    """選ぶ → 1人ずつ入れる → 自動入力 → 入力完了、を本当に押して通す。k＝1試合の人数"""
    if who:
        opened(g); s = g.evaluate(STATE); ok(f"{tag}: 選ぶ前は、入力完了（押せない）", s["n"] == 1 and s["tx"] == "入力完了" and not s["on"], s)
        for i in who: g.locator("#sheet-members .sel-chip").nth(i).click()
    else: opened(g)
    s = g.evaluate(STATE); ok(f"{tag}: 何も入れていない間は、入力完了（押せない）", s["n"] == 1 and s["tx"] == "入力完了" and not s["on"] and s["cls"] == "ng", s)
    for i, v in enumerate(vals):
        put(g, i, v); s = g.evaluate(STATE); left = k - i - 1
        if left > 1: ok(f"{tag}: 残り{left}人の間は、入力完了のまま（押せない）", s["tx"] == "入力完了" and not s["on"], s)
    ok(f"{tag}: 残り1人で「自動入力」が出る", s["act"] == "auto" and s["n"] == 1 and s["id"] == "auto-btn" and s["on"], s); shot(g, tag + "_1auto"); see = g.evaluate(SEE); ok(f"{tag}: 帯が全部見える（自動入力）", see["見える"] and see["右"] and see["重なり"] and not see["字の欠け"] and see["横"], see)
    n0 = rounds(g); g.locator("#auto-btn").dblclick(); s = g.evaluate(STATE); return s, n0
def finish(g, tag, s, n0):
    c = g.evaluate("() => { const b = document.getElementById('confirm-btn'), h = document.getElementById('score-sheet').classList.contains('sanma'); return [getComputedStyle(b).backgroundColor, h]; }"); ok(f"{tag}: 変わった瞬間から、主色（三麻は青）", c[0] == ("rgb(66, 97, 170)" if c[1] else "rgb(23, 112, 131)"), c)
    ok(f"{tag}: 押すと、同じ場所がすぐ「入力完了」に変わる", s["act"] == "ok" and s["id"] == "confirm-btn" and s["n"] == 1 and s["cls"] == "ok", s); ok(f"{tag}: 2回続けて押しても、送られない", rounds(g) == n0 and g.evaluate("document.getElementById('score-sheet').classList.contains('open')")); shot(g, tag + "_2ok")
    see = g.evaluate(SEE); ok(f"{tag}: 帯が全部見える（入力完了）", see["見える"] and see["右"] and see["重なり"] and not see["字の欠け"] and see["横"], see)
    g.click("#confirm-btn"); g.wait_for_function("n => activeGame.rounds.length === n", arg=n0 + 1, timeout=4000); ok(f"{tag}: 入力完了で1試合増えて、閉じる", not g.evaluate("document.getElementById('score-sheet').classList.contains('open')")); g.wait_for_timeout(100)


with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((390, 844), (320, 568)):
        c = b.new_context(viewport={"width": w, "height": h}, locale="ja-JP", timezone_id="Asia/Tokyo", is_mobile=True, has_touch=True)
        c.route("https://www.gstatic.com/firebasejs/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=FIREBASE_STUB if "firebase-app-compat" in r.request.url else "/* stub */")); c.route(lambda u: not u.startswith(BASE) and not u.startswith("https://www.gstatic.com/firebasejs"), lambda r: r.abort())
        g = c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)[:200])); g.goto(BASE, wait_until="load"); g.add_style_tag(content="#toast, .toast { display: none !important; } #quick-start { display: none !important; }"); g.evaluate("window.checkCollectNew = () => {}"); W = f"{w}px "
        # 1. 5人以上・4人ぴったり・三麻
        game(g, {}); s, n0 = flow(g, W + "6人", 4, (321, 284, 215), (0, 2, 3, 5)); finish(g, W + "6人", s, n0)
        game(g, {}, 4); s, n0 = flow(g, W + "4人ぴったり", 4, (452, 301, 187)); finish(g, W + "4人ぴったり", s, n0)
        opened(g); [put(g, i, v) for i, v in enumerate((250, 250, 250, 249))]; s = g.evaluate(STATE); ok(W + "合わない時は、合計を赤で出す", s["cls"] == "ng" and s["total"] == "入力合計: 99,900" and s["tx"] == "入力完了" and not s["on"], s); put(g, 3, 250); s = g.evaluate(STATE); ok(W + "直したら、すぐ押せる", s["act"] == "ok" and s["on"] and not s["top"], s); g.evaluate("closeSheet()")
        g.evaluate("openSheet(0)"); g.wait_for_timeout(120); s = g.evaluate(STATE); ok(W + "修正: 開いた時から押せる", s["act"] == "ok" and s["on"], s); put(g, 1, ""); s = g.evaluate(STATE); ok(W + "修正: 1人消すと自動入力", s["act"] == "auto" and s["on"], s); g.evaluate("closeSheet()")
        game(g, dict(numPlayers=3), 5); s, n0 = flow(g, W + "三麻", 3, (421, 384), (0, 1, 4)); finish(g, W + "三麻", s, n0)
        # 2. チーム戦（同じチームの2人は選べない）
        game(g, dict(teamMode=True, teams=[dict(name="赤", members=[0, 1]), dict(name="青", members=[2, 3]), dict(name="緑", members=[4, 5]), dict(name="黄", members=[6, 7])]), 8); opened(g, (0, 1)); s = g.evaluate(STATE); ok(W + "チーム戦: 同じチームの2人目は選べない", g.evaluate("sheetSelected.length") == 1, s); g.evaluate("closeSheet()"); s, n0 = flow(g, W + "チーム戦", 4, (410, 262, 188), (0, 2, 4, 6)); finish(g, W + "チーム戦", s, n0)
        # 3. チップ・焼き鳥・チョンボ・トビ賞を全部入れて、5人
        game(g, dict(bonusEnabled=True, chipRate=1, startChips=20, yakitori=True, yakitoriPenalty=10, chombo=True, chomboPenalty=20, tobi=True, tobiPts=10, tobiTo="hitter"), 5); s, n0 = flow(g, W + "全部入り", 4, (621, 284, 165), (0, 1, 2, 3))
        ok(W + "全部入り: 飛んだ人が出て、飛ばした人を選べる", g.evaluate("() => { const e = document.getElementById('tobi-pick'); return !e.hidden && e.querySelectorAll('.tp-chip').length === 3; }")); ok(W + "全部入り: チップの枚数も帯に出る", s["chip"] == "チップ 80枚", s)
        g.click("#yi-1"); g.click("#pi-2"); g.click("#sheet-inputs .sheet-tab button[data-t=chips]"); g.locator("#sheet-inputs .chip-step .cs-b").nth(1).click(); g.wait_for_timeout(450); s = g.evaluate(STATE); ok(W + "チップが合わない間は、押せない", not s["on"] and s["top"] and s["chip"] == "チップ 81/80枚", s); shot(g, W + "chip_ng")
        g.click("#sheet-inputs .sheet-tab button[data-t=pts]"); s = g.evaluate(STATE); ok(W + "点数のタブでも、チップが合うまで押せない", s["tx"] == "入力完了" and not s["on"], s); g.click("#sheet-inputs .sheet-tab button[data-t=chips]")
        g.locator("#sheet-inputs .chip-step .cs-b").nth(2).click(); s = g.evaluate(STATE); ok(W + "チップが合ったら、チップのタブのままで入力完了", s["act"] == "ok" and s["on"], s); put_ = g.evaluate("() => { document.getElementById('si-1').value = ''; updateTotal(); return true; }"); s = g.evaluate(STATE); ok(W + "チップのタブで点数が足りない時は、押せない", s["tx"] == "入力完了" and not s["on"], s); g.click("#sheet-inputs .sheet-tab button[data-t=pts]"); s = g.evaluate(STATE); ok(W + "点数のタブへ戻って、自動入力", s["act"] == "auto", s); g.click("#auto-btn"); finish(g, W + "全部入り", g.evaluate(STATE), n0)
        r = g.evaluate("activeGame.rounds[activeGame.rounds.length - 1]"); ok(W + "全部入り: チップ・焼き鳥・チョンボ・飛ばした人が記録に入る", r.get("chips") == [1, -1, 0, 0] and r.get("yakitori") == [0, 1, 0, 0] and r.get("chombo") == [0, 0, 1, 0] and r.get("tobi", [0])[3] == 0, r)
        # 4. スコアで入れる
        game(g, dict(uma=[30, 10, -10, -30]), 4); opened(g)
        if g.evaluate("scAllowed(sheetCtx.settings)"):
            g.evaluate("setSheetMode('sc')"); [put(g, i, v) for i, v in enumerate((62, 8, -21))]; s = g.evaluate(STATE); ok(W + "スコア: 残り1人で自動入力", s["act"] == "auto" and s["on"], s); g.click("#auto-btn"); s = g.evaluate(STATE); ok(W + "スコア: 合計0で、合うウマ・オカなら入力完了", s["act"] == "ok" and s["cls"] == "ok", s); g.click("#confirm-btn"); g.wait_for_function("() => activeGame.rounds.length === 1", timeout=4000); ok(W + "スコア: 記録される", True)
        # 5. 1つずつ入れている間に、画面が勝手に動かない・貼り付く帯が出ない
        game(g, dict(bonusEnabled=True, startChips=20), 6); opened(g, (0, 1, 2, 3)); g.evaluate("() => { window._mv = 0; document.querySelector('.sheet-box').scrollIntoView = Element.prototype.scrollIntoView; const o = Element.prototype.scrollIntoView; Element.prototype.scrollIntoView = function () { window._mv++; return o.apply(this, arguments); }; }")
        for i in range(4): g.evaluate("i => { document.activeElement.blur(); document.getElementById('si-' + i).focus({ preventScroll: true }); }", i); g.wait_for_timeout(380)
        ok(W + "入力中に、画面を勝手に動かさない", g.evaluate("window._mv") == 0); ok(W + "貼り付く帯が無い", g.evaluate("getComputedStyle(document.getElementById('sheet-dock')).position") == "static"); g.evaluate("closeSheet()"); ok(W + "エラーなし", not err, err); c.close()
    b.close()
print("ALL PASS" if not NG else f"NG {len(NG)}件: " + "・".join(NG)); sys.exit(1 if NG else 0)

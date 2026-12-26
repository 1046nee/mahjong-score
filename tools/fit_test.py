# -*- coding: utf-8 -*-
"""狭い画面（320/360/390px）と大きな数字（-12,300点・+1,000超のスコア）で、数字が欠けないか・横にはみ出さないか・
見出しの左右が重ならないか・ボタンの文字が折れていないかを確かめる（マイページ・結果のシート・推移の点・仲間ページの順位とメンバー）。
**表・行の線・色の付く所が、画面の左右の端にくっついていないか**も、ゲーム・結果の詳細・ゲームを作る・マイページ・仲間ページ・自分の成績・ログインで見る（2026-12-23 ユーザーの指定。左右の余白の内側で止める）。
推移のグラフの単位「試合」と、横に広い画面（844×390・1280×800）でグラフの高さが変わらず横に広がることも見る。
スタブのFirebase（tools/smoke_test・account_test と同じ）。本番には触らない。

2026-10-02: 点数の欄の最低点数（-12,300）が欠けた・320px で期間のボタンが縦に折れた・成績カードの見出しが重なった、の再発防止。
実行: python tools/fit_test.py [画面を撮る先のフォルダ]   （フォルダを省くと撮らない）
"""
import functools
import http.server
import os
import sys
import threading

MJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(MJ, "tools"))
from smoke_test import FIREBASE_STUB  # noqa: E402
from account_test import AUTH_STUB  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

PORT = 8794
OUT = sys.argv[1] if len(sys.argv) > 1 else None


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


CHECK_JS = r"""(sel) => {
  const bad = [];
  document.querySelectorAll(sel).forEach(el => {
    if (!el.offsetParent) return;
    const r = el.getBoundingClientRect();
    if (!r.width) return;
    const box = el.closest('.rl-row, .ht, .hg-card, .rg-row, .mc-card, .ms-pts, .card, .sheet-body, .sp-pop, .rs-box, .podium, .lb-row, .lb-cell, .pp-cell, .mp-col') || document.body;
    const b = box.getBoundingClientRect();
    const clipped = el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflow !== 'visible';
    if (r.right > b.right + 0.5 || r.left < b.left - 0.5 || clipped) bad.push(`${el.className || el.tagName}「${el.textContent.trim().slice(0, 20)}」 right=${Math.round(r.right)} box=${Math.round(b.right)}${clipped ? ' clipped' : ''}`);
  });
  const page = document.documentElement.scrollWidth > window.innerWidth + 1 ? [`ページが横にはみ出し ${document.documentElement.scrollWidth} > ${window.innerWidth}`] : [];
  // 見出しの左右が重なっていないか・期間のボタンが1行か・切り替えの文字が折れていないか
  document.querySelectorAll('.mc-head').forEach(h => { if (!h.offsetParent) return; const a = h.querySelector('b'), c = h.querySelector(':scope > span'); if (a && c && a.getBoundingClientRect().right > c.getBoundingClientRect().left + 0.5) bad.push(`mc-head が重なる「${h.textContent.trim().slice(0, 30)}」`); });
  document.querySelectorAll('.mp-period').forEach(p => { if (p.offsetParent && p.getBoundingClientRect().height > 34) bad.push(`期間のボタンが折れている（高さ ${Math.round(p.getBoundingClientRect().height)}）`); });
  document.querySelectorAll('.seg.xs button, .seg.sm button, .ch-act, .pill').forEach(b => { if (b.offsetParent && (b.scrollHeight > b.clientHeight + 2 || b.scrollWidth > b.clientWidth + 1)) bad.push(`ボタンの文字が折れている「${b.textContent.trim()}」`); });
  return page.concat(bad);
}"""
# 画面の左右の端（7px以内）にくっついている線・地の色・字。白い紙・フッター・カードの区切りの線（上。端から端まで引く決まり）・余白の内側で止めた線（background-size が calc(100% - …)）は数えない
EDGE_JS = r"""() => {
  const W = document.documentElement.clientWidth, G = 7, out = new Set(), nums = c => (c.match(/[\d.]+/g) || []).map(Number);
  const alpha = c => c === 'transparent' ? 0 : nums(c).length > 3 ? nums(c)[3] : 1, white = c => nums(c).slice(0, 3).every(v => v > 252);
  for (const e of document.querySelectorAll('.view.active *')) {
    const s = getComputedStyle(e);
    if (s.display === 'none' || s.visibility === 'hidden' || s.position === 'fixed' || e.closest('footer') || (e.closest('svg') && e.tagName !== 'svg')) continue;
    const r = e.getBoundingClientRect(); let L = r.left, R = r.right;
    if (r.width < 1 || r.height < 1) continue;
    for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) if (/auto|scroll|hidden|clip/.test(getComputedStyle(p).overflowX)) { const b = p.getBoundingClientRect(); L = Math.max(L, b.left); R = Math.min(R, b.right); }
    if (R - L < 1 || (L > G && R < W - G)) continue;
    if (e.matches('.clx-mat')) continue; // コレクションの牌のケースは、端から端まで敷くのが決まり（中の字は余白の内側）
    const why = [];
    const sep = e.matches('.card, .ms-card, .seg.tabbar, #end-game-wrap');
    for (const d of ['Top', 'Bottom', 'Left', 'Right']) if (!(sep && d === 'Top') && parseFloat(s['border' + d + 'Width']) > 0 && s['border' + d + 'Style'] !== 'none' && alpha(s['border' + d + 'Color']) > .04) why.push('線');
    if (alpha(s.backgroundColor) > .04 && !white(s.backgroundColor)) why.push('地の色');
    if (s.backgroundImage !== 'none' && !/calc\(100% - /.test(s.backgroundSize)) why.push('地の絵');
    if (/inset/.test(s.boxShadow)) why.push('内側の線');
    if ([...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) { const g = document.createRange(); g.selectNodeContents(e); const b = g.getBoundingClientRect(); if (Math.max(b.left, L) < G || Math.min(b.right, R) > W - G) why.push('字'); }
    if (why.length) out.add(`${e.id ? '#' + e.id : e.tagName.toLowerCase() + '.' + String(e.className.baseVal ?? e.className).trim().split(/\s+/).slice(0, 2).join('.')}（${[...new Set(why)].join('・')}）`);
  }
  return [...out].slice(0, 6);
}"""
# ルールの画面（マイルールの一覧・登録と編集・ゲームの設定）: 横のはみ出し・字の欠け・押せる所が44pxより小さくないか（見た目が小さい物は、::after で広げた分も数える）
RULE_JS = r"""() => {
  const bad = [], body = document.getElementById('form-modal-body'), W = document.documentElement.clientWidth, nm = e => `${e.id || e.className || e.tagName}「${(e.textContent || e.value || '').trim().slice(0, 12)}」`;
  if (body.scrollWidth > body.clientWidth + 1) bad.push('シートが横にはみ出し');
  body.querySelectorAll('*').forEach(e => { if (!e.offsetParent || e.closest('.vh, .er-picks, svg')) return; const r = e.getBoundingClientRect(); if (r.width && (r.right > W + .5 || r.left < -.5)) bad.push('画面の外 ' + nm(e));
    if (e.matches('.ret-seg button, .opt-tl, .ru-tabs button, .ru-mode button, .ru-tb td, .ru-tb th:not(.cb), .ro-r, .ro-l, .ru-cv button, .ns-v, .ns-v input, .uc-grid input, .confirm-btn, .mr-add') && e.scrollWidth > e.clientWidth + 1) bad.push('字が欠ける ' + nm(e));
    if (e.matches('.opt-val')) { const a = e.querySelector('.opt-nm'), b = e.querySelector('.opt-side'); if (a && b && a.getBoundingClientRect().right > b.getBoundingClientRect().left + .5) bad.push('重なる ' + nm(e)); }
    if (e.matches('button, .opt-item, label.ru-swr, .dr-multi, select, input[type=text], input[type=date]')) { const p = getComputedStyle(e, '::after'), up = p.content !== 'none' && p.position === 'absolute' ? Math.max(0, -parseFloat(p.top) || 0) * 2 : 0; const h = r.height + up, w = r.width + up; if (h < 43.5 || w < 43.5) bad.push(`小さい ${nm(e)} ${Math.round(w)}×${Math.round(h)}`); } });
  return [...new Set(bad)].slice(0, 8);
}"""
# 数字や短い文を出す所（欠けてはいけない所）
NUM_SEL = ".rl-v, .rl-mo, .rl-mv, .rl-nm small, .mp-it b, .mp-it span, .mc-grid b, .mc-head > span, .mc-head b, .lb-val, .lb-sub, .pd-val, .pd-sub, .rs-sc, .rs-n, .sp-sc, .cc-row, .ch-act, .gm-sc, .gm-res, .pp-sub2, .lc-val, .lc-sub, .lc-rk, .sp-c, .sp-meta, .ht-sc b, .cg-sc, .rg-sc, .sp-big, .sp-wsc, .sp-lsc"


def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    app = f"http://127.0.0.1:{PORT}/"
    allbad, errors = [], []
    with sync_playwright() as p:
        br = p.chromium.launch()
        for width in (320, 360, 390):
            ctx = br.new_context(viewport={"width": width, "height": 760}, locale="ja-JP", device_scale_factor=2)
            ctx.route("https://www.gstatic.com/firebasejs/**", lambda route: route.fulfill(status=200, content_type="application/javascript",
                      body=(FIREBASE_STUB + AUTH_STUB) if "firebase-app-compat" in route.request.url else "/* stub */"))
            ctx.route(lambda url: not url.startswith(f"http://127.0.0.1:{PORT}") and not url.startswith("https://www.gstatic.com/firebasejs"), lambda route: route.abort())
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto(app, wait_until="load")
            pg.wait_for_timeout(500)

            def edge(name, js=""):      # 端にくっついている物がないか
                if js:
                    pg.evaluate(js)
                    pg.wait_for_timeout(150)
                allbad.extend(f"[{width}] {name} 画面の端にくっついている: {b}" for b in pg.evaluate(EDGE_JS))
            edge("ログイン", "showView('login')")
            # 大きな数字の試合: 最低点数 -15,000・通算スコア +1,000超・長い名前
            pg.evaluate("showView('setup')")
            pg.evaluate("(a) => { setupMembers = a; renderMembers(); document.getElementById('s-name').value = 'とても長い名前のゲーム（大きな数字の確認）'; }",
                        ["むにぃ", "たろうたろうたろう", "じろう", "さぶろう"])
            pg.evaluate("startGame()")
            pg.wait_for_function("() => document.querySelector('#view-share').classList.contains('active')", timeout=10000)
            pg.evaluate("showView('game')")
            rounds = [["-123", "700", "300"]] + [["900", "100", "50"]] * 13 + [["-150", "800", "200"]]
            for pts in rounds:
                pg.evaluate("""async (pts) => { openSheet(-1); await new Promise(r => setTimeout(r, 60));
                  sheetSelected = [0, 1, 2, 3]; renderSheetMembers(); renderSheetInputs();
                  pts.forEach((v, i) => { document.getElementById('si-' + i).value = v; }); autoFill();
                  await new Promise(r => setTimeout(r, 60)); submitRound(); await new Promise(r => setTimeout(r, 250)); }""", pts)
            gid = pg.evaluate("sessionId")
            edge("ゲーム", "collapsedCards.mx = false; renderMxCard()")
            edge("結果の詳細", "viewDetail(activeGame)")
            edge("ゲームを作る", "showView('setup')")
            pg.evaluate("showView('game')")
            pg.evaluate("leaveGame()")
            pg.evaluate(f"setTag('{gid}', 'play', 0)")
            pg.evaluate("(u) => localStorage.setItem('__smoke_next_uid', u)", "uidFIT0001")
            pg.evaluate("signInWithGoogle()")
            pg.wait_for_load_state("load")
            pg.wait_for_function("() => typeof currentUser !== 'undefined' && currentUser && !accountBusy", timeout=15000)
            pg.wait_for_timeout(500)
            pg.evaluate("showView('history'); setMpPeriod('all')")
            pg.wait_for_timeout(400)
            vals = pg.evaluate("[...document.querySelectorAll('#mp-stats .mp-it')].map(e => e.innerText.split('\\n').join(' ')).join(' / ')")
            print(f"[{width}] 点数の欄: {vals}")
            allbad += [f"[{width}] マイページ: {b}" for b in pg.evaluate(CHECK_JS, NUM_SEL)]
            for hv in ("tile", "new"):  # 過去の試合のタイルと一覧（pts の分も入るか）
                pg.evaluate(f"histView = '{hv}'; renderHistory()")
                pg.wait_for_timeout(200)
                allbad += [f"[{width}] 過去の試合 {hv}: {b}" for b in pg.evaluate(CHECK_JS, NUM_SEL)]
                edge(f"過去の試合 {hv}")
            for pane in ("sum", "h2h", "clx"):
                edge(f"マイページ {pane}", f"setMpPane('{pane}')")
            edge("自分の成績", "showView('mystats')")
            pg.evaluate("showView('history'); setMpPane('sum')")
            pg.wait_for_timeout(200)
            if OUT:
                pg.screenshot(path=os.path.join(OUT, f"fit_{width}_mypage.png"), full_page=False)
            # 結果のシート
            pg.evaluate(f"openResultSheet('{gid}')")
            pg.wait_for_timeout(300)
            allbad += [f"[{width}] 結果のシート: {b}" for b in pg.evaluate(CHECK_JS, NUM_SEL)]
            pg.evaluate("closeFormModal()")
            # 推移の点
            pg.evaluate("document.querySelector('#mp-stats .sp-hit').dispatchEvent(new MouseEvent('click', { bubbles: true }))")
            allbad += [f"[{width}] 推移の点: {b}" for b in pg.evaluate(CHECK_JS, NUM_SEL)]
            # 推移の単位「試合」（1点＝1試合。2026-11-16〜）: 点の数＝試合数（15）・点を押したカードもはみ出さない
            pg.evaluate("setSparkUnit('g', document.querySelector('#mp-stats .sp-unit button'))")
            pg.wait_for_timeout(250)
            if not pg.evaluate("() => { const n = document.querySelectorAll('#mp-stats circle.dot').length; return n === 15 && document.querySelector('#mp-stats .mc-trend-h small').textContent.includes('15試合'); }"):
                allbad.append(f"[{width}] 推移の「試合」: 点の数が試合数と合わない")
            pg.evaluate("() => { const h = document.querySelectorAll('#mp-stats .sp-hit'); h[h.length - 1].dispatchEvent(new MouseEvent('click', { bubbles: true })); }")
            allbad += [f"[{width}] 推移の「試合」の点: {b}" for b in pg.evaluate(CHECK_JS, NUM_SEL)]
            if not pg.evaluate("() => (document.querySelector('#mp-stats .sp-pop:not([hidden])') || {}).innerText.includes('試合目')"):
                allbad.append(f"[{width}] 推移の「試合」の点: カードに「n試合目」が無い")
            pg.evaluate("setSparkUnit('d', document.querySelector('#mp-stats .sp-unit button'))")
            # 横に広い画面（スマホの横向き・PC）: グラフの高さはそのまま（140px以下）で、横に見える範囲が広がる（2026-11-16〜）
            if width == 390:
                for ww, hh in ((844, 390), (1280, 800)):
                    pg.set_viewport_size({"width": ww, "height": hh})
                    pg.wait_for_timeout(500)
                    r = pg.evaluate("() => { const row = document.querySelector('#mp-stats .mc-spark-row'); return [Math.round(row.getBoundingClientRect().height), Number(row.dataset.v), document.documentElement.scrollWidth > innerWidth + 1]; }")
                    if r[0] > 140 or r[1] <= 300 or r[2]:
                        allbad.append(f"[{ww}x{hh}] 推移のグラフ: 高さ{r[0]}px・見える幅{r[1]}・ページのはみ出し{r[2]}（高さ140以下・幅300より大のはず）")
                pg.set_viewport_size({"width": width, "height": 760})
                pg.wait_for_timeout(400)
                if pg.evaluate("Number(document.querySelector('#mp-stats .mc-spark-row').dataset.v)") != 270:
                    allbad.append("[390] 推移のグラフ: 幅を戻しても見える幅が 270 に戻らない")
            # 仲間ページ（長い名前で作って試合を入れる）
            pg.evaluate("openCreateCircle(); document.getElementById('cc-name').value = 'とても長い名前の仲間ページ（はみ出しの確認用）'; document.getElementById('cc-me').value = 'むにぃ';")
            pg.evaluate("runCreateCircle()")
            pg.wait_for_function("() => document.querySelector('#view-circle').classList.contains('active') && circleData", timeout=10000)
            pg.evaluate(f"openCircleAddGames(); document.querySelectorAll('.cadd-pick').forEach(el => {{ el.checked = false; }}); document.getElementById('cadd-text').value = 'https://majasco.jp/#{gid}';")
            pg.evaluate("runCircleAddGames()")
            pg.wait_for_function("() => circleData && circleData.games && Object.keys(circleData.games).length >= 1", timeout=15000)
            pg.wait_for_timeout(500)
            pg.evaluate("closeFormModal && closeFormModal()")
            for t in ["rank", "grid", "h2h", "people", "games"]:
                pg.evaluate(f"circleGamesView = 'list'; circleTab = '{t}'; renderCircle()")
                pg.wait_for_timeout(200)
                edge(f"仲間ページ {t}")
                allbad += [f"[{width}] 仲間ページ {t}: {b}" for b in pg.evaluate(CHECK_JS, NUM_SEL)]
            # 期間の名前がいちばん長いとき（各自の直近1000戦）
            pg.evaluate("circleTab = 'rank'; setMpPeriod('n1000')")
            pg.wait_for_timeout(200)
            allbad += [f"[{width}] 仲間ページ（各自の直近1000戦）: {b}" for b in pg.evaluate(CHECK_JS, NUM_SEL)]
            pg.evaluate("setMpPeriod('all')")
            if OUT:
                pg.screenshot(path=os.path.join(OUT, f"fit_{width}_circle.png"), full_page=True)
            # ルールの画面（長い名前・大きな数字・四麻と三麻・全部オン）
            def rule(name, js):
                pg.evaluate(js)
                pg.wait_for_timeout(450)
                allbad.extend(f"[{width}] {name}: {b}" for b in pg.evaluate(RULE_JS))
            pg.evaluate("""() => { const r = o => cleanRule({ name: 'とても長い名前のルールで二十文字まで', numPlayers: 4, startPoints: 25000, returnPoints: 30000, uma: [30, 10, -10, -30], ...o });
              myRules = { AAAAAAAA: r({ bonusEnabled: true, rate: 50, chipRate: 1000, yakitori: true, yakitoriPenalty: 10, chombo: true, tobi: true, tobiPts: 10 }), BBBBBBBB: r({ numPlayers: 3, startPoints: 100000, returnPoints: 120000, uma: [112.5, 0, -112.5], tobi: true, tobiPts: 100, bonusEnabled: true, startChips: 1000 }), CCCCCCCC: r({ umaCond: { rank: 2, min: 30000, uma: [20, 10, -10, -20] } }) }; }""")
            for h in ("manage", "start"):
                rule(f"マイルールの一覧 {h}", f"openMyRules('{h}')")
            rule("ひな形", "openMyRuleTemplates()")
            for i in ("AAAAAAAA", "BBBBBBBB", "CCCCCCCC"):
                rule(f"ルールの編集 {i[0]}", f"openMyRuleEdit('{i}')")
            pg.evaluate("closeFormModal()")
            pg.evaluate(f"joinSession('{gid}')")
            pg.wait_for_function("() => activeGame && document.querySelector('#view-game').classList.contains('active')", timeout=10000)
            rule("ゲームの設定 ルール", "openGameEdit()")
            rule("ゲームの設定 マイルールを入れる", "() => { applyRuleToEdit('AAAAAAAA'); document.getElementById('e-g-each').click(); }")
            rule("ゲームの設定 メンバー", "() => { setGameEditTab('mem'); addEditMember(); document.getElementById('e-team').click(); }")
            rule("ゲームの設定 名前・日付", "() => { setGameEditTab('name'); document.getElementById('e-multi').click(); }")
            pg.evaluate("closeFormModal()")
            ctx.close()
        br.close()
    srv.shutdown()
    print("\n".join(allbad) if allbad else "はみ出し・欠け・重なり: なし")
    if errors:
        print("PAGE ERRORS:", errors[:5])
    ok = not allbad and not errors
    print("FIT TEST:", "ALL PASS" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

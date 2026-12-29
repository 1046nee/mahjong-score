# -*- coding: utf-8 -*-
"""結果をまとめた画像（assets/share-img.js）を確かめる（2026-12-22〜）。スタブのFirebase・本番には触らない。
確かめること: 選ぶ画面（はじめは「まとめ」・組み合わせのボタン・入れる物の印・ミニ見本）から画像ができる／
部品のいろいろな組み合わせで、部品が重ならない・紙の外に出ない・ミニ見本の枚数が本物と同じ／
人数・試合数・チーム戦・三麻・チップなどの有無を変えても、文字が画像の外に出ない・縦は 3:4 に収まる（20人4チーム80試合まで）・1枚で終わる。
実行: python tools/share_img_test.py   （IMG_OUT=フォルダ を付けると画像を書き出す）
"""
import base64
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

PORT = 8799


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


CHECK = r"""async (want) => {
  const bad = [], imgs = {}, wait = ms => new Promise(r => setTimeout(r, ms));
  let sd = 7; const rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647;
  const NM = ['たくみ', 'みさき', 'ゆうき', 'りょうへい', 'けんじ', 'とても長い名前のひと', 'あやか', 'さとし', 'Naoki', '真由', 'こうた', 'しょう', 'えり', 'だいすけ', 'ともや', 'りな', 'かずま', 'はるか', 'じゅん', 'もえ', 'ゆうた', 'あい', 'けいた', 'さき', 'れん', 'みお', 'そうた', 'ひな', 'つばさ', 'ゆい'];
  const mk = (n, N, x = {}) => { const np = x.sanma ? 3 : 4, s = { playerNames: NM.slice(0, n), numPlayers: np, uma: np === 3 ? [20, 0, -20] : [30, 10, -10, -30], startPoints: np === 3 ? 35000 : 25000, returnPoints: np === 3 ? 40000 : 30000, rate: 0, chipRate: 1, bonusEnabled: !!x.extra, yakitori: !!x.extra, chombo: !!x.extra };
    if (x.teams) { s.teamMode = true; s.teams = Array.from({ length: x.teams }, (_, i) => ({ name: ['渋谷区役所まーじゃん同好会', 'チーム山田と愉快な仲間たち', 'KONAMI麻雀格闘倶楽部', '東京都千代田区丸の内一丁目麻雀愛好会チーム名がとても長い場合の表示の確認用'][i % 4], members: Array.from({ length: Math.floor(n / x.teams) }, (_, k) => i * Math.floor(n / x.teams) + k) })); }
    const c = Array(n).fill(0), g = { id: 'x', name: '冬の麻雀大会', createdAt: Date.parse('2026-12-19T19:00'), settings: s, rounds: [] };
    for (let i = 0; i < N; i++) { const m = [...Array(n).keys()].sort((a, b) => c[a] - c[b] || rnd() - .5).slice(0, np).sort(() => rnd() - .5); m.forEach(v => c[v]++); const p = np === 4 ? [42000 + Math.round(rnd() * 140) * 100, 28000 + Math.round(rnd() * 60) * 100, 18000 + Math.round(rnd() * 60) * 100] : [48000 + Math.round(rnd() * 140) * 100, 33000 + Math.round(rnd() * 60) * 100]; p.push((np === 4 ? 100000 : 105000) - p.reduce((a, b) => a + b)); const r = { id: 'r' + i, points: p, members: m, at: Date.parse('2026-12-19T19:00') + i * 3e6 }; if (x.extra) { r.chips = m.map((_, k) => [3, -1, -2, 0][k]); r.chombo = m.map(() => 0); r.yakitori = m.map(() => 0); } r.scores = roundScores(r, s); g.rounds.push(r); }
    return g; };
  const S = await loadShareImg();
  // 描いた文字を全部控える
  let log = []; const P = CanvasRenderingContext2D.prototype, org = P.fillText;
  P.fillText = function (t, x, y) { const m = this.getTransform(), w = this.measureText(t).width, a = this.textAlign, x0 = a === 'right' ? x - w : a === 'center' ? x - w / 2 : x; log.push({ t: String(t), x0: m.a * x0 + m.e, x1: m.a * (x0 + w) + m.e, y: m.d * y + m.f, rot: !!m.b, W: this.canvas.width, H: this.canvas.height }); return org.apply(this, arguments); };
  const run = (k, f, max, pages) => { log = []; let c; try { const a = f(); if (a.length > (pages || 1)) bad.push(`${k}: ${a.length}枚`); c = a[0]; if (max) a.forEach(q => { if (q.height / q.width > max) bad.push(`${k}: 縦に長い ${(q.height / q.width).toFixed(2)}`); }); a.slice(1).forEach((q, i) => { if (want) imgs[k + '_' + (i + 2)] = q.toDataURL(); }); } catch (e) { bad.push(`${k}: 描けない ${e.message}`); return; }
    log.forEach(q => { if (!q.rot && (q.x0 < -1 || q.x1 > q.W + 1 || q.y < 0 || q.y > q.H)) bad.push(`${k}: はみ出し「${q.t}」`); if (/NaN|undefined|null/.test(q.t)) bad.push(`${k}: 変な字「${q.t}」`); });
    if (want) imgs[k] = c.toDataURL(); return log.map(q => q.t).join('\n'); };
  for (const [n, N, x] of [[4, 1], [4, 8], [4, 8, { extra: 1 }], [4, 120], [8, 20], [8, 20, { teams: 2 }], [8, 20, { teams: 2, extra: 1 }], [9, 30, { teams: 4 }], [3, 6, { sanma: 1 }], [6, 40, { sanma: 1, teams: 2 }], [16, 40, { teams: 4 }], [20, 80, { teams: 4 }], [20, 80, { teams: 4, extra: 1 }], [20, 200], [30, 60]]) {
    const g = mk(n, N, x), k = `${n}人${N}試合${x && x.teams ? x.teams + 'チーム' : ''}${x && x.sanma ? '三麻' : ''}${x && x.extra ? 'チップ' : ''}`;
    run('縦 ' + k, () => S.tall(g), n * N <= 1600 ? 1.35 : 1.6, 2); run('縦・結果なし ' + k, () => S.tall(g, { results: false })); }
  for (const [n, N, want2] of [[4, 8, 1], [4, 40, 1], [12, 40, 1], [20, 80, 2]]) { const q = S.tall(mk(n, N)).length; if (q !== want2) bad.push(`${n}人${N}試合: ${q}枚（${want2}枚のはず）`); }      // 自動の枚数
  // 部品の組み合わせ: 1つだけ・よく使う組・全部・まとめから1つ抜いた形
  for (const [n, N, x] of [[4, 1], [4, 8, { extra: 1 }], [5, 12], [8, 20, { teams: 2 }], [3, 6, { sanma: 1 }], [16, 40, { teams: 4 }], [20, 80], [30, 60]]) {
    const g = mk(n, N, x), m = S.open(g), all = m.parts.map(p => p.k), nm = `${n}人${N}試合${x && x.teams ? 'チーム' : ''}`, sels = [...all.map(k => [k]), ...RI_SETS.map(q => riSetOf(m, q[0])), ...m.def.map(k => m.def.filter(v => v !== k)), ['rank', 'titles'], ['trend', 'mxc'], ['stats', 'trend'], ['rank', 'trend', 'titles', 'results'], ['rank', 'trend', 'mxr'], ['stats', 'trend', 'titles', 'mxr', 'mxc']];
    for (const sel of sels) { const k = `組 ${nm} ${sel.join('+')}`; let pl; try { pl = m.plan(sel); } catch (e) { bad.push(`${k}: 並べられない ${e.message}`); continue; }
      const got = pl.flatMap(p => p.B.map(b => b.k)); if (got.length !== sel.length || sel.some(v => !got.includes(v))) bad.push(`${k}: 部品が足りない・多い ${got}`);
      pl.forEach((p, u) => { const R = p.B.map(b => [b.x * b.q, b.y * b.q, (b.x + b.w) * b.q, (b.y + 25 + b.h) * b.q]); R.forEach((a, i) => { if (a[0] < 0 || a[2] > p.W + .5 || a[3] > p.H + .5) bad.push(`${k}: ${u + 1}枚目の紙の外`); R.slice(i + 1).forEach(b => { if (a[0] < b[2] - .5 && b[0] < a[2] - .5 && a[1] < b[3] - .5 && b[1] < a[3] - .5) bad.push(`${k}: ${u + 1}枚目で重なる`); }); }); });
      const sk = m.sketch(sel, 320, 206); if (sk.pages !== pl.length || /NaN|undefined|Infinity/.test(sk.svg)) bad.push(`${k}: ミニ見本がおかしい`);
      run(k, () => m.draw(sel), 0, 4); } }
  P.fillText = org;
  if (S.table) bad.push('横長の画像が残っている');
  // 選ぶ画面: はじめは「まとめ」→ 組み合わせのボタン → 印を外す → 何も選ばないと押せない → 作る
  for (const [n, N, x, pages] of [[4, 8, {}, 1], [20, 80, { teams: 4 }, 2]]) { const g = mk(n, N, x), k = `選ぶ画面 ${n}人${N}試合`; await openResultImage(g); await wait(500); const $ = q => document.querySelector(q), on = () => [...document.querySelectorAll('.ri-part input:checked')].map(e => e.value), set = v => $(`#ri-set button[data-v="${v}"]`);
    if (!$('#form-modal').classList.contains('open') || !$('#ri-view svg')) { bad.push(`${k}: 開かない`); continue; }
    if (on().join() !== S.open(g).def.join() || !set('def').classList.contains('on')) bad.push(`${k}: はじめが「まとめ」でない ${on()}`);
    const v = $('#ri-view').getBoundingClientRect(); document.querySelectorAll('.ri-pg').forEach(e => { const b = e.getBoundingClientRect(); if (b.left < v.left || b.right > v.right + .5 || b.top < v.top || b.bottom > v.bottom + .5) bad.push(`${k}: ミニ見本がはみ出す`); });
    const s0 = $('#ri-view').innerHTML; set('rank').click(); if ($('#ri-view').innerHTML === s0 || !on().includes('rank') || on().includes('results')) bad.push(`${k}: 「順位だけ」に変わらない`);
    [...document.querySelectorAll('.ri-part input:checked')].forEach(e => e.click()); if (!$('#ri-go').disabled || !$('.ri-none')) bad.push(`${k}: 何も選んでいないのに押せる`);
    $('.ri-part input[value="trend"]').click(); if ($('#ri-go').disabled || $('#ri-set button.on')) bad.push(`${k}: 1つ選んだ時の印`);
    document.querySelectorAll('.ri-part, #ri-set button').forEach(e => { if (e.scrollWidth > e.clientWidth + 1) bad.push(`${k}: 字がはみ出す ${e.textContent}`); });
    set('def').click(); $('#ri-go').click(); await wait(900); const one = $('#img-preview-img').naturalWidth > 0, many = document.querySelectorAll('#img-preview-more img').length; if (!$('#img-preview').classList.contains('open') || (pages === 1 ? !one || many : many !== pages)) bad.push(`${k}: 画像ができない`);
    closeImagePreview(); if (!$('#form-modal').classList.contains('open')) bad.push(`${k}: 画像を閉じたら選ぶ画面に戻らない`); closeFormModal(); }
  return { bad, imgs };
}"""


def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    out = os.environ.get("IMG_OUT")
    with sync_playwright() as p:
        b = p.chromium.launch()
        c = b.new_context(viewport={"width": 320, "height": 640}, service_workers="block")
        c.route("**/*", lambda r: r.continue_() if f"127.0.0.1:{PORT}" in r.request.url else (
            r.fulfill(content_type="application/javascript", body=FIREBASE_STUB + AUTH_STUB) if "firebase" in r.request.url and r.request.url.endswith(".js") else r.abort()))
        pg = c.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="domcontentloaded")
        pg.wait_for_timeout(900)
        r = pg.evaluate(CHECK, bool(out))
        b.close()
    srv.shutdown()
    if out:
        os.makedirs(out, exist_ok=True)
        for k, v in r["imgs"].items():
            open(os.path.join(out, k.replace(" ", "_") + ".png"), "wb").write(base64.b64decode(v.split(",")[1]))
    for x in r["bad"][:40] + errs:
        print("NG", x)
    if r["bad"] or errs:
        sys.exit(1)
    print("ALL PASS: 画像が作れて、文字がはみ出さない")


if __name__ == "__main__":
    main()

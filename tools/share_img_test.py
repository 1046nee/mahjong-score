# -*- coding: utf-8 -*-
"""結果をまとめた画像（assets/share-img.js）と、選ぶ画面を確かめる（2026-12-22〜）。スタブのFirebase・本番には触らない。
確かめること: 選ぶ画面から縦・横・自分で選ぶ の3つが作れる／名前を伏せる・頭文字にすると、元の名前が画像に出ない／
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
    if (x.teams) { s.teamMode = true; s.teams = Array.from({ length: x.teams }, (_, i) => ({ name: ['レッド', 'ブルー', 'グリーン', 'オレンジ'][i % 4], members: Array.from({ length: Math.floor(n / x.teams) }, (_, k) => i * Math.floor(n / x.teams) + k) })); }
    const c = Array(n).fill(0), g = { id: 'x', name: '冬の麻雀大会', createdAt: Date.parse('2026-12-19T19:00'), settings: s, rounds: [] };
    for (let i = 0; i < N; i++) { const m = [...Array(n).keys()].sort((a, b) => c[a] - c[b] || rnd() - .5).slice(0, np).sort(() => rnd() - .5); m.forEach(v => c[v]++); const p = np === 4 ? [42000 + Math.round(rnd() * 140) * 100, 28000 + Math.round(rnd() * 60) * 100, 18000 + Math.round(rnd() * 60) * 100] : [48000 + Math.round(rnd() * 140) * 100, 33000 + Math.round(rnd() * 60) * 100]; p.push((np === 4 ? 100000 : 105000) - p.reduce((a, b) => a + b)); const r = { id: 'r' + i, points: p, members: m, at: Date.parse('2026-12-19T19:00') + i * 3e6 }; if (x.extra) { r.chips = m.map((_, k) => [3, -1, -2, 0][k]); r.chombo = m.map(() => 0); r.yakitori = m.map(() => 0); } r.scores = roundScores(r, s); g.rounds.push(r); }
    return g; };
  const S = await loadShareImg();
  // 描いた文字を全部控える
  let log = []; const P = CanvasRenderingContext2D.prototype, org = P.fillText;
  P.fillText = function (t, x, y) { const m = this.getTransform(), w = this.measureText(t).width, a = this.textAlign, x0 = a === 'right' ? x - w : a === 'center' ? x - w / 2 : x; log.push({ t: String(t), x0: m.a * x0 + m.e, x1: m.a * (x0 + w) + m.e, y: m.d * y + m.f, rot: !!m.b, W: this.canvas.width, H: this.canvas.height }); return org.apply(this, arguments); };
  const run = (k, f, max) => { log = []; let c; try { const a = f(); if (a.length !== 1) bad.push(`${k}: ${a.length}枚`); c = a[0]; } catch (e) { bad.push(`${k}: 描けない ${e.message}`); return; }
    log.forEach(q => { if (!q.rot && (q.x0 < -1 || q.x1 > q.W + 1 || q.y < 0 || q.y > q.H)) bad.push(`${k}: はみ出し「${q.t}」`); if (/NaN|undefined|null/.test(q.t)) bad.push(`${k}: 変な字「${q.t}」`); });
    if (max && c.height / c.width > max) bad.push(`${k}: 縦に長い ${(c.height / c.width).toFixed(2)}`); if (want) imgs[k] = c.toDataURL(); return log.map(q => q.t).join('\n'); };
  for (const [n, N, x] of [[4, 1], [4, 8], [4, 8, { extra: 1 }], [4, 120], [8, 20], [8, 20, { teams: 2 }], [8, 20, { teams: 2, extra: 1 }], [9, 30, { teams: 4 }], [3, 6, { sanma: 1 }], [6, 40, { sanma: 1, teams: 2 }], [16, 40, { teams: 4 }], [20, 80, { teams: 4 }], [20, 80, { teams: 4, extra: 1 }], [20, 200], [30, 60]]) {
    const g = mk(n, N, x), k = `${n}人${N}試合${x && x.teams ? x.teams + 'チーム' : ''}${x && x.sanma ? '三麻' : ''}${x && x.extra ? 'チップ' : ''}`;
    run('縦 ' + k, () => S.tall(g), n * N <= 1600 ? 1.35 : 1.5); run('縦・結果なし ' + k, () => S.tall(g, { results: false })); run('横 ' + k, () => S.table(g, { dir: 'yoko' })); }
  // 名前を伏せる・頭文字
  const g = mk(12, 12, { teams: 3 }), leak = (k, t) => NM.slice(0, 12).forEach(v => { if (t && t.split(/[\n・ ]/).includes(v)) bad.push(`${k}: 名前が出ている「${v}」`); });
  for (const names of ['hideall', 'initial']) for (const [d, f] of [['縦', o => S.tall(g, o)], ['横', o => S.table(g, { ...o, dir: 'yoko' })]]) leak(`${names} ${d}`, run(`${names} ${d}`, () => f({ names, initials: nameInitials(g.settings.playerNames) })));
  const ini = nameInitials(['ゆうき', 'ユカ', 'さとし', 'naoki', '真由', 'ちか', 'あや']).join(); if (ini !== 'Y1,Y2,S,N,真,T,A') bad.push('頭文字: ' + ini);
  P.fillText = org;
  // 選ぶ画面から作る
  for (const key of ['tate', 'yoko', 'custom']) { openComposeModal(mk(4, 8)); await wait(50); const i = document.querySelector(`input[name="compose-preset"][value="${key}"]`); if (!i) { bad.push('選択肢がない ' + key); continue; } i.click(); await wait(30);
    const vis = q => { const e = document.querySelector(q); return !!e && e.getClientRects().length > 0; }; if (vis('#compose-names') !== (key !== 'custom') || vis('#compose-res-row') !== (key === 'tate')) bad.push('選ぶ画面の出し分け ' + key);
    if (key === 'tate' && document.querySelector('#compose-modal .sheet-box').scrollWidth > document.querySelector('#compose-modal .sheet-box').clientWidth + 1) bad.push('選ぶ画面が横にはみ出す');
    await runCompose(); await wait(400); const im = document.getElementById('img-preview-img'); if (!document.getElementById('img-preview').classList.contains('open') || !im.naturalWidth) bad.push('画像の確認が開かない ' + key); closeImagePreview(); }
  return { bad, imgs };
}"""


def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    out = os.environ.get("IMG_OUT")
    with sync_playwright() as p:
        b = p.chromium.launch()
        c = b.new_context(viewport={"width": 360, "height": 740}, service_workers="block")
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
    print("ALL PASS: 縦・横の画像が1枚で作れて、文字がはみ出さず、伏せた名前が出ない")


if __name__ == "__main__":
    main()

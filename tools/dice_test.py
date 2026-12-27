# -*- coding: utf-8 -*-
"""サイコロの画面（assets/dice.js・openDice）を確かめる（2026-12-24〜）。スタブの Firebase。本番には触らない。
確かめること: 出た目と、3Dのサイコロの上の面が同じ（8本の転がり方×左右の裏返し×6つの目）／目がかたよらない／合計から席の数え方（四麻・三麻）／
自分（A）から A→B→C→D の順に、合計の目だけ数が並ぶ（三麻は A→B→C）・名札どうしや顔に重ならない／ボタンは1つ・振った分だけ記録の行が増える・消せる・閉じて開いても残る／字が隠れない・横にはみ出さない・送らずにボタンが見える（320〜430px）／転がっている間は、絵の上に字が出ない／3Dが使えない端末でも振れる
実行: python tools/dice_test.py
"""
import functools, http.server, json, os, sys, threading
MJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(MJ, "tools"))
from smoke_test import FIREBASE_STUB  # noqa: E402
from account_test import AUTH_STUB  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
PORT = 8811


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


OPEN = """n => { activeGame = { id: 'dicetest' + n, createdAt: Date.now(), settings: { playerNames: ['A','B','C','D'].slice(0, n), numPlayers: n, startPoints: 25000, returnPoints: 30000, uma: [30,10,-10,-30].slice(0, n) }, rounds: [] }; return openDice(); }"""
MATH = """async () => {
  const D = Dice._, J = await D.loadRoll(), bad = []; let n = 0;
  const upFace = q => { const [w, x, y, z] = q, r = [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]; let k = 0; r.forEach((v, i) => { if (Math.abs(v) > Math.abs(r[k])) k = i; }); return [k * 2 + (r[k] > 0 ? 0 : 1), Math.abs(r[k])]; };
  J.r.forEach((_, k) => [false, true].forEach(mir => { const d = D.at(J, k, 99, mir), up = D.upAt(J, k, mir); d.forEach((e, i) => { const [u, flat] = upFace(e.q); n++; if (u !== up[i] || flat < .999) bad.push([k, mir, i, u, up[i], flat]);
    for (let v = 1; v <= 6; v++) { const c = D.ROT.filter(m => D.numAt(m, up[i]) === v); if (c.length !== 4) bad.push(['面の付け方', k, i, v, c.length]); } }); }));
  const op = D.ROT.every(m => [0, 2, 4].every(a => D.numAt(m, a) + D.numAt(m, a + 1) === 7));      // 向かい合う目の合計は7
  const four = [2,3,4,5,6,7,8,9,10,11,12].map(s => Dice.seatOf(s, false)).join(''), three = [2,3,4,5,6,7,8,9,10,11,12].map(s => Dice.seatOf(s, true)).join('');
  return { n, bad, op, rot: D.ROT.length, four, three };
}"""
BOX = """() => { const b = document.querySelector('.form-modal-box'), R = b.getBoundingClientRect(), q = s => { const e = document.querySelector('#form-modal-body ' + s); return e && e.getBoundingClientRect(); }, o = [];
  const roll = q('.dz-roll'), log = q('.dz-log'), res = q('.dz-res'), st = q('.dz-stage'); if (roll.bottom > Math.min(R.bottom, innerHeight) + 1) o.push('ボタンが画面の外 ' + Math.round(roll.bottom)); if (b.scrollWidth > b.clientWidth + 1) o.push('横にはみ出し');
  const nw = document.querySelector('.dz-log tr.new'); if (nw) { const r = nw.getBoundingClientRect(); if (r.bottom > log.bottom + 1 || r.top < log.top + 26) o.push('新しい記録が見えない'); }
  for (const e of document.querySelectorAll('.dz-lb')) { const r = e.getBoundingClientRect(); if (r.left < st.left || r.right > st.right || r.top < st.top || r.bottom > st.bottom) o.push('名札が外 ' + e.textContent); }
  const lb = [...document.querySelectorAll('.dz-lb')].map(e => [e.textContent, e.getBoundingClientRect()]), hit = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1;
  lb.forEach(([n, a], i) => lb.slice(i + 1).forEach(([m, b]) => hit(a, b) && o.push('名札どうしが重なる ' + n + ' / ' + m)));
  const cam = q('.dz-cam'); [[40, 57.5, 60.5, 82], [68, 24, 85.5, 46], [41.5, 3, 58.5, 26], [14.5, 24, 32, 46.5]].forEach((f, i) => { if (document.querySelector('.dz').dataset.three === '1' && !document.querySelector('.dz-lb.p' + i)) return; const F = { left: cam.left + cam.width * f[0] / 100, top: cam.top + cam.height * f[1] / 100, right: cam.left + cam.width * f[2] / 100, bottom: cam.top + cam.height * f[3] / 100 }; lb.forEach(([n, a]) => hit(a, F) && o.push('名札が顔に重なる ' + n + ' → ' + ['手前', '右', '対面', '左'][i])); });
  for (const e of document.querySelectorAll('.dz-res > *')) { const r = e.getBoundingClientRect(); if (r.left < 4 || r.right > innerWidth - 4) o.push('結果の行が外'); }
  const th = [...document.querySelectorAll('.dz-log th')].pop(), c = th.querySelector('.dz-clr'); if (c) { const g = document.createRange(); g.selectNode(th.firstChild); const a = g.getBoundingClientRect(), z = document.createRange(); z.selectNodeContents(c); if (z.getBoundingClientRect().left < a.right + 3) o.push('「当たり」と「消す」がくっつく'); }
  return o; }"""


# 数の並び: 名札の数が、**振った人**から順に 1・2・3… になっていて、最後の数＝合計が、当たった人にある。当たった人が手前にいて、次に振る人になっている
COUNT = """() => { const o = [], three = document.querySelector('.dz').dataset.three === '1', ord = three ? [0, 1, 3] : [0, 1, 2, 3], N = ord.length, L = ord.map(s => document.querySelector(`.dz-lb[data-s="${s}"]`)), tr = [...document.querySelectorAll('.dz-log tbody tr:not(.none)')].pop().children, sum = +document.querySelector('.dz-res .sum').textContent;
  const by = 'ABCD'.indexOf(tr[1].textContent.trim()), hit = 'ABCD'.indexOf(tr[4].textContent.trim()); if (+tr[3].textContent !== sum) o.push('合計'); if (hit !== (by + sum - 1) % N) o.push('当たる人 ' + by + '→' + hit);
  L.forEach((e, k) => { if (e.querySelector('.dz-lt').textContent !== 'ABCD'[k]) o.push('字が違う'); const w = []; for (let i = (k - by + N) % N + 1; i <= sum; i += N) w.push(i); const g = [...e.querySelectorAll('u.in')].map(u => +u.textContent); if (g.join() !== w.join()) o.push('ABCD'[k] + ' の数 ' + g.join() + ' ≠ ' + w.join()); if (e.classList.contains('p0') !== (k === hit)) o.push('手前の人 ' + 'ABCD'[k]); });
  const h = document.querySelectorAll('.dz-lb u.hit'); if (h.length !== 1 || +h[0].textContent !== sum || !h[0].closest('.dz-lb').classList.contains('fix')) o.push('決まりの数の印');
  if (!document.querySelector(`.dz-wall[data-w="${ord[hit]}"]`).classList.contains('fix')) o.push('光る山'); const P = [...document.querySelectorAll('.dz-res .p .dz-lt')].map(e => e.textContent); if (P.join() !== ['ABCD'[by], 'ABCD'[hit]].join()) o.push('結果の字 ' + P); if (!document.querySelector('.dz-roll').textContent.includes('ABCD'[hit] + 'が振る')) o.push('ボタンの字'); if (!document.querySelector('.dz-cam img.bg').src.endsWith(['table', 'table1', 'table2', 'table3'][ord[hit]] + '.webp')) o.push('卓の絵'); return o; }"""


def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ)); srv.handle_error = lambda *a: None; threading.Thread(target=srv.serve_forever, daemon=True).start(); ng = []
    def ok(c, name, info=""): print("  ok " if c else "  NG ", name, "" if c else info, flush=True); c or ng.append(name)
    with sync_playwright() as p:
        b = p.chromium.launch()
        def page(w, h):
            c = b.new_context(viewport={"width": w, "height": h}, locale="ja-JP", timezone_id="Asia/Tokyo")
            c.route("https://www.gstatic.com/firebasejs/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=(FIREBASE_STUB + AUTH_STUB) if "firebase-app-compat" in r.request.url else "")); c.route(lambda u: not u.startswith(f"http://127.0.0.1:{PORT}") and "firebasejs" not in u, lambda r: r.abort())
            g = c.new_page(); g.on("pageerror", lambda e: (print("pageerror", str(e)[:200]), ng.append("pageerror"))); g.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); g.wait_for_timeout(300); return c, g
        rows = lambda g: g.evaluate("[...document.querySelectorAll('.dz-log tbody tr:not(.none)')].map(r => [...r.children].map(c => c.textContent.trim()))")
        def roll(g, n=1):
            for _ in range(n): k = len(rows(g)); g.evaluate("document.querySelector('.dz-roll').click()"); g.wait_for_function("k => document.querySelectorAll('.dz-log tbody tr:not(.none)').length > k", arg=k, timeout=20000); g.wait_for_function("() => { const t = document.querySelector('.dz-log tr.new').children[4].textContent.trim(); return document.querySelector('.dz-lb.p0 .dz-lt').textContent === t && !document.querySelector('.dz-stage.mawaru'); }", timeout=8000)      # 当たった人が手前に来るまで
        c, g = page(390, 844); g.evaluate(OPEN, 4); g.wait_for_function("() => window.Dice && document.querySelector('.dz-roll')"); m = g.evaluate(MATH)
        ok(not m["bad"] and m["n"] == 32 and m["op"] and m["rot"] == 24, "出た目と、3Dの上の面が同じ（転がり方×裏返し×目）", json.dumps(m, ensure_ascii=False)[:400])
        ok(m["four"] == "12301230123" and m["three"] == "13013013013", "合計から席の数え方（四麻・三麻）", m["four"] + " " + m["three"])
        ok(g.evaluate("document.querySelectorAll('#form-modal-body .dz button.dz-roll').length") == 1 and g.evaluate("[...document.querySelectorAll('#form-modal-body button')].filter(e => /振/.test(e.textContent)).length") == 1, "振るボタンは1つだけ")
        g.wait_for_timeout(500); g.evaluate("document.querySelector('.dz-roll').click()"); g.wait_for_timeout(450); ok(g.evaluate("(() => { const s = document.querySelector('.dz-stage'); return !s.classList.contains('go') || [...document.querySelectorAll('.dz-lb')].every(e => +getComputedStyle(e).opacity < .05); })()"), "転がっている間は、絵の上に字を出さない")
        g.wait_for_function("document.querySelectorAll('.dz-log tbody tr:not(.none)').length === 1", timeout=20000); roll(g, 5); R = rows(g)
        ok(len(R) == 6 and [r[0] for r in R] == [str(i) for i in range(1, 7)], "振った分だけ、上から順に記録がたまる", str(R)); ok(g.evaluate("document.querySelector('.dz-log tr.new td').textContent") == "6", "新しい記録に色が付く")
        ok(not g.evaluate(COUNT), "振った人から順に、合計の目だけ数が並ぶ・当たった人が手前で、次に振る", str(g.evaluate(COUNT))); ok(R[0][1] == "A" and all(R[i + 1][1] == R[i][4] for i in range(5)) and all(r[4] == "ABCD"[("ABCD".index(r[1]) + int(r[3]) - 1) % 4] for r in R), "次に振るのは、前に当たった人（記録に、振った人と当たった人が出る）", str(R)); ok(not g.evaluate(BOX), "390px の並び", str(g.evaluate(BOX)))
        g.evaluate("closeFormModal()"); g.wait_for_timeout(300); g.evaluate("openDice()"); g.wait_for_timeout(400); ok(len(rows(g)) == 6, "閉じて開いても、記録が残る"); g.evaluate("document.querySelector('.dz-clr').click()"); ok(len(rows(g)) == 0, "「消す」で記録が消える"); c.close()
        for w, h in ((320, 568), (375, 667), (430, 932)): c, g = page(w, h); g.evaluate(OPEN, 3 if w == 375 else 4); g.wait_for_function("() => window.Dice && document.querySelector('.dz-roll')"); g.wait_for_timeout(500); roll(g, 4); o = g.evaluate(BOX); ok(not o, f"{w}×{h} の並び", str(o)); w == 375 and ok(all(r[4] == "ABC"[("ABC".index(r[1]) + int(r[3]) - 1) % 3] for r in rows(g)) and not g.evaluate(COUNT) and g.evaluate("document.querySelectorAll('.dz-lb').length") == 3, "三麻: 3人で順に数える", str(rows(g))); c.close()
        c, g = page(390, 844); g.evaluate("(() => { const o = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (t, ...a) { return t === 'webgl2' ? null : o.call(this, t, ...a); }; })()"); g.evaluate(OPEN, 4); g.wait_for_function("() => window.Dice && document.querySelector('.dz-flat')", timeout=8000); roll(g, 2); ok(len(rows(g)) == 2, "3Dが使えない端末でも振れる")
        t = g.evaluate("""() => { const r = [0,0,0,0,0,0], o = crypto.getRandomValues.bind(crypto); const f = n => { const lim = 256 - 256 % n, b = new Uint8Array(1); do { o(b); } while (b[0] >= lim); return b[0] % n; }; for (let i = 0; i < 60000; i++) r[f(6)]++; return Math.max(...r.map(v => Math.abs(v - 10000))); }"""); ok(t < 500, "乱数がかたよらない（6万回・1つの目あたりの差）", str(t)); c.close(); b.close()
    srv.shutdown(); print("ALL PASS" if not ng else "NG: " + " / ".join(ng)); sys.exit(1 if ng else 0)


if __name__ == "__main__":
    main()

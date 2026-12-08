# -*- coding: utf-8 -*-
"""画像の文字が横に縮んで細長くならないことを確かめる（2026-12-08〜）。
canvas の fillText に第4引数（maxWidth）を渡すと、入りきらない文字は横に縮められて細長くなる。
画像の文字は「小さくして収める→それでも長ければ折り返して帯を高くする」（imgFitLines / imgHead）で描く。
確かめること: index.html に maxWidth 付きの fillText がない／長い条件・長い名前で帯の各行が幅に収まり、帯が高くなる／
画像（表・カード・自分の成績・ゲームの結果）が作れる。スタブのFirebase。本番には触らない。
実行: python tools/img_text_test.py   （IMG_OUT=フォルダ を付けると画像を書き出す）
"""
import base64
import functools
import http.server
import os
import re
import sys
import threading

MJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(MJ, "tools"))
from smoke_test import FIREBASE_STUB  # noqa: E402
from account_test import AUTH_STUB  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

PORT = 8797


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def max_width_calls(src):
    """fillText( の引数が4つ以上ある行"""
    out = []
    for i, line in enumerate(src.split("\n"), 1):
        for m in re.finditer(r"fillText\(", line):
            k, depth, commas = m.end(), 1, 0
            while k < len(line) and depth:
                c = line[k]
                if c in "([{":
                    depth += 1
                elif c in ")]}":
                    depth -= 1
                elif c == "," and depth == 1:
                    commas += 1
                k += 1
            if commas >= 3:
                out.append(f"index.html:{i}")
    return out


CHECK = r"""() => {
  const res = [], imgs = {};
  const LONG = '2026年1月1日〜2026年12月31日 ・ 四麻 ・ 東風戦と半荘戦 ・ ルールを選択（3件） ・ 25,000点持ち30,000点返し ・ 順位は10試合以上の12人 ・ 2026/12/08 時点';
  const NAME = 'とても長い仲間ページの名前がここに入ります・とても長い名前の続き';
  const m = IMG_MCTX;
  // 帯の各行が幅に収まる（縮めずに）
  for (const W of [340, 540]) {
    for (const o of [{ title: '個人', sub: LONG, right: '四麻' }, { title: NAME, sub: LONG, right: '通算順位（平均着順）', rightMid: true },
                     { title: '自分の成績', sub: '2026年 ・ 2026/12/08 時点', right: 'たろう・じろう・さぶろう・しろう・ごろう・ろくろう', rightMid: true }]) {
      const hd = imgHead(W, o);
      const R = o.right ? imgFitLines(m, o.right, 13, 11, true, Math.round(W * 0.4), 3) : null;
      m.font = imgFont(R ? R.size : 13, true);
      const rw = R ? Math.max(...R.lines.map(l => m.measureText(l).width)) : 0;
      const LW = W - IMG_PAD * 2 - (R ? rw + 14 : 0);
      const T = imgFitLines(m, o.title, 16, 13, true, LW, 3), S = imgFitLines(m, o.sub, 11, 9.5, false, LW);
      for (const [F, bold] of [[T, true], [S, false]]) {
        m.font = imgFont(F.size, bold);
        F.lines.forEach(l => { if (m.measureText(l).width > LW + 0.5) res.push(`W=${W} はみ出し: ${l}`); });
      }
      if (S.lines.length > 1 && hd.h <= IMG_BAND) res.push(`W=${W} 折り返したのに帯が高くならない`);
      if (S.size < 9.5 || T.size < 13) res.push(`W=${W} 文字が小さすぎる`);
    }
  }
  // 短いときは今までの帯の高さのまま
  if (imgHead(540, { title: '個人', sub: '2026年 ・ 四麻', right: '四麻' }).h !== IMG_BAND) res.push('短い条件で帯の高さが変わった');
  // 画像が作れる
  const html = '<table class="tbl"><tr><th>名前</th><th>スコア</th></tr><tr><td>A</td><td>+12.3</td></tr></table>';
  const c1 = buildTablesCanvas('個人', LONG, '四麻', [{ label: 'とても長い見出しの例です '.repeat(5), html }]);
  const c2 = buildTablesCanvas(NAME, '短い条件', '三麻', [{ label: '成績', html }], true);
  const row = { a: { w: 5, l: 3, d: 0, n: 8, scoreA: 120.5, scoreB: 80.2 }, b: { w: 2, l: 4, d: 1, n: 7, scoreA: 60.1, scoreB: 90.4 } };
  const c3 = h2hCardsCanvas('個人', LONG, 'あなた', row, ['a', 'b'], k => k === 'a' ? 'たろう' : 'じろう', () => '#7A6FB0', false);
  [['tables_long', c1], ['tables_name', c2], ['cards_long', c3]].forEach(([k, c]) => { if (!c || !c.toDataURL) res.push(`${k} が作れない`); else imgs[k] = c.toDataURL('image/png'); });
  return { res, imgs };
}"""


def main():
    bad = [f"maxWidth 付きの fillText（文字が細長くなる）: {x}" for x in max_width_calls(open(os.path.join(MJ, "index.html"), encoding="utf-8").read())]
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errors = []
    with sync_playwright() as p:
        br = p.chromium.launch()
        ctx = br.new_context(viewport={"width": 390, "height": 760}, locale="ja-JP")
        ctx.route("https://www.gstatic.com/firebasejs/**", lambda route: route.fulfill(status=200, content_type="application/javascript",
                  body=(FIREBASE_STUB + AUTH_STUB) if "firebase-app-compat" in route.request.url else "/* stub */"))
        ctx.route(lambda url: not url.startswith(f"http://127.0.0.1:{PORT}") and not url.startswith("https://www.gstatic.com/firebasejs"), lambda route: route.abort())
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        pg.wait_for_timeout(500)
        r = pg.evaluate(CHECK)
        bad += r["res"]
        out = os.environ.get("IMG_OUT")
        if out:
            os.makedirs(out, exist_ok=True)
            for k, d in r["imgs"].items():
                open(os.path.join(out, k + ".png"), "wb").write(base64.b64decode(d.split(",")[1]))
        br.close()
    srv.shutdown()
    bad += [f"pageerror: {e}" for e in errors]
    if bad:
        print("NG"); [print(" -", b) for b in bad]; sys.exit(1)
    print("ALL PASS: 画像の文字は縮めずに収まる（maxWidth なし・長い条件は折り返して帯が高くなる）")


if __name__ == "__main__":
    main()

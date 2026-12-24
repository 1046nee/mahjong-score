# -*- coding: utf-8 -*-
"""「お助け」（assets/help.js・openHelp。役の一覧と点数表）を確かめる（2026-12-24〜）。スタブの Firebase。本番には触らない。
確かめること: 役38個の名前と翻が記事 blog-yaku-ichiran と同じ／点数（子・親・ロン・ツモ・満貫以上）が記事 blog-score-table と全部同じ／
「？」は対局中だけ・下の行はいつもある／鳴ける役だけ・翻へ飛ぶ・表を押すと大きく出る／三麻の注意／横にはみ出さない・牌の絵が読める（320〜430px）
実行: python tools/help_test.py
"""
import functools, html, http.server, json, os, re, sys, threading
MJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(MJ, "tools"))
from smoke_test import FIREBASE_STUB  # noqa: E402
from account_test import AUTH_STUB  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
PORT = 8813


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def cells(row): return [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<rt>.*?</rt>|<rp>.*?</rp>", "", c)))).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)]
def tables(name): return [[cells(r) for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S)] for t in re.findall(r"<table[^>]*>(.*?)</table>", open(os.path.join(MJ, name), encoding="utf-8").read(), re.S)]


def article_scores():
    """記事の表 → {(子/親, 符, 翻): (ロン, ツモ)}・満貫以上 {(子/親, 名前): (ロン, ツモ)}"""
    S, L = {}, {}
    for T in tables("blog-score-table.html"):
        if T and len(T[0]) == 4 and T[0][0] == "名前" and len(T) == 6:
            for r in T[1:]: L[False, r[0].split()[0]] = tuple(r[2].split()); L[True, r[0].split()[0]] = tuple(r[3].split())
        if not T or len(T[0]) != 5: continue
        body = [r for r in T if r and re.fullmatch(r"\d+符", r[0])]
        if len(body) == 11:
            oya = any("オール" in c for r in body for c in r)
            for r in body:
                for h, c in enumerate(r[1:], 1):
                    if c == "満貫" or "満貫" in c: S[oya, int(r[0][:-1]), h] = "満貫"; continue
                    p = c.replace("—", "- ").split(); p = [x for x in p if x]; S[oya, int(r[0][:-1]), h] = tuple(p)
    return S, L


def main():
    ng = []
    def ok(c, name, info=""): print("  ok " if c else "  NG ", name, "" if c else str(info)[:500], flush=True); c or ng.append(name)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=MJ)); srv.handle_error = lambda *a: None; threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch()
        def page(w, h, n=4):
            c = b.new_context(viewport={"width": w, "height": h}, locale="ja-JP", timezone_id="Asia/Tokyo")
            c.route("https://www.gstatic.com/firebasejs/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=(FIREBASE_STUB + AUTH_STUB) if "firebase-app-compat" in r.request.url else "")); c.route(lambda u: not u.startswith(f"http://127.0.0.1:{PORT}") and "firebasejs" not in u, lambda r: r.abort())
            g = c.new_page(); g.on("pageerror", lambda e: (print("pageerror", str(e)[:200]), ng.append("pageerror"))); g.goto(f"http://127.0.0.1:{PORT}/", wait_until="load"); g.wait_for_timeout(300)
            g.evaluate("n => { activeGame = { id: 'help' + n, createdAt: Date.now(), settings: { playerNames: ['A','B','C','D'].slice(0, n), numPlayers: n, startPoints: 25000, returnPoints: 30000, uma: [30,10,-10,-30].slice(0, n) }, rounds: [] }; return openHelp(); }", n); g.wait_for_function("() => document.querySelector('.hp-r')"); return c, g
        c, g = page(390, 844)
        # 役: 記事の早見表と同じか
        art = {}
        for T in tables("blog-yaku-ichiran.html"):
            if T and T[0][-2:] == ["門前", "鳴き"]:
                for r in T[1:]: r = r[-3:]; art[r[0].split()[0]] = (r[1], r[2])
        app = g.evaluate("() => Help._.YAKU.flatMap(([g, L]) => L.map(y => [y[0], y[2] >= 13 ? '役満' : y[2] + '翻', !y[3] ? '—' : y[3] >= 13 ? '役満' : y[3] + '翻']))"); d = {a: (m, n) for a, m, n in app}
        ok(len(app) == 38 and len(art) == 38 and d == art, "役38個の名前・門前の翻・鳴いた時の翻が、記事と同じ", [k for k in set(d) | set(art) if d.get(k) != art.get(k)])
        # 点数: 記事の表と同じか
        S, L = article_scores(); bad = []
        T = g.evaluate("() => { const o = {}; for (const oya of [false, true]) { for (const f of Help._.FU) for (let h = 1; h <= 4; h++) { const p = Help._.pay(f, h, oya); o[[oya, f, h]] = !p ? null : p.man ? '満貫' : [p.ron, p.tsumo]; } Help._.LIM.forEach(([n, , b]) => { const p = Help._.payBase(b, oya, true, 30, 5); o[[oya, n]] = [p.ron, p.tsumo]; }); } return o; }")
        def fmt(v, oya):
            if v is None: return ("-",)
            if v == "満貫": return "満貫"
            ron, ts = v; return ((f"{ron:,}" if ron else "-"), *(["-"] if not ts else [f"{ts[0]:,}オール"] if oya else [f"{ts[0]:,}-{ts[1]:,}"]))
        norm = lambda t: t if isinstance(t, str) else tuple(x.replace("〜", "-") for x in t if x != "-") or ("-",)
        for k, v in S.items():
            w = fmt(T[f"{str(k[0]).lower()},{k[1]},{k[2]}"], k[0])
            if norm(w) != norm(v): bad.append((k, w, v))
        for k, v in L.items():
            w = fmt(T[f"{str(k[0]).lower()},{k[1]}"], k[0])
            if norm(w) != norm(v): bad.append((k, w, v))
        ok(len(S) == 88 and len(L) == 10 and not bad, "点数（子・親 各44マス＋満貫以上5つ）が、記事の表と全部同じ", (len(S), len(L), bad[:6]))
        # 動き
        ok(g.evaluate("document.querySelectorAll('.hp-r').length") == 38, "役が38個ならぶ"); g.evaluate("document.querySelector('[data-naki]').click()"); n = sum(1 for _, _, x in app if x != "—"); ok(g.evaluate("document.querySelectorAll('.hp-r').length") == n and g.evaluate("[...document.querySelectorAll('.hp-r .h:last-child')].every(e => e.textContent !== '×')"), "「鳴ける役だけ」", n); g.evaluate("document.querySelector('[data-naki]').click()")
        g.evaluate("document.querySelector('[data-go=\"役満\"]').click()"); g.wait_for_timeout(1100); ok(abs(g.evaluate("document.querySelector('[data-g=\"役満\"]').getBoundingClientRect().top - document.querySelector('.hp-bar').getBoundingClientRect().bottom")) < 6, "翻のボタンで、その場所へ飛ぶ")
        g.evaluate("document.querySelector('[data-tab=ko]').click()"); g.evaluate("document.querySelector('button[data-f=\"30\"][data-h=\"3\"]').click()"); t = g.evaluate("document.querySelector('.hp-out').textContent"); ok("3翻 30符" in t and "3,900" in t and "1,000・2,000" in t, "表を押すと、上に大きく出る", t); g.evaluate("document.querySelector('[data-tab=oya]').click()"); t = g.evaluate("document.querySelector('.hp-out').textContent"); ok("親の3翻 30符" in t and "5,800" in t and "2,000オール" in t, "親の表に切りかえても、同じ所が出る", t)
        ok(g.evaluate("(() => { const i = new Image(); i.src = '/assets/help/tiles.webp'; return i.decode().then(() => i.width === 576 && i.height === 336); })()"), "牌の絵が読める"); ok("ツモ損" not in g.evaluate("document.querySelector('.hp-body').textContent"), "四麻には、三麻の注意を出さない")
        ok(all(os.path.isfile(os.path.join(MJ, u.lstrip("/"))) for u in g.evaluate("[...document.querySelectorAll('.hp-ln a')].map(a => a.getAttribute('href'))")), "記事へのリンクが生きている（書いてある形のまま、本番にあるページか）")
        # 入口
        src = open(os.path.join(MJ, "index.html"), encoding="utf-8").read(); ok(g.evaluate("(() => { const h = scoreMainHtml(activeGame); activeGame.endedAt = 1; const e = scoreMainHtml(activeGame); delete activeGame.endedAt; return h.includes('openHelp()') && !e.includes('openHelp()'); })()"), "右上の「？」は対局中だけ"); ok(src.count('id="help-row"') == 1, "画面の下のリストにもある"); c.close()
        for w, h, n in ((320, 568, 4), (375, 667, 3), (430, 932, 4)):
            c, g = page(w, h, n); o = []
            for tab in ("yaku", "ko", "oya"):
                g.evaluate("t => document.querySelector(`[data-tab=${t}]`).click()", tab); g.wait_for_timeout(200)
                o += g.evaluate("""t => { const b = document.querySelector('.form-modal-box'), o = [], W = b.getBoundingClientRect(); if (b.scrollWidth > b.clientWidth + 1) o.push(t + ' 横にはみ出し'); for (const e of document.querySelectorAll('.hp-h, .hp-r .a, .hp-t table, .hp-out, .hp-r p')) { const r = e.getBoundingClientRect(); if (r.right > W.right + .5 || r.left < W.left - .5) o.push(t + ' 外 ' + e.className); } for (const e of document.querySelectorAll('.hp-t td b, .hp-t td small, .hp-r .n b')) if (e.scrollWidth > e.parentElement.clientWidth + 1) o.push(t + ' 幅 ' + e.textContent); return o.slice(0, 6); }""", tab)
            ok(not o, f"{w}px の並び", o)
            if n == 3: ok("ツモ損" in g.evaluate("document.querySelector('.hp-body').textContent"), "三麻: ツモの注意が出る")
            c.close()
        b.close()
    srv.shutdown(); print("ALL PASS" if not ng else "NG: " + " / ".join(ng)); sys.exit(1 if ng else 0)


if __name__ == "__main__":
    main()

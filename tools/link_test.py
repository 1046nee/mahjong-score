# -*- coding: utf-8 -*-
"""サイトの中のリンクが、本番に本当にあるページを指しているかを調べる（2026-12-24〜。ヘルプの記事へのリンクに .html が無く、「ページが見つかりません」になっていた）。
書いてある形のまま調べる: Firebase Hosting は、/blog-xxx（.html なし）では記事を出さない。
見る所: 全ページの href と、assets の JS の中の "/blog-…" など。#・?・変数（${…}）が入る所は、その前まで。
実行: python tools/link_test.py（1秒。CIがpushごとに実行し、切れているとデプロイが止まる）"""
import glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TOP = r"blog-|news/|score-|faq|about|contact|terms|privacy"
def main():
    red = {r["source"] for r in json.load(open(os.path.join(ROOT, "firebase.json"), encoding="utf-8"))["hosting"].get("redirects", [])} | {"/sample/game", "/sample/team", "/sample/me", "/sample/circle"}; bad = {}; n = 0  # /sample/… は firebase.json の rewrites で index.html が出る（assets/sample.js）
    skip = ("lab", "docs", "tools", "まじゃすこ素材", "node_modules"); F = [f for f in glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "*", "*.html")) + glob.glob(os.path.join(ROOT, "assets", "*.js")) if os.path.relpath(f, ROOT).split(os.sep)[0] not in skip]
    for f in F:
        t = open(f, encoding="utf-8").read(); L = set(re.findall(r'''href=\\?["'](/[^"'#?\\ >]*)''', t)) | set(re.findall(rf"""["'`](/(?:{TOP})[A-Za-z0-9_\-/.]*)["'`#?]""", t)) | {"/" + x for x in re.findall(rf'''href="((?:{TOP}|index)[A-Za-z0-9_\-/.]*)''', t)}
        for u in L:
            if "${" in u or u in red or u == "/": continue
            n += 1; q = os.path.join(ROOT, u.lstrip("/"))
            if not (os.path.isfile(q) or (u.endswith("/") and os.path.isfile(os.path.join(q, "index.html")))): bad.setdefault(u, set()).add(os.path.relpath(f, ROOT))
    for u, s in sorted(bad.items()): print("×", u, "→", "・".join(sorted(s)[:4]))
    print(f"リンク {n}か所・{len(F)}ファイル:", "ALL PASS" if not bad else f"{len(bad)}個が見つからない"); return 1 if bad else 0
if __name__ == "__main__": sys.exit(main())

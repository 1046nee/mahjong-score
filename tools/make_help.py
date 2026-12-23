# -*- coding: utf-8 -*-
"""アプリの「お助け」（assets/help.js）に入れる、役のデータと牌の絵を作る（2026-12-24〜）。
- 役は、記事「麻雀の役一覧」と同じ tools/hai_sheets.py の YAKU・SHORT から（別に書かない＝記事とずれない）。help.js の「const YAKU = …;」の1行を書きかえる
- 牌の絵は、真正面から撮った3Dの牌（tools/machi_sheet/tiles3d_front）を小さくして1枚にまとめた物（assets/help/tiles.webp。9列×4段＝萬・筒・索・字）
実行: python3.13 tools/make_help.py（PIL が要る）"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from hai_sheets import SHORT, YAKU, check  # noqa: E402


def data():
    """[[見出し, [[名前, 読み, 門前の翻, 鳴いた時の翻(0＝鳴くと消える), 条件, 手, アガリ牌, 鳴いた組], …]], …]"""
    out = []
    for g, items in YAKU:
        L = []
        for nm, yomi, m, n, _, ex in items:
            assert not ex or check(ex) is None, nm
            L.append([nm, yomi, m, n or 0, SHORT[nm]] + ([ex["hand"], ex["win"], " ".join(f"{k}:{t}" for k, t in ex.get("melds", []))] if ex else []))
        out.append([g, L])
    return out


def sprite(path, w=64):
    from PIL import Image
    h = round(w * 203 / 154); im = Image.new("RGBA", (w * 9, h * 4), (0, 0, 0, 0)); src = os.path.join(HERE, "machi_sheet", "tiles3d_front")
    for r, s in enumerate("mpsz"):
        for c in range(7 if s == "z" else 9): im.paste(Image.open(os.path.join(src, f"{s}{c + 1}.webp")).convert("RGBA").resize((w, h), Image.LANCZOS), (c * w, r * h))
    im.save(path, quality=82, method=6, alpha_quality=80); return im.size


if __name__ == "__main__":
    js = os.path.join(ROOT, "assets", "help.js"); s = open(js, encoding="utf-8").read(); d = json.dumps(data(), ensure_ascii=False, separators=(",", ":"))
    s, n = re.subn(r"const YAKU = .*;", lambda _: f"const YAKU = {d};", s, count=1); assert n == 1; open(js, "w", encoding="utf-8").write(s)
    p = os.path.join(ROOT, "assets", "help", "tiles.webp"); os.makedirs(os.path.dirname(p), exist_ok=True); print(sprite(p), os.path.getsize(p) // 1024, "KB", "役", sum(len(i) for _, i in data()))

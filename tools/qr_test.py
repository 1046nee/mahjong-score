# -*- coding: utf-8 -*-
"""index.html の QRコード（qrMatrix）を、読み取りの部品（zxing-cpp）で読んで、元の文字に戻るかを確かめる（2026-12-21）。
  pip install zxing-cpp pillow   （Node.js も使う）
  python tools/qr_test.py
試合のURL・見るだけのリンク・招待のリンク・日本語・長い文（型番1〜10）。QRコードの作り方を触ったら通す"""
import io, json, os, re, subprocess, sys, tempfile
from PIL import Image
import zxingcpp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = io.open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
m = re.search(r"(function qrMatrix\(text, high = false\) \{.*?\n\}\n)", html, re.S)
assert m, "index.html に qrMatrix が無い"
TEXTS = ["https://majasco.jp/#AbCdEfGhJk", "https://majasco.jp/#v=abcdefghijkm", "a", "https://majasco.jp/?openExternalBrowser=1#join=ABCDEF",
         "日本語のテキスト・まじゃすこ", "x" * 60, "y" * 120, "z" * 200, "https://majasco.jp/#" + "Q" * 100]
with tempfile.TemporaryDirectory() as d:
    js = os.path.join(d, "t.js")
    io.open(js, "w", encoding="utf-8").write(m.group(1) + "\nconst T = " + json.dumps(TEXTS, ensure_ascii=False) +
                                             ";\nprocess.stdout.write(JSON.stringify(T.flatMap(t => [false, true].map(h => { const m = qrMatrix(t, h); return m && m.map(r => r.map(v => v ? 1 : 0).join('')); }))));\n")
    mats = json.loads(subprocess.run(["node", js], capture_output=True, text=True, encoding="utf-8", check=True).stdout)
ng = 0
# 1つの文を2回: ふつう（M）と、真ん中にアイコンを置く形（H。幅の約2割を塗りつぶして、それでも読めるか）
for k, mat in enumerate(mats):
    t, high = TEXTS[k // 2], k % 2 == 1
    if mat is None: print("--", "H に入らない（M を使う）", t[:40]); ng += not high; continue
    n = len(mat); s = 8; im = Image.new("L", ((n + 8) * s,) * 2, 255)
    for y, r in enumerate(mat):
        for x, c in enumerate(r):
            if c == "1": im.paste(0, ((x + 4) * s, (y + 4) * s, (x + 5) * s, (y + 5) * s))
    if high and n >= 25:
        L = round(n * .2 / 2) * 2 + 1; a = (n - L) // 2 + 4; im.paste(255, (a * s, a * s, (a + L) * s, (a + L) * s)); im.paste(90, (a * s + 4, a * s + 4, (a + L) * s - 4, (a + L) * s - 4))
    res = zxingcpp.read_barcodes(im)
    ok = bool(res) and res[0].text == t
    ng += not ok
    print("OK" if ok else "NG", "アイコンあり" if high else "ふつう", f"型番{(n - 17) // 4}", t[:40])
print("ALL PASS" if not ng else f"{ng} 件 NG")
sys.exit(1 if ng else 0)

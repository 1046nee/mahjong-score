# -*- coding: utf-8 -*-
"""手書きのスコア表の絵（架空の名前と数字）。わざと字が汚く、合計が合わない。python3.13 tools/b3d/score_sheet_tex.py <ZenKurenaido.ttf> <出力.png> [名前4つ（,区切り）] [plain＝赤い丸を描かない（動画の側で描く）]"""
import random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F, OUT = sys.argv[1:3]; NAMES = (sys.argv[3] if len(sys.argv) > 3 else "ゆう,さと,けん,みさ").split(","); PLAIN = "plain" in sys.argv[4:]; R = random.Random(8); W, H = 1200, 1500; im = Image.new("RGB", (W, H), (247, 244, 234)); d = ImageDraw.Draw(im); INK = (44, 48, 60)
def hand(x, y, s, z, col=INK, mess=1.0):
    for c in s:
        k = z * R.uniform(1 - .16 * mess, 1 + .16 * mess); f = ImageFont.truetype(F, int(k)); g = Image.new("L", (int(k * 1.8), int(k * 1.8)), 0); ImageDraw.Draw(g).text((k * .4, k * .2), c, font=f, fill=255, stroke_width=max(1, int(z * .025)), stroke_fill=255); g = g.rotate(R.uniform(-13, 13) * mess, Image.BICUBIC); im.paste(col, (int(x - k * .4), int(y - k * .2 + R.uniform(-9, 9) * mess)), g); x += f.getlength(c) * R.uniform(.86, 1.02)
    return x
def scratch(x, y, w, h, n=7):      # ぐしゃぐしゃに消した跡
    p = [(x + w * (k / (n * 2)) + R.uniform(-6, 6), y + (h if k % 2 else 0) + R.uniform(-10, 10)) for k in range(n * 2 + 1)]; d.line(p, fill=INK, width=7, joint="curve"); d.line([(a + 7, b + 5) for a, b in p[::-1]], fill=INK, width=5, joint="curve")
hand(70, 50, "スコア表", 92); X = [250, 485, 720, 955]; Y0 = 220; RH = 150
for x in [230] + [x + 225 for x in X]: d.line((x + R.uniform(-5, 5), Y0 - 10, x + R.uniform(-8, 8), Y0 + RH * 8), fill=(120, 124, 134), width=4)
for r in range(9): d.line((50, Y0 + RH * r + R.uniform(-5, 5), W - 25, Y0 + RH * r + R.uniform(-9, 9)), fill=(120, 124, 134), width=6 if r in (1, 7) else 3)
for x, n in zip(X, NAMES): hand(x + (70 if len(n) == 1 else 25), Y0 + 18, n, 88)
T = [("+42", "-8", "+11", "-45"), ("-19", "+57", "-3?", "-32"), ("+6", "+15", "-51", "+30"), ("-28", "+9", "+61", "-41"), ("+38", "-22", "-7", "-9"), ("+4", "-36", "+48", "-17")]
for r, row in enumerate(T):
    hand(85, Y0 + RH * (r + 1) + 18, str(r + 1), 86)
    for x, v in zip(X, row): hand(x + 20 + R.uniform(-8, 16), Y0 + RH * (r + 1) + 14 + R.uniform(-8, 8), v, 96, mess=1.5)
for r, c in ((1, 2), (3, 0), (4, 3)): scratch(X[c] + 24, Y0 + RH * (r + 1) + 34, 130, 74); hand(X[c] + 120, Y0 + RH * (r + 1) + 2, ("8", "-23", "6")[(1, 3, 4).index(r)], 60, mess=1.8)
hand(62, Y0 + RH * 7 + 24, "合計", 78)
for x, v in zip(X, ("+43", "+15", "+59", "-114")): hand(x + 12, Y0 + RH * 7 + 18, v, 88, mess=1.4)
if not PLAIN: d.ellipse((X[2] - 6, Y0 + RH * 7 + 2, X[2] + 232, Y0 + RH * 8 - 4), outline=(204, 48, 48), width=8); hand(X[3] + 60, Y0 + RH * 8 + 4, "?", 100, (204, 48, 48))
sm = Image.new("L", (W, H), 0); ds = ImageDraw.Draw(sm); ds.ellipse((560, 640, 860, 800), fill=70); ds.ellipse((180, 980, 420, 1100), fill=55); im.paste((150, 150, 152), (0, 0), sm.filter(ImageFilter.GaussianBlur(34)))      # こすれた跡
im.save(OUT); print("ok", im.size)

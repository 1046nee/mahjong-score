# -*- coding: utf-8 -*-
"""3Dのショート動画の表紙（1080×1920）。動画のコマ1枚を実寸で描いた絵に、題字をのせる。
  NOTO_JP_STATIC=… python tools/b3d/video_thumb.py <背景.png> <出力.jpg> "<小さい札>" "<題字1行目>" "<題字2行目>" [題字の真ん中の高さ=1390] [強調する語=オレンジ]
  決まり: 字は一覧で切られても残る所（x 108〜972・y 285〜1635）の中。人の顔と見せたい物に、字をかけない。行の間は 36px 以上。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import make_clip as MC
from safe import CROP
GR, OR, INK, WHITE = (14, 91, 105), (231, 86, 32), (18, 52, 59), (255, 255, 255)
src, out, tag, a, b = sys.argv[1:6]; cy = int(sys.argv[6]) if len(sys.argv) > 6 else 1390; hot = sys.argv[7] if len(sys.argv) > 7 else ""
im = Image.open(src).convert("RGB").resize((1080, 1920), Image.LANCZOS).convert("RGBA"); WD = CROP[2] - CROP[0] - 20
f = lambda z: MC.font(z, 900)
def fit(s, z):
    while f(z).getlength(s) > WD: z -= 2
    return z
def line(s, z, y, w):
    """白いふち＋影の題字。hot の語だけオレンジ"""
    F = f(z); l, t, r, bt = F.getbbox(s); x = 540 - (l + r) / 2; yy = y - (t + bt) / 2; sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x, yy + 10), s, font=F, fill=(0, 20, 26, 150), stroke_width=w, stroke_fill=(0, 20, 26, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im); d.text((x, yy), s, font=F, fill=WHITE, stroke_width=w, stroke_fill=WHITE); i = s.find(hot) if hot else -1; d.text((x, yy), s, font=F, fill=GR)
    if i >= 0: d.text((x + F.getlength(s[:i]), yy), hot, font=F, fill=OR)
z1, z2 = fit(a, 190), fit(b, 190); h1, h2 = z1 * .9, z2 * .9; top = cy - (h1 + 52 + h2) / 2
line(a, z1, top + h1 / 2, 20); line(b, z2, top + h1 + 56 + h2 / 2, 20)
if tag:
    z = 54; w = f(z).getlength(tag) + 70; y = 340;      # 札は、いつも上の空いた所
    d = ImageDraw.Draw(im); d.rounded_rectangle((540 - w / 2, y - 50, 540 + w / 2, y + 50), 20, fill=GR); l, t, r, bt = f(z).getbbox(tag); d.text((540 - (l + r) / 2, y - (t + bt) / 2), tag, font=f(z), fill=WHITE); print("札の上", y - 50)
print("字の下", round(top + h1 + 52 + h2)); im.convert("RGB").save(out, quality=93)

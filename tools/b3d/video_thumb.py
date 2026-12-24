# -*- coding: utf-8 -*-
"""3Dのショート動画の表紙（1080×1920）。動画のコマ1枚を実寸で描いた絵に、題字を1行のせる。
  NOTO_JP_STATIC=… python tools/b3d/video_thumb.py <背景.png> <出力.jpg> "<題字>" [題字の真ん中の高さ=1330] [字の大きさ=84]
  決まり（2026-12-24 ユーザーの指定）: **題字は1行・大きくしすぎない・字の外に白いふちを付けない・語ごとの色分けをしない**。緑の板に白い字だけ。
  字は一覧で切られても残る所（safe.CROP）の中。人の顔と見せたい物に、字をかけない。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import make_clip as MC
from safe import CROP
src, out, tx = sys.argv[1:4]; cy = int(sys.argv[4]) if len(sys.argv) > 4 else 1330; z = int(sys.argv[5]) if len(sys.argv) > 5 else 84
im = Image.open(src).convert("RGB").resize((1080, 1920), Image.LANCZOS).convert("RGBA")
while MC.font(z, 900).getlength(tx) > CROP[2] - CROP[0] - 100: z -= 2
F = MC.font(z, 900); w, h = F.getlength(tx) + 90, z + 66; ov = Image.new("RGBA", (int(w), h), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((0, 0, int(w) - 1, h - 1), 20, fill=(14, 91, 105, 238))
im.alpha_composite(ov, (int(540 - w / 2), int(cy - h / 2))); l, t, r, b = F.getbbox(tx); ImageDraw.Draw(im).text((540 - (l + r) / 2, cy - (t + b) / 2), tx, font=F, fill=(255, 255, 255)); assert CROP[1] < cy - h / 2 and cy + h / 2 < CROP[3]
im.convert("RGB").save(out, quality=93); print("字の大きさ", z)

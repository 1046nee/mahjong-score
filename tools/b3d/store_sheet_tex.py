# -*- coding: utf-8 -*-
"""雀荘に置いてある、印刷のスコアシートの絵（架空の店・架空の名前）。「全自動卓の中」の、紙とペンで書いて足し引きする場面に使う（2026-12-24 ユーザーの指定）。
1字ずつ書いていく途中の絵を何枚も作る: t00.png＝まだ8回戦を書いていない … tNN.png＝書き終わり。pen.json＝その字のペン先の場所（絵の中の 0〜1）
  python3.13 tools/b3d/store_sheet_tex.py <手書きの字.ttf> <NotoSansJP 700 の ttf> <出力フォルダ>
数字はアプリの画面（jansoucut_appshot.py の8試合）と同じ。紙は 1200×1560
"""
import json, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F, NOTO, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True); W, H = 1200, 1560; GRN = (46, 118, 100); INK = (34, 44, 92); R = random.Random(21)
NAMES = ("ゆう", "さと", "けん", "みさ")
G = [(-21.4, 8.1, -49.0, 62.3), (11.2, 58.9, -50.2, -19.9), (-24.6, -45.7, 64.7, 5.6), (68.1, -50.8, 2.4, -19.7), (8.9, -20.2, 53.6, -42.3), (-51.8, 56.7, -15.9, 11.0), (9.9, 51.8, -49.1, -12.6), (60.2, -22.5, 5.1, -42.8)]
for g in G: assert abs(sum(g)) < .05, g
MISS = {(2, 1): "-47.5", (5, 2): "-19.5"}; fmt = lambda v: ("+" if v > 0 else "-") + f"{abs(v):.1f}"
X0, CW, Y0, RH, HX = 150, 246, 250, 112, 60; X = [X0 + CW * k for k in range(5)]
def base():
    im = Image.new("RGB", (W, H), (250, 249, 243)); d = ImageDraw.Draw(im); f = lambda z: ImageFont.truetype(NOTO, z)
    d.text((60, 28), "スコアシート", font=f(70), fill=GRN); d.text((640, 58), "月　　日", font=f(34), fill=GRN); d.text((890, 58), "卓番", font=f(34), fill=GRN); d.line((620, 112, 840, 112), fill=GRN, width=3); d.line((880, 112, 1130, 112), fill=GRN, width=3)
    d.rectangle((HX, Y0 - 110, X[4], Y0), fill=(222, 238, 231)); d.text((HX + 16, Y0 - 78), "名前", font=f(32), fill=GRN)
    for r in range(10):
        y = Y0 + RH * r; d.line((HX, y, X[4], y), fill=GRN, width=5 if r in (0, 8) else 3 if r == 9 else 2)
        if r < 8: d.text((HX + (30 if r < 9 else 20), y + 32), str(r + 1), font=f(38), fill=GRN)
    d.rectangle((HX, Y0 + RH * 8, X[4], Y0 + RH * 9), fill=(255, 244, 214)); d.text((HX + 8, Y0 + RH * 8 + 32), "合計", font=f(36), fill=GRN); d.line((HX, Y0 + RH * 8, X[4], Y0 + RH * 8), fill=GRN, width=6)
    for x in [HX, *X]: d.line((x, Y0 - 110, x, Y0 + RH * 9), fill=GRN, width=5 if x in (HX, X[4]) else 3)
    d.line((HX, Y0 - 110, X[4], Y0 - 110), fill=GRN, width=5); d.line((HX, Y0 + RH * 9, X[4], Y0 + RH * 9), fill=GRN, width=5)
    d.text((HX, Y0 + RH * 9 + 34), "メモ", font=f(32), fill=GRN); [d.line((HX, Y0 + RH * 9 + 110 + 62 * k, X[4], Y0 + RH * 9 + 110 + 62 * k), fill=(170, 205, 194), width=2) for k in range(3)]
    return im
def stroke(im, x, y, c, z, col=INK, mess=1.0):
    k = z * R.uniform(1 - .10 * mess, 1 + .10 * mess); f = ImageFont.truetype(F, int(k)); g = Image.new("L", (int(k * 1.9), int(k * 1.9)), 0); ImageDraw.Draw(g).text((k * .4, k * .2), c, font=f, fill=255, stroke_width=max(1, int(z * .028)), stroke_fill=255); g = g.rotate(R.uniform(-9, 9) * mess, Image.BICUBIC); im.paste(col, (int(x - k * .4), int(y - k * .2 + R.uniform(-5, 5) * mess)), g); return f.getlength(c) * R.uniform(.90, 1.02)
def write(im, x, y, s, z, mess=1.0, each=None):
    for c in s:
        w = stroke(im, x, y, c, z, mess=mess)
        if each: each(x + w * .5, y + z * .62)
        x += w
im = base()
for x, n in zip(X, NAMES): write(im, x + 34, Y0 - 104, n, 86)
for r, g in enumerate(G[:7]):
    for c, (x, v) in enumerate(zip(X, g)):
        if (r, c) in MISS:      # 書きまちがいを消して、わきに書き直した所
            write(im, x + 12, Y0 + RH * r + 44, MISS[r, c], 52, 1.1); dd = ImageDraw.Draw(im); yy = Y0 + RH * r + 78; dd.line([(x + 10 + 12 * k, yy + (13 if k % 2 else -13) + R.uniform(-4, 4)) for k in range(10)], fill=INK, width=5, joint="curve"); write(im, x + 118, Y0 + RH * r + 6, fmt(v), 60, 1.1)
        else: write(im, x + 16 + R.uniform(-4, 10), Y0 + RH * r + 12, fmt(v), 80, 1.1)
pens = [((X[0] + 20) / W, (Y0 + RH * 7 + 60) / H)]; im.save(os.path.join(OUT, "t00.png")); n = [0]
def snap(px, py): n[0] += 1; pens.append((px / W, py / H)); im.save(os.path.join(OUT, f"t{n[0]:02d}.png"))
for x, v in zip(X, G[7]): write(im, x + 18, Y0 + RH * 7 + 12, fmt(v), 80, 1.1, snap)
tot = [round(sum(g[k] for g in G), 1) for k in range(4)]; assert abs(tot[0] - 60.5) < .01
for x, v in list(zip(X, tot))[:2]: write(im, x + 18, Y0 + RH * 8 + 12, fmt(v), 80, 1.1, snap)
json.dump(dict(n=n[0], pen=pens, row8=sum(len(fmt(v)) for v in G[7]), size=[W, H]), open(os.path.join(OUT, "pen.json"), "w")); print("ok", n[0], "枚", tot)

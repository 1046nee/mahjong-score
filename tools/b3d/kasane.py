# -*- coding: utf-8 -*-
"""3Dのコマの上に、画面や手に持つスマホの**もとの絵**を重ねる（小さく書き出したコマでも、字と枠がくっきり見える）。4すみの場所は、コマの .json に残してある（_scr・_pc＝大きな画面とパソコン、_ph＝スマホ。sumaho3d.py の sumaho_quads）。
  quad(im, 絵, 4すみ, 明るさ)  … 4すみは 左下・右下・右上・左上（0〜1）
  phones(im, A)               … A＝コマの .json。カメラを向いているスマホを全部
"""
import os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
SDIR = os.environ.get("SUMAHO_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "majasco-assets", "3d", "sumaho"); _P = {}
def quad(im, s, q, k=.955, holes=()):
    W, H = im.size; D = [(x * W, y * H) for x, y in q]; L = lambda a, b: float(np.hypot(D[a][0] - D[b][0], D[a][1] - D[b][1])); w, h = max(8, round(max(L(0, 1), L(3, 2)) * 1.15)), max(8, round(max(L(0, 3), L(1, 2)) * 1.15)); s = s.convert("RGBA").resize((w, h), Image.LANCZOS)      # 先に、映る大きさまで縮める（じかに縮めて変形すると、細い線がちらつく）
    S = [(0, h), (w, h), (w, 0), (0, 0)]; x0, y0 = int(min(p[0] for p in D)) - 1, int(min(p[1] for p in D)) - 1; W_, H_ = int(max(p[0] for p in D)) + 2 - x0, int(max(p[1] for p in D)) + 2 - y0; M, V = [], []
    for (x, y), (u, v) in zip(D, S): x -= x0; y -= y0; M += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; V += [u, v]
    g = s.transform((W_, H_), Image.PERSPECTIVE, tuple(np.linalg.solve(np.array(M, float), np.array(V, float))), Image.BICUBIC); a = g.getchannel("A"); g = Image.fromarray((np.asarray(g.convert("RGB")).astype(float) * k).astype(np.uint8)).convert("RGBA"); 
    if holes:      # 手前にある指の所は、もとの3Dの絵を残す
        m = Image.new("L", a.size, 255); d = ImageDraw.Draw(m); [d.polygon([(x * W - x0, y * H - y0) for x, y in P], fill=0) for P in holes if len(P) > 2]; a = ImageChops.multiply(a, m.filter(ImageFilter.GaussianBlur(1.5)))
    g.putalpha(a); im.paste(g, (x0, y0), g)
def phone_tex(n):
    n = n.split(".")[0]      # Blender は、同じ名前の材料を2つ作ると「cam.001」にする
    if n not in _P:      # 角の外は透明にする（スマホの枠: 角＝幅×15%）
        s = Image.open(os.path.join(SDIR, f"sp_{n}.png")).convert("RGBA"); m = Image.new("L", (s.width * 2, s.height * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), s.width * .30, fill=255); s.putalpha(m.resize(s.size, Image.LANCZOS)); _P[n] = s
    return _P[n]
def phones(im, A):
    for n, q, *h in A.get("_ph", ()): quad(im, phone_tex(n), q, holes=h[0] if h else ())

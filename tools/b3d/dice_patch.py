# -*- coding: utf-8 -*-
"""dice3d.py の絵から、アプリの「サイコロ」の画面の画像（assets/dice/*.webp）を作る。よろこぶ絵と三麻の絵は、変わった所だけを切り抜いて重ねる（ふちはぼかす）。場所は assets/dice.js の PATCH に書く。
  python3.13 tools/b3d/dice_patch.py <dice3d.py の出力>"""
import os, re, sys
from PIL import Image, ImageChops, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SRC, OUT = sys.argv[1], os.path.join(ROOT, "assets", "dice"); os.makedirs(OUT, exist_ok=True)
base = Image.open(os.path.join(SRC, "base.png")).convert("RGB"); W, H = base.size; base.save(os.path.join(OUT, "table.webp"), quality=80, method=6); P = {}
for nm, src in ((1, "j1"), (2, "j2"), (3, "j3"), ("no2", "noback")):
    im = Image.open(os.path.join(SRC, src + ".png")).convert("RGB"); d = ImageChops.difference(im, base).convert("L").filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 9 else 0); l, t, r, b = d.getbbox(); F = 10      # F＝ふちのぼかし
    l, t, r, b = max(0, l - F), max(0, t - F), min(W, r + F), min(H, b + F); a = Image.new("L", (r - l, b - t), 255); px = a.load()
    for y in range(b - t):
        for x in range(r - l): e = min(x if l else F, y if t else F, (r - l - 1 - x) if r < W else F, (b - t - 1 - y) if b < H else F); px[x, y] = min(255, int(255 * e / F))
    o = im.crop((l, t, r, b)).convert("RGBA"); o.putalpha(a); o.save(os.path.join(OUT, f"{nm if nm == 'no2' else 'j' + str(nm)}.webp"), quality=80, method=6); P[nm] = [round(l / W, 5), round(t / H, 5), round((r - l) / W, 5), round((b - t) / H, 5)]
js = os.path.join(ROOT, "assets", "dice.js"); s = open(js, encoding="utf-8").read(); s, n = re.subn(r"const PATCH = \{[^}]*\};", "const PATCH = { " + ", ".join(f"{k}: {v}" for k, v in P.items()) + " };", s); assert n == 1; open(js, "w", encoding="utf-8").write(s)
for f in sorted(os.listdir(OUT)): print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")
print(P)

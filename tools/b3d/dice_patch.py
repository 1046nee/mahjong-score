# -*- coding: utf-8 -*-
"""dice3d.py の絵から、アプリの「サイコロ」の画面の画像（assets/dice/*.webp）を作る。よろこぶ絵と三麻の絵は、変わった所だけを切り抜いて重ねる（ふちはぼかす）。場所は assets/dice.js の PATCH に、カメラと牌の山の数字は CAM・LIGHT・WALL に書く。
  python3.13 tools/b3d/dice_patch.py <大きい絵のフォルダ> <回る途中の絵のフォルダ>
名前: 卓＝table.webp（手前がA）・table1〜3.webp ／ よろこぶ絵＝j0〜j3（手前がA）・j<手前の人><場所> ／ 三麻＝no2（手前がA）・n1・n3 ／ 回る途中＝sp0〜3（四麻）・st0〜3（三麻）。90度ずつ、6度おきの16コマを縦に並べた1枚"""
import json, os, re, sys
from PIL import Image, ImageChops, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SRC, SPIN, OUT = sys.argv[1], sys.argv[2], os.path.join(ROOT, "assets", "dice"); os.makedirs(OUT, exist_ok=True); P = {}
CJ = json.load(open(os.path.join(SRC, "cam.json"))); name = lambda k: {"b0": "table", "n0": "no2"}.get(k) or ("table" + k[1] if k[0] == "b" else "j" + k[2] if k[:2] == "j0" else k); rd = lambda k: Image.open(os.path.join(SRC, k + ".png")).convert("RGB"); FULL = {}
for f in range(4):
    base = rd(f"b{f}"); W, H = base.size; base.save(os.path.join(OUT, name(f"b{f}") + ".webp"), quality=78, method=6); FULL[f"s{f}"] = FULL[f"t{f}"] = base
    for nm in [f"j{f}{p}" for p in range(4)] + ([f"n{f}"] if f != 2 else []):
        im = rd(nm); q = [int(v * w_) for v, w_ in zip(CJ["border"][nm], (W, H, W, H))]; q = (q[0] + 3 if q[0] else 0, q[1] + (3 if q[1] else 0), min(W, q[2] - (3 if q[2] < W else 0)), min(H, q[3] - (3 if q[3] < H else 0))); full = base.copy(); full.paste(im.crop(q), q[:2]); im = full      # 描いた所の外は、base と同じ
        if nm[0] == "n": FULL[f"t{f}"] = im
        d = ImageChops.difference(im, base).convert("L").filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 9 else 0); l, t, r, b = d.getbbox(); F = 10      # F＝ふちのぼかし
        l, t, r, b = max(0, l - F), max(0, t - F), min(W, r + F), min(H, b + F); a = Image.new("L", (r - l, b - t), 255); px = a.load()
        for y in range(b - t):
            for x in range(r - l): e = min(x if l else F, y if t else F, (r - l - 1 - x) if r < W else F, (b - t - 1 - y) if b < H else F); px[x, y] = min(255, int(255 * e / F))
        o = im.crop((l, t, r, b)).convert("RGBA"); o.putalpha(a); o.save(os.path.join(OUT, name(nm) + ".webp"), quality=78, method=6); P[nm] = [round(l / W, 5), round(t / H, 5), round((r - l) / W, 5), round((b - t) / H, 5)]
w, h = Image.open(os.path.join(SPIN, "s0006.png")).size
for c in "st":
    for k in range(4):
        sh = Image.new("RGB", (w, h * 16))
        for i in range(16):
            g = (k * 90 + i * 6) % 360; im = FULL.get(f"{c}{g // 90}") if g % 90 == 0 else Image.open(os.path.join(SPIN, f"{c}{g:04d}.png")).convert("RGB"); sh.paste(im.resize((w, h), Image.LANCZOS) if im.size != (w, h) else im, (0, h * i))
        sh.save(os.path.join(OUT, f"s{'p' if c == 's' else 't'}{k}.webp"), quality=52, method=6)
js = os.path.join(ROOT, "assets", "dice.js"); s = open(js, encoding="utf-8").read(); s, n = re.subn(r"const PATCH = \{[^}]*\};", "const PATCH = { " + ", ".join(f"{k}: {v}" for k, v in P.items()) + " };", s); assert n == 1
R, f = CJ["rot"], lambda L: "[" + ", ".join(f"{round(v, 5):g}" for v in L) + "]"
for pat, new in ((r"const CAM = \{.*\};", f"const CAM = {{ lens: {CJ['lens']}, sensor: {CJ['sensor']}, w: 1200, h: 980, loc: {f(CJ['loc'])}, up: {f([x[1] for x in R])}, back: {f([x[2] for x in R])} }};"),
                 (r"const LIGHT = \[.*?\], WALL = \{.*?\};", f"const LIGHT = {f(CJ['light'])}, WALL = {{ y: {CJ['wall'][0]:g}, x: {round(CJ['wall'][1], 4):g}, d: {round(CJ['wall'][2], 4):g}, h: {round(CJ['wall'][3], 4):g} }};")): s, n = re.subn(pat, lambda m: new, s); assert n == 1, pat
open(js, "w", encoding="utf-8").write(s)
for f in sorted(os.listdir(OUT)): print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")
print(P)

# -*- coding: utf-8 -*-
"""avicons.py で描いた png を webp にして置く（2026-12-24）。余白を切ってから小さくする。
  python3.13 tools/b3d/real/avicons_webp.py <大きい牌のフォルダ> <小物のフォルダ>
大きい牌 → assets/tiles3d/big/<名前>.webp（高さ360・コレクションの台とアイコンの見本）／白ポッチは小さい絵（assets/tiles3d/z5p.webp）も作る
小物 → assets/av/<名前>.webp（長い方が232。アイコンは大きくても84pxなので、これで足りる）"""
import glob, os, sys
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
def cut(f): im = Image.open(f).convert("RGBA"); return im.crop(im.getchannel("A").point(lambda a: 255 if a > 6 else 0).getbbox())
def put(im, path, q=84): os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path, "WEBP", quality=q, method=6); return os.path.getsize(path)
tot = 0
for f in sorted(glob.glob(sys.argv[1] + "/*.png")):
    k = os.path.basename(f)[:-4]; im = Image.open(f).convert("RGBA"); tot += put(im, f"{R}/assets/tiles3d/big/{k}.webp")
    if k == "z5p": s = Image.open(f"{R}/assets/tiles3d/z5.webp").size; tot += put(im.resize(s, Image.LANCZOS), f"{R}/assets/tiles3d/z5p.webp")
if len(sys.argv) > 2:
    for f in sorted(glob.glob(sys.argv[2] + "/*.png")):
        im = cut(f); r = 232 / max(im.size); tot += put(im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS), f"{R}/assets/av/{os.path.basename(f)[:-4]}.webp")
print(f"合計 {tot / 1024:.0f}KB")

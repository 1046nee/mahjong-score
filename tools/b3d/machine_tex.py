# -*- coding: utf-8 -*-
"""「点数計算マシン」の月の絵（一筒）。**3Dの一筒の牌（assets/tiles3d/p1.glb）の面から**色と凹凸を取り出して、金色の月にする（牌のイラストは使わない）。
  python3.13 tools/b3d/machine_tex.py <出力のフォルダ>   → moon.png（色）・moon_n.png（凹凸）"""
import io, json, os, struct, sys
import numpy as np
from PIL import Image
out = sys.argv[1]; os.makedirs(out, exist_ok=True); R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
b = open(os.path.join(R, "assets/tiles3d/p1.glb"), "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); D = b[28 + n:]; im = {}
for i in j["images"]: v = j["bufferViews"][i["bufferView"]]; o = v.get("byteOffset", 0); im[i["name"][-1]] = Image.open(io.BytesIO(D[o:o + v["byteLength"]])).convert("RGB")
a = np.asarray(im["c"]).astype(float); ys, xs = np.where(a.mean(2) < 140); cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2; r = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2 + 1; box = tuple(round(q) for q in (cx - r, cy - r, cx + r, cy + r))
c = np.asarray(im["c"].crop(box).resize((1024, 1024), Image.LANCZOS)).astype(float) / 255; red = np.clip((c[..., 0] - c[..., 2] - .05) * 2.4, 0, 1)[..., None]; dark = np.clip((.80 - c.mean(2)) / .45, 0, 1)[..., None] * (1 - red)
o = np.array([1, .93, .70]) * (1 - dark) + np.array([.86, .53, .13]) * dark; o = o * (1 - red) + np.array([.94, .45, .16]) * red
Image.fromarray((np.clip(o, 0, 1) * 255).astype("uint8")).save(os.path.join(out, "moon.png")); im["n"].crop(box).resize((1024, 1024), Image.LANCZOS).save(os.path.join(out, "moon_n.png")); print("月の絵", out)

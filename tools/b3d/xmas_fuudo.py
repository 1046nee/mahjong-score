# -*- coding: utf-8 -*-
"""クリスマスの動画: 着ぐるみのフードの所だけを描き直した絵（xheya_v.py --fuudo）を、コマに重ねる。
フードのふちの白い玉は、作るたびに並びが変わっていて（bm.edges の順）、描いた機械ごとに玉の場所がちがった＝続けて見るとちらつく（2026-12-25）。
  python3.13 tools/b3d/xmas_fuudo.py <コマのフォルダ> <描き直した絵のフォルダ> <出力>   （名前が同じコマだけ。ふちは3pxぼかす）"""
import glob, json, os, sys
import numpy as np
from PIL import Image
def kasane(A, B, box):
    """A に B の box（左・上・右・下の割合）の中を重ねる。ふちの2pxは使わず、そこから4pxでなじませる"""
    H, W = A.shape[:2]; x0, y0, x1, y1 = int(np.ceil(box[0] * W)) + 2, int(np.ceil(box[1] * H)) + 2, int(box[2] * W) - 2, int(box[3] * H) - 2
    if x1 - x0 < 12 or y1 - y0 < 12: return A
    X, Y = np.arange(x0, x1), np.arange(y0, y1); f = lambda v, a, b, e0, e1: np.minimum(np.ones(len(v)) if e0 else np.clip((v - a + 1) / 5, 0, 1), np.ones(len(v)) if e1 else np.clip((b - v) / 5, 0, 1))
    m = (f(Y, y0, y1, y0 <= 3, y1 >= H - 3)[:, None] * f(X, x0, x1, x0 <= 3, x1 >= W - 3)[None])[..., None]; q = A[y0:y1, x0:x1]; A[y0:y1, x0:x1] = q * (1 - m) + B[y0:y1, x0:x1] * m; return A
def main(src, fd, out):
    os.makedirs(out, exist_ok=True); n = 0
    for jp in sorted(glob.glob(os.path.join(fd, "*.json"))):
        nm = os.path.basename(jp)[:-5]; sp = os.path.join(src, nm + ".png"); op = os.path.join(out, nm + ".png")
        if not os.path.exists(sp) or os.path.exists(op): continue
        A = np.asarray(Image.open(sp).convert("RGB")).astype(float)
        for i, box in json.load(open(jp)).items():
            p = next(q for q in (os.path.join(fd, f"{nm}_{i}{e}") for e in (".png", ".webp")) if os.path.exists(q)); A = kasane(A, np.asarray(Image.open(p).convert("RGB")).astype(float), box)
        Image.fromarray(np.round(A).clip(0, 255).astype("uint8")).save(op[:-4] + "_.png"); os.replace(op[:-4] + "_.png", op); n += 1
    print("重ねた", n)
if __name__ == "__main__": main(*sys.argv[1:4])

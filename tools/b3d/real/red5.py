# -*- coding: utf-8 -*-
"""3Dの赤5（m5r・p5r・s5r）を、**赤だけの色**で作る（2026-12-24 ユーザーの指定「黒や紺の要素はなく、赤だけに」）。
もとは、ふつうの5（m5・p5・s5）の今の絵。形・彫り・つや・光はそのままで、インクの所（黒・紺・緑・赤）を、明るさだけ残して赤に置きかえる。いちばん暗い所も黒にせず、濃い赤で止める。
recolor.py は赤5をとばすので、recolor.py をかけたあとは必ずこれもかける（とばしたまま忘れて、赤5だけ黒ずんだえんじ色・黒いふちが残っていた）
  python3.13 tools/b3d/real/red5.py            … assets/tiles3d・tools/machi_sheet/tiles3d_front・lab/3d/tiles-img の赤5を作り直す（何度かけても同じ）
  python3.13 tools/b3d/real/red5.py --check    … 赤5に、黒・紺・緑が残っていないかだけを調べる"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); DIRS = ("assets/tiles3d", "tools/machi_sheet/tiles3d_front", "lab/3d/tiles-img")
RED, DARK, LIGHT = np.array([212, 39, 35.]), np.array([168, 22, 20.]), np.array([246, 150, 142.])      # 赤（ほかの牌と同じ #D42723）・彫りの影（濃い赤）・つや
def lum(a): return a @ np.array([.299, .587, .114])
def red5(im, flat):
    A = np.asarray(im.convert("RGBA")).astype(float); a = A[..., :3]; r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx, mn = a.max(-1), a.min(-1); L = lum(a); h, w = L.shape
    sat = (mx - mn) / np.maximum(mx, 1); yel = ((g - b) / np.maximum(mx, 1) > .42) & (r > g)      # 背の黄色
    face = np.ones_like(L, bool)
    if not flat: face[int(h * .80):] = False; face[:, int(w * .85):] = False      # 表の面だけ（横と背はさわらない）
    core = ((L < 118) | (sat > .42)) & ~yel & (A[..., 3] > 200) & face
    if flat: core[:int(h * .06)] = False; core[int(h * .94):] = False; core[:, :int(w * .06)] = False; core[:, int(w * .94):] = False      # ふちの線は牌の輪郭（灰色）
    near = np.asarray(Image.fromarray((core * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.7))).astype(float) / 255; W = np.array([253, 252, 244.])
    # インクの種類（黒と紺・緑・もとから赤）ごとに、いちばん多い明るさを測り、そこが同じ赤（RED）になるようにそろえる。それより暗い所＝彫りの影（濃い赤）、明るい所＝つや
    hot = (r - np.maximum(g, b)) / np.maximum(r, 1) > .25; grn = (g > r * 1.15) & (g > b * 1.05); mid = np.full_like(L, 30.0)
    for m_ in (~hot & ~grn, grn, hot):
        v = L[core & m_ & (L < 150)]
        if len(v) > 60: H, E = np.histogram(v, 30, (0, 150)); H = np.convolve(H, [1, 2, 1], "same"); mid[m_] = max(24.0, (E[H.argmax()] + E[H.argmax() + 1]) / 2)
    soft = np.asarray(Image.fromarray(np.where(core, mid, 0).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))).astype(float); mid = np.where(core, mid, np.maximum(soft, 24.0))      # ふちのぼけた所も、となりのインクの明るさでそろえる
    lo = np.clip(L / mid, 0, 1)[..., None]; up = np.clip((L - mid) / (lum(W) - mid), 0, 1)[..., None]
    ink = DARK * (1 - lo) + RED * lo; ramp = np.where(up < .45, ink + (LIGHT - ink) * (up / .45) ** 1.4, LIGHT + (W - LIGHT) * ((up - .45) / .55)); k = near[..., None]; A[..., :3] = np.clip(a * (1 - k) + ramp * k, 0, 255); return shiro(Image.fromarray(A.astype(np.uint8), "RGBA"), flat)
def shiro(im, flat=False):
    """まん中の1つだけ、白ぬきの所がピンク（もとの五筒・五索の絵の色）なので、ほかの4つと同じ白にする（2026-12-24 ユーザーの指定）。赤いインクとつやは、さわらない"""
    A = np.asarray(im.convert("RGBA")).astype(float); a = A[..., :3]; h, w = a.shape[:2]; mx = a.max(-1); s = (a[..., 0] - a[..., 1:].max(-1)) / np.maximum(mx, 1); L = lum(a); k = np.clip((.36 - s) / .09, 0, 1) * np.clip((s - .03) / .03, 0, 1) * (L > 160) * (A[..., 3] > 200)
    if not flat: k[int(h * .80):] = 0; k[:, int(w * .85):] = 0
    W = np.minimum(253, mx * 1.02)[..., None] * np.array([1, .996, .97]); A[..., :3] = a * (1 - k[..., None]) + W * k[..., None]; return Image.fromarray(A.round().astype(np.uint8), "RGBA")
def nokori(im):
    """赤くない濃い色（黒・紺・緑）が表の絵の中に残っている割合（%）"""
    A = np.asarray(im.convert("RGBA")).astype(float); r, g, b = A[..., 0], A[..., 1], A[..., 2]; h, w = r.shape; m = np.zeros_like(r, bool); m[int(h * .09):int(h * .78), int(w * .09):int(w * .82)] = True; L = lum(A[..., :3]); return float((m & (L < 110) & (r < 1.9 * np.maximum(g, b))).sum() / m.sum() * 100)
if __name__ == "__main__":
    bad = 0
    for d in DIRS:
        for c in "mps":
            p = os.path.join(ROOT, d, c + "5r.webp"); q = os.path.join(ROOT, d, c + "5.webp")
            if not os.path.exists(p) or not os.path.exists(q): continue
            if "--check" not in sys.argv: ll = b"VP8L" in open(p, "rb").read(40); red5(Image.open(q), "front" in d).save(p, "WEBP", lossless=ll, quality=92, method=6)
            v = nokori(Image.open(p)); bad += v > .05; print(f"{d}/{c}5r  黒・紺・緑の残り {v:.2f}%", "○" if v <= .05 else "×")
    if "--check" not in sys.argv:      # 大きい絵（Blender で描いた物）と png は、ピンクを白にするだけ
        for d, e, o in (("assets/tiles3d/big", "webp", dict(quality=92, method=6)), ("tools/b3d/tiles3d", "png", {})):
            for c in "ps": p = os.path.join(ROOT, d, f"{c}5r.{e}"); shiro(Image.open(p)).save(p, e.upper(), **o)
    sys.exit(1 if bad else 0)

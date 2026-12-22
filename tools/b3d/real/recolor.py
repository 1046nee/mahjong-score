# -*- coding: utf-8 -*-
"""3Dの牌（assets/tiles3d の glb と webp）の絵の色だけを、発色よくする（2026-12-22 ユーザーの指定「赤を赤っぽく」「濃緑は濃さを残したまま緑を出す」「紺は青くせず、黒っぽく」）。
形・彫り・つやは変えない。黒い字（萬子の数字・東南西北）は黒のまま。**1回だけかける**（かけ直すときは git から前の絵に戻してから。--rev で前の版を指定すると、そこから作る）
  python tools/b3d/real/recolor.py --rev e714d42"""
import io, json, os, struct, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); D = "assets/tiles3d"; REV = sys.argv[sys.argv.index("--rev") + 1]
RED, BLUE, GREEN = np.array([212, 39, 35.]), np.array([15, 21, 44.]), np.array([19, 93, 41.])      # 赤 #D42723・緑 #135D29 はユーザーが送った一索の絵の色（2026-12-22）
PAPER0, PAPER1 = np.array([235, 232, 222.]), np.array([241, 240, 233.])      # 牌の地の色（前 → 今）。黄ばみをへらして少し白く（2026-12-22 ユーザーの指定）
def lin(c): c = c / 255; return float(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
FLAT = False      # 真正面からの絵（側面が写らない）
def lum(a): return a @ np.array([.299, .587, .114])
def paint(im, code, photo):
    """photo＝3Dに描いた絵（影・つや・背の黄色が入る）。インクの所だけに色を置く"""
    A = np.asarray(im.convert("RGBA")).astype(float); a = A[..., :3]; mx, mn = a.max(-1), a.min(-1); sat = (mx - mn) / np.maximum(mx, 1); r, g, b = a[..., 0], a[..., 1], a[..., 2]; L = lum(a)
    W = np.array([253, 252, 244.]) if photo else np.array([235, 232, 222.]); hot = (r - np.maximum(g, b)) / np.maximum(r, 1); yel = (g - b) / np.maximum(mx, 1) > .42      # yel＝背の黄色
    red = np.clip((hot - .10) / .16, 0, 1) * ~yel; dark = code[0] == "p" or code == "z6" or code[0] == "s"
    core = ((L < 105) | (red > .5)) & ~yel & (A[..., 3] > 200); near = np.asarray(Image.fromarray((core * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5 if photo else 7)).filter(ImageFilter.GaussianBlur(.7))).astype(float) / 255
    if photo and not FLAT: h, w = L.shape; near[int(h * .80):] = 0; near[:, int(w * .85):] = 0      # 表の面だけ（横と背の黄色のふちに色をつけない）
    if photo:      # 3Dに描いた絵: 白い本体の黄ばみだけをへらす（背の黄色・インクはそのまま）
        k_ = (~yel & (sat < .30) & (L > 95))[..., None]; m_ = (a[..., 0] + a[..., 1])[..., None] / 2; w_ = a.copy(); w_[..., 2:] += (m_ - w_[..., 2:]) * .42; a = np.where(k_, np.clip(w_ * 1.008, 0, 255), a)
    else: a = np.clip(a * (PAPER1 / PAPER0), 0, 255); W = PAPER1
    out = a.copy(); base = {"r": 57.0, "d": 14.0}
    t = np.clip((lum(W) - L) / (lum(W) - base["r"]), 0, 1)[..., None]; k = (red * near)[..., None]; out = out * (1 - k) + (W * (1 - t) + RED * t) * k
    if dark:
        ink = BLUE if code[0] == "p" else GREEN; t = np.clip((lum(W) - L) / (lum(W) - (42.0 if code[0] == "s" and code != "s1" else base["d"])), 0, 1)[..., None]; k = ((1 - red) * near)[..., None]; out = out * (1 - k) + (W * (1 - t) + ink * t) * k
    A[..., :3] = np.clip(out, 0, 255); return Image.fromarray(A.astype(np.uint8), "RGBA")
def old(p, rev=None): return subprocess.run(["git", "show", f"{rev or REV}:{p}"], cwd=ROOT, capture_output=True, check=True).stdout
def glb(code, d=None):
    p = f"{d or D}/{code}.glb"; b = old(p); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); bin_ = b[28 + n:]; new = b""
    face = next((i["bufferView"] for i in j.get("images", []) if i["name"].endswith("_c")), None)
    if face is None: return
    for i, v in enumerate(j["bufferViews"]):
        o = v.get("byteOffset", 0); d = bin_[o:o + v["byteLength"]]
        if i == face: buf = io.BytesIO(); paint(Image.open(io.BytesIO(d)), code[:2], False).convert("RGB").save(buf, "WEBP", quality=88, method=6); d = buf.getvalue()
        new += b"\0" * (-len(new) % 4); v["byteOffset"] = len(new); v["byteLength"] = len(d); new += d
    for m in j["materials"]:
        if m["name"].startswith("ivory"): m["pbrMetallicRoughness"]["baseColorFactor"] = [lin(c) for c in PAPER1] + [1]
    new += b"\0" * (-len(new) % 4); j["buffers"][0]["byteLength"] = len(new); js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode(); js += b" " * (-len(js) % 4)
    open(os.path.join(ROOT, p), "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(new)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(new), b"BIN\0") + new)
if __name__ == "__main__":
    n = 0
    for c in [f"{s}{k}" for s in "mps" for k in range(1, 10)] + [f"z{k}" for k in range(1, 8)]:
        glb(c); p = f"{D}/{c}.webp"; paint(Image.open(io.BytesIO(old(p))), c, True).save(os.path.join(ROOT, p), "WEBP", quality=88, method=6, exact=False); n += 1
    print("ok", n)
    # 真正面からの絵（待ちの形の表 tools/machi_sheet）と、見本ページ（lab/3d）の牌も同じ色にする
    FLAT = True; f = "tools/machi_sheet/tiles3d_front"
    for x in sorted(os.listdir(os.path.join(ROOT, f))):
        c = x[:-5]; q = f"{f}/{x}"; im = Image.open(io.BytesIO(old(q, "2ffc948"))); lossless = b"VP8L" in old(q, "2ffc948")[:40]; paint(im, c[:2] if c[0] in "mpsz" else c, True).save(os.path.join(ROOT, q), "WEBP", lossless=lossless, quality=92, method=6); n += 1
    FLAT = False
    for x in sorted(os.listdir(os.path.join(ROOT, "lab/3d/tiles"))):
        if x.endswith(".glb") and x[0] in "mpsz": glb(x[:-4], "lab/3d/tiles"); n += 1
    for x in sorted(os.listdir(os.path.join(ROOT, "lab/3d/tiles-img"))):
        if x[0] in "mpsz" and x.endswith(".webp"): q = f"lab/3d/tiles-img/{x}"; paint(Image.open(io.BytesIO(old(q))), x[:2], True).save(os.path.join(ROOT, q), "WEBP", quality=88, method=6); n += 1
    print("全部", n)

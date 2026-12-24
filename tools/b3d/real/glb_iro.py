# -*- coding: utf-8 -*-
"""コレクションの「3Dで回す」用の牌を、ふつうの牌の glb から作る（2026-12-24）: 赤五3種（m5r・p5r・s5r＝インクを全部、赤だけに）。白ポッチは pochi.py（赤い点を凹ませる）。
形・彫り・つやはそのままで、表の絵（_c）だけを差しかえる。牌の裏（back）は 白（z5.glb）を裏返して見せるので、ファイルは作らない
  python3.13 tools/b3d/real/glb_iro.py   （recolor.py で牌の色を変えたら、かけ直す）"""
import io, json, os, struct
import numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "tiles3d")
def aka(im):
    """scene.py の _red_mat と同じ: 地の色からの濃さだけを残して、赤に置きかえる"""
    a = np.asarray(im.convert("RGB")).astype(float) / 255; lum = a @ np.array([.299, .587, .114]); paper = np.median(a[lum > .8], axis=0); pl = paper @ np.array([.299, .587, .114]); sat = a.max(2) - a.min(2)
    t = np.maximum(np.clip((pl - lum) / (pl - .30), 0, 1), np.clip((sat - .06) / .45, 0, 1)); t = np.clip((t - .32) / .5, 0, 1)[..., None]      # 薄い所（まん中の1つの、白ぬきのピンク）は、地の白にする
    return Image.fromarray(((paper * (1 - t) + np.array([.83, .153, .137]) * t) * 255 + .5).astype(np.uint8))
for src, dst, f in (("m5", "m5r", aka), ("p5", "p5r", aka), ("s5", "s5r", aka)):
    b = open(f"{D}/{src}.glb", "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); bin_ = b[28 + n:]; new = b""; face = next(i["bufferView"] for i in j["images"] if i["name"].endswith("_c"))
    for i, v in enumerate(j["bufferViews"]):
        o = v.get("byteOffset", 0); d = bin_[o:o + v["byteLength"]]
        if i == face: buf = io.BytesIO(); f(Image.open(io.BytesIO(d))).save(buf, "WEBP", quality=88, method=6); d = buf.getvalue()
        new += b"\0" * (-len(new) % 4); v["byteOffset"] = len(new); v["byteLength"] = len(d); new += d
    new += b"\0" * (-len(new) % 4); j["buffers"][0]["byteLength"] = len(new); js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode(); js += b" " * (-len(js) % 4)
    open(f"{D}/{dst}.glb", "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(new)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(new), b"BIN\0") + new); print(dst, len(new) // 1024, "KB")

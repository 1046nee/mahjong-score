# -*- coding: utf-8 -*-
"""Poly Haven（https://polyhaven.com）の素材を取ってくる。素材は全部 CC0（クレジットの表記はいらない）。
空（HDRI）・質感（色・粗さ・凹凸の絵）・3Dモデル（glTF）。取ってきた物は PH_CACHE（既定は ./.polyhaven）に置き、公開リポジトリには入れない。

  import polyhaven as PH
  PH.hdri("night_bridge", "2k")            → .hdr のパス
  PH.texture("asphalt_02", "1k")           → {"diff": ..., "rough": ..., "nor": ..., "disp": ...}
  PH.model("street_lamp_01", "1k")         → .gltf のパス（中で使う絵も同じ所に取ってくる）
"""
import json, os, urllib.request

API = "https://api.polyhaven.com"
UA = {"User-Agent": "majasco-video-tools/1.0"}


def _cache():
    d = os.environ.get("PH_CACHE") or os.path.join(os.getcwd(), ".polyhaven"); os.makedirs(d, exist_ok=True); return d


def _get(url, fp):
    if os.path.exists(fp): return fp
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, open(fp + ".part", "wb") as f: f.write(r.read())
    os.replace(fp + ".part", fp); return fp


def files(id_):
    fp = os.path.join(_cache(), id_, "files.json")
    if not os.path.exists(fp): _get(f"{API}/files/{id_}", fp)
    return json.load(open(fp, encoding="utf-8"))


def hdri(id_, res="2k"):
    u = files(id_)["hdri"][res]["hdr"]["url"]; return _get(u, os.path.join(_cache(), id_, os.path.basename(u)))


def texture(id_, res="1k"):
    f = files(id_); out = {}
    for k, key in (("diff", "Diffuse"), ("rough", "Rough"), ("nor", "nor_gl"), ("disp", "Displacement"), ("arm", "arm")):
        if key in f and res in f[key]:
            fmt = "jpg" if "jpg" in f[key][res] else "png" if "png" in f[key][res] else next(iter(f[key][res]))
            u = f[key][res][fmt]["url"]; out[k] = _get(u, os.path.join(_cache(), id_, os.path.basename(u)))
    return out


def model(id_, res="1k"):
    g = files(id_)["gltf"][res]["gltf"]; d = os.path.join(_cache(), id_, res)
    main = _get(g["url"], os.path.join(d, os.path.basename(g["url"])))
    for rel, inc in g.get("include", {}).items(): _get(inc["url"], os.path.join(d, rel))
    return main


if __name__ == "__main__":
    import sys
    k, id_ = sys.argv[1], sys.argv[2]; res = sys.argv[3] if len(sys.argv) > 3 else None
    print({"hdri": hdri, "texture": texture, "model": model}[k](id_, res or ("2k" if k == "hdri" else "1k")))

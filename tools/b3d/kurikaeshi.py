# -*- coding: utf-8 -*-
"""3Dの場面を**1回だけ組んで、手直しと試し描きを何度もくり返す**（組むのに2〜4分かかる店などで使う。2026-12-24）。
場面のファイルを「組む所（A）」と「何度も読み直す所（B）」に、MARK の行で分けておく。
  1. scene.py … --kuri <フォルダ>  → A を組んだあと、フォルダの go.json を待つ
  2. go.json = {"frames": ["nage", …], "size": [270, 480], "samples": 8, "out": "…", "py": "print(1)"}  → B を読み直して描き、done.json に結果（エラーも）を書く
  3. {"end": true} で終わる
B で作った物（オブジェクト・材質・形）は、読み直す前に全部消すので、同じ名前で作り直せる
"""
import json, os, sys, time, traceback
MARK = "# ===== B（ここから下は、何度も読み直せる） ====="
def kuri(G, me, d, draw):
    """G＝場面のファイルの globals()・me＝場面のファイル・d＝やり取りのフォルダ・draw(名前の並び, 出力)＝描く関数の名前（B の中にある）"""
    import bpy
    os.makedirs(d, exist_ok=True); K = ("objects", "materials", "meshes", "curves", "lights"); base = G["_KURI0"]; go, done = os.path.join(d, "go.json"), os.path.join(d, "done.json"); print("KURI 待っている", flush=True)
    while True:
        if not os.path.exists(go): time.sleep(.3); continue
        time.sleep(.1); q = json.load(open(go, encoding="utf-8")); os.remove(go); t0 = time.time(); r = {"ok": True}
        if q.get("end"): json.dump(r, open(done, "w")); return
        try:
            if q.get("reload", True):
                for k in K:
                    c = getattr(bpy.data, k); [c.remove(x) for x in list(c) if x.name not in base[k]]
                s = open(me, encoding="utf-8").read(); G["_KURI_ON"] = True; exec(compile(s[s.index(MARK):], me, "exec"), G)
            if q.get("size"): R = bpy.context.scene.render; R.resolution_x, R.resolution_y = q["size"]
            if q.get("samples"): bpy.context.scene.cycles.samples = q["samples"]
            if q.get("py"): exec(q["py"], G)
            if q.get("frames"): r["heads"] = G[draw](q["frames"], q["out"])
        except Exception: r = {"ok": False, "err": traceback.format_exc()[-1800:]}
        r["sec"] = round(time.time() - t0, 1); json.dump(r, open(done + "_", "w"), ensure_ascii=False); os.replace(done + "_", done); print("KURI", r["ok"], r["sec"], flush=True)
def wasureru(G):
    """名前で覚えている材質・形（_PM・_BC・_TM など、G の中の辞書）から、消えた物を外す（残すと、消えた物を指して止まる）"""
    def dead(v):
        try: v.name; return False
        except ReferenceError: return True
        except Exception: return False
    for d in [v for v in list(G.values()) if isinstance(v, dict) and v is not G]: [d.pop(k) for k, v in list(d.items()) if hasattr(type(v), "bl_rna") and dead(v)]
def kiroku():
    """A を組み終わった時の、物の名前（B で作った物だけを消すため）"""
    import bpy
    return {k: {x.name for x in getattr(bpy.data, k)} for k in ("objects", "materials", "meshes", "curves", "lights")}

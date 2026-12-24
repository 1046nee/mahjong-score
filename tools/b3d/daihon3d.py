# -*- coding: utf-8 -*-
"""**台本（daihon.py）の動画の3Dを書き出す、共通の枠**（2026-12-24）。場面のファイル（sasou3d.py など）の終わりで exec して、daihon_run(...) を1回呼ぶ。動画ごとに書くのは「場面の表」と「動き v_場面(u, d)」だけ。
  場面の表 SCN＝{場面: dict(
      go=v_場面,                                   … u＝場面の頭からの秒・d＝長さ。人と物を置く（毎コマ。ugoki.py の部品で書く）
      cam=(場所, 見る所, レンズ, しぼり), move=("yori", 1.0),   … 着いた時のカメラと、撮り方（ugoki.CAM）・大きさ
      cuts=[(割合, cam, move, dict(must=…)), …],     … 場面の途中でカメラを切り替える時（声が4秒より長い時は必ず）
      must=(必ず入れる人), free=(切れてよい人), hide=(出さない人), top=…)}      … framefit.py へ。人は番号か名前
  setup(場面) → go(u, d) → done(場面) の順に、毎コマ呼ぶ
書き出し: --timeline <daihon.py --timeline の出力>（コマの番号は、テンポを詰めたあとの秒×FPS。動きは作った時の長さのまま Warp.old で描く）
  --dry N  … **絵を描かずに**、Nコマおきに 体のつなぎ目・なめらかさ・端で切れる人 を確かめ、線画（dry/f0000.png）を残す（1コマ0.2秒ほど。動きの下書きの確かめ）
  --fit_only 0/4 … 画角だけを、4つに分けて先に計算する
  --onaji 60 ／ --yure 0/4 … 描く順で絵が変わらないか・震えと刻みがないか（koma.py。**本番の大きさは、この2つを通していないと描かない**）
"""
import time
from framefit import Fit, rect_of
from ugoki import camera, cam_check, Nameraka
from bpy_extras.object_utils import world_to_camera_view as _wcv
def daihon_run(name, SCN, heads, setup=lambda k: None, done=lambda k: None, texts=None, people=None, things=None, floor=None, at=(.34, .50, .66, .82, .97)):
    """heads()＝コマの .json に残す、人と印の場所。things＝{名前: 物}＝なめらかさを見る物。floor()＝線画に描く四角（世界の4すみの並び）"""
    import daihon
    P = people or PEOPLE; N_ = lambda q: tuple(NM[x] if isinstance(x, int) else x for x in q)
    TL0 = json.load(open(arg("--timeline", ""), encoding="utf-8")); WPT, TA = daihon.retime(name, TL0, SCN); K3 = [s["key"] for s in TL0 if s["key"] in SCN]; OLD = {s["key"]: s["t"] for s in TL0 if s["key"] in SCN}; NEW = {s["key"]: s["t"] for s in TA if s["key"] in SCN}
    print("3Dの場面", len(K3), "・3Dで描かない場面", [s["key"] for s in TL0 if s["key"] not in SCN], "・台本に無い場面", [k for k in SCN if k not in OLD], flush=True); NOW = [K3[0]]; OPT = ("must", "free", "hide", "top", "kmin"); SEG, FO = [], {}
    def shots(k):      # [(始まりの割合, カメラ, 撮り方, 画角の決まり), …]
        c = SCN[k]; return [(0.0, c["cam"], c.get("move", ("yori", 1.0)), c)] + [(q, cm, mv, o) for q, cm, mv, o in c.get("cuts", ())]
    for k in K3:
        S = shots(k); a, b = OLD[k]
        for j, (q, _, _, o) in enumerate(S): key_ = k + (str(j) if j else ""); SEG.append((key_, a + (b - a) * q, a + (b - a) * (S[j + 1][0] if j + 1 < len(S) else 1.0))); FO[key_] = {x: (N_(o[x]) if x in ("must", "free", "hide") else o[x]) for x in OPT if x in o}
    def pose(t):
        k = next((k for k in K3 if OLD[k][0] <= t < OLD[k][1]), K3[-1]); a, b = OLD[k]; u, d = t - a, b - a; NOW[0] = k; setup(k); SCN[k]["go"](u, d); done(k); S = shots(k); j = max(i for i, s in enumerate(S) if u >= s[0] * d - 1e-9); q0, (loc, tgt, lens, fs), mv, o = S[j]; q1 = S[j + 1][0] if j + 1 < len(S) else 1.0
        L, T, z = camera(mv[0], tuple(loc), tuple(tgt), lens, (u / d - q0) / (q1 - q0), mv[1]); L, T = V3(L), V3(T); cam.location = L; cam.rotation_euler = (T - L).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = z * WIDE; cam_data.shift_x = cam_data.shift_y = 0; cam_data.dof.focus_distance = o.get("focus", (T - L).length); cam_data.dof.aperture_fstop = fs; bpy.context.view_layer.update(); return k
    from onaji import Modosu; pose = Modosu(P, (), globals()).wrap(pose)      # どの順に描いても、同じ秒は同じ絵にする（毎コマ、始めの形に戻してから作る）
    cam_check([(k + (str(j) if j else ""), s[2][0]) for k in K3 for j, s in enumerate(shots(k))])
    FIT = Fit(sc, cam, P, texts=texts or {}); FIT.plan(SEG, pose, os.path.join(OUT, "fit_" + name), FO, at=at, part=arg("--fit_only", ""))
    if arg("--fit_only", ""): return
    F_ = [f for f in range(int(TA[-1]["t"][1] * FPS)) if any(a <= f / FPS < b for a, b in NEW.values())]; T = lambda k, u=.5: int((NEW[k][0] + (NEW[k][1] - NEW[k][0]) * u) * FPS); sel = arg("--frames", ""); todo = eval(sel, {"range": range, "NF": F_[-1] + 1, "T": T, "F": F_}) if sel else F_; old = lambda f: WPT.old(f / FPS) + 1e-6
    todo = [todo] if isinstance(todo, int) else todo; dry = int(arg("--dry", "0")); json.dump(dict(fps=FPS, shots=[dict(key=k, t=list(NEW[k])) for k in K3]), open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
    if dry:
        D = os.path.join(OUT, "dry"); os.makedirs(D, exist_ok=True); NR = Nameraka(FPS); err = {}; cut = {}
        for f in todo[::dry] if not sel else todo:
            k = pose(old(f)); FIT.apply(old(f)); W_ = lambda o: tuple(o.matrix_world.translation)
            try: bodies_check(P)
            except Exception as e: err.setdefault(k, []).append((f, str(e)[:90]))
            NR.add(f, k, {**{("頭", n): W_(p["body"]["head"]) for n, p in P.items()}, **{("手", n + x): W_(p["body"][x]["hand"]) for n, p in P.items() for x in "RL"}, **{("物", n): W_(o) if not o.hide_render else (0, 0, -60) for n, o in (things or {}).items()}})
            c = FIT.cut(); [cut.setdefault((k, n), []).append(f) for n in c]; json.dump({**heads(), "_cut": c}, open(os.path.join(D, f"f{f:04d}.json"), "w")); sketch(os.path.join(D, f"f{f:04d}.png"), k, f, FIT, floor)
        NR.report(); print("体のつなぎ目:", "全部よい" if not err else err); print("端で切れる:", "・".join(f"{k}の{n} {len(v) * dry / FPS:.1f}秒" for (k, n), v in cut.items() if len(v) * dry / FPS >= .5) or "なし", flush=True); return
    import koma; koma.hon(arg, OUT, FPS, todo, lambda t: (pose(t), FIT.apply(t))[0], lambda: {**heads(), "_cut": FIT.cut()}, lambda: bodies_check(P), T=[old(f) for f in todo if f in F_])      # --onaji・--yure（描く前の確かめ）は、ここで終わる
    for f in todo:
        fp = os.path.join(OUT, f"f{f:04d}.png")
        if os.path.exists(fp) or f not in F_: continue
        t0 = time.time(); k = pose(old(f)); FIT.apply(old(f)); bodies_check(P); json.dump({**heads(), "_cut": FIT.cut()}, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, k, round(time.time() - t0), flush=True)
    print("DONE", flush=True)
def sketch(fp, k, f, FIT, floor=None, w=360, h=640):
    """線画: 人（頭の丸・体・手）と、床の物の四角だけ。残る範囲（赤）と字の範囲（青）も描く"""
    from PIL import Image as I_, ImageDraw as D_
    from safe import CROP, SAFE
    im = I_.new("RGB", (w, h), (238, 242, 240)); g = D_.Draw(im); pr = lambda v: (lambda q: (q.x * w, (1 - q.y) * h, q.z))(_wcv(sc, cam, V3(v))); s = w / 1080
    for c in (floor() if floor else ()):
        q = [pr(v) for v in c]
        if min(z for _, _, z in q) > .1: g.polygon([(x, y) for x, y, _ in q], fill=(196, 214, 204), outline=(120, 140, 130))
    B = FIT.boxes(); C = V3(cam.matrix_world.translation)
    for n in sorted([n for n in B if n[:2] != "字:"], key=lambda n: -(V3(B[n][6]) - C).length):
        x0, y0, x1, y1, b0, b1, _ = B[n]; p = FIT.P[n]; r = x1 - x0; g.rounded_rectangle((b0 * w, y1 * h - 4, b1 * w, y1 * h + r * w * .95), 8, fill=(150, 178, 196), outline=(70, 90, 100)); g.ellipse((x0 * w, y0 * h, x1 * w, y1 * h), fill=(250, 226, 204), outline=(70, 60, 50), width=2)
        hd = p["body"]["head"]; q = pr(hd.matrix_world @ V3((0, .16, -.02))); cx, cy = (x0 + x1) / 2 * w, (y0 + y1) / 2 * h
        if q[2] > .1: g.line((cx, cy, cx + (q[0] - cx) * 1.0, cy + (q[1] - cy) * 1.0), fill=(200, 80, 40), width=3)      # 顔の向き
        for x in "RL": q = pr(p["body"][x]["hand"].matrix_world.translation); q[2] > .1 and g.ellipse((q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5), fill=(231, 86, 32))
        g.text((cx - 6, cy - 6), n, fill=(30, 40, 50))
    for n in [n for n in B if n[:2] == "字:"]: x0, y0, x1, y1 = B[n][:4]; g.rectangle((x0 * w, y0 * h, x1 * w, y1 * h), outline=(20, 90, 200), width=2)
    g.rectangle([v * s for v in CROP], outline=(220, 60, 60)); g.rectangle([v * s for v in SAFE], outline=(80, 130, 220)); g.text((8, 6), f"{k}  {f / FPS:.1f}", fill=(0, 0, 0)); im.save(fp)

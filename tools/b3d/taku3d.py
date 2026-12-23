# -*- coding: utf-8 -*-
"""「全自動卓の中」（2026-12-23 ユーザーの依頼。卓の中を通る1本撮り → 最後にまじゃすこの紹介）。scene.py --scene taku。
卓・機械・牌の物理計算は jansou3d.py、白い店は jansoucut3d.py のまま。店の説明（フリー・セット）は「雀荘ってどんな所？」と重なるので入れない。
カメラは1度も切らない: 透けた卓と4人（hook）→ 卓のまわりを1周（title）→ 牌と一緒に中へ → 山が上がる → 引き。
**人を途中で切らない**（2026-12-23 ユーザーの指定）: 透けた卓に寄る絵（hook と、出てきたあと）では、手前の2人（席0・1）をいすごと後ろへ下げておく（`NEARD`）。奥の2人の顔と卓だけが入る。
カメラが引き始めたら、2人が卓へ寄ってくる。牌を集める場面は動かずに待って、中へは一気に飛びこむ。残りの細かい引きは framefit.py の track。
もとの時刻（jansou3d.py の台本の時刻）を o、この動画の時刻を t とする。hook は o=t、title の間は o を止めずに世界だけ hand の頭へつなぐ、そのあとは o = t - T_HAND + hand の頭
"""
SEATED = {0: "p36", 1: "p38", 2: "p01", 3: "p09"}      # 卓の4人（2026-12-23 ユーザーの指定: 見た目が特徴的な4人を、ユニフォームも顔もそのままで。名前や説明は、動画の中で一切出さない）
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jansoucut3d.py"), encoding="utf-8").read(); exec(compile(_s[:_s.index('if "--list" in sys.argv')], "jansoucut3d.py", "exec"))
import time; nm2i = {s_[0]: i for i, s_ in enumerate(SHOTS)}
T_TITLE = TI["title"]; BR = 3.0; T_HAND = T_TITLE + BR; O_END = TI["outro"] + 3.9; T_ALL = T_HAND + O_END - TI["hand"]; NF_ = int(T_ALL * FPS)
def old(t): return t if t < T_TITLE + 1.0 else TI["hand"] if t < T_HAND else TI["hand"] + t - T_HAND
for i_, k_ in enumerate(CAMK):      # 牌を真ん中へ集める間は、4人が入る所で待つ（前は寄っていって、手前の2人が切れた）
    if abs(k_[0] - TT_("hand", .95)) < 1e-6: CAMK[i_] = (k_[0], (.97, -1.42, 1.90), (0, 0, .77), 31)
_CT = np.array([k[0] for k in CAMK]); _CV = np.array([[*k[1], *k[2], k[3]] for k in CAMK], float); _CM = _tan()
_cam0 = cam_at; P0 = T_TITLE - .35      # 回りこみを始める時刻
def cam_hook(t): k = ease(max(0, min(1, t / P0))); return V3((.80, -.98, .74)).lerp(V3((.69, -.84, .68)), k), V3((0, 0, .640)).lerp(V3((0, 0, .625)), k), 34
T_OUTRO = T_HAND + TI["outro"] - TI["hand"]; T_DIVE = T_HAND + TT_("drop", .50) - TI["hand"]
def NEARD(t):
    """手前の2人を、いすごと後ろへ下げる量（m）"""
    if t < P0 + .75: return 1.15 * (1 - ease(sg(t, P0, P0 + .75)))
    if T_DIVE < t < T_OUTRO + .9: return 1.15 * (1 - ease(sg(t, T_OUTRO - .05, T_OUTRO + .85)))
    return 0.0
def cam_at(o):      # pose() が、もとの時刻で呼ぶ
    t = NOW[0]
    o1 = TT_("hand", .40); t1 = T_HAND + o1 - TI["hand"]
    if t <= P0: return cam_hook(t)
    if t >= t1: return _cam0(old(t))
    k = (t - P0) / (t1 - P0); k = .35 * k + .65 * k * k * (3 - 2 * k); k = k * k * (3 - 2 * k) * .4 + k * .6; a, b = cam_hook(P0), _cam0(o1); ca, cb = a[0] - a[1], b[0] - b[1]; c = V3((0, 0, .72))
    # 卓のまわりを、角度・距離・高さで回る（まっすぐつなぐと、卓や人の頭を通りぬける）
    f = lambda v: (math.atan2(v.y - c.y, v.x - c.x), math.hypot(v.x, v.y), v.z); (a1, r1, z1), (a2, r2, z2) = f(a[0]), f(b[0]); da = (a2 - a1 + math.pi) % math.tau - math.pi + math.tau; an = a1 + da * k; e_ = min(1, math.sin(math.pi * k) * 1.9); r = r1 + (r2 - r1) * k + .55 * e_; z = z1 + (z2 - z1) * min(1, k * 1.25) + .80 * e_      # 1周して、4人全員の顔を見せる（2026-12-23）
    return V3((r * math.cos(an), r * math.sin(an), z)), a[1].lerp(b[1], k), a[2] + (b[2] - a[2]) * k + 5 * math.sin(math.pi * k)
NOW = [0.0]
def pose_raw(t):
    """人・店の片づけは、白い店の動画の、4人が打っている場面（choose）から借りる"""
    NOW[0] = 0.0; pose2(TS[nm2i["choose"]] + .5); [pull_chair(f"chM{k}", (0, 0, 0), k, 0) for k in range(4)]; NOW[0] = t; LEAN = 3.0
    pose(old(t)); vis(GONE, False); vis(FRONT, t > T_TITLE and old(t) < TI["outro"]); vis(CHF3, True)
    for i in (4, 5, 17, 18): PEOPLE[f"c{i}"]["root"].location = (0, 0, -60) if i in (4, 17, 18) else PEOPLE[f"c{i}"]["root"].location
    for i in range(4):      # 足: いすにすわった短い足にする。箱が透けて見える間は、すね・くつを出さない（箱の中に足が入って見える）
        q = PEOPLE[f"c{i}"]; h_ = q["body"].get("lean_max"); legs_pose(q, 1)
        for th_, sh_, so_, sx, hp in q["legs"]: vis([sh_] + list(sh_.children_recursive) + [so_] + list(so_.children_recursive), "--ashi" in sys.argv)
    d_ = NEARD(t)
    for k_ in (0, 1): PEOPLE[f"c{k_}"]["root"].location = PEOPLE[f"c{k_}"]["root"].location + Rz(k_) @ V3((0, -d_, 0)); pull_chair(f"chM{k_}", (0, 0, 0), k_, d_)
    sc.view_settings.exposure = .10; w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    cam_data.lens *= WIDE; bpy.context.view_layer.update()
SEG = [dict(key="hook", t=[0, T_TITLE], old=0), dict(key="title", t=[T_TITLE, T_HAND], old=TI["title"])] + [dict(key=k, t=[T_HAND + TI[k] - TI["hand"], T_HAND + min(O_END, TE[k]) - TI["hand"]], old=TI[k]) for k in KEYS[KEYS.index("hand"):]]
json.dump(dict(fps=FPS, end=T_ALL, cuts=SEG, hand=T_HAND, o_hand=TI["hand"], ev=dict(b0=B0, tsb=TSB, mix0=MIX0, drop=T6, lid=RB1, btn=TBTN, up=TUP, rb=RB, reject=TI["reject"] + 1.75, picks=sorted(round(v[2], 3) for v in PICK.values()))), open(os.path.join(OUT, "timeline.json"), "w"), ensure_ascii=False, indent=1)
from framefit import Fit
FIT = Fit(sc, cam, {k_: PEOPLE[k_] for k_ in PEOPLE}); T_IN = T_HAND + TT_("drop", .10) - TI["hand"]; T_OUT = T_HAND + TT_("wait", .30) - TI["hand"]      # 4人が映る間（卓の中へ入るまでと、出てから）
FIT.track([(0.0, T_IN), (T_OUT, T_ALL - .05)], pose_raw, OUT, part=arg("--fit_only", ""), step=.25, must=lambda t: ["c2", "c3"] + (["c0", "c1"] if NEARD(t) < .02 else []), free=[k_ for k_ in PEOPLE if k_ not in ("c0", "c1", "c2", "c3")])
if arg("--fit_only", ""): sys.exit(0)
def pose_t(t): pose_raw(t); FIT.apply_track(t)
_f = arg("--frames", ""); todo = eval(_f, {"range": range, "NF": NF_, "T": lambda k, u=.5: next(int((s["t"][0] + (s["t"][1] - s["t"][0]) * u) * FPS) for s in SEG if s["key"] == k), "X": lambda t: int(t * FPS)}) if _f else range(NF_); print("NF", NF_, round(T_ALL, 2), flush=True)
for f in todo:
    fp = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(fp): continue
    t0 = time.time(); pose_t(f / FPS); json.dump({**anchors(), "_cut": FIT.cut()}, open(fp[:-4] + ".json", "w")); t1 = time.time(); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, round(t1 - t0, 1), round(time.time() - t1, 1), flush=True)

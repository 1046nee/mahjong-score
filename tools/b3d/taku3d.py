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
T_TITLE = TI["title"]; BR = 3.0; T_HAND = T_TITLE + BR; TAIL = 3.3; O_END = TI["outro"] + 3.9 + TAIL; T_ALL = T_HAND + O_END - TI["hand"]; NF_ = int(T_ALL * FPS)
def old(t): return t if t < T_TITLE + 1.0 else TI["hand"] if t < T_HAND else TI["hand"] + t - T_HAND
for i_, k_ in enumerate(CAMK):      # 牌を真ん中へ集める間は、4人が入る所で待つ（前は寄っていって、手前の2人が切れた）
    if abs(k_[0] - TT_("hand", .95)) < 1e-6: CAMK[i_] = (k_[0], (1.02, -1.24, 2.32), (0, 0, .80), 30)
    if abs(k_[0] - TT_("hand", .35)) < 1e-6: CAMK[i_] = (k_[0], (1.02, -1.22, 2.28), (0, 0, .80), 30)      # 高めから見て、手前の人の頭で奥の人の顔をかくさない
# 開いた穴を、板のふちにぶつからずに通る（前は穴の外を通って、板の中が真っ黒に写った）・出たあとは、スコア計算で困る4人の卓へゆっくり寄る（前は店全体の引きで止まって見えた）。2026-12-23 見直しで直した
CAMK = [k_ for k_ in CAMK if not (TT_("drop", .3) < k_[0] < TT_("drop", .99) or k_[0] > TI["outro"])] + [(TT_("drop", .36), (.17, -.20, .885), (0, 0, .722), 26), (TT_("drop", .50), (.075, -.098, .815), (-.01, .01, .60), 25), (TT_("drop", .64), (.066, -.088, .750), (-.01, .01, .58), 24), (TT_("drop", .86), (.070, -.094, .716), (0, .02, .570), 24)]
CAMK = sorted(CAMK + [(TI["outro"] + 1.0, (1.00, -1.18, 2.30), (0, 0, .80), 30), (TI["outro"] + 2.6, (1.14, -1.30, 2.42), (0, 0, .82), 30), (TI["outro"] + 7.3, (.90, -1.10, 2.26), (0, 0, .84), 32)], key=lambda k_: k_[0]); BTN_S = 2; MIX0 = 8.2      # 皿に牌がいちばん多い所から見せる。ボタンを押す手は出さない（腕が短くて真ん中に届かず、手が宙に浮いて見えた）。どのボタンかは、字幕の側で札と光の輪で見せる（BTN_S＝指すボタンの席）
ANCH["under"] = V3((.13, -.17, ZW + .03)); _CT = np.array([k[0] for k in CAMK]); _CV = np.array([[*k[1], *k[2], k[3]] for k in CAMK], float); _CM = _tan()
_cam0 = cam_at; P0 = T_TITLE - .35      # 回りこみを始める時刻
def cam_hook(t): k = ease(max(0, min(1, t / P0))); return V3((.84, -1.02, 1.30)).lerp(V3((.68, -.83, 1.22)), k), V3((0, 0, .70)).lerp(V3((0, 0, .69)), k), 34
T_OUT_ = T_HAND + TT_("wait", .22) - TI["hand"]; T_OUTRO = T_HAND + TI["outro"] - TI["hand"]; T_DIVE = T_HAND + TT_("drop", .50) - TI["hand"]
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
    f = lambda v: (math.atan2(v.y - c.y, v.x - c.x), math.hypot(v.x, v.y), v.z); (a1, r1, z1), (a2, r2, z2) = f(a[0]), f(b[0]); da = (a2 - a1 + math.pi) % math.tau - math.pi + math.tau; an = a1 + da * k; e_ = min(1, math.sin(math.pi * k) * 1.9); r = r1 + (r2 - r1) * k + .55 * e_; z = z1 + (z2 - z1) * min(1, k * 1.25) + .80 * e_ * (1 - k)      # 1周して、4人全員の顔を見せる（2026-12-23）
    return V3((r * math.cos(an), r * math.sin(an), z)), a[1].lerp(b[1], k), a[2] + (b[2] - a[2]) * k + 5 * math.sin(math.pi * k)
NOW = [0.0]; NEAR_O = None; NEAR_H = []; GLASS = {}; sc.cycles.transparent_max_bounces = 40      # 透けた物が何枚も重なるので（足りないと黒く写る）
def near_hide(t):
    """中から外へ出る間、カメラのすぐ前に来る機械の部品（赤く光る押し板など）を出さない"""
    global NEAR_O
    if not T_OUT_ - .6 < t < T_OUT_ + .8: return
    if NEAR_O is None:
        NEAR_O = []
        for o in sc.objects:
            if o.type != "MESH" or max(o.dimensions) > .45 or o.name.startswith(("dice", "tile")): continue
            p = o.matrix_world @ (sum((V3(c) for c in o.bound_box), V3()) / 8)
            if max(abs(p.x), abs(p.y)) < .50 and .50 < p.z < TOP - .005: NEAR_O.append((o, p))
    c = cam.location; r = max(abs(c.x), abs(c.y))
    for o, p in NEAR_O:
        if (p - c).length < .30 and not o.hide_render: o.hide_render = True; NEAR_H.append(o)
    k = ease(sg(r, .15, .33))      # わくを通る前に、箱の内がわと天板をガラスのように透かして、外の明るい店を見せる（前は、天板の裏が真っ黒に写った）
    if k > 0:
        for o in [INW] + INC:
            if o.name not in GLASS: GLASS[o.name] = (o.data.materials[0], xmat("tk_" + o.name, "#93A9B4" if o is INW else "#7F96A2", .58))
            o.data.materials[0] = GLASS[o.name][1]; set_x(GLASS[o.name][1], 1 - k); o.hide_render = k > .98
        for o in CASE: o.hide_render = False
        set_x(FELTM, 1 - .90 * k * (1 - ease(sg(r, .50, .80))))
SCAN = (.43, 1.18); SCANZ = (.80, .44); SCANW = [(.44, .425), (.56, .425), (.61, .60), (.65, .60), (.76, .475), (.80, .475)]      # 光の線の高さ（天板の上 → 箱の底）と、その高さでの卓の幅の半分（線が卓の形に沿う。真四角のまま床まで下ろすと、線だけが床に残って見えた）
SCANL = bpy.data.objects.new("scanl", None); add(SCANL)      # はじめは普通の全自動卓。この間に光の線が上から下へ通り、通った所から透ける（2026-12-24 ユーザーの指定「最初は普通の見た目で、そこからすぐに透明に変わる演出」）。「全自動卓の内部では」の「内部」で透け終わる
for k_ in range(4): bbox(f"scanl{k_}", (1.00, .010, .010), Rz(k_) @ V3((0, -.50, 0)), glow("scanl", "#BFF6FF", 9), (0, 0, k_ * math.pi / 2), parent=SCANL, r=.3)
def scan(t):
    """高さ z より上だけを透かす（材料の透け具合＝XA の Fac に、高さで切り替わる値をつなぐ）。終わったら、つなぎを外して前のとおりに戻す"""
    on = t < SCAN[1]; k = ease(sg(t, *SCAN)); z = SCANZ[0] + (SCANZ[1] - SCANZ[0]) * k; SCANL.location = (0, 0, z); vis(SCANL.children, on and t > SCAN[0]); h_ = np.interp(z, *zip(*SCANW)) / .50; SCANL.scale = (h_, h_, 1)
    for m in (BODYM, BODYK, BODYD, FELTM, DRUMM):
        nt = m.node_tree; x = nt.nodes["XA"].inputs["Fac"]; r = nt.nodes.get("WZ")
        if not on:
            for l in list(x.links): nt.links.remove(l)
            continue
        if r is None: g = nt.nodes.new("ShaderNodeNewGeometry"); s_ = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeMapRange"); r.name = "WZ"; nt.links.new(g.outputs["Position"], s_.inputs[0]); nt.links.new(s_.outputs["Z"], r.inputs["Value"])
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value, r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = z - .012, z + .012, 1.0, x.default_value
        if not x.links: nt.links.new(r.outputs["Result"], x)
    if on:
        for o in MLS: o.data.energy = o["e"] + (o.data.energy - o["e"]) * k
_people0, _drum0, TKM = people, drum_ang, [False]
def people(o):
    """題字の間に、店の時刻を「牌を集める所」へつなぐので、そのままだと、4人の手が1コマで切り替わる。前の形 → あとの形へ、手をゆっくり動かしてつなぐ"""
    if not TKM[0] or NOW[0] >= T_HAND: return _people0(o)
    L_ = [nm for nm in SEAT if nm not in ("c4", "c5")]; g = lambda nm: (lambda B: (V3(B["R"]["hand"].location), V3(B["L"]["hand"].location), B["head"].rotation_euler[2]))(PEOPLE[nm]["body"])
    _people0(min(o, T_TITLE + 1.0) if NOW[0] < T_TITLE + 1.0 else NOW[0]); A_ = {nm: g(nm) for nm in L_}; _people0(TI["hand"]); k = ease(sg(NOW[0], T_TITLE + .2, T_HAND - .2))      # 店員（c5）は、はじめから席にいる
    for nm in L_: a, b = A_[nm], g(nm); B = PEOPLE[nm]["body"]; pose_body(B, a[0].lerp(b[0], k), a[1].lerp(b[1], k)); B["head"].rotation_euler[2] = a[2] + (b[2] - a[2]) * k
def drum_ang(o):
    """1組目の計算 → 2組目の計算へ移る時、皿と羽根の向きのちがいを、牌が落ちてくるまでにゆっくり合わせる（そのままだと、1コマで向きが変わる）"""
    a = _drum0(o)
    if o <= TSB: return a
    p, q = _drum0(TSB - 1e-4), _drum0(TSB + 1e-4); k = 1 - ease(sg(o, TSB, TSB + JS.T_OPEN - .2)); return tuple(x + ((y - z + math.pi) % math.tau - math.pi) * k for x, y, z in zip(a, p, q))
def pose_raw(t):
    """人・店の片づけは、白い店の動画の、4人が打っている場面（choose）から借りる"""
    while NEAR_H: NEAR_H.pop().hide_render = False
    vis(STK, False)
    for o in [INW] + INC:
        if o.name in GLASS: o.data.materials[0] = GLASS[o.name][0]; set_x(GLASS[o.name][1], 1)
    NOW[0] = 0.0; pose2(TS[nm2i["choose"]] + .5); [pull_chair(f"chM{k}", (0, 0, 0), k, 0) for k in range(4)]; NOW[0] = t; LEAN = 3.0
    TKM[0] = True; pose(old(t)); TKM[0] = False; GEAR2.rotation_euler = (0, 0, -DRUM_E.rotation_euler.z * 7); vis([o for e in (DRUM_E, FIN_E) for o in e.children_recursive], not T_TITLE + .92 < t < T_HAND);      # 小さい歯車は、皿の7倍で回す（整数倍なら、皿が1回りしても向きが合う）・題字の途中、箱が透けていない間は、中の皿を出さない（この間に、店の時刻がつながる）
    vis(GONE, False); vis(FRONT, t > T_TITLE and old(t) < TI["outro"]); vis(CHF3, True)
    for i in (4, 5, 17, 18): PEOPLE[f"c{i}"]["root"].location = (0, 0, -60) if i in (4, 17, 18) else PEOPLE[f"c{i}"]["root"].location
    for i in range(4):      # 足: いすにすわった短い足にする。箱が透けて見える間は、すね・くつを出さない（箱の中に足が入って見える）
        q = PEOPLE[f"c{i}"]; h_ = q["body"].get("lean_max"); legs_pose(q, 1)
        for th_, sh_, so_, sx, hp in q["legs"]: vis([sh_] + list(sh_.children_recursive) + [so_] + list(so_.children_recursive), "--ashi" in sys.argv)
    d_ = NEARD(t)
    for k_ in (0, 1): PEOPLE[f"c{k_}"]["root"].location = PEOPLE[f"c{k_}"]["root"].location + Rz(k_) @ V3((0, -d_, 0)); pull_chair(f"chM{k_}", (0, 0, 0), k_, d_)
    if t < P0 + .6:      # はじめの絵: 透けた箱の中の、混ざっている牌をはっきり見せる
        k = 1 - ease(sg(t, P0, P0 + .6)); [set_x(m_, .07 - .05 * k) for m_ in (BODYM, BODYK, BODYD)]; set_x(FELTM, 1 - .93 * k)      # 天板も透かして、少し上から皿の牌を見せる（真横からだと、皿が線にしか見えない）
        for o in MLS: o.data.energy = o["e"] * (6 + 3 * k)
    if old(t) > TI["outro"]: vis(CEIL, True)
    if T_HAND <= t < T_OUT_: set_x(DRUMM, 1)      # 穴から見下ろす時は、皿を透かさない（透けると、もやのように写った）
    scan(t); near_hide(t); sc.view_settings.exposure = .10; w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    cam_data.lens *= WIDE; bpy.context.view_layer.update()
SEG = [dict(key="hook", t=[0, T_TITLE], old=0), dict(key="title", t=[T_TITLE, T_HAND], old=TI["title"])] + [dict(key=k, t=[T_HAND + TI[k] - TI["hand"], T_HAND + min(O_END, TE[k]) - TI["hand"]], old=TI[k]) for k in KEYS[KEYS.index("hand"):]]
json.dump(dict(fps=FPS, end=T_ALL - TAIL, cuts=SEG, hand=T_HAND, o_hand=TI["hand"], ev=dict(b0=B0, tsb=TSB, mix0=MIX0, drop=T6, lid=RB1, btn=TBTN, up=TUP, rb=RB, reject=TI["reject"] + 1.75, picks=sorted(round(v[2], 3) for v in PICK.values()))), open(os.path.join(OUT, "timeline.json"), "w"), ensure_ascii=False, indent=1)
X0F = 2000; XD = {}; STK = []      # 機能の説明のあとの「スコア計算は、まだ紙とペン」の場面（--voice3 がある時だけ。taku_kami.py）
if arg("--voice3", ""): exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "taku_kami.py"), encoding="utf-8").read(), "taku_kami.py", "exec"))
from onaji import Modosu; MD = Modosu(PEOPLE, (NEAR_H,), globals(), ("NEAR_O",)); pose_raw = MD.wrap(pose_raw)      # どの順に描いても、同じ秒は同じ絵にする（毎コマ、始めの形に戻してから作る。onaji.py）
pose_raw(T_OUT_); assert NEAR_O, "near_hide の相手が決まっていない"      # カメラの前で消す部品の場所は、いつも同じ時刻の形で決める（はじめに描いたコマの形で決めると、手分けした時に、消える部品が変わる）
from framefit import Fit
FIT = Fit(sc, cam, {k_: PEOPLE[k_] for k_ in PEOPLE}); T_IN = T_HAND + TT_("drop", .10) - TI["hand"]; T_OUT = T_HAND + TT_("wait", .30) - TI["hand"]      # 4人が映る間（卓の中へ入るまでと、出てから）
FIT.track([(0.0, T_IN), (T_OUT, T_ALL - .05)], pose_raw, OUT, part=arg("--fit_only", ""), step=.25, must=lambda t: ["c2", "c3"] + (["c0", "c1"] if NEARD(t) < .02 else []), free=[k_ for k_ in PEOPLE if k_ not in ("c0", "c1", "c2", "c3")])
if arg("--fit_only", ""): sys.exit(0)
X1F = 4000      # 締め（ここから先の番号）: この店で、卓に座っていた4人が立って、卓の前に並ぶ（2026-12-25 ユーザーの指定。前は雀荘の動画の締めを使い回していて、別の5人だった）
TH0, SN0 = TH_LEN, SN_LEN
OW = ((3, -1.02, -1.66), (1, -.36, -1.84), (2, .36, -1.84), (0, 1.02, -1.66))
OCH = [e for e in bpy.data.objects if e.type == "EMPTY" and e.parent is None and e.name[:2] == "ch" and e.name[:3] != "chM"]
OV = [(1.0, .25, -.74, 1.45, -4.10)]      # 足の長さの割合（1＝決まりのまま）・上げる手の場所・カメラの遠さ。10秒ごとに次の組（試し描き用）
HID = []      # 締めで隠した物と、前の状態（次のコマの始めに、必ず元に戻す）
def kakusu(L):
    for o in L: HID.append((o, o.hide_render)); o.hide_render = True
def pose_o(u):
    global TH_LEN, SN_LEN
    v_ = OV[min(len(OV) - 1, int(u // 10))]; u = u % 10; TH_LEN, SN_LEN = TH0 * v_[0], SN0 * v_[0]
    pose_raw(T_ALL - .10); clock_(7.2) if XD else None; pull_chair("chM0", (0, 0, 0), 0, -30); kakusu([o for q in range(4) for o in [bpy.data.objects[f"chM{q}"]] + list(bpy.data.objects[f"chM{q}"].children_recursive)])
    [kakusu(e.children_recursive) for e in OCH if abs(e.matrix_world.translation.x) < 2.7 and e.matrix_world.translation.y < -1.0]; [setattr(p["root"], "location", (0, 0, -60)) for n, p in PEOPLE.items() if n not in ("c0", "c1", "c2", "c3") and abs(p["root"].matrix_world.translation.x) < 2.7 and p["root"].matrix_world.translation.y < -.6]; kakusu([o for o in bpy.data.objects if o.name.startswith("sd") and o.type == "MESH" and abs(o.matrix_world.translation.x) < 2.7 and o.matrix_world.translation.y < -.6])      # 手前のいすは、人の前をふさぐ
    for n_, (i, x_, y_) in enumerate(OW):
        q_ = PEOPLE[f"c{i}"]; k4 = 1.4; r0 = q_["root"]; r0.scale = (k4,) * 3; r0.rotation_euler = (0, 0, math.pi); w_ = .035 * math.sin(u * 9 + i); c_ = .020 + .06 * abs(math.sin(u * 9 + i)); hop = max((lambda x: 4 * .10 * x * (1 - x) if 0 < x < 1 else 0)((u - .25 - .10 * n_ - q * 1.05) / .286) for q in range(3))
        r0.location = V3((x_, y_ - .8 * k4, 0)) + V3((0, 0, hop - (LEG_DROP + (TH0 + SN0) * (1 - v_[0])) * k4)); legs_pose(q_, 0)
        for l_ in q_["legs"]: vis([l_[1]] + list(l_[1].children_recursive) + [l_[2]] + list(l_[2].children_recursive), True)
        up = (V3((v_[1] + w_, v_[2], v_[3])), V3((-v_[1] - w_, v_[2], v_[3]))); clp = (V3((c_, -.545, 1.06)), V3((-c_, -.545, 1.06))); pose_body(q_["body"], *(clp if n_ in (0, 3) else (V3(STAND_[0]), up[1]) if n_ == 1 else (up[0], V3(STAND_[1])))); q_["body"]["head"].rotation_euler = (q_["body"]["head"].rotation_euler[0], 0, .05 * math.sin(u * 1.3 + i)); face_set(FACES, 200 + i, "joy" if (i + int(u * 1.2)) % 2 else "smile")
    k = ease(min(1, u / 5.7)); L = V3((-.16, v_[4], 1.60)).lerp(V3((.12, v_[4] + .14, 1.57)), k); T = V3((0, -1.7, 1.40)); cam.location = L; cam.rotation_euler = (T - L).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = (30.5 + k) * WIDE; cam_data.shift_x, cam_data.shift_y = 0, OWS; cam_data.dof.focus_distance = (T - L).length; bpy.context.view_layer.update(); TH_LEN, SN_LEN = TH0, SN0; return "ap_end"
OWS = float(arg("--ows", ".10"))
def pose_t(t):
    for o, h in reversed(HID): o.hide_render = h
    HID.clear()
    if t >= X1F / FPS - .001: return pose_o(max(0.0, t - X1F / FPS))
    if t >= X0F / FPS: pose_x(t - X0F / FPS); return "kami"
    pose_raw(t); clock_(7.2) if XD else None; FIT.apply_track(t); return next((s["key"] for s in SEG if s["t"][0] <= t < s["t"][1]), SEG[-1]["key"])
_f = arg("--frames", ""); todo = eval(_f, {"range": range, "NF": NF_, "XF": range(X0F, X0F + int(sum(XD.values()) * FPS) + 1), "XS": lambda k, u=.5: X0F + int((sum(v for q, v in list(XD.items())[:list(XD).index(k)]) + XD[k] * u) * FPS), "T": lambda k, u=.5: next(int((s["t"][0] + (s["t"][1] - s["t"][0]) * u) * FPS) for s in SEG if s["key"] == k), "X": lambda t: int(t * FPS)}) if _f else range(NF_); print("NF", NF_, round(T_ALL, 2), flush=True)
import koma; koma.hon(arg, OUT, FPS, todo, pose_t, lambda: {**anchors(), "_cut": FIT.cut()})      # --onaji・--yure（描く前の確かめ）と、--times（本番）は、ここで終わる
for f in todo:
    fp = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(fp): continue
    t0 = time.time(); pose_t(f / FPS); json.dump({**anchors(), "_cut": FIT.cut()}, open(fp[:-4] + ".json", "w")); t1 = time.time(); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, round(t1 - t0, 1), round(time.time() - t1, 1), flush=True)

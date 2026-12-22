# -*- coding: utf-8 -*-
"""「雀荘ってどんな所？」（2026-12-22 ユーザーの依頼）。scene.py --scene jansoucut。台本と芯は jansoucut_voice.py。
お手本から学んだこと（真似るのは作り方だけ）: 2〜3秒ごとに場面を変え、1回の字は5〜12字／手前のぼけた物ごし・夜の青と灯りの橙・接写・引き→寄り→真上
動きは jansou3d.py（1本撮りの版）の「時刻 t の世界」を借りる。ここで決めるのは 編集・カメラ・光と、足した小物（店員・配られた牌・スコア表・時計の針）。
"""
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jansou3d.py"), encoding="utf-8").read()
exec(compile(_src[:_src.index('if __name__ == "__main__" or True:')], "jansou3d.py", "exec"))
OT = TT_      # OT("drop", .5) ＝ 前の版の場面の時刻

# ================= 見た目 =================
def recolor(m, c, rough=None):
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED": n.inputs["Base Color"].default_value = hexc(c); n.inputs["Roughness"].default_value = n.inputs["Roughness"].default_value if rough is None else rough
recolor(FELTM, "#0B5A43"); GOLD = pmat("j2_gold", "#E2B04A", .22, .05, metal=1.0); WOODT = pmat("j2_wood", "#4A2A1A", .28, .25, 14, .2, dark="#2C170D"); recolor(BODYM, "#3A2218", .3)      # 卓: 深い緑の布・こげ茶の木・金の細い縁
def trim(tag, C):
    """卓のふちの金の線（内と外）"""
    for h_, z in ((.372, TOP + .0005), (.498, TOP - .004)):
        for s in range(4): bbox(f"j2t{tag}{h_}{s}", (2 * h_, .005, .004), V3(C) + Rz(s) @ V3((0, -h_, z)), GOLD, (0, 0, s * math.pi / 2), r=.2)
BULB = [glow("j2_b0", "#FFC46A", 14), glow("j2_b1", "#FFE2B0", 14)]
def string_lights(name, a, b, n, sag, r=.022):
    """豆電球のひも（たるむ）"""
    a, b = V3(a), V3(b); pts = [a.lerp(b, k / n) - V3((0, 0, sag * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]; curve_line(name + "w", pts, .005, M_WIRE)
    for k in range(1, n): fsphere(f"{name}b{k}", r, pts[k] - V3((0, 0, r * 1.5)), BULB[k % 2])
def lantern(name, p, s=1.0):
    """角あんどん（和紙と木の枠）"""
    p = V3(p); bbox(name + "p", (.20 * s, .20 * s, .30 * s), p + V3((0, 0, .17 * s)), glow("j2_paper", "#FFB65C", 3.2), r=.04)
    for sx in (-1, 1):
        for sy in (-1, 1): bbox(f"{name}f{sx}{sy}", (.022 * s, .022 * s, .36 * s), p + V3((sx * .105 * s, sy * .105 * s, .18 * s)), WOODT, r=.05)
    for z in (.01, .35): bbox(f"{name}t{z}", (.25 * s, .25 * s, .025 * s), p + V3((0, 0, z * s)), WOODT, r=.05)
    light(name + "l", p + V3((0, 0, .5 * s)), 5 * s, "#FFA850", .12)
if not FAST:
    for tag, C in (("M", (0, 0, 0)), ("F", FC), ("S", SC_), ("G", OTH[0]), ("H", OTH[1])): trim(tag, C)
    n0 = set(bpy.data.objects)
    string_lights("sl_a", (-4.2, RY0 - .5, 3.05), (0, RY0 - .5, 3.05), 18, .22); string_lights("sl_b", (0, RY0 - .5, 3.05), (4.2, RY0 - .5, 3.05), 18, .22)
    for k, x in enumerate((-1.15, 1.15, -3.0, 3.35)): lantern(f"ld{k}", (x, RY0 - (.95 if k < 2 else 1.25), .03), 1.15 if k < 2 else .9)
    FRONT.extend(o for o in bpy.data.objects if o not in n0)
    for k in range(4): string_lights(f"si{k}", (-RX + .1, -3.6 + k * 2.2, 2.62), (RX - .1, -3.6 + k * 2.2, 2.62), 30, .30, .017)
    w.node_tree.nodes["Background"].inputs[0].default_value = hexc("#10245A"); w.node_tree.nodes["Background"].inputs[1].default_value = .8      # 夜は青く
    moon = bpy.data.lights.new("moon", "SUN"); moon.energy = .9; moon.color = hexc("#7FA8FF")[:3]; moon.angle = .05; mo = bpy.data.objects.new("moon", moon); add(mo); mo.rotation_euler = (math.radians(48), 0, math.radians(-28))
# きらっと光る粒（磁石・山がそろう・ボタン）。大きさは rad（飛ぶ広さ）の 1/60
SPKM = glow("j2_spk", "#FFE08A", 12); SPK = [fsphere(f"spk{k}", .5, V3((0, 0, -50)), SPKM) for k in range(26)]
for o in SPK: o["s0"] = list(o.scale)
def sparkle(t, t0, c, rad, dur=.7, seed=1):
    r = random.Random(seed); u = (t - t0) / dur
    for o in SPK:
        d = V3((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.4, 1))).normalized(); k = r.uniform(.5, 1); q = r.uniform(.6, 1.6); on = 0 < u < k; o.hide_render = not on
        if on: o.location = V3(c) + d * rad * (1 - (1 - u) ** 2) * k; z = 2 * (1 - u / k) * q * rad / 60; o.scale = [v * z for v in o["s0"]]
post(bloom=.55, threshold=1.1, disp=.004); sc.view_settings.look = "AgX - High Contrast"; sc.view_settings.exposure = .15

# ================= 足した小物 =================
HANDS = None
if not FAST:
    for o in [o for o in bpy.data.objects if o.name in ("ch", "cm", "sdS0g", "sdS0g2", "sdS0t", "sdS0l")]: o.hide_render = True
    HANDS = []      # 時計の針（進むところを見せる）
    for nm, L_, wd_ in (("hh", .12, .020), ("hm", .175, .013)): e = bpy.data.objects.new("j2" + nm, None); add(e); e.location = (0, RY1 - .148, 2.15); bbox("j2b" + nm, (wd_, .010, L_), V3((0, 0, L_ / 2 - .01)), M_WIRE, parent=e, r=.1); HANDS.append(e)
    # スコア表: セットの卓のわきの机に、紙と鉛筆
    SP_ = SC_ + V3((-.70, -.70, 0)); bbox("j2desk", (.52, .46, .03), SP_ + V3((0, 0, .60)), WOODT, r=.05); cyl_p("j2deskl", .022, .58, SP_ + V3((0, 0, .30)), STEEL)
    im_ = bpy.data.images.load(arg("--sheet_png", "")); pm = bpy.data.materials.new("j2_sheet"); pm.use_nodes = True; nt, bs = _nodes(pm); tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im_; nt.links.new(tx.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .85
    me = bpy.data.meshes.new("j2paper"); w2, h2 = .15, .15 * im_.size[1] / im_.size[0]; me.from_pydata([(-w2, -h2, 0), (w2, -h2, 0), (w2, h2, 0), (-w2, h2, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[k].uv = c
    me.materials.append(pm); PAPER_ = bpy.data.objects.new("j2paper", me); add(PAPER_); PAPER_.location = SP_ + V3((-.02, 0, .6175)); PAPER_.rotation_euler = (0, 0, math.radians(-7))
    PEN = bpy.data.objects.new("j2pen", None); add(PEN); PEN.rotation_mode = "XYZ"; cyl_p("j2pen1", .0045, .15, V3((0, 0, .085)), pmat("j2pg", "#1F7A4D", .35, .05), PEN); cyl_p("j2pen2", .0032, .014, V3((0, 0, .006)), M_WIRE, PEN); cyl_p("j2pen3", .0046, .012, V3((0, 0, .166)), pmat("j2pe", "#E8907A", .8), PEN)
    apr = bpy.data.objects["apron"]; apr.parent = PEOPLE["c17"]["root"]      # 前かけは、立っている店員（c17）へ。c5 は4人目のお客さんにする
def borrow(fn, names):
    """ほかのファイルから、名前を挙げた関数だけを読む"""
    import ast
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn), encoding="utf-8").read(); tr = ast.parse(src); tr.body = [n for n in tr.body if isinstance(n, ast.FunctionDef) and n.name in names]; exec(compile(tr, fn, "exec"), globals())
if not FAST: borrow("hachinin3d.py", ["vis"]); borrow("smile3d.py", ["_line", "smile_kit", "face_set"]); FACES = smile_kit([200 + k for k in (8, 9, 10, 11, 17)])
def clerk(on):
    """フリーの卓のわきに立つ店員"""
    if FAST: return
    p = PEOPLE["c17"]
    if on:      # 立つ人は1.4倍（座っている人と背をそろえる）
        k, th, b = 1.4, math.radians(160), FC + V3((1.02, .72, 0)); r0 = p["root"]; r0.scale = (k, k, k); r0.rotation_euler = (0, 0, th); r0.location = b - V3((.8 * k * math.sin(th), -.8 * k * math.cos(th), 0)) + V3((0, 0, -LEG_DROP * k)); legs_pose(p, 0); pose_body(p["body"], V3((.178, -.775, .91)), V3((-.178, -.775, .91)))
def raise_hand(nm, t, u0=.15):
    k = ease(sg(t, u0, u0 + .3)); B = PEOPLE[nm]["body"]; pose_body(B, V3(B["R"]["rest"]).lerp(V3((.25 + .03 * math.sin(t * 8), -.74, 1.45)), k))
def deal(u):
    """自動配牌: 手牌13枚（2段6つ＋1枚）が4人の前に、残りの山とドラ（めくれた1枚）がせり上がる"""
    P = np.zeros((136, 3)); Q = np.zeros((136, 4)); n = 0; z = TOP - .055 * (1 - ease(sg(u, .1, .8)))
    for s in range(4):
        q = Rz(s)
        for j in range(13): c = j // 2 if j < 12 else 6; l = j % 2 if j < 12 else 0; P[n] = q @ V3((-.080 + TW * c, -.335, z + TT * (l + .5))); Q[n] = q @ Q180; n += 1
    SL = [(s, k) for s, c in enumerate((22, 20, 22, 20)) for k in range(c)]; m = 0      # 残り84枚＝上下2枚ずつ42列。席ごとに必ず偶数にする（21枚ずつにすると、端に上の段だけの牌ができて宙に浮く）
    while n < 136: s, k = SL[m]; q = Rz(s); P[n] = q @ V3((-HALF + TW * (3 + k // 2), -WY, z + TT * (1 - k % 2 + .5))); Q[n] = q @ Q180; n += 1; m += 1
    i = 52 + 6; k = ease(sg(u, .85, 1.25)); P[i][2] += .030 * math.sin(math.pi * k); Q[i] = Rz(0) @ (Quaternion((1, 0, 0), math.pi * (1 - k))); return P, Q, i      # 席0の山の上段をめくる
stack_check("自動配牌", deal(.8)[0])
# ================= 編集 =================
# (名前, 秒, 借りる時刻の始め, 速さ, カメラの始め, 終わり, しぼり, 光る粒)  カメラ＝(場所, 見る所, レンズ)。始めから終わりへ、最後がゆっくり止まる動き
ST = V3((1.9, RY0 - .45, 2.05))      # 手前のちょうちん
PT = tuple(SP_ + V3((-.02, 0, .62))) if not FAST else (0, 0, 0); G1 = OT("set", .02)      # G1＝フリーの4人がそろっている時刻
SHOTS = [
    ("night",   0, OT("title", .52), 1.0, ((2.42, -9.4, 1.78), (-.2, -6.0, 2.35), 40), ((2.15, -9.0, 1.72), (-.2, -6.0, 2.35), 42), 1.4, None),
    ("choose",  0, G1, .5, ((.0, -5.84, 2.42), (0, -2.3, 1.10), 23), ((.0, -5.62, 2.38), (0, -2.3, 1.10), 24), 5.6, None),
    ("free",    0, OT("free", .04), .7, ((.95, -9.55, .95), "guest", 50), ((.75, -9.25, .95), "guest", 54), 2.4, None),
    ("free2",   0, OT("free", .62), 1.0, ((.10, -5.0, 1.45), (-1.5, -3.2, .92), 32), ((-.35, -4.7, 1.38), (-1.9, -2.9, .90), 35), 2.8, None),
    ("fill",    0, G1, .8, ((-.75, -5.05, 2.55), (-2.35, -2.35, .95), 46), ((-.90, -4.95, 2.48), (-2.35, -2.35, .95), 47), 4.0, None),      # 人が足りない卓に、店員が入る
    ("pay",     0, G1, .8, ((-.80, -4.05, 1.95), (-2.35, -2.70, .72), 36), ((-.90, -3.92, 1.88), (-2.35, -2.70, .72), 38), 3.4, None),
    ("lasthan", 0, G1, .8, ((-3.65, -4.35, 2.35), (-1.95, -2.45, .98), 42), ((-3.55, -4.25, 2.28), (-1.95, -2.45, 1.00), 43), 3.4, None),
    ("moshi",   0, G1 + .6, .8, ((-3.35, -4.50, 1.95), (-1.85, -2.45, 1.02), 46), ((-3.25, -4.40, 1.90), (-1.85, -2.45, 1.04), 47), 2.2, None),
    ("record",  0, G1, .6, ((.45, -4.9, 1.5), (-2.2, -2.7, .95), 34), ((.35, -4.8, 1.5), (-2.2, -2.7, .95), 35), 2.8, None),
    ("set",     0, OT("set", .02), .8, ((.70, -4.15, 1.42), (2.35, -2.15, .90), 32), ((.88, -3.95, 1.34), (2.35, -2.15, .90), 35), 2.8, None),
    ("time",    0, OT("set", .55), .5, ((1.15, -4.30, 2.40), (2.30, -2.25, .86), 42), ((1.25, -4.20, 2.32), (2.30, -2.25, .86), 43), 4.5, None),
    ("talk",    0, OT("set", .30), .6, ((.62, -4.05, 1.55), (2.42, -2.08, .98), 38), ((.72, -3.95, 1.50), (2.42, -2.08, .98), 39), 2.8, None),
    ("home",    0, OT("hand", .30), 1.0, ((.02, -.12, 2.12), (0, 0, .76), 38), ((.02, -.12, 2.05), (0, 0, .76), 39), 6.0, None),
    ("auto",    0, TUP - .15, 1.0, ((.02, -.12, 2.05), (0, 0, .76), 39), ((.02, -.12, 2.00), (0, 0, .76), 39), 6.0, (.9, (0, 0, TOP + .05), .25)),
    ("dora",    0, TUP + 1.0, .3, ((.02, -.12, 2.00), (0, 0, .76), 39), ((.01, -.14, 1.92), (0, -.02, .76), 41), 4.5, (1.1, (-.09, -WY, TOP + .05), .06)),
    ("sheet",   0, OT("set", .40), .5, ((1.30, -3.72, 1.22), PT, 38), ((1.38, -3.60, 1.16), PT, 41), 2.8, None),
    ("messy",   0, OT("set", .40), .5, ((1.60, -3.05, 1.16), PT, 46), ((1.61, -3.02, 1.06), PT, 50), 4.5, None),
    ("clock",   0, G1, .5, ((.10, 2.35, 1.95), (0, RY1 - .1, 2.02), 66), ((.06, 2.60, 1.98), (0, RY1 - .1, 2.04), 72), 3.0, None),
    ("ap_end",  0, G1, .6, ((-.18, -6.05, 1.55), (0, -3.2, 1.38), 31), ((.12, -5.90, 1.52), (0, -3.2, 1.38), 32), 5.6, None),      # 締め: 4人と店員が通路に並んで、1位の人を囲んで喜ぶ
]
VO2 = {k: sum(d for _, d in L) + .06 * (len(L) - 1) for k, L in json.load(open(arg("--voice2", ""), encoding="utf-8"))}      # 長さは声に合わせる（声＋間）
from safe import WIDE      # 端が切れてもよいように、少し広めに撮る
PAUSE = {"night": .5, "choose": .4, "free": .15, "free2": .3, "fill": .6, "pay": .8, "lasthan": .5, "moshi": .4, "record": .4, "time": .8, "talk": .4, "home": .1, "auto": .6, "dora": .7, "sheet": .3, "messy": .4, "clock": .4, "ap_end": 1.5}
SHOTS = [(s_[0], round(VO2.get(s_[0], 0) + PAUSE.get(s_[0], .42), 3)) + s_[2:] for s_ in SHOTS]; TS = [0.0]
for s_ in SHOTS: TS.append(TS[-1] + s_[1])
DORA = {}
def pose2(t):
    DORA.clear()
    i = max(0, min(len(SHOTS) - 1, next((k for k in range(len(SHOTS)) if t < TS[k + 1]), len(SHOTS) - 1))); nm, d, o0, sp, A, B_, fs, spk = SHOTS[i]; u = t - TS[i]; k = u / d; k = 1 - (1 - k) ** 2.2
    pose(o0 + u * sp); gp = (PEOPLE['c4']['body']['head'].matrix_world.translation + V3((0, 0, -.10))) if not FAST else V3(); a, b = [[gp if x == 'guest' else V3(x) for x in q[:2]] for q in (A, B_)]; loc = a[0].lerp(b[0], k); tgt = a[1].lerp(b[1], k)
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = (A[2] + (B_[2] - A[2]) * k) * WIDE; cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = fs
    inside = max(abs(loc.x), abs(loc.y)) < .52 and loc.z < .78
    for o in CASE: o.hide_render = inside
    for o in CEIL: o.hide_render = loc.z > 2.8
    if not FAST:
        clerk(True)
        for k_ in (8, 9, 10, 11): face_set(FACES, 200 + k_, ("joy" if (k_ + int(u * 1.2)) % 2 else "smile") if nm in ("talk", "ap_end") else "smile" if nm in ("set", "time") else "worry" if nm in ("sheet", "messy") else "n")
        for k_ in (8, 9, 10, 11): PEOPLE[f"c{k_}"]["root"].scale = (SC1,) * 3
        if nm == "ap_end":      # 卓から立って、通路でカメラの正面に並ぶ。1位の人（c9）が前で両手を上げ、ほかの3人と店員が拍手・手をふる
            for k_, x_, y_ in ((8, -.98, -3.15), (9, 0, -3.62), (10, -.50, -3.05), (11, .50, -3.05), (17, .98, -3.15)):
                q_ = PEOPLE[f"c{k_}"]; k4 = 1.4; th = math.pi; r0 = q_["root"]; r0.scale = (k4,) * 3; r0.rotation_euler = (0, 0, th); w_ = .04 * math.sin(t * 9 + k_); c_ = .020 + .06 * abs(math.sin(t * 9 + k_)); hop = .07 * abs(math.sin(u * 5 + k_)) * (k_ != 17)
                r0.location = V3((x_, y_, 0)) - V3((.8 * k4 * math.sin(th), -.8 * k4 * math.cos(th), 0)) + V3((0, 0, hop - LEG_DROP * k4)); legs_pose(q_, 0); up = (V3((.25 + w_, -.74, 1.45)), V3((-.25 - w_, -.74, 1.45)))
                pose_body(q_["body"], *(up if k_ in (9, 10) else (V3((c_, -.545, 1.06)), V3((-c_, -.545, 1.06)))))
            face_set(FACES, 217, "smile")
        else:
            face_set(FACES, 217, "n")
            for k_ in (8, 9, 10, 11):      # 締めで立たせた人を、席へ戻す（コマをどの順で描いても同じ絵になるように）
                q_ = PEOPLE[f"c{k_}"]
                if (q_["root"].location - q_["base"]).length > 1e-4: q_["root"].location = q_["base"]; q_["root"].rotation_euler = (0, 0, q_["th"]); legs_pose(q_, 1); pose_body(q_["body"], V3(q_["body"]["R"]["rest"]))
        global LEAN
        top_ = nm in ("home", "auto", "dora"); LEAN = 0.0 if top_ else 8.5
        for k_ in range(4):      # 真上の絵では、4人を卓から少し離して背すじを伸ばす（頭が卓にかぶさって、牌が見えなくなるため）
            q_ = PEOPLE[f"c{k_}"]; q_["root"].location = q_["base"] + (Rz(k_) @ V3((0, -.20, 0)) if top_ else V3((0, 0, 0)))
            if top_: legs_pose(q_, 1); pose_body(q_["body"], V3(q_["body"]["R"]["rest"]))
        LEAN = 8.5; q5 = PEOPLE["c5"]; r5 = q5["root"]; r5.location = q5["base"]
        if nm == "fill":      # 1席空いた卓へ、店員が歩いてきて座る
            r5.location = q5["base"] + V3((0, 0, -60)); p_ = PEOPLE["c17"]; r0 = p_["root"]; c_ = u / d
            if c_ < .50:
                a_ = ease(c_ / .46); s_ = FC + V3((.95, 1.05, 0)); e_ = FC + V3((-1.02, .62, 0)); b_ = s_.lerp(e_, a_) + V3((0, .25 * math.sin(math.pi * a_), 0)); th = math.pi / 2 if c_ < .42 else math.pi * .8; k4 = 1.4; r0.scale = (k4,) * 3; r0.rotation_euler = (0, 0, th); r0.location = b_ - V3((.8 * k4 * math.sin(th), -.8 * k4 * math.cos(th), 0)) + V3((0, 0, .02 * abs(math.sin(t * 9)) - LEG_DROP * k4)); legs_pose(p_, 0, t * 9 if c_ < .46 else None); pose_body(p_["body"], *(V3((.178, -.775, .91)), V3((-.178, -.775, .91))))
            else: v_ = (c_ - .50) * d; r0.scale = q5["root"].scale; r0.rotation_euler = (0, 0, q5["th"]); r0.location = q5["base"] + V3((0, 0, .14 * math.sin(math.pi * sg(v_, 0, .28)))); legs_pose(p_, 1); pose_body(p_["body"], V3(p_["body"]["R"]["rest"])); face_set(FACES, 217, "smile")
        if nm in ("lasthan", "moshi"): raise_hand("c4", u if nm == "lasthan" else u + 1)
        h = 7.2 + (u * 1.1 if nm == "clock" else 0); HANDS[0].rotation_euler = (0, math.tau * h / 12, 0); HANDS[1].rotation_euler = (0, math.tau * h, 0)
        wr = V3((.05 + .035 * math.sin(t * 9), .02 + .012 * math.sin(t * 23), 0)) if nm == "sheet" else V3((.19, .05, 0)); PEN.location = PAPER_.location + wr + V3((0, 0, .001 if nm == "sheet" else .005)); PEN.rotation_euler = (math.radians(-28), math.radians(30), 0) if nm == "sheet" else (math.radians(90), 0, math.radians(-20))
    if nm == "dora": P, Q, di = deal(u); put(SETA, (P, Q)); DORA["p"] = V3(P[di])
    if spk: sparkle(u, *spk)
    else: sparkle(-1, 0, (0, 0, 0), 1)
    bpy.context.view_layer.update(); return nm
def heads():
    """人の頭の場所（画面の座標）。ふきだし用"""
    from bpy_extras.object_utils import world_to_camera_view as wc; o = {}
    for k in ("c4", "c17", "c8", "c9", "c10", "c11"):
        v = wc(sc, cam, PEOPLE[k]["body"]["head"].matrix_world.translation + V3((0, 0, .30)))
        if v.z > 0: o[k] = [round(v.x, 3), round(1 - v.y, 3)]
    if DORA: v = wc(sc, cam, DORA["p"]); o["dora"] = [round(v.x, 3), round(1 - v.y, 3)]
    return o
if "--list" in sys.argv: print([(s_[0], round(TS[i], 2)) for i, s_ in enumerate(SHOTS)], TS[-1])
only = arg("--frames", ""); NF2 = int(TS[-1] * FPS); nm2i = {s_[0]: i for i, s_ in enumerate(SHOTS)}
todo = eval(only, {"range": range, "NF": NF2, "S": lambda k, u=.6: int((TS[nm2i[k]] + SHOTS[nm2i[k]][1] * u) * FPS)}) if only else range(NF2)
json.dump(dict(fps=FPS, shots=[dict(key=s_[0], t=[TS[i], TS[i + 1]], old=s_[2], speed=s_[3]) for i, s_ in enumerate(SHOTS)], drop=T6, rb=RB, up=TUP, btn=TBTN), open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
import time
for f in ([todo] if isinstance(todo, int) else todo):
    fp = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(fp): continue
    t0 = time.time(); nm = pose2(f / FPS); json.dump(heads() if not FAST else {}, open(fp[:-4] + ".json", "w")); (None if FAST else bodies_check(PEOPLE)); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, nm, round(time.time() - t0, 1), flush=True)
print("DONE", flush=True)

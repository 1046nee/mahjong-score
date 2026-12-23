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

# ================= 清潔な白い店（2026-12-23 ユーザーの指定） =================
def repaint(name, c, rough=.7, metal=0.0, emit=None):
    """材質 name の色を、むらや写真の質感ごと外して塗りかえる"""
    m = bpy.data.materials.get(name)
    if m is None: print("材質なし", name); return
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == "BSDF_PRINCIPLED":
            for k in ("Base Color", "Roughness", "Normal", "Metallic"):
                for l in list(n.inputs[k].links): nt.links.remove(l)
            n.inputs["Base Color"].default_value = hexc(c); n.inputs["Roughness"].default_value = rough; n.inputs["Metallic"].default_value = metal
            if emit is not None: n.inputs["Emission Color"].default_value = hexc(c); n.inputs["Emission Strength"].default_value = emit
        elif n.type == "EMISSION": n.inputs["Color"].default_value = hexc(c); n.inputs["Strength"].default_value = emit if emit is not None else n.inputs["Strength"].default_value
def clean():
    """白い壁・明るい木・昼の光。れんが・ネオン・ちょうちん・豆電球・のれんは使わない（怖そうな店に見せない）"""
    OAK, WHT2 = "#DCC199", "#F8F8F5"; wm = pmat("cl_white", WHT2, .75, .02); ln = pmat("cl_line", "#D5DADB", .8, .02)
    for n, c, ro in (("rm_wall", "#FBFBF8", .85), ("rm_wd", OAK, .5), ("rm_ceil", "#FFFFFF", .9), ("fr_brick", "#F7F8F6", .7), ("ctop", "#FFFFFF", .3), ("ctrp", "#EADCC2", .5), ("j2_wood", OAK, .4), ("j2_gold", "#C7CDD0", .3), ("chair_m", "#6FB0B5", .65), ("lampsh", "#FFFFFF", .4), ("sofa", "#8CC5C9", .75), ("st_road", "#C6CACC", .9), ("st_walk", "#E3E5E4", .85), ("sgb", "#177083", .5), ("mbd", "#FFFFFF", .6), ("mbt", "#18343B", .7), ("uket", "#18343B", .6)): repaint(n, c, ro)
    recolor(BODYM, "#E2C79E", .4); recolor(M_WOODK, "#DCC199", .5) if M_WOODK else None
    repaint("neon1", "#FFFFFF", emit=2.2); repaint("uwg", "#CFE8F2", emit=.55); repaint("stf", "#FFFFFF", emit=.9)
    for o in bpy.data.objects:
        if o.name.startswith(("wain", "rail", "beam")): o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(wm if not o.name.startswith("rail") else ln)
        if o.name.startswith(("si0", "si1", "si2", "si3", "sl_a", "sl_b", "ld", "cho", "noren", "nt", "sgl", "sgv", "aisle")) and not o.name.startswith("side"): bpy.data.objects.remove(o, do_unlink=True) if False else GONE.append(o)
    for n, c1, c2 in (("rm_floor", "#B4BBC0", "#A6AEB4"), ("emat", "#2B8593", "#2B8593")):
        for nd in bpy.data.materials[n].node_tree.nodes:
            if nd.type == "TEX_BRICK": nd.inputs["Color1"].default_value = hexc(c1); nd.inputs["Color2"].default_value = hexc(c2); nd.inputs["Mortar"].default_value = hexc(c2)
    for L, _ in LAMPS: L.color = hexc("#FFFAF2")[:3]
    # 入口の上: 白いひさしと「はじめての方も どうぞ」の札。わきに木の鉢植え
    a0 = set(bpy.data.objects); bbox("hisashi", (3.2, 1.0, .10), V3((0, RY0 - .55, 2.92)), wm, r=.05); bbox("hfuda", (2.1, .04, .36), V3((0, RY0 - 1.03, 2.70)), pmat("cl_teal", "#177083", .5, .03), r=.06); text3d("hfudat", "はじめての方も、どうぞ", V3((0, RY0 - 1.056, 2.70)), .30, pmat("cl_w", "#FFFFFF", .5, .02), ext=.002)
    for sx in (-1, 1): bbox(f"hachi{sx}", (.42, .42, .40), V3((sx * 1.95, RY0 - .55, .22)), wm, r=.05); [fsphere(f"ha{sx}{j}", .20 - .02 * (j % 3), V3((sx * 1.95 + .12 * math.cos(j * 2.4), RY0 - .55 + .12 * math.sin(j * 2.4), .52 + .10 * j)), pmat("cl_leaf", "#6DA45C", .8, .2, 12, .2), (1, 1, .95)) for j in range(6)]
    FRONT.extend(o for o in bpy.data.objects if o not in a0)
    w.node_tree.nodes["Background"].inputs[0].default_value = hexc("#A9D8F2"); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0; moon.energy = 2.6; moon.color = hexc("#FFF4E2")[:3]
GONE = []
if not FAST: clean()
sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -.15
# ================= 足した小物 =================
HANDS = None
if not FAST:
    for o in [o for o in bpy.data.objects if o.name in ("ch", "cm", "sdS0g", "sdS0g2", "sdS0t", "sdS0l")]: o.hide_render = True
    HANDS = []      # 時計の針（進むところを見せる）
    for nm, L_, wd_ in (("hh", .12, .020), ("hm", .175, .013)): e = bpy.data.objects.new("j2" + nm, None); add(e); e.location = (0, RY1 - .148, 2.15); bbox("j2b" + nm, (wd_, .010, L_), V3((0, 0, L_ / 2 - .01)), M_WIRE, parent=e, r=.1); HANDS.append(e)
    # スコア表: セットの卓のわきの机に、紙と鉛筆
    SP_ = SC_ + V3((-.70, -.70, 0)); bbox("j2desk", (.52, .46, .03), SP_ + V3((0, 0, .50)), WOODT, r=.05); cyl_p("j2deskl", .022, .48, SP_ + V3((0, 0, .25)), STEEL)
    im_ = bpy.data.images.load(arg("--sheet_png", "")); pm = bpy.data.materials.new("j2_sheet"); pm.use_nodes = True; nt, bs = _nodes(pm); tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im_; nt.links.new(tx.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .85
    me = bpy.data.meshes.new("j2paper"); w2, h2 = .15, .15 * im_.size[1] / im_.size[0]; me.from_pydata([(-w2, -h2, 0), (w2, -h2, 0), (w2, h2, 0), (-w2, h2, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[k].uv = c
    me.materials.append(pm); PAPER_ = bpy.data.objects.new("j2paper", me); add(PAPER_); PAPER_.location = SP_ + V3((-.02, 0, .5175)); PAPER_.rotation_euler = (0, 0, math.radians(-7))
    PEN = bpy.data.objects.new("j2pen", None); add(PEN); PEN.rotation_mode = "XYZ"; cyl_p("j2pen1", .0045, .15, V3((0, 0, .085)), pmat("j2pg", "#1F7A4D", .35, .05), PEN); cyl_p("j2pen2", .0032, .014, V3((0, 0, .006)), M_WIRE, PEN); cyl_p("j2pen3", .0046, .012, V3((0, 0, .166)), pmat("j2pe", "#E8907A", .8), PEN)
def borrow(fn, names):
    """ほかのファイルから、名前を挙げた関数だけを読む"""
    import ast
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn), encoding="utf-8").read(); tr = ast.parse(src); tr.body = [n for n in tr.body if isinstance(n, ast.FunctionDef) and n.name in names]; exec(compile(tr, fn, "exec"), globals())
if not FAST: borrow("hachinin3d.py", ["vis"]); borrow("smile3d.py", ["_line", "smile_kit", "face_set"]); FACES = smile_kit([200 + k for k in ((4, 8, 9, 10, 11, 17, 18) if SCENE == "jansoucut" else range(19))])
def clerk(on):
    """フリーの卓のわきに立つ店員"""
    if FAST: return
    p = PEOPLE["c17"]
    if on:      # 立つ人は1.4倍（座っている人と背をそろえる）
        k, th, b = 1.4, math.radians(160), FC + V3((1.02, .72, 0)); r0 = p["root"]; r0.scale = (k, k, k); r0.rotation_euler = (0, 0, th); r0.location = b - V3((.8 * k * math.sin(th), -.8 * k * math.cos(th), 0)) + V3((0, 0, -LEG_DROP * k)); legs_pose(p, 0); pose_body(p["body"], V3((.178, -.775, .91)), V3((-.178, -.775, .91)))
def greet(u):
    """受付の店員2人が、体を前へ倒しておじぎする（頭・胴・腕は1つの固まりのまま、脚の付け根を軸に回す）。カウンターは人の背より高いので、その前に並んで立つ。カメラ＝入ってきたお客さんの目"""
    def bow(nm, b, th, k, deg, hand):
        p = PEOPLE[nm]; B = p["body"]; k4 = 1.4; r0 = p["root"]; r0.scale = (k4,) * 3; r0.rotation_euler = (0, 0, th); r0.location = V3(b) - V3((.8 * k4 * math.sin(th), -.8 * k4 * math.cos(th), 0)) + V3((0, 0, -LEG_DROP * k4)); legs_pose(p, 0)
        a = math.radians(deg) * k; B["bow"] = a; B["torso_rx"] -= a; C_ = V3((0, -.80, HIP_Z)); R_ = Quaternion((1, 0, 0), -a); h = [C_ + R_ @ (V3((s_ * hand[0], hand[1], hand[2])) - C_) for s_ in (1, -1)]; pose_body(B, *h); B["head"].rotation_euler[0] -= a * .8
    e = lambda x: x * x * x * (x * (6 * x - 15) + 10); q = lambda t0: e(sg(u, t0, t0 + .55)) * (1 - e(sg(u, t0 + .95, t0 + 1.55)))
    bow("c17", (-1.80, -5.33, 0), -math.pi / 2, q(.45), 34, (.030, -.640, .885)); bow("c18", (-1.80, -4.63, 0), -math.pi / 2, q(.53), 34, (.030, -.640, .885))
def raise_hand(nm, t, u0=.15):
    k = ease(sg(t, u0, u0 + .3)); B = PEOPLE[nm]["body"]; pose_body(B, V3(B["R"]["rest"]).lerp(V3((.25 + .03 * math.sin(t * 8), -.74, 1.45)), k))
def deal(u):
    """自動配牌: 手牌13枚（2段6つ＋1枚）が4人の前に、残りの山とドラ（めくれた1枚）が、何も無い卓からせり上がる"""
    P = np.zeros((136, 3)); Q = np.zeros((136, 4)); n = 0; z = TOP - .055 * (1 - ease(sg(u, .25, .95)))
    for s in range(4):
        q = Rz(s)
        for j in range(13): c = j // 2 if j < 12 else 6; l = j % 2 if j < 12 else 0; P[n] = q @ V3((-.080 + TW * c, -.335, z + TT * (l + .5))); Q[n] = q @ Q180; n += 1
    # 残り84枚の並べ方は、本当のやり方どおり（2026-12-23 ユーザーの指摘）: 席0の山を右から9列で切り、その左（7列目→）から時計回りに52枚（26列）を配った形。
    #   席0に残る9列＝切れ目の側から 王牌7列（8〜14列目）＋海底の側の2列（15・16列目。少し離す）。ドラ表示牌＝切れ目から3列目の上。嶺上牌＝切れ目の1・2列目で、いちばん端の上の1枚は、切れ目の側へ下ろす
    ST_ = [(0, k) for k in range(8, 17)] + [(1, k) for k in range(17)] + [(2, k) for k in range(16)]; di = 0; dn = ease(sg(u, 1.00, 1.30))
    for s, k in ST_:
        q = Rz(s); gx = .012 if s == 0 and k > 14 else 0
        for l in (0, 1):
            x_, z_ = -HALF + TW * (k + .5) + gx, z + TT * (l + .5)
            if s == 0 and k == 8 and l == 1: x_ -= (TW + .004) * ease(min(1, dn * 1.6)); z_ = z_ - TT * ease(max(0, dn * 2.2 - 1.2)) + .012 * math.sin(math.pi * dn)
            if s == 0 and k == 10 and l == 1: di = n
            P[n] = q @ V3((x_, -WY, z_)); Q[n] = q @ Q180; n += 1
    assert n == 136, n; i = di; k = ease(sg(u, 1.35, 1.75)); P[i][2] += .030 * math.sin(math.pi * k); Q[i] = Quaternion((1, 0, 0), math.pi * (1 - k)); return P, Q, i      # 表示牌をめくる
stack_check("自動配牌", deal(.8)[0]); stack_check("自動配牌の終わり", deal(3)[0])
def upright(nm, p, th, hands, deg=0.0, face="smile"):
    """立たせる（1.4倍）。deg＝前へ倒す角度。手の場所は体の中の座標で、倒した分も一緒に回る"""
    q = PEOPLE[nm]; B = q["body"]; k4 = 1.4; r0 = q["root"]; r0.scale = (k4,) * 3; r0.rotation_euler = (0, 0, th); r0.location = V3((p[0], p[1], 0)) - V3((.8 * k4 * math.sin(th), -.8 * k4 * math.cos(th), 0)) + V3((0, 0, -LEG_DROP * k4)); legs_pose(q, 0)
    a = math.radians(deg); B["bow"] = a; B["torso_rx"] -= a; C_ = V3((0, -.80, HIP_Z)); R_ = Quaternion((1, 0, 0), -a); pose_body(B, *[C_ + R_ @ (V3(h) - C_) for h in hands]); B["head"].rotation_euler[0] -= a * .6; face_set(FACES, 200 + int(nm[1:]), face); return q
def to_dir(p, q): return math.atan2(-(q[0] - p[0]), q[1] - p[1])
DIGITS = ("40200", "17500", "25100", "17200")      # 卓に出る点数（アプリの画面 in0〜in4 と同じ数字）
if not FAST:
    n2 = set(bpy.data.objects); ND = V3((0, -4.02, 0)); bbox("nd1", (1.02, .50, .03), ND + V3((0, 0, .50)), WOODT, r=.05); [cyl_p(f"nd2{sx}", .020, .48, ND + V3((sx * .42, 0, .25)), STEEL) for sx in (-1, 1)]
    for k, (x, y, a) in enumerate(((-.22, .02, 6), (.20, .05, -9))): o = PAPER_.copy(); add(o); o.location = ND + V3((x, y, .5175 + k * .001)); o.rotation_euler = (0, 0, math.radians(a + 180)); o.scale = (.8,) * 3
    for x, y in ((.43, -.12), (-.02, -.14)): bbox(f"cal{x}", (.075, .115, .014), ND + V3((x, y, .524)), DARKS, (0, 0, .2), r=.1); bbox(f"cals{x}", (.060, .026, .003), ND + V3((x - .008, y + .036, .533)), pmat("lcd", "#B9CDA8", .3, .02), (0, 0, .2), r=.05); [bbox(f"calk{x}{q}", (.012, .012, .004), ND + V3((x - .020 + (q % 4) * .016 + .004 * (q // 4), y + .010 - (q // 4) * .018, .533)), M_WHITE if q % 4 < 3 else ORNG, (0, 0, .2), r=.2) for q in range(12)]
    NAY = [o for o in bpy.data.objects if o not in n2]; n2 = set(bpy.data.objects)
    for s_ in range(4): e = bpy.data.objects[f"tsideM{s_}"]; bbox(f"dg{s_}a", (.26, .070, .006), V3((.10, -.425, TOP + .001)), RUBBER, parent=e, r=.05); o = text3d(f"dg{s_}b", DIGITS[s_], V3((.10, -.425, TOP + .0045)), .165, glow("dgled", "#FF5A46", 5), (0, 0, 0), .0006); o.parent = e
    DGS = [o for o in bpy.data.objects if o not in n2]
    COIN = cyl_p("coin", .030, .007, V3((0, 0, -60)), GOLD)      # 500円玉（見やすいように少し大きい）
    n1 = set(bpy.data.objects); borrow("nenrei_rooms.py", ["tatami"]); bbox("tatami", (6.5, 6.5, .012), V3((0, 0, .008)), tatami("j2tatami"), r=.001); bbox("oldfelt", (.745, .745, .004), V3((0, 0, TOP - .0005)), FELTM, r=.002); IE = [o for o in bpy.data.objects if o not in n1]      # 「家」の絵: 畳と、機械の無い卓
    IEX = [o for o in bpy.data.objects if o.name.startswith(("tdspM", "tledM", "tbtnM", "tboxM", "lid", "dice", "plate", "chM", "sdM", "aisle"))]; [IEX.append(o) for e in TRAYS for o in e.children_recursive]
    PAPER2 = PAPER_.copy(); add(PAPER2); PAPER2.scale = (.55,) * 3; PAPER2.rotation_mode = "XYZ"
    CHF = {o.name: o.location.copy() for o in bpy.data.objects if o.name == "chF1"}
def pay(u):
    """受付で、主人公が店員へ500円玉を手わたす（1試合ごと）"""
    v = V3((-.87, -.49, 0)).normalized(); n = V3((.49, -.87, 0)).normalized(); C = V3((-1.45, -4.62, 0)); a, b = C - n * .36, C + n * .36; cm = (.9, -3.2); g = ease(sg(u, .25, .70)); bk = ease(sg(u, 1.15, 1.55)); mid = lambda p, q: to_dir(p, V3(p).lerp(V3(q), .5) - v * .42)
    h0, h1 = V3(STAND_[0]), V3(STAND_[1]); A = upright("c18", a, mid(a, b), (h0, h1), 0); B = upright("c4", b, mid(b, a), (h0, h1), 0)
    loc = lambda q, w: q["root"].matrix_basis.inverted() @ w; M = (a + b) / 2 - v * .16 + V3((0, 0, .80)); qa, qb = loc(A, M + V3((0, 0, -.035))), loc(B, M + V3((0, 0, .025))); sa = "R" if qa.x > 0 else "L"; sb = "R" if qb.x > 0 else "L"
    for q, s_, w in ((A, sa, qa), (B, sb, qb)):
        r = h0 if s_ == "R" else h1; k = g * (1 - bk); hh = r.lerp(w, k); pose_body(q["body"], hh if s_ == "R" else h0, h1 if s_ == "R" else hh)
    H = lambda q, s_: q["root"].matrix_basis @ V3(q["body"][s_]["hand"].location); k = ease(sg(u, .78, .98)); COIN.location = H(B, sb).lerp(H(A, sa), k) + V3((0, 0, .045 - .01 * k)); COIN.rotation_euler = (0, 0, u)
NM = {i: f"c{i}" for i in range(19)}; SGE = {}; SUNG = []; KWL = []
if not FAST:
    borrow("shinseki3d.py", ["sungla"]); n2 = set(bpy.data.objects); [sungla(i) for i in (8, 9, 10, 11)]; [setattr(e, "location", (0, 0, -.018)) for e in SGE.values()]; SUNG = [o for o in bpy.data.objects if o not in n2]
    for nm_, p_, c_, e_ in (("kwa", (-1.6, -4.6, .5), "#FF3B30", 60), ("kwb", (1.7, -2.6, 2.2), "#5B3BFF", 70), ("kwc", (0, -5.2, .35), "#FF7A50", 14)): o = light(nm_, V3(p_), 0, c_, .25); o["e"] = e_; KWL.append(o)
    LE0 = [(o, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT"]
def four(u, d, t, scary):
    """通路に並ぶ4人。scary＝腕を組んで、あごを引いてにらむ／そうでなければ、同じ並びで笑って手をふる"""
    for j, nm in enumerate(("c8", "c9", "c10", "c11")):
        p = ((-.90, -.30, .30, .90)[j], (-3.72, -3.50, -3.50, -3.72)[j]); th = math.pi - (.22, .07, -.07, -.22)[j] * -1
        if scary: q = upright(nm, p, th, ((-.050, -.545, 1.00), (.050, -.560, .955)), 3 + .6 * math.sin(t * 1.6 + j), "n"); f = FACES[200 + int(nm[1:])]; vis(f["base"], False); vis(f["frown"], True); q["body"]["head"].rotation_euler[0] -= .10
        else: k = ease(sg(u, .15 + .10 * j, .45 + .10 * j)); a = .035 * math.sin(t * 8 + j); upright(nm, p, th, (V3(STAND_[0]).lerp(V3((.25 + a, -.74, 1.45)), k), STAND_[1]) if j < 2 else (STAND_[0], V3(STAND_[1]).lerp(V3((-.25 - a, -.74, 1.45)), k)), 0, "joy" if j % 2 else "smile")
def oshieru(u, d, t):
    """店員が、主人公の横にかがんで、卓の牌を指さして点数を教える"""
    p = (-1.18, -2.10); k = ease(sg(u, .20, .60)); wv = math.sin(t * 3.1); th = to_dir(p, (-2.35, -2.95)); upright("c18", p, th, (V3(STAND_[0]).lerp(V3((.16 + .02 * wv, -.50, 1.02)), k), V3((-.13, -.62, .92))), 10 * k, "smile" if u < d * .45 or int(u * 1.5) % 2 else "joy"); B = PEOPLE["c4"]["body"]; B["head"].rotation_euler[2] = .45 * ease(sg(u, .30, .65)) * (1 - ease(sg(u, d * .58, d * .72))); face_set(FACES, 204, "n" if u < d * .55 else "joy")
def nayami(u, d, t):
    """4人で悩む: 電卓を打つ・頭をかく・紙を見くらべる・うつむく（だんだん疲れて、頭が下がる）"""
    tr = ease(u / d); w = lambda f, p=0: math.sin(t * f + p); C = ND + V3((0, 0, .5))
    for nm, x, y, deg, R, L in (("c8", -.84, .10, 12, (.10 + .012 * w(9), -.50, .96), (-.12, -.52, .95)), ("c9", -.31, .40, 9, (.17 + .02 * w(8), -.64, 1.34), STAND_[1]), ("c10", .31, .40, 12, (.055, -.60, 1.12), (-.10, -.56, 1.00)), ("c11", .84, .10, 14, (.06 + .02 * w(11), -.48, .95 + .012 * w(13)), (-.12, -.52, .95))):
        p = (ND.x + x, ND.y + y); q = upright(nm, p, to_dir(p, (x * .30, ND.y - .55)), (R, L), deg + 7 * tr + 2 * w(1.7, x * 5), "worry"); q["body"]["head"].rotation_euler[2] = .10 * w(1.9, x * 7)
def staff(u, d, t):
    """紙を持って頼む → 店員が両手を前に、申しわけなさそうにおじぎ"""
    a, b = (-.42, -3.98), (.42, -3.98); k = ease(sg(u, .15, .50)); q = upright("c8", a, to_dir(a, (.22, -4.85)), (V3(STAND_[0]).lerp(V3((.10, -.54, 1.04)), k), V3(STAND_[1]).lerp(V3((-.10, -.54, 1.04)), k)), 4 * k, "worry" if u > d * .62 else "smile"); PAPER2.parent = q["root"]; m_ = (V3(q["body"]["R"]["hand"].location) + V3(q["body"]["L"]["hand"].location)) / 2; PAPER2.location = m_ + V3((0, .035, .030)); PAPER2.rotation_euler = (math.radians(60), 0, math.pi)
    e = lambda x: x * x * x * (x * (6 * x - 15) + 10); bw = e(sg(u, d * .38, d * .60)) * (1 - e(sg(u, d * .82, d * 1.0))); upright("c17", b, to_dir(b, (-.22, -4.85)), ((.030, -.640, .885), (-.030, -.640, .885)), 26 * bw, "worry")
    for nm, x in (("c9", -1.02), ("c11", 1.05)): p = (x, -3.45); upright(nm, p, to_dir(p, (0, -4.6)), STAND_, 0, "worry")
def write(u, t):
    """スコア表: 1人が机にかがんで、鉛筆で書く（鉛筆は手に付ける）"""
    p = (SP_.x - .42, SP_.y + .03); q = upright("c11", p, to_dir(p, (SP_.x + .3, SP_.y - .16)), STAND_, 14, "worry"); iv = q["root"].matrix_basis.inverted(); C0 = SP_ + V3((0, 0, .575)); pose_body(q["body"], iv @ (C0 + V3((-.10 + .010 * math.sin(t * 17), -.10 + .030 * math.sin(t * 7), 0))), iv @ (C0 + V3((-.14, .14, 0)))); PAPER_.rotation_euler = (0, 0, math.radians(-83))
    h = q["root"].matrix_basis @ V3(q["body"]["R"]["hand"].location); PEN.location = h + V3((.045, -.010, -.040)); PEN.rotation_euler = (math.radians(12), math.radians(-32), 0)
# ================= 編集 =================
# (名前, 秒, 借りる時刻の始め, 速さ, カメラの始め, 終わり, しぼり, 光る粒)  カメラ＝(場所, 見る所, レンズ)。始めから終わりへ、最後がゆっくり止まる動き
ST = V3((1.9, RY0 - .45, 2.05))      # 手前のちょうちん
PT = tuple(SP_ + V3((-.02, 0, .52))) if not FAST else (0, 0, 0); G1 = OT("set", .02)      # G1＝フリーの4人がそろっている時刻
SHOTS = [
    ("night",   0, OT("title", .52), 1.0, ((2.42, -9.9, 1.78), (-.25, -6.0, 2.10), 40), ((2.15, -9.5, 1.72), (-.25, -6.0, 2.10), 42), 1.4, None),
    ("kowai",   0, G1, .5, ((0, -5.90, .78), (0, -3.60, 1.12), 30), ((0, -5.80, .74), (0, -3.60, 1.12), 31), 5.6, None),      # 想像の中の怖い雀荘: 暗い店・サングラス・腕組み
    ("greet",   0, G1, .5, ((1.35, -4.90, 1.62), (-1.80, -4.98, .98), 44), ((1.15, -4.91, 1.56), (-1.80, -4.98, .97), 45), 5.6, None),      # 入ってすぐの受付。店員2人がおじぎする
    ("suki",    0, G1, .5, ((-.10, -5.92, 1.42), (0, -3.60, 1.02), 30), ((.10, -5.86, 1.38), (0, -3.60, 1.02), 31), 5.6, None),      # 怖そうに見えた4人が、同じ並びで、笑って手をふる
    ("choose",  0, G1, .5, ((.0, -5.84, 2.42), (0, -2.3, 1.10), 23), ((.0, -5.62, 2.38), (0, -2.3, 1.10), 24), 5.6, None),
    ("free",    0, OT("free", .04), .7, ((.95, -9.55, .95), "guest", 50), ((.75, -9.25, .95), "guest", 54), 2.4, None),
    ("free2",   0, OT("free", .62), 1.0, ((.10, -5.0, 1.45), (-1.5, -3.2, .92), 32), ((-.35, -4.7, 1.38), (-1.9, -2.9, .90), 35), 2.8, None),
    ("fill",    0, G1, .8, ((-1.55, -5.25, 2.45), (-2.15, -2.15, 1.00), 50), ((-1.65, -5.15, 2.38), (-2.20, -2.15, 1.00), 51), 4.0, None),      # 人が足りない卓に、店員が入る
    ("oshieru", 0, G1, .6, ((-3.85, -3.05, 2.05), (-1.42, -2.50, 1.00), 48), ((-3.75, -3.00, 1.98), (-1.42, -2.50, 1.02), 50), 4.5, None),      # 店員が、主人公の横で点数を教える
    ("pay",     0, G1, .8, ((.95, -3.25, 1.62), (-1.42, -4.62, .95), 46), ((.80, -3.34, 1.58), (-1.42, -4.62, .95), 47), 4.0, None),
    ("lasthan", 0, G1, .8, ((-4.05, -2.95, 2.45), (-1.80, -2.70, 1.00), 46), ((-4.02, -2.92, 2.38), (-1.76, -2.70, 1.02), 48), 3.4, None),
    ("moshi",   0, G1 + .6, .8, ((-3.75, -2.30, 2.30), (-1.68, -2.68, 1.05), 54), ((-3.65, -2.32, 2.20), (-1.68, -2.68, 1.07), 56), 3.4, None),
    ("set",     0, OT("set", .02), .8, ((1.35, -5.00, 2.15), (2.32, -2.15, .92), 44), ((1.45, -4.85, 2.08), (2.32, -2.15, .92), 45), 2.8, None),
    ("time",    0, OT("set", .55), .5, ((1.15, -4.30, 2.40), (2.30, -2.25, .86), 42), ((1.25, -4.20, 2.32), (2.30, -2.25, .86), 43), 4.5, None),
    ("talk",    0, OT("set", .30), .6, ((3.05, -4.85, 2.05), (2.30, -2.10, .98), 46), ((2.95, -4.75, 2.00), (2.30, -2.10, .98), 47), 2.8, None),
    ("home",    0, OT("hand", .30), 1.0, ((.02, -.12, 3.45), (0, 0, .76), 78), ((.02, -.12, 3.38), (0, 0, .76), 78), 6.0, None),
    ("auto",    0, TUP - .15, 1.0, ((.02, -.12, 3.38), (0, 0, .76), 78), ((.02, -.12, 3.34), (0, 0, .76), 79), 6.0, (.9, (0, 0, TOP + .05), .25)),
    ("dora",    0, TUP - .35, .02, ((.10, -1.00, 2.35), (0, -.02, .78), 56), ((.0, -.74, 1.86), (.020, -WY + .01, .79), 112), 8.0, (1.6, (-HALF + TW * 10.5, -WY, TOP + .05), .06)),
    ("sheet",   0, OT("set", .40), .5, ((1.62, -4.95, 1.62), (1.50, -2.85, .74), 50), ((1.58, -4.80, 1.56), (1.50, -2.85, .74), 52), 4.0, None),
    ("nayami",  0, G1, .5, ((.30, -5.90, 1.72), (0, -3.95, .92), 31), ((-.12, -5.84, 1.62), (0, -3.95, .93), 32), 5.6, None),      # 4人で、紙と電卓を囲んで悩む
    ("staff",   0, G1, .5, ((-.30, -5.85, 1.50), (0, -3.95, .95), 35), ((.05, -5.75, 1.46), (0, -3.95, .95), 36), 5.6, None),      # 店員に頼むが、おじぎで断られる
    ("clock",   0, G1, .5, ((.10, 2.35, 1.95), (0, RY1 - .1, 2.02), 66), ((.06, 2.60, 1.98), (0, RY1 - .1, 2.04), 72), 3.0, None),
    ("ap_disp", 0, OT("set", .40), .3, ((.02, -.30, 3.30), (0, -.01, .76), 80), ((.02, -.26, 3.10), (0, -.01, .76), 84), 8.0, None),      # 試合のあと、卓の4か所に出ている点数
    ("ap_end",  0, G1, .6, ((-.18, -6.05, 1.55), (0, -3.2, 1.38), 31), ((.12, -5.90, 1.52), (0, -3.2, 1.38), 32), 5.6, None),      # 締め: 4人と店員が通路に並んで、1位の人を囲んで喜ぶ
]
VO2 = {k: sum(d for _, d in L) + .06 * (len(L) - 1) for k, L in json.load(open(arg("--voice2", ""), encoding="utf-8"))}      # 長さは声に合わせる（声＋間）
from safe import WIDE      # 端が切れてもよいように、少し広めに撮る
PAUSE = {"night": .5, "kowai": .8, "suki": .5, "oshieru": .6, "greet": .7, "choose": .4, "free": .15, "free2": .3, "fill": .6, "pay": .6, "lasthan": .5, "moshi": .7, "record": .4, "time": .8, "talk": .4, "home": .1, "auto": .6, "dora": 1.0, "sheet": .3, "nayami": 1.2, "staff": 1.1, "ap_disp": .7, "clock": .4, "ap_end": 1.5}
SHOTS = [(s_[0], round(VO2.get(s_[0], 0) + PAUSE.get(s_[0], .42), 3)) + s_[2:] for s_ in SHOTS]; TS = [0.0]
for s_ in SHOTS: TS.append(TS[-1] + s_[1])
TIMEC = .12 + sum(d + .06 for _, d in dict(json.load(open(arg('--voice2', ''), encoding='utf-8')))['time'][:2])      # 「3時間で」と言い始める時刻
CUT_ = {"time": (TIMEC, ((3.75, -4.30, 1.95), (2.35, -2.20, .94), 42), ((3.60, -4.20, 1.90), (2.35, -2.20, .94), 43))}      # 途中でカメラを切り替える場面
OVER = [o for o in bpy.data.objects if o.name.startswith(("lpM", "si0", "si1", "si2", "si3"))]      # 真上から望遠で撮る時に、じゃまになる灯り（光は残す）
DORA = {}; FREE2 = ("fill", "oshieru", "pay", "lasthan", "moshi", "record"); STAND_ = ((.178, -.775, .91), (-.178, -.775, .91))
def pose2(t):
    DORA.clear()
    i = max(0, min(len(SHOTS) - 1, next((k for k in range(len(SHOTS)) if t < TS[k + 1]), len(SHOTS) - 1))); nm, d, o0, sp, A, B_, fs, spk = SHOTS[i]; u = t - TS[i]; k = u / d; k = 1 - (1 - k) ** 2.2
    if nm in CUT_ and u > CUT_[nm][0]: c0_, A, B_ = CUT_[nm]; k = 1 - (1 - (u - c0_) / (d - c0_)) ** 2.2
    if nm == 'dora': k = ease(sg(u, 0, d * .72))
    pose(o0 + u * sp); gp = (PEOPLE['c4']['body']['head'].matrix_world.translation + V3((0, 0, -.10))) if not FAST else V3(); a, b = [[gp if x == 'guest' else V3(x) for x in q[:2]] for q in (A, B_)]; loc = a[0].lerp(b[0], k); tgt = a[1].lerp(b[1], k)
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = (A[2] + (B_[2] - A[2]) * k) * WIDE; cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = fs
    inside = max(abs(loc.x), abs(loc.y)) < .52 and loc.z < .78
    for o in CASE: o.hide_render = inside
    for o in CEIL: o.hide_render = loc.z > 2.8
    for o in OVER: o.visible_camera = loc.z <= 2.8      # カメラには映さず、照らす光は残す
    if not FAST:
        for k_ in (4, 8, 9, 10, 11, 17, 18): PEOPLE[f"c{k_}"]["body"]["bow"] = 0
        clerk(True); PEOPLE["c18"]["root"].location = (0, 0, -60); q4 = PEOPLE["c4"]["root"]; q4.scale = (SC1,) * 3
        for k_ in (8, 9, 10, 11): face_set(FACES, 200 + k_, ("joy" if (k_ + int(u * 1.2)) % 2 else "smile") if nm in ("talk", "ap_end") else "smile" if nm in ("set", "time") else "worry" if nm in ("sheet", "nayami", "staff") else "n")
        for k_ in (8, 9, 10, 11): PEOPLE[f"c{k_}"]["root"].scale = (SC1,) * 3
        if nm == "ap_end":      # 卓から立って、通路でカメラの正面に並ぶ。1位の人（c9）が前で両手を上げ、ほかの3人と店員が拍手・手をふる
            for k_, x_, y_ in ((8, -1.16, -3.15), (9, 0, -3.62), (10, -.60, -3.05), (11, .60, -3.05), (17, 1.16, -3.15)):
                q_ = PEOPLE[f"c{k_}"]; k4 = 1.4; th = math.pi; r0 = q_["root"]; r0.scale = (k4,) * 3; r0.rotation_euler = (0, 0, th); w_ = .04 * math.sin(t * 9 + k_); c_ = .020 + .06 * abs(math.sin(t * 9 + k_)); hop = max((lambda x, T: 4 * .10 * x * (1 - x) if 0 < x < 1 else 0)((u - .3 - .09 * (k_ % 5) - q * .95) / .286, 0) for q in range(4)) * (k_ in (9, 10, 11))      # 跳ぶのは重力どおりの放物線
                r0.location = V3((x_, y_, 0)) - V3((.8 * k4 * math.sin(th), -.8 * k4 * math.cos(th), 0)) + V3((0, 0, hop - LEG_DROP * k4)); legs_pose(q_, 0); up = (V3((.25 + w_, -.74, 1.45)), V3((-.25 - w_, -.74, 1.45)))
                pose_body(q_["body"], *((up[0], V3(STAND_[1])) if k_ == 9 else (V3((c_, -.545, 1.06)), V3((-c_, -.545, 1.06)))))
            face_set(FACES, 217, "smile")
        else:
            face_set(FACES, 217, "n")
            for k_ in (8, 9, 10, 11):      # 締めで立たせた人を、席へ戻す（コマをどの順で描いても同じ絵になるように）
                q_ = PEOPLE[f"c{k_}"]
                if (q_["root"].location - q_["base"]).length > 1e-4: q_["root"].location = q_["base"]; q_["root"].rotation_euler = (0, 0, q_["th"]); legs_pose(q_, 1); pose_body(q_["body"], V3(q_["body"]["R"]["rest"]))
        if nm == "greet": greet(u); face_set(FACES, 217, "smile"); face_set(FACES, 218, "joy" if .75 < u < 1.85 else "smile")
        global LEAN
        top_ = nm in ("home", "auto", "dora", "ap_disp"); LEAN = 0.0 if top_ else 8.5
        for k_ in range(4):      # 真上の絵では、4人を卓から少し離して背すじを伸ばす（頭が卓にかぶさって、牌が見えなくなるため）
            q_ = PEOPLE[f"c{k_}"]; q_["root"].location = q_["base"] + (Rz(k_) @ V3((0, -.20, 0)) if top_ else V3((0, 0, 0)))
            if top_: legs_pose(q_, 1); pose_body(q_["body"], V3(q_["body"]["R"]["rest"]))
        LEAN = 8.5; q7 = PEOPLE["c7"]; p_ = PEOPLE["c17"]; r0 = p_["root"]; q7["root"].location = q7["base"] + V3((0, 0, -60))      # この席は、はじめから空いている（店員が入る）
        if nm in FREE2:      # 1席空いた卓（カメラに顔が向く奥の席）へ、店員が歩いてきて座る。そのあとの場面では、店員は座ったまま
            q7["root"].location = q7["base"] + V3((0, 0, -60)); a_ = sg(u, .10, d * .50) if nm == "fill" else 1.0; v_ = 6 * a_ * (1 - a_) / (d * .50 - .10) * 1.45; a_ = a_ * a_ * (3 - 2 * a_); s_ = (lambda x: x * x * (3 - 2 * x))(sg(u, d * .50, d * .50 + .42)) if nm == "fill" else 1.0
            mv = nm == "fill" and 0 < a_ < 1; W0, W1 = FC + V3((1.55, 1.05, 0)), FC + V3((.10, .98, 0)); b_ = W0.lerp(W1, a_); th0 = math.pi / 2 + (math.pi / 2) * ease(sg(u, d * .40, d * .52)); th = th0 + (q7["th"] - th0) * s_; k4 = 1.4 + (q7["root"].scale[0] - 1.4) * s_
            up_ = V3((b_.x, b_.y, 0)) - V3((.8 * k4 * math.sin(th), -.8 * k4 * math.cos(th), 0)) + V3((0, 0, -LEG_DROP * k4)); r0.scale = (k4,) * 3; r0.rotation_euler = (0, 0, th); r0.location = up_.lerp(q7["base"], s_)
            legs_pose(p_, s_, a_ * 1.45 * 6.6 if mv else None, min(1.0, v_ / 1.1)); p_["body"]["stand"] = s_ < .02; hR = V3(STAND_[0]).lerp(V3(p_["body"]["R"]["rest"]), s_); hL = V3(STAND_[1]).lerp(V3(p_["body"]["L"]["rest"]), s_); pose_body(p_["body"], hR, hL); face_set(FACES, 217, "smile")
        b_c4 = TE["free"] - .55; e_ = bpy.data.objects["chF1"]; e_.location = CHF["chF1"] + V3((.36 * (1 - ease(sg(o0 + u * sp, b_c4 - .10, b_c4 + .45))), 0, 0))      # 引いてあったいすが、座るのに合わせて戻る（体がいすを通り抜けない）
        if nm in ("lasthan", "moshi"):      # カメラの側の手（左手）を上げる。もしラス＝あごに手を当てて、迷う
            B = PEOPLE["c4"]["body"]; R0_, L0_ = V3(B["R"]["rest"]), V3(B["L"]["rest"]); k_ = ease(sg(u, .30, .70))
            if nm == "lasthan": pose_body(B, R0_, L0_.lerp(V3((-.30 - .03 * math.sin(t * 7) * k_, -.60, 1.40)), k_)); face_set(FACES, 204, "smile")
            else: pose_body(B, R0_.lerp(V3((.055, -.60, 1.14)), k_), L0_); B["head"].rotation_euler[2] = .16 * math.sin(u * 2.6); face_set(FACES, 204, "n")
        COIN.location = (0, 0, -60); PAPER_.rotation_euler = (0, 0, math.radians(-7)); PEOPLE["c4"]["root"].scale = (SC1,) * 3 if nm not in ("greet",) else PEOPLE["c4"]["root"].scale
        if nm not in ("sheet", "ap_end", "nayami", "staff", "kowai", "suki") and abs(PEOPLE["c11"]["root"].scale[0] - SC1) > 1e-6: PEOPLE["c11"]["root"].scale = (SC1,) * 3
        vis(NAY, nm == "nayami"); vis([PAPER2], nm == "staff"); vis(DGS, nm == "ap_disp")
        vis(GONE, False); vis(SUNG, nm == "kowai")
        for o, e0 in LE0:      # 想像の場面だけ、店の明かりを落として、赤と紫の光にする
            if nm == "kowai": o.data.energy = o["e"] if o in KWL else o.data.energy * .06 if any(o.data == L for L, _ in LAMPS) else e0 * .06
            elif not any(o.data == L for L, _ in LAMPS): o.data.energy = 0 if o in KWL else e0
        sc.view_settings.exposure = -.35 if nm in ("night", "free") else 0 if nm == "kowai" else .28      # 白い店の中は明るく、昼の外は白くとばさない
        w.node_tree.nodes["Background"].inputs[1].default_value = .03 if nm == "kowai" else 1.0; moon.energy = 0 if nm == "kowai" else 2.6
        if nm in ("kowai", "suki"): four(u, d, t, nm == "kowai")
        if nm == "oshieru": oshieru(u, d, t)
        if nm == "nayami": nayami(u, d, t)
        if nm == "staff": staff(u, d, t)
        if nm == "pay": pay(u)
        if nm == "night":      # 主人公が、店の前へ歩いてきて、看板を見上げる
            q_ = PEOPLE["c4"]; a0, a1 = V3((-.95, -8.70, 0)), V3((.30, -7.95, 0)); x_ = min(1, (.15 + .85 * u / (d * .78))); s_ = 1 - (1 - x_) ** 2; v_ = 2 * (1 - x_) * .85 / (d * .78) * (a1 - a0).length; p = a0.lerp(a1, s_); th = to_dir(a0, a1) * (1 - ease(sg(x_, .6, 1))) + to_dir(p, (-.1, -6)) * ease(sg(x_, .6, 1)); B = q_["body"]
            upright("c4", p, th, STAND_, 0, "n"); legs_pose(q_, 0, s_ * (a1 - a0).length * 6.6, min(1, v_ / 1.1)); pose_body(B, V3(STAND_[0]), V3(STAND_[1])); B["head"].rotation_euler[0] += .30 * ease(sg(u, d * .62, d * .92))
        for o in bpy.data.objects:
            if o.name.startswith(("chS3", "sdS3")): o.hide_render = nm == "sheet"
        vis(IE, nm == "home"); vis([o for o in IEX if not o.name.startswith(("plate", "lidp"))], nm != "home"); vis([o for o in IEX if o.name.startswith(("plate", "lidp"))], False) if nm == "home" else None      # 出口の板とふたの柱は、pose() が毎コマ決める
        if nm == "home":      # 家の手積み: 4人が両手で、牌をぐるぐるかき混ぜる（手と牌が同じ速さで回る）
            th_ = -(.95 * u + .10 * math.sin(u * 7)); c_, s_ = math.cos(th_), math.sin(th_); P, Q = sim_at(0)[:2]; P = np.array(P); Q = np.array(Q); x_, y_ = P[:, 0].copy(), P[:, 1].copy(); P[:, 0] = x_ * c_ - y_ * s_; P[:, 1] = x_ * s_ + y_ * c_; q_ = Quaternion((0, 0, 1), th_); Q = np.array([tuple(q_ @ Quaternion(v)) for v in Q]); put(SETA, (P, Q)); LEAN = 0.0
            for k_ in range(4):
                p4 = PEOPLE[f"c{k_}"]; B = p4["body"]; p4["root"].location = p4["base"] + Rz(k_) @ V3((0, -.03, 0)); legs_pose(p4, 1); lm_ = B.get("lean_max"); B["lean_max"] = .22; a_ = u * 6.2 + k_ * 1.3; pose_body(B, TB(.12 + .045 * math.cos(a_), -.24 + .045 * math.sin(a_), TOP + .055) + V3((0, .03, 0)), TB(-.12 + .045 * math.cos(a_ + 2.4), -.24 + .045 * math.sin(a_ + 2.4), TOP + .055) + V3((0, .03, 0)))
        h = 7.2 + (u * 14 / 60 if nm == "clock" else 0); HANDS[0].rotation_euler = (0, math.tau * h / 12, 0); HANDS[1].rotation_euler = (0, math.tau * h, 0)
        if nm == "sheet": write(u, t)
        else:
         wr = V3((.05 + .035 * math.sin(t * 9), .02 + .012 * math.sin(t * 23), 0)) if False else V3((.19, .05, 0)); PEN.location = PAPER_.location + wr + V3((0, 0, .005)); PEN.rotation_euler = (math.radians(90), 0, math.radians(-20))      # 鉛筆は、持つ手が無い所では必ず寝かせる（ひとりで立って書かない）
    if nm == "dora" and not FAST: PEOPLE["c0"]["root"].location = (0, 0, -60); vis([o for o in bpy.data.objects if o.name.startswith(("chM0", "sdM0"))], False)      # 手前の人といすは、カメラの前なので出さない
    if nm == "dora": P, Q, di = deal(u); put(SETA, (P, Q)); DORA["p"] = V3(P[di])
    if spk: sparkle(u, *spk)
    else: sparkle(-1, 0, (0, 0, 0), 1)
    bpy.context.view_layer.update(); return nm
def heads():
    """人の頭の場所（画面の座標）。ふきだし用"""
    from bpy_extras.object_utils import world_to_camera_view as wc; o = {}
    for k in ("c4", "c17", "c18", "c8", "c9", "c10", "c11"):
        v = wc(sc, cam, PEOPLE[k]["body"]["head"].matrix_world.translation + V3((0, 0, .30)))
        if v.z > 0: o[k] = [round(v.x, 3), round(1 - v.y, 3)]
    if DGS and not DGS[0].hide_render:
        for s_ in range(4): v = wc(sc, cam, bpy.data.objects[f"dg{s_}a"].matrix_world.translation); o[f"d{s_}"] = [round(v.x, 3), round(1 - v.y, 3)]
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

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
recolor(FELTM, "#0B5A43"); GOLD = pmat("j2_gold", "#E2B04A", .22, .05, metal=1.0); WOODT = pmat("j2_wood", "#4A2A1A", .28, .25, 14, .2, dark="#2C170D"); recolor(BODYM, "#3A2218", .3); side_tone("#3A2218")      # 卓: 深い緑の布・こげ茶の木・金の細い縁
def trim(tag, C):
    """卓のふちの、布との境の線（わくの上には、ほかに線を引かない。起家札のくぼみに重なる）"""
    for h_, z in ((.372, TOP + .0005),):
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
def kanban():
    """店の看板（2026-12-24 ユーザーの指定「麻雀の字はそんなに光らせなくていい。緑とオレンジのまじゃすこの色を基調とした店舗看板に」）: 塗りの看板。緑の板・オレンジの枠と帯・生成りの字・牌1枚。ひさしは緑と生成りのしま。"""
    CR = pmat("kb_cream", "#FFF6E2", .6, .02); GN_ = pmat("kb_green", "#177083", .5, .03); OG = pmat("kb_orange", "#E75620", .5, .03); s = bpy.data.objects["sign1"]; s.data = s.data.copy(); s.data.materials.clear(); s.data.materials.append(CR); s.location = (.34, RY0 - .335, 3.99); Y = RY0 - .335
    for n_, w_, h_, x_, z_ in (("t", 5.36, .09, 0, 4.545), ("b", 5.36, .09, 0, 3.155), ("l", .09, 1.48, -2.635, 3.85), ("r", .09, 1.48, 2.635, 3.85)): bbox("kb_f" + n_, (w_, .10, h_), V3((x_, Y, z_)), OG, r=.02)      # 枠
    bbox("kb_band", (5.2, .035, .27), V3((0, Y + .012, 3.335)), OG, r=.006)
    bbox("kb_tile", (.62, .16, .84), V3((-1.78, Y - .05, 3.99)), CR, r=.10); bbox("kb_tileb", (.62, .07, .84), V3((-1.78, Y + .035, 3.99)), pmat("kb_leaf", "#3FA45E", .5, .03), r=.06); text3d("kb_tilet", "中", V3((-1.78, Y - .135, 3.99)), 1.02, OG, ext=.006)      # 牌（背は緑・字はオレンジ）
    n_ = 9; w_ = 3.3 / n_; A0, A1 = V3((0, RY0 - .10, 3.10)), V3((0, RY0 - 1.06, 2.90)); L_ = (A1 - A0).length; tl = math.atan2(A0.z - A1.z, A0.y - A1.y)
    for k in range(n_): m_ = GN_ if k % 2 == 0 else CR; x_ = -1.65 + w_ * (k + .5); bbox(f"kb_aw{k}", (w_ + .002, L_, .022), (A0 + A1) / 2 + V3((x_, 0, 0)), m_, (tl, 0, 0), r=.002); bbox(f"kb_av{k}", (w_ + .002, .020, .15), V3((x_, RY0 - 1.06, 2.835)), m_, r=.002); cyl_p(f"kb_ac{k}", w_ / 2, .020, V3((x_, RY0 - 1.06, 2.762)), m_, None, (math.radians(90), 0, 0))      # しまのひさし（前のたれは、丸い波）
    bpy.data.objects["hisashi"].hide_render = True; GONE.append(bpy.data.objects["hisashi"]); repaint("cl_teal", "#E75620", .5); [setattr(bpy.data.objects[k], "location", bpy.data.objects[k].location + V3((0, -.02, -.17))) for k in ("hfuda", "hfudat")]
def clean():
    """白い壁・明るい木・昼の光。れんが・ネオン・ちょうちん・豆電球・のれんは使わない（怖そうな店に見せない）"""
    OAK, WHT2 = "#DCC199", "#F8F8F5"; wm = pmat("cl_white", WHT2, .75, .02); ln = pmat("cl_line", "#D5DADB", .8, .02)
    for n, c, ro in (("rm_wall", "#FBFBF8", .85), ("rm_wd", OAK, .5), ("rm_ceil", "#FFFFFF", .9), ("fr_brick", "#F7F8F6", .7), ("ctop", "#FFFFFF", .3), ("ctrp", "#EADCC2", .5), ("j2_wood", OAK, .4), ("j2_gold", "#C7CDD0", .3), ("chair_m", "#6FB0B5", .65), ("lampsh", "#FFFFFF", .4), ("sofa", "#8CC5C9", .75), ("st_road", "#C6CACC", .9), ("st_walk", "#E3E5E4", .85), ("sgb", "#177083", .5), ("mbd", "#FFFFFF", .6), ("mbt", "#18343B", .7), ("uket", "#18343B", .6)): repaint(n, c, ro)
    recolor(BODYM, "#E2C79E", .4); side_tone("#E2C79E"); recolor(M_WOODK, "#DCC199", .5) if M_WOODK else None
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
    kanban(); FRONT.extend(o for o in bpy.data.objects if o not in a0)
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
KOWA = (19, 20, 21, 22) if SCENE == "jansoucut" and not FAST else ()      # 想像の中の、怖い店の4人（全員が架空。髪も服も、実在の人に寄せない）
if not FAST: borrow("hachinin3d.py", ["vis"]); borrow("smile3d.py", ["_line", "smile_kit", "face_set"])
KO = V3((0, -34, 0))      # 怖い店のセットの場所（ふだんの店とは別の部屋）
if KOWA:
    KFOLK = {19: dict(P_(["#F1EEE6"] * 2, ("slick", "#8C8A86"), "hoso"), uniform=("suit", ["#F1EEE6", "#D8D3C6", "#15161A", "#8E1B22"]), collar="#15161A", sleeve="#F1EEE6", beard=["both", "#8C8A86"], brows=None),
             20: dict(P_(["#C5262C"] * 2, ("kakugari", "#17130F"), "tsuri"), beard=["mustache", "#17130F"]), 21: P_(["#D9A23A"] * 2, ("slick", "#17130F"), "tsuri"), 22: dict(P_(["#3A1F55"] * 2, ("slick", "#121014"), "tsuri"), beard=["goatee", "#121014"])}
    KFOLK[19].pop("brows"); import bpy.ops as _bo
    key_ = ""; SPECIAL.clear(); _vlu = _bo._BPyOpsSubModOp._view_layer_update; _bo._BPyOpsSubModOp._view_layer_update = staticmethod(lambda c: None)
    for i_, P in KFOLK.items(): PRE[f"c{i_}"] = (200 + i_, build_player(200 + i_, P)); sit(i_, KO, {19: 2, 21: 1}.get(i_, 3))
    _bo._BPyOpsSubModOp._view_layer_update = _vlu
if not FAST: FACES = smile_kit([200 + k for k in ((4, 8, 9, 10, 11, 17, 18) + KOWA if SCENE == "jansoucut" else range(19))])
def gara(name, kind, cols):
    """派手な柄シャツの布: hana＝大きな花（アロハ）／hyo＝ひょう柄／nami＝金の波（青海波）。どのブランドの柄でもない自作の模様。4方につながる"""
    N = 384; y, x = np.mgrid[0:N, 0:N] / N; A = np.ones((N, N, 4), np.float32); C = [np.array(hexc(h)[:3], np.float32) for h in cols]; A[:, :, :3] = C[0]; r = random.Random(len(kind) + 3)
    if kind == "hana":
        for k in range(9):
            cx, cy, R_, a0 = (k % 3 + .5 * (k // 3 % 2) + .15) / 3 + r.uniform(-.03, .03), (k // 3 + .5) / 3 + r.uniform(-.03, .03), r.uniform(.105, .135), r.uniform(0, 6)
            dx, dy = (x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5; d = np.hypot(dx, dy); t_ = np.arctan2(dy, dx)
            lf = (d < R_ * 1.55 * np.abs(np.cos(1.5 * t_ + a0 + .8)) ** .6) & (d > R_ * .3); A[lf, :3] = C[3]; pt = R_ * (.58 + .42 * np.abs(np.cos(2.5 * t_ + a0))); fl = d < pt; A[fl, :3] = C[1] * (1 - .25 * (d[fl] / R_))[:, None]; A[d < R_ * .30, :3] = C[2]; A[d < R_ * .12, :3] = C[1]
    elif kind == "hyo":
        for k in range(64):
            cx, cy, R_ = (k % 8 + .5 * (k // 8 % 2)) / 8 + r.uniform(-.022, .022), (k // 8 + .5) / 8 + r.uniform(-.022, .022), r.uniform(.036, .052); dx, dy = (x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5; d = np.hypot(dx * r.uniform(.85, 1.2), dy); t_ = np.arctan2(dy, dx); q = d * (1 + .22 * np.sin(3 * t_ + r.uniform(0, 6))); a0 = r.uniform(0, 6)
            A[q < R_, :3] = C[2]; A[(q > R_ * .55) & (q < R_) & (np.cos(3 * t_ + a0) > -.55), :3] = C[1]
    else:      # nami
        n = 6; R_ = 1 / n / 1.0
        for j in range(2 * n + 3, -2, -1):
            for i in range(-1, n + 1): cx, cy = (i + .5 * (j % 2)) / n + .5 / n, j / (2 * n); d = np.hypot(x - cx, y - cy); m = d < R_ * .56; b_ = (d / (R_ * .56) * 4).astype(int); A[m, :3] = np.where((b_[m] % 2 == 1)[:, None], C[1], C[0])
    im = bpy.data.images.new(name, N, N); im.pixels.foreach_set(A.ravel()); m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m); tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (5.2,) * 3; tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; tx.projection = "BOX"; tx.projection_blend = .25
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], tx.inputs["Vector"]); nt.links.new(tx.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .45; return m
KSET, KTL = [], []
def kowai_set():
    """想像の中の怖い店（怖めの麻雀漫画の世界。2026-12-23 ユーザーの指定）: 暗い部屋・卓の上の電灯1つ・赤いちょうちん・金の招き猫・「喧嘩上等」の幕・革のいす。特定の作品には似せない"""
    dk, wl, gd, le = pmat("kw_fl", "#241A14", .5, .3, 8, .2), pmat("kw_wl", "#3A3428", .9, .25, 3, .2), pmat("kw_gd", "#D9A93A", .25, .05, metal=1.0), pmat("kw_le", "#5A1218", .35, .10, 30, .1); wd = pmat("kw_wd", "#4A2C1A", .45, .3, 10, .3, dark="#2A170C"); b = lambda n, s_, p, m, rot=(0, 0, 0), r=.04: bbox("kw" + n, s_, KO + V3(p), m, rot, r=r)
    b("fl", (6, 7, .1), (0, 0, -.05), dk, r=.001); b("wb", (6, .1, 5.6), (0, 2.25, 2.8), wl, r=.001); [b(f"ws{sx}", (.1, 7, 5.6), (sx * 2.45, 0, 2.8), wl, r=.001) for sx in (-1, 1)]; b("wn", (6, .06, .9), (0, 2.18, .45), wd, r=.01); [b(f"wp{q}", (.10, .08, 5.6), (-2.3 + q * 1.15, 2.17, 2.8), wd, r=.05) for q in range(5)]; b("dan", (3.4, 1.16, .36), (0, 1.62, .18), wd, r=.02)
    b("t0", (1.10, 1.10, .10), (0, 0, TOP - .055), wd, r=.06); b("t1", (.84, .84, .012), (0, 0, TOP - .004), pmat("kw_felt", "#0E4A34", .95, .1, 40, .05), r=.01); [b(f"tl{a}{c_}", (.09, .09, TOP - .1), (a * .46, c_ * .46, (TOP - .1) / 2), wd, r=.1) for a in (-1, 1) for c_ in (-1, 1)]; static_tiles("Z", KO, BK_B, 77)
    b("c1", (.74, .16, .98), (0, 1.06, .92), le, (math.radians(-7), 0, 0), .22); b("c2", (.70, .56, .16), (0, .80, .53), le, r=.25); [b(f"c3{sx}", (.12, .56, .14), (sx * .40, .82, .74), le, r=.3) for sx in (-1, 1)]; [fsphere(f"kwb{q}", .016, KO + V3((-.22 + .22 * (q % 3), .975 - .012 * (q // 3), 1.02 + .20 * (q // 3))), gd) for q in range(6)]; b("c4", (.60, .50, .10), (.86, 0, .55), le, r=.2); b("c5", (.12, .50, .62), (1.12, 0, .84), le, (0, math.radians(8), 0), .2)
    # 卓の上の電灯（かさ・電球・光の円すい）
    lathe("kwl1", [(.055, .20), (.075, .17), (.30, .02), (.315, 0), (.300, .008), (.07, .155), (.0, .165)], KO + V3((0, .02, 2.12)), pmat("kw_sh", "#1E4A3A", .35, .08, metal=.3), 40); fsphere("kwl2", .055, KO + V3((0, .02, 2.13)), glow("kw_bulb", "#FFE2A0", 26)); cyl_p("kwl3", .007, 1.2, KO + V3((0, .02, 2.9)), M_WIRE)
    cm = bpy.data.materials.new("kw_cone"); cm.use_nodes = True; nt = cm.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes)]; ou, ad, tr, em, lw, ma = [nt.nodes.new(x) for x in ("ShaderNodeOutputMaterial", "ShaderNodeAddShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeLayerWeight", "ShaderNodeMath")]; lw.inputs[0].default_value = .35; ma.operation = "MULTIPLY"; ma.inputs[1].default_value = .030; inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; em.inputs[0].default_value = hexc("#FFE0A0"); nt.links.new(lw.outputs["Facing"], inv.inputs[1]); nt.links.new(inv.outputs[0], ma.inputs[0]); tc, sp, mr = [nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange")]; mr.inputs[1].default_value = -.95; mr.inputs[2].default_value = 0; m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; nt.links.new(tc.outputs["Object"], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(ma.outputs[0], m2.inputs[0]); nt.links.new(mr.outputs[0], m2.inputs[1]); nt.links.new(m2.outputs[0], em.inputs[1]); nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], ou.inputs[0])
    o = lathe("kwl4", [(.27, 0), (.98, -1.36)], KO + V3((0, .02, 2.11)), cm, 48); o.visible_shadow = False; o.visible_diffuse = False
    # 「喧嘩上等」の幕・赤いちょうちん・金の招き猫
    b("g0", (1.66, .045, .045), (0, 2.12, 2.90), wd, r=.2); b("g1", (1.56, .030, .56), (0, 2.125, 2.60), pmat("kw_pp", "#E9DFC4", .9, .05), r=.01); f_ = os.environ.get("CZ_FUDE") or FONT; o = text3d("kwg2", "喧嘩上等", KO + V3((0, 2.09, 2.60)), .46, pmat("sumi", "#1C1A18", .7), ext=.002); o.data.font = bpy.data.fonts.load(f_, check_existing=True); o.data.size = 4; o.data.extrude = .01; bpy.context.view_layer.update(); z_ = 1.42 / max(o.dimensions[:2]); o.scale = (z_,) * 3
    for sx in (-1, 1): fsphere(f"kwn{sx}", .20, KO + V3((sx * 1.02, 1.62, 2.52)), glow("kw_ch", "#FF3A24", 2.4), (1, 1, 1.25)); [b(f"nk{sx}{q}", (.20, .20, .035), (sx * 1.02, 1.62, 2.52 + s_ * .235), M_WIRE, r=.1) for q, s_ in enumerate((-1, 1))]; cyl_p(f"kwnw{sx}", .006, 1.1, KO + V3((sx * 1.02, 1.62, 3.35)), M_WIRE); o = text3d(f"kwnt{sx}", "麻雀", KO + V3((sx * .955, 1.415, 2.52)), .34, pmat("kw_ink", "#160A08", .8), ext=.002); o.rotation_euler = (math.radians(90), 0, -sx * math.radians(17))
    e = koro("kwneko", KO + V3((-.30, 1.93, 1.62))); M_ = [fsphere("kn1", .15, V3((0, 0, .14)), gd, (1, .85, 1.05), e), fsphere("kn2", .12, V3((0, -.02, .36)), gd, (1.1, .95, .95), e), fsphere("kn3", .045, V3((-.115, -.05, .42)), gd, (.9, .9, 1.9), e), fsphere("kn4", .048, V3((-.120, -.06, .52)), gd, (1, 1, 1), e), fsphere("kn5", .05, V3((.10, -.10, .10)), gd, (1, 1, 1.2), e)] + [fsphere(f"kn6{sx}", .045, V3((sx * .070, 0, .465)), gd, (.9, .5, 1.2), e) for sx in (-1, 1)] + [fsphere(f"kn7{sx}", .014, V3((sx * .042, -.130, .375)), M_WIRE, (1.4, .5, .5), e) for sx in (-1, 1)]; b("nkd", (1.10, .30, .05), (0, 2.02, 1.595), wd, r=.05)
def kowai_people():
    """見た目: 白いスーツに黒いシャツの親分・花柄のシャツにパンチパーマ・ひょう柄・紫に金の波。サングラス・金のくさり・きず・太いまゆ"""
    gd = bpy.data.materials["kw_gd"]
    for i, m in ((20, gara("ga_hana", "hana", ("#B81E26", "#FFF3E0", "#F2B632", "#1F5A3A"))), (21, gara("ga_hyo", "hyo", ("#E0A53A", "#2A1710", "#B8681E"))), (22, gara("ga_nami", "nami", ("#35184F", "#D9A93A")))):
        for o in kids_(PEOPLE[f"c{i}"]["root"]):
            if o.type == "MESH":
                for k, q in enumerate(o.data.materials):
                    if q and q.name.startswith((f"uni{200 + i}", f"sleeve{200 + i}", f"collar{200 + i}")): o.data = o.data.copy() if o.data.users > 1 else o.data; o.data.materials[k] = m
    for o in [o for o in bpy.data.objects if o.name == "placket219" or o.name in [f"btn219{k}" for k in range(3)]]: o.hide_render = True
    for i in KOWA:
        T_, hd = PEOPLE[f"c{i}"]["body"]["torso"], bpy.data.objects[f"headroot{200 + i}"]; eye = mat("eye", "#1E1A18", .35)
        if i != 21: o = curve_line(f"kg{i}", [V3((.072 * math.cos(math.pi * (1 + q / 14)), .0925 + .006 + .004 * math.sin(math.pi * q / 14), .128 + (.095 if i == 19 else .080) * math.sin(math.pi * (1 + q / 14)))) for q in range(15)], .0062, gd); o.parent = T_
        if i == 20: fsphere("kgp", .017, V3((0, .104, .040)), gd, (1, .4, 1.2), T_)
        for sx in (-1, 1): _line(f"kby{i}{sx}", hd, [(sx * (.016 + .058 * q / 5), .024 + .030 * q / 5 - .006 * (q > 3)) for q in range(6)], eye, .0066 if i in (20, 21) else .0050)      # つり上がった太いまゆ
    sc_ = mat("kw_scar", "#A8604E", .6); hd = bpy.data.objects["headroot221"]; _line("ks1", hd, [(.030 + .030 * q / 6, .052 - .100 * q / 6) for q in range(7)], sc_, .0030); [_line(f"ks2{q}", hd, [(.036 + .0085 * q - .010, .030 - .028 * q - .004), (.036 + .0085 * q + .012, .030 - .028 * q + .004)], sc_, .0022) for q in range(3)]; hd = bpy.data.objects["headroot219"]; _line("ks3", hd, [(-.085 + .036 * q / 5, -.052 + .030 * q / 5) for q in range(6)], sc_, .0030)      # きず
    hr = bpy.data.objects["headroot220"]; n = 190; pm_ = mat("kw_punch", "#17130F", .55)      # パンチパーマ: 小さな丸い巻き毛をびっしり
    for q in range(n):
        z = 1 - 2 * (q + .5) / n; a = q * 2.399963; r_ = math.sqrt(1 - z * z); v = V3((r_ * math.cos(a), r_ * math.sin(a), z))
        if v.z > .42 or (v.y < .10 and v.z > -.35): fsphere(f"kpp{q}", .0165, V3((v.x * .122, v.y * .122 - .004, v.z * .130 + .004)), pm_, (1, 1, 1), hr)
def rizen():
    """リーゼント: 前へ長くつき出した髪（ひょう柄の人）"""
    hd = bpy.data.objects["headroot221"]; m = mat("kw_rz", "#17130F", .28); o = curve_line("rz1", [V3((0, .015 + .165 * q / 10, .128 + .034 * math.sin(math.pi * .62 * q / 10))) for q in range(11)], .046, m); o.parent = hd; o.scale = (1.45, 1, 1); e = o.data.splines[0].points if o.type == "CURVE" else None
    fsphere("rz2", .046, V3((0, .180, .128 + .034 * math.sin(math.pi * .62))), m, (1.45, .85, 1), hd); fsphere("rz3", .080, V3((0, .010, .100)), m, (1.18, 1.0, .72), hd); [fsphere(f"rz4{sx}", .046, V3((sx * .088, .035, .060)), m, (.55, 1.25, 1.0), hd) for sx in (-1, 1)]
kids_ = lambda o: [c_ for c_ in o.children_recursive]
if KOWA: borrow("shinseki3d.py", ["lathe"]); borrow("hachinin3d.py", ["koro"]); _a = set(bpy.data.objects); kowai_set(); KSET = [o for o in bpy.data.objects if o not in _a]; kowai_people(); rizen(); KTL = [light("kwL1", KO + V3((0, .02, 2.02)), 0, "#FFD99A", .10), light("kwL2", KO + V3((-1.30, 1.72, 1.75)), 0, "#FF3020", .22), light("kwL3", KO + V3((1.30, 1.72, 1.75)), 0, "#FF3020", .22), light("kwL4", KO + V3((-.55, -1.75, 1.95)), 0, "#9FB4FF", .45), light("kwL5", KO + V3((0, .02, .90)), 0, "#FFB060", .16)]; [setattr(o, "visible_camera", False) for o in KTL]      # 順に: 電灯・左右の赤・手前の弱い青・卓からの照り返し（顔を下から照らす）
def kowai(u, d, t):
    """客席の目: 向かいの親分がゆっくり顔を上げ、牌をたたきつける。電灯がゆれて、ちらつく"""
    hit = d * .40; k = ease(sg(u, 0, hit * .8)); dn = sg(u, hit - .16, hit); br = lambda j: .5 + .5 * math.sin(t * 1.9 + j); sh = math.exp(-7 * max(0, u - hit)) * (u >= hit)
    for i in KOWA: B = PEOPLE[f"c{i}"]["body"]; B["bow"] = 0; vis(FACES[200 + i]["base"], False); [vis(FACES[200 + i][q], False) for q in ("open", "arc", "brow")]; vis(FACES[200 + i]["eyes"], True); vis(FACES[200 + i]["frown"], True)
    q = PEOPLE["c19"]; B = q["body"]; q["root"].location = q["base"] + V3((0, .06, 0)); legs_pose(q, 1); w0, w1 = V3((.20, -.66, 1.42)), TB(.03, -.300, TOP + .050); h = V3(B["R"]["rest"]).lerp(w0, ease(sg(u, .05, hit - .20))).lerp(w1, dn * dn); pose_body(B, h, V3(B["L"]["rest"])); B["head"].rotation_euler[0] -= .34 * (1 - k) + .05; f = B["R"]["hand"]
    k3 = 1 - math.exp(-8 * max(0, u - hit)); KUCHI.location = q["root"].matrix_basis @ (V3(f.location) + V3((0, .040, .020))) if dn < 1 else KO + V3((-.03 + .02 * k3, .235 - .245 * k3, TOP + TT * 1.05)); KUCHI.rotation_euler = (math.radians(70) * (1 - dn), 0, math.pi * (1 + dn) + (.25 * (1 - k3) if dn >= 1 else 0))      # こちらへ、すべってくる
    q = PEOPLE["c21"]; q["root"].location = q["base"] + V3((.06, .40, 0)); q["root"].rotation_euler[2] = q["th"] + .30; legs_pose(q, 1); pose_body(q["body"], TB(.12, -.46, TOP + .045), TB(-.12, -.46, TOP + .045)); q["body"]["head"].rotation_euler[2] = .62; q["body"]["head"].rotation_euler[0] -= .10 + .03 * br(1)      # ひょう柄: 横の席から身を乗り出して、こちらをにらむ
    for i, x, th, j in ((20, -.72, .16, 0), (22, .46, -.13, 2)): upright(f"c{i}", (KO.x + x, KO.y + 1.40), math.pi + th, ((-.062, -.668, 1.035), (.062, -.655, .985)), 2 + 1.2 * br(j), "n"); k_ = 1.62 if i == 22 else 1.4; th_ = math.pi + th; r_ = PEOPLE[f"c{i}"]["root"]; r_.scale = (k_,) * 3; r_.location = V3((KO.x + x, KO.y + 1.40, 0)) - V3((.8 * k_ * math.sin(th_), -.8 * k_ * math.cos(th_), 0)) + V3((0, 0, (.50 if i == 22 else .36) - LEG_DROP * k_)); vis(FACES[200 + i]["base"], False); vis(FACES[200 + i]["frown"], True); PEOPLE[f"c{i}"]["body"]["head"].rotation_euler[0] -= .10
    fl = 1.0 - .55 * (.12 < u % 1.1 < .17) - .45 * sh
    for o, e in zip(KTL, (60, 24, 24, 16, 5)): o.data.energy = e * (fl if o in (KTL[0], KTL[4]) else 1)
    k2 = ease(sg(u, hit - .02, hit + .12)); tg = V3((0, -33.45, 1.27)).lerp(V3((0, -33.26, 1.20)), k2); cam.rotation_euler = (tg - cam.location).to_track_quat("-Z", "Y").to_euler(); cam_data.lens *= 1 + .50 * k2      # たたきつけた瞬間に、親分へぐっと寄る
    return V3((0, 0, -.014 * sh * math.sin(max(0, u - hit) * 20)))      # たたきつけた衝撃は、ひと沈みだけ（細かくゆらすと、映像の震えに見える）
if KOWA: KUCHI = bpy.data.objects.new("kuchi", deck_mesh("z7", BK_B)); add(KUCHI); KUCHI.scale = (1.6,) * 3; KSET.append(KUCHI)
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
if not FAST:
    n2 = set(bpy.data.objects); ND = V3((0, -4.02, 0)); bbox("nd1", (1.02, .50, .03), ND + V3((0, 0, .50)), WOODT, r=.05); [cyl_p(f"nd2{sx}", .020, .48, ND + V3((sx * .42, 0, .25)), STEEL) for sx in (-1, 1)]
    for k, (x, y, a) in enumerate(((-.22, .02, 6), (.20, .05, -9))): o = PAPER_.copy(); add(o); o.location = ND + V3((x, y, .5175 + k * .001)); o.rotation_euler = (0, 0, math.radians(a + 180)); o.scale = (.8,) * 3
    for x, y in ((.43, -.12), (-.02, -.14)): bbox(f"cal{x}", (.075, .115, .014), ND + V3((x, y, .524)), DARKS, (0, 0, .2), r=.1); bbox(f"cals{x}", (.060, .026, .003), ND + V3((x - .008, y + .036, .533)), pmat("lcd", "#B9CDA8", .3, .02), (0, 0, .2), r=.05); [bbox(f"calk{x}{q}", (.012, .012, .004), ND + V3((x - .020 + (q % 4) * .016 + .004 * (q // 4), y + .010 - (q // 4) * .018, .533)), M_WHITE if q % 4 < 3 else ORNG, (0, 0, .2), r=.2) for q in range(12)]
    NAY = [o for o in bpy.data.objects if o not in n2]
    COIN = cyl_p("coin", .046, .009, V3((0, 0, -60)), pmat("coin_g", "#E3B23C", .25, .03, metal=1.0))      # 500円玉（見やすいように少し大きい）
    n1 = set(bpy.data.objects); borrow("nenrei_rooms.py", ["tatami"]); borrow("hachinin3d.py", ["futon"]); FL = .40      # 「家」の絵（2026-12-24 作り直し）: 畳・こたつ・緑のマット・ふすま。床を上げて、卓をこたつの高さに見せる
    bbox("tatami", (6.5, 6.5, .012), V3((0, 0, FL - .004)), tatami("j2tatami"), r=.001); futon("h_fut", V3((0, 0, 0)), "#C4553F", "#E3B27A"); bpy.data.objects["h_fut"].scale = (.80, .80, 1); bbox("h_top", (.82, .82, .035), V3((0, 0, TOP - .026)), WOODT, r=.03); bbox("h_mat", (.70, .70, .006), V3((0, 0, TOP - .003)), FELTM, r=.01); h_e = pmat("h_ed", "#2E6B4A", .8, .02)
    for k_ in range(4): bbox(f"h_mr{k_}", (.72, .016, .016), Rz(k_) @ V3((0, -.352, TOP + .003)), h_e, (0, 0, k_ * math.pi / 2), r=.2)
    h_f, h_k, h_z = pmat("h_fsm", "#F6EEDC", .9, .02), pmat("h_kami", "#7A5638", .6, .03), pmat("h_zab", "#177083", .95, .04)
    for k_ in range(4): x_ = -1.38 + .92 * k_; bbox(f"h_fs{k_}", (.90, .03, 1.75), V3((x_, 1.62 + .02 * (k_ % 2), FL + .88)), h_f, r=.004); [bbox(f"h_fr{k_}{q_}", (.028, .04, 1.75), V3((x_ + q_ * .44, 1.61 + .02 * (k_ % 2), FL + .88)), h_k, r=.1) for q_ in (-1, 1)]; bbox(f"h_fb{k_}", (.90, .04, .05), V3((x_, 1.61 + .02 * (k_ % 2), FL + .03)), h_k, r=.1); cyl_p(f"h_ft{k_}", .035, .012, V3((x_ + (.34 if k_ % 2 else -.34), 1.60 + .02 * (k_ % 2), FL + .80)), h_k, None, (math.radians(90), 0, 0))
    bbox("h_fsb", (4.2, .02, 1.75), V3((0, 1.66, FL + .88)), h_k, r=.001); bbox("h_za2", (.62, .62, .09), V3((0, .86, FL + .045)), h_z, r=.35); IE = [o for o in bpy.data.objects if o not in n1]
    IEX = [o for o in bpy.data.objects if o.name.startswith(("tdspM", "tledM", "tkipM", "tkicM", "tboxM", "lid", "dice", "plate", "chM", "sdM")) and not (o.parent and o.parent.name.startswith("headroot"))]; [IEX.append(o) for e in TRAYS for o in e.children_recursive]
    PAPER2 = PAPER_.copy(); add(PAPER2); PAPER2.scale = (.55,) * 3; PAPER2.rotation_mode = "XYZ"
    CHF = {o.name: o.location.copy() for o in bpy.data.objects if o.name == "chF1"}
def at_base(nm):
    """席にもどす（座って、手は休み）"""
    q = PEOPLE[nm]; q["body"]["bow"] = 0; r0 = q["root"]; r0.scale = (SC1,) * 3; r0.location = q["base"]; r0.rotation_euler = (0, 0, q["th"]); legs_pose(q, 1); pose_body(q["body"], V3(q["body"]["R"]["rest"]))
def pull_chair(name, C, s, pull): bpy.data.objects[name].location = V3(C) + Rz(s) @ V3((0, -pull, 0))
def swing(g, D, v):      # 歩く時の腕（足と逆に、前後へ）
    a = .15 * min(1.0, v) * math.sin(math.pi * g / (D / max(1, round(D / .42)))); return V3((.178, -.775 - a, .91 + .25 * a * a)), V3((-.178, -.775 + a, .91 + .25 * a * a))
def stroll(nm, pts, g, v, face="smile", z=0.0):
    """道 pts を歩く（1.4倍。g＝進んだ道のり・v＝速さ）"""
    D = sum((b - a).length for a, b in zip(pts, pts[1:])); c, d = smooth_path(pts, min(.9999, g / D)); th = math.atan2(-d.x, d.y); q = upright(nm, (c.x, c.y), th, STAND_, 0, face); q["root"].location.z += z; legs_pose(q, 0, feet(g, D)); pose_body(q["body"], *swing(g, D, v))
HOPT = .32      # いすへ跳び乗る秒数
def come_sit(nm, pts, C, s, ch, u, t1, s0=0.0, pull=.50, face="smile"):
    """道 pts を歩いてきて（時刻 t1 に着く。s0＝始めに進んでいる道のり）、引いてあるいすの前に立ち、ぴょんと座って、いすごと卓へ寄る。C・s＝卓の中心と席。足が浮いたまま座ったり、いすを通り抜けたりしない"""
    q = PEOPLE[nm]; B_ = q["body"]; r0 = q["root"]; D = sum((b - a).length for a, b in zip(pts, pts[1:])); x = sg(u, 0, t1); g = s0 + (D - s0) * (1 - (1 - x) ** 1.6); v = 1.6 * (D - s0) / t1 * (1 - x) ** .6; c, d = smooth_path(pts, min(.9999, g / D)); tw = math.atan2(-d.x, d.y); th = tw + ((s * math.pi / 2 - tw + math.pi) % math.tau - math.pi) * ease(sg(u, t1 - .20, t1 + .08))
    t2 = t1 + .10; h = sg(u, t2, t2 + HOPT); sl = ease(sg(u, t2 + HOPT + .06, t2 + HOPT + .44)); k4 = 1.4 + (SC1 - 1.4) * h; seat = V3(C) + Rz(s) @ V3((0, -.8 + SHIFT - pull * (1 - sl), 0)); p = V3((c.x, c.y, 0)).lerp(seat, h); z = -LEG_DROP * 1.4 * (1 - h) - SIT_DROP * SC1 * h + .5 * 9.8 * HOPT ** 2 * h * (1 - h); B_["bow"] = 0
    r0.scale = (k4,) * 3; r0.rotation_euler = (0, 0, th); r0.location = V3((p.x, p.y, z)) - V3((.8 * k4 * math.sin(th), -.8 * k4 * math.cos(th), 0)); legs_pose(q, ease(h), feet(g, D) if x < 1 else None); B_["stand"] = h < .02; a, b = swing(g, D, v if x < 1 else 0); e = ease(h); pose_body(B_, a.lerp(V3(B_["R"]["rest"]), e), b.lerp(V3(B_["L"]["rest"]), e)); pull_chair(ch, C, s, pull * (1 - sl)); face_set(FACES, 200 + int(nm[1:]), face)
def chat(t):
    """セットの4人が、話したり笑ったりする（1人ずつ、ずらして動かす）"""
    for j, k_ in enumerate((8, 9, 10, 11)):
        B_ = PEOPLE[f"c{k_}"]["body"]; f = t * .95 + j * 1.9; g = max(0, math.sin(f)) ** 2; tk = math.sin(t * 5.2 + j) * g; R, L = V3(B_["R"]["rest"]), V3(B_["L"]["rest"])
        R, L = (R.lerp(V3((.20 + .03 * tk, -.62, 1.08 + .04 * tk)), g * .9), L) if j % 2 == 0 else (R, L.lerp(V3((-.20 - .03 * tk, -.62, 1.08 + .04 * tk)), g * .9)); pose_body(B_, R, L); B_["head"].rotation_euler[2] = .42 * math.sin(t * .9 + j * 2.1 + .6); B_["head"].rotation_euler[0] += .05 * math.sin(t * 2.2 + j); face_set(FACES, 200 + k_, "joy" if math.sin(f - .9) > .55 else "smile")
FPLAY, FWALL = (PLAY, walls(TOP)) if not FAST else (None, None)
def f_tiles(play):
    """フリーの卓の牌: 人がそろうまでは、山だけ"""
    P_t, Q_t = FPLAY if play else FWALL      # 毎コマ置き直す（「前と同じなら何もしない」にすると、描く順で絵が変わる）
    for i in range(136): o = bpy.data.objects[f"stF{i}"]; q = Quaternion(Q_t[i]); o.rotation_quaternion = q; o.location = FC + V3(P_t[i]) - q @ V3((0, 0, TT / 2))
def pay(u):
    """受付で、主人公が店員へ500円玉を手わたす（1試合ごと）"""
    v = V3((-.87, -.49, 0)).normalized(); n = V3((.49, -.87, 0)).normalized(); C = V3((-1.45, -4.62, 0)); a, b = C - n * .315, C + n * .315; cm = (.9, -3.2); g = ease(sg(u, .25, .72)); bk = ease(sg(u, 1.18, 1.62)); mid = lambda p, q: to_dir(p, V3(p).lerp(V3(q), .5) - v * .42)
    h0, h1 = V3(STAND_[0]), V3(STAND_[1]); A = upright("c18", a, mid(a, b), (h0, h1), 0); B = upright("c4", b, mid(b, a), (h0, h1), 0)
    loc = lambda q, w: q["root"].matrix_basis.inverted() @ w; M = (a + b) / 2 - v * .16 + V3((0, 0, .80)); qa, qb = loc(A, M + V3((0, 0, -.035))), loc(B, M + V3((0, 0, .025))); sa = "R" if qa.x > 0 else "L"; sb = "R" if qb.x > 0 else "L"
    for q, s_, w in ((A, sa, qa), (B, sb, qb)):
        r = h0 if s_ == "R" else h1; k = g * (1 - bk); hh = r.lerp(w, k); pose_body(q["body"], hh if s_ == "R" else h0, h1 if s_ == "R" else hh)
    def tip(q, s_, up):      # 指先（手のひらの上 up）の場所と、手の向き
        h = q["body"][s_]["hand"]; Q_ = q["root"].matrix_basis.to_quaternion() @ h.rotation_euler.to_quaternion(); return q["root"].matrix_basis @ V3(h.location) + Q_ @ V3((0, .052 * 1.4, 0)) + V3((0, 0, up)), Q_
    (p0, q0), (p1, q1) = tip(B, sb, -.012), tip(A, sa, .034); k = ease(sg(u, .92, 1.04)); COIN.location = p0.lerp(p1, k); COIN.rotation_mode = "QUATERNION"; COIN.rotation_quaternion = Euler((math.radians(-34), 0, to_dir((p0.x, p0.y), cm) + math.pi)).to_quaternion()      # 面をカメラの側へ少し起こす
NM = {i: f"c{i}" for i in range(23)}; SGE = {}; SUNG = []; KWL = []
if not FAST:
    borrow("shinseki3d.py", ["sungla"]); n2 = set(bpy.data.objects); [sungla(i) for i in KOWA if i != 21]; [setattr(e, "location", (0, 0, -.018)) for e in SGE.values()]; SUNG = [o for o in bpy.data.objects if o not in n2]
    for nm_, p_, c_, e_ in (("kwa", (-1.6, -4.6, .5), "#FF3B30", 60), ("kwb", (1.9, -2.3, 1.15), "#5B3BFF", 46), ("kwc", (0, -5.2, .35), "#FF7A50", 14)): o = light(nm_, V3(p_), 0, c_, .25); o["e"] = e_; KWL.append(o)
    LE0 = [(o, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT" and o not in KTL]
UKS = list(bpy.data.objects["uketsuke"].children_recursive) if SCENE == "jansoucut" else []      # 受付のカウンターと物（カメラがこの上に来る場面では、手前をふさぐので出さない）
GONE2 = [o for o in bpy.data.objects if o.name.startswith(("stH", "utH", "unH")) or o.name == "sdF2" or (o.parent and o.parent.name == "sdF2")] if SCENE == "jansoucut" else []; CHF3 = [o for o in bpy.data.objects if o.name.startswith(("chF3", "sdF3"))]; WARM0 = next((i_.default_value for n_ in WARM.node_tree.nodes for i_ in n_.inputs if i_.name in ("Strength", "Emission Strength") and i_.default_value > .5), 5.0)      # 奥の右の卓は、人が店員に回って1人になるので、空いた卓にする
def four(u, d, t, scary):
    """通路に並ぶ4人。scary＝腕を組んで、あごを引いてにらむ／そうでなければ、同じ並びで笑って手をふる"""
    for j, nm in enumerate(("c8", "c9", "c10", "c11")):
        p = ((-1.02, -.34, .34, 1.02)[j], (-3.72, -3.50, -3.50, -3.72)[j]); th = math.pi - (.22, .07, -.07, -.22)[j] * -1
        if scary: q = upright(nm, p, th, ((-.062, -.668, 1.035), (.062, -.655, .985)), 3 + 1.1 * math.sin(t * 1.9 + j), "n"); f = FACES[200 + int(nm[1:])]; vis(f["base"], False); vis(f["frown"], True); q["body"]["head"].rotation_euler[0] -= .10
        else:      # 両はしの2人は手をふり、まん中の2人は拍手（手が、となりの頭にかくれない）
            k = ease(sg(u, .15 + .09 * j, .50 + .09 * j)); a = .075 * math.sin(t * 8.5 + j); c_ = .020 + .060 * abs(math.sin(t * 8 + j)); H = {0: (V3((.25 + a, -.74, 1.45)), V3(STAND_[1])), 3: (V3(STAND_[0]), V3((-.25 - a, -.74, 1.45)))}.get(j, (V3((c_, -.545, 1.06)), V3((-c_, -.545, 1.06)))); q = upright(nm, p, th, [V3(x).lerp(y, k) + V3((g_ * .20, .16, 0)) * (math.sin(math.pi * k) * (j in (0, 3) and (y - V3(x)).length > .3)) for x, y, g_ in zip(STAND_, H, (1, -1))], 0, "joy" if j % 2 else "smile")      # 手は、外へふくらませて上げる（肩のすぐ横を通すと、腕の向きが1コマで変わる。拍手の2人は、まっすぐでよい）
def oshieru(u, d, t):
    """店員が、主人公の横にかがんで、卓の牌を指さして点数を教える"""
    p = (FC.x + .70, FC.y + .66); k = ease(sg(u, .20, .62)); wv = math.sin(t * 3.1); th = to_dir(p, (FC.x, FC.y - .10)); q = upright("c18", p, th, STAND_, 9 * k, "smile" if u < d * .52 else "joy"); iv = q["root"].matrix_basis.inverted(); h0 = V3(q["body"]["R"]["hand"].location); w_ = V3((FC.x + .20 + .025 * wv, FC.y + .20, TOP + .085 + .012 * wv)); pose_body(q["body"], h0.lerp(iv @ w_, k), V3((-.13, -.62, .92))); q["body"]["head"].rotation_euler[0] -= .16 * k      # 指は、卓の上の牌をさす
    B = PEOPLE["c4"]["body"]; B["head"].rotation_euler[2] = -.50 * ease(sg(u, .30, .65)) * (1 - ease(sg(u, d * .60, d * .74))); B["head"].rotation_euler[0] -= .10 * ease(sg(u, d * .66, d * .72)) * (1 - ease(sg(u, d * .80, d * .88))); face_set(FACES, 204, "n" if u < d * .55 else "joy")      # 店員を見る → 分かって、うなずく
def nayami(u, d, t):
    """4人で悩む: 電卓を打つ・頭をかく・紙を見くらべる・うつむく（だんだん疲れて、頭が下がる）"""
    tr = ease(u / d); w = lambda f, p=0: math.sin(t * f + p); C = ND + V3((0, 0, .5))
    for nm, x, y, deg, R, L in (("c8", -.84, .10, 12, (.10 + .012 * w(9), -.50, .96), (-.12, -.52, .95)), ("c9", -.31, .40, 9, (.17 + .02 * w(8), -.64, 1.34), STAND_[1]), ("c10", .31, .40, 12, (.055, -.60, 1.12), (-.10, -.56, 1.00)), ("c11", .84, .10, 14, (.06 + .02 * w(11), -.48, .95 + .012 * w(13)), (-.12, -.52, .95))):
        p = (ND.x + x, ND.y + y); q = upright(nm, p, to_dir(p, (x * .30, ND.y - .55)), (R, L), deg + 7 * tr + 2 * w(1.7, x * 5), "worry"); q["body"]["head"].rotation_euler[2] = .10 * w(1.9, x * 7)
def staff(u, d, t):
    """紙を持って頼む → 店員が両手を前に、申しわけなさそうにおじぎ"""
    a, b = (-.42, -3.98), (.42, -3.98); k = ease(sg(u, .12, .62)); f_ = V3((0, .14, 0)) * math.sin(math.pi * k); q = upright("c8", a, to_dir(a, (.22, -4.85)), (V3(STAND_[0]).lerp(V3((.10, -.54, 1.04)), k) + f_, V3(STAND_[1]).lerp(V3((-.10, -.54, 1.04)), k) + f_), 4 * k, "worry" if u > d * .62 else "smile"); PAPER2.parent = q["root"]; m_ = (V3(q["body"]["R"]["hand"].location) + V3(q["body"]["L"]["hand"].location)) / 2; PAPER2.location = m_ + V3((0, .035, .030)); PAPER2.rotation_euler = (math.radians(60), 0, math.pi)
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
    ("kowai",   0, G1, .5, ((.10, -35.70, 1.30), (0, -33.45, 1.27), 47), ((.02, -35.55, 1.24), (0, -33.45, 1.27), 48), 8.0, None),      # 想像の中の怖い雀荘（客席の目）: 暗い部屋・派手な柄シャツの4人・たたきつける牌
    ("greet",   0, G1, .5, ((1.35, -4.90, 1.62), (-1.80, -4.98, .98), 44), ((1.15, -4.91, 1.56), (-1.80, -4.98, .97), 45), 5.6, None),      # 入ってすぐの受付。店員2人がおじぎする
    ("suki",    0, G1, .5, ((-.10, -5.92, 1.42), (0, -3.60, 1.02), 30), ((.10, -5.86, 1.38), (0, -3.60, 1.02), 31), 5.6, None),      # 怖そうに見えた4人が、同じ並びで、笑って手をふる
    ("choose",  0, G1, .5, ((.0, -9.3, 5.5), (0, -1.75, .62), 49), ((.0, -9.0, 5.3), (0, -1.75, .62), 50), 8.0, None),
    ("free",    0, OT("free", .04), .7, ((.95, -9.55, .95), "guest", 50), ((.75, -9.25, .95), "guest", 54), 2.4, None),
    ("free2",   0, OT("free", .62), 1.0, ((-2.95, -5.15, 1.95), (-1.38, -3.05, .84), 40), ((-2.85, -5.00, 1.88), (-1.55, -2.80, .88), 42), 4.5, None),
    ("fill",    0, G1, .8, ((-1.55, -5.25, 2.45), (-2.15, -2.15, 1.00), 50), ((-1.65, -5.15, 2.38), (-2.20, -2.15, 1.00), 51), 4.0, None),      # 人が足りない卓に、店員が入る
    ("oshieru", 0, G1, .6, ((-3.85, -3.05, 2.05), (-1.42, -2.50, 1.00), 48), ((-3.75, -3.00, 1.98), (-1.42, -2.50, 1.02), 50), 4.5, None),      # 店員が、主人公の横で点数を教える
    ("pay",     0, G1, .8, ((.95, -3.25, 1.62), (-1.42, -4.62, .95), 46), ((.80, -3.34, 1.58), (-1.42, -4.62, .95), 47), 4.0, None),
    ("lasthan", 0, G1, .8, ((-4.05, -2.95, 2.45), (-1.80, -2.70, 1.00), 46), ((-4.02, -2.92, 2.38), (-1.76, -2.70, 1.02), 48), 3.4, None),
    ("moshi",   0, G1 + .6, .8, ((-3.75, -2.30, 2.30), (-1.68, -2.68, 1.05), 54), ((-3.65, -2.32, 2.20), (-1.68, -2.68, 1.07), 56), 3.4, None),
    ("set",     0, OT("set", .02), .8, ((1.35, -5.00, 2.15), (2.32, -2.15, .92), 44), ((1.45, -4.85, 2.08), (2.32, -2.15, .92), 45), 2.8, None),
    ("time",    0, OT("set", .55), .5, ((3.80, -4.36, 1.98), (2.35, -2.20, .94), 41), ((3.45, -4.20, 1.86), (2.35, -2.20, .94), 43), 4.5, None),
    ("talk",    0, OT("set", .30), .6, ((3.05, -4.85, 2.05), (2.30, -2.10, .98), 46), ((2.95, -4.75, 2.00), (2.30, -2.10, .98), 47), 2.8, None),
    ("home",    0, OT("hand", .30), 1.0, ((0, -.66, 1.72), (0, .20, .90), 50), ((0, -.63, 1.66), (0, .20, .90), 51), 6.0, None),
    ("auto",    0, TUP - .15, 1.0, ((.02, -.12, 3.38), (0, 0, .76), 78), ((.02, -.12, 3.34), (0, 0, .76), 79), 6.0, (.9, (0, 0, TOP + .05), .25)),
    ("dora",    0, TUP - .35, .02, ((.10, -1.00, 2.35), (0, -.02, .78), 46), ((.0, -.74, 1.86), (.020, -WY + .01, .79), 92), 8.0, (1.6, (-HALF + TW * 10.5, -WY, TOP + .05), .06)),
    ("sheet",   0, OT("set", .40), .5, ((1.62, -4.95, 1.62), (1.50, -2.85, .74), 50), ((1.58, -4.80, 1.56), (1.50, -2.85, .74), 52), 4.0, None),
    ("nayami",  0, G1, .5, ((.30, -5.90, 1.72), (0, -3.95, .92), 31), ((-.12, -5.84, 1.62), (0, -3.95, .93), 32), 5.6, None),      # 4人で、紙と電卓を囲んで悩む
    ("staff",   0, G1, .5, ((-.30, -5.85, 1.50), (0, -3.95, .95), 35), ((.05, -5.75, 1.46), (0, -3.95, .95), 36), 5.6, None),      # 店員に頼むが、おじぎで断られる
    ("clock",   0, G1, .5, ((.10, 2.35, 1.95), (0, RY1 - .1, 2.02), 66), ((.06, 2.60, 1.98), (0, RY1 - .1, 2.04), 72), 3.0, None),
    ("ap_disp", 0, OT("set", .40), .3, ((.06, -1.26, 1.80), (0, -.46, .73), 108), ((0, -1.185, 1.504), (0, -.515, .70), 108), 8.0, None),      # 試合のあと、手元の表示に出ている4人の点数へ寄る（表示は、斜めの側面の真ん中。jansou3d.py の score_panel）。表示が画面の幅の7割になる近さ＝数字が読める。ほかの3人は画面に入らない
    ("ap_end",  0, G1, .6, ((-.18, -6.05, 1.55), (0, -3.2, 1.38), 31), ((.12, -5.90, 1.52), (0, -3.2, 1.38), 32), 5.6, None),      # 締め: 4人と店員が通路に並んで、1位の人を囲んで喜ぶ
]
VO2 = {k: sum(d for _, d in L) + .06 * (len(L) - 1) for k, L in json.load(open(arg("--voice2", ""), encoding="utf-8"))}      # 長さは声に合わせる（声＋間）
from safe import WIDE      # 端が切れてもよいように、少し広めに撮る
PAUSE = {"night": .5, "kowai": .8, "suki": .5, "oshieru": .6, "greet": .7, "choose": .4, "free": .15, "free2": 1.1, "fill": .75, "pay": .6, "lasthan": .5, "moshi": .7, "record": .4, "time": .8, "talk": .4, "home": .5, "auto": .6, "dora": 1.0, "sheet": .3, "nayami": 1.2, "staff": 1.1, "ap_disp": .7, "clock": .4, "ap_end": 1.5}
SHOTS = [(s_[0], round(VO2.get(s_[0], 0) + PAUSE.get(s_[0], .42), 3)) + s_[2:] for s_ in SHOTS]; TS = [0.0]
for s_ in SHOTS: TS.append(TS[-1] + s_[1])
TIMEC = .12 + sum(d + .06 for _, d in dict(json.load(open(arg('--voice2', ''), encoding='utf-8')))['time'][:2])      # 「3時間で」と言い始める時刻
CUT_ = {}      # 途中でカメラを切り替える場面
OVER = [o for o in bpy.data.objects if o.name.startswith(("lpM", "si0", "si1", "si2", "si3"))]      # 真上から望遠で撮る時に、じゃまになる灯り（光は残す）
DORA = {}; FREE2 = ("fill", "oshieru", "pay", "lasthan", "moshi", "record"); STAND_ = ((.178, -.775, .91), (-.178, -.775, .91))
HERO = [V3((-3.4, -8.9, 0)), V3((-.6, -8.4, 0)), V3((0, -7.2, 0)), V3((0, -4.6, 0))]; HEROD = sum((b - a).length for a, b in zip(HERO, HERO[1:])); HERO2 = [V3((-.45, -4.42, 0)), V3((-1.05, -3.70, 0)), V3((FC.x + .80, -3.40, 0)), V3((FC.x + .80, FC.y, 0))]; FILLP = [FC + V3((1.55, 1.05, 0)), FC + V3((.85, .82, 0)), FC + V3((0, .80, 0))]
from koma import sim_koma
LEAN = 3.0      # 座る人の胴のかたむき（度）。場面の途中で変えるので、始めの値をここに書く（書かないと、前に描いたコマの値が残る）
HSIM = np.load(arg("--homesim", "")) if arg("--homesim", "") else None; HOMEH, HOMEZ = [], TOP + TT + .030      # HOMEH＝この場面だけ隠した物（次のコマの頭で戻す）・手の高さ（牌の上）
def home_mix(u):
    """家の手積み: 伏せた136枚を、4人の8つの手でガシャガシャかき混ぜる（牌の動きは home_sim.py の物理計算。手も同じ道を動く。2026-12-24 ユーザーの指摘「山や手牌が並んだまま回っている」）。
    手前の人の目で、こたつを見下ろす絵。手前と左右の人は、画面に入る腕だけを出す（短い腕は、画面の外の肩まで長くのばす）。店の物は全部かくす"""
    global LEAN
    import home_sim as HS; put(SETA, sim_koma(HSIM["pos"], HSIM["rot"], u * 30)); LEAN = 0.0; keep = set(IE) | set(SETA)
    for k_ in range(4): keep |= {o for o in PEOPLE[f"c{k_}"]["root"].children_recursive if k_ == 2 or o.name.startswith(("uarm", "farm", "elb", "hand", "fing", "thumb", "slv"))}
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE", "FONT", "SURFACE") and o not in keep and not o.hide_render: o.hide_render = True; HOMEH.append(o)
    for k_ in range(4):
        p4 = PEOPLE[f"c{k_}"]; B = p4["body"]; dy = HS.DY[k_]; p4["root"].location = p4["base"] + Rz(k_) @ V3((0, dy, 0)); legs_pose(p4, 1); B["lean_max"] = .16; w_ = [TB(x_, y_, HOMEZ + .006 * math.sin(u * 19 + k_ * 2 + q_)) - V3((0, dy, 0)) for q_, (x_, y_) in enumerate((HS.hand(k_, 1, u), HS.hand(k_, -1, u)))]; pose_body(B, *w_)
        for A, w in zip((B["R"], B["L"]), w_) if k_ != 2 else ():
            sx = A["sx"]; el = w + V3((.05 * sx, -.25, .10)); sh = el + V3((.03 * sx, -.26, .13)); set_limb(A["ua"], sh, el); set_limb(A["fa"], el, w); set_limb(A["slv"], sh, sh.lerp(el, .55)) if A.get("slv") else None; A["eb"].location = el; A["hand"].location = w; A["hand"].rotation_euler = (w - el).to_track_quat("Y", "Z").to_euler()
def pose2(t):
    DORA.clear()
    while HOMEH: HOMEH.pop().hide_render = False
    i = max(0, min(len(SHOTS) - 1, next((k for k in range(len(SHOTS)) if t < TS[k + 1]), len(SHOTS) - 1))); nm, d, o0, sp, A, B_, fs, spk = SHOTS[i]; u = t - TS[i]; k = u / d; k = 1 - (1 - k) ** 2.2
    if nm in CUT_ and u > CUT_[nm][0]: c0_, A, B_ = CUT_[nm]; k = 1 - (1 - (u - c0_) / (d - c0_)) ** 2.2
    if nm == 'dora': k = ease(sg(u, 0, d * .72))
    pose(o0 + u * sp); gp = V3((*smooth_path(HERO, min(.999, (1.15 + 1.25 * u) / HEROD))[0][:2], .92)) if not FAST else V3(); a, b = [[gp if x == 'guest' else V3(x) for x in q[:2]] for q in (A, B_)]; loc = a[0].lerp(b[0], k); tgt = a[1].lerp(b[1], k)
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = (A[2] + (B_[2] - A[2]) * k) * WIDE; cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = fs
    inside = max(abs(loc.x), abs(loc.y)) < .52 and loc.z < .78
    for o in CASE: o.hide_render = inside
    for o in CEIL: o.hide_render = loc.z > 2.8
    for o in OVER: o.visible_camera = loc.z <= 2.8      # カメラには映さず、照らす光は残す
    if not FAST:
        for k_ in (4, 8, 9, 10, 11, 17, 18): PEOPLE[f"c{k_}"]["body"]["bow"] = 0
        early = nm in ("night", "kowai", "greet", "suki", "choose", "free", "free2"); f_tiles(not early and nm != "fill"); vis(GONE2, False); PEOPLE["c15"]["root"].location = (0, 0, -60); [pull_chair(f"chF{s_}", FC, s_, .50 if early and s_ == 1 or s_ == 2 and (early or nm == "fill") else 0) for s_ in (1, 2)]
        if early: at_base("c5"); PEOPLE["c4"]["root"].location = (0, 0, -60)      # 主人公はまだ店に来ていない（始めから席にいると、あとで入ってくる場面とつながらない）
        clerk(True); PEOPLE["c18"]["root"].location = (0, 0, -60); q4 = PEOPLE["c4"]["root"]; q4.scale = (SC1,) * 3
        for k_ in (8, 9, 10, 11): face_set(FACES, 200 + k_, ("joy" if (k_ + int(u * 1.2)) % 2 else "smile") if nm in ("talk", "ap_end") else "smile" if nm in ("set", "time") else "worry" if nm in ("sheet", "nayami", "staff") else "n")
        for k_ in (8, 9, 10, 11): PEOPLE[f"c{k_}"]["root"].scale = (SC1,) * 3
        if nm == "ap_end":      # 卓から立って、通路でカメラの正面に並ぶ。1位の人（c9）が前で両手を上げ、ほかの3人と店員が拍手・手をふる
            for k_, x_, y_ in ((8, -1.16, -3.15), (9, 0, -3.62), (10, -.60, -3.05), (11, .60, -3.05), (17, 1.16, -3.15)):
                q_ = PEOPLE[f"c{k_}"]; k4 = 1.4; th = math.pi; r0 = q_["root"]; r0.scale = (k4,) * 3; r0.rotation_euler = (0, 0, th); w_ = .04 * math.sin(t * 9 + k_); c_ = .020 + .06 * abs(math.sin(t * 9 + k_)); hop = max((lambda x, T: 4 * .10 * x * (1 - x) if 0 < x < 1 else 0)((u - .3 - .09 * (k_ % 5) - q * .95) / .286, 0) for q in range(2)) * (k_ in (9, 10, 11))      # 跳ぶのは重力どおりの放物線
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
        top_ = nm in ("auto", "dora"); LEAN = 0.0 if top_ else 3.0; [pull_chair(f"chM{k_}", (0, 0, 0), k_, .20 if top_ else 0) for k_ in range(4) if f"chM{k_}" in bpy.data.objects]      # 真上の絵では、人といすを一緒に下げる（人だけ下げると、ひざが座面にめり込む）
        for k_ in range(4):      # 真上の絵では、4人を卓から少し離して背すじを伸ばす（頭が卓にかぶさって、牌が見えなくなるため）
            q_ = PEOPLE[f"c{k_}"]; q_["root"].location = q_["base"] + (Rz(k_) @ V3((0, -.20, 0)) if top_ else V3((0, 0, 0)))
            if top_: legs_pose(q_, 1); pose_body(q_["body"], V3(q_["body"]["R"]["rest"]))
        if nm == "choose": [setattr(o, "hide_render", True) for o in FRONT]
        if nm in ("kowai", "suki"): PEOPLE["c17"]["root"].location = (0, 0, -60)      # うしろに立つと、前の人の「耳」や「髪」に見える
        if nm == "free": stroll("c4", HERO, 1.15 + 1.25 * u, 1.25, z=-.03)      # 車道の高さは -.03
        if nm == "free2": come_sit("c4", HERO2, FC, 1, "chF1", u, 1.05, .70); q_ = PEOPLE["c17"]["root"]; upright("c17", (FC.x + 1.55, FC.y + 1.05), to_dir((FC.x + 1.55, FC.y + 1.05), (FC.x + .6, FC.y)), ((.030, -.640, .885), (-.030, -.640, .885)), 0, "smile")
        if nm in ("set", "time", "talk"): chat(t)
        if nm == "sheet": [pose_body(PEOPLE[f"c{k_}"]["body"], V3(PEOPLE[f"c{k_}"]["body"]["R"]["rest"])) for k_ in (8, 9, 10)]
        LEAN = 3.0; q7 = PEOPLE["c7"]; p_ = PEOPLE["c17"]; r0 = p_["root"]; q7["root"].location = q7["base"] + V3((0, 0, -60))      # この席は、はじめから空いている（店員が入る）
        if nm == "fill": come_sit("c17", FILLP, FC, 2, "chF2", u, .95, .30)      # 1席空いた卓（カメラに顔が向く奥の席）へ、店員が歩いてきて座る。そのあとの場面では、店員は座ったまま
        elif nm in FREE2: p_["body"]["bow"] = 0; r0.scale = (SC1,) * 3; r0.location = q7["base"]; r0.rotation_euler = (0, 0, q7["th"]); legs_pose(p_, 1); pose_body(p_["body"], V3(p_["body"]["R"]["rest"])); face_set(FACES, 217, "smile")
        if nm in ("oshieru", "lasthan", "moshi"): PEOPLE["c5"]["root"].location = (0, 0, -60)      # 手前の席の人といすは、カメラの前なので出さない（頭が画面の3分の1をこえて、卓をかくす）
        elif not early and nm != "pay": at_base("c5")
        vis(CHF3, nm not in ("oshieru", "lasthan", "moshi"))
        if nm in ("lasthan", "moshi"):      # カメラの側の手（左手）を上げる。もしラス＝あごに手を当てて、迷う
            B = PEOPLE["c4"]["body"]; R0_, L0_ = V3(B["R"]["rest"]), V3(B["L"]["rest"]); k_ = ease(sg(u, .30, .70))
            if nm == "lasthan": pose_body(B, R0_.lerp(V3((.46 + .05 * math.sin(t * 8) * k_, -.56, 1.42)), k_), L0_); face_set(FACES, 204, "joy" if k_ > .5 else "smile")
            else: pose_body(B, R0_.lerp(V3((.020, -.600, 1.185)), k_), L0_); B["head"].rotation_euler[2] = .20 * math.sin(u * 2.6); B["head"].rotation_euler[1] = .14 * k_; face_set(FACES, 204, "worry" if k_ > .4 else "n")
        COIN.location = (0, 0, -60); PAPER_.rotation_euler = (0, 0, math.radians(-7)); PEOPLE["c4"]["root"].scale = (SC1,) * 3 if nm not in ("greet", "free", "free2") else PEOPLE["c4"]["root"].scale
        if nm not in ("sheet", "ap_end", "nayami", "staff", "kowai", "suki") and abs(PEOPLE["c11"]["root"].scale[0] - SC1) > 1e-6: PEOPLE["c11"]["root"].scale = (SC1,) * 3
        vis(UKS, nm != "free2"); vis(NAY, nm == "nayami"); vis([PAPER2], nm == "staff")
        vis(GONE, False); vis(SUNG, nm == "kowai"); vis(KSET, nm == "kowai"); [setattr(o.data, "energy", 0) for o in KTL]
        for i_ in KOWA: PEOPLE[f"c{i_}"]["root"].location = (0, 0, -60)
        for j, k_ in enumerate((22, 20, 19) if KOWA else ()):      # めがねの光は、1人ずつ順に（最後が親分）
            kx = math.sin(math.pi * sg(u, .35 + .22 * j, .70 + .22 * j)) if nm == "kowai" else 0
            for o in SGE[k_].children:
                if o.name.startswith("sgk"): o.hide_render = kx < .02; o.delta_scale = (max(.01, kx),) * 3
        for n_ in WARM.node_tree.nodes:      # 想像の怖い店では、灯りの板も暗く
            for i_ in n_.inputs:
                if i_.name in ("Strength", "Emission Strength"): i_.default_value = WARM0 * (.04 if nm == "kowai" else 1)
        for o, e0 in LE0:      # 想像の場面だけ、店の明かりを落として、赤と紫の光にする
            if nm == "kowai": o.data.energy = o["e"] if o in KWL else o.data.energy * .06 if any(o.data == L for L, _ in LAMPS) else e0 * .06
            elif not any(o.data == L for L, _ in LAMPS): o.data.energy = 0 if o in KWL else e0
        sc.view_settings.exposure = -.35 if nm in ("night", "free") else -.42 if nm == "home" else 0 if nm == "kowai" else .28      # 白い店の中は明るく、昼の外は白くとばさない
        w.node_tree.nodes["Background"].inputs[1].default_value = .03 if nm == "kowai" else 1.0; moon.energy = 0 if nm == "kowai" else 2.6
        if nm == "suki": four(u, d, t, False)
        if nm == "kowai": cam.location = cam.location + kowai(u, d, t)
        if nm == "oshieru": oshieru(u, d, t)
        if nm == "nayami": nayami(u, d, t)
        if nm == "staff": staff(u, d, t)
        if nm == "pay": pay(u)
        if nm == "night":      # 主人公が、店の前へ歩いてきて、看板を見上げる
            q_ = PEOPLE["c4"]; a0, a1 = V3((-.95, -8.70, 0)), V3((.30, -7.95, 0)); x_ = min(1, (.15 + .85 * u / (d * .78))); s_ = 1 - (1 - x_) ** 2; v_ = 2 * (1 - x_) * .85 / (d * .78) * (a1 - a0).length; p = a0.lerp(a1, s_); th = to_dir(a0, a1) * (1 - ease(sg(x_, .6, 1))) + to_dir(p, (-.1, -6)) * ease(sg(x_, .6, 1)); B = q_["body"]
            upright("c4", p, th, STAND_, 0, "n"); D_ = (a1 - a0).length; tn_ = sg(x_, .6, 1); legs_pose(q_, 0, feet(s_ * D_, D_)); q_["root"].location.z -= .03; pose_body(B, *swing(s_ * D_, D_, v_)); B["head"].rotation_euler[0] += .30 * ease(sg(u, d * .62, d * .92))
        for o in bpy.data.objects:
            if o.name.startswith(("chS3", "sdS3")): o.hide_render = nm == "sheet"
        if nm in ("auto", "dora"): LID.location.z = TOP; bpy.data.objects["lidp"].hide_render = True      # 山がせり上がる絵では、ふたはもう閉まっている
        vis(IE, nm == "home"); vis([o for o in IEX if not o.name.startswith(("plate", "lidp"))], nm != "home"); vis([o for o in IEX if o.name.startswith(("plate", "lidp"))], False) if nm == "home" else kicha("M", "南" if nm == "ap_disp" else "東")      # 出口の板とふたの柱は、pose() が毎コマ決める
        if nm == "home": home_mix(u)
        h = 7.2 + (u * 14 / 60 if nm == "clock" else 0); HANDS[0].rotation_euler = (0, math.tau * h / 12, 0); HANDS[1].rotation_euler = (0, math.tau * h, 0)
        if nm == "sheet": write(u, t)
        else:
         wr = V3((.05 + .035 * math.sin(t * 9), .02 + .012 * math.sin(t * 23), 0)) if False else V3((.19, .05, 0)); PEN.location = PAPER_.location + wr + V3((0, 0, .005)); PEN.rotation_euler = (math.radians(90), 0, math.radians(-20))      # 鉛筆は、持つ手が無い所では必ず寝かせる（ひとりで立って書かない）
    if nm in ("dora", "ap_disp") and not FAST: PEOPLE["c0"]["root"].location = (0, 0, -60); vis([o for o in bpy.data.objects if o.name.startswith(("chM0", "sdM0") + (("tledM0",) if nm == "dora" else ()))], False)      # 手前の人といすは、カメラの前なので出さない。ドラを見せる絵では、手前の表示の数字も消しておく（画面の下で、数字が半分に切れる）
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
    if not FAST:
        for s_ in range(4): v = wc(sc, cam, bpy.data.objects[f"tledM0{s_}"].matrix_world.translation); o[f"d{s_}"] = [round(v.x, 3), round(1 - v.y, 3)]
    if DORA: v = wc(sc, cam, DORA["p"]); o["dora"] = [round(v.x, 3), round(1 - v.y, 3)]
    return o
if "--list" in sys.argv: print([(s_[0], round(TS[i], 2)) for i, s_ in enumerate(SHOTS)], TS[-1])
from onaji import onaji, Modosu      # どの順に描いても、同じ秒は同じ絵にする（毎コマ、始めの形に戻してから作る。onaji.py）
if not arg("--nomd", ""): MD = Modosu(PEOPLE, (HOMEH, DORA), globals()); pose2 = MD.wrap(pose2)
if not FAST:      # 端が切れても、人と字が途中で切れない画角（framefit.py。場面ごとに1回だけ計算して、fit*.json に残す）
    from framefit import Fit, rect_of
    NOWN = [""]; on_ = lambda *k: lambda: NOWN[0] in k
    def _posen(t): NOWN[0] = pose2(t); return NOWN[0]
    FIT = Fit(sc, cam, PEOPLE, texts={"看板": rect_of(bpy.data.objects["sign1"], on=on_("night")), "はじめての方も": rect_of(bpy.data.objects["hfudat"], on=on_("night")), "喧嘩上等": rect_of(bpy.data.objects["kwg2"], on=on_("kowai")), "卓に出ている点数": rect_of(*[bpy.data.objects[f"tledM0{s_}"] for s_ in range(4)], on=on_("ap_disp"))})
    UE = ("c0", "c1", "c2", "c3"); FITO = {"ap_end": dict(must=("c8", "c9", "c10", "c11", "c17"), top=.432), "suki": dict(must=("c8", "c9", "c10", "c11")), "sheet": dict(must=("c11",)), "auto": dict(must=(), hide=UE), "home": dict(must=("c2",), free=tuple(k_ for k_ in PEOPLE if k_ != "c2")), "dora": dict(must=(), hide=UE), "ap_disp": dict(must=(), hide=("c0",))}      # 真上から卓だけを見せる絵では、4人を出さない（頭が端で切れて、卓も小さくなる）
    FIT.plan([(s_[0], TS[i], TS[i + 1]) for i, s_ in enumerate(SHOTS)], _posen, OUT, FITO, part=arg("--fit_only", ""))
    if arg("--fit_only", ""): sys.exit(0)
only = arg("--frames", ""); NF2 = int(TS[-1] * FPS); nm2i = {s_[0]: i for i, s_ in enumerate(SHOTS)}
todo = eval(only, {"range": range, "NF": NF2, "S": lambda k, u=.6: int((TS[nm2i[k]] + SHOTS[nm2i[k]][1] * u) * FPS)}) if only else range(NF2)
json.dump(dict(fps=FPS, shots=[dict(key=s_[0], t=[TS[i], TS[i + 1]], old=s_[2], speed=s_[3]) for i, s_ in enumerate(SHOTS)], drop=T6, rb=RB, up=TUP, btn=TBTN), open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
import time
import koma; koma.hon(arg, OUT, FPS, todo, lambda t: pose2(t) if FAST else (_posen(t), FIT.apply(t))[0], lambda: {**heads(), "_cut": FIT.cut()} if not FAST else {}, None if FAST else lambda: bodies_check(PEOPLE))      # --onaji・--yure（描く前の確かめ）と、--times（本番）は、ここで終わる
for f in ([todo] if isinstance(todo, int) else todo):
    fp = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(fp): continue
    t0 = time.time(); nm = pose2(f / FPS) if FAST else _posen(f / FPS); (None if FAST else FIT.apply(f / FPS)); json.dump({**heads(), "_cut": FIT.cut()} if not FAST else {}, open(fp[:-4] + ".json", "w")); (None if FAST else bodies_check(PEOPLE)); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, nm, round(time.time() - t0, 1), flush=True)
print("DONE", flush=True)

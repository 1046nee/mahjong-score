# -*- coding: utf-8 -*-
"""「全自動卓は、困りごとで進化した」（docs/video-sokode.md の7）の、構成を確かめる静止画。scene.py --scene rekishi。店・卓の中は jansoucut3d.py（jansou3d.py）のまま使う。
--mag <magjan_sim.py の npz>。--frames に場面の名前をカンマで並べる（無ければ全部）。どの卓も模型で、実在の機種の形・名前は出さない
"""
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jansoucut3d.py"), encoding="utf-8").read(); exec(compile(_s[:_s.index('if "--list" in sys.argv')], "jansoucut3d.py", "exec"))
nm2i = {s_[0]: i for i, s_ in enumerate(SHOTS)}; PROPS = {}
def prop(keys, f):
    a = set(bpy.data.objects); f()
    for k in keys: PROPS.setdefault(k, []).extend(o for o in bpy.data.objects if o not in a)
borrow("hachinin3d.py", ["fit"])
def big(tx, x, y, z, s, m, rot=(0, 0, 0)): return text3d("bt" + tx + str(x), tx, V3((x, y, z)), s, m, rot, .0006)
WH, BR, CU, DIRT = pmat("r_wh", "#FAF8F0", .35, .02), pmat("r_red", "#D9362E", .4, .02), pmat("r_cu", "#D98A4A", .25, .05, metal=1.0), pmat("r_dirt", "#6B4A2A", .95, .2, 40, .1); GLB, GLG = glow("r_blue", "#5CC8FF", 6), glow("r_green", "#4CFF9A", 6); LED_ = glow("r_led", "#FF4A3A", 5)
MAG_ = np.load(arg("--mag", "")); MF = int(3.0 * 30)      # 3秒の所＝表と裏が半分くらい混ざっている
def magjan():
    d = DECK[:]; random.Random(8).shuffle(d); bk = mat("r_or", "#EC963E", .35)
    for i in range(136):
        o = bpy.data.objects.new(f"mg{i}", deck_mesh(d[i], bk)); add(o); o.rotation_mode = "QUATERNION"; p, y, f = MAG_["pos"][MF, i], MAG_["yaw"][MF, i], MAG_["flip"][MF, i]; q = Quaternion((0, 0, 1), float(y)) @ Quaternion((0, 1, 0), math.pi * float(f)); o.rotation_quaternion = q; o.location = V3((p[0], p[1], TOP + p[2] + TT / 2 + .001)) - q @ V3((0, 0, TT / 2))
prop(["han"], magjan)
prop(["han", "naka", "dice0"], lambda: [bbox(f"rim{j}", s_, V3((x, y, TOP + .003)), pmat("old_wd", "#7A4E2E", .45, .25, 10, .3, dark="#54341D"), r=.06) for j, (s_, x, y) in enumerate((((1.02, .136, .012), 0, -.442), ((1.02, .136, .012), 0, .442), ((.136, .75, .012), -.442, 0), ((.136, .75, .012), .442, 0)))] + [bbox(f"rims{j}", s_, V3((x, y, TOP - .064)), pmat("old_wd", "#7A4E2E", .45, .25, 10, .3, dark="#54341D"), r=.06) for j, (s_, x, y) in enumerate((((1.024, .012, .136), 0, -.508), ((1.024, .012, .136), 0, .508), ((.012, 1.024, .136), -.508, 0), ((.012, 1.024, .136), .508, 0)))])      # 昔の卓は、木のふち
OLD = ("te", "ikasama", "han", "naka", "dice0")      # 昔の卓: 点数の表示・ボタン・真ん中のふたが無い
prop(["te", "ikasama", "han", "naka", "dice0", "yogore", "tenari"], lambda: bbox("cover", (.745, .745, .004), V3((0, 0, TOP - .0005)), FELTM, r=.002))      # ふたと山の口のない、昔の卓に見せる
def tumi():
    for k in range(17):
        for l in range(2):
            if k < 11 or (l == 0 and k < 14):
                o = bpy.data.objects.new(f"nk{k}{l}", deck_mesh("m1", BK_B)); add(o); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Q180; o.location = V3((-HALF + TW * (k + .5), -.20, TOP + TT * (l + 1) + .001))
    r = random.Random(2)
    for i in range(70): a = r.random() * 6.28; q_ = .05 + .11 * r.random(); o = bpy.data.objects.new(f"nr{i}", deck_mesh("m1", BK_B)); add(o); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Quaternion((0, 0, 1), r.random() * 6.28) @ Q180; g = (i % 10, i // 10); o.location = V3((-.17 + g[0] * .038 + r.gauss(0, .002), -.09 + g[1] * .042 + r.gauss(0, .002), TOP + TT + .001))
prop(["naka"], tumi)
def dice():
    for k, (x, y, z, a) in enumerate(((.05, -.02, .010, .4), (-.04, .03, .010, 1.2))):
        bbox(f"dd{k}", (.038, .038, .038), V3((x, y, TOP + .020)), WH, (0, 0, a), r=.14)
        for dx, dy in ((0, 0),) if k else ((-.009, -.009), (.009, .009), (-.009, .009), (.009, -.009)): c, s_ = math.cos(a), math.sin(a); fsphere(f"dp{k}{dx}{dy}", .0042 if not k else .0065, V3((x + dx * c - dy * s_, y + dx * s_ + dy * c, TOP + .0385)), BR if k else M_WIRE, (1, 1, .3))
    bbox("dhole", (.40, .050, .003), V3((0, .17, TOP + .003)), pmat("r_blk", "#050505", .9), r=.1)
prop(["dice0"], dice)
def stick(x, y, z, a=0.0, L=.30, m=None): bbox(f"sk{x}{y}", (L, .022, .012), V3((x, y, z)), m or WH, (0, 0, a), r=.4); [fsphere(f"skd{x}{y}{k}", .0052, V3((x + (k - 2) * .013 * math.cos(a), y + (k - 2) * .013 * math.sin(a), z + .0062)), BR, (1, 1, .3)) for k in range(5)]
def yogore():
    for k, y in enumerate((.10, .0, -.10)): stick(0.001 * k, y, TOP + .012, .06 * (k - 1), .34)
    bbox("ic", (.050, .0235, .0132), V3((.095, -.10, TOP + .0122)), pmat("ic_b", "#17352A", .35, .05), (0, 0, .06), r=.1); bbox("ic2", (.022, .014, .0145), V3((.095, -.10, TOP + .0122)), GLG, (0, 0, .06), r=.1)      # 手前の1本だけ、中のICチップが見える
    for k in range(3): o = ring_mesh(f"icw{k}", .030 + .018 * k, .033 + .018 * k, TOP + .022, GLG); o.location = V3((.095, -.10, 0))
    r = random.Random(5)
    for k in range(26): fsphere(f"yg{k}", r.uniform(.004, .011), V3((r.uniform(-.15, .15), (.10, 0)[k % 2] + r.uniform(-.006, .006) + 0, TOP + .017)), DIRT, (1.7, .8, .25))
prop(["yogore"], yogore)
def tenari():
    bbox("pn", (.46, .19, .018), V3((0, -.10, TOP + .009)), DARKS, (math.radians(8), 0, 0), r=.06); bbox("pns", (.24, .075, .004), V3((-.085, -.075, TOP + .023)), RUBBER, (math.radians(8), 0, 0), r=.04); big("25000", -.085, -.0755, TOP + .0265, .14, LED_, (math.radians(8), 0, 0))
    for k, (t_, c) in enumerate((("リーチ", "#E75620"), ("支払い", "#177083"))): bbox(f"pb{k}", (.115, .040, .012), V3((.135, -.050 - k * .052, TOP + .028 - k * .007)), pmat("pb" + c, c, .35, .03), (math.radians(8), 0, 0), r=.2); big(t_, .135, -.051 - k * .052, TOP + .0352 - k * .007, .050, WH, (math.radians(8), 0, 0))
prop(["tenari"], tenari)
# 1つの卓が、困りごとのたびに姿を変えていく: 全自動（真ん中はただのふた）→ サイコロのケース → 点数の表示（2026-12-23）
CASE_ = [o for o in bpy.data.objects if o.name.startswith(("lidcM", "lidfM", "lid3M", "diceM", "lidwM", "lidbM"))]; NODISP = ("op", "zen", "dice1")
# 名前が lid で始まる物のうち、まぶた（lid211 など。頭の子）は除く
HIDE = [o for o in bpy.data.objects if o.name.startswith(("lid", "dice", "plate")) and not (o.parent and o.parent.name.startswith("headroot"))]; NEWP = [o for o in bpy.data.objects if o.name.startswith(("tdspM", "tledM", "tkipM", "tkicM", "tboxM"))]; CVW, CVB = ([o for o in bpy.data.objects if o.name.startswith(k)] for k in ("tcvwM", ("tcvbM", "tcvkM")))      # CVW / CVB＝表示の窓・点棒箱と起家札の穴をふさぐふた
def folk(face, *n):      # 主役の卓の4人
    for k in range(4): PEOPLE[f"c{k}"]["root"].location = PEOPLE[f"c{k}"]["base"] if k in n else (0, 0, -60); face_set(FACES, 200 + k, face)
T_ = lambda k, u=.6: TS[nm2i[k]] + SHOTS[nm2i[k]][1] * u
def inner(k, u): pose(OT(k, u)); cam_data.lens *= .92; return "in"
TOPV = ((.0, -.10, 3.40), (0, .0, .76), 80, 8)
#        (前の動画の時刻, 出す人, 表情, カメラ, 卓の牌を隠すか)
STILL = {"op": (T_("auto", .62), (1, 2, 3), "n", ((.0, -1.62, 2.02), (0, .16, .86), 46, 7), False), "nokori": (T_("nayami", .55), (), None, None, False), "ap_end": (T_("suki", .85), (), None, None, False), "te": (T_("home"), (0, 1, 2, 3), "n", TOPV, False), "ikasama": (T_("home"), (0, 1, 2, 3), "n", ((-.05, -2.75, 2.05), (0, -.05, .90), 46, 5.6), False), "han": (T_("choose"), (), "n", ((0, -.62, 2.05), (0, -.02, .76), 62, 8), True),
         "naka": (T_("choose"), (1, 2, 3), "worry", ((0, -1.85, 1.95), (0, .06, .84), 46, 6), True), "zen": (T_("auto", .9), (0, 1, 2, 3), "smile", TOPV, False), "flip": ("flip", .92), "dice0": (T_("choose"), (1, 2, 3), "worry", ((.17, -1.42, 1.60), (.20, .16, .86), 48, 6), True), "dice1": (T_("ap_disp", .5), (), "n", ((.16, -.42, 1.10), (0, 0, TOP), 60, 5), False),
         "suck": ("suck", .55), "sticks": (T_("ap_disp", .5), (1, 2, 3), "smile", ((.12, -1.10, 1.30), (.10, -.20, .78), 50, 6), False), "yogore": (T_("choose"), (), "n", ((.10, -.50, 1.22), (0, -.01, .76), 62, 8), True), "tenari": (T_("choose"), (), "n", ((-.03, -.62, 1.30), (0, -.09, .77), 70, 8), True), "hai": (T_("dora", .97), (0, 1, 2, 3), "smile", TOPV, False)}
def still(nm):
    S_ = STILL[nm]
    if len(S_) == 2: [vis(L, False) for L in PROPS.values()]; vis(HIDE, True); inner(*S_); bpy.context.view_layer.update(); return
    if S_[3] is None:      # 店の動画の場面を、そのままのカメラで（残った困りごと＝4人で紙を囲む／締め＝4人が笑って手をふる）
        [vis(L, False) for L in PROPS.values()]; vis(HIDE, True); vis(NEWP, True); vis(SETA, True); vis([o for e in TRAYS for o in e.children_recursive], True); pose2(S_[0]); bpy.context.view_layer.update(); return
    t, who, fc, (loc, tgt, lens, fs), hid = S_; pose2(t); [vis(L, False) for L in PROPS.values()]; vis(PROPS.get(nm, ()), True); vis(HIDE, not hid and nm not in OLD); vis(NEWP, nm not in OLD); kicha("M", "東") if nm not in OLD else None; vis(CVB, nm in OLD); vis(CVW, nm in OLD + NODISP); vis(CASE_, not hid and nm not in OLD + ("op", "zen")); vis([o for o in NEWP if o.name.startswith(("tdspM", "tledM"))], nm not in OLD + NODISP); vis(SETA, not hid); vis([o for e in TRAYS for o in e.children_recursive], not hid)
    if hid or nm in ("op", "dice1", "ikasama", "sticks"): folk(fc, *who); [pull_chair(f"chM{k}", (0, 0, 0), k, 0) for k in range(4)]
    vis([o for o in bpy.data.objects if o.name.startswith(("chM0", "sdM0"))], nm not in ("op", "naka", "dice0", "sticks"))
    if nm == "ikasama": face_set(FACES, 202, "joy"); q = PEOPLE["c2"]; pose_body(q["body"], TB(.12, -.30, TOP + .07), None)
    loc, tgt = V3(loc), V3(tgt); cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = lens * WIDE; cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = fs
    for o in CEIL: o.hide_render = loc.z > 2.8
    for o in OVER: o.visible_camera = False
    bpy.context.view_layer.update(); bodies_check(PEOPLE)
from bpy_extras.object_utils import world_to_camera_view as _wc
for nm in (arg("--frames", "") or ",".join(STILL)).split(","):
    still(nm); o = {}
    for k in range(19):
        v = _wc(sc, cam, PEOPLE[f"c{k}"]["body"]["head"].matrix_world.translation + V3((0, 0, .26)))
        if v.z > 0 and 0 < v.x < 1 and 0 < v.y < 1: o[f"c{k}"] = [round(v.x, 3), round(1 - v.y, 3)]
    if nm == "op": v = _wc(sc, cam, V3((0, -.02, TOP))); o["x"] = [round(v.x, 3), round(1 - v.y, 3)]      # ×を重ねる場所＝卓の真ん中
    fp = os.path.join(OUT, nm + ".png"); json.dump(o, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", nm, flush=True)

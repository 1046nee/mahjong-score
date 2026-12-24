# -*- coding: utf-8 -*-
"""「もし雀荘で働くなら」（docs/video-sokode.md の8）。scene.py --scene hataraku。店と人は jansoucut3d.py のまま使う。
今は**構成を確かめる静止画だけ**（場面ごとに1枚）。--frames に場面の名前をカンマで並べる（無ければ全部）。出力は <名前>.png と、頭の場所の <名前>.json
"""
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jansoucut3d.py"), encoding="utf-8").read(); exec(compile(_s[:_s.index('if "--list" in sys.argv')], "jansoucut3d.py", "exec"))
from bpy_extras.object_utils import world_to_camera_view as _wc
PROPS = {}
def prop(key, f):
    """場面 key の時だけ出す小物"""
    a = set(bpy.data.objects); f(); PROPS.setdefault(key, []).extend(o for o in bpy.data.objects if o not in a)
def facing(p, q): return math.atan2(-(q[0] - p[0]), q[1] - p[1])
def root_at(nm, p, th, k4): r = PEOPLE[nm]["root"]; r.scale = (k4,) * 3; r.rotation_euler = (0, 0, th); r.location = V3((p[0], p[1], 0)) - V3((.8 * k4 * math.sin(th), -.8 * k4 * math.cos(th), 0)) + V3((0, 0, -LEG_DROP * k4))
def stand(nm, p, th, hands=None, face="smile", bow=0.0, turn=0.0, walk=None):
    """立たせる。bow＝前へ倒す角度（度）。手の場所は体の中の座標（倒した分も一緒に回る）"""
    q = PEOPLE[nm]; B = q["body"]; root_at(nm, p, th, 1.4); legs_pose(q, 0, walk); a = math.radians(bow); B["bow"] = a; B["torso_rx"] -= a; C_ = V3((0, -.80, HIP_Z)); R_ = Quaternion((1, 0, 0), -a); h = [C_ + R_ @ (V3(x) - C_) for x in (hands or STAND_)]; pose_body(B, *h)
    B["head"].rotation_euler[0] -= a * .7; B["head"].rotation_euler[2] = turn; face_set(FACES, 200 + int(nm[1:]), face)
def sit_as(nm, other, face="n", hand=None, turn=0.0):
    """other の席に座らせる"""
    q, o = PEOPLE[nm], PEOPLE[other]; q["body"]["bow"] = 0; q["root"].scale = (SC1,) * 3; q["root"].rotation_euler = (0, 0, o["th"]); q["root"].location = V3(o["base"]); legs_pose(q, 1); pose_body(q["body"], V3(hand or q["body"]["R"]["rest"])); q["body"]["head"].rotation_euler[2] = turn; face_set(FACES, 200 + int(nm[1:]), face)
def away(*n):
    for x in n: PEOPLE[x]["root"].location = (0, 0, -60)
UPR, UPL = (.25, -.74, 1.45), (-.25, -.74, 1.45); RH0, LH0 = STAND_; HOLDP = ((.075, -.575, .97), (-.075, -.575, .97)); FRONT_ = math.pi
RT = lambda i: PEOPLE[f"c{i}"]["root"]
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sumaho3d.py"), encoding="utf-8").read(), "sumaho3d.py", "exec"))
def phone_(i, p=(0, -.545, 1.0), rx=-38, show=False): return sumaho(f"hp{i}{p}", RT(i), p, .095, (math.radians(rx), 0, 0), "rank", show)
def reach(nm, r_w, l_w=None):
    """世界の場所へ手を届かせる（stand のあとに呼ぶ）"""
    q = PEOPLE[nm]; iv = q["root"].matrix_basis.inverted(); pose_body(q["body"], iv @ V3(r_w), iv @ V3(l_w) if l_w else V3(q["body"]["L"]["hand"].location))
def grip(nm, objs, off=(0, .004, .070), side="R"):
    """持つ物を、手の実際の場所に付ける（腕の長さで手の場所が変わっても、手から離れない）。objs は体の子"""
    objs[0].location = V3(PEOPLE[nm]["body"][side]["hand"].location) + V3(off)      # 先頭が、動かす時に使う点（スマホの本体と画面は、その子）
WHT_ = pmat("h_white", "#F7F6F1", .6, .03); WET = pmat("h_cloth", "#7FC4D8", .9, .1, 30, .1); PUFF = pmat("h_puff", "#F4F4F4", 1, .02)
H_, F_, S_ = OTH[1], FC, SC_; HTOP = V3((H_.x, H_.y, TOP))
# --- 小物 ---
prop("fuku", lambda: (bbox("fk", (.13, .10, .020), HTOP + V3((-.265, -.07, .040)), WET, (0, 0, .3), r=.4), cyl_p("fk2", .042, .13, HTOP + V3((.335, .20, .065)), WHT_), cyl_p("fk3", .016, .04, HTOP + V3((.335, .20, .148)), ORNG)))
def tiles_(rows, C, w_=TW + .003, back=BK_A):
    for r_, row in enumerate(rows):
        for c_, code in enumerate(row):
            if code: o = bpy.data.objects.new(f"ht{r_}{c_}{code}{len(bpy.data.objects)}", deck_mesh(code, back)); add(o); o.location = V3(C) + V3(((c_ - (len(row) - 1) / 2) * w_, ((len(rows) - 1) / 2 - r_) * (TL + .004), TT / 2))
prop("fuku", lambda: tiles_([[f"{s}{n}" for n in range(1, 10)] + [f"z{1 + (j * 2 + q) % 7}" for q in range(3)] for j, s in enumerate("mpsmps")], HTOP + V3((-.255, -.03, 0)), TW + .005))
def tray():
    e = RT(18); cyl_p("ty", .17, .014, V3((0, -.50, 1.015)), pmat("h_tray", "#3A2418", .35, .05), e)
    for k, (x, y, c) in enumerate(((-.075, -.47, "#E8A53C"), (.075, -.47, "#7A4A2A"), (0, -.56, "#8FBF4A"))): cyl_p(f"tc{k}", .036, .10, V3((x, y, 1.072)), clear_mat("h_cup", a=.25), e); cyl_p(f"td{k}", .031, .075, V3((x, y, 1.062)), pmat("h_dr" + c, c, .15, .02), e)
prop("nomi", tray)
def tools6():
    """6つの仕事の道具: 牌をふく布・お盆・牌・電話・工具箱・牌の箱。番号の札を前に付ける"""
    C = V3((0, -5.62, 0)); z = .50; bbox("q6t", (1.62, .40, .05), C + V3((0, 0, z - .025)), WOODT, r=.06); bbox("q6b", (1.54, .34, z - .05), C + V3((0, 0, (z - .05) / 2)), WHT_, r=.01); X = [(-.66 + .264 * j) for j in range(6)]; red = pmat("h_box", "#C8382E", .4, .05)
    P = [C + V3((x, .03, z)) for x in X]; bbox("q61", (.15, .12, .035), P[0] + V3((.02, 0, .018)), WET, (0, 0, .3), r=.4); cyl_p("q61b", .032, .12, P[0] + V3((-.05, .07, .06)), WHT_); cyl_p("q61c", .013, .03, P[0] + V3((-.05, .07, .135)), ORNG)
    cyl_p("q62", .105, .012, P[1] + V3((0, 0, .006)), pmat("h_tray", "#3A2418", .35, .05)); cyl_p("q62b", .034, .10, P[1] + V3((0, 0, .062)), clear_mat("h_cup", a=.25)); cyl_p("q62c", .029, .075, P[1] + V3((0, 0, .052)), pmat("h_dr#E8A53C", "#E8A53C", .15, .02))
    for j, c in enumerate(("m1", "p1", "s1")): o = bpy.data.objects.new(f"q63{j}", deck_mesh(c, BK_A)); add(o); o.scale = (2.3,) * 3; o.location = P[2] + V3((-.066 + j * .066, .01, TL * 2.3 / 2 + .001)); o.rotation_euler = (math.radians(90), 0, 0)
    sumaho("q64", None, P[3] + V3((0, .02, .084)), .080, (math.radians(-10), 0, 0))
    bbox("q65", (.20, .10, .11), P[4] + V3((0, .02, .055)), red, r=.08); bbox("q65b", (.09, .02, .03), P[4] + V3((0, .02, .122)), STEEL, r=.2)
    bbox("q66", (.20, .15, .014), P[5] + V3((0, .01, .007)), WOODT, r=.05); [bbox(f"q66{sx}", (.012, .15, .045), P[5] + V3((sx * .1, .01, .022)), WOODT, r=.05) for sx in (-1, 1)]
    for j in range(8): o = bpy.data.objects.new(f"q67{j}", deck_mesh(f"m{2 + j % 7}", BK_A)); add(o); o.location = P[5] + V3((-.062 + (j % 4) * .041, .045 - (j // 4) * .060, .015 + TT * .7)); o.scale = (1.4,) * 3
    for j in range(6): cyl_p(f"q6n{j}", .048, .010, C + V3((X[j], -.176, z - .10)), ORNG, None, (math.radians(90), 0, 0)); o = text3d(f"q6m{j}", str(j + 1), C + V3((X[j], -.183, z - .10)), .175, WHT_, ext=.001)
def yubi():      # 立てた人さし指
    B_ = PEOPLE["c17"]["body"]["R"]["hand"]; m = B_.data.materials[0] if B_.type == "MESH" else [o for o in B_.children_recursive if o.type == "MESH"][0].data.materials[0]; e = RT(17); cyl_p("yb0", .0135, .060, V3((0, 0, 0)), m, e); fsphere("yb1", .0135, V3((0, 0, 0)), m, (1, 1, 1), e)
prop("op", tools6); prop("op", yubi)
prop("daiso", lambda: phone_(4, (.150, -.735, 1.235), 0)); PH4 = list(PROPS["daiso"])
def stop_():
    q_ = random.Random(4)
    for k in range(26): z = .03 + .40 * (k / 26); fsphere(f"pf{k}", .022 + .055 * k / 26, V3((q_.gauss(0, .03 + .07 * k / 26), q_.gauss(0, .03 + .05 * k / 26), TOP + z)), PUFF, (1, 1, .9))
    e = RT(17); bbox("tb", (.20, .10, .11), V3((-.20, -.775, .80)), pmat("h_box", "#C8382E", .4, .05), parent=e, r=.08); bbox("tbh", (.09, .02, .03), V3((-.20, -.775, .87)), STEEL, parent=e, r=.2)
prop("tomaru", stop_)
def sanma_():
    tiles_([[f"m{n}" for n in range(2, 9)] for _ in range(4)], HTOP + V3((.030, .0, 0)), TW + .004)
    p = HTOP + V3((.290, -.01, 0)); wd = WOODT; bbox("bx", (.20, .26, .012), p + V3((0, 0, .006)), wd, r=.05)
    for sx in (-1, 1): bbox(f"bxa{sx}", (.012, .26, .045), p + V3((sx * .1, 0, .022)), wd, r=.05); bbox(f"bxb{sx}", (.20, .012, .045), p + V3((0, sx * .13, .022)), wd, r=.05)
    for r_ in range(5):
        for c_ in range(5):
            if r_ * 5 + c_ < 12: o = bpy.data.objects.new(f"bt{r_}{c_}", deck_mesh(f"m{2 + (r_ * 5 + c_) % 7}", BK_A)); add(o); o.location = p + V3((-.066 + c_ * .033, .085 - r_ * .042, .014 + TT / 2))
prop("sanma", sanma_)
def paper(par, p, rx=-60, k=1.0): o = PAPER_.copy(); add(o); o.parent = par; o.location = V3(p); o.rotation_mode = "XYZ"; o.rotation_euler = (math.radians(rx), 0, math.pi); o.scale = (.55 * k,) * 3; return o
def angry(i):
    hd = bpy.data.objects[f"headroot{200 + i}"]; m = mat("eye", "#1E1A18", .35); L = [_line(f"ag{i}{sx}", hd, [(sx * (.028 + .042 * q / 4), (.014 if i == 8 else .000) + .018 * q / 4) for q in range(5)], m, .0046) for sx in (-1, 1)]
    for sx in (-1, 1): fsphere(f"ck{i}{sx}", .020, V3((sx * .072, .074, -.042)), pmat("h_red", "#EE8A78", .8), (1, .45, .8), hd)
    for k, (x, z, r) in enumerate(((-.105, .130, .026), (.105, .130, .026), (-.140, .165, .036), (.140, .165, .036), (-.165, .215, .046), (.165, .215, .046))): fsphere(f"st{i}{k}", r, V3((x, 0, z)), PUFF, (1, .8, .8), hd)
prop("mome", lambda: (angry(8), angry(10), paper(RT(8), (.02, -.50, 1.02), 62)))
prop("ap_calc", lambda: phone_(17, (.265, -.725, 1.53), 0, True)); PH17 = list(PROPS["ap_calc"])
prop("zen", lambda: [phone_(i) for i in range(18) if i != 5])
# --- 場面: 名前 → (人の置き方, カメラ (場所, 見る所, レンズ, しぼり)) ---
def _fuku():      # 卓のわき（左）に立って、牌の上を布でふく。卓の向こうに立たせると、卓が高くて体がかくれ、頭だけが卓に乗って見える
    away("c15", "c17", "c12"); a = (H_.x - .82, H_.y + .06); stand("c17", a, facing(a, (H_.x + .35, H_.y - .34)), None, "smile", 7); reach("c17", (H_.x - .30, H_.y - .08, TOP + TT + .030), (H_.x - .46, H_.y + .20, TOP + .045)); PEOPLE["c17"]["body"]["head"].rotation_euler[2] = -.62; hw = PEOPLE["c17"]["root"].matrix_basis @ V3(PEOPLE["c17"]["body"]["R"]["hand"].location); bpy.data.objects["fk"].location = (hw.x + .03, hw.y, TOP + TT + .011); PEOPLE["c17"]["body"]["head"].rotation_euler[0] -= .14
def _nomi(): stand("c18", (-.05, -3.75), FRONT_ + .12, ((.13, -.56, .99), (-.13, -.56, .99)), "smile", walk=.45)      # 足は、少しだけ開く（大きく開くと、正面からは1本足に見える）
def _daiso(): away("c18"); sit_as("c17", "c4", "smile", TB(.08, -.28, TOP + .08)); stand("c4", (-.62, -3.10), facing((-.62, -3.10), (-3.9, -3.7)), ((.185, -.74, 1.20), LH0), "smile"); grip("c4", PH4, (-.022, .012, .045))
def _tomaru():
    for k in range(4): sit_as(f"c{k}", f"c{k}", "worry")
    away("c0"); vis([o for o in bpy.data.objects if o.name.startswith("chM0")], False); stand("c17", (-.55, -.98), facing((-.55, -.98), (.5, -3.4)), ((.25, -.74, 1.45), (-.20, -.775, .90)), "n")
def _sanma(): away("c15", "c17", "c12"); a = (H_.x + .82, H_.y + .06); stand("c17", a, facing(a, (H_.x - .35, H_.y - .34)), None, "smile", 7); reach("c17", (H_.x + .46, H_.y + .20, TOP + .060), (H_.x + .32, H_.y - .08, TOP + .075)); PEOPLE["c17"]["body"]["head"].rotation_euler[2] = .62; PEOPLE["c17"]["body"]["head"].rotation_euler[0] -= .14
def _mome():
    for n in ("c9", "c11"): sit_as(n, n, "worry")
    a, b = (S_.x - .46, S_.y - 1.22), (S_.x + .46, S_.y - 1.22); stand("c8", a, FRONT_ + .75, ((.10, -.52, 1.02), (-.10, -.52, 1.02)), "n", 6); stand("c10", b, FRONT_ - .75, ((.22, -.55, 1.12), LH0), "n", 6); away("c17", "c18")
    for n in (8, 10): vis(FACES[200 + n]["base"], False); vis(FACES[200 + n]["frown"], True)
def _calc(): 
    a, b = (S_.x - .66, S_.y - 1.05), (S_.x + .66, S_.y - 1.05); stand("c8", a, FRONT_ + .35, None, "smile", turn=.5); stand("c10", b, FRONT_ - .35, None, "smile", turn=-.5); stand("c17", (S_.x, S_.y - 1.42), FRONT_, ((.235, -.64, 1.34), LH0), "joy"); grip("c17", PH17)
def cup17():      # 店員の湯のみ
    e = RT(17); cyl_p("yn0", .036, .066, V3((0, 0, 0)), pmat("yunomi", "#3F6F7F", .4, .1), e); cyl_p("yn1", .030, .004, V3((0, 0, 0)), pmat("ocha", "#8FA03C", .1, .02), e)
prop("zen", cup17)
def isu(c):      # 手前に置く1脚（主役の卓の、手前のいすを写す）
    L = [o for o in bpy.data.objects if o.name.startswith(("chM0", "sdM0")) and o.type == "MESH"]; ys = V3((0, -.80, 0))
    for o in L: q = o.copy(); add(q); q.parent = None; q.name = "zisu"; q.matrix_world = Matrix.Translation(V3(c)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation(-ys) @ o.matrix_world
bpy.context.view_layer.update(); prop("zen", lambda: isu((0, -3.78, 0)))
def _zen():
    for i in range(18):
        if i in (5, 17): continue
        q = PEOPLE[f"c{i}"]; legs_pose(q, 1); pose_body(q["body"], *[V3(x) for x in HOLDP]); q["body"]["head"].rotation_euler[0] -= .10; face_set(FACES, 200 + i, "joy" if i % 3 == 0 else "smile")
    for n, x, y, f_ in (("c8", -1.16, -3.12, "joy"), ("c10", -.60, -2.92, "smile"), ("c9", .60, -2.92, "joy"), ("c4", 1.16, -3.12, "smile")): stand(n, (x, y), FRONT_ + x * .15, HOLDP, f_); PEOPLE[n]["body"]["head"].rotation_euler[0] -= .10
    q = PEOPLE["c17"]; q["body"]["bow"] = 0; r = q["root"]; r.scale = (1.15,) * 3; r.rotation_euler = (0, 0, FRONT_); r.location = V3((0, -3.78, 0)) + V3((0, -.8 * 1.15, -SIT_DROP * 1.15)); legs_pose(q, 1); pose_body(q["body"], V3((.034, -.540, 1.02)), V3((-.034, -.540, 1.02))); face_set(FACES, 217, "joy"); p = (V3(q["body"]["R"]["hand"].location) + V3(q["body"]["L"]["hand"].location)) / 2
    bpy.data.objects["yn0"].location = p + V3((0, .016, .020)); bpy.data.objects["yn1"].location = p + V3((0, .016, .053)); away("c18")
def _end():
    """締め: お客さんと店員が、通路に2列で並ぶ。言い合っていた2人（c8・c10）は、まん中で肩を並べる"""
    away("c18")
    for n, x, y, f_, hd in (("c8", -.30, -3.42, "joy", (UPR, LH0)), ("c10", .30, -3.42, "joy", (RH0, UPL)), ("c4", -.92, -3.24, "smile", (UPR, LH0)), ("c17", .92, -3.24, "joy", (RH0, UPL)), ("c9", -.62, -2.62, "smile", (UPR, UPL)), ("c11", 0, -2.62, "joy", (UPR, UPL)), ("c0", .62, -2.62, "smile", (UPR, UPL)), ("c1", -1.22, -2.52, "joy", (UPR, LH0)), ("c3", 1.22, -2.52, "smile", (RH0, UPL))): stand(n, (x, y), FRONT_ + x * .10, hd, f_)
def _op():
    stand("c17", (0, -5.02), FRONT_, ((.215, -.66, 1.300), LH0), "smile"); away("c18"); p = V3(PEOPLE["c17"]["body"]["R"]["hand"].location)
    for n_, dz in (("yb0", .058), ("yb1", .088)): bpy.data.objects[n_].location = p + V3((0, 0, dz))
def _jansou():
    """「友達を麻雀にさそう方法」の雀荘の場面（sasou.jansou）: 山が卓の中からせり上がり、さそった人（青）と友達（赤）が喜ぶ"""
    red = pmat("s_red", "#E86A5A", .75, .05)
    for o in PEOPLE["c1"]["root"].children_recursive:
        if o.type == "MESH":
            for k, q in enumerate(o.data.materials):
                if q and q.name.startswith(("uni201", "sleeve201", "collar201")): o.data = o.data.copy() if o.data.users > 1 else o.data; o.data.materials[k] = red
    [pull_chair(f"chM{k}", (0, 0, 0), k, 0) for k in range(4)]; sit_as("c0", "c2", "joy", V3((.42, -.56, 1.42)), .10); sit_as("c1", "c1", "joy", V3((.40, -.52, 1.40)), .95); sit_as("c3", "c3", "smile", turn=-.70); away("c2", "c17", "c18")
STILL = {
    "jansou": (_jansou, ((.26, -2.60, 2.02), (.02, .02, .95), 57, 5.6)),
    "op": (_op, ((.10, -8.3, 1.62), (0, -5.1, .92), 58, 5.6)), "fuku": (_fuku, ((H_.x + .22, H_.y - 2.45, 1.80), (H_.x - .32, H_.y + .10, .90), 56, 5.6)), "nomi": (_nomi, ((.18, -5.85, 1.42), (-.05, -3.7, .95), 42, 4)),
    "honso": (None, ((-1.60, -5.20, 2.40), (-2.18, -2.15, 1.0), 50, 4)), "daiso": (_daiso, ((-3.72, -3.62, 2.12), (-1.52, -2.72, 1.02), 40, 4.5)), "tomaru": (_tomaru, ((.35, -3.25, 1.95), (-.06, -.25, .93), 42, 5.6)),
    "sanma": (_sanma, ((H_.x - .22, H_.y - 2.45, 1.80), (H_.x + .32, H_.y + .10, .90), 56, 5.6)), "mome": (_mome, ((S_.x, -5.75, 1.45), (S_.x, -3.3, .98), 44, 4)), "ap_calc": (_calc, ((S_.x - .05, -5.80, 1.50), (S_.x, -3.4, 1.05), 44, 4)), "zen": (_zen, ((.0, -6.55, 1.85), (0, -3.3, 1.02), 46, 8)), "ap_end": (_end, ((0, -6.50, 2.45), (0, -3.00, .96), 46, 6))}
ALLP = [f"c{i}" for i in range(19)]
def before(nm, u=None, d=1.0):
    """場面 nm の店（まわりの人・小物・明かり）にする。このあと、主役を置く。u＝動画の時の、場面の頭からの秒（まわりの人が打ち続ける。1つの場面の中を、ゆっくり行き来する）"""
    for q in PEOPLE.values(): q["root"].scale = (SC1,) * 3; q["root"].rotation_euler = (0, 0, q["th"])      # 前の場面で立たせた人（1.4倍）を、もとの大きさへ戻す
    b0, k0 = ("fill", .97) if nm == "honso" else ("auto", .80) if nm == "jansou" else ("choose", .93)
    if u is not None: k0 = min(.985, .05 + .93 * u / d) if b0 == "fill" else .55 + .40 * (.5 - .5 * math.cos(u * 1.5))
    pose2(TS[nm2i[b0]] + SHOTS[nm2i[b0]][1] * k0)      # 店のふだんの様子（場面の名前で選ぶ。番号だと、#0 に場面を足した時にずれる）
    vis(FRONT, nm != "ap_end"); vis(CEIL, True); [setattr(o, "visible_camera", True) for o in OVER]; vis(GONE, False)      # 借りた場面（店を上から見る）で消した物を戻す
    for k, L in PROPS.items(): vis(L, k == nm)
    vis(HIDE_H, nm not in ('fuku', 'sanma')); vis(HIDE_S, nm not in ('fuku', 'sanma')); vis(HIDE_M, nm not in ('tomaru', 'jansou'))
def heads_():
    """人（c0〜c18）の頭の場所。コマの .json に残す"""
    o = {}
    for k in ALLP:
        v = _wc(sc, cam, PEOPLE[k]["body"]["head"].matrix_world.translation + V3((0, 0, .30)))
        if v.z > 0 and 0 < v.x < 1 and 0 < v.y < 1: o[k] = [round(v.x, 3), round(1 - v.y, 3)]
    return o
def still(nm):
    before(nm); f, (loc, tgt, lens, fs) = STILL[nm]
    if f: f()
    loc, tgt = V3(loc), V3(tgt); cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = lens * WIDE; cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = fs; bpy.context.view_layer.update(); bodies_check(PEOPLE); o = {}
    for k in ALLP:
        v = _wc(sc, cam, PEOPLE[k]["body"]["head"].matrix_world.translation + V3((0, 0, .30)))
        if v.z > 0 and 0 < v.x < 1: o[k] = [round(v.x, 3), round(1 - v.y, 3)]
    if nm == 'jansou': o['c8'] = o['c1']      # 台本では、友達は c8
    return o
pre_ = lambda *a: [o for o in bpy.data.objects if o.name.startswith(a)]; HIDE_H = pre_('stH', 'utH', 'unH'); HIDE_S = pre_('chH3', 'sdH3', 'chH0', 'sdH0', 'chH1', 'sdH1'); HIDE_M = pre_('chM0', 'sdM0')
nm2i = {s_[0]: i for i, s_ in enumerate(SHOTS)}
if arg("--timeline", ""):      # 動画（daihon.py --timeline の出力）。動きは hataraku_v.py
    from ugoki import *
    for f_ in ("daihon3d.py", "hataraku_v.py"): exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f_), encoding="utf-8").read(), f_, "exec"))
    sys.exit(0)
for nm in (arg("--frames", "") or ",".join(STILL)).split(","):
    o = still(nm); fp = os.path.join(OUT, nm + ".png"); json.dump(o, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", nm, flush=True)

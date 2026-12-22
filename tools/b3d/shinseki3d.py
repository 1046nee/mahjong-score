# -*- coding: utf-8 -*-
"""「親戚16人でチーム戦」（2026-12-22 ユーザーの案。docs/video-sokode.md の4）。scene.py --scene shinseki。台本は shinseki_voice.py。
部屋・こたつ・家の外は hachinin3d.py（8人）の関数を借り、部屋を広げてこたつを4つ置く。山場は、私服の16人が4色のユニフォームに変わるところ。
人の番号: i = チーム×4 + 何番目。チーム 0＝お父さん・1＝お母さん・2＝大学生・3＝中学生2人＋おじいちゃん＋おばあちゃん
  引数は hachinin と同じ（--voice2 shinseki の voice.json）
"""
import ast, time
import numpy as np
from mathutils import Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jansou_sim as JS
HERE = os.path.dirname(os.path.abspath(__file__))
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
def borrow(fn, names):
    """ほかの場面のファイルから、名前を挙げた関数だけを読む（組み立ては動かさない）"""
    src = open(os.path.join(HERE, fn), encoding="utf-8").read(); tr = ast.parse(src); tr.body = [n for n in tr.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert len(tr.body) == len(names), (fn, names); exec(compile(tr, fn, "exec"), globals())
exec(compile(open(os.path.join(HERE, "towns3d.py"), encoding="utf-8").read(), "towns3d.py", "exec")); kit()
borrow("jansou3d.py", ["text3d", "ease", "sg", "Rz", "cyl_p", "deck_mesh", "wall_slot", "walls", "play", "static_tiles", "P_", "TB", "sit", "legs_pose", "place_body"]); borrow("nenrei_rooms.py", ["tatami", "shoji"])
borrow("hachinin3d.py", ["rec", "futon", "kotatsu", "mikan", "tray", "flat", "fit", "koro", "randoseru", "ball", "pet", "oki_kazoku", "oshogatsu", "room_in", "snowcap", "exterior", "kids", "vis", "playhand", "cheer"])
V3 = Vector; FONT = os.environ.get("CZ_FONT", ""); TW, TL, TT = JS.TW, JS.TL, JS.TT; TOP = JS.TOP; WY = .262; HALF = 17 * TW / 2; Q180 = Quaternion((1, 0, 0), math.pi)
DECK = [f"{s}{n}" for s in "mps" for n in range(1, 10) for _ in range(4)] + [f"z{n}" for n in range(1, 8) for _ in range(4)]
BK_A = mat("bk_A", "#1C8A5F", .3); BK_B = mat("bk_B", "#F0A21C", .3); _TM = {}; PLAY = play()
FL = .40; TC = [V3((x, y, 0)) for y in (-1.25, 1.25) for x in (-1.12, 1.12)]; RXH, Y0, Y1, CH = 2.55, -8.6, 3.2, FL + 3.15
WD = pmat("h_wd", "#6E4A2E", .5, .25, 10, .3, dark="#4A2E1A"); WDD = pmat("h_wdd", "#4A2E1C", .5, .25, 10, .3, dark="#2E1B10"); FELT = pmat("h_felt", "#0F6B4E", .95, .06, 40, .05); STEEL = pmat("mc_steel", "#AEB6BD", .28, .12, 12, 0, metal=.9)
INN, CEIL, EXT, SNF, KOT = [], [], [], [], [[], [], [], []]; OUT_ = V3((0, -40, 0))
_tc = TC; TC = [V3((0, -1.4, 0)), V3((0, 1.4, 0))]; rec(room_in, INN); rec(oki_kazoku, INN); TC = _tc      # 電灯は真ん中の列に2つ
[setattr(n.inputs["Mortar Size"], "default_value", .013) for n in bpy.data.materials["rs_tatami"].node_tree.nodes if n.type == "TEX_BRICK"]
for o in [o for o in INN if o.name.startswith("bag")]: INN.remove(o); bpy.data.objects.remove(o, do_unlink=True)
def kotatsu4(k):
    """こたつ k（色は2通り）。hachinin の kotatsu は 0 と 1 で色と牌の裏の色を分けるので、TC を差し替えて呼ぶ"""
    global TC
    a = set(bpy.data.objects); s = TC; TC = [s[k], s[k]]; kotatsu(k % 2 ^ (k // 2)); TC = s; KOT[k].extend(o for o in bpy.data.objects if o not in a)
for k in range(4): kotatsu4(k)
rec(exterior, EXT); DAY = [o for o in EXT if o.type == "LIGHT"]
for o in DAY: o.data.energy = {"x_moon": 3.4}.get(o.name.split(".")[0], o.data.energy * .25)      # 朝の外: 太陽を強く、灯りを弱く
bpy.data.lights["x_moon"].color = hexc("#FFF0D8")[:3]
for n_ in ("x_shg", "x_dg", "x_chg"): bpy.data.materials[n_].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value *= .35
w = bpy.data.worlds.new("sw"); sc.world = w; w.use_nodes = True; bg_ = w.node_tree.nodes["Background"]

# ================= 人（架空の16人） =================
GRAY, WHITEH = "#8A8A88", "#E6E4DE"
FOLK = [P_(["#5E6B78"] * 2, ("short_messy", "#2A211D"), "hoso"), P_(["#7B4B3A"] * 2, ("short_messy", "#4A3426"), "tare", glasses="#2A2A2A"), P_(["#4A5A3C"] * 2, ("mush", "#1E1A18"), "nikkori"), P_(["#A98467"] * 2, ("short_messy", "#5A5652"), "pachi"),
        P_(["#B5838D"] * 2, ("bob", "#3A2A20"), "matsuge", True), P_(["#E8E1D0"] * 2, ("wavy", "#5A3A26"), "nikkori", True), P_(["#9A5AA8"] * 2, ("bob", "#1E1A18"), "tare", True), P_(["#C97B4A"] * 2, ("wavy", "#6B4226"), "pachi", True),
        P_(["#3AA6A0"] * 2, ("mush", "#8A5A36"), "pachi"), P_(["#F2B632"] * 2, ("wavy", "#C08A4A"), "matsuge", True), P_(["#1E2226"] * 2, ("short_messy", "#1E1A18"), "tsuri"), P_(["#E86A5A"] * 2, ("bob", "#8A5A36"), "nikkori", True),
        P_(["#3F6FB5"] * 2, ("short_messy", "#1E1A18"), "pachi"), P_(["#F4F4F2"] * 2, ("bob", "#2A211D"), "matsuge", True), P_(["#6E5A48"] * 2, ("short_messy", WHITEH), "nikkori", glasses="#6A5A3A"), P_(["#7A5A7E"] * 2, ("wavy", "#C9C6C0"), "nikkori", True)]
from guest import guest
MLG = {1: ("p11", "赤チェック"), 9: ("p03", "緑水玉")}      # 特徴のある人を2人混ぜる（髪と眼鏡は名簿から・服は架空のユニフォーム。guest.py）。チーム分けの場面では、ほかの人と同じように、チームの色の服とハチマキに着替える（2026-12-22 ユーザーの指定）
for i_, (p_, u_) in MLG.items(): FOLK[i_] = guest(person(_R, p_), u_)
SEAT = {}; SIT_DROP = .22; SC1 = 1.0; SHIFT = .05; LEAN = 1.5      # 背すじを伸ばして座る（hachinin と同じ）
NM = [f"c{i}" for i in range(16)]
def seat(i): return TC[i % 4], i // 4      # 卓 i%4 の、チーム番号の席 ＝ どの卓も4チームから1人ずつ
import bpy.ops as _bo
key_ = ""; SPECIAL.clear(); _vlu = _bo._BPyOpsSubModOp._view_layer_update; _bo._BPyOpsSubModOp._view_layer_update = staticmethod(lambda c: None)
for i, P in enumerate(FOLK): PRE[f"c{i}"] = (200 + i, build_player(200 + i, P)); sit(i, *seat(i))
_bo._BPyOpsSubModOp._view_layer_update = _vlu
TMC = ("#D0342C", "#2F62C0", "#2E9A58", "#F08A1C"); TMM = [mat(f"tm{k}", c, .7) for k, c in enumerate(TMC)]; WHT = mat("tm_wht", "#F6F4EE", .7); HACHI = [hachimaki(nm, TMM[i // 4]) for i, nm in enumerate(NM)]; UNI = []      # アプリのチームの色の順（赤・青・緑・オレンジ）
for i, nm in enumerate(NM):
    for o in kids(PEOPLE[nm]["root"]):
        if o.type == "MESH":
            for k, m in enumerate(o.data.materials):
                if m and m.name.startswith((f"uni{200 + i}", f"sleeve{200 + i}", f"collar{200 + i}")): UNI.append((i, o.data, k, m, m.name.startswith("collar")))
def team(f):
    """f(i) が真の人は、チームの色のユニフォーム（えりは白）"""
    for i, L in enumerate(HACHI): vis(L, f(i))
    for i, me, k, m, c in UNI: me.materials[k] = (WHT if c else TMM[i // 4]) if f(i) else m
borrow("smile3d.py", ["_line", "smile_kit", "face_set"]); FACES = smile_kit([200 + i for i in range(16)])
ZB = [bbox(f"zab{i}", (.50, .46, .07), V3((0, 0, -50)), pmat(f"zab{i % 2}", ("#7A3B52", "#3B5A7A")[i % 2], .95, .08, 30, .1), r=.35) for i in range(16)]
# 顔の大きさは全員同じ（2026-12-22 ユーザーの指定。子どもも縮めない）
def put_person(i, p, th, z=0.0, sit_=1.0, ph=None, hands=None):
    q = PEOPLE[NM[i]]; s = 1.0 if sit_ > .5 else 1.35; place_body(q, p, th, 0); q["root"].scale = (s, s, s); q["root"].location = V3((p.x, p.y, 0)) - V3((.8 * s * math.sin(th), -.8 * s * math.cos(th), 0)); q["root"].location.z = z - (LEG_DROP * (1 - sit_) * s + SIT_DROP * sit_)
    legs_pose(q, sit_, ph); B = q["body"]; pose_body(B, *(hands or (V3(B["R"]["rest"]), None))); return B
STAND = (V3((.178, -.775, .91)), V3((-.178, -.775, .91)))

DAN = []; rec(lambda: [bbox(f"dan{t}", (3.1, .62, .42 * t), V3((0, -2.35 + t * .62, FL + .21 * t)), pmat("hi", "#B3262E", .95, .08, 40, .08), r=.01) for t in (1, 2, 3)] + [bbox(f"danb{t}", (3.12, .02, .03), V3((0, -2.35 + t * .62 - .315, FL + .42 * t - .015)), pmat("kin", "#D9B04A", .35, .05, metal=.6), r=.1) for t in (1, 2, 3)], DAN)      # 赤い布と金のふちのひな壇
KEYL = bpy.data.lights.new("keyl", "AREA"); KEYL.size = 1.6; KEYL.energy = 0; KEYL.color = hexc("#FFF0DC")[:3]; ko = bpy.data.objects.new("keyl", KEYL); add(ko); ko.location = (.5, -5.0, FL + 2.4); ko.rotation_euler = (math.radians(52), 0, math.radians(8)); ko.visible_camera = False      # 人が並ぶ絵の、正面からの光
# 賞品（ゲームの箱・架空）と、集計の机
GIFT = []; ge = bpy.data.objects.new("gift", None); add(ge)
rec(lambda: (bbox("gf1", (.34, .20, .24), V3((0, 0, 0)), pmat("gfb", "#177083", .4, .05), parent=ge, r=.04), bbox("gf2", (.05, .206, .246), V3((0, 0, 0)), pmat("gfr", "#F2C94C", .35, .05), parent=ge, r=.03), bbox("gf3", (.346, .206, .045), V3((0, 0, 0)), pmat("gfr", "#F2C94C", .35, .05), parent=ge, r=.03),
             [fsphere(f"gfb{s}", .05, V3((s * .05, 0, .145)), pmat("gfr", "#F2C94C", .35), (1.2, .5, .7), ge) for s in (-1, 1)]), GIFT)
KZ1 = [o for o in INN if o.name.startswith(("rd1", "rd2", "boshi", "bos1", "bos2", "sb1", "pet0", "pet1", "pet2"))]; KZ2 = []      # 床の物: 卓やひな壇がある場面は手前の端／4人が並ぶ場面は、人のうしろの内側（画面の端で切れないように）
rec(lambda: (randoseru("rk1", (-1.40, -.95, FL), .35, "#23262B", "#4A4F57"), randoseru("rk2", (-1.72, -.80, FL), .20, "#C22A30", "#8E1A20"), ball("bk1", (1.36, -1.05, FL + .115)), [pet(f"pk{j}", (1.60 + j * .11, -.85 - .06 * (j % 2), FL), c, l, f) for j, (c, l, f) in enumerate((("#8A4B1E", "#C8322B", .85), ("#E58A1F", "#2E8B57", .6), ("#A9C46A", "#2F62C0", .75)))]), KZ2)
SHP = []; im_ = bpy.data.images.load(arg("--sheet_png", "")); pm_ = bpy.data.materials.new("sheetm"); pm_.use_nodes = True; nt_, bs_ = _nodes(pm_); tx_ = nt_.nodes.new("ShaderNodeTexImage"); tx_.image = im_; nt_.links.new(tx_.outputs[0], bs_.inputs["Base Color"]); bs_.inputs["Roughness"].default_value = .85
me_ = bpy.data.meshes.new("sheet"); w2, h2 = .15, .15 * im_.size[1] / im_.size[0]; me_.from_pydata([(-w2, -h2, 0), (w2, -h2, 0), (w2, h2, 0), (-w2, h2, 0)], [], [(0, 1, 2, 3)]); uv_ = me_.uv_layers.new(); me_.materials.append(pm_)
for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv_.data[k].uv = c
PD = V3((0, -3.35, FL)); rec(lambda: (bbox("pdesk", (1.0, .95, .04), PD + V3((0, 0, .24)), WD, r=.05), [cyl_p(f"pdl{a}{b}", .022, .22, PD + V3((a * .42, b * .40, .11)), WDD) for a in (-1, 1) for b in (-1, 1)]), SHP)
for j, (x, y, a) in enumerate(((-.22, .22, 8), (.21, .24, -7), (-.20, -.20, -5), (.22, -.19, 11))): o = bpy.data.objects.new(f"sheet{j}", me_); add(o); o.location = PD + V3((x, y, .2625 + j * .001)); o.rotation_euler = (0, 0, math.radians(a)); SHP.append(o)
PEN = bpy.data.objects.new("pen", None); add(PEN); rec(lambda: (cyl_p("pen1", .0055, .15, V3((0, 0, .085)), pmat("pg", "#1F7A4D", .35, .05), PEN), cyl_p("pen2", .0035, .014, V3((0, 0, .006)), M_WIRE, PEN)), SHP)

cam_data = bpy.data.cameras.new("scam"); cam_data.sensor_fit = "HORIZONTAL"; cam_data.sensor_width = 36; cam_data.clip_end = 300; cam_data.clip_start = .02; cam_data.dof.use_dof = True; cam = bpy.data.objects.new("scam", cam_data); add(cam); sc.camera = cam
r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
sc.cycles.max_bounces = 6; r_.resolution_x, r_.resolution_y = [int(x) for x in arg("--size", "540x960").split("x")]; r_.resolution_percentage = 100; r_.image_settings.file_format = "PNG"; r_.use_persistent_data = True
post(bloom=.5, threshold=1.1, disp=.004); r_.use_motion_blur = False; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .25

# ================= 編集 =================
O = OUT_
def LINEUP(i): t, m = divmod(i, 4); return V3(((m - 1.5) * .66, -2.35 + t * .62, t * .42))      # ひな壇に4列（前からチーム0〜3）
from safe import WIDE      # 端が切れてもよいように、少し広めに撮る
SHOTS = [
    ("new",    ((.30, -50.2, 5.9), (0, -41.2, 1.25), 74), ((.10, -49.8, 5.7), (0, -41.2, 1.25), 75), 8.0),
    ("line",   ((-.50, -9.6, 3.15), (0, -1.6, 1.55), 78), ((.35, -9.6, 3.15), (0, -1.6, 1.55), 80), 5.6),
    ("t0",     ((-.25, -7.0, 1.60), (0, -2.35, 1.12), 57), ((-.05, -6.8, 1.55), (0, -2.35, 1.12), 57), 4.0),
    ("t1",     ((.25, -7.0, 1.60), (0, -2.35, 1.12), 57), ((.05, -6.8, 1.55), (0, -2.35, 1.12), 57), 4.0),
    ("t2",     ((-.25, -7.0, 1.60), (0, -2.35, 1.12), 57), ((-.05, -6.8, 1.55), (0, -2.35, 1.12), 57), 4.0),
    ("t3",     ((.25, -7.0, 1.60), (0, -2.35, 1.12), 57), ((0, -6.8, 1.55), (0, -2.35, 1.12), 57), 4.0),
    ("tables", ((0, .55, 7.8), (0, .55, .6), 51), ((0, .55, 7.5), (0, .55, .6), 51), 8.0),
    ("prize",  ((.25, -7.0, 1.60), (0, -2.35, 1.16), 57), ((0, -6.8, 1.55), (0, -2.35, 1.16), 57), 4.0),
    ("pain",   ((.35, -6.55, 2.55), (0, -2.75, 1.18), 52), ((.10, -6.30, 2.42), (0, -2.75, 1.18), 53), 5.6),
    ("ap_end", ((-.35, -8.9, 2.75), (0, -1.9, 2.32), 58), ((.25, -8.6, 2.65), (0, -1.9, 2.32), 60), 5.6),      # 締め: 優勝チームが賞品を持って前で喜び、ほかの12人が後ろで拍手。全員が笑顔
]
VO2 = {k: sum(d for _, d in L) + .06 * (len(L) - 1) for k, L in json.load(open(arg("--voice2", ""), encoding="utf-8"))}; PAUSE = {"new": .7, "line": .9, "t0": .3, "t1": .3, "t2": .3, "t3": .4, "tables": .6, "prize": .5, "pain": .4, "ap_end": 1.5}; TS = [0.0]
for s_ in SHOTS: TS.append(round(TS[-1] + VO2[s_[0]] + PAUSE[s_[0]], 3))
def pose2(t):
    n = max(0, min(len(SHOTS) - 1, next((k for k in range(len(SHOTS)) if t < TS[k + 1]), len(SHOTS) - 1))); nm, A, B_, fs = SHOTS[n]; d = TS[n + 1] - TS[n]; u = t - TS[n]; k = 1 - (1 - u / d) ** 2.0
    ext = nm == "new"; top = nm == "tables"; group = nm in ("line", "t0", "t1", "t2", "t3", "prize", "ap_end"); vis(INN, not ext); vis(EXT, ext); vis(CEIL, not ext and not top); vis(SHP, nm == "pain"); vis(GIFT, nm in ("prize", "ap_end")); vis(DAN, nm in ("line", "ap_end")); KEYL.energy = 150 if group else 80 if nm == "pain" else 0; [setattr(bpy.data.lights[f"kl{q}"], "energy", 0 if group else 58) for q in (0, 1)]
    for K in KOT: vis(K, not ext and not group and nm != "pain")
    for o in INN:
        if (top or group) and o.name.startswith(("ks", "ksp", "ksb", "ksc")): o.hide_render = True
    bg_.inputs[0].default_value = hexc("#9CC4E8" if ext else "#16264F"); bg_.inputs[1].default_value = 1.0 if ext else .7
    k2_ = nm in ("t0", "t1", "t2", "t3", "prize", "pain"); vis(KZ1, not k2_ and not ext); vis(KZ2, k2_)
    sw = lambda i: u > d * .42 + .05 * (i // 4) + .02 * (i % 4)      # 「チームに分かれて」で、前の列から順に着替わる
    team((lambda i: False) if ext else sw if nm == "line" else (lambda i: True)); me_t = int(nm[1]) if nm in ("t0", "t1", "t2", "t3") else 3 if nm == "prize" else -1
    for i in range(16):
        tm, m = divmod(i, 4); ZB[i].location = (0, 0, -50); away = False
        if ext: x = (m - 1.5) * .84 + (.21 if tm % 2 else -.21); y = -2.6 + tm * .95; B = put_person(i, O + V3((x, y, 0)), math.pi, .05 * abs(math.sin(u * 5 + i)) + .02, 0, None, cheer(i, t) if (i * 5) % 3 else STAND)      # 家の前で、カメラを向いて手をふる（後ろ姿にしない。前後の列は半人分ずらして、16人全員の顔が見えるように。2026-12-22）
        elif nm == "pain":      # 各チームから2人ずつ、8人でスコア表をのぞき込んで困る（ほかの8人は出さない）
            j = tm + (4 if m == 1 else 0); away = m > 1; p = V3(((tm - 1.5) * .62 + (.31 if m == 1 else -.0), -2.62 + (.62 if m == 1 else 0), 0))
            hands = {0: (V3((.05, -.62, 1.10)), None), 1: STAND, 2: (V3((.06, -.60, 1.12)), None), 3: (V3((.22, -.66, 1.33)), V3((-.22, -.66, 1.33)))}[(tm + m) % 4]; B = put_person(i, p, math.pi, FL, 0, None, hands); B["head"].rotation_euler[0] += .22 if (int(t * 1.2) + i) % 4 else -.05
        elif nm == "ap_end":      # 優勝＝中学生と祖父母のチーム（12〜15）が前。ほかの3チームは、ひな壇の1〜3段で拍手
            c_ = .020 + .075 * abs(math.sin(t * 9 + i)); z = .06 * abs(math.sin(u * 5 + i))
            if tm == 3: p = V3(((m - 1.5) * .66, -2.75, 0)); hands = cheer(i, t)
            else: q_ = LINEUP(i + 4); p = V3((q_.x, q_.y, 0)); z += q_.z; hands = (V3((c_, -.545, 1.06)), V3((-c_, -.545, 1.06))) if i % 3 else cheer(i, t)
            if i == 14: hands = (V3((.13, -.60, 1.00)), V3((-.13, -.60, 1.00))); z = 0; ge.location = p + V3((0, -.31, FL + .53)); ge.rotation_euler = (0, 0, .10 * math.sin(u * 2))
            B = put_person(i, p, math.pi, FL + z, 0, None, hands)
        elif nm == "line": z = .16 * math.sin(math.pi * sg(u, d * .42 + .05 * tm + .02 * m - .1, d * .42 + .05 * tm + .02 * m + .25)); B = put_person(i, LINEUP(i), math.pi, FL + LINEUP(i).z + z, 0, None, cheer(i, t) if z > .01 else STAND)
        elif group:
            away = tm != me_t; p = V3(((m - 1.5) * .60, -2.35, 0)) if not away else V3((0, 0, -60))
            hop = .10 * abs(math.sin(u * 6 + m)) * (u < 1.0 or nm == "prize"); hands = cheer(i, t) if u > .15 else STAND
            if nm == "prize":      # おじいちゃんが箱を持つ。4人は同じ奥行き・同じ間隔（手前に出すと顔だけ大きく見える）
                if i == 14: p = V3((-.30, -2.35, 0)); hop = 0; hands = (V3((.13, -.60, 1.00)), V3((-.13, -.60, 1.00))); ge.location = p + V3((0, -.31, FL + .53)); ge.rotation_euler = (0, 0, .10 * math.sin(u * 2))
                elif not away: p = V3({12: (-.90, -2.35, 0), 13: (.90, -2.35, 0), 15: (.30, -2.35, 0)}[i])
            B = put_person(i, p, math.pi, FL + hop, 0, None, hands)
        else: C, s = seat(i); p = C + Rz(s) @ V3((0, -.8 + SHIFT, 0)); B = put_person(i, p, s * math.pi / 2, 0, 1, None, playhand(i, t)); ZB[i].location = V3((p.x, p.y, FL + .035)); ZB[i].rotation_euler = (0, 0, s * math.pi / 2)
        B["head"].rotation_euler[2] = math.radians((14 if ext else 7) * math.sin(t * 1.1 + i * 1.7))
        face_set(FACES, 200 + i, "worry" if nm == "pain" else ("joy" if i % 3 == 0 else "smile") if nm in ("new", "ap_end", "prize", "t0", "t1", "t2", "t3") or (nm == "line" and u > d * .5) else "n")      # 紹介・賞品・締めは笑顔
        if away: PEOPLE[NM[i]]["root"].location = (0, 0, -60)
    if ext:
        for o, x, y, z0, v, ph in SNF: o.hide_render = True      # 朝は晴れ
    if nm == "pain": PEN.location = PD + V3((.24, -.12, .268)) + V3((.05 * math.sin(t * 7), .10 + .012 * math.sin(t * 21), 0)); PEN.rotation_euler = (math.radians(-28), math.radians(30), 0)
    a, b = V3(A[0]).lerp(V3(B_[0]), k), V3(A[1]).lerp(V3(B_[1]), k); cam.location = a; cam.rotation_euler = ((0, 0, 0) if top else (b - a).to_track_quat("-Z", "Y").to_euler()); cam_data.lens = (A[2] + (B_[2] - A[2]) * k) * WIDE; cam_data.dof.focus_distance = (b - a).length; cam_data.dof.aperture_fstop = fs
    bpy.context.view_layer.update(); return nm
def heads():
    from bpy_extras.object_utils import world_to_camera_view as wc; o = {}
    for i in range(16):
        q = PEOPLE[NM[i]]["body"]["head"].matrix_world.translation; v = wc(sc, cam, q)
        if v.z > 0 and q.z > -5: o[str(i)] = [round(v.x, 3), round(1 - v.y, 3)]
    return o
NF2 = int(TS[-1] * FPS); nm2i = {s_[0]: i for i, s_ in enumerate(SHOTS)}; only = arg("--frames", "")
todo = eval(only, {"range": range, "NF": NF2, "S": lambda k, u=.6: int((TS[nm2i[k]] + (TS[nm2i[k] + 1] - TS[nm2i[k]]) * u) * FPS)}) if only else range(NF2)
json.dump(dict(fps=FPS, shots=[dict(key=s_[0], t=[TS[i], TS[i + 1]]) for i, s_ in enumerate(SHOTS)]), open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
for f in ([todo] if isinstance(todo, int) else todo):
    fp = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(fp): continue
    t0 = time.time(); nm = pose2(f / FPS); json.dump(heads(), open(fp[:-4] + ".json", "w")); bodies_check(PEOPLE); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, nm, round(time.time() - t0, 1), flush=True)
print("DONE", flush=True)

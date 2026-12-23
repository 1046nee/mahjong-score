# -*- coding: utf-8 -*-
"""アプリの「サイコロ」の画面の絵（2026-12-24 ユーザーの指定「卓の絵に、もう少しリアルさと楽しさを」）。scene.py --scene dice から読む。
自分の席から見下ろした、家の麻雀マット。まわりに3人（右・対面・左。架空の人）・マットの上に牌の山。サイコロは描かない（assets/dice.js が、同じカメラで上に描く）。
  <bpy> scene.py --scene dice --roster … --tiles3d … --size 1200x980 --samples 64 --out <出力> [--only base,noback,j1,j2,j3]
base＝ふだん／noback＝三麻（対面がいない）／j1・j2・j3＝右・対面・左の人が、よろこんでいる絵（あとで人のまわりだけ切り抜く）
カメラの数字は <出力>/cam.json（assets/dice.js の CAM に写す）
"""
import ast
import numpy as np
from mathutils import Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import jansou_sim as JS
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
def borrow(fn, names):
    src = open(os.path.join(HERE, fn), encoding="utf-8").read(); tr = ast.parse(src); tr.body = [n for n in tr.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert len(tr.body) == len(names), (fn, names); exec(compile(tr, fn, "exec"), globals())
exec(compile(open(os.path.join(HERE, "towns3d.py"), encoding="utf-8").read(), "towns3d.py", "exec")); kit()
borrow("jansou3d.py", ["text3d", "ease", "sg", "Rz", "cyl_p", "deck_mesh", "P_", "TB", "sit", "legs_pose", "place_body"]); borrow("hachinin3d.py", ["rec", "vis", "kids"]); borrow("smile3d.py", ["_line", "smile_kit", "face_set"])
V3 = Vector; FONT = os.environ.get("CZ_FONT", ""); TW, TL, TT = JS.TW, JS.TL, JS.TT; TOP = JS.TOP; Q180 = Quaternion((1, 0, 0), math.pi); _TM = {}
W0, H0 = [int(x) for x in arg("--size", "1200x980").split("x")]

# ================= 場所: 床・ラグ・ローテーブル・マット =================
SKY = "#DBF4F9"      # アプリの地の色（ゲーム画面の水色）
FLO = pmat("d_floor", "#CDEBF2", .9, .02); RUG = pmat("d_rug", "#FFF7E6", .95, .05, 60, .08); RUG2 = pmat("d_rug2", "#F6C98B", .95, .05, 60, .08); OAK = pmat("d_oak", "#D8A468", .45, .18, 9, .12, dark="#B9824A"); OAKD = pmat("d_oakd", "#A86F3C", .5, .15, 9, .12, dark="#8A5729")
FELT = pmat("d_felt", "#1F8A63", .95, .05, 60, .05); RIM = pmat("d_rim", "#23423A", .55, .05); GOLD = pmat("d_gold", "#F2C94C", .35, .04)
FZ = TOP - .36      # 床の高さ（低い机）
def disc(name, rad, z, m, seg=160):
    """ふちのなめらかな丸い敷物"""
    V = [(rad * math.cos(math.tau * q / seg), .06 + rad * math.sin(math.tau * q / seg), FZ + z_) for z_ in (0, z) for q in range(seg)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], [tuple(range(seg, 2 * seg))] + [(q, (q + 1) % seg, seg + (q + 1) % seg, seg + q) for q in range(seg)]); me.materials.append(m); o = bpy.data.objects.new(name, me); add(o); return o
bbox("floor", (14, 14, .02), V3((0, 2, FZ - .011)), FLO, r=.001); [disc(f"rug{k}", rr, zz, m_) for k, (rr, zz, m_) in enumerate(((1.16, .016, RUG), (1.10, .018, RUG2), (1.06, .020, RUG)))]
HT = .395      # 机の半分の幅
bbox("dtop", (HT * 2, HT * 2, .050), V3((0, 0, TOP - .034)), OAK, r=.09); bbox("dskirt", (HT * 1.86, HT * 1.86, .05), V3((0, 0, TOP - .075)), OAKD, r=.05)
for a in (-1, 1):
    for b in (-1, 1): cyl_p(f"dleg{a}{b}", .032, .30, V3((a * .33, b * .33, FZ + .15)), OAKD)
HM = .345; bbox("dmat", (HM * 2, HM * 2, .008), V3((0, 0, TOP - .004)), FELT, r=.02)
for s in range(4): bbox(f"drim{s}", (HM * 2 + .028, .020, .024), Rz(s) @ V3((0, -HM - .004, TOP + .002)), RIM, (0, 0, s * math.pi / 2), r=.25)

# ================= 牌の山（少し大きい、おもちゃのような牌。1辺 8列×2段） =================
K = 1.86; NW = 8; WYD = .284; BK = mat("bk_dice", "#F2A02B", .3); random.seed(5); CODES = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]
for s in range(4):
    for k in range(NW):
        for l in range(2):
            q = Rz(s); o = bpy.data.objects.new(f"yama{s}{k}{l}", deck_mesh(random.choice(CODES), BK)); add(o); o.scale = (K, K, K); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q @ Q180 @ Quaternion((0, 0, 1), random.uniform(-.012, .012))
            o.location = q @ V3(((k - (NW - 1) / 2) * TW * K * 1.012 + random.uniform(-.0006, .0006), -WYD, TOP + TT * K * (l + 1)))
# 起家の札（自分の右手前。山と山の間の角）: 東の字の、金色の小さな札
bbox("kc", (.064, .064, .014), V3((.300, -.300, TOP + .007)), GOLD, r=.2); o_ = text3d("kct", "東", V3((.300, -.300, TOP + .0145)), .050, mat("kcb", "#1F2A28", .6), rot=(0, 0, 0), ext=.0008)

# ================= 人（架空の3人） =================
FOLK = {1: P_(["#EE7F95"] * 2, ("bob", "#5A3426"), "nikkori", True, collar="#FFFFFF"), 2: P_(["#5B8FE0"] * 2, ("mush", "#3A2A20"), "pachi", collar="#FFFFFF"), 3: P_(["#F5BD3D"] * 2, ("short_messy", "#6B4226"), "pachi", collar="#FFFFFF")}      # 席の番号（0自分 1右 2対面 3左）
SEAT = {}; SIT_DROP = .22; SC1 = 1.0; SHIFT = .195; LEAN = 1.0
import bpy.ops as _bo
key_ = ""; SPECIAL.clear(); _vlu = _bo._BPyOpsSubModOp._view_layer_update; _bo._BPyOpsSubModOp._view_layer_update = staticmethod(lambda c: None)
for i, P in FOLK.items(): PRE[f"c{i}"] = (200 + i, build_player(200 + i, P)); sit(i, (0, 0, 0), i)
_bo._BPyOpsSubModOp._view_layer_update = _vlu
FACES = smile_kit([200 + i for i in FOLK])
ZB = {i: bbox(f"zab{i}", (.50, .50, .09), Rz(i) @ V3((0, -.80 + SHIFT + .03, FZ + .055)), pmat(f"zab{i}", c, .95, .06, 30, .1), (0, 0, i * math.pi / 2), r=.32) for i, c in ((1, "#8FC7E8"), (2, "#F6A96B"), (3, "#8CCB9B"))}
for i in FOLK: q = PEOPLE[f"c{i}"]; q["root"].location.z -= SIT_DROP; q["body"]["lean_max"] = .05; legs_pose(q, 1)
GONE = []
for ob in list(bpy.data.objects):      # いす・飲み物など、いらない部品をかくす
    if ob.name.startswith(("side20", "spole20", "seat20", "back20", "cpole20", "cfoot20", "btl20", "cup20", "glass20")): GONE += list(kids(ob)) + [ob]
vis(GONE, False); bpy.context.view_layer.update(); print("体のほかの物", sorted({ob.name for i in FOLK for ob in kids(PEOPLE[f"c{i}"]["root"])} - {""})[:400] if "--list" in sys.argv else "")

# ================= 光・カメラ =================
w = bpy.data.worlds.new("dw"); sc.world = w; w.use_nodes = True; bg_ = w.node_tree.nodes["Background"]; bg_.inputs[0].default_value = hexc("#EAF7FF"); bg_.inputs[1].default_value = .62
LDIR = V3((-.46, -.30, .84)).normalized()      # 光の来る向き（assets/dice.js の影と同じ）
su = bpy.data.lights.new("dsun", "SUN"); su.energy = 2.7; su.angle = math.radians(9); su.color = hexc("#FFF3DF")[:3]; so = bpy.data.objects.new("dsun", su); add(so); so.rotation_euler = LDIR.to_track_quat("Z", "Y").to_euler()
fl_ = bpy.data.lights.new("dfill", "AREA"); fl_.energy = 16; fl_.size = 2.4; fl_.color = hexc("#EAF4FF")[:3]; fo = bpy.data.objects.new("dfill", fl_); add(fo); fo.location = (.9, -1.9, TOP + 1.1); fo.rotation_euler = (V3((0, .4, TOP + .2)) - fo.location).to_track_quat("-Z", "Y").to_euler(); fo.visible_camera = False
cd_ = bpy.data.cameras.new("dcam"); cd_.sensor_fit = "HORIZONTAL"; cd_.sensor_width = 36; cam = bpy.data.objects.new("dcam", cd_); add(cam); sc.camera = cam
CL, CT, CF = [eval(x) for x in arg("--cam", "(0,-2.30,3.02)|(0,.243,.76)|82").split("|")]; cam.location = CL; cam.rotation_euler = (V3(CT) - V3(CL)).to_track_quat("-Z", "Y").to_euler(); cd_.lens = CF
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; r.resolution_x, r.resolution_y = W0, H0; r.resolution_percentage = 100; r.image_settings.file_format = "PNG"; r.use_persistent_data = True; sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = 0.0
bpy.context.view_layer.update(); mw = cam.matrix_world; json.dump(dict(size=[W0, H0], lens=CF, sensor=36, loc=list(mw.translation - V3((0, 0, TOP))), rot=[list(x) for x in mw.to_3x3()], light=list(LDIR), HM=HM, HT=HT, wall=[WYD, NW * TW * K / 2, TL * K / 2, TT * K * 2]), open(os.path.join(OUT, "cam.json"), "w"), indent=1)      # 高さは、マットの面を0にした数

def pose(i, act):
    q = PEOPLE[f"c{i}"]; B = q["body"]; h = B["head"]
    B["lean_max"] = 0 if act == "joy" else .05
    if act == "joy": pose_body(B, *((V3((.255, -.735, 1.46)), V3((-.255, -.735, 1.46))) if i == 2 else (V3((.17, -.42, 1.33)), V3((-.17, -.42, 1.33))))); h.rotation_euler = (math.radians(4 if i == 2 else -2), 0, math.radians({1: 34, 2: 5, 3: -34}[i])); face_set(FACES, 200 + i, "joy")
    else: pose_body(B, V3(B["R"]["rest"]), None); h.rotation_euler = (math.radians(13), 0, math.radians({1: 14, 2: -3, 3: -14}[i])); face_set(FACES, 200 + i, "smile")
for nm in arg("--only", "base,noback,j1,j2,j3").split(","):
    for i in FOLK: pose(i, "joy" if nm == f"j{i}" else "n"); vis([ob for ob in kids(PEOPLE[f"c{i}"]["root"]) if ob not in GONE], True); face_set(FACES, 200 + i, "joy" if nm == f"j{i}" else "smile")
    if nm == "noback": vis(kids(PEOPLE["c2"]["root"]), False)
    bpy.context.view_layer.update(); r.filepath = os.path.join(OUT, f"{nm}.png"); bpy.ops.render.render(write_still=True); print("DICE", nm, flush=True)

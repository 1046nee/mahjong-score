# -*- coding: utf-8 -*-
"""アプリの「サイコロ」の画面の絵（2026-12-24 ユーザーの指定「卓の絵に、もう少しリアルさと楽しさを」）。scene.py --scene dice から読む。
自分の席から見下ろした、家の麻雀マット。まわりに3人（右・対面・左。架空の人）・マットの上に牌の山。サイコロは描かない（assets/dice.js が、同じカメラで上に描く）。
  <bpy> scene.py --scene dice --roster … --tiles3d … --size 1200x980 --samples 64 --out <出力> [--only b0,b1,n0,j02,s0006,…] [--part 0/4]
**当たった人が手前に来るように、卓ごと回る**（2026-12-27 ユーザーの指定）。f＝手前の人（0〜3＝A〜D）・p＝画面の場所（0手前 1右 2対面 3左。人＝(f+p)%4）
b{f}＝ふだん／n{f}＝三麻（C がいない）／j{f}{p}＝場所 p の人がよろこんでいる絵（あとで人のまわりだけ切り抜く）／s{角度4桁}・t{角度4桁}＝回っている途中（四麻・三麻。--size は小さくてよい）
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

# ================= 人（架空の4人） =================
# 席の番号（0自分 1右 2対面 3左）。男女が交互・服は赤・青・黄・緑（2026-12-25 ユーザーの指定。色と A〜D の字は assets/dice.js の COL・LETTER とそろえる）
CLO = ["#E03A34", "#2C6BE0", "#F7BE1E", "#6CC04A"]
HAIR = arg("--hair", "mush,bob,short_messy,twintail").split(",")
FOLK = {i: P_([CLO[i]] * 2, (HAIR[i], c), e, i % 2 == 1, collar="#FFFFFF", **(dict(acc="ribbon") if i % 2 else {})) for i, (c, e) in enumerate((("#4A3022", "pachi"), ("#5A3426", "matsuge"), ("#2E2019", "pachi"), ("#8A5530", "matsuge")))}
SEAT = {}; SIT_DROP = .22; SC1 = 1.0; SHIFT = .195; LEAN = 1.0
import bpy.ops as _bo
key_ = ""; SPECIAL.clear(); _vlu = _bo._BPyOpsSubModOp._view_layer_update; _bo._BPyOpsSubModOp._view_layer_update = staticmethod(lambda c: None)
for i, P in FOLK.items(): PRE[f"c{i}"] = (200 + i, build_player(200 + i, P)); sit(i, (0, 0, 0), i)
_bo._BPyOpsSubModOp._view_layer_update = _vlu
FACES = smile_kit([200 + i for i in FOLK])
BACK = [float(x) for x in arg("--back", "0.24,0,0,0").split(",")]      # 席ごとに、机から離す長さ（手前の自分の頭が、マットの内がわに重ならないように下げる）
UPZ = [float(x) for x in arg("--up", "0,.05,.08,.05").split(",")]      # 席ごとに、座ぶとんを厚くして高くすわる分（向こう側の3人の服が、机の上に見えるように）
def zabu(name, w_, h_, loc, m, rz):
    """角の丸い、ふっくらした座ぶとん（超楕円）。w_＝1辺・h_＝厚み"""
    N, M = 96, 20; pw = lambda v, e: math.copysign(abs(v) ** e, v); V, Fc = [], []
    for j in range(M + 1):
        ph = -math.pi / 2 + math.pi * j / M; cz, sz = pw(math.cos(ph), .42), pw(math.sin(ph), .75)
        for k in range(N): a = math.tau * k / N; V.append((w_ / 2 * pw(math.cos(a), .52) * cz, w_ / 2 * pw(math.sin(a), .52) * cz, h_ / 2 * sz))
    for j in range(M):
        for k in range(N): Fc.append((j * N + k, j * N + (k + 1) % N, (j + 1) * N + (k + 1) % N, (j + 1) * N + k))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], Fc); me.materials.append(m)
    for p_ in me.polygons: p_.use_smooth = True
    o = bpy.data.objects.new(name, me); add(o); o.location = loc; o.rotation_euler = (0, 0, rz); return o
ZB = {i: zabu(f"zab{i}", .52, .10 + UPZ[i], Rz(i) @ V3((0, -.80 + SHIFT + .03 - BACK[i], FZ + .055 + UPZ[i] / 2)), pmat(f"zab{i}", c, .95, .06, 30, .1), i * math.pi / 2) for i, c in enumerate(("#F2A09A", "#9CC3F2", "#F7DC92", "#B9DFA6"))}
for i in FOLK: q = PEOPLE[f"c{i}"]; q["root"].location += Rz(i) @ V3((0, -BACK[i], 0)); q["root"].location.z += UPZ[i] - SIT_DROP; q["body"]["lean_max"] = .05; legs_pose(q, 1)
Z0 = {i: PEOPLE[f"c{i}"]["root"].location.z for i in FOLK}
for i in (1, 3):      # 女の人の髪のリボンは、服と同じ色。カメラの側（右の人は左・左の人は右）に、少し大きく
    L_ = [ob for ob in kids(PEOPLE[f"c{i}"]["body"]["head"]) if ob.name.startswith(("rib", "ribk")) and ob.type == "MESH"]; assert len(L_) >= 3, [ob.name for ob in L_]; c_ = next(ob for ob in L_ if ob.name.startswith("ribk")).location.copy()
    for ob in L_:
        ob.data = ob.data.copy(); ob.data.materials.clear(); ob.data.materials.append(mat(f"d_rib{i}", CLO[i], .45)); ob.location = c_ + (ob.location - c_) * 1.5 + V3((-.004, .0, .012)); ob.scale = ob.scale * 1.5
        if i == 3: ob.location.x *= -1; ob.rotation_euler = (ob.rotation_euler.x, -ob.rotation_euler.y, -ob.rotation_euler.z)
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
CL, CT, CF = [eval(x) for x in arg("--cam", "(0,-4.024,4.375)|(0,-.15,.76)|82").split("|")]; cam.location = CL; cam.rotation_euler = (V3(CT) - V3(CL)).to_track_quat("-Z", "Y").to_euler(); cd_.lens = CF
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; r.resolution_x, r.resolution_y = W0, H0; r.resolution_percentage = 100; r.image_settings.file_format = "PNG"; r.use_persistent_data = True; sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = 0.0
_BO = {0: [.30, .52, .74, 1], 1: [.60, .18, 1, .72], 2: [.28, 0, .72, .42], 3: [0, .18, .42, .72]}; BORD = {f"j{f}{p}": v for f in range(4) for p, v in _BO.items()}      # 描く所（左・上・右・下）。残りは b{f} と同じ
BORD.update({f"n{f}": ([.28, 0, .76, .42] if (2 - f) % 4 == 2 else _BO[(2 - f) % 4]) for f in (0, 1, 3)})
def heads():
    o = {}
    for i in FOLK:
        L = [ob for ob in kids(PEOPLE[f"c{i}"]["body"]["head"]) if ob.type == "MESH" and ob not in GONE]; P = [ob.matrix_world @ V3(c) for ob in L for c in ob.bound_box]; o[i] = [[round(min(p[k] for p in P), 3) for k in range(3)], [round(max(p[k] for p in P), 3) for k in range(3)]]
    return o
bpy.context.view_layer.update(); print("HEADS", heads(), "TOP", TOP, flush=True); mw = cam.matrix_world; json.dump(dict(size=[W0, H0], lens=CF, sensor=36, loc=list(mw.translation - V3((0, 0, TOP))), rot=[list(x) for x in mw.to_3x3()], light=list(LDIR), HM=HM, HT=HT, wall=[WYD, NW * TW * K / 2, TL * K / 2, TT * K * 2], border=BORD), open(os.path.join(OUT, "cam.json"), "w"), indent=1)      # 高さは、マットの面を0にした数

HU, HJ, HY, HZ = [[float(x) for x in y.split(",")] for y in arg("--head", "8,16,18,16|26,14,16,14|20,40,-3,-40|0,46,5,-46").split("|")]      # 顔の向き: 上（カメラの方）へ起こす角度のふだん｜よろこぶ・横へ回す角度のふだん｜よろこぶ
TURN = float(arg("--turn", "165"))      # 自分（手前。ふだんは後ろ向き）が選ばれた時は、こちらへふり向いて、顔を見せる
# 卓（机・マット・牌の山）は1つにまとめて回す
GRP = bpy.data.objects.new("takugrp", None); add(GRP)
for ob in list(bpy.data.objects):
    if ob.parent is None and ob.name.startswith(("dtop", "dskirt", "dleg", "dmat", "drim", "yama")): ob.parent = GRP
def per(L, x): k = int(math.floor(x)); u = x - k; return L[k % 4] * (1 - u) + L[(k + 1) % 4] * u      # 場所ごとの数を、場所の間でなめらかにつなぐ
ZH = {i: ZB[i].scale.z for i in FOLK}
def pose(i, act, x):
    """i＝人・x＝画面の場所（0手前 1右 2対面 3左。回っている途中は小数）"""
    q = PEOPLE[f"c{i}"]; B = q["body"]; h = B["head"]; bk, up = per(BACK, x), per(UPZ, x); b_ = Rz(x) @ V3((0, -.8 + SHIFT - bk, 0)); p = round(x) % 4; joy = act == "joy"
    place_body(q, b_, x * math.pi / 2 + (math.radians(TURN) if p == 0 and joy else 0), Z0[i] - UPZ[i] + up); B["lean_max"] = 0 if joy else .05
    z_ = ZB[i]; z_.location = Rz(x) @ V3((0, -.80 + SHIFT + .03 - bk, FZ + .055 + up / 2)); z_.rotation_euler = (0, 0, x * math.pi / 2); z_.scale.z = ZH[i] * (.10 + up) / (.10 + UPZ[i])
    if joy: pose_body(B, *((V3((.255, -.735, 1.40)), V3((-.255, -.735, 1.40))) if p in (0, 2) else (V3((.24, -.52, 1.45)), V3((-.24, -.52, 1.45))))); h.rotation_euler = (math.radians(HJ[p]), 0, math.radians(HZ[p])); face_set(FACES, 200 + i, "joy")
    else: pose_body(B, V3(B["R"]["rest"]), None); h.rotation_euler = (math.radians(per(HU, x)), 0, math.radians(per(HY, x))); face_set(FACES, 200 + i, "smile")
ALL = [f"b{f}" for f in range(4)] + [f"n{f}" for f in (0, 1, 3)] + [f"j{f}{p}" for f in range(4) for p in range(4)]; NL = (arg("--only", "") or ",".join(ALL)).split(","); PT = [int(v) for v in arg("--part", "0/1").split("/")]
for nm in NL[PT[0]::PT[1]]:
    if os.path.exists(os.path.join(OUT, f"{nm}.png")): continue
    f = int(nm[1:]) / 90 if nm[0] in "st" else int(nm[1]); GRP.rotation_euler = (0, 0, -f * math.pi / 2)
    for i in FOLK: jo = nm[0] == "j" and (f + int(nm[2])) % 4 == i; pose(i, "joy" if jo else "n", (i - f) % 4); vis([ob for ob in kids(PEOPLE[f"c{i}"]["root"]) if ob not in GONE], True); face_set(FACES, 200 + i, "joy" if jo else "smile")
    if nm[0] in "nt": vis(kids(PEOPLE["c2"]["root"]), False)
    b = BORD.get(nm); r.use_border = bool(b); r.use_crop_to_border = False
    if b: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b[0], b[2], 1 - b[3], 1 - b[1]
    bpy.context.view_layer.update(); r.filepath = os.path.join(OUT, f"{nm}_.png"); bpy.ops.render.render(write_still=True); os.replace(r.filepath, os.path.join(OUT, f"{nm}.png")); print("DICE", nm, flush=True)

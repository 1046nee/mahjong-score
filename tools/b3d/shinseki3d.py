# -*- coding: utf-8 -*-
"""「親戚16人でチーム戦」（2026-12-22 ユーザーの案。docs/video-sokode.md の4）。scene.py --scene shinseki。台本は shinseki_voice.py。
部屋・こたつ・家の外は hachinin3d.py（8人）の関数を借り、部屋を広げてこたつを4つ置く。山場は、私服の16人が4色のユニフォームに変わるところ。
人の番号: i = チーム×4 + 何番目。チーム 0＝お父さん・1＝お母さん・2＝高校生・3＝中学生2人＋おじいちゃん＋おばあちゃん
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
borrow("jansou3d.py", ["text3d", "ease", "sg", "Rz", "cyl_p", "deck_mesh", "wall_slot", "walls", "play", "static_tiles", "P_", "TB", "sit", "feet", "legs_pose", "place_body"]); borrow("nenrei_rooms.py", ["tatami", "shoji"])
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
SUITS = (("萬", "#C8322B"), ("筒", "#27407E"), ("索", "#2E8B57"))      # 「寿」と同じように掲げる、牌の種類の字（遊び心。2026-12-23 ユーザーの指定）
def suit_tako(name, ch, c, par, loc, rot=(0, 0, 0), k=1.0, tail=True):
    """牌の字のたこ（白い紙・左右の色の帯・筆の字・しっぽ）。壁の「寿」と同じ形"""
    e = bpy.data.objects.new(name, None); add(e); e.parent = par; e.location = loc; e.rotation_euler = rot; e.scale = (k,) * 3; m = pmat("st" + c, c, .5, .05); wht = pmat("n_wht", "#F7F3E8", .6, .03); bbox(name + "p", (.62, .012, .72), V3((0, 0, 0)), wht, parent=e, r=.02)
    for sx in (-1, 1): bbox(f"{name}s{sx}", (.075, .014, .72), V3((sx * .272, -.003, 0)), m, parent=e, r=.02)
    o = fit(text3d(name + "t", ch, V3((0, -.012, 0)), .42, m, ext=.003), .42); o.parent = e
    if tail:
        for sx in (-1, 1): o = curve_line(f"{name}a{sx}", [V3((sx * (.20 + .02 * q) + .03 * math.sin(q * 1.3), -.01, -.36 - .055 * q)) for q in range(6)], .012, wht if sx < 0 else m); o.parent = e
    return e
rec(lambda: [suit_tako(f"suit{j}", ch, c, None, V3((-1.55 + j * 1.55, Y1 - .06, FL + 2.60)), (0, (.06, -.05, .07)[j], 0)) for j, (ch, c) in enumerate(SUITS)], INN)      # 奥の壁の上に、萬・筒・索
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
def jump(u, t0, h=.12):
    """跳ぶ高さ。重力どおりの放物線（h から滞空時間が決まる）。跳ぶ前後は床に付いている"""
    T = 2 * math.sqrt(2 * h / 9.8); x = (u - t0) / T; return 4 * h * x * (1 - x) if 0 < x < 1 else 0.0
def jumps(u, i, h=.12, every=.95, n=9): return max([jump(u, .25 + .11 * (i % 5) + k * every, h * (1 - .12 * (k % 3))) for k in range(n)])
STS = 1.35      # 立つ人の大きさ。座る人と一緒に映る団らんの場面だけ 1.0（顔の大きさを全員そろえる）
def put_person(i, p, th, z=0.0, sit_=1.0, ph=None, hands=None):
    q = PEOPLE[NM[i]]; s = 1.0 if sit_ > .5 else STS; place_body(q, p, th, 0); q["root"].scale = (s, s, s); q["root"].location = V3((p.x, p.y, 0)) - V3((.8 * s * math.sin(th), -.8 * s * math.cos(th), 0)); q["root"].location.z = z - (LEG_DROP * (1 - sit_) * s + SIT_DROP * sit_)
    legs_pose(q, sit_, ph); B = q["body"]; pose_body(B, *(hands or (V3(B["R"]["rest"]), None))); return B
STAND = (V3((.178, -.775, .91)), V3((-.178, -.775, .91)))

DAN = []; rec(lambda: [bbox(f"dan{t}", (3.1, .62, .52 * t), V3((0, -2.35 + t * .62, FL + .26 * t)), pmat("hi", "#B3262E", .95, .08, 40, .08), r=.01) for t in (1, 2, 3)] + [bbox(f"danb{t}", (3.12, .02, .03), V3((0, -2.35 + t * .62 - .315, FL + .52 * t - .015)), pmat("kin", "#D9B04A", .35, .05, metal=.6), r=.1) for t in (1, 2, 3)], DAN)      # 赤い布と金のふちのひな壇
KEYL = bpy.data.lights.new("keyl", "AREA"); KEYL.size = 1.6; KEYL.energy = 0; KEYL.color = hexc("#FFF0DC")[:3]; ko = bpy.data.objects.new("keyl", KEYL); add(ko); ko.location = (.5, -5.0, FL + 2.4); ko.rotation_euler = (math.radians(52), 0, math.radians(8)); ko.visible_camera = False      # 人が並ぶ絵の、正面からの光
# 賞品（ゲームの箱・架空）と、集計の机
GIFT = []; ge = bpy.data.objects.new("gift", None); add(ge)
rec(lambda: (bbox("gf1", (.34, .20, .24), V3((0, 0, 0)), pmat("gfb", "#177083", .4, .05), parent=ge, r=.04), bbox("gf2", (.05, .206, .246), V3((0, 0, 0)), pmat("gfr", "#F2C94C", .35, .05), parent=ge, r=.03), bbox("gf3", (.346, .212, .045), V3((0, 0, 0)), pmat("gfr", "#F2C94C", .35, .05), parent=ge, r=.03),
             [fsphere(f"gfb{s}", .05, V3((s * .05, 0, .145)), pmat("gfr", "#F2C94C", .35), (1.2, .5, .7), ge) for s in (-1, 1)]), GIFT)
def otoshi(name, par, loc, rot=(0, 0, 0), k=1.0, c="#F7F3E8"):
    """お年玉のふくろ（正面 -y）。k＝大きさ（1＝ふつう）"""
    e = bpy.data.objects.new(name, None); add(e); e.parent = par; e.location = loc; e.rotation_euler = (-rot[0], -rot[1], rot[2] + math.pi); e.scale = (k, k, k); L_ = [bbox(name + "a", (.100, .008, .160), V3((0, 0, 0)), pmat("ot" + c, c, .6, .04), parent=e, r=.04), bbox(name + "b", (.102, .010, .022), V3((0, 0, .058)), pmat("n_red", "#C8322B", .5, .05) if c != "#C8322B" else pmat("n_gold", "#D9B04A", .35, .05, metal=.6), parent=e, r=.04)]
    for j, ch in enumerate("お年玉"): o = text3d(f"{name}t{j}", ch, V3((0, -.0055, .028 - j * .036)), .034, pmat("sumi", "#1C1A18", .7) if c != "#C8322B" else pmat("n_wht", "#F7F3E8", .6, .03), ext=.0006); o.parent = e; L_.append(o)
    return e
OTM, OTO, OTH1, GIANT, PILE, KITCH, CTRL, KOTM = [], [], [], [], [], [], [], []; RT = lambda i: PEOPLE[NM[i]]["root"]; OC = ("#F7F3E8", "#C8322B", "#D9B04A")
rec(lambda: [otoshi(f"om{i}{j}", RT(i), V3((-.13 + j * .052, -.485 + .006 * j, 1.075 + .018 * (2 - abs(j - 2.5)))), (0, (-.42 + j * .17), 0), 1.0, OC[j % 3]) for i in (8, 10) for j in range(6)], OTM)      # 高校生: 6枚を扇のように
rec(lambda: [otoshi(f"o1{i}", RT(i), V3((0, -.485, 1.05)), (0, .08, 0), .62, "#C8322B") for i in (12, 13)], OTO)      # 中学生: 小さいのが1枚
rec(lambda: [otoshi(f"og{i}{j}", RT(i), V3((-.05 + j * .05, -.485 + .006 * j, 1.06)), (0, -.2 + j * .2, 0), 1.0, OC[j]) for i in (14, 15) for j in range(3)], OTH1)      # 祖父母が配る分
rec(lambda: otoshi("gi", RT(15), V3((0, -.44, 1.04)), (0, .06, 0), 2.5, "#F7F3E8"), GIANT)      # 1位のチームの、大きなお年玉
def pile():
    """豪華賞品の山（ひもの付いた箱・カニの箱・お米）。左右に分けて置く"""
    red, gold = pmat("n_red", "#C8322B", .5, .05), pmat("n_gold", "#D9B04A", .35, .05, metal=.6)
    for sx, L_ in ((-1, ((0, 0, .34, .26, .22, "#2F62C0"), (.02, .22, .26, .22, .17, "#3FA08A"))), (1, ((0, 0, .38, .28, .16, "#F4EFE0"), (-.02, .16, .28, .24, .20, "#E8792B")))):
        for j, (x, z, w, dp, h, c) in enumerate(L_): p = V3((sx * 1.22 + x, -2.55, FL + z + h / 2)); bbox(f"pl{sx}{j}", (w, dp, h), p, pmat("gb" + c, c, .45, .05), r=.05); bbox(f"plr{sx}{j}", (.045, dp + .006, h + .006), p, red if c == "#F4EFE0" else gold, r=.03); bbox(f"plq{sx}{j}", (w + .006, .045, h + .012), p, red if c == "#F4EFE0" else gold, r=.03); [fsphere(f"plb{sx}{j}{s}", .042, p + V3((s * .042, 0, h / 2 + .018)), red if c == "#F4EFE0" else gold, (1.2, .55, .7)) for s in (-1, 1)]
    text3d("pkani", "カニ", V3((1.34, -2.695, FL + .075)), .10, pmat("n_red", "#C8322B", .5), ext=.002)
rec(pile, PILE)
PRZ = []
def lathe(name, prof, loc, m, seg=48):
    """輪郭 [(半径, 高さ)…] を回した形（トロフィー）"""
    V = [(r_ * math.cos(math.tau * q / seg), r_ * math.sin(math.tau * q / seg), z) for r_, z in prof for q in range(seg)]; F = [(k * seg + q, k * seg + (q + 1) % seg, (k + 1) * seg + (q + 1) % seg, (k + 1) * seg + q) for k in range(len(prof) - 1) for q in range(seg)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); [setattr(f_, "use_smooth", True) for f_ in me.polygons]; o = bpy.data.objects.new(name, me); add(o); o.location = loc; return o
def prizes():
    """締め: 優勝チームの前に並ぶ賞品（2026-12-22 ユーザーの指定）。トロフィー・家庭用ゲーム機・プレゼントの箱・テーマパークのチケット。どれも架空の物（実在の商品・施設の形にしない）"""
    Y, B = -3.30, FL + .15; red, gold, wht = pmat("hi", "#B3262E", .95, .08, 40, .08), pmat("n_gold", "#D9B04A", .35, .05, metal=.6), pmat("n_wht", "#F7F3E8", .6, .03); shin = pmat("tro", "#F8DC86", .26, .02, metal=1.0); blk = pmat("trob", "#1C1A1C", .25, .05)
    bbox("pzd", (2.36, .46, .15), V3((0, Y, FL + .075)), red, r=.05); bbox("pzl", (2.37, .012, .022), V3((0, Y - .232, B - .012)), gold, r=.1)
    # トロフィー（まん中）
    bbox("tr1", (.20, .20, .07), V3((0, Y, B + .035)), blk, r=.08); bbox("tr2", (.15, .15, .05), V3((0, Y, B + .095)), blk, r=.08); bbox("tr3", (.12, .006, .040), V3((0, Y - .101, B + .036)), shin, r=.1); text3d("trt", "優勝", V3((0, Y - .106, B + .036)), .075, blk, ext=.001)
    lathe("trc", [(.055, 0), (.055, .012), (.022, .03), (.016, .07), (.026, .085), (.016, .10), (.03, .115), (.075, .15), (.105, .20), (.118, .26), (.124, .315), (.130, .32), (.124, .325), (.112, .315), (.10, .22), (.06, .165), (0, .15)], V3((0, Y, B + .12)), shin)
    for sx in (-1, 1): curve_line(f"trh{sx}", [V3((sx * (.115 + .075 * math.sin(math.pi * q / 12)), Y, B + .12 + .295 - .135 * q / 12)) for q in range(13)], .011, shin); bbox(f"trr{sx}", (.030, .006, .17), V3((sx * .028, Y - .062, B + .115)), pmat("n_red", "#C8322B", .5, .05), (math.radians(-12), math.radians(sx * -14), 0), r=.03)
    # 家庭用ゲーム機（架空）: 立てた本体・箱・コントローラー2つ
    G = V3((-.50, Y, B)); bbox("gb0", (.34, .13, .25), G + V3((-.02, .10, .125)), pmat("gbx", "#3C6BE8", .45, .04), r=.03); text3d("gbt", "ゲーム機", G + V3((.012, .030, .195)), .110, wht, ext=.001)
    bbox("gc1", (.075, .16, .20), G + V3((-.115, -.07, .108)), pmat("gcw", "#F4F5F7", .3, .02), r=.18); bbox("gc2", (.010, .162, .19), G + V3((-.115, -.071, .108)), glow("gcl", "#4FB6FF", 2.2), r=.05)
    for k, (x, y, c) in enumerate(((.005, -.13, "#E8453C"), (.135, -.10, "#F2C230"))):
        q = G + V3((x, y, .026)); bbox(f"gk{k}", (.115, .072, .030), q, pmat("gk" + c, c, .35, .03), (math.radians(14), 0, .15 * (1 - 2 * k)), r=.45)
        for sx in (-1, 1): fsphere(f"gks{k}{sx}", .013, q + V3((sx * .032, 0, .020)), M_WIRE if sx < 0 else wht, (1, 1, .7)); fsphere(f"gkg{k}{sx}", .024, q + V3((sx * .048, -.030, -.004)), pmat("gk" + c, c, .35, .03), (.8, 1.1, .8))
    # テーマパークのチケット（架空）: 大きな2枚を、木の台に立てかける
    T_ = V3((.50, Y, B)); bbox("tks", (.36, .05, .03), T_ + V3((0, -.06, .015)), WD, r=.1)
    for k, (dx, c, a) in enumerate(((.035, "#7A5BC2", 7), (-.02, "#1F9AA8", -5))):
        e = bpy.data.objects.new(f"tk{k}", None); add(e); e.location = T_ + V3((dx, .02 - .03 * k, .135)); e.rotation_euler = (math.radians(-14), math.radians(a), 0); m = pmat("tk" + c, c, .5, .04)
        L = [bbox(f"tka{k}", (.34, .006, .20), V3((0, 0, 0)), wht, parent=e, r=.03), bbox(f"tkb{k}", (.325, .008, .185), V3((0, -.0005, 0)), m, parent=e, r=.02)]
        L += [text3d(f"tkt{k}", "テーマパーク", V3((.010, -.006, .052)), .080, wht, ext=.0008), text3d(f"tku{k}", "1日券", V3((.055, -.006, -.034)), .130, pmat("tky", "#FFE08A", .5), ext=.0008)]
        cx, cz = -.105, -.022; ring = [V3((cx + .042 * math.cos(math.tau * q / 24), -.007, cz + .042 * math.sin(math.tau * q / 24))) for q in range(25)]; L.append(curve_line(f"tkw{k}", ring, .003, wht))      # 観覧車
        for q in range(8): a_ = math.tau * q / 8; L.append(fsphere(f"tkg{k}{q}", .0085, V3((cx + .042 * math.cos(a_), -.008, cz + .042 * math.sin(a_))), pmat("tky", "#FFE08A", .5), (1, .4, 1)))
        for o in L:
            if o is not None and o.parent is None: o.parent = e
    # プレゼントの箱（両はし）
    def gift_(nm, x, y, z, w_, d_, h, c, rb): q = V3((x, y, B + z + h / 2)); bbox(nm, (w_, d_, h), q, pmat("gb" + c, c, .45, .05), r=.05); bbox(nm + "r", (.036, d_ + .006, h + .006), q, rb, r=.03); bbox(nm + "q", (w_ + .006, .036, h + .012), q, rb, r=.03); [fsphere(f"{nm}b{s_}", .034, q + V3((s_ * .034, 0, h / 2 + .014)), rb, (1.2, .55, .7)) for s_ in (-1, 1)]
    gift_("pa", -.97, Y + .02, 0, .27, .24, .16, "#E85C8A", wht); gift_("pb", -.96, Y + .03, .16, .19, .17, .12, "#F2C230", pmat("n_red", "#C8322B", .5, .05)); gift_("pc", .97, Y + .02, 0, .28, .25, .19, "#3FA05A", gold); gift_("pd", .965, Y + .02, .19, .18, .16, .10, "#F4EFE0", pmat("n_red", "#C8322B", .5, .05))
rec(prizes, PRZ); PZE = bpy.data.objects.new("pze", None); add(PZE)      # 引いた絵でも何か分かるように、全体を1.25倍にする（床の上・列の真ん中を中心に）
for o_ in PRZ:
    if o_.parent is None: o_.parent = PZE; o_.matrix_parent_inverse = Matrix.Translation((0, 3.30, -FL))
PZE.location = (0, -3.36, FL); PZE.scale = (1.25,) * 3
CX, CY, CT = 1.02, -2.94, FL + .97 - LEG_DROP      # 台所の台（まん中・高さ）
def kitchen():
    """料理の場面: 台・まな板・鍋・重箱・大皿"""
    bbox("ktp", (2.05, .46, .045), V3((CX, CY, CT - .022)), WD, r=.06); bbox("ktf", (1.96, .38, CT - .045 - FL), V3((CX, CY, FL + (CT - .045 - FL) / 2)), pmat("ktw", "#E8DFC8", .7, .05, 8, .05), r=.01)
    for j in range(4): bbox(f"ktd{j}", (.44, .012, CT - .16 - FL), V3((CX - .72 + j * .48, CY - .194, FL + (CT - .045 - FL) / 2)), WD, r=.03); fsphere(f"ktk{j}", .014, V3((CX - .56 + j * .48, CY - .208, CT - .17)), STEEL)
    bbox("mana", (.30, .20, .022), V3((CX - .72, CY + .02, CT + .011)), pmat("hinoki", "#E3C08C", .6, .1, 12, .1), r=.1)
    for j in range(6): c = j % 2; fsphere(f"kama{j}", .034, V3((CX - .82 + j * .030, CY + .02, CT + .034)), pmat("kam" + str(c), ("#F7F3EE", "#EE8E9B")[c], .5, .03), (.38, 1, .8))      # 紅白のかまぼこ
    do = pmat("donabe", "#7A4A34", .45, .1, 10, .05); N = V3((CX - .24, CY, CT)); bbox("knr", (.28, .24, .04), N + V3((0, 0, .02)), STEEL, r=.1); fsphere("knb", .145, N + V3((0, 0, .045)), do, (1, 1, .58)); cyl_p("knc", .150, .022, N + V3((0, 0, .12)), do); cyl_p("knd", .132, .012, N + V3((0, 0, .130)), pmat("dashi", "#D9A766", .25, .05)); rs = random.Random(8)
    for q in range(16): a = q * 2.4; r = .11 * math.sqrt((q + .5) / 16); c = ("#F6F2E6", "#5E9E48", "#E8792B", "#9A6A44")[q % 4]; fsphere(f"kgu{q}", .024, N + V3((math.cos(a) * r, math.sin(a) * r, .138)), pmat("gu" + c, c, .6, .05), (1, 1, .5))
    for b in (0, 1):      # 重箱2つ（おせち）
        p = V3((CX + .20 + b * .30, CY - .02, CT)); bbox(f"ju{b}", (.25, .25, .075), p + V3((0, 0, .0375)), pmat("urushi", "#1C1416", .2, .03), r=.06); bbox(f"jui{b}", (.225, .225, .004), p + V3((0, 0, .0755)), pmat("urushir", "#B5302A", .3, .03), r=.02)
        for q in range(9): c = ("#F2C230", "#E8792B", "#F7F3EE", "#3A2418", "#EE8E9B", "#5E9E48", "#C8322B", "#F0D9A0", "#8A5A36")[(q * 2 + b * 4) % 9]; bbox(f"juf{b}{q}", (.062, .062, .030), p + V3(((q % 3 - 1) * .071, (q // 3 - 1) * .071, .088)), pmat("os" + c, c, .55, .08), r=.35)
    cyl_p("ozr", .15, .014, V3((CX + .84, CY, CT + .007)), pmat("n_wht", "#F7F3E8", .3, .03))
    for q in range(8): a = q * math.tau / 7; r = .085 if q < 7 else 0; fsphere(f"ebi{q}", .034, V3((CX + .84 + math.cos(a) * r, CY + math.sin(a) * r, CT + .035)), pmat("ebi", "#E8663C", .45, .1), (1.3, .7, .7))
    for j in range(7): fsphere(f"yug{j}", .03 + .008 * j, N + V3((.02 * math.sin(j * 1.7), 0, .19 + j * .055)), pmat("yuge2", "#FFFFFF", 1, 0, emit=.25), (1, 1, .8)) if False else None
rec(kitchen, KITCH); OTAMA = koro("otama", (0, 0, 0)); OTAMA.parent = RT(6); rec(lambda: (cyl_p("ota1", .0065, .23, V3((0, .010, -.075)), WDD, OTAMA, (math.radians(-10), 0, 0)), fsphere("ota2", .030, V3((0, .032, -.195)), WDD, (1, 1, .6), OTAMA)), KITCH); HOCHO = koro("hocho", (0, 0, 0)); rec(lambda: (bbox("hoc1", (.012, .085, .032), V3((0, -.060, 0)), STEEL, parent=HOCHO, r=.1), bbox("hoc2", (.018, .070, .022), V3((0, .018, .004)), WDD, parent=HOCHO, r=.2)), KITCH)
rec(lambda: [(bbox(f"ct{i}", (.135, .070, .026), V3((0, -.545, 1.00)), pmat(f"ctm{i}", c, .4, .04), (math.radians(-30), 0, 0), RT(i), r=.4), [fsphere(f"ctb{i}{s}", .011, V3((s * .042, -.552, 1.016)), M_WIRE if s < 0 else pmat("n_red", "#C8322B", .5), (1, 1, .6), RT(i)) for s in (-1, 1)]) for i, c in ((12, "#2F62C0"), (13, "#F2C230"), (8, "#3FA08A"), (9, "#F4F2EC"))], CTRL)      # ゲームのコントローラー
def omikan():
    T_ = TC[0] + V3((0, 0, TOP)); mikan("tm", T_ + V3((0, .02, 0)), 7)
    for j, (x, y) in enumerate(((.02, -.30), (.30, -.02), (-.02, .31), (-.30, .03))): cyl_p(f"ty{j}", .030, .06, T_ + V3((x, y, .03)), pmat("yunomi", "#3F6F7F", .4, .1)); cyl_p(f"tz{j}", .025, .004, T_ + V3((x, y, .061)), pmat("ocha", "#8FA03C", .1, .02))
    cyl_p("sbz", .10, .012, T_ + V3((.24, .24, .006)), pmat("n_wht", "#F7F3E8", .3, .03)); [bbox(f"sbs{j}", (.055, .055, .012), T_ + V3((.24 + .045 * math.cos(j * 1.5), .24 + .045 * math.sin(j * 1.5), .020 + .006 * (j % 2))), pmat("senbei", "#C98A3E", .8, .12, 40, .1), (0, 0, j), r=.4) for j in range(5)]
rec(omikan, KOTM); KTILE = [o for o in KOT[0] if o.name.startswith(("stK", "stk"))]
rec(lambda: (bbox("gmb", (1.09, .008, .60), V3((-1.10, Y1 - .298, FL + .76)), glow("gmsky", "#6FB7F2", 1.0), r=.005), bbox("gmg", (1.09, .009, .13), V3((-1.10, Y1 - .300, FL + .525)), glow("gmgr", "#4FAE5A", 1.0), r=.005), [bbox(f"gmk{j}", (.10, .009, .05), V3((x, Y1 - .302, FL + z)), glow("gmy", "#F2C230", 1.2), r=.1) for j, (x, z) in enumerate(((-1.42, .78), (-1.30, .78), (-.86, .88)))], [fsphere(f"gmc{j}", .045, V3((x, Y1 - .305, FL + .62)), glow(f"gmc{j}", c, 1.2), (1, .2, 1.1)) for j, (x, c) in enumerate(((-1.35, "#E8453C"), (-.95, "#3C6BE8")))]), CTRL)      # テレビに映るゲーム（架空）
WF = [bbox("h_wf", (2 * RXH, .1, CH - FL), V3((0, Y0 - .05, (CH + FL) / 2)), pmat("h_wall", "#D9C9A8"), r=.001)]      # 手前の壁（ゲームの場面だけ）
def hold(i, B, nm, droop=0.0):
    """お年玉のふくろを、手の実際の場所に付ける（手から離れて浮かせない）。高校生＝両手の間に扇、中学生＝右手に1枚、祖父母＝両手の間に3枚"""
    R, L = V3(B["R"]["hand"].location), V3(B["L"]["hand"].location); m_ = (R + L) / 2
    if i in (8, 10):
        for j in range(6): a_ = (-.55 + j * .22) * (1 - .80 * droop); e = bpy.data.objects[f"om{i}{j}"]; e.location = m_ + V3((math.sin(a_) * .13, .030 + .007 * j, .040 + math.cos(a_) * .075 - .07 * droop)); e.rotation_euler = (droop * .30, -a_, math.pi)
    elif i in (12, 13): e = bpy.data.objects[f"o1{i}"]; e.location = R + V3((-.004, .030, .055)); e.rotation_euler = (0, .10, math.pi)
    elif i in (14, 15) and nm == "toshi":
        for j in range(3): e = bpy.data.objects[f"og{i}{j}"]; e.location = m_ + V3((-.045 + j * .045, .030 + .007 * j, .060)); e.rotation_euler = (0, .2 - j * .2, math.pi)
def stride(x, T, D, x0=0.0):
    """歩いて、だんだん遅くなって止まる。x＝時刻・T＝止まる時刻・D＝道のり・x0＝始めに進んでいる割合。返すのは (進んだ割合, (足の角度, 歩幅), 残りの割合)。足の角度は進んだ距離から決めるので、足がすべらない。歩幅は速さに合わせて0へ"""
    q = min(1.0, x0 + (1 - x0) * max(0.0, x) / T); a = 1 - (1 - q) ** 2; return a, feet(a * D, D), 1 - q
def mix(a, b, k):
    """両手の行き先を、a から b へ。大きくふり上げる手は、外へふくらませる（肩のすぐ横を通すと、腕の向きが1コマで変わって、手が飛ぶ）"""
    return tuple(V3(x).lerp(V3(y), k) + (V3((g * .20, .16, 0)) * math.sin(math.pi * max(0, min(1, k))) if V3(y).z - V3(x).z > .3 else V3((0, 0, 0))) for x, y, g in zip(a, b, (1, -1)))
def bow(B, deg, hands):
    """上半身を前へ倒す（頭・胴・腕は1つの固まりのまま、脚の付け根を軸に回す）。put_person のあとに呼ぶ"""
    a = math.radians(deg); B["bow"] = a; B["torso_rx"] -= a; C_ = V3((0, -.80, HIP_Z)); R_ = Quaternion((1, 0, 0), -a); h = [C_ + R_ @ (V3(x) - C_) for x in hands]; pose_body(B, *h); B["head"].rotation_euler[0] -= a * .55
def legs_on(i, on): vis([x for l in PEOPLE[NM[i]]["legs"] for o in l[:3] for x in [o] + list(o.children_recursive)] + [bpy.data.objects[f"{n_}{200 + i}{sx}"] for n_ in ("legtop", "legjoint") for sx in (-1, 1)], on)
LAP = []      # こたつに入る人の、腰のまわりに掛かるふとん（無いと、服のすそがふとんの上に浮いて見える）
def lap():
    for k_ in range(4):
     for s in range(4): o = lathe(f"lap{k_}{s}", [(.36, 0), (.335, .035), (.29, .09), (.235, .16), (.190, .225), (.152, .264), (.108, .280)], TC[k_] + Rz(s) @ V3((0, -.755, 0)) + V3((0, 0, FL + .045)), bpy.data.materials[f"fut{k_ % 2 ^ (k_ // 2)}m"], 40); o.scale = (1.0, .82, 1); o.rotation_euler = (0, 0, s * math.pi / 2)
rec(lap, LAP)
# アガった人（奥の席＝席2）の手牌: 14枚。倒すと、表が上になる
TAO = [bpy.data.objects[f"stK0{44 + q}"] for q in range(13)]; TAOC = "m2 m3 m4 p3 p4 p5 p6 p7 p8 s5 s6 s7 z7 z7".split(); TAO.append(TAO[0].copy()); add(TAO[-1]); TAO[-1].name = "stK0ts"; KOT[0].append(TAO[-1]); KTILE.append(TAO[-1])
for o_, c_ in zip(TAO, TAOC): o_.data = deck_mesh(c_, BK_A)
def taoshi(k):
    """k=0 立っている〜1 倒れた。台に付いた辺を軸に、向こうへ倒す（右の牌ほど少し遅れる）"""
    for q, o in enumerate(TAO):
        z = max(0, min(1, k * 1.35 - .35 * q / 13)); f_ = math.pi / 2 * z * z; Q_ = Rz(2).to_quaternion() if hasattr(Rz(2), "to_quaternion") else Rz(2); qt = Q_ @ Quaternion((1, 0, 0), math.pi / 2 - f_); c = V3((-.170 + q * .0268 + (.012 if q == 13 else 0), -.335 + TT / 2 - TT / 2 * math.cos(f_) + TL / 2 * math.sin(f_), TOP + TT / 2 * math.sin(f_) + TL / 2 * math.cos(f_))); o.rotation_quaternion = qt; o.location = TC[0] + Rz(2) @ c - qt @ V3((0, 0, TT / 2))
PROT, PROF = 1.05, .58      # サングラスが顔におさまる時刻・飛んでいる秒数
SUNG = []; SGE = {}
def sungla(i):
    """サングラス（頭に付ける。原点＝目の高さ）"""
    e = bpy.data.objects.new(f"sung{i}", None); add(e); e.parent = PEOPLE[NM[i]]["body"]["head"]; SGE[i] = e; bk = pmat("sg_b", "#0D0E12", .12, .02); [bbox(f"sgl{i}{sx}", (.082, .012, .062), V3((sx * .046, .115, -.001)), bk, (0, 0, math.radians(-sx * 20)), e, r=.30) for sx in (-1, 1)]; bbox(f"sgb{i}", (.030, .010, .012), V3((0, .124, .010)), bk, parent=e, r=.2)
    for sx in (-1, 1): curve_line(f"sgt{i}{sx}", [V3((sx * x_, y_, .012)) for x_, y_ in ((.080, .103), (.092, .092), (.107, .066), (.117, .030), (.121, -.010))], .0048, bk).parent = e
    [fsphere(f"sgk{i}{j}", .010, V3((.078, .131, .022)), glow("sg_k", "#FFF6D0", 9), (1.9, .3, .22) if j else (.22, .3, 1.9), e) for j in (0, 1)]      # 角の光
rec(lambda: [sungla(i) for i in (14, 15)], SUNG)
OTM2, OTO2, ASO, ITA, HIT, STR = [], [], [], {}, {}, {}; HANET = .62; HANE0 = .10      # HANET＝羽根が相手へ届く秒（山なりの高さは、重力から 9.8×HANET²÷8 ＝ 約47cm）
rec(lambda: [otoshi(f"on{i}{j}", RT(i), V3((0, -.5, 1.07)), (0, 0, 0), 1.0, OC[j % 3]) for i in (12, 13) for j in range(6)], OTM2)      # オチ: 中学生が扇のように持つ
rec(lambda: [otoshi(f"oq{i}", RT(i), V3((0, -.485, 1.05)), (0, .08, 0), .62) for i in (8, 10)], OTO2)      # オチ: 高校生は小さいのが1枚
def asobi():
    """お正月の遊び: 羽子板2枚と羽根・こま2つ・たこ"""
    red, gold, wd = pmat("n_red", "#C8322B", .5, .05), pmat("n_gold", "#D9B04A", .35, .05, metal=.6), pmat("hinoki", "#E3C08C", .6, .1, 12, .1)
    for i, c in ((12, "#C8322B"), (13, "#2F62C0")):
        e = bpy.data.objects.new(f"ita{i}", None); add(e); e.parent = RT(i); ITA[i] = e; bbox(f"ita{i}a", (.100, .014, .165), V3((0, .035, .115)), wd, parent=e, r=.12); bbox(f"ita{i}b", (.026, .018, .10), V3((0, .035, 0)), wd, parent=e, r=.2)
        for sy in (-1, 1): bbox(f"ita{i}c{sy}", (.082, .004, .140), V3((0, .035 + sy * .008, .118)), pmat("it" + c, c, .5, .04), parent=e, r=.1); fsphere(f"ita{i}d{sy}", .026, V3((0, .035 + sy * .010, .125)), gold, (1, .15, 1), e)
    h = bpy.data.objects.new("hane", None); add(h); ASOE["hane"] = h; fsphere("hane0", .020, V3((0, 0, 0)), M_WIRE, (1, 1, 1), h)
    for j in range(5): a = math.tau * j / 5; bbox(f"hane{j + 1}", (.022, .004, .075), V3((math.cos(a) * .018, math.sin(a) * .018, .045)), pmat("hn" + str(j % 3), ("#E8453C", "#F7F3E8", "#F2C230")[j % 3], .7, .04), (math.radians(16) * math.sin(a), math.radians(16) * math.cos(a), a + math.pi / 2), h, r=.2)
    for k, (x, y) in enumerate(((1.16, -42.12), (1.50, -42.22))):
        e = bpy.data.objects.new(f"koma{k}", None); add(e); e.location = (x, y, .022); ASOE[f"koma{k}"] = e
        for nm_, pr, m in (("a", [(.003, 0), (.010, .018), (.052, .048), (.058, .062)], red), ("b", [(.058, .062), (.040, .066)], gold), ("c", [(.040, .066), (.018, .068)], pmat("n_wht", "#F7F3E8", .6, .03)), ("d", [(.018, .068), (.007, .070), (.007, .115), (0, .116)], wd)): o = lathe(f"koma{k}{nm_}", [(r_ * 1.35, z * 1.35) for r_, z in pr], V3((0, 0, 0)), m, 28); o.parent = e
        o = bbox(f"koma{k}m", (.030, .012, .003), V3((.068, 0, .087)), M_WIRE, parent=e, r=.1)      # 回っているのが分かる印
    for j, (ch, c) in enumerate((("寿", "#C8322B"),) + SUITS): ASOE[f"tako{j}"] = suit_tako(f"rt{j}", ch, c, None, V3((0, 0, 0)), k=.80)      # 連だこ: 1本の糸に、寿・萬・筒・索
    ASOE["ito"] = curve_line("ito", [V3((0, 0, 0))] * 42, .0035, M_WIRE)
ASOE = {}; rec(asobi, ASO)
SMA, SMAE = [], {}
exec(compile(open(os.path.join(HERE, "sumaho3d.py"), encoding="utf-8").read(), "sumaho3d.py", "exec"))
def mago(i): SMAE[i] = sumaho(f"sma{i}", RT(i), (0, 0, 0), .150, (0, 0, 0), "oshogatsu", True)      # 孫のスマホ（画面をこちらに向けて見せる。形は sumaho3d.py）
rec(lambda: [mago(i) for i in (12, 8)], SMA)
MGM = {k: sumaho_mat(k) for k in ("oshogatsu", "oshoteam")}      # 「知らないの？」の時は、まだ結果が出ていないので、チーム分けの画面
def mago_scr(k):
    for i in (12, 8): bpy.data.objects[f"sma{i}b"].data.materials[0] = MGM[k]
CHA = []; rec(lambda: (cyl_p("cha1", .034, .062, V3((0, 0, 0)), pmat("yunomi", "#3F6F7F", .4, .1), RT(14)), cyl_p("cha2", .029, .004, V3((0, 0, .031)), pmat("ocha", "#8FA03C", .1, .02), RT(14))), CHA)      # おじいちゃんの湯のみ（手に持つ）
PLACE = {}      # 団らんの場面の居場所: i → (場所, 向き, 座る, 手, 現れる順)
for i, s in ((14, 2), (15, 1), (5, 3), (1, 0)): PLACE[i] = (TC[0] + Rz(s) @ V3((0, -.75, 0)), s * math.pi / 2, 1, "kot", 0)
for i, x in zip((4, 6, 7, 2), (-.72, -.24, .28, .78)): PLACE[i] = (V3((CX + x, CY + .45, 0)), math.pi, 0, "cook", 1)
for i, x, y in ((12, -1.36, .98), (13, -.84, .98), (8, -1.80, .62), (9, -.40, .62)): PLACE[i] = (V3((x, y, 0)), 0, 1, "game", 2)
for i, x, y, a in ((0, .55, .10, 2.35), (10, .98, .38, 2.95), (11, 1.46, .38, 3.35), (3, 1.90, .10, 3.95)): PLACE[i] = (V3((x, y, 0)), a, 0, "talk", 3)
KZ1 = [o for o in INN if o.name.startswith(("rd1", "rd2", "boshi", "bos1", "bos2", "sb1", "pet0", "pet1", "pet2"))]; KZ2 = []      # 床の物: 卓やひな壇がある場面は手前の端／4人が並ぶ場面は、人のうしろの内側（画面の端で切れないように）
rec(lambda: (randoseru("rk1", (-1.40, -.95, FL), .35, "#23262B", "#4A4F57"), randoseru("rk2", (-1.72, -.80, FL), .20, "#C22A30", "#8E1A20"), ball("bk1", (1.36, -1.05, FL + .115)), [pet(f"pk{j}", (1.60 + j * .11, -.85 - .06 * (j % 2), FL), c, l, f) for j, (c, l, f) in enumerate((("#8A4B1E", "#C8322B", .85), ("#E58A1F", "#2E8B57", .6), ("#A9C46A", "#2F62C0", .75)))]), KZ2)
SHP = []; im_ = bpy.data.images.load(arg("--sheet_png", "")); pm_ = bpy.data.materials.new("sheetm"); pm_.use_nodes = True; nt_, bs_ = _nodes(pm_); tx_ = nt_.nodes.new("ShaderNodeTexImage"); tx_.image = im_; nt_.links.new(tx_.outputs[0], bs_.inputs["Base Color"]); bs_.inputs["Roughness"].default_value = .85
me_ = bpy.data.meshes.new("sheet"); w2, h2 = .15, .15 * im_.size[1] / im_.size[0]; me_.from_pydata([(-w2, -h2, 0), (w2, -h2, 0), (w2, h2, 0), (-w2, h2, 0)], [], [(0, 1, 2, 3)]); uv_ = me_.uv_layers.new(); me_.materials.append(pm_)
for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv_.data[k].uv = c
PD = V3((0, -3.35, FL)); rec(lambda: (bbox("pdesk", (1.0, .95, .04), PD + V3((0, 0, .24)), WD, r=.05), [cyl_p(f"pdl{a}{b}", .022, .22, PD + V3((a * .42, b * .40, .11)), WDD) for a in (-1, 1) for b in (-1, 1)]), SHP)
for j, (x, y, a) in enumerate(((-.22, .22, 8), (.21, .24, -7), (-.20, -.20, -5), (.22, -.19, 11))): o = bpy.data.objects.new(f"sheet{j}", me_); add(o); o.location = PD + V3((x, y, .2625 + j * .001)); o.rotation_euler = (0, 0, math.radians(a)); SHP.append(o)
# 「孫と話す時間」の机: 計算の紙のかわりに、お茶とみかん・まわりに座布団（2026-12-24 ユーザーの指定のセリフに合わせる）
RAKU, RAKS = [], {12: (-.92, .16), 13: (-.50, .66), 10: (.50, .66), 8: (.92, .16)}
rec(lambda: (mikan("rk", PD + V3((.02, -.14, .262)), 7), [cyl_p(f"rkc{j}", .036, .062, PD + V3((x, y, .293)), pmat("yunomi" if j % 2 else "yunomi2", "#3F6F7F" if j % 2 else "#A8553F", .4, .1)) for j, (x, y) in enumerate(((-.36, -.02), (-.24, .30), (.24, .30), (.36, -.02)))], [cyl_p(f"rkt{j}", .030, .004, PD + V3((x, y, .322)), pmat("ocha", "#8FA03C", .1, .02)) for j, (x, y) in enumerate(((-.36, -.02), (-.24, .30), (.24, .30), (.36, -.02)))],
             [bbox(f"rkz{i}", (.52, .52, .075), PD + V3((x, y + .02, -FL + FL + .036)), pmat("zabu" + "ab"[k % 2], ("#7A3B52", "#2F4F7A")[k % 2], .9, .10, 60, .1), (0, 0, (-.5, -.15, .15, .5)[k]), r=.22) for k, (i, (x, y)) in enumerate(RAKS.items())]), RAKU)
PEN = bpy.data.objects.new("pen", None); add(PEN); rec(lambda: (cyl_p("pen1", .0055, .15, V3((0, 0, .085)), pmat("pg", "#1F7A4D", .35, .05), PEN), cyl_p("pen2", .0035, .014, V3((0, 0, .006)), M_WIRE, PEN)), SHP)

cam_data = bpy.data.cameras.new("scam"); cam_data.sensor_fit = "HORIZONTAL"; cam_data.sensor_width = 36; cam_data.clip_end = 300; cam_data.clip_start = .02; cam_data.dof.use_dof = True; cam = bpy.data.objects.new("scam", cam_data); add(cam); sc.camera = cam
r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
sc.cycles.max_bounces = 6; r_.resolution_x, r_.resolution_y = [int(x) for x in arg("--size", "540x960").split("x")]; r_.resolution_percentage = 100; r_.image_settings.file_format = "PNG"; r_.use_persistent_data = True
post(bloom=.5, threshold=1.1, disp=.004); r_.use_motion_blur = False; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .25

# ================= 編集 =================
O = OUT_
def LINEUP(i): t, m = divmod(i, 4); return V3(((m - 1.5) * .66, -2.35 + t * .62, t * .52))      # ひな壇に4列（前からチーム0〜3）
from safe import WIDE      # 端が切れてもよいように、少し広めに撮る
DESK, MATCH = ("pain", "jikan", "shiranai", "raku"), ("m2", "m3", "m4"); WINR = {"m2": (15, .75), "m3": (10, .60), "m4": (14, .80)}      # 試合ごとに、アガる人と時刻
GF4 = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))
def seat_r(i, r): return TC[(i % 4) ^ GF4[i // 4][r]], i // 4      # r＝何試合目か（0〜3）。この組み方なら、4試合で、ほかのチームの12人と1回ずつ当たる
for a_ in range(16): assert sorted(b_ for r_9 in range(4) for b_ in range(16) if b_ // 4 != a_ // 4 and seat_r(b_, r_9)[0] is seat_r(a_, r_9)[0]) == [b_ for b_ in range(16) if b_ // 4 != a_ // 4]
SHOTS = [
    ("kazoku", ((-2.30, -4.75, 2.35), (-.98, -1.05, 1.04), 58), ((-2.05, -4.60, 2.25), (-1.02, -1.08, 1.04), 61), 5.6),      # 始まり: こたつで家族麻雀（おじいちゃん・お父さん・お母さん・中学生）
    ("new",    ((.30, -50.2, 5.9), (0, -41.5, 1.60), 82), ((.10, -49.8, 5.7), (0, -41.5, 1.60), 84), 8.0),
    ("room",   ((.55, -8.0, 3.35), (.16, -.95, .95), 49), ((.30, -7.8, 3.15), (.16, -.95, .95), 50), 8.0),
    ("asobi",  ((1.55, -47.6, 1.75), (.02, -41.9, 1.34), 58), ((1.20, -47.3, 1.70), (.02, -41.9, 1.34), 60), 5.6),      # 家の前で、羽根つき・こま回し・たこあげ
    ("game",   ((-.55, 2.86, 1.62), (-1.10, .70, .92), 40), ((-.75, 2.84, 1.56), (-1.10, .70, .94), 41), 4.0),
    ("cook",   ((.80, -6.1, 2.10), (1.04, -2.75, 1.02), 50), ((.95, -5.9, 2.00), (1.04, -2.75, 1.02), 51), 4.0),
    ("talk",   ((-1.55, -4.25, 2.55), (-1.12, -1.15, .98), 50), ((-1.40, -4.10, 2.45), (-1.12, -1.15, .98), 51), 4.5),
    ("toshi",  ((.25, -7.2, 1.95), (0, -2.35, 1.14), 57), ((.05, -7.0, 1.90), (0, -2.35, 1.14), 57), 4.5),
    ("unfair", ((-.25, -7.0, 1.60), (0, -2.35, 1.12), 57), ((-.05, -6.8, 1.55), (0, -2.35, 1.12), 57), 4.0),
    ("gift",   ((.25, -7.4, 1.95), (0, -2.35, 1.14), 55), ((0, -7.2, 1.90), (0, -2.35, 1.14), 55), 5.0),
    ("line",   ((-.50, -9.6, 3.15), (0, -1.6, 1.55), 78), ((.35, -9.6, 3.15), (0, -1.6, 1.55), 80), 5.6),
    ("t0",     ((-.25, -7.0, 1.60), (0, -2.35, 1.12), 57), ((-.05, -6.8, 1.55), (0, -2.35, 1.12), 57), 4.0),
    ("t1",     ((.25, -7.0, 1.60), (0, -2.35, 1.12), 57), ((.05, -6.8, 1.55), (0, -2.35, 1.12), 57), 4.0),
    ("t2",     ((-.25, -7.0, 1.60), (0, -2.35, 1.12), 57), ((-.05, -6.8, 1.55), (0, -2.35, 1.12), 57), 4.0),
    ("t3",     ((.25, -7.0, 1.60), (0, -2.35, 1.12), 57), ((0, -6.8, 1.55), (0, -2.35, 1.12), 57), 4.0),
    ("pro",    ((-.35, -7.3, 1.35), (0, -2.55, 1.16), 60), ((.20, -6.7, 1.30), (0, -2.55, 1.16), 62), 4.0),      # 祖父母は元麻雀プロ: サングラスが上から落ちてきて、顔におさまる
    ("tables", ((0, .10, 7.8), (0, .10, .6), 51), ((0, .10, 7.5), (0, .10, .6), 51), 8.0),
    ("m2",     ((-1.72, -4.35, 2.42), (-1.12, -1.20, .92), 50), ((-1.62, -4.25, 2.36), (-1.12, -1.20, .92), 51), 5.6),      # 2〜4試合目: 1試合ごとに、卓の4人が入れかわる
    ("m3",     ((1.72, -4.35, 2.42), (1.12, -1.20, .92), 50), ((1.66, -4.28, 2.38), (1.12, -1.20, .92), 51), 5.6),
    ("m4",     ((-.95, -4.35, 2.42), (-1.12, -1.20, .92), 50), ((-1.05, -4.20, 2.34), (-1.12, -1.20, .92), 52), 5.6),
    ("pain",   ((.55, -6.15, 2.05), (.02, -2.95, .90), 54), ((.40, -5.95, 1.98), (.02, -2.95, .90), 55), 5.0),      # おじいちゃんが1人で、16人分を計算する
    ("jikan",  ((-.45, -6.05, 1.85), (0, -2.75, 1.00), 55), ((-.30, -5.80, 1.80), (0, -2.75, 1.00), 56), 5.0),
    ("shiranai", ((.10, -6.05, 1.85), (0, -2.75, 1.00), 55), ((0, -5.75, 1.78), (0, -2.75, 1.00), 57), 5.0),
    ("raku",   ((-.30, -6.05, 1.75), (0, -2.90, .92), 54), ((.15, -5.75, 1.62), (0, -2.90, .92), 56), 5.0),      # 計算がすぐ終わって、孫と話す時間ができる
    ("ochi",   ((.20, -7.4, 1.75), (0, -2.35, 1.14), 52), ((0, -7.2, 1.70), (0, -2.35, 1.14), 52), 4.5),      # アプリで逆転した直後のオチ
    ("ap_end", ((-.35, -8.9, 2.75), (0, -1.9, 2.52), 54), ((.25, -8.6, 2.65), (0, -1.9, 2.52), 55), 5.6),      # 締め: 優勝チームが賞品を持って前で喜び、ほかの12人が後ろで拍手。全員が笑顔
]
VO2 = {k: sum(d for _, d in L) + .06 * (len(L) - 1) for k, L in json.load(open(arg("--voice2", ""), encoding="utf-8"))}; PAUSE = {"kazoku": .75, "asobi": 1.35, "new": .9, "room": .8, "game": .55, "cook": .55, "talk": .6, "toshi": .4, "unfair": .5, "gift": .5, "line": .9, "t0": .3, "t1": .3, "t2": .3, "t3": .4, "pro": .75, "tables": .5, "m2": .35, "m3": .65, "m4": .7, "pain": .5, "jikan": .7, "shiranai": .7, "raku": .7, "ochi": 1.3, "ap_end": 1.5}; TS = [0.0]
GIFTC = .12 + sum(d for _, d in dict(json.load(open(arg("--voice2", ""), encoding="utf-8")))["gift"][:1]) + .06      # 「1位のチームに」と言い始める時刻
ASOC = (.72, 1.72)      # 羽根つき → こま → たこ、と切り替える時刻（「こま回しをしたり」と言う時に、こまへ寄る）
for s_ in SHOTS: TS.append(round(TS[-1] + VO2[s_[0]] + PAUSE[s_[0]], 3))
KITE = [False]      # たこを見せる絵か（字が切れない画角の計算に使う）
NOWS = [""]
def pose2(t):
    n = max(0, min(len(SHOTS) - 1, next((k for k in range(len(SHOTS)) if t < TS[k + 1]), len(SHOTS) - 1))); nm, A, B_, fs = SHOTS[n]; NOWS[0] = nm; d = TS[n + 1] - TS[n]; u = t - TS[n]; k = 1 - (1 - u / d) ** 2.0
    KITE[0] = nm == "asobi" and not ASOC[0] < u <= ASOC[1]
    if nm == "asobi" and u > ASOC[0]:
        c_ = u > ASOC[1]; A, B_, fs = (((-.95, -46.1, .60), (-.42, -41.6, 1.98), 43), ((-1.12, -46.0, .58), (-.44, -41.6, 2.02), 44), 8.0) if c_ else (((1.52, -43.86, .56), (1.34, -41.95, .55), 43), ((1.36, -43.82, .52), (1.33, -41.95, .55), 44), 3.6); k = 1 - (1 - (u - ASOC[c_]) / ((d if c_ else ASOC[1]) - ASOC[c_])) ** 2.0
    ext = nm in ("new", "asobi"); top = nm == "tables"; group = nm in ("line", "t0", "t1", "t2", "t3", "pro", "ap_end", "toshi", "unfair", "gift", "ochi"); early = nm in ("kazoku", "room", "game", "cook", "talk"); desk = nm in DESK; pre = early or nm in ("toshi", "unfair", "gift"); vis(INN, not ext); vis(EXT, ext); vis(CEIL, not ext and not top); vis(SHP, desk); vis([o for o in SHP if o.name.startswith(("sheet", "pen"))], desk and nm != "raku"); vis(SMA, nm == "shiranai"); vis(RAKU, nm == "raku"); mago_scr("oshogatsu" if nm == "raku" else "oshoteam"); vis(GIFT, nm in ("gift", "ap_end")); vis(DAN, nm in ("line", "ap_end")); vis([o for o in DAN if o.name.startswith(("dan1", "danb1"))], nm in ("line", "ap_end", "toshi", "gift")); KEYL.energy = 150 if group else 70 if desk else 40 if nm in MATCH else 0; [setattr(bpy.data.lights[f"kl{q}"], "energy", 0 if group else 58) for q in (0, 1)]
    for K in KOT: vis(K, not ext and not group and not desk and not early)
    global STS; STS = 1.0 if early or desk else 1.35
    if early: vis(KOT[0], True); vis(KTILE, False); KEYL.energy = {"kazoku": 45, "room": 60, "game": 45, "cook": 55, "talk": 30}[nm]; vis(KTILE, nm == "kazoku")
    ko.location, ko.rotation_euler = ((-.6, 2.75, FL + 2.3), (math.radians(50), 0, math.radians(170))) if nm == "game" else ((.5, -5.0, FL + 2.4), (math.radians(52), 0, math.radians(8)))
    vis(WF, nm == "game"); vis(KOTM, early and nm != "kazoku"); vis(ASO, nm == "asobi"); vis(OTM2, nm == "ochi"); vis(OTO2, nm == "ochi"); vis(KITCH, early); vis(CTRL, early and nm != "kazoku"); vis(CHA, nm in ("talk", "raku")); vis(LAP, nm in MATCH or top); vis([o for o in LAP if o.name.startswith("lap0")], early or nm in MATCH or top); vis(OTM, nm == "unfair"); vis(OTO, nm == "unfair"); vis(OTH1, nm == "toshi"); vis(GIANT, nm in ("gift", "ap_end")); vis(PILE, nm in ("gift", "ap_end")); vis(PRZ, nm in ("ap_end", "ochi")); PZE.location, PZE.scale = ((.66, -3.02, FL), (.62,) * 3) if nm == "ochi" else ((0, -3.36, FL), (1.25,) * 3)
    for o in INN:
        if (top or group) and o.name.startswith(("ks", "ksp", "ksb", "ksc")): o.hide_render = True
    bg_.inputs[0].default_value = hexc("#9CC4E8" if ext else "#16264F"); bg_.inputs[1].default_value = 1.0 if ext else .7
    k2_ = nm in ("ochi", "t0", "t1", "t2", "t3", "pro", "toshi", "unfair", "gift") or desk; vis(KZ1, not k2_ and not ext and not early); vis([o for o in KZ1 if o.name.startswith(("rd", "bo"))], early or not (k2_ or ext)); vis(KZ2, k2_)
    sw = lambda i: u > d * .42 + .05 * (i // 4) + .02 * (i % 4)      # 「チームに分かれて」で、前の列から順に着替わる
    team((lambda i: False) if ext or pre else sw if nm == "line" else (lambda i: True)); me_t = int(nm[1]) if nm in ("t0", "t1", "t2", "t3") else -1
    GV = GT = None; vis(SUNG, nm == "pro"); HTURN = {}; taoshi(sg(u, .60, .82) if nm == "kazoku" else 0)
    for i in range(16):
        tm, m = divmod(i, 4); ZB[i].location = (0, 0, -50); away = False; PEOPLE[NM[i]]["body"]["bow"] = 0; PEOPLE[NM[i]]["floor"] = early and nm != "kazoku" and PLACE[i][3] == "game" or desk and i == 14; legs_on(i, not (nm in MATCH or top or nm == "kazoku" or early and PLACE[i][3] == "kot"))
        fc_ = None
        if nm == "kazoku":      # こたつで打つ4人。中学生がアガって、手を上げる
            s_ = {5: 0, 14: 1, 12: 2, 0: 3}.get(i); away = s_ is None; w_ = ease(sg(u, .86, 1.14)); hd_ = playhand(i, t)
            if away: B = put_person(i, V3((0, 0, -60)), 0, 0, 1)
            else:
                p = TC[0] + Rz(s_) @ V3((0, -.75, 0)); g_ = ease(sg(u, .34, .58)) * (1 - ease(sg(u, .86, 1.10))); rs_ = PEOPLE[NM[i]]["body"]; hd_ = (V3(rs_["R"]["rest"]).lerp(TB(.10, -.385 + .10 * ease(sg(u, .60, .82)), TOP + .055 - .025 * ease(sg(u, .60, .82))), g_), V3(rs_["L"]["rest"]).lerp(TB(-.10, -.385 + .10 * ease(sg(u, .60, .82)), TOP + .055 - .025 * ease(sg(u, .60, .82))), g_).lerp(V3((-.27 - .03 * math.sin(t * 9), -.70, 1.45)), w_)) if i == 12 else hd_; B = put_person(i, p, s_ * math.pi / 2, 0, 1, None, hd_); fc_ = "joy" if i in (12, 14) and w_ > .3 else "smile"; HTURN[i] = {0: -.42, 14: .30}.get(i, 0)
        elif nm == "asobi":      # 羽根つき（12・13）・こま（8・9）・たこあげ（10）
            q_ = {12: (-.70, -42.45), 13: (.42, -42.35), 8: (.94, -41.62), 9: (1.72, -41.68), 10: (-1.62, -41.75)}.get(i); away = q_ is None or i in (12, 13) and u > ASOC[0] or i in (8, 9) and u > ASOC[1]; p = V3((*q_, 0)) if q_ else V3((0, 0, -60)); th = {12: math.pi + .72, 13: math.pi - .72, 8: math.pi + .35, 9: math.pi - .45, 10: math.pi + .12}.get(i, 0); hd_ = STAND; fc_ = "joy" if (i + int(t * 1.3)) % 2 else "smile"
            if i in (12, 13):      # 自分の番に、羽子板で打つ（打つ瞬間に、板が羽根の来る所へ行く）
                ph_ = (u - HANE0) / HANET - (i == 13); d_ = abs(ph_ - 2 * round(ph_ / 2)) * HANET; k_ = 1 - ease(min(1, d_ / .20)); sd_ = -1 if i == 12 else 1; h_ = V3((sd_ * .235, -.66, 1.06)).lerp(V3((sd_ * .215, -.56, 1.17)), k_); hd_ = (h_, STAND[1]) if sd_ > 0 else (STAND[0], h_)      # 相手の側の手で持つ
            elif i == 10: hd_ = (V3((.262, -.64, 1.24 + .02 * math.sin(t * 5))), STAND[1])
            elif i in (8, 9): hd_ = ((.05, -.56, 1.00), (-.05, -.56, 1.00))
            if i in ITA:      # 打つ瞬間の手の場所を先に出しておく（腕の届く長さで決まるので、計算だけでは板とずれる）
                sd_ = -1 if i == 12 else 1; h_ = V3((sd_ * .215, -.56, 1.17)); B = put_person(i, p, th, .02, 0, None, (h_, STAND[1]) if sd_ > 0 else (STAND[0], h_)); HIT[i] = PEOPLE[NM[i]]["root"].matrix_basis @ (V3(B["R" if sd_ > 0 else "L"]["hand"].location) + V3((0, .052, .118)))
            B = put_person(i, p, th, .02, 0, None, hd_ if not away else STAND)
            if i in (8, 9): bow(B, 13 + 2 * math.sin(t * 3 + i), hd_)
            if i in ITA: sd_ = -1 if i == 12 else 1; ITA[i].location = V3(B["R" if sd_ > 0 else "L"]["hand"].location)
            if i == 10: STR["a"] = PEOPLE[NM[i]]["root"].matrix_basis @ V3(B["R"]["hand"].location)
        elif ext:
            x = (m - 1.5) * .74 + (.55 if m > 1 else -.55) + (.12 if tm % 2 else -.12); y = -2.65 + tm * 1.22; x, y = {14: (-.34, -.62), 15: (.34, -.62), 12: (-1.45, .98), 13: (1.45, .98)}.get(i, (x, y)); T_ = d * .66 + .08 * tm + .03 * m; a_, ph, r_q = (1.0, None, 0.0) if i in (14, 15) else stride(u, T_, 2.9, .30); sx = -1 if x < 0 else 1; p = O + V3((x + sx * 2.9 * (1 - a_), y, 0)); ph = None if r_q <= 0 else ph; tn = ease(sg(1 - r_q, .62, .97)); up_ = ease(sg(u, T_ - .10 + .05 * (i % 3), T_ + .25 + .05 * (i % 3))) if i not in (14, 15) else 1.0      # 祖父母が玄関の前で待ち、家族が左右から歩いてくる → 止まったらカメラを向いて手をふる
            B = put_person(i, p, math.pi + sx * -.95 * (1 - tn), .02, 0, ph, STAND if not (i * 5) % 3 else mix(STAND, cheer(i, t), up_))
        elif early:      # 団らん: こたつ・料理・ゲーム・立ち話。広い絵では、まとまりごとに増えていく
            p, th, si, hd_, o_ = PLACE[i]; hz = 0; ph = None
            if nm == "room" and hd_ == "talk":      # 新しく来た4人が、手前から歩いて入ってきて止まる（ぽんと現れさせない）
                j = (0, 10, 11, 3).index(i); e_ = V3(((-1.12, -.38, .36, 1.10)[j], (-4.15, -4.45, -4.45, -4.20)[j], 0)); s0 = V3((e_.x * .8, -6.9 - .15 * j, 0)); q_, ph, r_q = stride(u, d * .84 + .05 * j, (e_ - s0).length); p = s0.lerp(e_, q_); th = 0; ph = ph if r_q > 0 else None
            wv = math.sin(t * 6 + i * 1.3); w2 = math.sin(t * 3.1 + i * 2.1)
            hands = {"kot": (V3((.25 + .03 * wv, -.74, 1.40 + .02 * w2)), None) if nm == "room" and i in (14, 15, 5) else (V3((.20 + .03 * wv, -.62, 1.10 + .05 * w2)), None) if i == 5 else (V3((.040, -.530 + .02 * w2, 1.10 + .03 * w2)), V3((-.040, -.530 + .02 * w2, 1.10 + .03 * w2))) if i == 14 else None, "game": (V3((.062, -.560 + .012 * wv, .985)), V3((-.062, -.560 - .012 * wv, .985))),
                     "cook": {4: (V3((.05, -.50, 1.05 + .035 * (1 + math.cos(t * 13)))), V3((-.10, -.50, 1.03))), 6: (V3((.04 + .075 * math.cos(t * 7), -.47 + .05 * math.sin(t * 7), 1.20)), V3((-.17, -.52, 1.04))), 7: (V3((.10, -.50, 1.10 + .04 * w2)), V3((-.12, -.52, 1.04))), 2: (V3((.12, -.50, 1.08)), V3((-.12, -.50, 1.08 + .03 * w2)))}.get(i),
                     "talk": (V3((.20, -.64, 1.18 + .07 * w2)), V3((-.178, -.775, .91))) if i in (10, 3) else STAND}[hd_]
            B = put_person(i, p, th + (.05 * wv if hd_ == "game" else 0), (0 if hd_ == "kot" else FL - .52 if si else FL) + hz, si, ph, STAND if nm == "room" and hd_ == "talk" else hands); fc_ = "joy" if i % 3 == 0 else "smile"
            if i == 14: m_ = (V3(B["R"]["hand"].location) + V3(B["L"]["hand"].location)) / 2; CHA[0].location = m_ + V3((0, .012, .010)); CHA[1].location = m_ + V3((0, .012, .041))
            if hd_ == "game": ZB[i].location = V3((p.x, p.y, FL + .035)) if not away else (0, 0, -50); ZB[i].rotation_euler = (0, 0, th)
            if i == 6: OTAMA.location = V3(B["R"]["hand"].location) + V3((0, .012, .010))
            if i == 4: HOCHO.location = B["R"]["hand"].matrix_world.translation if False else p + Matrix.Rotation(th, 3, "Z") @ V3((.05, .30, 0)) + V3((0, 0, hz + CT + .035 + .035 * (1 + math.cos(t * 13)))); HOCHO.rotation_euler = (0, 0, 0)
        elif nm in ("toshi", "unfair", "gift"):
            R1, R2 = {"toshi": ((12, 14, 15, 9), (8, 10, 11, 13)), "unfair": ((8, 10, 12, 13), ()), "gift": ((14, 15), (0, 8, 12, 5, 10, 13))}[nm]; away = i not in R1 + R2; j = R1.index(i) if i in R1 else R2.index(i) if i in R2 else 0; fc_ = "joy" if (i + int(t * 1.2)) % 2 else "smile"
            HOLD = (V3((.055, -.55, 1.00)), V3((-.055, -.55, 1.00))); ONE = (V3((.10, -.58, 1.08)), STAND[1])
            if i in R1: p = V3(((j - 1.5) * .60 + (.05 if j > 1 else -.05) * (nm == "unfair"), -2.35, 0)) if len(R1) == 4 else V3(((j - .5) * .78, -2.45, 0)); hands = ONE if nm == "unfair" and i in (12, 13) else HOLD if i in (14, 15) or nm == "unfair" else (cheer(i, t)[0], STAND[1]); hop = max(jump(u, 1.15 + .12 * (i == 10), .13), jump(u, 1.62 + .12 * (i == 10), .08)) if nm == "unfair" and i in (8, 10) else 0
            else: p = V3(((j - (len(R2) - 1) / 2) * (.62 if len(R2) == 4 else .50) + (.31 if len(R2) == 4 else 0) * 0, -1.73, 0)); hands = (cheer(i, t)[0], STAND[1]); hop = .52 + jumps(u, i, .09, 1.1)      # 後ろの列は、ひな壇の1段目に立つ
            if nm == "unfair" and i in (12, 13): fc_ = "worry"
            if nm == "gift" and i == 14: hands = (V3((.13, -.60, 1.00)), V3((-.13, -.60, 1.00))); ge.location = p + V3((0, -.31, FL + .53)); ge.rotation_euler = (0, 0, .10 * math.sin(u * 2))
            if nm == "gift" and i == 15: hands = (V3((.15, -.58, 1.00)), V3((-.15, -.58, 1.00)))
            B = put_person(i, p, math.pi, FL + hop, 0, None, hands)
            if nm == "unfair" and i in (12, 13): B["head"].rotation_euler[0] -= .24      # マイナス＝うつむく
            hold(i, B, nm)
            if nm == "gift" and i in (14, 15): L_ = .07 * ease(sg(u, GIFTC + .15, GIFTC + .65)); h_ = [V3((s_ * (.13 if i == 14 else .15), -.60 if i == 14 else -.58, 1.00 + L_)) for s_ in (1, -1)]; pose_body(B, *h_); (setattr(ge.location, "z", ge.location.z + L_ * STS) if i == 14 else None)      # 賞品を、よく見えるように持ち上げる
            if nm == "toshi" and i in (12, 14):      # おじいちゃんが、となりの孫へ1枚手わたす
                g_ = ease(sg(u, .30, .72)); b_ = ease(sg(u, .92, 1.30)); r1, r2 = V3((.055, -.55, 1.00)), V3((.235, -.63, 1.02)); l1, l2, l3 = V3(STAND[1]), V3((-.215, -.63, 1.02)), V3((-.030, -.555, 1.03))
                if i == 14: pose_body(B, r1.lerp(r2, g_ * (1 - b_)), V3((-.055, -.55, 1.00))); hold(i, B, nm); GV = (B, p)
                else: pose_body(B, V3(STAND[0]).lerp(V3((.030, -.555, 1.03)), b_), l1.lerp(l2, g_).lerp(l3, b_)); GT = (B, p)
        elif nm == "ochi":
            R1 = (8, 10, 14, 12, 13); away = i not in R1; j = R1.index(i) if not away else 0; dr = ease(sg(u, .55, 1.25)); p = V3(((-1.18, -.62, .04, .64, 1.22)[j], -2.35, 0)); win = i > 11
            hop = max(jump(u, .30 + .10 * j + k_ * .62, .17 - .02 * k_) for k_ in range(2)) if win and i != 14 else jump(u, .55, .08) if win else 0
            hands = (V3((.055, -.55, 1.04)), V3((-.055, -.55, 1.04))) if win and i != 14 else (V3((.23, -.70, 1.26 + .02 * math.sin(t * 8))), STAND[1]) if win else (V3((.10, -.58, 1.08 - .06 * dr)), STAND[1])      # 「不公平だ！」と逆: 中学生が扇の束、高校生は小さい1枚
            B = put_person(i, p, math.pi, FL + hop, 0, None, hands); fc_ = "joy" if win else "smile" if u < .5 else "worry"
            R_, L_ = V3(B["R"]["hand"].location), V3(B["L"]["hand"].location); m_ = (R_ + L_) / 2
            if i in (12, 13):
                for j in range(6): a_ = -.55 + j * .22 + .03 * math.sin(t * 9 + j); e = bpy.data.objects[f"on{i}{j}"]; e.location = m_ + V3((math.sin(a_) * .13, .030 + .007 * j, .040 + math.cos(a_) * .075)); e.rotation_euler = (0, -a_, math.pi)
            if not win and not away: B["head"].rotation_euler[0] -= .36 * dr; e = bpy.data.objects[f"oq{i}"]; e.location = R_ + V3((-.004, .030, .055)); e.rotation_euler = (0, .10, math.pi)
        elif desk:      # おじいちゃんが低い机で計算。孫たちが、後ろで待つ → スマホを見せる → 大助かり
            Q_ = {"pain": {}, "jikan": {12: (-.62, .98), 13: (.62, .98)}, "shiranai": {12: (-.74, .62), 8: (.74, .62), 13: (-.30, 1.18), 10: (.32, 1.18)}, "raku": RAKS}[nm]; away = i != 14 and i not in Q_
            if i == 14:
                k_ = {"pain": 0, "jikan": 0, "shiranai": ease(sg(u, .30, .60)), "raku": 1}[nm]; q9 = u * 13; wr = V3((.060 + .050 * math.sin(u * 2.1) + .008 * math.sin(q9), -.470 + .010 * math.cos(q9 * 1.3), 1.035)); lf = V3((-.150, -.500, 1.030)); th_ = sg(math.sin(u * 2.6 + .6), .55, .95) if nm == "jikan" else 0      # 書く手。ときどき、頭に手をやる
                h_ = (wr.lerp(V3((.10, -.545, 1.10)), k_), lf.lerp(V3((-.18, -.690, 1.27)), ease(th_)).lerp(V3((-.10, -.545, 1.10)), k_))
                if nm == "raku": y_ = ease(sg(u, 2.75, 3.05)); h_ = tuple(V3((s9 * .045, -.560, 1.075)).lerp(V3((s9 * (.10 + .02 * math.sin(u * 7)), -.600, 1.16)), y_) for s9 in (1, -1))      # 湯のみを両手で持って聞く → 笑う
                B = put_person(i, PD + V3((0, .60, -FL)), math.pi, FL - .52, 1, None, h_); B["head"].rotation_euler[0] -= .30 * (1 - k_); fc_ = "joy" if nm == "raku" else "n" if nm == "shiranai" else "worry"; HTURN[i] = {"shiranai": .30 * ease(sg(u, .35, .65)) - .60 * ease(sg(u, 1.25, 1.55)), "jikan": .10 * math.sin(u * 5), "raku": -.42 * ease(sg(u, .10, .40)) + .84 * ease(sg(u, 1.40, 1.75)) - .42 * ease(sg(u, 2.70, 3.00)) + .05 * math.sin(u * 3)}.get(nm, 0); PENH = PEOPLE[NM[i]]["root"].matrix_basis @ V3(B["R"]["hand"].location)
                if nm == "raku":
                    m_ = (V3(B["R"]["hand"].location) + V3(B["L"]["hand"].location)) / 2; CHA[0].location = m_ + V3((0, .012, .010)); CHA[1].location = m_ + V3((0, .012, .041))
            elif nm == "raku" and not away:      # 孫が、おじいちゃんを囲んで座って話す: 左の中学生 → 右の高校生 → みんなで笑う
                x, y = Q_[i]; tk = {12: (.05, 1.45), 8: (1.50, 2.70)}.get(i); on_ = bool(tk) and tk[0] < u < tk[1]; la = ease(sg(u, 2.75, 3.05)); g9 = math.sin(u * 9 + i); hs = (V3(STAND[0]).lerp(V3((.16 + .05 * g9, -.60, 1.16 + .05 * math.cos(u * 7))), .95 if on_ else .0), V3(STAND[1]).lerp(V3((-.16 + .04 * g9, -.60, 1.12 + .05 * math.sin(u * 8))), .95 if on_ else .0)) if tk else (V3((.13, -.70, .93)), V3((-.13, -.70, .93)))
                if tk: q8 = ease(sg(u, tk[0], tk[0] + .25)) * (1 - ease(sg(u, tk[1] - .2, tk[1] + .1))); hs = (V3((.13, -.70, .93)).lerp(V3((.16 + .05 * g9, -.60, 1.16 + .05 * math.cos(u * 7))), q8), V3((-.13, -.70, .93)).lerp(V3((-.16 + .04 * g9, -.60, 1.12 + .05 * math.sin(u * 8))), q8))
                B = put_person(i, PD + V3((x, y, -FL)), math.pi + math.atan2(-x, 1.25), FL - .50 + .012 * la * abs(math.sin(u * 9 + i)), 1, None, hs); fc_ = "joy" if la > .4 else ("smile" if math.sin(u * 21) > -.2 else "n") if on_ else "smile"; HTURN[i] = (.22 if x < 0 else -.22) + .06 * math.sin(u * 2.3 + i)
            else:
                x, y = Q_.get(i, (0, 0)); p = PD + V3((x, y, -FL)); show_ = nm == "shiranai" and i in (12, 8); sx = 1 if x < 0 else -1; a_ = ease(sg(u, .10 + .25 * (i == 8), .45 + .25 * (i == 8))) if nm == "shiranai" else 1
                y9 = ease(sg(math.sin(u * 1.9 + (i == 13) * 1.4), .3, .9)) if nm == "jikan" else 0; hop = 0
                out = (V3((sx * -.235, -.650, 1.12)) if show_ else None); hs = STAND if not show_ else (STAND[0], V3(STAND[1]).lerp(V3((-.235, -.640, 1.10)), a_)) if sx > 0 else (V3(STAND[0]).lerp(V3((.235, -.640, 1.10)), a_), STAND[1])      # 内側の手で、おじいちゃんとこちらに見せる（外側だと、画面の端にかかる）
                if nm == "jikan": hs = (V3(STAND[0]).lerp(V3((.045, -.575, 1.20)), y9), STAND[1])      # あくび
                B = put_person(i, p, math.pi + sx * .42 * (1 if show_ else 0), FL + hop, 0, None, hs); fc_ = "worry" if nm == "jikan" else "joy" if i in (8, 13) else "smile"
                if show_: h_ = V3(B["L" if sx > 0 else "R"]["hand"].location); e = SMAE[i]; e.location = h_ + V3((0, .024, .100)); e.rotation_euler = (math.radians(-6), 0, sx * -.12)
        elif nm == "ap_end":      # 優勝＝中学生と祖父母のチーム（12〜15）が前。ほかの3チームは、ひな壇の1〜3段で拍手
            c_ = .020 + .075 * abs(math.sin(t * 9 + i)); z = jumps(u, i, .10, .9) if tm == 3 else 0
            if tm == 3: p = V3(((m - 1.5) * .66, -2.75, 0)); hands = (cheer(i, t)[0], STAND[1])
            else: q_ = LINEUP(i + 4); p = V3((q_.x, q_.y, 0)); z += q_.z; hands = (V3((c_, -.545, 1.06)), V3((-c_, -.545, 1.06)))
            if i == 14: hands = (V3((.13, -.60, 1.00)), V3((-.13, -.60, 1.00))); z = 0; ge.location = p + V3((0, -.31, FL + .53)); ge.rotation_euler = (0, 0, .10 * math.sin(u * 2))
            if i == 15: hands = (V3((.15, -.58, 1.00)), V3((-.15, -.58, 1.00))); z = 0
            B = put_person(i, p, math.pi, FL + z, 0, None, hands)
        elif nm == "line": t0_ = d * .42 + .05 * tm + .02 * m - .17; z = jump(u, t0_, .14); up_ = ease(sg(u, t0_ - .26, t0_ + .18)) * (1 - ease(sg(u, t0_ + .30, t0_ + .62))); B = put_person(i, LINEUP(i), math.pi, FL + LINEUP(i).z + z, 0, None, mix(STAND, (cheer(i, t)[0], STAND[1]), up_))
        elif nm == "pro":      # 祖父母が前、中学生が両わき。サングラスが落ちてきたら、孫が両手を上げて喜ぶ
            away = tm != 3; p = V3(({12: -1.08, 13: 1.08, 14: -.33, 15: .33}[i], -2.35 if i < 14 else -2.72, 0)) if not away else V3((0, 0, -60)); k_ = ease(sg(u, PROT + .10, PROT + .40)); hop = jump(u, PROT + .16 + .08 * (i == 13), .13) if i in (12, 13) else 0
            B = put_person(i, p, math.pi, FL + hop, 0, None, mix(STAND, cheer(i, t), k_) if i in (12, 13) else mix(STAND, ((.075, -.565, 1.10), STAND[1]) if i == 14 else (STAND[0], (-.075, -.565, 1.10)), k_)); fc_ = ("joy" if u > PROT else "smile") if i < 14 else "smile"
        elif group:
            away = tm != me_t; p = V3((((m - 1.5) if tm < 3 else (-1.5, 1.5, -.5, .5)[m]) * .74, -2.35, 0)) if not away else V3((0, 0, -60))
            hop = jump(u, .12 + .07 * m, .11); hands = (V3(STAND[0]).lerp(cheer(i, t)[0], ease(sg(u, .02 + .07 * m, .30 + .07 * m))), STAND[1])
            B = put_person(i, p, math.pi, FL + hop, 0, None, hands)
        else:
            C, s = seat_r(i, int(nm[1]) - 1) if nm in MATCH else seat(i); p = C + Rz(s) @ V3((0, -.8 + SHIFT, 0)); hd_ = playhand(i, t)      # 場面の頭から、もう座っている（座った形のまま寄せると、物がすべったように見える）。脚はふとんの中（LAP）
            if nm in MATCH and i == WINR[nm][0]: k_ = ease(sg(u, WINR[nm][1], WINR[nm][1] + .22)); hd_ = (V3(PEOPLE[NM[i]]["body"]["R"]["rest"]).lerp(V3((.26 + .02 * math.sin(t * 9), -.70, 1.45)), k_), V3(PEOPLE[NM[i]]["body"]["L"]["rest"]).lerp(V3((-.26 - .02 * math.sin(t * 9), -.70, 1.45)), k_)); fc_ = "joy" if k_ > .3 else "smile"
            B = put_person(i, p, s * math.pi / 2, 0, 1, None, hd_)
        B["head"].rotation_euler[2] = math.radians((14 if ext else 7) * math.sin(t * 1.1 + i * 1.7)) + HTURN.get(i, 0)
        face_set(FACES, 200 + i, fc_ or ("smile" if nm in MATCH and i % 3 == 0 else ("joy" if i % 3 == 0 else "smile") if nm in ("new", "ap_end", "t0", "t1", "t2", "t3", "pro") or (nm == "line" and u > d * .5) else "n"))      # 紹介・賞品・締めは笑顔
        if away: PEOPLE[NM[i]]["root"].location = (0, 0, -60)
    if ext:
        for o, x, y, z0, v, ph in SNF: o.hide_render = True      # 朝は晴れ
    if desk: w9 = nm in ("pain", "jikan"); PEN.location = PENH + V3((.004, -.030, -.052)) if w9 else PD + V3((.06, .07, .2715)); PEN.rotation_euler = (.42 + .10 * math.sin(u * 13), .30, 0) if w9 else (math.radians(90), 0, .7)      # 書いている間は手に持ち、終わったら机に寝かせる
    if nm == "asobi":
        n_ = math.floor((u - HANE0) / HANET); q_ = (u - HANE0) / HANET - n_; a, b = (HIT[12], HIT[13]) if n_ % 2 == 0 else (HIT[13], HIT[12]); h = ASOE["hane"]; h.scale = (1.9,) * 3; pz = .5 * 9.8 * HANET ** 2 * q_ * (1 - q_); h.location = a.lerp(b, q_) + V3((0, 0, pz)); v = (b - a) / HANET + V3((0, 0, 9.8 * HANET * (.5 - q_))); h.rotation_euler = (-v).to_track_quat("Z", "Y").to_euler(); h.location.z -= 60 * (u > ASOC[0])      # 山なりに飛び、おもりが前になる
        vis([ASOE["koma0"], ASOE["koma1"]] + list(ASOE["koma0"].children_recursive) + list(ASOE["koma1"].children_recursive), u <= ASOC[1])
        for k in (0, 1): ASOE[f"koma{k}"].rotation_euler = (.10 * math.cos(u * 5 + k), .10 * math.sin(u * 5 + k), u * 17 + k); ASOE[f"koma{k}"].scale = (1.55,) * 3
        KP = [V3((-1.34 + .74 * j + .07 * math.sin(u * 1.5 - j * .7), -41.55 - .04 * j, 2.86 + .10 * j + .07 * math.sin(u * 2.2 - j * .9))) for j in range(4)]; sp_ = ASOE["ito"].data.splines[0]; PT_ = []
        for j, kp_ in enumerate(KP): T_ = ASOE[f"tako{j}"]; T_.location = kp_; T_.rotation_euler = (math.radians(-10), .10 * math.sin(u * 2.4 - j), .12 * math.sin(u * 1.7 - j))      # 風のゆれが、手前のたこから順に伝わる
        for a_, b_, n_, sg_ in ((STR["a"], KP[0], 12, .16), (KP[0], KP[1], 10, .05), (KP[1], KP[2], 10, .05), (KP[2], KP[3], 10, .05)): PT_ += [a_.lerp(b_, j / (n_ - 1)) - V3((0, -.03, sg_ * 4 * (j / (n_ - 1)) * (1 - j / (n_ - 1)))) for j in range(n_)]
        for j, p_ in enumerate(PT_): sp_.points[j].co = (p_.x, p_.y, p_.z, 1)
    if nm == "pro":      # サングラス: 重力どおりの山なりで1回転して飛んできて、鼻の上で小さく1回はねる
        bpy.context.view_layer.update()
        for q_, e in SGE.items():
            T_ = PROT - .06 * (q_ == 15); y_ = (u - T_ + PROF) / PROF; hd = PEOPLE[NM[q_]]["body"]["head"].matrix_world; W1 = hd @ V3((0, 0, -.018)); W0 = V3((W1.x * 1.9, W1.y - 2.45, FL + 2.45)); kx = math.sin(math.pi * sg(u, PROT + .18, PROT + .58)); vis([o for o in e.children if o.name.startswith("sgk")], kx > .02)
            if y_ < 0: e.location = (0, 0, 80)
            elif y_ < 1: e.location = hd.inverted() @ (W0.lerp(W1, y_) + V3((0, 0, .5 * 9.8 * PROF ** 2 * y_ * (1 - y_)))); e.rotation_euler = (-math.tau * (1 - y_), 0, .5 * (1 - y_))
            else: e.location = (0, 0, -.018 + max(0, .020 * (1 - ((u - T_ - .07) / .07) ** 2))); e.rotation_euler = (0, 0, 0)
            for o in e.children:
                if o.name.startswith("sgk"): o.delta_scale = (max(.01, kx),) * 3
    if GV and GT:      # 手わたす1枚: おじいちゃんの右手 → 孫の左手 → 胸の前
        wl_ = lambda q, h: (RT(q).matrix_basis @ V3(h)); e = bpy.data.objects["og142"]; hA, hB = wl_(14, GV[0]["R"]["hand"].location), wl_(12, GT[0]["L"]["hand"].location); k_ = ease(sg(u, .72, .92)); o_ = RT(14).matrix_basis.inverted(); e.location = o_ @ (hA.lerp(hB, k_) + V3((0, -.035, .075))); e.rotation_euler = (0, .10, math.pi)
    a, b = V3(A[0]).lerp(V3(B_[0]), k), V3(A[1]).lerp(V3(B_[1]), k); cam.location = a; cam.rotation_euler = ((0, 0, 0) if top else (b - a).to_track_quat("-Z", "Y").to_euler()); cam_data.lens = (A[2] + (B_[2] - A[2]) * k) * WIDE; cam_data.dof.focus_distance = (b - a).length; cam_data.dof.aperture_fstop = fs
    bpy.context.view_layer.update(); return nm
def heads():
    from bpy_extras.object_utils import world_to_camera_view as wc; o = {}
    for i in range(16):
        q = PEOPLE[NM[i]]["body"]["head"].matrix_world.translation; v = wc(sc, cam, q)
        if v.z > 0 and q.z > -5: o[str(i)] = [round(v.x, 3), round(1 - v.y, 3)]
    o["_ph"] = sumaho_quads(sc, cam); return o
from framefit import Fit, rect_of      # 端が切れても、人が途中で切れない画角（カメラが切り替わるごとに計算）
FIT = Fit(sc, cam, PEOPLE, texts={**{f"たこ{j}": rect_of(ASOE[f"tako{j}"], on=lambda: KITE[0]) for j in range(4)}, **{f"孫{i}のスマホ": rect_of(bpy.data.objects[f"sma{i}b"], on=lambda: NOWS[0] == "shiranai") for i in (12, 8)}}); SEGF = []
for i, s_ in enumerate(SHOTS): e_ = [TS[i]] + [TS[i] + x for x in {"asobi": ASOC}.get(s_[0], ())] + [TS[i + 1]]; SEGF += [(s_[0] + (str(j) if j else ""), e_[j], e_[j + 1]) for j in range(len(e_) - 1)]
ALL16 = tuple(NM); FITO = {"new": dict(must=ALL16), "line": dict(must=ALL16), "tables": dict(must=ALL16), "ap_end": dict(must=ALL16, top=.432), "cook": dict(must=("c2", "c4", "c6", "c7"), hide=("c1", "c5", "c8", "c12", "c14", "c15")), "asobi2": dict(must=("c10",)), "talk": dict(hide=("c0", "c3", "c10", "c11")), "game": dict(hide=("c6",))}      # 16人いることを見せる絵は、全員を入れる
from onaji import onaji, Modosu; MD = Modosu(PEOPLE, (), globals()); pose2 = MD.wrap(pose2)      # どの順に描いても、同じ秒は同じ絵にする（毎コマ、始めの形に戻してから作る。onaji.py）
FIT.plan(SEGF, pose2, OUT, FITO, part=arg("--fit_only", ""))
if arg("--fit_only", ""): sys.exit(0)
NF2 = int(TS[-1] * FPS); nm2i = {s_[0]: i for i, s_ in enumerate(SHOTS)}; only = arg("--frames", "")
todo = eval(only, {"range": range, "NF": NF2, "S": lambda k, u=.6: int((TS[nm2i[k]] + (TS[nm2i[k] + 1] - TS[nm2i[k]]) * u) * FPS)}) if only else range(NF2)
json.dump(dict(fps=FPS, shots=[dict(key=s_[0], t=[TS[i], TS[i + 1]]) for i, s_ in enumerate(SHOTS)]), open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
import koma; koma.hon(arg, OUT, FPS, todo, lambda t: (pose2(t), FIT.apply(t))[0], lambda: {**heads(), "_cut": FIT.cut()}, lambda: bodies_check(PEOPLE))      # --onaji・--yure（描く前の確かめ）と、--times（本番）は、ここで終わる
for f in ([todo] if isinstance(todo, int) else todo):
    fp = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(fp): continue
    t0 = time.time(); nm = pose2(f / FPS); FIT.apply(f / FPS); json.dump({**heads(), "_cut": FIT.cut()}, open(fp[:-4] + ".json", "w")); bodies_check(PEOPLE); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, nm, round(time.time() - t0, 1), flush=True)
print("DONE", flush=True)

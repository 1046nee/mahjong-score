# -*- coding: utf-8 -*-
"""「職場で麻雀大会」（docs/video-sokode.md の5。台本は daihon.py の shokuba）。scene.py --scene shokuba。
今は**構成を確かめる静止画だけ**（場面ごとに1枚）。--frames に場面の名前をカンマで並べる（無ければ全部）。出力は <名前>.png と、頭の場所の <名前>.json。
部屋: 縦長の会議室。前（-y）に空き、奥へ 2列×5段 の10卓。左の壁は窓（高い階）・上に横断幕・右前に ホワイトボード。
人: 顔のちがう16人（c0〜c15）と、その人たちを写した24人（席をうめる。clone）。役職はハチマキの字で見せる（情報は物に書く）。
席: 卓 t・席 s（0＝手前・1＝右・2＝奥・3＝左）のチームは (t + [2,1,3,0][s]) % 10 ＝ どの卓も4チームから1人ずつ・どのチームも4人。
"""
import ast, time
import numpy as np
from mathutils import Quaternion
from bpy_extras.object_utils import world_to_camera_view as _wc
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import jansou_sim as JS
from safe import WIDE
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
def borrow(fn, names):
    """ほかの場面のファイルから、名前を挙げた関数だけを読む（組み立ては動かさない）"""
    src = open(os.path.join(HERE, fn), encoding="utf-8").read(); tr = ast.parse(src); tr.body = [n for n in tr.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert len(tr.body) == len(names), (fn, names); exec(compile(tr, fn, "exec"), globals())
exec(compile(open(os.path.join(HERE, "towns3d.py"), encoding="utf-8").read(), "towns3d.py", "exec")); kit()
borrow("jansou3d.py", ["text3d", "ease", "sg", "Rz", "cyl_p", "deck_mesh", "wall_slot", "walls", "play", "static_tiles", "P_", "TB", "sit", "legs_pose", "place_body", "carpet"])
borrow("hachinin3d.py", ["rec", "fit", "koro", "kids", "vis"]); borrow("shinseki3d.py", ["lathe"]); borrow("smile3d.py", ["_line", "smile_kit", "face_set"])
V3 = Vector; FONT = os.environ.get("CZ_FONT", ""); TW, TL, TT = JS.TW, JS.TL, JS.TT; TOP = JS.TOP; WY = .262; HALF = 17 * TW / 2; Q180 = Quaternion((1, 0, 0), math.pi)
DECK = [f"{s}{n}" for s in "mps" for n in range(1, 10) for _ in range(4)] + [f"z{n}" for n in range(1, 8) for _ in range(4)]
BK_A = mat("bk_A", "#1C8A5F", .3); BK_B = mat("bk_B", "#F0A21C", .3); _TM = {}; PLAY = play()
SEAT = {}; SIT_DROP = .22; SC1 = 1.0; SHIFT = .135; LEAN = 3.0      # いすに座る。背すじは伸ばす
RX, Y0, Y1, RH = 3.9, -6.8, 11.4, 3.0; CX_, DY = 1.72, 2.2; TC = [V3(((-CX_, CX_)[t % 2], DY * (t // 2), 0)) for t in range(10)]
TEAM = ("若手", "課長", "部長", "社長・副社長", "総務", "営業", "開発", "経理", "広報", "人事"); TCOL = ("#e60012", "#0075c2", "#00a040", "#f39800", "#9b26b6", "#e6b400", "#ff5ca8", "#8b5a2b", "#00b5cc", "#5f3dc4")      # アプリのチームの色の順（index.html の TEAM_COLORS）
TMM = [mat(f"tm{k}", c, .7) for k, c in enumerate(TCOL)]; team_of = lambda t, s: (t + (2, 1, 3, 0)[s]) % 10
STEEL = pmat("mc_steel", "#AEB6BD", .28, .12, 12, 0, metal=.9); WHT = pmat("of_w", "#F6F7F7", .55, .02); FELT = pmat("of_felt", "#0F6B4E", .95, .06, 40, .05); INK_ = pmat("of_ink", "#18343B", .7, .02); RED_ = pmat("of_red", "#D0342C", .6, .03); ORG = pmat("of_org", "#E75620", .5, .03); OAK = pmat("of_oak", "#D9C3A0", .5, .08, 10, .05)
def clone(e):
    """木ごと写す（形のデータは共有）。返すのは (新しい根, [(元, 写し), …])"""
    L = [e] + list(e.children_recursive); M = {}
    for o in L: c = o.copy(); add(c); M[o] = c
    for o in L:
        if o.parent in M: M[o].parent = M[o.parent]; M[o].matrix_parent_inverse = o.matrix_parent_inverse.copy()
    return M[e], [(o, M[o]) for o in L[1:]]
def parented(e, f):
    a = set(bpy.data.objects); f(); L = [o for o in bpy.data.objects if o not in a and o != e]
    for o in L:
        if o.parent is None: o.parent = e
    return L
# ================= 会議室 =================
ROOM, CEIL, BAN, WB, FRONT = [], [], [], [], []
def room():
    fl = carpet("of_floor", "#93A1AC", "#86949F"); YM = (Y0 + Y1) / 2; bbox("floor", (2 * RX, Y1 - Y0, .1), V3((0, YM, -.05)), fl, r=.001); wl = pmat("of_wall", "#FAFAF7", .85, .02)
    bbox("wb_", (2 * RX, .12, RH), V3((0, Y1, RH / 2)), wl, r=.001); bbox("wr_", (.12, Y1 - Y0, RH), V3((RX, YM, RH / 2)), wl, r=.001); FRONT.append(bbox("wf_", (2 * RX, .12, RH), V3((0, Y0, RH / 2)), wl, r=.001))
    for z, h in ((.42, .84), (2.80, .40)): bbox(f"wl{z}", (.12, Y1 - Y0, h), V3((-RX, YM, z)), wl, r=.001)      # 左の壁: 窓の下と上
    n = 8; w = (Y1 - Y0) / n; al = pmat("of_al", "#C9D0D4", .35, .04, metal=.5)
    for i in range(n + 1): bbox(f"wm{i}", (.10, .09, 1.78), V3((-RX, Y0 + w * i, 1.72)), al, r=.03)
    for z in (.86, 2.58): bbox(f"wh{z}", (.14, Y1 - Y0, .05), V3((-RX, YM, z)), al, r=.02)
    for i in range(n):      # ブラインド（上のほうだけ下ろしてある）
        for j in range(5): bbox(f"bl{i}{j}", (.05, w - .14, .006), V3((-RX + .08, Y0 + w * (i + .5), 2.52 - j * .055)), WHT, (0, math.radians(22), 0), r=.1)
    for z in (.05,): bbox("base_r", (.03, Y1 - Y0, .10), V3((RX - .07, YM, z)), al, r=.05); bbox("base_b", (2 * RX, .03, .10), V3((0, Y1 - .07, z)), al, r=.05)
    CEIL.append(bbox("ceil", (2 * RX, Y1 - Y0, .1), V3((0, YM, RH + .05)), pmat("of_ceil", "#FFFFFF", .9, .02), r=.001))
    for j in range(6):
        for x in (-1.9, 1.9): CEIL.append(bbox(f"led{j}{x}", (1.7, .34, .02), V3((x, -5.0 + j * 2.9, RH - .012)), glow("of_led", "#FFFFFF", 2.0), r=.02))
        L = bpy.data.lights.new(f"al{j}", "AREA"); L.shape = "RECTANGLE"; L.size = 5.6; L.size_y = .8; L.energy = 88; L.color = hexc("#FFFBF4")[:3]; o = bpy.data.objects.new(f"al{j}", L); add(o); o.location = (0, -5.0 + j * 2.9, RH - .06); o.visible_camera = False
    # 外: 高い階から見たビル
    for k, (x, y, w_, d, h, c) in enumerate(((-13, -6, 7, 7, 1.6, "#C6D0D8"), (-12, 2.5, 6, 6, 4.6, "#AEBCC8"), (-19, 8, 9, 8, 7.5, "#D9DEE2"), (-11.5, 10.5, 5, 6, .9, "#B9C4CC"), (-26, -2, 11, 10, 10.5, "#9FB0BE"), (-24, 17, 10, 10, 5.5, "#C2CCD4"))): building(f"bd{k}", V3((x, y, h - 40)), w_, d, 40, c, lit=.0)
    bbox("gnd", (160, 160, .2), V3((-90, 0, -40)), pmat("of_gnd", "#8FA08C", .95, .1), r=.001)
    # 右の壁: 掛け時計・お知らせの紙・ウォーターサーバー・観葉植物
    ck = V3((RX - .07, -.4, 2.15)); cyl_p("clk", .22, .04, ck, INK_, None, (0, math.radians(90), 0)); cyl_p("clk2", .195, .046, ck, WHT, None, (0, math.radians(90), 0)); [bbox(f"clh{j}", (.006, .012, l_), ck + V3((-.027, math.sin(a) * l_ / 2, math.cos(a) * l_ / 2)), INK_, (-a, 0, 0), r=.1) for j, (a, l_) in enumerate(((2.1, .11), (0.0, .16)))]
    for k, (y, z, c) in enumerate(((1.3, 1.62, "#CFE6EC"), (1.78, 1.55, "#FCE7C8"), (2.24, 1.64, "#DCEBD6"), (3.7, 1.6, "#CFE6EC"), (4.2, 1.6, "#F4D9D3"))): bbox(f"pst{k}", (.012, .32, .44), V3((RX - .07, y, z)), pmat("ps" + c, c, .8, .02), r=.01); [bbox(f"psl{k}{j}", (.004, .22 - .05 * (j % 2), .016), V3((RX - .078, y, z + .12 - j * .06)), INK_, r=.05) for j in range(4)]
    ws = V3((RX - .30, -1.55, 0)); bbox("wsv", (.32, .34, .98), ws + V3((0, 0, .49)), WHT, r=.08); cyl_p("wsb", .135, .40, ws + V3((0, 0, 1.20)), pmat("of_wat", "#8FCBE6", .08, .02)); bbox("wsk", (.05, .20, .05), ws + V3((-.18, 0, .78)), INK_, r=.2)
    if ph_ok():
        for k, p in enumerate(((RX - .45, Y1 - .55, 0), (-RX + .5, Y1 - .55, 0), (-RX + .50, -5.6, 0))):
            try: ph_model(f"plant{k}", "potted_plant_02", V3(p), k * 1.3, 1.5)
            except Exception as e: print("植木なし", e)
    # 奥の壁: スクリーン（「本日の議題 麻雀」を映す）
    bbox("scr", (3.6, .03, 1.5), V3((0, Y1 - .09, 1.50)), WHT, r=.01); bbox("scr2", (3.7, .08, .08), V3((0, Y1 - .10, 2.28)), al, r=.1)
    if not os.environ.get("POSTER_PNG"): fit(text3d("scrt1", "本日の議題", V3((-.95, Y1 - .11, 2.02)), .3, INK_, ext=.001), 1.35); fit(text3d("scrt2", "麻　雀", V3((0, Y1 - .11, 1.42)), .7, RED_, ext=.001), 2.3)
rec(room, ROOM)
def screen_mat(name, kind):
    """パソコンの画面: 表計算（hyo）・グラフ（graph）・メール（mail）。どの製品の画面でもない柄"""
    H_, W_ = 144, 240; A = np.ones((H_, W_, 4), np.float32); c = lambda h: hexc(h)[:3]; A[:, :, :3] = c("#F7FAFB"); A[-14:, :, :3] = c({"hyo": "#2E8B57", "graph": "#2F62C0", "mail": "#5A6B86"}[kind]); r = random.Random(len(kind))
    if kind == "hyo":
        for y in range(10, 126, 12): A[y, 6:-6, :3] = c("#C9D3D6")
        for x in range(6, 236, 32): A[8:126, x, :3] = c("#C9D3D6")
        for y in range(13, 122, 12):
            for x in range(10, 226, 32): A[y:y + 5, x:x + r.randrange(8, 24), :3] = c("#51666A" if r.random() < .8 else "#D0342C")
    elif kind == "graph":
        for q in range(8): h = r.randrange(24, 92); A[12:12 + h, 16 + q * 27:34 + q * 27, :3] = c(("#4C8FD6", "#E8A53C")[q % 2])
        A[10:12, 8:-8, :3] = c("#51666A")
    else:
        for q in range(8): y = 112 - q * 14; A[y:y + 8, 10:18, :3] = c("#D0342C" if q < 5 else "#C9D3D6"); A[y + 1:y + 6, 26:26 + r.randrange(90, 190), :3] = c("#51666A" if q < 5 else "#A9B5B8")
    im = bpy.data.images.new(name, W_, H_); im.pixels.foreach_set(A.ravel()); m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m); tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; nt.links.new(tx.outputs[0], bs.inputs["Base Color"]); nt.links.new(tx.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = .75; bs.inputs["Roughness"].default_value = .3; return m
SMT = {}
def gamen(name, w_, h_, par, loc, kind, rx=90):
    """画面の板（uv 付き。正面は -y）"""
    if kind not in SMT: SMT[kind] = screen_mat("scr_" + kind, kind)
    me = bpy.data.meshes.new(name); me.from_pydata([(-w_ / 2, 0, -h_ / 2), (w_ / 2, 0, -h_ / 2), (w_ / 2, 0, h_ / 2), (-w_ / 2, 0, h_ / 2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for q, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[q].uv = c
    me.materials.append(SMT[kind]); o = bpy.data.objects.new(name, me); add(o); o.parent = par; o.location = loc; o.rotation_euler = (math.radians(rx - 90), 0, 0); return o
def img_mat(name, png, glow_=0.0):
    im = bpy.data.images.load(png); m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m); tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; nt.links.new(tx.outputs[0], bs.inputs["Base Color"]); nt.links.new(tx.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = glow_; bs.inputs["Roughness"].default_value = .8; return m
if os.environ.get("POSTER_PNG"):      # 奥の壁: イラスト入りのポスター（poster_shot.py。2026-12-23 ユーザーの指定）
    SMT["poster"] = img_mat("posterm", os.environ["POSTER_PNG"], .35); rec(lambda: gamen("pstr", 3.6, 1.5, None, V3((0, Y1 - .110, 1.50)), "poster"), ROOM)
PCB, PCG = pmat("of_pcb", "#23272C", .45, .03), pmat("of_pcg", "#C3C9CD", .35, .03, metal=.4)
def monitor(name, p, a=0.0, kind="hyo"):
    """机の上のパソコン: 画面・足・キーボード・マウス"""
    e = koro(name, p, a); bbox(name + "1", (.56, .030, .345), V3((0, .09, .30)), PCB, parent=e, r=.04); gamen(name + "2", .525, .305, e, V3((0, .0735, .305)), kind); bbox(name + "3", (.05, .035, .16), V3((0, .115, .09)), PCG, parent=e, r=.1); bbox(name + "4", (.23, .17, .014), V3((0, .10, .007)), PCG, parent=e, r=.1)
    bbox(name + "5", (.42, .13, .016), V3((-.03, -.13, .010)), WHT, parent=e, r=.06); [bbox(f"{name}k{q}", (.385, .020, .006), V3((-.03, -.085 - q * .029, .020)), pmat("of_key", "#D9DEE1", .6, .02), parent=e, r=.1) for q in range(4)]; fsphere(name + "6", .030, V3((.25, -.13, .012)), PCB, (.75, 1.15, .55), e); return e
def laptop(name, p, a=0.0, kind="graph"):
    e = koro(name, p, a); bbox(name + "1", (.33, .23, .015), V3((0, 0, .0085)), PCG, parent=e, r=.05); [bbox(f"{name}k{q}", (.285, .021, .004), V3((0, .065 - q * .029, .0175)), PCB, parent=e, r=.1) for q in range(4)]; bbox(name + "t", (.10, .055, .003), V3((0, -.078, .0172)), pmat("of_tp", "#AEB6BA", .4, .02), parent=e, r=.05)
    s_ = koro(name + "s", (0, .115, .016), 0, math.radians(-18)); s_.parent = e; bbox(name + "2", (.33, .010, .215), V3((0, .006, .108)), PCG, parent=s_, r=.04); gamen(name + "3", .305, .185, s_, V3((0, -.0005, .110)), kind); return e
def files(name, p, a, n, seed):
    """背の太いファイルを並べる（白いラベルつき）"""
    e = koro(name, p, a); r = random.Random(seed); x = 0
    for q in range(n): w_ = r.uniform(.050, .078); c = r.choice(("#2F62C0", "#3E8E5A", "#D0342C", "#F0F2F3", "#2B3A44", "#E8A53C")); bbox(f"{name}{q}", (w_ - .003, .24, .30), V3((x + w_ / 2, 0, .15)), pmat("fl" + c, c, .55, .03), parent=e, r=.05); bbox(f"{name}l{q}", (w_ * .62, .004, .12), V3((x + w_ / 2, -.121, .19)), WHT, parent=e, r=.03); fsphere(f"{name}r{q}", .011, V3((x + w_ / 2, -.121, .070)), PCB, (1, .4, 1), e); x += w_
    return e
def denwa(name, p, a=0.0): e = koro(name, p, a); bbox(name + "1", (.19, .20, .040), V3((0, 0, .025)), PCB, (math.radians(10), 0, 0), e, r=.1); bbox(name + "2", (.052, .20, .034), V3((-.062, 0, .062)), PCB, (math.radians(10), 0, 0), e, r=.3); [bbox(f"{name}k{q}", (.020, .018, .008), V3((.010 + (q % 3) * .028, .030 - (q // 3) * .027, .054 - (q // 3) * .005)), PCG, (math.radians(10), 0, 0), e, r=.2) for q in range(12)]; bbox(name + "3", (.080, .030, .006), V3((.038, .070, .062)), pmat("lcd", "#B9CDA8", .3, .02), (math.radians(10), 0, 0), e, r=.1)
def mug(name, p, c): cyl_p(name, .036, .085, V3(p) + V3((0, 0, .043)), pmat("mg" + c, c, .35, .03)); cyl_p(name + "c", .031, .004, V3(p) + V3((0, 0, .086)), pmat("of_cof", "#4A2E1C", .2, .03)); curve_line(name + "h", [V3(p) + V3((.036 + .022 * math.sin(math.pi * q / 8), 0, .022 + .044 * q / 8)) for q in range(9)], .0055, pmat("mg" + c, c, .35, .03))
def trays(name, p, a=0.0): e = koro(name, p, a); [(bbox(f"{name}t{q}", (.25, .33, .012), V3((0, 0, .008 + q * .070)), pmat("of_tray", "#5A6B72", .5, .03), parent=e, r=.04), bbox(f"{name}p{q}", (.21, .297, .012 + .010 * (q % 2)), V3((0, -.012, .022 + q * .070)), WHT, parent=e, r=.02)) for q in range(3)]; [bbox(f"{name}s{a_}{b_}", (.012, .012, .15), V3((a_ * .118, b_ * .158, .080)), pmat("of_tray", "#5A6B72", .5, .03), parent=e, r=.1) for a_ in (-1, 1) for b_ in (-1, 1)]
def hako(name, p, a, s_=(.44, .32, .30), tx="書類"):
    e = koro(name, p, a); bx = pmat("of_box", "#C99A63", .85, .08, 30, .05); bbox(name + "1", s_, V3((0, 0, s_[2] / 2)), bx, parent=e, r=.02); bbox(name + "2", (.055, s_[1] + .004, .004), V3((0, 0, s_[2] + .001)), pmat("of_tp2", "#E3C893", .4, .02), parent=e, r=.1); o = fit(text3d(name + "3", tx, V3((0, -s_[1] / 2 - .003, s_[2] * .55)), .1, INK_, ext=.001), .15); o.parent = e; return e
def fukugoki(p, a):
    """複合機（コピー機）"""
    e = koro("fk", p, a); w2 = pmat("of_fk", "#E4E8EA", .5, .03); bbox("fk1", (.60, .60, .78), V3((0, 0, .41)), w2, parent=e, r=.04); bbox("fk2", (.62, .60, .13), V3((0, .01, 1.02)), w2, parent=e, r=.10); bbox("fk3", (.58, .56, .10), V3((0, .02, .90)), pmat("of_fkd", "#4A545A", .6, .03), parent=e, r=.03); [bbox(f"fkd{q}", (.52, .012, .13), V3((0, -.302, .15 + q * .155)), pmat("of_fk2", "#D3D9DC", .5, .03), parent=e, r=.05) for q in range(4)]; [bbox(f"fkh{q}", (.16, .012, .018), V3((0, -.310, .19 + q * .155)), PCB, parent=e, r=.2) for q in range(4)]
    bbox("fkp", (.26, .13, .014), V3((.12, -.34, 1.02)), PCB, (math.radians(28), 0, 0), e, r=.06); gamen("fkg", .17, .085, e, V3((.10, -.350, 1.031)), "mail", 28 - 0); bbox("fko", (.30, .22, .010), V3((-.05, -.05, .872)), WHT, (0, 0, .12), e, r=.02); [bbox(f"fkw{a_}{b_}", (.05, .05, .04), V3((a_ * .24, b_ * .24, .02)), PCB, parent=e, r=.2) for a_ in (-1, 1) for b_ in (-1, 1)]
def shigoto():
    """部屋のまわりの、仕事の物（大会のために、わきへ寄せてある）"""
    cb, dk = pmat("of_cab", "#D5DADC", .5, .03), pmat("of_dk", "#E9E4DA", .5, .05, 10, .05)
    for q in range(6):      # 左の窓の下の低い棚
        y = -1.55 + q * 1.62; bbox(f"cb{q}", (.44, 1.58, .74), V3((-RX + .32, y, .37)), cb, r=.02); [bbox(f"cbh{q}{b_}", (.014, .16, .018), V3((-RX + .546, y + b_ * .40, .60)), PCB, r=.2) for b_ in (-1, 1)]; bbox(f"cbt{q}", (.47, 1.60, .024), V3((-RX + .32, y, .752)), dk, r=.03)
    Z = .765; X = -RX + .30; files("fa", (X, -2.20, Z), math.pi / 2, 7, 3); monitor("ma", (X, -1.05, Z), math.pi / 2 + .10, "hyo"); denwa("da", (X + .04, -.45, Z), math.pi / 2); laptop("la", (X, .35, Z), math.pi / 2 - .12, "graph"); mug("ga", (X + .10, .78, Z), "#D9728A"); files("fb", (X, 1.15, Z), math.pi / 2, 8, 5); trays("ta", (X, 2.15, Z), math.pi / 2); monitor("mb", (X, 3.05, Z), math.pi / 2, "mail"); files("fc", (X, 4.0, Z), math.pi / 2, 9, 8); laptop("lb", (X, 5.2, Z), math.pi / 2, "hyo"); files("fd", (X, 6.1, Z), math.pi / 2, 8, 9)
    for q, (y, kd) in enumerate(((1.05, "mail"), (2.75, "hyo"), (4.45, "graph"), (6.15, "hyo"))):      # 右の壁へ寄せた仕事の机
        C = V3((RX - .42, y, 0)); bbox(f"wd{q}", (.66, 1.42, .030), C + V3((0, 0, .70)), dk, r=.03); bbox(f"wdr{q}", (.52, .38, .62), C + V3((.02, .48, .345)), cb, r=.03); [bbox(f"wdh{q}{z}", (.012, .14, .016), C + V3((-.246, .48, .18 + z * .19)), PCB, r=.2) for z in range(3)]; [cyl_p(f"wdl{q}{b_}", .018, .69, C + V3((-.28, b_ * .66, .345)), STEEL) for b_ in (-1,)]
        monitor(f"mc{q}", C + V3((.06, -.18, .716)), -math.pi / 2, kd); denwa(f"dc{q}", C + V3((.10, .52, .716)), -math.pi / 2); mug(f"gc{q}", C + V3((-.16, .28, .716)), ("#3FA08A", "#F2C230", "#2F62C0", "#E8792B")[q]); bbox(f"fs{q}", (.004, .07, .07), C + V3((.013, -.40, 1.10)), pmat("of_fsn", "#F6DE6A", .8, .02), (0, 0, .1), r=.02)
    fukugoki((-RX + .55, -3.55, 0), math.pi / 2 + .55); hako("hk1", (-RX + .60, -2.72, 0), math.pi / 2 + .2); hako("hk2", (-RX + .60, -2.72, .302), math.pi / 2 - .1, (.40, .30, .24), "備品"); hako("hk3", (.30, -.62, 0), .25, (.42, .32, .28), "書類"); laptop("lc", (.30, -.62, .284), .15, "mail"); files("fe", (-.44, -.55, 0), -.2, 5, 12)
    for q, (x, y, a, c) in enumerate(((-.62, .55, .3, "#2B2F36"), (.70, 1.5, -.4, "#5A3A26"), (-.66, 2.9, .2, "#2B3A56"), (.64, 3.9, -.2, "#2B2F36"))):      # 床に置いた通勤かばん
        e = koro(f"kb{q}", (x, y, 0), a); bbox(f"kb1{q}", (.36, .11, .26), V3((0, 0, .13)), pmat("kbn" + c, c, .5, .04), parent=e, r=.12); curve_line(f"kb2{q}", [V3((-.075 + .15 * w / 8, 0, .255 + .055 * math.sin(math.pi * w / 8))) for w in range(9)], .009, pmat("kbn" + c, c, .5, .04)).parent = e
def banner():
    """横断幕（紅白のふち）。天井からひもで下げる"""
    e = koro("banner", (0, .55, 2.34)); parented(e, lambda: (bbox("bn", (5.2, .012, .74), V3((0, 0, 0)), pmat("bn_w", "#FBF8F1", .85, .02, 20, .03), r=.005), [bbox(f"bns{sx}{j}", (.105, .014, .74), V3((sx * (2.55 - j * .21), -.001, 0)), RED_, r=.005) for sx in (-1, 1) for j in range(3)],
        fit(text3d("bnt", "第1回 社内麻雀大会", V3((0, -.012, 0)), .5, INK_, ext=.002), 3.95), [bbox(f"bnk{sx}", (.006, .006, .34), V3((sx * 2.4, 0, .53)), STEEL, r=.1) for sx in (-1, 1)]))
rec(banner, BAN)
def whiteboard():
    e = koro("wboard", (2.72, -3.15, 0), math.radians(-24)); al = pmat("of_al", "#C9D0D4", .35, .04, metal=.5)
    parented(e, lambda: (bbox("wbd", (1.42, .03, 1.02), V3((0, 0, 1.46)), pmat("wb_w", "#FFFFFF", .18, .01), r=.02), [bbox(f"wbf{z}", (1.48, .05, .04), V3((0, 0, z)), al, r=.1) for z in (.94, 1.98)], [bbox(f"wbg{x}", (.04, .05, 1.06), V3((x, 0, 1.46)), al, r=.1) for x in (-.73, .73)], [cyl_p(f"wbl{x}", .018, .95, V3((x, 0, .48)), STEEL) for x in (-.66, .66)], [bbox(f"wbb{x}", (.05, .60, .04), V3((x, 0, .05)), STEEL, r=.2) for x in (-.66, .66)],
        fit(text3d("wt1", "本日の議題", V3((-.26, -.022, 1.80)), .2, INK_, ext=.001), .74), fit(text3d("wt2", "麻 雀", V3((0, -.022, 1.43)), .5, RED_, ext=.001), .98), bbox("wt3", (.80, .004, .016), V3((-.24, -.020, 1.68)), pmat("wb_b", "#2F62C0", .5), r=.1),
        [setattr(o, "rotation_euler", (math.radians(90), math.radians(a), 0)) for o, a in ((_tl(f"wbt{k}", c, V3((x, -.040, z)), 2.0), a) for k, (c, x, z, a) in enumerate((("z7", .50, 1.80, 8), ("p1", .36, 1.80, -6), ("m5r", -.56, 1.08, 5)) if ph_ok() or True else ()))]))
def _tl(name, code, p, k=1.0, bk=None): o = bpy.data.objects.new(name, deck_mesh(code, bk or BK_A)); add(o); o.location = V3(p); o.scale = (k,) * 3; return o
rec(whiteboard, WB)
# ================= 卓・いす・牌（1つ組んで、10卓に写す） =================
def desk_(tag):
    e = koro("tbl" + tag, (0, 0, 0)); L = parented(e, lambda: (bbox(tag + "t", (1.02, 1.02, .045), V3((0, 0, TOP - .028)), WHT, r=.04), bbox(tag + "m", (.82, .82, .008), V3((0, 0, TOP - .003)), FELT, r=.01), [bbox(f"{tag}r{s}", (.84, .016, .014), Rz(s) @ V3((0, -.412, TOP + .001)), OAK, (0, 0, s * math.pi / 2), r=.1) for s in range(4)],
        [cyl_p(f"{tag}l{a}{b}", .020, TOP - .05, V3((a * .44, b * .44, (TOP - .05) / 2)), STEEL) for a in (-1, 1) for b in (-1, 1)])); return e
def pipe_chair(tag):
    """会議室のパイプいす（席0の向き）。座面の上＝.62"""
    e = koro(tag, (0, 0, 0)); c = pmat("of_seat", "#5E7F9A", .7, .06, 20, .05)
    parented(e, lambda: (bbox(tag + "s", (.42, .40, .045), V3((0, -.71, .598)), c, r=.25), bbox(tag + "b", (.42, .035, .20), V3((0, -.945, .92)), c, (math.radians(8), 0, 0), r=.25), [curve_line(f"{tag}p{sx}", [V3((sx * .225, -.97, 1.03)), V3((sx * .225, -.90, .58)), V3((sx * .225, -.52, .02))], .012, STEEL) for sx in (-1, 1)], [curve_line(f"{tag}q{sx}", [V3((sx * .205, -.53, .60)), V3((sx * .205, -.90, .02))], .012, STEEL) for sx in (-1, 1)],
        curve_line(tag + "u", [V3((-.225, -.97, 1.03)), V3((.225, -.97, 1.03))], .012, STEEL))); return e
TBL, CHR, SETS, SETOBJ = [], {}, [], {}
_d = desk_("dk"); _c = pipe_chair("pc")
for v_ in range(3):
    e = koro(f"set{v_}", (0, 0, 0)); parented(e, lambda v_=v_: static_tiles(f"K{v_}", V3((0, 0, 0)), (BK_A, BK_B)[v_ % 2], 41 + v_)); SETS.append(e)
for t, C in enumerate(TC):
    d = _d if t == 0 else clone(_d)[0]; d.location = C; s_ = SETS[t] if t < 3 else clone(SETS[t % 3])[0]; s_.location = C; s_.rotation_euler = (0, 0, (t * 3 % 4) * math.pi / 2); SETOBJ[t] = [s_] + list(s_.children_recursive); TBL.append(d)
    for s in range(4): q = _c if (t, s) == (0, 0) else clone(_c)[0]; q.location = C; q.rotation_euler = (0, 0, s * math.pi / 2); CHR[t, s] = [q] + list(q.children_recursive)
# 真上から見た時だけの、大きな牌（十筒）: 白い牌の面と、卓の下の丸
BIG = []
def bigtile():
    yc = DY * 2; bbox("bt0", (8.2, 13.2, .06), V3((0, yc, -.052)), pmat("bt_g", "#1C8A5F", .4, .02), r=.05); bbox("bt1", (7.8, 12.8, .06), V3((0, yc, -.030)), pmat("bt_w", "#FFFEFA", .45, .01), r=.045); bbox("bt9", (60, 60, .02), V3((0, yc, -.10)), pmat("bt_b", "#0E5B69", .8, .03), r=.001)
    for t, C in enumerate(TC):
        a, b = ("#1F6FD1", "#D0342C") if (t // 2) % 2 == 0 else ("#1C8A5F", "#1F6FD1")
        for k, (r_, c) in enumerate(((1.07, a), (.99, "#FFFEFA"), (.90, a), (.60, "#FFFEFA"), (.52, b))): cyl_p(f"bp{t}{k}", r_, .004, C + V3((0, 0, .003 + k * .004)), pmat("bp" + c, c, .5, .01))
rec(bigtile, BIG)
# ================= 人 =================
NAVY, CHAR, GRAY_, BROWN, BEIGE, BLK, BLUE = "#22304E", "#33373D", "#6A7078", "#4A3426", "#C9B79A", "#1C1E22", "#3B5680"; SHT = "#F6F5F0"
def SU(j, tie, lap=None): return ("suit", [j, lap or j, SHT, tie])
def W_(jac, tie, hair, eyes="pachi", fem=False, **kw): return dict(P_([jac] * 2, hair, eyes, fem, **kw), uniform=SU(jac, tie), collar=SHT, sleeve=jac)
from guest import guest
def G_(pid, jac, tie): return dict(guest(person(_R, pid), "赤しま"), uniform=SU(jac, tie), collar=SHT, sleeve=jac)      # 特徴のある髪の人を2人混ぜる（服は会社のスーツ）
FOLK = [W_(NAVY, SHT, ("ponytail", "#2A211D"), "pachi", True), W_(BROWN, "#D9A441", ("slick", "#E6E4DE"), "hoso", glasses="#8A6A2A"), W_(GRAY_, "#2F62C0", ("side_part", "#1E1A18"), "tare"), W_(BLK, "#2E8B57", ("kakugari", "#6A6864"), "tsuri", glasses="#2A2A2A"),
        W_("#E9D9BE", SHT, ("bob", "#5A3A26"), "matsuge", True, glasses="#B5483C"), W_(SHT, "#D0342C", ("short_messy", "#3A2A20"), "nikkori"), W_(BEIGE, SHT, ("wavy", "#6B4226"), "pachi", True), W_(NAVY, "#2F62C0", ("mush", "#1E1A18"), "hoso", glasses="#1E1A18"),
        W_("#5E4A6E", SHT, ("updo", "#9A948C"), "nikkori", True), W_(CHAR, "#E8792B", ("center", "#2A211D"), "pachi"), W_(GRAY_, SHT, ("bob_nobang", "#1E1A18"), "matsuge", True), W_(BLUE, "#7A1F2B", ("nobang", "#5A5652"), "tare"),
        G_("p25", "#7A8FA6", SHT), W_(SHT, "#2F62C0", ("short", "#4A3426"), "pachi"), G_("p43", CHAR, "#3FA08A"), W_("#A9BED2", SHT, ("long", "#3A2A20"), "nikkori", True)]
SEAT0 = {0: (0, 3), 1: (0, 2), 2: (0, 1), 3: (0, 0), 4: (1, 2), 8: (1, 0), 11: (1, 1), 9: (1, 3), 5: (8, 0), 6: (9, 1), 7: (7, 2), 12: (2, 2), 14: (3, 2), 13: (2, 1), 15: (3, 3), 10: (2, 3)}
import bpy.ops as _bo
key_ = ""; SPECIAL.clear(); _vlu = _bo._BPyOpsSubModOp._view_layer_update; _bo._BPyOpsSubModOp._view_layer_update = staticmethod(lambda c: None)
for i, P in enumerate(FOLK): PRE[f"c{i}"] = (200 + i, build_player(200 + i, P)); sit(i, TC[SEAT0[i][0]], SEAT0[i][1])
_bo._BPyOpsSubModOp._view_layer_update = _vlu; NM = [f"c{i}" for i in range(16)]; RT = lambda i: PEOPLE[NM[i]]["root"]; TOR = lambda i: PEOPLE[NM[i]]["body"]["torso"]
def suitup(i, col):
    """前立てとボタンを外し（ネクタイが見えるように）、長そで・黒い革ぐつにする"""
    for o in [o for o in bpy.data.objects if o.name == f"placket{200 + i}" or o.name in [f"btn{200 + i}{k}" for k in range(3)]]: bpy.data.objects.remove(o, do_unlink=True)
    m, sh, q = mat("sl_" + col, col, .6), mat("suit_s", "#17181A", .3), PEOPLE[NM[i]]
    for o in [x for k in "RL" for a in ("ua", "fa", "eb") for x in [q["body"][k][a]] + list(q["body"][k][a].children_recursive) if x.type == "MESH"]: o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
    for l_ in q["legs"]:
        for o in [l_[2]] + list(l_[2].children):
            if o.type == "MESH": o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(sh)
for i in range(16): suitup(i, FOLK[i]["sleeve"])
rec(shigoto, ROOM); FACES = smile_kit([200 + i for i in range(16)]); HACHI, HTXT = {}, {}; NAMES_ = {0: "新人", 1: "社長", 2: "課長", 3: "部長", 8: "副社長", 4: "総務", 9: "課長", 11: "部長"}
WTX = pmat("of_wt", "#FFFFFF", .6, .01)
for i in range(16):
    t, s = SEAT0[i]; HACHI[i] = hachimaki(NM[i], TMM[team_of(t, s)])
    if i in NAMES_:      # 役職の字（ハチマキの正面）
        o = fit(text3d(f"hct{i}", NAMES_[i], (0, 0, 0), .05, WTX, ext=.0008), .066 if len(NAMES_[i]) < 3 else .080); o.parent = bpy.data.objects[f"headroot{200 + i}"]; o.location = (0, .1470, .0635); o.rotation_euler = (math.radians(90 - 6), 0, math.pi); HACHI[i].append(o)
def tasuki(i, txt):
    """たすき（肩から腰へななめ）。胴の前のふくらみに沿わせる"""
    T = TOR(i); N = 14; a, b = V3((.098, 0, .128)), V3((-.100, 0, -.128)); d = (b - a).normalized(); n = V3((d.z, 0, -d.x)); w_ = .036; yf = lambda x: .0925 * max(.0, 1 - min(1, abs(x) / .128) ** 5) ** .2 + .0045; V, F = [], []
    for k in range(N + 1):
        c = a.lerp(b, k / N)
        for sx in (-1, 1): p = c + n * w_ * sx; V.append((p.x, yf(p.x), p.z))
    for k in range(N): F.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    me = bpy.data.meshes.new(f"tsk{i}"); me.from_pydata(V, [], F); me.materials.append(pmat("tsk_w", "#FFFFFF", .6, .01)); o = bpy.data.objects.new(f"tsk{i}", me); add(o); o.parent = T; L = [o]; an = math.atan2(d.x, -d.z)
    for k, ch in enumerate(txt): c = a.lerp(b, .22 + .28 * k); q = fit(text3d(f"tskt{i}{k}", ch, (0, 0, 0), .05, RED_, ext=.0006), .050); q.parent = T; q.location = (c.x, yf(c.x) + .0035, c.z); q.rotation_euler = (math.radians(90), an, math.pi); L.append(q)
    return L
TSK = tasuki(1, "無礼講")
def hige(i):      # 社長の白いひげ
    hd = bpy.data.objects[f"headroot{200 + i}"]; m = pmat("of_hige", "#EDEBE6", .8, .03)
    return [fsphere(f"hg{i}{sx}", .020, V3((sx * .019, .1105, -.041)), m, (1.15, .45, .50), hd) for sx in (-1, 1)]
HIGE = hige(1)
def badge(i, txt):      # 集計係の丸い札（胸）
    T = TOR(i); y = .0925 + .006; L = [cyl_p(f"bdg{i}", .040, .006, V3((-.050, y, .045)), ORG, T, (math.radians(90), 0, 0)), cyl_p(f"bdh{i}", .034, .008, V3((-.050, y, .045)), WTX, T, (math.radians(90), 0, 0))]
    q = fit(text3d(f"bdt{i}", txt, (0, 0, 0), .04, INK_, ext=.0006), .050); q.parent = T; q.location = (-.050, y + .0052, .045); q.rotation_euler = (math.radians(90), 0, math.pi); return L + [q]
BADGE = badge(4, "集計")
def shaincho(i):      # 首から下げた社員証
    T = TOR(i); y = .0925 + .004; bl = pmat("of_str", "#2F62C0", .6, .02)
    for sx in (-1, 1): bbox(f"ss{i}{sx}", (.007, .004, .150), V3((sx * .030, y - .002, .070)), bl, (0, math.radians(sx * 22), 0), T, r=.1)
    bbox(f"sc{i}", (.052, .005, .066), V3((0, y + .002, -.030)), WTX, parent=T, r=.08); bbox(f"sd{i}", (.022, .006, .026), V3((-.010, y + .003, -.022)), bl, parent=T, r=.1)
for i in (5, 13, 6, 2): shaincho(i)
for sg_ in ("sigh",):      # 課長の青ざめた線と汗（ロンの場面だけ）
    hd = bpy.data.objects["headroot202"]; GLOOM = [_line(f"glm{k}", hd, [(.020 + .013 * k, .046 - .008 * q) for q in range(5)], mat("glm", "#4A78B8", .6), .0021) for k in range(4)] + [fsphere("ase1", .012, V3((-.092, .075, .030)), pmat("ase", "#8FD0F2", .1, .02), (.8, .6, 1.35), hd), fsphere("ase2", .008, V3((-.092, .075, .049)), pmat("ase", "#8FD0F2", .1, .02), (.6, .5, 1.2), hd)]
ODO = [fsphere("odo", .0165, V3((0, .1125, -.066)), mat("mouth_in", "#7A2E2A", .5), (.85, .28, 1.12), bpy.data.objects["headroot201"])] + [_line(f"odb{sx}", bpy.data.objects["headroot201"], [(sx * (.030 + .040 * q / 6), .040 + .010 * math.sin(math.pi * q / 6)) for q in range(7)], mat("eye", "#1E1A18", .35), .0032) for sx in (-1, 1)]      # 社長のおどろいた顔
# 写し（席をうめる24人）
CL = []; POOL = [5, 6, 7, 9, 10, 11, 12, 13, 14, 15]; used = set(SEAT0.values()); k_ = 0
for t in range(10):
    for s in range(4):
        if (t, s) in used: continue
        i = POOL[(k_ * 3 + t) % len(POOL)]; k_ += 1; r, pr = clone(RT(i)); r.rotation_euler = (0, 0, s * math.pi / 2); p = TC[t] + Rz(s) @ V3((0, -.8 + SHIFT, 0)); th = s * math.pi / 2; r.location = p + V3((0, 0, -SIT_DROP)) - V3((.8 * math.sin(th), -.8 * math.cos(th), 0)); CL.append((r, pr, i, t, s))
        for a, b in pr:
            if a.name.startswith("hachi"):
                for sl in b.material_slots: sl.link = "OBJECT"; sl.material = TMM[team_of(t, s)]
            if a.name.startswith("hct"): b.hide_viewport = True; b.scale = (0, 0, 0)      # 役職の字は写さない
print("人", len(PEOPLE), "写し", len(CL), "物", len(bpy.data.objects), flush=True)
# ================= 小物（場面ごと） =================
PROPS = {}
def prop(key, f):
    a = set(bpy.data.objects); f(); L = [o for o in bpy.data.objects if o not in a]; vis(L, False)
    for k in key.split(","): PROPS.setdefault(k, []).extend(L)
SCRM = glow("of_scr", "#CFEFF5", 2.0)
def phone_(i, p=(0, -.545, 1.0), rx=-38, show=False, rz=0):
    """スマホ。show＝画面を相手に向ける（持つ人の前＝+y の側に画面）"""
    e = koro(f"hp{i}{p}", p); e.parent = RT(i); e.rotation_euler = (math.radians(rx), 0, math.radians(rz)); bbox(f"hp{i}{p}a", (.085, .012, .160), V3((0, 0, 0)), M_WIRE, parent=e, r=.08); bbox(f"hq{i}{p}", (.076, .004, .146), V3((0, .0065 if show else -.0065, .003)), SCRM, parent=e, r=.05)
HOLDP = ((.075, -.575, .97), (-.075, -.575, .97)); R0, L0 = (.178, -.775, .91), (-.178, -.775, .91); UPR, UPL = (.25, -.74, 1.45), (-.25, -.74, 1.45); FAR_ = ((.060, -.555, 1.09), (-.060, -.555, 1.09))
def tefuda(C, s, up=True):
    """倒した手牌（表向き14枚）。最後の1枚は少し離す"""
    H = "m2 m3 m4 p3 p4 p5 p6 p7 p8 s5 s6 s7 z7 z7".split()
    for k, c in enumerate(H): o = _tl(f"tf{k}", c, C + Rz(s) @ V3((-.170 + k * (TW + .0008) + (.016 if k == 13 else 0), -.315, TOP + TT / 2 + .001))); o.rotation_euler = (0, 0, s * math.pi / 2)
prop("ron", lambda: tefuda(TC[0], 3))
def kami(name, p, rot=(0, 0, 0), k=1.0, lines=6):
    """紙1枚（罫線と数字の跡）"""
    e = koro(name, p); e.rotation_euler = rot; e.scale = (k,) * 3; parented(e, lambda: (bbox(name + "a", (.21, .297, .002), V3((0, 0, 0)), pmat("kami", "#FCFBF6", .85, .02), r=.01), [bbox(f"{name}l{j}", (.17, .003, .0006), V3((0, .10 - j * .036, .0013)), pmat("kamil", "#8E979A", .8), r=.1) for j in range(lines)], [bbox(f"{name}m{j}", (.026, .012, .0006), V3((-.06 + .045 * (j % 4), .082 - .036 * (j // 4), .0015)), INK_, (0, 0, .2 * (j % 3 - 1)), r=.2) for j in range(lines * 4 - 4)])); return e
def hashiru():
    e = RT(4)
    for j in range(5): k = kami(f"hk{j}", (0, -.545, .965 + j * .006), (math.radians(8), 0, .06 * (j % 3 - 1)), .92); k.parent = e
    r = random.Random(7)
    for j, (x, y, z) in enumerate(((.50, -2.62, 1.18), (-.46, -2.30, 1.50), (.66, -2.05, 1.62), (-.72, -1.95, 1.12), (.22, -1.80, 1.88), (-.30, -1.45, 2.02), (.95, -1.30, 1.30), (-1.02, -1.10, 1.78), (.52, -.75, 2.12))): kami(f"hf{j}", (x, y, z), (math.radians(90) + r.uniform(-.75, .75), r.uniform(-.5, .5), r.uniform(-.7, .7)), 1.0)
prop("hashiru", hashiru)
SD = V3((0, -3.05, 0))
def desk_s():
    """集計係の机: 電卓・紙の山・えんぴつ・ぽつんと立っている1枚の牌"""
    bbox("sdt", (1.18, .62, .04), SD + V3((0, 0, TOP - .02)), WHT, r=.05); [cyl_p(f"sdl{a}{b}", .018, TOP - .04, SD + V3((a * .53, b * .25, (TOP - .04) / 2)), STEEL) for a in (-1, 1) for b in (-1, 1)]; r = random.Random(3)
    for j in range(16): kami(f"sk{j}", SD + V3((-.36, .06, TOP + .004 + j * .0065)), (0, 0, r.uniform(-.22, .22)), .95, 5)
    kami("skc", SD + V3((.02, .02, TOP + .003)), (0, 0, .08), 1.0); cyl_p("skp", .0045, .16, SD + V3((.13, -.10, TOP + .007)), pmat("j2pg", "#1F7A4D", .35, .05), None, (math.radians(90), 0, .6))
    mug("gs", SD + V3((-.10, .22, TOP)), "#E8792B")
    c = koro("dentaku", SD + V3((.30, .06, TOP + .012)), -.15); parented(c, lambda: (bbox("dt0", (.13, .19, .022), V3((0, 0, 0)), pmat("dtk", "#30363C", .45, .03), r=.1), bbox("dt1", (.108, .040, .006), V3((0, .062, .012)), pmat("lcd", "#B9CDA8", .3, .02), r=.05), [bbox(f"dk{q}", (.021, .019, .008), V3((-.040 + (q % 4) * .027, .022 - (q // 4) * .027, .013)), WHT if q % 4 < 3 else ORG, r=.2) for q in range(16)]))
    o = _tl("hitori", "z7", SD + V3((.46, -.13, TOP + TL * 2.2 / 2 + .001)), 2.2); o.rotation_euler = (math.radians(90), 0, .12)
DSK = []; prop("utenai", desk_s)
def keihin():
    """景品の台（会社が用意）: トロフィー・箱・「特別休暇 1日」の札。どれも架空の物"""
    C = V3((0, -3.25, 0)); z = .44; bbox("kd", (2.02, .66, .44), C + V3((0, 0, .22)), pmat("kd_c", "#FFFFFF", .85, .03, 20, .05), r=.02)
    for j in range(8): bbox(f"kdr{j}", (.126, .008, .15), C + V3((-.945 + j * .27, -.334, .365)), RED_, r=.02)      # 紅白のふち
    gold, blk = pmat("tro", "#F8DC86", .26, .02, metal=1.0), pmat("trob", "#1C1A1C", .25, .05); T = C + V3((0, .06, z)); bbox("t1", (.24, .24, .09), T + V3((0, 0, .045)), blk, r=.08); bbox("t2", (.17, .008, .05), T + V3((0, -.121, .046)), gold, r=.1); fit(text3d("t3", "優勝", T + V3((0, -.127, .046)), .05, blk, ext=.001), .10)
    lathe("t4", [(r_ * 1.35, h_ * 1.35) for r_, h_ in [(.055, 0), (.055, .012), (.022, .03), (.016, .07), (.026, .085), (.016, .10), (.03, .115), (.075, .15), (.105, .20), (.118, .26), (.124, .315), (.130, .32), (.124, .325), (.112, .315), (.10, .22), (.06, .165), (0, .15)]], T + V3((0, 0, .09)), gold)
    for sx in (-1, 1): curve_line(f"t5{sx}", [T + V3((sx * 1.35 * (.115 + .075 * math.sin(math.pi * q / 12)), 0, .09 + 1.35 * (.295 - .135 * q / 12))) for q in range(13)], .014, gold)
    e = koro("kyuka", C + V3((-.58, -.04, z)), 0); parented(e, lambda: (bbox("k1", (.62, .016, .42), V3((0, 0, .235)), pmat("ky", "#F9C62E", .5, .02), (math.radians(-10), 0, 0), r=.03), bbox("k2", (.57, .018, .37), V3((0, -.002, .235)), WTX, (math.radians(-10), 0, 0), r=.02), [setattr(fit(text3d(f"k3{j}", tx, V3((0, -.014 - .0, .235 + dz)), .1, m_, ext=.001), w_), "rotation_euler", (math.radians(80), 0, 0)) for j, (tx, dz, w_, m_) in enumerate((("特別休暇", .085, .46, INK_), ("1日", -.070, .24, RED_)))]))
    for o in bpy.data.objects:
        if o.name.startswith("k30"): o.location.y += .012; o.location.z += 0
        if o.name.startswith("k31"): o.location.y -= .012
    for nm, x, y, w_, d, h, c, rb in (("g1", .52, .06, .34, .30, .24, "#2F62C0", "#F2C94C"), ("g2", .50, .06, .22, .20, .15, "#E85C8A", "#FFFFFF"), ("g3", .83, .04, .24, .24, .32, "#3FA05A", "#F2C94C")):
        q = C + V3((x, y, z + h / 2 + (.24 if nm == "g2" else 0))); m, r_ = pmat("gb" + c, c, .45, .04), pmat("gr" + rb, rb, .4, .03); bbox(nm, (w_, d, h), q, m, r=.04); bbox(nm + "a", (.04, d + .006, h + .006), q, r_, r=.03); bbox(nm + "b", (w_ + .006, .04, h + .012), q, r_, r=.03); [fsphere(f"{nm}c{sx}", .036, q + V3((sx * .036, 0, h / 2 + .014)), r_, (1.2, .55, .7)) for sx in (-1, 1)]
prop("keihin", keihin)
prop("nozoku", lambda: phone_(0, (.150, -.665, 1.215), 0, True, -48))
prop("mina", lambda: [phone_(i, (0, -.500, 1.115), -18) if i == 3 else phone_(i) for i in range(16)])
def medal():
    """表彰: 新人が両手で「特別休暇 1日」の札を上げる・紙ふぶき"""
    e = koro("kf", (0, 0, 0)); e.parent = RT(0); e.location = (0, -.600, .985); e.rotation_euler = (math.radians(6), 0, math.pi)
    parented(e, lambda: (bbox("kf1", (.56, .014, .33), V3((0, 0, 0)), pmat("ky", "#F9C62E", .5, .02), r=.03), bbox("kf2", (.515, .016, .285), V3((0, -.001, 0)), WTX, r=.02), [fit(text3d(f"kf3{j}", tx, V3((0, -.011, dz)), .1, m_, ext=.001), w_) for j, (tx, dz, w_, m_) in enumerate((("特別休暇", .062, .42, INK_), ("1日", -.066, .20, RED_)))]))
    r = random.Random(5)
    for q in range(120): c = TCOL[q % 8]; bbox(f"cf{q}", (.052, .004, .036), V3((r.uniform(-1.7, 1.7), r.uniform(-3.9, -.6), r.uniform(.1, 2.7))), pmat("cf" + c, c, .6, 0), (r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3)), r=.05)
prop("ap_end", medal)
def temae():
    """手前の仕事机（左: ノートパソコンと書類・右: パソコンと電話）。人のいる場面で、画面の下の両わきに見える（2026-12-23 ユーザーの指定: パソコンなど、業務で使う物を近くに）"""
    dk, cb = pmat("of_dk", "#E9E4DA", .5, .05, 10, .05), pmat("of_cab", "#D5DADC", .5, .03); H = .60
    for sx in (-1, 1): C = V3((sx * 1.02, -4.42, 0)); bbox(f"fd{sx}", (1.05, .56, .030), C + V3((0, 0, H - .015)), dk, r=.03); bbox(f"fdr{sx}", (.36, .48, H - .05), C + V3((sx * .28, .01, (H - .03) / 2)), cb, r=.03); [cyl_p(f"fdl{sx}{b_}", .017, H - .03, C + V3((-sx * .49, b_ * .24, (H - .03) / 2)), STEEL) for b_ in (-1, 1)]
    laptop("flp", (-.74, -4.42, H), .16, "hyo"); mug("fmg", (-.98, -4.56, H), "#D9728A"); trays("ftr", (-1.18, -4.34, H), .05); [kami(f"fkm{j}", (-.62 + .004 * j, -4.60, H + .004 + j * .003), (0, 0, .25 - .11 * j), .62, 5) for j in range(3)]
    monitor("fmo", (.90, -4.34, H), -.14, "graph"); denwa("fdn", (.62, -4.50, H), -.10); files("ffl", (1.26, -4.32, H), -.05, 5, 21); mug("fmh", (.74, -4.62, H), "#3FA08A")
prop("teams,mina,keihin,ap_end", temae)
# ================= 人の動き =================
def facing(p, q): return math.atan2(-(q[0] - p[0]), q[1] - p[1])
FR = math.pi
def seat_(i, face="n", hand=None, turn=0.0, at=None, nod=0.0, left=None):
    """席に座らせる（at＝別の席 (卓, 席)）"""
    q = PEOPLE[NM[i]]; t, s = at or SEAT0[i]; th = s * math.pi / 2; p = TC[t] + Rz(s) @ V3((0, -.8 + SHIFT, 0)); q["body"]["bow"] = 0; r = q["root"]; r.scale = (1, 1, 1); r.rotation_euler = (0, 0, th); r.location = p + V3((0, 0, -SIT_DROP)) - V3((.8 * math.sin(th), -.8 * math.cos(th), 0)); legs_pose(q, 1); pose_body(q["body"], V3(hand or q["body"]["R"]["rest"]), V3(left) if left else None); q["body"]["head"].rotation_euler[2] = turn; q["body"]["head"].rotation_euler[0] += nod; face_set(FACES, 200 + i, face)
def stand(i, x, y, th=FR, hands=None, face="smile", bow=0.0, turn=0.0, walk=None, nod=0.0):
    """立たせる（1.4倍）。bow＝前へ倒す角度（度）。手の場所は体の中の座標（倒した分も一緒に回る）"""
    q = PEOPLE[NM[i]]; B = q["body"]; k4 = 1.4; r = q["root"]; r.scale = (k4,) * 3; r.rotation_euler = (0, 0, th); r.location = V3((x, y, 0)) - V3((.8 * k4 * math.sin(th), -.8 * k4 * math.cos(th), 0)) + V3((0, 0, -LEG_DROP * k4)); legs_pose(q, 0, walk); a = math.radians(bow); B["bow"] = a; B["torso_rx"] -= a; C_ = V3((0, -.80, HIP_Z)); R_ = Quaternion((1, 0, 0), -a); pose_body(B, *[C_ + R_ @ (V3(h) - C_) for h in (hands or (R0, L0))]); B["head"].rotation_euler[0] += nod - a * .7; B["head"].rotation_euler[2] = turn; face_set(FACES, 200 + i, face)
def away(*n):
    for i in n: PEOPLE[NM[i]]["root"].location = (0, 0, -60)
def frown(i): f = FACES[200 + i]; vis(f["base"], False); vis(f["frown"], True)
CLAP = ((.030, -.545, 1.06), (-.030, -.545, 1.06)); CHEER = (UPR, UPL)
def usual(t0=0.0):
    """ふだんの対局: 全員が席に着いて打っている。集計係だけ、いない"""
    for i in range(16):
        if i == 4: continue
        w = None if i % 3 else TB(.10, -.30, TOP + .10); seat_(i, ("smile", "n", "joy", "n", "smile")[(i * 3) % 5], w, .10 * math.sin(i * 1.7))
    away(4)
def sync():
    """写しの24人を、もとの人と同じ姿勢・表情にそろえる（座っている人だけ）"""
    for r, pr, i, t, s in CL:
        if PEOPLE[NM[i]]["root"].scale[0] > 1.01 or PEOPLE[NM[i]]["root"].location.z < -40: continue
        for a, b in pr:
            if not a.name.startswith("hct"): b.matrix_basis = a.matrix_basis.copy(); b.hide_render = a.hide_render
def s_ron():
    usual(); L = {5: .3, 9: .9, 11: .75, 13: -.6, 14: .35, 12: 0, 15: .5, 10: .5, 8: .4}
    for i, a in L.items(): seat_(i, "n", None, a, nod=-.08)
    seat_(0, "joy", (.25, -.62, 1.30), -.50); seat_(1, "n", (.20, -.62, 1.05), .16, nod=-.05); vis(FACES[201]["base"], False); vis(HIGE, False); vis(ODO, True); seat_(2, "worry", (.040, -.575, 1.10), .55); away(3); vis(CHR[0, 0], False)
def s_zen(): usual()
def s_teams():
    usual(); away(6, 7)
    for i, x, y, f, h in ((0, -.93, -3.10, "joy", (UPR, L0)), (2, -.31, -3.10, "smile", None), (3, .31, -3.10, "n", ((.050, -.545, 1.00), (-.050, -.560, .955))), (1, .93, -3.10, "joy", CHEER)): stand(i, x, y, FR, h, f)
def s_ten(): usual(); seat_(4, "n")
def s_keihin():
    usual(); stand(0, -.44, -2.40, FR + .05, ((.17, -.62, 1.22), (-.17, -.62, 1.22)), "joy", 8, nod=-.10); stand(5, -1.02, -2.36, FR + .25, None, "smile", 6, .1); stand(6, .20, -2.38, FR - .12, CLAP, "smile", 6, -.15); stand(7, .84, -2.36, FR - .25, None, "smile", 6, -.2)
def s_hashiru():
    usual(); stand(4, .02, -2.55, FR, ((.100, -.530, .955), (-.100, -.530, .955)), "worry", 9, walk=1.15)
    seat_(2, "smile", (.25, -.74, 1.45), -1.0); seat_(9, "smile", (.25, -.74, 1.45), 1.0); seat_(13, "smile", (.25, -.74, 1.45), -.9); seat_(15, "smile", (.25, -.74, 1.45), .9); away(3, 8); vis(CHR[0, 0], False); vis(CHR[1, 0], False)
def s_utenai():
    usual()
    for i in (0, 1, 2, 9, 11): seat_(i, "joy", (.25, -.74, 1.45) if i in (1, 9) else None, .1)
    away(3, 8); vis(CHR[0, 0], False); vis(CHR[1, 0], False); q = PEOPLE["c4"]; q["body"]["bow"] = 0; r = q["root"]; r.scale = (1, 1, 1); r.rotation_euler = (0, 0, FR); p = SD + V3((0, .56, 0)); r.location = p + V3((0, 0, -SIT_DROP)) - V3((.8 * math.sin(FR), -.8 * math.cos(FR), 0)); legs_pose(q, 1); pose_body(q["body"], V3((-.105, -.50, .98)) if False else V3((.130, -.545, 1.00)), V3((-.100, -.520, .985))); q["body"]["head"].rotation_euler[2] = -.32; face_set(FACES, 204, "worry"); stool.location = p
def s_nozoku(): usual(); seat_(0, "joy", (.155, -.665, 1.135), -.12); seat_(1, "smile", None, .46, nod=-.06); seat_(2, "joy", None, .40); away(3); vis(CHR[0, 0], False)
def s_mina():
    usual(); seat_(4, "smile")
    for i in range(16):
        if i not in (0, 1, 3, 5, 8): seat_(i, "joy" if i % 3 == 0 else "smile", HOLDP[0], .05 * math.sin(i), left=HOLDP[1])
    for i, x, y, f, h in ((5, -1.16, -2.85, "smile", HOLDP), (0, -.58, -3.05, "joy", HOLDP), (1, 0, -3.15, "smile", HOLDP), (3, .58, -3.05, "n", FAR_), (8, 1.16, -2.85, "joy", HOLDP)): stand(i, x, y, FR + x * .14, h, f, nod=-.12 if i != 3 else .06)
def s_uteru(): usual(); seat_(4, "joy", (.25, -.70, 1.42)); seat_(9, "joy", CLAP[0], .42, left=CLAP[1]); seat_(11, "smile", CLAP[0], -.42, left=CLAP[1]); away(8); vis(CHR[1, 0], False); vis(HACHI[4], True)
def s_end():
    usual(); stand(0, 0, -3.02, FR, ((.262, -.600, .985), (-.262, -.600, .985)), "joy")
    for i, x, y, f, h in ((5, -.62, -2.62, "joy", CLAP), (6, .62, -2.62, "smile", CLAP), (7, -1.16, -2.30, "smile", CLAP), (1, 1.20, -2.70, "joy", CLAP), (4, -.32, -1.98, "joy", (UPR, L0)), (3, .34, -1.98, "smile", CLAP), (2, .98, -1.92, "smile", CLAP), (8, -.98, -1.88, "joy", CLAP)): stand(i, x, y, FR + x * .10, h, f)
    vis(HACHI[4], True)
# ---- 2026-12-23 の筋書き（新人が集計を頼まれる）----
def desk_pc():
    """新人の机: 開いたノートパソコン・マグカップ"""
    bbox("pdt", (1.18, .62, .04), SD + V3((0, 0, TOP - .02)), WHT, r=.05); [cyl_p(f"pdl{a}{b}", .018, TOP - .04, SD + V3((a * .53, b * .25, (TOP - .04) / 2)), STEEL) for a in (-1, 1) for b in (-1, 1)]; laptop("pdp", SD + V3((-.06, .02, TOP)), math.pi + .30, "hyo"); mug("pdm", SD + V3((.40, -.06, TOP)), "#E8792B"); kami("pdk", SD + V3((-.42, -.04, TOP + .003)), (0, 0, .15), .8)
prop("kiku,tanomu,awateru", desk_pc); PROPS.setdefault("keisan", []).extend(PROPS["utenai"]); prop("keisan", lambda: laptop("kep", SD + V3((-.16, .19, TOP)), math.pi - .1, "hyo"))
def maki():
    r = random.Random(9)
    for j, (x, y, z) in enumerate(((.62, -3.0, 1.35), (-.62, -2.9, 1.55), (.36, -2.3, 1.95), (-.40, -2.4, 2.05), (.95, -2.2, 1.70), (-1.0, -2.2, 1.25), (0, -2.0, 2.25))): kami(f"am{j}", (x, y, z), (math.radians(90) + r.uniform(-.75, .75), r.uniform(-.5, .5), r.uniform(-.7, .7)), 1.0)
prop("awateru", maki)
def qr_board():
    """大きく印刷したQRコード（本物。majasco.jp が開く）を、立て札に貼った物"""
    P_ = V3((0, -2.72, 0)); bbox("qb0", (1.02, .03, 1.42), P_ + V3((0, .02, 1.02)), WHT, r=.02); [cyl_p(f"qb{a}", .018, 1.5, P_ + V3((a * .40, .10, .75)), STEEL) for a in (-1, 1)]; SMT["qr"] = img_mat("qrm", os.environ["QR_PNG"])
    e = koro("qbe", P_ + V3((0, 0, 1.02))); gamen("qbg", .98, 1.38, e, V3((0, -.001, 0)), "qr")
if os.environ.get("QR_PNG"): prop("qr", qr_board); prop("qr", lambda: [phone_(i, p_, 0, False) for i, p_ in ((5, (.17, -.50, 1.11)), (2, (.17, -.50, 1.11)), (8, (-.17, -.50, 1.11)), (3, (-.17, -.50, 1.11)))])
def at_desk(i, face="worry", R=(.130, -.545, 1.00), L=(-.100, -.520, .985), turn=0.0, nod=0.0):
    """すみの机に、こちらを向いて座る"""
    q = PEOPLE[NM[i]]; q["body"]["bow"] = 0; r = q["root"]; r.scale = (1, 1, 1); r.rotation_euler = (0, 0, FR); p = SD + V3((0, .56, 0)); r.location = p + V3((0, 0, -SIT_DROP)) - V3((.8 * math.sin(FR), -.8 * math.cos(FR), 0)); legs_pose(q, 1); pose_body(q["body"], V3(R), V3(L)); q["body"]["head"].rotation_euler[2] = turn; q["body"]["head"].rotation_euler[0] += nod; face_set(FACES, 200 + i, face); stool.location = p
def free_n(): usual(); seat_(4, "smile"); away(3, 8); vis(CHR[0, 0], False); vis(CHR[1, 0], False); vis(CHR[0, 3], False)
def s_kiku(): free_n(); at_desk(0, "worry", turn=-.10); stand(1, -.66, -2.62, FR + .50, ((.05, -.56, 1.0), (-.05, -.56, .97)), "n", 4); stand(3, .66, -2.62, FR - .50, None, "n", 4)
def s_tanomu(): free_n(); at_desk(0, "joy", R=(.40, -.56, 1.40), turn=.10); stand(2, .64, -2.58, FR - .45, ((.20, -.60, 1.12), (-.178, -.775, .91)), "smile", 5); vis(CHR[0, 2], False)
def s_keisan():
    free_n(); at_desk(0, "worry", turn=-.32)
    for i in (1, 2, 9, 11): seat_(i, "joy", (.25, -.74, 1.45) if i in (1, 9) else None, .1)
def s_awateru():
    free_n(); stand(0, .84, -2.92, FR - .12, ((.40, -.56, 1.42), (-.40, -.56, 1.42)), "worry", 3); stand(1, -.84, -2.70, FR + .60, None, "n", 4); seat_(2, "smile", (.25, -.74, 1.45), -1.0); seat_(9, "smile", (.25, -.74, 1.45), 1.0); seat_(13, "smile", (.25, -.74, 1.45), -.9); seat_(15, "smile", (.25, -.74, 1.45), .9)
def s_qr():
    usual()
    for i, x, y, th, f, h in ((5, -.86, -3.02, .95, "joy", ((.17, -.52, 1.04), None)), (2, -1.34, -2.30, .75, "smile", ((.17, -.52, 1.04), None)), (8, .86, -3.02, -.95, "joy", (None, (-.17, -.52, 1.04))), (3, 1.34, -2.30, -.75, "smile", (None, (-.17, -.52, 1.04)))): stand(i, x, y, FR + th, (h[0] or R0, h[1] or L0), f)
def s_uteru2(): usual(); seat_(4, "smile"); seat_(0, "joy", (.40, -.56, 1.42), at=(0, 2)); seat_(1, "joy", CLAP[0], .42, at=(0, 3), left=CLAP[1]); seat_(2, "smile", CLAP[0], -.42, left=CLAP[1]); away(3); vis(CHR[0, 0], False)
stool = clone(_c)[0]; STOOL = [stool] + list(stool.children_recursive); stool.rotation_euler = (0, 0, FR)
class _St:      # 集計係のいす（人の中心の場所で置く。いすの形は席0の向き＝中心は y=-.665）
    def __setattr__(s, k, v): _stool.location = V3((v[0], v[1] - .665, 0))
stool, _stool = _St(), stool
#        (置き方, カメラ (場所, 見る所, レンズ, しぼり))
A0, A1 = TC[0], TC[1]
_dk = (V3((.10, -5.75, 1.78)), V3((0, -2.80, 1.02)), 68, 5.6)
STILL = {"kiku": (s_kiku, _dk), "tanomu": (s_tanomu, (V3((.10, -5.75, 1.78)), V3((.12, -2.80, 1.02)), 68, 5.6)), "keisan": (s_keisan, (V3((.34, -5.20, 1.72)), V3((.03, -2.75, 1.00)), 62, 3.2)), "awateru": (s_awateru, (V3((.10, -6.0, 1.72)), V3((0, -2.6, 1.06)), 58, 5.6)), "qr": (s_qr, (V3((0, -6.2, 1.55)), V3((0, -2.75, 1.04)), 58, 8)), "ron": (s_ron, (A0 + V3((.26, -2.45, 1.90)), A0 + V3((.0, .16, 1.13)), 60, 4)), "zen": (s_zen, (V3((.0, -4.9, 8.9)), V3((0, 4.05, .75)), 60, 11)), "teams": (s_teams, (V3((0, -6.45, 1.95)), V3((0, -3.0, 1.08)), 54, 5.6)),
         "ten": (s_ten, (V3((0, DY * 2 - .75, 34)), V3((0, DY * 2 - .75, 0)), 116, 16)), "keihin": (s_keihin, (V3((.05, -6.30, 2.35)), V3((0, -2.75, .92)), 53, 5.6)), "hashiru": (s_hashiru, (V3((.30, -5.35, 1.55)), V3((.02, -2.35, 1.02)), 50, 5.6)),
         "utenai": (s_utenai, (V3((.34, -5.20, 1.72)), V3((.03, -2.75, 1.00)), 62, 3.2)), "nozoku": (s_nozoku, (A0 + V3((.62, -2.30, 1.85)), A0 + V3((-.12, .06, 1.10)), 62, 4)), "mina": (s_mina, (V3((0, -6.35, 2.05)), V3((0, -2.9, 1.08)), 47, 8)),
         "uteru": (s_uteru2, (A0 + V3((.30, -2.45, 1.90)), A0 + V3((.0, .18, 1.12)), 60, 4)), "ap_end": (s_end, (V3((0, -6.45, 2.10)), V3((0, -2.6, 1.10)), 50, 6))}
w = bpy.data.worlds.new("ow"); sc.world = w; w.use_nodes = True; bg_ = w.node_tree.nodes["Background"]; bg_.inputs[0].default_value = hexc("#BFE2F5"); bg_.inputs[1].default_value = 1.15
sun = bpy.data.lights.new("of_sun", "SUN"); sun.energy = 2.2; sun.color = hexc("#FFF4E2")[:3]; sun.angle = .05; so = bpy.data.objects.new("of_sun", sun); add(so); so.rotation_euler = (math.radians(52), 0, math.radians(-62))
KEYL = bpy.data.lights.new("keyl", "AREA"); KEYL.size = 2.2; KEYL.energy = 60; KEYL.color = hexc("#FFF6EA")[:3]; ko = bpy.data.objects.new("keyl", KEYL); add(ko); ko.location = (-.8, -6.3, 2.6); ko.rotation_euler = (math.radians(58), 0, math.radians(-8)); ko.visible_camera = False
TOPL = bpy.data.lights.new("topl", "AREA"); TOPL.size = 14; TOPL.energy = 0; to = bpy.data.objects.new("topl", TOPL); add(to); to.location = (-2, 2, 16); to.visible_camera = False
cam_data = bpy.data.cameras.new("ocam"); cam_data.sensor_fit = "HORIZONTAL"; cam_data.sensor_width = 36; cam_data.clip_end = 300; cam_data.clip_start = .02; cam_data.dof.use_dof = True; cam = bpy.data.objects.new("ocam", cam_data); add(cam); sc.camera = cam
RW, RH_ = [int(x) for x in arg("--size", "540x960").split("x")]; r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
sc.cycles.max_bounces = 6; r_.resolution_x, r_.resolution_y = RW, RH_; r_.resolution_percentage = 100; r_.image_settings.file_format = "PNG"; r_.use_persistent_data = True
post(bloom=.35, threshold=1.3, disp=.003); r_.use_motion_blur = False; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .05
def still(nm):
    f, (loc, tgt, lens, fs) = STILL[nm]; top = nm == "ten"
    for L in PROPS.values(): vis(L, False)
    vis(PROPS.get(nm, []), True); vis(ROOM, not top); vis(CEIL, not top and nm != "zen"); vis(FRONT, not top and nm != "zen"); bpy.data.objects["banner"].location = (0, Y1 - .16, 2.72) if nm == "zen" else (0, .55, 2.34); vis(BAN, not top); vis(WB, not top); vis(BIG, top); vis(STOOL, nm in ("utenai", "kiku", "tanomu", "keisan")); vis(GLOOM, nm == "ron"); vis(ODO, False); vis(HIGE, True); vis(BADGE, nm in ("hashiru", "utenai"))
    for L in CHR.values(): vis(L, True)
    for q in PEOPLE.values(): q["root"].scale = (1, 1, 1)
    for i in range(16): vis(HACHI[i], i != 4)
    f(); sync(); TOPL.energy = 3200 if top else 0; KEYL.energy = 0 if top else 60; sc.view_settings.exposure = -.1 if top else .05
    loc, tgt = V3(loc), V3(tgt); cam.location = loc; cam.rotation_euler = (0, 0, 0) if top else (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = lens * WIDE; cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = fs; bpy.context.view_layer.update(); bodies_check(PEOPLE); o = {}
    for i in range(16):
        v = _wc(sc, cam, PEOPLE[NM[i]]["body"]["head"].matrix_world.translation + V3((0, 0, .30)))
        if v.z > 0 and 0 < v.x < 1 and 0 < v.y < 1: o[{0: "N", 1: "P", 2: "C", 3: "D", 4: "K", 9: "B"}.get(i, f"c{i}")] = [round(v.x, 3), round(1 - v.y, 3)]
    return o
for nm in (arg("--frames", "") or ",".join(STILL)).split(","):
    t0 = time.time(); o = still(nm); fp = os.path.join(OUT, nm + ".png"); json.dump(o, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", nm, round(time.time() - t0), "秒", flush=True)

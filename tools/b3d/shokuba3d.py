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
borrow("jansou3d.py", ["text3d", "ease", "sg", "Rz", "cyl_p", "deck_mesh", "wall_slot", "walls", "play", "static_tiles", "P_", "TB", "sit", "legs_pose", "place_body", "carpet", "feet"])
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
    # 奥の壁: 大きなスクリーン（映す絵は場面ごとに替える。下の SCREEN）
    bbox("scr", (3.34, .03, 1.82), V3((0, Y1 - .09, 1.44)), pmat("scrfr", "#2B3338", .5, .02), r=.01); bbox("scr2", (3.5, .09, .09), V3((0, Y1 - .10, 2.38)), al, r=.1)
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
def img_mat(name, png, glow_=0.0, only=False):      # only＝光るだけの画面（部屋の明かりを足すと、白く飛んで字が読めない）
    im = bpy.data.images.load(png); m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m); tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; nt.links.new(tx.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = glow_
    if only: bs.inputs["Base Color"].default_value = (.01, .01, .01, 1); bs.inputs["Specular IOR Level"].default_value = 0
    else: nt.links.new(tx.outputs[0], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = .8; return m
SD_ = os.environ["SCR_DIR"]      # screen_shot.py の出力: 表計算（ss_*）と、まじゃすこのデザインの画面（mj_*）
for k in ("ss_in", "ss_tie", "ss_same", "ss_err", "ss_er2", *[f"ss_in{q}" for q in range(6)], "mj_qr", "mj_rank"): SMT[k] = img_mat("m_" + k, os.path.join(SD_, k + ".png"), .80, True)
rec(lambda: gamen("SCREEN", 3.2, 1.7, None, V3((0, Y1 - .112, 1.44)), "ss_in"), ROOM); SCREEN = bpy.data.objects["SCREEN"]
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
SD = V3((0, 8.30, 0))      # 新人の机（スクリーンの前。いちばん奥の2卓は、この場面では片づける）
def desk_s():
    """集計係の机: 電卓・紙の山・えんぴつ・ぽつんと立っている1枚の牌"""
    bbox("sdt", (1.18, .62, .04), SD + V3((0, 0, TOP - .02)), WHT, r=.05); [cyl_p(f"sdl{a}{b}", .018, TOP - .04, SD + V3((a * .53, b * .25, (TOP - .04) / 2)), STEEL) for a in (-1, 1) for b in (-1, 1)]; r = random.Random(3)
    for j in range(16): kami(f"sk{j}", SD + V3((-.36, .06, TOP + .004 + j * .0065)), (0, 0, r.uniform(-.22, .22)), .95, 5)
    kami("skc", SD + V3((.02, .02, TOP + .003)), (0, 0, .08), 1.0); cyl_p("skp", .0045, .16, SD + V3((.13, -.10, TOP + .007)), pmat("j2pg", "#1F7A4D", .35, .05), None, (math.radians(90), 0, .6))
    mug("gs", SD + V3((-.10, .22, TOP)), "#E8792B")
    c = koro("dentaku", SD + V3((.30, .06, TOP + .012)), -.15); parented(c, lambda: (bbox("dt0", (.13, .19, .022), V3((0, 0, 0)), pmat("dtk", "#30363C", .45, .03), r=.1), bbox("dt1", (.108, .040, .006), V3((0, .062, .012)), pmat("lcd", "#B9CDA8", .3, .02), r=.05), [bbox(f"dk{q}", (.021, .019, .008), V3((-.040 + (q % 4) * .027, .022 - (q // 4) * .027, .013)), WHT if q % 4 < 3 else ORG, r=.2) for q in range(16)]))
    o = _tl("hitori", "z7", SD + V3((.46, -.13, TOP + TL * 2.2 / 2 + .001)), 2.2); o.rotation_euler = (math.radians(90), 0, .12)
DSK = []; 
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
prop("nyu", lambda: [phone_(i) for i in (5, 6)]); prop("qr", lambda: [phone_(i, (.10, -.50, 1.30), -8) for i in (5, 6)])
def temae():
    """手前の仕事机（左: ノートパソコンと書類・右: パソコンと電話）。人のいる場面で、画面の下の両わきに見える（2026-12-23 ユーザーの指定: パソコンなど、業務で使う物を近くに）"""
    dk, cb = pmat("of_dk", "#E9E4DA", .5, .05, 10, .05), pmat("of_cab", "#D5DADC", .5, .03); H = .60
    for sx in (-1, 1): C = V3((sx * 1.02, -4.42, 0)); bbox(f"fd{sx}", (1.05, .56, .030), C + V3((0, 0, H - .015)), dk, r=.03); bbox(f"fdr{sx}", (.36, .48, H - .05), C + V3((sx * .28, .01, (H - .03) / 2)), cb, r=.03); [cyl_p(f"fdl{sx}{b_}", .017, H - .03, C + V3((-sx * .49, b_ * .24, (H - .03) / 2)), STEEL) for b_ in (-1, 1)]
    laptop("flp", (-.74, -4.42, H), .16, "hyo"); mug("fmg", (-.98, -4.56, H), "#D9728A"); trays("ftr", (-1.18, -4.34, H), .05); [kami(f"fkm{j}", (-.62 + .004 * j, -4.60, H + .004 + j * .003), (0, 0, .25 - .11 * j), .62, 5) for j in range(3)]
    monitor("fmo", (.90, -4.34, H), -.14, "graph"); denwa("fdn", (.62, -4.50, H), -.10); files("ffl", (1.26, -4.32, H), -.05, 5, 21); mug("fmh", (.74, -4.62, H), "#3FA08A")
prop("temae", temae)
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
def s_zen(): usual()
def s_ten(): usual(); seat_(4, "n")
def desk_pc():
    """新人の机: ノートパソコン（画面は新人の側。映す絵は場面ごとに PCS で替える）・マグカップ・電卓"""
    bbox("pdt", (1.18, .62, .04), SD + V3((0, 0, TOP - .02)), WHT, r=.05); [cyl_p(f"pdl{a}{b}", .018, TOP - .04, SD + V3((a * .53, b * .25, (TOP - .04) / 2)), STEEL) for a in (-1, 1) for b in (-1, 1)]; laptop("PC", SD + V3((-.02, .02, TOP)), math.pi, "ss_in"); mug("pdm", SD + V3((.46, -.12, TOP)), "#E8792B"); kami("pdk", SD + V3((-.40, .04, TOP + .003)), (0, 0, 3.3), .8)
    c = koro("pdc", SD + V3((.32, .12, TOP + .012)), math.pi + .15); parented(c, lambda: (bbox("pc0", (.13, .19, .022), V3((0, 0, 0)), pmat("dtk", "#30363C", .45, .03), r=.1), bbox("pc1", (.108, .040, .006), V3((0, .062, .012)), pmat("lcd", "#B9CDA8", .3, .02), r=.05), [bbox(f"pck{q}", (.021, .019, .008), V3((-.040 + (q % 4) * .027, .022 - (q // 4) * .027, .013)), WHT if q % 4 < 3 else ORG, r=.2) for q in range(16)]))
NEAR_ = "kiku,tanomu,awateru,ss_tie,keisan,ss_same"; prop(NEAR_, desk_pc); PCS = bpy.data.objects["PC3"]
KC = V3((0, 6.75, 0))      # 見ている席の卓（いちばん奥の卓を、まん中の通路へ動かす）
SEATV = "nyu,qr,mina,uteru"
def rows_off():
    """いちばん奥の2卓（t=8,9）と、その人を片づける"""
    away(5, 6)
    for t in (8, 9): vis(SETOBJ[t], False); vis([TBL[t]] + list(TBL[t].children_recursive), False); [vis(CHR[t, k], False) for k in range(4)]
    for r_, pr, i, t, k in CL:
        if t in (8, 9): r_.location.z = -60
def kyaku(seats):
    """まん中の卓に、席 k → 人 i を座らせる"""
    rows_off(); t = 9; vis([TBL[t]] + list(TBL[t].children_recursive), True); vis(SETOBJ[t], True); TBL[t].location = KC; SETOBJ[t][0].location = KC
    for k in range(4): vis(CHR[t, k], k in seats); CHR[t, k][0].location = KC
def at_desk(i, face="worry", R=(.130, -.545, 1.00), L=(-.100, -.520, .985), turn=0.0, nod=0.0):
    """すみの机に、こちらを向いて座る"""
    q = PEOPLE[NM[i]]; q["body"]["bow"] = 0; r = q["root"]; r.scale = (1, 1, 1); r.rotation_euler = (0, 0, FR); p = SD + V3((0, .56, 0)); r.location = p + V3((0, 0, -SIT_DROP)) - V3((.8 * math.sin(FR), -.8 * math.cos(FR), 0)); legs_pose(q, 1); pose_body(q["body"], V3(R), V3(L)); q["body"]["head"].rotation_euler[2] = turn; q["body"]["head"].rotation_euler[0] += nod; face_set(FACES, 200 + i, face); stool.location = p
def seat_k(i, k, face="n", hand=None, turn=0.0, nod=0.0, left=None): o = V3(TC[9]); TC[9] = KC; seat_(i, face, hand, turn, (9, k), nod, left); TC[9] = o
def gone(*n):      # もとの席を空ける（いすは残す）
    for i in n: PEOPLE[NM[i]]["root"].location = (0, 0, -60)
def base(): usual(); seat_(4, "smile"); rows_off()
D_ = SD.y
def s_kiku(): base(); at_desk(0, "worry", turn=-.05); stand(1, -.80, D_ + .30, FR + .55, ((.05, -.56, 1.0), (-.05, -.56, .97)), "n", 4); stand(3, .80, D_ + .30, FR - .55, None, "n", 4)
def s_tanomu(): base(); at_desk(0, "joy", R=(.40, -.56, 1.40), turn=.10); stand(2, .80, D_ + .30, FR - .50, ((.20, -.60, 1.12), (-.178, -.775, .91)), "smile", 5)
def s_tie(): base(); at_desk(0, "worry", R=(.10, -.52, 1.05), turn=.0, nod=.05)
def s_awateru(): base(); stand(0, .78, D_ + .10, FR - .12, ((.40, -.56, 1.42), (-.40, -.56, 1.42)), "worry", 3); stand(1, -.78, D_ + .20, FR + .60, None, "n", 4)
def s_pc(): base(); at_desk(0, "worry", R=(.05, -.50, .99), L=(-.13, -.545, .99), turn=.25); PEOPLE[NM[0]]["root"].location.x += .44; stool.location = SD + V3((.44, .56, 0))      # 本人は左へ寄せ、画面と電卓を見せる
def s_pc2(): base(); gone(0)
def s_nyu(): base(); kyaku((1, 3)); seat_k(6, 1, "smile", HOLDP[0], .75, left=HOLDP[1]); seat_k(5, 3, "smile", HOLDP[0], -.75, left=HOLDP[1])
def s_qr(): base(); kyaku((1, 3)); seat_k(6, 1, "joy", (.10, -.52, 1.24), -.80); seat_k(5, 3, "joy", (.10, -.52, 1.24), .80)
def s_mina():
    base()
    for i, x, y, f, h in ((5, -.84, 8.75, "smile", HOLDP), (0, -.42, 8.45, "joy", HOLDP), (1, 0, 8.35, "smile", HOLDP), (3, .42, 8.45, "n", FAR_), (8, .84, 8.75, "joy", HOLDP)): stand(i, x, y, FR + x * .14, h, f, nod=-.12 if i != 3 else .06)
def s_uteru2(): base(); kyaku((1, 2, 3)); seat_k(0, 2, "joy", (.40, -.56, 1.42)); seat_k(2, 1, "smile", CLAP[0], -.30, left=CLAP[1]); seat_k(1, 3, "joy", CLAP[0], .30, left=CLAP[1])
def s_end():
    base(); stand(0, 0, 8.10, FR, ((.262, -.600, .985), (-.262, -.600, .985)), "joy")
    for i, x, y, f, h in ((5, -.52, 8.45, "joy", CLAP), (6, .52, 8.45, "smile", CLAP), (1, .98, 8.75, "joy", CLAP), (7, -.98, 8.75, "smile", CLAP), (3, .28, 9.1, "smile", CLAP), (2, -.28, 9.1, "joy", (UPR, L0))): stand(i, x, y, FR + x * .10, h, f)
stool = clone(_c)[0]; STOOL = [stool] + list(stool.children_recursive); stool.rotation_euler = (0, 0, FR)
class _St:      # 集計係のいす（人の中心の場所で置く。いすの形は席0の向き＝中心は y=-.665）
    def __setattr__(s, k, v): _stool.location = V3((v[0], v[1] - .665, 0))
stool, _stool = _St(), stool
#        (置き方, カメラ (場所, 見る所, レンズ, しぼり))
A0, A1 = TC[0], TC[1]
CK = (V3((0, 4.35, 2.35)), V3((0, 11.3, 1.02)), 66, 9); CS = (V3((0, 3.35, 2.45)), V3((0, 11.3, 1.02)), 66, 9)      # 席から、前のスクリーンを見る
CP = (SD + V3((-.16, 1.05, 1.42)), SD + V3((.10, .04, .84)), 40, 8)      # 新人の肩ごしに、パソコンの画面
#        場面: (置き方, カメラ, スクリーンの絵, パソコンの絵)
STILL = {"kiku": (s_kiku, CK, "ss_err", "ss_err"), "zen": (s_zen, (V3((.0, -4.9, 8.9)), V3((0, 4.05, .75)), 60, 11), "ss_in", None), "tanomu": (s_tanomu, CK, "ss_in", "ss_in"), "nyu": (s_nyu, CS, "ss_in", None),
         "ss_tie": (s_tie, (V3((0, 5.9, 1.95)), V3((0, 11.3, 1.30)), 57, 9), "ss_tie", "ss_tie"), "keisan": (s_pc, CP, "ss_tie", "ss_tie"), "awateru": (s_awateru, CK, "ss_err", "ss_err"), "ss_same": (s_pc2, (SD + V3((-.05, .78, 1.22)), SD + V3((-.02, .02, .87)), 52, 8), "ss_same", "ss_same"),
         "qr": (s_qr, CS, "mj_qr", None), "mina": (s_mina, CK, "mj_rank", None), "uteru": (s_uteru2, (V3((.15, 3.95, 2.20)), V3((.0, 11.3, .72)), 58, 6), "mj_rank", None), "ap_end": (s_end, CK, "mj_qr", None), "ten": (s_ten, (V3((0, DY * 2 - .75, 34)), V3((0, DY * 2 - .75, 0)), 116, 16), "ss_in", None)}
w = bpy.data.worlds.new("ow"); sc.world = w; w.use_nodes = True; bg_ = w.node_tree.nodes["Background"]; bg_.inputs[0].default_value = hexc("#BFE2F5"); bg_.inputs[1].default_value = 1.15
sun = bpy.data.lights.new("of_sun", "SUN"); sun.energy = 2.2; sun.color = hexc("#FFF4E2")[:3]; sun.angle = .05; so = bpy.data.objects.new("of_sun", sun); add(so); so.rotation_euler = (math.radians(52), 0, math.radians(-62))
KEYL = bpy.data.lights.new("keyl", "AREA"); KEYL.size = 2.2; KEYL.energy = 60; KEYL.color = hexc("#FFF6EA")[:3]; ko = bpy.data.objects.new("keyl", KEYL); add(ko); ko.location = (-.8, -6.3, 2.6); ko.rotation_euler = (math.radians(58), 0, math.radians(-8)); ko.visible_camera = False
TOPL = bpy.data.lights.new("topl", "AREA"); TOPL.size = 14; TOPL.energy = 0; to = bpy.data.objects.new("topl", TOPL); add(to); to.location = (-2, 2, 16); to.visible_camera = False
cam_data = bpy.data.cameras.new("ocam"); cam_data.sensor_fit = "HORIZONTAL"; cam_data.sensor_width = 36; cam_data.clip_end = 300; cam_data.clip_start = .02; cam_data.dof.use_dof = True; cam = bpy.data.objects.new("ocam", cam_data); add(cam); sc.camera = cam
RW, RH_ = [int(x) for x in arg("--size", "540x960").split("x")]; r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
sc.cycles.max_bounces = 6; r_.resolution_x, r_.resolution_y = RW, RH_; r_.resolution_percentage = 100; r_.image_settings.file_format = "PNG"; r_.use_persistent_data = True
post(bloom=.35, threshold=1.3, disp=.003); r_.use_motion_blur = False; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .05
def still(nm, go=None):
    f, (loc, tgt, lens, fs), sk, pk = STILL[nm]; top = nm == "ten"; SCREEN.data.materials[0] = SMT[sk]
    if pk: PCS.data.materials[0] = SMT[pk]
    for t in (8, 9):
        vis(SETOBJ[t], True); vis([TBL[t]] + list(TBL[t].children_recursive), True); TBL[t].location = TC[t]; SETOBJ[t][0].location = TC[t]
        for k in range(4): CHR[t, k][0].location = TC[t]
    for r2, pr, i, t, k in CL: r2.location.z = -SIT_DROP
    for L in PROPS.values(): vis(L, False)
    vis(PROPS.get(nm, []), True); vis(ROOM, not top); vis(CEIL, not top and nm != "zen"); vis(FRONT, not top and nm != "zen"); bpy.data.objects["banner"].location = (0, Y1 - .16, 2.76); vis(BAN, not top); vis(WB, not top); vis(BIG, top); vis(STOOL, nm in ("kiku", "tanomu", "ss_tie", "keisan", "ss_same")); vis(GLOOM, False); vis(ODO, False); vis(HIGE, True); vis(BADGE, nm in ("hashiru", "utenai"))
    for L in CHR.values(): vis(L, True)
    for q in PEOPLE.values(): q["root"].scale = (1, 1, 1)
    for i in range(16): vis(HACHI[i], i != 4)
    (f if go is None else go)(); sync(); TOPL.energy = 3200 if top else 0; KEYL.energy = 0 if top else 60; sc.view_settings.exposure = -.1 if top else .05
    ko.location = V3((-.8, min(loc[1], 6.2), 2.75)); loc, tgt = V3(loc), V3(tgt); cam.location = loc; cam.rotation_euler = (0, 0, 0) if top else (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = lens * WIDE; cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = fs; bpy.context.view_layer.update(); bodies_check(PEOPLE); o = {}
    for i in range(16):
        v = _wc(sc, cam, PEOPLE[NM[i]]["body"]["head"].matrix_world.translation + V3((0, 0, .30)))
        if v.z > 0 and 0 < v.x < 1 and 0 < v.y < 1: o[{0: "N", 1: "P", 2: "C", 3: "D", 4: "K", 9: "B"}.get(i, f"c{i}")] = [round(v.x, 3), round(1 - v.y, 3)]
    return o
def stills():
    for nm in (arg("--frames", "") or ",".join(STILL)).split(","):
        t0 = time.time(); o = still(nm); fp = os.path.join(OUT, nm + ".png"); json.dump(o, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", nm, round(time.time() - t0), "秒", flush=True)
# ================= 動画（--timeline <daihon.py --timeline の出力>） =================
S_ = math.sin
def lerp3(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def crowd(t):
    """まわりの卓: 順番に山へ手をのばして打っている。頭も少し動く"""
    for i in range(16):
        q = (t * .42 + i * .377) % 1.7; seat_(i, ("smile", "n", "joy", "n", "smile")[(i * 3) % 5], TB(.048, -.455, TOP + .03).lerp(TB(.10, -.27, TOP + .09), S_(math.pi * q)) if q < 1 else None, .10 * S_(i * 1.7) + .10 * S_(t * .9 + i * 2.1))
    rows_off(); bpy.data.objects["pdc"].location = SD + V3((.32, .12, TOP + .012))
def clap(u, p=0.0): x = .026 + .050 * abs(S_(5.6 * u + p)); return ((x, -.545, 1.06), (-x, -.545, 1.06))
def walk_to(i, x0, x1, y, th, u, t1, hands, face, bow):
    """横から歩いてきて、止まって前かがみになる"""
    k = min(1.0, u / t1); g = abs(x1 - x0) * k; go = k < 1; b = ease(sg(u, t1 - .05, t1 + .35)); a = th if not go else (math.pi / 2 if x1 < x0 else -math.pi / 2); e = ease(sg(u, t1 - .15, t1 + .15)); a0 = math.pi / 2 if x1 < x0 else -math.pi / 2; dth = (th - a0 + math.pi) % math.tau - math.pi; sw = .13 * S_(g * 9) * (1 - e)
    h0 = ((.178, -.775 + sw, .91), (-.178, -.775 - sw, .91)); h1 = hands or (R0, L0); stand(i, x0 + (x1 - x0) * k, y, a0 + dth * e, (lerp3(h0[0], h1[0], b), lerp3(h0[1], h1[1], b)), face, bow * b, 0.0, feet(g, abs(x1 - x0)) if go else None)
def v_kiku(u, d):      # 社長と部長が、左右から新人の机へ来る
    crowd(u); j = .012 * S_(u * 23) * sg(u, .9, 1.1); at_desk(0, "worry", R=lerp3((.130, -.545, 1.00 + .012 * S_(u * 15)), (.145, -.560, 1.13), ease(sg(u, .75, 1.0))), L=lerp3((-.100, -.520, .985 + .012 * S_(u * 15 + 2)), (-.145, -.560, 1.13), ease(sg(u, .75, 1.0))), turn=-.05 + .42 * ease(sg(u, .45, .70)) * (1 - 2 * ease(sg(u, 1.45, 1.75))) + j)
    walk_to(1, -1.36, -.80, D_ + .30, FR + .55, u + .25, .75, ((.05, -.56, 1.0), (-.05, -.56, .97)), "n", 4); walk_to(3, 1.62, .80, D_ + .30, FR - .55, u, 1.25, None, "n", 4)
def v_zen(u, d): crowd_all(u)
def crowd_all(t):
    for i in range(16):
        if i == 4: continue
        q = (t * .42 + i * .377) % 1.7; seat_(i, ("smile", "n", "joy", "n", "smile")[(i * 3) % 5], TB(.048, -.455, TOP + .03).lerp(TB(.10, -.27, TOP + .09), S_(math.pi * q)) if q < 1 else None, .10 * S_(i * 1.7) + .10 * S_(t * .9 + i * 2.1))
    away(4)
def v_tanomu(u, d):      # 部長が肩ごしに頼む → 新人が手を上げる
    crowd(u); k = ease(sg(u, d * .42, d * .42 + .35)); at_desk(0, "joy" if k > .3 else "smile", R=lerp3((.130, -.545, 1.00 + .012 * S_(u * 15)), (.40 + .015 * S_(u * 7), -.56, 1.40), k), L=(-.100, -.520, .985 + .012 * S_(u * 15 + 2) * (1 - k)), turn=-.28 * (1 - k) + .10 * k); b = .5 + .5 * S_(u * 5.2)
    stand(2, .80, D_ + .30, FR - .50, ((.20, -.60, 1.12 + .035 * b * (1 - k)), (-.178, -.775, .91)), "smile" if k < .5 else "joy", 5 + 5 * S_(math.pi * sg(u, d * .55, d * .55 + .55)))
def v_nyu(u, d):      # 席の2人が、スマホで打ちこむ
    crowd(u); kyaku((1, 3))
    for i, k, a, p in ((6, 1, .75, 0), (5, 3, -.75, 1.4)): lk = ease(sg(u, d * .60 + p * .1, d * .60 + p * .1 + .3)); tp = .014 * max(0, S_(u * 13 + p)) * (1 - lk); h = HOLDP[0]; seat_k(i, k, "smile" if lk < .5 else "n", (h[0], h[1], h[2] + tp), a * lk + .10 * S_(u * 1.3 + p), nod=.10 * (1 - lk), left=HOLDP[1])
def v_tie(u, d):      # スクリーンが赤くなる → 頭をかかえる
    crowd(u); k = ease(sg(u, d * .48, d * .48 + .3)); at_desk(0, "smile" if u < d * .36 else "worry", R=lerp3((.10, -.52, 1.03 + .012 * S_(u * 15) * (1 - k)), (.165, -.700, 1.285), k), L=lerp3((-.10, -.52, 1.03 + .012 * S_(u * 15 + 2) * (1 - k)), (-.165, -.700, 1.285), k), turn=.10 * S_(u * 11) * k, nod=.05 + .06 * k)
def v_keisan(u, d):      # 電卓をたたく手
    crowd(u); q = u * 11; b = max(0, S_(q)); n = int(q / math.tau); at_desk(0, "worry", R=(.120 + .026 * ((n * 5) % 3 - 1), -.500 - .020 * ((n * 7) % 3 - 1), 1.000 + .045 * (1 - b)), L=(-.13, -.545, .99), turn=.25 + .30 * (S_(u * 2.4) > .2) * 0 + .16 * S_(u * 2.4)); PEOPLE[NM[0]]["root"].location.x += .44; stool.location = SD + V3((.44, .56, 0)); bpy.data.objects["pdc"].location = SD + V3((.32, .25, TOP + .012))
def v_awateru(u, d):      # 手をふり回してあわてる
    crowd(u); a, b = S_(u * 12.5), S_(u * 12.5 + 1.9); stand(0, .78 + .05 * S_(u * 6.2), D_ + .10, FR - .12 + .16 * S_(u * 6.2), ((.40 + .03 * b, -.56, 1.38 + .09 * a), (-.40 + .03 * a, -.56, 1.38 + .09 * b)), "worry", 3 + 2 * S_(u * 12.5), .30 * S_(u * 5.1)); q = S_(math.pi * sg(u, .5, 1.3)); stand(1, -.78, D_ + .20, FR + .60, None, "n", 4 + 7 * q, -.10 * q)
def v_same(u, d): crowd(u); gone(0)
def v_qr(u, d):      # 画面がまじゃすこの色に変わる → 2人がスマホを向ける
    crowd(u); kyaku((1, 3))
    for i, k, s, p in ((6, 1, -1, 0), (5, 3, 1, .18)): r = ease(sg(u, d * .38 + p, d * .38 + p + .4)); e = ease(sg(u, d * .72 + p * .6, d * .72 + p * .6 + .2)); seat_k(i, k, "joy" if e > .4 else "smile", lerp3(HOLDP[0], (.300, -.600, 1.40 + .010 * S_(u * 3)), r) if k == 3 else HOLDP[0], .80 * s * (.55 + .45 * r) * (1 - .15 * e), nod=.06 * S_(math.pi * e), left=lerp3(HOLDP[1], (-.300, -.600, 1.40 + .010 * S_(u * 3)), r) if k == 1 else HOLDP[1]); q = QP[i]; q.location = V3((0, -.545, 1.0)).lerp(V3(PEOPLE[NM[i]]["body"]["R" if k == 3 else "L"]["hand"].location) + V3((0, .030, .070)), r); q.rotation_euler = (math.radians(-38 + 34 * r), 0, (.55 if k == 3 else -.55) * r)      # カメラの側の手で上げる（反対の手だと、頭にかくれて見えない）
def v_mina(u, d):
    base(); crowd(u)
    for n, (i, x, y, f, h) in enumerate(((5, -.84, 8.75, "smile", HOLDP), (0, -.42, 8.45, "joy", HOLDP), (1, 0, 8.35, "smile", HOLDP), (3, .42, 8.45, "n", FAR_), (8, .84, 8.75, "joy", HOLDP))): e = ease(sg(u, .45 + .16 * n, .75 + .16 * n)); b = .004 * S_(u * 4 + n); stand(i, x, y, FR + x * .14, tuple((p[0], p[1], p[2] + b) for p in h), f if e > .5 else "n", 0, .10 * S_(u * 2.1 + n * 1.3) + (-.30 if n == 0 else .30 if n == 4 else 0) * ease(sg(u, d * .55, d * .55 + .3)), nod=(-.12 if i != 3 else .06) + .05 * S_(u * 2.6 + n))
def v_uteru(u, d):      # 新人が牌を切る。両どなりが拍手
    crowd(u); kyaku((1, 2, 3)); k = S_(math.pi * ease(sg(u, d * .18, d * .18 + .8))); r = ease(sg(u, d * .60, d * .60 + .25)); h = TB(.06, -.42, TOP + .05).lerp(TB(.02, -.24, TOP + .06), k); seat_k(0, 2, "joy", tuple(V3(h).lerp(V3((.40, -.56, 1.42 + .02 * S_(u * 9))), r)), .10 * S_(u * 3)); a, b = clap(u), clap(u, 1.1)
    seat_k(2, 1, "smile", a[0], -.30 + .06 * S_(u * 3), left=a[1]); seat_k(1, 3, "joy", b[0], .30 + .06 * S_(u * 2.6), left=b[1])
def v_end(u, d):
    crowd(u); r = .030 * abs(S_(u * 3.4)); stand(0, 0, 8.10, FR, ((.262, -.600, .985 + r), (-.262, -.600, .985 + r)), "joy", 0, .10 * S_(u * 2.2)); bpy.context.view_layer.update()
    KF.location.z = .985 + r      # 札は手と一緒に動く
    for o, (x0, y0, z0), (a0, b0, c0) in CONF: o.location = (x0 + .06 * S_(u * 2.2 + z0 * 9), y0 + 10.6, .06 + (z0 - .42 * u) % 2.7); o.rotation_euler = (a0 + u * 2.3, b0 + u * 1.7, c0)      # 紙ふぶきが、ひらひら落ちる
    for n, (i, x, y, f) in enumerate(((5, -.52, 8.45, "joy"), (6, .52, 8.45, "smile"), (1, .98, 8.75, "joy"), (7, -.98, 8.75, "smile"), (3, .28, 9.1, "smile"), (2, -.28, 9.1, "joy"))): stand(i, x, y, FR + x * .10, clap(u, n * .9) if i != 2 else ((.25, -.74, 1.45 + .05 * S_(u * 7)), L0), f, 0, .08 * S_(u * 2 + n))
def seqs(nm, u, d):
    """(スクリーンの絵, パソコンの絵)"""
    e = ("ss_err", "ss_er2")[int(u / .55) % 2]; q = lambda a, b: f"ss_in{max(0, min(5, int((u - a) / (b - a) * 6)))}"
    if nm in ("kiku", "awateru"): return e, e
    if nm in ("zen", "tanomu"): return "ss_in0", "ss_in0"
    if nm == "nyu": x = q(.1, d * .60) if u < d * .72 else e; return x, None
    if nm == "ss_tie": x = "ss_in5" if u < d * .36 else "ss_tie"; return x, x
    if nm == "keisan": return "ss_tie", "ss_tie"
    if nm == "ss_same": x = q(0, d * .30) if u < d * .34 else "ss_same"; return x, x
    if nm == "qr": return ("ss_er2" if u < d * .22 else "mj_qr"), None
    return STILL[nm][2:]
MOVE = {"kiku": (v_kiku, .05), "zen": (v_zen, .10), "tanomu": (v_tanomu, .04), "nyu": (v_nyu, .05), "ss_tie": (v_tie, .20), "keisan": (v_keisan, .06), "awateru": (v_awateru, .05), "ss_same": (v_same, .20), "qr": (v_qr, .09), "mina": (v_mina, .05), "uteru": (v_uteru, .05), "ap_end": (v_end, .03)}
if not arg("--timeline", ""): stills()
else:
    TLN = [s for s in json.load(open(arg("--timeline", ""), encoding="utf-8")) if s["key"] in MOVE]; STILL0 = dict(STILL); KF = bpy.data.objects["kf"]; CONF = [(o, tuple(o.location), tuple(o.rotation_euler)) for o in PROPS["ap_end"] if o.name.startswith("cf")]
    QP = {i: bpy.data.objects[f"hp{i}{(.10, -.50, 1.30)}"] for i in (5, 6)}
    F_ = [f for f in range(int(json.load(open(arg("--timeline", ""), encoding="utf-8"))[-1]["t"][1] * FPS)) if any(s["t"][0] <= f / FPS < s["t"][1] for s in TLN)]; sel = arg("--frames", ""); T = lambda k, u=.5: next(int((s["t"][0] + (s["t"][1] - s["t"][0]) * u) * FPS) for s in TLN if s["key"] == k); todo = eval(sel, {"range": range, "NF": F_[-1] + 1, "T": T, "F": F_}) if sel else F_
    for f in todo:
        fp = os.path.join(OUT, f"f{f:04d}.png"); s = next((s for s in TLN if s["t"][0] <= f / FPS < s["t"][1]), None)
        if not s or os.path.exists(fp): continue
        nm = s["key"]; a, b = s["t"]; u, d = f / FPS - a, b - a; go, push_ = MOVE[nm]; fn, (loc, tgt, lens, fs), _, _ = STILL0[nm]; k = u / d; k = .5 * k + .5 * ease(k); sk, pk = seqs(nm, u, d); STILL[nm] = (fn, (V3(loc).lerp(V3(tgt), push_ * k), tgt, lens, fs), sk, pk)
        t0 = time.time(); o = still(nm, lambda: go(u, d)); json.dump(o, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, nm, round(time.time() - t0), flush=True)

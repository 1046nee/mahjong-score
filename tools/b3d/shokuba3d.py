# -*- coding: utf-8 -*-
"""「職場で麻雀大会」（docs/video-sokode.md の5。台本は daihon.py の shokuba）。scene.py --scene shokuba。
--timeline <daihon.py --timeline の出力> で動画のコマ、無ければ場面ごとの静止画（--frames に場面の名前）。出力は PNG と、頭の場所の .json。
画角: 前のスクリーンの表と横断幕・人の頭と手が、端を切られても残る範囲（safe.CROP）に全部入る所で撮る（framefit.py。写しの24人も数える）。字幕は上の天井の所に出す（下だと、人とスマホがかくれる）。
スクリーンの表は、前の場面の続きの中身を映す（screen_shot.py）。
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
RX, Y0, Y1, RH = 3.9, -6.8, 11.4, 3.2; SZ = 1.71; CX_, DY = 1.72, 2.2; TC = [V3(((-CX_, CX_)[t % 2], DY * (t // 2), 0)) for t in range(10)]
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
    for z, h in ((.42, .84), (2.90, .60)): bbox(f"wl{z}", (.12, Y1 - Y0, h), V3((-RX, YM, z)), wl, r=.001)      # 左の壁: 窓の下と上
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
    bbox("scr", (3.34, .03, 1.82), V3((0, Y1 - .09, SZ)), pmat("scrfr", "#2B3338", .5, .02), r=.01); bbox("scr2", (3.5, .09, .09), V3((0, Y1 - .10, SZ + .94)), al, r=.1)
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
for k in ("ss_ttl0", "ss_ttl1", "ss_tie", "ss_same", "ss_err", "ss_er2", *[f"ss_in{q}" for q in range(6)], *[f"ss_sm{q}" for q in range(3)], "mj_qr", "mj_rank"): SMT[k] = img_mat("m_" + k, os.path.join(SD_, k + ".png"), .80, True)
rec(lambda: gamen("SCREEN", 3.2, 1.7, None, V3((0, Y1 - .112, SZ)), "ss_in0"), ROOM); SCREEN = bpy.data.objects["SCREEN"]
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
    ck = pmat("of_cork", "#C99F6B", .95, .12, 60, .1); bbox("ckf", (.030, 2.06, 1.16), V3((RX - .075, 8.55, 1.72)), OAK, r=.02); bbox("ckb", (.034, 1.96, 1.06), V3((RX - .078, 8.55, 1.72)), ck, r=.01)      # 奥の右の壁: お知らせの板と低い棚（手計算の場面を、横から撮る時のうしろ）
    for q, (y, z, w_, h_, c) in enumerate(((7.86, 1.98, .30, .42, "#FFFFFF"), (8.24, 2.02, .34, .24, "#FCE7C8"), (8.62, 1.96, .30, .42, "#CFE6EC"), (9.04, 2.00, .36, .30, "#FFFFFF"), (7.92, 1.46, .36, .28, "#F4D9D3"), (8.36, 1.52, .30, .42, "#FFFFFF"), (8.80, 1.46, .34, .26, "#DCEBD6"), (9.20, 1.52, .28, .40, "#FCE7C8"))): bbox(f"ckp{q}", (.006, w_, h_), V3((RX - .098, y, z)), pmat("ps" + c, c, .8, .02), (math.radians((q * 37) % 5 - 2), 0, 0), r=.01); fsphere(f"ckn{q}", .014, V3((RX - .106, y, z + h_ * .42)), RED_ if q % 2 else ORG); [bbox(f"ckl{q}{j}", (.004, w_ * (.70 - .16 * (j % 2)), .014), V3((RX - .103, y, z + h_ * .24 - j * .055)), INK_, r=.05) for j in range(int(h_ / .085))]
    bbox("cbz", (.46, 2.5, .74), V3((RX - .32, 8.55, .37)), cb, r=.02); bbox("cbzt", (.48, 2.52, .024), V3((RX - .32, 8.55, .752)), dk, r=.03); [bbox(f"cbzl{q}", (.006, .012, .68), V3((RX - .552, 7.72 + q * .83, .37)), PCG, r=.1) for q in range(3)]; files("fz", (RX - .30, 9.62, .765), -math.pi / 2, 7, 31); laptop("lz", (RX - .32, 8.62, .765), -math.pi / 2 + .1, "graph"); mug("gz", (RX - .40, 8.22, .765), "#D9728A"); trays("tz", (RX - .30, 7.72, .765), -math.pi / 2)
    hako("hk4", (-1.46, 10.98, 0), .10); hako("hk5", (-1.44, 10.98, .302), -.12, (.38, .28, .22), "備品"); hako("hk6", (-1.04, 11.05, 0), -.08, (.34, .26, .24), "資料")      # スクリーンの下の両わき: 段ボールと、電話・ファイルの載った低い棚（スクリーンの下のふち .80 より低く）
    bbox("cbs", (.80, .40, .42), V3((1.36, 11.08, .21)), cb, r=.02); bbox("cbst", (.82, .42, .024), V3((1.36, 11.08, .430)), dk, r=.03); [bbox(f"cbsh{q}", (.16, .014, .018), V3((1.16 + q * .40, 10.872, .32)), PCB, r=.2) for q in range(2)]; denwa("dsn", (1.60, 11.04, .443), .05); files("fsn", (1.00, 11.08, .443), 0, 5, 17)
    for q, (x, y, a, c) in enumerate(((-.62, .55, .3, "#2B2F36"), (.70, 1.5, -.4, "#5A3A26"), (-.66, 2.9, .2, "#2B3A56"), (.64, 3.9, -.2, "#2B2F36"))):      # 床に置いた通勤かばん
        e = koro(f"kb{q}", (x, y, 0), a); bbox(f"kb1{q}", (.36, .11, .26), V3((0, 0, .13)), pmat("kbn" + c, c, .5, .04), parent=e, r=.12); curve_line(f"kb2{q}", [V3((-.075 + .15 * w / 8, 0, .255 + .055 * math.sin(math.pi * w / 8))) for w in range(9)], .009, pmat("kbn" + c, c, .5, .04)).parent = e
def banner():
    """横断幕（紅白のふち）。天井からひもで下げる"""
    e = koro("banner", (0, .55, 2.34)); parented(e, lambda: (bbox("bn", (3.36, .012, .44), V3((0, 0, 0)), pmat("bn_w", "#FBF8F1", .85, .02, 20, .03), r=.005), [bbox(f"bns{sx}{j}", (.062, .014, .44), V3((sx * (1.648 - j * .124), -.001, 0)), RED_, r=.005) for sx in (-1, 1) for j in range(3)],
        fit(text3d("bnt", "第1回 社内麻雀大会", V3((0, -.012, 0)), .5, INK_, ext=.002), 2.46), [bbox(f"bnk{sx}", (.006, .006, .12), V3((sx * 1.5, 0, .27)), STEEL, r=.1) for sx in (-1, 1)]))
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
exec(compile(open(os.path.join(HERE, "sumaho3d.py"), encoding="utf-8").read(), "sumaho3d.py", "exec"))
def phone_(i, p=(0, -.545, 1.0), rx=-38, show=False, rz=0, k=1.45, img="team", case=None):
    """手に持つスマホ（人に合わせて、本物より大きめ＝小さいと何をしているか分からない）。形は sumaho3d.py（スマホの枠の決まり）。show＝画面を相手に向ける。img＝画面の絵"""
    return sumaho(f"hp{i}{p}", RT(i), p, .0777 * k, (math.radians(rx), 0, math.radians(rz)), img, show, case or CASES[i % 6])
HOLDP = ((.075, -.575, .97), (-.075, -.575, .97)); R0, L0 = (.178, -.775, .91), (-.178, -.775, .91); UPR, UPL = (.25, -.74, 1.45), (-.25, -.74, 1.45); FAR_ = ((.060, -.555, 1.09), (-.060, -.555, 1.09))
def kami(name, p, rot=(0, 0, 0), k=1.0, lines=6):
    """紙1枚（罫線と数字の跡）"""
    e = koro(name, p); e.rotation_euler = rot; e.scale = (k,) * 3; parented(e, lambda: (bbox(name + "a", (.21, .297, .002), V3((0, 0, 0)), pmat("kami", "#FCFBF6", .85, .02), r=.01), [bbox(f"{name}l{j}", (.17, .003, .0006), V3((0, .10 - j * .036, .0013)), pmat("kamil", "#8E979A", .8), r=.1) for j in range(lines)], [bbox(f"{name}m{j}", (.026, .012, .0006), V3((-.06 + .045 * (j % 4), .082 - .036 * (j // 4), .0015)), INK_, (0, 0, .2 * (j % 3 - 1)), r=.2) for j in range(lines * 4 - 4)])); return e
SD = V3((0, 8.30, 0)); KC = V3((0, 7.6, 0))      # 新人の机（スクリーンの前。いちばん奥の2卓は、この場面では片づける）・見ている席の卓（いちばん奥の卓を、まん中の通路へ動かす）
def medal():
    """表彰: 新人が両手で「特別休暇 1日」の札を上げる・紙ふぶき"""
    e = koro("kf", (0, 0, 0)); e.parent = RT(0); e.location = (0, -.600, .985); e.rotation_euler = (math.radians(6), 0, math.pi)
    parented(e, lambda: (bbox("kf1", (.56, .014, .33), V3((0, 0, 0)), pmat("ky", "#F9C62E", .5, .02), r=.03), bbox("kf2", (.515, .016, .285), V3((0, -.001, 0)), WTX, r=.02), [fit(text3d(f"kf3{j}", tx, V3((0, -.011, dz)), .1, m_, ext=.001), w_) for j, (tx, dz, w_, m_) in enumerate((("特別休暇", .062, .42, INK_), ("1日", -.066, .20, RED_)))]))
    r = random.Random(5)
    for q in range(170): c = TCOL[q % 8]; bbox(f"cf{q}", (.052, .036, .003), V3((r.uniform(-1.6, 1.6), r.uniform(6.6, 9.9), r.uniform(.3, 4.6))), pmat("cf" + c, c, .6, 0), (r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3)), r=.05)
prop("ap_end", medal)
prop("mina", lambda: [phone_(0, (0, -.530, 1.135), 12, True, 0, 2.0, case="#1F2A28"), phone_(3, (0, -.500, 1.115), -18), *[phone_(i) for i in (1, 5, 8)]])      # 新人は、画面をこちらへ見せる
prop("awateru", lambda: phone_(1, img="sheet")); prop("nyu", lambda: [phone_(5, rz=50, img="sheet"), phone_(12, rz=-50, img="sheet"), phone_(9, img="sheet")]); prop("qr", lambda: [phone_(i, (.10, -.50, 1.30), -8, k=1.6, img="cam") for i in (5, 12)])      # 横を向いて座る2人のスマホは、画面が少しこちらへ向く
def butai():
    """締めの絵の、後ろの列が乗る低い台"""
    bbox("bt_", (2.5, .80, STG), V3((0, 9.35, STG / 2)), pmat("kd_c", "#FFFFFF", .85, .03, 20, .05), r=.02); bbox("bt_t", (2.54, .84, .03), V3((0, 9.35, STG - .014)), OAK, r=.03); [bbox(f"bt_r{j}", (.156, .008, .16), V3((-1.17 + j * .334, 8.944, STG - .13)), RED_, r=.02) for j in range(8)]
STG = .36; prop("ap_end", butai)
UCH = []; prop("uteru,kiku", lambda: UCH.append(_tl("uch", "z7", KC + V3((0, 0, 1)))))      # 新人が切る牌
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
D_ = SD.y; S_ = math.sin
def lerp3(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def rows_off(T=(8, 9)):
    """奥の卓（t=8,9。客席の目の場面では6,7も＝画面の端で人が切れるため）と、その人を片づける"""
    away(*[i for i, (t, _) in SEAT0.items() if t in T])
    for t in T: vis(SETOBJ[t], False); vis([TBL[t]] + list(TBL[t].children_recursive), False); [vis(CHR[t, k], False) for k in range(4)]
    for r_, pr, i, t, k in CL:
        if t in T: r_.location.z = -60
def crowd(t, off=(8, 9), k4=True):
    """まわりの卓: 順番に山へ手をのばして打っている。頭も少し動く"""
    for i in range(16):
        q = (t * .42 + i * .377) % 1.7; seat_(i, ("smile", "n", "joy", "n", "smile")[(i * 3) % 5], TB(.048, -.455, TOP + .03).lerp(TB(.10, -.27, TOP + .09), S_(math.pi * q)) if q < 1 else None, .10 * S_(i * 1.7) + .10 * S_(t * .9 + i * 2.1))
    if not k4: away(4)
    if off: rows_off(off)
def sync():
    """写しの24人を、もとの人と同じ姿勢・表情にそろえる（座っている人だけ）"""
    for r, pr, i, t, s in CL:
        if PEOPLE[NM[i]]["root"].scale[0] > 1.01 or PEOPLE[NM[i]]["root"].location.z < -40: continue
        for a, b in pr:
            if not a.name.startswith("hct"): b.matrix_basis = a.matrix_basis.copy(); b.hide_render = a.hide_render
def desk_pc():
    """新人の机: ノートパソコン（画面は新人の側。映す絵は場面ごとに PCS で替える）・マグカップ・電卓。幅をせまくして、左右に立つ人の手が天板にもぐらないようにする"""
    bbox("pdt", (.98, .62, .04), SD + V3((0, 0, TOP - .02)), WHT, r=.05); [cyl_p(f"pdl{a}{b}", .018, TOP - .04, SD + V3((a * .44, b * .25, (TOP - .04) / 2)), STEEL) for a in (-1, 1) for b in (-1, 1)]; laptop("PC", SD + V3((-.02, .02, TOP)), math.pi, "ss_in0"); mug("pdm", SD + V3((.40, -.20, TOP)), "#E8792B"); kami("pdk", SD + V3((-.34, .06, TOP + .003)), (0, 0, 3.3), .72)
    c = koro("pdc", SD + V3((.32, .12, TOP + .012)), math.pi + .15); parented(c, lambda: (bbox("pc0", (.13, .19, .022), V3((0, 0, 0)), pmat("dtk", "#30363C", .45, .03), r=.1), bbox("pc1", (.108, .040, .006), V3((0, .062, .012)), pmat("lcd", "#B9CDA8", .3, .02), r=.05), [bbox(f"pck{q}", (.021, .019, .008), V3((-.040 + (q % 4) * .027, .022 - (q // 4) * .027, .013)), WHT if q % 4 < 3 else ORG, r=.2) for q in range(16)]))
prop("kiku,tanomu,awateru,ss_tie,keisan,ss_same", desk_pc); PCS, PCO, PDC, PDK = (bpy.data.objects[k] for k in ("PC3", "PC", "pdc", "pdk"))
def desk_home():
    """机の上の物を、いつもの場所へ"""
    PCO.location = SD + V3((-.02, .02, TOP)); PCO.rotation_euler = (0, 0, math.pi); PDC.location = SD + V3((.30, .10, TOP + .012)); PDC.rotation_euler = (0, 0, math.pi + .15); PDK.location = SD + V3((-.34, .06, TOP + .003))
def kyaku(seats):
    """まん中の卓に、いすを置く席"""
    rows_off((6, 7, 8, 9)); t = 9; vis([TBL[t]] + list(TBL[t].children_recursive), True); vis(SETOBJ[t], True); TBL[t].location = KC; SETOBJ[t][0].location = KC
    for k in range(4): vis(CHR[t, k], k in seats); CHR[t, k][0].location = KC
class _St:      # 集計係のいす（人の中心の場所で置く。いすの形は席0の向き＝中心は y=-.665）
    def __setattr__(s, k, v): _stool.location = V3((v[0], v[1] - .665, 0))
_stool = clone(_c)[0]; STOOL = [_stool] + list(_stool.children_recursive); _stool.rotation_euler = (0, 0, FR); stool = _St()
def at_desk(i, face="worry", R=(.130, -.545, 1.00), L=(-.100, -.520, .985), turn=0.0, nod=0.0):
    """机に、こちらを向いて座る"""
    q = PEOPLE[NM[i]]; q["body"]["bow"] = 0; r = q["root"]; r.scale = (1, 1, 1); r.rotation_euler = (0, 0, FR); p = SD + V3((0, .56, 0)); r.location = p + V3((0, 0, -SIT_DROP)) - V3((.8 * math.sin(FR), -.8 * math.cos(FR), 0)); legs_pose(q, 1); pose_body(q["body"], V3(R), V3(L)); q["body"]["head"].rotation_euler[2] = turn; q["body"]["head"].rotation_euler[0] += nod; face_set(FACES, 200 + i, face); stool.location = p
def seat_k(i, k, face="n", hand=None, turn=0.0, nod=0.0, left=None): o = V3(TC[9]); TC[9] = KC; seat_(i, face, hand, turn, (9, k), nod, left); TC[9] = o
def clap(u, p=0.0): x = .026 + .050 * abs(S_(5.6 * u + p)); return ((x, -.545, 1.06), (-x, -.545, 1.06))
def walk_to(i, x0, x1, y, th, u, t1, hands, face, bow):
    """横から歩いてきて、止まって前かがみになる"""
    k = min(1.0, u / t1); g = abs(x1 - x0) * k; go = k < 1; b = ease(sg(u, t1 - .05, t1 + .35)); e = ease(sg(u, t1 - .15, t1 + .15)); a0 = math.pi / 2 if x1 < x0 else -math.pi / 2; dth = (th - a0 + math.pi) % math.tau - math.pi; sw = .13 * S_(g * 9) * (1 - e)
    h0 = ((.178, -.775 + sw, .91), (-.178, -.775 - sw, .91)); h1 = hands or (R0, L0); stand(i, x0 + (x1 - x0) * k, y, a0 + dth * e, (lerp3(h0[0], h1[0], b), lerp3(h0[1], h1[1], b)), face, bow * b, 0.0, feet(g, abs(x1 - x0)) if go else None)
# ================= 場面（u＝場面の頭からの秒・d＝長さ） =================
def temae(u, d):
    """始まりの3秒で、麻雀の動画だと分かるように: いちばん手前の卓で、1人が牌を切る → 2人とも、固まった新人のほうへふり返る"""
    global KC
    KC0, KC = KC, V3((0, 7.30, 0)); kyaku((1, 3)); k = ease(sg(u, .12, .62)); g = 1 - ease(sg(u, .66, .95)); p = RV[0].lerp(RV[1], k) + V3((0, 0, .085 * S_(math.pi * k))); UCH[0].location = KC + Rz(3) @ p; UCH[0].rotation_euler = (math.radians(90 * (1 - k)), 0, 3 * math.pi / 2); L_ = TB(-.048, -.455, TOP + .03); h = V3(TB(.048, -.455, TOP + .03)).lerp(TB(p.x, p.y - .045, p.z + .030), g); m = ease(sg(u, 1.0, 1.35)); n = ease(sg(u, 1.15, 1.5))
    seat_k(5, 3, "n" if m > .5 else "smile", tuple(h), .85 * m + .05 * S_(u * 3), nod=.12 * (1 - m), left=tuple(L_)); seat_k(12, 1, "n" if n > .5 else "smile", tuple(TB(.048, -.455, TOP + .03)), -.85 * n + .05 * S_(u * 2.6 + 1), nod=.12 * (1 - n), left=tuple(L_)); KC = KC0
def v_kiku(u, d):      # 社長と部長が、左右から新人の机へ来る（手前の卓では、対局の途中）
    crowd(u); temae(u, d); j = .012 * S_(u * 23) * sg(u, .9, 1.1); at_desk(0, "worry", R=lerp3((.130, -.545, 1.00 + .012 * S_(u * 15)), (.145, -.560, 1.13), ease(sg(u, .75, 1.0))), L=lerp3((-.100, -.520, .985 + .012 * S_(u * 15 + 2)), (-.145, -.560, 1.13), ease(sg(u, .75, 1.0))), turn=-.05 + .42 * ease(sg(u, .45, .70)) * (1 - 2 * ease(sg(u, 1.45, 1.75))) + j)
    walk_to(1, -1.40, -.70, D_ + .50, FR + .55, u + .25, .75, ((.05, -.56, 1.0), (-.05, -.56, .97)), "n", 4); walk_to(3, 1.66, .70, D_ + .50, FR - .55, u, 1.25, None, "n", 4)
def v_zen(u, d): crowd(u, (), False)
def v_tanomu(u, d):      # 課長が肩ごしに頼む → 新人が手を上げる（スクリーンの「集計係 未定」が「新人」に変わり、そのあと表が映る）
    crowd(u); k = ease(sg(u, d * .42, d * .42 + .35)); at_desk(0, "joy" if k > .3 else "smile", R=lerp3((.130, -.545, 1.00 + .012 * S_(u * 15)), (.36 + .015 * S_(u * 7), -.56, 1.40), k), L=(-.100, -.520, .985 + .012 * S_(u * 15 + 2) * (1 - k)), turn=-.28 * (1 - k) + .10 * k); b = .5 + .5 * S_(u * 5.2)
    stand(2, .86, D_ + .34, FR - .50, ((.20, -.60, 1.12 + .035 * b * (1 - k)), (-.178, -.775, .91)), "smile" if k < .5 else "joy", 5 + 5 * S_(math.pi * sg(u, d * .55, d * .55 + .55)))
def v_nyu(u, d):      # ちがうチームの3人が、スマホで打ちこむ → 「はずだった」で、顔を見合わせる
    crowd(u); kyaku((1, 2, 3)); hm = ease(sg(u, d * .66, d * .66 + .25))
    for i, k, a, p in ((12, 1, .75, 0), (5, 3, -.75, 1.4), (9, 2, .0, .7)):
        lk = ease(sg(u, d * .56 + p * .1, d * .56 + p * .1 + .3)); tp = .014 * max(0, S_(u * 13 + p)) * (1 - lk); h = HOLDP[0]; seat_k(i, k, "worry" if hm > .5 else "smile", (h[0], h[1], h[2] + tp), a * lk + .10 * S_(u * 1.3 + p), nod=.12 * (1 - lk), left=HOLDP[1])
def v_tie(u, d):      # 表の同点の所が大きく映る → 頭をかかえる
    crowd(u); k = ease(sg(u, d * .34, d * .34 + .3)); at_desk(0, "n" if u < d * .30 else "worry", R=lerp3((.10, -.52, 1.03 + .012 * S_(u * 15) * (1 - k)), (.165, -.700, 1.285), k), L=lerp3((-.10, -.52, 1.03 + .012 * S_(u * 15 + 2) * (1 - k)), (-.165, -.700, 1.285), k), turn=.10 * S_(u * 11) * k, nod=.05 + .06 * k)
def v_keisan(u, d):      # 横顔: パソコンはわきへよけて、電卓をたたく → 合わなくて、頭に手をやる
    crowd(u, (6, 7, 8, 9)); q = u * 11; w_ = ease(sg(u, d * .44, d * .44 + .25)); b = max(0, S_(q)) * (1 - w_ * .8); n = int(q / math.tau); PCO.location = SD + V3((.235, -.03, TOP)); PCO.rotation_euler = (0, 0, math.pi + .80); PDC.location = SD + V3((-.10, .215, TOP + .012)); PDC.rotation_euler = (0, 0, math.pi - .06); PDK.location = SD + V3((-.22, -.14, TOP + .003))
    at_desk(0, "worry", R=lerp3((.100 + .024 * ((n * 5) % 3 - 1), -.500 + .018 * ((n * 7) % 3 - 1), 1.018 + .045 * (1 - b)), (.085, -.640, 1.215), w_), L=(-.13, -.545, 1.00), turn=.10 * S_(u * 2.4) * (1 - w_) + .10 * S_(u * 7) * w_, nod=.10 + .05 * w_)
def v_awateru(u, d):      # 机の前へ出て、手をふり回してあわてる（社長が、そのわきで表を上書きしている）
    crowd(u); a, b = S_(u * 12.5), S_(u * 12.5 + 1.9); stand(0, .42 + .04 * S_(u * 6.2), 7.50, FR - .10 + .14 * S_(u * 6.2), ((.270 + .025 * b, -.600, 1.36 + .09 * a), (-.270 + .025 * a, -.600, 1.36 + .09 * b)), "worry", 3 + 2 * S_(u * 12.5), .30 * S_(u * 5.1)); q = S_(math.pi * sg(u, .5, 1.3)); stand(1, -.46, 7.62, FR + .42, HOLDP, "n", 2 + 7 * q, -.10 * q, nod=.06)
def v_same(u, d): crowd(u); away(0)
def ph_at(i, k, w_, n_, r):
    """スマホを、体の前（r=0）から、世界の場所 w_ へ上げる（r=1）。n_＝画面の向き（世界の x,y）"""
    q = QP[i]; th = k * math.pi / 2; m = Rz(-k) @ (V3(w_) - PEOPLE[NM[i]]["root"].location); a1 = math.atan2(n_[0], -n_[1]) - th; a1 = (a1 + math.pi) % math.tau - math.pi; q.location = V3((0, -.545, 1.0)).lerp(m, r); q.rotation_euler = (math.radians(-38 + 32 * r), 0, a1 * r); return m
def v_qr(u, d):      # 画面がまじゃすこの色に変わる → 2人がスマホを向ける
    crowd(u); kyaku((1, 3))
    for i, k, s, p in ((12, 1, -1, 0), (5, 3, 1, .18)):
        r = ease(sg(u, d * .34 + p, d * .34 + p + .4)); e = ease(sg(u, d * .60 + p * .6, d * .60 + p * .6 + .2)); seat_k(i, k, "smile"); m = ph_at(i, k, (-s * .325, KC.y - .07, 1.085 + .008 * S_(u * 3 + p)), (-s * .50, -.87), r); g = m + V3((0, -.012, -.095))
        seat_k(i, k, "joy" if e > .4 else "smile", tuple(V3(HOLDP[0]).lerp(g, r)) if k == 3 else HOLDP[0], .85 * s * (1 - r) - .10 * s * r, nod=.06 * S_(math.pi * e), left=tuple(V3(HOLDP[1]).lerp(g, r)) if k == 1 else HOLDP[1])      # はじめはスクリーンを見て、それからカメラの側の手でスマホを上げる（スクリーンの側だと、頭にかくれて見えない）。顔はスマホへ向く
        bpy.data.objects[f"hp{i}{(.10, -.50, 1.30)}b"].data.materials[0] = sumaho_mat("team" if u > d * .56 + p * .6 else "cam")
def v_mina(u, d):      # スクリーンに順位。新人は、スマホの画面をこちらへ見せる。部長だけ、遠くに離して見ている
    crowd(u)
    for n, (i, x, y, f, h) in enumerate(((5, -.86, 8.52, "smile", HOLDP), (1, -.45, 8.26, "n", HOLDP), (0, 0, 7.95, "joy", ((.098, -.585, 1.075), (-.098, -.585, 1.075))), (3, .45, 8.26, "smile", FAR_), (8, .86, 8.52, "joy", HOLDP))):
        e = ease(sg(u, .25 + .12 * n, .55 + .12 * n)); b = .004 * S_(u * 4 + n); stand(i, x, y, FR + x * .14, tuple((p[0], p[1], p[2] + b) for p in h), f if e > .5 else "n", 0, .10 * S_(u * 2.1 + n * 1.3) + (-.35 if n == 1 else 0) * ease(sg(u, d * .5, d * .5 + .3)), nod=(0 if i in (0, 3) else -.12) + .05 * S_(u * 2.6 + n))
RV = (V3((.194, -.335, TOP + TL / 2)), V3((.021, -.206, TOP + TT / 2 + .001)))      # 切る牌: 手牌の右端 → 河
def v_uteru(u, d):      # 新人が、牌を1枚切る → 両手を上げて喜ぶ。両どなりが拍手
    crowd(u); kyaku((1, 2, 3)); g = ease(sg(u, 0, .28)); k = ease(sg(u, .34, .98)); p = RV[0].lerp(RV[1], k) + V3((0, 0, .085 * S_(math.pi * k))); UCH[0].location = KC + Rz(2) @ p; UCH[0].rotation_euler = (math.radians(90 * (1 - k)), 0, math.pi)
    h = V3(TB(.048, -.455, TOP + .03)).lerp(TB(p.x, p.y - .045, p.z + .030), g * (1 - ease(sg(u, 1.02, 1.25)))); r = ease(sg(u, d * .58, d * .58 + .25)); w_ = .02 * S_(u * 9); seat_k(0, 2, "joy" if u > 1.0 else "smile", tuple(h.lerp(V3((.36, -.58, 1.42 + w_)), r)), .08 * S_(u * 3), nod=.14 * (1 - ease(sg(u, 1.0, 1.25))), left=tuple(V3(TB(-.048, -.455, TOP + .03)).lerp(V3((-.36, -.58, 1.42 - w_)), r)))
    c = ease(sg(u, 1.05, 1.30)); a, b = clap(u), clap(u, 1.1); rs = (TB(.048, -.455, TOP + .03), TB(-.048, -.455, TOP + .03)); seat_k(2, 1, "smile", tuple(V3(rs[0]).lerp(V3(a[0]), c)), -.30 + .06 * S_(u * 3), left=tuple(V3(rs[1]).lerp(V3(a[1]), c))); seat_k(1, 3, "joy" if c > .5 else "smile", tuple(V3(rs[0]).lerp(V3(b[0]), c)), .30 + .06 * S_(u * 2.6), left=tuple(V3(rs[1]).lerp(V3(b[1]), c)))
def v_end(u, d):      # 若手の4人が前、上司たちが後ろの台の上から拍手。紙ふぶきは落ちて、床に残る
    crowd(u); r = .030 * abs(S_(u * 3.4)); stand(0, 0, 8.02, FR, ((.262, -.600, .985 + r), (-.262, -.600, .985 + r)), "joy", 0, .10 * S_(u * 2.2)); KF.location.z = .985 + r      # 札は手と一緒に動く
    for o, (x0, y0, z0), (a0, b0, c0) in CONF: t1 = max(0, (z0 - .012) / .62); q = min(u, t1); e = 1 if u < t1 else 0; o.location = (x0 + .06 * S_(q * 2.2 + z0 * 9), y0, max(.006, z0 - .62 * q)); o.rotation_euler = ((a0 + q * 2.3) * e, (b0 + q * 1.7) * e, c0)
    for n, (i, x, y, f, z) in enumerate(((5, -.50, 8.34, "joy", 0), (6, .50, 8.34, "smile", 0), (7, -.96, 8.62, "smile", 0), (8, .96, 8.62, "joy", 0), (1, 0, 9.35, "joy", STG), (2, -.62, 9.35, "smile", STG), (3, .62, 9.35, "smile", STG))): stand(i, x, y, FR + x * .10, clap(u, n * .9), f, 0, .08 * S_(u * 2 + n)); PEOPLE[NM[i]]["root"].location.z += z
# ================= カメラ・映す絵 =================
CK = (V3((0, 4.35, 2.85)), V3((0, 11.3, 1.05)), 66, 9); CS = (V3((0, 3.90, 2.30)), V3((0, 11.3, 1.115)), 72, 9)      # 前のスクリーンを見る目（立つ人の頭が、スクリーンにかからない高さ）。CS＝卓の2人ごし
PCN = V3((0, math.cos(math.radians(18)), math.sin(math.radians(18)))); PCC = SD + V3((-.02, -.129, TOP + .1206))      # パソコンの画面の、正面の向きと、真ん中
#        場面: (動き, カメラ (場所, 見る所, レンズ, しぼり), 寄る割合, 静止画の時の長さ)
SCN = {"kiku": (v_kiku, CK, .03, 3.06), "zen": (v_zen, (V3((0, -5.3, 9.3)), V3((0, 4.05, .75)), 60, 11), .04, 3.3), "tanomu": (v_tanomu, CK, .03, 3.75), "nyu": (v_nyu, CS, .04, 3.03), "ss_tie": (v_tie, (V3((0, 5.60, 2.60)), V3((0, 11.3, 1.13)), 55.4, 9), .05, 2.73),
       "keisan": (v_keisan, (V3((-1.72, 8.44, 1.24)), V3((.10, 8.50, .97)), 50, 7), .05, 2.27), "awateru": (v_awateru, CK, .03, 2.66), "ss_same": (v_same, (PCC + PCN * .50, PCC, 52, 8), .05, 3.88), "qr": (v_qr, CS, .04, 2.95), "mina": (v_mina, CK, .03, 2.86),
       "uteru": (v_uteru, (V3((.12, 4.05, 2.15)), V3((0, 11.3, 1.16)), 72, 7), .05, 2.31), "ap_end": (v_end, (V3((0, 3.95, 1.95)), V3((0, 11.3, 1.95)), 62, 9), .02, 7.0)}
def seqs(nm, u, d):
    """(スクリーンの絵, パソコンの絵)。前の場面の終わりの絵から始める"""
    e = ("ss_err", "ss_er2")[int(u / .55) % 2]; q = lambda a, b: f"ss_in{max(0, min(5, int((u - a) / (b - a) * 6)))}"
    if nm == "kiku": return e, e
    if nm == "zen": return "ss_ttl0", None
    if nm == "tanomu": return ("ss_ttl0" if u < .95 else "ss_ttl1" if u < d * .68 else "ss_in0"), "ss_in0"
    if nm == "nyu": return q(.05, d * .58), None
    if nm == "ss_tie": return (x := "ss_in5" if u < d * .30 else "ss_tie"), x
    if nm == "keisan": return "ss_tie", "ss_tie"
    if nm == "awateru": x = "ss_tie" if u < d * .34 else e; return x, x
    if nm == "ss_same": x = "ss_sm0" if u < .55 else "ss_sm1" if u < 1.05 else "ss_sm2" if u < d * .43 else "ss_same"; return x, x
    if nm == "qr": return ("ss_same" if u < d * .22 else "mj_qr"), None
    return "mj_rank", None
w = bpy.data.worlds.new("ow"); sc.world = w; w.use_nodes = True; bg_ = w.node_tree.nodes["Background"]; bg_.inputs[0].default_value = hexc("#BFE2F5"); bg_.inputs[1].default_value = 1.15
sun = bpy.data.lights.new("of_sun", "SUN"); sun.energy = 2.2; sun.color = hexc("#FFF4E2")[:3]; sun.angle = .05; so = bpy.data.objects.new("of_sun", sun); add(so); so.rotation_euler = (math.radians(52), 0, math.radians(-62))
KEYL = bpy.data.lights.new("keyl", "AREA"); KEYL.size = 2.2; KEYL.energy = 60; KEYL.color = hexc("#FFF6EA")[:3]; ko = bpy.data.objects.new("keyl", KEYL); add(ko); ko.rotation_euler = (math.radians(58), 0, math.radians(-8)); ko.visible_camera = False
cam_data = bpy.data.cameras.new("ocam"); cam_data.sensor_fit = "HORIZONTAL"; cam_data.sensor_width = 36; cam_data.clip_end = 300; cam_data.clip_start = .02; cam_data.dof.use_dof = True; cam = bpy.data.objects.new("ocam", cam_data); add(cam); sc.camera = cam
RW, RH_ = [int(x) for x in arg("--size", "540x960").split("x")]; r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
sc.cycles.max_bounces = 6; r_.resolution_x, r_.resolution_y = RW, RH_; r_.resolution_percentage = 100; r_.image_settings.file_format = "PNG"; r_.use_persistent_data = True
post(bloom=.35, threshold=1.3, disp=.003); r_.use_motion_blur = False; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .05
KF = bpy.data.objects["kf"]; CONF = [(o, tuple(o.location), tuple(o.rotation_euler)) for o in PROPS["ap_end"] if o.name.startswith("cf")]; QP = {i: bpy.data.objects[f"hp{i}{(.10, -.50, 1.30)}"] for i in (5, 12)}; NOW = [""]
def pose(nm, u, d):
    """場面 nm の、頭から u 秒の世界にする（カメラも）"""
    NOW[0] = nm; go, (loc, tgt, lens, fs), push_, _ = SCN[nm]; k = u / d; k = .5 * k + .5 * ease(k); sk, pk = seqs(nm, u, d); SCREEN.data.materials[0] = SMT[sk]
    if pk: PCS.data.materials[0] = SMT[pk]
    for t in (6, 7, 8, 9):
        vis(SETOBJ[t], True); vis([TBL[t]] + list(TBL[t].children_recursive), True); TBL[t].location = TC[t]; SETOBJ[t][0].location = TC[t]
        for q in range(4): CHR[t, q][0].location = TC[t]
    for r2, pr, i, t, q in CL: r2.location.z = -SIT_DROP
    for L in PROPS.values(): vis(L, False)
    vis(PROPS.get(nm, []), True); vis(ROOM, True); vis(CEIL, nm != "zen"); vis(FRONT, nm != "zen"); bpy.data.objects["banner"].location = (0, Y1 - .16, 2.915); vis(BAN, True); vis(WB, True); vis(STOOL, nm in ("kiku", "tanomu", "ss_tie", "keisan", "ss_same", "awateru")); vis(GLOOM, False); vis(ODO, False); vis(HIGE, True); vis(BADGE, False)
    for L in CHR.values(): vis(L, True)
    for q in PEOPLE.values(): q["root"].scale = (1, 1, 1)
    for i in range(16): vis(HACHI[i], i != 4)
    desk_home(); stool.location = SD + V3((0, .56, 0)); go(u, d); sync(); loc = V3(loc).lerp(V3(tgt), push_ * k); ko.location = V3((-.8, min(loc[1], 6.2), 2.75)) if nm != "keisan" else V3((-2.0, 7.0, 2.5))
    cam.location = loc; cam.rotation_euler = (V3(tgt) - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = lens * WIDE; cam_data.shift_x = cam_data.shift_y = 0; cam_data.dof.focus_distance = (V3(tgt) - loc).length if nm in ("ss_same", "keisan", "zen") else 4.6; cam_data.dof.aperture_fstop = fs; bpy.context.view_layer.update(); return nm
def heads():
    o = {}
    for i in range(16):
        v = _wc(sc, cam, PEOPLE[NM[i]]["body"]["head"].matrix_world.translation + V3((0, 0, .30)))
        if v.z > 0 and 0 < v.x < 1 and 0 < v.y < 1: o[{0: "N", 1: "P", 2: "C", 3: "D", 4: "K", 9: "B"}.get(i, f"c{i}")] = [round(v.x, 3), round(1 - v.y, 3)]
    for k, q, on in (("scr", SCREEN, NOW[0] not in ("keisan", "ss_same", "zen", "ap_end")), ("pc", PCS, NOW[0] in ("keisan", "ss_same"))):      # スクリーンとパソコンの画面の4すみ（左下・右下・右上・左上）と、映している絵の名前。小さい絵で書き出しても字が読めるように、shokuba_clip.py が、もとの絵を重ねる
        if on: o["_" + k] = [next(n for n, m in SMT.items() if m == q.data.materials[0]), [[round(p.x, 5), round(1 - p.y, 5)] for p in (_wc(sc, cam, q.matrix_world @ v.co) for v in q.data.vertices)]]
    o["_ph"] = sumaho_quads(sc, cam); return o
# ================= 書き出し（--timeline <daihon.py --timeline の出力>。無ければ場面ごとの静止画） =================
from framefit import Fit, rect_of
def clone_people():
    """写しの24人も、頭と手の場所が分かる形にする（端で切れていないかを数えるため）"""
    o = {}
    for n, (r, pr, i, t, s) in enumerate(CL): m = dict(pr); b = PEOPLE[NM[i]]["body"]; o[f"w{n}"] = {"root": r, "body": {"head": m[b["head"]], **{S__: {"hand": m[b[S__]["hand"]], "shd": m[b[S__]["shd"]]} for S__ in "RL"}}}
    return o
TLN = [s for s in json.load(open(arg("--timeline", ""), encoding="utf-8")) if s["key"] in SCN] if arg("--timeline", "") else []
if not TLN:
    t_ = 0.0
    for k, v in SCN.items(): TLN.append(dict(key=k, t=[t_, t_ + v[3]])); t_ += v[3]
def pose_t(t): s = next((s for s in TLN if s["t"][0] <= t < s["t"][1]), TLN[-1]); return pose(s["key"], t - s["t"][0], s["t"][1] - s["t"][0])
from onaji import Modosu; MD = Modosu(PEOPLE, (), globals()); pose_t = MD.wrap(pose_t)      # どの順に描いても、同じ秒は同じ絵にする（毎コマ、始めの形に戻してから作る。onaji.py）
FIT = Fit(sc, cam, {**PEOPLE, **clone_people()}, texts={"スクリーン": rect_of(SCREEN, on=lambda: NOW[0] not in ("keisan", "ss_same", "ap_end")), "横断幕": rect_of(bpy.data.objects["bnt"], on=lambda: NOW[0] not in ("keisan", "ss_same", "ap_end", "zen")), "パソコン": rect_of(PCS, on=lambda: NOW[0] in ("keisan", "ss_same")), "賞品の札": rect_of(bpy.data.objects["kf1"], on=lambda: NOW[0] == "ap_end"), "新人のスマホ": rect_of(bpy.data.objects[f"hp0{(0, -.530, 1.135)}b"], on=lambda: NOW[0] == "mina")})
FITO = {"ap_end": dict(must=("c0", "c1", "c2", "c3", "c5", "c6", "c7", "c8"), top=.432), "keisan": dict(must=("c0",)), "ss_same": dict(must=()), "mina": dict(must=("c0", "c1", "c3", "c5", "c8")), "kiku": dict(must=("c0", "c1", "c3", "c5", "c12"))}
FIT.plan([(s["key"], *s["t"]) for s in TLN], pose_t, OUT, FITO, at=(.34, .50, .66, .82, .97), part=arg("--fit_only", ""))
if arg("--fit_only", ""): sys.exit(0)
def write(fp, t):
    t0 = time.time(); nm = pose_t(t); FIT.apply(t); bodies_check(PEOPLE); json.dump({**heads(), "_cut": FIT.cut()}, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", os.path.basename(fp)[:-4], nm, round(time.time() - t0), flush=True)
sel = arg("--frames", ""); TNEW, OLDT = TLN, lambda t: t
if arg("--timeline", ""):      # コマの番号は、テンポを詰めたあとの時刻（daihon.retime）。動きは、前の時刻のものを描く
    import daihon; WPT, TA_ = daihon.retime("shokuba", json.load(open(arg("--timeline", ""), encoding="utf-8"))); TNEW = [s for s in TA_ if s["key"] in SCN]; OLDT = lambda t: WPT.old(t) + 1e-6
T = lambda k, u=.5: next(int((s["t"][0] + (s["t"][1] - s["t"][0]) * u) * FPS) for s in TNEW if s["key"] == k)
if arg("--timeline", ""):
    F_ = [f for f in range(int(TA_[-1]["t"][1] * FPS)) if any(s["t"][0] <= f / FPS < s["t"][1] for s in TNEW)]; todo = eval(sel, {"range": range, "NF": F_[-1] + 1, "T": T, "F": F_}) if sel else F_
    import koma; koma.hon(arg, OUT, FPS, todo, lambda t: (pose_t(t), FIT.apply(t))[0], lambda: {**heads(), "_cut": FIT.cut()}, lambda: bodies_check(PEOPLE), T=[OLDT(f / FPS) for f in todo])      # --onaji・--yure（描く前の確かめ）は、ここで終わる
    for f in todo:
        fp = os.path.join(OUT, f"f{f:04d}.png")
        if any(s["t"][0] <= f / FPS < s["t"][1] for s in TNEW) and not os.path.exists(fp): write(fp, OLDT(f / FPS))
else:
    for nm in (sel or ",".join(SCN)).split(","): a, b = next(s["t"] for s in TLN if s["key"] == nm); write(os.path.join(OUT, nm + ".png"), a + (b - a) * .72)
print("DONE", flush=True)

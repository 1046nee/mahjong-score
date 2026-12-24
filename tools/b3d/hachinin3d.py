# -*- coding: utf-8 -*-
"""「8人集まったら」（2026-12-22 ユーザーの案。docs/video-sokode.md の3）。scene.py --scene hachinin。台本は hachinin_voice.py。
絵: 雪の夜の実家 → 居間のこたつ2つ。こたつにしたのは、冬の実家らしいのと、ふとんで足がかくれるので雀荘の「座る」がそのまま使えるため。
牌・人・座り方は jansou3d.py の関数だけを借りる（店と機械は組まない）。床の高さ FL を上げて、卓の高さ TOP（.76）をこたつの高さに見せる。
  PH_CACHE=… CZ_FONT=… CZ_FUDE=<YujiSyuku.ttf> <bpy> scene.py --scene hachinin --tex … --voice2 voice.json --sheet_png sheet.png --size 540x960 --samples 16 --fps 30 --frames … --out …
"""
import ast, re, time
import numpy as np
from mathutils import Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jansou_sim as JS
from hachinin_voice import ROUNDS, TEAMS
from safe import WIDE
from ending import gap
HERE = os.path.dirname(os.path.abspath(__file__))
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
def borrow(fn, names):
    """ほかの場面のファイルから、名前を挙げた関数だけを読む（組み立ては動かさない）"""
    src = open(os.path.join(HERE, fn), encoding="utf-8").read(); tr = ast.parse(src); tr.body = [n for n in tr.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert len(tr.body) == len(names), (fn, names); exec(compile(tr, fn, "exec"), globals())
exec(compile(open(os.path.join(HERE, "towns3d.py"), encoding="utf-8").read(), "towns3d.py", "exec")); kit(); exec(compile(open(os.path.join(HERE, "sumaho3d.py"), encoding="utf-8").read(), "sumaho3d.py", "exec"))
borrow("jansou3d.py", ["text3d", "ease", "sg", "Rz", "cyl_p", "deck_mesh", "wall_slot", "walls", "play", "static_tiles", "P_", "TB", "sit", "legs_pose", "place_body"]); borrow("nenrei_rooms.py", ["tatami", "shoji"])
V3 = Vector; FONT = os.environ.get("CZ_FONT", ""); TW, TL, TT = JS.TW, JS.TL, JS.TT; TOP = JS.TOP; WY = .262; HALF = 17 * TW / 2; Q180 = Quaternion((1, 0, 0), math.pi)
DECK = [f"{s}{n}" for s in "mps" for n in range(1, 10) for _ in range(4)] + [f"z{n}" for n in range(1, 8) for _ in range(4)]
BK_A = mat("bk_A", "#1C8A5F", .3); BK_B = mat("bk_B", "#F0A21C", .3); _TM = {}; PLAY = play()
LEAN = 1.5      # こたつに座る人は、背すじを伸ばす（乗り出すと、顔がこたつの上に来る。2026-12-22 ユーザーの指定）
FL = .40; RY = 1.32      # 床の高さ・こたつの中心（手前 -RY／奥 +RY）
TC = [V3((0, -RY, 0)), V3((0, RY, 0))]; RXH, Y0, Y1, CH = 2.10, -4.7, 3.05, FL + 2.75
WD = pmat("h_wd", "#6E4A2E", .5, .25, 10, .3, dark="#4A2E1A"); WDD = pmat("h_wdd", "#4A2E1C", .5, .25, 10, .3, dark="#2E1B10"); FELT = pmat("h_felt", "#0F6B4E", .95, .06, 40, .05); STEEL = pmat("mc_steel", "#AEB6BD", .28, .12, 12, 0, metal=.9)

# ================= 居間 =================
INN = []; CEIL = []; KOT = [[], []]
def rec(f, L):
    a = set(bpy.data.objects); f(); L.extend(o for o in bpy.data.objects if o not in a)
def futon(name, C, col, col2):
    """こたつぶとん: 天板のふちから床へ、波うって広がる布"""
    V, F = [], []; N = 96; prof = [(.47, TOP - .035), (.52, TOP - .040), (.565, TOP - .10), (.60, FL + .235), (.68, FL + .215), (.78, FL + .150), (.90, FL + .045), (.96, FL + .030), (.975, FL + .004)]
    for j, (r, z) in enumerate(prof):
        for a in range(N):
            t = math.tau * a / N; c, s = math.cos(t), math.sin(t); p = 5.0; k = r / (abs(c) ** p + abs(s) ** p) ** (1 / p); w = .018 * max(0, j - 1) / 6 * math.sin(a * .79 + j * .4) + .010 * max(0, j - 1) / 6 * math.sin(a * 2.1)
            V.append((k * c * (1 + w), k * s * (1 + w), z + (.010 * math.sin(a * 1.1 + j) if 2 < j < 7 else 0)))
    for j in range(len(prof) - 1):
        for a in range(N): b = (a + 1) % N; F.append((j * N + a, (j + 1) * N + a, (j + 1) * N + b, j * N + b))
    m = bpy.data.materials.new(name + "m"); m.use_nodes = True; nt, bs = _nodes(m); g = nt.nodes.new("ShaderNodeTexCoord"); ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 9; ck.inputs["Color1"].default_value = hexc(col); ck.inputs["Color2"].default_value = hexc(col2)
    nt.links.new(g.outputs["Object"], ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .95
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m)
    for q in me.polygons: q.use_smooth = True
    o = bpy.data.objects.new(name, me); add(o); o.location = C; sb = o.modifiers.new("s", "SUBSURF"); sb.levels = sb.render_levels = 1
def kotatsu(k):
    C = TC[k]; futon(f"fut{k}", C, *(("#B5483C", "#D9A06A") if k == 0 else ("#2F5D8A", "#8FB0C8"))); bbox(f"ktop{k}", (1.02, 1.02, .035), C + V3((0, 0, TOP - .024)), WD, r=.03); bbox(f"kmat{k}", (.80, .80, .006), C + V3((0, 0, TOP - .003)), FELT, r=.01)
    for s in range(4): bbox(f"kmr{k}{s}", (.82, .014, .012), C + Rz(s) @ V3((0, -.40, TOP)), WDD, (0, 0, s * math.pi / 2), r=.1)
    static_tiles("K" + str(k), C, (BK_A, BK_B)[k], 31 + k)
    for s in range(4):
        for j, c in enumerate(("#F2F0E8", "#D9483B", "#2E64B0")): cyl_p(f"stk{k}{s}{j}", .0022, .062, C + Rz(s) @ V3((.20 + j * .012, -.375, TOP + .003)), pmat("stk" + c, c, .4, .03), None, (math.radians(90), 0, s * math.pi / 2))
def mikan(name, p, n=7):
    cyl_p(name + "b", .10, .035, V3(p) + V3((0, 0, .018)), WDD); MK = pmat("mikan", "#F08A1C", .5, .08, 60, .12)
    for i in range(n): a = i * math.tau / 5; r = .052 if i < 5 else .02; fsphere(f"{name}{i}", .034, V3(p) + V3((math.cos(a) * r, math.sin(a) * r, .055 if i < 5 else .10)), MK, (1, 1, .85)); fsphere(f"{name}l{i}", .006, V3(p) + V3((math.cos(a) * r, math.sin(a) * r, .084 if i < 5 else .129)), M_LEAF)
def tray(name, p):
    bbox(name, (.40, .28, .018), V3(p) + V3((0, 0, .01)), WDD, r=.08); mikan(name + "m", V3(p) + V3((-.08, .02, .02)))
    for j in range(2): cyl_p(f"{name}y{j}", .028, .06, V3(p) + V3((.09, -.06 + j * .11, .05)), pmat("yunomi", "#3F6F7F", .4, .1), None); cyl_p(f"{name}t{j}", .024, .004, V3(p) + V3((.09, -.06 + j * .11, .080)), pmat("ocha", "#8FA03C", .1, .02), None)
def fit(o, w):
    """字の幅（1字なら大きさ）を w（m）に合わせる"""
    fu = os.environ.get("CZ_FUDE", "")      # 筆の書体（Yuji Syuku・OFL）。太いゴシックは「駅」「賀」の細かい所が Blender でつぶれる
    if fu: o.data.font = bpy.data.fonts.load(fu, check_existing=True)
    k = o.data.extrude; o.data.size = 4; o.data.resolution_u = 4; bpy.context.view_layer.update(); z = w / max(o.dimensions[:2]); o.scale = (z, z, z); o.data.extrude = k / z; return o      # 小さい字のまま作ると、漢字の中の四角がつぶれる
def flat(name, pts, t, loc, m, rot=(0, 0, 0)):
    """輪郭（x, z）を厚み t の板にする。正面は -y"""
    n = len(pts); me = bpy.data.meshes.new(name); me.from_pydata([(x, y, z) for y in (-t / 2, t / 2) for x, z in pts], [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); me.materials.append(m); o = bpy.data.objects.new(name, me); add(o); o.location = loc; o.rotation_euler = rot; return o
def oshogatsu():
    """正月の物（2026-12-22 ユーザーの指定）: 羽子板と羽根・凧・だるま・こま・もち花・しめ飾り"""
    red, wht, gold, navy, ki = pmat("n_red", "#C8322B", .5, .05), pmat("n_wht", "#F7F3E8", .6, .03), pmat("n_gold", "#D9B04A", .35, .05, metal=.6), pmat("n_navy", "#27407E", .5, .05), pmat("n_ki", "#E2BE8A", .6, .1, 12, .1); sumi = pmat("sumi", "#1C1A18", .7)
    B = [(-.035, 0), (.035, 0), (.038, .22), (.095, .32), (.125, .66), (-.125, .66), (-.095, .32), (-.038, .22)]
    for j, (x, c, a) in enumerate(((.90, red, .10), (1.13, navy, -.08))):      # 羽子板2枚（床の間の壁に立てかける）
        p = V3((x, Y1 - .16, FL + .125)); rt = (-.16, a, 0); flat(f"hago{j}", B, .022, p, ki, rt); M_ = flat(f"hagoc{j}", [(u * .86, .345 + (v - .32) * .86) for u, v in B[3:7]], .026, p, c, rt); q = M_.rotation_euler.to_matrix()
        for k in range(5): e = k * math.tau / 5; fsphere(f"hagf{j}{k}", .030, p + q @ V3((math.cos(e) * .036, -.018, .50 + math.sin(e) * .036)), wht if j == 0 else red, (1, .35, 1))
        fsphere(f"hagg{j}", .018, p + q @ V3((0, -.026, .50)), gold, (1, .5, 1))
    for j in range(4): e = j * math.tau / 4; fsphere(f"hane{j}", .034, V3((.70 + math.cos(e) * .028, Y1 - .52 + math.sin(e) * .028, FL + .185)), (red, wht, gold, wht)[j], (.55, .55, 1.3))      # 羽根
    fsphere("hanek", .020, V3((.70, Y1 - .52, FL + .14)), sumi)
    K = V3((-1.10, Y1 - .06, FL + 1.56)); bbox("tako", (.62, .012, .72), K, wht, (0, .10, 0), r=.02)      # 凧（テレビの上の壁）
    for sx in (-1, 1): bbox(f"takos{sx}", (.075, .014, .72), K + Matrix.Rotation(.10, 3, "Y") @ V3((sx * .272, -.003, 0)), red if sx < 0 else navy, (0, .10, 0), r=.02)
    t_ = fit(text3d("takot", "寿", K + V3((0, -.012, 0)), .42, red, ext=.003), .42); t_.rotation_euler = (math.radians(90), .10, 0)
    for sx in (-1, 1): curve_line(f"takoa{sx}", [K + V3((sx * (.20 + .02 * k) + .03 * math.sin(k * 1.3), -.02, -.36 - .055 * k)) for k in range(6)], .012, wht if sx < 0 else red)
    D = V3((-.50, Y1 - .34, FL + .38)); fsphere("daruma", .115, D + V3((0, 0, .105)), red, (1, .95, 1)); fsphere("darumaf", .078, D + V3((0, -.055, .125)), wht, (1, .75, .85))      # だるま
    for sx in (-1, 1): fsphere(f"darume{sx}", .015, D + V3((sx * .030, -.113, .140)), sumi, (1, .4, 1)); bbox(f"darumb{sx}", (.045, .008, .012), D + V3((sx * .034, -.110, .168)), sumi, (0, sx * .35, 0), r=.4)
    for j, (x, y, c) in enumerate(((-1.72, Y1 - .34, navy), (-1.72, Y1 - .20, red))):      # こま（テレビ台の端）
        p = V3((x, y, FL + .40)); cyl_p(f"koma{j}", .062, .030, p + V3((0, 0, .035)), c); cyl_p(f"komaw{j}", .042, .032, p + V3((0, 0, .035)), wht); cyl_p(f"komar{j}", .022, .034, p + V3((0, 0, .035)), gold); cyl_p(f"komas{j}", .006, .11, p + V3((0, 0, .055)), ki)
    v = V3((1.92, Y1 - .34, FL + .12)); cyl_p("mbv", .055, .24, v + V3((0, 0, .12)), navy); rs = random.Random(12)      # もち花（紅白の玉の枝）
    for j in range(6):
        a = (-.62, -.38, -.15, .02, -.50, -.25)[j]; L = .95 + .16 * (j % 3); P_t = [v + V3((math.sin(a) * L * k * (1 + .5 * k), -.10 * k * (j % 2), .22 + L * k * (1 - .28 * k * k))) for k in [q / 8 for q in range(9)]]; curve_line(f"mb{j}", P_t, .006, M_TRUNK)
        for k in range(2, 9): fsphere(f"mbb{j}{k}", .024, P_t[k] + V3((rs.uniform(-.02, .02), rs.uniform(-.02, .02), 0)), (wht, pmat("n_pink", "#EE8E9B", .6, .03))[(j + k) % 2])
    S_ = V3((.55, Y1 - .10, FL + 1.80)); curve_line("simk", [S_ + V3((math.cos(e) * .125, 0, math.sin(e) * .125)) for e in [q * math.tau / 18 for q in range(19)]], .028, pmat("wara", "#C9A85A", .9, .2, 60, .4)); fsphere("simd", .042, S_ + V3((0, -.035, .125)), pmat("mikan", "#F08A1C", .5), (1, 1, .85))      # しめ飾り（柱）
    for sx in (-1, 1): bbox(f"sims{sx}", (.05, .006, .17), S_ + V3((sx * .045, -.03, -.22)), wht, (0, sx * .16, 0), r=.02); fsphere(f"siml{sx}", .04, S_ + V3((sx * .06, -.03, .10)), M_LEAF, (1.4, .4, .5))
def koro(name, p, a=0.0, rx=0.0):
    """部屋に置く物の土台（場所と向き）。部品はこれを親にして、正面を -y で組む"""
    e = bpy.data.objects.new(name, None); add(e); e.location = V3(p); e.rotation_euler = (rx, 0, a); return e
def nui(name, p, a, col, col2, k=1.0, ear="kuma"):
    """ぬいぐるみ（すわった形）。ear: kuma＝丸い耳／usagi＝長い耳"""
    e = koro(name, p, a); e.scale = (k, k, k); m, m2, bk = pmat("nui" + col, col, .95, .08, 60, .25), pmat("nui" + col2, col2, .95, .05, 60, .2), pmat("sumi", "#1C1A18", .4)
    fsphere(name + "b", .13, V3((0, 0, .13)), m, (1, .9, 1.05), e); fsphere(name + "t", .085, V3((0, -.055, .125)), m2, (1, .8, 1.05), e); fsphere(name + "h", .125, V3((0, -.01, .335)), m, (1.08, .95, .95), e); fsphere(name + "mz", .050, V3((0, -.115, .305)), m2, (1.15, .8, .85), e); fsphere(name + "n", .015, V3((0, -.157, .318)), bk, (1.3, .7, .9), e)
    for s in (-1, 1):
        fsphere(f"{name}e{s}", .014, V3((s * .046, -.118, .352)), bk, (1, .7, 1.1), e); fsphere(f"{name}l{s}", .058, V3((s * .095, -.13, .055)), m, (1, 1.35, 1), e); fsphere(f"{name}f{s}", .036, V3((s * .095, -.200, .060)), m2, (1, .35, 1), e); fsphere(f"{name}a{s}", .045, V3((s * .135, -.06, .175)), m, (.9, 1.1, 1.6), e)
        if ear == "kuma": fsphere(f"{name}r{s}", .046, V3((s * .092, 0, .435)), m, (1, .6, 1), e); fsphere(f"{name}i{s}", .028, V3((s * .092, -.022, .435)), m2, (1, .4, 1), e)
        else: fsphere(f"{name}r{s}", .040, V3((s * .052, .01, .53)), m, (1, .55, 2.9), e); fsphere(f"{name}i{s}", .022, V3((s * .052, -.012, .53)), m2, (1, .4, 3.8), e)
    return e
def hon(name, p, cols, a=0.0):
    """本を平らに積む"""
    r = random.Random(len(name) + len(cols)); z = 0
    for j, c in enumerate(cols):
        h = r.uniform(.022, .036); w, d = r.uniform(.15, .17), r.uniform(.21, .23); e = koro(f"{name}{j}", V3(p) + V3((r.uniform(-.012, .012), r.uniform(-.012, .012), z)), a + r.uniform(-.22, .22)); mc = pmat("hon" + c, c, .5, .04)
        bbox(f"{name}p{j}", (w - .010, d - .010, h - .008), V3((.003, 0, h / 2)), pmat("hon_p", "#F3EEDF", .9, .05), parent=e, r=.02); [bbox(f"{name}c{j}{s}", (w, d, .004), V3((0, 0, h / 2 + s * (h / 2 - .002))), mc, parent=e, r=.02) for s in (-1, 1)]; bbox(f"{name}s{j}", (.005, d, h), V3((-w / 2, 0, h / 2)), mc, parent=e, r=.1); z += h
def fuku(name, p, a, col, col2=None):
    """たたんだ服（まん中にえり）"""
    e = koro(name, p, a); m = pmat("fuku" + col, col, .95, .08, 40, .15); bbox(name + "1", (.30, .34, .045), V3((0, 0, .0225)), m, parent=e, r=.35); bbox(name + "2", (.275, .16, .022), V3((0, -.07, .048)), m, parent=e, r=.4); [bbox(f"{name}k{s}", (.075, .035, .016), V3((s * .035, .135, .050)), pmat("fuku" + (col2 or col), col2 or col, .95, .05), (0, 0, s * .5), parent=e, r=.3) for s in (-1, 1)]
def oki_tomo():
    """友人の集まりの部屋に置く物（2026-12-22 ユーザーの指定）: ぬいぐるみ・洋服・本"""
    X = -RXH + .20; e = koro("tana", (X, 1.95, FL), math.pi / 2)      # 左の壁の、低い本棚（正面を部屋の側へ）
    for z in (.012, .30, .60): bbox(f"tana{z}", (1.0, .28, .024), V3((0, 0, z)), WD, parent=e, r=.05)
    for x in (-.49, 0, .49): bbox(f"tanav{x}", (.024, .28, .60), V3((x, 0, .30)), WD, parent=e, r=.05)
    bbox("tanab", (1.0, .012, .60), V3((0, .135, .30)), WDD, parent=e, r=.01); rs = random.Random(6); C = ("#C8322B", "#2F62C0", "#F2C230", "#3FA08A", "#F4EFE4", "#8A5AA8", "#E8792B", "#27407E")
    for z in (.024, .312):
        for x0 in (-.47, .02):
            x = x0; q = 0
            while x < x0 + .39: w = rs.uniform(.024, .042); h = rs.uniform(.19, .245); c = C[rs.randrange(8)]; bbox(f"tb{z}{x0}{q}", (w - .003, .17, h), V3((x + w / 2, -.03, z + h / 2)), pmat("hon" + c, c, .5, .04), (0, rs.uniform(-.03, .03), 0), parent=e, r=.06); bbox(f"tbl{z}{x0}{q}", (w - .010, .004, h * .18), V3((x + w / 2, -.116, z + h * .70)), pmat("hon_p", "#F3EEDF", .9, .05), parent=e, r=.05); x += w; q += 1
    nui("nu1", (X + .02, 2.18, FL + .612), 1.35, "#F2B8C2", "#FFF3EE", .62, "usagi"); nui("nu2", (X, 1.72, FL + .612), 1.8, "#F4EFE4", "#E8B48A", .60)
    nui("nu0", (.27, Y1 - .30, FL), .12, "#B9783F", "#EBCFA0", 1.15); nui("nu3", (X + .06, -.72, FL), 1.15, "#8FB8DE", "#F7F3E8", 1.1, "usagi"); hon("ho3", (-.10, Y1 - .28, FL), ("#C8322B", "#F4EFE4", "#27407E", "#F2C230", "#8A5AA8"), .1); hon("ho1", (X + .06, .62, FL), ("#2F62C0", "#C8322B", "#F2C230", "#F4EFE4", "#3FA08A"), .2); hon("ho2", (X + .24, -2.35, FL), ("#E8792B", "#27407E", "#F4EFE4"), -.4)
    o = koro("hiraki", (-1.30, -3.05, FL), .5); [bbox(f"hik{s}", (.150, .21, .012), V3((s * .074, 0, .014)), pmat("hon_p", "#F3EEDF", .9, .05), (0, -s * .10, 0), parent=o, r=.1) for s in (-1, 1)]; [bbox(f"hig{s}{q}", (.110, .010 if q % 3 else .045, .002), V3((s * .076, .075 - q * .032, .0215)), pmat("sumi2", "#6A6660", .8), (0, -s * .10, 0), parent=o, r=.1) for s in (-1, 1) for q in range(5)]      # 読みかけの本
    fuku("fu1", (X + .08, -1.62, FL), 1.4, "#3FA08A", "#F4EFE4"); fuku("fu2", (X + .09, -1.61, FL + .062), 1.5, "#F2C230"); fuku("fu3", (X + .08, -1.62, FL + .124), 1.35, "#D9728A", "#F4EFE4")
    H = koro("uwagi", (.12, Y1 - .07, FL + 1.93)); JK = pmat("jk", "#C9542E", .9, .08, 40, .2); IN_ = pmat("jki", "#F4EFE4", .95, .06, 50, .2)      # 奥の壁にかけた上着
    curve_line("uwh", [H.location + V3((.020 * math.sin(q * .55), 0, .028 * math.cos(q * .55))) for q in range(9)] + [H.location + V3((0, 0, -.06))], .005, STEEL); b = flat("uw1", [(-.15, -.62), (.15, -.62), (.165, -.20), (.18, -.115), (.06, -.055), (-.06, -.055), (-.18, -.115), (-.165, -.20)], .05, H.location, JK); [bbox(f"uwa{s}", (.075, .055, .46), H.location + V3((s * .205, 0, -.34)), JK, (0, -s * .13, 0), r=.3) for s in (-1, 1)]
    bbox("uwz", (.010, .056, .54), H.location + V3((0, -.002, -.34)), IN_, r=.1); fsphere("uwf", .085, H.location + V3((0, -.012, -.085)), IN_, (1.15, .45, .55)); [bbox(f"uwp{s}", (.075, .058, .012), H.location + V3((s * .085, -.001, -.44)), IN_, (0, s * .25, 0), r=.2) for s in (-1, 1)]
def randoseru(name, p, a, col, col2):
    """ランドセル（立てて置いた形）。黄色い帽子や鈴は場面で足す"""
    e = koro(name, p, a); m, m2, g = pmat("rd" + col, col, .32, .05), pmat("rd" + col2, col2, .35, .05), pmat("n_gold", "#D9B04A", .35, .05, metal=.6)
    bbox(name + "b", (.27, .17, .33), V3((0, 0, .165)), m, parent=e, r=.18); bbox(name + "f", (.262, .022, .285), V3((0, -.092, .185)), m, parent=e, r=.3); bbox(name + "t", (.262, .19, .024), V3((0, -.004, .335)), m, parent=e, r=.4); bbox(name + "e", (.225, .010, .006), V3((0, -.104, .062)), m2, parent=e, r=.2)
    for s in (-1, 1): bbox(f"{name}h{s}", (.006, .010, .24), V3((s * .112, -.104, .185)), m2, parent=e, r=.2); bbox(f"{name}s{s}", (.045, .020, .27), V3((s * .075, .098, .17)), m2, parent=e, r=.3); fsphere(f"{name}g{s}", .009, V3((s * .10, -.106, .085)), g, (1, .6, 1), e)
    bbox(name + "k", (.034, .012, .040), V3((0, -.104, .040)), g, parent=e, r=.2); bbox(name + "o", (.075, .016, .012), V3((0, .070, .358)), m2, parent=e, r=.3); return e
def ball(name, p, r=.115):
    """サッカーボール: 白い玉に、黒い五角形12枚"""
    e = koro(name, p, .4, .5); fsphere(name + "w", r, V3((0, 0, 0)), pmat("sbw", "#F7F6F2", .4, .03), (1, 1, 1), e); g = (1 + 5 ** .5) / 2; bk = pmat("sbk", "#1E1F22", .4, .03)
    for q, v in enumerate([V3(c) for a_ in (-1, 1) for b_ in (-g, g) for c in ((0, a_, b_), (a_, b_, 0), (b_, 0, a_))]):
        n = v.normalized(); me = bpy.data.meshes.new(f"{name}{q}"); u = n.orthogonal().normalized(); w = n.cross(u); P5 = [(n + (u * math.cos(k * math.tau / 5) + w * math.sin(k * math.tau / 5)) * .36).normalized() * r * 1.006 for k in range(5)]; me.from_pydata([n * r * 1.012] + P5, [], [(0, 1 + k, 1 + (k + 1) % 5) for k in range(5)]); me.materials.append(bk); o = bpy.data.objects.new(f"{name}{q}", me); add(o); o.parent = e
def pet(name, p, col, lab, full=.8):
    """ペットボトル: 透ける胴・中身・ラベル・ふた（どこの商品でもない柄）"""
    V = V3(p); cyl_p(name + "l", .034, .20 * full, V + V3((0, 0, .10 * full + .004)), pmat("pet" + col, col, .12, .02)); cyl_p(name + "b", .0365, .015, V + V3((0, 0, .0075)), pmat("petb", "#DCEBF0", .1, .02)); fsphere(name + "s", .036, V + V3((0, 0, .195)), pmat("petb", "#DCEBF0", .1, .02), (1, 1, 1.0)); cyl_p(name + "n", .013, .035, V + V3((0, 0, .240)), pmat("petb", "#DCEBF0", .1)); cyl_p(name + "c", .016, .018, V + V3((0, 0, .262)), pmat("petc" + lab, lab, .4, .03)); cyl_p(name + "r", .0372, .075, V + V3((0, 0, .115)), pmat("petc" + lab, lab, .4, .03)); cyl_p(name + "q", .0376, .016, V + V3((0, 0, .115)), pmat("n_wht", "#F7F3E8", .6, .03))
def oki_kazoku():
    """家族・親戚の部屋に置く物（2026-12-22 ユーザーの指定）: ランドセル・サッカーボール・ペットボトル"""
    RD, BK, BL = ("#C22A30", "#8E1A20"), ("#23262B", "#4A4F57"), ("#7EB6DE", "#4C86B4")
    randoseru("rd1", (-1.72, -2.62, FL), .45, *RD); randoseru("rd2", (-2.02, -2.42, FL), .30, *BK); randoseru("rd3", (.05, Y1 - .62, FL), -.2, *BL)
    e = koro("boshi", (-1.72, -2.62, FL + .345), .5); fsphere("bos1", .105, V3((0, 0, .0)), pmat("boshi", "#F6CF2E", .85, .06, 50, .1), (1, 1, .72), e); cyl_p("bos2", .155, .010, V3((0, 0, .004)), pmat("boshi", "#F6CF2E", .85), e)      # 黄色い帽子
    ball("sb1", (1.62, -2.72, FL + .115)); ball("sb2", (-2.32, 2.30, FL + .115))
    for j, (x, y, c, l) in enumerate(((1.98, -2.44, "#8A4B1E", "#C8322B"), (2.10, -2.58, "#E58A1F", "#2E8B57"), (1.90, -2.62, "#A9C46A", "#2F62C0"), (0, .16, "#A9C46A", "#2F62C0"), (.02, -.16, "#8A4B1E", "#C8322B"), (-.06, 0, "#E58A1F", "#2E8B57"), (.62, Y1 - .55, "#CFE6EE", "#3FA0D0"))): pet(f"pet{j}", (x, y, FL), c, l, (.85, .6, .75, .5, .8, .35, .9)[j])
def room_in():
    bbox("h_floor", (2 * RXH, Y1 - Y0, .1), V3((0, (Y0 + Y1) / 2, FL - .05)), tatami("rs_tatami"), r=.001); wl = pmat("h_wall", "#D9C9A8", .9, .06, 3, .06)
    CEIL.append(bbox("h_ceil", (2 * RXH, Y1 - Y0, .1), V3((0, (Y0 + Y1) / 2, CH + .05)), pbr("h_ceilm", "brown_planks_05", .6, 1, tint="#D8B48A") if ph_ok() else WD, r=.001))
    bbox("h_wr", (.1, Y1 - Y0, CH - FL), V3((RXH + .05, (Y0 + Y1) / 2, (CH + FL) / 2)), wl, r=.001); bbox("h_wb", (2 * RXH, .1, CH - FL), V3((0, Y1 + .05, (CH + FL) / 2)), wl, r=.001)
    # 左の壁: 障子（外は青い雪明かり）。右奥: 床の間（掛け軸・鏡もち）。奥: テレビと茶だんす
    pm = pmat("h_paper", "#F6F0E2", .9, .02, emit=.55, ecol="#BFD4F2"); bbox("h_shp", (.02, Y1 - Y0, 1.95), V3((-RXH, (Y0 + Y1) / 2, FL + .98)), pm, r=.001); bbox("h_wl", (.1, Y1 - Y0, CH - FL - 1.95), V3((-RXH - .05, (Y0 + Y1) / 2, CH - (CH - FL - 1.95) / 2)), wl, r=.001)
    n = 7; w = (Y1 - Y0) / n
    for i in range(n):
        y = Y0 + w * (i + .5)
        for s_ in (-1, 1): bbox(f"h_sf{i}{s_}", (.035, .035, 1.95), V3((-RXH + .02, y + s_ * (w / 2 - .018), FL + .98)), WD, r=.05)
        for z in (.03, .42, 1.93): bbox(f"h_sz{i}{z}", (.035, w, .045), V3((-RXH + .02, y, FL + z)), WD, r=.05)
        bbox(f"h_sk{i}", (.025, w - .04, .36), V3((-RXH + .015, y, FL + .22)), WD, r=.02)
        for j in range(1, 4): bbox(f"h_sg{i}{j}", (.012, .012, 1.5), V3((-RXH + .02, y - w / 2 + j * w / 4, FL + 1.18)), WD, r=.05)
        for j in range(1, 6): bbox(f"h_sh{i}{j}", (.012, w, .012), V3((-RXH + .02, y, FL + .42 + j * .25)), WD, r=.05)
    for nm, s_, p in (("nl", (.08, Y1 - Y0, .10), (-RXH + .03, (Y0 + Y1) / 2, FL + 2.0)), ("nr", (.05, Y1 - Y0, .10), (RXH - .02, (Y0 + Y1) / 2, FL + 2.0)), ("nb", (2 * RXH, .05, .10), (0, Y1 - .02, FL + 2.0))): bbox("h_" + nm, s_, V3(p), WD, r=.05)
    for x, y in ((-RXH, Y1), (RXH, Y1), (RXH, .9), (.55, Y1)): bbox(f"h_pl{x}{y}", (.11, .11, CH - FL), V3((x, y - .02, (CH + FL) / 2)), WD, r=.05)
    bbox("tk", (1.75, .70, .12), V3((1.45, Y1 - .35, FL + .06)), WDD, r=.03); bbox("tkb", (1.7, .02, 1.85), V3((1.45, Y1 - .01, FL + 1.03)), pmat("tkw", "#7F9A86", .9, .1, 4, .1), r=.001)      # 床の間
    bbox("kj", (.46, .012, 1.30), V3((1.50, Y1 - .04, FL + 1.22)), pmat("kjb", "#8C6B3A", .8, .1), r=.01); bbox("kjp", (.36, .014, 1.0), V3((1.50, Y1 - .047, FL + 1.22)), pmat("kjp", "#F4EFE0", .9, .02), r=.005)
    for j, c in enumerate("謹賀新年"): fit(text3d(f"kjt{j}", c, V3((1.50, Y1 - .058, FL + 1.585 - j * .243)), .225, pmat("sumi", "#1C1A18", .7), ext=.002), .215)
    kp = V3((1.50, Y1 - .36, FL + .12)); bbox("sanbo", (.30, .30, .13), kp + V3((0, 0, .065)), pmat("hinoki", "#E3C08C", .6, .1, 12, .1), r=.05); MO = pmat("mochi", "#FBF8F0", .55, .02)
    fsphere("mochi1", .125, kp + V3((0, 0, .175)), MO, (1, 1, .5)); fsphere("mochi2", .090, kp + V3((0, 0, .265)), MO, (1, 1, .5)); fsphere("dai", .042, kp + V3((0, 0, .335)), pmat("mikan", "#F08A1C", .5), (1, 1, .85)); fsphere("dail", .02, kp + V3((.02, 0, .372)), M_LEAF, (1.6, .7, .3))
    bbox("tvd", (1.5, .42, .38), V3((-1.10, Y1 - .28, FL + .19)), WDD, r=.04); bbox("tv", (1.15, .05, .66), V3((-1.10, Y1 - .26, FL + .76)), M_WIRE, r=.05); bbox("tvs", (1.09, .01, .60), V3((-1.10, Y1 - .290, FL + .76)), glow("tvsc", "#5E86B8", .5), r=.01); bbox("tvf", (.4, .2, .03), V3((-1.10, Y1 - .26, FL + .40)), M_WIRE, r=.1)
    oshogatsu(); tray("trA", (-1.45, .02, FL)); tray("trB", (1.72, -2.05, FL))
    # 手前の右: 荷物（帰省のかばんとおみやげの袋）
    for j, (p, s_, c) in enumerate((((1.72, -2.35, 0), (.42, .30, .40), "#3F6FB5"), ((1.76, -1.90, 0), (.36, .26, .46), "#B5483C"), ((1.38, -2.60, 0), (.24, .14, .30), "#E8D9BC"))): bbox(f"bag{j}", s_, V3(p) + V3((0, 0, FL + s_[2] / 2)), pmat("bag" + c, c, .7, .1, 20, .05), r=.12); curve_line(f"bagh{j}", [V3(p) + V3((x, 0, FL + s_[2] + h)) for x, h in ((-.08, 0), (-.06, .07), (.06, .07), (.08, 0))], .010, M_WIRE)
    for k, C in enumerate(TC):      # 四角い木のかさの電灯
        for s in range(4): bbox(f"ks{k}{s}", (.62, .02, .17), V3((C.x, C.y, FL + 2.18)) + Rz(s) @ V3((0, -.30, 0)), WD, (0, 0, s * math.pi / 2), r=.05); bbox(f"ksp{k}{s}", (.56, .008, .12), V3((C.x, C.y, FL + 2.18)) + Rz(s) @ V3((0, -.285, 0)), glow("ksp", "#FFE2B0", 1.6), (0, 0, s * math.pi / 2), r=.02)
        bbox(f"ksb{k}", (.54, .54, .01), V3((C.x, C.y, FL + 2.12)), glow("ksb", "#FFEBC8", 2.2), r=.02); cyl_p(f"ksc{k}", .008, .5, V3((C.x, C.y, FL + 2.5)), M_WIRE)
        L = bpy.data.lights.new(f"kl{k}", "AREA"); L.size = .7; L.energy = 58; L.color = hexc("#FFE2BC")[:3]; o = bpy.data.objects.new(f"kl{k}", L); add(o); o.location = V3((C.x, C.y, FL + 2.06)); o.visible_camera = False
    for j, (p, e, c) in enumerate((((0, -3.2, FL + 2.3), 30, "#FFE0C0"), ((1.6, 0, FL + 2.3), 22, "#FFDDB8"), ((-1.7, -.2, FL + 1.6), 16, "#A9C4F0"), ((1.45, Y1 - .6, FL + 1.9), 9, "#FFD9A0"))): light(f"hl{j}", V3(p), e, c, .35)
rec(room_in, INN); rec(oki_tomo, INN); INN.remove(bpy.data.objects["h_wr"]); BAGS = [o for o in INN if o.name.startswith("bag")]; [setattr(n.inputs["Mortar Size"], "default_value", .013) for n in bpy.data.materials["rs_tatami"].node_tree.nodes if n.type == "TEX_BRICK"]; [rec(lambda k=k: kotatsu(k), KOT[k]) for k in (0, 1)]

DOOR = (-.35, .95)      # 右の壁の出入り口（y の範囲）。後から来る4人が入ってくる
HALL = []; BIG = []
def hall():
    bpy.data.objects.remove(bpy.data.objects["h_wr"], do_unlink=True); wl = pmat("h_wall", "#D9C9A8"); y0, y1 = DOOR; H = FL + 1.95; X = RXH + .05
    for nm, a, b, z0, z1 in (("a", Y0, y0, FL, CH), ("b", y1, Y1, FL, CH), ("c", y0, y1, H, CH)): bbox("h_wr" + nm, (.1, b - a, z1 - z0), V3((X, (a + b) / 2, (z0 + z1) / 2)), wl, r=.001)
    for y in (y0, y1): bbox(f"h_dp{y}", (.13, .08, 1.95), V3((X, y, FL + .975)), WD, r=.05)
    fu = pmat("fusuma", "#EFE6D2", .9, .03, 3, .03); bbox("h_fus", (.035, 1.18, 1.86), V3((RXH - .03, y1 + .56, FL + .96)), fu, r=.01); bbox("h_fusf", (.03, 1.24, 1.92), V3((RXH - .012, y1 + .56, FL + .96)), WDD, r=.01); fsphere("h_fush", .035, V3((RXH - .05, y1 + .12, FL + .92)), WDD, (.4, 1, 1))
    bbox("h_hf", (2.2, 3.2, .1), V3((RXH + 1.15, .3, FL - .06)), WD, r=.002); bbox("h_hw", (.1, 3.2, 2.8), V3((RXH + 2.0, .3, FL + 1.4)), pmat("h_hwm", "#C9B48C", .9, .06, 3, .05), r=.001); bbox("h_gen", (.02, 1.1, 1.75), V3((RXH + 1.93, .35, FL + .95)), glow("genkan", "#6E8FD0", .8), r=.01)      # 奥に、雪明かりの玄関の引き戸
    for q in range(5): bbox(f"h_gg{q}", (.03, .03, 1.75), V3((RXH + 1.91, -.2 + q * .275, FL + .95)), WDD, r=.05)
    for y in (-1.35, 1.95): bbox(f"h_he{y}", (2.2, .1, 2.8), V3((RXH + 1.15, y, FL + 1.4)), pmat("h_hwm", "#C9B48C"), r=.001)
    bbox("h_hc", (2.2, 3.4, .1), V3((RXH + 1.15, .3, CH - .1)), WD, r=.001)
    light("h_hl", V3((RXH + 1.0, .3, FL + 1.9)), 40, "#FFD9A8", .3)
rec(hall, HALL); INN[:] = [o for o in INN if o.name in bpy.data.objects] if False else INN; INN.extend(HALL)
rec(lambda: bbox("bigfloor", (16, 16, .1), V3((0, 0, FL - .052)), bpy.data.materials["rs_tatami"], r=.001), BIG)      # 真上の絵: 壁を隠して、畳を画面いっぱいに
# ================= 外（雪の夜の実家） =================
OUT_ = V3((0, -40, 0)); EXT = []
def snowcap(name, size, loc, rot=(0, 0, 0)): return bbox(name, size, loc, SNOW, rot, r=.18)
def exterior():
    global SNOW; O = OUT_; SNOW = pbr("h_snow", "snow_02", .35, 1) if ph_ok() else pmat("h_snow", "#EEF3FA", .8, .05, 8, .2); bbox("x_gr", (60, 40, .2), O + V3((0, 2, -.1)), SNOW, r=.001)
    wl = pmat("x_wall", "#EDE4D0", .9, .07, 4, .08); kw = kawara("x_kw", "#3E4650", .24); bbox("x_w", (9.0, 5, 2.7), O + V3((0, 4.5, 1.55)), wl, r=.005); bbox("x_base", (9.2, 5.2, .25), O + V3((0, 4.5, .12)), M_STONE, r=.02)
    for j, x in enumerate((-4.4, -2.9, -1.1, 1.1, 2.9, 4.4)): bbox(f"x_p{j}", (.16, .12, 2.6), O + V3((x, 1.96, 1.5)), WDD, r=.05)
    for z in (.32, 2.42, 2.78): bbox(f"x_b{z}", (9.0, .12, .12), O + V3((0, 1.95, z)), WDD, r=.05)
    for sx in (-1, 1):      # 障子の灯り（格子つき）
        bbox(f"x_sh{sx}", (1.7, .03, 2.0), O + V3((sx * 2.0, 1.99, 1.37)), glow("x_shg", "#FFC87E", 2.4), r=.005); bbox(f"x_sh2{sx}", (1.4, .03, 2.0), O + V3((sx * 3.65, 1.99, 1.37)), glow("x_shg", "#FFC87E", 2.4), r=.005)
        for x0, w in ((2.0, 1.7), (3.65, 1.4)):
            for j in range(5): bbox(f"x_g{sx}{x0}{j}", (.022, .03, 2.0), O + V3((sx * x0 - w / 2 + j * w / 4, 1.965, 1.37)), WDD, r=.05)
            for j in range(6): bbox(f"x_h{sx}{x0}{j}", (w, .03, .022), O + V3((sx * x0, 1.965, .45 + j * .37)), WDD, r=.05)
        bbox(f"x_en{sx}", (3.3, .8, .10), O + V3((sx * 2.75, 1.55, .42)), WD, r=.05); snowcap(f"x_ens{sx}", (3.2, .35, .07), O + V3((sx * 2.75, 1.32, .50)))
    for sx in (-1, 1):      # 玄関の引き戸
        bbox(f"x_d{sx}", (.94, .05, 2.05), O + V3((sx * .5, 1.98, 1.35)), glow("x_dg", "#FFD79A", 1.5), r=.01)
        for j in range(4): bbox(f"x_dv{sx}{j}", (.05, .06, 2.05), O + V3((sx * .5 - .45 + j * .30, 1.95, 1.35)), WD, r=.05)
        for z in (.36, 1.0, 2.36): bbox(f"x_dh{sx}{z}", (.98, .06, .07), O + V3((sx * .5, 1.95, z)), WD, r=.05)
    for nm, y0, z0, w, l in (("main", 3.2, 3.55, 10.6, 3.4),): bbox("x_rf", (w, l, .14), O + V3((0, y0, z0)), kw, (math.radians(26), 0, 0), r=.02); bbox("x_rs", (w - .1, l - .25, .20), O + V3((0, y0 + .10, z0 + .16)), SNOW, (math.radians(26), 0, 0), r=.12)
    bbox("x_pr", (2.7, 1.5, .10), O + V3((0, 1.25, 2.72)), kw, (math.radians(16), 0, 0), r=.03); snowcap("x_prs", (2.65, 1.4, .17), O + V3((0, 1.30, 2.85)), (math.radians(16), 0, 0))
    for sx in (-1, 1): bbox(f"x_pp{sx}", (.12, .12, 2.5), O + V3((sx * 1.15, .62, 1.25)), WDD, r=.05)
    curve_line("x_shime", [O + V3((x, .60, 2.36 - .10 * (1 - (x / 1.05) ** 2))) for x in [k / 10 * 1.05 for k in range(-10, 11)]], .035, pmat("wara", "#C9A85A", .9, .2, 60, .4))
    for j in range(5): bbox(f"x_sd{j}", (.09, .008, .20), O + V3((-.7 + j * .35, .59, 2.15)), M_WHITE, (0, .12 * (-1) ** j, 0), r=.02)
    BA = pmat("take", "#6FA04A", .45, .12, 10, .05)
    for sx in (-1, 1):      # 門松
        p = O + V3((sx * 1.55, .55, 0)); cyl_p(f"x_kb{sx}", .20, .36, p + V3((0, 0, .18)), pmat("wara", "#C9A85A", .9))
        for j, (dx, h) in enumerate(((-.075, .85), (0, 1.12), (.075, .98))): cyl_p(f"x_kt{sx}{j}", .055, h, p + V3((dx, -.03 * (j == 1), h / 2 + .1)), BA); cyl_p(f"x_ktc{sx}{j}", .050, .006, p + V3((dx, -.03 * (j == 1), h + .102)), pmat("takec", "#E9E2B0", .6))
        for j in range(16): a = j * 2.4; fsphere(f"x_km{sx}{j}", .085, p + V3((math.cos(a) * .17, math.sin(a) * .15, .42 + (j % 4) * .07)), M_LEAF, (1, 1, .8))
        for j in range(3): fsphere(f"x_kn{sx}{j}", .03, p + V3((-.1 + j * .1, -.20, .47 + .06 * (j % 2))), M_RED)
        cho = O + V3((sx * 1.15, .45, 2.05)); fsphere(f"x_ch{sx}", .15, cho, glow("x_chg", "#FF9A4A", 4), (1, 1, 1.25)); light(f"x_chl{sx}", cho + V3((0, -.35, 0)), 26, "#FFB060", .15)
    for sx in (-1, 1):      # 雪の庭木
        for j in range(3): p = O + V3((sx * (3.2 + j * 1.2), -.4 - .5 * (j % 2), 0)); h = .55 + .15 * (j % 2); fsphere(f"x_bu{sx}{j}", h, p + V3((0, 0, h * .7)), M_LEAF, (1.1, .9, .85)); fsphere(f"x_bs{sx}{j}", h * .93, p + V3((0, 0, h * .92)), SNOW, (1.08, .88, .72))
    for j, x in enumerate((-1, 1)): bbox(f"x_isi{j}", (.7, .45, .08), O + V3((.08 * x, -.2 - j * 1.0, .02)), M_STONE, r=.2)
    light("x_l1", O + V3((0, -1.8, 3.4)), 130, "#FFC890", .6); light("x_l2", O + V3((-3, -5, 4)), 220, "#7FA0E8", 1.2); light("x_l3", O + V3((3, -4, 3)), 60, "#FFD8B0", .8)
    ms = bpy.data.lights.new("x_moon", "SUN"); ms.energy = 1.1; ms.color = hexc("#9DB8FF")[:3]; ms.angle = .06; mo = bpy.data.objects.new("x_moon", ms); add(mo); mo.rotation_euler = (math.radians(42), 0, math.radians(-24))
    rs = random.Random(5); fl = pmat("yuki", "#FFFFFF", .8, 0, emit=1.2)
    for j in range(260): SNF.append((fsphere(f"yk{j}", rs.uniform(.008, .017), O, fl), rs.uniform(-4, 4), rs.uniform(-4.6, 1.2), rs.uniform(0, 5), rs.uniform(.45, .9), rs.uniform(0, 6)))
SNF = []; rec(exterior, EXT)      # 外の絵は、始まりの場面（4人が帰ってくる）だけ。shinseki3d.py も exterior を借りる
EXTL = [(o, o.data.energy) for o in EXT if o.type == "LIGHT"]
def eki():
    """ふるさとの駅の看板と時計（はり出した屋根の上）"""
    p = OUT_ + V3((0, .40, 3.18)); bbox("ek1", (2.9, .10, .62), p, WD, r=.04); bbox("ek2", (2.74, .11, .48), p + V3((0, -.004, 0)), pmat("ekw", "#F7F2E4", .7, .04), r=.02); fit(text3d("ek3", "ふるさと駅", p + V3((0, -.068, 0)), .40, pmat("sumi", "#1C1A18", .7), ext=.004), 1.95)
    for sx in (-1, 1): bbox(f"ek4{sx}", (.08, .08, .5), p + V3((sx * 1.2, .06, -.35)), WDD, r=.05)
rec(eki, EXT)
w = bpy.data.worlds.new("hw"); sc.world = w; w.use_nodes = True; bg_ = w.node_tree.nodes["Background"]
bg_.inputs[0].default_value = hexc("#16264F"); bg_.inputs[1].default_value = .7

# ================= 人（架空の8人。A〜H） =================
FOLK = [P_(["#3F6FB5", "#3F6FB5"], ("short_messy", "#2A211D"), "pachi"), P_(["#E86A5A", "#E86A5A"], ("bob", "#5A3A26"), "matsuge", True), P_(["#4E8A5A", "#4E8A5A"], ("mush", "#1E1A18"), "nikkori"), P_(["#F2B632", "#F2B632"], ("wavy", "#6B4226"), "pachi", True),
        P_(["#9A5AA8", "#9A5AA8"], ("short_messy", "#4A3426"), "tare"), P_(["#E8E1D0", "#E8E1D0"], ("bob", "#1E1A18"), "nikkori", True), P_(["#3AA6A0", "#3AA6A0"], ("mush", "#6B4226"), "hoso", glasses="#2A2A2A"), P_(["#C97B4A", "#C97B4A"], ("wavy", "#2A211D"), "pachi", True)]
from guest import guest
MLG = {4: ("p09", "赤しま"), 6: ("p01", "緑ぎざ")}      # 特徴のある人を2人混ぜる（髪と眼鏡は名簿から・服は架空のユニフォーム。guest.py）。チーム分けの場面では、ほかの人と同じように、チームの色の服とハチマキに着替える（2026-12-22 ユーザーの指定）
for i_, (p_, u_) in MLG.items(): FOLK[i_] = guest(person(_R, p_), u_)
SEAT = {}; SIT_DROP = .22; SC1 = 1.0; SHIFT = .05
import bpy.ops as _bo
key_ = ""; SPECIAL.clear(); _vlu = _bo._BPyOpsSubModOp._view_layer_update; _bo._BPyOpsSubModOp._view_layer_update = staticmethod(lambda c: None)
for i, P in enumerate(FOLK): PRE[f"c{i}"] = (200 + i, build_player(200 + i, P)); sit(i, TC[i // 4], i % 4)
_bo._BPyOpsSubModOp._view_layer_update = _vlu; NM = [f"c{i}" for i in range(8)]
def kids(o):
    for c in o.children: yield c; yield from kids(c)
# 表情（笑顔・大笑い・困り顔）: 口と目の部品を足して、場面ごとに出し入れする
FACE_ = []
def _line(name, hd, pts, m, w):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = w; cu.bevel_resolution = 2; cu.use_fill_caps = True; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for k, (x, z) in enumerate(pts): sp.points[k].co = (x, math.sqrt(max(1e-6, .115 ** 2 - x * x - (z / 1.08) ** 2)) + .0022, z, 1)
    o = bpy.data.objects.new(name, cu); add(o); o.parent = hd; cu.materials.append(m); return o
for i in range(8):
    k_ = 200 + i; hd = bpy.data.objects[f"headroot{k_}"]; mm_ = mat("mouth", "#8A4A3C", .6); em_ = mat("eye", "#1E1A18", .35); U = [q / 8 * 2 - 1 for q in range(9)]
    me = bpy.data.meshes.new(f"mopen{k_}"); V = [(0, 0, 0)] + [(0, 0, 0)] * 24; V = []      # 開いた口: 上が平らな半円
    for q in range(25): a = math.pi * q / 24; x, z = .025 * math.cos(a), -.061 - .024 * math.sin(a); V.append((x, math.sqrt(.115 ** 2 - x * x - (z / 1.08) ** 2) + .0016, z))
    me.from_pydata(V, [], [tuple(range(25))]); me.materials.append(mat("mouth_in", "#7A2E2A", .5)); mo_ = bpy.data.objects.new(f"mopen{k_}", me); add(mo_); mo_.parent = hd
    FACE_.append(dict(base=[o for o in hd.children if o.name.startswith(f"mouth{k_}")], eyes=[o for o in hd.children if re.match(rf"(eyeo|eyew|iris|pupil|hl|lid|lash|nik|eye){k_}-?1", o.name)], open=[mo_],
        frown=[_line(f"mfr{k_}", hd, [(u * .019, -.066 - .007 * u * u) for u in U], mm_, .0032)], arc=[_line(f"arc{k_}{sx}", hd, [(sx * .05 + u * .018, -.024 + .012 * (1 - u * u)) for u in U], em_, .0036) for sx in (-1, 1)],
        brow=[_line(f"brow{k_}{sx}", hd, [(sx * (.034 + .034 * q / 4), .030 - .013 * q / 4) for q in range(5)], em_, .0030) for sx in (-1, 1)]))
def face_(i, kind):
    """n＝ふつう／smile＝口を開けて笑う／joy＝目も笑う／worry＝八の字のまゆ・への字の口"""
    f = FACE_[i]; vis(f["base"], kind == "n"); vis(f["open"], kind in ("smile", "joy")); vis(f["arc"], kind == "joy"); vis(f["eyes"], kind != "joy"); vis(f["frown"], kind == "worry"); vis(f["brow"], kind == "worry")
TMM = [mat(f"tm{k}", c, .7) for k, c in enumerate(("#D0342C", "#2F62C0", "#2E9A58", "#F08A1C"))]; WHT = mat("tm_wht", "#F6F4EE", .7); HACHI = [hachimaki(nm, TMM[TEAMS["ABCDEFGH"[i]]]) for i, nm in enumerate(NM)]; UNI = []      # 2人ずつの4チーム: 服の材質を差し替える（えりは白）
for i, nm in enumerate(NM):
    for o in kids(PEOPLE[nm]["root"]):
        if o.type == "MESH":
            for k, m in enumerate(o.data.materials):
                if m and m.name.startswith((f"uni{200 + i}", f"sleeve{200 + i}", f"collar{200 + i}")): UNI.append((i, o.data, k, m, TMM[TEAMS["ABCDEFGH"[i]]], m.name.startswith("collar")))
def team(f):
    """f(i) が真の人は、チームの色の服とハチマキに着替える（えりは白）"""
    for i in range(8): vis(HACHI[i], f(i))
    for i, me, k, m, t, c in UNI: me.materials[k] = (WHT if c else t) if f(i) else m
ZB = [bbox(f"zab{i}", (.50, .46, .07), V3((0, 0, -50)), pmat(f"zab{i % 2}", ("#7A3B52", "#3B5A7A")[i % 2], .95, .08, 30, .1), r=.35) for i in range(8)]      # 座布団
def seat_of(i, r):
    """r 回目の i さんの席 → (卓, 席)。できるだけ動かないように並べる"""
    c = "ABCDEFGH"[i]; SL = {0: ("ABCD", "EFGH"), 1: ("ABEF", "CDGH"), 2: ("ABGH", "CDEF")}[r]
    for t in (0, 1):
        assert sorted(SL[t]) == sorted(ROUNDS[r][t])
        if c in SL[t]: return t, SL[t].index(c)
HOMEB = [[] for _ in range(4)]; CARRY = [[] for _ in range(8)]; PHONE = []; CONF = []
def props():
    """後から来る4人の荷物（年末の帰省）: E＝スーツケース・F＝おみやげの紙袋2つ・G＝一升瓶とビールの箱・H＝みかんの箱。人の体の座標に付ける（床は LEG_DROP）"""
    g = LEG_DROP; R_ = lambda i: PEOPLE[NM[i]]["root"]; hx, hy_, hz_ = .178, -.775, .91
    def b(i, *a, **k): CARRY[i].append(bbox(*a, parent=R_(i), **k))
    SU = pmat("suitc", "#2F6FB0", .35, .06); b(4, "su1", (.13, .24, .34), V3((.29, -.80, g + .21)), SU, r=.10); b(4, "su2", (.012, .012, .16), V3((.29, -.86, g + .45)), STEEL, r=.1); b(4, "su3", (.012, .012, .16), V3((.29, -.74, g + .45)), STEEL, r=.1); b(4, "su4", (.02, .15, .02), V3((.29, -.80, g + .53)), M_WIRE, r=.2)
    for q in range(4): b(4, f"su5{q}", (.136, .012, .30), V3((.29, -.88 + q * .053, g + .21)), pmat("suitd", "#24588C", .35, .05), r=.05)
    for sx, c, d in ((-1, "#C8322B", "#F4EFE0"), (1, "#F4EFE0", "#C8322B")): b(5, f"kb{sx}", (.11, .17, .20), V3((sx * .24, -.775, .80)), pmat("kb" + c, c, .7, .05), r=.03); b(5, f"kbn{sx}", (.114, .06, .10), V3((sx * .24, -.775, .80)), pmat("kb" + d, d, .7, .05), r=.03); [b(5, f"kbh{sx}{q}", (.005, .005, .06), V3((sx * .24 + q * .035, -.775, .925)), M_WIRE, r=.1) for q in (-1, 1)]
    for i, (c, c2, h) in enumerate((("#C8322B", "#9E2420", .40), ("#F2C230", "#C99A14", .34), ("#3FA08A", "#2A7A68", .44), ("#F4EFE4", "#CFC6B4", .36))):      # 先に帰ってくる4人（A〜D）のスーツケース。大きさと色を変える
        e = R_(i); m1, m2 = pmat("suit" + c, c, .35, .05), pmat("suit" + c2, c2, .35, .05); X = .30; HB = HOMEB[i]; zc = g + .05 + h / 2
        HB += [bbox(f"hs{i}", (.15, .25, h), V3((X, -.80, zc)), m1, parent=e, r=.10), bbox(f"hsh{i}", (.022, .15, .022), V3((X, -.80, .905)), M_WIRE, parent=e, r=.2)] + [bbox(f"hsb{i}{q}", (.156, .014, h * .86), V3((X, -.88 + q * .053, zc)), m2, parent=e, r=.05) for q in range(4)]
        HB += [bbox(f"hsp{i}{q}", (.012, .012, .905 - zc - h / 2 + .02), V3((X, -.80 + q * .062, (.905 + zc + h / 2) / 2)), STEEL, parent=e, r=.1) for q in (-1, 1)] + [cyl_p(f"hsw{i}{q}{w}", .025, .02, V3((X + w * .05, -.80 + q * .09, g + .028)), M_WIRE, e, (0, math.radians(90), 0)) for q in (-1, 1) for w in (-1, 1)]
        if i in (1, 3): p_ = V3((-.24, -.775, .80)); c3 = ("#C8322B", "#2F62C0")[i // 2]; HB += [bbox(f"hb{i}", (.11, .18, .20), p_, pmat("kbx" + c3, c3, .7, .05), parent=e, r=.03), bbox(f"hbn{i}", (.114, .09, .08), p_, WHT_, parent=e, r=.03)] + [bbox(f"hbh{i}{q}", (.005, .005, .06), p_ + V3((q * .035, 0, .125)), M_WIRE, parent=e, r=.1) for q in (-1, 1)]      # おみやげの袋
    GL = pmat("bottle", "#1F4A2E", .12, .1); e = R_(6); CARRY[6] += [cyl_p("sk1", .042, .23, V3((.235, -.72, .90)), GL, e), cyl_p("sk2", .017, .12, V3((.235, -.72, 1.07)), GL, e), cyl_p("sk3", .020, .025, V3((.235, -.72, 1.135)), WHT_, e), cyl_p("sk4", .0428, .12, V3((.235, -.72, .89)), WHT_, e)]; CARRY[6].append(text3d("skt", "酒", (.235, -.6765, .89), .10, pmat("sumi", "#1C1A18", .7), rot=(math.radians(90), 0, math.radians(180)), ext=.001)); CARRY[6][-1].parent = e
    b(6, "br1", (.19, .13, .13), V3((-.22, -.74, .82)), pmat("beer", "#E9B93A", .5, .05), r=.03); b(6, "br2", (.194, .134, .045), V3((-.22, -.74, .82)), pmat("beer2", "#F6F4EE", .5, .03), r=.03)
    CB = pmat("danb", "#C99A5E", .85, .1, 20, .05); b(7, "mk1", (.34, .22, .17), V3((0, -.56, .90)), CB, r=.02); b(7, "mk2", (.30, .18, .02), V3((0, -.56, .975)), pmat("danbi", "#8A6236", .9, .1), r=.02)
    for q in range(8): o = fsphere(f"mkk{q}", .040, V3((-.10 + (q % 4) * .067, -.60 + (q // 4) * .08, .995)), pmat("mikan", "#F08A1C", .5, .08, 60, .12), (1, 1, .85), R_(7)); CARRY[7].append(o)
    o = text3d("mkt", "みかん", (0, -.4488, .89), .085, pmat("sumi", "#1C1A18", .7), rot=(math.radians(90), 0, math.radians(180)), ext=.001); o.parent = R_(7); CARRY[7].append(o)
    for i in range(8): e_ = sumaho(f"ph{i}", R_(i), (0, -.535, 1.01), .095, (math.radians(-38), 0, 0), "team"); PHONE.append([e_, *e_.children_recursive])      # 先頭が、動かす時に使う点
    rs = random.Random(9)
    for q in range(130): c = ("#D0342C", "#2F62C0", "#2E9A58", "#F0B81E", "#F4F2EA")[q % 5]; CONF.append((bbox(f"cf{q}", (.052, .004, .036), V3((0, 0, -50)), pmat("cf" + c, c, .6, 0), r=.05), rs.uniform(-1.5, 1.5), rs.uniform(-3.2, -.6), rs.uniform(0, 2.6), rs.uniform(.5, .9), rs.uniform(0, 6)))
KEYL = bpy.data.lights.new("keyl", "AREA"); KEYL.size = 1.5; KEYL.energy = 0; KEYL.color = hexc("#FFF0DC")[:3]; ko_ = bpy.data.objects.new("keyl", KEYL); add(ko_); ko_.location = (-.9, -4.3, FL + 2.3); ko_.rotation_euler = (math.radians(55), 0, math.radians(-16)); ko_.visible_camera = False      # 顔に当てる正面の光
TOPL = bpy.data.lights.new("topl", "AREA"); TOPL.size = 14; TOPL.energy = 0; TOPL.color = hexc("#FFEFD8")[:3]; to_ = bpy.data.objects.new("topl", TOPL); add(to_); to_.location = (-.2, 0, 8.0); to_.visible_camera = False      # 真上の絵の、全体を照らす光
WHT_ = pmat("wht_", "#F6F4EE", .5, .02); STEEL = pmat("mc_steel", "#AEB6BD"); props()
FEAST = []
def feast():
    """優勝チームの前のごちそう（2026-12-22 ユーザーの指定）: 鍋・お酒・お年玉・みかん。低い座卓に並べる"""
    C = V3((0, -2.72, FL)); z = .30; bbox("fst", (1.30, .52, .045), C + V3((0, 0, z - .022)), WD, r=.06)
    for a in (-1, 1):
        for b in (-1, 1): cyl_p(f"fsl{a}{b}", .026, z, C + V3((a * .55, b * .19, z / 2)), WDD)
    N = C + V3((0, .01, z)); do = pmat("donabe", "#7A4A34", .45, .1, 10, .05); bbox("konro", (.30, .26, .05), N + V3((0, 0, .025)), STEEL, r=.1); fsphere("nabe", .165, N + V3((0, 0, .115)), do, (1, 1, .55)); cyl_p("naber", .170, .024, N + V3((0, 0, .135)), do); cyl_p("nabes", .150, .012, N + V3((0, 0, .146)), pmat("dashi", "#D9A766", .25, .05)); [bbox(f"nabeh{s}", (.07, .06, .022), N + V3((s * .195, 0, .135)), do, r=.3) for s in (-1, 1)]
    rs = random.Random(4); I = (("#F6F2E6", (.030, .030, .016)), ("#5E9E48", (.034, .022, .012)), ("#E8792B", (.022, .022, .008)), ("#C9543E", (.034, .026, .010)), ("#9A6A44", (.028, .028, .014)))
    for q in range(26): a = q * 2.4; r = .128 * math.sqrt((q + .5) / 26); c, s_ = I[q % 5]; fsphere(f"gu{q}", 1, N + V3((math.cos(a) * r, math.sin(a) * r, .156 + rs.uniform(0, .008))), pmat("gu" + c, c, .6, .05), s_)
    st_ = pmat("yuge", "#FFFFFF", .9, 0, emit=.5)
    for sx in (-1, 1):      # お酒: 一升びんと枡 ／ お年玉のふくろ
        e = C + V3((sx * .36, .13, z))
        if sx < 0: GL = pmat("bottle", "#1F4A2E", .12, .1); cyl_p("fsk1", .048, .25, e + V3((0, 0, .125)), GL); cyl_p("fsk2", .019, .12, e + V3((0, 0, .30)), GL); cyl_p("fsk3", .023, .028, e + V3((0, 0, .365)), WHT_); cyl_p("fsk4", .0488, .13, e + V3((0, 0, .115)), WHT_); text3d("fskt", "酒", e + V3((0, -.0505, .115)), .085, pmat("sumi", "#1C1A18", .7), ext=.001)
        else:
            for j in range(4): p = e + V3((-.13 + j * .085, -.02 * (j % 2), .078)); a = (-.22, -.07, .08, .22)[j]; c = ("#C8322B", "#F7F3E8", "#D9B04A", "#C8322B")[j]; bbox(f"otd{j}", (.082, .012, .15), p, pmat("ot" + c, c, .6, .04), (-.12, a, 0), r=.04); text3d(f"ott{j}", "お年玉", p + V3((math.sin(a) * .01, -.010, .012)), .025, pmat("sumi", "#1C1A18", .7) if j in (1, 2) else WHT_, rot=(math.radians(83), a, 0), ext=.0006)
    for j, x in enumerate((-.52, -.24)): bbox(f"masu{j}", (.068, .068, .052), C + V3((x, -.14, z + .026)), pmat("hinoki", "#E3C08C", .6, .1, 12, .1), r=.06); bbox(f"masus{j}", (.054, .054, .004), C + V3((x, -.14, z + .0525)), WHT_, r=.05)
    mikan("fsm", C + V3((.50, -.10, z)), 6)
    for j, x in enumerate((.12, .28)): cyl_p(f"fsw{j}", .040, .036, C + V3((x, -.17, z + .018)), pmat("owan", "#B5302A", .3, .05)); cyl_p(f"fswi{j}", .034, .004, C + V3((x, -.17, z + .037)), pmat("dashi", "#D9A766", .25))
rec(feast, FEAST)
K1 = bpy.data.objects.new("kot1", None); add(K1); K1.location = TC[1]      # 2つめのこたつは、ぽんと現れる
for o in KOT[1]:
    if o.parent is None: q_ = o.matrix_basis.copy(); o.parent = K1; o.matrix_parent_inverse = Matrix.Translation(-TC[1])
def at_seat(i, r): t, s = seat_of(i, r); return TC[t] + Rz(s) @ V3((0, -.8 + SHIFT, 0)), s * math.pi / 2
def put_person(i, p, th, z=0.0, sit_=1.0, ph=None, hands=None):
    q = PEOPLE[NM[i]]; place_body(q, p, th, z - (LEG_DROP * (1 - sit_) + SIT_DROP * sit_)); legs_pose(q, sit_, ph); B = q["body"]; pose_body(B, *(hands or (V3(B["R"]["rest"]), None))); return B
def between(i, r, u):
    """r 回目の席 → 次の席へ、ぴょんと跳んで移る（u=0〜1）"""
    a, ta = at_seat(i, r); b, tb = at_seat(i, min(2, r + 1)); mv = (b - a).length > .05; k = ease(sg(u, .10 + .045 * (i % 4), .72 + .045 * (i % 4))); d = (tb - ta + math.pi) % math.tau - math.pi
    side = 1 if b.y > a.y else -1; p = a.lerp(b, k) + V3((side * .75 * math.sin(math.pi * k), 0, 0)) * (mv and abs(b.y - a.y) > .3); return p, ta + d * k, (.42 * math.sin(math.pi * k) if mv else 0), mv and 0 < k < 1

# スコア表2枚と、えんぴつ（困りごとの場面）
SHP = []; im_ = bpy.data.images.load(arg("--sheet_png", "")); pm_ = bpy.data.materials.new("sheetm"); pm_.use_nodes = True; nt_, bs_ = _nodes(pm_); tx_ = nt_.nodes.new("ShaderNodeTexImage"); tx_.image = im_; nt_.links.new(tx_.outputs[0], bs_.inputs["Base Color"]); bs_.inputs["Roughness"].default_value = .85
me_ = bpy.data.meshes.new("sheet"); w2, h2 = .15, .15 * im_.size[1] / im_.size[0]; me_.from_pydata([(-w2, -h2, 0), (w2, -h2, 0), (w2, h2, 0), (-w2, h2, 0)], [], [(0, 1, 2, 3)]); uv_ = me_.uv_layers.new(); me_.materials.append(pm_)
for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv_.data[k].uv = c
PD = V3((0, -1.42, FL)); rec(lambda: (bbox("pdesk", (.86, .60, .04), PD + V3((0, 0, .24)), WD, r=.05), [cyl_p(f"pdl{a}{b}", .022, .22, PD + V3((a * .36, b * .24, .11)), WDD) for a in (-1, 1) for b in (-1, 1)]), SHP)
for j, (x, a) in enumerate(((-.19, 7), (.19, -9))): o = bpy.data.objects.new(f"sheet{j}", me_); add(o); o.location = PD + V3((x, -.01, .2625 + j * .001)); o.rotation_euler = (0, 0, math.radians(a)); SHP.append(o)
PEN = bpy.data.objects.new("pen", None); add(PEN); PEN.rotation_mode = "XYZ"; rec(lambda: (cyl_p("pen1", .0055, .15, V3((0, 0, .085)), pmat("pg", "#1F7A4D", .35, .05), PEN), cyl_p("pen2", .0035, .014, V3((0, 0, .006)), M_WIRE, PEN)), SHP)
def rubber(j): return bbox(f"kesi{j}", (.05, .024, .014), PD + V3((.02, -.23, .270)), M_WHITE, (0, 0, .5), r=.1)
rec(lambda: rubber(0), SHP)
cam_data = bpy.data.cameras.new("hcam"); cam_data.sensor_fit = "HORIZONTAL"; cam_data.sensor_width = 36; cam_data.clip_end = 300; cam_data.clip_start = .02; cam_data.dof.use_dof = True; cam = bpy.data.objects.new("hcam", cam_data); add(cam); sc.camera = cam
RW, RH_ = [int(x) for x in arg("--size", "540x960").split("x")]; r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
sc.cycles.max_bounces = 6; r_.resolution_x, r_.resolution_y = RW, RH_; r_.resolution_percentage = 100; r_.image_settings.file_format = "PNG"; r_.use_persistent_data = True
post(bloom=.5, threshold=1.1, disp=.004); r_.use_motion_blur = False; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .25

# ================= 編集 =================
O = OUT_
SHOTS = [      # (名前, カメラの始め, 終わり, しぼり)  カメラ＝(場所, 見る所, レンズ)。レンズには safe.WIDE を掛けて、少し広めに撮る
    ("home", ((-.35, -46.5, 1.30), (0, -42.2, 1.30), 56), ((.05, -46.1, 1.25), (0, -42.2, 1.26), 57), 5.6),
    ("play", ((-.62, -4.15, 2.72), (0, -1.20, .95), 55), ((-.45, -4.00, 2.62), (0, -1.20, .97), 56), 5.6),
    ("arrive", ((-1.85, .45, 1.52), (1.15, .45, .86), 44), ((-1.75, .45, 1.48), (1.15, .45, .88), 45), 5.6),
    ("watch", ((-.55, -3.75, 2.75), (0, -.75, 1.00), 41), ((-.40, -3.65, 2.65), (0, -.70, 1.02), 42), 5.6),
    ("want", ((-.25, -3.60, 2.65), (0, -.50, 1.08), 42), ((-.15, -3.50, 2.55), (0, -.45, 1.12), 43), 5.6),
    ("two",    ((.95, -3.9, 5.7), (0, -.22, .6), 52), ((.75, -3.8, 5.7), (0, -.20, .6), 53), 8.0),
    ("swap",   ((0, 0, 9.0), (0, 0, .6), 51), ((0, 0, 9.0), (0, 0, .6), 51), 8.0),
    ("three",  ((0, 0, 9.0), (0, 0, .6), 51), ((0, 0, 9.0), (0, 0, .6), 51), 8.0),
    ("team",   ((-.95, -4.0, 5.4), (0, -.25, .7), 52), ((-.70, -3.8, 5.2), (0, -.22, .7), 54), 8.0),
    ("pain", ((.35, -4.35, 2.05), (0, -.95, .98), 47), ((.10, -4.10, 1.90), (0, -.95, 1.00), 48), 5.6),
    ("cheer", ((-.95, -3.55, 2.35), (0, -1.15, .98), 40), ((-.75, -3.45, 2.25), (0, -1.15, 1.00), 41), 4.0),
    ("clap", ((.45, -5.45, 2.45), (0, -1.80, .95), 56), ((-.15, -5.25, 2.35), (0, -1.80, .97), 57), 5.6),
    ("ap_end", ((-.35, -5.9, 1.55), (0, -1.75, 1.42), 62), ((.25, -5.6, 1.50), (0, -1.75, 1.42), 63), 5.6),      # 締め: 優勝の2人を囲んで、全員が笑顔（上に題字を重ねるので、人は画面の下寄り）
]
WF = [fit(text3d(f"wfk{j}", c, V3((-.75, Y0 + .022, FL + 1.68 - j * .30)), .25, pmat("sumi", "#1C1A18", .7), rot=(math.radians(90), 0, math.pi), ext=.002), .27) for j, c in enumerate("初日の出")] + [bbox("wfp", (.42, .012, 1.42), V3((-.75, Y0 + .010, FL + 1.23)), pmat("kjp", "#F4EFE0", .9), r=.005), bbox("h_wf", (2 * RXH, .1, CH - FL), V3((0, Y0 - .05, (CH + FL) / 2)), pmat("h_wall", "#D9C9A8"), r=.001)]      # 手前の壁（ふだんはカメラの後ろなので出さない）
CLOSE = ((.27, -1.72, .955), (.022, -1.530, .780), 62)      # 牌を切る手元のどアップ。ここから引いて、4人で打っている絵になる（2026-12-22 ユーザーの指定）
CL = (.50, .60)      # どアップの秒・引く動きの秒（2026-12-24 テンポを詰めた。前は .85・.70）
CUT2 = {"arrive": [(.66, ((1.95, -.35, 1.72), (-.02, -1.27, .84), 38), ((1.85, -.42, 1.66), (-.02, -1.27, .86), 39))]}      # 途中でカメラを切り替える場面。arrive: 入ってくる4人 → ふり向いて笑う4人
VO2 = {k: sum(d for _, d in L) + sum(gap(k, c) for c, _ in L[:-1]) for k, L in json.load(open(arg("--voice2", ""), encoding="utf-8"))}; PAUSE = {"home": .36, "play": .70, "arrive": .70, "watch": .26, "want": .55, "two": .45, "swap": .35, "three": .70, "team": .55, "pain": .36, "cheer": .45, "clap": .70, "ap_end": .87}      # 声が終わってから、次の声が出るまで（声の前の .12 をふくむ）。動きを見せる場面でも .70 まで（tempo.py）
assert set(PAUSE) == {s_[0] for s_ in SHOTS}; TS = [0.0]
for s_ in SHOTS: TS.append(round(TS[-1] + VO2[s_[0]] + PAUSE[s_[0]], 3))
def vis(L, on):
    h = not on
    for o in L:
        if o.hide_render != h: o.hide_render = h      # 同じ値でも、入れるだけで場面の計算がやり直しになって遅い（1コマ0.5秒）
def playhand(i, t):
    B = PEOPLE[NM[i]]["body"]; R = V3(B["R"]["rest"]); ph = i * 1.7; u = (t * .55 + ph * .37) % 4; return (R.lerp(TB(.10, -.30, TOP + .10), math.sin(math.pi * u)) if u < 1 else R), None
CUTP = V3((-.070 + 3 * .0275, -.206, TOP + TT / 2 + .001)); CUTT = bpy.data.objects.new("cutt", deck_mesh("z7", BK_A)); add(CUTT); CUTT.rotation_mode = "XYZ"      # 切る牌＝中。Aさんの河の、次の場所
def cut_tile(u):
    """牌を切る: 手が上から牌を持ってきて、河の端に打ち、手がもどる。手の行き先を返す（牌もここで動かす）"""
    k = ease(sg(u, .02, .30)); up = .13 * (1 - k); q = CUTP + V3((.10 * (1 - k), -.10 * (1 - k), up)); CUTT.location = TC[0] + q; CUTT.rotation_euler = (.5 * (1 - k), 0, 0); b = ease(sg(u, .62, 1.10)); PEOPLE[NM[0]]["body"]["lean_max"] = .12 + .06 * (1 - b); R = V3(PEOPLE[NM[0]]["body"]["R"]["rest"]); k_ = 1 - ease(sg(u, .62, 1.25)); return TB(q.x + .012 + .05 * k_, q.y - .030 - .20 * k_, q.z + .040).lerp(R, b), None
def cheer(i, t): a = .04 * math.sin(t * 9 + i); return V3((.25 + a, -.74, 1.45)), V3((-.25 - a, -.74, 1.45))
def look(i, p, th, q, dz=0.0, lim=1.15):
    """頭を、世界の場所 q の方へ向ける（体からの角度は lim まで）"""
    d = V3(q) - p; a = (math.atan2(-d.x, d.y) - th + math.pi) % math.tau - math.pi; h = PEOPLE[NM[i]]["body"]["head"]; h.rotation_euler = (math.radians(4) + dz, 0, max(-lim, min(lim, a)))
def facing(p, q): d = V3(q) - V3(p); return math.atan2(-d.x, d.y)
STAND = (V3((.178, -.775, .91)), V3((-.178, -.775, .91))); BOTH = (V3((.15, -.58, .95)), V3((-.15, -.58, .95)))
ARR = [V3((1.15, 1.20, 0)), V3((1.15, -.30, 0)), V3((1.15, .70, 0)), V3((1.15, .20, 0))]      # 入ってきて止まる場所（E〜H）。カメラに向かって横一列＝全員の顔が見える（2026-12-22 ユーザーの指定）
BACK = [V3((-1.05, -.42, 0)), V3((-.40, .10, 0)), V3((.40, .10, 0)), V3((1.05, -.42, 0))]      # 後ろで見る場所
TABLE0 = TC[0]; GREET = V3((-9.0, .45, 0))      # 帰ってきた4人が体を向ける所（カメラのずっと向こう＝4人とも正面を向く）
PULL = [1.0]      # play の、引く動きの進み（0＝どアップ・1＝引いた絵）。画角の直し（FIT）も、この割合でかける
def pose2(t):
    PULL[0] = 1.0; n = max(0, min(len(SHOTS) - 1, next((k for k in range(len(SHOTS)) if t < TS[k + 1]), len(SHOTS) - 1))); nm, A, B_, fs = SHOTS[n]; d = TS[n + 1] - TS[n]; u = t - TS[n]; k = 1 - (1 - u / d) ** 2.0
    cut = 0
    for c_, (q_, a_, b_) in enumerate(CUT2.get(nm, ())):
        if u > d * q_: cut, A, B_ = c_ + 1, a_, b_; e_ = CUT2[nm][c_ + 1][0] if c_ + 1 < len(CUT2[nm]) else 1; k = 1 - (1 - (u - d * q_) / (d * (e_ - q_))) ** 2.0
    top = nm in ("swap", "three"); hi = top or nm in ("two", "team"); early = nm in ("home", "play", "arrive", "watch", "want"); home = nm == "home"; nokot = nm in ("pain", "clap", "ap_end")
    vis(INN, not home and not top) if home else (vis([o for o in INN if o.type == "LIGHT"], True), vis([o for o in INN if o.type != "LIGHT"], not top)); vis(BIG, top); KEYL.energy = {"arrive": 70, "pain": 60, "clap": 90, "ap_end": 95, "want": 45, "watch": 35, "home": 90}.get(nm, 0); TOPL.energy = 1000 if top else 0; second = nm == "arrive" and cut == 1; ko_.location, ko_.rotation_euler = (OUT_ + V3((-.9, -5.6, 2.7)), (math.radians(55), 0, math.radians(-14))) if home else ((-1.2, .7, FL + 2.1), (math.radians(58), 0, math.radians(-98))) if nm == "arrive" and not second else ((1.8, -.3, FL + 2.1), (math.radians(58), 0, math.radians(105))) if second else ((-.9, -4.3, FL + 2.3), (math.radians(55), 0, math.radians(-16))); vis(EXT, home); vis(WF, second or (nm == "play" and cut == 1)); vis(KOT[0], not nokot and not home); vis(KOT[1], not nokot and not early); vis(CEIL, not hi); vis(SHP, nm == "pain"); vis(BAGS, not early and not top)
    sw = lambda i: u > d * .34 + .07 * (i % 4) + .03 * (i // 4)      # 「チーム戦」の声に合わせて、1人ずつ着替わる
    team(sw if nm == "team" else (lambda i: nm in ("pain", "cheer", "clap", "ap_end")))
    z1 = 1.0 if nm != "two" else ease(sg(u, .12, .38)) * (1 + .12 * math.sin(math.pi * sg(u, .30, .55))); K1.scale = (z1, z1, z1) if z1 > .01 else (.01, .01, .01)
    for o in bpy.data.objects:
        if hi and o.name.startswith(("ks", "ksp", "ksb", "ksc")): o.hide_render = True      # 上からの絵では、電灯のかさをどける（光は残す）
    vis(FEAST, nm in ("clap", "ap_end")); vis([CUTT], nm == "play")
    for b_ in HOMEB: vis(b_, home)
    if home:
        for o, x, y, z0, v, ph_ in SNF: o.location = OUT_ + V3((x + .25 * math.sin(t * .8 + ph_), y - 1.6, (z0 - v * u) % 4.6))
    for z in ZB: z.location = (0, 0, -50)
    for i in range(8): vis(CARRY[i], nm == "arrive" and not second); vis(PHONE[i], nm == "cheer"); face_(i, "n")
    for o, x, y, z0, v, ph in CONF:
        o.hide_render = nm not in ("clap", "ap_end")
        if nm in ("clap", "ap_end"): o.location = V3((x + .10 * math.sin(t * 2 + ph), y, FL + .02 + (z0 + 2.6 - v * u) % 2.6)); o.rotation_euler = (t * 3 + ph, t * 2.2 + ph, ph)
    for i in range(8):
        r = 2 if nm == "three" else 0; hands = playhand(i, t); p, th = at_seat(i, 0); z = 0; hop = False; sit_ = 1; ph = None; tgt = None; dz = 0.0; fc = "n"; zab = True; wob = 7 * math.sin(t * .9 + i * 1.7)
        if home:      # 雪の駅から、4人が横に並んで歩いてくる（スーツケースを引いて）
            zab = False; sit_ = 0
            if i > 3: p, th, z = V3((0, 0, -60)), 0, -60
            else:
                a = min(1, u / (d - .15)); p = OUT_ + V3(((-1.02, -.34, .34, 1.02)[i], (-1.35, -1.55, -1.45, -1.30)[i] - .95 * a, 0)); th = math.pi; ph = u * 7.5 + i * 1.3; z = .02 * abs(math.sin(ph)); fc = "joy" if i in (1, 2) else "smile"; tgt = OUT_ + V3((0, -9, 0)); hands = (V3((.285, -.80, .92)), V3((-.25 - .05 * math.sin(t * 10), -.74, 1.45)) if i in (0, 2) else V3((-.24, -.775, .93)))
        elif early and i < 4:
            fc = ("joy" if (int(t * 1.6) + i) % 3 == 0 else "smile") if nm == "play" else "smile"
            if nm == "play" and i % 2: tgt = V3((0, -9.0 if cut == 0 else 7.0, 0)); w_ = (facing(p, tgt) - th + math.pi) % math.tau - math.pi; th += max(-.42, min(.42, w_))      # 左右の2人は、体と顔を少しカメラの方へ開く
            if nm == "play": dz = .06 * math.sin(t * 7 + i) if fc == "joy" else 0; p = p + V3((-.05, .20, 0)) * (1 - ease(sg(u, CL[0] - .12, CL[0] + CL[1] - .10))) if i == 0 else p; hands = cut_tile(u) if i == 0 else playhand(i, t) if i != 2 or u < 1.2 else (V3((.25 + .03 * math.sin(t * 8), -.74, 1.42)), None)
            if nm == "arrive":
                if u > .55 + .08 * i: tgt = V3((1.9, -.35, 0)); w_ = (facing(p, tgt) - th + math.pi) % math.tau - math.pi; th += max(-.55, min(.55, w_)) * ease(sg(u, .55 + .08 * i, .95 + .08 * i)); hands = (V3((.25 + .05 * math.sin(t * 10 + i), -.74, 1.45)), None) if i in (0, 1, 3) else None      # ふり向いて、手をふる
            if nm == "want" and u > .3: tgt = BACK[(i + 1) % 4]
        elif early:
            j = i - 4; zab = False; sit_ = 0
            if nm == "play" or second: p, th, z = V3((0, 0, -60)), 0, -60; zab = False
            elif nm == "arrive":
                s0 = V3((RXH + .75 + .42 * j, .30, 0)); a = sg(u, .02 + .12 * j, .92 + .15 * j); p = s0.lerp(V3((RXH - .1, .30, 0)), min(1, a / .45)) if a < .45 else V3((RXH - .1, .30, 0)).lerp(ARR[j], (a - .45) / .55); mv = 0 < a < 1; ph = a * 16 + j if mv else None; q = facing(p, ARR[j]) if mv else facing(p, GREET); th = facing(s0, V3((RXH - .1, .30, 0))) if a < .45 else q; z = FL + (.02 * abs(math.sin(a * 16 + j)) if mv else 0); fc = "smile" if u < 2.0 else "joy" if j % 2 else "smile"
                hands = {0: (V3((.255, -.80, .90)), (V3((-.25 - .05 * math.sin(t * 10), -.74, 1.45)) if u > 1.6 else STAND[1])), 1: (V3((.235, -.775, .91)), V3((-.235, -.775, .91))), 2: (V3((.235, -.715, .98)), V3((-.20, -.70, .88))), 3: (V3((.185, -.58, .88)), V3((-.185, -.58, .88)))}[j]
                if not mv: tgt = GREET
            else:
                p = BACK[j]; th = facing(p, TABLE0); z = FL; hands = STAND; tgt = TABLE0; dz = .30; fc = "n" if nm == "watch" else "smile"
                if nm == "watch": p = p + V3((0, -.05 * ease(sg(u, .2, .9)), 0)); dz = .34 + .05 * math.sin(t * 5 + i)
                if nm == "want" and u > .25 + .12 * j: z += .10 * abs(math.sin((u - .25 - .12 * j) * 7)) * (u < 1.8); hands = cheer(i, t) if j % 2 else (cheer(i, t)[0], STAND[1]); fc = "joy" if j % 2 else "smile"; dz = -.05
        elif nm == "two": fc = "smile"; hop = i > 3 and u < .8; z = .25 * math.sin(math.pi * sg(u, .30, .80)) if i > 3 else 0; hands = cheer(i, t) if u > .9 and i % 2 else hands
        elif nm == "swap": p, th, z, hop = between(i, 0, sg(u, .35, d - .10))
        elif nm == "three":      # 1回目 → 2回目 → 3回目（字の図と同じ時刻。timeline.json の three）
            r_ = 1; a = T3A[2] - .55; p, th, z, hop = (*at_seat(i, 1), 0, False) if u < a else between(i, 1, sg(u, a, a + .75)) if u < a + .75 else (*at_seat(i, 2), 0, False)
        elif nm == "team": sw_ = d * .34 + .07 * (i % 4) + .03 * (i // 4); z = .22 * math.sin(math.pi * sg(u, sw_ - .16, sw_ + .22)); hop = 0 < z; fc = "smile" if u > sw_ else "n"; hands = cheer(i, t) if u > sw_ + .2 else hands
        elif nm == "pain":      # 全員で、スコア表をのぞき込んで困る: 前の列は座り、後ろの列は立って
            j = i % 4; zab = False; fc = "worry"
            if i < 4: p = V3(((-.88, -.32, .32, .88)[j], (-1.10, -.82, -.82, -1.10)[j], 0)); z = FL - .52
            else: p = V3(((-.78, -.26, .28, .80)[j], (-.36, -.22, -.22, -.36)[j], 0)); z = FL; sit_ = 0
            th = facing(p, V3((0, -1.55, 0))); tgt = PD if (int(t * .9) + i) % 4 else BACK[(i * 3) % 4] + V3((0, .3, 0)); dz = .36 if (int(t * .9) + i) % 4 else .02
            hands = {0: (V3((.05, -.62, 1.10)), None), 1: STAND, 2: (V3((.06, -.60, 1.12)), None), 3: (V3((.22, -.66, 1.33)), V3((-.22, -.66, 1.33)))}[(i + i // 4) % 4]; hands = None if hands == STAND and i < 4 else hands
        elif nm == "cheer":
            fc = "joy" if (int(t * 1.1) + i) % 3 == 0 else "smile"; hands = (V3((.075, -.575, .97)), V3((-.075, -.575, .97))); dz = .26
            if (i in (0, 1) and u > .8) or (i in (2, 3) and u > 1.7): hands = (V3((.25 + .03 * math.sin(t * 9 + i), -.74, 1.45)), V3((-.075, -.575, .97))); dz = 0; tgt = TC[0]
        elif nm == "ap_end":      # 優勝の2人は前で万歳、ほかの6人は後ろで手をふる・拍手する。全員が笑顔
            zab = False; sit_ = 0; z = FL + .06 * abs(math.sin(u * 5 + i)); th = math.pi; fc = "joy" if i in (0, 4) or i % 2 else "smile"
            if i in (0, 4): p = V3((-.32 if i == 0 else .32, -2.15, 0)); hands = cheer(i, t)
            else: j = [1, 2, 3, 5, 6, 7].index(i); p = V3((-1.0 + j * .40, -1.15, 0)); c_ = .020 + .075 * abs(math.sin(t * 9 + i)); hands = (V3((c_, -.545, 1.06)), V3((-c_, -.545, 1.06))) if j % 2 else cheer(i, t)
        elif nm == "clap":      # 赤チーム（A・E）が前で万歳、ほかの6人が拍手
            zab = False; sit_ = 0; z = FL
            if i in (0, 4): p = V3((-.30 if i == 0 else .30, -2.05, 0)); th = math.pi; hands = cheer(i, t); z += .09 * abs(math.sin(u * 5.5 + i)); fc = "joy"
            else: j = [1, 2, 3, 5, 6, 7].index(i); p = V3((-1.0 + j * .40, -1.05 - .34 * (abs(j - 2.5) / 2.5) ** 2, 0)); th = math.pi; c_ = .020 + .075 * abs(math.sin(t * 9 + i)); hands = (V3((c_, -.545, 1.06)), V3((-c_, -.545, 1.06))); fc = "smile" if j % 2 else "joy"; tgt = V3((0, -2.6, 0))
        B = put_person(i, p, th, z, sit_ if not hop else .5, ph, cheer(i, t) if hop and nm != "team" else hands or None); face_(i, fc); B["head"].rotation_euler[2] = math.radians(wob)
        if tgt is not None: look(i, p, th, tgt, dz, .62 if nm == "play" else 1.15)
        elif dz: B["head"].rotation_euler[0] += dz
        if zab and not hop and p.z > -50 and nokot: ZB[i].location = V3((p.x, p.y, FL + .035)); ZB[i].rotation_euler = (0, 0, th)
    if nm == "pain": wr = V3((.05 * math.sin(t * 7), .10 + .012 * math.sin(t * 21), 0)); PEN.location = PD + V3((.19, -.03, .268)) + wr; PEN.rotation_euler = (math.radians(-28), math.radians(30), 0)
    if nm == "play" and not cut:      # どアップ → 引き
        q_ = ease(sg(u, CL[0], CL[0] + CL[1])); PULL[0] = q_; a_wide = V3(A[0]); a_ = tuple(tuple(x + (y - x) * q_ for x, y in zip(CLOSE[j], A[j])) for j in (0, 1)); A = B_ = (*a_, CLOSE[2] + (A[2] - CLOSE[2]) * q_); fs = 2.8 + 2.8 * q_
    a, b = V3(A[0]).lerp(V3(B_[0]), k), V3(A[1]).lerp(V3(B_[1]), k);
    if nm == "play" and not cut: a = V3(CLOSE[0]) * (1 - q_) ** 2 + V3((.62, -1.95, 2.15)) * 2 * q_ * (1 - q_) + a_wide * q_ ** 2      # 引く時は、手前の人の頭の上を回る（まっすぐ引くと、頭の中を通って真っ黒になる）
    cam.location = a; cam.rotation_euler = ((0, 0, math.pi / 2) if top else (b - a).to_track_quat("-Z", "Y").to_euler()); cam_data.lens = (A[2] + (B_[2] - A[2]) * k) * (WIDE / .90 if top else WIDE); cam_data.dof.focus_distance = (b - a).length; cam_data.dof.aperture_fstop = fs
    if top: cam.location = V3((-1.25, 0, a.z))      # 真上の絵は、カメラを90度回して2卓を左右に並べ、画面の中ほどより少し下に置く（上に8×8の表）
    bpy.context.view_layer.update(); return nm
_i3 = [s_[0] for s_ in SHOTS].index("three"); T3D = TS[_i3 + 1] - TS[_i3]; T3A = (-9.0, 0.0, T3D * .45)      # 1回目は swap の場面で見せる。2回目・3回目の席に着く時刻
def heads():
    from bpy_extras.object_utils import world_to_camera_view as wc; o = {}
    for i in range(8):
        v = wc(sc, cam, PEOPLE[NM[i]]["body"]["head"].matrix_world.translation)
        if v.z > 0: o["ABCDEFGH"[i]] = [round(v.x, 3), round(1 - v.y, 3)]
    return o
from framefit import Fit      # 端が切れても、人と字が途中で切れない画角（全動画に共通）
FIT = Fit(sc, cam, PEOPLE); SEGF = []
for i, s_ in enumerate(SHOTS): e_ = [TS[i]] + [TS[i] + (TS[i + 1] - TS[i]) * c_[0] for c_ in CUT2.get(s_[0], ())] + [TS[i + 1]]; SEGF += [(s_[0] + (str(j) if j else ""), e_[j], e_[j + 1]) for j in range(len(e_) - 1)]
F4, B4, ALL8 = tuple(NM[:4]), tuple(NM[4:]), tuple(NM); FITO = {"home": dict(must=F4), "play": dict(must=F4), "arrive": dict(must=B4, free=F4), "arrive1": dict(must=F4, free=B4), "swap": dict(free=ALL8), "three": dict(free=ALL8), "cheer": dict(must=F4), "ap_end": dict(must=ALL8, top=.432), **{k: dict(must=ALL8) for k in ("watch", "want", "two", "team", "pain", "clap")}}
from onaji import Modosu; MD = Modosu(PEOPLE, (), globals()); pose2 = MD.wrap(pose2)      # どの順に描いても、同じ秒は同じ絵にする（毎コマ、始めの形に戻してから作る。onaji.py）
from onaji import nameraka; pose2 = nameraka(pose2, PEOPLE, lambda t: next(((a, b) for _, a, b in SEGF if a <= t < b), SEGF[-1][1:]), set_limb, pose_body, k30=lambda a: 6 if any(q[0] == "team" and abs(q[1] - a) < 1e-6 for q in SEGF) else 3, skip=lambda nm, u: ("c0",) if nm == "play" and u < CL[0] + CL[1] + .3 else ())      # 手・足・顔の向きの切り替わりを、前後0.1秒（全員が1人ずつ着替えて跳ぶ team だけ0.2秒）でつなぐ（牌を持つ手だけは、そのまま）
PL_ = [q for q in SEGF if q[0] == "play"]
if arg("--fit_only", "0/")[:2] == "0/": FIT.plan(PL_, pose2, OUT, FITO, at=(.58, .70, .84, .97))      # play は、引き終わった絵だけで決める（どアップを混ぜると、人が小さくなりすぎる）
FIT.plan([q for q in SEGF if q not in PL_] if arg("--fit_only", "") else SEGF, pose2, OUT, FITO, part=arg("--fit_only", ""))
if arg("--fit_only", ""): sys.exit(0)
def fit_apply(t):
    """画角の直しをかける。play のどアップの間は直さず、引くのに合わせて少しずつかける"""
    L_ = cam_data.lens; key = FIT.apply(t)
    if key == "play" and PULL[0] < 1: q = PULL[0]; cam_data.lens = L_ + (cam_data.lens - L_) * q; cam_data.shift_x *= q; cam_data.shift_y *= q; bpy.context.view_layer.update()
def shot(t): nm = pose2(t); fit_apply(t); return nm
NF2 = int(TS[-1] * FPS); nm2i = {s_[0]: i for i, s_ in enumerate(SHOTS)}; only = arg("--frames", "")
todo = eval(only, {"range": range, "NF": NF2, "S": lambda k, u=.6: int((TS[nm2i[k]] + (TS[nm2i[k] + 1] - TS[nm2i[k]]) * u) * FPS)}) if only else range(NF2)
json.dump(dict(fps=FPS, shots=[dict(key=s_[0], t=[TS[i], TS[i + 1]]) for i, s_ in enumerate(SHOTS)], three=T3A), open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
import koma; koma.hon(arg, OUT, FPS, todo, shot, lambda: {**heads(), "_cut": FIT.cut()}, lambda: bodies_check(PEOPLE))      # --onaji・--yure（描く前の確かめ）と、--times（本番）は、ここで終わる
for f in ([todo] if isinstance(todo, int) else todo):
    fp = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(fp): continue
    t0 = time.time(); nm = shot(f / FPS); json.dump({**heads(), "_cut": FIT.cut()}, open(fp[:-4] + ".json", "w")); bodies_check(PEOPLE); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, nm, round(time.time() - t0, 1), flush=True)
print("DONE", flush=True)

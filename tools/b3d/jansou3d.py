# -*- coding: utf-8 -*-
"""「雀荘の仕組み」の3D動画（2026-12-21 ユーザーの依頼「もっと画期的な動画を。雀荘の仕組みとかの解説で」）。scene.py --scene jansou から読む。
見せ方の芯: **カメラを1度も切らない1本撮り**。卓の下（透けて見える機械）→ 店の外へ引く → お客さんと一緒に入る → フリー・店員・セット →
  卓の真ん中の穴から、落ちる牌と一緒に機械の中へ → ドラム・磁石・吸い込み口・山 → 積み上がった山と一緒に卓の上へ → 天井を抜けて店全体
牌136枚の落ちる・混ざる動きは物理計算（jansou_sim.py の npz）。台本と事実の元は jansou_voice.py。
卓の機械は、どのメーカーの実物でもない「しくみの模型」（吸い込み口4つ・17枚2段・牌2組は資料どおり。部品の形は分かりやすく作ったもの）。
座る人は架空（名前なし・チームの柄なし）。店の名前・実在の看板・お金の話は入れない。
  PH_CACHE=… CZ_FONT=… <bpy> scene.py --scene jansou --tex tiles --voice voice.json --sim sim.npz --size 540x960 --samples 16 --fps 30 --frames … --out …
"""
import numpy as np
from mathutils import Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jansou_sim as JS
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "towns3d.py"), encoding="utf-8").read(), "towns3d.py", "exec")); kit()
FONT = os.environ.get("CZ_FONT", "")
def text3d(name, txt, loc, size, m, rot=(math.radians(90), 0, 0), ext=.02, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = txt; cu.size = size * 1.0; cu.extrude = ext; cu.align_x = align; cu.align_y = "CENTER"
    if "雀" in txt: cu.offset = -.0008 * size      # 「雀」は、右上の線の面が張られず、箱のように穴があく。ほんの少しだけ細らせると、「麻」も「雀」も全部張られる（太らせると「麻」が欠ける。2026-12-24）
    if FONT: cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    o = bpy.data.objects.new(name, cu); add(o); o.location = loc; o.rotation_euler = rot; cu.materials.append(m); return o
def ease(k): k = max(0., min(1., k)); return k * k * (3 - 2 * k)
def sg(t, a, b): return max(0., min(1., (t - a) / (b - a)))
V3 = Vector; rj = random.Random(3)
FAST = "--fastset" in sys.argv      # 機械の中だけを確かめるとき（店・人を組まない）

# ================= 時間 =================
VO = json.load(open(arg("--voice", ""), encoding="utf-8"))
KEYS = ["hook", "title", "free", "member", "set", "hand", "drop", "drum", "magnet", "suck", "flip", "reject", "stack", "wait", "two", "rise", "outro"]
VL = [sum(d for _, d in L) + .08 * (len(L) - 1) for L in VO]
LEAD = {"title": .9, "rise": 1.0, "hook": .25, "outro": .7}; TAIL = {"title": .5, "rise": 1.9, "outro": 2.6, "suck": .5, "stack": .5, "member": .5, "free": .5}
T0 = [0.0]
for i, k in enumerate(KEYS): T0.append(T0[-1] + VL[i] + LEAD.get(k, .12) + TAIL.get(k, .3))
T_END = T0[-1]; NF = int(math.ceil(T_END * FPS)); TI = {k: T0[i] for i, k in enumerate(KEYS)}; TE = {k: T0[i + 1] for i, k in enumerate(KEYS)}

# ================= 材質 =================
XRAY = []      # (物, はじめの材質の alpha の口)
def xmat(name, color, rough=.4, metal=0.0, edge="#8FE3FF", ek=.55):
    """透けて見える材質。alpha=1 で普通・小さくすると中が見え、ふち（斜めから見た所）だけ青白く残る"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m); bs.inputs["Base Color"].default_value = hexc(color); bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = hexc(edge); em.inputs[1].default_value = ek
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .18; g = nt.nodes.new("ShaderNodeMixShader"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "XA"
    sc_ = nt.nodes.new("ShaderNodeMath"); sc_.operation = "MULTIPLY"; sc_.inputs[1].default_value = .55; nt.links.new(lw.outputs["Facing"], sc_.inputs[0]); nt.links.new(sc_.outputs[0], g.inputs["Fac"])
    nt.links.new(tr.outputs[0], g.inputs[1]); nt.links.new(em.outputs[0], g.inputs[2]); nt.links.new(g.outputs[0], mx.inputs[1]); nt.links.new(bs.outputs[0], mx.inputs[2]); mx.inputs["Fac"].default_value = 1.0
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); return m
def set_x(m, a): m.node_tree.nodes["XA"].inputs["Fac"].default_value = a
BODYM = xmat("tb_body", "#E9E4D8", .35, ek=.4); BODYD = xmat("tb_case", "#23282D", .45); FELTM = xmat("tb_felt", "#178A8C", .95, ek=.35); DRUMM = xmat("tb_drum", "#AEB6BD", .28, .9, ek=.8); RIMM = pmat("tb_rim", "#F7F3EA", .4, .04)
STEEL = pmat("mc_steel", "#AEB6BD", .28, .12, 12, 0, metal=.9); DARKS = pmat("mc_dark", "#30363C", .4, .15, 12, 0, metal=.6); RUBBER = pmat("mc_rubber", "#17191B", .75, .1); ORNG = pmat("mc_orange", "#E75620", .4, .06)
COPPER = pmat("mc_copper", "#C77B3C", .3, .1, 10, 0, metal=.9); PCB = pmat("mc_pcb", "#0F5A3C", .45, .2, 30); BRASS = pmat("mc_brass", "#D2A544", .3, .1, 10, 0, metal=.9); MAGR = glow("mc_magr", "#FF3B2F", 2.2); MAGB = glow("mc_magb", "#2F7BFF", 2.2)
LEDG = glow("mc_ledg", "#3CFF9A", 6); LEDR = glow("mc_ledr", "#FF4030", 6); WARM = glow("rm_warm", "#FFD9A0", 5); CYAN = glow("mc_cyan", "#6FE0FF", 2.5)
def clear_mat(name, col="#CDEBF5", a=.10):
    m = xmat(name, col, .05, 0, "#BFEFFF"); set_x(m, a); return m
ACRY = clear_mat("mc_acryl")

# ================= 全自動卓（主役・原点） =================
WY = JS.WY; ZW = JS.ZW; HALF = 17 * TW / 2; Q180 = Quaternion((1, 0, 0), math.pi)
def Rz(s): return Quaternion((0, 0, 1), s * math.pi / 2)
def ring_mesh(name, r0, r1, z, m, half=None, seg=64):
    """丸い穴のあいた板（half があれば外は四角）"""
    V = []; F = []
    for a in range(seg):
        t = math.tau * a / seg; c, s = math.cos(t), math.sin(t); V.append((r0 * c, r0 * s, z))
        k = half / max(abs(c), abs(s)) if half else r1; V.append((k * c, k * s, z))
    for a in range(seg): b = (a + 1) % seg; F.append((2 * a, 2 * a + 1, 2 * b + 1, 2 * b))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); o = bpy.data.objects.new(name, me); add(o); return o
def lathe(name, m, prof, parent=None, seg=64, gap=None):
    """回転体の面。prof＝(半径, 高さ) の列・gap(角度)＝True の所は面を張らない"""
    V = [(r * math.cos(math.tau * a / seg), r * math.sin(math.tau * a / seg), z) for r, z in prof for a in range(seg)]; F = [(i * seg + a, i * seg + (a + 1) % seg, (i + 1) * seg + (a + 1) % seg, (i + 1) * seg + a) for i in range(len(prof) - 1) for a in range(seg) if not (gap and gap(math.tau * (a + .5) / seg))]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); add(o); o.parent = parent; return o
FINS = {}
def drum_build(tag, C, detail=True):
    """牌を混ぜる皿（真ん中が高い円すい）と、逆に回る3枚の羽根。形は jansou_sim.py の計算と同じ。まわりの透明の壁は動かない"""
    e = bpy.data.objects.new("drum" + tag, None); add(e); e.location = C + V3((0, 0, JS.DRUM["z"])); R1, SL = JS.DRUM["r1"], JS.DRUM["slope"]
    lathe("dr_a" + tag, DRUMM, [(.02, SL * (R1 - .02)), (R1, 0), (R1 + .004, .004), (R1 + .004, -.030), (.05, -.030)], e)
    n = 24 if detail else 8
    for q in range(n): a = math.tau * q / n; bbox(f"dr_mark{tag}{q}", (.030, .005, .0012), V3((math.cos(a) * .215, math.sin(a) * .215, SL * (R1 - .215) + .0004)), STEEL if q % 3 else BRASS, (0, math.atan(SL), a), e, r=.05)      # 皿の印（回っているのが分かる）
    if detail:
        for q in range(48): a = math.tau * q / 48; bbox(f"dr_tooth{tag}{q}", (.014, .012, .016), V3((math.cos(a) * (R1 + .008), math.sin(a) * (R1 + .008), -.022)), DARKS, (0, 0, a), e, r=.05)
    f = bpy.data.objects.new("fin" + tag, None); add(f); f.location = C + V3((0, 0, JS.DRUM["z"])); FINS[tag] = f; zh = JS.DRUM["hub"]
    hz = zh + .004 + JS.DRUM["hub_h"] / 2; ch = JS.DRUM["cap_h"]; cyl_p("fn_hub" + tag, .045, JS.DRUM["hub_h"], V3((0, 0, zh + .004)), DARKS, f); lathe("fn_hub2" + tag, ORNG, [(.046, hz - .001), (.044, hz + .004), (.019, hz + ch), (.0, hz + ch)], f, 32)      # 上は円すい（牌が乗って残らない）
    for q in range(3): a = math.tau * q / 3; bbox(f"fn_{tag}{q}", (.130, .010, JS.DRUM["fin_h"]), V3((math.cos(a) * .105, math.sin(a) * .105, JS.DRUM["fin_z"])), ORNG, (0, math.atan(SL), a), f, r=.12)
    gp = lambda a: abs((a - math.pi / 4) % (math.pi / 2) - 0) < .17 or abs((a - math.pi / 4) % (math.pi / 2) - math.pi / 2) < .17      # 吸い込み口の所は、壁をあける
    w = lathe("dr_b" + tag, ACRY, [(R1 + .010, .012), (R1 + .010, .034)], None, 72); w2 = lathe("dr_c" + tag, ACRY, [(R1 + .010, .034), (R1 + .010, .112)], None, 72, gp); w.location = w2.location = C + V3((0, 0, JS.DRUM["z"])); STILL_[tag] = [w, w2, f]
    return e
STILL_ = {}
def cyl_p(name, r, h, loc, m, parent=None, rot=(0, 0, 0)):
    o = _obj(name, _mesh("cyl", m), parent); o.location = loc; o.scale = (r, r, h); o.rotation_euler = rot; return o
CASE = []; MLS = []; PLATES = []; TRAYS = []; WHEELS = []; RIBS = []; PUSHERS = []; LID = None; GEAR2 = None
carry = lambda u: (lambda p, q: (V3(p), Quaternion(q)))(*JS.carry(u))      # 磁石のローラー → ベルト → 角（席0の側）の、牌の道
CPR = V3(JS.CP); EVR = V3(JS.Ev); NBLT, BDIR = V3(JS.NB), V3(JS.DB); STN = V3(JS.ST); HSQ = JS.HOLE
SEG7 = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g"}
def seg7(name, txt, loc, h, m, parent, align=1):
    """数字の表示（7本の線）。align: 1＝右ぞろえ・0＝真ん中"""
    w, t = h * .50, h * .13; adv = w + h * .22; V = []; F = []; W_ = adv * len(txt) - h * .22; x0 = -W_ if align else -W_ / 2
    S_ = dict(a=(0, 1, 1), g=(0, .5, 1), d=(0, 0, 1), f=(0, .5, 0), e=(0, 0, 0), b=(1, .5, 0), c=(1, 0, 0))
    for c in txt:
        for k in SEG7[c]:
            x, y, hor = S_[k]; g = t * .22; b = len(V)
            if hor: xa, xb, ya, yb = x0 + t * .5 + g, x0 + w - t * .5 - g, y * (h - t), y * (h - t) + t
            else: xa = x0 + x * (w - t); xb = xa + t; ya = y * (h - t) + t * .5 + g; yb = ya + h / 2 - t * .5 - 2 * g
            sk = (ya + yb) / 2 * .12; V += [(xa + ya * .12 if not hor else xa + sk, ya, 0), (xb + ya * .12 if not hor else xb + sk, ya, 0), (xb + yb * .12 if not hor else xb + sk, yb, 0), (xa + yb * .12 if not hor else xa + sk, yb, 0)]; F.append((b, b + 1, b + 2, b + 3))
        x0 += adv
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); o = bpy.data.objects.new(name, me); add(o); o.location = loc; o.parent = parent; return o
SCORES = ("40200", "31300", "3300", "25200") if SCENE == "chip" else ("40200", "17500", "25100", "17200")      # チップの動画は、席2の人がラス。
# 卓に出る点数（席0から反時計回り。アプリの画面 in0〜in4 と同じ数字）
LEDA = glow("mc_leda", "#FFB03A", 4.2); STICKW = pmat("mc_stick", "#F6F3EA", .35, .03); CLEARD = clear_mat("mc_dicecase", a=.12); LCDB = pmat("mc_lcd", "#0B0D0F", .22, .03)
# 卓のわくと側面（2026-12-23 ユーザーの指定）: わくの上は平らで、四すみが丸い。その外は、打つ人の方へ向いた**斜めの側面**が、角まで1つづきに回る。**点数の表示と、そのすぐ下の点棒箱は、側面を掘って埋めこむ**（ぶら下げない・板を貼らない）。色も側面とそろえる（side_tone）。わくの上は、席ごとに右手側の **起家札のくぼみ**（kicha_seat）だけ。ボタンはわくに付けない（次の局のボタンは真ん中の台にある）
FR_IN, FR_OUT, FR_H, FR_R, FR_RO = .370, .450, .133, .048, .010      # 内のふち・平らな所の外・内がわの厚み・四すみの丸み・上のふちの丸み
SIDE_A, SIDE_L = math.radians(47), .172; S_C, S_S = math.cos(SIDE_A), math.sin(SIDE_A); SD0 = (FR_OUT + FR_RO * S_S, TOP - FR_RO * (1 - S_C))      # 側面の傾き（水平から）・斜めの長さ・上の端（真ん中からの距離, 高さ）
WINS, BOXS = (.300, .072, .014, .0030), (.354, .060, .012, .0170); WIN_V, BOX_V = .048, .128      # 表示の窓・点棒箱の（幅, 高さ, 角の丸み, 深さ）・側面の上の端から真ん中まで
KICS = (.066, .042, .006, .0035); KIC_AT = (.270, -.412)      # 起家札のくぼみ・その場所（席から見て右手側の、わくの上）
BODYK = xmat("tb_bodyk", "#B9B2A3", .45, ek=.4); LCDS = pmat("mc_lcds", "#14110F", .16, .02)
def side_tone(col):
    """点棒箱の内がわ・表示のふち＝側面と同じ色を少し濃く、表示の窓＝同じ色のごく暗いガラス。側面（BODYM）の色を変えたら、これも呼ぶ"""
    c = hexc(col)
    for m, k, a in ((BODYK, (.60, .57, .52), 0), (LCDS, (.030, .028, .026), .004)):
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                for l in list(n.inputs["Base Color"].links): m.node_tree.links.remove(l)
                n.inputs["Base Color"].default_value = (*[c[q] * k[q] + a for q in range(3)], 1)
side_tone("#E9E4D8")
def rr_pts(w, h, r, K=6):
    """角の丸い四角の輪（左回り）"""
    return [(sx * (w / 2 - r) + r * math.cos(math.radians(a0 + 90 * q / K)), sy * (h / 2 - r) + r * math.sin(math.radians(a0 + 90 * q / K))) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in range(K + 1)]
def _mk(nm, V, F, mts, mi=None, nrm=None, parent=None, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(nm); me.from_pydata([tuple(v) for v in V], [], F); [me.materials.append(m) for m in mts]
    for k, p_ in enumerate(me.polygons): p_.use_smooth = nrm is not None; p_.material_index = mi[k] if mi else 0
    if nrm: me.normals_split_custom_set_from_vertices([tuple(V3(v).normalized()) for v in nrm])
    o = bpy.data.objects.new(nm, me); add(o); o.parent = parent; o.location = loc; return o
def frame_mesh(name, m, C):
    """四すみまで1つづきのわくと側面。4つの辺の平らな所（わくの上・側面）は、穴のあいた板（holed）で張る"""
    K = 12; n = 4 * (K + 1); P = [(FR_IN, TOP - FR_H, .003, (-1, 0)), (FR_IN, TOP - .003, .003, (-1, .1)), (FR_IN + .004, TOP, .005, (-.1, 1))]
    P += [(FR_OUT + FR_RO * math.sin(a), TOP - FR_RO * (1 - math.cos(a)), None, (math.sin(a), math.cos(a))) for a in (SIDE_A * q / 5 for q in range(6))]; i0 = len(P) - 1; S1 = (SD0[0] + SIDE_L * S_C, SD0[1] - SIDE_L * S_S); r2 = .007; c2 = (S1[0] - r2 * S_S, S1[1] - r2 * S_C)
    P += [(c2[0] + r2 * math.sin(a), c2[1] + r2 * math.cos(a), None, (math.sin(a), math.cos(a))) for a in (SIDE_A + (math.pi - SIDE_A) * q / 7 for q in range(8))] + [(.405, c2[1] - r2, .03, (0, -1)), (FR_IN, TOP - FR_H, .003, (0, -1))]
    V = []; N = []
    for h, z, r, (nh, nz) in P:
        r = FR_R + h - FR_OUT if r is None else r
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for q in range(K + 1): a = math.radians(a0 + 90 * q / K); V.append((sx * (h - r) + r * math.cos(a), sy * (h - r) + r * math.sin(a), z)); N.append((nh * math.cos(a), nh * math.sin(a), nz))
    F = [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(len(P) - 1) for k in range(n) if not (i in (2, i0) and k % (K + 1) == K)]; return _mk(name, V, F, [m], None, N, None, C)
def holed(name, outer, holes, m, parent):
    """穴のあいた平らな板。outer＝外の角・holes＝穴の輪の列"""
    from mathutils.geometry import tessellate_polygon
    L = [outer] + holes; V = [V3((x, y, 0)) for q in L for x, y in q]; F = [tuple(t) if (V[t[1]] - V[t[0]]).cross(V[t[2]] - V[t[0]]).z > 0 else tuple(t)[::-1] for t in tessellate_polygon([[V3((x, y, 0)) for x, y in q] for q in L])]; return _mk(name, V, F, [m], None, None, parent)
def cover(name, b, x, y, m, parent):
    """穴をふさぐふた（ふだんは出さない。表示・点棒箱・起家札がまだ無い、昔の卓の絵で使う）"""
    R = rr_pts(b[0] + .001, b[1] + .001, b[2]); o = _mk(name, [(x + u, y + v, .0002) for u, v in R], [tuple(range(len(R)))], [m], None, None, parent); o.hide_render = True; return o
KIC = {}; KICF = None      # 起家札: 卓ごとの {"東": [物], "南": [物]}
def kicha_seat(tag, s, e, m, card):
    """わくの上の平らな板と、起家札のくぼみ。card＝この席に起家札を置く（起家の席だけ。卓に1枚。東場は「東」・南場は「南」を上にする）"""
    global KICF
    g = bpy.data.objects.new(f"tkig{tag}{s}", None); add(g); g.parent = e; g.location = (0, 0, TOP); a, b, h = FR_IN - .001, FR_OUT - FR_R, FR_IN + .004; kx, ky = KIC_AT; holed(f"tf{tag}t{s}", [(-b, -FR_OUT), (b, -FR_OUT), (a, -h), (-a, -h)], [[(kx + x, ky + y) for x, y in rr_pts(*KICS[:3])]], m, g); cover(f"tcvk{tag}{s}", KICS, kx, ky, m, g)
    p = pocket(f"tkic{tag}{s}", KICS, 0, [(0, 0, 0), (.0006, .0003, 0), (.0012, KICS[3], 0)], [BODYK], g); p.location = (kx, ky, 0)
    if not card: return
    KICF = KICF or (pmat("mc_kice", "#CDEAF1", .35, .02), pmat("mc_kics", "#F8D8C6", .35, .02), pmat("mc_kict", "#17323A", .4, .02)); z = .0052; bbox(f"tkip{tag}", (.0600, .0360, .0085), V3((kx, ky, z - .00425)), M_WHITE, parent=g, r=.12); KIC[tag] = {}
    for q, c in enumerate("東南"): f = bbox(f"tkip{tag}f{q}", (.0540, .0300, .0008), V3((kx, ky, z)), KICF[q], parent=g, r=.4); w = text3d(f"tkip{tag}w{q}", c, V3((kx, ky, z + .0006)), .088, KICF[2], (0, 0, 0), .0003); w.parent = g; KIC[tag][c] = [f, w]
    kicha(tag, "東")
def kicha(tag, c):
    for q, L in KIC.get(tag, {}).items():
        for o in L: o.hide_render = q != c
def side_plate(tag, s, e, m):
    """1辺の側面。中の座標は、x＝右・y＝面を上る向き（0＝上の端）・z＝打つ人の方へ出る向き。表示の窓と点棒箱の穴をあけて張る。tcvw / tcvb＝穴をふさぐふた（表示や点棒箱がまだ無い、昔の卓の絵で使う）"""
    g = bpy.data.objects.new(f"tslp{tag}{s}", None); add(g); g.parent = e; g.location = (0, -SD0[0], SD0[1]); g.rotation_euler = (SIDE_A, 0, 0); X = FR_OUT - FR_R; holed(f"tf{tag}p{s}", [(-X, -SIDE_L), (X, -SIDE_L), (X, 0), (-X, 0)], [[(x, y - v) for x, y in rr_pts(*b[:3])] for b, v in ((WINS, WIN_V), (BOXS, BOX_V))], m, g); cover(f"tcvw{tag}{s}", WINS, 0, -WIN_V, m, g); cover(f"tcvb{tag}{s}", BOXS, 0, -BOX_V, m, g)
    return g
def pocket(name, b, v, prof, mts, g):
    """側面の穴から奥へ入る、角の丸いくぼみ。prof＝(内へ寄せる量, 深さ, その下の面の材質)"""
    R = [[(x, y - v, -z) for x, y in rr_pts(b[0] - 2 * d, b[1] - 2 * d, max(.002, b[2] - d))] for d, z, _ in prof]; n = len(R[0]); F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(R) - 1) for k in range(n)]; mi = [prof[i][2] for i in range(len(R) - 1) for _ in range(n)]
    o = _mk(name, [p_ for r in R for p_ in r], F + [tuple(range((len(R) - 1) * n, len(R) * n))], mts, mi + [prof[-1][2]], None, g); [setattr(p_, "use_smooth", True) for p_ in o.data.polygons]; o.data.set_sharp_from_angle(angle=math.radians(35)); return o
SCORE_AT = ((0, -.0270, .0255, 0), (.0930, -.0080, .0180, 1), (0, .0095, .0180, 1), (-.0930, -.0080, .0180, 1))      # 手前＝自分・右＝下家・上＝対面・左＝上家（x, 字の下の端, 高さ, 色）
def score_panel(tag, s, g):
    """手元の表示: 側面に埋めた窓に、4人全員の点数。まん中の手前に自分（大きく・だ円で囲む）、上に対面、左に上家、右に下家"""
    d = WINS[3]; pocket(f"tdsp{tag}{s}", WINS, WIN_V, [(0, 0, 0), (.0008, .0003, 0), (.0046, d - .0004, 0), (.0050, d, 1)], [BODYK, LCDS], g); z = -d + .0005
    for k, (dx, dy, h, c) in enumerate(SCORE_AT): seg7(f"tled{tag}{s}{k}", SCORES[(s + k) % 4], V3((dx, dy - WIN_V, z)), h, LEDR if c else LEDA, g, 0)
    _mk(f"tled{tag}{s}o", [(r * math.cos(a) * .060, r * math.sin(a) * .0170 - .0143 - WIN_V, z) for r in (1, .965) for a in (math.tau * q / 40 for q in range(40))], [(q, (q + 1) % 40, 40 + (q + 1) % 40, 40 + q) for q in range(40)], [M_WHITE], None, None, g)
import tenbo
TENBO = ((10000, 1, "#D8322B"), (5000, 2, "#F5C400"), (1000, 4, "#1F6FD1"), (500, 1, "#16A05A"), (100, 5, "#F2F2EE")); TSLOT = ((0, 0), (0, 1), (1, 0), (2, 0), (3, 0))      # 25,000点の持ち方（2026-12-24 ユーザーの指定: 赤1・黄2・青4・緑1・白5）。箱の左から: 点数・本数・色。TSLOT＝（何番目のしきり, 何段目から）＝赤と黄は同じしきり（色と点の模様は scene.py の s2_sticks・サイトの道具図鑑と同じ）
def point_box(tag, s, g):
    """点棒箱（点数の表示のすぐ下）: 側面を掘った、上があいた箱。10,000点と5,000点・1,000点・500点・100点の点棒が、4つに分けて寝かせてある"""
    W_, H_, _, d = BOXS; pocket(f"tbox{tag}{s}", BOXS, BOX_V, [(0, 0, 0), (.0008, .0003, 0), (.0018, .0016, 0), (.0022, d - .0025, 0), (.0045, d, 0)], [BODYK], g); wi = W_ - .0044
    for k in (1, 2, 3): bbox(f"tbox{tag}{s}w{k}", (.0030, H_ - .0040, d - .0030), V3(((k - 2) * wi / 4, -BOX_V, -d + (d - .0030) / 2)), BODYK, parent=g, r=.2)
    dot = pmat("mc_tdot", "#FFFFFF", .4, .02); dgr = pmat("mc_tdotg", "#9EA3A3", .4, .02)
    assert sum(map(int, SCORES)) in (100000, 99000, 98000, 97000, 96000), "4人の点数の合計が 100,000点ではない"
    for k, ((v, _, c), n) in enumerate(zip(TENBO, tenbo.kazu(SCORES[s]))):      # 本数は、この席の点数の表示から（tenbo.py）
        j0 = TSLOT[k][1] if k != 1 else tenbo.kazu(SCORES[s])[0]      # 黄は、赤の下から
        xx = (TSLOT[k][0] - 1.5) * wi / 4; mt = pmat(f"mc_tb{v}", c, .32, .03)
        for j in range(n):
            y = -BOX_V + ((j + j0) % 5 - 2) * .0113; dz = (j + j0) // 5 * .0052; bbox(f"tbox{tag}{s}s{k}{j}", (.078, .0086, .0052), V3((xx, y, -d + .0030 + dz)), mt, parent=g, r=.35)
            for q, dx in enumerate({10000: (-.010, 0, .010), 5000: (-.010, 0, .010), 1000: (0,), 500: (-.012, -.006, 0, .006, .012), 100: (-.0075, -.0025, .0025, .0075)}[v]): fsphere(f"tbox{tag}{s}d{k}{j}{q}", .0024 if v == 1000 or (v >= 5000 and q == 1) else .0014, V3((xx + dx, y, -d + .0058 + dz)), dgr if v == 100 else dot, (1, 1, .3), g)
def die(name, a, loc, rz, parent, faces=(1, 2, 3)):
    """サイコロ。faces＝上・手前・右の目"""
    e = bpy.data.objects.new(name, None); add(e); e.parent = parent; e.location = loc; e.rotation_euler = (0, 0, rz); bbox(name + "b", (a, a, a), V3((0, 0, 0)), M_WHITE, parent=e, r=.14); g = .27 * a
    PT = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
    for q, v in enumerate((faces[0], faces[1], faces[2], 7 - faces[1], 7 - faces[2])):
        for j, (u, w) in enumerate(PT[v]): h = a / 2 + .0001; u, w = u * g, w * g; p, sc_ = ((u, w, h), (1, 1, .12)) if q == 0 else ((u, -h, w), (1, .12, 1)) if q == 1 else ((h, u, w), (.12, 1, 1)) if q == 2 else ((u, h, w), (1, .12, 1)) if q == 3 else ((-h, u, w), (.12, 1, 1)); fsphere(f"{name}p{q}{j}", a * (.17 if v == 1 else .10), V3(p), M_RED if v == 1 else RUBBER, sc_, e)
    return e
def center_unit(tag, C, full=True):
    """卓の真ん中の四角い台: 辺ごとにリーチ棒のみぞ・真ん中に透明なケース入りのサイコロ（5と4＝9。配牌の切れ目と合わせてある）。4回まわすと同じ形"""
    L = bpy.data.objects.new("lid" + tag, None); add(L); L.location = C; H = HSQ
    # サイコロは台の中に**埋まっている**（2026-12-23 ユーザーの指定。上に飛び出したケースにしない）: 台の真ん中を掘って、口に透明の板を平らにはめる
    W2 = 2 * H - .070; DW = (.092, .092, .016, .0225); dq = rr_pts(*DW[:3])
    holed("lid1" + tag, rr_pts(2 * H, 2 * H, .006), [dq], DARKS, L).location = (0, 0, .004); holed("lid2" + tag, rr_pts(W2, W2, .010), [dq], LCDB, L).location = (0, 0, .011)
    for nm_, w_, z_, h_, r_, mt_ in (("lid1", 2 * H, .004, .016, .006, DARKS), ("lid2", W2, .011, .007, .010, LCDB)): R = rr_pts(w_, w_, r_); n_ = len(R); o = _mk(f"{nm_}{tag}s", [(x, y, z) for z in (z_, z_ - h_) for x, y in R], [(k, n_ + k, n_ + (k + 1) % n_, (k + 1) % n_) for k in range(n_)], [mt_], None, None, L)
    bq = holed(f"lid1{tag}b", rr_pts(2 * H, 2 * H, .006), [dq], DARKS, L); bq.location = (0, 0, -.012)
    for s in range(4):
        q = Rz(s); a = s * math.pi / 2; y = -(H - .018)
        bbox(f"lids{tag}{s}", (.086, .0145, .0012), q @ V3((0, y, .0045)), LCDB, (0, 0, a), L, r=.2)      # リーチ棒を置くみぞ（まわりに低いふち）
        for sy in (-1, 1): bbox(f"lidt{tag}{s}{sy}", (.090, .0022, .0036), q @ V3((0, y + sy * .0080, .0056)), STEEL, (0, 0, a), L, r=.3)
        for sx in (-1, 1): bbox(f"lidu{tag}{s}{sx}", (.0022, .0180, .0036), q @ V3((sx * .0445, y, .0056)), STEEL, (0, 0, a), L, r=.3)
        if s in JS.RIICHI: bbox(f"lidr{tag}{s}", (.076, .0082, .0052), q @ V3((0, y, .0078)), STICKW, (0, 0, a), L, r=.35); fsphere(f"lidd{tag}{s}", .0025, q @ V3((0, y, .0105)), M_RED, (1, 1, .3), L)
        bbox(f"lidw{tag}{s}", (.040, .0050, .0016), q @ V3((0, -.078, .0118)), ORNG if s == 0 else CYAN, (0, 0, a), L, r=.3)
        if full: cyl_p(f"lidb{tag}{s}", .0085, .006, q @ V3((.066, -.066, .0125)), ORNG if s % 2 == 0 else STEEL, L)
    pocket("lidf" + tag, DW, 0, [(-.002, -.0012, 0), (0, -.0012, 0), (.0008, 0, 0), (.0012, DW[3] - .003, 1), (.0035, DW[3], 2)], [STEEL, LCDB, FELTM], L).location = (0, 0, .011)      # 口に細い金属のふち・底は布
    c_ = _mk("lid3" + tag, [(x, y, .0112) for x, y in rr_pts(.0905, .0905, .0155)], [tuple(range(28))], [CLEARD], None, None, L)
    for k, (x, y, rz, fc) in enumerate(((-.017, -.008, .35, (5, 1, 4)), (.018, .010, -.5, (4, 1, 2)))): die(f"dice{tag}{k}", .019, V3((x, y, -.0015)), rz, L, fc)
    return L
def sq_ring(name, h0, h1, z, m, dz=.012):
    """四角い穴のあいた板（h0＝穴・h1＝外の、真ん中から辺まで）"""
    for k, (sx, sy, x, y) in enumerate(((2 * h1, h1 - h0, 0, (h0 + h1) / 2), (2 * h1, h1 - h0, 0, -(h0 + h1) / 2), (h1 - h0, 2 * h0, (h0 + h1) / 2, 0), (h1 - h0, 2 * h0, -(h0 + h1) / 2, 0))):
        V = [(x + a * sx / 2, y + b * sy / 2, z + c) for c in (-dz, 0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = [(4, 5, 6, 7), (3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); add(bpy.data.objects.new(f"{name}{k}", me))
def table_shell(tag, C, main=False):
    """卓の外がわ。主役の卓だけ、中が透ける材質と、細かい機械を持つ"""
    O = V3(C); bm, cm = (BODYM, BODYD)
    frame_mesh("tf" + tag, bm, O)
    c_ = bbox("tcase" + tag, (.80, .80, .19), O + V3((0, 0, JS.BASE + .085)), cm, r=.04)
    if main: CASE.append(c_)
    bbox("tfoot" + tag, (.62, .62, .05), O + V3((0, 0, .03)), RUBBER, r=.1); bbox("tpole" + tag, (.24, .24, .44), O + V3((0, 0, .26)), DARKS, r=.08)
    for s in range(4):
        e = bpy.data.objects.new(f"tside{tag}{s}", None); add(e); e.location = O; e.rotation_euler = (0, 0, s * math.pi / 2)
        g = side_plate(tag, s, e, bm); score_panel(tag, s, g); point_box(tag, s, g); kicha_seat(tag, s, e, bm, s == 0)      # 起家＝席0（配牌で、席0の山を右から9で切る＝サイコロ9の親は席0）
    if not main:
        bbox("tfelt" + tag, (.76, .76, .012), O + V3((0, 0, TOP - .006)), FELTM, r=.004); center_unit(tag, O + V3((0, 0, TOP)), False)
        return
    M_ = O
    for j, (s_, p) in enumerate([((.74, .086, .012), (0, -.327)), ((.74, .086, .012), (0, .327)), ((.086, .57, .012), (-.327, 0)), ((.086, .57, .012), (.327, 0))]): bbox(f"tfe{j}", s_, M_ + V3((p[0], p[1], TOP - .006)), FELTM, r=.004)
    for sx in (-1, 1):
        for sy in (-1, 1): bbox(f"tfc{sx}{sy}", (.0640, .0640, .012), M_ + V3((sx * .2567, sy * .2567, TOP - .0067)), FELTM, r=.004)
    sq_ring("tmid", HSQ + .003, .2405, TOP, FELTM); sq_ring("tmid2", HSQ + .0015, HSQ + .006, TOP + .0006, STEEL, .030)
def machine():
    """卓の中の機械（主役の卓だけ）"""
    global LID, GEAR2
    LID = center_unit("M", V3((0, 0, TOP))); cyl_p("lidp", .018, .40, V3((0, 0, -.212)), STEEL, LID)
    for s in range(4):
        q = Rz(s)
        o = bbox(f"plate{s}", (2 * HALF + .010, .044, .012), q @ V3((0, -WY, TOP - .006)), FELTM, (0, 0, s * math.pi / 2), r=.004); PLATES.append((o, s))
        e = bpy.data.objects.new(f"tray{s}", None); add(e); e.rotation_euler = (0, 0, s * math.pi / 2); TRAYS.append(e)
        bbox(f"tr{s}", (2 * HALF + .010, .0445, .008), V3((0, -WY, -.0062)), STEEL, parent=e, r=.03); bbox(f"trf{s}", (2 * HALF + .010, .0445, .002), V3((0, -WY, -.0012)), FELTM, parent=e, r=.03);      # 台の上は卓と同じ布（上がりきると、卓の面とそろう）
        for sx in (-1, 1): cyl_p(f"trp{s}{sx}", .007, .15, V3((sx * .17, -WY - .012, -.082)), BRASS, e)      # 山を押し上げる棒
        f = bpy.data.objects.new(f"lane{s}", None); add(f); f.rotation_euler = (0, 0, s * math.pi / 2)
        for sx in (-1, 1): cyl_p(f"trg{s}{sx}", .012, .06, V3((sx * .17, -WY - .012, JS.BASE + .030)), STEEL, f)
        AX = V3((0, 0, 1)).cross(EVR).normalized(); w_ = bpy.data.objects.new(f"wheel{s}", None); add(w_); w_.parent = f; w_.location = CPR; w_.rotation_mode = "QUATERNION"; WHEELS.append(w_); qa = V3((0, 0, 1)).rotation_difference(AX); w_["q"] = tuple(qa)      # 磁石のローラー（軸は、皿のふちにそう向き）
        cyl_p(f"wd{s}", JS.RP - .003, .046, V3((0, 0, 0)), DARKS, w_)
        for sx in (-1, 1): cyl_p(f"we{s}{sx}", JS.RP - .001, .005, V3((0, 0, sx * .0235)), ORNG, w_)
        for k in range(10): a = math.tau * k / 10; bbox(f"wm{s}{k}", (.005, .010, .038), V3((math.cos(a) * (JS.RP - .0035), math.sin(a) * (JS.RP - .0035), 0)), MAGR if k % 2 else MAGB, (0, 0, a), w_, r=.12)
        b0 = CPR + NBLT * (JS.RP - .0015); LBT = JS.LB - .026; b1 = b0 + BDIR * LBT; bw = .036; V = []; rt = .009      # ベルト: ローラーの上から角の手前まで。先の小さいローラーで折り返す
        lp = [b0, b1] + [b1 - NBLT * rt + rt * (NBLT * math.cos(a) + BDIR * math.sin(a)) for a in (math.pi * k / 6 for k in range(1, 7))] + [CPR + BDIR * JS.RP * .6 - NBLT * JS.RP * .55]
        for p in lp: V += [p - AX * bw / 2, p + AX * bw / 2]
        me = bpy.data.meshes.new(f"belt{s}"); me.from_pydata([tuple(v) for v in V], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(lp) - 1)]); me.materials.append(RUBBER); o = bpy.data.objects.new(f"belt{s}", me); add(o); o.parent = f
        cyl_p(f"bend{s}", rt - .001, bw, b1 - NBLT * rt, STEEL, f, tuple(qa.to_euler()))
        for sx in (-1, 1): flimb(f"lr{s}{sx}", CPR + AX * sx * .029, b1 - NBLT * rt + AX * sx * .029, .005, STEEL, f); flimb(f"ls{s}{sx}", b1 - NBLT * rt + AX * sx * .029, V3((b1.x, b1.y, JS.BASE)) + AX * sx * .029 + EVR * .012, .004, STEEL, f)
        n = int(LBT / .024)
        for k in range(n): o = bbox(f"rib{s}{k}", (.0022, bw * .96, .0012), b0, ORNG if k % 3 == 0 else STEEL, parent=f, r=.2); o.rotation_mode = "QUATERNION"; M_ = Matrix((BDIR, AX, BDIR.cross(AX))).transposed(); o.rotation_quaternion = M_.to_quaternion(); o["b0"] = tuple(b0); o["L"] = LBT; o["k"] = k * LBT / n; RIBS.append(o)
        u_ = bbox(f"hang{s}", (.026, .030, .010), V3((STN.x, STN.y, ZW + 2 * TT + .0085)), MAGR, parent=f, r=.1); cyl_p(f"hangp{s}", .004, .028, V3((STN.x, STN.y, ZW + 2 * TT + .026)), STEEL, f)      # 角: 1枚目を磁石で持ち上げて、2枚目を下に入れる
        pu = bbox(f"push{s}", (.006, .032, .034), V3((JS.PUSH0 - .003, -WY, ZW + TT)), ORNG, parent=f, r=.1); cyl_p(f"pushr{s}", .0045, .075, V3((-.0405 / 1, 0, 0)), STEEL, pu, (0, math.radians(90), 0)); PUSHERS.append(pu)      # 押し板
        for k in range(9): cyl_p(f"tb{s}{k}", .006, .042, V3((-.225 + k * .056, -WY, ZW - .020)), RUBBER, f, (math.radians(90), 0, 0))      # 山の下の送りローラー
        for k, x in enumerate((-.30, -.10, .10, .30)): cyl_p(f"cb{s}{k}", .008, .01, V3((x, -.385, .70)), BRASS, f, (math.radians(90), 0, 0))
        curve_line(f"wire{s}", [q @ p for p in (V3((.30, -.34, .50)), V3((.28, -.36, .575)), V3((.10, -.37, .610)), V3((-.15, -.365, .590)), V3((-.30, -.33, .625)))], .003, [M_RED, M_WIRE, BRASS, CYAN][s])
    mot = V3((.29, .29, .545)); cyl_p("motor", .055, .10, mot, DARKS); cyl_p("motor2", .057, .02, mot, COPPER)
    for k in range(12): a = math.tau * k / 12; bbox(f"mfin{k}", (.004, .012, .09), mot + V3((math.cos(a) * .058, math.sin(a) * .058, 0)), DARKS, (0, 0, a), r=.05)
    GEAR2 = bpy.data.objects.new("gear2", None); add(GEAR2); GEAR2.location = (.2225, .2225, JS.DRUM["z"] - .022)
    cyl_p("g2", .032, .02, V3((0, 0, 0)), BRASS, GEAR2)
    for k in range(10): a = math.tau * k / 10; bbox(f"g2t{k}", (.014, .010, .02), V3((math.cos(a) * .035, math.sin(a) * .035, 0)), BRASS, (0, 0, a), GEAR2, r=.05)
    bbox("pcb", (.20, .006, .090), V3((-.05, .385, .600)), PCB, r=.02)      # 基板
    for k in range(14): bbox(f"chip{k}", (rj.uniform(.01, .034), .008, rj.uniform(.008, .022)), V3((-.13 + (k % 7) * .027, .378, .578 + (k // 7) * .038)), RUBBER if k % 3 else BRASS, r=.05)
    for k in range(5): bbox(f"pled{k}", (.006, .006, .006), V3((-.12 + k * .02, .379, .637)), LEDG if k != 2 else LEDR, r=.1)
    for sx in (-1, 1):
        for sy in (-1, 1): bbox(f"fr{sx}{sy}", (.024, .024, .20), V3((sx * .38, sy * .38, .59)), STEEL, r=.05)
    bbox("mbase", (.78, .78, .012), V3((0, 0, JS.BASE - .002)), DARKS, r=.02)
    for k, (p, e_, c_) in enumerate([((-.24, .10, .712), .55, "#FFC890"), ((.10, .24, .712), .45, "#9FDFFF"), ((.24, -.10, .706), .55, "#FFD2A0"), ((-.10, -.12, .722), .35, "#BFE8FF"), ((0, 0, .519), .3, "#FF9A5A")]): o = light(f"ml{k}", V3(p), e_, c_, .03); o["e"] = e_; MLS.append(o)
def inner_wall():      # カメラが箱の中にいるときの、箱の内がわ（うすい灰青。店やひざが見えると、卓の中に見えない）
    a, z0, z1 = .398, JS.BASE + .004, .7525; V = [(x, y, z) for z in (z0, z1) for x, y in ((-a, -a), (a, -a), (a, a), (-a, a))]; me = bpy.data.meshes.new("inwall"); me.from_pydata(V, [], [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)]); me.materials.append(pmat("mc_inwall", "#93A9B4", .55, .10, 8)); o = bpy.data.objects.new("inwall", me); add(o); o.hide_render = True; return o
def inner_ceil():      # 同じく、天井（卓の面の裏）。まん中はふたの裏につける
    a, h, z = .398, HSQ + .004, .7440; V = [(x * r, y * r, z) for r in (h, a) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; me = bpy.data.meshes.new("inceil"); me.from_pydata(V, [], [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)]); me.materials.append(pmat("mc_inceil", "#7F96A2", .6, .10, 8)); o = bpy.data.objects.new("inceil", me); add(o); o.hide_render = True
    c = bbox("lidin", (2 * HSQ - .006, 2 * HSQ - .006, .003), V3((0, 0, -.0140)), pmat("mc_inceil", "#7F96A2", .6, .10, 8), parent=bpy.data.objects["lidM"], r=.03); c.hide_render = True; return [o, c]
INW = inner_wall(); table_shell("M", (0, 0, 0), True); machine(); INC = inner_ceil(); DRUM_E = drum_build("M", V3((0, 0, 0))); FIN_E = FINS["M"]

# ================= 牌 =================
CODES = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]
DECK = [c for c in CODES for _ in range(4)]
BK_A = mat("bk_A", "#1C8A5F", .3); BK_B = mat("bk_B", "#F0A21C", .3)
_TM = {}
def deck_mesh(code, bk):
    k = (code, bk.name)
    if k not in _TM: me = tile_mesh(code).copy(); me.materials[0] = bk; _TM[k] = me
    return _TM[k]
def make_set(tag, bk, seed):
    d = DECK[:]; random.Random(seed).shuffle(d); out = []
    for i, c in enumerate(d): o = bpy.data.objects.new(f"set{tag}{i}", deck_mesh(c, bk)); add(o); o.rotation_mode = "QUATERNION"; out.append(o)
    return out, d
SETA, DA = make_set("A", BK_A, 11); SETB, DB = make_set("B", BK_B, 12)
SIM = np.load(arg("--sim", "")); SIMF = 30.0      # jansou_sim.py の計算（A＝山にするまで・M＝混ぜつづける）
SIMS = {k: (SIM[k + "_pos"].astype(float), SIM[k + "_rot"].astype(float), SIM[k + "_ang"].astype(float), SIM[k + "_fin"].astype(float)) for k in "AM"}; PUSHX = SIM["A_push"].astype(float); SP, SQ = SIMS["M"][:2]; NS = len(SP)
def sim_at(tau, w="M"):
    """計算の tau 秒目の (場所, 向き, 皿の角度, 羽根の角度)"""
    P, Q, A, B = SIMS[w]; f = max(0., min(NS - 1.001, tau * SIMF)); a = int(f); k = f - a; q0, q1 = Q[a], Q[a + 1]; sgn = np.sign((q0 * q1).sum(1))[:, None]; sgn[sgn == 0] = 1; q = q0 + (q1 * sgn - q0) * k
    return P[a] + (P[a + 1] - P[a]) * k, q / np.linalg.norm(q, axis=1)[:, None], A[a] + (A[a + 1] - A[a]) * k, B[a] + (B[a + 1] - B[a]) * k
def wall_slot(s, k, l, z): q = Rz(s); return q @ V3((-HALF + TW * (k + .5), -WY, z + TT * (l + .5) + .0004 * l)), q @ Q180
def walls(z):
    P = np.zeros((136, 3)); Q = np.zeros((136, 4))
    for i in range(136): p, q = wall_slot(i // 34, (i % 34) // 2, 1 - i % 2, z); P[i] = p; Q[i] = q
    return P, Q
def play():
    """打っている途中の形: 手牌13枚×4・河・残りの山"""
    P, Q = walls(TOP); face = Quaternion((1, 0, 0), math.pi / 2); up = Quaternion(); n = 0
    for s in range(4):
        q = Rz(s)
        for j in range(13): P[n] = q @ V3((-.170 + j * .0268, -.335, TOP + TL / 2)); Q[n] = q @ face; n += 1
        for j in range(9): P[n] = q @ V3((-.070 + (j % 6) * .0275, -.168 - (j // 6) * .038, TOP + TT / 2 + .001)); Q[n] = q @ up; n += 1
        if s in JS.RIICHI: P[n - 1] = q @ V3((-.070 + 2 * .0275 + .0046, -.206, TOP + TT / 2 + .001)); Q[n - 1] = q @ Quaternion((0, 0, 1), math.pi / 2)      # リーチした人の最後の捨て牌は横向き
    w = walls(TOP)      # 残り48枚＝席2・3の山を中心に残す
    for i in range(n, 136): P[i] = w[0][i]; Q[i] = w[1][i]
    return P, Q
WALLW = walls(ZW); PLAY = play()
def stack_check(name, P):
    """上の段の牌の下に、必ず下の段の牌があるか（無いと、宙に浮いて見える。2026-12-22 ユーザーの指摘）。山を組む関数を直したら必ず通す"""
    P = np.asarray(P); z0 = P[:, 2].min(); up = [i for i in range(len(P)) if TT * 1.2 < P[i, 2] - z0 < TT * 1.8 and np.min(np.where(P[:, 2] < P[i, 2] - TT * .5, np.hypot(P[:, 0] - P[i, 0], P[:, 1] - P[i, 1]), 9)) > .004]
    assert not up, (name, "下の段が無い牌", up)
stack_check("山", WALLW[0])
# --- 時刻: 計算の0秒目＝手で寄せ始める所 ---
B0 = TI["hand"] + .35; T6 = TI["drop"]; assert abs(T6 - B0 - JS.T_OPEN) < .04, ("ふたが開く時刻が、台本とずれた。jansou_sim.py の T_OPEN を直す", T6 - B0)
PICK = {int(i): (int(s), int(j), B0 + float(tp)) for i, s, j, tp in SIM["A_pick"]}; ts0 = B0 + JS.T_PICK
assert np.abs(SIMS["A"][0][0] - PLAY[0]).max() < .002, "npz の始めの形が、今の打ち終わった形とちがう。jansou_sim.py を計算し直す"
def rise_A(t): return (TOP - ZW) * ease(sg(t, TUP, TUP + .8))
def set_A(t):
    if t < B0: return PLAY
    P, Q, _, _ = sim_at(t - B0, "A"); P = P.copy(); P[:, 2] += rise_A(t); return P, Q
TR0 = TI["rise"]; TSB = TR0 - 3.3; RB = TSB + JS.T_OPEN; RB1 = TSB + JS.T_SHUT      # 2組目: 手で寄せる → 落ちる → ふたが閉まる → 山が上がる（1組目と同じ速さ）
TBTN = TSB + 5.5; TUP = TBTN + 1.1
TBU = TI["drum"] + .4      # 組Bの山が卓の上へ上がる（カメラは中にいるので見えない）
MIX0 = 11.0      # はじめの場面で見せる、混ざっている所（計算の秒）
def set_B(t):
    if t < TI["title"] + 1.2: return sim_at(MIX0 + t)[:2]
    if t < TBU + 1.0: P, Q = WALLW; P = P.copy(); P[:, 2] += (TOP - ZW) * ease(sg(t, TBU, TBU + .8)); return P, Q
    if t < TI["magnet"]: P, Q = walls(TOP); return P, Q
    return PLAY if t < TSB else sim_at(t - TSB)[:2]
def drum_ang(t):
    """(皿, 羽根) の角度"""
    if t < B0: return sim_at(MIX0 + t)[2:] if t < TI["set"] else (0, 0)
    return sim_at(t - B0, "A")[2:] if t < TE["stack"] + 2 else sim_at(t - TSB)[2:] if t > TSB else sim_at(t - B0, "A")[2:]
def lid_z(t): return JS.LIFT * (JS.lid_up(t - B0) + JS.lid_up(t - TSB))
def plate_state(t):
    """山の出口の板（0＝ふさがっている・1＝開いて山が出ている）"""
    if t < T6 - .5: return 0 if t < 0 else 1 if False else 0
    return 0
def put(objs, st):
    P, Q = st; off = TT / 2
    for i, o in enumerate(objs):
        q = Quaternion(Q[i]); o.rotation_quaternion = q; o.location = V3(P[i]) - q @ V3((0, 0, off))

# --- 中が見える大きな主役の牌（磁石の説明） ---
def hero(tag, code, flip):
    r_ = bpy.data.objects.new("hero" + tag, None); add(r_); r_.rotation_mode = "QUATERNION"
    me = tile_mesh(code).copy(); mats = []
    for m in list(me.materials):      # もとの材質に「透ける」をはさむ
        c = m.copy(); nt = c.node_tree; out = nt.nodes["Material Output"]; src = out.inputs["Surface"].links[0].from_socket
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "XA"; lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .35; em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = hexc("#CFF4FF"); em.inputs[1].default_value = 1.1; g = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Facing"], g.inputs["Fac"]); nt.links.new(tr.outputs[0], g.inputs[1]); nt.links.new(em.outputs[0], g.inputs[2]); nt.links.new(g.outputs[0], mx.inputs[1]); nt.links.new(src, mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"]); mats.append(c)      # 透けても、ふちが光って形が分かる
    for k_, c in enumerate(mats): me.materials[k_] = c      # clear() すると面ごとの材質の番号が消えて、表の絵が出なかった
    mats[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = hexc("#1C8A5F")
    o = bpy.data.objects.new("herot" + tag, me); add(o); o.parent = r_; o.location = (0, 0, -TT / 2)
    mg = bpy.data.objects.new("heromg" + tag, None); add(mg); mg.parent = r_; mg.location = (0, -.0052, 0)      # 磁石は、牌の真ん中から数ミリ下
    cyl_p("hm1" + tag, .0036, .0060, V3((0, .0030, 0)), MAGR, mg, (math.radians(90), 0, 0)); cyl_p("hm2" + tag, .0036, .0060, V3((0, -.0030, 0)), MAGB, mg, (math.radians(90), 0, 0))
    cl = bbox("hline" + tag, (TW * 1.2, .0007, .0007), V3((0, 0, TT / 2 + .0012)), glow("hl", "#FFE45A", 5), parent=r_, r=.1)
    halo = ring_mesh("halo" + tag, .0245, .0262, 0, glow("halo_" + tag, "#FF4030" if flip else "#3CFF9A", 5)); halo.parent = r_; halo.location = (0, 0, -TT / 2 - .001)
    return dict(root=r_, mats=mats, line=cl, halo=halo, flip=flip, tile=o, mg=mg)
H1 = hero("1", "z7", False); H2 = hero("2", "m5", False); H3 = hero("3", "m5", True)      # 同じ牌を、上下だけ変えて並べる
HP1 = V3((-.045, -.060, .672)); HP2 = V3((-.071, -.049, .672)); HP3 = V3((-.021, -.068, .672))
def face_cam(nrm, roll=0.0):
    """牌の表（+Z）を nrm に向け、絵の上（+Y）を上にする"""
    z = nrm.normalized(); x = V3((0, 0, 1)).cross(z).normalized(); y = z.cross(x); return Matrix((x, y, z)).transposed().to_quaternion() @ Quaternion((0, 0, 1), roll)
def pick_near(s, t0): return min((abs(tp - t0), i) for i, (s_, j, tp) in PICK.items() if s_ == s)[1]
HI1 = pick_near(0, TI["suck"] + .75); HI2 = min((abs(v[2] - TI["reject"] - 2.35), i) for i, v in PICK.items() if v[0] == 0 and i != HI1)[1]; HI3 = max(((v[2], i) for i, v in PICK.items() if v[2] > TI["reject"] + 3), default=(0, 0))[1]
for i_, c_ in ((HI1, "z7"), (HI2, "m5"), (HI3, "m5")): SETA[i_].data = deck_mesh(c_, BK_A)      # 大きく見せる3枚は、混ざっている牌の中の1枚と入れかわる（そのあいだ、もとの牌は出さない）
def sim_tile(i, t): P, Q = set_A(t); return V3(P[i]), Quaternion(Q[i])
def show(h, v):
    for o in [h["tile"], h["halo"], h["line"]] + list(h["mg"].children): o.hide_render = not v
def heroes(t, camloc):
    tm, ts_, tf, tj = TI["magnet"], TI["suck"], TI["flip"], TI["reject"]
    def body(h, a):
        for k_, m in enumerate(h["mats"]): m.node_tree.nodes["XA"].inputs["Fac"].default_value = a if k_ != 2 else .5 + .5 * a      # 表の絵は少し濃く残す（上下が読めるように）
    def join(p, q, i, t0, t1):      # 本物の牌の動きへ、なめらかにもどる
        w = ease(sg(t, t0, t1)); a, b = sim_tile(i, t); return p.lerp(a, w), q.slerp(b, w), w
    # 1枚目: 皿の中から浮かんで、透けて、磁石が見える → ローラーにくっついて上がる
    j1 = PICK[HI1][2] + .10; a1 = max(ts_ + .1, j1 - .75); v = tm - .6 < t < j1; show(H1, v); SETA[HI1].hide_render = v; H1["line"].hide_render = True; H1["halo"].hide_render = True
    if v:
        k = ease(sg(t, tm - .6, tm + .35)); p0, q0 = sim_tile(HI1, t); p = p0.lerp(HP1, k); q = q0.slerp(face_cam(camloc - HP1, .10 * math.sin(t * 1.6)) @ Quaternion((0, 1, 0), .22 * math.sin(t * 1.3)), k)
        p, q, w = join(p, q, HI1, a1, j1); H1["root"].location = p; H1["root"].rotation_quaternion = q; body(H1, 1 - .62 * ease(sg(t, tm + .75, tm + 1.25)) * (1 - w))
    # 2枚目と3枚目: 上下がちがう2枚を並べる → 逆さまのほうだけ落とす
    j2 = max(tj + 1.9, PICK[HI2][2] + .10); t3 = tj + 1.75
    for h, HP, i in ((H2, HP2, HI2), (H3, HP3, HI3)):
        fl = h["flip"]; v = tf - .75 < t < (t3 + .50 if fl else j2); show(h, v); SETA[i].hide_render = v
        if not v: continue
        k = ease(sg(t, tf - .75, tf + .2)); p0, q0 = sim_tile(i, t); p = p0.lerp(HP, k); q = q0.slerp(face_cam(camloc - (HP2 + HP3) / 2, math.pi if fl else 0) @ Quaternion((0, 1, 0), .12 * math.sin(t * 1.4 + (1 if fl else 0))), k)
        on = t > tf + 1.0; h["line"].hide_render = not on; h["halo"].hide_render = not (t > tj + .55 and (int(t * 6) % 2 == 0 or t > tj + 1.2)); a = 1 - .62 * ease(sg(t, tf + .15, tf + .7))
        if fl:      # 落ちる: 重力のまま落ちて、皿の上の牌にもどる
            u = max(0, t - t3); z_ = p.z - 2.6 * u * u; w = min(1, 2.6 * u * u / max(.02, p.z - p0.z)); p = V3((p.x + (p0.x - p.x) * w, p.y + (p0.y - p.y) * w, max(p0.z, z_))); q = q.slerp(q0, w); h["line"].hide_render |= u > 0; h["halo"].hide_render |= u > .12; a = a + (1 - a) * w
        else: p, q, w = join(p, q, i, j2 - .75, j2); a = a + (1 - a) * w; h["line"].hide_render |= w > 0; h["halo"].hide_render |= w > .3
        h["root"].location = p; h["root"].rotation_quaternion = q; body(h, a)

# ================= 店 =================
RX, RY0, RY1, RH = 4.4, -6.0, 4.2, 2.9; CEIL = []; FRONT = []; WALKERS = {}
FC = V3((-2.35, -2.7, 0)); SC_ = V3((2.35, -2.2, 0)); OTH = [V3((-2.35, 1.5, 0)), V3((2.35, 1.6, 0))]
def chair(name, C, s, m):
    e = bpy.data.objects.new(name, None); add(e); e.location = C; e.rotation_euler = (0, 0, s * math.pi / 2)
    bbox(name + "s", (.46, .44, .09), V3((0, -.70, .575)), m, parent=e, r=.12); bbox(name + "b", (.44, .07, .42), V3((0, -.95, .84)), m, (math.radians(8), 0, 0), e, r=.10)
    cyl_p(name + "p", .028, .50, V3((0, -.70, .30)), STEEL, e); cyl_p(name + "f", .20, .025, V3((0, -.74, .03)), STEEL, e)
def side_table(name, C, s):
    e = bpy.data.objects.new(name, None); add(e); e.location = C; e.rotation_euler = (0, 0, s * math.pi / 2)
    bbox(name + "t", (.30, .30, .03), V3((-.66, -.66, .60)), M_WOODK, parent=e, r=.05); cyl_p(name + "l", .02, .58, V3((-.66, -.66, .30)), STEEL, e); cyl_p(name + "g", .032, .12, V3((-.68, -.64, .675)), clear_mat("glassc", "#D9A25A", .35), e); cyl_p(name + "g2", .029, .07, V3((-.68, -.64, .655)), pmat("tea" + str(s % 2), ["#B5651D", "#5B8C3A"][s % 2], .1, .02), e)
LAMPS = []
def lampshade(name, C):
    bbox(name + "a", (1.05, .34, .07), C + V3((0, 0, 2.12)), pmat("lampsh", "#1F6B52", .35, .05), r=.10); bbox(name + "b", (.98, .27, .012), C + V3((0, 0, 2.08)), WARM, r=.05)
    for sx in (-1, 1): cyl_p(f"{name}c{sx}", .008, .72, C + V3((sx * .35, 0, 2.5)), M_WIRE)
    L = bpy.data.lights.new(name, "AREA"); L.shape = "RECTANGLE"; L.size = .95; L.size_y = .3; L.energy = 44; L.color = hexc("#FFE8CC")[:3]; LAMPS.append((L, 44)); o = bpy.data.objects.new(name, L); add(o); o.location = C + V3((0, 0, 2.06)); o.visible_camera = False
def static_tiles(tag, C, bk, seed):
    d = DECK[:]; random.Random(seed).shuffle(d); P, Q = PLAY
    for i in range(136): o = bpy.data.objects.new(f"st{tag}{i}", deck_mesh(d[i], bk)); add(o); o.rotation_mode = "QUATERNION"; q = Quaternion(Q[i]); o.rotation_quaternion = q; o.location = C + V3(P[i]) - q @ V3((0, 0, TT / 2))
SPIN_T = []; ULS = []
def under_tiles(tag, C, bk, seed):
    """ほかの卓の中の、混ざっている牌（物理計算の1コマを、ドラムごと回す）"""
    e = bpy.data.objects.new("ut" + tag, None); add(e); e.location = C; SPIN_T.append(e); f = 270 + seed * 23; d = DECK[:]; random.Random(seed).shuffle(d)
    for i in range(136): o = bpy.data.objects.new(f"ut{tag}{i}", deck_mesh(d[i], bk)); add(o); o.parent = e; o.rotation_mode = "QUATERNION"; q = Quaternion(SQ[f, i]); o.rotation_quaternion = q; o.location = V3(SP[f, i]) - q @ V3((0, 0, TT / 2))
    dr = drum_build(tag, V3((0, 0, 0)), detail=False); dr.parent = e; FINS[tag].parent = e; [setattr(o, "location", o.location + C) for o in STILL_[tag][:2]]; ULS.append(light("ul" + tag, C + V3((.1, -.1, .67)), 2.2, "#FFC890", .05))
def carpet(name, c1, c2, w_=.5):
    """タイルカーペット: 50cm角の2色の市松に近い並び・継ぎ目・毛足の細かい凹凸。つやは無し"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m); L = nt.links; g = nt.nodes.new("ShaderNodeNewGeometry"); b = nt.nodes.new("ShaderNodeTexBrick"); b.offset = 0; b.squash = 1
    for k, v in (("Scale", 1.0), ("Brick Width", w_), ("Row Height", w_), ("Mortar Size", .0015), ("Mortar Smooth", .6)): b.inputs[k].default_value = v
    for k, c in (("Color1", c1), ("Color2", c2), ("Mortar", c2)): b.inputs[k].default_value = hexc(c)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 42; n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value = .85; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "OVERLAY"; mx.inputs["Factor"].default_value = .85
    L.new(g.outputs["Position"], b.inputs["Vector"]); L.new(g.outputs["Position"], n.inputs["Vector"]); L.new(b.outputs["Color"], mx.inputs[6]); L.new(n.outputs["Fac"], mx.inputs[7]); L.new(mx.outputs[2], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .004; L.new(n.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 1.0; bs.inputs["Specular IOR Level"].default_value = .08; bs.inputs["Sheen Weight"].default_value = .25; return m
def room():
    fl = carpet("rm_floor", "#6A7681", "#545F69")      # 床はつやのないタイルカーペット（2026-12-22 ユーザーの指定。前は木の床）
    bbox("floor", (2 * RX, RY1 - RY0, .1), V3((0, (RY0 + RY1) / 2, -.05)), fl, r=.001)
    for k, x in enumerate((-.62, .62)): bbox(f"aisle{k}", (.03, RY1 - RY0 - .4, .004), V3((x, (RY0 + RY1) / 2, .002)), carpet("aisle", "#B9A27C", "#B9A27C"), r=.01)
    wl = pmat("rm_wall", "#CFCCC0", .85, .07, 2, .03); wd = pmat("rm_wd", "#5C3D27", .5, .3, 10, .25, dark="#3E2818")
    for nm, s_, p in (("wb", (2 * RX, .12, RH), (0, RY1, RH / 2)), ("wl", (.12, RY1 - RY0, RH), (-RX, (RY0 + RY1) / 2, RH / 2)), ("wr", (.12, RY1 - RY0, RH), (RX, (RY0 + RY1) / 2, RH / 2))): bbox("wall" + nm, s_, V3(p), wl, r=.001)
    for nm, s_, p in (("b", (2 * RX, .04, .95), (0, RY1 - .08, .475)), ("l", (.04, RY1 - RY0, .95), (-RX + .08, (RY0 + RY1) / 2, .475)), ("r", (.04, RY1 - RY0, .95), (RX - .08, (RY0 + RY1) / 2, .475))): bbox("wain" + nm, s_, V3(p), wd, r=.001)
    for nm, s_, p in (("b", (2 * RX, .07, .05), (0, RY1 - .1, .97)), ("l", (.07, RY1 - RY0, .05), (-RX + .1, (RY0 + RY1) / 2, .97)), ("r", (.07, RY1 - RY0, .05), (RX - .1, (RY0 + RY1) / 2, .97))): bbox("rail" + nm, s_, V3(p), wd, r=.05)
    CEIL.append(bbox("ceil", (2 * RX, RY1 - RY0, .1), V3((0, (RY0 + RY1) / 2, RH + .05)), pmat("rm_ceil", "#CFC6B4", .9, .05), r=.001))
    for k in range(6): CEIL.append(bbox(f"beam{k}", (2 * RX, .12, .14), V3((0, RY0 + 1 + k * 1.75, RH - .07)), wd, r=.02))
    # 壁: 牌を大きくした額・時計・はたらく札・棚
    for k, (c, y) in enumerate((("z5", -4.2), ("z6", -3.2), ("z7", -2.2), ("p1", .4), ("s1", 1.4), ("m1", 2.4))):
        for sx in (-1, 1):
            c2 = c if sx < 0 else ("z1", "z2", "z3", "z4", "p5", "s5")[k]; f = bpy.data.objects.new(f"pic{sx}{k}", tile_mesh(c2)); add(f); f.scale = (15, 15, 4); f.location = (sx * (RX - .06), y, 1.85); f.rotation_euler = Euler((math.radians(90), 0, math.radians(90 if sx < 0 else -90)), "XYZ")
            light(f"picl{sx}{k}", V3((sx * (RX - .55), y, 2.6)), 5, "#FFD9A0", .1)
    cyl_p("clock", .26, .05, V3((0, RY1 - .1, 2.15)), wd, None, (math.radians(90), 0, 0)); cyl_p("clock2", .225, .054, V3((0, RY1 - .102, 2.15)), M_WHITE, None, (math.radians(90), 0, 0))
    for k in range(12): a = math.tau * k / 12; bbox(f"ck{k}", (.012, .01, .035), V3((math.sin(a) * .185, RY1 - .135, 2.15 + math.cos(a) * .185)), M_WIRE, (0, a, 0), r=.05)
    bbox("ch", (.016, .012, .12), V3((.03, RY1 - .14, 2.20)), M_WIRE, (0, .5, 0), r=.05); bbox("cm", (.012, .012, .17), V3((-.05, RY1 - .142, 2.21)), M_WIRE, (0, -.7, 0), r=.05)
    for z in (1.35, 1.72, 2.09):      # 奥の棚: 牌の箱・本・点棒の箱
        for sx in (-1, 1):
            bbox(f"shl{z}{sx}", (1.7, .26, .03), V3((sx * 2.4, RY1 - .2, z)), wd, r=.05); x = sx * 2.4 - .8
            while x < sx * 2.4 + .78: w_ = rj.uniform(.05, .2); h_ = rj.uniform(.14, .27); bbox(f"sb{x:.3f}{z}", (w_ * .92, .18, h_), V3((x + w_ / 2, RY1 - .2, z + .015 + h_ / 2)), pmat(f"bk{int(x * 100) % 6}", ["#1F6B52", "#8E2B3D", "#D9A441", "#2E5E8C", "#E8E1D0", "#3A3A3A"][int(x * 100) % 6], .5, .1), r=.03); x += w_ + .012
    # 受付のカウンター（入って左。お客さんの通る真ん中の通路に向く）と、飲み物の冷蔵庫・観葉植物・待つ席（右）
    c0_ = set(bpy.data.objects); ctr = V3((0, 0, 0)); bbox("ctr", (1.7, .5, 1.0), ctr + V3((0, .25, .5)), wd, r=.03); bbox("ctrt", (1.8, .6, .05), ctr + V3((0, .25, 1.02)), pmat("ctop", "#E8D9BC", .3, .08, 8), r=.1)
    for k in range(5): bbox(f"ctrp{k}", (.28, .02, .7), ctr + V3((-.66 + k * .33, .515, .5)), pmat("ctrp", "#7A5536", .5, .2, 10, .2), r=.05)
    bbox("reg", (.32, .28, .2), ctr + V3((-.45, .25, 1.14)), M_WHITE, r=.1); bbox("regs", (.24, .02, .13), ctr + V3((-.45, .12, 1.30)), glow("regscr", "#9FE0FF", 1.5), (math.radians(-15), 0, 0), r=.05)
    for k in range(6): o = bpy.data.objects.new(f"ctile{k}", deck_mesh(("m1", "p9", "s1", "z5", "z6", "z7")[k], BK_A)); add(o); o.scale = (2.2, 2.2, 2.2); o.rotation_euler = (math.radians(90), 0, math.radians(180)); o.location = ctr + V3((.62 - k * .064, .48, 1.045 + TL * 1.1))
    UK = bpy.data.objects.new("uketsuke", None); add(UK)
    for o in [o for o in bpy.data.objects if o not in c0_ and o != UK and o.parent is None]: o.parent = UK
    UK.location = (-2.78, -4.98, 0); UK.rotation_euler = (0, 0, -math.pi / 2)
    bbox("ukb", (.03, .74, .26), V3((-2.5, -4.98, 2.40)), wd, r=.06); text3d("uke", "受 付", V3((-2.482, -4.98, 2.40)), .42, pmat("uket", "#F2E6C8", .5), (math.radians(90), 0, math.radians(90)), .004); [bbox(f"ukw{k}", (.008, .008, .40), V3((-2.5, -4.98 + k * .3, 2.72)), M_WIRE) for k in (-1, 1)]
    bbox("mb", (.03, 1.24, .74), V3((-RX + .09, -5.17, 1.90)), pmat("mbd", "#1F2A2E", .7, .05), r=.05); bbox("mbf", (.02, 1.32, .82), V3((-RX + .08, -5.17, 1.90)), wd, r=.05)      # 料金の板（あとの場面の例と同じ数字）
    for k, (tx_, z_, s_) in enumerate((("料金", 2.14, .42), ("フリー 1試合500円", 1.89, .27), ("セット 1時間1,600円", 1.67, .27))): text3d(f"mbt{k}", tx_, V3((-RX + .112, -5.17, z_)), s_, pmat("mbt", "#F4EBD2", .7), (math.radians(90), 0, math.radians(90)), .002)
    bbox("emat", (1.5, .85, .012), V3((0, RY0 + .62, .006)), carpet("emat", "#2F5A4A", "#2F5A4A"), r=.02)
    fr_ = V3((RX - .5, -5.2, 0)); bbox("frg", (.7, .7, 1.9), fr_ + V3((0, 0, .95)), M_WHITE, r=.03); bbox("frgd", (.02, .58, 1.5), fr_ + V3((-.36, 0, 1.0)), glow("frgl", "#DDF3FF", 1.6), r=.02)
    for z in range(4):
        for y in range(5): cyl_p(f"can{z}{y}", .04, .2, fr_ + V3((-.40, -.22 + y * .11, .42 + z * .36)), pmat(f"can{(z + y) % 5}", ["#E75620", "#1F8A5B", "#2E64B0", "#F2C500", "#B0302A"][(z + y) % 5], .25, .05))
    for k in range(2): bbox(f"sofa{k}", (.62, .62, .42), V3((RX - .55, -4.35 + k * .64, .21)), pmat("sofa", "#8E2B3D", .7, .1), r=.12)
    bbox("sofab", (.16, 1.3, .8), V3((RX - .2, -4.03, .42)), pmat("sofa", "#8E2B3D", .7, .1), r=.1)
    if ph_ok():
        for k, p in enumerate(((RX - .5, RY1 - .6, 0), (-RX + .5, RY1 - .6, 0), (1.45, RY0 + .45, 0))):
            try: ph_model(f"plant{k}", "potted_plant_02", V3(p), k * 1.3, 1.5)
            except Exception as e: print("植木なし", e)
    for k, x in enumerate((-3.4, -1.1, 1.1, 3.4)): LAMPS.append((light(f"rl{k}", V3((x, -4.9 if k % 2 else 3.2, 2.6)), 34, "#FFE6C8", .4).data, 34))
    for k, y in enumerate((-4.6, -1.6, 1.8)): LAMPS.append((light(f"ra{k}", V3((0, y, 2.7)), 26, "#FFEAD2", .5).data, 26))
    # おもて: 引き戸・看板・のれん・ちょうちん
    fb = pbr("fr_brick", "red_brick_03", .5) if ph_ok() else pmat("fr_brick", "#8A4636", .8, .2, 10, .3); n0 = len(bpy.data.objects); before = set(bpy.data.objects)
    for sx in (-1, 1):
        bbox(f"fw{sx}", (RX - .95, .2, 1.0), V3((sx * (RX + .95) / 2, RY0, .5)), fb, r=.005); bbox(f"fwt{sx}", (RX - .95, .2, .5), V3((sx * (RX + .95) / 2, RY0, 2.65)), fb, r=.005)
        for k in range(3): bbox(f"fwp{sx}{k}", (.10, .16, 1.4), V3((sx * (1.0 + k * 1.68), RY0, 1.7)), wd, r=.05)
        bbox(f"fwg{sx}", (RX - 1.05, .02, 1.4), V3((sx * (RX + .95) / 2, RY0, 1.7)), clear_mat("fglass", a=.06), r=.001)
        bbox(f"dr{sx}", (.86, .04, 2.2), V3((sx * 1.30, RY0 - .14, 1.1)), clear_mat("fglass2", a=.10), r=.01)      # 開いた引き戸
        for z in (.05, 2.2): bbox(f"drf{sx}{z}", (.88, .06, .08), V3((sx * 1.30, RY0 - .14, z)), wd, r=.05)
    bbox("lintel", (1.9, .24, .62), V3((0, RY0, 2.6)), wd, r=.02)
    for k in range(5): bbox(f"noren{k}", (.33, .015, .42), V3((-.70 + k * .35, RY0 - .16, 2.10)), pmat("noren", "#177083", .85, .08, 30, .1), (math.radians(4 * math.sin(k * 2)), 0, 0), r=.02)
    for k, c in enumerate("麻雀"): text3d(f"nt{k}", c, V3((-.35 + k * .70, RY0 - .20, 2.10)), .62, M_WHITE, ext=.004)
    bbox("up", (2 * RX + .2, .3, 3.4), V3((0, RY0 + .05, 4.6)), fb, r=.003); bbox("upsign", (5.2, .22, 1.35), V3((0, RY0 - .2, 3.85)), pmat("sgb", "#14202A", .4, .05), r=.03)
    text3d("sign1", "麻 雀", V3((0, RY0 - .34, 3.88)), 2.6, glow("neon1", "#FF7A3C", 7), ext=.03)
    for sx in (-1, 1): bbox(f"sgl{sx}", (5.2, .05, .04), V3((0, RY0 - .34, 3.85 + sx * .6)), glow("neon2", "#3CE0D0", 6), r=.2); bbox(f"sgv{sx}", (.04, .05, 1.2), V3((sx * 2.55, RY0 - .34, 3.85)), glow("neon2", "#3CE0D0", 6), r=.2)
    for k, x in enumerate((-3.4, -1.7, 1.7, 3.4)): bbox(f"uw{k}", (1.0, .06, 1.0), V3((x, RY0 - .12, 5.35)), glow("uwg", "#FFCF8A", 1.1), r=.02); bbox(f"uwf{k}", (.05, .08, 1.0), V3((x, RY0 - .14, 5.35)), wd, r=.05)
    for sx in (-1, 1): chochin(f"cho{sx}", V3((sx * 1.9, RY0 - .45, 2.05)), "#E8452E", 4.0, 1.0)
    st = pbr("st_road", "asphalt_02", .35, .8, wet=.55) if ph_ok() else pmat("st_road", "#2A2D31", .4, .2, 20, .1)
    ground("street", V3((0, RY0 - 9.2, -.03)), 60, 18, st); bbox("walk", (40, 1.7, .12), V3((0, RY0 - 1.0, -.03)), pbr("st_walk", "rectangular_paving", .4) if ph_ok() else M_CONC, r=.01)
    for k, (x, w_, h_, c_) in enumerate(((-8.6, 7.6, 9, "#7C828A"), (8.6, 7.6, 12, "#8A7C70"), (-17, 8, 14, "#6A7380"), (17, 8, 8, "#80868C"))): building(f"nb{k}", V3((x, RY0 + 4.0, 0)), w_, 8, h_, c_, lit=.55)
    vending("vm1", V3((-5.3, RY0 - .75, .03)), 0.0, "#D7DCE0", True); vending("vm2", V3((-6.6, RY0 - .75, .03)), 0.0, "#C8382E", True)
    streetlamp("sl1", V3((4.9, RY0 - 1.7, 0)), 5.5, 6.0)
    try: pa = pole("pl1", V3((-4.1, RY0 - 1.9, 0))); pb = pole("pl2", V3((9.5, RY0 - 1.9, 0))); wires("wr", pa, pb)
    except Exception as e: print("電柱", e)
    bbox("stand", (.62, .5, 1.25), V3((2.6, RY0 - 1.15, .66)), pmat("stb", "#22303A", .5), r=.04); bbox("standf", (.54, .02, 1.12), V3((2.6, RY0 - 1.41, .68)), glow("stf", "#FFF1D6", 1.7), r=.02)
    for k, (tx, z, sz) in enumerate((("フリー", 1.02, .34), ("セット", .74, .34), ("営業中", .40, .30))): text3d(f"stt{k}", tx, V3((2.6, RY0 - 1.43, z)), sz, pmat("sttx", "#8E2B3D" if k < 2 else "#177083", .6), ext=.004)
    light("el1", V3((0, RY0 - 1.6, 3.6)), 60, "#FFB070", .4); light("el2", V3((0, RY0 - 4.5, 4.5)), 90, "#FFD2A8", .8)
    FRONT.extend(o for o in bpy.data.objects if o not in before)
if not FAST:
    room()
    CHM = pmat("chair_m", "#2B3A44", .6, .1); lampshade("lpM", V3((0, 0, 0)))
    for tag, C in (("F", FC), ("S", SC_), ("G", OTH[0]), ("H", OTH[1])): table_shell(tag, C); lampshade("lp" + tag, C)
    for tag, C in (("M", V3((0, 0, 0))), ("F", FC), ("S", SC_), ("G", OTH[0]), ("H", OTH[1])):
        for s in range(4):
            chair(f"ch{tag}{s}", C, s, CHM)
            if not (tag == "M" and s in (0, 1)) and not (tag == "F" and s == 1): side_table(f"sd{tag}{s}", C, s)      # カメラの前の机は置かない
    static_tiles("F", FC, BK_B, 21); static_tiles("S", SC_, BK_A, 22); static_tiles("G", OTH[0], BK_B, 23); static_tiles("H", OTH[1], BK_A, 24)
    for k, (tag, C, bk) in enumerate((("F", FC, BK_A), ("S", SC_, BK_B), ("G", OTH[0], BK_A), ("H", OTH[1], BK_B))): under_tiles(tag, C, bk, k + 1)
# --- 人（架空） ---
def P_(cols, hair, eyes="pachi", fem=False, kind="lines", collar=None, **kw): return dict(uniform=(kind, cols), collar=collar or cols[0], hair=hair, build=.86 if fem else 1.0, height=.95 if fem else 1.0, eyes=eyes, fem=fem, **kw)
FOLK = [P_(["#3F6FB5", "#3F6FB5"], ("short_messy", "#2A211D")), P_(["#E8E1D0", "#E8E1D0"], ("bob", "#5A3A26"), "matsuge", True), P_(["#7B4B3A", "#8A5A46"], ("mush", "#1E1A18"), "tare", glasses="#2A2A2A"), P_(["#4E8A5A", "#4E8A5A"], ("wavy", "#3A2A20"), "nikkori"),
        P_(["#F2B632", "#F2B632"], ("short_messy", "#6B4226"), "pachi"),      # 4＝1人で来たお客さん
        P_(["#1E2226", "#1E2226"], ("mush", "#2A211D"), "nikkori", collar="#F4F4F2"),      # 5＝店員（白い襟に黒い服）
        P_(["#9A5AA8", "#9A5AA8"], ("bob", "#1E1A18"), "pachi", True), P_(["#5E6B78", "#6E7B88"], ("short_messy", "#8A8A88"), "hoso"),
        P_(["#E86A5A", "#E86A5A"], ("wavy", "#2A211D"), "nikkori", True), P_(["#3AA6A0", "#3AA6A0"], ("mush", "#4A3426"), "pachi"), P_(["#F4F4F2", "#C9D8E8"], ("short_messy", "#1E1A18"), "tsuri"), P_(["#E8C64A", "#E8C64A"], ("bob", "#8A5A36"), "matsuge", True),
        P_(["#6A8CAF", "#6A8CAF"], ("short_messy", "#2A211D")), P_(["#B5838D", "#B5838D"], ("bob", "#3A2A20"), "tare", True), P_(["#588157", "#588157"], ("mush", "#1E1A18")), P_(["#A98467", "#A98467"], ("wavy", "#5A3A26"), "hoso"),
        P_(["#457B9D", "#457B9D"], ("short_messy", "#4A3426"), "tare"), P_(["#D4A373", "#D4A373"], ("mush", "#2A211D"), "nikkori"),
        P_(["#1E2226", "#1E2226"], ("updo", "#3A2620"), "pachi", True)]      # 18＝もう1人の店員（受付のおじぎの場面だけに出る）
SUIT = ("suit", ["#17191D", "#2B2F36", "#F6F5F0", "#7A1F2B"])      # 店員の服: 黒いスーツ・白いシャツ・えんじのネクタイ（2026-12-22 ユーザーの指定）
CLERKS = (17, 18) if SCENE in ("jansoucut", "hataraku", "rekishi", "sasou", "taku", "chip") else (5,)
for i_ in CLERKS: FOLK[i_].update(uniform=SUIT, collar="#F6F5F0", sleeve="#17191D")
if SCENE in ("jansoucut", "hataraku", "rekishi", "sasou", "taku", "chip"): FOLK[5].update(uniform=("lines", ["#5E8C6A", "#5E8C6A"]), collar="#5E8C6A")
MLG = {9: ("p33", "紫ぎざ"), 10: ("p22", "水色しま")}      # セットの卓（顔がよく映る）の2人は、特徴のある人（guest.py）
if ROSTER:
    from guest import guest
    for i_, (p_, u_) in MLG.items(): FOLK[i_] = guest(person(_R, p_), u_)
for i_, p_ in globals().get("SEATED", {}).items(): FOLK[i_] = person(_R, p_)      # 主役の卓の4人を、名簿の人に（ユニフォームも名簿のまま）
SEAT = {}; SIT_DROP = .22; SC1 = 1.0; SHIFT = .135      # 手足が短い分、席を卓に寄せる（卓の座標の手の行き先は、体の中では SHIFT だけ手前）
def TB(x, y, z): return V3((x / SC1, (y + .8 - SHIFT - .8 * SC1) / SC1, z / SC1 + SIT_DROP))      # 卓の座標 → 体の中の座標
def sit(i, C, s): place_player(f"c{i}", V3(C) + Rz(s) @ V3((0, -.8 + SHIFT, 0)), s * math.pi / 2, SC1, "sit", desk=False, chair=False); SEAT[f"c{i}"] = (V3(C), s); B = PRE[f"c{i}"][1]; B["lean_max"] = .06; B["R"]["rest"], B["L"]["rest"] = TB(.048, -.455, TOP + .016), TB(-.048, -.455, TOP + .016)      # 休みの手は、卓のふちのすぐ上（前の場所は短い腕では届かず、体が29度も前へ倒れて、頭が卓をかくした。2026-12-23）
if not FAST:
    import bpy.ops as _bo
    key_ = ""; SPECIAL.clear(); _vlu = _bo._BPyOpsSubModOp._view_layer_update; _bo._BPyOpsSubModOp._view_layer_update = staticmethod(lambda c: None)
    for i, P in enumerate(FOLK): PRE[f"c{i}"] = (200 + i, build_player(200 + i, P))
    for i in range(4): sit(i, (0, 0, 0), i)
    sit(6, FC, 0); sit(7, FC, 2); sit(4, FC, 1); sit(5, FC, 3)
    for k, i in enumerate((8, 9, 10, 11)): sit(i, SC_, k)
    sit(12, OTH[0], 0); sit(13, OTH[0], 2); sit(14, OTH[0], 3); sit(16, OTH[0], 1); sit(15, OTH[1], 0); sit(17, OTH[1], 1); sit(18, OTH[1], 2)
    _bo._BPyOpsSubModOp._view_layer_update = _vlu
    for i_ in CLERKS:      # 店員: 前立てとボタンを外して（ネクタイが見えるように）、胸に名札
        for o in [o for o in bpy.data.objects if o.name == f"placket{200 + i_}" or o.name in [f"btn{200 + i_}{k}" for k in range(3)]]: o.hide_render = True
        BK_ = mat("suit_b", "#17191D", .6); SH_ = mat("suit_s", "#0E0F11", .3); q_ = PEOPLE[f"c{i_}"]
        for o in [x for k in "RL" for q2 in ("ua", "fa", "eb") for x in [q_["body"][k][q2]] + list(q_["body"][k][q2].children_recursive) if x.type == "MESH"]: o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(BK_)      # 上着は長そで（手首まで黒）
        for l_ in q_["legs"]:      # 黒い革ぐつ
            for o in [l_[2]] + list(l_[2].children):
                if o.type == "MESH": o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(SH_)
        T0_ = PEOPLE[f"c{i_}"]["body"]["torso"]; box(f"nafuda{i_}", (.044, .006, .018), (-.052, .125 * TORSO_D * .985 + .004, .012), M_WHITE, bevel=.002, parent=T0_)
    bpy.context.view_layer.update(); print("人", len(PEOPLE), flush=True)
def feet(s, D, L=.42):
    """歩く足の置き場所（床に着いた足は、体が進んでも動かない＝すべらない）。s＝進んだ距離・D＝止まる所までの道のり・L＝1歩（m）。返す値を legs_pose の ph に渡す。始めと終わりは両足がそろう"""
    n = max(1, round(D / L)); L = D / n; s = max(0.0, min(D, s)); k = min(n + 1, int(s / L + .5) + 1); a = 0.0 if k == 1 else (k - 1.5) * L; b = D if k == n + 1 else (k - .5) * L; u = min(1.0, max(0.0, (s - a) / max(1e-6, b - a))); e = u * u * (3 - 2 * u)      # k＝前へ出している足の番号
    p0, p1 = max(0, k - 2) * L, min(k, n) * L; sw = (p0 + (p1 - p0) * e - s, .060 * math.sin(math.pi * u) * min(1.0, (p1 - p0) / L)); st = (min(k - 1, n) * L - s, 0.0); return ("feet", sw, st) if k % 2 else ("feet", st, sw)
def legs_pose(p, k, ph=None, amp=1.0):
    """脚: k=0 立つ〜1 座る。歩くときの ph は feet() の値（置いた足が動かない）。数字なら足の角度で、前へ動いている間だけ足を上げる（amp＝歩幅。0 で足がそろう）。p["floor"]＝床にすわって足を前へ投げ出す。立つときは胴もまっすぐにする（前かがみのままだと、服のすそから足の付け根が出る）"""
    p["body"]["stand"] = k < .5; p["body"]["torso_rx"] = math.radians(-1.5 - globals().get("LEAN", 3.0) * k); fl = p.get("floor"); LL = TH_LEN + SN_LEN; z_ = p["root"].scale[0]
    for th_, sh_, so_, sx, hp in p["legs"]:
        if isinstance(ph, tuple): y, z = ph[1] if sx > 0 else ph[2]; an0 = hp + V3((0, y / z_, z / z_ - LL)); d = min(LL, (an0 - hp).length); kn0 = hp.lerp(an0, TH_LEN / LL) + V3((0, .5 * math.sqrt(LL * LL - d * d), 0))
        else: w = 0 if ph is None else ph + (0 if sx > 0 else math.pi); sw, up = (0, 0) if ph is None else (amp * math.sin(w), .045 * amp * max(0, math.cos(w))); kn0 = hp + V3((0, .10 * sw + .4 * up, .5 * up - TH_LEN)); an0 = kn0 + V3((0, .07 * sw - .04 * max(0, -sw), .5 * up - SN_LEN))
        kn1 = hp + (V3((sx * .02, TH_LEN, 0)) if fl else V3((0, .20, -.03))); an1 = kn1 + (V3((sx * .02, SN_LEN, -.055)) if fl else V3((0, .05, -.15))); kn = kn0.lerp(kn1, k); an = an0.lerp(an1, k); set_limb(th_, hp, kn); set_limb(sh_, kn, an); so_.location = an + V3((0, .04, 0)); so_.rotation_euler = (.7 if fl and k > .5 else 0, 0, 0)
def place_body(p, b, th, z=0.0): p["root"].rotation_euler = (0, 0, th); p["root"].location = V3((b.x, b.y, z)) - V3((.8 * SC1 * math.sin(th), -.8 * SC1 * math.cos(th), 0))
def path_at(pts, k):
    L = [(b - a).length for a, b in zip(pts, pts[1:])]; d = k * sum(L)
    for a, b, l in zip(pts, pts[1:], L):
        if d <= l: return a.lerp(b, d / l), b - a
        d -= l
    return pts[-1], pts[-1] - pts[-2]
def smooth_path(pts, k, r=.035):      # 角を丸める
    ks = [max(0, min(1, k + r * e)) for e in (-1, -.5, 0, .5, 1)]; ps = [path_at(pts, x)[0] for x in ks]; c = sum(ps, V3((0, 0, 0))) / 5; d = ps[-1] - ps[0]; return c, (d if d.length > 1e-4 else path_at(pts, k)[1])
GUEST = [V3((-3.4, -8.9, 0)), V3((-.6, -8.4, 0)), V3((0, -7.2, 0)), V3((0, -4.6, 0)), V3((-.75, -3.75, 0)), V3((-1.62, -3.45, 0)), V3((-1.67, -2.7, 0))]
CLERK = [V3((-3.0, -5.25, 0)), V3((-2.2, -5.25, 0)), V3((-1.95, -4.6, 0)), V3((-3.55, -4.0, 0)), V3((-3.40, -3.2, 0)), V3((-3.03, -2.7, 0))]
def walk_in(nm, pts, t, a, b, th1, z0=0.0):
    p = PEOPLE[nm]; k = sg(t, a, b); k = k * .75 + ease(k) * .25; c, d = smooth_path(pts, k); L = sum((y - x).length for x, y in zip(pts, pts[1:])); th = math.atan2(-d.x, d.y); s = ease(sg(t, b - .15, b + .3))
    dth = (th1 - th + math.pi) % math.tau - math.pi; hop = .10 * math.sin(math.pi * sg(t, b - .15, b + .3)); walking = a < t < b; ph = k * L * 9.2; am = min(1.0, max(0.0, (t - a) / .25), max(0.0, (b - .1 - t) / .35)) if walking else 0.0      # 腕のふりは進んだ距離から。足は feet()（置いた足が動かない）
    place_body(p, c, th + dth * ease(sg(t, b - .5, b + .2)), .020 * abs(math.sin(ph)) * am + hop - (LEG_DROP * (1 - s) + SIT_DROP * s) * SC1); legs_pose(p, s, feet(k * L, L) if walking else None); R = V3(p["body"]["R"]["rest"])
    if s < .5:
        sw = .16 * math.sin(ph) * am; pose_body(p["body"], V3((.178, -.775 + sw * .8, .91)), V3((-.178, -.775 - sw * .8, .91)))
    else: pose_body(p["body"], R, None)
PRESSER = "c0"; BTN_S = 0      # 次の局のボタンを押す人・どの席のボタンを指すか
def people(t):
    if FAST: return
    for nm, (C, s) in SEAT.items():
        p = PEOPLE[nm]; B = p["body"]; ph = p["idx"] * 1.7; R = V3(B["R"]["rest"]); hx = math.sin(t * .9 + ph)
        if nm in ("c4", "c5"): continue
        w = R.copy(); u = (t * .55 + ph * .37) % 4      # ときどき、山へ手をのばす
        if u < 1: k = math.sin(math.pi * u); w = R.lerp(TB(.10, -.30, TOP + .10), k)
        wl = None
        if nm in ("c0", "c1", "c2", "c3"):
            tau = t - B0 if t < TSB - .3 else t - TSB; a = sg(tau, -.15, .10) * (1 - sg(tau, 5.45, 5.7)); a *= 1 - (ease(sg(t, T6 - .45, T6 - .05)) if nm in ("c0", "c1") and t < TSB - .3 else 0)      # 両手で牌を真ん中へ集める（牌を押す計算と同じ動き）
            if a > 0: hr, hl = JS.hand(s, 1, tau), JS.hand(s, -1, tau); w = w.lerp(TB(hr[0], hr[1], TOP + hr[2] + .022), a); wl = V3(B["L"]["rest"]).lerp(TB(hl[0], hl[1], TOP + hl[2] + .022), a)
            if nm == PRESSER:
                b = math.sin(math.pi * sg(t, TBTN - .45, TBTN + .35)); w = w.lerp(TB(.066, -.075, TOP + .050 + lid_z(t)), ease(min(1, b * 1.5)))      # 次の局のボタン＝真ん中の台の、自分の側の丸いボタン
        if nm in ("c8", "c9", "c10", "c11"):      # セットの4人は、番のときに手を上げる
            a = ease(sg(t, TI["set"] + .1, TI["set"] + .5)) * (1 - ease(sg(t, TE["set"] - .1, TE["set"] + .5))); w = w.lerp(V3((.25 + .04 * math.sin(t * 9 + ph), -.74, 1.45)), a)
        pose_body(B, w, wl); B["head"].rotation_euler = (B["head"].rotation_euler[0], 0, math.radians(7 * hx))
    walk_in("c4", GUEST, t, TI["title"] + 1.9, TE["free"] - .55, math.pi / 2)
    walk_in("c5", CLERK, t, TI["member"] + .35, TE["member"] - .55, -math.pi / 2)
    if t > TE["member"] + .3:
        for nm in ("c4", "c5"): p = PEOPLE[nm]; pose_body(p["body"], V3(p["body"]["R"]["rest"]), None)
CARD = None      # 見本の札は字幕の側（jansou_clip.py）で出す

# ================= カメラ（1本の道） =================
def TT_(k, u): return TI[k] + (TE[k] - TI[k]) * u
CAMK = [  # (時刻, 場所, 見る所, レンズ)
    (0.0, (.80, -.98, 0.74), (0, 0, 0.613), 34), (TT_("hook", .95), (.54, -.62, 0.58), (0, 0, 0.574), 32),
    (TT_("title", .10), (.92, -1.45, 0.98), (0, -.05, 0.701), 32), (TT_("title", .20), (.45, -2.9, 1.4), (0, -.4, 0.95), 30), (TT_("title", .34), (.05, -6.4, 1.6), (0, -3.6, 1.5), 28), (TT_("title", .52), (.35, -11.6, 1.75), (0, -6.0, 2.75), 28), (TT_("title", .98), (.30, -12.0, 1.7), (0, -6.0, 2.6), 28),
    (TT_("free", .30), (.38, -9.0, 1.6), (0, -5.6, 1.35), 28), (TT_("free", .62), (.42, -5.9, 1.55), (-.7, -3.0, 1.05), 28), (TT_("free", 1.0), (-.25, -4.75, 1.62), (-2.2, -2.85, 0.95), 30),
    (TT_("member", .45), (-.55, -4.25, 1.75), (-2.6, -3.1, 0.95), 30), (TT_("member", 1.0), (-.95, -3.62, 1.86), (-2.80, -2.72, 0.92), 32),
    (TT_("set", .40), (.25, -3.7, 1.58), (2.2, -2.3, 0.98), 30), (TT_("set", .95), (.78, -3.50, 1.5), (2.35, -2.2, 0.98), 32),
    (TT_("hand", .35), (.95, -1.40, 1.86), (0, -.02, 0.78), 32), (TT_("hand", .95), (.70, -.86, 1.72), (0, 0, 0.77), 32),
    (TT_("drop", .16), (.40, -.50, 1.32), (0, 0, 0.76), 30), (TT_("drop", .37), (.17, -.22, 0.905), (0, 0, 0.722), 26), (TT_("drop", .64), (.105, -.135, 0.765), (-.01, .0, 0.58), 24),
    (TT_("drum", .12), (.10, -.165, 0.709), (0, .02, 0.569), 24), (TT_("drum", .92), (-.12, -.15, 0.703), (.02, .04, 0.569), 24),
    (TT_("magnet", .22), (-.028, -.170, 0.685), HP1, 62), (TT_("magnet", .95), (-.018, -.158, 0.682), HP1, 68),
    (TT_("suck", .24), (-.005, -.045, 0.681), (-.178, -.178, 0.608), 32), (TT_("suck", .92), (.02, .0, 0.698), (-.190, -.190, 0.621), 33),
    (TT_("flip", .20), (-.030, -.185, 0.685), (HP2 + HP3) / 2, 46), (TT_("flip", .95), (-.022, -.172, 0.682), (HP2 + HP3) / 2, 49), (TT_("reject", .52), (-.012, -.176, 0.687), (-.046, -.058, 0.664), 46), (TT_("reject", .95), (.03, -.13, 0.705), (-.03, -.03, 0.596), 32),
    (TT_("stack", .22), (-.06, -.045, 0.717), (-.07, -.262, 0.674), 27), (TT_("stack", .85), (.07, -.035, 0.722), (.03, -.262, 0.675), 27),
    (TT_("wait", .16), (.30, -.30, 0.736), (0, -.05, 0.701), 26), (TT_("wait", .42), (.70, -.88, 0.86), (0, 0, 0.712), 34), (TT_("wait", 1.0), (.72, -.96, 0.88), (0, 0, 0.712), 34),
    (TT_("two", .95), (.95, -.72, 0.93), (0, 0, 0.712), 34),
    (TT_("rise", .22), (.76, -.86, 1.66), (0, 0, 0.76), 33), (TT_("rise", .97), (.62, -.74, 1.52), (0, -.02, 0.77), 33),
    (TT_("outro", .16), (.45, -1.7, 2.1), (0, 0, 0.722), 28), (TT_("outro", .58), (.10, -4.7, 4.7), (0, -.55, 0.53), 32), (TT_("outro", 1.0), (0, -5.2, 5.3), (0, -.65, 0.53), 33)]
_CT = np.array([k[0] for k in CAMK]); _CV = np.array([[*k[1], *k[2], k[3]] for k in CAMK], float)
assert (np.diff(_CT) > 0).all(), "カメラの時刻の順がおかしい"
def _tan():
    h = np.diff(_CT); d = np.diff(_CV, axis=0) / h[:, None]; m = np.zeros_like(_CV)
    for i in range(1, len(_CT) - 1):      # 行きすぎない曲線（PCHIP）: 向きが変わる所で止まる
        a, b = d[i - 1], d[i]; w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; ok = a * b > 0; m[i][ok] = (w1 + w2) / (w1 / a[ok] + w2 / b[ok])
    return m
_CM = _tan()
def cam_at(t):
    t = max(_CT[0], min(_CT[-1], t)); i = min(len(_CT) - 2, int(np.searchsorted(_CT, t, side="right")) - 1); h = _CT[i + 1] - _CT[i]; u = (t - _CT[i]) / h
    v = (2 * u ** 3 - 3 * u ** 2 + 1) * _CV[i] + (u ** 3 - 2 * u ** 2 + u) * h * _CM[i] + (-2 * u ** 3 + 3 * u ** 2) * _CV[i + 1] + (u ** 3 - u ** 2) * h * _CM[i + 1]
    return V3(v[:3]), V3(v[3:6]), float(v[6])
cam_data = bpy.data.cameras.new("jcam"); cam_data.sensor_fit = "HORIZONTAL"; cam_data.sensor_width = 36; cam_data.clip_end = 300; cam_data.clip_start = .008; cam = bpy.data.objects.new("jcam", cam_data); add(cam); sc.camera = cam

# ================= 1コマ =================
def pose(t):
    loc, tgt, lens = cam_at(t); cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = lens; dist = (tgt - loc).length
    cam_data.dof.use_dof = True; cam_data.dof.focus_distance = dist; cam_data.dof.aperture_fstop = 2.8 if dist > .6 else 5.6 if dist > .2 else 9.0
    put(SETA, set_A(t)); put(SETB, set_B(t)); (aD, aF) = drum_ang(t); DRUM_E.rotation_euler = (0, 0, aD); FIN_E.rotation_euler = (0, 0, aF); GEAR2.rotation_euler = (0, 0, -aD * 6.6); LID.location = (0, 0, TOP + lid_z(t)); bpy.data.objects["lidp"].hide_render = lid_z(t) < .03      # ふたの柱は、上がっている間だけ（閉じると縮む）
    inside = max(abs(loc.x), abs(loc.y)) < .52 and loc.z < .78
    # 山の台: 待っている間は下・上がる時は上へ。出口の板はそのとき下がる
    zA = rise_A(t) if t > TE["stack"] else 0.0; zB = (TOP - ZW) * ease(sg(t, TBU, TBU + .8)) * (1 - ease(sg(t, TBU + 1.0, TBU + 1.4))); z = max(zA, zB)
    for e in TRAYS: e.location.z = ZW + z
    for o, s in PLATES: o.hide_render = z > .5 * (TOP - ZW); o.location.z = TOP - .006 - .03 * ease(z / .05)
    run = max(0, (t - T6) if t > T6 else t if t < TI["title"] + 1 else 0) * JS.VB      # ローラーとベルトの面が進んだ長さ（牌の進む速さと同じ）
    for w_ in WHEELS: w_.rotation_quaternion = Quaternion(w_["q"]) @ Quaternion((0, 0, 1), run / JS.RP)
    for o in RIBS: o.location = V3(o["b0"]) + BDIR * ((o["k"] + run) % o["L"])
    f_ = max(0, min(len(PUSHX) - 1.001, (t - B0) * SIMF)); a_ = int(f_)
    for s, o in enumerate(PUSHERS): o.location.x = PUSHX[a_, s] + (PUSHX[a_ + 1, s] - PUSHX[a_, s]) * (f_ - a_) - .003
    x = max(1 - ease(sg(t, TI["title"] + .1, TI["title"] + .9)), ease(sg(t, T6 + .6, T6 + 1.5)) * (1 - ease(sg(t, TI["rise"], TI["rise"] + .5))), ease(sg(t, TI["outro"] + .3, TI["outro"] + 1.0)))      # 透ける時
    set_x(BODYM, 1 - .93 * x); set_x(BODYK, 1 - .93 * x); set_x(BODYD, 1 - .95 * x); xo = ease(sg(t, TI["outro"] + .3, TI["outro"] + 1.2)); set_x(FELTM, 1 - .72 * xo); set_x(DRUMM, 1 - (0 if inside else .72 * x * (1 - xo)))      # 外から見るときは、ドラムも透かして中の牌を見せる
    for o in MLS: o.data.energy = o["e"] * (1.9 if inside else 6.0)
    for e in SPIN_T: e.rotation_euler = (0, 0, t * 2.4)
    INW.hide_render = not inside; [setattr(o_, "hide_render", not inside) for o_ in INC]
    for o_ in CASE: o_.hide_render = inside      # カメラが箱の中にいるときは、外の箱をかくす
    up = loc.z > 2.45 or t > TI["outro"] + .2
    for o in CEIL: o.hide_render = up
    for o in FRONT: o.hide_render = t > TI["outro"]
    k_ = ease(sg(t, TI["outro"] + .3, TI["outro"] + 1.6))      # 締め: 部屋の明かりを落として、卓の中の光を目立たせる
    for L, e_ in LAMPS: L.energy = e_ * (1 - .5 * k_)
    for o in ULS: o.data.energy = 2.2 * (1 + 3 * k_)
    WARM.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 * (1 - .8 * k_)
    people(t); heroes(t, loc); bpy.context.view_layer.update()

w = bpy.data.worlds.new("jw"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = hexc("#141C33"); w.node_tree.nodes["Background"].inputs[1].default_value = .55
post(bloom=.35, threshold=1.2, disp=.004); sc.render.use_motion_blur = False
r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 16; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.sample_clamp_indirect = 4
r_.use_persistent_data = True; r_.resolution_x, r_.resolution_y = SIZE; r_.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
# 字幕の側で引き出し線をのせる場所（コマごとの画面の位置）
ANCH = {"drumA": V3((.02, .10, .57)), "holeA": V3((0, 0, TOP)), "wheel": CPR, "topset": V3((-.05, -.10, TOP + .02)), "lowset": V3((.0, -WY, ZW + .02)), "wallA": V3((.0, -WY, ZW + .035)), "tableF": FC + V3((0, 0, 1.75)), "tableS": SC_ + V3((0, 0, 1.75)), "under": V3((0, 0, .57))}
def anchors():
    out = {}
    pts = dict(ANCH); pts["btn"] = LID.matrix_world @ (Rz(BTN_S) @ V3((.066, -.066, .0125))); pts["mag1"] = H1["mg"].matrix_world.translation; pts["mag2"] = H2["mg"].matrix_world.translation; pts["mag3"] = H3["mg"].matrix_world.translation; pts["mid2"] = H2["root"].matrix_world.translation; pts["mid3"] = H3["root"].matrix_world.translation
    if not FAST: pts["clerk"] = PEOPLE["c5"]["body"]["head"].matrix_world.translation + V3((0, 0, .32)); pts["guest"] = PEOPLE["c4"]["body"]["head"].matrix_world.translation + V3((0, 0, .32))
    for k, p in pts.items():
        v = world_to_camera_view(sc, cam, p)
        if v.z > 0: out[k] = [round(v.x, 4), round(1 - v.y, 4)]
    return out
if __name__ == "__main__" or True:
    json.dump(dict(fps=FPS, end=T_END, cuts=[dict(key=k, t=[T0[i], T0[i + 1]], lead=LEAD.get(k, .12)) for i, k in enumerate(KEYS)], ev=dict(drop=T6, lid=RB1, btn=TBTN, up=TUP, rb=RB, reject=TI["reject"] + 1.75, picks=sorted(round(v[2], 3) for v in PICK.values()))),
              open(os.path.join(OUT, "timeline.json"), "w"), ensure_ascii=False, indent=1)
    only = arg("--frames", ""); todo = eval(only, {"range": range, "NF": NF, "T": lambda k, u: int(TT_(k, u) * FPS)}) if only else range(NF)
    print("NF", NF, "END", round(T_END, 2), flush=True); import time
    AF = os.path.join(OUT, "anch.json"); AN = json.load(open(AF)) if os.path.exists(AF) else {}
    for f in ([todo] if isinstance(todo, int) else todo):
        fp = os.path.join(OUT, f"f{f:04d}.png")
        if os.path.exists(fp) and str(f) in AN: continue
        t0 = time.time(); pose(f / FPS); AN[str(f)] = anchors(); t1 = time.time(); json.dump(AN, open(AF, "w"))
        if "--norender" in sys.argv: continue
        r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, round(t1 - t0, 1), round(time.time() - t1, 1), flush=True)
    print("DONE", flush=True)

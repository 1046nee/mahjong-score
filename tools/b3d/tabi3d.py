# -*- coding: utf-8 -*-
"""「麻雀が日本に来るまで」の、物の場面（台本＝daihon_an.py の tabi・調べたこと＝docs/video-ideas.md「8」）。人の出る場面（yuki・america・cafe・ap_end）は tabi_hito.py、今の全自動卓（ima・harau・top・deji）は tabi_taku.py
  bpyvenv/bin/python tools/b3d/tabi3d.py --shots op@.5,fuda@.7 --tag --size 360x640 --samples 24 --out <フォルダ>
**主役は、一索の鳥**（2027-01-02 ユーザーの指定: どの場面にも出す・大きさをそろえる。飛ばす道具は tori_tobu.py の gtori・tobu）。op で牌から出て、mawaru で1周して飛び立ち、ima で手牌の一索にもどる
場面の中の動きは、秒 t で決める（声に合わせる。S_(場面, 何個目の言葉) ＝その言葉が始まる秒）"""
from kagaku3d import *
import json
import ichiso3d as I3, tenbo3d as TB
_t = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tori_tobu.py"); exec(compile(open(_t, encoding="utf-8").read(), _t, "exec"))
bo = TB.bo
RX = lambda a: Matrix.Rotation(a, 3, "X"); RY = lambda a: Matrix.Rotation(a, 3, "Y"); RZ = lambda a: Matrix.Rotation(a, 3, "Z")
C34 = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]
SEC = dict(op=2.55, mawaru=2.5, toki=2.6, fuda=2.9, hone=3.2, michi=2.2, yuki=5.0, america=4.0, umi=2.6, cafe=3.5, machi=3.4, akari=5.24, kieru=2.38, riichi=2.6, ima=2.8, harau=2.0, top=1.9, deji=3.9, ap_end=5.06); SAY = {}
_f = arg("--tl", "") or os.environ.get("TABI_TL", "") or os.path.join(os.path.dirname(os.environ.get("PH_CACHE", "/tmp/claude-0/s/514963893110/scratchpad/ph")), "v9", "tabi", "tl.json")
if os.path.exists(_f): [(SEC.__setitem__(s["key"], s["t"][1] - s["t"][0]), SAY.__setitem__(s["key"], [x[0] - s["t"][0] for x in s["say"]])) for s in json.load(open(_f, encoding="utf-8"))]
S_ = lambda k, j: SAY[k][j] if k in SAY else 0.0
T_ = lambda t, a, d: smooth((t - a) / d)
def kugiri(u, *K):
    """K＝(u, 値) の並び。間は、ゆっくり始まって、ゆっくり止まる"""
    if u <= K[0][0]: return K[0][1]
    for (a, p), (b, q) in zip(K, K[1:]):
        if u <= b: return p + (q - p) * smooth((u - a) / (b - a))
    return K[-1][1]
KW, KL = .238, .318      # 一索の紙の札の大きさ（hone で、骨の牌にぴたっと重なる）
def fuda_mesh(c="s1"):
    """紙の札（うすい紙に、一索の鳥）。表は +Z"""
    n = c + "kami"
    if n not in X3._T:
        X, Y, d, col = omote(c, (110, 150)); h, w = d.shape; base = np.array(hx("#E9D7A6")[:3]); C = np.where((d > .22)[..., None], np.clip(col, 0, 1) ** 2.2 * .90, base); V = np.stack([X * .90, Y * 1.02, np.full_like(X, .0072)], -1).reshape(-1, 3); I = np.arange(h * w).reshape(h, w); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); k = len(V)
        B = [(sx * KW / 2, sy * KL / 2, z) for z in (-.006, .006) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; G = [(0, 3, 2, 1), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]; me = bpy.data.meshes.new("kami_" + c); me.from_pydata(V.tolist() + B, [], F.tolist() + [tuple(k + q for q in f) for f in G])
        ca = me.color_attributes.new("iro", "FLOAT_COLOR", "POINT"); A = np.concatenate([C.reshape(-1, 3), np.tile(base, (8, 1))]); ca.data.foreach_set("color", np.concatenate([A, np.ones((len(A), 1))], -1).astype(np.float32).ravel()); m = mat("kamiiro", "#E9D7A6", .85); nt = m.node_tree; q = nt.nodes.new("ShaderNodeVertexColor"); q.layer_name = "iro"; nt.links.new(q.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); me.materials.append(m); X3._T[n] = me
    return n
def furu(c): o = furuhai(c, (0, 0, -90)); bpy.data.objects.remove(o, do_unlink=True); return c + "furu"
def T(name, c, p, M=None, k=1.0):
    """名前つきの牌。M＝向き（単位行列で、寝かせて表が上）"""
    o = tile(c, p, (0, 0, 0), k); o.name = name
    if M: o.rotation_euler = M.to_euler()
    return o
TATSU = RX(math.pi / 2)      # 立てて、表を手前へ
def ochi(t, h=1.4, n=.10):
    """落ちて、小さく1回はねる高さ。t＝0 で h・1 で床"""
    if t <= 0: return h
    if t < 1: return h * (1 - t * t)
    q = (t - 1) / .5; return n * 4 * q * (1 - q) if q < 1 else 0.0
FUDE = lambda tx, p, s, m, rot=(0, 0, 0), par=None: _fude(tx, p, s, m, rot, par)
def _fude(tx, p, s, m, rot, par):
    c = bpy.data.curves.new("fude", "FONT"); c.font = bpy.data.fonts.load(os.environ.get("CZ_FUDE") or os.environ["CZ_FONT"], check_existing=True); c.body = tx; c.size = s; c.align_x = "CENTER"; c.align_y = "CENTER"; c.materials.append(m); o = add(bpy.data.objects.new("fude", c)); o.location = p; o.rotation_euler = rot; o.parent = par; return o
def lampu(p, u, k=1.0):
    """油の灯り（小さな皿と、ゆれる火）"""
    p = V3(p); d = mat("touki", "#6B4A32", .7); cyl(p + V3((0, 0, .04 * k)), .20 * k, .08 * k, d, 32, .02); cyl(p + V3((0, 0, .36 * k)), .05 * k, .58 * k, d, 24); cyl(p + V3((0, 0, .68 * k)), .13 * k, .10 * k, d, 32, .01, .24 * k); f = tama(p + V3((0, 0, .86 * k)), .075 * k, mat("hi", "#FFB64A", .5, 22), (1, 1, 2.0 + .22 * math.sin(u * 21))); f.name = "hi"; point(p + V3((0, -.12, .95 * k)), 75 * k * k * (1 + .07 * math.sin(u * 17)), "#FFB45C", .10)
def mafuda(name, i, e):
    """昔の札の絵: 銭（丸）・ひもに通した銭（棒）・萬の字。1枚の親 e に付ける。大きさは KW×KL の2.2倍"""
    s = 2.2; w, h = KW * s, KL * s * 1.15; b = box((0, 0, 0), (w, h, .012), mat("fudagami" + str(i % 3), ("#E9D7A6", "#E2CC96", "#EEDDB2")[i % 3], .85), bev=.004, par=e); b.name = name; ink, red = mat("sumi", "#2A2018", .8), mat("shu_", "#A8342A", .7); fr = [box((x, y, .0065), d, ink, bev=0, par=e) for x, y, d in ((0, h / 2 - .03, (w - .05, .010, .003)), (0, -h / 2 + .03, (w - .05, .010, .003)), (w / 2 - .03, 0, (.010, h - .05, .003)), (-w / 2 + .03, 0, (.010, h - .05, .003)))]; g = i % 3; n = i // 3 % 5 + 1
    [setattr(tama((-w / 2 + .075, h / 2 - .10 - .075 * j, .008), .030, (red, ink, mat("ai", "#2C5A6E", .8))[g], ((1, 1, .1), (.5, 1.2, .1), (1.1, .6, .1))[g], e), "name", f"{name}i{j}") for j in range(1 + n % 3)]      # 左上の、小さな印（扇に開いた時に、ここだけ見える）
    if g == 0: [fuchi((0, h * (.30 - .15 * j), .009), .055, red if j % 2 else ink, .010, 24).__setattr__("parent", e) for j in range(n)]
    elif g == 1: [box((-.10 + .10 * (j % 3), h * (.22 - .34 * (j // 3)), .008), (.030, .22, .004), ink if j % 2 else red, bev=0, par=e) for j in range(n)]
    else: FUDE("一二三四五"[n - 1], (0, h * .25, .008), .27, ink, (0, 0, 0), e); FUDE("萬", (0, -h * .10, .008), .30, red, (0, 0, 0), e)
def zeni(p, r, m, name, par=None, seg=28):
    """まん中に四角い穴のあいた、昔のお金（軸は Z）"""
    k = "zeni_%.4f" % r
    if k not in X3._T:
        n = 32; h = r * .11; q = r * .26; A = [(r * math.cos(TAU * i / n + math.pi / 4), r * math.sin(TAU * i / n + math.pi / 4)) for i in range(n)]; B = [(lambda a: (q * math.cos(a) / max(abs(math.cos(a)), abs(math.sin(a))), q * math.sin(a) / max(abs(math.cos(a)), abs(math.sin(a)))))(TAU * i / n + math.pi / 4) for i in range(n)]; C = [(x * .82, y * .82) for x, y in A]; L = [(A, -h), (A, h), (C, h), (C, h * .55), (B, h * .55), (B, -h * .55), (C, -h * .55), (C, -h)]; me = bpy.data.meshes.new(k); me.from_pydata([(x, y, z) for P, z in L for x, y in P], [], [(i + n * a, (i + 1) % n + n * a, (i + 1) % n + n * ((a + 1) % 8), i + n * ((a + 1) % 8)) for a in range(8) for i in range(n)]); me.materials.append(m); me.name = k; X3._T[k] = me
    o = add(bpy.data.objects.new(name, X3._T[k])); o.location = p; o.parent = par; return o
def yukifuri(u, n, B, r, seed=2, sp=1.0, kaze=.5):
    rd = random.Random(seed); P, I = [], []; H = B[2][1] - B[2][0]
    for i in range(n): x, y, z, s, a = rd.uniform(*B[0]), rd.uniform(*B[1]), rd.random(), rd.uniform(.8, 1.3), rd.uniform(0, TAU); v = z + u * s * sp; f = v % 1; P.append((x + kaze * f + .10 * math.sin(u * 6 + a), y, B[2][1] - H * f)); I.append(i + 1000 * int(v))
    return tsubu(P, r, mat("yuki_", "#FFFFFF", .6, .8), ids=I)
def ie(p, w, d, h, c, k=1.0, yaw=0.0):
    """雪をかぶった、木の家"""
    e = add(bpy.data.objects.new("ie", None)); e.location = p; e.rotation_euler = (0, 0, yaw); e.scale = (k,) * 3; box((0, 0, h / 2), (w, d, h), mat("ita" + c, c, .8), bev=.01, par=e); t = w * .30; me = bpy.data.meshes.new("hafu"); me.from_pydata([(-w / 2, -d / 2, h), (w / 2, -d / 2, h), (0, -d / 2, h + t), (-w / 2, d / 2, h), (w / 2, d / 2, h), (0, d / 2, h + t)], [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)]); me.materials.append(mat("ita" + c, c, .8)); add(bpy.data.objects.new("hafu", me)).parent = e; an = math.atan2(t, w / 2); L_ = math.hypot(t, w / 2) + .14; [box((s * (math.cos(an) * L_ / 2 - .0), 0, h + t - math.sin(an) * L_ / 2 + .05), (L_, d + .18, .13), mat("yukiyane", "#F2F7FF", .8, sss=.2), (0, s * an, 0), .05, e) for s in (-1, 1)]; [box((x, -d / 2 - .01, h * .52), (.22, .03, .30), mat("madoY", "#FFC96A", .5, 5), bev=.01, par=e) for x in np.linspace(-w * .32, w * .32, max(2, int(w / .5)))]
NX, NY = 40, 50      # 40×50＝2,000軒
_MA = {}
def machinami():
    """2,000軒の、場所・大きさ・灯りの色（一索の絵の色）。1度だけ決める"""
    if not _MA:
        rd = random.Random(1937); X, Y, d, col = omote("s1", (NX * 6, NY * 6)); d6 = d.reshape(NY, 6, NX, 6).mean((1, 3)); w = d[..., None]; c6 = (col * w).reshape(NY, 6, NX, 6, 3).sum((1, 3)) / np.maximum(w.reshape(NY, 6, NX, 6, 1).sum((1, 3)), 1e-3); L = []
        for j in range(NY):
            for i in range(NX): L.append((((i - (NX - 1) / 2) * .10 + (i // 5 - 3.5) * .045 + rd.uniform(-.012, .012), (j - (NY - 1) / 2) * .10 + (j // 5 - 4.5) * .045 + rd.uniform(-.012, .012)), rd.uniform(.05, .13), float(d6[j, i]), c6[j, i], rd.random(), rd.random()))
        _MA["L"] = L
    return _MA["L"]
def hako_mesh(name, B, m, C=None):
    """たくさんの箱を、1つの網にする。B＝(x, y, z の下, 幅, 奥行き, 高さ)・C＝箱ごとの色"""
    B = np.array(B, float); n = len(B); c = np.array([(sx, sy, sz) for sz in (0, 1) for sx, sy in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]); V = (B[:, None, :3] + c[None] * B[:, None, 3:]).reshape(-1, 3); f = np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); F = (f[None] + 8 * np.arange(n)[:, None, None]).reshape(-1, 4); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(m)
    if C is not None: ca = me.color_attributes.new("iro", "FLOAT_COLOR", "POINT"); A = np.repeat(np.concatenate([np.array(C), np.ones((n, 1))], 1), 8, 0); ca.data.foreach_set("color", A.astype(np.float32).ravel())
    return add(bpy.data.objects.new(name, me))
def machi_no_akari(on, k=6.0):
    """町と灯り。on(x, y, a, b)＝その家の灯りの大きさ 0〜1"""
    L = machinami(); hako_mesh("ie_", [(x, y, 0, .082, .082, h) for (x, y), h, *_ in L], mat("ie_yoru", "#3A4C74", .8)); m = mat("akari_", "#FFC96A", .5, k); nt = m.node_tree
    if "iro" not in nt.nodes: q = nt.nodes.new("ShaderNodeVertexColor"); q.name = "iro"; q.layer_name = "iro"; b = nt.nodes["Principled BSDF"].inputs; nt.links.new(q.outputs[0], b["Emission Color"]); nt.links.new(q.outputs[0], b["Base Color"])
    B, C = [], []; warm = np.array(hx("#FFB347")[:3])
    for (x, y), h, d, c, a, b in L: g = on(x, y, a, b); e = d > .16; w = (.074 if e else .034) * g; B.append((x, y, h * .6, max(1e-4, w), max(1e-4, w), h * .4 + .012 if g > .02 else 1e-4)); C.append(np.clip(np.clip(c, 0, 1) ** 2.6 * 1.3 + .01, 0, 1) if e else warm * .55)
    hako_mesh("akari", B, m, C); box((0, 0, -.06), (40, 40, .1), mat("jimen_y", "#0C1424", .9), bev=0)
def kam(t, w, el, az=0.0, up=.46, k=3.2, fs=None):
    """t を、画面の上から up の所に置く。w＝t の所の横幅・el＝見下ろす度・az＝右へ回りこむ度・k＝はなれ（横幅の何倍）"""
    e, a = math.radians(min(el, 89.9)), math.radians(az); D = w * k; t = V3(t); cam(t + V3((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * D, t, 36 * D / w, fs); d = sc.camera.data; d.shift_y = -(.5 - up) * 16 / 9; d.clip_start = .05; sc.camera.rotation_euler = (math.pi / 2 - e, 0, a)
def nuno(c="#17805A", z=0.0, n="nuno"): box((0, 6.5, 3), (60, .1, 12), mat("oku_k", "#2C6B5A", .9, .45), bev=0).name = "oku_k"; o = box((0, 0, z - .1), (60, 60, .2), mat("nuno" + c, c, .95), bev=0); o.name = n; return o
def akari3(C=(0, 0, 0), s=1.0, k=1.0, warm="#FFE8C8", cool="#D5ECFF"): C = V3(C); [light(C + V3(p) * s, C, e * k * s * s, c, z * s) for p, e, c, z in (((-3.6, -4.6, 5.4), 430, warm, 2.6), ((4.2, -3.6, 3.2), 190, cool, 2.6), ((1, 4.6, 4.8), 260, "#FFFFFF", 2.4))]
# ---- 一索の鳥 ----
B1 = 3.850e-4 * 500      # 牌の大きさ 1 の時、鳥の 500px が何か（牌の絵と、ぴったり重なる大きさ）
SY = 1.0366              # 13度上から見た時に、牌の絵のたてが、鳥と重なる倍率
ZC = (I3.V0 - 389) / I3.PX / I3._C
def hako_(o, M3, p, k): m = (M3.to_4x4()) @ Matrix.Diagonal((k[0], k[1], k[2], 1)); m.translation = V3(p); o.matrix_world = m
def es5(x): x = cl(x); return x * x * x * (x * (6 * x - 15) + 10)
def ichi(q, P, k=1.0, c="s1", mawaru=0.0, t=0.0, sagaru=True, hanare=0.0, e=None, e_nokosu=False):
    """絵 → 本物（ichiso_shot.py と同じ動き）。q＝秒（.70 うき上がる・2.35 ならび始め・3.30 から回る）。P＝始めの牌の、底のまん中。返すのは 鳥の足もと"""
    b = B1 * k; r = es5((q - 2.0) / .95) if sagaru else 0; s = es5((q - .65) / .85) if sagaru else 0; h = TL * k * SY / 2; zc = P[2] + h; z0 = zc - ZC * b      # 絵の足もとの高さ
    off = V3((.64 * r + hanare, .46 * s - .30 * es5((q - 2.7) / .25), 0)) * b; yh = P[1] - TT * k / 2 - .0015 * k
    o = tile("z5" if q > .70 and not e_nokosu else c, (0, 0, 0)); o.name = "te6"      # 絵が鳥になったら、牌は白く（絵と鳥が二重に見えない）
    hako_(o, TATSU, V3((P[0] + off.x, P[1] + off.y * 2.2, zc)), (k, k * SY, k))
    f = es5((q - .70) / 1.45)
    if q < .70: return V3((P[0], yh, z0))
    g = es5((q - 2.0) / .95) if sagaru else 0; p = V3((P[0] - .60 * b * g, yh, lerp(z0, P[2] + .002, g)))
    if e: e(p, b); return p
    tori(p + RZ(-mawaru) @ V3((-.06, -.06, 0)) * b + V3((.06, .06, 0)) * b, b, f, RZ(-mawaru), .10 * math.sin((q - .7) * 5) * es5((q - 1.2) / .5) * (1 - es5((q - 1.8) / .5)), t, 0, 0, 1 - .7 * es5((q - 1.85) / .4)); return p
# ---- 1 手牌の一索の絵が、うき上がって、本物の鳥になる ----
TE14 = ("m2", "m3", "m4", "p4", "p5", "p6", "s1", "s2", "s3", "s7", "s8", "s9", "z7", "z7")      # 二三四・四五六・一二三・七八九・中中（始めと終わりで同じ手）
XT = lambda i: (i - 6.5) * TW * 1.02; HERO = 6; PH = V3((XT(HERO), -3.4, .0)); KD = 1.62      # 主役が止まる所・その時の大きさは変えない（カメラが寄る）
def yama3():
    k = .80
    for s, n in ((0, 17), (1, 13), (3, 15)):
        for i in range(n):
            for j in (0, 1): T(f"yama{s}_{i}_{j}", "z5", V3((0, 2.0, 0)) + RZ(s * math.pi / 2) @ V3(((i - 8) * TW * k * 1.01, 2.1 if s else 1.72, TT * k * (j + .5))) + V3((0, .3 - (.9 if s else 0), 0)), RZ(s * math.pi / 2) @ RX(math.pi), k)
def te13(): [T(f"te{i}", c, (XT(i), 0, TL / 2), TATSU) for i, c in enumerate(TE14) if i != HERO]
OPQ = 1.05      # op で、牌が止まる秒
def heya_op(): sora("#123C33", "#2E6E5C", .85, False); nuno(); te13(); yama3()
def s_op(u=.5):
    t = u * SEC["op"]; heya_op(); g = smooth(t / .90); up = .46 * math.sin(math.pi * cl(t / .92)) ** .8; q = .70 + (t - OPQ) * .88 if t > OPQ else 0
    P = V3((XT(HERO), lerp(0, PH.y, smooth((t - .12) / .76)), up)); ichi(q, P, 1.0, t=t); w = kugiri(t, (0, 1.75), (.92, .54), (2.08, .53), (SEC["op"], .43)); el = lerp(17, 13, g); kam((P.x + .0, P.y - .09, P.z + .155 + .085 * smooth(t / .9) * (1 - smooth((t - 2.08) / (SEC["op"] - 2.08)))), w, el, 0, .45, 4.0, 5.6 if t < .9 else 9)      # 題（上の板）の下に、鳥の羽まで入る高さ
    akari3((XT(HERO), PH.y * g, .2), .62, .95)
QM = .70 + (SEC["op"] - OPQ) * .88      # op の終わりの進み
def s_mawaru(u=.5):
    """牌の絵と、本物がならぶ → 鳥が、すばやく1周 → しゃがんで、羽ばたき、画面の上へ飛んでいく（止まらない。2027-01-02 ユーザーの指定）"""
    t = u * SEC["mawaru"]; heya_op(); q = QM + (3.35 - QM) * smooth(t / .36); a = TAU * smooth((t - .22) / .92); z = T_(t, .06, .50); J = 1.20; v = max(0, t - J)
    def e(p, b):
        g = smooth(v / .30); w = v * v; yaw = -1.25 * smooth(v / .55); M_ = RZ(-a + yaw) @ RX(-.30 * g * (1 - smooth((v - .5) / .4))); h = (.95 if g > 0 else .10) * math.sin(t * TAU * 3.4); ku = -.022 * math.sin(math.pi * cl((t - J + .20) / .26)); P_ = p + V3((-.11 * w - .03 * g, -.10 * w, ku + .30 * w + .06 * g)); tori(P_ + RZ(-a) @ V3((-.06, -.06, 0)) * b + V3((.06, .06, 0)) * b, b, 1.0, M_, h, t, 0, g, .4, flap=(.05 + .85 * math.sin(t * TAU * 3.4)) * (1 - smooth((v - .55) / .4)), tome=1 - smooth((v - .30) / .45))      # しゃがんで、大きく羽ばたいて飛び立つ → 羽を広げて、すべる
    ichi(q, PH, 1.0, t=t, hanare=.50 * z, e=e); up = .085 * smooth(v / .7)
    kam((lerp(PH.x + .005, PH.x - .115, z), PH.y - .09, lerp(.150, .140, z) + up), lerp(lerp(.43, .50, T_(t, 0, .36)), .42, z) + .10 * smooth(v / .8), 13, 0, .46, 4.0, 9); akari3((XT(HERO), PH.y, .2), .62, .95)
# ---- 時間をさかのぼって、中国へ ----
def s_toki(u=.5):
    """鳥が、西へ飛ぶ。地球が、逆に1回と少し回る（上の年は、clip_tabi.py が 2027 → 1600 と戻す）→ 中国の上で、ゆっくりになる"""
    t = u * SEC["toki"]; D = SEC["toki"]; hosizora(); chikyu(); q = es5(t / (D - .45)); lo = lerp(138 + 300, 116, q); la = lerp(34, 33, q); gtaiyo(lo, 30); gcam(lo, la, lerp(1.95, 1.62, q), 15, 50, 2.0, 0)
    tobu(t, .42, (0, 1.12, .60, -75, .24), (.35, .62, .40, -80, .28), (D - .8, .48, .36, -72, .28), (D - .2, .46, .40, -35, .27), (D, .46, .42, -25, .27), tilt=lerp(.75, .35, q), li=10)
# ---- 2 400年ほど前の、40枚の紙の札 ----
def s_fuda(u=.6):
    """灯りの前の、木の台。40枚の細長い札が、扇に開く（台の上に、重ねて寝かせる。うかせない） → 3種類の絵に寄る"""
    t = u * SEC["fuda"]; sora("#1B100A", "#4A2C1A", .55, False); box((0, 0, -.15), (30, 16, .3), mat("dai_", "#7A4430", .8), bev=0); [lampu((x, 2.55, 0), t * .3 + x, .95) for x in (-1.35, 1.35)]; op = T_(t, .25, 1.15); N = 37; O = V3((0, -.72, 0))
    for i in range(N):
        a = ((i - (N - 1) / 2) / (N - 1)) * 2.20 * op; e = add(bpy.data.objects.new(f"ogi{i}", None)); e.rotation_euler = (0, 0, -a); e.location = O + RZ(-a) @ V3((0, 1.62, .008 + .0135 * i)); mafuda(f"fd{i}", i if i < 6 else i + 3, e); e.scale = (.80,) * 3
    for j, i in enumerate((6, 7, 8)): e = add(bpy.data.objects.new(f"da{j}", None)); e.location = ((j - 1) * .62, -.36, .008); mafuda(f"daf{j}", i, e)
    q = T_(t, S_("fuda", 1) - .25, .65); light((-3, -4, 6), (0, 0, 0), 560, "#FFD9A8", 3); light((3, -3, 5), (0, 0, 0), 300, "#FFE9D0", 3); kam((0, lerp(.55, .42, q), .05), lerp(4.05, 3.72, q), lerp(50, 56, q), lerp(-5, 4, u), .52, 3.2); tobu(t, 4.0, (0, 1.12, .12, -60, TH), (.60, .66, .25, -40, TH), (1.15, .50, .295, 0, TH), (9, .50, .295, 0, TH), tilt=.30, li=14)
# ---- 3 紙の札の絵が、骨と竹の牌になる ----
HN = ("p3", "s3", "m3")
def s_hone(u=.5):
    """3枚の紙の札（筒子・索子・萬子）。鳥が上を通ると、左から順に、くるっと返って、**同じ絵の、骨と竹の牌**になる（紙の絵が牌の絵になった、と分かるように）"""
    t = u * SEC["hone"]; room("#3F7C74", "#12343A", .9, "#1E5A55", 0, .8); K = 2.75; z = TL * K / 2 + .001; A = [S_("hone", 1) + .10 + .34 * j for j in range(3)]
    for j, c in enumerate(HN):
        x = (j - 1) * .86; r = cl((t - A[j]) / .36); a = math.pi * 2 * smooth(r); h = .16 * math.sin(math.pi * r); M_ = RZ(-a + lerp(0, -.30, smooth(r)))
        if r < .5: o = tile(fuda_mesh(c), (x, 0, z + h), (0, 0, 0), K); o.rotation_euler = (M_ @ RX(-.04) @ TATSU).to_euler(); o.name = f"kamiF{j}"
        else: T(f"honeF{j}", furu(c), (x, 0, z + h), M_ @ TATSU, K)
    akari3((0, 0, .7), .95, 1.05, "#FFEBD0"); kam((0, 0, .50), 2.95, 9, 0, .56, 3.2); tobu(t, 3.6, (0, .10, .20, 40, TH), (A[0], .20, .29, 70, TH), (A[1], .50, .26, 70, TH), (A[2] + .1, .80, .28, 60, TH), (A[2] + .8, .62, .27, -30, TH), (9, .56, .27, 0, TH), tilt=.45, li=14)
# ---- 4 地球の上で、道が2つに分かれる ----
def M(c, r=.6, e=0.0, me=0.0, co=0.0): return mat(f"tb{c}{r}{e}{me}{co}", c, r, e, me, co)
TEX = os.environ.get("SEKAI_TEX") or os.path.join(os.path.dirname(os.environ.get("PH_CACHE", "/tmp/claude-0/s/514963893110/scratchpad/ph")), "sekai", "tex")
def e_mat(n, emit=0.0, rough=.7, alpha=False, box_=0.0):
    k = f"te_{n}{emit}"; m = bpy.data.materials.get(k)
    if m: return m
    m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; x = nt.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(os.path.join(TEX, n + ".png"), check_existing=True); nt.links.new(x.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit: nt.links.new(x.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sekai_chikyu.py"), encoding="utf-8").read(), "sekai_chikyu.py", "exec"))      # 地球（9番と同じ物。読むだけ）
MICHI = dict(kita=((118, 31), (131, 31), (143, 36), (147, 42), (142.8, 46.7)), higashi=((118, 31), (140, 27), (168, 30), (200, 36), (237, 38), (262, 39)), kaeri=((262, 39), (232, 35), (200, 30), (170, 28), (152, 31), (139.7, 35.7)))      # ①北（中国 → 樺太）・②東（中国 → アメリカ）。見せるための形
def michi_g(L, s):
    """道 L の、s（0〜1）の所の（経度, 緯度）"""
    x = s * (len(L) - 1); i = min(len(L) - 2, int(x)); f = x - i; P = [L[max(0, i - 1)], L[i], L[i + 1], L[min(len(L) - 1, i + 2)]]; c = lambda j: .5 * (2 * P[1][j] + (P[2][j] - P[0][j]) * f + (2 * P[0][j] - 5 * P[1][j] + 4 * P[2][j] - P[3][j]) * f * f + (3 * P[1][j] - P[0][j] - 3 * P[2][j] + P[3][j]) * f ** 3); return c(0), c(1)
def michi_(k, s, r=.0062):
    m = M("#FFD24A" if k == "kita" else "#FF8A4A", .4, 2.5); n = 46 if k == "kita" else 90
    for i in range(n + 1):
        if i / n <= s: tama(gp(*michi_g(MICHI[k], i / n), 1.022), r, m).name = f"michi_{k}{i}"
def s_michi(u=.6):
    """地球。中国から、北と東へ、光る道が2本のびる。鳥は、2つの道を見くらべる"""
    t = u * SEC["michi"]; hosizora(); chikyu(); a = S_("michi", 1); michi_("kita", smooth((t - a + .15) / .55)); michi_("higashi", .62 * smooth((t - a - .25) / .75)); o = cyl((0, 0, 0), .014, .008, M("#F2542A", .5, 1.2), 32); o.location = gp(118, 31, 1.022); o.rotation_euler = gp(118, 31).to_track_quat("Z", "Y").to_euler(); o.name = "tenC"
    gtaiyo(140, 32); q = smooth(t / 1.1); gcam(lerp(124, 146, q), lerp(33, 37, q), lerp(1.70, 2.20, q), 14, 50, 2.0, 0); tobu(t, .5, (0, .46, .38, -25, .27), (.5, .36, .30, 0, TH), (a + .1, .30, .285, 35, TH), (a + .6, .32, .285, 75, TH), (9, .34, .29, 60, TH), tilt=.3, li=10)
FUDA["michi"] = [("① 北", gp(143.5, 51.5, 1.03), (S_("michi", 1) + .35) / SEC["michi"]), ("② 東", gp(176, 33, 1.03), (S_("michi", 1) + .70) / SEC["michi"])]
def s_umi(u=.5):
    """② の続き: アメリカから、光る道が、海をわたって、東京へ。鳥が、英語の説明書を足につかんで運ぶ"""
    t = u * SEC["umi"]; D = SEC["umi"]; hosizora(); chikyu(); michi_("kita", 1, .0052); v = smooth((t - .05) / (D - .55)); michi_("kaeri", v); lo, la = michi_g(MICHI["kaeri"], v); gtaiyo(lo, 32); gcam(lo + 4 * (1 - v), la, lerp(1.85, 1.60, v), 15, 50, 2.0, 0)
    if v > .97: o = cyl((0, 0, 0), .016, .008, M("#F2542A", .5, 1.2), 32); o.location = gp(139.7, 35.7, 1.022); o.rotation_euler = gp(139.7, 35.7).to_track_quat("Z", "Y").to_euler(); o.name = "tenT"
    K = ((0, .70, .36, -72, TH), (D * .45, .46, .325, -72, TH), (D + .3, .44, .30, -55, TH)); w, R = gamen(.5, .5, .5)[1:]; hakobu(t, D - .46, gamen(.52, .335, .5)[0], gp(139.7, 35.7, 1.05), lambda p, w_, s_: hon_(p, R, w * 1.35 * (1 - .75 * w_), s_), K, T=.30, li=10)
def hon_(p, R, w, s_=0.0):
    """くちばしにくわえた、英語の説明書（上のはしが p）。w＝画面の横幅にあたる長さ"""
    e = add(bpy.data.objects.new("hon", None)); m = Matrix((R.col[0], -R.col[2], R.col[1])).transposed() @ RY(s_) @ RZ(.12) @ RX(.18); e.matrix_world = Matrix.Translation(Vector(p) - (m @ V3((0, 0, w * .070)))) @ m.to_4x4()
    box((0, 0, 0), (w * .105, w * .010, w * .145), M("#8C2F2A", .7), bev=0, par=e); box((w * .002, -w * .006, 0), (w * .095, w * .006, w * .135), M("#F6ECD0", .85), bev=0, par=e); [box((w * .002, -w * .0098, w * (.045 - .022 * i)), (w * (.070 if i else .050), w * .001, w * .007), M("#A8342A" if i == 0 else "#5A5048", .8), bev=0, par=e) for i in range(5)]
FUDA["umi"] = [("東京", gp(139.7, 30.5, 1.03), (SEC["umi"] - .50) / SEC["umi"])]
# ---- 10 ポンより、チーが先 ----
def hai2(n, c, x, y, K, rz=0.0, z=0.0): return T(n, c, (x, y, TT * K / 2 + .002 + z), RZ(rz), K)
def s_machi(u=.55):
    """緑の布の真上。捨てられた五萬に、左からポンの2枚・右からチーの2枚 → チーが取る → 立て方も、ばらばら"""
    t = u * SEC["machi"]; b = 99      # 「まちがいだらけ」の立て方の絵は、使わない（2027-01-02）
    if t < b:
        sora("#123C33", "#2E6E5C", .8, False); nuno(); K = 2.0; w, l = TW * K, TL * K; p0, p3 = .20, S_("machi", 1) - .30; d = smooth((t - p0) / .40); g = smooth((t - p3) / .42); xr = .86
        q3 = smooth((t - p3) / .22); q4 = smooth((t - p3 - .14) / .26); P1 = V3((.05, .72 + l / 2, 0))
        d1 = smooth((t - p3 - .18) / .3); [hai2(f"pon{j}", "m5", -.74 + (j - .5) * w * 1.03, -.35 - .12 * d1, K) for j in (0, 1)]
        [hai2(f"chi{j}", c, xr + (j * 2 - 1) * w * 1.03, -.35, K) for j, c in enumerate(("m4", "m6"))]; akari3((0, 0, 0), .9, .95); kam((.10, -.22, .1), lerp(3.35, 3.20, u), 72, 0, .47, 3.2); hakobu(t, .40, P1 + V3((0, .34, .5)), P1, lambda p, w_, s_: hai2("sute", "m5", lerp(p.x, xr, q3), lerp(p.y - l / 2, -.35, q4), K, s_ * .6, p.z), ((-.05, -.20, .06, 60, TH), (p3 + .15, .50, .255, 30, TH), (p3 + .75, .74, .30, 0, TH), (9, .74, .30, -35, TH)), T=.20, li=5); return
    v = t - b; sora("#123C33", "#2E6E5C", .8, False); nuno(); K = 1.9; L = (("m1", 0, 0), ("p3", 1, 0), ("s7", 0, 1), ("z2", 0, 0), ("m8", 2, 0), ("p6", 0, 1))
    W_ = [TW * K if s < 2 else TL * K for _, s, _ in L]; x = -(sum(W_) + .09 * (len(L) - 1)) / 2
    for j, ((c, s, r), w) in enumerate(zip(L, W_)):      # s 1＝表を向こうに・2＝横だおし・r＝上下さかさ
        R = TATSU if s == 0 else RZ(math.pi) @ TATSU if s == 1 else RY(math.pi / 2) @ TATSU; R = R @ RZ(math.pi) if r else R; h_ = ochi((v + .05 - .07 * j) / .22, 1.5, .05); T(f"ba{j}", c, (x + w / 2, 0, (TL if s < 2 else TW) * K / 2 + .002 + h_), R, K); x += w + .09
    akari3((0, 0, .2), .9, .95); kam((lerp(-.16, .02, smooth(v / 1.7)), 0, .32), lerp(3.45, 3.80, smooth(v / 1.5)), 22, lerp(-14, 10, smooth(v / 1.7)), .47, 3.2)
# ---- 11・12 町の灯り ----
def s_akari(u=.8):
    """夜の町。最初の1軒に、灯りがつく → 真上へ。灯りが、町じゅうへ広がって、一索の形になる"""
    t = u * SEC["akari"]; b = S_("akari", 3) - .08; KIRI["akari"] = b / SEC["akari"]
    if t < b:
        sora("#16264E", "#5A6FA8", .85, False); box((0, 4, -.05), (60, 40, .1), mat("yoru_j", "#3A4560", .95), bev=0); q = T_(t, S_("akari", 2) - .08, .30)
        for j, (x, y, w, h, c) in enumerate(((-2.55, .5, 2.0, 1.3, "#46557E"), (2.60, .4, 2.1, 1.45, "#4B5A84"), (-1.5, 3.4, 2.6, 1.9, "#3E4C74"), (1.9, 3.7, 2.7, 1.7, "#43517A"), (-4.9, 2.6, 2.2, 1.6, "#46557E"), (5.0, 2.8, 2.2, 1.6, "#3E4C74"))): kurai(f"ie{j}", (x, y, 0), w, h, c, 0)
        kurai("mise", (0, 0, 0), 2.15, 1.55, "#8A6244", q); light((-4, -5, 7), (0, 0, 1), 330, "#9DB6FF", 4); light((4, -5, 4), (0, 0, 1), 90, "#FFE2C0", 3); point((0, -1.35, .75), 60 * q, "#FFC070", .25); kam((0, -.4, lerp(1.15, 1.05, u)), lerp(4.7, 3.3, smooth(t / b)), 8, lerp(9, -4, smooth(t / b)), .46, 3.0); w_ = S_("akari", 2); tobu(t, 6.0, (0, -.14, .34, 75, TH), (w_ - .75, .30, .27, 70, TH), (w_ + .05, .70, .28, 50, TH), (w_ + .8, .74, .28, -25, TH), (9, .74, .28, -20, TH), tilt=.45); point(gamen(.5, .30, 5.2)[0], 26, "#CFE0FF", .4); return
    v = t - b; sora("#04060E", "#04060E", .35, False); O = (0, -.25); q = smooth(v / 1.45)
    def on(x, y, a, c): r = math.hypot(x - O[0], y - O[1]) / 3.3; return 1.0 if r < .02 else smooth((v - (.10 + 1.15 * r ** .7 + .08 * a)) / .12)
    machi_no_akari(on, 3.4); light((-4, -5, 8), (0, 0, 0), 1500, "#8FB0FF", 4); kam((0, lerp(-.2, 0, q), 0), lerp(2.4, 7.0, q), lerp(58, 89, q), 0, .43, 2.4); tobu(v, 2.2, (0, .50, .30, 0, TH), (.9, .78, .19, -20, .20), (9, .78, .19, -20, .20), tilt=.2); point(gamen(.72, .20, 1.7)[0], 7, "#FFF0DC", .2)
def kurai(n, p, w, h, c, q):
    """夜の店・家。q＝灯り 0〜1。店には「麻雀」の看板"""
    e = add(bpy.data.objects.new(n, None)); e.location = p; d = 1.5; r = mat("yane_y", "#2C3450", .8); mise = n == "mise"; m = mat("kabe_" + n, c, .85); box((0, 0, h / 2), (w, d, h), m, bev=.01, par=e); t_ = .42; me = bpy.data.meshes.new(n + "y"); x0, y0 = w / 2 + .14, d / 2 + .16; me.from_pydata([(-x0, -y0, h), (x0, -y0, h), (x0, y0, h), (-x0, y0, h), (-x0 * .98, 0, h + t_), (x0 * .98, 0, h + t_)], [], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]); me.materials.append(r); add(bpy.data.objects.new(n + "y", me)).parent = e
    L = iro("#2A3350", "#FFD58A", q); g = bpy.data.materials.get(f"mado{n}") or mat(f"mado{n}", "#2A3350", .6); b = g.node_tree.nodes["Principled BSDF"].inputs; b["Base Color"].default_value = hx(L); b["Emission Color"].default_value = hx("#FFC46A"); b["Emission Strength"].default_value = 1.5 * q
    waku = mat("wakuy", "#3A2A22" if mise else "#2A3350", .8)
    for x in ((-w * .27, w * .27) if mise else (-w * .25, w * .25)): box((x, -d / 2 - .012, h * .40), (w * .36, .024, h * .56 if mise else h * .36), g, bev=0, par=e); [box((x + s * w * .09, -d / 2 - .03, h * .40), (.022, .016, h * .56 if mise else h * .36), waku, bev=0, par=e) for s in (-1, 0, 1)]
    if mise:
        k = mat("kanban_y", "#F4E6C4", .7); b = k.node_tree.nodes["Principled BSDF"].inputs; b["Emission Color"].default_value = hx("#FFE2A8"); b["Emission Strength"].default_value = .08 + .75 * q; box((0, -d / 2 - .30, h + .16), (1.30, .06, .50), k, bev=.015, par=e); o = FUDEJI("麻雀", (0, -d / 2 - .336, h + .16), .98, mat("sumi_k", "#1E1814", .8), (math.pi / 2, 0, 0), e); o.name = "kanji"; [bou((s * .5, -d / 2 - .30, h - .08), (s * .5, -d / 2 - .02, h - .30), .018, waku, None, e) for s in (-1, 1)]
def FUDEJI(tx, p, s, m, rot, par): c = bpy.data.curves.new("eiji", "FONT"); c.font = bpy.data.fonts.load(os.environ["CZ_FONT"], check_existing=True); c.body = tx; c.size = s; c.align_x = "CENTER"; c.align_y = "CENTER"; c.materials.append(m); o = add(bpy.data.objects.new("eiji", c)); o.location = p; o.rotation_euler = rot; o.parent = par; return o
def iro(a, b, k): a, b = a.lstrip("#"), b.lstrip("#"); k = cl(k); return "#" + "".join(f"{int(round(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), k))):02X}" for i in (0, 2, 4))
SAIGO = 24 + 20 * NX      # 最後まで残る1軒
def s_kieru(u=.5):
    """灯りが、1つずつ消える → 残った1軒に近づくと、となりの屋根で、鳥が休んでいる"""
    t = u * SEC["kieru"]; sora("#04060E", "#04060E", .35, False); L = machinami(); (sx, sy), sh = L[SAIGO][:2]; (nx, ny), nh = L[SAIGO - 1][:2]
    def on(x, y, a, b): return 1.9 if (x, y) == (sx, sy) else 1 - smooth((t - (.05 + 1.20 * b ** .8)) / .14)
    machi_no_akari(on, 3.4); q = smooth((t - .55) / 1.60); light((-4, -5, 8), (0, 0, 0), 1100, "#8FA8FF", 4); point((sx - .02, sy - .16, sh + .16), 1.0 * q, "#FFD08A", .05); point((nx - .10, ny - .30, nh + .28), 7 * q, "#FFF0DC", .08)
    kam((lerp(0, (sx + nx) / 2, q), lerp(0, sy, q), lerp(0, sh + .05, q)), lerp(7.0, .62, q ** .8), lerp(89, 34, q), 0, lerp(.43, .47, q), lerp(2.4, 3.2, q)); E = .55 + 1.60 * .97; f = Vector((nx - .01, ny - .01, nh + .002 + .06))
    if t >= E: tori(f - Vector((0, 0, .06)), .140, 1.0, RZ(.35), t=t * .7); return
    from bpy_extras.object_utils import world_to_camera_view as wc; bpy.context.view_layer.update(); p = wc(sc, sc.camera, f); k = smooth((t - E + .42) / .42)      # カメラが下りるあいだも、画面の中の大きさは変えない → 屋根に下りる
    x, y, yaw, h = michi2(t, (0, .78, .19, -20, .20), (.6, .68, .24, -30, .21), (1.3, .62, .28, -10, .22), (9, .62, .28, 0, .22)); h1 = .140 * .93 / (gamen(.5, .5, p.z)[1]); gtori(lerp(x, p.x, k), lerp(y, 1 - p.y, k), lerp(min(1.6, p.z * .5), p.z * .97, k), t, lerp(h, h1, k), lerp(yaw, 20, k), tobi=1 - k, tome=1, flap=(.05 + .75 * math.sin(t * TAU * 3.4)) * (1 - k), li=2.6 * (1 - .6 * k))
# ---- 13 リーチと、ドラ ----
def s_riichi(u=.6):
    """河の最後の1枚が、横を向いて、リーチ棒が出る → 王牌の、左から3列目の上が、めくれて、ドラ表示牌になる"""
    t = u * SEC["riichi"]; b = S_("riichi", 1) - .05; KIRI["riichi"] = b / SEC["riichi"]; sora("#123C33", "#2E6E5C", .8, False); nuno(); K = 2.0; w, l, d = TW * K * 1.02, TL * K, TT * K; Z = d / 2 + .002
    if t < b:
        for i, c in enumerate(("z4", "m9", "p1", "z3")): T(f"kawa{i}", c, ((i - 2.35) * w, 0, Z), None, K)
        x1 = 1.65 * w - w / 2 + l / 2 + .02 + .005; q = smooth((t - .02) / .34); r = smooth((t - .36) / .24); T("riichi", "s9", (x1, 0, lerp(.9, Z, q)), RZ(math.pi / 2 * r), K); s = smooth((t - .50) / .30); akari3((0, 0, 0), .9, .95); kam((.05, .12, .1), lerp(3.0, 2.75, t / b), 58, lerp(-6, 2, t / b), .50, 3.2); v1 = smooth((t - .05) / .62); P1 = V3((-.02, .78, .042)); hakobu(t, .46, P1 + V3((0, .42, .55)), P1, lambda p, w_, s_: setattr(bo(1000, p - V3((0, .02, .03)) * (1 - w_), 1.55, (0, 0, s_)), "name", "ribou"), ((0, .84, .02, -50, TH), (1.05, .34, .235, -40, TH), (9, .33, .24, -20, TH)), T=.22, li=5); return
    v = t - b
    for i in range(7):
        for j in (0, 1): do = i == 2 and j == 1; f = smooth((v - .22) / .42) if do else 0; o = T(f"wan{i}_{j}", "p7" if do else "z5", ((i - 2.6) * w, 0, Z + d * j + (.62 * math.sin(math.pi * f) if do else 0)), RX(math.pi * (1 - f)), K)
    q = T_(v, .62, .22); m = mat("fuchi_d", "#FF9A2E", .5, 2.0)
    if q > 0:
        for s in (-1, 1): box((-.6 * w + s * (TW * K / 2 + .004), 0, Z + d + d / 2 - .012), (.020, l + .03, .020), m, bev=.008).scale = (1, q, 1); box((-.6 * w, s * (l / 2 + .006), Z + d + d / 2 - .012), (TW * K + .03, .020, .020), m, bev=.008).scale = (q, 1, 1)
    akari3((0, 0, 0), .9, .95); z = T_(v, .05, .9); kam((lerp(.05, -.6 * w, z), 0, .5), lerp(3.9, 2.35, z), lerp(40, 56, z), lerp(8, -3, z), .52, 3.2); tobu(v, 5.6, (0, .30, .22, 30, TH), (.30, .30, .285, 40, TH), (.62, .30, .27, 20, TH), (9, .30, .275, 10, TH), tilt=.2, amp=1.0, li=8)
SH = dict(umi=s_umi, op=s_op, mawaru=s_mawaru, toki=s_toki, fuda=s_fuda, hone=s_hone, michi=s_michi, machi=s_machi, akari=s_akari, kieru=s_kieru, riichi=s_riichi)
FUDA["machi"] = [("ポン", (-.74, -1.02, 0), .72 / SEC["machi"], .999), ("チー", (.86, -1.02, 0), .72 / SEC["machi"], .999)]
FUDA["riichi"] = [("ドラ表示牌", (-.6 * TW * 2.04, .62, .55), (S_("riichi", 1) + .75) / SEC["riichi"])]
if __name__ == "__main__": main(SH, {})

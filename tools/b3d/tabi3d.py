# -*- coding: utf-8 -*-
"""「麻雀が日本に来るまで」の、物の場面（台本＝daihon_an.py の tabi・調べたこと＝docs/video-ideas.md「8」）。人の出る場面（umi・yuki・cafe・kotatsu・ap_end）は tabi_hito.py
  bpyvenv/bin/python tools/b3d/tabi3d.py --shots op@.5,fuda@.7 --tag --size 360x640 --samples 24 --out <フォルダ>
**主役は、一索の鳥**（ichiso3d.py の形だけを使う）。出るのは、op・mawaru（絵 → 本物 → 360度）・chizu（地球の上を飛ぶ）・kieru（屋根で休む）・ima（絵にもどる）だけ。ほかの場面では、話の中身をかくすので出さない（2027-01-01 監査）
場面の中の動きは、秒 t で決める（声に合わせる。S_(場面, 何個目の言葉) ＝その言葉が始まる秒）"""
from kagaku3d import *
import json
import ichiso3d as I3, tenbo3d as TB
bo = TB.bo
RX = lambda a: Matrix.Rotation(a, 3, "X"); RY = lambda a: Matrix.Rotation(a, 3, "Y"); RZ = lambda a: Matrix.Rotation(a, 3, "Z")
C34 = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]
SEC = dict(op=2.94, mawaru=2.67, fuda=3.91, zeni=2.36, hone=3.47, umi=4.98, chizu=1.94, yuki=2.69, america=2.92, cafe=4.41, machi=4.20, akari=5.24, kieru=2.38, riichi=2.54, kotatsu=3.60, ima=2.71, ap_end=5.06); SAY = {}
_f = arg("--tl", "") or os.path.join(os.path.dirname(os.environ.get("PH_CACHE", "/tmp/claude-0/s/514963893110/scratchpad/ph")), "v9", "tabi", "tl.json")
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
def tori(p, k, f=1.0, M=None, hane=0.0, t=0.0, kubi=0.0, tobi=0.0, yure=1.0, name="tori"):
    """一索の鳥（ichiso3d.py の形）。p＝足もと・k＝500px の大きさ・M＝向き。tobi 1＝飛ぶ姿: **尾は開いたまま**、つばさを大きく上げ下げし、足を後ろへたたむ（2027-01-01）"""
    e = I3.ichiso(f, hane=hane, t=t, kubi=kubi, name=name, yure=yure)
    if tobi > 0:
        g = add(bpy.data.objects.new(name + "_mom", None)); g.parent = e; c = V3((0, .02, .30)); R = RX(-1.25 * tobi).to_4x4(); g.matrix_basis = Matrix.Translation(c) @ R @ Matrix.Diagonal((1, 1, lerp(1, .72, tobi), 1)) @ Matrix.Translation(-c)
        for o in list(e.children):
            if o.name.startswith((name + "_ashi", name + "_yubi")): o.parent = g
    m = (M or RZ(0)).to_4x4() @ Matrix.Diagonal((k, k, k, 1)); m.translation = V3(p); e.matrix_world = m; return e
def es5(x): x = cl(x); return x * x * x * (x * (6 * x - 15) + 10)
def ichi(q, P, k=1.0, c="s1", mawaru=0.0, t=0.0, sagaru=True, hanare=0.0):
    """絵 → 本物（ichiso_shot.py と同じ動き）。q＝秒（.70 うき上がる・2.35 ならび始め・3.30 から回る）。P＝始めの牌の、底のまん中。返すのは 鳥の足もと"""
    b = B1 * k; r = es5((q - 2.0) / .95) if sagaru else 0; s = es5((q - .65) / .85) if sagaru else 0; h = TL * k * SY / 2; zc = P[2] + h; z0 = zc - ZC * b      # 絵の足もとの高さ
    off = V3((.64 * r + hanare, .46 * s - .30 * es5((q - 2.7) / .25), 0)) * b; yh = P[1] - TT * k / 2 - .0015 * k
    o = tile(c, (0, 0, 0)); o.name = "te6"; hako_(o, TATSU, V3((P[0] + off.x, P[1] + off.y * 2.2, zc)), (k, k * SY, k))
    f = es5((q - .70) / 1.45)
    if q < .70: return V3((P[0], yh, z0))
    g = es5((q - 2.0) / .95) if sagaru else 0; p = V3((P[0] - .60 * b * g, yh, lerp(z0, P[2] + .002, g))); tori(p + RZ(-mawaru) @ V3((-.06, -.06, 0)) * b + V3((.06, .06, 0)) * b, b, f, RZ(-mawaru), .10 * math.sin((q - .7) * 5) * es5((q - 1.2) / .5) * (1 - es5((q - 1.8) / .5)), t, 0, 0, 1 - .7 * es5((q - 1.85) / .4)); return p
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
    P = V3((XT(HERO), lerp(0, PH.y, smooth((t - .12) / .76)), up)); ichi(q, P, 1.0, t=t); w = kugiri(t, (0, 1.75), (.92, .38), (1.9, .37), (SEC["op"], .43)); el = lerp(17, 13, g); kam((P.x + .0, P.y - .09, P.z + .155), w, el, 0, .45, 4.0, 5.6 if t < .9 else 9)
    akari3((XT(HERO), PH.y * g, .2), .62, .95)
QM = .70 + (SEC["op"] - OPQ) * .88      # op の終わりの進み
def s_mawaru(u=.5):
    """牌の絵と、本物がならぶ → 鳥だけが、ゆっくり360度 → 絵と同じ姿で止まる（長いレンズ・13度上から）"""
    t = u * SEC["mawaru"]; heya_op(); q = QM + (3.35 - QM) * smooth(t / .42); D = SEC["mawaru"]; a = TAU * smooth((t - .34) / (D - .34 - .14)); z = T_(t, .10, .55) * (1 - T_(t, D - .62, .50)); ichi(q, PH, 1.0, mawaru=a, t=t, hanare=.50 * z)
    kam((lerp(PH.x + .005, PH.x - .115, z), PH.y - .09, lerp(.150, .125, z)), lerp(lerp(.43, .54, T_(t, 0, .42)), .375, z), 13, 0, .46, 4.0, 9); akari3((XT(HERO), PH.y, .2), .62, .95)
# ---- 2 400年ほど前の、40枚の紙の札 ----
def s_fuda(u=.6):
    """灯りの前の、木の台。40枚の細長い札が、扇に開く（台の上に、重ねて寝かせる。うかせない） → 3種類の絵に寄る"""
    t = u * SEC["fuda"]; sora("#1B100A", "#4A2C1A", .55, False); box((0, 0, -.15), (30, 16, .3), mat("dai_", "#7A4430", .8), bev=0); [lampu((x, 2.55, 0), t * .3 + x, .95) for x in (-1.35, 1.35)]; op = T_(t, .25, 1.15); N = 40; O = V3((0, -.72, 0))
    for i in range(N):
        a = ((i - (N - 1) / 2) / (N - 1)) * 2.20 * op; e = add(bpy.data.objects.new(f"ogi{i}", None)); e.rotation_euler = (0, 0, -a); e.location = O + RZ(-a) @ V3((0, 1.62, .008 + .0135 * i)); mafuda(f"fd{i}", i, e); e.scale = (.80,) * 3
    for j, i in enumerate((6, 7, 8)): e = add(bpy.data.objects.new(f"da{j}", None)); e.location = ((j - 1) * .62, -.36, .008); mafuda(f"daf{j}", i, e)
    q = T_(t, S_("fuda", 2) - .25, .65); light((-3, -4, 6), (0, 0, 0), 560, "#FFD9A8", 3); light((3, -3, 5), (0, 0, 0), 300, "#FFE9D0", 3); kam((0, lerp(.55, -.20, q), .05), lerp(4.05, 2.10, q), lerp(50, 62, q), lerp(-5, 4, u), .46, 3.2)
# ---- 3 索子は、ひもに通したお金 ----
def s_zeni(u=.6):
    """左に六索の牌。右下の1本と同じ形の竹が、右へ出て大きくなる → ふしが、銭の重なりに変わる（牌にも、ほかの物にも、重ならない）"""
    t = u * SEC["zeni"]; room("#4A7C96", "#16384A", .9, "#1F4C60", 0, .8); K = 4.0; X0 = -.66; T("s6", furu("s6"), (X0, 0, TL * K / 2 + .001), TATSU, K); kin, midori, him = mat("dou_", "#E3A63C", .32, metal=.55), mat("take_", "#2C8F5B", .45, coat=.3), mat("himo", "#C8362E", .7)
    b = V3((X0 + .0617 * K, -TT * K / 2 - .06, TL * K * .5 - .07 * K)); g = smooth((t - .15) / .62); p = b.lerp(V3((.66, -.30, .737)), g) + V3((0, -.45 * math.sin(math.pi * g), 0)); s = lerp(.60, 1.0, g); hen = S_("zeni", 1) - .02; n = 11; h = .112
    e = add(bpy.data.objects.new("taba", None)); e.location = p; e.rotation_euler = (0, .07 * math.sin(t * 5) * g, 0); e.scale = (s * T_(t, .08, .10) + .001,) * 3
    if T_(t, hen, .55) < 1:
        for j in range(n):
            q = T_(t, hen + .035 * (n - 1 - j), .18)
            if q < 1: o = cyl((0, 0, (j - (n - 1) / 2) * h), lerp(.155, .175, .5 + .5 * math.cos(TAU * (j / (n - 1) * 2))), h * .98, midori, 32, .012); o.parent = e; o.name = f"fushi{j}"; o.scale = (1 - q * .999,) * 2 + (1,)
    for j in range(n):
        q = T_(t, hen + .035 * (n - 1 - j) + .10, .20)
        if q > 0: o = zeni((0, 0, (j - (n - 1) / 2) * h), .255, kin, f"zeni{j}", e); o.scale = (q, q, 1); o.rotation_euler = (0, 0, j * .9)
    q = T_(t, hen + .25, .25)
    if q > 0: o = bou((0, 0, -.66), (0, 0, .84), .026, him, None, e); o.name = "himo"; o.scale = (q,) * 3; o = fuchi((0, 0, .90 * q), .075 * q, him, .024 * q, 32, (math.pi / 2, 0, 0)); o.parent = e; o.name = "musubi"; o = tama((0, 0, -.68 * q), .055 * q, him, (1, 1, 1), e); o.name = "tama_"
    akari3((0, 0, .6), .95, 1.0, "#FFF0D8"); w = T_(t, hen - .05, .8); kam((lerp(-.16, -.04, w), -.2, lerp(.70, .78, w)), lerp(2.75, 2.45, w), 9, lerp(-8, 5, w), .47, 3.2)
# ---- 4 紙の絵が、骨の牌と出会う ----
def honepai(name, p, M, k, me):
    """絵の代わりに、さいころの目のある骨の札。me＝目の大きさ"""
    e = add(bpy.data.objects.new(name, None)); e.location = p; e.rotation_euler = (M @ TATSU).to_euler(); e.scale = (k,) * 3; box((0, 0, TT * .05), (TW, TL, TT * .90), mat("furuhone2", "#E8DAB4", .5, sss=.1), bev=.02, par=e).name = name + "h"; box((0, 0, -TT * .44), (TW, TL, TT * .12), mat("furutake", "#B9803A", .5), bev=.008, par=e).name = name + "t"
    for j, (x, y) in enumerate([(sx * .055, .09 + sy * .040) for sx in (-1, 1) for sy in (-1, 1)] + [(0, -.085)]): o = tama((x, y, TT / 2), .021 if j < 4 else .034, mat("me" + str(j == 4), "#1F2A30" if j < 4 else "#B8322B", .5), (max(.001, me), max(.001, me), .15), e); o.name = f"{name}m{j}"
    return e
def s_hone(u=.5):
    """左から紙の札・右から骨の牌。まん中で、札が牌の面にぴたっと付いて、一索の牌になる → ほかの牌が、上から左右に着地"""
    t = u * SEC["hone"]; room("#3F7C74", "#12343A", .9, "#1E5A55", 0, .8); K = 4.0; A = S_("hone", 1) + .42; z = TL * K / 2 + .001; q = smooth((t - .30) / (A - .42)); c = T_(t, A - .22, .22); x = lerp(.62, 0, q); yf = -TT * K / 2
    if t < A: honepai("hp", (x, 0, z), RZ(lerp(-.30, 0, q)), K, 1.0); o = tile(fuda_mesh(), (lerp(-.70, 0, q), lerp(yf - .55, yf - .008 * K, c), z), (0, 0, 0), K); o.rotation_euler = (RZ(lerp(.30, 0, q)) @ RX(-.05 * (1 - c)) @ TATSU).to_euler(); o.name = "fudaS"
    else: p = math.exp(-(t - A) * 7) * math.sin((t - A) * 24) * .05; T("fudaS", furu("s1"), (0, 0, TL * K * (1 + p) / 2 + .001), TATSU, K * (1 + p))
    k2 = 2.5
    for j, c_ in enumerate(("p1", "m1", "z6", "s5")):
        a = S_("hone", 2) + .10 + .13 * j; v = (t - a + .30) / .30; h_ = ochi(v, 2.9, .07); xx = (-.84, .84, -1.49, 1.49)[j]
        if v > 0: T(f"nk{j}", furu(c_), (xx, .0, TL * k2 / 2 + .001 + h_), TATSU, k2)
    akari3((0, 0, .7), .95, 1.05, "#FFEBD0"); w = T_(t, S_("hone", 2) - .25, .6); kam((0, 0, lerp(.74, .62, w)), lerp(2.45, 3.75, w), lerp(7, 11, w), lerp(7, -6, u), .47, 3.2)
# ---- 6 地球の上を、樺太へ ----
def M(c, r=.6, e=0.0, me=0.0, co=0.0): return mat(f"tb{c}{r}{e}{me}{co}", c, r, e, me, co)
TEX = os.environ.get("SEKAI_TEX") or os.path.join(os.path.dirname(os.environ.get("PH_CACHE", "/tmp/claude-0/s/514963893110/scratchpad/ph")), "sekai", "tex")
def e_mat(n, emit=0.0, rough=.7, alpha=False, box_=0.0):
    k = f"te_{n}{emit}"; m = bpy.data.materials.get(k)
    if m: return m
    m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; x = nt.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(os.path.join(TEX, n + ".png"), check_existing=True); nt.links.new(x.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit: nt.links.new(x.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sekai_chikyu.py"), encoding="utf-8").read(), "sekai_chikyu.py", "exec"))      # 地球（9番と同じ物。読むだけ）
ENDO = dict(shanhai=(121.3, 31.2), tokyo=(139.7, 35.7), karafuto=(142.8, 46.7))
def michi_g(s):
    """中国 → 日本の南 → 東京の沖 → 樺太（通った道は、見せるための形）"""
    L = ((121.3, 31.2), (131.5, 29.6), (141.8, 33.6), (144.6, 40.5), (142.8, 46.7)); x = s * 4; i = min(3, int(x)); f = x - i; P = [L[max(0, i - 1)], L[i], L[i + 1], L[min(4, i + 2)]]; c = lambda j: .5 * (2 * P[1][j] + (P[2][j] - P[0][j]) * f + (2 * P[0][j] - 5 * P[1][j] + 4 * P[2][j] - P[3][j]) * f * f + (3 * P[1][j] - P[0][j] - 3 * P[2][j] + P[3][j]) * f ** 3); return c(0), c(1)
def s_chizu(u=.6):
    t = u * SEC["chizu"]; hosizora(); chikyu(); s = smooth((t + .18) / (SEC["chizu"] - .02)); lo, la = michi_g(s); m = M("#FFD24A", .4, 2.5)
    for i in range(61):
        if i / 60 < s - .01: tama(gp(*michi_g(i / 60), 1.022), .0042, m).name = f"michi{i}"
    for n, (x, y) in ENDO.items(): o = cyl((0, 0, 0), .0085, .006, M("#F2542A" if n == "karafuto" else "#FFFFFF", .5, 1.2), 32); o.location = gp(x, y, 1.022); o.rotation_euler = gp(x, y).to_track_quat("Z", "Y").to_euler(); o.name = "ten" + n
    gtaiyo(lerp(128, 138, s), 30); gcam(lo * .62 + 50.5, lerp(33, 39.0, s), lerp(1.66, 1.58, s), 17, 50, 2.0, 0); bpy.context.view_layer.update(); C = sc.camera.matrix_world.to_3x3(); x, z, y = C.col[0].normalized(), C.col[1].normalized(), -C.col[2].normalized(); M3 = Matrix((x, y, z)).transposed() @ RX(math.radians(13))      # いつも、牌の絵と同じ姿で、こちらを向いて飛ぶ
    H = gp(lo, la, 1.05) + x * .075 + z * (.010 + .010 * math.sin(t * 7)); tori(H, .135, 1.0, M3, hane=.06 + .36 * math.sin(t * 17), t=t, tobi=1.0); L = H - y * .55 + z * .35 - x * .2; point(L, 5.5, "#FFF6E4", .12)
FUDA["chizu"] = [("中国", gp(113.5, 30.5, 1.02), 0.0), ("東京", gp(134.6, 38.6, 1.02), .46), ("樺太", gp(135.2, 48.2, 1.02), .74)]
# ---- 8 アメリカでも、大流行 ----
def s_america(u=.6):
    """牌を積んだ摩天楼。下から上へ、いっせいに表に返る"""
    t = u * SEC["america"]; room("#F0C090", "#6FA3CF", 1.1, "#5C7E92", 0, .75); K = 1.42; w, h = TW * K * 1.04, TL * K * 1.03; rd = random.Random(7)
    for b, (x, y, cols, rows, t0) in enumerate(((-1.06, .9, 3, 6, .10), (1.06, .9, 3, 7, .02), (0, 2.3, 4, 10, .16), (-2.20, 3.2, 4, 8, .22), (2.25, 3.2, 4, 9, .12))):
        g = smooth((t - t0 + .55) / .95); H = rows * h
        for r in range(rows):
            c_ = cols if r < rows - 3 else cols - 1 if r < rows - 1 else max(1, cols - 2)
            for c in range(c_): nm = C34[rd.randrange(34)]; f = smooth((t - 1.18 - .055 * r - .05 * b - rd.uniform(0, .08)) / .34); T(f"b{b}_{r}_{c}", furu(nm), (x + (c - (c_ - 1) / 2) * w, y, h * (r + .5) - (H + .2) * (1 - g)), RZ(math.pi * (1 - f)) @ TATSU, K)
        q = V3((x, y, H - (H + .2) * (1 - g))); bou(q, q + V3((0, 0, .46)), .035, mat("kin_b", "#E8B64A", .3, .4, .6), .006)
    akari3((0, 0, 1.8), 1.3, 1.25, "#FFD9A0", "#B9C6FF"); q = T_(t, .9, 1.3); kam((lerp(.5, 0, q), 1.4, lerp(1.25, 2.05, q)), lerp(4.5, 5.0, q), lerp(3, -1, q), lerp(16, -6, smooth(u)), .46, 3.0)
# ---- 10 ポンより、チーが先 ----
def hai2(n, c, x, y, K, rz=0.0, z=0.0): return T(n, c, (x, y, TT * K / 2 + .002 + z), RZ(rz), K)
def s_machi(u=.55):
    """緑の布の真上。捨てられた五萬に、左からポンの2枚・右からチーの2枚 → チーが取る → 立て方も、ばらばら"""
    t = u * SEC["machi"]; b = S_("machi", 3) - .06
    if t < b:
        sora("#123C33", "#2E6E5C", .8, False); nuno(); K = 2.0; w, l = TW * K, TL * K; p0, p1, p2, p3 = .22, S_("machi", 1) - .12, S_("machi", 1) + .10, S_("machi", 2) - .02; d = smooth((t - p0) / .40); g = smooth((t - p3) / .42); xr = .86
        hai2("sute", "m5", lerp(.05, xr, smooth((t - p3) / .22)), lerp(lerp(2.6, .46, d), -.62, smooth((t - p3 - .16) / .30)), K)
        q = smooth((t - p1) / .32); d1 = smooth((t - p3 - .18) / .3); [hai2(f"pon{j}", "m5", -xr + (j - .5) * w * 1.02, lerp(-3.6, -.62, q), K, 0) for j in ()] + [hai2(f"pon{j}", "m5", -.74 + (j - .5) * w * 1.03, lerp(-3.4, -.62, q) - .16 * d1, K) for j in (0, 1)]
        q = smooth((t - p2) / .32); [hai2(f"chi{j}", c, xr + (j * 2 - 1) * w * 1.03, lerp(-3.4, -.62, q), K) for j, c in enumerate(("m4", "m6"))]; akari3((0, 0, 0), .9, .95); kam((.10, -.22, .1), lerp(3.35, 3.20, u), 72, 0, .47, 3.2); return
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
        kurai("mise", (0, 0, 0), 2.15, 1.55, "#8A6244", q); light((-4, -5, 7), (0, 0, 1), 330, "#9DB6FF", 4); light((4, -5, 4), (0, 0, 1), 90, "#FFE2C0", 3); point((0, -1.35, .75), 60 * q, "#FFC070", .25); kam((0, -.4, lerp(1.15, 1.05, u)), lerp(4.7, 3.3, smooth(t / b)), 8, lerp(9, -4, smooth(t / b)), .46, 3.0); return
    v = t - b; sora("#04060E", "#04060E", .35, False); O = (0, -.25); q = smooth(v / 1.45)
    def on(x, y, a, c): r = math.hypot(x - O[0], y - O[1]) / 3.3; return 1.0 if r < .02 else smooth((v - (.10 + 1.15 * r ** .7 + .08 * a)) / .12)
    machi_no_akari(on, 3.4); light((-4, -5, 8), (0, 0, 0), 1500, "#8FB0FF", 4); kam((0, lerp(-.2, 0, q), 0), lerp(2.4, 7.0, q), lerp(58, 89, q), 0, .43, 2.4)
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
    machi_no_akari(on, 3.4); q = smooth((t - .55) / 1.60); light((-4, -5, 8), (0, 0, 0), 1100, "#8FA8FF", 4); point((sx - .02, sy - .16, sh + .16), 1.0 * q, "#FFD08A", .05); point((nx - .10, ny - .30, nh + .28), 7 * q, "#FFF0DC", .08); tori((nx - .01, ny - .01, nh + .002), .140, 1.0, RZ(.35), t=t * .7)
    kam((lerp(0, (sx + nx) / 2, q), lerp(0, sy, q), lerp(0, sh + .05, q)), lerp(7.0, .62, q ** .8), lerp(89, 34, q), 0, lerp(.43, .47, q), lerp(2.4, 3.2, q))
# ---- 13 リーチと、ドラ ----
def s_riichi(u=.6):
    """河の最後の1枚が、横を向いて、リーチ棒が出る → 王牌の、左から3列目の上が、めくれて、ドラ表示牌になる"""
    t = u * SEC["riichi"]; b = S_("riichi", 1) - .05; KIRI["riichi"] = b / SEC["riichi"]; sora("#123C33", "#2E6E5C", .8, False); nuno(); K = 2.0; w, l, d = TW * K * 1.02, TL * K, TT * K; Z = d / 2 + .002
    if t < b:
        for i, c in enumerate(("z4", "m9", "p1", "z3")): T(f"kawa{i}", c, ((i - 2.35) * w, 0, Z), None, K)
        x1 = 1.65 * w - w / 2 + l / 2 + .02 + .005; q = smooth((t - .02) / .34); r = smooth((t - .36) / .24); T("riichi", "s9", (x1, 0, lerp(.9, Z, q)), RZ(math.pi / 2 * r), K); s = smooth((t - .50) / .30); bo(1000, (-.02, lerp(-3.2, -.78, s), .042), 1.55, (0, 0, 0)).name = "ribou"; akari3((0, 0, 0), .9, .95); kam((.05, -.22, .1), lerp(3.0, 2.75, t / b), 58, lerp(-6, 2, t / b), .47, 3.2); return
    v = t - b
    for i in range(7):
        for j in (0, 1): do = i == 2 and j == 1; f = smooth((v - .22) / .42) if do else 0; o = T(f"wan{i}_{j}", "p7" if do else "z5", ((i - 2.6) * w, 0, Z + d * j + (.62 * math.sin(math.pi * f) if do else 0)), RX(math.pi * (1 - f)), K)
    q = T_(v, .62, .22); m = mat("fuchi_d", "#FF9A2E", .5, 2.0)
    if q > 0:
        for s in (-1, 1): box((-.6 * w + s * (TW * K / 2 + .004), 0, Z + d + d / 2 - .012), (.020, l + .03, .020), m, bev=.008).scale = (1, q, 1); box((-.6 * w, s * (l / 2 + .006), Z + d + d / 2 - .012), (TW * K + .03, .020, .020), m, bev=.008).scale = (q, 1, 1)
    akari3((0, 0, 0), .9, .95); z = T_(v, .05, .9); kam((lerp(.05, -.6 * w, z), 0, .5), lerp(3.9, 2.35, z), lerp(40, 56, z), lerp(8, -3, z), .47, 3.2)
# ---- 15 そして今、あなたの手の中に ----
def s_ima(u=.6):
    """op の逆回し: 本物の鳥が、牌の絵にもどる → 手牌のすき間へ帰る → その一索でツモ。手牌が、表に倒れる"""
    t = u * SEC["ima"]; sora("#123C33", "#2E6E5C", .85, False); nuno(); yama3(); A, B, C_ = .78, 1.42, 1.60; ta = lambda i: smooth((t - C_ - .022 * abs(i - HERO)) / .30)
    def pose(i): a = ta(i); th = math.pi / 2 * a * a; piv = V3((XT(i), TT / 2, 0)); R = RX(-th); return piv + R @ V3((0, -TT / 2, TL / 2)), R
    for i, c in enumerate(TE14):
        if i != HERO: p, R = pose(i); T(f"te{i}", c, p + V3((0, 0, .001)), R @ TATSU)
    g = smooth((t - A) / (B - A))
    if t < B: P = V3((XT(HERO), lerp(PH.y, 0, g), .46 * math.sin(math.pi * g) ** .8 if 0 < g < 1 else 0)); ichi(.70 + 1.28 * (1 - smooth(t / (A - .05))) - .001, P, 1.0, t=t)
    else: p, R = pose(HERO); P = p; T("te6", "s1", p + V3((0, 0, .001)), R @ TATSU)
    akari3((XT(HERO), P.y * 1.0, .2), lerp(.62, .85, g), .95); w = T_(t, C_ - .1, .6); kam((lerp(P.x, 0, w), lerp(P.y - .09 * (1 - g), .08, w), lerp(P.z + .155 if t < B else .155, .02, w)), lerp(lerp(.43, 1.7, g), 3.72, w), lerp(lerp(13, 20, g), 50, w), 0, .46, 3.6, 9)
SH = dict(op=s_op, mawaru=s_mawaru, fuda=s_fuda, zeni=s_zeni, hone=s_hone, chizu=s_chizu, america=s_america, machi=s_machi, akari=s_akari, kieru=s_kieru, riichi=s_riichi, ima=s_ima)
FUDA["machi"] = [("ポン", (-.74, -1.22, 0), S_("machi", 1) / SEC["machi"], (S_("machi", 3) - .12) / SEC["machi"]), ("チー", (.86, -1.22, 0), S_("machi", 2) / SEC["machi"], (S_("machi", 3) - .12) / SEC["machi"])]
FUDA["riichi"] = [("リーチ棒", (0, -1.22, 0), .70 / SEC["riichi"], (S_("riichi", 1) - .12) / SEC["riichi"]), ("ドラ表示牌", (-.6 * TW * 2.04, .62, .55), (S_("riichi", 1) + .75) / SEC["riichi"])]
KIRI["machi"] = (S_("machi", 3) - .06) / SEC["machi"]
if __name__ == "__main__": main(SH, {})

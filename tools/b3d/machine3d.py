# -*- coding: utf-8 -*-
"""「点数計算マシン」（docs/video-ideas.md の6）。4人の点数が光る玉になって、1本につながった世界を旅する。scene.py --scene machine
時刻・玉の道・カメラは machine_t.py（Blender を読まない）。ドミノの動きは machine_sim.py（物理）。花・木・霧・ウマなどの部品は machine_kit.py
玉の色: 赤＝1位・青＝2位・緑＝3位・金＝4位。45,000・30,000・17,000・8,000 → +65.0・+10.0・-23.0・-52.0（合計0）
  <bpy> scene.py --scene machine --mtex <月の絵と domino.npz のフォルダ> --tiles3d … --frames "[秒×30, …]"（静止画）／ --times …（本番）
決まり: 世界は1つの大きな場所に全部ある（ORG）。遠い世界は、霧（空の色）にとけて見えない。出す時間は SHOW。動く物は、秒だけから形を決める（描く順で変わらない）"""
import ast, time
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
_HD = os.path.dirname(os.path.abspath(__file__)); _EX = lambda fn: exec(compile(open(os.path.join(_HD, fn), encoding="utf-8").read(), fn, "exec"), globals())
_EX("towns3d.py"); kit(); _EX("machine_kit.py"); import machine_t as MT, koma
from machine_t import ease, sg, mix, ORG, SEA, ROAD, FIELD
MTEX = arg("--mtex", ""); _TM = {}
def borrow(fn, names):
    t = ast.parse(open(os.path.join(_HD, fn), encoding="utf-8").read()); t.body = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name in names]; assert len(t.body) == len(names), fn; exec(compile(t, fn, "exec"), globals())
borrow("jansou3d.py", ["text3d", "deck_mesh"])
# ================= 材質と、くり返し使う形 =================
BKG, BKO, BKB, BKR = (mat(n, c, .28) for n, c in (("mk_g", "#1C8A5F"), ("mk_o", "#F0A21C"), ("mk_b", "#2C79B8"), ("mk_r", "#C94B45"))); BKS = (BKG, BKO, BKB, BKR)
HEX = ("#FF3B30", "#2B7BFF", "#1FD36A", "#FFB400"); ORBM = [glow(f"orb{i}", c, 2.1) for i, c in enumerate(HEX)]; SAD = [mat(f"sad{i}", c, .4) for i, c in enumerate(HEX)]
IV = pmat("m_iv", "#FFF6E2", .32, .02); GOLD = pmat("m_gold", "#F2B63C", .25, .05, metal=.85); WD = pmat("m_wd", "#A8693A", .5, .2, 8, .2, dark="#7A4726"); FELT = pmat("m_felt", "#0F6B52", .95, .1, 30, .05); WOODV = vcol("m_wdv", .38, coat=.3); GRV = vcol("m_grv", .92)
RED_ = mat("m_red", "#C9342E", .4); INK_ = mat("m_ink", "#17343C", .4); WARM = glow("m_warm", "#FFA83E", 1.7); WHT = glow("m_wht", "#FFF4D6", 1.6); CYN = glow("m_cyn", "#8FE6FF", .9); WIN = glow("m_win", "#FFAE42", 1.5); CLD = pmat("m_cld", "#EAF6FA", .95, .03, emit=.10); BAM = pmat("m_bam", "#2FA35B", .35, .12, 4); BAMR = pmat("m_bamr", "#C8443B", .35, .08, 4); SKIN = vcol("m_koi", .30, coat=.6)
rnd = random.Random(7); WORLD, UP = {}, {}; CODES_ = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]
_me = Geo(); _me.ball((0, 0, 0), 1, (1, 1, 1), nu=22, nv=14); BALL = _me.mesh("ball", IV); _me = Geo(); _me.ball((0, 0, 0), 1, (1, 1, 1), nu=8, nv=6); BALLS = _me.mesh("balls", IV); _me = Geo(); _me.lathe([(1, 0, (1, 1, 1)), (1, 1, (1, 1, 1))], 14); CYL = _me.mesh("cyl1", IV)
_MM = {}
def withm(me, m):
    """同じ形の、材質ちがい"""
    k = (me.name, m.name)
    if k not in _MM: q = me.copy(); q.materials.clear(); q.materials.append(m); _MM[k] = q
    return _MM[k]
def tama(name, r, p, m, sc=(1, 1, 1), parent=None, small=False): return obj(name, withm(BALLS if small else BALL, m), p, tuple(r * c for c in sc), (0, 0, 0), parent)
def bou(name, a, b, r, m, parent=None): a, b = V3(a), V3(b); d = b - a; o = obj(name, withm(CYL, m), a, (r, r, d.length), d.to_track_quat("Z", "Y").to_euler(), parent); return o
def bou_set(o, a, b, r): a, b = V3(a), V3(b); d = b - a; o.location = a; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.scale = (r, r, d.length)
def world(k):
    def d(f): a = set(bpy.data.objects); u = f(); WORLD.setdefault(k, []).extend(o for o in bpy.data.objects if o not in a); u and UP.setdefault(k, []).extend(u if isinstance(u, (list, tuple)) else [u]); return f
    return d
def hai(code, loc, s=30.0, rot=(0, 0, 0), bk=None, up=False, parent=None):
    """牌を1枚。s＝本物の何倍か。up＝立てて、表を手前（-y）へ（loc は底の真ん中）"""
    o = obj("hai", deck_mesh(code, bk or BKG), (0, 0, 0), s, rot, parent); p = V3(loc)
    if up: o.rotation_euler = (Matrix.Rotation(rot[2], 3, "Z") @ Matrix.Rotation(rot[0], 3, "X") @ Matrix.Rotation(rot[1], 3, "Y") @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler(); p = p + V3((0, 0, TL * s / 2)) + Matrix.Rotation(rot[2], 3, "Z") @ V3((0, TT * s / 2, 0))
    o.location = p; return o
_TB = {}
def stick_mesh(n):
    """点棒（長さ1・x の向き）。n＝1（1,000）・5（5,000）・10（10,000）・8（100点）"""
    if n in _TB: return _TB[n]
    g = Geo(); iv = lin("#FFF6E2"); P = [(-.5, .02), (-.492, .05), (-.46, .085), (.46, .085), (.492, .05), (.5, .02)]; V = []; m = 14
    for x, r in P: V += [(x, r * math.cos(TAU * k / m), r * .62 * math.sin(TAU * k / m)) for k in range(m)]
    g.add(V, [(a * m + k, (a + 1) * m + k, (a + 1) * m + (k + 1) % m, a * m + (k + 1) % m) for a in range(5) for k in range(m)] + [tuple(range(m)), tuple(range(5 * m, 6 * m))[::-1]], [iv] * len(V)); r_, k_ = lin("#D3301C"), lin("#1B2226"); D = {1: [(0, 0, .036, r_)], 5: [(0, 0, .032, r_)] + [(x, y, .015, r_) for x in (-.07, .07) for y in (-.030, .030)], 8: [(x, y, .015, k_) for x in (-.09, -.03, .03, .09) for y in (-.024, .024)], 10: [(0, 0, .032, r_)] + [(x, y, .015, r_) for x in (-.07, .07) for y in (-.030, .030)] + [(-.125, 0, .015, r_), (.125, 0, .015, r_), (-.21, 0, .026, k_), (.21, 0, .026, k_)]}[n]
    for x, y, r, c in D: [g.ball((x, y, z), r, c, (1, 1, .35), 10, 5) for z in (.0505, -.0505)]
    _TB[n] = g.mesh(f"stick{n}", STK); return _TB[n]
STK = vcol("m_stk", .32, coat=.35)
def stick(a, b, n=1, w=1.0, parent=None): a, b = V3(a), V3(b); d = b - a; return obj("tb", stick_mesh(n), (a + b) / 2, (d.length, d.length * w, d.length * w), d.to_track_quat("X", "Z").to_euler(), parent)
class Hk:
    """手足のはえた牌の子（世界の住人）。pose(秒): はずむ・手をふる"""
    def __init__(s, code, p, sc=20, th=0.0, bk=None, amp=.35, sp=6.0, ph=0.0):
        e = s.e = empty("hk"); s.p = V3(p); s.amp, s.sp, s.ph = amp, sp, ph; e.location = p; e.rotation_euler = (0, 0, th); h, w, t = TL * sc, TW * sc, TT * sc; o = hai(code, (0, 0, h * .28), sc, bk=bk or rnd.choice(BKS), up=True, parent=e); o.location.y = t / 2 + .0; x = w / h / 2; y = t / h / 2; L = lambda a, b, q, r=.045: bou("hl", V3(a) * h, V3(b) * h, r * h, INK_, q); F = lambda a, q, r=.075, m=INK_, z=(1, 1, 1): tama("hf", r * h, V3(a) * h, m, z, q)
        for d in (-1, 1): L((d * .18, y, .32), (d * .18, y, .06), e); F((d * .18, y - .04, .05), e, .08, INK_, (1, 1.4, .7)); F((d * .17, -.02, 1.20), e, .062, INK_, (1, .5, 1.25)); F((d * .17 + .015, -.045, 1.225), e, .02, WHT)
        s.arm = []
        for d in (-1, 1): a = empty("ha", e); a.location = V3((d * x, y, .72)) * h; L((0, 0, 0), (d * .24, -.03, .46), a); F((d * .24, -.03, .46), a, .07, IV); s.arm.append((a, d))
    def __call__(s, t, jump=1.0):
        q = abs(math.sin(t * s.sp * .5 + s.ph)); s.e.location = s.p + V3((0, 0, s.amp * jump * q)); s.e.scale = (1, 1, 1 - .08 * (1 - q) * jump)
        for a, d in s.arm: a.rotation_euler = (0, d * (.18 + .30 * math.sin(t * s.sp + s.ph)), 0)
class Uma:
    """ウマ（木馬のような丸い形）。前は -y。足は、進んだ距離の位相 ph から決める"""
    def __init__(s, i):
        e = s.e = empty("uma"); B = IV; SM = SAD[i]; f = lambda n, r, l, m, z=(1, 1, 1), p=None: tama(n, r, l, m, z, p or e); f("ub", .42, (0, 0, 1.02), B, (.82, 1.45, .88)); h = s.head = empty("uh", e); h.location = (0, -.42, 1.12); q = lambda *a: tuple(a[k] - (0, -.42, 1.12)[k] for k in range(3)); bou("un", (0, 0, 0), q(0, -.76, 1.66), .19, B, h); f("uh", .23, q(0, -.90, 1.74), B, (.80, 1.45, .88), h); f("um", .15, q(0, -1.13, 1.64), WD, (.95, 1, .9), h)
        for x in (-1, 1): f("ue", .042, q(x * .165, -.99, 1.83), INK_, (1, 1, 1), h); o = f("ur", .085, q(x * .11, -.76, 1.98), B, (.5, .45, 1.3), h); o.rotation_euler = (0, x * .25, 0)
        for k in range(6): a = k / 5; f("mn", .13, q(0, -.70 + .42 * a, 1.98 - .66 * a), SM, (.55, 1, 1), h)
        s.tail = [f("ta", .13 - .012 * k, (0, 0, 0), SM, (.8, 1, 1.1)) for k in range(5)]; f("us", .43, (0, .02, 1.11), SM, (.84, .72, .87)); s.leg = [(x, y, a, bou("ul", (0, 0, 0), (0, 0, 1), .125, B, e), f("uk", .115, (0, 0, 0), B), bou("ul", (0, 0, 0), (0, 0, 1), .095, B, e), f("uf", .12, (0, 0, 0), INK_, (1, 1.15, .8))) for x, y, a in ((-.2, -.38, 0.0), (.2, -.38, .85), (-.2, .40, 3.3), (.2, .40, 4.0))]
    def __call__(s, loc, th, pitch, ph, k, sc):
        e = s.e; e.location = loc; e.scale = (sc,) * 3; e.rotation_euler = (Matrix.Rotation(th, 3, "Z") @ Matrix.Rotation(pitch, 3, "X")).to_euler(); s.head.rotation_euler = (.10 * k * math.sin(ph + .8), 0, 0)
        for j, o in enumerate(s.tail): q = j / 4; o.location = (.05 * math.sin(ph * .5 + j * .6) * q, .58 + (.30 + .16 * k) * q, 1.18 - (.52 - .30 * k) * q * q + .05 * k * math.sin(ph + j))
        for x, y, a, up, kn, lo, hf in s.leg: w = ph + a; A = -.62 * k * math.sin(w); b = .95 * k * max(0.0, math.cos(w)) + .06 * k; H = V3((x, y, .85)); K = H + V3((0, .36 * math.sin(A), -.36 * math.cos(A))); f_ = K + V3((0, .39 * math.sin(A + b), -.39 * math.cos(A + b))); bou_set(up, H, K, .125); kn.location = K; bou_set(lo, K, f_, .095); hf.location = f_
def kikyu(p, s, m, c="p1"):
    """気球（かごは牌）"""
    e = empty("kq"); e.location = p; tama("kq", s, (0, 0, 0), m, (1, 1, 1.12), e); tama("kb", s * 1.004, (0, 0, 0), IV, (.30, 1, 1.121), e); hai(c, (0, -s * .30, -s * 2.05), 22 * s, up=True, parent=e); [bou("kr", (a * s * .5, 0, -s * .92), (a * s * .26, 0, -s * 1.35), .02 * s, WD, e) for a in (-1, 1)]; return e
def disc(name, r, h, loc, m, n=96): g = Geo(); g.lathe([(0, 0, (1, 1, 1)), (r, 0, (1, 1, 1)), (r, h, (1, 1, 1)), (0, h, (1, 1, 1))], n); return obj(name, withm(g.mesh(name, IV, False), m), loc)
def spot(name, kind, loc, e, col, size=2.0, tgt=(0, 0, 0)):
    ld = bpy.data.lights.new(name, kind); ld.energy = e; ld.color = hexc(col)[:3]
    if kind == "AREA": ld.size = size
    else: ld.shadow_soft_size = size
    o = bpy.data.objects.new(name, ld); add(o); o.location = loc; o.rotation_euler = (V3(tgt) - V3(loc)).to_track_quat("-Z", "Y").to_euler(); return o
# ================= 1 夜の卓: 国士無双の14枚が、ドミノになって倒れる =================
@world("taku")
def _():
    a, b = lin("#A8693A"), lin("#6E3F22"); disc("felt", 8.70, .5, (0, 5.2, -.5), FELT); g = Geo(); g.lathe([(8.58, -.05, b), (8.62, .20, a), (8.72, .30, a), (9.38, .30, a), (9.48, .22, a), (9.55, -.10, b), (9.50, -.85, b), (9.0, -1.05, b), (2.2, -1.15, b), (1.6, -1.6, b), (1.4, -9, b)], 96); obj("rim", g.mesh("rim", WOODV), (0, 5.2, 0)); z = np.load(os.path.join(MTEX, "domino.npz")); P, Q = z["pos"].copy(), z["rot"].copy(); P[0], Q[0] = P[1], Q[1]; S = MT.SCALE; D = [obj("dm", deck_mesh(c, BKG), (0, 0, 0), S) for c in MT.YAKU]; Rx = Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Translation((0, 0, -TT * S / 2)); w, th, h = MT.STICK[1:]
    st = empty("st"); bbox("sw", (w, th, h), (0, 0, 0), IV, (0, 0, 0), st, r=.14); [tama("sd", .20, (0, y, 0), RED_, (1, .28, 1), st) for y in (-th / 2, th / 2)]; st.rotation_mode = "QUATERNION"; [setattr(o, "rotation_mode", "QUATERNION") for o in D]
    K = [Hk(c, p, 21, th_, sp=6 + i % 3, ph=i * 1.3) for i, (c, p, th_) in enumerate((("p5", (-3.0, .8, 0), -.7), ("s5", (-3.4, 2.9, 0), -.8), ("m5", (3.0, 2.3, 0), .7), ("z7", (3.3, 5.9, 0), .6), ("z5", (-3.5, 6.3, 0), -.5), ("s1", (-3.0, 9.6, 0), -.5), ("p1", (3.1, 9.3, 0), .5), ("m1", (4.6, 7.6, 0), .6)))]; [stick(*q) for q in (((-4.6, 4.4, .12), (-3.4, 5.6, .12), 1), ((3.5, .2, .12), (4.3, 1.9, .12), 5), ((4.9, 4.2, .12), (5.6, 5.8, .12), 10))]
    for x, y, a_ in ((4.5, 3.4, .3), (5.2, 2.6, .9), (-4.7, 8.4, .5)): bbox("die", (.62,) * 3, (x, y, .31), IV, (0, 0, a_), r=.14); tama("dp", .12, (x, y, .62), RED_, (1, 1, .25))
    bbox("memo", (2.3, 3.2, .03), (-5.4, 1.4, .02), IV, (0, 0, .25), r=.02); [text3d(s_, V3((-6.25 + .35 * math.sin(k), 2.5 - .55 * k, .05)) + V3((.13 * k, 0, 0)), .42, INK_, (0, 0, .25)) if "text3d" in globals() and 0 else None for k, s_ in enumerate(("45000",))]; p_ = Matrix.Rotation(.9, 4, "Z"); bou("pen", (-4.6, .2, .09), (-3.9, 1.6, .09), .075, SAD[3]); bou("pen2", (-4.6, .2, .09), (-4.72, -.04, .06), .04, INK_)
    def u(t):
        x = min(max(t, 0) * MT.DOM_SPEED * 30, len(P) - 1.01); p, q = koma.sim_koma(P, Q, x)
        for k, o in enumerate(D): M = Matrix.Translation(p[k]) @ Quaternion(q[k]).to_matrix().to_4x4() @ Rx; o.location = M.to_translation(); o.rotation_quaternion = M.to_quaternion()
        st.location = p[14]; st.rotation_quaternion = Quaternion(q[14]); f = MT.front(t)[1]
        for k in K: k(t, ease(sg(f, k.p.y - 3.0, k.p.y - .5)))
    return u
# ================= 2 牌の街 =================
@world("machi")
def _():
    RD = []; X = (-.82, 0, .82)
    for k in range(27):      # 牌を敷いた道。玉が通ると、けんばんのように沈む
        for j in range(3): RD.append((hai(rnd.choice(CODES_), (X[j] + .04 * math.sin(k), 17.0 + k * 1.10, ROAD - TT * 30), 30, (0, 0, rnd.uniform(-.03, .03)), BKS[(k + j) % 4]), X[j], 17.0 + k * 1.10))
    def tower(x, y, n, s, th, first=None):
        z = ROAD - .4
        for q in range(n): hai((first or "z5") if q == 0 else rnd.choice(CODES_), (x + .05 * math.sin(q * 2 + x), y, z), s, (0, 0, th), BKS[int(abs(x * 3 + y)) % 4], up=True); z += TL * s
        e = empty("wn"); e.location = (x, y - .03, ROAD - .4); e.rotation_euler = (0, 0, th); f = s / 60      # 1階は白い牌: 窓とドアの明かり
        for a, b in ((-.36, 1.35), (.36, 1.35), (-.36, .75), (.36, .75)): bbox("w", (.42 * f, .05, .40 * f), (a * f, 0, b * f), WIN, (0, 0, 0), e, r=.1)
        bbox("dr", (.40 * f, .05, .55 * f), (0, 0, .28 * f), WARM, (0, 0, 0), e, r=.15); return z
    for k in range(9): y = 19.2 + k * 3.1; [tower(sx * (3.35 + .35 * ((k + j) % 3)), y + j * 1.3, 2 + (k * 2 + j * 3) % 4, 57 + 3 * ((k + j) % 3), -sx * (.18 + .05 * (k % 3))) for j, sx in enumerate((-1, 1))]
    for k in range(7): y = 21 + k * 4.2; [tower(sx * (6.6 + .7 * ((k + j) % 2)), y + j * 1.7, 4 + (k + j * 2) % 4, 72, -sx * .2) for j, sx in enumerate((-1, 1))]
    c = V3((0, 38.5, ROAD + 8.1)); RR = 4.7; wh = empty("wh"); wh.location = c; g = Geo(); [g.tube([(q * RR * math.cos(TAU * k / 72), y, q * RR * math.sin(TAU * k / 72)) for k in range(73)], .11, (1, 1, 1), 8) for q in (1, .55) for y in (-.35, .35)]; obj("wr", withm(g.mesh("wr", IV), GOLD), parent=wh); GO = []      # 八筒の観覧車（下を道がくぐる）
    for k in range(8): a = TAU * k / 8; [bou("fs", (0, y, 0), (math.cos(a) * RR, y, math.sin(a) * RR), .06, GOLD, wh) for y in (-.35, .35)]; bou("fx", (math.cos(a) * RR, -.4, math.sin(a) * RR), (math.cos(a) * RR, .4, math.sin(a) * RR), .09, GOLD, wh); GO.append((hai("p1", (0, 0, 0), 50, bk=BKB, up=True), a))
    tama("fc", .62, c, RED_, (1, 1.1, 1)); [bou("fl", c + V3((0, y, 0)), (x, 38.5 + y * 2.2, ROAD - .5), .16, WD) for x in (-2.9, 2.9) for y in (-.6, .6)]
    for k in range(34):      # 索子の竹
        x = rnd.choice((-1, 1)) * rnd.uniform(1.75, 2.35); y = rnd.uniform(18.5, 45); m = BAMR if k % 6 == 0 else BAM; n = rnd.randint(4, 7); o = bou("bm", (x, y, ROAD - .4), (x, y, ROAD - .4 + n * .55), .085, m); [tama("bn", .105, (x, y, ROAD - .4 + q * .55), m, (1, 1, .35), small=True) for q in range(n + 1)]
    LT = []
    for k in range(12): y = 21.0 + k * 1.9; g = Geo(); g.tube([(x, y, ROAD + 3.7 - .75 * (1 - (x / 3.1) ** 2)) for x in [q * .31 - 3.1 for q in range(21)]], .016, lin("#17343C"), 5); obj("ls", g.mesh("ls", WOODV)); LT += [(tama("lt", .14, (x, y, ROAD + 3.52 - .75 * (1 - (x / 3.1) ** 2)), WARM, (1, 1, 1.25), small=True), k + x) for x in (-1.9, -.95, 0, .95, 1.9)]
    K = [Hk(rnd.choice(CODES_), (sx * (1.62 + .12 * (k % 2)), 20.8 + 2.35 * k + sx * .5, ROAD - .28), 17, sx * -.55, ph=k * 1.1 + sx, sp=7 + k % 3, amp=.30) for k in range(9) for sx in (-1, 1)]; BL = [(kikyu(p, s, SAD[i], c_), V3(p), i) for p, s, i, c_ in (((-3.6, 43, ROAD + 9.5), 1.3, 0, "p1"), ((3.9, 47, ROAD + 11.5), 1.5, 1, "p9"), ((-7.5, 34, ROAD + 11), 1.2, 3, "p3"))]
    def u(t):
        O = [MT.orb(i, t) for i in range(4)]
        for o, x, y in RD: d = sum(math.exp(-(((x - p[0]) / .42) ** 2 + ((y - p[1]) / .55) ** 2)) * math.exp(-max(0, p[2] - ROAD - MT.R) * 3) for p in O); o.location.z = ROAD - TT * 30 - .10 * min(1, d)
        wh.rotation_euler = (0, -.42 * t, 0)
        for o, a in GO: q = a + .42 * t; o.location = c + V3((math.cos(q) * RR, -TT * 25 * 0, math.sin(q) * RR - TL * 50 * .92 + TL * 25)); o.rotation_euler = (math.pi / 2 + .0, .06 * math.sin(t * 1.4 + a * 3), 0)
        for k in K: k(t)
        for o, p, i in BL: o.location = p + V3((.25 * math.sin(.5 * t + i), 0, .3 * math.sin(.7 * t + i * 2)))
        for o, q in LT: o.rotation_euler = (.12 * math.sin(t * 1.6 + q), 0, 0)
    return u
# ================= 3 点棒の橋と滝 =================
@world("taki")
def _():
    PL, FL, X = [], [], MT.XB; Y0, Y1 = MT.Y_BR0, MT.Y_BR1; n = int((Y1 - Y0) / .72) + 1
    for i in range(4):      # 1万・5千・千・百点の橋。100点の橋だけ、渡ったあとから板が落ちる
        L = (1.0, .96, .90, .80)[i]
        for k in range(n):
            y = Y0 + .22 + k * .72; o = stick((X[i] - L / 2, y, 0), (X[i] + L / 2, y, 0), (10, 5, 1, 8)[i], 2.25); z = MT.bridge_z(y) - .118 * L; o.location.z = z; o.rotation_euler.x = math.atan2(MT.bridge_z(y + .1) - MT.bridge_z(y - .1), .2); PL.append((o, V3((X[i], y, z)), o.rotation_euler.x, MT._find(lambda t: MT.yg(t) + MT.lagy(3, t) - y - .35, 8.5, 14.4) + .10 if i == 3 else 99, k))
        for sx in (-.36, .36): g = Geo(); g.tube([(X[i] + sx * L, y, MT.bridge_z(y) - .16 * L) for y in [Y0 - .3 + q * .5 for q in range(int((Y1 - Y0 + .8) / .5) + 1)]], .035, lin("#8A5A34"), 6); obj("rp", g.mesh("rp", WOODV))
    for sx in (-1, 1):      # 牌の崖
        for k in range(8):
            for q in range(8): hai(rnd.choice(CODES_), (sx * (5.0 + .55 * math.sin(k * 1.7 + q) + .9 * (q % 2)), 45.5 + k * 2.15, ROAD - 9.5 + q * 2.35), 68, (rnd.uniform(-.05, .05), rnd.uniform(-.05, .05), -sx * .55 + rnd.uniform(-.14, .14)), BKS[(k + q) % 4], up=True)
        for k in range(6):
            for q in range(4): hai(rnd.choice(CODES_), (sx * (1.3 + k * 1.5), 64.2 + .5 * (k % 2) + .28 * k, SEA - 1.0 + q * 2.2 + .35 * (k % 3)), 66, (0, rnd.uniform(-.05, .05), -sx * .25), BKS[(k + q) % 4], up=True) if k > 2 else None
    for k in range(5): hai(rnd.choice(CODES_), ((k - 2) * 1.12, 62.75, ROAD - .62 * 1.0), 40, (0, 0, rnd.uniform(-.05, .05)), BKS[k % 4])      # 落ち口の台
    for sx in (-1, 1):      # 点棒と水の滝
        for k in range(190): m = k % 3; x, y = sx * rnd.uniform(3.1, 4.3), rnd.uniform(47, 61.5); L = rnd.uniform(.45, .95); o = stick((0, 0, 0), (0, 0, L), rnd.choice((1, 5, 8, 10)), 1.0) if m == 0 else bou("wf", (0, 0, 0), (0, 0, rnd.uniform(1.0, 2.6)), rnd.uniform(.015, .04), CYN if m == 1 else WHT); o.name = "meguru_taki"; FL.append((o, x, y, rnd.uniform(0, 1), rnd.uniform(9, 12), rnd.uniform(-.4, .4), tuple(o.scale)))
        for k in range(26): FL.append((tama("meguru_shibuki", 1, (0, 0, 0), CLD, small=True), sx * rnd.uniform(2.9, 4.6), rnd.uniform(46.5, 62), rnd.random(), 0, k, (rnd.uniform(.35, .75),) * 3))      # 滝つぼのしぶき
    KQ = [(kikyu(p, s, SAD[i], c), V3(p), i) for p, s, i, c in (((-2.4, 66, ROAD + 5.0), 1.0, 2, "p8"), ((2.9, 72, ROAD + 7.0), 1.2, 0, "p7"))]
    def u(t):
        for o, p, rx, tb, k in PL: v = max(0.0, t - tb); o.location = p + V3((.25 * v * math.sin(k * 2.1), -.3 * v, -.5 * MT.G * v * v)); o.rotation_euler.x = rx + v * (2.6 + k % 3) * (1 if k % 2 else -1); o.rotation_euler.y = v * 1.3 * math.sin(k)
        for o, x, y, ph, v, tw, sc_ in FL:
            if v == 0: q = (t * .55 + ph) % 1.0; o.location = (x + .3 * math.sin(tw), y, SEA + .1 + .8 * q); o.scale = tuple(c * math.sin(math.pi * q) ** .7 for c in sc_); continue
            H = ROAD + 6.5 - SEA; q = (t * v / H + ph) % 1.0; f = min(1, 9 * q, 9 * (1 - q)); o.location = (x + tw * .3, y, SEA + H * (1 - q)); o.scale = tuple(c * f for c in sc_)
        for o, p, i in KQ: o.location = p + V3((.3 * math.sin(.5 * t + i), 0, .3 * math.sin(.7 * t + i)))
    return u
# ================= 水面（川と海で1枚） =================
WNODE = []
def water():
    m = bpy.data.materials.new("m_sea"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; bs = N["Principled BSDF"]; bs.inputs["Base Color"].default_value = hexc("#0B5B6E"); bs.inputs["Roughness"].default_value = .10; bs.inputs["Emission Color"].default_value = hexc("#0E7F92"); bs.inputs["Emission Strength"].default_value = .28; tc = N.new("ShaderNodeTexCoord"); H = []
    for sc_, k in ((.55, .5), (1.7, .5)): mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sc_,) * 3; nz = N.new("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 3; L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs[0]); H.append(nz); WNODE.append((mp, sc_))
    ad = N.new("ShaderNodeMath"); L.new(H[0].outputs[0], ad.inputs[0]); L.new(H[1].outputs[0], ad.inputs[1]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .35; L.new(ad.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], bs.inputs["Normal"])
    ge = N.new("ShaderNodeNewGeometry"); e = N.new("ShaderNodeEmission"); cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .42; cr.color_ramp.elements[1].position = .66; cr.color_ramp.elements[0].color = hexc("#1796A8"); cr.color_ramp.elements[1].color = hexc("#D8FFF6"); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = .5; L.new(ad.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.0      # 下から見ると、光のゆれる天井
    x = N.new("ShaderNodeMixShader"); L.new(ge.outputs["Backfacing"], x.inputs[0]); L.new(bs.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs[0]); return m
M_SEA = water()
def sibuki(i, t0, p):
    """水しぶき（輪としずく）。t0 に p へ飛びこむ（または、飛び出す）"""
    g = Geo(); g.lathe([(.93, 0, (1, 1, 1)), (.965, .05, (1, 1, 1)), (1, 0, (1, 1, 1))], 48); W_ = withm(g.mesh("wa", IV), WHT); R_ = [obj("wa", W_) for _ in range(2)]; D = [(tama("sz", 1, (0, 0, 0), CYN if k % 2 else WHT, small=True), TAU * k / 16 + i, .6 + .9 * rnd.random(), 4.2 + 3.4 * rnd.random(), .035 + .05 * rnd.random()) for k in range(16)]
    def u(t):
        for k, o in enumerate(R_): q = sg(t, t0 + .12 * k, t0 + 1.1 + .12 * k); s = (.2 + 2.1 * q) if 0 < q < 1 else 0; o.location = (p[0], p[1], SEA + .03); o.scale = (s, s, s * .8 * (1 - q))
        for o, a, r, v, s in D: q = t - t0; z = v * q - .5 * MT.G * q * q; ok = q > 0 and z > -.2; o.location = (p[0] + r * 1.5 * q * math.cos(a), p[1] + r * 1.5 * q * math.sin(a), SEA + max(z, -.2)); o.scale = (s if ok else 0,) * 3
    return u
@world("mizu")
def _():
    g = Geo(); g.add([(-70, 40, 0), (70, 40, 0), (70, 111.5, 0), (-70, 111.5, 0)], [(0, 1, 2, 3)], [(1, 1, 1)] * 4); o = obj("sea", withm(g.mesh("sea", IV, False), M_SEA), (0, 0, SEA)); U = [sibuki(i, MT.T_IN[i], MT.P_IN[i]) for i in range(4)] + [sibuki(9, MT.T_SURF, (MT.MOONX + .8, MT.MOONY, 0)), sibuki(11, MT.T_SURF + .1, (MT.MOONX - .8, MT.MOONY + .5, 0))]
    def u(t): [setattr(mp.inputs["Location"], "default_value", (.10 * t * (1 if k else -1), -.35 * t, .22 * t)) for k, (mp, _) in enumerate(WNODE)]; [f(t) for f in U]
    return u
# ================= 川の底・海の底（1枚の地面） =================
bed, gz = MT.bed, MT.gz
def m_bed():
    m = vcol("m_bed", .95); nt = m.node_tree; N, L = nt.nodes, nt.links; bs = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord"); O = []
    for sc_, sp in ((.55, 1), (.83, -1)): mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sc_, sc_, .1); v = N.new("ShaderNodeTexVoronoi"); v.feature = "SMOOTH_F1" if 0 else "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 1.0; L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], v.inputs[0]); r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs["From Min"].default_value = .16; r.inputs["From Max"].default_value = .0; L.new(v.outputs["Distance"], r.inputs[0]); O.append(r); WCAU.append((mp, sp))
    a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; L.new(O[0].outputs[0], a.inputs[0]); a.inputs[1].default_value = .55; mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = .45; L.new(O[1].outputs[0], mu.inputs[0]); L.new(mu.outputs[0], a.inputs[2]); bs.inputs["Emission Color"].default_value = hexc("#A8FFE9"); mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = .55; mm.name = "ひかり"; L.new(a.outputs[0], mm.inputs[0]); L.new(mm.outputs[0], bs.inputs["Emission Strength"]); return m
WCAU = []; M_BED = m_bed()
def bed_mesh():
    g = Geo(); XS = [-34 + q * 1.0 for q in range(69)]; YS = [58 + q * .8 for q in range(66)]; s1, s2, s3 = lin("#7E8B6A"), lin("#5E7A66"), lin("#C9D3B0"); V = [(x, y, bed(x, y)) for y in YS for x in XS]; C = [cmix(cmix(s1, s2, .5 + .5 * math.sin(x * 2.1 + y * 1.7)), s3, ease(sg(y, 88, 97)) * .9) for y in YS for x in XS]; n = len(XS); g.add(V, [(a * n + b, a * n + b + 1, (a + 1) * n + b + 1, (a + 1) * n + b) for a in range(len(YS) - 1) for b in range(n - 1)], C); return g.mesh("bed", M_BED)
def fish_mesh(L, W_, H, body, spot_=None, n=12, m=12, rn=None, tail=1.0):
    """魚（頭が -y の向き）。体・尾びれ・背びれ"""
    g = Geo(); P = [0, .30, .62, .86, .98, 1.0, .95, .82, .62, .42, .26, .17, .14]; V, C = [], []
    for a in range(n + 1):
        q = a / n; r = P[round(q * 12)]
        for k in range(m): f = TAU * k / m; V.append((W_ / 2 * r * math.cos(f), -L / 2 + L * q, H / 2 * r * math.sin(f))); c = cmix(lin("#FFFFFF"), body, .15 + .85 * max(0, math.sin(f)) ** .5) if not spot_ else (body if (math.sin(q * 9 + 1.3 * math.cos(f) + (rn.random() if rn else 0) * .2) + .9 * math.sin(f)) > .75 else lin("#FFF8EE")); C.append(c)
    g.add(V, [(a * m + k, a * m + (k + 1) % m, (a + 1) * m + (k + 1) % m, (a + 1) * m + k) for a in range(n) for k in range(m)], C); e = L / 2; c = cmix(body, lin("#FFFFFF"), .72)
    g.add([(0, e - .02 * L, 0), (.0, e + .26 * L * tail, H * .62), (0, e + .14 * L * tail, 0), (0, e + .26 * L * tail, -H * .62)], [(0, 1, 2), (0, 2, 3)], [c] * 4); g.add([(0, -.10 * L, H * .44), (0, .02 * L, H * .80), (0, .22 * L, H * .36)], [(0, 1, 2)], [c] * 3)
    for s in (-1, 1): g.add([(s * W_ * .42, -.18 * L, -H * .10), (s * W_ * 1.25, -.02 * L, -H * .28), (s * W_ * .40, -.02 * L, -H * .16)], [(0, 1, 2)], [c] * 3); g.ball((s * W_ * .34, -L * .40, H * .10), .045 * L, lin("#17343C"), nu=8, nv=5)
    return g.mesh("sakana", SKIN)
def oyogu(o, L, amp, w, ph=0.0): return Yure(o, lambda V, t: V + np.stack([amp * L * np.clip(V[:, 1] / L + .55, 0, 1.4) ** 2 * np.sin(w * t - 5.0 * (V[:, 1] / L + .5) + ph), np.zeros(len(V)), np.zeros(len(V))], 1))
@world("kawa")
def _():
    global BED; BED = obj("bed", bed_mesh()); DI = ["z3", "z4", "m9", "p1", "z6", "s9", "z2", "p9", "m1", "s1", "z7", "p2", "m8", "s8", "p7", "m3", "s4", "p6"]; U = []; k = 0
    for y0 in (69.8, 79.2, 83.4):      # 川底に、捨て牌が6枚ずつ「河」の形で並ぶ。1枚だけ横向き＝リーチ
        for r in range(3):
            x = -2.45
            for c in range(6): sd = (y0 == 79.2 and r == 1 and c == 3); w = (TL if sd else TW) * 31; hai(DI[(k * 7 + c * 5 + r * 3) % 18], (x + w / 2, y0 + r * 1.17 - (.13 if sd else 0), bed(x + w / 2, y0 + r * 1.17) + .02), 31, (rnd.uniform(-.03, .03), rnd.uniform(-.03, .03), math.pi / 2 if sd else rnd.uniform(-.025, .025)), BKS[int(y0) % 4]); x += w + .03; k += 1
    p = V3((0, 87.6, bed(0, 87.6) + .02)); hai("p1", p, 40, (0, 0, .05), BKG); L_ = spot("hail", "POINT", p + V3((0, 0, 1.5)), 110, "#FFD27A", .4); g = Geo(); g.lathe([(.0, 0, (1, 1, 1)), (1.25, .0, (1, 1, 1))], 40); obj("hai0", withm(g.mesh("wa2", IV), alpha_glow("m_hik", "#FFE09A", 1.2, .22)), p + V3((0, 0, .03)))      # 最後の1枚（河底牌）だけが光る
    for s in (-1, 1): o = stick((s * 3.05, MT.Y_DIV, -26.0), (s * 3.05, MT.Y_DIV, -21.25), 10, 1.15); o.rotation_euler.rotate_axis("X", math.pi / 2); tama("tl", .18, (s * 3.05, MT.Y_DIV - .34, -22.7), WARM, (1, 1, 1.3))
    o = stick((-3.9, MT.Y_DIV, -21.42), (3.9, MT.Y_DIV, -21.42), 5, .55); o.rotation_euler.x += math.pi / 2
    for s in (-1, 1):      # 岸の石と竹
        for k in range(30): y = rnd.uniform(62, 90); x = s * rnd.uniform(3.6, 7.5); g = Geo(); g.ball((0, 0, 0), 1, lin(rnd.choice(("#8FA08A", "#6F8A80", "#A9B08C"))), (1.2, 1, .62), 12, 8, .06, rnd); obj("ishi", g.mesh("ishi", GRV), (x, y, bed(x, y) + .05), rnd.uniform(.3, .95), (0, 0, rnd.uniform(0, 6)))
    V, F, C, B = [], [], [], []      # 水草（1つの形にまとめて、ゆらす）
    for k in range(120):
        sea = k >= 70; s = rnd.choice((-1, 1)); y = rnd.uniform(63, 89) if not sea else rnd.uniform(96, 112); x = s * (rnd.uniform(3.0, 5.6) if not sea else rnd.uniform(3.8, 13)); H = rnd.uniform(1.0, 2.7) * (1 if not sea else 1.7); z0 = bed(x, y) - .1; a = rnd.uniform(0, 6); c0, c1 = lin("#1E7A4C"), lin(rnd.choice(("#7FE08A", "#4FC58A", "#C8E86A"))); n = len(V)
        for q in range(9): w = .13 * (1 - (q / 8) ** 2) + .012; [(V.append((x + e * w * math.cos(a), y + e * w * math.sin(a), z0 + H * q / 8)), C.append(cmix(c0, c1, q / 8)), B.append((q / 8, H, k))) for e in (-1, 1)]
        F += [(n + 2 * q, n + 2 * q + 1, n + 2 * q + 3, n + 2 * q + 2) for q in range(8)]
    g = Geo(); g.add(V, F, C); B = np.array(B); W_ = Yure(obj("kusa", g.mesh("kusa", GRS)), lambda V, t: V + np.stack([.30 * B[:, 1] * B[:, 0] ** 2 * np.sin(1.3 * t + B[:, 2] - 2 * B[:, 0]), .34 * B[:, 1] * B[:, 0] ** 2 * (.7 + .4 * np.sin(1.1 * t + B[:, 2] * 1.7 - 2 * B[:, 0])), -.10 * B[:, 1] * B[:, 0] ** 2], 1))
    KOI = []
    for k, (c, sp_, L) in enumerate((("#E8431F", 1, 1.5), ("#FFB21F", 0, 1.35), ("#E8431F", 1, 1.25), ("#2B3A44", 1, 1.4), ("#FF7A2B", 0, 1.1), ("#E8431F", 1, 1.6), ("#FFD24A", 0, 1.2))): o = obj("koi", fish_mesh(L, L * .24, L * .30, lin(c), sp_, rn=random.Random(k))); KOI.append((o, oyogu(o, L, .16, 6.5 + k * .4, k * 1.7), k))
    def koi(k, t): s = -1 if k % 2 else 1; v = (3.4, 3.0, 2.2, 2.7, 3.7, 1.9, 2.5)[k]; y = (66, 70, 74, 79, 64, 84, 81)[k] + v * (t - 14.6); x = s * (1.2 + .35 * (k % 3)) + .75 * math.sin(.8 * t + k * 1.9); return V3((x, y, -23.6 - .5 * (k % 3) + .22 * math.sin(1.1 * t + k)))
    RAY = [(bou("ray", (0, 0, 0), (0, 0, 1), 1, alpha_glow("m_ray", "#C9FFF2", .95, .13, -1) if not k else bpy.data.materials["m_ray"]), k) for k in range(18)]
    def u(t):
        [setattr(mp.inputs["Location"], "default_value", (.16 * t * s, .10 * t, 0)) for mp, s in WCAU]; W_(t)
        for o, f, k in KOI: p, q = koi(k, t), koi(k, t + .05); d = q - p; o.location = p; o.rotation_euler = (math.atan2(-d.z, math.hypot(d.x, d.y)) * -1, 0, math.atan2(d.y, d.x) + math.pi / 2); f(t)
        for o, k in RAY: x = -6 + 12 * ((k * .381 + .5) % 1) + .5 * math.sin(.4 * t + k); y = 63 + (k * 4.7) % 55; zb = bed(x, y); bou_set(o, (x, y, SEA + .1), (x + 1.4, y + 2.2, zb), .16 + .22 * (k % 3) / 2 + .05 * math.sin(.9 * t + k * 2))
    return u
@world("umi")
def _():
    U = []; ms = bpy.data.materials.new("m_moon"); ms.use_nodes = True; nt = ms.node_tree; bs = nt.nodes["Principled BSDF"]; tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(MTEX, "moon.png")); nm = nt.nodes.new("ShaderNodeTexImage"); nm.image = bpy.data.images.load(os.path.join(MTEX, "moon_n.png")); nm.image.colorspace_settings.name = "Non-Color"; nn = nt.nodes.new("ShaderNodeNormalMap"); nn.inputs[0].default_value = 1.4; nt.links.new(nm.outputs[0], nn.inputs[1]); nt.links.new(nn.outputs[0], bs.inputs["Normal"]); nt.links.new(tx.outputs[0], bs.inputs["Base Color"]); nt.links.new(tx.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = .95; bs.inputs["Roughness"].default_value = .35
    me = bpy.data.meshes.new("moon"); n = 72; V = [(0, 0, .13)] + [(r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z) for r, z in ((.94, .13), (1.0, .06), (1.0, -.06), (.94, -.13)) for k in range(n)] + [(0, 0, -.13)]; F = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(1 + a * n + k, 1 + (a + 1) * n + k, 1 + (a + 1) * n + (k + 1) % n, 1 + a * n + (k + 1) % n) for a in range(3) for k in range(n)] + [(len(V) - 1, 1 + 3 * n + (k + 1) % n, 1 + 3 * n + k) for k in range(n)]; me.from_pydata(V, [], F); uv = me.uv_layers.new(name="u"); [setattr(uv.data[l], "uv", (.5 + .5 * V[me.loops[l].vertex_index][0], .5 + .5 * V[me.loops[l].vertex_index][1])) for l in range(len(me.loops))]; me.materials.append(ms); me.shade_smooth(); MO = obj("moon", me); ML = spot("moonl", "POINT", (0, 0, 0), 500, "#FFD98A", 1.2)
    T_ = [(hai(rnd.choice(CODES_), (0, 0, 0), rnd.uniform(9.5, 14), bk=rnd.choice(BKS)), rnd.uniform(0, TAU), rnd.uniform(3.5, 7.2), rnd.uniform(-1, 1), rnd.uniform(-.5, .5)) for _ in range(110)]      # 牌の魚の群れ
    J = []; JM = [alpha_glow(f"m_jel{k}", c, 1.15, .16, .35) for k, c in enumerate(("#FF9ECF", "#8FD8FF", "#C9A8FF", "#FFE08A"))]
    for k in range(9):
        e = empty("kr"); g = Geo(); w = (1, 1, 1); g.lathe([(0, .62, w), (.38, .55, w), (.68, .36, w), (.86, .08, w), (.90, -.12, w), (.74, -.05, w), (.40, .10, w), (0, .18, w)], 26); dm = obj("dome", withm(g.mesh("dome", IV), JM[k % 4]), parent=e); g = Geo(); [g.tube([(.55 * math.cos(TAU * q / 9), .55 * math.sin(TAU * q / 9), -.28 * z) for z in range(9)], [.030 - .0028 * z for z in range(9)], w, 4) for q in range(9)]; tn = obj("tnt", withm(g.mesh("tnt", IV), JM[k % 4]), parent=e); f = Yure(tn, lambda V, t, k=k: V + np.stack([.16 * np.abs(V[:, 2]) * np.sin(2.2 * t + 2.2 * V[:, 2] + k), .16 * np.abs(V[:, 2]) * np.cos(1.9 * t + 2.0 * V[:, 2] + k * 2), np.zeros(len(V))], 1)); J.append((e, dm, f, V3(((-1) ** k * rnd.uniform(2.6, 7), rnd.uniform(97, 111), rnd.uniform(-35.5, -25.5))), rnd.uniform(.7, 1.25), k)); hai(rnd.choice(("p5", "p7", "s1", "z6", "z7")), (0, .05, .08), 11, up=True, parent=e)
    for k in range(30):      # 点棒のサンゴ
        x = rnd.choice((-1, 1)) * rnd.uniform(3.2, 13); y = rnd.uniform(97, 114); z = bed(x, y); s = rnd.uniform(.9, 2.3)
        for q in range(7): a = TAU * q / 7 + rnd.uniform(-.3, .3); l = s * rnd.uniform(.6, 1.0); d = V3((math.cos(a) * .55, math.sin(a) * .55, 1)).normalized() * l; stick((x, y, z - .1), V3((x, y, z - .1)) + d, rnd.choice((1, 5, 8, 10)), 1.15); tama("cr", .10 * s, V3((x, y, z - .1)) + d, rnd.choice((SAD[0], SAD[3], RED_, WARM)), small=True)
    g = Geo(); b1, b2 = lin("#2C5C86"), lin("#DCEBF2"); P = [(0, 0), (.45, .05), (.80, .14), (1.0, .28), (.98, .42), (.84, .56), (.62, .70), (.38, .83), (.20, .94), (.12, 1.0)]; n = 22; V, C = [], []
    for r, q in P: V += [(1.55 * r * math.cos(TAU * k / n), -6 + 11 * q, 1.45 * r * math.sin(TAU * k / n) - .35 * r * (1 - q)) for k in range(n)]; C += [b2 if math.sin(TAU * k / n) < -.25 and q < .62 else b1 for k in range(n)]
    g.add(V, [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(len(P) - 1) for k in range(n)], C); g.add([(0, 4.7, .05), (2.1, 6.6, .10), (.35, 5.9, .06), (0, 6.2, .06), (-.35, 5.9, .06), (-2.1, 6.6, .10)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)], [b1] * 6); [g.add([(s * 1.35, -2.9, -.5), (s * 3.3, -1.0, -1.3), (s * 1.25, -1.7, -.7)], [(0, 1, 2)], [b1] * 3) for s in (-1, 1)]; [g.ball((s * 1.28, -4.0, -.25), .11, lin("#0E2230"), nu=8, nv=6) for s in (-1, 1)]; KU = obj("kujira", g.mesh("kujira", SKIN)); KF = Yure(KU, lambda V, t: V + np.stack([np.zeros(len(V)), np.zeros(len(V)), .050 * np.clip(V[:, 1] + 1.5, 0, 9) ** 2 * np.sin(1.7 * t - .30 * V[:, 1])], 1))
    B_ = [(tama("aw", 1, (0, 0, 0), alpha_glow("m_awa", "#E8FFFB", 1.2, .10, .5) if not k else bpy.data.materials["m_awa"], small=True), k % 4, MT.T_IN[k % 4] + .10 + (k // 4) * .30, rnd.uniform(-.16, .16), rnd.uniform(.03, .085)) for k in range(116)]      # 玉から出る泡
    def u(t):
        p, s = MT.moon(t); MO.location = p; MO.scale = (MT.MR * s,) * 3; k = ease(sg(t, MT.T_SURF, 28.4)); MO.rotation_euler = (Matrix.Rotation(mix(MT.TILT, math.pi * .5, k), 3, "X") @ Matrix.Rotation(.45 * (t - 22), 3, "Z")).to_euler(); ML.location = V3(p) + V3((0, -1.2, 1.7)) * (1 + 3 * k); ML.data.energy = 60 + 640 * ease(sg(t, 20.2, 23.0)) * (1 - .6 * k)
        for o, a, r, z, w in T_: q = a + (.62 + .14 * w) * t; c = V3((0, 107.2, -31.0 + 3.6 * z)); f = lambda q: c + V3(((r + 1.4) * 1.12 * math.cos(q), .62 * r * math.sin(q), .9 * math.sin(2 * q + a) + .25 * math.sin(3 * t + a * 5))); p, p2 = f(q), f(q + .04); d = (p2 - p).normalized(); o.location = p; o.rotation_euler = (d.to_track_quat("Y", "Z").to_matrix() @ Matrix.Rotation(.5 + .35 * math.sin(5 * t + a * 3), 3, "Y")).to_euler()
        for e, dm, f, p, s, k in J: q = math.sin(2.4 * t + k * 1.3); e.location = p + V3((.4 * math.sin(.4 * t + k), 0, .45 * t % 9 * 0 + .7 * math.sin(.55 * t + k * 2) + .12 * q)); e.scale = (s,) * 3; e.rotation_euler = (.10 * math.sin(.7 * t + k), .10 * math.cos(.6 * t + k), 0); dm.scale = (1 + .10 * q, 1 + .10 * q, 1 - .12 * q); f(t)
        KU.location = (-15 + 3.3 * (t - 17.8), 113.5, -28.2 + .8 * math.sin(.5 * t)); KU.rotation_euler = (0, 0, math.pi / 2); KU.scale = (1.15,) * 3; KF(t)
        for o, i, t0, x, r in B_: q = t - t0; a = MT.orb(i, t0) if t0 < MT.T_JUMP[i] else (0, 0, 0); z = a[2] + .1 + 1.5 * q; ok = 0 < q and z < SEA - .05 and t0 < 25.2; o.location = (a[0] + x + .08 * math.sin(5 * q + x * 40), a[1] - .1, z); o.scale = (r * min(1, 5 * q) * (1 + .25 * q) if ok else 0,) * 3
    return u
# ================= 花とウマの道: 春 → 夏 → 秋 → 冬 =================
YS_ = (112.0, 124.0, 134.0, 144.0, 158.0); SEA_ = lambda y: min(3, sum(y >= q for q in YS_[1:4]))
GC4 = [lin(c) for c in ("#8CCF5E", "#3FA355", "#D8A544", "#EDF6FA")]; GD4 = [lin(c) for c in ("#5FA83F", "#2C8246", "#B9772E", "#CFE3EE")]
def scol(y, C=GC4):
    for k in (1, 2, 3):
        if y < YS_[k] + 1.2: return cmix(C[k - 1], C[k], ease(sg(y, YS_[k] - 1.2, YS_[k] + 1.2)))
    return C[3]
def bloom(t, y, d=0.0): return ease(sg(MT.yh(0, t) + 9.0 - d * .4 - y, 0, 4.2))      # ウマが近づくと、花が開く
@world("hana")
def _():
    YS = [109 + .5 * k for k in range(102)]
    for i in range(4):      # 4本の走る道
        g = Geo(); a, b = MT.XL[i] - .665, MT.XL[i] + .665; V, C = [], []; so = lin("#8A5F3A")
        for y in YS: z = mix(SEA - 1.6, MT.lane_z(i, y), ease(sg(y, 109.4, 111.7))); c = scol(y); V += [(a, y, z - 5), (a, y, z), (b, y, z), (b, y, z - 5)]; e = 1.0 if i % 2 else .90; C += [so, tuple(q * e for q in c), tuple(q * e for q in c), so]
        g.add(V, [(4 * k + q, 4 * k + 4 + q, 4 * k + 5 + q, 4 * k + 1 + q) for k in range(len(YS) - 1) for q in range(3)], C); obj("lane", g.mesh("lane", GRV, False))
    for s in (-1, 1):      # 両がわの野原
        g = Geo(); XS = [2.67, 2.9, 3.3, 3.8, 4.5, 5.4, 6.6, 8.2, 10.5, 14, 19, 26]; V = [(s * x, y, gz(s * x, y)) for y in YS for x in XS]; C = [cmix(scol(y), scol(y, GD4), .5 + .5 * math.sin(x * 2.3 + y * 1.1)) if y > 111.6 else lin("#EAD9A8") for y in YS for x in XS]; n = len(XS); g.add(V, [(k * n + q, k * n + q + 1, (k + 1) * n + q + 1, (k + 1) * n + q)[::s] for k in range(len(YS) - 1) for q in range(n - 1)], C); obj("nohara", g.mesh("nohara", GRV))
    ST = []; rn = random.Random(31); y = 112.4      # 白い牌から、本物の花が咲く（1つの所に: 牌・茎・花）
    while y < 157:
        k = SEA_(y + rn.uniform(-.8, .8))
        for s in (-1, 1):
            for d in (rn.uniform(.40, .75), rn.uniform(1.15, 1.9), rn.uniform(2.3, 3.4), rn.uniform(3.8, 5.6)):
                kd = rn.choice([q for q in SEASON[k] if not (s > 0 and q == "himawari")]); r, h, ti, _, cs = HANA[kd]; c = rn.choice(cs); x = s * (2.70 + d); yy = y + rn.uniform(-.25, .25); z = gz(x, yy); f = rn.uniform(1.15, 1.65) * (1.15 if d > 2 else 1) * (.80 if kd == "himawari" and s > 0 else 1); a = rn.uniform(0, 6); hai("z5", (x, yy, z - .14), 13 * f, (0, 0, a * .3), BKS[rn.randrange(4)]); st_ = obj("kuki", kuki(kd), (x, yy, z + .10), 0, (0, 0, a)); hd = obj("atama", head(kd, c), (x, yy, z), 0, (0, 0, 0)); ST.append((st_, hd, V3((x, yy, z + .16)), h * f, r * f, ti, a, d, rn.uniform(-.4, .4)))
        y += .66 if k != 1 else .80
    for k, kd in enumerate(("sakura", "natsu", "momiji", "yukimatsu")):      # 季節の木
        for q in range(9): s = -1 if q % 2 else 1; yy = YS_[k] + (YS_[k + 1] - YS_[k]) * (q + .5) / 9 + rn.uniform(-.4, .4); x = rn.uniform(12.0, 16.0) if s > 0 else -rn.uniform(5.9, 10.0); kk = {"natsu": "natsu", "momiji": ("momiji", "icho")[q % 3 == 1], "yukimatsu": ("yukimatsu", "ume")[q % 3 != 0]}.get(kd, kd); obj("ki", ki(kk, q % 2), (x, yy, gz(x, yy)), rn.uniform(.95, 1.45), (0, 0, rn.uniform(0, 6)))
    CH = {}
    for k, (kd, c, n, s) in enumerate((("petal", "#FFC4D6", 70, .10), ("petal", "#8FD35A", 30, .09), ("momiji", "#E8541F", 46, .13), ("yuki", None, 90, .055))):      # 舞う花びら・葉・雪
        if kd == "petal": g = Geo(); g.petal(1, .8, 0, lin(c), cmix(lin(c), (1, 1, 1), .4), .1, .2, .5, .15 if k == 0 else 0, 0); me = g.mesh("p1_" + str(k), PET)
        else: me = head(kd, c)
        CH[k] = [(obj("meguru_chiru", me), rn.uniform(-8, 8), rn.uniform(YS_[k] - 1.5, YS_[k + 1] + 1.5), rn.random(), rn.uniform(.55, 1.0) * (.8 if kd == "yuki" else 1), rn.uniform(0, 6), s * rn.uniform(.7, 1.3)) for _ in range(n)]
    for i in range(4):      # ウマの門
        x, y = MT.XL[i], MT.Y_GATE; z = MT.lane_z(i, y)
        for s in (-1, 1): o = stick((x + s * .60, y, z - .1), (x + s * .60, y, z + 3.1), 10, .75); o.rotation_euler.rotate_axis("X", math.pi / 2)
        o = stick((x - .70, y, z + 3.05), (x + .70, y, z + 3.05), 5, 1.5); o.rotation_euler.x += math.pi / 2; hai(("z1", "z2", "z3", "z4")[i], (x, y - .05, z + 3.18), 24, (0, 0, 0), BKS[i], up=True)
        for hy in MT.HURD:      # ハードル: 白い牌と、その季節の花
            z = MT.lane_z(i, hy); k = SEA_(hy); [hai("z5", (x + q * .42, hy - .15, z), 14, bk=BKS[i], up=True) for q in (-1, 0, 1)]; kd = SEASON[k][i % len(SEASON[k])]; [obj("hh", head(kd, HANA[kd][4][q % len(HANA[kd][4])]), (x + (q - 1) * .42, hy, z + .60), HANA[kd][0] * .75, (-.5, .2 * (q - 1), q)) for q in range(3)]
    K = [Hk(rn.choice(CODES_), (s * (2.72 + 2.2 + .5 * (k % 2)), 113.8 + k * 3.7, gz(s * (4.92 + .5 * (k % 2)), 113.8 + k * 3.7)), 17, -s * .8, ph=k + s, amp=.45, sp=8) for k in range(12) for s in (-1, 1)]
    def u(t):
        for st_, hd, p, h, r, ti, a, d, w in ST:
            b = bloom(t, p.y, d); sw = .06 * math.sin(1.7 * t + a * 3); H = h * (.12 + .88 * b); st_.scale = (r * 1.7 * b, r * 1.7 * b, H * b + .001); st_.rotation_euler = (sw, sw * .6, a); hd.location = p + V3((sw * H * .7, -sw * H, H * b)); o = ease(sg(b, .45, 1.0)); q = r * (.10 + .90 * o) * (b > .02); hd.scale = (q * (.35 + .65 * o), q * (.35 + .65 * o), q); hd.rotation_euler = (ti * .9 * o * (1 if MT.camera(t)[0][1] < p.y else -1) * 0 - ti * .55 * o * math.cos(w), ti * .5 * w - ti * .55 * o * (1 if p.x > 0 else -1), a)
        for k, L_ in CH.items():
            for o, x, y, ph, v, a, s in L_: q = (t * v / 6.0 + ph) % 1.0; z0 = gz(x, y) if abs(x) > 2.7 else MT.lane_z(min(3, max(0, round(x / 1.34 + 1.5))), y); o.location = (x + .8 * math.sin(1.3 * t + a) + .5 * q, y + .5 * math.cos(1.1 * t + a), z0 + 6.0 * (1 - q)); f = s * min(1, 8 * q, 8 * (1 - q)); o.scale = (f,) * 3; o.rotation_euler = (a + 2.1 * t * v, a * 2 + 1.7 * t * v, a)
        for k in K: k(t, ease(sg(MT.yh(0, t), k.p.y - 6, k.p.y - 2)))
    return u
@world("uma")
def _():
    H = [Uma(i) for i in range(4)]
    def u(t):
        for i, h in enumerate(H):
            x, y, z, ph, p, k = MT.horse(i, t); h((x, y, z), math.pi + MT.CTH[i] * ease(sg(t, MT.T_LEAP[i], MT.T_LEAP[i] + MT.T_LP)), p, -ph, k, MT.HS)
    return u
# ================= オカの丘 =================
@world("oka")
def _():
    hx, hy, hz = MT.HILL; rn = random.Random(5); R1 = MT.HR; cz = hz - R1 * .92; g = Geo(); H = MT.hillz; g.ball((hx, hy, cz), R1, lin("#6CCB6A"), (1.05, 1, .92), 60, 40); [g.ball(p, r, lin(c), (1.1, 1, .85), 40, 26) for p, r, c in (((-7.5, 168.5, cz - .4), 4.6, "#4BB36A"), ((7.8, 169.5, cz - .9), 5.0, "#55B868"), ((0, 173.5, cz - .5), 5.0, "#49AE66"))]; obj("oka", g.mesh("oka", GRV))
    for k in range(26):
        a = TAU * k / 26 + rn.uniform(-.08, .08); r = rn.uniform(2.6, 4.6); x, y = hx + r * math.cos(a), hy + r * math.sin(a)
        if y < hy - 1.0 and abs(x) < 2.4: continue
        obj("ki", ki("natsu", k % 3), (x, y, H(x, y) - .05), rn.uniform(.42, .62), (0, 0, a)); hai("z6", (x, y - .72, H(x, y - .72) + .35), 11, (0, 0, rn.uniform(-.3, .3)), up=True)      # 發の森
    for k in range(46): a = k * 2.4; r = .55 + .33 * math.sqrt(k); x, y = hx + r * math.cos(a), hy + r * math.sin(a); kd = rn.choice(("tanpopo", "sumire", "tulip", "suisen")); f = rn.uniform(.55, .8); obj("kuki", kuki(kd), (x, y, H(x, y)), (HANA[kd][0] * 1.6 * f, HANA[kd][0] * 1.6 * f, HANA[kd][1] * .55 * f), (0, 0, a)); obj("atama", head(kd, rn.choice(HANA[kd][4])), (x, y, H(x, y) + HANA[kd][1] * .55 * f), HANA[kd][0] * f, (-.35, 0, a))
    CL = []
    for k in range(150):      # 雲の海
        a = rn.uniform(0, TAU); r = rn.uniform(6.2, 17); x, y = hx + r * math.cos(a), hy + r * math.sin(a) * .95; CL.append((tama("cl", rn.uniform(.8, 2.1), (x, y, -18.4 + rn.uniform(-.5, .5)), CLD, (1.35, 1.1, .55)), k))
    g = Geo(); g.lathe([(2.3, 15, (1, 1, 1)), (.75, 0, (1, 1, 1))], 40); BM = alpha_glow("m_beam", "#FFF0B8", 1.1, .26, -1); LB = obj("beam", withm(g.mesh("beam", IV), BM), (hx, hy, hz - .1)); SP = [(tama("meguru_ks", 1, (0, 0, 0), (WHT, ORBM[3], WARM)[k % 3], small=True), rn.uniform(0, TAU), rn.uniform(.1, 1.0), rn.random(), rn.uniform(.03, .075), rn.uniform(3.2, 5.0)) for k in range(150)]
    LS = spot("okal", "SPOT", (hx, hy, hz + 14), 0, "#FFE9A8", .3, (hx, hy, hz)); LS.data.spot_size = .30; K = [Hk(rn.choice(("s2", "s3", "s4", "s6", "s8", "z6")), (hx + x, hy + y, H(hx + x, hy + y)), 13, x * .35, ph=k, amp=.35, sp=8) for k, (x, y) in enumerate(((-1.9, -1.5), (1.9, -1.6), (-1.1, -2.5), (1.2, -2.6), (-2.7, -.3), (2.7, -.4)))]; BL = [(kikyu(p, s, SAD[i], c), V3(p), i) for p, s, i, c in (((-4.6, 171, -5.5), 1.1, 0, "p3"), ((4.9, 173, -6.8), 1.2, 3, "p4"), ((0.6, 180, -3.0), 1.3, 1, "p5"))]
    def u(t):
        k = ease(sg(t, 35.7, 36.5)) * (1 - .85 * ease(sg(t, 37.9, 38.9))); LB.scale = (max(.001, k),) * 2 + (1,); LS.data.energy = 9000 * k
        for o, a, r, ph, s, v in SP: q = (t * v / 13 + ph) % 1.0; w = .75 + 1.4 * q; o.location = (hx + r * w * math.cos(a + 1.2 * t), hy + r * w * math.sin(a + 1.2 * t), hz + 13 * (1 - q)); o.scale = (s * k * min(1, 8 * q, 8 * (1 - q)),) * 3
        for o, q in CL: o.rotation_euler = (0, 0, .05 * math.sin(.5 * t + q))
        for q in K: q(t, ease(sg(t, 35.3, 36.0)))
        for o, p, i in BL: o.location = p + V3((.25 * math.sin(.5 * t + i), 0, .3 * math.sin(.7 * t + i * 2)))
    return u
# ================= 合計の谷: てんびん =================
@world("goukei")
def _():
    px, py, pz = MT.PIV; rn = random.Random(9); g = Geo(); a, b = lin("#F2B63C"), lin("#C98A22"); fl = pz - 5.05; g.lathe([(0, 0, a), (1.7, 0, a), (1.75, .22, a), (1.25, .36, b), (.62, .52, a), (.42, .9, b), (.20, 1.4, a), (.16, 4.7, a), (.26, 4.85, b), (.16, 5.0, a), (0, 5.05, a)], 48); po = obj("po", g.mesh("po", GOLD), (px, py, fl)); hai("z5", (px, py - .62, fl + .30), 27, up=True); tama("pt", .26, (px, py, pz + .05), GOLD); BE = empty("beam_"); BE.location = (px, py, pz); BE_ = stick((-MT.ARM - .35, 0, 0), (MT.ARM + .35, 0, 0), 1, .62, BE); BE_.rotation_euler.x = math.pi / 2 * 0
    PN = []
    for s in (-1, 1):
        e = empty("pn"); g = Geo(); g.lathe([(0, -.10, b), (.85, -.09, a), (1.10, .0, a), (1.16, .08, a), (1.10, .07, b), (0, .06, b)], 48); obj("sara", withm(g.mesh("sara", GOLD), GOLD), parent=e); g = Geo(); g.lathe([(0, .10, lin("#17755B")), (1.02, .10, lin("#17755B"))], 40); obj("sf", withm(g.mesh("sf", IV), FELT), parent=e); PN.append((e, s, [(bou("ch", (0, 0, 0), (0, 0, 1), .022, GOLD), q) for q in (.6, 2.5, 3.8, 5.7)]))
    g = Geo(); g.lathe([(0, 0, lin("#1B5C6B")), (16, .0, lin("#124552")), (17, -.6, lin("#0C3440"))], 80); obj("yuka", g.mesh("yuka", GRV), (px, py + 3, fl - .02))
    for r, n, h0 in ((6.4, 15, 1), (8.6, 21, 2), (11.4, 28, 3)):      # 牌の谷（すり鉢の形）
        for k in range(n):
            a_ = -1.95 + 3.9 * k / (n - 1); s = 40 + 9 * h0; x, y = px + r * math.sin(a_), py + 1.8 + r * math.cos(a_) * .95; z = fl
            for q in range(h0 + (k * 3 + h0) % 3): hai(rn.choice(CODES_), (x, y, z), s, (0, rn.uniform(-.03, .03), -a_ * .72 + rn.uniform(-.06, .06)), BKS[(k + q) % 4], up=True); z += TL * s
    K = [Hk(rn.choice(CODES_), (px + r * math.sin(a_), py + .4 + r * math.cos(a_) * .9, fl), 17, -a_ * .7, ph=a_ * 3, amp=.40, sp=7) for r in (4.0, 4.9) for a_ in [(-1.7 + 3.4 * k / 9) for k in range(10)] if abs(a_) > .30 or r > 4.5]; TO = [(tama("tr", .13, (px + 5.6 * math.sin(a_), py + 1.2 + 5.2 * math.cos(a_), fl + 2.7), WARM), a_) for a_ in [(-1.9 + 3.8 * k / 12) for k in range(13)]]
    PE = [(obj("kaze", head(kd, c)), i, rn.uniform(-.9, .9), rn.uniform(0, 6), rn.uniform(.25, .8), s) for i in range(4) for kd, c, s, n in (("sakura", None, .10, 9), ("kosmos", "#F06AA8", .10, 4), ("momiji", "#E8541F", .10, 5), ("tanpopo", None, .08, 4)) for _ in range(n)]      # 玉を運ぶ、花びらの風
    def u(t):
        a_ = MT.tilt(t); BE.rotation_euler = (0, a_, 0)
        for e, s, ch in PN:
            p = V3(MT.pan(s, t)); e.location = p; top = V3((px + s * MT.ARM * math.cos(a_), py, pz + (a_ if s > 0 else -a_) * MT.ARM - .06))
            for o, q in ch: bou_set(o, p + V3((1.10 * math.cos(q), 1.10 * math.sin(q), .05)), top, .022)
        for k in K: k(t, .35 + .65 * ease(sg(t, 43.0, 43.5)))
        for o, i, lag, a, r, s in PE: tt = t + lag * .55; ok = MT.T_WIND[i] - .3 < tt < MT.T_PAN[i] + .7; q = MT.orb(i, min(max(tt, MT.T_WIND[i]), MT.T_PAN[i])); f = sg(tt, MT.T_WIND[i] - .3, MT.T_WIND[i] + .3) * (1 - sg(tt, MT.T_PAN[i], MT.T_PAN[i] + .7)) if ok else 0; o.location = (q[0] + r * math.cos(5 * t + a), q[1] + r * .8 * math.sin(3 * t + a * 2), q[2] + r * math.sin(5 * t + a)); o.scale = (s * f,) * 3; o.rotation_euler = (a + 4 * t, a + 3 * t, a)
    return u
# ================= 点の銀河 =================
@world("ginga")
def _():
    gx, gy, gz_ = MT.GC; rn = random.Random(3); E = empty("gg"); E.location = (gx, gy + 1.8, gz_); T0 = Matrix.Rotation(1.02, 4, "X"); G_ = []
    for k in range(2300):      # 渦: よく見ると、小さな牌と花と光の粒
        arm = k % 4; q = rn.random() ** .72; r = 2.0 + 7.4 * q; a = arm * TAU / 4 + 3.1 * math.log(1 + r) + rn.gauss(0, .17); p = V3((r * math.cos(a), r * math.sin(a), rn.gauss(0, .12 + .15 * q)))
        if k % 7 == 0: o = obj("gh", head(*rn.choice((("sakura", None), ("kosmos", "#F06AA8"), ("himawari", None), ("momiji", "#E8541F"), ("ume", "#F05C8C"), ("ajisai", "#5B8DF0")))), p, rn.uniform(.10, .20), [rn.uniform(0, 6) for _ in range(3)], E)
        elif k % 7 in (1, 2): o = hai(rn.choice(CODES_), p, rn.uniform(4.2, 9) * (1.25 - .5 * q), [rn.uniform(0, 6) for _ in range(3)], rn.choice(BKS), parent=E)
        else: o = tama("gs", rn.uniform(.018, .055) * (1.4 - .5 * q), p, ORBM[arm] if k % 5 else WHT, parent=E, small=True)
        G_.append((o, p, tuple(o.scale), q, tuple(o.rotation_euler), rn.uniform(-1, 1)))
    HO = tama("core", 1, (gx, gy + 1.8, gz_), alpha_glow("m_core", "#FFE9B8", 1.5, .75, -1)); HL = spot("corel", "POINT", (gx, gy + .6, gz_), 0, "#FFE2A8", .8)
    def u(t):
        E.rotation_euler = (T0 @ Matrix.Rotation(.36 * (t - 43) + .0, 4, "Z")).to_euler(); k = ease(sg(t, 43.5, 46.0))
        for o, p, s, q, r, w in G_: f = ease(sg(k, .45 * q, .45 * q + .55)); m = 1 + 1.3 * (1 - f); o.location = (p.x * m, p.y * m, p.z - 3.5 * (1 - f)); o.scale = tuple(c * f for c in s); o.rotation_euler = (r[0] + w * t, r[1] + .7 * w * t, r[2])
        z = 2.1 * k + .55 * sum(math.exp(-((t - g - .1) / .22) ** 2) for g in MT.T_GO); HO.scale = (z,) * 3; HL.data.energy = 260 * z
    return u
# ================= 玉・光の尾・鳥 =================
ORBS = []
@world("itsumo")
def _():
    for i in range(4): e = empty(f"orb{i}"); tama(f"orbc{i}", MT.R, (0, 0, 0), ORBM[i], parent=e); tama(f"orbi{i}", MT.R * .40, (-MT.R * .25, -MT.R * .66, MT.R * .34), WHT, parent=e); L = spot(f"ol{i}", "POINT", (0, 0, 0), 16, HEX[i], .3); g = Geo(); n = 18; g.add([(0, 0, 0)] * (n * 6), [(a * 6 + k, a * 6 + (k + 1) % 6, (a + 1) * 6 + (k + 1) % 6, (a + 1) * 6 + k) for a in range(n - 1) for k in range(6)], [(1, 1, 1)] * (n * 6)); ORBS.append((e, L, obj(f"tr{i}", withm(g.mesh(f"tr{i}", IV), ORBM[i])), n))
    B = empty("tori"); S = lambda n, r, l, m, z=(1, 1, 1), p=None: tama(n, r, l, m, z, p or B); S("bd", .20, (0, 0, 0), BAM, (1, 1.35, 1)); S("hd", .115, (0, -.25, .20), SAD[1]); S("bk", .05, (0, -.39, .19), GOLD, (.6, 1.7, .6)); [S("ey", .024, (x, -.33, .24), INK_) for x in (-.065, .065)]; [(bou("cr", (k * .02, -.22, .28), (k * .09, -.18, .46), .012, GOLD, B), S("crt", .032, (k * .09, -.18, .47), RED_)) for k in (-1, 0, 1)]; WG = []
    for x in (-1, 1): w = empty("wg", B); w.location = (x * .14, .02, .06); S("w1", .24, (x * .22, .02, 0), BAM, (1.35, .80, .14), w); w2 = empty("wg2", w); w2.location = (x * .42, .03, 0); S("w2", .21, (x * .20, .06, 0), SAD[1], (1.4, .70, .12), w2); WG.append((w, w2, x))
    TL_ = []
    for k in range(5): a = (k - 2) * .28; e = empty("tl", B); e.location = (0, .20, .02); q = V3((math.sin(a) * .80, .85 * math.cos(a), .16)); bou("t1", (0, 0, 0), q, .020, BAM, e); S("t2", .105, q, BAM, (1, 1, .35), e); S("t3", .068, q + V3((0, 0, .03)), RED_, (1, 1, .35), e); TL_.append((e, k))
    def u(t):
        for i, (e, L, tr, n) in enumerate(ORBS):
            p = V3(MT.orb(i, t)); on = 1 - ease(sg(t, MT.T_GO[i] - .10, MT.T_GO[i])); e.location = p; e.scale = (max(on, .0),) * 3; L.location = p + V3((0, -.12, MT.R + .12)); L.data.energy = 16 * on; dt = .036 * min(1, 4.4 / max(.1, (p - V3(MT.orb(i, max(MT.T_HIT, t - .62)))).length)); Q = [V3(MT.orb(i, max(MT.T_HIT, t - dt * k))) for k in range(n)]; V = []      # 光の尾: 通ったあとを、だんだん細く
            for k, q in enumerate(Q): d = (Q[max(0, k - 1)] - Q[min(n - 1, k + 1)]); d = d.normalized() if d.length > 1e-5 else V3((0, 1, 0)); a = d.cross(V3((0, 0, 1)) if abs(d.z) < .92 else V3((1, 0, 0))).normalized(); b = d.cross(a); r = .115 * (1 - k / (n - 1)) ** .8 * on * min(1, (Q[0] - Q[-1]).length * 1.5); V += [c for m in range(6) for c in (q + (a * math.cos(TAU * m / 6) + b * math.sin(TAU * m / 6)) * r)]
            tr.data.vertices.foreach_set("co", V); tr.data.update()
        p, h, f, on = bird(t); B.location = p; B.scale = (1.15 * on,) * 3; B.rotation_euler = h; w = math.sin(11 * t) * f
        for a, b, x in WG: a.rotation_euler = (0, -x * (.35 + .75 * w), 0); b.rotation_euler = (0, -x * (.10 + .55 * math.sin(11 * t - .9) * f), 0)
        for e, k in TL_: e.rotation_euler = (.10 * math.sin(3 * t + k * .5), 0, .05 * math.sin(2.3 * t + k))
    return u
def _birdp(t):
    """一索の鳥の道（場所, 出す大きさ）"""
    if t < 14.2: f = MT.focus(t); a, b = ease(sg(t, 4.6, 6.0)), ease(sg(t, 12.2, 14.2)); return V3((f[0] + 1.35 * math.sin(.9 * t), f[1] + 2.5 + .8 * math.sin(.6 * t) - 8 * (1 - a) + 7 * b, max(f[2], ROAD - .5) + 1.75 + .22 * math.sin(2.1 * t) + 6 * (1 - a) + 11 * b)), sg(t, 4.4, 4.9) * (1 - sg(t, 13.8, 14.2))
    if t < 34.6: a, b = ease(sg(t, 26.4, 28.2)), ease(sg(t, 32.8, 34.6)); y = MT.yh(1, t); return V3((-.4 + 1.6 * math.sin(.8 * t), y - 1.2 + 1.0 * math.sin(.55 * t) + 6 * (1 - a), FIELD + 3.6 + .3 * math.sin(2 * t) + 7 * (1 - a) + 8 * b)), sg(t, 26.3, 26.9) * (1 - sg(t, 34.2, 34.6))
    hx, hy, hz = MT.HILL; c = V3((hx + 3.3 * math.cos(1.15 * t + 3.0), hy + 2.4 * math.sin(1.15 * t + 3.0), hz + 2.0 + .3 * math.sin(2 * t)))      # +20 の光が降る間（36.4〜37.6秒）は、玉のうしろを飛ぶ
    if t < 38.6: return c, sg(t, 34.8, 35.3)
    seat = V3((MT.PIV[0], MT.PIV[1], MT.PIV[2] + .50 + .0 * MT.tilt(t))); k = ease(sg(t, 38.6, 43.25)); p = c.lerp(seat, k) + V3((2.2 * math.sin(math.pi * k) * math.sin(1.7 * t), 0, 3.0 * math.sin(math.pi * k)))
    if t < 44.3: return p, 1.0
    k = ease(sg(t, 44.3, 46.2)); a = 1.35 * (t - 44) + .6; r = 4.4; q = V3((MT.GC[0] + r * math.cos(a), MT.GC[1] + 1.2 + r * .45 * math.sin(a), MT.GC[2] + r * .8 * math.sin(a))); return p.lerp(q, k), 1.0
_BT = []
def _birdtab(hz=60):
    """鳥の向きの表（前後・横・回り・羽ばたき）。動く向きを、いつも近い方へ回るようにつなぎ、てんびんに止まる間は手前へ向けて、前後 .4秒でならす（毎コマ、その場の速さから決めると、ゆっくり曲がる所で、1コマで反対を向く）"""
    import numpy as np
    n = int(53 * hz); A = np.zeros((n, 4)); y0 = 0.0
    for k in range(n):
        t = k / hz; w = min([.15] + [max(.02, .9 * abs(t - c)) for c in (14.2, 34.6)]); p = _birdp(t)[0]; q = _birdp(t + w)[0]; r = _birdp(max(0.0, t - w))[0]; d = q - r; v = d.length / (2 * w); sit = (1 - ease(sg(v, .3, 2.0))) * ease(sg(t, 41.6, 42.6)) * (1 - ease(sg(t, 44.3, 45.0))); m = math.atan2(d.y, d.x) + math.pi / 2 if v > .3 else y0; h = m + ((0.0 - m + math.pi) % TAU - math.pi) * sit; y0 += (h - y0 + math.pi) % TAU - math.pi; d2 = (q - p) - (p - r); A[k] = (max(-.5, min(.5, -d.z / (2 * w) * .10)) * (1 - sit), max(-.6, min(.6, (d.x * d2.y - d.y * d2.x) * 260 * (.06 / w) ** 3)) * (1 - sit), y0, 1 - .85 * sit)
    g = np.exp(-(np.arange(-24, 25) / 9.0) ** 2 / 2); g /= g.sum(); return np.stack([np.convolve(np.pad(A[:, c], 24, "edge"), g, "valid") for c in range(4)], 1)
def bird(t):
    if not _BT: _BT.append(_birdtab())
    p, on = _birdp(t); x = max(0.0, min(len(_BT[0]) - 1.001, t * 60)); j = int(x); a = _BT[0][j] * (1 - x + j) + _BT[0][j + 1] * (x - j); return p, Euler((float(a[0]), float(a[1]), float(a[2]))), float(a[3]), on
# ================= 空・明かり・カメラ =================
#        秒,  空の 下・中（霧の色）・上, 霧の始まり, 霧の濃さ, 太陽の色, 太陽の強さ, 手前の明かり
SKYK = ((0.0, "#0A3440", "#0E4A58", "#041A2C", 16, .020, "#FFD9A8", 1.2, 700), (3.6, "#0F4C58", "#17697A", "#0A2A48", 16, .018, "#FFD9A8", 1.3, 650), (6.5, "#2A6F86", "#4E9BB0", "#143A6A", 20, .016, "#FFDCB0", 1.9, 500), (9.8, "#3A6E9A", "#7FA9C8", "#23457E", 20, .018, "#FFD2B8", 1.9, 480), (MT.T_DIVE - .02, "#3C86A8", "#8FC6D8", "#2E63A0", 20, .018, "#FFE2C8", 2.0, 460),
        (MT.T_DIVE, "#0C5F62", "#1E9A94", "#8CEBD8", 5, .040, "#D8FFF0", 1.6, 260), (18.6, "#0A5468", "#17869A", "#6FD8DC", 5, .036, "#C8FFF4", 1.5, 240), (20.4, "#052C4E", "#0C527E", "#2E9CBE", 6, .034, "#A8E4FF", 1.0, 200), (24.0, "#063460", "#0F6694", "#4FC0D8", 6, .030, "#C8EEFF", 1.1, 200), (MT.T_OUT - .02, "#0E6A8C", "#2AA3B8", "#9FEBE6", 6, .026, "#E0FFF4", 1.7, 260),
        (MT.T_OUT, "#F3C9B8", "#FBDCC4", "#8FB6E8", 22, .011, "#FFE6C4", 2.6, 420), (29.4, "#CFE6EE", "#DDF0F2", "#6FB4EE", 26, .010, "#FFF2D8", 3.0, 360), (31.6, "#F0D3A8", "#F6DDB8", "#7AA8DC", 26, .010, "#FFDDA8", 2.8, 380), (33.4, "#D8E4F0", "#E6EEF6", "#8FA8D8", 24, .012, "#FFF0E4", 2.6, 380), (35.6, "#F6C79A", "#FCDDB4", "#6E8FD0", 24, .012, "#FFDFA8", 2.6, 400),
        (38.4, "#D98F9A", "#F0B39A", "#5868B8", 22, .013, "#FFCF9A", 2.2, 420), (40.4, "#5A4A8A", "#9A6A9E", "#28306E", 18, .016, "#FFC8A0", 1.5, 520), (43.6, "#1E2458", "#3A3C80", "#0E1440", 18, .016, "#D8C8FF", 1.1, 480), (45.6, "#050A22", "#0B1C44", "#040818", 26, .012, "#C8D8FF", .6, 200), (52.0, "#050A22", "#0B1C44", "#040818", 26, .012, "#C8D8FF", .6, 200))
w_ = bpy.data.worlds.new("mw"); sc.world = w_; w_.use_nodes = True; nt_ = w_.node_tree; tc_ = nt_.nodes.new("ShaderNodeTexCoord"); se_ = nt_.nodes.new("ShaderNodeSeparateXYZ"); gg_ = nt_.nodes.new("ShaderNodeGroup"); gg_.node_tree = SKY; nt_.links.new(tc_.outputs["Generated"], se_.inputs[0]); nt_.links.new(se_.outputs[2], gg_.inputs[0]); nt_.links.new(gg_.outputs[0], nt_.nodes["Background"].inputs[0]); nt_.nodes["Background"].inputs[1].default_value = 1.0
SUN = spot("sun", "SUN", (0, 0, 40), 2, "#FFFFFF", 1, (0, 0, 0)); SUN.data.angle = math.radians(7); KEYL = spot("keyl", "AREA", (0, 0, 0), 500, "#FFE2BC", 5); RIML = spot("riml", "AREA", (0, 0, 0), 300, "#8FD8FF", 6)
STR = []; _g = Geo(); _rn = random.Random(11); [_g.ball(V3((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * 150, s, (1, 1, 1), nu=5, nv=4) for a, b, s in [(_rn.uniform(0, TAU), _rn.uniform(-.75, 1.5), _rn.uniform(.10, .34)) for _ in range(620)]]
def _star():
    m = alpha_glow("m_star", "#FFF6DC", 1.6, 1.0); return obj("hoshi", withm(_g.mesh("hoshi", IV), m)), m
HOSHI, M_STAR = _star()
def sky(t):
    j = max(0, min(len(SKYK) - 2, sum(t >= k[0] for k in SKYK) - 1)); a, b = SKYK[j], SKYK[j + 1]; q = ease(sg(t, a[0], b[0])); C = [cmix(lin(x), lin(y), q) for x, y in zip(a[1:4], b[1:4])]
    for n, c in zip(("bot", "mid", "top"), C): SKY.nodes[n].outputs[0].default_value = (*c, 1)
    FOG.nodes["start"].outputs[0].default_value = mix(a[4], b[4], q); FOG.nodes["k"].outputs[0].default_value = mix(a[5], b[5], q); SUN.data.color = cmix(lin(a[6]), lin(b[6]), q); SUN.data.energy = mix(a[7], b[7], q); KEYL.data.energy = mix(a[8], b[8], q); RIML.data.energy = .55 * mix(a[8], b[8], q)
    s = max(1 - ease(sg(t, 5.0, 9.0)), ease(sg(t, 41.0, 45.0))); next(n for n in M_STAR.node_tree.nodes if n.type == "MIX_SHADER").inputs[0].default_value = s; HOSHI.hide_render = s < .01
SHOW = dict(taku=(-1, 5.4), machi=(1.8, 12.4), taki=(5.2, 14.75), mizu=(6.5, 27.6), kawa=(14.0, 25.9), umi=(14.0, 38.9), hana=(25.1, 38.2), uma=(25.1, 41.2), oka=(30.5, 42.2), goukei=(37.0, 46.6), ginga=(43.3, 60), itsumo=(-1, 60)); STATE = {}
fog_all(); cd_ = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd_); add(cam); sc.camera = cam; cd_.dof.use_dof = True; cd_.clip_end = 400
r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 24; r_.resolution_x, r_.resolution_y = SIZE; r_.image_settings.file_format = "PNG"; r_.use_persistent_data = "--keep" in sys.argv; sc.view_settings.view_transform = "Standard"
MOONS = [o for o in WORLD["umi"] if o.name.startswith("moon")]
def pose(t):
    L, A, lens = MT.camera(t); uw = L[2] < SEA; on = {k: a <= t < b for k, (a, b) in SHOW.items()}
    if uw: on["taki"] = on["hana"] = on["uma"] = False      # 水の中からは、上の世界を描かない（水面の光だけ）
    else: on["kawa"] = False
    for k, v in on.items():
        if STATE.get(k) != v:
            for o in WORLD[k]: o.hide_render = not v
            STATE[k] = v
        if v: [f(t) for f in UP.get(k, ())]
    if on["umi"] and not uw: [setattr(o, "hide_render", o not in MOONS) for o in WORLD["umi"]]; STATE["umi"] = None      # 水から出たら、月だけ残す（空の月になる）
    sky(t); L, A = V3(L), V3(A); f = V3(MT.focus(t)); cam.location = L; cam.rotation_euler = (A - L).to_track_quat("-Z", "Y").to_euler(); cd_.lens = lens; cd_.dof.focus_distance = max(1.0, (f - L).length); cd_.dof.aperture_fstop = 7.0; HOSHI.location = L
    b = (L - f); b.z = 0; b = b.normalized() if b.length > .1 else V3((0, -1, 0)); s = V3((-b.y, b.x, 0)); KEYL.location = f + b * 4.6 + s * -3.4 + V3((0, 0, 6.2)); KEYL.rotation_euler = (f - KEYL.location).to_track_quat("-Z", "Y").to_euler(); RIML.location = f - b * 7.0 + s * 4.5 + V3((0, 0, 5.0)); RIML.rotation_euler = (f - RIML.location).to_track_quat("-Z", "Y").to_euler(); SUN.rotation_euler = V3((.35, .55, -1.0)).lerp(V3((-.55, .35, -.95)), ease(sg(t, MT.T_OUT, MT.T_OUT + 1.5)) * (1 - ease(sg(t, 37.0, 39.5)))).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update(); return MT.scene(t)
NF_ = int(MT.T_END * FPS); only = arg("--frames", ""); todo = eval(only, {"range": range, "NF": NF_}) if only else range(NF_); todo = [todo] if isinstance(todo, int) else list(todo); print("物の数", len(bpy.data.objects), {k: len(v) for k, v in WORLD.items()}, flush=True)
koma.hon(arg, OUT, FPS, todo, pose, lambda: {})
for f_ in todo:
    fp = os.path.join(OUT, f"f{f_:04d}.png")
    if os.path.exists(fp): continue
    t0 = time.time(); nm = pose(f_ / FPS); t1 = time.time(); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f_, nm, "形", round(t1 - t0, 1), "描く", round(time.time() - t1, 1), flush=True)
print("DONE", flush=True)

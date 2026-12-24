# -*- coding: utf-8 -*-
"""「点数計算マシン」（docs/video-ideas.md の6）。4人の点数が光る玉になって、ウマとオカの世界を旅する。scene.py --scene machine
今は**構成を確かめる静止画**（--frames に場面の名前をカンマで。無ければ全部）。場面ごとに世界を1つずつ作り、描く時は、ほかの世界を消す。
玉の色: 赤＝1位・青＝2位・緑＝3位・金＝4位。点数は 45,000・30,000・17,000・8,000 → +65.0・+10.0・-23.0・-52.0（25,000点持ち30,000点返し・ウマ10-30。合計0）
  --app <まじゃすこの結果の画面のpng>（場面 ginga のスマホに映す）"""
import ast
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "towns3d.py"), encoding="utf-8").read(), "towns3d.py", "exec")); kit()
FONT = os.environ.get("CZ_FONT", ""); V3 = Vector; TAU = math.tau
def borrow(fn, names):
    t = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn), encoding="utf-8").read()); t.body = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name in names]; assert len(t.body) == len(names), fn; exec(compile(t, fn, "exec"), globals())
borrow("jansou3d.py", ["text3d", "deck_mesh"]); _TM = {}; from ugoki import ease, sg
BKG, BKO, BKB, BKR = (mat(n, c, .28) for n, c in (("mk_g", "#1C8A5F"), ("mk_o", "#F0A21C"), ("mk_b", "#2C79B8"), ("mk_r", "#C94B45"))); BKS = (BKG, BKO, BKB, BKR)
HEX = ("#FF3B30", "#2B7BFF", "#1FD36A", "#FFB400"); ORB = [glow(f"orb{i}", c, 1.9) for i, c in enumerate(HEX)]; SAD = [mat(f"sad{i}", c, .4) for i, c in enumerate(HEX)]
IV = pmat("m_iv", "#FFF6E2", .32, .02); GOLD = pmat("m_gold", "#F2B63C", .25, .05, metal=.85); WD = pmat("m_wd", "#A8693A", .5, .2, 8, .2, dark="#7A4726"); WDL = pmat("m_wdl", "#D9A066", .5, .15, 8, .1, dark="#B87D45"); FELT = pmat("m_felt", "#0F6B52", .95, .1, 30, .05)
GR1, GR2 = pmat("m_gr", "#2F9E6B", .9, .15, 2, .1), pmat("m_gr2", "#48BC7F", .9, .12, 3, .1); NIGHT = pmat("m_ni", "#0E4A5C", .8, .1, 2); CLD = pmat("m_cld", "#DDF1F5", .95, .03); BAM = pmat("m_bam", "#2FA35B", .35, .12, 4); BAMR = pmat("m_bamr", "#C8443B", .35, .08, 4); RED_ = mat("m_red", "#C9342E", .4); INK_ = mat("m_ink", "#17343C", .4)
WARM = glow("m_warm", "#FFA83E", 1.7); WHT = glow("m_wht", "#FFF4D6", 1.6); CYN = glow("m_cyn", "#5DD8FF", .9); NUM = glow("m_num", "#FFFFFF", 3.2); WIN = glow("m_win", "#FFAE42", 1.5); BLU_ = glow("m_blu", "#0E6C8C", .55); TXT = {}; NOW_ = [""]
rnd = random.Random(7); WORLD = {}; CODES_ = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]
def ring_(name, R, r, m): bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=10, rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(m); return o
def world(k):
    def d(f): NOW_[0] = k; TXT[k] = []; a = set(bpy.data.objects); f(); WORLD[k] = [o for o in bpy.data.objects if o not in a]; return f
    return d
def disc(name, r, h, loc, m):
    """大きな丸い台（96角。cyl は16角なので、大きいと角が見える）。loc＝底の真ん中"""
    me = bpy.data.meshes.new(name); n = 96; V = [(r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z) for z in (0, h) for k in range(n)]; me.from_pydata(V, [], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]); me.materials.append(m); o = bpy.data.objects.new(name, me); add(o); o.location = loc; return o
def moji(t, p, size=60, col="#FFFFFF"): TXT[NOW_[0]].append((t, tuple(p), size, col))      # 字は、あとから絵にのせる（3Dの字は、小さいと読めない）。.json に場所を残す
def hai(code, loc, s=30.0, rot=(0, 0, 0), bk=None, up=False):
    """牌を1枚。s＝本物の何倍か。up＝立てて、表を手前（-y）へ（loc は底の真ん中）"""
    o = bpy.data.objects.new("hai", deck_mesh(code, bk or BKG)); add(o); o.scale = (s,) * 3; o.rotation_euler = Euler(rot) if not up else (Matrix.Rotation(rot[2], 3, "Z") @ Matrix.Rotation(math.pi / 2, 3, "X") @ Matrix.Rotation(rot[0], 3, "X")).to_euler(); p = V3(loc)
    if up: p = p + V3((0, 0, TL * s / 2)) + Matrix.Rotation(rot[2], 3, "Z") @ V3((0, TT * s / 2, 0))
    o.location = p; return o
def orb(i, loc, r=.17, txt=None, ts=.34, dz=.42):
    fsphere(f"orbc{i}", r, loc, ORB[i]); fsphere(f"orbi{i}", r * .42, V3(loc) + V3((-r * .25, -r * .68, r * .32)), WHT)
    ld = bpy.data.lights.new(f"ol{i}", "POINT"); ld.energy = 16; ld.color = hexc(HEX[i])[:3]; ld.shadow_soft_size = .3; o = bpy.data.objects.new(f"ol{i}", ld); add(o); o.location = V3(loc) + V3((0, -.1, r + .12))
    if txt: moji(txt, V3(loc) + V3((0, 0, dz)), int(170 * ts), HEX[i])
def trail(i, P, r=.05):
    """玉の通ったあと: だんだん細くなる光の線"""
    for k, (a, b) in enumerate(zip(P, P[1:])): q = (k + 1) / len(P); flimb(f"tr{i}", a, b, r * q, ORB[i]); fsphere("trs", r * q, b, ORB[i])
def light(kind, loc, e, col, size=2.0, tgt=(0, 0, 0)):
    ld = bpy.data.lights.new("L", kind); ld.energy = e; ld.color = hexc(col)[:3]
    if kind == "AREA": ld.size = size
    o = bpy.data.objects.new("L", ld); add(o); o.location = loc; o.rotation_euler = (V3(tgt) - V3(loc)).to_track_quat("-Z", "Y").to_euler()
def stars(n=150, y=26, w=22, z0=0, z1=30): [fsphere("st", rnd.uniform(.02, .06), (rnd.uniform(-w, w), y + rnd.uniform(-3, 3), rnd.uniform(z0, z1)), WHT) for _ in range(n)]
def stick(a, b, n=5, w=.34, m=None):
    """巨大な点棒（a → b）。赤い点は真ん中"""
    a, b = V3(a), V3(b); d = b - a; q = d.to_track_quat("X", "Z").to_euler(); bbox("tb", (d.length, w, w * .45), (a + b) / 2, IV, q, r=.3); R = q.to_matrix(); C = (a + b) / 2 + R @ V3((0, 0, w * .23)); cols = [RED_ if n in (1, 5) else INK_]
    pts = [(0, 0)] if n == 1 else [(x * .15, 0) for x in range(-2, 3)] if n == 5 else [((k % 4 - 1.5) * .17, (k // 4 - .5) * .15) for k in range(8)]
    for x, y in pts: o = fsphere("tbd", .085 if n == 1 else .048, C + R @ V3((x, y, 0)), cols[0], (1, 1, .35)); o.rotation_euler = q
def tori(p, s=1.0, col=None):
    """一索の鳥（作り物）: 体・頭・冠・開いた羽と、目玉もようの尾"""
    p = V3(p); g, r_, b_ = BAM, RED_, SAD[1]; S = lambda n, r, l, m, sc=(1, 1, 1): fsphere(n, r * s, p + V3(l) * s, m, sc)
    S("bd", .20, (0, 0, 0), g, (1, 1.3, 1)); S("hd", .11, (0, -.24, .22), b_); S("bk", .05, (0, -.37, .21), GOLD, (.6, 1.6, .6)); [S("ey", .022, (x, -.32, .26), INK_) for x in (-.06, .06)]
    for k in (-1, 0, 1): flimb("cr", p + V3((k * .02, -.22, .30)) * s, p + V3((k * .09, -.18, .46)) * s, .012 * s, GOLD); S("crt", .03, (k * .09, -.18, .46), r_)
    for x in (-1, 1): o = S("wg", .26, (x * .34, .02, .12), g, (1.35, .75, .16)); o.rotation_euler = (0, -x * .45, x * .25); o = S("wg2", .20, (x * .58, .10, .24), b_, (1.3, .7, .14)); o.rotation_euler = (0, -x * .5, x * .35)
    for k in range(5): a = (k - 2) * .30; e = V3((math.sin(a) * .85, .70, .18 + .35 * math.cos(a))); flimb("tl", p + V3((0, .18, 0)) * s, p + e * s, .022 * s, g); S("tle", .10, e, g, (1, .4, 1)); S("tle2", .065, e + V3((0, -.035, 0)), r_, (1, .4, 1))
def uma(i, p, th=0.0, s=1.0, run=0.0, body=None):
    """ウマ（木馬のような丸い形）。背に玉がのる。run＝足の開き"""
    e = empty("uma"); e.location = p; e.rotation_euler = (0, 0, th); e.scale = (s,) * 3; B = body or IV; SM = SAD[i]; f = lambda n, r, l, m, sc=(1, 1, 1): fsphere(n, r, l, m, sc, e)
    f("ub", .42, (0, 0, 1.02), B, (.82, 1.45, .88)); flimb("un", (0, -.42, 1.12), (0, -.76, 1.66), .19, B, e); f("uh", .23, (0, -.90, 1.74), B, (.80, 1.45, .88)); f("um", .15, (0, -1.13, 1.64), WDL, (.95, 1, .9))
    for x in (-1, 1): f("ue", .042, (x * .165, -.99, 1.83), INK_); o = f("ur", .085, (x * .11, -.76, 1.98), B, (.5, .45, 1.3)); o.rotation_euler = (0, x * .25, 0)
    for k in range(6): q = k / 5; f("mn", .13, (0, -.70 + .42 * q, 1.98 - .66 * q), SM, (.55, 1, 1))
    for k in range(5): q = k / 4; f("ta", .13 - .012 * k, (0, .58 + .30 * q, 1.18 - .52 * q * q), SM, (.8, 1, 1.1))
    for x, y, a in ((-.2, -.38, .55), (.2, -.38, .10), (-.2, .40, -.50), (.2, .40, -.05)): k = V3((x, y - a * run * .55, .52)); h = V3((x, y - a * run * 1.15, .13 + .20 * run * abs(a))); flimb("ul", (x, y, .85), k, .125, B, e); f("uk", .115, k, B); flimb("ul", k, h, .095, B, e); f("uf", .12, h, INK_, (1, 1.15, .8))
    f("us", .43, (0, .02, 1.11), SM, (.84, .72, .87)); cyl_ = bbox("ust", (.10, .05, .30), (.36, .02, .86), GOLD, (0, 0, 0), e); return e, 1.02 + .42 * .87 + .10
def tree(p, s=1.0, code="z6"):
    p = V3(p); flimb("tk", p, p + V3((0, 0, .8 * s)), .11 * s, WD)
    for k, (r, h) in enumerate(((.52, 1.05), (.42, 1.45), (.28, 1.78))): fsphere("tc", r * s, p + V3((0, 0, h * s)), GR2 if k % 2 else GR1, (1, 1, .8))
    hai(code, p + V3((0, -.50 * s, .86 * s)), 12 * s, (0, 0, rnd.uniform(-.15, .15)), up=True)
def haikko(code, p, s=20, th=0.0, pose=0, bk=None):
    """手足のはえた牌の子（世界の住人）。pose 0＝ばんざい・1＝走る・2＝見上げる"""
    e = empty("hk"); e.location = p; e.rotation_euler = (0, 0, th); h, w, t = TL * s, TW * s, TT * s; o = hai(code, (0, 0, 0), s, bk=bk or rnd.choice(BKS), up=True); o.parent = e; o.location = V3((0, t / 2, h * .28 + h / 2)); L = lambda a, b, r=.045: flimb("hl", V3(a) * h, V3(b) * h, r * h, INK_, e); F = lambda q, r=.075, m=INK_, sc=(1, 1, 1): fsphere("hf", r * h, V3(q) * h, m, sc, e); x = w / h / 2; y = t / h / 2 + .0
    a = .16 if pose == 1 else 0; L((-.18, y, .32), (-.18, y - a, .06)); L((.18, y, .32), (.18, y + a, .06 + a * .5)); F((-.18, y - a - .04, .05), .08, INK_, (1, 1.4, .7)); F((.18, y + a - .04, .05 + a * .5), .08, INK_, (1, 1.4, .7))
    for d in (-1, 1): q = (d * (x + .24), y - .03, 1.18 if pose != 1 else .60 + .25 * d); L((d * x, y, .72), q); F(q, .07, IV)
    for d in (-1, 1): F((d * .17, -.01, 1.20), .062, INK_, (1, .5, 1.25)); F((d * .17 + .015, -.035, 1.225), .02, WHT)
def kikyu(p, s, m, c="p1"):
    """気球（かごは牌）"""
    p = V3(p); fsphere("kq", s, p, m, (1, 1, 1.12)); [fsphere("kb", s * 1.004, p, IV, (.30, 1, 1.121)) for _ in (0,)]; hai(c, p + V3((0, -s * .30, -s * 2.05)), 22 * s, up=True); [flimb("kr", p + V3((a * s * .5, 0, -s * .92)), p + V3((a * s * .26, 0, -s * 1.35)), .02 * s, WD) for a in (-1, 1)]
# ================= 0 夜の卓: 役満の牌が、ドミノになって倒れていく =================
YAKU = ["m1", "m9", "p1", "p9", "s1", "s9", "z1", "z2", "z3", "z4", "z5", "z6", "z7", "z7"]      # 倒れる順＝国士無双
@world("taku")
def _():
    S = 30 * .92; disc("tk", 8.6, .5, (0, 5.2, -.5), FELT); disc("tkr", 9.4, .6, (0, 5.2, -.68), WD); o = ring_("tke", 9.0, .30, WD); o.rotation_euler = (0, 0, 0); o.location = (0, 5.2, .0); P, n = [], 19; h, w = TL * S, TT * S
    p = V3((-1.15, -2.9, 0)); a = .55      # 牌の間は、高さの8割。ゆるいS字で、おくへ
    for k in range(n): P.append(p.copy()); a = .55 * math.cos(k * .36); p += V3((math.sin(a + .15), math.cos(a + .15), 0)) * h * .80
    for k, p in enumerate(P):
        d = (P[min(k + 1, n - 1)] - P[max(k - 1, 0)]).normalized(); th = math.atan2(-d.x, d.y); fall = (1.13, 1.12, 1.11, 1.10, 1.08, .92, .60, .25, .05)[k] if k < 9 else 0; c = YAKU[k] if k < 14 else rnd.choice(["s8", "p8", "m5", "p5", "s4"])
        o = bpy.data.objects.new("dm", deck_mesh(c, BKG)); add(o); o.scale = (S,) * 3
        M_ = Matrix.Rotation(th, 4, "Z") @ Matrix.Translation((0, w / 2, 0)) @ Matrix.Rotation(-fall, 4, "X") @ Matrix.Translation((0, -w / 2, h / 2)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Translation((0, 0, -w / 2)); o.rotation_euler = M_.to_euler(); o.location = p + M_.to_translation()
    for i in range(4): q = P[5 + i]; orb(i, (q.x + (.85, -.80, .80, -.75)[i], q.y + .1, 1.15 + .22 * i), .15)
    for c, x, y, th, q in (("p5", -2.35, .6, -.6, 1), ("s5", -2.7, 2.1, -.7, 1), ("m5", 2.6, 1.9, .5, 0), ("z7", 2.95, 6.4, .3, 0), ("z5", -3.4, 5.6, -.3, 0)): haikko(c, (x, y, 0), 21, th, q)
    stick((-3.9, 3.4, .1), (-3.0, 4.6, .1), 1); stick((3.0, .3, .1), (3.7, 2.2, .1), 5); [bbox("die", (.62,) * 3, (x, y, .31), IV, (0, 0, a), r=.14) for x, y, a in ((3.0, 4.6, .3), (3.8, 4.1, .9))]; [fsphere("dp", .11, (x, y, .63), RED_, (1, 1, .3)) for x, y in ((3.0, 4.6), (3.8, 4.1))]
    light("AREA", (0, 1.5, 7), 900, "#FFD9A0", 2.5, (0, 1.5, 0)); light("AREA", (-7, 9, 5), 500, "#4FB4D8", 4, (0, 3, 0)); stars()
# ================= 1 牌の街 =================
@world("machi")
def _():
    for k in range(26):      # 牌を敷いた道（坂の上から手前へ）
        for j in range(3): hai(rnd.choice(CODES_), ((j - 1) * .82 + .05 * math.sin(k), -2.6 + k * 1.10, -.58 + .012 * k), 30, (0, 0, rnd.uniform(-.03, .03)), BKS[(k + j) % 4])
    def tower(x, y, L, s, bk, th):      # 牌を積んだ建物
        z = -.2
        for q, c in enumerate(L): hai(c, (x + .05 * math.sin(q * 2), y, z), s, (0, 0, th), bk, up=True); z += TL * s
        return z
    tower(-3.25, 3.2, ["z5", "m1", "m9"], 58, BKO, .30); z = tower(3.45, 4.6, ["z5", "z2", "m7", "z7"], 58, BKR, -.28); tower(-3.9, 6.5, ["z5", "m3", "z1", "m8", "z6"], 60, BKB, .25); tower(4.3, 8.5, ["z5", "m5", "z4", "m2", "z7", "z3"], 60, BKG, -.2); tower(-4.6, 12.5, ["m6", "z6", "z2", "m4", "z1", "z7"], 62, BKR, .2); tower(3.9, 14, ["m2", "z3", "m9", "z5", "m1", "z6", "z2"], 62, BKO, -.15)
    for x, y, th, zz in ((-3.25, 3.2, .30, 0), (3.45, 4.6, -.28, 0), (-3.9, 6.5, .25, 0), (4.3, 8.5, -.2, 0)):      # 1階は白い牌: 窓とドアの明かり
        e = empty("wn"); e.location = (x, y - .03, -.2); e.rotation_euler = (0, 0, th)
        for a, b in ((-.36, 1.35), (.36, 1.35), (-.36, .75), (.36, .75)): bbox("w", (.42, .05, .40), (a, 0, b), WIN, (0, 0, 0), e, r=.1)
        bbox("dr", (.40, .05, .55), (0, 0, .28), WARM, (0, 0, 0), e, r=.15)
    c = V3((-.4, 17, 6.6)); R = 4.6      # 八筒の観覧車
    for r_ in (R, R * .55): o = ring_("fw", r_, .13, GOLD); o.location = c
    for k in range(8): a = TAU * k / 8 + .2; p = c + V3((math.cos(a) * R, 0, math.sin(a) * R)); flimb("fs", c, p, .07, GOLD); o = hai("p1", p + V3((0, -.25, -.85)), 48, (0, 0, 0), BKB, up=True)
    fsphere("fc", .7, c, RED_, (1, .5, 1)); [flimb("fl", c, c + V3((x, 0, -7)), .16, WD) for x in (-2.4, 2.4)]
    for k in range(22):      # 索子の竹
        x = rnd.choice((-1, 1)) * rnd.uniform(1.65, 2.3); y = rnd.uniform(-1.4, 9); h = rnd.uniform(2.0, 4.2); m = BAMR if k % 6 == 0 else BAM
        for q in range(int(h / .55)): flimb("bm", (x, y, -.3 + q * .55), (x, y, .20 + q * .55), .085, m); fsphere("bn", .10, (x, y, -.3 + q * .55), m, (1, 1, .4))
    for k in range(9): y = .5 + k * 1.5; [fsphere("lt", .10, (x, y, 3.0 + .25 * math.sin(k * 2 + x)), WARM, (1, 1, 1.2)) for x in (-1.3, 0, 1.3)]; flimb("ls", (-3.2, y, 3.35), (3.2, y, 3.35), .015, INK_)
    A = [(-.55, -.6, .55), (.45, .6, .75), (-.35, 2.0, .9), (.5, 3.4, 1.0)]
    for i, p in enumerate(A): orb(i, p, .20); trail(i, [V3(p) + V3((.12 * math.sin(k * .7 + i), .22 * k, .05 * k + .02 * k * k)) for k in range(9, -1, -1)], .07)
    haikko("s7", (-1.95, .3, -.3), 20, .4, 0); haikko("p2", (1.95, .1, -.3), 20, -.4, 0); haikko("m1", (-1.9, 2.3, -.3), 20, .4, 0); kikyu((-1.6, 13, 13.5), 1.3, SAD[0]); tori((.9, -.2, 2.25), 1.0); light("AREA", (0, -4, 7), 420, "#FFCF93", 4, (0, 3, 0)); light("AREA", (6, 16, 12), 900, "#5BC0F0", 6, (0, 6, 2)); stars(170, 32, 20, 2, 34)
# ================= 2 素点の滝 =================
@world("taki")
def _():
    N = ("45,000", "30,000", "17,000", "8,000")
    for i in range(4):      # 点棒の橋が4本。1万・5千・千・百の順に、だんだん細くなる
        x = -1.62 + i * 1.08; w = (.62, .52, .42, .30)[i]; y0 = -1.8 + .5 * i
        for k in range(8):
            if i == 3 and k in (1, 2): continue      # 100点棒の橋だけ、板が外れて落ちていく
            stick((x - .47, y0 + k * .72, .05 * k), (x + .47, y0 + k * .72, .05 * k + .02 * math.sin(k + i)), (1, 5, 1, 8)[i], w)
        for sx in (-.41, .41): flimb("rp", (x + sx, y0 - .3, -.12), (x + sx, y0 + 5.4, .25), .035, WD)
        orb(i, (x, y0 + (1.1, 1.6, 1.9, 2.4)[i], .50 + .04 * i), .20, N[i], .36, .52)
    for k, (z, a) in enumerate(((-1.2, .5), (-2.4, 1.2))): stick((1.2, -.2, z), (2.1, .1 + a * .3, z - a * .4), 8, .30)
    for k in range(420):      # 点棒の滝（左右の崖から）
        s_ = rnd.choice((-1, 1)); x = s_ * rnd.uniform(3.0, 5.4); y = rnd.uniform(4, 9); z = rnd.uniform(-7, 8); o = bbox("wf", (.09, .05, .85), (x, y, z), IV if k % 4 else CYN, (rnd.uniform(-.25, .25), rnd.uniform(-.2, .2), rnd.uniform(0, 3)), r=.3)
    for sx in (-1, 1):
        for k in range(9): z = -7 + 1.9 * k; [hai(rnd.choice(CODES_), (sx * (4.4 + .5 * math.sin(k * 1.7) + j * 1.6), 6 + .5 * j, z), 60, (0, 0, -sx * .35 + rnd.uniform(-.1, .1)), BKS[(k + j) % 4], up=True) for j in range(2)]
    kikyu((-.95, 8, 5.0), .95, SAD[3], "p8"); kikyu((1.15, 12, 7.6), 1.1, SAD[0], "p9"); tori((.1, 4.6, 3.1), 1.0)
    for k in range(7): x = -2.6 + k * .9; e = V3((x, 9.5 - .3 * abs(k - 3), 1.5 + .25 * math.sin(k * 2))); hai("z5", e - V3((0, 0, .5)), 30, bk=BKS[k % 4]); haikko(rnd.choice(CODES_), e, 20, 0, 0)
    haikko("s1", (2.05, -.5, -1.55), 14, .3, 0)
    bbox("deep", (30, 30, .1), (0, 10, -8.5), BLU_); light("AREA", (0, -4, 6), 500, "#FFE2B8", 3, (0, 1, 0)); light("AREA", (0, 9, 9), 900, "#66D0FF", 6, (0, 2, 0)); stars(120, 30, 20, 6, 34)
# ================= 3 ウマの牧場 =================
@world("uma")
def _():
    X = (-1.74, -.58, .58, 1.74); DZ = (1.55, .55, -.45, -1.25); LB = ("+30", "+10", "-10", "-30")
    def gz(i, y): return DZ[i] * ease(sg(y, -1.5, 5.0))
    for i in range(4):      # 4本の走る道。先へ行くほど、+ は上がり、- は下がる
        n = 26; V, F = [], []
        for k in range(n + 1): y = -4.5 + k * .62; z = gz(i, y); V += [(X[i] - .57, y, z), (X[i] + .57, y, z), (X[i] - .57, y, z - 6), (X[i] + .57, y, z - 6)]
        for k in range(n): a = 4 * k; F += [(a, a + 1, a + 5, a + 4), (a + 1, a + 3, a + 7, a + 5), (a + 2, a, a + 4, a + 6)]
        F.append((0, 2, 3, 1)); me = bpy.data.meshes.new("lane"); me.from_pydata(V, [], F); me.materials.append((GR1, GR2)[i % 2]); add(bpy.data.objects.new("lane", me))
        y = (.9, .2, -.5, -1.1)[i]; e, top = uma(i, (X[i], y, gz(i, y)), .0, .80, 1.0 if i % 2 == 0 else -.9); orb(i, (X[i], y + .02, gz(i, y) + top * .80 + .52), .20)
        hai(("z1", "z2", "z3", "z4")[i], (X[i], 4.6, gz(i, 4.6)), 26, bk=BKS[i], up=True); moji(LB[i], (X[i], 6.3, gz(i, 6.3) + 1.95), 78, HEX[i]); stick((X[i] - .52, 6.35, gz(i, 6.3) + 1.45), (X[i] + .52, 6.35, gz(i, 6.3) + 1.45), 5, .22); [flimb("ps", (X[i] + a, 6.35, gz(i, 6.3)), (X[i] + a, 6.35, gz(i, 6.3) + 1.5), .05, WD) for a in (-.42, .42)]
    c = V3((0, 13.5, 1.8)); cyl("mr", 3.6, .35, c, WDL); flimb("mp", c, c + V3((0, 0, 4.2)), .25, GOLD); bpy.ops.mesh.primitive_cone_add(radius1=4.0, radius2=.2, depth=1.8, location=c + V3((0, 0, 4.6)), vertices=16); bpy.context.object.data.materials.append(RED_); fsphere("mt", .35, c + V3((0, 0, 5.7)), WARM)
    for k in range(8): a = TAU * k / 8; p = c + V3((math.cos(a) * 2.8, math.sin(a) * 2.8, .3 + .3 * (k % 2))); uma(k % 4, p, a, .72, .6); flimb("mq", p, p + V3((0, 0, 3.6)), .05, GOLD); fsphere("ml", .16, c + V3((math.cos(a) * 3.9, math.sin(a) * 3.9, 3.75)), WARM)
    [tree((sx * rnd.uniform(3.3, 5.2), rnd.uniform(1, 11), .1), rnd.uniform(.9, 1.4), rnd.choice(("s2", "s3", "s6", "s8"))) for sx in (-1, 1) for _ in range(6)]; bbox("fl", (40, 40, .1), (0, 16, -.25), GR1) if 0 else None
    for sx in (-1, 1):      # 応援の牌の子たち・ハードル
        for k in range(9): haikko(CODES_[(k * 5 + (sx > 0) * 7) % 34], (sx * (2.75 + .45 * (k % 3)), 1.4 + k * .85, (DZ[0] if sx < 0 else DZ[3]) * ease(sg(1.4 + k * .85, -1.5, 5.0)) + .15 + .30 * (k % 3)), 16, -sx * .45, 0)
    for i in range(4): y = 2.6; hai("z5", (X[i], y, gz(i, y)), 17, (0, 0, 0), BKS[i], up=True); stick((X[i] - .5, y - .02, gz(i, y) + .70), (X[i] + .5, y - .02, gz(i, y) + .70), 5, .12)
    kikyu((-3.4, 15, 6.2), 1.3, SAD[1], "p7"); kikyu((3.6, 17, 7.4), 1.4, SAD[2], "p6")
    for sx in (-1, 1): disc("hl", 5.2, 3.0, (sx * 7.0, 9, -1.4), GR2)
    light("AREA", (-3, -5, 8), 900, "#FFE0B0", 4, (0, 1, 0)); light("AREA", (5, 12, 10), 900, "#7CCBFF", 6, (0, 2, 0)); stars(150, 34, 22, 4, 36)
# ================= 4 オカの丘 =================
@world("oka")
def _():
    o = fsphere("ok", 4.2, (0, 5.0, -2.6), GR2, (1.05, 1, .95)); o = fsphere("ok2", 3.0, (-4.2, 8.5, -2.2), GR1); o = fsphere("ok3", 3.2, (4.6, 9.5, -2.6), GR1)
    H = lambda x, y: -2.6 + 3.99 * math.sqrt(max(0, 1 - (x / 4.41) ** 2 - ((y - 5) / 4.2) ** 2))
    for k in range(13): a = -2.9 + k * .235 + rnd.uniform(-.05, .05); r = rnd.uniform(2.1, 3.2); x, y = r * math.cos(a + .1), 5 + r * math.sin(a + .1); (abs(x) > .95 or y > 5) and tree((x, y, H(x, y) - .05), rnd.uniform(.75, 1.05))
    [tree((x, y, H(x, y) - .05), .9) for x, y in ((-1.3, 6.6), (1.5, 6.9), (0, 7.4), (-2.4, 6.0), (2.5, 6.1))]
    for k in range(120): a = rnd.uniform(0, TAU); r = rnd.uniform(4.6, 11); fsphere("cl", rnd.uniform(.6, 1.5), (r * math.cos(a), 5 + r * math.sin(a), -2.9 + rnd.uniform(-.5, .3)), CLD, (1.3, 1.1, .55))
    top = H(0, 4.4); orb(0, (0, 4.4, top + 1.25), .30); moji("+20", (0, 4.3, top + 2.25), 130, "#FFFFFF")
    for k in range(150): a = rnd.uniform(0, TAU); r = rnd.uniform(.35, 1.25); z = rnd.uniform(.3, 9); fsphere("sp", rnd.uniform(.018, .05), (r * math.cos(a), 4.4 + r * math.sin(a), top + z), WHT if k % 3 else ORB[3])
    for k in range(6): a = TAU * k / 6; hai("z6", (1.05 * math.cos(a), 4.4 + 1.05 * math.sin(a), top + .02 + H(1.05 * math.cos(a), 4.4 + 1.05 * math.sin(a)) - top), 14, (0, 0, 0), up=True)
    e, t = uma(1, (-1.25, .7, -1.75), -.55, .78); orb(1, (-1.25, .74, -1.75 + t * .78 + .15), .16); e, t = uma(2, (1.25, .5, -1.85), .55, .78); orb(2, (1.25, .54, -1.85 + t * .78 + .15), .16); fsphere("cl", 1.3, (-1.4, 1.4, -2.45), CLD, (1.3, 1, .6)); fsphere("cl", 1.3, (1.4, 1.2, -2.55), CLD, (1.3, 1, .6))
    kikyu((-2.7, 10, 7.0), .95, SAD[0], "p3"); kikyu((2.9, 12, 5.6), 1.0, SAD[3], "p4")
    for x, y in ((-1.25, 3.0), (1.25, 2.9), (-.45, 2.3), (.5, 2.35)): haikko(rnd.choice(("s2", "s3", "s4", "s6", "s8")), (x, y, H(x, y) - .02), 13, -x * .3, 0)
    light("SPOT", (0, 4.4, 16), 5200, "#FFE9A8", 0, (0, 4.4, 0)); light("AREA", (-4, -5, 6), 800, "#FFDCA8", 4, (0, 4, 0)); light("AREA", (6, 13, 8), 700, "#7CD5FF", 6, (0, 5, 0)); stars(170, 30, 20, 2, 32)
# ================= 5 合計の谷: てんびん =================
@world("goukei")
def _():
    N = ("+65.0", "+10.0", "-23.0", "-52.0"); bbox("bs", (2.6, 1.6, .5), (0, 3, -2.2), GOLD, r=.3); hai("z5", (0, 2.9, -1.95), 40, bk=BKG, up=True); flimb("po", (0, 3, -1.9), (0, 3, 3.1), .16, GOLD); fsphere("pt", .32, (0, 3, 3.1), GOLD); stick((-2.7, 3, 2.75), (2.7, 3, 2.75), 1, .40)
    for sx, G_ in ((-1, (0, 1)), (1, (2, 3))):
        c = V3((sx * 1.75, 3, -.05)); cyl("pn", 1.28, .14, c, GOLD); cyl("pn2", 1.12, .17, c, FELT); [flimb("ch", c + V3((1.2 * math.cos(a), 1.2 * math.sin(a), .05)), (sx * 1.75, 3, 2.7), .025, GOLD) for a in (.5, 2.1, 3.6, 5.6)]
        for q, i in enumerate(G_): orb(i, c + V3(((q - .5) * 1.10, -.35, .36)), .24, N[i], .31, (.50, .86)[q])
    moji("合計 0", (0, 2.4, 3.95), 110, "#FFFFFF"); tori((0, 2.9, 4.95), 1.35); 
    for k in range(60): a = rnd.uniform(-2.6, 2.6); hai(rnd.choice(CODES_), (6.5 * math.sin(a) + rnd.uniform(-.6, .6), 8 + 3 * math.cos(a), -3 + rnd.uniform(0, 5.5)), rnd.uniform(30, 55), (0, 0, -a * .3), rnd.choice(BKS), up=True)
    haikko("z6", (-1.9, 1.6, -2.4), 24, -.3, 0); haikko("z7", (1.9, 1.6, -2.4), 24, .3, 0)
    bbox("gd", (40, 40, .2), (0, 12, -2.55), NIGHT); light("AREA", (0, -5, 7), 700, "#FFE0B0", 3, (0, 3, 0)); light("AREA", (-7, 9, 6), 700, "#5BC0F0", 5, (0, 3, 1)); light("AREA", (7, 9, 6), 500, "#8E7CFF", 5, (0, 3, 1)); stars(170, 28, 20, 2, 30)
# ================= 6 点の銀河 =================
@world("ginga")
def _():
    c = V3((0, 4, .2)); T = Matrix.Rotation(-1.02, 3, "X"); app = arg("--app", "")
    for k in range(1700):      # 渦: よく見ると、小さな牌と光の粒
        arm = k % 4; u = rnd.random() ** .72; r = 1.75 + 6.2 * u; a = arm * TAU / 4 + 3.1 * math.log(1 + r) + rnd.gauss(0, .16); p = c + T @ V3((r * math.cos(a), r * math.sin(a), rnd.gauss(0, .10 + .12 * u)))
        if k % 3: fsphere("gs", rnd.uniform(.012, .042) * (1.5 - .6 * u), p, ORB[arm] if k % 5 else WHT)
        else: hai(rnd.choice(CODES_), p, rnd.uniform(3.2, 7.5) * (1.25 - .5 * u), [rnd.uniform(0, 6) for _ in range(3)], rnd.choice(BKS))
    for i in range(4): a0 = i * TAU / 4 + .5; Q = [c + T @ V3(((1.55 + .22 * k) * math.cos(a0 + .23 * k), (1.55 + .22 * k) * math.sin(a0 + .23 * k), .1)) for k in range(16, -1, -1)]; trail(i, Q, .07); orb(i, Q[-1], .17)
    bbox("ph", (2.02, .16, 4.14), (0, 2.2, .35), INK_, (-.10, 0, .0), r=.10); bpy.ops.mesh.primitive_plane_add(size=1); s_ = bpy.context.object; s_.scale = (1.86, 1.86 * 1585 / 780, 1); s_.rotation_euler = (math.pi / 2 - .10, 0, 0); s_.location = (0, 2.105, .35); m = bpy.data.materials.new("scr"); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
    if app: tx = m.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(app); m.node_tree.links.new(tx.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1.0; bs.inputs["Base Color"].default_value = (0, 0, 0, 1)
    s_.data.materials.append(m); light("AREA", (0, -5, 5), 260, "#BFE8FF", 4, (0, 4, 0)); stars(260, 26, 18, -14, 30)
#        カメラ（場所・見る所・レンズ・しぼり）と、空の色（上・下）
STILL = {"taku": ((.5, -8.2, 5.6), (.1, .9, .2), 38, 7, "#04222E", "#0C5160"), "machi": ((.15, -7.2, 2.5), (0, 4.5, 2.35), 31, 9, "#071F3A", "#1C7A80"), "taki": ((0, -8.6, 4.4), (0, 1.6, .25), 38, 9, "#05283C", "#12707F"), "uma": ((0, -9.8, 5.6), (0, 1.8, 1.05), 40, 9, "#0B2A4A", "#2C8C93"),
         "oka": ((0, -7.6, 1.6), (0, 4.2, 1.5), 34, 9, "#123A63", "#57B7B4"), "goukei": ((0, -9.6, 2.1), (0, 3, 1.35), 36, 9, "#0A1B3C", "#195A72"), "ginga": ((0, -7.8, 1.6), (0, 3.4, .35), 37, 9, "#030B1E", "#0B2F4A")}
w = bpy.data.worlds.new("mw"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]; g_ = nt.nodes.new("ShaderNodeValToRGB"); se = nt.nodes.new("ShaderNodeSeparateXYZ"); tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Generated"], se.inputs[0]); nt.links.new(se.outputs[2], g_.inputs[0]); nt.links.new(g_.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0; g_.color_ramp.elements[0].position = .0; g_.color_ramp.elements[1].position = .55
r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; r_.resolution_x, r_.resolution_y = SIZE; r_.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "Standard"
cd_ = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd_); add(cam); sc.camera = cam; cd_.dof.use_dof = True
for k in (arg("--frames", "") or ",".join(WORLD)).split(","):
    for q, L in WORLD.items():
        for o in L: o.hide_render = q != k
    loc, tgt, lens, fs, top, bot = STILL[k]; cam.location = loc; bpy.context.view_layer.update(); cam.rotation_euler = (V3(tgt) - V3(loc)).to_track_quat("-Z", "Y").to_euler(); cd_.lens = lens; cd_.dof.focus_distance = (V3(tgt) - V3(loc)).length; cd_.dof.aperture_fstop = fs; g_.color_ramp.elements[0].color = hexc(bot); g_.color_ramp.elements[1].color = hexc(top)
    bpy.context.view_layer.update(); json.dump([[t, [(q := world_to_camera_view(sc, cam, V3(p))).x, 1 - q.y], z, c] for t, p, z, c in TXT[k]], open(os.path.join(OUT, k + ".json"), "w"), ensure_ascii=False)
    r_.filepath = os.path.join(OUT, k + ".png"); bpy.ops.render.render(write_still=True); print("STILL", k, len(WORLD[k]), flush=True)

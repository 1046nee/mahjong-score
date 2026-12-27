# -*- coding: utf-8 -*-
"""「点棒は、なぜ読める？」の、**人と部屋のいる場面**。shinkah3d.py --video tenbo の時に、hai_hito.py（今の卓・点棒をもらう・スマホに入れる）のあとに読まれる。すけた点棒箱の中の場面は tenbo3d.py。
2026-12-27 ユーザーの指定: 昔は白い点棒だけで、家では100点棒を5本輪ゴムで束ねて500点にしていた／点棒を受け渡す場面から始める／家では、**黒い箱を自分の足元に置いて**、その中に白い点棒／終わりは、点棒をもらって点数が変わり、まじゃすこに入れる（牌の動画と同じ流れ）
長さは m。席0＝自分（手前 −y）"""
# ---- 今の卓（harau・top・nyu・zen）: 断么・平和・一盃口・三色の満貫を、向かいの人からロン ----
KOKUSHI = ("m2", "m2", "m3", "m3", "m4", "m4", "p2", "p3", "s2", "s3", "s4", "s8", "s8"); MIGI_H = "p4"
PTS0, PTS1 = (24600, 31200, 26900, 17300), (32600, 31200, 18900, 17300); BOX0 = TM.TK.tenbo.kazu(PTS0[0]); MORAU = ((2, (5000, 1000, 1000, 1000)),); HAT = {2: .55}; OKU = oku_iti(); assert sum(PTS0) == sum(PTS1) == 100000 and sum(MORAU[0][1]) == PTS1[0] - PTS0[0]
def kawa2_():
    rd = random.Random(5); T = list(KOKUSHI) + [MIGI_H, "s6"]; Y = [c for c in [f"{x}{i}" for x in "mps" for i in range(1, 10)] + [f"z{i}" for i in range(1, 8)] for _ in range(4 - T.count(c))]; rd.shuffle(Y); return [[Y.pop() for _ in range(n)] for n in (9, 9, 8, 9)]
KAWA = kawa2_(); HAD, TOD = 2.23, 2.62
def s_t_zen(u):
    """青い棒が3本、点棒箱へすべりこむ。1本ごとに、上の数字が増える（21,600 → 24,600）"""
    t = u * 2.59; mise("00", 8.2); A = (.55, .95, 1.35); n = sum(t >= a + .30 for a in A); e = ba((21600 + 1000 * n, 32200 - 1000 * (n > 0), 27900 - 1000 * (n > 1), 18300 - 1000 * (n > 2))); b0 = list(BOX0); b0[2] -= 3; d = hako(e, tuple(b0)); te_narabu(); bpy.context.view_layer.update(); M = e.matrix_world
    for i, a in enumerate(A):
        f = nami_(sg(t, a, a + .32)); p0 = seki(0, .02, -.372 - .012 * i, .0045 + .0002 * i); b = M @ TM.TK.bou_iti(1, d.get(1, 0) + i); o = bo_(f"ze{i}", 1000, .078, 1.2); o.location = p0.lerp(b, f) + V3((0, -.02 * math.sin(math.pi * f), .05 * math.sin(math.pi * f))); o.rotation_euler = (M.to_euler().x * f, 0, 0)
    aite(lambda i: "n", t=t); X.point(M @ V3((0, .048, .10)), .20, "#FF7A4A", .05); cam2(((0, -1.06, 1.24), (0, -.365, .765), 62), ((0, -1.12, 1.11), (0, -.455, .705), 84), nami_(sg(t, 0, 1.6)), 9)
# ---- 昔の家（op・gomu・hako・ten8・iro） ----
TE_O = ("m2", "m3", "m4", "p6", "p7", "p8", "s2", "s2", "s3", "s4", "s5"); PON = "p3"      # 喰いタンの1,500点（親・30符1翻）
KH = V3((.385, -.590, 0)); KW, KD, KT, KN = .150, .104, .026, 4      # 黒い箱の場所（席0・床の上）・横・奥行き・高さ・しきりの数
kz = lambda z: V3((KH.x, KH.y, FZ + z))
def kuro(x, y, z, w, d, h, n): o = X.box((x, y, z), (w, d, h), X.mat("kurobako", "#15181B", .38, .0), bev=.0016); o.name = n; return o
def bako():
    """黒いプラスチックの点棒箱（ふたなし・しきり4つ。棒は、奥行きの向きに入る）"""
    c = kz(0); kuro(c.x, c.y, c.z + .002, KW, KD, .004, "kbt"); [kuro(c.x + s * (KW / 2 - .0015), c.y, c.z + KT / 2, .003, KD, KT, f"kbs{s}") for s in (-1, 1)]; [kuro(c.x, c.y + s * (KD / 2 - .0015), c.z + KT / 2, KW, .003, KT, f"kby{s}") for s in (-1, 1)]; [kuro(c.x + (i - KN / 2) * KW / KN, c.y, c.z + KT * .42, .0024, KD, KT * .84, f"kbi{i}") for i in range(1, KN)]
def sh(n, v, k=.080, kind="shiro", f=1.45):
    o = TB_.bo(v, (0, 0, 0), k, kind=kind, f=f); o.name = n; [setattr(c, "name", f"{n}_{j}") for j, c in enumerate(list(o.children))]; return o
TB_H = .080 * .055 * 1.45; TB_W = .080 * .09 * 1.45      # 棒の厚みと幅
def slot(i, k):
    """箱の、しきり i の k 本目（2列に積む）"""
    return kz(.0045 + TB_H * (k // 2 + .5)) + V3(((i - (KN - 1) / 2) * KW / KN + (.0078 if k % 2 else -.0078), 0, 0))
NAKAMI = ((0, 10000, 1), (1, 5000, 2), (2, 1000, 4))      # 箱に入っている白い棒（しきり・点・本数）。4つ目のしきりは100点棒と、束
def wagomu(n, p, w, h, rot=None, col="#D9822B", r=.00085, k=1.0, turns=3):
    """輪ゴム: 束を横にひとまわりする、細い輪（3重）"""
    e = add(bpy.data.objects.new(n, None)); L = []
    for j in range(turns): o = KG.sen([V3(((j - 1) * .0021, w / 2 * math.copysign(abs(math.cos(a)) ** .55, math.cos(a)), h / 2 * math.copysign(abs(math.sin(a)) ** .55, math.sin(a)))) for a in [KG.TAU * q / 40 for q in range(40)]], r, X.mat("gomu" + col, col, .5), True); o.parent = e; o.name = f"{n}_{j}"
    e.location = p; e.scale = (1, k, k)
    if rot is not None: e.rotation_euler = rot
    return e
def taba(n, M, sim=1.0, gomu=1.0):
    """100点棒5本の束。M＝置き方（x＝棒の向き・y＝横・z＝上）。3本の上に2本。sim＝しまり（0 ばらばら〜1）"""
    Q = ((-1, 0), (0, 0), (1, 0), (-.5, 1), (.5, 1))
    for i, (a, b) in enumerate(Q): o = sh(f"{n}{i}", 100); g = 1 + 1.2 * (1 - sim); m = M @ Matrix.Translation((.004 * (1 - sim) * (i - 2), a * TB_W * g, (b - .5) * TB_H * g)); o.matrix_world = m @ Matrix.Diagonal((.080, .080, .080, 1))
    if gomu > 0: e = wagomu(n + "g", (0, 0, 0), TB_W * 3 + .002, TB_H * 2 + .002); e.matrix_world = M @ Matrix.Translation((.017, 0, 0)) @ Matrix.Diagonal((1, 1 + 2.2 * (1 - gomu), 1 + 3.2 * (1 - gomu), 1))
def ie_taku(u, t, te=True):
    """昔の家の卓: 低い卓・山・捨て牌・ほか3人。自分の手は、喰いタンで開いてある"""
    ie(u, t, .55, 8.55); chabu(); yama_(1, 17, 17); yama_(3, 12, 12); yama_(2, 6, 6); rd = random.Random(11); Y = [c for c in [f"{x}{i}" for x in "mps" for i in range(1, 10)] + [f"z{i}" for i in range(1, 8)] for _ in range(4 - (TE_O + (PON,) * 3).count(c))]; rd.shuffle(Y)
    for r_ in range(4):
        for i in range(8): hai(f"ik{r_}_{i}", Y.pop(), seki(r_, (i % 6 - 2.5) * TWm * 1.02, -.105 - (i // 6) * TLm * 1.02, TTm / 2), (0, 0, r_ * math.pi / 2 + rd.uniform(-.05, .05)))
    if te: [hai(f"ite{i}", c, seki(0, (i - 7.4) * TWm * 1.012, -.335, TTm / 2), (0, 0, 0)) for i, c in enumerate(TE_O)]; [hai(f"ipo{i}", PON, seki(0, .172 + i * TWm * 1.012 + (.006 if i == 0 else 0), -.335 - (.004 if i == 0 else 0), TTm / 2), (0, 0, math.pi / 2 if i == 0 else 0)) for i in range(3)]
def ie_hito(t, H2=None, f2="n", nod2=.10):
    for i in (1, 2, 3):
        g = .008 * math.sin(t * 3 + i * 2); H = H2 if i == 2 and H2 else (te_(.13 + g, -.36, .03), te_(-.13 - g, -.36, .03)); maekagami(i, i, f2 if i == 2 else "n", H, fz=FZ, yoru=.08, lean=.22, nod=nod2 if i == 2 else .12, turn=.06 * math.sin(t * 1.3 + i))
SODE_IE = (.30, -1.02, .02)
def s_t_op(u):
    """向かいの人が、赤い点1つの白い棒と、輪ゴムの束を差し出す → 卓の上を、こちらへ"""
    t = u * 2.59; ie_taku(u, t); a = nami_(sg(t, .0, .50)); b = nami_(sg(t, .90, 1.75)); P = seki(0, 0, lerp_(.300, .235, a), .062).lerp(seki(0, .010, -.085, .095), b) + V3((0, 0, .035 * math.sin(math.pi * b)))
    h = lambda dx: V3((-(P.x + dx), -(P.y + .004), P.z - T0_ + .010)); back = nami_(sg(t, 1.35, 1.9)); ie_hito(t, (te_(*h(-.085)).lerp(te_(.13, -.36, .03), back), te_(*h(.085)).lerp(te_(-.13, -.36, .03), back)), "smile" if t < 1.6 else "n", .16)
    k = 1.75; tl = math.radians(lerp_(38, 48, b)); S_ = Matrix.Diagonal((k, k, k, 1)); taba("ta", Matrix.Translation(P + V3((0, -.012 * k, 0))) @ Matrix.Rotation(tl, 4, "X") @ S_); o = sh("sen1", 1000); o.matrix_world = Matrix.Translation(P + V3((0, .020 * k, .002))) @ Matrix.Rotation(tl, 4, "X") @ S_ @ Matrix.Diagonal((.080, .080, .080, 1))
    m = nami_(sg(t, 1.45, 2.3)); m > 0 and nagaude(V3((.34, -.95, .06)).lerp(V3((P.x + .100, P.y - .040, P.z - T0_ - .012)), m), SODE_IE); cam2(((.03, -.52, 1.33), (.0, .13, .90), 52), ((.02, -.56, 1.33), (.0, .0, .86), 52), nami_(sg(t, .3, 2.5)), 8)
GO = V3((0, -.262, .190))      # 目の前で束ねる場所（席0・卓の面から）
def s_t_gomu(u):
    """100点棒が5本、1本ずつならぶ → 輪ゴムが、ぱちんとしまって、束になる"""
    t = u * 3.71; ie_taku(u, t, False); ie_hito(t); C = V3((.0, -.660, 1.32)); G0 = seki(0, *GO); d = (C - G0).normalized(); R = Matrix((V3((1, 0, 0)), V3((1, 0, 0)).cross(d) * -1, d)).transposed().to_4x4(); K = 2.05; M = Matrix.Translation(G0) @ R; s_ = nami_(sg(t, 2.02, 2.22)); Q = ((-1, 0), (0, 0), (1, 0), (-.5, 1), (.5, 1))
    for i, (a, b) in enumerate(Q):      # 始めは、たてに5本ならべる（数えられる）→ しまる時に、3本と2本に重なる
        q = nami_(sg(t, .10 + .30 * i, .42 + .30 * i)); y0 = (2 - i) * TB_W * 1.30; y1 = a * TB_W; z1 = (b - .5) * TB_H; o = sh(f"go{i}", 100); o.matrix_world = M @ Matrix.Diagonal((K, K, K, 1)) @ Matrix.Translation((.26 * (1 - q) * (1 if i % 2 else -1), lerp_(y0, y1, s_), lerp_(0, z1, s_) + .02 * math.sin(math.pi * q))) @ Matrix.Rotation(1.4 * (1 - q), 4, "Z") @ Matrix.Diagonal((.080, .080, .080, 1))
    g = nami_(sg(t, 1.55, 1.98)); bu = 1 + .10 * math.exp(-9 * max(0, t - 2.22)) * math.sin(38 * max(0, t - 2.22))
    if g > 0: e = wagomu("gog", (0, 0, 0), TB_W * 3 + .002, TB_H * 2 + .002); w_ = lerp_(2.9, 1.0, s_) * bu; e.matrix_world = M @ Matrix.Diagonal((K, K, K, 1)) @ Matrix.Translation((lerp_(.20, .017, g), 0, 0)) @ Matrix.Diagonal((1, w_, lerp_(3.0, 1, s_) * bu, 1))
    p = M @ V3((.084 * K * .62, -.004, -.012)); nagaude(p - V3((0, 0, T0_)), SODE_IE); X.point(G0 + d * .16 + V3((-.10, 0, .06)), .5, "#FFE2B0", .05); cam2(((.0, -.660, 1.32), G0 + V3((0, 0, .006)), 52), ((.0, -.655, 1.315), G0 + V3((0, 0, .006)), 56), u, 9)
def nakami(u=1.0, iro=None, taba_=2):
    """箱の中身。iro(番号)＝色が付いたか（0〜1）"""
    n = 0
    for i, v, m in NAKAMI:
        for k in range(m): q = iro(n) if iro else 0.0; o = sh(f"nk{n}" + ("c" if q > .5 else ""), v, kind="iro" if q > .5 else "shiro"); o.location = slot(i, k) + V3((0, 0, .020 * math.sin(math.pi * q) ** 2)); o.rotation_euler = (0, math.pi * (nami_(q) - (q > .5)), math.pi / 2); n += 1      # 真横を向いた所で色の棒に替え、表を上にして止める（1回転のあとで向きを戻すと、点の模様が飛ぶ）
    return n
def hiza_(sx):
    """あぐらの、ひざ（ジーンズ）。丸いひざ頭から、すねが内がわへ"""
    m = X.mat("jiinzu", "#44659A", .9); K = V3((sx * .185, -.560, FZ + .098))
    for n, a, b, r0 in (("momo", (sx * .05, -1.16, FZ + .125), K, .054), ("sune", K, (-sx * .04, -.555, FZ + .080), .042)): a, b = V3(a), V3(b); d = b - a; o = X.cyl((a + b) / 2, r0, d.length, m, 32, 0); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.name = f"{n}{sx}"
    o = X.tama(K, .056, m); o.name = f"hizag{sx}"
HIZA = lambda: ([X.box((0, -.68, FZ + .022), (.50, .46, .044), X.mat("zabu", "#6A3F7A", .95), bev=.02).__setattr__("name", "zabuton")], [hiza_(sx) for sx in (-1, 1)])
def s_t_hako(u):
    """手が、卓の下へおりる → ひざの横の黒い箱へ、束と棒を入れる"""
    t = u * 2.57; ie_taku(u, t); ie_hito(t); HIZA(); bako(); nakami(); taba("tb0", Matrix.Translation(slot(3, 0) * .5 + slot(3, 1) * .5 + V3((0, 0, .004))) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Diagonal((1, .92, 1, 1)))
    q = nami_(sg(t, .10, 1.35)); D = (slot(3, 4) + slot(3, 5)) * .5 + V3((0, 0, .0035)); A = seki(0, .07, -.30, .12); p = A.lerp(D, q) + V3((.05 * math.sin(math.pi * q), 0, .05 * math.sin(math.pi * q))); f = nami_(sg(t, 1.35, 1.52)); p = p + V3((0, 0, .020 * (1 - f) * (q >= 1) + .020 * (q < 1))); taba("ta", Matrix.Translation(p) @ Matrix.Rotation(math.pi / 2 * nami_(sg(t, .3, 1.2)), 4, "Z"))
    D1 = slot(2, 4); q1 = nami_(sg(t, .16, 1.42)); f1 = nami_(sg(t, 1.48, 1.64)); o = sh("sen1", 1000); o.location = (A + V3((0, .03, 0))).lerp(D1, q1) + V3((.03 * math.sin(math.pi * q1), 0, .05 * math.sin(math.pi * q1) + .022 * (1 - f1))); o.rotation_euler = (0, 0, math.pi / 2 * nami_(sg(t, .3, 1.2)))
    r = nami_(sg(t, 1.72, 2.25)); H = (p + V3((-.012, -.030, .034))) if r <= 0 else (D + V3((-.012, -.030, .034))).lerp(V3((.42, -1.00, FZ + .30)), r); r < 1 and nagaude(H - V3((0, 0, T0_)), (.40, -1.10, .28)); X.point(kz(.30) + V3((-.10, -.05, 0)), 1.3 * q, "#FFE2B0", .10)
    c = nami_(sg(t, .15, 1.5)); cam2(((.03, -.64, 1.36), (.06, -.22, .80), 50), ((.36, -.80, FZ + .50), kz(.0) + V3((-.004, .012, 0)), 60), c, 9)
HCAM = ((.372, -.725, FZ + .285), (.385, -.582, FZ + .012), 60)
def s_t_ten8(u):
    """黒い箱から、赤い点1つの棒と、黒い点8つの棒が、1本ずつ持ち上がる"""
    t = u * 3.39; ie("", t, .55, 8.55); HIZA(); bako(); nakami(); taba("tb0", Matrix.Translation((slot(3, 0) + slot(3, 1)) * .5 + V3((0, 0, .004))) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Diagonal((1, .92, 1, 1))); C = V3(HCAM[0]); T_ = V3(HCAM[1]); d = (C - T_).normalized(); up = V3((1, 0, 0)).cross(d) * -1
    for n, (v, a, s0, y) in enumerate(((1000, .05, slot(2, 4), .034), (100, 1.55, (slot(3, 4) + slot(3, 5)) * .5, -.020))):
        q = nami_(sg(t, a, a + .38)); p = s0.lerp(T_ + d * .110 + up * y, q); o = sh(f"up{v}", v); R = Matrix((V3((1, 0, 0)), up, d)).transposed(); o.location = p; o.rotation_euler = Matrix.Rotation(math.pi / 2, 3, "Z").to_quaternion().slerp(R.to_quaternion(), q).to_euler(); o.scale = (.080 * lerp_(1, 1.12, q),) * 3; PTW[f"v{v}"] = p + up * .016
    X.point(T_ + d * .22 + V3((-.10, 0, .05)), .55, "#FFE9C8", .06); cam2(HCAM, (HCAM[0], HCAM[1], 63), u, 18)
def s_t_iro(u):
    """白い棒に、1本ずつ色が付く → 輪ゴムがはじけて、5本の束が、緑の500点棒1本に"""
    t = u * 3.19; ie("", t, .55, 8.55); HIZA(); bako(); iro = lambda n: sg(t, .25 + .085 * n, .52 + .085 * n); nakami(1, iro); B = (slot(3, 0) + slot(3, 1)) * .5 + V3((0, 0, .004)); a = 1.45; q = nami_(sg(t, a - .35, a)); C = V3(HCAM[0]); T_ = V3(HCAM[1]); d = (C - T_).normalized(); up = V3((1, 0, 0)).cross(d) * -1; R = Matrix((V3((1, 0, 0)), up, d)).transposed().to_quaternion(); R0 = Matrix.Rotation(math.pi / 2, 3, "Z").to_quaternion(); p = B.lerp(T_ + d * .085 + up * .004, q); Rm = R0.slerp(R, q).to_matrix().to_4x4(); e = sg(t, a, a + .30)
    if e <= 0: taba("tb0", Matrix.Translation(p) @ Rm)
    else:
        for i, (x, y) in enumerate(((-1, 0), (0, 0), (1, 0), (-.5, 1), (.5, 1))):      # 5本が真ん中へ集まって、1本になる
            z = nami_(sg(t, a + .16, a + .42)); g = 1 + .9 * math.sin(math.pi * sg(t, a, a + .42))
            if z < 1: o = sh(f"tb0{i}", 100); o.matrix_world = Matrix.Translation(p) @ Rm @ Matrix.Translation((0, x * TB_W * g * (1 - z), (y - .5) * TB_H * g * (1 - z))) @ Matrix.Diagonal((.080, .080, .080, 1))
        z = nami_(sg(t, a + .30, a + .50))
        if z > 0: o = sh("mido", 500, kind="iro"); o.matrix_world = Matrix.Translation(p) @ Rm @ Matrix.Rotation(math.pi * (1 - z), 4, "X") @ Matrix.Diagonal((*((.080 * 1.12 * lerp_(.8, 1, z),) * 3), 1)); X.point(p + d * .10, .5 * math.exp(-5 * max(0, t - a - .35)), "#9CFFC0", .04)
        w = t - a      # はじけた輪ゴム
        if w < .8: g = wagomu("tb0g", (0, 0, 0), TB_W * 3 + .002, TB_H * 2 + .002); g.matrix_world = Matrix.Translation(p + V3((.16 * w, .10 * w, 1.05 * w - 2.4 * w * w)) + d * .16 * w) @ Rm @ Matrix.Rotation(9 * w, 4, "Y") @ Matrix.Translation((.017, 0, 0)) @ Matrix.Diagonal((1, 1 + 1.6 * min(1, w * 8), 1 + 2.6 * min(1, w * 8), 1))
    PTW["v500"] = T_ + d * .085 + up * .022; X.point(T_ + d * .22 + V3((-.10, 0, .05)), .55, "#FFE9C8", .06); cam2((HCAM[0], HCAM[1], 63), (V3(HCAM[0]) + V3((.012, .004, .004)), HCAM[1], 60), u, 16)
BA.clear(); BA.update(op=s_t_op, gomu=s_t_gomu, hako=s_t_hako, ten8=s_t_ten8, iro=s_t_iro, zen=s_t_zen, harau=s_h_harau, top=s_h_top, nyu=s_h_nyu)
SAGE_H.update(op=.12, zen=.02, gomu=.06); [SAGE_H.pop(k) for k in ("te", "agari")]; EXPO_T = dict(op=.35, gomu=.35, hako=.40, ten8=.45, iro=.45)

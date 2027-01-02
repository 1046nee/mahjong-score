# -*- coding: utf-8 -*-
"""「世界の麻雀を、1周」の場面（hitoire.py --video sekai が読む）。部品＝sekai3d.py・地球と旗＝sekai_chikyu.py・部屋＝sekai_heya.py・服＝sekai_fuku.py
場所に着くたびに、**地球が回る → 旗が立つ → 飛びこむ → 部屋**（CHI 秒）。人の体の作りは共通のまま、髪・服・帽子だけを、その場所の人らしく変える（わざとらしい顔や動きにしない）"""
SW = yomu("sekai3d"); SW.SH = SW.SH_; SW.X3._T.update({k: v for k, v in X._T.items() if k not in SW.X3._T}); HITO, CAM = {}, {}
for _n in ("sekai_fuku.py",): exec(compile(open(os.path.join(_D, _n), encoding="utf-8").read(), _n, "exec"))
_TLF = arg("--tl", "") or os.environ.get("SEKAI_TL", "") or os.path.join(os.path.dirname(os.environ.get("PH_CACHE", "/tmp/x")), "v9", "sekai", "rt.json"); _TL = {s["key"]: s for s in json.load(open(_TLF, encoding="utf-8"))}
SEC = {k: s["t"][1] - s["t"][0] for k, s in _TL.items()}; iu = lambda k, tx: next(x[0] - _TL[k]["t"][0] for x in _TL[k]["say"] if tx in x[2])      # その言葉が始まる秒（場面の始まりから）
smooth, cl, lerp, TT_, soto, hane, hai, tatsu_h, gp = SW.smooth, SW.cl, SW.lerp, SW.T, SW.soto, SW.hane, SW.hai, SW.tatsu, SW.gp; WT, LT, AT = SW.WT, SW.LT, SW.AT; T0 = TOPM; SE, OK_ = SW.SE, SW.OK_; RZ = SW.RZ
CHI = dict(hk=1.38, tw=.92, sc=.84, vn=.84, us=1.10, cn=1.10, jp=.84)      # 地球を見せる秒
HY = {}
ISU, EX = {}, {}
def heya(k, isu=True):
    """部屋 k だけを出す（1回だけ作って、しまっておく）。isu＝いす3つも出す（人のいない、物のアップでは出さない）"""
    if k and k not in HY: HY[k] = SW.matomeru(k, SW.HEYA_F[k], MOTO)
    [vis(L, q == k) for q, L in HY.items()]
    if k and k not in ISU: ISU[k] = SW.matomeru("isu_" + k, lambda: SW.isu3(k), MOTO)
    [vis(L, q == k and isu) for q, L in ISU.items()]
    if k: a, b, c = SW.SORA[k]; SW.sora(a, b, c, False)
def miru2(A, B_, q, fs=8.0):
    """カメラ A → B_（それぞれ (見る所, 横幅 m, 見下ろす度, 右へ回る度)）"""
    t = V3(A[0]).lerp(V3(B_[0]), q); miru(t, lerp(A[1], B_[1], q), lerp(A[2], B_[2], q), lerp(A[3], B_[3], q), .035, 3.2, fs)
def te3(s, x, y, z): return Rz(s) @ V3((x, y, 0)) + V3((0, 0, T0 + z))      # 席 s から見た、手の場所
def suwa(i, look, s, face="n", R=None, L=None, lean=.16, yoru=.07, **k):
    """席 s に座らせる（いすは部屋の物）。R・L＝手の場所（te3。無ければ卓のふち）"""
    fuku(i, look); B = PEOPLE[NM[i]]["body"]; o = B.get("lean_max"); B["lean_max"] = lean; q = lambda p, sd: V3(Rz(s).inverted() @ V3(p)) if p is not None else TB(.13 * sd, -.44, T0 + .035); h = tuple(q(p, sd) - V3((0, yoru, 0)) for p, sd in ((R, 1), (L, -1)))
    try: return suwaru(i, s, face, h, back=-yoru, stool=False, ashi=True, **k)
    finally: B.pop("lean_max") if o is None else B.__setitem__("lean_max", o)
def tatsu_i(i, look, x, y, face, H, th=FR, **k): fuku(i, look, True); tatsu(i, x, y, face, H, th, **k)
NIN = dict(hk=((1, "hk1", 1), (2, "hk2", 2), (3, "hk3", 3)), tw=((1, "tw1", 1), (0, "tw2", 2), (3, "tw3", 3)), sc=((1, "sc1", 1), (2, "sc2", 2), (3, "sc3", 3)), vn=((1, "vn1", 1), (5, "vn2", 2), (2, "vn3", 3)), us=((1, "us1", 1), (5, "us2", 2), (7, "us3", 3)), cn=((1, "cn1", 1), (2, "cn2", 2), (3, "cn3", 3)), jp=((1, "jp1", 1), (2, "jp2", 2), (3, "jp3", 3)))      # 場所ごとの3人（体の番号, 服, 席）。手前の席は、見ている人の席
def sannin(k, t, F=("smile", "smile", "n"), H={}, nod=.06, **kw):
    for j, (i, lk, s) in enumerate(NIN[k]): r = .010 * math.sin(t * 4 + j * 2); a = H.get(s, (te3(s, .12, -.40 + r, .035), te3(s, -.12, -.40 - r, .035))); suwa(i, lk, s, F[j], *a, nod=nod + .02 * math.sin(t * 2.6 + j * 1.9), turn=(.10, 0, -.10)[j] + .08 * math.sin(t * 1.9 + j * 2.2), **kw)
# ================= 地球 =================
exec(compile(open(os.path.join(_D, "tori_tobu.py"), encoding="utf-8").read(), "tori_tobu.py", "exec"))      # 一索の鳥の動きの決まりと道具
HKT = .46      # 香港へ飛ぶ前に、一索の牌から鳥が飛び出す秒
def tori_g(t, x, y, g, mk, haba=.30, d=.55, pitch=0.0):
    """地球の上を旅する鳥。g＝滑空の割合（0＝その場でパタパタ・1＝羽を広げて進む）・mk＝東へ +1・西へ -1"""
    p = 1 - g; s = math.sin(t * math.tau * HZ); gtori(x, y + .0055 * p * math.sin(t * math.tau * HZ + 2.4), d, t, haba, yaw=mk * lerp(48, 76, g), pitch=pitch, roll=-.28 * g * mk, flap=lerp(-.06 + .03 * math.sin(t * 5), .05, p) + .78 * p * s, tome=p, li=5)
def chizu(k, t):
    """前の場所 → k。一索の鳥が飛び、地球が回り、旗が立って、そこへ飛びこむ（香港の前だけ、牌から鳥が飛び出す）"""
    heya(None); SW.hosizora(); t0 = t; J = SW.JUN; n = J.index(k); mae = "jp" if n == 0 else J[n - 1]; D = CHI[k] - (HKT if k == "hk" else 0); t = max(0.0, t - HKT) if k == "hk" else t; tooi = k in ("us", "cn"); d0, d1 = (3.35, 3.05) if tooi else {"hk": (2.55, 1.95), "tw": (1.72, 1.78), "sc": (1.95, 1.75), "vn": (1.80, 1.85), "jp": (2.15, 1.85)}[k]; q = smooth(t / (D * .58)); z = smooth((t - D * .66) / (D * .34)); lo1, la1 = SW.BASHO[k]
    SW.chikyu(); P, P3, mk = SW.michi_(mae, k, cl(t / (D * .52)), .30 if tooi else .10); lo, la = P(q); SW.gtaiyo(lo, la); me = lerp(0, 2.5, q) if not tooi else 0; SW.gcam(lo, lerp(la, la1, q), lerp(lerp(d0, d1, q), 1.16, z ** 1.5), lerp({"tw": 26, "vn": 8}.get(k, 16), 15, q), 50, me + 3 * q * (1 - z * .6), {"hk": -8, "tw": 6, "sc": 4, "vn": -5, "us": -14, "cn": -12, "jp": 5}[k] * (1 - q) + (-3 if k in ("sc", "vn") else 3) * q * (1 - .55 * z) * (2 if tooi and z < .5 else 1 if not tooi else 2 - 2 * (z - .5)))
    for j in J[:n]: SW.hata_g(j, .085 if not tooi else lerp(.15, .07, z), 1, t)
    g = cl((t - D * .44) / .20); g > 0 and SW.hata_g(k, (.20 if not tooi else lerp(.40, .17, z)) * max(.05, hane(t, D * .44, .20)), soto(t, D * .50, .28), t, ue=.10 * (1 - g) ** 2); utsusu_(k)
    # 鳥: 道の先の、少し上。旗のなびかない側で止まり、飛びこむ時に、上へぬける
    qb = smooth(t / (D * .50)); bpy.context.view_layer.update(); v = _wc(sc, cam, P3(qb)); kw = 1 if k in ("sc", "vn") else -1; e = smooth((t - D * .62) / (D * .36)); x = lerp(v.x, .5 + kw * .26, smooth(qb * 1.1 - .1)) + kw * .16 * e; y = lerp(1 - v.y, .47, .6) - .05 * qb - .62 * e * e; gl = smooth(t / (D * .16)) * (1 - smooth((t - D * .46) / (D * .10)))
    if k != "hk": x = lerp(.5 - mk * .22, x, smooth(t / (D * .22))); return tori_g(t0, x, y, gl, mk, .30, pitch=.20 * e)
    f = smooth((t0 - .10) / (HKT - .12)); kd = 1 - smooth((t0 - HKT + .04) / .16); c, w, R = gamen(.5, .46, .60); x = lerp(.5, x, smooth(t / (D * .22)))
    if kd > .02: o = SW.tile("s1" if t0 < .10 else "z5", c - R.col[2] * .05, (0, 0, 0), .36 * w / WT * SW.SM * kd); o.rotation_euler = (R.to_3x3() @ Matrix.Rotation(.12 * math.sin(t0 * 9), 3, "Z")).to_euler(); o.name = "deru"
    if t0 >= .10: gtori(x, lerp(.46, y if t > 0 else .44, smooth(t / .2)), lerp(.56, .50, f), t0, lerp(.17, .34, f) if t <= 0 else lerp(.34, .30, smooth(t / .3)), yaw=lerp(0, -60, f) if t <= 0 else -lerp(60, 76, gl), pitch=.20 * e, roll=.28 * gl, tobi=f, flap=lerp(-.05, .05 + .78 * math.sin(t0 * math.tau * HZ), (1 - gl) * f), tome=1 - gl, li=5)
def utsusu_(k):
    """地球のカメラ（1＝地球の半径）を、そのまま写す"""
    c = sc.camera; d = c.data; cam.matrix_world = c.matrix_basis.copy(); cam_data.lens = d.lens * .84; cam_data.sensor_width = 36; cam_data.sensor_fit = "HORIZONTAL"; cam_data.shift_x = 0; cam_data.shift_y = .02; cam_data.dof.use_dof = False; cam_data.clip_start = .01; cam_data.clip_end = 80; sc.camera = cam
def chijou(t, mawaru=0.0, ashi=True, r=.47, naka=True):
    """地球のてっぺんに置いた、緑の丸い卓（始めと、終わりの前）"""
    heya(None); SW.hosizora(); K = 7.0; E, N, U = SW.waku3(122 + mawaru, 27); R = Matrix((E, N, U)); SW.chikyu((0, 0, -K * 1.008), K, R.to_euler()); SW.C((0, 0, T0 - .030), r + .035, .05, "#6A3A1E", bev=.01, seg=96, co=.4); SW.C((0, 0, T0 - .002), r, .008, SW.FELT, seg=96, r=.95); SW.W((0, 0, T0), r + .018, "#D9A24A", .012, n=90, me=.6, r=.3); SW.C((0, 0, T0 / 2 - .04), .06, T0, "#6A3A1E", co=.4); SW.C((0, 0, .02), .24, .04, "#6A3A1E", bev=.01, co=.4)
    X.light((-1.7, -2.3, 2.9), (0, .1, .8), 72, "#FFF0D0", 1.5); X.light((2.1, -1.5, 2.2), (0, .1, .9), 30, "#B8D4FF", 1.3); X.light((0, 2.2, 2.6), (0, 0, .9), 46, "#9CC8FF", 1.4)
FD, TOUF = [], []      # この場面の名札 [(字, 世界の場所, 大きさ, 色, 濃さ, ずらし)]・塔の字
def fd(tx, p, z=46, c="d", a=1.0, dy=0): a > .03 and FD.append((tx, V3(p), z, c, a, dy))
_heads = heads_
def heads_():
    o = _heads(); f = lambda p: (lambda v: (round(v.x, 4), round(1 - v.y, 4)))(_wc(sc, cam, V3(p)))
    if FD: o["_fd"] = [[tx, *f(p), z, c, round(a, 2), dy] for tx, p, z, c, a, dy in FD]
    if TOUF: o["_tou"] = [[na, n, f(p0)[0], f(p0)[1], f(p1)[1], round(a, 2)] for na, n, p0, p1, a in TOUF]
    return o
def M4(p, k=0.0): m = Matrix.Rotation(k, 4, "Z"); m.translation = V3(p); return m
# ---- 1 つかみ ----
KAWARI = (("hk", "z7", 0.0), ("tw", "vf0", .66), ("vn", "vf8", 1.28), ("us", "uj0", 1.90)); KNA = dict(hk="香港 37mm", tw="台湾の花牌", vn="ベトナムの皇帝牌", us="アメリカのジョーカー"); OPC = 2.56      # 始めに、その場所らしい牌を出す（大きさ・花牌・皇帝・ジョーカー。2027-01-02 ユーザーの指定）
def s_op(u):
    """日本の牌のとなりで、もう1枚が入れかわる → 宇宙へ引くと、7か所に旗が立つ"""
    t = u * SEC["op"]
    if t < OPC:
        chijou(t); k, c, a = [q for q in KAWARI if t >= q[2]][-1]; b = t - a + (.10 if a == 0 else 0); z = .055 * max(0, 1 - b / .13) ** 1.2; kk = OK_[k]; nb = 1 + .07 * math.exp(-9 * max(0, b - .13)) * math.sin(34 * max(0, b - .13)); o = tatsu_h("kawari", SW.etile(c, SE[k]) if c[1] in "fj" else SW.back(c, SE[k]), .034, 0, kk, T0 + .003 + z, -.14); o.scale = (kk * SM, kk * SM * nb, kk * SM); h = .010 * 4 * (lambda v: v * (1 - v))(cl((b - .12) / .24)); tatsu_h("nihon", "z7", -.032, 0, 1.0, T0 + .003 + h, .14, .10 * math.sin(40 * max(0, b - .12)) * math.exp(-10 * max(0, b - .12)))
        SW.hata("jp", M4((-.064, .052, T0 + .003)), .052, 1, t, "fjp", 1.15); SW.hata(SW.HATA[k], M4((.006, .060, T0 + .003)), .052, soto(b, .02, .25), t, "fka", 1.10); SW.hahen((.034, 0, T0 + .004), b - .13, 40, int(a * 9) + 1, .05, .0011) if False else None
        r = math.exp(-7 * b); fd("日本 26mm" if k == "hk" else "日本", (-.034, -.012, T0), 46, "d", 1, 46); fd(KNA[k], (.034 if k in ("hk", "tw") else .026, -.012, T0), 46, "k", cl((b - .05) / .1), 46); w_ = .136 + .022 * r; miru2(((0, .0, T0 + .041), w_, 8, -9 + 6 * t), ((0, .0, T0 + .041), w_, 8, -9 + 6 * t), 0, 6.0); return
    s = t - OPC; heya(None); SW.hosizora(); SW.chikyu(); q = smooth((s - 1.02) / .62); lo = lerp(119, 232, q); la = lerp(27, 33, q); SW.gtaiyo(lo, la); SW.gcam(lo, la, lerp(lerp(1.75, 2.02, soto(s, 0, .9)), 2.75, q), lerp(9, 12, q), 50, 3)
    for j, kk in enumerate(("vn", "hk", "tw", "sc", "cn", "jp", "us")): a = .05 + .15 * j if j < 6 else 1.42; g = cl((s - a) / .18); g > 0 and SW.hata_g(kk, (.125 if j < 6 else .40) * max(.05, hane(s, a, .22)), soto(s, a + .05, .22), t, ue=.10 * (1 - g) ** 2)
    utsusu_("op")
# ---- 2 香港 ----
HKC = 1.98
def s_hk(u):
    t = u * SEC["hk"]
    if t < CHI["hk"]: return chizu("hk", t)
    heya("hk", t < HKC); SW.taxi((lerp(-3.4, 2.6, (t - .9) / 3.2), 3.25, .955), .86, 0)
    if t < HKC:
        sannin("hk", t, ("smile", "joy", "smile")); [SW.yama(s, 13, OK_["hk"], SE["hk"], -.272) for s in range(4)]; q = soto(t, CHI["hk"], HKC - CHI["hk"]); miru2(((0, .30, 1.52), 2.25, 5, -8), ((0, .25, 1.40), 1.72, 8, 2), q, 11); return
    b = t - HKC; k = OK_["hk"]; w = SW.M("#FBF2D6", .5); d = SW.M("#3A2A20", .6); mm = LT / 26; hk1 = iu("hk", "約1.4倍"); SW.box((0, .030, T0 + .003 + 23.5 * mm), (.150, .003, 47 * mm), w, bev=.001)      # うしろに立てた物差し（1目もり＝1mm）
    [SW.box((s * .0745 - s * l / 2, .0282, T0 + .003 + i * mm), (l, .0006, .0007), d, bev=0) for i in range(1, 47) for s in (-1, 1) for l in ((.0125 if i % 10 == 0 else .009 if i % 5 == 0 else .005),)]
    for x, n, c, a in ((-.032, 26, "#F08A1C", .15), (.030, 37, "#1F9A5E", .35)): g = soto(b, a, .3); g > .02 and setattr(SW.box((x, .0275, T0 + .003 + n * mm), (.062 * g, .0012, .0016), SW.M(c, .5, 1.0), bev=0), "name", f"sen{n}")
    tatsu_h("jp", "z7", -.032, 0, 1.0, T0 + .003 + .004 * abs(math.sin(b * 9)) * TT_(b, .25, .2) * (1 - TT_(b, 1.0, .2)), .06); tatsu_h("hk", SW.back("z7", SE["hk"]), .030, 0, k, T0 + .003, -.06); fd("日本 26mm", (-.032, -.010, T0), 48, "d", soto(b, .15, .25), 44); fd("香港 37mm", (.030, -.014, T0), 48, "k", soto(b, .35, .25), 44); q = smooth(b / 2.0); miru2(((0, .004, T0 + .024), .172, 6, -8), ((0, .004, T0 + .024), .146, 4, 5), q, 5)
# ---- 3 まん中へ、ぽいっ ----
_PI = {}
def yama_bara(n, k, R, seed, cs):
    """ばらばらに積もった牌の置き場所（重なれば、上に乗る。つきぬけない）[(牌, x, y, z, 向き)]"""
    rd = random.Random(seed); P = []; w, l, h = WT * k, LT * k, AT * k; kado = lambda x, y, a: [(x + math.cos(a) * i * w / 2 - math.sin(a) * j * l / 2, y + math.sin(a) * i * w / 2 + math.cos(a) * j * l / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def kasanaru(A, B, a, b):
        for t in (a, a + math.pi / 2, b, b + math.pi / 2):
            c, s = math.cos(t), math.sin(t); p, q = [x * c + y * s for x, y in A], [x * c + y * s for x, y in B]
            if max(p) < min(q) + .0006 or max(q) < min(p) + .0006: return False
        return True
    for i in range(n):
        c, B = rd.choice(cs), None
        for _ in range(9): r, a, y_ = rd.random(), rd.uniform(0, math.tau), rd.uniform(0, math.tau); r = R * r ** .6; x, y = r * math.cos(a), r * math.sin(a); K_ = kado(x, y, y_); z = max([q[3] + h for q in P if kasanaru(K_, q[5], y_, q[4])] + [0.0]); v = z + .12 * r; B = (v, c, x, y, z, y_, K_) if B is None or v < B[0] else B
        P.append(B[1:])
    return [(c, x, y, T0 + .0015 + z + h / 2, a) for c, x, y, z, a, _ in P]
def nageru(n, c, a, b, yaw, t, d, k, h=.10):
    """a から b へ、くるっと1回まわって落ちる牌"""
    q = cl(t / d); p = V3(a).lerp(V3(b), q); p.z += 4 * h * q * (1 - q); o = hai(n, c, p, (0, 0, 0), k); o.rotation_euler = (Matrix.Rotation(yaw + 1.2 * (1 - q), 3, "Z") @ Matrix.Rotation(math.tau * (1 - q), 3, "X")).to_euler()
def nage_te(s, t, T_, x=.10):
    """牌を投げる手。T_＝手を放す秒の並び"""
    v = max([0.0] + [math.exp(-((t - a) / .075) ** 2) for a in T_]); w = max([0.0] + [math.exp(-((t - a + .17) / .09) ** 2) for a in T_]); return te3(s, x, -.40 + .09 * v - .03 * w, .045 + .09 * w + .05 * v)
def sute_ba(k, t, n, n0, dt, seed, R=.17, S_=(1, 2, 3), t0=.1, cs=None, d=.30):
    """まん中へ、つぎつぎに捨てる。返すのは、席ごとの手を放す秒"""
    kk = OK_[k]; L = _PI.setdefault((k, n, seed), yama_bara(n, kk, R, seed, cs or SW.C34)); W_ = {s: [] for s in S_}
    for i, (c, x, y, z, a) in enumerate(L):
        if i < n0: hai(f"b{i}", SW.back(c, SE[k]), (x, y, z), (0, 0, a), kk); continue
        s = S_[(i - n0) % len(S_)]; ta = t0 + (i - n0) * dt; W_[s].append(ta); t > ta and nageru(f"b{i}", SW.back(c, SE[k]), te3(s, .10, -.33, .10), (x, y, z), a, t - ta, d, kk)
    return W_
def s_hk2(u):
    t = u * SEC["hk2"]; heya("hk"); W_ = sute_ba("hk", t, 34, 14, .155, 7); SW.taxi((lerp(2.9, -2.9, t / 2.4), 3.0, .955), .86, math.pi); [SW.te_hai(s, ["z5"] * 9, OK_["hk"], SE["hk"], -.345) for s in (1, 2, 3)]
    sannin("hk", t, ("smile", "joy", "smile"), {s: (nage_te(s, t, W_[s]), te3(s, -.14, -.42, .035)) for s in (1, 2, 3)}, .12, lean=.30, yoru=.12); q = smooth((t - .5) / 1.2); miru2(((0, -.03, T0 + .03), .40, 54, -14), ((0, .12, .96), 1.22, 36, 5), q, 9)
# ---- 4 台湾 ----
C16 = ("m1", "m2", "m3", "m6", "m7", "m8", "p2", "p3", "p4", "s5", "s6", "s7", "z6", "z6", "z7", "z7"); TWC = 1.50
def s_tw(u):
    t = u * SEC["tw"]
    if t < CHI["tw"]: return chizu("tw", t)
    heya("tw", t < TWC); k = OK_["tw"]; t < TWC and sannin("tw", t, ("smile", "joy", "smile")); [SW.yama(s, 13, k, SE["tw"], -.272) for s in (1, 2, 3)] if t < TWC else 0
    if t < TWC: miru2(((0, .30, 1.52), 2.25, 5, 8), ((0, .25, 1.40), 1.72, 8, -2), soto(t, CHI["tw"], TWC - CHI["tw"]), 11); return
    b = t - TWC; a3 = iu("tw", "3枚多い") - TWC; w = WT * k * 1.015
    for i, c in enumerate(C16):
        x = (i - 7.5) * w; g = TT_(b, .02 + .045 * i, .14); up = .016 * TT_(b, a3 - .05 + .07 * (i - 13), .16) if i > 12 else 0; g > 0 and tatsu_h(f"te{i}", SW.back(c, SE["tw"]), x + (.010 * TT_(b, a3 - .1, .2) if i > 12 else 0), -.12, k, T0 + .0015 + up + .05 * (1 - g) ** 2, 0, 0, .14)
    n_ = iu("tw", "日本より") - TWC; fd("日本は13枚", (-1.5 * w, -.13, T0), 50, "d", soto(b, n_, .2) * (1 - TT_(b, a3 - .22, .15)), 50); fd("＋3枚", (6 * w + .010, -.12, T0 + .052), 58, "k", soto(b, a3, .2), -104); q = smooth((b - a3 + .25) / .45); miru2(((0, -.12, T0 + .040), .665, 15, -5 + 5 * b), ((.160, -.12, T0 + .036), .38, 13, -3 + 4 * b), q, 7)
def s_tw2(u):
    """物差しで、ガタガタの列を、一度に押す"""
    t = u * SEC["tw2"]; heya("tw"); vis(ISU["tw"], False); SW.isu_(2, lambda: SW.ISU_F["tw"](2)); k = OK_["tw"]; T1 = iu("tw2", "ぴしっと") + .05; q = cl((t - .40) / (T1 - .15)); q = q * q * (3 - 2 * q); n = 17; h = LT * k / 2; r = lerp(-.335, -.190, q); rd = random.Random(12)      # r＝物差しの前の面
    for i in range(n): d, a = rd.uniform(-.262, -.214), rd.uniform(-.20, .20); y = max(d, r + h); e = cl((y - d) / .014); p = RZ(2) @ V3(((i - (n - 1) / 2) * WT * k * 1.035, y, 0)); hai(f"ym{i}", SW.back("z5", SE["tw"]), (p.x, p.y, T0 + .0015 + AT * k / 2), (math.pi, 0, a * (1 - TT_(t, T1 - .1, .25)) * (1 - e)), k)
    xm = .45 * (1 - soto(t, 0, .32)); p = RZ(2) @ V3((xm, r - .007, 0)); SW.mono((p.x, p.y, T0 + .021), 0, .70, h=.036); H = {2: (te3(2, .20 + xm * .3, r - .040, .046), te3(2, -.20 + xm * .3, r - .040, .046))}; i_, lk, _ = NIN["tw"][1]; suwa(i_, lk, 2, "n" if t < T1 + .25 else "joy", *H[2], lean=.30, yoru=.13, nod=.10)
    z = smooth((t - T1 + .2) / .5); miru2(((0, .25, .90), .92, 40, -14 + 5 * t), ((0, .26, .93), .84, 32, -2 + 4 * t), z, 7)
# ---- 5 四川 ----
SCC = 1.40
def kago(p, k=1.0):
    """竹のかご"""
    p = V3(p); [SW.W(p + V3((0, 0, .004 + .0075 * i)), (.050 + .0022 * i) * k, ("#D9AE58", "#B98A3A")[i % 2], .0042, n=36) for i in range(11)]; SW.C(p + V3((0, 0, .003)), .050 * k, .004, "#B98A3A"); SW.W(p + V3((0, 0, .086)), .074 * k, "#8C6424", .006, n=40)
def s_sc(u):
    t = u * SEC["sc"]
    if t < CHI["sc"]: return chizu("sc", t)
    heya("sc", t < SCC); k = OK_["sc"]; SW.panda((-.78, 2.55, .42) if t < SCC else (-.42, 3.3, .46), 1.25, .25, t); SW.C((-.78 if t < SCC else -.42, 2.55 if t < SCC else 3.3, .21), .42, .42, "#9A9A88")
    if t < SCC: sannin("sc", t, ("smile", "joy", "smile")); [SW.yama(s, 13, k, SE["sc"], -.272) for s in range(4)]; miru2(((0, .30, 1.52), 2.25, 5, -8), ((0, .25, 1.40), 1.72, 8, 2), soto(t, CHI["sc"], SCC - CHI["sc"]), 11); return
    b = t - SCC; kago((.170, .03, T0 + .002)); w = WT * k * 1.12; a0 = .42
    for i in range(7):      # 東南西北白發中が、右から順に、かごへ飛びこむ
        j = 6 - i; c = f"z{j + 1}"; x = -.225 + w * j + WT * k / 2; v = cl((b - a0 - .105 * i) / .34)
        if v >= 1: continue
        if v <= 0: tatsu_h(f"ji{j}", SW.back(c, SE["sc"]), x, 0, k, T0 + .002, 0, 0, .08); continue
        p = V3((x, 0, T0 + LT * k / 2)).lerp(V3((.170, .03, T0 + .045)), v) + V3((0, 0, .46 * v * (1 - v) + .0)); o = hai(f"ji{j}", SW.back(c, SE["sc"]), p, (0, 0, 0), k * (1 - .25 * v)); o.rotation_euler = (Matrix.Rotation(math.pi * .5 * v, 3, "Y") @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler()
    q = smooth(b / 1.3); miru2(((.0, 0, T0 + .050), .50, 13, -6), ((.0, 0, T0 + .050), .455, 14, 3), q, 6)
TE14 = ("m2", "m3", "m4", "m6", "m7", "m8", "s3", "s4", "s5", "s7", "s8", "s9", "s6", "s6"); SC2 = .92
def s_sc2(u):
    """奥の人がアガる → お茶。残りの3人は、捨てつづける"""
    t = u * SEC["sc2"]; heya("sc"); k = OK_["sc"]; SW.panda((-.78, 2.55, .42), 1.25, .25, t); SW.C((-.78, 2.55, .21), .42, .42, "#9A9A88"); ag = TT_(t, .22, .22); ocha = TT_(t, SC2 + .05, .35); W_ = sute_ba("sc", t, 30, 14, .17, 21, .15, (1, 3, 0), SC2 + .05, SW.C34[:27]); w = WT * k * 1.015
    for i, c in enumerate(TE14):
        p = RZ(2) @ V3(((i - 6.5) * w, -.345 + .5 * LT * k * ag, 0)); th = math.pi / 2 * (1 - ag); o = hai(f"ag{i}", SW.back(c, SE["sc"]), (p.x, p.y, T0 + .0015 + lerp(AT, LT, math.sin(th)) * k / 2), (0, 0, 0), k); o.rotation_euler = (RZ(2) @ Matrix.Rotation(th, 3, "X")).to_euler()
    [SW.te_hai(s, ["z5"] * 11, k, SE["sc"], -.345) for s in (1, 3)]; g = .02 * math.sin(t * 11); up = TT_(t, .26, .2) * (1 - ocha); a0 = te3(2, .12, -.42, .035); R_ = a0.lerp(Rz(2) @ V3((.27 + g, -.66, 1.36)), up).lerp(Rz(2) @ V3((.075, -.50, 1.06)), ocha); L_ = te3(2, -.12, -.42, .035).lerp(Rz(2) @ V3((-.27 - g, -.66, 1.36)), up).lerp(Rz(2) @ V3((-.075, -.50, 1.06)), ocha)
    H = {s: (nage_te(s, t, W_[s]), te3(s, -.14, -.42, .035)) for s in (1, 3)}; H[2] = (R_, L_); sannin("sc", t, ("n" if t > SC2 else "wow", "joy", "n" if t > SC2 else "wow"), H, .08)
    if ocha > .5: h = RT(2).matrix_basis @ ((HAND(2, "R") + HAND(2, "L")) / 2); SW.chawan(h + V3((0, 0, .0)), 1.15, .0)
    if t < SC2: miru2(((0, .42, 1.10), 1.02, 16, 9), ((0, .42, 1.13), .94, 13, 3), smooth(t / SC2), 7)
    else: miru2(((0, .14, 1.03), 1.34, 36, -9), ((0, .18, 1.06), 1.46, 31, 4), smooth((t - SC2) / 1.6), 9)
# ---- 6 ベトナム ----
VNC = 1.50; JK = ("何でも", "筒子", "索子", "萬子", "数牌", "風牌", "三元牌", "花牌")      # 8枚のジョーカーが、代わりになれる牌（絵は 總 筒 索 萬／合 喜 元 花）
def s_vn(u):
    t = u * SEC["vn"]
    if t < CHI["vn"]: return chizu("vn", t)
    heya("vn", t < VNC); k = OK_["vn"]
    if t < VNC: sannin("vn", t, ("smile", "joy", "smile")); [SW.yama(s, 13, k, SE["vn"], -.272) for s in range(4)]; miru2(((0, .30, 1.52), 2.25, 5, 8), ((0, .25, 1.40), 1.72, 8, -2), soto(t, CHI["vn"], VNC - CHI["vn"]), 11); return
    b = t - VNC; w, h = WT * k * 1.03, LT * k * 1.03; cs = [c for c in SW.C34 for _ in range(4)]
    for i in range(160):      # 16列 × 10段。奥から手前へ、波のように落ちる（136枚・花16枚・ジョーカー8枚）
        r, q = divmod(i, 16); g = cl((b - .05 - .075 * r - .012 * q) / .20)
        if g <= 0: continue
        p = V3(((q - 7.5) * w, (4.5 - r) * h, T0 + .0015 + AT * k / 2 + .10 * (1 - g) ** 2)); hai(f"v{i}", SW.back(cs[i], SE["vn"]) if i < 136 else SW.etile(f"vf{i - 136}", SE["vn"]) if i < 152 else SW.etile(f"vj{i - 152}", SE["vn"]), p, (0, 0, 0), k)
    a_ = iu("vn", "160枚") - VNC; fd("136＋花16＋ジョーカー8", (0, .24, T0), 46, "d", soto(b, a_, .2), -64); q = smooth(b / 2.4); miru2(((0, .0, T0), .62, 48, -12), ((0, -.07, T0), .78, 60, 3), q, 9)
VN3 = iu("vn3", "筒は") - .10; VN4 = iu("vn3", "總は") - .10; YOMI = ("そう", "とう", "さく", "まん", "ごう", "き", "げん", "か")      # 8枚の字の読み（はじめは読みを、「なれる牌が」から、なれる牌を出す）
def kohi(p):
    """しずくを落とす、金物のふたが乗ったコーヒー"""
    p = V3(p); g = SW.M("#D8DEE0", .2, me=.9); SW.C(p + V3((0, 0, .003)), .046, .005, "#F4EBD8", co=.5); SW.C(p + V3((0, 0, .034)), .025, .058, "#3A1E10", r2=.030, r=.1, co=.8); SW.C(p + V3((0, 0, .066)), .040, .005, g); SW.C(p + V3((0, 0, .084)), .026, .034, g); SW.C(p + V3((0, 0, .103)), .028, .005, g); SW.S(p + V3((0, 0, .109)), .0055, g)
def okashi(p, c="#F08AA0", n=7, seed=0):
    """クッキーの皿"""
    p = V3(p); SW.C(p + V3((0, 0, .004)), .062, .006, c, r2=.074, co=.6)
    for i in range(n): a = math.tau * i / (n - 1) + seed; q = p + V3(((math.cos(a) * .0425, math.sin(a) * .0425, .0125) if i else (0, 0, .0125))); SW.C(q, .020, .008, "#D69A52", bev=.003, seg=20); [SW.S(q + V3((math.cos(b + i) * .010, math.sin(b + i) * .010, .0045)), .0030, "#4A2412") for b in (0, 2, 4)]
def s_vn2(u):
    """花牌16枚"""
    t = u * SEC["vn2"]; heya("vn", False); k = OK_["vn"]; kohi((.098, .150, T0 + .002)); a = iu("vn2", "皇帝") - .05
    for i in range(16): r, q = divmod(i, 4); g = cl((t - .03 - .035 * i) / .22); p = V3(((q - 1.5) * WT * k * 1.16, (1.5 - r) * LT * k * 1.10, T0 + .0015 + AT * k / 2 + .05 * (1 - g) ** 2 + (.012 * math.sin(math.pi * cl((t - a - .06 * (i - 8)) / .28)) if i >= 8 else 0))); g > 0 and hai(f"f{i}", SW.etile(f"vf{i}", SE["vn"]), p, (0, math.pi * (1 - smooth(g)), 0), k)
    q = smooth((t - a + .15) / .5); miru2(((0, .022, T0 + .01), .262, 56, -9), ((0, .000, T0 + .01), .240, 62, 2), q, 7)
JKN = ("何でも", "筒子だけ", "索子だけ", "萬子だけ", "数牌だけ", "風牌だけ", "三元牌だけ", "花牌だけ")
def s_vn3(u):
    """ジョーカー8枚と、なれる牌 → 「筒」: 四筒と六筒の間は〇・四萬と六萬の間は× → 「總」: どちらも〇"""
    t = u * SEC["vn3"]; heya("vn", False); k = OK_["vn"]
    if t < VN3:
        kohi((.098, .150, T0 + .002)); a = iu("vn3", "なれる牌") - .05
        for i, n in enumerate(JKN):
            r, q = divmod(i, 4); g = cl((t - .02 - .04 * i) / .22); x, y = (q - 1.5) * WT * k * 1.26, (.5 - r) * LT * k * 1.62 + .004
            if g > 0: hai(f"j{i}", SW.etile(f"vj{i}", SE["vn"]), V3((x, y, T0 + .0015 + AT * k / 2 + .06 * (1 - g) ** 2 + .010 * math.sin(math.pi * cl((t - a - .09 * i) / .25)))), (0, math.pi * (1 - smooth(g)), 0), k)
            fd(YOMI[i] if t < a + .09 * i else n, (x, y - LT * k / 2, T0 + .004), 36, "k" if t < a + .09 * i else "d", 1 if t >= a + .09 * i else cl((g - .5) * 2), 32)
        miru2(((0, -.006, T0 + .01), .230, 62, 5), ((0, -.006, T0 + .01), .208, 66, -3), smooth(t / 2.4), 8); return
    z = t >= VN4; b = t - (VN4 if z else VN3); w = WT * k * 1.05; kohi((.0, .33, T0 + .002))
    for g_, (x0, (c1, c2)) in enumerate(((-.0625, ("p4", "p6")), (.0625, ("m4", "m6")))):
        ok = z or g_ == 0; t0 = .05 + .36 * g_; d_ = .035 * (1 - TT_(b, t0, .22)); f = 0 if ok else TT_(b, t0 + .46, .26); hp = .010 * math.sin(math.pi * cl((b - t0 - .34) / .3)) if ok else 0
        for s_, c in ((-1, c1), (1, c2)): tatsu_h(f"v{g_}{s_}", SW.back(c, SE["vn"]), x0 + s_ * w, 0, k, T0 + .002 + hp, 0, 0, .10)
        tatsu_h(f"vx{g_}", SW.etile("vj0" if z else "vj1", SE["vn"]), x0, -.030 * f, k, T0 + .002 + d_ + hp, 0, 0, .10 + 1.35 * f); fd("〇" if ok else "×", (x0, 0, T0), 60, "〇" if ok else "×", soto(b, t0 + .34, .2), 62)
    miru2(((0, .0, T0 + .024), .292, 17, -6 if not z else 6), ((0, .0, T0 + .024), .268, 15, 3 if not z else -3), smooth(b / 2.0), 7)
# ---- 7 アメリカ ----
USC, USC2 = 1.66, 2.62
def jk8(i, p, k, rot=(0, 0, 0)): return hai(f"uj{i}", SW.etile(f"uj{i // 4}", SE["us"]), p, rot, k)
def s_us(u):
    t = u * SEC["us"]
    if t < CHI["us"]: return chizu("us", t)
    heya("us", t < USC); k = OK_["us"]; [SW.rakku(s, ("#F7D24A", "#3FA99B", "#F08A5A", "#E58CA6")[s]) for s in (1, 2, 3)] if t < USC else 0
    if t < USC: sannin("us", t, ("smile", "joy", "smile")); [SW.te_rakku(s, ["z5"] * 13, k, SE["us"]) for s in (1, 2, 3)]; miru2(((0, .30, 1.52), 2.25, 5, -8), ((0, .25, 1.40), 1.72, 8, 2), soto(t, CHI["us"], USC - CHI["us"]), 11); return
    if t < USC2:
        b = t - USC; okashi((.085, .165, T0 + .002)); okashi((-.098, -.168, T0 + .002), "#8ED8C4", 6, 2)
        for i in range(8): r, q = divmod(i, 4); g = cl((b - .02 - .045 * i) / .2); o = jk8(i, V3(((q - 1.5) * WT * k * 1.25, (.5 - r) * LT * k * 1.25, T0 + .0015 + AT * k / 2 + .05 * (1 - g) ** 2)), k) if g > 0 else None; o is not None and setattr(o, "rotation_euler", (0, math.pi * (1 - smooth(g)), 0))
        miru2(((0, 0, T0 + .01), .26, 54, 8), ((0, 0, T0 + .01), .22, 58, -2), smooth(b / .9), 8); return
    b = t - USC2; w = WT * k * 1.04; okashi((.0, .30, T0 + .002)); a = iu("us", "3枚以上") - USC2
    for j, c in enumerate(("s5", "s5", None)): x = -.056 + (j - 1) * w; z = .035 * (1 - TT_(b, .06, .22)) if c is None else 0; o = tatsu_h(f"g3{j}", SW.back(c, SE["us"]) if c else SW.etile("uj0", SE["us"]), x, 0, k, T0 + .002 + z + .010 * math.sin(math.pi * cl((b - a - .1) / .3)), 0, 0, .10)
    for j, c in enumerate(("m2", None)): x = .056 + (j - .5) * w; z = .035 * (1 - TT_(b, .18, .22)) if c is None else 0; f = TT_(b, a + .25, .28) if c is None else 0; q = SW.etile("uj0", SE["us"]) if c is None else SW.back(c, SE["us"]); tatsu_h(f"g2{j}", q, x + .006 * f, 0, k, T0 + .002 + z, 0, 0, .10 + 1.35 * f)
    fd("3枚なら、〇", (-.056, 0, T0), 48, "〇", soto(b, a, .2), 54); fd("2枚は、×", (.058, 0, T0), 48, "×", soto(b, a + .25, .2), 54); miru2(((0, .0, T0 + .024), .25, 17, -7), ((0, .0, T0 + .024), .225, 15, 4), smooth(b / 2.0), 7)
def ya(R, a0, a1, c, w=.030, z=T0 + .0035):
    """卓の上の、曲がった矢印（平ら）"""
    n = 24; P, Q = [], []; am = a1 - .26
    for i in range(n + 1): a = lerp(a0, am, i / n); P.append(((R - w / 2) * math.cos(a), (R - w / 2) * math.sin(a), z)); Q.append(((R + w / 2) * math.cos(a), (R + w / 2) * math.sin(a), z))
    V = P + Q + [((R - w * 1.15) * math.cos(am), (R - w * 1.15) * math.sin(am), z), ((R + w * 1.15) * math.cos(am), (R + w * 1.15) * math.sin(am), z), (R * math.cos(a1), R * math.sin(a1), z)]; F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)] + [(2 * n + 2, 2 * n + 3, 2 * n + 4)]; me = bpy.data.meshes.new("ya"); me.from_pydata(V, [], F); me.materials.append(SW.M(c, .7, .35)); return add_(bpy.data.objects.new("ya", me))
add_ = lambda o: (add(o), o)[1]
def s_us2(u):
    """3枚ずつのかたまりが、いっせいに、右どなりへ"""
    t = u * SEC["us2"]; heya("us"); k = OK_["us"]; [SW.rakku(s, ("#F7D24A", "#3FA99B", "#F08A5A", "#E58CA6")[s]) for s in range(4)]; T1 = iu("us2", "いらない3枚"); g0 = TT_(t, .15, .35); q = smooth((t - T1 - .28) / .62); w = WT * k * 1.05; cs = (("z3", "m1", "p9"), ("s9", "z2", "m9"), ("p1", "z4", "s1"), ("m1", "s9", "z1"))
    for s in range(4):
        SW.te_rakku(s, ["z5"] * 10 if s else ("m3", "m4", "p5", "p5", "s2", "s3", "s7", "z6", "z7", "z7"), k, SE["us"]); R = lerp(.285, .195, g0) + .010 * math.sin(math.pi * q); a = -math.pi / 2 + s * math.pi / 2 + math.pi / 2 * q; yw = a + math.pi / 2; c = V3((R * math.cos(a), R * math.sin(a), 0)); D = Matrix.Rotation(yw, 3, "Z")
        for j in range(3): p = c + D @ V3(((j - 1) * w, 0, 0)); hai(f"ch{s}_{j}", SW.back(cs[s][j], SE["us"]), (p.x, p.y, T0 + .0055 + AT * k / 2 + .020 * math.sin(math.pi * q)), (math.pi * (1 if s or g0 > .5 else 1), 0, yw), k)
        e = TT_(t, T1 - .12, .2) * (1 - TT_(t, T1 + 1.15, .2)); e > .05 and ya(.195, -math.pi / 2 + s * math.pi / 2 + .36, -math.pi / 2 + s * math.pi / 2 + .36 + .92 * e, "#FFB21E")
    h = .06 * smooth((t - T1 - .1) / .25) * (1 - q); sannin("us", t, ("smile", "joy", "smile") if t < T1 + 1.0 else ("worry", "wow", "smile"), {s: (te3(s, .10, -.40 + .07 * g0 + h, .05), te3(s, -.13, -.44, .035)) for s in (1, 2, 3)}, .12, lean=.20); miru2(((0, .10, .96), 1.55, 42, -10), ((0, .03, .84), 1.02, 60, 2), smooth(t / 1.2), 9)
USTE = ("s2", "s2", "s4", "s4", "s6", "s6", "s6", "m8", "m8", "m8", "p8", "p8", "p8", "p8"); CW, CH_ = .150, .225      # カードの1行「22 44 666 888 8888」と同じ14枚・カード1面の大きさ
def mitsuori(yr, p, hira, n="mc", katamuki=-.20):
    """三つ折りのカード。p＝まん中の面の下のはし・hira＝開きぐあい（0＝閉じている・1＝開いている）"""
    e = add_(bpy.data.objects.new(n, None)); e.location = p; e.rotation_euler = (katamuki, 0, 0); cc = "#B02A3E" if yr == 26 else "#1A5C82"
    for s, j in ((0, 1), (-1, 0), (1, 2)):
        a = 0 if s == 0 else lerp(math.pi - (.05 if s < 0 else .09), .42, hira); h = add_(bpy.data.objects.new(f"{n}h{j}", None)); h.parent = e; h.location = (s * CW / 2, 0, 0); h.rotation_euler = (0, 0, s * -a if s else 0); x = s * CW / 2
        q = SW.box((x, 0, CH_ / 2), (CW, .0012, CH_), SW.M(cc, .5), bev=0); q.parent = h; q.name = f"{n}b{j}"; o = SW.ita(f"card{yr}_{j}", (x, -.0011, CH_ / 2), CW, CH_, emit=0, name=f"{n}f{j}"); o.parent = h
        o = SW.ita(f"card{yr}_h", (x, .0011, CH_ / 2), CW, CH_, (math.pi / 2, 0, math.pi), emit=0, name=f"{n}r{j}"); o.parent = h
    return e
def us_te(t, a, k):
    """台にのせた、自分の14枚。a から、左から順に、ぽんとはねる"""
    SW.rakku(0, "#3FA99B", .475); w = WT * k * 1.015
    for i, c in enumerate(USTE): tatsu_h(f"ut{i}", SW.back(c, SE["us"]), (i - 6.5) * w + .0055 * ((i > 1) + (i > 3) + (i > 6) + (i > 9) - 2), -.350, k, T0 + .0105 + .012 * math.sin(math.pi * cl((t - a - .035 * i) / .26)), 0, 0, .20)
def s_us3(u):
    """三つ折りのカードが開く → 1行が抜け出して、手牌の14枚と合う（のっている形だけが、アガれる）"""
    t = u * SEC["us3"]; heya("us"); sannin("us", t, ("smile", "n" if t < iu("us3", "アガれます") else "joy", "smile")); k = OK_["us"]; hi = soto(t, .12, .55); mitsuori(26, (0, -.205, T0 + .002), hi); a = iu("us3", "のっている") - .05; b = iu("us3", "アガれます"); g = smooth((t - a) / .42); us_te(t, b - .30, k)
    if g > 0: P0 = V3((0, -.205 + .0012 + .006, T0 + CH_ * .71)); o = SW.ita("card_rei", P0.lerp(V3((0, -.300, T0 + .098)), g) + V3((0, -.02 * math.sin(math.pi * g), 0)), .33 * lerp(.34, 1, g), .33 * lerp(.34, 1, g) * 190 / 1200, (math.pi / 2 - .20, 0, 0), .06, name="rei")
    fd("全部で、約50の形", (0, -.205, T0 + CH_), 50, "k", soto(t, .62, .2) * (1 - soto(t, a + .1, .2)), -40); fd("この形だから、〇", (0, -.300, T0 + .125), 50, "〇", soto(t, b, .2), -34)
    miru2(((0, -.25, T0 + .175), .58, 12, -10), ((0, -.27, T0 + .172), .520, 9, 3), smooth(t / 2.6), 10)      # 顔が、上の番号の帯より下に来る高さ
def s_us4(u):
    """2026年のカードが閉じて、2027年のカードに変わる → 同じ手牌が、もうアガれない"""
    t = u * SEC["us4"]; heya("us"); sannin("us", t, ("smile", "n" if t < iu("us4", "毎年") + .9 else "wow" if t < iu("us4", "消える") else "worry", "smile")); k = OK_["us"]; a = iu("us4", "毎年") - .05; b = iu("us4", "去年の形") + .10; q = smooth((t - a) / .30); z = smooth((t - a - .30) / .26); n = smooth((t - a - .42) / .28); hi = soto(t, a + .72, .40)
    if z < 1: mitsuori(26, (-.46 * z, -.205, T0 + .002 + .03 * math.sin(math.pi * z)), 1 - q)
    if n > 0: mitsuori(27, (.46 * (1 - n), -.205, T0 + .002 + .03 * math.sin(math.pi * n)), hi, "mn")
    us_te(t, 99, k); f = smooth((t - b - .30) / .40); y = -.300 - .02 * f
    if f < 1: SW.ita("card_rei", (0, y, T0 + .098 - .085 * f), .33 * (1 - .4 * f), .33 * (1 - .4 * f) * 190 / 1200, (math.pi / 2 - .20 - 1.2 * f, 0, .25 * f), .06, name="rei")
    fd("2027年のカードには、無い ×", (0, -.300, T0 + .125), 46, "×", soto(t, b, .2), -34); miru2(((0, -.27, T0 + .172), .520, 9, 3), ((0, -.26, T0 + .178), .54, 11, -7), smooth(t / 2.8), 10)
# ---- 8 中国の公式ルール ----
CNC = 1.74
def s_cn(u):
    t = u * SEC["cn"]
    if t < CHI["cn"]: return chizu("cn", t)
    heya("cn"); k = OK_["cn"]; b = t - CNC; SW.ita("yaku81", (0, 3.225, 2.56), 3.30, 2.475, emit=.45); dx, dz = 3.30 / 9, 2.475 / 9; m = SW.M("#5E1014", .6)
    for i in range(81):      # 左上から順に、役の名前が出てくる
        r, q = divmod(i, 9); g = TT_(b, .0 + .075 * (r + q), .16)
        if g < .98: o = SW.box(((q - 4) * dx, 3.215, 2.56 + (4 - r) * dz), (dx * .97 * (1 - g), .008, dz * .96), m, bev=0); o.name = f"futa{i}"
    sannin("cn", t, ("smile", "n", "smile")); [SW.yama(s, 17, k * .77, SE["cn"], -.252) for s in range(4)]
    q = smooth((t - CNC + .12) / .50); miru2(((0, .35, 1.50), 3.3, 5, 7), ((0, .30, 1.46), 2.8, 5, 2), soto(t, CHI["cn"], .6), 11) if t < CNC - .12 else miru2(((0, .30, 1.46), 2.8, 5, 2), ((0, 3.2, 2.30), 3.55, -2, 0), q, 14)
TE7 = ("m2", "m3", "m4", "m8", "m8", "p2", "p3", "p4", "p6", "p7", "p8", "s5", "s6", "s7")      # 本当に7点の手（平和2・断么2・門前清2・喜相逢1）
def s_cn2(u):
    """8つの明かりのうち、7つまで。倒しかけた手牌が、もどる"""
    t = u * SEC["cn2"]; heya("cn"); SW.ita("yaku81", (0, 3.225, 2.56), 3.30, 2.475, emit=.45); k = 1.05; w = WT * k * 1.02; n = sum(t > .10 + .075 * i for i in range(7)); a = iu("cn2", "アガれない"); th = .55 * TT_(t, a - .16, .16) - .55 * TT_(t, a + .06, .16) + .12 * math.exp(-7 * max(0, t - a - .2)) * math.sin(30 * max(0, t - a - .2)); ng = t > a
    for i, c in enumerate(TE7): tatsu_h(f"te{i}", SW.back(c, SE["cn"]), (i - 6.5) * w, -.30, k, T0 + .0015, 0, 0, .08 + th)
    SW.B((0, -.22, T0 + .118), (.40, .018, .060), "#22304E", bev=.008, co=.4); [SW.L((s * .17, -.22, T0 + .002), (s * .17, -.22, T0 + .09), .006, "#F2C65A", me=.7) for s in (-1, 1)]
    for i in range(8): on = i < n; q = 1 + .5 * math.exp(-14 * max(0, t - .10 - .075 * i)) if on else 1; c = SW.M("#3DF08A", .4, 2.2) if on else SW.M("#FF4A36", .4, 1.6 * (math.sin(t * 20) > 0)) if i == 7 and ng else SW.M("#4A5670", .4); o = SW.S(((i - 3.5) * .046, -.231, T0 + .118), .0165, c, (q, .7, q)); o.name = f"lp{i}"
    sannin("cn", t, ("n", "smile", "n") if not ng else ("worry", "wow", "worry")); fd("7点 ×", (0, -.22, T0 + .16), 62, "×", soto(t, a, .18), -50); miru2(((0, -.25, T0 + .186), .53, 14, -8), ((0, -.25, T0 + .188), .500, 12, 3), smooth(t / 1.4), 7)
# ---- 9 日本 ----
JPC = 1.46; KW = [random.Random(60 + s).sample(SW.C34 * 3, 18) for s in range(4)]; KWJ = {1: ("p3", "z2", "m8", "s1", "p7", "z4", "m1", "s9", "p9", "m4"), 3: ("z3", "m9", "s6", "p1", "z1", "s3", "m2", "p5", "z2", "s7")}; KAWA0 = ("m1", "p9", "z3", "s8", "z7", "p1", "m9", "z4", "s1", "p6", "z1", "m2")
def kawa_p(s, i, k=1.0): r, c = divmod(i, 6); return RZ(s) @ V3(((c - 2.5) * WT * k * 1.03, -.142 - r * LT * k * 1.03, 0)) + V3((0, 0, T0 + .002 + AT * k / 2))
def jtaku(naka=True):
    r, B_ = taku_(led=(25000,) * 4); [bpy.data.objects.remove(o, do_unlink=True) for i in range(4) for o in list(B_[f"yama{i}"].children_recursive)]
    if not naka: [bpy.data.objects.remove(o, do_unlink=True) for o in list(B_["chuo"].children_recursive)]; SW.box((0, 0, T0 - .004), (.62, .62, .0105), SW.M(SW.FELT, .95), bev=0)
    return B_
def s_jp(u):
    t = u * SEC["jp"]
    if t < CHI["jp"]: return chizu("jp", t)
    heya("jp", t < JPC); jtaku(); b = t - JPC; n0 = 26; Q = (0, 9); na = iu("jp", "並べます")
    for s in range(4):
        [SW.hai(f"yy{s}_{i}_{j}", "z5", RZ(s) @ V3(((i - 8) * WT * 1.0, -.262, 0)) + V3((0, 0, T0 + .002 + AT * (j + .5))), (math.pi, 0, s * math.pi / 2)) for i in range(17) for j in (0, 1)] if t < JPC or s else None
        for i in range(18 if t >= JPC else 6):
            g = cl((b - .02 - (i * 4 + s - n0) * .026) / .16) if i * 4 + s >= n0 else 1
            if g <= 0: continue
            m = (s, i) == Q; c_ = TT_(t, na + .02, .16); p = kawa_p(s, i); hai(f"k{s}_{i}", KW[s][i], p + V3((.004 * (1 - c_) if m else 0, 0, .05 * (1 - g) ** 2 + (.012 * math.sin(math.pi * cl((t - na + .02) / .22)) if m else 0))), (0, 0, s * math.pi / 2 + (.40 * (1 - c_) if m else 0)))
    if t < JPC: sannin("jp", t, ("smile", "joy", "smile")); miru2(((0, .30, 1.52), 2.25, 5, 8), ((0, .25, 1.40), 1.72, 8, -2), soto(t, CHI["jp"], JPC - CHI["jp"]), 11); return
    q = smooth(b / 1.3); miru2(((0, -.06, T0), .78, 70, 10), ((0, -.11, T0), .50, 76, 0), q, 11)
def s_jp2(u):
    """前の場面と同じ全自動卓（まん中にサイコロとボタン。2027-01-02 ユーザーの指定）。自分の河の中と、待っている中。相手が中を捨てても、ロンできない"""
    t = u * SEC["jp2"]; heya("jp", False); jtaku(); a = iu("jp2", "ロンできない"); hi = SW.M("#FFC23C" if t < a else "#FF4A36", .5, 2.4); TE_ = ("m4", "m5", "m6", "p3", "p4", "p5", "s3", "s4", "s5", "s6", "s7", "s8", "z7"); w = WT * 1.02; AI = ("s9", "m9", "p2", "z2", "s1", "m5", "p8", "z6", "m3", "s2"); N_ = 10
    wk = lambda nm, p, rot=(0, 0, 0): [setattr(SW.box(V3(p) + Matrix.Rotation(rot[0], 3, "X") @ V3(c), d, hi, rot, 0), "name", nm + str(i)) for i, (c, d) in enumerate([((0, s * (LT / 2 + .0016), 0), (WT + .0064, .0032, .004)) for s in (-1, 1)] + [((s * (WT / 2 + .0016), 0, 0), (.0032, LT + .0064, .004)) for s in (-1, 1)])]
    for s in range(1, 4): [SW.hai(f"yy{s}_{i}_{j}", "z5", RZ(s) @ V3(((i - 8) * WT, -.262, 0)) + V3((0, 0, T0 + .002 + AT * (j + .5))), (math.pi, 0, s * math.pi / 2)) for i in range(17) for j in (0, 1)]
    for s in (0, 1, 3):
        for i, c in enumerate(KAWA0[:N_ + 1] if s == 0 else KWJ[s]): p = kawa_p(s, i); hai(f"k{s}_{i}", c, p, (0, 0, s * math.pi / 2)); s == 0 and i == 4 and t > .25 and wk("wk", p + V3((0, 0, AT / 2 - .001)))
    [hai(f"k2_{i}", c, kawa_p(2, i), (0, 0, math.pi)) for i, c in enumerate(AI)]; g = cl((t - a + .40) / .28); pa = kawa_p(2, N_); g > 0 and hai("aite", "z7", pa + V3((0, .09 * (1 - g), .06 * (1 - g) ** 2)), (0, 0, math.pi))
    for i, c in enumerate(TE_): x = (i - 6) * w + (.010 if i == 12 else 0); z = .010 * TT_(t, .45, .2) if i == 12 else 0; o = tatsu_h(f"te{i}", c, x, -.300, 1.0, T0 + .002 + z, 0, 0, .42); i == 12 and t > .45 and wk("wt", V3(o.location) + o.rotation_euler.to_matrix() @ V3((0, 0, AT / 2)), tuple(o.rotation_euler))
    t > a + .05 and wk("wa", pa + V3((0, 0, AT / 2 - .001))); miru2(((0, -.030, T0), .545, 54, -5), ((0, -.022, T0), .525, 52, 2), smooth(t / 1.8), 10)
    fd("相手の捨て牌", (-.192, .172, T0 + .02), 44, "d", soto(t, a - .42, .2), 0); fd("自分の捨て牌", (-.170, -.175, T0 + .02), 44, "k", soto(t, .15, .2), 0); fd("待ちも、中", (.150, -.300 + LT / 2, T0 + .03), 44, "k", soto(t, .40, .2), -66); fd("×", (pa.x - .043, pa.y, T0 + .02), 80, "×", soto(t, a + .05, .15), 0)
# ---- 10 山場: 枚数の塔 ----
TOU = (("sc", 108, "四川"), ("jp", 136, "日本"), ("hk", 144, "香港"), ("tw", 144, "台湾"), ("cn", 144, "中国公式"), ("us", 152, "アメリカ"), ("vn", 160, "ベトナム")); TK = .92; TX = [(-3 + i) * .148 for i in range(7)]; TOWA = dict(zip([k for k, _, _ in TOU], [iu("tou", "108枚") + .10] + [lerp(iu("tou", "108枚") + .45, iu("tou", "160枚") - .25, i / 4) for i in range(5)] + [iu("tou", "160枚") + .10]))
def s_tou(u):
    """1段4枚（2×2）で、寝かせて積む。牌の大きさは全部同じ（高さの順が、枚数の順になる）"""
    t = u * SEC["tou"]; chijou(t, 6 * t, r=.60); w, l, h = WT * TK * 1.01, LT * TK * 1.01, AT * TK
    for g, (nm, n, _) in enumerate(TOU):
        te = TOWA[nm]; x0 = TX[g]; cs = SW.C34[:27] if nm == "sc" else SW.C34
        for i in range(n):
            y, j = divmod(i, 4); t0_ = TOWA["sc"] - .75; ta = t0_ + (te - t0_) * (i + 1) / n - .22; q = cl((t - ta) / .22)
            if q <= 0: continue
            hai(f"{nm}{i}", SW.back(cs[(i * 7 + g * 5) % len(cs)], SE[nm]), (x0 + (j % 2 - .5) * w, -.06 + (j // 2 - .5) * l, T0 + .003 + h * (y + .5) + .16 * (1 - q) ** 2), (0, 0, 0), TK)
        z = T0 + .003 + h * n / 4; q = soto(t, te + .02, .25); q > .02 and SW.hata(SW.HATA[nm], M4((x0 - .030, -.06, z)), .088 * max(.05, hane(t, te, .2)), q, t, f"ft_{nm}", .72)
    q = smooth((t - .3) / (TOWA["vn"] - .2)); miru2(((0, -.06, T0 + .18), 1.14, 20, -14), ((.022, -.06, T0 + .36), 1.40, 6, 4), q, 11); TOUF.extend((na, n, (TX[g], -.13, T0), (TX[g] + .008, -.06, T0 + .003 + h * n / 4 + .118), cl((t - TOWA[k] + .55) / .55)) for g, (k, n, na) in enumerate(TOU))
# ---- 11 オチ ----
NANA = ((1, "hk1", "hk"), (0, "tw2", "tw"), (2, "sc2", "sc"), (5, "vn2", "vn"), (7, "us3", "us"), (3, "cn3", "cn"), (6, "jp4", "jp"))
def s_ochi(u):
    """地球のてっぺんで、7か所の人が1つの卓に。それぞれの道具を出すけれど、だれも始められない"""
    t = u * SEC["ochi"]; chijou(t, 30 - 8 * t, r=.62); T1 = iu("ochi", "まずは"); A = [(12 + 26 * i) for i in range(7)]; f0 = ("smile", "joy", "smile", "smile", "joy", "smile", "smile"); f1 = ("worry", "wow", "worry", "wow", "smile", "worry", "wow")
    for j, (i, lk, k) in enumerate(NANA):
        s = (A[j] + 90) / 90; d = soto(t, .02 + .09 * j, .35); gg = .35 * math.sin(t * 2.8 + j * 2.1) * TT_(t, T1 - .2, .3); SW.isu_(s, lambda: SW.isu_pura(("#2C8C84", "#D8352C", "#3FA7A0", "#F2B93A", "#F08AA0", "#26406E", "#8A5A36")[j]), .97); suwa(i, lk, s, f0[j] if t < T1 - .1 else f1[j], te3(s, .10, -.645, .035), te3(s, -.10, -.645, .035), yoru=-.34, turn=gg, nod=.05 + .03 * math.sin(t * 3 + j)); p = Rz(s) @ V3((-.085, -.53, 0)); SW.hata(SW.HATA[k], M4((p.x - .02, p.y, T0 + .003)), .125 * max(.05, hane(t, .15 + .09 * j, .25)), d, t, f"fo_{k}", 1.0)
        q = lambda x, y: Rz(s) @ V3((x, y, 0)) + V3((0, 0, T0 + .003)); yw = s * math.pi / 2
        if k == "tw": p = q(.03, -.45); SW.mono(p + V3((0, 0, .008)), yw, .20, "mo", .014)
        elif k == "sc": SW.chawan(q(.03, -.50), 1.0)
        elif k == "us": p = q(.03, -.48); e = add_(bpy.data.objects.new("kd", None)); b = SW.box((0, 0, .003), (.13, .085, .004), SW.M("#F2C65A", .4), bev=.001); c = SW.ita("card27", (0, 0, .0056), .125, .080, (0, 0, 0), emit=.1); b.parent = c.parent = e; e.location = p; e.rotation_euler = (0, 0, yw + math.pi)
        elif k == "vn": [hai(f"jv{x}", SW.jitile(*JK[x * 5], se=SE["vn"]), q(.0 + .045 * x, -.49) + V3((0, 0, AT * 1.2 / 2)), (0, 0, yw + math.pi), 1.2) for x in (0, 1)]
        elif k in ("hk", "jp"): kk = 1.42 if k == "hk" else 1.0; p = q(.03, -.50); tatsu_h("ht" + k, SW.back("z7", SE[k]), p.x, p.y, kk, T0 + .003, .25 if k == "hk" else -.25)
        else: p = q(.03, -.50); [hai(f"jc{x}", SW.back("z5", SE["cn"]), p + V3((0, 0, AT * 1.3 * (x + .5))), (math.pi, 0, yw), 1.3) for x in range(3)]
    miru2(((0, .42, 1.06), 1.90, 29, -10), ((0, .36, 1.06), 2.40, 28, 3), smooth(t / 1.6), 11)
# ---- 締め ----
# ---- 世界麻雀（リーチ麻雀の世界大会） ----
def s_wrc(u):
    """地球が回る。一索の鳥が、ゆうゆうと横切り、4つの開催地に、光る点がともる"""
    t = u * SEC["wrc"]; heya(None); SW.hosizora(); SW.chikyu(); lo = lerp(150, 20, smooth(t / SEC["wrc"])); SW.gtaiyo(lo, 30); SW.gcam(lo, 30, lerp(2.9, 2.6, u), 12, 50, 3)
    for j, k in enumerate(("w25", "w22", "w14", "w17")): g = cl((t - .9 - .35 * j) / .25); g > 0 and setattr(SW.tama(gp(*SW.BASHO[k], 1.025), .020 * (1 + .6 * math.sin(math.pi * g)), SW.M("#FFD24A", .4, 4)), "name", "kai" + k)
    utsusu_("wrc"); tobu(t, .55, (-.2, -.22, .58, 60, .30), (1.1, .30, .50, 60, .34), (2.6, .62, .42, 60, .36), (3.5, .84, .40, 60, .34), (SEC["wrc"] + .1, 1.30, .30, 60, .30), li=5)
WRN = ("w14", "w17", "w22", "w25"); _w = lambda tx: iu("wrc2", tx) - .30; WRT = [0.0, _w("2017年"), _w("2022年"), _w("2025年")]
def tabi_(k0, k1, q):
    """開催地 k0 → k1 へ、近いほうの向きに回る途中の（経度, 緯度）"""
    (a, b), (c, d) = SW.BASHO[k0], SW.BASHO[k1]; e = (c - a + 180) % 360 - 180; return a + e * q, lerp(b, d, q)
def s_wrc2(u):
    """パリ → ラスベガス → ウィーン → 東京。地球が回って、止まった所に、旗が立つ"""
    t = u * SEC["wrc2"]; heya(None); SW.hosizora(); SW.chikyu(); n = max(j for j in range(4) if t >= WRT[j]); q = smooth((t - WRT[n]) / .56) if n else 1; lo, la = tabi_(WRN[max(0, n - 1)], WRN[n], q); lo = lo if n else lerp(20 + 24, SW.BASHO["w14"][0], smooth(t / .6)); SW.gtaiyo(lo, 30); z = .22 * math.sin(math.pi * q) if n else 0; SW.gcam(lo, la, 2.05 + z, 16, 50, 4)
    for j in range(n + 1): b = t - WRT[j] - (.40 if j else .35); g = cl(b / .16); g > 0 and SW.hata_g(WRN[j], .24 * max(.05, hane(b, 0, .22)) if j == n else .13, soto(b, .04, .22), t, ue=.10 * (1 - g) ** 2)
    utsusu_("wrc2"); D_ = (-1, -1, 1, 1); X_ = lambda j: .23      # 鳥: 着いた町の手前がわで、パタパタ → 次の町へ、滑空
    if n: gl = math.sin(math.pi * cl((t - WRT[n]) / .62)) ** .5; tori_g(t, .23 + .22 * math.sin(math.pi * q) * (1 if D_[n] > 0 else .8), .52 - .03 * gl, gl, D_[n], .28)
    else: e = smooth(t / .55); tori_g(t, lerp(1.2, .23, e), .52, 1 - smooth((t - .25) / .3), -1, .28)
WRC37 = ("jp", "us", "fr", "at", "cn", "tw", "hk", "kr", "vn", "id", "sg", "au", "ca", "gb", "ie", "de", "nl", "be", "ch", "it", "es", "pt", "dk", "se", "no", "fi", "pl", "cz", "sk", "hu", "si", "ro", "ua", "br", "ar", "cl", "uy")
def s_wrc3(u):
    """地球の上の空に、37の国旗が、重ならずに5段でならぶ（8・8・7・7・7）"""
    t = u * SEC["wrc3"]; heya(None); SW.hosizora(); SW.chikyu(); lo = 139 + 10 * u; SW.gtaiyo(lo, 30); SW.gcam(lo, 14, 2.95, -16, 50, 26); utsusu_("wrc3"); bpy.context.view_layer.update(); d = 1.2; V = cam.data.view_frame(scene=sc); x0, x1, y0, y1 = min(v.x for v in V), max(v.x for v in V), min(v.y for v in V), max(v.y for v in V); k_ = d / -V[0].z; M_ = cam.matrix_world; R_ = M_.to_3x3().normalized(); W1 = (x1 - x0) * k_; i = 0
    for r, n in enumerate((8, 8, 7, 7, 7)):
        for j in range(n):
            g = cl((t - .25 - .035 * i) / .2); c = WRC37[i]; i += 1; sx, sy = .5 + (j - (n - 1) / 2) * .098, .168 + r * .0420
            if g <= 0: continue
            w = .086 * W1 * (1 + .25 * math.sin(math.pi * g)) * g; o = SW.ita("wrc_" + c, M_ @ V3(((x0 + (x1 - x0) * sx) * k_, (y1 - (y1 - y0) * sy) * k_, -d)), *(lambda a: (w, w / a) if a >= 1.5 else (w * a / 1.5, w / 1.5))((lambda z: z[0] / z[1])(bpy.data.images.load(os.path.join(SW.TEX, f"wrc_{c}.png"), check_existing=True).size)), (0, 0, 0), emit=.45); o.rotation_euler = R_.to_euler(); o.name = "w37" + c
def s_wrc4(u):
    """東京 → ニューヨーク。大きな旗が立つ"""
    t = u * SEC["wrc4"]; heya(None); SW.hosizora(); SW.chikyu(); (a, b), (c, d) = SW.BASHO["w25"], SW.BASHO["w28"]; q = smooth(t / 1.15); lo = lerp(a, c + 360, q); la = lerp(b, d, q); SW.gtaiyo(lo, 30); SW.gcam(lo, la, lerp(2.1, 1.85, q) + .35 * math.sin(math.pi * q), 16, 50, 4); SW.hata_g("w25", .13, 1, t); g = cl((t - 1.0) / .18); g > 0 and SW.hata_g("w28", .32 * max(.05, hane(t, 1.0, .24)), soto(t, 1.05, .25), t, ue=.10 * (1 - g) ** 2); utsusu_("wrc4"); gl = smooth(t / .25) * (1 - smooth((t - .95) / .25)); tori_g(t, lerp(.24, .5, math.sin(math.pi * cl(t / 1.2))) , .50, gl, 1, .30)
def s_share(u):
    """地球のてっぺんの卓。7か所の人が、全員、笑っている（手前のスマホは、clip_sekai.py が出す）"""
    t = u * SEC["share"]; chijou(t, 30 - 6 * t, r=.62); f = ("joy", "smile", "joy", "joy", "smile", "joy", "joy")
    for j, (i, lk, k) in enumerate(NANA):
        s = (12 + 26 * j + 90) / 90; h = .05 + .05 * max(0, math.sin(t * 5 + j * 1.3)); SW.isu_(s, lambda: SW.isu_pura(("#2C8C84", "#D8352C", "#3FA7A0", "#F2B93A", "#F08AA0", "#26406E", "#8A5A36")[j]), .97); suwa(i, lk, s, f[j], te3(s, .10, -.645, .035 + h), te3(s, -.10, -.645, .035), yoru=-.34, turn=.15 * math.sin(t * 2 + j), nod=.04 + .05 * math.sin(t * 4 + j)); p = Rz(s) @ V3((-.085, -.53, 0)); SW.hata(SW.HATA[k], M4((p.x - .02, p.y, T0 + .003)), .125, 1, t, f"fs_{k}", 1.0)
    miru2(((0, .36, .42), 2.40, 28, 3), ((0, .36, .42), 2.30, 28, -3), smooth(u), 11)      # 人を上に寄せて、スマホの上に、7人の顔が全部見えるように
def s_end(u):
    """地球のてっぺんの卓を囲んで、ベトナム・香港・アメリカ・日本の服の4人が笑う"""
    heya(None); studio(k=1.5, c="#3FB0C0", c2="#1F7A8A", floor="#2A93A2"); C = V3((0, -1.16, 0)); T_ = .56; a = u * 24; SW.C(C + V3((0, 0, T_ - .03)), .50, .05, "#6A3A1E", bev=.01, seg=96, co=.4); SW.C(C + V3((0, 0, T_ - .002)), .465, .008, SW.FELT, seg=96, r=.95); SW.C(C + V3((0, 0, T_ / 2)), .06, T_, "#6A3A1E"); SW.C(C + V3((0, 0, .02)), .24, .04, "#6A3A1E")
    for j, (i, lk, x, h, f) in enumerate(((5, "vn2", -.87, (FURU(1, a), L0), "joy"), (1, "hk1", -.29, (FURU(1, a + 1), FURU(-1, a)), "smile"), (7, "us3", .29, (FURU(1, a + 2), FURU(-1, a + 1)), "joy"), (6, "jp4", .87, (R0, FURU(-1, a + 2)), "smile"))): tatsu_i(i, lk, x, -.28 - .10 * (abs(x) > .5), f, h, FR + x * .16, hop=max(0, .035 * min(1, u * 5) * math.sin(u * 9 + j * 1.7)))
    for j, k in enumerate(("vn", "hk", "us", "jp")): kk = OK_[k] * 1.5; tatsu_h(f"end{k}", SW.back("z7", SE[k]), -.20 + .135 * j, -1.22, kk, T_ + .003, .10 * math.sin(a * .3 + j)); SW.hata(SW.HATA[k], M4((-.245 + .135 * j, -1.05, T_ + .002)), .105, 1, u * 5, f"fe_{k}")
    cam_((.0, -5.6, 1.80), (0, -.70, 1.20), 90, 8)
def _f(f):
    def g(u): FD.clear(); TOUF.clear(); f(u)
    return g
FU.update({k: _f(f) for k, f in dict(op=s_op, hk=s_hk, hk2=s_hk2, tw=s_tw, tw2=s_tw2, sc=s_sc, sc2=s_sc2, vn=s_vn, vn2=s_vn2, vn3=s_vn3, us=s_us, us2=s_us2, us3=s_us3, us4=s_us4, cn=s_cn, cn2=s_cn2, jp=s_jp, jp2=s_jp2, tou=s_tou, ochi=s_ochi, wrc=s_wrc, wrc2=s_wrc2, wrc3=s_wrc3, wrc4=s_wrc4, share=s_share, ap_end=s_end).items()})
SW.KIRI.update({k: tuple(x / SEC[k] for x in v) for k, v in dict(op=(.66, 1.28, 1.90, OPC), hk=(CHI["hk"], HKC), tw=(CHI["tw"], TWC), sc=(CHI["sc"], SCC), sc2=(SC2,), vn=(CHI["vn"], VNC), vn3=(VN3, VN4), us=(CHI["us"], USC, USC2), cn=(CHI["cn"],), jp=(CHI["jp"], JPC)).items()})
EXPO = {k: .35 for k in FU}; EXPO.update(ap_end=.35, us=-.25, us2=-.20, us3=-.85, us4=-.85, sc=.05, sc2=.05, vn=.10, vn2=-.15, vn3=-.15)

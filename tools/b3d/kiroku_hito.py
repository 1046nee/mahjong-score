# -*- coding: utf-8 -*-
"""「スコア計算の、変遷60年」の、人の出る場面（hitoire.py --video kiroku が読む）。物の場面は kiroku3d.py。長さは m。
人: 集計係＝2（紫の服・めがね）。友達＝0（手前）・1・3。部屋は「集計係あるある」の畳の部屋（shukei_hito.py の heya・kotatsu・hyo）を借りる"""
_v = VIDEO; exec(compile(open(os.path.join(_D, "shukei_hito.py"), encoding="utf-8").read(), "shukei_hito.py", "exec")); FU.clear(); CAM.clear(); HITO.clear()
_K = yomu("kiroku3d"); SW.SH = _K.SH; SHUU = tuple(_K.SH); SW = _K; EXPO = {}
SHU = yomu("suwaru3d"); globals()["SW_"] = SHU
def heya(pais="yama", yoru=0.0):
    def f():
        SHU.ie(add(bpy.data.objects.new("heya", None)), yoru); SHU.akari((1, 0, 0))
        if pais == "yama": SHU.yamas()
    oku_(f, (0, 0, TOPM), .1)
T_K = dict(te=3.15, te_ng=2.62, sha=3.39, deji=4.91, deji2=3.71, ap_end=5.06)
P0 = V3((0, .30, TOPM + .004))      # 集計係の前の、紙
def s_te(u):
    """集計係だけが、紙に書いている。ほかの3人は、もう次の山を積んでいる"""
    t = u * T_K["te"]; heya("yama"); hyo(P0, (0, 0, math.pi), 1.0); w = V3((.03 * math.sin(t * 13), .36 - .05 * (t % 1.0) + .012 * math.sin(t * 21), TOPM + .05)); f = lambda q: .5 + .5 * math.sin(t * 5 + q)
    kotatsu({0: "smile", 1: "joy", 2: "n", 3: "joy"}, {2: {1: w, -1: V3((.16, .44, TOPM + .035))}, 1: {1: V3((.34, .10 + .05 * f(0), TOPM + .06 + .03 * f(1))), -1: V3((.34, -.16 + .05 * f(0), TOPM + .06 + .03 * f(1)))}, 3: {1: V3((-.34, -.14 + .05 * f(2), TOPM + .06 + .03 * f(3))), -1: V3((-.34, .12 + .05 * f(2), TOPM + .06 + .03 * f(3)))}}, {1: .25 * es(t, 1.6, 2.0), 3: -.25 * es(t, 1.9, 2.3)}, {2: .20}); motsu(2, enpitsu, "R", (0, .035, .02), 1.0, (-.5, .3, 0))
    miru((0, .22, TOPM + .16), 1.42 - .16 * nm_(u), 44, -8 + 14 * u)
def s_te_ng(u):
    """合計が 0 にならない。4人が、同時に天井を見る"""
    t = u * T_K["te_ng"]; heya("yama"); hyo(P0, (0, 0, math.pi), 1.0); g = es(t, 1.15, 1.50); ue = -.42 * g; f = "worry"; q = es(t, .15, .40)
    kotatsu({0: f, 1: f, 2: "wow" if t < 1.1 else f, 3: f}, {2: {1: V3((-.13, .46, TOPM + .035 + .22 * g)), -1: V3((.13, .46, TOPM + .035))}}, {1: .10, 3: -.10}, {0: ue, 1: ue, 2: .20 * (1 - g) + ue, 3: ue})
    if q > .01:      # 合計 +10.0 が、紙の上に立ち上がる
        o = mj("+10.0", (0, .20, TOPM + .235 + .010 * math.sin(t * 5)), .085, "#FF5A4A", 1.6, (math.pi / 2 - .5, 0, 0)); o.scale = (q * (1 + .3 * math.sin(math.pi * q)),) * 3; KG.fuchi(V3((0, .215, TOPM + .230)), .135 * q, X.mat("akamaru", "#E8342A", .5, 2.0), .006, 48, (math.pi / 2 - .5, 0, 0))
    rd = random.Random(3); [X.tama((rd.uniform(-.16, .16), .28 + rd.uniform(-.05, .10), TOPM + .010), rd.uniform(.004, .008), X.mat("kesu_k", "#8A8F94", .9)) for _ in range(26)]
    miru((0, .16, TOPM + .20), 1.50 - .08 * u, 38, 6 - 8 * u)
def suma_(i, side="R", k=1.0): motsu(i, lambda: _KM(k), side, (0, .05, .05), 1.0, (-.45, 0, 0))
def _KM(k): X.box((0, 0, 0), (.074 * k, .009 * k, .150 * k), X.mat("sumaB", "#10181D", .2), bev=.004); X.box((0, .0048 * k, 0), (.068 * k, .0006, .142 * k), X.mat("sumaG", "#EAF4F2", .3, 1.4), bev=0)
def s_sha(u):
    """表をパシャッ → 写真が3つに分かれて、3人の手元のスマホへ飛ぶ"""
    t = u * T_K["sha"]; heya("yama"); hyo(P0 + V3((0, -.06, 0)), (0, 0, math.pi), 1.0); C = V3((0, .24, TOPM + .02)); a = es(t, .10, .55) * (1 - es(t, 1.7, 2.1)); H = V3((-.10, .46, TOPM + .06)).lerp(V3((-.02, .40, TOPM + .34)), a); fl = math.exp(-abs(t - 1.02) * 16)
    Q = {0: V3((.13, -.46, TOPM + .16)), 1: V3((.46, .10, TOPM + .16)), 3: V3((-.46, .10, TOPM + .16))}; kotatsu({0: "smile", 1: "joy" if t > 2.1 else "smile", 2: "smile", 3: "joy" if t > 2.2 else "smile"}, {2: {1: H, -1: V3((.13, .46, TOPM + .035))}, 0: {1: Q[0]}, 1: {1: Q[1]}, 3: {-1: Q[3]}}, {}, {2: .20, 0: .18, 1: .16, 3: .16}); suma_(2); suma_(0); suma_(1); suma_(3, "L"); X.point(C + V3((0, 0, .30)), 26 * fl, "#FFFFFF", .06)
    for j, s in enumerate((0, 1, 3)):      # 飛んでいく写真
        q = es(t, 1.35 + .10 * j, 2.15 + .10 * j)
        if 0 < q < .995: p = C.lerp(Q[s] + V3((0, 0, .06)), q) + V3((0, 0, .30 * math.sin(math.pi * q))); o = hk((0, 0, 0), (.10, .13, .003), "#FFFFFF", 0, (.5 + q, .3 * math.sin(q * 6), q * 2 * (j - 1)), None, f"sya{s}", .5, .4); o.location = p; o.scale = (1 - .45 * q,) * 3; i_ = hk((0, 0, .002), (.08, .10, .002), "#BFD9D6", 0, (0, 0, 0), o, f"syb{s}")
    miru((0, .10, TOPM + .16), 1.55, 46, -10 + 16 * u)
def s_deji(u):
    """4人の部屋をうしろに残して、手前のスマホ（画面は、クリップで重ねる）に3人分の点数を入れる"""
    t = u * T_K["deji"]; heya("yama"); y = .5 + .5 * math.sin(t * 4); kotatsu({0: "smile", 1: "smile", 2: "joy" if t > 3.2 else "smile", 3: "smile"}, {2: {1: V3((-.05, .43, TOPM + .15 + .012 * math.sin(t * 11))), -1: V3((.06, .43, TOPM + .13))}}, {1: .30, 3: -.30}, {2: .16, 1: .08, 3: .08}); suma_(2); X.tama((.18, .38, TOPM + .034), .034, X.mat("mikan", "#F28C28", .55), (1, 1, .82))
    miru((0, .30, TOPM + .22), 1.62 - .08 * u, 26, -5 + 8 * u)
def s_deji2(u):
    """4人が、自分のスマホを出す。同じ表が、4台に"""
    t = u * T_K["deji2"]; heya("yama"); g = lambda j: es(t, .10 + .14 * j, .50 + .14 * j); b = lambda s: .012 * math.sin(t * 3 + s); Q = {0: V3((.13, -.46, TOPM + .06)), 1: V3((.47, .10, TOPM + .06)), 2: V3((-.10, .45, TOPM + .06)), 3: V3((-.47, .10, TOPM + .06))}; te_ = {s: {(-1 if s == 3 else 1): Q[s] + V3((0, 0, .14 * g(j) + b(s)))} for j, s in enumerate((2, 1, 3, 0))}
    kotatsu({0: "joy", 1: "joy", 2: "joy", 3: "joy"}, te_, {}, {0: .12, 1: .12, 2: .12, 3: .12}); [suma_(s, "L" if s == 3 else "R", 1.15) for s in (0, 1, 2, 3)]
    miru((0, .10, TOPM + .20), 1.62, 40, 8 - 12 * u)
def s_end(u):
    def f(C, T_): e = _KM; o = add(bpy.data.objects.new("okis", None)); o.location = C + V3((0, 0, T_ + .012))
    owari4(u, f)
FU.update(te=s_te, te_ng=s_te_ng, sha=s_sha, deji=s_deji, deji2=s_deji2, ap_end=s_end)

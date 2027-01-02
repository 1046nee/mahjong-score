# -*- coding: utf-8 -*-
"""「麻雀が日本に来るまで」の、人の出る場面（hitoire.py --video tabi が読む）: yuki 雪の樺太の学校・america 海をわたって、アメリカの部屋（部屋と人は sekai_heya.py・sekai_fuku.py）・cafe 東京のカフェ・ap_end 締め。物だけの場面は tabi3d.py・今の全自動卓は tabi_taku.py。**どの場面にも、鳥が飛ぶ**（tori_tobu.py）
体は 4〜7番だけを使い、髪・服・帽子を時代に合わせて変える（sekai_fuku.py の道具を、読むだけ）。締めの 0〜3番は、いつもの4人"""
TB3 = yomu("tabi3d"); SW = yomu("sekai3d"); SW.SH = {}; SHUU = ("yuki", "america", "cafe", "ap_end"); EXPO = dict(yuki=.35, cafe=.55); HITO, CAM = {}, {}
for _m in (TB3, SW): _m.X3._T.update({k: v for k, v in X._T.items() if k not in _m.X3._T})
exec(compile(open(os.path.join(_D, "sekai_fuku.py"), encoding="utf-8").read(), "sekai_fuku.py", "exec"))
SEC, S_, smooth, cl, lerp, tw_ = TB3.SEC, TB3.S_, TB3.smooth, TB3.cl, TB3.lerp, TB3.T_
# ---------------- 服 ----------------
def f_gaku(c="#1C2030"):      # 学生服: 立ちえり・金のボタン
    def g(b, h): f = _men(b, h); H_ = .14 * h; _eri(b, h, c, "#2E3448", .024); [SW.S((0, f(0, H_ - .045 - .050 * i, .004), H_ - .045 - .050 * i), .0085, "#E0B24A", (1, .6, 1), me=.6) for i in range(4)]
    return g
def a_gaku(yuki_=False):      # 学生帽（平たい丸・つば・金の印）
    def g():
        SW.C((0, -.004, .098), .139, .056, "#1C2030", seg=48, r2=.144); SW.C((0, -.004, .138), .158, .030, "#1C2030", seg=48, bev=.010, r2=.168); SW.W((0, -.004, .078), .1405, "#3A4260", .006, n=48); SW.S((0, .120, .066), .080, "#0E1018", (1.05, .95, .10), (-.18, 0, 0), r=.25, co=.5); SW.S((0, .139, .100), .016, "#E0B24A", (1, .4, 1), me=.6)
    return g
def f_sebiro(c, tie):      # 背広: 白いえりもと・ネクタイ・折りえり
    def g(b, h):
        f = _men(b, h); H_ = .14 * h; n = 12; V = []
        for j in range(n + 1): q = j / n; z = H_ - .010 - .120 * q; w = .046 * (1 - q) + .002; V += [(x, f(x, z, .0020), z) for x in (-w, 0, w)]
        me = bpy.data.meshes.new("mune_"); me.from_pydata(V, [], [(3 * j + i, 3 * j + i + 1, 3 * j + i + 4, 3 * j + i + 3) for j in range(n) for i in range(2)]); me.materials.append(SW.M("#FBF8F0", .7)); me.shade_smooth(); add(bpy.data.objects.new("mune_", me)); [SW.H([(s * (.050 * (1 - q) + .004), f(.045 * (1 - q), H_ - .012 - .122 * q, .004), H_ - .012 - .122 * q) for q in np.linspace(0, 1, 10)], .0062, c) for s in (-1, 1)]
        SW.H([(0, f(0, z, .0045), z) for z in np.linspace(H_ - .030, H_ - .108, 8)], .0085, tie); SW.S((0, f(0, H_ - .024, .006), H_ - .024), .0120, tie, (1.1, .7, .9)); [SW.S((0, f(0, z, .004), z), .0060, "#2A2420", (1, .6, 1)) for z in (H_ - .160, H_ - .200)]
    return g
def f_shinju(c):      # 丸いえりと、真珠の首かざり
    def g(b, h): f = _men(b, h); H_ = .14 * h; SW.W((0, -.004, H_ - .006), .078, c, .0075, n=40); [SW.S((.058 * math.cos(a), f(.058 * math.cos(a), H_ - .035 - .050 * math.sin(a), .006), H_ - .035 - .050 * math.sin(a)), .0066, "#FFFDF4", r=.15, co=.8) for a in np.linspace(.0, math.pi, 17)]
    return g
def a_cloche(c, c2):      # 1920年代の、つりがね形の帽子
    def g(): SW.C((0, -.008, .076), .150, .100, c, seg=48, r2=.128); SW.S((0, -.008, .124), .128, c, (1, 1, .50)); SW.W((0, -.008, .040), .1515, c2, .0085, n=48); SW.S((.138, .062, .052), .024, c2, (.6, 1, 1))
    return g
LOOK.update(
    sensei=dict(hair=("side_part", "#1E1814"), eyes="pachi", glasses=["#2A2420", "round"], beard=["mustache", "#2A211B"], mune=lambda: IR("#6E5A46"), sode="#6E5A46", naga=True, eri="#FBF8F0", pants="#4A3E34", kutu="#22201F", fu=f_sebiro("#55442F", "#8E2F2A")),
    gaku1=dict(hair=("kakugari2", "#16110F"), eyes="pachi", mune=lambda: IR("#262B3C"), sode="#262B3C", naga=True, eri=None, pants="#262B3C", kutu="#22201F", fu=f_gaku(), at=(a_gaku(),)),
    gaku2=dict(hair=("kakugari2", "#2A1D15"), eyes="nikkori", mune=lambda: IR("#262B3C"), sode="#262B3C", naga=True, eri=None, pants="#262B3C", kutu="#22201F", fu=f_gaku(), at=(a_gaku(),)),
    cf1=dict(hair=("short_bob", "#17120F"), eyes="matsuge", fem=True, mune=lambda: IR("#C8483F"), eri=None, pants=SKIN, kutu="#7A2420", fu=f_shinju("#F4DDB0"), at=(a_cloche("#9A322E", "#F4DDB0"),), suso=lambda: s_skirt("#C8483F", .12, .03)),
    cf2=dict(hair=("slick", "#1E1814"), eyes="pachi", glasses=["#2A2420", "round"], mune=lambda: IR("#3E5470"), sode="#3E5470", naga=True, eri="#FBF8F0", pants="#3E5470", kutu="#22201F", fu=f_sebiro("#2F4058", "#D9A02E")),
    cf3=dict(hair=("center", "#3A2A1E"), eyes="nikkori", beard=["mustache", "#3A2A1E"], mune=lambda: IR("#A8824A"), sode="#A8824A", naga=True, eri="#FBF8F0", pants="#8A6A3A", kutu="#22201F", fu=f_sebiro("#8A6A3A", "#2F5E66")),
    sh1=dict(hair=("perm", "#3A2418"), eyes="matsuge", fem=True, mune=lambda: IR("#F2C04A"), sode="#F2C04A", naga=True, eri=None, pants="#4A5A7A", fu=f_maru("#FFF6DC")),
    sh2=dict(hair=("side_part", "#1E1814"), eyes="nikkori", mune=lambda: IR("#4F7FA8"), sode="#4F7FA8", naga=True, eri=None, pants="#4A4640", fu=f_shirt("#F4F4EE", "#2F5A80")))
# ---------------- 道具 ----------------
def mi(t, w, el, az=0.0, k=3.4, fs=8.0, sh=.035): miru(t, w, el, az, sh, k, fs)
def TTT(i, look, x, y, face="smile", H=None, th=FR, **k): fuku(i, look, True); tatsu(i, x, y, face, H or (R0, L0), th, **k)
def suwa4(i, look, s, face="n", R=None, L=None, lean=.14, yoru=.05, top=TOPM, **k):
    fuku(i, look); B = PEOPLE[NM[i]]["body"]; o = B.get("lean_max"); B["lean_max"] = lean; q = lambda p, sd: TB(*p) if p is not None else TB(.13 * sd, -.44, top + .035); h = tuple(q(p, sd) - V3((0, yoru, 0)) for p, sd in ((R, 1), (L, -1)))
    try: return suwaru(i, s, face, h, back=-yoru, stool=False, ashi=True, **k)
    finally: B.pop("lean_max") if o is None else B.__setitem__("lean_max", o)
def kaban3(p, aki, rz=0.0, k=.50, hai=True):
    """革のかばん（ふたは、奥のちょうつがいで開く）。中は緑の布の上に、牌が2列、ならべて寝かせてある"""
    def f():
        r, r2, kn, gr = X.mat("kawa", "#8A4E26", .5, coat=.2), X.mat("kawa2", "#5E3216", .55), X.mat("kanagu", "#D9A53A", .25, metal=.9), X.mat("kmidori", "#17805A", .95); [X.box(p_, d, m, bev=.02) for p_, d, m in (((0, 0, .03), (1.10, .56, .06), r2), ((0, -.26, .25), (1.10, .05, .46), r), ((0, .26, .25), (1.10, .05, .46), r), ((-.53, 0, .25), (.05, .56, .46), r), ((.53, 0, .25), (.05, .56, .46), r))]; X.box((0, 0, .33), (1.01, .47, .02), gr, bev=0); [X.box((x, -.292, .25), (.09, .02, .48), r2, bev=.005) for x in (-.32, .32)]; [X.box((x, -.308, .38), (.12, .02, .09), kn, bev=.008) for x in (-.32, .32)]
        if hai: [X.tile(KG_F(c), ((i - 3) * .135, .105 - .21 * j, .342 + X.TT * .5 / 2), (0, 0, 0), .5) for j, L_ in enumerate((("m1", "p5", "s1", "z6", "s5", "p1", "m9"), ("z1", "s7", "p3", "m5", "z3", "s9", "p8"))) for i, c in enumerate(L_)]
        h = add(bpy.data.objects.new("futa", None)); h.location = (0, .285, .485); h.rotation_euler = (1.85 * aki, 0, 0); X.box((0, -.285, .05), (1.12, .60, .10), r, bev=.03, par=h); [X.box((x, -.285, .055), (.09, .61, .10), r2, bev=.01, par=h) for x in (-.32, .32)]; o = KG.fuchi((0, -.60, .055), .10, r2, .022, 40, (0, 0, 0)); o.parent = h
    return oku_(f, p, k, rz)
def kokuban(y, L_, yuka="#9A6A42", kabe="#D9CDB0", mado=None):
    """木の床の教室: 黒板（L_＝書いた字の行）・腰板・窓"""
    KG.sora("#8A8270", "#C9BFA4", .7, False); X.box((0, 0, -.05), (12, 9, .1), X.mat("yk" + yuka, yuka, .6), bev=0); [X.box((x, 0, .001), (.008, 9, .004), X.mat("ykm", "#6A4428", .8), bev=0) for x in np.arange(-3.9, 4, .30)]; X.box((0, y + .05, 1.7), (12, .1, 3.4), X.mat("kb" + kabe, kabe, .9), bev=0); X.box((0, y - .012, .42), (12, .03, .84), X.mat("koshi", "#8A5E3C", .6), bev=0)
    X.box((0, y - .03, 1.72), (2.16, .05, 1.16), X.mat("waku_k", "#6A4428", .6), bev=.01); X.box((0, y - .058, 1.72), (2.04, .012, 1.04), X.mat("kokuban", "#1F4438", .85), bev=0); X.box((0, y - .09, 1.13), (2.10, .10, .03), X.mat("waku_k", "#6A4428", .6), bev=.006)
    for tx, x, z, s in L_: o = TB3.FUDEJI(tx, (x, y - .068, z), s * 2.2, X.mat("choku", "#F4F2E6", .9, .25), (math.pi / 2, 0, 0), None)
    for x in mado or (): X.box((x, y - .01, 1.75), (1.0, .03, 1.3), X.mat("mado_sora", "#BFD6EE", .6, .8), bev=0); [X.box((x + a, y - .04, 1.75 + b), d, X.mat("mado_w", "#F2EDE0", .6), bev=0) for a, b, d in ((0, 0, (.05, .03, 1.3)), (0, 0, (1.0, .03, .05)), (-.5, 0, (.06, .04, 1.36)), (.5, 0, (.06, .04, 1.36)), (0, .65, (1.06, .04, .06)), (0, -.65, (1.06, .04, .06)))]
    X.light((-2.0, -3.2, 3.2), (0, .2, .9), 130, "#FFF2DC", 1.8); X.light((2.4, -2.6, 2.4), (0, .2, .9), 55, "#DCEBFF", 1.6)
def dai(p, w, d, h, c="#A8764A", nuno=None):
    """木の台（4本の足）。nuno＝上の緑の布"""
    m = X.mat("dai" + c, c, .5, coat=.2); x, y = p; X.box((x, y, h - .025), (w, d, .05), m, bev=.008); [X.box((x + a * (w / 2 - .05), y + b * (d / 2 - .05), (h - .05) / 2), (.05, .05, h - .05), m, bev=.005) for a in (-1, 1) for b in (-1, 1)]; nuno and X.box((x, y, h + .003), (w - .06, d - .06, .006), X.mat("nn" + nuno, nuno, .95), bev=0)
def hai_t(n, c, x, y, z, k=1.0, rz=0.0, furu=True, neru=False):
    """立てた牌（表が手前）・neru＝寝かせて表が上"""
    c2 = c
    if furu: (c + "furu") in X._T or bpy.data.objects.remove(KG.furuhai(c, (0, 0, -60)), do_unlink=True); c2 = c + "furu"
    s = SM * k; o = X.tile(c2, (x, y, z + (X.TT if neru else X.TL) * s / 2 + .0005), (0 if neru else math.pi / 2, 0, rz), s); o.name = n; return o
# ================= 雪の樺太 =================
def s_yuki(u):
    """雪の中の学校。先生が、かばんを持って歩く → 教室で、学生服の2人に、牌を見せる"""
    t = u * SEC["yuki"]; b = S_("yuki", 3) - .06; KG.KIRI["yuki"] = b / SEC["yuki"]
    if t < b:
        v = t / b; KG.sora("#7E98B8", "#DCE6F0", .9, False); oku_(lambda: X.yukihara(0, 3, 50), (0, 0, 0), 1.0); oku_(lambda: TB3.ie((0, 0, 0), 2.9, 1.5, 1.15, "#8A5A3A", 1.0, 0), (.15, 2.6, .0), 1.22); oku_(lambda: TB3.ie((0, 0, 0), 2.0, 1.2, 1.0, "#7A5236", 1.0, .15), (-4.1, 6.4, .1), 1.7); oku_(lambda: TB3.ie((0, 0, 0), 2.0, 1.2, 1.0, "#6A4A34", 1.0, -.2), (4.5, 6.8, .1), 1.7)
        x = -.22; TTT(4, "sensei", x, .1, "smile", (V3((.24, -.70, 1.22 + .03 * math.sin(t * 9))), V3((-.18, -.77, .90))), FR, turn=.12 * math.sin(t * 3)); bk = .42; P1 = V3((x + .56, .05, .004 + .60 * bk))
        oku_(lambda: TB3.yukifuri(t * .9, 260, ((-4, 4), (.9, 5), (0, 4.6)), .020, 2, .40, .4), (0, 0, 0), 1.0); X.light((-3, -4, 4.5), (0, 0, .9), 230, "#FFF0DC", 2.2); X.light((3, -3, 2.5), (0, 0, .9), 90, "#C6D8FF", 2); mi((.04, .2, .92), lerp(2.45, 2.15, v), 5, lerp(6, -2, v), 3.4); utsuru_(); TB3.hakobu(t, 1.12, P1 + V3((0, 0, .44)), P1, lambda p, w_, s_: kaban3(p - V3((0, 0, .60 * bk)), 0, -.06 + s_ * .5, bk, False), ((0, 1.25, .30, -70, TB3.TH), (.62, .86, .30, -55, TB3.TH), (1.9, .56, .275, -45, TB3.TH), (b, .54, .275, -40, TB3.TH)), T=.28); return
    v = (t - b) / (SEC["yuki"] - b); kokuban(1.5, (("麻雀", 0, 1.90, .34), ("マ ー ジ ャ ン", 0, 1.48, .14)), mado=(-2.1, 2.1), kabe="#CFC6B2"); oku_(lambda: TB3.yukifuri(t * .9, 50, ((-.45, .45), (0, .02), (-.6, .6)), .016, 4, .5, .2), (-2.1, 1.46, 1.75), 1.0); dai((0, .05), 1.10, .46, .54, nuno="#17805A")
    for j, c in enumerate(("m1", "p5", "z7", "s5", "z1", "p1", "m9")): hai_t(f"yh{j}", c, (j - 3) * .125, -.02, .5465, 3.6)
    g = .02 * math.sin(t * 6); TTT(4, "sensei", 0, .62, "joy", (V3((.31, -.58, 1.50 + g)), V3((-.15, -.66, 1.0))), FR, nod=.08, turn=.15 * math.sin(t * 2)); motsu(4, lambda: TB3.T("motsu_s1", KG_F("s1"), (0, 0, 0), TB3.RZ(math.pi) @ TB3.TATSU), "R", (0, .05, .075), SM * 3.6)
    TTT(5, "gaku1", -.80, .16, "wow", (V3((.13, -.62, 1.00 + g)), V3((-.13, -.62, 1.0))), FR + .55, turn=.15, nod=.05); TTT(6, "gaku2", .80, .16, "smile", (V3((.13, -.62, 1.0)), V3((-.13, -.62, 1.0 - g))), FR - .55, turn=-.15, nod=.05); mi((0, .2, .98), lerp(2.42, 2.20, smooth(v)), 10, lerp(-7, 5, v), 3.4); q = t - b; TB3.tobu(q, 3.6, (0, -.14, .22, 70, TB3.TH), (.55, .22, .285, 50, TB3.TH), (.95, .20, .27, 20, TB3.TH), (9, .21, .27, 15, TB3.TH), tilt=.25)
def KG_F(c): (c + "furu") in X._T or bpy.data.objects.remove(KG.furuhai(c, (0, 0, -60)), do_unlink=True); return c + "furu"
# ================= 東京のカフェ =================
def cafe_heya():
    """1920年代のカフェ: 腰板のかべ・丸い窓・ペンダントの灯り・奥のカウンター"""
    KG.sora("#3A241A", "#6A4430", .7, False); X.box((0, 0, -.05), (12, 9, .1), X.mat("cyuka", "#6A4028", .45), bev=0); SW_ = X.mat("ckabe", "#E9CFA0", .9); X.box((0, 2.25, 1.7), (12, .1, 3.4), SW_, bev=0); X.box((0, 2.18, .50), (12, .04, 1.0), X.mat("ckoshi", "#5A3220", .5, coat=.2), bev=0); [X.box((x, 2.155, .50), (.03, .02, .86), X.mat("ckoshi2", "#47261A", .5), bev=0) for x in np.arange(-3.5, 3.6, .5)]
    for x in (-1.15, 1.15):      # 上が丸い窓
        g = X.mat("cmado", "#F7DFA8", .6, 1.1); w = X.mat("cwaku", "#47261A", .5); X.box((x, 2.18, 1.72), (.74, .03, 1.02), g, bev=0); o = X.cyl((x, 2.18, 2.23), .37, .03, g, 48); o.rotation_euler = (math.pi / 2, 0, 0); KG.sen([(x + .37 * math.cos(a), 2.15, 2.23 + .37 * math.sin(a)) for a in np.linspace(0, math.pi, 24)], .026, w); [X.box((x + s * .37, 2.15, 1.72), (.05, .05, 1.02), w, bev=0) for s in (-1, 1)]; X.box((x, 2.15, 1.20), (.84, .07, .06), w, bev=0); X.box((x, 2.155, 1.90), (.03, .03, 1.38), w, bev=0); X.box((x, 2.155, 1.86), (.74, .03, .03), w, bev=0)
    X.box((0, 2.14, 2.42), (1.02, .04, .34), X.mat("ckan", "#23382E", .6), bev=.015); TB3.FUDEJI("カフェー", (0, 2.112, 2.42), .36, X.mat("ckanji", "#F2D08A", .5, .5), (math.pi / 2, 0, 0), None)
    for x in (-.62, .62): X.bou((x, .9, 3.4), (x, .9, 2.66), .008, X.mat("ckodo", "#2A1A12", .6)); X.cyl((x, .9, 2.58), .15, .13, X.mat("ckasa", "#FFF1CE", .6, 1.6), 32, .01, .05)
    X.light((-1.9, -2.8, 3.0), (0, .1, .9), 105, "#FFE6C2", 1.6); X.light((2.2, -2.2, 2.3), (0, .1, .9), 45, "#FFD9B0", 1.5); X.light((0, 1.4, 2.9), (0, .6, .9), 34, "#FFD9A0", 1.0)
def cafe_taku(R=.50):
    m = X.mat("ctaku", "#6A3A22", .4, coat=.4); X.cyl((0, 0, TOPM - .028), R + .03, .05, m, 96, .01); X.cyl((0, 0, TOPM - .001), R, .006, X.mat("nn#17805A", "#17805A", .95), 96); X.cyl((0, 0, .36), .05, .70, m, 32); X.cyl((0, 0, .02), .24, .04, m, 48, .01)
    for s in (1, 2, 3): p = Rz(s) @ V3((0, -.80, 0)); h = HIP_Z - SIT_DROP - .06; X.cyl(p + V3((0, 0, h - .02)), .18, .045, X.mat("cisu", "#2F6B62", .7), 48, .015); X.cyl(p + V3((0, 0, (h - .04) / 2)), .03, h - .04, m, 24); X.cyl(p + V3((0, 0, .012)), .15, .024, m, 32)
def sasshi(p, rot, k, hira=1.0):
    """薄い、英語の冊子（見開き）。左に PUNG・右に CHOW。字の向きは、手前から読める"""
    def f():
        kz, hy, s, a = X.mat("sasshi", "#F6ECD0", .85), X.mat("hyoushi", "#8C2F2A", .7), X.mat("sumi2", "#5A5048", .85), X.mat("aka_ji", "#A8342A", .7); W_, H_ = .78, 1.10
        for sd, tx in ((-1, "PUNG"), (1, "CHOW")):
            g = add(bpy.data.objects.new("men", None)); g.rotation_euler = (0, -sd * .10, 0); X.box((sd * (W_ / 2 + .012), 0, -.010), (W_ + .02, H_ + .03, .012), hy, bev=0, par=g); X.box((sd * W_ / 2, 0, .004), (W_, H_, .016), kz, bev=.002, par=g); TB3.FUDEJI(tx, (sd * W_ / 2, .36, .0135), .46, a, (0, 0, 0), g); rd = random.Random(5 + sd); [X.box((sd * W_ / 2 - .30 + l / 2, .17 - .088 * i, .0128), (l, .024, .0015), s, bev=0, par=g) for i, l in enumerate([rd.uniform(.46, .60) for _ in range(7)])]
    o = oku_(f, p, k)[0]; o.rotation_euler = rot; return o
def s_cafe(u):
    """カフェの3人。薄い英語の冊子をのぞいて、首をかしげる → 卓に牌がならんで、みんな笑顔"""
    t = u * SEC["cafe"]; A = S_("cafe", 2) - .10; KG.KIRI["cafe"] = A / SEC["cafe"]; cafe_heya(); cafe_taku(); g = lambda i: .010 * math.sin(t * 5 + i * 2)
    if t < A:
        v = t / A; suwa4(5, "cf1", 1, "worry", (.13, -.42, TOPM + .085), None, nod=.16, turn=-.42, lean=.18, tilt=.16 * smooth((t - .5) / .4)); suwa4(6, "cf2", 2, "worry", (.13, -.44, TOPM + .09), (-.13, -.44, TOPM + .09), nod=.20 + .03 * math.sin(t * 4), lean=.10); suwa4(7, "cf3", 3, "worry", None, (-.13, -.42, TOPM + .085), nod=.16, turn=.42, lean=.18, tilt=-.16 * smooth((t - .7) / .4))
        sasshi((0, .35, TOPM + .165), (.95, 0, math.pi), .21); mi((0, .24, 1.10), lerp(2.15, 1.98, v), 13, lerp(7, 3, v), 3.4); TB3.tobu(t, 3.6, (0, -.14, .22, 60, TB3.TH), (.55, .17, .28, 45, TB3.TH), (1.1, .16, .29, 40, TB3.TH), (9, .16, .29, 40, TB3.TH), tilt=.2, roll=.22 * smooth((t - .6) / .4), li=2.4); return
    t -= A; v = t / (SEC["cafe"] - A)
    for s in (1, 2, 3): [(lambda P, i: hai_t(f"ch{s}_{i}", "z5", P.x, P.y, TOPM + .002, 1.25, s * math.pi / 2))(Rz(s) @ V3(((i - 4) * .0335, -.270, 0)), i) for i in range(9)]      # 見えるのは、牌の背（竹）
    [hai_t(f"cm{i}", c, (i - 2) * .074, lerp(-.40, .0, smooth((t - .06 * i) / .34)), TOPM + .002, 2.0) for i, c in enumerate(("m1", "p5", "s1", "z6", "p1"))]
    suwa4(5, "cf1", 1, "joy", (.13, -.40 + g(1), TOPM + .09), None, nod=.08, turn=.15 * math.sin(t * 2)); suwa4(6, "cf2", 2, "joy", None, (-.13, -.40 - g(2), TOPM + .09), nod=.10); suwa4(7, "cf3", 3, "smile", (.13, -.40 + g(3), TOPM + .09), None, nod=.08, turn=-.15 * math.sin(t * 2 + 1)); mi((0, .18, 1.08), lerp(2.30, 2.08, smooth(v)), 15, lerp(-10, 2, v), 3.4); TB3.tobu(t, 3.8, (0, .17, .29, 45, TB3.TH), (.5, .46, .285, 20, TB3.TH), (9, .50, .285, 0, TB3.TH), tilt=.3, li=2.4)
# ================= 海をわたって、アメリカ =================
HY = {}
def heya_us(isu):
    """アメリカの明るい部屋（世界の麻雀と同じ物。1回だけ作って、しまっておく）"""
    if "us" not in HY: HY["us"] = SW.matomeru("us", SW.HEYA_F["us"], MOTO); HY["isu"] = SW.matomeru("isu_us", lambda: SW.isu3("us"), MOTO)
    vis(HY["us"], isu); vis(HY["isu"], isu); isu and SW.sora(*SW.SORA["us"], False)
def kakusu(): [vis(L, False) for L in HY.values()]
def s_america(u):
    """鳥が、東へ、海をわたる（中国からの光る道がのびる） → アメリカの部屋。3人が、台に牌をのせて打っている → 卓の上の、英語の説明書に寄る"""
    t = u * SEC["america"]; A, B_ = 1.18, S_("america", 2) - .06; KG.KIRI["america"] = (A / SEC["america"], B_ / SEC["america"])
    if t < A:
        kakusu(); v = smooth(t / (A - .02)); TB3.hosizora(); TB3.chikyu(); TB3.michi_("kita", 1, .0052); s_ = lerp(.30, 1.0, v); TB3.michi_("higashi", s_); lo, la = TB3.michi_g(TB3.MICHI["higashi"], s_); TB3.gtaiyo(lo, 32); g = smooth((t - A + .34) / .26); g > 0 and TB3.hata_g("us", .24 * max(.05, g), 1, t); TB3.gcam(lo - 6, la, 1.72, 15, 50, 2.0, 0); utsusu_(); TB3.tobu(t, .5, (0, .30, .33, 70, TB3.TH), (A, .44, .30, 72, TB3.TH), tilt=.7, li=10); return
    heya_us(t < B_)
    if t < B_:
        v = (t - A) / (B_ - A); k = SW.OK_["us"]; [SW.rakku(s, ("#F7D24A", "#3FA99B", "#F08A5A", "#E58CA6")[s]) for s in (1, 2, 3)]; [SW.te_rakku(s, ["z5"] * 13, k, SW.SE["us"]) for s in (1, 2, 3)]
        for j, (i, lk, s) in enumerate(((4, "us1", 1), (5, "us2", 2), (7, "us3", 3))): r = .010 * math.sin(t * 4 + j * 2); suwa4(i, lk, s, ("joy", "joy", "smile")[j], (.12, -.40 + r, TOPM + .035), (-.12, -.40 - r, TOPM + .035), nod=.08 + .02 * math.sin(t * 2.6 + j * 1.9), turn=(.10, 0, -.10)[j] + .08 * math.sin(t * 1.9 + j * 2.2))
        mi((0, .28, 1.24), lerp(2.20, 1.95, smooth(v)), 8, lerp(-6, 3, v), 3.3); TB3.tobu(t - A, 3.6, (0, -.14, .24, 60, TB3.TH), (.55, .24, .285, 45, TB3.TH), (9, .26, .28, 20, TB3.TH), tilt=.3); return
    v = (t - B_) / (SEC["america"] - B_); q = t - B_; X.box((0, 0, TOPM - .05), (4, 4, .1), X.mat("nn#17805A", "#17805A", .95), bev=0); KG.sora("#8ED0D8", "#F6E3C0", .8, False); X.light((-.6, -.7, TOPM + 1.1), (0, 0, TOPM), 9, "#FFF0D8", .4); X.light((.7, -.4, TOPM + .8), (0, 0, TOPM), 4, "#CFE6FF", .4); RL = .70      # 説明書が、落ちて開き始める秒
    mi((0, .035, TOPM + .03), lerp(.72, .66, smooth(v)), 58, lerp(-5, 3, v), 3.2, 11); utsuru_(); _, w, R = TB3.gamen(.5, .5, 1.2); P1 = V3((0, .10, TOPM + .075)); TB3.hakobu(q, .48, P1 + V3((0, .09, .16)), P1, lambda p, w_, s_: q < RL and TB3.hon_(p, R, w * 2.1, s_), ((-.05, 1.05, .10, -60, TB3.TH), (1.10, .30, .20, -35, TB3.TH), (9, .29, .21, -25, TB3.TH)), T=.22, li=2)
    if q >= RL: o = sasshi((0, -.02, TOPM + .020), (0, 0, .06 - .03 * v), .30); o.scale.x *= lerp(.10, 1, smooth((q - RL) / .26))
def utsusu_():
    """地球のカメラ（1＝地球の半径）を、人の世界のカメラへ、そのまま写す（世界の麻雀と同じ）"""
    c = sc.camera; d = c.data
    if c is not cam: bpy.context.view_layer.update(); cam.matrix_world = c.matrix_basis.copy(); cam_data.lens = d.lens; cam_data.sensor_width = d.sensor_width; cam_data.sensor_fit = d.sensor_fit; cam_data.shift_x = 0; cam_data.shift_y = d.shift_y; cam_data.dof.use_dof = False; cam_data.clip_start = .01; cam_data.clip_end = 80; sc.camera = cam
def utsuru_(): bpy.context.view_layer.update()
# ================= 締め =================
def s_owari(u):
    """締め: 4人が卓を囲んで笑う。鳥が飛んできて、4人の上で羽ばたき、おじぎする（検索窓の下・顔の上の、あいた所）"""
    kakusu(); t = u * SEC["ap_end"]; owari4(u); o_ = math.sin(math.pi * cl((t - 2.5) / .9)); TB3.tobu(t, 4.6, (0, -.14, .47, 70, .19), (.60, .22, .45, 60, .19), (1.10, .48, .425, 20, .19), (1.5, .50, .43, 0, .19), (9, .50, .43, 0, .19), pitch=.16 - .62 * o_)
FU.update(yuki=s_yuki, america=s_america, cafe=s_cafe, ap_end=s_owari)
_cafe, _yuki = s_cafe, s_yuki
FU.update(cafe=lambda u: (kakusu(), _cafe(u)), yuki=lambda u: (kakusu(), _yuki(u)))

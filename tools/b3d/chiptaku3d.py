# -*- coding: utf-8 -*-
"""「チップありの麻雀」の場面（2027-01-02 ユーザーの指定で作り直し。台本＝daihon.py の chip）。部品と卓の決まりは suwaru3d.py（雀荘の全自動卓・山136枚・河・王牌）をそのまま読む。人は chiptaku_hito.py
  bpyvenv/bin/python tools/b3d/hitoire.py --video chiptaku …（ふだんは $S/drn.sh などから）
決まり: 対局のとちゅうの本物の卓（捨て牌8枚ずつ・リーチ棒は台のみぞ・リーチの牌は横向き・ドラ表示牌）／チップは重ねたまま動かす（くずさない・空から降らせない）／点棒とチップは、いつもいっしょに渡す／大きさは1つ
アガリの形: 二三四萬・四赤五六筒・七八九索・七八九萬（八萬のカンチャン）・三索の頭。リーチ＋一発＋ツモ＋赤＋裏1＝5翻＝親の満貫（4,000点ずつ）。ロンなら4翻40符＝12,000点。裏ドラの表示牌は一萬 → 二萬が1枚"""
import os as _os
_f = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "suwaru3d.py"); _s = open(_f, encoding="utf-8").read(); _q = _s.index("\n#@@"); exec(compile(_s[:_q], "suwaru3d.py", "exec"))
KIRI.clear() if "KIRI" in globals() else None
SEC0.update(op=3.3, nani=2.5, kazo=4.1, tumo=3.5, ron=2.7, bai=4.2, yaku=2.8, lasu=3.2, naki=3.5, nijuu=2.2, owari=2.9, dare=4.1, ap_calc=1.3, ap_g=2.5, ap_rank=1.6, hyosho=4.0, ap_end=4.6)
# ---- 見える牌（4枚をこえない） ----
TE_A = ["m2", "m3", "m4", "p4", "p5r", "p6", "s7", "s8", "s9", "m7", "m9", "s3", "s3"]; TSUMO = "m8"; TE_AG = TE_A[:9] + ["m7", "m8", "m9", "s3", "s3"]
TE_Y = ["z5"] * 3 + ["z6"] * 3 + ["z7"] * 2 + ["m2", "m3", "m4", "p9", "p9"]; TSUMO_Y = "z7"
KAWA_ = {0: ["z2", "p1", "z1", "s1", "m6", "z4", "p2", "m1"], 1: ["z3", "z2", "s9", "p9", "m9", "s1", "p3", "z4"], 2: ["p1", "z1", "s4", "s9", "z3", "p8", "s6", "z1"], 3: ["z4", "s1", "p9", "z2", "m9", "p7", "s2", "z3"]}
DORA_, URA_ = "s5", "m1"
import collections as _c
_n = _c.Counter([x.rstrip("r") for x in TE_AG + sum(KAWA_.values(), []) + [DORA_, URA_]]); assert max(_n.values()) <= 4, _n
TEKI = [None]      # ロンの場面だけ、向かいの8枚目が八萬（ツモの場面で八萬が見えると、見逃しになる）
LED_R = (24000, 25000, 25000, 25000); LED_T, LED_RON, LED_Y = (37000, 21000, 21000, 21000), (37000, 25000, 13000, 25000), (73000, 9000, 9000, 9000)      # リーチ中・ツモのあと・ロンのあと・役満のあと（リーチ棒は、自分にもどる）
assert sum(LED_R) == 99000 and all(sum(x) == 100000 for x in (LED_T, LED_RON, LED_Y))
DECK[(0, 7, 1)] = DORA_; NB = 86      # もう取られた牌の数（配牌53＋8巡）
# ---- まん中の台（リーチ棒のみぞ） ----
RI = [()]
def chuo(e, sais=(4, 5), up=0.0, hane=None, tag=""):
    c = add(bpy.data.objects.new("chuo" + tag, None)); c.parent = e; d = TK.dai([(x, y, r, (v, *TM.SAI_[v])) for (x, y, r), v in zip(((-.018, .004, .35), (.019, -.006, -.30)), sais)], .0225, riichi=RI[0]); d.parent = c; d.scale = (10,) * 3; [setattr(o, "name", tag + f"r{len(RI[0])}" + o.name) for o in [d, *d.children_recursive]]; return c
# ---- チップ ----
CR, CH = .245, .046
def _chipme():
    k = "chipme"
    if k not in X3._T:
        m1, m2 = mat("chipA", "#D8382E", .34, coat=.3), mat("chipW", "#FBF6EA", .4, coat=.2); n = 48; top = [(0, CH), (.13, CH), (.24, CH), (.42, CH), (.52, CH), (.575, CH - .003), (.655, CH - .003), (.72, CH), (.95, CH), (1, CH - .009)]; P = [(CR * r, z) for r, z in top] + [(CR * r, CH - z) for r, z in reversed(top)]; V = [(r * math.cos(TAU * a / n), r * math.sin(TAU * a / n), z - CH / 2) for r, z in P for a in range(n)]; F, M = [], []; L = len(top)
        for j in range(len(P) - 1):
            for a in range(n): b = (a + 1) % n; F.append((j * n + a, (j + 1) * n + a, (j + 1) * n + b, j * n + b)); q = min(j, 2 * L - 2 - j); M.append(1 if (a % 6 in (0, 1) and q >= 7) or q in (0, 5) else 0)
        me = bpy.data.meshes.new(k); me.from_pydata(V, [], F); [me.materials.append(x) for x in (m1, m2)]; [setattr(p, "material_index", i) for p, i in zip(me.polygons, M)]; [setattr(p, "use_smooth", abs(p.normal.z) < .9) for p in me.polygons]; me.update(); X3._T[k] = me
    return X3._T[k]
CI_ = [0]
def chips(p, n, seed=0, q=1.0):
    """重ねたチップ n 枚（p＝いちばん下の、面の上）。q＜1＝いちばん上の1枚が、上から乗るとちゅう"""
    for i in range(n): r = random.Random(seed * 97 + i); o = add(bpy.data.objects.new(f"chip{CI_[0]:03d}", _chipme())); CI_[0] += 1; o.location = V3(p) + V3((r.uniform(-.008, .008), r.uniform(-.008, .008), CH * (i + .5) + .0006 * i + (.35 * (1 - q) ** 2 if i == n - 1 else 0))); o.rotation_euler = (0, 0, r.uniform(0, 6))
RET = ((2.62, -3.25), (3.14, -3.25), (2.88, -2.79))
def mochi(s, n, hi=10):
    """席 s の人の、手持ちのチップ（右手の前。hi 枚ずつの束）"""
    for j in range((n + hi - 1) // hi): x, y = RET[j]; chips(W_(s, (x, y, 0)), min(hi, n - j * hi), 40 + s * 5 + j)
def ten(s, p, L, yaw=0.0, n="tn", dz=0.0):
    """点棒を、横にならべて置く（L＝額の並び。席 s から見て横向き）"""
    for i, v in enumerate(L): o = bo(v, V3(p) + W_(s, (0, (i - (len(L) - 1) / 2) * -.125, .034 + dz)), 1.0, (0, 0, s * PI / 2 + yaw), f=1.15); o.name = f"{n}{s}_{i}"; [setattr(c, "name", f"{n}{s}_{i}_{k}") for k, c in enumerate(list(o.children))]
# ---- 対局のとちゅうの卓 ----
def hi_(P, col="#FFD24A", k=1.0, n="hi"):
    """牌の下からもれる光のふち（今、数えている牌）"""
    if k <= .02: return
    o = box((0, 0, 0), (.245 * (1 + .30 * k), .345 * (1 + .22 * k), .02), mat("hikaru" + col, col, .5, 3.0), bev=.008); o.location = P[0] - V3((0, 0, TT / 2 - .006)); o.rotation_euler = (0, 0, P[2]); o.name = n
def te(codes, op=1.0, last=None, lq=1.0, hop=None, lp=None):
    """自分の手牌。op＝倒れた割合・last＝アガリ牌（少しはなす）・hop＝{番号: 高さ}"""
    hop = hop or {}; N = len(codes)
    for i, c in enumerate(codes):
        A = te_hai(0, i, N); B = pose(0, (i - (N - 1) / 2) * .250 - .06, -HY, TT / 2 + .002, 0); P = mix(A, B, op, .10) if op < 1 else B; T(c, (P[0] + V3((0, 0, hop.get(i, 0))), P[1], P[2]), f"te{i}")
    if last: x = ((N - 1) / 2 + 1) * .250 + .07; A = pose(0, x, -HY, TL / 2, PI / 2); B = pose(0, x, -HY, TT / 2 + .002, 0); P = lp or (mix(A, B, op, .10) if op < 1 else B); T(last, (P[0] + V3((0, 0, hop.get("l", 0))), P[1], P[2]), "tel")
def riichi_p(): P = kawa(0, 7); return (P[0] + V3((.05, 0, 0)), P[1], P[2] + PI / 2)
def sute(riichi=True, hop=0.0, nasi=(), n=8):
    """4人の捨て牌。自分の8枚目は、リーチの横向き"""
    for s in range(4):
        for i, c in enumerate(KAWA_[s][:n]):
            if (s, i) in nasi: continue
            if (s, i) == (2, 7) and TEKI[0]: c = TEKI[0]
            P = riichi_p() if riichi and (s, i) == (0, 7) else kawa(s, i); T(c, (P[0] + V3((0, 0, .002 + (hop if (s, i) == (0, 7) else 0))), P[1], P[2]), f"kw{s}_{i}")
def ura_p(q):
    """裏ドラの表示牌: ドラ表示牌の下から、河の側へ出て、表になる"""
    A = st(0, 7, 0); B = pose(0, 2 * PX, -2.13, TT / 2 + .002, 0); return mix(A, B, q, .30)
def taku(op=1.0, ri=True, ura=0.0, te_=None, last=TSUMO, nasi=(), led=(25000,) * 4, hop=None, khop=0.0, S=1.0, k=1.0, hito=True, lp=None, yama_=True, ten_=None):
    """対局のとちゅうの卓。op＝手牌の倒れた割合"""
    CI_[0] = 0; RI[0] = (0,) if ri else (); ba("shin", S, k, led=led, kicha=0); skip = set(HIKU[:NB]) | ({(0, 7, 0), (0, 7, 1)} if ura > 0 else set()); yama_ and yamas(skip, 1.0, 1.0, 1.0)
    if ura > 0: P = st(0, 7, 1, WL, 1.0); T(DORA_, (P[0] - V3((0, 0, TT * es(ura, .35, .85))), 0, P[2]), "dora_"); T(URA_, ura_p(ura), "ura")      # 下の牌を抜いたら、ドラ表示牌は、下の段へおりる
    sute(ri, khop, nasi); te(te_ or TE_A, op, last, hop=hop, lp=lp)
    for s in (1, 2, 3): [T("z5", te_hai(s, n), f"th{s}_{n}") for n in range(13)]
# ---- 渡す所（席から見た場所）と、もらう所 ----
SC, ST = (1.92, -1.98), (1.08, -2.02)      # チップの束・点棒
UKE = lambda j: V3((-1.78 + .56 * j, -2.72, 0)); UKET = lambda j: V3((-1.22, -2.22, .078 * j))      # 自分の山の、あいた左半分
MAN, RON12, YAKU16 = (1000,) * 4, (10000, 1000, 1000), (10000, 5000, 1000)
def watasu(t, seki, n, L, t_de, t_ku, maisu=None, kazu_=True):
    """seki の人が、点棒 L と、チップ n 枚の束を前に出し（t_de）、いっしょに手もとへ（t_ku）。maisu(t)→(今の枚数, 乗りかけ) で、束が1枚ずつ高くなる"""
    for j, s in enumerate(seki):
        a = es(t, t_de - .30, t_de); m, mq = (n, 1.0) if maisu is None else maisu(t); b = es(t, t_ku + .16 * j, t_ku + .52 + .16 * j)
        h = lambda p, q, hh: p.lerp(q, b) + V3((0, 0, hh * math.sin(PI * b)))
        if a > .02:
            d = W_(s, (0, -.95 * (1 - a), 0)) + V3((0, 0, (.95 if s == 1 else .25) * math.sin(PI * min(1, a * 1.08)) if a < .925 else 0)); m > 0 and chips(h(W_(s, (*SC, 0)) + d, UKE(j), 1.8), m, 70 + j, mq); p = h(W_(s, (*ST, 0)) + d, UKET(j), .8)
            o0 = set(bpy.data.objects); ten(s, (0, 0, 0), L, 0, "tn"); e = add(bpy.data.objects.new(f"tenoya{s}", None)); [setattr(o, "parent", e) for o in set(bpy.data.objects) - o0 - {e} if o.parent is None]; w = ((4 - s) % 4) * PI / 2; w = w - TAU if w > PI else w; e.location = p; e.rotation_euler = (0, 0, w * b)      # 手もとでは、自分から見て横向きにそろう
        if t < t_ku + .02 + .16 * j:
            w = es(t, t_de - .45, t_de - .22) * (1 - es(t, t_ku - .22, t_ku)); [ude(s, lerp(x0, x1, w), lerp(-3.9, -2.62 - .95 * (1 - a), w), lerp(.30, .30, w), f"hd{s}{sd}", sd) for sd, x0, x1 in ((1, 1.2, 1.95), (-1, -1.2, .75))]
        else: [ude(s, sd * 1.2, -3.95, .30, f"hd{s}{sd}", sd) for sd in (1, -1)]
        if kazu_ and m > 0 and a > .9 and b < .05: maru(str(m), W_(s, (*SC, 0)) + V3((0, 0, CH * m + .42)), .30, None, f"kz{s}", 1.0 + .35 * (1 - mq), "#C2352B")
    for s in (1, 2, 3):
        if s not in seki: [ude(s, sd * 1.2, -4.1, .30, f"hd{s}{sd}", sd) for sd in (1, -1)]
def fueru(ts, t):
    """ts＝1枚ずつ乗る秒 → (枚数, 乗りかけ)"""
    m = sum(t >= x - .16 for x in ts); return (m, cl((t - ts[m - 1] + .16) / .16) if m else 1.0)
# ---- 場面 ----
ZEN_K = lambda w=10.6, y=-.35, el=52, az=0: kam((0, y, 0), w, el, az)
def s_op(u=.5):
    """リーチ棒のある卓。ツモった八萬を置く → 手牌が倒れる → 3人が、点棒とチップを同時に出す → 手もとへ"""
    t = u * L_("op"); a = V_("op", 1, 1.09); b = a + .16; TEKI[0] = None; x = 7 * .250 + .07; q = es(t, .30, a); src = W_(1, (2.05, -WL, .50)); P = pose(0, x, -HY, TL / 2, PI / 2); op = es(t, b, b + .26); k = es(t, a + .30, a + .95)
    taku(op, led=LED_T if t > a + 1.20 + .16 * 2 + .50 else LED_R, last=TSUMO, lp=None if op > 0 else (src.lerp(P[0], q) + V3((0, 0, .9 * math.sin(PI * q) * (1 - .4 * q) + .16 * (1 - smooth((t - a + .12) / .12)) * (t > .3))), PI / 2, 0)); [mochi(s, 20 if s == 0 or t < a + .50 else 17) for s in range(4)]
    watasu(t, (2, 3, 1), 3, MAN, a + .78, a + 1.20)
    if t < b + .1: h = P[0] if q >= 1 else src.lerp(P[0], q) + V3((0, 0, .9 * math.sin(PI * q) * (1 - .4 * q))); ude(0, h.x + .06, h.y - .32, h.z + .18 + .5 * es(t, a + .02, b + .1), "mite", 1)
    kam((lerp(.35, 0, k), lerp(-2.35, -.35, k), 0), lerp(4.9 - .25 * t, 9.2, k), lerp(46, 52, k), lerp(-10, 0, k))
def s_nani(u=.5):
    """手もとの寄り: 点棒の束と、チップの束。点数 → チップ の順に、はねる"""
    t = u * L_("nani"); yori(); TEKI[0] = None; taku(led=LED_T); a, b = V_("nani", 1, .68), V_("nani", 2, 1.84); h1, h2 = (.16 * math.sin(PI * sg(t, x, x + .30)) for x in (a, b - .25))
    for j in range(3): chips(UKE(j) + V3((0, 0, h2)), 3, 70 + j); ten(0, UKET(j) + V3((0, 0, h1)), MAN, 0, f"tn{j}")
    moji("点数", (.10, -1.86, .22), .21, None, "tl", POP(t - a, .14), "#FFFFFF"); moji("チップ", (.16, -2.66, .22), .21, None, "cl", POP(t - .12, .14), "#FF9C8C"); kam((-.95, -2.48, .05), 3.15 - .25 * smooth(u), 35, lerp(-12, 6, smooth(u)))
def s_kazo(u=.5):
    """倒した手牌の上で、1つずつ数える: リーチの横向きの牌（一発）→ 赤五筒 → 裏ドラがめくれて二萬。右のチップの束が、1枚ずつ高くなる"""
    t = u * L_("kazo"); yori(); J = [V_("kazo", i, d) for i, d in enumerate((.1, 1.26, 2.42, 3.25))]; T3 = [J[0] + .30, J[1] + .30, J[2] + .42]; H = lambda i: .15 * math.sin(PI * sg(t, T3[i] - .12, T3[i] + .22)); q = es(t, J[2] - .10, J[2] + .28); TEKI[0] = None
    taku(led=LED_R, ura=max(.001, q), hop={4: H(1), 0: H(2)}, khop=H(0)); g = [POP(t - x + .06, .14) for x in T3]; P0 = riichi_p(); hi_((P0[0], 0, P0[2]), k=g[0], n="h0"); hi_(pose(0, (4 - 6) * .250 - .06, -HY, TT / 2, 0), "#FF6A5A", g[1], "h1"); hi_(ura_p(1), k=g[2], n="h2"); hi_(pose(0, (0 - 6) * .250 - .06, -HY, TT / 2, 0), k=g[2], n="h3")
    m, mq = fueru(T3, t); C = V3((-1.28, -2.36, 0)); m and chips(C, m, 70, mq); m and maru(str(m), C + V3((-.56, 0, .12)), .23, None, "kz", 1 + .4 * (1 - mq) + .25 * math.sin(PI * sg(t, J[3], J[3] + .3)), "#C2352B")
    moji("一発", P0[0] + V3((.10, -.40, .06)), .20, None, "l0", g[0], "#FFE27A"); moji("赤牌", (-.56, -3.56, .10), .20, None, "l1", g[1], "#FF9C8C"); moji("裏ドラ", (2 * PX + .02, -1.72, .10), .20, None, "l2", g[2], "#FFE27A")
    e = smooth(t / L_("kazo")); kam((lerp(.03, .08, e), -2.58, 0), lerp(4.15, 3.95, e), 44, lerp(-5, 4, e))
def s_tumo(u=.5):
    """3人の前のチップが、同時に 1 → 2 → 3枚 → 点棒といっしょに、一気に手もとへ"""
    t = u * L_("tumo"); a, b, c = V_("tumo", 1, .65), V_("tumo", 2, 1.63), V_("tumo", 3, 2.34); TEKI[0] = None; TS = (a + .25, a + .62, a + .99); taku(ura=1.0, led=LED_T if t > c - .02 + .82 else LED_R); [mochi(s, 20 - (fueru(TS, t)[0] if s else 0)) for s in range(4)]; watasu(t, (2, 3, 1), 3, MAN, .50, c - .02, lambda x: fueru(TS, x)); e = es(t, c + .05, c + .75)
    kam((lerp(0, -.95, e), lerp(.10, -2.40, e), 0), lerp(9.0, 3.5, e), lerp(54, 34, e), lerp(3, -8, e))
def s_ron(u=.5):
    """向かいの人の捨て牌で、ロン。その人だけが、12,000点と、チップ3枚"""
    t = u * L_("ron"); a, c = V_("ron", 1, .62), V_("ron", 2, 1.40); TS = (a + .18, a + .38, a + .58); TEKI[0] = "m8"; taku(ura=1.0, led=LED_RON if t > c + .12 + .5 else LED_R, nasi={(2, 7), (3, 7)} if t > .30 else {(3, 7)}); [mochi(s, 20 - (fueru(TS, t)[0] if s == 2 else 0)) for s in range(4)]; watasu(t, (2,), 3, RON12, .52, c + .12, lambda x: fueru(TS, x)); e = es(t, c + .1, c + .8)
    kam((lerp(0, -1.1, e), lerp(.10, -2.40, e), 0), lerp(8.8, 3.3, e), lerp(54, 34, e), lerp(-3, -6, e))
BAI_T = lambda: [V_("bai", 2, 2.3) - .42 + .36 * i for i in range(3)]      # ツモの3人の束が、積み上がる秒（clip_chip.py の jikan と同じ）
def s_bai(u=.5):
    """高さくらべ: 左＝ロン（1人分・3枚）、右＝ツモ（3人分が1つずつ積み上がって9枚）。大きさは、どちらも同じ1.6倍"""
    t = u * L_("bai"); yori(); TEKI[0] = None; CI_[0] = 0; RI[0] = (); ba("shin", led=(25000,) * 4, kicha=0); K = 1.6; Y0 = -2.55; kin = mat("kinB", "#F2C23C", .3, .5)
    def taba(x, y, z, sd, n):
        o0 = set(bpy.data.objects); chips((0, 0, 0), 3, sd); e = add(bpy.data.objects.new(n, None)); [setattr(o, "parent", e) for o in set(bpy.data.objects) - o0 - {e} if o.parent is None]; e.location = (x, y, z); e.scale = (K,) * 3
    HB = (CH * 3 + .0018) * K; XR, XT = -.78, .78
    for x in (XR, XT): cyl((x, Y0, .008), CR * K * 1.28, .016, mat("zaraB", "#14503A", .7), 64, .004).name = f"zr{x}"
    q = es(t, .25, .62); q > .01 and taba(lerp(-.30, XR, q), lerp(1.2, Y0, q), .016 + 1.1 * math.sin(PI * q), 31, "rb")
    for i, (T0, (x0, y0)) in enumerate(zip(BAI_T(), ((-3.0, -.6), (.3, 1.4), (3.2, -.6)))):
        q = es(t, T0 - .34, T0); zt = .016 + (HB + .014) * i
        if q > .01: taba(lerp(x0, XT, q), lerp(y0, Y0, q), zt + 1.0 * math.sin(PI * q) * (1 - .3 * q), 41 + i, f"tb{i}"); i and q >= 1 and setattr(cyl((XT, Y0, zt - .007), CR * K * 1.03, .016, kin, 64, .003), "name", f"ks{i}")
    moji("ロン 1人から", (XR, Y0 - .62, .05), .20, None, "lr", POP(t - .15, .14), "#FFFFFF"); moji("ツモ 3人から", (XT, Y0 - .62, .05), .20, None, "lt", POP(t - .30, .14), "#FFE27A"); n = sum(t >= T0 for T0 in BAI_T())
    t > .62 and maru("3", (XR, Y0, .016 + HB + .30), .22, None, "nr", POP(t - .62, .14), "#C2352B"); n and maru(str(3 * n), (XT, Y0, .016 + (HB + .014) * n + .30), .22 + .035 * (n - 1), None, "nt", POP(t - BAI_T()[n - 1], .14), "#C2352B")
    e = smooth(u); kam((0, -2.40, .34), lerp(3.15, 2.95, e), 29, lerp(-5, 4, e))
def s_yaku(u=.5):
    """大三元のツモ。3人の前のチップが、1 → 5枚まで増えて、一気に手もとへ"""
    t = u * L_("yaku"); b, c = V_("yaku", 1, .96), V_("yaku", 2, 1.55); TEKI[0] = None; TS = [.46 + .19 * i for i in range(5)]; taku(ri=False, te_=TE_Y, last=TSUMO_Y, led=LED_Y if t > c + .02 + .82 else (25000,) * 4); [mochi(s, 20 - (fueru(TS, t)[0] if s else 0)) for s in range(4)]; watasu(t, (2, 3, 1), 5, YAKU16, .36, c + .02, lambda x: fueru(TS, x)); e = es(t, c + .1, c + .8)
    kam((lerp(0, -.35, e), lerp(.10, -2.50, e), 0), lerp(9.0, 4.0, e), lerp(54, 34, e), lerp(-4, 5, e))
def narabe(M, **k): TEKI[0] = None; taku(op=0.0, ri=False, last=None, **k); [mochi(s, n, 12) for s, n in enumerate(M)]
MAI = (29, 13, 34, 4); LED4 = (31000, 38900, 3300, 26800); assert sum(MAI) == 80 and sum(LED4) == 100000
def s_lasu(u=.5):
    """向かいの、れん。点数は4位。手もとには、チップの束が3本"""
    t = u * L_("lasu"); narabe(MAI, led=LED4); up = es(t, V_("lasu", 3, 2.40) - .1, V_("lasu", 3, 2.40) + .25); [ude(2, lerp(sd * 1.2, sd * 2.0, up), lerp(-3.8, -4.5, up), lerp(.30, 2.6, up), f"rh{sd}", sd) for sd in (1, -1)]
    e = es(t, .2, 1.6); kam((lerp(-.3, -1.1, e), lerp(3.9, 3.7, e), lerp(1.5, 1.2, e)), lerp(5.6, 6.2, e), lerp(16, 24, e), lerp(-6, 8, smooth(u)))
def s_naki(u=.5):
    """鳴いた赤五萬が、左右に2つ。左はチップが1枚増える。右は、出かけて、もどる"""
    t = u * L_("naki"); yori(); a, b = V_("naki", 2, 1.68), V_("naki", 3, 2.43); CI_[0] = 0; RI[0] = (); ba("shin", led=(25000,) * 4, kicha=0); yamas(set(HIKU[:68]), 1.0, 1.0, 1.0, seki=(1, 2, 3)); [T("z5", te_hai(s, n), f"th{s}_{n}") for s in (1, 2, 3) for n in range(13)]; [[T(c, (P[0] + V3((0, 0, .002)), P[1], P[2]), f"kw{s}_{i}") for i, c in enumerate(KAWA_[s][:5]) for P in (kawa(s, i),)] for s in (1, 2, 3)]
    for j, x0 in enumerate((-.98, .98)):
        for i, (c, dx, yw) in enumerate(((("m5", "p5")[j], -.30, 0), (("m5r", "p5r")[j], 0, PI / 2), (("m5", "p5")[j], .30, 0))): hp = .12 * math.sin(PI * sg(t, .95 + .03 * j, 1.30 + .03 * j)) * (i == 1); T(c, (V3((x0 + dx, -2.35 - (.045 if yw else 0), TT / 2 + .002 + hp)), 0, yw), f"pn{j}{i}"); i == 1 and hi_((V3((x0 + dx, -2.395, TT / 2)), 0, yw), "#FF6A5A", POP(t - .95, .15), f"hh{j}")
    q = es(t, a + .05, a + .40); w = math.sin(PI * sg(t, b + .05, b + .75)) ; q > .01 and chips(V3((lerp(-1.95, -.98, q), -1.80, 0)), 1, 3); w > .01 and chips(V3((lerp(1.95, 1.20, w), -1.80, 0)), 1, 4)
    moji("もらえる", (-.98, -2.90, .1), .25, None, "ok", POP(t - a - .12, .14), "#8CF0B4"); moji("もらえない", (.98, -2.90, .1), .25, None, "ng", POP(t - b - .12, .14), "#FF9C8C"); kam((0, -2.22, 0), 3.95 - .2 * smooth(u), 54, lerp(-1.5, 1.5, smooth(u)))
def s_nijuu(u=.5):
    """対局の始まり。4人の右手の前に、20枚ずつ"""
    t = u * L_("nijuu"); CI_[0] = 0; RI[0] = (); ba("shin", led=(25000,) * 4, kicha=0); yamas(); [mochi(s, 20) for s in range(4)]; [ude(s, sd * 1.2, -3.95, .30, f"hd{s}{sd}", sd) for s in (1, 2, 3) for sd in (1, -1)]; b = V_("nijuu", 1, 1.31)
    for j, s in enumerate((0, 1, 2, 3)): moji("20枚", W_(s, (2.55, -2.72, .9)), .44, None, f"n{s}", POP(t - b + .25 - .08 * j, .14), "#FFE27A")
    ZEN_K(9.3 - .3 * smooth(u), .05, 54, lerp(-5, 4, smooth(u)))
def s_owari(u=.5):
    """4人の増えた分・減った分。＋9 −7 ＋14 −16（合わせて0）"""
    t = u * L_("owari"); narabe(MAI, led=LED4); [ude(s, sd * 1.2, -3.95, .30, f"hd{s}{sd}", sd) for s in (1, 2, 3) for sd in (1, -1)]; a, b = V_("owari", 1, .66), V_("owari", 2, 1.38)
    for s, n in enumerate(MAI): d = n - 20; moji(f"{'＋' if d > 0 else '－'}{abs(d)}枚", W_(s, (2.45, -2.62, 1.0)), .46, None, f"n{s}", POP(t - (a if d > 0 else b) - .06 * s, .14), "#FFE27A" if d > 0 else "#9CD8FF")
    ZEN_K(9.3 - .3 * smooth(u), .05, 54, lerp(5, -4, smooth(u)))
def s_dare(u=.5):
    """右の、たくみ（スコア1位）→ 向かいの、れん（チップ1位）→ 3人"""
    t = u * L_("dare"); a, b = V_("dare", 1, 1.32) - .05, V_("dare", 2, 2.08) - .05; KIRI["dare"] = (a / L_("dare"), b / L_("dare")); narabe(MAI, led=LED4); [ude(s, sd * 1.2, -3.95, .30, f"hd{s}{sd}", sd) for s in (1, 2, 3) for sd in (1, -1)]
    if t < a: kam((3.9, .1, 1.5), 5.6 - .3 * t, 16, -58)
    elif t < b: kam((-.6, 3.9, 1.4), 5.4 - .3 * (t - a), 18, -6)
    else: ZEN_K(9.5 - .2 * (t - b), .5, 44)
def app_(k, d=0.0):
    def f(u=.5): narabe(MAI, led=LED4); [ude(s, sd * 1.2, -3.95, .30 + .05 * math.sin(u * 9 + s + sd), f"hd{s}{sd}", sd) for s in (1, 2, 3) for sd in (1, -1)]; ZEN_K(9.5 - .2 * u - d, .35, 47)
    return f
RK_ = .46
def s_ap_rank(u=.5):
    """前半はスマホのうしろ。後半は、自分（もも）へ、3人が拍手"""
    t = u * L_("ap_rank"); narabe(MAI, led=LED4); p = .22 * abs(math.sin(t * 9))
    if u < RK_: [ude(s, sd * 1.2, -3.95, .30, f"hd{s}{sd}", sd) for s in (1, 2, 3) for sd in (1, -1)]
    else: [ude(s, sd * (.25 + p), -4.0, 1.5, f"hd{s}{sd}", sd) for s in (1, 2, 3) for sd in (1, -1)]
    ZEN_K(9.3, .35, 47)
#@@
SH = dict(op=s_op, nani=s_nani, kazo=s_kazo, tumo=s_tumo, ron=s_ron, bai=s_bai, yaku=s_yaku, lasu=s_lasu, naki=s_naki, nijuu=s_nijuu, owari=s_owari, dare=s_dare, ap_calc=app_("ap_calc"), ap_g=app_("ap_g", .2), ap_rank=s_ap_rank, hyosho=app_("ap_calc"), ap_end=app_("ap_calc"))
if __name__ == "__main__": main(SH, {})

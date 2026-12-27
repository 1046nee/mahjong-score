# -*- coding: utf-8 -*-
"""「麻雀牌ができるまで」の、**卓と人のいる場面**（始めの op の前半・te・agari・harau・top・nyu）。shinkah3d.py --video hai の時に読まれる（店 mise・人・手・卓 taku_ は、shinkah3d.py と hitob3d.py の物）。粉・型・磁石などの場面は hai3d.py。
2026-12-27 ユーザーの指定: 卓の奥（向かいの人・店）と手前（点数の表示・点棒箱・側面）を、ちゃんと見せる。**点棒箱の本数と、もらった点棒の本数が、分かるようにする**
長さは m。席 s（0＝自分・1＝右・2＝向かい・3＝左）。seki(s, x, y, z)＝席から見た場所"""
KOKUSHI = ("m1", "m9", "p1", "p9", "s1", "s9", "z1", "z2", "z3", "z4", "z5", "z6", "z6"); w_ = TWm * 1.012
MIGI_H = "z7"      # 右はしに置く、アガリ牌
PTS0, PTS1 = (18600, 31400, 27800, 22200), (50600, 15400, 19800, 14200)      # 自分・右（親）・向かい・左。親が16,000点・ほかの2人が8,000点ずつ払う
HYO = tuple((q[0], q[1] + q[2] / 2 - TM.TK.WIN_V) for q in TM.TK.SCORE_AT)      # 側面の座標での、点数の数字の真ん中（自分・右・向かい・左）
BOX0 = TM.TK.tenbo.kazu(PTS0[0]); MORAU = ((1, (10000, 5000, 1000)), (2, (5000, 1000, 1000, 1000)), (3, (5000, 1000, 1000, 1000)))      # だれから・何の点棒を
assert sum(sum(L) for _, L in MORAU) == PTS1[0] - PTS0[0] == 32000 and TM.TK.tenbo.goukei(BOX0) == PTS0[0]
def kawa_():
    rd = random.Random(8); Y = [c for c in [f"{x}{i}" for x in "mps" for i in range(2, 9)] for _ in range(4)] + [f"z{i}" for i in (1, 2, 3, 4, 5) for _ in range(2)] + ["m1", "p9", "s1", "p1"]; Y.remove("s6"); rd.shuffle(Y); return [[Y.pop() for _ in range(n)] for n in (8, 9, 9, 9)]
KAWA = kawa_()
def ba(led=None, hiku=False):
    """対局の途中の卓: 山・王牌・ドラ・4人の捨て牌・ほか3人の手牌・自分の点棒箱（中身は、自分で置く）。hiku＝引く1枚が、まだ山にある。返す: 自分の側面"""
    r, B = taku_(led=led or PTS0); kara_(B); bpy.context.view_layer.update(); e = next(o for o in bpy.data.objects if o.name.startswith("tslpkt0") and not o.hide_render); bpy.data.batch_remove([o for o in bpy.data.objects if o.name.startswith("tboxkt") and o.name[7:8] in ("s", "d")])
    for r_, L in ((0, range(12)), (3, range(5, 17))):
        for i in L:
            wan = r_ == 3 and i < 12; x = (i - 8) * w_ - (.010 if wan else 0)
            for j in (0, 1):
                if r_ == 0 and j == 1 and i == 11 and not hiku: continue
                dora = wan and i == 7 and j == 1; hai(f"ya{r_}_{i}_{j}", "s6" if dora else "z5", seki(r_, x, -.262, TTm * (j + .5)), (0 if dora else math.pi, 0, r_ * math.pi / 2))
    for r_, L in enumerate(KAWA):
        rd = random.Random(20 + r_)
        for i, c in enumerate(L): hai(f"ka{r_}_{i}", c, seki(r_, (i % 6 - 2.5) * w_, -.150 - (i // 6) * TLm * 1.02, TTm / 2), (0, 0, r_ * math.pi / 2 + rd.uniform(-.02, .02)))
    [tatteru(s, 13) for s in (1, 2, 3)]; return e
def te_narabu(taoshi=lambda i: 0.0, migi=None):
    """自分の13枚。taoshi(i)＝0 立っている 〜 1 前へたおれて、表が上。migi＝右に置く「中」の (高さ, たおれ)"""
    for i, c in enumerate(KOKUSHI + ((MIGI_H,) if migi else ())):
        k, z = (taoshi(i), 0.0) if i < 13 else (migi[1], migi[0]); a = k * math.pi / 2; cy, cz = -TTm / 2, TLm / 2; y, zz = cy * math.cos(a) + cz * math.sin(a), -cy * math.sin(a) + cz * math.cos(a); hai(f"mi{i}", c, seki(0, (i - 6.5) * w_ + (.010 if i == 13 else 0), -.334 + TTm / 2 + y, zz + z), (math.pi / 2 - a, 0, 0))
def hako(e, n5, oku=()):
    """自分の点棒箱に、n5＝(赤, 黄, 青, 緑, 白) 本。左のしきりは赤と黄"""
    PTW.update({f"su{i}": e.matrix_world @ V3((x, y, 0)) for i, (x, y) in enumerate(HYO)}); PTW.update({f"narabi{v}": seki(0, x + (.050 if v == 1000 else 0), -.386, .01) for v, (x, _) in NARA.items()}); d = {}; L = [(v, s) for v, n, s in zip((10000, 5000, 1000, 500, 100), n5, (0, 0, 1, 2, 3)) for _ in range(n)]
    for i, (v, s) in enumerate(L): k = d.get(s, 0); d[s] = k + 1; o = bo_(f"hk{i}", v, .078, 1.2); o.location = TM.TK.bou_iti(s, k); o.parent = e
    return d
def aite(face, H=None, nod=(0, .06, .04, .06), t=0.0, yo=(0, .05, .05, .05)):
    """ほかの3人"""
    for i in (1, 2, 3): g = .006 * math.sin(t * 4 + i * 2); mae_isu(i, i, "00", face(i), (H or {}).get(i) or (te_(.14 + g, -.40, .03), te_(-.14 - g, -.40, .03)), lean=.10, yoru=yo[i], nod=nod[i], turn=.05 * math.sin(t * 1.3 + i * 2))
MEC = (((.012, -.90, 1.40), (.005, -.17, .78), 46), ((.010, -.85, 1.32), (.006, -.235, .80), 47))
def hiku_(e):
    """山の1枚を引いて、目の前でめくる（e＝0〜1）。返す: 牌の場所・進み2つ"""
    a, b = nami_(sg(e, 0, .62)), nami_(sg(e, .52, 1)); p = V3((3 * w_, -.262, TTm * 1.5)).lerp(V3((.002, -.555, .300)), a) + V3((0, 0, .055 * math.sin(math.pi * a))); c = V3(MEC[0][0]) - V3((0, 0, T0_)); d = (c - p).normalized(); th = lerp_(-math.pi / 2, math.atan2(d.z, -d.y), b); hai("hiku", "z7", seki(0, *p), (math.pi / 2 - th, 0, 0), lerp_(1, 1.65, a)); return p, a, b
def jibun_te():
    """自分は、右手だけを映す（左手・足は、点棒箱をかくすので映さない）"""
    jibun(0); legs(0, False); vis([x for x in UDE0 if x.name in UDE0N], False)
SODE_M = (.235, -1.03, .10)      # 袖の、画面の外の端（卓の面から。カメラのすぐ下）
def yokeru(e, names, d, ma=.0008):
    """手（nagaude の写し）が牌に**めりこまないように**、向き d へ、ふれる所まで動かす（2026-12-27 ユーザーの指摘「牌が手の中を貫通している」）。names＝牌の名前。ma＝指が沈んでよい深さ"""
    import numpy as np
    bpy.context.view_layer.update(); V = []
    for o in e.children:
        if o.type != "MESH" or o.name.startswith("nagasode"): continue
        q = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", q); M = np.array(o.matrix_world); V.append(q.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    V = np.concatenate(V); d = np.array(V3(d).normalized()); T = []
    for n in names:
        t = bpy.data.objects.get(n)
        if t: M = np.array(t.matrix_world.inverted()); b = np.array(t.bound_box); k = np.array(t.matrix_world.to_scale()); T.append((M, (b.max(0) + b.min(0)) / 2, (b.max(0) - b.min(0)) / 2 - ma / k))
    naka = lambda s: any((np.abs((V + d * s) @ M[:3, :3].T + M[:3, 3] - c) < h).all(1).any() for M, c, h in T)
    if not naka(0): return 0.0
    lo, hi = 0.0, next((s for s in np.arange(.004, .125, .004) if not naka(s)), .125); lo = max(0, hi - .004)
    for _ in range(9): m = (lo + hi) / 2; lo, hi = (m, hi) if naka(m) else (lo, m)
    e.location = e.location + V3(d) * hi; return hi
def migite(p, a, b, u):
    """引く手（右手）。手は、牌からはなれない・めりこまない（上からつまむ → 右から持つ → 右のうしろから支える）"""
    mae_isu(0, 0, "00", "n", (te_(.22, -.42, .04), te_(-.24, -.44, .03)), lean=.20, yoru=.05); jibun_te(); e = nagaude(p + V3((.014, -.018, .024)).lerp(V3((.046, -.014, -.022)), a).lerp(V3((.030, -.004, -.046)), b), SODE_M); s_ = yokeru(e, ("hiku", "ya0_11_0", "ya0_11_1", "ya0_10_1"), V3((.45, -.10, .90)).lerp(V3((1, -.15, -.10)), min(1, a * 1.6)).lerp(V3((.80, .36, -.48)), b)); os.environ.get("YOKE") and print("よけた", round(u, 3), round(s_ * 1000, 1), "mm", flush=True)
def s_h_op(u):
    t = u * 1.40; mise("00", 8.2); e = ba(hiku=u < .10); hako(e, BOX0); te_narabu(); E = max(0, min(1, (u - .10) / .84)); aite(lambda i: "n", t=t)
    if E > 0: p, a, b = hiku_(E)
    else: p, a, b = V3((3 * w_, -.262, TTm * 1.5 + .05 * (1 - u / .10))), 0, 0
    migite(p, a, b, u); cam2(*MEC, nami_(u), 7)
def s_h_te(u):
    t = u * 2.95; mise("00", 8.2); E = max(0, min(1, (u - .06) / .70)); e = ba(hiku=E <= 0); hako(e, BOX0); te_narabu(); aite(lambda i: "n", t=t); p, a, b = hiku_(E); migite(p, a, b, u); X.point(seki(0, 0, p.y - .10, p.z + .06), .25 * b + .5 * nami_(sg(u, .62, .82)), "#FFC860", .03); cam2(*MEC, nami_(min(1, u / .85)), 7)
AGC = (MEC[1], ((0, -.86, 1.50), (0, -.12, .79), 46))
def s_h_agari(u):
    """「中」を右はしに置く → 13枚が、左から順に、ぱたぱたと開く → ほかの3人がおどろく"""
    t = u * 1.80; mise("00", 8.2); e = ba(); hako(e, BOX0); o_ = nami_(sg(t, 0, .20)); k = lambda i: (lambda q: 1.0 if q >= 1 else q * q)(sg(t, .32 + .030 * i, .54 + .030 * i)); h_ = .010 * abs(math.sin(math.pi * sg(t, .30, .54))) * (1 - sg(t, .30, .54)); te_narabu(k, (.09 * (1 - o_) ** 1.6 + h_, k(13)))
    m = nami_(sg(t, .55, .85)); aite(lambda i: "n" if t < .50 else "wow", {i: tuple(te_(s_ * .14, -.40, .03).lerp(V3((s_ * .25, -.70, 1.30)), m) for s_ in (1, -1)) for i in (1, 2, 3)}, t=t)
    n = nami_(sg(t, .18, .50)); x = 6.5 * w_ + .010; n < 1 and (mae_isu(0, 0, "00", "n", (te_(.22, -.42, .04), te_(-.24, -.44, .03)), lean=.20, yoru=.05), jibun_te(), yokeru(nagaude(V3((x + .010, -.345, .050 + .09 * (1 - o_))).lerp(V3((.36, -1.00, .12)), n), V3(SODE_M).lerp(V3((.42, -1.35, .10)), n)), ("mi13", "mi12"), (1, -.1, .15))); r = sg(t, .62, 1.52)
    if r > 0: KG.fuchi(seki(0, 0, -.28, .006), .03 + .46 * nami_(r) ** .8, X.mat("kin", "#FFC24A", .4, 6), .006 * (1 - r) + .0003, 90).name = "kinwa"
    cam2(*AGC, nami_(sg(t, .1, 1.7)), 8)
NARA = {10000: (-.150, 0), 5000: (-.050, 0), 1000: (.050, 0)}      # わくの手前の平らな所に、種類ごとに並べる場所（x・列）
def oku_iti():
    """もらった点棒が並ぶ場所（席0）: [(だれから, 何番目, 点, 場所)]"""
    d, o = {}, []
    for s, L in MORAU:
        for i, v in enumerate(L): k = d.get(v, 0); d[v] = k + 1; x = NARA[v][0] + (.100 if k >= 4 else 0); o.append((s, i, v, V3((x, -.386 - (k % 4) * .0125, .0045))))
    return o
OKU = oku_iti(); HAC = (AGC[1], ((0, -1.02, 1.30), (0, -.335, .775), 58))
HAT = {1: .35, 2: 1.50, 3: 1.70}      # 点棒を出す秒（親 → ほかの2人）
def s_h_harau(u):
    """親（右の人）が 10,000・5,000・1,000点棒を1本ずつ、ほかの2人が 5,000点棒1本と1,000点棒3本ずつ出す → 自分の前のわくの上に、種類ごとに並ぶ"""
    t = u * HAD; mise("00", 8.2); e = ba(); hako(e, BOX0); te_narabu(lambda i: 1.0, (0, 1.0)); H = {}
    for s in (1, 2, 3): m = nami_(sg(t, HAT.get(s, 99) - .30, HAT.get(s, 99))) * (1 - nami_(sg(t, HAT.get(s, 99) + .75, HAT.get(s, 99) + 1.15))); H[s] = (te_(.14, -.40, .03).lerp(te_(.05, -.30, .06), m), te_(-.14, -.40, .03))
    for n, (s, i, v, q) in enumerate(OKU):
        f = sg(t, HAT[s] + .14 * i, HAT[s] + .14 * i + .62)
        if f <= 0: continue
        a = seki(s, .05, -.27, .05); b = seki(0, *q); g = nami_(f); p = a.lerp(b, g) + V3((0, 0, .16 * math.sin(math.pi * g))); o = bo_(f"mo{n}", v, .078, 1.2); o.location = p; o.rotation_euler = (3 * math.pi * (1 - g) * (1 if n % 2 else -1) * (f < 1), 0, (s * math.pi / 2) * (1 - g))
    aite(lambda i: "worry" if i in dict(MORAU) else "n", H, t=t); cam2(*HAC, nami_(sg(t, .1, 1.6)), 9)
TOC = (HAC[1], ((0, -1.13, 1.10), (0, -.470, .700), 80)); NYC = ((0, -1.14, 1.10), (0, -.485, .640), 64)
def ten_(q): P_ = {s: sum(L) for s, L in MORAU}; d = [-round(P_.get(s, 0) * q / 100) * 100 for s in (1, 2, 3)]; return (PTS0[0] - sum(d), *[a + b for a, b in zip(PTS0[1:], d)])
def s_h_top(u):
    """並んだ点棒が、点棒箱のしきりへ、順に入る → 表示の数字が、18,600 → 50,600 へ増える。カメラは、表示と点棒箱へ寄る"""
    t = u * TOD; mise("00", 8.2); q = nami_(sg(t, .45, 1.55)); e = ba(ten_(q)); d = hako(e, BOX0); te_narabu(lambda i: 1.0, (0, 1.0)); bpy.context.view_layer.update(); M = e.matrix_world
    for n, (s, i, v, p0) in enumerate(sorted(OKU, key=lambda z: -z[2])):
        k = {10000: 0, 5000: 0, 1000: 1}[v]; j = d.get(k, 0); d[k] = j + 1; f = nami_(sg(t, .20 + .085 * n, .62 + .085 * n)); a = seki(0, *p0); b = M @ TM.TK.bou_iti(k, j); o = bo_(f"mo{n}", v, .078, 1.2); o.location = a.lerp(b, f) + V3((0, -.02 * math.sin(math.pi * f), .055 * math.sin(math.pi * f))); o.rotation_euler = (M.to_euler().x * f, 0, 0)
    aite(lambda i: "worry" if i in dict(MORAU) else "n", t=t); X.point(M @ V3((0, .048, .10)), .12 + .30 * math.sin(math.pi * sg(t, .45, 1.8)), "#FF7A4A", .05); cam2(*TOC, nami_(sg(t, .0, 1.3)), 9)
def s_h_nyu(u):
    """top のつづき。カメラが下を向いて、点数の表示と点棒箱が、画面の上へ → 下に、スマホが出る（clip_hai.py）"""
    t = u * 3.94; mise("00", 8.2); e = ba(PTS1); hako(e, tuple(a + b for a, b in zip(BOX0, [sum(L.count(v) for _, L in MORAU) for v in (10000, 5000, 1000, 500, 100)]))); te_narabu(lambda i: 1.0, (0, 1.0)); aite(lambda i: "n", t=t); bpy.context.view_layer.update(); X.point(e.matrix_world @ V3((0, .048, .10)), .12, "#FF7A4A", .05); cam2(TOC[1], NYC, nami_(sg(t, 0, .55)), 10)
HAD, TOD = 3.95, 2.36      # harau・top の長さ（秒。rt.json）
BA.clear(); BA.update(op=s_h_op, te=s_h_te, agari=s_h_agari, harau=s_h_harau, top=s_h_top, nyu=s_h_nyu)
SAGE_H = dict(op=.16, te=.16, agari=lambda u: lerp_(.16, .10, nami_(u)), harau=lambda u: lerp_(.10, .02, nami_(sg(u, .02, .36))), top=lambda u: lerp_(.02, 0, nami_(sg(u, 0, .5))), nyu=lambda u: lerp_(0, -.415, nami_(sg(u * 3.94, 0, .55))))      # 絵を下げる量（題名が、向かいの人の顔にかからないように）

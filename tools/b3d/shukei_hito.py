# -*- coding: utf-8 -*-
"""「麻雀の集計係あるある」の場面（hitoire.py --video shukei が読む）。台本＝daihon_an.py の shukei。長さは m。
人: 集計係＝2（紫の服・めがね）。友達＝0（青緑）・1（黄）・3（緑）。部屋は、suwaru3d.py の友達の家（こたつ）を借りる。物の場面は、色のスタジオ"""
SW = yomu("suwaru3d"); SW.SH = {}; SW.KIRI = {"op": (2.05 / 4.70, 3.37 / 4.70)}; EXPO = {}; TB_.sc = sc; nm_ = lambda x: x * x * (3 - 2 * x); sg_ = lambda t, a, b: max(0.0, min(1.0, (t - a) / (b - a))); es = lambda t, a, b: nm_(sg_(t, a, b)); KAMI_L, KAMI_W = .30, .22
T_S = dict(op=4.70, a1=2.23, a2=2.39, a3=2.49, a4=1.97, a5=2.06, a6=2.28, a7=2.23, ochi=2.28, ap_end=4.91)      # 作った時の、場面の長さ（秒）
def mj(tx, p, h, col="#FFFFFF", e=1.0, rot=(math.pi / 2, 0, 0), par=None, n=None):
    """3Dの字。h＝字の高さ（m）"""
    o = TB_.ji(tx, (0, 0, 0), h * 2.3, col, e, rot); o.location = V3(p); o.parent = par; o.name = n or "mj_" + tx; return o
def hk(p, s, c, r=.10, rot=(0, 0, 0), par=None, n="hk", rough=.55, e=0): o = X.box((0, 0, 0), s, X.mat("hk" + c + str(e), c, rough, e) if e else X.mat("hk" + c, c, rough), rot, r * min(s), par); o.location = V3(p); o.name = n; return o
def kara(n, p=(0, 0, 0), rot=(0, 0, 0), par=None): o = add(bpy.data.objects.new(n, None)); o.location = V3(p); o.rotation_euler = rot; o.parent = par; return o
def heya(pais="yama", yoru=0.0):
    """友達の家。卓の面は TOPM"""
    def f():
        e = add(bpy.data.objects.new("heya", None)); SW.ie(e, yoru); SW.akari((1, 0, 0)); [setattr(o, "parent", e) for o in []]
        if pais == "bara": [setattr(X.tile(SW.DECK[SW.POS[k]], P[0], (0 if k % 3 == 0 else math.pi, 0, P[2])), "name", f"ba{k}") for k, P in enumerate(SW.bara(0)) if abs(P[0].x) + abs(P[0].y) > 1.0 or P[0].y > .4]
        if pais == "yama": SW.yamas()
    oku_(f, (0, 0, TOPM), .1)
SEKI = {0: 0, 1: 1, 2: 2, 3: 3}
def kotatsu(kao, te={}, turn={}, nod={}, seki=(0, 1, 2, 3), lean=.10):
    for s in seki: suwaraseru(s, s, kao[s], te.get(s, {}), lean, -.02 if s else -.08, True, turn.get(s, 0.0), nod.get(s, .05))
def dentaku(p, k=1.0, rot=(0, 0, 0), tx="0", par=None, n="dt", hikari=None):
    """電卓（たて .15m × よこ .10m が k=1）。面が上（+z）・字の上が +y。hikari＝光るボタン（列, 段）"""
    e = kara(n, p, rot, par); e.scale = (k,) * 3; hk((0, 0, 0), (.100, .150, .014), "#2F3A44", .30, par=e, n=n + "b"); hk((0, .047, .0075), (.084, .034, .004), "#C9D8BE", .2, par=e, n=n + "g"); o = mj(tx, (.036, .047, .0100), .020, "#1C2A22", 0, (0, 0, 0), e, n + "tx"); o.data.align_x = "RIGHT"
    for j, L in enumerate(("789÷", "456×", "123−", "0.C+")):
        for i, c in enumerate(L):
            col = "#E75620" if c == "C" else "#177083" if i == 3 else "#F2F0E8"; on = hikari == (i, j); hk((-.0315 + .021 * i, .012 - .023 * j, .0085 - (.003 if on else 0)), (.017, .018, .007), col, .25, par=e, n=f"{n}k{i}{j}", e=1.5 if on else 0); mj(c, (-.0315 + .021 * i, .012 - .023 * j, .0124 - (.003 if on else 0)), .0095, "#FFFFFF" if col != "#F2F0E8" else "#27323A", 0, (0, 0, 0), e, f"{n}t{i}{j}")
    return e
def hyo(p, rot=(0, 0, 0), k=1.0, n="hyo"):
    """手書きのスコア表の紙"""
    e = kara(n, p, rot); o = add(bpy.data.objects.new(n + "p", me_)); o.parent = e; o.scale = (k,) * 3; return e
FUKU = (("家の服", None), ("会社の服", ("#24344E", "#F4F6F7")), ("学生服", ("#17191D", "#17191D")), ("ゆかた", ("#3A6EA5", "#F2EFE4")))      # (名前, (体と袖の色, えりの色))
def kigae(i, k, C=None):
    """人 i の服を着がえさせる（形はそのまま、色と、ネクタイ・ボタン・帯だけ）。毎コマ、始めに nugu() で元へもどす"""
    B = PEOPLE[NM[i]]["body"]; f = FUKU[k][1]
    if not f: return
    L = [(B["torso"], f[0]), (B["collar"], f[1])] + [(B[s][q], f[0]) for s in "RL" for q in ("ua", "eb", "shd", "slv")]
    for o, c in L:
        for x in _kids(o):
            for sl in x.material_slots:
                if sl.material and not sl.material.name.startswith(("skin", "hada")): sl.link = "OBJECT"; sl.material = X.mat("fk" + c, c, .75); KIGAE.append(sl)
    T_ = B["torso"]; d = T_.dimensions; w, h, z = d.x, d.z, 0; y = d.y / 2 / max(1e-6, T_.scale.y) if False else None
    def tuke(p, s, c, n, rot=(0, 0, 0)): o = hk(p, s, c, .3, rot, T_, n, .5); return o
    e = V3([abs(v[a]) for a, v in ((0, T_.bound_box[6]), (1, T_.bound_box[6]), (2, T_.bound_box[6]))]); Y = e.y + .004
    if k == 1: tuke((0, Y, e.z * .10), (.040, .012, e.z * 1.25), "#C9403A", "nek"); tuke((0, Y + .002, e.z * .78), (.050, .016, .040), "#C9403A", "nek2"); [tuke((s * .050, Y - .001, e.z * .45), (.055, .008, e.z * .9), "#F4F6F7", f"shatu{s}", (0, s * .22, 0)) for s in (-1, 1)]
    if k == 2: [setattr(X.tama((0, Y, e.z * (.62 - .42 * j)), .014, X.mat("kinb", "#F0B93A", .25, metal=.8), (1, 1, 1), T_), "name", f"btn{j}") for j in range(4)]
    if k == 3: tuke((0, 0, -e.z * .30), (e.x * 2.06, e.y * 2.08, e.z * .42), "#E0A21E", "obi"); [tuke((s * .035, Y, e.z * .52), (.034, .010, e.z * .95), "#F2EFE4", f"eri{s}", (0, s * .42, 0)) for s in (-1, 1)]; rd = random.Random(3); [tuke((rd.uniform(-.85, .85) * e.x, Y - .002, e.z * rd.uniform(.0, .85)), (.018, .006, .018), "#DCEBF5", f"gara{j}", (0, .78, 0)) for j in range(9)]
KIGAE = []
def nugu():
    for s in KIGAE:
        try: s.link = "DATA"
        except ReferenceError: pass
    KIGAE.clear()
KT4 = (0, .5, 1.0, 1.5, 2.0)      # 早がわりの秒（家の服 → 会社 → 学生 → ゆかた → 家の服）
def bara_dentaku(P, q, t):
    """電卓が、手の中で、ふた・ボタンの板・基板・歯車・ばねに分かれる。q＝開き"""
    e = kara("bdt", P, (.50, .10, math.pi + .35 * math.sin(t * 1.6))); k = 1.55; z = lambda a: a * .125 * q
    hk((0, 0, z(-.35)), (.155, .232, .012), "#2F3A44", .30, par=e, n="bd0"); hk((0, 0, z(.15)), (.140, .215, .006), "#1F6B4A", .2, par=e, n="bd1"); rd = random.Random(2); [hk((rd.uniform(-.055, .055), rd.uniform(-.09, .09), z(.15) + .006), (rd.uniform(.012, .03), rd.uniform(.012, .03), .010), ("#20262C", "#C9862E", "#D9DEE0")[j % 3], .2, par=e, n=f"bc{j}") for j in range(14)]
    g = dentaku((0, 0, z(1.75)), k, (0, 0, 0), "0", e, "bdf")
    if q > .1:
        for j, (x, y, r, n_, c, s) in enumerate(((-.030, .045, .036, 12, "#F2B544", 1), (.034, .012, .032, 11, "#E75620", -1), (-.022, -.045, .040, 13, "#2FA7B8", 1))): a = kara(f"hgk{j}", (x, y, z(.85)), (math.pi / 2, 0, 0), e); a.scale = (.1 * q,) * 3; K0_().haguruma(r * 10, n_, c, (0, 0, 0), s * t * 2.4, a, f"hgs{j}", .08)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m = X.mat("bane", "#D5DDE0", .25, metal=.9); o = hibi([(sx * .062 + .010 * math.cos(v * 38), sy * .095 + .010 * math.sin(v * 38), lerp_(z(-.30), z(1.65), v)) for v in np.linspace(0, 1, 60)], m, .0022); o.parent = e
_K0 = {}
def K0_():
    if "m" not in _K0: _K0["m"] = yomu("kiroku3d")
    return _K0["m"]
def s_op(u):
    """同じ席のまま、集計係の服だけが 家 → 会社 → 学生 → ゆかた → 家 と変わる → 3人がいっせいに指さす → 空から電卓が落ちて、手の中で中身に分かれる"""
    t = u * T_S["op"]; heya("bara"); i = sum(t >= a for a in KT4) - 1; kigae(2, i % 4); A = 2.05; g = es(t, A, A + .24); P = V3((0, .52, TOPM + .16)); T1 = 3.02; f = sg_(t, T1 - .55, T1); z = 1.25 * (1 - f * f) + .05 * abs(math.sin(math.pi * sg_(t, T1, T1 + .2))); got = t > T1; w = es(t, T1 + .45, T1 + .95)
    te = {s: {1 if s != 3 else -1: (V3(Rz(s) @ V3((.12, -.52, TOPM + .06))).lerp(V3(Rz(s) @ V3(({0: .02, 1: -.0, 3: .0}[s] + (.13 if s == 1 else -.13 if s == 3 else .05), -.40, TOPM + .40 + .012 * math.sin(t * 13 + s)))), g))} for s in (0, 1, 3)}; te[2] = {1: V3((-.10 - .05 * w, .47, TOPM + .13)), -1: V3((.10 + .05 * w, .47, TOPM + .13))}
    b = t - KT4[i]; hane = .05 * math.exp(-9 * b) * math.sin(24 * b) if i else 0; kotatsu({0: "joy" if g > .5 else "smile", 1: "joy" if g > .5 else "smile", 2: "wow" if w > .3 else "worry" if t > T1 + .1 else "wow" if t > A + .1 else "smile", 3: "joy" if g > .5 else "smile"}, te, {1: .30 * g, 3: -.30 * g, 2: .10 * math.sin(t * 9) * (T1 + .1 < t < T1 + .5)}, {2: -.16 * es(t, A, A + .2) + .22 * es(t, T1 + .03, T1 + .28) - .18 * w + .06 + hane}, tuple(range(4)) if A <= t < T1 + .35 else (1, 2, 3))
    if t > T1 - .6 and w < .02: dentaku(P + V3((0, -.02, z)), 1.55, (.75 + 2.5 * (1 - f), .4 * (1 - f), math.pi + 1.6 * (1 - f)), n="dt0")
    if w >= .02: bara_dentaku(P + V3((0, -.27, -.075 * w + .008 * math.sin(t * 3))), w, t)
    if i and b < .35: a = b / .35; m = X.mat("kawaru", "#FFE27A", .5, 3); KG.fuchi(V3((0, .70, TOPM + .22)), .22 + .30 * a, m, .008 * (1 - a) + .0004, 48, (math.pi / 2, 0, 0))
    if got: a = sg_(t, T1, T1 + .38); m = X.mat("shogeki", "#FFE27A", .5, 3); [hibi([P + V3((math.cos(b_) * (.14 + .12 * a), -.04, math.sin(b_) * (.14 + .12 * a))), P + V3((math.cos(b_) * (.18 + .20 * a), -.04, math.sin(b_) * (.18 + .20 * a)))], m, .006 * (1 - a) + .0004) for b_ in np.linspace(.3, math.pi - .3, 7)]
    if t < A: miru((0, .46, TOPM + .20), .98 - .05 * t, 20, 10 - 6 * t)
    elif t < T1 + .35: miru((0, .16, TOPM + .16), 1.74 - .05 * (t - A), 40, 5 - 6 * (t - A))
    else: miru((0, .36, TOPM + .20), .88 - .05 * (t - T1), 22, -8 + 9 * (t - T1))
def s_a1(u):
    """集計係の頭の中。友達が止まっている間に、光る式が1つずつ出て、答えが出る"""
    t = u * T_S["a1"]; studio("#2B4A9A", "#0B1436", "#1A2A62", .75); a = .5 + .5 * math.sin(t * 7)
    for i, x, f in ((1, -.62, "joy"), (3, .62, "wow")): tatsu(i, x, .75, f, (FURU(1, 1.0), L0) if i == 1 else (R0, FURU(-1, 1.0)), FR + x * .1)      # 友達は、とちゅうの形で止まったまま
    tatsu(2, 0, -.35, "smile", (V3((.075 + .012 * math.sin(t * 9), -.555, 1.30)), L0), FR, .10 * math.sin(t * 2.5), -.04); motsu(2, enpitsu, "R", (0, .03, .03), 1.2, (-.3, .4, 0))
    for j, (tx, t0, c, x, z, h) in enumerate((("35.0", .25, "#FFFFFF", -.42, 2.02, .125), ("＋20.0", .62, "#7FE3FF", .36, 2.02, .125), ("55.0", 1.30, "#FFD45C", 0, 1.76, .19))):
        q = es(t, t0, t0 + .18)
        if q > .01: o = mj(tx, (x, -.45 - .02 * j, z + .02 * math.sin(t * 3 + j)), h, c, 2.2); o.scale = (q * (1 + .25 * math.sin(math.pi * sg_(t, t0, t0 + .30))),) * 3
    q = es(t, .95, 1.15); q > .01 and hibi([(-.62 * q, -.44, 1.905), (.62 * q, -.44, 1.905)], X.mat("sen_w", "#FFFFFF", .5, 2.5), .006)
    if t > 1.30: k = sg_(t, 1.30, 1.75); m = X.mat("hoshi", "#FFD45C", .5, 4); [X.tama((math.cos(b) * (.30 + .35 * k), -.45, 1.76 + math.sin(b) * (.16 + .20 * k)), .012 * (1 - k) + .0005, m) for b in np.linspace(0, math.tau, 13)[:-1]]
    cam_((lerp_(-.25, .10, nm_(u)), -5.0, 1.62), (0, -.2, 1.24), 104, 6)
def s_a2(u):
    """表が、1人ずつ手わたしで回って、こたつのふとんの下へ消える"""
    t = u * T_S["a2"]; heya("yama"); K = [(0, (0, .44)), (.55, (.42, .10)), (1.10, (.05, -.40)), (1.62, (-.42, .06)), (2.05, (-.60, -.10)), (2.30, (-.63, -.12))]; i = max(j for j, (a, _) in enumerate(K) if t >= a); a, p = K[i]; b, q = K[min(i + 1, len(K) - 1)]; k = es(t, a, b) if b > a else 1; x, y = lerp_(p[0], q[0], k), lerp_(p[1], q[1], k); z = TOPM + .13 + .09 * math.sin(math.pi * k) - .24 * es(t, 1.80, 2.22)
    P = V3((x, y, z)); g = 1 - es(t, 2.02, 2.28); g > .02 and hyo(P, (.25 * math.sin(t * 5), .5 * es(t, 1.8, 2.1), math.pi + 2.2 * u), .80 * (.3 + .7 * g)); near = lambda s: max(0, 1 - (V3(Rz(s).inverted() @ (P - V3((0, 0, P.z)))) - V3((0, -.42, 0))).length / .40)
    te = {s: {1: V3(Rz(s) @ V3((.10 - .04 * near(s), -.50 + .10 * near(s), TOPM + .05 + .10 * near(s))))} for s in range(4)}; L = {s: V3(Rz(s).inverted() @ P) for s in range(4)}; kie = t > 2.1
    kotatsu({0: "n", 1: "smile", 2: "wow" if kie else "n", 3: "n"}, te, {s: 0.0 if s == 0 else max(-.6, min(.6, -.8 * math.atan2(L[s].x, L[s].y + 1.0))) for s in range(4)}, {s: .10 for s in range(4)}); miru((0, .08, TOPM), 1.78, 52, -7 + 12 * u)
def s_a3(u):
    """マイナスを書く派と、書かない派。まん中の線の上で、1人が困る"""
    t = u * T_S["a3"]; studio("#B8572E", "#4A1E10", "#8E4428", .95, "#FFE2C0"); q = es(t, 0, .30); hk((0, -.30, .006), (.035, 2.6 * q + .01, .012), "#FFF3D0", .3, n="sen", e=1.6); n = .05 * abs(math.sin(t * 8))
    for i, x, tx, f in ((0, -.60, "-20.0", "n"), (3, .60, "20.0", "n")):
        s = -1 if x < 0 else 1; gi = es(t, .25, .55); H = V3((.02 * -s, -.62, .90 + .06 * gi)); tatsu(i, x - s * .06 * math.sin(t * 7) * gi * .4, -.35, "worry" if gi > .5 and int(t * 3 + (x > 0)) % 2 else f, (H + V3((.175, 0, 0)), H - V3((.175, 0, 0))), FR - s * .42, -s * .28, .05)
        e = kara(f"kami{i}", (0, -.66, .95 + .06 * gi), (-.12, 0, 0), RT(i)); hk((0, 0, 0), (.40, .012, .23), "#FFFDF4", .3, par=e, n=f"kami{i}p"); e.rotation_euler = (-.12, 0, math.pi) if False else (-.12, 0, 0); o = mj(tx, (0, -.0 + .012, 0), .115, "#C92F42" if tx[0] == "-" else "#177083", .15, (math.pi / 2, 0, math.pi), e, f"kami{i}t")
    tatsu(1, 0, .10, "worry", (V3((.16, -.52, 1.36)), V3((-.16, -.52, 1.36))), FR, .55 * math.sin(t * 5.2), .05); cam_((lerp_(.30, -.20, nm_(u)), -5.0, 1.50), (0, -.25, .80), 98, 7)
def kazu(tx, x, c, t, ph, ude=None):
    """数字の着ぐるみ: 大きな字に、目と足"""
    y = -.4; b = .05 * abs(math.sin(t * 6 + ph)); e = kara("kz" + tx, (x, y, .16 + b), (0, .06 * math.sin(t * 6 + ph), 0)); o = mj(tx, (0, 0, .36), .62, c, .08, par=e, n="kzj" + tx); o.data.extrude = .10; [X.bou((x + s * .07, y, .20 + b), (x + s * .075, y - .02, .02), .022, X.mat("kz_a", "#2B3138", .6)) for s in (-1, 1)]; [X.tama((x + s * .055, y - .16, .16 + b + .47), .044, X.mat("kz_w", "#FFFFFF", .3), (1, .6, 1.1)) for s in (-1, 1)]; [X.tama((x + s * .055 + .008 * math.sin(t * 4 + ph), y - .190, .16 + b + .465), .022, X.mat("kz_b", "#1B2226", .2)) for s in (-1, 1)]; return e
def s_a4(u):
    """1と7・0と6が、同じ色で並んで、見分けがつかない。1が腕を上げて、7のまねをする"""
    t = u * T_S["a4"]; studio("#3E7A5A", "#153626", "#2C5F46", .95); C = "#F2B23C"
    for j, (tx, x) in enumerate((("1", -.66), ("7", -.24), ("0", .24), ("6", .66))): e = kazu(tx, x, C, t, j * 1.3)
    q = es(t, .55, .80) * (1 - .25 * (.5 + .5 * math.sin(t * 9))); L = V3((-.72, -.42, .69 + .05 * abs(math.sin(t * 6)))); X.bou(L, L + V3((-.24 * math.cos(1.2 * (1 - q)), -.02, .02 * q - .24 * math.sin(1.2 * (1 - q)))), .040, X.mat("kz_ude", C, .5)); g = 1 - es(t, .5, .75)
    tatsu(2, 0, .75, "worry", (V3((.07, -.56, 1.34)), L0), FR, .30 * math.sin(t * 3.2), .22); [mj("？", (s * .42, .60, 1.84 + .03 * math.sin(t * 5 + s)), .34 * es(t, .30 + .2 * (s > 0), .55 + .2 * (s > 0)) + .001, "#FFD45C", 2) for s in (-1, 1)]; cam_((lerp_(-.35, .25, nm_(u)), -5.0, 1.36), (0, -.2, .84), 92, 7)
def s_a5(u):
    """大きな電卓の上。「−」をふもうとして「＋」にすべり、よりによって「C（全部消す）」にのる"""
    t = u * T_S["a5"]; studio("#4A5BA8", "#1A2150", "#34428A", 1.0); K = 11.0; bx = lambda i, j: V3(((-.0315 + .021 * i) * K, (.012 - .023 * j) * K, .012 * K)); pr = (3, 2) if .25 < t < .62 else (3, 3) if .85 < t < 1.15 else (2, 3) if t > 1.42 else None; tx = "1,250" if t < .30 else "1,250−" if t < .90 else "1,270" if t < 1.45 else "0"
    dentaku((0, 0, 0), K, (0, 0, 0), tx, n="dk", hikari=pr); A, B, C_ = bx(3, 2), bx(3, 3), bx(2, 3); f1, f2, f0 = es(t, .62, .88), es(t, 1.15, 1.44), sg_(t, 0, .26); p = A.lerp(B, f1).lerp(C_, f2); z = .45 * (1 - f0 * f0) + .10 * math.sin(math.pi * f1) + .16 * math.sin(math.pi * f2) - (.03 if pr else 0); w = math.sin(t * 22) * (f1 > 0) * (1 - es(t, 1.4, 1.7)); r = RT(2)
    up = es(t, .5, .8); tatsu(2, p.x, p.y, "wow" if t > .55 else "n", (V3((.24, -.70 + .05 * w, 1.10 + .30 * up)), V3((-.24, -.70 - .05 * w, 1.10 + .30 * up))), FR - .35, 0, .12); r.location.z += .012 * K + z * .8; r.scale = (r.scale[0] * .62,) * 3; r.location.z = .0145 * K + z * .8 - (0) + (r.location.z - (.012 * K + z * .8)) * .62
    if t > 1.45: k = sg_(t, 1.45, 1.9); m = X.mat("kie", "#FFFFFF", .5, 3); q = V3((.0, .047 * K, .02 * K)); [X.tama(q + V3((math.cos(b) * .75 * k, math.sin(b) * .28 * k, .15 + .3 * k)), .03 * (1 - k) + .001, m) for b in np.linspace(0, math.tau, 11)[:-1]]
    cam_((lerp_(-.9, -.4, nm_(u)), -3.7, 3.3), (.03, -.02, .36), 98, 9)
def s_a6(u):
    """てんびん。なぜか、ちょうど 10.0 だけ下がる"""
    t = u * T_S["a6"]; studio("#8A6A2E", "#3A2A10", "#6E5324", .95, "#FFE8C0"); g = es(t, .85, 1.15); a = (.05 * math.sin(t * 5) * (1 - g) + .24 * g + .03 * math.sin(t * 9) * math.exp(-3 * max(0, t - 1.1)) * g); br = "#D9A93A"; C = V3((0, -.35, 1.18)); hk((0, -.35, .05), (.42, .30, .10), br, .2, n="tb0", rough=.3); X.bou((0, -.35, .08), C, .026, X.mat("hk" + br, br, .3)); X.tama(C, .05, X.mat("hk" + br, br, .3)); d = V3((math.cos(a), 0, math.sin(a))); X.bou(C - d * .62, C + d * .62, .020, X.mat("hk" + br, br, .3))
    for s, tx, c in ((-1, "+10.0", "#C92F42"), (1, "0", "#177083")):
        E = C + d * .62 * s; P = E + V3((0, 0, -.46)); [X.bou(E, P + V3((q * .17, 0, 0)), .006, X.mat("himo", "#7A5A20", .6)) for q in (-1, 1)]; X.cyl(P, .21, .025, X.mat("hk" + br, br, .3), 48, .006)
        if s < 0: f = sg_(t, .45, .85); h = .9 * (1 - f * f); t > .45 and (hk(P + V3((0, 0, .125 + h)), (.32, .20, .22), c, .15, n="omori"), mj(tx, P + V3((0, -.112, .115 + h)), .098, "#FFFFFF", .8))
        [hk(P + V3((.05 * j - .05, 0, .02 + .016 * j)), (.20, .13, .010), "#FFFDF4", .3, (0, 0, .2 * j), n=f"kk{s}{j}") for j in range(3 if s > 0 else 0)]
    tatsu(2, -.0, .55, "worry" if t > .9 else "n", (V3((.05, -.56, 1.36)), L0), FR, -.25 * g, .12); y = es(t, 1.45, 1.75); tatsu(3, .92, -.05, "smile", (R0, V3((-.10, -.66, .86 + .16 * y))), FR + .75, .3, .15)
    cam_((lerp_(.25, -.15, nm_(u)), -5.1, 1.50), (.10, -.2, 1.00), 88, 7)
def s_a7(u):
    """1位の人に、手をついてお願いする。頭の上の数字が、そっと 10.0 減る"""
    t = u * T_S["a7"]; heya("yama"); n = 38.5 - 10 * es(t, 1.35, 1.75); kao = "joy" if t < .95 else "n" if t < 1.35 else "worry"; B = es(t, .10, .45)
    suwaraseru(1, 1, kao, {1: V3((.47, .10, TOPM + .05))}, .05, -.02, True, .55, .0); suwaraseru(2, 2, "worry", {1: V3((-.07, .46, TOPM + .035)), -1: V3((.07, .46, TOPM + .035))}, .05 + .22 * B, .06 * B, True, -.55 * B, .05 + .34 * B + .10 * abs(math.sin(t * 4)) * B); None
    hk((.40, .115, TOPM + .85 + .012 * math.sin(t * 4)), (.50, .02, .34), "#0E4350", .10, (-.35, 0, .25), n="ban1", e=.2); c = "#FFD45C" if t < 1.35 else "#FF8A5A"; o = mj(f"+{n:.1f}", (.40, .10, TOPM + .78 + .012 * math.sin(t * 4)), .15, c, 2.0, (math.pi / 2 - .35, 0, .25)); o.scale = (1 + .18 * math.sin(math.pi * sg_(t, 1.35, 1.8)),) * 3; mj("1位", (.40, .10, TOPM + .96 + .012 * math.sin(t * 4)), .095, "#FFFFFF", 1.6, (math.pi / 2 - .35, 0, .25))
    miru((.14, .22, TOPM + .26), 1.55 - .10 * u, 34, 14 - 8 * u)
def s_ochi(u):
    """対局のあと。集計係は、することがない。でも、右手だけが電卓を打つまねをしている"""
    t = u * T_S["ochi"]; heya("yama", .8); f = lambda q: abs(math.sin(t * 9 + q)); H = V3((-.12 + .035 * math.sin(t * 6.1), .47 + .02 * math.sin(t * 4.3), TOPM + .07 + .035 * f(0))); g = es(t, 1.25, 1.60); M = V3((.42, .30, TOPM + .06)).lerp(H + V3((.06, .02, .05)), g)
    kotatsu({0: "smile", 1: "joy", 2: "n" if t < 1.2 else "smile", 3: "smile"}, {2: {1: H, -1: V3((.12, .47, TOPM + .06))}, 1: {1: V3((.44, .24, TOPM + .05)).lerp(V3((.26, .34, TOPM + .13)), g)}}, {1: .35, 2: .30 * es(t, 1.1, 1.4), 3: -.25}, {2: .10}); X.tama(M, .034, X.mat("mikan", "#F28C28", .55), (1, 1, .82)); X.tama(M + V3((0, 0, .028)), .006, X.mat("heta", "#4E7A2E", .7)); [X.tama((-.18 + .07 * j, .10 + .04 * (j % 2), TOPM + .03), .034, X.mat("mikan", "#F28C28", .55), (1, 1, .82)) for j in range(3)]
    miru((0, .24, TOPM + .22), 1.62 - .10 * u, 36, -6 + 8 * u)
def s_end(u):
    """締め: 集計係の手には、みかん。電卓は、卓のすみで休んでいる"""
    a = u * 24; owari4(u, lambda C, T_: dentaku(C + V3((.20, -.31, T_ + .012)), .9, (0, 0, -.3), "0"), {2: (MOTU(1, a), FURU(-1, a + 1))}); motsu(2, lambda: (X.tama((0, 0, 0), .040, X.mat("mikan", "#F28C28", .55), (1, 1, .84)), X.tama((0, 0, .034), .007, X.mat("heta", "#4E7A2E", .7))), "R", (0, .03, .055), 1.0)
def kami_e(): return X.mat("kamiW", "#F7F3E6", .9)
def suma_(i, side="R", k=1.0): motsu(i, lambda: _KM(k), side, (0, .05, .05), 1.0, (-.45, 0, 0))
def _KM(k): X.box((0, 0, 0), (.074 * k, .009 * k, .150 * k), X.mat("sumaB", "#10181D", .2), bev=.004); X.box((0, .0048 * k, 0), (.068 * k, .0006, .142 * k), X.mat("sumaG", "#EAF4F2", .3, 1.4), bev=0)
def s_apcalc(u):
    """8つの困りごと（式・消えた表・マイナス・読めない字・電卓・10.0・お願い・灰色の写真）が、部屋を回って、卓の上のスマホへ吸いこまれる"""
    t = u * 1.49; heya("yama"); S = V3((0, .06, TOPM + .02)); kotatsu({0: "wow", 1: "wow", 2: "wow", 3: "wow"} if t < .9 else {s: "joy" for s in range(4)}, {2: {1: V3((-.13, .46, TOPM + .035)), -1: V3((.13, .46, TOPM + .035))}}, {1: .10 * math.sin(t * 5), 3: -.10 * math.sin(t * 5)}, {0: -.12, 1: -.12, 2: -.10, 3: -.12}, (1, 2, 3))
    q = kara("smo", S, (-.25, 0, 0)); hk((0, 0, 0), (.150, .300, .014), "#10181D", .12, par=q, n="smob"); hk((0, 0, .008), (.138, .288, .002), "#EAF4F2", .10, par=q, n="smog", e=1.6)
    L = (("35.0", "#FFD45C"), None, ("−", "#FF6A5A"), ("1？7？", "#FFFFFF"), "dt", ("10.0", "#FF6A5A"), ("-10.0", "#FFD45C"), "gr")
    for j, m in enumerate(L):
        w = sg_(t, .30 + .085 * j, .74 + .085 * j); w = w * w; g = es(t, .02 + .03 * j, .20 + .03 * j) * (1 - es(w, .82, 1)); a = math.tau * j / 8 + 1.1 * t + 2.5 * w; R = .46 * (1 - w); p = S + V3((R * math.cos(a), R * .75 * math.sin(a), lerp_(.34 + .05 * math.sin(t * 4 + j), .02, w)))
        if g < .02: continue
        if isinstance(m, tuple): o = mj(m[0], (0, 0, 0), .070, m[1], 1.6, (math.pi / 2 - .5, 0, 0)); o.location = p; o.scale = (g,) * 3
        elif m == "dt": o = dentaku(p, .85 * g, (.7, .2 * math.sin(t * 6), .3), "0", n="apd")
        else: o = hk((0, 0, 0), (.13, .17, .004), "#F7F3E6" if m is None else "#9AA3A3", .05, (.8, .3 * math.sin(t * 5 + j), .3 * j), None, f"apk{j}"); o.location = p; o.scale = V3(o.scale) * g
    fl = max(0, 1 - abs(t - 1.32) / .2); X.point(S + V3((0, -.05, .15)), 2 + 14 * fl, "#CFFFF0", .06); KG.fuchi(S + V3((0, 0, .02)), .10 + .35 * es(t, 1.2, 1.49), X.mat("sui", "#7FE8D0", .5, 4), .006 * (1 - es(t, 1.2, 1.49)) + .0003, 48)
    miru((0, .14, TOPM + .14), 1.24 - .06 * u, 36, -8 + 10 * u)
def s_apin(u):
    """4人の部屋をうしろに残して、手前のスマホ（画面は、クリップで重ねる）に3人分を入れる"""
    t = u * 3.09; heya("yama"); kotatsu({0: "smile", 1: "smile", 2: "wow" if t < 1.6 else "joy", 3: "joy" if t > 2.0 else "smile"}, {1: {1: V3((.40, .06, TOPM + .15 + .012 * math.sin(t * 11)))}, 2: {1: V3((-.13, .46, TOPM + .035)), -1: V3((.13, .46, TOPM + .035))}}, {1: .30, 3: -.30, 2: .15 * math.sin(t * 2)}, {2: .10, 1: .14, 3: .08}); suma_(1)
    miru((0, .30, TOPM + .22), 1.62 - .08 * u, 26, -5 + 8 * u)
def s_apmina(u):
    """4人が、自分のスマホを出す。同じ表が、4台に"""
    t = u * 3.26; heya("yama"); g = lambda j: es(t, .10 + .14 * j, .50 + .14 * j); b = lambda s: .012 * math.sin(t * 3 + s); Q = {0: V3((.13, -.46, TOPM + .06)), 1: V3((.47, .10, TOPM + .06)), 2: V3((-.10, .45, TOPM + .06)), 3: V3((-.47, .10, TOPM + .06))}; te_ = {s: {(-1 if s == 3 else 1): Q[s] + V3((0, 0, .14 * g(j) + b(s)))} for j, s in enumerate((2, 1, 3, 0))}
    kotatsu({0: "joy", 1: "joy", 2: "joy", 3: "joy"}, te_, {}, {0: .12, 1: .12, 2: .12, 3: .12}); [suma_(s, "L" if s == 3 else "R", 1.15) for s in (0, 1, 2, 3)]; miru((0, .10, TOPM + .20), 1.62, 40, 8 - 12 * u)
def s_a8(u):
    """（うしろの部屋）集計係が、スマホで表の写真を送る。画面は、クリップで重ねる"""
    t = u * 3.94; heya("yama"); hyo(V3((0, .355, TOPM + .004)), (0, 0, math.pi), .70); k = es(t, 2.6, 2.9); kotatsu({0: "smile" if k < .5 else "worry", 1: "smile" if k < .5 else "wow", 2: "smile" if k < .5 else "worry", 3: "smile" if k < .5 else "worry"}, {2: {1: V3((-.06, .43, TOPM + .15 + .01 * math.sin(t * 6))), -1: V3((.13, .46, TOPM + .035))}}, {1: .25, 3: -.25}, {2: .18, 1: .06, 3: .06}); suma_(2); miru((0, .30, TOPM + .22), 1.62 - .08 * u, 26, 5 - 8 * u)
_FU0 = dict(a8=s_a8, ap_calc=s_apcalc, ap_in=s_apin, ap_mina=s_apmina, op=s_op, a1=s_a1, a2=s_a2, a3=s_a3, a4=s_a4, a5=s_a5, a6=s_a6, a7=s_a7, ochi=s_ochi, ap_end=s_end)
FU.update({k: (lambda f: lambda u: (nugu(), f(u))[1])(f) for k, f in _FU0.items()})      # 着がえた服は、毎コマ始めに、元へもどす

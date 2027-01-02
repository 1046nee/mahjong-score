# -*- coding: utf-8 -*-
"""「麻雀の集計係あるある」の場面（hitoire.py --video shukei が読む）。台本＝daihon_an.py の shukei。長さは m。
人: 集計係＝2（紫の服・めがね）。友達＝1（黄・右）・3（緑・左）。**もう1人の友達（席0）は、見ている人**（手だけ。頭で卓をふさがない）。部屋は、suwaru3d.py の友達の家（こたつ。天板の裏の、緑のマット）を借りる
字の札は、3Dで作らずに、場所だけを .json の _moji に残す（clip_shukei.py が、くっきりした字で重ねる）。スマホは sumaho3d.py（画面の絵＝SUMAHO_DIR の sp_shukei.png。アプリの結果の画面）"""
SW = yomu("suwaru3d"); SW.SH = {}; SW.KIRI = {}; EXPO = {}; sc.render.resolution_x <= 360 and [setattr(sc.cycles, *q) for q in (("denoising_prefilter", "FAST"), ("denoising_quality", "BALANCED"))]; TB_.sc = sc; nm_ = lambda x: x * x * (3 - 2 * x); sg_ = lambda t, a, b: max(0.0, min(1.0, (t - a) / (b - a))); es = lambda t, a, b: nm_(sg_(t, a, b)); KAMI_L, KAMI_W = .30, .22
exec(compile(open(os.path.join(_D, "sumaho3d.py"), encoding="utf-8").read(), "sumaho3d.py", "exec"))
T_S = dict(op=4.46, a1=2.23, a2=2.60, a3=2.49, a4=2.1, a5=2.3, a6=3.64, a7=2.5, a8=3.75, ap_calc=1.25, ap_in=3.1, ap_mina=3.26, ochi=2.4, ap_end=4.91); SAY_T = {}      # 場面の長さ・言葉の始まり（秒）。声の表（--tl か SHUKEI_TL）から読む
for _f in (arg("--tl", ""), os.environ.get("SHUKEI_TL", "")):
    if _f and os.path.exists(_f):
        for _s in json.load(open(_f, encoding="utf-8")): T_S[_s["key"]] = _s["t"][1] - _s["t"][0]; SAY_T[_s["key"]] = [x[0] - _s["t"][0] for x in _s["say"]]
        break
def V_(k, j, d): return SAY_T[k][j] if k in SAY_T and j < len(SAY_T[k]) else d
MJ_ = []
def _utsu(p, r):
    from bpy_extras.object_utils import world_to_camera_view as wc
    c = V3(p); R_ = cam.matrix_world.to_3x3().col[0].normalized(); a, b = wc(sc, cam, c), wc(sc, cam, c + R_ * r); return a.x, 1 - a.y, b.x - a.x
def fd(tx, p, z, q=1.0, col="#FFFFFF", kd="ita"):
    """字の札（p＝世界の場所・z＝字の大きさ m）。kd＝ita（濃い板）・oita（だいだいの板）・maru（丸）"""
    if q > .03: MJ_.append((kd, tx, V3(p), z, q, col))
_heads = heads_
def heads_(): bpy.context.view_layer.update(); return {**_heads(), "_ph": sumaho_quads(sc, cam), "_moji": [[k, tx, *[round(v, 4) for v in _utsu(p, z)], round(q, 3), c] for k, tx, p, z, q, c in MJ_]}
POP = TB_.POP
def mj(tx, p, h, col="#FFFFFF", e=1.0, rot=(math.pi / 2, 0, 0), par=None, n=None):
    """3Dの字。h＝字の高さ（m）"""
    o = TB_.ji(tx, (0, 0, 0), h * 2.3, col, e, rot); o.location = V3(p); o.parent = par; o.name = n or "mj_" + tx; return o
def hk(p, s, c, r=.10, rot=(0, 0, 0), par=None, n="hk", rough=.55, e=0): o = X.box((0, 0, 0), s, X.mat("hk" + c + str(e), c, rough, e) if e else X.mat("hk" + c, c, rough), rot, r * min(s), par); o.location = V3(p); o.name = n; return o
def kara(n, p=(0, 0, 0), rot=(0, 0, 0), par=None): o = add(bpy.data.objects.new(n, None)); o.location = V3(p); o.rotation_euler = rot; o.parent = par; return o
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
def heya(pais="", yoru=0.0, hiza=0):
    """友達の家。卓の面は TOPM。pais: yama＝4つの山・sumi＝打ち終わって、四すみにまとめた牌・bara＝混ぜかけ"""
    def f():
        e = add(bpy.data.objects.new("heya", None)); SW.ie(e, yoru, hiza0=hiza); SW.akari((1, 0, 0))
        if pais == "bara": SW.TAG[0] = "b"; SW.simu("op", 1.0); SW.TAG[0] = ""
        if pais == "yama": SW.yamas()
        if pais == "sumi":
            for s in range(4): C = SW.W_(s, (-3.05, -3.1, 0)); [setattr(X.tile(SW.DECK[s, 1 + n % 17, n // 17], C + V3(((n % 6 - 2.5) * .2415, (n // 6 % 3 - 1) * .325, .085 + .17 * (n // 18))), (math.pi, 0, 0)), "name", f"sm{s}_{n}") for n in range(34)]
    oku_(f, (0, 0, TOPM), .1)
def kotatsu(kao, te={}, turn={}, nod={}, seki=(1, 2, 3), lean=.08, yoru=.03):
    """3人を座らせる。手を出していない時は、天板のふちに手を置く"""
    for s in seki: suwaraseru(s, s, kao[s], {**{sd: V3(Rz(s) @ V3((sd * .14, -.405, TOPM + .032))) for sd in (1, -1)}, **te.get(s, {})}, lean, yoru, True, turn.get(s, 0.0), nod.get(s, .05))
def te_(p, n="te", side=1, k=1.0, yaw=0.0, pitch=0.0, s=0, roll=0.0):
    """手だけ（見ている人＝席0の手。s＝2 なら集計係の袖）。p＝手の場所（世界）"""
    def f():
        o = SW.SODE
        if s: SW.SODE = (o[s],) * 4
        try: SW.ude(0, p[0] * 10, p[1] * 10, (p[2] - TOPM) * 10, n, side, k, yaw, roll, pitch, 26)
        finally: SW.SODE = o
    oku_(f, (0, 0, TOPM), .1)
def taiza(i, x, y, face, H, th, turn=0.0, nod=0.0):
    """立つ人。H＝{1: 右手, -1: 左手} を、世界の場所で渡す（届かない所へは、のびない）"""
    tatsu(i, x, y, face, None, th, turn, nod); M = RT(i).matrix_basis.inverted(); tatsu(i, x, y, face, tuple((M @ V3(H[sd])) if sd in H else STAND[0 if sd > 0 else 1] for sd in (1, -1)), th, turn, nod)
def s_op(u):
    """同じ席のまま、集計係の服だけが 家 → 会社 → 学生 → ゆかた → 家 と変わる → 友達が、いっせいに指さす → 空から電卓が落ちてきて、両手で受け止める"""
    t = u * T_S["op"]; i = sum(t >= a for a in KT4) - 1; kigae(2, i % 4); A = 2.04; T1 = 3.0; KG.KIRI["op"] = (A / T_S["op"], (T1 + .30) / T_S["op"]); g = es(t, A + .02, A + .26); f = sg_(t, T1 - .55, T1); b = t - KT4[i]; hane = .05 * math.exp(-9 * b) * math.sin(24 * b) if i else 0; heya("bara"); dip = .035 * math.exp(-7 * max(0, t - T1)) * math.sin(22 * max(0, t - T1)) if t > T1 else 0; P = V3((0, .425, TOPM + .125 - dip)); up = es(t, T1 - .45, T1 - .10)
    te = {s: {1 if s == 1 else -1: V3(Rz(s) @ V3((.13 if s == 1 else -.13, -.405, TOPM + .035))).lerp(V3(Rz(s) @ V3((.05 if s == 1 else -.05, -.40, TOPM + .34 + .010 * math.sin(t * 13 + s)))), g)} for s in (1, 3)}; te[2] = {sd: V3((-sd * lerp_(.13, .095, up), lerp_(.415, .435, up), lerp_(TOPM + .035, P.z - .01, up))) for sd in (1, -1)}
    kotatsu({1: "joy" if g > .5 else "smile", 2: "smile" if t < A else "wow" if t < T1 + .9 else "worry", 3: "joy" if g > .5 else "smile"}, te, {1: .25 * g, 3: -.25 * g}, {2: .05 + hane - .12 * es(t, T1 - .6, T1 - .3) + .14 * es(t, T1, T1 + .25)}, (2,) if t < A or t >= T1 + .30 else (1, 2, 3))
    if t > T1 - .55: dentaku(P + V3((0, 0, 1.15 * (1 - f * f))), 1.50, (1.40 - 2.4 * (1 - f), .5 * (1 - f), 1.4 * (1 - f)), "8" if t > V_("op", 4, 3.2) + .35 else "0", n="dt0")
    if t < A: miru((0, .50, TOPM + .21), 1.30 - .06 * t, 20, 9 - 6 * t)
    elif t < T1 + .30: miru((0, .12, TOPM + .06), 1.84 - .05 * (t - A), 42, 4 - 5 * (t - A))
    else: miru((0, .46, TOPM + .16), 1.02 - .10 * (t - T1), 18, -6 + 6 * (t - T1))
def s_a1(u):
    """集計係が、点数を見ただけで答えを出す。友達は、とちゅうの形で止まったまま。式（35,000点 → ＋5.0・1位の点 ＋50.0・合わせて ＋55.0）は、頭の上に字で出す"""
    t = u * T_S["a1"]; studio("#3C5FB0", "#16234E", "#2C478C", .9)
    for i, x, f in ((1, -.62, "joy"), (3, .62, "wow")): tatsu(i, x, .45, f, (FURU(1, 1.0), L0) if i == 1 else (R0, FURU(-1, 1.0)), FR + x * .1)
    tatsu(2, 0, -.35, "smile", (V3((.10 + .010 * math.sin(t * 9), -.56, 1.30)), L0), FR, .08 * math.sin(t * 2.5), -.06); cam_((lerp_(-.25, .10, nm_(u)), -5.0, 1.45), (0, -.2, 1.10), 92, 6)
def kami_(p, rot, k=.80, n="hyo"): e = kara(n, p, rot); o = add(bpy.data.objects.new(n + "p", me_)); o.parent = e; o.scale = (k,) * 3; return e
def s_a2(u):
    """表が、手から手へ、卓の上をすべっていく: 集計係 → 右の友達 → 左の友達 → 手前の友達（画面の外へ）。集計係の前には、もう無い"""
    t = u * T_S["a2"]; heya("sumi"); b = V_("a2", 1, 1.23); K = ((0, (0, .25), math.pi), (.15, (0, .25), math.pi), (.52, (.20, .0), math.pi / 2), (.78, (.20, .0), math.pi / 2), (1.15, (-.20, .0), -math.pi / 2), (1.38, (-.20, .0), -math.pi / 2), (1.72, (0, -.26), 0), (2.02, (0, -1.25), 0), (9, (0, -1.25), 0)); i = max(j for j, q in enumerate(K) if t >= q[0]); (a0, p, r0), (a1, q, r1) = K[i], K[min(i + 1, len(K) - 1)]; k = es(t, a0, a1); P = V3((lerp_(p[0], q[0], k), lerp_(p[1], q[1], k), TOPM + .004)); rz = r0 + ((r1 - r0 + math.pi) % math.tau - math.pi) * k
    if t < 2.02: kami_(P, (0, 0, rz), .78)
    near = lambda s: max(0.0, 1 - max(0.0, (V3(Rz(s).inverted() @ V3((P.x, P.y, 0))) - V3((0, -.22, 0))).length - .02) / .20) if t < 1.75 else 0; te = {}
    for s in (1, 2, 3): w = near(s); w = w * w * (3 - 2 * w); te[s] = {1: V3(Rz(s) @ V3((lerp_(.14, .07, w), lerp_(-.405, -.335, w), TOPM + .034)))}
    w = es(t, 1.40, 1.66); z_ = es(t, 1.72, 2.02); w > .01 and t < 2.05 and te_((.05, lerp_(-.62, -.40, w) - .99 * z_, TOPM + .034), "te0")
    kotatsu({1: "smile", 2: "n" if t < .6 else "wow" if t < 1.9 else "worry", 3: "smile"}, te, {1: .10, 2: max(-.5, min(.5, 1.6 * P.x)) if t < 1.7 else .25 * math.sin((t - 1.7) * 9), 3: -.10}, {2: .10}); miru((0, .06, TOPM), 1.80 - .04 * t, 46, -4 + 4 * u)
def s_a3(u):
    """マイナスを書く派と、書かない派。まん中の線の上で、1人が困る"""
    t = u * T_S["a3"]; studio("#B8572E", "#5A2716", "#9A4C30", 1.0, "#FFE2C0"); q = es(t, 0, .30); hk((0, -.30, .006), (.035, 2.6 * q + .01, .012), "#FFF3D0", .3, n="sen", e=1.2)
    for i, x, tx, f in ((3, -.60, "-20.0", "n"), (1, .60, "20.0", "n")):
        s = -1 if x < 0 else 1; gi = es(t, .25, .55); H = V3((.02 * -s, -.62, .90 + .06 * gi)); tatsu(i, x - s * .06 * math.sin(t * 7) * gi * .4, -.35, "worry" if gi > .5 and int(t * 3 + (x > 0)) % 2 else f, (H + V3((.185, 0, 0)), H - V3((.185, 0, 0))), FR - s * .30, -s * .28, .05)
        e = kara(f"kami{i}", (0, -.655, .95 + .06 * gi), (-.12, 0, 0), RT(i)); hk((0, 0, 0), (.42, .012, .24), "#FFFDF4", .3, par=e, n=f"kami{i}p"); mj(tx, (0, .012, 0), .135, "#C92F42" if tx[0] == "-" else "#0F5F70", .1, (math.pi / 2, 0, math.pi), e, f"kami{i}t")
    tatsu(2, 0, .10, "worry", (V3((.16, -.52, 1.36)), V3((-.16, -.52, 1.36))), FR, .55 * math.sin(t * 5.2), .05); cam_((lerp_(.25, -.15, nm_(u)), -5.0, 1.50), (0, -.25, .68), 92, 7)
def fude(P, par, n, r=.0095):
    """えんぴつの手書きの線（紙の面の上）"""
    c = [V3((x, -.0085, z)) for x, z in P]; o = KG.sen([c[0]] + [c[i].lerp(c[i + 1], q / 6) for i in range(len(c) - 1) for q in range(1, 7)], r, X.mat("enpitu", "#2A3138", .9)); o.parent = par; o.name = n; return o
def s_a4(u):
    """自分で書いた大きな紙を、集計係がのぞきこむ。1にも7にも見える字と、0にも6にも見える字"""
    t = u * T_S["a4"]; studio("#3E8A66", "#1B4231", "#33704F", 1.0); v = V_("a4", 1, 1.35); e = kara("kami", (0, -.56, .385), (-.10, 0, .03 * math.sin(t * 2.4))); e.scale = (.84,) * 3; bpy.context.view_layer.update(); hk((0, 0, 0), (1.02, .012, .58), "#FFFDF4", .03, par=e, n="kamip"); [hk((0, -.0075, z), (.94, .002, .005), "#A9C2C8", 0, par=e, n=f"ks{z}") for z in (-.20, .21)]
    fude([(-.335, .075), (-.30, .105), (-.245, .150), (-.215, .160), (-.225, .09), (-.245, 0), (-.262, -.08), (-.27, -.150)], e, "ji1"); fude([(.33, .158), (.275, .135), (.225, .07), (.205, -.02), (.222, -.10), (.28, -.142), (.345, -.11), (.372, -.03), (.352, .05), (.30, .078), (.245, .050)], e, "ji2"); X.tama((.085, 0, 0), .001, X.mat("enpitu", "#2A3138", .9))
    taiza(2, 0, -.34, "worry", {1: e.matrix_basis @ V3((-.24, .01, .285)), -1: e.matrix_basis @ V3((.24, .01, .285))}, FR, .12 * math.sin(t * 3.0), .22)
    c = e.matrix_basis; fd("1？ 7？", c @ V3((-.56, 0, .47)), .085, POP(t - .35, .15), "#FFE27A"); fd("0？ 6？", c @ V3((.56, 0, .47)), .085, POP(t - .70, .15), "#FFE27A"); cam_((lerp_(-.15, .12, nm_(u)), -4.6, 1.20), (0, -.35, .62), lerp_(118, 128, u), 9)
def s_a5(u):
    """大きな電卓に寄る。「−」を押すつもりの手が、下の「＋」を押してしまう"""
    t = u * T_S["a5"]; v = V_("a5", 1, 1.2); studio("#5A6CBE", "#26306E", "#4353A6", 1.0); K = 6.0; C = V3((0, -.30, .10)); bx = lambda i, j: C + V3(((-.0315 + .021 * i) * K, (.012 - .023 * j) * K, .012 * K)); A, B = bx(3, 2), bx(3, 3); p1 = .95; on = p1 < t < p1 + .32; tx = "1,250" if t < p1 + .05 else "+20" if t < v + .25 else "1,270"
    dentaku(C, K, (0, 0, 0), tx, n="dk", hikari=(3, 3) if on else None); w = es(t, .10, .45); d = es(t, .62, p1 - .08); H = A.lerp(B, d) + V3((.02 + .30 * (1 - w), -.085 - .45 * (1 - w), .075 + .10 * (1 - w) - .035 * math.sin(math.pi * sg_(t, p1 - .12, p1 + .30)) + .05 * math.sin(math.pi * d))); H = H + V3((.25, -.50, .10)) * es(t, v + .05, v + .45); te_(H, "te", 1, 1.35, .30, 0, 2); fd("−", A + V3((.175, 0, 0)), .085, es(t, .10, .25) * (1 - es(t, p1, p1 + .1)), "#FFFFFF"); fd("＋", B + V3((.175, 0, 0)), .085, es(t, p1, p1 + .12), "#FFFFFF", "oita")
    fd("ひくつもりが…", C + V3((0, .0, .0)) + V3((-.02, .60, 0)), .085, POP(t - .15, .15) * (1 - es(t, p1, p1 + .12)), "#FFFFFF"); fd("20、足してる！", C + V3((-.02, .60, 0)), .085, POP(t - v - .25, .15), "#FFFFFF", "oita"); cam_((.02, -1.75, 2.75), (.03, -.34, .10), 98, 12)
def s_a6(u):
    """てんびん。「書いた合計」が、ちょうど 10.0 軽い → 手に持ったままの「順位の点 10.0」を、のせると、つり合う"""
    t = u * T_S["a6"]; v = V_("a6", 3, 2.18); studio("#A07A38", "#4A3413", "#86662E", 1.0, "#FFE8C0"); br = "#D9A93A"; m = X.mat("hk" + br, br, .3); T2 = v + .62; g = 1 - es(t, T2, T2 + .30); wob = .03 * math.sin((t - T2) * 12) * math.exp(-4 * (t - T2)) if t > T2 else 0; a = -.20 * g + .018 * math.sin(t * 3) * g + wob
    C = V3((-.24, -.35, 1.32)); hk((C.x, -.35, .05), (.42, .30, .10), br, .2, n="tb0", rough=.3); X.bou((C.x, -.35, .08), C, .024, m); X.tama(C, .045, m); d = V3((math.cos(a), 0, -math.sin(a))); X.bou(C - d * .46, C + d * .46, .018, m); S = {}
    for s in (-1, 1):
        E = C + d * .46 * s; P = E + V3((0, 0, -.44)); S[s] = P; [X.bou(E, P + V3((q * .16, 0, .012)), .005, X.mat("himo", "#7A5A20", .6)) for q in (-1, 1)]; X.cyl(P, .19, .022, m, 48, .006); hk(P + V3((-.07 if s > 0 else 0, 0, .073)), (.15 if s > 0 else .30, .15, .12), "#0F5F70", .12, n=f"omo{s}")
    hk(S[-1] + V3((0, 0, .190)), (.20, .15, .11), "#C24A10", .12, n="omoA"); W0 = .17; pan = S[1] + V3((.095, 0, .070)); w = es(t, v + .15, T2); r = es(t, T2 + .06, T2 + .34); H1 = pan + V3((.10, -.06, .03)); H = V3((.50, -.72, .98)).lerp(H1, w).lerp(V3((.62, -.74, .98)), r); taiza(2, .66, -.62, "worry" if t < T2 else "joy", {1: H}, FR - .35, .30 - .1 * r, .16); bpy.context.view_layer.update(); hw = PEOPLE[NM[2]]["body"]["R"]["hand"].matrix_world.translation; O = (hw + V3((-.085, -.03, .0))).lerp(pan, w) + V3((0, 0, .10 * math.sin(math.pi * w))); hk(O, (.155, .15, .11), "#C24A10", .12, n="omoB"); mj("10.0", O + V3((0, -.078, 0)), .052, "#FFFFFF", .6, n="mB"); mj("10.0", S[-1] + V3((0, -.078, .190)), .062, "#FFFFFF", .6, n="mA")
    cam_((lerp_(.15, .0, u), -5.1, 1.50), (-.03, -.3, 1.10), lerp_(92, 100, u), 8)
    if t < v - .05: fd("10.0、合わない", (C.x + .10, -.35, 1.56), .085, POP(t - V_("a6", 2, 1.6) + .05, .15), "#FFFFFF", "oita")
    else: fd("順位の点", O + V3((.02, 0, .17)), .062, POP(t - v - .02, .12), "#FFE27A"); fd("ぴったり", (C.x, -.35, 1.45), .070, POP(t - T2 - .30, .14), "#A8FFCB")
def s_a7(u):
    """1位の人に、手をついてお願いする。頭の上の「1位 +61.2」が、そっと 10.0 減る"""
    t = u * T_S["a7"]; heya("yama"); v = V_("a7", 1, 1.42); c = v + .30; n = 61.2 - 10 * es(t, c, c + .35); B = es(t, .10, .45)
    kotatsu({1: "joy" if t < v else "worry", 2: "worry"}, {1: {1: V3((.405, .11, TOPM + .034)), -1: V3((.405, -.14, TOPM + .034))}, 2: {1: V3((-.07, .40, TOPM + .034)), -1: V3((.07, .40, TOPM + .034))}}, {1: .40, 2: -.35}, {2: .05 + .26 * B + .07 * abs(math.sin(t * 4)) * B, 1: .02}, (1, 2), .10 + .10 * B)
    bpy.context.view_layer.update(); h = PEOPLE[NM[1]]["body"]["head"].matrix_world.translation; fd(f"1位 +{n:.1f}", h + V3((.02, 0, .50)), .064 * (1 + .12 * math.sin(math.pi * sg_(t, c, c + .4))), POP(t - .05, .15), "#FFE27A" if t < c else "#FFFFFF", "ita" if t < c else "oita"); miru((.20, .24, TOPM + .12), 1.42 - .06 * u, 32, 10 - 5 * u)
def s_ochi(u):
    """対局のあと。集計係は、することがない。でも右手が勝手に、みかんを、きっちり一列にならべる"""
    t = u * T_S["ochi"]; heya("sumi", .7); mk, he = X.mat("mikan", "#F28C28", .55), X.mat("heta", "#4E7A2E", .7); D = [V3((.16 - .085 * j, .26, TOPM + .031)) for j in range(4)]; S0 = [V3((-.20, .16, TOPM + .031)), V3((-.275, .14, TOPM + .031)), V3((-.215, .085, TOPM + .031))]; L = [D[0]]; H = None
    for j in range(3):
        a = .25 + .62 * j; w = es(t, a, a + .36); p = S0[j].lerp(D[j + 1], w) + V3((0, 0, .03 * math.sin(math.pi * w))); L.append(p); g = S0[j] + V3((0, .035, .062)); h = p + V3((0, .035, .062)); H = (g if H is None else H.lerp(g, es(t, a - .24, a))) if t < a else h
    for j, p in enumerate(L): X.tama(p, .034, mk, (1, 1, .84)).name = f"mk{j}"; X.tama(p + V3((0, 0, .028)), .006, he).name = f"mh{j}"
    kotatsu({1: "joy", 2: "n" if t < 1.1 else "wow", 3: "smile"}, {2: {1: H, -1: V3((.15, .405, TOPM + .034))}}, {1: .25, 2: .20 * math.sin(t * 2), 3: -.25}, {2: .16}, lean=.12, yoru=.06); miru((0, .20, TOPM + .10), 1.66 - .12 * u, 38, -5 + 7 * u)
def s_end(u):
    """締め: 集計係の手には、みかん。電卓は、卓のすみで休んでいる"""
    a = u * 24; owari4(u, lambda C, T_: dentaku(C + V3((.20, -.31, T_ + .012)), .9, (0, 0, -.3), "0"), {2: (MOTU(1, a), FURU(-1, a + 1))}); motsu(2, lambda: (X.tama((0, 0, 0), .040, X.mat("mikan", "#F28C28", .55), (1, 1, .84)), X.tama((0, 0, .034), .007, X.mat("heta", "#4E7A2E", .7))), "R", (0, .03, .055), 1.0)
def s_apcalc(u):
    """4人の部屋。紙と電卓を、集計係がわきへ押しやる（手前のスマホは、クリップで重ねる）"""
    t = u * T_S["ap_calc"]; heya(); w = es(t, .15, .75); kami_(V3((-.10 - .16 * w, .27, TOPM + .004)), (0, 0, math.pi + .2 * w), .70); dentaku(V3((.13 + .15 * w, .28, TOPM + .012)), 1.1, (0, 0, .1 - .3 * w), "0", n="apd"); kotatsu({s: "wow" if t < .5 else "joy" for s in (1, 2, 3)}, {2: {1: V3((-.05 - .12 * w, .365, TOPM + .034)), -1: V3((.10 + .12 * w, .375, TOPM + .034))}}, {1: .2, 3: -.2}, {2: .14}, lean=.10); miru((0, .26, TOPM + .16), 1.66 - .06 * u, 30, -4 + 4 * u)
def s_apin(u):
    """4人の部屋をうしろに残して、手前のスマホ（クリップで重ねる）に3人分を入れる"""
    t = u * T_S["ap_in"]; heya(); kotatsu({1: "smile", 2: "wow" if t < 1.6 else "joy", 3: "joy" if t > 2.0 else "smile"}, {}, {1: .25, 3: -.25, 2: .12 * math.sin(t * 2)}, {2: .10, 1: .10, 3: .08}); miru((0, .26, TOPM + .16), 1.60 - .06 * u, 30, 2 * u)
def s_apmina(u):
    """4人が、自分のスマホを出して、画面を見せる。同じ表が、4台に（手前の1台は、見ている人の手）"""
    t = u * T_S["ap_mina"]; heya(); g = lambda j: es(t, .05 + .14 * j, .42 + .14 * j); Q = {1: V3((.385, .02, TOPM + .035)), 2: V3((.02, .41, TOPM + .035)), 3: V3((-.385, .02, TOPM + .035))}; te = {s: {(-1 if s == 1 else 1): Q[s] + V3((0, 0, .12 * g(j) + .006 * math.sin(t * 3 + s)))} for j, s in enumerate((2, 1, 3))}
    kotatsu({1: "joy", 2: "joy", 3: "joy"}, te, {1: .25, 3: -.25}, {1: .05, 2: .05, 3: .05}); bpy.context.view_layer.update()
    for j, s in enumerate((2, 1, 3)): h = PEOPLE[NM[s]]["body"]["L" if s == 1 else "R"]["hand"].matrix_world.translation; sumaho(f"sm{s}", None, h + V3((0, -.030, .088)), .120 * max(.02, g(j)), (-.55, 0, {1: -.15, 2: 0, 3: .15}[s]), "shukei", case=CASES[s])
    w = g(3); p = V3((0, -.26 - .7 * (1 - w), TOPM + .19)); sumaho("sm0", None, p, .165, (-.72, 0, 0), "shukei", case=CASES[0]); te_(p + V3((.060, -.125, -.125)), "te0", 1, 1.0, .15); miru((0, .12, TOPM + .12), 1.58 - .04 * u, 46, 3 - 5 * u)
def s_a8(u):
    """（うしろの部屋）集計係が、卓の上の表を見ている。画面は、クリップで重ねる"""
    t = u * T_S["a8"]; heya(); kami_(V3((0, .24, TOPM + .004)), (0, 0, math.pi), .74); k = es(t, 2.6, 2.9); f = "smile" if k < .5 else "worry"; kotatsu({1: f, 2: f, 3: f}, {}, {1: .25, 3: -.25}, {2: .18, 1: .06, 3: .06}); miru((0, .26, TOPM + .16), 1.64 - .06 * u, 30, 3 - 5 * u)
_FU0 = dict(a8=s_a8, ap_calc=s_apcalc, ap_in=s_apin, ap_mina=s_apmina, op=s_op, a1=s_a1, a2=s_a2, a3=s_a3, a4=s_a4, a5=s_a5, a6=s_a6, a7=s_a7, ochi=s_ochi, ap_end=s_end)
def _ba(f): return lambda u: (nugu(), MJ_.clear(), SMH_ALL.clear(), f(u))[3]      # 着がえた服は、毎コマ始めに、元へもどす
FU.update({k: _ba(f) for k, f in _FU0.items()})

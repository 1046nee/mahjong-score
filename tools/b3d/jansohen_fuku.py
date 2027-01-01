# -*- coding: utf-8 -*-
"""時代の服（jansohen_ba.py が読む）。体の形・大きさは変えない。服の部品は、胴や頭に付ける（体が動くと、いっしょに動く）
胴の中の座標: 前＝+y・上＝+z（±.14）。頭の中の座標: 前＝+y・頭の玉の半径 .115"""
import bmesh
FK = {i: [] for i in range(8)}; TATI = {i: [] for i in range(8)}      # TATI＝立っている時だけ見せる物（前かけのすそ・着物のすそ）
OBJ = lambda n: bpy.data.objects.get(n)
def TOR(i): return PEOPLE[NM[i]]["body"]["torso"]
def HED(i): return PEOPLE[NM[i]]["body"]["head"]
def kiri(i, n, m, k=1.03, H=(), dy=0.0):
    """胴と同じ形を、面 H＝[(通る点, のこす向き)] で切りぬいて、すこし大きくした布"""
    t = TOR(i); me = t.data.copy(); b = bmesh.new(); b.from_mesh(me); [bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=c, plane_no=[-v for v in d], clear_outer=True) for c, d in H]
    for v in b.verts: v.co = V3((v.co.x * k, v.co.y * k + dy, v.co.z * (1 + (k - 1) * .5)))
    b.to_mesh(me); b.free(); me.materials.clear(); me.materials.append(m); o = add(bpy.data.objects.new(n + str(i), me)); o.parent = t; FK[i].append(o)
    for p in me.polygons: p.use_smooth = True; p.material_index = 0
    return o
def tsuki(i, o, par, tati=False): o.parent = par; (TATI if tati else FK)[i].append(o); return o
def rate(n, pr, m, seg=40, a0=0, a1=math.tau, sc_=(1, 1)):
    """まわした形（一部だけでもよい）。pr＝[(半径, 高さ)]・角度 0 が前"""
    full = a1 - a0 > 6.28; A = [a0 + (a1 - a0) * q / seg for q in range(seg + (0 if full else 1))]; V = [(r * math.sin(a) * sc_[0], r * math.cos(a) * sc_[1], z) for r, z in pr for a in A]; N = len(A); me = bpy.data.meshes.new(n); me.from_pydata(V, [], [(j * N + q, j * N + (q + 1) % N, (j + 1) * N + (q + 1) % N, (j + 1) * N + q) for j in range(len(pr) - 1) for q in range(N if full else N - 1)]); me.shade_smooth(); me.materials.append(m); o = add(bpy.data.objects.new(n, me)); q_ = o.modifiers.new("s", "SOLIDIFY"); q_.thickness = .006; w_ = o.modifiers.new("u", "SUBSURF"); w_.levels = w_.render_levels = 2; return o
def iro_(i, col, *pre):
    """体の部品（名前の頭が pre）の色を、この人だけ変える"""
    m = nuno_(f"fk{i}" + col, col, col, 400, .15)
    for o in _kids(RT(i)):
        if o.type == "MESH" and any(re.match(rf"{p}{200 + i}(1|-1)?$", o.name) for p in pre): o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
    return m
import re
SODE_ = ("farm", "uarm", "elb", "slv", "shd"); ASI_ = ("thigh", "knee", "shin", "legtop", "legjoint")
def nagasode(i, col): iro_(i, col, *SODE_)
def zubon(i, col, kutu=None): iro_(i, col, *ASI_); kutu and iro_(i, kutu, "shoe")
def kesu_(i, *pre): [bpy.data.objects.remove(o, do_unlink=True) for o in list(_kids(RT(i))) if any(o.name.startswith(f"{p}{200 + i}") for p in pre)]
def eri_nashi(i): kesu_(i, "cflap", "placket", "btn")
def sebiro(i, c, tie, shirt="#F6F2E8", cho=False):
    """背広: 白いえりもとと、ネクタイ（cho＝ちょうネクタイ）"""
    kesu_(i, "placket", "btn"); nagasode(i, c); z0 = -.035; kiri(i, "wai", nuno_("wais" + shirt, shirt, shirt), 1.012, [((0, .05, 0), (0, 1, 0)), ((0, 0, z0), (1, 0, .36)), ((0, 0, z0), (-1, 0, .36))])
    m = X.mat("tie" + tie, tie, .6)
    if cho: [tsuki(i, X.tama((s * .022, .112, .098), .020, m, (1.15, .5, .85)), TOR(i)) for s in (-1, 1)]; tsuki(i, X.tama((0, .116, .098), .010, m), TOR(i))
    else: kiri(i, "tai", m, 1.03, [((0, .05, 0), (0, 1, 0)), ((.013, 0, 0), (-1, 0, .0)), ((-.013, 0, 0), (1, 0, .0)), ((0, 0, -.02), (0, 0, 1)), ((0, 0, .115), (0, 0, -1))])
    e = nuno_("eri" + c, c, c); [o.data.materials.__setitem__(0, e) for s in (-1, 1) for o in [OBJ(f"cflap{200 + i}{s}")] if o]
    for s in (-1, 1): o = OBJ(f"cflap{200 + i}{s}"); o.scale = (.8, 1, 1.5); o.location.z -= .022
def besuto(i, c, tie=None):
    """そでなしのチョッキ（前あき）"""
    kesu_(i, "placket", "btn"); kiri(i, "bes", nuno_("bes" + c, c, c), 1.045, [((0, 0, .118), (0, 0, -1)), ((0, .0, .02), (-.0, -.62, -.38))]); [kiri(i, f"besm{s}", nuno_("bes" + c, c, c), 1.046, [((0, .03, 0), (0, 1, 0)), ((s * .012, 0, -.03), (s, 0, -.30)), ((0, 0, .118), (0, 0, -1))]) for s in (-1, 1)]; [tsuki(i, X.tama((.022, .106, z), .006, X.mat("botan", "#C9A24A", .3, metal=.7)), TOR(i)) for z in (-.06, -.095)]
    if tie: m = X.mat("tie" + tie, tie, .6); [tsuki(i, X.tama((s * .022, .112, .098), .020, m, (1.15, .5, .85)), TOR(i)) for s in (-1, 1)]; tsuki(i, X.tama((0, .116, .098), .010, m), TOR(i))
def maekake(i, c, c2=None, mune=True, furi=False):
    """前かけ（胸当て・腰のひも・すそ）"""
    m = nuno_("mae" + c, c, c2 or c); mune and kiri(i, "mak", m, 1.080, [((0, .035, 0), (0, 1, 0)), ((.085, 0, 0), (-1, 0, 0)), ((-.085, 0, 0), (1, 0, 0)), ((0, 0, .075), (0, 0, -1))]); kiri(i, "makk", m, 1.085, [((0, 0, -.070), (0, 0, -1)), ((0, 0, -.098), (0, 0, 1))])
    mune and [kiri(i, f"maks{s}", m, 1.052, [((s * .060, 0, 0), (s, 0, 0)), ((s * .085, 0, 0), (-s, 0, 0)), ((0, 0, .06), (0, 0, 1))]) for s in (-1, 1)]
    tsuki(i, rate("maesu", [(.140, -.085), (.150, -.14), (.166, -.205)], m, 30, -1.35, 1.35, (1.02, .84)), TOR(i), True)
    if furi: w = nuno_("furiru", "#FFFFFF", "#F4F0E8"); [tsuki(i, X.tama((.090 * s, .060 - .0, .075 + .0), .030, w, (1.1, .8, .7)), TOR(i)) for s in (-1, 1)]; [tsuki(i, X.tama((.168 * 1.02 * math.sin(a), .168 * .84 * math.cos(a), -.207), .017, w, (1, .6, .8)), TOR(i), True) for a in np.linspace(-1.3, 1.3, 15)]
def kimono(i, c, obi, eri="#F4EEDC", suso=True):
    """着物: 打ち合わせのえり・帯・長いそで・すそ"""
    eri_nashi(i); nagasode(i, c); e = nuno_("eri" + eri, eri, eri)
    for s, k in ((1, 1.030), (-1, 1.042)): d = V3((1, 0, -s * .0)).normalized(); n = (s * .55, 0, -.84); kiri(i, f"eri{s}", e, k, [((0, .03, 0), (0, 1, 0)), ((0, 0, .035), (n[0], 0, .84) if False else (-s * .84, 0, .55)), ((0, 0, .035 + .030), (s * .84, 0, -.55)), ((0, 0, .01), (0, 0, 1))])
    kiri(i, "obi", nuno_("obi" + obi, obi, obi), 1.055, [((0, 0, .005), (0, 0, -1)), ((0, 0, -.075), (0, 0, 1))]); suso and tsuki(i, rate("suso", [(.128, -.10), (.136, -.20), (.140, -.30)], nuno_(f"fk{i}" + c, c, c, 400, .15), 40, sc_=(1.02, .86)), TOR(i), True)
def boushi(i, kind, c, c2="#1C1614"):
    """ぼうし"""
    h = HED(i); m = nuno_("bo" + c, c, c, 200, .3); b = X.mat("bob" + c2, c2, .7); L = []
    if kind == "kankan": L = [X.cyl((0, -.012, .098), .205, .012, m, 48, .004), X.cyl((0, -.012, .142), .142, .085, m, 48, .008), X.cyl((0, -.012, .116), .1445, .030, b, 48, .002)]      # かんかん帽
    elif kind == "naka": L = [rate("nakab", [(.140, .100), (.190, .092), (.205, .104)], m), rate("nakac", [(.143, .098), (.138, .165), (.112, .205), (.05, .196), (0, .188)], m), X.cyl((0, 0, .112), .1455, .030, b, 48, .002)]      # 中折れ帽
    elif kind == "cloche": L = [rate("clo", [(.176, .020), (.158, .045), (.153, .09), (.138, .145), (.095, .182), (.04, .196), (0, .198)], m), rate("clob", [(.1585, .050), (.1565, .078)], b), X.tama((.145, .06, .066), .026, X.mat("hanaK", "#F4D6A0", .6), (.5, 1, 1))]
    elif kind == "gakusei": L = [rate("gak", [(.143, .085), (.146, .115), (.176, .150), (.165, .172), (.08, .188), (0, .190)], m), rate("gakb", [(.1445, .086), (.1475, .114)], b), rate("tsuba", [(.140, .095), (.205, .068)], X.mat("tsubaK", "#121014", .25, coat=.5), 24, -.95, .95), X.tama((0, .150, .118), .016, X.mat("botan", "#C9A24A", .3, metal=.7), (1, .4, 1))]
    elif kind == "sagyo": L = [rate("sag", [(.146, .070), (.146, .125), (.125, .170), (.06, .188), (0, .190)], m), rate("sagt", [(.140, .078), (.215, .062)], m, 24, -.85, .85)]
    elif kind == "cap": L = [rate("cap", [(.150, .055), (.150, .100), (.130, .155), (.07, .190), (0, .198)], m), rate("capt", [(.145, .066), (.232, .050)], b, 24, -.8, .8), X.tama((0, 0, .200), .012, b), rate("capm", [(.1515, .060), (.1515, .075)], b)]
    for o in L: tsuki(i, o, h)
    return L
def tsuru(i, c="#F2D9A0"):
    """真珠の長い首かざり"""
    m = X.mat("shinju", "#F6EFE0", .25, coat=.6); [tsuki(i, X.tama((.055 * math.sin(a), .100 + .012 * math.cos(a), .045 - .060 * math.cos(a) - .02), .0068, m), TOR(i)) for a in np.linspace(0, math.tau, 25)[:-1]]
def sukato(i, c, k=1.0): tsuki(i, rate("suka", [(.130, -.10), (.160, -.19), (.185 * k, -.235)], nuno_(f"fk{i}" + c, c, c, 400, .15), 40, sc_=(1.02, .86)), TOR(i), True)
def pantaron(i, c):
    """すその広いズボン"""
    zubon(i, c); m = nuno_(f"fk{i}" + c, c, c, 400, .15)
    for s in (-1, 1): o = OBJ(f"shin{200 + i}{s}"); q = rate("panta", [(.0415, .03), (.050, -.02), (.066, -.068)], m, 24); tsuki(i, q, o)
def hada_ude(i): pass
def hangara(i, c, c2, kind="mizutama"):
    """はでな柄のシャツと、大きなえり"""
    kesu_(i, "placket", "btn"); nagasode(i, c); m = X.mat("gara" + c2, c2, .7); rd = random.Random(i)
    for a in range(6):
        for b in range(4): x, z = -.10 + .040 * a + .02 * (b % 2), -.11 + .058 * b; kiri(i, f"gr{a}{b}_", m, 1.012, [((x + .010, 0, z), (-1, 0, 0)), ((x - .010, 0, z), (1, 0, 0)), ((x, 0, z + .010), (0, 0, -1)), ((x, 0, z - .010), (0, 0, 1)), ((0, .04, 0), (0, 1, 0))])
    for s in (-1, 1): o = OBJ(f"cflap{200 + i}{s}"); o.scale = (1.35, 1, 1.45)
def tshatsu(i, pr, c2="#FFFFFF"):
    """絵のついたTシャツ。pr＝牌の記号か、字"""
    eri_nashi(i); o = X.face(pr, (0, .1035, .0), (0, 1, 0), (0, 0, 1), .40) if len(pr) < 4 else None
    if o: o.name = f"purin{i}"; tsuki(i, o, TOR(i))
def osage(i, c="#3F6EA8"):
    """つなぎ（オーバーオール）: 胸当て・かたひも・ボタン・大きなポケット"""
    m = nuno_("denim" + c, c, "#35609A", 260, .5); zubon(i, c, "#F4F2EC"); kiri(i, "ovr", m, 1.045, [((0, 0, -.045), (0, 0, -1))]); kiri(i, "ovm", m, 1.050, [((0, .03, 0), (0, 1, 0)), ((.075, 0, 0), (-1, 0, 0)), ((-.075, 0, 0), (1, 0, 0)), ((0, 0, .040), (0, 0, -1))]); [kiri(i, f"ovs{s}", m, 1.046, [((s * .046, 0, 0), (s, 0, 0)), ((s * .070, 0, 0), (-s, 0, 0)), ((0, 0, .02), (0, 0, 1))]) for s in (-1, 1)]
    [tsuki(i, X.tama((s * .058, .108, .030), .0105, X.mat("botanK", "#F2C230", .35, metal=.5), (1, .5, 1)), TOR(i)) for s in (-1, 1)]; kiri(i, "ovp", nuno_("denimP", "#5D8CC4", "#5482BA", 260, .5), 1.066, [((0, .04, 0), (0, 1, 0)), ((.038, 0, 0), (-1, 0, 0)), ((-.038, 0, 0), (1, 0, 0)), ((0, 0, -.005), (0, 0, -1)), ((0, 0, -.055), (0, 0, 1))])
def randoseru(i, c="#D23B3B"):
    """ランドセル"""
    t = TOR(i); m = X.mat("rando" + c, c, .35, coat=.5); k = X.mat("randoK", "#F2D9B0", .6); [tsuki(i, o, t) for o in (X.box((0, -.160, -.005), (.205, .105, .215), m, bev=.030), X.box((0, -.216, .012), (.212, .018, .190), m, bev=.012), X.box((0, -.228, -.060), (.040, .008, .045), k, bev=.006))]; [kiri(i, f"rs{s}", m, 1.060, [((s * .060, 0, 0), (s, 0, 0)), ((s * .084, 0, 0), (-s, 0, 0)), ((0, 0, -.06), (0, 0, 1))]) for s in (-1, 1)]
def hige(i, c="#5A524A"): tsuki(i, X.tama((-.016, .112, -.052), .014, X.mat("hige" + c, c, .8), (1.5, .5, .55)), HED(i)); tsuki(i, X.tama((.016, .112, -.052), .014, X.mat("hige" + c, c, .8), (1.5, .5, .55)), HED(i))
def namae(i, tx, c="#FFFFFF", c2="#177083"): o = X.box((.055, .106, .035), (.046, .006, .024), X.mat("nafu" + c, c, .5), bev=.003); tsuki(i, o, TOR(i)); o = moji(tx, (.055, .1105, .035), .0105, X.mat("nafuj" + c2, c2, .6), (math.pi / 2, 0, math.pi)); tsuki(i, o, TOR(i))
if JC == "1924":
    sebiro(0, "#3B4658", "#8E2F2A"); zubon(0, "#3B4658"); boushi(0, "kankan", "#E9D9A8", "#22304A")
    eri_nashi(1); tsuru(1); sukato(1, "#B8433F"); boushi(1, "cloche", "#8E2E2C", "#F1DDB0")
    eri_nashi(2); nagasode(2, "#23262E"); zubon(2, "#23262E"); [tsuki(2, X.tama((0, .102, .085 - .042 * j), .0085, X.mat("botan", "#C9A24A", .3, metal=.7), (1, .6, 1)), TOR(2)) for j in range(5)]; boushi(2, "gakusei", "#1D2028", "#3A3E4A")
    kimono(3, "#5A6A4A", "#2C2A26", "#D9CFB4"); kimono(4, "#7A4E8C", "#C98A2E"); maekake(4, "#FBF8F0", "#F1ECE0", True, True)
    besuto(5, "#3A2A20", "#A8322C"); hige(5); sebiro(6, "#C9A35A", "#2F5E66"); zubon(6, "#C9A35A"); boushi(6, "naka", "#8A6A3A", "#2A1C14"); eri_nashi(7); tsuru(7); sukato(7, "#2F7F86"); boushi(7, "cloche", "#1F5A60", "#F4D9A8")
elif JC == "1978":
    kesu_(0, "btn"); kiri(0, "tai", X.mat("tie78", "#2F4F8A", .6), 1.03, [((0, .05, 0), (0, 1, 0)), ((.016, 0, 0), (-1, 0, 0)), ((-.016, 0, 0), (1, 0, 0)), ((0, 0, -.06), (0, 0, 1)), ((0, 0, .115), (0, 0, -1))]); zubon(0, "#3A3F4A")
    hangara(1, "#E07A2A", "#FBE3A8"); pantaron(1, "#8A4A2A"); nagasode(2, "#3F7DB8"); pantaron(2, "#3A5A9A"); hangara(3, "#C4383A", "#FFFFFF"); pantaron(3, "#F0E6D0")
    nagasode(4, "#4E8C6A"); maekake(4, "#FBF8F0", "#F1ECE0", True, True); sukato(4, "#3E5A4A", .95); nagasode(5, "#F4F2EC"); besuto(5, "#1E1A1C", "#1E1A1C"); zubon(5, "#1E1A1C"); nagasode(6, "#5E7C9C"); zubon(6, "#4A6480"); boushi(6, "sagyo", "#4A6480"); nagasode(7, "#7C8C3E"); pantaron(7, "#5A4630")
elif JC in ("ima", "kodomo"):
    for i in (4, 5): maekake(i, "#2A2E33", "#22262A"); zubon(i, "#2A2E33"); namae(i, "スタッフ" if i == 5 else "先生" if JC == "kodomo" else "スタッフ")
    if JC == "kodomo":
        eri_nashi(0); osage(0); tshatsu(1, "z7"); zubon(1, "#C9B48A", "#E5533D"); boushi(1, "cap", "#E5533D", "#FFFFFF"); nagasode(2, "#8A7A5E"); tshatsu(3, "p1"); zubon(3, "#FFFFFF", "#F08FA8"); randoseru(3, "#D23B3B"); tshatsu(6, "s1"); zubon(6, "#3A5A8A", "#F2C230"); boushi(6, "cap", "#F2C230", "#2F6FB0"); randoseru(6, "#2F5FA8")
def tati(i, on): vis(TATI[i], on)
def narabi(u):
    """服を確かめる: 8人を、1列にならべる"""
    studio("#C9B79A", "#8A7A60", "#B8A684"); [tatsu(i, (i - 3.5) * .50, -.9, "smile", (R0, L0), FR + (.45 if u > .5 else -.2), 0) for i in range(8)]; [tati(i, True) for i in range(8)]; cam_((0, -7.5, 1.0), (0, -.9, .60), 68, 22)

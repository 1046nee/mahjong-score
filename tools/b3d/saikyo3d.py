# -*- coding: utf-8 -*-
"""「いちばん強いのは、だれ？」（2026-12-24 ユーザーの案。docs/video-ideas.md の1・台本は daihon.py の saikyo）。scene.py --scene saikyo
場所は上司の家の居間。部屋・こたつ・人・座り方は sasou3d.py（＝hachinin3d.py の家）を読んで、4人の見た目と、床の間・押し入れ・小物だけを替える。
人: 0＝上司（会社の動画の部長と同じ顔。家なので、はんてん）・1＝若手・2＝総務・3＝課長／4・5＝若いころの上司（2006年＝紺のジャージ・2012〜18年＝会社の灰色のスーツ。カレンダーの場面）
  … scene.py --scene saikyo --gaku <saikyo_sim.py の npz> --frames "ore,hibi" … で静止画（出力は <出力先>/saikyo/<場面>.png）。--timeline を付けると動画（動きは saikyo_v.py・枠は daihon3d.py）
新しく作った物: 金の像（上司と同じ形を写して金にする）・ひび・ばんそうこう・大きなカレンダー・数字の札・小さなロボット・牌譜・押し入れ・額縁
"""
JOSHI = '''[dict(P_(["#6E2A34"] * 2, ("side_part", "#4A4643"), "pachi"), uniform=("suit", ["#6E2A34", "#1C1E22", "#E9E4D8", "#E9E4D8"]), collar="#1C1E22", sleeve="#6E2A34"),
 P_(["#3F6FB5"] * 2, ("short_messy", "#3A2A20"), "pachi"), P_(["#E8A05A"] * 2, ("bob", "#5A3A26"), "matsuge", True, glasses="#B5483C"), P_(["#7F9A6A"] * 2, ("center", "#1E1A18"), "tare"),
 P_(["#2B3F78"] * 2, ("short_messy", "#1E1A18"), "pachi"),
 dict(P_(["#6A727C"] * 2, ("side_part", "#24201D"), "pachi"), uniform=("suit", ["#6A727C", "#2C5A8C", "#F2F4F6", "#F2F4F6"]), collar="#F2F4F6", sleeve="#6A727C")]'''
_q = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sasou3d.py"), encoding="utf-8").read(); _a = "exec(compile(_s[:_s.index(\"from framefit import Fit\")]"; assert _q.count(_a) == 1
_q = _q.replace(_a, "for _x, _y in (('for i_, (p_, u_) in MLG.items(): FOLK[i_]', 'FOLK[:6] = eval(JOSHI)\\nfor i_, (p_, u_) in (): FOLK[i_]'), ('enumerate(\"謹賀新年\")', 'enumerate(\"天下無敵\")')): assert _s.count(_x) == 1, _x; _s = _s.replace(_x, _y)\n" + _a)
_e = "if arg(\"--timeline\", \"\"):"; assert _q.count(_e) == 1; exec(compile(_q[:_q.index(_e)], "sasou3d.py", "exec"))      # 書き出しの前まで（部屋・人・置き方の関数）
GOLD, GOLD2 = pmat("sk_gold", "#F0B429", .24, .06, 30, .02, metal=.92), pmat("sk_gold2", "#8A5A10", .35, .05, metal=.8); BLK_ = pmat("sk_blk", "#1A1C20", .25, .05); RED2 = pmat("sk_red", "#C8322B", .5, .03); KAMI = pmat("sk_kami", "#FBF7EC", .8, .02); SUMI = pmat("sumi", "#1C1A18", .7); CRK = mat("sk_crk", "#2A1A08", .9)
MAYU = {}
for i, c in ((0, "#2E2A27"), (4, "#1E1A18"), (5, "#24201D")):      # こい眉（外が上がる）と口ひげ。若いころは、ひげなし
    hd = bpy.data.objects[f"headroot{200 + i}"]; m = pmat("sk_mayu" + c, c, .8, .02); L = [_line(f"my{i}{sx}", hd, [(sx * (.024 + .050 * q / 6), .034 + .017 * q / 6 - .006 * (q / 6) ** 2) for q in range(7)], m, .0066) for sx in (-1, 1)]
    if i == 0: L += [fsphere(f"hg{sx}", .021, V3((sx * .019, .1120, -.040)), m, (1.18, .45, .52), hd) for sx in (-1, 1)]
    MAYU[i] = L
def boushi(i):
    """黒いハット（中折れ帽）。上司だけがかぶるので、遠くの絵でも、だれが上司かすぐ分かる（2026-12-26 ユーザーの指定）。頭の部品につけるので、首の動きについてくる。像も同じ形"""
    hd = bpy.data.objects[f"headroot{200 + i}"]; blk, obi = pmat("sk_hat", "#17181B", .62, .05), pmat("sk_obi", "#5B2029", .5, .03); e = bpy.data.objects.new(f"hat{i}", None); add(e); e.parent = hd; e.location = (0, -.010, .088); e.rotation_euler = (math.radians(7), 0, 0); n = 56
    def men(nm, P, m, close=True):      # 輪を重ねた面
        me = bpy.data.meshes.new(nm); V = [tuple(p) for r in P for p in r]; F = [(a * n + q, a * n + (q + 1) % n, (a + 1) * n + (q + 1) % n, (a + 1) * n + q) for a in range(len(P) - 1) for q in range(n)]; me.from_pydata(V, [], F + ([tuple(range((len(P) - 1) * n, len(P) * n))] if close else [])); me.materials.append(m); [setattr(f, "use_smooth", True) for f in me.polygons]; o = bpy.data.objects.new(nm, me); add(o); o.parent = e; return o
    wa = lambda r, z, f=lambda t: (1, 0): [(r * math.sin(t) * .97 * f(t)[0], r * math.cos(t) * 1.04 * f(t)[0], z + f(t)[1]) for t in (math.tau * q / n for q in range(n))]
    sori = lambda t: (1, .020 * abs(math.sin(t)) ** 2 - .010 * max(0, math.cos(t)))      # つば: 横が反って、前が下がる
    men(f"hatb{i}", [wa(.146, .004), wa(.205, .002, sori), wa(.213, .006, sori), wa(.205, .010, sori), wa(.146, .014)], blk, False)
    kubo = lambda k: (lambda t: (1 - .10 * k * max(0, math.cos(t)) * abs(math.sin(t)) * 2, .016 * k * (abs(math.sin(t)) - .5)))      # 上は、前がつままれて、まん中がへこむ
    men(f"hatc{i}", [wa(.152, .004), wa(.151, .050), wa(.146, .100, kubo(.4)), wa(.136, .135, kubo(.9)), wa(.118, .150, kubo(1)), wa(.085, .143, kubo(1)), wa(.040, .128), wa(.008, .124)], blk)
    men(f"hato{i}", [wa(.1535, .012), wa(.1545, .014), wa(.1540, .042), wa(.1525, .044)], obi, False)
[boushi(i) for i in (0, 4, 5)]      # 20年前から、同じハット
def hide(pre): return [o for o in bpy.data.objects if o.name.startswith(pre)]
def fitg(o, w):      # fit と同じ。字は太いゴシックのまま
    k = o.data.extrude; o.data.size = 4; o.data.resolution_u = 4; bpy.context.view_layer.update(); z = w / max(o.dimensions[:2]); o.scale = (z, z, z); o.data.extrude = k / z; return o
TVS = hide(("tvd", "tv", "tvs", "tvf", "tn")); KAZ = hide(("sanbo", "mochi1", "mochi2", "dai", "dail", "uw"))      # テレビは押し入れに・鏡もちは像に替える
# ---- 腕を組む・金の像 ----
KUMU = (V3((-.075, -.612, 1.105)), V3((.075, -.598, 1.075)))      # 右手は左のひじ、左手は右のひじへ
def copy_mesh(i, name, m, dark):
    """人 i の今の形を、1つのメッシュに写す（人の原点＝足もとの真ん中）。目・まゆ・口は、濃い金"""
    import bmesh
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); R_ = RT(i); inv = R_.matrix_world.inverted(); bm = bmesh.new(); idx = []
    flat_ = lambda L: [y for x in L for y in (flat_(x) if isinstance(x, (list, tuple)) else [x])]; no = set(flat_([HOMEB, CARRY, PHONE, WOW, HACHI]))
    for o in [R_] + list(R_.children_recursive):
        if o.type not in ("MESH", "CURVE") or o.hide_render or o in no: continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(inv @ o.matrix_world); n = len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table(); d = any(k in (o.active_material.name if o.active_material else "") for k in ("eye", "iris", "pupil", "mouth", "brow", "lash", "mayu"))
        for f in bm.faces[n:]: f.material_index = int(d); f.smooth = True
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); me.materials.append(dark); o = bpy.data.objects.new(name, me); add(o); return o
put_person(0, V3((0, 0, 0)), 0, 0, 0, None, KUMU); legs(0, True); fc(0, "smile"); vis(PHONE[0], False); ZOU = koro("zou", (1.36, Y1 - .52, FL + .12), 0); _z = copy_mesh(0, "zou_b", GOLD, GOLD2); _z.parent = ZOU; _z.rotation_euler = (0, 0, FR); _z.location = V3((0, -.8, .343 - min(v.co.z for v in _z.data.vertices))); _z.scale = (1.0,) * 3
KZ = [_z]
def zou_():
    b = lambda n, s, p, m, r=.04, rot=(0, 0, 0): KZ.append(bbox(n, s, V3(p), m, rot, ZOU, r=r)) or KZ[-1]
    b("zd1", (.62, .52, .10), (0, 0, .05), BLK_, .08); b("zd2", (.54, .44, .24), (0, 0, .20), BLK_, .06); b("zd3", (.60, .50, .035), (0, 0, .325), GOLD, .1)
    e = koro("zf", (0, -.232, .195), 0); e.parent = ZOU; b2 = bbox("zf1", (.34, .014, .15), V3((0, 0, 0)), GOLD, parent=e, r=.05); t = fit(text3d("zf2", "最強", V3((0, -.010, 0)), .12, BLK_, ext=.002), .22); t.parent = e; e.rotation_euler = (0, math.radians(-5), 0); KZ.extend([b2, t]); return e
ZFU = zou_()
HZ = lambda x, z, k=1.0: math.sqrt(max(1e-6, .115 ** 2 - x * x - (z / 1.08) ** 2)) + .004      # 顔の表面
def on_head(name, pts, w, m):      # 像の顔の表面に沿う線（顔の座標 x・z）
    hd = bpy.data.objects["headroot200"]; M = RT(0).matrix_world.inverted() @ hd.matrix_world; cu = curve_line(name, [M @ V3((x, HZ(x, z), z)) for x, z in pts], w, m); cu.parent = _z; return cu
def on_body(name, pts, w, m):      # 胸から腹の表面（体の座標 x・z。前は -y）
    cu = curve_line(name, [V3((x, -.8 + .8 - .0, 0)) + V3((x * 0, y_, z)) for x, y_, z in pts], w, m); cu.parent = _z; return cu
put_person(0, V3((0, 0, 0)), 0, 0, 0, None, KUMU); bpy.context.view_layer.update()
HIBI = [on_head("hb1", [(.044, .108), (.022, .084), (.052, .060), (.026, .034), (.056, .008), (.038, -.030), (.060, -.056)], .0098, CRK), on_head("hb2", [(.052, .060), (.074, .066), (.092, .044)], .0078, CRK), on_head("hb3", [(.026, .034), (-.004, .026), (-.022, .002)], .0074, CRK)]
BAN = []
def ban_():      # ばんそうこう（ひびの上に、十字）
    hd = bpy.data.objects["headroot200"]; M = RT(0).matrix_world.inverted() @ hd.matrix_world; p = V3((.032, HZ(.032, .055) + .004, .055)); e = bpy.data.objects.new("bnd", None); add(e); e.parent = _z; e.matrix_local = M @ Matrix.Translation(p) @ Matrix.Rotation(-.28, 4, "Z") @ Matrix.Rotation(-.45, 4, "X"); tp, pd = pmat("sk_tape", "#E9BE8E", .7, .03), pmat("sk_pad", "#F6E6CF", .8, .02)
    for a in (.7, -.8): BAN.append(bbox("bnd1", (.096, .006, .030), V3((0, .001 if a > 0 else .003, 0)), tp, (0, a, 0), e, r=.3)); BAN.append(bbox("bnd2", (.030, .007, .026), V3((0, .002 if a > 0 else .004, 0)), pd, (0, a, 0), e, r=.1))
ban_()
# ---- 押し入れ（奥の壁の左）と額縁 ----
OX, OW, OH = -.86, 1.86, 1.86; OSHI, FUSU = [], []
def oshiire():
    a = set(bpy.data.objects); y = Y1 - .02; bbox("os0", (OW + .02, .03, OH), V3((OX, y - .012, FL + OH / 2)), pmat("sk_oku", "#2A211B", .95, .02), r=.001); bbox("os1", (OW + .16, .10, .08), V3((OX, y - .05, FL + OH + .03)), WD, r=.05); [bbox(f"os2{s}", (.07, .10, OH + .06), V3((OX + s * (OW / 2 + .03), y - .05, FL + OH / 2)), WD, r=.05) for s in (-1, 1)]; bbox("os3", (OW, .06, .04), V3((OX, y - .04, FL + .92)), WD, r=.05); OSHI.extend(o for o in bpy.data.objects if o not in a)
    for s in (0, 1):
        e = koro(f"fs{s}", (OX - OW / 4 + s * OW / 2, y - .075 - .028 * s, FL + OH / 2), 0); w = OW / 2 + .02
        parented_ = [bbox("fsa", (w, .020, OH - .02), V3((0, 0, 0)), pmat("sk_fsm", "#E9DFC6", .9, .03), parent=e, r=.004)] + [bbox("fsb", (w, .026, .035), V3((0, 0, z * (OH / 2 - .025))), WDD, parent=e, r=.1) for z in (-1, 1)] + [bbox("fsc", (.035, .026, OH - .02), V3((x * (w / 2 - .017), 0, 0)), WDD, parent=e, r=.1) for x in (-1, 1)] + [cyl_p("fsd", .036, .030, V3(((.5 - s) * 2 * (w / 2 - .11), -.001, -.05)), WDD, e, (math.radians(90), 0, 0))]
        for k, (x, z, r_) in enumerate(((-.18, -.55, .16), (.05, -.62, .20), (.26, -.52, .13), (-.30, .52, .10), (.20, .60, .12))): cyl_p("fse", r_, .022, V3((x, -.001, z)), pmat(f"sk_kum{k % 2}", ("#D9C48F", "#C9D3B8")[k % 2], .9, .03), e, (math.radians(90), 0, 0))
        FUSU.append(e); OSHI.extend([e, *e.children_recursive])
oshiire()
def gaku(name, big, small, gold, w=.40, h=.30):
    """額縁: 金＝1着の日・木＝ラスの日。字で、何の額か分かるように"""
    e = koro(name, (0, 0, -60), 0); f = GOLD if gold else pmat("sk_ki", "#6B5844", .6, .06); bbox(name + "p", (w - .04, .012, h - .04), V3((0, .004, 0)), KAMI if gold else pmat("sk_hai", "#D8DDE2", .8, .02), parent=e, r=.01)
    for s in (-1, 1): bbox(name + "a", (w, .030, .034), V3((0, 0, s * (h / 2 - .017))), f, parent=e, r=.2); bbox(name + "b", (.034, .030, h), V3((s * (w / 2 - .017), 0, 0)), f, parent=e, r=.2)
    for tx, z, k, m in ((big, .030, .60, pmat("sk_g1", "#B8860B", .5, .02) if gold else pmat("sk_g4", "#3E6FB8", .6, .02)), (small, -.085, .52, SUMI)): o = fitg(text3d(name + "t", tx, V3((0, -.006, z)), .12, m, ext=.0015), (w - .08) * k); o.parent = e
    return e
KIN = [gaku(f"gk{k}", "1着！", d, True) for k, d in enumerate(("3月2日", "7月19日", "11月8日"))]; LAS = [gaku(f"ochiru_gl{k}", "ラス", f"{1 + k * 5 % 12}月{3 + k * 7 % 26}日", False, .38, .28) for k in range(14)]
import koma; GAKU = {k: v for k, v in np.load(arg("--gaku", "")).items()}
# ---- 大きなカレンダー（年の数字） ----
CAL = koro("cal", (0, 0, -60), 0); PAGE = []
def cal_():
    bbox("ca0", (.86, .020, 1.02), V3((0, .012, 0)), WDD, parent=CAL, r=.02); bbox("ca1", (.80, .014, .96), V3((0, 0, 0)), KAMI, parent=CAL, r=.01); bbox("ca2", (.80, .018, .20), V3((0, -.001, .38)), RED2, parent=CAL, r=.01); [cyl_p("ca3", .018, .05, V3((x, -.004, .47)), STEEL, CAL, (math.radians(90), 0, 0)) for x in (-.28, 0, .28)]
cal_()
def nen(name, y, par):      # 1枚の年（赤い見出し＋大きな数字）
    o = fitg(text3d(name, str(y), V3((0, -.0105, -.10)), .34, SUMI, ext=.0015), .68); o.parent = par; q = fitg(text3d(name + "b", "麻雀歴", V3((0, -.020, .38)), .10, M_WHITE, ext=.0015), .34); q.parent = par; return o
YEARS = {y: nen(f"cy{y}", y, CAL) for y in (2006, 2010, 2014, 2018, 2022, 2026)}
for k in range(9): e = koro(f"pg{k}", (0, 0, -60), 0); bbox("pg1", (.80, .004, .96), V3((0, 0, 0)), KAMI, parent=e, r=.005); bbox("pg2", (.80, .006, .20), V3((0, 0, .38)), RED2, parent=e, r=.005); o = fitg(text3d(f"pgt{k}", str(2006 + k * 2), V3((0, -.004, -.10)), .34, SUMI, ext=.001), .68); o.parent = e; PAGE.append(e)
# ---- 時代の道具（カレンダーの場面。2026-12-26 ユーザーの指定「古い部屋から新しい部屋に変わっていく感じ」） ----
# 金の像の場所と、こたつの右・左の畳に、その時代の物を置く。最後（2026年）は、ほかの場面と同じ今の部屋になる
def _kuro(n, c, r=.45, m=0.0): return pmat("jd_" + n, c, r, .03, metal=m)
JDAI = [koro(f"jd{k}", (0, 0, -60), 0) for k in range(4)]; TKZ = FL + .12      # TKZ＝床の間の上
def jidai():
    kuro, hai, shiro, ki = _kuro("k", "#23262B"), _kuro("h", "#8E9298", .4), _kuro("s", "#EEF1F2", .35), _kuro("ki", "#6B4526", .5); gin = _kuro("g", "#C9CED2", .25, .85); bur, eki, eki2 = glow("jd_br", "#8FB8A8", 1.6), glow("jd_ek", "#5FA8E8", 1.8), glow("jd_e2", "#4FD0B0", 2.0); hi, aka_ = glow("jd_hi", "#FF7A2A", 6), glow("jd_ak", "#FF5A2A", 5); mido = glow("jd_md", "#5FE08A", 5)
    e = JDAI[0]      # 2006年: ブラウン管のテレビ（アンテナつき）・ビデオ・石油ストーブとやかん・ラジカセ・黒電話
    B = lambda s, p, m, r=.1, rot=(0, 0, 0): bbox("jd", s, V3(p), m, rot, e, r=r); C = lambda r, h, p, m, rot=(0, 0, 0): cyl_p("jd", r, h, V3(p), m, e, rot); X90 = (math.radians(90), 0, 0)
    x, y, z = 1.36, Y1 - .52, TKZ; B((.98, .50, .22), (x, y, z + .11), ki, .06); B((.56, .02, .10), (x - .12, y - .255, z + .11), kuro, .1); B((.86, .20, .70), (x, y - .14, z + .60), kuro, .12); B((.62, .34, .52), (x, y + .10, z + .60), kuro, .15); B((.60, .03, .48), (x - .08, y - .24, z + .62), bur, .30); [C(.030, .03, (x + .33, y - .25, z + .80 - .11 * k), hai, X90) for k in range(2)]; B((.09, .02, .22), (x + .33, y - .24, z + .46), hai, .1)
    [cyl_p("jd", .006, .55, V3((x + sx * .13, y, z + 1.18)), gin, e, (0, sx * .50, 0)) for sx in (-1, 1)]; fsphere("jd", .05, V3((x, y, z + .95)), kuro, (1, 1, .5), e)
    x, y, z = 1.36, .55, FL; B((.52, .40, .05), (x, y, z + .03), gin, .2); C(.17, .34, (x, y, z + .23), hi); [cyl_p("jd", .006, .42, V3((x + .20 * math.cos(q * math.tau / 10), y + .20 * math.sin(q * math.tau / 10), z + .26)), gin, e) for q in range(10)]; C(.21, .05, (x, y, z + .46), gin); B((.05, .36, .56), (x + .25, y, z + .30), _kuro("sb", "#B5A78A"), .2); B((.05, .36, .56), (x - .25, y, z + .30), _kuro("sb", "#B5A78A"), .2)
    fsphere("jd", .13, V3((x, y, z + .58)), gin, (1, 1, .78), e); C(.05, .03, (x, y, z + .69), kuro); cyl_p("jd", .018, .14, V3((x - .15, y, z + .62)), gin, e, (0, -.9, 0)); cyl_p("jd", .012, .22, V3((x, y, z + .76)), kuro, e, (0, math.radians(90), 0))
    x, y, z = -1.36, .70, FL; B((.60, .18, .30), (x, y, z + .16), _kuro("rk", "#A8ADB3", .35), .12); [C(.105, .02, (x + sx * .19, y - .09, z + .15), kuro, X90) for sx in (-1, 1)]; [C(.035, .03, (x + sx * .19, y - .095, z + .15), hai, X90) for sx in (-1, 1)]; B((.13, .02, .09), (x, y - .09, z + .13), hai, .1); B((.20, .02, .04), (x, y - .09, z + .27), bur, .1); B((.46, .04, .03), (x, y, z + .37), kuro, .3); [B((.03, .04, .08), (x + sx * .22, y, z + .34), kuro, .2) for sx in (-1, 1)]; cyl_p("jd", .005, .42, V3((x + .24, y, z + .50)), gin, e, (0, .45, 0))
    e = JDAI[1]      # 2012年: 薄いテレビ・電気ヒーター・ノートパソコン
    x, y, z = 1.36, Y1 - .52, TKZ; B((1.04, .42, .16), (x, y, z + .08), ki, .06); B((.94, .06, .58), (x, y - .05, z + .56), kuro, .12); B((.86, .02, .48), (x, y - .085, z + .57), eki, .05); B((.10, .08, .10), (x, y - .04, z + .22), kuro, .1); B((.40, .20, .03), (x, y - .04, z + .175), kuro, .2)
    x, y, z = 1.36, .55, FL; B((.50, .22, .05), (x, y, z + .03), hai, .2); B((.50, .14, .62), (x, y, z + .36), shiro, .12); B((.42, .02, .44), (x, y - .07, z + .38), kuro, .06); [cyl_p("jd", .016, .38, V3((x, y - .088, z + .26 + .12 * k)), hi, e, (0, math.radians(90), 0)) for k in range(3)]
    x, y, z = -1.36, .60, FL; B((.62, .42, .03), (x, y, z + .22), ki, .1); [B((.04, .04, .20), (x + sx * .26, y + sy * .16, z + .11), ki, .1) for sx in (-1, 1) for sy in (-1, 1)]; B((.40, .28, .02), (x, y - .03, z + .25), gin, .1); bbox("jd", (.40, .02, .27), V3((x, y + .14, z + .38)), gin, (math.radians(-14), 0, 0), e, r=.1); bbox("jd", (.36, .01, .23), V3((x, y + .128, z + .38)), eki, (math.radians(-14), 0, 0), e, r=.04)
    e = JDAI[2]      # 2018年: 大きな薄いテレビ（壁いっぱい）・空気清浄機・タブレット
    x, y, z = 1.40, Y1 - .52, TKZ; B((1.20, .36, .12), (x, y, z + .06), shiro, .1); B((1.24, .03, .72), (x, y, z + .62), kuro, .1); B((1.20, .01, .68), (x, y - .018, z + .62), eki2, .04); [B((.03, .20, .14), (x + sx * .42, y, z + .19), gin, .1) for sx in (-1, 1)]
    x, y, z = 1.36, .55, FL; B((.36, .26, .62), (x, y, z + .33), shiro, .22); [B((.24, .01, .012), (x, y - .132, z + .16 + .035 * k), hai, .1) for k in range(7)]; B((.10, .01, .02), (x, y - .133, z + .54), mido, .3); B((.26, .16, .01), (x, y, z + .645), kuro, .2)
    x, y, z = -1.36, .60, FL; bbox("jd", (.34, .02, .25), V3((x, y, z + .14)), kuro, (math.radians(-22), 0, .25), e, r=.1); bbox("jd", (.31, .01, .22), V3((x + .003, y - .012, z + .142)), eki2, (math.radians(-22), 0, .25), e, r=.05)
    e = JDAI[3]      # 2026年: ロボット掃除機（手前の畳を走る）
    C(.19, .075, (0, 0, .045), shiro); C(.192, .012, (0, 0, .052), hai); C(.055, .03, (0, 0, .092), hai); C(.030, .012, (0, 0, .110), mido); B((.20, .02, .035), (0, -.182, .04), kuro, .2)
jidai()
SOME = {}      # 色の重ね: 部屋の材質に、時代の色をかける（1,1,1 なら、今のまま）
def some(name):
    m = bpy.data.materials.get(name)
    if m is None: return
    t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); i = b.inputs["Base Color"]; x = t.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1.0; A, B_ = x.inputs[6], x.inputs[7]
    if i.is_linked: k = i.links[0]; t.links.new(k.from_socket, A); t.links.remove(k)
    else: A.default_value = i.default_value[:]
    B_.default_value = (1, 1, 1, 1); t.links.new(x.outputs[2], i); SOME[name] = B_
#        2006年              2012年             2018年
IRO = {"h_wall": ((.62, .46, .27), (.80, .68, .50), (.93, .88, .80)), "sk_fsm": ((.66, .50, .30), (.84, .74, .56), (.95, .92, .86)), "rs_tatami": ((.72, .50, .28), (.88, .74, .50), (.96, .90, .78)), "h_ceilm": ((.50, .40, .32), (.72, .64, .56), (.9, .87, .82)), "h_paper": ((.86, .68, .42), (.94, .86, .70), (.98, .95, .9)), "tkw": ((.95, .55, .35), (.9, .8, .7), (1, .95, .9)),
       "fut0m": ((.42, .52, .30), (.50, .62, 1.0), (.95, .80, .55))}
for _k in IRO: some(_k)
def shima(name, c1, c2=None, n=9):
    """服の布。c2 があれば、横じま"""
    m = pmat("jdf_" + name, c1, .85, .05)
    if c2:
        t = m.node_tree; N = t.nodes; b = next(x for x in N if x.type == "BSDF_PRINCIPLED"); g = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = n * math.tau; q = N.new("ShaderNodeMath"); q.operation = "SINE"; k = N.new("ShaderNodeMath"); k.operation = "GREATER_THAN"; k.inputs[1].default_value = .1; x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = (*hexc(c1)[:3], 1); x.inputs[7].default_value = (*hexc(c2)[:3], 1)
        t.links.new(g.outputs["Generated"], sp.inputs[0]); t.links.new(sp.outputs[2], a.inputs[0]); t.links.new(a.outputs[0], q.inputs[0]); t.links.new(q.outputs[0], k.inputs[0]); t.links.new(k.outputs[0], x.inputs[0]); t.links.new(x.outputs[2], b.inputs["Base Color"])
    return m
FUKU = {}      # 両どなりの2人の服: 2006年＝しまのセーター・2012年・2018年＝無地・2026年＝今の服
for _jd1, _jd2 in ((202, (("#6E4426", "#E8D6AC"), ("#D58CA0", None), ("#2F8F8A", None))), (203, (("#8A2F2A", "#EADFC8"), ("#2C4472", None), ("#D6A233", None)))):
    _jd3 = [(o, j) for o in bpy.data.objects if o.type == "MESH" for j, m in enumerate(o.data.materials) if m and m.name.split(".")[0] in (f"uni{_jd1}", f"sleeve{_jd1}")]; assert _jd3; FUKU[_jd1] = ([(o, j, o.data.materials[j]) for o, j in _jd3], [shima(f"{_jd1}{k}", *c) for k, c in enumerate(_jd2)])
def jidai_(q=3.0, u=0.0):
    """q＝時代（0＝2006年・1＝2012年・2＝2018年・3＝今。間は、色だけがなめらかに混ざる）"""
    k = min(3, int(q + 1e-6)); f = q - k
    for L, M in FUKU.values(): [o.data.materials.__setitem__(j, m if q > 2.5 else M[min(2, int(q + .5))]) for o, j, m in L]
    for n, s_ in SOME.items(): c = [*IRO[n], (1, 1, 1)]; a, b = c[k], c[min(3, k + 1)]; s_.default_value = (*(p0 + (p1 - p0) * f for p0, p1 in zip(a, b)), 1)
# ---- 数字の札（アプリの成績） ----
def fuda(name, t, v, col):
    e = koro(name, (0, 0, -60), 0); m = pmat("sk_" + name, col, .45, .02); bbox(name + "0", (.46, .020, .26), V3((0, .006, 0)), glow("sk_fuda", "#F7FBFC", .55), parent=e, r=.10); bbox(name + "1", (.46, .024, .082), V3((0, .004, .090)), m, parent=e, r=.14); a = fitg(text3d(name + "2", t, V3((0, -.010, .090)), .058, M_WHITE, ext=.0015), .058 * len(t) * .92); b = fitg(text3d(name + "3", v, V3((0, -.007, -.040)), .12, m, ext=.002), .34); a.parent = b.parent = e; return e
FUDA = [fuda("fd0", "トップ率", "27.4%", "#177083"), fuda("fd1", "ラス回避率", "82.1%", "#2F62C0"), fuda("fd2", "レート", "1820", "#8A4AA8")]
# ---- 小さなロボットと、牌譜 ----
ROB = koro("rob", (0, 0, -60), 0); ROBA, KAO = {}, {}
def komari(H, C_):
    """困り顔: 目は細く、外が下がる・口はへの字・頭のわきに汗"""
    L = [fsphere("rbk1", .026, V3((s * .058, -.128, .120)), C_, (1.15, .35, .50), H) for s in (-1, 1)]; [setattr(o, "rotation_euler", (0, s * .50, 0)) for o, s in zip(L, (-1, 1))]; L.append(curve_line("rbk2", [V3((x * .034, -.130, .056 + .018 * (1 - x * x))) for x in (-1, -.6, -.3, 0, .3, .6, 1)], .0050, C_)); L[2].parent = H
    a = pmat("rb_ase", "#4FA8E8", .12, .02); L += [fsphere("rbk3", .024, V3((.150, -.100, .175)), a, (.85, .6, 1.0), H), cyl_p("rbk4", .009, .030, V3((.150, -.100, .203)), a, H), fsphere("rbk5", .0095, V3((.150, -.100, .220)), a, (.9, .6, 1.6), H)]; KAO["k"] = L
def kao(k): vis(KAO["n"], k == "n"); vis(KAO["k"], k == "k")
def robo():
    W_, D_, C_ = pmat("rb_w", "#F4F7F8", .30, .02), pmat("rb_d", "#1B2A33", .18, .02), glow("rb_c", "#63E6FF", 2.6); T_ = pmat("rb_t", "#177083", .35, .03); B = lambda n, s, p, m, r=.2, par=ROB, rot=(0, 0, 0): bbox(n, s, V3(p), m, rot, par, r=r)
    B("rb1", (.26, .20, .24), (0, 0, .20), W_, .22); B("rb2", (.15, .02, .10), (0, -.102, .215), T_, .2); [fsphere("rb3", .052, V3((s * .085, 0, .052)), D_, (.7, 1.25, 1), ROB) for s in (-1, 1)]; cyl_p("rb4", .045, .05, V3((0, 0, .34)), D_, ROB)
    H = koro("rbh", (0, 0, .36), 0); H.parent = ROB; B("rb5", (.32, .24, .22), (0, 0, .115), W_, .26, H); B("rb6", (.25, .02, .145), (0, -.118, .112), D_, .30, H); KAO["n"] = [fsphere("rb7", .024, V3((s * .058, -.128, .122)), C_, (1, .35, 1.25), H) for s in (-1, 1)] + [curve_line("rb8", [V3((x * .030, -.130, .078 - .010 * (1 - x * x))) for x in (-1, -.5, 0, .5, 1)], .0042, C_)]; KAO["n"][2].parent = H; komari(H, C_); cyl_p("rb9", .006, .08, V3((0, 0, .26)), D_, H); fsphere("rb10", .020, V3((0, 0, .31)), glow("rb_a", "#FF8A5A", 2.0), (1, 1, 1), H); ROBA["h"] = H
    for s, n in ((-1, "r"), (1, "l")): a = koro("rba" + n, (s * .145, 0, .27), 0); a.parent = ROB; fsphere("rb11", .032, V3((0, 0, 0)), D_, (1, 1, 1), a); cyl_p("rb12", .020, .13, V3((0, 0, -.075)), W_, a); fsphere("rb13", .034, V3((0, 0, -.150)), T_, (1, 1, 1), a); ROBA[n] = a
    pn = koro("rbp", (0, -.01, -.155), 0); pn.parent = ROBA["r"]; cyl_p("rb14", .011, .19, V3((0, 0, -.02)), RED2, pn); lathe_ = fsphere("rb15", .010, V3((0, 0, -.118)), BLK_, (.8, .8, 1.6), pn); ROBA["pen"] = pn
robo()
HAIFU = koro("hai", (0, 0, -60), 0)
def haifu():      # 牌譜: 1巡ごとの手牌の行に、赤い丸（悪手）
    bbox("hf0", (.92, .62, .006), V3((0, 0, 0)), KAMI, parent=HAIFU, r=.02); T = [("m1", "m2", "m3", "p4", "p5", "p6", "s2", "s3", "s4", "s7", "s8", "z5", "z5"), ("m1", "m2", "m3", "p4", "p5", "p6", "s2", "s3", "s4", "s7", "s8", "s9", "z5"), ("m2", "m3", "m4", "p4", "p5", "p6", "s2", "s3", "s4", "s7", "s8", "s9", "p9"), ("m2", "m3", "m4", "p4", "p5", "p6", "s2", "s3", "s4", "s7", "s7", "s8", "s9")]
    for r, L in enumerate(T):
        for k, c in enumerate(L): o = bpy.data.objects.new(f"hft{r}{k}", deck_mesh(c, BK_A)); add(o); o.parent = HAIFU; o.scale = (1.9, 1.9, .16); o.location = (-.395 + k * .054 + (.05 if k == 12 else 0), .205 - r * .135, .006)
    for k, (r, c) in enumerate(((0, 12), (2, 12), (3, 3))): x, y = -.395 + c * .054 + (.05 if c == 12 else 0), .205 - r * .135; o = curve_line(f"hfm{k}", [V3((x + .045 * math.cos(a_ * .42), y + .062 * math.sin(a_ * .42), .016)) for a_ in range(16)], .0062, RED2); o.parent = HAIFU
haifu(); SKP = [ZOU, *ZOU.children_recursive, *OSHI, CAL, *CAL.children_recursive, ROB, *ROB.children_recursive, HAIFU, *HAIFU.children_recursive]; [SKP.extend([e, *e.children_recursive]) for e in KIN + LAS + PAGE + FUDA]
# ---- 3人が持つスマホ（「やっぱり、最強」。上司を、スマホごしに見る） ----
TEL = []; TELP = ((1, .185, .745, .10), (2, .50, .775, 0.0), (3, .815, .745, -.10)); TELW = .26      # (だれの手, 画面の横・縦, かたむき)・映る幅（0〜1）
def tel_():
    """スマホ＋下からのびる手。手・そでは、その人の体と同じ部品の写し。画面は --tel の絵（順位の画面。無ければ見本の順位）"""
    for i, *_ in TELP:
        e = koro(f"tel{i}", (0, 0, -60), 0); A_ = PEOPLE[NM[i]]["body"]["R"]; h = A_["hand"]; sk = h.data.materials[0]; sumaho(f"telp{i}", e, (0, 0, 0), .095, (0, 0, 0), arg("--tel", "") or "rank"); w = bpy.data.objects.new(f"telh{i}", None); add(w); w.parent = e; w.location = (0, .030, -.098)
        for o in [h, *h.children]: c = bpy.data.objects.new(f"telg{i}", o.data); add(c); c.parent = w; c.matrix_local = (Matrix.Rotation(math.radians(90), 4, "X") @ (Matrix.Identity(4) if o is h else o.matrix_basis.copy())) @ (Matrix.Diagonal((*h.scale, 1)) if o is h else Matrix.Identity(4))
        for s in (-1, 1): fsphere(f"telt{i}", .0125, V3((s * .047, -.003, -.068)), sk, (.75, .95, 1.6), e)      # 親指と、反対がわの指先
        cyl_p(f"tela{i}", .0265, .08, V3((0, .030, -.135)), sk, e); cyl_p(f"tels{i}", .043, .30, V3((0, .030, -.300)), A_["slv"].data.materials[0], e); fsphere(f"telc{i}", .043, V3((0, .030, -.152)), A_["slv"].data.materials[0], (1, 1, .35), e); TEL.append(e)
tel_(); [SKP.extend([e, *e.children_recursive]) for e in TEL]
def tel_put(nm, q=(1, 1, 1)):
    """場面 nm のカメラ（着いた所）から見て、決めた場所に来るように置く。q＝0（画面の下）〜1（着いた所）"""
    (l, t, z, _) = STILL[nm][1]; l, t = V3(l), V3(t); M = Matrix.LocRotScale(l, (t - l).to_track_quat("-Z", "Y"), None); k = z * WIDE / 36; d = .095 * k / TELW
    for e, (_, x, y, a), g in zip(TEL, TELP, q): m = M @ Matrix.Translation(((x - .5) * d / k, -(y + .55 * (1 - g) - .5) * (16 / 9) * d / k, -d)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(-90), 4, "X"); e.location = m.translation; e.rotation_euler = m.to_euler()
def tel_kado():
    """スマホの正面の4すみ（左下・右下・右上・左上）。字をのせる時に、本物の画面をくっきり重ねる（clip_saikyo.py）"""
    o = []
    for e in TEL:
        if e.location.z < -20: continue
        w = .095; q = [_wc(sc, cam, e.matrix_world @ V3((x * w / 2, -w * .059, z * w * 1.03))) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o.append([[round(p.x, 5), round(1 - p.y, 5)] for p in q])
    return o
def heads2(): t = tel_kado(); return {**heads_(), **({"_tel": t} if t else {})}
# ---- 置く ----
YAY = (V3((.215, -.64, 1.30)), V3((-.215, -.64, 1.30)))
def put(e, p, rz=0.0, rx=0.0, ry=0.0, k=1.0): e.location = V3(p); e.rotation_euler = (rx, ry, rz); e.scale = (k,) * 3
def three(faces=("n", "n", "n"), hands=(None, None, None), who=((1, 3), (2, 2), (3, 1))):
    for (i, s), f, h in zip(who, faces, hands): sit_(i, 0, s, f, h)      # 若手＝左・総務＝奥（こちら向き）・課長＝右。手前の席は空ける（大きな頭が、上司をかくす）
def kin(z=FL + 1.36): [put(KIN[k], (.33, Y1 - .05, z + (1 - k) * .34)) for k in range(3)]      # 金の額縁は、押し入れと床の間の間に、たてに3枚
BX, BY = -.34, -2.62      # 上司は、こたつの手前に立つ（いちばん大きく写る）
def boss(x, y, tgt, face="n", hands=KUMU, turn=0.0, nod=0.0, i=0): stand_(i, x, y, th_((x, y), tgt), face, hands, turn, nod)
def miru(x, y, w=(1, 2, 3)): [look_at(i, (x, y, 0), 1.1) for i in w]
def k_ore(): three(); boss(BX, BY, (-.1, -5.8), "smile", nod=.05); miru(BX, BY); kin()
def k_reki():
    sit_(4, 0, 2, "n", (TB(-.02, -.30, TOP + .10), None), nod=-.10); sit_(2, 0, 1, "n"); sit_(3, 0, 3, "n"); put(CAL, (-.05, Y1 - .16, FL + 1.70)); [vis([o], y == 2010) for y, o in YEARS.items()]
    for k, (x, y, z, a, b) in enumerate(((.52, 1.7, 2.05, .5, .5), (-.62, 1.5, 1.80, -.6, .9), (.60, .6, 1.42, .9, 1.1), (-.72, .2, .62, .2, 1.45))): put(PAGE[k], (x, y, z), a, b, .3)
PHN = (V3((.165, -.600, 1.215)), None)      # 若手が、右手でスマホを上げて見せる
APX = .32; FAP = ((-.42, -2.40, 2.06, .16), (.03, -2.40, 2.34, 0), (.48, -2.40, 2.06, -.16))      # 上司は右寄り（うしろの総務の頭と、重ねない）。札は高く（札と頭の間に、若手のふきだしが入る）
def k_app():
    three(("joy", "n", "n"), hands=(PHN, None, None)); boss(APX, BY, (0, -5.8), "n", turn=.22, nod=.04); hold(1, (0, .006, .072), 62, True); miru(APX, BY, (1, 2, 3))
    for k, (x, y, z, a) in enumerate(FAP): put(FUDA[k], (x, y, z), a, 0, 0, .94)
AIB = (1.62, -.20, (3.2, -2.2))      # 上司は、課長の右で、そっぽを向く（頭が重ならない）
def k_ai(): three(("smile", "smile", "smile")); boss(*AIB, "n", nod=.02, turn=.25); put(HAIFU, (-.10, -2.80, FL + .010), .10, 0, 0, 1.12); put(ROB, (.06, -2.50, FL), -.14, 0, 0, 1.45); ROBA["r"].rotation_euler = (math.radians(-38), math.radians(10), 0); ROBA["h"].rotation_euler = (math.radians(22), 0, 0); [look_at(i, (.1, -2.6, 0), 1.0) for i in (1, 3)]
FYA = ((-.53, -2.50, 1.93, .25, .06), (-.10, -2.50, 2.09, .2, -.07), (-.53, -2.50, 2.24, .25, .08))      # 札は左上（下に、上司のふきだしが入る）
def k_yara():
    three(); boss(BX + .56, BY, (.0, -5.8), "n", (V3((-.135, -.470, 1.215)), KUMU[1]), turn=.50, nod=.06); put(ROB, (-.50, -2.86, FL), .95, 0, 0, 1.2); ROBA["h"].rotation_euler = (math.radians(20), 0, 0); [put(FUDA[k], p, a, 0, r_, .80) for k, (*p, a, r_) in enumerate(FYA)]; miru(BX, BY)
SUKUME = (V3((.250, -.640, 1.13)), V3((-.250, -.640, 1.13)))      # 首をすくめて、両手を開く
def k_damaru(): three(("n", "worry", "n"), hands=(SUKUME,) * 3); boss(.66, .75, (.2, -5.0), "joy", nod=-.10); [PEOPLE[NM[i]]["body"]["head"].rotation_euler.__setitem__(2, a) for i, a in ((1, -.62), (3, .62))]; kao("k"); put(ROB, (-.40, -2.80, FL), .10, 0, 0, 1.10); [setattr(ROBA[n], "rotation_euler", (math.radians(-52), s * 1.0, 0)) for n, s in (("r", 1), ("l", -1))]
SEB = (.06, -2.62)      # 接待される上司（少し高いカメラで、うしろの3人の拍手する顔が、上司の頭の上に見える）
def k_settai(): three(("joy",) * 3, hands=(PACHI,) * 3); boss(*SEB, (.10, -5.8), "smile", KUMU, turn=-.16, nod=-.10); miru(*SEB); kin(); put(ROB, (-.66, -2.62, FL), .30, 0, 0, .95); [setattr(ROBA[n], "rotation_euler", (math.radians(-80), s * .75, 0)) for n, s in (("r", -1), ("l", 1))]
def k_wasure():
    boss(-1.18, Y1 - .42, (-.7, -2.0), "worry", (V3((.31, -.80, 1.22)), V3((-.31, -.80, 1.22))), nod=.03); FUSU[1].location.x = OX + OW / 4 - .52; kin()
    t_ = .80; P_, Q_ = koma.sim_koma(GAKU["pos"], GAKU["rot"], t_ * 30)      # 額縁のなだれは、物理の計算（saikyo_sim.py）。静止画は、落ちている途中
    for k, e in enumerate(LAS): on = t_ > float(GAKU["t0"][k]) + .034; e.rotation_mode = "QUATERNION"; e.location = V3(P_[k]) + V3((0, 0, FL)) if on else V3((0, 0, -60)); e.rotation_quaternion = Quaternion(Q_[k])
def k_hibi(): boss(.66, 1.12, (.62, -2.0), "wow", KUMU, nod=.02); vis(HIBI, True); put(ZFU, (-.02, -.40, .02), .25, math.radians(-50), 0); kin()
PACHI = (V3((.030, -.55, 1.08)), V3((-.030, -.55, 1.08)))
TOB, TOW, TOK, TOR = (.10, -2.62), (-.50, -2.40), (.62, -2.42), (.50, -2.88)      # 上司・となりに立つ若手・課長・ロボット
def k_top(): three(("joy",), (PACHI,), ((2, 2),)); stand_(3, *TOK, th_(TOK, (0, -4.6)), "joy", PACHI, turn=.30); stand_(1, *TOW, th_(TOW, (.15, -4.4)), "joy", PHN, turn=-.35); boss(*TOB, (-.30, -5.6), "smile", STAND, nod=.06); hold(1, (0, .006, .072), 20, True); vis(HIBI, True); put(ROB, (*TOR, FL), -.25, 0, 0, .82); [setattr(ROBA[n], "rotation_euler", (math.radians(-80), s * .75, 0)) for n, s in (("r", -1), ("l", 1))]; miru(*TOB, (2,))
YAB = (.20, .75)      # 像のとなりで、像と同じ腕組み
def k_yappari(): boss(*YAB, (.35, -1.6), "joy", nod=.08); vis(HIBI + BAN, True); kin(); tel_put("saikyo.yappari")
def k_ap_end():
    for j, i in enumerate((2, 0, 1, 3)): stand_(i, (j - 1.5) * .42 + .20, -2.05 + .08 * abs(j - 1.5), FR - (j - 1.5) * .07, "joy" if j % 2 else "smile", ((UPR, L0), KUMU, (UPR, UPL), (R0, UPL))[j])
    vis(HIBI + BAN, True); put(ZOU, (.20, -.62, FL)); put(ROB, (-.72, -2.25, FL), -.14, 0, 0, 1.05); ROBA["r"].rotation_euler = (math.radians(-150), .5, 0)
OREC = ((-.42, -6.00, 1.62), (.08, -1.2, 1.24), 90, 6.3)      # この場面のファイルのレンズは、36mm が画面の幅にあたる（sensor_fit が横）ので、縦の動画では長めにする
STILL.clear(); STILL.update({"saikyo.ore": (k_ore, OREC, (0,), 1), "saikyo.reki": (k_reki, ((.06, -4.70, 1.98), (-.02, -.40, 1.30), 57, 6.3), (0,), 1), "saikyo.app": (k_app, ((.10, -6.00, 1.74), (.02, -1.4, 1.36), 90, 6.3), (0,), .9), "saikyo.ai": (k_ai, ((-.60, -5.30, 1.80), (.0, -2.35, .68), 62, 5.6), (0,), 1),
    "saikyo.yara": (k_yara, ((.05, -6.00, 1.75), (-.08, -1.6, 1.24), 92, 6.3), (0,), 1), "saikyo.damaru": (k_damaru, ((-.15, -5.35, 1.98), (.02, -1.35, 1.06), 66, 6.3), (0,), 1), "saikyo.settai": (k_settai, ((-.16, -5.85, 2.95), (.02, -1.75, .92), 74, 6.3), (0,), 1), "saikyo.wasure": (k_wasure, ((.10, -1.75, 1.72), (-.44, 2.0, 1.10), 74, 6.3), (), 1), "saikyo.hibi": (k_hibi, ((.70, -1.05, 1.60), (1.00, 1.9, 1.56), 70, 10), (), 1),
    "saikyo.top": (k_top, ((-.45, -5.60, 1.02), (.04, -2.5, 1.06), 70, 6.3), (0,), 1), "saikyo.yappari": (k_yappari, ((.40, -1.60, 1.50), (.50, 1.6, .70), 58, 64), (), 1), "saikyo.ap_end": (k_ap_end, ((0, -6.3, 1.75), (.05, -1.9, 1.18), 73, 7), (), 1)})
HAKO = [o for o in OSHO if o.name.startswith("kj")]; _bf = before
def before(nm):
    _bf(nm); vis(SKP, False); vis([ZOU, *ZOU.children_recursive, *OSHI], True); vis(HIBI + BAN, False); [put(e, (0, 0, -60)) for e in TEL]; vis(TVS + KAZ, False); vis(HAKO, True); put(ZOU, (1.36, Y1 - .52, FL + .12)); put(ZFU, (0, -.232, .195), 0, 0, math.radians(-5)); FUSU[1].location.x = OX + OW / 4; [setattr(a, "rotation_euler", (0, 0, 0)) for a in ROBA.values()]; [setattr(e, "rotation_mode", "XYZ") for e in LAS]; [put(e, (0, 0, -60)) for e in KIN + LAS + PAGE + FUDA + [CAL, ROB, HAIFU]]; [vis([e, *e.children_recursive], True) for e in KIN + LAS + PAGE + FUDA + [CAL, ROB, HAIFU]]; [vis([o], False) for o in YEARS.values()]; [vis([e, *e.children_recursive], True) for e in TEL]; kao("n"); jidai_(3.0); [(put(e, (0, 0, -60)), vis(e.children_recursive, False)) for e in JDAI]
    vis([o for e in NUO for o in e], False); vis(TANA, False)
def after(nm, dim=None):
    _, _, tl, d_ = STILL[nm]; dim = d_ if dim is None else dim; [vis(KTM[k], k in tl) for k in (0, 1)]; vis(KOT[1], False); vis([LAPS[1, s] for s in range(4)], False); vis(KOT[0], bool(tl))
    for o, e in LIG: o.data.energy = e * dim if e else o.data.energy
    KEYL.energy = 60 * dim
if arg("--dbg", ""):      # 像だけを寄って見る
    before("saikyo.hibi"); after("saikyo.hibi"); vis(HIBI + (BAN if arg("--dbg", "") == "2" else []), True); cam.location = (1.36, 1.1, 1.95); cam.rotation_euler = (V3((1.36, Y1 - .5, 1.72)) - V3((1.36, 1.1, 1.95))).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = 40; cam_data.dof.use_dof = False; r_.filepath = os.path.join(OUT, f"zou{arg('--dbg', '')}.png"); bpy.ops.render.render(write_still=True); sys.exit(0)
ZLT = light("zlt", V3((1.0, 1.1, FL + 2.2)), 26, "#FFE6B8", .25)      # 像に当てる明かり
if arg("--timeline", ""):      # 動画（daihon.py saikyo --timeline の出力）。動きは saikyo_v.py
    from ugoki import *
    for f_ in ("daihon3d.py", "saikyo_v.py"): exec(compile(open(os.path.join(HERE, f_), encoding="utf-8").read(), f_, "exec"))
    sys.exit(0)
ask = (arg("--frames", "") or ",".join(STILL)).split(",")
for nm in [n for n in STILL if n in ask or n.split(".")[1] in ask]:
    k_ = nm.split(".")[1]; os.makedirs(os.path.join(OUT, "saikyo"), exist_ok=True); fp = os.path.join(OUT, "saikyo", k_ + ".png"); t0 = time.time(); still(nm); o = heads2(); json.dump(o, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", nm, round(time.time() - t0), flush=True)

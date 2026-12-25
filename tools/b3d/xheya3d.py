# -*- coding: utf-8 -*-
"""クリスマスの動画の、人が出る場面（docs/video-ideas.md「19」）。scene.py --scene xheya
狭い部屋（何もない）→ 牌で飾った同じ部屋 → 仲間4人の麻雀。こたつ・人・座り方は sasou3d.py（＝hachinin3d.py の家）、飾りは xmas3d.py の部品を使う
人: 0＝主人公（ふだん着）・4＝主人公（サンタの服と帽子）・1＝トナカイの着ぐるみ・2＝ツリーの着ぐるみ・3＝トナカイの角のカチューシャ
  … scene.py --scene xheya --frames "wabi,kansei,minna" …（出力は <出力先>/xheya/<場面>.png）"""
XF = '''[P_(["#8A939C"] * 2, ("short_messy", "#3A2A20"), "pachi"), P_(["#8A5A34"] * 2, ("bob", "#5A3A26"), "matsuge", True), P_(["#1E8A4B"] * 2, ("center", "#1E1A18"), "nikkori"), P_(["#2F6FB0"] * 2, ("wavy", "#6B4226"), "pachi", True),
 P_(["#C8281E"] * 2, ("short_messy", "#3A2A20"), "pachi", collar="#F7F4EC", sleeve="#F7F4EC")]'''
_q = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sasou3d.py"), encoding="utf-8").read(); _a = "exec(compile(_s[:_s.index(\"from framefit import Fit\")]"; assert _q.count(_a) == 1
_q = _q.replace(_a, "for _x, _y in (('for i_, (p_, u_) in MLG.items(): FOLK[i_]', 'FOLK[:5] = eval(XF)\\nfor i_, (p_, u_) in (): FOLK[i_]'),): assert _s.count(_x) == 1, _x; _s = _s.replace(_x, _y)\n" + _a)
_e = "if arg(\"--timeline\", \"\"):"; assert _q.count(_e) == 1; exec(compile(_q[:_q.index(_e)], "sasou3d.py", "exec"))
import importlib; os.environ["XMAS_LIB"] = "1"; X = importlib.import_module("xmas3d"); X.sc = sc
def okeru(f, p, k, rz=0.0, name="xk", e=1.0):
    """xmas3d の部品を、この部屋の大きさ（k 倍）で置く。返すのは、親と作った物"""
    a = set(bpy.data.objects); f(); L = [o for o in bpy.data.objects if o not in a]; r = bpy.data.objects.new(name, None); add(r)
    for o in L:
        if o.parent is None: o.parent = r
        if o.type == "LIGHT": o.data.energy *= k * k * e; o.data.shadow_soft_size = max(.01, o.data.shadow_soft_size * k)
    r.location = V3(p); r.scale = (k,) * 3; r.rotation_euler = (0, 0, rz); return [r] + L
# ---- かぶり物（頭の親 headroot の中の座標で作る） ----
def hako_(i):
    hd = bpy.data.objects[f"headroot{200 + i}"]; bpy.context.view_layer.update(); iv = hd.matrix_world.inverted(); P = [iv @ o.matrix_world @ V3(c) for o in hd.children_recursive if o.type == "MESH" and not o.hide_render for c in o.bound_box]; return hd, [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]
def santabou(i, rx=0.0):
    hd, lo, hi = hako_(i); w = (hi[0] - lo[0]) / 2; cy = (hi[1] + lo[1]) / 2; z = hi[2] - w * .52; r, f = X.mat("bou", "#CC2A20", .75), X.mat("fuwa2", "#FBFAF5", .95); L = []; n = 16
    for q in range(n): t = math.tau * q / n; L.append(X.tama((math.cos(t) * w * .92, cy + math.sin(t) * w * .92, z), w * .20, f, (1, 1, .85), hd))
    P = [(0, 0, 0, .90), (0, -.02, .34, .80), (.05, -.06, .66, .62), (.16, -.12, .92, .42), (.36, -.16, 1.04, .26), (.58, -.18, .96, .14)]
    for a, b in zip(P, P[1:]): L.append(X.bou((a[0] * w, cy + a[1] * w, z + a[2] * w), (b[0] * w, cy + b[1] * w, z + b[2] * w), a[3] * w, r, b[3] * w, hd)); L.append(X.tama((b[0] * w, cy + b[1] * w, z + b[2] * w), b[3] * w, r, (1, 1, 1), hd))
    L.append(X.tama((.66 * w, cy - .18 * w, z + .84 * w), .19 * w, f, (1, 1, 1), hd)); return L
def tsuno(i, zz=0.0, mimi=True):
    hd, lo, hi = hako_(i); w = (hi[0] - lo[0]) / 2; cy = (hi[1] + lo[1]) / 2; z = hi[2] + zz * w; c, c2 = X.mat("tn", "#7A4A28", .7), X.mat("tk", "#9A6238", .7); L = []
    for s in (-1, 1):
        A = [(s * .42, 0, -.16), (s * .60, 0, .30), (s * .92, 0, .62)]; q = lambda p: (p[0] * w, cy + p[1] * w, z + p[2] * w); L += [X.bou(q(A[0]), q(A[1]), .085 * w, c, .075 * w, hd), X.bou(q(A[1]), q(A[2]), .075 * w, c, .05 * w, hd), X.tama(q(A[1]), .078 * w, c, (1, 1, 1), hd), X.tama(q(A[2]), .055 * w, c, (1, 1, 1), hd), X.bou(q(A[1]), q((s * .50, 0, .74)), .066 * w, c, .045 * w, hd), X.tama(q((s * .50, 0, .74)), .05 * w, c, (1, 1, 1), hd)]
        if mimi: o = X.tama(q((s * .78, 0, -.18)), .20 * w, c2, (1.5, .5, .8), hd); o.rotation_euler = (0, s * .5, 0); L.append(o)
    if not zz: L += [X.tama((math.sin(t) * w * 1.0, cy, lo[2] + (hi[2] - lo[2]) * .5 + math.cos(t) * (hi[2] - lo[2]) * .52), .055 * w, X.mat("kachu", "#C8281E", .5), (1, 1, 1), hd) for t in [math.radians(a) for a in range(-80, 81, 8)]]
    return L
def fuudo(i, col, kd):
    """着ぐるみのフード: 頭より少し大きい玉から、顔の所をくりぬく。まわりに白いふち（ふちの並びは角度の順にそろえる。bm.edges の順は、作るたびに変わる）"""
    hd, lo, hi = hako_(i); c = [(a + b) / 2 for a, b in zip(lo, hi)]; r = [(b - a) / 2 * 1.10 for a, b in zip(lo, hi)]; bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=1); o = bpy.context.object; import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); ok = lambda v: v.y > .30 and (v.x / .80) ** 2 + ((v.z + .22) / .74) ** 2 < 1; bmesh.ops.delete(bm, geom=[f for f in bm.faces if ok(f.calc_center_median())], context="FACES"); E = sorted([((e.verts[0].co + e.verts[1].co) / 2) for e in bm.edges if e.is_boundary], key=lambda v: math.atan2(v.z + .22, v.x)); bm.to_mesh(o.data); bm.free(); o.data.materials.append(X.mat("fd" + col, col, .9)); [setattr(p, "use_smooth", True) for p in o.data.polygons]; m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .05; o.parent = hd; o.location = c; o.scale = r; L = [o]
    fw = X.mat("fd2" + kd, "#E9D3B2" if kd == "tonakai" else "#F7F4EC", .95); L += [X.tama([c[k] + v[k] * r[k] for k in range(3)], r[0] * .062, fw, (1, 1, 1), hd) for v in E[::2]]; return L
KAZARI = {i: [] for i in range(5)}; KAZARI[4] = santabou(4); KAZARI[1] = fuudo(1, "#8A5A34", "tonakai"); KAZARI[1] += tsuno(1, .001); KAZARI[2] = fuudo(2, "#1E8A4B", "ki"); KAZARI[3] = tsuno(3)
_h, _l, _u = hako_(2); _w = (_u[0] - _l[0]) / 2; _st = X.hoshi5((0, (_l[1] + _u[1]) / 2, _u[2] + _w * .22), _w * .40, X.mat("kinS", "#FFD35A", .3, 2.5), _w * .10); _st.parent = _h; KAZARI[2].append(_st)
_rd = random.Random(4); _c = [(a + b) / 2 for a, b in zip(_l, _u)]
for _k in range(15): _t, _p = _rd.uniform(0, math.tau), _rd.uniform(.25, 1.2); KAZARI[2].append(X.tama((_c[0] + math.cos(_t) * math.sin(_p) * _w * 1.03, _c[1] + math.sin(_t) * math.sin(_p) * (_u[1] - _l[1]) / 2 * 1.03, _c[2] + math.cos(_p) * (_u[2] - _l[2]) / 2 * 1.03), _w * .085, X.mat("kzb" + str(_k % 3), ("#D8322B", "#FFCF5A", "#F4F4F0")[_k % 3], .25, .1), (1, 1, 1), _h))
# ---- 狭い部屋 ----
for n_ in bpy.data.materials["rs_tatami"].node_tree.nodes:      # 畳の細い目は、カメラが動くとちらつく（docs/video-3d.md「落とし穴」）→ この部屋では、目をごく薄くする
    if n_.type == "MIX": n_.inputs["Factor"].default_value = .035
    if n_.type == "BUMP": n_.inputs["Strength"].default_value = 0
RX, YB = 1.50, .30; KY = TC[0].y; HEYA = []; WABI = []; KANSEI = []; MINNA = []
def heya():
    wl = pmat("xh_wall", "#CFC6B4", .9, .06, 3, .08); H = 2.35; bbox("xh_b", (2 * RX, .1, H), V3((0, YB + .05, FL + H / 2)), wl, r=.001); [bbox(f"xh_s{s}", (.1, 5.2, H), V3((s * (RX + .05), YB - 2.6, FL + H / 2)), wl, r=.001) for s in (-1, 1)]; [bbox(f"xh_h{s}", (.03, 5.2, .10), V3((s * (RX - .01), YB - 2.6, FL + .05)), WDD, r=.05) for s in (-1, 1)]; bbox("xh_hb", (2 * RX, .03, .10), V3((0, YB - .01, FL + .05)), WDD, r=.05)
    wx = -.72; bbox("xw0", (.92, .05, 1.00), V3((wx, YB - .01, FL + 1.42)), WD, r=.05); bbox("xw1", (.80, .03, .88), V3((wx, YB - .035, FL + 1.42)), glow("xw_n", "#1B3568", .9), r=.01); [bbox(f"xw2{q}", s, V3((wx, YB - .055, FL + 1.42)), WD, r=.05) for q, s in enumerate(((.035, .03, .88), (.80, .03, .03)))]; rd = random.Random(7); [fsphere(f"xw3{q}", .009, V3((wx + rd.uniform(-.37, .37), YB - .056, FL + 1.42 + rd.uniform(-.42, .42))), glow("xw_s", "#FFFFFF", 1.4)) for q in range(34)]
rec(heya, HEYA); rec(lambda: bbox("xh_c", (2 * RX + .2, 5.2, .1), V3((0, YB - 2.6, FL + 2.40)), pmat("xh_cm", "#E4DCCB", .9, .05, 3, .05), r=.001), HEYA)
def wabi_():
    db = pmat("danb", "#B58A56", .9, .08, 10, .1); [bbox(f"db{q}", s, V3(p) + V3((0, 0, FL + s[2] / 2)), db, (0, 0, a), r=.02) for q, (p, s, a) in enumerate((((1.12, -.10, 0), (.56, .44, .40), .06), ((1.16, -.12, .40), (.44, .36, .30), -.12), ((-1.20, -2.35, 0), (.40, .36, .34), .3)))]; [bbox(f"dbt{q}", (.05, s, .004), V3((x, y, FL + z)), pmat("dbt", "#D9C08A", .6), (0, 0, a), r=.1) for q, (x, y, z, s, a) in enumerate(((1.12, -.10, .402, .44, .06), (1.16, -.12, .702, .36, -.12)))]
    curve_line("sao", [V3((-1.45, -.05, FL + 2.02)), V3((1.45, -.05, FL + 2.02))], .010, M_WIRE); [bbox(f"sh{q}", (.34, .03, .42), V3((x, -.05, FL + 1.78)), pmat("shc" + c, c, .9, .08, 20, .05), (0, a, 0), r=.15) for q, (x, c, a) in enumerate(((.10, "#7A8FA8", .02), (.52, "#E5E0D4", -.03)))]
rec(wabi_, WABI)
SETK = okeru(lambda: X.masetto((0, 0, 0)), (0, KY, TOP + .004), .155, 0, "xset")
def kazaru():      # 壁とすみの飾り（全部、麻雀牌）
    L = okeru(lambda: (X.__dict__.__setitem__("RYU", X.BENI), X.ki(), X.__dict__.__setitem__("RYU", ("s2", "s3", "s4", "s6", "s8", "z6"))), (1.02, -.16, FL - .05), .36, 0, "xki", 1.0)
    def le(): X.lease((0, 0, 0), 1.45, seed=4, tama_=False, n=2200); [X.face(X.RYU[i % 6], V3((math.cos(a), 0, math.sin(a))) * 1.5 + V3((0, -.42, 0)), V3((0, -1, 0)), V3((math.cos(a), 0, math.sin(a))), 2.15) for i, a in enumerate([math.tau * (i + .5) / 12 + math.pi / 2 for i in range(12)])]
    L += okeru(le, (.12, YB - .06, FL + 1.55), .155, 0, "xle")
    def il():
        w_ = X.mat("sen2", "#20302A", .6); cs = ("#FFD35A", "#FF6A4A", "#4AE08A", "#4AA8FF"); n = 6; N = n * 4; Q = [(-9.4 + 18.8 * i / N, .22 - 1.0 * math.sin(math.pi * ((i / N * 3) % 1 if i < N else 0))) for i in range(N + 1)]; [X.bou((a[0], 0, a[1]), (b[0], 0, b[1]), .03, w_) for a, b in zip(Q, Q[1:])]
        for i, (x, z) in enumerate(Q):
            if i % 4 == 2: X.tile(f"p{(i * 5) % 9 + 1}", (x, -.05, z - .62), (math.pi / 2, .12 * math.sin(i), 0), 3.4)
            else: X.tama((x, -.03, z - .12), .11, X.mat("dq" + cs[i % 4], cs[i % 4], .4, 9), (1, 1, 1.3))
    return L + okeru(il, (0, YB - .05, FL + 2.18), .150, 0, "xil")
KZ = kazaru()
def gochi(y, z, k=.30, dx=0.0):      # 九索の布・ケーキ・七面鳥
    g = X.TL * 1.045; n = 9; L = okeru(lambda: [X.tile("s9", ((i - (n - 1) / 2) * g, (j - (n - 1) / 2) * g, X.TT / 2), (0, 0, math.pi / 2 * ((i + j) % 2)), 1.0) for i in range(n) for j in range(n)], (dx, y, z), .96 / (n * g), 0, "xcl"); h = X.TT * .96 / (n * g)
    L += okeru(lambda: X.hole(), (dx - .22, y + .04, z + h), .185, 0, "xck")
    def sh(): o = X.cyl((0, 0, .07), 1.32, .09, X.mat("gin", "#D9DDE2", .16, 0, .9), 64, .03); o.scale = (1, .74, 1); X.face("s1", (0, -.02, .86), (0, -1, .42), (0, 0, 1), 4.0); [X.tama((math.cos(a) * .92, math.sin(a) * .64, .20), .12, X.mat("ha2", "#1E8A4B", .5), (1.4, .8, .5)) for a in [math.tau * i / 18 for i in range(18)]]; [X.tama((math.cos(a) * .92, math.sin(a) * .64, .28), .06, X.mat("mi", "#D8322B", .25, coat=.6)) for a in [math.tau * i / 9 for i in range(9)]]
    return L + okeru(sh, (dx + .27, y - .02, z + h), .155, 0, "xsh")
KANSEI = gochi(KY, TOP + .004); DAI2 = []; rec(lambda: bbox("dai2", (1.0, .62, .34), V3((0, 0, 0)), WD, r=.03), DAI2)
# ---- 1位への贈り物（新しい全自動卓）と、紙ふぶき ----
def zentaku():
    """全自動卓（遠目で分かる形）: 白い枠・緑の布・まん中のサイコロ・手元の点数と点棒・牌の山"""
    old = set(bpy.data.objects); w, d, g, k = X.mat("ztW", "#F3EBDD", .35, coat=.4), X.mat("ztD", "#22303A", .4), X.mat("ztG", "#177A55", .95), X.mat("ztK", "#10181E", .3); X.box((0, 0, .03), (.52, .52, .06), d, bev=.02); X.box((0, 0, .24), (.22, .22, .40), d, bev=.02); X.box((0, 0, .50), (.86, .86, .15), w, bev=.045); X.box((0, 0, .582), (.92, .92, .035), w, bev=.016); X.box((0, 0, .5985), (.76, .76, .010), g, bev=.002); X.box((0, 0, .606), (.17, .17, .016), k, bev=.006); X.box((0, 0, .614), (.085, .085, .006), X.mat("ztC", "#BFE9F2", .1, .4), bev=.002)
    for x, y, r in ((-.017, -.008, .3), (.018, .012, -.5)): X.box((x, y, .626), (.022, .022, .022), X.mat("sai", "#FBF8F0", .3, coat=.4), (0, 0, r), .003); X.tama((x, y, .637), .004, X.mat("mi", "#D8322B", .25, coat=.6), (1, 1, .3))
    kt = .50 / (17 * X.TW); h = .604 + X.TT * kt / 2
    for s_ in range(4):
        a = s_ * math.pi / 2; R = Matrix.Rotation(a, 3, "Z"); q = lambda x, y, z: R @ V3((x, y, z)); X.box(q(0, -.436, .505), (.30, .012, .065), k, (0, 0, a), .004); X.box(q(-.07, -.4435, .508), (.10, .004, .032), X.mat("ztR", "#FF5A3A", .4, 5), (0, 0, a), .001); [X.box(q(.035 + .026 * j, -.4435, .505), (.017, .004, .040), X.mat("tb" + c, c, .35), (0, 0, a), .001) for j, c in enumerate(("#D8322B", "#F5C400", "#1F6FD1", "#16A05A"))]; X.box(q(0, -.092, .614), (.05, .008, .004), X.mat("ztO", "#FFB03A", .4, 4), (0, 0, a), .001)
        for i in range(17):
            for j in range(2): X.tile("z5", q((i - 8) * X.TW * kt - .02, -.275, h + j * X.TT * kt), (math.pi, 0, a), kt)
    return [o for o in bpy.data.objects if o not in old]
def oya(L, name):
    e = bpy.data.objects.new(name, None); add(e); [setattr(o, "parent", e) for o in L if o.parent is None and o is not e]; return e
ZT = zentaku(); ZTE = oya(ZT, "zentaku"); ZT = ZT + [ZTE]
def okuribako():      # 大きなプレゼントの箱: 本体と、ふた（リボン）
    a, r = X.mat("okA", "#C8281E", .5), X.mat("okrA", "#FFCF5A", .35, coat=.4); X.box((0, 0, .38), (1.04, 1.04, .76), a, bev=.02); X.box((0, 0, .38), (.18, 1.06, .77), r, bev=.006); X.box((0, 0, .38), (1.06, .18, .77), r, bev=.006)
def okurifuta(): a, r = X.mat("okA", "#C8281E", .5), X.mat("okrA", "#FFCF5A", .35, coat=.4); X.box((0, 0, 0), (1.12, 1.12, .12), a, bev=.02); X.box((0, 0, .005), (.19, 1.14, .125), r, bev=.006); X.box((0, 0, .005), (1.14, .19, .125), r, bev=.006); X.ribon((0, -.02, .12), 1.5, r)
def tsukuru(f): old = set(bpy.data.objects); f(); return [o for o in bpy.data.objects if o not in old]
OB = tsukuru(okuribako); OBE = oya(OB, "okuribako"); OF = tsukuru(okurifuta); OFE = oya(OF, "okurifuta"); OK_B = OB + OF
_rk = random.Random(21); KAMI = [(X.box((0, 0, -60), (.030, .044, .003), X.mat("km" + c, c, .6), bev=0), _rk.uniform(-1.3, 1.3), _rk.uniform(-2.3, -.1), _rk.uniform(0, 2.4), _rk.uniform(.55, .95), _rk.uniform(0, 6.3), _rk.uniform(3, 7)) for c in [("#D8322B", "#FFCF5A", "#3FA86A", "#3F8FD8", "#FFFFFF")[i % 5] for i in range(90)]]
def tsurusu():      # 天井から、牌のかざり
    rd = random.Random(8)
    for i in range(16):
        x, y, z = rd.uniform(-1.35, 1.35), rd.uniform(-1.9, .1), rd.uniform(1.86, 2.18); X.bou((x, y, FL + z), (x, y, FL + 2.36), .0025, X.mat("srg", "#FFCF5A", .25, .3, .8)); X.tile(("z7", "p1", "z6", "s1", "p5", "s9", "z5")[i % 7], (x, y, FL + z - .06), (math.pi / 2, 0, rd.uniform(-.4, .4)), .36)
KZ += tsukuru(tsurusu)
def raku(i, on): vis(KAZARI[i], on)
BAN = (V3((.27, -.66, 1.46)), V3((-.27, -.66, 1.46))); HIZA = (V3((.10, -.60, 1.05)), V3((-.10, -.60, 1.05)))
def k_wabi(): sit_(0, 0, 2, "worry", HIZA, 0, .16)
def k_kansei(): sit_(4, 0, 2, "joy", BAN)
def k_minna(): sit_(4, 0, 2, "joy", BAN); sit_(1, 0, 1, "smile", None, .35); sit_(2, 0, 3, "joy", None, -.35); sit_(3, 0, 0, "n")
def k_narabu():      # 4人が並んで、手をふる（着ているものが、全員見える）
    for j, i in enumerate((1, 4, 3, 2)): stand_(i, (j - 1.5) * .56, -2.45 + .05 * abs(j - 1.5), FR - (j - 1.5) * .06, ("smile", "joy", "smile", "joy")[j], ((UPR, L0), (UPR, UPL), (R0, UPL), (UPR, UPL))[j])
STILL.clear(); STILL.update({"xheya.wabi": (k_wabi, ((.18, -3.55, 1.92), (.05, -.80, 1.06), 62, 6), (), .34), "xheya.kansei": (k_kansei, ((-.10, -3.85, 2.05), (.10, -.80, 1.20), 58, 6), (), .85), "xheya.minna": (k_minna, ((1.15, -3.95, 2.35), (-.02, -1.05, 1.08), 60, 6), (0,), .85), "xheya.narabu": (k_narabu, ((0, -5.45, 1.62), (0, -1.6, 1.24), 66, 7), (), .85)})
def k_ichii(): stand_(4, -.05, -1.75, FR, "joy", (UPR, UPL)); [stand_(i, x, -1.30, FR + a, f, (V3((.05, -.545, 1.06)), V3((-.05, -.545, 1.06))), turn=t) for i, x, a, f, t in ((1, -.80, 0, "smile", .35), (3, .62, 0, "joy", -.35), (2, -.42, 0, "joy", .2))]
def k_okuri(): [stand_(i, x, -.62, FR, f, h) for i, x, f, h in ((1, -1.10, "smile", (R0, UPL)), (4, .02, "joy", (UPR, UPL)), (3, -.54, "joy", (UPR, UPL)), (2, .58, "joy", (UPR, L0)))]
STILL.update({"xheya.ichii": (k_ichii, ((0, -5.0, 1.7), (-.05, -1.5, 1.2), 56, 7), (), .85), "xheya.okuri": (k_okuri, ((.1, -5.4, 2.1), (-.2, -1.2, 1.0), 56, 7), (), .85), "xheya.warai": (k_okuri, ((.1, -5.4, 2.1), (-.2, -1.2, 1.0), 56, 7), (), .85)})
_bf = before
def before(nm):
    _bf(nm); k = nm.split(".")[1]; vis(INN, False); vis([bpy.data.objects["h_floor"]], True); vis(CEIL, False); vis(BIG + EXT, False); vis(TANA, False); vis([o for e in NUO for o in e], False); vis(HEYA, True); vis(WABI, k == "wabi"); vis(SETK, k == "wabi"); vis(KZ, k != "wabi"); vis(KANSEI, k in ("kansei", "narabu")); vis(DAI2, False); vis(ZT, k in ("okuri", "warai", "mado")); vis(OK_B, k == "okuri"); ZTE.location = (-.24, -1.62, FL); [setattr(e_, "scale", (1, 1, 1)) for e_ in (ZTE, OBE, OFE)]; OBE.location = (-.24, -1.62, FL); OFE.location = (-.24, -1.62, FL + .80); OFE.rotation_euler = OBE.rotation_euler = (0, 0, 0); [setattr(q[0], "location", (0, 0, -60)) for q in KAMI]; [vis(KAZARI[i], k != "wabi") for i in range(5)]
    vis([o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith(("hl", "kl0"))], True)
_af = after
def after(nm, dim=None):
    _af(nm, dim); vis(KOT[0], nm.split(".")[1] not in ("okuri", "warai", "mado", "ichii")); [vis(KTM[0], nm.endswith("minna"))]; k = nm.split(".")[1]; [setattr(o.data, "color", hexc("#9FB6D8" if k == "wabi" else "#FFDCB4")[:3]) for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith(("hl", "kl"))]
if arg("--timeline", ""): exec(compile(open(os.path.join(HERE, "xheya_v.py"), encoding="utf-8").read(), "xheya_v.py", "exec")); sys.exit(0)
ask = (arg("--frames", "") or ",".join(STILL)).split(",")
for nm in [n for n in STILL if n in ask or n.split(".")[1] in ask]:
    k_ = nm.split(".")[1]; os.makedirs(os.path.join(OUT, "xheya"), exist_ok=True); fp = os.path.join(OUT, "xheya", k_ + ".png"); t0 = time.time(); o = still(nm); json.dump(o, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", nm, round(time.time() - t0), flush=True)

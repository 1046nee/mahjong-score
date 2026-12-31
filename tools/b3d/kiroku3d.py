# -*- coding: utf-8 -*-
"""「スコア計算の、変遷60年」（daihon_hen.py の kiroku）の、物の場面。人の出る場面（te・te_ng・sha・deji・deji2・ap_end）は kiroku_hito.py。長さは 1＝10cm（電卓・牌・紙は、本物の大きさの比）。
電卓・パソコンは架空の形（名前もロゴも入れない）。事実の元は docs/video-ideas.md「28〜30」。部品は、麻雀牌・雀荘の変遷でも使う"""
from kagaku3d import *
import tabi3d as TA
from tabi3d import kugiri, michi, akari, wa, iro, T, RX, RY, RZ, TATSU, bo, FUDE, ie
D = dict(hensen=2.35, op=2.2, shiki=4.16, den=4.77, den_gi=3.5, den_ng=2.51, mini=4.4, mini_gi=3.29, mini_ng=2.25, hyo=5.18, hyo_ng=2.98, sha_ng=2.45, matome=3.2)
sg = lambda t, a, b: cl((t - a) / (b - a)); es = lambda t, a, b: smooth(sg(t, a, b)); pon = lambda t, a, f=26, g=8: math.exp(-(t - a) * g) * math.sin((t - a) * f) if t > a else 0.0
def kara(n, p=(0, 0, 0), rot=(0, 0, 0), par=None, k=1.0): o = add(bpy.data.objects.new(n, None)); o.location = V3(p); o.rotation_euler = rot; o.parent = par; o.scale = (k,) * 3; return o
def hk(p, d, c, r=.10, par=None, rough=.5, e=0, rot=(0, 0, 0), n="hk", metal=0): o = box(V3(p), d, mat("hk" + c + str(e) + str(rough), c, rough, e, metal), rot, r * min(d), par); o.name = n; return o
JK = 1.45      # 字の大きさの直し（s＝見た目の字の高さに近くなるように）
def ji(tx, p, s, c="#FFFFFF", e=0.0, rot=(math.pi / 2, 0, 0), par=None, al="CENTER", d=.0, n=None):
    """字（立てた形で、こちら向き）。寝かせる時は rot=(0,0,0)"""
    q = bpy.data.curves.new("ji", "FONT"); q.font = bpy.data.fonts.load(os.environ["CZ_FONT"], check_existing=True); q.body = tx; q.size = s * JK; q.align_x = al; q.align_y = "CENTER"; q.extrude = d; q.materials.append(mat("ji" + c + str(e), c, .5, e)); o = add(bpy.data.objects.new(n or "ji_" + tx, q)); o.location = V3(p); o.rotation_euler = rot; o.parent = par; return o
def taku(r=2.55, k=.80, yama=True, col=None):
    """緑の布の卓と、4辺の山"""
    box((0, 0, -.20), (30, 30, .40), col or TA.TM.MIDORI(), bev=0)
    if yama: [T(f"ym{s}_{i}_{j}", "z5", RZ(s * math.pi / 2) @ V3(((i - 8) * TW * k * 1.01, r, TT * k * (j + .5))), RZ(s * math.pi / 2) @ RX(math.pi), k) for s in range(4) for i in range(17) for j in (0, 1)]
def tenbos(t=0.0, at=()):
    """卓に散った点棒。at の秒に、ぴょんとはねる"""
    rd = random.Random(8); h = sum(abs(pon(t, a, 13, 5)) for a in at)
    for i, v in enumerate((10000, 5000, 5000, 1000, 1000, 1000, 1000, 100, 100, 100)): a = i / 10 * TAU + .3; r = 1.92 + rd.uniform(-.12, .12); o = bo(v, (math.cos(a) * r, math.sin(a) * r - .1, .045 + .42 * h * rd.uniform(.6, 1.2)), .62, (.5 * h * rd.uniform(-1, 1), .4 * h, a + math.pi / 2 + rd.uniform(-.4, .4))); o.name = f"tb{i}"
# ================= 物 =================
KAMI = (("ゆう", "35,000"), ("さと", "28,000"), ("けん", "21,000"), ("みさ", "16,000")); KOTAE = ("+45.0", "+8.0", "-19.0", "-34.0")
def kami(p, k=1.0, rot=(0, 0, 0), n=4, kotae=0, gokei=None, name="kami", chigai=False):
    """手書きのスコア表（寝かせて、字の上が +y）。1.8×2.4。n＝書けた行の数（小数＝とちゅう）・kotae＝答えの数・gokei＝合計の字"""
    e = kara(name, p, rot, None, k); hk((0, 0, 0), (1.80, 2.40, .012), "#F7F3E6", .3, e, .9, n=name + "k"); g = "#9CA7A8"; ink = mat("enpitsu_ji", "#2C3238", .8)
    for y in (.95, .60, .22, -.15, -.52, -.89): hk((0, y, .008), (1.62, .010, .004), g, 0, e, n="kei")
    for x in (-.32, .30): hk((x, -.03, .008), (.010, 1.96, .004), g, 0, e, n="kei")
    for x, tx in ((-.58, "名前"), (0, "点数"), (.58, "スコア")): ji(tx, (x, .77, .012), .15, "#6B7678", rot=(0, 0, 0), par=e)
    for i, (na, te) in enumerate(KAMI):
        y = .41 - .37 * i; q = cl(n - i)
        if q > .05: FUDE(na, (-.62, y, .013), .235, ink, (0, 0, .03), e)
        if q > .3: FUDE(te[:max(1, int(len(te) * sg(q, .3, 1)))], (0, y, .013), .175, ink, (0, 0, .02 * (-1) ** i), e)
        if i < kotae: FUDE("+18.0" if chigai and i == 1 else KOTAE[i], (.60, y, .013), .170, ink, (0, 0, -.02), e)
    if gokei: FUDE("合計", (-.02, -1.03, .013), .20, ink, (0, 0, 0), e); FUDE(gokei, (.60, -1.03, .013), .23, mat("aka_ji", "#C92F42", .7), (0, 0, -.03), e)
    return e
def enpitsu(p, rot=(0, 0, 0), k=1.0, par=None):
    e = kara("enpitsu", p, rot, par, k); bou((0, 0, .14), (0, 0, 1.55), .042, mat("enp", "#F0A21C", .4, coat=.3), None, e); bou((0, 0, 0), (0, 0, .14), .004, mat("enp2", "#E9CFA0", .7), .042, e); bou((0, 0, 1.55), (0, 0, 1.68), .044, mat("enp3", "#D86A7A", .7), None, e); return e
def nixie(tx, p, k, par):
    """だいだいに光る数字の管"""
    for i, c in enumerate(tx): x = (i - (len(tx) - 1) / 2) * .26 * k; ji(c, (x, -.012, 0), .30 * k, "#FF8A2A", 7, par=par).location = V3(p) + V3((x, -.012, 0))
def dentaku60(p=(0, 0, 0), k=1.0, yaw=0.0, tx="0", futa=0.0, naka=0.0, name="den60"):
    """1964年ごろの、大きな電卓（架空の形。4.2×4.4×2.5＝本物の大きさの比）。futa＝上のふたの浮き・naka＝中の板のせり上がり（0〜1）"""
    e = kara(name, p, (0, 0, yaw), None, k); W_, Dp, Hh = 4.2, 4.4, 2.5; c1, c2 = "#D9D3BF", "#4C5A5E"
    def dai(z0, z1, y0, y1, ztop1, m, nm, par, inn=0):      # 前が低い、台形の箱
        w = W_ / 2 - inn; V = [(-w, y0, z0), (w, y0, z0), (w, y1, z0), (-w, y1, z0), (-w, y0, z1), (w, y0, z1), (w, y1, ztop1), (-w, y1, ztop1)]; me = bpy.data.meshes.new(nm); me.from_pydata(V, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(m); o = add(bpy.data.objects.new(nm, me)); o.parent = par; b = o.modifiers.new("b", "BEVEL"); b.width = .09; b.segments = 4; [setattr(f, "use_smooth", False) for f in me.polygons]; return o
    dai(0, .55, -2.2, 2.2, 1.0, mat("d60b", c2, .5), name + "shita", e); up = kara(name + "ue", (0, 0, futa * 2.1), (futa * -.42, 0, 0), e)
    dai(.55, .82, -2.2, .62, 1.62, mat("d60a", c1, .45, coat=.2), name + "ban", up); dai(1.0, 2.5, .55, 2.2, 2.42, mat("d60a", c1, .45, coat=.2), name + "atama", up); hk((0, .52, 2.04), (3.5, .10, .56), "#1A1412", .3, up, .15, n=name + "mado"); nixie(tx.rjust(10, " "), (0, .455, 2.04), 1.25, up)
    an = math.atan2(.80, 2.82); pl = kara(name + "ki", (0, -2.2, .84), (an, 0, 0), up)
    for i in range(12):      # 数字のボタンが、ずらりと 12列×9段
        for j in range(9): x, y = -1.74 + .262 * i, .24 + .272 * j; q = hk((x, y, .05), (.19, .19, .13), "#F4F0E2" if (i // 3) % 2 == 0 else "#B9C4C0", .30, pl, .35, n=f"{name}k{i}_{j}"); ji(str(9 - j if j < 9 else 0), (x, y, .118), .115, "#2C3238", rot=(0, 0, 0), par=pl)
    for j, (c, tx_) in enumerate((("#E75620", "C"), ("#177083", "÷"), ("#177083", "×"), ("#177083", "−"), ("#177083", "＋"))): hk((1.72, .34 + .50 * j, .06), (.34, .36, .15), c, .28, pl, .3, n=f"{name}f{j}"); ji(tx_, (1.72, .34 + .50 * j, .142), .22, "#FFFFFF", rot=(0, 0, 0), par=pl)
    if naka > .001:
        for b in range(4): kiban(e, (0, -.10 + .10 * b, .62 + naka * (.34 + .62 * b)), 1000, 20 + b, name + f"i{b}")
    return e
_KB = {}
def kiban(par, p, n=1000, seed=1, name="kiban", k=(3.7, 3.7), P=None, s=1.0):
    """部品がびっしりの板（1枚に n個。4枚で 約4,000個）。P＝(部品の場所を動かす関数)"""
    e = kara(name, p, (0, 0, 0), par); hk((0, 0, 0), (k[0], k[1], .05), "#1F6B4A", .3, e, .5, n=name + "ita"); key = (seed, n)
    if key not in _KB:
        rd = np.random.RandomState(seed); g = int(math.ceil(n ** .5)); X = [(-(k[0] - .24) / 2 + (k[0] - .24) * (i % g) / (g - 1), -(k[1] - .24) / 2 + (k[1] - .24) * (i // g) / (g - 1)) for i in range(n)]; L = {}
        for i, (x, y) in enumerate(X): L.setdefault(int(rd.choice(5, p=[.40, .25, .15, .12, .08])), []).append((x, y, rd.uniform(.06, .17)))
        _KB[key] = L
    for c, (col, met) in enumerate((("#C9862E", 0), ("#D9DEE0", .8), ("#2A2F36", 0), ("#D8452F", 0), ("#F1C84B", 0))):
        V, F = [], []
        for x, y, h in _KB[key].get(c, []):
            r = .036 if c != 2 else .042; b = len(V); z0 = .025; V += [(x + sx * r, y + sy * r, z) for z in (z0, z0 + h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(b + 4, b + 5, b + 6, b + 7)] + [(b + q, b + (q + 1) % 4, b + (q + 1) % 4 + 4, b + q + 4) for q in range(4)]
        if V: me = bpy.data.meshes.new(name + str(c)); me.from_pydata(V, [], F); me.materials.append(mat("buhin" + str(c), col, .35, 0, met)); o = add(bpy.data.objects.new(f"{name}b{c}", me)); o.parent = e
    return e
def dentaku72(p=(0, 0, 0), k=1.0, rot=(0, 0, 0), tx="0", osu=None, suke=0.0, name="den72", aka=False):
    """1972年ごろの、片手にのる電卓（架空の形。1.46×.77×.42）。寝かせて、字の上が +y・osu＝(列, 段)・suke＝すける"""
    e = kara(name, p, rot, None, k); bd = glass("d72s", "#BFE6EE", .92) if suke > .5 else mat("d72", "#33404A", .35, coat=.4); o = box((0, 0, .21), (1.46, .84, .42), bd, bev=.07, par=e); o.name = name + "b"; hk((-.36, .16, .425), (.62, .30, .03), "#0C1512", .2, e, .1, n=name + "m"); ji(tx, (-.09, .16, .447), .20, "#FF6A55" if aka else "#6BFFC0", 6, (0, 0, 0), e, "RIGHT")
    for j, L in enumerate(("789÷", "456×", "123−", "0C.＋")):
        for i, c in enumerate(L): on = osu == (i, j); x, y = .10 + .165 * i, .27 - .18 * j; hk((x, y, .435 - (.022 if on else 0)), (.135, .135, .06), "#E75620" if c == "C" else "#2A8C9C" if i == 3 else "#F2EFE4", .3, e, .35, 1.2 if on else 0, n=f"{name}k{i}{j}"); ji(c, (x, y, .468 - (.022 if on else 0)), .095, "#FFFFFF" if c == "C" or i == 3 else "#26303A", rot=(0, 0, 0), par=e)
    return e
def pasokon(p=(0, 0, 0), k=1.0, yaw=0.0, rows=None, sel=None, name="pc", hikari=1.0):
    """1979年ごろの、家のパソコン（架空の形）。緑の字の表。rows＝[(名前, 点数, スコア)]＋合計・sel＝光るます（列, 行）"""
    e = kara(name, p, (0, 0, yaw), None, k); c = "#DCD2B8"; hk((0, .30, .32), (3.9, 3.2, .64), c, .18, e, n=name + "dai"); hk((0, -1.62, .16), (3.7, 1.15, .32), c, .25, e, n=name + "kb")
    for j in range(4): [hk((-1.56 + .26 * i + .06 * j, -1.98 + .24 * j, .35), (.20, .19, .09), "#5B4A3C", .3, e, .5, n=f"{name}q{i}{j}") for i in range(12)]
    hk((0, .45, 2.0), (3.6, 2.7, 2.7), c, .13, e, n=name + "crt"); hk((0, -.93, 2.05), (3.1, .16, 2.2), "#3A352C", .3, e, .4, n=name + "waku"); m = mat("crt", "#04160D", .75); s = tama((0, -.86, 2.05), 1.0, m, (1.50, .20, 1.06), e); s.name = name + "gm"
    y = -1.09; G_ = "#58FF9A"
    if rows is not None:
        for j, L in enumerate(rows):
            for i, tx in enumerate(L):
                x = (-.92, .22, 1.10)[i]; z = 2.80 - .30 * j; on = sel == (i, j)
                if on: hk((x - .16, y + .012, z), (.92, .01, .27), "#58FF9A", 0, e, .5, 2.2, n=name + "sel")
                if tx: ji(tx, (x + (.18 if i else -.30), y - .010, z), .245, "#04140B" if on else G_, 0 if on else 3.2 * hikari, par=e, al="RIGHT" if i else "LEFT", n=f"{name}t{i}_{j}")
        [hk((0, y, z), (2.6, .006, .012), G_, 0, e, .5, 2.0 * hikari, n=name + "sen") for z in (2.65, 1.45)]
    return e
APP_IMG = lambda: os.environ.get("KIROKU_APP", "")
def gazou(fp, w, h, p, rot, par, name="gz", e=1.0):
    """絵をはった、うすい板（立てた形。こちら向き）"""
    me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="uv"); [setattr(uv.data[i], "uv", q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; n = "gz" + fp; m = bpy.data.materials.get(n[-60:])
    if not m:
        m = bpy.data.materials.new(n[-60:]); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(fp, check_existing=True); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); m.node_tree.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = e; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = .25
    me.materials.append(m); o = add(bpy.data.objects.new(name, me)); o.location = V3(p); o.rotation_euler = rot; o.parent = par; return o
def haguruma(r, n, col, p, a, par, name, th=.10):
    """歯車（こちら向き。y が軸）"""
    P = []
    for i in range(n * 4): q = TAU * (i + .5) / (n * 4); s = r * (1.0 if i % 4 in (0, 1) else .82); P.append((s * math.cos(q), s * math.sin(q)))
    N = len(P); hr = r * .30; Q = [(hr * math.cos(TAU * (i + .5) / N), hr * math.sin(TAU * (i + .5) / N)) for i in range(N)]; V = [(x, y_, z) for y_ in (-th / 2, th / 2) for x, z in P] + [(x, y_, z) for y_ in (-th / 2, th / 2) for x, z in Q]; F = []
    for i in range(N): j = (i + 1) % N; F += [(i, j, N + j, N + i), (2 * N + i, 3 * N + i, 3 * N + j, 2 * N + j), (i, 2 * N + i, 2 * N + j, j), (N + i, N + j, 3 * N + j, 3 * N + i)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mat("hg" + col, col, .3, 0, .25, .5)); o = add(bpy.data.objects.new(name, me)); o.location = V3(p); o.rotation_euler = (0, a, 0); o.parent = par; b = o.modifiers.new("b", "BEVEL"); b.width = .012; b.segments = 2; return o
IRO5 = ("#F2B544", "#E75620", "#2FA7B8", "#7CC46B", "#D96A8A")
def sumaho(p=(0, 0, 0), k=1.0, rot=(0, 0, 0), wake=0.0, t=0.0, name="sm"):
    """スマホ（立てた形。こちら向き。1.44×2.96）。wake＝層の分かれ（0〜1）。間で、5つの歯車が回る"""
    e = kara(name, p, rot, None, k); w, h = 1.44, 2.96; gl = lambda y: V3((0, y * 1.25 * wake, 0)); hk(gl(1.5) + V3((0, .055, 0)), (w, .07, h), "#26343C", .9, e, .3, n=name + "ura", metal=.3); hk(gl(1.5) + V3((-.42, .10, 1.10)), (.42, .06, .42), "#1A242A", .4, e, .2, n=name + "cam")
    if wake > .02: hk(gl(.78) + V3((0, .03, -.30)), (w * .78, .05, h * .56), "#3A4650", .15, e, .4, n=name + "denchi"); hk(gl(.78) + V3((0, .0, -.30)), (w * .5, .02, .16), "#7CC46B", .2, e, .4, 1.5, n=name + "denchi2"); hk(gl(.05) + V3((0, .02, 0)), (w * .92, .035, h * .94), "#1F6B4A", .2, e, .5, n=name + "kiban")
    if wake > .02:
        rd = random.Random(2); [hk(gl(.05) + V3((rd.uniform(-.56, .56), -.02, rd.uniform(-1.25, 1.25))), (rd.uniform(.08, .26), .05, rd.uniform(.08, .26)), ("#20262C", "#C9862E", "#D9DEE0")[i % 3], .15, e, .35, n=f"{name}bh{i}") for i in range(26)]
    g = es(wake, .25, .8)
    if g > .01:      # 5つの仕事＝5つの歯車
        for i, (x, z, r, n, c, s) in enumerate(((-.40, .98, .40, 12, 0, 1), (.34, .66, .36, 11, 1, -1), (-.26, .16, .38, 12, 2, 1), (.36, -.32, .40, 12, 3, -1), (-.32, -.86, .42, 13, 4, 1))): haguruma(r * g, n, IRO5[c], gl(-.42) + V3((x, 0, z)), s * t * 1.7 + i * .2, e, f"{name}hg{i}")
    f = gl(-1.10); hk(f + V3((0, .0, 0)), (w, .06, h), "#10181D", .9, e, .2, n=name + "omote"); fp = APP_IMG()
    if fp: gazou(fp, w * .93, h * .955, f + V3((0, -.036, 0)), (0, 0, 0), e, name + "gm")
    hk(gl(-1.75) + V3((0, -.045, 0)), (w, .012, h), "#EAF6F4", .4, e, .05, n=name + "glass").data.materials[0] = glass("sumaglass", "#EAF6F4", .97) if wake > .02 else mat("suke0", "#000000", .1); [setattr(o, "hide_render", wake <= .02) for o in e.children if o.name.startswith(name + "glass")]
    return e
def kuruma(p, k=1.0, yaw=0.0, col="#3F8FA8", roll=0.0):
    """1960年代ふうの、丸い小さな車（架空の形）"""
    e = kara("kuruma", p, (0, 0, yaw), None, k); m = mat("kr" + col, col, .25, coat=1.0); box((0, 0, .62), (1.62, 3.9, .62), m, bev=.26, par=e).name = "kr1"; box((0, .15, 1.15), (1.40, 2.0, .74), mat("krw", "#F4F0E2", .3, coat=.8), bev=.30, par=e).name = "kr2"; box((0, .15, 1.18), (1.43, 1.60, .42), mat("krg", "#22343C", .08), bev=.12, par=e).name = "kr3"; box((0, .15, 1.18), (1.10, 2.04, .42), mat("krg", "#22343C", .08), bev=.12, par=e).name = "kr4"
    for sx in (-1, 1):
        for y in (-1.22, 1.25): o = cyl((0, 0, 0), .36, .24, mat("tire", "#1B1D20", .8), 32, .05); o.parent = e; o.location = (sx * .74, y, .36); o.rotation_euler = (roll, 0, 0); o.rotation_euler = (0, math.pi / 2, 0); o.name = f"tr{sx}{y}"; c = cyl((0, 0, 0), .17, .27, mat("krm", "#DDE3E5", .2, 0, .9), 24, .02); c.parent = e; c.location = (sx * .75, y, .36); c.rotation_euler = (0, math.pi / 2, 0); c.name = f"tc{sx}{y}"
        tama((sx * .52, -1.93, .70), .17, mat("krl", "#FFF4D0", .2, 2.5), (1, .5, 1), e).name = f"kl{sx}"
    box((0, -1.97, .42), (1.5, .10, .12), mat("krm", "#DDE3E5", .2, 0, .9), bev=.04, par=e).name = "kb1"; return e
def fuda(tx, p, s=.34, c="#E75620", rot=(math.pi / 2, 0, 0), par=None, q=1.0, n="fuda"):
    """立て札（白い板に字）"""
    e = kara(n, p, rot, par, max(.001, q)); w = s * (.62 * len(tx) + .7); hk((0, 0, 0), (w, s * 1.7, .06), "#FFFFFF", .5, e, .5, n=n + "i"); ji(tx, (0, 0, .036), s, c, rot=(0, 0, 0), par=e); return e
# ================= 場面 =================
HEN = (0, .55, 1.10, 1.65)      # 始めの早がわりの秒
def s_hensen(u=.1):
    t = u * D["hensen"]; room("#8FB7A6", "#1C4A4C", .7); taku(); tenbos(t, HEN[1:]); i = sum(t >= a for a in HEN) - 1; a = HEN[i]; k = 1 + (.16 * pon(t, a) if i else 0); z = .35 * math.exp(-(t - a) * 12) if i else 0
    if i == 0: kami((-.28, .02, .02), 1.30 * k, (0, 0, .10)); enpitsu((1.02, -.95, .06), (-1.30, 0, -.55 + .12 * math.sin(t * 9)), .95)
    elif i == 1: dentaku60((0, .1, z), .66 * k, .10, "45")
    elif i == 2: pasokon((0, .35, z), .60 * k, .10, HYO0)
    else: sumaho((0, 0, 2.0 * k + z), 1.32 * k, (-.10, 0, .16))
    if i: wa("waH", (0, 0, .03), 2.6, (t - a) / .40, mat("wah", "#FFE27A", .5, 4))
    akari((0, 0, .5), 1.25, 1.35); cam((lerp(-1.2, -.6, u), -9.2, 6.2), (0, .05, .95), 70, 9)
def s_op(u=.7):
    """スマホが、その場で浮いて、層に分かれる"""
    t = u * D["op"]; w = es(t, .08, .95); room(iro("#8FB7A6", "#123A44", w), iro("#1C4A4C", "#04141A", w), .6); taku(); tenbos(t); z = lerp(2.0, 2.45, w) + .05 * math.sin(t * 2.2); sumaho((0, 0, z), lerp(1.32, 1.20, w), (-.10 * (1 - w), 0, lerp(.16, .62, w) + .10 * math.sin(t * .9) * w), w, t, "sm")
    akari((0, 0, 1.6), 1.2, 1.2); point((-1.2, -2.2, 3.0), 60 * w, "#7FE3FF", .4); cam((lerp(-.6, -.2, w), lerp(-9.2, -8.8, w), lerp(6.2, 3.9, w)), (0, .05, lerp(.95, 2.25, w)), lerp(70, 74, w), 9)
def s_shiki(u=.9):
    """点数 → 3万を引く → 順位の点を足す → スコア。1人ずつの式が、紙の上に立ち上がる"""
    t = u * D["shiki"]; room("#1E5A66", "#08262E", .6); taku(yama=False); kami((0, .4, .02), 1.9); R = [("ゆう", "35,000", "+5.0", "+40.0", "+45.0"), ("さと", "28,000", "-2.0", "+10.0", "+8.0"), ("けん", "21,000", "-9.0", "-10.0", "-19.0"), ("みさ", "16,000", "-14.0", "-20.0", "-34.0")]; e = kara("ita", (0, -.9, 2.05), (0, 0, 0)); hk((0, .10, 0), (5.0, .10, 3.3), "#0D3943", .4, e, .6, n="itab")
    for i, (x, tx, a) in enumerate(((-2.02, "", 0), (-1.02, "点数", .05), (.22, "3万を引く", 1.02), (1.32, "順位の点", 1.90), (2.10, "", 9))): tx and es(t, a, a + .2) > .02 and ji(tx, (x, 0, 1.36), .23, "#FFD45C", 1.2, par=e).__setattr__("scale", (es(t, a, a + .2),) * 3)
    for j, L in enumerate(R):
        for i, (x, a) in enumerate(((-2.02, 0), (-1.02, .10), (.22, 1.05), (1.32, 2.05))):
            q = es(t, a + .07 * j, a + .07 * j + .22)
            if q > .02: o = ji(L[i], (x, 0, .84 - .56 * j), .34 if i else .30, "#FFFFFF" if i < 2 else "#8FE6F2" if i == 2 else "#FFD45C", 1.0, par=e); o.scale = (q * (1 + .3 * math.sin(math.pi * q)),) * 3
        q = es(t, 3.05 + .08 * j, 3.30 + .08 * j)      # 答えが、上に重なって出る
        if q > .02: hk((.62, -.06, .84 - .56 * j), (3.0 * q, .05, .50), "#FFFFFF", .3, e, .5, n=f"kt{j}"); o = ji(L[4], (.62, -.10, .84 - .56 * j), .44, "#1E3A8A" if L[4][0] == "+" else "#C92F42", .3, par=e); o.scale = (q,) * 3
    akari((0, -1, 1.8), 1.2, 1.1); cam((lerp(-.4, .4, u), -9.2, 2.7), (-.02, -.6, 1.85), 63, 9)
def s_den(u=.5):
    """大きな電卓が、ドンと落ちてくる → となりに、同じくらいの値段の車"""
    t = u * D["den"]; room("#C9B07A", "#5A4526", .7); f = sg(t, .10, .42); z = 5.5 * (1 - f * f); b = pon(t, .42, 22, 7); y = es(t, 2.55, 3.25); taku(yama=y < .02); tenbos(t, (.42,)) if y < .5 else None; [T(f"tn{i}", c, (-1.6 + .27 * i, -2.0, .10 + abs(pon(t, .42 + .01 * i, 13, 5)) * .8), RX(3 * abs(pon(t, .42, 9, 6))), .8) for i, c in enumerate(("m1", "p5", "s7", "z6", "z1", "s1", "p9", "m9")) if y < .5]
    dentaku60((lerp(0, -1.25, y), .15, z + .06 * abs(b)), lerp(.74, .50, y), lerp(.10, .30, y), "45"); wa("waD", (0, 0, .03), 3.3, (t - .42) / .5, mat("wah", "#FFE27A", .5, 4))
    if t > 2.5: kuruma((lerp(6.0, 1.30, y) , .1, .02), .60, -.42, roll=y * 9); q = es(t, 3.35, 3.60); q > .01 and fuda("53万5,000円", (0, -2.05, .42), .40, "#C92F42", (1.25, 0, 0), None, q)
    if .8 < t < 2.5: q = es(t, 1.45, 1.65) * (1 - es(t, 2.35, 2.5)); q > .01 and fuda("25キロ", (0, -2.35, .48), .62, "#C92F42", (1.2, 0, 0), None, q)
    s = .05 * b; akari((0, 0, .8), 1.3, 1.3); cam((lerp(-1.0, .2, u), -9.4 + s, 5.2), (0, -.1, .85 + s), lerp(74, 70, y), 9)
def s_den_gi(u=.8):
    """ふたが浮いて、中の板がせり上がる。部品は全部で約4,000個"""
    t = u * D["den_gi"]; q = es(t, .15, .95); room("#1C5560", "#06222A", .6); taku(yama=False); dentaku60((0, 0, 0), .74, .16 + .30 * u, "45", q, q)
    r = es(t, 1.3, 2.6); akari((0, 0, 1.4), 1.3, 1.25); point((0, -1.2, 2.8), 40, "#FFE0A0", .3); cam((lerp(-1.6, -.6, r), lerp(-9.0, -5.2, r), lerp(5.4, 4.4, r)), (0, lerp(.1, -.1, r), lerp(1.7, 1.55, r)), lerp(52, 50, r), 6)
def s_den_ng(u=.5):
    """手さげに入れて持ち上げる → 持ち手が、ぶちっと切れて、ドン"""
    t = u * D["den_ng"]; room("#B9895A", "#4A3018", .7); taku(yama=False, col=mat("michi", "#8F8778", .95)); up = .55 * es(t, .12, .85); cut = t > 1.05; z = up if not cut else max(0, up - 6.5 * (t - 1.05) ** 2); g = t - 1.05 - (up / 6.5) ** .5 if cut else -1; b = pon(t, t - g, 24, 7) if g > 0 else 0; yr = (.05 * math.sin(t * 22) if not cut else 0)
    e = kara("fukuro", (0, 0, z + .05 * abs(b)), (0, yr, .22)); m = mat("nuno_f", "#C2552F", .95); [box(p, d, m, bev=.05, par=e) for p, d in (((0, -1.62, .95), (3.4, .08, 1.9)), ((0, 1.62, .95), (3.4, .08, 1.9)), ((-1.68, 0, .95), (.08, 3.2, 1.9)), ((1.68, 0, .95), (.08, 3.2, 1.9)), ((0, 0, .05), (3.4, 3.2, .10)))]
    d = dentaku60((0, 0, .75), .70, 0, "", name="df"); d.parent = e; nobi = .5 * es(t, .3, 1.05)
    for y in (-1.62, 1.62):      # 持ち手。のびて、切れて、はね上がる
        for s in (-1, 1): top = V3((0, y * .25, 3.6 + nobi)) if not cut else V3((s * (.55 + 1.5 * (t - 1.05)), y * .5, 3.4 + .5 * math.exp(-(t - 1.05) * 5) * math.cos((t - 1.05) * 20) - 1.1 * es(t, 1.05, 1.6))); a = V3((s * 1.1, y, 1.75)); sen([a.lerp(top, q) + V3((s * .25 * math.sin(math.pi * q), 0, 0)) for q in np.linspace(0, 1, 14)], .07 * (1 - .35 * nobi), mat("himo_f", "#7A2F18", .9)).parent = e
    if g > 0: wa("waF", (0, 0, .03), 3.6, g / .5, mat("wah2", "#FFF4DC", .5, 3)); rd = random.Random(4); [tama((math.cos(a) * (1.8 + 1.6 * g ** .5) , math.sin(a) * (1.7 + 1.4 * g ** .5), .15 + .4 * g), .22 * max(.01, 1 - g / .9), mat("hokori", "#D9CDB4", 1), (1, 1, .8)) for a in [rd.uniform(0, TAU) for _ in range(16)]]
    q = es(t, .25, .45); fuda("雀荘 →", (1.75, 2.9, 2.9), .52, "#177083", (math.pi / 2, 0, 0), None, q); bou((1.75, 2.95, 0), (1.75, 2.95, 2.6), .06, mat("bou_k", "#7A5230", .7)); s = .06 * b; akari((0, 0, 1.2), 1.3, 1.25); cam((-1.4, -9.8, 4.6 + s), (.15, 0, 1.75 + s), 60, 9)
def s_mini(u=.5):
    """大きな電卓が、しゅっと縮んで、手のひらに落ちる"""
    t = u * D["mini"]; q = es(t, .55, 1.05); room(iro("#C9B07A", "#3E8F9C", q), iro("#5A4526", "#0F3F4A", q), .7); taku()
    if t < 1.05: k = lerp(.74, .13, q); dentaku60((0, 0, 1.0 * math.sin(math.pi * q)), k, .2 + TAU * q, "45")
    h = es(t, .80, 1.25); f = sg(t, 1.0, 1.35); tz = lerp(-1.4, .95, h) + .04 * math.sin(t * 2.4) - .10 * abs(pon(t, 1.35, 14, 7)); H = kara("te", (0, 0, tz)); tama((0, 0, -.20), .92, mat("hada", SKIN, .55, sss=.15), (1.0, 1.05, .40), H); tama((-.82, .22, .02), .26, mat("hada", SKIN, .55, sss=.15), (1, 1.25, .9), H)
    if t >= 1.0: v = es(t, 2.2, 2.9); dentaku72((.02, -.20, tz + .16 + 1.3 * (1 - f * f)), 1.15, (lerp(.10, .62, v), 0, .06 + .05 * math.sin(t * 2)), "45.0" if t > 1.9 else "0"); T("kurabe", "s1", (1.42, -.35, tz + .30 * es(t, 1.5, 1.9) - 1.2 * (1 - es(t, 1.4, 1.8))), RZ(-.2) @ RX(.62), 1.15) if t > 1.4 else None
    q2 = es(t, 3.05, 3.30); q2 > .01 and fuda("1万2,800円", (0, 1.05, 2.0), .40, "#177083", (1.2, 0, 0), None, q2)
    c = es(t, .60, 1.25); akari((0, 0, 1), 1.2, 1.25); cam((lerp(-.8, .3, c), lerp(-9.2, -5.2, c), lerp(5.2, 5.0, c)), (.12, lerp(0, -.25, c), lerp(.8, 1.0, c)), lerp(66, 62, c), 6)
def s_mini_gi(u=.5):
    """部品の町が集まって、小さな黒い板になる → 小さな電卓の中へ"""
    t = u * D["mini_gi"]; q = es(t, .35, 1.35); room("#3E8F9C", "#0F3F4A", .6); taku(yama=False, col=mat("ao_y", "#1D6B78", .5)); rd = np.random.RandomState(5); n = 420; X = np.stack((rd.uniform(-1.9, 1.9, n), rd.uniform(-1.6, 1.6, n), rd.uniform(.05, .3, n)), 1); C = V3((0, 0, 1.25)); a = 3.4 * q; g = (1 - q) ** 1.2 * .97 + .03; c, s = math.cos(a), math.sin(a)
    if q < .995:
        P = np.stack(((X[:, 0] * c - X[:, 1] * s) * g, (X[:, 0] * s + X[:, 1] * c) * g, X[:, 2] * (1 - q) + q * 1.25 + math.sin(math.pi * q) * X[:, 2] * 3), 1)
        for j, (col, me_) in enumerate((("#C9862E", 0), ("#D9DEE0", .8), ("#D8452F", 0), ("#F1C84B", 0))): tsubu([V3(v) for v in P[j::4]], .075 * (1 - .55 * q), mat("tb_" + col, col, .3, .1, me_), 8, list(range(j, n, 4)))
    v = es(t, 1.10, 1.40); w = es(t, 1.85, 2.55); p = C.lerp(V3((.30, -.12, .52)), w)
    if v > .01:
        e = kara("chip", p, (lerp(.75, 0, w), 0, lerp(.35 * math.sin(t * 2.5), 0, w)), None, v * lerp(1.9, .60, w)); hk((0, 0, 0), (.90, .90, .12), "#14181C", .15, e, .25, n="chipb"); hk((0, 0, .064), (.34, .34, .01), "#F1C84B", .1, e, .2, n="chipc", metal=.9); [hk((sx * .50, -.36 + .12 * j, -.03), (.12, .05, .03), "#D9DEE0", .1, e, .2, n=f"ch{sx}{j}", metal=.9) for sx in (-1, 1) for j in range(7)]
        wa("waC", C, 1.7, (t - 1.35) / .5, mat("wac", "#7FE3FF", .5, 4), (1.0, 0, 0))
    k = es(t, 1.65, 2.05); k > .01 and dentaku72((0, 0, lerp(-1.2, .10, k)), 2.0, (0, 0, .0), "45.0" if t > 2.65 else "", suke=1.0)
    akari((0, 0, 1), 1.2, 1.0); point((0, -1.0, 2.4), 55, "#BFE6FF", .3); cam((lerp(-.8, .6, u), -6.2, 5.2), (0, 0, .75), 62, 7)
def s_mini_ng(u=.6):
    """えんぴつの先が、となりのボタンを押す → 数字が全部消える"""
    t = u * D["mini_ng"]; o1 = .55 < t < .78; bad = 1.10 < t < 1.40; rm = es(t, 1.10, 1.22); room(iro("#3E8F9C", "#8F3A3A", rm), iro("#0F3F4A", "#2E0D10", rm), .65); taku(yama=False); tx = "45.0" if t < .55 else "45+8" if t < 1.10 else "0"
    e = dentaku72((0, 0, 0), 2.7, (0, 0, 0), tx, (2, 1) if o1 else (1, 3) if bad else None, aka=t >= 1.10); f = lambda c, r: V3(((.10 + .165 * c) * 2.7, (.27 - .18 * r) * 2.7, .455 * 2.7)); P = michi(t, (0, tuple(f(2, 1) + V3((.6, -.7, .9)))), (.55, tuple(f(2, 1))), (.78, tuple(f(2, 1))), (.92, tuple(f(1.6, 2) + V3((0, 0, .5)))), (1.12, tuple(f(1, 3))), (1.40, tuple(f(1, 3))), (2.3, tuple(f(1, 3) + V3((.9, -.8, 1.2))))); enpitsu(P, (.42, .42, 0), 1.5)
    s = .05 * pon(t, 1.12, 30, 8); akari((0, 0, .8), 1.1, 1.2); cam((lerp(-.7, .1, u), -5.4, 5.2 + s), (0, -.05, .7 + s), 52, 6)
HYO0 = [("", "点数", "スコア"), ("ゆう", "35000", "45.0"), ("さと", "28000", "8.0"), ("けん", "21000", "-19.0"), ("みさ", "16000", "-34.0"), ("合計", "100000", "0.0")]
def s_hyo(u=.6):
    """1つ直すと、スコアが全部、計算し直される"""
    t = u * D["hyo"]; room("#6E5A3A", "#241A0E", .6); taku(yama=False, col=mat("tsukue", "#8E6236", .5, coat=.2)); fix = t > 2.95; A = [list(r) for r in HYO0]
    if not fix: A[2][1] = "38000" if t < 2.35 else "2" + "8000"[:int(sg(t, 2.35, 2.85) * 4.99)]; A[2][2], A[5][1], A[5][2] = "18.0", "110000", "10.0"
    n = t - 2.95; [A[j].__setitem__(2, "") for j in range(1, 6) if fix and n < .07 * j]; pasokon((0, .3, 0), 1.0, lerp(-.14, .10, u), A, (1, 2) if 1.75 < t < 2.95 else (2, 5) if n > .5 else None)
    [T(f"hako{i}", c, (2.55 + .27 * (i % 3), -1.5 + .36 * (i // 3), .085), RZ(.1), 1.0) for i, c in enumerate(("z1", "z2", "z3", "z4", "p1", "s1"))]; c = es(t, 1.2, 2.1); akari((0, -.5, 1.6), 1.3, .95); cam((lerp(-1.9, -.4, c), lerp(-11.0, -6.9, c), lerp(4.4, 2.7, c)), (0, 0, lerp(1.75, 2.05, c)), lerp(56, 74, c), 8)
def s_hyo_ng(u=.6):
    """夜の町。明かりがついているのは、集計係の家の、パソコンの光だけ。ほかの3人の家は、まっ暗"""
    t = u * D["hyo_ng"]; sora("#050A1E", "#16254A", .5); box((0, 0, -.25), (40, 40, .5), mat("yo_ji", "#22342E", .95), bev=0); R = [(-1.55, 1.6, "#7A5A48", .2), (1.60, 1.9, "#5A6672", -.2), (1.55, -.75, "#6E5F46", -.15)]
    for i, (x, y, c, r) in enumerate(R):
        ie((x, y, 0), 1.7, 1.5, 1.15, c, 1.0, r)
        for o in list(bpy.data.objects):      # 寝ている家の窓は、消えている
            if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].node_tree and o.data.materials[0].node_tree.nodes.get("Principled BSDF") and o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value > .3 and o.parent and o.parent.name.startswith("ie") and not o.get("keshi"): o.data = o.data.copy(); o.data.materials[0] = mat("mado_kuro", "#0E1524", .3); o["keshi"] = 1
        hk((x + .02 + math.sin(-r) * .78, y - .78, .62), (.52, .05, .46), "#0E1524", .1, None, .3, n=f"mado{i}"); q = es(t, .25 + .18 * i, .45 + .18 * i); q > .01 and ji("Z", (x + .75 + .06 * math.sin(t * 3 + i), y - .5, 2.0 + .25 * sg(t, .3, 3)), .42 * q, "#9FB6E8", 1.0)
    ie((-1.45, -1.1, 0), 2.1, 1.8, 1.35, "#A8683A", 1.0, .12); f = .85 + .15 * math.sin(t * 17); hk((-1.36, -2.03, .72), (.86, .05, .66), "#0A3A22", .08, None, .3, 1.4 * f, rot=(0, 0, .12), n="mado_h"); [ji(tx, (-1.35 + .02 * j, -2.075, .88 - .13 * j), .11, "#8CFFBE", 4 * f, (math.pi / 2, 0, .12)) for j, tx in enumerate(("35000   45.0", "28000    8.0", "21000  -19.0"))]; point((-1.2, -3.0, .8), 26 * f, "#58FF9A", .4)
    light((-4, -5, 8), (0, 0, 0), 520, "#8FA8FF", 4); c = es(t, .2, 2.6); cam((lerp(.2, -.3, c), lerp(-12.5, -10.5, c), lerp(6.4, 5.2, c)), (.05, 0, .9), 64, 9)
def s_sha_ng(u=.7):
    """スコア表の写真の上に、ほかの写真が、どんどん積もっていく"""
    t = u * D["sha_ng"]; room("#3A6E8A", "#0E2A3C", .65); taku(yama=False, col=mat("sora_y", "#2C5A74", .7)); e = kami((0, .1, .03), .92, (0, 0, .05), kotae=4, gokei="0"); hk((0, .1, .014), (1.95, 2.55, .02), "#FFFFFF", .1, None, .6, rot=(0, 0, .05)); rd = random.Random(7)
    for i in range(24):
        a, dl = rd.uniform(-.5, .5), .42 + .068 * i; x, y = rd.uniform(-.85, .85), rd.uniform(-.85, 1.0); f = sg(t, dl, dl + .30); kind = i % 4
        if f <= 0: continue
        q = kara(f"ph{i}", (x, y, .05 + .032 * i + 4.2 * (1 - f) ** 1.5), (.5 * (1 - f), .6 * (1 - f), a), None, 1.0); hk((0, 0, 0), (1.35, 1.05, .022), "#FFFFFF", .15, q, .5, n=f"ph{i}w"); hk((0, 0, .014), (1.23, .93, .008), ("#F6C65A", "#7CC4E8", "#F2A0A8", "#9BD08A")[kind], .1, q, .6, n=f"ph{i}c")
        if kind == 0: tama((0, -.05, .03), .27, mat("neko", "#F08A2C", .8), (1.1, .95, .12), q); [tama((s * .17, .20, .03), .10, mat("neko", "#F08A2C", .8), (.8, 1.2, .2), q) for s in (-1, 1)]; [tama((s * .10, -.02, .06), .032, mat("kurome", "#1B1D20", .3), (1, 1, .3), q) for s in (-1, 1)]      # いつもの猫
        elif kind == 1: tama((.25, .20, .025), .13, mat("hi", "#FFE27A", .5, 1), (1, 1, .1), q); [tama((x_, -.25, .025), .34, mat("yama", "#2F8F58", .9), (1.2, .7, .08), q) for x_ in (-.25, .25)]
        elif kind == 2: cyl((0, 0, .03), .28, .03, mat("sara", "#FFFFFF", .3), 32, .01).parent = q; tama((0, 0, .06), .17, mat("ichi", "#D8322B", .4), (1, 1, .35), q)
        else: [hk((-.32 + .32 * j, -.05, .03), (.20, .5, .02), c, .3, q, .7) for j, c in enumerate(("#E75620", "#177083", "#F0C34A"))]
    akari((0, 0, .8), 1.15, 1.2); cam((lerp(-.6, .4, u), -5.4, lerp(5.6, 6.2, u)), (0, .05, .25), 60, 7)
def s_matome(u=.5):
    """分かれた層が、1枚のスマホにもどって、卓に着地する"""
    t = u * D["matome"]; w = 1 - es(t, .35, 1.65); room(iro("#8FB7A6", "#123A44", w), iro("#1C4A4C", "#04141A", w), .65); taku(); tenbos(t, (2.05,)); d = es(t, 1.65, 2.05); z = lerp(lerp(2.0, 2.45, w), 1.86, d); sumaho((0, 0, z + .05 * math.sin(t * 2.2) * w), 1.24, (-.10 * (1 - w), 0, lerp(.14, .62, w) + TAU * (1 - es(t, .5, 1.75))), w, t, "sm"); wa("waM", (0, 0, .03), 2.6, (t - 2.05) / .45, mat("wah", "#FFE27A", .5, 4)); [wa(f"wk{j}", (0, .05, z), 1.9, (t - 1.62 - .08 * j) / .4, mat("wak", "#7FE3FF", .5, 4), (math.pi / 2, 0, 0)) for j in range(2)]
    akari((0, 0, 1.4), 1.2, 1.25); c = 1 - w; cam((lerp(.4, -.5, c), lerp(-8.8, -8.4, c), lerp(3.9, 4.8, c)), (0, .05, lerp(2.25, 1.6, c)), 72, 9)
SH = dict(hensen=s_hensen, op=s_op, shiki=s_shiki, den=s_den, den_gi=s_den_gi, den_ng=s_den_ng, mini=s_mini, mini_gi=s_mini_gi, mini_ng=s_mini_ng, hyo=s_hyo, hyo_ng=s_hyo_ng, sha_ng=s_sha_ng, matome=s_matome)
KIRI["hensen"] = tuple(a / D["hensen"] for a in HEN[1:])
if __name__ == "__main__": main(SH, {})

# -*- coding: utf-8 -*-
"""「ポンは、鉄砲の音？」の場面（台本＝daihon_an.py の densetsu・調べたこと＝docs/video-ideas.md「24」）。部品は kagaku3d.py
米倉の伝説を、紙の人形しばい（幕・とびだす絵本・書き割り）で見せる。人は、棒の付いた紙の人形だけ。鉄砲は、ポンという煙と、ポン菓子が出る、おどかす筒
  CZ_FONT=<Noto Sans JP の太字> CZ_FUDE=<筆の字> bpyvenv/bin/python tools/b3d/densetsu3d.py --shots op,pon@.6 --size 360x640 --samples 24 --out <フォルダ>"""
from kagaku3d import *
from xmas3d import _mesh
import kagaku3d as _KG
_SQ = [0]; _add0 = X3.add
def add(o, col=None):
    """作った順の番号を付ける（部品の名前を、いつも同じにするため）"""
    _SQ[0] += 1; _add0(o, col); o["sq"] = _SQ[0]; return o
X3.add = _KG.add = add
def nadzuke():
    """名前のある親（kara）の部品に、親の名前＋番号を付ける。出たり消えたりする物があっても、動きの検査が、となりの物と取りちがえない"""
    K = {}; [K.setdefault(o.parent.name, []).append(o) for o in bpy.data.objects if o.parent and o.parent.instance_type != "VERTS"]
    def f(e, tag, L):
        for i, c in enumerate(sorted(L.get(e, []), key=lambda c: c["sq"])): old = c.name; c.name = f"{tag}_{i}"; f(old, f"{tag}_{i}", L)
    [f(o.name, o.name, K) for o in [o for o in bpy.data.objects if o.parent is None and o.name in K]]
D = dict(op=3.042, kura=3.423, pin=1.997, so=2.832, man=2.083, kaze=2.584, chun=2.402, hatsu=2.114, ho=2.801, pon=2.588, na=2.629, uso=2.936, demo=3.241)      # 場面の長さ（秒。rt.json）
out3 = lambda x: 1 - (1 - cl(x)) ** 3
def pop(t, d=.30):
    """ぽんと出て、少し行きすぎて、もどる大きさ"""
    return smooth(t / d) * (1 + .16 * math.sin(math.pi * cl(t / (d * 1.9))))
def kara(nm, p=(0, 0, 0), rot=(0, 0, 0), par=None, k=1.0):
    e = add(bpy.data.objects.new(nm, None)); e.location = p; e.rotation_euler = rot; e.scale = (k,) * 3; e.parent = par; return e
def tori_(o, e): o.parent = e; return o
# ---- 紙の切りぬき ----
def ita(key, P, p, m, d=.03, par=None, rot=(0, 0, 0)):
    """紙の板: 形 P（x, z の点）を、厚さ d で切りぬく。表は -y"""
    def f(bm, B):
        n = len(P); q = [[bm.verts.new((x, y, z)) for x, z in P] for y in (-d / 2, d / 2)]; bm.faces.new(q[0]); bm.faces.new(q[1][::-1]); [bm.faces.new((q[0][i], q[1][i], q[1][(i + 1) % n], q[0][(i + 1) % n])) for i in range(n)]; B.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = add(bpy.data.objects.new(key, _mesh(("ita", key, round(d, 4), m.name), f, m))); o.location = p; o.rotation_euler = rot; o.parent = par; return o
maru = lambda r, rz=None, n=40, c=(0, 0): [(c[0] + r * math.cos(TAU * i / n), c[1] + (rz or r) * math.sin(TAU * i / n)) for i in range(n)]
def kyoku(P, n=6):
    """点を、なめらかにつないだ形"""
    R = []; N = len(P)
    for i in range(N):
        a, b, c, d = (P[(i + j) % N] for j in (-1, 0, 1, 2))
        for q in range(n): t = q / n; R.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return R
KAMI = lambda c, e=0: mat("kami" + c + str(e), c, .85, e)
DAN = "#B98A56"      # 書き割りのうらの、だんボール
def oka(key, L, H, col, y, z0=-1.2, seed=1, par=None, d=.05):
    """紙の丘"""
    return ita(key, [(-L, z0)] + [(-L + 2 * L * i / 40, H * (.6 + .4 * math.sin(i * .21 + seed)) + .06 * math.sin(i * .6 + seed * 2)) for i in range(41)] + [(L, z0)], (0, y, 0), KAMI(col), d, par)
def kumo(nm, p, k=1.0, col="#F4E6C8", par=None):
    o = ita("kumo", kyoku([(-.9, -.12), (-.75, .1), (-.5, .14), (-.35, .36), (0, .42), (.25, .26), (.55, .28), (.72, .08), (.95, -.08), (.6, -.2), (0, -.16), (-.5, -.22)]), p, KAMI(col), .03, par); o.scale = (k,) * 3; o.name = nm; return o
def tsuki(p, r, e=1.5, yami=0.0):
    """紙の月（うしろから明かり）と、うすい輪"""
    x = kara("tsuki", p); [ita(f"wa{i}", maru(r * q, n=72), (0, .10 + .05 * i, 0), mat(f"tsukiwa{i}", c, .9, g), .02, x) for i, (q, c, g) in enumerate(((1.13, "#D9A860", .45), (1.28, "#8F6C6A", .22)))]
    ita("tsuki", maru(r, n=72), (0, 0, 0), mat("tsuki", "#FFE9B0", .8, e), .05, x); [ita(f"ana{i}", maru(r * q, r * q * .8), (a * r, -.03, b * r), mat("ana", "#F2CF86", .9, e * .75), .012, x) for i, (a, b, q) in enumerate(((-.42, .30, .17), (.30, .48, .10), (.44, -.28, .20), (-.20, -.46, .12)))]; return x
def maku(u, W=1.75, y=-1.0, top=4.6, z0=-.02, ue=3.55, col="#A81E2C"):
    """しばいの幕。u＝0 で閉じている・1 で左右に開く"""
    m = mat("maku" + col, col, .75, 0, sss=.05); g = mat("fusa", "#E3B04B", .45, metal=.5)
    for s in (-1, 1):
        w = lerp(W * 1.02, W * .16, u); A = lerp(.05, .085, u); V = []; n, h = 110, 14
        for j in range(h + 1):
            t = j / h; nige = w * (1 - .22 * u * math.sin(math.pi * min(1, t * 1.15)))
            V += [(s * (W - nige * i / n), y + A * math.sin(TAU * 7.5 * i / n + .5 * math.sin(t * 3)), lerp(z0, top, t)) for i in range(n + 1)]
        me = bpy.data.meshes.new("maku"); me.from_pydata(V, [], [(a, a + 1, a + n + 2, a + n + 1) for j in range(h) for i in range(n) for a in (j * (n + 1) + i,)]); me.materials.append(m); me.shade_smooth(); add(bpy.data.objects.new(f"maku{s}", me))
        sen([(s * (W - w * i / n), y - .01 + A * math.sin(TAU * 7.5 * i / n), z0 + .10) for i in range(n + 1)], .028, g).name = f"mfusa{s}"
    n = 150; V = []
    for j in range(9): V += [(-W * 1.1 + 2.2 * W * i / n, y - .16 + .05 * math.sin(i * .62), lerp(top, ue - .26 * abs(math.sin(i / n * math.pi * 5)), j / 8)) for i in range(n + 1)]
    me = bpy.data.meshes.new("ue"); me.from_pydata(V, [], [(a, a + 1, a + n + 2, a + n + 1) for j in range(8) for i in range(n) for a in (j * (n + 1) + i,)]); me.materials.append(m); me.shade_smooth(); add(bpy.data.objects.new("mue", me)); sen([(-W * 1.1 + 2.2 * W * i / n, y - .18 + .05 * math.sin(i * .62), ue - .26 * abs(math.sin(i / n * math.pi * 5))) for i in range(n + 1)], .030, g).name = "muef"
def butai(W=2.4, y0=-1.7, y1=2.6, z=0.0, col="#7A4A2A"):
    """舞台の板の間と、足もとの明かり"""
    a = mat("yukaita" + col, col, .8); [box((0, y0 + (y1 - y0) * (i + .5) / 9, z - .08), (W * 2, (y1 - y0) / 9 - .012, .16), a, bev=.01) for i in range(9)]; box((0, y0 - .06, z - .3), (W * 2, .10, .62), mat("maeita", "#4A2416", .75), bev=.02)
def ashimoto(y=-1.55, xs=(-1.0, -.35, .35, 1.0), z=0.0, e=14):
    for x in xs: q = tama((x, y, z + .02), .11, mat("kai", "#D9A53A", .35, metal=.7), (1, .55, 1)); tama((x, y + .05, z + .06), .06, mat("denkyu", "#FFE0A0", .5, 7)); point((x, y + .20, z + .16), e, "#FFC878", .10)
# ---- すずめ ----
def suzume(nm, p, k=1.0, yaw=0.0, hane=0.0, fat=1.0, kuchi=0.0, tilt=0.0, nod=0.0, boushi=False, me=1.0, roll=0.0):
    """ころんとした、すずめ（顔は -y）。hane＝羽を広げる 0〜1.6・fat＝おなか・kuchi＝くちばしを開く・me＝目を開く"""
    e = kara(nm, p, (tilt, roll, yaw), None, k); br, cr, dk, w2 = mat("sz_br", "#A5623A", .75, sss=.05), mat("sz_cr", "#FFF1DA", .8, sss=.1), mat("sz_dk", "#33231C", .5), mat("sz_w2", "#7A432A", .8); og = mat("sz_og", "#E59A35", .5)
    tama((0, 0, .25), .255, cr, (fat, fat * .98, .94), e); tama((0, .055, .275), .252, br, (fat * 1.0, fat * .96, .94), e)
    h = kara(nm + "h", (0, -.03 - .05 * (fat - 1), .47 + .02 * (fat - 1)), (nod, 0, 0), e); tama((0, 0, .09), .205, br, (1.04, 1, .93), h); tama((0, -.040, .045), .190, cr, (1.02, 1, .92), h)
    for s in (-1, 1):
        tama((s * .158, -.118, .010), .040, mat("sz_ho", "#6B3A28", .7), (.5, .7, .7), h); tama((s * .080, -.196, .070), .040, dk, (1, .6, 1.15 * max(.12, me)), h); tama((s * .070, -.219, .088), .014, mat("sz_hi", "#FFFFFF", .3, 2), (1, .6, max(.12, me)), h); tama((s * .122, -.172, .012), .030, mat("sz_pk", "#F5A58E", .8), (1, .45, .65), h)
        v = kara(f"{nm}v{s}", (s * .205 * fat, .02, .36), (.15, -s * hane, 0), e); q = tama((s * .035, .03, -.125), .165, w2, (.36, .95, 1.05), v); tama((s * .062, .02, -.10), .12, br, (.34, .9, .85), v); tama((s * .098, .02, -.10), .028, cr, (.4, 2.6, .8), v)
        for x in (-.03, .0, .03): bou((s * .09, -.06, .03), (s * .09 + x, -.15, .008), .012, og, None, e)
    kb = mat("sz_kb", "#5A4030", .45); bou((0, -.200, .036 + .012 * kuchi), (0, -.290, .030 + .045 * kuchi), .032, kb, .004, h); bou((0, -.200, .024 - .008 * kuchi), (0, -.272, .020 - .055 * kuchi), .026, kb, .004, h); tama((0, -.150, -.092), .042, kb, (1.0, .6, .5), h); o = box((0, .33, .25), (.13, .28, .035), w2, (.35, 0, 0), .015, e)
    if boushi: w = mat("wara", "#E3BD68", .9); cyl((0, .0, .235), .30, .025, w, 40, .01).parent = h; tama((0, 0, .245), .165, w, (1, 1, .75), h); fuchi((0, 0, .262), .165, mat("himo", "#C23B34", .7), .017, 40).parent = h
    return e
def kage(nm, p, k, f, m, s=1, roll=0.0):
    """影絵のすずめ（横向き。s＝1 で右へ飛ぶ）。f＝羽の進み"""
    e = kara(nm, p, (0, -roll, 0)); e.scale = (k * s, k, k); ita("kg_t", kyoku([(-.62, .10), (-.30, .05), (0, .16), (.20, .20), (.34, .19), (.42, .12), (.56, .07), (.40, .02), (.22, -.12), (-.05, -.15), (-.32, -.05), (-.60, -.04)], 4), (0, 0, 0), m, .02, e); w = ita("kg_h", kyoku([(.16, 0), (.06, .30), (-.18, .55), (-.30, .52), (-.28, .28), (-.16, 0)], 4), (0, -.015, .06), m, .02, e); w.scale = (1, 1, .95 * math.sin(f) if abs(math.sin(f)) > .08 else .08); return e
# ---- 番をする人（棒の付いた、紙の人形）----
HEI = ("#2E7F8C", "#C98A2B", "#7C5AA0", "#4C8F56")
def heishi(nm, p, k=1.0, i=0, yaw=0.0, ude=0.0, kabuto=True, me=1.0, tsutsu=False):
    """兵士の紙人形。i＝服の色・ude＝腕を上げる角度・me＝目を開く"""
    e = kara(nm, p, (0, 0, yaw), None, k); c = HEI[i % 4]; A = KAMI(c); dk = KAMI("#3A2A2A"); sk = KAMI("#F6CFA4"); gd = KAMI("#E6BE62"); bou((0, .03, -.55), (0, .03, .3), .022, mat("bou", "#D8B27A", .7), None, e)
    ita("hei_a", [(-.16, 0), (-.03, 0), (-.03, .16), (.03, .16), (.03, 0), (.16, 0), (.18, .2), (-.18, .2)], (0, .012, 0), dk, .02, e); ita("hei_d", kyoku([(-.27, .13), (-.20, .45), (-.17, .62), (0, .66), (.17, .62), (.20, .45), (.27, .13), (0, .10)]), (0, 0, 0), A, .025, e)
    [ita(f"hei_y{j}", [(-.15 - .012 * j, .50 - .11 * j), (.15 + .012 * j, .50 - .11 * j), (.15 + .014 * j, .42 - .11 * j), (-.15 - .014 * j, .42 - .11 * j)], (0, -.022, 0), gd, .012, e) for j in range(3)]
    for s in (-1, 1): u_ = kara(f"{nm}u{s}", (s * .17, -.03, .57), (0, -s * (.35 + (ude if s > 0 or not tsutsu else 0)), 0), e); ita("hei_u", kyoku([(-.06, .03), (.06, .03), (.075, -.24), (-.075, -.24)]), (0, 0, 0), A, .02, u_); ita("hei_te", maru(.06, n=20), (0, -.004, -.27), sk, .02, u_)
    h = kara(nm + "k", (0, -.045, .80), (0, 0, 0), e); ita("hei_f", maru(.215, .20), (0, 0, 0), sk, .025, h)
    for s in (-1, 1): q = ita("hei_m", maru(.026, .034, 20), (s * .078, -.02, -.015), dk, .012, h); q.scale.z = max(.15, me); ita("hei_h", maru(.034, .024, 20), (s * .135, -.019, -.075), KAMI("#F0A080"), .010, h)
    ita("hei_k", kyoku([(-.04, -.075), (0, -.088), (.04, -.075), (0, -.104)]), (0, -.02, 0), KAMI("#B5503A"), .010, h)
    if kabuto: kabuto_(kara(nm + "b", (0, -.025, .05), (0, 0, 0), h), c)
    return e
def kabuto_(e, c="#2E7F8C"):
    ita("kb", [(-.25, 0)] + [(-.235 * math.cos(a), .235 * math.sin(a)) for a in np.linspace(0, math.pi, 18)] + [(.25, 0)], (0, 0, 0), KAMI("#56616B"), .03, e); ita("kb2", [(-.27, -.03), (.27, -.03), (.26, .045), (-.26, .045)], (0, -.02, 0), KAMI("#E6BE62"), .016, e); ita("kb3", kyoku([(-.02, .22), (-.09, .36), (.0, .44), (.09, .36), (.02, .22)]), (0, .005, 0), KAMI("#D2402F"), .02, e); return e
KURAK = [(-.56, 0), (-.56, .92), (-.86, .88), (-.48, 1.18), (-.62, 1.17), (-.27, 1.42), (-.36, 1.41), (0, 1.74), (.36, 1.41), (.27, 1.42), (.62, 1.17), (.48, 1.18), (.86, .88), (.56, .92), (.56, 0)]      # 影絵の米倉
# ---- 米倉・たわら・筒・煙・ポン菓子 ----
def kura(nm, p, k=1.0, z=1.0):
    """丸い米倉（わらの屋根・白いかべ・米の字）"""
    e = kara(nm, p, (0, 0, 0), None, k); w, r, b = mat("kabe", "#F6E7C8", .85), mat("yane", "#C9923E", .9), mat("obi", "#A5512E", .8); tori_(cyl((0, 0, .55), .62, 1.1, w, 64, .02), e); [tori_(cyl((0, 0, h), .635, .07, b, 64), e) for h in (.06, .40, 1.04)]
    for j, (a, q, h) in enumerate(((.86, .50, .30), (.62, .26, .28), (.36, .03, .34))): tori_(cyl((0, 0, 1.20 + .25 * j), a, h, r if j % 2 == 0 else mat("yane2", "#B57E30", .9), 64, 0, q), e)
    tori_(tama((0, 0, 1.92), .07, mat("tama_", "#D2402F", .5)), e); ita("kome_m", maru(.27, n=48), (0, -.655, .72), KAMI("#A5512E"), .02, e); tori_(moji("米", (0, -.675, .72), .40, "#FFF3D6"), e); return e
def moji(tx, p, size, col="#FFFFFF", emit=0, rot=(math.pi / 2, 0, 0), atsu=.02):
    c = bpy.data.curves.new("ji", "FONT"); c.font = bpy.data.fonts.load(os.environ["CZ_FUDE"], check_existing=True); c.body = tx; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = atsu; c.materials.append(mat("ji" + col + str(emit), col, .55, emit)); o = add(bpy.data.objects.new("ji", c)); o.location = p; o.rotation_euler = rot; return o
def tawara(p, k=1.0, yaw=0.0):
    """米だわら（横向き）"""
    e = kara("twr", p, (0, 0, yaw), None, k); a = mat("wara2", "#DDB25E", .9); b = mat("nawa", "#9C6B2C", .9); o = cyl((0, 0, .17), .17, .50, a, 32, .05); o.rotation_euler = (0, math.pi / 2, 0); o.parent = e
    for x in (-.15, 0, .15): fuchi((x, 0, .17), .174, b, .014, 32, (0, math.pi / 2, 0)).parent = e
    [tori_(cyl((s * .255, 0, .17), .10, .02, b, 24), e).__setattr__("rotation_euler", (0, math.pi / 2, 0)) for s in (-1, 1)]; return e
def tsutsu(nm, p, dir_, L=1.0, r=.16, col="#B9742F", iro=None):
    """おどかすための筒（ラッパのように、口が広い。おもちゃの形）"""
    d = V3(dir_).normalized(); p = V3(p); e = kara(nm, p, d.to_track_quat("Z", "Y").to_euler()); m = mat("tsu" + col, col, .32, metal=.75); g = mat("tsug", "#F0C865", .3, metal=.8); q = r * 1.3
    tori_(cyl((0, 0, -L / 2), r * .86, L, m, 48), e); [fuchi((0, 0, -L * a), r * .90, g, r * .12, 48).__setattr__("parent", e) for a in (.35, .72)]; fuchi((0, 0, 0), r, mat("tsui" + iro, iro, .35, .15, coat=.5) if iro else g, r * .20, 56).parent = e; iro and fuchi((0, 0, .012), r * .80, g, r * .07, 56).__setattr__("parent", e); tori_(cyl((0, 0, .004), r * .90, .012, mat("ana_", "#1A1010", .95), 48), e); return e
def moku(nm, p, t, R=.5, seed=1, n=11, life=.9, col="#FFF8EA", up=.25):
    """ポンという煙: 丸い雲が、ふくらんで、小さくなって消える。t＝出てからの秒"""
    rd = random.Random(seed); G = [(rd.uniform(0, TAU), rd.uniform(-.6, 1), rd.uniform(.45, 1), rd.uniform(.32, .55), rd.uniform(0, .12)) for _ in range(n)]; m = mat("moku" + col, col, .95, .22, sss=.2)
    for i, (a, b, d, r, w) in enumerate(G):
        q = (t - w * .5) / life
        if not 0 < q < 1: continue
        g = out3(q * 2.6); s = g * (1 - smooth((q - .40) / .60)); r_ = R * d * g * (1 + .25 * q); setattr(tama(V3(p) + V3((r_ * math.cos(a) * math.sqrt(1 - .6 * b * b), r_ * math.sin(a) * .6, r_ * b * .75 + up * q)), 1.0, m, (max(.002, R * r * s),) * 3), "name", f"{nm}{i}")
KOME = ("#FFF6E0", "#FFE3A8", "#FFD0C4")
def tsubuP(P, r, m, ids):
    """ふくらんだ米の粒（丸が4つくっついた形）を、頂点に並べる"""
    def f(bm, B):
        for x, y, z, q in ((0, 0, 0, .78), (.62, .1, .25, .56), (-.45, -.25, .45, .54), (-.1, .3, -.55, .58)): B.ops.create_icosphere(bm, subdivisions=2, radius=r * q, matrix=Matrix.Translation((x * r, y * r, z * r)))
        for q in bm.faces: q.smooth = True
    me = bpy.data.meshes.new("pts"); me.from_pydata([tuple(p) for p in P], [], []); o = add(bpy.data.objects.new("pts", me)); o["ids"] = [int(i) for i in ids]; b = add(bpy.data.objects.new("tsubu_tama", _mesh(("pop", round(r, 6), m.name), f, m))); b.parent = o; o.instance_type = "VERTS"; return o
def hanabi(nm, p, t, R, seed, col, n=170, life=1.5):
    """ポン菓子の花火: 玉の形に、同じ速さで広がって、ゆっくり落ちて消える（外の輪と、中の輪）"""
    if not 0 < t < life: return
    rd = random.Random(seed); Q = [(V3((rd.gauss(0, 1), rd.gauss(0, 1) * .6, rd.gauss(0, 1))).normalized(), (1.0 if i % 5 < 3 else .55) * rd.uniform(.94, 1.04)) for i in range(n)]; g = (1 - math.exp(-4.2 * t)) * R; s = smooth(t / .08) * (1 - smooth((t - life * .6) / (life * .4)))
    for c in (0, 1): L = [(i, V3(p) + a * w * g + V3((0, 0, -.28 * t * t))) for i, (a, w) in enumerate(Q) if (i % 5 < 3) == (c == 0)]; setattr(tsubuP([q for _, q in L], .050 * max(.03, s), mat("hana" + col[c], col[c], .8, .9), [i for i, _ in L]), "name", f"{nm}{c}")
def ponG(nm, p, t, v=2.6, n=120, seed=3, r=.034, dir_=(0, -.2, 1), hiro=.6, g=3.0, kaze=0.0, life=1.6, yuka=None, hika=.0):
    """ポン菓子の粒が、飛び出して落ちる（3色）。粒ごとの数は、先に全部引く"""
    if not 0 < t < life: return
    rd = random.Random(seed); d = V3(dir_).normalized(); Q = [(V3((rd.gauss(0, 1), rd.gauss(0, 1), rd.gauss(0, 1))).normalized() * hiro * rd.uniform(.1, 1) + d, v * rd.uniform(.35, 1), rd.randrange(3)) for _ in range(n)]; s = smooth(t / .10) * (1 - smooth((t - life * .72) / (life * .28)))
    for c in range(3):
        P, I = [], []
        for i, (a, w, c_) in enumerate(Q):
            if c_ != c: continue
            k = (1 - math.exp(-2.2 * t)) / 2.2; q = V3(p) + a * w * k * 1.6 + V3((kaze * t * t * .5, 0, -g * t * t / 2 * .55))
            if yuka is not None: q.z = max(q.z, yuka + r)
            P.append(q); I.append(i)
        P and setattr(tsubuP(P, r * 1.12 * max(.03, s), mat(f"kome{c}{hika}", KOME[c], .8, hika, sss=.2), I), "name", f"{nm}{c}")
def koban(nm, p, rot=(0, 0, 0), k=1.0):
    """丸い金貨（まん中に四角の穴の絵）"""
    e = kara(nm, p, rot, None, k); g = mat("kinka", "#F2B632", .28, metal=.85); tori_(cyl((0, 0, 0), .15, .035, g, 40, .008), e); [tori_(fuchi((0, 0, s * .018), .132, g, .010, 40), e) for s in (-1, 1)]; [box((0, 0, s * .0185), (.060, .060, .004), mat("kinka2", "#8E5A12", .6), bev=0, par=e) for s in (-1, 1)]; return e
def nuno(nm, c, f, base, n=(100, 134), key=None, cut_=.98):
    """牌の絵を、そのまま布や紙にする。f(s, t)＝場所（s, t は -1〜1。s＝左右・t＝上下）"""
    global _OM
    if c not in _OM: _OM[c] = omote(c, n)
    X, Y, d, col = _OM[c]; h, w = d.shape; S_, T_ = np.linspace(-1, 1, w), np.linspace(-1, 1, h); V = [f(s, t) for t in T_ for s in S_]; I = np.arange(h * w).reshape(h, w); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4).tolist(); me = bpy.data.meshes.new(nm); me.from_pydata(V, [], F); m = mat("nunoiro", "#FFFFFF", .85)
    if not any(q.type == "VERTEX_COLOR" for q in m.node_tree.nodes): q = m.node_tree.nodes.new("ShaderNodeVertexColor"); q.layer_name = "iro"; m.node_tree.links.new(q.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    a = me.color_attributes.new("iro", "FLOAT_COLOR", "POINT"); d3 = np.clip(d * 1.3, 0, 1)[..., None]; C = np.array(hx(base)[:3]) * (1 - d3) + col ** 2.2 * d3; a.data.foreach_set("color", np.concatenate([C, np.ones((h, w, 1))], -1).astype(np.float32).ravel()); me.materials.append(m); me.shade_smooth(); return add(bpy.data.objects.new(nm, me))
_OM = {}
def tenohira(nm, p, yaw=0.0, k=1.0, col=SODE[0], L=3.0, sage=.25):
    """上を向けた手のひら（指は -y。袖は、画面の外までのばす）"""
    e = kara(nm, p, (0, 0, yaw), None, k); m = mat("hada", SKIN, .55, sss=.15); s = mat("sode" + col, col, .8); tama((0, 0, -.09), .34, m, (1.0, .86, .34), e); [(bou((x, -.20, -.07), (x * 1.18, -.46, .03), .066, m, None, e), tama((x * 1.18, -.46, .03), .066, m, (1, 1, 1), e)) for x in (-.21, -.07, .07, .21)]; bou((-.27, .02, -.06), (-.44, -.16, .08), .068, m, None, e); tama((-.44, -.16, .08), .068, m, (1, 1, 1), e); bou((0, .22, -.10), (0, .22 + L, -.10 - sage), .19, s, .26, e); return e
def akari(k=1.0, c="#FFD9A0", c2="#8FA8FF"): light((-3.4, -4.6, 5.4), (0, 0, 1), 430 * k, c, 2.2); light((3.8, -4.2, 3.0), (0, 0, 1), 170 * k, c2, 2.2); light((0, 3.4, 5.6), (0, .3, 1), 200 * k, "#FFFFFF", 2)
def kurukuru(c, p, t, k, nrm=(0, -1, 0), roll=0.0): return face(c, p, nrm, k=k, roll=roll)
# ================ 場面 ================
def s_op(u=.55):
    """幕が開く → 月の夜。すずめの大群が、月をかくして、米倉へ飛んでくる。1羽だけ、月にぶつかって目を回す"""
    t = u * D["op"]; room("#27356E", "#0C1230", .55); butai(); C = V3((.10, 2.0, 2.30)); tsuki(C, 1.12); oka("oka1", 3.4, .75, "#2B3A78", 1.7, seed=2); oka("oka2", 3.4, .42, "#1B2656", 1.1, seed=5)
    ks = KAMI("#121836"); x = kara("kurak", (.52, .9, .0), k=1.0); ita("krk", KURAK, (0, 0, 0), ks, .04, x); ita("mado", maru(.26, n=40), (0, -.03, .52), mat("mado", "#FFC45A", .8, 1.6), .02, x); moji("米", (0, -.05, .52), .36, "#121836").parent = x
    rd = random.Random(7)
    for i in range(130):
        a, h, y, k, f, w, v = rd.uniform(0, 1), rd.gauss(0, .52), rd.uniform(1.0, 1.75), rd.uniform(.22, .44), rd.uniform(0, TAU), rd.uniform(15, 22), rd.uniform(.85, 1.15); q = (t - 1.75 * a + .55) * 1.75 * v - 2.6
        if -2.7 < q < 2.7: kage(f"kg{i}", (q, y, 2.35 + h * (1 - .18 * q) + .30 * math.sin(q * 1.1 + 1) - .10 * q), k, f + w * t, ks, 1, .12 * math.cos(q * 1.1 + 1))
    # 月にぶつかる1羽
    q = t - 1.42; p0 = V3((-2.1, .55, 1.35)); hit = V3((-.42, .60, 2.55)); a = cl((t - .55) / .87)
    if t > .55:
        if q < 0: suzume("don", p0.lerp(hit, a) + V3((0, 0, .5 * math.sin(math.pi * a) * .5)), .82, .9, .9 + .7 * math.sin(t * 26))
        else:
            z = hit.z + .22 * math.sin(min(1, q / .3) * math.pi) - 1.05 * smooth((q - .25) / 1.3); suzume("don", (hit.x - .12 * out3(q / .4), .55, z), .82, .9 * (1 - smooth(q / .25)), .75 + .25 * math.sin(t * 9), me=.15, roll=.30 * math.sin(q * 7) * cl(q * 3))
            for j in range(4): b = TAU * j / 4 + q * 5; h_ = hoshi5((hit.x - .12 + .34 * math.cos(b), .50 + .15 * math.sin(b), z + .72), .085 * smooth(q / .2), mat("hosi", "#FFD24A", .5, 3), .03); h_.name = f"hosi{j}"
    maku(smooth((t + .18) / .95), 1.72, -.6); akari(.75, "#FFD9A0", "#8FA8FF"); ashimoto(-1.5, e=8); cam((0, lerp(-6.2, -5.7, u), 1.75), (0, 0, 1.78), 64, None)
def s_kura(u=.8):
    """とびだす絵本。ページがめくれて、米倉が立ち上がる。すずめが米をつまみ、4人の番人（紙の人形）が、ぴょこんと出る"""
    t = u * D["kura"]; room("#C9793E", "#5A2A1A", .7, "#8A4A28", -.30, .75); kj = mat("peji", "#FBEFD2", .85); hy = mat("hyoshi", "#8E2A2E", .7); box((0, 0, -.22), (3.30, 2.5, .10), hy, bev=.03)
    for s in (-1, 1): [box((s * .79, 0, -.165 + .024 * j), (1.54 - .012 * j, 2.32, .020), kj, bev=.006) for j in range(6)]
    mz = mat("midori_", "#8DB45A", .9); [box((s * .79, .10, -.026), (1.40, 1.95, .008), mz, bev=0) for s in (-1, 1)]
    g = smooth((t - .26) / .62)      # めくれるページ（右から左へ）
    if g < .999: e = kara("mekuri", (0, 0, -.015), (0, -math.pi * g, 0)); box((.77, 0, .004), (1.52, 2.30, .012), kj, bev=.004, par=e); moji("むかし", (.77, -.05, .014), .42, "#8E2A2E", 0, (0, 0, 0), .003).parent = e
    p = smooth((t - .60) / .46); hane = 1 + .10 * math.sin(math.pi * cl((t - .90) / .5))
    if p > .01:
        k = kura("kura", (.0, .42, -.02), 1.22); k.rotation_euler = (-(math.pi / 2) * (1 - p) * .98, 0, 0); k.scale = (1.22, 1.22 * lerp(.12, 1, p), 1.22 * lerp(.3, 1, p) * hane)
        for i, (x, y, z, yw) in enumerate(((-.98, .20, 0, .1), (-1.0, .62, 0, -.1), (-.98, .40, .30, 0), (.98, .22, 0, -.1), (1.02, .64, 0, .15))): w = tawara((x, y, z - .02), .95 * max(.01, pop(t - .80 - .05 * i, .26)), yw); nazuke(w, f"twr{i}")
    # 米をつまむ、すずめ
    for i, (x, y, z, t0, yw) in enumerate(((-.62, -.12, -.02, .95, .5), (.62, -.10, -.02, 1.10, -.5), (-.98, .36, .60, 1.25, .2))):
        q = cl((t - t0) / .50)
        if q > 0: s_ = 1 if x > 0 else -1; b = V3((x, y, z)); a = b + V3((s_ * 1.5, .3, 2.0)); h = max(0, math.sin((t - t0 - .5) * 6.5 + i)) * .07 if q >= 1 else 0; suzume(f"sz{i}", a.lerp(b, smooth(q)) + V3((0, 0, h)), .62, yw, .15 + (1 - q) * (.8 + .5 * math.sin(t * 24)), 1.1, nod=.65 * max(0, math.sin((t - t0) * 9)) if q >= 1 else 0)
    if t > 1.2: rd = random.Random(2); [setattr(tama((rd.uniform(-1.05, 1.05), rd.uniform(-.62, -.28), .0), .024 * smooth((t - 1.2 - .01 * i) / .2) + .0005, mat("kome", "#FFF9EA", .6), (1, 1.5, .8)), "name", f"km{i}") for i in range(42)]
    for i, x in enumerate((-1.08, -.38, .38, 1.08)):
        q = t - 2.08 - .11 * i
        if q > 0: z = -.95 + .97 * pop(q, .24); heishi(f"hei{i}", (x, -.74 - .05 * (i % 2), z), .82, i, .10 * math.sin(t * 5 + i), .35 + .25 * math.sin(t * 9 + i * 2), tsutsu=False); i == 1 and suzume("szk", (x, -.80, z + .93), .40, .2, .1, 1.15, nod=.5 * max(0, math.sin(t * 10)))
    akari(1.15, "#FFE0B0", "#FFC9A0"); cam((lerp(.5, .15, u), -5.6, lerp(3.6, 2.7, u)), (0, .10, .72), 57, None)
def s_pin(u=.8):
    """九筒の丸が、前へのびて、9本の筒になる → ポンと煙。1つの口から、すずめが顔を出す"""
    t = u * D["pin"]; room("#1F6B73", "#0A2B38", .65, "#174F58", -.47, .8); K = 8.8; w, l = TW * K, TL * K; z0 = .95; face("p9", (0, TT * K / 2, z0), (0, -1, 0), k=K); g = smooth((t - .42) / .48)
    for i in range(9):
        a, b = i % 3 - 1, 1 - i // 3; x, z = a * .262 * w, z0 + b * .285 * l; d = V3((a * .10, -1, b * .07)); L = .06 + 1.05 * smooth((t - .40 - .03 * (i * 4 % 9)) / .42)
        if t > .38:
            p = V3((x, -.01, z)) + d.normalized() * L; tp = t - 1.14 - .05 * (i * 5 % 9); hz = -.10 * math.exp(-9 * tp) * math.sin(min(1, tp * 14) * math.pi / 2) if tp > 0 else 0; e = tsutsu(f"tu{i}", p + d.normalized() * hz, d, L + .1, .262, "#B9742F", "#E2402E" if i // 3 == 1 else "#3E6BC4")
            if i == 5: q = smooth((t - .98) / .25); q > .01 and suzume("nozoki", p + V3((0, .16 - .22 * q, -.40 * .9)), .80 * lerp(.5, 1, q), 0, 0, .8, kuchi=.6 * max(0, math.sin(t * 13)))
            elif tp > 0: moku(f"mk{i}_", p + d * .16, tp, .33, i + 3, 8, .72, up=.12); ponG(f"pg{i}_", p, tp, 2.3, 34, 20 + i, .034, d, .55, 2.2, life=1.0)
    akari(1.1, "#FFE3B4", "#A8D8FF"); cam((lerp(-1.6, .55, smooth(u)), -6.6, lerp(1.9, 1.35, u)), (0, -.3, z0 + .02), 68, None)
def s_so(u=.8):
    """八索の、8本の棒が飛び出して → ひもの上で、おなかいっぱいの、すずめ8羽になる。重い1羽で、ひもがたわむ"""
    t = u * D["so"]; room("#7DBB6A", "#2C6B4E", .8); oka("okaA", 3.6, .55, "#4E9152", 2.4, -2, 1); oka("okaB", 3.6, .15, "#3B7A48", 1.6, -2, 4); kumo("kmA", (-.9 + .08 * t, 2.7, 3.15), .8, "#FFF6DC"); kumo("kmB", (1.0 - .06 * t, 2.8, 2.6), .6, "#FFF6DC")
    butai(2.6, -1.3, 1.4, -.55, "#8A5A34"); g = smooth((t - .30) / .4); K = lerp(6.2, 3.0, g); face("s8", (0, lerp(.1, .30, g), lerp(1.05, -.55 + TL * 3.0 / 2, g)), (0, -1, 0), k=K)
    kg = mat("kui", "#7E4E24", .75); [bou((s * 1.62, .32, -.55), (s * 1.62, .32, 2.75), .075, kg) for s in (-1, 1)]; hm = mat("himoA", "#D8452F", .75); L = {}
    for r, z in enumerate((2.18, 1.18)):
        sg = lambda x, r=r: .10 * (1 - (x / 1.62) ** 2) + sum(.045 * smooth((t - 1.05 - .06 * (4 * r + i)) / .15) for i in range(4)) * (1 - (x / 1.62) ** 2) + (.17 * smooth((t - 1.75) / .22) * (1 + .5 * math.exp(-5 * max(0, t - 1.95)) * math.sin(max(0, t - 1.95) * 15)) * max(0, 1 - abs(x - .37) / (1.99 if x < .37 else 1.25)) if r else 0)
        sen([(x, .30, z - sg(x)) for x in np.linspace(-1.62, 1.62, 60)], .030, hm).name = f"himo{r}"; L[r] = (z, sg); [fuchi((s * 1.62, .32, z), .085, hm, .030, 24).__setattr__("name", f"mus{r}{s}") for s in (-1, 1)]
    for i in range(8):
        r, j = divmod(i, 4); x = -1.14 + .76 * j; z, sg = L[r]; ts = .38 + .06 * i; q = cl((t - ts) / .62)
        if q <= 0: continue
        a = V3(((-.28, -.10, .10, .28)[j] * TW * 4.8, -.3, (1.0 if r == 0 else .3))); fat = 1.38 if i == 6 else 1.14; b = V3((x, .28, z - sg(x) + .015)); e = smooth(q); p = a.lerp(b, e) + V3((0, -.35 * math.sin(math.pi * e), .5 * math.sin(math.pi * e))); h = smooth((q - .55) / .30)
        if h < 1: o = kara(f"take{i}", p + V3((0, 0, .28)), (0, TAU * e * 1.0, 0), None, max(.01, 1 - h)); m = mat("takeM", "#2F8C4A", .4, coat=.3); bou((0, 0, -.24), (0, 0, .24), .075, m, None, o); [tama((0, 0, z_), .092, m, (1, 1, .55), o) for z_ in (-.24, 0, .24)]
        if h > .01: suzume(f"sz{i}", p, (.92 if i == 6 else .80) * h, .16 * math.sin(i * 2.1), .10 + .10 * math.sin(t * 5 + i) + (.7 * (1 - smooth((q - .8) / .2))), fat, me=(.15 if i == 6 or math.sin(t * 1.7 + i * 1.9) > .86 else 1), roll=.07 * math.sin(t * 4 + i * .8))
    akari(1.2, "#FFF0C8", "#CFEAFF"); cam((lerp(.7, -.35, u), -6.8, 1.5), (0, 0, 1.12), 67, None)
def s_man(u=.75):
    """真上から。4人の番人の手に、萬子が1枚ずつ、ばんと置かれる → 金貨が、まん中に積もる。1人は、すずめと半分こ"""
    t = u * D["man"]; room("#8A2F55", "#3A1024", .75, "#8E3358", -.55, .85); [fuchi((0, 0, -.53), r, mat("kinw", "#C99A3E", .6, metal=.3), .016, 96) for r in (1.02, 1.09)]
    H = ((0, -1.42, math.pi, "m1"), (1.02, 0, -math.pi / 2, "m3"), (0, 1.42, 0, "m5"), (-1.02, 0, math.pi / 2, "m9"))
    for i, (x, y, yw, c) in enumerate(H):
        t0 = .18 + .20 * i; q = cl((t - t0) / .28); hz = -.07 * math.exp(-8 * (t - t0 - .28)) * math.sin((t - t0 - .28) * 18) if q >= 1 else 0; tenohira(f"te{i}", (x, y, hz), yw, 1.02, HEI[i], 3.2, .3); f = q * q; z = .10 + 1.8 * (1 - f) + hz; o = tile(c, (x, y, z + .02), (0, 0, 0), 1.85); o.name = f"mn{i}"; o.rotation_euler = ((1 - f) * 2.4, (1 - f) * .8, 0)
        if q >= 1: b = t - t0 - .28; [setattr(bou((x + .36 * (1 + .8 * out3(b / .3)) * math.cos(a), y + .36 * (1 + .8 * out3(b / .3)) * math.sin(a), .12), (x + .47 * (1 + .9 * out3(b / .3)) * math.cos(a), y + .47 * (1 + .9 * out3(b / .3)) * math.sin(a), .12), max(.0006, .018 * (1 - b / .32)), mat("ban", "#FFE9A8", .5, 3)), "name", f"ban{i}_{j}") for j, a in enumerate(np.linspace(.3, TAU + .3, 10, endpoint=False)) if b < .32]
    rd = random.Random(6)
    for i in range(34):
        a, r, w, z1, rx, ry, rz = rd.uniform(0, TAU), .50 * rd.random() ** .6, rd.uniform(0, .75), rd.uniform(0, 1), rd.uniform(-.25, .25), rd.uniform(-.25, .25), rd.uniform(0, TAU); t0 = .70 + w; q = cl((t - t0) / .34)
        if t > t0: f = 1 - q * q; koban(f"kn{i}", (r * math.cos(a), r * math.sin(a), -.50 + .20 * (1 - r / .5) * z1 + i * .004 + 3.6 * f), (rx + 5 * f, ry + 3 * f, rz), 1.05)
    q = smooth((t - .85) / .35); q > 0 and suzume("wake", (lerp(-2.1, -.98, q), lerp(1.2, .74, q), -.06 + .5 * math.sin(math.pi * q)), .74, .9, .1 + .9 * (1 - q), 1.1, nod=.55 * max(0, math.sin((t - 1.2) * 11)) if t > 1.2 else 0)
    if t > 1.2: koban("hanbun", (-.72, .56, -.40), (.1, .1, 0), .85 * pop(t - 1.2, .2))
    light((-2.6, -2.2, 6), (0, 0, 0), 420, "#FFE0A8", 1.6); light((3, 2, 5), (0, 0, 0), 190, "#C8B8FF", 2); cam((0, -1.9, lerp(8.2, 7.6, u)), (0, .02, 0), 76, None)
def s_kaze(u=.7):
    """東南西北の牌の字が、4つの旗に。風が変わって、いっせいに向きを変える。ポン菓子が流れ、かぶとが飛んでいく"""
    t = u * D["kaze"]; room("#5FB4C9", "#2A6FA0", .85); oka("okA", 4, .55, "#4F9A78", 3.0, -2, 3); oka("okB", 4, .20, "#3E8266", 2.2, -2, 1); [kumo(f"km{i}", (x + (.10 * t if t < 1.05 else .105 + .1 * (t - 1.05) - .9 * smooth((t - 1.05) / 1.4) * 1.0), 2.8, z), k, "#FFFFFF") for i, (x, z, k) in enumerate(((-1.1, 3.3, .7), (1.0, 2.75, .8), (.1, 3.75, .5)))]; butai(3, -1.6, 1.4, -.5, "#8A5A34")
    b = math.cos(math.pi * smooth((t - 1.02) / .42)); C = ("z1", "z2", "z3", "z4"); B = ("#FFE7A6", "#FFC9B0", "#F4F0E4", "#BFE0F0")      # b＝風: 1＝右へ・-1＝左へ
    for i, c in enumerate(C):
        x = (-.62, .52, -.50, .64)[i]; y = .45 if i < 2 else -.05; z = 2.72 if i < 2 else 1.42; H = 1.16; bou((x, y, -.5), (x, y, z + .64), .030, mat("sao", "#6E3F20", .6)); tama((x, y, z + .68), .055, mat("tama_", "#D2402F", .5)); face(c, ((-1.18, -.42, .42, 1.18)[i], -.35, -.5 + TL * 1.75 / 2), (0, -1, 0), k=1.75).name = f"hai{i}"; W = .92
        def f(s, q, x=x, y=y, z=z, i=i):
            a = (s + 1) / 2 if b >= 0 else (1 - s) / 2; m = abs(b); am = .10 * a; return (x + (1 if b >= 0 else -1) * W * a * (m * .97 + .03), y - .03 + am * math.sin(a * 5.5 - t * 15 + i * 1.1) - (1 - m) * W * a * .8, z + H * .5 * q - .10 * a * a + .03 * a * math.sin(a * 4 - t * 11 + i))
        g = smooth((t - .06 - .09 * i) / .30); o = nuno(f"hata{i}", c, lambda s, q, f=f, g=g: (lambda p: (x + (p[0] - x) * g, p[1], (z + .5) + (p[2] - z - .5) * g))(f(s, q)), B[i], (90, 118)); g < .01 and setattr(o, "hide_render", True)
    rd = random.Random(5); P = [[], [], []]; I = [[], [], []]
    for i in range(150):
        x0, y, z, v, w, c = rd.uniform(-2.3, 2.3), rd.uniform(-.7, 1.2), rd.uniform(.35, 3.3), rd.uniform(1.5, 2.6), rd.uniform(0, TAU), i % 3; m = v * (t if t < 1.05 else 1.05) - (v * 1.7 * ((t - 1.05) - .30 * (1 - math.exp(-(t - 1.05) / .30)) * 1.6) if t > 1.05 else 0); q = (x0 + m + 2.3) / 4.6; g = math.floor(q); P[c].append(((q - g) * 4.6 - 2.3, y, z + .10 * math.sin(t * 5 + w))); I[c].append(i + 1000 * (int(g) + 5))
    [setattr(tsubuP(P[c], .036, mat(f"kome{c}0", KOME[c], .8, .1), I[c]), "name", f"nag{c}") for c in range(3)]
    heishi("hei", (.0, -.90, -.47), .60, 0, .15 * math.sin(t * 3), .3 + 1.6 * smooth((t - 1.25) / .25), kabuto=t < 1.15)
    if t >= 1.15: q = t - 1.15; kabuto_(kara("tobu", (-.62 * q * q, -.93, -.47 + .60 * .85 + 1.45 * q - .85 * q * q), (0, -5.0 * q, 0), None, .60 + .3 * smooth(q * 2)))
    akari(1.2, "#FFF0C8", "#CFEAFF"); cam((-.45, -7.0, .85), (0, 0, 1.36), 70, None)
def mato(nm, p, k, th, c, wa):
    """的（うらは大きな牌）。th＝まわる角度。wa＝赤い輪があるか"""
    e = kara(nm, p, (0, 0, th), None, k); g = KAMI("#FFF6E2"); r = KAMI("#D8372C"); th_ = (th + math.pi / 2) % TAU < math.pi
    if th_:
        ita("mt0", maru(.60, n=64), (0, 0, 0), g, .06, e); [ita(f"mt{j}", maru(q, n=64), (0, -.035 - .008 * j, 0), c_, .012, e) for j, (q, c_) in enumerate(((.55, r), (.42, g), (.29, r), (.15, g)))] if wa else ita("mtk", maru(.55, n=64), (0, -.036, 0), KAMI("#EFE4C8"), .012, e)
    else: o = tile(c, (0, 0, 0), (math.pi / 2, 0, math.pi), 4.4); o.parent = e
    return e
def s_chun(u=.7):
    """赤い的のまん中に、ポン菓子の煙が当たる → くるっと返って「中」。となりは、それて空へ → 何もない「白」"""
    t = u * D["chun"]; room("#E9B25A", "#A8542F", .85); oka("okC", 4, .4, "#B5683A", 2.6, -2, 2); oka("okD", 4, .05, "#8E4A2C", 1.9, -2, 5); butai(3, -2.6, 1.4, -.6, "#7A4526"); kg = mat("kui", "#7E4E24", .75)
    for s, c, t0, wa in ((-1, "z7", .55, True), (1, "z5", 1.42, True)):
        x = s * .76; th = math.pi * smooth((t - t0 - .02) / .34); q = t - t0; yr = .07 * math.exp(-4 * q) * math.sin(q * 20) if q > 0 and s < 0 else 0; bou((x - .0, .12, -.6), (x, .12, 1.4), .05, kg); bou((x - .34, .12, -.6), (x, .12, .3), .04, kg); bou((x + .34, .12, -.6), (x, .12, .3), .04, kg); mato(f"mato{s}", (x, 0, 1.62), 1.08, th + yr, c, wa)
    for s, t0, tg, fl in ((-1, .55, V3((-.76, -.12, 1.62)), .38), (1, 1.18, V3((1.02, 1.3, 3.25)), .45)):      # 手前の筒から出る、煙の玉
        b = V3((s * .70, -2.1, -.18)); d = (V3((s * .76, 0, 1.75)) - b).normalized(); ts = t0 - fl; rc = max(0, t - ts); tsutsu(f"tt{s}", b - d * (.12 * math.exp(-6 * rc) * smooth(rc / .13)), d, 1.0, .17); q = (t - ts) / fl
        if 0 < q < 1: e = smooth(q) * .35 + q * .65; p = b.lerp(tg, e) + V3((0, 0, .35 * math.sin(math.pi * e))); [setattr(tama(p + V3((.06 * math.cos(j * 2.1), .05 * math.sin(j), .06 * math.sin(j * 2.1))), .11 * (1 - .15 * j) * smooth(q * 6), mat("moku#FFF8EA", "#FFF8EA", .95, .22, sss=.2)), "name", f"tm{s}_{j}") for j in range(4)]
        moku(f"ka{s}_", b + d * .2, t - ts, .20, 5, 7, .5); moku(f"at{s}_", tg - V3((0, .15, 0)), t - t0, .58 if s < 0 else .26, 8, 12, .75); ponG(f"pa{s}_", tg - V3((0, .2, 0)), t - t0, 2.6 if s < 0 else 1.2, 90 if s < 0 else 26, 9, .034, (0, -.6, .5), .9, 3.0, life=1.4)
    w = smooth((t - 1.55) / .2); heishi("miss", (.23, -1.05, -.55), .74, 1, -.5 * w, .35 + 1.75 * w * (1 if t > 1.5 else 0), me=1 - .85 * w); heishi("ata", (-.23, -1.05, -.55 + .16 * abs(math.sin((t - .6) * 8)) * (1 if .6 < t < 1.386 else 0)), .74, 3, 0, .35 + 2.0 * smooth((t - .6) / .15)); akari(1.1, "#FFE6B8", "#FFD0B0"); cam((lerp(-.5, .4, smooth(u)), -7.2, 1.55), (0, 0, 1.12), 72, None)
def fukuro(nm, p, k, rot=(0, 0, 0), ake=0.0):
    """「發」のふくろ（牌の字を、そのまま布に）。ake＝口が開く"""
    e = kara(nm, p, rot, None, k); m = mat("fukuro", "#2F8F58", .8, sss=.05); g = mat("fhimo", "#F0C34A", .5, metal=.4); tama((0, 0, 0), .50, m, (1, .80, .92), e); r = lerp(.13, .27, ake); tori_(cyl((0, 0, .50), .19, .22, m, 40, 0, r + .06), e); fuchi((0, 0, .44), .185, g, .035, 40).parent = e; tori_(cyl((0, 0, .612), r + .04, .008, mat("fuku_n", "#123D26", .9), 40), e)
    def f(s, q): x, z = .30 * s, .34 * q; return (x, -.80 * math.sqrt(max(0, .25 - x * x - (z / .92) ** 2)) - .012, z)
    o = nuno(nm + "ji", "z6", f, "#FFF3D2", (80, 106)); o.parent = e; return e
def s_hatsu(u=.8):
    """「發」の牌が、くるくる回って、緑のふくろになり、手の上へ → 口が開いて、金貨とポン菓子が、ぽーん"""
    t = u * D["hatsu"]; room("#C98A3A", "#6A3A1A", .7); oka_ = None
    maku(0, 3.2, 2.6, 6.2, -4.5, 5.6, "#E2A94C")
    T1 = .98; H = V3((0, -.02, .28)); q = cl(t / T1); hz = -.13 * math.exp(-7 * (t - T1)) * math.sin((t - T1) * 15) if t > T1 else 0; tenohira("te", H + V3((.12, .05, hz - .08)), 0, 1.75, HEI[2], 3.4, .9).rotation_euler = (Matrix.Rotation(.40, 3, "X") @ Matrix.Rotation(-1.25, 3, "Z")).to_euler(); p = V3((-1.0 * (1 - q) ** 1.2, 0, .92 + 2.0 * math.sin(math.pi * lerp(.32, 1, q)) + hz)); th = TAU * .75 * (q / .52) ** 1.8; sw = .52
    if q < sw: o = face("z6", p, (math.sin(th), -math.cos(th), 0), k=3.3); o.name = "hatsuh"
    ak = smooth((t - 1.18) / .16)
    if q >= sw: k = .5 + .5 * smooth((q - sw) / .2); sq = 1 + (.10 * math.exp(-7 * (t - T1)) * math.cos((t - T1) * 17) if t > T1 else 0); e = fukuro("fuku", p, 1.12 * k, (0, 0, TAU * 1.0 * (1 - smooth((q - sw) / (1 - sw))) if q < 1 else 0), ak); e.scale = (1.12 * k * sq, 1.12 * k * sq, 1.12 * k * (2 - sq))
    moku("sw", p, t - sw * T1, .60, 4, 10, .5)
    if t > 1.2:
        top = p + V3((0, 0, .70)); ponG("ph", top, t - 1.2, 4.6, 170, 12, .040, (0, -.12, 1), .42, 5.2, life=1.5); rd = random.Random(8)
        for i in range(18):
            w, vx, vy, vz, r1, r2 = rd.uniform(0, .35), rd.gauss(0, .55), rd.uniform(-.7, .1), rd.uniform(3.0, 4.6), rd.uniform(-7, 7), rd.uniform(-7, 7); s = t - 1.2 - w
            if s > 0: koban(f"kh{i}", top + V3((vx * s, vy * s, vz * s - 3.6 * s * s)), (r1 * s + 1, r2 * s, 0), 1.0 * smooth(s / .08) + .001)
    akari(1.15, "#FFE8B8", "#BFFFE0"); cam((.25, -6.4, lerp(1.9, 1.6, u)), (0, 0, 1.42), 66, None)
def taka(nm, p, k, f, roll=0.0):
    """紙の鷹（下から見た形。羽の重なりを、紙を重ねて作る）"""
    e = kara(nm, p, (.0, roll, 0), None, k); a, b, c, d = KAMI("#6E3F28"), KAMI("#A5683C"), KAMI("#F0D9AE"), KAMI("#E9A83A")
    for s in (-1, 1):
        w = kara(f"{nm}w{s}", (s * .10, 0, .05), (0, -s * f, 0), e); w.scale = (s, 1, 1); ita("tk_w", kyoku([(0, .18), (.5, .34), (1.0, .30), (1.38, .06), (1.28, .02), (1.30, -.14), (1.12, -.08), (1.10, -.26), (.92, -.17), (.86, -.34), (.66, -.22), (.30, -.32), (0, -.22)], 5), (0, 0, 0), a, .025, w); ita("tk_w2", kyoku([(0, .12), (.5, .27), (.95, .22), (.80, .02), (.40, -.08), (0, -.10)], 5), (0, -.022, 0), b, .018, w); [ita(f"tk_h{j}", kyoku([(.18 + .22 * j, -.02), (.26 + .22 * j, .06), (.34 + .22 * j, -.01), (.27 + .22 * j, -.13)], 5), (0, -.042, .02), c, .012, w) for j in range(4)]
    ita("tk_o", kyoku([(-.06, -.25), (-.24, -.72), (0, -.66), (.24, -.72), (.06, -.25)], 5), (0, .01, 0), b, .025, e); ita("tk_b", kyoku([(-.14, .22), (-.17, -.08), (0, -.42), (.17, -.08), (.14, .22), (0, .30)], 6), (0, -.045, 0), c, .03, e); ita("tk_k", maru(.145, .15), (0, -.065, .33), a, .03, e); ita("tk_ku", kyoku([(-.05, .33), (0, .36), (.05, .33), (0, .20)], 5), (0, -.09, 0), d, .02, e); [(ita(f"tk_m", maru(.030, n=18), (s * .075, -.09, .37), KAMI("#FFF6E2"), .012, e), ita("tk_m2", maru(.015, n=14), (s * .070, -.099, .37), KAMI("#22140E"), .010, e)) for s in (-1, 1)]; return e
AGARI = ("m2", "m3", "m4", "p4", "p5", "p6", "s6", "s7", "s8", "z7", "z7", "z7", "p2", "p2")
def s_ho(u=.6):
    """アガリの手牌が、ぱたんと開く → 月の前を、鷹がゆっくり横切る。すずめは、いっせいにふせる（1羽は、麦わらぼうしで変そう）"""
    t = u * D["ho"]; room("#3A2A6E", "#120C30", .55); tsuki((0, 2.4, 2.35), 1.20); oka("okH", 4, .52, "#2B2158", 1.7, -2, 4); butai(3, -1.9, 1.5, 0, "#5B3A44"); k = .72
    for i, c in enumerate(AGARI): f = smooth((t - .20 - .022 * i) / .28); th = (math.pi / 2) * (1 - f) + .30 * f; x = (i - 6.5) * TW * k * 1.02 + (.05 if i == 13 else 0); o = tile(c, (x, -1.25 - TL * k / 2 * math.cos(th), TL * k / 2 * math.sin(th) + TT * k / 2 * math.cos(th)), (th, 0, 0), k); o.name = f"ag{i}"      # 立っている牌が、表を上にして倒れる
    q = (t - .45) / 2.35; x = lerp(-3.4, -.42, out3((t - .45) / .75)) + .68 * smooth((t - .95) / 1.7); q > 0 and taka("taka", (x, 1.25, 2.35 + .22 * math.sin(q * 4)), 1.02, .10 + .16 * math.sin(t * 5.2), .08 * math.sin(t * 2.4)); X = (-1.12, -.56, 0, .56, 1.12)
    for i, xs in enumerate(X):
        y = -.38 + .26 * (i % 2); d = smooth((t - 1.02 - .16 * i) / .16); b = (1 - d) * .07 * abs(math.sin(t * 7 + i * 1.3)) * (1 - smooth((t - .86 - .16 * i) / .16)); suzume(f"sz{i}", (xs, y, -.02 * d + b), .88, .30 * math.sin(i * 2 + 1) + (cl((x - xs) / 2, -.5, .5) if i == 3 else 0), .1 + (.55 * d if i != 3 else 0) + .05 * math.sin(t * 16 + i) * d, 1.08, tilt=.0, nod=(-.18 * d if i != 3 else -.25 * d), boushi=i == 3, me=1).scale.z = .88 * (1 - .30 * d * (i != 3))
    akari(.85, "#FFD9A8", "#A898FF"); point((0, -1.8, 1.2), 26, "#FFD9A0", .5); cam((lerp(-.25, .25, u), -6.4, lerp(1.5, 1.85, u)), (0, 0, 1.45), 66, None)
def s_pon(u=.55):
    """中が2枚。そこへ、もう1枚が来て、カチッ＝「ポン！」。4本の筒から、いっせいに、ポン菓子の花火"""
    t = u * D["pon"]; room("#2C2F7A", "#120F38", .6); T0 = 1.03; q = t - T0; K = 2.9; w = TW * K * 1.03
    maku(1, 1.9, .9, 5.2, -.55, 4.35); box((0, .0, -.30), (3.0, .90, .50), mat("dan_", "#8E2F3A", .8), bev=.03); box((0, -.02, -.07), (3.08, .98, .05), mat("dan2", "#E3B04B", .5, metal=.4), bev=.01); Zp = -.045
    butai(3, -2.0, 1.4, -.55, "#7A3524"); hz = .16 * math.sin(math.pi * cl(q / .24)) if q > 0 else 0
    for i in (0, 1): face("z7", ((i - 1) * w, 0, Zp + TL * K / 2 + hz * (1 - .3 * i)), (0, -1, 0), k=K, roll=.0).name = f"pn{i}"
    s = cl((t - .50) / (T0 - .50)); face("z7", (lerp(3.2, w, s ** 1.6), 0, Zp + TL * K / 2 + hz * .8 + .75 * (1 - s)), (0, -1, 0), k=K, roll=-1.2 * (1 - s)).name = "pn2"
    for i, (x, z, dx) in enumerate(((-1.20, .85, -.30), (1.20, .85, .30), (-.55, 1.35, -.10), (.55, 1.35, .10))): d = V3((dx, .05, 1)).normalized(); b = V3((x, .75, z + .15 * smooth(t / .45))); rc = max(0, q); b = b - d * (.18 * math.exp(-7 * rc) * math.sin(min(1, rc * 14) * math.pi / 2)); tsutsu(f"tp{i}", b, d, 1.6, .17); moku(f"mp{i}_", b + d * .25, q, .50, i + 2, 11, .85, up=.4)
    for i, (x, z, t1, R, n, c) in enumerate(((0, 2.95, .02, 1.30, 330, ("#FFF3D0", "#FFC23C")), (-.92, 2.45, .30, .74, 160, ("#FF9FB0", "#FFF3D0")), (.92, 2.65, .52, .78, 170, ("#8FE0C0", "#FFF3D0")), (-.10, 3.05, .82, 1.05, 260, ("#FFC23C", "#FF9FB0")))): hanabi(f"hb{i}_", (x, .55, z), q - t1, R, 30 + i, c, n); moku(f"hm{i}_", (x, .7, z), q - t1, .46 if i == 0 else .26, 40 + i, 10, .42)
    ponG("pu_", (0, .3, 1.6), q, 3.6, 150, 77, .040, (0, -.3, 1), .9, 4.0, life=1.4, hika=.3)
    for i, x in enumerate((-1.10, -.38, .38, 1.10)): h = .28 * abs(math.sin(cl((q - .05 * i) / .5) * math.pi)) if q > 0 else 0; suzume(f"sp{i}", (x, -1.15 + .08 * (i % 2), -.55 + h), .86, .25 * math.sin(i * 2.2), .12 + (1.2 + .25 * math.sin(t * 22 + i)) * smooth(q / .12), 1.12, kuchi=smooth(q / .10) * (1 - smooth((q - .75) / .2)), nod=-.2 * smooth(q / .12))
    q > 0 and point((0, -.6, 2.5), 160 * math.exp(-3.2 * q), "#FFD890", .5); akari(1.0, "#FFE0B0", "#B0B8FF"); z_ = .35 * smooth(q / .25); cam((0, -7.0 - .7 * z_, 1.25), (0, 0, 1.32), 68, None)
def s_na(u=.8):
    """一索の牌がおりてきて、くるっと回って、すずめに → 「麻雀」の雀の字の上に止まる"""
    t = u * D["na"]; room("#F7B9A6", "#D9687A", 1.05); oka("okN", 4, .35, "#D08A7A", 2.4, -2, 3); kumo("kn1", (-1.0 + .07 * t, 2.6, 3.2), .7, "#FFF3E4"); kumo("kn2", (1.1 - .07 * t, 2.6, 2.7), .55, "#FFF3E4"); butai(3, -1.9, 1.4, -.5, "#8E5A4A"); Z = -.5; box((0, .2, Z + .27), (3.1, .8, .54), mat("dan3", "#C9707A", .85), bev=.03); box((0, .18, Z + .56), (3.18, .88, .05), mat("dan2", "#E3B04B", .5, metal=.4), bev=.01)
    for i, (c, x) in enumerate((("麻", -.72), ("雀", .72))): g = 1 - (1 - cl((t - .08 - .16 * i) / .32)) ** 2; h = .10 * math.exp(-6 * (t - 1.86)) * math.sin((t - 1.86) * 16) if i and t > 1.86 else 0; o = moji(c, (x, .15, Z + 1.30 + 3.2 * (1 - g)), 1.50, "#7A1F2A", 0, atsu=.10); o.name = f"ji{i}"; o.scale = (1 + h * .5, 1 - h, 1)
    T1, T2 = 1.30, 1.86; top = Z + 1.76; q = cl((t - .30) / (T1 - .30)); th = TAU * 1.75 * smooth(q); p = V3((lerp(-.5, .2, q), -.35, lerp(4.2, 2.35, out3(q))))
    if t < T1: t > .3 and setattr(face("s1", p, (math.sin(th), -math.cos(th), 0), k=3.3), "name", "iso")
    moku("kw", (.2, -.35, 2.35), t - T1 + .06, .75, 6, 12, .55)
    if t >= T1: r = cl((t - T1) / (T2 - T1)); b = V3((.2, -.35, 2.05)).lerp(V3((.74, .08, top)), smooth(r)) + V3((0, 0, .35 * math.sin(math.pi * r) + (.09 * abs(math.sin((t - T2) * 7)) * math.exp(-2 * (t - T2)) if t > T2 else 0))); suzume("isuzu", b, 1.08 * pop(t - T1, .2) + .001, -.1, .12 + (1.0 + .4 * math.sin(t * 24)) * (1 - smooth((r - .8) / .2)), 1.12, kuchi=max(0, math.sin((t - T2) * 12)) if t > T2 else 0)
    for i, x in enumerate((-1.12, -.56, 0, .56, 1.12)):
        h = .10 * abs(math.sin(t * 6 + i * 1.1)) * smooth((t - T2) / .22)
        if i == 3: face("s1", (x, -.95, Z + TL * 1.55 / 2 + h), (0, -1, 0), k=1.55, roll=.10 * math.sin(t * 6) * smooth((t - .2) / .3)).name = "masaru"      # しれっと、まざっている一索
        else: suzume(f"sn{i}", (x, -.95, Z + h), .80, -.12 * x, .1, 1.1, nod=-.45 * smooth((t - .4) / .3))
    akari(1.15, "#FFF0D8", "#FFD0E0"); cam((lerp(.6, -.15, u), -6.8, 1.35), (0, 0, 1.35), 66, None)
def taoreru(t, t0, d=.42):
    """書き割りが、手前へ倒れる角度（床に着いて、小さくはねる）"""
    q = (t - t0) / d; a = math.pi / 2 * .985
    return 0 if q <= 0 else a * q * q if q < 1 else a - .10 * math.sin(math.pi * cl((q - 1) / .5)) * (q < 1.5)
def takumat(z=0.0, y=2.0, k=1.0):
    """いつもの卓（緑の布・木のわく）"""
    w = mat("takuW", "#4A3428", .5); box((0, y, z - .06), (3.0 * k, 3.0 * k, .12), mat("takuM", "#1E7F68", .9), bev=.02); [box((s * 1.56 * k, y, z), (.16, 3.28 * k, .22), w, bev=.04) for s in (-1, 1)]; [box((0, y + s * 1.56 * k, z), (3.28 * k, .16, .22), w, bev=.04) for s in (-1, 1)]; [box((sx * 1.3 * k, y + sy * 1.3 * k, z - .8), (.16, .16, 1.5), w, bev=.02) for sx in (-1, 1) for sy in (-1, 1)]
def s_uso(u=.6):
    """月も米倉も番人も、書き割り。ぱたぱたと手前へ倒れて、うらは、だんボール。うしろは、いつもの卓。すずめが1羽、はい出てくる"""
    t = u * D["uso"]; room("#8C4A32", "#33160F", .7, "#6E3826", -1.55, .8); butai(3, -2.6, .9, -1.45, "#6A4028"); takumat(.05, 2.35, .98); rd = random.Random(3)
    for s in range(4):      # 卓の上の牌の山
        for i in range(9):
            for j in (0, 1): a = s * math.pi / 2; x, y = (i - 4) * TW * 1.03, -.88; tile("z5", (x * math.cos(a) - y * math.sin(a), 2.35 + x * math.sin(a) + y * math.cos(a), .05 + TT * (j + .5)), (math.pi, 0, a), 1)
    [tile(c, ((i % 4 - 1.5) * TW * 1.05, 2.0 + (i // 4) * TL * 1.05, .05 + TT / 2), (0, 0, 0), 1) for i, c in enumerate(("z1", "m9", "p1", "s9", "z7", "p7", "m3", "z6"))]; Z = -1.45; dn = KAMI(DAN)
    def kaki(nm, x, y, t0, col, P, H, deco=None):
        e = kara(nm, (x, y, Z + .10 * (nm == "us_oka")), (taoreru(t, t0, .46), 0, 0)); ita(nm + "f", P, (0, 0, 0), KAMI(col), .03, e); ita(nm + "u", P, (0, .032, 0), dn, .03, e); [box((s * .16, .06, H * .45), (.05, .03, H * .8), mat("hosogi", "#D9B47C", .8), bev=.004, par=e) for s in (-1, 1)]; box((0, .075, H * .5), (.46, .03, .05), mat("hosogi", "#D9B47C", .8), bev=.004, par=e); deco and deco(e); return e
    yane = lambda e: (ita("us_y", [(-.92, 1.25), (-.55, 1.72), (-.48, 1.70), (0, 2.35), (.48, 1.70), (.55, 1.72), (.92, 1.25)], (0, -.03, 0), KAMI("#C9923E"), .02, e), ita("us_m", maru(.30, n=48), (0, -.03, .78), KAMI("#A5512E"), .02, e), moji("米", (0, -.05, .78), .44, "#FFF3D6").__setattr__("parent", e))
    kaki("us_oka", 0, .55, 1.28, "#2B3A78", [(-1.75, 0)] + [(-1.75 + 3.5 * i / 30, 2.9 + .28 * math.sin(i * .35 + 1)) for i in range(31)] + [(1.75, 0)], 2.4); T_ = .88
    kaki("us_kura", .42, .12, T_, "#F6E7C8", [(-.66, 0), (-.66, 1.3), (.66, 1.3), (.66, 0)], 1.2, yane)
    kaki("us_ki", -1.0, .25, .62, "#4C8F56", kyoku([(-.12, 0), (-.10, .7), (-.46, .9), (-.42, 1.5), (0, 1.95), (.42, 1.5), (.46, .9), (.10, .7), (.12, 0)]), 1.4)
    f = max(0, t - 1.38); g = 3.4 * f * f; mz = max(Z + .92, 2.05 - g); mr = .0 if mz > Z + .92 else (t - 1.38 - math.sqrt((2.05 - Z - .92) / 3.4)); e = tsuki((-.45 - 3.2 * mr * mr - 1.2 * mr, .85, mz), .88, 1.1); e.rotation_euler = (0, -(3.2 * mr * mr + 1.2 * mr) / .88, 0); [bou((x_, .92, mz + .8), (x_ * 1.0, .92, 6), .008, mat("ito", "#F5E6C8", .8)).__setattr__("name", f"ito{x_}") for x_ in (-.75, -.15) if f <= 0]
    for i, x in enumerate((-.62, 1.12)): t0 = .22 + .20 * i; e = heishi(f"hu{i}", (x, -.35 - .15 * i, Z), 1.0, i * 2, 0, .3); e.rotation_euler = (taoreru(t, t0, .36), 0, 0); [box((0, .05, .5), (.09, .02, .8), mat("hosogi", "#D9B47C", .8), bev=.004, par=e)]
    for i, (x, y, t0) in enumerate(((.42, -2.1, T_ + .46), (0, -2.4, 1.74), (-.62, -1.4, .58))): moku(f"hk{i}_", (x, y, Z + .1), t - t0, .42, 12 + i, 12, .6, "#E8C9A0")
    q = smooth((t - 1.95) / .55)
    if q > 0: h = .05 * abs(math.sin((t - 1.95) * 13)); suzume("hai", (.42, lerp(-1.45, -2.28, q), Z + .02 + h * q), .95, .5 * math.sin((t - 2.45) * 7) * (t > 2.45), .1 + .25 * abs(math.sin(t * 14)), 1.1, nod=.3 * (1 - q)); [setattr(tama((.42 + .2 * math.cos(j * 2.1), lerp(-1.45, -2.28, q) - .1, Z + .75 + .05 * j), .001, mat("kome", "#FFF9EA", .6)), "name", f"_{j}") for j in range(0)]
    akari(.95, "#FFD9A8", "#FFB890"); light((0, .6, 4.5), (0, 2.4, 0), 420 * smooth((t - 1.2) / .7), "#FFF3DC", 1.4); cam((lerp(-.3, .3, u), -7.4, lerp(1.7, 3.1, smooth((u - .30) / .55))), (0, 0, lerp(.10, -.85, smooth((u - .30) / .55))), 64, None)
def s_demo(u=.85):
    """いつもの卓。手牌の中から、同じ2枚を倒す「…ポン」→ うしろのかべに、影絵の、米倉とすずめと、小さな花火"""
    t = u * D["demo"]; room("#24506A", "#0B2030", .6); kb = mat("kabe_", "#2F6A84", .95); box((0, 3.0, 1.6), (9, .1, 7), kb, bev=0); box((0, 0, -1.60), (9, 7, .10), mat("yukaD", "#6B4A34", .85), bev=0); takumat(0, .2, 1.05); q = t - 1.62; g = smooth((t - 1.35) / .45); C = V3((0, 2.90, 2.05)); G = kara("kagee", C, k=max(.001, g))
    if g > .01:      # 影絵: 丸い明かりと、黒い切り絵
        ita("kagew", maru(1.42, n=80), (0, .02, 0), mat("kagew", "#FFD894", .9, .5), .01, G); ita("kageh", maru(1.30, n=80), (0, 0, 0), mat("kageh", "#FFE9BC", .9, 1.0), .01, G); ks = mat("kagek", "#2A1A20", .95)
        if g > .01:
            s = 1.0; e = kara("kgk", (.45, -.05, -.95), par=G, k=.62); ita("krk", KURAK, (0, 0, 0), ks, .02, e); ita("jim", [(-1.05 * math.cos(a), -.68 - .0) if j in (0, 20) else (-1.08 * math.cos(a), -.72 - .50 * math.sin(a)) for j, a in enumerate(np.linspace(.05, math.pi - .05, 21))], (0, -.045, -.16), ks, .02, G)
            for i in range(5): a = (t - 1.6) * .16 - .02 + .19 * i; kage(f"kd{i}", (a, -.05, .74 - .10 * abs(i - 1.5) + .07 * math.sin(i * 2.2) + .06 * math.sin(t * 4 + i)), .27, t * 17 + i, ks).parent = G
            r = t - 2.05; b = V3((-.56, -.06, -.14)); e = kara("tk", (-.56, -.05, -.72), par=G); ita("tkk", [(-.05, -.15), (.05, -.15), (.06, .22), (.10, .28), (-.10, .28), (-.06, .22)], (0, 0, 0), ks, .02, e)
            if r > 0: [setattr(tama(b + V3((.42 * out3(r / .7) * d * math.cos(a), 0, .08 + .40 * out3(r / .7) * d * math.sin(a) - .10 * r * r)), .034 * smooth(r / .08) * (1 - .45 * smooth((r - .6) / .6)), mat("kgp", "#D8452F", .9, .5), (1, .4, 1), G), "name", f"kh{j}") for j, (a, d) in enumerate([(TAU * j / 14, 1) for j in range(14)] + [(TAU * (j + .5) / 9, .55) for j in range(9)])]
    # 手牌（こちら向き）
    K = .94; w = TW * K * 1.02; T = ("m2", "m3", "m4", "p5", "p6", "z6", "z6", "s3", "s4", "s7", "s8", "s9", "z1"); n = 0; f = smooth((t - 1.15) / .28); sl = smooth((t - 1.05 + .0) / .40)
    for i, c in enumerate(T):
        x = (i - 6) * w
        if i in (5, 6): th = math.pi / 2 * (1 - f) + .16 * f; y = -.80 - .30 * smooth((t - .82) / .30) - TL * K * .5 * f; tile(c, (x, y, TL * K / 2 * math.sin(th) + TT * K / 2 * math.cos(th)), (th, 0, 0), K).name = f"pn{i}"
        else: tile(c, (x, -.80, TL * K / 2), (math.pi / 2, 0, 0), K).name = f"td{i}"
    hx_ = V3((.5 * w, 0, 0)); a = smooth((t - .35) / .42); b = smooth((t - 1.52) / .45); y = lerp(-2.7, -1.24, a) - .30 * smooth((t - .82) / .30) - .20 * f - 1.7 * b; te2((-.5 * w + .02, y - .16, .52 - .10 * f + .25 * b), math.pi + .0, .80, SODE[0], 1, -.25 - .2 * f, 3.4, .1) if b < .98 else None
    [tile(c, ((i % 5 - 2) * TW * 1.05, .55 - (i // 5) * TL * 1.05, TT / 2), (0, 0, 0), 1) for i, c in enumerate(("z1", "p9", "m1", "z4", "s9", "m9", "p1"))]; zq = face("z6", (0, 0, 0), (0, 0, 1), up=(0, 1, 0), k=1.0); zq.location = (.40, .55 - TL * 1.05, TT / 2); s_ = suzume("ksz", (1.15, .15, 0), .72, -.35 + .5 * smooth((t - 1.9) / .3), .1, 1.1, nod=-.4 * smooth((t - 1.9) / .3)); light((-2.8, -4.0, 5.0), (0, 0, 0), 470 * (1 - .25 * g), "#FFE6C0", 1.8); light((3.2, -3.4, 3.4), (0, 0, .2), 120, "#BFE0FF", 2); cam((lerp(.4, 0, smooth(u)), -6.7, lerp(3.3, 2.7, smooth((t - .9) / 1.2))), (0, .3, lerp(.25, .74, smooth((t - .9) / 1.0))), 66, None)
SH = dict(op=s_op, kura=s_kura, pin=s_pin, so=s_so, man=s_man, kaze=s_kaze, chun=s_chun, hatsu=s_hatsu, ho=s_ho, pon=s_pon, na=s_na, uso=s_uso, demo=s_demo)
def _maki(f):
    def g(u=.5): f(u); nadzuke()
    g.__defaults__ = f.__defaults__; return g
SH = {k: _maki(f) for k, f in SH.items()}
if __name__ == "__main__": main(SH, {})

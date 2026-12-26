# -*- coding: utf-8 -*-
"""「手ざわりの麻雀」（docs/video-ideas.md「26」）: seal＝ボンボンドロップシール・ehon＝しかけ絵本・click＝クリッカー・shaka＝シャカシャカケース。画像にも、短い動画にもなる（u＝0〜1 の進み）。部品は kagaku3d.py
  bpyvenv/bin/python tools/b3d/tezawari3d.py --shots seal,ehon,click,shaka --size 1080x1350 --samples 96 --out <フォルダ> --case <tezawari_sim.py の npz>
牌は3Dの牌（tile）と、その絵（assets/tiles3d/big）だけ。シールの絵柄・台紙・ケースは、自分たちの形"""
from kagaku3d import *
from mathutils import Quaternion
BIG = os.path.join(T3, "big"); LOGO = os.path.join(HERE, "..", "..", "assets", "favicon.png")
def jyushi(name, col="#FFFFFF", ior=1.30, rough=.02):
    """すける樹脂（つやつや）"""
    m = mat(name, col, rough, coat=1.0); b = m.node_tree.nodes["Principled BSDF"].inputs; b["Transmission Weight"].default_value = 1.0; b["IOR"].default_value = ior; return m
def emat(path, rough=.5):
    n = "e_" + os.path.basename(path); m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(path, check_existing=True); t.links.new(i.outputs["Color"], b.inputs["Base Color"]); t.links.new(i.outputs["Alpha"], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = rough; return m
def e_ita(path, w, h, p=(0, 0, 0), rot=(0, 0, 0), par=None):
    """絵を1枚の板に（x＝横・y＝上）"""
    me = bpy.data.meshes.new("ita"); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[k], "uv", q) for k, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(emat(path)); o = add(bpy.data.objects.new("ita", me)); o.location = p; o.rotation_euler = rot; o.parent = par; return o
def kaku(w, h, r, n=8): return [(sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in (math.radians(a0 + 90 * k / n) for k in range(n + 1))]
def hoshi_(r, k=.56, n=5, m=6):
    P = [(r * (1 if i % 2 == 0 else k) * math.sin(math.pi * i / n), r * (1 if i % 2 == 0 else k) * math.cos(math.pi * i / n)) for i in range(2 * n)]
    for _ in range(3): P = [q for a, b in zip(P, P[1:] + P[:1]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
    return P
def heart(r): return [(r * .062 * 16 * math.sin(a) ** 3, r * .062 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) + r * .12) for a in np.linspace(0, TAU, 56, endpoint=False)]
def puku(P, h, m, par=None, p=2.6):
    """ぷっくり: 輪かくから真ん中へ、丸く盛り上がる形"""
    S_ = [1, .985, .95, .89, .80, .68, .52, .34, .16]; n = len(P); V = [(x * s, y * s, h * (1 - s ** p) ** (1 / 2.0)) for s in S_ for x, y in P] + [(0, 0, h)]; F = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(S_) - 1) for i in range(n)] + [((len(S_) - 1) * n + i, (len(S_) - 1) * n + (i + 1) % n, len(V) - 1) for i in range(n)] + [tuple(range(n))[::-1]]
    me = bpy.data.meshes.new("puku"); me.from_pydata(V, [], F); me.materials.append(m); [setattr(f, "use_smooth", True) for f in me.polygons]; o = add(bpy.data.objects.new("puku", me)); o.parent = par; o.visible_shadow = False; return o
def nuki(P, z, m, d=.02, par=None):
    """輪かくの形に切った、うすい紙・板"""
    n = len(P); me = bpy.data.meshes.new("nuki"); me.from_pydata([(x, y, z) for x, y in P] + [(x, y, z + d) for x, y in P], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.materials.append(m); o = add(bpy.data.objects.new("nuki", me)); o.parent = par; return o
RAME = ("#FFD66B", "#FF9EC4", "#8FE3F2", "#C9B6FF", "#FFFFFF")
def rame(P, h, n, seed, par, r=.007):
    """樹脂の中のラメ（輪かくの中・高さの半分くらいまで）"""
    rd = random.Random(seed); X = [q[0] for q in P]; Y = [q[1] for q in P]
    for j, c in enumerate(RAME):
        L = []
        for _ in range(n // len(RAME)): a = rd.randrange(len(P)); s = rd.random() ** .5 * .90; L.append((P[a][0] * s, P[a][1] * s, .02 + h * .75 * rd.random() * (1 - s ** 2.6) ** .5))
        o = tsubu(L, r, mat("rame" + c, c, .18, .35, .75), 6); o.parent = par
def moji(tx, p, size, col="#FFFFFF", emit=0, rot=(0, 0, 0), font="CZ_FONT", ext=.004, par=None, align="CENTER"):
    c = bpy.data.curves.new("moji", "FONT"); c.font = bpy.data.fonts.load(os.environ[font], check_existing=True); c.body = tx; c.size = size; c.align_x = align; c.align_y = "CENTER"; c.extrude = ext; c.materials.append(mat("mj" + col + str(emit), col, .5, emit)); o = add(bpy.data.objects.new("moji", c)); o.location = p; o.rotation_euler = rot; o.parent = par; return o
def aka(p, tgt, e, col, size, sy=None):
    o = light(p, tgt, e, col, size)
    if sy: o.data.shape = "RECTANGLE"; o.data.size_y = sy
    return o
# ---- 1 ボンボンドロップシール ----
def seal_hai(c, k=1.0, seed=1):
    """牌のシール: 白いふち → 牌の絵 → ラメ → ぷっくりした樹脂"""
    e = add(bpy.data.objects.new("seal_" + c, None)); w, h = .74, .93; nuki(kaku(w + .08, h + .08, .15), 0, mat("shiro", "#FFFFFF", .5), .018, e); e_ita(os.path.join(BIG, c + ".webp"), w, h, (0, 0, .022), par=e); P = kaku(w + .05, h + .05, .14); rame(P, .27, 70, seed, e, .010); puku(P, .27, jyushi("jyu"), e); e.scale = (k,) * 3; return e
def seal_iro(P, col, seed, h=.20, me=None):
    """色のついた樹脂の粒（星・ハート・サイコロ・点棒）"""
    e = add(bpy.data.objects.new("iro", None)); nuki([(x * 1.09, y * 1.09) for x, y in P], 0, mat("shiro", "#FFFFFF", .5), .018, e); nuki(P, .020, mat("so" + col, col, .5), .004, e); me and me(e); rame(P, h, 90, seed, e, .011); puku(P, h, jyushi("jy" + col, col, 1.30), e); return e
def ten_(L, r, col): return lambda e: [setattr(cyl((x, y, .028), r, .006, mat("ten" + col, col, .5), 24), "parent", e) for x, y in L]
def s_seal(u=.56):
    """台紙にならんだ、牌のボンボンドロップシール。指が「中」を、ゆっくりはがす"""
    sora("#EAF7F3", "#CDEBE4", .42, False); box((0, 0, -.06), (30, 30, .1), mat("tukue", "#BFE4DC", .85), bev=0); nuki([(x, y + .20) for x, y in kaku(4.1, 4.86, .22)], .0, mat("daishi", "#FBFEFD", .22, coat=.8), .035); nuki([(x, y + 2.27) for x, y in kaku(3.9, .56, .16)], .037, mat("obi", "#177083", .35, coat=.6), .006); moji("麻雀ボンボンドロップシール", (.36, 2.27, .046), .50, "#FFFFFF")
    q = smooth((u - .10) / .62); L = [("z7", -1.42, 1.32), ("z6", -.48, 1.32), ("z5", .46, 1.32), ("p1", 1.42, 1.32), ("s1", -1.42, .12), ("m1", -.48, .12), ("m5r", .46, .12), ("z1", 1.42, .12), ("p5r", -1.42, -1.08), ("s8", 1.42, -1.08)]
    for i, (c, x, y) in enumerate(L):
        if c == "z7": continue
        e = seal_hai(c, 1.0, i + 1); e.location = (x, y, .036)
    for i, (P, col, x, y, r, me) in enumerate(((hoshi_(.44), "#FFC93C", -.48, -.92, .15, None), (kaku(.66, .66, .16), "#FF7E6B", .46, -.98, -.10, ten_([(-.15, .15), (.15, -.15), (0, 0)], .062, "#FFFFFF")), (kaku(1.72, .26, .10), "#3E8DE0", -.94, -1.84, .0, ten_([(0, 0)], .062, "#FFFFFF")), (kaku(1.72, .26, .10), "#E5483B", .98, -1.86, .0, ten_([(x_, 0) for x_ in (-.36, -.18, 0, .18, .36)], .045, "#FFFFFF")), (hoshi_(.20), "#8FE3F2", 0, -1.44, .3, None), (heart(.24), "#FF9EC4", -.92, -1.40, .1, None), (heart(.24), "#FF9EC4", .96, -1.40, -.15, None), (hoshi_(.17), "#C9B6FF", -1.80, -1.44, .2, None), (hoshi_(.17), "#FFC93C", 1.82, -1.44, -.2, None), (hoshi_(.15), "#FFC93C", -.95, .72, .2, None), (hoshi_(.15), "#FF9EC4", .94, .72, -.2, None), (hoshi_(.15), "#8FE3F2", -.01, -.48, .2, None), (hoshi_(.15), "#C9B6FF", -.95, -.50, .0, None), (hoshi_(.15), "#FFC93C", .94, -.50, .3, None))): e = seal_iro(P, col, 40 + i, .17 if len(P) > 40 else .15, me); e.location = (x, y, .036); e.rotation_euler = (0, 0, r)
    nuki([(x - 1.42, y + 1.32) for x, y in kaku(.86, 1.05, .16)], .036, mat("ato", "#E3F1EE", .3, coat=.6), .002); e = seal_hai("z7", 1.0, 0); a = 1.05 * q; e.rotation_euler = (a, 0, -.10 * q); y0 = 1.32 - .50 + 1.0 * 0; e.location = (-1.42 + .05 * q, 1.32 - .50 * (1 - math.cos(a)) * -1 * .2 - .10 * q, .036 + .50 * math.sin(a) + .10 * q)
    h = te(V3(e.location) + Matrix.Rotation(a, 3, "X") @ V3((.05, .50, .10)) + V3((.05, .02, .30)), .92, -.5, True)
    aka((-3.2, 2.6, 5.5), (0, 0, 0), 235, "#FFFFFF", 2.6, 1.0); aka((3.6, -1.5, 4.5), (0, 0, 0), 105, "#FFF0DC", 1.6, 3.0); aka((0, -5, 5), (0, 0, 0), 70, "#E4F6FF", 4); cam((lerp(.5, -.3, u), -4.9, 9.2), (0, .28, .10), 76, 8)
# ---- 2 しかけ絵本 ----
FU = "CZ_FUDE"
def tatsu_(P, x, y, col, a, z=.10, d=.035, e_=None, w=1.0):
    """紙の切りぬきが、下の折り目から立ち上がる（a＝0 寝ている 〜 1 立つ）。うしろへ寝ている"""
    e = add(bpy.data.objects.new("kami", None)); m = mat("kami" + col, col, .92); nuki(P, -d / 2, m, d, e); e.location = (x, y, z); e.rotation_euler = (math.pi / 2 * a, 0, 0); e_ and e_(e, d / 2 + .003); return e
def yama_p(w, h, n, seed, base=.0):
    rd = random.Random(seed); t = [rd.uniform(0, TAU) for _ in range(3)]; top = [(x, base + h * (.72 + .28 * math.sin(n * x / w * math.pi + t[0])) * (1 - .35 * (2 * x / w) ** 2)) for x in np.linspace(w / 2, -w / 2, 50)]; return [(-w / 2, 0), (w / 2, 0)] + top
def hito_p(col, kami, e, x, y, a, waku=False):
    """紙の人（丸い頭と、三角の服）"""
    def kao(q, z):
        nuki([(.30 * math.cos(t), .70 + .28 * math.sin(t)) for t in np.linspace(0, TAU, 40, endpoint=False)], z, mat("hadaP", "#F6CFA6", .9), .012, q); nuki([(.33 * math.cos(t), .74 + .31 * math.sin(t)) for t in np.linspace(.05, math.pi - .05, 26)] + [(-.20, .84), (.02, .90), (.22, .82)], z + .012, mat("kamiP" + kami, kami, .9), .010, q); [nuki([(s * .11 + .034 * math.cos(t), .66 + .044 * math.sin(t)) for t in np.linspace(0, TAU, 16, endpoint=False)], z + .012, mat("meP", "#2B2320", .8), .006, q) for s in (-1, 1)]; sen([(.07 * math.cos(t), .575 + .045 * math.sin(t), z + .018) for t in np.linspace(math.pi * 1.1, math.pi * 1.9, 10)], .010, mat("kuchiP", "#B4483C", .8)).parent = q
    return tatsu_([(-.34, 0), (.34, 0), (.24, .42), (.12, .50), (-.12, .50), (-.24, .42)], x, y, col, a, e_=kao)
def s_ehon(u=1.0):
    """夜の机で、絵本が開く → 月（一筒）・牌の町・紙の雀卓と3人が、奥から順に、ぱたぱたと立ち上がる"""
    sora("#0A1A2C", "#1B3550", .35, False); box((0, 0, -.16), (30, 30, .2), mat("tukue2", "#5A3823", .55, coat=.15), bev=0); pk = mat("page", "#FBF3E0", .95); hy = mat("hyoshi", "#177083", .6); op = lambda k: (lambda q: smooth(q) + .07 * math.sin(math.pi * cl((q - .7) / .6)))(cl((u - .10 * k) / .34))
    box((0, 0, -.03), (6.0, 4.0, .05), hy, bev=.02)
    for s in (-1, 1):      # ページのたば（とじ目へ、ゆるくしずむ）
        me = bpy.data.meshes.new("pg"); N = 24; X_ = [s * 2.86 * i / N for i in range(N + 1)]; Z = [.17 - .13 * math.exp(-abs(x) / .16) + .03 * math.sin(math.pi * abs(x) / 2.86) for x in X_]; V = [(x, y, z) for x, z in zip(X_, Z) for y in (-1.88, 1.88)] + [(x, y, 0) for x in X_ for y in (-1.88, 1.88)]; n = 2 * (N + 1); me.from_pydata(V, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N)] + [(2 * i, 2 * i + 2, n + 2 * i + 2, n + 2 * i) for i in range(N)] + [(2 * N, 2 * N + 1, n + 2 * N + 1, n + 2 * N)]); me.materials.append(pk); [setattr(f, "use_smooth", i < N) for i, f in enumerate(me.polygons)]; add(bpy.data.objects.new("pg", me)); [box((s * (2.87 + .004 * (j % 2)), 0, .02 + .024 * j), (.02, 3.76, .010), mat("pgl" + str(j % 2), ("#EADFC6", "#FFF9EA")[j % 2], .95), bev=0) for j in range(6)]
    # 奥から: 空 → 山 → 牌の町 → 木 → 卓と3人 → 手前の点棒のさく
    def sora_e(e, z): nuki([(.92 + .40 * math.cos(t), 2.20 + .40 * math.sin(t)) for t in np.linspace(0, TAU, 60, endpoint=False)], z, mat("tsukiP", "#FFE9A8", .8, .55), .02, e); [nuki([(x + a * r, y + b * r) for a, b in hoshi_(1)], z, mat("hoshiP", "#FFD35A", .8, .5), .012, e) for x, y, r in ((-1.7, 1.9, .10), (-1.0, 2.45, .13), (-.2, 2.1, .08), (.25, 2.62, .11), (1.75, 1.65, .09), (-1.95, 1.35, .07))]; [nuki([(cx + cr * math.cos(t), cy + cr * math.sin(t)) for t in np.linspace(0, TAU, 36, endpoint=False)], z + .02 + .001 * j, mat("kumoP", "#DCEBF2", .95), .014, e) for j, (cx, cy, cr) in enumerate(((-1.30, 1.70, .17), (-1.06, 1.80, .24), (-.80, 1.74, .20), (-.60, 1.68, .14)))]; nuki([(-1.42, 1.54), (-.50, 1.54), (-.50, 1.68), (-1.42, 1.68)], z + .025, mat("kumoP", "#DCEBF2", .95), .014, e)
    tatsu_([(-2.35, 0), (2.35, 0)] + [(2.35 * math.cos(t), 1.35 + 1.62 * math.sin(t)) for t in np.linspace(0, math.pi, 44)], 0, 1.45, "#2B4F7C", op(0), e_=sora_e)
    tatsu_(yama_p(4.5, 1.45, 2.4, 3), 0, 1.12, "#3E7F74", op(.6)); tatsu_(yama_p(4.3, .95, 3.4, 8), 0, .82, "#5FA58A", op(1.0))
    for i, (c, x, y, k, yn) in enumerate((("m1", -1.72, .58, 1.0, "#E5684F"), ("p5r", -1.08, .66, 1.18, "#E9A53C"), ("s5r", 1.12, .66, 1.18, "#4C8FCB"), ("z1", 1.75, .58, 1.0, "#E5684F"))):      # 牌の家（牌の絵の紙に、屋根）
        def ie_(e, z, c=c, k=k, yn=yn): e_ita(os.path.join(BIG, c + ".webp"), .60 * k, .75 * k, (0, .39 * k, z), par=e); nuki([(-.42 * k, .74 * k), (.42 * k, .74 * k), (0, 1.12 * k)], z, mat("yane" + yn, yn, .9), .03, e)
        tatsu_([(-.30 * k, 0), (.30 * k, 0), (.30 * k, .74 * k), (-.30 * k, .74 * k)], x, y, "#FFFDF4", op(1.4 + .15 * i), e_=ie_)
    a = op(2.2); tatsu_([(-.92, 0), (-.74, 0), (-.66, .40), (.66, .40), (.74, 0), (.92, 0), (.86, .56), (-.86, .56)], 0, -.20, "#8A5A34", a, e_=lambda e, z: nuki([(-.80, .47), (.80, .47), (.80, .545), (-.80, .545)], z, mat("feltP", "#2E8B57", .95), .012, e))
    for j, (x, y, c, k) in enumerate(((-1.28, -.02, "#3F9C86", "#3A2A20"), (0, .22, "#E8A05A", "#6B3E26"), (1.28, -.02, "#5B7FC7", "#2B2320"))): hito_p(c, k, None, x, y, op(2.4 + .2 * j))
    for j in range(5): tile(("z7", "z6", "z5", "p1", "s1")[j], (-.44 + .22 * j, -.12, .10 + .555 * a), (math.pi / 2 * 0 + 1.25, 0, 0), .78) if a > .9 else None
    [tatsu_([(-.055, 0), (.055, 0), (.055, .42), (0, .50), (-.055, .42)], x, -.72, ("#E5483B", "#F2C230", "#3E8DE0", "#46A35B", "#F7F2E4")[i % 5], op(3.0 + .06 * i), e_=lambda e, z: nuki([(.022 * math.cos(t), .25 + .022 * math.sin(t)) for t in np.linspace(0, TAU, 14, endpoint=False)], z, mat("poti", "#FFFFFF" , .8), .006, e)) for i, x in enumerate([-2.2 + .30 * k for k in range(5)] + [1.0 + .30 * k for k in range(5)])]
    for tx, x, y in (("むかしむかし、あるところに", -1.42, -1.12), ("あと一人をさがす", -1.44, -1.44), ("三人の麻雀好きが", 1.44, -1.12), ("いました。", 1.44, -1.44)): moji(tx, (x, y, .205), .232, "#3A2A20", font=FU)
    aka((-3.4, -3.2, 5.2), (0, .4, .8), 360, "#FFD9A0", 1.6); aka((3.8, -2.4, 3.2), (0, 0, .8), 90, "#9CC6FF", 2.4); aka((0, 4.5, 4.5), (0, .6, 1.2), 160, "#FFE7C0", 2.0); point((1.0, .6, 2.1), 10 * op(0), "#FFE9A8", .25); cam((lerp(1.6, .45, u), -8.6, 5.0), (0, .05, .70), 53, 5)
# ---- 3 クリッカー ----
def kusari(P, r, m):
    """玉の鎖"""
    [ball(p, r, m, 16) for p in P]; sen(P, r * .30, m)
def s_click(u=.46):
    """牌がそのままボタンの、カチカチ押すキーホルダー（大三元）。押した牌は沈んで、下が光る"""
    sora("#D9F3EA", "#A9DFD0", .6, False); box((0, 0, -.06), (30, 30, .1), mat("mint", "#A9DFD0", .85), bev=0); g = add(bpy.data.objects.new("cl", None)); a_ = set(sc.objects); W_ = 3.62; ko = jyushi("koushi", "#FFB9CB", 1.12, .06)
    [setattr(o, "visible_shadow", True) for o in ()]; F_ = nuki(kaku(W_, 1.66, .34, 12), 0, ko, .62); b = F_.modifiers.new("b", "BEVEL"); b.width = .07; b.segments = 4; nuki(kaku(W_ - .16, 1.50, .28, 12), .03, mat("kiban3", "#FFFFFF", .5), .05); fr = mat("wakuW", "#FFFFFF", .3, coat=.7)
    N_ = (.18, .46, .74); tm = [cl(1 - abs(u - t) / .085) for t in N_]; k = 3.55
    for i, (c, x) in enumerate(zip(("z5", "z6", "z7"), (-1.13, 0, 1.13))):
        q = smooth(tm[i]); z = .62 + TT * k / 2 - .02 - .30 * q; tile(c, (x, 0, z), (0, 0, 0), k); box((x, 0, .20), (.62, .62, .24), mat("sw", "#F6FAFA", .4), bev=.04); sp = mat("bane3", "#E8EEF0", .2, metal=.95); sen([(x + .15 * math.cos(t), .15 * math.sin(t), .30 + (z - TT * k / 2 - .30) * t / (TAU * 4)) for t in np.linspace(0, TAU * 4, 70)], .020, sp); [box((x + (dx or 0), 0, .22), s_, mat("jiku", "#FF7E6B", .4), bev=.01) for dx, s_ in ((0, (.26, .09, .34)), (0, (.09, .26, .34)))]
        li = mat(f"led{int(q * 20)}", "#FFF2B0", .4, .2 + 9 * q); [box((x, sy * .60, .10), (.50, .07, .05), li, bev=.01) for sy in (-1, 1)]; q > .02 and point((x, 0, .16), 26 * q, "#FFE27A", .12); nuki([(x + a, b) for a, b in kaku(.98, 1.27, .10)], .612, mat("ana", "#E88BA6", .4), .012)
        for j in range(3):      # カチッの線
            w = tm[i]; w > .55 and [bou((x + s * (.30 + .16 * j) * 1.0, .80, 1.05), (x + s * (.36 + .20 * j), 1.02 - .04 * j, 1.12), .020, mat("senP", "#E5483B", .6), None) for s in (-1, 1)]
    st = mat("kin3", "#F5F0E2", .18, metal=.95); nuki([(x * 1.0 - W_ / 2 - .12, y) for x, y in kaku(.50, .52, .18, 10)], .20, ko, .24); fuchi((-W_ / 2 - .22, 0, .34), .30, st, .045, 60, (0, math.pi / 2 - .35, 0)); kusari([tuple((1 - t) ** 3 * a_1 + 3 * (1 - t) ** 2 * t * a_2 + 3 * (1 - t) * t * t * a_3 + t ** 3 * a_4 for a_1, a_2, a_3, a_4 in zip((-W_ / 2 - .50, 0, .20), (-W_ / 2 - 1.35, .1, .085), (-W_ / 2 - .9, 1.55, .085), (-W_ / 2 + .35, 1.62, .085))) for t in np.linspace(0, 1, 27)], .066, st); fuchi((-W_ / 2 + .72, 1.66, .10), .36, st, .055)
    e = add(bpy.data.objects.new("lg", None)); nuki(kaku(.62, .62, .16), 0, mat("lgw", "#FFFFFF", .4), .03, e); e_ita(LOGO, .54, .54, (0, 0, .034), par=e); puku(kaku(.60, .60, .15), .11, jyushi("jyu"), e); e.location = (-W_ / 2 + 1.55, 1.86, .02); e.rotation_euler = (0, 0, -1.02 + .15); fuchi((-W_ / 2 + 1.13, 1.72, .06), .12, st, .024)
    [setattr(o, "parent", g) for o in list(sc.objects) if o not in a_ and o.parent is None and o.type != "LIGHT"]; g.rotation_euler = (0, 0, 1.02); g.location = (.55, .25, 0)
    aka((-3.6, 1.6, 5.0), (0, 0, .3), 270, "#FFFFFF", 2.2, 1.0); aka((3.8, -2.6, 4.2), (0, 0, .3), 150, "#FFE6C4", 2.6); aka((0, 4, 5), (0, 0, 0), 120, "#DFF4FF", 3); cam((lerp(-.8, -.4, u), -5.8, 6.8), (-.12, .10, .25), 62, 7)
# ---- 4 シャカシャカケース ----
def s_shaka(u=1.0):
    """すけたケースを、ふる → 小さな牌と点棒が舞って、落ちる（物理の計算）"""
    f = arg("--case", ""); PP, QQ, Z = butsuri(f); W, D, H = (float(v) for v in Z["box"]); q = u * (len(PP) - 1); P, Q = koma_(PP, QQ, q); i = min(len(PP) - 2, int(q)); w = q - i; hx_, hz_ = (float(Z[k][i] * (1 - w) + Z[k][i + 1] * w) for k in ("hx", "hz"))
    sora("#CFEAF7", "#8CCBE8", .7, False); box((0, 0, -3.02), (30, 30, .1), mat("yukaS", "#9ED3EA", .85), bev=0); c = add(bpy.data.objects.new("case", None)); a_ = set(sc.objects); gl = jyushi("caseG", "#F4FBFF", 1.10, .02); R3 = lambda P_, y, m, d: (lambda o: (setattr(o, "rotation_euler", (math.pi / 2, 0, 0)), setattr(o, "location", (0, y, 0)), o)[2])(nuki(P_, 0, m, d))
    wk = jyushi("wakuS", "#FFA9C6", 1.15, .10); wk.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .45; O_, I_ = kaku(W + .42, H + .42, .42, 12), kaku(W + .04, H + .04, .24, 12); n = len(O_)      # すけたピンクのわく
    me = bpy.data.meshes.new("waku"); y0, y1 = -D / 2 - .06, D / 2 + .06; V = [(x, y, z) for L in (O_, I_) for y in (y0, y1) for x, z in L]; F = [f_ for i_ in range(n) for j in [(i_ + 1) % n] for f_ in ((i_, j, n + j, n + i_), (2 * n + i_, 3 * n + i_, 3 * n + j, 2 * n + j), (i_, 2 * n + i_, 2 * n + j, j), (n + i_, n + j, 3 * n + j, 3 * n + i_))]; me.from_pydata(V, [], F); me.materials.append(wk); wo = add(bpy.data.objects.new("waku", me)); b = wo.modifiers.new("b", "BEVEL"); b.width = .05; b.segments = 3; b.limit_method = "ANGLE"
    ft = R3(kaku(W + .10, H + .10, .26, 12), -D / 2 - .02, gl, .035); ft.visible_shadow = False
    R3(kaku(W + .10, H + .10, .26, 12), D / 2 + .05, mat("ura", "#0E5B69", .55), .04); y_ = D / 2 + .005; m1 = mat("uraM", "#FFE9A8", .6, .25); nuki_ = lambda P_, m, y: R3(P_, y, m, .006); nuki_([(.95 * math.cos(t), .55 + .95 * math.sin(t)) for t in np.linspace(0, TAU, 70, endpoint=False)], m1, y_)
    e = e_ita(os.path.join(BIG, "s1.webp"), 1.20, 1.50, (0, y_ - .012, .55), (math.pi / 2, 0, 0)); [nuki_([(x + a * r, z + b_ * r) for a, b_ in hoshi_(1)], mat("uraH", "#FFC93C", .5, .4), y_) for x, z, r in ((-1.2, 1.6, .13), (1.2, 1.35, .10), (-1.25, .1, .08), (1.28, .35, .12), (-.8, 1.82, .07), (.75, 1.80, .08))]
    tn = {10000: "#E5483B", 5000: "#F2C230", 1000: "#3E8DE0", 500: "#46A35B", 100: "#F7F2E4"}
    for j, (k_, s_, p, r) in enumerate(zip(Z["kind"], Z["size"], P, Q)):
        k_ = str(k_); p = V3([float(v) for v in p])
        if k_ == "tama": o = ball(p, float(s_[0]), mat(f"tama{j % 5}", RAME[j % 5] if j % 5 < 4 else "#FFFFFF", .15, .05, .2, .9), 20)
        elif k_.isdigit(): o = box(p, tuple(2 * float(v) for v in s_), mat("tn" + k_, tn[int(k_)], .3, coat=.5), bev=.018); o.rotation_euler = r.to_euler(); [setattr(tama((x, 0, s * float(s_[2])), .020, mat("tnd", "#FFFFFF" if k_ != "100" else "#1B2226", .4), (1, 1, .25), o), "name", f"tnd{j}{s}{x}") for x in ((0,) if k_ != "10000" else (-.12, 0, .12)) for s in (-1, 1)]
        else: o = tile(k_, p, (0, 0, 0), float(Z["k"])); o.rotation_euler = r.to_euler()
        o.name = f"naka{j}"
    st = mat("kin3", "#F5F0E2", .18, metal=.95); box((0, 0, H / 2 + .34), (.62, .30, .34), wk, bev=.10); fuchi((0, 0, H / 2 + .62), .26, st, .045, 60, (math.pi / 2, 0, .5)); ku = [(.02 * math.sin(k * 1.3) + .85 * math.sin(k / 23 * 1.25) ** 2, .05, H / 2 + .92 + .105 * k * math.cos(k / 23 * .9)) for k in range(20)]; kusari(ku, .062, st)
    [setattr(o, "parent", c) for o in list(sc.objects) if o not in a_ and o.parent is None and o.type != "LIGHT"]; c.location = (hx_, 0, hz_); c.rotation_euler = (0, .10 * hx_ / .42, -.22 + .10 * math.sin(u * 3))
    aka((-3.4, -4.4, 4.2), (0, 0, 0), 340, "#FFFFFF", 2.0, 3.0); aka((3.8, -3.4, 1.0), (0, 0, 0), 150, "#FFE3EE", 2.4); aka((0, 3.5, 4.0), (0, 0, 0), 160, "#FFFFFF", 2.4); aka((0, -5.5, -1.0), (0, 0, -1), 60, "#DFF4FF", 3); cam((lerp(-.6, .5, u), -10.6, .9), (0, 0, .42), 68, 8)
SH = dict(seal=s_seal, ehon=s_ehon, click=s_click, shaka=s_shaka)
if __name__ == "__main__": main(SH, {})

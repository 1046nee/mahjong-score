# -*- coding: utf-8 -*-
"""「手ざわりの麻雀」（docs/video-ideas.md「26」）: seal・yori＝背面に印刷した3Dシール（前の、手前の面に印刷した形は seal_men）・ehon＝しかけ絵本・click＝クリッカー・shaka＝シャカシャカケース。画像にも、短い動画にもなる（u＝0〜1 の進み）。部品は kagaku3d.py
  bpyvenv/bin/python tools/b3d/tezawari3d.py --shots seal,ehon,click,shaka --size 1080x1350 --samples 96 --out <フォルダ> --case <tezawari_sim.py の npz>
牌は3Dの牌（tile）と、その絵（assets/tiles3d/big）だけ。シールの絵柄・台紙・ケースは、自分たちの形"""
from kagaku3d import *
from mathutils import Quaternion
BIG = os.path.join(T3, "big"); ART = arg("--art", "")      # 牌を正面から見た絵（--shomen で作る）
LOGO = os.path.join(HERE, "..", "..", "assets", "favicon.png")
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
# ---- 牌を正面から見た絵（3Dの牌を、まっすぐ正面から、影なしで写す）----
def shomen(out):
    """34種＋赤5の、正面の絵。<牌>.png＝表の面だけ（白い地つき）・<牌>_ji.png＝絵の所だけ（地はすける。すける牌に使う）"""
    from PIL import Image
    os.makedirs(out, exist_ok=True); sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.render.resolution_x, sc.render.resolution_y = 600, 800
    for c in [f"{x}{i}" for x in "mps" for i in range(1, 10)] + [f"z{i}" for i in range(1, 8)] + ["m5r", "p5r", "s5r"]:
        if arg("--dore", c) and c not in arg("--dore", c).split(",") or os.path.exists(os.path.join(out, c + "_ji.png")): continue
        kesu(); o = tile(c, (0, 0, 0)); w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
        cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = TL * .90; k = add(bpy.data.objects.new("c", cd)); k.location = (0, 0, 2); sc.camera = k; f = os.path.join(out, c + ".png"); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
        im = np.asarray(Image.open(f).convert("RGB")).astype(float) / 255; ji = np.percentile(im.reshape(-1, 3), 80, 0); im = np.clip(im / ji, 0, 1); d = np.clip((1 - im.min(2)) * 1.9 - .16, 0, 1); Image.fromarray((np.clip(im * np.array([1.0, .995, .97]), 0, 1) * 255).astype(np.uint8)).save(f); rgb = np.where(d[..., None] > .02, 1 - (1 - im) / np.maximum(d[..., None], .25), im); Image.fromarray((np.dstack([np.clip(rgb, 0, 1), d]) * 255).astype(np.uint8), "RGBA").save(f[:-4] + "_ji.png")
# ---- 1 ボンボンドロップシール ----
def insatsu(path, kira=True):
    """**手前のふくらんだ面**に印刷した絵＋ホログラムのラメ。ラメの1粒ずつは向きがちがう鏡なので、見る角度が変わると、光る粒が入れかわる"""
    n = ("k_" if kira else "f_") + os.path.basename(path); m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; b = N["Principled BSDF"]; i = N.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(path, check_existing=True); i.extension = "EXTEND"
    if not kira: L.new(i.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .55; return m
    b.inputs["Roughness"].default_value = .28; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = .015; b.inputs["Coat IOR"].default_value = 1.6
    tc = N.new("ShaderNodeTexCoord"); v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 62; L.new(tc.outputs["Object"], v.inputs["Vector"]); sep = N.new("ShaderNodeSeparateColor"); L.new(v.outputs["Color"], sep.inputs["Color"])
    kazu = N.new("ShaderNodeMath"); kazu.operation = "GREATER_THAN"; kazu.inputs[1].default_value = .66; L.new(sep.outputs["Red"], kazu.inputs[0]); oki = N.new("ShaderNodeMath"); oki.operation = "LESS_THAN"; oki.inputs[1].default_value = .40; L.new(v.outputs["Distance"], oki.inputs[0]); ms = N.new("ShaderNodeMath"); ms.operation = "MULTIPLY"; L.new(kazu.outputs[0], ms.inputs[0]); L.new(oki.outputs[0], ms.inputs[1])
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Color"].default_value = hx("#FF6FB0"); hs.inputs["Saturation"].default_value = .75; hs.inputs["Value"].default_value = 1.5; L.new(sep.outputs["Green"], hs.inputs["Hue"]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(ms.outputs[0], mx.inputs["Factor"]); L.new(i.outputs["Color"], mx.inputs[6]); L.new(hs.outputs["Color"], mx.inputs[7]); L.new(mx.outputs[2], b.inputs["Base Color"]); L.new(ms.outputs[0], b.inputs["Metallic"])
    g = N.new("ShaderNodeNewGeometry"); sub = N.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (.5, .5, .5); L.new(v.outputs["Color"], sub.inputs[0]); sk = N.new("ShaderNodeVectorMath"); sk.operation = "SCALE"; L.new(sub.outputs[0], sk.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 1.25; L.new(ms.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], sk.inputs["Scale"]); ad = N.new("ShaderNodeVectorMath"); L.new(g.outputs["Normal"], ad.inputs[0]); L.new(sk.outputs[0], ad.inputs[1]); no = N.new("ShaderNodeVectorMath"); no.operation = "NORMALIZE"; L.new(ad.outputs[0], no.inputs[0]); L.new(no.outputs[0], b.inputs["Normal"]); L.new(g.outputs["Normal"], b.inputs["Coat Normal"]); return m
def seal_men(c, w, h, taka, kira=True, sori=0.0):
    """1枚のシール。taka＝ふくらみの高さ（0＝ふつうの平らなシール。sori＝かどの、めくれ）。絵は、表の面に沿って曲がる"""
    e = add(bpy.data.objects.new("seal_" + c, None)); art = os.path.join(ART, c + ".png"); ry = .19 * min(w, h); P = kaku(w, h, ry, 10); n = len(P)
    if taka > 0: S_ = [1, .996, .985, .965, .935, .89, .83, .75, .65, .52, .36, .18]; Z = [.012 + taka * (1 - s ** 2.9) ** .5 for s in S_]; top = .012 + taka
    else: S_ = [1, .8, .55, .28]; Z = [.012] * 4; top = .012
    V = [(x * s, y * s, z) for s, z in zip(S_, Z) for x, y in P] + [(0, 0, top)]; V = [(x, y, z + sori * max(0, (x / w + y / h) - .55) ** 2 * 3) for x, y, z in V]; F = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(S_) - 1) for i in range(n)] + [((len(S_) - 1) * n + i, (len(S_) - 1) * n + (i + 1) % n, len(V) - 1) for i in range(n)]
    me = bpy.data.meshes.new("men"); me.from_pydata(V, [], F); uv = me.uv_layers.new(); [setattr(uv.data[l], "uv", (.5 + V[me.loops[l].vertex_index][0] / (w * 1.02), .5 + V[me.loops[l].vertex_index][1] / (h * 1.02))) for l in range(len(me.loops))]; me.materials.append(insatsu(art, kira)); [setattr(f, "use_smooth", True) for f in me.polygons]; o = add(bpy.data.objects.new("men", me)); o.parent = e
    if taka > 0: q = nuki([(x * (1 + .05 / w), y * (1 + .05 / h)) for x, y in P], 0, jyushi("fuchiJ", "#FFFFFF", 1.2, .03), .030, e); q.visible_shadow = False
    return e
EGARA = 1.24      # 3Dシールの絵柄を、小さくする割合（樹脂のレンズで大きく見えて、ふちまで広がるため。まわりに白い余白を残す。2026-12-26 ユーザーの指定「もう少しだけ絵柄を縮小」）
def seal_ura(c, w, h, taka, egara=EGARA):
    """**背面に印刷した3Dシール**: 平らな底に、牌の正面の絵（まっすぐ）。その上に、すきとおった、ぷっくりした樹脂。絵は、レンズのように少し大きく、奥にあるように見える（2026-12-26 ユーザーの指定）"""
    e = add(bpy.data.objects.new("seal3_" + c, None)); P = kaku(w, h, .19 * min(w, h), 12); nuki([(x * 1.0, y * 1.0) for x, y in P], 0, mat("shiro", "#FFFFFF", .5), .008, e); n = len(P)
    rd = random.Random(sum(map(ord, c)))      # 樹脂の中の、細かいラメ（底の近くに、まばらに）
    for j, cl_ in enumerate(RAME):
        L = [(rd.uniform(-.44, .44) * w, rd.uniform(-.44, .44) * h, .014 + taka * .45 * rd.random()) for _ in range(26)]; t = tsubu(L, .0068 * w / .68, mat("rameU" + cl_, cl_, .12, .5, .85), 6); t.parent = e; t.name = f"rame{c}{j}"
    m = jyushi("jyuU", "#FFFFFF", 1.42, .004); o = puku(P, taka, m, e, 2.7); o.location = (0, 0, .009); me = o.data; me.materials.append(insatsu(os.path.join(ART, c + ".png"), False)); f = me.polygons[len(me.polygons) - 1]; f.material_index = 1; f.use_smooth = False; uv = me.uv_layers.new()      # 樹脂の底の面そのものが、印刷（絵と樹脂の間に、すき間が無い）
    for l in f.loop_indices: v = me.vertices[me.loops[l].vertex_index].co; uv.data[l].uv = (.5 + v.x / (w * 1.02) * egara, .5 + v.y / (h * 1.02) * egara)
    return e
CHIPC = ("#D8433B", "#177083", "#2F62C0", "#2B3038", "#7A4FB5"); BOC = {10000: "#E5483B", 5000: "#F2C230", 1000: "#3E8DE0", 500: "#46A35B", 100: "#F7F2E4"}      # チップと点棒の色
def kaku_e(im, f): t = f"{f}.{os.getpid()}.png"; im.save(t); os.replace(t, f)      # いくつもの描画が同時に作っても、書きかけを読まない
def e_chip(j):
    """チップを正面から見た絵（字は入れない）。返すのは、絵の場所"""
    from PIL import Image, ImageDraw
    f = os.path.join(OUT, f"_chip{j}.png")
    if not os.path.exists(f):
        n = 1200; im = Image.new("RGB", (n, n), CHIPC[j]); d = ImageDraw.Draw(im); c = n / 2; r = c * .97
        for k in range(6): d.pieslice((c - r * 1.2, c - r * 1.2, c + r * 1.2, c + r * 1.2), k * 60 - 11, k * 60 + 11, fill="#FFFFFF")
        for q, col in ((.72, CHIPC[j]), (.58, "#FFFFFF"), (.49, CHIPC[j])): d.ellipse((c - r * q, c - r * q, c + r * q, c + r * q), fill=col)
        kaku_e(im.resize((600, 600), Image.LANCZOS), f)
    return f
def e_bo(v):
    """点棒を正面から見た絵（点の数と色は、tenbo3d.py と同じ）"""
    from PIL import Image, ImageDraw
    f = os.path.join(OUT, f"_bo{v}.png")
    if not os.path.exists(f):
        w, h = 1600, 360; im = Image.new("RGB", (w, h), BOC[v]); d = ImageDraw.Draw(im); D = lambda x, y, r, c: d.ellipse((w * x - r, h * y - r, w * x + r, h * y + r), fill=c); W_ = "#FFFFFF"; B_ = "#1B2226"
        for x, y, r, c in {10000: [(.5, .5, 62, W_)] + [(.5 + a * .085, .5 + b * .21, 26, W_) for a in (-1, 1) for b in (-1, 1)] + [(.5 + a * .15, .5, 26, W_) for a in (-1, 1)], 5000: [(.5, .5, 40, "#D8321E")] + [(.5 + a * .06, .5 + b * .21, 30, "#D8321E") for a in (-1, 1) for b in (-1, 1)], 1000: [(.5, .5, 58, W_)], 500: [(.5 + a * .055, .5 + b * .19, 24, W_) for a in (-1.5, -.5, .5, 1.5) for b in (-1, 1)], 100: [(.5 + a * .055, .5 + b * .19, 24, B_) for a in (-1.5, -.5, .5, 1.5) for b in (-1, 1)]}[v]: D(x, y, r, c)
        kaku_e(im.resize((800, 180), Image.LANCZOS), f)
    return f
def seal_kata(P, w, h, taka, path, egara=1.0, fuchi=.020, iro_=None, suke=False):
    """小さい3Dシール: 輪かく P の底に絵、上に、すきとおった、ぷっくりした樹脂。まわりに、樹脂だけの細いふち"""
    e = add(bpy.data.objects.new("sealk", None)); n = len(P); k = lambda q: [(x * (1 + 2 * q / w), y * (1 + 2 * q / h)) for x, y in P]
    f = nuki(k(fuchi), 0, jyushi("fuchiK", "#F4FBFF", 1.2, .03), .014, e); f.visible_shadow = False; iro_ and nuki(k(.013), .002, mat("furi" + iro_, iro_, .35, coat=.6), .0125, e); m = jyushi("jyuK", "#FFFFFF", 1.42, .004); o = puku(P, taka, m, e, 2.7); o.location = (0, 0, .015); me = o.data; me.materials.append(insatsu_s(path) if suke else mat("shironuri", "#FFFFFF", .35) if "z5_" in path else insatsu(path, False)); q = me.polygons[len(me.polygons) - 1]; q.material_index = 1; q.use_smooth = False; uv = me.uv_layers.new()
    for l in q.loop_indices: v = me.vertices[me.loops[l].vertex_index].co; uv.data[l].uv = (.5 + v.x / (w * 1.02) * egara, .5 + v.y / (h * 1.02) * egara)
    return e
def insatsu_s(path):
    """**牌の白い地を出さない印刷**: 絵の所だけ色がのり、ほかは樹脂のまま、すける（2026-12-26 ユーザーの指定）"""
    n = "s_" + os.path.basename(path); m = bpy.data.materials.get(n)
    if m: return m
    m = jyushi(n, "#FFFFFF", 1.42, .004); t = m.node_tree; N, L = t.nodes, t.links; b = N["Principled BSDF"]; i = N.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(path, check_existing=True); i.extension = "CLIP"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (1, 1, 1, 1); L.new(i.outputs["Alpha"], mx.inputs["Factor"]); L.new(i.outputs["Color"], mx.inputs[7]); L.new(mx.outputs[2], b.inputs["Base Color"])
    g = N.new("ShaderNodeMath"); g.operation = "SUBTRACT"; g.inputs[0].default_value = 1; L.new(i.outputs["Alpha"], g.inputs[1]); L.new(g.outputs[0], b.inputs["Transmission Weight"]); r = N.new("ShaderNodeMath"); r.operation = "MULTIPLY_ADD"; r.inputs[1].default_value = .35; r.inputs[2].default_value = .004; L.new(i.outputs["Alpha"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Roughness"]); return m
SHEET = ("m1 m2 m3 m4 m5", "m6 m7 m8 m9 m5r", "p1 p2 p3 p4 p5", "p6 p7 p8 p9 p5r", "s1 s2 s3 s4 s5", "s6 s7 s8 s9 s5r", "z1 z2 z3 z4", "z5 z6 z7", "c0 c1 c2 c3 c4", "b10000 b5000 b1000 b500 b100"); KUGIRI = (0, 0, 1, 1, 2, 2, 3, 3, 4, 5)      # 1行に5枚・種類ごと（萬子・筒子・索子・字牌・チップ・点棒）。種類の間を、少しあける
def s_sheet(u=.0):
    """**小さい3Dシールのシート**: 1行に5枚・10行。種類ごとに、まっすぐ並べる。牌は、白い地を出さず、絵だけ（「白」だけは、白くぬる）。牌とチップと点棒だけ（2026-12-26 ユーザーの指定）。まっすぐ見る → 寄って、ぷっくりが見える"""
    sora("#EAF7F3", "#BFE4DC", .62, False); box((0, 0, -.06), (30, 30, .1), mat("tukueM", "#2F9C98", .75), bev=0); W_, H_ = 3.46, 7.05; nuki(kaku(W_, H_, .20), 0, mat("daiM", "#FFF6DC", .32, coat=.4), .03); nuki([(x, y - .34) for x, y in kaku(W_ - .22, H_ - .92, .12)], .031, mat("waku", "#177083", .4), .003); nuki([(x, y - .34) for x, y in kaku(W_ - .25, H_ - .95, .11)], .035, mat("kami", "#CBE8F1", .35, coat=.3), .003)
    cyl((0, 3.34, .031), .10, .004, mat("ana", "#3B7F7C", .8), 32); moji("麻雀 ボンボンドロップシール", (0, 3.00, .034), .25, "#177083", ext=.002)
    for r, L in enumerate(SHEET):
        L = L.split(); n = len(L); y = 2.36 - r * .565 - KUGIRI[r] * .075
        for j, c in enumerate(L):
            x = (j - (n - 1) / 2) * .635
            if c[0] == "c": s_ = seal_kata([(.215 * math.cos(q), .215 * math.sin(q)) for q in np.linspace(0, TAU, 40, endpoint=False)], .43, .43, .115, e_chip(int(c[1])))
            elif c[0] == "b": s_ = seal_kata(kaku(.56, .15, .066, 7), .56, .15, .075, e_bo(int(c[1:])), 1.0, .016)
            else: s_ = seal_kata(kaku(.40, .50, .085, 9), .40, .50, .125, os.path.join(ART, c + "_ji.png"), 1.10, .022, None, c != "z5")
            s_.location = (x, y, .039)
    k = smooth((u - .18) / .62); aka((-2.6, 3.2, 3.2), (.2, 0, 0), 120, "#FFFFFF", .5, 3.4); aka((3.4, 1.6, 2.6), (.3, -.3, 0), 70, "#FFFFFF", .35, 2.6); aka((0, -4.0, 5.0), (0, 0, 0), 60, "#E4F6FF", 3); a = lerp(0, .50, k); kam_ = V3((0, 0, .03)).lerp(V3((.05, .55, .06)), k); R = lerp(10.0, 5.2, k); e = lerp(1.44, .90, k); cam(kam_ + V3((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * R, tuple(kam_), 62, 8)
NARABI = ("z7", "z6", "z5", "m1", "p1", "s1", "m5r", "p5r", "s5r", "z1", "p9", "s8")
def daishi(x0, dai, col, sub):
    W_, H_ = 2.62, 4.75; nuki([(x + x0, y) for x, y in kaku(W_, H_, .18)], 0, mat("daishi", "#FBFEFD", .30, coat=.5), .035); nuki([(x + x0, y + 2.03) for x, y in kaku(W_ - .16, .52, .13)], .036, mat("obi" + col, col, .4, coat=.4), .006); moji(dai, (x0, 2.10, .045), .48, "#FFFFFF"); moji(sub, (x0, 1.88, .045), .31, "#FFFFFF")
def s_seal(u=.5):
    """左＝ふつうの平らなシール・右＝背面に印刷した3Dシール。同じ12枚。カメラが横へ回ると、右だけ、つやが動いて、中の絵が奥でずれて見える"""
    sora("#EAF7F3", "#BFE4DC", .28, False); box((0, 0, -.06), (30, 30, .1), mat("tukue", "#3E9C98", .75), bev=0); daishi(-1.40, "ふつうのシール", "#8A9A97", "平ら・つやなし"); daishi(1.40, "3Dシール", "#177083", "裏に印刷・ぷっくり")
    for j, c in enumerate(NARABI):
        x, y = (j % 3 - 1) * .80, 1.12 - (j // 3) * .98
        e = seal_men(c, .68, .86, 0, False, .10 if j in (2, 9) else 0); e.location = (-1.40 + x, y, .036); e = seal_ura(c, .68, .86, .25); e.location = (1.40 + x, y, .036)
    a = lerp(-.42, .42, u); aka((-2.6, 3.2, 3.6), (.6, 0, 0), 150, "#FFFFFF", .7, 3.4); aka((3.8, 2.2, 3.0), (.8, -.3, 0), 110, "#FFFFFF", .5, 2.6); aka((0, -4.0, 5.0), (0, 0, 0), 60, "#E4F6FF", 3); cam((6.6 * math.sin(a), -6.0 * math.cos(a), 8.4), (0, -.08, .05), 56, 8)
def s_yori(u=.5):
    """寄り: 平らな「中」と、背面に印刷した3Dシールの「中」"""
    sora("#EAF7F3", "#BFE4DC", .22, False); box((0, 0, -.06), (30, 30, .1), mat("tukueS", "#2F8F8C", .60, coat=.2), bev=0)
    e = seal_men("z7", 1.02, 1.30, 0, False, .16); e.location = (-.62, .05, .002); e = seal_ura("z7", 1.02, 1.30, .42, 1.50); e.location = (.62, .05, .002)
    a = lerp(-.60, .60, u); aka((-2.0, 2.6, 2.4), (.4, 0, 0), 105, "#FFFFFF", .5, 2.6); aka((3.0, 1.4, 1.8), (.5, 0, 0), 46, "#FFFFFF", .35, 2.0); aka((0, -3.0, 4.0), (0, 0, 0), 26, "#E4F6FF", 2.4); cam((4.3 * math.sin(a), -4.1 * math.cos(a), 2.75), (0, -.04, .08), 64, 5)
# ---- 2 しかけ絵本 ----
FU = "CZ_FUDE"
def tatsu_(P, x, y, col, a, z=.10, d=.035, e_=None, w=1.0):
    """紙の切りぬきが、下の折り目から立ち上がる（a＝0 寝ている 〜 1 立つ）。うしろへ寝ている"""
    e = add(bpy.data.objects.new("kami", None)); m = mat("kami" + col, col, .92); nuki(P, -d / 2, m, d, e); e.location = (x, y, z); e.rotation_euler = (math.pi / 2 * a, 0, 0); e_ and e_(e, d / 2 + .003); return e
def yama_p(w, h, n, seed, base=.0):
    rd = random.Random(seed); t = [rd.uniform(0, TAU) for _ in range(3)]; top = [(x, base + h * (.72 + .28 * math.sin(n * x / w * math.pi + t[0])) * (1 - .35 * (2 * x / w) ** 2)) for x in np.linspace(w / 2, -w / 2, 50)]; return [(-w / 2, 0), (w / 2, 0)] + top
def hito_p(col, kami, x, y, a, z0=.10):
    """紙の人（丸い頭と、三角の服）"""
    def kao(q, z):
        nuki([(.30 * math.cos(t), .70 + .28 * math.sin(t)) for t in np.linspace(0, TAU, 40, endpoint=False)], z, mat("hadaP", "#F6CFA6", .9), .012, q); nuki([(.33 * math.cos(t), .74 + .31 * math.sin(t)) for t in np.linspace(.05, math.pi - .05, 26)] + [(-.20, .84), (.02, .90), (.22, .82)], z + .012, mat("kamiP" + kami, kami, .9), .010, q); [nuki([(s * .11 + .034 * math.cos(t), .66 + .044 * math.sin(t)) for t in np.linspace(0, TAU, 16, endpoint=False)], z + .012, mat("meP", "#2B2320", .8), .006, q) for s in (-1, 1)]; sen([(.07 * math.cos(t), .575 + .045 * math.sin(t), z + .018) for t in np.linspace(math.pi * 1.1, math.pi * 1.9, 10)], .010, mat("kuchiP", "#B4483C", .8)).parent = q
    return tatsu_([(-.34, 0), (.34, 0), (.24, .42), (.12, .50), (-.12, .50), (-.24, .42)], x, y, col, a, z=z0, e_=kao)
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
    for j, (x, y, c, k) in enumerate(((-1.28, -.02, "#3F9C86", "#3A2A20"), (0, .22, "#E8A05A", "#6B3E26"), (1.28, -.02, "#5B7FC7", "#2B2320"))): hito_p(c, k, x, y, op(2.4 + .2 * j), .10 + .34 * (j == 1) * cl(op(2.6)))
    for j in range(5): tile(("z7", "z6", "z5", "p1", "s1")[j], (-.44 + .22 * j, -.12, .10 + .555 * a), (math.pi / 2 * 0 + 1.25, 0, 0), .78) if a > .9 else None
    [tatsu_([(-.055, 0), (.055, 0), (.055, .42), (0, .50), (-.055, .42)], x, -.72, ("#E5483B", "#F2C230", "#3E8DE0", "#46A35B", "#F7F2E4")[i % 5], op(3.0 + .06 * i), e_=lambda e, z: nuki([(.022 * math.cos(t), .25 + .022 * math.sin(t)) for t in np.linspace(0, TAU, 14, endpoint=False)], z, mat("poti", "#FFFFFF" , .8), .006, e)) for i, x in enumerate([-2.2 + .30 * k for k in range(5)] + [1.0 + .30 * k for k in range(5)])]
    for tx, x, y in (("むかしむかし、あるところに", -1.42, -1.12), ("あと一人をさがす", -1.44, -1.44), ("三人の麻雀好きが", 1.44, -1.12), ("いました。", 1.44, -1.44)): moji(tx, (x, y, .205), .232, "#3A2A20", font=FU)
    aka((-3.4, -3.2, 5.2), (0, .4, .8), 360, "#FFD9A0", 1.6); aka((3.8, -2.4, 3.2), (0, 0, .8), 90, "#9CC6FF", 2.4); aka((0, 4.5, 4.5), (0, .6, 1.2), 160, "#FFE7C0", 2.0); point((1.0, .6, 2.1), 10 * op(0), "#FFE9A8", .25); cam((lerp(1.6, .45, u), -8.6, 5.0), (0, .05, .70), 47, 5)
# ---- 3 クリッカー ----
def kusari(P, r, m):
    """玉の鎖"""
    [ball(p, r, m, 16) for p in P]; sen(P, r * .30, m)
def haguruma(p, r, n, h, m, a=0.0):
    """歯車"""
    P = [(q * math.cos(t), q * math.sin(t)) for i in range(n) for t, q in ((TAU * (i + .00) / n + a, r * .82), (TAU * (i + .22) / n + a, r * .82), (TAU * (i + .32) / n + a, r), (TAU * (i + .68) / n + a, r), (TAU * (i + .78) / n + a, r * .82))]; o = nuki(P, 0, m, h); o.location = p; ax = cyl((p[0], p[1], p[2] + h / 2), r * .22, h * 2.2, mat("jiku2", "#EDEFF0", .2, metal=.95), 24); return o
def ji_ita(c, w, h, par, z, hikari=0.0, col="#FFFFFF"):
    """すける牌の表の字（彫った所だけ色が入る）。押すと、字が光る"""
    path = os.path.join(ART, c + "_ji.png"); n = f"ji_{c}{int(hikari * 20)}"; m = bpy.data.materials.get(n)
    if not m:
        m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(path, check_existing=True); t.links.new(i.outputs["Color"], b.inputs["Base Color"]); t.links.new(i.outputs["Alpha"], b.inputs["Alpha"]); t.links.new(i.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .25 + 7.0 * hikari; b.inputs["Roughness"].default_value = .4
    me = bpy.data.meshes.new("jiita"); me.from_pydata([(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[k], "uv", q) for k, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); o = add(bpy.data.objects.new("jiita", me)); o.parent = par; return o
def sukehai(c, k, q, col):
    """すける牌（形は本物の牌と同じ角の丸み。中は空で、上に字・下に色のうすい背の層）"""
    e = add(bpy.data.objects.new("suke_" + c, None)); w, h, t = TW * k, TL * k, TT * k; g = jyushi("haiG", "#F6FCFF", 1.045, .01); g.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 1.0
    o = nuki(kaku(w, h, .13, 10), -t / 2, g, t, e); b = o.modifiers.new("b", "BEVEL"); b.width = .07; b.segments = 5; b.limit_method = "ANGLE"; [setattr(f, "use_smooth", True) for f in o.data.polygons]; o.visible_shadow = False
    se = nuki(kaku(w * .97, h * .97, .12, 10), -t / 2 + .015, jyushi("seG" + col, col, 1.03, .05), t * .20, e); se.visible_shadow = False; c != "z5" and ji_ita(c, w * .86, h * .86, e, t / 2 + .004, q); c == "z5" and [setattr(bou((sx * w * .33, sy * h * .35, t / 2 + .004), (sx2 * w * .33, sy2 * h * .35, t / 2 + .004), .014, mat(f"hakuW{int(q * 20)}", "#6FC3FF", .4, .5 + 7 * q)), "parent", e) for sx, sy, sx2, sy2 in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]; return e
def s_click(u=.50):
    """すける牌の、大三元クリッカー。中のばね・軸・歯車・金の接点まで見える。押すと、カチッと沈んで、その牌の色に光る"""
    sora("#0A2A33", "#12505C", .22, False); box((0, 0, -.06), (30, 30, .1), mat("tukueK", "#123F49", .42, coat=.3), bev=0); g = add(bpy.data.objects.new("cl", None)); a_ = set(sc.objects); W_ = 4.05; H1 = .98; ko = jyushi("koushiT", "#EEF9FF", 1.035, .01); st = mat("kin3", "#F5F0E2", .18, metal=.95); au = mat("ougon", "#E9B949", .22, metal=.95); cu = mat("dou3", "#D98A4A", .25, metal=.95); hg = mat("hagane3", "#C9D2D6", .22, metal=.95)
    F_ = nuki(kaku(W_, 1.72, .34, 12), 0, ko, H1); b = F_.modifiers.new("b", "BEVEL"); b.width = .07; b.segments = 4; b.limit_method = "ANGLE"; F_.visible_shadow = False; nuki(kaku(W_ - .20, 1.52, .26, 12), .05, mat("kibanM", "#0E6B57", .4, coat=.4), .05); rd = random.Random(3)
    for j in range(16): x, y = rd.uniform(-1.8, 1.8), rd.choice((-1, 1)) * rd.uniform(.50, .70); sen([(x, y, .106), (x + rd.uniform(-.4, .4), y, .106), (x + rd.uniform(-.4, .4), y * .8, .106)], .009, au)
    k = 3.70; LC = ("#7CCBFF", "#3FE08A", "#FF4D3D")
    for i, (c, x) in enumerate(zip(("z5", "z6", "z7"), (-1.24, 0, 1.24))):
        tm = (.18, .50, .82)[i]; d = u - tm; q = smooth((d + .055) / .045) if d < 0 else 1 - smooth((d - .04) / .10); hi = smooth((d + .02) / .03) * math.exp(-max(0, d - .06) * 7.5) if d > -.02 else 0.0; z = H1 + TT * k / 2 + .10 - .26 * q
        e = sukehai(c, k, hi, LC[i]); e.location = (x, 0, z); zb = z - TT * k / 2
        box((x, 0, .34), (.66, .62, .44), jyushi("swG", "#FFE3EA", 1.03, .03), bev=.05).visible_shadow = False      # スイッチの箱（すける）
        zz = zb - .02; [box((x, 0, (.36 + zz) / 2 + .02), s_, mat("jikuK", "#FF6F61", .35, coat=.5), bev=.015) for s_ in ((.24, .085, zz - .30), (.085, .24, zz - .30))]; box((x, 0, .34 - .16 * q), (.34, .34, .10), mat("jikuK", "#FF6F61", .35, coat=.5), bev=.02)
        sen([(x + .20 * math.cos(t), .20 * math.sin(t), .13 + (.30 - .16 * q - .13) * t / (TAU * 4)) for t in np.linspace(0, TAU * 4, 80)], .020, hg); sen([(x + .40 * math.cos(t), .40 * math.sin(t), .58 + (zb - .58) * t / (TAU * 3)) for t in np.linspace(0, TAU * 3, 80)], .024, hg)      # 中のばね・牌を持ち上げる外のばね
        for s in (-1, 1): sen([(x + s * .36, -.16, .10), (x + s * .36, -.16, .42), (x + s * (.27 - .05 * q), -.16, .50), (x + s * (.30 - .05 * q), -.16, .60)], .020, au); haguruma((x + s * .37, .56, .13), .17, 10, .06, au if s > 0 else cu, s * (.25 + 1.3 * q)); haguruma((x + s * .37, -.56, .13), .13, 8, .06, hg, -s * (.1 + 1.7 * q))      # 金の接点と、いっしょに回る歯車
        m = mat(f"ledK{i}{int(hi * 25)}", LC[i], .4, .4 + 26 * hi); [box((x + sx * .16, sy * .40, .135), (.14, .10, .05), m, bev=.015) for sx in (-1, 1) for sy in (-1, 1)]; hi > .01 and [setattr(o_, v_, False) for o_ in (point((x, 0, .24), 190 * hi, LC[i], .16), point((x, 0, z + .05), 60 * hi, LC[i], .18)) for v_ in ("visible_camera", "visible_transmission", "visible_glossy")]; [setattr(point((x, sy * .95, .75), 9, "#FFF4E0", .20), "visible_camera", False) for sy in (-1,)]
        if hi > .15:      # 光の輪
            r = .75 + .9 * (1 - hi); [setattr(fuchi((x, 0, H1 + .02), r, mat(f"waK{i}{int(hi * 25)}", LC[i], .4, 4 * hi), .010 * hi, 72), "name", f"waK{i}")]
    [cyl((sx * 1.86, sy * .70, H1 / 2 + .02), .055, H1 - .05, hg, 24) for sx in (-1, 1) for sy in (-1, 1)]; [cyl((sx * 1.86, sy * .70, H1 + .012), .085, .03, hg, 6) for sx in (-1, 1) for sy in (-1, 1)]
    nuki([(x_ - W_ / 2 - .12, y) for x_, y in kaku(.50, .52, .18, 10)], .34, ko, .24); fuchi((-W_ / 2 - .22, 0, .46), .30, st, .045, 60, (0, math.pi / 2 - .35, 0)); kusari([tuple((1 - t) ** 3 * a_1 + 3 * (1 - t) ** 2 * t * a_2 + 3 * (1 - t) * t * t * a_3 + t ** 3 * a_4 for a_1, a_2, a_3, a_4 in zip((-W_ / 2 - .40, -.10, .20), (-W_ / 2 - 1.35, .1, .085), (-W_ / 2 - .9, 1.55, .085), (-W_ / 2 + .35, 1.72, .085))) for t in np.linspace(0, 1, 28)], .066, st); fuchi((-W_ / 2 + .72, 1.76, .10), .36, st, .055)
    [setattr(o, "parent", g) for o in list(sc.objects) if o not in a_ and o.parent is None]; g.rotation_euler = (0, 0, .92); g.location = (.32, .18, 0)
    aka((-3.6, 1.6, 5.0), (0, 0, .5), 190, "#FFFFFF", 2.2, .8); aka((4.0, 1.4, 3.4), (0, 0, .5), 150, "#BFEAFF", 1.2, 2.6); aka((0, -5, 3), (0, 0, .4), 120, "#FFE6C4", 2.4); cam((lerp(-1.5, -.5, u), -6.6, 6.0), (-.12, .16, .46), 66, 7)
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
SH = dict(seal=s_seal, yori=s_yori, sheet=s_sheet, ehon=s_ehon, click=s_click, shaka=s_shaka)
if __name__ == "__main__": shomen(arg("--shomen", "")) if "--shomen" in sys.argv else main(SH, {})

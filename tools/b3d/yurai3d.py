# -*- coding: utf-8 -*-
"""「牌の絵の、正体」の場面（台本＝daihon_an.py の yurai・調べたこと＝docs/video-ideas.md「23」）。部品は kagaku3d.py
  CZ_FONT=<Noto Sans JP の太字> CZ_FUDE=<筆の字体> bpyvenv/bin/python tools/b3d/yurai3d.py --shots op,man@.7 --size 360x640 --samples 24 --out <フォルダ>
見せ方: 牌の絵（assets/tiles3d の表の絵）を、そのままの形で切りぬいて立体にして（kiri）、牌からぬけ出させる。暗い所に、金・朱・翡翠の光
場面の中の時刻は t＝u×場面の秒（rt.json の say と同じ秒）で書く"""
from kagaku3d import *
from PIL import Image, ImageDraw, ImageFont
from tori3d import tori as _tori      # 一索の鳥は、いつも本物の3Dの鳥
D = dict(op=4.782, pin=3.581, so=3.554, take=3.073, man=4.073, bai=4.208, eiyu=3.248, ichi=3.514, seifu=3.578, nazo=2.558, naka=3.433, hatsu=3.383, ryu=4.419, haku=3.447, shuyaku=2.80, ima=3.682)      # 場面の秒
KIN, SHU, HISUI, DOU, AO = "#FFC65A", "#FF4A2E", "#35E0A0", "#C97A42", "#6FC8FF"      # 金・朱・翡翠・銅・青
st = lambda t, a, b: smooth((t - a) / (b - a)); yama1 = lambda q: math.sin(math.pi * cl(q)); A3 = lambda P: np.asarray(P, float).reshape(-1, 3)
def nijimu(tsuyosa=.55, dai=.55, shiki=1.1):
    """光のにじみ（明るい所のまわりが、ふわっと光る）。1度だけ作る"""
    if sc.compositing_node_group: return
    n = bpy.data.node_groups.new("nijimu", "CompositorNodeTree"); n.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); r, g, o = n.nodes.new("CompositorNodeRLayers"), n.nodes.new("CompositorNodeGlare"), n.nodes.new("NodeGroupOutput"); g.inputs["Type"].default_value = "Bloom"
    for k, v in (("Threshold", shiki), ("Strength", tsuyosa), ("Size", dai), ("Smoothness", .3)): g.inputs[k].default_value = v
    n.links.new(r.outputs[0], g.inputs["Image"]); n.links.new(g.outputs[0], o.inputs[0]); sc.compositing_node_group = n; sc.render.use_compositing = True
nijimu(); sc.cycles.transparent_max_bounces = 32
# ---- 材質 ----
def hik(col, e=3.0, tag=""): m = mat(f"hik{col}{tag}", col, .5, e); m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = e; return m
def suk(col, e=1.0, a=.5, tag="", kata=None):
    """すける光（うしろが見える）。kata＝"tate"（下ほど濃い・まわりへ消える柱）・"maru"（まん中ほど濃い）"""
    n = f"suk{col}{tag}{kata}"; m = bpy.data.materials.get(n)
    if not m:
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o, x, t, em, v = (N.new("ShaderNode" + q) for q in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission", "Value")); v.name = "koi"; em.name = "em"; em.inputs[0].default_value = hx(col); L.new(t.outputs[0], x.inputs[1]); L.new(em.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); f = v.outputs[0]
        def mul(a, b): q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; L.new(a, q.inputs[0]); L.new(b, q.inputs[1]); return q.outputs[0]
        def powr(a, p): q = N.new("ShaderNodeMath"); q.operation = "POWER"; L.new(a, q.inputs[0]); q.inputs[1].default_value = p; return q.outputs[0]
        def inv(a): q = N.new("ShaderNodeMath"); q.operation = "SUBTRACT"; q.inputs[0].default_value = 1; q.use_clamp = True; L.new(a, q.inputs[1]); return q.outputs[0]
        if kata == "tate": g = N.new("ShaderNodeTexCoord"); s = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Generated"], s.inputs[0]); w = N.new("ShaderNodeLayerWeight"); w.inputs[0].default_value = .5; f = mul(mul(f, powr(inv(s.outputs[2]), 1.4)), powr(inv(w.outputs["Facing"]), 2.0))
        if kata == "maru": g = N.new("ShaderNodeTexCoord"); q = N.new("ShaderNodeVectorMath"); q.operation = "LENGTH"; L.new(g.outputs["Object"], q.inputs[0]); f = mul(f, powr(inv(q.outputs["Value"]), 2.2))
        L.new(f, x.inputs[0])
    m.node_tree.nodes["koi"].outputs[0].default_value = a; m.node_tree.nodes["em"].inputs[1].default_value = e; return m
def dou(e=.05, col=DOU, rough=.28): m = mat(f"dou{col}{rough}", col, rough, e, .92, .3); m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = e; return m
# ---- 形 ----
def amimesh(name, V, F, m, smooth_=False, col=None, keep=False):
    """numpy の点と面（4角・3角）から、網を作る（速い）"""
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32); me = bpy.data.meshes.new(name); n = F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, n, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(len(F), n, np.int32)); me.polygons.foreach_set("use_smooth", np.full(len(F), smooth_)); m and me.materials.append(m)
    if col is not None: a = me.color_attributes.new("iro", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.concatenate([col, np.ones((len(V), 1))], 1).astype(np.float32).ravel())
    me.update(calc_edges=True)
    if keep: X3._T[name] = me
    return me
def oku_(name, me, p=(0, 0, 0), k=1.0, rot=None): o = add(bpy.data.objects.new(name, me)); o.location = p; o.scale = (k,) * 3 if not hasattr(k, "__len__") else k; rot is not None and setattr(o, "rotation_euler", rot); return o
def muki(o, nrm, up=(0, 0, 1), roll=0.0):
    """o の +Z を nrm に、+Y を up に向ける"""
    z = V3(nrm).normalized(); y = V3(up) - z * V3(up).dot(z); y = V3((0, 1, 0)) - z * z.y if y.length < 1e-5 else y; y.normalize(); o.rotation_euler = (Matrix((y.cross(z), y, z)).transposed() @ Matrix.Rotation(roll, 3, "Z")).to_euler(); return o
def iso(name, X, Y, d, th, atsu, col=None):
    """濃さの絵 d の、th より濃い所だけを切りぬいた板（ふちはなめらか・厚み atsu。表は z=atsu）。名前で1度だけ作る"""
    if name in X3._T: return X3._T[name]
    h, w = d.shape; d = d.copy(); d[0], d[-1], d[:, 0], d[:, -1] = 0, 0, 0, 0; I = d > th; q = I[:-1, :-1].astype(int) + I[:-1, 1:] + I[1:, 1:] + I[1:, :-1]; N = np.arange(h * w).reshape(h, w); V = [(x, y) for x, y in zip(X.ravel(), Y.ravel())]; C = None if col is None else [tuple(c) for c in col.reshape(-1, 3)]; F = []; W = []; E = {}
    for r, c in zip(*np.nonzero(q == 4)): F.append((N[r, c], N[r, c + 1], N[r + 1, c + 1], N[r + 1, c]))
    D_ = d.ravel()
    def kiru(a, b):
        k = (a, b) if a < b else (b, a)
        if k not in E:
            s = (th - D_[k[0]]) / (D_[k[1]] - D_[k[0]]); E[k] = len(V); V.append(tuple(V[k[0]][j] + s * (V[k[1]][j] - V[k[0]][j]) for j in (0, 1)))
            if C is not None: C.append(C[k[0]] if D_[k[0]] > th else C[k[1]])
        return E[k]
    for r, c in zip(*np.nonzero((q > 0) & (q < 4))):
        P = (N[r, c], N[r, c + 1], N[r + 1, c + 1], N[r + 1, c]); L = []; X_ = []
        for a, b in zip(P, P[1:] + P[:1]):
            if D_[a] > th: L.append(a)
            if (D_[a] > th) != (D_[b] > th): e = kiru(a, b); L.append(e); X_.append((e, D_[a] > th))
        for j in range(1, len(L) - 1, 2): F.append((L[0], L[j], L[j + 1], L[min(j + 2, len(L) - 1)]))
        for j, (e, out) in enumerate(X_):
            if out: W.append((e, X_[(j + 1) % len(X_)][0]))
    V = np.array(V); n = len(V); used = np.unique(np.array([i for f in F for i in f])); mp = np.full(n, -1); mp[used] = np.arange(len(used)); m = len(used); T = [tuple(dict.fromkeys(int(mp[i]) for i in f)) for f in F]; W = [(int(mp[a]), int(mp[b])) for a, b in W]; V = V[used]; VV = [(x, y, atsu) for x, y in V] + [(x, y, 0) for x, y in V]
    me = bpy.data.meshes.new(name); me.from_pydata(VV, [], T + [tuple(i + m for i in reversed(f)) for f in T] + [(b, a, a + m, b + m) for a, b in W])
    if C is not None: cc = np.array(C)[used]; a = me.color_attributes.new("iro", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.concatenate([np.tile(cc, (2, 1)), np.ones((2 * m, 1))], 1).astype(np.float32).ravel())
    me.update(); X3._T[name] = me; return me
def boka(d, n=1):
    for _ in range(n): d = (4 * d + 2 * (np.roll(d, 1, 0) + np.roll(d, -1, 0) + np.roll(d, 1, 1) + np.roll(d, -1, 1)) + np.roll(np.roll(d, 1, 0), 1, 1) + np.roll(np.roll(d, 1, 0), -1, 1) + np.roll(np.roll(d, -1, 0), 1, 1) + np.roll(np.roll(d, -1, 0), -1, 1)) / 16
    return d
_OM = {}
def omo(c):
    """牌の表の絵（濃さと、にじみのない色）。1度だけ読む"""
    if c not in _OM:
        X, Y, d, col = omote(c, (420, 560)); w = (d ** 3)[..., None] + 1e-6; a, b = np.clip(col, 0, 1) ** 2.2 * w, w
        for _ in range(3): a, b = np.stack([boka(a[..., i]) for i in range(3)], -1), boka(b[..., 0])[..., None]
        _OM[c] = (X, Y, boka(d, 1), a / b)
    return _OM[c]
def emat(tag, e, kin=0.0, col=KIN):
    """切りぬいた絵の材質（絵の色のまま。e＝光る強さ・kin＝色が col へ変わる割合）"""
    n = "emat" + tag; m = bpy.data.materials.get(n)
    if not m:
        m = mat(n, "#FFFFFF", .35, 1, 0, .4); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; v = nt.nodes.new("ShaderNodeVertexColor"); v.layer_name = "iro"; x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.name = "mz"; nt.links.new(v.outputs[0], x.inputs[6]); nt.links.new(x.outputs[2], b.inputs["Base Color"]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    x = m.node_tree.nodes["mz"]; x.inputs[0].default_value = kin; x.inputs[7].default_value = hx(col); m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = e; return m
def kiri(c, p, nrm=(0, -1, 0), k=1.0, e=.6, waku=None, up=(0, 0, 1), roll=0.0, tag="", kin=0.0, col=KIN, atsu=.012, name=None, naka=False):
    """牌の絵だけを、立体に切りぬいた物。p＝牌の表の面のまん中。waku＝(x0, x1, y0, y1) 牌の幅と高さを1とした、切りぬく範囲。naka＝切りぬいた絵のまん中を p に置く"""
    X, Y, d, cl_ = omo(c); q = d
    if waku: q = d * ((X / TW >= waku[0]) & (X / TW <= waku[1]) & (Y / TL >= waku[2]) & (Y / TL <= waku[3]))
    ys, xs = np.nonzero(q > .4); C = ((X[0, xs.min()] + X[0, xs.max()]) / 2, (Y[ys.min(), 0] + Y[ys.max(), 0]) / 2) if naka else (0, 0); n = f"kiri_{c}_{waku}_{naka}_{atsu}"; me = iso(n, X - C[0], Y - C[1], q, .4, atsu, cl_); m = emat(tag or c, e, kin, col); o = oku_(name or "kiri_" + c + tag, me, p, k); len(me.materials) or me.materials.append(m); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; return muki(o, nrm, up, roll)
def moji(s, p, h, m, nrm=(0, -1, 0), atsu=.05, fude=True, up=(0, 0, 1), roll=0.0, name=None):
    """字の立体（筆の字）。h＝字の高さ"""
    n = f"moji_{s}_{fude}_{atsu}"
    if n not in X3._T: f = ImageFont.truetype(os.environ["CZ_FUDE" if fude else "CZ_FONT"], 360); b = f.getbbox(s); w_, h_ = b[2] - b[0] + 40, b[3] - b[1] + 40; im = Image.new("L", (w_, h_), 0); ImageDraw.Draw(im).text((20 - b[0], 20 - b[1]), s, fill=255, font=f); d = boka(np.asarray(im, float) / 255, 2)[::-1]; X, Y = np.meshgrid((np.arange(w_) - w_ / 2) / 360, (np.arange(h_) - h_ / 2) / 360); iso(n, X, Y, d, .5, atsu)
    me = X3._T[n]; o = oku_(name or "moji_" + s, me, p, h); len(me.materials) or me.materials.append(m); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; return muki(o, nrm, up, roll)
def mizohai(c, p, nrm=(0, -1, 0), k=1.0, up=(0, 0, 1), roll=0.0):
    """絵がぬけ出したあとの牌（みぞだけが残る）"""
    if c + "mz0" not in X3._T: o = mizo(c, 1.0, mat("mzsiro", "#EFE9DA", .3, coat=.3), .016, se=mat("mzki", "#E0A21E", .3, coat=.3), n=(330, 440)); og = next(q for q in bpy.data.objects if q.name.startswith("gawa")); [q.data.transform(Matrix.Translation((0, 0, -TT / 2))) for q in (o, og)]; X3._T[c + "mz0"], X3._T[c + "mz1"] = o.data, og.data; o.data.name, og.data.name = c + "mz0", c + "mz1"; [bpy.data.objects.remove(q, do_unlink=True) for q in (o, og)]
    return [muki(oku_(f"mizo{j}_{c}", X3._T[f"{c}mz{j}"], p, k), nrm, up, roll) for j in (0, 1)]
# ---- 銭（まるい銅の板・まん中に四角いあな） ----
def _zeni(n, prof):
    """prof＝[(あなのふち 0 〜 外のふち 1, 高さ), …]（表。裏は同じ形）"""
    a = np.arange(n) * TAU / n; c, s = np.cos(a), np.sin(a); sq = .23 / np.maximum(np.abs(c), np.abs(s)); L = [(t, z) for t, z in prof] + [(t, -z) for t, z in reversed(prof)]; V = [np.stack([c * (sq + (1 - sq) * t), s * (sq + (1 - sq) * t), np.full(n, z)], 1) for t, z in L]; i = np.arange(n); j = (i + 1) % n; F = [np.stack([i + r * n, i + r2 * n, j + r2 * n, j + r * n], 1) for r, r2 in [(r, (r + 1) % len(L)) for r in range(len(L))]]; return np.concatenate(V), np.concatenate(F)
Z_KOMA = _zeni(96, [(0, .055), (.02, .070), (.11, .070), (.14, .045), (.78, .045), (.82, .070), (.97, .070), (1, .050)]); Z_NAKA = _zeni(32, [(0, .06), (.14, .06), (.18, .035), (.78, .035), (.82, .06), (1, .055)]); Z_ARAI = _zeni(16, [(0, .06), (1, .06)])
ZJI = (("麻", 0, .60), ("雀", 0, -.60), ("寶", -.60, 0), ("通", .60, 0))      # 架空の銭の字（麻雀通寶）
def zeni(p, R=.5, nrm=(0, -1, 0), up=(0, 0, 1), roll=0.0, e=.05, name="zeni", ji=True, col=DOU):
    """1枚の銭（近くで見る用。字つき）"""
    if "zeni0" not in X3._T: amimesh("zeni0", *Z_KOMA, None, keep=True)
    me = X3._T["zeni0"]; m = dou(e, col); len(me.materials) or me.materials.append(m); o = oku_(name, me, p, R); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; muki(o, nrm, up, roll)
    if ji:
        for s, x, y in ZJI: q = moji(s, (x, y, .040), .36, dou(e + .10, "#EBA768", .3), (0, 0, 1), .05, up=(0, 1, 0), name=f"{name}_{s}"); q.parent = o
    return o
def mesh_ids(name, P, I, V, F, m, N, sm_=False):
    """集まりの網。先頭に、粒の中心の点（描かれない）と番号を入れる（動きの検査 atena が、粒を1つずつ追える）"""
    I = np.asarray(I, int); j = np.nonzero(I % (N // 1000 + 1) == 0)[0]; o = oku_(name, amimesh(name, np.concatenate([P[j], V]), F + len(j), m, sm_)); o["ids"] = [int(i) * 3000 for i in I[j]] or [0]; o.instance_type = "VERTS"; return o
def zenis(P, Rm, R, m, name="zenis", ZT=Z_NAKA, atsu=1.0, ids=None, kazu=0):
    """たくさんの銭を、1つの網にする。Rm＝向き（N×3×3。z＝銭の表の向き）"""
    P = A3(P); N = len(P); V, F = ZT; R = np.broadcast_to(np.asarray(R, float), (N,)); W = V * (1, 1, atsu); Q = np.einsum("nij,vj->nvi", np.broadcast_to(Rm, (N, 3, 3)), W) * R[:, None, None] + P[:, None]; G = (F[None] + (np.arange(N) * len(V))[:, None, None]).reshape(-1, 4); k = np.nonzero(R > .002)[0]; k = k if len(k) else np.array([0]); return mesh_ids(name, P[k], k if ids is None else np.asarray(ids)[k], Q.reshape(-1, 3), G, m, kazu or N)
def mawasu(ax, a):
    """軸 ax（N×3）のまわりに a（N）回す行列（N×3×3）"""
    ax = A3(ax); ax = ax / np.linalg.norm(ax, axis=1, keepdims=True); a = np.broadcast_to(np.asarray(a, float), (len(ax),)); K_ = np.zeros((len(ax), 3, 3)); x, y, z = ax.T; K_[:, 0, 1], K_[:, 0, 2], K_[:, 1, 0], K_[:, 1, 2], K_[:, 2, 0], K_[:, 2, 1] = -z, y, z, -x, -y, x; return np.eye(3) + np.sin(a)[:, None, None] * K_ + (1 - np.cos(a))[:, None, None] * (K_ @ K_)
_g = (1 + 5 ** .5) / 2; IV_ = np.array([(-1, _g, 0), (1, _g, 0), (-1, -_g, 0), (1, -_g, 0), (0, -1, _g), (0, 1, _g), (0, -1, -_g), (0, 1, -_g), (_g, 0, -1), (_g, 0, 1), (-_g, 0, -1), (-_g, 0, 1)]) / math.hypot(1, _g); IF_ = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
def tsubus(P, S, m, name="tsubus", ids=None):
    """たくさんの粒（粒ごとに大きさ S。0 で消える）"""
    P = A3(P); S = np.broadcast_to(np.asarray(S, float), (len(P),)); N = len(P); k = np.nonzero(S > 5e-4)[0]; P, S = P[k], S[k]
    if not len(P): return None
    return mesh_ids(name, P, k if ids is None else np.asarray(ids)[k], (P[:, None] + IV_[None] * S[:, None, None]).reshape(-1, 3), (IF_[None] + (np.arange(len(P)) * 12)[:, None, None]).reshape(-1, 3), m, N, True)
def rng(seed): return np.random.RandomState(seed)
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def hokori(t, box_, n=160, seed=1, col=KIN, r=(.006, .018), e=5.0, v=(.0, .0, .12), name="hokori"):
    """ただよう光の粒（ふわふわ動いて、ゆっくりまたたく）"""
    q = rng(seed); B = np.array(box_, float); P = B[:, 0] + q.rand(n, 3) * (B[:, 1] - B[:, 0]); a = q.rand(n, 4) * TAU; s = r[0] + (r[1] - r[0]) * q.rand(n) ** 3; P = P + np.outer(np.full(n, t), v) * (.4 + a[:, 3:] / TAU) + .10 * np.stack([np.sin(t * 1.1 + a[:, 0]), np.sin(t * .9 + a[:, 1]), np.sin(t * 1.3 + a[:, 2])], 1); return tsubus(P, s * (.65 + .35 * np.sin(t * 3.1 + a[:, 3])), hik(col, e, name), name)
def obi(F, t0, t1, now, n=500, seed=2, col=KIN, chi=.10, life=.9, r=.016, e=6.0, name="obi", ochi=.12):
    """道 F(秒) を通った物の、あとに残る光の粒"""
    q = rng(seed); b = np.sort(t0 + (t1 - t0) * q.rand(n)); d = q.randn(n, 3); s = .35 + .65 * q.rand(n); a = now - b; P = A3([F(x) for x in b]) + d * chi * (.25 + np.clip(a, 0, 9)[:, None]) - np.outer(np.clip(a, 0, 9) ** 2, (0, 0, ochi)); return tsubus(P, np.where(a > 0, r * s * np.clip(a / .06, 0, 1) * np.clip(1 - a / (life * (.5 + s)), 0, 1), 0), hik(col, e, name), name)
def hashira(p, r, h, col=KIN, a=.8, e=2.2, name="hashira", nrm=(0, 0, 1)):
    """光の柱（下が濃く、上へ消える。a＝0 で消える）"""
    if a < .004 or r < .004: return
    n = 48; V = [(math.cos(TAU * i / n) * w, math.sin(TAU * i / n) * w, z) for z, w in ((0, 1), (1, 1.12)) for i in range(n)]; F = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    for j, (w, b) in enumerate(((1, .55), (.55, .8))): muki(oku_(f"{name}{j}", amimesh(f"{name}{j}", V, F, suk(col, e, a * b, name + str(j), "tate"), True), p, (r * w, r * w, h)), nrm, (0, 1, 0))
def kasa(p, r, col=KIN, a=.5, e=1.5, name="kasa", nrm=(0, -1, 0)):
    """まるい、ぼんやりした光（うしろの明かり）"""
    if a < .004 or r < .004: return
    n = 48; V = [(0, 0, 0)] + [(math.cos(TAU * i / n), math.sin(TAU * i / n), 0) for i in range(n)]; return muki(oku_(name, amimesh(name, V, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], suk(col, e, a, name, "maru")), p, r), nrm)
def himo(P, r, m, name="himo", rad=None):
    """なめらかな線（太さを点ごとに変えられる）"""
    o = sen(P, r, m); o.name = name; rad is not None and [setattr(q, "radius", max(1e-4, float(x))) for q, x in zip(o.data.splines[0].points, rad)]; return o
def hosoku(n, a=.15, b=.35): return [min(1, (i + .3) / (n * a)) ** .7 * min(1, (n - i - .7) / (n * b)) ** .8 for i in range(n)]      # 両はしが細い
def happa_mesh(n=10): return [(math.sin(math.pi * (i / n) ** .8) ** .8 * .5, i / n) for i in range(n + 1)]
def tsubasa(e, t, R, m, k=1.0, hz=3.2, name="tsubasa"):
    """銭の羽（光の羽根が6枚ずつ。e＝銭）。k＝0〜1 で生える"""
    if k < .02: return
    for s in (-1, 1):
        V, F = [], []
        for j in range(6):
            a = math.radians(78 - 21 * j); L = (1.25 - .13 * j) * k; dx, dy = math.cos(a), math.sin(a); b = len(V)
            for w, y in happa_mesh(12): c = (.10 * dx + dx * y * L - .22 * y * y * dy * 0, .06 + dy * y * L - .30 * y * y * L, .10 * y * y); V += [(c[0] - dy * w * .17 * L, c[1] + dx * w * .17 * L, c[2] + .01 * j), (c[0] + dy * w * .17 * L, c[1] - dx * w * .17 * L, c[2] + .01 * j)]
            F += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(12)]
        V = [(s * x, y, z) for x, y, z in V]; o = oku_(f"{name}{s}", amimesh(f"{name}{s}", V, F, m, True), (s * .90, .15, -.02)); o.rotation_euler = (0, -s * (.15 + .55 * math.sin(TAU * hz * t)), 0); o.parent = e
HM = lambda: suk("#FFE3A0", 2.2, .72, "hane")
def yami(top="#04060F", bot="#101A33", k=.6): sora(top, bot, k, False)
def akari_(C=(0, 0, 0), k=1.0, a="#FFD9A0", b="#7FA8FF", c="#FFB060"): C = V3(C); light(C + V3((-3.2, -4.2, 3.6)), C, 330 * k, a, 2.2); light(C + V3((3.6, -3.2, .8)), C, 130 * k, b, 2.0); light(C + V3((.8, 3.8, 3.4)), C, 260 * k, c, 1.6)
def yuka(col="#0B1222", z=0.0, sora_="#101A33", k=.6, r0=3.0, r1=11.0, rough=.78):
    """床（遠くは、空の下の色へとけこむ。床のはしの線が出ない）"""
    n = f"yk{col}{sora_}{r0}{k}"; m = bpy.data.materials.get(n)
    if not m:
        m = mat(n, col, rough); nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]; out = next(q for q in N if q.type == "OUTPUT_MATERIAL"); g = N.new("ShaderNodeNewGeometry"); v = N.new("ShaderNodeVectorMath"); v.operation = "LENGTH"; L.new(g.outputs["Position"], v.inputs[0]); q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs[1].default_value, q.inputs[2].default_value = r0, r1; L.new(v.outputs["Value"], q.inputs[0]); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = hx(sora_); e.inputs[1].default_value = k; x = N.new("ShaderNodeMixShader"); L.new(q.outputs[0], x.inputs[0]); L.new(b.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], out.inputs[0])
    return oku_("yuka", amimesh("yuka", [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], m), (0, 0, z))
def wa_(p, r, col, a, name, nrm=(0, 0, 1), tube=.012, e=4): 
    if a > .02: o = fuchi((0, 0, 0), r, hik(col, e, "wa"), tube * a, 90); o.name = name; o.location = p; muki(o, nrm)
# ---- 場面 ----
def s_op(u=.55):
    """手牌の一筒の丸が、ぬけ出して、くるっと回ると、銅の銭。光の羽が生えて、飛び立つ"""
    t = u * D["op"]; yami("#03050D", "#16264E", .55); yuka("#0C1530", -1.25, "#16264E", .55); q = st(t, .04, 1.05); f = st(t, 2.05, 3.3); K = 3.7; C = V3((0, 0, -1.25 + TL * K / 2)); n = V3((-.10 + .12 * math.sin(t * .8), -1, .04)).normalized(); top = C + n * (TT / 2 * K - .035)
    for c, x, y, k, r in (("m1", -.98, .55, 2.3, .30), ("s5", .98, .55, 2.3, -.30), ("z7", -.52, 1.5, 2.3, .16), ("z6", .52, 1.5, 2.3, -.16)): face(c, (x, y, -1.25 + TL * k / 2), (r, -1, 0), k=k)
    mizohai("p1", C, n, K); a = TAU * 2 * st(t, 1.05, 2.05); F = lambda x: top + V3((0, -.75, 1.30)) * st(x, .60, 1.45) + V3((0, 0, .06 * math.sin(x * 4))) * st(x, .6, 1.45) + V3((.10, -.25, .16 + .05 * math.sin(x * 9))) * st(x, 2.05, 3.3); p = F(t); d = (n * (1 - q) + V3((-.16, -1, .06)) * q).normalized(); d = Matrix.Rotation(a, 3, "Z") @ d; R = lerp(.080 * K, .52, q)
    if a < math.pi / 2: kiri("p1", p, d, R / .080, .25 + 1.3 * yama1((t - .1) / .9) + .3 * q, tag="op", atsu=.018, name="maru")
    else: e = zeni(p, R, d, e=.16 + .35 * yama1((t - 1.3) / .7), roll=.12 * math.sin(t * 5) * f); tsubasa(e, t, R, HM(), st(t, 1.80, 2.35))
    for i in range(7):      # 「正体は、全部で、7つ」: 裏向きの7枚が、つぎつぎ立つ
        w = st(t, 2.55 + .13 * i, 2.85 + .13 * i); an = (i - 3) * .36
        if w > .01: o = face("z5", (1.62 * math.sin(an), 1.35 - .1 * abs(i - 3), 1.62 + .30 * math.cos(an) - .5 * (1 - w) + .03 * math.sin(t * 2.6 + i)), (.25 * math.sin(an), 1, 0), k=1.32 * w * (1 + .3 * math.sin(math.pi * w))); o.name = f"nana{i}"
    kasa(C + V3((0, -.42, 0)), .55, KIN, .7 * yama1((t - .40) / 1.6), 3, "ana"); kasa(p + V3((0, 1.2, 0)), 1.5, "#FF9A4A", .55 * q, .9, "ushiro"); obi(F, .1, 1.7, t, 600, chi=.14, life=.7); hokori(t, ((-1.6, 1.6), (-1.0, 3), (-1.1, 2.6)), 200, 3); akari_((0, 0, .2), 1.0); z_ = smooth(t / 1.5); cam((lerp(-.75, .22, z_), lerp(-4.9, -6.4, z_), lerp(.35, .75, z_)), (0, 0, lerp(-.45, -.02, z_)), lerp(80, 74, z_), 4)
def waku9(i): x, y = i % 3 - 1, 1 - i // 3; return (x * .30 - .150, x * .30 + .150, y * .30 - .150, y * .30 + .150)
def nakami(c, w):
    """切りぬく範囲の絵の、まん中の場所と半分の高さ（牌の大きさ1の時）"""
    X, Y, d, _ = omo(c); q = d * ((X / TW >= w[0]) & (X / TW <= w[1]) & (Y / TL >= w[2]) & (Y / TL <= w[3])); ys, xs = np.nonzero(q > .4); return (X[0, xs.min()] + X[0, xs.max()]) / 2, (Y[ys.min(), 0] + Y[ys.max(), 0]) / 2, (Y[ys.max(), 0] - Y[ys.min(), 0]) / 2
def s_pin(u=.8):
    """九筒の9つの丸が、1つずつぬけ出して、銭になって回る。まん中の1枚が大きくなって、四角いあなから光がさす"""
    t = u * D["pin"]; yami("#02040C", "#0E2A4A", .6); K = 4.6; b = st(t, 1.15, 1.9); C = V3((0, 1.6 * b, 0)); n = V3((0, -1, 0)); mizohai("p9", C, n, K); S = V3((0, -.9, .05)); w = st(t, 1.88, 2.4)
    for i in range(9):
        cx, cy, r = nakami("p9", waku9(i)); t0 = .10 + .075 * i; g = st(t, t0, t0 + .75); a = math.pi * 1.0 * g; j = i if i < 4 else i - 1; th = TAU * j / 8 + .55 * t + .4; p0 = V3((cx * K, -(TT / 2 * K) + .03, cy * K)); mid = i == 4
        p1 = S + V3((0, -.2, 0)) if mid else S + V3((1.16 * math.cos(th), .5 + .5 * math.sin(th * 1.0), 1.36 * math.sin(th))); h = st(t, 1.0, 1.9) if mid else st(t, t0 + .15, t0 + 1.5); p = p0.lerp(p1, h) + V3((0, -.45 * yama1(g), 0)) * (1 - h); dr = Matrix.Rotation(a + (0 if mid else .7 * math.sin(t * 1.4 + i)) * h, 3, "Z") @ n; R = lerp(r * K, .80 if mid else .235, h)
        if a < math.pi / 2: kiri("p9", p, dr, K, .3 + 1.2 * yama1(g * 2), waku=waku9(i), naka=True, tag=f"pin{i}", name=f"maru{i}")
        else: zeni(p, R, Matrix.Rotation(math.pi, 3, "Z") @ dr if not mid else Matrix.Rotation(math.pi + .35 * math.sin(t * 1.1 - 2.0), 3, "Z") @ dr, e=.06 + .25 * yama1((g - .4) / .6), name=f"zeni{i}", ji=mid)
    c = S + V3((0, -.2, 0)); kasa(c + V3((0, .5, 0)), 1.5, "#FF9A4A", .55 * b, 1.0, "ushiro"); kasa(c + V3((0, .12, 0)), .42, "#FFE2A0", w, 9, "ana")
    if w > .01: hashira(c + V3((0, .05, 0)), .17, 4.2, "#FFDFA0", .75 * w, 2.4, "sasu", V3((-.20, -1, -.24)))
    for j in range(3):      # 四角い光のわくが、あなから広がる
        z = cl((t - 2.49 - .22 * j) / .75); a_ = .8 * (1 - z) ** .7 * (z > 0)
        if a_ > .02: h_ = .19 + .50 * z; himo([(c.x + x * h_, c.y - .38, c.z + y * h_) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1), (0, -1))], .016 * a_, hik("#FFE3A0", 5, "waku"), f"waku{j}")
    hokori(t, ((-1.7, 1.7), (-1.6, 3), (-2.2, 2.4)), 220, 5); akari_(S, 1.0, "#FFD9A0", "#5C9CFF"); cam((lerp(.35, -.25, u), -6.6, .35), (0, 0, -.10), lerp(92, 70, st(t, .15, 1.5)), 5)
def taba_z(i): return -1.16 + .0220 * i + .055 * (i // 25)      # 100枚の束の、i 枚目の高さ（25枚ごとに、ふし）
def taba(p, k=1.0, name="taba", e=.05, n=100, col=DOU, kata=Z_NAKA):
    """100枚の銭の束（高さ約 2.4k・赤いひも。4つの、ふし）"""
    P = A3([(0, 0, taba_z(i)) for i in range(n)]) * k + np.array(p, float); zenis(P, mawasu(np.tile((0, 0, 1.0), (n, 1)), np.arange(n) * .37), .30 * k, dou(e, col), name, kata, .60)
def s_so(u=.6):
    """赤いひもが立ち上がり、回っている銭が、つぎつぎと通っていく。100枚で、索子の絵と同じ形"""
    t = u * D["so"]; yami("#020806", "#0C3A33", .6); g = st(t, .02, .80); w = st(t, 2.15, 2.75); X0 = -.60 * w; red = mat("himo", "#E0342A", .5, .35, sss=.1); L = 3.25 * g; q = rng(4); n = 100
    P = [(X0 + .34 * (1 - g * .96) * math.sin(5 * z + 5 * t) * (z + 1.6) / 2, .20 * (1 - g) * math.cos(4 * z + 4 * t), z) for z in np.linspace(-1.62, -1.62 + max(.05, L), 60)]; himo(P, .030, red); tama(P[-1], .055, red).name = "saki"; tama((X0, 0, -1.28), .10, red, (1, 1, .8)).name = "tome"
    a, r, h = q.rand(n) * TAU, .80 + .55 * q.rand(n), q.uniform(-1.0, 1.9, n); ta = .80 + 1.45 * np.arange(n) / n; z = sm((t - ta + .55) / .35); s = sm((t - ta - .10) / .30); th = a + t * 1.5; A = np.stack([X0 + r * np.cos(th), .5 + r * .8 * np.sin(th), h], 1); T_ = np.tile((X0, 0, 1.72), (n, 1)); B = np.stack([np.full(n, X0), np.zeros(n), [taba_z(i) for i in range(n)]], 1); Q = A * (1 - z[:, None]) + T_ * z[:, None]; Q = Q * (1 - s[:, None]) + B * s[:, None]; ax = q.randn(n, 3); ax[:, 2] *= .2; R = mawasu(ax, (1.3 + t * 2.0 * q.rand(n)) * (1 - z)); zenis(Q, R, .42 * (.60 + .40 * z) * sm((t + .15) / .3 - .5 * q.rand(n) + .2), dou(.05 + .10 * w), "zenis", Z_NAKA, .60)
    if w > .01:
        for j in range(5): y = taba_z(25 * j) - .037 if j < 4 else taba_z(99) + .04; o = fuchi((X0, 0, y), .24, red, .055 * w, 40); o.name = f"fushi{j}"
        c = (-.25, .25, .02, .5); _, _, hh = nakami("s2", c); k = 1.22 / hh; o = kiri("s2", (.60, 0, .02), (-.10, -1, 0), k * lerp(.6, 1, w), .5 + 1.6 * yama1((t - 2.2) / .9), waku=c, naka=True, tag="so", atsu=.010); kasa((.60, .6, 0), 1.3 * w, HISUI, .55 * w, 1.0, "midori")
        for j in range(4): y = taba_z(25 * j + 12); z_ = st(t, 2.45 + .06 * j, 2.85 + .06 * j); z_ > .02 and himo([(X0 + .44 + (.36) * z_ * i / 12, -.10, y) for i in range(13)], .009, hik(KIN, 5), f"tsunagu{j}", hosoku(13))
    kasa((X0, 1.4, .3), 1.7, "#FF9A4A", .40, .8, "ushiro"); hokori(t, ((-1.7, 1.7), (-1.0, 3), (-2.0, 2.4)), 200, 6, "#9CF0C8"); akari_((0, 0, .2), 1.15, "#FFE0B0", "#5CE0B0"); cam((lerp(.5, 0, u), -6.6, 1.65), (0, 0, .08), 68, 5)
def s_take(u=.5):
    """月夜の竹林 → 竹の皮が、下から光になって消えると、全部、銭の重なり"""
    t = u * D["take"]; yami("#020A0C", "#1A5A50", .7); yuka("#0B2A22", -1.6, "#1A5A50", .7); q = rng(11); z0 = lambda i, y: lerp(-1.7, 5.0, st(t, .85 + .10 * min(y, 4) / 4, 2.0)); take = mat("aotake", "#2F9A5A", .35, .06, coat=.3); fu = mat("aofushi", "#9FE0A8", .4, .2); ha = mat("sasa", "#3FB86A", .5, .15, sss=.2)
    S = [(0, 0, .25)] + [(x + q.uniform(-.12, .12), y + q.uniform(-.25, .25), q.uniform(.15, .22)) for x, y in ((-1.0, .9), (.95, .7), (-.45, 2.0), (.55, 2.4), (-1.6, 2.6), (1.7, 2.7), (-.95, 3.6), (1.1, 4.2), (0, 4.6), (-2.2, 4.6), (2.3, 5.0), (-1.5, 6.2), (1.6, 6.4), (.4, 6.8), (-.6, 7.4), (-2.9, 7.0), (3.0, 7.4))]; P, R, I = [], [], []; dz = .052; NJ = 18; w = st(t, 1.45, 2.1)
    for i, (x, y, r) in enumerate(S):
        zc = z0(i, y); n = 120
        for j in range(n):
            z = -1.6 + j * dz + .5 * dz
            if z > zc + .06: break
            y_ = 0 if i else 0; P.append((x + (.028 * math.sin(j * .9 + t * 3.2) * w if i == 0 else .010 * math.sin(j * 2.1 + i)), y, z)); I.append(i * 200 + j); R.append(r * (1.10 if j % NJ in (0, NJ - 1) else .94) * (.35 + .65 * st(zc + .06 - z, 0, .22)))
        if zc < 4.6:
            bou((x, y, max(-1.6, zc)), (x, y, 4.7), r * .93, take).name = f"take{i}"
            for j in range(0, 120, NJ):
                z = -1.6 + j * dz
                if z > zc: o = fuchi((x, y, z), r * .97, fu, .016, 40); o.name = f"tfushi{i}_{j}"
        if -1.6 < zc < 4: o = fuchi((x, y, zc), r * 1.05, hik("#B8FFD8", 6, "kire"), .016, 40); o.name = f"kire{i}"
    zenis(P, mawasu(np.tile((0, 0, 1.0), (len(P), 1)), np.array(I) * .4), np.array(R), dou(.06), "zenis", _zeni(24, [(0, .06), (.80, .06), (.86, .085), (.97, .085), (1, .06)]), 1.05, I, 3400) if P else None
    V, F = [], []
    for k in range(260):      # 笹の葉。皮が消えると、ちぢんで消える
        i = q.randint(0, len(S)); x, y, r = S[i]; a, z, L, p_ = q.rand() * TAU, q.uniform(.4, 4.0), q.uniform(.28, .5), q.rand() * 6; s = 1 - st(t, .85 + (z + 1.7) * .16, 1.05 + (z + 1.7) * .16)
        if s < .02: continue
        d = V3((math.cos(a), math.sin(a), -.35 + .12 * math.sin(t * 2 + p_))); c = V3((x, y, z)) + V3((math.cos(a), math.sin(a), 0)) * r; sd = d.cross(V3((0, 0, 1))).normalized() * .045 * s; b = len(V); V += [c, c + d * L * .4 * s + sd, c + d * L * s, c + d * L * .4 * s - sd]; F.append((b, b + 1, b + 2, b + 3))
    F and oku_("sasa", amimesh("sasa", V, F, ha)); kasa((.75, 11, 4.2), 2.0, "#E6FFE0", 1.0, 3.0, "tsuki"); ob = q.rand(700, 4); i_ = (ob[:, 0] * len(S)).astype(int); Sx = A3(S)[i_]; born = .85 + ob[:, 1] * 1.1; zz = np.array([lerp(-1.7, 5.0, st(b, .85 + .10 * min(y, 4) / 4, 2.0)) for b, y in zip(born, Sx[:, 1])]); ag = t - born; th = ob[:, 2] * TAU; rr = Sx[:, 2] * 1.1 + .5 * np.clip(ag, 0, 2); tsubus(np.stack([Sx[:, 0] + rr * np.cos(th), Sx[:, 1] + rr * np.sin(th), zz + .25 * ag], 1), np.where(ag > 0, .017 * np.clip(ag / .05, 0, 1) * np.clip(1 - ag / .7, 0, 1), 0), hik("#9CFFC8", 5, "kona"), "kona")
    hokori(t, ((-2, 2), (-2, 5), (-1.4, 3)), 160, 7, "#C8FFB0"); light((-3, -4.5, 3), (0, 0, .3), 330 + 260 * w, "#FFE6C0", 2); light((3.2, -2, 1), (0, 1, .2), 150, "#7FFFD0", 2); light((1, 9, 6), (0, 2, 0), 700, "#B0FFE0", 3); y = lerp(-6.8, -3.9, st(t, .75, 2.5)); cam((lerp(-.5, .55, u), y, lerp(.35, .55, u)), (0, 0, lerp(.30, .05, st(t, .75, 2.5))), 58, 4)
_MY = {}
def man_():
    if not _MY:
        q = rng(21); n = 10000; b = np.arange(n) // 100; j = np.arange(n) % 100; P0 = np.stack([((b % 10) - 4.5) * .27, ((b // 10) - 4.5) * .27 + .3, .15 + j * .0135], 1); r = q.rand(n) ** .5; a = q.rand(n) * TAU; h = 1.02 * np.clip(1 - r, 0, 1) ** 1.05 * (1 + .12 * np.sin(3 * a + 1)); P1 = np.stack([1.50 * r * np.cos(a), .3 + 1.35 * r * np.sin(a), -1.30 + h * (1 - .30 * q.rand(n) ** 2) + .03], 1); ax = q.randn(n, 3); ax[:, 2] *= .15; _MY.update(P0=P0, P1=P1, ax=ax, th=q.randn(n) * .42 + .1, t0=1.42 + .55 * q.rand(n) * (.4 + .6 * (1 - j / 100)), du=.42 + .30 * q.rand(n), v=q.uniform(.1, .7, n))
    return _MY
def s_man(u=.7):
    """100本の束が下りてきてそろう → いっせいにほどけて、本当に1万枚の銭の山 → 中から、赤い萬の字"""
    t = u * D["man"]; yami("#0A0306", "#4A1418", .6); yuka("#2A0D10", -1.32, "#4A1418", .6); M = man_(); b = np.arange(10000) // 100; ari = sm((t - .02 - .007 * ((b * 37) % 100)) / .55); dz = 2.2 * (1 - ari); s = np.clip((t - M["t0"]) / M["du"], 0, 1); P = M["P0"] * (1 - s[:, None]) + M["P1"] * s[:, None]; P[:, 2] = M["P0"][:, 2] + dz + (M["P1"][:, 2] - M["P0"][:, 2]) * s ** 2 + M["v"] * s * (1 - s) * 1.6; g = st(t, 2.40, 3.05)
    zenis(P, mawasu(M["ax"], (M["th"] + TAU * np.sign(M["th"])) * sm(s)), .105, dou(.05 + .12 * yama1((t - 1.6) / 1.0)), "zenis", _zeni(12, [(0, .07), (1, .07)]), .9)
    if t < 1.9:      # 束の、赤いひもの頭
        for i in range(100): x, y = ((i % 10) - 4.5) * .27, ((i // 10) - 4.5) * .27 + .3; k = 1 - st(t, 1.30, 1.50); k > .03 and setattr(tama((x, y, .15 + 1.40 + 2.2 * (1 - st(t, .02 + .007 * ((i * 37) % 100), .57 + .007 * ((i * 37) % 100)))), .045 * k, mat("himo", "#E0342A", .5, .35, sss=.1)), "name", f"atama{i}")
    if g > .01: c = (-.5, .5, -.5, .13); z = lerp(-1.2, .80, g); kiri("m1", (0, -.15, z), (.25 * math.sin(t * 1.3 - 4), -1, 0), 10.5 * lerp(.5, 1, g), .10 + .35 * yama1((t - 2.5) / 1.2), kin=.85, col="#B80C06", waku=c, naka=True, tag="man", atsu=.016); hashira((0, .35, -1.0), .75 * g, 4.6, "#FF7A3A", .75 * g, 1.8, "hashira"); kasa((0, .9, .7), 1.8, "#FF8A3A", .7 * g, 1.3, "ushiro"); point((0, -.9, .2), 40 * g, "#FF7A40", .3)
    q = rng(5); n = 500; a = q.rand(n) * TAU; r = q.rand(n) ** .5 * 1.4; tb = 1.9 + 2.0 * q.rand(n); ag = t - tb; tsubus(np.stack([r * np.cos(a) * (1 + .3 * ag), .3 + r * np.sin(a), -.9 + 1.7 * ag + .3 * q.rand(n)], 1), np.where(ag > 0, .018 * np.clip(ag / .1, 0, 1) * np.clip(1 - ag / 1.2, 0, 1), 0), hik(KIN, 6, "noboru"), "noboru")
    hokori(t, ((-1.8, 1.8), (-1.5, 3), (-1.2, 2.6)), 150, 8, "#FFB070"); akari_((0, .2, -.2), 1.4, "#FFD9A0", "#FF8A6A", "#FFC070"); cam((lerp(-.6, .4, u), -6.9, lerp(2.7, 1.7, st(t, 1.2, 2.6))), (0, .1, lerp(.30, -.20, st(t, 1.2, 2.6))), 65, 7)
def s_bai(u=.95):
    """金の階段: 銭1枚 → 100枚の束 → 1万枚の山。カメラが引くたびに、大きくなる"""
    t = u * D["bai"]; yami("#04040E", "#2A2350", .6); yuka("#141230", -1.65, "#2A2350", .6); ishi, fu = mat("ishi", "#2B2A55", .6), hik(KIN, 2.2, "kaidan"); T3 = (.05, .62, 1.18); X_ = (-.98, 0, .98); H_ = (-1.00, -.62, -.24); on = [st(t, a, a + .45) for a in T3]
    for i, (x, h) in enumerate(zip(X_, H_)): box((x, 0, (h - 1.65) / 2), (.92, .95, h + 1.65), ishi, bev=.02).name = f"dan{i}"; box((x, -.48, h - .02), (.92, .02, .022), fu, bev=0).name = f"fuchi{i}"; o = ji_(("1", "100", "10,000")[i], (x, -.505, h - .24), .30, KIN, 1.0 + 3.0 * on[i]); o.name = f"kazu{i}"
    zeni((X_[0], -.02, H_[0] + .30 + .05 * math.sin(t * 3)), .28, Matrix.Rotation(t * 1.6, 3, "Z") @ V3((0, -1, 0)), e=.12); taba((0, 0, H_[1] + 1.23 * .42 * on[1] - .02), .42 * max(.05, on[1]), "taba", .08, kata=Z_ARAI)
    q = rng(8); n = 2600; r = q.rand(n) ** .5; a = q.rand(n) * TAU; h = .62 * (1 - r) ** 1.0; k = np.clip((t - 1.05 - .55 * q.rand(n)) / .40, 0, 1) ** .6; P = np.stack([X_[2] + .43 * r * np.cos(a), .43 * r * np.sin(a), H_[2] + .02 + h * (1 - .3 * q.rand(n) ** 2) + .95 * (1 - k)], 1); ax = q.randn(n, 3); ax[:, 2] *= .15; zenis(P, mawasu(ax, q.randn(n) * .45 + (1 - k) * 5), .048 * np.clip(k * 3, 0, 1), dou(.10, "#E0A040"), "yama", _zeni(10, [(0, .08), (1, .08)]), 1)
    ALL = st(t, 2.05, 2.5); fl = [on[i] * (.25 + .6 * yama1((t - T3[i]) / .8) + .25 * ALL) for i in range(3)]; zz = [(H_[0] + 1.12), (H_[1] + 1.62), (H_[2] + 1.36)]; W2 = (-.25, .25, .02, .5)
    for i, (c, wk, kk) in enumerate((("p1", None, 3.1), ("s2", W2, 4.6), ("m1", (-.5, .5, -.5, .13), 4.2))): k = kk * on[i] * (1 + .06 * ALL * math.sin(t * 7 - i)); k > .05 and (kiri(c, (X_[i], -.1, zz[i] + .03 * math.sin(t * 2.4 + i)), (.12 * math.sin(t * 1.5 + i), -1, 0), k, fl[i], waku=wk, naka=True, tag=f"bai{i}", kin=.85 * (i == 2), col="#C00E08"), kasa((X_[i], .5, zz[i]), .62 * on[i], (("#5C8CFF", HISUI, "#FF6A3A")[i]), .5 * on[i], 1.0, f"kasa{i}"))
    G = lambda x: V3((lerp(-.98, .98, cl((x - .3) / 1.6)), -.7, lerp(-.5, .55, cl((x - .3) / 1.6)) + .28 * abs(math.sin(math.pi * cl((x - .3) / 1.6) * 2)))); obi(G, .3, 1.9, t, 500, chi=.10, life=1.0, name="michi"); hokori(t, ((-1.8, 1.8), (-1.3, 3), (-1.5, 2.4)), 200, 9); akari_((0, 0, 0), 1.25)
    p1, p2 = st(t, .45, 1.15), st(t, 1.5, 2.4); y = lerp(lerp(-3.9, -4.9, p1), -7.0, p2); cam((lerp(-.9, .15, p1), y, lerp(.35, .55, p2)), (lerp(lerp(-.80, .32, st(t, .45, 1.35)), 0, p2), 0, lerp(lerp(-.85, -.20, st(t, .45, 1.35)), -.38, p2)), 66, 6)
def ji_(tx, p, size, col=KIN, e=2.0): return moji(tx, V3(p), size, hik(col, e, "ji" + tx), (0, -1, 0), .03, False)
def kapuseru(name, L, n=(300, 420), th=.5, futo=0.0, atsu=.03):
    """丸い棒（x0, y0, x1, y1, 太さ0, 太さ1）を合わせた、影絵の形。futo＝ふちを太らせる"""
    X, Y = np.meshgrid(np.linspace(-.75, .75, n[0]), np.linspace(-.15, 1.35, n[1])); d = np.full(X.shape, 9.0)
    for x0, y0, x1, y1, r0, r1 in L: v = np.array([x1 - x0, y1 - y0]); s = np.clip(((X - x0) * v[0] + (Y - y0) * v[1]) / max(1e-9, v @ v), 0, 1); d = np.minimum(d, np.hypot(X - x0 - s * v[0], Y - y0 - s * v[1]) - (r0 + (r1 - r0) * s))
    return iso(name, X, Y, np.clip(.5 - (d - futo) * 20, 0, 1), th, atsu)
KAGE = [      # 影絵の英雄（架空の形。武器は持たない）: 体・動く腕と肩
    ([(0, .52, 0, .84, .13, .12), (0, 1.04, 0, 1.04, .085, .085), (0, 1.12, .20, 1.30, .022, .004), (0, 1.12, .26, 1.18, .022, .004), (0, .5, -.24, .04, .085, .05), (0, .5, .26, .06, .085, .05), (-.24, .03, -.34, .02, .04, .03), (.26, .04, .36, .03, .04, .03), (-.10, .86, -.40, .16, .06, .012), (-.12, .80, -.34, .66, .055, .045), (-.34, .66, -.20, .56, .045, .05)], (.10, .84), [(0, 0, .22, .12, .055, .048), (.22, .12, .30, .34, .046, .038), (.30, .38, .30, .38, .055, .055)]),
    ([(0, .46, 0, .82, .20, .17), (0, 1.05, 0, 1.05, .10, .10), (0, 1.17, 0, 1.20, .035, .030), (-.08, .4, -.18, .04, .10, .07), (.08, .4, .18, .04, .10, .07), (-.18, .03, -.28, .02, .045, .035), (.18, .03, .28, .02, .045, .035), (.05, .96, .02, .84, .07, .03), (-.17, .84, -.40, .98, .07, .055), (-.40, .98, -.38, 1.18, .055, .06)], (.17, .84), [(0, 0, .23, .14, .07, .055), (.23, .14, .21, .34, .055, .06)]),
    ([(0, .30, 0, .84, .20, .10), (0, .06, 0, .30, .27, .20), (0, 1.03, 0, 1.03, .08, .08), (-.10, 1.10, .10, 1.10, .035, .035), (0, 1.12, 0, 1.18, .06, .05), (-.10, 1.12, -.30, 1.06, .012, .010), (.10, 1.12, .30, 1.06, .012, .010), (.0, .95, -.02, .74, .035, .004), (-.10, .80, -.28, .54, .055, .10)], (.09, .82), [(0, 0, .22, .06, .05, .05), (.22, .06, .34, .22, .05, .035), (.34, .22, .44, .42, .02, .09), (.34, .22, .34, .46, .02, .09)])]
def eiyu(i, p, h, ude=0.0, e=1.0, name="eiyu", mir=1, kin=True):
    """影絵の英雄1人（黒い紙と、金のふち）。ude＝腕の角度"""
    B, (sx, sy), U = KAGE[i]; g = add(bpy.data.objects.new(name, None)); g.location = p; g.rotation_euler = (math.pi / 2, 0, 0); g.scale = (h * mir, h, h); k = mat("kage", "#0C0A10", .8); y = hik("#FFB84A", 2.4 * e, name)
    for nm, L, q, a in (("b", B, (0, 0), 0), ("u", [(x0, y0, x1, y1, r0, r1) for x0, y0, x1, y1, r0, r1 in U], (sx, sy), ude)):
        for f, m, z in ((0, k, .02 if nm == "b" else .06), (.013, y, 0)) if kin else ((0, k, .01),): me = kapuseru(f"kage{i}{nm}{f}", L, futo=f); o = oku_(f"{name}_{nm}{f}", me, (*q, z), 1, (0, 0, a)); len(me.materials) or me.materials.append(m); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; o.parent = g
    return g
def s_eiyu(u=.8):
    """古い紙の札が9枚、扇に開く → 札の中から、影絵の英雄が歩み出る"""
    t = u * D["eiyu"]; yami("#0B0503", "#4A2A12", .6); kami = mat("kami", "#D9B97C", .85, .10); sumi = mat("sumi", "#1A1210", .8); ake = mat("ake", "#B8261C", .7, .1); w = st(t, .10, 1.05); f = st(t, 1.42, 2.25); pv = V3((0, .5, -1.55))
    for i in range(9):
        a = math.radians((i - 4) * 9.6) * w; r = 2.12; y = .5 - .03 * i + .25 * f; c = pv + V3((math.sin(a) * r, y - .5, math.cos(a) * r - 2.2 * (1 - st(t, .0, .55)))); e = add(bpy.data.objects.new(f"fuda{i}", None)); e.location = c; e.rotation_euler = (0, a, 0); box((0, 0, 0), (.48, .012, 1.30), kami, bev=.004, par=e).name = f"kami{i}"
        for dx, dz, sx, sz in ((0, .61, .45, .012), (0, -.61, .45, .012), (.215, 0, .012, 1.22), (-.215, 0, .012, 1.22)): box((dx, -.008, dz), (sx, .006, sz), sumi, bev=0, par=e)
        q = moji("一二三四五六七八九"[i], (0, -.010, .46), .20, sumi, atsu=.01, name=f"su{i}"); q.parent = e; q = moji("萬", (0, -.010, .23), .24, ake, atsu=.01, name=f"man{i}"); q.parent = e
        g = eiyu(i % 3, (0, -.012, -.56), .47, .25 * math.sin(t * 3 + i), name=f"ko{i}", mir=(1, -1)[i % 2], kin=False); g.parent = e
    for i, (x, h, t0, k) in enumerate(((-.86, 1.05, 1.60, 0), (.86, 1.05, 1.75, 2), (0, 1.22, 1.45, 1))):
        z = st(t, t0, t0 + .60)
        if z > .01: hop = .10 * yama1((t - t0) / .6); eiyu(k, (x * lerp(.55, 1, z), lerp(.1, -.75, z) - (i == 2) * .1, -1.42 + hop), h * lerp(.25, 1, z), lerp(-1.1, .15, st(t, 2.05 + .06 * i, 2.40 + .06 * i)) + .05 * math.sin(t * 5 + i), .6 + 1.2 * yama1((t - 2.1) / .9), f"dai{i}", (1, -1, 1)[i])
    kasa((0, 1.3, .3), 2.5, "#FF9A3A", .30 + .5 * w, 1.3, "ushiro"); kasa((0, .35, -1.0), 1.3, "#FFB050", .55 * f, 1.8, "ashi"); yuka("#2A160A", -1.45, "#4A2A12", .6); hokori(t, ((-1.8, 1.8), (-1.6, 2), (-1.4, 2.4)), 200, 10, "#FFC070"); light((-2.5, -5, 3), (0, .4, .3), 300, "#FFE0B0", 2); light((3, -4, 0), (0, .4, .2), 90, "#FFA060", 2); cam((lerp(.45, -.25, u), -6.9, .45), (0, 0, -.34), 62, 6)
def musubi_P(p, k):
    """赤い結び目（4つの輪）の線と、下へのびるひも"""
    p = V3(p); R = lambda a: (.12 + .88 * abs(math.sin(2 * a)) ** .8); return [p + V3((math.sin(a) * R(a) * .42 * k, -.05 * k * math.sin(4 * a), math.cos(a) * R(a) * .42 * k)) for a in np.linspace(0, TAU, 121)], [p + V3((.02 * k * math.sin(z * 5), 0, -z * k)) for z in np.linspace(.0, 1.45, 40)]
def musubi(p, k, g, m, name="musubi"):
    """結び目が、まん中から広がる（g＝0〜1）"""
    if g < .02: return
    A, B = musubi_P(p, k); c = V3(p); A = [c + (q - c) * st(g, 0, .7) for q in A]; himo(A, .040 * k, m, name + "wa"); tama(p, .10 * k * st(g, 0, .5), m, (1, .8, 1)).name = name + "tama"; n = max(2, int(40 * st(g, .2, 1))); himo(B[:n], .036 * k, m, name + "himo")
def tenbyo(c, n, seed=1):
    """牌の絵の中に、点を n 個まく（場所と、赤いかどうか）"""
    X, Y, d, col = omo(c); ys, xs = np.nonzero(d > .5); i = rng(seed).randint(0, len(ys), n); C = col[ys[i], xs[i]]; return X[ys[i], xs[i]], Y[ys[i], xs[i]], C[:, 0] > C[:, 1]
def s_ichi(u=.7):
    """一索の鳥がぬけ出して、羽ばたいて、光の粒にほどける → 赤い結び目の、1本のひもになる（うしろの牌は、昔の牌に）"""
    t = u * D["ichi"]; yami("#070310", "#33205A", .6); K = 5.6; C = V3((0, .5, 0)); a = TAU * .5 * st(t, 1.15, 2.0); n = V3((math.sin(a), -math.cos(a), 0)); q = st(t, .10, .75); g = 1 - st(t, 1.15, 1.75); red = mat("himo", "#E0342A", .5, .35, sss=.1); p = C + V3((0, -(TT / 2 * K) + .03, 0)) + V3((0, -.75, .06 * math.sin(t * 6))) * q
    if a < math.pi / 2: mizohai("s1", C, n, K)
    else: furuhai("z5", C, (0, 0, 0), K); muki(bpy.data.objects[[o.name for o in bpy.data.objects if o.data and o.data.name.startswith("t_z5") or o.name.startswith("T")][-1]], -n)
    if g > .01: v = st(t, .02, .5); _tori(p + V3((.10 * math.sin(t * 2.6) * q, -.25 * q, -.62 - .25 * q)), Matrix.Rotation(.45 * math.sin(t * 2.2), 3, "Z"), max(.01, lerp(.35, 1.22, v) * g), hiraki=lerp(.05, .85, st(t, .15, .8)), tobi=1 - .5 * st(t, .5, .9), hane=st(t, .05, .35), mai=.25 + .75 * math.sin(t * 13), kubi=(.25 * math.sin(t * 3), 0), t=t, name="tori")      # 本物の鳥が、牌からぬけ出して、羽ばたく
    x, y, aka = tenbyo("s1", 2600); r = rng(3); s0 = 1.10 + .45 * r.rand(2600); z = sm((t - s0) / .85); Pa = np.stack([x * K, np.full(2600, p.y - .06), y * K + p.z], 1); A, B = musubi_P((0, -.45, .52), 1.15); L = A3([v[:] for v in A] + [v[:] for v in B] * 2); Pb = L[r.randint(0, len(L), 2600)] + r.randn(2600, 3) * .025; th = z * 2.6 * (1 - z) * 2; M = Pa * (1 - z[:, None]) + Pb * z[:, None]; cx, cy = M[:, 0].copy(), M[:, 1] + .45; M[:, 0], M[:, 1] = cx * np.cos(th) - cy * np.sin(th) + .5 * np.sin(math.pi * z) * r.randn(2600) * .6, cx * np.sin(th) + cy * np.cos(th) - .45 - .4 * np.sin(math.pi * z) * r.rand(2600); M[:, 2] += np.sin(math.pi * z) * r.randn(2600) * .45; S_ = .013 * np.clip((t - s0 + .15) / .15, 0, 1) * (1 - sm((t - s0 - 1.0) / .35))
    tsubus(M[aka], S_[aka], hik(SHU, 4, "aka"), "aka"); tsubus(M[~aka], S_[~aka], hik(HISUI, 3.5, "mid"), "mid"); G = st(t, 1.55, 2.75); musubi((0, -.45, .52), 1.15 * (1 + .03 * math.sin(t * 5)), G, red); kasa((0, .15, .1), 1.5, "#FF5A4A", .5 * G, 1.2, "ushiro")
    hokori(t, ((-1.8, 1.8), (-1.6, 3), (-2.2, 2.4)), 200, 12, "#E0B0FF"); akari_((0, 0, .1), 1.05, "#FFE6C8", "#9A7CFF"); cam((lerp(-.7, .5, u), -6.4, .45), (0, 0, -.02), 76, 5)
def mushi(p, k, t, yaw=0.0, pitch=0.0, hira=0.0, name="mushi", col=AO, e=1.0):
    """伝説の虫（青く光る、せみに似た形）。+Y が頭・+Z が背。hira＝1 で羽を大きく開く"""
    g = add(bpy.data.objects.new(name, None)); g.location = p; g.scale = (k,) * 3; b = mat("mushiB", "#123A7A", .25, .25, .3, .6); h = hik(col, 3.5 * e, name)
    for i, (y, r, s) in enumerate(((.0, .13, 1.0), (-.20, .125, 1.1), (-.40, .095, 1.2), (.19, .115, .9))): tama((0, y, 0), r, b, (1, s, .75), g).name = f"{name}b{i}"
    for i, y in enumerate((-.08, -.20, -.31, -.42)): o = himo([(.125 * (1 - .5 * i / 4) * math.cos(a), y, .098 * (1 - .4 * i / 4) * math.sin(a)) for a in np.linspace(0, math.pi, 14)], .008, h, f"{name}s{i}"); o.parent = g
    for s in (-1, 1):
        tama((s * .10, .26, .03), .035, hik("#FFD27A", 4 * e, name + "me"), (1, 1, 1), g).name = f"{name}me{s}"; o = himo([(s * (.04 + .10 * q), .29 + .22 * q, .03 + .10 * q * q) for q in np.linspace(0, 1, 9)], .006, h, f"{name}sk{s}"); o.parent = g
        for j, (L, w, a0) in enumerate(((.78, .24, 28), (.52, .20, 62))):
            a = math.radians(a0) - hira * .15; V = [(0, 0, 0)]; d = V3((math.cos(a), -math.sin(a) + .55 * hira * (1 - j), 0)).normalized(); d2 = V3((-d.y, d.x, 0)); W = [d * (L * (.5 - .5 * math.cos(x))) + d2 * (w * math.sin(x) * (.45 if x < math.pi else .55)) for x in np.linspace(0, TAU, 37)[:-1]]; m = oku_(f"{name}h{s}{j}", amimesh(f"{name}h{s}{j}", [(s * x[0], x[1], .004 * j) for x in [d * L * .5] + W], [(0, i + 1, (i + 1) % 36 + 1) for i in range(36)], suk(col, 1.3 * e, .34, name)), (s * .06, .08, .06)); m.parent = g; m.rotation_euler = (0, -s * (.25 + .55 * math.sin(t * 19 + j) * hira), 0)
            for v, Z in enumerate([[(s * x[0], x[1], .006) for x in W + W[:1]]] + [[(s * (d * L * q + d2 * w * .40 * c * math.sin(math.pi * q))[0], (d * L * q + d2 * w * .40 * c * math.sin(math.pi * q))[1], .006) for q in np.linspace(0, .97, 12)] for c in (-.5, 0, .5)]): l = himo(Z, .0055 if v else .008, h, f"{name}l{s}{j}{v}"); l.parent = m
    g.rotation_euler = (Matrix.Rotation(yaw, 3, "Y") @ Matrix.Rotation(math.pi / 2 - pitch, 3, "X")).to_euler(); return g
def s_seifu(u=.7):
    """昔の牌の、虫の絵が光って飛び立つ → 箱の中の銭が、虫について、手のひらへ帰ってくる"""
    t = u * D["seifu"]; yami("#020612", "#12305E", .6); K = 4.6; w = st(t, 1.05, 1.70); C = V3((0, .6, .30)).lerp(V3((.0, 2.2, .95)), w); furuhai("z5", C, (math.pi / 2, 0, 0), K); wood, wd2 = mat("hako", "#7A4A26", .6), mat("hako2", "#4A2A14", .6); B = V3((.78, .1, -1.16)); H = V3((-.50, -.35, -.98)); a_ = st(t, .95, 1.55); dz = lambda x: -4.5 * (1 - x)
    def M_(x):      # 虫の道: 牌 → 箱の上 → 手の上
        a, b, c_ = V3((0, .6 - TT / 2 * K - .06, .30)), V3((.72, -.35, .10)), V3((-.42, -.55, .35)); q = st(x, 1.15, 1.80); r = st(x, 1.80, 2.95); return a.lerp(b, q).lerp(c_, r) + V3((0, -.35 * yama1(q), .30 * yama1(q) + .45 * yama1(r) + .05 * math.sin(x * 5) * q))
    fl = st(t, 1.0, 1.3); m = M_(t); mushi(m, lerp(1.35, .95, w), t, .30 * math.sin(t * 3) * fl - .5 * yama1((t - 1.8) / 1.1), .35 * fl, max(fl, .12 + .10 * math.sin(t * 9)), e=.55 + .9 * yama1((t - .1) / 1.0) * (1 - fl) + .35 * fl); kasa((0, .6 - TT / 2 * K - .02, .30), .95, AO, .5 * yama1((t - .1) / 1.4), 1.2, "e")
    z = dz(a_)      # 箱と手は、下から入ってくる
    b = add(bpy.data.objects.new("hako", None)); b.location = B + V3((0, 0, z)); [box(q, s, wood, bev=.012, par=b) for q, s in (((0, -.33, .20), (.80, .04, .40)), ((0, .33, .20), (.80, .04, .40)), ((-.40, 0, .20), (.04, .70, .40)), ((.40, 0, .20), (.04, .70, .40)), ((0, 0, .02), (.80, .70, .04)))]; [box((x, -.36, .20), (.05, .03, .42), wd2, bev=.006, par=b) for x in (-.32, .32)]; q = rng(6); r_, an = q.rand(60) ** .5 * .28, q.rand(60) * TAU; zenis(np.stack([r_ * np.cos(an) * 1.2, r_ * np.sin(an), .10 + .16 * q.rand(60)], 1) + np.array(b.location), mawasu(q.randn(60, 3) * (1, 1, .1), q.randn(60) * .35), .11, dou(.05), "nakami")
    e = te(H + V3((0, 0, z)), 1.45, 1.30); bou((0, 1.25, -.24), (0, 6, -.95), .24, mat("sode", "#177083", .8), .30, e).name = "sode2"
    for i in range(7):
        t0 = 1.75 + .13 * i; s = cl((t - t0) / .95); a, c_ = B + V3((-.05 + .03 * (i % 3), 0, .30)), H + V3((-.10 + .10 * (i % 3), -.06 + .10 * (i % 2), .07 + .028 * i)); s2 = smooth(s); p = a.lerp(c_, s2) + V3((0, -.25 * yama1(s), (1.15 + .10 * (i % 3)) * yama1(s))); o = zeni(p + V3((0, 0, z if s <= 0 else 0)), .135, Matrix.Rotation(TAU * s2, 3, "X") @ V3((0, -.12 * (i % 3 - 1), 1)), (0, 1, 0), e=.08 + .5 * yama1(s), name=f"kaeru{i}", ji=False)
        G = lambda x, a=a, c_=c_, i=i, t0=t0: a.lerp(c_, smooth(cl((x - t0) / .95))) + V3((0, -.25 * yama1((x - t0) / .95), (1.15 + .10 * (i % 3)) * yama1((x - t0) / .95))); obi(G, t0, t0 + .95, t, 60, 30 + i, KIN, .035, .5, .013, name=f"ato{i}")
    obi(M_, 1.05, 3.6, t, 420, 9, "#8FD8FF", .09, .8, .014, name="mushimichi"); hokori(t, ((-1.8, 1.8), (-1.3, 3), (-2.0, 2.4)), 200, 13, "#8FC8FF"); akari_((0, 0, -.2), 1.1, "#FFE0B8", "#6FA8FF"); point(m + V3((0, -.4, .1)), 9, AO, .2); cam((lerp(.35, -.25, u), -6.8, 1.15), (0, 0, -.55), 73, 6)
def takenoko(p, k, name="takenoko"):
    """タケノコ（皮が重なる）"""
    g = add(bpy.data.objects.new(name, None)); g.location = p; g.scale = (k,) * 3
    for i in range(7): z = i / 7; r = .30 * (1 - z) ** .75 + .02; o = cyl((0, 0, -.45 + z * .92), r * 1.05, .30, mat(f"tkn{i % 2}", ("#8A5A2E", "#B9854A")[i % 2], .6, .10), 40, 0, r * .45); o.parent = g; o.name = f"{name}{i}"
    for i in range(12): a = i * 2.4; z = -.42 + i * .075; r = .30 * (1 - (z + .45) / .95) ** .75; o = tama((r * math.cos(a) * 1.02, r * math.sin(a) * 1.02, z + .10), .10, mat("tkh", "#4FA04A", .5, .15), (.55, .55, 1.5), g); o.name = f"{name}h{i}"
    return g
def s_nazo(u=.8):
    """ひも・虫・タケノコ・鳥が、輪になって回る → 鳥が前で止まる。まわりに、光の「？」"""
    t = u * D["nazo"]; yami("#08040F", "#2C1B52", .6); red = mat("himo", "#E0342A", .5, .35, sss=.1); a0 = -math.pi / 2; sp = TAU * 1.25 * (1 - (1 - cl(t / 1.55)) ** 2.2); f = st(t, 1.30, 1.80)
    for i in range(4):
        a = a0 + TAU * i / 4 + sp - TAU * .25 * 5; c = V3((0.98 * math.cos(a), .35 + 1.05 * math.sin(a), -.02 + .07 * math.sin(t * 2.6 + i * 1.7))); m = .5 - .5 * math.sin(a); k = lerp(.62, 1.0, m); ki = i == 0
        if ki: c = c.lerp(V3((0, -1.0, .05)), f); k *= 1 + .28 * f; _tori(c + V3((0, 0, -.80 * k - .10)), Matrix.Rotation(.35 * math.sin(t * 2.4), 3, "Z"), 1.02 * k, hiraki=lerp(.25, .95, f), tobi=0, hane=.35 * yama1((t - 1.3) / .8), mai=.3 + .5 * math.sin(t * 14), kubi=(.28 * math.sin(t * 2.2 + 1) * f, .12 * f), t=t, name="tori")
        elif i == 1: musubi(c + V3((0, 0, .45 * k)), .72 * k, 1, red)
        elif i == 2: mushi(c, 1.15 * k, t, .2 * math.sin(t * 3), .1, .8, e=.8)
        else: takenoko(c, 1.15 * k)
        o = fuchi((c.x, c.y, -.98), .34 * k, hik((KIN, SHU, AO, HISUI)[i], 3, f"dai{i}"), .012, 60); o.name = f"dai{i}"; hashira((c.x, c.y, -.98), .34 * k, 1.9, (KIN, SHU, AO, HISUI)[i], .30 * m + (.25 * f if ki else 0), 1.2, f"hs{i}")
    q = rng(5)
    for j in range(7): x, y, z, h, p = (-1.05, 1.05, -.45, .55, -1.2, 1.25, .05)[j], .9 + .15 * j, (.75, .85, 1.25, 1.35, 1.35, 1.45, 1.65)[j], q.uniform(.38, .55), q.rand() * 6; w = st(t, 1.30 + .07 * j, 1.65 + .07 * j); w > .02 and moji("？", (x, y, z + .06 * math.sin(t * 2.4 + p)), h * w, hik("#C9A6FF", 1.6, "hatena"), (.35 * math.sin(t + p), -1, 0), .06, False, name=f"hatena{j}")
    yuka("#150D2C", -1.0, "#2C1B52", .6); hokori(t, ((-1.8, 1.8), (-1.6, 3), (-1.0, 2.4)), 220, 14, "#D0B0FF"); akari_((0, -.2, .1), 1.15, "#FFE6C8", "#9A7CFF"); cam((lerp(-.35, .35, u), -6.7, 1.05), (0, 0, -.16), 72, 5)
KISETSU = (("z1", 1, 0, "#C96A8E", "#FF9CC0"), ("z2", 0, -1, "#2E8F4E", "#D8FF7A"), ("z3", -1, 0, "#B4541E", "#FF8A3A"), ("z4", 0, 1, "#6F92C4", "#F2F8FF"))      # 東＝春・南＝夏・西＝秋・北＝冬
def s_naka(u=.9):
    """赤い「中」の牌 → 引くと、春夏秋冬の4つの国が十字に接する、まん中。4つの風が集まって、赤い光の柱"""
    t = u * D["naka"]; yami("#04040E", "#1E2246", .6); w = st(t, .75, 1.75); f = st(t, 2.30, 2.85); yuka("#0C0F22", -1.06, "#1E2246", .6); z0 = -1.0; R = 1.62
    for i, (c, dx, dy, g, h) in enumerate(KISETSU):
        a0 = math.atan2(dy, dx); on = st(t, 1.60 + .17 * i, 1.90 + .17 * i); r = R * w
        if r > .03: V = [(0, 0, 0)] + [(r * math.cos(a0 + x), r * math.sin(a0 + x), 0) for x in np.linspace(-math.pi / 4 + .02, math.pi / 4 - .02, 24)]; n = len(V); V += [(x, y, -.10) for x, y, _ in V]; oku_(f"kuni{i}", amimesh(f"kuni{i}", [(x + .03 * dx, y + .03 * dy, z) for x, y, z in V], [(0, j, j + 1) for j in range(1, n - 1)] + [(j, j + n, j + 1) for j in range(1, n - 1)] + [(j + 1, j + n, j + n + 1) for j in range(1, n - 1)], mat("kuni" + g, g, .8, .10)), (0, 0, z0)); hi = hik(h, 1.2 + 3 * on, f"fu{i}"); himo([V3(v) + V3((.03 * dx, .03 * dy, z0 + .01)) for v in V[1:n]], .012 * w, hi, f"fuchi{i}")
        k = 2.15 * st(t, 1.0 + .06 * i, 1.55 + .06 * i)
        if k > .05: P = V3((dx * 1.04, dy * (1.02 if dy < 0 else 1.22), z0 + (.22 if dy > 0 else 0) + TL * k / 2 + .10 * yama1((t - 1.60 - .17 * i) / .4))); n_ = V3((0, -1, .35)); face(c, P, n_, k=k); kiri(c, P + n_.normalized() * (TT / 2 * k + .004), n_, k, .02 + .30 * yama1((t - 1.60 - .17 * i) / .6), tag=f"k{i}", kin=0, col=h, atsu=.006); kasa(P + V3((0, .16, .05)), .62, h, .55 * on, 1.0, f"ks{i}")
        q = rng(60 + i); n = 170; b = q.rand(n, 6); an = a0 + (b[:, 0] - .5) * 1.45; rr = R * (.52 + .48 * b[:, 1]); li = b[:, 2] + t * (.22 + .10 * b[:, 3]) * (1 if i != 1 else -1); l0 = b[:, 2] + .75 * (.22 + .10 * b[:, 3]) * (1 if i != 1 else -1); nokori = ((1 - l0 % 1) if i != 1 else l0 % 1) / (.22 + .10 * b[:, 3]); deru = ~((np.floor(li) == np.floor(l0)) & (nokori < .5)); life = li % 1; hh = (1 - life) * 1.25; an2 = an + .35 * np.sin(t * 1.3 + b[:, 4] * 6) * .4; S = (.020, .012, .021, .014)[i] * (.6 + .8 * b[:, 5]) * np.clip(life / .12, 0, 1) * np.clip((1 - life) / .12, 0, 1) * w * deru; tsubus(np.stack([rr * np.cos(an2), rr * np.sin(an2), z0 + hh], 1), S, hik(h, 2.2, f"ki{i}"), f"kise{i}", np.arange(n) + 200 * (np.floor(li) + 1).astype(int))
        for j in range(3):      # 風: まん中へ、うずを巻いて集まる
            x = st(t, 1.75 + .12 * j + .05 * i, 2.75 + .05 * j)
            if .02 < x: e = x; s0 = max(0, x * 1.35 - .55); P = [V3((R * (1 - v) * math.cos(a0 + 2.0 * v + .25 * j) + .0, R * (1 - v) * math.sin(a0 + 2.0 * v + .25 * j), z0 + .12 + .16 * j + .35 * v)) for v in np.linspace(s0, min(1, max(s0 + .02, e)), 26)]; himo(P, .012, hik(h, 3.5, f"kaze{i}"), f"kaze{i}{j}", hosoku(26))
    K = 3.1; z = lerp(.05, lerp(z0 + TL * 2.2 / 2, -.16, f), w); k = lerp(4.4, lerp(2.2, 3.1, f), w); P = V3((0, lerp(-.6, -.30 * f, w), z)); n_ = V3((.22 * math.sin(t * 1.7), -1, .28 * w)).normalized(); face("z7", P, n_, k=k); kiri("z7", P + n_ * (TT / 2 * k + .004), n_, k, .06 + .22 * yama1((t - .1) / 1.2) - .05 * f, tag="naka", kin=.8 * w, col="#C4100A", atsu=.008); kasa(P + V3((0, .5, 0)), lerp(1.4, 1.0, w), "#FF4A2E", lerp(.55, .25, w) + .3 * f, 1.0, "ushiro"); hashira((0, .10, z0), .30 * f, 4.6, "#FF4A2E", .55 * f, 1.8)
    hokori(t, ((-1.8, 1.8), (-1.6, 3), (-1.0, 2.6)), 160, 15); akari_((0, 0, -.2), 1.3, "#FFF0DC", "#9AB4FF"); cam((lerp(.3, -.2, u), lerp(-6.4, -5.0, w), lerp(.6, 5.2, w)), (0, lerp(0, -.22, w), lerp(-.05, -.76, w)), lerp(70, 73, w), 7)
def eda_():
    """光の木の枝: [(始まり, 終わり, 太さ, のび始める割合, のび終わる割合)]"""
    q = random.Random(17); L = []
    def f(p, d, l, r, a, n):
        e = p + d * l; b = a + l * .42; L.append((p, e, r, a, b))
        if n == 0: return
        for s in range(3 if n > 1 else 2): x = V3((d.x + q.uniform(-.85, .85) + (-.5, .5, 0)[s] * .9, d.y + q.uniform(-.5, .5), d.z * .8 + q.uniform(-.05, .45))).normalized(); f(e, x, l * q.uniform(.62, .80), r * .62, b, n - 1)
    f(V3((0, .45, -1.05)), V3((.02, 0, 1)), .88, .110, 0, 4); m = max(b for *_, b in L); return [(p, e, r, a / m, b / m) for p, e, r, a, b in L]
_ED = []
def s_hatsu(u=.8):
    """「發」から、緑の光の矢がはなたれて、芽が出て、銭の葉がゆれる大きな木になる"""
    t = u * D["hatsu"]; yami("#010A08", "#0E4A34", .6); yuka("#0A2A1C", -1.08, "#0E4A34", .6); _ED or _ED.extend(eda_()); K = 3.2; n_ = V3((.18 * math.sin(t * 1.5 + .4), -1, .08)).normalized(); w = st(t, .55, 1.15); P = V3((0, lerp(-.2, -.75, w), lerp(.08, -.72, w))); K = lerp(4.6, 2.2, w); face("z6", P, n_, k=K); kiri("z6", P + n_ * (TT / 2 * K + .004), n_, K, .05 + .55 * yama1((t - .1) / 1.0) + .10, tag="hatsu", atsu=.008); kasa(P + V3((0, .5, 0)), 1.15 * K / 3, HISUI, .5, 1.0, "ushiro")
    y = cl((t - .50) / .55)      # 矢: 上へ飛んで、弧をえがいて、地面へ
    F = lambda x: V3((0, -.4, -.3)).lerp(V3((0, .45, -1.05)), cl((x - .50) / .55)) + V3((.9 * math.sin(math.pi * cl((x - .5) / .55)) * .8, 0, 1.75 * math.sin(math.pi * cl((x - .50) / .55)))); obi(F, .5, 1.05, t, 340, 3, "#A8FFD0", .05, .7, .015, name="ya")
    if 0 < y < 1: a, b = F(t), F(t + .02); d = (b - a).normalized(); bou(a - d * .5, a, .014, hik("#D8FFE8", 6), .006).name = "yaji"; bou(a, a + d * .14, .05, hik("#D8FFE8", 6), .001).name = "yasaki"
    g = cl((t - .92) / 1.45); g = 1 - (1 - g) ** 1.6; mk = mat("miki", "#5E3E22", .6, .10); LP, LS, LA, LB = [], [], [], []; q = rng(9); wob = lambda p: V3((.050 * math.sin(t * 2.2 + p.z * 1.3) * (p.z + 1.05) * .5, 0, 0))
    for i, (p, e, r, a, b) in enumerate(_ED):
        k = cl((g * 1.02 - a) / (b - a)); rd = q.rand(4, 5)
        if k > .02: x = p.lerp(e, k); rr = r * (.35 + .65 * cl((g - a) * 2.5)); o = himo([(p + wob(p)).lerp(x + wob(x), v) + V3((.02 * math.sin(v * 5 + i), 0, 0)) * (v * (1 - v) * 4) for v in np.linspace(0, 1, 6)], 1.0, mk, f"eda{i}", [rr * (1 - .38 * v) for v in np.linspace(0, 1, 6)])
        if r < .052:
            for j in range(4): z = sm((g - b - .02 - .10 * rd[j, 0]) / .10); c = e + wob(e) + V3(((rd[j, 1] - .5) * .56, (rd[j, 2] - .5) * .50, (rd[j, 3] - .5) * .50)); LP.append(c); LS.append(.120 * z * (.8 + .5 * rd[j, 4])); LA.append((rd[j, 1] - .5, .3 * (rd[j, 2] - .5), 1)); LB.append(rd[j, 0] * 6)
    n = len(LP); LB = np.array(LB); base = mawasu(np.tile((1.0, 0, 0), (n, 1)), math.pi / 2 + .5 * np.sin(t * 3.1 + LB)); zenis(LP, mawasu(LA, .9 * np.sin(t * 2.3 + LB * 2) + LB * .25) @ base, np.array(LS), dou(.35, "#E8B04A"), "ha", _zeni(20, [(0, .07), (.8, .07), (1, .09)]))
    q = rng(12); m = 420; b_ = 1.5 + 2.2 * q.rand(m); a = q.rand(m) * TAU; ag = t - b_; r = 1.25 * q.rand(m) ** .5; tsubus(np.stack([r * np.cos(a) + .08 * np.sin(t * 3 + a), .45 + r * np.sin(a) * .7, .1 + .9 * q.rand(m) - .35 * ag], 1), np.where(ag > 0, .015 * np.clip(ag / .1, 0, 1) * np.clip(1 - ag / 1.3, 0, 1), 0), hik(KIN, 5, "chiru"), "chiru"); kasa((0, 1.6, .75), 1.9, "#8AFFB0", .45 * st(t, 1.1, 2.4), 1.0, "ki")
    hokori(t, ((-1.8, 1.8), (-1.6, 3), (-1.0, 2.6)), 200, 16, "#B8FFC8"); akari_((0, .2, .3), 1.35, "#FFE8B8", "#6AFFC0"); cam((lerp(-.6, .45, u), -7.0, lerp(.5, .35, u)), (0, 0, -.08), 74, 6)
def sens(L, m, name):
    """たくさんの光の線を、1つの物にする。L＝[(点の列, 点ごとの太さ), …]"""
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = 1.0; c.bevel_resolution = 1; c.materials.append(m)
    for P, r in L:
        s = c.splines.new("POLY"); s.points.add(len(P) - 1); r = np.broadcast_to(np.asarray(r, float), (len(P),)); s.points.foreach_set("co", np.concatenate([A3([tuple(p) for p in P]), np.ones((len(P), 1))], 1).ravel()); s.points.foreach_set("radius", np.maximum(r, 1e-4).astype(np.float32))
    o = add(bpy.data.objects.new(name + "_c", c)); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o, do_unlink=True); o = oku_(name, me); n = len(me.vertices); k = n // 400 + 1; o["ids"] = [i * 3000 + (i % k > 0) for i in range(n)]; o.instance_type = "VERTS"; return o      # 網にして、線の上の点を番号で追えるようにする（全体の箱のまん中では、動きを確かめられない）
T_OTI = V3((-.72, -.08, -1.02)), V3((.72, -.08, -1.02))      # 龍と鳳の、2つの牌の場所
def michi_(x, s, t0, t1):
    """龍（s=-1）と鳳（s=1）の道: 牌 → 雲の上で、向かい合って円 → 牌へもどる"""
    A = T_OTI[0 if s < 0 else 1]; a = st(x, t0, t0 + .85); b = st(x, t1 - .80, t1); th = -s * math.pi / 2 - 2.25 * (x - 1.55); O = V3((.86 * math.cos(th), .15 + .55 * math.sin(th * 1.0), .52 + .66 * math.sin(th) + .05 * math.sin(3 * th))); p = A.lerp(O, a) if x < (t0 + t1) / 2 else O.lerp(A, b); return p + V3((0, -.4 * yama1(a) * (x < (t0 + t1) / 2) - .4 * yama1(b), 0))
def waku_(F, x, a, b, h=.07):
    """道の上の、場所・進む向き・手前の向き・横。向きは、道の始まりと終わりの外でも、なめらかに続く"""
    v = max(a + h, min(b - h, x)); d = F(v + h) - F(v - h); q = V3((d.x, d.y * .35, d.z)); d = q.normalized() if q.length > 1e-6 else V3((0, 0, 1)); s = V3((0, -1, 0)); s = (s - d * s.dot(d)).normalized(); return F(x), d, s, d.cross(s)
def ryu_(t, t0, t1, col=SHU):
    """光の線の龍（頭・角・ひげ・たてがみ・うろこの輪・4本の足）"""
    F = lambda x: michi_(x, -1, t0, t1); N = 72; LEN = 1.55 - .85 * st(t, t1 - .8, t1); X = [t - LEN * i / (N - 1) for i in range(N)]; W = [waku_(F, x, t0, t1) for x in X]; k = lambda x: st(x, t0, t0 + .22) * (1 - st(x, t1 - .22, t1)); rb = [(.088 * math.sin(math.pi * min(1, .16 + i / N * .55)) ** .8 * (1 - (i / N) ** 3)) * k(x) for i, x in enumerate(X)]; wv = [.07 * math.sin(i * .30 - t * 6) * min(1, i / 12) for i in range(N)]; C = [w[0] + w[3] * v for w, v in zip(W, wv)]
    if max(rb) < .004: return
    L = [([C[i] + (W[i][2] * math.cos(a) + W[i][3] * math.sin(a)) * rb[i] for i in range(N)], [.0065 * min(1, rb[i] / .03) for i in range(N)]) for a in np.linspace(0, TAU, 7)[:-1]]
    for i in range(3, N - 4, 2): L.append(([C[i] + (W[i][2] * math.cos(a) + W[i][3] * math.sin(a)) * rb[i] - W[i][1] * .03 * math.cos(a * 3) for a in np.linspace(0, TAU, 13)], .0038 * st(rb[i], .002, .015)))      # うろこの輪
    G = []
    for i in range(4, N - 3, 2): h = rb[i] * 1.0; f_ = st(h, .002, .015); G.append(([C[i] + W[i][3] * rb[i], C[i] + W[i][3] * (rb[i] + h * .6) - W[i][1] * .03, C[i] + W[i][3] * (rb[i] + h) - W[i][1] * .09], [.009 * f_, .006 * f_, .001]))      # せなかの毛
    for j in (16, 40):
        for s in (-1, 1):
            r = rb[j]
            f_ = st(r, .005, .04); w = W[j]; p = C[j] + w[3] * (-r) + w[2] * (s * r * .5); e = p - w[3] * .13 + w[2] * (s * .06) + w[1] * .05 * math.sin(t * 5 + j + s); h = e - w[3] * .06 + w[1] * .12; L.append(([p, e, h], [.016 * f_, .012 * f_, .010 * f_])); G += [([h, h + w[1] * .07 + w[3] * z, h + w[1] * .10 + w[3] * (z * 1.4 - .03)], [.008 * f_, .006 * f_, .002 * f_]) for z in (-.05, 0, .05)]
    w = W[0]; q = 1.12 * k(X[0]); o = C[0]
    if q > .1:
        H = lambda a, b, c=0.0: o + (w[1] * a + w[3] * b + w[2] * c) * q      # 頭: 進む向き a・上 b・手前 c
        up = smooth(cl(.5 + w[3].z * 1.6)) * 2 - 1; V = lambda *p: [H(a, b * up, c) for a, b, *z in p for c in ((z[0] if z else .05),)]
        L += [(V((-.02, .10), (.08, .15), (.16, .12), (.22, .08), (.33, .085), (.39, .06), (.38, .02), (.26, .0), (.12, -.01)), .010), (V((.10, -.03), (.22, -.07), (.33, -.06), (.35, -.03)), .009), (V((-.02, -.09), (.08, -.09), (.16, -.06), (.22, -.07)), .009), (V((-.02, .10), (.04, .02), (-.02, -.09)), .008)]
        G += [(V((.03, .13), (-.06, .24), (-.18, .30), (-.28, .29)), [.014, .011, .008, .002]), (V((-.10, .265), (-.12, .34), (-.18, .38)), [.008, .006, .002]), (V((.06, .14, -.05), (-.02, .27, -.08), (-.12, .36, -.10)), [.012, .009, .002])]; G += [(V((.0, y), (-.12, y * 1.3), (-.24, y * 1.7 + .03 * math.sin(t * 7 + y * 20))), [.010, .007, .001]) for y in (.08, .02, -.04, -.10)]      # 角・たてがみ
        G += [([H(.37 + .02 * v * 6 - .30 * v * v, (.03 + s * (.10 * v + .10 * v * v) + .05 * math.sin(t * 5 + v * 5 + s) * v) * up, .06 + .05 * s * v) for v in np.linspace(0, 1.25, 16)], [.007 * (1 - v / 1.3) + .001 for v in np.linspace(0, 1.25, 16)]) for s in (-1, 1)]; tama(H(.15, .075 * up, .07), .022 * q, hik("#FFF0B0", 8, "ryume")).name = "ryume"
    sens(L, hik(col, 3.2, "ryu"), "ryu"); sens(G, hik("#FFB84A", 3.6, "ryuk"), "ryuk"); himo(C, 1.0, suk("#FF3A22", 1.0, .42, "ryud"), "ryud", [r * .92 for r in rb])
def hou_(t, t0, t1, col=HISUI):
    """光の線の鳳（冠・首・大きな羽・5本の長い尾）"""
    F = lambda x: michi_(x, 1, t0, t1); k = st(t, t0, t0 + .30) * (1 - st(t, t1 - .25, t1))
    if k < .03: return
    p, d, s, h = waku_(F, t, t0, t1); up = smooth(cl(.5 + h.z * 1.6)) * 2 - 1; h = h * up; H = lambda a, b, c=0.0: p + (d * a + h * b + s * c) * k * 1.05; L, G = [], []; fl = math.sin(t * 6.5)
    L += [([H(x - .16, .085 * math.sin(math.pi * min(1, x / .34)) * math.cos(a) + .02, .075 * math.sin(math.pi * min(1, x / .34)) * math.sin(a)) for x in np.linspace(0, .34, 14)], .006) for a in np.linspace(0, TAU, 9)[:-1]]      # 体
    nk = [(.15, .03), (.22, .08), (.25, .16), (.27, .23), (.32, .26)]; L += [([H(a, b + z) for a, b in nk], .010) for z in (-.018, .018)]; L += [([H(.30 + .035 * math.cos(a), .265 + .035 * math.sin(a), .02) for a in np.linspace(0, TAU, 14)], .008)]; G += [([H(.33, .275, .02), H(.40, .25, .02), H(.33, .25, .02)], .007)]; G += [([H(.29, .30, .02), H(.27 - .03 * j, .37 + .012 * j, .02), H(.22 - .055 * j, .40 - .01 * j, .02)], [.007, .005, .009]) for j in range(3)]; tama(H(.31, .272, .05), .013 * k, hik("#FFF0B0", 8, "ryume")).name = "houme"
    for q in (-1, 1):      # 羽
        for j in range(9): a = math.radians(100 + 9.5 * j) ; Lg = .62 - .030 * j; o = H(.08 - .025 * j, .05, q * .05); tip = lambda v, a=a, Lg=Lg, q=q, j=j: o + (d * math.cos(a) * Lg * v + h * ((.62 + .38 * fl) * math.sin(a) * Lg * v + .10 * v * (1 - v)) + s * q * (.55 * Lg * v * (.6 - .3 * fl))) * k * 1.05; L.append(([tip(v) for v in np.linspace(0, 1, 9)], [.008 * (1 - .7 * v) for v in np.linspace(0, 1, 9)])); G.append(([tip(v) + (d * -.030 * math.sin(math.pi * v)) * k for v in np.linspace(.25, 1, 7)], .0032))
    for j in range(5):      # 尾: 通った道にそって、流れる
        n = 26; ln = 1.0 + .10 * (2 - abs(j - 2)); X = [t - ln * i / (n - 1) for i in range(n)]; W = [waku_(F, x, t0, t1) for x in X]; Q = [w[0] + (w[3] * ((j - 2) * .055 * i / 5 * .45 + .05 * math.sin(i * .35 - t * 6 + j)) * min(1, i / 6) + w[2] * .02 * (j - 2)) * k for i, w in enumerate(W)]; g = [st(x, t0, t0 + .25) for x in X]; L.append((Q, [.0085 * v * (1 - .35 * i / n) for i, v in enumerate(g)]))
        e = Q[-1]; w = W[-1]; r = .045 * k * (.25 + .75 * g[-1]); G += [([e - w[1] * r + (w[1] * math.cos(a) * 1.4 + w[3] * math.sin(a)) * r * z for a in np.linspace(0, TAU, 14)], .006 * g[-1]) for z in (1, .45)]
    sens(L, hik(col, 3.0, "hou"), "hou"); sens(G, hik("#FFD27A", 3.6, "houk"), "houk"); o = tama(p, .085 * k, suk(HISUI, 1.0, .45, "houd"), (1, 1, 1)); o.name = "houd"
def s_ryu(u=.55):
    """「中」と「發」の字が、光の線にほどけて、龍と鳳になる。雲の上で円をえがいて舞い、また牌へもどって、龍と鳳の牌になる"""
    t = u * D["ryu"]; yami("#070414", "#3A2A6A", .6); K = 3.0; n = V3((0, -1, .12)).normalized(); T1 = (.12, 3.55), (.98, 3.80)
    for i, (c, ch, col, cc) in enumerate((("z7", "龍", "#E03A26", SHU), ("z6", "鳳", "#1E9A62", HISUI))):
        P = T_OTI[i] + V3((0, .30, TL * K * .0)); t0, t1 = T1[i]; a = 1 - st(t, t0 + .05, t0 + .55); b = st(t, t1 - .05, t1 + .25); face("z5", P, n, k=K); q = P + n * (TT / 2 * K + .003); a > .02 and setattr(kiri(c, q, n, K, .10 + 1.0 * yama1((t - t0 + .15) / .8), tag=f"ryu{i}", atsu=.008), "scale", (K, K, K * a)); a < .5 and [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.startswith("kiri_" + c)]; b > .02 and moji(ch, q, .70 * lerp(1.25, 1, b), mat("riu" + col, col, .4, .15), n, .02 * b, name=f"riu{i}"); kasa(P + V3((0, .4, 0)), .95, cc, .55 * (yama1((t - t0 + .1) / .9) + yama1((t - t1 + .3) / 1.2)), 1.1, f"ks{i}"); hashira(P + V3((0, 0, .3)), .30, 2.4, cc, .5 * yama1((t - t0 + .1) / 1.0), 1.4, f"hs{i}")
    ryu_(t, *T1[0]); hou_(t, *T1[1]); obi(lambda x: michi_(x, -1, *T1[0]), .12, 3.55, t, 500, 4, "#FFB04A", .06, 1.1, .012, name="ob0", ochi=.04); obi(lambda x: michi_(x, 1, *T1[1]), .98, 3.80, t, 450, 5, "#A0FFD0", .06, 1.1, .012, name="ob1", ochi=.04)
    q = rng(30)      # 雲の海（やわらかい光のかたまり）
    for i in range(54): x, y, r, p, c = q.uniform(-2.8, 2.8), q.uniform(.55, 4.6), q.uniform(.55, 1.15), q.rand() * 6, q.randint(0, 3); o = kasa((x + .16 * math.sin(t * .8 + p), y, -1.55 + .13 * y + .05 * math.sin(t * 1.1 + p)), r, ("#8C7AE0", "#C79AE8", "#F0B48A")[c], .20, .75, f"kumo{c}"); o.name = f"kumo_{i}"; o.scale = (r * 1.7, r * .60, r)
    kasa((0, 4, .6), 2.9, "#FFC070", .42, .8, "tsuki"); hokori(t, ((-1.8, 1.8), (-1.6, 3), (-1.4, 2.4)), 220, 17); akari_((0, 0, -.6), 1.0, "#FFE0C0", "#8A9CFF"); cam((lerp(.35, -.35, u), lerp(-6.8, -5.5, st(t, 3.3, 4.2)), .35), (0, 0, lerp(-.22, -1.0, st(t, 3.3, 4.2))), 66, 9)
def s_haku(u=.6):
    """まっ白な世界。牌の壁に、1枚分のあな。なくした牌の影が、つぎつぎ変わる → 何も描かれていない牌が、そっと入る"""
    t = u * D["haku"]; sora("#FFFFFF", "#E8EEF2", .55, False); K = 1.72; dx, dz = TW * K * 1.03, TL * K * 1.03; q = random.Random(6); C = ["m1", "m5", "m9", "p1", "p3", "p5", "p7", "s1", "s5", "s8", "z1", "z2", "z3", "z4", "z6", "z7", "p9", "s3", "m7", "s7"]; f = st(t, 1.10, 2.35); wv = lambda r, c: .05 * math.exp(-((t - 2.42 - .16 * math.hypot(c, r * 1.3)) / .10) ** 2)
    for r in range(-4, 5):
        for c in range(-4, 5):
            n = q.choice(C)
            if (r, c) != (0, 0): face(n, (c * dx, -wv(r, c), r * dz - .05), (0, -1, 0), k=K)
    m = mat("kabe", "#DDE4EA", .8); box((0, .60, 0), (6.0, .9, 9), m, bev=0) ; w = TT * K / 2
    a = TAU * 1.0 * (1 - f); p = V3((lerp(-.10, 0, f), lerp(-1.7, 0, st(t, 1.75, 2.40)), lerp(.72, -.05, st(t, .85, 1.95)) + .05 * math.sin(t * 2.5) * (1 - f))); k = K * 1.0; t > .0 and face("z5", p, Matrix.Rotation(.9 * (1 - f) * math.sin(t * 1.6 + .5), 3, "Z") @ V3((0, -1, 0)), k=k)
    kasa(p + V3((0, .13, 0)), .62, "#FFB030", .75 * (1 - st(t, 1.9, 2.3)), 1.3, "fuchidori")
    L = ("z7", "p5", "s5", "m5", "z6", "p1", "s8", "z1")      # あなの中の、なくした牌の影（だんだん替わる）
    for j, c in enumerate(L): x = (t - .10 - .30 * j) / .42; g = yama1(x) * (1 - st(t, 2.0, 2.3)); g > .04 and kiri(c, (0, -.02 + .10, -.05), (0, -1, 0), K, 0, tag=f"kg{j}", kin=1.0 - .0, col="#7C8C9A", atsu=.004 * g + .0005, name=f"kage{j}").__setattr__("scale", (K * lerp(.75, 1, g), K * lerp(.75, 1, g), K))
    g = yama1((t - 2.35) / 1.1); g > .02 and himo([(sx * (dx / 2 + .02 + .16 * (1 - g)), -.17, sz * (dz / 2 + .02 + .16 * (1 - g)) - .05) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1), (0, -1))], .010 * g, hik("#FFC24A", 2.5, "waku"), "waku")
    hokori(t, ((-1.6, 1.6), (-2.2, -.6), (-2.2, 2.2)), 110, 18, "#FFD98A", (.005, .013), 1.6); light((-3.4, -4.6, 4.2), (0, 0, 0), 300, "#FFF4E2", 1.6); light((3, -5, 1), (0, 0, 0), 60, "#DCEBFF", 2); y = lerp(-6.9, -3.7, st(t, .3, 2.6)); cam((lerp(.9, .10, st(t, 0, 2.6)), y, .30), (0, 0, lerp(.02, -.04, u)), 72, 6)
def s_shuyaku(u=.7):
    """暗い舞台。白が、上からの光の中を下りてきて、まん中へ。左右に中と發、うしろで、ほかの牌がはねてよろこぶ"""
    t = u * D["shuyaku"]; yami("#05040E", "#30204E", .6); z0 = -.95; yuka("#1A1030", z0, "#30204E", .6); f = st(t, .0, .85); g = st(t, .85, 1.45); K = 3.5; cyl((0, 0, z0 + .06), 1.25, .12, mat("butai", "#3A2468", .7), 96, .03); o = fuchi((0, 0, z0 + .12), 1.25, hik(KIN, 3, "butai"), .016, 100); o.name = "butaifuchi"; zt = z0 + .12; P = V3((0, -.30 - .10 * g, zt + TL * K / 2 + 1.1 * (1 - f) + .16 * yama1((t - 1.0) / .45))); n = V3((math.sin(TAU * (1 - f) * .5), -math.cos(TAU * (1 - f) * .5), 0)); face("z5", P, n, k=K)
    for s, c, col in ((-1, "z6", HISUI), (1, "z7", SHU)): h = .12 * abs(math.sin(math.pi * cl((t - .95) / 1.6) * 3)) ; k = 2.55; p = V3((s * .84, .22, zt + TL * k / 2 + h)); face(c, p, (-s * .22, -1, 0), k=k, roll=.05 * math.sin(t * 8 + s)); kasa(p + V3((0, .35, 0)), .7, col, .35 * g, 1.0, f"ks{s}")
    L = ("m1", "p1", "s1", "z1", "z2", "z3", "z4", "m9", "p9", "s9", "s5", "m5", "p5")
    for i, c in enumerate(L): r_, j = (0, i) if i < 6 else (1, i - 6); m = 6 - 1 + 0 if r_ == 0 else 6; x = (j - m / 2) * (.50 if r_ == 0 else .50); k = 1.55; h = .20 * abs(math.sin(math.pi * (t * 1.9 + (i * .37) % 1))) * st(t, .75, 1.1); face(c, (x, 1.35 + .6 * r_, z0 + TL * k / 2 + .42 * r_ + .25 + h), (-x * .1, -1, 0), k=k, roll=.10 * math.sin(t * 9 + i * 1.7) * st(t, .75, 1.1))
    for r_ in (0, 1): box((0, 1.38 + .6 * r_, z0 + .125 + .21 * r_), (3.9, .58, .25 + .42 * r_), mat("dan_", "#2A1A4C", .8), bev=.02)
    m = V3((0, .2, 0)); kasa((0, .15, P.z + .02), 1.05 + .25 * g, "#FFF0C0", .35 + .5 * g, 1.6, "gokou"); light((-.6, -5.5, .9), P, 150, "#FFF6E4", 1.6); hashira((0, .55, zt), .62, 3.6, "#FFF2CC", .45 + .35 * g, 1.5); q = rng(41)
    for j in range(16): a = TAU * j / 16 + t * .25; r1, r2 = .72, .72 + (.34 if j % 2 else .52) * g; g > .03 and himo([(r * math.cos(a), .12, P.z + r * math.sin(a)) for r in np.linspace(r1, r2, 6)], .011, hik(KIN, 4, "ko"), f"ko{j}", hosoku(6))
    n_ = 420; b = .85 + .4 * q.rand(n_); a = q.rand(n_) * TAU; v = 1.0 + 1.3 * q.rand(n_); ag = np.clip(t - b, 0, 9); C3 = [(q.rand(n_) < .34), None]; Pk = np.stack([v * np.cos(a) * ag * .8, .1 + .5 * np.sin(a * 3) * ag, .2 + v * (.9 + .5 * np.sin(a)) * ag - 1.35 * ag ** 2], 1); S = np.where(t > b, .020 * np.clip(ag / .06, 0, 1) * np.clip(1 - ag / 1.7, 0, 1), 0); w = np.arange(n_) % 3; [tsubus(Pk[w == i], S[w == i], hik(c, 4, f"iw{i}"), f"iwai{i}") for i, c in enumerate((KIN, SHU, HISUI))]
    hokori(t, ((-1.8, 1.8), (-1.6, 3), (-1.0, 2.4)), 160, 19); akari_((0, 0, 0), 1.15, "#FFE6C8", "#A08CFF"); cam((lerp(-.8, .3, st(t, 0, 2.2)), lerp(-6.8, -6.2, st(t, .6, 1.8)), .75), (0, 0, -.06), 63, 6)
KOKUSHI = ("m1", "m9", "s1", "s9", "p9", "z1", "z2", "z3", "z4", "z5", "z6", "z7", "z7")      # 国士無双の、一筒待ち（この動画に出た牌が、全部入る）
def s_ima(u=.8):
    """羽の銭が、金・朱・翡翠の光といっしょに帰ってくる → 一筒のみぞへ、カチッともどる → 手の上に、国士無双の14枚"""
    t = u * D["ima"]; yami("#03050D", "#16264E", .6); f = st(t, .20, 1.70); hit = 1.95; g = st(t, hit, hit + .30); e = te((0, .02, -1.12), 1.75, .0); bou((0, 1.25, -.24), (0, 7, -1.8), .24, mat("sode", "#177083", .8), .32, e).name = "sode2"; K = 2.55; C = V3((0, -.18, -.52 + .03 * math.sin(t * 2.2) + .10 * yama1((t - hit) / .5))); n = V3((.10 * math.sin(t * 1.3), -1, .05)).normalized()
    for i, c in enumerate(KOKUSHI): r_, j = (0, i) if i < 7 else (1, i - 7); m = 7 if r_ == 0 else 6; a = math.radians((j - (m - 1) / 2) * (14.8 if r_ == 0 else 21.5)); R = 1.52 if r_ == 0 else 1.02; k = 1.40; z = st(t, .05 + .05 * i, .50 + .05 * i); p = V3((math.sin(a) * R, .35 - .05 * r_, -.72 + math.cos(a) * R * (.35 + .65 * z) + .025 * math.sin(t * 2.4 + i))); w = yama1((t - hit - .05 - .03 * abs(j - 3)) / .7); face(c, p + V3((0, -.12 * w, .07 * w)), (0, -1, 0), (math.sin(a), 0, math.cos(a)), k * (.4 + .6 * z)); kasa(p + V3((0, .16, 0)), .36, (KIN, SHU, HISUI)[i % 3], .75 * w + .12, 1.4, f"kt{i}")
    F = lambda x: V3((.72 * math.sin(4.2 * (1 - st(x, .1, 1.75))) * (1 - st(x, .1, 1.75)) ** .6, lerp(-1.3, -.18 - TT / 2 * K - .04, st(x, .6, hit)), lerp(1.35, -.52, st(x, .10, 1.80)))); d0 = Matrix.Rotation(TAU * 1.5 * st(t, .3, hit - .15), 3, "Z") @ n; p = F(t) if t < hit else C + n * (TT / 2 * K - .02); a = TAU * 1.5 * st(t, .3, hit - .15); Rz = .080 * K * lerp(1.7, 1.0, st(t, .8, hit)); mizohai("p1", C, n, K)
    if a < TAU * 1.25: e_ = zeni(p, Rz, V3((-d0.x, -d0.y, d0.z)) if False else d0, e=.20); tsubasa(e_, t, Rz, HM(), 1 - st(t, 1.35, 1.75))
    else: kiri("p1", p, -d0 if False else V3((math.sin(a - TAU * 1.5), -math.cos(a - TAU * 1.5), .03)), K * Rz / (.080 * K), .10 + .8 * yama1((t - hit + .15) / .9), tag="ima", atsu=.016, name="maru")
    obi(F, .05, hit, t, 600, 6, KIN, .07, .8, .014, name="m0")
    for i, (c, s) in enumerate(((SHU, 1), (HISUI, -1))):      # 朱（龍）と翡翠（鳳）の光が、左右から手の中へ
        G = lambda x, s=s: V3((s * 1.25 * math.cos(3.4 * st(x, .95, hit + .05)) * (1 - st(x, .95, hit + .05)) ** .7, -.4 + .3 * math.sin(3.4 * st(x, .95, hit)), lerp(1.2, -.5, st(x, .95, hit + .05)))); X = [t - .55 * j / 29 for j in range(30)]; rr = [.020 * st(x, .95, 1.1) * (1 - st(x, hit - .05, hit + .1)) * (1 - j / 30) for j, x in enumerate(X)]; max(rr) > .001 and himo([G(x) for x in X], 1.0, hik(c, 4, f"hi{i}"), f"hikari{i}", rr); obi(G, .95, hit, t, 300, 7 + i, c, .06, .7, .013, name=f"m{i + 1}")
    for j in range(2): z = cl((t - hit - .10 * j) / .8); a_ = (1 - z) * (z > 0); wa_(C + V3((0, .1, 0)), .3 + 1.0 * z, KIN, a_, f"nami{j}", (0, -1, 0), .016)
    kasa(C + V3((0, .25, .1)), 1.0, KIN, .35 + .6 * yama1((t - hit + .1) / 1.4), 1.5, "ushiro"); q = rng(51); m = 360; an = q.rand(m) * TAU; v = .5 + 1.1 * q.rand(m); ag = max(0, t - hit); tsubus(np.stack([v * np.cos(an) * ag, -.3 - .3 * q.rand(m) * ag, -.5 + v * np.sin(an) * ag - .3 * ag * ag], 1), .017 * cl(ag / .05) * max(0, 1 - ag / 1.5) * (.5 + q.rand(m)), hik(KIN, 6, "hana"), "hana") if ag > 0 else None
    hokori(t, ((-1.7, 1.7), (-1.6, 3), (-1.6, 2.4)), 180, 20); akari_((0, 0, 0), 1.2); cam((lerp(.45, -.2, u), -6.8, .75), (0, 0, -.20), 76, 6)
SH = dict(op=s_op, pin=s_pin, so=s_so, take=s_take, man=s_man, bai=s_bai, eiyu=s_eiyu, ichi=s_ichi, seifu=s_seifu, nazo=s_nazo, naka=s_naka, hatsu=s_hatsu, ryu=s_ryu, haku=s_haku, shuyaku=s_shuyaku, ima=s_ima)
if __name__ == "__main__": main(SH, {})

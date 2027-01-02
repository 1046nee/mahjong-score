# -*- coding: utf-8 -*-
"""「牌の絵の、正体」の場面（台本＝daihon_an.py の yurai・調べたこと＝docs/video-ideas.md「23」）。部品は kagaku3d.py
  CZ_FONT=<Noto Sans JP の太字> CZ_FUDE=<筆の字体> bpyvenv/bin/python tools/b3d/yurai3d.py --shots op,man@.7 --size 360x640 --samples 24 --out <フォルダ>
見せ方: 緑のマットの上で、牌と本物（コイン・束・山）を、となりにならべる。明るい背景。光の柱・飛ぶ粒は使わない（2027-01-01 ユーザーの指定で作り直し）
場面の中の時刻は t＝u×場面の秒（rt.json の say と同じ秒）で書く"""
from kagaku3d import *
from PIL import Image, ImageDraw, ImageFont
D = dict(op=3.856, narabi=3.458, pin=2.844, pin9=2.921, so=2.818, taba=4.141, so9=2.939, man=3.689, man9=3.039, san=4.101, ichi=2.827, wake=5.568, tori=3.232, mawaru=4.531, jaku=5.0, chun=5.0, hatu=5.0, haku=4.6, atume=3.4, tamaru=4.6, mukasi=3.510, mushi=6.089, ryu=3.808, chizu=2.789, nihon=2.926, ima=2.854)      # 場面の秒（rt.json）
_TL = {}
for _f in (arg("--tl", ""), os.environ.get("YURAI_TL", "")):
    if _f and os.path.exists(_f) and not _TL: import json; _TL = {q["key"]: q for q in json.load(open(_f, encoding="utf-8"))}; D.update({k: q["t"][1] - q["t"][0] for k, q in _TL.items()})
def VT(k, tx, d): return next((x[0] - _TL[k]["t"][0] for x in _TL[k]["say"] if tx in x[2]), d) if k in _TL else d      # その言葉が始まる秒
KIN, SHU, HISUI, DOU, AO = "#FFC65A", "#FF4A2E", "#35E0A0", "#C97A42", "#6FC8FF"      # 金・朱・翡翠・銅・青
st = lambda t, a, b: smooth((t - a) / (b - a)); yama1 = lambda q: math.sin(math.pi * cl(q)); A3 = lambda P: np.asarray(P, float).reshape(-1, 3)
sc.cycles.transparent_max_bounces = 32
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
def rng(seed): return np.random.RandomState(seed)
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def himo(P, r, m, name="himo", rad=None):
    """なめらかな線（太さを点ごとに変えられる）"""
    o = sen(P, r, m); o.name = name; rad is not None and [setattr(q, "radius", max(1e-4, float(x))) for q, x in zip(o.data.splines[0].points, rad)]; return o
def yuka(col="#0B1222", z=0.0, sora_="#101A33", k=.6, r0=3.0, r1=11.0, rough=.78):
    """床（遠くは、空の下の色へとけこむ。床のはしの線が出ない）"""
    n = f"yk{col}{sora_}{r0}{k}"; m = bpy.data.materials.get(n)
    if not m:
        m = mat(n, col, rough); nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]; out = next(q for q in N if q.type == "OUTPUT_MATERIAL"); g = N.new("ShaderNodeNewGeometry"); v = N.new("ShaderNodeVectorMath"); v.operation = "LENGTH"; L.new(g.outputs["Position"], v.inputs[0]); q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs[1].default_value, q.inputs[2].default_value = r0, r1; L.new(v.outputs["Value"], q.inputs[0]); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = hx(sora_); e.inputs[1].default_value = k; x = N.new("ShaderNodeMixShader"); L.new(q.outputs[0], x.inputs[0]); L.new(b.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], out.inputs[0])
    return oku_("yuka", amimesh("yuka", [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], m), (0, 0, z))

def nakami(c, w):
    """切りぬく範囲の絵の、まん中の場所と半分の高さ（牌の大きさ1の時）"""
    X, Y, d, _ = omo(c); q = d * ((X / TW >= w[0]) & (X / TW <= w[1]) & (Y / TL >= w[2]) & (Y / TL <= w[3])); ys, xs = np.nonzero(q > .4); return (X[0, xs.min()] + X[0, xs.max()]) / 2, (Y[ys.min(), 0] + Y[ys.max(), 0]) / 2, (Y[ys.max(), 0] - Y[ys.min(), 0]) / 2
def taba_z(i): return -1.16 + .0220 * i + .055 * (i // 25)      # 100枚の束の、i 枚目の高さ（25枚ごとに、ふし）
# ---- 場面の土台 ----
T_ = {}
FELT, KUMI = "#1D7A4A", {}
def kam(t, w, el, az=0.0, k=3.2, sh=.045, fs=None):
    """t を、画面の上から約45%に置く。w＝そこの横幅・el＝見下ろす角度・az＝右へ回りこむ角度・k＝遠さ（小さいほど、遠近が強い）。字幕（71〜77%）に主役がかからない"""
    e, a = math.radians(el), math.radians(az); D_ = w * k; t = V3(t); c = t + V3((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * D_; d = bpy.data.cameras.new("c"); o = add(bpy.data.objects.new("c", d)); o.location = c; o.rotation_euler = (math.pi / 2 - e, 0, a); d.sensor_fit = "HORIZONTAL"; d.lens = 36 * k; d.clip_end = 300; d.shift_y = -sh * 16 / 9; sc.camera = o
    if fs: d.dof.use_dof = True; d.dof.focus_distance = D_; d.dof.aperture_fstop = fs
    return o
def butai(top, bot, k=.75, col=None, z=-.101, r0=3.5, r1=12.0):
    """明るい1色の背景。牌の色がうすくならないように、見たままの色（Standard）で書き出す"""
    k *= .78; col = "#" + "".join(f"{int(int((col or bot)[i:i + 2], 16) * .80):02X}" for i in (1, 3, 5)); sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sora(top, bot, k, False); return yuka(col or bot, z, bot, k, r0, r1, .85)
def matto(w, d, c=(0, 0), z=0.0, col=FELT):
    """緑のマット（ふちは、少しこい帯）。面が z"""
    m = mat("felt" + col, col, .95); b = m.node_tree.nodes["Principled BSDF"].inputs; b["Specular IOR Level"].default_value = .1; b["Sheen Weight"].default_value = .25
    box((c[0], c[1], z - .05), (w + .30, d + .30, .098), mat("feltfuchi", "#0E4A2E", .9), bev=.045); box((c[0], c[1], z - .045), (w, d, .09), m, bev=.02)
def hikari(C=(0, 0, 0), k=1.0, r=1.0):
    """左上から、あたたかい光。右から弱い光で、影をやわらげる"""
    C = V3(C); light(C + V3((-3.0, -3.4, 5.2)) * r, C, 330 * k * r * r, "#FFF0DC", 2.2 * r); light(C + V3((4.0, -2.6, 3.0)) * r, C, 70 * k * r * r, "#DCEBFF", 3.0 * r); light(C + V3((.4, 4.2, 4.2)) * r, C, 120 * k * r * r, "#FFFFFF", 2.4 * r)
def pon(t, a, d=.30):
    """0 → 1。少し行きすぎて、もどる"""
    x = cl((t - a) / d); return 0.0 if x <= 0 else 1 - (1 - x) ** 3 * math.cos(x * 4.2) if x < 1 else 1.0
def hane_(t, a, h, d=.30): x = cl((t - a) / d); return 4 * h * x * (1 - x)      # ぴょんと、はねる高さ
def nekase(c, x, y, k, q=1.0, hop=0.0, name=None, kage=0.0, yaw=0.0):
    """マットに寝た牌。q＝0 伏せ → 1 表（手前から奥へ、ひっくり返る。ふちがマットにめりこまない高さ）"""
    a = math.pi * (1 - q); h = k * (abs(math.cos(a)) * TT / 2 + abs(math.sin(a)) * TL / 2) + .003; o = tile(c, (x, y, h + hop), (a, 0, yaw), k); name and setattr(o, "name", name); return o
def tateru(c, x, y, k, yaw=0.0, z=0.0, hop=0.0, tilt=0.0, name=None):
    """マットに立った牌（表は手前。yaw＝左右へ向く角度・tilt＝後ろへたおす角度。下の角がマットにつく）"""
    d = V3((math.sin(yaw) * math.cos(tilt), -math.cos(yaw) * math.cos(tilt), math.sin(tilt))); h = k * (TL / 2 * math.cos(tilt) + TT / 2 * abs(math.sin(tilt))) + .002; o = face(c, (x, y, z + h + hop), d, k=k); name and setattr(o, "name", name); return o
def furu(c):
    """昔の牌（骨と竹）の形を、1度だけ作る"""
    n = c + "furu"
    if n not in X3._T: o = furuhai(c, (0, 0, 0)); bpy.data.objects.remove(o, do_unlink=True)
    return n
def ita(tx, p, h, col="#FFFFFF", nrm=(0, 0, 1), up=(0, 1, 0), name=None, e=.25): m = mat("ita" + col, col, .6, e); return moji(tx, V3(p), h, m, nrm, .02, False, up, name=name)
# ---- 数をならべる: 牌の絵と同じならび（牌の幅と高さを1とした場所） ----
PIN = {1: [(0, 0)], 2: [(0, .24), (0, -.24)], 3: [(-.25, .29), (0, 0), (.25, -.29)], 4: [(-.2, .24), (.2, .24), (-.2, -.24), (.2, -.24)], 5: [(-.24, .28), (.24, .28), (0, 0), (-.24, -.28), (.24, -.28)], 6: [(-.2, .31), (.2, .31), (-.2, -.02), (.2, -.02), (-.2, -.29), (.2, -.29)],
       7: [(-.28, .37), (0, .28), (.28, .19), (-.2, -.07), (.2, -.07), (-.2, -.33), (.2, -.33)], 8: [(x, y) for y in (.36, .12, -.12, -.36) for x in (-.2, .2)], 9: [(x, y) for y in (.32, 0, -.32) for x in (-.29, 0, .29)]}
SOU = {1: [(0, 0, 0)], 2: [(0, .23, 0), (0, -.23, 0)], 3: [(0, .23, 0), (-.22, -.23, 0), (.22, -.23, 0)], 4: [(-.22, .23, 0), (.22, .23, 0), (-.22, -.23, 0), (.22, -.23, 0)], 5: [(-.30, .23, 0), (.30, .23, 0), (0, 0, 0), (-.30, -.23, 0), (.30, -.23, 0)], 6: [(x, y, 0) for y in (.23, -.23) for x in (-.28, 0, .28)],
       7: [(0, .33, 0)] + [(x, y, 0) for y in (0, -.33) for x in (-.28, 0, .28)], 8: [(-.34, .23, 0), (-.13, .23, -.45), (.13, .23, .45), (.34, .23, 0), (-.34, -.23, 0), (-.13, -.23, .45), (.13, -.23, -.45), (.34, -.23, 0)], 9: [(x, y, 0) for y in (.33, 0, -.33) for x in (-.28, 0, .28)]}
Z8 = _zeni(14, [(0, .05), (1, .05)]); EX = np.eye(3)
class Okane:
    """たくさんの銭を、ためてから1つの網にする"""
    def __init__(s): s.P, s.M, s.R, s.A, s.H = [], [], [], [], []
    def add(s, p, m=EX, r=.05, atsu=1.0): s.P.append(tuple(p)); s.M.append(m); s.R.append(r); s.A.append(atsu)
    def taba(s, p, m, L, r, n=20):
        """束を1本。p＝まん中・m の z が長い向き。赤いひもが、両はしに出る"""
        for i in range(n): x = (i + .5) / n - .5; kub = .80 if i % 5 == 4 else 1.0; s.add(np.array(p) + m[:, 2] * x * L, m, r * kub, L / n / r / .1 * .86)
        s.H.append((np.array(p) - m[:, 2] * L * .57, np.array(p) + m[:, 2] * L * .57, r))
    def out(s, name, e=.05, col=DOU):
        if s.P:
            V, F = Z8; N = len(s.P); A = np.array(s.A); W_ = V[None] * np.stack([np.ones(N), np.ones(N), A], 1)[:, None]; Q = np.einsum("nij,nvj->nvi", np.array(s.M), W_) * np.array(s.R)[:, None, None] + np.array(s.P)[:, None]; G = (F[None] + (np.arange(N) * len(V))[:, None, None]).reshape(-1, 4); oku_(name, amimesh(name, Q.reshape(-1, 3), G, dou(e, col)))
        m = mat("himo", "#E0342A", .5, .25); [setattr(bou(V3(a), V3(b), r * .15, m), "name", f"{name}_h{i}") for i, (a, b, r) in enumerate(s.H)]
NEKI = lambda a=0.0: np.array([[math.cos(a), 0, -math.sin(a)], [math.sin(a), 0, math.cos(a)], [0, 1, 0]])      # z が +y（寝かせた束）。a＝左右へ回す
def narabe(suit, n, c, w, h, O, t=9.0, a=0.0, dt=.03, ochi=.5):
    """c（マットの上の点）を中心に、幅 w・高さ h の中へ、n の数だけ本物を置く。t−a 秒めで、上から落ちてくる"""
    for i in range(n):
        x = t - a - dt * i
        if x <= 0: continue
        z = ochi * (1 - cl(x / .16)) ** 1.0 * (1 - cl(x / .16)) + .035 * math.sin(math.pi * cl((x - .16) / .12)) * (x > .16)
        if suit == "p": q = PIN[n][i]; O.add((c[0] + q[0] * w, c[1] + q[1] * h, c[2] + .010 + z), EX, w * .142, 1.0)
        elif suit == "s": q = SOU[n][i]; O.taba((c[0] + q[0] * w, c[1] + q[1] * h, c[2] + w * .066 + z), NEKI(q[2]), h * .29, w * .064, 20)
        else:      # 束100本の台を、1段ずつ
            hh = w * .155
            for j in range(100): O.add((c[0] + (j % 10 - 4.5) * w * .088, c[1] + (j // 10 - 4.5) * w * .088, c[2] + hh * (i + .5) + z), EX, w * .041, hh / (w * .041) / .1 * .90)
def kumi(suit, el, az, t, t0, dt, w=3.3, K=1.72, ue=.0):
    """1〜9を3列: 左に牌・右に、その数だけの本物。t0 から dt ごとに、1 → 9 と落ちてくる"""
    O = Okane(); P = []
    for i in range(9):
        x, y = (i % 3 - 1) * 1.04, (1 - i // 3) * .93; n = i + 1; h = hane_(t, t0 + dt * i, .06, .24); nekase(f"{suit}{n}", x - .25, y, K, 1, h, f"hai{n}"); narabe(suit, n, (x + .245, y, 0), .48, .58, O, t, t0 + dt * i, .022 if suit != "m" else .05); P.append((x, y))
    O.out("okane"); return P
# ---- 場面 ----
def s_op(u=.55):
    """27枚が、手前から波のように表を向く → 引いて全部が見える → 「お金」で、その場で本物に変わる"""
    t = u * D["op"]; butai("#F8F0DE", "#EFDFC0", .9, "#DCC49A"); matto(3.45, 2.5, (0, -.15)); K = 1.34; O = Okane(); L = [(s, n) for s in "psm" for n in range(1, 10)]
    for s, n in L:
        r = "psm".index(s); x, y = (n - 5) * .355, (1 - r) * .52; a = -.22 + .075 * (9 - n) + .16 * (2 - r) + (.10 if (s, n) == ("m", 9) else 0); q = smooth((t - a) / .34); b = 2.50 + .045 * (n - 1) + .05 * r; z = cl((t - b) / .15); k = K * (1 - z) ** .6
        if z < .999: nekase(f"{s}{n}", x, y, max(.02, k), q, .12 * math.sin(math.pi * q) + .25 * z, f"{s}{n}")
        if z >= .6: narabe(s, n, (x, y, 0), .30, .40, O, t, b + .10, .008, .30)
    O.out("okane"); hikari((0, 0, 0), .8); g = smooth((t - .05) / 1.45); e = smooth((t - 2.05) / 1.6); kam((lerp(.92, 0, g) + .05 * e, lerp(-.42, 0, g), 0), lerp(lerp(1.45, 3.55, g), 3.45, e), lerp(lerp(38, 64, g), 50, e), lerp(lerp(-16, 0, g), 7, e), sh=lerp(-.055, .035, smooth((t - .9) / 1.1)))      # 始めは、題の札の下に牌が来るように、少し下げる
def s_narabi(u=.4):
    """3つの列が、上から順に（筒子 → 索子 → 萬子）、波のようにはねる"""
    t = u * D["narabi"]; butai("#F8F0DE", "#EFDFC0", .9, "#DCC49A"); matto(3.45, 2.5, (0, -.15))
    for r, s in enumerate("psm"):
        for n in range(1, 10): nekase(f"{s}{n}", (n - 5) * .355, (1 - r) * .52, 1.28, 1, hane_(t, 1.45 + .42 * r + .035 * n, .20, .34) + hane_(t, .10 + .03 * n, .05, .24), f"{s}{n}")
    hikari((0, 0, 0), .8); q = smooth((t - 1.35) / 1.3); kam((lerp(-.25, .05, smooth(t / D["narabi"])), lerp(.0, -.05, q), .05), lerp(3.0, 3.6, smooth(t / 1.6)), lerp(50, 62, smooth(t / D["narabi"])), lerp(-9, 6, u), sh=.06)
def s_pin(u=.8):
    """一筒の丸が抜けて、となりで本物の銅のコインになる（牌の絵は、そのまま残る）"""
    t = u * D["pin"]; butai("#DCE7F4", "#A9C3E0", .85, "#8FB0D4"); matto(3.0, 2.0); K = 4.3; n = V3((.10, -1, .05)).normalized(); C = V3((-.62, .15, TL * K / 2 + .01)); face("p1", C, n, k=K); top = C + n * (TT / 2 * K); B = V3((.64, -.15, .66)); q = st(t, .90, 1.63); a = math.pi * 2 * q; g = smooth((q - .12) / .7); p = top.lerp(B, q) + n * (.10 + .25 * yama1(q)); d = Matrix.Rotation(a, 3, "Z") @ n.lerp(V3((-.14, -1, .05)), q).normalized(); R0 = .082 * K; R = lerp(R0, .52, q); dai = st(t, .70, 1.15)
    m = mat("daiki", "#7A4A26", .5); box((.64, -.15, .07 - .2 * (1 - dai)), (.52, .34, .14), m, bev=.02)
    if q > .003: kiri("p1", p, d, K * R / R0, .15, tag="pin", atsu=.02, name="maru") if a < math.pi * 1.5 else zeni(p, R, d, e=.10)
    kata = st(t, .9, 1.15); hikari((0, 0, .5), 1.0); light((.3, -4.2, 1.6), (.5, 0, .7), 90, "#FFF4E0", 1.5); kam((lerp(-.40, .05, st(t, .7, 1.6)), 0, .70), lerp(lerp(1.95, 2.10, t), 2.75, st(t, .7, 1.6)), lerp(6, 12, u), lerp(-14, 8, smooth(u)))
def kyu_(P, i, t, w, el, az, e, w1, el1, az1, z=0):
    """話している1枚（i）から始めて、9つ全部 → 九へ寄る"""
    a = smooth((t - .62) / .55); x0, y0 = P[i]; x1, y1 = P[8]; kam((lerp(lerp(x0 + .06, 0, a), x1, e), lerp(lerp(y0, .02, a), y1, e), z), lerp(lerp(1.16, w, a), w1, e), lerp(el, el1, e), lerp(lerp(az + 8, az, a), az1, e))
def s_pin9(u=.5):
    """一筒〜九筒のとなりに、絵と同じならびで、その数だけのコイン → 九筒へ寄る"""
    t = u * D["pin9"]; butai("#DCE7F4", "#A9C3E0", .85, "#8FB0D4"); matto(3.35, 3.0); P = kumi("p", 62, 0, t, -.05, .135); hikari((0, 0, 0), .85); e = smooth((t - 1.55) / .75); x, y = P[8]; kyu_(P, 0, t, 3.55, 66, 0, e, 1.45, 52, -10)
TABA_K = .62; TB0 = V3((.98, -.05, 0)); TZ = lambda i: (taba_z(i) + 1.20) * TABA_K      # 束の、i 枚目の高さ（マットから）
def take(x, y, z0, z1, k=1.0):
    """青い竹（z0 から上だけ）。ふしの高さは、束のくびれと同じ"""
    if z1 - z0 < .01: return
    R = .232; f = [TZ(25 * j) - .020 for j in range(5)]; f[4] = z1; n = 44; Z = sorted({z0, z1} | {z for c in f for z in (c - .035, c - .012, c, c + .012, c + .035) if z0 < z < z1} | {z for z in np.linspace(z0, z1, 24)}); rr = [R * (1 + .10 * math.exp(-min(abs(z - c) for c in f) ** 2 / .00028) - .05 * math.exp(-min(abs(z - c) for c in f[:4]) ** 2 / .004)) for z in Z]; V = [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n), z) for z, r in zip(Z, rr) for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(Z) - 1) for i in range(n)]; oku_("take", amimesh("take", V, F, mat("take", "#4FA63C", .35, .04, coat=.3), True)); c = cyl((x, y, z1 - .004), R * .99, .008, mat("takekuchi", "#CFE0A0", .7), 44); c.name = "takekuchi"
    for j in range(1, 4):
        if f[j] > z0: o = fuchi((x, y, f[j]), R * 1.03, mat("takefushi", "#DDE8B0", .5), .010); o.name = f"fs{j}"
def hontaba(p, k, name="taba", n=100, e=.05, ato=0.0, made=9.0):
    """100枚の束（赤いひも・4つの節）。立ててある"""
    q = rng(21); P = A3([(0, 0, taba_z(i) + 1.20) for i in range(n)]); P[:, :2] += q.uniform(-.016, .016, (n, 2)); P[-5:, 2] += np.array([ato * (.20 + .17 * j) for j in range(5)]); P = P * k + np.array(p, float); mi = P[:, 2] - p[2] < made; zenis(P, mawasu(np.tile((0, 0, 1.0), (n, 1)), np.arange(n) * .37), .375 * k * q.uniform(.94, 1.03, n) * np.where(mi, 1, 0), dou(e), name, Z_NAKA, .44); red = mat("himo", "#E0342A", .5, .25); x, y, z = p
    if made < 9 and not mi.all(): return
    for j in range(1, 4): o = fuchi((x, y, z + (taba_z(25 * j) + 1.20 - .037) * k), .28 * k, red, .05 * k); o.name = f"{name}f{j}"
    himo([(x + .05 * k * math.sin(s * 5), y, z + (taba_z(99) + 1.2) * k + (.30 + 1.0 * ato) * k * s) for s in np.linspace(0, 1, 12)], .035 * k, red, name + "u"); ato < .02 and setattr(tama((x, y, z + (taba_z(99) + 1.24) * k), .075 * k, red, (1, 1, .8)), "name", name + "t")
def nisou(x=-.62, yaw=.10): return tateru("s2", x, .10, 4.3, yaw)
def s_so(u=.7):
    """二索のとなりに、絵の1本と同じ形の竹。うなずく"""
    t = u * D["so"]; butai("#FAF1DF", "#EFDDBA", .9, "#DAC195"); matto(3.0, 2.0); nisou(); t -= .62; q = pon(t, .30, .40); z = -1.7 * (1 - q); o0 = set(bpy.data.objects); q > 0 and take(0, 0, 0, TZ(99) + .03); e = add(bpy.data.objects.new("take_e", None)); [setattr(o, "parent", e) for o in set(bpy.data.objects) - o0 - {e}]; e.location = (TB0.x, TB0.y, 2.4 * (1 - st(t, .25, .55)) + hane_(t, .55, .05, .2)); w = .10 * (math.sin(t * 11) * (1 - cl((t - 1.35) / .6)) if t > 1.35 else 0); e.rotation_euler = (w, 0, 0) if False else (0, w, 0); hikari((0, 0, .5), 1.0); light((.3, -4.2, 1.6), (.5, 0, .7), 80, "#FFF4E0", 1.5); kam((.08, 0, .74), lerp(3.15, 2.85, smooth(u)), 10, lerp(16, 4, smooth(u)))
def s_taba(u=.6):
    """竹の皮が下から消えて、中から、コインの束 → 絵の1本とならべる"""
    t = u * D["taba"] - .42; butai("#FAF1DF", "#EFDDBA", .9, "#DAC195"); matto(3.0, 2.0); nisou(); zt = TZ(99) + .03; b = lerp(0, zt + .01, st(t, .15, 1.15)); hontaba(TB0, TABA_K, ato=1 - st(t, 1.15, 1.75) if b >= zt else 0.0, made=b if b < zt else 9.0)
    if b < zt: take(TB0.x, TB0.y, b, zt); o = fuchi((TB0.x, TB0.y, b + .004), .25, hik("#FFFFFF", 2.5, "sakai"), .014); o.name = "sakai"
    g = st(t, 1.95, 2.60)      # 絵の緑の1本が、牌から出てきて、束と同じ高さでならぶ（うしろの牌は、左へよけておく）
    if g > .002: c = (-.25, .25, .02, .5); cx, cy, hh = nakami("s2", c); n = V3((math.sin(.10), -math.cos(.10), 0)); s0 = V3((-.62, .10, TL * 4.3 / 2)) + n * (TT / 2 * 4.3 + .01) + V3((cx * 4.3, 0, cy * 4.3)); H_ = (zt - .02) / 2 * .92; s1 = V3((.33, -.22, H_ + .005)); kiri("s2", s0.lerp(s1, g) + V3((0, -.25 * yama1(g), 0)), n.lerp(V3((0, -1, 0)), g), lerp(4.3, H_ / hh, g), .03, waku=c, naka=True, tag="so", atsu=.022, name="bou")
    hikari((0, 0, .5), 1.0); light((.3, -4.2, 1.6), (.5, 0, .7), 80, "#FFF4E0", 1.5); a = st(t, .0, .75) * (1 - st(t, 1.75, 2.45)); kam((lerp(.08, .92, a), 0, lerp(.74, .78, a)), lerp(2.85, 1.75, a), lerp(10, 20, a), lerp(4, -12, a))
def s_so9(u=.5):
    t = u * D["so9"]; butai("#FAF1DF", "#EFDDBA", .9, "#DAC195"); matto(3.35, 3.0); P = kumi("s", 60, 12, t, -.05, .135); hikari((0, 0, 0), .85); e = smooth((t - 1.65) / .75); x, y = P[8]; kyu_(P, 1, t, 3.5, 64, -7, e, 1.45, 48, 12)
def s_man(u=.6):
    """束が10本ずつ、10列で100本 → うしろの一萬が、起き上がる"""
    t = u * D["man"]; butai("#F9E9E0", "#EBC9B8", .9, "#D5A791"); matto(3.2, 3.9, (0, .6)); O = Okane(); r, pi, L = .074, .158, .46
    for i in range(100):
        a = .02 + .105 * (i // 10) + .010 * (i % 10) + (.22 if i == 99 else 0); x = t - a
        if x <= 0: continue
        q = cl(x / .22); O.taba(((i % 10 - 4.5) * pi, (4.5 - i // 10) * pi - .55, L * .60 + .002 + .9 * (1 - q) ** 2), EX, L, r, 24)
    O.out("yama"); t > 1.9 and tateru("m1", 0, 1.50, 5.0, hop=3.6 * (1 - cl((t - 1.92) / .42) ** 2) + hane_(t, 2.34, .07, .18)); hikari((0, 0, .3), 1.05); e = smooth((t - 1.75) / .8); kam((0, lerp(-.5, .45, e), lerp(.1, .50, e)), lerp(2.15, 2.75, e), lerp(50, 27, e), lerp(-24, 6, smooth(u)), sh=lerp(.065, .095, e))
def s_man9(u=.5):
    t = u * D["man9"]; butai("#F9E9E0", "#EBC9B8", .9, "#D5A791"); matto(3.35, 3.0); P = kumi("m", 50, 0, t, -.05, .135); hikari((0, 0, 0), .85); e = smooth((t - 1.65) / .8); x, y = P[8]; kyu_(P, 1, t, 3.5, 56, 6, e, 1.6, 36, -16, .1)
def s_san(u=.9):
    """一筒とコイン・二索と束・一萬と山。言うたびに寄って、最後に引く"""
    t = u * D["san"]; butai("#E8E2F6", "#BBAEDD", .85, "#A797CF"); matto(3.9, 2.7); X_ = (-1.0, 0, 1.0); hop = [hane_(t, 2.45 + .09 * i, .16, .34) for i in range(3)]; O = Okane()
    for i, (c, x) in enumerate(zip(("p1", "s2", "m1"), X_)): tateru(c, x, .62, 3.35, hop=hop[i], name=c); ita(("1枚", "1本で100枚", "1万枚")[i], (x, -1.13, .002), (.25, .19, .25)[i], name=f"kz{i}")
    box((X_[0], -.55, .035), (.26, .18, .07), mat("daiki", "#7A4A26", .5), bev=.012); zeni((X_[0], -.55, .29), .235, (-.05, -1, .12), e=.08); hontaba((X_[1], -.55, 0), .235, "taba")
    for j in range(100): O.taba((X_[2] + (j % 10 - 4.5) * .078, -.50 + (j // 10 - 4.5) * .066, .145), EX, .23, .032, 10)
    O.out("yama"); hikari((0, 0, .3), 1.0); a, b, e = st(t, .55, 1.05), st(t, 1.15, 1.75), st(t, 2.2, 2.85); x = lerp(lerp(lerp(X_[0], X_[1], a), X_[2], b), 0, e); kam((x, -.15, .32), lerp(1.55, 3.3, e), lerp(24, 33, e), lerp(lerp(-10, 10, b), 0, e))
def s_ichi(u=.9):
    """索子の九索 → 一索へ、寄ったまま流す → 一索だけが前へ出て、8枚がいっせいに見る"""
    t = u * D["ichi"]; butai("#FBEEF0", "#F0D0D5", .9, "#DDB2B9"); matto(5.0, 4.0, (0, .2)); R = 1.75; an = lambda n: math.radians(-76 + 19 * (n - 1)); P = lambda n: V3((R * math.sin(an(n)), R * .95 * math.cos(an(n)), 0)); j = st(t, 1.45, 1.95); mi = st(t, 1.75, 2.05); G = V3((0, -1.15, 0))
    for n in range(1, 10):
        p = P(n); w0 = an(n) * -.45
        if n == 1: p = p.lerp(G, j); z = .55 * yama1(j); y_ = lerp(-w0 * -1, 0, j) + .22 * math.sin(t * 16) * st(t, 2.15, 2.3) * (1 - st(t, 2.75, 3.0)); tateru("s1", p.x, p.y, 2.2 * (1 - .07 * st(t, 2.15, 2.4)), lerp(w0, 0, j) + y_ * (t > 2.1), hop=z, name="ichi")
        else: d = G - p; yw = math.atan2(d.x, -d.y); tateru(f"s{n}", p.x, p.y, 2.2, lerp(w0, yw * .62, mi), hop=hane_(t, 1.95 + .015 * n, .10, .24), tilt=0, name=f"s{n}")
    hikari((0, 0, .3), 1.1, 1.1); q = smooth(t / 1.35) * .6 + .4 * cl(t / 1.35); a = an(1) + (an(9) - an(1)) * (1 - q); c = V3((R * math.sin(a), R * .95 * math.cos(a), .42)); e = st(t, 1.40, 2.05); kam(c.lerp(V3((.06, -1.15, .62)), e), lerp(1.6, 2.15, e), lerp(9, 19, e), lerp(math.degrees(-a) * .45 * 1.0, 0, e), k=lerp(2.2, 1.18, e))
import ichiso_shot as IS
def tori_men(x):
    """鳥が抜けている間、牌の面は白い（絵と鳥が二重に見えない）→ ならぶ時に、絵が上からもどる"""
    if x < IS.T_UKU + .04 or x > IS.T_NARABE + .62: return
    e = IS.H_["e"]; L = [o for o in e.children]; B = [o.matrix_basis @ V3(c) for o in L for c in o.bound_box]; lo, hi = [min(v[i] for v in B) for i in range(3)], [max(v[i] for v in B) for i in range(3)]; [setattr(o, "hide_render", True) for o in L]
    M = e.matrix_world.copy() @ Matrix.Translation([(a + b) / 2 for a, b in zip(lo, hi)]) @ Matrix.Diagonal([(b - a) / c for a, b, c in zip(lo, hi, (TW, TL, TT))] + [1]); o = add(bpy.data.objects.new("siro", X3.tile_mesh("z5"))); o.matrix_world = M; q = st(x, IS.T_NARABE - .02, IS.T_NARABE + .60)
    if lerp(.5, -.5, q) < .36: w = (-.5, .5, lerp(.5, -.5, q), .5); k = kiri("s1", (0, 0, 0), waku=w, e=.0, tag="modoru", atsu=.0015); k.matrix_world = M @ Matrix.Translation((0, 0, TT / 2 - .001)); X3._T.pop(f"kiri_s1_{w}_False_0.0015", None)
TORI_ZB = -.178      # 牌の下の端の高さ（測った値）。マットは、ここに敷く
def dai_(tr, x, zb):
    """鳥の足の下の、丸い木の台（牌が後ろへ下がってから、下から出る）。鳥について動く"""
    q = st(x, 1.00, 1.75)
    if tr is None or q <= .01: return
    c = tr.matrix_world @ V3((.06, .02, 0)); h = -zb; top = zb + (h - .004) * q; o = cyl((c.x, c.y, (zb - .05 + top) / 2), .34, top - zb + .05, mat("toridai", "#7A4A26", .5), 64); o.name = "toridai"
def tori_(x):
    """ichiso_shot の秒 x の絵を、この動画の背景で"""
    IS.setup(); tr = IS.shot(x); tori_men(x); bpy.context.view_layer.update(); zb = TORI_ZB; butai("#FBF4E4", "#F0E2C4", .8, "#DFCBA0", zb - .101, 4, 14); matto(6.4, 6.4, (0, -.2), zb); dai_(tr, x, zb); [light(l, (.2, 0, .6), e, "#FFFFFF", s) for l, e, s in (((-3.0, -4.6, 5.0), 420, 2.2), ((3.6, -3.0, 2.6), 120, 3), ((.6, 4.0, 4.4), 260, 2))]; c = bpy.data.cameras.new("c"); o = add(bpy.data.objects.new("c", c)); IS.cam_shot(o, x); c.shift_y = lerp(-.100, -.092, IS.es((x - 1.5) / 1.1)); c.clip_end = 100; sc.camera = o
def s_tori(u=.5): t = u * D["tori"]; tori_(.30 + t * (3.10 - .30) / D["tori"])
def s_mawaru(u=.4): tori_(float(np.interp(u * D["mawaru"], (0, .30, 4.15, D["mawaru"]), (3.10, 3.34, 7.25, 7.60))))      # その場で、ゆっくり1周（声では言わない）
# ---- 昔の牌の絵: 束 → 虫 → 鳥（形の境目までの距離を、なめらかにつなぐ） ----
GN = (210, 280); _SD = {}
def _edt(I):
    """I の、境目までの距離（px。中が −）と、いちばん近い中の点"""
    n = np.zeros_like(I); n[1:] |= I[1:] & ~I[:-1]; n[:-1] |= I[:-1] & ~I[1:]; n[:, 1:] |= I[:, 1:] & ~I[:, :-1]; n[:, :-1] |= I[:, :-1] & ~I[:, 1:]; ys, xs = np.nonzero(n); h, w = I.shape; Y, X = np.mgrid[:h, :w]; D_ = np.empty(h * w, np.float32); J = np.empty(h * w, int); yy, xx = Y.ravel(), X.ravel()
    for a in range(0, h * w, 4000): q = (yy[a:a + 4000, None] - ys[None]) ** 2 + (xx[a:a + 4000, None] - xs[None]) ** 2; j = q.argmin(1); J[a:a + 4000] = j; D_[a:a + 4000] = np.sqrt(q[np.arange(len(j)), j])
    D_, J = D_.reshape(h, w), J.reshape(h, w); return np.where(I, -D_, D_), ys[J], xs[J]
def mukashi(k):
    """絵（距離と色）を、1度だけ作る。k＝taba・mushi・tori"""
    if k in _SD: return _SD[k]
    w, h = GN; z = 4; im = Image.new("RGBA", (w * z, h * z), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R, G_, B_ = (200, 40, 30, 255), (24, 104, 52, 255), (24, 62, 120, 255); S_ = lambda *p: [v * z for v in p]
    if k == "tori": _, _, q, c = omote("s1", GN); I = q > .5; C = np.clip(c, 0, 1) ** 2.2
    else:
        if k == "taba":      # ひもに通した銭の束
            d.line(S_(105, 20, 105, 258), fill=R, width=7 * z); d.ellipse(S_(90, 14, 120, 40), outline=R, width=6 * z)
            for j in range(4):
                for i in range(6): y = 48 + 48 * j + 7.6 * i; hw = 32 - (4 if i in (0, 5) else 0); d.rounded_rectangle(S_(105 - hw, y, 105 + hw, y + 4.6), 2 * z, fill=G_ if j % 2 else B_)
            d.line(S_(105, 244, 88, 268), fill=R, width=5 * z); d.line(S_(105, 244, 122, 268), fill=R, width=5 * z)
        else:      # 虫（青蚨）: 4枚の羽・しまの腹・2本の触角
            for s in (-1, 1):
                X = lambda *p: [(105 + s * a) * z if i % 2 == 0 else a * z for i, a in enumerate(p)]
                for P in ([(12, 96), (52, 62), (86, 64), (88, 92), (60, 122), (14, 128)], [(13, 138), (52, 140), (74, 164), (64, 196), (40, 190), (14, 160)]): d.line([((105 + s * a) * z, b * z) for a, b in P + P[:1]], fill=G_, width=5 * z, joint="curve"); [d.line([((105 + s * (P[0][0] + 6)) * z, (P[0][1] + 8) * z), ((105 + s * (a * .88)) * z, (P[0][1] + 8 + (b - P[0][1] - 8) * .84) * z)], fill=G_, width=3 * z) for a, b in P[2:5]]
                d.line([((105 + s * a) * z, b * z) for a, b in ((6, 66), (16, 44), (34, 30))], fill=R, width=4 * z, joint="curve"); q = (105 + s * 34, 28); d.ellipse(S_(q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5), fill=R)
            d.ellipse(S_(91, 62, 119, 92), fill=R); d.ellipse(S_(92, 92, 118, 138), fill=B_)
            for i in range(7): hw = 15 - 1.6 * i; y = 144 + 13 * i; d.rounded_rectangle(S_(105 - hw, y, 105 + hw, y + 8), 4 * z, fill=R if i % 2 else B_)
        a = np.asarray(im.resize((w, h), Image.LANCZOS), float)[::-1] / 255; I = a[..., 3] > .5; C = a[..., :3] ** 2.2
    I = I.copy(); I[:4] = I[-4:] = False; I[:, :4] = I[:, -4:] = False; sd, yy, xx = _edt(I); _SD[k] = (sd, C[yy, xx] if k != "tori" else boka(C[yy, xx], 1)); return _SD[k]
def _nami(seed):
    q = rng(seed).randn(GN[1] + 0, GN[0]); [q := boka(q, 1) for _ in range(40)]; return q / np.abs(q).max()
def e_haru(a, b, q, p, nrm, k, name="e", zure=1.0):
    """牌の面に、a → b のとちゅう（q）の絵をはる。q のまん中あたりで、線がくずれる"""
    A, B = mukashi(a), mukashi(b) if q > 0 else mukashi(a); N = _SD.setdefault("nz", _nami(7)); s = (1 - q) * A[0] + q * B[0] + zure * 9 * N * math.sin(math.pi * q); m = np.clip((q + .35 * N * math.sin(math.pi * q) - .5) * 4 + .5, 0, 1)[..., None]; col = A[1] * (1 - m) + B[1] * m; X, Y = np.meshgrid(np.linspace(-TW / 2, TW / 2, GN[0]), np.linspace(-TL / 2, TL / 2, GN[1])); d = np.clip(.5 - s * .5, 0, 1); me = iso("mk_" + name, X * .94, Y * .94, d, .5, .004, col); del X3._T["mk_" + name]; me.materials.append(emat("mk", .05)); return muki(oku_(name, me, V3(p) + V3(nrm).normalized() * (TT / 2 * k - .002 * k), k), nrm)
def s_wake(u=.5):
    """昔の牌の、束の絵が、くずれて、虫になりかける"""
    t = u * D["wake"]; butai("#F6EEDD", "#E6D3B0", 1.0, "#D2B98C"); K = 5.6; yw = lerp(-.20, .16, smooth(u)); n = V3((math.sin(yw), -math.cos(yw), .03)).normalized(); C = V3((0, 0, TL * K / 2 + .012)); face(furu("z5"), C, n, k=K); box((0, .0, -.06), (2.0, 1.5, .12), mat("kidai", "#5A3A22", .5), bev=.03); a_, b_ = st(t, 2.55, 3.72), st(t, 4.02, 4.90); e_haru("mushi", "tori", b_, C, n, K) if t > 3.90 else e_haru("taba", "mushi", a_, C, n, K); hikari((0, 0, .8), 1.0); light((1.8, -4.5, 1.8), C, 60, "#FFF2DC", 1.2); kam((0, 0, .92), lerp(2.45, 2.0, smooth(u)), lerp(14, 6, u), lerp(10, -6, u))
KURA = ("#A8937A", "#7C6752", 1.0, "#66533F")      # 昔の牌の場面の、地の色（今の牌の場面と、はっきり分ける）
def s_mukasi(u=.8):
    """うす暗い蔵の台に、昔の牌が3枚（虫の一索・龍・鳳）。順に、明かりがつく"""
    t = u * D["mukasi"]; butai(*KURA, -.301); K = 3.5; box((0, .15, -.15), (3.5, 1.5, .30), mat("kidai", "#5A3A22", .5), bev=.03)
    for i, x in enumerate((-.98, 0, .98)):
        g = st(t, .55 + .28 * i, .95 + .28 * i); d = V3((0, -1, .0)); C = V3((x, .05, K * TL / 2 + .002 + hane_(t, .60 + .28 * i, .07, .30))); face(furu("z5"), C, d, k=K).name = f"mu{i}"
        if i == 0: e_haru("mushi", "mushi", 0, C, d, K, "emu")
        else: moji("龍鳳"[i - 1], C + d * (TT / 2 * K - .010), K * .225, mat("ryuji" + ("#C0241A", "#14693A")[i - 1], ("#C0241A", "#14693A")[i - 1], .5), d, .05, name=f"mj{i}")
        g > .01 and light((x, -1.5, 2.3), C, 26 * g, "#FFE3B0", .5)
    hikari((0, 0, .4), lerp(.42, .72, st(t, .5, 1.6))); kam((lerp(-.35, 0, st(t, .3, 2.0)), 0, .52), lerp(2.5, 3.55, st(t, .2, 2.2)), lerp(8, 13, u), lerp(-16, 7, smooth(u)))
def s_mushi(u=.6):
    """虫の一索（1870年代）。銅銭が5枚、飛んでいって、1枚ずつ、牌の前へもどってくる（青蚨の言い伝え）"""
    t = u * D["mushi"]; butai(*KURA, -.301); K = 4.6; box((0, .0, -.15), (3.0, 1.9, .30), mat("kidai", "#5A3A22", .5), bev=.03); w = .07 * math.sin(t * 11) * (st(t, .3, .6) * (1 - st(t, 1.2, 1.5)) + st(t, 5.2, 5.4)); d = V3((math.sin(w), -math.cos(w), 0)); C = V3((0, .32, K * TL / 2 + .002)); face(furu("z5"), C, d, k=K).name = "mk"; e_haru("mushi", "mushi", 0, C, d, K, "em");
    for i in range(5):
        x = (i - 2) * .40; a = st(t, 2.75 + .08 * i, 3.35 + .08 * i); b = st(t, 3.55 + .15 * i + .12 * (i == 4), 4.20 + .15 * i + .12 * (i == 4)); q = a * (1 - b); s_ = 1 if i % 2 else -1; f = TAU * (a + b); n = V3((0, -math.sin(f) * (q > .001), math.cos(f) if q > .001 else 1)).normalized()
        zeni((x + s_ * 2.6 * q, -.50 - .25 * math.sin(math.pi * q), .020 + 1.25 * q + .16 * math.sin(math.pi * q)), .155, n, e=.06)
    hikari((0, 0, .4), .72); light((1.4, -3.6, 2.4), C, 70, "#FFE3B0", 1.0); e = st(t, 2.2, 2.9); kam((0, lerp(.15, -.05, e), lerp(.74, .58, e)), lerp(lerp(2.0, 1.85, t / 2.2), 2.40, e), lerp(7, 20, e), lerp(-9, 8, smooth(u)), sh=.075)
SAN_ = ("#EEF3F5", "#CFDDE2", .9, "#B4C6CE")
def s_chun(u=.7):
    """東・南・西・北が、方角のとおりに置かれる → 4つから、まん中へ線がのびる → まん中に、中"""
    t = u * D["chun"]; butai(*SAN_); matto(7.2, 7.2); a, b = VT("chun", "東西南北", 1.6), VT("chun", "まん中", 3.2); R = 1.50
    for i, (c, na, dx, dy) in enumerate((("z1", "東", 1, 0), ("z2", "南", 0, -1), ("z3", "西", -1, 0), ("z4", "北", 0, 1))):
        q = pon(t, a + .02 + .22 * i, .24); q > .02 and nekase(c, dx * R, dy * R, 2.5 * max(.02, q), 1, .5 * (1 - cl(q)), c); l = st(t, b - .40, b + .02)
        if l > .02: P = V3((dx * (R - .62), dy * (R - .62), .05)); w = bou(P, P.lerp(V3((dx * .55, dy * .55, .05)), l), .032, mat("senC", "#F2B63C", .4, .6)); w.name = f"sen{i}"
    f = pon(t, b - .05, .30); nekase("z7", 0, 0, 3.3 * max(.02, lerp(.72, 1, f)), 1, .25 * yama1((t - b + .02) / .45), "chun"); hikari((0, 0, .3), 1.0); e = smooth(t / D["chun"]); z = smooth((t - a + .35) / .5); kam((0, lerp(0, -.05, z), 0), lerp(2.3, lerp(5.6, 5.3, e), z), lerp(54, 66, z), lerp(-9, 5, e))
def s_hatu(u=.7):
    """立った發のまわりに、銅銭が積み上がる → うしろに、お正月の赤い紙「恭喜發財」。同じ發の字"""
    t = u * D["hatu"]; butai(*SAN_); matto(7.2, 4.2); O = Okane(); a, b = VT("hatu", "お金持ち", .9), VT("hatu", "お正月", 2.7); q = st(t, b - .15, b + .30)
    hz = tateru("z6", 0, .25, 4.0, hop=hane_(t, a - .12, .10, .3)); hz.name = "hatsu"
    for j, (x, y, n) in enumerate(((-.84, .15, 15), (-.56, -.42, 8), (-1.10, -.35, 6), (.84, .15, 17), (.56, -.42, 7), (1.10, -.35, 10), (0, -.72, 4))):
        for i in range(n): k = a + .05 + .045 * i + .03 * j; w = cl((t - k) / .18); w > 0 and O.add((x + .008 * math.sin(i * 7 + j), y + .008 * math.cos(i * 5), .021 * (i + .5) + .6 * (1 - w) ** 2), EX, .175, 1.15)
    O.out("zeni")
    if q > .01:
        Z = lerp(4.2, 2.20, q); box((0, .95, Z), (3.30, .03, .98), mat("akagami", "#C4201E", .75), bev=.01).name = "beni"; [box((0, .93, Z + s_ * .44), (3.18, .02, .03), mat("kin_", "#E8B83A", .35, .2), bev=0).__setattr__("name", f"kin{s_}") for s_ in (-1, 1)]
        for i, c in enumerate("恭喜發財"): moji(c, V3((-1.17 + .78 * i, .915, Z)), .62 * (1 + .18 * (c == "發") * yama1((t - b - .45) / .5)), mat("kinji" + ("H" if c == "發" else ""), "#FFE08A" if c == "發" else "#E8B83A", .35, .9 if c == "發" else .15), (0, -1, 0), .03, name=f"kg{i}")
    hikari((0, 0, .5), 1.0); light((0, -5, 2.4), (0, .5, 1.6), 60, "#FFF2DC", 1.5); e = smooth(t / D["hatu"]); kam((0, 0, lerp(.55, 1.28, q)), lerp(2.7, 3.75, q), lerp(16, 9, q), lerp(8, -5, e), sh=.06)
def s_haku(u=.7):
    """4枚の列の、1枚がなくなる → 予備の白が、そのすき間に、すっと入る"""
    t = u * D["haku"]; butai(*SAN_); matto(7.2, 3.6); K = 2.7; a, b = VT("haku", "なくした", 1.7), VT("haku", "だから", 2.9); n = smooth((t - .55) / .5)
    for c, i in (("m1", -2), ("p5", -1), ("s7", 1), ("z1", 2)): nekase(c, i * .69, .35, K, 1, hane_(t, a + .48 + .04 * abs(i), .05, .24), f"r{i}")
    n < 1 and nekase("m5", -.0 + 3.4 * n, .35 + .9 * n, K, 1, .6 * math.sin(math.pi * n), "nai", yaw=-1.2 * n); g = st(t, a, a + .48); nekase("z5", 0, lerp(-.80, .35, g), lerp(3.3, K, g), 1, .22 * yama1(g) + .16 * yama1((t - b) / .45), "haku")
    hikari((0, 0, .2), 1.0); e = smooth(t / D["haku"]); z = st(t, b - .1, b + .5); kam((0, lerp(-.15, .20, z), 0), lerp(lerp(3.9, 3.6, e), 2.5, z), 58, lerp(-6, 4, e))
def s_jaku(u=.8):
    """孔雀・雀・麻雀 を、「雀」の字が縦にそろうように立てる → 最後に「雀」の3つが、いっしょに光る。手前に、一索の牌"""
    t = u * D["jaku"]; butai("#F3ECDD", "#E2D3B4", .9, "#CDB88E"); matto(6.4, 3.2); a, b, c, f = VT("jaku", "孔雀", .9), VT("jaku", "雀にも、麻雀の", 1.9), VT("jaku", "雀にも、麻雀の", 2.5) + .70, VT("jaku", "雀の字", 3.8); h = .74; sumi = mat("sumiJ", "#2A2A2E", .6); hi = st(t, f - .05, f + .25)
    for i, (k, t0) in enumerate((("孔", a), ("", b), ("麻", c))):
        q = pon(t, t0, .24); z = 2.36 - .82 * i
        if q <= .03: continue
        k and moji(k, V3((-.45, .45, z)), h * q, sumi, (0, -1, 0), .07, name=f"jl{i}"); aka = mat("akaJ%d" % int(hi * 8), "#C8281E", .5, .55 * int(hi * 8) / 8); moji("雀", V3((.45, .45, z)), h * q * (1 + .16 * yama1((t - f - .07 * i) / .4)), aka, (0, -1, 0), .07, name=f"jr{i}")
    if hi > .02: [bou((.45 + s_ * .47, .47, .30), (.45 + s_ * .47, .47, .30 + 2.50 * hi), .018, mat("kinJ", "#E8A82A", .4, .6)).__setattr__("name", f"waku{s_}") for s_ in (-1, 1)]
    nekase("s1", -.92, -.62, 2.3, 1, .12 * yama1((t - f) / .45), "s1j", yaw=.12); hikari((0, 0, 1.2), 1.0); light((0, -6, 2.6), (0, .4, 1.5), 70, "#FFF2DC", 1.6); e = smooth(t / D["jaku"]); kam((-.02, .2, 1.32), lerp(3.55, 3.3, e), 8, lerp(9, -4, e), sh=.05)
def s_ryu(u=.8):
    """昔の中と發が、くるっと回ると、龍と鳳"""
    t = u * D["ryu"]; butai(*KURA); K = 4.1; box((0, -.15, -.06), (3.1, 2.2, .12), mat("kidai", "#5A3A22", .5), bev=.03)
    for i, (c, s, col, x, a) in enumerate((("z7", "龍", "#C0241A", -.66, .30), ("z6", "鳳", "#14693A", .66, .75))):
        q = st(t, a, a + .70); bk = st(t, 2.05 + .0 * i, 2.45) * (1 - st(t, 2.75, 3.15)); yw = TAU * q + TAU * .5 * 0; n = V3((math.sin(yw + .06 * (1 - 2 * i)), -math.cos(yw + .06 * (1 - 2 * i)), 0)); C = V3((x, .15, TL * K / 2 + .002 + hane_(t, a + .05, .10, .6))); o = face(furu(c if q < .5 else "z5"), C, n, k=K); o.name = f"ry{i}"
        if q >= .5: moji(s, C + n * (TT / 2 * K - .010), K * .225, mat("ryuji" + col, col, .5), n, .05, name=s)
    g = st(t, 1.95, 2.35)      # 「中と發の代わり」: 元の2枚が、手前に寝て出る（くらべられる）
    for i, c in enumerate(("z7", "z6")): g > 0 and nekase(furu(c), (-.66, .66)[i], -.90, 1.9 * max(.02, g), 1, 0, f"mae{i}")
    hikari((0, 0, .5), 1.0); light((0, -5, 1.6), (0, 0, .7), 50, "#FFF2DC", 1.5); e = smooth((t - 1.6) / .9); kam((0, lerp(0, -.30, e), lerp(.66, .48, e)), lerp(2.65, 2.95, e), lerp(8, 30, e), lerp(-16, 10, smooth(u)))
# ---- 地図（Natural Earth の陸の形。world-atlas 2.0.2・ISC を、うすくした物。経度,緯度 の10倍） ----
ASIA = "1225,116 1231,113 1221,105 1219,119;1231,91 1224,97 1230,108 1236,108;1260,93 1264,80 1223,80 1238,85 1238,80 1255,90 1255,98;1211,186 1218,183 1220,183 1221,185 1223,184 1222,181 1225,171 1214,153 1219,140 1239,138 1237,129 1225,139 1226,132 1218,139 1206,138 1209,146 1201,149 1198,161 1204,161 1205,182 1206,185;1428,544 1447,488 1430,491 1425,479 1432,468 1435,468 1436,464 1434,460 1433,466 1426,467 1421,459 1418,465 1422,512 1417,523;1438,441 1447,439 1454,443 1451,439 1451,437 1453,433 1458,434 1449,430 1440,429 1434,424 1432,420 1419,426 1414,425 1410,423 1407,426 1405,426 1403,423 1407,421 1412,418 1411,418 1407,418 1404,415 1401,414 1400,416 1401,419 1398,423 1398,424 1399,426 1404,430 1404,433 1411,432 1414,433 1414,436 1416,440 1418,445 1418,447 1416,452 1417,454 1419,455 1429,447;1412,414 1415,414 1414,407 1418,403 1420,398 1420,394 1419,391 1417,390 1415,388 1415,384 1411,383 1410,381 1410,371 1407,367 1406,362 1409,357 1405,355 1404,352 1399,349 1398,350 1398,353 1401,356 1398,357 1397,354 1397,353 1397,351 1395,353 1393,353 1389,346 1388,347 1388,350 1389,350 1387,351 1386,351 1382,346 1375,347 1371,346 1373,348 1370,348 1369,347 1369,350 1368,351 1365,347 1369,344 1369,343 1363,342 1359,336 1357,335 1355,336 1351,340 1351,343 1354,346 1346,348 1342,347 1340,345 1328,343 1323,343 1321,338 1317,341 1309,340 1310,343 1314,344 1329,355 1340,355 1352,357 1353,355 1358,355 1361,358 1360,360 1361,361 1367,367 1367,372 1368,374 1373,375 1373,374 1369,371 1370,368 1372,368 1375,370 1383,372 1389,378 1394,381 1398,389 1401,396 1400,399 1397,399 1400,403 1400,407 1403,408 1404,412 1406,412 1407,408 1409,409 1411,409 1412,412 1408,411 1408,413 1409,415;1344,343 1346,342 1347,338 1344,336 1342,332 1340,334 1336,335 1333,334 1330,328 1328,328 1326,328 1327,329 1325,329 1324,331 1325,333 1324,334 1320,333 1326,337 1329,341 1332,339 1336,340 1336,342 1339,343;1312,336 1317,336 1315,333 1319,333 1318,331 1320,329 1317,325 1313,314 1311,314 1311,313 1307,310 1308,313 1307,316 1308,317 1307,317 1306,316 1306,312 1302,313 1301,314 1303,315 1303,316 1302,318 1302,320 1302,321 1304,322 1306,326 1305,327 1305,328 1302,332 1301,331 1302,329 1303,329 1303,327 1301,328 1298,326 1298,327 1297,331 1300,329 1296,332 1296,333 1298,333 1298,334 1304,336 1305,338 1307,339 1310,339;1210,226 1208,219 1207,220 1206,224 1203,225 1201,232 1201,237 1208,247 1210,250 1215,253 1219,250 1214,232;1109,200 1110,197 1106,193 1105,187 1100,184 1095,182 1087,185 1087,187 1087,193 1093,198 1092,198 1093,199 1102,201 1106,200 1107,201;800,98 815,80 797,80 804,95;1650,1300 1650,599 1637,600 1621,584 1621,579 1632,578 1628,572 1633,562 1621,561 1621,548 1601,542 1600,531 1585,530 1583,521 1568,510 1556,552 1568,578 1637,609 1636,1300 1610,1300 1609,609 1602,606 1604,1300 1599,609 1598,1300 1561,1300 1559,608 1541,595 1552,592 1513,589 1522,593 1496,598 1487,593 1426,592 1353,549 1368,546 1367,538 1377,543 1373,535 1397,543 1414,533 1408,531 1415,522 1405,508 1404,490 1385,469 1383,465 1377,458 1368,452 1361,445 1359,444 1351,435 1340,429 1332,427 1327,429 1323,429 1323,433 1319,431 1319,431 1320,433 1318,433 1312,426 1307,427 1308,425 1307,423 1302,422 1298,417 1297,409 1293,407 1285,401 1276,398 1275,394 1274,394 1274,392 1278,391 1283,387 1294,371 1294,361 1296,361 1294,355 1292,352 1285,351 1284,349 1280,350 1277,350 1276,349 1277,347 1274,348 1275,346 1273,345 1272,345 1272,348 1269,344 1268,345 1265,343 1263,347 1265,347 1265,348 1266,348 1264,348 1263,352 1266,356 1265,356 1268,359 1265,362 1265,367 1262,367 1262,368 1265,370 1268,369 1269,368 1270,369 1267,372 1268,373 1266,377 1266,378 1264,379 1261,377 1258,380 1254,377 1253,378 1250,379 1252,381 1247,381 1251,386 1256,387 1252,388 1254,393 1254,395 1248,398 1246,396 1244,400 1241,398 1237,399 1228,396 1223,394 1220,391 1217,390 1217,389 1212,387 1211,389 1217,391 1216,392 1218,394 1213,394 1213,395 1215,396 1215,398 1218,400 1223,405 1219,408 1218,410 1217,408 1212,409 1205,402 1194,398 1190,392 1183,391 1180,392 1178,391 1176,387 1177,384 1180,382 1189,380 1191,377 1190,376 1190,373 1191,372 1198,372 1199,374 1203,376 1203,377 1208,378 1216,375 1221,375 1227,374 1224,371 1225,369 1223,368 1219,370 1211,366 1208,366 1209,364 1207,364 1206,361 1204,361 1203,362 1202,362 1201,361 1203,360 1197,356 1192,350 1192,347 1203,343 1209,330 1209,327 1213,324 1214,322 1219,318 1219,317 1217,317 1214,319 1210,319 1205,321 1200,319 1207,320 1208,318 1217,313 1219,309 1214,308 1208,304 1204,304 1202,302 1205,303 1206,301 1213,303 1217,300 1221,299 1215,295 1219,296 1220,295 1219,291 1217,293 1214,291 1217,290 1215,289 1217,289 1215,286 1216,283 1213,282 1211,283 1210,280 1207,280 1208,279 1206,276 1206,274 1203,271 1201,267 1199,266 1198,268 1197,267 1196,268 1199,263 1195,261 1191,261 1193,259 1196,260 1195,256 1196,254 1192,255 1193,252 1190,252 1189,249 1186,248 1187,247 1187,246 1181,246 1180,245 1178,245 1181,242 1177,239 1176,238 1175,238 1174,236 1173,237 1171,236 1169,236 1169,235 1166,234 1167,233 1165,232 1165,229 1163,230 1159,228 1156,229 1155,227 1152,228 1149,226 1147,228 1146,225 1143,225 1143,223 1139,224 1140,225 1136,229 1136,231 1135,231 1133,229 1136,226 1135,222 1131,221 1131,222 1130,219 1128,219 1126,218 1124,220 1124,218 1123,217 1119,218 1116,216 1110,215 1106,212 1104,213 1102,209 1104,208 1103,207 1105,205 1103,203 1099,203 1099,204 1100,204 1097,209 1097,211 1099,215 1097,215 1095,217 1095,215 1091,214 1091,216 1088,216 1086,219 1085,219 1085,216 1083,217 1082,216 1078,215 1074,213 1074,211 1072,209 1067,210 1068,207 1066,205 1065,203 1060,199 1056,190 1059,185 1064,181 1091,147 1094,126 1090,113 1066,105 1066,99 1061,102 1066,96 1058,100 1062,94 1048,86 1050,101 1036,106 1026,122 1002,135 992,97 1003,80 989,80 982,84 989,117 977,166 968,174 954,157 947,159 947,165 942,160 946,176 940,193 935,194 940,194 923,208 919,223 909,226 906,236 902,218 900,225 896,218 895,223 894,217 886,221 881,216 879,224 868,203 852,198 823,166 803,157 798,103 789,96 794,92 784,91 775,81 766,89 733,165 727,198 731,218 722,223 720,212 709,207 700,212 705,230 700,229 700,1300;1486,453 1479,450 1477,450 1469,444 1472,448 1476,451 1479,452 1479,454;1462,445 1466,444 1465,444 1459,441 1456,438 1456,437 1454,437 1455,439;1283,267 1279,264 1279,263 1277,261 1276,262 1277,264 1279,266 1279,267 1281,267 1283,269 1283,268;1295,282 1294,281 1292,283 1296,285 1297,285 1297,284;1263,332 1262,333 1262,334 1267,335 1269,335 1269,333;1219,315 1213,316 1212,318 1215,318"
ME_ = lambda lo, la: V3(((lo - 122) * .82 * .1, (la - 36) * .1, 0))
def chizu():
    if "riku" not in X3._T:
        c = bpy.data.curves.new("riku", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = .05; c.bevel_depth = .006
        for r in ASIA.split(";"): P = [[float(v) / 10 for v in q.split(",")] for q in r.split(" ")]; (lambda s: (s.points.add(len(P) - 1), [setattr(q, "co", (*ME_(*p)[:2], 0, 1)) for q, p in zip(s.points, P)], setattr(s, "use_cyclic_u", True)))(c.splines.new("POLY"))
        o = add(bpy.data.objects.new("rk", c)); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o, do_unlink=True); me.name = "riku"; me.materials.clear(); me.materials.append(mat("riku", "#D9C596", .9)); X3._T["riku"] = me
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sora("#BFE3F5", "#9CCBE6", .7, False); oku_("umi", amimesh("umi", [(-40, -40, -.05), (40, -40, -.05), (40, 40, -.05), (-40, 40, -.05)], [(0, 1, 2, 3)], mat("umi", "#3E8FC0", .6))); oku_("riku", X3._T["riku"])
PEK, SHA, JPN = ME_(116.4, 39.9), ME_(121.5, 31.2), ME_(138.5, 36.2)
def jiten(p, a, col="#E75620", name="ten"):
    if a > .01: o = cyl((p.x, p.y, .062), .045 * a, .02, mat("ten" + col, col, .5, .3), 32); o.name = name
def ryuhou(k=1.0, t=0.0):
    for i, (s, col) in enumerate((("龍", "#C0241A"), ("鳳", "#14693A"))):
        K = 1.45 * max(.02, k); C = V3((PEK.x - .22 + .44 * i, PEK.y + .22, .052 + TL * K / 2 )); face(furu("z5"), C, (0, -1, .0), k=K).name = f"rh{i}"; moji(s, C + V3((0, -TT / 2 * K + .003, 0)), K * .225, mat("ryuji" + col, col, .5), (0, -1, 0), .05, name=s)
def chimei(n=3): [ita(tx, (*p[:2], .056 if tx == "中国" else -.046), h, "#4A3418" if tx == "中国" else "#FFFFFF", name=tx, e=0) for tx, p, h in (("中国", ME_(111.3, 34.3), .27), ("日本", ME_(141.5, 30.6), .26))[:n]]
def s_chizu(u=.8):
    """東アジアの地図 → 北京のあたりへ寄る。龍と鳳の牌が立つ"""
    t = u * D["chizu"]; chizu(); chimei(); g = pon(t, 1.20, .45); jiten(PEK, pon(t, .75, .3)); w = (t - .8) % .9 / .9; t > .8 and setattr(fuchi((PEK.x, PEK.y, .058), .06 + .20 * w, mat("wa", "#E75620", .5, .5), .012 * (1 - w)), "name", "wa"); ita("北京のあたり", (PEK.x - .16, PEK.y - .25, .056), .15, "#6E1802", name="pek", e=0) if t > .75 else None; g > 0 and ryuhou(g, t); hikari((0, 0, 0), .8, 1.2); e = smooth((t - .25) / 1.3); kam(V3((.25, -.15, 0)).lerp(PEK + V3((.02, -.02, .10)), e), lerp(4.1, 1.75, e), lerp(66, 40, e), lerp(0, -8, e))
def s_nihon(u=.8):
    """中・發・白が、海をこえて日本へ。龍と鳳は、大陸に残る"""
    t = u * D["nihon"]; chizu(); chimei(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.startswith("中国")]; jiten(PEK, 1); ryuhou(1.0)
    for i, c in enumerate(("z7", "z6", "z5")): q = st(t, .30, 1.25); pyon = hane_(t, 1.34 + .34 * i, .16, .30); A = SHA + V3((-.72 + .30 * i, -.22, 0)); B = JPN + V3((-.27 + .215 * i, .01 + .035 * i, 0)); K = lerp(1.08, .80, q); p = A.lerp(B, q) + V3((0, -.30 * yama1(q), 0)); face(c, (p.x, p.y, .052 + TL * K / 2 + .30 * yama1(q) + pyon), (.10 * math.sin(6 * q), -1, .0), k=K).name = c
    hikari((.8, 0, 0), .8, 1.2); e = smooth((t - .1) / 1.7); kam(V3((.05, .05, .1)).lerp(V3((.66, -.08, .12)), e), lerp(2.5, 3.1, e), lerp(42, 42, e), lerp(-8, 6, e))
def zen34(t, t0, K=1.45, g=.40):
    """マットの上に、34種類の牌が全部（上から 筒子・索子・萬子・字牌）。t0 から、左から順に、小さくはねる"""
    for r_, L in enumerate([[f"{s_}{n}" for n in range(1, 10)] for s_ in "psm"] + [[f"z{n}" for n in range(1, 8)]]):
        for i, c in enumerate(L): nekase(c, (i - (len(L) - 1) / 2) * g, 1.02 - .56 * r_, K, 1, .07 * yama1((t - t0 - .035 * i - .05 * r_) / .26), c)
def s_ima(u=.9):
    """始めの27枚と、字牌の7枚。お金も、鳥も、方角も、全部、毎日さわっている牌の中に（アガリの場面は出さない。2027-01-02 ユーザーの指定）"""
    t = u * D["ima"]; butai("#F8F0DE", "#EFDFC0", .9, "#DCC49A"); matto(7.0, 4.6); zen34(t, VT("ima", "全部", 1.2)); hikari((0, .2, 0), .95, 1.1); e = smooth(t / D["ima"]); kam((0, .18, .05), lerp(2.6, 4.3, smooth(t / 1.1)), lerp(50, 62, smooth(t / 1.1)), lerp(-10, 3, e))
def s_atume(u=.5):
    """34枚をうしろに残して、手前にスマホ（コレクションの画面。クリップで重ねる）"""
    t = u * D["atume"]; butai("#F8F0DE", "#EFDFC0", .9, "#DCC49A"); matto(7.0, 4.6); zen34(t, .3); hikari((0, .2, 0), .95, 1.1); kam((0, .18, .05), lerp(4.3, 4.1, smooth(u)), 62, 3)
def s_tamaru(u=.5):
    """同じ場所。牌が、1枚ずつはねる（手前のスマホは、クリップで重ねる）"""
    t = u * D["tamaru"]; butai("#F8F0DE", "#EFDFC0", .9, "#DCC49A"); matto(7.0, 4.6); zen34(t, .2); hikari((0, .2, 0), .95, 1.1); kam((0, .18, .05), lerp(4.1, 3.9, smooth(u)), 62, lerp(3, -3, smooth(u)))
SH = dict(op=s_op, narabi=s_narabi, pin=s_pin, pin9=s_pin9, so=s_so, taba=s_taba, so9=s_so9, man=s_man, man9=s_man9, san=s_san, ichi=s_ichi, tori=s_tori, mawaru=s_mawaru, jaku=s_jaku, wake=s_wake, mukasi=s_mukasi, mushi=s_mushi, chun=s_chun, hatu=s_hatu, haku=s_haku, ryu=s_ryu, chizu=s_chizu, nihon=s_nihon, ima=s_ima, atume=s_atume, tamaru=s_tamaru)
if __name__ == "__main__": main(SH, {})

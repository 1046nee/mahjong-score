# -*- coding: utf-8 -*-
"""「牌ができるまで」（hai3d.py）と「点棒は、なぜ読める？」（tenbo3d.py）で共通の部品: 背景・手・粒・分子・すける牌・波。土台は xmas3d.py（1＝10cm・牌は TW×TL×TT）
場面の関数は s_xxx(u)。u＝その場面の始まりからの進み（0〜1）。**同じ u なら、いつ描いても同じ形**（乱数は種を決める）"""
import os; os.environ["XMAS_LIB"] = "1"
import numpy as np
from xmas3d import *
import xmas3d as X3
from xmas3d import _mesh
if os.environ.get("KAGAKU_LIB"): sc = X3.sc = bpy.context.scene      # 人の出る場面（hitob3d.py）から部品として読む時は、場面を消さない
else: bpy.ops.wm.read_factory_settings(use_empty=True); sc = X3.sc = bpy.context.scene; X3._T.clear(); X3._MC.clear()
cl = lambda x, a=0.0, b=1.0: max(a, min(b, x)); lerp = lambda a, b, k: a + (b - a) * k; smooth = lambda k: (lambda k: k * k * (3 - 2 * k))(cl(k))
def koma_(P, Q, q):
    """物理の計算の q コマ目（小数でよい）の、場所と向き。コマの間をつなぐ（整数のコマだけを使うと、動きが刻む）"""
    from mathutils import Quaternion
    a = min(len(P) - 2, int(max(0, q))); w = max(0.0, min(1.0, q - a)); return P[a] * (1 - w) + P[a + 1] * w, [Quaternion([float(v) for v in x]).slerp(Quaternion([float(v) for v in y]), w) for x, y in zip(Q[a], Q[a + 1])]
def nazuke(e, tag):
    """部品の集まり e に、決まった名前を付ける（出たり消えたりする物がある場面で、動きの検査が、となりの物と取りちがえない）"""
    if e: e.name = tag; [setattr(c, "name", f"{tag}_{k}") for k, c in enumerate(sorted(e.children, key=lambda c: c.name))]
    return e
_BU = {}
def butsuri(f, n="", kai=1):
    """物理の計算の npz（pos<n>・rot<n>）を読んで、1コマごとの細かい震えをならす（前後2コマの重み 1・4・6・4・1 を kai 回。落ちる・転がる動きは変わらない）。1度だけ計算する"""
    if (f, n) not in _BU:
        Z = np.load(f); P, Q = Z["pos" + n].astype(float), Z["rot" + n].astype(float).copy()
        for i in range(1, len(Q)): Q[i][(Q[i] * Q[i - 1]).sum(-1) < 0] *= -1      # 同じ向きの、符号ちがいをそろえる
        def na(A): B = np.concatenate([A[:1], A[:1], A, A[-1:], A[-1:]]); return sum(w * B[k:len(A) + k] for k, w in enumerate((1, 4, 6, 4, 1))) / 16
        for _ in range(kai): P, Q = na(P), na(Q)
        _BU[f, n] = (P, Q / np.linalg.norm(Q, axis=-1, keepdims=True), {k: Z[k] for k in Z.files if not k.startswith(("pos", "rot"))})
    return _BU[f, n]
def room(c="#0E5B69", c2="#0A2F3A", k=.55, floor=None, z=0.0, rough=.45):
    """背景: 奥へ丸く立ち上がる1色の床と、上へ暗くなる空"""
    sora(c2, c, k, False)
    if floor:
        P = [(-14, z)] + [(6 + 5 * math.sin(a), z + 5 - 5 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 14)] + [(11, z + 16)]; V = [(x, y, h) for y, h in P for x in (-22, 22)]; me = bpy.data.meshes.new("f"); me.from_pydata(V, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)]); me.materials.append(mat("yuka" + floor, floor, rough)); [setattr(p, "use_smooth", True) for p in me.polygons]; add(bpy.data.objects.new("f", me))
def lights(k=1.0, warm="#FFE2B8", cool="#BFE6FF"): light((-4, -5, 6), (0, 0, .8), 520 * k, warm, 2.6); light((4.6, -4, 3), (0, 0, .8), 260 * k, cool, 2.2); light((1, 5, 5), (0, 0, 1), 300 * k, "#FFFFFF", 2)
def tsubu(P, r, m, seg=8, ids=None):
    """たくさんの粒（1つの網の頂点に、玉を並べる。何万粒でも軽い）。ids＝粒の番号（端まで流れて、また出てくる粒は、別の番号に。動きの検査が、飛びとまちがえない）"""
    me = bpy.data.meshes.new("pts"); me.from_pydata([tuple(p) for p in P], [], []); o = add(bpy.data.objects.new("pts", me)); o["ids"] = [int(i) for i in ids] if ids else []; b = ball((0, 0, 0), r, m, seg); b.name = "tsubu_tama"; b.parent = o; o.instance_type = "VERTS"; return o
def glass(name="gl", col="#EAF6F4", a=.86, rough=.05):
    m = mat(name, col, rough); b = m.node_tree.nodes["Principled BSDF"].inputs; b["Transmission Weight"].default_value = a; b["IOR"].default_value = 1.12; return m
def nuri(c, m, key):
    """牌の形のまま、全部を1つの材質にする（色を入れる前の牌・すける牌）"""
    k = c + key
    if k not in X3._T: q = X3.tile_mesh(c).copy(); [q.materials.__setitem__(i, m) for i in range(len(q.materials))]; X3._T[k] = q
    return k
def nuri_se(c, m, key):
    """背の色は残して、表と横だけを1つの材質にする（背中を付けたあと・色を入れる前の牌）"""
    k = c + key
    if k not in X3._T: q = X3.tile_mesh(c).copy(); [q.materials.__setitem__(i, m) for i in range(len(q.materials)) if not q.materials[i].name.startswith("back")]; X3._T[k] = q
    return k
def cut(c, co, no, key):
    """牌の一部だけ（co を通り no の向きの側を捨てる）。切り口はふさぐ"""
    import bmesh; k = c + "cut" + key
    if k not in X3._T:
        q = X3.tile_mesh(c).copy(); bm = bmesh.new(); bm.from_mesh(q); g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True); bm.to_mesh(q); bm.free(); X3._T[k] = q
    return k
def omote(c, n=(330, 440)):
    """牌の表の絵（正面から見た濃さ。0＝白い地・1＝絵）。assets/tiles3d の glb の表の絵から読む"""
    me = X3.tile_mesh(c); uv = me.uv_layers.active.data; k = next(i for i, m in enumerate(me.materials) if m.name.startswith("face_")); im = next(q.image for q in me.materials[k].node_tree.nodes if q.type == "TEX_IMAGE" and any(l.to_socket.name == "Base Color" for l in q.outputs[0].links)); w, h = im.size; px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
    A = np.array([(*me.vertices[me.loops[l].vertex_index].co[:2], 1) for p in me.polygons if p.material_index == k and p.normal.z > .98 for l in p.loop_indices]); B = np.array([uv[l].uv[:] for p in me.polygons if p.material_index == k and p.normal.z > .98 for l in p.loop_indices]); T = np.linalg.lstsq(A, B, rcond=None)[0]
    X, Y = np.meshgrid(np.linspace(-TW / 2, TW / 2, n[0]), np.linspace(-TL / 2, TL / 2, n[1])); U = np.stack([X, Y, np.ones_like(X)], -1) @ T; c_ = px[np.clip((U[..., 1] % 1 * h).astype(int), 0, h - 1), np.clip((U[..., 0] % 1 * w).astype(int), 0, w - 1), :3]; d = np.clip((np.median(c_.reshape(-1, 3), 0).mean() - c_.min(-1)) / .25, 0, 1); e = (np.abs(X) > TW * .42) | (np.abs(Y) > TL * .43); d[e] = 0; return X, Y, d, c_
def mizo(c, k, m, fuka=.010, nuru=0.0, se=None, at=(0, 0, 0), n=(330, 440)):
    """表に、絵の形の本物のみぞがある牌（寝かせた形。底は z=0）。nuru＝左から何割まで色が入ったか・se＝背の材質（付けると、下の45%が背の色）・at＝置く所・n＝網の細かさ"""
    X, Y, d, col = omote(c, n)
    for _ in range(2): d = (d + np.roll(d, 1, 0) + np.roll(d, -1, 0) + np.roll(d, 1, 1) + np.roll(d, -1, 1)) / 5
    iro = nuru > 0 and (X / TW + .5) < nuru; h, w = d.shape; r = .035; ex = np.clip(np.abs(X) - (TW / 2 - r), 0, None); ey = np.clip(np.abs(Y) - (TL / 2 - r), 0, None); q = np.minimum(np.hypot(ex, ey), r); Z = TT - (r - np.sqrt(np.maximum(r * r - q * q, 0))) - fuka * d * (1 - .55 * iro if nuru > 0 else 1); V = np.stack([X, Y, Z], -1).reshape(-1, 3) * k; I = np.arange(h * w).reshape(h, w); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); F = F[(np.hypot(ex, ey).ravel()[F] <= r * 1.03).all(1)]
    me = bpy.data.meshes.new("mizo"); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(m); me.shade_smooth(); o = add(bpy.data.objects.new("mizo", me)); L = [(sx * (TW / 2 - r) + r * math.cos(a), sy * (TL / 2 - r) + r * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, math.pi * 1.5)) for a in np.linspace(a0, a0 + math.pi / 2, 12)]; n_ = len(L); zs = (0, TT - r) if se is None else (0, TT * .45, TT - r); mb = bpy.data.meshes.new("gawa"); mb.from_pydata([(x * k, y * k, z * k) for z in zs for x, y in L], [], [(q + j * n_, (q + 1) % n_ + j * n_, (q + 1) % n_ + (j + 1) * n_, q + (j + 1) * n_) for j in range(len(zs) - 1) for q in range(n_)]); mb.materials.append(m); se and mb.materials.append(se); mb.shade_smooth(); [setattr(f_, "material_index", 1) for f_ in mb.polygons[:n_]] if se else None; og = add(bpy.data.objects.new("gawa", mb)); o.location = og.location = at      # 横の面
    if nuru > 0:
        ca = me.color_attributes.new("iro", "FLOAT_COLOR", "POINT"); base = np.array(hx("#F3EFE4")[:3]); C = np.where((iro & (d > .3))[..., None], col ** 1.0, base); ca.data.foreach_set("color", np.concatenate([C, np.ones((h, w, 1))], -1).astype(np.float32).ravel()); mm = mat("mizoiro", "#F3EFE4", .25, coat=.4); nt = mm.node_tree; q = nt.nodes.new("ShaderNodeVertexColor"); q.layer_name = "iro"; nt.links.new(q.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); me.materials[0] = mm
    return o
SKIN = "#F2C39B"
def te(p, k=1.0, yaw=0.0, pinch=False):
    """手（**指は作らない、丸い手**。2026-12-26 ユーザーの指定）。pinch＝上から、つまむ形"""
    e = add(bpy.data.objects.new("te", None)); m = mat("hada", SKIN, .55, sss=.15); s = mat("sode", "#177083", .8)
    if pinch: tama((-.02, -.05, -.10), .27, m, (1, .92, 1.08), e); bou((0, .02, .12), (.25, .25, .95), .17, s, .21, e); bou((.245, .245, .93), (1.05, 1.05, 3.6), .21, s, .24, e)
    else: tama((0, -.04, -.09), .36, m, (1.05, 1.0, .42), e); bou((0, .24, -.10), (.0, 1.3, -.25), .20, s, .24, e)
    e.location = p; e.scale = (k,) * 3; e.rotation_euler = (0, 0, yaw); return e
SODE = ("#177083", "#D9A72E", "#8A5AA8", "#4E9A5A")      # 4人の袖
def te2(p, yaw=0.0, k=1.0, col=SODE[0], side=1, pitch=0.0, nagasa=1.6, agaru=.35):
    """上から物にそえる手（指は作らない、丸い手。yaw＝0 で -y へのびる）。side は、前の形との互換のため"""
    e = add(bpy.data.objects.new("te2", None)); m = mat("hada", SKIN, .55, sss=.15); s = mat("sode" + col, col, .8); tama((0, -.10, -.01), .34, m, (.98, 1.06, .74), e)
    bou((0, .20, .01), (0, .20 + nagasa, .01 + agaru), .20, s, .26, e); tama((0, .22, .012), .21, s, (1, .5, 1), e); e.location = p; e.scale = (k,) * 3; e.rotation_euler = (pitch, 0, yaw); return e
def furuhai(c, p, rot=(0, 0, 0), k=1.0):
    """昔の牌（表は骨・背は竹）"""
    n = c + "furu"
    if n not in X3._T:
        q = X3.tile_mesh(c).copy()
        for i, m in enumerate(q.materials):
            if m.name.startswith("back"): q.materials[i] = mat("furutake", "#B9803A", .5)
            elif m.name.startswith("ivory"): q.materials[i] = mat("furuhone", "#E8DAB4", .5, sss=.1)
        X3._T[n] = q
    return tile(n, p, rot, k)
# ---- 分子（球と棒）: C＝こい灰・O＝赤・N＝青・H＝白
ATOM = dict(C=("#39434D", .15), O=("#E0402F", .145), N=("#2F78E0", .145), H=("#F4F4EE", .095))
UREA = ([("C", (0, 0, 0)), ("O", (0, 0, .34)), ("N", (-.31, 0, -.17)), ("N", (.31, 0, -.17)), ("H", (-.53, 0, -.03)), ("H", (-.33, 0, -.42)), ("H", (.53, 0, -.03)), ("H", (.33, 0, -.42))], [(0, 1), (0, 2), (0, 3), (2, 4), (2, 5), (3, 6), (3, 7)])
FORM = ([("C", (0, 0, 0)), ("O", (0, 0, .34)), ("H", (-.24, 0, -.15)), ("H", (.24, 0, -.15))], [(0, 1), (0, 2), (0, 3)])
def bunshi(M, p, rot=(0, 0, 0), k=1.0):
    e = add(bpy.data.objects.new("mol", None)); r = mat("ude", "#C9D2D6", .3); [tama(q, ATOM[a][1], mat("at" + a, ATOM[a][0], .22, coat=.5), (1, 1, 1), e) for a, q in M[0]]; [bou(M[0][a][1], M[0][b][1], .045, r, None, e) for a, b in M[1]]; e.location = p; e.rotation_euler = rot; e.scale = (k,) * 3; return e
def yuge(x, y, z, u, h=1.6, r=.030, seed=0, col="#FFE6CC"):
    """湯気: 下は細く濃く、上へ行くほど、うすく消えていく（太いひもに見せない）"""
    m = glass("yuge_" + col, col, .0, .9); b = m.node_tree.nodes["Principled BSDF"].inputs; b["Alpha"].default_value = .30; b["Emission Color"].default_value = hx(col); b["Emission Strength"].default_value = .25; P = [(x + (.03 + .10 * i / 24) * math.sin(i * .30 - u * 7 + seed), y, z + h * i / 24) for i in range(25)]; o = sen(P, r, m); [setattr(p, "radius", max(.02, math.sin(math.pi * min(1, (i + 1) / 9) / 2) * (1 - i / 24) ** 1.1)) for i, p in enumerate(o.data.splines[0].points)]; return o
def sen(P, r, m, closed=False):
    """なめらかな線（管）"""
    c = bpy.data.curves.new("sen", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3; s = c.splines.new("POLY"); s.points.add(len(P) - 1); [setattr(q, "co", (*p, 1)) for q, p in zip(s.points, P)]; s.use_cyclic_u = closed; c.materials.append(m); return add(bpy.data.objects.new("sen", c))
def jiba(p, k=1.0, col="#7FE3FF", n=3, up=(0, 0, 1), axis=(0, 0, 0)):
    """磁石のまわりの、力の線（左右に輪が広がる。極の名前は出さない）"""
    m = mat("jiba" + col, col, .5, 3.0)
    for i in range(n):
        R = .20 * (i + 1) * k
        for s in (-1, 1): q = sen([(s * R * .95 * math.sin(a) ** 2 * math.sin(a), 0, R * 1.1 * math.sin(a) ** 2 * math.cos(a) * 1.25) for a in np.linspace(.12, math.pi - .12, 40)], .0045 * k, m); q.location = p; q.rotation_euler = axis
def fuchi(p, r, m, tube=.02, n=60, rot=(0, 0, 0)): o = sen([(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), 0) for i in range(n)], tube, m, True); o.location = p; o.rotation_euler = rot; return o
def kemuri(n, box_, seed=2, r=(.12, .3), col="#FFFFFF"):
    rd = random.Random(seed); m = glass("kemu", col, .0); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .10; [tama([rd.uniform(*b) for b in box_], rd.uniform(*r), m) for _ in range(n)]
def kesu():
    """前のコマの物を全部消す。使わなくなった形・線も捨てる（牌の形 X3._T は残す）"""
    [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]; X3._MC.clear(); sutesu()
def sutesu():
    [bpy.data.worlds.remove(w) for w in [w for w in bpy.data.worlds if w != sc.world and w.name.startswith("W")]]; no = {m.name for m in X3._T.values()}
    [bpy.data.meshes.remove(m) for m in [m for m in bpy.data.meshes if m.users == 0 and m.name not in no and not m.name.startswith("wa0")]]; [bpy.data.curves.remove(c) for c in [c for c in bpy.data.curves if c.users == 0]]; [bpy.data.lights.remove(l) for l in [l for l in bpy.data.lights if l.users == 0]]
# ---- 動き（毎秒30コマ。場面 k の進み u＝0〜1 の形を作る関数 F(k, u) があれば、どの動画でも同じ道具で描ける）----
def komawari(TL, keys, part="0/1", only=""):
    """[(コマ, 場面, u)]。続いた12コマのかたまりで分ける。only＝描く場面（カンマ）"""
    i, m = map(int, part.split("/")); R = []
    for f in range(int(TL[-1]["t"][1] * 30)):
        s = next((s for s in TL if f / 30 < s["t"][1] - 1e-6), TL[-1])
        if s["key"] in keys and (not only or s["key"] in only.split(",")): R.append((f, s["key"], cl((f / 30 - s["t"][0]) / (s["t"][1] - s["t"][0]))))
    t = int(arg("--tobi", "1")); return [q for n, q in enumerate(R) if (n // 12) % m == i and q[0] % t == 0 and q[0] >= int(arg("--fkara", "0"))]      # --tobi 2 … 荒い見本（2コマごと）
KIRI = {}      # 場面の中で、絵を切りかえる所 {場面: 割合、または (割合, 割合, …)}（わざと切るので、検査では別の場面として見る）
def ugokasu(F, keys, info=None):
    """--tl <daihon.retime の表> のとおりに、コマ f0000.png を描く（--part 0/4・--only 場面）。--yure <npz> … 絵は描かずに、全部の物の画面の中の場所を記録する（kg_yure.py が見る）。info()＝コマの横の .json に残す物（人の顔の場所。ふきだしを出す）"""
    import json; TL = json.load(open(arg("--tl", ""), encoding="utf-8")); L = komawari(TL, keys, arg("--part", "0/1"), arg("--only", "")); yu = arg("--yure", ""); K = []
    for f, k, u in L:
        fp = os.path.join(OUT, f"f{f:04d}.png")
        if not yu and os.path.exists(fp): continue
        t0 = time.time(); F(k, u)
        if yu: K.append((f, k + "'" * (sum(u >= x for x in (KIRI[k] if isinstance(KIRI[k], (list, tuple)) else (KIRI[k],))) if k in KIRI else 0), atena())); continue
        d = dict(info()) if info else {}; fu = fuda_(k, u)
        if fu: d["fuda3d"] = fu
        if d: json.dump(d, open(fp[:-4] + ".json", "w"), ensure_ascii=False)
        sc.render.filepath = fp[:-4] + "_.png"; bpy.ops.render.render(write_still=True); os.replace(fp[:-4] + "_.png", fp); print("KOMA", f, k, round(time.time() - t0, 1), flush=True)
    if yu: import pickle; pickle.dump(K, open(yu, "wb")); print("KIROKU", len(K))
FUDA = {}      # 部品の名札 {場面: [(字, 世界の座標, 出る割合[, 消える割合])]}。動画のプログラムが入れると、コマの横の json の fuda3d に、画面の中の場所（0〜1。左上が 0,0）と濃さで入る
def fuda_(k, u):
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); L = {}
    for n, q in enumerate(FUDA.get(k, [])):
        a = min(cl((u - q[2]) / .04), cl((q[3] - u) / .04) if len(q) > 3 else 1); v = wc(sc, sc.camera, V3(q[1]))
        if a > 0 and 0 < v.x < 1 and 0 < v.y < 1: L[q[0] + "\u200b" * n] = [round(v.x, 4), round(1 - v.y, 4), round(a, 2)]      # 同じ字が2つあっても、別々に出す
    J = list(L)
    for i, p in enumerate(J):      # 近くに次の札が出たら、前の札は消える（重ならないように）
        for q in J[i + 1:]:
            if abs(L[p][0] - L[q][0]) < .35 and abs(L[p][1] - L[q][1]) < .05: L[p][2] = round(L[p][2] * (1 - L[q][2]), 2)
    return L
def atena():
    """全部の物の、画面の中の場所（幅1080の px）。粒の集まりは、20個だけ見る"""
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); o_ = {}; c = sc.camera; R_ = c.matrix_world.to_3x3().col[0].normalized()      # カメラの右向き
    for o in sc.objects:
        if o.type not in ("MESH", "CURVE", "FONT") or o.hide_render: continue
        ids = list(o["ids"]) if o.instance_type == "VERTS" and o.get("ids") else None; tb = o.instance_type == "VERTS" and (ids or len(o.data.vertices) > 20); J = [j for j, i in enumerate(ids) if i % 1000 % 3 == 0] if ids else [int(j * (len(o.data.vertices) - 1) / 19) for j in range(20)] if tb else (); P = [o.matrix_world @ V3(o.data.vertices[j].co) for j in J] if tb else [sum((o.matrix_world @ V3(b) for b in o.bound_box), V3()) / 8]
        rr = max((o.matrix_world @ V3(b) - P[0]).length for b in o.bound_box) if len(P) == 1 else 1
        for j, p in enumerate(P):
            v = wc(sc, c, p)
            q = 99 if len(P) > 1 else 2 * abs(wc(sc, c, p + R_ * rr).x - v.x) * 1080      # 画面の中の大きさ（px）
            if v.z > 0 and -.2 < v.x < 1.2 and -.2 < v.y < 1.2 and q > 3: o_[o.name, ids[J[j]] if ids else j] = (v.x * 1080, (1 - v.y) * 1920, q)      # 3px より小さい物は見えないので見ない
    return o_
def main(SH, EXPO):
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(arg("--samples", "24")); sc.cycles.use_denoising = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.resolution_x, sc.render.resolution_y = map(int, arg("--size", "360x640").split("x"))
    if arg("--tl", ""): return ugokasu(lambda k, u: (kesu(), SH[k](u), setattr(sc.view_settings, "exposure", EXPO.get(k, 0))), SH)
    for nm in arg("--shots", ",".join(SH)).split(","):
        t0 = time.time(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]; X3._MC.clear(); n_, u = (nm.split("@") + [None])[:2]; SH[n_](float(u) if u else SH[n_].__defaults__[0]); sc.view_settings.exposure = EXPO.get(n_, 0); sc.render.filepath = os.path.join(OUT, (nm.replace("@", "_") if "--tag" in sys.argv else n_) + ".png"); bpy.ops.render.render(write_still=True); print("SHOT", n_, round(time.time() - t0), flush=True)

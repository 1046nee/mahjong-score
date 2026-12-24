# -*- coding: utf-8 -*-
"""**同じ秒は、いつ・どの順に・どの機械で描いても、同じ絵になるか**を確かめる（2026-12-24。雀荘の本番で、店の奥の人が1コマごとに左右へ動いた事故から）。
場面のファイルの終わり（コマを描く直前）で呼ぶ:  from onaji import onaji; onaji(lambda f: …そのコマの形にする…, コマの一覧, OUT)
  書き出しの命令に  --onaji 12   を付けると、絵は描かずに、12コマおきに
    1回目: 前から順に形を作り、全部の物の場所・向き・出す/出さない・カメラ・明かり・字・材質の値を覚える
    2回目: ばらばらの順（後ろの場面のあとに前の場面、など）で、もう1度作り、1回目とくらべる
  1つでもちがえば、物の名前・コマ・ずれた量を出して、終わりの印を 1 にする（＝描いてはいけない）
直し方: 毎コマの形を作る関数の**いちばん最初**で、reset() を呼ぶ（始めの形を snapshot() で覚えておき、動いた物だけ戻す）"""
import json, os, pickle, random, sys, time
import numpy as np
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector
_VAL = (int, float, str, bool, tuple, type(None)); _MU = (Vector, Euler, Quaternion)
def _val(m):
    """材質の、動かすことのある値（光の強さ・透け・まぜる割合・色）"""
    if not m or not m.node_tree: return ()
    o = []
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED": o += [round(float(n.inputs[k].default_value), 4) for k in ("Emission Strength", "Alpha", "Metallic", "Roughness") if k in n.inputs] + [round(v, 4) for v in n.inputs["Base Color"].default_value] + [round(v, 4) for v in n.inputs["Emission Color"].default_value]
        elif n.type in ("MIX_SHADER", "VALUE", "MIX_RGB"): o += [round(float(n.inputs[0].default_value), 4)] if n.inputs else [round(float(n.outputs[0].default_value), 4)]
        elif n.type == "EMISSION": o += [round(float(n.inputs["Strength"].default_value), 4)] + [round(v, 4) for v in n.inputs["Color"].default_value]
        elif n.type == "TEX_IMAGE": o += [n.image.name if n.image else ""]
    return tuple(o)
def state(mats=True):
    """今の形。{名前: (出すか, 4×4の場所と向き, 形の中身の印)}"""
    bpy.context.view_layer.update(); S = {}; seen = {}
    for o in bpy.data.objects:
        if o.type == "EMPTY": continue
        if o.hide_render: S[o.name] = (False, None, None); continue
        M = np.array(o.matrix_world, np.float64); d = o.data; k = d.name
        if k not in seen:
            if o.type == "FONT": seen[k] = (d.body, round(d.size, 5))
            elif o.type == "CURVE": seen[k] = tuple(round(float(sum(p.co[c] * (i + 1) for i, p in enumerate(sp.points))), 3) for sp in d.splines for c in range(3)) + (round(d.bevel_depth, 5), round(d.bevel_factor_end, 4))
            elif o.type == "LIGHT": seen[k] = (round(d.energy, 3), *[round(v, 3) for v in d.color])
            elif o.type == "CAMERA": seen[k] = (round(d.lens, 4), round(d.shift_x, 5), round(d.shift_y, 5), round(d.dof.focus_distance, 3))
            elif o.type == "MESH":
                n = len(d.vertices); seen[k] = (n, *[round(v, 4) for i in {0, n // 3, n // 2, n - 1} for v in d.vertices[i].co]) if n else (0,)      # 形の変わる物は、頭・途中・終わりの点も動く（全部の点を見ると、1コマに数秒かかる）
            else: seen[k] = ()
        S[o.name] = (True, M, (k, seen[k], tuple(s.material.name if s.material else "" for s in o.material_slots)))
    if mats: S["*材質"] = (True, None, {m.name: _val(m) for m in bpy.data.materials})
    w = bpy.context.scene.world
    if w and w.node_tree: S["*空"] = (True, None, tuple(round(float(v), 4) for n in w.node_tree.nodes if n.type == "BACKGROUND" for v in (*n.inputs[0].default_value, n.inputs[1].default_value)))
    return S
def diff(a, b, tol=2e-4):
    """ちがう物の一覧 [(名前, 何が, 量), …]"""
    o = []
    for n in a.keys() | b.keys():
        if n not in a or n not in b: o.append((n, "ある/ない", 1)); continue
        (h, M, x), (h2, M2, x2) = a[n], b[n]
        if h != h2: o.append((n, "出す/出さない", 1)); continue
        if not h: continue
        if M is not None:
            e = float(np.abs(M - M2).max())
            if e > tol: o.append((n, "場所・向き", round(float(np.abs(M[:3, 3] - M2[:3, 3]).max()), 4) or round(e, 4)))
        if x != x2:
            if n == "*材質": o += [("材質 " + k, "値", 1) for k in x if x[k] != x2.get(k)]
            else: o.append((n, "中身（形・字・材質・明かり）", 1))
    return o
def onaji(pose, frames, out=None, step=12, seed=5, orders=1, name=lambda f: "", ref=""):
    """frames＝描くコマの番号（秒）の一覧。step おきに調べる。返すのは、ちがいの一覧（空ならよい）。
    ref＝別に動かした時の onaji.pkl。渡すと、**別のプログラム（別の機械）で作った形**ともくらべる（手分けして描くと、機械のちがいが、つなぎ目のずれになる）"""
    F = sorted(set(frames)); F = F[::step] + [F[-1]]; t0 = time.time(); A = {}; bad = {}; print("物の数", len(bpy.data.objects), "・調べるコマ", len(F), flush=True); old = pickle.load(open(ref, "rb")) if ref else {}
    if old: F = [f for f in F if f in old]; random.Random(seed + 9).shuffle(F)
    for f in F:
        pose(f); A[f] = state()
        for n, w, e in diff(old[f], A[f]) if old else (): b = bad.setdefault((n, "別のプログラムと: " + w), [0, 0, []]); b[0] += 1; b[1] = max(b[1], e); b[2].append(f)
    if out and not old: pickle.dump(A, open(os.path.join(out, "onaji.pkl"), "wb"))
    t1 = time.time()
    for q in range(orders):
        L = F[:]; random.Random(seed + q).shuffle(L)
        for f in L:
            pose(f)
            for n, w, e in diff(A[f], state()): b = bad.setdefault((n, w), [0, 0, []]); b[0] += 1; b[1] = max(b[1], e); b[2].append(f)
    print(f"同じ絵になるか: {len(F)}コマ×{1 + orders}回・{t1 - t0:.0f}＋{time.time() - t1:.0f}秒", "→ 全部同じ ○" if not bad else f"→ ちがう物が {len(bad)}こ ×")
    for (n, w), (c, e, fs) in sorted(bad.items(), key=lambda x: -x[1][0])[:80]: print(f"  × {n}（{w}）{c}コマ・最大 {e}  コマ {fs[:6]} {name(fs[0])}")
    if out: json.dump([[n, w, c, e, fs] for (n, w), (c, e, fs) in bad.items()], open(os.path.join(out, "onaji.json"), "w"), ensure_ascii=False)
    sys.stdout.flush(); return bad
# ---------------- 手・足・顔の向きの切り替わりを、なめらかに ----------------
def nameraka(pose, people, seg, set_limb, pose_body, k30=3, skip=lambda nm, u: ()):
    """「何秒になったら手を上げる」と**パッと切り替える作りの場面**を、そのまま、なめらかな動きにする。前後 k30 コマ（30コマ/秒。3＝前後0.1秒）の瞬間の形を**1コマおきに**作って、体の場所と向き・手・足・顔の向きを平均する（真ん中ほど重い）。場面の切れ目（seg(t)＝(始め, 終わり)）はまたがない。時刻だけで決まるので、描く順には左右されない。
    間は必ず1コマ（1/30秒）にする: ほかの細かさにすると、切り替わりが何コマかに1回だけ2段ぶん進んで、かえって刻みになる（2026-12-24、0.0233秒おきにしたら1か所→8か所に増えた）。k30 は数か、場面の始めの秒から決める関数（拍手や手をふる速い動きは3のまま・大きく切り替わる場面だけ6）
    skip(場面, 頭からの秒)＝平均しない人（牌などを持っている手は、物とずれる）"""
    P_ = {k: p for k, p in people.items() if "body" in p and "R" in p["body"]}
    def get(p): B = p["body"]; h = B["head"].rotation_euler; ro = p["root"]; c = ro.rotation_euler[2]; return [ro.location[:], (__import__("math").cos(c), __import__("math").sin(c), 0), B["R"]["hand"].location[:], B["L"]["hand"].location[:], h[:]] + [v for th_, sh_, so_, _, _ in p.get("legs", ()) for v in ((th_.matrix_basis @ Vector((0, 0, .5)))[:], (so_.location - Vector((0, .04, 0)))[:], so_.rotation_euler[:])]
    def g(t):
        a, b = seg(t); A = None; W = 0; h = k30(a) if callable(k30) else k30
        for q in [q for q in range(-h, h + 1) if q] + [0]:
            nm = pose(min(max(t + q / 30, a), b - 1e-4)); k = 1 - abs(q) / (h + 1); W += k; bpy.context.view_layer.update(); X = {i: np.array(get(p), float) for i, p in P_.items() if p["root"].location.z > -40}
            A = {i: k * x for i, x in X.items()} if A is None else {i: A[i] + k * x for i, x in X.items() if i in A}
        no = skip(nm, t - a)
        for i, v in A.items():
            v = X[i] if i in no else v / W; ro = people[i]["root"]; ro.location = v[0]; ro.rotation_euler[2] = __import__("math").atan2(v[1][1], v[1][0]); v = v[2:]      # 立つ・座る・向きを変えるも、つなぐ。平均しない人も、同じ作り方で形を作り直す（作り方が途中で変わると、そこで体が飛ぶ）
            p = P_[i]; B = p["body"]; pose_body(B, Vector(v[0]), Vector(v[1])); B["head"].rotation_euler = tuple(v[2])
            for j, (th_, sh_, so_, _, hp) in enumerate(p.get("legs", ())): kn, an, r = Vector(v[3 + 3 * j]), Vector(v[4 + 3 * j]), v[5 + 3 * j]; set_limb(th_, hp, kn); set_limb(sh_, kn, an); so_.location = an + Vector((0, .04, 0)); so_.rotation_euler = tuple(r)
        bpy.context.view_layer.update(); return nm
    return g
# ---------------- 毎コマ、始めの形に戻す ----------------
def _dicts(d, n=0):
    """辞書の中の辞書を、全部たどる"""
    yield d
    if n < 5:
        for v in list(d.values()):
            if isinstance(v, dict): yield from _dicts(v, n + 1)
_NAI = object()
def _store(ns):
    """場面のファイルの関数が、global と書いて変えている名前"""
    import dis, types; o = set()
    def go(c): o.update(i.argval for i in dis.get_instructions(c) if i.opname == "STORE_GLOBAL"); [go(x) for x in c.co_consts if isinstance(x, types.CodeType)]
    [go(v.__code__) for v in list(ns.values()) if isinstance(v, types.FunctionType) and v.__globals__ is ns]; return o
class Modosu:
    """始めの形を覚えて、毎コマの最初に、変わった物だけ戻す。使い方: MD = Modosu() を、物を全部作ったあと・1コマ目の形を作る前に1回。形を作る関数の最初の行で MD.reset()"""
    def __init__(s, people=None, lists=(), ns=None, keep=()):
        """people＝人の表（体の曲げ・表情など、数や字で持っている値も戻す）・lists＝毎コマ書きかえる一覧や辞書。
        ns＝場面のファイルの globals()。渡すと、関数の中で global と書いて変えている値（LEAN など）と、1つだけの印の一覧（[False] など）も戻す。keep＝戻さない名前（1回だけ計算して使い回す物）"""
        s.ns = ns; s.N = {k: ns.get(k, _NAI) for k in _store(ns) if k not in keep and isinstance(ns.get(k, _NAI), (int, float, str, bool, tuple, type(None), type(_NAI)))} if ns else {}
        lists = [*lists, *(v for k, v in (ns or {}).items() if k not in keep and isinstance(v, list) and len(v) == 1 and isinstance(v[0], (int, float, str, bool, type(None))))]
        s.P = [(d, {k: v for k, v in d.items() if isinstance(v, _VAL)}, {k: (v, v.copy()) for k, v in d.items() if isinstance(v, _MU)}) for d in _dicts(people or {})]; s.G = [(g, list(g) if isinstance(g, list) else dict(g)) for g in lists]
        bpy.context.view_layer.update(); s.O = []
        for o in bpy.data.objects: s.O.append((o, tuple(o.location), o.rotation_mode, tuple(o.rotation_euler), tuple(o.rotation_quaternion), tuple(o.scale), o.hide_render, o.parent, o.matrix_parent_inverse.copy(), [(sl.link, sl.material) for sl in o.material_slots], o.data, getattr(o, "visible_camera", None)))
        s.L = [(d, d.energy, tuple(d.color)) for d in bpy.data.lights]; s.C = [(d, d.lens, d.shift_x, d.shift_y, d.dof.focus_distance, d.dof.aperture_fstop) for d in bpy.data.cameras]; s.T = [(c, c.body) for c in bpy.data.curves if hasattr(c, "body")]; s.B = [(c, c.bevel_factor_start, c.bevel_factor_end) for c in bpy.data.curves]
        s.I = [(n, n.image) for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]
        s.V = [(i, i.default_value if isinstance(i.default_value, (int, float)) else tuple(i.default_value)) for m in list(bpy.data.materials) + ([bpy.context.scene.world] if bpy.context.scene.world else []) if m.node_tree for n in m.node_tree.nodes for i in list(n.inputs) + (list(n.outputs) if n.type in ("VALUE", "RGB") else []) if hasattr(i, "default_value") and not i.is_linked and not isinstance(i.default_value, str) and i.default_value is not None]
    def wrap(s, f):
        def g(*a, **k): s.reset(); return f(*a, **k)
        return g
    def reset(s):
        for d, v, m in s.P:
            for k in [k for k in d if k not in v and k not in m and isinstance(d[k], _VAL + _MU)]: del d[k]
            d.update(v)
            for k, (o, c) in m.items():
                if o != c: o[:] = c      # 中身を書きかえられた場所（同じ物を、ほかの所も持っているので、入れ物はそのまま）
                d[k] = o
        for k, v in s.N.items():
            if v is _NAI: s.ns.pop(k, None)
            elif s.ns.get(k) is not v: s.ns[k] = v
        for g, v in s.G: (g.__setitem__(slice(None), v) if isinstance(g, list) else (g.clear(), g.update(v)))
        for n, im in s.I:
            if n.image is not im: n.image = im
        for o, l, rm, e, q, sc, h, p, mpi, ms, da, vc in s.O:
            if o.data is not da: o.data = da
            if vc is not None and o.visible_camera != vc: o.visible_camera = vc
            if tuple(o.location) != l: o.location = l
            if o.rotation_mode != rm: o.rotation_mode = rm
            if tuple(o.rotation_euler) != e: o.rotation_euler = e
            if tuple(o.rotation_quaternion) != q: o.rotation_quaternion = q
            if tuple(o.scale) != sc: o.scale = sc
            if o.hide_render != h: o.hide_render = h
            if o.parent is not p: o.parent = p; o.matrix_parent_inverse = mpi
            for sl, (lk, m) in zip(o.material_slots, ms):
                if sl.link != lk: sl.link = lk
                if sl.material is not m: sl.material = m
        for d, e, c in s.L:
            if d.energy != e: d.energy = e
            if tuple(d.color) != c: d.color = c
        for d, a, b, c, f, g in s.C: d.lens, d.shift_x, d.shift_y, d.dof.focus_distance, d.dof.aperture_fstop = a, b, c, f, g
        for c, b in s.T:
            if c.body != b: c.body = b
        for c, a, b in s.B:
            if c.bevel_factor_start != a: c.bevel_factor_start = a
            if c.bevel_factor_end != b: c.bevel_factor_end = b
        for i, v in s.V:
            w = i.default_value; w = w if isinstance(w, (int, float)) else tuple(w)
            if w != v: i.default_value = v

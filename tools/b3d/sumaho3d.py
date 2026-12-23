# -*- coding: utf-8 -*-
"""3Dの人が手に持つスマホ（全部の3D動画に共通）。**形は docs/image-tools.md「スマホの枠」のとおり**: 高さ＝幅×2.06・外の角＝幅×15%・枠 #1F2A28・上に黒い楕円（2026-12-22・12-23 ユーザーの指定）。
場面のファイルから exec して使う（add・V3・pmat・arg を借りる）。正面の絵は sumaho_tex.py が作った sp_*.png（素材リポジトリの 3d/sumaho/）。**自分で箱を組んでスマホにしない**
  sumaho(名前, 親, 場所, 幅, 回し方, scr="rank", show=False)  … 画面は −y の側（持つ人の側）。show＝画面を相手の側（＋y）へ。返すのは、動かす時に使う点（子に、本体・画面・カメラ）
"""
import math as _m, os as _o
SMH_DIR = _o.environ.get("SUMAHO_DIR") or _o.path.join(_o.path.dirname(arg("--roster", "")), "sumaho"); SMH_M = {}; SMH_ALL = []
def sumaho_mat(n):
    if n not in SMH_M:      # 光るだけの画面（部屋の明かりを足すと、白く飛んで中身が見えない）
        im = bpy.data.images.load(n if _o.path.isabs(n) else _o.path.join(SMH_DIR, f"sp_{n}.png")); m = bpy.data.materials.new("smh_" + _o.path.basename(n)); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]; tx = m.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = im; m.node_tree.links.new(tx.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = .92; bs.inputs["Base Color"].default_value = (.012, .017, .016, 1); bs.inputs["Roughness"].default_value = .25; bs.inputs["Specular IOR Level"].default_value = .12; SMH_M[n] = m
    return SMH_M[n]
def _smh_ring(w, h, r, y, n=7):
    P = []
    for cx, cz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for q in range(n + 1): a = _m.radians(a0 + 90 * q / n); P.append((cx * (w / 2 - r) + r * _m.cos(a), y, cz * (h / 2 - r) + r * _m.sin(a)))
    return P
CASES = ("#EDF1F2", "#2F62C0", "#9FD3C2", "#E88A6E", "#B9A6D3", "#F2C94C")      # 背中の色（黒いと、ただの板に見える。カメラが見えるように明るい色）
def sumaho(name, par, loc, w=.1125, rot=(0, 0, 0), scr="rank", show=False, case="#1F2A28"):
    h, r, t, b = w * 2.06, w * .15, w * .11, w * .022; e = bpy.data.objects.new(name, None); add(e); e.parent = par; e.location = loc; e.rotation_euler = rot; g = bpy.data.objects.new(name + "g", None); add(g); g.parent = e; g.rotation_euler = (0, 0, _m.pi if show else 0)
    R = [_smh_ring(w - 2 * b, h - 2 * b, r - b, -t / 2), _smh_ring(w, h, r, -t / 2 + b), _smh_ring(w, h, r, t / 2 - b), _smh_ring(w - 2 * b, h - 2 * b, r - b, t / 2)]; n = len(R[0]); V = [p for q in R for p in q]; F = [tuple(range(n)), tuple(range(4 * n - 1, 3 * n - 1, -1))] + [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(3) for i in range(n)]
    me = bpy.data.meshes.new(name + "a"); me.from_pydata(V, [], F); me.materials.append(pmat("smh_" + case, case, .35, .02)); [setattr(p, "use_smooth", i > 1) for i, p in enumerate(me.polygons)]; o = bpy.data.objects.new(name + "a", me); add(o); o.parent = g
    S = _smh_ring(w - 2 * b, h - 2 * b, r - b, -t / 2 - w * .004); me = bpy.data.meshes.new(name + "b"); me.from_pydata(S, [], [tuple(range(n))]); uv = me.uv_layers.new()
    for q in me.polygons[0].loop_indices: v = me.vertices[me.loops[q].vertex_index].co; uv.data[q].uv = (v.x / w + .5, v.z / h + .5)
    me.materials.append(sumaho_mat(scr)); o = bpy.data.objects.new(name + "b", me); add(o); o.parent = g
    if me.polygons[0].normal.y > 0: me.flip_normals()
    SMH_ALL.append((o, w, h, -t / 2 - w * .004))
    k = w * .36; V = _smh_ring(k, k, k * .28, t / 2) + _smh_ring(k * .94, k * .94, k * .26, t / 2 + w * .035); m = len(V) // 2; me = bpy.data.meshes.new(name + "c"); me.from_pydata(V, [], [tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]); me.materials.append(pmat("smh_cam", "#33413F", .3, .02)); c = bpy.data.objects.new(name + "c", me); add(c); c.parent = g; c.location = (w * .24, 0, h / 2 - w * .28)      # 背中のカメラ（黒い板に見えないように）
    for j, (x, z) in enumerate(((-.22, .20), (.20, -.22))): L = [(x * k + .17 * k * _m.cos(a), t / 2 + w * .052, z * k + .17 * k * _m.sin(a)) for a in (_m.tau * q / 14 for q in range(14))]; me = bpy.data.meshes.new(f"{name}l{j}"); me.from_pydata(L + [(p[0], t / 2, p[2]) for p in L], [], [tuple(range(14))] + [(i, (i + 1) % 14, 14 + (i + 1) % 14, 14 + i) for i in range(14)]); me.materials.append(pmat("smh_lens", "#0C1213", .12, .01)); o = bpy.data.objects.new(f"{name}l{j}", me); add(o); o.parent = c
    return e
def _hull(P):
    P = sorted(set(P)); h = []
    for L in (P, P[::-1]):
        k = len(h)
        for p in L:
            while len(h) - k > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        h.pop()
    return h
def sumaho_quads(sc, cam, least=.030):
    """画面がカメラを向いているスマホの [絵の名前, 正面の4すみ（左下・右下・右上・左上。0〜1）, [画面より手前にある手の形…]]（手の形の所は、重ねない）。コマの .json に _ph として残すと、動画にする時に kasane.py が、もとの絵をくっきり重ねる。least＝これより細く映る物は数えない。手前に物がある時も重ねない"""
    from bpy_extras.object_utils import world_to_camera_view as wc; O = []; dg = bpy.context.evaluated_depsgraph_get(); C = cam.matrix_world.translation
    for f, w, h, y in SMH_ALL:
        if f.hide_render or f.matrix_world.translation.z < -20: continue
        M = f.matrix_world; c = M @ V3((0, y, 0)); n = (M.to_3x3() @ V3((0, -1, 0))).normalized()
        if n.dot((C - c).normalized()) < .30: continue
        q = [wc(sc, cam, M @ V3((x * w / 2, y, z * h / 2))) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if min(p.z for p in q) < .1 or max(p.x for p in q) < 0 or min(p.x for p in q) > 1 or max(abs(q[1].x - q[0].x), abs(q[2].x - q[3].x)) < least: continue
        own = set(f.parent.parent.children_recursive); hid = 0
        for x, z in ((0, .30), (0, .05), (-.36, .30), (.36, .30)):      # 上半分の4か所が、自分より手前の物でかくれていないか（下は、持つ手がかかってよい）
            p = M @ V3((x * w, y, z * h)); d = p - C; L = d.length; ok, _, _, _, ob, _ = sc.ray_cast(dg, C + d / L * .05, d / L, distance=L - .06); hid += bool(ok and ob.original not in own and not ob.original.hide_render)
        if hid >= 2: continue
        own_ = next((v for v in PEOPLE.values() if v["root"] == f.parent.parent.parent), None); G = []
        for S__ in "RL" if own_ else "":
            hd = own_["body"][S__]["hand"]
            if (hd.matrix_world.translation - c).dot(n) > 0: vs = hd.data.vertices; G.append([[x, y] for x, y in _hull([(round(p.x, 4), round(1 - p.y, 4)) for p in (wc(sc, cam, hd.matrix_world @ v.co) for v in list(vs)[::max(1, len(vs) // 90)])])])
        O.append([f.data.materials[0].name[4:], [[round(p.x, 5), round(1 - p.y, 5)] for p in q], G])
    return O

# -*- coding: utf-8 -*-
"""白ポッチの牌（assets/tiles3d/z5p.glb）: 白（z5.glb）の表の真ん中を、浅い丸いくぼみに彫って、くぼみの中を赤く塗る（2026-12-24 ユーザーの指定「真ん中の赤い部分は凹んでいる」）。
点を貼るのではなく形を彫るので、回すとくぼみの影が動く。絵（小さい牌・大きい牌・アイコン）も、この glb から描く（avicons.py）
  <bpy> tools/b3d/real/pochi.py assets/tiles3d"""
import bpy, math, os, sys
from mathutils import Vector
D = sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(D, "z5.glb")); L = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in L: print(o.name, [m.name for m in o.data.materials], [round(v, 5) for v in o.dimensions], len(o.data.polygons))
W = [o.matrix_world @ v.co for o in L for v in o.data.vertices]; top = max(v.z for v in W); cx, cy = (max(v.x for v in W) + min(v.x for v in W)) / 2, (max(v.y for v in W) + min(v.y for v in W)) / 2; w = max(v.x for v in W) - min(v.x for v in W)
r, dep = w * .100, w * .042; R = (r * r + dep * dep) / (2 * dep)      # くぼみの半径・深さ → それを作る球の半径
m = bpy.data.materials.new("pochi_red"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.60, .020, .017, 1); b.inputs["Roughness"].default_value = .32
import bmesh
N, K = 48, 10; za = lambda x: top - dep + R - math.sqrt(R * R - x * x); P = lambda x, a, z: (cx + x * math.cos(math.tau * a / N), cy + x * math.sin(math.tau * a / N), z)
# くぼみ（上を向いた、赤い浅い皿）
bm = bmesh.new(); ring = [[bm.verts.new(P(r * k / K, a, za(r * k / K))) for a in range(N)] for k in range(1, K + 1)]; p0 = bm.verts.new((cx, cy, top - dep))
[bm.faces.new((p0, ring[0][a], ring[0][(a + 1) % N])) for a in range(N)]; [bm.faces.new((ring[k][a], ring[k + 1][a], ring[k + 1][(a + 1) % N], ring[k][(a + 1) % N])) for k in range(K - 1) for a in range(N)]; [setattr(f, "smooth", True) for f in bm.faces]
me = bpy.data.meshes.new("pochi"); bm.to_mesh(me); bm.free(); c = bpy.data.objects.new("pochi", me); bpy.context.scene.collection.objects.link(c); me.materials.append(m)
# 表の面（牌の本体は上があいた箱で、この面がふた）を、真ん中に丸い穴のあいた面に張りかえる。白は絵も凹凸も無地なので、絵の場所は1点でよい
o = next(o for o in L if o.data.materials[0].name.startswith("face")); M = o.matrix_world.copy(); I = M.inverted(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6); uv = bm.loops.layers.uv.active
bmesh.ops.delete(bm, geom=[f for f in bm.faces], context="FACES_ONLY"); keep = [e for e in bm.edges if e.is_wire]; b_ = bmesh.new(); b_.from_mesh(o.data); bmesh.ops.remove_doubles(b_, verts=b_.verts[:], dist=1e-6); ed = {frozenset((tuple(round(q, 6) for q in v.co) for v in e.verts)) for e in b_.edges if e.is_boundary}; b_.free()
out = [e for e in bm.edges if frozenset((tuple(round(q, 6) for q in v.co) for v in e.verts)) in ed]; bmesh.ops.delete(bm, geom=[e for e in bm.edges if e not in out], context="EDGES"); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_edges], context="VERTS")
V = [bm.verts.new(I @ Vector(P(r, a, top))) for a in range(N)]; [bm.edges.new((V[a], V[(a + 1) % N])) for a in range(N)]; bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=bm.edges[:]); up = (M.to_3x3().inverted() @ Vector((0, 0, 1))).normalized(); bm.normal_update()
for f in bm.faces:
    if f.normal.dot(up) < 0: f.normal_flip()
    f.smooth = False
    for l in f.loops: l[uv].uv = (.5, .5)
o.data.clear_geometry() if False else None; print("張りかえた面", len(bm.faces)); bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.object.select_all(action="SELECT"); bpy.ops.export_scene.gltf(filepath=os.path.join(D, "z5p.glb"), export_format="GLB", use_selection=True, export_image_format="WEBP", export_apply=True); print("KB", os.path.getsize(os.path.join(D, "z5p.glb")) // 1024)

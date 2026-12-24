# -*- coding: utf-8 -*-
"""自分のアイコンの小物（点棒・サイコロ・チップ・札・卓・おしぼりなど）と、コレクションの大きい牌を、3Dで描く（2026-12-24）。
牌の小さな絵（assets/tiles3d/*.webp）と同じ向き・同じ光（表をこちらに向けて、右と下の側面が少し見える）でそろえる。背景は透明。
  <bpy> avicons.py --out <出力フォルダ> [--only chicha,d1,…] [--size 512] [--samples 48]      … 小物（アイコンの名前.png）
  <bpy> avicons.py --out <出力フォルダ> --tiles3d assets/tiles3d [--only m1,…]                … 大きい牌（取った日の台で使う。glb を読む）
できた png は python3.13 tools/b3d/real/avicons_webp.py で webp にして assets/av・assets/tiles3d/big に置く。絵の元の形と名前は tools/tiles.py（平らな絵）と同じ"""
import bpy, math, os, sys
from mathutils import Vector, Euler
def arg(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
OUT = arg("--out", "."); SIZE = int(arg("--size", "512")); SMP = int(arg("--samples", "48")); T3 = arg("--tiles3d", ""); ONLY = [x for x in arg("--only", "").split(",") if x]; FONT = arg("--font", ""); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rad = math.radians
def hexc(h):
    h = h.lstrip("#"); return tuple(((x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)
_m = {}
def mat(col, rough=.38, coat=.25, metal=0.0, sss=0.0, trans=0.0, ior=1.45):
    k = (col, rough, coat, metal, sss, trans)
    if k not in _m:
        m = bpy.data.materials.new(str(k)); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; I = b.inputs
        I["Base Color"].default_value = hexc(col); I["Roughness"].default_value = rough; I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .08; I["Metallic"].default_value = metal; I["Transmission Weight"].default_value = trans; I["IOR"].default_value = ior
        if sss: I["Subsurface Weight"].default_value = sss; I["Subsurface Radius"].default_value = (.05, .04, .03); I["Subsurface Scale"].default_value = 1.0
        _m[k] = m
    return _m[k]
def fin(o, m, bev=0.0, seg=5, smooth=True):
    if bev:
        bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = rad(40)
    o.data.materials.append(m)
    if smooth: bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_auto_smooth(angle=rad(40))
    o.parent = PV; return o
def box(size, loc, m, bev=.02, rot=(0, 0, 0), seg=5): bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=[rad(a) for a in rot]); o = bpy.context.active_object; o.scale = size; return fin(o, m, bev, seg)
def cyl(r, h, loc, m, bev=.0, rot=(0, 0, 0), r2=None, v=96):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=[rad(a) for a in rot], vertices=v)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, location=loc, rotation=[rad(a) for a in rot], vertices=v)
    return fin(bpy.context.active_object, m, bev, 4)
def ball(r, loc, m, sc_=(1, 1, 1), rot=(0, 0, 0)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24, rotation=[rad(a) for a in rot]); o = bpy.context.active_object; o.scale = sc_; return fin(o, m)
def torus(R, r, loc, m): bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, major_segments=96, minor_segments=16); return fin(bpy.context.active_object, m)
def slab(w, h, t, rc, z0, m, bev=.012, loc=(0, 0)):
    """角の丸い板（w×h・厚み t・角の丸み rc）。底が z0"""
    import bmesh
    bm = bmesh.new(); P = []
    for cx, cy, a0 in ((w / 2 - rc, h / 2 - rc, 0), (-w / 2 + rc, h / 2 - rc, 90), (-w / 2 + rc, -h / 2 + rc, 180), (w / 2 - rc, -h / 2 + rc, 270)):
        for k in range(13): a = rad(a0 + 90 * k / 12); P.append((cx + rc * math.cos(a) + loc[0], cy + rc * math.sin(a) + loc[1]))
    f = bm.faces.new([bm.verts.new((x, y, z0)) for x, y in P]); e = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, t), verts=[v for v in e["geom"] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("slab"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("slab", me); sc.collection.objects.link(o); return fin(o, m, bev, 4)
def text(s, size, loc, m, depth=.006):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = depth; cu.bevel_depth = .003; cu.bevel_resolution = 2
    if FONT: cu.font = bpy.data.fonts.load(FONT)
    o = bpy.data.objects.new("t", cu); sc.collection.objects.link(o); o.data.materials.append(m); bpy.context.view_layer.update(); bb = [Vector(c) for c in o.bound_box]; o.location = (loc[0] - (min(b.x for b in bb) + max(b.x for b in bb)) / 2, loc[1] - (min(b.y for b in bb) + max(b.y for b in bb)) / 2, loc[2]); o.parent = PV; return o
# ---- 小物。どれも、大きさ約1（−.5〜.5）・表が上（+Z） ----
INK, RED = "#15191B", "#D3301C"
def stick(col="#F8F4E6", dots="", ink=INK, loc=(0, 0, 0), L=1.16, W=.215, T=.085):
    o = slab(L, W, T, W * .46, -T / 2, mat(col, .3, .6, sss=.1), .02); o.location = loc; z = loc[2] + T / 2 + .001
    big, sm = .040, .0205; D = {"100": [(x, y, sm, 0) for x in (-.105, -.035, .035, .105) for y in (-.036, .036)], "500": [(x, 0, sm * 1.1, 0) for x in (-.14, -.07, 0, .07, .14)], "1000": [(0, 0, big, 1)],
         "5000": [(0, 0, big, 1)] + [(x, y, sm, 1) for x in (-.082, .082) for y in (-.042, .042)], "10000": [(0, 0, big, 1)] + [(x, y, sm, 1) for x in (-.082, .082) for y in (-.042, .042)] + [(-.145, 0, sm, 1), (.145, 0, sm, 1), (-.27, 0, big * .94, 0), (.27, 0, big * .94, 0)]}[dots]
    for x, y, r, red in D: ball(r, (loc[0] + x, loc[1] + y, z), mat(RED if red and ink == INK else ink, .3, .5), (1, 1, .28))
def plate(face=None): slab(1.16, .60, .13, .075, -.065, mat("#F07C26", .32, .55), .026); slab(1.04, .48, .006, .05, .0655, mat("#FFE9CF", .4, .3), .002); slab(1.018, .458, .008, .042, .066, mat("#F28A35", .34, .5), .002)
def chicha(ch): plate(); text(ch, .40, (0, 0, .077), mat("#0B0D0E", .62, 0))
def yakitori(front=True):
    plate()
    if not front: return
    e = cyl(.5, .02, (0, 0, .078), mat("#FFFDF6", .35, .4), .008); e.scale = (.86, .36, 1)
    cyl(.012, .96, (0, .0, .125), mat("#C99A5B", .6, 0), 0, (0, 90, 0))
    for x, w in ((-.255, .17), (.0, .17), (.255, .17)): b = box((w, .155, .115), (x, 0, .130), mat("#8A3F14", .22, .9), .05); b.rotation_euler.z = rad(7 * (1 if x else -1)); box((w * .42, .030, .012), (x - .02, .035, .188), mat("#B9611F", .25, .8), .006)
    for x in (-.128, .128): cyl(.052, .075, (x, 0, .130), mat("#7DB53A", .35, .5), .012, (0, 90, 0))
def bundle():
    for k in range(5): stick(dots="100", loc=((-.016, .012, -.006, .014, 0)[k], .27 - .135 * k, .03 * (k % 2)), W=.125, T=.085)
    for x in (.30,): box((.075, .73, .135), (x, 0, .012), mat("#E8862B", .55, .1), .03)
def die(n):
    s = .84; bpy.ops.mesh.primitive_cube_add(size=s); o = bpy.context.active_object; w = mat("#F7F4EC", .2, .7, sss=.12); b_, r_ = mat(INK, .3, .6), mat("#D0261C", .28, .7)
    b = o.modifiers.new("b", "BEVEL"); b.width = s * .15; b.segments = 8; b.limit_method = "NONE"; bpy.ops.object.modifier_apply(modifier="b"); o.data.materials.append(w); o.data.materials.append(b_); o.data.materials.append(r_)
    P = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)], 5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
    side = {1: (2, 3), 2: (6, 3), 3: (1, 5), 4: (1, 5), 5: (1, 3), 6: (2, 4)}[n]      # 右の面・下の面（向かい合う面の和は7）
    F = [(n, (0, 0, 1), (1, 0, 0), (0, 1, 0)), (side[0], (1, 0, 0), (0, 0, -1), (0, 1, 0)), (side[1], (0, -1, 0), (1, 0, 0), (0, 0, 1))]; cut = []
    for k, nr, u, v in F:
        nr, u, v = Vector(nr), Vector(u), Vector(v); rr = s * (.215 if k == 1 else .115); sp = s * .255
        for a, c in P[k]: bpy.ops.mesh.primitive_uv_sphere_add(radius=rr, location=nr * (s / 2 + rr * .60) + u * a * sp + v * c * sp, segments=40, ring_count=20); q = bpy.context.active_object; q.data.materials.append(r_ if k == 1 else b_); cut.append(q)
    bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q in cut]; bpy.context.view_layer.objects.active = cut[0]
    if len(cut) > 1: bpy.ops.object.join()
    pip = bpy.context.active_object; bo = o.modifiers.new("p", "BOOLEAN"); bo.object = pip; bo.operation = "DIFFERENCE"; bo.solver = "EXACT"; bo.material_mode = "TRANSFER"; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="p"); bpy.data.objects.remove(pip); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.object.shade_auto_smooth(angle=rad(32)); o.parent = PV
def chip(col):
    w = mat("#FBFAF5", .35, .5); c = mat(col, .32, .55); cyl(.53, .15, (0, 0, 0), c, .022, v=160)
    for k in range(6):      # 白い所: 外の円に沿った扇形
        import bmesh
        bm = bmesh.new(); a0 = 60 * k + 30; N = 10; P = [(rr * math.cos(rad(a0 + d)), rr * math.sin(rad(a0 + d))) for rr, ds in ((.532, [-8.5 + 17 * j / N for j in range(N + 1)]), (.405, [11 - 22 * j / N for j in range(N + 1)])) for d in ds]
        f = bm.faces.new([bm.verts.new((x, y, -.0765)) for x, y in P]); e = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, .153), verts=[v for v in e["geom"] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("ins"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("ins", me); sc.collection.objects.link(o); fin(o, w, .006, 2)
    cyl(.375, .012, (0, 0, .078), c, .004, v=128); torus(.335, .012, (0, 0, .083), w); cyl(.27, .012, (0, 0, .084), w, .004, v=128); cyl(.245, .012, (0, 0, .087), c, .004, v=128)
YB = "#F6B400"
def wall(n, x, y, vert=False, s=1.0, z=.0):
    for k in range(n):
        d = (k - (n - 1) / 2) * .072 * s
        for h in (0, 1): p = (x, y + d) if vert else (x + d, y); sz = (.098 * s, .070 * s, .030 * s) if vert else (.070 * s, .098 * s, .030 * s); box((sz[0], sz[1], sz[2]), (*p, z + .015 * s + h * .058 * s), mat("#F7F4EC", .3, .5), .007 * s, seg=3); box((sz[0], sz[1], sz[2] * .9), (*p, z + .044 * s + h * .058 * s), mat(YB, .28, .6), .007 * s, seg=3)
def taku_top():
    slab(1.10, 1.10, .12, .10, -.12, mat("#D9661F", .34, .5), .03); slab(.96, .96, .015, .05, .0, mat("#0E3B2C", .6, .1), .004); slab(.90, .90, .012, .03, .012, mat("#1E8A5E", .85, 0), .003)
    for v, x, y in ((0, 0, .33), (0, 0, -.33), (1, .33, 0), (1, -.33, 0)): wall(7, x, y, bool(v), 1.0, .025)
    slab(.24, .24, .03, .05, .02, mat("#20262A", .3, .6), .008); cyl(.075, .03, (0, 0, .05), mat("#BFE3EA", .08, 1, trans=.75), .012); box((.042, .042, .042), (-.02, .012, .062), mat("#FBFAF5", .3, .5), .008); box((.042, .042, .042), (.028, -.016, .062), mat("#FBFAF5", .3, .5), .008, (0, 0, 25))
def taku():
    # 斜め上から。胴・脚・枠・マット
    slab(1.10, 1.10, .10, .09, .40, mat("#D9661F", .34, .5), .028); slab(.95, .95, .014, .04, .498, mat("#0E3B2C", .6, .1), .004); slab(.90, .90, .010, .03, .508, mat("#1E8A5E", .85, 0), .003); slab(.92, .92, .17, .06, .23, mat("#2A2F33", .35, .5), .02); slab(.50, .50, .40, .05, -.16, mat("#23282B", .4, .4), .02); slab(.74, .74, .055, .06, -.215, mat("#1B1F22", .4, .4), .02)
    for v, x, y in ((0, 0, .32), (0, 0, -.32), (1, .32, 0), (1, -.32, 0)): wall(6, x, y, bool(v), 1.0, .518)
    slab(.24, .24, .025, .05, .515, mat("#20262A", .3, .6), .008); cyl(.075, .03, (0, 0, .548), mat("#BFE3EA", .08, 1, trans=.6), .012)
def sidetable():
    slab(.92, .92, .055, .12, .42, mat("#23282B", .3, .6), .018); slab(.80, .80, .012, .09, .474, mat("#31383C", .4, .3), .003); cyl(.034, .74, (0, 0, .05), mat("#C9D1D4", .18, .3, 1.0), .004); cyl(.30, .045, (0, 0, -.32), mat("#23282B", .3, .6), .015)
    cyl(.15, .05, (-.16, .10, .51), mat("#D7DEE0", .2, .3, 1.0), .015); cyl(.125, .03, (-.16, .10, .528), mat("#6E787C", .3, .2, 1.0), .006); cyl(.085, .20, (.20, -.10, .585), mat("#FBFAF5", .3, .6), .02, r2=.105); cyl(.090, .01, (.20, -.10, .676), mat("#7A3E17", .1, .9), 0)
def oshibori():
    slab(1.12, .62, .05, .10, -.17, mat("#7EB9C9", .25, .7), .018); slab(1.0, .50, .02, .07, -.118, mat("#A9D6E0", .25, .7), .006)
    import bmesh
    bm = bmesh.new(); N = 200; turns = 2.6; L = .88; r0, r1 = .045, .185; rows = []
    for k in range(N + 1): a = turns * math.tau * k / N; r = r0 + (r1 - r0) * k / N; rows.append((r * math.cos(a), r * math.sin(a)))
    V = [[bm.verts.new((x, p[0], p[1])) for p in rows] for x in [-L / 2 + L * j / 24 for j in range(25)]]
    for j in range(24):
        for k in range(N): bm.faces.new((V[j][k], V[j + 1][k], V[j + 1][k + 1], V[j][k + 1]))
    me = bpy.data.meshes.new("towel"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("towel", me); sc.collection.objects.link(o); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .034; b = o.modifiers.new("b", "BEVEL"); b.width = .010; b.segments = 3
    m = mat("#FFFFFF", .95, 0, sss=.05); nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .02; nt.links.new(nz.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"]); fin(o, m); o.location = (0, 0, .09)
def oolong():
    import bmesh
    def lathe(P, m, seg=96):
        bm = bmesh.new(); R = [[bm.verts.new((r * math.cos(math.tau * k / seg), r * math.sin(math.tau * k / seg), z)) for k in range(seg)] for r, z in P]
        for i in range(len(P) - 1):
            for k in range(seg): bm.faces.new((R[i][k], R[i][(k + 1) % seg], R[i + 1][(k + 1) % seg], R[i + 1][k]))
        bm.faces.new(list(reversed(R[0]))); bm.faces.new(R[-1]) if P[-1][0] > .01 else None; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("l"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("l", me); sc.collection.objects.link(o); return fin(o, m)
    lathe([(.245, -.50), (.262, -.46), (.325, .42), (.330, .44), (.318, .44), (.312, .42), (.250, -.43), (.235, -.445)], mat("#EAF6F8", .03, .6, trans=1.0, ior=1.18))
    lathe([(.228, -.432), (.246, -.425), (.302, .24), (.300, .25)], mat("#8E3F0E", .08, .9, sss=.0))
    for p, r in (((-.10, -.06, .28), (12, 20, 30)), ((.12, .04, .27), (-18, 8, 55)), ((-.02, .14, .29), (20, -14, 10))): box((.19, .19, .17), p, mat("#E9F7FA", .05, .9, trans=.55, ior=1.2), .03, r)
    cyl(.026, 1.05, (.10, .03, .17), mat("#F0742B", .3, .5), 0, (10, 14, 0))
def haiyose():
    for k in range(4): x = (k - 1.5) * .245; box((.235, .16, .32), (x, .12, .10), mat("#F7F4EC", .3, .5), .03); box((.235, .08, .32), (x, .015, .10), mat(YB, .28, .6), .03)
    slab(1.16, .20, .16, .07, -.09, mat("#F6F9FA", .28, .6), .03, (0, -.16)); box((.40, .03, .085), (0, -.262, -.008), mat("#E9631F", .3, .6), .014)
WHITE, BLK = "#FFFFFF", "#15191B"
ITEMS = {"chicha": (lambda: chicha("東"), 0), "chicha-ura": (lambda: chicha("南"), 0), "yakitori": (yakitori, 0), "yakitori-ura": (lambda: yakitori(False), 0),
    "tb100": (lambda: stick(dots="100"), 1), "tenbo": (lambda: stick(dots="1000"), 1), "tb5000": (lambda: stick(dots="5000"), 1), "tb10000": (lambda: stick(dots="10000"), 1), "tb100x5": (bundle, 0),
    "ct100": (lambda: stick("#F1EFE7", "100", "#9AA39F"), 1), "ct500": (lambda: stick("#129A55", "500", WHITE), 1), "ct1000": (lambda: stick("#1D66C9", "1000", WHITE), 1), "ct5000": (lambda: stick("#F4C000", "5000", WHITE), 1), "ct10000": (lambda: stick("#D8221F", "10000", WHITE), 1), "cttobi": (lambda: stick("#1E2225", "10000", WHITE), 1),
    **{k: ((lambda n: lambda: die(n))(n), 2) for k, n in (("d1", 1), ("d2", 2), ("d3", 3), ("d4", 4), ("dice", 5), ("d6", 6))},
    "chip-r": (lambda: chip("#DB1F22"), 0), "chip-b": (lambda: chip("#1D66C9"), 0), "chip-g": (lambda: chip("#129A55"), 0), "chip-o": (lambda: chip("#F07D1A"), 0), "chip-k": (lambda: chip("#23272A"), 0),
    "taku": (taku, 3), "taku-top": (taku_top, 0), "sidetable": (sidetable, 3), "oshibori": (oshibori, 4), "oolong": (oolong, 5), "haiyose": (haiyose, 6)}
ROT = {0: (-16, -14, 0), 1: (-16, -14, 40), 2: (-24, -22, 0), 3: (-58, 0, 38), 4: (-52, 0, 28), 5: (-72, 0, 0), 6: (-52, 0, 22)}      # 0 札など・1 点棒（ななめ）・2 サイコロ・3 卓・4 おしぼり・5 コップ・6 牌寄せ
# ---- 光とカメラ（牌の小さな絵と同じ向き） ----
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.86, .90, .95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .42
def area(loc, size, e, col=(1, 1, 1)):
    l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = e; l.color = col; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area((-2.6, 2.4, 2.3), 1.3, 120, (1, .97, .92)); area((2.8, .4, 1.2), 1.6, 22, (.9, .95, 1)); area((.2, -2.8, .8), 1.2, 18)
c = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam; c.type = "ORTHO"; cam.location = (0, 0, 4)
R_ = sc.render; R_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; sc.cycles.film_transparent_glass = True; R_.film_transparent = True; R_.image_settings.file_format = "PNG"; R_.image_settings.color_mode = "RGBA"; sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = float(arg("--exposure", ".30" if T3 else "-.28"))
def fit(pad=1.03):
    """物がちょうど入る大きさと真ん中に合わせる"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); X, Y = [], []
    for o in sc.objects:
        if o.type in ("MESH", "FONT"):
            e = o.evaluated_get(dg); me = e.to_mesh(); M = e.matrix_world
            for v in me.vertices: q = M @ v.co; X.append(q.x); Y.append(q.y)
            e.to_mesh_clear()
    return (min(X) + max(X)) / 2, (min(Y) + max(Y)) / 2, max(X) - min(X), max(Y) - min(Y)
def clear():
    global PV
    for o in [o for o in sc.objects if o.type not in ("LIGHT", "CAMERA")]: bpy.data.objects.remove(o, do_unlink=True)
    PV = bpy.data.objects.new("pv", None); sc.collection.objects.link(PV)
import time
if T3:
    IDS = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)] + ["back", "z5p", "m5r", "p5r", "s5r"]
    q_ = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scene.py"), encoding="utf-8").read(); exec(q_[q_.index("def _red_mat(m0):"):q_.index("def tile_mesh_glb(code):")])      # 赤5の塗り方は、動画と同じ
    for k in ONLY or IDS:
        clear(); t0 = time.time(); bpy.ops.import_scene.gltf(filepath=os.path.join(T3, ("m1" if k == "back" else k[:2]) + ".glb")); L = [o for o in bpy.context.selected_objects]
        tops = [o for o in L if o.parent is None or o.parent not in L]; [setattr(o, "parent", PV) for o in tops]; bpy.context.view_layer.update()
        _, _, W_, H_ = fit(); print("SIZE", k, round(W_, 4), round(H_, 4), [tuple(round(math.degrees(a)) for a in o.rotation_euler) for o in tops], flush=True)
        if k.endswith("5r"):
            for o in L:
                if o.type == "MESH":
                    for sl in o.material_slots:
                        if sl.material and sl.material.name.startswith("face"): sl.material = _red_mat(sl.material)
        S_ = 1 / max(W_, H_); PV.scale = (S_,) * 3
        if k == "z5p": z = max((o.matrix_world @ Vector(c_)).z for o in L if o.type == "MESH" for c_ in o.bound_box); cyl(.062 / S_, .004 / S_, (0, 0, z / 1), mat("#D3301C", .25, .7), 0)
        PV.rotation_euler = (Euler((rad(-14), rad(-12), 0)).to_matrix() @ Euler((0, rad(180 if k == "back" else 0), 0)).to_matrix()).to_euler(); x, y, W_, H_ = fit(); cam.location = (x, y, 4); c.ortho_scale = max(W_, H_) * 1.01; R_.resolution_x, R_.resolution_y = round(SIZE * W_ / H_ * 1.0), SIZE
        R_.filepath = os.path.join(OUT, k + ".png"); bpy.ops.render.render(write_still=True); print("TILE", k, round(time.time() - t0, 1), flush=True)
else:
    for k in ONLY or list(ITEMS):
        clear(); t0 = time.time(); f, r = ITEMS[k]; f(); PV.rotation_euler = Euler([rad(a) for a in ROT[r]], "ZXY" if r == 1 else "XYZ") if r != 1 else (Euler((rad(-16), rad(-14), 0)).to_matrix() @ Euler((0, 0, rad(40))).to_matrix()).to_euler()
        if r in (3, 4, 6): PV.rotation_euler = (Euler((rad(ROT[r][0]), 0, 0)).to_matrix() @ Euler((0, 0, rad(ROT[r][2]))).to_matrix()).to_euler()
        x, y, W_, H_ = fit(); cam.location = (x, y, 4); c.ortho_scale = max(W_, H_) * 1.03; R_.resolution_x = R_.resolution_y = SIZE; R_.filepath = os.path.join(OUT, k + ".png"); bpy.ops.render.render(write_still=True); print("ITEM", k, round(time.time() - t0, 1), flush=True)
print("DONE", flush=True)

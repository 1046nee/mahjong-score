# -*- coding: utf-8 -*-
"""手書きのスコア表の寄りの絵（どの動画でも、まじゃすこの説明に入る直前に必ず入れる「困りごと」の場面。2026-12-22 ユーザーの指定）。1枚だけ描いて、動きは sheet_hook.py が付ける。
  PH_CACHE=… <bpy> tools/b3d/sheet3d.py <表の絵.png（score_sheet_tex.py の plain）> <出力.png> [幅x高さ] [サンプル数]
  出力の横に .json（表の中の場所 → 絵の中の場所。消した跡・合計の行）を書く
"""
import json, math, os, random, sys
import bpy, bmesh
from mathutils import Vector as V
TEX, OUT = sys.argv[1:3]; RW, RH = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "1620x2880").split("x")]; SM = int(sys.argv[4]) if len(sys.argv) > 4 else 48; R = random.Random(3)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, col, ro=.6, img=None, scale=1):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = ro
    c = [(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(col[i:i + 2], 16) / 255 for i in (1, 3, 5))]; b.inputs["Base Color"].default_value = (*c, 1)
    if img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img); g = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, 1); nt.links.new(g.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    return m
def ob(n, me, m, loc=(0, 0, 0), rot=(0, 0, 0)): o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; me.materials.append(m); return o
def sheet(n, w, h, m, z=0.0, curl=.012, sd=0):
    """紙: 四すみが少し浮き、しわのある面"""
    q = random.Random(sd); A = [(q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(3, 9), q.uniform(0, 6)) for _ in range(5)]; NX, NY = 48, 60; VS, FS, UV = [], [], []
    for j in range(NY + 1):
        for i in range(NX + 1):
            x, y = i / NX - .5, j / NY - .5; e = max(0, abs(x) * 2 - .75) * max(0, abs(y) * 2 - .75) * 16; VS.append((x * w, y * h, z + curl * e + .0011 * sum(math.sin((a * x + b * y) * f * 3 + p) for a, b, f, p in A) + .004)); UV.append((x + .5, y + .5))
    for j in range(NY):
        for i in range(NX): k = j * (NX + 1) + i; FS.append((k, k + 1, k + NX + 2, k + NX + 1))
    me = bpy.data.meshes.new(n); me.from_pydata(VS, [], FS); u = me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth = True
        for l in p.loop_indices: u.data[l].uv = UV[me.loops[l].vertex_index]
    return me
def cone(r1, r2, h, n=24):
    b = bmesh.new(); bmesh.ops.create_cone(b, cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=h); me = bpy.data.meshes.new("c"); b.to_mesh(me)
    for p in me.polygons: p.use_smooth = n > 8 and len(p.vertices) == 4
    return me
def box(sx, sy, sz, r=.12):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(sx, sy, sz), verts=b.verts); bmesh.ops.bevel(b, geom=b.edges[:], offset=min(sx, sy, sz) * r, segments=3, profile=.5, affect="EDGES"); me = bpy.data.meshes.new("b"); b.to_mesh(me); return me
wd = [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(os.environ.get("PH_CACHE", ""), "wood_floor")) for f in fs if "diff" in f.lower() and f.lower().endswith((".jpg", ".png"))]
ob("desk", sheet("d", 4, 4, None, -.024, 0, 1), mat("wood", "#8A5A36", .55, wd[0] if wd else None, 3))
PW, PH = .60, .75; S1 = ob("s1", sheet("s1", PW, PH, None), mat("paper", "#F7F4EA", .9, TEX), rot=(0, 0, math.radians(-5))); ob("s0", sheet("s0", PW, PH, None, -.011, .0, 4), mat("paper2", "#EDE8DA", .9, TEX), (.17, .13, 0), (0, 0, math.radians(17)))
def pencil(loc, a, col):
    e = bpy.data.objects.new("pen", None); sc.collection.objects.link(e); e.location = loc; e.rotation_euler = (0, math.radians(90), math.radians(a))
    for me, m, z in ((cone(.0095, .0095, .30, 6), mat("p" + col, col, .3), 0), (cone(.0095, .003, .034, 24), mat("pw", "#E2BE8A", .7), .167), (cone(.003, .0004, .010, 12), mat("pb", "#222222", .5), .189), (cone(.0095, .0095, .018, 24), mat("pg", "#C9A64A", .3), -.158), (cone(.009, .009, .016, 24), mat("pr", "#D9807A", .8), -.174)): o = ob("p", me, m, (0, 0, z)); o.parent = e
pencil((.345, -.26, .020), 70, "#1F7A4D")
ob("er", box(.085, .042, .022), mat("er", "#F6F4F0", .8), (-.235, -.235, .024), (0, 0, .5)); ob("er2", box(.055, .044, .0235, .06), mat("er2", "#2F62C0", .5), (-.2465, -.2413, .024), (0, 0, .5))
for i in range(46): c = R.choice(((-.17, -.17), (.05, .08), (-.12, .0))); ob("k", box(R.uniform(.006, .016), .0035, .0035, .4), bpy.data.materials.get("kesu") or mat("kesu", "#8C8A88", .9), (c[0] + R.gauss(0, .035), c[1] + R.gauss(0, .03), .0062), (0, 0, R.uniform(0, 3)))
for i, c in enumerate(("#F2F0E8", "#F2F0E8", "#D9483B", "#2E64B0")): ob("st", box(.135, .012, .007, .3), mat(f"st{i}", "#F2EFE6", .35), (-.34 + .012 * i, .10 - i * .03, .016), (0, 0, 1.3 + .12 * i)); [ob("dt", cone(.0028, .0028, .0074, 16), mat(f"dt{i}{q}", c if i > 1 else "#D9483B", .4), (V((-.34 + .012 * i, .10 - i * .03, .0163)) + V((math.cos(1.3 + .12 * i), math.sin(1.3 + .12 * i), 0)) * q * .012)) for q in (-1, 0, 1)]
b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=4, radius=.062); [setattr(v, "co", v.co * (1 + .16 * math.sin(v.co.x * 95 + 2 * math.sin(v.co.y * 80)) * math.sin(v.co.z * 88 + v.co.y * 60))) for v in b.verts]; me = bpy.data.meshes.new("ball"); b.to_mesh(me); ob("ball", me, mat("ballm", "#F3EFE3", .9), (.335, .06, .055))      # 丸めた書きそこない
def area(n, loc, e, size, col):
    L = bpy.data.lights.new(n, "AREA"); L.energy = e; L.size = size; L.color = col; o = bpy.data.objects.new(n, L); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (-V(loc)).to_track_quat("-Z", "Y").to_euler()
area("l1", (-.9, .7, 1.1), 15, .35, (1, .86, .68)); area("l2", (.9, -.6, 1.4), 4, 1.2, (.75, .85, 1)); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = .25
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (.02, -.62, 1.08); cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; cd.lens = 62; cam.rotation_euler = (V((0, -.015, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cd.dof.use_dof = True; cd.dof.focus_distance = 1.22; cd.dof.aperture_fstop = 8
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = SM; sc.cycles.use_denoising = True; r.resolution_x, r.resolution_y = RW, RH; r.image_settings.file_format = "PNG"; r.filepath = os.path.abspath(OUT); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .55
from bpy_extras.object_utils import world_to_camera_view as wc
bpy.context.view_layer.update()
def at(x, y): p = wc(sc, cam, S1.matrix_world @ V(((x / 1200 - .5) * PW, (.5 - y / 1500) * PH, .004))); return [round(p.x, 4), round(1 - p.y, 4)]      # 表の絵（1200×1500）の点 → 画面（0〜1）
json.dump({"mess": at(810, 610), "mess2": at(345, 895), "total": at(700, 1345), "t0": at(245, 1345), "t1": at(1170, 1345), "names": at(700, 300)}, open(OUT[:-4] + ".json", "w")); bpy.ops.render.render(write_still=True); print("ok")

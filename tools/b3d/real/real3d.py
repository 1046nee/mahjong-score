# -*- coding: utf-8 -*-
"""本物に近い牌・サイコロ・トロフィーを作って書き出す（見本）。
bvenv/bin/python real3d.py --shot tiles|dice|trophy|hero --out x.png [--size 800x600] [--samples 64] [--frame k --frames n]"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SHOT = arg("--shot", "hero"); OUT = arg("--out", os.path.join(HERE, "out.png"))
SW, SH = map(int, arg("--size", "800x600").split("x")); SAMPLES = int(arg("--samples", "64"))
FRAME, FRAMES = int(arg("--frame", "0")), int(arg("--frames", "1"))
TEX = os.path.join(HERE, "tex")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def add(o): sc.collection.objects.link(o); return o
def hexc(h, a=1.0):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (a,)

def pmat(name, col, rough=.4, metal=0.0, coat=0.0, sss=0.0, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(col) if isinstance(col, str) else col
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .08
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.002, .0016, .0012)
        b.inputs["Subsurface Scale"].default_value = 1.0
    return m

# ---------------- 牌 ----------------
TW, TL, TT = .026, .035, .020          # 幅・高さ・厚み（m）。本物の大きさ
BACK_RATIO = .42                        # 背の色の層の厚み
R = .0016                               # 角の丸み
BACK_COL = arg("--back", "#177083")
IVORY = "#F2EEE3"
_mats = {}
def ivory():
    if "ivory" not in _mats: _mats["ivory"] = pmat("ivory", IVORY, .28, coat=.6, sss=.25)
    return _mats["ivory"]
def backm():
    if "back" not in _mats: _mats["back"] = pmat("back", BACK_COL, .3, coat=.7, sss=.1)
    return _mats["back"]

def face_mat(code):
    """表の絵: 色の絵と、彫り（くぼみ）の形。彫った所に色が入っている"""
    m = bpy.data.materials.new("face_" + code); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = .28; b.inputs["Coat Weight"].default_value = .6; b.inputs["Coat Roughness"].default_value = .08
    b.inputs["Subsurface Weight"].default_value = .2; b.inputs["Subsurface Radius"].default_value = (.002, .0016, .0012)
    uv = N.new("ShaderNodeTexCoord")
    ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.join(TEX, code + ".png")); ti.extension = "EXTEND"
    th = N.new("ShaderNodeTexImage"); th.image = bpy.data.images.load(os.path.join(TEX, code + "_h.png")); th.image.colorspace_settings.name = "Non-Color"; th.extension = "EXTEND"
    L.new(uv.outputs["UV"], ti.inputs["Vector"]); L.new(uv.outputs["UV"], th.inputs["Vector"])
    # 地の色は象牙に合わせる（絵の地 #FFFDF6 → 象牙）
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L.new(th.outputs["Color"], mix.inputs["Factor"])
    L.new(ti.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value = hexc(IVORY)
    L.new(mix.outputs[2], b.inputs["Base Color"])
    # 彫った所は塗料なので少しつやを変える
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = .42; rr.inputs["To Max"].default_value = .28
    L.new(th.outputs["Color"], rr.inputs["Value"]); L.new(rr.outputs["Result"], b.inputs["Roughness"])
    blur = N.new("ShaderNodeBump"); blur.inputs["Strength"].default_value = .9; blur.inputs["Distance"].default_value = .0007
    L.new(th.outputs["Color"], blur.inputs["Height"]); L.new(blur.outputs["Normal"], b.inputs["Normal"])
    return m

_mesh = {}
def tile_mesh(code):
    if code in _mesh: return _mesh[code]
    hw, hl = TW / 2, TL / 2; zb = TT * BACK_RATIO
    V = [(-hw, -hl, 0), (hw, -hl, 0), (hw, hl, 0), (-hw, hl, 0),
         (-hw, -hl, zb), (hw, -hl, zb), (hw, hl, zb), (-hw, hl, zb),
         (-hw, -hl, TT), (hw, -hl, TT), (hw, hl, TT), (-hw, hl, TT)]
    F = [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
         (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11)]
    me = bpy.data.meshes.new("tile_" + code); me.from_pydata(V, [], F)
    me.materials.append(backm()); me.materials.append(ivory()); me.materials.append(face_mat(code) if code != "back" else ivory())
    bm = bmesh.new(); bm.from_mesh(me)
    for i, f in enumerate(bm.faces): f.material_index = 0 if i < 5 else (1 if i < 9 else 2)
    ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(45)]
    bmesh.ops.bevel(bm, geom=ed, offset=R, offset_type="OFFSET", segments=5, profile=.5, affect="EDGES", clamp_overlap=True)
    for f in bm.faces:
        cz = f.calc_center_median().z
        if cz < zb - 1e-6: f.material_index = 0
        elif f.normal.z > .999 and cz > TT - 1e-5: f.material_index = 2
        else: f.material_index = 1
    uvl = bm.loops.layers.uv.new("UV")
    for f in bm.faces:
        for l in f.loops:
            x, y, _ = l.vert.co
            l[uvl].uv = ((x + hw) / TW, (y + hl) / TL)
    bm.normal_update()
    vn = []
    for v in bm.verts:
        n = Vector((0, 0, 0))
        for f in v.link_faces: n += f.normal * f.calc_area() ** 2
        vn.append(n.normalized())
    bm.to_mesh(me); bm.free(); me.shade_smooth(); me.normals_split_custom_set_from_vertices(vn)
    _mesh[code] = me; return me

def tile(code, loc, rot=(0, 0, 0)):
    o = add(bpy.data.objects.new("t_" + code, tile_mesh(code)))
    o.location = loc; o.rotation_euler = Euler(tuple(math.radians(a) for a in rot)); return o

def stand(code, x, y, rz=0, z=0):
    """立てた牌（表が -Y＝手前）"""
    o = tile(code, (0, 0, 0), (90, 0, rz)); o.location = (x, y, z + TL / 2)
    # 回転後の原点は底面の中心。手前に TT 分ずらす
    o.location = (x - math.sin(math.radians(rz)) * 0, y + TT * math.cos(math.radians(rz)), z + TL / 2)
    return o

# ---------------- サイコロ ----------------
def die(loc, rot=(0, 0, 0), size=.016, name="die"):
    s = size; bpy.ops.mesh.primitive_cube_add(size=s, location=(0, 0, 0)); o = bpy.context.active_object; o.name = name
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = s * .14; bv.segments = 6; bv.limit_method = "NONE"
    bpy.ops.object.modifier_apply(modifier="bv")
    white = pmat("die_white", "#F4F2EC", .22, coat=.5, sss=.2); red = pmat("die_red", "#C41E2A", .3); blk = pmat("die_blk", "#1A1C20", .3)
    o.data.materials.append(white); o.data.materials.append(blk); o.data.materials.append(red)
    # 目（へこみ）: 面ごとの目の位置。向かい合う面の和は7
    P = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
         5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
    faces = {1: ((0, 0, 1), (1, 0, 0), (0, 1, 0)), 6: ((0, 0, -1), (1, 0, 0), (0, -1, 0)),
             2: ((0, -1, 0), (1, 0, 0), (0, 0, 1)), 5: ((0, 1, 0), (-1, 0, 0), (0, 0, 1)),
             3: ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 4: ((-1, 0, 0), (0, -1, 0), (0, 0, 1))}
    cut = []
    for n, (nrm, u, v) in faces.items():
        nrm, u, v = Vector(nrm), Vector(u), Vector(v)
        rr = s * (.23 if n == 1 else .125); sp = s * .26
        for a, b in P[n]:
            c = nrm * (s / 2 + rr * .62) + u * a * sp + v * b * sp
            bpy.ops.mesh.primitive_uv_sphere_add(radius=rr, location=c, segments=24, ring_count=12)
            p = bpy.context.active_object; p.data.materials.append(red if n in (1, 4) else blk); cut.append(p)
    bpy.ops.object.select_all(action="DESELECT")
    for p in cut: p.select_set(True)
    bpy.context.view_layer.objects.active = cut[0]; bpy.ops.object.join(); pip = bpy.context.active_object
    bo = o.modifiers.new("pips", "BOOLEAN"); bo.object = pip; bo.operation = "DIFFERENCE"; bo.solver = "EXACT"
    bo.material_mode = "TRANSFER"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="pips")
    bpy.data.objects.remove(pip)
    bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    o.location = loc; o.rotation_euler = Euler(tuple(math.radians(a) for a in rot)); return o

# ---------------- トロフィー ----------------
GOLD = None
def gold():
    global GOLD
    if not GOLD: GOLD = pmat("gold", (1.0, .76, .36, 1), .13, metal=1.0)
    return GOLD

def lathe(name, prof, m, seg=96):
    """prof: [(r, z)...] を z 軸のまわりに回す"""
    bm = bmesh.new(); vs = []
    for k in range(seg):
        a = 2 * math.pi * k / seg; ring = []
        for r, z in prof: ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        vs.append(ring)
    for k in range(seg):
        A, B = vs[k], vs[(k + 1) % seg]
        for i in range(len(prof) - 1): bm.faces.new((A[i], B[i], B[i + 1], A[i + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = add(bpy.data.objects.new(name, me))
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    for p in me.polygons: p.use_smooth = True
    return o

def trophy(loc, scale=1.0):
    root = bpy.data.objects.new("trophy", None); add(root)
    g = gold()
    # 杯（外側 → ふち → 内側）。断面の点を回してつくる
    cup = [(0.0, .118), (.012, .118), (.018, .122), (.024, .135), (.028, .150), (.040, .168), (.050, .188), (.056, .208), (.058, .225),
           (.060, .238), (.062, .246), (.0605, .250), (.057, .248), (.054, .238), (.050, .214), (.043, .190), (.030, .168), (.0, .160)]
    o = lathe("cup", cup, g); o.parent = root
    stem = [(0.0, .066), (.010, .066), (.0085, .070), (.0075, .080), (.012, .088), (.0075, .096), (.008, .110), (.013, .118), (.0, .120)]
    o = lathe("stem", stem, g); o.parent = root
    foot = [(0.0, .055), (.040, .055), (.044, .058), (.036, .063), (.022, .067), (.0, .069)]
    o = lathe("foot", foot, g); o.parent = root
    # 取っ手（カーブに太さ）
    for sx in (1, -1):
        cu = bpy.data.curves.new("hdl", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0045; cu.bevel_resolution = 6; cu.use_fill_caps = True
        sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
        pts = [(.052, .230), (.092, .214), (.040, .170)]
        hd = [((.040, .238), (.066, .224)), ((.096, .236), (.088, .190)), ((.062, .172), (.030, .168))]
        for bp, (x, z), ((lx, lz), (rx, rz)) in zip(sp.bezier_points, pts, hd):
            bp.co = (sx * x, 0, z); bp.handle_left = (sx * lx, 0, lz); bp.handle_right = (sx * rx, 0, rz)
        cu.materials.append(g); h = add(bpy.data.objects.new("handle", cu)); h.parent = root
    # 台（黒い石の2段＋金の帯）
    marble = pmat("marble", "#15171A", .12, coat=1.0)
    def blk(nm, w, d, h, z, m, bev):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z)); b = bpy.context.active_object; b.name = nm
        b.scale = (w, d, h); bpy.ops.object.transform_apply(scale=True)
        bv = b.modifiers.new("bv", "BEVEL"); bv.width = bev; bv.segments = 4; b.data.materials.append(m)
        bpy.ops.object.shade_smooth(); b.parent = root; return b
    blk("base1", .110, .110, .040, .020, marble, .003)
    blk("band", .1004, .1004, .006, .043, g, .0012)
    blk("base2", .090, .090, .010, .051, marble, .0025)
    # 台の正面に本物の牌（中）をはめこむ
    t = tile("z7", (0, 0, 0), (90, 0, 0)); t.scale = (1.0, 1.0, .35)
    t.location = (0, -.051, .020); t.parent = root
    root.location = loc; root.scale = (scale,) * 3
    return root

# ---------------- 照明・カメラ ----------------
def studio(bg=(.03, .035, .04)):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bgn = w.node_tree.nodes["Background"]; bgn.inputs[0].default_value = (*bg, 1); bgn.inputs[1].default_value = .6
    def area(name, loc, rot, size, energy, col=(1, 1, 1)):
        l = bpy.data.lights.new(name, "AREA"); l.shape = "RECTANGLE"; l.size = size[0]; l.size_y = size[1]; l.energy = energy; l.color = col
        o = add(bpy.data.objects.new(name, l)); o.location = loc
        o.rotation_euler = (Vector((0, 0, .06)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return o
    area("key", (.35, -.45, .55), None, (.35, .25), 14, (1, .96, .9))
    area("fill", (-.55, -.25, .25), None, (.5, .5), 3, (.85, .9, 1))
    area("rim", (-.1, .55, .45), None, (.6, .15), 16, (1, .95, .88))
    area("top", (0, 0, .9), None, (.4, .4), 4)
    # 金属に映りこむ、見えない白い板（写真のスタジオのレフ板）
    for k, (loc, sz, e) in enumerate((((-.5, -.3, .3), (.08, .7), 3.0), ((.5, -.35, .25), (.12, .7), 2.2), ((0, .6, .35), (1.2, .1), 1.5), ((0, -.7, .05), (1.4, .06), 1.2))):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc); p = bpy.context.active_object; p.scale = (*sz, 1)
        p.rotation_euler = (Vector((0, 0, .12)) - Vector(loc)).to_track_quat("Z", "Y").to_euler()
        em = bpy.data.materials.new(f"em{k}"); em.use_nodes = True; nn = em.node_tree.nodes
        nn.remove(nn["Principled BSDF"]); en = nn.new("ShaderNodeEmission"); en.inputs[1].default_value = e
        em.node_tree.links.new(en.outputs[0], nn["Material Output"].inputs[0]); p.data.materials.append(em)
        p.visible_camera = False; p.visible_shadow = False

def ground(col="#0A4A52", rough=.7):
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0)); p = bpy.context.active_object
    p.data.materials.append(pmat("felt", col, rough)); return p

def camera(loc, look, lens=60):
    c = bpy.data.cameras.new("cam"); c.lens = lens; o = add(bpy.data.objects.new("cam", c)); o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o
    c.dof.use_dof = True; c.dof.focus_distance = (Vector(look) - Vector(loc)).length; c.dof.aperture_fstop = float(arg("--fstop", "5.6"))
    return o

def render():
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = SW, SH; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.film_transparent = "--alpha" in sys.argv
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA" if sc.render.film_transparent else "RGB"
    sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)

# ---------------- 場面 ----------------
spin = 360.0 * FRAME / max(1, FRAMES)
if SHOT == "tiles":
    studio(); ground()
    row = ["m1", "m5r", "m9", "p1", "p5", "s1", "s8", "z1", "z5", "z6", "z7"]
    for i, c in enumerate(row):
        stand(c, (i - (len(row) - 1) / 2) * (TW + .0006), 0)
    tile("back", (-.02, -.07, TT), (180, 0, 12)); tile("p9", (.04, -.075, 0), (0, 0, -8)); tile("s7", (.012, -.08, 0), (0, 0, 4))
    camera((.09, -.50, .16), (0, -.02, .018), 55)
elif SHOT == "close":
    studio(); ground()
    for i, c in enumerate(["m5r", "p1", "s1", "z6"]): stand(c, (i - 1.5) * (TW + .0006), 0, 0)
    camera((.05, -.16, .07), (0, 0, .018), 85)
elif SHOT == "dice":
    studio(); ground()
    die((-.012, 0, .008), (0, 0, 20)); die((.014, .006, .008), (90, 0, -15))
    camera((.06, -.14, .09), (0, 0, .008), 85)
elif SHOT == "trophy":
    studio((.42, .40, .37) if "--alpha" in sys.argv else (0, 0, 0))
    t = trophy((0, 0, 0)); t.rotation_euler = (0, 0, math.radians(spin + 20))
    if "--alpha" not in sys.argv: ground("#121417", .2)
    camera((0, -.62, .22), (0, 0, .13), 70)
    if "--alpha" in sys.argv: sc.camera.data.dof.use_dof = False
elif SHOT == "podium":
    studio((0, 0, 0))
    FONT = bpy.data.fonts.load(os.path.join(os.environ.get("TILE_FONT_DIR", os.path.join(HERE, "fonts")), "YujiBoku-Regular.ttf"))
    ink = {1: pmat("ink1", "#C41E2A", .4), 2: pmat("ink2", "#17191C", .4), 3: pmat("ink3", "#17191C", .4)}
    W_, D_ = .30, .24
    for r, x, h in ((2, -W_ - .006, .17), (1, 0, .25), (3, W_ + .006, .12)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, h / 2)); b = bpy.context.active_object; b.name = f"pod{r}"
        b.scale = (W_, D_, h); bpy.ops.object.transform_apply(scale=True)
        bv = b.modifiers.new("bv", "BEVEL"); bv.width = .012; bv.segments = 6; bv.limit_method = "NONE"
        bpy.context.view_layer.objects.active = b; bpy.ops.object.modifier_apply(modifier="bv")
        b.data.materials.append(backm()); b.data.materials.append(ivory()); b.data.materials.append(ink[r])
        zb = .045
        for p in b.data.polygons: p.material_index = 0 if p.center.z < zb else 1
        # 背の色の層との境目に辺を入れる
        bm = bmesh.new(); bm.from_mesh(b.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, zb), plane_no=(0, 0, 1))
        for f in bm.faces: f.material_index = 0 if f.calc_center_median().z < zb else 1
        bm.to_mesh(b.data); bm.free()
        # 数字を彫る（文字のメッシュで差し引き、彫った所は塗料）
        cu = bpy.data.curves.new("num", "FONT"); cu.body = "一二三"[r - 1]; cu.font = FONT; cu.size = .19 if r == 1 else .15
        cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = .01
        t = add(bpy.data.objects.new("num", cu)); t.rotation_euler = (math.radians(90), 0, 0)
        t.location = (x, -D_ / 2, zb + (h - zb) / 2 + .004)
        cu.materials.append(ink[r])
        bpy.ops.object.select_all(action="DESELECT"); t.select_set(True); bpy.context.view_layer.objects.active = t; bpy.ops.object.convert(target="MESH")
        bo = b.modifiers.new("eng", "BOOLEAN"); bo.object = t; bo.operation = "DIFFERENCE"; bo.solver = "EXACT"; bo.material_mode = "TRANSFER"
        bpy.context.view_layer.objects.active = b; bpy.ops.object.modifier_apply(modifier="eng"); bpy.data.objects.remove(t)
        bpy.ops.object.shade_auto_smooth(angle=math.radians(30))
    if "--alpha" not in sys.argv: ground("#121417", .3)
    camera((0, -2.3, .75), (0, 0, .11), 50); sc.camera.data.dof.use_dof = False
elif SHOT == "sprite":       # 牌1枚（透明の背景）
    studio((0, 0, 0)); code = arg("--code", "z7"); rx, ry, rz = map(float, arg("--rot", "0,0,0").split(","))
    o = tile(code, (0, 0, 0), (0, 0, 0)); o.location = (0, 0, -TT / 2)
    pv = bpy.data.objects.new("pv", None); add(pv); o.parent = pv; pv.rotation_euler = Euler((math.radians(rx), math.radians(ry), math.radians(rz)))
    c = camera((0, 0, .5), (0, 0, 0), 50); c.data.type = "ORTHO"; c.data.ortho_scale = .052; c.data.dof.use_dof = False
elif SHOT == "dieface":     # サイコロの面を正面から
    studio((0, 0, 0)); n = int(arg("--face", "1"))
    rot = {1: (90, 0, 0), 6: (-90, 0, 0), 2: (0, 0, 0), 5: (0, 0, 180), 3: (0, 0, -90), 4: (0, 0, 90)}[n]
    die((0, 0, 0), rot)
    c = camera((0, -.5, 0), (0, 0, 0), 50); c.data.type = "ORTHO"; c.data.ortho_scale = .016; c.data.dof.use_dof = False
else:  # hero: トロフィーの前に牌とサイコロ
    studio(); ground()
    t = trophy((0, .05, 0)); t.rotation_euler = (0, 0, math.radians(20))
    for i, c in enumerate(["z7", "z6", "z5"]): stand(c, (i - 1) * (TW + .0008) + .0, -.08)
    die((-.07, -.07, .008), (0, 0, 25)); die((.07, -.06, .008), (90, 0, -30))
    tile("p1", (.06, -.12, 0), (0, 0, -14)); tile("s1", (-.06, -.125, 0), (0, 0, 10))
    camera((.06, -.62, .20), (0, -.03, .10), 60)
render()
print("done", OUT)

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
TEX = arg("--tex", os.path.join(HERE, "tex"))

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
TW, TL, TT = .026, .035, .021          # 幅・高さ・厚み（m）。本物の大きさ
BACK_RATIO = .42                        # 背の色の層の厚み（本物は 1/3 ほど）
R = .0013                               # 辺の丸み（表の縁・側面の縁）。大きなカーブではなく、縁が少しだけ自然に丸い（1mm だと3本の縁が集まる角が尖って見えた。2026-12-04）
R_CORNER = .0028                        # 表から見た四隅（厚みの向きの辺）の丸み。角が取れて見える
DW, DL = .0246, .0332                   # 表の絵を貼る広さ（24.6×33.2mm）。本物の写真で、絵は表の面の約8〜9割まで広がる（2026-12-04 ユーザーの指摘で 22×31 から広げた）
BACKS = {"yellow": "#F2B700", "blue": "#3A5BC7", "orange": "#F28300", "navy": "#2A5DB5", "green": "#177083"}
BACK_COL = BACKS.get(arg("--back", "blue"), arg("--back", "blue"))
DEPTH_REACH = .00045                    # 縁からこの距離で一番深くなる（これより細い線は浅い）
DEPTH = .0008                           # 一番深い所（太い線）。2026-12-04 ユーザーの指摘「もっと深く」
GRID = float(arg("--grid", ".00006"))   # 表の面の細かさ（彫りの形を、面の形そのものにする）
IVORY = "#ECE9DF"                       # 100%の白ではなく、ほんの少しくすんだ象牙色（2026-12-04 ユーザーの指摘）
_mats = {}
def ivory():
    if "ivory" not in _mats: _mats["ivory"] = pmat("ivory", IVORY, .26, coat=.7, sss=.3)
    return _mats["ivory"]
def backm(col=None):
    col = col or BACK_COL
    if col not in _mats:
        m = pmat("back" + col, col, .25, coat=.6, sss=.0)     # 透けを入れると色が淡くなった
        # 背の細い縦の筋（本物の牌の写真）。物の座標の x で細かい波を作り、凹凸にする
        N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
        tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"
        wv.inputs["Scale"].default_value = 1800; wv.inputs["Distortion"].default_value = 1.5; wv.inputs["Detail"].default_value = 2
        L.new(tc.outputs["Object"], wv.inputs["Vector"])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .45; bp.inputs["Distance"].default_value = .0001
        L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
        _mats[col] = m
    return _mats[col]

def face_mat(code):
    """表の絵: 彫った所に塗料の色が入る。地は象牙"""
    m = bpy.data.materials.new("face_" + code); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    b.inputs["Coat Weight"].default_value = .8; b.inputs["Coat Roughness"].default_value = .06
    b.inputs["Subsurface Weight"].default_value = .3; b.inputs["Subsurface Radius"].default_value = (.002, .0016, .0012)
    uv = N.new("ShaderNodeTexCoord")
    ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.join(TEX, code + ".png")); ti.extension = "EXTEND"
    th = N.new("ShaderNodeTexImage"); th.image = bpy.data.images.load(os.path.join(TEX, code + "_h.png")); th.image.colorspace_settings.name = "Non-Color"; th.extension = "EXTEND"
    L.new(uv.outputs["UV"], ti.inputs["Vector"]); L.new(uv.outputs["UV"], th.inputs["Vector"])
    # 色の絵に象牙の色をかける（白い所＝象牙、赤みのある白＝少し赤い象牙、塗料＝そのまま暗い色）
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
    L.new(ti.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value = hexc(IVORY)
    L.new(mix.outputs[2], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = .08; rr.inputs["To Max"].default_value = .2   # 塗料はつやがある（本物の写真で、字のふちに光が走る）
    L.new(th.outputs["Color"], rr.inputs["Value"]); L.new(rr.outputs["Result"], b.inputs["Roughness"])
    # 塗料の所は光が中に入らない（象牙の透けが字ににじむと、字が細く淡く見えた）
    ss = N.new("ShaderNodeMath"); ss.operation = "MULTIPLY"; ss.inputs[1].default_value = .3
    L.new(th.outputs["Color"], ss.inputs[0]); L.new(ss.outputs[0], b.inputs["Subsurface Weight"])
    cw = N.new("ShaderNodeMapRange"); cw.inputs["To Min"].default_value = 1.0; cw.inputs["To Max"].default_value = .8
    L.new(th.outputs["Color"], cw.inputs["Value"]); L.new(cw.outputs["Result"], b.inputs["Coat Weight"])
    return m

def _height(code):
    """彫りの深さ（m）。線の縁からの距離で深さを決める: 細い所は浅く、太い所は深く、底は丸い（本物の写真。2026-12-04 ユーザーの指摘
    「細い部分と太い部分で彫りのカーブが異なる。自然に」）"""
    import numpy as np
    from scipy import ndimage
    im = bpy.data.images.load(os.path.join(TEX, code + "_h.png")); w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[:, :, 0]
    bpy.data.images.remove(im)
    ink = a < .5
    dist = ndimage.distance_transform_edt(ink) * (DW / w)          # 縁からの距離（m）
    t = np.clip(dist / DEPTH_REACH, 0, 1)
    dep = DEPTH * np.sqrt(1 - (1 - t) ** 2)                          # 縁から丸く下がり、太い所は底が平らに近い
    dep = ndimage.gaussian_filter(dep, .7)                           # ぎざぎざを消す程度
    return dep

_mesh = {}
def body_mesh(col):
    """表の平らな所を抜いた、角の丸い箱（象牙＋背の色）"""
    key = "body" + col
    if key in _mesh: return _mesh[key]
    hw, hl = TW / 2, TL / 2; zb = TT * BACK_RATIO
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * TW, v.co.y * TL, (v.co.z + .5) * TT))
    vz = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).normalized().z) > .99]
    bmesh.ops.bevel(bm, geom=vz, offset=R_CORNER, offset_type="OFFSET", segments=10, profile=.5, affect="EDGES", clamp_overlap=True)
    sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(30)]
    bmesh.ops.bevel(bm, geom=sharp, offset=R, offset_type="OFFSET", segments=8, profile=.5, affect="EDGES", clamp_overlap=True)
    # 背の色の層との境目に辺を入れる
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, zb), plane_no=(0, 0, 1))
    top = [f for f in bm.faces if f.normal.z > .9999 and f.calc_center_median().z > TT - 1e-6]
    bmesh.ops.delete(bm, geom=top, context="FACES_ONLY")
    for f in bm.faces: f.material_index = 0 if f.calc_center_median().z < zb else 1
    me = bpy.data.meshes.new(key); bm.to_mesh(me); bm.free()
    me.materials.append(backm(col)); me.materials.append(ivory())
    for p in me.polygons: p.use_smooth = True
    _mesh[key] = me; return me

def face_mesh(code):
    """表の平らな所: 細かい格子。彫った所はへこませる"""
    if code in _mesh: return _mesh[code]
    import numpy as np
    fw, fl = TW - 2 * R + .00004, TL - 2 * R + .00004
    rc = R_CORNER - R + .00002                                       # 平らな所の四隅の丸み
    nx, ny = int(fw / GRID) + 1, int(fl / GRID) + 1
    xs = np.linspace(-fw / 2, fw / 2, nx); ys = np.linspace(-fl / 2, fl / 2, ny)
    X, Y = np.meshgrid(xs, ys)
    if code == "back" or code == "z5":
        Z = np.full_like(X, TT)
    else:
        dep = _height(code); h, w = dep.shape
        u = (X + DW / 2) / DW; v = (Y + DL / 2) / DL               # 絵は決めた広さ DW×DL に貼る
        inside = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)
        px = np.clip((u * (w - 1)).astype(int), 0, w - 1); py = np.clip((v * (h - 1)).astype(int), 0, h - 1)
        Z = TT - np.where(inside, dep[py, px], 0)
    verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    idx = np.arange(nx * ny).reshape(ny, nx)
    quads = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)
    # 四隅の丸みの外の格子は捨てる
    ax_, ay_ = np.abs(verts[:, 0]) - (fw / 2 - rc), np.abs(verts[:, 1]) - (fl / 2 - rc)
    out_ = (ax_ > 0) & (ay_ > 0) & (ax_ ** 2 + ay_ ** 2 > rc ** 2)
    quads = quads[~out_[quads].any(1)]
    me = bpy.data.meshes.new("face_" + code)
    me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.ravel().astype(np.float32))
    me.loops.add(quads.size); me.loops.foreach_set("vertex_index", quads.ravel().astype(np.int32))
    me.polygons.add(len(quads)); me.polygons.foreach_set("loop_start", (np.arange(len(quads)) * 4).astype(np.int32))
    me.update(calc_edges=True)
    uv = me.uv_layers.new(name="UV")
    uvs = np.stack([(verts[:, 0] + DW / 2) / DW, (verts[:, 1] + DL / 2) / DL], 1)[quads.ravel()]
    uv.data.foreach_set("uv", uvs.ravel().astype(np.float32))
    me.materials.append(face_mat(code) if code not in ("back", "z5") else ivory())
    me.shade_smooth()
    _mesh[code] = me; return me

def tile(code, loc, rot=(0, 0, 0), col=None):
    root = add(bpy.data.objects.new("t_" + code, None))
    b = add(bpy.data.objects.new("tb", body_mesh(col or BACK_COL))); b.parent = root
    f = add(bpy.data.objects.new("tf", face_mesh(code))); f.parent = root
    root.location = loc; root.rotation_euler = Euler(tuple(math.radians(a) for a in rot)); return root

def stand(code, x, y, rz=0, z=0, col=None):
    """立てた牌（表が -Y＝手前）"""
    o = tile(code, (0, 0, 0), (90, 0, rz), col)
    o.location = (x, y + TT * math.cos(math.radians(rz)), z + TL / 2)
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
            p = bpy.context.active_object; p.data.materials.append(red if n == 1 else blk); cut.append(p)      # 赤は1の目だけ（2026-12-04 ユーザーの指摘）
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

def ground(col="#0A5640", rough=.9):
    """卓のマット（細かいむらのある布）"""
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0)); p = bpy.context.active_object
    m = pmat("felt", col, rough); N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2600; nz.inputs["Detail"].default_value = 8
    ramp = N.new("ShaderNodeMix"); ramp.data_type = "RGBA"; ramp.inputs[6].default_value = hexc(col); ramp.inputs[7].default_value = tuple(c * .72 for c in hexc(col)[:3]) + (1,)
    L.new(nz.outputs["Fac"], ramp.inputs["Factor"]); L.new(ramp.outputs[2], b.inputs["Base Color"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = .35; L.new(nz.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = 0
    p.data.materials.append(m); return p

def camera(loc, look, lens=60):
    c = bpy.data.cameras.new("cam"); c.lens = lens; o = add(bpy.data.objects.new("cam", c)); o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o
    c.dof.use_dof = True; c.dof.focus_distance = (Vector(look) - Vector(loc)).length; c.dof.aperture_fstop = float(arg("--fstop", "5.6"))
    return o

def render():
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = SW, SH; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = arg("--view", "Standard"); sc.view_settings.look = "None"; sc.view_settings.exposure = float(arg("--exposure", "-1.1"))   # AgX は色を淡くした
    sc.render.film_transparent = "--alpha" in sys.argv
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA" if sc.render.film_transparent else "RGB"
    sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)

# ---------------- 場面 ----------------
spin = 360.0 * FRAME / max(1, FRAMES)
if SHOT == "tileglb":        # 全部の牌を glTF（.glb）に書き出す（ブラウザ用）。--outdir に <code>.glb
    #   本体は角の丸い箱（形のまま）。表は平らな面に「色の絵」と「凹凸の陰影（ノーマルマップ）」を貼る（彫りを形のまま入れると重すぎる）
    import numpy as np
    from PIL import Image
    OUTD = arg("--outdir", HERE); os.makedirs(OUTD, exist_ok=True)
    PXMM = float(arg("--pxmm", "24"))                      # 絵の細かさ（1mm あたりの画素）
    fw, fl = TW - 2 * R + .00004, TL - 2 * R + .00004
    rc = R_CORNER - R + .00002
    Wp, Hp = int(fw * 1000 * PXMM), int(fl * 1000 * PXMM)
    ivc = np.array(hexc(IVORY)[:3]) ** (1 / 2.2)          # 象牙の色（sRGB）
    def plane_img(code):
        """表の平らな所（fw×fl）ぶんの色の絵とノーマルマップ"""
        col = np.ones((Hp, Wp, 3)) * ivc; nrm = np.zeros((Hp, Wp, 3)); nrm[:, :, 2] = 1
        if code not in ("back", "z5"):
            dw, dl = int(DW * 1000 * PXMM), int(DL * 1000 * PXMM)
            ox, oy = (Wp - dw) // 2, (Hp - dl) // 2
            t = np.array(Image.open(os.path.join(TEX, code + ".png")).convert("RGB").resize((dw, dl), Image.LANCZOS)) / 255.
            dep = _height(code)                                        # 彫りの深さ（m）。絵と同じ向き（下の行が上）
            dep = np.array(Image.fromarray(dep.astype(np.float32)).resize((dw, dl), Image.BILINEAR))[::-1]
            big_c = np.ones((Hp + 2 * dl, Wp + 2 * dw, 3)) * ivc; big_d = np.zeros((Hp + 2 * dl, Wp + 2 * dw))
            big_c[dl + oy:dl + oy + dl, dw + ox:dw + ox + dw] = t * ivc       # 地の白に象牙の色をかける
            big_d[dl + oy:dl + oy + dl, dw + ox:dw + ox + dw] = dep
            col = big_c[dl:dl + Hp, dw:dw + Wp]; d = big_d[dl:dl + Hp, dw:dw + Wp]
            px = 1 / (PXMM * 1000)
            h = -d
            gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px)
            gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px)          # 画像の上が +v
            n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); nrm = n
        ci = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8))
        ni = Image.fromarray(((nrm * .5 + .5) * 255).astype(np.uint8))
        return ci, ni
    def face_plane(code, ci, ni):
        g = .0011
        nx, ny = int(fw / g) + 1, int(fl / g) + 1
        xs = np.linspace(-fw / 2, fw / 2, nx); ys = np.linspace(-fl / 2, fl / 2, ny); X, Y = np.meshgrid(xs, ys)
        verts = np.stack([X.ravel(), Y.ravel(), np.full(X.size, TT)], 1)
        ax_, ay_ = np.abs(verts[:, 0]) - (fw / 2 - rc), np.abs(verts[:, 1]) - (fl / 2 - rc)
        cut = (ax_ > 0) & (ay_ > 0) & (ax_ ** 2 + ay_ ** 2 > rc ** 2)
        k = rc / np.maximum(np.hypot(ax_, ay_), 1e-9)                     # 角の外の点は丸みの線の上へ寄せる
        verts[cut, 0] = np.sign(verts[cut, 0]) * (fw / 2 - rc + ax_[cut] * k[cut]); verts[cut, 1] = np.sign(verts[cut, 1]) * (fl / 2 - rc + ay_[cut] * k[cut])
        idx = np.arange(nx * ny).reshape(ny, nx)
        quads = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)
        me = bpy.data.meshes.new("face_" + code)
        me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.ravel().astype(np.float32))
        me.loops.add(quads.size); me.loops.foreach_set("vertex_index", quads.ravel().astype(np.int32))
        me.polygons.add(len(quads)); me.polygons.foreach_set("loop_start", (np.arange(len(quads)) * 4).astype(np.int32))
        me.update(calc_edges=True)
        uv = me.uv_layers.new(name="UV")
        uvs = np.stack([(verts[:, 0] + fw / 2) / fw, (verts[:, 1] + fl / 2) / fl], 1)[quads.ravel()]
        uv.data.foreach_set("uv", uvs.ravel().astype(np.float32))
        m = bpy.data.materials.new("face_" + code); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
        b.inputs["Roughness"].default_value = .25
        tmpd = os.path.join(OUTD, "_tmp"); os.makedirs(tmpd, exist_ok=True)
        cp, np_ = os.path.join(tmpd, code + "_c.png"), os.path.join(tmpd, code + "_n.png"); ci.save(cp); ni.save(np_)
        ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(cp); L.new(ti.outputs["Color"], b.inputs["Base Color"])
        tn = N.new("ShaderNodeTexImage"); tn.image = bpy.data.images.load(np_); tn.image.colorspace_settings.name = "Non-Color"
        nm = N.new("ShaderNodeNormalMap"); L.new(tn.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], b.inputs["Normal"])
        me.materials.append(m)
        for p_ in me.polygons: p_.use_smooth = True
        return me
    codes = (arg("--codes") or ",".join([f"{s_}{n}" for s_ in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)] + ["m5r", "p5r", "s5r", "back"])).split(",")
    for m_ in (backm(), ivory()):                                # glTF では透けとコートを使わない
        bb = m_.node_tree.nodes["Principled BSDF"]; bb.inputs["Subsurface Weight"].default_value = 0; bb.inputs["Coat Weight"].default_value = 0
    body = bpy.data.objects.new("body", body_mesh(BACK_COL)); add(body)
    for code in codes:
        ci, ni = plane_img(code)
        f = bpy.data.objects.new("face", face_plane(code, ci, ni)); add(f)
        bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); f.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUTD, code + ".glb"), export_format="GLB", use_selection=True,
                                  export_image_format="WEBP", export_image_quality=88, export_normals=True)
        bpy.data.objects.remove(f)
        print("glb", code, flush=True)
    import shutil; shutil.rmtree(os.path.join(OUTD, "_tmp"), ignore_errors=True)
    sys.exit(0)
elif SHOT == "set":           # 全種類を3列に立てる（見本の写真と同じ並べ方）
    studio(); ground()
    rows = [["p%d" % n for n in range(1, 10)] + ["p5r"],
            ["s%d" % n for n in range(1, 10)] + ["s5r"],
            ["m%d" % n for n in range(1, 10)] + ["m5r"],
            ["z1", "z2", "z3", "z4", "z5", "z6", "z7"]]
    for r_, row in enumerate(rows):
        x0 = -.135 + (.10 if r_ == 3 else 0) + r_ * .012
        for i, c in enumerate(row): stand(c, x0 + i * (TW + .004), r_ * .075, -6)
    camera((.08, -.36, .36), (.0, .10, .0), 42); sc.camera.data.dof.use_dof = False
elif SHOT == "tiles":
    studio(); ground()
    row = ["m1", "m5r", "m9", "p1", "p5", "s1", "s8", "z1", "z5", "z6", "z7"]
    for i, c in enumerate(row):
        stand(c, (i - (len(row) - 1) / 2) * (TW + .0006), 0)
    tile("back", (-.02, -.07, TT), (180, 0, 12)); tile("p9", (.04, -.075, 0), (0, 0, -8)); tile("s7", (.012, -.08, 0), (0, 0, 4))
    camera((.09, -.50, .16), (0, -.02, .018), 55)
elif SHOT == "close":
    studio(); ground()
    cl = arg("--codes", "m5r,p1,s1,z7").split(",")
    for i, c in enumerate(cl): stand(c, (i - (len(cl) - 1) / 2) * (TW + .0008), 0, 0)
    tile("back", (.03, -.07, TT), (180, 0, 8)); tile("back", (.062, -.066, TT), (180, 0, -5))
    camera((.05, -.25, .10), (0, -.012, .016), 62); sc.camera.data.dof.aperture_fstop = 16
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
elif SHOT == "sprites":      # 牌の小さな絵をまとめて（透明の背景・少し傾けて立てる）。--outdir に <code>.png
    studio((.42, .40, .37)); OUTD = arg("--outdir", HERE); os.makedirs(OUTD, exist_ok=True)
    c = camera((0, 0, .5), (0, 0, 0), 50); c.data.type = "ORTHO"; c.data.ortho_scale = .046; c.data.dof.use_dof = False
    pv = bpy.data.objects.new("pv", None); add(pv); pv.rotation_euler = Euler((math.radians(-14), math.radians(-12), 0))
    codes = (arg("--codes") or ",".join([f"{s_}{n}" for s_ in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)] + ["m5r", "p5r", "s5r", "back"])).split(",")
    sc.render.film_transparent = True
    for code in codes:
        o = tile(code, (0, 0, 0), (180, 0, 0) if code == "back" else (0, 0, 0)); o.location = (0, 0, TT / 2 if code == "back" else -TT / 2); o.parent = pv
        OUT = os.path.join(OUTD, code + ".png"); render(); print("sprite", code, flush=True)
        for ch in list(o.children): bpy.data.objects.remove(ch)
        bpy.data.objects.remove(o)
    sys.exit(0)
elif SHOT == "sprite":       # 牌1枚（透明の背景）
    studio((0, 0, 0)); code = arg("--code", "z7"); rx, ry, rz = map(float, arg("--rot", "0,0,0").split(","))
    o = tile(code, (0, 0, 0), (0, 0, 0)); o.location = (0, 0, -TT / 2)
    pv = bpy.data.objects.new("pv", None); add(pv); o.parent = pv; pv.rotation_euler = Euler((math.radians(rx), math.radians(ry), math.radians(rz)))
    c = camera((0, 0, .5), (0, 0, 0), 50); c.data.type = "ORTHO"; c.data.ortho_scale = .052; c.data.dof.use_dof = False
elif SHOT == "dieglb":      # サイコロを glTF（.glb）で書き出す（ブラウザで three.js が回す）
    o = die((0, 0, 0), (0, 0, 0), size=1.0)
    for m_ in o.data.materials:
        b_ = m_.node_tree.nodes["Principled BSDF"]
        b_.inputs["Subsurface Weight"].default_value = 0; b_.inputs["Coat Weight"].default_value = 0
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                              export_draco_mesh_compression_enable=False, export_normals=True)
    print("done", OUT); sys.exit(0)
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

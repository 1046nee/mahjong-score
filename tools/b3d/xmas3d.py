# -*- coding: utf-8 -*-
"""クリスマスの動画（牌だけの世界。docs/video-ideas.md「19」）。scene.py を使わない、軽い1本もの（bpy だけで動く）。
  bpyvenv/bin/python tools/b3d/xmas3d.py --shots cake,tree --size 360x640 --samples 32 --out <フォルダ>
牌は assets/tiles3d の glb（表・彫り・黄色い背は、アプリの牌と同じ）。雪の夜・牌の木・牌のケーキ・紅孔雀"""
import bpy, math, os, random, sys, time
from mathutils import Vector, Euler, Matrix
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
HERE = os.path.dirname(os.path.abspath(__file__)); T3 = os.path.join(HERE, "..", "..", "assets", "tiles3d"); OUT = arg("--out", "/tmp/xm"); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; V3 = Vector; TAU = math.tau; TW, TL, TT = .24, .32, .17      # 牌は10倍の大きさ（1＝10cm）
def add(o, col=None): (col or sc.collection).objects.link(o); return o
def hx(h, a=1): h = h.lstrip("#"); f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4; return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (a,)
def mat(name, col, rough=.5, emit=0, metal=0, coat=0, sss=0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"].inputs; b["Base Color"].default_value = hx(col); b["Roughness"].default_value = rough; b["Metallic"].default_value = metal; b["Coat Weight"].default_value = coat; b["Emission Color"].default_value = hx(col); b["Emission Strength"].default_value = emit; b["Subsurface Weight"].default_value = sss; return m
# ---- 牌 ----
_T = {}
def tile_mesh(c):
    if c in _T: return _T[c]
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(T3, c + ".glb")); new = [o for o in bpy.data.objects if o not in old]; import bmesh; bm = bmesh.new(); mats = []
    for o in [o for o in new if o.type == "MESH"]:
        me = o.data.copy(); me.transform(o.matrix_world); k = len(mats); mats += list(me.materials)
        for p in me.polygons: p.material_index += k
        bm.from_mesh(me)
    me = bpy.data.meshes.new("t_" + c); bm.to_mesh(me); [me.materials.append(m) for m in mats]; lo = [min(v.co[i] for v in me.vertices) for i in range(3)]; hi = [max(v.co[i] for v in me.vertices) for i in range(3)]; s = [q / (hi[i] - lo[i]) for i, q in enumerate((TW, TL, TT))]
    for v in me.vertices: v.co = [(v.co[i] - (lo[i] + hi[i]) / 2) * s[i] for i in range(3)]
    [bpy.data.objects.remove(o, do_unlink=True) for o in new]; me.update(); _T[c] = me; return me
def tile(c, p, rot=(0, 0, 0), k=1.0): o = add(bpy.data.objects.new("T", tile_mesh(c))); o.location = p; o.rotation_euler = rot; o.scale = (k,) * 3; return o      # 寝かせた形: 表が上・絵の上が +Y
def face(c, p, nrm, up=(0, 0, 1), k=1.0, roll=0.0):
    """表を nrm に向け、絵の上を up に合わせる"""
    z = V3(nrm).normalized(); y = V3(up) - z * V3(up).dot(z); y.normalize(); M = Matrix((y.cross(z), y, z)).transposed(); o = tile(c, p, (M @ Matrix.Rotation(roll, 3, "Z")).to_euler(), k); return o
# ---- 形 ----
def ball(p, r, m, seg=24): bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=p); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def cyl(p, r, h, m, seg=48, bev=0.0, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r, radius2=r if r2 is None else r2, depth=h, location=p); o = bpy.context.object; o.data.materials.append(m)
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 4; b.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth_by_angle(angle=.7); return o
def light(p, tgt, e, col, size): L = bpy.data.lights.new("L", "AREA"); L.energy = e; L.color = hx(col)[:3]; L.size = size; o = add(bpy.data.objects.new("L", L)); o.location = p; o.rotation_euler = (V3(tgt) - V3(p)).to_track_quat("-Z", "Y").to_euler(); return o
def point(p, e, col, r=.05): L = bpy.data.lights.new("P", "POINT"); L.energy = e; L.color = hx(col)[:3]; L.shadow_soft_size = r; o = add(bpy.data.objects.new("P", L)); o.location = p; return o
def yuki(n, box, seed=1, r=(.008, .022), keep=None):
    """降る雪（丸い粒）。keep＝主役の前をよける (中心, 半径)"""
    rd = random.Random(seed); m = mat("yuki", "#FFFFFF", .6, .9); me = None
    for _ in range(n):
        p = V3([rd.uniform(*b) for b in box]); q = rd.uniform(*r)
        if keep and (V3((p.x, 0, p.z)) - V3((keep[0], 0, keep[1]))).length < keep[2] and p.y < keep[3]: continue
        if me is None: o = ball(p, 1, m, 12); me = o.data
        else: o = add(bpy.data.objects.new("y", me)); o.location = p
        o.scale = (q,) * 3
def yukihara(z=0, seed=3, size=60):
    """雪の原: 手前は平らで、奥はゆるい丘"""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=160, size=size, location=(0, 18, z)); o = bpy.context.object
    for v in o.data.vertices: x, y = v.co.x, v.co.y + 18; d = max(0, math.hypot(x, y) - 4); v.co.z = .55 * (1 - math.exp(-d / 6)) * (math.sin(x * .35 + 1) * math.cos(y * .28) + .9) + .02 * math.sin(x * 2.1) * math.sin(y * 1.7)
    bpy.ops.object.shade_smooth(); m = mat("snow", "#EEF4FF", .75, sss=.2); nt = m.node_tree; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 90; b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .12; b.inputs["Distance"].default_value = .02; nt.links.new(n.outputs[0], b.inputs["Height"]); nt.links.new(b.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"]); o.data.materials.append(m); return o
def sora(top="#071433", bot="#24467E", k=.55, hoshi=True):
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = N["Background"]; g = N.new("ShaderNodeTexCoord"); s = N.new("ShaderNodeSeparateXYZ"); r = N.new("ShaderNodeValToRGB"); L.new(g.outputs["Generated"], s.inputs[0]); L.new(s.outputs[2], r.inputs[0]); r.color_ramp.elements[0].color = hx(bot); r.color_ramp.elements[0].position = .0; r.color_ramp.elements[1].color = hx(top); r.color_ramp.elements[1].position = .55; L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = k
    if hoshi:
        rd = random.Random(9); m = mat("hoshi", "#FFF3D0", .5, 14); me = None
        for _ in range(170):
            a, e = rd.uniform(-.9, .9), rd.uniform(.06, 1.1); p = V3((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * 46; q = rd.choice((.035, .05, .05, .09))
            if me is None: o = ball(p, 1, m, 8); me = o.data
            else: o = add(bpy.data.objects.new("h", me)); o.location = p
            o.scale = (q,) * 3
def cam(p, t, lens, f=None):
    c = bpy.data.cameras.new("c"); o = add(bpy.data.objects.new("c", c)); o.location = p; o.rotation_euler = (V3(t) - V3(p)).to_track_quat("-Z", "Y").to_euler(); c.sensor_fit = "HORIZONTAL"; c.lens = lens; c.clip_end = 200; sc.camera = o
    if f: c.dof.use_dof = True; c.dof.focus_distance = (V3(t) - V3(p)).length; c.dof.aperture_fstop = f
def hoshi5(p, r, m, d=.06):
    V = []; [V.append((math.sin(a) * q, s, math.cos(a) * q)) for s in (0,) for k in range(10) for a, q in ((k * TAU / 10, r if k % 2 == 0 else r * .45),)]; V += [(0, -d, 0), (0, d, 0)]; F = [(k, (k + 1) % 10, 10) for k in range(10)] + [((k + 1) % 10, k, 11) for k in range(10)]; me = bpy.data.meshes.new("s"); me.from_pydata(V, [], F); me.materials.append(m); o = add(bpy.data.objects.new("s", me)); o.location = p; return o
def rosoku(p, h=.42, r=.035, col="#D8322B"):
    cyl(V3(p) + V3((0, 0, h / 2)), r, h, mat("ro" + col, col, .4, sss=.3), 24, .008); f = ball(V3(p) + V3((0, 0, h + .062)), .026, mat("hi", "#FFC46A", .5, 26), 16); f.scale = (1, 1, 2.1); point(V3(p) + V3((0, -.02, h + .08)), 5, "#FFB45C", .03)
# ---- 見せ場 ----
RYU, BENI = ("s2", "s3", "s4", "s6", "s8", "z6"), ("s1", "s5", "s7", "s9", "z7")
def cake(C=(0, 0, 0), r=1.0, dan=4, ichigo=True):
    """牌のホールケーキ: 裏返しと表を交互に寝かせて積む＝横から見ると、白（クリーム）と黄（スポンジ）が交互。上の段は白で敷きつめ、ふちに中のイチゴ"""
    C = V3(C); n = 26
    for d in range(dan):
        z = C.z + TT * (d + .5)
        for q, (R, m) in enumerate(((r, n), (r - TL * 1.02, 17), (r - TL * 2.04, 8))):
            if d < dan - 1 and q: continue
            for k in range(m): a = TAU * (k + .5 * (d % 2)) / m; tile("z5", C + V3((math.cos(a) * (R - TL / 2), math.sin(a) * (R - TL / 2), z - C.z)), (0, 0, a - math.pi / 2))
    return C.z + TT * dan
def ichigo(p, k=1.0, yaw=0.0, lean=1.15): return tile("z7", V3(p) + V3((0, 0, TL * k / 2 * math.sin(lean) + TT * k * .5 * math.cos(lean))), (lean, 0, yaw), k)
def hole(dy=0.0):
    """皿・ケーキ・イチゴ（中）・クリーム・ろうそく。dy＝前後の場所"""
    a0 = set(bpy.data.objects); top = cake((0, 0, .12), 1.0, 5); cyl((0, 0, .06), 1.35, .10, mat("sara", "#F7F3EA", .18, coat=.6), 96, .03)
    for k in range(8): a = TAU * (k + .5) / 8 - math.pi / 2; ichigo((math.cos(a) * .72, math.sin(a) * .72, top), .85, a + math.pi / 2, 1.05)
    ichigo((0, -.02, top), 1.45, 0, 1.12); cr = mat("cream", "#FFFDF6", .55, sss=.4)
    for k in range(16): a = TAU * k / 16; b = ball((math.cos(a) * .90, math.sin(a) * .90, top + .03), .072, cr, 20); b.scale = (1, 1, .8)
    for a in (.9, 2.24): rosoku((math.cos(a) * .52, math.sin(a) * .52, top), .5)
    for o in set(bpy.data.objects) - a0: o.location.y += dy
def s_cake():
    sora("#1A0B12", "#3A1A1C", .35, False); hole(); cyl((0, 0, .0), 7, .02, mat("tsukue", "#5B2E1C", .5), 64); rd = random.Random(4)
    for k in range(26):      # うしろの、ぼけた明かり
        ball((rd.uniform(-3.2, 3.2), rd.uniform(3.2, 5.0), rd.uniform(.6, 5.2)), rd.uniform(.03, .06), mat("bk" + str(k % 3), ("#FFC870", "#FF6A4A", "#7BE08E")[k % 3], .5, 16), 12)
    light((-2.6, -2.8, 3.6), (0, 0, .8), 210, "#FFE2BD", 1.6); light((2.8, 1.8, 2.8), (0, 0, .9), 120, "#FF9E8A", 1.0); light((0, -3.4, 1.0), (0, 0, .7), 26, "#FFF1DC", 1.6); cam((0, -4.3, 3.05), (0, 0, .90), 52, 2.2)
def momi(R, H, z0=.42, n=2600, seed=6, tip=.0):
    """もみの木: 細い葉を、下向きの枝にそって植える（牌と牌の間から緑が見える）"""
    rd = random.Random(seed); V, F, M = [], [], []
    for _ in range(n):
        t = rd.random() ** 1.35; a = rd.uniform(0, TAU); r = (R * (1 - t) + tip) * rd.uniform(.82, 1.06); d = V3((math.cos(a), math.sin(a), 0)); b = d * r + V3((0, 0, z0 + t * H)); q = (d + V3((rd.uniform(-.5, .5), rd.uniform(-.5, .5), rd.uniform(-.55, .25)))).normalized(); s_ = q.cross(V3((0, 0, 1))).normalized() * .017; L = rd.uniform(.20, .38); k = len(V); u = q.cross(s_).normalized() * .010; V += [b - s_, b + s_, b + u, b + q * L]; F += [(k, k + 1, k + 3), (k + 1, k + 2, k + 3), (k + 2, k, k + 3)]; M += [rd.randrange(3)] * 3
    me = bpy.data.meshes.new("momi"); me.from_pydata(V, [], F); [me.materials.append(mat("ha" + c, c, .55)) for c in ("#0F6B36", "#178A48", "#0B5230")]; [setattr(p, "material_index", m) for p, m in zip(me.polygons, M)]; add(bpy.data.objects.new("momi", me)); cyl((0, 0, z0 + H / 2), R * .84, H, mat("shin", "#0A4427", .9), 48, r2=.01)
def ki(k=1.75, rows=6, R=1.30, H=3.5, kazari=()):
    """緑一色の木: 二・三・四・六・八索と發だけ。kazari＝あとから飾る牌（赤の入った牌）"""
    momi(R + .30, H + .45, n=5200); q = 0
    for j in range(rows):
        t = j / rows; r = R * (1 - t) + .16; z = .72 + t * H; m = max(3, round(TAU * r / (TW * k * 1.62)))
        for i in range(m): a = TAU * (i + .5 * (j % 2)) / m - math.pi / 2; n = V3((math.cos(a), math.sin(a), .36)); face(kazari[(q * 7 + j) % len(kazari)] if kazari and (q + j) % 3 == 0 else RYU[(q * 5 + j) % 6], V3((math.cos(a) * r, math.sin(a) * r, z)) + n * .16, n, k=k); q += 1
    cyl((0, 0, .25), .17, .6, mat("miki", "#5B3A22", .8), 20); hoshi5((0, 0, .72 + H + .38), .34, mat("kin", "#FFD35A", .25, 5)); point((0, -.45, .72 + H + .38), 30, "#FFD77A", .1)
    for i in range(64): a = -i * .50; t = i / 64; r = (R + .30) * (1 - t) + .14; ball((math.cos(a) * r, math.sin(a) * r, .50 + t * H), .034, mat("dk" + str(i % 2), ("#FFE3A0", "#FFC24A")[i % 2], .5, 18), 12)
def yoru_light(): light((-3.5, -5.5, 5.0), (0, 0, 2.2), 620, "#DCE8FF", 2.4); light((3.0, -4.6, 1.8), (0, 0, 1.9), 260, "#FFD9A0", 1.6); light((1.5, 4, 5.5), (0, 0, 2.6), 320, "#7FA8FF", 2)
def s_tree(): sora(); yukihara(); ki(); yoru_light(); yuki(300, ((-4, 4), (-5, 9), (0, 7)), 5, keep=(0, 2, 1.3, 0)); cam((0, -9.4, 1.6), (0, 0, 2.20), 71, 5)
def s_wakeru():
    """分ける: 赤が入っていない牌は左へ、赤が入った牌は右へ"""
    sora(); yukihara(); rd = random.Random(3)
    for q, (L, x0) in enumerate(((RYU, -.86), (BENI, .86))):
        for i, c in enumerate(L): x = x0 + ((i % 2) - .5) * .78; z = 3.55 - (i // 2) * 1.02 + rd.uniform(-.05, .05); x = x0 if (q == 1 and i == 4) else x; tile(c, (x, 0, z), (math.pi / 2 - .10, rd.uniform(-.08, .08), 0), 2.45)
    light((-3.4, -5, 4), (-.8, 0, 2.3), 380, "#CFFFE0", 2); light((3.4, -5, 4), (.8, 0, 2.3), 380, "#FFD8CC", 2); light((0, 4, 5), (0, 0, 2.6), 260, "#7FA8FF", 2)
    for a in range(30): ball((0, .1, .5 + a * .145), .018, mat("sen", "#FFE3A0", .5, 18), 10)
    yuki(300, ((-4, 4), (1, 9), (0, 7)), 8); cam((0, -9.0, 2.2), (0, 0, 2.05), 76, 5)
TE = ["s1"] * 3 + ["s5"] * 3 + ["s7"] * 3 + ["s9"] * 3 + ["z7"] * 2      # 紅孔雀の形（5種類で、3枚組が4つと対子）
def s_te():
    """紅孔雀のアガリの形: 雪の上に14枚。5種類を1行ずつ（縦の画面で、字が大きく読めるように）"""
    sora(); yukihara(); k = 2.35; z = 4.05
    for g in ("s1", "s5", "s7", "s9", "z7"):
        n = TE.count(g)
        for i in range(n): tile(g, ((i - (n - 1) / 2) * TW * k * 1.03, 0, z), (math.pi / 2 - .06, 0, 0), k)
        z -= TL * k * 1.09
    light((-3, -5, 4), (0, 0, 2.4), 520, "#FFE6C8", 2); light((3.2, -4, 1.5), (0, 0, 2.2), 200, "#FF8A6C", 1.4); light((0, 3.6, 5), (0, 0, 2.6), 300, "#8FB4FF", 2); yuki(260, ((-4, 4), (1, 9), (0, 7)), 11); cam((0, -9.0, 2.3), (0, 0, 2.15), 74, 5)
def hane(C, d, L, w, y):
    """尾羽: 金のじくに、緑の羽。先に赤い目"""
    s_ = V3((0, 1, 0)).cross(d); V, F = [], []; n = 18
    for i in range(n + 1): t = i / n; q = w * (math.sin(math.pi * min(1, t * .97 + .02)) ** .7) * (.35 + .65 * t); c = C + d * (L * t) + V3((0, y - .10 * math.sin(math.pi * t), 0)); V += [c - s_ * q, c + V3((0, -.03, 0)), c + s_ * q]
    for i in range(n): k = i * 3; F += [(k, k + 1, k + 4, k + 3), (k + 1, k + 2, k + 5, k + 4)]
    me = bpy.data.meshes.new("hane"); me.from_pydata(V, [], F); me.materials.append(mat("hane", "#0E8C57", .28, .10, .35)); o = add(bpy.data.objects.new("hane", me)); [setattr(p, "use_smooth", True) for p in me.polygons]
    e = ball(C + d * (L * .985) + V3((0, y - .02, 0)), .07, mat("me", "#FFD35A", .3, 9), 14)
def s_kujaku():
    """紅孔雀: アガリの14枚が、孔雀の尾のように開く。体は一索"""
    sora("#050B1E", "#1B2C5E", .5); yukihara(); C = V3((0, 0, 1.55)); n = 14; J = ["z7", "s1", "s5", "s7", "s9", "s1", "s5"]; J = J + J[::-1]; J = [x for x in ("s9", "s7", "s5", "s1", "s9", "s7", "z7", "z7", "s1", "s5", "s7", "s9", "s1", "s5")]
    for i in range(27): a = math.radians(-104 + 208 * i / 26); hane(C, V3((math.sin(a), 0, math.cos(a))), 2.62 if i % 2 == 0 else 2.20, .20, .34)
    for i in range(n): r = i % 2; a = math.radians(-100 + 200 * i / (n - 1)); d = V3((math.sin(a), 0, math.cos(a))); face(J[i], C + d * (1.98 if r == 0 else 1.46) + V3((0, -.02 - .14 * r, 0)), (0, -1, .08), d, 1.62)
    face("s1", C + V3((0, -.62, -.10)), (0, -1, .06), (0, 0, 1), 3.0); light((-3, -6, 4.5), (0, 0, 2), 640, "#FFE6C8", 2.2); light((3.4, -4.6, 1.2), (0, 0, 1.8), 260, "#FF7A5C", 1.4); light((0, 3.4, 5.0), (0, 0, 2.2), 480, "#8FB4FF", 2); point((0, .75, 1.7), 220, "#FFB35A", .4); yuki(240, ((-4, 4), (-5, 9), (0, 7)), 7, keep=(0, 2, 2.0, 0)); cam((0, -10.2, 1.9), (0, 0, 1.95), 70, 5)
def s_shichi():
    """一索を七面鳥に: 銀の皿・緑の葉・小さな赤い実"""
    sora("#1A0B12", "#3A1A1C", .35, False); cyl((0, 0, 0), 7, .02, mat("tsukue", "#5B2E1C", .5), 64); o = cyl((0, 0, .07), 1.32, .09, mat("gin", "#D9DDE2", .16, 0, .9), 96, .03); o.scale = (1.0, .74, 1); rd = random.Random(8); ha = mat("ha2", "#1E8A4B", .5)
    for i in range(46): a = TAU * i / 46; b = ball((math.cos(a) * rd.uniform(.80, 1.02), math.sin(a) * rd.uniform(.56, .72), .17), .11, ha, 12); b.scale = (1.5, .55, .30); b.rotation_euler = (rd.uniform(-.5, .5), rd.uniform(-.6, .2), a + rd.uniform(-.6, .6))
    for i in range(12): a = TAU * i / 12 + .1; ball((math.cos(a) * .92, math.sin(a) * .66, .25), .052, mat("mi", "#D8322B", .25, coat=.6), 18)
    face("s1", (0, -.02, .86), (0, -1, .42), (0, 0, 1), 4.0); [rosoku((x, .95, .01), .9, .05) for x in (-1.15, 1.15)]
    for k in range(26): ball((rd.uniform(-3.2, 3.2), rd.uniform(3.2, 5.0), rd.uniform(.6, 5.2)), rd.uniform(.03, .06), mat("bk" + str(k % 3), ("#FFC870", "#FF6A4A", "#7BE08E")[k % 3], .5, 16), 12)
    light((-2.6, -3.4, 3.4), (0, 0, .8), 240, "#FFE2BD", 1.6); light((2.8, 1.8, 2.8), (0, 0, .9), 130, "#FF9E8A", 1.0); cam((0, -5.4, 2.15), (0, 0, .80), 58, 2.8)
def s_owari():
    """締め: 赤の入った牌も飾った木と、ケーキ"""
    sora(); yukihara(); ki(kazari=BENI); hole(-3.6); yoru_light(); light((-2.4, -7.2, 2.6), (0, -3.6, .8), 150, "#FFE2BD", 1.4); yuki(260, ((-4, 4), (-5, 9), (0, 7)), 5, keep=(0, 2, 1.5, 0)); cam((0, -11.6, 2.7), (0, -1.6, 1.72), 66, 5)
def s_kyuso():
    """つかみ: 雪の夜に、九索が3枚。上にあかりの飾り、牌の上に雪がつもる"""
    sora(); yukihara(); k = 3.05; w_ = TW * k * 1.04; me = mat("tsumori", "#F6FAFF", .7, sss=.3); rd = random.Random(5)
    for i in (-1, 0, 1):
        tile("s9", (i * w_, 0, 1.34), (math.pi / 2, 0, 0), k); o = ball((i * w_, 0, 1.34 + TL * k / 2 + .005), 1, me, 24); o.scale = (TW * k * .46, TT * k * .44, .062)
        for _ in range(5): b = ball((i * w_ + rd.uniform(-.27, .27), rd.uniform(-.15, .1), 1.34 + TL * k / 2 + .03), rd.uniform(.05, .10), me, 14); b.scale = (1.4, 1.2, .6)
    for i in range(17):
        t = i / 16; x = -1.62 + 3.24 * t; z = 2.62 - .34 * math.sin(math.pi * ((t * 2) % 1)); c = ("#FF4A36", "#FFD35A", "#3FE07C")[i % 3]; ball((x, -.42, z), .052, mat("kz" + c, c, .4, 9), 16)
        if i % 4 == 2: point((x, -.60, z), 7, c, .06)
    light((-3, -5, 4), (0, 0, 1.4), 330, "#FFF1DC", 2); light((3.2, -4, 1.2), (0, 0, 1.3), 110, "#FFB27A", 1.4); light((0, 3.6, 4.6), (0, 0, 1.6), 320, "#8FB4FF", 2); yuki(280, ((-4, 4), (-4, 9), (0, 6)), 21, keep=(0, 1.4, 1.2, 0)); cam((0, -8.4, 1.75), (0, 0, 1.42), 74, 4)
SHOTS = dict(kyuso=s_kyuso, owari=s_owari, cake=s_cake, wakeru=s_wakeru, tree=s_tree, te=s_te, kujaku=s_kujaku, shichi=s_shichi)
if __name__ == "__main__":
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(arg("--samples", "24")); sc.cycles.use_denoising = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.resolution_x, sc.render.resolution_y = map(int, arg("--size", "360x640").split("x"))
    for nm in arg("--shots", ",".join(SHOTS)).split(","):
        t0 = time.time(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]; SHOTS[nm](); sc.view_settings.exposure = {"cake": .15, "shichi": .1}.get(nm, -.45); sc.render.filepath = os.path.join(OUT, nm + ".png"); bpy.ops.render.render(write_still=True); print("SHOT", nm, round(time.time() - t0), flush=True)

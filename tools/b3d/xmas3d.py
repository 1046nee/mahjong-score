# -*- coding: utf-8 -*-
"""クリスマスの動画（牌だけの世界。docs/video-ideas.md「19」）。scene.py を使わない、軽い1本もの（bpy だけで動く）。
  bpyvenv/bin/python tools/b3d/xmas3d.py --shots cake,tree --size 360x640 --samples 32 --out <フォルダ>
牌は assets/tiles3d の glb（表・彫り・黄色い背は、アプリの牌と同じ）。雪の夜・牌の木・牌のケーキ・紅孔雀"""
import bpy, math, os, random, sys, time
from mathutils import Vector, Euler, Matrix
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
HERE = os.path.dirname(os.path.abspath(__file__)); T3 = os.path.join(HERE, "..", "..", "assets", "tiles3d"); OUT = arg("--out", "/tmp/xm"); os.makedirs(OUT, exist_ok=True)
LIB = bool(os.environ.get("XMAS_LIB"))      # ほかの場面（xheya3d.py）から部品として読む時は、場面を消さない
if not LIB: bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; V3 = Vector; TAU = math.tau; TW, TL, TT = .24, .32, .17      # 牌は10倍の大きさ（1＝10cm）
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
_MC = {}
def _mesh(key, f, m):
    """同じ形は1つだけ作って使い回す（bpy.ops を使わない。物が多い場面で、組むのが何分もかからないように）"""
    if key in _MC:
        try: _MC[key].name; return _MC[key]
        except ReferenceError: pass
    import bmesh; bm = bmesh.new(); f(bm, bmesh); me = bpy.data.meshes.new("t"); bm.to_mesh(me); bm.free(); me.materials.append(m); _MC[key] = me; return me
def ball(p, r, m, seg=24):
    def f(bm, B):
        B.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(4, seg // 2), radius=r)
        for q in bm.faces: q.smooth = True
    o = add(bpy.data.objects.new("Sphere", _mesh(("b", round(r, 6), m.name, seg), f, m))); o.location = p; return o
def cyl(p, r, h, m, seg=48, bev=0.0, r2=None):
    def f(bm, B):
        B.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=max(1e-5, r if r2 is None else r2), depth=h)
        for q in bm.faces: q.smooth = len(q.verts) == 4 and abs(q.normal.z) < .98
    o = add(bpy.data.objects.new("Cone", _mesh(("c", round(r, 6), round(h, 6), m.name, seg, None if r2 is None else round(r2, 6)), f, m))); o.location = p
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 4; b.limit_method = "ANGLE"
    return o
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
        for i in range(m): a = TAU * (i + .5 * (j % 2)) / m - math.pi / 2; n = V3((math.cos(a), math.sin(a), .36)); face(kazari[(q * 7 + j) % len(kazari)] if kazari and (q + j) % 3 == 0 else RYU[(q * 7 + j) % len(RYU)], V3((math.cos(a) * r, math.sin(a) * r, z)) + n * .16, n, k=k); q += 1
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
# ==== 2026-12-25 作り直しの構成（理想のクリスマス → 狭い部屋 → 牌で作る） ====
def box(p, d, m, rot=(0, 0, 0), bev=.012, par=None):
    def f(bm, B): B.ops.create_cube(bm, size=1); [setattr(v, "co", Vector([v.co[k] * d[k] for k in range(3)])) for v in bm.verts]
    o = add(bpy.data.objects.new("Cube", _mesh(("x", tuple(round(v, 6) for v in d), m.name), f, m))); o.location = p; o.rotation_euler = rot
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = min(bev, min(d) * .45); b.segments = 3
    if par: o.parent = par
    return o
def bou(a, b, r, m, r2=None, par=None):
    a, b = V3(a), V3(b); o = cyl((a + b) / 2, r, round((b - a).length, 4), m, 16, 0, r2); o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    if par: o.parent = par
    return o
def tama(p, r, m, sc_=(1, 1, 1), par=None): o = ball(p, r, m, 24); o.scale = sc_; o.parent = par; return o
def tonakai(e, hana=False, f=0.0):
    """トナカイ（+X 向き。e＝親の空の物・f＝足の動きの位相）"""
    c, c2, k = mat("tk", "#9A6238", .7), mat("tk2", "#D9B48A", .7), mat("tk3", "#3A2618", .6); tama((0, 0, 0), .30, c, (1.45, .78, .86), e); tama((-.40, 0, .12), .09, c2, (1, 1, 1), e); bou((.30, 0, .06), (.55, 0, .44), .13, c, .10, e); tama((.64, 0, .54), .15, c, (1.30, .92, .90), e); tama((.79, 0, .49), .10, c2, (1.1, .9, .8), e); tama((.89, 0, .52), .048, mat("hanaR", "#FF3B2E", .3, 7) if hana else k, (1, 1, 1), e); bou((.42, 0, .20), (.46, 0, .30), .165, mat("kubi", "#D8322B", .5), None, e)
    for s in (-1, 1):
        tama((.70, s * .118, .60), .024, k, (1, 1, 1), e); tama((.52, s * .17, .64), .055, c, (.6, 1.6, .8), e); P = [(.56, s * .07, .66), (.48, s * .17, .86), (.56, s * .24, 1.04)]; [bou(P[q], P[q + 1], .020, c2, .016, e) for q in (0, 1)]; bou(P[1], (.66, s * .20, .98), .016, c2, .010, e)
        for q, x in enumerate((.28, -.26)):
            h = add(bpy.data.objects.new("hip", None)); h.parent = e; h.location = (x, s * .13, -.12); h.rotation_euler = (0, ashi(f, q, s), 0); HIP.append((h, f, q, s)); bou((0, 0, 0), (.06, 0, -.27), .055, c, .042, h); bou((.06, 0, -.27), (-.06, 0, -.46), .040, c, .030, h); tama((-.06, 0, -.48), .042, k, (1, 1, .8), h)
HIP = []; ashi = lambda f, q, s: .85 * math.sin(f + q * 2.6 + s * .5) - .15      # 走る足の角度（f＝位相）
def sori(e):
    """赤いそりと、サンタ・袋（+X 向き）"""
    r, g = mat("sr", "#C8281E", .3, coat=.6), mat("srg", "#FFCF5A", .25, .3, .8); box((0, 0, 0), (1.35, .72, .16), r, bev=.07, par=e); box((-.62, 0, .34), (.14, .72, .62), r, (0, -.22, 0), .06, e); box((.60, 0, .20), (.12, .72, .40), r, (0, .35, 0), .05, e)
    for s in (-1, 1): box((-.05, s * .37, .14), (1.20, .05, .34), r, bev=.02, par=e); bou((-.75, s * .30, -.28), (.72, s * .30, -.28), .030, g, None, e); bou((.72, s * .30, -.28), (.98, s * .30, -.04), .030, g, None, e); [bou((x, s * .30, -.28), (x, s * .30, -.05), .022, g, None, e) for x in (-.45, .40)]; bou((-.68, s * .385, .32), (.58, s * .385, .32), .020, g, None, e)
    f = mat("fuku", "#D8322B", .7); w = mat("fuwa", "#FFFFFF", .9, .10); h = mat("hada", "#F3C9A8", .6); tama((-.10, 0, .42), .32, f, (.95, 1.0, 1.05), e); bou((-.10, 0, .30), (-.10, 0, .36), .335, mat("obi", "#2A1C16", .4), None, e); tama((-.06, 0, .88), .25, h, (1, 1, .96), e); tama((.06, 0, .78), .20, w, (.85, 1.05, 1.0), e); tama((.185, 0, .90), .045, mat("hn", "#E99A84", .5), (1, 1, 1), e)
    bou((-.08, 0, .98), (-.22, 0, 1.38), .235, f, .05, e); bou((-.08, 0, .985), (-.085, 0, 1.035), .262, w, None, e); tama((-.25, 0, 1.40), .075, w, (1, 1, 1), e)
    for s in (-1, 1): tama((.155, s * .085, .965), .026, mat("tk3", "#3A2618", .6), (1, 1, 1), e); bou((-.08, s * .26, .56), (.26, s * .22, .54), .085, f, .07, e); tama((.32, s * .21, .54), .075, w, (1, 1, 1), e)
    tama((-.62, 0, .62), .40, mat("fukuro", "#8A5A34", .9), (.9, .95, 1.05), e); bou((-.62, 0, 1.0), (-.62, 0, 1.14), .10, mat("fukuro", "#8A5A34", .9), .16, e)
def santa(C, k=1.0, tilt=.20, f=0.0, n=3):
    """そりの一行。C＝先頭のトナカイの場所（後ろへ -X にのびる）"""
    R_ = add(bpy.data.objects.new("santa", None)); R_.location = C; R_.scale = (k,) * 3; R_.rotation_euler = (0, -tilt, 0); g = mat("tazuna", "#FFCF5A", .4, .5)
    for q in range(n):
        for s in (-1, 1): e = add(bpy.data.objects.new("tonakai", None)); e.parent = R_; e.location = (-q * 1.75 - (.14 if s > 0 else 0), s * .42, .05 * math.sin(f + q)); tonakai(e, q == 0 and s < 0, f + q * 1.3 + s)
    e = add(bpy.data.objects.new("so", None)); e.parent = R_; e.location = (-n * 1.75 - .75, 0, -.05); sori(e); [bou((.35, s * .42, .20), (-n * 1.75 - .25, s * .16, .42), .010, g, None, R_) for s in (-1, 1)]; return R_
def tsuki(p, r): ball(p, r, mat("tsuki", "#FFF2C8", .8, 1.7), 48)
def kagayaki(C, k, tilt, n=70):
    """そりのあとに残る、金の光の粒"""
    rd = random.Random(12); m = mat("kona", "#FFD98A", .4, 14)
    for i in range(n): t = rd.random() ** .8; x = -7.2 - 7.5 * t; tama(V3(C) + V3((x * k * math.cos(tilt), rd.uniform(-.3, .3) * k, (x * math.sin(tilt) + rd.uniform(-.55, .45) * (1 + t)) * k)), .016 * rd.uniform(.5, 1.5) * k * 1.8, m)
def maru_kazari(P, rs, cols, seed=1): rd = random.Random(seed); [tama(p, rs * rd.uniform(.8, 1.15), mat("kz" + c, c, .16, .15, .35, .8)) for p, c in zip(P, [rd.choice(cols) for _ in P])]
def ribon(p, k, m, par=None):
    for s in (-1, 1): o = tama(V3(p) + V3((s * .13 * k, 0, .02 * k)), .12 * k, m, (1.15, .45, .72), par); o.rotation_euler = (0, s * -.35, 0); bou(V3(p), V3(p) + V3((s * .13 * k, 0, -.30 * k)), .030 * k, m, .055 * k, par)
    tama(p, .06 * k, m, (1, .8, 1), par)
def lease(C, R, k=1.0, seed=4, tama_=True, n=1500):
    """リース（葉の輪・赤い実・リボン）。正面は -Y"""
    rd = random.Random(seed); V, F, M = [], [], []; C = V3(C)
    for _ in range(n):
        a, b = rd.uniform(0, TAU), rd.uniform(0, TAU); d = V3((math.cos(a), 0, math.sin(a))); q0 = C + d * (R + .20 * R * math.cos(b)) + V3((0, -.18 * R * abs(math.sin(b)), 0)); q = (V3((-math.sin(a), 0, math.cos(a))) * rd.choice((.9, 1.2)) + d * rd.uniform(-.8, .8) + V3((0, rd.uniform(-1, .1), 0))).normalized(); s_ = q.cross(V3((0, 1, 0))).normalized() * .030 * R; L = rd.uniform(.16, .28) * R; j = len(V); V += [q0 - s_, q0 + s_, q0 + V3((0, -.02 * R, 0)), q0 + q * L]; F += [(j, j + 1, j + 3), (j + 1, j + 2, j + 3), (j + 2, j, j + 3)]; M += [rd.randrange(3)] * 3
    me = bpy.data.meshes.new("lease"); me.from_pydata(V, [], F); [me.materials.append(mat("ha" + c, c, .55)) for c in ("#0F6B36", "#178A48", "#0B5230")]; [setattr(f, "material_index", x) for f, x in zip(me.polygons, M)]; add(bpy.data.objects.new("lease", me))
    if tama_:
        for i in range(11): a = TAU * i / 11 + .2; tama(C + V3((math.cos(a) * R, -.24 * R, math.sin(a) * R)), .062 * R, mat("mi", "#D8322B", .25, coat=.6))
    ribon(C + V3((0, -.30 * R, -R * 1.02 if tama_ else R * 1.02)), 1.5 * R, mat("rb", "#D8322B", .45))
def kutsu(p, k, yaw=0.0):
    """赤い靴"""
    e = add(bpy.data.objects.new("ku", None)); e.location = p; e.scale = (k,) * 3; e.rotation_euler = (0, 0, yaw); r, w = mat("kutsu", "#C8241E", .75), mat("fuwa", "#FFFFFF", .9, .10); bou((0, 0, .16), (0, 0, .60), .17, r, .185, e); tama((0, 0, .15), .175, r, (1, 1, .85), e); tama((.20, 0, .12), .17, r, (1.30, .95, .72), e); [tama((math.cos(a) * .19, math.sin(a) * .19, .64), .075, w, (1, 1, 1), e) for a in [TAU * i / 11 for i in range(11)]]; tama((0, -.20, .56), .045, mat("mi", "#D8322B", .25, coat=.6), (1, 1, 1), e)
def okuri(p, d, c, c2, yaw=0.0):
    e = add(bpy.data.objects.new("ok", None)); e.location = p; e.rotation_euler = (0, 0, yaw); x, y, z = d; m, r = mat("ok" + c, c, .5), mat("okr" + c2, c2, .35, coat=.4); box((0, 0, z / 2), (x, y, z), m, bev=.015, par=e); box((0, 0, z / 2), (x * 1.015, y * .16, z * 1.02), r, bev=.004, par=e); box((0, 0, z / 2), (x * .16, y * 1.015, z * 1.02), r, bev=.004, par=e); ribon((0, 0, z + .05 * x), x * .9, r, e)
KZC = ("#D8322B", "#FFCF5A", "#F4F4F0", "#D8322B", "#3F8FD8")
def momi_kazari(C, R, H, seed=6, n=34, hoshi=True):
    old = set(bpy.data.objects); momi(R, H, .32, 3600, seed); cyl((0, 0, .16), .10 * R + .02, .36, mat("miki", "#5B3A22", .8), 20); rd = random.Random(seed); P = []
    for i in range(n): t = (i + .5) / n; a = i * 2.4; r = R * (1 - t) * 1.03 + .03; P.append((math.cos(a) * r, math.sin(a) * r, .36 + t * H * .93))
    maru_kazari(P, .075 * R + .012, KZC, seed)
    for i in range(int(n * 1.5)): t = i / (n * 1.5); a = -i * .7; r = R * (1 - t) * 1.10 + .04; tama((math.cos(a) * r, math.sin(a) * r, .36 + t * H * .95), .020, mat("dk", "#FFE3A0", .5, 20))
    if hoshi: hoshi5((0, 0, .32 + H + .12), .17 * R + .06, mat("kin", "#FFD35A", .25, 5))
    for o in set(bpy.data.objects) - old: o.location += V3(C)
def denshoku(P, cs=("#FF4A36", "#FFD35A", "#3FE07C", "#4AA8FF"), r=.030, n=9, sag=.16):
    """電球のひも: 点から点へ、たるませてつなぐ"""
    w = mat("sen2", "#20302A", .6); q = 0
    for a, b in zip(P, P[1:]):
        L = [V3(a).lerp(V3(b), i / n) - V3((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]; [bou(x, y, .006, w) for x, y in zip(L, L[1:])]
        for x in L[:-1]: c = cs[q % len(cs)]; q += 1; tama(x - V3((0, .02, .035)), r, mat("dq" + c, c, .4, 9), (1, 1, 1.35))
MADO = []
def ie(tobira=0.0, naka=True):
    """雪の家の正面（1＝1m。戸は z 0〜2.1・幅 1.05）。tobira＝戸の開き（度）"""
    kabe, waku, ki_, yane = mat("kabe", "#E9D8BE", .85), mat("waku", "#FBF6EA", .6), mat("kiA", "#6B4128", .6), mat("yane", "#8A3B2E", .8); yk = mat("tsumori", "#F6FAFF", .7, sss=.3)
    for x, w_ in ((-1.56, 2.0), (1.56, 2.0)): box((x, .12, 1.45), (w_, .24, 2.9), kabe)
    box((0, .12, 2.52), (1.14, .24, .78), kabe); V = [(-2.56, 0, 2.9), (2.56, 0, 2.9), (0, 0, 4.7), (-2.56, .24, 2.9), (2.56, .24, 2.9), (0, .24, 4.7)]; me = bpy.data.meshes.new("t"); me.from_pydata(V, [], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]); me.materials.append(kabe); add(bpy.data.objects.new("t", me))
    for s in (-1, 1): a = math.atan2(1.8, 2.56); box((s * 1.36, 1.2, 3.86), (3.45, 3.4, .12), yane, (0, s * a, 0)); box((s * 1.36, 1.18, 3.99), (3.50, 3.44, .16), yk, (0, s * a, 0), .08); box((s * 1.56, -.03, 1.62), (.96, .06, 1.06), waku); box((s * 1.56, -.05, 1.62), (.82, .05, .92), mat("mado", "#FFC978", .4, 3.2)); MADO.append((s, len(MADO))); [box((s * 1.56 + dx, -.08, 1.62 + dz), d, waku) for dx, dz, d in ((0, 0, (.045, .04, .92)), (0, 0, (.82, .04, .045)))]; box((s * 1.56, -.12, 1.07), (1.08, .22, .07), waku); o = tama((s * 1.56, -.13, 1.12), .5, yk, (1.0, .20, .11)); denshoku([(s * 1.06, -.13, 2.24), (s * 2.06, -.13, 2.24)], n=7, sag=.10)
    tama((0, -.01, 3.55), .30, waku, (1, .2, 1)); tama((0, -.05, 3.55), .24, mat("mado", "#FFC978", .4, 3.2), (1, .2, 1)); [box(p, d, waku) for p, d in (((-.60, -.03, 1.08), (.11, .10, 2.20)), ((.60, -.03, 1.08), (.11, .10, 2.20)), ((0, -.03, 2.20), (1.31, .10, .12)))]
    e = add(bpy.data.objects.new("tobira", None)); e.location = (-.54, .02, 0); old = set(bpy.data.objects); d = mat("tobira", "#1E6B45", .45, coat=.3); box((.54, .03, 1.06), (1.06, .07, 2.10), d, par=e); [box((.54 + x, -.012, z), (.38, .03, h), mat("tobira2", "#2A8157", .45, coat=.3), par=e) for x in (-.24, .24) for z, h in ((.50, .72), (1.52, .88))]; tama((.97, -.06, 1.02), .045, mat("srg", "#FFCF5A", .25, .3, .8), (1, 1, 1), e); lease((.54, -.05, 1.52), .27, n=1100)
    for o in set(bpy.data.objects) - old:
        if o.parent is None: o.parent = e
    e.rotation_euler = (0, 0, math.radians(-tobira)); L = [(-2.62, -.62, 2.86), (0, -.62, 4.70), (2.62, -.62, 2.86)]; denshoku(L, n=22, r=.040, sag=.05); box((0, -.55, .04), (1.5, 1.0, .10), mat("dan", "#B9A48C", .9)); box((0, -.62, .10), (.96, .52, .025), mat("mat_", "#A8322A", .95))
    return e
def omote():
    """玄関の前: 大きな木・赤い靴・プレゼント・ちょうちんの明かり"""
    momi_kazari((1.42, -.92, 0), .72, 2.0); kutsu((-1.02, -.86, .02), 1.05, -.55); kutsu((-.70, -1.18, .02), .66, -.75); okuri((-1.62, -1.0, 0), (.52, .46, .40), "#2F7FB8", "#F4F4F0", .2); okuri((-1.52, -1.02, .40), (.34, .32, .24), "#FFCF5A", "#D8322B", -.25); okuri((.74, -1.42, 0), (.36, .34, .30), "#D8322B", "#FFCF5A", .35); point((0, -.55, 2.45), 28, "#FFC98A", .12); point((-1.1, -1.7, 1.2), 14, "#FFB870", .3); point((1.4, -2.1, 1.5), 16, "#FFC98A", .3)
def s_sora():
    sora("#050B26", "#25407E", .75); yukihara(-6.5, size=90); tsuki((3.4, 34, 13.4), 4.0); C = (3.05, 0, 4.05); santa(C, .92, .24, .6); kagayaki(C, .92, .24); light((-3, -7, 6), (0, 0, 3), 900, "#DCE8FF", 3); light((5, 5, 7), (0, 0, 3), 700, "#FFE9B8", 2); light((0, -4, 7), (0, 14, -6), 5200, "#A9C4FF", 8); yuki(380, ((-7, 7), (-6, 12), (-2, 9)), 5, r=(.012, .030))
    for x, z, k in ((-3.6, -6.2, 1.0), (.6, -6.0, 1.15), (4.4, -6.3, .9)): old = set(bpy.data.objects); ie(naka=False); L = set(bpy.data.objects) - old; e = add(bpy.data.objects.new("ie", None)); e.location = (x, 13 + abs(x) * .4, z); e.scale = (k,) * 3; [setattr(o, "parent", e) for o in L if o.parent is None]
    cam((0, -13.5, 1.6), (0, 0, 2.3), 48, 8)
def s_ie(): sora("#071433", "#2A4C86", .8); yukihara(); ie(); omote(); light((-4, -6, 6), (0, 0, 1.6), 260, "#BFD2FF", 3); yuki(300, ((-4, 4), (-6, 6), (0, 6)), 5, r=(.008, .020), keep=(0, 1.3, .8, 0)); cam((-.5, -8.8, 1.75), (0, 0, 2.05), 50, 5)
def naka(y0=.3):
    """家の中（理想のクリスマス）: 奥の壁にリースと電球・木・ごちそうのテーブル"""
    kb, yu = mat("kbn", "#B8443A", .9), mat("yuka", "#8A5A36", .55); box((0, y0 + 4.2, 1.6), (6.4, .1, 3.4), kb); [box((s * 3.0, y0 + 2.1, 1.6), (.1, 4.4, 3.4), kb) for s in (-1, 1)]; box((0, y0 + 1.1 if y0 < .1 else y0 + 2.1, .01), (6.2, 6.4 if y0 < .1 else 4.4, .06), yu); box((0, y0 + 2.1, 3.2), (6.2, 4.4, .06), mat("tenj", "#E9D8BE", .9)); box((0, y0 + 4.12, .55), (6.2, .06, 1.1), mat("koshi", "#F3E8D4", .7)); lease((-.62, y0 + 4.08, 2.05), .36, n=1300); denshoku([(-2.8, y0 + 4.05, 2.85), (-1.0, y0 + 4.05, 2.85), (1.0, y0 + 4.05, 2.85), (2.8, y0 + 4.05, 2.85)], n=9, sag=.22, r=.036); momi_kazari((1.32, y0 + 3.3, 0), .62, 1.75, 8)
    okuri((.62, y0 + 3.0, 0), (.40, .36, .32), "#2F7FB8", "#F4F4F0", .3); okuri((1.95, y0 + 2.75, 0), (.36, .36, .40), "#1E8A4B", "#FFCF5A", -.2)
def teburu(C, w=1.9, d=1.1, h=.74):
    """テーブルクロス（赤と白の市松）・ケーキ・七面鳥・ろうそく"""
    old = set(bpy.data.objects); n = 14; m_ = int(n * d / w); a, b = mat("kuA", "#F7F2E8", .85), mat("kuB", "#C8322B", .85); V, F, M = [], [], []
    for i in range(n + 1):
        for j in range(m_ + 1): V.append((-w / 2 + w * i / n, -d / 2 + d * j / m_, h))
    for i in range(n):
        for j in range(m_): k = i * (m_ + 1) + j; F.append((k, k + m_ + 1, k + m_ + 2, k + 1)); M.append((i + j) % 2)
    k0 = len(V); q = [(i, 0) for i in range(n + 1)]      # 前に垂れる布
    for i in range(n + 1): x = -w / 2 + w * i / n; V += [(x, -d / 2, h), (x, -d / 2 - .03 - .02 * math.sin(i * 1.7), h - .17), (x, -d / 2 - .04 - .03 * math.sin(i * 1.7), h - .34)]
    for i in range(n):
        for j in range(2): k = k0 + i * 3 + j; F.append((k, k + 3, k + 4, k + 1)); M.append((i + j + 1) % 2)
    me = bpy.data.meshes.new("kurosu"); me.from_pydata(V, [], F); [me.materials.append(x) for x in (a, b)]; [setattr(f, "material_index", x) for f, x in zip(me.polygons, M)]; add(bpy.data.objects.new("kurosu", me)); box((0, 0, h - .03), (w - .02, d - .02, .05), mat("kiA", "#6B4128", .6)); [box((sx * (w / 2 - .1), sy * (d / 2 - .1), h / 2 - .03), (.08, .08, h - .06), mat("kiA", "#6B4128", .6)) for sx in (-1, 1) for sy in (-1, 1)]
    cr, sp, ic = mat("cream", "#FFFDF6", .55, sss=.4), mat("supo", "#F0C878", .8), mat("ichigo", "#D8241E", .25, coat=.7); x = -.36; cyl((x, 0, h + .015), .34, .02, mat("sara", "#F7F3EA", .18, coat=.6), 64, .008); cyl((x, 0, h + .13), .26, .20, cr, 64, .03)
    for i in range(10): t = TAU * i / 10; tama((x + math.cos(t) * .20, math.sin(t) * .20, h + .245), .040, cr, (1, 1, .8)); o = tama((x + math.cos(t) * .20, math.sin(t) * .20, h + .295), .036, ic, (1, 1, 1.25))
    tama((x, 0, h + .27), .046, ic, (1, 1, 1.25)); [rosoku((x + dx, .02, h + .22), .17, .010) for dx in (-.07, .07)]
    x = .46; o = cyl((x, 0, h + .02), .34, .025, mat("gin", "#D9DDE2", .16, 0, .9), 64, .01); o.scale = (1.1, .78, 1); y_ = mat("yaki", "#B5672A", .32, coat=.6); tama((x, 0, h + .17), .17, y_, (1.30, .95, .92))
    for s in (-1, 1): bou((x - .10, s * .12, h + .16), (x - .30, s * .10, h + .25), .070, y_, .030); bou((x - .30, s * .10, h + .25), (x - .37, s * .10, h + .28), .020, cr); tama((x + .08, s * .165, h + .19), .07, y_, (1.4, .6, .8))
    rd = random.Random(3); ha = mat("ha2", "#1E8A4B", .5)
    for i in range(20): t = TAU * i / 20; b_ = tama((x + math.cos(t) * .30, math.sin(t) * .21, h + .05), .05, ha, (1.5, .6, .35)); b_.rotation_euler = (rd.uniform(-.4, .4), rd.uniform(-.4, .4), t)
    [tama((x + math.cos(t) * .31, math.sin(t) * .22, h + .08), .022, mat("mi", "#D8322B", .25, coat=.6)) for t in [TAU * i / 7 for i in range(7)]]
    for o in set(bpy.data.objects) - old:
        if o.parent is None: o.location += V3(C)
def s_tobira():
    sora("#071433", "#2A4C86", .8); yukihara(); ie(112); omote(); naka(); teburu((0, 1.75, 0), 1.5, .9, .74); point((0, 1.0, 2.6), 90, "#FFD09A", .3); point((-.6, 2.6, 2.4), 60, "#FFC080", .3); light((-4, -6, 6), (0, 0, 1.6), 160, "#BFD2FF", 3); yuki(200, ((-3, 3), (-5, -.8), (0, 5)), 5, r=(.006, .014), keep=(0, 1.3, .8, 0)); cam((.10, -4.4, 1.55), (.02, .6, 1.24), 47, 5)
def s_heya1():
    sora("#071433", "#2A4C86", .4, False); naka(0); teburu((0, 1.55, 0)); okuri((.0, .98, .74), (.22, .20, .15), "#2F7FB8", "#FFCF5A", .2); point((0, .6, 2.8), 110, "#FFD9A8", .4); point((-1.4, 3.0, 2.4), 60, "#FFC080", .3); light((0, -1.8, 2.6), (0, 1.6, .9), 70, "#FFE6C8", 1.6); cam((.15, -2.15, 1.95), (0, 1.9, 1.08), 42, 4)
def masetto(C, k=1.0):
    """麻雀牌のセット（えんじ色の箱）: 左に萬子・まん中に点棒とサイコロ・右に字牌。単位は牌（TW など）"""
    old = set(bpy.data.objects); en, si = mat("enji", "#5E1A2C", .5, coat=.3), mat("shiki", "#3A1220", .7); W_, D_ = 3.9, 2.75; box((0, 0, .04), (W_, D_, .08), si); [box((sx * W_ / 2, 0, .20), (.08, D_ + .08, .42), en, bev=.03) for sx in (-1, 1)]; [box((0, sy * D_ / 2, .20), (W_, .08, .42), en, bev=.03) for sy in (-1, 1)]; [box((x, 0, .17), (.05, D_ - .1, .32), en, bev=.015) for x in (-.36, .36)]
    for side, L in ((-1, ["m1", "m2", "m3", "m4", "m5", "m6", "m7", "m8"]), (1, ["z1", "z2", "z3", "z4", "z5", "z6", "z7", "p1"])):
        for j, c in enumerate(L):
            for i in range(4): tile(c, (side * 1.14 + (i - 1.5) * (TL + .012), (3.5 - j) * (TW + .072), .08 + TT / 2), (0, 0, math.pi / 2 if side < 0 else -math.pi / 2), 1.0)
    for q, (c, n) in enumerate((("#D8322B", 1), ("#F5C400", 2), ("#1F6FD1", 4), ("#16A05A", 1), ("#F2F2EE", 5))): [box((-.22 + .036 * (i + sum((1, 2, 4, 1, 5)[:q])), .42, .14), (.030, 1.5, .06), mat("tb" + c, c, .35), bev=.01) for i in range(n)]
    for i, (x, y) in enumerate(((-.12, -.75), (.12, -.95))): box((x, y, .16), (.16, .16, .16), mat("sai", "#FBF8F0", .3), (0, 0, .3 * i), .03); tama((x, y, .24), .034, mat("mi", "#D8322B", .25, coat=.6), (1, 1, .3))
    e = add(bpy.data.objects.new("se", None)); [setattr(o, "parent", e) for o in set(bpy.data.objects) - old if o.parent is None and o != e]; e.location = C; e.scale = (k,) * 3; return e
def s_hako():
    """プレゼントの箱。戻り値＝（ふた, 麻雀セット）"""
    sora("#1A0B12", "#3A1A1C", .4, False); cyl((0, 0, -.02), 9, .02, mat("tsukue", "#5B2E1C", .5), 64); W_, D_, H = 4.7, 3.5, .95; a, r, u = mat("okA", "#C8281E", .5), mat("okrA", "#FFCF5A", .35, coat=.4), mat("ura", "#F7F2E8", .9); box((0, 0, .03), (W_, D_, .06), a)
    for s in (-1, 1): box((s * W_ / 2, 0, H / 2), (.10, D_ + .1, H), a, bev=.02); box((0, s * D_ / 2, H / 2), (W_, .10, H), a, bev=.02); box((0, s * (D_ / 2 + .008), H / 2), (.55, .11, H * 1.01), r, bev=.01); box((s * (W_ / 2 + .008), 0, H / 2), (.11, .55, H * 1.01), r, bev=.01)
    rd = random.Random(3)
    for i in range(130): t = rd.uniform(0, TAU); x, y = math.cos(t) * 2.15 * rd.uniform(.9, 1.02), math.sin(t) * 1.55 * rd.uniform(.9, 1.02); o = box((max(-2.2, min(2.2, x * 1.25)), max(-1.6, min(1.6, y * 1.25)), rd.uniform(.25, .55)), (.34, .05, .012), u, (rd.uniform(-1, 1), rd.uniform(-1, 1), rd.uniform(0, 3)), 0)
    se_ = masetto((0, 0, .36)); e = add(bpy.data.objects.new("futa", None)); old = set(bpy.data.objects); box((0, 0, 0), (W_ + .22, D_ + .22, .14), a, bev=.03); box((0, 0, .01), (.55, D_ + .25, .15), r, bev=.01); box((0, 0, .01), (W_ + .25, .55, .15), r, bev=.01); ribon((0, 0, .32), 3.4, r); [setattr(o, "parent", e) for o in set(bpy.data.objects) - old]; e.location = (0, 2.75, 1.85); e.rotation_euler = (math.radians(72), 0, 0)
    for k in range(30): ball((rd.uniform(-5, 5), rd.uniform(6, 9), rd.uniform(1.6, 8)), rd.uniform(.05, .10), mat("bk" + str(k % 3), ("#FFC870", "#FF6A4A", "#7BE08E")[k % 3], .5, 16), 12)
    light((-3.6, -4.4, 6.4), (0, 0, .4), 900, "#FFE9CC", 2.2); light((4, 1, 5), (0, 0, .4), 300, "#FFB08A", 1.6); point((0, 0, 1.6), 50, "#FFD98A", .4); cam((0, -6.6, 7.4), (0, .35, .55), 50, 5); return e, se_
def s_ki(): sora(); yukihara(); g = globals(); r0 = g["RYU"]; g["RYU"] = BENI; ki(); g["RYU"] = r0; yoru_light(); yuki(280, ((-4, 4), (-5, 9), (0, 7)), 5, keep=(0, 2, 1.5, 0)); cam((0, -9.4, 1.6), (0, 0, 2.30), 56, 5)
def s_lease():
    """牌のリース: 緑だけの牌（二三四六八索と發）を輪に。葉の輪に、赤いリボン"""
    sora("#1A0B12", "#3A1A1C", .5, False); box((0, .9, 2.4), (14, .1, 14), mat("tobira", "#7A2A22", .7)); C = V3((0, 0, 2.35)); lease(C, 1.45, seed=4, tama_=False, n=2600); n = 12
    for i in range(n): a = TAU * i / n + math.pi / 2 + math.pi / n; d = V3((math.cos(a), 0, math.sin(a))); face(RYU[i % 6], C + d * 1.50 + V3((0, -.42, 0)), V3((0, -1, 0)) + d * .10, d, 2.15)
    for i in range(n): a = TAU * i / n + math.pi / 2; tama(C + V3((math.cos(a) * 1.10, -.36, math.sin(a) * 1.10)), .062, mat("mi", "#D8322B", .25, coat=.6)); tama(C + V3((math.cos(a) * 1.94, -.30, math.sin(a) * 1.94)), .040, mat("dk", "#FFE3A0", .5, 18))
    light((-3, -5, 5), (0, 0, 2.4), 420, "#FFE9CC", 2); light((3.4, -4, 2), (0, 0, 2.2), 190, "#FFB08A", 1.6); cam((0, -9, 2.5), (0, 0, 2.25), 62, 5)
def s_illumi():
    """筒子のイルミネーション: 丸い絵を、電球に見立ててつなぐ"""
    sora(); yukihara(); w = mat("sen2", "#20302A", .6); q = 0; cs = ("#FFD35A", "#FF6A4A", "#4AE08A", "#4AA8FF")
    for r_, (z, y, n) in enumerate(((3.95, .5, 4), (2.95, .1, 5), (1.95, -.3, 4))):
        X = [(-2.1 + 4.2 * i / (n * 4), z + .22 - .42 * math.sin(math.pi * i / (n * 4))) for i in range(n * 4 + 1)]; [bou((a[0], y, a[1]), (b[0], y, b[1]), .016, w) for a, b in zip(X, X[1:])]
        for i in range(n):
            x, zz = X[i * 4 + 2]; c = f"p{(q * 4) % 9 + 1}"; q += 1; o = tile(c, (x, y - .04, zz - TL * .95), (math.pi / 2, .10 * math.sin(q * 2.1), 0), 1.85); point((x, y - .75, zz - .30), 7, cs[q % 4], .08)
        for i in range(n * 4 + 1):
            if i % 4 != 2: c = cs[(i + r_) % 4]; tama((X[i][0], y - .02, X[i][1] - .06), .050, mat("dq" + c, c, .4, 11), (1, 1, 1.3))
    light((-2, -6, 4), (0, 0, 2.8), 330, "#FFF1DC", 2.4); light((0, 4, 5), (0, 0, 2.6), 260, "#7FA8FF", 2); yuki(280, ((-4, 4), (.9, 9), (0, 7)), 5); cam((0, -9.2, 2.2), (0, 0, 2.55), 66, 5)
def s_kurosu():
    """九索のテーブルクロス: 縦と横を交互に置くと、赤と緑のチェックになる"""
    sora("#1A0B12", "#3A1A1C", .4, False); box((0, 0, -.12), (5.4, 5.4, .2), mat("kiA", "#6B4128", .6), bev=.05); box((0, 0, -.01), (4.7, 4.7, .04), mat("mt", "#1F6B45", .95), bev=.02); g = TL * 1.045; n = 13
    for i in range(n):
        for j in range(n): tile("s9", ((i - (n - 1) / 2) * g, (j - (n - 1) / 2) * g, TT / 2 + .01), (0, 0, math.pi / 2 * ((i + j) % 2)), 1.0)
    light((-3, -3.4, 5), (0, 0, 0), 420, "#FFF1DC", 2); light((3.4, 2, 4), (0, 0, 0), 180, "#FFB08A", 1.6); cam((-.5, -3.9, 5.2), (0, -.10, 0), 60, 5)
def furu(n, box_, seed=3, k=(.55, 1.15), keep=None):
    """雪に混ざって降る「白」"""
    rd = random.Random(seed); L = []
    while len(L) < n:
        p = V3([rd.uniform(*b) for b in box_])
        if keep and math.hypot(p.x - keep[0], p.z - keep[1]) < keep[2]: continue
        L.append(tile("z5", p, (math.pi / 2 + rd.uniform(-.75, .75), rd.uniform(-.9, .9), rd.uniform(-.75, .75)), rd.uniform(*k)))
    return L
def s_shiro():
    """締め: 家の窓から、だんだん引く。空から「白」が、雪のように降る"""
    sora("#071433", "#2A4C86", .8); yukihara(size=90); ie(); omote(); tsuki((5.2, 38, 15.5), 2.6)
    for x, y, k in ((-6.4, 5.5, .95), (6.6, 7.0, .9), (1.2, 12.0, .95)): old = set(bpy.data.objects); ie(); L = set(bpy.data.objects) - old; e = add(bpy.data.objects.new("ie", None)); e.location = (x, y, .1); e.scale = (k,) * 3; [setattr(o, "parent", e) for o in L if o.parent is None]
    for x, y, r in ((-3.9, 1.8, .7), (4.3, 2.4, .8), (-8.8, 3.5, .8), (9.0, 4.0, .7), (-2.6, 10, .7)): old = set(bpy.data.objects); momi(r, r * 2.7, .25, 1500, int(x * 7) + 99); [setattr(o, "location", o.location + V3((x, y, 0))) for o in set(bpy.data.objects) - old]
    furu(64, ((-5.2, 5.2), (-11, 5), (.8, 13.5)), 3, (.9, 1.7), (0, 2.3, 2.2)); light((-5, -10, 10), (0, 0, 2), 1100, "#CFDDFF", 4); light((4, -14, 4), (0, -6, 6), 500, "#FFE3BC", 3); yuki(420, ((-8, 8), (-12, 10), (0, 14)), 5, r=(.014, .036)); cam((.6, -19.5, 5.6), (0, 0, 4.1), 44, 8)
SHOTS = dict(shiro=s_shiro, sora=s_sora, ie=s_ie, tobira=s_tobira, heya1=s_heya1, hako=s_hako, ki=s_ki, lease=s_lease, illumi=s_illumi, kurosu=s_kurosu, kyuso=s_kyuso, owari=s_owari, cake=s_cake, wakeru=s_wakeru, tree=s_tree, te=s_te, kujaku=s_kujaku, shichi=s_shichi)
if __name__ == "__main__":
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(arg("--samples", "24")); sc.cycles.use_denoising = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.resolution_x, sc.render.resolution_y = map(int, arg("--size", "360x640").split("x"))
    for nm in arg("--shots", ",".join(SHOTS)).split(","):
        t0 = time.time(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]; _MC.clear(); SHOTS[nm](); sc.view_settings.exposure = {"cake": .15, "shichi": .1, "heya1": 0, "tobira": -.1, "hako": 0, "lease": 0, "kurosu": .1}.get(nm, -.45); sc.render.filepath = os.path.join(OUT, nm + ".png"); bpy.ops.render.render(write_still=True); print("SHOT", nm, round(time.time() - t0), flush=True)

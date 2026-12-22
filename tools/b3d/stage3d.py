# -*- coding: utf-8 -*-
"""「牌の原っぱ」: まとめ画像・キャラ選びなどの背景に使う場所（人なし）。scene.py --scene stage から読む。考え方は docs/design-basics.md
背景の色の板ではなく、卓の緑（フェルト）の原っぱに、麻雀の道具でできた世界を作る: 台＝大きな牌・さく＝点棒・石＝サイコロ・花＝チップ・看板は木
  PH_CACHE=… <bpy> scene.py --scene stage --plate matome|dress --size 1080x1350 --samples 64 --tex <牌の絵> --out <出力>
書き出す stage_<plate>.png と、字や人をのせる場所 stage_<plate>.json（画面の座標）"""
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "towns3d.py"), encoding="utf-8").read(), "towns3d.py", "exec")); kit()
PLATE = arg("--plate", "matome"); V3 = Vector; rj = random.Random(5)
def soft(name, col, rough=.75, var=.06, scale=5, **kw): return pmat(name, col, rough, var, scale, **kw)
GRASS = soft("st_grass", "#A5E07C", .9, .10, 1.6, bump=.05); GRASS2 = soft("st_grass2", "#93D07A", .9, .08, 2.0); PATH = soft("st_path", "#FBE3B0", .9, .08, 2.5); IV = soft("st_iv", "#FFF9EA", .32, .02); GB = soft("st_gb", "#1F9A74", .35, .04)
WOODS = soft("st_wood", "#C98B52", .7, .16, 6, bump=.12, dark="#A86C3A"); WOODL = soft("st_woodl", "#F4CD96", .7, .08, 6, bump=.06, dark="#E3B070"); TRNK = soft("st_trunk", "#D09A68", .85, .15, 5, bump=.2)
LEAF1 = soft("st_leaf1", "#7CD07A", .8, .10, 3, bump=.18, dark="#5DB867"); LEAF2 = soft("st_leaf2", "#A4DE74", .8, .10, 3, bump=.18, dark="#7CC75C"); ORG = soft("st_org", "#F2803A", .45, .04); RED = soft("st_red", "#E2574C", .45, .04); YEL = soft("st_yel", "#F7C945", .45, .04); BLU = soft("st_blu", "#4FA3D8", .45, .04)
def rolling():
    """ゆるく丸い地面（遠くへ行くほど下がる。まっすぐな地平線にしない）"""
    n = 90; W, D = 60, 60; V = []; F = []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -W / 2 + W * i / n; y = -14 + D * j / n; V.append((x, y, -.0065 * max(0, y - 1) ** 2 + .10 * math.sin(x * .35 + 1) * math.sin(y * .3) * min(1, max(0, (abs(x) - 3) / 4)) - .004 * x * x * min(1, max(0, y / 6))))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
    me = bpy.data.meshes.new("land"); me.from_pydata(V, [], F); me.materials.append(GRASS); [setattr(p, "use_smooth", True) for p in me.polygons]; o = bpy.data.objects.new("land", me); add(o)
def gz(x, y): return -.0065 * max(0, y - 1) ** 2 + .10 * math.sin(x * .35 + 1) * math.sin(y * .3) * min(1, max(0, (abs(x) - 3) / 4)) - .004 * x * x * min(1, max(0, y / 6))
def blob_ground(name, c, rx, ry, m, seed, z=.012):
    n = 120; r2 = random.Random(seed); ph = [r2.uniform(0, 6.28) for _ in range(3)]; V = [(c[0], c[1], gz(*c[:2]) + z)]
    for k in range(n):
        a = math.tau * k / n; w_ = 1 + .07 * math.sin(3 * a + ph[0]) + .05 * math.sin(5 * a + ph[1]) + .03 * math.sin(7 * a + ph[2]); x, y = c[0] + rx * w_ * math.cos(a), c[1] + ry * w_ * math.sin(a); V.append((x, y, gz(x, y) + z))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]); me.materials.append(m); o = bpy.data.objects.new(name, me); add(o)
def big_tile(name, x, y, w_, h, d=.95, code=None, tilt=0.0):
    """台になる大きな牌（象牙色の前・緑の背）。字は後からのせるので前は無地"""
    b = box(name, (w_, d * .74, h), (x, y - d * .13, h / 2), IV, bevel=.09); g = box(name + "g", (w_ * .998, d * .34, h * .998), (x, y + d * .36, h / 2), GB, bevel=.09)
    for o in (b, g): o.rotation_euler = (0, 0, tilt)
    return V3((x, y - d * .5, h))
def round_tree(name, x, y, s=1.0, leaf=None, fruit=None):
    z = gz(x, y); limb(name + "t", (x, y, z), (x, y, z + .75 * s), .15 * s, TRNK); lf = leaf or LEAF1
    for k, (r, h, off) in enumerate(((.78, 1.15, 0), (.68, 1.55, .06), (.48, 1.95, -.03))):
        o = sphere(f"{name}l{k}", r * s, (x + off, y, z + h * s), lf, (1, 1, .74))
        for q in range(9): a = math.tau * q / 9 + k; sphere(f"{name}b{k}{q}", .24 * s, (x + off + math.cos(a) * r * s * .82, y + math.sin(a) * r * s * .82, z + (h - .14) * s), lf, (1, 1, .8))
    if fruit:
        for a, h in ((-2.0, 1.25), (-1.1, 1.5), (-1.7, 1.75)): fruit(x + math.cos(a) * .78 * s, y + math.sin(a) * .78 * s, z + h * s)
def chip(x, y, z, m=None, rot=(1.2, 0, 0), s=1.0):
    m = m or rj.choice((RED, YEL, BLU, ORG)); o = cyl("cp", .10 * s, .035 * s, (0, 0, 0), m); o.location = (x, y, z); o.rotation_euler = rot; o2 = cyl("cp2", .062 * s, .038 * s, (0, 0, 0), IV); o2.location = (x, y, z); o2.rotation_euler = rot
def flower(x, y, m=None, s=1.0):
    """花: まん中がチップ、花びらが5枚"""
    z = gz(x, y); m = m or rj.choice((RED, YEL, BLU, ORG, IV)); limb("fs", (x, y, z), (x, y, z + .20 * s), .014 * s, LEAF1)
    for k in range(5): a = math.tau * k / 5; sphere("fp", .062 * s, (x + math.cos(a) * .07 * s, y - .02, z + .22 * s + math.sin(a) * .07 * s), m, (1, .45, 1))
    sphere("fc", .045 * s, (x, y - .045 * s, z + .22 * s), YEL if m != YEL else ORG, (1, .6, 1)); sphere("lf", .06 * s, (x + .06 * s, y, z + .06 * s), LEAF2, (1.3, .5, .5))
def die(x, y, s, rot):
    b = box("die", (s, s, s), (x, y, gz(x, y) + s * .5), IV, bevel=s * .16); b.rotation_euler = (0, 0, rot); R_ = Matrix.Rotation(rot, 3, "Z")
    def pip(p, n, m, r): o = sphere("pip", r, tuple(V3((x, y, gz(x, y) + s * .5)) + R_ @ V3(p)), m, tuple(.35 if abs(c) > .5 else 1 for c in n)); o.rotation_euler = (0, 0, rot)
    pip((0, 0, s * .5), (0, 0, 1), RED, s * .15)
    for a, c in ((-.22, -.22), (.22, .22), (0, 0), (-.22, .22), (.22, -.22)): pip((a * s, -s * .5, c * s), (0, 1, 0), soft("pipk", "#4A3A30", .5), s * .075)
    for a, c in ((-.2, -.2), (.2, .2)): pip((s * .5, a * s, c * s), (1, 0, 0), soft("pipk", "#4A3A30", .5), s * .075)
def stick_fence(x0, x1, y, step=.34):
    """点棒のさく"""
    n = int((x1 - x0) / step)
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n; z = gz(x, y); h = .62 + .05 * math.sin(k * 2.1); b = box("stk", (.12, .05, h), (x, y, z + h / 2), IV, bevel=.02); b.rotation_euler = (0, math.radians(3 * math.sin(k * 1.7)), 0)
        c = (RED, BLU, YEL)[k % 3]; sphere("std", .028, (x, y - .027, z + h * .62), c, (1, .4, 1)); [sphere("std2", .014, (x + e * .03, y - .027, z + h * .62 + g_ * .07), BLU if c != BLU else RED, (1, .4, 1)) for e in (-1, 1) for g_ in (-1, 1)]
    for h in (.2, .42): limb("strl", (x0 - .1, y + .04, gz(x0, y) + h), (x1 + .1, y + .04, gz(x1, y) + h), .022, WOODL)
def cloud(x, y, z, s):
    m = glow("st_cloud", "#FFFFFF", .55)
    for dx, dz, r in ((-.9, 0, .6), (-.3, .25, .8), (.45, .15, .7), (1.0, -.05, .5)): sphere("cl", r * s, (x + dx * s, y, z + dz * s), m, (1.15, .5, .75))
def sign(x, y, w_, h, z0, tilt=0.0):
    """木の看板（板3枚を少しずらす・ふちは丸い）"""
    for sx in (-1, 1): limb("sgp", (x + sx * w_ * .36, y + .06, gz(x, y)), (x + sx * w_ * .36, y + .06, z0 + h * .8), .055, TRNK)
    for k in range(3): b = box(f"sgb{k}", (w_ * (1.0, 1.035, .985)[k], .10, h / 3 * 1.0), (x + (.0, .03, -.02)[k], y, z0 + h * (k + .5) / 3), WOODL if k % 2 else soft("st_wood3", "#EFC288", .7, .08, 6, bump=.06, dark="#DDA868"), bevel=.03); b.rotation_euler = (0, tilt + math.radians((.5, -.6, .4)[k]), 0)
    for sx in (-1, 1): sphere("nail", .025, (x + sx * w_ * .42, y - .055, z0 + h * .84), YEL, (1, .5, 1))
    return V3((x, y - .06, z0 + h / 2))
rolling(); ANC = {}
w = bpy.data.worlds.new("sw"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]; tc = nt.nodes.new("ShaderNodeTexCoord"); sx_ = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sx_.inputs[0]); nt.links.new(sx_.outputs["Z"], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0])
cr.color_ramp.elements[0].position = .0; cr.color_ramp.elements[0].color = hexc("#D8F3F0"); cr.color_ramp.elements[1].position = .42; cr.color_ramp.elements[1].color = hexc("#6CC6EA"); bg.inputs[1].default_value = .95
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.0; sun.angle = math.radians(6); sun.color = (1.0, .95, .84); so = bpy.data.objects.new("sun", sun); add(so); so.rotation_euler = (math.radians(42), math.radians(-10), math.radians(-32))
cd_ = bpy.data.cameras.new("stc"); cd_.sensor_fit = "HORIZONTAL"; cam = bpy.data.objects.new("stc", cd_); add(cam); sc.camera = cam
if PLATE == "matome":
    blob_ground("plaza", (0, -.7), 3.2, 1.9, PATH, 3); ANC["p1"] = big_tile("bt1", 0, .1, 1.25, 1.02); ANC["p2"] = big_tile("bt2", -1.27, -.12, 1.15, .74, tilt=.05); ANC["p3"] = big_tile("bt3", 1.27, -.12, 1.15, .56, tilt=-.05)
    ANC["title"] = sign(0, 1.6, 3.5, .92, 3.05, math.radians(-1.2)); round_tree("tr1", -2.9, 2.7, 1.25, LEAF1, lambda x, y, z: chip(x, y, z, RED)); round_tree("tr2", 3.0, 3.1, 1.35, LEAF2, lambda x, y, z: chip(x, y, z, YEL)); round_tree("tr3", -4.6, 6, 1.4, LEAF2); round_tree("tr4", 5.2, 7, 1.5, LEAF1); round_tree("tr5", 1.6, 9, 1.4, LEAF1); round_tree("tr6", -1.5, 9.5, 1.3, LEAF2)
    stick_fence(-2.5, -1.35, 1.55); stick_fence(1.35, 2.5, 1.55); die(-2.35, -.75, .42, .5); die(2.42, -1.0, .34, -.35); die(2.12, -.62, .26, .9)
    for x, y in ((-2.1, -1.55), (-1.75, -1.85), (-2.45, -1.75), (2.0, -1.75), (2.4, -1.6), (-2.6, .5), (2.7, .4), (2.35, .75), (-2.2, .85), (1.55, -2.1)): flower(x, y)
    cloud(-3.6, 16, 5.6, 1.3); cloud(4.4, 18, 7.2, 1.6); cam.location = (0, -7.9, 2.55); tg = V3((0, 0, 1.52)); cd_.lens = 50
else:      # dress＝キャラ選び。まん中に台1つ、手前に6人がならぶ土の道、うしろに服のかかった点棒の物干し
    blob_ground("plaza", (0, .1), 1.9, 1.2, PATH, 4); blob_ground("path", (0, -2.35), 3.2, .62, PATH, 9); ANC["p1"] = big_tile("bt1", 0, .2, 1.5, .42, 1.2)
    ANC["title"] = sign(0, 1.9, 2.7, .62, 3.15, math.radians(1.0)); round_tree("tr1", -2.2, 2.6, 1.2, LEAF1, lambda x, y, z: chip(x, y, z, RED)); round_tree("tr2", 2.4, 3.2, 1.3, LEAF2, lambda x, y, z: chip(x, y, z, YEL)); round_tree("tr5", .4, 9, 1.4, LEAF1); round_tree("tr6", -2.5, 9.5, 1.3, LEAF2)
    stick_fence(-2.2, -.9, 1.5); stick_fence(.9, 2.2, 1.5); die(-1.45, -.5, .32, .5); die(1.5, -.35, .28, -.35)
    for x, y in ((-1.5, -1.25), (1.35, -1.3), (1.6, -1.15), (-1.75, .6), (1.8, .5), (-1.3, -3.2), (1.2, -3.3), (-.4, -3.35)): flower(x, y)
    for k in range(6): ANC[f"s{k}"] = V3((-1.38 + k * .552, -2.35, .0))
    cloud(-2.6, 16, 7.2, 1.2); cloud(3.0, 18, 5.4, 1.4); cam.location = (0, -8.8, 3.1); tg = V3((0, 0, 1.05)); cd_.lens = 72
cam.rotation_euler = (tg - cam.location).to_track_quat("-Z", "Y").to_euler()
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; r.resolution_x, r.resolution_y = SIZE; r.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "Standard"; sc.cycles.max_bounces = 4; sc.view_settings.exposure = .22
bpy.context.view_layer.update(); out_ = {}
for k, p in ANC.items(): v = world_to_camera_view(sc, cam, p); v2 = world_to_camera_view(sc, cam, p + V3((0, 0, 1))); out_[k] = [round(v.x * SIZE[0], 1), round((1 - v.y) * SIZE[1], 1), round((v2.y - v.y) * SIZE[1], 1)]      # x, y, 1m の高さ（画素）
json.dump(out_, open(os.path.join(OUT, f"stage_{PLATE}.json"), "w")); r.filepath = os.path.join(OUT, f"stage_{PLATE}.png"); bpy.ops.render.render(write_still=True); print("STAGE", PLATE, out_, flush=True)

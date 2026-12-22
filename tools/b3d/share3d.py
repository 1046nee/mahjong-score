# -*- coding: utf-8 -*-
"""SNSで共有する結果の画像（docs/share-image.md）の部品。scene.py --scene share から読む。
  felt.png … 灯りの落ちた卓（背景 1080×1440）／ front.png・back.png … 立てた牌の表（無地）と裏（背景なし）。字は端末の Canvas で表に彫る
  <bpy> scene.py --scene share --tiles3d assets/tiles3d --size 1080x1440 --samples 48 --out <出力> [--only felt,front,back]"""
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
ONLY = arg("--only", "felt,front,back").split(","); r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; r.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("shw"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
def area(loc, tgt, e, size, col="#FFFFFF", kind="AREA"):
    L = bpy.data.lights.new("a", kind); L.energy = e; L.color = hexc(col)[:3]
    if kind == "AREA": L.size = size
    else: L.spot_size = size; L.spot_blend = 1.0; L.shadow_soft_size = .15
    o = bpy.data.objects.new("a", L); add(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
cd_ = bpy.data.cameras.new("shc"); cam = bpy.data.objects.new("shc", cd_); add(cam); sc.camera = cam
def look(loc, tgt): cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
if "felt" in ONLY:
    m = bpy.data.materials.new("felt2"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .95; b.inputs["Sheen Weight"].default_value = .6
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 420; n.inputs["Detail"].default_value = 6; cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = hexc("#0D4A52"); cr.color_ramp.elements[1].color = hexc("#1C7A80"); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .002
    g = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(g.outputs["Position"], n.inputs["Vector"]); nt.links.new(n.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs[0], b.inputs["Base Color"]); nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); bpy.context.object.data.materials.append(m)
    # 奥にぼけた牌と点棒（卓の気配）
    rj = random.Random(4); codes = ["m1", "p5", "s7", "z6", "p9", "m9", "s1", "z1", "p2", "z7", "m5", "s3"]
    for k in range(44): x = rj.uniform(-.62, .62); y = rj.uniform(.20, .72); tile(rj.choice(codes), (x, y, 0), None, rj.choice(("lie", "down", "lie")), rj.uniform(0, 6.28))
    bg.inputs[0].default_value = hexc("#061E24"); bg.inputs[1].default_value = .8; area((0, .05, 1.5), (0, -.05, 0), 150, .80, "#FFF0D2", "SPOT"); area((-.9, .9, .8), (0, .5, 0), 16, .8, "#7FE0E6")
    cd_.lens = 46; cd_.sensor_fit = "HORIZONTAL"; look((0, -1.05, .62), (0, .10, .06)); cd_.dof.use_dof = True; cd_.dof.focus_distance = 1.12; cd_.dof.aperture_fstop = .9; cd_.clip_start = .01
    r.film_transparent = False; r.resolution_x, r.resolution_y = SIZE; r.filepath = os.path.join(OUT, "felt.png"); bpy.ops.render.render(write_still=True); print("SHARE felt", flush=True)
for k in ("front", "back"):
    if k not in ONLY: continue
    for o_ in list(bpy.data.objects):
        if o_ is not cam: bpy.data.objects.remove(o_, do_unlink=True)
    o = tile("z5", (0, 0, 0), None, "stand", 0 if k == "front" else math.pi); bpy.context.view_layer.update()
    if k == "back": o.location = (0, 0, TL / 2)
    r.film_transparent = True; r.image_settings.color_mode = "RGBA"; bg.inputs[0].default_value = (.9, .95, 1, 1); bg.inputs[1].default_value = .42; r.resolution_x, r.resolution_y = 560, 760
    area((-.10, -.16, .20), (0, 0, TL / 2), .55, .10, "#FFF3DE"); area((.16, -.12, .08), (0, 0, TL / 2), .16, .12, "#DDF4FF"); area((0, .10, .14), (0, 0, TL), .5, .06)
    cd_.dof.use_dof = False; cd_.lens = 85; cd_.sensor_fit = "VERTICAL"; cd_.clip_start = .001; look((.028, -.165, TL / 2 + .036), (0, 0, TL / 2 + .0005)); cd_.sensor_height = 27
    r.filepath = os.path.join(OUT, k + ".png"); bpy.ops.render.render(write_still=True); print("SHARE", k, flush=True)

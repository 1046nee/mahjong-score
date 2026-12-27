# -*- coding: utf-8 -*-
"""アプリのアイコン用の、Mリーグ風の全身の絵（2026-12-28 ユーザーの依頼）。scene.py --scene zenshin
  scene.py --scene zenshin --roster <roster.json> --who "p05:2019-20,p05:2026-27" --size 480x640 --samples 24 --out <出力先>
  p20:t03:2018-19 … そのシーズンに別のチームにいた人（t03 のユニフォーム）
体は動画の人と同じ（gakuen3d.py の place_player で立たせる）。背景は透明・足もとの影なし。出力 <id>_<シーズン>.png
"""
def scene_():
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"].inputs; b[0].default_value = hexc("#E6EEF0"); b[1].default_value = .85
    for k, (loc, e, z, c) in enumerate((((-1.7, -3.0, 2.7), 95, 2.0, "#FFF4E4"), ((2.0, -2.2, 1.6), 38, 2.4, "#E8F2FF"), ((.6, 2.2, 2.6), 95, 1.6, "#FFFFFF"))):
        d = bpy.data.lights.new(f"Z{k}", "AREA"); d.energy = e; d.size = z; d.color = hexc(c)[:3]; o = bpy.data.objects.new(f"Z{k}", d); add(o); o.location = loc; o.rotation_euler = (Vector((0, 0, .75)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; r.film_transparent = True; r.resolution_x, r.resolution_y = SIZE; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; sc.view_settings.view_transform = "Standard"
    c = bpy.data.cameras.new("cam"); c.type = "PERSP"; c.lens = 85; c.sensor_fit = "VERTICAL"; c.sensor_height = 24; o = bpy.data.objects.new("cam", c); add(o); sc.camera = o; return o
def box_of(root):
    """描く部品の、上下と左右の端"""
    bpy.context.view_layer.update(); P = [q.matrix_world @ v.co for q in root.children_recursive if q.type == "MESH" and not q.hide_render for v in q.data.vertices]; return min(p.z for p in P), max(p.z for p in P), min(p.x for p in P), max(p.x for p in P)
CAMERA = scene_()      # 大きさは全員同じ（背の差を残す）
_R["people"].update(gm=dict(name="", team="t01", gender="m", hair=[arg("--kami_m", "short_bangs"), "#1E1A18"], eyes="pachi", mouth="smile"), gf=dict(name="", team="t01", gender="f", hair=[arg("--kami_f", "ponytail"), "#3A2A22"], eyes="matsuge", mouth="smile", strands=True))      # だれでもない人（ユニフォームだけを選ぶ時。gm:t03:2018-19 / gf:…）
for n, w_ in enumerate(arg("--who", "").split(",")):
    a = w_.split(":"); pid, season = ":".join(a[:-1]), a[-1]; SEASON = season; P_ = person(_R, pid); nm = f"w{n}"; idx = 300 + n; old = set(bpy.data.objects)
    PRE[nm] = (idx, build_player(idx, P_)); root = place_player(nm, Vector((0, 0, 0)), math.pi, 1.0, "talk", desk=False, chair=False, stand=True)
    B = PEOPLE[nm]["body"]; B["head"].rotation_euler[2] = 0; z0, z1, x0, x1 = box_of(root); h = float(arg("--h", "1.62")); D = h / (2 * math.tan(math.atan(12 / 85))); CAMERA.location = (0, -D, z0 + h * .52 + .10); CAMERA.rotation_euler = (Vector((0, 0, z0 + h * .5 - .035)) - CAMERA.location).to_track_quat("-Z", "Y").to_euler()
    print("ZEN", w_, "背", round(z1 - z0, 3), "幅", round(x1 - x0, 3), flush=True); sc.render.filepath = os.path.join(OUT, "_".join(a[:-1] if a[0][0] == "g" else a[:1]) + f"_{season}.png"); bpy.ops.render.render(write_still=True)
    for o in [o for o in bpy.data.objects if o not in old]: bpy.data.objects.remove(o, do_unlink=True)

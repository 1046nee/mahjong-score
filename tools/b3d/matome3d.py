# -*- coding: utf-8 -*-
"""「会のまとめ」画像に使う、3Dキャラの切り抜き（背景なしの PNG）を描く。scene.py --scene matome から読む。
アプリの画像（Canvas）は、この絵を重ねて作る想定＝サーバーの計算はいらない。座る人は架空（名前なし・チームの柄なし）。
  <bpy> scene.py --scene matome --roster … --size 600x900 --samples 48 --out <出力> [--only 0:win,2:cry]
姿勢: win＝両手を上げる／wave＝手をふる／clap＝胸の前で手を合わせる／cry＝うなだれる"""
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
def P_(cols, hair, eyes="pachi", fem=False, **kw): return dict(uniform=("lines", cols), collar="#FFFFFF", hair=hair, build=.86 if fem else 1.0, height=.95 if fem else 1.0, eyes=eyes, fem=fem, **kw)
LOOK = [P_(["#F2B632"] * 2, ("short_messy", "#6B4226"), "nikkori"), P_(["#E86A8A"] * 2, ("bob", "#3A241A"), "matsuge", True), P_(["#3AA6A0"] * 2, ("mush", "#2A211D"), "pachi", glasses="#2A2A2A"), P_(["#5B7FD0"] * 2, ("wavy", "#4A3426"), "tare")]
if arg("--who", ""): LOOK = [person(_R, x) for x in arg("--who", "").split(",")]      # 名簿の人（素材リポジトリの中だけで使う見本）
if arg("--styles", ""): LOOK = json.load(open(arg("--styles", ""), encoding="utf-8")); LOOK = [dict(p, uniform=tuple(p["uniform"]), hair=tuple(p["hair"])) for p in LOOK]
JOBS = [(int(a), b) for a, b in (x.split(":") for x in arg("--only", "0:win,1:wave,2:clap,3:cry").split(","))]
key_ = ""; SPECIAL.clear()
for i, p_ in enumerate(LOOK): PRE[f"m{i}"] = (300 + i, build_player(300 + i, p_)); place_player(f"m{i}", Vector((i * 6, 0, 0)), math.radians(180), 1.0, "sit", desk=False, chair=False, stand=True)
w = bpy.data.worlds.new("mw"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.92, .95, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
def area(n, loc, tgt, e, size, col):
    L = bpy.data.lights.new(n, "AREA"); L.energy = e; L.size = size; L.color = hexc(col)[:3]; o = bpy.data.objects.new(n, L); add(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
cd_ = bpy.data.cameras.new("mc"); cd_.lens = 70; cd_.sensor_fit = "VERTICAL"; cam = bpy.data.objects.new("mc", cd_); add(cam); sc.camera = cam
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; r.film_transparent = True; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.resolution_x, r.resolution_y = SIZE; sc.view_settings.view_transform = "Standard"
for i, act in JOBS:
    x = i * 6; ls = [area("k", (x - 1.6, -2.6, 2.6), (x, 0, 1), 120, 1.6, "#FFF1DE"), area("f", (x + 2.2, -2.2, 1.2), (x, 0, .9), 45, 2.2, "#DDEBFF"), area("r", (x + .6, 2.2, 2.4), (x, 0, 1.2), 110, 1.0, "#FFFFFF")]
    B = PEOPLE[f"m{i}"]["body"]; h = B["head"]
    if act == "win": pose_body(B, Vector((.25, -.74, 1.50)), Vector((-.25, -.74, 1.50))); h.rotation_euler = (math.radians(-10), 0, math.radians(4))
    elif act == "wave": pose_body(B, Vector((.27, -.72, 1.45)), Vector((-.178, -.76, .908))); h.rotation_euler = (math.radians(-4), math.radians(6), math.radians(-5))
    elif act == "clap": pose_body(B, Vector((.028, -.62, 1.02)), Vector((-.028, -.62, 1.02))); h.rotation_euler = (math.radians(-2), 0, math.radians(6))
    else: pose_body(B, Vector((.165, -.745, .905)), Vector((-.165, -.745, .905))); h.rotation_euler = (math.radians(26), math.radians(-5), 0)
    CZ = float(arg("--cz", ".80")); cam.location = (x + .35, -5.2, CZ + .27); cam.rotation_euler = (Vector((x, 0, CZ)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    for j in range(len(LOOK)): hide_tree(PEOPLE[f"m{j}"]["root"], j != i)
    for x_ in ("side", "spole", "seat", "back", "cpole", "cfoot"):
        o = bpy.data.objects.get(f"{x_}{300 + i}")
        if o: hide_tree(o)
    for ob in bpy.data.objects:
        if ob.name.startswith(f"btl{300 + i}"): ob.hide_render = True
    r.filepath = os.path.join(OUT, f"chara{i}_{act}.png"); bpy.ops.render.render(write_still=True); print("CHARA", i, act, flush=True)
    for l in ls: bpy.data.objects.remove(l, do_unlink=True)

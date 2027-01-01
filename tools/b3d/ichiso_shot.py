# -*- coding: utf-8 -*-
"""**一索の絵が、本物の鳥になる所**（どの動画でも、これを使う。2027-01-01 ユーザーの指定）。秒 u のならび:
  0.0 牌の絵（立てた牌の正面）→ T_UKU 絵がうき上がり、羽が1枚ずつ立体になる → T_NARABE 牌が右へ動き、絵と本物がならぶ（同じ姿・同じ角度）→ T_MAWARU 鳥だけが、その場で360度回る → T_TOMARU 絵と同じ姿にもどる
  setup() で物を作り、shot(u) で1コマ分を置く。返すのは鳥（消す時は clear()）。MUKI 度上から、長いレンズ（cam_shot）で撮る
見本: bpyvenv/bin/python tools/b3d/ichiso_shot.py <出力> --part i/n [--fps 30] [--only 秒,秒]"""
import bpy, math, sys, os
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ichiso3d as I3
T_UKU, T_NARABE, T_MAWARU, T_TOMARU, T_END = .70, 2.35, 3.30, 7.30, 8.10
TX, BX = .56, .66      # ならんだ時の、牌と鳥の間（左右）
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
es = lambda x: (lambda y: y * y * y * (y * (6 * y - 15) + 10))(min(1, max(0, x)))
H_ = {}
def setup(add=None):
    """牌を読みこむ。牌の絵の大きさは、鳥（500px＝1）とぴったり同じ"""
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "assets/tiles3d/s1.glb")); L = [o for o in bpy.context.selected_objects if o.type == "MESH"]; e = bpy.data.objects.new("ichi_hai", None); bpy.context.scene.collection.objects.link(e)
    k = 562 / I3.PX / .02344; ext = [v for o in L for v in [o.matrix_world @ Vector(c) for c in o.bound_box]]; ax = [max(v[i] for v in ext) - min(v[i] for v in ext) for i in range(3)]      # 読みこみのあとは Z が厚み
    for o in L: o.parent = e; o.matrix_parent_inverse = Matrix.Identity(4)
    th = max(v[2] for v in ext) * k; H_.update(e=e, k=k, th=th); return e
def oku(u):
    """牌の場所: 鳥のすぐ後ろ → 真うしろへ下がる → 右へ出きってから、前へ（尾羽をつきぬけない）"""
    q = es((u - T_NARABE + .55) / .95); b = es((u - T_UKU + .05) / .85); r = es((u - T_MAWARU + .15) / .8); return Vector((TX * q + 1.9 * r, lerp(.008, 1.0, b) - .62 * es((q - .80) / .20) + .8 * r, 0)), q
lerp = lambda a, b, t: a + (b - a) * t
def shot(u, t=None):
    p, q = oku(u); zc = (I3.V0 - 389) / I3.PX / I3._C; M = Matrix.Translation(p + Vector(((I3.U0 - 281) / I3.PX, H_["th"], zc))) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Diagonal((H_["k"], H_["k"] / I3._C, H_["k"], 1)); H_["e"].matrix_world = M
    f = es((u - T_UKU) / 1.45); kaiten = math.tau * es((u - T_MAWARU) / (T_TOMARU - T_MAWARU)) if u > T_MAWARU else 0
    if u < T_UKU: return None
    e = I3.ichiso(f, hane=.10 * math.sin((u - T_UKU) * 5) * es((u - T_UKU - .5) / .5) * (1 - es((u - T_NARABE + .6) / .5)), t=u, kubi=.0, yure=1 - es((u - T_NARABE + .5) / .4) * .7); c = Vector((.06, .06, 0)); e.matrix_world = Matrix.Translation(Vector((-BX * (q - es((u - T_MAWARU + .1) / .9)), 0, .004)) + c) @ Matrix.Rotation(-kaiten, 4, "Z") @ Matrix.Translation(-c); return e
def clear(e):
    if e is None: return
    for x in list(e.children_recursive) + [e]:
        me = x.data if x.type == "MESH" else None; bpy.data.objects.remove(x, do_unlink=True)
        if me and me.users == 0: bpy.data.meshes.remove(me)
def cam_shot(cm, u):
    """始めは絵に寄り、ならぶ時に引く。角度は、絵と本物が重なる MUKI 度のまま（回すのは鳥の方）"""
    a = es((u - .0) / .9); q = es((u - T_NARABE + .7) / 1.1); I3.cam(cm, 13, 0, at=(0, 0, lerp(.74, .68, q)), lens=lerp(lerp(lerp(182, 172, a), 105, q), 158, es((u - T_MAWARU + .1) / 1.0)))
if __name__ == "__main__":
    ar = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); sc = bpy.context.scene; fps = int(ar("--fps", 30)); i, n = map(int, ar("--part", "0/1").split("/"))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.30, .46, .40, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .9
    bpy.ops.mesh.primitive_plane_add(size=400); g = bpy.context.object; m = bpy.data.materials.new("mat"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"].inputs; b["Base Color"].default_value = (.010, .115, .066, 1); b["Roughness"].default_value = .95; b["Specular IOR Level"].default_value = .1; g.data.materials.append(m)
    for loc, en, sz in (((-3.0, -4.6, 5.0), 420, 2.2), ((3.6, -3.0, 2.6), 120, 3), ((.6, 4.0, 4.4), 260, 2)): bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object; l.data.energy = en; l.data.size = sz; l.visible_camera = False; l.rotation_euler = (Vector((.2, 0, .6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("c"); cm = bpy.data.objects.new("c", cd); sc.collection.objects.link(cm); sc.camera = cm; sc.render.engine = "CYCLES"; sc.cycles.samples = int(ar("--samples", 12)); sc.cycles.use_denoising = True; W_, H2 = map(int, ar("--size", "540x960").split("x")); sc.render.resolution_x, sc.render.resolution_y = W_, H2; sc.view_settings.view_transform = "Standard"; setup()
    F = [round(float(x) * fps) for x in ar("--only", "").split(",") if x] or list(range(0, int(T_END * fps)))
    for f in F[len(F) * i // n:len(F) * (i + 1) // n]:
        fn = f"{out}/f{f:04d}.png"
        if os.path.exists(fn): continue
        e = shot(f / fps); cam_shot(cm, f / fps); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); clear(e)

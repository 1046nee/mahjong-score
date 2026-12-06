# -*- coding: utf-8 -*-
"""浮き彫りの小物（封ろう・メダル）を Blender で書き出す。高さの地図（SVG を絵にしたもの）を面の形にして、上から写す。
  <bpyの入ったpython> emboss.py --kind seal|medal --design <名前> --mat <色> --out x.png [--size 400] [--samples 48] [--tilt 0]
  封ろう: ふちが不ぞろいに広がったろう（盛り上がり・小さなこぶ）→ 押しつけた丸いくぼみ → 中の絵が浮き出る（2026-12-05 ユーザーの写真）
  メダル: 厚い金属の円盤。縁は刻み、くぼんだ面に絵と数字が浮き出る
高さの地図は Playwright（Python 3.11 側）で作るので、先に --mkmap で作っておく: python3 emboss.py --mkmap <出力フォルダ>"""
import os, sys, math, io

def arg(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
HERE = os.path.dirname(os.path.abspath(__file__))
MAPS = arg("--maps", os.path.join(HERE, "_maps"))
G = 720                                    # 地図の細かさ

# ---------------- 高さの地図（白＝高い）。Python 3.11 + Playwright で作る ----------------
MARK = '''<g transform="translate(-30 -30)">
  <rect x="0" y="0" width="60" height="60" rx="11" fill="none" stroke="#fff" stroke-width="4"/>
  <rect x="9" y="9" width="42" height="42" rx="5" fill="#fff"/>
  <path d="M0 0 L9 9 M60 0 L51 9 M0 60 L9 51 M60 60 L51 51" stroke="#fff" stroke-width="2.4"/>
  <path d="M17 44 V18 h5 l8 13 l8 -13 h5 v26 h-5 V27 l-8 12 l-8 -12 v17 z" fill="#000"/></g>'''
def ring_text(r, txt, size, ls=0, start=-90):
    """文字を1つずつ円に沿って置く（ちょうど一周に均等に並べる）。上が start 度"""
    n = len(txt); o = ""
    for k, ch in enumerate(txt):
        if ch == " ": continue
        a = math.radians(start + 360 * k / n); x, y = r * math.cos(a), r * math.sin(a)
        o += (f'<text x="{x:.2f}" y="{y:.2f}" transform="rotate({math.degrees(a) + 90:.1f} {x:.2f} {y:.2f})" text-anchor="middle" dominant-baseline="central" '
              f'font-family="Georgia,serif" font-weight="700" font-size="{size}" fill="#fff">{ch}</text>')
    return o
def star(x, y, r):
    p = " ".join(f"{x + (r if k % 2 == 0 else r*.45) * math.cos(math.pi/2 + k*math.pi/5):.2f},{y - (r if k % 2 == 0 else r*.45) * math.sin(math.pi/2 + k*math.pi/5):.2f}" for k in range(10))
    return f'<polygon points="{p}" fill="#fff"/>'
def laurel(r, side):
    """月桂樹の片側: 下（-90°）から上へ 130° ぶん、葉と茎。side=1 は右、-1 は左（左右対称）"""
    o = f'<path d="M0 {r} A{r} {r} 0 0 {0 if side > 0 else 1} {side * r * math.sin(math.radians(130)):.1f} {-r * math.cos(math.radians(130)):.1f}" fill="none" stroke="#fff" stroke-width="2.4"/>'
    for k in range(10):
        a = math.radians(14 + k * 12.5)                     # 下からの角度
        x, y = side * r * math.sin(a), r * math.cos(a)
        tan = math.degrees(math.atan2(-math.sin(a), side * math.cos(a)))
        for off in (-1, 1):                                  # 茎の内と外に1枚ずつ
            ang = tan + off * 38 * side
            cx, cy = x + 6 * math.cos(math.radians(ang)), y + 6 * math.sin(math.radians(ang))
            o += f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="7" ry="3" transform="rotate({ang:.1f} {cx:.1f} {cy:.1f})" fill="#fff"/>'
    return o
DESIGNS = {
    # 封ろうの中（押した面の上で浮き出る所）
    "seal_mark": lambda: '<circle r="62" fill="none" stroke="#fff" stroke-width="2"/><circle r="45" fill="none" stroke="#fff" stroke-width="1.4"/>' + ring_text(50, "MAJASCO ★ SCORE RECORD ★ MAJASCO ★ SCORE RECORD ★", 10.5, .6) + f'<g transform="scale(.86) translate(0 -4)">{MARK}</g>' + '<text x="0" y="41" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="6" letter-spacing="1" fill="#fff">EST. 2026</text>',
    "seal_mono": lambda: '<circle r="62" fill="none" stroke="#fff" stroke-width="2"/>' + ring_text(52, "★RECORDED BY MAJASCO★RECORDED BY MAJASCO", 10) + '<text x="0" y="22" text-anchor="middle" font-family="Georgia,serif" font-style="italic" font-weight="700" font-size="74" fill="#fff">M</text>' + laurel(48, 1) + laurel(48, -1),
    # メダルの面
    "medal_a": lambda: "",            # 今の形（数字だけ）
    "medal_b": lambda: laurel(58, 1) + laurel(58, -1),
    "medal_c": lambda: '<rect x="-36" y="-46" width="72" height="92" rx="12" fill="#fff"/>',      # 牌の形の台（数字はその中に彫る）
    "medal_d": lambda: ring_text(60, "MAJASCO★SCORE RECORD★", 10) + f'<g transform="translate(0 -34) scale(.3)">{MARK}</g>',
}
def mkmap(out):
    from playwright.sync_api import sync_playwright
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": G, "height": G})
        for name, f in DESIGNS.items():
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 200" width="{G}" height="{G}" style="display:block;background:#000">{f()}</svg>'
            pg.set_content(f'<body style="margin:0">{svg}</body>'); pg.locator("svg").screenshot(path=os.path.join(out, name + ".png"))
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 200" width="{G}" height="{G}" style="display:block;background:#000"></svg>'
        pg.set_content(f'<body style="margin:0">{svg}</body>'); pg.locator("svg").screenshot(path=os.path.join(out, "num0.png"))   # 数字なし
        pg.locator("svg").screenshot(path=os.path.join(out, "nums0.png"))
        for n in "1234":       # メダルの数字
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 200" width="{G}" height="{G}" style="display:block;background:#000"><text x="0" y="0" text-anchor="middle" dominant-baseline="central" font-family="-apple-system,Helvetica,Arial,sans-serif" font-weight="900" font-size="104" fill="#fff">{n}</text></svg>'; pg.set_content(f'<body style="margin:0">{svg}</body>'); pg.locator("svg").screenshot(path=os.path.join(out, "num" + n + ".png"))
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 200" width="{G}" height="{G}" style="display:block;background:#000"><text x="0" y="0" text-anchor="middle" dominant-baseline="central" font-family="-apple-system,Helvetica,Arial,sans-serif" font-weight="900" font-size="74" fill="#fff">{n}</text></svg>'
            pg.set_content(f'<body style="margin:0">{svg}</body>'); pg.locator("svg").screenshot(path=os.path.join(out, "nums" + n + ".png"))
        b.close()
    print("maps", out)
if "--mkmap" in sys.argv: mkmap(arg("--mkmap")); sys.exit(0)

# ---------------- Blender ----------------
import bpy, numpy as np
from mathutils import Vector
from PIL import Image
KIND, DESIGN = arg("--kind", "seal"), arg("--design", "seal_mark")
MAT, OUT = arg("--mat", "green"), arg("--out", os.path.join(HERE, "out.png"))
SIZE, SAMPLES, TILT = int(arg("--size", "400")), int(arg("--samples", "48")), float(arg("--tilt", "0"))
NUM = arg("--num", "1")
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def hexc(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)
def load(name):
    a = np.array(Image.open(os.path.join(MAPS, name + ".png")).convert("L").resize((G, G)), dtype=np.float32) / 255
    return a[::-1]                                       # 上下（画像の上＝+Y）
def blur(a, n):
    for _ in range(n): a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a

N = G
ys, xs = np.mgrid[0:N, 0:N]; X = (xs + .5) / N * 2 - 1; Y = (ys + .5) / N * 2 - 1     # -1〜1
R = np.hypot(X, Y); TH = np.arctan2(Y, X)
rng = np.random.default_rng(int(arg("--seed", "3")))
if KIND == "seal":
    # ふちの形: 不ぞろいに広がったろう（大きな波＋小さなこぶ）
    # ふちの形は種ごとにちがう（写真: ほぼ丸いが、ゆるいでこぼこ・少しつぶれた所・小さなはみ出し）
    edge = np.full_like(R, .87 + rng.uniform(-.015, .015))
    for f in range(2, 14):
        edge += rng.uniform(0, .022 / (1 + f * .28)) * np.sin(f * TH + rng.uniform(0, 6.28))
    edge += rng.uniform(.0, .03) * np.cos(2 * (TH - rng.uniform(0, 3.14)))            # 少し楕円
    for k in range(rng.integers(1, 4)):                                                # 小さなはみ出し
        a0 = rng.uniform(0, 2 * np.pi); edge += rng.uniform(.015, .04) * np.exp(-((np.angle(np.exp(1j * (TH - a0)))) / rng.uniform(.12, .3)) ** 2)
    t = np.clip((edge - R) / .14, 0, 1)                   # ふちから内へ 0→1
    H = .10 * np.sin(t * np.pi / 2) ** .7                 # ふちは丸く盛り上がる
    ri = .70                                              # 押したくぼみの半径
    lip = np.exp(-((R - ri - .035) / .03) ** 2) * .03      # くぼみのまわりに押し出されたろうの盛り上がり
    H = H + lip * (R < edge)
    inside = R < ri
    H = np.where(inside, .075, H)                         # くぼみの底
    ramp = np.clip((R - (ri - .02)) / .03, 0, 1)
    H = np.where((R >= ri - .02) & (R < ri + .01), .075 + (H - .075) * ramp, H)
    d = blur(load(DESIGN), 2) * (R < ri - .02)
    H = H + d * .05                                       # 絵が浮き出る
    H = H + blur(rng.normal(0, 1, (N, N)).astype(np.float32), 8) * .0012   # ろうの細かいむら
    H = blur(H, 2); mask = R < edge
else:
    from scipy import ndimage
    def dome(a, h, w):                                       # 形の縁から内へ丸く盛り上がる（厚みのある浮き彫り）
        m = a > .5; dd = ndimage.distance_transform_edt(m) / N * 2
        return h * np.sqrt(np.clip(dd / w, 0, 1) * (2 - np.clip(dd / w, 0, 1)))
    edge = np.full_like(R, .96)
    H = np.full_like(R, .08) - .03 * (1 - R / .8) ** 2       # くぼんだ面（真ん中が少し低い）
    rim = R > .79
    H = np.where(rim, .17 - ((R - .87) / .09) ** 2 * .05, H)   # 厚く丸い縁
    H = H + (R > .915) * (np.cos(TH * 140) > 0) * .004             # 縁の外側の刻み
    H = np.where((R > .76) & (R <= .79), .08 + (R - .76) / .03 * .07, H)
    des = load(DESIGN)
    if DESIGN == "medal_c":
        H = H + dome(des, .04, .03) * (R < .76) - dome(load("nums" + NUM), .022, .012) * (R < .76)   # 牌の台に数字を彫る
    else:
        num = load("nums" + NUM) if DESIGN in ("medal_d", "medal_b") else load("num" + NUM)
        H = H + (dome(des, .03, .018) + dome(num, .085, .018)) * (R < .76)   # 数字は高く、縁は立てて（くっきり見える）
    H = blur(H, 1); mask = R < edge
    fall = np.clip((edge - R) / .04, 0, 1); H = H * (.25 + .75 * np.sqrt(fall))
    if DESIGN == "medal_d": pass
# 面を作る
verts = np.stack([X.ravel(), Y.ravel(), H.ravel()], 1).astype(np.float32)
idx = np.arange(N * N).reshape(N, N)
q = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)
q = q[mask.ravel()[q].all(1)]
HI = None
if KIND == "medal":                                         # 数字と縁（高い所）を別の材質にする（つやのある明るい金属）
    hi = (H > .1 + .02) | (R > .80)
    HI = hi.ravel()[q].mean(1) > .5
me = bpy.data.meshes.new("relief"); me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.ravel())
me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32))
me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", (np.arange(len(q)) * 4).astype(np.int32))
me.update(calc_edges=True); me.shade_smooth()
o = bpy.data.objects.new("relief", me); sc.collection.objects.link(o)
if KIND == "medal":
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=.955, depth=.22, location=(0, 0, -.1)); cyl = bpy.context.active_object
    bv = cyl.modifiers.new("b", "BEVEL"); bv.width = .03; bv.segments = 4; bpy.ops.object.shade_smooth()
    cyl.parent = o
o.rotation_euler = (math.radians(-TILT), math.radians(float(arg('--yaw', '0'))), 0)   # 傾き＋横のひねり（厚みが見える）

COL = {  # 封ろう: パールのような光沢のあるろう（写真）。メダル: 金属
    "green": ("#14574F", .45, .3), "blue": ("#26407F", .45, .3), "purple": ("#5E2A68", .45, .3), "red": ("#8C1F1E", .35, .25),
    "goldwax": ("#C9962A", .55, .28), "silverwax": ("#A9ADB3", .55, .28), "bronzewax": ("#8E6A3A", .55, .28),
    "gold": ("#D9A030", 1.0, .22), "silver": ("#C3C8CF", 1.0, .2), "bronze": ("#A8612F", 1.0, .27), "iron": ("#6C7076", 1.0, .3), "redmetal": ("#B0303D", .85, .3),
}[MAT]
m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = hexc(COL[0]); b.inputs["Metallic"].default_value = COL[1]; b.inputs["Roughness"].default_value = COL[2]
if KIND == "seal": b.inputs["Coat Weight"].default_value = .25; b.inputs["Coat Roughness"].default_value = .3
CLEAN = "--clean" in sys.argv          # ページになじむ控えめな版: むら・くすみなし、アプリの色、なめらかな金属
if CLEAN:
    APPC = {"gold": ("#C9961F", "#F6D27A"), "silver": ("#8E99A3", "#E3E8EC"), "bronze": ("#A5622C", "#E7A974"), "redmetal": ("#A82535", "#E9707E")}
    lo, hi_ = APPC.get(MAT, (COL[0], COL[0]))
    b.inputs["Base Color"].default_value = hexc(lo); b.inputs["Metallic"].default_value = .35; b.inputs["Roughness"].default_value = .6    # 地はつや消しで暗め
    m2 = bpy.data.materials.new("hi"); m2.use_nodes = True; b2 = m2.node_tree.nodes["Principled BSDF"]
    b2.inputs["Base Color"].default_value = hexc(hi_); b2.inputs["Metallic"].default_value = .35; b2.inputs["Roughness"].default_value = .3   # 数字と縁は明るくつや
    me.materials.append(m); me.materials.append(m2)
    if HI is not None:
        mi = np.where(HI, 1, 0).astype(np.int32); me.polygons.foreach_set("material_index", mi)
if KIND == "medal" and MAT in ("gold", "silver", "bronze", "iron", "redmetal") and not CLEAN:
    nt = m.node_tree; Nn = nt.nodes; Ln = nt.links
    ao = Nn.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .08
    nz = Nn.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 14; nz.inputs["Detail"].default_value = 8
    dark = tuple(c * (.32 if MAT != "silver" else .45) for c in hexc(COL[0])[:3]) + (1,)
    mx = Nn.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = dark; mx.inputs[7].default_value = hexc(COL[0])
    pw = Nn.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
    Ln.new(ao.outputs["AO"], pw.inputs[0]); Ln.new(pw.outputs[0], mx.inputs["Factor"])       # くぼみほど暗い（さび・くすみ）
    mx2 = Nn.new("ShaderNodeMix"); mx2.data_type = "RGBA"; mx2.blend_type = "MULTIPLY"; mx2.inputs["Factor"].default_value = .35
    Ln.new(mx.outputs[2], mx2.inputs[6]); Ln.new(nz.outputs["Color"], mx2.inputs[7]); Ln.new(mx2.outputs[2], b.inputs["Base Color"])
    rr = Nn.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = .38; rr.inputs["To Max"].default_value = .6
    Ln.new(nz.outputs["Fac"], rr.inputs["Value"]); Ln.new(rr.outputs["Result"], b.inputs["Roughness"])   # つや消し・むら
if not me.materials: me.materials.append(m)
for ob in sc.collection.objects:
    if ob.type == 'MESH' and ob is not o and not ob.data.materials: ob.data.materials.append(m)

# 光とカメラ
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .55, .55, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55 if KIND == 'seal' else .14
def light(loc, e, s=1.2):
    l = bpy.data.lights.new("l", "AREA"); l.size = s; l.energy = e; ob = bpy.data.objects.new("l", l); sc.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
if KIND == "medal": light((-2.4, 2.4, 2.6), 220); light((2.6, -1.5, 2.0), 45, 2.5); light((0, 0, 5), 8, 3)   # メダルは真上の光を弱く（平らな面が白く飛んだ）
else: light((-2.2, 2.6, 3.2), 260); light((2.6, -1.5, 2.0), 70, 2.5); light((0, 0, 5), 40, 3)
for k, (loc, sz) in enumerate((((-1.6, 1.8, 1.4), (.6, 2.4)), ((1.8, 1.2, 1.0), (.4, 2.0)))):   # 金属に映る白い板
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); p = bpy.context.active_object; p.scale = (*sz, 1)
    p.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("Z", "Y").to_euler()
    em = bpy.data.materials.new("e"); em.use_nodes = True; nn = em.node_tree.nodes; nn.remove(nn["Principled BSDF"])
    en = nn.new("ShaderNodeEmission"); en.inputs[1].default_value = (1.1 if KIND == "medal" else 4.0); em.node_tree.links.new(en.outputs[0], nn["Material Output"].inputs[0])
    p.data.materials.append(em); p.visible_camera = False; p.visible_shadow = False
cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 2.08; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co)
co.location = (0, 0, 5); sc.camera = co
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = SIZE; sc.render.film_transparent = True
sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = float(arg("--exposure", "-0.3"))
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = OUT
bpy.ops.render.render(write_still=True); print("done", OUT)

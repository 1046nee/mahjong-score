# -*- coding: utf-8 -*-
"""出身地マップ v3 の「町」（2026-12-18 ユーザーの指定: 日本地図に寄ったら、その町の中に選手がいる。
リアルな町の風景・風物詩・観光名所をしっかり描く。細かい所までこだわる。場所ごとに情景を設計する）。

chizu3d.py の名前空間で exec される（gakuen3d.py・scene.py の道具を使う）。町は地図から遠い所（TOWN_ORIGIN）に1つずつ組み、
地図に寄って雲を抜けたら、その町に切りかわる。1単位＝約1m（選手の背は約1.6m）。名所は本当の大きさに近く、遠くに置いて奥行きで見せる。
町ごとの設計は docs/video-3d.md「出身地マップ」の表。ここでは:
  道具（細かさの部品）: 角の丸い箱・材質（ノイズでむら・汚れ・瓦の段・窓の格子）・電柱と電線・自販機・街灯・木・あじさい・提灯・水面・石垣
  町: town_<名前>(O) が組んで、TOWNS[名前] に立つ場所・カメラ・時間帯・動き（anim）を返す
"""
import math, random
from mathutils import Vector

TR = random.Random(2018)
TOWNS = {}
ANIMS = []          # (町の名前, f(t))。その町を写すコマだけ動かす

# ---------------- 材質 ----------------
_PM = {}
def _nodes(m):
    nt = m.node_tree; return nt, nt.nodes["Principled BSDF"]
def pmat(name, col, rough=.6, var=.18, scale=6.0, bump=.0, metal=0.0, emit=0.0, ecol=None, dark=None):
    """むらのある材質: ノイズで色を少し暗く・明るくまぜる（のっぺりした単色にしない）。bump＝細かい凹凸の強さ"""
    if name in _PM: return _PM[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m)
    c = hexc(col); d = hexc(dark) if dark else (c[0] * (1 - var), c[1] * (1 - var), c[2] * (1 - var), 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = d; cr.color_ramp.elements[1].color = c
    cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[1].position = .65
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    if emit:
        bs.inputs["Emission Color"].default_value = hexc(ecol or col); bs.inputs["Emission Strength"].default_value = emit
    _PM[name] = m; return m

def glow(name, col, k=6.0):
    """光る物（提灯・窓・花火・ネオン）"""
    return pmat(name, col, .5, 0, emit=k)

def facade(name, wall, glass="#2B3440", lit="#FFD9A0", lit_frac=.0, win=(1.6, 3.2), frac=(.55, .5), emit=3.0):
    """ビルの壁: 窓の格子（レンガの模様で作る。目地＝壁・レンガ＝窓）。夜は lit_frac の割合の窓が光る"""
    key = f"{name}";
    if key in _PM: return _PM[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt, bs = _nodes(m)
    tc = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Position"], sp.inputs["Vector"])      # 世界の座標（物の座標だと大きな物ほど窓がのびた）
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(sp.outputs["X"], ad.inputs[0]); nt.links.new(sp.outputs["Y"], ad.inputs[1])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(ad.outputs[0], cb.inputs["X"]); nt.links.new(sp.outputs["Z"], cb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0; br.squash = 1
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = win[0]; br.inputs["Row Height"].default_value = win[1]
    br.inputs["Mortar Size"].default_value = min(win) * (1 - frac[0]) * .5; br.inputs["Mortar Smooth"].default_value = .02; br.inputs["Bias"].default_value = -1 + 2 * (1 - lit_frac) if lit_frac else -1
    br.inputs["Color1"].default_value = hexc(lit); br.inputs["Color2"].default_value = hexc(glass); br.inputs["Mortar"].default_value = hexc(wall)
    nt.links.new(cb.outputs["Vector"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], bs.inputs["Base Color"])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; nt.links.new(br.outputs["Fac"], inv.inputs[1])
    rg = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(inv.outputs[0], rg.inputs["Value"]); rg.inputs["To Min"].default_value = .75; rg.inputs["To Max"].default_value = .12
    nt.links.new(rg.outputs["Result"], bs.inputs["Roughness"])
    if lit_frac:      # 光る窓: 窓の色の明るさ × 窓の部分
        bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(br.outputs["Color"], bw.inputs["Color"])
        th = nt.nodes.new("ShaderNodeMath"); th.operation = "GREATER_THAN"; th.inputs[1].default_value = .45; nt.links.new(bw.outputs["Val"], th.inputs[0])
        mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(th.outputs[0], mu.inputs[0]); nt.links.new(inv.outputs[0], mu.inputs[1])
        mu2 = nt.nodes.new("ShaderNodeMath"); mu2.operation = "MULTIPLY"; mu2.inputs[1].default_value = emit; nt.links.new(mu.outputs[0], mu2.inputs[0])
        bs.inputs["Emission Color"].default_value = hexc(lit); nt.links.new(mu2.outputs[0], bs.inputs["Emission Strength"])
    _PM[key] = m; return m

def kawara(name, col="#4A4F55", rows=.28):
    """瓦の屋根: 縦の段（波の模様）＋凹凸"""
    if name in _PM: return _PM[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m)
    tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 1 / rows; wv.inputs["Distortion"].default_value = .3; nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    c = hexc(col); cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (c[0] * .55, c[1] * .55, c[2] * .55, 1); cr.color_ramp.elements[1].color = c
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .45
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .6; nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    _PM[name] = m; return m

def water(name, col="#2C5E7A", rough=.06, scale=3.0, strength=.35):
    if name in _PM: return _PM[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m)
    bs.inputs["Base Color"].default_value = hexc(col); bs.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 6
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 3.5, 1); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    _PM[name] = m; return m

# ---------------- 形 ----------------
_BC = {}
def bbox(name, size, loc, m, rot=(0, 0, 0), parent=None, r=.04):
    """角の丸い箱（角がとがった箱はおもちゃに見える）。r＝丸みの大きさ（大きさに対する割合）"""
    k = (m.name, round(r, 3))
    if k not in _BC:
        import bmesh
        me = bpy.data.meshes.new("bc_" + m.name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        # profile=.5 を必ず書く（書かないと、角が丸くならず内側へえぐれる。いすの座面が十字に見えた。2026-12-23）
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=2, profile=.5, affect="EDGES"); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(m); _BC[k] = me
    o = bpy.data.objects.new(name, _BC[k]); add(o)
    if parent: o.parent = parent
    o.location = Vector(loc); o.scale = size; o.rotation_euler = rot; return o

def prism(name, size, loc, m, rot=(0, 0, 0)):
    """切妻の屋根（三角柱）。size＝(幅, 奥行き, 高さ)、loc＝屋根の底の中心"""
    o = _obj(name, _mesh("prism", m), None); o.location = Vector(loc); o.scale = size; o.rotation_euler = rot; return o

def cyl(name, r, h, loc, m, rot=(0, 0, 0), sx=1.0):
    o = _obj(name, _mesh("cyl", m), None); o.location = Vector(loc) + Vector((0, 0, h / 2)); o.scale = (r * sx, r, h); o.rotation_euler = rot; return o

def curve_line(name, pts, w, m):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = w; cu.bevel_resolution = 2
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (p.x, p.y, p.z, 1)
    o = bpy.data.objects.new(name, cu); add(o); cu.materials.append(m); return o

def sag(a, b, s, n=10):
    """電線のたるみ（ゆるい放物線）"""
    return [a.lerp(b, i / n) - Vector((0, 0, s * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]

def ground(name, O, w, d, m, z=0.0):
    bbox(name, (w, d, .2), O + Vector((0, 0, z - .1)), m, r=.002)

# ---------------- 町の部品（細かさ） ----------------
M_ASPH = None
def kit():
    global M_ASPH, M_CONC, M_WHITE, M_LINE, M_POLE, M_WIRE, M_LEAF, M_LEAF2, M_TRUNK, M_STONE, M_PLASTER, M_BLACKW, M_WOODK, M_GLASS, M_METALK, M_RED
    M_ASPH = pmat("t_asph", "#4A4D52", .85, .22, 30, .15); M_CONC = pmat("t_conc", "#B9B6AE", .8, .2, 12, .1); M_WHITE = pmat("t_white", "#ECE9E1", .6, .06)
    M_LINE = pmat("t_line", "#F2F0E8", .7, .05); M_POLE = pmat("t_pole", "#A9A69D", .7, .15, 20, .1); M_WIRE = pmat("t_wire", "#1E1E20", .5, 0)
    M_LEAF = pmat("t_leaf", "#4E7A3A", .75, .35, 4, .4, dark="#2C4A22"); M_LEAF2 = pmat("t_leaf2", "#6C9446", .75, .35, 4, .4, dark="#3E5E2A"); M_TRUNK = pmat("t_trunk", "#5A4433", .9, .3, 8, .5)
    M_STONE = pmat("t_stone", "#8F8B82", .9, .3, 5, .6, dark="#5E5A52"); M_PLASTER = pmat("t_plaster", "#F1EDE2", .8, .07, 3, .05); M_BLACKW = pmat("t_blackw", "#2B2622", .7, .2, 9, .2)
    M_WOODK = pmat("t_woodk", "#7A5536", .7, .3, 14, .25); M_GLASS = pmat("t_glass", "#9CB8C6", .05, .1); M_METALK = pmat("t_metal", "#8E959B", .35, .1, 10, 0, metal=.7); M_RED = pmat("t_red", "#B8352B", .55, .15)

def tree(name, p, h=5.0, w=2.2, leaf=None, n=7):
    """木: 少し曲がった幹＋枝＋葉のかたまり（数を変えて形をそろえない）"""
    leaf = leaf or (M_LEAF if TR.random() < .5 else M_LEAF2)
    top = p + Vector((TR.uniform(-.2, .2), TR.uniform(-.2, .2), h * .55))
    flimb(name + "t", p, top, .08 + h * .02, M_TRUNK)
    for j in range(3):
        a = TR.uniform(0, 6.28); flimb(f"{name}br{j}", top, top + Vector((math.cos(a) * w * .35, math.sin(a) * w * .35, h * .2)), .04 + h * .008, M_TRUNK)
    for j in range(n):
        q = top + Vector((TR.uniform(-w, w) * .45, TR.uniform(-w, w) * .45, TR.uniform(0, h * .45)))
        fsphere(f"{name}l{j}", TR.uniform(.35, .55) * w, q, leaf, (1, 1, TR.uniform(.7, .9)))

def pine(name, p, h=6.0):
    """松: 曲がった幹に、平たい葉の段"""
    a = TR.uniform(0, 6.28); pts = [p, p + Vector((math.cos(a) * .6, math.sin(a) * .6, h * .5)), p + Vector((math.cos(a) * 1.4, math.sin(a) * 1.2, h * .85))]
    for i in range(2): flimb(f"{name}t{i}", pts[i], pts[i + 1], .16 - i * .04, M_TRUNK)
    for j in range(5):
        q = pts[1].lerp(pts[2], j / 4) + Vector((TR.uniform(-1.2, 1.2), TR.uniform(-1.2, 1.2), .2))
        fsphere(f"{name}p{j}", TR.uniform(.9, 1.4), q, M_LEAF, (1.3, 1.1, .32))

def pole(name, p, h=8.5):
    """電柱: コンクリートの柱・腕木・がいし・変圧器（ときどき）。電線をつなぐ点を返す"""
    cyl(name, .14, h, p, M_POLE)
    arm = p + Vector((0, 0, h - .6)); bbox(name + "a", (1.6, .1, .1), arm, M_METALK, r=.1)
    tops = []
    for sx in (-.7, 0, .7):
        cyl(f"{name}g{sx}", .045, .14, arm + Vector((sx, 0, .05)), M_WHITE); tops.append(arm + Vector((sx, 0, .18)))
    if TR.random() < .4: cyl(name + "tr", .26, .7, p + Vector((.32, 0, h - 2.4)), pmat("t_trans", "#9DA3A6", .5, .1))
    bbox(name + "sg", (.02, .3, .9), p + Vector((-.15, 0, 2.2)), pmat("t_polesign", "#E8E2C8", .6, .05), r=.1)      # 住所の札
    for k in range(6): bbox(f"{name}st{k}", (.22, .04, .04), p + Vector((0, 0, 2.0 + k * .45)), M_METALK, r=.2)      # 足場の釘
    return tops

def wires(name, a_tops, b_tops, s=.35):
    for i, (a, b) in enumerate(zip(a_tops, b_tops)): curve_line(f"{name}{i}", sag(a, b, s), .012, M_WIRE)

def vending(name, p, rot=0.0, col="#D7DCE0", lit=True):
    """自動販売機: 光る商品の段・取り出し口・ボタンの列"""
    o = bpy.data.objects.new(name, None); add(o); o.location = p; o.rotation_euler = (0, 0, rot)
    bbox(name + "b", (1.0, .8, 1.8), Vector((0, 0, .9)), pmat("vm" + col, col, .4, .05), parent=o)
    bbox(name + "w", (.86, .02, .82), Vector((0, -.41, 1.28)), glow("vmw", "#E8F2FF", 2.5 if lit else 0), parent=o)
    for r_ in range(3):
        for c_ in range(6): bbox(f"{name}c{r_}{c_}", (.08, .03, .18), Vector((-.32 + c_ * .13, -.43, .98 + r_ * .27)), pmat(f"can{(r_ + c_) % 4}", ["#C8362E", "#2E6FB7", "#E8B923", "#3E9A4A"][(r_ + c_) % 4], .3), parent=o)
    bbox(name + "o", (.7, .03, .2), Vector((0, -.41, .25)), M_BLACKW, parent=o)
    bbox(name + "bt", (.8, .03, .05), Vector((0, -.42, .78)), glow("vmbtn", "#7CF0A8", 2), parent=o)
    return o

def streetlamp(name, p, h=5.5, k=4.0, col="#FFE2B0"):
    cyl(name, .07, h, p, M_METALK); flimb(name + "a", p + Vector((0, 0, h)), p + Vector((.9, 0, h + .2)), .05, M_METALK)
    bbox(name + "l", (.5, .22, .1), p + Vector((1.0, 0, h + .12)), glow("lamp" + col, col, k))

def chochin(name, p, col="#E8452E", k=4.0, s=1.0):
    """提灯: 光る丸・上下の黒い輪"""
    fsphere(name, .22 * s, p, glow("ch" + col, col, k), (1, 1, 1.25))
    for dz in (.26, -.26): cyl(f"{name}r{dz}", .12 * s, .05 * s, p + Vector((0, 0, dz * s - .025)), M_BLACKW)

def stone_wall(name, a, b, h, m=None, depth=.6, rows=None):
    """石垣・護岸: 大きさのちがう石を積む（1枚の板にしない）"""
    m = m or M_STONE; d = b - a; L = d.length; ang = math.atan2(d.y, d.x); u = d.normalized(); z = 0.0; k = 0
    rows = rows or max(2, int(h / .45))
    for r_ in range(rows):
        rh = h / rows; x = TR.uniform(0, .4) if r_ % 2 else 0
        while x < L:
            w_ = min(TR.uniform(.5, 1.1), L - x)
            if w_ > .1:
                q = a + u * (x + w_ / 2) + Vector((0, 0, z + rh / 2))
                bbox(f"{name}{k}", (w_ - .04, depth * TR.uniform(.85, 1), rh - .04), q, m, (TR.uniform(-.03, .03), TR.uniform(-.03, .03), ang), r=.12); k += 1
            x += w_
        z += rh

def fence(name, a, b, h=1.1, m=None, step=1.0):
    m = m or M_METALK; d = b - a; n = max(1, int(d.length / step))
    for i in range(n + 1): cyl(f"{name}p{i}", .03, h, a + d * (i / n), m)
    for z in (h * .45, h * .95): flimb(f"{name}r{z}", a + Vector((0, 0, z)), b + Vector((0, 0, z)), .025, m)

def house(name, p, w=7.0, d=8.0, h=5.6, rot=0.0, wall="#E6E0D4", roof="#55595E", lit=0.0):
    """2階建ての家: 壁・窓（手すり付き）・玄関・切妻屋根・雨どい・エアコンの室外機"""
    o = bpy.data.objects.new(name, None); add(o); o.location = p; o.rotation_euler = (0, 0, rot)
    def c(nm, s, l, m, r=.03): return bbox(name + nm, s, l, m, parent=o, r=r)
    c("w", (w, d, h), Vector((0, 0, h / 2)), pmat("hw" + wall, wall, .75, .08, 4, .08), .01)
    rf = _obj(name + "rf", _mesh("prism", kawara("kw" + roof, roof)), o); rf.location = Vector((0, 0, h)); rf.scale = (w + .8, d + .8, 2.0)
    for fl in (0, 1):
        for i in range(2):
            x = -w / 4 + i * w / 2; zc = 1.5 + fl * 2.7
            c(f"win{fl}{i}", (1.5, .06, 1.1), Vector((x, -d / 2 - .02, zc)), glow("hwin", "#FFDDA8", 2.5) if lit and TR.random() < lit else M_GLASS)
            c(f"wf{fl}{i}", (1.6, .1, .08), Vector((x, -d / 2 - .03, zc - .6)), M_WHITE)
            if fl: c(f"rail{i}", (1.7, .4, .05), Vector((x, -d / 2 - .25, zc - .65)), M_METALK); [c(f"rp{i}{q}", (.03, .03, .5), Vector((x - .8 + q * .2, -d / 2 - .42, zc - .4)), M_METALK) for q in range(9)]
    c("door", (1.0, .08, 2.1), Vector((w / 2 - 1.2, -d / 2 - .03, 1.05)), M_WOODK); c("knob", (.06, .06, .06), Vector((w / 2 - .85, -d / 2 - .1, 1.0)), M_METALK)
    c("ac", (.8, .3, .6), Vector((-w / 2 + .8, -d / 2 - .25, .35)), M_WHITE); c("acf", (.5, .02, .5), Vector((-w / 2 + .8, -d / 2 - .41, .35)), M_BLACKW)
    flimb(name + "gut", Vector((w / 2 - .1, -d / 2 - .1, 0)), Vector((w / 2 - .1, -d / 2 - .1, h)), .04, M_METALK, o)
    return o

def building(name, p, w, d, h, wall="#C9CED3", lit=0.0, rot=0.0, win=(1.8, 3.4), sign=None, signcol="#FFFFFF"):
    """ビル: 窓の格子の壁・屋上の設備（室外機・給水タンク・手すり）"""
    m = facade(f"fac{wall}{lit}", wall, lit_frac=lit, win=win)
    o = bbox(name, (w, d, h), p + Vector((0, 0, h / 2)), m, (0, 0, rot), r=.004)
    top = p + Vector((0, 0, h))
    for j in range(TR.randint(1, 3)): bbox(f"{name}ru{j}", (TR.uniform(.8, 2), TR.uniform(.8, 2), TR.uniform(.6, 1.6)), top + Vector((TR.uniform(-w / 3, w / 3), TR.uniform(-d / 3, d / 3), .4)), M_CONC, (0, 0, rot), r=.05)
    if TR.random() < .5: cyl(f"{name}tank", .7, 1.4, top + Vector((w / 4, 0, 0)), M_WHITE)
    return o

def car(name, p, rot=0.0, col=None):
    col = col or TR.choice(("#E8E8E8", "#2A2D33", "#8A1E1E", "#BFC5CA", "#1F3E6E"))
    o = bpy.data.objects.new(name, None); add(o); o.location = p; o.rotation_euler = (0, 0, rot)
    bm = pmat("car" + col, col, .25, .05, metal=.4)
    bbox(name + "b", (4.2, 1.75, .75), Vector((0, 0, .65)), bm, parent=o, r=.18); bbox(name + "c", (2.3, 1.6, .65), Vector((-.2, 0, 1.25)), bm, parent=o, r=.2)
    bbox(name + "g", (2.2, 1.62, .5), Vector((-.2, 0, 1.25)), M_GLASS, parent=o, r=.2)
    for sx in (-1.35, 1.35):
        for sy in (-.8, .8): fsphere(f"{name}w{sx}{sy}", .33, Vector((sx, sy, .33)), M_BLACKW, (1, .5, 1), parent=o)
    for sy in (-.55, .55): bbox(f"{name}hl{sy}", (.05, .3, .12), Vector((2.1, sy, .72)), glow("hl", "#FFF6E0", 1.5), parent=o)
    return o

def person_mob(name, p, rot=0.0, col=None, s=1.0):
    """町の人（遠くの人。顔は作らない）"""
    col = col or TR.choice(("#3E5A7A", "#7A3E3E", "#E8E2D0", "#4A6A3A", "#2A2A2A", "#C98A3A"))
    o = bpy.data.objects.new(name, None); add(o); o.location = p; o.rotation_euler = (0, 0, rot); o.scale = (s, s, s)
    for sx in (-.09, .09): flimb(f"{name}lg{sx}", Vector((sx, 0, 0)), Vector((sx, 0, .8)), .07, pmat("mobpants", "#2E3440", .7), o)
    bbox(name + "b", (.42, .26, .66), Vector((0, 0, 1.12)), pmat("mob" + col, col, .7), parent=o, r=.25)
    fsphere(name + "h", .14, Vector((0, 0, 1.58)), pmat("mobskin", "#E3B79B", .6), parent=o)
    fsphere(name + "hr", .145, Vector((0, .02, 1.62)), pmat("mobhair", "#2A211D", .7), (1, 1, .8), o)
    return o

def flags(name, a, b, n, cols, h=.9):
    """のぼり（相撲・祭り）"""
    for i in range(n):
        q = a.lerp(b, i / max(1, n - 1)); col = cols[i % len(cols)]
        cyl(f"{name}p{i}", .03, 4.2, q, pmat("nobopole", "#D8D2C0", .5))
        bbox(f"{name}f{i}", (.7, .02, 3.0), q + Vector((.38, 0, 2.6)), pmat("nobo" + col, col, .8, .1), r=.02)

# ---------------- 光と空（町ごと） ----------------
def light(name, p, energy, col="#FFD9A0", r=.3, kind="POINT"):
    """本当に照らす光（光る材質だけでは人の顔が暗かった）"""
    L = bpy.data.lights.new(name, kind); L.energy = energy; L.color = hexc(col)[:3]; L.shadow_soft_size = r
    o = bpy.data.objects.new(name, L); add(o); o.location = p; o.visible_camera = False; return o      # 光の玉そのものは映さない
def set_light(kind):
    """kind: day / dusk / night。地図の空とは別に、町のときだけ使う"""
    w = bpy.context.scene.world; nt = w.node_tree; bg = nt.nodes["Background"]
    cr = [n for n in nt.nodes if n.type == "VALTORGB"][0]; els = cr.color_ramp.elements
    sky = {"day": ("#F2F6F8", "#9CC9EA", "#3E7FC1", 1.0, 3.2, (50, 0, 35)), "dusk": ("#FFD6A6", "#E59A7A", "#3A3F6E", .8, 2.4, (8, 0, -60)),
           "night": ("#4A3E5E", "#1A2246", "#060914", .9, .2, (35, 0, 150))}[kind]      # 地平線は街の明かりでうっすら明るい
    for e, c in zip(els, sky[:3]): e.color = hexc(c)
    bg.inputs[1].default_value = sky[3]
    sun = bpy.data.objects["sun"]; sun.data.energy = sky[4]; sun.rotation_euler = tuple(math.radians(a) for a in sky[5])
    sun.data.color = (1.0, .82, .62) if kind == "dusk" else (.6, .7, 1.0) if kind == "night" else (1, 1, 1)

def fog(name, O, size, dens=.006, col="#C9D6E2"):
    o = bbox(name, size, O, pmat("fogdummy", "#FFFFFF"), r=0); m = bpy.data.materials.new(name + "m"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"]); v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Density"].default_value = dens; v.inputs["Color"].default_value = hexc(col)
    nt.links.new(v.outputs[0], nt.nodes["Material Output"].inputs["Volume"]); o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m); return o

# ---------------- 素材（Poly Haven・CC0）と仕上げ ----------------
import importlib, sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "tools/b3d")
try: import polyhaven as PH
except Exception: PH = None
def ph_ok(): return PH is not None and os.environ.get("PH_CACHE")
def pbr(name, tex_id, scale=1.0, rough=1.0, wet=0.0, tint=None, res="1k"):
    """写真から作った質感（色・粗さ・凹凸）。wet＝水たまり（ノイズで粗さを下げ、色を暗く。夜の道に光が映る）"""
    if name in _PM: return _PM[name]
    T = PH.texture(tex_id, res); m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m)
    tc = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Position"], mp.inputs["Vector"])      # 世界の座標で貼る（物の大きさで絵がのびない）
    def img(path, col=True):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path, check_existing=True); n.projection = "BOX"; n.projection_blend = .2
        if not col: n.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"]); return n
    d = img(T["diff"]); r = img(T["rough"], False); nm = nt.nodes.new("ShaderNodeNormalMap"); nn = img(T["nor"], False); nt.links.new(nn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    col = d.outputs["Color"]
    if tint:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1; nt.links.new(col, mx.inputs[6]); mx.inputs[7].default_value = hexc(tint); col = mx.outputs[2]
    rm = nt.nodes.new("ShaderNodeMath"); rm.operation = "MULTIPLY"; rm.inputs[1].default_value = rough; nt.links.new(r.outputs["Color"], rm.inputs[0]); rout = rm.outputs[0]
    if wet:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .35; nz.inputs["Detail"].default_value = 4; nt.links.new(tc.outputs["Position"], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .5 - wet * .2; cr.color_ramp.elements[1].position = .56 - wet * .2; nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        mr = nt.nodes.new("ShaderNodeMix"); mr.data_type = "FLOAT"; nt.links.new(cr.outputs["Color"], mr.inputs["Factor"]); mr.inputs[2].default_value = .03; nt.links.new(rout, mr.inputs[3]); rout = mr.outputs[0]
        mc = nt.nodes.new("ShaderNodeMix"); mc.data_type = "RGBA"; mc.blend_type = "MULTIPLY"; nt.links.new(cr.outputs["Color"], mc.inputs["Factor"]); nt.links.new(col, mc.inputs[6]); mc.inputs[7].default_value = (.35, .35, .4, 1); col = mc.outputs[2]      # 水たまりは色を暗く
    nt.links.new(col, bs.inputs["Base Color"]); nt.links.new(rout, bs.inputs["Roughness"])
    _PM[name] = m; return m

def ph_model(name, id_, loc, rot=0.0, scale=1.0, res="1k"):
    """Poly Haven の3Dモデルを読みこむ（いくつも置くときは最初の1つを複製する）"""
    key = "_phm_" + id_
    if key not in _PM:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=PH.model(id_, res)); new = [o for o in bpy.data.objects if o not in before]
        for o in new: o.hide_render = True; o.hide_viewport = True
        _PM[key] = [o for o in new if o.type == "MESH"]
    root = bpy.data.objects.new(name, None); add(root); root.location = loc; root.rotation_euler = (0, 0, rot); root.scale = (scale, scale, scale)
    for o in _PM[key]:
        c = bpy.data.objects.new(name + "_" + o.name, o.data); add(c); c.matrix_world = o.matrix_world.copy(); c.parent = root
    return root

def world_hdri(id_, strength=1.0, rot=0.0, bg_kind=None):
    """空の写真（HDRI）で照らす。画面に映る空は自分で作った空（bg_kind）にもできる（外国の町並みを映さない）"""
    w = bpy.context.scene.world; nt = w.node_tree; bg = nt.nodes["Background"]; out = nt.nodes["World Output"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, rot)
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH.hdri(id_), check_existing=True)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    b2 = nt.nodes.new("ShaderNodeBackground"); b2.inputs[1].default_value = strength; nt.links.new(env.outputs["Color"], b2.inputs["Color"])
    if bg_kind:      # カメラに映る空だけ、もとの（自分の）空
        lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMixShader"); mxm = nt.nodes.new("ShaderNodeMath"); mxm.operation = "MAXIMUM"
        nt.links.new(lp.outputs["Is Camera Ray"], mxm.inputs[0]); nt.links.new(lp.outputs["Is Glossy Ray"], mxm.inputs[1])      # 映りこみ（水たまり・ガラス）にも自分の空
        nt.links.new(mxm.outputs[0], mx.inputs["Fac"]); nt.links.new(b2.outputs[0], mx.inputs[1]); nt.links.new(bg.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    else: nt.links.new(b2.outputs[0], out.inputs["Surface"])

def post(bloom=.6, threshold=1.0, disp=.006, warm=0.0):
    """仕上げ: 光のにじみ（ブルーム）・レンズの色のずれ・色。ここが無いと CG くさい"""
    sc_ = bpy.context.scene; ng = bpy.data.node_groups.new("post", "CompositorNodeTree"); sc_.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers"); gl = ng.nodes.new("CompositorNodeGlare"); gl.inputs["Type"].default_value = "Bloom"
    gl.inputs["Threshold"].default_value = threshold; gl.inputs["Strength"].default_value = bloom; gl.inputs["Size"].default_value = .7
    ld = ng.nodes.new("CompositorNodeLensdist"); ld.inputs["Dispersion"].default_value = disp; ld.inputs["Distortion"].default_value = -.008
    cb = ng.nodes.new("CompositorNodeColorBalance"); go = ng.nodes.new("NodeGroupOutput")
    if warm:
        g_ = [i for i in cb.inputs if i.name == "Gain"][-1]
        try: g_.default_value = (1 + warm * .06, 1.0, 1 - warm * .08, 1)
        except Exception: pass
    ng.links.new(rl.outputs["Image"], gl.inputs["Image"]); ng.links.new(gl.outputs[0], ld.inputs["Image"]); ng.links.new(ld.outputs[0], cb.inputs["Image"]); ng.links.new(cb.outputs[0], go.inputs[0])
    sc_.render.use_motion_blur = True; sc_.render.motion_blur_shutter = .5

# ================================================================
# 町
# ================================================================
def town_sumida(O):
    """墨田区（勝又健志）: 夏の花火の夜。隅田川テラス（濡れた石畳・LEDの手すり・提灯）から、川の向こうに東京スカイツリー（「粋」の青い光）と花火。
    川に屋形船、手すりに見物の人（スマホの光）、花火の煙は霧（体積）で、花火の光が煙と川面を照らす。"""
    kit()
    WET = pbr("sm_floor", "granite_tile_02", .35, .28, wet=1.6, tint="#6E6E76") if ph_ok() else M_ASPH
    CONC = pbr("sm_conc", "concrete_wall_008", .5, 1.0, tint="#8E8A84") if ph_ok() else pmat("t_conc2", "#6E6C66", .85, .25, 10, .3)
    RY = 13.6      # 手すりの線（ここから先が川）
    bbox("sm_floor", (90, RY + 6, .3), O + Vector((0, (RY - 6) / 2, -.15)), WET, r=.001)
    JM = pmat("joint", "#141416", .95)
    for i in range(32):      # 石畳の目地（60cm 角の格子の細い溝。のっぺりした床にしない）
        bbox(f"sm_joint{i}", (40, .01, .004), O + Vector((0, -5.5 + i * .6, -.0012)), JM, r=.1)
    for i in range(66): bbox(f"sm_jointx{i}", (.01, 20, .004), O + Vector((-19.8 + i * .6, 4, -.0012)), JM, r=.1)
    # 護岸と川
    bbox("sm_bank", (90, 1.2, 3.0), O + Vector((0, RY + .6, -1.5)), CONC, r=.01)
    bbox("sm_river", (900, 160, .2), O + Vector((0, RY + 80, -2.4)), water("sm_w", "#0A1422", .03, .9, .55), r=0)
    # 手すり: 太い柱・上の手すり（下にLEDの光の線）・細い縦の棒
    RL = pmat("sm_rail", "#3A3E44", .35, .05, metal=.6)
    for i in range(41):
        x = -40 + i * 2.0; bbox(f"sm_rp{i}", (.09, .09, 1.1), O + Vector((x, RY, .55)), RL, r=.2)
    bbox("sm_rtop", (80, .16, .07), O + Vector((0, RY, 1.12)), RL, r=.3)
    bbox("sm_rled", (80, .04, .02), O + Vector((0, RY - .05, 1.07)), glow("led", "#FFE9C8", 6), r=.3)
    for i in range(240):
        x = -20 + i * .167; cyl(f"sm_rb{i}", .012, 1.0, O + Vector((x, RY, .05)), RL)
    # 手すりの提灯（ひもでつなぐ）と、見物の人（ゆかた・スマホの光）
    for i in range(16): chochin(f"sm_cl{i}", O + Vector((-24 + i * 3.0, RY - .25, 2.5 + .18 * math.sin(i * 1.3))), "#FF6A3C", 5, .5)
    curve_line("sm_clw", [O + Vector((-24 + i * 3.0, RY - .25, 2.75 + .18 * math.sin(i * 1.3))) for i in range(16)], .008, M_WIRE)
    for i, x in enumerate((-15, -12.6, -9.8, -6.5, 4.8, 6.1, 9.4, 12.2, 15.5)):
        col = TR.choice(("#2E4A7A", "#E8E0D0", "#B8486A", "#3E6A5A", "#E8B0C0", "#1E2A3A"))
        mb = person_mob(f"sm_mob{i}", O + Vector((x + TR.uniform(-.4, .4), RY - .55, 0)), math.radians(180 + TR.uniform(-20, 20)), col, TR.uniform(.85, 1.0))
        if i % 3 == 0: bbox(f"sm_phone{i}", (.08, .01, .15), Vector((.12, .25, 1.45)), glow("phone", "#DDEBFF", 4), parent=mb, r=.2)      # 花火をスマホで撮る
    # 街灯（テラスの細い街灯・あんどんの形）と木
    for i, x in enumerate((-9.0, 8.5, 26)):
        p = O + Vector((x, RY - 1.6, 0)); cyl(f"sm_lp{i}", .06, 3.6, p, RL); bbox(f"sm_lh{i}", (.34, .34, .55), p + Vector((0, 0, 3.85)), glow("andon", "#FFD9A6", 4), r=.15)
        bbox(f"sm_lc{i}", (.42, .42, .06), p + Vector((0, 0, 4.15)), RL, r=.2); light(f"sm_lpL{i}", p + Vector((0, 0, 3.7)), 140, "#FFD3A0", .25)
    for i, x in enumerate((-22, 21)): tree(f"sm_tr{i}", O + Vector((x, RY - 3.0, 0)), 7, 3.4, n=12)
    # 手前の小物（ピントの外）: ベンチ・自転車・植えこみ
    bn = O + Vector((3.7, 10.2, 0)); bbox("sm_bench", (1.8, .5, .07), bn + Vector((0, 0, .45)), M_WOODK, (0, 0, math.radians(-12)), r=.2)
    for sx in (-.75, .75): bbox(f"sm_benchl{sx}", (.08, .5, .45), bn + Vector((sx * math.cos(-.2), sx * math.sin(-.2), .22)), RL, (0, 0, math.radians(-12)), r=.2)
    bk = bpy.data.objects.new("sm_bike", None); add(bk); bk.location = O + Vector((-2.6, 9.6, 0)); bk.rotation_euler = (0, 0, math.radians(100))
    for sx in (-.55, .55):
        bpy.ops.mesh.primitive_torus_add(major_radius=.33, minor_radius=.025, location=(0, 0, 0)); tr_ = bpy.context.object; tr_.name = f"sm_bw{sx}"; tr_.data.materials.append(M_BLACKW); tr_.parent = bk; tr_.location = (sx, 0, .35); tr_.rotation_euler = (math.radians(90), 0, 0)
    for a_, b_ in (((-.55, 0, .35), (0, 0, .75)), ((.55, 0, .35), (.35, 0, .9)), ((0, 0, .75), (.35, 0, .85)), ((-.55, 0, .35), (0, 0, .35)), ((0, 0, .35), (0, 0, .75))):
        flimb("sm_bf", Vector(a_), Vector(b_), .02, pmat("bikeframe", "#B8352B", .3, .05, metal=.5), bk)
    bbox("sm_bsaddle", (.22, .1, .05), Vector((0, 0, .8)), M_BLACKW, parent=bk, r=.3); flimb("sm_bbar", Vector((.3, -.22, .95)), Vector((.3, .22, .95)), .015, M_METALK, bk)
    bbox("sm_bask", (.3, .25, .2), Vector((.42, 0, .95)), RL, parent=bk, r=.1)
    # 向こう岸: 遊歩道の灯りの列・ビル（窓が光る・屋上の赤い灯）・高速道路の灯り
    for i in range(60): fsphere(f"sm_fl{i}", .35, O + Vector((-220 + i * 8, RY + 155, 1.5)), glow("farlamp", "#FFD9A0", 8))
    for i in range(80): fsphere(f"sm_hw{i}", .25, O + Vector((-300 + i * 7.5, RY + 175, 9 + .4 * math.sin(i * .2))), glow("hwlamp", "#FFC070", 10))
    for j in range(70):
        x = -300 + j * 9 + TR.uniform(-3, 3); h = TR.uniform(8, 30) * (1.3 if abs(x - 60) > 140 else 1)      # 向こう岸は中くらいの高さ（塔と花火を隠さない）
        b = building(f"sm_fb{j}", O + Vector((x, RY + 230 + TR.uniform(0, 160), 0)), TR.uniform(9, 18), TR.uniform(9, 16), h, TR.choice(("#8E949A", "#A8A49A", "#6F7780", "#9A8E84")), lit=TR.uniform(.15, .35))
        if h > 35: fsphere(f"sm_avl{j}", .8, O + Vector((x, RY + 190, h + 1)), glow("avred", "#FF2A2A", 12))
    # 東京スカイツリー（634m・約520m先）: 24角の格子・X の筋かい・「粋」の青い光・2つの展望台・ゲイン塔
    T = O + Vector((60, 520, 0)); H = 634.0
    LAT = pmat("sk_lat", "#CFE0F0", .35, .03, metal=.4, emit=.7, ecol="#7FB8FF"); BLU = glow("sk_blue", "#6FB6FF", 5); WHT = glow("sk_white", "#F2F8FF", 7)
    def rad(z): return 34 * (1 - z / 470) ** .8 + 7 if z < 450 else 7.5
    N = 24; zs = list(range(0, 451, 12))
    for i, z in enumerate(zs):
        r_ = rad(z)
        for q in range(N):
            a0 = 2 * math.pi * q / N; a1 = 2 * math.pi * (q + 1) / N
            p0 = T + Vector((math.cos(a0) * r_, math.sin(a0) * r_, z)); p1 = T + Vector((math.cos(a1) * r_, math.sin(a1) * r_, z))
            flimb(f"sk_r{i}_{q}", p0, p1, .45, BLU if i % 6 == 0 else LAT)
            if i + 1 < len(zs):
                r2 = rad(zs[i + 1]); z2 = zs[i + 1]
                p2 = T + Vector((math.cos(a1) * r2, math.sin(a1) * r2, z2)); p3 = T + Vector((math.cos(a0) * r2, math.sin(a0) * r2, z2))
                flimb(f"sk_x{i}_{q}", p0, p2, .32, LAT); flimb(f"sk_y{i}_{q}", p1, p3, .32, LAT)
                if q % 8 == 0: flimb(f"sk_v{i}_{q}", p0, p3, .9, WHT)      # 縦の光の線
    cyl("sk_core", 8, 455, T, pmat("sk_core", "#9AA8B4", .5, .05))
    for z, r_, hh, nm in ((340, 24, 16, "d1"), (445, 17, 10, "d2")):      # 展望台: 光るガラスの帯・上下の白い縁
        cyl(f"sk_{nm}", r_, hh, T + Vector((0, 0, z)), facade(f"sk_{nm}m", "#C9D2DA", "#2B3E56", "#FFE7C0", .85, (1.0, 2.6), emit=3.0))
        cyl(f"sk_{nm}t", r_ + 1.2, 1.4, T + Vector((0, 0, z + hh)), WHT); cyl(f"sk_{nm}b", r_ + .8, 1.0, T + Vector((0, 0, z - 1)), BLU)
    cyl("sk_ant", 4.0, 175, T + Vector((0, 0, 458)), LAT); fsphere("sk_tip", 2.2, T + Vector((0, 0, H)), glow("sk_red", "#FF3030", 12))
    for z in range(470, 630, 14): cyl(f"sk_al{z}", 4.8, .9, T + Vector((0, 0, z)), BLU if (z // 14) % 2 else WHT)
    light("sk_flood", T + Vector((-60, -120, 30)), 4.0e6, "#9CC8FF", 30)      # 塔を照らす投光（川面に青い光が映る）
    # 屋形船2そう（川をゆく・提灯がずらり）
    def yakata(nm, p, rot=0.0):
        r = bpy.data.objects.new(nm, None); add(r); r.location = p; r.rotation_euler = (0, 0, rot)
        HL = pmat("yk_hull", "#16181C", .35, .1)
        bbox(nm + "h", (15, 4.2, 1.3), Vector((-1, 0, .3)), HL, parent=r, r=.18)
        bow = bbox(nm + "bow", (4.2, 4.2, 1.3), Vector((7.2, 0, .55)), HL, (0, math.radians(-14), math.radians(45)), parent=r, r=.18); bow.scale = (4.2 * .72, 4.2 * .72, 1.3)      # 舳先（とがって少し上がる）
        bbox(nm + "c", (13, 3.4, 1.8), Vector((-1, 0, 1.85)), facade("yk_cab", "#3A2A22", "#2A2018", "#FFC27A", .8, (.9, 1.2), emit=1.6), parent=r, r=.03)      # 障子の窓（明るすぎると光る箱に見えた）
        for zz, dd in ((2.80, 4.6), (3.05, 4.2)): bbox(nm + f"r{zz}", (15, dd, .16), Vector((-1, 0, zz)), pmat("yk_roof", "#2A2622", .6), parent=r, r=.1)      # ひさし2段（黒い屋根の線で船の形を見せる）
        bbox(nm + "rt", (13.6, 3.0, .35), Vector((-1, 0, 3.3)), pmat("yk_roof2", "#E8E2D2", .6), parent=r, r=.15)
        for side in (-1, 1): bbox(nm + f"nr{side}", (13, .04, .35), Vector((-1, side * 1.72, 2.6)), pmat("yk_noren", "#B8302A", .7), parent=r, r=.1)      # 赤い幕
        for side in (-1, 1):
            for q in range(12): fsphere(f"{nm}ch{side}{q}", .2, Vector((-7 + q * 1.25, side * 2.15, 2.75)), glow("chR", "#FF5A3C", 6), (1, 1, 1.3), r)
        light(nm + "L", Vector((0, -3, 2.2)) + p, 800, "#FFB070", 3).parent = None
        return r
    Y1 = yakata("sm_yk", O + Vector((-6, RY + 62, -2.1))); Y2 = yakata("sm_yk2", O + Vector((70, RY + 75, -2.1)), math.pi)
    ANIMS.append(("sumida", lambda t, a=Y1, b=Y2, x1=O.x - 6, x2=O.x + 70: (setattr(a.location, "x", x1 + 1.8 * t), setattr(b.location, "x", x2 - 1.4 * t))))
    # 花火: 菊（線＋先の点）と牡丹（点だけ）。光で煙と川を照らす
    FW = []
    for j, (c, col, t0, kind) in enumerate((((-60, 700, 260), "#FFC26A", .3, "kiku"), ((90, 650, 300), "#FF7AB8", 1.6, "botan"), ((10, 800, 330), "#9FE0FF", 2.6, "kiku"),
                                           ((-140, 760, 560), "#FFE08A", .9, "kiku"), ((40, 720, 640), "#FF8A5C", 2.0, "botan"), ((150, 820, 520), "#B8FF9A", 1.2, "kiku"),
                                           ((-30, 900, 800), "#FFD27A", 1.9, "kiku"), ((110, 950, 760), "#FF9AD0", .6, "kiku"))):      # 上の2つ＝画面の上の空をうめる（2026-12-18）
        root = bpy.data.objects.new(f"sm_fw{j}", None); add(root); root.location = O + Vector(c)
        m = pmat(f"fw{col}", col, .5, 0, emit=0.0001, ecol=col)
        for q in range(110):
            a = TR.uniform(0, 6.28); b = math.acos(TR.uniform(-1, 1)); v = Vector((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)))
            if kind == "kiku": flimb(f"sm_fw{j}_{q}", v * .45 + Vector((0, 0, -.05)), v, .01, m, root)      # 少し垂れる尾
            fsphere(f"sm_fws{j}_{q}", .022 if kind == "kiku" else .03, v, m, parent=root)
        L = light(f"sm_fwL{j}", O + Vector(c), 0, col, 20)
        FW.append((root, m, t0, L))
    def fw_anim(t):
        for root, m, t0, L in FW:
            u = ((t - t0) % 3.4) / 3.4; s = 135 * (1 - (1 - u) ** 3); root.scale = (s, s, s)
            k = (max(0, 1 - u) ** 1.6) * max(0, min(1, (u - .02) * 7)) if u > .02 else 0      # 開いた直後は弱く（小さな玉が強く光ると、煙の中に月のような白い点が残った。2026-12-18）
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 60 * k; L.data.energy = 2.5e7 * k * max(0, min(1, (u - .12) * 5))      # 開いたばかりの小さな玉の光で、煙に月のような玉ができた
    ANIMS.append(("sumida", fw_anim))
    RISE = []      # 打ち上げ: 開く前の0.5秒、川から昇る細い光の尾
    for j, (root, m, t0, L) in enumerate(FW):
        tail = bpy.data.objects.new(f"sm_rise{j}", None); add(tail)
        for q in range(6): fsphere(f"sm_rise{j}_{q}", 1.1 - q * .15, Vector((0, 0, -q * 6.0)), glow("rise", "#FFD9A0", 30 - q * 4), parent=tail)
        RISE.append((tail, root.location.copy(), t0))
    def rise_anim(t):
        for tail, c, t0 in RISE:
            u = ((t - t0) % 3.4) / 3.4; w = (u - (1 - .5 / 3.4)) / (.5 / 3.4)      # 開く0.5秒前〜開くまで
            vis = 0 <= w <= 1; tail.hide_render = not vis
            if vis: tail.location = c + Vector((0, 0, -260 * (1 - w) ** 1.5))
    ANIMS.append(("sumida", rise_anim))
    # 花火の煙（体積の霧。ノイズでむらを出す）と川の上のもや
    sm = bbox("sm_smoke", (1000, 450, 1100), O + Vector((0, 800, 650)), pmat("fogdummy", "#FFFFFF"), r=0); sm.data = sm.data.copy(); sm.data.materials.clear()
    vm = bpy.data.materials.new("sm_smokem"); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = hexc("#B8B0C0"); v.inputs["Anisotropy"].default_value = .3
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .5; cr.color_ramp.elements[1].position = .75
    cr.color_ramp.elements[1].color = (.0045, .0045, .0045, 1); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], v.inputs["Density"])
    nt.links.new(v.outputs[0], nt.nodes["Material Output"].inputs["Volume"]); sm.data.materials.append(vm)
    fog("sm_fog", O + Vector((0, 300, 40)), (1400, 560, 80), .0012, "#3A4868")
    if ph_ok(): world_hdri("night_bridge", .1, 0.0, bg_kind=True)
    post(1.0, .85, .008)
    light("sm_rim", O + Vector((-1.2, 12.6, 2.4)), 260, "#7FB2FF", .5); light("sm_key", O + Vector((2.6, 8.4, 1.7)), 240, "#FFE2C0", 1.0); light("sm_fill", O + Vector((-1.6, 8.9, 1.5)), 60, "#FFC8A0", .8)      # 顔が暗かった（2026-12-18）
    TOWNS["sumida"] = dict(light="night", stand=[O + Vector((0, 11.0, 0))], face=0.0, members=["勝又健志"],
                           cams=[dict(loc=O + Vector((1.25, 8.7, 1.8)), tgt=O + Vector((14, 140, 50)), lens=26, focus=O + Vector((0, 11, 1.2)), push=Vector((-.12, .35, -.06)),      # 高さ 1.3 だと川面と屋形船が手すりの線に隠れた（2026-12-18）
                                      keep=[O + Vector((0, 11, .05)), O + Vector((0, 11, 1.7)), O + Vector((60, 520, 640))]),
                                 dict(loc=O + Vector((2.2, 7.6, 1.15)), tgt=O + Vector((0, 11, 1.3)), lens=40)])

def town_kamakura(O):
    """鎌倉市（二階堂亜樹）: 晴れた梅雨の朝。高徳院の鎌倉大仏（銅の座像・螺髪・青い緑青）、参道のあじさい、
    江ノ電（緑とクリームの電車）と踏切、うしろの山の緑。"""
    kit()
    ground("km_g", O, 80, 80, pmat("km_grav", "#BDB3A0", .95, .2, 18, .3))
    # 大仏（高さ約11m・台座つき）: 台座 → 組んだ脚 → 衣の胴 → 手（法界定印）→ 頭（螺髪・肉髻・長い耳たぶ）
    B = O + Vector((0, 26, 0)); BR = pmat("km_bronze", "#4F7A6C", .55, .35, 2.5, .5, metal=.35, dark="#2F4A40")
    stone_wall("km_dai", B + Vector((-7, -5, 0)), B + Vector((7, -5, 0)), 1.6, M_STONE, 1.0)
    bbox("km_daitop", (14, 10, 1.6), B + Vector((0, 0, .8)), M_STONE, r=.02)
    for k in range(16):      # 蓮の花びら（台座のふち）
        a = math.radians(180 + k * 11.25 - 84); q = B + Vector((math.cos(a) * 6, math.sin(a) * 4 + 0, 1.9))
        fsphere(f"km_lotus{k}", .9, q, BR, (1, .4, .5)).rotation_euler = (0, 0, a)
    fsphere("km_legs", 5.6, B + Vector((0, 0, 2.9)), BR, (1, .62, .32))
    for sx in (-1, 1): fsphere(f"km_knee{sx}", 1.5, B + Vector((sx * 4.0, -1.8, 2.8)), BR, (1.3, 1, .7))
    fsphere("km_body", 3.6, B + Vector((0, .6, 6.2)), BR, (1, .78, 1.05))
    fsphere("km_kesa", 3.75, B + Vector((.3, .45, 6.4)), BR, (1.02, .8, 1.0)).rotation_euler = (math.radians(-6), math.radians(14), 0)      # 左肩から掛けた衣（ひだは浅いふくらみで）
    for k in range(4): fsphere(f"km_fold{k}", 1.0, B + Vector((-1.6 + k * 1.1, -2.6, 5.6 - k * .3)), BR, (.5, .3, 1.6)).rotation_euler = (0, math.radians(-25 + k * 6), 0)
    for sx in (-1, 1): fsphere(f"km_sh{sx}", 1.7, B + Vector((sx * 2.9, .4, 7.6)), BR, (1, 1, .9)); flimb(f"km_arm{sx}", B + Vector((sx * 3.3, 0, 7.4)), B + Vector((sx * 2.2, -2.3, 4.2)), .9, BR)
    fsphere("km_hands", 1.5, B + Vector((0, -2.6, 4.3)), BR, (1.4, .8, .55))
    flimb("km_neck", B + Vector((0, .5, 9.0)), B + Vector((0, .3, 9.8)), 1.1, BR)
    H = B + Vector((0, -.25, 11.3)); fsphere("km_head", 1.9, H, BR, (1, .95, 1.12))      # 本物は少し前かがみ
    for sx in (-1, 1): fsphere(f"km_ear{sx}", .5, H + Vector((sx * 1.85, .2, -.6)), BR, (.4, .5, 1.6))
    fsphere("km_nose", .28, H + Vector((0, -1.85, -.1)), BR, (.8, .8, 1.2))
    for sx in (-1, 1): bbox(f"km_eye{sx}", (.55, .06, .07), H + Vector((sx * .62, -1.72, .35)), pmat("km_dk", "#24382F", .6), (0, 0, sx * .12), r=.3)
    bbox("km_mouth", (.5, .06, .06), H + Vector((0, -1.78, -.75)), pmat("km_dk", "#24382F", .6), r=.3)
    fsphere("km_byak", .12, H + Vector((0, -1.86, .7)), BR)
    for ring in range(6):      # 螺髪（小さな丸い巻き毛を何段も）
        zr = .5 + ring * .26; rr = 1.9 * math.sqrt(max(0, 1 - ((zr) / 2.15) ** 2)) + .05; n = max(6, int(rr * 9))
        for q in range(n):
            a = 2 * math.pi * q / n + ring * .2
            if math.sin(a) < -.55 and ring < 2: continue      # 額は出す
            fsphere(f"km_rh{ring}_{q}", .17, H + Vector((math.cos(a) * rr, math.sin(a) * rr, zr)), BR)
    fsphere("km_ushn", 1.0, H + Vector((0, .2, 2.05)), BR, (1, 1, .8))
    # うしろの山（木でおおう）
    for j in range(60):
        a = TR.uniform(-1.2, 1.2); q = O + Vector((math.sin(a) * TR.uniform(45, 70), 40 + math.cos(a) * TR.uniform(20, 40), TR.uniform(0, 14)))
        fsphere(f"km_hill{j}", TR.uniform(5, 9), q, TR.choice((M_LEAF, M_LEAF2)), (1, 1, .7))
    # 参道: 石畳・灯籠・あじさい（青・紫・ピンク）
    for i in range(14): bbox(f"km_ishi{i}", (3.2, 1.6, .12), O + Vector((0, 2 + i * 1.7, .06)), M_STONE, (0, 0, TR.uniform(-.03, .03)), r=.15)
    for sx in (-1, 1):
        for i in range(2):
            p = O + Vector((sx * 3.4, 8 + i * 9, 0)); bbox(f"km_tb{sx}{i}", (.6, .6, 1.2), p + Vector((0, 0, .6)), M_STONE, r=.1)
            bbox(f"km_tl{sx}{i}", (.8, .8, .6), p + Vector((0, 0, 1.5)), glow("km_tlg", "#FFE2B0", 1.2), r=.1); prism(f"km_tr{sx}{i}", (1.3, 1.3, .5), p + Vector((0, 0, 1.8)), M_STONE)
        for i in range(10):
            p = O + Vector((sx * TR.uniform(2.6, 4.8), 4 + i * 2.0, 0)); fsphere(f"km_ajl{sx}{i}", .8, p + Vector((0, 0, .5)), M_LEAF, (1.2, 1, .8))
            col = TR.choice(("#6E8FD8", "#8C72C8", "#D98AB8", "#5C7FC8"))
            for q in range(3): fsphere(f"km_ajf{sx}{i}{q}", .38, p + Vector((TR.uniform(-.5, .5), TR.uniform(-.4, .4), .95 + TR.uniform(0, .25))), pmat("aj" + col, col, .6, .3, 30, .6))
    # 江ノ電（手前を横切る）: 2両・緑の下・クリームの上・丸い窓・パンタグラフ
    RY = -6.0
    for sy in (-.72, .72): flimb(f"km_rail{sy}", O + Vector((-60, RY + sy, .12)), O + Vector((60, RY + sy, .12)), .05, M_METALK)
    for i in range(60): bbox(f"km_sl{i}", (.25, 2.2, .12), O + Vector((-60 + i * 2, RY, .06)), M_WOODK, r=.1)
    def enoden(r):
        G = pmat("en_g", "#1F6E4A", .35, .05); C = pmat("en_c", "#EFE7CF", .4, .05)
        for k in range(2):
            x = -k * 12.5; bbox(f"enb{k}", (12, 2.6, 1.3), Vector((x, 0, .95)), G, parent=r, r=.08); bbox(f"enu{k}", (12, 2.6, 1.6), Vector((x, 0, 2.4)), C, parent=r, r=.08)
            bbox(f"enr{k}", (11.6, 2.4, .25), Vector((x, 0, 3.3)), pmat("en_roof", "#8E959B", .5), parent=r, r=.2)
            for q in range(6): bbox(f"enw{k}{q}", (1.3, 2.62, .9), Vector((x - 4.6 + q * 1.8, 0, 2.45)), M_GLASS, parent=r, r=.1)
            cube(f"enp{k}", (1.2, .05, .05), Vector((x, 0, 4.0)), M_METALK, parent=r)
        fsphere("enhl", .18, Vector((6.05, 0, 1.4)), glow("hl", "#FFF6E0", 3), parent=r)
    EN = bpy.data.objects.new("km_enoden", None); add(EN); EN.location = O + Vector((-40, RY, .2)); enoden(EN)
    ANIMS.append(("kamakura", lambda t, r=EN, x0=O.x - 40: setattr(r.location, "x", x0 + 9.0 * t)))
    for sx in (-1, 1):      # 踏切（黒と黄色のしま・赤い灯）
        p = O + Vector((sx * 4.2, RY - sx * 2.2, 0)); cyl(f"km_fk{sx}", .08, 3.2, p, M_WHITE)
        for k in range(6): bbox(f"km_fks{sx}{k}", (.18, .16, .22), p + Vector((0, 0, .3 + k * .44)), pmat("fk" + str(k % 2), ["#1A1A1A", "#F2C200"][k % 2], .5), r=.1)
        for dx in (-.3, .3): fsphere(f"km_fkl{sx}{dx}", .14, p + Vector((dx, -.1, 2.7)), glow("fkred", "#FF3030", 4))
        bbox(f"km_fkx{sx}", (1.0, .05, .15), p + Vector((0, -.1, 3.0)), M_WHITE, (0, .6, 0)); bbox(f"km_fkx2{sx}", (1.0, .05, .15), p + Vector((0, -.1, 3.0)), M_WHITE, (0, -.6, 0))
    for i in range(5): person_mob(f"km_mob{i}", O + Vector((TR.uniform(-3, 3), TR.uniform(4, 18), 0)), TR.uniform(0, 6.28))
    for i, x in enumerate((-13, -9, 10, 14)): tree(f"km_tree{i}", O + Vector((x, 14 + TR.uniform(-3, 3), 0)), 9, 4, n=10)
    K = O + Vector((0, 17.5, 0)); cyl("km_kor", 1.1, .9, K, BR); cyl("km_kort", 1.25, .15, K + Vector((0, 0, .9)), BR); prism("km_korr", (2.4, 2.4, 1.0), K + Vector((0, 0, 1.6)), BR)      # 香炉
    for q in range(4): cyl(f"km_korl{q}", .08, .7, K + Vector((math.cos(q * 1.57) * .8, math.sin(q * 1.57) * .8, .9)), BR)
    curve_line("km_smoke", [K + Vector((.1 * math.sin(k), 0, 1.2 + k * .5)) for k in range(8)], .08, pmat("km_smk", "#DCDCDC", .9, 0, emit=.3))
    TOWNS["kamakura"] = dict(light="day", stand=[O + Vector((.9, 3.2, 0))], face=0.0, members=["二階堂亜樹"],
                             cams=[dict(loc=O + Vector((1.2, -2.6, 1.0)), tgt=O + Vector((0, 26, 8.0)), lens=26, focus=O + Vector((.9, 3.2, 1.3))),
                                   dict(loc=O + Vector((-1.2, -.6, 1.25)), tgt=O + Vector((.9, 3.2, 1.25)), lens=45)])

def town_omihachiman(O):
    """近江八幡市（下石戟）: 夕方。八幡堀（石の護岸と水面）を和船がゆく。白壁の土蔵（黒い腰板・瓦屋根・なまこ壁ではなく板張り）、
    柳、石の橋、提灯。うしろに八幡山。"""
    kit()
    ground("oh_g", O + Vector((0, -11, 0)), 120, 30, pmat("oh_path", "#A89A82", .95, .2, 14, .3))      # 道（堀の手前 y<4 まで）
    # 堀（x 方向にのびる。幅 12m・水面は -1.8）
    bbox("oh_w", (120, 12, .2), O + Vector((0, 10, -1.9)), water("oh_water", "#3E5A4E", .05, 2, .4), r=0)
    for sy in (4.0, 16.0): stone_wall(f"oh_sw{sy}", O + Vector((-50, sy, -2.0)), O + Vector((50, sy, -2.0)), 2.0, M_STONE, .7)
    bbox("oh_far", (120, 18, .4), O + Vector((0, 25, -.2)), pmat("oh_path", "#A89A82", .95, .2, 14, .3), r=0)
    # 白壁の土蔵（向こう岸）: 白い壁・黒い板張りの腰・2段の瓦屋根・小さな窓・鬼瓦
    for i in range(7):
        x = -36 + i * 11 + TR.uniform(-1, 1); w = TR.uniform(8, 10); d = 7; h = TR.uniform(6.5, 8)
        p = O + Vector((x, 21, 0))
        bbox(f"oh_k{i}", (w, d, h), p + Vector((0, 0, h / 2)), M_PLASTER, r=.01)
        bbox(f"oh_kk{i}", (w + .06, d + .06, h * .38), p + Vector((0, 0, h * .19)), pmat("oh_yaki", "#2A2420", .8, .25, 22, .3), r=.01)      # 焼き板の腰
        for q in range(int(w / .5)): bbox(f"oh_kb{i}_{q}", (.04, .08, h * .38), p + Vector((-w / 2 + q * .5, -d / 2 - .04, h * .19)), pmat("oh_bat", "#1A1614", .7), r=.1)
        rf = prism(f"oh_rf{i}", (w + 1.4, d + 1.2, 2.2), p + Vector((0, 0, h)), kawara("oh_kawara", "#3D4248", .25)); rf.rotation_euler = (0, 0, math.pi / 2) if i % 3 == 1 else (0, 0, 0)
        bbox(f"oh_mune{i}", (w + 1.2 if i % 3 != 1 else .4, .5 if i % 3 != 1 else d + 1.2, .35), p + Vector((0, 0, h + 2.25)), pmat("oh_mune", "#2E3236", .5), r=.2)
        for sx in (-1, 1): fsphere(f"oh_oni{i}{sx}", .4, p + Vector((sx * (w / 2 + .7), 0, h + 2.2)) if i % 3 != 1 else p + Vector((0, sx * (d / 2 + .6), h + 2.2)), pmat("oh_mune", "#2E3236", .5), (.6, .6, 1))
        for q in range(2): bbox(f"oh_kw{i}{q}", (.9, .2, .9), p + Vector((-w / 4 + q * w / 2, -d / 2 - .05, h * .72)), pmat("oh_win", "#2A2420", .6), r=.08)
        if i % 2 == 0: bbox(f"oh_hisashi{i}", (w + .4, 1.0, .18), p + Vector((0, -d / 2 - .45, h * .55)), kawara("oh_kawara", "#3D4248", .25), (math.radians(-18), 0, 0), r=.02)
    # 柳（垂れる枝）
    for i, x in enumerate((-30, -14, 4, 22)):
        p = O + Vector((x, 17.2, 0)); top = p + Vector((0, 0, 6.5)); flimb(f"oh_yt{i}", p, top, .22, M_TRUNK)
        for q in range(46):
            a = TR.uniform(0, 6.28); r_ = TR.uniform(.6, 2.6); s0 = top + Vector((math.cos(a) * r_ * .5, math.sin(a) * r_ * .5, TR.uniform(-.6, .4)))
            pts = [s0 + Vector((math.cos(a) * r_ * (k / 6) * .8, math.sin(a) * r_ * (k / 6) * .8, -k * TR.uniform(.7, .9) + .3 * math.sin(k))) for k in range(7)]
            curve_line(f"oh_yb{i}_{q}", pts, .035, pmat("oh_yleaf", "#86A84E", .7, .3, 20, .4))
    # 石の橋（アーチ）
    br = O + Vector((26, 10, 0))
    for k in range(9):
        a = math.pi * k / 8; z = -1.4 + 2.2 * math.sin(a); y = -6 + 12 * k / 8
        bbox(f"oh_br{k}", (4.0, 1.6, .5), br + Vector((0, y, z)), M_STONE, (math.radians(-60 * math.cos(a)), 0, 0), r=.08)
    for sx in (-1.9, 1.9): curve_line(f"oh_brr{sx}", [br + Vector((sx, -6 + 12 * k / 8, -1.4 + 2.2 * math.sin(math.pi * k / 8) + .9)) for k in range(9)], .06, M_WOODK)
    # 和船（船頭が竿で進める・客の上に赤い毛氈）
    def wasen(nm, p):
        r = bpy.data.objects.new(nm, None); add(r); r.location = p; WD = pmat("oh_boat", "#8A6A48", .6, .3, 10, .3)
        bbox(nm + "h", (9, 1.9, .6), Vector((0, 0, 0)), WD, parent=r, r=.3)
        fsphere(nm + "bow", 1.0, Vector((4.6, 0, .15)), WD, (1.2, .95, .35), r)
        bbox(nm + "mo", (5, 1.5, .1), Vector((-.5, 0, .32)), pmat("oh_mosen", "#C8362E", .9, .1), parent=r, r=.1)
        for q in range(3): person_mob(f"{nm}p{q}", Vector((-2 + q * 1.6, 0, -.1)), 0, None, .62).parent = r
        g = person_mob(nm + "sendo", Vector((-4.0, 0, .3)), 0, "#2E3A4A", 1.0); g.parent = r
        fsphere(nm + "kasa", .55, Vector((-4.0, 0, 2.0)), pmat("oh_kasa", "#C9A86A", .8, .2), (1, 1, .28), r)
        flimb(nm + "sao", Vector((-4.3, .2, .9)), Vector((-6.4, .6, -2.5)), .035, pmat("oh_sao", "#C8B48A", .6), r)
        return r
    WS = wasen("oh_ws", O + Vector((-30, 10, -1.55)))
    ANIMS.append(("omihachiman", lambda t, r=WS, x0=O.x - 30: (setattr(r.location, "x", x0 + 1.6 * t), setattr(r, "rotation_euler", (math.radians(1.2 * math.sin(t * 1.7)), 0, 0)))))
    for i in range(16): chochin(f"oh_cl{i}", O + Vector((-36 + i * 4.4, 3.4, 2.3)), "#FFB070", 3.0, .8)
    for i in range(16): cyl(f"oh_clp{i}", .05, 2.0, O + Vector((-36 + i * 4.4, 3.4, 0)), M_WOODK)
    # うしろの八幡山（木の山とロープウェー）
    for j in range(40):
        q = O + Vector((TR.uniform(-80, 80), TR.uniform(90, 140), TR.uniform(0, 30) * (1 - abs(TR.uniform(-1, 1)))))
        fsphere(f"oh_mt{j}", TR.uniform(12, 20), q, TR.choice((M_LEAF, M_LEAF2)), (1, 1, .8))
    curve_line("oh_rope", [O + Vector((-30, 80, 10)), O + Vector((20, 120, 50))], .05, M_WIRE)
    fog("oh_fog", O + Vector((0, 90, 20)), (300, 140, 80), .004, "#F2C9A0")
    light("oh_L1", O + Vector((-4, 0, 3)), 150, "#FFC890", 1.5)
    TOWNS["omihachiman"] = dict(light="dusk", stand=[O + Vector((-2, 2.6, 0))], face=0.0, members=["下石戟"],
                                cams=[dict(loc=O + Vector((-9.0, .4, 1.3)), tgt=O + Vector((14, 10, 1.0)), lens=24, focus=O + Vector((-2, 2.6, 1.3))),
                                      dict(loc=O + Vector((-3.2, -1.2, 1.2)), tgt=O + Vector((-2, 2.0, 1.25)), lens=42)])

def aim(cam, C):
    """カメラの向き: C["keep"]（必ず画面に入れる点）が全部入る中で、C["tgt"] にいちばん近い向き（選手が画面から外れるのを防ぐ）"""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    loc = C["loc"]; d0 = (C["tgt"] - loc).normalized(); keep = C.get("keep", [])
    if not keep: cam.rotation_euler = d0.to_track_quat("-Z", "Y").to_euler(); return
    dk = sum(((p - loc).normalized() for p in keep), Vector()).normalized()
    for k in [i / 20 for i in range(21)]:
        d = d0.lerp(dk, k).normalized(); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update()
        ok = all(.12 < v.x < .88 and .08 < v.y < .92 and v.z > 0 for v in (w2c(bpy.context.scene, cam, p) for p in keep))
        if ok: return

TOWN_FUNCS = {"sumida": town_sumida, "kamakura": town_kamakura, "omihachiman": town_omihachiman}
for _f in ("towns3d_kit.py", "towns3d_east.py", "towns3d_tokyo.py", "towns3d_west.py"):      # 部品（その2）と、ほかの町（地方ごとのファイル。TOWN_FUNCS に足す）
    _p = os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "tools/b3d", _f)
    if os.path.exists(_p): exec(compile(open(_p, encoding="utf-8").read(), _f, "exec"))

# ---------------- ためし: 1つの町だけ組んで写す（CZ_TOWNTEST=名前、CZ_CAM=カメラの番号、--frames） ----------------
def town_test(key):
    for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
    w = bpy.data.worlds.new("tw"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements.new(.12)
    nt.links.new(tc.outputs["Generated"], sp.inputs["Vector"]); nt.links.new(sp.outputs["Z"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bg.inputs[0])
    sun = bpy.data.lights.new("sun", "SUN"); sun.angle = math.radians(3); so = bpy.data.objects.new("sun", sun); add(so)
    O = Vector((0, 0, 0)); TOWN_FUNCS[key](O); T = TOWNS[key]; set_light(T["light"])
    if "sun" in T:      # 町ごとの太陽（強さ・向き・色）。空の写真（sky）と向きをそろえる
        e_, r_, c_ = T["sun"]; so.data.energy = e_; so.rotation_euler = tuple(math.radians(a) for a in r_); so.data.color = hexc(c_)[:3]
    sc.view_settings.exposure = T.get("exposure", 0.0)
    SPECIAL.clear()
    for i, n in enumerate(T["members"]):
        PRE[n] = (100 + i, build_player(100 + i, person(_R, NAME2PID.get(n))))
        p = T["stand"][i]; place_player(n, p, math.radians(180) + T["face"], 1.0, "wave", desk=False, chair=False, stand=True)
    bpy.context.view_layer.update()
    cd = bpy.data.cameras.new("tcam"); cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; cd.clip_end = 5000; cam = bpy.data.objects.new("tcam", cd); add(cam); sc.camera = cam
    ci = int(os.environ.get("CZ_CAM", "0")); C = T["cams"][ci]
    r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    r_.resolution_x, r_.resolution_y = SIZE; r_.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    fr = [int(x) for x in arg("--frames", "0").split(",")]
    for f in fr:
        t = f / FPS
        for k, fn in ANIMS:
            if k == key: fn(t)
        for n, p in PEOPLE.items():
            B = p["body"]; ph = (p["idx"] * .9) % 6.28; k_ = math.sin(t * 7 + ph); pose_body(B, Vector((.30 + .06 * k_, -.76, 1.52)), None); B["head"].rotation_euler = (math.radians(-12), 0, 0)
        cam.location = C["loc"] + C.get("push", Vector()) * t; cd.lens = C["lens"]; aim(cam, dict(C, loc=cam.location.copy()))      # push＝1秒に動く量（ゆっくり寄る）
        cd.dof.use_dof = True; cd.dof.focus_distance = ((C.get("focus") or C["tgt"]) - C["loc"]).length; cd.dof.aperture_fstop = 2.8
        bpy.context.view_layer.update(); r_.filepath = os.path.join(OUT, f"{key}_c{ci}_f{f:04d}.png"); bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)

if os.environ.get("CZ_TOWNTEST"):
    town_test(os.environ["CZ_TOWNTEST"]); sys.exit(0)

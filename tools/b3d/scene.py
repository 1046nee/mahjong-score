# -*- coding: utf-8 -*-
"""3Dの対局の土台（2026-11-11〜・ユーザーの依頼）。Blender（bpy）で、会場・卓・牌・選手4人・カメラを作る。
  <bpyの入ったpython> tools/b3d/scene.py --tex <牌の絵のフォルダ> --out <出力フォルダ> [--theme dark|green] [--cams wide,mid,...] [--size 720x1280] [--samples 48]
- 牌の絵は tools/b3d/make_tile_tex.py で作る（まじゃすこの牌の表の面）
- 選手は実在の人の顔を写さない。髪の色と形・体格・ユニフォームの配色（4色まで）だけで「それらしさ」を出す。名前・ロゴ・実物の柄は使わない
- 席: 0=手前（南）・1=右・2=奥・3=左。各席の中身は「手前の席の座標」で作って、Z軸で90度ずつ回す
"""
import bpy, math, os, sys, random, json
from mathutils import Vector, Euler, Matrix, Quaternion

def arg(name, default):
    a = sys.argv
    return a[a.index(name) + 1] if name in a else default
TEX = arg("--tex", "")
OUT = arg("--out", ".")
THEME = arg("--theme", "dark")
CAMS = arg("--cams", "wide,mid,hand,top,meld").split(",")
SIZE = [int(x) for x in arg("--size", "720x1280").split("x")]
SAMPLES = int(arg("--samples", "48"))
def hana_iro(c): r, g, b = (int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)); return "#%02X%02X%02X" % (int(r * .90), int(g * .84), int(b * .80))
FACE = arg("--face", "nm")   # nm＝目・鼻・口（今の決まり。2026-11-12 ユーザーの判断）／eyes＝目だけ
ANIM = "--anim" in sys.argv      # 動きの試し（チーの5つの手順）。1コマずつ書き出す。途中で止まっても、できたコマは飛ばして続きから
FPS = int(arg("--fps", "30"))      # 1秒のコマ数。なめらかに見せるため30（2026-11-24 ユーザーの指定「極力なめらかな映像に」。前は12）
STEP = 0 if ANIM else int(arg("--step", "4"))   # 鳴きの手順のどこまで進んだか（0=鳴く前 … 5=打牌まで）

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection
random.seed(7)

# ---------------- 材質 ----------------
def hexc(h):
    h = h.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4   # sRGB → リニア
    return (f(r), f(g), f(b), 1)

_mats = {}
def mat(name, color, rough=.5, emit=0.0, metal=0.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    c = hexc(color) if isinstance(color, str) else color
    p.inputs["Base Color"].default_value = c
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = c
        p.inputs["Emission Strength"].default_value = emit
    _mats[name] = m
    return m

def tex_mat(code):
    name = "face_" + code
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    path = os.path.join(TEX, code + ".png")
    if os.path.exists(path):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
        # 牌の字が白く飛んで読めなかった（2026-11-25 ユーザーの指摘・全部の動画）。表の明るさを少し落とし（白が Standard で頭打ちにならない）、
        # 字は濃く（明るさを2乗に近づける＝白はほぼそのまま・色の字は濃くなる）、つやを弱める（上の照明が映りこんで白く光った）
        g = nt.nodes.new("ShaderNodeGamma"); g.inputs[1].default_value = 1.6
        mx = nt.nodes.new("ShaderNodeMixRGB"); mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; mx.inputs[2].default_value = (.80, .79, .76, 1)
        nt.links.new(t.outputs["Color"], g.inputs[0]); nt.links.new(g.outputs[0], mx.inputs[1]); nt.links.new(mx.outputs[0], p.inputs["Base Color"])
    else:
        p.inputs["Base Color"].default_value = hexc("#CFCCC4")
    p.inputs["Roughness"].default_value = .55
    if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value = .25
    _mats[name] = m
    return m

def pattern_mat(name, kind, cols):
    """ユニフォームの柄（実物の柄ではなく、配色だけ）。kind: zigzag / camo / lines / rings / check / hem / hemcheck / dlines / dots / sparkle / panel / plaid / vband / sakura / suit / plain"""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = .7
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cs = [hexc(c) for c in cols]
    el = ramp.color_ramp.elements
    while len(el) < len(cs): el.new(.5)
    for i, c in enumerate(cs):
        el[i].position = i / len(cs); el[i].color = c
    ramp.color_ramp.interpolation = "CONSTANT"
    if kind == "zigzag":
        w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "DIAGONAL"
        w.inputs["Scale"].default_value = 3.2; w.inputs["Distortion"].default_value = 6.0; w.inputs["Detail"].default_value = 0.0; w.inputs["Detail Scale"].default_value = .6
        nt.links.new(tc.outputs["Object"], w.inputs["Vector"]); nt.links.new(w.outputs["Fac"], ramp.inputs["Fac"])
    elif kind == "camo":
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 9.0; n.inputs["Detail"].default_value = 1.0
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
        for i in range(len(cs)): el[i].position = .36 + i * .1
    elif kind == "dlines":    # 斜めの太い線。色を並べた順に同じ幅で（同じ色を2回書くとその色が太くなる）
        w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "DIAGONAL"; w.wave_profile = "SAW"
        w.inputs["Scale"].default_value = 2.6; w.inputs["Distortion"].default_value = 0.0
        nt.links.new(tc.outputs["Object"], w.inputs["Vector"]); nt.links.new(w.outputs["Fac"], ramp.inputs["Fac"])
        for k in range(len(cs)): el[k].position = k / len(cs)
    elif kind in ("dots", "sparkle"):   # 地の色（色1）に色2の点を散らす。dots＝花びらくらいの大きさ・sparkle＝小さなきらきら
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 9.0 if kind == "dots" else 45.0
        vo.inputs["Randomness"].default_value = 1.0; nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
        dl = nt.nodes.new("ShaderNodeMath"); dl.operation = "LESS_THAN"; dl.inputs[1].default_value = .26 if kind == "dots" else .12
        nt.links.new(vo.outputs["Distance"], dl.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = cs[0]; mx.inputs["B"].default_value = cs[1]
        nt.links.new(dl.outputs["Value"], mx.inputs["Factor"]); nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
        _mats[name] = m; return m
    elif kind == "panel":     # 地の色（色1）に、片方の肩から斜めに色2の面。面の中に色3の小さな星（点）を散らす
        sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sx.inputs["Vector"])
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(sx.outputs["X"], ad.inputs[0]); nt.links.new(sx.outputs["Z"], ad.inputs[1])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = .1; nt.links.new(ad.outputs["Value"], gt.inputs[0])
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 60.0; nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
        dl = nt.nodes.new("ShaderNodeMath"); dl.operation = "LESS_THAN"; dl.inputs[1].default_value = .08; nt.links.new(vo.outputs["Distance"], dl.inputs[0])
        m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.inputs["A"].default_value = cs[1]; m1.inputs["B"].default_value = cs[2] if len(cs) > 2 else cs[1]
        nt.links.new(dl.outputs["Value"], m1.inputs["Factor"])
        m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.inputs["A"].default_value = cs[0]
        nt.links.new(gt.outputs["Value"], m2.inputs["Factor"]); nt.links.new(m1.outputs["Result"], m2.inputs["B"]); nt.links.new(m2.outputs["Result"], p.inputs["Base Color"])
        _mats[name] = m; return m
    elif kind in ("plaid", "vband", "sakura", "suit"):     # シーズンごとのユニフォームの柄（2026-12-21）。座標は胴の中（-0.5〜0.5）
        sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sx.inputs["Vector"])
        def mth(op, a, b=None):
            n_ = nt.nodes.new("ShaderNodeMath"); n_.operation = op
            for k_, v_ in enumerate((a, b)):
                if v_ is None: continue
                if isinstance(v_, (int, float)): n_.inputs[k_].default_value = v_
                else: nt.links.new(v_, n_.inputs[k_])
            return n_.outputs["Value"]
        def mix(a, b, f):
            n_ = nt.nodes.new("ShaderNodeMix"); n_.data_type = "RGBA"
            for sock, v_ in ((n_.inputs["A"], a), (n_.inputs["B"], b)):
                if isinstance(v_, tuple): sock.default_value = v_
                else: nt.links.new(v_, sock)
            nt.links.new(f, n_.inputs["Factor"]); return n_.outputs["Result"]
        if kind == "plaid":   # タータン: 地（色1）に、縦と横の太い帯（色2。重なる所が濃い）と、細い線（色3）
            def band(axis, w, off=0.0): return mth("LESS_THAN", mth("FRACT", mth("ADD", mth("MULTIPLY", sx.outputs[axis], 7.0), off)), w)
            f = mth("MULTIPLY", mth("ADD", band("X", .38), band("Z", .38)), .5)
            out = mix(cs[0], cs[1], f)
            if len(cs) > 2: out = mix(out, cs[2], mth("MAXIMUM", band("X", .06, .55), band("Z", .06, .55)))
        elif kind == "suit":  # 黒い上着（色1）・えり（色2）・白いシャツのV（色3）・ネクタイ（色4）。前だけ
            ax = mth("ABSOLUTE", sx.outputs["X"]); fr_ = mth("GREATER_THAN", sx.outputs["Y"], 0.0); v_w = mth("MULTIPLY", mth("ADD", sx.outputs["Z"], .06), .34)      # Vの半分の幅。上（Z＝.26）ほど広い
            out = mix(cs[0], cs[1], mth("MULTIPLY", fr_, mth("LESS_THAN", ax, mth("ADD", v_w, mth("MULTIPLY", mth("GREATER_THAN", v_w, 0.0), .038)))))
            out = mix(out, cs[2], mth("MULTIPLY", fr_, mth("LESS_THAN", ax, v_w))); out = mix(out, cs[3], mth("MULTIPLY", fr_, mth("LESS_THAN", ax, mth("MINIMUM", v_w, .024))))
        elif kind == "vband": # まん中の縦の太い帯（色2）。地は色1
            out = mix(cs[0], cs[1], mth("LESS_THAN", mth("ABSOLUTE", sx.outputs["X"]), .085))      # 帯は胴の幅の4割（広いと無地に見えた）
        else:                 # 桜: 地（色1）に花びら（色2）。下ほど多い
            vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 14.0; vo.inputs["Randomness"].default_value = 1.0
            nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
            th = mth("ADD", mth("MULTIPLY", sx.outputs["Z"], -.3), .14)      # 上（Z＝0.5）で .0（無し）・下（Z＝-0.5）で .29
            out = mix(cs[0], cs[1], mth("LESS_THAN", vo.outputs["Distance"], th))
        nt.links.new(out, p.inputs["Base Color"]); _mats[name] = m; return m
    elif kind == "rings":     # 横じま（色1が太い地・色2が細い線）。そでなら輪の線になる
        w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "Z"
        w.inputs["Scale"].default_value = 3.0; w.inputs["Distortion"].default_value = 0.0
        nt.links.new(tc.outputs["Object"], w.inputs["Vector"]); nt.links.new(w.outputs["Fac"], ramp.inputs["Fac"])
        el[0].position = 0
        for k in range(1, len(cs)): el[k].position = .74 + (k - 1) * .08
    elif kind == "lines":
        w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "DIAGONAL"
        w.inputs["Scale"].default_value = 2.2; w.inputs["Distortion"].default_value = 0.0
        nt.links.new(tc.outputs["Object"], w.inputs["Vector"]); nt.links.new(w.outputs["Fac"], ramp.inputs["Fac"])
        el[0].position = 0;
        for i in range(1, len(cs)): el[i].position = .86 + (i - 1) * .06
    elif kind == "hem":       # 上は無地（色1）、すそは迷彩（色2〜）。BEAST X のような切りかえ
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 9.0; n.inputs["Detail"].default_value = 1.0
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        r2 = nt.nodes.new("ShaderNodeValToRGB"); r2.color_ramp.interpolation = "CONSTANT"; e2 = r2.color_ramp.elements
        cam = cs[1:]
        while len(e2) < len(cam): e2.new(.5)
        for k, c in enumerate(cam): e2[k].position = .36 + k * .1 if k else 0; e2[k].color = c
        nt.links.new(n.outputs["Fac"], r2.inputs["Fac"])
        sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sx.inputs["Vector"])
        cut = nt.nodes.new("ShaderNodeMath"); cut.operation = "LESS_THAN"; cut.inputs[1].default_value = -.06
        nt.links.new(sx.outputs["Z"], cut.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = cs[0]
        nt.links.new(cut.outputs["Value"], mx.inputs["Factor"]); nt.links.new(r2.outputs["Color"], mx.inputs["B"]); nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
        _mats[name] = m; return m
    elif kind == "hemcheck":  # 上は無地（色1）、すそは市松（色2・色3）。ドリブンズのような切りかえ
        ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 40.0
        ck.inputs["Color1"].default_value = cs[1]; ck.inputs["Color2"].default_value = cs[2]
        sx = nt.nodes.new("ShaderNodeSeparateXYZ"); cut = nt.nodes.new("ShaderNodeMath"); cut.operation = "LESS_THAN"; cut.inputs[1].default_value = -.02
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = cs[0]
        for a_, b_ in ((tc.outputs["Object"], ck.inputs["Vector"]), (tc.outputs["Object"], sx.inputs["Vector"]), (sx.outputs["Z"], cut.inputs[0]),
                       (cut.outputs["Value"], mx.inputs["Factor"]), (ck.outputs["Color"], mx.inputs["B"]), (mx.outputs["Result"], p.inputs["Base Color"])):
            nt.links.new(a_, b_)
        _mats[name] = m; return m
    elif kind == "check":     # 地の色に、市松の模様がところどころ入る（色1=地・色2=市松の明るい色・色3=差し色）
        ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 42.0
        ck.inputs["Color1"].default_value = cs[1]; ck.inputs["Color2"].default_value = cs[0]
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 4.0; n.inputs["Detail"].default_value = 0.0
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .56; mr.inputs["From Max"].default_value = .58
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = cs[0]
        for a_, b_ in ((tc.outputs["Object"], ck.inputs["Vector"]), (tc.outputs["Object"], n.inputs["Vector"]), (n.outputs["Fac"], mr.inputs["Value"]),
                       (mr.outputs["Result"], mx.inputs["Factor"]), (ck.outputs["Color"], mx.inputs["B"]), (mx.outputs["Result"], p.inputs["Base Color"])):
            nt.links.new(a_, b_)
        _mats[name] = m; return m
    else:
        p.inputs["Base Color"].default_value = cs[0]; _mats[name] = m; return m
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    _mats[name] = m
    return m

def add_band(m, color, lo=-.17, hi=-.07):
    """ユニフォームの胴に、おなかの高さの横の帯を足す（胴の中の座標の z が lo〜hi の所だけ color）"""
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; bc = p.inputs["Base Color"]
    src = bc.links[0].from_socket if bc.links else None
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sx.inputs["Vector"])
    g1 = nt.nodes.new("ShaderNodeMath"); g1.operation = "GREATER_THAN"; g1.inputs[1].default_value = lo
    l1 = nt.nodes.new("ShaderNodeMath"); l1.operation = "LESS_THAN"; l1.inputs[1].default_value = hi
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"
    nt.links.new(sx.outputs["Z"], g1.inputs[0]); nt.links.new(sx.outputs["Z"], l1.inputs[0]); nt.links.new(g1.outputs["Value"], mu.inputs[0]); nt.links.new(l1.outputs["Value"], mu.inputs[1])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["B"].default_value = hexc(color)
    if src: nt.links.new(src, mx.inputs["A"])
    else: mx.inputs["A"].default_value = bc.default_value
    nt.links.new(mu.outputs["Value"], mx.inputs["Factor"]); nt.links.new(mx.outputs["Result"], bc)

# ---------------- 形 ----------------
def add(obj):
    col.objects.link(obj); return obj

def box(name, size, loc, m, bevel=0.0, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    o.data.materials.append(m)
    if bevel:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        b = o.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 4
        for poly in o.data.polygons: poly.use_smooth = True
    if parent: o.parent = parent
    return o

def sphere(name, r, loc, m, scale=(1, 1, 1), parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m)
    for poly in o.data.polygons: poly.use_smooth = True
    if parent: o.parent = parent
    return o

def set_limb(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a
    o.location = (a + b) / 2; o.scale = (1, 1, d.length)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()

def limb(name, a, b, r, m, parent=None):
    """a→b の円柱（腕）"""
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=1, vertices=20, end_fill_type="NOTHING" if name.startswith(("uarm", "farm", "thigh", "shin")) else "NGON")      # 手足はふた無し（ふたがあると、つなぎ目の陰影が黒ずむ。両端は丸い関節でかくれる）
    o = bpy.context.object; o.name = name
    set_limb(o, a, b)
    o.data.materials.append(m)
    for poly in o.data.polygons: poly.use_smooth = len(poly.vertices) == 4      # ふた（両端の丸い面）までなめらかにすると、つなぎ目が黒ずむ
    if parent: o.parent = parent
    return o

# 手足の長さ（2026-12-22 ユーザーの指定「腕も足も長すぎる。短めにしてキャッチーに」。どうぶつの森のような、手足の短い頭身）。顔・髪・胴・服は変えない
#   short＝腕 約2/3・脚 約1/2（学園・出身地・生まれた順・雀荘・まとめ画像・人の見本）／long＝前の長さ（牌をつかむ所作の動画。短いと河や山に手が届かない）。--limbs で選べる
HITO = ("chizu", "nenrei", "jansou", "taku", "jansoucut", "hataraku", "rekishi", "sasou", "hachinin", "shinseki", "shokuba", "matome", "stage", "share", "dice", "machine", "saikyo", "chip", "xheya", "hitob", "zenshin")      # 人が主役の動画。**ここに名前を足せば、体の作りも必ず今の決まり（短い体。頭：胴：脚＝44：32：24・腰の部品なし）になる**。一覧を2つに分けていた時に、全自動卓だけ昔の長い体で描いてしまった（2026-12-25）
LIMBS = arg("--limbs", "short" if arg("--scene", "chi") in HITO + ("gakuen",) or arg("--sheet", "") else "long"); SHORT = LIMBS == "short"
UA_LEN, FA_LEN = (.118, .104) if SHORT else (.29, .27)        # 上腕・前腕の長さ（固定。腕を伸び縮みさせない）
TH_LEN, SN_LEN = (.105, .090) if SHORT else (.31, .29)        # もも・すねの長さ（gakuen3d.py の place_player）
TORSO_H, HIP_Z, TORSO_W, TORSO_D = (.28, .87, .62, .74) if SHORT else (.52, .62, 1.0, 1.0)      # 胴（服）の縦の長さ・脚の付け根の高さ。short は服を短く、すそを広げ、脚を服のすぐ下から出す（2026-12-22 ユーザーの指摘「服が縦に長い・足の生え方が変」）
LEG_DROP = HIP_Z - .02 - TH_LEN - SN_LEN      # 立つとき、足が床につくまで体を下げる量
def ik_elbow(sh, w, pole):
    """肩 sh と手首 w から、ひじの位置を決める（2本の骨の長さは固定・ひじは pole の向きに曲がる）"""
    d = w - sh; D = max(abs(UA_LEN - FA_LEN) + 1e-4, min(d.length, (UA_LEN + FA_LEN) * .999))
    n = d.normalized() if d.length > 1e-6 else Vector((0, 1, 0))
    a = (UA_LEN ** 2 - FA_LEN ** 2 + D * D) / (2 * D)
    h = math.sqrt(max(0.0, UA_LEN ** 2 - a * a))
    p = pole - n * pole.dot(n)
    p = p.normalized() if p.length > 1e-6 else Vector((1, 0, 0))
    return sh + n * a + p * h

SLV = .70 if SHORT else .58      # 半袖の長さ（肩→ひじの何割まで袖か）

def ramp(x, a, b): k = max(0.0, min(1.0, (x - a) / (b - a))); return k * k * (3 - 2 * k)      # a で0・b で1。境目で急に切り替えない（手や腕が、1コマで飛ぶ）
def pose_arm(A, sh, w):
    """腕1本を、肩 sh・手首 w の位置に合わせる。ひじは外・後ろ・下へ曲がる。手は前腕の向きに向ける"""
    sh, w = Vector(sh), Vector(w)
    if SHORT and w.z > sh.z + .04: k_ = ramp(w.z, sh.z + .04, sh.z + .24); x_ = abs(w.x); w = w.lerp(Vector((A["sx"] * (x_ + (max(.30, .42 + (min(x_, .32) - .25) * 2.4) - x_) * (1 - ramp(x_, .32, .40))), max(w.y, sh.y + .13), min(w.z, sh.z + .30))), k_)      # 上げた手は、大きな頭のうしろにかくれないよう、外と前へ
    if SHORT and (w - sh).length > (UA_LEN + FA_LEN) * .985: w = sh + (w - sh).normalized() * (UA_LEN + FA_LEN) * .985      # 届かない所へは伸ばさない（手は届く所まで）
    m_ = (UA_LEN + FA_LEN) * .86 * ramp(w.z, sh.z + .03, sh.z - .08) if SHORT else 0
    if (w - sh).length < m_: w = sh + (w - sh).normalized() * m_      # 短い腕はほとんどまっすぐ（ひじを大きく折ると、枝のように見える）
    el = ik_elbow(sh, w, Vector((.35 * A["sx"], -.45, -.7) if SHORT else (.55 * A["sx"], -.45, -.7)))
    if el.y > -.56: el.z += (max(el.z, TOP + .07) - el.z) * ramp(el.y, -.56, -.50)          # 卓の上では、ひじを卓にめりこませない
    set_limb(A["ua"], sh, el); set_limb(A["fa"], el, w)
    if A.get("slv"): set_limb(A["slv"], sh, sh.lerp(el, SLV))
    A["eb"].location = el; A["shd"].location = sh; A["hand"].location = w
    A["hand"].rotation_euler = (w - el).to_track_quat("Y", "Z").to_euler()
    if SHORT:
        d_ = (w - el).normalized(); A["hand"].scale = (.92, .92, .92); A["hand"].rotation_euler = (Vector((0, 1, 0)).rotation_difference(d_) @ Quaternion((0, 1, 0), math.radians(78 * A["sx"]) * ramp(d_.z, -.60, -.75))).to_euler()      # 下ろした手は、手のひらを体に向ける。向きは「前」からいちばん近い回し方で決める（上を基準にすると、真下を向く所で、手が1コマで裏返る）

def pose_body(B, w_right, w_left=None):
    """右手の行き先に合わせて、腕が届かない分だけ上体を前に倒す（腕を棒のように伸ばさない）。左腕は休みの位置のまま肩だけ付いていく"""
    R, L = B["R"], B["L"]
    w = Vector(w_right)
    need = max(0.0, (w - R["sh"]).length - (UA_LEN + FA_LEN) * .92)
    k = min(need, B.get("lean_max", .05 if SHORT else .16))      # 倒しすぎると、大きな頭が左肩の上のカメラをふさぐ（.40 で画面が真っ黒になった）。手積み（tezumi）は向かいの山まで手をのばすので大きく
    if B.get("stand"): k = 0.0      # 立っている人は、手を上げても体を傾けない（傾けると、頭が前と横へ出て、首がずれて見える。2026-12-22 ユーザーの指摘）
    d = w - R["sh"]; d.z = 0
    d = d.normalized() if d.length > 1e-6 else Vector((0, 1, 0))
    lean = d * k + Vector((0, 0, -.22 * k))
    ang = math.atan2(k, .34)
    if SHORT:      # 体のパーツをずらさない（2026-12-22 ユーザーの指定）: 胴・頭・襟・肩は、組み立てた時の位置関係のまま1つの固まりで、脚の付け根を軸に倒す。頭だけ・胴だけを動かさない
        e_ = Euler((B["torso_rx"] - ang, 0, -.5 * ang * d.x)); M_ = e_.to_matrix() @ Euler((math.radians(-10), 0, 0)).to_matrix().inverted(); C_ = Vector((0, -.80, HIP_Z)); at_ = lambda v: C_ + M_ @ (Vector(v) - C_)
        B["torso"].rotation_euler = e_; B["torso"].location = at_(B["torso_loc"]); B["collar"].location = at_(B["collar_loc"]); B["head"].location = at_(B["head_loc"]); B["head"].rotation_euler = (math.radians(8) + ang * .35, 0, 0)
        pose_arm(R, at_(R["sh"]), w); pose_arm(L, at_(L["sh"]), Vector(w_left) if w_left is not None else L["rest"]); return
    B["torso"].rotation_euler = (B["torso_rx"] - ang, 0, -.5 * ang * d.x)
    B["torso"].location = B["torso_loc"] + Vector((lean.x * .45, lean.y * .45, lean.z * .4))
    B["collar"].location = B["collar_loc"] + lean * .9
    B["head"].location = B["head_loc"] + lean * .95
    B["head"].rotation_euler = (math.radians(8) + ang * .35, 0, 0)
    pose_arm(R, R["sh"] + lean, w)
    pose_arm(L, L["sh"] + lean * .6, Vector(w_left) if w_left is not None else L["rest"])     # 左手は、行き先があるときだけ動かす（ロンで両手で手牌を倒す。2026-11-14）

def body_check(nm, p):
    """体のつなぎ目が離れていないか（1コマごと）。離れていたら、その場で書き出しを止める。p＝PEOPLE の1人。長さは体の中の座標（m）"""
    B = p["body"]; bad = []; ends = lambda o: [o.matrix_basis @ Vector((0, 0, z)) for z in (-.5, .5)]; v_ = Vector
    def near(what, a, b, tol=.004):
        if (a - b).length > tol: bad.append(f"{what} {(a - b).length * 100:.1f}cm")
    R0 = Euler((math.radians(-10), 0, 0)).to_matrix(); T_ = B["torso"]; m_ = T_.rotation_euler.to_matrix() @ R0.inverted(); C_ = Vector((0, -.80, HIP_Z)); go = lambda v: T_.location + m_ @ (Vector(v) - B["torso_loc"])
    near("胴と脚", go(C_), C_); near("頭と胴", B["head"].location, go(B["head_loc"]))
    if B.get("stand") and not B.get("bow"):      # おじぎの間は別。立っている人の頭は、腰の真上（左右0・前後4cmまで）。体の傾きで頭だけ外へ出て見えるのを防ぐ
        h_ = B["head"].location
        if abs(h_.x) > .004 or abs(h_.y + .80) > .04: bad.append(f"頭が腰の真上にない（横{h_.x * 100:.1f} 前{(h_.y + .80) * 100:.1f}cm）")
    for k in ("R", "L"):
        A = B[k]; a0, a1 = ends(A["ua"]); f0, f1 = ends(A["fa"]); near(k + "肩", a0, go(A["sh"])); near(k + "ひじ", a1, f0); near(k + "手", f1, A["hand"].location); near(k + "肩の丸み", A["shd"].location, a0)
    for th_, sh_, so_, sx, hp in p.get("legs", ()): t0, t1 = ends(th_); s0, s1 = ends(sh_); near("脚の付け根", t0, v_(hp)); near("ひざ", t1, s0); near("足", so_.location, s1, .055)
    s = p["root"].scale; hs = B["head"].scale
    if not p.get("ukibori") and max(s) - min(s) > 1e-4 or max(hs) - min(hs) > 1e-4 or abs(hs[0] - 1.5) > 1e-3: bad.append("大きさがゆがんでいる")      # ukibori＝牌の浮き彫りとして、わざとうすくした人（paihen の締めだけ。つなぎ目は同じように見る）
    if bad: raise RuntimeError(f"体のパーツがずれている: {nm} " + "・".join(bad))
def bodies_check(P):
    bpy.context.view_layer.update()
    for nm, p in P.items():
        if p["root"].location.z > -40 and not p["body"]["torso"].hide_render: body_check(nm, p)      # 胴を映さない人（手前の人の目で見る絵で、画面の外の肩まで腕をのばす人）は見ない
def empty(name, parent=None):
    e = bpy.data.objects.new(name, None); add(e)
    if parent: e.parent = parent
    return e

# ---------------- 牌 ----------------
TS = 1.1                                 # 牌の大きさの倍率（本物は1.0）。河に6枚＋リーチの横向き1枚を並べても、となりの河にかからない大きさ（2026-11-14 ユーザーの指定。1.2 だと、河の6枚目が左右の人の河の所まで出た）
TW, TL, TT = 0.024 * TS, 0.032 * TS, 0.017 * TS      # 幅・長さ・厚み（m）
TILE_R = .0011 * TS                      # 辺と角の丸み（本物で約1mm）
HP = TW + .0006                          # 手牌のとなりとの間隔
HX0 = -6 * HP - .03                      # 席0の手牌（13枚）の左端の中心
RP = TW + .003                           # 河のとなりとの間隔
RIVER_W = 5 * RP + TL + .003             # 河の1段の幅（5枚＋リーチの横向き1枚）
RX0 = -RIVER_W / 2 + TW / 2               # 河の1枚目の中心（6枚で折り返す）。横向き1枚まで入れた1段が、卓の真ん中にそろう
TAKEN = float(arg("--taken", ".5"))   # 山から取った割合（配牌＋ツモ。0＝配る前）
DORA = arg("--dora", "m8")            # ドラ表示牌
RY, WY, HY = -.118, -.262, -.335         # 河・山・手牌の位置（手前の席の座標の y）。手牌と山のあいだは、倒した牌1枚（TL）が入る広さにする（-.255/-.318 だと、晒した牌が山の下にもぐった）
DAHAI_HAND = (Vector((.01, -.50, 1.00)), Vector((.01, -.22, .80)), 12.4)      # 自分の頭の前・下から（頭も胴も消さない。頭はこの上と後ろにあるので映らない＝2026-11-27 ユーザーの指定「人を透過させない」）。手牌14枚の字と河が入る
BACK = {"dark": "#2F62C8", "green": "#177083"}[THEME]   # 牌の背の色
_tile_mesh = {}
TILES3D = arg("--tiles3d", "")      # 3Dの牌（assets/tiles3d/*.glb＝アプリのコレクションと同じ牌）に差しかえる（2026-12-14 ユーザーの指定「牌だけ3Dに」）
def _red_mat(m0):
    """表の絵の材質を写して、絵の中のインク（黒・紺・緑・赤）を全部、赤だけにする（2026-12-24 ユーザーの指定「黒や紺の要素はなく、赤だけに」）。
    濃い所だけを塗ると、字のふちに紺や緑のにじみが残って黒ずんで見える。ふちのぼけた所も、地の色と赤の間の色に置きかえる"""
    m = m0.copy(); m.name = m0.name + "_red"
    for nd in m.node_tree.nodes:
        if nd.type == "TEX_IMAGE" and nd.image and not nd.image.name.split(".")[0].endswith("_n"):      # _n＝凹凸の絵は、さわらない
            im = nd.image.copy(); im.name = nd.image.name + "_red"
            import numpy as _np
            px = _np.array(im.pixels[:], dtype=_np.float32).reshape(-1, 4); c_ = px[:, :3]; lum = c_ @ _np.array([.299, .587, .114], _np.float32); paper = _np.median(c_[lum > .8], axis=0) if (lum > .8).any() else _np.array([.93, .93, .90], _np.float32); pl = float(paper @ _np.array([.299, .587, .114]))
            sat = c_.max(1) - c_.min(1); t_ = _np.clip((pl - lum) / (pl - .30), 0, 1); t_ = _np.clip((_np.maximum(t_, _np.clip((sat - .06) / .45, 0, 1)) - .32) / .5, 0, 1)[:, None]; red = _np.array([.83, .153, .137], _np.float32); px[:, :3] = paper * (1 - t_) + red * t_
            im.pixels[:] = px.ravel().tolist(); im.pack(); nd.image = im
    return m
def tile_mesh_glb(code):
    """glb の牌（本体＋表の面）を1つの形にまとめて、この scene の牌の大きさ（TW・TL・TT）にそろえる。
    glb は寝かせた形（表が +Z・絵の上が +Y・底が z=0）なので、tile_mesh と同じ向き。裏（back）は本体だけ。赤五は glb が無いので普通の五"""
    c = code[:2] if code != "back" else "z1"
    fp = os.path.join(TILES3D, c + ".glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=fp)
    new = [o for o in bpy.data.objects if o not in before]
    ms = [o for o in new if o.type == "MESH" and not (code == "back" and o.name.startswith("face"))]
    import bmesh
    bm = bmesh.new(); mats = []
    for o in ms:
        me_ = o.data.copy(); me_.transform(o.matrix_world)
        off = len(mats); mats += list(me_.materials)
        for poly in me_.polygons: poly.material_index += off
        bm.from_mesh(me_); bpy.data.meshes.remove(me_)
    me = bpy.data.meshes.new("tile3d_" + code); bm.to_mesh(me); bm.free()
    if code.endswith("r"):      # 赤五: glb が無いので、普通の五の表の絵の濃い字を赤に塗りかえた絵にする（2026-12-15）
        mats = [_red_mat(m_) if m_.name.startswith("face") else m_ for m_ in mats]
    for m_ in mats: me.materials.append(m_)
    xs = [v.co for v in me.vertices]
    mn = Vector([min(v[i] for v in xs) for i in range(3)]); mx = Vector([max(v[i] for v in xs) for i in range(3)])
    sx, sy, sz = TW / (mx.x - mn.x), TL / (mx.y - mn.y), TT / (mx.z - mn.z)
    for v in me.vertices:
        v.co = Vector(((v.co.x - (mn.x + mx.x) / 2) * sx, (v.co.y - (mn.y + mx.y) / 2) * sy, (v.co.z - mn.z) * sz))
    me.update()
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
    _tile_mesh[code] = me
    return me
def tile_mesh(code):
    """寝かせた牌（表が上・絵の上が +Y）。白い本体＋背の色の層＋表の絵の面"""
    if code in _tile_mesh: return _tile_mesh[code]
    if TILES3D: return tile_mesh_glb(code)
    hw, hl = TW / 2, TL / 2
    zb = TT * .32
    V = [(-hw, -hl, 0), (hw, -hl, 0), (hw, hl, 0), (-hw, hl, 0),           # 0-3 底
         (-hw, -hl, zb), (hw, -hl, zb), (hw, hl, zb), (-hw, hl, zb),       # 4-7 背の層の上
         (-hw, -hl, TT), (hw, -hl, TT), (hw, hl, TT), (-hw, hl, TT)]       # 8-11 表
    F = [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),     # 背の層
         (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11),               # 白い側面
         (8, 9, 10, 11)]                                                              # 表
    me = bpy.data.meshes.new("tile_" + code); me.from_pydata(V, [], F)
    me.materials.append(mat("tile_back", BACK, .35)); me.materials.append(mat("tile_white", "#E6E2D7", .5))
    me.materials.append(tex_mat(code) if code != "back" else mat("tile_white", "#E6E2D7", .5))
    for i, poly in enumerate(me.polygons):
        poly.material_index = 0 if i < 5 else (1 if i < 9 else 2)
    uv = me.uv_layers.new(name="UV")
    for poly in me.polygons:
        if poly.index == 9:
            for li, co in zip(poly.loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)]):
                uv.data[li].uv = co
    # 辺と角を少しだけ丸める（2026-11-14 ユーザーの指定「本物の牌は、各辺や角がほんの少し丸みを帯びている」）。
    #   直角の辺だけ（背の層と白の境目は平らなので丸めない）。3段の丸みにして、なめらかに見せる
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(45)]
    bmesh.ops.bevel(bm, geom=ed, offset=TILE_R, offset_type="OFFSET", segments=3, profile=.5, affect="EDGES", clamp_overlap=True)
    # 丸めた所の色は高さで決め直す（bevel は となりの面の色を引き継ぐので、表の絵の面の縁が背の青や絵の端の色になった。2026-11-14 ユーザーの指摘「牌の枠が青い」）
    for f in bm.faces:
        cz = f.calc_center_median().z
        if cz < zb - 1e-6: f.material_index = 0                                   # 背の層
        elif f.normal.z > .999 and cz > TT - 1e-5 and f.material_index == 2: pass   # 表の絵の面
        else: f.material_index = 1                                                # 白
    # 面の向き（法線）は、面の広さで重みをつけて決める。ただの smooth だと、広い平らな面が丸めた面のほうへ引っぱられて、
    #   背の青と白の境目に段があるように見えた（形は平らにつながっている。2026-11-14 ユーザーの指摘「段差がないように」）
    bm.normal_update()
    vn = []
    for v in bm.verts:
        n = Vector((0, 0, 0))
        for f in v.link_faces: n += f.normal * f.calc_area() ** 2
        vn.append(n.normalized())
    bm.to_mesh(me); bm.free()
    me.shade_smooth()
    me.normals_split_custom_set_from_vertices(vn)
    me.update()
    _tile_mesh[code] = me
    return me

def tile(code, loc, parent, pose="lie", rz=0.0, name=None):
    """pose: lie（表が上）/ stand（立てる・表が手前＝-Y）/ down（裏が上）"""
    o = bpy.data.objects.new(name or ("t_" + code), tile_mesh(code)); add(o); o.parent = parent
    x, y, z = loc
    if pose == "stand":
        o.rotation_euler = Euler((math.radians(90), 0, rz), "XYZ"); o.location = (x, y + TT, z + TL / 2)      # 底が z、表が -Y
    elif pose == "down":
        o.rotation_euler = Euler((math.radians(180), 0, rz), "XYZ"); o.location = (x, y, z + TT)
    else:
        o.rotation_euler = Euler((0, 0, rz), "XYZ"); o.location = (x, y, z)
    return o

if "--tileimgs" in sys.argv:      # 説明のカード・札に出す牌の絵を、3Dの牌そのもので書き出す（2026-11-25 ユーザーの指定「平面ののっぺりした牌でなく、3D動画の牌の感じで」）
    out_ = arg("--tileimgs", ""); os.makedirs(out_, exist_ok=True)
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(arg("--samples", "32")); sc.cycles.use_denoising = True
    sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.render.resolution_x, sc.render.resolution_y = 600, 760
    w_ = bpy.data.worlds.new("w"); sc.world = w_; w_.use_nodes = True; w_.node_tree.nodes["Background"].inputs[0].default_value = (.85, .88, .9, 1); w_.node_tree.nodes["Background"].inputs[1].default_value = .6
    for k_, (loc_, rot_, e_) in enumerate((((.3, -.6, .7), (55, 0, 25), 18), ((-.4, -.3, .5), (60, 0, -50), 7))):
        ld = bpy.data.lights.new(f"T{k_}", "AREA"); ld.energy = e_; ld.size = .6
        o_ = bpy.data.objects.new(f"T{k_}", ld); sc.collection.objects.link(o_); o_.location = loc_; o_.rotation_euler = [math.radians(v) for v in rot_]
    cd_ = bpy.data.cameras.new("tc"); cd_.lens = 85; cam_ = bpy.data.objects.new("tc", cd_); sc.collection.objects.link(cam_); sc.camera = cam_
    cam_.location = (0, -.21, TL / 2 + .075); tg_ = Vector((0, 0, TL / 2 + .002)); cam_.rotation_euler = (tg_ - Vector(cam_.location)).to_track_quat("-Z", "Y").to_euler()      # 正面から（斜めにしない。2026-11-25 ユーザーの指定）。少しだけ上から＝上のふちの厚みと背の青がわずかに見える
    if "--front" in sys.argv:      # 真正面から（平行投影・ふちも背も見えない）。表に並べると牌どうしがぴったりくっつく（2026-12-18 ユーザーの指定「牌はすべて正面からの絵で」。待ちの形の表）
        cd_.type = "ORTHO"; cd_.ortho_scale = TL * 1.04; sc.render.resolution_x, sc.render.resolution_y = 300, round(300 * TL / TW)      # 少し引いて角の丸みを入れる（ふちが白い表の地に溶けないように）。余白は書き出したあと透明の所で切る
        w_.node_tree.nodes["Background"].inputs[1].default_value = .3      # 白い表の上で表の面が白く飛ばないように
        cam_.location = (0, -.3, TL / 2); cam_.rotation_euler = (math.radians(90), 0, 0)
    codes_ = [f"{s_}{n_}" for s_ in "mps" for n_ in range(1, 10)] + ["m5r", "p5r", "s5r"] + [f"z{n_}" for n_ in range(1, 8)]
    for c_ in codes_:
        if not TILES3D and not os.path.exists(os.path.join(TEX, c_ + ".png")): continue
        o_ = tile(c_, (0, -TT, 0), None, "stand")
        sc.render.filepath = os.path.join(out_, c_ + ".png"); bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(o_, do_unlink=True); print("TILE", c_, flush=True)
    sys.exit(0)

# ---------------- 卓 ----------------
TOP = 0.76                 # フェルトの高さ
FELT = 0.74                # フェルトの1辺
# 鳴いた牌（晒した牌）の置き場＝卓の自分から見て右の角（2026-11-14 ユーザーの指定「麻雀卓の角にしっかり置く」）。
#   MR＝並びの右の端（x）、MY＝倒した牌の中心（y）。右と手前のふちから少しだけ空ける
MR = FELT / 2 - .008
MY = -FELT / 2 + .008 + TL / 2
def build_table():
    t = empty("table")
    body_col = {"dark": "#E75620", "green": "#F4F4F1"}[THEME]     # 暗い会場＝卓の側をまじゃすこのオレンジに／緑の背景＝白い卓
    felt_col = "#178A8C" if THEME == "dark" else "#1A8F86"
    box("tbl_body", (1.0, 1.0, .13), (0, 0, TOP - .071), mat("tbl_body", body_col, .35), bevel=.035, parent=t)
    box("tbl_felt", (FELT, FELT, .012), (0, 0, TOP - .006 + .0005), mat("felt", felt_col, .95), parent=t)
    box("tbl_rim", (FELT + .06, FELT + .06, .02), (0, 0, TOP - .0125), mat("tbl_rim", "#FFFFFF" if THEME == "green" else "#F7F3EA", .4), parent=t)
    box("console", (.15, .15, .012), (0, 0, TOP + .006), mat("console", "#1B1F22", .3, metal=.4), bevel=.004, parent=t)
    box("console_led", (.05, .05, .004), (0, 0, TOP + .014), mat("console_led", "#C8D8FF", .3, emit=1.5), parent=t)
    box("tbl_pole", (.14, .14, .62), (0, 0, .33), mat("pole", "#16181A", .4), parent=t)
    box("tbl_foot", (.62, .62, .04), (0, 0, .02), mat("pole", "#16181A", .4), bevel=.01, parent=t)
    for i in range(4):   # 点数の表示（赤いLEDの帯）。各席の右手前の側面
        e = empty(f"disp_piv{i}", t); e.rotation_euler = (0, 0, i * math.pi / 2)
        box(f"disp{i}", (.22, .008, .035), (.24, -.503, TOP - .05), mat("disp", "#101214", .3), parent=e)
        box(f"led{i}", (.16, .004, .016), (.24, -.5075, TOP - .05), mat("led_red", "#FF2A1A", .3, emit=4.0), parent=e)
    return t

# ---------------- 席ごとの牌 ----------------
def seat_root(i):
    e = empty(f"seat{i}"); e.rotation_euler = (0, 0, i * math.pi / 2); return e

HANDS = [
    ["p3", "p4", "p6", "p7", "p8", "s3", "s5", "s6", "s7", "s8", "s8", "m4", "m5"],     # 席0（鳴く人）。左から。六萬をチーして三索を切ると、二筒・五筒待ちのテンパイ（2026-11-13 ユーザーの指定）
    None, None, None,
]
SCENE = arg("--scene", "chi")      # 動きのテーマ: chi＝チーの方法 / pon＝ポンの方法（対面から）/ kan＝カンの方法（暗槓）
if SCENE == "kan":   # 暗槓: ツモって東が4枚そろった14枚。カンのあと嶺上牌を取り、六索を切る（2026-11-13）
    HANDS[0] = ["m2", "m3", "m4", "p5", "p6", "p7", "s2", "s3", "s4", "s6", "z1", "z1", "z1", "z1"]
CALL_SEAT = 3       # 鳴かれる人の席（チー＝上家の3）
if SCENE == "pon":   # ポン: 發の対子。対面（席2）が切った發をポンして八萬を切ると、六萬・九萬待ち（發の役つき）。牌姿は Notion の出演表（2026-11-13 ユーザーの指定）
    HANDS[0] = ["p2", "p3", "p4", "s4", "s5", "s6", "m3", "m3", "m7", "m8", "m8", "z6", "z6"]
    CALL_SEAT = 2
# 自分は南家・親は上家（2026-11-27 ユーザーの指定。全動画）。打つ順は 上家（東）→ 自分（南）→ 下家（西）→ 対面（北）。河の枚数はこの順に合わせる
RIVERS = ([["z3", "s1", "s9", "z3"], ["z4", "p9", "m1", "s9"], ["z1", "p1", "s2", "z6"], ["z7", "m9", "z5", "p8"]] if SCENE == "pon" else      # ポン: 対面が4枚目を切ったところ（全員4枚）。自分の河に九萬があると六萬・九萬待ちがフリテンなので西に（2026-11-28 ユーザーの指定）
          [["z7", "z2", "s1"], ["z4", "p9", "m2"], ["s9", "z6", "p1"], ["z1", "m9", "z3", "m6"]])   # 席3（上家）の最後の六萬をチーする。枚数は巡目に合わせる（自分が3枚なら、上家は4枚目を切ったところ・ほかは3枚）。字牌と端の牌から切る、ふつうの序盤の河に
if SCENE == "kan":   # 暗槓の自分の河の一索を九索に（2026-11-14 ユーザーの指定。嶺上牌も四筒に変えた）
    RIVERS[0] = ["z7", "z2", "s9"]
    if "--dora" not in sys.argv: DORA = "p8"      # ドラ表示牌は八筒（2026-11-18 ユーザーが Notion で指定）
    RIVERS[3][0] = "z4"      # 上家の河の東を北に（手牌に東が4枚あるので、東が5枚見えていた。2026-11-18 気づいて直した）
if SCENE == "yakuman": RIVERS = [[], [], [], []]      # 役満の作り方は配牌から始める（河は空・山は配牌の分だけ取った形）
# ---- 台本で動かす場面（2026-11-13）: 大明槓・加槓・リーチ・ツモあがり・ロンあがり・流局。牌姿と席は Notion の「3D動画の出演表」が正 ----
S2 = SCENE in ("daiminkan", "kakan", "riichi", "tsumo", "ron", "ryukyoku", "dahai", "furiten", "furiten2", "furiten3")      # furiten＝捨て牌・furiten2＝同巡内・furiten3＝リーチ後のフリテン（2026-11-24 ユーザーの指定で3本に）
FU = SCENE.startswith("furiten")
DRAWN = {"kan": "hk13", "kakan": "hk10", "riichi": "hk13"}      # ①の前に山からツモる牌（2026-11-25 ユーザーの指定「ツモったら、のセリフには山からツモる絵」）
WALLNEXT = {}; WALLHIDE = {}      # 場面の中でツモる山の牌（WALLHIDE＝ほかの人がツモって消える時刻）
WALL_SCHED = {"furiten": [2.7, "next"], "furiten2": [1.5, 2.9, 4.2, "next", 8.3], "furiten3": [1.5, 2.7, 3.4, "next", 7.3, 8.0, 8.7, "next2"],
              "riichi": ["next", 5.4, 6.0, 6.6, "next2"], "dahai": ["next", 5.75, 5.85, 5.95, "next2"], "ryukyoku": ["haitei"],
              "chi": [], "pon": [], "daiminkan": [], "ron": []}      # 自分がツモる順と、ほかの人がツモる時刻（もとの時刻）
CLIPS = ("chi", "pon", "daiminkan", "ron", "kan", "kakan", "riichi")      # ①の前に、他家が切る・自分がツモる絵がある動画（本題は最初から②の画角）
FU_OTHER = {}           # フリテン: 動画の中でほかの人が切る牌 (席, 河の何枚目か) → 名前（それまでは河に無い）
RIICHI_K = -1           # 自分の河で、横向き（リーチの宣言牌）にする牌が何枚目か
RINSHAN = "p4"          # 嶺上牌の絵（暗槓＝四筒。2026-11-14 ユーザーの指定で一索から変えた）
NEXT_CODE = "back"      # 次にツモる牌の絵（ツモあがりで使う）
NEXT2_CODE = "back"     # その次にツモる牌（同じ幢の下段。ツモと打牌の動画の2回目のツモ）
RIVER_DY, RIVER_PITCH, WANPAI_DY = 0.0, TL + .003, 0.0      # 河の位置・段の間隔・王牌の位置（流局は河が3段になるので詰める）
TSUMO14 = False         # 手牌の右端の1枚（ツモった牌）を少し離して置く
MELD0 = []              # はじめから晒してある牌（加槓のポン）
OPEN_HANDS = {}         # ほかの席の手牌の絵（流局で倒す人）
# 自分の河とドラ表示牌（2026-11-18 ユーザーが Notion「3D動画の字幕と牌姿」で指定。ほかの3人の河は auto_rivers が、これと合わせて同じ牌4枚までに作る）
OWN0 = {"daiminkan": ["m9", "z2", "z3", "p2", "s9"], "kakan": ["m9", "z2", "s1", "z6", "s1"], "riichi": ["z7", "z2", "z2", "z6", "p8", "p9"],
        "tsumo": ["z3", "z2", "z2", "p9", "p8", "z5", "s3", "z1", "s9"], "ron": ["z2", "z2", "m1", "m1", "p9", "s6", "s8", "m9", "z6"],
        "dahai": ["m9", "z2", "z2", "z6", "p8", "s8"]}
DORA2 = {"daiminkan": "s1", "kakan": "m1", "riichi": "s4", "tsumo": "m3", "furiten": "m7", "furiten2": "m7", "furiten3": "m7"}
if SCENE in DORA2 and "--dora" not in sys.argv: DORA = DORA2[SCENE]
def auto_rivers(ns, used, ban=(), last=None):
    """ふつうの河を作る: 字牌・端の牌から先に切り、同じ牌は全体で4枚まで。used＝見えている牌（手牌など）・ban＝河に出さない牌（待ち・鳴く牌）。
    OWN0 にある場面は、自分の河をそれに置きかえる（ほかの河はそれも数に入れて作る）"""
    used = list(used) + OWN0.get(SCENE, [])
    cnt = {}
    for c in used: cnt[c] = cnt.get(c, 0) + 1
    for c in (last or {}).values(): cnt[c] = cnt.get(c, 0) + 1
    early = ["z1", "z2", "z3", "z4", "z5", "z6", "z7", "m1", "m9", "p1", "p9", "s1", "s9"]
    mid = [f"{s_}{n_}" for n_ in (2, 8, 3, 7, 4, 6, 5) for s_ in "mps"]
    seed = [20261113]
    def rnd(n_):
        seed[0] = (seed[0] * 1103515245 + 12345) % (2 ** 31); return (seed[0] >> 8) % n_
    out = []
    for i, n in enumerate(ns):
        rv = []
        for k in range(n):
            pool = early if k < n * .4 else (early + mid if k < n * .65 else mid)
            for _ in range(400):
                c = pool[rnd(len(pool))]
                if c in ban or cnt.get(c, 0) >= 4: continue
                cnt[c] = cnt.get(c, 0) + 1; rv.append(c); break
        out.append(rv)
    for seat, c in (last or {}).items(): out[seat][-1] = c
    if SCENE in OWN0: out[0] = list(OWN0[SCENE])
    return out
if S2:
    CALL_SEAT = -1
    if SCENE == "daiminkan":    # 大明槓: 白の暗刻。下家（席1）が切った白をカン → 嶺上牌は發 → 發を切る
        HANDS[0] = ["m3", "m4", "m5", "p6", "p7", "p8", "s2", "s2", "s5", "s7", "z5", "z5", "z5"]
        CALL_SEAT = 1; RINSHAN = "z6"
        RIVERS = auto_rivers([5, 5, 4, 5], HANDS[0] + [DORA, "p2", "z6"], ban=("z5", "z6"), last={1: "z5"})      # 下家が5枚目を切ったところ（上家・自分も5枚・対面は4枚）
    elif SCENE == "kakan":      # 加槓: 中をポン済み（上家から）。4枚目の中をツモって加える → 嶺上牌は北 → 北を切る
        HANDS[0] = ["m2", "m3", "m4", "p4", "p5", "p6", "s6", "s7", "s9", "s9", "z7"]
        TSUMO14 = True; MELD0 = ["z7", "z7", "z7"]; RINSHAN = "z4"
        RIVERS = auto_rivers([5, 5, 5, 5], HANDS[0] + MELD0 + [DORA, "p2", "z4"], ban=("z7", "s5", "s8", "z4"))
    elif SCENE == "riichi":     # リーチ: 八索をツモってテンパイ。西を横向きに切る → 千点棒。三筒・六筒待ち
        HANDS[0] = ["m1", "m2", "m3", "p4", "p5", "s3", "s4", "s5", "s6", "s7", "m9", "m9", "z3", "s8"]
        TSUMO14 = True; NEXT2_CODE = "p6"      # ④でツモるアガリ牌（2026-11-25）
        FU_OTHER = {(1, 6): "o1", (2, 6): "o2", (3, 7): "o3"}      # ④で、ほかの3人が切る牌（それまでは河に無い）。はじめは 上家7・自分6・下家6・対面6
        RIVERS = auto_rivers([6, 7, 7, 8], HANDS[0] + [DORA, "m6"], ban=("p3", "p6"))
        RIVERS = [[{"s4": "p9", "s8": "p8"}.get(c, c) for c in rv] for rv in RIVERS]      # 河の四索→九筒・八索→八筒（2026-11-14 ユーザーの指定）
    elif SCENE == "tsumo":      # ツモあがり: 六萬・八萬の嵌張。七萬をツモる＝メンゼンツモ・タンヤオ・ドラ1（ドラ表示牌は三萬）、子の3翻30符で1000・2000（2026-11-16 ユーザーの指定・2026-11-18 ドラ1に）
        HANDS[0] = ["m2", "m3", "m4", "p3", "p4", "p5", "s6", "s7", "s8", "m6", "m8", "s2", "s2"]
        NEXT_CODE = "m7"
        if "--taken" not in sys.argv: TAKEN = .9
        RIVERS = auto_rivers([9, 9, 9, 10], HANDS[0] + [DORA, "m7"], ban=("m7",))      # 自分の番（上家は1枚多い）
    elif SCENE == "ron":        # ロンあがり: 六筒・七筒の両面。下家（席1）が切った赤五筒でロン（2026-11-14 ユーザーの指定で八筒から。役はタンヤオ・ピンフ・赤1＝子の3翻30符3900点）
        HANDS[0] = ["m6", "m7", "m8", "p2", "p3", "p4", "s5", "s5", "s6", "s7", "s8", "p6", "p7"]
        CALL_SEAT = 1
        if "--taken" not in sys.argv: TAKEN = .75
        RIVERS = auto_rivers([9, 9, 8, 9], HANDS[0] + [DORA], ban=("p5", "p8", "p5r"), last={1: "p5r"})      # 下家が切ったところ（対面だけ1枚少ない）
    elif SCENE == "dahai":      # ツモと打牌（2026-11-16）: 四索をツモって白を切る → 四索を三索のとなりに入れる → 西をツモ切り。河は6枚あって、切った牌は2段目へ
        HANDS[0] = ["m1", "m2", "m3", "p4", "p5", "p6", "s2", "s3", "s7", "s8", "z1", "z1", "z5"]
        NEXT_CODE = "s4"; NEXT2_CODE = "z3"
        if "--taken" not in sys.argv: TAKEN = .3
        RIVERS = auto_rivers([6, 7, 7, 8], HANDS[0] + [DORA, "s4", "z3"], ban=("z5", "z3"))      # はじめ 上家6→前置きで7枚目を切る・自分6・下家6・対面6。⑤の前に3人が1枚ずつ切る
        FU_OTHER = {(1, 6): "o1", (2, 6): "o2", (3, 7): "o3"}
    elif FU:      # フリテンの3本。手・河は X の1枚の表（tools/x_sheets/furiten.py）と同じ形（2026-11-24 ユーザーの指定）。一索・四索・七索待ちで、四索・七索ならタンヤオ
        HANDS[0] = ["m2", "m3", "m4", "m8", "m8", "p5", "p6", "p7", "s2", "s3", "s4", "s5", "s6"]
        if SCENE == "furiten":      # 捨て牌: 自分の河に一索 → 上家の四索はロンできない → 次の自分の番に四索をツモってツモアガリ（上家にしたのは、すぐ次が自分の番だから）
            NEXT_CODE = "s4"; CALL_SEAT = 3
            RIVERS = [["z1", "m9", "s1", "p1", "z5", "m1"], ["z4", "p9", "m1", "z3", "m9", "p2"], ["m1", "z6", "p9", "s9", "p2", "s8"], ["z4", "s9", "z3", "m9", "p3", "z7", "s4"]]      # 上家が7枚目を切ったところ（自分・下家・対面は6枚）
        elif SCENE == "furiten2":   # 同巡内: 二三四萬をチー（上家から）。下家の一索は役が無く見逃し → 対面の四索もロンできない → 上家・自分が切る → 下家の七索はロンできる
            HANDS[0] = HANDS[0][3:]; MELD0 = ["m2", "m3", "m4"]; NEXT_CODE = "z2"
            RIVERS = [["z1", "m9", "p1", "z5", "m1", "p9"], ["z4", "p9", "m1", "z3", "m9", "s1", "s7"], ["m1", "z6", "p9", "s9", "p2", "s4"], ["z4", "s9", "z3", "m9", "p3", "z7"]]      # 上家は二萬をチーされた分1枚少ない
            FU_OTHER = {(1, 5): "o1", (2, 5): "o2", (3, 5): "o3", (1, 6): "o4"}
        else:                       # リーチ後: 5枚目でリーチ → 下家の一索を見逃し → 対面・上家・自分が切る → 下家・対面が切る → 上家の四索はロンできない → 七索をツモってツモアガリ
            NEXT_CODE = "p9"; NEXT2_CODE = "s7"; RIICHI_K = 4
            RIVERS = [["z1", "m9", "p1", "z5", "m1"], ["z4", "p9", "m1", "z3", "s1", "m9"], ["m1", "z6", "p9", "s9", "p2", "s8"], ["z4", "s9", "z3", "m9", "p3", "z7", "s4"]]
            FU_OTHER = {(1, 4): "o1", (2, 4): "o2", (3, 5): "o3", (1, 5): "o4", (2, 5): "o5", (3, 6): "o6"}
    elif SCENE == "ryukyoku":   # 流局: 自分は南家・親は上家（2026-11-25 ユーザーの指定。最後の海底牌は南家がツモって、河底牌も南家が切る）。上家（親）と自家（六索・七索の両面）がテンパイ、下家と対面がノーテン
        HANDS[0] = ["m3", "m4", "m5", "p5", "p6", "p7", "s2", "s3", "s4", "s6", "s7", "z7", "z7"]
        OPEN_HANDS = {3: ["m1", "m2", "m3", "m7", "m8", "m9", "p1", "p2", "p3", "s9", "s9", "z1", "z1"]}
        if "--taken" not in sys.argv: TAKEN = 1.0
        RIVER_DY, RIVER_PITCH, WANPAI_DY = .012, TL + .0005, -.008
        HAITEI = "p9"      # 海底牌（ツモってそのまま切る＝河底牌）
        # 山の70枚は 東→南→西→北 の順にツモる: 東18・南18・西17・北17。南（自分）の18枚目が海底牌（前置きでツモって切る）
        RIVERS = auto_rivers([17, 17, 17, 18], HANDS[0] + OPEN_HANDS[3] + [DORA, HAITEI], ban=("s5", "s8", "s9", "z1"))
CALL_K = len(RIVERS[CALL_SEAT]) - 1     # 鳴く牌が上家の河の何枚目か（0始まり）

FU2_FULL = (lambda _c: (Vector(_c[0:3]), Vector(_c[3:6]), _c[6]))([float(x) for x in os.environ.get("FU2_FULL", ".12,-.72,1.50,.07,-.26,.77,28").split(",")])
FU2_TB = (lambda _c: (Vector(_c[0:3]), Vector(_c[3:6]), _c[6]))([float(x) for x in os.environ.get("FU2_TB", ".12,-.72,1.50,.07,-.26,.77,28").split(",")])
FU2_MELDV = (lambda _c: (Vector(_c[0:3]), Vector(_c[3:6]), _c[6]))([float(x) for x in os.environ.get("FU2_MELDV", ".10,-.36,.77,-.48,-.28,.46,30").split(",")])
FU2_TOP = (lambda _c: (Vector(_c[0:3]), Vector(_c[3:6]), _c[6]))([float(x) for x in os.environ.get("FU2_TOP", ".06,-.30,.77,0,-.12,.62,30").split(",")])
WALL = {}
def wall_x(k):
    """手前の山の k 幢目の x（王牌は割れ目の分だけ右）"""
    return WALL["x0"] + k * WALL["WP"] + (.007 if k > WALL["BRK"] else 0)

def build_tiles():
    Z = TOP + .0005
    roots = [seat_root(i) for i in range(4)]
    named = {}
    # 山。開門（山を割る所）は手前の席の山の右寄り。その右の7幢が王牌（2026-11-13）:
    #   王牌は時計回りに数えて5幢目の上段がドラ表示牌、6・7幢目（割れ目のとなりの2幢）が嶺上牌。手前の山では、時計回り＝右から左
    #   配牌とツモは割れ目の左から時計回り（手前→左→奥→右の山の順・どの山も右から左）に取るので、その分の幢は置かない（TAKEN＝取った割合）
    n = int((2 * (abs(WY) - TL / 2 - .012)) / (TW + .0008))      # 山の長さは、となりの席の山と角で重ならない数にする（牌の大きさから計算）
    x0 = -(n - 1) / 2 * (TW + .0008); WP = TW + .0008
    BRK = n - 8                                                   # 手前の山の、割れ目の左の幢（右の7幢が王牌）
    order = [(0, k) for k in range(BRK, -1, -1)] + [(s_, k) for s_ in (3, 2, 1) for k in range(n - 1, -1, -1)]
    # 山の残りは、河の枚数から計算する（2026-11-26 ユーザーの指摘「河の枚数と山の枚数・位置が合っていない」・全動画）。
    # 配牌52枚＋ツモった数（＝捨てた数＋鳴いた牌＋手に持っているツモ牌）を、割れ目の左から時計回りに、1幢ずつ上段 → 下段の順に取る
    tiles = [(s_, k_, lv_) for (s_, k_) in order for lv_ in (1, 0)]
    later = len(FU_OTHER) + (1 if SCENE == "furiten" else 0)      # 場面の中で切る牌（河にはあるが、まだツモっていない）
    T = min(len(tiles) - 1, 52 + sum(len(r_) for r_ in RIVERS) - later)      # 鳴いた牌（河から消えた1枚）と、鳴いたあとツモらずに切った1枚で、数は同じ
    gone = set(tiles[:T]); WALLNEXT.clear()
    for j_, it_ in enumerate(WALL_SCHED.get(SCENE, ["next"])):      # この場面の中でツモる牌（next・next2＝自分。数字＝ほかの人がその時刻にツモる）
        if T + j_ < len(tiles): WALLNEXT[tiles[T + j_]] = it_
    WALL.update(n=n, x0=x0, WP=WP, BRK=BRK, T=T)
    if "--wallinfo" in sys.argv: print("WALLINFO", SCENE, "T", T, "next", tiles[T] if T < len(tiles) else None, "rivers", [len(r_) for r_ in RIVERS], flush=True); sys.exit(0)
    for i, r in enumerate(roots):
        for k in range(n):
            x = x0 + k * WP + (.007 if (i == 0 and k > BRK) else 0)     # 王牌は割れ目の分だけ右へ
            for lv in range(2):
                if (i, k, lv) in gone: continue
                wn = WALLNEXT.get((i, k, lv))
                if wn == "haitei": named["haitei"] = tile(HAITEI, (x, WY, Z + lv * TT), r, "down"); continue
                if i == 0 and k == BRK + 3 and lv == 1:                  # ドラ表示牌（表を向ける）
                    named["dora"] = tile(DORA, (x, WY + WANPAI_DY, Z + TT), r, "lie"); continue
                code = {(BRK + 1, 1): RINSHAN, (BRK + 4, 1): "p2"}.get((k, lv), "back") if i == 0 else "back"
                if SCENE == "riichi" and i == 0 and k == BRK + 3 and lv == 0: code = "m6"      # 裏ドラ表示牌（ドラ表示牌の下）
                if wn == "next": code = NEXT_CODE      # 伏せた牌でも、取る牌は絵を持たせる
                if wn == "next2": code = NEXT2_CODE
                t = tile(code, (x, WY + (WANPAI_DY if (i == 0 and k > BRK) else 0), Z + lv * TT), r, "down")
                if wn in ("next", "next2"): named[wn] = t
                elif isinstance(wn, float): named[f"wd{k}_{i}_{lv}"] = t; WALLHIDE[f"wd{k}_{i}_{lv}"] = wn
                if i == 0 and k in (BRK + 1, BRK + 2): named[f"rinshan{k - BRK}{lv}"] = t
                if i == 0 and k == BRK + 4 and lv == 1: named["kandora"] = t       # カンドラ表示牌になる牌（ドラ表示牌の左となり・上段）
                if i == 0 and k > BRK: named[f"wp{k}_{lv}"] = t      # 王牌（流局で囲む）
                if i == 0 and k == BRK + 3 and lv == 0: named["ura"] = t
        # 河（6枚で折り返す）
        rv = RIVERS[i]
        for k, c in enumerate(rv):
            gx = RX0 + (k % 6) * RP; gy = RY + RIVER_DY - (k // 6) * RIVER_PITCH
            last = (i == CALL_SEAT and k == len(rv) - 1)
            if last and STEP >= 3: continue
            if i == 0 and RIICHI_K >= 0 and k == RIICHI_K: t = tile(c, (gx + (TL - TW) / 2, gy - TL / 2 + TW / 2, Z), r, "lie", rz=math.pi / 2); named["rk"] = t      # リーチの宣言牌（横向き）
            else: t = tile(c, (gx, gy, Z), r, "lie")
            if last: named["called"] = t
            if i in (0, 3): named[f"riv{i}_{k}"] = t      # 自分の河・上家の河（「1・2・3…」と数える表示に使う。2026-11-25）
            if (i, k) in FU_OTHER: named[FU_OTHER[(i, k)]] = t
            if SCENE == "furiten" and i == 0 and c == "s1": named["fu7"] = t      # フリテン: 自分で切った待ちの牌（持ち上げて見せる）
        # 手牌
        if i == 0:
            hand = list(HANDS[0])
            use = ["m4", "m5"]
            if STEP >= 2: hand = [c for c in hand if c not in use]
            if STEP >= 5: hand.remove("s3")
            x0 = -(len(hand) - 1) / 2 * HP - .03
            for k, c in enumerate(hand):
                named["hand_" + c] = named[f"hk{k}"] = tile(c, (x0 + k * HP + (.014 if (TSUMO14 and k == len(hand) - 1) else 0), HY, Z), r, "stand")
            if MELD0:    # はじめから晒してあるポン（横向きは左＝上家から）
                mr = MR - TW / 2
                named["meld1"] = tile(MELD0[1], (mr - TW - .001, MY, Z), r, "lie"); named["meld2"] = tile(MELD0[2], (mr, MY, Z), r, "lie")
                named["meld0"] = tile(MELD0[0], (mr - TW * 1.5 - .001 - TL / 2 - .001, MY - (TL - TW) / 2, Z), r, "lie", rz=-math.pi / 2)
            mx, my = MR - TW / 2, MY
            if STEP >= 2:   # 晒した2枚（寝かせる）
                tile("m4", (mx - TW - .001, my, Z), r, "lie"); tile("m5", (mx, my, Z), r, "lie")
            if STEP >= 3:   # 取ってきた牌は横向きで左に（上が左＝上家の方）
                tile("m6", (mx - TW * 1.5 - .001 - TL / 2 - .001, my - (TL - TW) / 2, Z), r, "lie", rz=math.pi / 2)
            if STEP >= 5:
                tile("s3", (RX0 + 3 * RP, RY, Z), r, "lie")
        else:
            x0 = -6 * HP
            for k in range(13):
                named[f"h{i}k{k}"] = tile(OPEN_HANDS[i][k] if i in OPEN_HANDS else "back", (x0 + k * HP, HY, Z), r, "stand")   # 表は本人の側（-Y）。ほかの席からは背が見える
    return named

# ---------------- 選手（デフォルメ。顔は共通の作り・髪と体格と配色だけ変える）----------------
SKIN = "#F1CDB3"
PLAYERS = [   # 席0〜3。uniform=(柄, [色…4色まで])・hair=(形, 色)・build=体の幅・fem=線の細さ
    dict(uniform=("zigzag", ["#101820", "#39A9DB", "#E94B8A", "#101820"]), collar="#101820", hair=("short_messy", "#8A6238"), build=1.0, height=1.0),
    dict(uniform=("lines", ["#2B2422", "#C9A24B"]), collar="#C9A24B", hair=("mush", "#2E2019"), build=1.18, height=.97),
    dict(uniform=("camo", ["#2F6B3A", "#6FA05A", "#F2F2EE", "#E9C63A"]), collar="#1D2F5C", hair=("wavy", "#15130F"), build=1.06, height=1.02, eyes="tare"),
    dict(uniform=("lines", ["#17181B", "#C22B2B"]), collar="#C22B2B", hair=("bob", "#E9C46A"), build=.86, height=.95, eyes="cute"),      # 赤いユニフォーム＝金髪のボブの女性（2026-11-12 ユーザーの指摘。前は髪が白っぽく、女性に見えなかった）
]
SHEET = arg("--sheet", "")    # 1人の見本（前・横・後ろ）を書き出す。名簿の id を渡す
BUST = "--bust" in sys.argv      # --sheet と一緒に: 正面の上半身だけを透明な地で書き出す（投稿の1枚で名前の横に置く顔。2026-12-11 ユーザーの判断）
ROSTER = arg("--roster", "")  # 名簿（チーム＝ユニフォーム・人＝髪や眼鏡）。実名が入るので素材リポジトリ（非公開）に置く: まじゃすこ素材/3d/roster.json
SEATS = arg("--seats", "")    # 座らせる4人の id（席0=手前・1=右・2=奥・3=左）。例: --seats p01,p05,p10,p23。チームを変えるときは p20:t03（id:チームのid）
SEASON = arg("--season", "")  # シーズンのユニフォームを着せる（例: --season 2019-20）。表は名簿と同じフォルダの uniforms_by_season.json。無い・2026-27 なら名簿のユニフォーム（2026-12-21）
_SEASONS = {}
def season_uniform(roster_path, season, team_name):
    """シーズンのユニフォーム（uniform・collar・sleeve・belly）。表に無ければ None"""
    if not season: return None
    if not _SEASONS:
        fp = os.path.join(os.path.dirname(os.path.abspath(roster_path)), "uniforms_by_season.json")
        _SEASONS.update(json.load(open(fp, encoding="utf-8")) if os.path.exists(fp) else {"_none": {}})
    return _SEASONS.get(season, {}).get(team_name)
def person(roster, pid):
    """名簿の1人 → 選手の形。チームのユニフォームに、人ごとの髪・目・眼鏡・肌・体格を重ねる。書いていない所は性別の標準。
    pid は "p20" か "p20:t03"（そのチームのユニフォームで。移籍した人の前のチームなど）。--season があれば、そのシーズンのユニフォーム"""
    pid, _, tid = (pid or "").partition(":")
    pp = roster["people"][pid]; tm = dict(roster["teams"][tid or pp["team"]])
    su = season_uniform(ROSTER, SEASON, tm["name"])
    if SEASON and SEASON != "2026-27" and su is None: print(f"WARN: {SEASON} の {tm['name']} のユニフォームが表に無い（名簿のユニフォームで描く）", flush=True)
    if su:
        for k_ in ("sleeve", "belly"): tm.pop(k_, None)
        tm.update({k_: v_ for k_, v_ in su.items() if k_ in ("uniform", "collar", "sleeve", "belly")})
    fem = pp.get("gender") == "f"
    d = dict(uniform=(tm["uniform"][0], tm["uniform"][1]), collar=tm.get("collar", tm["uniform"][1][0]),
             hair=tuple(pp.get("hair") or (("bob", "#2A211D") if fem else ("short_messy", "#2A211D"))),
             build=pp.get("build") or (.86 if fem else 1.04), height=pp.get("height") or (.95 if fem else 1.0),
             eyes=pp.get("eyes") or "pachi", fem=fem)
    if tm.get("sleeve"): d["sleeve"] = tm["sleeve"]
    if tm.get("belly"): d["belly"] = tm["belly"]
    for k in ("skin", "glasses", "hair2", "beard", "acc", "brows", "strands", "nose", "mouth", "eye_color", "kira", "fringe", "eye_s", "eye_hl", "eye_dz", "hairline", "nape"):
        if pp.get(k): d[k] = pp[k]
    return d
if ROSTER:
    import json as _json
    _R = _json.load(open(ROSTER, encoding="utf-8"))
    if SEATS: PLAYERS = [person(_R, x) for x in SEATS.split(",")]
    if SHEET: PLAYERS = [person(_R, SHEET)]
CAST = arg("--cast", "")     # 座る4人を外のファイルで差しかえる（tools/b3d/casts/*.json。動画ごとに人を変える。2026-11-12 ユーザーの依頼）
if CAST:
    import json as _json
    PLAYERS = [dict(p, uniform=(p["uniform"][0], p["uniform"][1]), hair=(p["hair"][0], p["hair"][1])) for p in _json.load(open(CAST, encoding="utf-8"))["players"]]
    assert len(PLAYERS) == 4, "cast は4人ぶん"
def build_player(i, P):
    r = empty(f"player{i}"); r.rotation_euler = (0, 0, i * math.pi / 2)
    b = P["build"]; hgt = P["height"]
    um = pattern_mat(f"uni{i}", *P["uniform"])
    if P.get("belly"): add_band(um, P["belly"])      # おなかの帯（JETS の赤・ABEMAS の金 など）
    skin = mat(f"skin{i}", P.get("skin", SKIN), .6)
    y0 = -.80
    # 胴（少し前かがみ）
    if SHORT: b = 1 + (b - 1) * .6      # 小さい胴では、体格の差をひかえめに
    ut = um.copy() if SHORT else um      # 胴の柄は、縮めた胴に合わせて一緒に縮める（すその帯・斜めの線の位置が前と同じ見え方になる）
    torso = box(f"torso{i}", (.40 * b * TORSO_W, .25 * b * TORSO_D, TORSO_H * hgt), (0, y0, .93 + (.26 - TORSO_H / 2) * hgt), ut, bevel=.075 if SHORT else .09, parent=r)
    if SHORT:
        tsp = empty(f"torsotex{i}", torso); tsp.scale = (TORSO_W, TORSO_D, TORSO_H / .52)
        for nd_ in ut.node_tree.nodes:
            if nd_.type == "TEX_COORD": nd_.object = tsp
    if SHORT:      # 肩を少しせまく・すそを少し広く（ベルの形）。柄は、すそからの高さが前と同じになるようにずらさない
        for v in torso.data.vertices: k_ = .5 - v.co.z / (TORSO_H * hgt); v.co.x *= .93 + .15 * k_; v.co.y *= .95 + .13 * k_
    torso.rotation_euler = (math.radians(-10), 0, 0)
    # ユニフォームの形（全チーム共通・2026-11-13 ユーザーの指定）: 襟付きのポロシャツ＋前立てとボタン＋半袖（ひじと前腕は肌）。首の前の横棒はやめた
    cm_ = mat(f"collar{i}", P["collar"], .6)
    T_, F_ = TORSO_H / 2 * hgt, .125 * b * TORSO_D * (.985 if SHORT else 1)                       # 胴の上の面・前の面（胴の中の座標）
    for sx in (-1, 1):                                  # 襟（左右の三角の折り返し。胸の上にねかせる）
        f = box(f"cflap{i}{sx}", (.085, .014, .075), (sx * .05, F_ - .012, T_ - .05), cm_, bevel=.008, parent=torso)
        f.rotation_euler = (math.radians(-22), math.radians(sx * 32), math.radians(-sx * 8))
    bpy.ops.mesh.primitive_torus_add(major_radius=(.078 if SHORT else .095), minor_radius=(.017 if SHORT else .02), location=(0, -.005, T_ - .008), major_segments=40, minor_segments=10)
    o = bpy.context.object; o.name = f"cband{i}"; o.data.materials.append(cm_); o.parent = torso; o.scale = (1.05 * b, .95 * b * (.92 if SHORT else 1), 1)       # 首のまわりの襟の帯
    for poly in o.data.polygons: poly.use_smooth = True
    box(f"placket{i}", (.032, .008, .11), (0, F_ - .002, T_ - .125), cm_, bevel=.003, parent=torso)                  # 前立て
    for k in range(3): sphere(f"btn{i}{k}", .0065, (0, F_ + .004, T_ - .085 - k * .035), mat("button", "#F4F4F2", .35), (1, .5, 1), torso)
    collar = empty(f"collar{i}", r)                     # 向きをそろえるための目印（形は胴に付けた）
    collar.rotation_euler = (math.radians(-25), 0, 0)
    # 頭（首は作らない。大きめの頭を胴にじかにのせる＝2026-11-11 ユーザーの判断。首があると、ずれたときに変に見える）
    HS = 1.5
    hd = empty(f"headroot{i}", r); hd.location = (0, y0 + .07, .93 + .26 * hgt + .115 * 1.08 * HS * .86); hd.scale = (HS, HS, HS)
    hd.rotation_euler = (math.radians(8), 0, 0)   # 少しうつむく
    hy = 0; hz = 0
    head = sphere(f"head{i}", .115, (0, hy, hz), skin, (1, 1, 1.08), hd)
    # 目（2026-11-13 3回目の作り直し。ユーザーの指摘「凝りすぎ。シンプルに。黒と白だけ。種類は10ぐらい」）:
    #   しっかりした黒のふち＋白目＋大きな黒目（濃い灰の輪＋黒の中）＋白い光2つ＋太い上まぶたの線。形で傾き・半目・まつ毛を変える。色は黒・灰・白のみ（2026-11-13 ユーザーの指摘「黒目の要素が多いのが特徴」「目の縁もしっかり」）
    #   pachi＝まる（標準）／tare＝タレ目／tsuri＝つり目／jito＝半目／hoso＝細い目／nikkori＝にっこり／ten＝点／matsuge＝まつ毛／sanpaku＝三白眼／kuro＝黒目だけ
    OLD = {"normal": "pachi", "cute": "matsuge", "kirenaga": "hoso", "maru": "pachi", "ito": "nikkori", "fuse": "jito", "small": "pachi", "otome": "matsuge",
           "uru": "pachi", "nemu": "jito", "tare_matsuge": "matsuge", "kiri": "tsuri"}      # 前の名前（古い名簿・cast）
    ek = P.get("eyes", "pachi"); ek = OLD.get(ek, ek)
    em = mat("eye", "#1E1A18", .35); wm = mat("eyehl", "#FFFFFF", .2); white = mat("eyewhite", "#FFFFFF", .35)
    EX, EZ = .05, -.02 + P.get("eye_dz", 0.0)      # 目の高さ（2026-11-13 下げた: パーツが上に集まり、口から下が広くて二重あごに見えた）
    def surf(x, z, d=.0): return hy + math.sqrt(max(1e-6, .115 ** 2 - x * x - (z / 1.08) ** 2)) + d
    # 目は、顔の丸い面にそのまま描く（2026-11-13 ユーザーの依頼「凹凸を持たせず、顔の球面に平面的に描かれた感じに。横から見ると目が顔から離れて見える」）。
    #   どの部品も、顔の面に沿って曲げた薄い面。重ねる順（layer）は、面からごくわずか（0.4mm）ずつ浮かせて決める。前は平たい丸い粒を重ねていて、横から見ると飛び出していた
    EPS = .0004
    def patch(name, verts, faces, m):
        me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); me.materials.append(m)
        for poly in me.polygons: poly.use_smooth = True
        o = bpy.data.objects.new(name, me); add(o); o.parent = hd; return o
    def eline(name, pts, w=.0026):
        """顔の面に沿った線（幅 2w の帯）。両端は丸くすぼめる"""
        V = []; n = len(pts)
        for k, (x, z) in enumerate(pts):
            xa, za = pts[max(0, k - 1)]; xb, zb = pts[min(n - 1, k + 1)]
            tx, tz = xb - xa, zb - za; L = math.hypot(tx, tz) or 1.0; nx, nz = -tz / L, tx / L
            ww = w * (.55 if k in (0, n - 1) else 1.0)
            for sg in (1, -1):
                px_, pz_ = x + nx * ww * sg, z + nz * ww * sg
                V.append((px_, surf(px_, pz_, 6 * EPS), hz + pz_))
        return patch(name, V, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n - 1)], em)
    def decal(name, cx, cz, rx, rz, m, layer, tilt=0, cut=None, base=None):
        """顔の面に描く楕円。layer が大きいほど手前。cut＝この高さより上を切り落とす（半目）"""
        NA, NR = 40, 5; th = math.radians(tilt); V = []
        def put(u, v):
            if cut is not None: v = min(v, cut - cz)
            x = cx + u * math.cos(th) + v * math.sin(th); z = cz - u * math.sin(th) + v * math.cos(th)
            V.append((x, surf(x, z, (layer + 1) * EPS), hz + z))
        put(0, 0)
        for r_ in range(1, NR + 1):
            for a_ in range(NA):
                an = math.tau * a_ / NA; put(rx * r_ / NR * math.cos(an), rz * r_ / NR * math.sin(an))
        F = [(0, 1 + a_, 1 + (a_ + 1) % NA) for a_ in range(NA)]
        for r_ in range(NR - 1):
            b0 = 1 + r_ * NA; b1 = b0 + NA
            F += [(b0 + a_, b1 + a_, b1 + (a_ + 1) % NA, b0 + (a_ + 1) % NA) for a_ in range(NA)]
        return patch(name, V, F, m)
    #       白目（横, 縦）・傾き（＋で目じりが下がる）・黒目の大きさ（白目の縦に対して）・黒目の上下・半目（上を切る割合）・上まぶたの線・まつ毛
    SPEC = {"pachi": ((.019, .023), 0, .66, 0, 0, False, 0), "tare": ((.025, .016), 20, .8, -.12, 0, True, 0), "tsuri": ((.02, .02), -14, .7, 0, 0, True, 0),
            "jito": ((.02, .021), 0, .66, -.2, .4, True, 0), "hoso": ((.022, .011), 0, .9, 0, 0, True, 0), "matsuge": ((.019, .023), 0, .66, 0, 0, True, 2),
            "sanpaku": ((.02, .019), 0, .42, .4, 0, False, 0)}
    gm_ = mat("eyegray", "#4B4744", .35)      # 黒目の外がわの輪（濃い灰）。黒と白の明るさだけで黒目を3段に見せる
    for sx in (-1, 1):
        cx = sx * EX
        if ek == "nikkori":      # 上に弧を描く太めの線（にっこり）
            eline(f"nik{i}{sx}", [(cx + u * .017, EZ - .003 + .01 * (1 - u * u)) for u in [k / 8 * 2 - 1 for k in range(9)]], .0036); continue
        if ek == "ten":          # 点の目
            decal(f"eye{i}{sx}", cx, EZ, .0075, .0085, em, 1); continue
        if ek == "kuro":         # 黒目だけ（たて長の黒い楕円＋白い光）
            decal(f"eye{i}{sx}", cx, EZ, .0135, .019, em, 1); decal(f"hl{i}{sx}", cx + sx * .004, EZ + .007, .0042, .0042, wm, 3, base=(cx, EZ)); continue
        (rx, rz), tilt, ps, pdy, hide, lid, lash = SPEC[ek]
        es_ = P.get("eye_s", .85); rx *= es_; rz *= es_      # 目の大きさ（名簿の eye_s）。標準は .85（2026-11-13 ユーザーの判断・案E「目力が強すぎて少し怖い」。男女とも）
        hlk = P.get("eye_hl", .55)                             # 黒目の中の白い点の大きさ（名簿の eye_hl。0＝無し）。標準は .55（同じく案E）
        lash = 3 if P.get("fem") else 0      # まつ毛は女性だけ・3本（2026-11-13）（2026-11-13 ユーザーの指定「男キャラにはまつ毛をつけない」）
        ps = min(.86, ps * 1.2)          # 黒目を大きく（白目の大部分を黒目に）
        tl = sx * tilt; cut = EZ + rz * (1 - 2 * hide) if hide else None
        decal(f"eyeo{i}{sx}", cx, EZ, rx + .004, rz + .004, em, 0, tl, cut)            # しっかりした黒のふち（2026-11-13 ユーザーの指定）
        decal(f"eyew{i}{sx}", cx, EZ, rx, rz, white, 1, tl, cut)                         # 白目
        pr = rz * ps; pz = EZ + rz * pdy; prx = min(pr * .8, rx * .86)
        decal(f"iris{i}{sx}", cx, pz, prx, pr, gm_, 2, 0, cut, base=(cx, EZ))           # 黒目（外の輪＝濃い灰）
        decal(f"pupil{i}{sx}", cx, pz - pr * .06, prx * .62, pr * .62, em, 3, 0, cut, base=(cx, EZ))   # 黒目の中（黒）
        hz2 = pz + pr * .4 if cut is None else min(pz + pr * .4, cut - .004)
        if hlk > 0: decal(f"hl{i}{sx}", cx + sx * prx * .38, hz2, pr * .3 * hlk, pr * .3 * hlk, wm, 4, base=(cx, EZ))           # 白い光（上の外がわ・1つだけ）
        # 黒目の中の白い光は1つだけ（2026-11-13 ユーザーの指定「キラキラさせすぎ。3個もいらない。1個でいい」）。名簿の kira は読まない
        # 上まぶたの線（どの形にも太く。白目の上のふちに沿い、目じりで少しはねる）
        t_ = math.radians(tl); pts = []
        for k in range(1, 11):
            u = k / 10 * 2 - 1; ux = u * sx
            zz = rz * math.sqrt(max(0, 1 - u * u)) * .98 + .0012 if cut is None else min(rz * math.sqrt(max(0, 1 - u * u)), cut - EZ) + .0012
            x0 = ux * (rx + .002); pts.append((cx + x0 * math.cos(t_) + zz * math.sin(t_), EZ - x0 * math.sin(t_) + zz * math.cos(t_)))
        ex_, ez_ = pts[-1]; pts.append((ex_ + sx * .004, ez_ + .0018))
        eline(f"lid{i}{sx}", pts, .0052)      # 面に描くと細く見えるので、太めに
        for k in range(lash):    # まつ毛（目じりに外へはねる短い線）
            bx, bz = pts[-2 - k * 2]; eline(f"lash{i}{sx}{k}", [(bx, bz), (bx + sx * .0085, bz + .0072)], .0031)      # 3本とも同じ長さ（2026-11-13 ユーザーの指定）
    # まゆは描かない（2026-11-13 ユーザーの判断「どうぶつの森は眉毛がないので、いらない」）。名簿の brows は読まない
    if P.get("glasses"):   # めがね: "色" か [色, 形]。形 round＝丸い細ぶち／rect＝四角い細ぶち／thick＝太い四角
        g = P["glasses"]; gc, gs = (g, "round") if isinstance(g, str) else (g[0], g[1])      # 形 round＝丸い細ぶち／round_thick＝丸い太ぶち／rect＝四角い細ぶち／thick＝太い四角
        gm = mat(f"glass{i}", gc, .3, metal=.3)
        if gs == "rounded":      # rounded＝thick の形のまま、角だけ丸い（2026-12-22 ユーザーの指定「松ヶ瀬」）
            for sx in (-1, 1):
                cu = bpy.data.curves.new(f"gr{i}{sx}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0050; cu.bevel_resolution = 3; sp = cu.splines.new("POLY"); sp.use_cyclic_u = True; sp.points.add(47)
                for k in range(48): t_ = math.tau * k / 48; c_, s_ = math.cos(t_), math.sin(t_); q_ = 1 / (abs(c_) ** 4.5 + abs(s_) ** 4.5) ** (1 / 4.5); sp.points[k].co = (sx * .05 + .0285 * q_ * c_, hy + .109, hz - .018 + .0205 * q_ * s_, 1)
                o = bpy.data.objects.new(f"gr{i}{sx}", cu); add(o); o.parent = hd; cu.materials.append(gm)
        for sx in () if gs == "rounded" else (-1, 1):
            bpy.ops.mesh.primitive_torus_add(major_radius={"thick": .025}.get(gs, .027), minor_radius={"thick": .0052, "round_thin": .0020, "rect_thin": .0020, "round_thick": .0055, "rect": .0036, "rimless": .0012}.get(gs, .0032), location=(sx * .05, hy + .109, hz - .018), rotation=(math.radians(90), 0, 0),
                                             major_segments=4 if gs in ("rect", "rect_thin", "thick") else 48, minor_segments=8)
            o = bpy.context.object; o.data.materials.append(gm); o.parent = hd
            if gs in ("rect", "rect_thin", "thick"):      # 4角の輪をまず形の中で45度回して四角にし、それから横長にのばす（先にのばすと菱形にゆがんだ）
                o.data.transform(Matrix.Rotation(math.radians(45), 4, "Z")); o.scale = (1.58, 1.1, 1)      # 回すと辺が r/√2 になるので、その分だけ大きく
            if gs == "oval": o.scale = (1.2, .8, 1)
            if gs == "rimless": o.scale = (1.15, .78, 1)      # ふちなし: ごく細い輪＋うすいレンズ
            if gs == "browline": box(f"brow_g{i}{sx}", (.056, .008, .01), (sx * .05, hy + .115, hz + .002), gm, bevel=.003, parent=hd)
            for poly in o.data.polygons: poly.use_smooth = True
        box(f"bridge{i}", (.03, .005, .005), (0, hy + .113, hz - .016), gm, parent=hd)
    if FACE == "nm":     # 鼻と口は、目と同じく形を選ぶ（2026-11-13 ユーザーの依頼「髪型・目・鼻・口を選べるように」）。名簿の nose・mouth
        def on_head(x, z): return hy + math.sqrt(max(1e-6, .115 ** 2 - x * x - (z / 1.08) ** 2)) + .001
        def line(name, pts, m, w=.0032):       # 頭の丸みに沿わせた線（pts＝顔の面の (x, z)）
            cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = w; cu.bevel_resolution = 3; cu.use_fill_caps = True
            sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
            for k, (x, z) in enumerate(pts): sp.points[k].co = (x, on_head(x, z), hz + z, 1)
            o = bpy.data.objects.new(name, cu); add(o); o.parent = hd; cu.materials.append(m); return o
        # 鼻: dot＝小さな丸（標準）／small＝もっと小さい／big＝大きい丸／wide＝横に広い／long＝縦に長い／point＝とがった／line＝ふくらみ無しの「く」の線
        nk = P.get("nose", "dot"); nm_ = mat("nose" + P.get("skin", ""), hana_iro(P["skin"]) if P.get("skin") else "#E3B79B", .6)      # 鼻は、肌の色に合わせる（濃い肌で、鼻だけ白く見えない）
        if nk == "line":
            line(f"nosel{i}", [(.003, -.025), (-.004, -.035), (.004, -.039)], mat("nosel", "#C98F74", .6), .0022)
        else:
            r_, sc_, dz = {"dot": (.011, (1, .7, .9), 0), "small": (.0082, (1, .7, .9), 0), "big": (.0145, (1, .7, .9), -.002),
                           "wide": (.011, (1.45, .7, .75), 0), "long": (.0095, (.85, .8, 1.5), .003), "point": (.0095, (.9, 1.25, .85), 0)}[nk]
            sphere(f"nose{i}", r_, (0, hy + .1125 + (.003 if nk == "point" else 0), hz - .036 + dz), nm_, sc_, hd)
        # 口: smile＝口角の上がった線（標準）／flat＝まっすぐ／wide＝大きな笑い／small＝小さい笑い／frown＝への字／cat＝ω／smirk＝片方だけ上がる／open＝少し開いた口
        mk = P.get("mouth", "smile"); mm_ = mat("mouth", "#8A4A3C", .6); N = 11
        if mk == "open":
            sphere(f"mouth{i}", .0105, (0, hy + .1, hz - .07), mat("mouth_in", "#7A2E2A", .5), (1.5, .45, .8), hd)
        else:
            f_ = {"smile": lambda u: (u * .021, -.068 + .0065 * u * u), "flat": lambda u: (u * .017, -.068),
                  "wide": lambda u: (u * .029, -.069 + .011 * u * u), "small": lambda u: (u * .012, -.068 + .004 * u * u),
                  "frown": lambda u: (u * .018, -.067 - .0055 * u * u), "cat": lambda u: (u * .02, -.067 - .0045 * math.sin(math.pi * abs(u))),
                  "smirk": lambda u: (u * .019, -.068 + .0075 * ((u + 1) / 2) ** 2)}[mk]
            line(f"mouth{i}", [f_(k / (N - 1) * 2 - 1) for k in range(N)], mm_)
    if P.get("beard"):
        bc_ = None      # beard は "形" か ["形", 色]（髪と違う色のひげ）
        if isinstance(P["beard"], (list, tuple)): P = dict(P); P["beard"], bc_ = P["beard"]
        bm = mat(f"beard{i}", bc_ or (P.get("hair", ("", "#2A211D"))[1] if P["beard"] != "gray" else "#6E6A66"), .7)
        if P["beard"] in ("mustache", "both"): sphere(f"must{i}", .02, (0, hy + .108, hz - .057), bm, (1.25, .35, .32), hd)
        if P["beard"] in ("goatee", "both"): sphere(f"goat{i}", .014, (0, hy + .092, hz - .088), bm, (1.0, .45, .8), hd)
    # 髪（2026-11-13 作り直し。ユーザーの依頼「どうぶつの森のような髪型に」）:
    #   頭より少し大きい1枚の殻（hair_shell）を、生えぎわの線（前髪・こめかみ・耳の上・えり足の高さ）で切りぬいて作る。前髪の形は fringe
    #   （blunt＝ぱっつん／zig＝毛先がとがった束／side＝流した前髪／part＝分け目／none＝おでこを出す）。パーマ・お団子・結んだ髪などは、殻の上に足す
    kind, hc = P["hair"]; hm = mat(f"hair{i}", hc, .55)
    hm2 = mat(f"hairb{i}", P["hair2"], .55) if P.get("hair2") else hm      # 後ろ・内側の色（金髪の下が黒い など）
    def hair_shell(name, zf, zt, zs, zb, fr=("blunt",), m=hm, scl=(1.08, 1.06, 1.1), r_=.124, th=.016, puff=.14, tuft=0.0, curl=None, ext=None, flat=None, flip=0.0, notch=None, ridge=.03, square=False):
        """殻の生えぎわ: 正面 zf・こめかみ zt・耳の上 zs・えり足 zb（殻を単位の球とみた高さ -1〜1）。前髪の形 fr"""
        import bmesh
        def bound(ph):
            a_ = abs(ph)
            if a_ < .85: z = zf + (zt - zf) * (a_ / .85)
            elif a_ < 1.55: z = zt + (zs - zt) * ((a_ - .85) / .7)
            else: z = zs + (zb - zs) * ((a_ - 1.55) / (math.pi - 1.55))
            if tuft: z -= tuft * max(0.0, 1 - abs(a_ - 1.3) / .22) ** 1.4      # 耳の前に垂れるもみあげの毛束
            if notch and a_ > 1.0:      # 横と後ろの毛先に、束の切れ目（細いV字のすき間）をいくつか入れる（2026-11-13 ユーザーの指定「後ろ髪にも分け目がいくつか」）
                z += notch[1] * max(0.0, 1 - abs(math.sin(notch[0] * ph + .6)) / .3) ** 1.5 * min(1.0, (a_ - 1.0) / .2)
            w = max(0.0, 1 - a_ / .95)       # 前髪の形は正面だけに効かせる
            def locks(amp, n, ph0=.37):      # 毛束: 先がとがり、束のあいだは丸い（|sin| の谷）。束ごとに長さを少し変えて自然に
                u = n * 1.25 * ph + ph0; k = math.floor(u / math.pi)      # n＝前髪の正面に並ぶ束のおよその数の目安
                vary = .7 + .6 * ((math.sin(k * 12.9898 + i * 3.1) * 43758.5453) % 1)
                return amp * vary * abs(math.sin(u)) ** .7
            if fr[0] == "zig":    z += (locks(fr[1] * 2.4, fr[2]) - fr[1]) * w
            elif fr[0] == "side": z += (fr[1] * ph + locks(.13, 3) - .05) * w
            elif fr[0] == "blunt": z += (locks(.06, 4) - .02) * w
            elif fr[0] == "patsun": z += (locks(.012, 9) - .03) * w      # ぱっつん: まっすぐに切りそろえた前髪（2026-11-13 ユーザーの指定「渡辺太」）
            elif fr[0] == "part": z += fr[1] * max(0.0, 1 - abs(ph - fr[2]) / fr[3]) * (1 if a_ < 1.2 else 0) + (locks(.08, 3.5) - .03) * w
            return z
        # 生えぎわから頭のてっぺんまで、経線ごとに等分した格子で作る（球を切りぬくと、生えぎわに細い三角ができて、毛先がちりちりに見えた）
        me = bpy.data.meshes.new(name); bm = bmesh.new()
        NC, NR = 160, 36; rows = []
        for r in range(NR):
            t = r / NR; row = []
            for k in range(NC):
                ph = -math.pi + math.tau * k / NC; b = max(-.99, min(.97, bound(ph)))
                e0 = math.asin(b); e = e0 + (math.pi / 2 - e0) * t
                row.append(bm.verts.new((math.cos(e) * math.sin(ph), math.cos(e) * math.cos(ph), math.sin(e))))
            rows.append(row)
        top = bm.verts.new((0, 0, 1))
        for r in range(NR - 1):
            for k in range(NC):
                bm.faces.new((rows[r][k], rows[r][(k + 1) % NC], rows[r + 1][(k + 1) % NC], rows[r + 1][k]))
        for k in range(NC): bm.faces.new((rows[-1][k], rows[-1][(k + 1) % NC], top))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # 形をつける（2026-11-13 ユーザーの参考画像: 上はふんわり高く、毛先に向かって束の筋が立ち、毛先は少し外へはねる）
        nl = (fr[2] if fr[0] == "zig" else 5) * .6      # 筋は前髪の束より太く少なく（細かいと、毛先がフリルのように波打った）
        for v in bm.verts:
            ph = math.atan2(v.co.x, v.co.y); z = v.co.z; d = max(0.0, z - bound(ph))
            f = 1 + puff * max(0.0, z) ** 1.5                                              # 頭の上のふくらみ
            f += ridge * math.exp(-d / .25) * math.cos(nl * 1.25 * ph + .37)                  # 毛先に近いほど、束の筋が立つ（なめらかな波）
            if square and z > .1:      # 角刈り: 上をほんの少し平らに。薄く・平たく・丸く（2026-12-22 ユーザーの指定「髪があまりない感じ。でも禿げすぎない」）
                x_, y_, z_ = v.co; n_ = (abs(x_) ** 5 + abs(y_ * .92) ** 5 + abs(z_ * 1.02) ** 5) ** (1 / 5); f += (min(1.05, 1 / max(.5, n_)) - 1) * min(1.0, (z - .1) / .35)
            f += .02 * max(0.0, 1 - d / .1)                                               # 毛先を少し外へはねる
            if curl:                     # パーマ: 殻そのものを丸い房の凸凹にする（丸を貼りつけると、こぶに見えた）
                amp, fq = curl; x_, y_, z_ = v.co
                bump = abs(math.sin(fq * x_ + 1.3) * math.sin(fq * y_ + .7) * math.sin(fq * z_ + 2.1)) ** .5
                f += amp * bump * min(1.0, d / .08)
            v.co = v.co * f
            if flip:      # 外ハネ: 横と後ろの毛先を、外へ大きくはねさせて少し上へ巻く（前髪ははねさせない）
                w_ = min(1.0, max(0.0, (abs(ph) - 1.15) / .35)); w_ = w_ * w_ * (3 - 2 * w_)
                k_ = flip * w_ * max(0.0, 1 - d / .32) ** 2.2      # なだらかに外へ（せまい幅で急にはねると、帽子のつばに見えた）
                v.co.x *= 1 + k_; v.co.y *= 1 + k_; v.co.z += k_ * .45
            if flat is not None:      # 角刈り（2026-11-13 ユーザーの指定）: 頭のてっぺんへ向かって、少し三角に伸びる山
                k_ = max(0.0, v.co.z - .45) / .55; v.co.x *= 1 - .1 * k_; v.co.z *= 1 + .06 * k_ * k_      # ゆるい三角（強いと、とんがり帽子に見えた）
        if ext:      # 長い髪: 殻の毛先（生えぎわの列）から、そのまま下へ垂らす（1枚につながるので段ができない）。顔の前（|φ|<gap）はのばさない
            zl, gap = ext; NE = 12; Rt = 1.06; prev = rows[0]
            for j in range(1, NE + 1):
                t = j / NE; row = []
                for k in range(NC):
                    p0 = rows[0][k].co; ph = math.atan2(p0.x, p0.y)
                    w = max(0.0, min(1.0, (abs(ph) - gap) / .35)); w = w * w * (3 - 2 * w)
                    r0 = math.hypot(p0.x, p0.y); rr = r0 + (Rt - r0) * min(1.0, t * 2.5) * w + .1 * t ** 3 * w     # 胴の外がわまで広げて、毛先は外へはねる
                    rr *= 1 + .02 * math.cos(9 * ph) * t * w                                                       # 縦の筋を少し
                    row.append(bm.verts.new((rr * math.sin(ph), rr * math.cos(ph), p0.z - (p0.z - zl) * t * w)))
                for k in range(NC): bm.faces.new((prev[k], prev[(k + 1) % NC], row[(k + 1) % NC], row[k]))
                prev = row
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me); add(o); o.parent = hd; me.materials.append(m)
        o.location = (0, hy - .006, hz + .006); o.scale = (r_ * scl[0], r_ * scl[1], r_ * scl[2])
        if ext: o["noclamp"] = 1      # 下の「頭の下で止める」をしない（胴の外がわを通してある）
        for poly in me.polygons: poly.use_smooth = True
        sol = o.modifiers.new("th", "SOLIDIFY"); sol.thickness = th / r_; sol.offset = -1        # 毛先に厚みを出す
        return o
    # 髪型ごとの生えぎわ（zf 正面・zt こめかみ・zs 耳の上・zb えり足・前髪の形）
    SH = {"short": (0.26, .26, .02, -.55, ("side", .28)), "short_bangs": (0.12, .15, .0, -.55, ("zig", .14, 7)), "nobang": (.62, .42, .02, -.55, ("none",)),
          "upbang": (.62, .42, .02, -.55, ("none",)), "slick": (.66, .44, .0, -.5, ("none",)), "side_part": (0.22, .24, .0, -.55, ("part", .36, -.5, .35)),
          "center": (0.04, -.02, .0, -.55, ("part", .36, 0, .42)), "mush": (0.02, .04, -.28, -.56, ("zig", .1, 8)), "medium": (0.06, .02, -.48, -.6, ("zig", .1, 9)),
          "two_block": (0.12, .2, .26, .1, ("zig", .13, 7)), "undercut": (.58, .48, .34, .16, ("none",)), "spiky": (0.26, .28, .05, -.5, ("zig", .14, 9)),
          "short_messy": (0.16, .2, .0, -.55, ("zig", .16, 6)), "perm": (0.24, .2, -.25, -.56, ("zig", .08, 8)), "loose_perm": (0.22, .18, -.3, -.58, ("side", .2)),
          "curly": (0.18, .15, -.35, -.6, ("zig", .07, 8)), "wavy": (0.22, .2, -.2, -.55, ("side", .2)),
          "short_bob": (0.06, .05, -.5, -.55, ("zig", .05, 9)), "bob": (0.04, .04, -.7, -.72, ("blunt",)), "bob_nobang": (0.16, .0, -.7, -.72, ("part", .38, .35, .5)),
          "long": (0.04, .02, -.72, -.72, ("blunt",)), "long_part": (0.12, -.05, -.72, -.72, ("part", .45, 0, .55)), "long_nobang": (0.22, -.05, -.72, -.72, ("part", .35, -.4, .55)),
          "long_wavy": (0.14, .02, -.72, -.72, ("side", .25)), "half_up": (0.07, .03, -.72, -.72, ("zig", .05, 9)), "ponytail": (0.06, -.25, -.62, -.55, ("part", .34, .45, .5)),
          "twintail": (0.04, .04, -.4, -.5, ("blunt",)), "hime": (.06, .0, -.72, -.72, ("blunt",)), "kakugari": (.52, .32, -.3, -.52, ("none",)), "bun_pony": (0.06, -.25, -.62, -.55, ("part", .34, .45, .5)), "perm_side": (0.22, .24, .0, -.55, ("part", .36, -.5, .35)), "perm_center": (0.04, -.02, -.1, -.55, ("part", .36, 0, .42)), "donut": (.06, .02, -.4, -.55, ("blunt",)), "long_side": (.28, -.05, -.72, -.72, ("side", .3)), "updo": (0.1, .1, -.2, -.45, ("zig", .1, 8)),
          "sotohane": (-.02, .02, -.6, -.62, ("zig", .05, 11)), "twintail_long": (0.04, .02, -.45, -.5, ("blunt",)), "kakiage": (0.3, .3, .02, -.55, ("side", .55))}
    SH.update({"two_block_part": (.32, .26, .22, .1, ("part", .34, .14, .45)), "half_up_bob": (.10, .04, -.66, -.72, ("part", .42, .12, .5)), "long_perm": (.16, .04, -.72, -.72, ("part", .30, .25, .5)), "sweep": (.62, .40, .10, -.45, ("none",)), "kakugari2": (.60, .50, -.06, -.5, ("none",))})      # 肩までのハーフアップ・全体がパーマの長い髪・片側からかき上げ（2026-12-22）
    zf, zt, zs, zb, fr = SH.get(kind, SH["mush"])
    zf += P.get("hairline", 0.0); zt += .6 * P.get("hairline", 0.0)      # hairline＝生えぎわを上げる量（.1〜.2）
    hm_cap = hm
    if kind == "kakugari":     # 角刈り: 横の刈り上げ（グレー）から上の髪の色へ、なだらかに色が変わる1枚（2026-11-13 ユーザーの指定「グラデーションみたいに自然に」）
        hm_cap = bpy.data.materials.new(f"hairgrad{i}"); hm_cap.use_nodes = True; nt_ = hm_cap.node_tree; bs_ = nt_.nodes["Principled BSDF"]; bs_.inputs["Roughness"].default_value = .6
        tc_ = nt_.nodes.new("ShaderNodeTexCoord"); sp_ = nt_.nodes.new("ShaderNodeSeparateXYZ"); nt_.links.new(tc_.outputs["Object"], sp_.inputs["Vector"])
        mr_ = nt_.nodes.new("ShaderNodeMapRange"); mr_.inputs["From Min"].default_value = -.05; mr_.inputs["From Max"].default_value = .62; mr_.interpolation_type = "SMOOTHSTEP"
        nt_.links.new(sp_.outputs["Z"], mr_.inputs["Value"])
        mx_ = nt_.nodes.new("ShaderNodeMix"); mx_.data_type = "RGBA"; mx_.inputs["A"].default_value = hexc("#8A817B"); mx_.inputs["B"].default_value = hexc(hc)
        nt_.links.new(mr_.outputs["Result"], mx_.inputs["Factor"]); nt_.links.new(mx_.outputs["Result"], bs_.inputs["Base Color"])
    seethru = P.get("fringe") == ["seethru"]
    if seethru: zf, zt, fr = .40, .20, ("none",)      # シースルー前髪: 生えぎわは上げて、細い毛束だけを額に下ろす（下の seest）
    elif P.get("fringe"): fr = tuple(P["fringe"])      # 前髪の形を人ごとに変える（名簿の fringe。例: ["zig", .1, 8]＝ギザギザ）
    PUFF = {"sotohane": .12, "kakugari": .1, "kakugari2": .0, "sweep": .12, "two_block_part": .34, "bun_pony": .06, "ponytail": .06, "slick": .06, "undercut": .32, "two_block": .1, "spiky": .08, "nobang": .14, "upbang": .1}
    TUFT = {"kakiage": .28, "short": .28, "short_bangs": .28, "nobang": .25, "upbang": .25, "side_part": .28, "center": .28, "short_messy": .3, "spiky": .3, "medium": .15}
    CURL = {"perm_side": (.1, 7), "perm_center": (.1, 7), "perm": (.12, 9), "loose_perm": (.11, 6), "curly": (.12, 7.5), "wavy": (.08, 5), "long_perm": (.13, 8)}
    LONG = {}      # 下へのばすロングはやめた（2026-11-13 ユーザーの判断「微妙すぎる。前の東城りおの髪型みたいなイメージでいい」）。ext の作りは残してある
    cap = hair_shell(f"hair{i}", zf, zt, zs, zb, fr, m=hm_cap, puff=PUFF.get(kind, .22), tuft=TUFT.get(kind, 0.0), curl=CURL.get(kind), ext=LONG.get(kind), flat=(.8 if kind == "kakugari" else None), square=(kind == "kakugari2"), flip=(.2 if kind == "sotohane" else 0.0), notch=((3.4, .2) if kind == "sotohane" else None), ridge=(.07 if kind == "two_block_part" else .045 if kind == "sotohane" else .008 if kind == "kakugari2" else .03), th=(.009 if kind == "sotohane" else .007 if kind == "kakugari2" else .016), scl=(1.15, 1.09, 1.12) if kind in ("mush", "bob", "short_bob") else ((1.0, 1.03, 1.08) if kind in ("undercut", "two_block") else (.968, .965, .945) if kind == "kakugari2" else (1.05, 1.05, 1.06) if kind in ("sweep", "two_block_part") else ((.99, 1.0, 1.06) if kind == "kakugari" else (1.12, 1.07, 1.1))))      # 刈り上げは上の毛を横に出さない（角刈りに見えた）      # 頭より大きめ（ふんわり）
    if kind in ("short", "short_bangs", "short_messy", "medium", "mush", "nobang", "side_part", "center"):   # 頭のてっぺんのはね毛（2026-11-13 ユーザーの参考画像）
        for k_, (ax, ay, rot) in enumerate([(.01, -.03, (.9, .3)), (-.014, -.05, (.6, -.5))][:1 if kind in ("mush", "side_part", "center", "nobang") else 2]):
            o = sphere(f"ahoge{i}{k_}", .014, (ax, hy + ay, hz + .168), hm, (.75, .55, 1.7), hd); o.rotation_euler = (rot[0], rot[1], 0)      # 前へ倒した小さな毛束（立てるとウサギの耳に見えた）
    if kind in ("two_block", "undercut", "two_block_part"):        # 横と後ろは短く刈った色（グレー・殻の下にもう1枚）
        hair_shell(f"hairs{i}", .6, .4, -.42, -.58, ("none",), m=mat(f"hairs{i}", "#5E5550", .7), scl=(.975, .975, .99) if kind == "kakugari" else (1.0, 1.0, 1.03), th=.004, puff=0)
    if kind == "undercut":                       # 刈り上げの上の毛は、縦にとがらせて高さを出す（2026-11-13 ユーザーの指定「松本の頭をもう少し縦に尖った感じに」）
        o = sphere(f"ucpeak{i}", .06, (0, hy + .01, hz + .135), hm, (.85, 1.75, .95), hd); o.rotation_euler = (math.radians(-18), 0, 0)      # 前後にのびた山（点でとがらせると、どんぐりの先に見えた）
    if seethru:
        for k, (x_, w_, l_) in enumerate(((-.074, .010, .050), (-.056, .008, .060), (-.040, .009, .056), (-.023, .007, .064), (-.006, .009, .058), (.012, .007, .064), (.029, .009, .056), (.047, .008, .060), (.066, .010, .052))):
            z1 = .066; z0 = z1 - l_; pts = [(x_ + .004 * math.sin(k * 2.1) * (1 - t), z0 + (z1 - z0) * t) for t in (0, .25, .5, .75, 1)]
            cu = bpy.data.curves.new(f"seest{i}{k}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = w_ * .55; cu.bevel_resolution = 2; cu.use_fill_caps = True; sp = cu.splines.new("POLY"); sp.points.add(4)
            for j, (a_, b_) in enumerate(pts): sp.points[j].co = (a_, hy + math.sqrt(max(1e-6, .120 ** 2 - a_ * a_ - (b_ / 1.08) ** 2)), hz + b_, 1); sp.points[j].radius = (.25, .7, 1, 1, 1)[j]
            o = bpy.data.objects.new(f"seest{i}{k}", cu); add(o); o.parent = hd; cu.materials.append(hm)
    if P.get("nape"): sphere(f"drapen{i}", .085, (0, hy - .075, hz - .085), hm2, (1.12, .5, P["nape"]), hd)      # 後ろ髪を少しだけ長く（首の両わきにのぞく）
    if kind == "sweep":                          # 片側からかき上げて、反対の側へ流した髪: 分け目（右）から左へ、額の上を通って落ちる太い毛束を4本
        for k in range(4):
            cu = bpy.data.curves.new(f"swp{i}{k}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .024; cu.bevel_resolution = 4; cu.use_fill_caps = True; pts = []
            for j_ in range(9):
                t_ = j_ / 8; ph = math.radians(38 - (96 + k * 14) * t_); el_ = math.radians(52 + 24 * math.sin(math.pi * min(1, t_ * 1.25)) - 44 * max(0, t_ - .45) / .55 - k * 1.5); rr = .128 + .016 * math.sin(math.pi * t_); back = k * .030
                pts.append((rr * math.cos(el_) * math.sin(ph), hy - back + rr * math.cos(el_) * math.cos(ph) * .96, hz + .010 + rr * 1.10 * math.sin(el_)))
            sp = cu.splines.new("BEZIER"); sp.bezier_points.add(8)
            for j_, q_ in enumerate(pts): b_ = sp.bezier_points[j_]; b_.co = q_; b_.handle_left_type = b_.handle_right_type = "AUTO"; b_.radius = (.55, .9, 1.05, 1.1, 1.1, 1.0, .85, .6, .15)[j_]
            o = bpy.data.objects.new(f"swp{i}{k}", cu); add(o); o.parent = hd; cu.materials.append(hm2 if k % 2 else hm)
    if kind == "two_block_part":                 # 分け目から左右へ立ち上がって流れる太い毛束（根もとを立てる＝男っぽく見える。2026-12-22 ユーザーの指定「浅井」）
        for sx in (-1, 1):
            for k in range(3):
                cu = bpy.data.curves.new(f"tbp{i}{sx}{k}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .019; cu.bevel_resolution = 3; cu.use_fill_caps = True; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(4)
                for j_ in range(5):
                    t_ = j_ / 4; ph = math.radians(8 * sx + 4 + sx * (58 + 8 * k) * t_); el_ = math.radians(50 + 20 * math.sin(math.pi * t_ * .9) - 24 * t_); rr = .134 + .016 * math.sin(math.pi * min(1, t_ * 1.4)); b_ = sp.bezier_points[j_]
                    b_.co = (rr * math.cos(el_) * math.sin(ph), hy - k * .026 + rr * math.cos(el_) * math.cos(ph), hz + .008 + rr * 1.08 * math.sin(el_)); b_.handle_left_type = b_.handle_right_type = "AUTO"; b_.radius = (.7, 1.1, 1.1, .85, .2)[j_]
                o = bpy.data.objects.new(f"tbp{i}{sx}{k}", cu); add(o); o.parent = hd; cu.materials.append(hm)
    if kind == "half_up_bob":                    # 上半分を後ろで結ぶ: 頭の後ろの高い所に結び目と短い毛先（前からも少しのぞく）
        sphere(f"hub{i}", .040, (0, hy - .060, hz + .186), hm2, (1.20, .9, .80), hd); [setattr(sphere(f"hubt{i}{sx}", .026, (sx * .050, hy - .066, hz + .190), hm2, (1.7, .7, .75), hd), "rotation_euler", (0, math.radians(sx * 28), 0)) for sx in (-1, 1)]
    if kind == "upbang":                         # 前髪を上へ立ち上げる
        sphere(f"up{i}", .055, (.01, hy + .06, hz + .12), hm, (1.5, .7, .6), hd).rotation_euler = (math.radians(-35), 0, math.radians(-8))
    elif kind == "slick":                        # 後ろへなでつけたふくらみ
        sphere(f"slick{i}", .1, (0, hy - .02, hz + .07), hm, (1.05, 1.1, .6), hd)
    elif kind == "spiky":                        # ツンツン（上に立った毛の束）
        for k in range(11):
            a_ = k / 11 * math.tau; rr = .05 if k % 2 else .075
            o = sphere(f"spike{i}{k}", .026, (math.cos(a_) * rr, hy - .01 + math.sin(a_) * rr, hz + .12), hm, (.8, .8, 2.0), hd)
            o.rotation_euler = (math.sin(a_) * -.5, math.cos(a_) * .5, 0)
    elif kind == "short_messy":                  # 無造作（上に小さな束）
        for k in range(8):
            a_ = k / 8 * math.tau
            sphere(f"tuft{i}{k}", .04, (math.cos(a_) * .065, hy - .02 + math.sin(a_) * .065, hz + .112), hm, (1, 1, 1.0), hd)
    elif kind == "updo":                         # まとめ髪（後ろの高い所にお団子）
        sphere(f"bun{i}", .052, (0, hy - .118, hz + .06), hm2, parent=hd)
    elif kind == "half_up":
        sphere(f"hubun{i}", .038, (0, hy - .125, hz + .08), hm2, parent=hd)
    elif kind == "twintail":                     # 耳の下で2つに結んだ髪
        for sx in (-1, 1):
            sphere(f"twin{i}{sx}", .04, (sx * .12, hy - .03, hz - .07), hm2, (.8, .8, 1.6), hd)
    elif kind == "ponytail":
        sphere(f"tie{i}", .022, (0, hy - .13, hz - .02), hm2, parent=hd)
    elif kind == "twintail_long":                # 長めのツインテール（2026-11-13 ユーザーの指定「逢川」）: 頭の横の高い所で結び、肩の後ろへ長く垂らす。名前が drape なので、頭の下で止めない
        for sx in (-1, 1):
            sphere(f"twtie{i}{sx}", .03, (sx * .118, hy - .045, hz + .045), hm2, parent=hd); sphere(f"twtib{i}{sx}", .038, (sx * .134, hy - .056, hz + .012), hm2, (.95, .9, 1.15), hd)      # 結び目と毛束のあいだを埋める（すき間があくと、束が頭から離れて見える）
            o = sphere(f"drapet{i}{sx}", .04, (sx * .145, hy - .07, hz - .085), hm2, (.85, .85, 3.4), hd); o.rotation_euler = (math.radians(10), math.radians(sx * 9), 0)      # 1本の長い毛束（2つに分けると、こぶが並んで見えた）
    elif kind == "kakiage":                      # 片がわの前髪をかき上げた髪（2026-11-13 ユーザーの指定「尻無濱」）: おでこを出した側に、上へ立ち上げて後ろへ流す毛束
        o = sphere(f"kaki{i}", .046, (.042, hy + .04, hz + .118), hm, (1.25, .85, .55), hd); o.rotation_euler = (math.radians(-30), 0, math.radians(-14))
        o = sphere(f"kaki2{i}", .036, (.078, hy - .005, hz + .112), hm, (.9, 1.3, .55), hd); o.rotation_euler = (math.radians(-12), math.radians(20), 0)
    # 長い髪は、背中がわ（胴の後ろの面より外）に垂らす（2026-11-13。頭の下で止めるだけだと、ロングがみなボブに見えた）。名前が drape の部品は下の ちぢめる対象から外す
    # ロング（2026-11-13 ユーザーの判断「ロングは前の佐野ひなこ・東城りおの髪型でいい」）: 頭の横から肩まで、細長い毛束をまっすぐ垂らし、
    #   後ろは背中の外がわに長く。前の作り（丸を縦にのばした毛束）に戻した。名前が drape の部品は「頭の下で止める」の外
    SIDE = {"half_up_bob": (-1, 1), "long_perm": (-1, 1), "long": (-1, 1), "long_part": (-1, 1), "long_nobang": (-1, 1), "long_wavy": (-1, 1), "hime": (-1, 1), "long_side": (1,), "half_up": (-1, 1)}
    if kind in SIDE:
        for sx in SIDE[kind]:
            if kind != "long_perm": sphere(f"drapes{i}{sx}", .045, (sx * .108, hy + .02, hz - .075 + (.022 if kind == "half_up_bob" else 0)), hm, (.58, .9, 1.55 if kind == "half_up_bob" else 2.0), hd)
            if kind == "long_side": sphere(f"drapes2{i}{sx}", .04, (sx * .1, hy + .045, hz - .085), hm, (.6, .8, 1.9), hd)
            if kind == "long_perm":      # 全体がパーマ: 顔の横から肩まで、丸い房を2列でらせんに重ねる
                for w_ in range(16): a_ = w_ * 2.4; sphere(f"drapew{i}{sx}{w_}", .031 - .0006 * w_, (sx * (.112 + .017 * math.cos(a_)), hy + .008 + .026 * math.sin(a_), hz + .035 - w_ * .0145), hm if w_ % 2 else hm2, (1.05, 1.0, .92), hd)
            if kind == "long_wavy":
                for w_ in range(3): sphere(f"drapew{i}{sx}{w_}", .022, (sx * (.112 + (.008 if w_ % 2 else -.004)), hy + .02, hz - .1 - w_ * .045), hm, (1, .8, 1.2), hd)
        sphere(f"drape{i}", .118, *(((0, hy - .108, hz - .085), hm2, (1.02, .46, 1.40)) if SHORT else ((0, hy - .07, hz - .1), hm2, (1.06, .78, 1.55))), hd)      # 後ろの長い髪（頭の後ろからつなげて、背中の外がわへ）。短い体（SHORT）は胴がうすいので、もっと後ろ・うすく（前へ突き抜けて服をおおっていた。2026-12-22）
    if kind == "bun_pony":     # お団子ポニーテール: 後ろの高い所にお団子＋そこから短い毛束
        sphere(f"bun{i}", .05, (0, hy - .12, hz + .075), hm2, parent=hd)
        sphere(f"drape{i}", .03, (0, hy - .165, hz - .01), hm2, (.8, .75, 2.0), hd).rotation_euler = (math.radians(-14), 0, 0)
    if kind in ("ponytail", "bun_pony"):     # 顔の両わきに後れ毛（正面から見て、ヘルメットに見えないように。2026-11-13 ユーザーの指摘「茅森・日向」）
        for sx in (-1, 1):
            sphere(f"pstrand{i}{sx}", .016, (sx * .104, hy + .052, hz - .05), hm, (.75, .7, 3.4), hd).rotation_euler = (0, math.radians(sx * -6), 0)
    if kind == "ponytail":
        sphere(f"drape{i}", .042, (0, hy - .16, hz - .13), hm2, (.8, .75, 2.3), hd).rotation_euler = (math.radians(-8), 0, 0)
    if kind == "donut":        # ドーナツの形に編んだ髪（耳の上から下へ、丸い編み目を輪にして左右に）
        for sx in (-1, 1):
            for k in range(7):
                a_ = math.pi * (.15 + k / 6 * .95); cx_, cz_ = sx * (.12 + .035 * math.sin(a_)), .045 * math.cos(a_) - .02
                sphere(f"donut{i}{sx}{k}", .026, (cx_, hy - .03, hz + cz_), hm2, (1, 1, .9), hd)
    if P.get("strands"):   # 顔の横に少し垂らした毛（後れ毛）
        for sx in (-1, 1):
            sphere(f"strd{i}{sx}", .013, (sx * .102, hy + .05, hz - .045), hm, (.7, .7, 3.2), hd)
    accs = P.get("acc") or []; accs = [accs] if isinstance(accs, str) else accs
    def flower(name, pos, axis, r_=.02, pc="#FAFAF5", cc="#F2C94C", notch=False):
        """花びら5枚の花。axis＝花が向く方向（"x+" "x-" "y-"）。花びらは平たい丸、真ん中に小さな芯"""
        pm_ = mat("petal_" + pc, pc, .5); cm_ = mat("fcore_" + cc, cc, .5)
        for k in range(5):
            a_ = math.tau * k / 5 + math.pi / 2; u, v_ = math.cos(a_) * r_ * .62, math.sin(a_) * r_ * .62
            if axis[0] == "x": loc = (pos[0], pos[1] + u, pos[2] + v_); sc = (.28, 1, 1)
            else: loc = (pos[0] + u, pos[1], pos[2] + v_); sc = (1, .28, 1)
            o = sphere(f"{name}p{k}", r_ * .5, loc, pm_, sc, hd)
        d_ = r_ * .22 * (1 if axis.endswith("+") else -1)
        cl = (pos[0] + d_, pos[1], pos[2]) if axis[0] == "x" else (pos[0], pos[1] + d_, pos[2])
        sphere(f"{name}c", r_ * .26, cl, cm_, parent=hd)
    if "flowers" in accs:   # 髪に白い花の飾り（花びら5枚。耳の上あたりに左右2つずつ＋後ろにも3つ＝2026-11-13 ユーザーの指定）
        for sx in (-1, 1):
            ax = "x+" if sx > 0 else "x-"
            if kind == "twintail":
                for k in range(3): flower(f"fl{i}{sx}{k}", (sx * .13, hy + .015 - k * .01, hz - .035 - k * .045), ax)
            else:
                for k in range(2): flower(f"fl{i}{sx}{k}", (sx * .142, hy + .03 - k * .02, hz + .035 - k * .05), ax, .024)
        def back_y(x, z):      # 後ろの髪の、いちばん外の面（髪の形ごとにちがう。決め打ちだと、まん中の花が髪にうまった）
            ys = [c.y for o in hd.children if o.type == "MESH" and o.data.materials and o.data.materials[0] in (hm, hm2) for c in (o.matrix_basis @ v.co for v in o.data.vertices) if abs(c.x - x) < .022 and abs(c.z - z) < .022 and c.y < hy]
            return min(ys) if ys else hy - .132
        for k, (bx, bz) in enumerate([(-.050, .062), (-.004, .036), (.042, .010)]):      # 後ろの髪にも、ななめに3つ並べる（左右に離すと、後ろ姿で目と鼻に見えた。2026-12-23）
            flower(f"flb{i}{k}", (bx, back_y(bx, hz + bz) - .003, hz + bz), "y-", .024)
    if "braids" in accs:      # 髪に沿った短い編み込みを左右に1つずつ（2026-12-22 ユーザーの指定「菅原」。動物の耳の形に立てたら「やりすぎ。編み込んでいる程度に」）
        for sx in (-1, 1):
            for k in range(3):      # 耳になる位置だけ、3回編む（長く編むと「編み込みすぎ」。2026-12-22 ユーザーの指定）
                ph = math.radians(36 + 9 * k); el_ = math.radians(51 - 5.5 * k); z_ = math.sin(el_); f_ = 1 + .22 * z_ ** 1.5 + .01
                q_ = (sx * .124 * 1.12 * f_ * math.cos(el_) * math.sin(ph), hy - .006 + .124 * 1.07 * f_ * math.cos(el_) * math.cos(ph), hz + .006 + .124 * 1.10 * f_ * z_)
                o = sphere(f"brd{i}{sx}{k}", .0220 - .0020 * k, q_, hm, (1.05, .85, .80), hd); o.rotation_euler = (0, math.radians(sx * (62 if k % 2 else 18)), 0)
    if "ribbon" in accs:    # リボン（頭の左上。輪2つ＋結び目＋たれ2本。2026-11-13 ユーザーの指定「中田の髪に何かつける」）
        rm_ = mat("ribbon", "#D9536F", .45); bx_, by_, bz_ = -.098, hy + .045, hz + .1
        for sx in (-1, 1):
            o = sphere(f"rib{i}{sx}", .032, (bx_ + sx * .025, by_, bz_ + sx * .006), rm_, (1.0, .5, .7), hd); o.rotation_euler = (0, math.radians(sx * 18), math.radians(-30))
        sphere(f"ribk{i}", .014, (bx_, by_ + .004, bz_), rm_, parent=hd)
    if "earrings" in accs:  # 白い耳飾り（顔の両わき・あごの高さに小さな玉）
        em_ = mat("earring", "#FFFFFF", .25)
        for sx in (-1, 1): sphere(f"ear{i}{sx}", .0135, (sx * .112, hy + .04, hz - .078), em_, parent=hd)
    if "sakura" in accs:    # 桜の耳飾り（うすい桃色の花びら5枚・濃い桃色の芯）
        for sx in (-1, 1):     # 耳から細い金具でぶら下がる（2026-11-13 ユーザーの指定「ぶら下がってる感じで」）。金具の上の端は髪の中に入れて、髪の下の端から出てくるように（外に離すと、宙に浮いて見えた。前に置くと、横から見て頬の上に浮いた＝髪が下まで来ている耳の真横に置く）。花は髪の下の端より下に出す
            limb(f"earc{i}{sx}", (sx * .114, hy + .045, hz - .02), (sx * .121, hy + .047, hz - .086), .0016, mat("ear_gold", "#D9B45A", .3, metal=.6), hd)      # 目の高さの髪（こめかみの横の毛先）から下がる（2026-11-13 ユーザーの指定。耳の真横だと、外ハネの毛先を金具が突きぬけた）
            # 金具の上の端は髪の中（横の髪の内がわ）に入れて、髪の下から出てくるように見せる。留める玉は付けない（2026-11-13 ユーザーの指定）
            flower(f"ear{i}{sx}", (sx * .122, hy + .047, hz - .098), "x+" if sx > 0 else "x-", .019, "#F9B8CB", "#E26D8F")
    # 髪が胴にもぐらないように（2026-11-13 ユーザーの指摘「中田・黒沢・二階堂の髪が首の所に埋まっている」）。首が無いので、頭の下の端より下へ垂れた毛は胴の中に入る。
    #   髪の部品の下の端を HAIR_MIN（胴の上の面より少し上）までにちぢめる。長い髪は「肩の上で止まる」長さになる
    _hr = hd.rotation_euler.to_matrix(); HAIR_MIN = -.082      # 襟の帯の上の面（約 -.094）より上で止めて、首の肌を少し見せる（-.098 だと、パーマ・ボブの後ろの髪が襟に乗って、首が埋まって見えた＝2026-11-13 ユーザーの指摘）
    for o in list(hd.children):
        if o.name.startswith("drape") or o.get("noclamp"): continue
        if o.name.startswith(("fl", "ear")) and not kind == "twintail": continue
        if o.type != "MESH" or not o.data.materials or o.data.materials[0] not in (hm, hm2, mat("flower", "#FAFAF5", .5)): continue
        zs = [(_hr @ (o.matrix_basis @ v.co)).z for v in o.data.vertices]; lo, hi = min(zs), max(zs)      # 頭のうつむき（後ろが下がる）も入れた高さ
        if lo >= HAIR_MIN: continue
        if o.data.materials[0].name.startswith("flower") or hi - HAIR_MIN < .01:
            o.location.z += HAIR_MIN + .012 - lo; continue
        f = (hi - HAIR_MIN) / (hi - lo)
        o.scale.z *= f; o.location.z = hi - (hi - o.location.z) * f
    # 腕（両手を手牌のあたりに）
    sl = P.get("sleeve") or (P["uniform"][1][0] if P["uniform"][0] == "vband" else None)      # 縦帯の服は、そでは地の色
    am = (mat(f"sleeve{i}", sl, .7) if isinstance(sl, str) else pattern_mat(f"sleeve{i}", sl[0], sl[1])) if sl else um     # そでだけ別の色のチーム（白い胴に黒いそで など）
    body = dict(build=b, torso=torso, torso_rx=math.radians(-10), torso_loc=torso.location.copy(), collar=collar, collar_loc=collar.location.copy(), head=hd, head_loc=hd.location.copy())
    for sx in (-1, 1):
        sh = (sx * (.105 * b if SHORT else .192 * b), y0 + (.005 if SHORT else .02), (1.118 if SHORT else 1.075) * hgt); el = (sx * .27 * b, y0 + .26, .90); wr = (sx * .21, y0 + .345, TOP + .04)
        ua = limb(f"uarm{i}{sx}", sh, el, (.0275 if SHORT else .034 * b), skin, r); fa = limb(f"farm{i}{sx}", el, wr, (.0265 if SHORT else .03), skin, r)     # 半袖: 上腕の下半分・ひじ・前腕は肌
        sv = limb(f"slv{i}{sx}", sh, Vector(sh).lerp(Vector(el), SLV), (.043 if SHORT else .058 * b), am, r)                              # 袖（肩から上腕の途中まで）
        eb = sphere(f"elb{i}{sx}", (.0274 if SHORT else .033 * b), el, skin, parent=r); sd = sphere(f"shd{i}{sx}", (.0428 if SHORT else .057 * b), sh, am, parent=r)      # 肩の丸みは上腕と同じ太さ・胴の角の中におさめる（.07 で外・上に置くと、肩が盛り上がって見えた。2026-11-13 ユーザーの指摘）
        hn = sphere(f"hand{i}{sx}", .036, wr, skin, (1.05, 1.0, .6), r)     # 手のひら
        for fk, fx in enumerate((-.024, -.008, .008, .024)):               # 指4本（手の向き＝+Y にのびる）
            sphere(f"fing{i}{sx}{fk}", .0105, (fx, .042 - abs(fx) * .25, -.004), skin, (1, 2.6, 1.5), hn)
        sphere(f"thumb{i}{sx}", .012, (-sx * .036, .012, -.004), skin, (1, 2.0, 1.4), hn).rotation_euler = (0, 0, sx * math.radians(35))    # 親指は内がわ
        body["R" if sx == 1 else "L"] = dict(sx=sx, sh=Vector(sh), ua=ua, fa=fa, eb=eb, shd=sd, hand=hn, rest=Vector(wr), slv=sv)
    pose_body(body, body["R"]["rest"])       # 止まった絵でも、ひじを曲げた形にしておく
    arm = body
    # 椅子
    cm = mat("chair", "#EDEDEA" if THEME == "dark" else "#FFFFFF", .5)
    if not SHEET: box(f"seat{i}", (.50, .48, .08), (0, y0 - .03, .50), cm, bevel=.03, parent=r)
    if not SHEET:
        box(f"back{i}", (.48, .07, .62), (0, y0 - .30, .86), cm, bevel=.03, parent=r).rotation_euler = (math.radians(8), 0, 0)
        limb(f"cpole{i}", (0, y0 - .03, .06), (0, y0 - .03, .46), .03, mat("pole", "#16181A", .4), r)
        box(f"cfoot{i}", (.5, .5, .03), (0, y0 - .03, .03), mat("pole", "#16181A", .4), bevel=.01, parent=r)
    if SHEET: return arm          # 見本（前・横・後ろ）では、椅子の横の机は出さない
    # サイドテーブルと、ストローの刺さったペットボトルの水（左手前。2026-11-12 ユーザーの依頼で黒い球から変えた）
    box(f"side{i}", (.34, .30, .03), (-.62, y0 + .12, .70), mat("pole", "#16181A", .4), bevel=.008, parent=r)
    limb(f"spole{i}", (-.62, y0 + .12, 0), (-.62, y0 + .12, .69), .02, mat("pole", "#16181A", .4), r)
    bottle(f"btl{i}", (-.60, y0 + .10, .715), r)
    return arm

def bottle(name, base, parent):
    """500mLのペットボトルの水（高さ約21cm）＋白いキャップ＋青いラベル＋曲がったストロー"""
    x, y, z = base
    water = mat("bottle", "#CFE6F2", .05)
    p = water.node_tree.nodes["Principled BSDF"]
    p.inputs["Transmission Weight"].default_value = .85; p.inputs["IOR"].default_value = 1.33; p.inputs["Alpha"].default_value = .9
    bpy.ops.mesh.primitive_cylinder_add(radius=.034, depth=.17, location=(x, y, z + .085), vertices=28)
    o = bpy.context.object; o.name = name; o.data.materials.append(water); o.parent = parent
    for poly in o.data.polygons: poly.use_smooth = True
    sphere(name + "_sh", .034, (x, y, z + .17), water, (1, 1, .75), parent)                           # 肩（丸くすぼまる）
    limb(name + "_nk", (x, y, z + .185), (x, y, z + .2), .014, water, parent)                          # 口
    limb(name + "_cap", (x, y, z + .2), (x, y, z + .216), .016, mat("cap", "#F4F6F7", .4), parent)
    limb(name + "_lb", (x, y, z + .07), (x, y, z + .115), .0352, mat("label", "#2F7FD0", .5), parent)  # ラベル
    st = mat("straw", "#F7F7F7", .35)
    a, b2, c = Vector((x + .004, y, z + .2)), Vector((x + .006, y, z + .285)), Vector((x + .03, y - .006, z + .30))
    limb(name + "_s1", a, b2, .0035, st, parent); limb(name + "_s2", b2, c, .0035, st, parent)
    sphere(name + "_sj", .0035, b2, st, parent=parent)

# ---------------- 会場 ----------------
def build_venue():
    if THEME == "dark":
        floor = box("floor", (30, 30, .02), (0, 0, -.13), mat("floor", "#050607", .18))
        box("stage", (4.6, 4.6, .12), (0, 0, -.06), mat("stage", "#08090B", .12))
        led = mat("led", "#BFD0FF", .3, emit=4.0)
        for a in range(4):       # 舞台のふちの光る線
            e = empty(f"ledp{a}"); e.rotation_euler = (0, 0, a * math.pi / 2)
            box(f"led_s{a}", (4.6, .03, .02), (0, -2.3, -.005), led, parent=e)
            box(f"led_o{a}", (9.0, .04, .02), (0, -4.6, -.11), led, parent=e)
        wall = mat("wall", "#0E1014", .6)
        for side in range(2):    # 奥と右の壁＝高さのちがう縦の板。足もとから青白い光
            e = empty(f"wallp{side}"); e.rotation_euler = (0, 0, -side * math.pi / 2)
            box(f"wall{side}", (12, .2, 5), (0, 5.4, 2.4), mat("wall_b", "#040506", .8), parent=e)
            for k in range(46):
                h = random.uniform(1.2, 3.6); d = random.uniform(.08, .35)
                box(f"slat{side}_{k}", (.2, d, h), (-5.6 + k * .245, 5.2 - d / 2, h / 2 - .1), wall, parent=e)
            box(f"wall_led{side}", (11.5, .05, .05), (0, 4.9, -.08), mat("led2", "#9FB4FF", .3, emit=6.0), parent=e)
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = (.002, .003, .006, 1)
        key = [("AREA", (0, 0, 3.2), (0, 0, 0), 70, 1.6), ("AREA", (0, -3.2, 2.6), (58, 0, 0), 45, 2.0), ("AREA", (3.2, 0, 2.6), (58, 0, 90), 40, 2.0),
               ("AREA", (0, 3.2, 2.6), (58, 0, 180), 40, 2.0), ("AREA", (-3.2, 0, 2.6), (58, 0, 270), 40, 2.0)]
    else:
        bg = "#DCEFE3"            # ふだんのショート動画の背景に近い薄い緑
        box("floor", (40, 40, .02), (0, 0, -.01), mat("floor", bg, .9))
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = hexc(bg)
        w.node_tree.nodes["Background"].inputs[1].default_value = .9
        key = [("AREA", (0, 0, 3.4), (0, 0, 0), 60, 3.0), ("AREA", (2.5, -3, 3), (50, 0, 35), 50, 2.5)]
    for k, (typ, loc, rot, energy, size) in enumerate(key):
        ld = bpy.data.lights.new(f"L{k}", typ); ld.energy = energy; ld.size = size
        o = bpy.data.objects.new(f"L{k}", ld); add(o); o.location = loc; o.rotation_euler = [math.radians(x) for x in rot]

# ---------------- カメラ ----------------
CAM = {   # 名前: (位置, 見る点, レンズmm)
    "wide": ((3.6, -4.6, 2.5), (0, 0, .95), 30),          # 会場の引き
    "mid":  ((1.25, -2.2, 1.7), (0, .05, 1.0), 38),      # 手前の選手の肩ごし
    "hand": ((0, -.50, 1.20), (0, -.22, .77), 26),      # 手前の選手の目線（手牌と河）     # 手牌に寄る（低い位置）
    "face3": ((.12, .26, 1.44), (-.72, 0, 1.28), 34),       # 左の選手（席3）の顔のアップ
    "face": ((.28, -.15, 1.46), (0, .72, 1.30), 34),       # 奥の選手の顔のアップ（顔の作りを確かめる用）
    "top":  ((0, -.02, 2.6), (0, 0, .76), 42),            # 真上
    "meld": ((.52, -.58, 1.05), (.27, -.33, .76), 70),     # 右端に並べた牌のアップ
}
def add_cam(name):
    loc, tgt, lens = CAM[name]
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = name in ("hand", "meld"); cd.dof.aperture_fstop = 2.8
    o = bpy.data.objects.new("cam_" + name, cd); add(o); o.location = loc
    d = Vector(tgt) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cd.dof.focus_distance = d.length
    return o

if SHEET:
    # 見本: 薄い灰緑の地に1人。椅子の背もたれは後ろ姿を隠すので出さない（build_player の中で SHEET を見る）
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = hexc("#DCE6E3"); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    if not BUST: box("floor", (8, 8, .02), (0, 0, -.01), mat("floor", "#DCE6E3", .9))
    for k, (loc, rot, e) in enumerate((((1.5, .8, 2.6), (40, 0, 120), 120), ((-1.6, -2.4, 2.2), (55, 0, -35), 80), ((0, -3.2, 2.0), (65, 0, 0), 60))):
        ld = bpy.data.lights.new(f"S{k}", "AREA"); ld.energy = e; ld.size = 2.5
        o = bpy.data.objects.new(f"S{k}", ld); add(o); o.location = loc; o.rotation_euler = [math.radians(v) for v in rot]
    ARMS = [build_player(0, PLAYERS[0])]
    r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    r.resolution_x, r.resolution_y = SIZE; r.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "Standard"
    os.makedirs(OUT, exist_ok=True)
    tgt = Vector((0, -.80, 1.16))      # 頭のてっぺんから胴まで入る高さ
    views = (("front", (0, .55, 1.25)), ("side", (1.55, -.80, 1.22)), ("back", (0, -2.15, 1.30)))
    if BUST:
        r.film_transparent = True; tgt = Vector((0, -.80, float(os.environ.get("BUST_TZ", "1.30"))))
        views = (("bust", (0, float(os.environ.get("BUST_Y", ".30")), float(os.environ.get("BUST_Z", "1.36")))),)
    for nm, loc in views:
        cd = bpy.data.cameras.new(nm); cd.lens = 40; o = bpy.data.objects.new("cam_" + nm, cd); add(o)
        o.location = loc; o.rotation_euler = (tgt - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o
        r.filepath = os.path.join(OUT, f"{SHEET}_{nm}.png"); bpy.ops.render.render(write_still=True); print("SHEET", SHEET, nm, flush=True)
    sys.exit(0)

class _GkLib(Exception): pass
if SCENE in HITO:    # 出身地の日本地図・生まれた順（nenrei）（2026-12-17〜）。人の作り・動きは gakuen3d.py の関数を使う（GK_LIB_ONLY で組み立ての前で止める）
    os.makedirs(OUT, exist_ok=True); GK_LIB_ONLY = True
    try: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gakuen3d.py"), encoding="utf-8").read(), "gakuen3d.py", "exec"))
    except _GkLib: pass
    exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), SCENE + "3d.py"), encoding="utf-8").read(), SCENE + "3d.py", "exec"))
    sys.exit(0)
if SCENE == "gakuen":      # 空想「Mリーグ学園」（2026-12-16〜）。会場・卓は作らず、学校と40人は gakuen3d.py
    os.makedirs(OUT, exist_ok=True)
    exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gakuen3d.py"), encoding="utf-8").read(), "gakuen3d.py", "exec"))
    sys.exit(0)
build_venue(); build_table(); NAMED = {} if SCENE == "tezumi" else build_tiles()      # tezumi＝牌は tezumi.py で136枚を作る
ARMS = [build_player(i, P) for i, P in enumerate(PLAYERS)]

r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y = SIZE; r.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
os.makedirs(OUT, exist_ok=True)
if "--save" in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"mleague_base_{THEME}.blend"))
import shutil, time

# ---------------- 動きの試し: チーの5つの手順（8秒）----------------
def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def seg(t, a, b):
    return ease((t - a) / (b - a))
def lerp(a, b, k):
    return Vector(a).lerp(Vector(b), k)
ANIM_DUR = 8.0 + 3 * .7      # もとの動き8秒＋見せるための間3回（チー）
# 手順が終わるたびに、手をどけて牌を見せる間を入れる（2026-11-12 ユーザーの指摘「開示で牌が手で隠れて見えない」）。
# FREEZE＝もとの時刻（②開示のあと・③回収のあと・④副露のあと）。その間 PAUSE 秒は牌を止め、手だけ手前へ引き、カメラが牌に寄る
FREEZE = (2.0, 3.8, 5.0); PAUSE = .7
if SCENE == "kan":   # ②開示・③副露・④カンドラ・⑤嶺上牌 のあとに間
    FREEZE = (2.0, 2.6, 3.55, 4.5, 5.9); ANIM_DUR = 8.6 + 5 * PAUSE      # ②開示は「4枚を表向きに倒す → 外側2枚を裏返す」の2段（2026-11-14 ユーザーの指定）
S2T = {"daiminkan": ((2.1, 3.8, 5.0, 6.1, 7.5), 10.4), "kakan": ((2.4, 3.5, 4.9), 7.8), "riichi": ((2.9, 4.1, 10.1, 12.8), 13.5),
       "tsumo": ((2.9, 4.4), 7.4), "ron": ((2.4, 3.2), 8.6), "dahai": ((2.9, 4.4, 5.8, 8.1), 9.0), "furiten": ((1.5, 2.4, 4.2, 8.0), 8.8), "furiten2": ((1.5, 2.9, 4.3, 8.3, 9.7), 12.6), "furiten3": ((1.5, 2.9, 7.4, 10.1, 13.9), 14.7),      # ツモ・ロンは最後に点棒の支払い（2026-11-16）
       "ryukyoku": ((2.4, 5.9, 8.1), 9.1)}      # 場面ごとの、間を入れる時刻と、もとの動きの長さ
if S2: FREEZE = S2T[SCENE][0]; ANIM_DUR = S2T[SCENE][1] + len(FREEZE) * PAUSE
SOFT = .1      # 間の前後で、なめらかに止まる・動き出す（秒）。急に止めると、手が途中でかくっと止まって見えた
def warp(t):
    """実際の時刻 → もとの動きの時刻（間のあいだは進まない。間の前後 SOFT 秒で、ゆるやかに止まり、ゆるやかに動き出す）"""
    for f in FREEZE:
        if t <= f - SOFT: return t
        if t <= f + SOFT: x = t - f + SOFT; return f - SOFT + x - x * x / (4 * SOFT)
        if t <= f + PAUSE - SOFT: return f
        if t <= f + PAUSE + SOFT: x = t - f - PAUSE + SOFT; return f + x * x / (4 * SOFT)
        t -= PAUSE
    return t
K_IN, K_OUT = .42, .45      # 間でカメラが寄る・引く秒数（前は .22・.35。速すぎて目が追いにくかった。止めるコマ＝間の始まりから .5秒 より前に寄り終える）
def pause_k(t, n):
    """n番目の間で、手がどいている度合い（0〜1）"""
    a = FREEZE[n] + n * PAUSE
    return seg(t, a, a + K_IN) - seg(t, a + PAUSE - .05, a + PAUSE - .05 + K_OUT)
# 手順の区切り（秒）: ①声 0〜1.5 ②晒す 1.5〜2.1 ③取る 2.1〜3.8 ④右端に並べる 3.8〜5.0 ⑤切る 5.0〜6.6
def anim_setup():
    bpy.context.view_layer.update()
    if "called" in NAMED and SCENE in ("chi", "pon"):
        c = NAMED["called"]; mw = c.matrix_world.copy(); c.parent = None; c.matrix_world = mw     # 上家の河の六萬を、卓の座標で動かせるように
    if S2:       # ほかの席の牌も卓の座標で動かす。向きは (rx, 0, rz＋席×90度) と決めておく（行列から戻すと、角度が別の組み合わせになって、途中の回り方が変わる）
        def to_world(o, seat):
            l = Vector(o.location); a = seat * math.pi / 2; e = o.rotation_euler
            o.parent = None; o.location = (l.x * math.cos(a) - l.y * math.sin(a), l.x * math.sin(a) + l.y * math.cos(a), l.z); o.rotation_euler = (e.x, e.y, e.z + a)
        if "called" in NAMED: to_world(NAMED["called"], CALL_SEAT)
        if "haitei" in NAMED: to_world(NAMED["haitei"], 1)      # 流局の海底牌（下家の山）を、卓の座標で動かせるように
        for (s_, _), nm_ in FU_OTHER.items(): to_world(NAMED[nm_], s_)
        if "next" in NAMED: to_world(NAMED["next"], NAMED["next"].parent.name and int(NAMED["next"].parent.name[-1]))
        if "next2" in NAMED: to_world(NAMED["next2"], NAMED["next2"].parent.name and int(NAMED["next2"].parent.name[-1]))
        for i_ in (1, 2, 3):
            for k_ in range(13): to_world(NAMED[f"h{i_}k{k_}"], i_)
        s2_sticks()
    for k_, o_ in NAMED.items():       # 動かす牌の、はじめの位置と向きを覚えておく
        o_["p0"] = list(o_.location); o_["r0"] = list(o_.rotation_euler)
    cd = bpy.data.cameras.new("anim"); cd.clip_start = .01; o = bpy.data.objects.new("cam_anim", cd); add(o); sc.camera = o
    return o
def hand_path(t, keys):
    """右手の道すじ（時刻→位置）。途中は少し持ち上げて動かす"""
    w = Vector(keys[-1][1])
    for (ta, pa), (tb, pb) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            k = seg(t, ta, tb); d = (Vector(pb) - Vector(pa)).length
            return lerp(pa, pb, k) + Vector((0, 0, min(.07, d * .3) * math.sin(math.pi * k)))
    return w

def cam_pose(t, tr, cam, px, focus, pk, views=None):
    """カメラ: 肩ごし → 左肩の上から卓 → 最後は右の隅に寄る。間のあいだは focus の牌の真上へ"""
    c0 = (Vector(CAM["mid"][0]), Vector(CAM["mid"][1]), 38.0)
    c1 = (Vector((.36 + px * .5, -.64, 1.40)), Vector((.02 + px, -.22, .77)), 33.0)      # 右肩の上から（最初からこの画角。左右に振らない＝2026-11-26 ユーザーの指定）
    c2 = (Vector((.26, -.60, 1.12)), Vector((.10, -.32, .78)), 30.0)      # 最後は、右の角の晒した牌と手牌が両方入る所（2026-11-25 ユーザーの指定。前は隅に寄りすぎて手牌が見えなかった）
    ka = 1.0 if SCENE in CLIPS else seg(t, .05, 1.45); kb = seg(t, ANIM_END - 1.0, ANIM_END)
    if views is None: views = [(ANIM_END - 1.0, ANIM_END) + c2]      # 途中で画角を変える（時刻a〜b・位置・見る点・レンズ）。無ければ、最後に右の隅へ
    loc = c0[0].lerp(c1[0], ka); tgt = c0[1].lerp(c1[1], ka); lens = c0[2] + (c1[2] - c0[2]) * ka
    for (a_, b_, vl, vt, vz) in views:
        kv = seg(t, a_, b_); loc = loc.lerp(Vector(vl), kv); tgt = tgt.lerp(Vector(vt), kv); lens += (vz - lens) * kv
    cam.data.lens = lens
    for n in range(len(focus)):
        fp, off, fz = focus[n] if isinstance(focus[n], tuple) else (focus[n], Vector((-.02, -.17, .50)), 50)
        loc = loc.lerp(fp + off, pk[n]); tgt = tgt.lerp(fp, pk[n])
        cam.data.lens += (fz - cam.data.lens) * pk[n]
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    CAMST[:] = [loc, tgt, cam.data.lens]
CAMST = []
def project(p, W_=1080, H_=1920):
    """卓の座標 → 画面（1080×1920）の場所。カメラの式そのもの（Blender が無くても計算できる）"""
    loc, tgt, lens = CAMST; f = (tgt - loc).normalized()
    rx, ry = f.y, -f.x; n_ = math.hypot(rx, ry); R_ = Vector((rx / n_, ry / n_, 0))
    U = Vector((R_.y * f.z - R_.z * f.y, R_.z * f.x - R_.x * f.z, R_.x * f.y - R_.y * f.x))
    d = Vector(p) - loc; dot = lambda a, b: a.x * b.x + a.y * b.y + a.z * b.z
    z = dot(d, f); k = lens / 36 * H_ / z
    return (W_ / 2 + dot(d, R_) * k, H_ / 2 - dot(d, U) * k)
def tile_corners(o, face=False):
    """牌の8つの角（卓の座標）。face=True なら、カメラから見える大きな面（表か裏）の4つの角だけ。
    印の囲みは面だけで作る（側面まで入れると、河の横向きの牌や奥の牌で、となりの牌まで囲んだ＝2026-11-27 ユーザーの指摘）"""
    if face:
        cs = [tile_corners_z(o, z) for z in (0, TT)]
        ce = [sum(c, Vector()) / 4 for c in cs]
        if abs(ce[0].z - ce[1].z) > TT * .5: return cs[0] if ce[0].z > ce[1].z else cs[1]      # 寝ている牌は上の面（カメラで選ぶと、別のカメラを見て下の面を選び、囲みが下へずれた）
        cl = CAMST[0] if CAMST else bpy.context.scene.camera.matrix_world.translation      # 立っている牌は、カメラに近い面
        return min(cs, key=lambda c: (sum(c, Vector()) / 4 - Vector(cl)).length)
    return tile_corners_z(o, 0) + tile_corners_z(o, TT)
def tile_corners_z(o, zz):
    rx, ry, rz = o.rotation_euler; out = []
    for x in (-TW / 2, TW / 2):
        for y in (-TL / 2, TL / 2):
            for z in (zz,):
                a, b, c = x, y, z
                b, c = b * math.cos(rx) - c * math.sin(rx), b * math.sin(rx) + c * math.cos(rx)
                a, c = a * math.cos(ry) + c * math.sin(ry), -a * math.sin(ry) + c * math.cos(ry)
                a, b = a * math.cos(rz) - b * math.sin(rz), a * math.sin(rz) + b * math.cos(rz)
                out.append(Vector(o.location) + Vector((a, b, c)))
    return out
MARK_GROUPS = {"hand5": lambda: [f"hk{k}" for k in range(len(HANDS[0]) - 5, len(HANDS[0]))], "meld": lambda: ["meld0", "meld1", "meld2"]}
def marks_at(t):
    """いまのコマで、囲む牌が画面のどこにあるか {名前: [左, 上, 右, 下]}。動いている途中の牌は出さない（anim_pose のあとに呼ぶ）"""
    w = warp(t); out = {}
    for nm in ["hand5", "meld", "fu7", "called", "o1", "o2", "o3", "o4", "o5", "o6", "next", "next2", "rk", "bou"]:
        ns = MARK_GROUPS[nm]() if nm in MARK_GROUPS else [nm]
        if any(n not in NAMED or NAMED[n].hide_render for n in ns): continue
        if nm not in ("fu7",) and nm not in MARK_GROUPS and nm in S2C["mv"] and w < S2C["mv"][nm][-1][1] - .02: continue
        if nm in ("next", "next2") and nm not in S2C["mv"]: continue
        ps = [project(q) for n in ns for q in (tile_corners(NAMED[n], True) if n != "bou" else [Vector(NAMED[n].location) + Vector((x, y, 0)) for x in (-.033, .033) for y in (-.004, .004)])]
        out[nm] = [round(min(p[0] for p in ps)), round(min(p[1] for p in ps)), round(max(p[0] for p in ps)), round(max(p[1] for p in ps))]
    return out

ANIM_END = 7.8 if SCENE in ("chi", "pon") else 8.5      # もとの時刻で、最後に右の隅へ寄り終える時
if SCENE == "daiminkan": ANIM_END = 10.2
if SCENE == "kakan": ANIM_END = 7.6

def anim_pose_kan(t, cam):
    """暗槓: ①発声 → ②開示（4枚を倒し、両端の2枚を伏せる）→ ③副露（右の隅へ）→ ④カンドラをめくる → ⑤嶺上牌を取る → ⑥打牌"""
    tr = t; t = warp(t)
    if "next" in NAMED: hide_tree(NAMED["next"], True)      # ①の前にツモった牌（scene.py の draw_pose）
    Z = TOP + .0005
    K = [NAMED[f"hk{k}"] for k in range(10, 14)]
    LY = HY + TL / 2
    E = [MR - TW / 2 - (3 - j) * (TW + .001) for j in range(4)]       # 右の角
    # ② 開示: まず4枚とも表向きに倒して見せる（1.5〜2.0）→ そのあと両端の2枚を、長い辺を軸に裏返す（2.05〜2.55）（2026-11-14 ユーザーの指定）
    k2 = seg(t, 1.5, 2.0); kf = seg(t, 2.05, 2.55); k3 = seg(t, 2.8, 3.5)
    # 倒す4枚は、手牌から少し離す（2026-11-25 ユーザーの指定「他の手牌の真横なので少し空ける」）。裏返すのは、make_clip.py が「外側の2枚を裏返します」の声まで止めて待つ
    for j, o in enumerate(K):
        x = o["p0"][0]; down = j in (0, 3)                    # 両端の2枚は伏せる
        f_ = kf if down else 0.0
        o.rotation_euler = (math.radians(90) * (1 - k2), math.pi * f_, 0)
        th = math.pi * f_      # 牌の真ん中を軸に回す（底の角を軸にすると、となりの牌にめりこんで卓に沈んだ）
        o.location = lerp((x, HY + TT, Z + TL / 2), (x + .022, LY, Z), k2) + Vector((-TT / 2 * math.sin(th), 0, .03 * math.sin(math.pi * k2) + TT / 2 * (1 - math.cos(th)) + .02 * math.sin(th))) + Vector((E[j] - x - .022, MY - LY, 0)) * k3
    # ④ カンドラ（ドラ表示牌の左となりの上段をめくる）
    kd = NAMED["kandora"]; k4 = seg(t, 3.9, 4.5); dx = Vector(kd["p0"])
    kd.rotation_euler = (math.radians(180) * (1 - k4), 0, 0)
    kd.location = dx + Vector((0, 0, -TT * k4 + .025 * math.sin(math.pi * k4)))
    # ⑤ 嶺上牌（王牌の端＝割れ目のとなりの幢の上段）を取って、手牌の右に立てる
    rs = NAMED["rinshan11"]; k5 = seg(t, 5.0, 5.9); r0 = Vector(rs["p0"])
    xr = NAMED["hk9"]["p0"][0] + HP + .012
    rs.rotation_euler = (math.radians(180 - 90 * k5), 0, 0)
    rs.location = lerp(r0, (xr, HY + TT, Z + TL / 2), k5) + Vector((0, 0, .012 * math.sin(math.pi * k5)))      # 低く運ぶ（大明槓・加槓とそろえる＝2026-11-28 ユーザーの指定）
    # ⑥ 打牌（六索を河の4枚目へ）
    d6 = NAMED["hk9"]; k6 = seg(t, 6.5, 7.3); s0 = Vector(d6["p0"]); dst = (RX0 + 3 * RP, RY, Z)
    d6.rotation_euler = (math.radians(90) * (1 - seg(t, 6.7, 7.2)), 0, 0)
    d6.location = lerp(s0, dst, k6) + Vector((0, 0, .06 * math.sin(math.pi * k6)))
    # 右手
    A = ARMS[0]["R"]; R = A["rest"]; hz = TOP + TL + .012
    kx = sum(o["p0"][0] for o in K) / 4
    KD = (dx.x + .075, dx.y - .05, hz - .004)      # カンドラをめくるときの手は、牌の右どなり（真上に置くと、めくった牌が手の中を通った＝2026-11-14 ユーザーの指摘）
    keys = [(0.0, R), (1.0, R), (1.5, (kx, HY + .01, hz + .02)), (2.0, (kx, LY, hz)), (2.8, (kx, LY, hz)), (3.5, ((E[1] + E[2]) / 2, MY, hz)),
            (3.9, KD), (4.5, KD), (5.0, (r0.x + .05, r0.y - .02, hz)), (5.9, (xr + .05, HY - .02, hz + .01)), (6.1, R), (6.2, R),
            (6.5, (s0.x, HY + .01, hz + .02)), (7.3, (dst[0], dst[1], hz)), (7.7, R), (ANIM_DUR, R)]      # ⑥の止める絵までに腕を戻す
    w = hand_path(t, keys) + Vector((.004, -.026 * TS, 0)) * (seg(t, 1.0, 1.5) - seg(t, 7.3, 7.7))
    pk = [pause_k(tr, n) for n in range(len(FREEZE))]
    # ②開示は、表向きに倒した所（間0）から裏返し終わる所（間1）まで、ずっと寄ったまま見せる（間ごとに寄ったり引いたりしない）
    a0, a1 = FREEZE[0], FREEZE[1] + PAUSE
    pk = [seg(tr, a0, a0 + K_IN) - seg(tr, a1 + PAUSE - .05, a1 + PAUSE - .05 + K_OUT), 0.0] + pk[2:]
    w = w + Vector((.085, -.085, .03)) * max(pk)
    pose_body(ARMS[0], w)
    px = .03 + .14 * seg(t, 2.8, 3.5) - .02 * seg(t, 3.6, 3.9) - .08 * seg(t, 5.9, 6.5)
    focus = [Vector((kx, LY, .77)), Vector((kx, LY, .77)), Vector(((E[1] + E[2]) / 2, MY, .77)), Vector((dx.x - .01, dx.y, .77)), Vector((xr - .03, HY, .77))]
    cam_pose(t, tr, cam, px, focus, pk)

# ---------------- 台本で動かす場面（大明槓・加槓・リーチ・ツモ・ロン・流局）----------------
# 牌は「いつからいつまでに、どこへ・どの向きに」の並びで動かす。右手は道すじ、カメラは cam_pose。ほかの席の人の腕も動かせる
STAND, LIE, DOWN = (math.pi / 2, 0, 0), (0, 0, 0), (math.pi, 0, 0)
def seat_w(i, p):
    """席 i の座標 → 卓の座標"""
    a = i * math.pi / 2; x, y, z = p
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)
def seat_r(i, rot):
    return (rot[0], rot[1], rot[2] + i * math.pi / 2)
def s2_sticks():
    """点棒。カラーの点棒（2026-11-16 ユーザーの指定。色と点の模様はサイトの道具図鑑と同じ tools/table_art.py の tenbo_color）:
    100＝白に灰色の点8つ・500＝緑に白い点5つ・1,000＝青に白い点1つ・5,000＝黄に白い点（1つ＋まわりに4つ）。リーチの供託・流局のノーテン罰符・ツモとロンの支払いで使う"""
    COL = {100: ("#F2F2EE", "#9EA3A3"), 500: ("#16A05A", "#FFFFFF"), 1000: ("#1F6FD1", "#FFFFFF"), 5000: ("#F5C400", "#FFFFFF")}
    def stick(name, kind):
        body, dc = COL[kind]
        o = box(name, (.066, .0075, .0045), (0, -.6, TOP - .05), mat(f"stick{kind}", body, .3), bevel=.0012)
        dm = mat(f"stickdot{kind}", dc, .4)
        if kind == 1000: sphere(name + "d", .0024, (0, 0, .0018), dm, (1, 1, .4), o)
        elif kind == 5000:
            sphere(name + "d", .0021, (0, 0, .0018), dm, (1, 1, .4), o)
            for k, (dx, dy) in enumerate(((-.0042, -.0019), (-.0042, .0019), (.0042, -.0019), (.0042, .0019))):
                sphere(f"{name}d{k}", .0011, (dx, dy, .0018), dm, (1, 1, .4), o)
        elif kind == 100:
            for k in range(8): sphere(f"{name}d{k}", .0009, ((k % 4 - 1.5) * .0034, (k // 4 - .5) * .0026, .0018), dm, (1, 1, .4), o)
        else:
            for k in range(5): sphere(f"{name}d{k}", .0012, ((k - 2) * .0045, 0, .0018), dm, (1, 1, .4), o)
        NAMED[name] = o
    if SCENE in ("riichi", "furiten3"): stick("bou", 1000)
    if SCENE == "tsumo":      # ツモの支払い: ドラ1で1000・2000（2026-11-18 ユーザーの指定）＝親（上家）が1,000点棒2本・子（下家・対面）が1,000点棒1本ずつ（自分は南家・親は上家＝2026-11-27）
        stick("pay2", 1000); stick("pay3b", 1000); stick("pay1", 1000); stick("pay3", 1000)
    if SCENE == "ron":        # ロンの支払い（2026-11-16 ユーザーの指定）: 下家が5,000点棒で払い、自分が1,000点棒1本と100点棒1本で返す
        stick("pay5k", 5000); stick("ret1k", 1000); stick("ret100", 100)
    if SCENE == "ryukyoku":
        for g in ("a", "b"): stick("bou1" + g, 1000); stick("bou5" + g, 500)
def pay_stick(mv, arms, show, giver, nm, t0, dst0, hz, far=False):
    """点棒を払う。giver の前（席の座標 (0, -.262)）に出して、手で自分（席0）の前の dst0 へ送る。
    far＝向かいの席: 手は卓の真ん中の手前までのばし、点棒はそこから卓の上をすべらせる"""
    Z = TOP + .0005
    st = seat_w(giver, (0, -.262, Z))
    NAMED[nm]["p0"] = list(st); NAMED[nm]["r0"] = list(seat_r(giver, LIE)); show[nm] = t0 - .3
    Ri = Vector(ARMS[giver]["R"]["rest"]); DUR = ANIM_DUR
    if far:
        mid = seat_w(giver, (0, -.16, Z))
        mv[nm] = [(t0, t0 + .5, mid, seat_r(giver, LIE), 0), (t0 + .5, t0 + 1.0, (dst0[0], dst0[1], Z), LIE, .01)]
        arms[giver] = [(0, Ri), (t0 - .4, Ri), (t0, (0, -.262, hz)), (t0 + .5, (0, -.16, hz)), (t0 + 1.0, Ri), (DUR, Ri)]
    else:
        mv[nm] = [(t0, t0 + .8, (dst0[0], dst0[1], Z), LIE, .03)]
        lx = .15 if giver == 3 else -.15      # 受け取る人（席0）は、下家から見て左どなり・上家から見て右どなり
        arms[giver] = [(0, Ri), (t0 - .4, Ri), (t0, (0, -.29, hz)), (t0 + .8, (lx, -.30, hz)), (t0 + 1.3, Ri), (DUR, Ri)]
S2C = {}
def hide_tree(o, v=True):
    o.hide_render = v
    for c in o.children: hide_tree(c, v)
def s2_build():
    """場面ごとの台本（動かす牌・手の道すじ・カメラ）を作る。牌のはじめの位置を使うので、anim_setup のあとに1回だけ"""
    Z = TOP + .0005; LY = HY + TL / 2; hz = TOP + TL + .012
    R = Vector(ARMS[0]["R"]["rest"]); DUR = ANIM_DUR
    P = lambda n: Vector(NAMED[n]["p0"])
    A = lambda x, y, dz=0.0: (x + .004, y - .026 * TS, hz + dz)            # 手は牌の手前がわに置く（牌の絵が隠れないように）
    n0 = len(RIVERS[0])
    slot = lambda k: (RX0 + (k % 6) * RP, RY + RIVER_DY - (k // 6) * RIVER_PITCH, Z)
    mv, arms, focus, views, show = {}, {}, [], None, {}; arms_l = {}
    px = lambda t: .03
    hand = [f"hk{k}" for k in range(len(HANDS[0]))]
    xc = (P("hk0").x + P(hand[-1]).x) / 2
    OVER = lambda cx, w=0.0: (Vector((cx, -.16, .77)), Vector((0, -.20, .95 + w)), 36)       # 手牌の全部を上から（倒した手牌を読ませる）
    pre = dict(lift=[], call=False, cam2=None)
    if SCENE == "daiminkan":
        B0 = HX0 + 9 * HP + TW / 2 + .028
        E = [B0 + TW / 2 + j * (TW + .001) for j in range(3)]; E3 = E[2] + TW / 2 + .001 + TL / 2      # 倒した3枚と、その右に横向きの1枚（下家から＝右）
        DXm = (MR - TL / 2) - E3; DYm = MY - LY; ys = LY - TL / 2 + TW / 2
        for j in range(3): mv[f"hk{10 + j}"] = [(1.5, 2.1, (E[j], LY, Z), LIE, .03), (4.45, 5.0, (E[j] + DXm, MY, Z), LIE, 0)]
        c = P("called"); rc = NAMED["called"]["r0"]
        mv["called"] = [(2.9, 3.8, (E3, ys, Z), rc, .05), (4.45, 5.0, (E3 + DXm, ys + DYm, Z), rc, 0)]      # 河から、そのまま暗刻の右へ      # ③は手前に置いて手をどけ、④で押して付ける（2026-11-25 ユーザーの指摘）
        kd = P("kandora"); mv["kandora"] = [(5.5, 6.1, (kd.x, kd.y, kd.z - TT), LIE, .025)]
        rs = P("rinshan11"); xr = P("hk9").x + HP + .012; dst = slot(n0)
        mv["rinshan11"] = [(6.6, 7.5, (xr, HY + TT, Z + TL / 2), STAND, .012), (8.1, 8.9, dst, LIE, .06)]      # 嶺上牌は低く運ぶ（高く弧を描くと、上にある手を貫通した＝2026-11-28 ユーザーの指摘）
        kx = P("hk11").x
        arms[0] = [(0, R), (1.0, R), (1.5, A(kx, HY + .01, .02)), (2.1, A(E[1], LY)), (2.9, A(c.x, c.y)), (3.8, A(E3, ys)), (4.2, (E3 + .07, ys - .12, hz + .05)), (4.45, A(E[1], LY)), (5.0, A(E[1] + DXm, MY)),
                   (5.5, (kd.x + .075, kd.y - .05, hz - .004)), (6.1, (kd.x + .075, kd.y - .05, hz - .004)), (6.6, (rs.x + .05, rs.y - .02, hz)), (7.5, (xr + .05, HY - .02, hz + .01)), (7.8, (xr + .05, HY - .02, hz + .01)), (8.1, A(xr, HY + .01, .02)), (8.9, A(dst[0], dst[1])), (9.3, R), (DUR, R)]      # 嶺上牌は右手前を持つ（真上だと、起こした牌が手を貫通した＝2026-11-28 ユーザーの指摘。暗槓と同じ）      # ⑦の止める絵までに腕を戻す
        px = lambda t: .03 - .05 * (seg(t, 2.2, 2.9) - seg(t, 3.1, 3.8)) + .13 * seg(t, 4.2, 5.0) - .11 * seg(t, 5.2, 5.6) - .04 * seg(t, 7.6, 8.1)
        focus = [Vector((E[1], LY, .77)), Vector(((E[1] + E3) / 2, LY, .77)), Vector(((E[1] + E3) / 2 + DXm, MY, .77)), Vector((kd.x - .01, kd.y, .77)), Vector((xr - .03, HY, .77))]
        pre = dict(lift=["hk10", "hk11", "hk12"], call=True, cam2=None)
    elif SCENE == "kakan":
        m0 = P("meld0"); top = (m0.x, m0.y + TW + .001, Z)                       # ポンの横向きの牌の、卓の中央がわに重ねる
        mv["hk10"] = [(1.5, 2.4, top, (0, 0, -math.pi / 2), .05)]
        kd = P("kandora"); mv["kandora"] = [(2.9, 3.5, (kd.x, kd.y, kd.z - TT), LIE, .025)]
        rs = P("rinshan11"); t10 = P("hk10"); dst = slot(n0)
        mv["rinshan11"] = [(4.0, 4.9, tuple(t10), STAND, .012), (5.5, 6.3, dst, LIE, .06)]      # 嶺上牌は低く運ぶ（大明槓と同じ）
        arms[0] = [(0, R), (1.0, R), (1.5, A(t10.x, HY + .01, .02)), (2.4, A(top[0], top[1])), (2.9, (kd.x + .075, kd.y - .05, hz - .004)), (3.5, (kd.x + .075, kd.y - .05, hz - .004)), (4.0, (rs.x + .05, rs.y - .02, hz)),
                   (4.9, (t10.x + .05, HY - .02, hz + .01)), (5.2, (t10.x + .05, HY - .02, hz + .01)), (5.5, A(t10.x, HY + .01, .02)), (6.3, A(dst[0], dst[1])), (6.75, R), (DUR, R)]      # ⑤の止める絵までに腕を戻す
        px = lambda t: .03 + .16 * (seg(t, 1.5, 2.4) - seg(t, 2.6, 2.9))
        focus = [Vector((m0.x + .012, m0.y + TW / 2, .77)), Vector((kd.x - .01, kd.y, .77)), Vector((t10.x - .03, HY, .77))]
        pre = dict(lift=["hk10"], call=False, cam2=(Vector((MR - .08, -.6, 1.05)), Vector((MR - .08, MY, .78)), 36.0))
    elif SCENE == "riichi":
        s = slot(n0); sx_, sy_ = s[0] + (TL - TW) / 2, s[1] - TL / 2 + TW / 2       # 横向きに切る（リーチの宣言牌）
        t12, t13 = P("hk12"), P("hk13")
        mv["hk12"] = [(1.5, 2.4, (sx_, sy_, Z), (0, 0, math.pi / 2), .06)]
        by = -.05                                                                     # 千点棒は、卓の真ん中の四角い台（console）の上の、自分の側に横向きで（2026-11-14 ユーザーの指定）
        NAMED["bou"]["p0"] = [.27, -.41, TOP + .01]; NAMED["bou"]["r0"] = [0, 0, 0]; show["bou"] = 2.9
        mv["bou"] = [(3.2, 4.1, (0, by, TOP + .012 + .0023), LIE, .05)]               # 台の上面（TOP+.012）に乗せる
        # 宣言牌を切ったら、ツモった八索を七索のとなりへ理牌（九萬2枚を右へずらす。2026-11-28 ユーザーの指定）
        t10, t11 = P("hk10"), P("hk11")
        mv["hk11"] = [(2.45, 2.6, tuple(t12), STAND, 0)]; mv["hk10"] = [(2.5, 2.65, tuple(t11), STAND, 0)]
        mv["hk13"] = [(2.55, 2.95, (t10.x, t10.y, t10.z + .0), STAND, .03)]
        # ②で切ったら、止める前に腕を戻す（2026-11-25 ユーザーの指摘「打牌のあと腕が残る」）。千点棒からあとは .3秒ずつ後ろへ
        # ④ 全員が打牌（下家・対面・上家）→ 自分がアガリ牌（六筒）をツモって手牌の右に立てる → 両手で倒す（2026-11-25 ユーザーの指定）
        for sn_, seat_, t0_ in (("o1", 1, 5.8), ("o2", 2, 6.4), ("o3", 3, 7.0)):
            c_ = P(sn_); q_ = seat_ * math.pi / 2
            NAMED[sn_]["p0"] = list(seat_w(seat_, (0, -.30, Z))); show[sn_] = t0_ - .1
            mv[sn_] = [(t0_, t0_ + .5, tuple(c_), NAMED[sn_]["r0"], .03)]
            lx_, ly_ = c_.x * math.cos(q_) + c_.y * math.sin(q_), -c_.x * math.sin(q_) + c_.y * math.cos(q_)
            Ri_ = Vector(ARMS[seat_]["R"]["rest"])
            arms[seat_] = [(0, Ri_), (t0_ - .4, Ri_), (t0_, (0, -.30, hz)), (t0_ + .5, (lx_, ly_ - .02, hz)), (t0_ + .9, Ri_), (DUR, Ri_)]
        n2 = P("next2"); xt = t12.x + HP + .03; ST = (xt, t12.y, t12.z)
        S_ = (math.pi / 2, 0, 2 * math.pi) if NAMED["next2"]["r0"][2] > math.pi else STAND
        # ツモったら手を戻して見せる → 「ツモ」と同時にアガリ牌だけ倒す → 両手で手牌を倒す（2026-11-27 ユーザーの指定）
        mv["next2"] = [(7.6, 8.3, ST, S_, .06), (8.6, 8.9, (xt, LY, Z), (0, 0, S_[2]), .015)]
        for k_, nm_ in enumerate([f"hk{k}" for k in range(10)] + ["hk13", "hk10", "hk11"]):      # 理牌したあとの並び
            mv[nm_] = mv.get(nm_, []) + [(9.55, 10.05, (P(f"hk{k_}").x, LY, Z), LIE, .015)]
        # ⑤ 裏ドラ（2026-11-26 ユーザーの指定）: ドラ表示牌（表）と、その下の牌（裏のまま）を、手牌の右の卓の上に並べる → 下の牌を手で表にめくる
        dr_ = P("dora"); ur = P("ura"); bx = xt + .075; by_ = LY
        # 表ドラ（表）と裏ドラ（裏）を、同じ高さで横に並べて手牌の右へ → 手を戻して見せる → 裏ドラを表に返す（2026-11-27 ユーザーの指定）
        # 表ドラが左・裏ドラが右（2026-11-28 ユーザーの指定）
        mv["dora"] = [(10.5, 11.2, (bx, by_, Z), LIE, .04)]
        mv["ura"] = [(10.5, 11.2, (bx + TW + .006, by_, Z + TT), DOWN, .04), (11.8, 12.3, (bx + TW + .006, by_, Z), LIE, .02)]      # 手は右に .075 離し、低く返す（.045 の弧・.045 の手では、返す牌が手を貫通した＝2026-11-28 ユーザーの指摘）
        xl, xr = P("hk0").x - .006, P("hk12").x + .006; L0 = Vector(ARMS[0]["L"]["rest"])
        SIDE = (bx + TW + .006 + .075, by_ - .02, hz - .004)      # めくるときの手は、裏ドラの右どなり（左は表ドラ）（真上に置くと、めくった牌が手を通る）
        VIS = (xt + .10, HY - .10, hz)      # ツモ牌を見せるときの右手（いつもの位置だと、牌の右に重なった）
        arms[0] = [(0, R), (1.0, R), (1.5, A(t12.x, HY + .01, .02)), (2.4, A(sx_, sy_)), (2.5, A(t13.x, HY + .01, .02)), (2.95, A(t10.x, HY + .01, .02)), (3.1, R), (3.2, (.27, -.41, hz)), (4.1, A(0, by)),
                   (4.5, R), (7.3, R), (7.6, A(n2.x, n2.y, .02)), (8.3, A(xt, HY + .01, .02)), (8.45, VIS), (8.5, VIS), (8.6, A(xt, HY - .01, .02)), (8.9, A(xt, LY)), (9.15, R), (9.25, R), (9.5, A(xr, HY - .01, .02)), (10.05, A(xr, LY)),
                   (10.12, A(dr_.x, dr_.y - .01, .02)), (10.5, A(dr_.x, dr_.y - .01, .02)), (11.2, A(bx + TW / 2, by_ - .02, .02)), (11.5, R), (11.6, R), (11.8, SIDE), (12.3, SIDE), (12.45, (SIDE[0], SIDE[1] - .10, SIDE[2] + .03)), (12.7, R), (DUR, R)]
        arms_l[0] = [(0, L0), (9.1, L0), (9.5, A(xl, HY - .01, .02)), (10.05, A(xl, LY)), (10.4, L0), (DUR, L0)]      # アガリ牌を倒したら右手を戻して止め（手牌に手がかからない）、「そのあと」で両手を出す（2026-11-28 ユーザーの指定）
        BOARD = (Vector((0, -.10, .77)), Vector((0, -.30, .98)), 31)      # 頭より前・上から（頭の中に入って真っ黒になった）      # ④ 4人の河と自分の手牌（全員の打牌が見える）
        URA = (Vector((bx - .05, by_ + .01, .77)), Vector((-.16, -.26, .50)), 30)      # 手牌と、右の2枚（腕にかくれない引き）      # ⑤ 手牌の右の2枚（自分の選手の右前から）
        cxh = (P("hk0").x + xt) / 2
        HANDR = (Vector((cxh + .012, HY + .10, .78)), Vector((0, -.44, .32)), 22.5)      # ツモ〜倒すまでは自分の目の高さから手牌の正面（頭と胴は消す）。上からだと手牌が小さく、アガリ牌が読めなかった（2026-11-27）
        focus = [Vector((sx_, sy_, .77)), BOARD, HANDR, URA]      # ③の間は上からの画角（点棒を出したら、斜めからそのまま上へ＝2026-11-28 ユーザーの指定）
        views = [(4.1, 4.15, tuple(BOARD[0] + BOARD[1]), tuple(BOARD[0]), BOARD[2]),
                 (7.15, 7.5, tuple(HANDR[0] + HANDR[1]), tuple(HANDR[0]), HANDR[2]),
                 (10.1, 10.5, tuple(URA[0] + URA[1]), tuple(URA[0]), URA[2]),
                 (12.9, 13.5, (0, -.40, 2.0), (0, .06, .77), 30.0)]      # まとめのあいだは引いて、千点棒・河・倒した手牌・裏ドラ
        pre = dict(lift=["hk3", "hk4"], call=False, cam2=None)
    elif SCENE == "tsumo":
        nx = P("next"); h12 = P("hk12"); xt = h12.x + HP + .03
        S_ = (math.pi / 2, 0, 2 * math.pi); L_ = (0, 0, 2 * math.pi)      # 左の山の牌は向きが席3（z＝270度）。360度へ回すと、90度だけ回って手前を向く
        # 山から取って、手牌の右に少し離して立てる（手牌には入れない）→ ③でほかの手牌と一緒に倒す（2026-11-25 ユーザーの指定「一度手牌に立ててから倒す」。前は表向きで置いていた）
        # ③ まずツモった牌を片手で倒して見せ（3.0〜3.4）、そのあと残りの手牌を両手で倒す（3.7〜4.4）（2026-11-25 ユーザーの指定）
        # ツモったら手を離して牌を見せ（②発声）→ ③ツモ牌を倒す → 手をどけて見せる → 両手で手牌を倒す（2026-11-26 ユーザーの指定）
        mv["next"] = [(2.0, 2.8, (xt, h12.y, h12.z), S_, .06), (3.25, 3.55, (xt, LY, Z), L_, .015)]
        for k in range(13): mv[f"hk{k}"] = [(3.85, 4.35, (P(f"hk{k}").x, LY, Z), LIE, .015)]
        xl, xr = P("hk0").x - .006, h12.x + .006; L0 = Vector(ARMS[0]["L"]["rest"])
        arms[0] = [(0, R), (1.4, R), (2.0, A(nx.x, nx.y, .02)), (2.8, A(xt, HY + .01, .02)), (3.0, R), (3.1, R), (3.25, A(xt, HY - .01, .02)), (3.55, A(xt, LY)), (3.7, R), (3.72, R), (3.85, A(xr, HY - .01, .02)), (4.35, A(xr, LY)), (4.9, R), (DUR, R)]      # 山へ手をのばすのは、カメラが肩の上を回りこんだあと（早いと、前に倒れた頭がカメラをふさぐ）
        arms_l[0] = [(0, L0), (3.45, L0), (3.85, A(xl, HY - .01, .02)), (4.35, A(xl, LY)), (4.9, L0), (DUR, L0)]
        px = lambda t: .03 + .10 * (seg(t, 1.5, 2.1) - seg(t, 3.0, 3.5))
        cxa = (P("hk0").x + xt) / 2
        FRONT = (Vector((cxa, -.22, .80)), Vector((0, -.28, .20)), 12.4)      # 自分の頭の前・下から手牌の正面（ツモと打牌と同じ画角。選手は消さない）
        focus = [FRONT, OVER(cxa, .03)]      # ①はツモ牌と手牌の左端まで全部、表が読める所から（2026-11-28 ユーザーの指摘。前は右がわだけ）
        WIDE = (Vector((0, .07, .77)), Vector((0, -.40, 1.62)), 38)
        RECV = (Vector((0, -.27, .77)), Vector((0, -.17, .62)), 30)       # 届いた点棒が読める所まで寄る（自分の前を上から）
        DV = (Vector((cxa, -.26, .77)), Vector((cxa, -.50, 1.42)), 30)      # 倒した手牌と、山のドラ表示牌（三萬）が両方大きく入る所（④申告で「ドラ1」と言う。2026-11-18 ユーザーの指定）
        views = [(3.5, 4.4, tuple(DV[1]), tuple(DV[0]), 30.0), (4.95, 5.75, tuple(WIDE[0] + WIDE[1]), tuple(WIDE[0]), 36.0),
                 (6.6, 7.2, tuple(RECV[0] + RECV[1]), tuple(RECV[0]), 30.0)]
        # 支払い: 下家（子）と上家（親）は1,000点棒を、自分のとなりまで手で送る。対面（子）は1,000点棒1本を、卓の上をすべらせて自分の前へ
        pay_stick(mv, arms, show, 1, "pay1", 5.3, (-.02, -.215), hz)      # 自分の前・山の手前（卓の真ん中寄り）に並べる。右に置くと山の残り・嶺上牌に重なった（2026-11-28 ユーザーの指摘）
        pay_stick(mv, arms, show, 2, "pay2", 5.4, (-.10, -.215), hz, far=True)
        pay_stick(mv, arms, show, 3, "pay3", 5.5, (-.18, -.215), hz)
        pay_stick(mv, arms, show, 3, "pay3b", 5.55, (-.18, -.223), hz)      # 親の2本目（1000・2000 の親の分＝2,000点）
        pre = dict(lift=["hk9", "hk10"], call=False, cam2=None)
    elif SCENE == "dahai":      # ツモと打牌（2026-11-16・2026-11-25 ユーザーの指摘で組み直し）
        h12 = P("hk12"); xt = h12.x + HP + .03; ST = (xt, h12.y, h12.z)                  # ツモった牌は、手牌の右に少し離して立てる
        nx = P("next"); nx2 = P("next2")
        S_ = (math.pi / 2, 0, 2 * math.pi); L_ = (0, 0, 2 * math.pi)      # 左の山の牌は向きが席3（z＝270度）。360度へ回すと、90度だけ回って手前を向く
        mv["next"] = [(2.0, 2.8, ST, S_, .06), (4.9, 5.6, tuple(P("hk8")), S_, .03)]      # ④ 三索のとなりに入れる
        mv["hk12"] = [(3.2, 3.75, slot(n0), LIE, .06)]                                  # ② 白を切る（河は6枚あるので2段目の1枚目）
        for k in range(8, 12): mv[f"hk{k}"] = [(4.8, 5.4, (P(f"hk{k}").x + HP, P(f"hk{k}").y, P(f"hk{k}").z), STAND, 0)]     # 入れる所をあける
        for sn_, seat_, t0_ in (("o1", 1, 5.83), ("o2", 2, 5.93), ("o3", 3, 6.03)):      # ⑤の前に、下家・対面・上家が1枚ずつ切る（自分の番がまた来る＝2026-11-27 ユーザーの指定「河の枚数を正しく」）
            c_ = P(sn_); q_ = seat_ * math.pi / 2
            NAMED[sn_]["p0"] = list(seat_w(seat_, (0, -.30, Z))); show[sn_] = t0_ - .05
            mv[sn_] = [(t0_, t0_ + .22, tuple(c_), NAMED[sn_]["r0"], .02)]
            lx_, ly_ = c_.x * math.cos(q_) + c_.y * math.sin(q_), -c_.x * math.sin(q_) + c_.y * math.cos(q_)
            Ri_ = Vector(ARMS[seat_]["R"]["rest"])
            arms[seat_] = [(0, Ri_), (t0_ - .12, Ri_), (t0_, (0, -.30, hz)), (t0_ + .22, (lx_, ly_ - .02, hz)), (t0_ + .4, Ri_), (DUR, Ri_)]
        mv["next2"] = [(6.2, 6.9, ST, S_, .06), (7.35, 7.95, slot(n0 + 1), L_, .06)]   # ⑤ 西をツモって、手を戻して見せてから切る（2026-11-27 ユーザーの指定）
        # 切ったあとは、止める前に手を戻す（切った所に腕が映りっぱなしだった。2026-11-25 ユーザーの指摘）
        arms[0] = [(0, R), (1.4, R), (2.0, A(nx.x, nx.y, .02)), (2.8, A(xt, HY + .01, .02)), (2.92, R), (3.0, R), (3.2, A(h12.x, HY + .01, .02)),
                   (3.75, A(slot(n0)[0], slot(n0)[1])), (3.95, R), (4.5, R), (4.9, A(xt, HY + .01, .02)), (5.6, A(P("hk8").x, HY + .01, .02)), (6.0, R),
                   (6.2, A(nx2.x, nx2.y, .02)), (6.9, A(xt, HY + .01, .02)), (7.05, R), (7.15, R), (7.35, A(xt, HY + .01, .02)), (7.95, A(slot(n0 + 1)[0], slot(n0 + 1)[1])), (8.08, R), (DUR, R)]      # ツモったら手を戻して、ツモった牌を見せる
        rv = (Vector((RX0 + 2.5 * RP, RY + RIVER_DY - .5 * RIVER_PITCH, .77)), Vector((-.01, -.17, .50)), 42)      # 河の2段が入る所
        # ①②は、手牌の全体（左の山の端・河も）が入る画角のまま（ツモった牌に寄らない。2026-11-25 ユーザーの指定）
        HV = (DAHAI_HAND[1], DAHAI_HAND[0] - DAHAI_HAND[1], DAHAI_HAND[2])      # 前置きと同じ画角（自分の選手の頭の上から。選手は消さない＝2026-11-27 ユーザーの指定）      # ①②は前置きと同じ、右うしろの高い所から（手牌・ツモった牌・河・山。2026-11-26 ユーザーの指定）
        focus = [HV, rv, HV, HV]      # ④理牌も手牌の全体（2026-11-26 ユーザーの指定）      # ④理牌は手牌を画面の下寄りに（真上からだと見出しのカードに隠れた）
        views = [(-1.0, -.5, tuple(HV[0] + HV[1]), tuple(HV[0]), HV[2])]      # はじめからこの画角（①の頭に、自分の選手の後ろ頭が大きく映っていた。2026-11-25 の試しで見た）
        pre = dict(lift=["hk12"], call=False, cam2=None)
    elif FU:    # フリテンの3本（2026-11-24）
        last_ = P(hand[-1]); xt = last_.x + HP + .03; nx = P("next")
        S_ = (math.pi / 2, 0, 2 * math.pi); L_ = (0, 0, 2 * math.pi)      # 左の山の牌は向きが席3（z＝270度）。360度へ回すと、90度だけ回って手前を向く
        def other_cut(nm, seat, t0, d=.6):
            """ほかの人が1枚切る（それまでは河に無い）。切った先の場所（卓の座標）を返す"""
            c = P(nm); q = seat * math.pi / 2
            NAMED[nm]["p0"] = list(seat_w(seat, (0, -.30, Z))); show[nm] = t0 - .1
            mv[nm] = [(t0, t0 + d, tuple(c), NAMED[nm]["r0"], .03)]
            lx, ly = c.x * math.cos(q) + c.y * math.sin(q), -c.x * math.sin(q) + c.y * math.cos(q)      # その席から見た河の場所
            Ri = Vector(ARMS[seat]["R"]["rest"]); ks = arms.get(seat, [(0, Ri), (DUR, Ri)])[:-1]
            arms[seat] = ks + [(t0 - .4, Ri), (t0, (0, -.30, hz)), (t0 + d, (lx, ly - .02, hz)), (t0 + d + .4, Ri), (DUR, Ri)]
            return c
        def agari(t_open):      # 両手で手牌の両端を持って倒す（t_open から .8秒）
            for k in range(len(HANDS[0])): mv[f"hk{k}"] = [(t_open, t_open + .8, (P(f"hk{k}").x, LY, Z), LIE, .015)]
            xl, xr = P("hk0").x - .006, P(hand[-1]).x + .006; L0 = Vector(ARMS[0]["L"]["rest"])
            arms[0] = arms[0][:-1] + [(t_open - .1, A(xr, HY - .01, .02)), (t_open + .8, A(xr, LY)), (t_open + 1.4, R), (DUR, R)]
            arms_l[0] = [(0, L0), (t_open - .5, L0), (t_open - .1, A(xl, HY - .01, .02)), (t_open + .8, A(xl, LY)), (t_open + 1.4, L0), (DUR, L0)]
        # 説明の動画は、卓全体を画面に収めたまま動かさず、大事な牌を囲む（2026-11-24 ユーザーの指定）。囲みと札は make_clip.py が marks.json を見てのせる
        TABLE = (Vector((0, .02, .77)), Vector((0, -.40, .92)), 31.0)      # 河の字が読める近さ（真上からだと小さすぎた。2026-11-25 ユーザーの指摘）。手牌は make_clip.py が絵の帯で出す
        focus = [TABLE] * len(FREEZE); views = [(.05, 1.5, tuple(TABLE[0] + TABLE[1]), tuple(TABLE[0]), TABLE[2])]
        HANDV = (Vector((-.02, HY + .07, .77)), Vector((-.26, -.30, .54)), 31.0)      # 卓の手牌とツモった牌（立てた手牌の表が読める低さ。2026-11-25 ユーザーの指定「ツモの所作で手牌と引いた牌が見えるように」）
        def to_hand(t0):      # t0 から手牌の画角へ（以後の間もこの画角）
            views.append((t0, t0 + .5, tuple(HANDV[0] + HANDV[1]), tuple(HANDV[0]), HANDV[2]))
            for n_, f_ in enumerate(FREEZE):
                if f_ > t0 - .05: focus[n_] = (HANDV[0], HANDV[1], HANDV[2])
        pre = dict(lift=hand[-5:], call=False, cam2=None)      # 待ちの形＝二三四五六索
        if SCENE == "furiten":
            f7 = P("fu7"); mv["fu7"] = [(1.9, 2.3, (f7.x, f7.y, f7.z + .012), LIE, 0), (2.6, 2.9, tuple(f7), LIE, 0)]      # ② 自分で切った一索を少し浮かせる
            c = other_cut("called", 3, 3.2)                                              # ③ 上家の四索
            ST_ = (xt, last_.y, last_.z)      # ④ 四索をツモって手牌の右に立て、手を戻して見せる → 倒す → 手牌を倒す（2026-11-27 ユーザーの指定）
            mv["next"] = [(4.8, 5.4, ST_, S_, .06), (6.0, 6.25, (xt, LY, Z), L_, .015)]      # 手を戻して何を引いたか見せる間を長く（リーチ後のフリテンと同じ。2026-11-28 ユーザーの指定）
            arms[0] = [(0, R), (4.4, R), (4.8, A(nx.x, nx.y, .02)), (5.4, A(xt, HY + .01, .02)), (5.55, R), (5.85, R), (6.0, A(xt, HY - .01, .02)), (6.25, A(xt, LY)), (DUR, R)]; agari(6.4); to_hand(4.25)
        elif SCENE == "furiten2":
            c1, c2 = other_cut("o1", 1, 2.0), other_cut("o2", 2, 3.4)                    # ② 下家の一索（見逃し）③ 対面の四索
            other_cut("o3", 3, 4.7); ST = (xt, last_.y, last_.z)                         # ④ 上家が切る → 自分が南をツモ → 手を引いて見せる → 切る（2026-11-26 ユーザーの指定）
            mv["next"] = [(5.8, 6.5, ST, S_, .06), (7.2, 7.9, slot(n0), L_, .06)]
            arms[0] = [(0, R), (5.3, R), (5.8, A(nx.x, nx.y, .02)), (6.5, A(xt, HY + .01, .02)), (6.85, R), (6.95, R), (7.2, A(xt, HY + .01, .02)), (7.9, A(slot(n0)[0], slot(n0)[1])), (8.25, R), (DUR, R)]
            c4 = other_cut("o4", 1, 8.8)                                                 # ⑤ 下家の七索（ロンできる）
            MELDV = FU2_MELDV; focus[0] = MELDV      # ① 手牌と右端のチーした牌（2026-11-26 ユーザーの指定）
            views.append((5.5, 6.0, tuple(HANDV[0] + HANDV[1]), tuple(HANDV[0]), HANDV[2])); focus[3] = (HANDV[0], HANDV[1], HANDV[2])      # ④ 南をツモ切り＝卓の手牌（2026-11-26 ユーザーの指定）
            views.append((8.3, 8.6, tuple(TABLE[0] + TABLE[1]), tuple(TABLE[0]), TABLE[2]))      # ⑤ 下家の七索は卓の全体で
            agari(10.0)      # 「ロン」と言って手牌を倒す（2026-11-25 ユーザーの指定）
            views.append((9.75, 10.25, tuple(FU2_TOP[0] + FU2_TOP[1]), tuple(FU2_TOP[0]), FU2_TOP[2]))      # 上から（低い画角は、前にかがんだ自分の頭で真っ暗になった＝2026-11-28 ユーザーの指摘）
            for n_, f_ in enumerate(FREEZE):
                if f_ > 9.7: focus[n_] = FU2_TOP
            # 倒したらすぐ手をどけ、右端のチーした3枚を手牌のとなりへ寄せて、全部が入る画角に（2026-11-26 ユーザーの指定）
            arms[0] = [k_ for k_ in arms[0] if k_[0] <= 10.8] + [(11.05, R), (DUR, R)]; arms_l[0] = [k_ for k_ in arms_l[0] if k_[0] <= 10.8] + [(11.05, Vector(ARMS[0]["L"]["rest"])), (DUR, Vector(ARMS[0]["L"]["rest"]))]
            lx_ = P(hand[-1]).x + TW / 2 + .025; m0x = lx_ + TL / 2
            for j_, (nm_, dx_) in enumerate((("meld0", m0x), ("meld1", m0x + TL / 2 + .001 + TW / 2), ("meld2", m0x + TL / 2 + .002 + TW * 1.5))):
                yy_ = LY - (TL - TW) / 2 if j_ == 0 else LY
                mv[nm_] = [(11.1, 11.7, (dx_, yy_, Z), NAMED[nm_]["r0"], .02)]
            ALLV = (Vector(((P("hk0").x + m0x + TW * 2) / 2, LY + .02, .77)), Vector((0, -.12, .62)), 30.0)      # 上から（手前の頭にかからない）
            views.append((11.1, 11.7, tuple(ALLV[0] + ALLV[1]), tuple(ALLV[0]), ALLV[2]))
            # 確認では、チーした牌に寄らない（手牌の全体のまま。2026-11-25 ユーザーの指定）
        else:
            NAMED["bou"]["p0"] = [0, -.05, TOP + .012 + .0023]; NAMED["bou"]["r0"] = [0, 0, 0]; show["bou"] = -1      # はじめから出ているリーチ棒
            c1 = other_cut("o1", 1, 2.0); other_cut("o2", 2, 3.2, .5); other_cut("o3", 3, 3.9, .5)      # ② 下家の一索（見逃し）→ 対面・上家
            ST = (xt, last_.y, last_.z); s6 = (RX0 + 5 * RP + (TL - TW), RY + RIVER_DY, Z)      # 横向きの牌の分だけ右へ
            mv["next"] = [(5.2, 6.0, ST, S_, .06), (6.4, 7.1, s6, L_, .06)]              # ③ 九筒をツモって、手を戻して見せてから切る
            other_cut("o4", 1, 7.8, .5); other_cut("o5", 2, 8.5, .5); c6 = other_cut("o6", 3, 9.2)      # ④ 下家・対面 → 上家の四索
            nx2 = P("next2"); mv["next2"] = [(10.8, 11.4, ST, S_, .06), (12.0, 12.25, (xt, LY, Z), L_, .015)]         # ⑤ 七索をツモって立て、手を戻して見せてから倒す
            arms[0] = [(0, R), (4.6, R), (5.2, A(nx.x, nx.y, .02)), (6.0, A(xt, HY + .01, .02)), (6.12, R), (6.2, R), (6.4, A(xt, HY + .01, .02)), (7.1, A(s6[0], s6[1])), (7.45, R),
                       (10.3, R), (10.8, A(nx2.x, nx2.y, .02)), (11.4, A(xt, HY + .01, .02)), (11.55, R), (11.85, R), (12.0, A(xt, HY - .01, .02)), (12.25, A(xt, LY)), (DUR, R)]      # ツモったら手を戻して、何を引いたか見せてから倒す（前は手を戻す間が一瞬で、牌に手がかかったままだった＝2026-11-28 ユーザーの指摘）
            views.append((4.25, 4.7, tuple(HANDV[0] + HANDV[1]), tuple(HANDV[0]), HANDV[2])); focus[2] = (HANDV[0], HANDV[1], HANDV[2])      # 前にかがむ前に切りかえる（かがんだ頭をカメラが通った）      # ③ ツモ切り＝卓の手牌（2026-11-26 ユーザーの指定）
            views.append((7.45, 7.75, tuple(TABLE[0] + TABLE[1]), tuple(TABLE[0]), TABLE[2]))
            agari(12.4); to_hand(10.2)      # ④のあいだは卓の上からのまま、⑤に入ってから手牌へ（④の印の牌が画面から消えた＝2026-11-28 ユーザーの指定）
    elif SCENE == "ron":
        for k in range(13): mv[f"hk{k}"] = [(1.5, 2.3, (P(f"hk{k}").x, LY, Z), LIE, .015)]
        # 両手で、手牌の左端と右端を持って倒す（2026-11-14 ユーザーの指定）。アガリ牌のほうへカメラは行かない（その手順はやめた）
        xl, xr = P("hk0").x - .006, P(hand[-1]).x + .006
        arms[0] = [(0, R), (1.0, R), (1.5, A(xr, HY - .01, .02)), (2.3, A(xr, LY)), (2.9, R), (DUR, R)]
        L0 = Vector(ARMS[0]["L"]["rest"])
        arms_l[0] = [(0, L0), (1.0, L0), (1.5, A(xl, HY - .01, .02)), (2.3, A(xl, LY)), (2.9, L0), (DUR, L0)]
        focus = [OVER(xc), OVER(xc)]
        WIDE = (Vector((0, .07, .77)), Vector((0, -.40, 1.62)), 38)
        RECV = (Vector((.25, -.23, .77)), Vector((-.06, -.14, .50)), 32)    # 自分と下家のあいだ（点棒のやりとりの所）を上から
        views = [(-1.0, -.5, tuple(OVER(xc)[0] + OVER(xc)[1]), tuple(OVER(xc)[0]), 36.0),      # ②は最初から上の画角（2026-11-26 ユーザーの指定）
                 (4.3, 4.9, tuple(WIDE[0] + WIDE[1]), tuple(WIDE[0]), 36.0),
                 (5.8, 6.4, tuple(RECV[0] + RECV[1]), tuple(RECV[0]), 32.0)]
        # 支払い: 下家が5,000点棒を自分のとなりまで送る → 自分が、おつりの1,000点棒と100点棒を下家のとなりへ返す（2026-11-16 ユーザーの指定）
        pay_stick(mv, arms, show, 1, "pay5k", 5.0, (.262, -.29), hz)
        st = (.30, -.37, Z)                                   # 自分の点箱（卓の手前のふち）から出す
        for n_, nm in enumerate(("ret1k", "ret100")):
            NAMED[nm]["p0"] = [st[0], st[1] - n_ * .014, Z]; NAMED[nm]["r0"] = list(LIE); show[nm] = 6.3
            mv[nm] = [(6.8, 7.5, seat_w(1, (-.17, -.29 - n_ * .014, Z)), seat_r(1, LIE), .02)]      # 受け取った5,000点棒と並ばないよう、下家の前寄りへ
        arms[0] = arms[0][:-1] + [(6.3, R), (6.8, (st[0], st[1] + .01, hz)), (7.5, seat_w(1, (-.17, -.29, hz))), (8.0, R), (DUR, R)]
        pre = dict(lift=["hk11", "hk12"], call=True, cam2=None)
    elif SCENE == "ryukyoku":
        for k in range(13): mv[f"hk{k}"] = [(1.65, 2.3, (P(f"hk{k}").x, LY, Z), LIE, .015)]
        mv["haitei"] = [(-1.0, -.5, slot(n0), LIE, 0)]      # 前置きで切った河底牌は、自分の河の18枚目
        x0o = -6 * HP
        for i_, a_, open_ in ((3, .9, True), (1, 3.6, False), (2, 4.4, False)):      # 東家から順に（2026-11-25 ユーザーの指定）: 上家（親）＝テンパイ（倒す）→ 自分（②）→ 下家・対面＝ノーテン（伏せる）
            for k in range(13):
                x = x0o + k * HP
                mv[f"h{i_}k{k}"] = [(a_, a_ + .6, seat_w(i_, (x, LY, Z if open_ else Z + TT)), seat_r(i_, LIE if open_ else DOWN), .015)]
            Ri = Vector(ARMS[i_]["R"]["rest"]); Li = Vector(ARMS[i_]["L"]["rest"])      # 倒すのも伏せるのも両手で、手牌の両端を持つ（2026-11-14 ユーザーの指定）
            xe = x0o + 12 * HP + .006; xs = x0o - .006
            arms[i_] = [(0, Ri), (a_ - .5, Ri), (a_, (xe, HY - .04, hz + .02)), (a_ + .6, (xe, LY - .03, hz)), (a_ + .75, Ri), (DUR, Ri)]
            arms_l[i_] = [(0, Li), (a_ - .5, Li), (a_, (xs, HY - .04, hz + .02)), (a_ + .6, (xs, LY - .03, hz)), (a_ + .75, Li), (DUR, Li)]
        # ノーテン罰符: テンパイ2人・ノーテン2人 → ノーテンの人が1500点ずつ払う（下家→自家・上家→対面）
        for g, giver, recv, sd in (("a", 1, 0, 1), ("b", 2, 3, -1)):      # 下家 → 自分（下家から見て左どなり）・対面 → 上家（対面から見て右どなり）
            for n_, nm in enumerate(("bou1" + g, "bou5" + g)):
                st = seat_w(giver, (-.06 * sd, -.215 - n_ * .014, Z)); en = seat_w(recv, (.20 * sd, -.215 - n_ * .014, Z))      # 山の手前（卓の真ん中寄り）でやりとり（下家の点棒が王牌に近かった＝2026-11-28）
                NAMED[nm]["p0"] = list(st); NAMED[nm]["r0"] = list(seat_r(giver, LIE)); show[nm] = 6.3
                mv[nm] = [(6.5, 7.3, en, seat_r(recv, LIE), .03)]
            Ri = Vector(ARMS[giver]["R"]["rest"])      # 腕が届く所まで送る
            arms[giver] = arms[giver][:-1] + [(6.0, Ri), (6.5, (-.06 * sd, -.24, hz)), (7.3, (-.15 * sd, -.24, hz)), (7.9, Ri), (DUR, Ri)]
        xl, xr = P("hk0").x - .006, P(hand[-1]).x + .006; L0 = Vector(ARMS[0]["L"]["rest"])
        arms[0] = [(0, R), (1.15, R), (1.65, A(xr, HY - .01, .02)), (2.3, A(xr, LY)), (2.9, R), (DUR, R)]
        arms_l[0] = [(0, L0), (1.15, L0), (1.65, A(xl, HY - .01, .02)), (2.3, A(xl, LY)), (2.9, L0), (DUR, L0)]
        WIDE = (Vector((0, .07, .77)), Vector((0, -.40, 1.62)), 38)                  # 卓の全体を引きで上から（4人の手牌が入り、対面の手牌が上の白いカードにかからない。2026-11-14 ユーザーの指定）
        focus = [WIDE, WIDE, WIDE]      # 4人の手牌がいつも見える引き（2026-11-25 ユーザーの指定）
        PAY = (Vector((.14, -.22, .77)), Vector((.26, -.30, .50)), 30)      # 下家 → 自分の1,500点を一瞬寄って見せる（カードに隠れていた。2026-11-25 ユーザーの指定）
        views = [(.2, .85, tuple(WIDE[0] + WIDE[1]), tuple(WIDE[0]), 36.0)]      # 支払いも上からの引きのまま（下家→自分・対面→上家の両方が見える。寄ると対面→上家が見えなかった＝2026-11-28 ユーザーの指摘）
        pre = dict(lift=["hk9", "hk10"], call=False, cam2=(Vector((0, -.52, 1.36)), Vector((0, -.1, .77)), 30.0))
    if SCENE in DRAWN and "next" in NAMED: show["next"] = 1e9      # ①の前にツモった牌（draw_pose）。山にはもう無い
    S2C.update(mv=mv, arms=arms, arms_l=arms_l, focus=focus, views=views, show=show, px=px, pre=pre)

def hide_self_body(v=True):
    """自分の選手の頭と胴を消す（腕は残す）。手牌の正面を、選手の目の位置から映すとき（2026-11-27）"""
    for nm in ("headroot0", "torso0"):
        if nm in bpy.data.objects: hide_tree(bpy.data.objects[nm], v)
def anim_pose_s2(t, cam):
    if not S2C: s2_build()
    tr = t; t = warp(t)
    if SCENE == "riichi" and "--pre" not in sys.argv and "--disc" not in sys.argv: hide_self_body(7.15 <= t < 12.95)      # ④の手牌の正面の画角から⑤のあいだ（途中で出すと、ぱっと現れる）
    for nm, ms in S2C["mv"].items():
        o = NAMED[nm]; loc = Vector(o["p0"]); rot = Vector(o["r0"])
        for (a, b, l1, r1, lift) in ms:
            k = seg(t, a, b)
            if k <= 0: break
            loc = loc.lerp(Vector(l1), k) + Vector((0, 0, lift * math.sin(math.pi * k))); rot = rot.lerp(Vector(r1), k)
        o.location = loc; o.rotation_euler = tuple(rot)
    for nm, th in WALLHIDE.items(): hide_tree(NAMED[nm], t >= th)      # ほかの人がツモった山の牌
    for nm, ts in S2C["show"].items():
        hide_tree(NAMED[nm], t < ts)
        if nm not in S2C["mv"] or t < S2C["mv"][nm][0][0]: NAMED[nm].location = NAMED[nm]["p0"]; NAMED[nm].rotation_euler = NAMED[nm]["r0"]
    pk = [pause_k(tr, n) for n in range(len(FREEZE))]
    for i, keys in S2C["arms"].items():
        w = hand_path(t, keys)
        wl = hand_path(t, S2C["arms_l"][i]) if i in S2C["arms_l"] else None
        pk_ = [p_ for n_, p_ in enumerate(pk) if n_ not in S2C.get("keep", ())] or [0.0]
        if i == 0: w = w + Vector((.085, -.085, .03)) * max(pk_)      # 間のあいだは、手を右手前へ引いて牌を見せる（keep の間は牌を持ったまま）
        if wl is not None and i == 0: wl = wl + Vector((-.085, -.085, .03)) * max(pk)
        pose_body(ARMS[i], w, wl)
    cam_pose(t, tr, cam, S2C["px"](t), S2C["focus"], pk, S2C["views"])

def anim_pose(t, cam):
    if S2: return anim_pose_s2(t, cam)
    if SCENE == "kan": return anim_pose_kan(t, cam)
    tr = t; t = warp(t)          # tr＝実際の時刻・t＝もとの動きの時刻
    Z = TOP + .0005
    PON = SCENE == "pon"
    DI = 10 if PON else HANDS[0].index("s3")       # 切る牌が手牌の何枚目か（ポン＝南・チー＝三索）
    m4, m5, s3, m6 = NAMED["hk11"], NAMED["hk12"], NAMED[f"hk{DI}"], NAMED["called"]     # 晒す2枚は手牌の右端の2枚（チー＝四萬・五萬／ポン＝發の対子）
    X4, X5, XS = HX0 + 11 * HP, HX0 + 12 * HP, HX0 + DI * HP     # 手牌の位置（牌の大きさから計算する）
    # 晒した牌の置き場＝手牌の延長線上の右（手牌と平行・手前のふちをそろえる）。倒していない手牌とのあいだは GAP だけ空ける（2026-11-12 ユーザーの依頼。前は手牌の奥に倒していて、近くて見えにくかった）
    GAP = .028
    LY = HY + TL / 2                            # 倒した牌の中心（手前のふちが手牌の表の面と同じ線）
    B0 = HX0 + 10 * HP + TW / 2 + GAP
    if PON:     # 対面から鳴いたポンは、横向きの牌を真ん中に置く（横向きの牌の位置＝だれから鳴いたか。左＝上家・中＝対面・右＝下家）
        E4 = B0 + TW / 2; E6 = E4 + TW / 2 + .001 + TL / 2; E5 = E6 + TL / 2 + .001 + TW / 2
    else:
        E6 = B0 + TL / 2                            # 取ってきた六萬（横向き）の中心
        E4 = E6 + TL / 2 + .001 + TW / 2; E5 = E4 + TW + .001      # 晒した四萬・五萬の中心
    DX, DY = (MR - TW / 2) - E5, MY - LY        # 右の角へ寄せる分
    # ② 晒す（立てた牌を向こうへ倒す）
    k2 = seg(t, 1.5, 2.0); k4 = seg(t, 4.45, 5.0)
    for o, x, ex in ((m4, X4, E4), (m5, X5, E5)):
        o.rotation_euler = (math.radians(90) * (1 - k2), 0, 0)
        o.location = lerp((x, HY + TT, Z + TL / 2), (ex, LY, Z), k2) + Vector((0, 0, .03 * math.sin(math.pi * k2))) + Vector((DX, DY, 0)) * k4
    # ③ 取る（上家の河 → 晒した2枚の左。牌は横向きのまま）
    # ③で手もとまで持ってきて少し浮かせたまま止め、④の1文目（横向きで付けます）で置く・2文目（右端に寄せます）で寄せる
    # （2026-11-25 ユーザーの指摘「横向きにして付けるのは③でもう終わっている。セリフと絵を合わせる」）
    k3 = seg(t, 2.9, 3.8); kd = seg(t, 3.85, 4.15)      # ③ 河 → 手前（付ける所の手前）に置く・④ 押して付ける
    gx_ = RX0 + CALL_K * RP
    p0 = Vector((-gx_, -RY, Z)) if CALL_SEAT == 2 else Vector((RY, -gx_, Z)); p1 = Vector((E6, LY - TL / 2 + TW / 2, Z))     # 鳴かれる牌の場所（席ごとに90度ずつ回した河）
    m6.location = lerp(p0, p1, k3) + Vector((0, 0, .05 * math.sin(math.pi * k3))) + Vector((DX, DY, 0)) * k4      # 河から、そのまま搭子の左へ付ける（2026-11-26 ユーザーの指定）
    m6.rotation_euler = (0, 0, math.pi + (math.pi / 2 - math.pi) * k3) if CALL_SEAT == 2 else (0, 0, -math.pi / 2)      # 対面の牌は、取りながら横向きに回す
    # ⑤ 切る（手牌の三索 → 河の4枚目）
    k5 = seg(t, 5.7, 6.5)
    s3.rotation_euler = (math.radians(90) * (1 - seg(t, 5.9, 6.4)), 0, 0)
    NK = len(RIVERS[0])      # 自分の河の次の場所（ポンは4枚のとなり。前は4枚目に重ねていた＝2026-11-28 ユーザーの指摘）
    s3.location = lerp((XS, HY + TT, Z + TL / 2), (RX0 + NK * RP, RY, Z), k5) + Vector((0, 0, .06 * math.sin(math.pi * k5)))
    # 右手（道すじ: 休み → 手の2枚 → 河の六萬 → 2枚の左 → 3枚の上 → 右の隅 → 三索 → 河 → 休み）
    A = ARMS[0]["R"]; R = A["rest"]; hz = TOP + TL + .012; OFF = Vector((.004, -.026 * TS, 0))   # 手は牌の手前がわに置く（牌の絵が隠れないように）
    keys = [(0.0, R), (0.9, R), (1.5, (X4 + .012, HY + .01, hz + .02)), (2.0, ((E4 + E5) / 2, LY, hz)), (2.9, (p0.x, p0.y, hz)), (3.8, (p1.x, p1.y, hz)), (4.2, (p1.x + .07, p1.y - .12, hz + .05)),
            (4.45, (E4, LY, hz)), (5.0, (E4 + DX, LY + DY, hz)), (5.7, (XS, HY + .01, hz + .02)), (6.5, (RX0 + NK * RP, RY, hz)), (7.0, R), (ANIM_DUR, R)]
    w = Vector(keys[-1][1])
    for (ta, pa), (tb, pb) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            k = seg(t, ta, tb); d = (Vector(pb) - Vector(pa)).length
            w = lerp(pa, pb, k) + Vector((0, 0, min(.07, d * .3) * math.sin(math.pi * k))); break
    w = w + OFF * (seg(t, .9, 1.5) - seg(t, 6.5, 7.0))      # ⑤のあと、⑤の止める絵までに手を休みへ戻す（2026-11-25 ユーザーの指摘「打牌のあと腕が出たまま」）
    pk = [pause_k(tr, n) for n in range(len(FREEZE))]
    w = w + Vector((.085, -.085, .03)) * max(pk)      # 間のあいだは、手を右手前へ引いて牌を見せる
    pose_body(ARMS[0], w)      # ひじを曲げ、届かない分は上体を倒す
    # カメラ: 肩ごし → 卓の上から → 右の隅に寄る
    c0 = (Vector(CAM["mid"][0]), Vector(CAM["mid"][1]), 38.0)
    px = .03 + .13 * (seg(t, 3.8, 5.0) - seg(t, 5.2, 5.9)) - .14 * (seg(t, 2.1, 2.9) - seg(t, 3.1, 3.8))      # 手の動きに合わせて、見る点を少し左右に振る
    c1 = (Vector((.36 + px * .5, -.64, 1.40)), Vector((.02 + px, -.22, .77)), 33.0)      # 右肩の上から（最初からこの画角。左右に振らない＝2026-11-26 ユーザーの指定）
    c2 = (Vector((.30, -.72, 1.18)), Vector((.17, -.16, .78)), 26.0)      # 最後は、右の角の晒した牌と手牌が両方入る所（2026-11-25 ユーザーの指定）
    ka = 1.0; kb = seg(t, 6.55, 7.05)      # ⑤の止め絵から、晒した牌と手牌が入る画角（喰い替えのカードで鳴いた牌が映るように）
    loc = c0[0].lerp(c1[0], ka).lerp(c2[0], kb); tgt = c0[1].lerp(c1[1], ka).lerp(c2[1], kb)
    cam.data.lens = (c0[2] + (c1[2] - c0[2]) * ka) * (1 - kb) + c2[2] * kb
    # ③回収のあいだは、上から引いて卓の奥まで入れる（相手の河が上の見出しのカードに隠れていた。2026-11-24 ユーザーの指摘）。
    # 見出しのカード（画面の上3割）と字幕の帯のあいだに、相手の河と自分の手牌が両方入る高さ
    kr = seg(t, 2.0, 2.4) - seg(t, 3.45, 3.8)
    if kr > 0:
        wx = {2: 0.0, 3: -.10, 1: .10}.get(CALL_SEAT, 0.0)
        wide = (Vector((wx * .8, -.40, 1.80)), Vector((wx, -.04, .77)), 36.0)      # 手前の選手の頭より前（頭の後ろからだと頭の中に入った）から見下ろす
        loc = loc.lerp(wide[0], kr); tgt = tgt.lerp(wide[1], kr); cam.data.lens += (wide[2] - cam.data.lens) * kr
    # 間のあいだは、見せたい牌に寄る（②晒した2枚・③取ってきた牌と2枚・④右の隅の3枚）
    focus = [Vector((E4 - .01, LY, .77)), Vector((E4 - .012, LY, .77)), Vector((E4 + DX - .012, LY + DY, .77))]
    # 寄るときは、牌のほぼ真上（少し手前）から見下ろす。左肩の上からのままだと、倒した牌が立っている手牌と山のあいだに隠れて見えない
    for n in range(3):
        loc = loc.lerp(focus[n] + Vector((-.02, -.17, .50)), pk[n]); tgt = tgt.lerp(focus[n], pk[n])
        cam.data.lens += (50 - cam.data.lens) * pk[n]
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()

# ---------------- 入り（イントロ）: 会場を卓のまわりからドローンのように回りこんで、本題の最初の画角（肩ごし）に着く ----------------
# 3Dの卓の解説動画は、どれもこの入りから始める（2026-11-12 ユーザーの依頼）。題名は make_clip.py がこの上にのせる
INTRO_DUR = 4.0
def intro_pose(u, cam):
    """u=0〜1。遠く高い所から、卓を中心に回りながら近づき、anim_pose(0) のカメラにぴったり重なって終わる"""
    e = 1 - (1 - max(0.0, min(1.0, u))) ** 1.6          # はじめ速く、着くときはゆっくり
    end, tg1 = Vector(CAM["mid"][0]), Vector(CAM["mid"][1])
    a1 = math.atan2(end.y, end.x); r1 = math.hypot(end.x, end.y)
    a = a1 - math.radians(170) * (1 - e)                # 170度ぶん回る（壁のある奥と右が背景に入る側だけを通る）
    rr = r1 + (4.9 - r1) * (1 - e); z = end.z + (3.3 - end.z) * (1 - e)
    loc = Vector((math.cos(a) * rr, math.sin(a) * rr, z)); tgt = Vector((0, 0, .85)).lerp(tg1, e)
    cam.data.lens = 26 + (CAM["mid"][2] - 26) * e
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()

# ---------------- 締め（アウトロ）: 入りの逆。本題の最後の形のまま、肩ごしから回りながら引いて会場全体に戻る ----------------
# 3Dの卓の解説動画は、どれもこの締めで終わる（2026-11-12 ユーザーの判断・案A）。ロゴと「麻雀のスコア記録は まじゃすこ で」は make_clip.py がのせる
OUTRO_DUR = 3.0
if ANIM:      # コマ数の違う絵が同じフォルダに混ざらないように、コマ数を書いておく（make_clip.py も読む）
    _fp = os.path.join(OUT, "fps.txt"); _old = open(_fp).read().strip() if os.path.exists(_fp) else ""
    _pngs = [x for x in os.listdir(OUT) if x[:1] in "fipo" and x[1:5].isdigit() and x.endswith(".png")]
    if _pngs and _old != str(FPS): print(f"ERROR: {OUT} に、1秒{_old or 12}コマで書き出した絵がある。別のフォルダにするか、--fps をそろえる", flush=True); sys.exit(1)
    open(_fp, "w").write(str(FPS))
_LAST = [None, ""]
def shoot(fp, label, f, cam):
    """1コマ書き出す。前のコマとまったく同じ絵（止めている間など）なら、書き出さずに写す"""
    sig = [round(cam.data.lens, 4)]
    for o in bpy.data.objects: sig += [round(v, 5) for v in (*o.location, *o.rotation_euler, *o.scale)] + [o.hide_render]
    if not os.path.exists(fp):
        t0 = time.time()
        if sig == _LAST[0] and os.path.exists(_LAST[1]): shutil.copyfile(_LAST[1], fp); print(label, f, "同じ絵", flush=True)
        else: r.filepath = fp; bpy.ops.render.render(write_still=True); print(label, f, round(time.time() - t0, 1), "s", flush=True)
    _LAST[:] = [sig, fp]
if ANIM and SCENE == "yakuman":      # 役満の作り方（2026-12-14〜）。自分の手牌の動きは yakuman3d.py
    exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yakuman3d.py"), encoding="utf-8").read(), "yakuman3d.py", "exec"))
    sys.exit(0)
if ANIM and SCENE == "tezumi":      # 家で麻雀を始めるとき（席決め〜配牌）。動きは tezumi.py
    exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tezumi.py"), encoding="utf-8").read(), "tezumi.py", "exec"))
    sys.exit(0)
if ANIM and "--outro" in sys.argv:      # 締めのコマを o0000.png〜 に書き出す
    cam = anim_setup(); anim_pose(ANIM_DUR, cam)
    n = int(OUTRO_DUR * FPS)
    only = arg("--frames", "")
    for f in ([int(x) for x in only.split(",")] if only else range(n)):
        fp = os.path.join(OUT, f"o{f:04d}.png")
        intro_pose(1 - f / (n - 1), cam)
        shoot(fp, "OUTRO", f, cam)
    sys.exit(0)

# ---------------- 前置き: ①発声の前に、自分の手牌を映して「なぜ鳴けるのか」を見せる（2026-11-13 ユーザーの依頼） ----------------
# 入りのあと・①の前。手前の選手の目から手牌（使う牌を少し持ち上げる）→（チーは上家が六萬を切るところ）。文字は make_clip.py の pre
PRE_DUR = {"dahai": 7.8, "ryukyoku": 6.0, "daiminkan": 6.2}.get(SCENE, 5.0)      # ツモと打牌・流局は流れを見せるので長い（2026-11-25）
def pre_pose_ryukyoku(t, cam):
    """流局の前置き（2026-11-25 ユーザーの指定「海底牌をツモる・河底牌を切る絵をセリフに合わせて」「王牌が画面に入り、どれかわかるように」）:
    山の最後の1枚（海底牌）を映す → 自分がツモって（1.0〜2.4）そのまま切る（2.6〜3.3＝河底牌）→ 王牌14枚に寄る（3.8〜4.6）"""
    anim_pose(0.0, cam)
    h = NAMED["haitei"]; w0 = Vector(h["p0"]); hk = NAMED["hk12"]["p0"]; ST = Vector((hk[0] + HP + .03, hk[1], hk[2]))
    dst = Vector(S2C["mv"]["haitei"][0][2]); S_ = (math.pi / 2, 0, 0)
    k1 = seg(t, 1.6, 2.4); k2 = seg(t, 2.9, 3.5)      # ツモったら手を戻して見せてから切る（2026-11-27 ユーザーの指定）
    p_ = w0.lerp(ST, k1) + Vector((0, 0, .06 * math.sin(math.pi * k1))); r_ = Vector(h["r0"]).lerp(Vector(S_), k1)
    if k2 > 0: p_ = ST.lerp(dst, k2) + Vector((0, 0, .06 * math.sin(math.pi * k2))); r_ = Vector(S_).lerp(Vector((0, 0, 0)), k2)
    h.location = p_; h.rotation_euler = tuple(r_)
    for k in range(13):      # 手牌はまだ倒さない
        o = NAMED[f"hk{k}"]; o.location = o["p0"]; o.rotation_euler = o["r0"]
    R = Vector(ARMS[0]["R"]["rest"]); hz = TOP + TL + .012; A_ = lambda v, dz=0.0: (v.x + .004, v.y - .026 * TS, hz + dz)
    w = hand_path(t, [(0, R), (1.0, R), (1.6, A_(w0, .02)), (2.4, A_(ST, .02)), (2.55, R), (2.7, R), (2.9, A_(ST, .02)), (3.5, A_(dst)), (3.9, R), (PRE_DUR, R)]); pose_body(ARMS[0], w)
    hide_tree(bpy.data.objects["player0"], False)      # 自分の手で取る・切るので、自分の選手を出す（カメラは頭の右前から）
    wx = (wall_x(WALL["BRK"] + 1) + wall_x(WALL["n"] - 1)) / 2
    c1 = (Vector((.14, -.60, 1.85)), Vector((.10, -.40, .77)), 30.0)
    c2 = (Vector((wx + .12, -.58, 1.10)), Vector((wx, WY, .78)), 34.0)      # 王牌14枚
    kc = seg(t, 3.8, 4.6)
    loc = c1[0].lerp(c2[0], kc); tgt = c1[1].lerp(c2[1], kc); lens = c1[2] + (c2[2] - c1[2]) * kc
    cam.data.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); CAMST[:] = [loc, tgt, lens]
DAHAI_WIDE = (Vector((.62, -.78, 1.86)), Vector((-.04, -.10, .77)), 27.0)

def pre_pose_dahai(t, cam):
    """ツモと打牌の前置き（2026-11-26 ユーザーの指定）: 上家が切る（0.6〜1.5）→ 13枚を数える → 腕をのばして1枚ツモる（2.2〜3.6）→ 14枚 → 1枚切る（4.7〜5.6）→ 13枚。
    数える丸は make_clip.py（pcount.json・台本の counts）"""
    if t < 2.2: main = 1.4
    elif t < 3.72: main = 1.4 + (t - 2.2)      # ツモって、手を戻すまで
    elif t < 4.7: main = 2.92
    else: main = min(4.75, 2.92 + (t - 4.7))      # 切って手を戻しきるまで（本題の時刻は間を含む。4.15 で止めると、切る途中の腕が残った）
    anim_pose(main, cam)
    hide_tree(bpy.data.objects["player0"], False)      # 自分の腕でツモる（選手を出す）
    m6 = NAMED[f"riv3_{len(RIVERS[3]) - 1 - sum(1 for (s_, _) in FU_OTHER if s_ == 3)}"]; p0 = Vector(m6["p0"])      # 上家が最後に切る牌（上家の席の座標）
    k = seg(t, .6, 1.5); fr = Vector((p0.x * .5, -.27, p0.z + .04))
    m6.location = lerp(fr, p0, k) + Vector((0, 0, .03 * math.sin(math.pi * k))); hide_tree(m6, t < .55)
    Ri = Vector(ARMS[3]["R"]["rest"]); hz = TOP + TL + .012
    w = hand_path(t, [(0, Ri), (.3, Ri), (.6, (fr.x, -.29, hz)), (1.5, (p0.x, p0.y - .02, hz)), (2.0, Ri), (PRE_DUR, Ri)]); pose_body(ARMS[3], w)
    pw = Vector((p0.y, -p0.x, .77))      # 上家の河（卓の座標）
    RIV = (Vector((-.04, -.46, 1.02)), Vector((pw.x - .02, pw.y + .02, .77)), 34.0)      # 上家が切る所だけ、上家の河を（2026-11-26 ユーザーの指定）
    PH = DAHAI_HAND      # 確認のカードは画面の上に置く（make_clip.py の pre の top）
    kc = seg(t, 1.7, 2.15); loc = RIV[0].lerp(PH[0], kc); tgt = RIV[1].lerp(PH[1], kc); lens = RIV[2] + (PH[2] - RIV[2]) * kc
    cam.data.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    CAMST[:] = [loc, tgt, lens]


def count_pos():
    """数える表示に使う牌の場所（画面の座標）: 自分の河と手牌（左から）。牌の上のふちの真ん中"""
    out = {}
    inhand = sorted([n for n in [f"hk{k}" for k in range(13)] + ["next", "next2"] if n in NAMED and not NAMED[n].hide_render and abs(NAMED[n].location.y - HY) < .03 and NAMED[n].location.z > TOP + TL / 3],
                    key=lambda n: NAMED[n].location.x)      # いま手牌にある牌（切った牌は除く・ツモった牌を入れる）
    for key, names in (("riv", [f"riv0_{k}" for k in range(12)] + ["hk12", "next2"]), ("hand", inhand)):
        ps = []
        for nm in names:
            if nm not in NAMED or NAMED[nm].hide_render: continue
            c = [project(q) for q in tile_corners(NAMED[nm])]
            ps.append([round(sum(x for x, y in c) / len(c)), round(min(y for x, y in c))])
        out[key] = ps
    return out


def pre_pose(t, cam):
    """手前の選手の目から見る（選手0は消す）。手牌の全体 → 使う牌に寄る（少し持ち上げる）→ チーは上家の河に六萬が来る。
    入りの最後・①の最初とは、make_clip.py が重ねてつなぐ（カメラで体の中を通らないように）"""
    if SCENE == "dahai": return pre_pose_dahai(t, cam)
    if SCENE == "ryukyoku": return pre_pose_ryukyoku(t, cam)
    anim_pose(0.0, cam)
    CALLP = SCENE in ("chi", "pon") or (S2 and S2C["pre"]["call"])      # だれかが切った牌を使う場面
    if CALLP:
        lift = [NAMED[n_] for n_ in S2C["pre"]["lift"]] if S2 else [NAMED["hk11"], NAMED["hk12"]]
        m6 = NAMED["called"]; p0 = Vector(m6.location)
        k = seg(t, 3.1, 3.7)                   # 切った人の手もとから河へ（それまでは河に無い）
        m6.location = lerp(p0 + {1: Vector((.20, 0, .03)), 2: Vector((0, .20, .03)), 3: Vector((-.20, 0, .03))}[CALL_SEAT], p0, k) + Vector((0, 0, .03 * math.sin(math.pi * k)))
        m6.hide_render = t < 3.05
    elif S2:
        lift = [NAMED[n_] for n_ in S2C["pre"]["lift"]]
    else:
        lift = [NAMED[f"hk{k}"] for k in range(10, 14)]
    lx = sum(o["p0"][0] for o in lift) / len(lift)
    KK = SCENE == "kakan"
    up = seg(t, 2.8, 3.2) if KK else seg(t, 1.6, 2.0)
    for k_, o in enumerate(lift):
        hop = 0.0      # 卓の手牌は浮かせるだけ。跳ねるのは札の待ちの牌（2026-11-26 ユーザーの指定）
        o.location = o.location + Vector((0, 0, .016 * up + hop))
    hx = (NAMED["hk0"]["p0"][0] + NAMED["hk13"]["p0"][0]) / 2 if SCENE == "kan" else HX0 + 6 * HP
    if S2: hx = (NAMED["hk0"]["p0"][0] + NAMED[f"hk{len(HANDS[0]) - 1}"]["p0"][0]) / 2
    full = (Vector((hx, -.62, 1.17)), Vector((hx, HY + .05, .78)), 19.0)
    zx = lx - (.06 if SCENE in ("chi", "pon") else .02)        # 使う牌が画面の端に切れないように
    if S2: zx = max(-.12, min(.09, lx))
    zoom = (Vector((zx, -.55, 1.03)), Vector((zx, HY + .03, .78)), 30.0)
    kz = 0.0 if SCENE in ("riichi", "tsumo", "ron", "kan") or FU else seg(t, 1.2, 2.0)      # テンパイを見せる所は寄らない（手牌の全体のまま。2026-11-25 ユーザーの指定）
    loc = full[0].lerp(zoom[0], kz); tgt = full[1].lerp(zoom[1], kz); lens = full[2] + (zoom[2] - full[2]) * kz
    if KK:      # 手牌の全体 → ポンした明刻（右の隅）→ ツモった4枚目
        mc = S2C["pre"]["cam2"]; ka_ = seg(t, .3, 1.1); kb_ = seg(t, 2.2, 2.9); kc_ = seg(t, 3.6, 4.3)
        both = (Vector(((lx + MR) / 2, -.62, 1.10)), Vector(((lx + MR) / 2 - .01, (HY + MY) / 2 + .02, .78)), 30.0)      # 最後に、明刻と4枚目の両方（2026-11-25 ユーザーの指定）
        loc = full[0].lerp(mc[0], ka_).lerp(zoom[0], kb_).lerp(both[0], kc_); tgt = full[1].lerp(mc[1], ka_).lerp(zoom[1], kb_).lerp(both[1], kc_)
        lens = full[2] + (mc[2] - full[2]) * ka_; lens += (zoom[2] - lens) * kb_; lens += (both[2] - lens) * kc_
    elif S2 and not CALLP and S2C["pre"]["cam2"]:      # 2つ目に見せる所（加槓＝ポンした牌・流局＝卓の全体）
        riv = S2C["pre"]["cam2"]; kb = seg(t, 2.5, 3.1)
        loc = loc.lerp(riv[0], kb); tgt = tgt.lerp(riv[1], kb); lens += (riv[2] - lens) * kb
    if SCENE in ("furiten2", "furiten3"):      # 確認で、下家が待ちの一索を切る → 見逃す（2026-11-26 ユーザーの指定「見逃してロンできないことを映像で」）
        ta = t - .6; o1 = NAMED["o1"]; ms_ = S2C["mv"]["o1"][0]; k1 = seg(ta, ms_[0], ms_[1])
        o1.location = Vector(o1["p0"]).lerp(Vector(ms_[2]), k1) + Vector((0, 0, ms_[4] * math.sin(math.pi * k1))); o1.rotation_euler = ms_[3]; hide_tree(o1, ta < ms_[0] - .1)
        pose_body(ARMS[1], hand_path(ta, S2C["arms"][1]))
        tb = (Vector((0, -.72, 1.50)), Vector((0, -.17, .77)), 27.0); kt = seg(t, 2.2, 2.8)
        if SCENE == "furiten2":      # チーした牌（右端）も入る所（タンヤオ狙いで一索を見逃すのが伝わるように＝2026-11-28 ユーザーの指定）
            tb = FU2_TB; loc = loc.lerp(FU2_FULL[0], 1.0); tgt = tgt.lerp(FU2_FULL[1], 1.0); lens = FU2_FULL[2]      # 手牌（後ろから）と、下家の河・自分の河
        loc = loc.lerp(tb[0], kt); tgt = tgt.lerp(tb[1], kt); lens += (tb[2] - lens) * kt
    if CALLP:               # 切った人の河を見る（チー＝上家・左の奥／ポン＝対面・正面の奥）
        riv = (Vector((-.11, -.42, 1.00)), Vector((p0.x, p0.y + .04, .77)), 44.0); kb = seg(t, 2.5, 3.1)      # 上家の河は縦に並ぶので、縦長の画面に収まる
        if CALL_SEAT == 2: riv = (Vector((.0, -.34, 1.06)), Vector((.0, p0.y - .02, .77)), 40.0)
        if CALL_SEAT == 1: riv = (Vector((.11, -.42, 1.00)), Vector((p0.x, p0.y + .04, .77)), 44.0)
        loc = loc.lerp(riv[0], kb); tgt = tgt.lerp(riv[1], kb); lens += (riv[2] - lens) * kb
        if SCENE == "daiminkan":      # 最後に、暗刻と下家が切った牌の4枚が入る所（加槓と同じ。2026-11-28 ユーザーの指定）
            mx_ = (lx + p0.x) / 2; my_ = (HY + p0.y) / 2; kc_ = seg(t, 4.6, 5.2)
            _b = [float(x) for x in os.environ.get("DMB", ".02,-.66,1.30,.01,-.18,44").split(",")]
            both = (Vector((mx_ + _b[0], my_ + _b[1], _b[2])), Vector((mx_ + _b[3], my_ + _b[4], .77)), _b[5])
            loc = loc.lerp(both[0], kc_); tgt = tgt.lerp(both[1], kc_); lens += (both[2] - lens) * kc_
    cam.data.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    CAMST[:] = [loc, tgt, lens]


def pre_marks(t):
    """前置きで囲む牌の場所（make_clip.py が囲みと札をのせる。2026-11-25 ユーザーの指定「ターツや相手の牌に、目で見てわかる印」）。
    own＝使う手牌（持ち上げ終えてから）・call＝人が切った牌（河に着いてから）。加槓は own＝ポンした明刻・call＝ツモった4枚目"""
    if SCENE == "kakan": grp = {"own": (["meld0", "meld1", "meld2"], .9), "call": (S2C["pre"]["lift"], 3.2)}
    elif FU and SCENE == "furiten":
        grp = {"own": (S2C["pre"]["lift"], 2.0), "cut": (["fu7"], 0.0)}
    elif SCENE == "furiten2":
        grp = {"own": (S2C["pre"]["lift"], 2.0), "miss": (["o1"], 3.25)}
    elif SCENE == "furiten3":
        grp = {"own": (S2C["pre"]["lift"], 2.0), "riichi": (["rk"], 0.0), "bou": (["bou"], 0.0), "miss": (["o1"], 3.25)}      # 宣言牌とリーチ棒は別々に囲む（①と同じ。2026-11-28 ユーザーの指定）
    elif SCENE == "ryukyoku":
        wp = [n for n in NAMED if n.startswith("wp")] + ["dora"]
        grp = {"haitei": (["haitei"], .3, 1.55), "houtei": (["haitei"], 3.55, 3.8), "wanpai": (wp, 4.6)}      # 王牌に寄ったら河底牌の印は消す（重なった）
    else:
        CALLP = SCENE in ("chi", "pon") or (S2 and S2C["pre"]["call"])
        lift = S2C["pre"]["lift"] if S2 else (["hk10", "hk11", "hk12", "hk13"] if SCENE == "kan" else ["hk11", "hk12"])
        grp = {"own": (lift, 2.0, 2.5) if SCENE == "daiminkan" else (lift, 2.0)}      # 大明槓: 暗刻の囲みは、下家の河へ画角が動き始めたら消す（動く間にカードと重なった＝2026-11-28 ユーザーの指定）
        if CALLP: grp["call"] = (["called"], 3.75, 4.6) if SCENE == "daiminkan" else (["called"], 3.75)
        if SCENE == "daiminkan": grp["own2"] = (lift, 5.2); grp["call2"] = (["called"], 5.2)      # 4枚が入る画角に着いたら、両方とも囲む（動く間は出さない）
    out = {}
    for key, g_ in grp.items():
        ns, t0 = g_[0], g_[1]
        if t < t0 or (len(g_) > 2 and t > g_[2]) or any(NAMED[n].hide_render for n in ns): continue
        ps = [project(q) for n in ns for q in (tile_corners(NAMED[n], True) if n != "bou" else [Vector(NAMED[n].location) + Vector((x, y, 0)) for x in (-.033, .033) for y in (-.004, .004)])]
        b = [round(min(p[0] for p in ps)), round(min(p[1] for p in ps)), round(max(p[0] for p in ps)), round(max(p[1] for p in ps))]
        if b[0] > 20 and b[2] < 1060 and b[1] > 20 and b[3] < 1900: out[key] = b      # 画面の外は囲まない
    return out

def hide_tree(o, v=True):
    o.hide_render = v
    for c in o.children: hide_tree(c, v)

# ---------------- ①発声の前: 他家が牌を切る（2026-11-25 ユーザーの指定「他家が切った牌に対して発声する流れに」。チー・ポン・大明槓・ロン） ----------------
DISC_DUR = 2.4      # 切った・ツモった牌を、手をどけて見せてから発声（最後のコマで手が戻りきっているように）
DISC_T = 1.3      # 牌が河に着く時刻（make_clip.py が牌の音を鳴らす）
DRAW_GO, DRAW_PICK, DRAW_LAND = .55, .95, 1.55      # 自分のツモ: 印が消えて手が出る → 山の牌を持つ → 手牌の横に置く（make_clip.py の音もこの時刻）
CLIPCAM = (Vector((0, -.92, 1.30)), Vector((0, .0, .77)), 37.0)      # 他家が切る絵: 自分の真後ろから（自分の選手は消す）
CLIPCAM_D = (Vector((.46, -.86, 1.58)), Vector((-.02, -.16, .77)), 30.0)      # 自分がツモる絵: 右うしろの高い所から（腕が見える・体にかからない）      # ①の前の絵の画角: 自分の手牌・自分の河・切る人の河が全部入る（2026-11-25 ユーザーの指定「切った牌が何か・手牌や捨て牌が見えるように」）
def clip_cam(cam, c_=None):
    loc, tgt, lens = c_ or CLIPCAM; cam.data.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); CAMST[:] = [loc, tgt, lens]
def draw_pose(t, cam):
    """自分が山から1枚ツモって、手牌の位置に立てる"""
    anim_pose(0.0, cam)
    o = NAMED[DRAWN[SCENE]]; dst = Vector(o["p0"]); dr = Vector(o["r0"]); nx = NAMED["next"]; src = Vector(nx["p0"]) + Vector((0, 0, .002)); sr = Vector(nx["r0"])
    if nx.parent is not None and nx.parent.name[-1:].isdigit():      # 席の座標のまま（暗槓は S2 でないので卓の座標に直していない）→ 卓の座標へ。前は自分の王牌の近くから取っていた（2026-11-28 ユーザーの指摘）
        a_ = int(nx.parent.name[-1]) * math.pi / 2; l_ = Vector(nx["p0"])
        src = Vector((l_.x * math.cos(a_) - l_.y * math.sin(a_), l_.x * math.sin(a_) + l_.y * math.cos(a_), l_.z + .002)); sr = sr + Vector((0, 0, a_))
    hide_tree(nx, True)
    if sr.z - dr.z > math.pi: dr = dr + Vector((0, 0, 2 * math.pi))      # 左の山（270度）からは、近い向きに回す
    # 「山から1枚」の印が出ている間（〜DRAW_GO）は手も腕も動かさない。印が消えると同時に手が出る（2026-11-28 ユーザーの指定）
    k = seg(t, DRAW_PICK, DRAW_LAND)
    o.location = src.lerp(dst, k) + Vector((0, 0, .05 * math.sin(math.pi * k))); o.rotation_euler = tuple(sr.lerp(dr, k))
    R = Vector(ARMS[0]["R"]["rest"]); hz = TOP + TL + .012; A_ = lambda v, dz=0.0: (v.x + .004, v.y - .026 * TS, hz + dz)
    _o = [float(x) for x in os.environ.get("DRAWBACK", ".04,-.16,-.01").split(",")]; RB = R + Vector(_o)      # 印の間は手を手前に引いておく（手牌・王牌にかからない＝2026-11-28 ユーザーの指定）
    w = hand_path(t, [(0, RB), (DRAW_GO, RB), (DRAW_PICK, A_(src, .02)), (DRAW_LAND, A_(dst, .02)), (DRAW_LAND + .45, R), (DISC_DUR, R)]); pose_body(ARMS[0], w)
    clip_cam(cam, CLIPCAM_D)
def clip_marks(t=9.0):
    """①の前の絵で囲む所: tile＝切られた牌・ツモった牌（動き終えてから）・src＝ツモる前の山の牌（どこから取るか。2026-11-26 ユーザーの指定）"""
    box = lambda o: (lambda ps: [round(min(p[0] for p in ps)), round(min(p[1] for p in ps)), round(max(p[0] for p in ps)), round(max(p[1] for p in ps))])([project(q) for q in tile_corners(o, True)])
    if SCENE in DRAWN and t < DRAW_GO: return {"src": box(NAMED[DRAWN[SCENE]])}
    if t < (DRAW_LAND if SCENE in DRAWN else DISC_T): return {}
    return {"tile": box(NAMED["called"] if SCENE in ("chi", "pon", "daiminkan", "ron") else NAMED[DRAWN[SCENE]])}
def disc_pose(t, cam):
    """鳴かれる人が手もとから河へ1枚切る。画角は CLIPCAM（手牌・自分の河・切る人の河が入る）。発声の吹き出しもこの絵の上に出す"""
    anim_pose(0.0, cam)
    o = NAMED["called"]; dst = Vector(o.location); s_ = CALL_SEAT; q = s_ * math.pi / 2
    lx, ly = dst.x * math.cos(q) + dst.y * math.sin(q), -dst.x * math.sin(q) + dst.y * math.cos(q)      # その席から見た河の場所
    fr = Vector((lx * .5, -.27, dst.z + .04)); k = seg(t, .6, DISC_T)
    p_ = fr.lerp(Vector((lx, ly, dst.z)), k) + Vector((0, 0, .03 * math.sin(math.pi * k)))
    o.location = seat_w(s_, tuple(p_)); hide_tree(o, t < .55)
    Ri = Vector(ARMS[s_]["R"]["rest"]); hz = TOP + TL + .012
    w = hand_path(t, [(0, Ri), (.3, Ri), (.6, (fr.x, -.29, hz)), (DISC_T, (lx, ly - .02, hz)), (DISC_T + .45, Ri), (DISC_DUR, Ri)]); pose_body(ARMS[s_], w)
    hide_tree(bpy.data.objects["player0"]); clip_cam(cam)

if ANIM and "--disc" in sys.argv:       # ①発声の前の、他家が切るコマを d0000.png〜 に
    cam = anim_setup(); n = int(DISC_DUR * FPS); dm = []
    pose_ = draw_pose if SCENE in DRAWN else disc_pose
    for f in range(n):
        for o_ in NAMED.values(): o_.location = o_["p0"]; o_.rotation_euler = o_["r0"]
        pose_(f / FPS, cam); dm.append(clip_marks(f / FPS)); shoot(os.path.join(OUT, f"d{f:04d}.png"), "DISC", f, cam)
    import json; json.dump(dm, open(os.path.join(OUT, "dmarks.json"), "w"))
    sys.exit(0)

if ANIM and "--pre" in sys.argv:        # 前置きのコマを p0000.png〜 に書き出す
    cam = anim_setup()
    n = int(PRE_DUR * FPS)
    only = arg("--frames", "")
    for f in ([int(x) for x in only.split(",")] if only else [] if "--pmarks" in sys.argv else range(n)):      # --pmarks＝絵は書き出さず、囲む牌の場所だけ作り直す
        fp = os.path.join(OUT, f"p{f:04d}.png")
        for o_ in NAMED.values(): o_.location = o_["p0"]; o_.rotation_euler = o_["r0"]
        hide_tree(bpy.data.objects["player0"]); pre_pose(f / FPS, cam)
        shoot(fp, "PRE", f, cam)
    if (SCENE in ("chi", "pon", "daiminkan", "ron", "kakan", "riichi", "tsumo", "ryukyoku", "kan") or FU) and not only:      # 囲む牌の場所（make_clip.py がのせる）
        import json; pm = []
        if S2 and not S2C: s2_build()
        for f in range(n):
            for o_ in NAMED.values(): o_.location = o_["p0"]; o_.rotation_euler = o_["r0"]
            pre_pose(f / FPS, cam); pm.append(pre_marks(f / FPS))
        json.dump(pm, open(os.path.join(OUT, "pmarks.json"), "w"))
    if SCENE == "dahai" and not only:      # 13枚を数える表示の場所（make_clip.py がのせる）
        import json; pc = []
        for f in range(n):
            for o_ in NAMED.values(): o_.location = o_["p0"]; o_.rotation_euler = o_["r0"]
            pre_pose(f / FPS, cam); pc.append(count_pos())
        json.dump(pc, open(os.path.join(OUT, "pcount.json"), "w"))
    sys.exit(0)

if ANIM and "--intro" in sys.argv:      # 入りのコマだけを i0000.png〜 に書き出す（選手や卓は本題の最初の形のまま）
    cam = anim_setup(); anim_pose(0.0, cam)
    if SCENE in ("chi", "pon") or (S2 and S2C["pre"]["call"]): NAMED["called"].hide_render = True     # 六萬は前置きで上家が切る。入りではまだ河に無い
    n = int(INTRO_DUR * FPS)
    only = arg("--frames", "")
    for f in ([int(x) for x in only.split(",")] if only else range(n)):
        fp = os.path.join(OUT, f"i{f:04d}.png")
        intro_pose(f / n, cam)
        shoot(fp, "INTRO", f, cam)
    sys.exit(0)

if ANIM:
    cam = anim_setup()
    n = int(ANIM_DUR * FPS)
    only = arg("--frames", "")
    todo = [int(x) for x in only.split(",")] if only else range(n)
    if "--marks" in sys.argv:      # 書き出さずに、動く牌が画面のどこにあるかだけを marks.json に（make_clip.py が印をのせるのに使う）
        import json
        from bpy_extras.object_utils import world_to_camera_view
        names = {"m4": "hand_m4", "m5": "hand_m5", "s3": "hand_s3", "m6": "called"}
        out = {}
        for f in range(n):
            anim_pose(f / FPS, cam); bpy.context.view_layer.update()
            d = {}
            for k, nm in names.items():
                v = world_to_camera_view(sc, cam, NAMED[nm].matrix_world @ Vector((0, 0, TT / 2)))
                d[k] = [round(v.x, 4), round(1 - v.y, 4)]
            v = world_to_camera_view(sc, cam, Vector((0, -.66, 1.42))); d["head0"] = [round(v.x, 4), round(1 - v.y, 4)]
            out[f] = d
        json.dump(out, open(os.path.join(OUT, "marks.json"), "w")); print("MARKS", n); sys.exit(0)
    if SCENE == "dahai" and not arg("--frames", ""):      # 河を数える表示の場所（make_clip.py がのせる）
        import json; cc = []
        for f in range(n): anim_pose(f / FPS, cam); cc.append(count_pos())
        json.dump(cc, open(os.path.join(OUT, "count.json"), "w"))
    if SCENE in ("chi", "pon", "daiminkan", "kakan", "riichi") and (not only or "--callmk" in sys.argv):      # 鳴いた牌（横向き）の場所。右端に寄せたあと「横向きの牌は…」で点滅させる（2026-11-28 ユーザーの指定）
        import json; ck = []
        box_ = lambda o: (lambda ps: [round(min(p[0] for p in ps)), round(min(p[1] for p in ps)), round(max(p[0] for p in ps)), round(max(p[1] for p in ps))])([project(q) for q in tile_corners(o, True)])
        for f in range(n):
            anim_pose(f / FPS, cam); bpy.context.view_layer.update()
            if SCENE in ("chi", "pon"):      # チー・ポンは CAMST を使わない（カメラの向きで写す）
                from bpy_extras.object_utils import world_to_camera_view
                o_ = NAMED["called"]; ps_ = [world_to_camera_view(bpy.context.scene, cam, q) for q in tile_corners(o_, False)]
                ps_ = [(v.x * 1080, (1 - v.y) * 1920) for v in ps_]; ck.append([round(min(p[0] for p in ps_)), round(min(p[1] for p in ps_)), round(max(p[0] for p in ps_)), round(max(p[1] for p in ps_))])
            else: ck.append(box_(NAMED["hk10" if SCENE == "kakan" else "hk12" if SCENE == "riichi" else "called"]))      # リーチ＝宣言牌      # 加槓＝重ねた4枚目（上側の牌。2026-11-28 ユーザーの指定）
        json.dump(ck, open(os.path.join(OUT, "callmk.json"), "w"))
        if "--callmk" in sys.argv: print("CALLMK", n); sys.exit(0)
    if SCENE in ("kan", "daiminkan", "kakan", "riichi") and (not only or "--doramk" in sys.argv):      # リーチは表ドラ・裏ドラ      # 元ドラ表示牌・新ドラ表示牌の場所（make_clip.py が札をのせる。2026-11-28 ユーザーの指定）
        import json; dk = []
        box_ = lambda o: (lambda ps: [round(min(p[0] for p in ps)), round(min(p[1] for p in ps)), round(max(p[0] for p in ps)), round(max(p[1] for p in ps))])([project(q) for q in tile_corners(o, True)])
        for f in range(n):
            anim_pose(f / FPS, cam); kd_ = NAMED["ura" if SCENE == "riichi" else "kandora"]
            dk.append({"dora": box_(NAMED["dora"]), "kandora": box_(kd_) if abs(math.cos(kd_.rotation_euler.x)) > .95 and math.cos(kd_.rotation_euler.x) > 0 else None})
        json.dump({"frames": dk, "dora": DORA, "kandora": "m6" if SCENE == "riichi" else "p2"}, open(os.path.join(OUT, "doramk.json"), "w"))
        if "--doramk" in sys.argv: print("DORAMK", n); sys.exit(0)
    if FU:      # 囲む牌の場所（make_clip.py がのせる）。書き出しと一緒に毎回作る。--fumarks なら、これだけ作って終わる
        import json
        mk = []
        for f in range(n): anim_pose(f / FPS, cam); mk.append(marks_at(f / FPS))
        json.dump(mk, open(os.path.join(OUT, "marks.json"), "w"))
        if "--fumarks" in sys.argv: print("MARKS", n); sys.exit(0)
    for f in todo:
        fp = os.path.join(OUT, f"f{f:04d}.png")
        anim_pose(f / FPS, cam)
        shoot(fp, "FRAME", f, cam)
    sys.exit(0)

for name in CAMS:
    if name not in CAM: continue
    sc.camera = add_cam(name)
    r.filepath = os.path.join(OUT, f"{THEME}_{name}_s{STEP}.png")
    t0 = time.time(); bpy.ops.render.render(write_still=True); print("RENDERED", name, round(time.time() - t0, 1), "s", flush=True)

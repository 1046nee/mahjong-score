# -*- coding: utf-8 -*-
"""「点数計算マシン」の部品（machine3d.py が exec で読む。towns3d.py の道具を使う）: 色つきの形・本物の花と木・空と霧・手足の動くウマ・鳥・魚・クラゲ。
**1つの形を、たくさん並べて使い回す**（obj(名前, 形, …)）。毎コマ動かす物は、始めの形を覚えておいて、秒だけから形を決める（描く順で変わらない）"""
import numpy as np
TAU = math.tau; V3 = Vector
def lin(h): return tuple(hexc(h)[:3])
def cmix(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
# ---------------- 空と霧（遠い物が、空の色にとけていく。急に現れる物を作らない） ----------------
def _sky():
    g = bpy.data.node_groups.new("SKY", "ShaderNodeTree"); g.interface.new_socket("z", in_out="INPUT", socket_type="NodeSocketFloat"); g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor"); N = g.nodes; L = g.links; i, o = N.new("NodeGroupInput"), N.new("NodeGroupOutput"); C = {}
    for k in ("bot", "mid", "top"): C[k] = N.new("ShaderNodeRGB"); C[k].name = k
    def ramp(a, b): m = N.new("ShaderNodeMapRange"); m.interpolation_type = "SMOOTHSTEP"; m.inputs["From Min"].default_value = a; m.inputs["From Max"].default_value = b; L.new(i.outputs[0], m.inputs["Value"]); return m
    def mx(f, a, b): m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; L.new(f.outputs[0], m.inputs[0]); L.new(a, m.inputs[6]); L.new(b, m.inputs[7]); return m.outputs[2]
    L.new(mx(ramp(.02, .62), mx(ramp(-.45, .06), C["bot"].outputs[0], C["mid"].outputs[0]), C["top"].outputs[0]), o.inputs[0]); return g
SKY = _sky()
def _fog():
    g = bpy.data.node_groups.new("FOG", "ShaderNodeTree"); g.interface.new_socket("S", in_out="INPUT", socket_type="NodeSocketShader"); g.interface.new_socket("S", in_out="OUTPUT", socket_type="NodeSocketShader"); N, L = g.nodes, g.links; i, o = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    cd = N.new("ShaderNodeCameraData"); st = N.new("ShaderNodeValue"); st.name = "start"; k = N.new("ShaderNodeValue"); k.name = "k"; M = lambda op, a, b=None: (lambda m: (setattr(m, "operation", op), L.new(a, m.inputs[0]), (L.new(b, m.inputs[1]) if hasattr(b, "links") else setattr(m.inputs[1], "default_value", b)) if b is not None else None, m.outputs[0])[-1])(N.new("ShaderNodeMath"))
    d = M("MAXIMUM", M("SUBTRACT", cd.outputs["View Distance"], st.outputs[0]), 0.0); f = M("SUBTRACT", M("MULTIPLY", M("EXPONENT", M("MULTIPLY", M("MULTIPLY", d, k.outputs[0]), -1.0)), -1.0), -1.0)
    ge = N.new("ShaderNodeNewGeometry"); se = N.new("ShaderNodeSeparateXYZ"); L.new(ge.outputs["Incoming"], se.inputs[0]); sk = N.new("ShaderNodeGroup"); sk.node_tree = SKY; L.new(M("MULTIPLY", se.outputs[2], -1.0), sk.inputs[0]); em = N.new("ShaderNodeEmission"); L.new(sk.outputs[0], em.inputs[0]); mx = N.new("ShaderNodeMixShader"); L.new(f, mx.inputs[0]); L.new(i.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return g
FOG = _fog()
def fog_all():
    """全部の材質の最後に、霧をはさむ（1回だけ呼ぶ）"""
    for m in bpy.data.materials:
        if not m.node_tree or "霧" in m.node_tree.nodes: continue
        nt = m.node_tree; out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
        if not out or not out.inputs[0].links: continue
        s = out.inputs[0].links[0].from_socket; g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = FOG; g.name = "霧"; nt.links.new(s, g.inputs[0]); nt.links.new(g.outputs[0], out.inputs[0])
# ---------------- 材質 ----------------
def nmat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]
def vcol(name, rough=.6, emit=0.0, coat=0.0):
    """点ごとの色（mesh の Col）で塗る材質"""
    m, nt, bs = nmat(name); a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; nt.links.new(a.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough
    if coat: bs.inputs["Coat Weight"].default_value = coat
    if emit: nt.links.new(a.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emit
    return m
def alpha_glow(name, col, k, a, soft=0.0):
    """すけて光る材質（光のすじ・クラゲ）。soft＝ふちほど濃くする（マイナスなら、ふちほど薄く＝光のすじ）"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; [N.remove(n) for n in list(N) if n.type != "OUTPUT_MATERIAL"]; o = next(n for n in N if n.type == "OUTPUT_MATERIAL"); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = hexc(col); e.inputs[1].default_value = k; t = N.new("ShaderNodeBsdfTransparent"); x = N.new("ShaderNodeMixShader"); x.inputs[0].default_value = a; L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])
    if soft < 0: lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; m1 = N.new("ShaderNodeMath"); m1.operation = "SUBTRACT"; m1.inputs[0].default_value = 1.0; L.new(lw.outputs["Facing"], m1.inputs[1]); m2 = N.new("ShaderNodeMath"); m2.operation = "POWER"; L.new(m1.outputs[0], m2.inputs[0]); m2.inputs[1].default_value = 2.6; m3 = N.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; L.new(m2.outputs[0], m3.inputs[0]); m3.inputs[1].default_value = a; L.new(m3.outputs[0], x.inputs[0])
    if soft > 0: lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = soft; mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY_ADD"; L.new(lw.outputs["Facing"], mu.inputs[0]); mu.inputs[1].default_value = .75; mu.inputs[2].default_value = a; L.new(mu.outputs[0], x.inputs[0])
    return m
# ---------------- 形を組む ----------------
class Geo:
    """点・面・点の色をためて、1つの形にする"""
    def __init__(s): s.V, s.F, s.C = [], [], []
    def add(s, V, F, C): n = len(s.V); s.V += [tuple(v) for v in V]; s.F += [tuple(q + n for q in f) for f in F]; s.C += [tuple(c[:3]) for c in C]; return s
    def lathe(s, P, n=20, M=None):
        """横から見た線 [(半径, 高さ, 色), …] を、1周回す"""
        V = [(r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z) for r, z, _ in P for k in range(n)]; C = [c for _, _, c in P for _ in range(n)]; F = [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(len(P) - 1) for k in range(n)]; return s.add([M @ V3(v) for v in V] if M else V, F, C)
    def ball(s, p, r, c, sc=(1, 1, 1), nu=10, nv=6, jit=0.0, rn=None):
        V, C = [], []
        for a in range(nv + 1):
            th = math.pi * a / nv
            for k in range(nu): f = TAU * k / nu; q = 1 + (rn.uniform(-jit, jit) if jit else 0); V.append((p[0] + r * sc[0] * q * math.sin(th) * math.cos(f), p[1] + r * sc[1] * q * math.sin(th) * math.sin(f), p[2] + r * sc[2] * q * math.cos(th))); C.append(cmix(c, tuple(x * .72 for x in c), a / nv))
        return s.add(V, [(a * nu + k, (a + 1) * nu + k, (a + 1) * nu + (k + 1) % nu, a * nu + (k + 1) % nu) for a in range(nv) for k in range(nu)], C)
    def tube(s, P, Rr, c, n=7):
        """点 P をつなぐ管（太さ Rr は、数か一覧）"""
        P = [V3(p) for p in P]; Rr = [Rr] * len(P) if not hasattr(Rr, "__len__") else Rr; V = []; C = []
        for k, p in enumerate(P):
            d = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized(); u = d.cross(V3((0, 0, 1)) if abs(d.z) < .9 else V3((1, 0, 0))).normalized(); w = d.cross(u); V += [p + (u * math.cos(TAU * q / n) + w * math.sin(TAU * q / n)) * Rr[k] for q in range(n)]; C += [c if not isinstance(c, list) else c[k]] * n
        return s.add(V, [(a * n + q, a * n + (q + 1) % n, (a + 1) * n + (q + 1) % n, (a + 1) * n + q) for a in range(len(P) - 1) for q in range(n)], C)
    def petal(s, L, w, az, c0, c1, tilt=.35, curl=0.0, cup=.25, notch=0.0, r0=.06, tip=1.0, M=None, n=5, c2=None):
        """花びら1枚。L 長さ・w 幅・az 向き・tilt 立ち上がり（0＝平ら）・curl 先のそり（−で外へたれる）・cup まるみ・notch 先の切れこみ・tip 先の丸さ（小さいほど、とがる）"""
        V, C = [], []; ca, sa = math.cos(az), math.sin(az)
        for a in range(n + 1):
            q = a / n; hw = w * .5 * math.sin(math.pi * min(1, .10 + .90 * q ** .85)) ** (.55 * tip + .12) if q < 1 else w * .5 * .22 * tip; l = L * q
            for b in (-1, -.5, 0, .5, 1):
                r = r0 + l * math.cos(tilt) - (notch * L * (1 - abs(b)) * q ** 6); y = hw * b; z = l * math.sin(tilt) + curl * L * q * q + cup * hw * b * b * math.sin(math.pi * min(q, .85)); V.append((r * ca - y * sa, r * sa + y * ca, z)); c = cmix(c0, c1, min(1, q * 1.25)); C.append(cmix(c, c2, (1 - abs(b)) * (1 - q) * .9) if c2 else c)
        return s.add([M @ V3(v) for v in V] if M else V, [(a * 5 + b, a * 5 + b + 1, (a + 1) * 5 + b + 1, (a + 1) * 5 + b) for a in range(n) for b in range(4)], C)
    def mesh(s, name, m, smooth=True):
        me = bpy.data.meshes.new(name); me.from_pydata(s.V, [], s.F); a = me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="POINT"); a.data.foreach_set("color", [q for c in s.C for q in (*c, 1.0)]); me.materials.append(m); smooth and me.shade_smooth(); return me
def obj(name, me, loc=(0, 0, 0), s=1.0, rot=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, me); add(o); o.location = loc; o.scale = (s,) * 3 if not hasattr(s, "__len__") else s; o.rotation_euler = rot
    if parent: o.parent = parent
    return o
class Yure:
    """やわらかく動く形（水草・魚・クラゲの足）: 始めの点の場所を覚えて、f(始めの点, 秒) の答えを入れる"""
    def __init__(s, o, f): s.o, s.f = o, f; n = len(o.data.vertices); a = np.empty(n * 3); o.data.vertices.foreach_get("co", a); s.V = a.reshape(-1, 3)
    def __call__(s, t): s.o.data.vertices.foreach_set("co", s.f(s.V, t).astype(np.float32).ravel()); s.o.data.update()
# ---------------- 花（本物の花の形。花牌の絵は使わない） ----------------
PET = vcol("m_pet", .55); GRS = vcol("m_grs", .75); _HM = {}
STEM, LEAF, LEAF2 = lin("#4E9A3C"), lin("#3F8E3A"), lin("#6DB34A")
def head(kind, col=None):
    """花の頭（上向き・半径およそ1）。同じ物は1つだけ作る"""
    k = (kind, col)
    if k in _HM: return _HM[k]
    g = Geo(); rn = random.Random(hash_(kind + str(col))); W = lin("#FFFFFF"); Y = lin("#FFD21F"); c = lin(col) if col else W
    def dots(n, r, z, cc, s=.06): [g.ball((r * math.cos(TAU * q / n), r * math.sin(TAU * q / n), z), s, cc, nu=6, nv=4) for q in range(n)]
    if kind == "sakura": [g.petal(.92, .82, TAU * q / 5, lin("#F2789F"), lin("#FFDCE6"), .22, .02, .35, .16, .06) for q in range(5)]; dots(8, .20, .20, Y, .045); g.ball((0, 0, .08), .10, lin("#E0567F"), nu=8, nv=5)
    elif kind == "ume": [g.petal(.78, .88, TAU * q / 5, cmix(c, W, .1), c, .20, .05, .5, 0, .10, 1.4) for q in range(5)]; dots(12, .30, .24, Y, .04); g.ball((0, 0, .08), .14, lin("#F6E27A"), nu=8, nv=5)
    elif kind == "tulip": [g.petal(1.05, .92, TAU * (q + .5 * a) / 3, cmix(c, Y, .35), c, 1.22, .10 - .1 * a, .9, 0, .10 - .03 * a, .8) for a in (0, 1) for q in range(3)]
    elif kind == "nanohana":
        for q in range(26): f = math.acos(1 - .95 * (q + .5) / 26); a = q * 2.4; p = V3((math.sin(f) * math.cos(a), math.sin(f) * math.sin(a), math.cos(f) * .75)) * .82; M = Matrix.Translation(p) @ p.to_track_quat("Z", "Y").to_matrix().to_4x4(); [g.petal(.24, .20, TAU * e / 4 + a, lin("#FFC400"), lin("#FFE83B"), .15, 0, .3, 0, .02, 1.2, M, 2) for e in range(4)]
    elif kind == "tanpopo": [g.petal(.9 - .17 * a, .17, TAU * (q + .5 * a) / 20, lin("#FFB400"), lin("#FFE22E"), .10 + .32 * a, 0, .2, 0, .05, .8, None, 3) for a in range(3) for q in range(20)]
    elif kind == "sumire": [g.petal(.8, .7, a, lin("#5B2FA8"), lin("#8C63E0"), .5, -.1, .3, 0, .05, 1.2, None, 4, W) for a in (.3, 1.3, 2.4, 3.6, 4.9)]
    elif kind == "himawari": [g.petal(.74 - .05 * a, .25, TAU * (q + .5 * a) / 18, lin("#F59A00"), lin("#FFD22B"), .16 + .20 * a, -.10, .25, 0, .42, .7) for a in (0, 1) for q in range(18)]; g.lathe([(0, .16, lin("#4A2A12")), (.22, .17, lin("#5E3515")), (.38, .13, lin("#7A4A1A")), (.47, .02, lin("#6B4015")), (.44, -.06, STEM)], 24); [g.ball((.42 * math.sqrt(q / 60) * math.cos(q * 2.4), .42 * math.sqrt(q / 60) * math.sin(q * 2.4), .165), .024, lin("#A8691F"), nu=5, nv=3) for q in range(60)]
    elif kind == "ajisai":
        for q in range(62): f = math.acos(1 - 1.35 * (q + .5) / 62); a = q * 2.4; p = V3((math.sin(f) * math.cos(a), math.sin(f) * math.sin(a), math.cos(f) * .78)) * .88; M = Matrix.Translation(p) @ p.to_track_quat("Z", "Y").to_matrix().to_4x4(); cc = cmix(c, lin("#C9B6FF"), rn.random() * .55); [g.petal(.17, .19, TAU * e / 4 + a, cmix(cc, W, .35), cc, .12, 0, .2, 0, .01, 1.3, M, 2) for e in range(4)]
    elif kind == "asagao": g.lathe([(.05, -.55, W), (.10, -.25, W), (.26, .0, W), (.55, .16, cmix(c, W, .45)), (.86, .22, c), (1.0, .18, c), (.98, .15, c)], 30); [g.petal(.62, .15, TAU * q / 5, W, cmix(c, W, .6), .30, 0, 0, 0, .18, .7) for q in range(5)]
    elif kind == "kosmos": [g.petal(.86, .52, TAU * q / 8, cmix(c, lin("#A81B6B"), .35), c, .12, .03, .2, .07, .12, 1.3) for q in range(8)]; g.ball((0, 0, .06), .17, lin("#F2A900"), (1, 1, .6)); dots(9, .12, .15, Y, .035)
    elif kind == "kiku": [g.petal(1.0 - .15 * a, .17, TAU * (q + .5 * (a % 2)) / (22 - 2 * a), cmix(c, lin("#C98A00"), .25), c, .06 + .27 * a, .12, .5, 0, .04, .9, None, 4) for a in range(5) for q in range(22 - 2 * a)]
    elif kind == "higan":
        for q in range(7): a = TAU * q / 7; M = Matrix.Translation((.20 * math.cos(a), .20 * math.sin(a), 0)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(.75, 4, "Y"); [g.petal(.72, .10, TAU * e / 6, lin("#B80E1E"), lin("#F03A2E"), .55, -.45, .2, 0, .03, .7, M, 5) for e in range(6)]; [g.tube([M @ V3((0, 0, 0)), M @ V3((.35 * math.cos(TAU * e / 6), .35 * math.sin(TAU * e / 6), .55)), M @ V3((.75 * math.cos(TAU * e / 6), .75 * math.sin(TAU * e / 6), .78))], .010, lin("#F46A4E"), 4) for e in range(6)]
    elif kind == "tsubaki": [g.petal(.92 - .2 * a, .86 - .12 * a, TAU * (q + .5 * a) / 5, cmix(c, lin("#7A0B1C"), .4), c, .25 + .5 * a, .06, .7, .04, .08, 1.5) for a in (0, 1) for q in range(5)]; g.lathe([(.18, .10, lin("#FFF2B8")), (.20, .42, lin("#FFE46B")), (.12, .46, Y), (0, .44, Y)], 14)
    elif kind == "suisen": [g.petal(.86, .48, TAU * q / 6, lin("#FFF7D6"), W, .08, 0, .25, 0, .12, .9) for q in range(6)]; g.lathe([(.12, .04, lin("#FFB300")), (.22, .20, lin("#FFC21A")), (.30, .30, lin("#FFD84A")), (.27, .28, lin("#F59E00")), (.10, .08, lin("#D98500"))], 18)
    elif kind == "momiji": [g.petal(.95 * (1, .92, .70, .70, .92)[q], .30, (q - 0) * TAU / 7 * 1.0 - .0, cmix(c, lin("#7A1408"), .35), c, .05, -.08, .15, 0, .03, .5) for q in (0, 1, 2, -2, -1)]
    elif kind == "yuki": [g.petal(.9, .16, TAU * q / 6, W, W, 0, 0, 0, 0, .03, .8, None, 2) for q in range(6)]
    _HM[k] = g.mesh("hana_" + kind, PET); return _HM[k]
def hash_(s): return sum((i + 1) * ord(ch) for i, ch in enumerate(s)) % 99991      # Python の hash は、起動ごとに変わる（機械ごとに、ちがう花になる）
#            頭の大きさ・茎の高さ・かたむき・葉の形（0 細い葉・1 丸い葉・2 しげみ）・色
HANA = {"tulip": (.27, .80, .10, 0, ("#F0384A", "#FFC21A", "#FF7FA8", "#FFFFFF")), "nanohana": (.30, .95, .15, 1, (None,)), "tanpopo": (.20, .34, .30, 1, (None,)), "sumire": (.17, .30, .6, 1, (None,)), "himawari": (.60, 1.75, .95, 1, (None,)), "ajisai": (.44, .62, .35, 2, ("#5B8DF0", "#9A6BE8", "#F07FB4")), "asagao": (.30, .75, .8, 1, ("#2F5BE0", "#B03CC8", "#F0468A")),
        "kosmos": (.30, 1.05, .7, 0, ("#F06AA8", "#FFFFFF", "#C2277E")), "kiku": (.33, .72, .5, 1, ("#FFC81F", "#FFFFFF", "#E8842B")), "higan": (.42, .95, .15, 0, (None,)), "tsubaki": (.30, .42, .8, 2, ("#E0243C", "#FFFFFF", "#F06A8C")), "suisen": (.24, .62, .9, 0, (None,))}
SEASON = (("tulip", "nanohana", "tanpopo", "sumire"), ("himawari", "ajisai", "asagao"), ("kosmos", "kiku", "higan"), ("tsubaki", "suisen"))
def kuki(kind):
    """茎と葉（高さ1。根もとが0）"""
    k = ("茎", kind)
    if k in _HM: return _HM[k]
    g = Geo(); lt = HANA[kind][3]; g.tube([(0, 0, 0), (.02, .01, .4), (-.01, .0, .75), (0, 0, 1.0)], [.040, .034, .028, .024], STEM, 6)
    if lt == 0: [g.petal(.75, .10, a, STEM, LEAF2, 1.05, -.22, .5, 0, .02, .5, None, 5) for a in (.4, 2.5, 4.4)]
    elif lt == 1: [g.petal(.40, .24, a, STEM, LEAF, .45, -.18, .3, 0, .03, .7, Matrix.Translation((0, 0, z))) for a, z in ((.3, .12), (2.4, .30), (4.4, .48), (1.4, .62))]
    else: [g.petal(.50, .34, a, STEM, cmix(LEAF, lin("#1F5F2E"), .3), .35 + .3 * (q % 2), -.12, .3, 0, .06, .8, Matrix.Translation((0, 0, .1 + .22 * (q % 3)))) for q, a in enumerate(k_ * TAU / 9 for k_ in range(9))]
    _HM[k] = g.mesh("kuki_" + kind, GRS); return _HM[k]
def ki(kind, seed=0):
    """季節の木（高さ およそ4）。枝の先に、本物の花や葉をたくさん付ける"""
    k = ("木", kind, seed)
    if k in _HM: return _HM[k]
    g = Geo(); rn = random.Random(hash_(kind) + seed * 7); wd = lin("#6A4630") if kind != "ume" else lin("#4E3A30"); g.tube([(0, 0, -.2), (.06, 0, .6), (-.05, .05, 1.3), (.02, 0, 1.9)], [.24, .18, .15, .12], wd, 8); T_ = []
    for q in range(8): a = TAU * q / 8 + rn.uniform(-.3, .3); r = rn.uniform(.8, 1.5); z = rn.uniform(2.1, 3.3); e = (r * math.cos(a), r * math.sin(a), z); g.tube([(0, 0, 1.3 + .08 * q), (e[0] * .5, e[1] * .5, z * .72 + .3), e], [.09, .055, .03], wd, 5); T_.append(e)
    T_ += [(0, 0, 3.5), (.5, .3, 3.1), (-.5, -.2, 3.2)]; pal = {"sakura": ("#FFC9DA", "#FFDCE8", "#F9A9C4"), "natsu": ("#3E9B45", "#56B553", "#2F8040"), "momiji": ("#E0431F", "#F07A1E", "#C92A1A"), "icho": ("#FFC62B", "#F5AE17", "#FFD95A"), "ume": ("#F05C8C", "#FF8FB0", "#FFE3EC"), "yukimatsu": ("#F4FAFF", "#E3F1FA", "#FFFFFF")}[kind]
    for e in T_:      # かたまり（下地）
        for _ in range(3 if kind != "ume" else 1): c = lin(rn.choice(pal)); r = rn.uniform(.42, .66) * (.55 if kind == "ume" else 1); g.ball((e[0] + rn.uniform(-.3, .3), e[1] + rn.uniform(-.3, .3), e[2] + rn.uniform(-.2, .3)), r, cmix(c, lin("#8A3C5A") if kind == "sakura" else lin("#20301A"), .22), (1, 1, .82), 11, 7, .10, rn)
    n = {"sakura": 420, "ume": 170, "yukimatsu": 0}.get(kind, 520)
    for q in range(n):      # 表に、花か葉
        e = rn.choice(T_); u = V3((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(.2, 1))).normalized(); p = V3(e) + u * rn.uniform(.52, .80) * (.6 if kind == "ume" else 1); s = rn.uniform(.10, .155); M = Matrix.Translation(p) @ u.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(rn.uniform(0, 6), 4, "Z"); c = lin(rn.choice(pal)); m5 = 5 if kind in ("sakura", "ume", "momiji") else 3
        [g.petal(s, s * (.85 if m5 == 5 else .55), TAU * a / m5, cmix(c, lin("#E0567F"), .35) if m5 == 5 and kind != "momiji" else cmix(c, lin("#3A1A10"), .15), c, .3, 0, .3, .12 if kind == "sakura" else 0, .01, 1.2, M, 1) for a in range(m5)]
    _HM[k] = g.mesh("ki_" + kind, PET); return _HM[k]

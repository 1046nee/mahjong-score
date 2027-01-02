# -*- coding: utf-8 -*-
"""「麻雀牌の、変遷150年」（daihon_hen.py の paihen）の、物の場面。人の出る場面（nokoru・deji・ap_end）は paihen_hito.py。長さは 1＝10cm。
主役は、どの場面でも「一萬」の1枚。材料だけが、紙 → 骨と竹 → 樹脂 → 磁石入り と変わる（**進み具合は、画面の上の表ではなく、一萬そのものの変化で見せる**。2027-01-01 ユーザーの指定）。事実の元は docs/video-ideas.md「28〜30」
背景はどの場面も同じ、くらい紺（札の緑・布の緑と混ざらない色）。光の輪・飛ぶ粒・うしろの照明は使わない（牌が照り返して、木目や字が消える）"""
import kagaku3d as K3, hai3d as HA, takumodel as TM
from kagaku3d import *
from hai3d import futairo, AKA, AO
D = dict(hensen=2.378, op=2.864, kami=3.216, kami_ng=3.101, hone=5.271, hone_ng=3.925, jushi=4.301, jushi_gi=3.692, ura_ng=3.215, jishaku=3.179, jishaku_gi=4.279, ue_ng=2.831, ue=3.468, ue_gi=4.019, matome=2.823)      # 声の長さ（daihon.timeline）と同じ。声を作り直したら、合わせる
KW, KL = .235, .37      # 昔の札の大きさ
# ---- 小さい道具（ほかの動画のファイルが変わっても、止まらないように、ここに持つ） ----
RX = lambda a: Matrix.Rotation(a, 3, "X"); RY = lambda a: Matrix.Rotation(a, 3, "Y"); RZ = lambda a: Matrix.Rotation(a, 3, "Z"); TATSU = RX(math.pi / 2)
sg = lambda t, a, b: cl((t - a) / (b - a)); es = lambda t, a, b: smooth(sg(t, a, b)); pon = lambda t, a, f=26, g=8: math.exp(-(t - a) * g) * math.sin((t - a) * f) if t > a else 0.0
def kara(n, p=(0, 0, 0), rot=(0, 0, 0), par=None, k=1.0): o = add(bpy.data.objects.new(n, None)); o.location = V3(p); o.rotation_euler = rot; o.parent = par; o.scale = (k,) * 3; return o
def hk(p, d, c, r=.10, par=None, rough=.5, e=0, rot=(0, 0, 0), n="hk", metal=0): o = box(V3(p), d, mat("hk" + c + str(e) + str(rough), c, rough, e, metal), rot, r * min(d), par); o.name = n; return o
def T(name, c, p, M=None, k=1.0):
    """名前つきの牌。M＝向き（単位行列で、寝かせて表が上）"""
    o = tile(c, p, (0, 0, 0), k); o.name = name
    if M: o.rotation_euler = M.to_euler()
    return o
def FUDE(tx, p, s, m, rot=(0, 0, 0), par=None):
    c = bpy.data.curves.new("fude", "FONT"); c.font = bpy.data.fonts.load(os.environ.get("CZ_FUDE") or os.environ["CZ_FONT"], check_existing=True); c.body = tx; c.size = s; c.align_x = "CENTER"; c.align_y = "CENTER"; c.materials.append(m); o = add(bpy.data.objects.new("fude", c)); o.location = p; o.rotation_euler = rot; o.parent = par; return o
def fuda_mesh(c="s1"):
    """紙の札（うすい紙に、一索の鳥）。表は +Z"""
    n = c + "kami"
    if n not in X3._T:
        X, Y, d, col = omote(c, (110, 150)); h, w = d.shape; base = np.array(hx("#E9D7A6")[:3]); C = np.where((d > .22)[..., None], np.clip(col, 0, 1) ** 2.2 * .90, base); V = np.stack([X * .90, Y * 1.02, np.full_like(X, .0072)], -1).reshape(-1, 3); I = np.arange(h * w).reshape(h, w); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); k = len(V)
        B = [(sx * KW / 2, sy * KL / 2, z) for z in (-.006, .006) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; G = [(0, 3, 2, 1), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]; me = bpy.data.meshes.new("kami_" + c); me.from_pydata(V.tolist() + B, [], F.tolist() + [tuple(k + q for q in f) for f in G])
        ca = me.color_attributes.new("iro", "FLOAT_COLOR", "POINT"); A = np.concatenate([C.reshape(-1, 3), np.tile(base, (8, 1))]); ca.data.foreach_set("color", np.concatenate([A, np.ones((len(A), 1))], -1).astype(np.float32).ravel()); m = mat("kamiiro", "#E9D7A6", .85); nt = m.node_tree; q = nt.nodes.new("ShaderNodeVertexColor"); q.layer_name = "iro"; nt.links.new(q.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); me.materials.append(m); X3._T[n] = me
    return n
def mafuda(name, i, e):
    """昔の札の絵: 銭（丸）・ひもに通した銭（棒）・萬の字。1枚の親 e に付ける。大きさは KW×KL の2.2倍"""
    s = 2.2; w, h = KW * s, KL * s * 1.15; b = box((0, 0, 0), (w, h, .012), mat("fudagami" + str(i % 3), ("#E9D7A6", "#E2CC96", "#EEDDB2")[i % 3], .85), bev=.004, par=e); b.name = name; ink, red = mat("sumi", "#2A2018", .8), mat("shu_", "#A8342A", .7); fr = [box((x, y, .0065), d, ink, bev=0, par=e) for x, y, d in ((0, h / 2 - .03, (w - .05, .010, .003)), (0, -h / 2 + .03, (w - .05, .010, .003)), (w / 2 - .03, 0, (.010, h - .05, .003)), (-w / 2 + .03, 0, (.010, h - .05, .003)))]; g = i % 3; n = i // 3 % 5 + 1
    [setattr(tama((-w / 2 + .075, h / 2 - .10 - .075 * j, .008), .030, (red, ink, mat("ai", "#2C5A6E", .8))[g], ((1, 1, .1), (.5, 1.2, .1), (1.1, .6, .1))[g], e), "name", f"{name}i{j}") for j in range(1 + n % 3)]      # 左上の、小さな印（扇に開いた時に、ここだけ見える）
    if g == 0: [fuchi((0, h * (.30 - .15 * j), .009), .055, red if j % 2 else ink, .010, 24).__setattr__("parent", e) for j in range(n)]
    elif g == 1: [box((-.10 + .10 * (j % 3), h * (.22 - .34 * (j // 3)), .008), (.030, .22, .004), ink if j % 2 else red, bev=0, par=e) for j in range(n)]
    else: FUDE("一二三四五"[n - 1], (0, h * .25, .008), .27, ink, (0, 0, 0), e); FUDE("萬", (0, -h * .10, .008), .30, red, (0, 0, 0), e)
def furu(c): o = furuhai(c, (0, 0, -90)); bpy.data.objects.remove(o, do_unlink=True); return c + "furu"
KIRI.clear(); K3.FUDA.clear(); M1 = "m1"; YORU = "#33426F"; OKU = 3.45
def ba(dai="nuno", oku=OKU, x=0.0):
    """場所: くらい紺の部屋に、手前から奥の木のふちまでの台。dai＝nuno 緑の布・ki 職人の机・shiro 明るい台"""
    sora(YORU, "#1E2848", 1.0, False); m = TM.MIDORI() if dai == "nuno" else mat("dai_" + dai, dict(ki="#5A3B26", shiro="#8E97A8", kon="#26304E")[dai], .8); box((x, oku / 2 - 6, -.20), (40, oku + 12, .40), m, bev=0).name = "dai"; box((x, oku + .16, -.14), (40, .32, .50), mat("fuchi_ki", "#4A2F20", .6), bev=.06).name = "daifuchi"
def hika(C=(0, 0, .8), s=1.1, k=1.0, warm="#FFE2B8"):
    """左右の前から2つと、上から弱く1つ。うしろからは当てない（寝た牌が、白く照り返すため）"""
    C = V3(C); [light(C + V3(p) * s, C, e * k * s * s, c, z * s) for p, e, c, z in (((-4.4, -4.2, 5.0), 560, warm, 3.2), ((4.8, -3.6, 3.4), 330, "#DCEBFF", 3.0), ((-.6, -1.0, 6.5), 170, "#FFFFFF", 3.4))]
def me(p, t, lens, f=8, sh=-.045): cam(p, t, lens, f); sc.camera.data.shift_y = sh      # 見る所を、画面の上から45%くらいに置く（字幕は73%）
def yama4(r=2.62, k=.80):      # 4辺の山（17枚2段が4つ）
    [T(f"ym{s}_{i}_{j}", "z5", RZ(s * math.pi / 2) @ V3(((i - 8) * TW * k * 1.01, r, TT * k * (j + .5) + .004 * j)), RZ(s * math.pi / 2) @ RX(math.pi), k) for s in range(4) for i in range(17) for j in (0, 1)]
def hero(p, k=6.0, kind="ima", yaw=0.0, pitch=0.0, name="hero", c=M1, roll=0.0):
    """立っている一萬（絵が手前）。kind＝kami 紙・furu 骨と竹・jushi 樹脂（背は青）・ima 今（背は黄色）"""
    e = kara(name, p, (RZ(yaw) @ RY(roll) @ RX(pitch) @ TATSU).to_euler(), None, k); n = fuda_mesh(c) if kind == "kami" else furu2(c) if kind == "furu" else midori_(c) if kind == "jushi" else c
    o = tile(n, (0, 0, 0)); o.name = name + "_" + kind; o.parent = e; return e
def e_(c, par, z=TT / 2 + .004):
    """牌の絵だけ（白い地は無い）。すける牌の表にはる"""
    n = c + "e_only"
    if n not in X3._T:
        X, Y, d, col = omote(c, (200, 270)); h, w = d.shape; V = np.stack([X, Y, np.zeros_like(X)], -1).reshape(-1, 3); I = np.arange(h * w).reshape(h, w); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); F = F[(d.ravel()[F] > .35).any(1)]; me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], F.tolist()); C = np.where((col.max(-1) - col.min(-1) > .25)[..., None], np.array(hx("#D8322B")[:3]), np.array(hx("#15191C")[:3])) if c[0] == "m" else np.clip(col, 0, 1) ** 2.2
        ca = me.color_attributes.new("iro", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", np.concatenate([C, np.ones((h, w, 1))], -1).astype(np.float32).ravel()); m = mat("e_only", "#FFFFFF", .5); q = m.node_tree.nodes.new("ShaderNodeVertexColor"); q.layer_name = "iro"; m.node_tree.links.new(q.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); me.materials.append(m); X3._T[n] = me
    o = add(bpy.data.objects.new("e_", X3._T[n])); o.location = (0, 0, z); o.parent = par; return o
def midori_(c, col="#1F8F62", key="mid"):
    k = c + key
    if k not in X3._T: q = X3.tile_mesh(c).copy(); [q.materials.__setitem__(i, mat("se" + key, col, .3, coat=.4)) for i, m in enumerate(list(q.materials)) if m.name.startswith("back")]; X3._T[k] = q
    return k
def midori_(c, col="#2C66B4", key="ao"):
    """背中の色だけをかえた牌（つやは弱く）"""
    k = c + key
    if k not in X3._T: q = X3.tile_mesh(c).copy(); [q.materials.__setitem__(i, mat("se" + key, col, .55)) for i, m in enumerate(list(q.materials)) if m.name.startswith("back")]; X3._T[k] = q
    return k
kii = lambda c: midori_(c, "#E0A21E", "kii")
def wareta(e, op, name="w", mg=True, c=M1, t=0.0):
    """表と背に割れた、今の牌。op＝開き（0〜1）。中から、2色の磁石。e の中の座標（表は +z）"""
    a = tile(cut(c, (0, 0, -TT * .10), (0, 0, -1), "omo"), (0, 0, .30 * op)); a.parent = e; a.name = name + "omo"; b = tile(cut(c, (0, 0, -TT * .10), (0, 0, 1), "ura"), (0, 0, -.30 * op), (0, .35 * math.sin(t * 1.6) * op, 0)); b.parent = e; b.name = name + "ura"
    if mg and op > .05: j = futairo((0, 0, 0), .080, min(.070, .30 * op), AO, name=name + "j"); j.parent = e
# ---- 1 早がわり ----
HEN = (0, .55, 1.10, 1.65); KH = 6.4; ZH = TL * KH / 2 + .02; YW3 = .62; OP3 = .30
def s_hensen(u=.1):
    t = u * D["hensen"]; i = sum(t >= a for a in HEN) - 1; a = HEN[i]; h = pon(t, a) if i else 0; ba(); yama4(); k = KH * (1 + .05 * h); z = TL * k / 2 + .02 + (.16 * math.exp(-(t - a) * 12) if i else 0)
    if i < 3: hero((0, 0, z), k, ("kami", "furu", "jushi")[i], .30 + .10 * math.sin(t * 1.4), .04 * h)
    else: q = es(t, a, a + .5); wareta(kara("op_", (0, 0, z + .10 * q), (RZ(lerp(.37, YW3, q)) @ TATSU).to_euler(), None, k), OP3 * q + .0005, t=0)
    hika((0, 0, .9), 1.1, 1.25); me((lerp(-1.1, -.6, u), -8.9, 3.6), (0, 0, 1.15), 84, 8, .050)
KIRI["hensen"] = tuple(a / D["hensen"] for a in HEN[1:])
def s_op(u=.7):
    """今の牌が浮いて、表と背に割れる。中から磁石。カメラが寄って、少しまわりこむ"""
    t = u * D["op"]; w = es(t, .05, .95); ba(); yama4(); z = ZH + .10 + .42 * w + .04 * math.sin(t * 2.2) * w; e = kara("op_", (0, 0, z), (RZ(lerp(YW3, 1.02, w) + .10 * math.sin(t * .9) * w) @ TATSU).to_euler(), None, KH); wareta(e, lerp(OP3, .62, w), t=t * w)
    hika((0, 0, 1.6), 1.1, 1.25); me((lerp(-.6, .5, es(t, 0, 2.6)), lerp(-8.9, -8.2, w), lerp(3.6, 2.9, w)), (0, 0, lerp(1.15, 1.62, w)), lerp(84, 68, w), 8, lerp(.050, -.045, w))
# ---- 2 紙 ----
def s_kami(u=.7):
    """机に、昔の札が扇にならぶ。その手前の木の台に、「一萬」の札がよりかかる。となりに、今の一萬"""
    t = u * D["kami"]; ba("ki", 3.9); N = 13; q = es(t, .0, .8)
    for i in range(N): a = (i - (N - 1) / 2) / (N - 1) * 2.2 * lerp(.55, 1, q); e = kara(f"og{i}", RZ(-a) @ V3((0, 1.75, 0)) + V3((0, -.15, .012 + .019 * i)), (0, 0, -a), None, 1.35); mafuda(f"of{i}", i, e)
    v = es(t, .15, .60); w = es(t, 1.05, 1.60); og = .20 * math.sin(math.pi * sg(t, 2.25, 2.95)); ti = .22; K_ = 1.62; HC = KL_ * 2.2 * 1.15 * K_; B = V3((-.72, -1.15, .02)); M = RX(-ti * v - math.pi / 2 * (1 - v)) @ TATSU
    n_ = M @ V3((0, 0, 1)); up = M @ V3((0, 1, 0)); e = kara("fd_", B + up * HC / 2 + V3((0, 0, .012)), M.to_euler(), None, K_); mafuda("fdh", 2, e)
    b = box(B + RX(-ti) @ V3((0, .13, .42)), (.84, .20, .84), mat("dai_momo", "#8A5C38", .6), (-ti, 0, 0), .03); b.name = "yosekake"; b.scale = (max(.001, es(t, .46, .62)),) * 3
    if w > .01: hero((lerp(3.4, .74, w), -1.15, TL * 4.7 / 2 + .02 + .35 * math.sin(math.pi * w)), 4.7, "ima", -.12, og)
    hika((0, -.4, 1), 1.1, 1.25, "#FFDFAE"); z_ = es(t, .7, 2.2); me((lerp(-.9, .3, u), lerp(-7.6, -7.8, z_), lerp(6.4, 4.3, z_)), (0, lerp(.35, -.45, z_), lerp(.30, .78, z_)), lerp(68, 78, z_), 8)
KW_, KL_ = KW, KL
def s_kami_ng(u=.5):
    """立てた札が、1枚目から、ぱたぱたとたおれる。カメラが追う。最後の1枚だけ、少しがんばる"""
    t = u * D["kami_ng"]; ba(); k = 2.9; w = KW_ * k * 1.16; H = KL_ * k; n_ = 9
    for n in range(n_):
        ta = .78 + .115 * n if n < n_ - 1 else 2.30; f = sg(t, ta, ta + .26); f = f * f; yu = .05 * math.sin(t * 15 + n * 2) * (1 - f) * (1 if n < n_ - 1 else 1 + 1.8 * es(t, 1.5, 2.1)); a = math.pi / 2 * (1 - f) - abs(yu); o = tile(fuda_mesh(f"m{n + 1}"), (((n - 4) * w), .1 + math.cos(a) * H / 2, .022 + math.sin(a) * H / 2), (a, 0, 0), k); o.name = f"kf{n}"
    hika((0, 0, .6), 1.1, 1.25); x = lerp(-2.1, 2.35, es(t, .70, 2.25)); me((x - .5, -6.6, 3.0), (x, .25, .46), 76, 8)
# ---- 3 骨と竹 ----
def ami(P, y0, y1, m, name, par=None):
    """横の形 P [(x, z)] を、y の向きにのばした物"""
    n = len(P); V = [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P]; F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); o = add(bpy.data.objects.new(name, me)); o.parent = par; b = o.modifiers.new("b", "BEVEL"); b.width = .02; b.segments = 3; return o
FUSHI = {1: (.055, -.070)}      # 節の場所（牌の長さの向き）。1番＝一萬だけ、節が2本
def takeiro(i):
    """竹の背中: たての細い筋と、横の節。i ごとに、筋の色・節の場所がちがう"""
    n = f"takeiro{i}"; m = bpy.data.materials.get(n)
    if m: return m
    rd = random.Random(i * 7 + 3); c1, c2 = (("#D9B36A", "#B98540"), ("#E3C27C", "#A8742F"), ("#CDA257", "#9C6B2E"), ("#DDBB78", "#B07E3C"))[i % 4]; m = mat(n, c1, .7); nt = m.node_tree; N = nt.nodes.new; K = nt.links.new; tc = N("ShaderNodeTexCoord")
    def noise(s, sc_):
        mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = sc_; mp.inputs["Location"].default_value = (rd.uniform(-9, 9), rd.uniform(-9, 9), 0); K(tc.outputs["Object"], mp.inputs[0]); q = N("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = s; q.inputs["Detail"].default_value = 2; K(mp.outputs[0], q.inputs[0]); return q.outputs["Fac"] if "Fac" in q.outputs else q.outputs[0]
    r = N("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = hx(c2); r.color_ramp.elements[1].color = hx(c1); r.color_ramp.elements[0].position = .38; r.color_ramp.elements[1].position = .60; K(noise(1.0, (95, 3.5, 1)), r.inputs[0]); col = r.outputs[0]
    sp = N("ShaderNodeSeparateXYZ"); K(tc.outputs["Object"], sp.inputs[0])
    def mth(op, a, b):
        q = N("ShaderNodeMath"); q.operation = op; [K(v, q.inputs[j]) if not isinstance(v, (int, float)) else setattr(q.inputs[j], "default_value", v) for j, v in enumerate((a, b))]; return q.outputs[0]
    for y0 in FUSHI.get(i, (rd.choice((-1, 1)) * rd.uniform(.035, .11),) if i % 3 else ()):
        d = mth("ABSOLUTE", mth("SUBTRACT", mth("ADD", sp.outputs["Y"], mth("MULTIPLY", mth("MULTIPLY", sp.outputs["X"], sp.outputs["X"]), .5)), y0), 0)
        for wd, cc in ((.016, "#EBD49A"), (.0062, "#5E3A16")):
            mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; K(mth("LESS_THAN", d, wd), mx.inputs[0]); K(col, mx.inputs[6]); mx.inputs[7].default_value = hx(cc); col = mx.outputs[2]
    K(col, nt.nodes["Principled BSDF"].inputs["Base Color"]); return m
def takepai(c, i):
    k = f"{c}take{i}"
    if k not in X3._T: q = X3.tile_mesh(furu(c)).copy(); [q.materials.__setitem__(j, takeiro(i)) for j, m in enumerate(list(q.materials)) if m.name.startswith("furutake")]; X3._T[k] = q
    return k
furu2 = lambda c: takepai(c, 1)
_om = K3.omote
def horu(q, k, at, c=M1):
    """左から q（0〜1）まで彫れた牌（寝かせた形。骨と竹）。彫れた所だけ、みぞと色がある"""
    def f(c_, n=(330, 440)): X, Y, d, col = _om(c_, n); return X, Y, np.where(X / TW + .5 < q, d, 0), col
    K3.omote = f
    try: return mizo(c, k, mat("furuhone", "#E8DAB4", .5, sss=.1), .020, 1.0, takeiro(1), at, (260, 340))
    finally: K3.omote = _om
HT = 4.9; HK = (2.13, 2.78, 2.95, 3.85, 4.30)      # はまり始め・はまる・彫り始め・彫り終わり・立つ
def s_hone(u=.7):
    """竹の板のうしろから、骨の板が、みぞですっとはまる → 丸い手が、小さな刀で一萬を彫る → ぴたっと立つ"""
    t = u * D["hone"]; ba("ki", 3.9); k = HT; w, l, h = TW * k / 2, TL * k / 2, TT * k; zc = h * .45; yw = .42
    if t < HK[2] - .05:
        q = es(t, HK[0], HK[1]); hit = pon(t, HK[1], 26, 9); s, d_ = .34, .16; b = kara("ita", (0, 0, .02), (0, 0, yw)); ho, ta = mat("furuhone", "#E8DAB4", .6, sss=.1), takeiro(1); ami([(-w, 0), (w, 0), (w, zc), (s * .72, zc), (s, zc - d_), (-s, zc - d_), (-s * .72, zc), (-w, zc)], -l, l, takeiro(1), "take", b); o = ami([(-w, zc), (-s * .70, zc), (-s * .97, zc - d_ * .95), (s * .97, zc - d_ * .95), (s * .70, zc), (w, zc), (w, h), (-w, h)], -l, l, ho, "hone_", b); o.location = (0, (1 - q) * 2.15 + .05 * math.sin(t * 2) * (1 - q), .004 + .03 * abs(hit) + .02 * (1 - q))
    elif t < HK[3] + .05:
        q = sg(t, HK[2], HK[3]); g = kara("horuG", (0, 0, .02), (0, 0, yw)); a = set(sc.objects); horu(q, k, (0, 0, 0)); [setattr(o, "parent", g) for o in list(sc.objects) if o not in a]; x = (q - .5) * TW * k * .92; yy = .46 * math.sin(t * 17); R_ = kara("katana", (x, yy, h + .012), (.35, .62, 0), g); bou((0, 0, 0), (0, 0, .34), .004, mat("ha", "#D5DDE0", .3, metal=.9), .05, R_).name = "ha"; bou((0, 0, .32), (0, 0, 1.15), .075, mat("tuka", "#8A3A22", .6), .085, R_).name = "tuka"
        hd = kara("teG", (.02, 0, .86), (0, 0, 0), R_); tama((0, 0, 0), .24, mat("hada", K3.SKIN, .55, sss=.15), (1, .95, 1.05), hd).name = "te"; bou((.16, .04, .10), (.75, .20, .46), .17, mat("sode_s", "#3F5573", .8), .21, hd).name = "sode"; bou((.70, .19, .43), (3.4, .9, 2.0), .21, mat("sode_s", "#3F5573", .8), .27, hd).name = "ude"
        rd = random.Random(5); P = []
        for i in range(16):      # 削りくず（少しだけ。手前の机に落ちて、字の上には残らない）
            t0 = HK[2] + .05 + i * .05; s_ = t - t0
            if 0 < s_ < 9: x0 = (sg(t0, HK[2], HK[3]) - .5) * TW * k; f = min(1, s_ / .35); P.append((x0 + rd.uniform(-.25, .25) * f, lerp(-l * .5, -l - rd.uniform(.25, .7), f), max(.03, h + .25 * math.sin(math.pi * f) - h * f * f)))
            else: rd.uniform(0, 1), rd.uniform(0, 1)
        if P: tsubu(P, .026, mat("kezuri", "#F6EED8", .9), 6, list(range(len(P)))).parent = g
    else: v = es(t, HK[3] + .05, HK[4]); M = .5 * math.pi * (1 - v); c_, s_ = math.cos(math.pi / 2 * (1 - v)), math.sin(math.pi / 2 * (1 - v)); H2, T2 = TL * k / 2, TT * k / 2; hero((0, 0, .02 + c_ * H2 + s_ * T2 + .06 * abs(pon(t, HK[4], 14, 7))), k, "furu", lerp(yw, .22, v), -M)
    hika((0, 0, .7), 1.0, 1.25, "#FFE0B0"); a, b = es(t, 1.9, 2.9), es(t, HK[3], HK[4] + .1); P_ = V3((-2.0, -6.4, 4.6)).lerp(V3((-1.5, -5.0, 3.9)), a).lerp(V3((lerp(.2, .7, u), -6.9, 2.5)), b); me(P_, V3((0, .75, .5)).lerp(V3((0, 0, .62)), a).lerp(V3((0, 0, .90)), b), lerp(lerp(60, 66, a), 74, b), 7)
K3.FUDA["hone"] = [("骨", (-.55, 1.75, 1.0), .05, .38), ("竹", (-.35, -.75, .5), .05, .38)]
TN = 2.14
def s_hone_ng(u=.6):
    """裏向きの牌6枚。1枚をめくると一萬（その竹は、節が2本）→ 次の局。相手の手牌の裏に、同じ模様 → 回すと、やっぱり一萬"""
    t = u * D["hone_ng"]; ba()
    if t < TN:
        k = 3.7; W3 = TW * k * 1.14; L3 = TL * k * 1.12; f = es(t, .12, .50) * (1 - es(t, .98, 1.36))
        for i, (c, j) in enumerate((("p3", 2), ("s7", 4), ("z2", 5), ("p8", 7), (M1, 1), ("s4", 8))): b = j == 1; x, y = (i % 3 - 1) * W3, (.5 - i // 3) * L3; o = tile(takepai(c, j), (x, y, TT * k / 2 + .02 + (.85 * math.sin(math.pi * (f if f < 1 else 1)) if b else 0)), (0, math.pi * (1 - f) if b else math.pi, 0), k); o.name = f"hn{i}"
        hika((0, 0, .5), 1.1, 1.15); z_ = es(t, 1.15, 1.9); me((lerp(-.5, .1, u * 2), lerp(-5.4, -4.6, z_), lerp(6.4, 5.4, z_)), (0, lerp(0, -.35, z_), .2), lerp(56, 60, z_), 7); return
    s = t - TN; k = 3.0; w = TW * k * 1.06; f = es(t, 3.02, 3.42); ho = .22 * abs(pon(t, 3.44, 11, 6))
    for i, (c, j) in enumerate((("p1", 4), ("s2", 7), ("z5", 2), (M1, 1), ("m9", 8), ("z7", 5), ("p6", 10))): b = j == 1; e = kara(f"ht{i}", ((i - 3) * w, -.85 * es(t, 2.80, 3.05) if b else 0, TL * k / 2 + .02 + (ho if b else 0)), (RZ(math.pi * (1 - f) if b else math.pi) @ TATSU).to_euler(), None, k); o = tile(takepai(c, j), (0, 0, 0)); o.parent = e; o.name = f"hu{i}"
    hika((0, 0, .5), 1.1, 1.2); z_ = es(t, TN, 3.3); me((lerp(1.5, .2, z_), lerp(-6.6, -5.8, z_), lerp(2.6, 2.1, z_)), (0, lerp(0, -.3, z_), .58), 62, 7)
KIRI["hone_ng"] = TN / D["hone_ng"]; K3.FUDA["hone_ng"] = [("節が、2本", (.25, -.75, .75), 1.42 / 3.925, 2.12 / 3.925), ("同じ、2本", (.10, -.10, 1.04), 2.25 / 3.925, 2.95 / 3.925)]
# ---- 4 樹脂 ----
JU0 = 1.36
def s_jushi(u=.5):
    """真珠の首かざり → 型の中へ、同じ材料の白い粉 → 上から押す → まっ白な牌に、一萬"""
    t = u * D["jushi"]
    if t < JU0:
        ba("kon"); sh = mat("shinju", "#FBF3EC", .22, coat=.8, sss=.2); N = 36; R = 1.15; ti = .95; C = V3((0, .1, 1.35)); M = RX(ti); b = box(C + M @ V3((0, 0, -.19)), (3.5, 3.1, .16), mat("biro", "#7A2438", .95), (ti, 0, 0), .06); b.name = "biroudo"; box((0, 1.0, .55), (2.6, .5, 1.1), mat("biro2", "#571828", .9), bev=.05).name = "biro_ashi"
        for i in range(N): a = TAU * i / N - math.pi / 2; r = .070 + .050 * (1 + math.cos(a + math.pi / 2)) / 2; y_ = .05 * math.sin(t * 5) * math.exp(-t) if i == 0 else 0; tama(C + M @ V3((R * math.cos(a) * .92 + y_, R * math.sin(a), r - .11)), r, sh).name = f"sj{i}"
        hika((0, 0, 1.2), 1.0, 1.15); q = u * D["jushi"] / JU0; me((lerp(-1.1, .5, q), lerp(-6.6, -5.9, q), lerp(3.6, 3.2, q)), (0, 0, 1.35), 62, 8); return
    ba("shiro"); k = 4.6; w, l, h = TW * k, TL * k, TT * k; st, dk = mat("hagane", "#6F7B86", .45, metal=.6), mat("hagane2", "#3E4854", .5, metal=.5); ko = mat("kona", "#FBF6EE", .9); y0 = .75
    [box((s * (w / 2 + .20), y0, h * .55), (.38, l + .78, h * 1.1), st, bev=.03) for s in (-1, 1)]; [box((0, y0 + s * (l / 2 + .20), h * (.55 if s > 0 else .30)), (w, .38, h * (1.1 if s > 0 else .60)), st, bev=.03) for s in (-1, 1)]; box((0, y0, .03), (w + .76, l + .76, .06), dk, bev=.02)
    fl = sg(t, 1.42, 2.22); dn = es(t, 2.30, 2.58); up = es(t, 2.85, 3.15)
    if t < 2.85:      # 粉がたまる → 押されて、平らになる
        H_ = lerp(.05, h * .80, fl); box((0, y0, .06 + H_ / 2), (w - .02, l - .02, H_), ko, bev=0).name = "kona_"; c_ = .30 * fl * (1 - dn)
        if c_ > .01: [tama((.18 * i * (-1) ** i, y0 + .22 * ((i * 2) % 3 - 1), .06 + H_), .34, ko, (1.1, 1.3, c_ * (1 - .1 * i))).__setattr__("name", f"koyama{i}") for i in range(3)]
        if t < 2.30:      # 粉の流れ（小さい粒が、まっすぐ落ちる）
            rd = random.Random(7); P, I = [], []
            for n in range(420): t0 = 1.30 + .80 * n / 420; q = t - t0; z = 4.2 - 7.5 * q; rx, ry = rd.gauss(0, .07), rd.gauss(0, .07); (q > 0 and z > .10 + H_) and (P.append((rx, y0 + ry, z)), I.append(n))
            if P: tsubu(P, .036, ko, 6, I)
    zb = lerp(lerp(5.5, h * .80 + .06, dn), 6.2, up)
    if t > 2.2 and zb < 6.1: box((0, y0, zb + 1.5), (w - .04, l - .04, 3.0), st, bev=.02).name = "osu"
    if t >= 2.85:
        v1, v2 = es(t, 3.12, 3.42), es(t, 3.36, 3.80); z = lerp(lerp(h * .52, 1.55, v1), TL * k / 2 + .02, es(t, 3.50, 3.86)) + .05 * abs(pon(t, 3.86, 14, 7)); e = kara("dekita", (0, lerp(y0, -1.05, v2), z), (RZ(.22 * v2) @ RX(math.pi / 2 * v2)).to_euler(), None, k); o = tile(midori_(M1), (0, 0, 0)); o.parent = e; o.name = "dekita_"
    hika((0, 0, 1.0), 1.1, 1.05); z_ = es(t, 3.0, 3.9); me((lerp(-1.6, .6, sg(t, JU0, 4.3)), lerp(-6.0, -7.6, z_), lerp(6.6, 3.0, z_)), (0, lerp(.60, -.6, z_), lerp(.70, .95, z_)), lerp(76, 80, z_), 8)
KIRI["jushi"] = JU0 / D["jushi"]; K3.FUDA["jushi"] = [("真珠と、同じ材料", (.14, .75, 1.9), 1.50 / 4.301, 2.20 / 4.301)]
def s_jushi_gi(u=.6):
    """9枚の、青い背中。まん中の一萬が、ぱたんと伏せる → どれも同じ。カメラが、まわりこむ"""
    t = u * D["jushi_gi"]; ba(); k = 3.3; W3 = TW * k * 1.14; L3 = TL * k * 1.12; f = es(t, .45, .90)
    for i, c in enumerate(("p3", "s7", "z2", "p8", M1, "s4", "z5", "p1", "m9")): b = i == 4; o = tile(midori_(c), ((i % 3 - 1) * W3, (1 - i // 3) * L3, TT * k / 2 + .02 + (.62 * math.sin(math.pi * f) if b else 0)), (0, math.pi * f if b else math.pi, 0), k); o.name = f"jg{i}"
    hika((0, 0, .5), 1.1, 1.15); z_ = es(t, .9, 3.5); a = lerp(-.10, .62, z_); R = lerp(6.0, 5.2, z_); me((R * math.sin(a), -R * math.cos(a), lerp(6.6, 4.3, z_)), (0, 0, .15), 50, 7)
K3.FUDA["jushi_gi"] = [("一萬は、どれ？", (0, .1, .85), .62)]
# ---- 5 磁石 ----
UR0 = 1.42
def s_ura_ng(u=.7):
    """牌の表と裏 → 卓の口から、山がせり上がる。ところどころ、表を向いた牌"""
    t = u * D["ura_ng"]; ba()
    if t < UR0:
        k = 4.6; f = es(t, .62, 1.02)
        for i, (x, fu) in enumerate(((-.78, 0), (.78, 1))): o = tile(kii(M1), (x, 0, TT * k / 2 + .02 + .72 * math.sin(math.pi * f)), (0, math.pi * (f if fu == 0 else 1 - f), 0), k); o.name = f"ou{i}"
        hika((0, 0, .5), 1.1, 1.15); me((lerp(-.7, .1, t / UR0), -5.6, 6.0), (0, 0, .25), 72, 7); return
    k = 2.5; w = TW * k * 1.02; q = es(t, 1.46, 2.06); L = ("s4", "p5", "z3", "s8", M1, "m6", "p2", "s3", "z6"); UP = (1, 4, 7); h1 = TT * k; z0 = lerp(-2.2 * h1, .02, q); box((0, 0, -.004), (9 * w + .30, TL * k + .24, .012), mat("ana", "#05070C", .9), bev=0).name = "ana"; n_ = es(t, 2.26, 2.5)
    for j in (0, 1):
        for i, c in enumerate(L):
            up = j == 1 and i in UP; z = z0 + h1 * (j + .5) + .005 * j + (.34 * n_ if up and i == 4 else 0) + .05 * abs(pon(t, 2.06, 20, 8)) * j; o = tile(kii(c if j else "p9"), ((i - 4) * w, 0, z), (0, 0 if up else math.pi, 0), k); o.name = f"ur{j}{i}"
    hika((0, 0, .5), 1.1, 1.2); z_ = es(t, 1.9, 3.1); me((lerp(-1.7, .2, z_), lerp(-6.0, -4.9, z_), lerp(4.4, 4.5, z_)), (lerp(-.35, 0, z_), 0, .42), 60, 7)
KIRI["ura_ng"] = UR0 / D["ura_ng"]
def s_jishaku(u=.7):
    """寝かせた牌が、表のふたと背に分かれている。間へ、磁石が上から入る → ふたが下りて、ぱちん"""
    t = u * D["jishaku"]; ba(); k = 5.4; a, b = es(t, 1.40, 1.98), es(t, 2.30, 2.58); zc = TT * k / 2 + .02; yw = .35; e = kara("ireru", (0, 0, zc + .05 * abs(pon(t, 2.58, 20, 8))), (0, 0, yw), None, k); op = 1 - b
    o = tile(cut(kii(M1), (0, 0, -TT * .10), (0, 0, 1), "ura"), (0, 0, 0)); o.parent = e; o.name = "irura"; p = tile(cut(kii(M1), (0, 0, -TT * .10), (0, 0, -1), "omo"), (0, .17 * op, .30 * op), (.72 * op, 0, 0)); p.parent = e; p.name = "iromo"
    if b < .999: j = futairo((.26 * (1 - es(t, 1.30, 1.72)), -.05 * (1 - a), lerp(.12, -TT * .10 + .026, es(t, 1.66, 2.0)) + .006 * math.sin(t * 3) * (1 - a)), .078, .050, AO, name="irj"); j.parent = e
    hika((0, 0, 1.0), 1.1, 1.2); z_ = es(t, 2.2, 3.0); me((lerp(-1.3, .4, u), lerp(-7.4, -6.8, z_), lerp(4.4, 5.4, z_)), (0, 0, lerp(.95, .55, z_)), lerp(70, 76, z_), 8)
KG = 4.9; GT = (.55, 1.05, 1.64, 1.95, 2.35, 2.62, 2.80)      # 下の磁石が来る・押し合う・回り始め・…・下りる・着く・皿の絵
def danmen(th, z, hi=0.0):
    """横から切った牌（切り口が手前）。th＝回る角度（0＝表が上）。中に2色の磁石（表が上の時、赤が下）"""
    e = kara("dan", (0, 0, z), (0, th, 0), None, KG); o = tile(cut(kii(M1), (0, 0, 0), (0, -1, 0), "yoko"), (0, 0, 0)); o.parent = e; o.name = "dan_"; h_ = .046; zs = -TT * .10; [setattr(box((0, -.0005, (a + b) / 2), (TW - .016, .004, b - a), mat("dan" + c, c, .7), bev=0, par=e), "name", "dk" + c) for a, b, c in ((-TT / 2 + .008, zs, "#D89A1C"), (zs, TT / 2 - .008, "#F1EDE2"))]; [setattr(box((0, 0, s * h_ / 2), (.130, .012, h_), mat("kyoku" + c + f"{hi * (c == AO):.1f}", c, .5, .25 + 1.6 * hi * (c == AO)), bev=0, par=e), "name", "dj" + c) for s, c in ((1, AO), (-1, AKA))]; return e
def yaji(n, x, z, L, c="#FFD23C"):
    """上向きの、太い矢印"""
    m = mat("yaji", c, .5, 1.2); L > .05 and (setattr(bou((x, -.1, z), (x, -.1, z + L * .62), .055, m), "name", n), setattr(bou((x, -.1, z + L * .58), (x, -.1, z + L), .15, m, .004), "name", n + "s"))
def s_jishaku_gi(u=.3):
    """牌を横から切った絵: 赤と赤が押し合う → 浮いて、くるり → 青と赤が引き合って、着く → 皿の上で、表向きの牌だけが、つぎつぎ裏返る"""
    t = u * D["jishaku_gi"]
    if t < GT[6]:
        sora(YORU, "#1E2848", 1.0, False); w, h = TW * KG, TT * KG; zt = .60; z0 = zt + .03 + h / 2; q = es(t, GT[1], GT[1] + .22); f = es(t, GT[2], GT[2] + .46); d = es(t, GT[4], GT[5]); hi = z0 + .42 * q + .30 * math.sin(math.pi * f); th = math.pi * f; z = lerp(hi, z0, d) + .012 * math.sin(t * 30) * q * (1 - f); danmen(th, z, math.exp(-abs(t - GT[5]) * 7) if t > GT[4] else 0)
        box((0, .3, zt - .05), (7.5, 1.6, .10), mat("taku_ita", "#2F8F62", .8), bev=.01).name = "ita"; box((0, -.52, zt - .05), (7.5, .05, .12), mat("ita_f", "#6E4A30", .7), bev=.01).name = "itaf"; x = lerp(-3.2, 0, es(t, .05, GT[0])); zj = zt - .42; [setattr(box((x, -.2, zj + s * .11), (.82, .55, .22), mat("sita" + c, c, .5, .25), bev=.01), "name", "sj" + c) for s, c in ((1, AKA), (-1, AO))]; box((x, -.2, zj - .28), (.95, .6, .12), mat("dai_j", "#55607A", .6), bev=.02).name = "jdai"
        a_ = q * (1 - es(t, GT[2] + .05, GT[2] + .30)); [yaji(f"ya{s}", s * .98, zt + .08, .95 * a_) for s in (-1, 1)]
        hika((0, -.5, .9), 1.0, 1.25); z_ = es(t, .6, 2.6); me((lerp(-.5, .35, z_), -8.0, 1.75), (0, 0, lerp(.92, 1.05, z_)), lerp(84, 96, z_), 9); return
    ba(); s = t - GT[6]; cyl((0, 0, .10), 2.28, .20, mat("sara", "#55607A", .6), 96, .04).name = "sara"; cyl((0, 0, .215), 2.12, .03, mat("sara2", "#C9D2DE", .8), 96, .01).name = "sara2"; k = 2.5; ro = s * .35
    for i, c in enumerate((M1, "p5", "z6", "s3", "m9", "p2", "s7")):
        a = TAU * i / 6 + .3; p = V3((1.48 * math.cos(a), 1.48 * math.sin(a), 0)) if i else V3((0, 0, 0)); t0 = {2: .10, 5: .36, 0: .74}.get(i); q = es(s, t0, t0 + .36) if t0 is not None else 1; e = kara(f"jm{i}", RZ(ro) @ p + V3((0, 0, .235 + TT * k / 2 + .68 * math.sin(math.pi * q))), (RZ(ro + (a + .5 if i else 0)) @ RY(math.pi * q)).to_euler(), None, k); o = tile(kii(c), (0, 0, 0)); o.parent = e; o.name = f"jn{i}"
    hika((0, 0, .6), 1.15, 1.2); me((lerp(-.9, .3, s / 1.48), -6.4, 5.6), (0, 0, .25), 62, 7)
KIRI["jishaku_gi"] = GT[6] / D["jishaku_gi"]; _G = D["jishaku_gi"]
K3.FUDA["jishaku_gi"] = [("赤と赤", (.35, -.5, .80), 1.02 / _G, 1.66 / _G), ("青と赤", (.35, -.5, .75), 2.45 / _G, 2.79 / _G), ("表向き", (-.35, -.2, 1.35), .10 / _G, .95 / _G)]
# ---- 6 逆さま ----
UB = {0: 1.45, 2: 1.75, 4: 2.05}
def s_ue_ng(u=.6):
    """手牌の5枚のうち、3枚が逆さま。1枚ずつ、前へ出て、半分回って、列へもどる"""
    t = u * D["ue_ng"]; ba(); k = 3.5; w = TW * k * 1.05
    for i, c in enumerate((M1, "p7", "m7", "z1", "s3")):
        t0 = UB.get(i); a = es(t, t0, t0 + .16) - es(t, t0 + .46, t0 + .62) if t0 else 0; r = es(t, t0 + .14, t0 + .48) if t0 else 0; o = kara(f"ue{i}", ((i - 2) * w, -.60 * a, TL * k / 2 + .02 + .16 * math.sin(math.pi * r)), (RX(-.10) @ RY(math.pi * (1 - r) if t0 else 0) @ TATSU).to_euler(), None, k); g = tile(kii(c), (0, 0, 0)); g.parent = o; g.name = f"ug{i}"
    hika((0, -.4, .7), 1.1, 1.2); z_ = es(t, .2, 1.5); me((lerp(-2.6, .2, z_), lerp(-6.0, -7.4, z_), lerp(2.6, 3.3, z_)), (lerp(-.95, 0, z_), 0, .62), lerp(70, 55, z_), 7)
K3.FUDA["ue_ng"] = [("逆さま", (-1.95, -.1, 1.25), .05, .46)]
ZR = .0205 * 1.7
def s_ue(u=.6):
    """一萬の表の半分が、横へ開く。背の半分の中に、磁石。まん中の白い線から、磁石が、すっとずれる"""
    t = u * D["ue"]; ba(); k = 6.0; zc = TL * k / 2 + .02; o1, o2 = es(t, .18, .50), es(t, .42, .95); s = es(t, 2.17, 2.55) + .25 * pon(t, 2.55, 15, 7); x0 = .86 * o2; e = kara("ut", (x0, 0, zc), TATSU.to_euler(), None, k); b = tile(cut(kii(M1), (0, 0, -TT * .10), (0, 0, 1), "ura"), (0, 0, 0)); b.parent = e; b.name = "utura"; f = kara("uf", (-.86 * o2, -.70 * math.sin(math.pi * min(1, o1 * .5 + o2 * .5)) if o2 < 1 else 0, zc), TATSU.to_euler(), None, k); g = tile(cut(kii(M1), (0, 0, -TT * .10), (0, 0, -1), "omo"), (0, 0, 0)); g.parent = f; g.name = "utomo"
    yz = TT * .10 * k; j = cyl((x0, yz - .05, zc - ZR * k * s), .42, .10, mat("uj", AKA, .45, .25), 64, .01); j.rotation_euler = (math.pi / 2, 0, 0); j.name = "uj"
    m = es(t, 1.0, 1.3); m > .01 and setattr(box((x0, yz - .16, zc), (1.46 * m, .02, .035), mat("mannaka", "#FFFFFF", .5, 1.6), bev=0), "name", "mannaka"); s > .2 and setattr(box((x0, yz - .16, zc - ZR * k * s), (.84, .02, .035), mat("zure", "#FFD23C", .5, 1.4), bev=0), "name", "zure")
    hika((0, 0, 1.1), 1.1, 1.2); z_ = es(t, 1.2, 2.5); me((lerp(-.9, .8, z_), lerp(-8.8, -7.4, z_), lerp(3.2, 2.2, z_)), (lerp(0, .12, z_), 0, lerp(1.12, 1.10, z_)), lerp(76, 70, z_), 9)
K3.FUDA["ue"] = [("まん中", (1.5, -.2, 1.07), .36, .60), ("2ミリ（絵は大きく）", (1.20, -.2, .86), .68)]
def suke(e, n, t=0):
    """中の磁石が見える一萬（白い体・うすい字・手前に磁石）。e の中の座標"""
    k = M1 + "usuiji_"
    if k not in X3._T: e_(M1, e); q = X3._T[M1 + "e_only"].copy(); q.materials.clear(); q.materials.append(mat("usuiji", "#AEB6C4", .7)); X3._T[k] = q; [bpy.data.objects.remove(o, do_unlink=True) for o in list(e.children)]
    o = tile(nuri(M1, mat("usuitai", "#E9EDF2", .6), "usui"), (0, 0, 0)); o.parent = e; o.name = n + "t"; g = add(bpy.data.objects.new(n + "e", X3._T[k])); g.location = (0, 0, TT / 2 + .004); g.parent = e; j = cyl((0, -ZR * 1.5, TT / 2 + .010), .060, .014, mat("uj", AKA, .45, .25), 48, .002); j.parent = e; j.name = n + "j"
def s_ue_gi(u=.6):
    """ベルトの上を、一萬が流れて、門をくぐる。逆さまの1枚は、うしろへ押し出される。正しい向きの牌は、通る"""
    t = u * D["ue_gi"]; ba("kon", 4.6); k = 3.5; zb = .32; zc = zb + .01 + TL * k / 2; yb = -.2; box((0, yb, zb / 2), (12, .90, zb), mat("beruto", "#3B4256", .8), bev=.02).name = "beruto"
    st = es(t, .10, .95) * 1.9 + es(t, 2.60, 3.35) * 1.9; X0 = (-1.9 * .0 - .0, 1.9, 3.8); ps = es(t, 2.03, 2.40); ot = sg(t, 2.36, 2.80)
    for i, x in enumerate(X0):
        gy = i == 1; xx = (x if not gy else 1.9) - st if not gy else 1.9 - min(st, 1.9); e = kara(f"bt{i}", (xx, yb + (1.45 * ps + .35 * ot if gy else 0), zc - (2.6 * ot * ot if gy else 0)), (RX(-1.1 * ot if gy else 0) @ RY(math.pi if gy else 0) @ TATSU).to_euler(), None, k); (not gy or ot < 1) and suke(e, f"bs{i}")
    hk((0, 2.1, .05), (2.2, 1.5, .12), "#05070C", .1, None, .9, n="otoshi")
    hn = es(t, 1.0, 1.15) * (1 - es(t, 2.45, 2.60)); ok = es(t, 3.15, 3.30); c = "#FF8A2A" if hn > .5 else "#58E08C" if ok > .5 or t < .25 else "#8C97AC"; fr = mat("mon", "#D7DEE8", .5); [setattr(box((s * .72, yb + .10, 1.02), (.16, .30, 2.04), fr, bev=.03), "name", f"mon{s}") for s in (-1, 1)]; box((0, yb + .10, 2.08), (1.60, .34, .26), fr, bev=.05).name = "monu"; box((0, yb - .09, 2.08), (.95, .05, .13), mat("ramp" + c, c, .5, 2.2), bev=.02).name = "ramp"
    pu = es(t, 1.98, 2.36) * (1 - es(t, 2.44, 2.66)); hk((0, yb - 1.35 + 1.05 * pu, zb + .24), (.50, .10, .34), "#FFB03A", .2, None, .5, n="osu_i"); bou((0, yb - 1.95 + 1.05 * pu, zb + .24), (0, yb - 1.40 + 1.05 * pu, zb + .24), .05, mat("osu_b", "#AEB8C8", .5)).name = "osu_b"; box((0, yb - 2.0, .28), (.44, .5, .48), mat("osu_d", "#4A5470", .7), bev=.05).name = "osu_d"
    hika((0, 0, 1.1), 1.1, 1.2); z_ = es(t, .7, 1.8); b = es(t, 1.9, 2.3); me((lerp(lerp(1.5, .5, z_), -1.9, b), lerp(lerp(-8.4, -7.2, z_), -7.6, b), lerp(2.9, 3.7, b)), (0, lerp(0, .25, b), 1.02), lerp(lerp(68, 84, z_), 74, b), 8)
K3.FUDA["ue_gi"] = [("磁石が、上にある", (.20, -.55, 1.22), 1.10 / 4.019, 1.95 / 4.019)]
def s_matome(u=.6):
    """紙・骨と竹・樹脂の一萬が、年の順に、開いた今の牌の中へ入る → ぱちんと閉じて、始めの一萬にもどる"""
    t = u * D["matome"]; ba(); cl_ = es(t, 1.78, 1.98); dn = es(t, 1.95, 2.30); op = .60 * (1 - cl_) + .0005; k = lerp(4.4, KH, dn); z1 = 2.30; z = lerp(z1, TL * k / 2 + .02, dn) + .05 * abs(pon(t, 2.30, 16, 7)); y = lerp(.9, 0, dn); e = kara("mt", (0, y, z), (RZ(lerp(.95, .30, dn)) @ TATSU).to_euler(), None, k)
    wareta(e, op, name="mt", t=0) if cl_ < 1 else tile(M1, (0, 0, 0)).__setattr__("parent", e)
    for i, kd in enumerate(("kami", "furu", "jushi")):
        t0 = .30 + .42 * i; q = sg(t, t0, t0 + .55); s = smooth(q); p = V3(((i - 1) * 1.12, -1.3, 0)).lerp(V3((0, .9, 0)), smooth((q - .30) / .55)); kk = 3.0 * (1 - .97 * smooth((q - .30) / .68))
        if q < 1: hero((p.x, p.y, lerp(TL * 3.0 / 2 + .02, 3.45, smooth(q / .55)) - (3.45 - z1) * smooth((q - .68) / .32)), kk, kd, .12 + 2.0 * s * (i == 0), 0, f"mk{i}")
    hika((0, 0, 1.3), 1.15, 1.25); me((lerp(.9, -.5, es(t, 0, 2.6)), -9.0, lerp(3.4, 3.5, dn)), (0, 0, lerp(1.72, 1.15, dn)), lerp(72, 84, dn), 8)
SH = {k: globals()["s_" + k] for k in D}
if __name__ == "__main__": main(SH, {})

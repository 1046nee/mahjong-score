# -*- coding: utf-8 -*-
"""「麻雀牌の、変遷150年」（daihon_hen.py の paihen）の、物の場面。人の出る場面（nokoru・deji・ap_end）は paihen_hito.py。長さは 1＝10cm。
主役は、どの場面でも「一萬」の1枚。材料だけが、紙 → 骨と竹 → 樹脂 → 磁石入り と変わる。事実の元は docs/video-ideas.md「28〜30」"""
import kagaku3d as K3, hai3d as HA
from kiroku3d import *
from hai3d import futairo, AKA, AO, SUKE, nisyoku, jishaku
from tabi3d import fuda_mesh, furu, mafuda
D = dict(hensen=2.38, op=2.96, kami=3.26, kami_ng=2.19, hone=4.44, hone_ng=3.52, jushi=4.17, jushi_gi=3.56, ura_ng=2.45, jishaku=3.2, jishaku_gi=3.98, ue_ng=1.97, ue=4.71, matome=2.62)
KIRI.clear(); K3.FUDA.clear(); M1 = "m1"
def hero(p, k=6.0, kind="ima", yaw=0.0, pitch=0.0, name="hero", c=M1, roll=0.0):
    """立っている一萬（絵が手前）。kind＝kami 紙・furu 骨と竹・jushi 樹脂（背は緑）・ima 今（背は黄色）・suke すけて磁石が見える"""
    e = kara(name, p, (RZ(yaw) @ RY(roll) @ RX(pitch) @ TATSU).to_euler(), None, k); n = fuda_mesh(c) if kind == "kami" else furu(c) if kind == "furu" else midori_(c) if kind == "jushi" else nuri(c, SUKE(), "sk") if kind == "suke" else c
    o = tile(n, (0, 0, 0)); o.name = name + "_" + kind; o.parent = e
    if kind == "suke": j = futairo((0, 0, 0), .085, .075, AO, name=name + "j"); j.parent = e; w = fuchi((0, 0, .04), .092, mat("jisw", "#7FE3FF", .5, 5), .006, 48); w.parent = e; e_(c, e)
    return e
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
def wareta(e, op, k=1.0, name="w", mg=True, c=M1, t=0.0):
    """表と背に割れた、今の牌。op＝開き（0〜1）。中から、2色の磁石。e の中の座標（表は +z）"""
    a = tile(cut(c, (0, 0, -TT * .10), (0, 0, -1), "omo"), (0, 0, .30 * op)); a.parent = e; a.name = name + "omo"; b = tile(cut(c, (0, 0, -TT * .10), (0, 0, 1), "ura"), (0, 0, -.30 * op), (0, .5 * math.sin(t * 1.6) * op, 0)); b.parent = e; b.name = name + "ura"
    if mg and op > .02: j = futairo((0, 0, 0), .080, .070, AO, name=name + "j"); j.parent = e; j.rotation_euler = (0, t * 1.5 * op, 0); w = fuchi((0, 0, 0), .115, mat("jisw", "#7FE3FF", .5, 5), .005, 48); w.parent = e
# ---- 1 早がわり ----
HEN = (0, .55, 1.10, 1.65); KH = 6.4; ZH = TL * KH / 2 + .02
def s_hensen(u=.1):
    t = u * D["hensen"]; i = sum(t >= a for a in HEN) - 1; a = HEN[i]; h = pon(t, a) if i else 0; c = ("#8A5A2C", "#6E7A3A", "#C98A5A", "#3E8F9C")[i]; room(c, iro(c, "#000000", .62), .7); taku(); k = KH * (1 + .10 * h); kd = ("kami", "furu", "jushi", "suke")[i]; hero((0, 0, TL * k / 2 + .02 + (.45 * math.exp(-(t - a) * 12) if i else 0)), k, kd, .30 + .10 * math.sin(t * 1.4), .05 * h)
    [T(f"mk{j}", x, (-1.95 + .30 * j if j < 5 else .75 + .30 * (j - 5), -1.75, .10), RZ(.15 * math.sin(j * 7)), .95) for j, x in enumerate(("m2", "m3", "p5", "z6", "s7", "z1", "p9", "s1", "m9", "z7"))]
    if i: wa("waH", (0, 0, .03), 2.2, (t - a) / .40, mat("wah", "#FFE27A", .5, 4))
    akari((0, 0, .9), 1.15, 1.35); cam((lerp(-1.3, -.7, u), -8.4, 3.9), (0, 0, 1.12), 72, 8)
KIRI["hensen"] = tuple(a / D["hensen"] for a in HEN[1:])
def s_op(u=.7):
    """今の牌が浮いて、表と背に割れる。中から磁石"""
    t = u * D["op"]; w = es(t, .10, .95); room(iro("#3E8F9C", "#123A44", w), iro("#17383E", "#04141A", w), .6); taku(); z = ZH + .55 * w + .05 * math.sin(t * 2.2) * w; e = kara("op_", (0, 0, z), (RZ(lerp(.35, 1.02, w) + .10 * math.sin(t * .9) * w) @ TATSU).to_euler(), None, KH); wareta(e, w * .62, t=t)
    akari((0, 0, 1.6), 1.2, 1.25); point((-.6, -2.0, 2.4), 45 * w, "#7FE3FF", .3); cam((lerp(-.7, .1, w), -8.6, lerp(3.9, 3.0, w)), (0, 0, lerp(1.12, 1.70, w)), lerp(72, 66, w), 8)
# ---- 2 紙 ----
def s_kami(u=.7):
    """昔の札が扇に開く。手前に、「萬」の札と、今の一萬"""
    t = u * D["kami"]; room("#6B4526", "#20110A", .6); box((0, 0, -.2), (30, 30, .4), mat("mousen", "#7A2B26", .95), bev=0); q = es(t, .05, .75); N = 15
    for i in range(N): a = (i - (N - 1) / 2) / (N - 1) * 2.3 * q; e = kara(f"og{i}", V3((0, 1.05 - .01 * i, .05)) + RY(a) @ V3((0, 0, 1.62)), (RY(a) @ TATSU).to_euler(), None, 1.35); mafuda(f"of{i}", i, e)
    v = es(t, .55, .95); w = es(t, 1.25, 1.75); og = .16 * math.sin(math.pi * sg(t, 2.35, 2.95)); e = kara("fd_", (lerp(0, -.68, w), -.75, .93 * v + .02), (RX(-.05) @ RZ(.06) @ TATSU).to_euler(), None, max(.001, 1.72 * v)); mafuda("fdh", 2, e)
    if w > .01: hero((lerp(2.6, .72, w), -.80, TL * 4.7 / 2 + .02 + .5 * math.sin(math.pi * w)), 4.7, "ima", -.12, -og * 1.4 + .0)
    akari((0, -.4, 1), 1.1, 1.2, "#FFDFAE"); cam((lerp(-.5, .4, u), -8.6, 3.1), (0, 0, 1.18), 64, 8)
def s_kami_ng(u=.5):
    """札を14枚立てる → 1枚目から、ぱたぱたとたおれる。最後の1枚だけ、少しがんばる"""
    t = u * D["kami_ng"]; room("#8F4A3A", "#2A0F0C", .6); taku(yama=False); k = 2.45; L = ("m1", "m2", "m3", "m4", "m5", "m6", "m7"); w = KW_ * k * 1.12
    for r in range(2):
        for i in range(7):
            n = r * 7 + i; up = es(t, -.25 + .045 * n, .05 + .045 * n); ta = .92 + .055 * n if n < 13 else 1.72; f = sg(t, ta, ta + .24); f = f * f; yu = .10 * math.sin(t * 17 + n) * up * (1 - f) * (1 if n < 13 else 1 + 1.6 * es(t, 1.1, 1.6)); a = math.pi / 2 * (up * (1 - f)) + yu * .6; y0 = .75 - r * 1.35; H = KL_ * k; p = V3(((i - 3) * w, y0 + math.cos(a) * H / 2, .02 + max(0, math.sin(a)) * H / 2 + .008 * (1 if f == 1 else 0))); o = tile(fuda_mesh(L[(i + r * 3) % 7]), p, (a, 0, .03 * math.sin(n * 5)), k); o.name = f"kf{n}"
    akari((0, -.2, .6), 1.1, 1.25); cam((lerp(-.6, .3, u), -7.4, 4.7), (0, .15, .40), 58, 7)
KW_, KL_ = .235, .37
# ---- 3 骨と竹 ----
def ami(P, y0, y1, m, name, par=None):
    """横の形 P [(x, z)] を、y の向きにのばした物"""
    n = len(P); V = [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P]; F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); o = add(bpy.data.objects.new(name, me)); o.parent = par; b = o.modifiers.new("b", "BEVEL"); b.width = .02; b.segments = 3; return o
def mokume(i, c1="#C28A45", c2="#7A4A1E", s=9.0):
    """竹の背中の木目（i ごとに、ちがう形）"""
    n = f"mokume{i}"; m = bpy.data.materials.get(n)
    if m: return m
    m = mat(n, c1, .45, coat=.25); nt = m.node_tree; rd = random.Random(i * 7 + 3); tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (rd.uniform(-9, 9), rd.uniform(-9, 9), rd.uniform(-9, 9)); mp.inputs["Rotation"].default_value = (0, 0, rd.uniform(-.35, .35)); mp.inputs["Scale"].default_value = (1, .28, 1); w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = s * rd.uniform(.7, 1.3); w.inputs["Distortion"].default_value = rd.uniform(3, 9); w.inputs["Detail"].default_value = 2; w.inputs["Detail Scale"].default_value = 1.4; r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = hx(c2); r.color_ramp.elements[1].color = hx(c1); r.color_ramp.elements[0].position = .25; r.color_ramp.elements[1].position = .75
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], w.inputs[0]); nt.links.new(w.outputs["Color"], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); return m
def takepai(c, i):
    k = f"{c}moku{i}"
    if k not in X3._T: q = X3.tile_mesh(furu(c)).copy(); [q.materials.__setitem__(j, mokume(i)) for j, m in enumerate(list(q.materials)) if m.name.startswith("furutake")]; X3._T[k] = q
    return k
_om = K3.omote
def horu(q, k, at, c=M1):
    """左から q（0〜1）まで彫れた牌（寝かせた形。骨と竹）。彫れた所だけ、みぞと色がある"""
    def f(c_, n=(330, 440)): X, Y, d, col = _om(c_, n); return X, Y, np.where(X / TW + .5 < q, d, 0), col
    K3.omote = f
    try: return mizo(c, k, mat("furuhone", "#E8DAB4", .5, sss=.1), .020, 1.0, mokume(1), at, (260, 340))
    finally: K3.omote = _om
HT = 4.9
def s_hone(u=.7):
    """骨の板と竹の板が、みぞではまり合う → 小さな刀が、一萬を彫る → ぴたっと立つ"""
    t = u * D["hone"]; room("#6E7A3A", "#1E240E", .6); box((0, 0, -.2), (30, 30, .4), mat("dai_ki", "#5B3A22", .7), bev=0); k = HT; w, l, h = TW * k / 2, TL * k / 2, TT * k; zc = h * .45
    if t < 1.42:
        q = es(t, .15, 1.0); hit = pon(t, 1.0, 26, 9); s, d_ = .34, .16; b = kara("ita", (0, 0, .02), (0, 0, .30)); ho, ta = mat("furuhone", "#E8DAB4", .5, sss=.1), mokume(1); ami([(-w, 0), (w, 0), (w, zc), (s * .72, zc), (s, zc - d_), (-s, zc - d_), (-s * .72, zc), (-w, zc)], -l, l, ta, "take", b); o = ami([(-w, zc), (-s * .70, zc), (-s * .97, zc - d_ * .95), (s * .97, zc - d_ * .95), (s * .70, zc), (w, zc), (w, h), (-w, h)], -l, l, ho, "hone_", b); o.location = (0, -(1 - q) * 2.3, .004 + .03 * hit)
        wa("waJ", (0, 0, .03), 1.8, (t - 1.0) / .38, mat("wah", "#FFE27A", .5, 4))
    elif t < 3.42:
        q = sg(t, 1.50, 3.20); g = kara("horuG", (0, 0, .02), (0, 0, .30)); a = set(sc.objects); horu(q, k, (0, 0, 0)); [setattr(o, "parent", g) for o in list(sc.objects) if o not in a]; x = (q - .5) * TW * k; yy = .52 * math.sin(t * 15); p = V3((x, yy, h + .02)); na = kara("katana", p, (.55, .42 + .06 * math.sin(t * 15), 0), g); bou((0, 0, 0), (0, 0, .42), .004, mat("ha", "#D5DDE0", .2, metal=.9), .06, na).name = "ha"; bou((0, 0, .40), (0, 0, 1.55), .085, mat("tuka", "#8A3A22", .6), .10, na).name = "tuka"
        rd = random.Random(5); P, I = [], []
        for i in range(70):
            t0 = 1.55 + i * .023; s_ = t - t0
            if 0 < s_ < 9: x0 = (sg(t0, 1.50, 3.20) - .5) * TW * k; vx, vy = rd.uniform(-.5, .5), rd.uniform(-1.1, -.2); z = h + 1.1 * s_ - 3.2 * s_ * s_; y_ = .5 * math.sin(t0 * 15) + vy * min(s_, .9); P.append((x0 + vx * min(s_, .9), y_, max(z, h + .02 if abs(y_) < l and abs(x0 + vx * min(s_, .9)) < w else .02))); I.append(i)
        if P: tsubu(P, .022, mat("kezuri", "#F6EED8", .9), 6, I).parent = g
    else: v = es(t, 3.42, 3.80); hero((0, lerp(0, .0, v), .02 + abs(math.sin(math.pi / 2 * v)) * TL * k / 2 * v + (1 - v) * h / 2 + .10 * abs(pon(t, 3.80, 14, 7))), k, "furu", .30 - .1 * v, -(math.pi / 2) * (1 - v)); wa("waT", (0, 0, .03), 1.9, (t - 3.80) / .4, mat("wah", "#FFE27A", .5, 4))
    akari((0, 0, .7), 1.0, 1.25, "#FFE0B0"); z_ = es(t, 3.3, 3.9); c = es(t, 1.2, 1.8) * (1 - z_); cam((lerp(-1.5, .3, u), lerp(-5.6, -6.2, z_), lerp(4.0, 2.9, z_)), (0, 0, lerp(.42, .86, z_)), lerp(58, 60, c), 6)
def s_hone_ng(u=.6):
    """裏向きの牌。木目が、1枚ずつちがう → 1枚が光って、めくると一萬"""
    t = u * D["hone_ng"]; room("#8F4A3A", "#2A0F0C", .55); taku(yama=False); k = 3.0; W3 = TW * k * 1.07; L3 = TL * k * 1.07; BAD = 5; f = es(t, 2.30, 2.78); g = es(t, 1.55, 1.8)
    for i, c in enumerate(("p3", "s7", "z2", "p8", "m6", "m1", "s4", "z5", "p1", "s2", "m9", "z7")):
        x, y = (i % 4 - 1.5) * W3, (1 - i // 4) * L3; b = i == BAD; a = math.pi * (1 - f) if b else math.pi; z = TT * k / 2 + .02 + (.75 * math.sin(math.pi * f) + .25 * g * (1 - f) if b else 0); o = tile(takepai(c, i), (x, y, z), (0, a, 0), k * (1 + (.16 * g if b else 0))); o.name = f"hn{i}"
        if b and g > .01: e = fuchi((x, y, .06), .1, mat("hikaru_n", "#FFD23C", .5, 6), .05, 4, (0, 0, math.pi / 4)); e.scale = (TW * k * 7.6 * g, TL * k * 7.6 * g, 1)
    akari((0, 0, .5), 1.1, 1.2); z_ = es(t, .7, 1.7); cam((lerp(-.3, .1, u), lerp(-5.6, -4.3, z_), lerp(6.6, 5.4, z_)), (0, 0, .2), 56, 6)
# ---- 4 樹脂 ----
def s_jushi(u=.5):
    """にせ物の真珠の首かざり → 玉がほどけて、型の中へ → 上から押す → まっ白な牌に、一萬"""
    t = u * D["jushi"]; q = es(t, 1.6, 2.1); room(iro("#C98A8A", "#C98A5A", q), iro("#4A2430", "#3A2012", q), .7); box((0, 0, -.2), (30, 30, .4), mat("shiro_d", "#B99A8E", .6), bev=0); sh = mat("shinju", "#FBF3EC", .16, coat=1.0, sss=.2); N = 34; w, l, h = TW * 4.6, TL * 4.6, TT * 4.6; up = es(t, 1.35, 1.75); st, dk = mat("hagane", "#9AA4A9", .28, metal=.9), mat("hagane2", "#59636A", .36, metal=.9)
    mz = lerp(-1.4, 0, up); de = es(t, 3.05, 3.55)
    if up > .01: [box((s * (w / 2 + .20), 0, h * .55 + mz), (.38, l + .8, h * 1.1), st, bev=.03) for s in (-1, 1)]; [box((0, s * (l / 2 + .20), h * .55 + mz - (.0 if s > 0 else h * .30)), (w, .38, h * 1.1 if s > 0 else h * .5), st, bev=.03) for s in (-1, 1)]; box((0, 0, .02 + mz), (w + .7, l + .7, .06), dk, bev=.02)
    n_in = 0
    for i in range(N):      # 首かざりの玉（まん中ほど大きい）
        a = TAU * (i + .5) / N - math.pi / 2; r = .105 + .055 * (1 - abs(((i + .5) / N * 2) % 2 - 1)) if False else .10 + .06 * (1 + math.cos(a + math.pi / 2)) / 2; y = es(t, .02, .5); p0 = V3((1.35 * math.cos(a), .25, 1.75 + 1.25 * math.sin(a) + .04 * math.sin(t * 2.4 + i * .3))); o = abs((i + .5) - N / 2) / (N / 2); t0 = 1.72 + .020 * ((i * 13) % N); s = sg(t, t0, t0 + .42)
        rd = random.Random(i); P1 = V3((rd.uniform(-.42, .42) * w, rd.uniform(-.40, .40) * l, .12 + .10 * (i % 4))); p = p0.lerp(P1, s) + V3((0, -.5 * math.sin(math.pi * s), 1.1 * math.sin(math.pi * s) * (1 - s)))
        if t < 2.62: tama(p, r, sh).name = f"sj{i}"
    if t < 1.75: sen([(1.35 * math.cos(a), .25, 1.75 + 1.25 * math.sin(a)) for a in np.linspace(0, TAU, 60)], .012, mat("ito", "#E8D8C8", .8), True)
    if t >= 1.9:      # 上の型が下りて、押す → 上がる
        o_ = es(t, 2.25, 2.62) * (1 - es(t, 2.80, 3.10)); zb = lerp(3.8, h * .98, o_); box((0, 0, zb + .45), (w - .03, l - .03, .9), st, bev=.02).name = "osu"; box((0, 0, zb + 1.2), (w + .8, l + .8, .6), dk, bev=.05).name = "osu2"
    if t >= 2.62: v = de; e = kara("dekita", (0, lerp(0, -.35, v), lerp(h / 2 + .05, TL * 4.6 / 2 + 1.05, v)), (RZ(.22 * v) @ RX(math.pi / 2 * v)).to_euler(), None, 4.6); o = tile(midori_(M1), (0, 0, 0)); o.parent = e; o.name = "dekita_"; wa("waS", (0, .3, TL * 2.3 + 1.05), 1.7, (t - 3.5) / .45, mat("wah", "#FFE27A", .5, 4), (math.pi / 2, 0, 0))
    akari((0, 0, 1.2), 1.15, 1.25, "#FFE8D8"); cam((lerp(-.7, .4, u), lerp(-8.4, -7.8, q), lerp(3.4, 4.6, q)), (0, 0, lerp(1.7, 1.25, q)), 62, 8)
def s_jushi_gi(u=.6):
    """一萬を伏せて、混ぜる → 背中が全部同じで、もう分からない"""
    t = u * D["jushi_gi"]; room("#3E9F7C", "#0E3328", .6); taku(yama=False); k = 3.0; W3 = TW * k * 1.16; L3 = TL * k * 1.12; S = [(x, y) for y in (1, 0, -1) for x in (-1, 0, 1)]; pos = list(range(9)); f = es(t, .45, .85); SW3 = ((4, 1), (0, 5), (1, 8), (3, 7), (8, 2), (6, 4), (2, 3), (5, 7)); P = [V3((S[i][0] * W3, S[i][1] * L3, 0)) for i in range(9)]
    for n, (a, b) in enumerate(SW3):
        q = sg(t, .95 + .20 * n, 1.22 + .20 * n)
        if q <= 0: break
        ia, ib = pos.index(a), pos.index(b); A, B = V3((S[a][0] * W3, S[a][1] * L3, 0)), V3((S[b][0] * W3, S[b][1] * L3, 0)); s = smooth(q); nn = V3((-(B - A).y, (B - A).x, 0)) * .30 * math.sin(math.pi * s); P[ia] = A.lerp(B, s) + nn + V3((0, 0, .45 * math.sin(math.pi * s))); P[ib] = B.lerp(A, s) - nn; pos[ia], pos[ib] = (b, a)
    for i, c in enumerate(("p3", "s7", "z2", "p8", "m1", "s4", "z5", "p1", "m9")): b = i == 4; a = math.pi * f if b else math.pi; o = tile(midori_(c), P[i] + V3((0, 0, TT * k / 2 + .02 + (.7 * math.sin(math.pi * f) if b else 0))), (0, a, 0), k); o.name = f"jg{i}"
    if t > 2.75:
        for i in range(9): q = es(t, 2.75 + .03 * i, 2.95 + .03 * i); q > .01 and ji("？", (S[i][0] * W3, S[i][1] * L3, TT * k + .04), .42 * q, "#FFFFFF", .6, (0, 0, 0), n=f"hatena{i}")
    akari((0, 0, .5), 1.1, 1.25); cam((lerp(-.6, .5, u), -5.0, 6.0), (0, -.05, .1), 56, 6)
# ---- 5 磁石 ----
def s_ura_ng(u=.7):
    """せり上がってきた山が、表と裏のまざったまま"""
    t = u * D["ura_ng"]; room("#8F4A3A", "#2A0F0C", .55); taku(yama=False); k = 1.95; w = TW * k * 1.012; q = es(t, .10, .70); rd = random.Random(4); L = [f"{s}{n}" for s in "mps" for n in range(1, 10)]; rd.shuffle(L); box((0, 0, .0), (9 * w + .5, TL * k + .22, .03), mat("ana", "#0A1512", .8), bev=.0)
    for r, y0 in enumerate((0,)):
        for j in (0, 1):
            for i in range(9):
                n = j * 9 + i; up = n in (1, 4, 6, 11, 13, 14, 17); c = M1 if n == 13 else L[n]; h = .22 * abs(pon(t, .95 + .05 * i, 15, 7)) * j * up; z = lerp(-1.4, 0, q) + TT * k * (j + .5) + .02 + h + (.42 * es(t, 1.45, 1.75) if n == 13 else 0); o = tile(midori_(c, "#E0A21E", "kii"), ((i - 4) * w, 0, z), (0, 0 if up else math.pi, 0), k * (1 + .25 * (es(t, 1.45, 1.75) if n == 13 else 0))); o.name = f"ur{n}"
                b = up and es(t, 1.0 + .05 * i, 1.2 + .05 * i) * j
                if b and b > .01: e = fuchi(((i - 4) * w, 0, z + TT * k / 2 + .02), .1, mat("aka_w", "#FF4A2C", .5, 3), .03, 4, (0, 0, math.pi / 4)); e.scale = (TW * k * 6.6 * b, TL * k * 6.6 * b, 1); e.name = f"aw{n}"
    box((0, -1.2, -.02), (30, 1.4, .06), TA.TM.MIDORI(), bev=0); akari((0, 0, .5), 1.1, 1.25); cam((lerp(-.7, .3, u), -5.4, 4.5), (0, 0, .30), 56, 6)
JK0 = 1.30
def s_jishaku(u=.7):
    """割れた牌の中に、磁石が入って、閉じる → 回る皿の上で、表向きの牌だけが、つぎつぎ裏返る"""
    t = u * D["jishaku"]; room("#1D6A7C", "#07232E", .6)
    if t < JK0:
        taku(yama=False); op = 1 - es(t, .70, 1.0); e = kara("ireru", (0, 0, 1.55 + .05 * abs(pon(t, 1.0, 24, 8))), (RZ(.85) @ TATSU).to_euler(), None, 5.4); wareta(e, .62 * op + .001, mg=False); f = es(t, .10, .62); j = futairo((0, lerp(.52, 0, f), 0), .080, .070, AO, name="irj"); j.parent = e
        if t > .98: wa("waI", (0, 0, 1.55), 1.5, (t - 1.0) / .3, mat("wac", "#7FE3FF", .5, 4), (math.pi / 2, 0, .85))
        akari((0, 0, 1.5), 1.1, 1.25); cam((lerp(-.4, .1, u * 2), -7.2, 2.9), (0, 0, 1.55), 66, 7); return
    s = t - JK0; cyl((0, 0, -.06), 2.45, .12, glass("banS", "#9FE0D0", .55, .06), 96, .03); cyl((0, 0, -.55), 2.9, .10, mat("banU", "#0E3A33", .7), 96, .02); ro = s * .55; k = 2.35; n = 0
    for i, c in enumerate(("m1", "p5", "z6", "s3", "m9", "p2", "s7", "z1")):
        a = TAU * i / 7 + ro if i else 0; p = V3((1.68 * math.cos(a), 1.68 * math.sin(a), 0)) if i else V3((0, 0, 0)); fu = i in (0, 2, 3, 5, 7); t0 = {2: .12, 5: .32, 3: .52, 7: .72, 0: 1.05}.get(i, 9); q = es(s, t0, t0 + .34); up = math.sin(math.pi * sg(s, t0 - .10, t0 + .40)); th = 0 if fu else math.pi; th = math.pi * q if fu else math.pi; e = kara(f"jm{i}", p + V3((0, 0, TT * k / 2 + .02 + .62 * up)), (RZ(a + (.4 if i else ro * .3)) @ RY(th)).to_euler(), None, k); o = tile(nuri_se(c, SUKE(), "skse") if False else c, (0, 0, 0)); o.parent = e; o.name = f"jn{i}"
        if fu and up > .02: point(p + V3((0, 0, .15)), 7 * up, "#FF7A4A", .08); w_ = fuchi(p + V3((0, 0, .03)), .52, mat("oshi_w", "#FF6A3C", .5, 5), .02 * up + .001, 48)
        j = futairo(p + V3((0, 0, -.32)), .17, .16, AKA, name=f"jt{i}")
    akari((0, 0, .6), 1.15, 1.25); cam((lerp(-.8, .2, u), -6.4, 5.2), (0, -.05, .15), 62, 7)
KIRI["jishaku"] = JK0 / D["jishaku"]
_tl = HA.tile
def _t1(c, *a, **k): return _tl(M1 if c == "z7" else c, *a, **k)
GI = (1.62, 2.72)
def s_jishaku_gi(u=.3):
    """赤と赤が押し合う → 浮いて、くるり → 青と赤が引き合って、止まる（全自動卓の中の動画と同じ絵）"""
    t = u * D["jishaku_gi"]; HA.tile = _t1
    try: HA.s_omote(lerp(.10, 1, t / GI[0])) if t < GI[0] else HA.s_ura((t - GI[0]) / (GI[1] - GI[0])) if t < GI[1] else HA.s_hiku(lerp(.10, 1, (t - GI[1]) / (D["jishaku_gi"] - GI[1])))
    finally: HA.tile = _tl
K3.FUDA["jishaku_gi"] = [("牌の中の磁石", (0, -.6, 1.85), .06, .38), ("卓の下の磁石", (0, -.6, .60), .16, .40), ("押し合う", (.95, -.6, 1.15), .28, .44), ("引き合う", (.0, -.6, 1.05), .80)]
# ---- 6 逆さま ----
def s_ue_ng(u=.6):
    """せり上がった手牌の、半分が逆さま。1枚ずつ、はねて回る"""
    t = u * D["ue_ng"]; room("#8F4A3A", "#2A0F0C", .55); taku(yama=False); k = 2.35; w = TW * k * 1.03; q = es(t, .05, .45); L = ("m1", "m4", "p7", "s3", "z5", "m7", "z6"); BAD = (0, 2, 4, 5)
    for r in range(2):
        for i in range(7):
            c = (L if r == 0 else ("m5", "z1", "s7", "m1", "p6", "m9", "z2"))[i]; b = (i in BAD) if r == 0 else i in (1, 3, 6); t0 = .85 + .20 * BAD.index(i) if r == 0 and b else 9; v = es(t, t0, t0 + .26); ro = math.pi * (1 - v) if b else 0; p = V3(((i - 3) * w, -.75 if r == 0 else .75, lerp(-1.2, TL * k / 2 + .02, q) + .40 * math.sin(math.pi * v))); o = kara(f"ue{r}{i}", p, (RX(-.12) @ RY(ro) @ TATSU).to_euler(), None, k); g = tile(c, (0, 0, 0)); g.parent = o; g.name = f"ug{r}{i}"
            if b and v < .9 and t > .5: a_ = es(t, .5, .7) * (1 - v); a_ > .01 and wa_yaji(p + V3((0, -.25, TL * k / 2 + .22)), .13 * a_, f"yj{r}{i}")
    akari((0, -.4, .7), 1.1, 1.25); cam((lerp(-.5, .3, u), -7.0, 4.0), (0, 0, .50), 60, 7)
def wa_yaji(p, r, n):
    """「逆さま」の印（下向きの赤い三角）"""
    o = bou(p + V3((0, 0, r)), p - V3((0, 0, r)), r, mat("aka_w", "#FF4A2C", .5, 3), .002); o.name = n; return o
def s_ue(u=.6):
    """すけた一萬: 磁石が、まん中の線から2ミリ下へ → 逆さまの牌は、磁石が上 → はじかれて、正しい向きで着地"""
    t = u * D["ue"]; room("#1D6A7C", "#07232E", .6); taku(yama=False); k = 6.6; zc = 1.62; s = es(t, 1.35, 1.75); two = es(t, 2.45, 2.85); ov = .0205 * k * 1.6; ju = sg(t, 3.75, 4.30); ts = 3.75
    kk = lerp(1, .66, two); w0 = mat("mannakaM", "#FFFFFF", .4, 3.2); om = mat("zureM", "#FF9A2E", .4, 3.0)
    for i, x in enumerate((lerp(0, -.98, two), lerp(3.2, .98, two))):
        if i and two < .01: continue
        ro = 0 if i == 0 else math.pi * (1 - smooth(ju)); z = zc + (1.0 * math.sin(math.pi * ju) if i else 0); e = kara(f"ut{i}", (x, 0, z), (0, ro, 0), None, kk); q = kara(f"uq{i}", (0, 0, 0), TATSU.to_euler(), e, k); o = tile(nuri(M1, SUKE(), "sk"), (0, 0, 0)); o.parent = q; o.name = f"uo{i}"; e_(M1, q).name = f"uf{i}"; j = futairo((0, -.05, -ov * s), .42, .34, AO, name=f"uj{i}"); j.parent = e; j.rotation_euler = (math.pi / 2, 0, 0); r_ = fuchi((0, -.62, -ov * s), .46, mat("jisw", "#7FE3FF", .5, 5), .022, 60, (math.pi / 2, 0, 0)); r_.parent = e; c_ = hk((0, -.64, -ov * s), (.34, .02, .035), "#FF9A2E", .1, e, .4, 3, n=f"um{i}")
    m = es(t, .55, .85); m > .01 and hk((0, -.70, zc), (lerp(2.0, 4.1, two) * m, .02, .035), "#FFFFFF", .1, None, .4, 3, n="mannaka")
    if ju >= 1: wa("waU", (.98, -.1, zc), 1.2, (t - 4.30) / .35, mat("wao", "#6BFFC0", .5, 4), (math.pi / 2, 0, 0))
    akari((0, 0, 1.6), 1.1, 1.2); cam((lerp(-.4, .3, u), -8.0, 2.4), (0, 0, 1.70), lerp(76, 72, two), 9)
K3.FUDA["ue"] = [("まん中の線", (.62, -.7, 1.62), .16, .50), ("磁石が、2ミリ下", (0, -.7, 1.30), .38, .52), ("正しい向き", (-.98, -.7, .85), .60, .99), ("逆さま", (.98, -.7, .85), .60, .80)]
def s_matome(u=.6):
    """竹・骨・粉（樹脂）・磁石が、年の順に飛んできて、カチッと1枚に"""
    t = u * D["matome"]; room("#3E8F9C", "#0C2A32", .65); taku(); k = KH; q = lambda a: es(t, a, a + .34); g = es(t, 1.45, 1.75); z = lerp(ZH + .55, ZH, es(t, 1.75, 1.98)); ya_ = lerp(1.02, .30, g); e = kara("mt", (0, 0, z + .06 * abs(pon(t, 1.98, 20, 8))), (RZ(ya_) @ TATSU).to_euler(), None, k)
    if t < 1.5:
        o_ = .62 * (1 - es(t, 1.25, 1.5))
        for a, f in ((.05, "take"), (.32, "hone"), (.62, "kona"), (.92, "jis")):
            v = q(a)
            if v < .01: continue
            if f == "take": o = tile(cut(furu(M1), (0, 0, -TT * .10), (0, 0, 1), "uraf") if False else cut(M1, (0, 0, -TT * .10), (0, 0, 1), "ura"), (lerp(-.75, 0, v), 0, -.30 * o_)); o.parent = e; o.name = "mtura"
            elif f == "hone": o = tile(cut(M1, (0, 0, -TT * .10), (0, 0, -1), "omo"), (lerp(.75, 0, v), 0, .30 * o_)); o.parent = e; o.name = "mtomo"
            elif f == "jis": j = futairo((0, lerp(.6, 0, v), 0), .080, .070, AO, name="mtj"); j.parent = e
            elif v < .99: rd = random.Random(2); tsubu([V3((rd.gauss(0, .5), rd.gauss(0, .5), rd.gauss(0, .3))) * (1 - v) * 1.1 for _ in range(260)], .013, mat("kona_m", "#FBF3EC", .5), 6, list(range(260))).parent = e
    else: o = tile(M1, (0, 0, 0)); o.parent = e; o.name = "mtall"
    wa("waM", (0, 0, .03), 2.4, (t - 1.98) / .45, mat("wah", "#FFE27A", .5, 4)); akari((0, 0, 1.2), 1.15, 1.3); cam((lerp(.6, -.5, u), -8.6, lerp(3.0, 3.6, g)), (0, 0, lerp(1.70, 1.15, g)), 68, 8)
SH = {k: globals()["s_" + k] for k in D}
if __name__ == "__main__": main(SH, {})

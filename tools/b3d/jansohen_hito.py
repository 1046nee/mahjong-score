# -*- coding: utf-8 -*-
"""「雀荘の、変遷100年」の、人の出る場面（shinkah3d.py --video jansohen の時に読まれる）。店 mise・人・卓は shinkah3d.py（全自動卓の50年）の物。物の場面（模型の部屋・町）は jansohen3d.py"""
_zen0, _nokoru0, _deji0, _end0 = BA["zen"], BA["nokoru"], BA["deji"], BA["ap_end"]; KIRE.clear(); [FUDA3D.pop(k, None) for k in list(FUDA3D)]; BA.clear()
def s_te_ng(u):
    """昔の雀荘。4人が牌を混ぜる。うしろの時計の針が、ぐるぐる回る"""
    import home_sim as HS
    t = u * 1.94; mise("70", 8.0 + 2.2 * ease(u)); handai(); PP, QQ, _ = KG.butsuri(arg("--home", "")); f = t * 30 * 1.25; P, Q = KG.koma_(PP, QQ, f)
    for i in range(136): p = V3([float(v) for v in P[i]]); p.z += T0_ - (HS.TOP if P[i][2] > .5 else 0); o = hai(f"m{i}", SK.C34[i // 4], p); o.rotation_euler = (Q[i].to_matrix() @ Matrix.Rotation(math.pi, 3, "Y")).to_euler()      # 伏せて混ぜる
    ts = f / 30
    for s in range(4): mae_isu(s, s, "70", ("n", "worry", "worry", "n")[s], tuple(te_(*HS.hand(s, sx, ts), .062) for sx in (1, -1)), lean=(.05, .20, .16, .20)[s], yoru=(-.06, .13, .13, .13)[s], nod=.12 + .02 * math.sin(t * 5 + s), turn=.06 * math.sin(t * 2.4 + s * 2))
    cam2(((-.06, -1.22, 2.36), (.06, .22, .90), 40), ((.12, -1.14, 2.36), (.08, .24, .90), 41), ease(u), 9)
def s_jidou(u):
    KIRE.pop("zen", None); return _zen0(lerp_(.24, 1.0, u))
_kc = (ZE_C - .24) / .76; KIRE["jidou"] = _kc
def moku(q, wx=0.0, wy=0.0, n=95, a=.34, seed=4, t=0.0):
    """もくもくした白いけむり（ふちの透ける玉）。q＝濃さ 0〜1・wx/wy＝流れた距離"""
    m = X.mat("moku_k", "#EEF0EE", 1.0, .55); nt, bs = nd(m)
    if "mokuL" not in nt.nodes: w = nt.nodes.new("ShaderNodeLayerWeight"); w.name = "mokuL"; w.inputs["Blend"].default_value = .5; c = nt.nodes.new("ShaderNodeValToRGB"); c.color_ramp.elements[0].color = (1, 1, 1, 1); c.color_ramp.elements[1].color = (0, 0, 0, 1); c.color_ramp.elements[1].position = .80; c.color_ramp.interpolation = "EASE"; k = nt.nodes.new("ShaderNodeMath"); k.name = "mokuK"; k.operation = "MULTIPLY"; nt.links.new(w.outputs["Facing"], c.inputs[0]); nt.links.new(c.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], bs.inputs["Alpha"])
    nt.nodes["mokuK"].inputs[1].default_value = a * q; rd = random.Random(seed)
    for i in range(n):
        x, y, z, r = rd.uniform(-1.5, 1.5), rd.uniform(-.12, 1.9), rd.uniform(.98, 2.0), rd.uniform(.22, .46); ph = rd.uniform(0, 6); d = max(0, 1 - q); o = X.tama((x + .06 * math.sin(t * 1.3 + ph) + wx * (1 + .4 * math.sin(ph)), y + wy, z + .05 * math.sin(t * 1.7 + ph) + .25 * d), r * (1 + .5 * d), m); o.name = f"mk{i}"; o.visible_shadow = False
def _yonin(era, kao, t, nod=.10, turn=(0, 0, 0, 0), yoru=(.06,) * 4, lean=.14):
    for i in range(4): g = .008 * math.sin(t * 4 + i * 2); mae_isu(i, i, era, kao[i], (te_(.13 + g, -.385, .035), te_(-.13 - g, -.385, .035)), lean=lean, yoru=yoru[i], nod=nod, turn=turn[i])
def s_kemuri_ng(u):
    """白いけむりで、向かいの人が見えない。みんな、顔を近づける"""
    t = u * 2.38; mise("70", 9.4); taku_(furui=True, sage=[0] * 4); mokume("kt_body#B98A52", "#A8743E", "#6E431F"); q = ease(sg(u, .25, .6)); _yonin("70", ("n", "worry", "worry", "worry"), t, .06 + .14 * q, (.10 * math.sin(t * 3), .12 * math.sin(t * 2.6), -.14 * math.sin(t * 3), .12 * math.sin(t * 2.2 + 1)), (.04, .05 + .08 * q, .05 + .10 * q, .05 + .08 * q)); moku(lerp_(.55, 1.0, ease(sg(u, 0, .45))), t=t); X.point((.1, -.4, 2.0), 7, "#FFE6C0", .4)
    cam2(((-.30, -2.05, 1.92), (.0, .15, 1.02), 48), ((-.06, -1.86, 1.80), (.0, .18, 1.04), 50), ease(u), 9)
def s_kinen(u):
    """けむりが、すーっと右へ流れて、明るい店と、きれいな卓があらわれる"""
    t = u * 3.15; mise("00", 6.3); taku_(led=(25000,) * 4); q = 1 - ease(sg(u, .16, .66)); hi = ease(sg(u, .55, .72)); g = lambda i: .02 * math.sin(t * 8 + i)
    for i in range(4): a0 = (te_(.13, -.42, .02), te_(-.13, -.42, .02)); a1 = (V3((.26 + g(i), -.70, 1.36)), V3((-.26 - g(i), -.70, 1.36))) if i in (1, 2) else a0; isuza(i, i, "00", "worry" if u < .34 else "wow" if u < .56 else ("smile", "joy", "joy", "smile")[i], tuple(a.lerp(b, hi) for a, b in zip(a0, a1)), nod=.10 * (1 - hi) + .02)
    q > .02 and moku(q, 1.9 * (1 - q), .5 * (1 - q), t=2.38 + t); cam2(((-.06, -1.86, 1.80), (.0, .18, 1.04), 50), ((.42, -2.10, 1.78), (.05, .20, 1.06), 47), ease(u), 9)
def s_ima(u):
    """麻雀教室: 先生（めがね）が立って教え、いろいろな年の4人が打つ。小さい子が、アガる"""
    t = u * 4.43; mise("00", 3.4); taku_(led=(25000,) * 4); H_ = lambda i: (te_(.13 + .008 * math.sin(t * 4 + i), -.40, .03), te_(-.13, -.40, .03)); up = ease(sg(u, .70, .78)); g = .02 * math.sin(t * 10)
    B = V3((-.95, 2.30, 0)); al = X.mat("ms_al", "#B8BEC2", .3, metal=.8); hako_(B + V3((0, .02, 1.62)), (1.75, .05, 1.02), al, .02); hako_(B + V3((0, -.012, 1.62)), (1.66, .02, .93), X.mat("wb_k", "#1F5A46", .8), .01); [hako_(B + V3((s * .70, .03, .55)), (.05, .05, 1.1), al, .1) for s in (-1, 1)]
    [setattr(X.face(c, B + V3((-.52 + .26 * j, -.05, 1.52)), (0, -1, 0), (0, 0, 1), SM * 2.6), "name", f"bt{j}") for j, c in enumerate(("m1", "m2", "m3", "z7", "z7"))]; moji("はじめての麻雀", B + V3((0, -.035, 1.94)), .15, X.mat("wb_c", "#FFFFFF", .8, .4))
    for i in (0, 1, 3): isuza(i, i, "00", "smile" if u < .76 else "joy", H_(i), nod=.08, turn=(0, .05, 0, -.05)[i])
    k = .74; i = 4; isuza(i, 2, "00", "n" if u < .55 else "wow" if u < .70 else "joy", tuple(a.lerp(b, up) for a, b in zip(H_(i), (V3((.27 + g, -.70, 1.36)), V3((-.27 - g, -.70, 1.36))))), nod=.06); r_ = RT(i); S_ = V3((0, .74, .52)); L_ = V3(r_.location); r_.scale = (k,) * 3; r_.location = S_ + (L_ - S_) * k + V3((0, 0, .05 + .05 * abs(math.sin(math.pi * 3 * sg(u, .72, .95)))))
    a = ease(sg(u, .10, .30)); tatsu(2, -.80, 1.85, "smile" if u < .76 else "joy", (V3((.22, -.60, 1.12)).lerp(V3((.42, -.40, 1.42 + .02 * math.sin(t * 5))), a), L0), FR - .10, nod=.10)
    [hai(f"ag{j}", c, V3((0, 0, T0_)) + Rz(2) @ V3(((j - 6.5) * TWm * 1.02, -.335 + .03 * up, lerp_(TLm / 2, TTm / 2, up))), (math.pi / 2 * (1 - up), 0, math.pi)) for j, c in enumerate(TE14_)]
    cam2(((.62, -2.35, 2.05), (-.12, .45, 1.10), 44), ((.24, -2.02, 1.92), (.02, .45, 1.08), 47), ease(u), 9)
TE14_ = ("m2", "m3", "m4", "p4", "p5", "p6", "s2", "s3", "s4", "s7", "s8", "s9", "z7", "z7")
BA.update(te_ng=s_te_ng, jidou=s_jidou, kemuri_ng=s_kemuri_ng, kinen=s_kinen, ima=s_ima, nokoru=lambda u: _nokoru0(u), deji=lambda u: _deji0(u), ap_end=lambda u: _end0(u))
EXPO_J = dict(te_ng=.25, jidou=.25, kemuri_ng=.20, kinen=.25); SAGE_J = dict(te_ng=.10, jidou=.13, kemuri_ng=.10, kinen=.10, ima=.10)

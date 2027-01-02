# -*- coding: utf-8 -*-
"""「捨て牌の向きには、気をつけろ」（中ビームと白バリア）の場面（hitoire.py --video beam が読む）。台本＝daihon_beam.py。長さは m。
**撃つのは、見ている人**（席0。体も手も写さない＝腕だけが長く見えるため。牌が、手前からぽいっと飛んでくる）。向かい＝2（紫・めがね）・右どなり＝1（黄）・左どなり＝3（緑）。部屋は畳と低い卓（座布団ごと、後ろへすべるので、こたつにしない）
光の決まり（docs/video-ideas.md「31」）: 出るのは牌からだけ・顔の上を通さない・点滅させない（明るさは、ふわっと上げて、ふわっと下げる）・けがの絵にしない
字の札は、場所だけを .json の _moji に残す（clip_beam.py が、くっきりした字で重ねる）"""
SW = yomu("suwaru3d"); SW.SH = {}; SW.KIRI = {}; EXPO = {}; sc.render.resolution_x <= 360 and [setattr(sc.cycles, *q) for q in (("denoising_prefilter", "FAST"), ("denoising_quality", "BALANCED"))]
MIRU0 = miru; nm_ = lambda x: x * x * (3 - 2 * x); cl_ = lambda x: max(0.0, min(1.0, x)); sg_ = lambda t, a, b: cl_((t - a) / (b - a)); es = lambda t, a, b: nm_(sg_(t, a, b)); TAU = math.tau
T_S, SAY_T = {}, {}
for _f in (arg("--tl", ""), os.environ.get("BEAM_TL", "")):
    if _f and os.path.exists(_f):
        for _s in json.load(open(_f, encoding="utf-8")): T_S[_s["key"]] = _s["t"][1] - _s["t"][0]; SAY_T[_s["key"]] = [x[0] - _s["t"][0] for x in _s["say"]]
        break
V_ = lambda k, j, d=1.0: SAY_T[k][j] if k in SAY_T and j < len(SAY_T[k]) else d
MJ_ = []
def _utsu(p, r):
    from bpy_extras.object_utils import world_to_camera_view as wc
    c = V3(p); R_ = cam.matrix_world.to_3x3().col[0].normalized(); a, b = wc(sc, cam, c), wc(sc, cam, c + R_ * r); return a.x, 1 - a.y, b.x - a.x
def fd(tx, p, z, q=1.0, col="#FFFFFF", kd="ita"): q > .03 and MJ_.append((kd, tx, V3(p), z, q, col))
_heads = heads_
def heads_(): bpy.context.view_layer.update(); return {**_heads(), "_moji": [[k, tx, *[round(v, 4) for v in _utsu(p, z)], round(q, 3), c] for k, tx, p, z, q, c in MJ_]}
pop = lambda t, a: es(t, a, a + .16)
# ---------------- 部屋 ----------------
FZ = TOPM - 1.35 * SM / .5; WD, MT = .74, .66; SAG0 = -.085; SZ = .115      # 床の高さ・卓の外がわと、緑のマットの幅
def heya(k=1.0, yoru=0.0):
    """畳の部屋。障子2枚・低い卓（木のふちと、緑のマット）"""
    KG.sora("#C9A878", "#E8D2A8", lerp_(.75, .30, yoru) * k, False); X.box((0, -.6, FZ - .01), (5.2, 6, .02), X.mat("tatami", "#B7B27A", .95), bev=0)
    for x in (-1.37, -.46, .46, 1.37): X.box((x, -.6, FZ + .001), (.030, 6, .002), X.mat("heri", "#2F4A38", .9), bev=0)
    X.box((0, 2.05, FZ + 1.3), (5.2, .04, 2.6), X.mat("kabeI", "#D9C49A", .95), bev=0); X.box((0, 2.02, FZ + .03), (5.2, .04, .06), X.mat("hashira", "#6B452A", .7), bev=0); w = X.mat("hashira", "#6B452A", .7); m = X.mat("shoji_b", "#FFF0D2", .9, .8)
    for x in (-.62, .62):
        X.box((x, 2.02, FZ + .95), (1.16, .02, 1.70), m, bev=0); [X.box((x + q * .29, 2.0, FZ + .95), (.022 if abs(q) < 2 else .05, .02, 1.70), w, bev=0) for q in (-2, -1, 0, 1, 2)]; [X.box((x, 2.0, FZ + .95 + q * .283), (1.16, .02, .022 if abs(q) < 3 else .05), w, bev=0) for q in range(-3, 4)]
    wd = X.mat("taku_b", "#8A5A30", .45, coat=.3); X.box((0, 0, TOPM - .035), (WD, WD, .07), wd, bev=.018); X.box((0, 0, TOPM - .002), (MT, MT, .006), X.mat("mat_b", "#17805A", .95), bev=0); [X.box((a * .29, b * .29, (FZ + TOPM) / 2 - .03), (.06, .06, TOPM - FZ - .06), wd, bev=.008) for a in (-1, 1) for b in (-1, 1)]
    X.light((-1.8, -2.4, 3.0), (0, .1, .85), 120 * k, "#FFE4B8", 1.2); X.light((2.0, -1.8, 2.2), (0, .1, .85), 55 * k, "#FFF0D8", 1.2); X.light((.2, 1.7, 2.5), (0, .4, 1.0), 50 * k, "#FFD9A0", .9)
def hito(s, face="n", R=None, L=None, sag=0.0, lean=.12, yoru=.05, turn=0.0, nod=.05, tilt=0.0, zabu=0):
    """席 s の人。SAG0＝卓が小さい分、いつも前へ寄る。R・L＝手（席から見た x, y, z。z は卓の面から）。sag＝座布団ごと、後ろへすべった長さ"""
    sag += SAG0; face = "worry" if face == "wow" and s != 2 else face      # 横顔では、開いた口が、顔からはなれて見えるので使わない
    h = [TB(*((p[0], p[1] - sag, p[2] + TOPM + SZ) if p is not None else (sd * .15, -.45 - sag, TOPM + SZ + .035 - min(.25, max(0, sag - SAG0))))) for p, sd in ((R, 1), (L, -1))]; maekagami(s, s, face, h, lean=lean, yoru=yoru - sag, fz=FZ, turn=turn, nod=nod); RT(s).location.z -= SZ      # 体を、あぐらの足の上まで下ろす（腰が宙にうかない）
    if tilt: RT(s).rotation_euler = (Matrix.Rotation(s * math.pi / 2, 3, "Z") @ Matrix.Rotation(tilt, 3, "X")).to_euler()
    if zabu: bpy.context.view_layer.update(); hd = PEOPLE[NM[s]]["body"]["head"]; p = hd.matrix_world.translation; zt = max((o.matrix_world @ V3(c)).z for o in [hd, *hd.children_recursive] if o.type == "MESH" and max(o.dimensions) > .15 for c in o.bound_box); X.box(V3((p.x, p.y, zt + .016)), (.36, .34, .055), X.mat("zabu" + str(s), ZABU[s], .9), (.05, .04 * s, s * math.pi / 2 + .1), .022)
TK = 3.1; TH_ = X.TT * SM * TK; TW_ = X.TW * SM * TK; TL_ = X.TL * SM * TK      # 河に置く牌は、字が読める大きさ
def pai(c, x, y, rz=0.0, z=0.0, k=TK, rx=0.0, n="pai", ry=0.0):
    o = X.tile(c, (x, y, TOPM + .002 + X.TT * SM * k / 2 + z), (rx, ry, rz), SM * k); o.name = n; return o
def tatsu_p(c, p, yaw=0.0, k=TK, n="tpai", nrm=(0, -1, 0)): o = X.face(c, V3(p), Rz_(yaw) @ V3(nrm), (0, 0, 1), SM * k); o.name = n; return o
Rz_ = lambda a: Matrix.Rotation(a, 3, "Z")
KAWA_Y = -.135      # 撃つ人の河の、牌の場所
# ---------------- 光 ----------------
def hikari(c, e, a, edge=1.6):
    """ふちが、やわらかく消える光の材料。e＝明るさ・a＝濃さ"""
    n = f"hk{c}{round(e, 2)}{round(a, 2)}{edge}"; m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.clear(); o, mx, tr, em, lw, pw, mu = (N.new("ShaderNode" + q) for q in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission", "LayerWeight", "Math", "Math")); em.inputs[0].default_value = X.hx(c); em.inputs[1].default_value = e; lw.inputs[0].default_value = .5
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; K.new(lw.outputs["Facing"], inv.inputs[1]); pw.operation = "POWER"; pw.inputs[1].default_value = edge; K.new(inv.outputs[0], pw.inputs[0]); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = a; K.new(pw.outputs[0], mu.inputs[0]); K.new(mu.outputs[0], mx.inputs[0]); K.new(tr.outputs[0], mx.inputs[1]); K.new(em.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], o.inputs[0]); return m
IRO = dict(aka=("#FF2A2A", "#FFD9CC"), kin=("#FFB020", "#FFF3CC"), mizu=("#38C8F0", "#E6FBFF"))
def kurve(P, r, m, n):
    c = bpy.data.curves.new(n, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 6; c.use_fill_caps = False; s = c.splines.new("POLY"); s.points.add(len(P) - 1); [setattr(q, "co", (*p, 1)) for q, p in zip(s.points, P)]; c.materials.append(m); o = add(bpy.data.objects.new(n, c)); o.visible_shadow = False; return o
def nagasa(P, q):
    """道 P の、始めから q（0〜1）まで"""
    P = [V3(p) for p in P]; L = [(b - a).length for a, b in zip(P, P[1:])]; T_ = sum(L) * q; o = [P[0]]
    for a, b, l in zip(P, P[1:], L):
        if T_ <= 0: break
        o.append(a.lerp(b, min(1, T_ / l))); T_ -= l
    return o if len(o) > 1 else [P[0], P[0] + V3((0, 0, 1e-4))]
def beam(P, r=.012, tuyo=1.0, q=1.0, c="aka", n="beam", t=0.0, ten=True):
    """光の道。芯（白っぽい）＋色の光2まわり＋中を流れる光のつぶ。tuyo＝明るさ（ふわっと変える）"""
    if tuyo <= .02 or q <= 0: return
    a, b = IRO[c]; P = nagasa(P, q); kurve(P, r * .62, hikari(b, 5.0, min(1, .95 * tuyo), .7), n + "a"); kurve(P, r * 1.45, hikari(a, 3.2, min(1, .70 * tuyo), 1.3), n + "b"); kurve(P, r * 3.0, hikari(a, 1.8, .26 * tuyo, 2.0), n + "c"); m = hikari(b, 6.0, min(1, .9 * tuyo), .6)
    for j in range(9): g = (j / 9 + t * 1.6) % 1; p = nagasa(P, max(.01, g))[-1]; w = TAU * (j * .37 + t * 2.2); o = X.tama(p + V3((math.cos(w), 0, math.sin(w))) * r * 1.7, r * .22, m); o.visible_shadow = False; o.name = f"{n}t{j}"
    e = P[-1]
    if ten: o = X.tama(e, r * 2.3, hikari(b, 4.0, .85 * tuyo, 1.2)); o.visible_shadow = False; o.name = n + "e"
    l = bpy.data.lights.new("L", "POINT"); l.energy = 3.2 * tuyo * (r / .012); l.color = X.hx(a)[:3]; l.shadow_soft_size = .1; o = add(bpy.data.objects.new("L", l)); o.location = (P[0] + e) / 2 + V3((0, 0, .05))
def hi_bou(x, y, z, rz, q, c="#FF3A2A", k=TK, n="bou"):
    """中の字の、縦の棒だけを光らせる（牌の面のすぐ上）。z＝面からうき上がる高さ"""
    if q <= .02: return
    l = TL_ / TK * k * .74; p = V3((x, y, TOPM + .002 + X.TT * SM * k + .0016 + z)); o = X.box(p, (l * .085, l, .0022), X.mat("bou" + c, c, .4, 4.0), (0, 0, rz), .0009); o.name = n; h = X.box(p, (l * .30, l * 1.12, .006), hikari(c, 2.2, .45 * q, 1.0), (0, 0, rz), .002); h.name = n + "h"; h.visible_shadow = False; return o
def hibana(p, t, n=22, c="aka", r=.20, seed=3, up=.10, k=1.0):
    """当たった所から、ひろがって消える光のつぶ。t＝当たってからの秒"""
    if not 0 <= t < .75: return
    rd = random.Random(seed); m = hikari(IRO[c][1], 6.0, .95, .5); m2 = hikari(IRO[c][0], 4.0, .95, .5); f = 1 - math.exp(-5.5 * t)
    for j in range(n): a, e = rd.uniform(0, TAU), rd.uniform(-.5, 1.2); d = V3((math.cos(a) * math.cos(e), -.55 * abs(math.sin(a)) * math.cos(e), math.sin(e))) * r * rd.uniform(.5, 1.15) * f; s = .0062 * k * rd.uniform(.5, 1.3) * max(0, 1 - t / .75) ** .7; o = X.tama(V3(p) + d + V3((0, 0, up * t - .35 * t * t)), max(1e-4, s), m if j % 2 else m2); o.visible_shadow = False; o.name = f"hb{seed}_{j}"
def baria(p, q, yaw=0.0, R=.150, c="mizu", t=0.0, n="baria", hit=None, k=1.0, ne=0.0):
    """六角形をならべた、透きとおった板（牌から、まん中から外へ開く）。p＝板のまん中・yaw＝向き（0＝手前を向く）・ne＝うしろへ寝かせる角度（花びらのように開く時）・hit＝当たってからの秒（波が広がる）"""
    if q <= .02: return
    a, b = IRO[c]; s = .046; M4 = Matrix.Translation(V3(p)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(math.pi / 2 - ne, 4, "X"); V, F, E = [], [], []
    for i in range(-5, 6):
        for j in range(-6, 7):
            x, y = s * math.sqrt(3) * (i + .5 * (j % 2)), s * 1.5 * j; d = math.hypot(x, y)
            if d > R: continue
            g = nm_(cl_((q * (R + .09) - d) / .07)); g *= k
            if g <= .03: continue
            w = (.018 * math.exp(-4 * hit) * math.sin(38 * (d - .42 * hit)) if hit is not None and hit >= 0 else 0) + .05 * (d / R) ** 2 * .6; v = [((x + s * .93 * g * math.cos(TAU * (h + .5) / 6)), (y + s * .93 * g * math.sin(TAU * (h + .5) / 6)), w) for h in range(6)]; u = [((x + s * .80 * g * math.cos(TAU * (h + .5) / 6)), (y + s * .80 * g * math.sin(TAU * (h + .5) / 6)), w) for h in range(6)]; z = len(V); V += v + u; F.append(tuple(range(z + 6, z + 12))); E += [(z + h, z + (h + 1) % 6, z + 6 + (h + 1) % 6, z + 6 + h) for h in range(6)]
    if not V: return
    for nm, L, m in ((n + "m", F, hikari(a, 1.3 if c == "mizu" else .9, .30 if c == "mizu" else .55, .25)), (n + "f", E, hikari(b, 3.4 if c == "mizu" else 1.9, .92, .2))): me = bpy.data.meshes.new(nm); me.from_pydata(V, [], L); me.materials.append(m); o = add(bpy.data.objects.new(nm, me)); o.matrix_world = M4; o.visible_shadow = False
    l = bpy.data.lights.new("L", "POINT"); l.energy = (2.6 if c == "mizu" else .9) * q; l.color = X.hx(a)[:3]; l.shadow_soft_size = .15; o = add(bpy.data.objects.new("L", l)); o.location = V3(p) + V3((0, -.12, .05))
def haku(x, y, q, rz=0.0, yaw=0.0, n="haku", c="z5", k=TK):
    """寝ている白が、q 0→1 で、起き上がって立つ（下のはしが、ちょうつがい）"""
    a = math.pi / 2 * q; L = X.TL * SM * k; T_ = X.TT * SM * k; R_ = Rz_(yaw) @ Matrix.Rotation(a, 3, "X"); o = X.tile(c, (0, 0, 0), (R_ @ Rz_(rz)).to_euler(), SM * k); c_ = V3((0, L / 2 * math.cos(a) - 0 * T_, L / 2 * math.sin(a) + T_ / 2 * math.cos(a))); o.location = V3((x, y, TOPM + .002)) + Rz_(yaw) @ (c_ - V3((0, L / 2, 0))) + V3((0, 0, .5 * T_ * 0)); o.name = n; return o
MUNE = lambda sag=0.0: V3((0, .615 + SAG0 + sag, TOPM - .030))      # 向かいの人の胸（ビームの届く所）
SAKI = lambda x=0.0, y=KAWA_Y, k=TK: V3((x, y + TL_ * .36, TOPM + TH_ + .010))      # 牌の、縦の棒の先
suberi = lambda t, a=.34, k=5.0: a * (1 - math.exp(-k * max(0, t)))      # 座布団ごと、つーっと
def kawa_b(s, L, k=1.9, y=.155, r=6):
    """ほかの人の河（小さめの牌）"""
    for i, c in enumerate(L): w = X.TW * SM * k * 1.03; p = Rz_(s * math.pi / 2) @ V3(((i % r - (min(r, len(L)) - 1) / 2) * w, -y - (i // r) * X.TL * SM * k * 1.03, 0)); pai(c, p.x, p.y, s * math.pi / 2, 0, k, n=f"kw{s}_{i}")
def miru(t_, w, el, az=0.0, **k): MIRU0(t_, w * 1.19, el, az, **{'sh': -.045, **k})      # 左右の人まで、画面に入る幅
def futari(t, f1="n", f3="n", **k): hito(1, f1, turn=k.get("t1", .30), nod=.05 + .012 * math.sin(t * 3), sag=k.get("s1", 0)); hito(3, f3, turn=k.get("t3", -.30), nod=.05 + .012 * math.sin(t * 2.6 + 1), sag=k.get("s3", 0))
def uki(t, a, w, tu): return tu * es(t, a, a + .10) * (1 - es(t, a + w, a + w + .16))      # ふわっと光って、ふわっと消える
KAMI = lambda q: {}
# ---------------- 場面 ----------------
def s_op(u):
    """ぽいっと逆さに切る → 1発目: のけぞる・2発目: 髪がなびく・3発目: 座布団ごと、つーっと"""
    t = u * T_S["op"]; heya(); a0 = .26; h = es(t, 0, a0); zt = .10 * (1 - h); y = lerp_(-.50, KAWA_Y, h); pai("z7", .10 * (1 - h), y, math.pi + 2.6 * (1 - h), zt, n="hero", rx=.5 * (1 - h)); S_ = ((.50, .36, .85, .011), (1.22, .36, .95, .014), (2.02, 1.25, 1.0, .019))
    sag = .05 * es(t, .58, .74) + .05 * es(t, 1.30, 1.46) + (suberi(t - 2.10, .52, 3.6) if t > 2.10 else 0); wow = t > .58
    hito(2, "wow" if wow else "smile", (.17 + .05 * wow, -.50, .06 + .12 * es(t, 2.10, 2.30)), (-.17 - .05 * wow, -.50, .06 + .12 * es(t, 2.10, 2.30)), sag=sag, lean=.10 - .10 * es(t, .58, .8), nod=.06 - .22 * es(t, 2.08, 2.25), tilt=-.10 * es(t, 2.08, 2.3))
    futari(t, "wow" if t > 1.3 else "n", "wow" if t > 1.3 else "smile"); hi_bou(0, KAWA_Y, 0, math.pi, es(t, .24, .46))
    for j, (a, w, tu, r) in enumerate(S_):
        if a <= t < a + w + .2: beam([SAKI(), MUNE(sag)], r, uki(t, a, w, tu), sg_(t, a, a + .10), t=t, n=f"b{j}")
        hibana(MUNE(sag) + V3((0, -.02, 0)), t - a - .09, 12 + 8 * j, seed=j + 2, r=.14 + .06 * j)
    z = es(t, .40, .85); miru((0, lerp_(.02, .22, z), TOPM + .07), lerp_(.90, 1.38, z) + .20 * es(t, 2.0, 2.7), lerp_(42, 28, z), 9 - 7 * u)      # 始めは、牌に寄る（中が逆さだと読める大きさ）
def s_deru(u):
    """大きく寄る。まっすぐの中は、何も起きない → 半回転 → 縦の棒が、光りだす"""
    t = u * T_S["deru"]; heya(.95); K = 5.0; b = V_("deru", 1, 1.3); q = es(t, .55, 1.0); hop = .05 * math.sin(math.pi * sg_(t, .55, 1.0)); f = .0016 * math.sin(t * 46) * es(t, b - .1, b + .3); pai("z7", f, -.05, math.pi * q, hop, K, n="hero"); g = es(t, b - .05, b + .45); hi_bou(f, -.05, .0, math.pi, g, k=K)
    if g > 0: beam([V3((0, -.05 + X.TL * SM * K * .36, TOPM + X.TT * SM * K + .008)), V3((0, .9, TOPM + .22))], .013, .9 * es(t, b + .42, b + .55), sg_(t, b + .42, b + .60), t=t, ten=False)
    miru((0, -.02, TOPM + .03), lerp_(.50, .42, u), 55, lerp_(-8, 5, u))
def s_tate(u):
    """縦の棒だけが、牌からうき上がって、向かいの人のほうへのびる。向かいの人が、そーっと横へよけると、棒も付いてくる"""
    t = u * T_S["tate"]; heya(); b = V_("tate", 1, 1.1); c = V_("tate", 2, 1.9); yo = .11 * math.sin(math.pi * 2 * sg_(t, b + .15, b + 1.5)); pai("z7", 0, KAWA_Y, math.pi, n="hero"); up = es(t, .15, .55); hi_bou(0, KAWA_Y, .045 * up, math.pi - .55 * yo * up, 1); z = TOPM + TH_ + .010 + .045 * up
    p0 = V3((0, KAWA_Y + .03, z)); p1 = V3((yo * 1.3, .56, TOPM + .004)); q = es(t, b - .35, b + .25); q > 0 and beam([p0, p1], .0065 + .006 * es(t, c, c + .2), .75 + .25 * es(t, c, c + .2), q, t=t)
    hito(2, "worry" if t < c else "wow", (.15, -.47, .05), (-.15, -.47, .05), turn=-yo * 2.0, nod=.10, sag=.03 * es(t, c, c + .2)); RT(2).location.x += yo * 1.1; futari(t, "smile", "wow"); miru((0, .18, TOPM + .09), lerp_(1.14, 1.30, u), 30, lerp_(-16, -4, nm_(u)))
LT = (.14, .38, .62, .86)
def s_local(u):
    """1枚・2枚・3枚・4枚。1枚ごとに光が太くなり、向かいの人が、だんだん後ろへ → 4枚目で、ふすまのきわまで"""
    t = u * T_S["local"]; heya(); X4 = (-.135, -.045, .045, .135); sag = sum(.09 * es(t, a + .14, a + .34) for a in LT[:3]) + (suberi(t - LT[3] - .16, .36, 3.2) if t > LT[3] + .16 else 0)
    for j, (a, x) in enumerate(zip(LT, X4)):
        h = es(t, a - .16, a); h > 0 and pai("z7", x, lerp_(-.36, KAWA_Y, h), math.pi, .09 * (1 - h), n=f"chu{j}"); h >= 1 and hi_bou(x, KAWA_Y, 0, math.pi, 1, n=f"bou{j}"); w = .14 if j < 3 else 2.0
        if t >= a: beam([SAKI(x), MUNE(sag)], .006 + .0032 * j, uki(t, a + .03, w, .6 + .14 * j), sg_(t, a + .03, a + .13), t=t, n=f"b{j}"); hibana(MUNE(sag), t - a - .14, 8 + 6 * j, seed=5 + j, r=.12 + .04 * j)
        if j == 3 and t >= a: [beam([SAKI(X4[i]), MUNE(sag)], .008, uki(t, a + .05, 1.95, .8), sg_(t, a + .05, a + .16), t=t + i, n=f"c{i}", ten=False) for i in range(3)]
    hito(2, "worry" if t < LT[2] else "wow", (.19, -.52, .10), (-.19, -.52, .10), sag=sag, nod=-.04, lean=.04); futari(t, "wow", "joy"); miru((0, .30, TOPM + .06), 1.45 + .32 * es(t, LT[3], LT[3] + .7), 32, lerp_(9, 1, u))
def s_yon(u):
    """136枚が、宙にならぶ → 中の4枚だけが赤く光る → 4人のほうへ散らばる"""
    t = u * T_S["yon_ng"]; studio("#22406E", "#0B1830", "#142A50", .85); D = [f"{s}{i}" for s in "mps" for i in range(1, 10) for _ in range(4)] + [f"z{i}" for i in (1, 2, 3, 4, 5, 6) for _ in range(4)]; random.Random(4).shuffle(D); C4 = (20, 57, 82, 115); [D.insert(i, "z7") for i in C4]; b = V_("yon_ng", 1, .8); g = es(t, b - .1, b + .25); n = 0
    for i, c in enumerate(D):
        x, z = (i % 10 - 4.5) * .098, 2.02 - (i // 10) * .122; a = es(t, .0 + .0016 * i, .18 + .0016 * i); p = V3((x, -.3 + .012 * math.sin(t * 2 + i), z)); k = 1.0
        if c == "z7": e = es(t, b + .75, b + 1.35); q = V3(((-.34, .34, -.34, .34)[n], -1.0, (1.52, 1.52, .94, .94)[n])); p = p.lerp(V3((x, -.62, z)), g).lerp(q, e); k = 1 + .5 * g + 1.1 * e; n += 1; o = X.tama(p + V3((0, .03, 0)), .085 * k, hikari("#FF3A2A", 1.8, .55 * g, 1.6)); o.visible_shadow = False
        elif g > 0: p.y += .25 * g
        a > 0 and tatsu_p(c, p, 0, 3.2 * a * k, f"ue{i}")
    cam_((lerp_(-.2, .15, u), -4.6, 1.30), (0, -.3, 1.10), 112, 9)
KK_ = (("局", 1), ("局", 120), ("局", 300), ("局", 450))
def s_kaku(u):
    """局の数が、ぱらぱら進む。450局目で、4枚の中が、1人の手に。目の下に、くま。でも、いちばんの笑顔"""
    t = u * T_S["kaku"]; b = V_("kaku", 1, 1.3); q = nm_(sg_(t, .1, b + .45)); n = max(1, int(450 * q ** 1.4)); g = es(t, b + .45, b + .65); studio("#C98A2E" if g > .5 else "#4A6FA8", "#5A3510" if g > .5 else "#182C50", "#A86A24" if g > .5 else "#30507E", 1.0 + .25 * g); e = math.sin(t * 9) * .006
    tatsu(0, 0, -.25, "joy" if g > .5 else "worry", (V3((.13, -.56, 1.16 + .07 * g + e)), V3((-.13, -.56, 1.16 + .07 * g - e))), FR, .04 * math.sin(t * 3), .10 * (1 - g), hop=.06 * abs(math.sin(t * 8)) * g); bpy.context.view_layer.update(); hd = PEOPLE[NM[0]]["body"]["head"].matrix_world
    for i in range(4): w = g if i else 1; w > .03 and tatsu_p("z7", V3(((i - 1.5) * .105, -.93 - .02 * (i % 2), 1.215 + .07 * g + .018 * math.sin(t * 5 + i) * g)) if g > .03 else V3((0, -.93, 1.215 + e)), 0, 3.5 * w, f"k4{i}", (0, -1, .15))
    g > 0 and [setattr(X.tama(V3(((i - 1.5) * .105, -.86, 1.285)), .085, hikari("#FF4A3A", 1.6, .5 * g, 1.6)), "visible_shadow", False) for i in range(4)]; fd(f"{n}局目", V3((0, -.3, 1.80)), .15 * (1 + .25 * math.sin(math.pi * sg_(t, b + .45, b + .75))), 1, "#FFE27A"); cam_((lerp_(.2, -.1, u), -4.6, 1.45), (0, -.3, .80), 106, 8)
def wareru(t, P, r, tu, c="aka", n="wr"):
    """バリアに当たったビームが、左右に割れて、ほそくなって消える"""
    for s in (-1, 1): Q = [P + V3((s * .30 * v, -.10 * v - .06 * v * v, .05 * v + .26 * v * v)) for v in np.linspace(0, 1, 9)]; beam(Q, r * .55, tu * .7, 1, c, f"{n}{s}", t, False)
BY = .205      # 白とバリアの場所（向かいの人の前）
def fusegu(t, a, r=.014, w=1.3, tate=True, hit0=None, x0=0.0):
    """ビームが飛んで、バリアに当たって割れる。a＝撃つ秒"""
    h = V3((0, BY - .012, TOPM + .095)); q = sg_(t, a, a + .12); tu = uki(t, a, w, 1.0); beam([SAKI(x0), h], r, tu, q, t=t); t > a + .12 and (wareru(t, h, r, tu), hibana(h, t - a - .12, 26, seed=9, r=.24)); return t - a - .12
def s_bar(u):
    """真っ白な牌が、どんと置かれて、起き上がる → 水色の板が、ふわっと開く → ビームが、左右に割れる"""
    t = u * T_S["bar_ng"]; b = V_("bar_ng", 1, 1.25); heya(.80); pai("z7", 0, KAWA_Y, math.pi, n="hero"); hi_bou(0, KAWA_Y, 0, math.pi, 1); a = b + .48; h = es(t, .30, .55); dz = .16 * (1 - h); q = es(t, b - .15, b + .10); y = BY + X.TL * SM * TK / 2
    h > 0 and setattr(haku(0, y, q), "location", haku.__globals__["bpy"].data.objects["haku"].location + V3((0, .20 * (1 - h), dz))); o = es(t, b + .02, b + .44); hit = fusegu(t, a, .016, max(.6, T_S["bar_ng"] - a - .5)) if t >= a else None; baria((0, BY - .02, TOPM + .095), o, t=t, hit=hit)
    hito(2, "n" if t < b - .1 else "joy", (.05 + .10 * es(t, .6, .85), -.42 - .04 * es(t, .6, .8) + .10 * 0, .11 + dz * .6 - .05 * es(t, .6, .85)), (-.17, -.47, .05), nod=.08 - .10 * es(t, b, b + .2), lean=.16); futari(t, "wow", "wow"); miru((0, .20, TOPM + .11), lerp_(1.22, 1.02, es(t, b - .1, b + 1.6)), lerp_(24, 33, es(t, b - .3, b + .4)), lerp_(-15, 9, nm_(u)))
def s_nana(u):
    """卓を上から。4人の河。なぜか全員、座布団を頭にのせて、身がまえている"""
    t = u * T_S["nana"]; heya(); b = V_("nana", 1, 1.1); kawa_b(1, ("m1", "s9", "z4", "p8")); kawa_b(2, ("z3", "p1", "m9", "s4", "z2")); kawa_b(3, ("s1", "z6", "m8", "p9")); pai("z7", 0, KAWA_Y - .03, math.pi, n="hero"); hi_bou(0, KAWA_Y - .03, 0, math.pi, .5 + .5 * math.sin(t * 5) ** 2)
    for s in (1, 2, 3): j = .010 * math.sin(t * 11 + s); hito(s, ("n", "worry", "worry", "wow")[s], (.17, -.46 + j, .12), (-.17, -.46 - j, .12), nod=.10, turn=.12 * math.sin(t * 2.4 + s), zabu=1)
    miru((0, .10, TOPM + .06), lerp_(1.52, 1.66, u), lerp_(50, 60, nm_(u)), lerp_(-9, 3, u))
def tenko(v, q=1.0, hi=False): fd(v + " のまま", V3((0, .50, TOPM + .57)), .070, q, "#FFE27A" if hi else "#FFFFFF", "ten")
def s_c1(u):
    """逆さの中が3枚。太くなりかけたビームが、ぷすっと消えて、小さなけむり"""
    t = u * T_S["c1"]; heya(); b = V_("c1", 1, .7); c = V_("c1", 2, 1.6); xs = (-.095, 0, .095); [pai("z7", x, KAWA_Y, math.pi, n=f"chu{i}") for i, x in enumerate(xs)]; g = es(t, b - .2, b + .3) * (1 - es(t, c - .15, c + .05)); [hi_bou(x, KAWA_Y, 0, math.pi, max(.15, g), "#FF3A2A" if g > .2 else "#8E3A34", n=f"bo{i}") for i, x in enumerate(xs)]; q = .55 * es(t, b - .1, b + .5) * (1 - es(t, c - .25, c)) + .0
    q > .02 and [beam([SAKI(x), V3((x * .4, .50, TOPM + .125))], .008, .9 * g, q, t=t, n=f"b{i}", ten=False) for i, x in enumerate(xs)]
    for j in range(7): v = t - c + .05 - .03 * j; 0 < v < 1.1 and setattr(X.tama(V3((xs[j % 3] + .03 * math.sin(j * 2.1 + v * 3), KAWA_Y + .05 + .012 * j, TOPM + TH_ + .03 + .16 * (1 - math.exp(-2.2 * v)))), .020 + .030 * (1 - math.exp(-3 * v)), hikari("#F2F2F2", .55, .42 * (1 - v / 1.1), .8)), "visible_shadow", False)
    hito(2, "worry" if t < c else "joy", (.15, -.47, .05 + .04 * g), (-.15, -.47, .05 + .04 * g), nod=.06, sag=.05 * g); futari(t, "n", "n" if t < c else "smile"); tenko("25,000", pop(t, c)); miru((0, .17, TOPM + .09), lerp_(1.26, 1.18, u), 30, lerp_(8, -3, u))
def s_c2(u):
    """ビームが飛ぶとちゅうで「ポン」→ 光が曲がって、右どなりの、3枚の中へ吸いこまれる"""
    t = u * T_S["c2"]; heya(); b = V_("c2", 1, .75); m = V3((.215, .02, 0)); w = es(t, b - .05, b + .30); a = .18; h = V3((0, .24, TOPM + .13)); f = es(t, b - .05, b + .25); Rt = m + V3((0, 0, TOPM + .05)); hi = es(t, b + .3, b + .5)
    pai("z7", lerp_(0, m.x + .0, w), lerp_(KAWA_Y, m.y - .085, w), lerp_(math.pi, math.pi / 2, w) + math.pi / 2 * w, .10 * math.sin(math.pi * w), n="hero"); [pai("z7", m.x, m.y + .005 + .082 * i, math.pi / 2, n=f"po{i}", ry=0) for i in (0, 1)] if t > b - .15 else None
    P0 = V3((lerp_(0, m.x, w), lerp_(KAWA_Y, m.y - .08, w), TOPM + TH_ + .01 + .10 * math.sin(math.pi * w))); Q = [P0.lerp(h, v).lerp(Rt, f * nm_(v)) + V3((0, .12 * f * math.sin(math.pi * v) * (1 - .6 * f), .10 * f * math.sin(math.pi * v))) for v in np.linspace(0, 1, 14)]; tu = es(t, a, a + .1) * (1 - es(t, b + .30, b + .52)); beam(Q, .011, tu, sg_(t, a, b - .05) * .85 + .15 * f, t=t)
    hi > 0 and [setattr(X.tama(m + V3((0, .082 * i - .08, TOPM + .035)), .075, hikari("#FF3A2A", 1.5, .42 * hi, 1.7)), "visible_shadow", False) for i in range(3)]; hibana(Rt, t - b - .3, 16, seed=12, r=.14); fd("のこり1枚", V3((-.06, KAWA_Y + .01, TOPM + .05)), .060, pop(t, b + .55), "#FFE27A")
    hito(1, "joy" if t > b - .1 else "n", (.02, -.40 + .02 * w, .07), (-.16, -.45, .05), turn=.1, nod=.12); hito(2, "wow" if t < b + .1 else "smile", nod=.06); hito(3, "n" if t < b else "wow", turn=-.35); miru((.06, .14, TOPM + .07), lerp_(1.32, 1.22, u), 37, lerp_(-4, -12, u))
def s_c3(u):
    """向かいの人の河の、1枚目の白が、ぽっと光って、自分で起き上がる → バリア → ビームがはじかれる"""
    t = u * T_S["c3"]; heya(); b = V_("c3", 1, .7); c = V_("c3", 2, 1.7); w = X.TW * SM * 2.4 * 1.04; L = ("z5", "m9", "s1", "p8"); y = .200
    for i, k in enumerate(L):
        x = (1.5 - i) * w
        if i: pai(k, x, y, math.pi, 0, 2.4, n=f"kw{i}")
    q = es(t, b + .25, b + .50); mv = es(t, b + .30, b + .62); haku(lerp_(1.5 * w, 0, mv), lerp_(y, BY + .08, mv) - .02, q, k=lerp_(2.4, TK, mv)); g = uki(t, b - .05, .6, 1); g > 0 and setattr(X.tama(V3((1.5 * w, y, TOPM + .03)), .07, hikari("#9FE8FF", 2.0, .6 * g, 1.6)), "visible_shadow", False); pai("z7", 0, KAWA_Y, math.pi, n="hero"); hi_bou(0, KAWA_Y, 0, math.pi, 1); a = b + .78
    hit = fusegu(t, a, .013, max(.4, T_S["c3"] - a - .35)) if t >= a else None; baria((0, BY - .02, TOPM + .080), es(t, b + .46, b + .80), t=t, hit=hit); hito(2, "n" if t < b + .3 else "wow", nod=.16 if t < b + .5 else .04); futari(t, "n", "wow"); tenko("25,000", pop(t, c)); miru((0, .20, TOPM + .10), lerp_(1.22, 1.10, u), 37, lerp_(13, -2, u))
def s_c4(u):
    """時間が、ゆっくりになる。光が届く寸前に、白をすべらせて、間に合う"""
    t = u * T_S["c4"]; b = V_("c4", 1, .75); heya(.72); E_ = b + .95; v = sg_(t, .22, E_); q = .10 * es(t, .18, .30) + .78 * v; h = V3((0, BY - .012, TOPM + .095)); s = es(t, b + .05, b + .62); pai("z7", 0, KAWA_Y, math.pi, n="hero"); hi_bou(0, KAWA_Y, 0, math.pi, 1); hit = t - E_; beam([SAKI(), h], .013, es(t, .2, .32) * (1 - es(t, E_ + .75, E_ + .95)), q if t < E_ else 1, t=t * .45)
    x = lerp_(.10, 0, s); y = lerp_(.44, BY + .08, s); haku(x, y, es(t, b + .55, b + .78)); hit > 0 and (wareru(t, h, .013, 1 - es(t, E_ + .75, E_ + .95)), hibana(h, hit, 24, seed=14, r=.24)); baria((0, BY - .02, TOPM + .080), es(t, b + .70, E_ + .02), t=t, hit=hit if hit > 0 else None)
    hito(2, "worry" if t < E_ else "joy", (-lerp_(.10, .02, s) * 1.0, lerp_(-.46, -.40, s), .075), (-.19, -.47, .05), nod=.16 - .12 * es(t, E_, E_ + .2), lean=.22); futari(t, "wow", "wow"); miru((0, .22, TOPM + .11), lerp_(1.10, .88, nm_(sg_(t, 0, E_))), lerp_(28, 39, nm_(sg_(t, .5, E_))), lerp_(-20, 4, nm_(u)))
def s_c5(u):
    """向かいの人の手牌。白が1枚、ぴょこぴょこはねて、出番を待つ。でもビームは、そのまま通る → 白は、しょんぼり"""
    t = u * T_S["c5"]; heya(); b = V_("c5", 1, .8); c = V_("c5", 2, 1.75); w = X.TW * SM * 1.75 * 1.03; yh = .335; sag = suberi(t - c - .34, .26, 4) if t > c + .34 else 0
    for i in range(9):
        x = (i - 4) * w; j = i == 4; hp = (.055 * abs(math.sin((t - b + .5) * 6.2)) if b - .5 < t < c else 0) if j else 0; z = TOPM + X.TL * SM * 1.75 / 2 + hp; k = 1.75 * (1.35 if j and t < c else 1)
        if 3 <= i <= 5 and not j and t > c + .1: x += (-1 if i < 4 else 1) * .0
        ti = .35 * es(t, c + .35, c + .6) if j else 0; o = X.face("z5" if j else "z1", V3((x, yh - (.012 if j else 0), z + (k - 1.75) * X.TL * SM / 2)), (0, -1, 0) if j else (0, 1, 0), (ti, 0, 1), SM * k); o.name = f"te{i}"
    pai("z7", 0, KAWA_Y, math.pi, n="hero"); hi_bou(0, KAWA_Y, 0, math.pi, 1); P1 = MUNE(sag) + V3((0, 0, .030)); M_ = V3((0, yh, TOPM + .185)); t >= c and (beam([SAKI(), M_, P1], .013, uki(t, c + .18, .95, 1), sg_(t, c + .18, c + .34), t=t), hibana(P1, t - c - .33, 18, seed=16, r=.16))
    hito(2, "smile" if t < c + .1 else "wow", (.20, -.47, .05 + .10 * es(t, c + .3, c + .5)), (-.20, -.47, .05 + .10 * es(t, c + .3, c + .5)), sag=sag, nod=.05); futari(t, "n", "n"); miru((0, .24, TOPM + .11), lerp_(1.08, 1.24, es(t, c, c + .5)), 24, lerp_(-9, 3, u))
def s_c6(u):
    """左どなりの人だけ、りっぱなバリアの中で、お茶。ビームは、そのわきを通りぬける"""
    t = u * T_S["c6"]; heya(); b = V_("c6", 1, .7); c = V_("c6", 2, 1.7); a = b + .55; sag = suberi(t - a - .14, .26, 4) if t > a + .14 else 0; pai("z7", 0, KAWA_Y, math.pi, n="hero"); hi_bou(0, KAWA_Y, 0, math.pi, 1); haku(-.235, .0, es(t, b - .1, b + .12), yaw=math.pi / 2, n="haku3", k=2.5); baria((-.235, 0, TOPM + .15), es(t, b + .05, b + .42), .85, .165, t=t)
    beam([SAKI(), MUNE(sag)], .013, uki(t, a, 1.1, 1), sg_(t, a, a + .13), t=t); hibana(MUNE(sag), t - a - .13, 18, seed=18, r=.16); hito(2, "n" if t < a + .1 else "wow", (.18, -.48, .05 + .12 * es(t, a + .1, a + .3)), (-.18, -.48, .05 + .12 * es(t, a + .1, a + .3)), sag=sag); hito(3, "smile", (.045, -.47, .235 + .012 * math.sin(t * 3)), (-.045, -.47, .235 + .012 * math.sin(t * 3)), turn=-.12); yunomi(3, V3((0, -.50, .262 + .012 * math.sin(t * 3)))); hito(1, "worry", turn=.3); miru((-.08, .15, TOPM + .09), lerp_(1.36, 1.20, u), 36, lerp_(24, 16, u))
def yunomi(s, p): q = Rz_(s * math.pi / 2) @ V3((p[0], p[1], 0)); X.cyl(V3((q.x, q.y, TOPM + p[2])), .030, .068, X.mat("yunomi", "#3E6E8E", .35, coat=.4), 32, .006, .026); X.cyl(V3((q.x, q.y, TOPM + p[2] + .030)), .025, .004, X.mat("ocha", "#7E9A3A", .2), 32)
def s_c7(u):
    """リーチの牌は、横向き。文字の頭を左へ倒すと、縦の棒の長い下側は、右どなりの人へ向く → 光は、右へ"""
    t = u * T_S["c7"]; heya(); b = V_("c7", 2, 1.3); c = V_("c7", 3, 2.1); r = sg_(t, b, b + .24); rz = math.pi / 2; h = es(t, .05, .30); pai("z7", 0, lerp_(-.34, KAWA_Y, h), rz, .09 * (1 - h) + .035 * math.sin(math.pi * r), n="hero"); g = es(t, c - .3, c - .05); hi_bou(0, KAWA_Y, 0, math.pi / 2, g)
    bo_(1000, V3((0, -.245 + .0, TOPM + .008)), es(t, .40, .60)); p1 = V3((.545 + SAG0, -.05, TOPM - .030)); sag = suberi(t - c - .16, .22, 4) if t > c + .16 else 0; p1.x += sag; beam([V3((TL_ * .36, KAWA_Y, TOPM + TH_ + .010)), p1], .013, uki(t, c, 1.5, 1), sg_(t, c, c + .13), t=t); hibana(p1, t - c - .13, 20, seed=20, r=.16)
    d = .05 * es(t, c + .13, c + .2) * math.sin(t * 40) * math.exp(-3 * max(0, t - c)); hito(1, "smile" if t < c + .08 else "wow", (.045, -.46, .225 + d), (-.045, -.46, .225 + d), sag=sag, turn=.1); yunomi(1, V3((0, -.49 - sag, .252 + d))); hito(2, "worry" if t < c else "smile", turn=-.3 * es(t, c, c + .3)); hito(3, "n" if t < c else "wow", turn=-.3); miru((.06, .07, TOPM + .07), lerp_(1.30, 1.44, es(t, c - .3, c + .4)), lerp_(52, 44, u), lerp_(3, -9, u))
def bo_(v, p, q=1.0):
    """1,000点棒（青）。卓のまん中に出す、リーチ棒"""
    if q <= .02: return
    X.box(V3(p) + V3((0, 0, .05 * (1 - q))), (.20 * q, .017, .009), X.mat("bo1000", "#2F63C8", .3, coat=.4), bev=.0035); X.tama(V3(p) + V3((0, 0, .0045 + .05 * (1 - q))), .0035, X.mat("boten", "#F4F4F4", .4), (1, 1, .3))
def s_c7k(u):
    """向かいの人は、にこにこ。点数は動かない。となりの人は、まだ固まっている"""
    t = u * T_S["c7_kotae"]; heya(); b = V_("c7_kotae", 2, 1.3); pai("z7", 0, KAWA_Y, math.pi / 2, n="hero"); bo_(1000, V3((0, -.245, TOPM + .008))); hito(2, "joy", (.15 + .10 * es(t, .1, .35), -.47, .05 + .20 * es(t, .1, .35) + .012 * math.sin(t * 9)), (-.15, -.47, .05), nod=.03, turn=.10 * math.sin(t * 3)); hito(1, "wow", (.045, -.46, .225), (-.045, -.46, .225), sag=.22, turn=.1); yunomi(1, V3((0, -.71, .252))); hito(3, "smile", turn=-.3); tenko("25,000", pop(t, .25)); fd("0回", V3((0, KAWA_Y + .02, TOPM + .15)), .095, pop(t, b), "#FFE27A", "oita"); miru((.03, .18, TOPM + .09), lerp_(1.30, 1.20, u), 32, lerp_(-6, 2, u))
def tomaru(t, tu=1.0, r=.014): Q = [SAKI(x).lerp(V3((0, .30, TOPM + .19)), 1) for x in (0,)]; [beam([SAKI(x), V3((x * .5, .20, TOPM + .165))], r * .7, tu, 1, t=t * .12, n=f"tm{i}", ten=i == 1) for i, x in enumerate((-.135, -.045, .045, .135))]
def s_c8(u):
    """4本のビームが、向かいの人の手前で、ぴたっと止まる。全員が見上げて、動けない"""
    t = u * T_S["c8_ng"]; heya(); [(pai("z7", x, KAWA_Y, math.pi, n=f"chu{i}"), hi_bou(x, KAWA_Y, 0, math.pi, 1, n=f"bo{i}")) for i, x in enumerate((-.135, -.045, .045, .135))]; q = es(t, .1, .30); [beam([SAKI(x), V3((x * .5, .20, TOPM + .165))], .010, es(t, .08, .2), q, t=min(t, .4) + .1 * t, n=f"tm{i}", ten=True) for i, x in enumerate((-.135, -.045, .045, .135))]
    hito(2, "worry", (.17, -.49, .16), (-.17, -.49, .16), nod=.06, turn=.16 * math.sin(t * 2.2)); futari(t, "worry", "worry"); miru((0, .16, TOPM + .10), lerp_(1.34, 1.24, u), 29, lerp_(-7, 5, u))
def s_kimeru(u):
    """止まったビームに、だれかが、洗たく物みたいに、3枚の札をぶら下げる。4人が顔をよせる"""
    t = u * T_S["kimeru"]; fudako(t, [es(t, .25 + .22 * j, .45 + .22 * j) for j in range(3)], 1.0, lerp_(1.16, 1.02, u), lerp_(7, 1, u), .9)
FX = (-.20, 0, .20)
def fudako(t, Q, tu, w, az, lean=0.0, maru=(0, 0, 0)):
    heya(); [(pai("z7", x, KAWA_Y, math.pi, n=f"chu{i}"), hi_bou(x, KAWA_Y, 0, math.pi, max(.2, tu), n=f"bo{i}")) for i, x in enumerate((-.135, -.045, .045, .135))]; z = TOPM + .235; tu > .03 and beam([V3((-.36, .06, z)), V3((.36, .06, z))], .009 * max(.35, tu), tu, 1, t=t * .2, n="sao", ten=False); tu > .03 and [beam([SAKI(s * .135), V3((s * .30, .0, TOPM + .15)), V3((s * .36, .06, z))], .006 * max(.35, tu), tu, 1, t=t * .2, n=f"hs{s}", ten=False) for s in (-1, 1)]
    for j, (x, q) in enumerate(zip(FX, Q)):
        if q <= .03: continue
        a = .10 * math.sin(t * 3 + j) * (.4 + .6 * (1 - q)); R_ = Matrix.Rotation(a, 3, "Y"); p = V3((x, .055, z)); d = -.085 * q; X.box(p + R_ @ V3((0, 0, d)), (.165 * q, .006, .125 * q), X.mat("fuda_b", "#FFFDF4", .6), (0, a, 0), .006).name = f"fd{j}"; [X.box(p + R_ @ V3((s * .05 * q, -.004, -.018)), (.012, .014, .034), X.mat("basami", "#E5A23A", .5), (0, a, 0), .003) for s in (-1, 1)]
        fd(("いつ？", "親は？", "白は？")[j], p + R_ @ V3((0, -.01, d)), .036 * q, q, "#14333A", "nuki"); maru[j] > 0 and fd("○", p + R_ @ V3((0, -.012, d)), .082, maru[j], "#E75620", "maru")
    k = .05 * lean; hito(2, "smile", (.13, -.44, .05), (-.13, -.44, .05), yoru=.05 + k, lean=.20, nod=.10); hito(1, "smile", yoru=.05 + k, lean=.18, turn=.35); hito(3, "joy", yoru=.05 + k, lean=.18, turn=-.35); miru((0, .16, TOPM + .11), w, 24, az)
def s_mittsu(u):
    """丸がつくたびに、ビームが細くなって、牌へもどる"""
    t = u * T_S["mittsu"]; T3 = [V_("mittsu", j, d) + .35 for j, d in ((0, .1), (1, 1.1), (2, 2.1))]; m = [pop(t, a) for a in T3]; fudako(t, (1, 1, 1), max(.12, 1 - .30 * sum(m)), lerp_(1.0, .92, u), lerp_(1, -5, u), 1, m)
SANG = ((1, V3((.555 + SAG0, .0, TOPM - .030))), (2, V3((0, .600 + SAG0, TOPM - .030))), (3, V3((-.555 - SAG0, .0, TOPM - .030))))
def sanbon(t, a, w, sag=0.0, c="kin", r=.013, block=None):
    o = SAKI(); p0 = V3((0, KAWA_Y + .06, TOPM + TH_ + .012))
    for s, p in SANG: e = p + Rz_(s * math.pi / 2) @ V3((0, -sag, 0)); e = e if block is None else Rz_(s * math.pi / 2) @ V3((0, -block, 0)) + V3((0, 0, TOPM + .115)); beam([p0, e], r, uki(t, a, w, 1), sg_(t, a, a + .14), c, f"s{s}", t); hibana(e, t - a - .14, 16, c, .20, 20 + s)
def s_ton(u):
    """逆さの東から、光が3方向へ。3人とも、座布団ごと、つーっと後ろへ"""
    t = u * T_S["ton"]; b = V_("ton", 1, 1.9); heya(1.0); g = es(t, .9, b)
    for j, x in enumerate((-.135, -.045, .045, .135)):      # 逆さの東が、1枚ずつ、4枚
        h = es(t, .06 + .24 * j, .26 + .24 * j); h > 0 and pai("z1", x, lerp_(-.36, KAWA_Y, h), math.pi, .10 * (1 - h), n=f"ton{j}"); g > 0 and setattr(X.tama(V3((x, KAWA_Y, TOPM + .035)), .060 + .02 * g, hikari("#FFB020", 2.2, .55 * g, 1.6)), "visible_shadow", False)
    sag = suberi(t - b - .15, .42, 3.4) if t > b + .15 else 0; t >= b and sanbon(t, b, 1.5, sag)
    for s in (1, 2, 3): hito(s, "n" if t < b - .5 else "worry" if t < b + .1 else "wow", (.18, -.49, .05 + .05 * es(t, b + .1, b + .3)), (-.18, -.49, .05 + .05 * es(t, b + .1, b + .3)), sag=sag, nod=.06 - .12 * es(t, b + .1, b + .3))
    miru((0, .12, TOPM + .07), lerp_(1.40, 1.86, es(t, b, b + .8)), lerp_(38, 46, u), lerp_(8, 0, u))
def s_nishi(u):
    """3人が、いっせいに西を切る → 金色の板が3枚、花のように開く → 光が、天井へ散る"""
    t = u * T_S["nishi"]; b = V_("nishi", 1, 1.1); heya(.85); pai("z1", 0, KAWA_Y, math.pi, n="hero"); h = es(t, .25, .55); a = b + .42; B_ = .235
    for s in (1, 2, 3):
        p = Rz_(s * math.pi / 2) @ V3((0, -lerp_(.42, B_ + .07, h), 0)); haku(p.x, p.y, es(t, b - .20, b + .02), yaw=s * math.pi / 2 - math.pi, n=f"nishi{s}", c="z3", k=2.5); baria(Rz_(s * math.pi / 2) @ V3((0, -B_ + .03, 0)) + V3((0, 0, TOPM + .115)), es(t, b - .05 + .06 * s, b + .32 + .06 * s), s * math.pi / 2 - math.pi, .150, "kin", t, f"br{s}", t - a - .14 if t > a + .14 else None, ne=.95 * es(t, b + .05, b + .55)); hito(s, "n" if t < b - .1 else "joy", (.03, -lerp_(.47, .41, h), .07), (-.18, -.47, .05), nod=.10 - .08 * es(t, b, b + .2))
    if t >= a: sanbon(t, a, .95, 0, "kin", .011, B_ - .045)
    v = t - a - .2
    if v > 0: [setattr(X.tama(V3((math.cos(TAU * j / 42 * 5) * (.16 + .60 * (1 - math.exp(-2.6 * v)) * (.4 + .6 * (j % 7) / 6)), .02 + math.sin(TAU * j / 42 * 5) * (.16 + .60 * (1 - math.exp(-2.6 * v)) * (.4 + .6 * (j % 7) / 6)), TOPM + .22 + .72 * (1 - math.exp(-2.6 * v)) * (.6 + .4 * ((j * 5) % 7) / 6) - .10 * v * v)), .0085 * max(.05, 1 - v / 1.6), hikari("#FFE9A8", 6.0, .95, .5)), "visible_shadow", False) for j in range(30)]
    miru((0, .12, TOPM + .11), lerp_(1.52, 1.40, u), 47, lerp_(-10, 6, nm_(u)))
def s_mana(u):
    """しずかな卓。中が、ちょっとだけ光りかけて、あわてて、くるっとまっすぐに向き直る"""
    t = u * T_S["mana"]; heya(.9); b = V_("mana", 2, 1.7); c = b + .25; kawa_b(2, ("z3", "p1", "m9", "s4")); kawa_b(1, ("m1", "s9", "z4")); kawa_b(3, ("s1", "z6", "m8")); h = es(t, .2, .6); q = es(t, b + .25, b + .47); pai("z7", 0, lerp_(-.36, KAWA_Y, h), math.pi * (1 - q), .07 * (1 - h) + .03 * math.sin(math.pi * q), n="hero"); g = es(t, b - .35, b + .05) * (1 - es(t, c + .15, c + .35)); g > .05 and hi_bou(0, KAWA_Y, .03 * math.sin(math.pi * q), math.pi * (1 - q), g)
    for s in (1, 2, 3): hito(s, "n", nod=.12 + .01 * math.sin(t * 2 + s), turn={1: .12, 2: .0, 3: -.12}[s])
    miru((0, .12, TOPM + .07), lerp_(1.20, 1.06, u), 36, lerp_(5, -3, u))
def s_modoru(u):
    """河の牌が、左から順に、とんとんと、まっすぐに。最後の1枚だけ、また逆さで、ほんのり赤い"""
    t = u * T_S["modoru"]; heya(); L = ("m9", "p1", "z4", "s1", "p9"); rd = random.Random(6); w = TW_ * .92; q = lambda j: es(t, .20 + .16 * j, .42 + .16 * j); [pai(c, (j - 2.5) * w, KAWA_Y + rd.uniform(-.02, .02) * (1 - q(j)), rd.choice((-1, 1)) * rd.uniform(.25, .55) * (1 - q(j)), 0, TK * .9, n=f"kw{j}") for j, c in enumerate(L)]; pai("z7", 2.5 * w, KAWA_Y, math.pi, 0, TK * .9, n="hero"); g = es(t, 1.35, 1.8); hi_bou(2.5 * w, KAWA_Y, 0, math.pi, .15 + .85 * g, "#FF3A2A" if g > .3 else "#A83A34", TK * .9)
    v = V_("modoru", 2, 1.3)
    for j, (c, n) in enumerate((("#E8B62A", 1), ("#2F63C8", 3))):
        for i in range(n): e = es(t, v - .25 + .10 * (j + i), v + .25 + .10 * (j + i)); X.box((.0 + .0 * i, lerp_(.36, .08 + .024 * (j + i), e), TOPM + .008 + .05 * math.sin(math.pi * e)), (.20, .017, .009), X.mat("bo" + c, c, .3, coat=.4), bev=.0035).name = f"bo{j}{i}"; X.tama((.0, lerp_(.36, .08 + .024 * (j + i), e), TOPM + .0130 + .05 * math.sin(math.pi * e)), .0035, X.mat("boten", "#F4F4F4", .4), (1, 1, .3))
    hito(2, "smile" if t < v else "joy", (.06, -.43 + .05 * es(t, v - .2, v + .3), .06), (-.16, -.47, .05), nod=.10); futari(t, "smile", "joy"); z = es(t, 1.55, 2.3); miru((.09 * z, lerp_(.15, .06, z), TOPM + .08), lerp_(1.24, .92, z), lerp_(34, 40, z), lerp_(-6, 3, u))
def s_deji(u):
    """4人の部屋をうしろに残す（手前のスマホは、clip_beam.py）。向かいの人が、お守りのように、白を立てる"""
    t = u * T_S["deji"]; heya(); h = es(t, .2, .6); haku(.0, lerp_(.44, .30, h), 1, k=2.6); hito(2, "joy", (.05, lerp_(-.48, -.42, h), .10), (-.16, -.47, .05), nod=.08); futari(t, "joy", "smile"); miru((0, .36, TOPM - .43), lerp_(1.52, 1.44, u), 26, lerp_(4, -2, u))
def s_end(u):
    """締め: 新人が中を、向かいの人が白を、顔の横に。新人の中が、くるっと逆さになりかける"""
    a = u * 24; owari4(u, None, {0: (MOTU(1, a), L0), 2: (MOTU(1, a + 1), FURU(-1, a + 2))}); motsu(0, lambda: X.face("z7", (0, 0, 0), (0, 1, 0), (0, 0, 1), 1, .9 * es(u, .45, .60) * (1 - es(u, .66, .74))), "R", (0, .045, .055), SM * 3.6); motsu(2, tate("z5"), "R", (0, .045, .055), SM * 3.6)
_FU0 = dict(op=s_op, deru=s_deru, tate=s_tate, local=s_local, yon_ng=s_yon, kaku=s_kaku, bar_ng=s_bar, nana=s_nana, c1=s_c1, c2=s_c2, c3=s_c3, c4=s_c4, c5=s_c5, c6=s_c6, c7=s_c7, c7_kotae=s_c7k, c8_ng=s_c8, kimeru=s_kimeru, mittsu=s_mittsu, ton=s_ton, nishi=s_nishi, mana=s_mana, modoru=s_modoru, deji=s_deji, ap_end=s_end)
FU.update({k: (lambda f: lambda u: (MJ_.clear(), f(u))[1])(f) for k, f in _FU0.items()})

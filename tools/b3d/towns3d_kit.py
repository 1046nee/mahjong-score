# -*- coding: utf-8 -*-
"""出身地マップ v3 の町の部品（その2）。towns3d.py から exec される（towns3d.py・gakuen3d.py・scene.py の道具を使う）。
墨田区と同じ質（2026-12-20 ユーザーの指定「このような感じで」）で37か所を組むための、大きな部品:
  空（Poly Haven の puresky＝空だけの写真。外国の町並みが映らない）・地形（ノイズで起伏をつけた地面・山・雪の山）・
  草や木のモデルをまく・雪や花びらを降らせる・電車・飛行機・船・鳥居・お寺・お城・塔・観覧車・灯台・田んぼ・畑の列
"""
from mathutils import noise as _nz

# ---------------- 空 ----------------
SKYMAP = {      # 時間帯 → (Poly Haven の空だけの写真, 明るさ)
    "day": ("kloofendal_48d_partly_cloudy_puresky", 1.0), "clear": ("kloofendal_43d_clear_puresky", 1.0),
    "morning": ("qwantani_morning_puresky", .9), "mist": ("kloofendal_misty_morning_puresky", 1.0),
    "dusk": ("qwantani_dusk_2_puresky", 1.2), "sunset": ("qwantani_sunset_puresky", 1.1),
    "night": ("qwantani_night_puresky", 1.0), "overcast": ("kloofendal_overcast_puresky", 1.0),
    "winter": ("snow_field_puresky", 1.0), "autumn": ("autumn_field_puresky", 1.0),
}
def sky(kind, strength=None, rot=0.0):
    if not ph_ok(): return
    id_, k = SKYMAP[kind]; world_hdri(id_, k if strength is None else strength, rot)

# ---------------- 地形 ----------------
def fbm(x, y, oct_=4, seed=0.0):
    v = 0.0; a = 1.0; f = 1.0
    for _ in range(oct_): v += a * _nz.noise(Vector((x * f + seed, y * f - seed, seed * .37))); a *= .5; f *= 2.03
    return v
def terrain(name, O, w, d, m, fn=None, seg=96, amp=.25, freq=.06):
    """起伏のある地面（板1枚にしない）。fn(x, y)→高さ（O からの相対）。無ければノイズの小さな起伏"""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=seg, y_segments=seg, size=.5)
    for v in bm.verts:
        x = v.co.x * w; y = v.co.y * d
        z = fn(x, y) if fn else amp * fbm(x * freq, y * freq)
        v.co = Vector((x, y, z))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); o = bpy.data.objects.new(name, me); add(o); o.location = O; return o
def mtn_mat(name, low="#3F5E34", mid="#6E6A5E", snow=None, z0=0.0, z1=100.0, zs=None):
    """山の色: ふもとは森・上は岩・（あれば）上の方は雪。高さとノイズでまぜる"""
    if name in _PM: return _PM[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m)
    g = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"], sp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .04; nz.inputs["Detail"].default_value = 10; nt.links.new(g.outputs["Position"], nz.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; nt.links.new(nz.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = (z1 - z0) * .35; nt.links.new(sp.outputs["Z"], ad.inputs[2])
    mr = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(ad.outputs[0], mr.inputs["Value"]); mr.inputs["From Min"].default_value = z0; mr.inputs["From Max"].default_value = z1
    cr = nt.nodes.new("ShaderNodeValToRGB"); E = cr.color_ramp.elements
    E[0].position = .25; E[0].color = hexc(low); E[1].position = .55; E[1].color = hexc(mid)
    if snow:
        e = E.new(min(.98, (zs - z0) / (z1 - z0) if zs else .7)); e.color = hexc(mid); e2 = E.new(min(.99, e.position + .04)); e2.color = hexc(snow); E[-1].color = hexc(snow)
    nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
    dn = nt.nodes.new("ShaderNodeTexNoise"); dn.inputs["Scale"].default_value = 1.2; dn.inputs["Detail"].default_value = 8; nt.links.new(g.outputs["Position"], dn.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = .35; nt.links.new(cr.outputs["Color"], mx.inputs[6]); nt.links.new(dn.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .9
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; nt.links.new(dn.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    _PM[name] = m; return m
def mountain(name, p, r, h, m, rough=.18, flat=0.0, ridge=(1.0, 1.0), seed=0.0, seg=110, peaks=None):
    """山: 裾の広い形＋ノイズのひだ。flat＝頂上を平らにする割合（樽前山の溶岩ドームなど）。peaks＝[(dx, dy, 高さの割合, 半径の割合)]（筑波山の2つの峰）"""
    pk = peaks or [(0, 0, 1.0, 1.0)]
    def fn(x, y):
        z = 0.0
        for dx, dy, hk, rk in pk:
            dd = math.sqrt(((x - dx * r) / (ridge[0] * rk)) ** 2 + ((y - dy * r) / (ridge[1] * rk)) ** 2) / r
            prof = max(0.0, 1 - dd) ** 1.6
            if flat: prof = min(prof, 1 - flat) / (1 - flat)
            z = max(z, h * hk * prof)
        return z * (1 + rough * fbm(x * 3 / r, y * 3 / r, 5, seed)) + rough * h * .15 * fbm(x * 9 / r, y * 9 / r, 3, seed + 3) * (z / h)
    return terrain(name, p, 2.2 * r * max(ridge), 2.2 * r * max(ridge), m, fn, seg)
def hills(name, O, n, x0, x1, y0, y1, rmin, rmax, hmin, hmax, m):
    """遠くの低い山なみ（木でおおった丘）"""
    for j in range(n):
        q = O + Vector((TR.uniform(x0, x1), TR.uniform(y0, y1), -.5)); mountain(f"{name}{j}", q, TR.uniform(rmin, rmax), TR.uniform(hmin, hmax), m, .25, 0, (1.5, 1), TR.uniform(0, 50), 48)

# ---------------- モデルをまく（Poly Haven） ----------------
def scatter(name, id_, n, O, x0, x1, y0, y1, smin=.8, smax=1.3, avoid=None, zfn=None):
    """草・やぶ・石を n 個まく。avoid(x, y)→True ならそこは空ける（道・人の立つ所）"""
    if not ph_ok(): return
    k = 0
    for i in range(n * 3):
        if k >= n: break
        x = TR.uniform(x0, x1); y = TR.uniform(y0, y1)
        if avoid and avoid(x, y): continue
        z = zfn(x, y) if zfn else 0.0
        ph_model(f"{name}{k}", id_, O + Vector((x, y, z)), TR.uniform(0, 6.28), TR.uniform(smin, smax)); k += 1

# ---------------- 降るもの（雪・花びら・落ち葉） ----------------
def falling(name, town, O, n, size, box, m, speed=1.0, sway=.4, spin=False):
    """box=(x0, x1, y0, y1, z0, z1)。毎コマ下へ動かし、下に着いたら上にもどす"""
    P = []
    for i in range(n):
        o = bbox(f"{name}{i}", size, O + Vector((TR.uniform(box[0], box[1]), TR.uniform(box[2], box[3]), TR.uniform(box[4], box[5]))), m, (TR.uniform(0, 6), TR.uniform(0, 6), 0), r=.3)
        P.append((o, o.location.copy(), TR.uniform(.7, 1.3), TR.uniform(0, 6.28)))
    H = box[5] - box[4]
    def f(t):
        for o, p0, k, ph in P:
            z = (p0.z - O.z - box[4] - speed * k * t) % H + box[4] + O.z
            o.location = (p0.x + sway * math.sin(t * 1.3 + ph), p0.y + sway * .5 * math.cos(t * 1.1 + ph), z)
            if spin: o.rotation_euler = (t * 2 * k + ph, t * 1.4 + ph, 0)
    ANIMS.append((town, f))

# ---------------- 乗り物 ----------------
def train(name, p, rot=0.0, cars=2, body="#E8E8E8", band="#E8752E", band2=None, L=19.5, W=2.9, Hh=3.7, lit=0.0, roof="#8E959B", front_round=True):
    """電車（ロゴ・社名なし）: 角の丸い車体・帯・窓の列・ドア・屋根の機器・パンタグラフ・前の窓とライト"""
    r = bpy.data.objects.new(name, None); add(r); r.location = p; r.rotation_euler = (0, 0, rot)
    B = pmat("tr_b" + body, body, .3, .04, metal=.25); BD = pmat("tr_d" + band, band, .35, .05); GL = glow("tr_win", "#FFE4B8", 2.2) if lit else M_GLASS
    for k in range(cars):
        x = -k * (L + .6)
        bbox(f"{name}b{k}", (L, W, Hh - .5), Vector((x, 0, .5 + (Hh - .5) / 2)), B, parent=r, r=.07)
        bbox(f"{name}bd{k}", (L + .02, W + .02, .32), Vector((x, 0, 1.25)), BD, parent=r, r=.1)
        if band2: bbox(f"{name}bt{k}", (L + .02, W + .02, .14), Vector((x, 0, 3.0)), pmat("tr_d" + band2, band2, .35, .05), parent=r, r=.2)
        bbox(f"{name}w{k}", (L - 1.4, W + .03, .95), Vector((x, 0, 2.25)), GL, parent=r, r=.06)
        for q in range(4):
            dx = x - L / 2 + 2.4 + q * (L - 4.8) / 3; bbox(f"{name}dr{k}{q}", (1.3, W + .05, 2.0), Vector((dx, 0, 1.6)), pmat("tr_door", "#B8BDC2", .3, .03, metal=.4), parent=r, r=.05)
            bbox(f"{name}dw{k}{q}", (.5, W + .07, .8), Vector((dx, 0, 2.15)), GL, parent=r, r=.1)
        bbox(f"{name}rf{k}", (L - .4, W - .3, .25), Vector((x, 0, Hh + .1)), pmat("tr_roof" + roof, roof, .5), parent=r, r=.3)
        for q in range(3): bbox(f"{name}ac{k}{q}", (1.6, 1.6, .35), Vector((x - 5 + q * 5, 0, Hh + .35)), pmat("tr_ac", "#C9CDD1", .4), parent=r, r=.2)
        bbox(f"{name}sk{k}", (L - 2, W - .4, .6), Vector((x, 0, .25)), M_BLACKW, parent=r, r=.1)
        for sx in (-L / 2 + 2.6, L / 2 - 2.6):
            for sy in (-.75, .75): fsphere(f"{name}wh{k}{sx}{sy}", .43, Vector((x + sx, sy * 1.0, .2)), M_BLACKW, (1, .3, 1), r)
    # 先頭: 前の窓・ライト・パンタグラフ
    bbox(name + "fw", (.06, W - .5, 1.0), Vector((L / 2 + .02, 0, 2.5)), pmat("tr_fw", "#1A2430", .05), parent=r, r=.1)
    for sy in (-.95, .95): fsphere(f"{name}hl{sy}", .14, Vector((L / 2 + .05, sy, 1.55)), glow("hl", "#FFF6E0", 6), parent=r)
    for k in range(cars):
        x = -k * (L + .6)
        for a_, b_ in (((x - 1.2, 0, Hh + .3), (x, 0, Hh + 1.6)), ((x + 1.2, 0, Hh + .3), (x, 0, Hh + 1.6))): flimb(f"{name}pg{k}{a_[0]}", Vector(a_), Vector(b_), .03, M_METALK, r)
        bbox(f"{name}pt{k}", (.12, 1.6, .05), Vector((x, 0, Hh + 1.62)), M_METALK, parent=r, r=.2)
    return r
def track(name, a, b, gauge=1.067, ballast=True):
    """線路: 砂利・まくら木・2本のレール"""
    d = b - a; L = d.length; ang = math.atan2(d.y, d.x); u = d.normalized(); mid = (a + b) / 2
    if ballast: bbox(name + "bl", (L, 3.4, .35), mid + Vector((0, 0, .1)), pmat("ballast", "#8A8580", .95, .35, 40, .8), (0, 0, ang), r=.05)
    n = int(L / .62)
    for i in range(n): bbox(f"{name}sl{i}", (.24, 2.1, .14), a + u * (i * .62) + Vector((0, 0, .32)), pmat("sleeper", "#6E655A", .8, .25, 10, .3), (0, 0, ang), r=.1)
    for s in (-gauge / 2, gauge / 2):
        o = Vector((-u.y, u.x, 0)) * s; flimb(name + f"r{s}", a + o + Vector((0, 0, .45)), b + o + Vector((0, 0, .45)), .045, M_METALK)
def catenary(name, a, b, step=40.0, h=5.6):
    """架線の柱と線"""
    d = b - a; n = max(1, int(d.length / step)); tops = []
    for i in range(n + 1):
        q = a + d * (i / n) + Vector((0, 2.4, 0)); cyl(f"{name}p{i}", .12, h + .8, q, M_POLE)
        bbox(f"{name}a{i}", (.08, 2.6, .08), q + Vector((0, -1.3, h)), M_METALK, r=.2); tops.append(q + Vector((0, -2.4, h - .2)))
    for i in range(n): curve_line(f"{name}w{i}", sag(tops[i], tops[i + 1], .15, 6), .012, M_WIRE)
def jet(name, p, rot=(0, 0, 0), s=1.0, body="#F4F5F6", belly="#C9CED3", tail="#2E5FA8"):
    """旅客機（会社の色・ロゴなし）: 胴・とがった鼻・主翼・水平と垂直の尾翼・エンジン・窓の列・光"""
    r = bpy.data.objects.new(name, None); add(r); r.location = p; r.rotation_euler = rot; r.scale = (s, s, s)
    B = pmat("jet_b" + body, body, .25, .03, metal=.2)
    flimb(name + "f", Vector((-16, 0, 0)), Vector((16, 0, 0)), 2.0, B, r); fsphere(name + "n", 2.0, Vector((16, 0, 0)), B, (2.0, 1, 1), r)
    fsphere(name + "t", 2.0, Vector((-16, 0, .4)), B, (3.2, .8, .7), r)
    bbox(name + "bl", (30, 3.6, 1.2), Vector((0, 0, -1.4)), pmat("jet_bl" + belly, belly, .3), parent=r, r=.4)
    bbox(name + "win", (24, 4.02, .28), Vector((0, 0, .6)), pmat("jet_win", "#1E2A36", .1), parent=r, r=.3)
    bbox(name + "cw", (.8, 3.2, .4), Vector((18.6, 0, .7)), pmat("jet_win", "#1E2A36", .1), parent=r, r=.3)
    for sy in (-1, 1):
        w = bbox(name + f"w{sy}", (7, 15, .4), Vector((-1, sy * 9, -.9)), B, (0, 0, math.radians(sy * 28)), parent=r, r=.15)
        flimb(name + f"e{sy}", Vector((.2, sy * 6.0, -2.2)), Vector((4.2, sy * 6.0, -2.2)), .9, pmat("jet_eng", "#D9DCDF", .3, .03, metal=.4), r)
        bbox(name + f"h{sy}", (3.4, 6, .25), Vector((-18, sy * 3.4, .9)), B, (0, 0, math.radians(sy * 30)), parent=r, r=.2)
        fsphere(name + f"nl{sy}", .25, Vector((-3.5, sy * 15.5, -.7)), glow("nav" + ("g" if sy > 0 else "r"), "#40FF60" if sy > 0 else "#FF3030", 20), parent=r)
    bbox(name + "fin", (5.5, .35, 6), Vector((-18.5, 0, 3.6)), pmat("jet_tail" + tail, tail, .3), (0, math.radians(-30), 0), parent=r, r=.2)
    return r
def boat(name, p, rot=0.0, L=12.0, col="#E8E6DE", cabin="#F4F4F2", mast=True, lights=0):
    """漁船・小舟: 細い船体（舳先が上がる）・操舵室・マスト・旗"""
    r = bpy.data.objects.new(name, None); add(r); r.location = p; r.rotation_euler = (0, 0, rot)
    H = pmat("bt_h" + col, col, .45, .1)
    bbox(name + "h", (L, L * .28, 1.4), Vector((0, 0, .2)), H, parent=r, r=.25); fsphere(name + "bw", L * .14, Vector((L * .48, 0, .55)), H, (2.2, 1, .6), r)
    bbox(name + "kl", (L * .98, L * .29, .25), Vector((0, 0, -.35)), pmat("bt_k", "#B8352B", .5), parent=r, r=.3)
    bbox(name + "c", (L * .22, L * .2, 1.6), Vector((-L * .18, 0, 1.6)), pmat("bt_c" + cabin, cabin, .45), parent=r, r=.08)
    bbox(name + "cw", (L * .23, L * .21, .45), Vector((-L * .18, 0, 1.95)), glow("bt_cw", "#FFE2A8", 2.0) if lights else M_GLASS, parent=r, r=.1)
    if mast:
        flimb(name + "m", Vector((L * .12, 0, .8)), Vector((L * .12, 0, 6.0)), .07, M_WHITE, r)
        bbox(name + "fl", (.9, .02, .6), Vector((L * .12 - .5, 0, 5.6)), pmat("bt_flag", "#D7262E", .7), parent=r, r=.1)
        for k in range(lights): fsphere(f"{name}lt{k}", .2, Vector((L * .4 - k * 1.2, 0, 3.0 - .3 * k)), glow("bt_lamp", "#FFFAE0", 30), parent=r)
    return r

# ---------------- 建物（和） ----------------
def hiproof(name, w, d, h, loc, m, rot=0.0, flare=.0):
    """寄棟の屋根（四方へ下がる）。のきの厚み（flare）は下に薄い板を足して見せる"""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rx = max(0.0, (w - d) / 2); ry = max(0.0, (d - w) / 2)
    c = [bm.verts.new(v) for v in ((-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0))]
    if rx == 0 and ry == 0:
        t = bm.verts.new((0, 0, h)); F = [(c[0], c[1], t), (c[1], c[2], t), (c[2], c[3], t), (c[3], c[0], t)]
    elif rx:
        a_ = bm.verts.new((-rx, 0, h)); b_ = bm.verts.new((rx, 0, h)); F = [(c[0], c[1], b_, a_), (c[1], c[2], b_), (c[2], c[3], a_, b_), (c[3], c[0], a_)]
    else:
        a_ = bm.verts.new((0, -ry, h)); b_ = bm.verts.new((0, ry, h)); F = [(c[0], c[1], a_), (c[1], c[2], b_, a_), (c[2], c[3], b_), (c[3], c[0], a_, b_)]
    for f in F: bm.faces.new(f)
    bm.faces.new((c[3], c[2], c[1], c[0]))
    bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); add(o); o.location = loc; o.rotation_euler = (0, 0, rot)
    if flare: bbox(name + "_e", (w, d, flare), Vector((0, 0, -flare / 2)), m, parent=o, r=.02)
    return o
def torii(name, p, h=6.0, col="#C8362E", rot=0.0):
    """鳥居（明神鳥居）: 2本の柱・笠木（両端が反る）・島木・貫・額"""
    r = bpy.data.objects.new(name, None); add(r); r.location = p; r.rotation_euler = (0, 0, rot)
    R = pmat("torii" + col, col, .5, .1); K = pmat("torii_k", "#1E1C1A", .5)
    for sx in (-1, 1): flimb(f"{name}c{sx}", Vector((sx * h * .32, 0, 0)), Vector((sx * h * .3, 0, h * .92)), h * .045, R, r); cyl(f"{name}bs{sx}", h * .06, h * .06, Vector((sx * h * .32, 0, 0)), K).parent = r
    bbox(name + "kasa", (h * 1.05, h * .1, h * .06), Vector((0, 0, h * .98)), K, parent=r, r=.15)
    for sx in (-1, 1): bbox(f"{name}sori{sx}", (h * .16, h * .1, h * .06), Vector((sx * h * .56, 0, h * 1.0)), K, (0, math.radians(-sx * 12), 0), parent=r, r=.15)
    bbox(name + "shima", (h * .95, h * .09, h * .06), Vector((0, 0, h * .91)), R, parent=r, r=.1)
    bbox(name + "nuki", (h * .82, h * .07, h * .05), Vector((0, 0, h * .72)), R, parent=r, r=.1)
    bbox(name + "gaku", (h * .1, h * .03, h * .16), Vector((0, -h * .04, h * .82)), pmat("torii_g", "#1E1C1A", .5), parent=r, r=.1)
    return r
def temple(name, p, w=16, d=12, h=7, rot=0.0, wood="#6E4A32", roof="#3A3F44", red=False, lit=0.0):
    """お堂: 石の基壇・柱の列・格子の戸・大きな入母屋風の屋根（反り・のき）・棟の飾り"""
    r = bpy.data.objects.new(name, None); add(r); r.location = p; r.rotation_euler = (0, 0, rot)
    W = pmat("tp_w" + wood + str(red), "#B8352B" if red else wood, .7, .2, 8, .3)
    bbox(name + "kd", (w + 3, d + 3, 1.0), Vector((0, 0, .5)), M_STONE, parent=r, r=.03)
    bbox(name + "body", (w, d, h), Vector((0, 0, 1 + h / 2)), pmat("tp_wall", "#EDE6D6", .8, .1), parent=r, r=.01)
    n = max(3, int(w / 2.6))
    for i in range(n + 1):
        x = -w / 2 + i * w / n
        cyl(f"{name}pl{i}", .28, h, Vector((x, -d / 2 - .4, 1)), W).parent = r
        if i < n: bbox(f"{name}dr{i}", (w / n - .7, .1, h * .7), Vector((x + w / (2 * n), -d / 2 - .05, 1 + h * .35)), glow("tp_shoji", "#FFE2B0", 1.5) if lit else pmat("tp_kousi", "#4A3424", .7, .2, 30, .5), parent=r, r=.02)
    bbox(name + "nuki", (w + .6, .5, .5), Vector((0, -d / 2 - .4, 1 + h - .3)), W, parent=r, r=.05)
    RF = kawara(name + "rfm", roof, .3)
    rf = hiproof(name + "rf", w + 6, d + 6, h * .75, Vector((0, 0, 1 + h)), RF, 0, .0); rf.parent = r
    pr = prism(name + "gab", (w * .55, d * .5, h * .5), Vector((0, 0, 1 + h + h * .45)), RF); pr.parent = r; pr.rotation_euler = (0, 0, math.pi / 2)
    bbox(name + "mune", (w * .62 + 2, .7, .6), Vector((0, 0, 1 + h + h * .95)), pmat("tp_mune", "#2A2E32", .5), parent=r, r=.2)
    for sx in (-1, 1): fsphere(f"{name}oni{sx}", .6, Vector((sx * (w * .31 + 1.2), 0, 1 + h + h * 1.05)), pmat("tp_mune", "#2A2E32", .5), (.6, .6, 1), r)
    return r
def pagoda(name, p, tiers=3, base=6.0, tier_h=4.0, wood="#9A4A30", roof="#3A3F44"):
    """塔（三重塔・五重塔）: 段ごとに小さくなる胴・大きな屋根・てっぺんの相輪"""
    r = bpy.data.objects.new(name, None); add(r); r.location = p
    W = pmat("pg_w" + wood, wood, .7, .2, 8, .3); RF = kawara(name + "rf", roof, .3); z = 1.0
    bbox(name + "kd", (base + 2, base + 2, 1), Vector((0, 0, .5)), M_STONE, parent=r, r=.03)
    for k in range(tiers):
        s = base * (1 - .1 * k)
        bbox(f"{name}b{k}", (s, s, tier_h * .7), Vector((0, 0, z + tier_h * .35)), W, parent=r, r=.02)
        rf = hiproof(f"{name}r{k}", s + 3.4, s + 3.4, tier_h * .35, Vector((0, 0, z + tier_h * .7)), RF); rf.parent = r
        z += tier_h
    flimb(name + "sr", Vector((0, 0, z - tier_h * .3)), Vector((0, 0, z + tier_h * 1.4)), .18, pmat("pg_sorin", "#6E6A3E", .4, .1, metal=.6), r)
    for k in range(7): cyl(f"{name}ring{k}", .45, .1, Vector((0, 0, z + k * .3)), pmat("pg_sorin", "#6E6A3E", .4, .1, metal=.6)).parent = r
    return r
def jcastle(name, p, tiers=3, base=(18, 14), tier_h=5.0, wall="#F2EFE6", roof="#3E4A52", black=False, stone_h=8.0, shachi=True, rot=0.0):
    """天守: 石垣（反りのある台）・段ごとの白い（黒い）壁・窓・入母屋の屋根と千鳥破風・金の鯱"""
    r = bpy.data.objects.new(name, None); add(r); r.location = p; r.rotation_euler = (0, 0, rot)
    for k in range(int(stone_h / .8)):      # 石垣（上ほど細い・段ごとに石の模様）
        u = k / (stone_h / .8); s = 1.18 - .18 * u ** 1.6
        bbox(f"{name}sg{k}", (base[0] * s + 2, base[1] * s + 2, .8), Vector((0, 0, k * .8 + .4)), pmat("cs_stone", "#8E887C", .95, .35, 2.2, .9, dark="#5A564E"), parent=r, r=.02)
    WL = pmat("cs_wall" + wall, wall, .7, .05, 3, .05); BK = pmat("cs_black", "#1E1D1C", .5, .12, 12, .2); RF = kawara(name + "rf", roof, .25)
    z = stone_h; w, d = base
    for k in range(tiers):
        bbox(f"{name}t{k}", (w, d, tier_h), Vector((0, 0, z + tier_h / 2)), BK if black else WL, parent=r, r=.01)
        if black: bbox(f"{name}tw{k}", (w + .02, d + .02, tier_h * .28), Vector((0, 0, z + tier_h * .86)), WL, parent=r, r=.01)
        else: bbox(f"{name}tk{k}", (w + .02, d + .02, tier_h * .22), Vector((0, 0, z + tier_h * .11)), pmat("cs_koshi", "#4A4440", .6), parent=r, r=.01)
        nw = max(2, int(w / 3))
        for q in range(nw): bbox(f"{name}wn{k}{q}", (1.0, .2, 1.1), Vector((-w / 2 + (q + .5) * w / nw, -d / 2 - .05, z + tier_h * .55)), pmat("cs_win", "#2A2624", .6), parent=r, r=.08)
        rf = hiproof(f"{name}r{k}", w + 3.0, d + 3.0, tier_h * .55, Vector((0, 0, z + tier_h)), RF, 0, .25); rf.parent = r
        if k < tiers - 1:
            g = prism(f"{name}hf{k}", (w * .45, 2.2, tier_h * .55), Vector((0, -d / 2 - .3, z + tier_h + .1)), RF); g.parent = r      # 千鳥破風（正面の三角）
            bbox(f"{name}hfw{k}", (w * .36, .1, tier_h * .28), Vector((0, -d / 2 - 1.3, z + tier_h + .45)), WL, parent=r, r=.01)
        z += tier_h; w *= .76; d *= .76
    bbox(name + "mune", (w / .76 * .55 + 1, .6, .6), Vector((0, 0, z + tier_h * .55 - .2)), pmat("cs_mune", "#2A2E32", .5), parent=r, r=.2)
    if shachi:
        for sx in (-1, 1): fsphere(f"{name}sh{sx}", .55, Vector((sx * (w / .76 * .3 + .4), 0, z + tier_h * .55 + .4)), pmat("cs_gold", "#E0B040", .25, .1, metal=1.0), (.6, .8, 1.4), r)
    return r

# ---------------- 遊び・名物 ----------------
def ferris(name, p, R=50.0, n=60, rot=0.0, cols=("#FF5A8A", "#5AC8FF", "#FFE45A", "#7CFF7A")):
    """観覧車: 輪・スポーク・ゴンドラ・光の模様（ANIMS で回す）"""
    r = bpy.data.objects.new(name, None); add(r); r.location = p + Vector((0, 0, R + 6)); r.rotation_euler = (0, 0, rot)
    wheel = bpy.data.objects.new(name + "w", None); add(wheel); wheel.parent = r
    for sx in (-1.5, 1.5):
        for k in range(n):
            a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 1) / n
            flimb(f"{name}rim{sx}{k}", Vector((math.cos(a0) * R, sx, math.sin(a0) * R)), Vector((math.cos(a1) * R, sx, math.sin(a1) * R)), .35, glow("fw_" + cols[k % len(cols)], cols[k % len(cols)], 5), wheel)
            if k % 2 == 0: flimb(f"{name}sp{sx}{k}", Vector((0, sx, 0)), Vector((math.cos(a0) * R, sx, math.sin(a0) * R)), .12, glow("fw_spk", "#DDEBFF", 2), wheel)
    for k in range(n):
        a = 2 * math.pi * k / n; bbox(f"{name}g{k}", (1.6, 2.4, 2.0), Vector((math.cos(a) * (R + 1.5), 0, math.sin(a) * (R + 1.5) - 1.2)), glow("fw_gon", "#FFF2D8", 1.2), parent=wheel, r=.2)
    for sx in (-1, 1):
        for sy in (-5, 5): flimb(f"{name}leg{sx}{sy}", Vector((0, sy * .3, 0)), Vector((sx * R * .45, sy, -R - 6)), 1.0, M_WHITE, r)
    flimb(name + "hub", Vector((0, -4, 0)), Vector((0, 2, 0)), 3, glow("fw_hub", "#FFFFFF", 4), r)
    return wheel
def lighthouse(name, p, h=15.0, col="#F4F4F2"):
    r = bpy.data.objects.new(name, None); add(r); r.location = p
    W = pmat("lh" + col, col, .5, .05)
    for k in range(10): cyl(f"{name}b{k}", 2.2 - k * .07, h / 10 + .02, Vector((0, 0, k * h / 10)), W).parent = r
    cyl(name + "gal", 2.0, .3, Vector((0, 0, h)), M_BLACKW).parent = r
    cyl(name + "lamp", 1.1, 1.6, Vector((0, 0, h + .3)), glow("lh_lamp", "#FFF6D0", 20)).parent = r
    fsphere(name + "dome", 1.2, Vector((0, 0, h + 2.0)), pmat("lh_dome", "#B8352B", .4), (1, 1, .7), r)
    beam = bpy.data.objects.new(name + "beam", None); add(beam); beam.parent = r; beam.location = (0, 0, h + 1.1)
    bm = bbox(name + "bm", (60, 1.4, 1.4), Vector((30, 0, 0)), pmat("lh_beam", "#FFF6D0", .5, 0, emit=.6), parent=beam, r=.3); bm.visible_shadow = False
    return beam
def paddy(name, O, x0, x1, y0, y1, cell=(14, 8), water_col="#6E8A7A", rice=None, n_rice=0, gold=False):
    """田んぼ: あぜ（細い土の線）で区切った水面か稲。rice があれば稲の株をまく"""
    W = water("pd_w" + water_col, water_col, .08, 1.5, .1) if not rice else pmat("pd_r" + str(gold), "#C9A640" if gold else "#5E8A3A", .85, .35, 9, .6, dark="#8A7A30" if gold else "#3E6A2A")
    bbox(name + "f", (x1 - x0, y1 - y0, .2), O + Vector(((x0 + x1) / 2, (y0 + y1) / 2, -.1)), W, r=.001)
    AZ = pmat("pd_aze", "#7A6A4E", .9, .3, 12, .4)
    x = x0
    while x <= x1: bbox(f"{name}ax{x}", (.5, y1 - y0, .25), O + Vector((x, (y0 + y1) / 2, .05)), AZ, r=.2); x += cell[0]
    y = y0
    while y <= y1: bbox(f"{name}ay{y}", (x1 - x0, .5, .25), O + Vector(((x0 + x1) / 2, y, .05)), AZ, r=.2); y += cell[1]
    if rice:
        for i in range(n_rice):
            q = O + Vector((TR.uniform(x0, x1), TR.uniform(y0, y1), 0)); fsphere(f"{name}rc{i}", .3, q + Vector((0, 0, .35)), W, (1, 1, 1.6))
def crop_rows(name, O, x0, x1, y0, y1, gap=1.6, m=None, h=.9, rot=0.0, rr=.55):
    """畑の列（茶畑のかまぼこ・キャベツ・大根の葉）: 長いふくらみを並べる"""
    m = m or M_LEAF; y = y0; k = 0
    while y <= y1:
        L = x1 - x0; fsphere(f"{name}{k}", 1.0, O + Vector(((x0 + x1) / 2, y, h * .5)), m, (L / 2, rr, h)); y += gap; k += 1
def crowd(name, O, n, x0, x1, y0, y1, face=math.pi, cols=None, s=(.85, 1.0)):
    for i in range(n):
        person_mob(f"{name}{i}", O + Vector((TR.uniform(x0, x1), TR.uniform(y0, y1), 0)), face + TR.uniform(-.4, .4), TR.choice(cols) if cols else None, TR.uniform(*s))
def sea(name, O, w, d, col="#1E4A66", z=-1.0, strength=.5, scale=1.2):
    bbox(name, (w, d, .2), O + Vector((0, 0, z - .1)), water(name + "m", col, .04, scale, strength), r=0)
def sign_board(name, p, w, h, col, rot=0.0, emit=0.0):
    """文字の無い看板（ロゴ・店の名前は出さない）: 色の板とふちだけ"""
    r = bpy.data.objects.new(name, None); add(r); r.location = p; r.rotation_euler = (0, 0, rot)
    bbox(name + "b", (w, .12, h), Vector((0, 0, 0)), glow("sb" + col, col, emit) if emit else pmat("sb" + col, col, .5), parent=r, r=.05)
    bbox(name + "f", (w + .12, .1, h + .12), Vector((0, .04, 0)), M_BLACKW, parent=r, r=.05)
    return r
def vol_mat(name, col="#FFFFFF", dens=.08, noise_scale=1.5, emit=0.0, ecol=None):
    """体積（煙・湯気・雲）: ノイズでむら。球や箱にはる"""
    if name in _PM: return _PM[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = hexc(col)
    if emit: v.inputs["Emission Strength"].default_value = emit; v.inputs["Emission Color"].default_value = hexc(ecol or col)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = noise_scale; nz.inputs["Detail"].default_value = 5
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"; nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(nz.outputs["Fac"], mu.inputs[0]); nt.links.new(gr.outputs["Fac"], mu.inputs[1])
    cr = nt.nodes.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value = .12; cr.inputs["From Max"].default_value = .5; cr.inputs["To Max"].default_value = dens; nt.links.new(mu.outputs[0], cr.inputs["Value"])
    nt.links.new(cr.outputs["Result"], v.inputs["Density"]); nt.links.new(v.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    _PM[name] = m; return m
def plume(name, town, p, h, r, m, drift=Vector((1, 0, 0)), n=9, rise=.0):
    """煙突の煙・湯気: 上へいくほど大きく・風で流れる。rise＝1秒に上がる量（ANIMS で少しずつ流す）"""
    P = []
    for k in range(n):
        u = k / max(1, n - 1); q = p + Vector((0, 0, u * h)) + drift * (u ** 1.6) * h
        o = fsphere(f"{name}{k}", r * (.6 + 1.8 * u), q, m, (1.2, 1, .9)); P.append((o, q.copy()))
    if rise:
        def f(t):
            for i, (o, q) in enumerate(P): o.location = q + drift * (t * rise * .5) + Vector((0, 0, t * rise)); o.rotation_euler = (0, 0, t * .2 + i)
        ANIMS.append((town, f))
def G(name, tex, scale=.5, tint=None, col="#888888", rough=1.0, wet=0.0):
    """地面の質感: Poly Haven の写真があればそれ、無ければむらのある色"""
    return pbr(name, tex, scale, rough, wet=wet, tint=tint) if ph_ok() else pmat(name, col, .9, .25, 10, .3)
def sakura(name, p, h=6.0, w=5.0, m=None):
    """桜: 黒っぽい曲がった幹と枝＋小さな花のかたまりをたくさん（大きな玉にすると、ピンクの塊に見えた。2026-12-20）"""
    m = m or pmat("sakura", "#F6C6D4", .7, .2, 8, .4, dark="#E8A2B8"); m2 = pmat("sakura2", "#FBE0E8", .7, .15, 10, .5, dark="#F0B8C8")
    TK = pmat("sk_trunk", "#3A2E2A", .9, .3, 8, .5)
    top = p + Vector((TR.uniform(-.4, .4), TR.uniform(-.4, .4), h * .45)); flimb(name + "t", p, top, .1 + h * .018, TK)
    ends = []
    for j in range(6):
        a = j * 1.05 + TR.uniform(-.3, .3); e = top + Vector((math.cos(a) * w * .42, math.sin(a) * w * .42, h * TR.uniform(.15, .4))); flimb(f"{name}b{j}", top, e, .05 + h * .008, TK); ends.append(e)
    for j in range(34):
        c = TR.choice(ends + [top + Vector((0, 0, h * .35))]); q = c + Vector((TR.uniform(-1, 1) * w * .22, TR.uniform(-1, 1) * w * .22, TR.uniform(-.3, .6) * w * .2))
        fsphere(f"{name}f{j}", TR.uniform(.09, .16) * w, q, m if j % 3 else m2, (1, 1, .75))
def nobori_row(name, a, b, n, col): flags(name, a, b, n, [col])
def fireworks(town, O, specs, size=135.0, period=3.4, light_k=2.5e7, tail=True):
    """花火（墨田区と同じ作り）: specs＝[((x, y, z), 色, 開く秒, "kiku"|"botan"|"phoenix")]。開いてから広がって消える・開く前に光の尾が昇る"""
    FW = []
    for j, (c, col, t0, kind) in enumerate(specs):
        root = bpy.data.objects.new(f"{town}_fw{j}", None); add(root); root.location = O + Vector(c)
        m = pmat(f"fw{col}", col, .5, 0, emit=0.0001, ecol=col)
        for q in range(110):
            a = TR.uniform(0, 6.28); b = math.acos(TR.uniform(-1, 1)); v = Vector((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)))
            if kind == "phoenix": v = Vector((v.x * 2.4, v.y * .5, v.z * .55))      # 横に長い（フェニックス）
            if kind != "botan": flimb(f"{town}_fw{j}_{q}", v * .45 + Vector((0, 0, -.05)), v, .01, m, root)
            fsphere(f"{town}_fws{j}_{q}", .022 if kind != "botan" else .03, v, m, parent=root)
        L = light(f"{town}_fwL{j}", O + Vector(c), 0, col, 20); FW.append((root, m, t0, L, root.location.copy()))
    def f(t):
        for root, m, t0, L, c in FW:
            u = ((t - t0) % period) / period; s = size * (1 - (1 - u) ** 3); root.scale = (s, s, s)
            k = (max(0, 1 - u) ** 1.6) * max(0, min(1, (u - .02) * 7)) if u > .02 else 0
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 60 * k; L.data.energy = light_k * k * max(0, min(1, (u - .12) * 5))
    ANIMS.append((town, f))
    if tail:
        RISE = []
        for j, (root, m, t0, L, c) in enumerate(FW):
            tl = bpy.data.objects.new(f"{town}_rise{j}", None); add(tl)
            for q in range(6): fsphere(f"{town}_rise{j}_{q}", 1.1 - q * .15, Vector((0, 0, -q * 6.0)), glow("rise", "#FFD9A0", 30 - q * 4), parent=tl)
            RISE.append((tl, c, t0))
        def g(t):
            for tl, c, t0 in RISE:
                u = ((t - t0) % period) / period; w = (u - (1 - .5 / period)) / (.5 / period); vis = 0 <= w <= 1; tl.hide_render = not vis
                if vis: tl.location = c + Vector((0, 0, -c.z * .9 * (1 - w) ** 1.5))
        ANIMS.append((town, g))
def daibutsu(name, B, k=1.0, BR=None, halo=False):
    """大仏（座像）: 台座の蓮・組んだ脚・衣・手・頭（螺髪・長い耳たぶ）。k＝大きさ（1で約11m）"""
    BR = BR or pmat("db_bronze", "#4F7A6C", .55, .35, 2.5, .5, metal=.35, dark="#2F4A40")
    def V(x, y, z): return B + Vector((x * k, y * k, z * k))
    for j in range(16):
        a = math.radians(180 + j * 11.25 - 84); fsphere(f"{name}lo{j}", .9 * k, V(math.cos(a) * 6, math.sin(a) * 4, 1.9), BR, (1, .4, .5)).rotation_euler = (0, 0, a)
    bbox(name + "dai", (14 * k, 10 * k, 1.6 * k), V(0, 0, .8), M_STONE, r=.02)
    fsphere(name + "legs", 5.6 * k, V(0, 0, 2.9), BR, (1, .62, .32))
    for sx in (-1, 1): fsphere(f"{name}knee{sx}", 1.5 * k, V(sx * 4, -1.8, 2.8), BR, (1.3, 1, .7))
    fsphere(name + "body", 3.6 * k, V(0, .6, 6.2), BR, (1, .78, 1.05)); fsphere(name + "kesa", 3.75 * k, V(.3, .45, 6.4), BR, (1.02, .8, 1.0))
    for sx in (-1, 1): fsphere(f"{name}sh{sx}", 1.7 * k, V(sx * 2.9, .4, 7.6), BR, (1, 1, .9)); flimb(f"{name}arm{sx}", V(sx * 3.3, 0, 7.4), V(sx * 2.2, -2.3, 4.2), .9 * k, BR)
    fsphere(name + "hands", 1.5 * k, V(0, -2.6, 4.3), BR, (1.4, .8, .55)); flimb(name + "neck", V(0, .5, 9.0), V(0, .3, 9.8), 1.1 * k, BR)
    H = V(0, -.25, 11.3); fsphere(name + "head", 1.9 * k, H, BR, (1, .95, 1.12))
    for sx in (-1, 1): fsphere(f"{name}ear{sx}", .5 * k, H + Vector((sx * 1.85 * k, .2 * k, -.6 * k)), BR, (.4, .5, 1.6))
    fsphere(name + "nose", .28 * k, H + Vector((0, -1.85 * k, -.1 * k)), BR, (.8, .8, 1.2))
    for sx in (-1, 1): bbox(f"{name}eye{sx}", (.55 * k, .06 * k, .07 * k), H + Vector((sx * .62 * k, -1.72 * k, .35 * k)), pmat("km_dk", "#24382F", .6), (0, 0, sx * .12), r=.3)
    for ring in range(6):
        zr = .5 + ring * .26; rr = 1.9 * math.sqrt(max(0, 1 - (zr / 2.15) ** 2)) + .05; n = max(6, int(rr * 9))
        for q in range(n):
            a = 2 * math.pi * q / n + ring * .2
            if math.sin(a) < -.55 and ring < 2: continue
            fsphere(f"{name}rh{ring}_{q}", .17 * k, H + Vector((math.cos(a) * rr * k, math.sin(a) * rr * k, zr * k)), BR)
    fsphere(name + "ushn", 1.0 * k, H + Vector((0, .2 * k, 2.05 * k)), BR, (1, 1, .8))
    if halo:      # 光背（頭のうしろの輪。高岡大仏）
        for q in range(40):
            a0 = 2 * math.pi * q / 40; a1 = 2 * math.pi * (q + 1) / 40
            flimb(f"{name}halo{q}", H + Vector((math.cos(a0) * 3.4 * k, 1.2 * k, math.sin(a0) * 3.4 * k)), H + Vector((math.cos(a1) * 3.4 * k, 1.2 * k, math.sin(a1) * 3.4 * k)), .22 * k, BR)
            if q % 4 == 0: flimb(f"{name}hs{q}", H + Vector((0, 1.2 * k, 0)), H + Vector((math.cos(a0) * 3.4 * k, 1.2 * k, math.sin(a0) * 3.4 * k)), .08 * k, BR)

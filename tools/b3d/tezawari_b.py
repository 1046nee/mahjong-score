# -*- coding: utf-8 -*-
"""「手ざわりの麻雀」の2回目の形（2026-12-26 ユーザーの参考写真から。docs/video-ideas.md「26」）
 case＝シャカシャカのスマホケース（すけたケースの背面のうすいすき間で、アクリルの牌が動く）／keyc＝クリッカー（すけた、台形のキー）／keyw＝クリッカー（白と背面の黄色の、牌の色のキー）／popup＝飛び出す絵本（ページを開くと、折り目から起きる）
  bpyvenv/bin/python tools/b3d/tezawari_b.py --shots case,keyc@.5,popup@.8 --tag --size 1080x1350 --samples 96 --out <フォルダ> --art <牌の正面の絵。tezawari3d.py --shomen> --case <tezawari_case_sim.py の npz>
スマホ・ケース・絵柄は、自分たちの形（実在の製品のロゴ・キャラクターは出さない）"""
from tezawari3d import *
KEYS = ("#FF4FA0", "#FF8A2B", "#5CF23C", "#3FB8FF")      # 押した時に、下が光る色
# ---- 1 スマホケース ----
def nami_(W, H, r, d, a=.075, n=7):
    """ふちの、内がわと外がわの輪かく（同じ数の点）。外がわは d だけ外で、横の辺がゆるく波うつ"""
    P, I = kaku(W, H, r, 12), []
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): k = max(1, int(math.hypot(x1 - x0, y1 - y0) / .05)); I += [(x0 + (x1 - x0) * j / k, y0 + (y1 - y0) * j / k) for j in range(k)]
    O = []; m = len(I)
    for i, (x, y) in enumerate(I):
        a0, a1 = I[i - 1], I[(i + 1) % m]; tx, ty = a1[0] - a0[0], a1[1] - a0[1]; l = math.hypot(tx, ty); nx, ny = ty / l, -tx / l; w = a * math.sin(TAU * n * (y / H)) * smooth((H / 2 - r - abs(y)) / .4) * abs(nx); O.append((x + nx * (d + w), y + ny * (d + w)))
    return I, O
def wa_(Po, Pi, y0, y1, m, bev=.05):
    """輪（外 Po・内 Pi。同じ数の点）を、奥行き y0〜y1 の厚みに。x・z の絵"""
    n = len(Po); me = bpy.data.meshes.new("wa"); V = [(x, y, z) for L in (Po, Pi) for y in (y0, y1) for x, z in L]; F = [f for i in range(n) for j in [(i + 1) % n] for f in ((i, j, n + j, n + i), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j), (i, 2 * n + i, 2 * n + j, j), (n + i, n + j, 3 * n + j, 3 * n + i))]; me.from_pydata(V, [], F); me.materials.append(m); [setattr(f, "use_smooth", True) for f in me.polygons]; o = add(bpy.data.objects.new("wa", me)); b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 4; b.limit_method = "ANGLE"; o.visible_shadow = False; return o
def tatami(P, y, m, d): o = nuki(P, 0, m, d); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, y, 0); return o      # x・z の面に立てる（厚みは手前 -y へ）
CHIPC = ("#D8433B", "#177083", "#2F62C0", "#2B3038")      # 赤・緑・青・黒
def akuriru(k, a, b, t, z=0.0):
    """アクリルの板1枚: すけた板の裏に絵。x・y の面・表は +z"""
    e = add(bpy.data.objects.new("aku_" + k, None)); g = jyushi("akuG", "#F8FDFF", 1.16, .01)
    if k.startswith("chip"):      # カジノのチップの形: 色の丸・ふちの白いしま6つ・白い輪・真ん中は色（字は入れない）
        c = CHIPC[int(k[4:])]; ma = lambda r: [(r * math.cos(q), r * math.sin(q)) for q in np.linspace(0, TAU, 40, endpoint=False)]; sr = mat("chipW", "#FFFFFF", .4); nuki(ma(a), -t / 2, g, t, e); nuki(ma(a * .97), -t / 2 + .004, mat("chip" + c, c, .4), .004, e)
        for j in range(6): L = [(r * math.cos(q), r * math.sin(q)) for r, Q in ((a * .97, (-.20, -.07, .07, .20)), (a * .74, (.20, .07, -.07, -.20))) for q in (j * TAU / 6 + v for v in Q)]; nuki(L, -t / 2 + .009, sr, .003, e)
        nuki(ma(a * .58), -t / 2 + .009, sr, .003, e); nuki(ma(a * .49), -t / 2 + .0125, mat("chip" + c, c, .4), .003, e)
    elif k.startswith("bo"): c = {"10000": "#E5483B", "5000": "#F2C230", "1000": "#3E8DE0", "500": "#46A35B", "100": "#F7F2E4"}[k[2:]]; P = kaku(2 * a, 2 * b, b * .8, 5); nuki(P, -t / 2, g, t, e); nuki([(x * .97, y * .86) for x, y in P], -t / 2 + .004, mat("tn" + k[2:], c, .4), .004, e); [nuki([(x + .022 * math.cos(q), .022 * math.sin(q)) for q in np.linspace(0, TAU, 14, endpoint=False)], -t / 2 + .009, mat("tnp" + str(k == "bo100"), "#1B2226" if k == "bo100" else "#FFFFFF", .4), .003, e) for x in ((-.09, 0, .09) if k == "bo10000" else (0,))]
    else:
        w, h = 2 * a, 2 * b; nuki(kaku(w, h, .11, 7), -t / 2, g, t, e); u = nuki(kaku(w * .90, h * .92, .085, 7), -t / 2 + .004, mat("shiroA", "#FFFFFF", .5), .004, e); e_ita(os.path.join(ART, k + ".png"), w * .80, h * .84, (0, 0, -t / 2 + .0095), par=e)
    for o in e.children: o.visible_shadow = o.active_material.name not in ("akuG", "akuH")
    return e
def s_case(u=1.0):
    """すけたスマホケースを、ふる → 背面のうすいすき間で、アクリルの牌が、いっせいに舞って、すべり落ちる（物理の計算）"""
    PP, QQ, Z = butsuri(arg("--case", "")); W, D, H = (float(v) for v in Z["box"]); CX, CZ, CW, CH = (float(v) for v in Z["cam"]); AT = float(Z["at"]); q = u * (len(PP) - 1); P, Q = koma_(PP, QQ, q); i = min(len(PP) - 2, int(q)); w = q - i; hx_, hz_ = (float(Z[k][i] * (1 - w) + Z[k][i + 1] * w) for k in ("hx", "hz"))
    sora("#BFE6E6", "#2B8C92", .42, False); box((0, 3.6, 0), (40, .1, 40), mat("kabeC", "#1E8A90", .85), bev=0); c = add(bpy.data.objects.new("case", None)); a_ = set(sc.objects)
    al, gl = mat("alumi", "#E9C7D2", .28, metal=.75), mat("senaka", "#F6C9D6", .25, metal=.10, coat=1.0); g = jyushi("caseC", "#FCFEFF", 1.30, .012); gp = jyushi("caseP", "#FFFFFF", 1.06, .01)
    B = kaku(W + .22, H + .22, .46, 12); tatami(B, .52, al, .36); tatami(kaku(W + .14, H + .14, .43, 12), .155, gl, .03)      # スマホの体と、背面のガラス
    I_, O_ = nami_(W + .24, H + .24, .47, .27); wa_(O_, I_, -.22, .50, g, .09)      # 波うったふちの、厚いすけたケース
    f = tatami(kaku(W + .30, H + .30, .47, 12), -D / 2 - .012, gp, .035); f.visible_shadow = False
    Pc = kaku(CW, CH, .42, 12); Qc = kaku(CW - .16, CH - .16, .36, 12); k = wa_([(x + CX, y + CZ) for x, y in Pc], [(x + CX, y + CZ) for x, y in Qc], -.30, .12, g, .05); o = tatami([(x + CX, y + CZ) for x, y in Qc], .12, gl, .17)      # カメラのまわりの出っぱり
    ku, le = mat("lensF", "#AEBCCB", .2, metal=.9), mat("lensK", "#0A0E14", .05, coat=1.0)
    for x, z, r in ((-.27, .34, .40), (.27, -.38, .33)): [cy_(CX + x, z + CZ, r, y0, y1, m_) for r, y0, y1, m_ in ((r, -.17, .02, ku), (r * .84, -.18, .0, le))]; tama((CX + x - .08, -.182, z + CZ + .09), .035, mat("lensH", "#5B7FB8", .1, .3), (1, .1, 1))
    cy_(CX + .42, CZ + .50, .10, -.07, .0, mat("flash", "#FFF6DC", .3, .4)); cy_(CX - .42, CZ - .52, .055, -.07, .0, le)
    for j, (kd, s_, p, r) in enumerate(zip(Z["kind"], Z["size"], P, Q)):
        e = akuriru(str(kd), float(s_[0]), float(s_[2]), AT); e.location = [float(v) for v in p]; e.rotation_mode = "QUATERNION"; e.rotation_quaternion = r @ Quaternion((1, 0, 0), math.pi / 2); e.name = f"aku{j}"
    [setattr(o, "parent", c) for o in list(sc.objects) if o not in a_ and o.parent is None and o.type != "LIGHT"]; c.location = (hx_, 0, hz_); c.rotation_euler = (.02, .10 * hx_ / .42 + .05, -.30 + .16 * u)
    aka((-3.6, -5.0, 5.0), (0, 0, 0), 420, "#FFFFFF", 1.2, 4.2); aka((4.4, -3.6, 1.0), (0, 0, 0), 85, "#FFE6F2", 1.0, 5.0); aka((0, -6.0, -3.0), (0, 0, 0), 90, "#E6F2FF", 3); aka((0, 1.5, 6.5), (0, 0, 0), 160, "#FFFFFF", 3); cam((lerp(-.9, .5, u), -13.2, .5), (0, 0, .0), 66, 11)
def cy_(x, z, r, y0, y1, m): o = cyl((x, (y0 + y1) / 2, z), r, y1 - y0, m, 48); o.rotation_euler = (math.pi / 2, 0, 0); return o
# ---- 2 クリッカー（キーボードのキーの形） ----
def suitai(w0, w1, h, r0, r1, z0, m, par, hekomi=.05, t=None):
    """台形のキー（下 w0・上 w1 の正方形。角は丸い。上は、指に合わせて少しへこむ）。t＝壁の厚さ（中が空の、すけたキー）"""
    def sou(a, b, d0=0.0):
        L = []; S_ = np.linspace(0, 1, 9)
        for s in S_: k = s ** 1.15; L.append([(x, y, z0 + h * s - d0 * s) for x, y in kaku(lerp(a, b, k), lerp(a, b, k), lerp(r0, r1, k), 8)])
        for q in (.93, .80, .6, .35): L.append([(x * q, y * q, z0 + h - d0 + .012 - hekomi * (1 - q ** 2)) for x, y in kaku(b, b, r1, 8)])
        return L
    L = sou(w0, w1); n = len(L[0]); V = [p for l in L for p in l]; F = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(L) - 1) for i in range(n)] + [tuple((len(L) - 1) * n + i for i in range(n))]
    if t:
        L2 = sou(w0 - 2 * t, w1 - 2 * t, t * 1.3); b0 = len(V); V += [p for l in L2 for p in l]; F += [(b0 + a * n + i, b0 + (a + 1) * n + i, b0 + (a + 1) * n + (i + 1) % n, b0 + a * n + (i + 1) % n) for a in range(len(L2) - 1) for i in range(n)] + [tuple(b0 + (len(L2) - 1) * n + i for i in range(n))[::-1]] + [(i, b0 + i, b0 + (i + 1) % n, (i + 1) % n) for i in range(n)]
    else: F.append(tuple(range(n))[::-1])
    me = bpy.data.meshes.new("key"); me.from_pydata(V, [], F); me.materials.append(m); [setattr(f, "use_smooth", len(f.vertices) == 4) for f in me.polygons]; o = add(bpy.data.objects.new("key", me)); o.parent = par; return o
def key4(u, codes, suke):
    """4つならんだクリッカー。押すと、カチッと沈んで、下の台だけが光る（はなすと消える）"""
    sora("#9FC3CC", "#DDEBEE", .55, False); box((0, 0, -.06), (40, 40, .1), mat("tukueKe", "#5F8790", .55, coat=.15), bev=0); G = add(bpy.data.objects.new("G", None)); a_ = set(sc.objects); P_ = 1.24; g = jyushi("daiG", "#FBFEFF", 1.16, .01); hg, sh, ao, gin = mat("haga4", "#D2DADF", .2, metal=.95), mat("swS", "#EFF1EE", .45), mat("swA", "#1F8FE8", .35, coat=.4), mat("ring4", "#E3E8EA", .16, metal=.98)
    T_ = (.10, .27, .44, .61)
    for i, (c, x) in enumerate(zip(codes, [(k - 1.5) * P_ for k in range(4)])):
        q = 0.0
        for t in (T_[i], .80): d = u - t; q = max(q, smooth((d + .030) / .030) if d < 0 else 1.0 if d < .070 else 1 - smooth((d - .070) / .045))
        hi = smooth((q - .62) / .25); C = KEYS[i]
        O, I = kaku(P_ - .03, P_ - .03, .13, 8), kaku(P_ - .20, P_ - .20, .08, 8); n = len(O); me = bpy.data.meshes.new("dai"); V = [(a + x, b, z) for L in (O, I) for z in (0, .92) for a, b in L]; F = [f for k in range(n) for j in [(k + 1) % n] for f in ((k, j, n + j, n + k), (2 * n + k, 3 * n + k, 3 * n + j, 2 * n + j), (n + k, n + j, 3 * n + j, 3 * n + k), (k, 2 * n + k, 2 * n + j, j))]; me.from_pydata(V, [], F); me.materials.append(g); o = add(bpy.data.objects.new("dai", me)); b_ = o.modifiers.new("b", "BEVEL"); b_.width = .035; b_.segments = 3; b_.limit_method = "ANGLE"; o.visible_shadow = False; box((x, 0, .045), (P_ - .2, P_ - .2, .05), g, bev=.01).visible_shadow = False      # すけた台
        cyl((x, 0, .15), .36, .10, hg, 48, .02); led = mat(f"led4{i}{int(hi * 30)}", C if hi > .02 else "#E9EEF0", .35, .02 + 9 * hi); fuchi((x, 0, .23), .38, led, .040, 60); [box((x + sx * .43, sy * .43, .11), (.13, .13, .06), led, bev=.02) for sx in (-1, 1) for sy in (-1, 1)]      # 電池と、光る輪
        box((x, 0, .56), (.74, .74, .52), sh, bev=.05); box((x, 0, .84), (.62, .62, .12), sh, bev=.04); [box((x + s * .375, 0, .62), (.03, .30, .16), mat("swM", "#B9C0C2", .4), bev=.01) for s in (-1, 1)]; [box((x, -.372, .50), (w_, .01, .05), mat("swM", "#B9C0C2", .4), bev=.004) for w_ in (.42,)]
        dz = -.17 * q; box((x, 0, 1.01 + dz), (.40, .40, .26), ao, bev=.04); [box((x, 0, 1.22 + dz), s_, ao, bev=.012) for s_ in ((.24, .075, .22), (.075, .24, .22))]
        e = add(bpy.data.objects.new("keyE", None)); e.location = (x, 0, .95 + dz); h = .74
        if suke: m = jyushi("keyG", "#FCFEFF", 1.20, .008); o = suitai(1.16, .84, h, .13, .17, 0, m, e, .05, .055); o.visible_shadow = False; path = os.path.join(ART, c + "_ji.png"); ji_iro(c, .54, .72, e, h - .026, KEYS[i], .5 + 5 * hi)
        else:
            suitai(1.16, 1.02, h * .42, .13, .15, 0, mat("keyKi", "#E3A02A", .32, coat=.8), e, 0.0); suitai(1.018, .84, h * .58, .15, .17, h * .42, mat("keyShi", "#FBF8F0", .28, coat=.9), e, .05)      # 下＝背面の黄色・上＝白
            if c != "z5": me = bpy.data.meshes.new("ji"); w_, h_ = .56, .74; z_ = h - .026; o = ji_ita(c, w_, h_, e, z_, 0)
        if c == "z5": [setattr(bou((sx * .20, sy * .27, h - .018), (sx2 * .20, sy2 * .27, h - .018), .012, mat("hakuB", "#3E7FD0", .4)), "parent", e) for sx, sy, sx2, sy2 in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
        if hi > .02: [setattr(L_, v_, False) for L_ in (point((x, 0, .34), 95 * hi, C, .20), point((x, -.75, .30), 26 * hi, C, .12), point((x, .75, .30), 26 * hi, C, .12)) for v_ in ("visible_camera",)]
    box((2 * P_ + .10, 0, .60), (.34, .22, .20), g, bev=.05).visible_shadow = False; x0 = 2 * P_ + .20; fuchi((x0, 0, .60), .15, gin, .032, 40, (math.pi / 2, 0, 0))      # 右はしの、つり輪 → 鎖 → 留め具
    ku = [(x0 + .20 + .135 * k, -.10 * k - .02 * k * k * .35, max(.07, .50 - .16 * k)) for k in range(9)]; [fuchi(p, .092, gin, .024, 26, (math.pi / 2 if k % 2 else .35, .2, .5)) for k, p in enumerate(ku)]; xe, ye, _ = ku[-1]; n = 40; sen([(xe + .42 + .50 * math.cos(t) * (1 + .10 * math.cos(t)), ye - .42 + .34 * math.sin(t), .07) for t in np.linspace(math.pi * .80, math.pi * 2.62, n)], .050, gin); bou((xe + .10, ye - .24, .07), (xe + .70, ye - .20, .07), .034, gin); tama((xe + .04, ye - .22, .08), .075, gin)
    [setattr(o, "parent", G) for o in list(sc.objects) if o not in a_ and o.parent is None]; G.rotation_euler = (0, 0, .30); G.location = (-.30, .25, 0)
    aka((-4.0, 2.6, 5.6), (0, 0, .5), 330, "#FFFFFF", 2.6, 1.0); aka((4.6, .8, 4.0), (0, 0, .5), 130, "#DCEEFF", 1.0, 3.0); aka((0, -5.5, 3.6), (0, 0, .5), 110, "#FFF1DE", 3.0); cam((lerp(-1.5, -.3, u), -8.6, 5.6), (-.12, -.04, .50), 64, 9)
def ji_iro(c, w, h, par, z, col, em):
    """すけたキーの字（1色で、少し光る）"""
    n = f"jc_{c}{col}{int(em * 10)}"; m = bpy.data.materials.get(n)
    if not m:
        m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"].inputs; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.join(ART, c + "_ji.png"), check_existing=True); t.links.new(i.outputs["Alpha"], b["Alpha"]); b["Base Color"].default_value = hx(col); b["Emission Color"].default_value = hx(col); b["Emission Strength"].default_value = em; b["Roughness"].default_value = .4
    o = e_ita(os.path.join(ART, c + "_ji.png"), w, h, (0, 0, z), par=par); o.data.materials[0] = m; o.visible_shadow = False; return o
def s_keyc(u=.12): key4(u, ("z1", "z2", "z3", "z4"), True)
def s_keyw(u=.12): key4(u, ("s1", "z5", "z6", "z7"), False)
# ---- 3 飛び出す絵本 ----
def hanbun(P, s):
    """輪かくを、真ん中の折り目（x＝0）で切って、s の側だけ"""
    o = []
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        a, b = x0 * s >= 0, x1 * s >= 0
        if a: o.append((x0, y0))
        if a != b: t = x0 / (x0 - x1); o.append((0.0, y0 + (y1 - y0) * t))
    return o
def kami(par, s, P, z, col, d=.02, emit=0, rough=.92):
    P = hanbun(P, s)
    if len(P) < 3 or max(abs(x) for x, _ in P) < 1e-4: return
    if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1])) < 0: P = P[::-1]
    return nuki(P, z, mat("pk" + col, col, rough, emit), d, par)
def kami_e(par, s, path, w, h, x, y, z):
    """絵の紙（折り目をまたぐ時は、半分に切る）"""
    x0, x1 = x - w / 2, x + w / 2; a, b = (max(x0, 0), x1) if s > 0 else (x0, min(x1, 0))
    if b - a < 1e-3: return
    me = bpy.data.meshes.new("pe"); me.from_pydata([(a, y - h / 2, z), (b, y - h / 2, z), (b, y + h / 2, z), (a, y + h / 2, z)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[k], "uv", q) for k, q in enumerate((((a - x0) / w, 0), ((b - x0) / w, 0), ((b - x0) / w, 1), ((a - x0) / w, 1)))]; me.materials.append(emat(path, .9)); o = add(bpy.data.objects.new("pe", me)); o.parent = par
maru_ = lambda x, y, r, n=40: [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, TAU, n, endpoint=False)]
BETA = math.radians(76)      # のりしろの向き（とじ目からの角度）。90度より小さいと、紙は手前へたおれて、本の中におさまる
def sou_(y0, th, draw):
    """1まいの飛び出す紙（Vの字の折り）。左右のページにのりづけした紙が、ページの角度 th（0＝開ききった・90度＝閉じた）に合わせて、とじ目の折り目から起きる。draw(親, 側, z) が、紙の上の絵"""
    sb, cb, st, ct = math.sin(BETA), math.cos(BETA), math.sin(th), math.cos(th); ga = math.pi / 2 + math.atan2(cb * 1.0, sb * st) - math.pi / 2 if st > 1e-6 else math.pi / 2
    ga = math.atan2(cb, sb * st) if st > 1e-6 else math.pi / 2; c = V3((0, -math.cos(ga), math.sin(ga)))      # 折り目の向き（のりしろと、いつも直角）
    for s in (-1, 1):
        X_ = V3((sb * ct, s * cb, s * sb * st)); n = X_.cross(c); e = add(bpy.data.objects.new("sou", None)); e.matrix_world = Matrix(((X_.x, c.x, n.x, 0), (X_.y, c.y, n.y, y0), (X_.z, c.z, n.z, .16 * ct + .02), (0, 0, 0, 1))); draw(e, s, .012)
def s_popup(u=1.0):
    """本を開く → ページの折り目から、月・山・牌の町・ことりが、奥から手前まで、いっしょに起き上がる"""
    q = smooth(cl((u - .06) / .62)); th = math.radians(84) * (1 - q) - math.radians(1.6) * math.sin(math.pi * cl((u - .66) / .16)) * (1 - cl((u - .66) / .16)) * -1; th = max(0.0, th); ct, st = math.cos(th), math.sin(th)
    sora("#101E33", "#27406A", .40, False); box((0, 0, -.16), (40, 40, .2), mat("tukueP", "#6A4228", .5, coat=.2), bev=0)
    for s in (-1, 1):      # 表紙と、ページのたば
        e = add(bpy.data.objects.new("pg", None)); e.rotation_euler = (0, -s * th, 0); box((s * 1.56, 0, -.02), (3.12, 4.3, .06), mat("hyoshiP", "#177083", .5, coat=.3), bev=.02, par=e); N = 20; X_ = [s * 3.0 * i / N for i in range(N + 1)]; Z_ = [.16 - .10 * math.exp(-abs(x) / .14) + .02 * math.sin(math.pi * abs(x) / 3.0) for x in X_]; me = bpy.data.meshes.new("pgm"); V = [(x, y, z) for x, z in zip(X_, Z_) for y in (-2.05, 2.05)] + [(x, y, .01) for x in X_ for y in (-2.05, 2.05)]; n = 2 * (N + 1)
        me.from_pydata(V, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N)] + [(2 * i, 2 * i + 2, n + 2 * i + 2, n + 2 * i) for i in range(N)] + [(2 * i + 1, 2 * i + 3, n + 2 * i + 3, n + 2 * i + 1) for i in range(N)] + [(2 * N, 2 * N + 1, n + 2 * N + 1, n + 2 * N)]); me.materials.append(mat("page", "#FBF3E0", .95)); [setattr(f, "use_smooth", k < N) for k, f in enumerate(me.polygons)]; o = add(bpy.data.objects.new("pgm", me)); o.parent = e
        for tx, y in ((("まーじゃんむらの", -1.42), ("よるの こと。", -1.76)) if s < 0 else (("ことりは、なかまを", -1.42), ("さがして いました。", -1.76))): moji(tx, (s * 1.62, y, .188), .25, "#3A2A20", font=FU, par=e, ext=.002)
    cyl((0, 0, -.01), .09, 4.3, mat("hyoshiP", "#177083", .5, coat=.3), 24).rotation_euler = (math.pi / 2, 0, 0)
    def sora_(e, s, z):
        kami(e, s, [(-2.5, 0), (2.5, 0)] + [(2.5 * math.cos(t), .95 + 1.75 * math.sin(t)) for t in np.linspace(0, math.pi, 50)], 0, "#2B4F7C"); kami(e, s, maru_(1.05, 1.92, .36), .022, "#FFE9A8", .02, .7); [kami(e, s, [(x + a * r, y + b * r) for a, b in hoshi_(1)], .022, "#FFD35A", .012, .6) for x, y, r in ((-1.75, 1.45, .11), (-1.05, 2.15, .14), (-.35, 1.75, .08), (.35, 2.35, .11), (1.85, 1.35, .09), (-2.1, .95, .07))]
        [kami(e, s, maru_(x, y, r, 30), .022 + .001 * j, "#DCEBF2", .018) for j, (x, y, r) in enumerate(((-1.60, 1.80, .15), (-1.38, 1.88, .21), (-1.14, 1.82, .17)))]
    ym = lambda w, h, n, sd: yama_p(w, h, n, sd)
    def machi(e, s, z):
        for c, x, k, yn in (("m1", -1.72, .92, "#E5684F"), ("p5r", -.95, 1.12, "#E9A53C"), ("s5r", .95, 1.12, "#4C8FCB"), ("z1", 1.72, .92, "#E5684F")):
            kami(e, s, [(x - .31 * k, 0), (x + .31 * k, 0), (x + .31 * k, .74 * k), (x - .31 * k, .74 * k)], 0, "#FFFDF4"); kami_e(e, s, os.path.join(ART, c + ".png"), .54 * k, .68 * k, x, .37 * k, .0225); kami(e, s, [(x - .43 * k, .72 * k), (x + .43 * k, .72 * k), (x, 1.12 * k)], .022, yn, .03)
        kami(e, s, [(-2.1, 0), (2.1, 0), (2.1, .10), (-2.1, .10)], .024, "#7DB56A")
    def take(e, s, z):
        for x, h, k in ((-1.95, 1.0, 0), (-1.70, .78, 1), (1.72, .82, 1), (1.98, 1.05, 0)): kami(e, s, [(x - .055, 0), (x + .055, 0), (x + .055, h), (x - .055, h)], 0, "#3F9C5C" if k else "#2E8B57"); [kami(e, s, [(x - .075, y), (x + .075, y), (x + .075, y + .035), (x - .075, y + .035)], .021, "#CFE8B8", .008) for y in np.arange(.22, h - .05, .25)]; kami(e, s, [(x, h - .08), (x + .22, h + .16), (x + .04, h + .04)], .01, "#7CC36A", .01); kami(e, s, [(x, h - .08), (x - .22, h + .12), (x - .04, h + .04)], .01, "#7CC36A", .01)
        kami(e, s, [(-2.25, 0), (2.25, 0), (2.25, .12), (0, .20), (-2.25, .12)], -.02, "#5FA58A")
    def kotori(e, s, z):      # 主役のことり（一索）
        kami(e, s, [(x * .58, .72 + y * .72) for x, y in maru_(0, 0, 1, 60)] + [], 0, "#FFFDF4"); kami_e(e, s, os.path.join(ART, "s1.png"), .84, 1.08, 0, .72, .0225); kami(e, s, [(-.62, 0), (.62, 0), (.40, .14), (-.40, .14)], .024, "#7DB56A")
    sou_(1.62, th, sora_); sou_(1.18, th, lambda e, s, z: kami(e, s, ym(4.7, 1.25, 2.4, 3), 0, "#3E7F74")); sou_(.80, th, lambda e, s, z: kami(e, s, ym(4.5, .82, 3.4, 8), 0, "#5FA58A")); sou_(.40, th, machi); sou_(-.08, th, take); sou_(-.62, th, kotori)
    aka((-3.8, -4.2, 5.6), (0, .2, .8), 430, "#FFDDAA", 1.8); aka((4.2, -3.4, 3.4), (0, 0, .9), 130, "#A9CCFF", 2.6); aka((0, 4.6, 4.8), (0, .6, 1.2), 170, "#FFE7C0", 2.2); point((0, -.3, 1.0 + .6 * q), 16 * q, "#FFE2A0", .3); cam((lerp(2.2, .35, smooth(u)), -9.6, lerp(4.6, 5.0, u)), (0, .05, lerp(1.25, .72, q)), 56, 7)
SH.clear(); SH.update(case=s_case, keyc=s_keyc, keyw=s_keyw, popup=s_popup)
if __name__ == "__main__": main(SH, {})

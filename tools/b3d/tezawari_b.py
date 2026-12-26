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
        w, h = 2 * a, 2 * b; nuki(kaku(w, h, .11, 7), -t / 2, g, t, e); nuki(kaku(w * .90, h * .92, .085, 7), -t / 2 + .004, mat("shiroA", "#FFFFFF", .5), .004, e) if k == "z5" else e_ita(os.path.join(ART, k + "_ji.png"), w * .88, h * .90, (0, 0, t / 2 - .008), par=e)      # 牌の白い地は出さない（すけたアクリルに、絵だけ）。「白」だけは、白くぬる（2026-12-26 ユーザーの指定）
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
def waku_e(c):
    """絵のある所の四角（0〜1。左・下・右・上）"""
    from PIL import Image
    im = Image.open(os.path.join(ART, c + "_ji.png")); b = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox(); return b[0] / im.width, 1 - b[3] / im.height, b[2] / im.width, 1 - b[1] / im.height, im.width / im.height
def e_kubomi(c, sun, par, h, col=None, em=0, hekomi=.05, haba=.42):
    """キーの上の、へこんだ面に沿って、絵をはる。絵のある所だけを切り出して、**1辺 sun の正方形の中に、たてよこの割合のまま**おさめる（へこみの下にもぐって、切れて見えないように）"""
    x0, y0, x1, y1, r_ = waku_e(c); w, h_ = (x1 - x0) * r_, y1 - y0; k = sun / max(w, h_); w, h_ = w * k, h_ * k; n = 14; me = bpy.data.meshes.new("kubomi"); V, U = [], []
    for j in range(n + 1):
        for i in range(n + 1): x, y = (i / n - .5) * w, (j / n - .5) * h_; q = max(.35, min(1, (abs(x) ** 5 + abs(y) ** 5) ** .2 / haba)); V.append((x, y, h + .012 - hekomi * (1 - q * q) + .010)); U.append((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n))
    me.from_pydata(V, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]); uv = me.uv_layers.new(); [setattr(uv.data[l.index], "uv", U[l.vertex_index]) for l in me.loops]; o = add(bpy.data.objects.new("kubomi", me)); o.parent = par; o.visible_shadow = False; p = os.path.join(ART, c + "_ji.png"); me.materials.append(emat(p, .35) if col is None else iro_m(c, col, em)); return o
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
        if suke: m = jyushi("keyG", "#FCFEFF", 1.20, .008); o = suitai(1.16, .84, h, .13, .17, 0, m, e, .05, .055); o.visible_shadow = False; e_kubomi(c, .62, e, h, KEYS[i], .5 + 5 * hi)
        else:
            suitai(1.16, 1.02, h * .42, .13, .15, 0, mat("keyKi", "#E3A02A", .32, coat=.8), e, 0.0); suitai(1.018, .84, h * .58, .15, .17, h * .42, mat("keyShi", "#FBF8F0", .28, coat=.9), e, .05)      # 下＝背面の黄色・上＝白
            if c != "z5": e_kubomi(c, .64, e, h)      # 「白」は、何も書かない（枠の線もいらない）
        if hi > .02: [setattr(L_, v_, False) for L_ in (point((x, 0, .34), 95 * hi, C, .20), point((x, -.75, .30), 26 * hi, C, .12), point((x, .75, .30), 26 * hi, C, .12)) for v_ in ("visible_camera",)]
    box((2 * P_ + .10, 0, .60), (.34, .22, .20), g, bev=.05).visible_shadow = False; x0 = 2 * P_ + .20; fuchi((x0, 0, .60), .15, gin, .032, 40, (math.pi / 2, 0, 0))      # 右はしの、つり輪 → 鎖 → 留め具
    ku = [(x0 + .20 + .135 * k, -.10 * k - .02 * k * k * .35, max(.07, .50 - .16 * k)) for k in range(9)]; [fuchi(p, .092, gin, .024, 26, (math.pi / 2 if k % 2 else .35, .2, .5)) for k, p in enumerate(ku)]; xe, ye, _ = ku[-1]; n = 40; sen([(xe + .42 + .50 * math.cos(t) * (1 + .10 * math.cos(t)), ye - .42 + .34 * math.sin(t), .07) for t in np.linspace(math.pi * .80, math.pi * 2.62, n)], .050, gin); bou((xe + .10, ye - .24, .07), (xe + .70, ye - .20, .07), .034, gin); tama((xe + .04, ye - .22, .08), .075, gin)
    [setattr(o, "parent", G) for o in list(sc.objects) if o not in a_ and o.parent is None]; G.rotation_euler = (0, 0, .30); G.location = (-.30, .25, 0)
    aka((-4.0, 2.6, 5.6), (0, 0, .5), 330, "#FFFFFF", 2.6, 1.0); aka((4.6, .8, 4.0), (0, 0, .5), 130, "#DCEEFF", 1.0, 3.0); aka((0, -5.5, 3.6), (0, 0, .5), 110, "#FFF1DE", 3.0); cam((lerp(-1.5, -.3, u), -7.9, 6.8), (-.12, -.04, .55), 64, 9)
def iro_m(c, col, em):
    """すけたキーの字の色（1色で、少し光る）"""
    n = f"jc_{c}{col}{int(em * 10)}"; m = bpy.data.materials.get(n)
    if not m:
        m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"].inputs; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.join(ART, c + "_ji.png"), check_existing=True); t.links.new(i.outputs["Alpha"], b["Alpha"]); b["Base Color"].default_value = hx(col); b["Emission Color"].default_value = hx(col); b["Emission Strength"].default_value = em; b["Roughness"].default_value = .4
    return m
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
def sou_(y0, th, draw, oya_=None):
    """1まいの飛び出す紙（Vの字の折り）。左右のページにのりづけした紙が、ページの角度 th（0＝開ききった・90度＝閉じた）に合わせて、とじ目の折り目から起きる。draw(親, 側, z) が、紙の上の絵"""
    sb, cb, st, ct = math.sin(BETA), math.cos(BETA), math.sin(th), math.cos(th); ga = math.pi / 2 + math.atan2(cb * 1.0, sb * st) - math.pi / 2 if st > 1e-6 else math.pi / 2
    ga = math.atan2(cb, sb * st) if st > 1e-6 else math.pi / 2; c = V3((0, -math.cos(ga), math.sin(ga)))      # 折り目の向き（のりしろと、いつも直角）
    for s in (-1, 1):
        X_ = V3((sb * ct, s * cb, s * sb * st)); n = X_.cross(c); e = add(bpy.data.objects.new("sou", None)); e.matrix_world = Matrix(((X_.x, c.x, n.x, 0), (X_.y, c.y, n.y, y0), (X_.z, c.z, n.z, .16 * ct + .02), (0, 0, 0, 1))); e.parent = oya_; draw(e, s, .012)
def nuki_e(c, ume=True):
    """**牌の絵だけを切りぬいた紙**（後ろの、牌の白い所は出さない。2026-12-26 ユーザーの指定）。ume＝絵の輪かくの内がわだけ、紙の色でうめる（鳥の体が、すけて見えなくならないように）。返すのは (絵の場所, 横÷縦)"""
    from PIL import Image, ImageDraw, ImageFilter
    f = os.path.join(OUT, f"_nuki_{c}{int(ume)}.png")
    if not os.path.exists(f):
        im = Image.open(os.path.join(ART, c + "_ji.png")).convert("RGBA"); a = im.getchannel("A"); a = a.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox()); im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()); g = 12; o = Image.new("RGBA", (im.width + 2 * g, im.height + 2 * g), (0, 0, 0, 0)); o.paste(im, (g, g)); a = o.getchannel("A")
        if ume: m = a.point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(7)); ImageDraw.floodfill(m, (0, 0), 128); m = m.point(lambda v: 0 if v == 128 else 255).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1)); b = Image.new("RGBA", o.size, (255, 252, 240, 255)); b.putalpha(m); b.alpha_composite(o); o = b
        kaku_e(o, f)
    w, h = Image.open(f).size; return f, w / h
def e_kami(e, s, c, h, x, y0, z=.0, ume=True):
    """切りぬいた絵の紙（下の端が y0・高さ h）。何枚か重ねて、厚紙に見せる"""
    f, r_ = nuki_e(c, ume); [kami_e(e, s, f, h * r_, h, x, y0 + h / 2, z + .008 * q) for q in range(3)]
def kusa(e, s, w=2.25, col="#7DB56A", z=.03): kami(e, s, [(-w, 0), (w, 0), (w, .10), (w * .5, .17), (0, .12), (-w * .5, .17), (-w, .10)], z, col)
def ten(e, s, r, y, col, c2=None):      # 後ろの、大きな半円（空・日の出）
    kami(e, s, [(-r, 0), (r, 0)] + [(r * math.cos(t), y + (r * .72) * math.sin(t)) for t in np.linspace(0, math.pi, 50)], 0, col); c2 and [kami(e, s, [(0, .35), (3 * math.cos(a - .07), .35 + 3 * math.sin(a - .07)), (3 * math.cos(a + .07), .35 + 3 * math.sin(a + .07))], .012, c2, .006) for a in ()]
def kumo_(e, s, x, y, k=1.0): [kami(e, s, maru_(x + dx * k, y + dy * k, r * k, 30), .022 + .001 * j, "#FFFFFF", .018) for j, (dx, dy, r) in enumerate(((-.24, 0, .15), (0, .08, .22), (.25, .01, .16)))]
def take_(e, s, L, col=("#2E8B57", "#3F9C5C")):
    for x, h, k in L: kami(e, s, [(x - .06, 0), (x + .06, 0), (x + .06, h), (x - .06, h)], 0, col[k]); [kami(e, s, [(x - .08, y), (x + .08, y), (x + .08, y + .035), (x - .08, y + .035)], .021, "#CFE8B8", .008) for y in np.arange(.22, h - .05, .25)]; [kami(e, s, [(x, h - .08), (x + d * .24, h + .15), (x + d * .04, h + .05)], .01, "#7CC36A", .01) for d in (-1, 1)]
oka = lambda e, s, w, h, n, sd, c: kami(e, s, yama_p(w, h, n, sd), 0, c)
def mi1(th, F):      # ① ことりが、大きく立つ
    sou_(1.55, th, lambda e, s, z: (ten(e, s, 2.55, .75, "#9ED7EA"), kumo_(e, s, -1.55, 1.75), kumo_(e, s, 1.6, 1.45, .8), kami(e, s, maru_(1.25, 2.02, .27), .022, "#FFC24A", .02, .3)), F); sou_(1.05, th, lambda e, s, z: oka(e, s, 4.7, 1.0, 2.4, 3, "#3E8F74"), F); sou_(.60, th, lambda e, s, z: (take_(e, s, ((-2.0, 1.25, 0), (-1.72, .95, 1), (1.74, 1.0, 1), (2.02, 1.3, 0))), kusa(e, s, 2.3, "#5FA58A")), F); sou_(-.25, th, lambda e, s, z: (e_kami(e, s, "s1", 2.75, 0, .06), kusa(e, s, 1.25)), F)
def mi2(th, F):      # ② 中が3つ
    sou_(1.55, th, lambda e, s, z: (ten(e, s, 2.5, .70, "#FFE3A6"), kami(e, s, maru_(0, 1.25, .95, 60), .022, "#FFC24A", .02)), F); sou_(1.0, th, lambda e, s, z: oka(e, s, 4.6, .8, 3.0, 5, "#E9A53C"), F); sou_(.50, th, lambda e, s, z: ([e_kami(e, s, "z7", 1.55, x, .10, 0, False) for x in (-1.32, 1.32)], kusa(e, s, 2.2, "#D98A3A")), F); sou_(-.35, th, lambda e, s, z: (e_kami(e, s, "z7", 2.05, 0, .08, 0, False), kusa(e, s, 1.1, "#C9742E")), F)
def mi3(th, F):      # ③ 筒子の1・2・3が、階段に
    dan = lambda e, s, x, h: kami(e, s, [(x - .62, 0), (x + .62, 0), (x + .62, h), (x - .62, h)], 0, "#3F6FA6")
    sou_(1.55, th, lambda e, s, z: (ten(e, s, 2.5, .80, "#CFE4F7"), kumo_(e, s, -1.4, 2.0), kumo_(e, s, .3, 2.25, .7)), F); sou_(1.0, th, lambda e, s, z: oka(e, s, 4.7, .9, 2.6, 8, "#7FA9D6"), F); sou_(.45, th, lambda e, s, z: (dan(e, s, 1.40, .85), e_kami(e, s, "p3", 1.35, 1.40, .86), dan(e, s, -1.40, .20), e_kami(e, s, "p1", 1.05, -1.40, .22), kusa(e, s, 2.2, "#5B86B8")), F); sou_(-.20, th, lambda e, s, z: (kami(e, s, [(-.62, 0), (.62, 0), (.62, .42), (-.62, .42)], 0, "#335F94"), e_kami(e, s, "p2", 1.45, 0, .43), kusa(e, s, 1.1, "#4A74A6", .035)), F)
def mi4(th, F):      # ④ ことり（竹の1）と、竹の2・3
    sou_(1.55, th, lambda e, s, z: (ten(e, s, 2.55, .75, "#CDEBC9"), kami(e, s, maru_(0, 2.0, .42), .022, "#FFC24A", .02, .3)), F); sou_(1.05, th, lambda e, s, z: (take_(e, s, [(x, 1.5 + .35 * math.sin(x * 5), i % 2) for i, x in enumerate(np.linspace(-2.2, 2.2, 7))], ("#7FBF8A", "#9ACFA0")), oka(e, s, 4.6, .5, 3.0, 4, "#3E8F74")), F); sou_(.45, th, lambda e, s, z: (e_kami(e, s, "s2", 1.75, -1.45, .10), e_kami(e, s, "s3", 1.75, 1.45, .10), kusa(e, s, 2.2, "#5FA58A")), F); sou_(-.35, th, lambda e, s, z: (e_kami(e, s, "s1", 2.25, 0, .06), kusa(e, s, 1.1)), F)
MI = ((mi1, ("まーじゃんむらに、", ""), ("ことりが", "いました。")), (mi2, ("おなじ かおが、3つ。", ""), ("おなじ", "なかま！")), (mi3, ("1、2、3と、", "つづくと、"), ("じゅんばん", "なかま！")), (mi4, ("ことりは、たけの 1。", ""), ("1、2、3！", "そろったよ。")))
POP_T, AKU, MEKU = 9.4, (.25, 1.55), ((2.45, 3.55), (4.60, 5.70), (6.75, 7.85))      # 長さ（秒）・本が開く時・ページをめくる時
def s_popup(u=1.0):
    """本が開く → 1つ目の絵が、折り目から起き上がる → **ページを3回めくる。そのたびに、前の絵がたたまれて、新しい絵が起き上がる**（たたむ角度と、起きる角度は、めくっている1まいのページにつながっている）"""
    sc.cycles.transparent_max_bounces = 64      # 切りぬいた紙が何枚も重なるので（足りないと、黒い板に見える）
    t = u * POP_T; ease_ = lambda x: x * x * (3 - 2 * x); th0 = math.radians(84) * (1 - ease_(cl((t - AKU[0]) / (AKU[1] - AKU[0])))); ph = [math.pi * ease_(cl((t - a) / (b - a))) for a, b in MEKU]; hira = 1 - th0 / math.radians(84)
    sora("#CFE3F0", "#5E8FA8", .50, False); box((0, 0, -.16), (40, 40, .2), mat("tukueP", "#8A5A38", .5, coat=.2), bev=0); pm = mat("page", "#FBF3E0", .95); hy = mat("hyoshiP", "#177083", .5, coat=.3)
    for s in (-1, 1): e = add(bpy.data.objects.new("pg", None)); e.rotation_euler = (0, -s * th0, 0); box((s * 1.56, 0, -.02), (3.12, 4.3, .06), hy, bev=.02, par=e); box((s * 1.51, 0, .085), (2.98, 4.1, .145), pm, bev=.01, par=e)      # 表紙と、ページのたば
    cyl((0, 0, -.01), .09, 4.3, hy, 24).rotation_euler = (math.pi / 2, 0, 0)
    def ji(par, s, L, z=.188): [moji(tx, (s * 1.62, (-1.42, -1.76)[q], z), .25, "#3A2A20", font=FU, par=par, ext=.002) for q, tx in enumerate(L) if tx]
    for k, (f, l, r) in enumerate(MI):      # 見開き k: 左のページの角度 a・右のページの角度 b（開いて平らな時が 0）
        a = th0 if k == 0 else math.pi - ph[k - 1]; b = th0 if k == 0 and ph[0] == 0 else ph[k] if k < 3 else 0.0
        if a + b > math.radians(176): continue      # 閉じている
        F = add(bpy.data.objects.new(f"mi{k}", None)); H = 0 if k == 0 and ph[0] == 0 else .168; F.location = (0, 0, H); F.rotation_euler = (0, (a - b) / 2, 0); _ = 0      # H＝めくる紙のとじ目の高さ（字と絵が、めくっている紙からはなれない）
        th = max(0.0, (a + b) / 2)
        q = 1 - .36 * smooth(cl((a + b - math.radians(70)) / math.radians(80))); P_ = add(bpy.data.objects.new(f"mip{k}", None)); P_.parent = F; P_.scale = (q, q, q); P_.location = (0, 0, .16 * (1 - q) if not H else -.16 * math.cos(th) * q - .008); a + b < math.radians(166) and f(th, P_)      # ほぼ閉じたら出さない（めくっている紙を、つきぬける）。 たたまれている間は、少し小さく（紙が、本の外へはみ出さない）
        for s, L in ((-1, l), (1, r)): g = add(bpy.data.objects.new(f"mij{k}{s}", None)); g.parent = F; g.rotation_euler = (0, -s * th, 0); ji(g, s, L, .188 - H)
        if k < 3 and 0 < ph[k] < math.pi: g = add(bpy.data.objects.new(f"meku{k}", None)); g.location = (0, 0, .168); g.rotation_euler = (0, -ph[k], 0); box((1.50, 0, 0), (2.96, 4.08, .014), pm, bev=0, par=g)      # めくっている1まい
    aka((-3.8, -4.2, 5.6), (0, .2, .8), 420, "#FFF0D8", 1.8); aka((4.2, -3.4, 3.4), (0, 0, .9), 170, "#DCEBFF", 2.6); aka((0, 4.6, 4.8), (0, .6, 1.2), 170, "#FFF3DC", 2.2); cam((lerp(1.6, -.6, smooth(u)), -9.9, 5.0), (0, .05, lerp(1.20, .86, hira)), 54, 7)
SH.clear(); SH.update(case=s_case, keyc=s_keyc, keyw=s_keyw, popup=s_popup)
if __name__ == "__main__": main(SH, {})

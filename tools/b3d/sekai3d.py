# -*- coding: utf-8 -*-
"""「世界の麻雀を、1周」の場面（台本＝daihon_an.py の sekai・調べたこと＝docs/video-ideas.md「9」）。部品は kagaku3d.py・tenbo3d.py・takumodel.py
  CZ_FONT=<Noto Sans JP の太字> bpyvenv/bin/python tools/b3d/sekai3d.py --shots op,hk@.7 --size 360x640 --samples 24 --out <フォルダ>
牌の大きさ: 日本を1として、たての長さ（docs の表）で決める。のばしたり、つぶしたりしない。四川・中国の公式は、決まった大きさが無いので、数字は出さない"""
from kagaku3d import *
import tenbo3d as TB, takumodel as TM
bo, chochin = TB.bo, TB.chochin
def ji(tx, p, size, *a, **k): return TB.ji(tx, p, size * 2.7, *a, **k)      # size＝字の高さくらい（この書体は、字が枠の3分の1なので）
SEC = dict(op=3.81, hk=2.861, hk2=2.192, tw=3.922, sc=3.458, vn=2.221, us=2.839, us2=1.857, cn=3.972, jp=2.281, jp2=2.249, tou=3.33, ochi=3.413)
MM = dict(jp=26, hk=37, tw=36, vn=36, us=30)      # たての長さ（mm）。docs/video-ideas.md「9」の表
OK_ = {k: v / 26 for k, v in MM.items()}; OK_.update(sc=1.30, cn=1.30)      # 四川・中国の公式は「大きめ」（数字は出さない）
SE = dict(jp=None, hk="#1F8F5A", tw="#2A6FB8", sc="#3FA7A0", vn="#C8452E", us="#7A3E9A", cn="#1D4F8F")      # 背の色（場所の見分け。架空）
C34 = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]
def te2(p, yaw=0.0, k=1.0, col=SODE[0], side=1, pitch=0.0, nagasa=1.6, agaru=.35):
    """下を向いた手（kagaku3d の te2 と同じ手で、袖だけ太い。細い棒に見えないように）"""
    e = add(bpy.data.objects.new("te2", None)); m = mat("hada", SKIN, .55, sss=.15); s = mat("sode" + col, col, .8); tama((0, 0, 0), .34, m, (1.0, .86, .40), e)
    for x in (-.21, -.07, .07, .21): q = (x * 1.14, -.45 + abs(x) * .25, -.07); bou((x, -.20, 0), q, .070, m, None, e); tama(q, .070, m, (1, 1, 1), e)
    bou((side * .27, .03, -.01), (side * .43, -.17, -.07), .072, m, None, e); tama((side * .43, -.17, -.07), .072, m, (1, 1, 1), e); a = V3((0, .24, .03)); bou(a, a + V3((0, nagasa, agaru)), .30, s, .46, e); tama(a, .305, s, (1, .35, 1), e); fuchi(a + V3((0, -.02, 0)), .29, s, .035, 40, (math.pi / 2, 0, 0)).parent = e
    e.location = p; e.scale = (k,) * 3; e.rotation_euler = (pitch, 0, yaw); return e
def T(t, a, d=.3): return smooth((t - a) / d)
def back(c, col):
    """背の色だけを変えた牌（表の絵と形は、そのまま）"""
    if not col: return c
    k = c + "se" + col
    if k not in X3._T: q = X3.tile_mesh(c).copy(); [q.materials.__setitem__(i, mat("se" + col, col, .32, coat=.4)) for i in range(len(q.materials)) if q.materials[i].name.startswith("back")]; X3._T[k] = q
    return k
def muji(col, emit=0.0): return nuri("z5", mat(f"muji{col}{emit}", col, .28, emit, coat=.5), f"muji{col}{emit}")      # 色つきの、無地の牌
def tatsu(c, x, y, k, z=0.0, yaw=0.0, lean=0.0, pitch=0.0, name=None):
    """立っている牌（底が z）。lean＝左右・pitch＝前後のかたむき（底のまん中が軸）"""
    M = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(lean, 3, "Y") @ Matrix.Rotation(pitch, 3, "X"); lo = min((M @ V3((sx * TW * k / 2, sy * TT * k / 2, 0))).z for sx in (-1, 1) for sy in (-1, 1)); o = tile(c, V3((x, y, z - lo)) + M @ V3((0, 0, TL * k / 2)), (0, 0, 0), k); o.rotation_euler = (M @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler()
    if name: o.name = name
    return o
def hop(t, t0, d, h): q = (t - t0) / d; return 4 * h * q * (1 - q) if 0 < q < 1 else 0.0
def pop(t, d=.18): return max(.001, TB.POP(t, d)) if t > 0 else 0
def moji(tx, p, size, t=9.0, col="#FFFFFF", emit=.6, rot=(math.pi / 2, 0, 0), name=None):
    """ぽんと出る字。t＝出てからの秒"""
    if t <= 0: return None
    o = ji(tx, p, size, col, emit, rot); o.scale = (pop(t),) * 3; o.name = name or "ji_" + tx; return o
def ita(tx, p, size, w, t, col="#FFE27A", emit=1.2, c="#142347", g=1.0, name="ita"):
    """板の上の字（うしろの物と、まぎれないように）"""
    if t <= 0 or g <= .01: return
    k = pop(t) * g; b = box(V3(p) + V3((0, .06, 0)), (w, .05, size * 1.55), mat("ita" + c, c, .5), bev=.05); b.scale = tuple(v * k for v in b.scale); b.name = name + "_b"; o = ji(tx, p, size, col, emit); o.scale = (k,) * 3; o.name = name + "_j"
def hahen(p, t, n=70, seed=1, R=1.5, r=.022, col="#E8DCC0", d=.8):
    """ドンと置いた時の、足もとのほこり"""
    rd = random.Random(seed); q = t / d; L = [(rd.uniform(0, TAU), rd.uniform(.35, 1), rd.uniform(.1, .5)) for _ in range(n)]
    if not 0 < q < 1: return
    e = 1 - (1 - q) ** 2; tsubu([(p[0] + math.cos(a) * (.35 + R * v * e), p[1] + math.sin(a) * (.25 + R * .8 * v * e), p[2] + .02 + h * 4 * q * (1 - q)) for a, v, h in L], r * min(1, (1 - q) * 2.5) + .0005, mat("hokori" + col, col, .9), ids=range(n))
def wa(p, t, R=2.0, d=.7, col="#FFF3D0", name="wa", tube=.02, rot=(0, 0, 0)):
    q = t / d
    if 0 < q < 1: fuchi(p, .3 + R * (1 - (1 - q) ** 2), mat("wa" + col, col, .5, 3), tube * TB.usui(q), 72, rot).name = name
def biru(x, y, w, d, h, seed, z0=-9.0, c="#1A2550"):
    """ビル（窓の明かりは、面に並べた四角）"""
    rd = random.Random(seed); box((x, y, z0 + h / 2), (w, d, h), mat("biru" + c, c, .7), bev=0); nx, nz = max(2, int(w / .32)), int(h / .42); V, F, I = [], [], []
    for ax in (0, 1, 2):
        L = w if ax == 0 else d; n = max(2, int(L / .32))
        for i in range(n):
            for j in range(nz):
                on, c_ = rd.random() < .55, rd.randrange(3)
                if not on: continue
                a, b = L * ((i + .22) / n - .5), L * ((i + .78) / n - .5); z, z2 = z0 + h * (j + .25) / nz, z0 + h * (j + .72) / nz; q = len(V); s = 1 if ax == 1 else -1
                V += [(x + u_, y - d / 2 - .01, v_) if ax == 0 else (x + s * (w / 2 + .01), y + u_, v_) for u_, v_ in ((a, z), (b, z), (b, z2), (a, z2))]; F.append((q, q + 1, q + 2, q + 3)); I.append(c_)
    me = bpy.data.meshes.new("mado"); me.from_pydata(V, [], F); [me.materials.append(mat("mado" + e, e, .5, 1.3)) for e in ("#FFD98A", "#FFB45C", "#9CD8FF")]; [setattr(p, "material_index", i) for p, i in zip(me.polygons, I)]; add(bpy.data.objects.new("mado", me))
def tsumu(n, k, R, seed, cs, gx=1.0):
    """ばらばらに積もった牌の置き場所: 先に置いた牌と重なれば、その上に乗る。[(牌, x, y, z, 向き)]"""
    rd = random.Random(seed); P = []; w, l, h = TW * k, TL * k, TT * k
    kado = lambda x, y, a: [(x + math.cos(a) * i * w / 2 - math.sin(a) * j * l / 2, y + math.sin(a) * i * w / 2 + math.cos(a) * j * l / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def kasanaru(A, B, a, b):
        for t in (a, a + math.pi / 2, b, b + math.pi / 2):
            c, s = math.cos(t), math.sin(t); p, q = [x * c + y * s for x, y in A], [x * c + y * s for x, y in B]
            if max(p) < min(q) + .004 or max(q) < min(p) + .004: return False
        return True
    for i in range(n):
        c, B = rd.choice(cs), None
        for _ in range(5):      # 5か所ためして、いちばん低い所へ（宙に浮いた積み方にしない）
            r, a, y_ = rd.random(), rd.uniform(0, TAU), rd.uniform(0, TAU); r = R * r ** .75; x, y = r * math.cos(a) * gx, r * math.sin(a); K_ = kado(x, y, y_); z = max([q[3] + h for q in P if kasanaru(K_, q[5], y_, q[4])] + [0.0]); v = z + .10 * r
            if B is None or v < B[0]: B = (v, c, x, y, z, y_, K_)
        P.append(B[1:])
    return [(c, x, y, z + h / 2, a) for c, x, y, z, a, _ in P]
def nageru(c, a, b, yaw, t, d, k, name, h=.7, mawari=1):
    """a から b へ、くるっと1回まわって落ちる牌。t＝投げてからの秒"""
    q = cl(t / d); p = V3(a).lerp(V3(b), q); p.z += 4 * h * q * (1 - q); o = tile(c, p, (0, 0, 0), k); o.rotation_euler = (Matrix.Rotation(yaw + 1.2 * (1 - q), 3, "Z") @ Matrix.Rotation(TAU * mawari * (1 - q), 3, "X")).to_euler(); o.name = name; return o
def ha(p, k, yaw, pitch, col="#3E9A4A", seed=0, name=None):
    """1まいの葉（先がとがる・まん中が折れる）"""
    V, F = [], []; n = 14
    for i in range(n + 1): s = i / n; w = .5 * math.sin(math.pi * min(1, s * .92 + .06)) ** .8 * .42; z = .34 * s - .52 * s * s; V += [(-w, s, z - w * .35), (0, s, z), (w, s, z - w * .35)]
    for i in range(n): a = 3 * i; F += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    me = bpy.data.meshes.new("ha"); me.from_pydata(V, [], F); me.materials.append(mat("ha" + col, col, .5, sss=.1)); me.shade_smooth(); o = add(bpy.data.objects.new("ha", me)); o.location = p; o.scale = (k,) * 3; o.rotation_euler = (pitch, 0, yaw); o.name = name or "ha"; return o
def isu_take(p, yaw=0.0, k=1.0, col="#D3A44E"):
    """竹のいす（丸い竹の足・ひじかけ・背もたれ）"""
    e = add(bpy.data.objects.new("isu", None)); m, d = mat("takei", col, .45, coat=.2), mat("takef", "#8C6424", .6)
    for x in (-.5, .5): bou((x, -.45, 0), (x, -.45, 1.05), .055, m, None, e); bou((x, .45, 0), (x, .52, 1.75), .055, m, None, e); bou((x, -.50, 1.05), (x, .52, 1.08), .05, m, None, e); bou((x, -.45, .32), (x, .46, .32), .035, m, None, e)
    [bou((-.52, y, .62), (.52, y, .62), .045, m, None, e) for y in np.linspace(-.46, .44, 11)]; [bou((-.52, .52, z), (.52, .52, z), .05, m, None, e) for z in (1.72, 1.15)]; [bou((x, .50, .66), (x, .52, 1.72), .036, m, None, e) for x in np.linspace(-.36, .36, 7)]
    [setattr(cyl((x, y, z), .064, .03, d, 16), "parent", e) for x in (-.5, .5) for y, z in ((-.45, .5), (-.45, .85))]; e.location = p; e.rotation_euler = (0, 0, yaw); e.scale = (k,) * 3; return e
def chawan(p, k=1.0, aku=0.0, u=0.0, yu=True):
    """ふた付きの茶わん（受け皿・わん・ふた）。aku＝ふたが開く割合"""
    e = add(bpy.data.objects.new("chawan", None)); w = mat("jiki", "#F6F7F2", .15, coat=.8); b = mat("ai", "#2C5FA8", .25, coat=.6); cyl((0, 0, .03), .20, .05, w, 48, .01, .40).parent = e; cyl((0, 0, .26), .15, .42, w, 48, .0, .36).parent = e; fuchi((0, 0, .47), .36, b, .012).parent = e; fuchi((0, 0, .22), .262, b, .018).parent = e; cyl((0, 0, .455), .33, .01, mat("ocha", "#B98A2E", .1, coat=.8), 48).parent = e
    f = add(bpy.data.objects.new("futa", None)); f.parent = e; tama((0, 0, .0), .345, w, (1, 1, .32), f); fuchi((0, 0, .055), .26, b, .010).parent = f; cyl((0, 0, .13), .07, .07, w, 32, .01, .10).parent = f; f.location = (.40 * aku, 0, .50 + .10 * aku); f.rotation_euler = (0, .95 * aku, 0); e.location = p; e.scale = (k,) * 3
    if yu and aku > .3: p = V3(p); yuge(p.x - .02, p.y, p.z + .5 * k, u, .8 * aku * k + .1, .03 * k, 1, "#FFFFFF")
    return e
def mono(p, yaw=0.0, k=1.0, L=5.2, name="mono"):
    """牌尺（長い物差し。明るい木・目もり）"""
    e = add(bpy.data.objects.new("mono", None)); w = mat("monoki", "#E9BE72", .4, coat=.4); d = mat("monod", "#6A3E16", .6); box((0, 0, 0), (L, .11, .17), w, bev=.02, par=e); [box((x, -.0565, .045), (.012, .004, .07 if i % 5 == 0 else .04), d, bev=0, par=e) for i, x in enumerate(np.linspace(-L / 2 + .1, L / 2 - .1, 51))]; [box((s * (L / 2 - .02), 0, 0), (.05, .116, .176), mat("monof", "#C0392B", .4, coat=.4), bev=.015, par=e) for s in (-1, 1)]; e.location = p; e.rotation_euler = (0, 0, yaw); e.scale = (k,) * 3; return nazuke(e, name)
def rakku(p, yaw=0.0, L=2.3, col="#C0392B", par=None):
    """牌をのせる台（アメリカ）: 前の低い段と、うしろへ傾いた背"""
    e = add(bpy.data.objects.new("rakku", None)); m = mat("rk" + col, col, .3, coat=.5); box((0, 0, .03), (L, .34, .06), m, bev=.015, par=e); box((0, -.14, .08), (L, .05, .09), m, bev=.015, par=e); box((0, .15, .18), (L, .05, .34), m, (-.28, 0, 0), .015, e); [box((s * L / 2, .02, .10), (.06, .38, .20), mat("rkg", "#E6B64A", .3, metal=.7), bev=.015, par=e) for s in (-1, 1)]; e.location = p; e.rotation_euler = (0, 0, yaw); e.parent = par; return e
# ---- 1 つかみ: 日本の牌のとなりに、香港の牌がドン ----
KUNI7 = (("香港", "hk", "p1", "#2F6FA8"), ("台湾", "tw", "m1", "#C8503A"), ("四川", "sc", "s1", "#3E9A5A"), ("ベトナム", "vn", "z6", "#D9A72E"), ("アメリカ", "us", "m5", "#5A6EB0"), ("中国", "cn", "z1", "#B4453A"), ("日本", "jp", "z7", "#177083"))
KAWARI = (("hk", "香港", 0.0), ("tw", "台湾", .50), ("vn", "ベトナム", 1.00), ("us", "アメリカ", 1.50))      # 始めの早がわり（日本の牌のとなり）
def ougi(a0, a1, R, h, m, name):
    """扇形の台（まん中が 0,0。上の面が z=0）"""
    n = 14; P = [(0, 0)] + [(R * math.cos(lerp(a0, a1, i / n)), R * math.sin(lerp(a0, a1, i / n))) for i in range(n + 1)]; k = len(P); me = bpy.data.meshes.new(name); me.from_pydata([(x, y, z) for z in (0, -h) for x, y in P], [], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]); me.materials.append(m); o = add(bpy.data.objects.new(name, me)); b = o.modifiers.new("b", "BEVEL"); b.width = .03; b.segments = 3; return o
def s_op(u=.4):
    """日本の牌のとなりで、もう1枚が 香港 → 台湾 → ベトナム → アメリカ と入れかわる → 卓が7つの扇形に分かれて、7か所の牌がならぶ"""
    t = u * SEC["op"]; K = 2.9; q = smooth((t - 1.95) / .55); room("#1B7F8C", "#0A3340", .7, "#1C7F78" if t < 1.95 else "#123F4C", 0, .5)
    if t < 2.12:
        i = sum(t >= a for *_, a in KAWARI) - 1; c, na, a = KAWARI[i]; b = t - a; H = K * OK_[c]; kie = 1 - smooth((t - 1.95) / .15); ki = max(.001, kie); z = .55 * math.exp(-13 * b) * (i > 0); h = 1 + .10 * math.exp(-8 * b) * math.sin(26 * b) * (i > 0); tatsu(back(("p1", "m1", "z6", "m5")[i], SE[c]), .56, 0, H * h * ki, z, -.18, name="kawari"); tatsu("z7", -.70, 0, K * ki, hop(b, .02, .32, .34) if i else hop(t, .06, .30, .22), .20, name="jp")
        i and wa((.56, 0, .02), b, 1.6, .45); hahen((.56, -.1, 0), b, 60, i + 1, 1.2, .024) if i else None; [moji(tx, (x, -.70, .17), .36 if len(tx) < 3 else .26, tt_, "#FFFFFF", .8, (.60, 0, 0)) for tx, x, tt_ in (("日本", -.70, t + .3), (na, .56, b + .12))] if kie > .5 else None
    if t > 1.98:
        s = t - 1.98; hi = smooth((s - .30) / .5)
        for j, (na, c, p, col) in enumerate(KUNI7):
            a0 = math.pi / 2 + TAU * (j - .5) / 7; a1 = a0 + TAU / 7; am = (a0 + a1) / 2; g = smooth(s / .30); d = .10 + .26 * hi; e = add(bpy.data.objects.new(f"ou{j}", None)); e.location = (math.cos(am) * d, math.sin(am) * d + .3, .30 + .05 * math.sin(t * 3 + j)); e.scale = (max(.001, g),) * 3; o = ougi(a0 + .02, a1 - .02, 1.62, .30, mat("ou" + col, col, .55, coat=.2), f"ouM{j}"); o.parent = e
            v = pop(s - .42 - .075 * j); k = 1.42 * OK_.get(c, 1.0); x, y = math.cos(am) * 1.02, math.sin(am) * 1.02; m_ = tatsu(back(p, SE[c]) if c in SE else p, x, y, k * v, 0, 0, name=f"ouh{j}"); m_.parent = e if hasattr(m_, "parent") else None; w = moji(na, (x, y - .30, .10), .20, s - .50 - .075 * j, "#FFFFFF", .8, (.75, 0, 0)); w is not None and hasattr(w, "parent") and setattr(w, "parent", e)
    lights(1.25); cam((lerp(-.7, .1, smooth(t / 3.5)), lerp(-6.6, -5.7, q), lerp(1.7, 5.6, q)), (-.04, lerp(0, .12, q), lerp(.62, .42, q)), lerp(80, 74, q), 6)
KIRI["op"] = tuple(a / SEC["op"] for *_, a in KAWARI[1:]) + (1.98 / SEC["op"],)
# ---- 2 香港: 高いビルの間の部屋で、背くらべ ----
def s_hk(u=.75):
    sora("#0B1038", "#3A2A6E", .9, False); t = u * SEC["hk"]; K = 2.7; H = K * OK_["hk"]; mm = TL * K / 26
    for i, (x, y, w, h) in enumerate(((-4.4, 4, 2.0, 15), (-2.3, 7.5, 1.8, 18), (-.2, 10, 2.0, 15), (2.0, 7.5, 1.9, 20), (4.3, 4.5, 2.0, 14.5), (-5.0, -3.4, 2.4, 14), (5.0, -3.0, 2.4, 13.4), (-4.9, -8, 2.2, 12.6), (4.9, -8.4, 2.2, 12.2), (-6.6, 10, 2, 20), (6.6, 10, 2, 18))): biru(x, y, w, 1.8, h, i + 3, c=("#1A2550", "#2B1E4E", "#17324E")[i % 3])
    box((0, .2, -.10), (4.6, 2.5, .20), mat("tukue_hk", "#8E3B2B", .55, coat=.2), bev=.05); box((0, 1.5, -.55), (5.2, .2, 1.1), mat("kabe_hk", "#4A2C4E", .8), bev=.02); [box((x, 1.5, 2.0), (.12, .14, 4.6), mat("waku_hk", "#D9A24A", .4, metal=.5), bev=.02) for x in (-2.5, 2.5)]; box((0, .4, -4.4), (5.0, 2.4, 8.2), mat("kabe_hk", "#4A2C4E", .8), bev=.02)
    w = mat("jougi", "#F6EBCB", .5); d = mat("jougi2", "#3A2A20", .6); box((0, .42, 47 * mm / 2), (2.7, .06, 47 * mm), w, bev=.02)      # うしろに立てた、大きな物差し（1目もり＝1mm）
    [box((s * 1.24, .385, i * mm), (.20 if i % 10 == 0 else .13 if i % 5 == 0 else .07, .008, .012), d, bev=0) for i in range(1, 47) for s in (-1, 1)]
    for s, n, t0, c, x in ((-1, 26, .72, "#FFC23C", -.62), (1, 37, .98, "#33C878", .50)):
        g = T(t, t0, .25)
        if g > .01: h = n * mm + .012; X0 = s * 1.30; box((X0 - s * .75 * g * .9, .37, h), (1.35 * g, .02, .030), mat("sen_" + c, c, .4, 3), bev=0).name = f"line{n}"; moji(f"{n}mm", (x, .34, h + .15), .20, t - t0 - .1, "#2A1A14", 0)
    tatsu("z6", -.62, 0, K, 0, .0, 0, name="jp"); tatsu(back("z6", SE["hk"]), .46, 0, H, hop(t, 1.62, .34, .12), name="hk")
    ita("約1.4倍", (0, .30, 1.90), .38, 1.75, t - 1.55, emit=1.5)
    rd = random.Random(5); k = glass("kumo", "#E8ECFF", .0, .9); k.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .22
    for i in range(16): x, y, z, r = rd.uniform(-3, 3), rd.uniform(-15, -9), rd.uniform(3, 8), rd.uniform(.5, 1.1); t < .75 and setattr(tama((x + (1 if x > 0 else -1) * 1.4 * T(t, 0, .7), y, z), r, k, (1.6, 1, .6)), "name", f"kumo{i}")
    light((-3, -4, 5), (0, 0, .8), 420, "#FFD0A0", 2); light((3.5, -4, 3), (0, 0, .8), 240, "#FF8AC0", 2); light((0, -1, 4), (0, 0, .5), 90, "#FFF1DC", 1.4); q = 1 - (1 - cl(t / .85)) ** 3; r = T(t, .85, 2); cam((lerp(1.6, .2 - .35 * r, q), lerp(-17, -6.2 + .5 * r, q), lerp(9.5, 1.9, q)), (0, 0, lerp(1.6, .92, q)), lerp(40, 70, q), 3.5 if q > .9 else None)
# ---- 3 まん中へ、ぽいっ ----
_P = {}
def s_hk2(u=.55):
    room("#7A2330", "#240A16", .7, "#5A1A28", -1.0, .7); t = u * SEC["hk2"]; k = .92; box((0, 0, -.12), (5.2, 5.2, .24), mat("mat_hk", "#1C6E58", .95), bev=.08); g = mat("fuchi_hk", "#7C3A20", .4, coat=.4); [box((sx * 2.55 if ax else 0, 0 if ax else sx * 2.55, .02), ((.24, 5.3, .2) if ax else (5.3, .24, .2)), g, bev=.05) for sx in (-1, 1) for ax in (0, 1)]
    if "hk2" not in _P: _P["hk2"] = tsumu(48, k, 1.0, 7, C34)
    L = _P["hk2"]; n0 = 15; se = SE["hk"]; rd = random.Random(9); HK = 5
    for i, (c, x, y, z, a) in enumerate(L):
        s = rd.randrange(4); j = rd.uniform(-.3, .3)
        if i < n0: o = tile(back(c, se), (x, y, z), (0, 0, a), k); o.name = f"h{i}"; continue
        t0 = -.25 + (i - n0) * .062 + .0 * j; A = V3((math.cos(s * math.pi / 2) * 2.6 + j, math.sin(s * math.pi / 2) * 2.6 + j, .7))
        if t > t0: nageru(back(c, se), A, (x, y, z), a, t - t0, .40, k, f"h{i}", .55)
    # 手前の大きな手が、中を「ぽいっ」（声と同時）
    t1 = .98; w = T(t, .55, .3); s_ = T(t, t1 - .10, .14) * (1 - T(t, t1 + .25, .4)); p = V3((.55, -1.95 + .55 * s_ - .2 * w, .62 + .25 * w - .15 * s_)); te2(p - V3((-.25, .75, 0)) * T(t, t1 + .22, .35), math.pi - .12, 1.0, SODE[0], -1, -.35 + .65 * s_, 5, 1.2); zt = max(q[3] for q in L if math.hypot(q[1], q[2] + .15) < .35) + TT * k; a = p + V3((-.05, .52, .0))
    if t < t1: o = tile(back("z7", se), a, (0, 0, 0), k * 1.0); o.name = "chun"
    else: nageru(back("z7", se), (.50, -.88, .74), (0, -.15, zt), .25, t - t1, .50, k, "chun", .85)
    wa((0, -.15, zt), t - t1 - .5, 1.0, .5)
    for s, (yw, ph) in enumerate(((0, .1), (-math.pi / 2, .5), (math.pi / 2, .8))): q = .5 + .5 * math.sin(t * 9 + ph * 7); P = ((-.3, 2.05 - .25 * q, .45), (2.02 - .22 * q, .3, .45), (-2.02 + .22 * q, .1, .45))[s]; te2(P, yw, .82, SODE[s + 1], 1, -.2 + .4 * q, 5, 1.2)
    light((-4.5, -2.5, 6), (0, 0, 0), 900, "#FFD9A0", 2.4); light((4.8, -1, 4), (0, 0, 0), 420, "#FFB0C0", 2.2); cam((lerp(.6, -.2, u), -4.7, 5.0), (0, -.08, .15), lerp(54, 62, u), 9)
# ---- 4 台湾: 16枚を、長い物差しで ----
def yatai(x, y, c, seed=0, z=-1.2):
    """夜市の屋台（しまの屋根・台・電球）"""
    w = mat("yane_w", "#FFF3DC", .8); r = mat("yane" + c, c, .8); [box((x + (i - 3.5) * .30, y - .35, z + 2.35), (.30, 1.3, .05), (w, r)[i % 2], (.42, 0, 0), 0) for i in range(8)]; box((x, y, z + .55), (2.2, .9, 1.1), mat("dai" + c, c, .7), bev=.03); [bou((x + s * 1.1, y - .3, z), (x + s * 1.1, y - .3, z + 2.3), .03, mat("hasira", "#4A342A", .6)) for s in (-1, 1)]; [tama((x + (i - 2) * .45, y - .75, z + 1.95), .075, mat("denkyu", "#FFD890", .5, 14)) for i in range(5)]
    rd = random.Random(seed); [tama((x + rd.uniform(-.9, .9), y - .3, z + 1.2 + rd.uniform(0, .1)), .13, mat("kudamono" + str(j % 3), ("#F2A52A", "#7CC04A", "#E0503A")[j % 3], .4)) for j in range(16)]
def s_tw(u=.8):
    room("#3E2A78", "#1A1450", .9, "#1D1840", -1.2, .8); t = u * SEC["tw"]; k = OK_["tw"] * .92; w, h, d = TW * k, TL * k, TT * k; se = SE["tw"]; rd = random.Random(12); wd = mat("tuk_tw", "#7B4526", .5, coat=.25); box((0, .15, -.12), (6.2, 3.4, .24), wd, bev=.08); box((0, .15, .004), (5.7, 2.9, .02), mat("nuno_tw", "#245A9A", .95), bev=.005)
    [yatai(x, y, c, i) for i, (x, y, c) in enumerate(((-1.0, 5.0, "#D8402E"), (1.7, 5.4, "#2E9A7A"), (4.4, 5.0, "#E08A1E"), (7.0, 5.6, "#C23A6A")))]; [chochin((x, y, z + .03 * math.sin(t * 3 + i)), r, .05 * math.sin(t * 2.5 + i)) for i, (x, y, z, r) in enumerate(((-1.5, 3.2, 1.75, .26), (-.1, 3.4, 2.05, .30), (1.5, 3.6, 1.95, .28), (3.2, 3.8, 2.15, .30), (4.9, 4.0, 2.0, .28)))]
    D = 2.62; r = lerp(-.95, -.35, T(t, 1.70, .55)) if t < D - .22 else lerp(-.35, -.0, cl((t - D + .22) / .22) ** 2); r = r - .55 * T(t, 3.30, .35); c16 = ("m1", "m2", "m3", "m6", "m7", "m8", "p2", "p3", "p4", "s5", "s6", "s7", "z6", "z6", "z7", "z7"); y0 = -.42; q = T(t, 1.70, .5)
    for i, c in enumerate(c16):      # 4枚ずつ、配られる。物差しに押された牌だけが、奥へ動いてそろう
        dy, yw, fl = rd.uniform(-.30, -.04), rd.uniform(-.20, .20), rd.uniform(0, .02); t0 = .02 + .36 * (i // 4) + fl; e = cl((t - t0) / .22); R = 0 if t >= D else min(1, max(0, -min(r, 0) / .20)); y = max(dy, r) if t < D else 0.0; gi = 1 if t < D - .22 else R
        if e > 0: tatsu(back(c, se), (i - 7.5) * w * lerp(1.0, 1.055, gi), y0 + y + d / 2, k, 1.8 * (1 - e * e) + hop(t, D, .16, .05), yw * gi, name=f"te{i}")
    for i in range(18):      # うしろの山も、同時にそろう
        for j in (0, 1): dy, yw = rd.uniform(-.10, .10), rd.uniform(-.10, .10); g = 1 - T(t, D - .15, .15); tile(back("z5", se), ((i - 8.5) * w * 1.01, .75 + dy * g, .015 + d * (j + .5)), (math.pi, 0, yw * g), k).name = f"yama{i}_{j}"
    n = min(16, 4 * sum(t > .14 + .36 * i for i in range(4)))
    if n: yy = -.46; moji(f"{n}枚", (-.2, 1.35, 1.02), .60, t - (.14 + .36 * (n // 4 - 1)), "#FFE27A", 1.5, (math.pi / 2 - .10, 0, yy), f"ji_n{n}")
    mx = lerp(3.8, 0, q); mono((mx, y0 + r - .06, .11), 0, 1, 5.2); [te2((mx + 2.42 if sx > 0 else -2.42 - 3.0 * (1 - T(t, 1.92, .36)), y0 + r - .26, .26), math.pi + sx * .75, .72, "#2E8A8A", sx * -1, -.10, 6, 1.2) for sx in (-1, 1)]
    [tama(((i - 7.5) * w, y0, h + .02), .05 * math.sin(math.pi * cl((t - D - .05 - i * .022) / .30)) + .0004, mat("kira", "#FFFFFF", .5, 12), (1, .3, 1)).__setattr__("name", f"kira{i}") for i in range(16) if 0 < t - D - .05 - i * .022 < .30]
    light((-4, -4, 5.5), (0, 0, 0), 620, "#FFD9A8", 2.2); light((4, -3, 4), (0, 0, 0), 260, "#C8B0FF", 2.2); point((0, 2.6, 1.8), 120, "#FF8A4A", .4); a = lerp(0, 1, smooth(u)); cam((lerp(-3.5, -2.5, a), -5.4, lerp(3.2, 2.9, a)), (-.06, -.05, .30), 41, 6)
# ---- 5 四川: 字牌がない・1人アガっても続く ----
def take(x, y, h=6.5, r=.10, seed=0, sway=0.0):
    m, d = mat("takeG", "#5E9E3E", .45, coat=.2), mat("takeGd", "#3F7428", .6); rd = random.Random(seed); bou((x, y, -1.4), (x + sway, y, h), r, m); [setattr(cyl((x + sway * (z + 1.4) / (h + 1.4), y, z), r * 1.12, .04, d, 20), "name", "fusi") for z in np.arange(-1, h, .75)]
    for i in range(9): z, a, l, p = rd.uniform(1.2, h), rd.uniform(0, TAU), rd.uniform(.7, 1.2), rd.uniform(-.5, .1); ha((x + sway * z / h, y, z), l, a, p, ("#6DB04A", "#4E9438", "#86C25A")[i % 3])
def s_sc(u=.6):
    room("#A9CFA0", "#5E9E86", 1.0, "#8FAF7C", -1.35, .9); t = u * SEC["sc"]; se = SE["sc"]; k = .62; w, h, d = TW * k, TL * k, TT * k; [take(x, y, 6.5, .09 + .02 * (i % 3), i, .10 * math.sin(t * 1.6 + i)) for i, (x, y) in enumerate(((-2.9, 4.2), (-2.2, 5.4), (-1.2, 6.2), (-.1, 5.6), (.9, 6.4), (2.0, 5.2), (2.9, 4.4), (3.6, 5.8), (-3.8, 5.6)))]
    box((0, 0, -.09), (3.5, 3.5, .18), mat("tuk_sc", "#8A5A2E", .5, coat=.2), bev=.05); box((0, 0, .004), (3.2, 3.2, .02), mat("nuno_sc", "#2E8A70", .95), bev=.005); [box((sx * 1.55, sy * 1.55, -.75), (.16, .16, 1.2), mat("tuk_sc", "#8A5A2E", .5), bev=.03) for sx in (-1, 1) for sy in (-1, 1)]
    W0 = 1.45; ag = T(t, W0, .28); se_ = T(t, W0 + .45, .55); isu_take((0, 2.45 + 1.0 * se_, -1.35), .55 * se_, 1.25); isu_take((2.55, .1, -1.35), -math.pi / 2, 1.2); isu_take((-2.55, -.1, -1.35), math.pi / 2, 1.2)
    TE_ = ("m2", "m3", "m4", "m6", "m7", "m8", "s3", "s4", "s5", "s7", "s8", "s9", "s6", "s6")
    for s in range(4):      # 4人の手牌。奥の1人がアガって、牌を倒す → 残りの3人は、続ける
        a = s * math.pi / 2; R = Matrix.Rotation(a, 3, "Z"); n = 14 if s == 2 else 13
        for i in range(n):
            p = R @ V3(((i - (n - 1) / 2) * w * 1.02, -1.34, 0)); th = ag * (math.pi / 2) if s == 2 else 0; o = tatsu(back(TE_[i] if s == 2 else C34[(i * 5 + s * 7) % 27], se), p.x, p.y, k, .015, a + math.pi, name=f"t{s}_{i}")
            if s == 2: M = Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(math.pi, 3, "Z"); q = M @ (Matrix.Rotation(-th, 3, "X") @ V3((0, 0, h / 2))); pv = p + (R @ V3((0, .5 * h * ag, 0))); o.location = pv + V3((0, 0, .015 + d * .5 * math.sin(th))) + q; o.rotation_euler = (M @ Matrix.Rotation(-th + math.pi / 2, 3, "X")).to_euler()
            else: o.rotation_euler = (R @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler()
    # 字牌の7枚が、風にさらわれて、いなくなる
    for i in range(7):
        t0 = .52 + .07 * i; q = cl((t - t0) / .62); e = q * q; K = 1.45
        if q < 1: o = tatsu(back(f"z{i + 1}", se), (i - 3) * TW * K * 1.06 - 3.6 * e, -.25 + .5 * e, K, .02 + 2.4 * e, name=f"ji{i}"); o.rotation_euler = (Matrix.Rotation(-2.5 * e, 3, "Y") @ Matrix.Rotation(1.8 * e, 3, "Z") @ o.rotation_euler.to_matrix()).to_euler()
    rd = random.Random(3)
    for i in range(26): x, y, z, v, a, b = rd.uniform(-1, 5), rd.uniform(-1.2, 1.6), rd.uniform(.3, 2.6), rd.uniform(3.2, 4.6), rd.uniform(0, 6), rd.uniform(2, 6); ha((x + 1.6 - v * t, y, z + .12 * math.sin(3 * t + a)), .22, a + b * t, a, ("#6DB04A", "#A8D06A")[i % 2], name=f"kaze{i}")
    # 残りの3人が、まん中へ捨てつづける
    if "sc" not in _P: _P["sc"] = tsumu(30, k, .72, 21, C34[:27])
    for i, (c, x, y, z, a) in enumerate(_P["sc"]):
        s = (0, 1, 3)[i % 3]; t0 = 1.95 + (i - 12) * .11 if i >= 12 else 1.0 + i * .02; A = Matrix.Rotation(s * math.pi / 2, 3, "Z") @ V3((0, -1.1, .3))
        if t > t0: nageru(back(c, se), A, (x, y, z + .015), a, t - t0, .30, k, f"s{i}", .35)
    for s, x, y, yw in ((0, 1.15, -1.55, math.pi + .75), (1, 1.62, .35, -math.pi / 2), (3, -1.62, -.3, math.pi / 2)):
        q = T(t, 1.25, .5); v = Matrix.Rotation(yw, 3, "Z") @ V3((0, 1, 0)); te2(V3((x, y, .42)) + v * (lerp(4.5, .50, q) + .22 * q * math.sin(t * 10 + s * 2)), yw, .62, SODE[s], 1, .1, 5, 1.0)
    ca = V3((1.18, 2.15, .02)); box((1.5, 2.55, -.12), (1.1, .9, .10), mat("tuk_sc2", "#A8743A", .5), bev=.03); bou((1.5, 2.55, -1.35), (1.5, 2.55, -.12), .07, mat("tuk_sc", "#8A5A2E", .5)); chawan((1.5, 2.45, -.07), .95, T(t, W0 + .75, .35), u)
    ita("アガリ", (0, 1.62, .62), .28, 1.15, t - W0 - .15, emit=1.5, c="#8A1F1F"); light((-4, -3, 7), (0, 0, 0), 950, "#FFF0C8", 2.2); light((4, -4, 4), (0, 0, 0), 320, "#D8FFE0", 2.4); a = T(t, 1.15, .7); cam((lerp(-.6, .55, u), lerp(-5.6, -5.7, a), lerp(2.5, 4.7, a)), (0, lerp(0, .38, a), lerp(.55, .10, a)), lerp(58, 60, a), 8)
# ---- 6 ベトナム: 山から、色のちがう8枚 ----
def s_vn(u=.8):
    room("#6FBF86", "#1E6E5E", .9, "#C98A5A", -.0, .85); t = u * SEC["vn"]; se = SE["vn"]; k = .80; w, h, d = TW * k, TL * k, TT * k; rd = random.Random(31)
    for i in range(46): x, y, z, l, a, p, c = rd.uniform(-3.8, 3.8), rd.uniform(2.6, 5), rd.uniform(-.2, 4.6), rd.uniform(1.3, 2.4), rd.uniform(-.9, .9), rd.uniform(-.3, .9), rd.randrange(3); ha((x, y, z), l, math.pi + a, p + .05 * math.sin(t * 3 + i), ("#2F8A48", "#4FAE54", "#1F6E48")[c])
    [(cyl((x, y, .26), .24, .52, mat("hachi", "#B8542E", .7), 40, .03, .36), [ha((x, y, .5), .9, a_ + x, .5 + .06 * math.sin(t * 4 + a_), "#58B060") for a_ in np.linspace(0, TAU, 8, endpoint=False)]) for x, y in ((-1.75, 1.5), (1.75, 1.6))]
    box((0, .0, .06), (3.3, 1.9, .12), mat("dai_vn", "#8A3E22", .5, coat=.3), bev=.04); n = 0
    for r_ in range(4):      # 160枚の山: 4列 × 20枚 × 2段
        for i in range(10):
            for j in range(4): tile(back("z5", se), ((i - 4.5) * w * 1.01, -.62 + r_ * h * 1.10 + .10, .12 + d * (j + .5)), (math.pi, 0, 0), k)
    for i in range(8):      # 色つきの、無地の8枚（2色）
        t0 = .55 + .115 * i; q = 1 - (1 - cl((t - t0) / .55)) ** 3; c = ("#FFA800", "#E0143C")[i // 4]; a = lerp(-.98, .98, i / 7)
        if q > 0: fan = V3((1.18 * math.sin(a), -.55, 1.05 + 1.25 * math.cos(a) + .04 * math.sin(t * 6 + i * .8))); p0 = V3(((i - 3.5) * .30, -.1, .60)); p = p0.lerp(fan, q); p.y -= .5 * math.sin(math.pi * q); M = Matrix.Rotation(a * q, 3, "Y") @ Matrix.Rotation(TAU * (1 - q) + .25 * math.sin(t * 5 + i), 3, "Z") @ Matrix.Rotation(math.pi / 2, 3, "X"); o = tile(muji(c), p, (0, 0, 0), lerp(k, 1.75, q)); o.rotation_euler = M.to_euler(); o.name = f"jk{i}"
    n = sum(t > .72 + .115 * i for i in range(8)); n and moji(f"{n}枚", (0, -.62, 1.36), .56, t - .72 - .115 * (n - 1) if n < 8 else t - .72 - .115 * 7, "#FFFFFF", 1.2, name=f"ji_n{n}"); moji("ジョーカー", (0, -.80, .98), .27, t - .75, "#FFE27A", 1.2)
    point((0, -1.0, 1.9), 40 * cl((t - .6) * 2), "#FFD070", .3); light((-3, -4, 6), (0, 0, .8), 720, "#FFF4CC", 1.6); light((4, -4, 3), (0, 0, .8), 260, "#C8FFE0", 2.2); cam((lerp(.9, -.4, u), -6.6, lerp(3.4, 2.5, u)), (0, 0, lerp(.80, 1.30, T(t, .4, .7))), 68, 5)
# ---- 7 アメリカ: 3枚ずつ、右へ・向かいへ・左へ ----
IRO4 = ("#E0483A", "#F0B428", "#2F9E6E", "#3C7FD0")
def s_us(u=.6):
    room("#F3DDB8", "#CFE4EA", 1.0, "#C99A6A", -1.2, .85); t = u * SEC["us"]; se = "#F2D9A8"; k = OK_["us"] * .62; w, h, d = TW * k, TL * k, TT * k; box((0, 0, -.10), (4.3, 4.3, .20), mat("tuk_us", "#B9783E", .5, coat=.3), bev=.10); box((0, 0, .004), (3.7, 3.7, .02), mat("nuno_us", "#5FA8A0", .95), bev=.02)
    cyl((0, 0, -1.19), 3.6, .02, mat("rag", "#D86A5A", .95), 96); cyl((0, 0, -1.18), 3.1, .02, mat("rag2", "#F6E7CC", .95), 96)
    box((0, 4.4, -.35), (4.6, 1.2, 1.0), mat("sofa", "#4F86B8", .9), bev=.2); box((0, 4.9, .35), (4.6, .5, 1.5), mat("sofa", "#4F86B8", .9), bev=.2); [box((x, 4.3, .35), (.8, .3, .8), mat("kus" + c, c, .9), (-.3, 0, r), .14) for x, c, r in ((-1.4, "#F0B428", .1), (1.3, "#E8785A", -.12))]
    for s in range(4):
        a = s * math.pi / 2; R = Matrix.Rotation(a, 3, "Z"); p = R @ V3((0, -1.62, .015)); rakku(p, a + math.pi, 2.35, IRO4[s])
        for i in range(10): q = R @ V3(((i - 4.5) * w * 1.03 - .26, -1.61, .075)); tatsu(back(C34[(i * 7 + s * 5) % 34], se), q.x, q.y, k, q.z, a, 0, -.20, name=f"r{s}_{i}")
    ST = ((.78, 1), (1.50, 2), (2.06, 3)); D_ = .42; g = [cl((t - a) / D_) for a, _ in ST]      # 右（1つ先）・向かい（2つ先）・左（3つ先）
    for s in range(4):      # 3枚ずつのかたまり（どこから来たか分かるように、受け皿の色を付ける）
        tot = s; A = B = s; q = 0
        for (a0, m), v in zip(ST, g):
            if v > 0: A = tot; tot += m; B = tot; q = smooth(v)
        P = lambda j: Matrix.Rotation((j % 4) * math.pi / 2, 3, "Z") @ V3((.0, -1.02, 0)); pa, pb = P(A), P(B); op_ = (B - A) == 2; am = A * math.pi / 2; dm = {0: 0, 1: 1, 2: 2, 3: -1}[(B - A) % 4 if B != A else 0]; an = am + dm * math.pi / 2 * q - math.pi / 2; r = 1.02 - (.30 if op_ else .0) * math.sin(math.pi * q) if q else 1.02
        c = V3((r * math.cos(an), r * math.sin(an), .03 + (.10 * math.sin(math.pi * q)))); yw = an + math.pi / 2; R = Matrix.Rotation(yw, 3, "Z"); box(c + V3((0, 0, .0)), (w * 3.5, h * 1.25, .03), mat("ue" + IRO4[s], IRO4[s], .4, .5), (0, 0, yw), .012).name = f"ukezara{s}"
        for i in range(3): e = add(bpy.data.objects.new("T", tile_mesh(back(("z5", "z5", "z5")[i], se)))); e.location = c + R @ V3(((i - 1) * w * 1.04, 0, .015 + d / 2)); e.rotation_euler = (R @ Matrix.Rotation(math.pi, 3, "X")).to_euler(); e.scale = (k,) * 3; e.name = f"g{s}_{i}"
    for j, ((a0, m), tx) in enumerate(zip(ST, ("右へ", "向かいへ", "左へ"))):
        nx = ST[j + 1][0] if j < 2 else 9
        if a0 - .06 < t < nx - .06: moji(tx, (0, 0, .22), .24 if j == 1 else .34, t - a0 + .07, "#FFFFFF", .8, (.45, 0, 0), f"ji{j}")
    moji("3枚", (0, -.25, .16), .34, t - .30, "#FFF3C0", .6, (.45, 0, 0)) if t < ST[0][0] - .06 else None
    light((-4, 2, 7), (0, 0, 0), 950, "#FFF1D0", 1.6); light((4, -4, 5), (0, 0, 0), 330, "#DCEBFF", 2.4); cam((lerp(-1.0, .5, u), -4.5, 6.2), (0, -.10, 0), 61, 10)
# ---- 8 毎年、変わる: 折りたたみのカードと、年の数字 ----
KATA = [[(rd_.randrange(4), rd_.choice((2, 3, 4))) for _ in range(12)] for rd_ in (random.Random(1), random.Random(2))]
def kado(p, k, ak, hen, name, yaw=0.0, nen="2027", pitch=1.15, t=9):
    """三つ折りのカード。ak＝開く割合・hen＝形の並びが入れかわる割合。字は読ませない（色の丸の並び）"""
    e = add(bpy.data.objects.new("kado", None)); c = mat("kadoW", "#FFFDF4", .6); b = mat("kadoB", "#2F6FB0", .5); H, W_ = 1.5, .74; al = lerp(2.75, .22, ak)
    f = [add(bpy.data.objects.new("men", None)) for _ in range(3)]; [setattr(q, "parent", e) for q in f]; f[0].location = (-W_ / 2, 0, 0); f[0].rotation_euler = (0, -al, 0); f[2].location = (W_ / 2, 0, 0); f[2].rotation_euler = (0, al * .97, 0)
    for j, q in enumerate(f):
        x0 = (-W_ / 2, 0, W_ / 2)[j]; box((x0, 0, 0), (W_ * .985, H, .014), c, bev=.004, par=q); box((x0, H / 2 - .10, .009), (W_ * .985, .16, .008), b, bev=0, par=q)
        for r in range(4):
            i = j * 4 + r; flip = cl(hen * 1.6 - i * .05); ang = math.pi * smooth(flip); A = KATA[1 if flip > .5 else 0][i]; g = add(bpy.data.objects.new("gyo", None)); g.parent = q; g.location = (x0, H / 2 - .34 - .28 * r, .012 + .04 * math.sin(ang)); g.rotation_euler = (ang if flip <= .5 else ang - math.pi, 0, 0); n = A[1]; box((0, 0, .002), (W_ * .84, .19, .008), mat(f"gyo{1 if flip > .5 else 0}", ("#EFE6D0", "#FFE9B8")[1 if flip > .5 else 0], .7), bev=.003, par=g)
            for m in range(4): on = m < n; tama(((m - 1.5) * .145, 0, .008), .052, mat(f"maru{(A[0] + m // 2) % 4 if on else 'x'}", IRO4[(A[0] + m // 2) % 4] if on else "#D8CDB4", .5), (1, 1, .20), g)
    e.location = p; e.scale = (k,) * 3; e.rotation_euler = (pitch, 0, yaw); [setattr(o, "name", f"{name}_{i}") for i, o in enumerate(e.children_recursive)]; return e
def s_us2(u=.75):
    room("#F0C9A0", "#E8E2D0", .95, "#B9783E", 0, .8); t = u * SEC["us2"]; op_ = T(t, .02, .50); h = T(t, .98, .42)
    kado((0, 0, 1.02), 1.22, op_, h, "main", 0, pitch=1.22)
    [te2((s * lerp(.55, 1.10, op_), -.30, .46), math.pi + s * .30, .62, "#E0785A" if s < 0 else "#4E9A5A", s, -1.12, 5, -.3) for s in (-1, 1)]      # 人: カードを持つ4人（ここは、物だけの仮の絵）
    # 年の数字: めくれる札
    y0 = .30; z0 = 2.42; dk = mat("hyo", "#23404E", .4, coat=.4); box((0, y0 + .10, z0), (2.05, .12, .86), dk, bev=.05); [fuchi((x, y0 + .02, z0 + .43), .075, mat("ring", "#D8DEE0", .2, metal=.9), .016, 32, (0, math.pi / 2, 0)) for x in (-.6, .6)]
    moji("2027", (0, y0 - .005, z0 - .02), .70, 9, "#FFE27A", 1.0) if h > .02 else None
    e = add(bpy.data.objects.new("mekuri", None)); box((0, 0, -.42), (1.92, .02, .80), mat("hyo2", "#F7F1E0", .6), bev=.01, par=e); o = ji("2026", (0, -.022, -.44), .70, "#23404E", 0); o.parent = e; e.location = (0, y0 - .02 + .24 * T(t, 1.10, .25), z0 + .41 + .04 * math.sin(math.pi * h)); e.rotation_euler = (-(TAU - .06) * h, 0, 0)      # くるっと、うしろへ回る
    if h > .97: e.location.z += 0
    [bo(v, (x, y, .05), .9, (0, 0, r)) for v, x, y, r in ()]; k = 1.0; [tile(back(c, "#F2D9A8"), (x, y, TT * k / 2), (0, 0, r), k) for c, x, y, r in (("s6", -1.05, -.95, .4), ("z6", -.62, -1.25, -.2), ("p3", 1.10, -1.0, -.35), ("m8", .66, -1.28, .15))]
    if h > .3: [bou((s * (1.12 + .05 * i), y0, z0 + .30 - .30 * i), (s * (1.12 + .05 * i + .20 * T(t, 1.15, .2)), y0, z0 + .36 - .34 * i), .02 * (1 - T(t, 1.5, .3)) + .0004, mat("kirak", "#FF8A3C", .5, 3)).__setattr__("name", f"kk{s}{i}") for s in (-1, 1) for i in range(3)]
    lights(1.2, "#FFF1D0", "#DCEBFF"); cam((lerp(-.7, .3, u), -6.4, 2.7), (0, 0, 1.42), 64, 7)
# ---- 9 中国の公式: 81枚の札・8点の門 ----
def s_cn(u=.5):
    room("#1D3C78", "#0A1536", .7, "#8A2A2A", 0, .75); t = u * SEC["cn"]; box((0, .35, 2.55), (4.1, .2, 5.0), mat("kabe_cn", "#16305E", .7), bev=.05); [box((s * 2.08, .25, 2.55), (.14, .32, 5.0), mat("kin_cn", "#D8A24A", .3, metal=.8), bev=.03) for s in (-1, 1)]
    dx, dz = .405, .44; tw_ = mat("fdW", "#FFF8E6", .5)
    for i in range(81):      # 9 × 9 枚。まん中から外へ、くるっと表を向く
        r, c = divmod(i, 9); q = T(t, .35 + .11 * math.hypot(r - 4, c - 4) * 1.35, .30); a = math.pi * (1 - q); e = add(bpy.data.objects.new("fd", None)); f = mat("fd%d" % ((r + c) % 3), ("#E8B43C", "#E0604A", "#58B49A")[(r + c) % 3], .5); box((0, 0, 0), (.355, .03, .39), tw_, bev=.012, par=e); box((0, .018, 0), (.33, .012, .36), f, bev=.006, par=e); o = ji(str(i + 1), (0, -.022, 0), .20, "#1D3C78"); o.parent = e; e.location = ((c - 4) * dx, .12 - .12 * math.sin(math.pi * q), .82 + (8 - r) * dz); e.rotation_euler = (0, 0, a); nazuke(e, f"fd{i}")
    t8 = T(t, 2.20, .40)
    if 1.30 < t < 2.60: g = 1 - T(t, 2.25, .25); ita("81種類", (0, -.55, 2.62), .66, 2.5, t - 1.36, emit=1.8, c="#8A1F1F", g=g, name="i81")
    # 8つの明かり（1つ＝1点）。7つまでしか、つかない → 手牌は倒せない
    Y = -2.6; box((0, Y, .22), (3.4, 1.5, .44), mat("tuk_cn", "#6E1F1F", .5, coat=.3), bev=.06); n = sum(t > 2.44 + .08 * i for i in range(7))
    for i in range(8): on = i < n; x = (i - 3.5) * .37; cyl((x, Y - .02, 1.42), .15, .07, mat("dai_l", "#D8A24A", .3, metal=.8), 32, .01).rotation_euler = (math.pi / 2, 0, 0); s = 1 + .35 * (1 - T(t, 2.44 + .08 * i, .18)) if on else 1; o = tama((x, Y - .06, 1.42), .115, mat("lp_on", "#2FE07A", .4, 1.6) if on else mat("lp_ng", "#FF5A3C", .4, .3 + 0) if i == 7 else mat("lp_off", "#33404E", .4), (s, .6, s)); o.name = f"lp{i}"
    box((0, Y + .02, 1.42), (3.2, .06, .44), mat("ita_cn", "#142347", .5), bev=.04); [bou((s * 1.5, Y + .02, .4), (s * 1.5, Y + .02, 1.4), .04, mat("kin_cn", "#D8A24A", .3, metal=.8)) for s in (-1, 1)]
    k = .88; ng = t - 3.14; th = -.42 * (T(t, 2.98, .16) - T(t, 3.17, .10)) - .22 * (T(t, 3.50, .12) - T(t, 3.63, .10)); TE_ = ("m2", "m3", "m4", "m8", "m8", "p2", "p3", "p4", "p6", "p7", "p8", "s5", "s6", "s7")      # 本当に7点の手（平和2・断么2・門前清2・喜相逢1）
    for i, c in enumerate(TE_): tatsu(back(c, SE["cn"]), (i - 6.5) * TW * k * 1.01, Y - .28, k, .44, 0, 0, -th * -1 if False else -th, name=f"te{i}")
    bz = lerp(1.05, .60, T(t, 2.94, .18)); bou((-1.62, Y - .56, bz), (1.62, Y - .56, bz), .042, mat("bar", "#FF4A36", .35, 1.6 if ng > 0 else .4)); [bou((s * 1.62, Y - .56, .30), (s * 1.62, Y - .56, 1.1), .05, mat("kin_cn", "#D8A24A", .3, metal=.8)) for s in (-1, 1)]
    if t > 2.4: tx = "8点から" if t < 3.16 else "7点 ×"; box((0, Y + .06, 1.97), (2.0 * T(t, 2.42, .15), .05, .56), mat("ita_cn", "#142347", .5), bev=.04).__setattr__("name", "ita8"); moji(tx, (0, Y - .02, 1.97), .40, t - (2.46 if t < 3.16 else 3.16), "#FFFFFF" if t < 3.16 else "#FF7A5A", 1.2, name="ji_8")
    lights(1.1); light((0, -7, 3.5), (0, 0, 2.4), 420, "#FFF1DC", 2.5); cam((lerp(-.7, .4, u), lerp(-9.6 + 1.0 * smooth(t / 2.2), -8.6, t8), lerp(3.4, 2.3, t8)), (0, lerp(0, Y, t8), lerp(2.55, 1.42, t8)), lerp(64, 56, t8), 8)
# ---- 10 日本: 6枚ずつ、きちんと並んだ河 ----
KT, HT = TM.KT, TM.HT; tw, tl, tt = TM.tw, TM.tl, TM.tt
KAWA = [random.Random(60 + s).sample(C34 * 3, 18) for s in range(4)]
def takujou(yn=(17, 17, 17, 13), led=(25000,) * 4):
    """決まった形の全自動卓（takukata.py）。原点＝卓の面"""
    TM.nuno(False); TM.waku(led, True, TB.ji); TM.chuo(True)
    for s in range(4): e = add(bpy.data.objects.new(f"y{s}", None)); TM.yama(n=yn[s]).parent = e; e.location = Matrix.Rotation(s * math.pi / 2, 3, "Z") @ V3((0, -1.26, 0)); e.rotation_euler = (0, 0, s * math.pi / 2)
def kawa_p(s, i, k=KT):
    r, c = divmod(i, 6); R = Matrix.Rotation(s * math.pi / 2, 3, "Z"); return R @ V3(((c - 2.5) * TW * k * 1.02, -.62 - r * TL * k * 1.03, .0 + TT * k / 2)), s * math.pi / 2
def s_jp(u=.6):
    room("#1D7484", "#0A2F3C", .7, "#17606E", -1.4, .8); t = u * SEC["jp"]; takujou(); Q = (0, 9); D = 1.36; c_ = T(t, D, .16)
    for s in range(4):
        for i in range(18):
            n = i * 4 + s; t0 = -.6 + n * .0235; q = cl((t - t0) / .22)
            if q <= 0: continue
            p, a = kawa_p(s, i); m = (s, i) == Q; o = tile(KAWA[s][i], p + V3((.035 * (1 - c_) if m else 0, 0, .9 * (1 - q) ** 2)), (0, 0, a + (.42 * (1 - c_) if m else 0)), KT); o.name = f"k{s}_{i}"
    px, _ = kawa_p(*Q); g = T(t, .95, .36) * (1 - T(t, 1.66, .35))      # 曲がった1枚を、手が直す
    te2(px + V3((.10 * (1 - g), -lerp(4.2, .36, g), .14)), math.pi + .10, .42, SODE[0], -1, -.05, 9, 2.6)      # 人: 4人が同時に直す遊びは、人を入れる時に
    wa(px + V3((0, 0, .1)), t - D - .1, .55, .5, "#7CFFB0", tube=.012)
    light((-4, -4, 7), (0, 0, 0), 900, "#FFF1DC", 2.4); light((4, 3, 6), (0, 0, 0), 420, "#DCF4FF", 2.4); q = smooth(u); cam((0, lerp(-5.6, -4.4, q), lerp(6.0, 6.9, q)), (0, lerp(-.16, -.20, q), 0), lerp(50, 53, q), 11)      # まっすぐ。左右は5%以上、内がわ
# ---- 11 わけ: 自分の捨てた牌では、ロンできない ----
def s_jp2(u=.7):
    room("#8A3A2A", "#2C1412", .75, "#7A3324", -.24, .85); box((0, .55, -.12), (3.5, 4.0, .24), mat("mat_j2", "#1A6B52", .95), bev=.06); t = u * SEC["jp2"]; k = .82; K = 1.05; x_ = T(t, 1.20, .18); hi = "#FFC23C" if t < 1.20 else "#FF4A36"; L = ("m1", "p9", "z3", "s8", "z7", "p1", "m9", "z4", "s1", "p6", "z1", "m2"); TE_ = ("m4", "m5", "m6", "p3", "p4", "p5", "s3", "s4", "s5", "s6", "s7", "s8", "z7"); IX = 4; pr = None
    for i, c in enumerate(L):
        r, q_ = divmod(i, 6); p = V3(((q_ - 2.5) * TW * K * 1.03, 1.35 - r * TL * K * 1.04, TT * K / 2)); up = .0
        if i == IX: up = .20 * T(t, .30, .3); pr = p + V3((0, 0, up)); 
        tile(c, p + V3((0, 0, up)), (0, 0, 0), K).name = f"kawa{i}"
    for i, c in enumerate(TE_): p = V3(((i - 6) * TW * k * 1.02 + (.12 if i == 12 else 0), -.62, 0)); up = .16 * T(t, .42, .3) if i == 12 else 0; tatsu(c, p.x, p.y, k, up, 0, 0, -.12, name=f"te{i}"); ph = V3((p.x, p.y - .02, TL * k + up + .04))
    g = T(t, .50, .45); a, b = ph, pr + V3((0, -.02, .12)); P = [a.lerp(b, s * g) + V3((0, 0, .62 * 4 * (s * g) * (1 - s * g))) for s in np.linspace(0, 1, 30)]; g > .02 and setattr(sen(P, .024, mat("sen" + hi, hi, .4, 1.8)), "name", "sen_f")
    [fuchi(p, .24 * g_ + .001, mat("sen" + hi, hi, .4, 1.8), .016, 48, rt).__setattr__("name", f"maru{j}") for j, (p, g_, rt) in enumerate(((pr + V3((0, 0, .10)), T(t, .30, .25), (0, 0, 0)),)) if g_ > .02]
    if x_ > .01:
        m = a.lerp(b, .5) + V3((0, -.12, .62)); r_ = .26 * pop(t - 1.20); X_ = mat("batsu", "#FF2A1A", .4, .8); [bou(m + V3((-r_, 0, -s * r_)), m + V3((r_, 0, s * r_)), .055, X_).__setattr__("name", f"batsu{s}") for s in (-1, 1)]; moji("フリテン", (0, .1, 1.78), .50, t - 1.32, "#FFE27A", 1.5)
    # 相手の「中」が出ても、ロンの手は、引っこむ
    q = 1 - (1 - cl((t - .75) / .3)) ** 3; t > .75 and tile("z7", (-.62, 2.20 + .75 * (1 - q), TT * K / 2 + .5 * (1 - q)), (0, 0, math.pi + .1), K).__setattr__("name", "aite")
    f = T(t, .92, .24) - .85 * T(t, 1.26, .25); te2((1.12, -1.75 + 1.05 * f, .42 + .16 * f), math.pi + .22, .60, SODE[0], -1, -.15, 6, 1.2)
    lights(1.15, "#FFD9B0"); cam((lerp(.5, -.25, u), -5.4, 3.3), (0, .30, .55), 65, 7)
# ---- 12 山場: 枚数の塔 ----
TOU = (("sc", 108, -2.44, 0), ("jp", 136, -1.28, 0), ("hk", 144, -.06, 0), ("us", 152, 1.16, 0), ("vn", 160, 2.32, 0), ("tw", 144, -.72, 1.5), ("cn", 144, .56, 1.5)); TOT = dict(sc=.62, jp=.86, hk=1.12, us=1.38, vn=1.66, tw=1.20, cn=1.30)      # 積み終わる秒
def s_tou(u=.75):
    """名前と枚数の札は、clip_sekai.py の TOU_FUDA（同じカメラの式で、塔の上に出す）。1段8枚（横2・奥行き4）で、立てて積む。牌の大きさは全部同じ（高さの順が、枚数の順になる）"""
    room("#3A2A7A", "#0E0A34", .7, "#2A2060", 0, .7); t = u * SEC["tou"]; Z_ = .92
    for g, (nm, n, x0, y0) in enumerate(TOU):
        k = .935 * Z_; w, h, d = TW * k, TL * k, TT * k; se = SE[nm]; rd = random.Random(70 + g); cs = [c for c in C34 if not (nm == "sc" and c[0] == "z")]; te_ = TOT[nm]; ts = -.15; col = se or "#E0A21E"
        cyl((x0, y0, .02), .56 if y0 == 0 else .5, .04, mat("sima" + col, col, .5, .25), 64, .01)
        for i in range(n):
            l, j = divmod(i, 8); a, b = j % 2 + .5, j // 2; an, r_, spin, c = rd.uniform(0, TAU), rd.uniform(.6, 1.35), rd.uniform(-3, 3), cs[(i * 7 + g) % len(cs)]; sl = i; t1 = ts + .22 + (te_ - ts) * (sl + 1) / n; q = cl((t - t1 + .55) / .55); e = smooth(q)
            goal = V3((x0 + (a - 1) * w * 1.01, y0 + (b - 1.5) * d * 1.01, .04 + h * (l + .5))); st_ = V3((x0 + r_ * math.cos(an), y0 - .5 + r_ * .9 * math.sin(an), .04 + d * .5 + .12 * (l % 5))); sw = (1 - e) * e * 4 * .55; p = st_.lerp(goal, e) + V3((sw * math.cos(an + 3 * e), sw * math.sin(an + 3 * e) - .3 * sw, 1.1 * sw)); M = Matrix.Rotation(spin * (1 - e), 3, "Z") @ Matrix.Rotation(lerp(0, math.pi / 2, e) + TAU * 0, 3, "X")
            o = tile(back(c, se), p, (0, 0, 0), k); o.rotation_euler = M.to_euler(); o.name = f"{nm}{i}"
        q = (t - te_ - .22) / .5; 0 < q < 1 and wa((x0, y0, .06), t - te_ - .22, .55, .5, "#FFE27A", f"wa_{nm}", .016)
    # 日本の塔だけ、低いけれど、ぴしっとまっすぐ（下から上へ、光が走る）
    z = (t - 2.35) / .6 * 4.7; 0 < z < 4.7 and setattr(fuchi((-1.28, 0, z), .52, mat("hikariJ", "#FFF3C0", .5, 7), .018, 60), "name", "hikariJ")
    light((-4, -6, 7), (0, 0, 2.4), 1100, "#FFE2B8", 2.6); light((5, -5, 4), (0, 0, 2.4), 520, "#C8B8FF", 2.4); light((1, 5, 7), (0, 0, 3), 500, "#FFFFFF", 2); q = smooth(t / 1.9); a = lerp(-.30, .12, smooth(u)); R = lerp(12.0, 13.6, q); cam((R * math.sin(a), -R * math.cos(a), lerp(8.0, 3.6, q)), (0, 0, lerp(.3, 2.75, q)), 68, 11)
# ---- 13 オチ: 1つの卓に、7つの道具 ----
def s_ochi(u=.7):
    t = u * SEC["ochi"]; as_ = smooth((u - .35) / .6); room("#33407A" if as_ < 0 else "#6A5A78", "#141A44", lerp(.5, 1.0, as_), "#5A3A3A", -1.2, .85); cyl((0, 0, -.10), 1.95, .20, mat("tuk_o", "#8A4E2A", .5, coat=.3), 128, .06); cyl((0, 0, .006), 1.75, .02, mat("nuno_o", "#1F7A62", .95), 128)
    # 窓: 夜から、朝へ
    m = mat("asa%03d" % int(99 * as_), "#%02X%02X%02X" % tuple(int(lerp(a, b, as_)) for a, b in ((28, 255), (36, 196), (96, 120))), .6, lerp(.6, 2.2, as_)); box((-1.85, 5.0, 2.0), (2.4, .06, 2.9), m, bev=0); w = mat("mado_o", "#E8DCC8", .5); [box((x, 4.95, 2.0), (.12, .1, 3.0), w, bev=.02) for x in (-3.05, -1.85, -.65)]; [box((-1.85, 4.95, z), (2.5, .1, .12), w, bev=.02) for z in (.55, 2.0, 3.45)]; as_ > .02 and setattr(tama((-1.25, 4.90, lerp(1.1, 2.55, as_)), .34 * min(1, as_ * 4), mat("hi_o", "#FFF0B0", .5, 7), (1, .15, 1)), "name", "hi")
    S7 = ("#2E8A8A", "#C0392B", "#E08A2E", "#177083", "#6A5AA8", "#4E9A5A", "#B8567A")
    for i in range(7):      # 人: 7か所の人（ここは、手と道具だけ）
        a = math.radians(-48 + 46 * i); t0 = .08 + .11 * i; g = 1 - (1 - cl((t - t0) / .45)) ** 3; oz = .13 * math.sin(t * 6.5 + i * 1.9) * T(t, 1.2, .3); r = lerp(3.6, 1.36, g) + oz; c = V3((math.cos(a), math.sin(a), 0)); p = c * r + V3((0, 0, .34)); yw = a - math.pi / 2; te2(p, yw, .60, S7[i], 1, .02, *((14, 9) if i == 3 else (7, 1.4))); q = c * (r - .42) + V3((0, 0, .12)); sd = V3((-c.y, c.x, 0))
        if i == 0: mono(q + V3((0, 0, .06)), yw + .15, .42, 5.2, "mo")
        elif i == 1: e = rakku(q, yw, 1.7, "#C0392B"); e.scale = (.62,) * 3; [setattr(tatsu(back(cc, "#F2D9A8"), *(q + sd * ((j - 2.5) * .165))[:2], .60, .06, yw, 0, -.2), "name", f"rk{j}") for j, cc in enumerate(("m1", "p5", "s6", "z6", "p2", "z7"))]
        elif i == 2: kado(q + V3((0, 0, .10)), .42, .92, 0, "ka", yw, pitch=.35)
        elif i == 3: [bo(v, q + V3((0, 0, .02)) + c * (.12 * j - .12), .74, (0, 0, yw + .12 * (j - 1))) for j, v in enumerate((10000, 5000, 1000))]
        elif i == 4: [setattr(tile(muji(cc), q + sd * ((j - .5) * .30) + V3((0, 0, .02)), (0, 0, yw), .95), "name", f"jo{j}") for j, cc in enumerate(("#FFA800", "#E0143C"))]
        elif i == 5: chawan(q + V3((0, 0, -.09)), .62, .0, u, False)
        else: [setattr(tile(back("z7", SE["hk"]), q + V3((0, 0, .0)), (0, 0, yw + .3), 1.15), "name", "hkhai")]
    L = (("cn", -.36, .16), ("hk", .02, .30), ("tw", .40, .12), ("jp", -.20, -.24), ("us", .22, -.24))      # まん中: 大きさのちがう白
    for j, (nm, x, y) in enumerate(L): k = OK_[nm] * .82; h = hop(t, 1.66 + .05 * j, .3, .16) + hop(t, 2.3 + .05 * j, .3, .10); tile(back("z5", SE[nm]), (x, y, .02 + TT * k / 2 + h), (0, 0, .2 * math.sin(j * 2.3) + .25 * math.sin(t * 2 + j) * T(t, 1.6, .2)), k).name = f"haku{j}"
    if t > 1.75: o = moji("？", (0, -.45, .92 + .05 * math.sin(t * 5)), .70, t - 1.75, "#FFE27A", 2.0, (math.pi / 2 - .45, 0, .12 * math.sin(t * 4)))
    light((-3.5, -4, 6), (0, 0, 0), lerp(420, 700, as_), "#FFDDB0", 2.4); light((-1.85, 4.4, 3.4), (0, 0, 0), lerp(60, 700, as_), "#FFC27A", 2); light((4, -3, 4), (0, 0, 0), 260, "#B8C8FF", 2.2); cam((lerp(.8, -.4, u), -5.9, 5.0), (0, .22, .15), 57, 9)
SH = dict(op=s_op, hk=s_hk, hk2=s_hk2, tw=s_tw, sc=s_sc, vn=s_vn, us=s_us, us2=s_us2, cn=s_cn, jp=s_jp, jp2=s_jp2, tou=s_tou, ochi=s_ochi)
if __name__ == "__main__": main(SH, {})

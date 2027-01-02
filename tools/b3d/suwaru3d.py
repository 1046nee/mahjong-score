# -*- coding: utf-8 -*-
"""「席に座ったら、まず何をする？」の場面（台本＝daihon_an.py の suwaru・調べたこと＝docs/video-ideas.md「20」）。部品は kagaku3d.py・tenbo3d.py・takumodel.py
  CZ_FONT=<Noto Sans JP の太字> bpyvenv/bin/python tools/b3d/suwaru3d.py --shots op,kari@.7 --size 360x640 --samples 24 --out <フォルダ>
卓の決まり（全部の場面で同じ）: 卓の面＝z 0・主役＝席0（手前）・1＝右どなり（下家）・2＝向かい・3＝左どなり（上から見て反時計回り）。山は、その人の右はしから 1〜17列。
牌は DECK の136枚で、山・配牌・河・王牌の場所が、いつも決まりどおりにつながる（出目は 6 → 8 → 9。切れ目は、席0の右から9つ目と10こ目の間）"""
from kagaku3d import *
import tenbo3d as TB, takumodel as TM, takukata as TK
from tenbo3d import bo, POP
def ji(tx, p, em, col="#FFFFFF", emit=0, rot=(math.pi / 2, 0, 0)): return TB.ji(tx, p, em * 2.3, col, emit, rot)      # em＝1字の大きさ（この書体は、blender の size の 1/2.3 ほどに出る）
from tenbo import kazu, goukei
TEN5 = (10000, 5000, 1000, 500, 100)
def hon(n): K = dict(zip(TEN5, kazu(n))); assert sum(v * c for v, c in K.items()) == n; return K      # 点数 → 種類ごとの本数
KZ = hon(25000); assert KZ == {10000: 1, 5000: 2, 1000: 4, 500: 1, 100: 5}
PI = math.pi; WL, HY, PX = 2.50, 3.15, .2415      # 山・手牌の、卓のまん中からの遠さ・牌の間
K34 = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]
ORD = {c: i for i, c in enumerate(K34)}
POS = [(s, i, j) for s in range(4) for i in range(1, 18) for j in (0, 1)]      # 席・右から何列目・段（0＝下 1＝上）
def _deck():
    L = [c for c in K34 for _ in range(4)]; random.Random(20).shuffle(L); D = dict(zip(POS, L))
    for p, c in (((0, 7, 1), "z6"), ((0, 9, 1), "z7")): q = next(q for q in POS if D[q] == c and q not in ((0, 7, 1), (0, 9, 1))); D[p], D[q] = D[q], D[p]
    return D
DECK = _deck(); WAN = [(0, i, j) for i in range(3, 10) for j in (0, 1)]      # 王牌＝切れ目の右の7列
HIKU = [(s, i, j) for s, I in ((0, range(10, 18)), (3, range(1, 18)), (2, range(1, 18)), (1, range(1, 18)), (0, range(1, 3))) for i in I for j in (1, 0)]      # 取る順（時計回りに進む。上 → 下）
TORU = {s: [HIKU[16 * r + 4 * s + q] for r in range(3) for q in range(4)] + [HIKU[48 + s]] + ([HIKU[52]] if s == 0 else []) for s in range(4)}      # 配牌: 4枚ずつ3周 → 親は1つ飛ばして上の2枚・子は1枚
assert len(set(HIKU) | set(WAN)) == 136 and HIKU[48] == (3, 17, 1) and HIKU[52] == (2, 2, 1)
Rz = lambda a: Matrix.Rotation(a, 3, "Z"); W_ = lambda s, p: Rz(s * PI / 2) @ V3(p)
def pose(s, x, y, z, a=PI, yaw=0.0): return (W_(s, (x, y, z)), a, s * PI / 2 + yaw)      # a: π＝裏向き・π/2＝立てて自分に見せる・0＝表向き
def st(s, i, j, y=WL, op=0.0, z=0.0): return pose(s, (9 - i) * PX + (op * (-.64 if i >= 10 else .26 if i <= 2 else 0) if s == 0 else 0), -y, TT * (j + .5) + z)
def te_hai(s, n, N=13): return pose(s, (n - (N - 1) / 2) * .245, -HY, TL / 2, PI / 2)
KAWA = [1.42]      # 河の1段目の、真ん中からの遠さ（全自動卓は、真ん中の台をよける。家は、まん中へ寄せて、山からはなす）
def kawa(s, n): return pose(s, (n % 6 - 2.5) * .25, -(KAWA[0] + .335 * (n // 6)), TT / 2, 0)
def mix(P, Q, q, h=0.0):
    d = (Q[2] - P[2] + PI) % TAU - PI; k = smooth(q); return (P[0].lerp(Q[0], k) + V3((0, 0, h * math.sin(PI * cl(q)))), lerp(P[1], Q[1], k), P[2] + d * k)
def T(c, P, n, k=1.0, par=None):
    o = tile(c, P[0], (0, 0, 0), k); o.rotation_euler = (Rz(P[2]) @ Matrix.Rotation(P[1], 3, "X")).to_euler(); o.name = n; o.parent = par; return o
TAG = [""]; nm = lambda p: TAG[0] + "h%d_%d_%d" % p
def ao(c):
    """もう1組の牌（背が青）"""
    k = c + "ao"
    if k not in X3._T: q = X3.tile_mesh(c).copy(); [q.materials.__setitem__(i, mat("aose", "#2F7FD8", .3, coat=.4)) for i, m in enumerate(q.materials) if m.name.startswith("back")]; X3._T[k] = q
    return k
RIN = lambda: pose(0, -PX * 1.02, -WL, TT / 2)      # 下ろした嶺上牌の場所（切れ目の側の、下の段の横）
def yamas(skip=(), op=0.0, dora=0.0, rin=0.0, z=0.0, back=None, par=None, seki=range(4), y=WL):
    """4つの山。skip＝もう無い牌・op＝切れ目の開き・dora＝めくれた割合・rin＝嶺上牌を下ろした割合"""
    for p in POS:
        if p in skip or p[0] not in seki: continue
        P = st(*p, y, op, z)
        if p == (0, 7, 1) and dora > 0: P = (P[0] + V3((0, 0, .30 * math.sin(PI * smooth(dora)))), PI * (1 - smooth(dora)), P[2])
        if p == (0, 9, 1) and rin > 0: P = orosu(rin)
        T((back or (lambda c: c))(DECK[p]), P, nm(p), par=par)
def orosu(q):
    A, B = st(0, 9, 1), RIN(); a, b = smooth(q / .30), smooth((q - .25) / .4); c = smooth((q - .62) / .38); return (V3((lerp(A[0].x, B[0].x, b), A[0].y, lerp(lerp(A[0].z, A[0].z + .16, a), B[0].z, c))), PI, 0)
# ---- 手・札・丸い数字・カメラ
def ude(s, x, y, z, n, side=1, k=1.0, yaw=0.0, roll=0.0, pitch=0.0, L=8, ag=.9, par=None):
    """席 s の人の手。**ほかの人の体の手と、同じ作り**（丸い手・はだの前腕・半そで）。x,y は席 s から見た場所。手の底は、z の .26*k 下"""
    e = add(bpy.data.objects.new("te", None)); m = mat("hada", SKIN, .55, sss=.15); c = SODE[s]; tama((0, -.10, 0), .34, m, (.98, 1.06, .74), e); A = V3((0, 0, .02)); g = V3((side * .10, 1.0, .42)).normalized(); E = A + g * 1.75; bou(A, E, .215, m, .262, e); tama(E, .268, m, (1, 1, 1), e); H = E + V3((side * .05, 1.0, .34)).normalized() * (L + 1); bou(E + (H - E) * .03, H, .40, mat("sode" + c, c, .8), .44, e); tama(E + (H - E) * .03, .40, mat("sode" + c, c, .8), (1, .35, 1), e)
    e.location = W_(s, (x, y, z)); e.scale = (k,) * 3; e.rotation_euler = (pitch, roll, PI + s * PI / 2 + yaw); nazuke(e, n); e.parent = par; return e
def kam(t, w, el, az=0.0, sh=.035, f=None, d=None):
    """t を、画面の上から46%に置く。w＝t の所の横幅・el＝見下ろす角度・az＝右へ回りこむ角度（度）"""
    e, a = math.radians(min(el, 89.9)), math.radians(az); D = d or w * 3.2; t = V3(t); cam(t + V3((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * D, t, 36 * D / w, f); sc.camera.data.shift_y = -sh * 16 / 9; sc.camera.data.clip_start = .1; return (PI / 2 - e, 0, a)
def okori(o, n, q=1.0): o.name = n; o.scale = (max(1e-4, q),) * 3; return o
def moji(tx, p, size, rot, n, q=1.0, col="#FFFFFF", emit=1.0, ita=True):
    """字の板（こい緑の角丸の板に、明るい字。どの色の上でも読める）"""
    if q <= .01: return
    e = add(bpy.data.objects.new("m", None)); a = ji(tx, (0, 0, .03 * size), size, col, emit, (0, 0, 0)); a.parent = e; a.name = n + "_a"
    if ita: w = sum(.62 if ord(c) < 256 or c in "＋－×" else 1.0 for c in tx) * size + .55 * size; b = box((0, 0, -.06 * size), (w, 1.36 * size, .12 * size), mat("itaM", "#123A42", .7), bev=.055 * size, par=e); b.name = n + "_b"
    e.location = p; e.rotation_euler = rot; e.scale = (q,) * 3; return e
def maru(tx, p, r, rot, n, q=1.0, col="#177083", jc="#FFFFFF", hi=0.0):
    """数字の丸（カメラを向く）"""
    if q <= .01: return
    e = add(bpy.data.objects.new("r", None)); a = cyl((0, 0, 0), r, r * .16, mat("mr" + col, col, .55, .35), 48, r * .05); w = cyl((0, 0, -r * .05), r * 1.13, r * .10, mat("mrw", "#FFFFFF", .5, .5), 48, r * .03); j = ji(tx, (0, 0, r * .10), r * (1.05 if len(tx) < 2 else .95 if len(tx) < 3 else .6), jc, .8, (0, 0, 0)); [setattr(o, "parent", e) for o in (a, w, j)]; a.name, w.name, j.name = n + "_a", n + "_w", n + "_j"; e.location = p; e.rotation_euler = rot; e.scale = (q * (1 + hi),) * 3; return e
TE7 = ("混ぜる", "積む", "仮の親", "親", "切る場所", "ドラ", "配牌")
FC = ("#C8553D", "#D98A2B", "#5B8C3A", "#1F8A70", "#2F7FB8", "#6A5AB0", "#B0487E")
def fuda(i, p, k=1.0, tatsu=1.0, taoreru=0.0, par=None, tx=None):
    """手順の札（たて書き・番号つき）。tatsu＝起き上がった割合・taoreru＝うしろへ倒れた割合"""
    e = add(bpy.data.objects.new("fuda", None)); w, h = .98, 2.05; box((0, 0, h / 2), (w, .12, h), mat("fdW", "#FBF6E8", .7), bev=.05, par=e).name = f"fu{i}_a"; box((0, -.02, h - .25), (w, .13, .50), mat("fd" + FC[i], FC[i], .6), bev=.05, par=e).name = f"fu{i}_b"; o = ji(str(i + 1), (0, -.09, h - .25), .46); o.parent = e; o.name = f"fu{i}_n"; s = tx or TE7[i]; z = min(.50, 1.46 / len(s))
    for q, c in enumerate(s): o = ji(c, (0, -.065, .77 + (len(s) - 1) * z / 2 - q * z), min(.50, z * 1.06), "#1B3238"); o.parent = e; o.name = f"fu{i}_{q}"
    e.location = p; e.rotation_euler = (-PI / 2 * (1 - smooth(tatsu) * (1 - smooth(taoreru))) , 0, 0); q = max(1e-4, k * smooth(tatsu * 5)); e.scale = (q,) * 3; e.parent = par; return e
def fudas(u, t0=0.0, dt=0.0, kieru=(), t1=1.0, dt1=0.0, par=None, tada=range(7), z=.02):
    """7枚の札を、卓の向こうのふちに立てる。kieru＝倒れる札"""
    for i in tada: fuda(i, (-3.36 + 1.12 * i, 4.08, z), 1.0, cl((u - t0 - dt * i) / .10) if dt else 1.0, cl((u - t1 - dt1 * list(kieru).index(i)) / .13) if i in kieru else 0, par)
def korogaru(p0, p1, top, t, a, rz, n, sd=1):
    """サイコロ: 投げる → はねながら転がる → 止まる（同じ t なら同じ形）"""
    t = cl(t); e = 1 - (1 - t) ** 2.2; rd = random.Random(sd); ax = V3((rd.uniform(-1, 1), rd.uniform(-1, 1), rd.uniform(-.3, .3))).normalized(); r = (1 - e) * TAU * .62; h = .42 * math.cos(PI * 1.5 * t) ** 2 * (1 - t) ** 2; p = V3(p0).lerp(V3(p1), e); d = TM.sai((p.x, p.y, a / 2 + h + a * .36 * smooth(r / .7)), a, (0, 0, 0), top); d.rotation_euler = (Rz(rz) @ Matrix.Rotation(r, 3, ax)).to_euler(); return nazuke(d, n)
# ---- 3つの部屋
def _moku(name, a, b, sc_=(.35, 6, 6)):
    """木目"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, a, .72); nt = m.node_tree; N, L = nt.nodes, nt.links; g = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = sc_; n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .9; n.inputs["Detail"].default_value = 5; n.inputs["Distortion"].default_value = .6; r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = hx(b); r.color_ramp.elements[1].color = hx(a); L.new(g.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], n.inputs["Vector"]); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], N["Principled BSDF"].inputs["Base Color"]); return m
HB = [27.2]      # 部屋の横幅（つかみ・残る仕事では、せまくして横に3つならべる）
def _oya(par, f):
    old = set(bpy.data.objects); f()
    for o in [o for o in bpy.data.objects if o not in old and o.parent is None]: o.parent = par
def tenban(e, z=0.0, n="tenban"):
    """こたつの天板の裏: 緑のマットの面（上が z）と、木のふち。牌より低いふち"""
    box((0, 0, z - .17), (8.6, 8.6, .30), _moku("kotatsu", "#8A5A34", "#5F3A20"), bev=.10, par=e).name = n + "k"; box((0, 0, z - .03), (8.0, 8.0, .06), mat("tenG", "#17805A", .95), bev=0, par=e).name = n + "g"
    for s in range(4): box(W_(s, (0, -4.13, z - .02)), (8.5, .30, .14), _moku("kotatsu", "#8A5A34", "#5F3A20"), (0, 0, s * PI / 2), .05, e).name = f"{n}f{s}"
def ie(e, yoru=0.0, ita=True, hiza0=True):
    """友達の家: 畳・こたつ（**天板は裏返した緑のマットの面**・木のふち・赤いふとん）・障子。牌は、木の天板に、じかに置かない（2027-01-01 ユーザーの指定）"""
    KAWA[0] = 1.16; fz = -3.5; ita and tenban(e); box((0, 0, -.62), (11.2, 11.2, .55), mat("futon", "#A8382E", .95), bev=.24, par=e); box((0, 0, -2.15), (12.2, 12.2, 2.9), mat("futon", "#A8382E", .95), bev=.8, par=e)
    for s in (range(4) if hiza0 is True or hiza0 > 0 else () if hiza0 < 0 else (1, 2, 3)): hiza = box(W_(s, (0, -6.55, -2.55)), (5.6, 3.1, 2.0), mat("futon", "#A8382E", .95), (0, 0, s * PI / 2), .72, e); hiza.name = f"hiza{s}"      # ひざの上まで、ふとんがかかる（体の下が、宙で切れて見えないように）
    for s in range(4): [setattr(box(W_(s, (x, -5.0, -.345)), (.55, .55, .012), mat("futonG", "#E3B45C", .95), (0, 0, PI / 4 + s * PI / 2), 0, e), "name", f"gara{s}{i}") for i, x in enumerate((-4, -2, 0, 2, 4))]
    box((0, -6.4, fz - .1), (HB[0], 40, .2), mat("tatami", "#B7B27A", .95), bev=0, par=e); [box((x, -6.4, fz + .01), (.34, 40, .02), mat("heri", "#2F4A38", .9), bev=0, par=e) for x in (-9.1, 0, 9.1) if abs(x) < HB[0] / 2]; [box((x, y, fz + .012), (9.0, .06, .02), mat("tatami2", "#8E8A58", .95), bev=0, par=e) for x, y in ((-9.1, 4), (0, -7), (9.1, 4)) if abs(x) < HB[0] / 2]
    box((0, 10.6, 6), (HB[0], .2, 20), mat("kabeI", "#D9C49A", .95), bev=0, par=e); box((0, 10.45, -2.2), (HB[0], .2, .35), mat("hashira", "#6B452A", .7), bev=0, par=e)
    for x in (-2.6, 2.6):
        m = mat("shoji", "#FFF3D6", .9, .9); c = [lerp(a, b, yoru) for a, b in zip(hx("#FFE7BE"), hx("#27406E"))]; b_ = m.node_tree.nodes["Principled BSDF"].inputs; b_["Base Color"].default_value = c; b_["Emission Color"].default_value = c; b_["Emission Strength"].default_value = lerp(.9, .35, yoru); box((x, 10.4, 1.2), (5.0, .1, 6.6), m, bev=0, par=e); w = mat("hashira", "#6B452A", .7)
        [box((x + q * 1.25, 10.3, 1.2), (.12 if abs(q) < 2 else .26, .1, 6.6), w, bev=0, par=e) for q in (-2, -1, 0, 1, 2)]; [box((x, 10.3, 1.2 + q * 1.1), (5.0, .1, .12 if abs(q) < 3 else .26), w, bev=0, par=e) for q in range(-3, 4)]
def _taku(e, iro, men, ana, sen_, led, ana_u=0.0, sais=(4, 5), men_a=None, hane=None, kicha=0, jibun=None):
    """全自動卓＝決まった形（takukata.py。1m＝10）: わく・斜めの側面の点数と点棒箱・台の中のサイコロ・リーチ棒のみぞ。ここで作るのは、布と山の口だけ"""
    KAWA[0] = 1.42; w = TK.waku(led, True, False, iro, kicha, jibun); w.parent = e; w.scale = (10,) * 3; [setattr(o, "name", iro[1:] + o.name + ("" if jibun is None or "tledkt00" not in o.name else f"n{len(str(jibun))}{str(jibun)[0]}")) for o in [w, *w.children_recursive]]; g = men_a or mat("tkm" + men, men, .92); h, c = 3.71, 1.22      # 布は、まん中の台の所があいている
    for q, (x, y, a, b) in enumerate((((h + c) / 2, 0, h - c, 2 * h), (-(h + c) / 2, 0, h - c, 2 * h), (0, (h + c) / 2, 2 * c, h - c), (0, -(h + c) / 2, 2 * c, h - c))): box((x, y, -.05), (a, b, .10), g, bev=0, par=e).name = f"nuno{iro[1:]}{q}"
    for s in range(4):
        r = (0, 0, s * PI / 2); sen_ and box(W_(s, (0, -3.68, .03)), (7.3, .06, .06), mat("tks" + sen_, sen_, .5, 1.6), r, .02, e)
        if not men_a: box(W_(s, (0, -WL, .003)), (17 * PX + .16, TL + .10, .008), mat("tka" + ana, ana, .95), r, 0, e)
    chuo(e, sais, ana_u, hane, iro[1:]); return w
def chuo(e, sais=(4, 5), up=0.0, hane=None, tag=""):
    """まん中の台（up＝上がった高さ）。サイコロは、台の中のくぼみ。hane＝中ではねている進み（0〜1）"""
    if up > .02: box((0, 0, .006), (2.46, 2.46, .012), mat("ana_k", "#070B0D", .95), bev=0, par=e)
    c = add(bpy.data.objects.new("chuo" + tag, None)); c.parent = e; c.location = (0, 0, up); f = .0225 if hane is None else .046; R = ((-.018, .004, .35), (.019, -.006, -.30)); d = TK.dai([(x, y, r, (v, *TM.SAI_[v])) for (x, y, r), v in zip(R, sais)] if hane is None else (), f); d.parent = c; d.scale = (10,) * 3; [setattr(o, "name", tag + o.name) for o in [d, *d.children_recursive]]
    for i, (x, y, r) in enumerate(R if hane is not None else ()):
        q = hane; ax = V3((.7, .5 - i, .2)).normalized(); h = abs(math.sin(PI * 4 * q)) * .20 * (1 - q); o = TM.sai((x * 10 + .05 * math.sin(q * 9) * (1 - q), y * 10 + .10 + .12 * math.sin(q * 11 + i * 2) * (1 - q), (.011 - f) * 10 + .115 + h), .21, (0, 0, 0), sais[i]); o.rotation_euler = (Rz(r) @ Matrix.Rotation(TAU * 1.7 * (1 - q) ** 1.6, 3, ax)).to_euler(); o.parent = c; nazuke(o, f"sai{i}")
    return c
def jan(e, led=(25000,) * 4, soko=-.6, **k):
    """雀荘: 緑の布の全自動卓（白いわく）・灰色の床・となりの卓・天井の白い明かり"""
    _taku(e, "#E9ECE8", "#17805A", "#0C4D36", None, led, **k); box((0, 0, (soko - 7) / 2), (2.6, 2.6, 7 + soko), mat("tkw2", "#C9CFCC", .6), bev=.3, par=e); box((0, -6.4, -7.1), (HB[0], 40, .2), mat("yukaJ", "#8C9A99", .9), bev=0, par=e); [box((x, y, -6.99), (4.4, 4.4, .02), mat("yukaJ2", "#7A8988", .9), bev=0, par=e) for x in range(-11, 12, 9) for y in range(-11, 12, 9) if abs(x) < HB[0] / 2 - 2]
    box((0, 10.6, 0), (HB[0], .2, 15), mat("kabeJ", "#A9C4BA", .95), bev=0, par=e); box((0, 10.45, -3.4), (HB[0], .2, 5), mat("kabeJ2", "#3F6E60", .9), bev=0, par=e); [box((x, 10.4, 3.6), (4.2, .12, 1.5), mat("hyoJ", "#F4F8F4", .9, .7), bev=.05, par=e) for x in (-4.6, 0, 4.6) if abs(x) < HB[0] / 2 - 2]; [box((x, 7.6, -1.6), (3.4, 3.4, .4), mat("tkw#E9ECE8", "#E9ECE8", .45), bev=.12, par=e) for x in (-9.6, 9.6) if HB[0] > 20]; [box((x, 7.6, -1.38), (2.8, 2.8, .06), mat("tkm#17805A", "#17805A", .92), bev=0, par=e) for x in (-9.6, 9.6) if HB[0] > 20]
def shin(e, led=(25000,) * 4, **k):
    """新しい雀荘: 黒いわくに青い光の線・緑の布・暗い床に光の帯"""
    _taku(e, "#2B3240", "#1A8A62", "#0C4D36", "#2FB4D8", led, **k); box((0, 0, -3.8), (2.4, 2.4, 6.4), mat("tkw3", "#10141C", .6), bev=.3, par=e); box((0, -6.4, -7.1), (HB[0], 40, .2), mat("yukaS", "#1A2138", .85), bev=0, par=e); h = mat("obi", "#7A5CFF", .5, 4); h2 = mat("obi2", "#39D6FF", .5, 4); [box((x, 0, -6.98), (.14, 27.2, .03), h, bev=0, par=e) for x in (-7.5, 7.5)]; box((0, 10.6, 0), (HB[0], .2, 15), mat("kabeS", "#1C2440", .9), bev=0, par=e); [box((x, 10.4, 0), (.16, .1, 15), (h, h2)[i % 2], bev=0, par=e) for i, x in enumerate((-8, -5.2, 5.2, 8))]; box((0, 10.4, 5.2), (10.4, .1, .16), h2, bev=0, par=e)
HEYA = dict(ie=ie, jan=jan, shin=shin); AK = dict(ie=("#A08468", .55, "#FFE6C8", .95, "#FFD2A0", .5), jan=("#C4DAD4", .75, "#F1FAFF", 1.05, "#E4F4FF", .8), shin=("#5A6A96", .75, "#F2F6FF", 1.0, "#B4CCFF", .7))
def akari(w=(1, 0, 0), S=1.0, k=1.0):
    """3つの部屋の明かりを、w の重みでまぜる。S＝場面の大きさ（横幅 / 9）"""
    A = [AK[n] for n in ("ie", "jan", "shin")]; h = lambda j: "#%02X%02X%02X" % tuple(int(sum(q * int(a[j][1 + 2 * c:3 + 2 * c], 16) for q, a in zip(w, A))) for c in range(3)); f = lambda j: sum(q * a[j] for q, a in zip(w, A)); sora(h(0), h(0), f(1) * k, False); E = 3600 * k * S * S; light((-7 * S, -7 * S, 14 * S), (0, 0, 0), E * f(3), h(2), 6 * S); light((9 * S, -5 * S, 9 * S), (0, 0, 0), E * .42 * f(5), h(4), 5 * S); light((0, 10 * S, 10 * S), (0, 0, 0), E * .35 * f(5), h(4), 5 * S)
def ba(n="ie", S=1.0, k=1.0, **q):
    if n == "ie": q["hiza0"] = ZEN[0]      # 体を写さない人の、ひざの上のふとんは出さない
    e = add(bpy.data.objects.new("heya", None)); HEYA[n](e, **q); akari(tuple(1.0 if n == x else 0.0 for x in HEYA), S, k); return e
# ---- ばらばらの牌（混ぜる）
def wa(q=0.0):
    """136枚を、重ならない輪にならべる（輪ごとに逆向きに回る）。[(半径, 角度, 向き)]"""
    R, L, rd = (.36, .82, 1.28, 1.74, 2.20, 2.66, 3.12), [], random.Random(6)
    for j, r in enumerate(R):
        m = min(int(TAU * (r - .10) / .43), 136 - len(L)); L += [(r, TAU * i / m + .3 * j, rd.uniform(-.18, .18), j) for i in range(m)]
    assert len(L) == 136; return [(r, a + (1 if j % 2 else -1) * q * (1.5 / (r + .5)), a + (1 if j % 2 else -1) * q * (1.5 / (r + .5)) + t + (PI / 2 if i % 3 else 0) * 0, j) for i, (r, a, t, j) in enumerate(L)]
def bara(q=0.0, a=PI): return [(V3((r * math.cos(t), r * math.sin(t), TT / 2)), a, w + (PI / 2)) for r, t, w, j in wa(q)]
SHIN = {0: [(0, i) for i in range(1, 12)], 1: [(1, i) for i in range(4, 14)], 2: [(2, i) for i in range(4, 15)], 3: [(3, i) for i in range(4, 14)]}      # 配牌まで出る卓: 山に残る42列（84枚＝136−52）
S_NOKO = {(s, i, j) for L in SHIN.values() for s, i in L for j in (0, 1)}; _r = [p for p in POS if p not in S_NOKO]; S_TE = {s: sorted(_r[s::4], key=lambda p: ORD[DECK[p]]) for s in range(4)}
def shin_hai(e=None, z=0.0, dora=1.0, tate=1.0, skip=(), te_z=0.0):
    """新しい雀荘: 山と、4人の前の13枚と、ドラ表示牌"""
    for p in sorted(S_NOKO):
        if p in skip: continue
        P = st(*p, WL, 1.0, z) if p != (0, 9, 1) else (RIN()[0] + V3((0, 0, z)), PI, 0)
        if p == (0, 7, 1): P = (P[0] + V3((0, 0, .30 * math.sin(PI * smooth(dora)))), PI * (1 - smooth(dora)), P[2])
        if p[0] == 0: P = (P[0] + V3((-.72, 0, 0)), P[1], P[2])
        T(DECK[p], P, nm(p), par=e)
    for s in range(4):
        for k, p in enumerate(S_TE[s]): P = te_hai(s, k); T(DECK[p], (P[0] + V3((0, 0, te_z)), P[1], P[2]), nm(p), par=e)
# ---- 動き（牌のばらばらの動きは、物理の計算 suwaru_sim.py）
import suwaru_sim as SIM
from mathutils import Quaternion
SIMF = os.environ.get("SUWARU_SIM") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "suwaru_sim.npz"); _SQ = {}
def simu(n, t, par=None, back=None, skip=()):
    """物理の計算 n の、t 秒の時の136枚"""
    if n not in _SQ: Z = np.load(SIMF); _SQ[n] = (Z[n + "_p"].astype(float), Z[n + "_q"].astype(float))
    P, Q = koma_(*_SQ[n], min(len(_SQ[n][0]) - 1.001, max(0, t * 30)))
    for i in range(136):
        if i in skip or P[i][2] < -2.2: continue
        o = tile((back or (lambda c: c))(DECK[POS[i]]), P[i], (0, 0, 0)); o.rotation_euler = Q[i].to_euler(); o.name = f"{TAG[0]}si{i}"; o.parent = par
    return P, Q
def sg(t, a, b): return cl((t - a) / (b - a))
def es(t, a, b): return smooth(sg(t, a, b))
SEC = {}      # 場面の長さ（秒）。--tl の表から読む。無ければ、作った時の長さ
SEC0 = dict(op=4.43, ie=3.5, dasu=1.9, maze=2.3, tsumu=2.9, nose=3.5, kari=3.5, oya=3.2, mark=1.8, kiru=3.4, wan=2.7, dora=2.5, rin=3.3, kubaru=2.9, chon=3.2, start=2.1, meguru=3.4, owari=3.1, mata=3.3, tenbo=2.3, jan=2.9, jan_dice=2.9, jan_next=3.3, jan_zuru=1.9, jan_ten=2.0, shin=3.4, rure=3.6, hiku=2.2, ic=3.4, kazu=2.8, nokoru=2.9, kiroku_=2.6, jibun_=3.9)
SAY = {}
def _yomu_tl():
    import json
    for f in (arg("--tl", ""), os.environ.get("SUWARU_TL", "")):
        if f and os.path.exists(f):
            for s in json.load(open(f, encoding="utf-8")): SEC[s["key"]] = s["t"][1] - s["t"][0]; SAY[s["key"]] = [(x[0] - s["t"][0], x[0] + x[1] - s["t"][0]) for x in s["say"]]
            return
_yomu_tl()
def L_(k): return SEC.get(k, SEC0[k])
def V_(k, j, d): return SAY[k][j][0] if k in SAY and j < len(SAY[k]) else d      # 場面 k の j 番目の言葉が始まる秒（声に、動きを合わせる）
ZEN = [0]      # 1＝自分も、体ごと写す（上から見る絵。頭が卓にかからない角度だけ）
def zen(): ZEN[0] = 1
def yori(): ZEN[0] = -1      # だれも写さない（手もとの寄り・卓だけの真上。首から上が切れた人を出さない）
def kaze(s, n, x, z=.30, w=0.0): ZEN[0] < 0 or [ude(s, sd * x, -4.05, z + w * abs(math.sin(n + sd)), f"rs{s}{sd}", sd) for sd in (-1, 1)]
def mazeru(t, seki=range(4), z=.47):
    """牌を混ぜる8つの手（牌の上に、手のひらがのる）"""
    for s in seki:
        for sd in (-1, 1): x, y = SIM.hand(s, sd, t); ude(s, x, y, z, f"te{s}{sd}", sd, 1.0, sd * .10)
def fuda3(tx, p, z, r, n, q=1.0, c="#FFFFFF"): return moji(tx, p, z, r, n, q, c)
def s_op(u=.5):
    """「1人、足りない！」家で、3人が待っている。向かいの友達が手をふって呼ぶ → 立っている高さから、空いている席に座る（自分の目）→ 卓の上に、7つの手順"""
    t = u * L_("op"); KIRI["op"] = (9.0,); ba("ie"); simu("op", t); mazeru(t, (1, 3)); q = es(t, .55, 1.75); w = es(t, V_("op", 2, 2.4) - .1, L_("op")); k = 1 - es(t, V_("op", 2, 2.4), V_("op", 2, 2.4) + .4)
    ude(2, 1.25 + .28 * math.sin(t * 11) * k, lerp(-4.05, -3.95, k), .30 + 1.75 * k, "yobu", 1); ude(2, -1.3, -4.05, .30, "rs2", -1); kam((0, lerp(1.9, .9, q), lerp(.9, 0, q)), lerp(14.6, 13.0, q) - .5 * w, lerp(30, 50, q))
def s_ie(u=.6):
    """こたつの板を、左右の2人が持ち上げて、くるっとひっくり返す → 裏の緑のマットが、上になる"""
    t = u * L_("ie"); e = add(bpy.data.objects.new("heya", None)); ie(e, ita=False, hiza0=0); akari((1, 0, 0)); a, b = V_("ie", 1, 1.45) - .15, V_("ie", 2, 2.3) + .25; q = sg(t, a, b); up = es(q, 0, .36) * (1 - es(q, .66, 1)); r = es(q, .20, .80); g = add(bpy.data.objects.new("ita", None)); g.location = (0, 0, -.16 + 4.75 * up); g.rotation_euler = (PI + PI * r, 0, 0); tenban(g, .16)
    if q < .02: pass
    ITA[:] = [(-.16 + 4.75 * up), q]; w = es(t, .0, a) ; kam((0, 1.5 - .5 * up, 1.2 * up), lerp(14.6, 14.0, w) + 2.4 * up, 44 - 8 * up)
ITA = [0, 0]
def hako(t, p=None):
    """牌の箱（ふたのない、青い箱）。場所とかたむきは、物理の計算と同じ"""
    (x, y, z), a = SIM.hako(t); w, l, h, d = SIM.HK; e = add(bpy.data.objects.new("hako", None)); m = mat("hakoM", "#2F5E9E", .6); m2 = mat("hakoM2", "#214674", .6); [box(p_, s_, m_, bev=.02, par=e) for p_, s_, m_ in (((0, 0, -h / 2 + d / 2), (w, l, d), m2), ((w / 2 - d / 2, 0, 0), (d, l, h), m), ((-w / 2 + d / 2, 0, 0), (d, l, h), m), ((0, l / 2 - d / 2, 0), (w, d, h), m), ((0, -l / 2 + d / 2, 0), (w, d, h), m))]; e.location = (x, y, z); e.rotation_euler = (a, 0, 0); return e, a
def s_dasu(u=.6):
    """牌の箱を両手でかたむけて、136枚を、マットの上へザーッと出す"""
    t = u * L_("dasu") * 1.15 + .12; ba("ie"); simu("dasu", t); e, a = hako(t); bpy.context.view_layer.update()
    for sd in (-1, 1): p = e.matrix_basis @ V3((sd * (SIM.HK[0] / 2 + .26), -.15, .05)); ude(0, p.x, p.y, p.z, f"te{sd}", sd, 1.0, sd * .25, pitch=-.3)
    [kaze(s, 0, 1.4) for s in (1, 2, 3)]; kam((0, .9, .7), lerp(9.8, 10.6, u), 44)
MGK = [0]
def s_maze(u=.5):
    """手もと: 表の牌を、両手で1枚ずつ裏返す → 引いて、8つの手で、伏せた牌をかき混ぜる"""
    t = u * L_("maze"); k = V_("maze", 0, .1) + .98; KIRI["maze"] = k / L_("maze"); t >= k or yori(); ba("ie")
    if t < k:
        P, Q = _maze0(); J = _omote(P); F = {}
        for n, (i, sd) in enumerate(J): t0 = .10 + .30 * (n // 2) + .08 * (n % 2); F[i] = (es(t, t0, t0 + .26), sd)
        for i in range(136):
            f = F.get(i, (1, 0))[0]; z = .26 * math.sin(PI * f); T(DECK[POS[i]], (P[i] + V3((0, 0, z)), PI * f, Q[i]), f"si{i}")
        for sd in (-1, 1):
            M = [n for n, (i, s_) in enumerate(J) if s_ == sd]; X = None
            for n in M:
                t0 = .10 + .30 * (n // 2) + .08 * (n % 2); c = P[J[n][0]]; f = F[J[n][0]][0]; w = es(t, t0 - .16, t0 - .02); D = V3((c.x + sd * .06, c.y - .16 + .10 * f, .50 + .26 * math.sin(PI * f) + .10 * (1 - f))); X = D if X is None else X.lerp(D, w) + V3((0, 0, .22 * math.sin(PI * w)))
            X = X + V3((sd * .5, -.7, .25)) * es(t, k - .16, k); ude(0, X.x, X.y, X.z, f"te0{sd}", sd, 1.0, sd * .15)
        kam((0, -1.75, .1), 5.0 - .25 * t, 54)
    else: simu("maze", t - k + .3); mazeru(t - k + .3); kam((0, -.5, 0), 9.6 + .3 * (t - k), 60)
def _maze0():
    if "maze0" not in _SQ: Z = np.load(SIMF); P, Q = Z["maze_p"][0], Z["maze_q"][0]; _SQ["maze0"] = ([V3([float(x) for x in p]) for p in P], [2 * math.atan2(q[2], q[1]) for q in Q])      # 伏せた牌の、上から見た向き（x まわりに PI）
    return _SQ["maze0"]
def _omote(P):
    """はじめ表になっている4枚（手もとの左右から2枚ずつ）"""
    R = []
    for n, (x, y) in enumerate(((-.9, -2.2), (.9, -2.2), (-.95, -1.3), (1.0, -1.3))): R.append((min((i for i in range(136) if i not in [r[0] for r in R]), key=lambda i: (P[i] - V3((x, y, 0))).length), (-1, 1)[n % 2]))
    return R
YO, YT = 2.50, 2.99      # 積む時の、奥の列・手前の列
def oshi(i, q, sp=.335):
    """17枚の列を、左右の手で、はしから押して詰める。i＝右から何枚目。返すのは x。手が触れた牌だけが動く"""
    x0, xf = (9 - i) * sp, (9 - i) * PX; X = lerp(8.5 * sp + .05, 8.5 * PX, q); k = (i - .5) if i < 9 else (17.5 - i) if i > 9 else 0
    return 0.0 if i == 9 else min(x0, X - k * PX) if i < 9 else -min(-x0, X - k * PX)
def narabe_(s, b, q, hana=True):
    rd = random.Random(40 + s * 2 + b); y = (YO, YT)[b]
    for i in range(1, 18): x = oshi(i, q); k = cl((abs(x) - abs(9 - i) * PX) / (abs(9 - i) * (.335 - PX) + 1e-6)); T(DECK[s, i, b], pose(s, x, -y + rd.uniform(-.06, .06) * k, TT / 2, PI, rd.uniform(-.06, .06) * k), nm((s, i, b)))
    return lerp(8.5 * .335 + .05, 8.5 * PX, q)
def s_tsumu(u=.6):
    """手前に寄り。ばらけた17枚を、左右の手で、はしから押して、1本の列に → もう1本"""
    t = u * L_("tsumu"); yori(); ba("ie", .6, 1.15); a0, a1 = .15, V_("tsumu", 1, 1.1) + .35; b0, b1 = a1 + .30, L_("tsumu") - .25; qa, qb = es(t, a0, a1), es(t, b0, b1)
    for s in range(4): X0 = narabe_(s, 0, qa if s == 0 else 1); X1 = narabe_(s, 1, qb if s == 0 else 1); (XA, XB) = (X0, X1) if s == 0 else (XA, XB)
    m = es(t, a1 + .02, b0 - .04)
    for s in (0,):
        x = lerp(XA, XB, m) + .33 + .30 * math.sin(PI * m); y = lerp(YO, YT, m) + .10
        for sd in (-1, 1): ude(s, sd * x, -y, .27, f"te{s}{sd}", sd, 1.0, sd * .10)
    r = kam((0, -2.45, .0), 6.3 - .25 * u, 58); moji("17枚", (0, -2.02, .30), .46, r, "n0", POP(t - a1 + .12, .16), "#FFE27A"); moji("17枚", (0, -3.62, .30), .46, r, "n1", POP(t - b1 + .15, .16), "#FFE27A")
def s_nose(u=.45):
    """手前の列を、両はしで持ち上げて、奥の列の上へ（まん中が少したわむ）→ 引いて、4つの山が四角に"""
    t = u * L_("nose"); k = V_("nose", 2, 1.95) - .04; KIRI["nose"] = k / L_("nose"); t < k and yori(); q = cl(t / (k - .1)); ba("ie", .85 if t < k else 1.0)
    if t >= k: yamas(); w = es(t, k, k + .5); [ude(s, sd * (2.42 + .25 * w), -2.5 - .9 * w, .30 + .3 * math.sin(PI * w), f"te{s}{sd}", sd, 1.0, sd * .15) for s in (1, 2, 3) for sd in (-1, 1)]; kam((0, .5, 0), 12.8 - .5 * (t - k), 51); return
    a_, b_, c_ = es(q, .12, .46), es(q, .44, .72), es(q, .72, .94); h = .56 * a_ - (.56 - TT) * c_
    for p in POS:
        if p[0]: T(DECK[p], st(*p), nm(p))
    for i in range(1, 18): sag = -.12 * math.sin(PI * (i - 1) / 16) * a_ * (1 - c_); T(DECK[0, i, 0], st(0, i, 0), nm((0, i, 0))); T(DECK[0, i, 1], pose(0, (9 - i) * PX, -lerp(YT, WL, b_), TT / 2 + h + sag), nm((0, i, 1)))
    yy = lerp(YT, WL, b_); [ude(0, sd * (8.5 * PX + .32), -yy - .10, max(.27, TT / 2 + h + .05), f"te0{sd}", sd, 1.0, sd * .12) for sd in (-1, 1)]
    kam((0, -2.65, .28), 5.9 - .2 * q, 46, -7 + 5 * q)
def kazoeru(u, moto, me_, t0, t1, rot, R=3.45, r=.56, tag="", hi="#C24A10", kie=9.0):
    """席を数える: 振った人（moto）を1として、反時計回りに me_ まで。2周目は、同じ席の丸の数字が変わる"""
    dt = (t1 - t0) / max(1, me_ - 1)
    for s in range(4):
        N = [n for n in range(1, me_ + 1) if (moto + n - 1) % 4 == s]; k = [n for n in N if u >= t0 + dt * (n - 1)]
        if not k: continue
        n = k[-1]; age = u - t0 - dt * (n - 1); last = n == me_; maru(str(n), W_(s, (0, -R, .30)), r, rot, f"kz{s}_{n}", (smooth(age / .035) if n == N[0] else 1.0) * (1 - smooth((u - kie) / .03)), hi if last else "#0F5F70", hi=.20 * math.sin(PI * cl(age / .10)) + (.22 if last else 0) * smooth(age / .06))
SAI = .17      # サイコロの1辺 14mm（牌のはばは 20mm。2026-12 までは、牌の2倍もあった）
def s_kari(u=.7):
    """サイコロに寄る（本物の大きさ）→ 引いて真上。主役が振って 2＋4＝6 → 自分を1として反時計回りに 1〜6 → 右どなりが仮の親"""
    t = u * L_("kari"); yori(); ba("ie"); yamas(); a = V_("kari", 1, 1.05); v = V_("kari", 2, 2.35); w = es(t, .92, a + .30); c_ = es(t, .05, .45); r = kam((0, lerp(lerp(-.7, 0, c_), .1, w), 0), lerp(lerp(4.0, 2.0, c_), 11.0, w), lerp(58, 88, w)); korogaru((.55, -2.2, 0), (-.16, .06, 0), 2, sg(t, .05, .70), SAI, .3, "sA", 1); korogaru((.75, -2.2, 0), (.16, -.04, 0), 4, sg(t, .05, .74), SAI, -.25, "sB", 5)
    b = es(t, .02, .22); c = es(t, .26, .55); ude(0, .65 + .5 * c, -2.5 + .25 * b - 9 * c, .55 - .2 * b, "te", 1, 1.0, -.1); [kaze(s, 0, 1.4) for s in (1, 2, 3)]
    moji("2＋4＝6", (0, lerp(-.52, -1.05, w), .1), lerp(.20, .62, w), r, "wa", POP(t - .74, .12)); kazoeru(t, 0, 6, a + .18, v - .03, r, R=3.55, r=.50); moji("仮の親", W_(1, (1.05, -3.0, .5)) + V3((-.25, 0, 0)), .52, r, "ko", POP(t - v - .05, .18), "#FFE27A")
def s_oya(u=.7):
    """卓の目の高さ。右どなり（仮の親）が振って 3＋5＝8 → 右どなりを1として、2周目で自分に止まる＝本当の親"""
    t = u * L_("oya"); ba("ie"); yamas(); a, b = V_("oya", 1, .8), V_("oya", 3, 2.1); w = es(t, .84, a + .42); r = kam((0, .2, .1), lerp(2.7 - .5 * es(t, .1, .6), 12.8 - .4 * u, w), 50); korogaru((2.2, .5, 0), (-.16, .30, 0), 3, sg(t, .06, .58), SAI, .2, "sA", 3); korogaru((2.2, .8, 0), (.16, .18, 0), 5, sg(t, .06, .62), SAI, -.3, "sB", 8); moji("3＋5＝8", (0, lerp(-.28, -1.0, w), .25), lerp(.22, .62, w), r, "wa", POP(t - .64, .12) * (1 - es(t, b + .15, b + .3))); kazoeru(t, 1, 8, a + .22, b - .02, r, R=3.50, r=.48, kie=b + .35)
    q = es(t, .05, .28) - es(t, .35, .65); ude(1, .5, lerp(-4.05, -3.15, q), .45 + .3 * q, "te1", 1); ude(1, -1.4, -4.05, .30, "rs1", -1); [kaze(s, 0, 1.4) for s in (2, 3)]
    moji("親", (0, -3.35, .45), .95, r, "oy", POP(t - b - .42, .16), "#FFE27A")
def kicha(p, rz=0.0, n="mk", omote="東"):
    """起家マーク（両面の、小さな樹脂の札。55×38×9mm）: 象牙色の面に、ふちのみぞと、彫って色を入れた「東」。裏の色は緑（「南」の側）"""
    e = add(bpy.data.objects.new(n, None)); w, h, d = .66, .455, .105; iv, mi, ak = mat("mkIv", "#F6EEDB", .28, coat=.5), mat("mkMi", "#1E7A52", .3, coat=.5), mat("mkAk", "#B3261E", .5); box((0, 0, -d * .17), (w, h, d * .66), mi, bev=.035, par=e); box((0, 0, d * .17), (w, h, d * .66), iv, bev=.035, par=e)
    for sx, sy, L_x, L_y in ((0, 1, w - .11, .010), (0, -1, w - .11, .010), (1, 0, .010, h - .11), (-1, 0, .010, h - .11)): box((sx * (w / 2 - .055), sy * (h / 2 - .055), d * .5 + .0005), (L_x, L_y, .003), ak, bev=0, par=e)
    c = bpy.data.curves.new("mkj", "FONT"); c.font = bpy.data.fonts.load(os.environ.get("CZ_FUDE") or os.environ["CZ_FONT"], check_existing=True); c.body = omote; c.size = .34; c.align_x = "CENTER"; c.align_y = "CENTER"; c.offset = .006; c.extrude = .001; c.materials.append(ak); o = add(bpy.data.objects.new("mkj", c)); o.location = (0, 0, d * .5 + .001); o.parent = e; bpy.context.view_layer.update(); bb = [V3(q) for q in o.bound_box]; o.location.x -= (bb[0].x + bb[6].x) / 2; o.location.y -= (bb[0].y + bb[6].y) / 2; e.location = p; e.rotation_euler = (0, 0, rz); return e
MKP = (3.05, -3.30, .055)      # 起家マークを置く所（親の右側・マットのかど）
def s_mark(u=.7):
    """親の右手がわの、マットのかどに、起家マークを、ことんと置く"""
    t = u * L_("mark"); yori(); ba("ie", .55, 1.1); yamas(); q = es(t, .30, .90); x, y, z = lerp(MKP[0] + .1, MKP[0], q), lerp(MKP[1] - .6, MKP[1], q), lerp(1.0, MKP[2], q); kicha((x, y, z), -.06)
    b = es(t, .98, 1.32); ude(0, x + .46 + .25 * b, y - .30 - .9 * b, z + .15 + .3 * math.sin(PI * b), "te", 1, .80, .25); kam((2.75, -3.05, .1), 2.9 - .25 * u, 52, -12)
def sima(n, q, y=-WL, z=.0, col="#4CE08A", x0=None, x1=None):
    """王牌のまわりの、光るふち（マットの上）"""
    if q <= .02: return
    x0 = (9 - 9) * PX - .19 if x0 is None else x0; x1 = (9 - 3) * PX + .19 if x1 is None else x1; m = mat("sm" + col, col, .5, 2.5); P = [(x0, y - .25), (x1, y - .25), (x1, y + .25), (x0, y + .25)]; [setattr(bou((*a, z + .02), (*b, z + .02), .026 * q, m), "name", f"{n}{i}") for i, (a, b) in enumerate(zip(P, P[1:] + P[:1]))]
def s_kiru(u=.7):
    """4＋5＝9 → 自分の山を、右はしから 1・2…9 と数える → 9つ目と10こ目の間が、すっと開く"""
    t = u * L_("kiru"); yori(); ba("ie", .62, 1.1); a, b = V_("kiru", 1, 1.1), V_("kiru", 2, 2.4); op = es(t, b + .42, b + .72); yamas((), op); w_ = es(t, .70, a + .02); r = kam((lerp(-.40, -.10, w_), lerp(-.85, -1.95, w_), .1), lerp(2.1, 5.6 - .2 * u, w_), 50); korogaru((.9, -2.0, 0), (-.56, -.78, 0), 4, sg(t, .03, .52), SAI, .2, "sA", 4); korogaru((1.2, -2.0, 0), (-.24, -.86, 0), 5, sg(t, .03, .56), SAI, -.25, "sB", 7); moji("4＋5＝9", (lerp(-.40, .62, w_), lerp(-1.22, -.82, w_), .25), lerp(.18, .40, w_), r, "wa", POP(t - .56, .12))
    t0, dt = a + .05, (b + .30 - a) / 9; n = min(9, int((t - t0) / dt) + 1) if t >= t0 else 0
    for i in range(1, n + 1): age = t - t0 - dt * (i - 1); w = 1 - es(age, dt * .8, dt * 1.2) if i < 9 else 1; x = (9 - i) * PX + (.26 * op if i <= 2 else 0); maru(str(i), (x, -WL + .10 + .12 * w + (.14 * es(age, 0, .2) if i == 9 else 0), .46 + .10 * w), .110 + .12 * w, r, f"kz{i}", smooth(age / .08), "#C24A10" if i == 9 else "#0F5F70")
    k = (t - t0) / dt; x = lerp(3.0, 8 * PX, es(t, a - .5, a)) if k < 0 else (9 - min(9, 1 + sum(smooth((k - i) / .6) for i in range(1, 9)))) * PX; ude(0, x + .04, -3.20 - .9 * es(t, b + .25, b + .5), .28, "te", 1)
    if op > .02: o = cyl(((9 - 9.5) * PX - .32, -WL, .62 + .04 * math.sin(t * 8)), .12 * op, .26, mat("yaO", "#FFD84A", .5, 1.0), 24, 0, .001); o.rotation_euler = (PI, 0, 0); o.name = "yaS"
def s_wan(u=.6):
    """切れ目のすぐ右の7列（14枚）だけが、光るふちで囲まれる。1〜7と数えて、残す"""
    t = u * L_("wan"); yori(); ba("ie", .55, 1.0); a, b = V_("wan", 1, .75), V_("wan", 2, 1.7); g = es(t, a - .2, a); r = kam((.60, -2.35, .1), 4.9 - 1.0 * es(t, 0, b), 50, 8 - 5 * u); yamas((), 1.0); sima("fu", g)
    [maru(str(k + 1), (k * PX, -WL - .05, .47), .112, r, f"kz{k}", POP(t - a - .10 * k, .12), "#0F5F70") for k in range(7)]; moji("7トン＝14枚", (3 * PX, -WL + .78, .25), .34, r, "wn", POP(t - a - .75, .16), "#A8FFCB"); moji("残す", (3 * PX, -WL - .74, .12), .36, r, "nk", POP(t - b - .2, .16), "#FFE27A")
def s_dora(u=.6):
    """王牌に寄る。切れ目から 1・2・3 → 3つ目の上を、手で表に返す"""
    t = u * L_("dora"); yori(); ba("ie", .30, 1.15); b = V_("dora", 1, 1.1); f = sg(t, b - .35, b + .08); yamas((), 1.0, f); r = kam((.46, -2.45, .2), 3.3 - .55 * es(t, 0, b), 46, -8); [maru(str(k + 1), (k * PX, -WL - .34, .10), .105, r, f"kz{k}", POP(t - .12 - .16 * k, .12), "#C24A10" if k == 2 else "#0F5F70") for k in range(3)]
    moji("ドラ表示牌", (2 * PX, -WL + .62, .30), .25, r, "dr", POP(t - b - .30, .16), "#FFE27A"); k = es(t, b - .75, b - .38) - es(t, b + .10, b + .42); z = .30 * math.sin(PI * smooth(f)); ude(0, 2 * PX + .34 + .8 * (1 - k), lerp(-4.0, -WL - .18, k), TT * 2 + .22 + z + .3 * math.sin(PI * k), "te", 1, .72, .30)
def s_rin(u=.6):
    """切れ目のはしの、上の1枚（嶺上牌）を、手で下ろす → 下ろさなかった時の例: 手が当たって、ころげ落ちて、表が見えてしまう"""
    t = u * L_("rin"); c = V_("rin", 2, 1.95) - .04; KIRI["rin"] = c / L_("rin"); yori()
    if t < c:
        ba("ie", .30, 1.1); q = sg(t, .55, c - .28); yamas((), 1.0, 1.0, q); r = kam((-.28, -2.50, .12), 3.5 - .2 * t, 40, -14); P = orosu(q)[0]; k = es(t, .12, .5) - es(t, c - .26, c); ude(0, P.x - .10 - .5 * (1 - k), lerp(-4.0, -WL - .44, k), P.z + .10 + .25 * math.sin(PI * k), "te", 1, .72, -.20); return
    s = t - c; ba("ie", .30, .62); yamas({(0, 9, 1)}, 1.0, 1.0, 0); r = kam((-.20, -2.65, .12), 3.3, 40, -14); m = sg(s, .30, .72); A = st(0, 9, 1)[0]; e = smooth(m); z = A.z + .05 * math.sin(PI * sg(m, 0, .4)) if m < .35 else lerp(A.z, TT / 2, ((m - .35) / .65) ** 2); th = PI + PI * smooth(m * 1.02); R_ = math.hypot(TL / 2, TT / 2) * abs(math.sin(th * 2)) * .5
    T("z7", (V3((A.x - .01, A.y - .62 * e, z + R_)), th, 0), "ochi"); moji("下ろさないと…", (.15, -WL + .62, .30), .24, r, "ym", POP(s - .02, .15), "#FFB08A"); k = es(s, .05, .30) - .9 * es(s, .45, .8); ude(0, A.x - .52, lerp(-4.2, A.y - .05, k), .36, "te", 1, .72, -.25)
HA1, HA2 = .17, .055      # 配牌: 1周目の1人分・2〜3周目の1人分（秒）
def hai_t(b, a=.15): return a + HA1 * b if b < 4 else a + HA1 * 4 + .12 + HA2 * (b - 4)
def haru(t, TB_, d, end=48, dora=1.0, op=1.0, rot=None):
    """配牌の動き: かたまり b（4枚＝2トン）が、親 → 右 → 向かい → 左の順に、切れ目から時計回りに減る山から、手元へ。TB_(b)＝始まる秒"""
    got = set()
    for s in range(4):
        for n, p in enumerate(TORU[s]):
            b = (n // 4) * 4 + s if n < 12 else 12 + (0 if s == 0 else s) * .6
            if n >= 12 and end <= 48: continue
            if t > TB_(b): got.add(p); N = 13 if s or end <= 48 else 14; T(DECK[p], mix(st(*p, WL, op), te_hai(s, n, N), (t - TB_(b)) / d, .9), nm(p))
        if rot:
            c = sum(1 for r in range(3) if t > TB_(4 * r + s) + d * .8); tt = TB_(4 * (c - 1) + s) + d * .8 if c else 0
            if c: maru(str(4 * c), W_(s, (2.15, -3.18, .20)), .40, rot, f"mk{s}_{c}", smooth((t - tt) / .08) if c == 1 else 1, "#C24A10" if c == 3 else "#0F5F70", hi=.2 * math.sin(PI * cl((t - tt) / .15)))
    yamas(got, op, dora, 1.0)
def s_kubaru(u=.6):
    """真上。4枚のかたまりが、親 → 右 → 向かい → 左へ渡る。1周目はゆっくり、2・3周目は速く。丸の数字は手元の枚数 4 → 8 → 12"""
    t = u * L_("kubaru"); yori(); ba("ie"); r = kam((0, .1, 0), 10.9 - .2 * u, 88); haru(t, hai_t, .34, rot=r); n = 1 if t < hai_t(4) else 2 if t < hai_t(8) else 3; moji(f"{n}周目", (0, .45, .2), .62, r, f"sh{n}", POP(t - (0 if n == 1 else hai_t(4 * (n - 1))), .12), "#FFE27A"); n == 1 and moji("親から", (0, -.75, .2), .50, r, "oy", 1.0)
def s_chon(u=.6):
    """山のかど（内がわの低い所から）。残りの3トンから、親が、1つ飛ばして上の2枚 → 子が1枚ずつ。どれも、手で持っていく"""
    t = u * L_("chon"); yori(); ba("ie", .36, 1.15); K = HIKU[48:53]; W5 = (0, 1, 2, 3, 0); a, b = V_("chon", 1, 1.25), V_("chon", 2, 2.05); t_ = (a + .02, b + .36, b + .56, b + .76, a + .34); r = kam((-2.0, 2.1, .28), 3.3, 36, 38); done = set(sum((TORU[s][:12] for s in range(4)), [])); yamas(done | set(K), 1.0, 1.0, 1.0); [T(DECK[p], te_hai(s, n), nm(p)) for s in range(4) for n, p in enumerate(TORU[s][:12])]
    for n, (p, s, t0) in enumerate(zip(K, W5, t_)):
        P = st(*p, WL, 1.0); out = t0 if s else t_[4] + .12; q = es(t, t0 - .05, t0 + .10); v = sg(t, (t0 if s else a + .46) + .08, (t0 if s else a + .46) + .46); D = W_(s, (0, -HY, .2)) - P[0]; D.z = 0; pos = P[0] + V3((0, 0, .30 * q + .9 * v)) + D * (v * v); tp = p[2] == 1
        if v < .98: T(DECK[p], (pos, PI, P[2]), nm(p))
        c = "#C24A10" if s == 0 else "#0F5F70"; off = V3((0, 0, .27)) if tp else W_(p[0], (0, .30, .06)); maru("親" if s == 0 else "子", P[0] + off, .112, r, f"fd{n}", POP(t - .12 - .10 * (0, 2, 3, 4, 1)[n], .12) * (1 - es(t, t0 - .22, t0 - .08)), c)
        w = es(t, t0 - .24, t0 - .05) if n != 4 else 1
        if t > t0 - .24 and v < .98 and n != 4 and not (n == 0 and t > t_[4] - .24):
            g = pos + V3((0, 0, .27 + .5 * (1 - w))) - W_(s, (0, .16, 0)) - W_(s, (0, 1.0 * (1 - w), 0)); h_ = Rz(-s * PI / 2) @ g; ude(s, h_.x, h_.y, h_.z, f"tk{n}", 1, .72)
        if n == 4 and t > t0 - .24 and v < .98: w = es(t, t0 - .24, t0 - .05); P0 = st(*K[0], WL, 1.0)[0]; g = P0.lerp(P[0], w) + (pos - P[0]) + V3((0, 0, .27 + .35 * (1 - w))); ude(0, g.x, g.y - .16, g.z, "tk4", 1, .72)
    [moji(tx, p_, .26, r, f"ch{j}", POP(t - t0, .12) * (1 - es(t, b - .15, b)), "#FFE27A") for j, (tx, p_, t0) in enumerate((("チョン", (-2.75, 2.35, 1.45), a), ("チョン", (-1.15, 2.95, 1.45), a + .32)))]
JUN_ = {s: sorted(TORU[s][:13], key=lambda p: ORD[DECK[p]]) for s in range(4)}; SUTE0 = JUN_[0][12]; HIKI0 = HIKU[52]      # 親の1枚目に捨てる牌
def ban(k): return (1 + k) % 4, HIKU[53 + k], (1 if (1 + k) % 4 == 0 else 0) + k // 4      # k 番目の「引いて捨てる」: 席・牌・河の何枚目
H0_ = [p for p in sorted(JUN_[0] + [HIKI0], key=lambda p: ORD[DECK[p]]) if p != SUTE0]
def kyoku(k, q=0.0, par=None, suteru=1.0, te_=range(4), rin=1.0):
    """親が1枚捨てたあと、k 回「引いて捨てた」時の卓。q＝次の1回の進み（0〜1。前の半分で引いて、後の半分で捨てる）"""
    used = set(sum(TORU.values(), [])) | set(HIKU[53:53 + k]) | ({HIKU[53 + k]} if q > 0 and k < 69 else set()); yamas(used, 1.0, 1.0, rin, par=par)
    for s in te_: [T(DECK[p], te_hai(s, n), nm(p), par=par) for n, p in enumerate(H0_ if s == 0 else JUN_[s])]
    T(DECK[SUTE0], mix(te_hai(0, 13.4), kawa(0, 0), suteru, .5), nm(SUTE0), par=par); P = None
    for i in range(min(k + (1 if q > 0 else 0), 69)):
        s, p, n = ban(i); q_ = q if i == k else 1
        if q_ >= 1: P = kawa(s, n)
        else: A, B, C = st(*p, WL, 1.0), te_hai(s, 13.6), kawa(s, n); B = (B[0] + W_(s, (0, .25, .15)), B[1], B[2]); P = mix(A, B, q_ / .46, .6) if q_ < .5 else mix(B, C, (q_ - .54) / .42, .40)
        T(DECK[p], P, nm(p), par=par)
    return P
def s_start(u=.5):
    """自分（親）の14枚に寄る。1枚をつまんで、河へ捨てる → 引いて、卓の全体"""
    t = u * L_("start"); b = V_("start", 1, 1.05) - .03; KIRI["start"] = b / L_("start"); t < b and yori(); ba("ie"); a = sg(t, .38, b - .10)
    if t >= b: q = sg(t, b + .20, L_("start") - .05); P = kyoku(0, max(.001, .5 * q))[0]; h = Rz(-PI / 2) @ P; kam((0, .5, 0), 12.6 - .4 * (t - b), 50); ude(1, max(-1.7, min(2.3, h.x + .1)), max(-4.05, min(-2.9, h.y - .3)), .5 + .2 * math.sin(PI * q), "te1", 1); [kaze(s, 0, 1.95) for s in (2, 3)]; return
    kyoku(0, 0, suteru=a); r = kam((.25, -2.45, .1), 5.2, 47); P = mix(te_hai(0, 13.4), kawa(0, 0), a, .5)[0]; k = es(t, .05, .34); j = es(t, b - .10, b + .1); ude(0, P.x + .05 + .9 * (1 - k) + .6 * j, P.y - .30 - 1.6 * (1 - k) - .8 * j, P.z + .22 + .15 * (1 - k) + .2 * math.sin(PI * j), "te0", 1); moji("親は、14枚", (-.60, -1.05, .30), .34, r, "o14", POP(t - .05, .12) * (1 - es(t, b - .35, b - .2)), "#FFE27A")
def s_meguru(u=.5):
    """自分が引いて、捨てる（手もと）→ 引いて真上。反時計回りに、次の人、次の人"""
    t = u * L_("meguru"); c = V_("meguru", 1, 1.05) - .03; zen() if t >= c else yori(); ba("ie"); KIRI["meguru"] = c / L_("meguru"); K0 = 59
    if t < c:
        q = sg(t, .02, c - .10); P = kyoku(K0, max(.001, min(.999, q)))[0]; kam((.45, -1.95, .1), 6.0 - .2 * t, 54, 6); k = es(t, -.1, .12); j = es(q, .95, 1.0); ude(0, P.x + .10, P.y - .28 - .6 * (1 - k) - .8 * j, P.z + .26, "te0", 1); return
    d = (L_("meguru") - c) / 7.2; x = (t - c) / d; k = min(8, int(x)); q = max(.001, x - k); P = kyoku(K0 + 1 + k, min(.999, q))[0]; s = ban(K0 + 1 + k)[0]; r = kam((0, .1, 0), 11.2, 87)
    for s_ in range(4):
        h = Rz(-s_ * PI / 2) @ P; w = math.sin(PI * q) ** .6 if s_ == s else 0
        y = max(-4.05, min(-2.55, h.y - .3)); ude(s_, lerp(1.95, max(-1.7, min(2.3, h.x + .1)), w), lerp(-4.05, y, w), lerp(.30, max(.45, h.z + .30), w), f"te{s_}", 1)
    n = ("自分", "右", "向かい", "左")[s]; moji(n, (0, 0, .2), .70, r, f"ban{s}", POP(q, .18), "#FFE27A")
AGARI = ("m2", "m3", "m4", "p4", "p5", "p6", "s6", "s7", "s8", "p7", "p8", "p9", "z7", "z7")      # 主役の、アガった形（3枚の組が4つ＋同じ2枚）
def s_owari(u=.5):
    """手もと: 自分の手が、ぱたぱたと倒れる（アガリ）→ 同じ卓を真上から: 引く牌がなくなり、王牌の14枚だけが残る"""
    t = u * L_("owari"); yori(); ba("ie"); c = V_("owari", 1, .95) - .03; KIRI["owari"] = c / L_("owari")
    if t < c:
        kyoku(36, te_=(1, 2, 3)); q = sg(t, .10, .48)
        for n, x in enumerate(AGARI): a = PI / 2 * (1 - smooth((q - .02 * n) / .7)); xx = (n - 6.5) * .245 + (.18 if n == 13 else 0); T(x, pose(0, xx, -HY + .16 * math.cos(a), TL / 2 * math.sin(a) + TT / 2 * math.cos(a), a), f"ag{n}")
        b = es(t, .0, .12); j = es(t, .50, .8); [ude(0, sd * (.95 + .5 * j), lerp(-3.62, -3.52 + .25 * smooth(q), b) - .6 * j, .36 + .15 * j, f"te{sd}", sd) for sd in (-1, 1)]; r = kam((0, -2.5, .1), 5.3, 46); return
    kyoku(69); r = kam((0, .1, 0), 11.0 - .5 * es(t, c, c + .8), 86); g = es(t, c + .35, c + .6); sima("fu", g, x0=-PX - .30)
def s_mata(u=.5):
    """また混ぜる → 積んだ卓の上で、「親」の札が、席を2周する"""
    t = u * L_("mata"); c = V_("mata", 1, 1.05) - .03; KIRI["mata"] = c / L_("mata"); t < c or yori(); ba("ie", yoru=.8 * es(t, c, L_("mata")))
    if t < c: simu("op", t + .6); mazeru(t + .6, (1, 2, 3)); kam((0, .4, 0), 12.6 - .4 * t, 54); return
    yamas(); e = L_("mata") - .30; n = 7.999 * sg(t, c + .05, e); m = min(7, int(n)); f = smooth((n - m - .45) / .55) if m < 7 else 0; a = (m + f) * PI / 2 - PI / 2; r = kam((0, .1, 0), 11.4, 84); maru("親", (3.55 * math.cos(a), 3.55 * math.sin(a), .35), .60, r, "oya", 1.0, "#C24A10" if m < 4 else "#5B4AA8"); k = m // 4 + 1; moji(f"{k}周目", (0, .35, .2), .80, r, f"sh{k}", POP(t - c - (0 if k == 1 else (e - c) / 2), .15), "#FFE27A" if k == 1 else "#D5CBFF"); [kaze(s, 0, 1.4) for s in (1, 2, 3)]
def s_tenbo(u=.5):
    """25,000点の点棒を、大きい順に: 赤10,000×1・黄5,000×2・青1,000×4・緑500×1・白100×5"""
    t = u * L_("tenbo"); yori(); ba("ie", .55, 1.1); r = kam((0, -.16, .1), 5.5, 70); K_ = KZ; y = 1.92; box((0, -.27, .03), (5.0, 4.95, .06), mat("bonT", "#12383B", .9), bev=.03)
    for i, v in enumerate((10000, 5000, 1000, 500, 100)):
        t0 = .05 + .22 * i; y0 = y
        for j in range(K_[v]): q = sg(t, t0 - .02 * j, t0 + .20); bo(v, (.12, y, .13 + 1.0 * (1 - smooth(q))), 2.0 * max(.001, smooth(q * 3)), (0, 0, 0), f=1.15).name = f"bo{v}_{j}"; y -= .235
        ym = (y0 + y + .235) / 2; moji(f"{v:,}", (-1.72, ym, .2), .30, r, f"nv{v}", POP(t - t0, .12), "#FFFFFF"); moji(f"×{K_[v]}", (1.60, ym, .2), .30, r, f"nk{v}", POP(t - t0 - .05, .12), "#FFE27A"); y -= .27
def s_jan(u=.7):
    """雀荘。混ぜようとした手が止まる → 卓のふちの高さで、4つの山が、いっせいに上がってくる"""
    t = u * L_("jan"); c = V_("jan", 1, 1.15) - .03; KIRI["jan"] = c / L_("jan"); t >= c and yori(); ba("jan", kicha=None)
    if t < c: [kaze(s, 0, 1.4) for s in (1, 2, 3)]; kam((0, .5, 0), 13.2 - .6 * u, 50); return
    yamas(z=lerp(-.46, 0, es(t, c + .12, c + .85))); [kaze(s, 0, 1.4) for s in (1, 2, 3)]; kam((0, -1.3, .1), 7.0 - .5 * sg(t, c, L_("jan")), 42, 12)
BTN2 = (.66, -.66, .16)      # まん中の台の、右手前のボタン
def s_jan_dice(u=.6):
    """まん中の台に寄る。ボタンを押す → 台の中で、サイコロがはねる → 4＋5＝9"""
    t = u * L_("jan_dice"); yori(); S = .46; a, b = V_("jan_dice", 1, .75), V_("jan_dice", 2, 1.6); e = add(bpy.data.objects.new("heya", None)); jan(e, hane=sg(t, a + .30, a + 1.10), kicha=None); akari((0, 1, 0), S, 1.0); yamas(); r = kam((0, .0, .0), 4.6 - .3 * u, 56); k = es(t, a - .45, a + .12); d = .05 * math.sin(PI * sg(t, a + .14, a + .36)); q = es(t, a + .42, a + .85); ude(0, BTN2[0] + .05 + .5 * (1 - k) + .5 * q, lerp(-2.6, BTN2[1] - .28, k) - 2.2 * q, .47 - d + .45 * (1 - k) + .4 * math.sin(PI * q), "te", 1, .80, -.05)
    moji("4＋5＝9", (0, -1.66, .12), .34, r, "wa", POP(t - a - 1.15, .15)); moji("親", (-.95, 1.72, .12), .34, r, "l1", POP(t - b - .05, .14), "#FFE27A"); moji("切る場所", (.45, 1.72, .12), .34, r, "l2", POP(t - b - .38, .14), "#FFE27A")
def s_jan_next(u=.5):
    """まん中の台が上がって、牌を全部、穴へ落とす → ボタンを押す → もう1組（背が青）の山が、もう上がってくる"""
    t = u * L_("jan_next"); a, b = V_("jan_next", 1, .87) - .03, V_("jan_next", 2, 1.65) - .03; KIRI["jan_next"] = (a / L_("jan_next"), b / L_("jan_next")); e = add(bpy.data.objects.new("heya", None))
    if t < a:
        jan(e, ana_u=1.15, kicha=None); akari((0, 1, 0)); s_ = .10 + t * 1.45; simu("otosu", s_)
        for s in (1, 2, 3):
            for sd in (-1, 1): x, y = SIM.oshi(s, sd, s_); ude(s, x, max(y, -4.05), .36, f"to{s}{sd}", sd)
        kam((0, .5, .1), 12.8, 54)
    elif t < b: yori(); jan(e, kicha=None); akari((0, 1, 0), .6, 1.0); s_ = t - a; k = es(s_, -.1, .24); d = .06 * math.sin(PI * sg(s_, .26, .50)); ude(0, BTN2[0] + .05, lerp(-2.0, BTN2[1] - .30, k), .50 - d + .35 * (1 - k), "te", 1, 1.0); kam((0, -.25, 0), 5.6 - .5 * s_, 50, 8)
    else: jan(e, kicha=None); akari((0, 1, 0)); z = es(t, b + .08, b + .75); yamas(z=lerp(-.46, 0, z), back=ao); [kaze(s, 0, 1.4) for s in (1, 2, 3)]; kam((0, .5, 0), 12.9 - .5 * (t - b), 50)
def s_jan_zuru(u=.5):
    """卓の面がすけて、中で、もう1組の牌（背が黄色）がぐるぐる混ざるのが見える。上は青い山"""
    yori(); e = add(bpy.data.objects.new("heya", None)); jan(e, soko=-3.4, men_a=glass("tenG", "#DDF5EA", 1.0, .02), kicha=None); [setattr(o, "hide_render", True) for o in e.children_recursive if "nuno" in o.name]; akari((0, 1, 0), 1, 1.0); cyl((0, 0, -3.0), 3.5, .3, mat("soko", "#3F6B72", .9), 96); [box(W_(s, (0, -3.7, -1.7)), (7.3, .1, 2.6), mat("sokoK", "#5C8C96", .9), (0, 0, s * PI / 2), 0) for s in (1, 2, 3)]
    d = TM.sara(96, 3); d.scale = (2.75,) * 3; d.location = (0, 0, -1.0); d.rotation_euler = (0, 0, u * 5.2); nazuke(d, "sara"); [[setattr(o, a, False) for a in ("visible_camera", "visible_transmission", "visible_glossy")] for o in [point((x, y, -.15), 170, "#FFF6E4", .5) for x, y in ((-2, -2), (2, -2), (2, 2), (-2, 2))]]; kam((0, -.1, -.5), lerp(9.2, 8.2, u), 66, lerp(-8, 5, u))
SOKU = (0, -5.12, -.62)      # 席0の斜めの側面の、まん中
def _narabe():
    n = [0] * 4; R = []
    for v, a in ((10000, 0), (5000, 0), (1000, 1), (500, 2), (100, 3)):
        for _ in range(KZ[v]): R.append((v, a, n[a])); n[a] += 1
    return R
NARABE = _narabe(); _rb = random.Random(5); _v = [v for v, a, n in NARABE]; _rb.shuffle(_v); BARA = [(v, i % 4, i // 4) for i, v in enumerate(_v)]; assert sum(_v) == 25000 == sum(v for v, a, n in NARABE)
def ireru(w, L, t, t0, dt, bara_=0.0):
    """側面の点棒箱へ、しきりごとに、手で入れる。L＝[(点数, しきり, 下から何本目)]。bara_＝向きのばらつき"""
    e = next(o for o in w.children_recursive if "tslpkt0" in o.name); rd = random.Random(31); bpy.context.view_layer.update(); M = e.matrix_world.copy(); X = None
    for a in range(4):
        q = es(t, t0 + dt * a, t0 + dt * a + dt * .62); p = M @ (TK.bou_iti(a, 2) + V3((0, 0, .040 + .085 * (1 - q)))); w_ = es(t, t0 + dt * a - dt * .38, t0 + dt * a); X = p if X is None else X.lerp(p, w_)
        if t < t0 + dt * a - (dt * .38 if a else 9): continue
        for i, (v, a_, n) in enumerate(L):
            y, r0 = rd.uniform(-1, 1), rd.uniform(-1, 1)
            if a_ != a: continue
            pp = TK.bou_iti(a, n) + V3((.003 * y * bara_, 0, .0062 * (i % 3) * bara_)); o = bo(v, pp + V3((0, 0, .085 * (1 - q))), .078, (0, 0, .12 * r0 * bara_), f=1.2); o.parent = e; o.name = f"ib{i}"; [setattr(c, "name", f"ib{i}_{k}") for k, c in enumerate(list(o.children))]
    b = es(t, t0 + dt * 3.72, t0 + dt * 4.4); X = X + V3((.9 * b, -1.3 * b, .5 * b)); ude(0, X.x, X.y - .12, X.z + .10, "te", 1, .80)
irete = lambda L, t, t0, dt: sum(v for v, a, n in L if t >= t0 + dt * a + dt * .62)
def s_jan_ten(u=.6):
    """斜めの側面に寄る。点棒を、手で、4つのしきりの箱へ入れると、すぐ上の表示が 0 → 25,000 に"""
    t = u * L_("jan_ten"); yori(); A = (t, .12, .36); e = add(bpy.data.objects.new("heya", None)); HEYA["jan"](e, jibun=irete(NARABE, *A), kicha=None); akari((0, 1, 0), .6, 1.0); w = next(o for o in e.children if o.name.endswith("waku")); ireru(w, NARABE, *A); kam(V3(SOKU) + V3((0, 0, 0)), lerp(4.5, 4.1, u), 47)
def s_shin(u=.6):
    """新しい雀荘。山と、4人の手牌13枚が、いっしょに上がってくる → 手もとに寄ると、もう配牌もドラも出ている"""
    t = u * L_("shin"); c = V_("shin", 1, 1.5) - .03; KIRI["shin"] = c / L_("shin"); t >= c and yori(); ba("shin", 1.0 if t < c else .7, kicha=None); z = es(t, .45, 1.15); shin_hai(None, lerp(-.46, 0, z), sg(t, c + .55, c + .95), te_z=lerp(-.48, 0, es(t, .60, 1.30))); [kaze(s, 0, 1.9) for s in (1, 2, 3)]
    if t < c: kam((0, .5, 0), 13.2 - .5 * t, 50); return
    r = kam((-.1, -2.75, .2), 5.7 - .4 * sg(t, c, L_("shin")), 47, 6); P = st(0, 7, 1, WL, 1.0)[0] + V3((-.72, 0, 0)); moji("配牌", (0, -3.72, .12), .34, r, "hp", POP(t - c - .10, .14), "#FFE27A"); moji("ドラ", (P.x, P.y + .62, .35), .34, r, "dr", POP(t - c - .95, .14), "#FFE27A")
def lamps(t, t0, t1):
    """4人の前の「東」の明かり。t0 に回り始めて、t1 に席0で止まる"""
    q = sg(t, t0, t1); pos = 12 * (1 - (1 - q) ** 2.2); on = es(t, t0 - .04, t0 + .04)
    for s in range(4):
        d = abs((pos - s + 2) % 4 - 2); b = on * max(0, 1 - d) ** .8 if q < 1 else (.9 if s == 0 else 0); n = int(b * 20); c = "#%02X%02X%02X" % tuple(int(lerp(a_, b_, n / 20)) for a_, b_ in zip((52, 62, 84), (255, 170, 40))); box(W_(s, (0, -1.72, .05)), (1.15, .66, .10), mat(f"lp{n}", c, .5, 1.6 * n / 20), (0, 0, s * PI / 2), .05).name = f"lamp{s}"; o = ji("東", W_(s, (0, -1.72, .11)), .50, "#1A1410" if n > 6 else "#AFC0E0", 0, (0, 0, s * PI / 2)); o.name = f"hg{s}"
def s_rure(u=.6):
    """まん中の2つのボタンを、両手で同時に押す → 真上から: 4人の前の「東」の明かりが、反時計回りにぐるぐる → 自分の前で止まる＝親"""
    t = u * L_("rure"); c, v = V_("rure", 1, 1.45) - .03, V_("rure", 2, 2.3); KIRI["rure"] = c / L_("rure"); yori(); e = add(bpy.data.objects.new("heya", None)); shin(e, kicha=None); shin_hai(None)
    if t < c: lamps(0, 9, 10); akari((0, 0, 1), .6, 1.1); k = es(t, .05, .62); d = .06 * math.sin(PI * sg(t, .80, 1.10)); [ude(0, sd * (BTN2[0] + .05 + .5 * (1 - k)), lerp(-2.5, BTN2[1] - .30, k), .50 - d + .5 * (1 - k), f"te{sd}", sd, .90) for sd in (-1, 1)]; kam((0, -.35, .0), 5.3 - .5 * u, 52); return
    akari((0, 0, 1), .9, 1.0); lamps(t, c + .05, v + .15); [kaze(s, 0, 1.9) for s in (1, 2, 3)]; w = es(t, v, v + .5); r = kam((0, lerp(.1, -.9, w), .1), lerp(10.4, 7.6, w), lerp(86, 66, w))
def s_hiku(u=.5):
    """親（自分）が、山から1枚引いて → すぐに1枚切る"""
    t = u * L_("hiku"); yori(); ba("shin", .75); p = (0, 10, 1); b_ = V_("hiku", 1, 1.15); a = sg(t, .22, .80); b = sg(t, b_ - .10, b_ + .45); shin_hai(skip=(p,)); X = st(*p, WL, 1.0); A = (X[0] + V3((-.72, 0, 0)), PI, 0); B, C = te_hai(0, 13.5), kawa(0, 0); P = mix(A, B, a, .6) if b <= 0 else mix(B, C, b, .5); T(DECK[p], P, nm(p)); kam((.25, -2.1, .1), 5.8 - .2 * u, 53, 6); k = es(t, .0, .22); j = es(t, b_ + .45, b_ + .75); ude(0, P[0].x + .06 + .5 * (1 - k) + .5 * j, P[0].y - .30 - .7 * (1 - k) - 1.0 * j, P[0].z + .24 + .2 * (1 - k), "te", 1); [kaze(s, 0, 1.9) for s in (1, 2, 3)]
def s_ic(u=.7):
    """暗い所で、大きな点棒が1本。すけた中に、小さなICチップ → 汚れが付いても光る → ばらばらに入れても、表示は 25,000"""
    t = u * L_("ic"); yori(); d_, c = V_("ic", 2, 1.55), V_("ic", 3, 2.15) - .03; KIRI["ic"] = c / L_("ic")
    if t >= c: s = t - c; A = (s, .02, .20); e = add(bpy.data.objects.new("heya", None)); HEYA["shin"](e, jibun=irete(BARA, *A), kicha=None); akari((0, 0, 1), .6, 1.15); w = next(o for o in e.children if o.name.endswith("waku")); ireru(w, BARA, *A, 1.0); kam(SOKU, 4.4 - .25 * s, 47); return
    room("#33436E", "#141C36", .8); light((-3, -4, 4), (0, 0, 0), 260, "#FFF2DC", 2); light((3, -3, 2), (0, 0, 0), 130, "#BFD8FF", 2); g = add(bpy.data.objects.new("ooki", None)); old = set(bpy.data.objects); k = V_("ic", 1, .8); b = bo(1000, (0, 0, 0), 3.5, (PI / 2, 0, 0), "suke"); nazuke(b, "ookiB"); TB.chip((0, 0, 0), 3.0, t > k); q = es(t, d_, d_ + .2); q > .02 and [setattr(tama((x, -.16, z), rr * q, mat("yogoI", "#8E5526", .95), (1.5, .16, .8)), "name", f"yg{i}") for i, (x, z, rr) in enumerate(((-1.3, .06, .10), (-.90, -.07, .07), (.80, .08, .08), (1.2, -.05, .11), (1.45, .06, .06)))]
    for o in [o for o in bpy.data.objects if o not in old and o.parent is None]: o.parent = g
    g.rotation_euler = (0, 0, .10 * math.sin(t * 2.2)); r = kam((0, 0, -.02), lerp(4.9, 2.9, es(t, k - .1, k + .5)), 8); t > k and moji("ICチップ", (0, -.2, .72), .34, r, "icj", POP(t - k, .15), "#FFE27A") and bou((0, -.2, .50), (0, -.05, .14), .018, mat("icsen", "#FFE27A", .5, 1.0))
def mini(n, p, k, u=0.0):
    """小さな部屋の台と、卓（家・雀荘・新しい雀荘。全自動卓は決まった形）"""
    e = add(bpy.data.objects.new("mini", None)); c = dict(ie=("tatami", "#B7B27A"), jan=("yukaJ", "#8C9A99"), shin=("yukaS", "#5A6788"))[n]; box((0, 0, -1.65), (12.0, 12.0, .5), mat(c[0], c[1], .95), bev=.1, par=e); q = add(bpy.data.objects.new("hai", None)); q.parent = e
    if n == "ie": box((0, 0, -.95), (11.0, 11.0, 1.1), mat("futon", "#A8382E", .95), bev=.2, par=e); tenban(e); simu("maze", u, par=q)
    elif n == "jan": _taku(e, "#E9ECE8", "#17805A", "#0C4D36", None, (25000,) * 4); yamas(par=q)
    else: _taku(e, "#2B3240", "#1A8A62", "#0C4D36", "#39D6FF", (25000,) * 4); shin_hai(q)
    e.location = p; e.scale = (k,) * 3; e.rotation_euler = (.80, 0, 0); return e
def s_kazu(u=.9):
    """3つの場所が、上から順に出る。立っている札が 7枚 → 5枚 → 1枚"""
    t = u * L_("kazu"); yori(); akari((.4, .6, 0), 1.0, .8); room("#4A5F8E", "#1D2A4C", .8); r = (PI / 2, 0, 0); b = V_("kazu", 1, 1.0)
    for i, (n, t0, ta, num, na) in enumerate((("ie", .0, (), 7, "友達の家"), ("jan", b - .05, (0, 1), 5, "雀荘"), ("shin", b + .62, (0, 1, 2, 4, 5, 6), 1, "新しい雀荘"))):
        q = es(t, t0, t0 + .22); z = 3.45 - 3.05 * i
        if q <= 0: continue
        mini(n, (-2.55 - 6 * (1 - q), 0, z), .225, t); x0 = 7 * (1 - q); box((1.55 + x0, .15, z - 1.0), (4.9, .9, .14), mat("tana" + n, dict(ie="#9A6432", jan="#DCE4DF", shin="#7C8FC0")[n], .7), bev=.04)
        for k in range(7): fuda(k, (-.50 + .68 * k + x0, .10, z - .93), .66, 1.0, es(t, t0 + .28 + .03 * k, t0 + .55 + .03 * k) * (k in ta))
        moji(na, (-2.34, -.5, z + 1.28), .34, r, f"na{i}", q); moji(f"{num}つ", (1.55, -.5, z + 1.02), .60, r, f"nn{i}", POP(t - t0 - .25, .15), "#FFE27A")
    light((0, -9, 4), (0, 0, 0), 800, "#FFF4E2", 5); kam((0, 0, -.1), 9.1, 4, 0, d=30)
def ie_owari(t):
    """対局のあとの、友達の家（人は suwaru_hito.py）。卓の上は、打ち終わった河と山"""
    ba("ie", .85); yamas(set(HIKU[:100]), 1.0, 1.0, 1.0, seki=(1, 2, 3)); [T(DECK[ban(k)[1]], kawa(*ban(k)[::2]), nm(ban(k)[1])) for k in range(40)]; kicha(MKP, -.06); [kaze(s, 0, 1.4) for s in (1, 3)]
def s_nokoru(u=.6):
    """「スコア計算は、できなくて大丈夫」: 向かいの友達が、スマホを見せて、手をふる"""
    t = u * L_("nokoru"); ie_owari(t); b = V_("nokoru", 1, 1.3); q = es(t, b - .2, b + .2); ude(2, 1.1 + .22 * math.sin(t * 10) * q, -4.0, .30 + 1.5 * q, "fu2", 1); ude(2, -1.1, -4.05, .30, "rs2", -1); kam((0, lerp(.5, 1.2, es(t, 0, b)), lerp(0, .5, es(t, 0, b))), 12.6 - 2.6 * es(t, 0, b), 44)
def s_kiroku_(u=.5):
    """友達が記録してくれる（手前のスマホは、クリップで重ねる）"""
    t = u * L_("kiroku_"); ie_owari(t); kaze(2, 0, 1.1); kam((0, 1.0, .3), 10.6 - .2 * t, 44)
def s_jibun_(u=.5):
    """自分もログインすると、これまでの成績が見られる（手前のスマホは、クリップで重ねる）"""
    t = u * L_("jibun_"); ie_owari(t); kaze(2, 0, 1.1); kam((0, 1.0, .3), 10.2 - .15 * t, 44)
#@@
SH = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_") and callable(v)}
if __name__ == "__main__": main(SH, {})

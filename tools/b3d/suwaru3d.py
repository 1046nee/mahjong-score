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
def st(s, i, j, y=WL, op=0.0, z=0.0): return pose(s, (9 - i) * PX + (op * (-.27 if i >= 10 else .26 if i <= 2 else 0) if s == 0 else 0), -y, TT * (j + .5) + z)
def te_hai(s, n, N=13): return pose(s, (n - (N - 1) / 2) * .245, -HY, TL / 2, PI / 2)
def kawa(s, n): return pose(s, (n % 6 - 2.5) * .25, -(1.42 + .335 * (n // 6)), TT / 2, 0)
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
def ude(s, x, y, z, n, side=1, k=1.25, yaw=0.0, roll=0.0, pitch=0.0, L=8, ag=1.6, par=None):
    """席 s の人の手（指は卓のまん中へ・袖は画面の外まで）。x,y は席 s から見た場所"""
    if s == 2: L, ag = (10.45 + y) / k - .2, min(ag, 1.2)      # 向かいの人の袖は、奥のかべまで
    e = te2(W_(s, (x, y, z)), PI + s * PI / 2 + yaw, k, SODE[s], side, pitch, L, ag); e.rotation_euler = (pitch, roll, PI + s * PI / 2 + yaw); nazuke(e, n); e.parent = par; return e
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
    t = cl(t); e = 1 - (1 - t) ** 2.2; rd = random.Random(sd); ax = V3((rd.uniform(-1, 1), rd.uniform(-1, 1), rd.uniform(-.3, .3))).normalized(); r = (1 - e) * TAU * .62; h = .9 * math.cos(PI * 1.5 * t) ** 2 * (1 - t) ** 2; p = V3(p0).lerp(V3(p1), e); d = TM.sai((p.x, p.y, a / 2 + h + a * .36 * smooth(r / .7)), a, (0, 0, 0), top); d.rotation_euler = (Rz(rz) @ Matrix.Rotation(r, 3, ax)).to_euler(); return nazuke(d, n)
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
def ie(e, yoru=0.0):
    """友達の家: 畳・こたつ（**天板は裏返した緑のマットの面**・木のふち・赤いふとん）・障子。牌は、木の天板に、じかに置かない（2027-01-01 ユーザーの指定）"""
    fz = -3.5; tenban(e); box((0, 0, -.62), (11.2, 11.2, .55), mat("futon", "#A8382E", .95), bev=.24, par=e); box((0, 0, -2.15), (12.2, 12.2, 2.9), mat("futon", "#A8382E", .95), bev=.8, par=e)
    for s in range(4): hiza = box(W_(s, (0, -6.55, -2.55)), (5.6, 3.1, 2.0), mat("futon", "#A8382E", .95), (0, 0, s * PI / 2), .72, e); hiza.name = f"hiza{s}"      # ひざの上まで、ふとんがかかる（体の下が、宙で切れて見えないように）
    for s in range(4): [setattr(box(W_(s, (x, -5.0, -.345)), (.55, .55, .012), mat("futonG", "#E3B45C", .95), (0, 0, PI / 4 + s * PI / 2), 0, e), "name", f"gara{s}{i}") for i, x in enumerate((-4, -2, 0, 2, 4))]
    box((0, -6.4, fz - .1), (HB[0], 40, .2), mat("tatami", "#B7B27A", .95), bev=0, par=e); [box((x, -6.4, fz + .01), (.34, 40, .02), mat("heri", "#2F4A38", .9), bev=0, par=e) for x in (-9.1, 0, 9.1) if abs(x) < HB[0] / 2]; [box((x, y, fz + .012), (9.0, .06, .02), mat("tatami2", "#8E8A58", .95), bev=0, par=e) for x, y in ((-9.1, 4), (0, -7), (9.1, 4)) if abs(x) < HB[0] / 2]
    box((0, 10.6, 6), (HB[0], .2, 20), mat("kabeI", "#D9C49A", .95), bev=0, par=e); box((0, 10.45, -2.2), (HB[0], .2, .35), mat("hashira", "#6B452A", .7), bev=0, par=e)
    for x in (-2.6, 2.6):
        m = mat("shoji", "#FFF3D6", .9, .9); c = [lerp(a, b, yoru) for a, b in zip(hx("#FFE7BE"), hx("#27406E"))]; b_ = m.node_tree.nodes["Principled BSDF"].inputs; b_["Base Color"].default_value = c; b_["Emission Color"].default_value = c; b_["Emission Strength"].default_value = lerp(.9, .35, yoru); box((x, 10.4, 1.2), (5.0, .1, 6.6), m, bev=0, par=e); w = mat("hashira", "#6B452A", .7)
        [box((x + q * 1.25, 10.3, 1.2), (.12 if abs(q) < 2 else .26, .1, 6.6), w, bev=0, par=e) for q in (-2, -1, 0, 1, 2)]; [box((x, 10.3, 1.2 + q * 1.1), (5.0, .1, .12 if abs(q) < 3 else .26), w, bev=0, par=e) for q in range(-3, 4)]
def _taku(e, iro, men, ana, sen_, led, ana_u=0.0, sais=(4, 5), men_a=None, hane=None, kicha=0, jibun=None):
    """全自動卓＝決まった形（takukata.py。1m＝10）: わく・斜めの側面の点数と点棒箱・台の中のサイコロ・リーチ棒のみぞ。ここで作るのは、布と山の口だけ"""
    w = TK.waku(led, True, False, iro, kicha, jibun); w.parent = e; w.scale = (10,) * 3; [setattr(o, "name", iro[1:] + o.name + ("" if jibun is None or "tledkt00" not in o.name else f"n{len(str(jibun))}{str(jibun)[0]}")) for o in [w, *w.children_recursive]]; g = men_a or mat("tkm" + men, men, .92); h, c = 3.71, 1.22      # 布は、まん中の台の所があいている
    for q, (x, y, a, b) in enumerate((((h + c) / 2, 0, h - c, 2 * h), (-(h + c) / 2, 0, h - c, 2 * h), (0, (h + c) / 2, 2 * c, h - c), (0, -(h + c) / 2, 2 * c, h - c))): box((x, y, -.05), (a, b, .10), g, bev=0, par=e).name = f"nuno{iro[1:]}{q}"
    for s in range(4):
        r = (0, 0, s * PI / 2); sen_ and box(W_(s, (0, -3.68, .03)), (7.3, .06, .06), mat("tks" + sen_, sen_, .5, 5), r, .02, e)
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
    _taku(e, "#2B3240", "#1A8A62", "#0C4D36", "#39D6FF", led, **k); box((0, 0, -3.8), (2.4, 2.4, 6.4), mat("tkw3", "#10141C", .6), bev=.3, par=e); box((0, -6.4, -7.1), (HB[0], 40, .2), mat("yukaS", "#1A2138", .85), bev=0, par=e); h = mat("obi", "#7A5CFF", .5, 4); h2 = mat("obi2", "#39D6FF", .5, 4); [box((x, 0, -6.98), (.14, 27.2, .03), h, bev=0, par=e) for x in (-7.5, 7.5)]; box((0, 10.6, 0), (HB[0], .2, 15), mat("kabeS", "#1C2440", .9), bev=0, par=e); [box((x, 10.4, 0), (.16, .1, 15), (h, h2)[i % 2], bev=0, par=e) for i, x in enumerate((-8, -5.2, 5.2, 8))]; box((0, 10.4, 5.2), (10.4, .1, .16), h2, bev=0, par=e)
HEYA = dict(ie=ie, jan=jan, shin=shin); AK = dict(ie=("#A08468", .55, "#FFE6C8", .95, "#FFD2A0", .5), jan=("#C4DAD4", .75, "#F1FAFF", 1.05, "#E4F4FF", .8), shin=("#1C2A66", .60, "#C9DCFF", .72, "#5C8CFF", .9))
def akari(w=(1, 0, 0), S=1.0, k=1.0):
    """3つの部屋の明かりを、w の重みでまぜる。S＝場面の大きさ（横幅 / 9）"""
    A = [AK[n] for n in ("ie", "jan", "shin")]; h = lambda j: "#%02X%02X%02X" % tuple(int(sum(q * int(a[j][1 + 2 * c:3 + 2 * c], 16) for q, a in zip(w, A))) for c in range(3)); f = lambda j: sum(q * a[j] for q, a in zip(w, A)); sora(h(0), h(0), f(1) * k, False); E = 3600 * k * S * S; light((-7 * S, -7 * S, 14 * S), (0, 0, 0), E * f(3), h(2), 6 * S); light((9 * S, -5 * S, 9 * S), (0, 0, 0), E * .42 * f(5), h(4), 5 * S); light((0, 10 * S, 10 * S), (0, 0, 0), E * .35 * f(5), h(4), 5 * S)
def ba(n="ie", S=1.0, k=1.0, **q): e = add(bpy.data.objects.new("heya", None)); HEYA[n](e, **q); akari(tuple(1.0 if n == x else 0.0 for x in HEYA), S, k); return e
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
def s_op(u=.5):
    """人の手だけが同じ場所に残り、部屋と卓が、横へ流れて入れかわる: 家（ばらばら）→ 雀荘（山）→ 新しい雀荘（配牌まで）"""  # 人（同じ4人・主役はこまった顔）
    p = smooth((u - .30) / .12) + smooth((u - .64) / .12); D = 14.0; HB[0] = D
    for i, n in enumerate(("ie", "jan", "shin")):
        x = (i - p) * D
        if abs(x) > 13.8: continue
        e = add(bpy.data.objects.new("h" + n, None)); HEYA[n](e); e.location = (x, 0, 0)
        if i == 0: [T(DECK[POS[k]], (P[0], 0 if k % 3 == 0 else PI, P[2]), nm(POS[k]) + "i", par=e) for k, P in enumerate(bara(u * 2))]
        if i == 1: yamas(par=e)
        if i == 2: shin_hai(e)
    HB[0] = 27.2; akari(tuple(max(0, 1 - abs(i - p)) for i in range(3)))
    for s in range(4): [ude(s, sd * (1.45 + .05 * math.sin(u * 20 + s)), -4.25, .42 + .05 * abs(math.sin(u * 14 + s + sd)), f"te{s}{sd}", sd, 1.35, sd * .06, L=3.9 if s == 2 else 9, ag=.9) for sd in (-1, 1)]
    kam((0, -.1, 0), lerp(10.6, 10.0, u), 56)
def kobosu(i, u, P):
    """箱から落ちて、卓の自分の場所に着く牌"""
    rd = random.Random(300 + i); t0 = .05 + .36 * rd.random(); dx, dy, r0, r1 = rd.uniform(-.8, .8), rd.uniform(-.45, .45), rd.uniform(0, TAU), rd.uniform(-5, 5); q = cl((u - t0) / .20); A = V3((dx, dy, 3.3)); e = 1 - (1 - q) ** 2; z = lerp(A.z, P[0].z, q * q) + .10 * math.sin(PI * cl((u - t0 - .20) / .06)); return (V3((lerp(A.x, P[0].x, e), lerp(A.y, P[0].y, e), z)), P[1] + r0 * (1 - e) , P[2] + r1 * (1 - e)), q
def s_ie(u=.6):
    """箱から、136枚がザーッと広がる → 手順の札が7枚、1枚ずつ立つ"""
    ba("ie"); L = bara(0); rd = random.Random(9)
    for i, P in enumerate(L):
        a = rd.choice((0, PI)); P_, q = kobosu(i, u, (P[0], a, P[2]))
        if q > 0: T(DECK[POS[i]], P_, nm(POS[i])).scale = (smooth(q * 6),) * 3
    k = smooth(u / .05); aw = smooth((u - .44) / .12); e = add(bpy.data.objects.new("hako", None)); m = mat("hakoM", "#3B5F8A", .7); w = 2.5; [box(p, d, m, bev=.03, par=e) for p, d in (((0, 0, .55), (w, 1.7, .10)), ((0, .80, 0), (w, .10, 1.1)), ((0, -.80, 0), (w, .10, 1.1)), ((w / 2, 0, 0), (.10, 1.7, 1.1)), ((-w / 2, 0, 0), (.10, 1.7, 1.1)))]
    e.location = (aw * 9, 0, 3.6 + aw * 1.5); e.rotation_euler = (.10 * math.sin(u * 60) * (1 - aw), .25 * math.sin(u * 37) * (1 - aw), 0); [ude(0, sd * 1.55 + aw * 9, -.35, 3.75 + aw * 1.5, f"te{sd}", sd, 1.35, sd * .10, sd * 1.1, ag=1.2, L=10) for sd in (-1, 1)]
    fudas(u, .50, .055); kam((0, .55, .3), 9.7, 47)
def s_maze(u=.5):
    """真上。表の牌が、順に裏返る → 8本の手が、伏せた牌をぐるぐる混ぜる。最後の1枚は、右どなりの人が指で返す"""
    ba("ie"); q = 2.6 * u + .3; rd = random.Random(12); O = {i: .06 + .30 * rd.random() for i in rd.sample(range(136), 26)}; O[84] = .52; L = bara(q)
    A_ = smooth(u / .30); rm = random.Random(31); Z = [(rm.uniform(0, TAU), rm.uniform(.12, .42), rm.uniform(-1.4, 1.4), rm.choice((-1, 1))) for _ in L]      # 手でかき混ぜて、輪の並びがくずれていく
    L = [(P[0] + V3((A_ * r_ * math.cos(p_ + 5 * u * g_), A_ * r_ * math.sin(p_ + 5 * u * g_), A_ * TT * .55 * (i % 3))), P[1], P[2] + A_ * (w_ + 1.6 * u * g_)) for i, (P, (p_, r_, w_, g_)) in enumerate(zip(L, Z))]
    for i, P in enumerate(L):
        f = smooth((u - O[i]) / .14) if i in O else 1.0; T(DECK[POS[i]] if i != 84 else "z7", (P[0] + V3((0, 0, .32 * math.sin(PI * f))), PI * f, P[2]), nm(POS[i]))
    for s in range(4):
        for sd in (-1, 1):
            a = u * 17 * sd + s * .8; x, y, z = sd * 1.05 + .42 * math.cos(a), -2.05 + .40 * math.sin(a), .50
            if s == 1 and sd == 1: c = Rz(-PI / 2) @ L[84][0]; k = smooth((u - .36) / .13) * (1 - smooth((u - .70) / .12)); x, y, z = lerp(x, c.x + .02, k), lerp(y, c.y - .78, k), lerp(z, .46, k)
            ude(s, x, y, z, f"te{s}{sd}", sd, 1.30, sd * .10, L=9, ag=1.2)
    kam((0, 0, 0), 9.2, 90)
def retsu(b, i, dz=0.0, y=None): return pose(0, (9 - i) * PX, (-2.45, -2.95)[b] if y is None else y, TT / 2 + dz)
def s_tsumu(u=.6):
    """手前に寄り。34枚が集まる → 奥の列に17枚 → 手前の列に17枚。左右の手が、はしからそろえる"""
    ba("ie", .6, 1.15); L = bara(2.9); rot = None; near_ = sorted(range(136), key=lambda i: (L[i][0] - V3((0, -2.2, 0))).length); m34 = near_[:34]; jun = sorted(m34, key=lambda i: L[i][0].x)
    for i in near_[34:]: T(DECK[POS[i]], (L[i][0] * 1.0 + V3((0, 1.35 * smooth(u / .22), 0)), PI, L[i][2]), nm(POS[i]))
    for k, i in enumerate(jun):      # 左はしから順に、まず奥の列、つぎに手前の列
        b, n = k % 2, k // 2; t = (.10 if b == 0 else .42) + .016 * n; T(DECK[POS[i]], mix(L[i], retsu(b, 17 - n), (u - t) / .16, .30 + .12 * (n % 3)), nm(POS[i]))
    r = kam((0, -2.35, .0), 5.6, 58); [moji("17枚", (0, (-2.45, -2.95)[b] + (.42 if b == 0 else -.46), .12), .40, r, f"n{b}", POP(u - t, .07), ("#FFE27A", "#FFE27A")[b]) for b, t in ((0, .46), (1, .80))]
    for sd in (-1, 1): k = smooth((u - .05) / .3); j = smooth((u - .40) / .10); s_ = .16 * math.sin(u * 40) * (1 - smooth((u - .74) / .08)); ude(0, sd * (lerp(1.5, 2.45, k) + s_), lerp(-3.0, lerp(-2.62, -3.12, j), k), .30, f"te{sd}", sd, 1.05, sd * .08, sd * .35, L=9, ag=1.4)
def s_nose(u=.45):
    """手前の列を、両はしで持ち上げて、奥の列の上へ（少したわむ）→ 引いて、4つの山が四角に組み上がる"""
    ba("ie", .85); q = u; a = smooth((q - .10) / .20); b = smooth((q - .28) / .13); c = smooth((q - .42) / .10); o = smooth((q - .56) / .20); g = smooth((q - .50) / .24)
    for s in range(4):
        dl = 0 if s == 0 else .03 * s; a_, b_, c_ = (smooth((q - x - dl) / y) for x, y in ((.10, .20), (.28, .13), (.42, .10))); o_ = smooth((q - .62 - dl) / .18); y0 = lerp(2.95, WL, o_)
        for i in range(1, 18):
            T(DECK[s, i, 0], st(s, i, 0, y0), nm((s, i, 0))); h = lerp(.0, .52, a_) - (.52 - TT) * c_; sag = -.10 * math.sin(PI * (i - 1) / 16) * a_ * (1 - c_); T(DECK[s, i, 1], pose(s, (9 - i) * PX, -lerp(3.38, y0, b_), TT / 2 + h + sag), nm((s, i, 1)))
        if o_ < 1 or 1: [ude(s, sd * lerp(2.18, 2.75, smooth((q - .54) / .08)), -lerp(lerp(3.50, y0 + .12, b_), 4.3, smooth((q - .78) / .12)), .20 + h + .08 * o_, f"te{s}{sd}", sd, .95, sd * .42, sd * .55, L=11, ag=2.2) for sd in (-1, 1)]
    kam((0, lerp(-3.0, 0, g), lerp(.25, .0, g)), lerp(5.7, 9.4, g), lerp(27, 62, g), lerp(-8, 0, g))
def kazoeru(u, moto, me_, t0, t1, rot, R=3.45, r=.56, tag="", hi="#E8722A"):
    """席を数える: 振った人（moto）を1として、反時計回りに me_ まで。2周目は、同じ席の丸の数字が変わる"""
    dt = (t1 - t0) / max(1, me_ - 1)
    for s in range(4):
        N = [n for n in range(1, me_ + 1) if (moto + n - 1) % 4 == s]; k = [n for n in N if u >= t0 + dt * (n - 1)]
        if not k: continue
        n = k[-1]; age = u - t0 - dt * (n - 1); last = n == me_; o = maru(str(n), W_(s, (0, -R, .62)), r, rot, f"kz{s}_{n}", smooth(age / .035) if n == N[0] else 1.0, hi if last else "#177083", hi=.25 * math.sin(PI * cl(age / .10)) + (.28 if last else 0) * smooth(age / .06))
def yajirushi(q, R=2.95, m="#FFD84A", a0=-PI / 2 + .35, a1=TAU - .7, z=.55):
    """反時計回りの矢印（席0の前から、右 → 向かい → 左へ）"""
    if q <= .02: return
    M = mat("ya" + m, m, .6, 1.0); A = [a0 + (a1 - .0) * q * i / 60 for i in range(61)]; sen([(R * math.cos(a), R * math.sin(a), z) for a in A], .055, M).name = "ya_s"; a = A[-1]; o = cyl((R * math.cos(a), R * math.sin(a), z), .20, .42, M, 24, 0, .001); o.rotation_euler = V3((-math.sin(a), math.cos(a), 0)).to_track_quat("Z", "Y").to_euler(); o.name = "ya_h"
def s_kari(u=.7):
    """真上。主役が振って 2＋4＝6 → 自分を1として反時計回りに 1・2・3・4・5・6 → 右どなりが仮の親"""
    ba("ie"); yamas(); r = kam((0, 0, 0), 9.6, 90); korogaru((.6, -3.9, 0), (-.55, .20, 0), 2, u / .26, .72, .3, "sA", 1); korogaru((1.0, -3.9, 0), (.55, .05, 0), 4, u / .28, .72, -.25, "sB", 5); moji("2＋4＝6", (0, -.95, .1), .72, r, "wa", POP(u - .29, .05)); yajirushi(smooth((u - .30) / .36)); kazoeru(u, 0, 6, .33, .68, r)
    b = smooth(u / .16); ude(0, .8, lerp(-3.2, -5.6, smooth((u - .06) / .16)), .75, "te", 1, 1.4, -.1, L=9); [ude(s, x, -4.75, .35 + .05 * math.sin(u * 22 + s), f"tk{s}{x}", 1 if x > 0 else -1, 1.25, 0, L=8) for s in (1, 2, 3) for x in (-1.5, 1.5)]
    moji("仮の親", W_(1, (-1.15, -3.15, .9)), .56, r, "ko", POP(u - .72, .06), "#FFE27A")
def s_oya(u=.7):
    """ななめ上から。右どなり（仮の親）が振って 3＋5＝8 → 右どなりを1として、2周目で主役に止まる＝本当の親"""
    ba("ie"); yamas(); r = kam((0, -.35, 0), 9.6, 60); korogaru((3.9, .4, 0), (-.50, .30, 0), 3, (u - .02) / .26, .72, .2, "sA", 3); korogaru((3.9, .9, 0), (.50, .05, 0), 5, (u - .02) / .28, .72, -.3, "sB", 8); moji("3＋5＝8", (0, -.95, .25), .72, r, "wa", POP(u - .31, .05)); kazoeru(u, 1, 8, .34, .66, r); moji("仮の親", W_(1, (-1.05, -3.25, .8)), .50, r, "ko", 1 - smooth((u - .60) / .06), "#FFE27A"); moji("親", (1.35, -3.45, .8), .95, r, "oy", POP(u - .72, .07), "#FFE27A")
    ude(1, .5, lerp(-3.1, -5.2, smooth((u - .06) / .18)), .75, "te", 1, 1.4, -.1, L=9)
    [ude(0, sd * 1.8, -4.55 - .15 * math.sin(PI * cl((u - .72) / .14)), .4 + .55 * math.sin(PI * cl((u - .72) / .14)), f"t0{sd}", sd, 1.3, sd * .08) for sd in (-1, 1)]; [ude(s, x, -4.7, .35 + .05 * math.sin(u * 20 + s), f"tk{s}{x}", 1 if x > 0 else -1, 1.25, 0, L=4 if s == 2 else 8) for s in (2, 3) for x in (-1.5, 1.5)]
def s_mark(u=.7):
    """主役の右手がわの、卓のかどに、「東」の札（起家マーク）をことんと置く"""
    ba("ie", .55, 1.1); yamas(); q = smooth((u - .30) / .28); z = lerp(1.5, .085, q); e = add(bpy.data.objects.new("mk", None)); box((0, 0, 0), (1.15, .78, .16), mat("mkO", "#E8722A", .5), bev=.05, par=e); box((0, 0, .055), (1.0, .63, .08), mat("mkW", "#FFF9EA", .5), bev=.03, par=e); o = ji("東", (0, 0, .10), .58, "#1B2A30", 0, (0, 0, 0)); o.parent = e; e.location = (lerp(3.5, 2.95, q), lerp(-3.9, -3.22, q), z); e.rotation_euler = (.35 * (1 - q), 0, .5 * (1 - q))
    b = smooth((u - .64) / .22); ude(0, lerp(3.5, 2.95, q) + .10 + .7 * b, lerp(-3.9, -3.22, q) - .35 - 1.1 * b, z + .32 + .35 * b, "te", 1, 1.05, .15, L=9, ag=2.2)
    g = smooth((u - .56) / .10); g > .02 and [setattr(fuchi((2.95, -3.22, .03), .72 + .55 * i + .5 * cl((u - .56) / .44), mat("mkh", "#FFD84A", .5, 3), .030 * g * (1 - cl((u - .56) / .44)) + .0005, 64), "name", f"wa{i}") for i in range(2)]; kam((2.35, -3.0, .1), 4.4, 50, -14)
def sima(n, q, y=-WL, z=.0, col="#4CE08A", x0=None, x1=None):
    """王牌のまわりの、光るふち"""
    if q <= .02: return
    x0 = (9 - 9) * PX - .17 if x0 is None else x0; x1 = (9 - 3) * PX + .17 if x1 is None else x1; m = mat("sm" + col, col, .5, 3.5); P = [(x0, y - .24), (x1, y - .24), (x1, y + .24), (x0, y + .24)]; [setattr(bou((*a, z + .03), (*b, z + .03), .030 * q, m), "name", f"{n}{i}") for i, (a, b) in enumerate(zip(P, P[1:] + P[:1]))]
def s_kiru(u=.7):
    """4＋5＝9 → 主役の山を、右はしから 1・2…9 と数える → 9つ目と10こ目の間が、すっと開く"""
    ba("ie", .62, 1.1); op = smooth((u - .84) / .11); yamas((), op); r = kam((0, -1.9, .2), 5.0, 44); korogaru((1.6, -3.8, 0), (-.42, -.45, 0), 4, u / .24, .62, .2, "sA", 4); korogaru((2.2, -3.8, 0), (.48, -.55, 0), 5, u / .26, .62, -.25, "sB", 7); moji("4＋5＝9", (0, .85, .3), .55, r, "wa", POP(u - .27, .05))
    t0, dt = .36, .049; n = min(9, int((u - t0) / dt) + 1) if u >= t0 else 0
    for i in range(1, n + 1): age = u - t0 - dt * (i - 1); w = 1 - smooth((age - dt * .8) / .05) if i < 9 else 1; x = (9 - i) * PX + (.26 * op if i <= 2 else 0); maru(str(i), (x, -WL - .16 - .22 * w, .50 + .10 * w), .112 + .13 * w, r, f"kz{i}", smooth(age / .03), "#E8722A" if i == 9 else "#177083")
    k = (u - t0) / dt; x = lerp(3.4, 8 * PX, smooth((u - .22) / .13)) if k < 0 else (9 - min(9, 1 + sum(smooth((k - i) / .6) for i in range(1, 9)))) * PX; ude(0, x + .1, -3.62 - 1.6 * smooth((u - .80) / .12), .26, "te", 1, .72, .12, L=12, ag=2.0)
    if op > .02: o = cyl(((9 - 9.5) * PX - .135, -WL, .95 + .06 * math.sin(u * 30)), .13 * op, .30, mat("yaO", "#FFD84A", .5, 1.5), 24, 0, .001); o.rotation_euler = (PI, 0, 0); o.name = "yaS"
def s_wan(u=.6):
    """切れ目のすぐ右の7列（14枚）だけが、光るふちで囲まれる → 取ろうとした手を、となりの手が止める"""
    ba("ie", .55, 1.0); g = smooth((u - .24) / .10); r = kam((.45, -2.35, .1), lerp(4.6, 4.2, u), 56, 12); a = .10 * smooth((u - .16) / .14)
    for p in POS:
        P = st(*p, WL, 1.0); T(DECK[p], (P[0] + V3((0, 0, a + .05 * math.sin(PI * cl((u - .28 - .04 * (9 - p[1])) / .12)) if p in WAN else 0)), P[1], P[2]), nm(p))
    sima("fu", g); [maru(str(k + 1), (k * PX, -WL + .0, .58 + a), .115, r, f"kz{k}", POP(u - .27 - .042 * k, .04), "#1F8A5A") for k in range(7)]; moji("王牌　7トン＝14枚", (.72, -WL + .72, .35), .36, r, "wn", POP(u - .42, .06), "#A8FFCB")
    k = smooth((u - .58) / .12) - .55 * smooth((u - .80) / .14); ude(0, 1.1, lerp(-5.2, -3.42, k), .55, "te", 1, .95, .1, L=10, ag=2.0); k2 = smooth((u - .66) / .12); ude(1, -3.25, lerp(-5.8, -1.95, k2), .72 - .06 * math.sin(PI * cl((u - .78) / .12)), "te1", -1, .95, -.1, L=10, ag=1.4)
def s_dora(u=.6):
    """王牌に寄る。切れ目から 1・2・3 → 3つ目の上が、くるっと表に"""
    ba("ie", .30, 1.15); f = cl((u - .32) / .24); yamas((), 1.0, f); r = kam((.42, -2.5, .22), lerp(2.7, 2.35, u), 44, -10); sima("fu", 1.0); [maru(str(k + 1), (k * PX, -WL - .36, .10), .105 + (.02 if k == 2 else 0), r, f"kz{k}", POP(u - .06 - .09 * k, .05), "#E8722A" if k == 2 else "#177083") for k in range(3)]
    g = smooth((u - .52) / .08); g > .02 and [setattr(bou(V3((2 * PX, -WL, .40)) + V3((math.cos(a), math.sin(a) * .8, .3)) * (.26 + .06 * g), V3((2 * PX, -WL, .40)) + V3((math.cos(a), math.sin(a) * .8, .3)) * (.30 + .14 * g), .011 * g, mat("hk", "#FFE27A", .5, 4)), "name", f"hk{i}") for i, a in enumerate([PI * (.08 + .84 * i / 6) for i in range(7)])]; moji("ドラ表示牌", (2 * PX, -WL + .60, .72), .23, r, "dr", POP(u - .56, .07), "#FFE27A")
    k = smooth((u - .20) / .12) - smooth((u - .56) / .14); ude(0, 2 * PX + .22, lerp(-4.4, -2.98, k), .62 + .16 * math.sin(PI * f), "te", 1, .55, .12, L=16, ag=5)
def s_rin(u=.6):
    """切れ目のはしの、上の1枚（嶺上牌）を、下の段の横へ下ろす → 下ろさなかった時: すけた牌が、ころげ落ちて表が見えてしまう"""
    ba("ie", .30, 1.1); q0 = cl((u - .26) / .27); v = smooth((u - .57) / .05) * (1 - smooth((u - .84) / .04)); q = q0 if u < .57 else 0 if u < .84 else cl((u - .84) / .12); yamas({(0, 9, 1)} if v > .02 else (), 1.0, 1.0, q); sima("fu", 1.0, x0=-PX - .30); r = kam((.15, -2.55, .18), 2.7, 32, -26); P = orosu(q)[0]; h = POP(u - .03, .05) * (1 - smooth((u - .26) / .05)); h > .02 and setattr(maru("！", (P.x, P.y - .1, .62), .11, r, "bk", h, "#E8722A"), "name", "bk")
    k = smooth((u - .14) / .10) - smooth((u - .54) / .12); ude(0, P.x + .10, lerp(-4.4, -2.93, k), P.z + .26, "te", 1, .55, .10, L=16, ag=5); moji("嶺上牌", (-PX * .6, -WL + .36, .50), .22, r, "rs", POP(u - .40, .06) * (1 - smooth((u - .53) / .04)), "#A8FFCB")
    t = cl((u - .61) / .17)
    if v > .02:      # もし下ろさなかったら（すけた赤い牌）
        A = st(0, 9, 1)[0]; e = smooth(t); z = lerp(A.z, TT / 2, t * t) + .22 * math.sin(PI * t); T("z7", (V3((A.x - .02, A.y - .72 * e, z)), PI + PI * e, 0), "yu2", 1.0); moji("下ろさないと…", (.15, -WL + .78, .50), .19, r, "ym", v, "#FF9C86")
        moji("×", (A.x - .02, A.y - 1.06, .22), .24, r, "bt", POP(u - .76, .05) * v, "#FF6A4A")
def haru(u, t0, dt, d, end=48, dora=1.0, op=1.0, kazu_=True, rot=None):
    """配牌の動き: かたまり b（4枚＝2トン）が、親 → 右 → 向かい → 左の順に、切れ目から時計回りに減る山から、手元へ"""
    got = set()
    for s in range(4):
        for n, p in enumerate(TORU[s]):
            b = (n // 4) * 4 + s if n < 12 else 12 + (0 if s == 0 else s) * .6; t = t0 + dt * b
            if n >= 12 and end <= 48: continue
            if u > t: got.add(p); N = 13 if s or end <= 48 else 14; T(DECK[p], mix(st(*p, WL, op), te_hai(s, n, N), (u - t) / d, .85), nm(p))
        if kazu_ and rot:
            c = sum(1 for r in range(3) if u > t0 + dt * (4 * r + s) + d * .8); t = t0 + dt * (4 * (c - 1) + s) + d * .8
            if c: maru(str(4 * c), W_(s, (0, -3.78, .55)), .42, rot, f"mk{s}_{c}", smooth((u - t) / .03) if c == 1 else 1, "#E8722A" if c == 3 else "#177083", hi=.25 * math.sin(PI * cl((u - t) / .08)))
    yamas(got, op, dora, 1.0)
def s_kubaru(u=.6):
    """真上。4枚のかたまりが、親 → 右 → 向かい → 左へ、ぽんぽんと渡る。丸の数字は手元の枚数 4 → 8 → 12"""
    ba("ie"); r = kam((0, 0, 0), 9.5, 90); haru(u, .05, .062, .15, rot=r); yajirushi(smooth(u / .28), 1.55, z=.30); moji("親", (0, -1.0, .2), .62, r, "oy", 1, "#FFE27A")
    for s in range(4):      # 手: 自分の番に、山の方へのびて、戻る
        k = sum(math.sin(PI * cl((u - .05 - .062 * (4 * q + s) + .03) / .20)) ** 2 for q in range(3)); ude(s, 1.7, lerp(-5.0, -3.9, min(1, k)), .75, f"te{s}", 1, 1.2, .1, L=9, ag=1.0)
def s_chon(u=.6):
    """山のかど（内がわの低い所から）。残りの3トンから、親が、1つ飛ばして上の2枚 → 子が1枚ずつ"""
    ba("ie", .36, 1.15); K = HIKU[48:53]; W5 = (0, 1, 2, 3, 0); t = (.40, .64, .72, .80, .49); r = kam((-2.05, 2.24, .34), 2.6, 32, 40); done = set(sum((TORU[s][:12] for s in range(4)), []))
    yamas(done | set(K), 1.0, 1.0, 1.0); [T(DECK[p], te_hai(s, n), nm(p)) for s in range(4) for n, p in enumerate(TORU[s][:12])]
    for n, (p, s, t0) in enumerate(zip(K, W5, t)):
        P = st(*p, WL, 1.0); q = cl((u - t0) / .30); a = cl((u - t0) / .09); up = .34 * smooth(a); v = cl((u - t0 - .07) / .26); D = W_(s, (0, -HY, .5)) - P[0]; pos = P[0] + V3((0, 0, up + 1.3 * v * v)) + D * (v * v); T(DECK[p], (pos, PI, P[2]), nm(p)); c = "#E8722A" if s == 0 else "#177083"; tp = p[2] == 1; ap = .05 + .045 * (0, 2, 3, 4, 1)[n]; rr = P[0] + W_(p[0], (0, .0, 0)); off = V3((0, 0, .30)) if tp else W_(p[0], (0, .30, .08)); k = POP(u - ap, .05) * (1 - smooth((v - .5) / .4)); maru("親" if s == 0 else "子", pos + off, .125 if tp else .105, r, f"fd{n}", k, c)
    for tx, x, t0 in (("チョン", (-2.80, 1.85, .98), .39), ("チョン", (-1.55, 2.55, .95), .48)): moji(tx, x, .20, r, f"ch{int(t0 * 100)}", POP(u - t0, .05) * (1 - smooth((u - .62) / .06)), "#FFE27A")
JUN_ = {s: sorted(TORU[s][:13], key=lambda p: ORD[DECK[p]]) for s in range(4)}; SUTE0 = JUN_[0][12]; HIKI0 = HIKU[52]      # 親の1枚目に捨てる牌
def ban(k): return (1 + k) % 4, HIKU[53 + k], (1 if (1 + k) % 4 == 0 else 0) + k // 4      # k 番目の「引いて捨てる」: 席・牌・河の何枚目
def kyoku(k, q=0.0, par=None, taosu=None, suteru=1.0, te_=range(4), rin=1.0, pr=None):
    """親が1枚捨てたあと、k 回「引いて捨てた」時の卓。q＝次の1回の進み（0〜1）・pr(i)＝i 番目の進み（速い時は、前の人が捨て終わる前に、次の人が引く）"""
    used = set(sum(TORU.values(), [])) | set(HIKU[53:53 + k]) | ({HIKU[53 + k]} if q > 0 and k < 69 else set()); yamas(used, 1.0, 1.0, rin, par=par)
    H0 = [p for p in sorted(JUN_[0] + [HIKI0], key=lambda p: ORD[DECK[p]]) if p != SUTE0]
    for s in te_: [T(DECK[p], te_hai(s, n), nm(p), par=par) for n, p in enumerate(H0 if s == 0 else JUN_[s])]
    T(DECK[SUTE0], mix(te_hai(0, 13.4), kawa(0, 0), suteru, .5), nm(SUTE0), par=par)
    for i in range(min(k + (1 if q > 0 else 0), 69)):
        s, p, n = ban(i)
        q_ = cl(pr(i)) if pr else q if i == k else 1
        if q_ >= 1: P = kawa(s, n)
        else: A, B, C = st(*p, WL, 1.0), te_hai(s, 13.6), kawa(s, n); P = mix(A, B, q_ / .48, .7) if q_ < .5 else mix(B, C, (q_ - .52) / .48, .45)
        T(DECK[p], P, nm(p), par=par)
def s_start(u=.5):
    """主役（親）の14枚から1枚が、河へ → 右どなりが、山から1枚引く"""
    ba("ie"); a = cl((u - .12) / .30); b = cl((u - .52) / .40) * .5; kyoku(0, b, suteru=a); r = kam((.35, -.55, 0), lerp(9.2, 8.8, u), 47, 6)
    k = smooth((u + .04) / .14); P = mix(te_hai(0, 13.4), kawa(0, 0), a, .5)[0]; j = smooth((u - .42) / .14); ude(0, P.x + .1 + j, P.y - .55 - 1.6 * j, P.z + .42, "te0", 1, 1.05, .1, L=10, ag=2.0); s, p, n = ban(0); Q = mix(st(*p, WL, 1.0), te_hai(1, 13.6), b / .45, .7)[0]; L = Rz(-PI / 2) @ Q; i = smooth((u - .34) / .18); ude(1, lerp(1.9, L.x, i), lerp(-4.7, L.y - .55, i), max(.6, L.z + .40), "te1", 1, 1.05, .1, L=10, ag=1.6)
    moji("親　14枚", (-.9, -HY - .95, .5), .40, r, "o14", 1 - smooth((u - .40) / .08), "#FFE27A"); moji("子　13枚", (2.75, -1.9, .95), .36, r, "k13", POP(u - .06, .06) * (1 - smooth((u - .5) / .08)))
_MT = [0.02]
for _k in range(26): _MT.append(_MT[-1] + max(.048, .115 * .86 ** _k))
def s_meguru(u=.5):
    """真上。引く → 捨てる が、反時計回りに4人をめぐる。だんだん速く"""
    ba("ie"); k = max(i for i, t in enumerate(_MT) if t <= max(u, .02)); q = cl((u - _MT[k]) / (_MT[k + 1] - _MT[k])); kyoku(k, max(q, .001), pr=lambda i: (u - _MT[i]) / max(.115, 1.0 * (_MT[i + 1] - _MT[i]))); r = kam((0, 0, 0), 9.5, 78)
    for s in range(4):
        X = V3((1.7, -4.3, .6))
        for i in range(max(0, k - 4), k + 4):
            if ban(i)[0] != s or i + 1 >= len(_MT): continue
            t = (u - _MT[i]) / (_MT[i + 1] - _MT[i]); w = math.sin(PI * cl((t + .9) / 3.4)) ** 2; X = X.lerp((Rz(-s * PI / 2) @ kawa(s, ban(i)[2])[0]) + V3((.1, -.60, .5)), w)
        ude(s, X.x, X.y, X.z, f"te{s}", 1, 1.0, .1, L=11, ag=1.4)
    yajirushi(smooth((u - .45) / .3), .82, "#FFD84A", z=.25)
AGARI = ("m2", "m3", "m4", "p4", "p5", "p6", "s6", "s7", "s8", "p7", "p8", "p9", "z7", "z7")      # 主役の、アガった形（3枚の組が4つ＋同じ2枚）
def s_owari(u=.5):
    """左の卓: 主役の手が、ぱたぱたと倒れる（アガリ）→ 右の卓: 引く牌がなくなり、王牌の14枚だけ → 引いて、2つならぶ"""
    e2 = add(bpy.data.objects.new("B", None)); D = 11.9; e1 = add(bpy.data.objects.new("A", None)); HB[0] = 60; ie(e1); HB[0] = 27.2
    for f in (lambda: box((D, 0, -.16), (8.6, 8.6, .32), _moku("kotatsu", "#8A5A34", "#5F3A20"), bev=.12), lambda: box((D, 0, -.62), (10.6, 10.6, .55), mat("futon2", "#2F5C8A", .95), bev=.24), lambda: box((D, 0, -2.15), (11.0, 11.6, 2.9), mat("futon2", "#2F5C8A", .95), bev=.8)): f()
    akari((1, 0, 0), 1.3, 1.0); kyoku(37, par=e1, te_=(1, 2, 3)); e2.location = (D, 0, 0)
    for n, c in enumerate(AGARI): a = PI / 2 * (1 - smooth((u - .05 - .008 * n) / .09)); x = (n - 6.5) * .245 + (.18 if n == 13 else 0); T(c, pose(0, x, -HY + .16 * math.cos(a), TL / 2 * math.sin(a) + TT / 2 * math.cos(a), a), f"ag{n}", par=e1)
    N = 63 + min(6, max(0, (u - .28) / .045)); k = min(68, int(N)); TAG[0] = "B"; kyoku(k, max(.001, min(1, N - k)), par=e2, pr=lambda i: (u - .28 - .045 * (i - 63)) / .27); TAG[0] = ""; x = lerp(0, D, smooth((u - .27) / .10)); g = smooth((u - .66) / .14); r = kam((lerp(x, D / 2 - .1, g), lerp(-1.2, -.2, max(g, x / D)), 0), lerp(lerp(6.6, 8.8, x / D), 23.0, g), lerp(50, 60, g))
    b = smooth((u - .04) / .12); [ude(0, sd * (1.3 + .5 * b), -4.0 - .5 * math.sin(PI * cl((u - .16) / .2)), .5 + .9 * math.sin(PI * cl((u - .14) / .2)), f"te{sd}", sd, 1.1, sd * .1, L=24, ag=4.4, par=e1) for sd in (-1, 1)]
    moji("アガリ", (0, lerp(.1, 4.9, g), 1.0), lerp(.62, 1.35, g), r, "ag", POP(u - .15, .06), "#FFE27A"); moji("引く牌がない", (D, lerp(.0, 4.9, g), 1.0), lerp(.80, 1.35, g), r, "nai", POP(u - .54, .06), "#A8E4FF")
def s_mata(u=.5):
    """早回し: 混ぜる ↔ 積む をくり返す間に、「親」の札が、席を2周する。障子の外は、夕方から夜へ"""  # 人（4人の姿勢がくずれていく）
    ba("ie", yoru=smooth(u)); c = min(1.999, u * 2); k = c % 1; w = smooth((k - .24) / .34) * (1 - (smooth((k - .74) / .26) if c < 1 else 0)); L = bara(c * 2.2)
    L0 = bara((int(c) + .44) * 2.2)      # 向きの、近い方の回り方は、1回ごとに先に決める（途中で変わると、牌がくるっと飛ぶ）
    for i, p in enumerate(POS): Q = st(*p); d = (Q[2] - L0[i][2] + PI) % TAU - PI; k_ = smooth(w); T(DECK[p], (L[i][0].lerp(Q[0], k_) + V3((0, 0, (.5 + .1 * (i % 3)) * math.sin(PI * w))), PI, L[i][2] + (L0[i][2] + d - L[i][2]) * k_), nm(p))
    n = max(0, (u - .28) / .085); n = min(7, n); m = int(n); f = smooth((n - m - .35) / .65); a = (m + f) * PI / 2 - PI / 2; P = V3((3.55 * math.cos(a), 3.55 * math.sin(a), .80 + .7 * math.sin(PI * f))); r = kam((0, .35, .2), 9.8, 50); maru("親", P, .60, r, "oya", 1.0, "#E8722A" if n < 3.7 else "#6A5AB0"); moji("1周目" if n < 3.7 else "2周目", (0, 4.0, 1.5), .62, r, "sh%d" % (n >= 3.7), POP(u - (.30 if n < 3.7 else .28 + .085 * 3.7), .06), "#FFE27A" if n < 3.7 else "#C9BCFF")
    for s in range(4): [ude(s, sd * 1.25 + .35 * math.cos(u * 45 * sd + s) * (1 - w), -2.7 - 1.9 * w + .3 * math.sin(u * 45 + s) * (1 - w), .6, f"te{s}{sd}", sd, 1.2, sd * .08, L=5.4 if s == 2 else 10, ag=1.2) for sd in (-1, 1)]
def s_tenbo(u=.5):
    """25,000点の点棒を、大きい順に: 赤10,000×1・黄5,000×2・青1,000×4・緑500×1・白100×5 → 青が1本、となりへ渡る"""
    ba("ie", .55, 1.1); r = kam((.08, .0, .1), 4.9, 66); K_ = KZ; y = 1.78; n = 0; box((0, 0, .03), (4.5, 4.35, .06), mat("bonT", "#1E4A46", .9), bev=.03)
    for i, v in enumerate((10000, 5000, 1000, 500, 100)):
        t = .05 + .125 * i; h = math.sin(PI * cl((u - t) / .16)); y0 = y
        for j in range(K_[v]):
            q = cl((u - t + .05 - .012 * j) / .10); m = smooth((u - .76) / .22) if v == 1000 and j == 3 else 0; bo(v, (.12 + 3.2 * m, y, .16 + 1.5 * (1 - smooth(q)) + .25 * h * .4 + .5 * math.sin(PI * min(1, m * 1.0))), 2.0 * max(.001, smooth(q * 3)), (0, 0, .10 * m), f=1.15).name = f"bo{v}_{j}"; m and ude(0, 1.0 + 3.2 * m, y - .75, .75 + .5 * math.sin(PI * m), "te", 1, .8, .2, L=12, ag=3); y -= .235
        ym = (y0 + y + .235) / 2; moji(f"{v:,}", (-1.62, ym, .2), .34, r, f"nv{v}", POP(u - t, .05) * (1 + .18 * h), "#FFFFFF"); moji(f"×{K_[v] - (1 if v == 1000 and u > .86 else 0)}", (1.62, ym, .2), .34, r, f"nk{v}", POP(u - t - .03, .05), "#FFE27A"); y -= .10
def s_jan(u=.7):
    """雀荘。混ぜようとした手が止まる → 4つの山が、いっせいに上がる → 「混ぜる」「積む」の札が倒れて、5枚に（家と同じ構図）"""
    ba("jan", kicha=None); yamas(z=lerp(-.44, 0, smooth((u - .42) / .20))); fudas(u, kieru=(0, 1), t1=.70, dt1=.09); r = kam((0, .55, .3), lerp(9.9, 9.6, u), 47); b = smooth((u - .38) / .16)
    [ude(0, sd * 1.35 + .30 * math.cos(u * 32 * sd) * (1 - smooth((u - .24) / .10)), lerp(-2.6, -5.1, b) + .28 * math.sin(u * 32) * (1 - smooth((u - .24) / .10)), .75, f"te{sd}", sd, 1.3, sd * .08, L=9) for sd in (-1, 1)]
def s_jan_dice(u=.6):
    """まん中のボタンを押す → すけたふたの中で、サイコロがはねる → 4＋5＝9"""
    S = .46; e = add(bpy.data.objects.new("heya", None)); jan(e, hane=cl((u - .33) / .33), kicha=None); akari((0, 1, 0), S, 1.1); yamas(); r = kam((0, .10, .0), lerp(3.7, 3.3, u), 52); point((0, -.1, .9), 14, "#FFF6E6", .2)
    k = smooth((u - .10) / .17); d = .07 * math.sin(PI * cl((u - .26) / .10)); b = smooth((u - .42) / .16); ude(0, .72, lerp(-3.4, -1.06, k) - 2.4 * b, .42 - d + .5 * b + .5 * (1 - k), "te", 1, .62, .05, pitch=.25, L=14, ag=4.2); g = smooth((u - .30) / .05) * (1 - smooth((u - .50) / .10)); g > .02 and setattr(fuchi((.66, -.66, .16), .12 + .25 * cl((u - .30) / .3), mat("btH", "#FFD84A", .5, 5), .02 * g, 40), "name", "bth")
    moji("4＋5＝9", (0, -.98, .5), .30, r, "wa", POP(u - .66, .05)); [fuda(i, (x, -1.50, .02), .50, cl((u - t) / .12)) for i, x, t in ((3, -.80, .58), (4, .80, .74))]
def s_jan_toru(u=.6):
    """家と同じ動きを、2倍の速さで: ドラをめくる → 4枚ずつ3周 → 親は2枚・子は1枚"""
    ba("jan"); r = kam((0, -.35, 0), lerp(9.3, 9.0, u), 57, -8); haru(u, .34, .034, .13, 53, dora=cl((u - .10) / .16), kazu_=False)
    k = smooth(u / .08) - smooth((u - .28) / .10); P = st(0, 7, 1)[0]; ude(0, P.x + .15, lerp(-4.7, P.y - .6, k), .75 + .2 * math.sin(PI * cl((u - .10) / .16)), "te0", 1, 1.0, .1, L=10, ag=2); g = smooth((u - .20) / .06); g > .02 and [setattr(fuchi((P.x, P.y, .40), .25 + .5 * cl((u - .20) / .35), mat("mkh", "#FFD84A", .5, 3), .03 * g * (1 - cl((u - .20) / .35)) + .0005, 48), "name", "wa0")]
    for s in (1, 2, 3): a = sum(math.sin(PI * cl((u - .34 - .034 * (4 * q + s) + .03) / .15)) ** 2 for q in range(4)); ude(s, 1.7, lerp(-5.0, -3.9, min(1, a)), .75, f"te{s}", 1, 1.15, .1, L=4.6 if s == 2 else 9, ag=1.0)
def s_jan_next(u=.5):
    """まん中が上がって、牌が全部、穴へ落ちる → 閉まる → ボタン → もう1組（背が青）の山が上がる"""
    e = add(bpy.data.objects.new("heya", None)); up = 1.35 * smooth(u / .08) * (1 - smooth((u - .37) / .07)); jan(e, ana_u=up); akari((0, 1, 0)); L = []; used = set(sum(TORU.values(), [])) | set(HIKU[53:93]); H0 = [p for p in sorted(JUN_[0] + [HIKI0], key=lambda p: ORD[DECK[p]]) if p != SUTE0]; Q = {p: st(*p, WL, 1.0) for p in POS if p not in used}; Q[0, 7, 1] = (Q[0, 7, 1][0], 0, 0); Q[0, 9, 1] = RIN(); [Q.__setitem__(p, te_hai(s, n)) for s in range(4) for n, p in enumerate(H0 if s == 0 else JUN_[s])]; Q[SUTE0] = kawa(0, 0); [Q.__setitem__(ban(i)[1], kawa(ban(i)[0], ban(i)[2])) for i in range(40)]
    for i, p in enumerate(POS):
        P = Q[p]; R = V3((P[0].x, P[0].y, 0)); d = R.length; rd = random.Random(700 + i); t = (u - .05 - .035 * d - .03 * rd.random()) / .16; j = rd.uniform(-.7, .7)
        if t >= 1: continue
        k = cl(t); f = R.normalized() * lerp(d, .55 + .3 * rd.random(), k ** 1.4); a = lerp(P[1], 0 if P[1] < 2 else PI, smooth(k * 3)); z = lerp(P[0].z, TT / 2, smooth(k * 3)) + .12 * (i % 3) * math.sin(PI * k) - .6 * smooth((k - .80) / .20); T(DECK[p], (V3((f.x, f.y, z)), a, P[2] + j * k), nm(p))
    z = smooth((u - .56) / .18); z > 0 and [T(ao(DECK[p]), st(*p, WL, 0, lerp(-.44, 0, z)), nm(p) + "b") for p in POS]; kam((0, -.2, 0), lerp(9.5, 9.1, u), 52, 10)
    k = smooth((u - .30) / .14) - smooth((u - .56) / .12); ude(0, .30, lerp(-5.0, -1.75, k), .62 - .10 * math.sin(PI * cl((u - .45) / .09)), "te", 1, 1.05, .08, L=10, ag=2.4)
    [ude(0, sd * 1.5, lerp(-3.7, -2.4, math.sin(PI * cl(u / .22))) - 1.4 * smooth((u - .16) / .12), .7, f"to{sd}", sd, 1.2, sd * .1, L=10, ag=1.6) for sd in (-1,)]
def s_jan_zuru(u=.5):
    """卓の面がすけて、中で牌がぐるぐる混ざるのが見える"""
    e = add(bpy.data.objects.new("heya", None)); jan(e, soko=-3.4, men_a=glass("tenG", "#DDF5EA", 1.0, .02)); akari((0, 1, 0), 1, 1.0); yamas(); cyl((0, 0, -3.0), 3.5, .3, mat("soko", "#22343A", .9), 96); [box(W_(s, (0, -3.7, -1.7)), (7.3, .1, 2.6), mat("sokoK", "#33505A", .9), (0, 0, s * PI / 2), 0) for s in (1, 2, 3)]
    d = TM.sara(96, 3); d.scale = (2.75,) * 3; d.location = (0, 0, -1.5); d.rotation_euler = (0, 0, u * 5.2); nazuke(d, "sara"); [[setattr(o, a, False) for a in ("visible_camera", "visible_transmission", "visible_glossy")] for o in [point((x, y, -.45), 90, "#FFF2D8", .4) for x, y in ((-2, -2), (2, -2), (2, 2), (-2, 2))]]; r = kam((0, -.25, -.2), lerp(9.0, 8.2, u), 58, lerp(-10, 6, u)); A = [u * 5.2 * .45 + .4 + i * .035 for i in range(45)]
def hyo(n, p, rot, w=3.0, q=1.0):
    """点数の表示（黒い板に、赤い数字。カメラを向く）"""
    if q <= .01: return
    e = add(bpy.data.objects.new("hyo", None)); box((0, 0, -.06), (w, w * .35, .12), mat("hy", "#11181B", .5), bev=.05, par=e).name = "hyban"; o = ji(f"{n:,}", (0, 0, .03), w * .27, "#FF5A3C", 5, (0, 0, 0)); o.parent = e; o.name = "hyji"; e.location = p; e.rotation_euler = rot; e.scale = (q,) * 3; return e
def bon(p, w, h, e=None):
    """点棒の箱（浅い引き出し）"""
    p = V3(p); m = mat("bonK", "#263239", .7); box(p, (w, h, .06), m, bev=.02); [box(p + V3((x, 0, .12)), (.06, h, .24), m, bev=.02) for x in (-w / 2, w / 2)]; [box(p + V3((0, y, .12)), (w, .06, .24), m, bev=.02) for y in (-h / 2, h / 2)]
SOKU = (0, -5.12, -.62)      # 席0の斜めの側面の、まん中
def ireru(w, L, u, t0, dt, d, bara_=0.0):
    """側面の点棒箱へ、1本ずつ入れる。L＝[(点数, しきり, 下から何本目)]。bara_＝向きのばらつき"""
    e = next(o for o in w.children_recursive if "tslpkt0" in o.name); rd = random.Random(31)
    for i, (v, a, n) in enumerate(L):
        x, y, r0, z0 = rd.uniform(-1, 1), rd.uniform(-1, 1), rd.uniform(-2, 2), rd.uniform(.13, .17); q = cl((u - t0 - dt * i) / d)
        if q > 0: p = TK.bou_iti(a, n) + V3((.003 * x * bara_, 0, .0062 * (i % 3) * bara_)); o = bo(v, p + V3((.05 * r0 * (1 - q), -.02 * (1 - q), z0 * (1 - q * q))), .078 * smooth(q * 5), (0, 0, .10 * y * bara_ + r0 * (1 - smooth(q))), f=1.2); o.parent = e; o.name = f"ib{i}"; [setattr(c, "name", f"ib{i}_{k}") for k, c in enumerate(list(o.children))]
irete = lambda L, u, t0, dt, d: sum(v for i, (v, a, n) in enumerate(L) if u >= t0 + dt * i + d)
def _narabe():
    n = [0] * 4; R = []
    for v, a in ((10000, 0), (5000, 0), (1000, 1), (500, 2), (100, 3)):
        for _ in range(KZ[v]): R.append((v, a, n[a])); n[a] += 1
    return R
NARABE = _narabe(); _rb = random.Random(5); _v = [v for v, a, n in NARABE]; _rb.shuffle(_v); BARA = [(v, i % 4, i // 4) for i, v in enumerate(_v)]; assert sum(_v) == 25000 == sum(v for v, a, n in NARABE)
def s_jan_ten(u=.6):
    """斜めの側面に寄る。点棒を、4つのしきりの箱へ入れると、すぐ上の表示が 0 → 25,000 に"""
    A = (u, .06, .046, .16); e = add(bpy.data.objects.new("heya", None)); HEYA["jan"](e, jibun=irete(NARABE, *A)); akari((0, 1, 0), .6, 1.0); w = next(o for o in e.children if o.name.endswith("waku")); bpy.context.view_layer.update(); ireru(w, NARABE, *A); kam(SOKU, lerp(4.7, 4.25, u), 45)
def s_shin(u=.6):
    """新しい雀荘。山と、4人の手牌13枚が、いっしょに上がる → ドラもくるっと表に → 札は「親」だけが残る（家・雀荘と同じ構図）"""
    ba("shin", kicha=None); z = smooth((u - .34) / .18); shin_hai(None, lerp(-.44, 0, z), cl((u - .68) / .14), te_z=lerp(-.46, 0, smooth((u - .40) / .18))); fudas(u, kieru=(2, 4, 5, 6), t1=.62, dt1=.05, tada=range(2, 7)); r = kam((0, .55, .3), lerp(9.9, 9.6, u), 47)
    [ude(0, sd * (1.4 + .5 * smooth((u - .5) / .2)), -4.5, .6 + 1.0 * smooth((u - .52) / .18) + .08 * math.sin(u * 25), f"te{sd}", sd, 1.3, sd * .08, L=9, ag=.8) for sd in (-1, 1)]; g = smooth((u - .78) / .06); P = st(0, 7, 1, WL, 1.0)[0] + V3((-.72, 0, 0)); g > .02 and setattr(fuchi((P.x, P.y, .42), .25 + .5 * cl((u - .78) / .22), mat("mkh", "#FFD84A", .5, 3), .035 * g * (1 - cl((u - .78) / .22)) + .0005, 48), "name", "wa0")
def s_rure(u=.6):
    """2つのボタンを同時に押す → 4人の前の「東」の光が、反時計回りにぐるぐる → だんだん遅く → 主役の前で止まる＝親"""
    e = add(bpy.data.objects.new("heya", None)); shin(e, kicha=0 if u > .72 else None); shin_hai(None); akari((0, 0, 1), .8, .85); r = kam((0, -.35, .1), 7.4, 66); t = cl((u - .34) / .36); pos = 16 * (1 - (1 - t) ** 2.4); on = smooth((u - .32) / .03)
    for s in range(4):
        d = abs((pos - s + 2) % 4 - 2); b = on * max(0, 1 - d) ** .8 if t < 1 else (1.0 if s == 0 else 0); b = b if t < 1 or s else .75 + .25 * math.cos(u * 40); n = int(b * 20); c = "#%02X%02X%02X" % tuple(int(lerp(a_, b_, n / 20)) for a_, b_ in zip((38, 48, 78), (255, 170, 40))); box(W_(s, (0, -1.70, .06)), (1.35, .72, .12), mat(f"lp{n}", c, .5, 3.2 * n / 20), (0, 0, s * PI / 2), .06).name = f"lamp{s}"; o = ji("東", W_(s, (0, -1.70, .13)), .56, "#1A1410" if n > 6 else "#8FA3D8", 0, (0, 0, s * PI / 2)); o.name = f"hg{s}"
    p = .10 * math.sin(PI * cl((u - .24) / .12)); b = smooth((u - .36) / .14); k = smooth(u / .18); [ude(0, sd * (.78 + 1.2 * (1 - k) + 1.6 * b), lerp(-3.6, -1.10, k) - 3.2 * b, .46 - p + .6 * (1 - k) + .5 * b, f"te{sd}", sd, .66, sd * .25, pitch=.25, L=14, ag=3.4) for sd in (-1, 1)]
    moji("親", (0, -3.35, .9), 1.0, r, "oy", POP(u - .74, .06), "#FFE27A")
def s_hiku(u=.5):
    """親（主役）が、山から1枚引いて → すぐに1枚切る"""
    ba("shin"); p = (0, 10, 1); a = cl((u - .08) / .36); b = cl((u - .54) / .32); shin_hai(skip=(p,)); X = st(*p, WL, 1.0); A = (X[0] + V3((-.72, 0, 0)), PI, 0); B, C = te_hai(0, 13.5), kawa(0, 0); P = mix(A, B, a, .6) if b <= 0 else mix(B, C, b, .5); T(DECK[p], P, nm(p)); r = kam((.1, -1.5, .1), lerp(7.6, 7.0, u), 40, 10)
    k = smooth((u + .05) / .12); j = smooth((u - .88) / .14); ude(0, P[0].x + .1, lerp(-4.6, P[0].y - .52, k) - 1.0 * j, P[0].z + .40, "te", 1, 1.0, .1, L=11, ag=2.2)
def s_ic(u=.7):
    """すけた点棒の中で、チップが光る → 汚れが付いても光る → 種類も向きもばらばらに入れても、表示は 25,000"""
    A = (u, .62, .016, .12); e = add(bpy.data.objects.new("heya", None)); HEYA["shin"](e, jibun=irete(BARA, *A)); akari((0, 0, 1), .6, 1.15); w = next(o for o in e.children if o.name.endswith("waku")); bpy.context.view_layer.update(); ireru(w, BARA, *A, 1.0); m = smooth((u - .56) / .10); kam(SOKU, lerp(4.5, 4.25, u), 45)
    if m < 1:      # 大きく見せる1本
        g = add(bpy.data.objects.new("ooki", None)); old = set(bpy.data.objects); b = bo(1000, (0, 0, 0), 3.2, (PI / 2, 0, 0), "suke"); nazuke(b, "ookiB"); TB.chip((0, 0, 0), 3.0, u > .24); q = smooth((u - .46) / .07); q > .02 and [setattr(tama((x, -.16, z), rr * q, mat("yogoI", "#8E5526", .95), (1.5, .16, .8)), "name", f"yg{i}") for i, (x, z, rr) in enumerate(((-1.2, .06, .10), (-.80, -.07, .07), (.70, .08, .08), (1.1, -.05, .11), (1.35, .06, .06)))]; u > .24 and TB.nami((0, .02, 0), (u - .24) * 1.6, 3, R=1.4)
        for o in [o for o in bpy.data.objects if o not in old and o.parent is None]: o.parent = g
        g.location = V3(SOKU) + V3((0, -.72, .75)) + V3((0, 0, .05 * math.sin(u * 12) + 1.6 * m)); g.rotation_euler = (-.78, 0, .08 * math.sin(u * 5)); g.scale = (max(.001, 1 - m),) * 3
def mini(n, p, k, u=0.0):
    """小さな部屋の台と、卓（家・雀荘・新しい雀荘。全自動卓は決まった形）"""
    e = add(bpy.data.objects.new("mini", None)); c = dict(ie=("tatami", "#B7B27A"), jan=("yukaJ", "#8C9A99"), shin=("yukaS", "#1A2138"))[n]; box((0, 0, -1.65), (12.0, 12.0, .5), mat(c[0], c[1], .95), bev=.1, par=e); q = add(bpy.data.objects.new("hai", None)); q.parent = e
    if n == "ie": box((0, 0, -.90), (11.0, 11.0, 1.1), mat("futon", "#A8382E", .95), bev=.2, par=e); box((0, 0, -.16), (8.6, 8.6, .32), _moku("kotatsu", "#8A5A34", "#5F3A20"), bev=.12, par=e); [T(DECK[POS[i]], P, f"mi{i}", par=q) for i, P in enumerate(bara(u * 3))]
    elif n == "jan": _taku(e, "#E9ECE8", "#17805A", "#0C4D36", None, (25000,) * 4); yamas(par=q)
    else: _taku(e, "#2B3240", "#1A8A62", "#0C4D36", "#39D6FF", (25000,) * 4); shin_hai(q)
    e.location = p; e.scale = (k,) * 3; e.rotation_euler = (.80, 0, 0); return e
def s_kazu(u=.9):
    """3つの部屋が上から順に出る。立っている札が 7枚 → 5枚 → 1枚"""
    akari((.4, .6, 0), 1.0, .9); room("#2C6F78", "#0E3640", .8); r = (PI / 2, 0, 0)
    for i, (n, t, ta, num) in enumerate((("ie", .02, (), 7), ("jan", .32, (0, 1), 5), ("shin", .56, (0, 1, 2, 4, 5, 6), 1))):
        q = smooth((u - t) / .10); z = 3.0 * (1 - i); 
        if q <= 0: continue
        mini(n, (-3.10 - 3 * (1 - q), 0, z + .2), .225, u); box((1.15 + 7 * (1 - q), .15, z - 1.0), (5.5, .9, .14), mat("tana" + n, dict(ie="#9A6432", jan="#DCE4DF", shin="#39508F")[n], .7), bev=.04)
        for k in range(7): fuda(k, (-1.22 + .735 * k + 7 * (1 - q) + .35 - .35, .10, z - .93), .70, 1.0, cl((u - t - .10 - .012 * k) / .10) * (k in ta))
        moji(f"{num}つ", (3.1 if i else 3.1, -.5, z + 1.02), .72, r, f"nn{i}", POP(u - t - (.12 if i == 0 else .20), .06), "#FFE27A")
    light((0, -9, 4), (0, 0, 0), 900, "#FFF4E2", 5); kam((0, 0, -.65), 9.8, 4, 0, d=30)
def s_nokoru(u=.6):
    """部屋は3つとも流れて変わるのに、手前の紙と、書く手だけは同じ。最後の1人の点数が「？」のまま"""  # 人（3つの部屋の主役が、頭をかく）
    p = smooth((u - .30) / .11) + smooth((u - .60) / .11); D = 14.0; HB[0] = D
    for i, n in enumerate(("ie", "jan", "shin")):
        x = (i - p) * D
        if abs(x) > 13: continue
        e = add(bpy.data.objects.new("h" + n, None)); HEYA[n](e, **({} if n == "ie" else dict(led=(32000, 28000, 22000, 18000)))); e.location = (x, 0, 0); yamas(set(HIKU[:100]), 1.0, 1.0, 1.0, par=e, seki=(1, 2, 3)); [T(DECK[ban(k)[1]], kawa(*ban(k)[::2]), nm(ban(k)[1]) + n, par=e) for k in range(40) if ban(k)[0] != 0]
    HB[0] = 27.2; akari(tuple(max(0, 1 - abs(i - p)) for i in range(3)), .85); e = add(bpy.data.objects.new("kami", None)); box((0, 0, 0), (4.3, 3.0, .04), mat("kami", "#FFFDF4", .9), bev=0, par=e); L = mat("keisen", "#7C98A0", .8); [box((0, y, .025), (4.0, .025, .01), L, bev=0, par=e) for y in (1.38, .69, 0, -.69, -1.38)]; [box((x, 0, .025), (.025, 2.76, .01), L, bev=0, par=e) for x in (-2, .1, 2)]; nazuke(e, "kami")
    for i, (a, b, t) in enumerate((("自分", "＋42", .06), ("右", "＋8", .16), ("向かい", "－18", .26), ("左", "？", .40))):
        y = 1.035 - .69 * i; o = ji(a, (-.95, y, .035), .44, "#1B3238", 0, (0, 0, 0)); o.parent = e; o.name = f"na{i}"; q = POP(u - t, .05)
        if q > .01: o = ji(b, (1.05, y, .035), .50 if i < 3 else .60, "#1B3238" if i < 3 else "#E0402F", 0, (0, 0, 0)); o.parent = e; o.name = f"te{i}"; o.scale = (q * (1 + (.12 * math.sin(u * 28) if i == 3 else 0)),) * 3
    e.location = (0, -2.75, .42); n = 1.035 - .69 * (smooth((u - .11) / .05) + smooth((u - .21) / .05) + smooth((u - .31) / .07)); w = math.sin(u * 95) * .05 * (1 - smooth((u - .40) / .05)); X = V3((1.62 + w, -2.75 + n - .10 + w * .6 + .10 * math.sin(u * 17) * smooth((u - .42) / .06), .48 + .30 * smooth((u - .42) / .06))); bou(X, X + V3((.42, -.50, .95)), .06, mat("enp", "#F0B21C", .5), .06).name = "enp1"; bou(X, X + V3((.05, -.06, .115)), .008, mat("enp2", "#2A2320", .6), .055).name = "enp2"; ude(0, X.x + .42, X.y - .62, X.z + .42, "teR", 1, .95, .15, L=11, ag=2.4); ude(0, -2.35, -4.15, .72, "teL", -1, .95, -.12, L=11, ag=1.6); kam((0, -2.0, .2), 7.4, 54)
#@@
SH = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_") and callable(v)}
if __name__ == "__main__": main(SH, {})

# -*- coding: utf-8 -*-
"""地図の場面（jansohen_hito.py が読む）。輪かくは本物: jansohen_chizu.json（Natural Earth 1:10m・パブリックドメイン。都道府県の境目つき）
  東京の古い地図（つくえに広げた紙・1924→1937→1942年）／日本の上を飛ぶ地図（1978年）／宇宙から見た夜の日本（2025年末）"""
import json as _js
from mathutils import geometry as _geo
CZ = _js.load(open(os.path.join(_D, "jansohen_chizu.json"), encoding="utf-8")); _CZM = {}
def ban(n, R, f, z0, z1, m, ms):
    """輪かく R（経度・緯度）を、厚みのある板に。f＝場所の直し方。1度だけ作る"""
    if n not in _CZM:
        V, F, MI = [], [], []
        for r in R:
            P = [f(*q) for q in r]; k = len(V); N = len(P); T_ = _geo.tessellate_polygon([[V3((x, y, 0)) for x, y in P]]); V += [(x, y, z1) for x, y in P] + [(x, y, z0) for x, y in P]
            for a, b, c in T_: o = (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[c][0] - P[a][0]); F.append((k + a, k + b, k + c) if o > 0 else (k + a, k + c, k + b)); MI.append(0)
            for i in range(N): F.append((k + i, k + (i + 1) % N, k + N + (i + 1) % N, k + N + i)); MI.append(1)
        me = bpy.data.meshes.new("cz" + n); me.from_pydata(V, [], F); me.materials.append(m); me.materials.append(ms); me.polygons.foreach_set("material_index", MI); me.use_fake_user = True; MESH0.add(me.name); _CZM[n] = me
    return add(bpy.data.objects.new("cz" + n, _CZM[n]))
def sen_(R, f, z, r, m, closed=False): return KG.sen([(*f(*q), z) for q in R], r, m, closed)
def yama_hako(n, B, m, C=None):
    """たくさんの小さな箱を、1つの網に。B＝(x, y, z の下, 幅, 奥行き, 高さ)"""
    B = np.array(B, float).reshape(-1, 6); n_ = len(B); c = np.array([(sx, sy, sz) for sz in (0, 1) for sx, sy in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]); V = (B[:, None, :3] + c[None] * B[:, None, 3:]).reshape(-1, 3); q = np.array([(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); F = (q[None] + 8 * np.arange(n_)[:, None, None]).reshape(-1, 4); me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(m); return add(bpy.data.objects.new(n, me))
# ---- 東京の古い地図 ----
TS_ = 2.75; TO = (139.71, 35.645); tf = lambda lo, la: ((lo - TO[0]) * .8127 * TS_, (la - TO[1]) * TS_); EKI = dict(東京=(139.767, 35.681), 品川=(139.739, 35.629), 渋谷=(139.7016, 35.658), 新宿=(139.7003, 35.690), 池袋=(139.711, 35.730), 田端=(139.761, 35.738), 上野=(139.777, 35.714))
LOOP = [EKI[k] for k in ("東京", "品川", "渋谷", "新宿", "池袋", "田端", "上野")]; MZ = .768
def loop_(q):
    """山手線の上の場所（0〜1 で1周）"""
    n = len(LOOP); x = (q % 1) * n; i = int(x); P = [V3((*tf(*LOOP[(i + d) % n]), 0)) for d in (-1, 0, 1, 2)]; t = x - i; return (P[1] * 2 + (P[2] - P[0]) * t + (P[0] * 2 - P[1] * 5 + P[2] * 4 - P[3]) * t * t + (P[1] * 3 - P[0] - P[2] * 3 + P[3]) * t ** 3) / 2
def _naka(x, y, R):
    c = False
    for (a, b), (d, e) in zip(R, R[1:] + R[:1]):
        if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a: c = not c
    return c
def mise2000():
    """2,000軒の場所（東京の陸の中だけ。まん中ほど多い。場所はイメージ）と、灯りがつく順・戦争で残る順"""
    if not hasattr(mise2000, "L"):
        rd = random.Random(1937); R = [r for n, r in CZ["kanto"] if n == "Tokyo"]; L = []; used = set(); cx, cy = 139.752, 35.695
        while len(L) < 2000:
            s = rd.choice((.045, .065, .095, .14)); lo, la = rd.gauss(cx, s * 1.1), rd.gauss(cy, s * .8)
            if not any(_naka(lo, la, r) for r in R) or la > 35.80: continue
            x, y = tf(lo, la); g = (round(x / .0100), round(y / .0100))
            if g in used: continue
            used.add(g); L.append((g[0] * .0100, g[1] * .0100, rd.random(), rd.random()))
        x0, y0 = tf(*EKI["東京"]); mise2000.L = sorted(L, key=lambda p: math.hypot(p[0] - x0, p[1] - y0) * (.55 + .9 * p[2])); J = list(range(2000)); rd.shuffle(J); mise2000.N = set(J[:230])
    return mise2000.L, mise2000.N
def tokyo(n, nokoru=None, t=0.0, kurai=0.0, nen="1937年", su=None, den=None, pop=1.0):
    """古い東京の地図。n＝灯りの数・nokoru＝この数まで、残る順に消す・den＝電車の場所"""
    kami = zara("czkami", "#E6D3A0", "#D2BB84", 7, .08); to = zara("czto", "#F6E9C2", "#EBDBAA", 7, .05); um = zara("czumi", "#8FA9A4", "#7E9A98", 5, .05); fu = nuri_("#8A6A3C", .8); z = MZ
    hako_((0, 0, .70), (2.6, 3.0, .08), ki_("#5A3420", "#33190D"), .05); hako_((0, 0, z - .016), (1.30, 1.66, .006), kami, 0); [hako_((s * .325, 0, z - .0128), (.004, 1.66, .0008), nuri_("#B59E68", .9), 0) for s in (-1, 1)]; hako_((0, 0, z - .0118), (1.28, 1.64, .002), um, 0)
    ban("kan", [r for k, r in CZ["kanto"] if k != "Tokyo"], tf, z - .012, z - .002, kami, fu); ban("tok", [r for k, r in CZ["kanto"] if k == "Tokyo"], tf, z - .012, z + .006, to, fu); mi = nuri_("#6E9098", .6)
    for R in ([(139.735, 35.785), (139.765, 35.752), (139.803, 35.735), (139.797, 35.708), (139.788, 35.685), (139.775, 35.655)], [(139.69, 35.800), (139.745, 35.784), (139.80, 35.752), (139.835, 35.715), (139.850, 35.680), (139.845, 35.648)], [(139.43, 35.662), (139.53, 35.632), (139.62, 35.608), (139.665, 35.585), (139.70, 35.552), (139.775, 35.535)]): sen_(R, tf, z + .0062, .0042, mi)
    ra = nuri_("#3A2A20", .6); KG.sen([tuple(loop_(q / 90) + V3((0, 0, z + .0075))) for q in range(90)], .0042, ra, True)
    for k in ("上野", "新宿", "渋谷", "品川"): x, y = tf(*EKI[k]); X.cyl((x, y, z + .011), .011, .008, nuri_("#B0301E", .5), 24); dx = -.062 if k in ("新宿", "渋谷", "品川") else .060; moji(k, (x + dx, y, z + .0095), .034, nuri_("#3A2418", .8), (0, 0, 0))
    L, N = mise2000(); B = []
    for i, (x, y, a, b) in enumerate(L):
        g = ease(max(0, min(1, (n - i) / 60))) if nokoru is None else (1.0 if i in N else 1 - ease(max(0, min(1, (b - nokoru) / .10))))
        if g > .02: B.append((x, y, z + .006, .0056 * g, .0056 * g, .009 * g + .002))
    yama_hako("akari2000", B, em("mado24", "#FFB63A", 1.9))
    if den is not None:
        p, p2 = loop_(den), loop_(den + .01); d = (p2 - p).normalized(); a = math.atan2(d.y, d.x); e = add(bpy.data.objects.new("yamate", None)); e.location = p + V3((0, 0, z + .010)); e.rotation_euler = (0, 0, a); hako_((0, 0, .012), (.060, .020, .018), nuri_("#7A3A22", .4), .2, par=e); hako_((0, 0, .023), (.056, .018, .006), nuri_("#4A4E50", .5), .3, par=e); [hako_((-.02 + .02 * q, 0, .014), (.012, .0212, .007), em("dmado", "#FFD080", 2.0), .1, par=e) for q in range(3)]
    C = V3((-.36, .70, z + .001)); hako_(C, (.50, .15, .004), nuri_("#F2E6C6", .8), .05); moji("大東京地図", C + V3((0, 0, .0035)), .080, nuri_("#5A2A1C", .8), (0, 0, 0))
    rk = nuri_("#5A2A1C", .8); K = V3((.50, .66, z)); KG.fuchi(K, .07, rk, .0025); [hako_(K, (.010, .13, .003), rk, .1, (0, 0, a)) for a in (0, math.pi / 2)]; moji("北", K + V3((0, .095, .002)), .036, rk, (0, 0, 0))
    tatefuda(nen, (-.16, -.40, z), .105, "#FFFFFF", "#7E2420", k=pop); su and tatefuda(su, (0, -.62, z), .150, "#FFF2C8", "#2E2018", k=pop)
def tatefuda(tx, p, s, c, c2, e=.35, k=1.0, tilt=-.50):
    """立てた木の札（数・年）。**地図の、灯りの無い所に立てる**"""
    if k < .05: return
    s *= k; w = sum(.55 if ch in "0123456789,約" and ch != "約" else 1 for ch in tx) * s * 1.02 + s * .5; h = s * 1.45; r = (math.pi / 2 + tilt, 0, 0); M = Matrix.Rotation(tilt, 3, "X"); q = V3(p) + V3((0, 0, h * .5 * math.cos(tilt))); o = hako_(q, (w, s * .14, h), nuri_(c2, .45, coat=.3), .25, (tilt, 0, 0)); moji(tx, q + M @ V3((0, -s * .085, 0)), s, em("fd" + c, c, e), r); return o
# ---- 1978年の日本 ----
JS_ = 1.0; JO = (137.0, 37.6); jf = lambda lo, la: ((lo - JO[0]) * .80 * JS_, (la - JO[1]) * JS_)
KEN = [("Hokkaidō", 141.5, 43.2, 5.4, 1.2), ("Aomori", 140.7, 40.7, 1.5, .4), ("Iwate", 141.2, 39.6, 1.4, .5), ("Miyagi", 140.9, 38.3, 2.0, .3), ("Akita", 140.3, 39.7, 1.2, .4), ("Yamagata", 140.2, 38.4, 1.2, .4), ("Fukushima", 140.2, 37.4, 2.0, .4), ("Ibaraki", 140.3, 36.2, 2.4, .3), ("Tochigi", 139.8, 36.6, 1.7, .3), ("Gunma", 139.1, 36.4, 1.8, .3), ("Saitama", 139.4, 35.95, 5.2, .25), ("Chiba", 140.1, 35.5, 4.5, .3), ("Tokyo", 139.7, 35.69, 0, .12), ("Kanagawa", 139.45, 35.42, 6.7, .2), ("Niigata", 138.9, 37.5, 2.4, .5), ("Toyama", 137.2, 36.65, 1.1, .2), ("Ishikawa", 136.7, 36.6, 1.1, .3), ("Fukui", 136.2, 35.9, .8, .2), ("Yamanashi", 138.6, 35.6, .8, .2), ("Nagano", 138.1, 36.3, 2.1, .4), ("Gifu", 136.9, 35.6, 1.9, .3), ("Shizuoka", 138.2, 35.0, 3.4, .35), ("Aichi", 137.1, 35.0, 6.1, .3), ("Mie", 136.4, 34.6, 1.7, .3), ("Shiga", 136.1, 35.1, 1.0, .2), ("Kyōto", 135.6, 35.1, 2.5, .25), ("Ōsaka", 135.52, 34.65, 8.4, .2), ("Hyōgo", 134.9, 34.95, 5.1, .35), ("Nara", 135.9, 34.3, 1.2, .2), ("Wakayama", 135.5, 33.9, 1.1, .25), ("Tottori", 133.9, 35.4, .6, .2), ("Shimane", 132.6, 35.0, .8, .3), ("Okayama", 133.8, 34.8, 1.8, .3), ("Hiroshima", 132.7, 34.55, 2.7, .3), ("Yamaguchi", 131.5, 34.2, 1.6, .3), ("Tokushima", 134.3, 33.9, .8, .2), ("Kagawa", 134.0, 34.2, 1.0, .15), ("Ehime", 132.8, 33.6, 1.5, .25), ("Kōchi", 133.3, 33.5, .8, .3), ("Fukuoka", 130.6, 33.5, 4.5, .25), ("Saga", 130.2, 33.25, .9, .15), ("Nagasaki", 129.95, 32.9, 1.6, .2), ("Kumamoto", 130.8, 32.7, 1.8, .3), ("Ōita", 131.4, 33.2, 1.2, .25), ("Miyazaki", 131.3, 32.2, 1.1, .3), ("Kagoshima", 130.5, 31.6, 1.8, .3)]
def nihon_mise():
    """362の看板（1つ＝約100軒）。東京は 9,541軒＝95。ほかは、およその人口で分けたイメージ"""
    if not hasattr(nihon_mise, "L"):
        rd = random.Random(36173); W_ = sum(k[3] for k in KEN); L = []; R = {}; [R.setdefault(n, []).append(r) for n, r in CZ["nihon"]]; US = []
        for n, lo, la, w, s in KEN:
            m = 95 if n == "Tokyo" else max(2, round(267 * w / W_)); c = 0; q = 0
            while c < m and q < 4000:
                q += 1; a, b = rd.gauss(lo, s * .75), rd.gauss(la, s * .55)
                if not any(_naka(a, b, r) for r in R.get(n, [])): continue
                x, y = jf(a, b); mn = .175 if n != "Tokyo" else .072
                if q < 3000 and any((x - u) ** 2 + (y - v) ** 2 < (mn * (1 if q < 1500 else .7)) ** 2 for u, v in US): continue
                US.append((x, y)); L.append((x, y, rd.random(), n == "Tokyo")); c += 1
        nihon_mise.L = L
    return nihon_mise.L
KBC = ("#E5533D", "#F2B632", "#2E9AC8", "#D8568A", "#4FAE6A")
def nihon78(q, t):
    """昼の海と、日本の模型。看板が、南西から北東へ、つぎつぎに立つ。q＝進み"""
    hako_((0, 0, -.10), (60, 60, .10), zara("umi78", "#2F8FB8", "#2678A0", 1.2, .25), 0); ban("nih", [r for _, r in CZ["nihon"]], jf, -.05, .10, zara("riku78", "#9CC47A", "#84B066", 2.0, .1), nuri_("#E9D9A8", .8)); ban("nihT", [r for k, r in CZ["nihon"] if k == "Tokyo" and max(a[1] for a in r) > 35], jf, .0, .125, nuri_("#F6C65A", .7), nuri_("#D9A23A", .7)); nm = nuri_("#BFE0EA", .5)
    for j, (x, y, a, to) in enumerate(nihon_mise()):
        d = (x + y * .9 + 7.2) / 14.5; g = (q - d * .80 - .10 * a) / .07
        if g <= 0: continue
        g = min(1, g); k = (1 + .35 * math.sin(math.pi * g)) * ease(g); h = (.25 if not to else .30 + .42 * a); c = KBC[j % 5]; e = add(bpy.data.objects.new(f"kb{j}", None)); e.location = (x, y, .10); e.scale = (k,) * 3; X.box((0, 0, h * .5), (.018, .018, h), nuri_("#4A4E50", .5), (0, 0, 0), 0, e); X.box((0, 0, h * .62 + .08), (.19, .045, .30), em("kban", c, .55), (0, 0, 0), .006, e); o = moji("雀", (0, -.025, h * .62 + .08), .15, em("kbj", "#FFFFFF", 1.2)); o.parent = e
# ---- 宇宙から見た、夜の日本 ----
ER = 30.0
def kyu(lo, la, h=0.0):
    a, b = math.radians(lo - 137.4), math.radians(la - 36.2); r = ER + h; return V3((r * math.sin(a) * math.cos(b), r * math.sin(b), r * math.cos(a) * math.cos(b) - ER))
def yoru_nihon(nokori, t):
    """地球の丸みの上の日本。看板1つ＝約100軒の灯り 362 → 64"""
    m = zara("riku25", "#34507A", "#2A436A", 1.5, .05); hk_ = nuri_("#6E8FBE", .8)
    if "yoru" not in _CZM:
        V, F = [], []
        for _, r in CZ["nihon"]:
            r2 = []
            for a, b in zip(r, r[1:] + r[:1]): r2.append(a)
            T_ = _geo.tessellate_polygon([[V3((x, y, 0)) for x, y in r2]]); k = len(V); V += [tuple(kyu(x, y, .035)) for x, y in r2]; F += [(k + a, k + b, k + c) if (r2[b][0] - r2[a][0]) * (r2[c][1] - r2[a][1]) - (r2[b][1] - r2[a][1]) * (r2[c][0] - r2[a][0]) > 0 else (k + a, k + c, k + b) for a, b, c in T_]
        me = bpy.data.meshes.new("czyoru"); me.from_pydata(V, [], F); me.materials.append(m); me.use_fake_user = True; MESH0.add(me.name); _CZM["yoru"] = me
    if "umi" not in _CZM:
        A, B_ = np.linspace(95, 180, 60), np.linspace(-5, 75, 56); me = bpy.data.meshes.new("czumi"); me.from_pydata([tuple(kyu(a, b, -.01)) for b in B_ for a in A], [], [(j * 60 + i, j * 60 + i + 1, (j + 1) * 60 + i + 1, (j + 1) * 60 + i) for j in range(55) for i in range(59)]); me.shade_smooth(); me.materials.append(zara("umi25", "#123058", "#0C2246", .9, .05)); me.use_fake_user = True; MESH0.add(me.name); _CZM["umi"] = me
    add(bpy.data.objects.new("czumi", _CZM["umi"])); add(bpy.data.objects.new("czyoru", _CZM["yoru"])); [KG.sen([tuple(kyu(x, y, .038)) for x, y in r], .0045, hk_, True) for _, r in CZ["nihon"] if len(r) > 60]
    L = nihon_mise(); J = sorted(range(len(L)), key=lambda i: L[i][2]); N = {i: k for k, i in enumerate(J)}; B = []; g_ = em("hikari25", "#FFC24A", 7)
    for i, (x, y, a, to) in enumerate(L):
        q = max(0, min(1, (nokori - N[i]) / 14))
        if q > .02: lo, la = x / .80 / JS_ + JO[0], y / JS_ + JO[1]; p = kyu(lo, la, .045); s = (.030 if to else .050) * q; B.append((p.x, p.y, p.z, s, s, s * .6))
    yama_hako("akari25", B, g_)

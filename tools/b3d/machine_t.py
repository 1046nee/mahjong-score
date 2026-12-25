# -*- coding: utf-8 -*-
"""「点数計算マシン」の**時刻と道**（Blender を読まない。3D の machine3d.py・物理の machine_sim.py・字と音の machine_clip.py が、同じ数字を使う）。
4つの玉＝4人の点数。左から 1位（赤）・2位（青）・3位（緑）・4位（金）。どの世界でも、この並びを変えない。
流れ: 夜の卓 → 牌の街 → 点棒の橋と滝 → 川の底（河底）→ 海の底（海底撈月）→ 花とウマ → オカの丘 → 合計の谷 → 点の銀河 → スマホ → 締め
計算: 45,000・30,000・17,000・8,000 →（30,000点を引く）+15.0・0.0・-13.0・-22.0 →（ウマ）+45.0・+10.0・-23.0・-52.0 →（オカ +20）+65.0 → 合計0
"""
import bisect, math
G = 17.0      # 重力（3Dの場面の単位。牌を大きく撮った時の、ゆっくりした落ち方）
PT = (45000, 30000, 17000, 8000); UMA = (30, 10, -10, -30); OKA = 20
S1 = tuple((p - 30000) / 1000 for p in PT); S2 = tuple(a + b for a, b in zip(S1, UMA)); S3 = tuple(a + (OKA if i == 0 else 0) for i, a in enumerate(S2)); assert abs(sum(S3)) < 1e-9
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def sg(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))
def mix(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b)) if hasattr(a, "__len__") else a + (b - a) * k
# ---------------- ドミノ（machine_sim.py が物理で計算する） ----------------
SCALE = 32.0; HT, WT, DT = .0352 * SCALE, .0264 * SCALE, .0187 * SCALE      # 牌: 高さ・幅・厚み
ORB_R = .19; RIM_Y, RIM_W, RIM_H = 14.25, .90, .30      # 卓のふち（おくの側）: 真ん中・幅・高さ
STICK = (13.30, 2.9, .30, 1.05)      # リーチ棒の壁: y・長さ・厚み・高さ
def _domino(n=14, y0=-2.9, y1=11.95):
    """Sの字の道に、同じ間で並べる。[(x, y, 向き), …]。向き0＝表が手前（-y）"""
    f = lambda s: (1.55 * math.sin(s * math.tau * .98 - .55) * (1 - .55 * s), y0 + (y1 - y0) * s); K = [f(k / 600) for k in range(601)]; L = [0.0]
    for a, b in zip(K, K[1:]): L.append(L[-1] + math.dist(a, b))
    P = []; j = 0
    for k in range(n):
        s = L[-1] * k / (n - 1)
        while j < 599 and L[j + 1] < s: j += 1
        q = (s - L[j]) / (L[j + 1] - L[j]); P.append((K[j][0] + (K[j + 1][0] - K[j][0]) * q, K[j][1] + (K[j + 1][1] - K[j][1]) * q))
    o = []
    for k, p in enumerate(P): a, b = P[max(0, k - 1)], P[min(n - 1, k + 1)]; o.append((*p, math.atan2(-(b[0] - a[0]), b[1] - a[1]) * (.55 if k == n - 1 else 1)))
    return o
DOMINO = _domino(); YAKU = ("m1", "m9", "p1", "p9", "s1", "s9", "z1", "z2", "z3", "z4", "z5", "z6", "z7", "z7")      # 倒れる順＝国士無双
DOM_SPEED = 1.80; T_HIT = 3.30      # 計算した動きを、1.8倍の速さで見せる → 3.30秒で玉に当たる
# ---------------- 場面の時刻 ----------------
TM = dict(taku=(0.0, 4.35), machi=(4.35, 9.55), taki=(9.55, 14.1), kawa=(14.1, 19.0), umi=(19.0, 25.4), hana=(25.4, 34.1), oka=(34.1, 38.6), goukei=(38.6, 43.6), ginga=(43.6, 51.6)); ORDER = list(TM); T_END = 51.6
def scene(t): return next((k for k in ORDER if TM[k][0] <= t < TM[k][1]), ORDER[-1])
# ---------------- 世界の置き場所（1本につながった、大きな1つの場所。y がおく・z が上） ----------------
ORG = dict(taku=(0, 0, 0), machi=(0, 20, -12.5), taki=(0, 47, -12.5), kawa=(0, 64, -25.6), umi=(0, 90, -38.0), hana=(0, 112, -20.4), oka=(0, 165, -20.0), goukei=(0, 190, -13.0), ginga=(0, 206, 6.0))
SEA = -21.0      # 水面の高さ（川も海も同じ）
R = ORB_R
def table(keys, t0, t1, hz=120):
    """速さの表 [(秒, 速さ), …] を足し合わせた、進んだ距離の関数"""
    n = int((t1 - t0) * hz) + 2; v = lambda t: next((mix(a[1], b[1], ease(sg(t, a[0], b[0]))) for a, b in zip(keys, keys[1:]) if t < b[0]), keys[-1][1]); D = [0.0]
    for k in range(1, n): D.append(D[-1] + v(t0 + (k - .5) / hz) / hz)
    def f(t): x = max(0.0, min(n - 1.001, (t - t0) * hz)); j = int(x); return D[j] + (D[j + 1] - D[j]) * (x - j)
    return f
def ball(p0, p1, T, u):
    """重力で飛ぶ道: p0 → p1 を T 秒で。u＝飛び出してからの秒"""
    k = u / T; return (p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k, p0[2] + ((p1[2] - p0[2] + G * T * T / 2) / T) * u - G * u * u / 2)
def herm(p0, v0, p1, v1, T, u):
    """速さをそろえてつなぐ、なめらかな道"""
    s = max(0.0, min(1.0, u / T)); a, b, c, d = 2 * s ** 3 - 3 * s * s + 1, (s ** 3 - 2 * s * s + s) * T, -2 * s ** 3 + 3 * s * s, (s ** 3 - s * s) * T; return tuple(a * x + b * y + c * z + d * w for x, y, z, w in zip(p0, v0, p1, v1))
def bounce(u, hs=((4.6, .54), (2.3, .27))):
    """着地してからのはずみ（高さ）。3回目の小さなはずみ（0.12秒＝3コマ）は、震えに見えるので付けない"""
    for v, T in hs:
        if u < T: return max(0.0, v * u - (2 * v / T) * u * u / 2)
        u -= T
    return 0.0
# ================= 玉の道 =================
LAG = (.95, .32, -.32, -.95)      # 1位が前、4位がうしろ
XR = tuple((i - 1.5) * .62 for i in range(4)); XC = tuple((i - 1.5) * .60 for i in range(4)); XB = tuple((i - 1.5) * 1.10 for i in range(4)); XL = tuple((i - 1.5) * 1.34 for i in range(4))      # 卓のふち・街の道・橋・ウマの道
T_EDGE = tuple(T_HIT + .20 + .05 * i for i in range(4)); FALL = 1.30; T_LAND = tuple(a + FALL for a in T_EDGE); ROAD = ORG["machi"][2]; Y0 = 19.6
_Y = table([(4.5, 5.5), (8.7, 5.5), (9.6, 4.6), (12.9, 5.0), (14, 5.0)], 4.5, 14.0)
def yg(t): return Y0 + _Y(t) - _Y(4.85)      # 街と橋を進む、群れの真ん中の y
Y_ROAD, Y_BR0, Y_BR1 = 46.0, 47.0, 62.0      # 道の終わり・橋の始まりと終わり
def lagy(i, t): return LAG[i] + .22 * math.sin(1.3 * t + i * 2.1)
def bridge_z(y): s = sg(y, Y_BR0, Y_BR1); return ORG["taki"][2] - 1.15 * math.sin(math.pi * s)      # 橋のたるみ
def _find(f, a, b):
    for _ in range(50):
        m = (a + b) / 2
        if f(m) > 0: b = m
        else: a = m
    return (a + b) / 2
T_OFF = tuple(_find(lambda t: yg(t) + lagy(i, t) - (Y_BR1 + .15), 10, 14.5) for i in range(4)); P_OFF = tuple((XB[i], Y_BR1 + .15, bridge_z(Y_BR1) + R) for i in range(4)); FALL2 = 1.14; P_IN = tuple((XB[i] * .95, Y_BR1 + .15 + 5.0 * FALL2, SEA) for i in range(4)); T_IN = tuple(a + FALL2 for a in T_OFF)      # 水に入る
def _road(i, t):
    y = yg(t) + lagy(i, t); k = ease(sg(y, 44.6, 47.2)); x = mix(XC[i] + .10 * math.sin(1.7 * t + i * 1.7), XB[i], k)
    if y < Y_ROAD: z = ROAD + R + bounce(t - T_LAND[i])
    elif y < Y_BR0 + .3: u = sg(y, Y_ROAD, Y_BR0 + .3); z = mix(ROAD, bridge_z(Y_BR0 + .3), u) + R + .55 * 4 * u * (1 - u)      # 道から橋へ、ひと跳び
    else: z = bridge_z(y) + R + .018 * (1 - math.cos((y - Y_BR0 - .3) * math.tau / 1.485))      # 板の上を、ゆっくり上下（約9コマで1回。板1枚ごとの「ことこと」は、4コマで1回になり、震えに見えた）。橋の終わりで、ちょうど0にもどる
    return x, y, z
ZC = -24.55; VK = 4.8      # 川の中を流れる高さ・流れの速さ
T_MOUTH = tuple(T_IN[i] + (90.0 - P_IN[i][1]) / VK for i in range(4))      # 川の口（海へ出る所）
def _river(i, t):
    u = t - T_IN[i]; k = 4.4; v0 = -G * FALL2 + 1.6; z = SEA + (v0 / k) * (1 - math.exp(-k * u)); z = z + (ZC - (SEA + v0 / k)) * ease(sg(u, .2, 1.6)) + .13 * math.sin(1.9 * t + i * 1.6) * sg(u, .5, 1.5); return P_IN[i][0] + .22 * math.sin(.9 * t + i * 2) * sg(u, 0, 1), P_IN[i][1] + VK * u, z
MOONX, MOONY = 0.0, 103.4; HOV = ((-1.75, 101.9, -30.6), (-.62, 102.4, -32.6), (.62, 102.4, -34.5), (1.75, 101.9, -36.2)); T_HOV = tuple(22.0 + .12 * i for i in range(4))      # 海の中で止まる所（点数が低いほど、深い）
Z_BED = -37.15; T_RISE, T_SURF = 22.15, 25.45; MR = 2.15; TILT = math.radians(58)      # 月: 上がり始め・水面に出る・半径・かたむき（0＝水平）
def moon(t):
    """海の底の月（一筒）の (場所, 大きさ)。底から上がって水面を破り、そのまま空へ昇って、本物の月になる"""
    s = sg(t, T_RISE, T_SURF); z = Z_BED + (SEA + .2 - Z_BED) * s ** 1.75
    if t <= T_SURF: return (MOONX, MOONY, z), 1.0
    v = (SEA + .2 - Z_BED) * 1.75 / (T_SURF - T_RISE); u = t - T_SURF; p = (MOONX, MOONY, SEA + .2 + v * u - .5 * v * u * u * .55)      # 水面から飛び出した勢いのまま上がり、左の空へよけて（カメラにぶつからない）、うしろの空の月になる
    q = _key(max(t, 25.9), MOONK); k = ease(sg(t, 25.75, 26.7)); return mix(p, q[:3], k), 1 + 4.2 * ease(sg(t, 26.6, 29.2))
MOONK = [(25.9, (-1.0, 104.2, -17.0)), (26.7, (-7.5, 105.5, -10.5)), (27.6, (-17.0, 101.0, -2.5)), (28.8, (-20.0, 78.0, 6.5)), (30.4, (-8.0, 52.0, 12.0)), (32.0, (-4.0, 48.0, 13.0)), (40.0, (-4.0, 48.0, 13.0))]
SLOT = tuple(math.radians(a) for a in (207, 246, 294, 333))
def slot(i, t): (x, y, z), s = moon(t); a = SLOT[i]; r = MR * 1.06; cx, cz = r * math.cos(a), r * math.sin(a); return (x + cx, y + cz * math.cos(TILT) - .34 * math.sin(TILT), z + cz * math.sin(TILT) + .34 * math.cos(TILT))      # 月のふちの、下がわ（すくう形）
def _hover(i, t): h = HOV[i]; return (h[0] + .10 * math.sin(1.1 * t + i), h[1], h[2] + .10 * math.sin(1.6 * t + i * 1.3))
T_PICK = tuple(_find(lambda t: slot(i, t)[2] - _hover(i, t)[2], T_RISE, T_SURF) for i in range(4))
def _sea(i, t):
    a = T_MOUTH[i]; p0 = _river(i, a); q = _hover(i, t); p = herm(p0, (0, VK, -.6), q, (0, 0, 0), T_HOV[i] - a, t - a) if t < T_HOV[i] else q; return mix(p, slot(i, t), ease(sg(t, T_PICK[i] - .20, T_PICK[i] + .16)))
# ---- ウマ ----
FIELD = ORG["hana"][2]; Y_ST = 113.2; T_JUMP = tuple(25.60 + .10 * (3 - i) for i in range(4)); T_FLY = 1.12; T_RIDE = tuple(a + T_FLY for a in T_JUMP); HS = .80; BACK = 1.52 * HS + R      # 背中までの高さ
_YH = table([(26.9, 0), (27.9, 4.9), (28.8, 5.5), (32.9, 5.6), (33.9, 5.2), (34.9, 0)], 26.9, 35.5); HLAG = (.9, .25, -.4, -1.05)
def yh(i, t): return Y_ST + HLAG[i] + (_YH(t) if t > 26.9 else 0)      # ウマの y
Y_UMA0, Y_UMA1 = 125.0, 137.0; Y_GATE = 124.0; HURD = (119.4, 139.5)      # 坂の始まりと終わり・ウマの門・ハードル（花牌）
def lane_z(i, y): return FIELD + UMA[i] / 10 * ease(sg(y, Y_UMA0, Y_UMA1))      # +30 → 3.0上・-30 → 3.0下（本当の比で）
def hop_h(y, h=1.15, w=1.85): return sum(h * max(0.0, 1 - ((y - c) / w) ** 2) ** 2 for c in HURD)      # 飛びこえる高さ（踏み切りと着地は、かたむきが急に変わらない形）
HILL = (0.0, 164.2, -11.6); HR = 6.2
def hillz(x, y): return HILL[2] - HR * .92 + HR * .92 * math.sqrt(max(0.0, 1 - ((x - HILL[0]) / (HR * 1.05)) ** 2 - ((y - HILL[1]) / HR) ** 2))      # オカの丘の高さ
STAND = (None, (-1.60, 160.9), (1.60, 160.7), (.0, 159.9)); CTH = (0, -.30, .30, 0.0); T_LEAP = (99, 34.78, 34.92, 35.06); T_LP = 1.12      # 1位の玉を追って、2〜4位のウマが丘の中ほどへ跳び、見上げる
def horse(i, t):
    """(x, y, z, 駆け足の位相, 前後のかたむき, 走る強さ)"""
    if i and t >= T_LEAP[i]:
        a = horse(i, T_LEAP[i] - 1e-4); sx, sy = STAND[i]; b = (sx, sy, hillz(sx, sy) - .03); u = t - T_LEAP[i]
        if u < T_LP: q = ball(a[:3], b, T_LP, u); v = (b[2] - a[2] + G * T_LP * T_LP / 2) / T_LP - G * u; s = math.sin(math.pi * u / T_LP); return (*q, a[3] + 5.5 * u, .055 * v * s, .30 + .70 * s)
        return (*b, 1.7 * t, .10, .10)
    y = yh(i, t); v = (yh(i, t + .02) - yh(i, t - .02)) / .04; k = sg(v, 0, 5); f = lambda q: lane_z(i, q) + hop_h(q); z = f(y); p = math.atan2(f(y + .3) - f(y - .3), .6) * k; ph = (y - Y_ST) / 2.35 * math.tau; return XL[i], y, z + .09 * k * abs(math.sin(ph / 2)), ph, p, k
T_GATE = tuple(_find(lambda t: yh(i, t) - Y_GATE, 27, 34) for i in range(4))
T_UMA = tuple(30.60 + .16 * i for i in range(4))      # 玉の数字に、ウマの点が足される時（門の所は、カメラが真横で4頭が重なる。前へ回って、段の高さのちがいが見えてから）
def _ride(i, t):
    x, y, z, ph, p, k = horse(i, t); return x, y - .02 - .5 * math.sin(p) * .4, z + BACK + .05 * k * abs(math.sin(ph / 2 + .6))
# ---- オカ ----
T_OKA = 34.35; T_UP = 1.45; T_TOP = T_OKA + T_UP; T_LIGHT = 36.35      # 赤い玉が、ウマの背から丘の上へ・光が降る
# ---- てんびん ----
PIV = (0.0, 193.0, -8.9); ARM = 2.05; DROP = 3.05; T_WIND = (38.55, 38.75, 38.95, 39.15); T_PAN = (40.15, 40.65, 41.15, 41.65); WGT = (65, 10, 23, 52); SIDE = (-1, -1, 1, 1); IN = (-.50, .50, -.50, .50)
def _balance():
    """てんびんの傾き（左が下がると＋）。点数の重さで、皿が上下する"""
    hz = 120; a, w, O = 0.0, 0.0, []
    for k in range(int((44.5 - 40.0) * hz)):
        t = 40.0 + k / hz; m = sum(WGT[i] * -SIDE[i] for i in range(4) if t > T_PAN[i]) / 65; w += (m * 7.5 - a * 22 - w * 3.0) / hz; a += w / hz; O.append(a)
    return O
_BAL = _balance()
def tilt(t): k = int((t - 40.0) * 120); return 0.0 if k < 0 else _BAL[min(k, len(_BAL) - 1)] * (1 - ease(sg(t, 43.0, 43.8)))
def pan(side, t): a = tilt(t); s = -1 if side < 0 else 1; return (PIV[0] + s * ARM * math.cos(a), PIV[1], PIV[2] + (a if s > 0 else -a) * ARM - DROP)
def _onpan(i, t): p = pan(SIDE[i], t); return p[0] + IN[i], p[1] - .30, p[2] + .10 + R
# ---- 銀河 ----
GC = ORG["ginga"]; T_LIFT = tuple(43.45 + .07 * i for i in range(4)); T_GO = (46.05, 46.75, 47.45, 48.10)      # 皿からうず巻きへ・1つずつ、スマホへ入る
def _swirl(i, t): a = i * math.tau / 4 + 1.0 + 1.35 * (t - 44); r = 4.6 - 1.6 * ease(sg(t, 44.6, 46.4)); c, s = math.cos(a) * r, math.sin(a) * r; return GC[0] + c, GC[1] - .4 + s * math.cos(1.02), GC[2] + s * math.sin(1.02)
def orb(i, t):
    """玉 i の、t 秒の場所"""
    if t < T_HIT + .02 * i: return XR[i], RIM_Y, RIM_H + R
    if t < T_EDGE[i]: u = sg(t, T_HIT + .02 * i, T_EDGE[i]); return XR[i], RIM_Y + .52 * u * (.45 + .55 * u), RIM_H + R
    if t < T_LAND[i]: y1 = yg(T_LAND[i]) + lagy(i, T_LAND[i]); return ball((XR[i], RIM_Y + .52, RIM_H + R), (XC[i] + .10 * math.sin(1.7 * T_LAND[i] + i * 1.7), y1, ROAD + R), FALL, t - T_EDGE[i])
    if t < T_OFF[i]: return _road(i, t)
    if t < T_IN[i]: return ball(P_OFF[i], P_IN[i], FALL2, t - T_OFF[i])
    if t < T_MOUTH[i]: return _river(i, t)
    if t < T_JUMP[i]: return _sea(i, t)
    if t < T_RIDE[i]: return ball(slot(i, T_JUMP[i]), _ride(i, T_RIDE[i]), T_FLY, t - T_JUMP[i])
    if i == 0 and t >= T_OKA:
        if t < T_TOP: return ball(_ride(0, T_OKA), (HILL[0], HILL[1], HILL[2] + R), T_UP, t - T_OKA)
        if t < T_WIND[0]: return HILL[0], HILL[1], HILL[2] + R + bounce(t - T_TOP) * .8 + .55 * ease(sg(t, T_LIGHT, T_LIGHT + .8)) + .06 * math.sin(2.2 * t) * sg(t, T_LIGHT, T_LIGHT + 1)
    if t < T_WIND[i]: return _ride(i, t)
    if t < T_PAN[i]:      # 花びらの風に乗って、皿へ
        p0 = orb(i, T_WIND[i] - 1e-4); p1 = _onpan(i, T_PAN[i]); T = T_PAN[i] - T_WIND[i]; u = t - T_WIND[i]; p = herm(p0, (0, 6, 9), p1, (0, 9, -7), T, u); k = math.sin(math.pi * u / T); return p[0] + .9 * k * math.sin(4.2 * u + i * 1.57), p[1], p[2] + .5 * k * math.cos(4.2 * u + i * 1.57)
    if t < T_LIFT[i]: x, y, z = _onpan(i, t); return x, y, z + bounce(t - T_PAN[i], ((1.9, .22), (.8, .1)))
    k = ease(sg(t, T_LIFT[i], T_LIFT[i] + 1.9)); a = _onpan(i, T_LIFT[i]); b = _swirl(i, t); p = mix(a, b, k); q = ease(sg(t, T_GO[i] - .55, T_GO[i])); return mix((p[0], p[1], p[2] + 1.6 * math.sin(math.pi * k)), (GC[0], GC[1] - 1.2, GC[2]), q)
def orb_on(i, t): return t < T_GO[i]
def num(i, t):
    """玉の上に出す数字（字, 変わってからの秒）。変わる時は、途中の数を数える"""
    def cnt(a, b, u): v = a + (b - a) * ease(u / .55); return f"{v:+.1f}" if abs(round(v, 1)) > .04 else "0.0"
    if t < T_HIT: return "", 9
    if t < T_DIV[i]: return f"{PT[i]:,}", t - T_HIT
    g = [(T_DIV[i], None, S1[i]), (T_UMA[i], S1[i], S2[i])] + ([(T_LIGHT + .35, S2[0], S3[0])] if i == 0 else []); j = max(k for k, x in enumerate(g) if t >= x[0]); u = t - g[j][0]
    if j == 0: v = PT[i] - 30000 * ease(u / .55); return (f"{v:,.0f}" if u < .55 else cnt(S1[i], S1[i], 9)), u
    return cnt(g[j][1], g[j][2], u), u
Y_DIV = 76.5; T_DIV = tuple(T_IN[i] + (Y_DIV - P_IN[i][1]) / VK for i in range(4))      # 川の門（30,000点を引く）
# ================= カメラ =================
W_ = [(0, (1, 1, 1, 1)), (34.2, (1, 1, 1, 1)), (35.0, (1, .06, .06, .06)), (38.3, (1, .06, .06, .06)), (39.6, (1, 1, 1, 1)), (99, (1, 1, 1, 1))]
def _key(t, K):
    """時刻ごとの値を、なめらかにつなぐ（傾きは前後から決め、行きすぎない）"""
    T = [k[0] for k in K]; j = max(0, min(len(K) - 2, bisect.bisect_right(T, t) - 1)); h = T[j + 1] - T[j]; s = max(0.0, min(1.0, (t - T[j]) / h)); o = []
    for c in range(len(K[0][1])):
        v = lambda n: K[n][1][c]; d = lambda n: (v(n + 1) - v(n)) / (T[n + 1] - T[n])
        def m(n):
            if n == 0 or n == len(K) - 1: return 0.0
            a, b = d(n - 1), d(n); return 0.0 if a * b <= 0 else 2 * a * b / (a + b)
        o.append((2 * s ** 3 - 3 * s * s + 1) * v(j) + (s ** 3 - 2 * s * s + s) * h * m(j) + (-2 * s ** 3 + 3 * s * s) * v(j + 1) + (s ** 3 - s * s) * h * m(j + 1))
    return o
def _raw(t):
    if t < T_HIT: return front(t)
    w = _key(t, W_); s = sum(w); P = [orb(i, t) for i in range(4)]; return tuple(sum(w[i] * P[i][c] for i in range(4)) / s for c in range(3))
def front(t):
    """ドミノの、今たおれている所。t=0 は1枚目・T_HIT で玉"""
    k = min(1.0, t / T_HIT); y = -2.9 + (RIM_Y + 2.9) * k; a = min(range(14), key=lambda n: abs(DOMINO[n][1] - y)); return DOMINO[a][0] * (1 - ease(sg(k, .8, 1))), y, .5
_F = [_raw(k / 30 - 1.0 if k > 30 else 0.0) for k in range(int(53 * 30))]
def _smooth(F, s=7.0):
    r = int(3 * s); w = [math.exp(-(q / s) ** 2 / 2) for q in range(-r, r + 1)]; W = sum(w); n = len(F); return [tuple(sum(w[q + r] * F[max(0, min(n - 1, k + q))][c] for q in range(-r, r + 1)) / W for c in range(3)) for k in range(n)]
_F = _smooth(_F)
def focus(t): x = max(0.0, min(len(_F) - 1.001, (t + 1.0) * 30)); j = int(x); return mix(_F[j], _F[j + 1], x - j)
#       秒,  カメラ（追う所からの ずれ x, y, z）, 見る所（同じく）, レンズ
CAMK = [(0.0, (1.0, -3.9, 2.1, -.15, .5, .0, 33)), (1.3, (.3, -4.9, 3.6, 0, 1.0, -.2, 33)), (2.6, (-.5, -5.8, 4.3, 0, 1.6, -.4, 33)), (3.4, (0, -5.4, 3.6, 0, 1.2, -.6, 32)), (4.1, (0, -2.6, 6.2, 0, 1.7, -4.0, 28)), (4.9, (.2, -4.8, 4.6, 0, 2.6, -.6, 29)),
        (6.2, (.9, -6.3, 1.7, 0, 3.4, .9, 30)), (7.6, (-.8, -5.9, 1.25, 0, 4.0, 1.7, 29)), (9.2, (0, -7.0, 3.0, 0, 2.6, .2, 31)), (10.4, (.5, -7.6, 4.3, 0, 1.6, -.1, 32)), (12.2, (-.7, -7.2, 3.6, 0, 1.4, 0, 32)), (13.3, (0, -4.4, 6.4, 0, 1.2, -3.0, 28)), (14.4, (0, -5.4, 2.9, 0, 2.0, -.5, 28)),
        (15.6, (1.4, -6.8, 1.55, 0, 2.2, .15, 31)), (17.4, (-1.7, -6.6, 1.1, 0, 2.4, .5, 31)), (18.9, (0, -7.6, 2.4, 0, 2.2, -.6, 30)), (20.6, (1.2, -9.2, 3.2, 0, 1.4, -1.6, 30)), (22.2, (0, -9.8, 1.2, 0, 1.0, -.9, 30)), (23.8, (-.5, -9.0, -2.2, 0, .6, 1.4, 30)), (25.2, (0, -8.4, -2.6, 0, .6, 1.8, 29)),
        (26.2, (.6, -9.6, 3.6, 0, 2.6, .2, 30)), (27.4, (1.2, -8.6, 4.4, 0, 2.4, .2, 30)), (28.8, (5.9, -6.2, 3.7, .2, .9, .4, 31)), (29.9, (7.4, .6, 3.2, 0, .2, .6, 31)), (31.0, (4.9, 7.4, 3.1, 0, -.3, .6, 32)), (32.2, (3.4, 9.0, 3.0, 0, -.5, .5, 32)), (33.6, (6.2, .6, 3.4, 0, .5, .8, 31)), (34.6, (2.4, -7.4, 2.6, 0, 1.5, 1.6, 31)),
        (35.9, (.5, -11.2, 1.5, 0, 0, .35, 33)), (37.6, (-.7, -10.8, 1.2, 0, 0, .5, 34)), (39.2, (0, -9.4, 3.0, 0, 2.6, .2, 30)), (40.6, (.7, -9.8, 2.0, 0, .4, 1.5, 31)), (42.6, (-.4, -9.9, 1.6, 0, .2, 1.9, 31)), (43.8, (0, -9.6, .6, 0, .6, 3.0, 30)), (45.4, (0, -9.8, .9, 0, .2, .2, 31)), (51.6, (0, -9.0, .5, 0, 0, .1, 31))]
CAMK = [(t, v) for t, v in CAMK]
def bed(x, y): c = -25.72 + .10 * max(0, abs(x) - 3.1) ** 2 + .10 * math.sin(x * 1.3 + y * .7) * math.sin(y * .9); c = min(c, SEA + .9); return mix(c, -38.0 + .012 * x * x + .25 * math.sin(x * .5) * math.sin(y * .45), ease(sg(y + .8 * math.sin(x * .4), 89.6, 97.5)))      # 川の底・海の底の高さ
def gz(x, y): d = max(0.0, abs(x) - 2.70); z = lane_z(0 if x < 0 else 3, y) + .10 * d + .35 * math.sin(d * .9) * math.sin(y * .45 + (x > 0)) * min(1, d); return mix(SEA - 1.6, z, ease(sg(y, 109.4, 111.7)))      # 花の道の、両がわの野原の高さ
def _floor(p, t):
    """カメラが、地面にもぐらない高さ"""
    x, y, z = p; g = max(bed(x, y), bed(x, y + 1.2)) + 1.45 if 14.6 < t < 25.0 else gz(x, y) + 1.1 if 26.2 < t < 34.6 else -99; d = z - g; return (x, y, z if d > 1.2 else g + 1.2 * math.exp((d - 1.2) / 1.2))      # 近づくほど、なめらかに止まる
def _cam0(t, k=1.0): f = focus(t); v = _key(t, CAMK); return _floor(tuple(f[c] + v[c] * k for c in range(3)), t), tuple(f[c] + v[c + 3] * k for c in range(3)), v[6]
FREE = ((0, 3.3), (13.0, 14.6), (33.9, 40.0), (43.7, 99))      # 玉がそろって映らなくてよい時間
def _fit():
    """玉4つと数字が、端の内がわ（x .16〜.84・y .17〜.80）に入るまで、カメラを下げる量。ゆっくり変わるように、ならす"""
    K = []
    for n in range(int(53 * 10)):
        t = n / 10; k = 1.0
        if not any(a <= t < b for a, b in FREE):
            while k < 2.2:
                c = _cam0(t, k); P = [project(orb(i, t), t, c) for i in range(4) if orb_on(i, t)]
                if all(.16 < x < .84 and .17 < y < .80 and z > 1 for x, y, z in P): break
                k += .04
        K.append(k)
    K = [max(K[max(0, n - 5):n + 6]) for n in range(len(K))]; r = 12; w = [math.exp(-(q / 5) ** 2 / 2) for q in range(-r, r + 1)]; return [sum(w[q + r] * K[max(0, min(len(K) - 1, n + q))] for q in range(-r, r + 1)) / sum(w) for n in range(len(K))]
_K = None
def camera(t):
    global _K
    if _K is None: _K = _fit()
    x = max(0.0, min(len(_K) - 1.001, t * 10)); j = int(x); return _cam0(t, mix(_K[j], _K[j + 1], x - j))
def project(p, t, cam=None):
    """画面の場所（0〜1。x 右・y 下）と、おくゆき。縦長 9:16・センサー36mm が高さ"""
    L, A, lens = cam or camera(t); f = [a - b for a, b in zip(A, L)]; n = math.sqrt(sum(c * c for c in f)); f = [c / n for c in f]; r = (f[1], -f[0], 0.0); m = math.hypot(*r[:2]); r = (r[0] / m, r[1] / m, 0.0); u = (r[1] * f[2] - 0, -r[0] * f[2], r[0] * f[1] - r[1] * f[0]); u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]); d = [a - b for a, b in zip(p, L)]; z = sum(a * b for a, b in zip(d, f)); X = sum(a * b for a, b in zip(d, r)); Y = sum(a * b for a, b in zip(d, u)); k = lens / 36 / max(z, .01); return .5 + X * k * 16 / 9, .5 - Y * k, z
T_DIVE = _find(lambda t: SEA - camera(t)[0][2], 13.4, 15.2); T_OUT = _find(lambda t: camera(t)[0][2] - SEA, 24.6, 26.8)      # カメラが水に入る・水から出る瞬間（空の色と、出す世界を、ここで切りかえる）
if __name__ == "__main__":
    print("カメラが水に入る", round(T_DIVE, 3), "出る", round(T_OUT, 3))
    print("牌の間", round(math.dist(DOMINO[0][:2], DOMINO[1][:2]), 2)); f = lambda L: [round(x, 2) for x in L]; print("落ちる", f(T_EDGE), "着く", f(T_LAND), "橋の終わり", f(T_OFF), "水に入る", f(T_IN), "引く門", f(T_DIV), "川の口", f(T_MOUTH)); print("月が拾う", f(T_PICK), "背に乗る", f(T_RIDE), "ウマの門", f(T_GATE), "丘", round(T_TOP, 2)); print("てんびんの最大", round(max(_BAL), 2), round(min(_BAL), 2))
    bad = []; V = []
    for i in range(4):
        p = orb(i, 0)
        for k in range(1, int(T_GO[i] * 60)):
            q = orb(i, k / 60); v = math.dist(p, q) * 60; V.append(v); p = q
            if v > 24: bad.append((i, round(k / 60, 2), round(v)))
    print("玉が飛ぶ所（秒速24より速い）:", bad[:12] or "なし", "・いちばん速い", round(max(V), 1)); out = []; cp = camera(0)[0]; mv = []
    for k in range(int(T_END * 15)):
        t = k / 15; c = camera(t); s = math.dist(c[0], cp) * 15; cp = c[0]; mv.append((round(s, 1), round(t, 1)))
        for i in range(4):
            if t > T_HIT and orb_on(i, t):
                x, y, z = project(orb(i, t), t, c)
                if (not (.13 < x < .87 and .16 < y < .84) or z < 2) and not any(a <= t < b for a, b in FREE): out.append((i, round(t, 1), round(x, 2), round(y, 2), round(z, 1)))
    print("カメラの速さ 最大", max(mv), "・下げた量 最大", round(max(_K), 2), [(k / 10, round(v, 2)) for k, v in enumerate(_K) if k % 20 == 0 and v > 1.02]); g = {}
    for i, t, x, y, z in out: g.setdefault(i, []).append((t, x, y, z))
    for i, L in g.items(): print("玉", i, "が端に出る", len(L), "回", L[::max(1, len(L) // 9)])

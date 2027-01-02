# -*- coding: utf-8 -*-
"""**一索の鳥の動きの決まりと道具**（決まりの文は docs/video-rules.md「一索の鳥の動き」。2027-01-02 ユーザーの指定）。tabi3d.py・tabi_hito.py・tabi_taku.py が、同じ物を読む。形は ichiso3d.py
  止まっている・その場にいる＝羽をパタパタ／飛び立つ・のぼる＝大きくパタパタ／進む＝羽を広げて、滑空／物を運ぶ＝**くちばしにくわえて**、置く所の上で、はなして落とす
  体は水平・首は進むほうへのばす・尾は後ろへ流す・足は後ろへたたむ。**速さと向きは、通る道から自動で決まる**（場面ごとに、羽や向きを書かない）
道は、画面の中の場所と大きさで書く: tobu(秒, カメラからのはなれ, (秒, x, y, 止まった時の向き, 幅), …, mono=くわえる物)"""
import math, ichiso3d as I3
TH = .25      # ふだんの鳥の幅（画面の横幅の何割か）
_sm = lambda x: (lambda c: c * c * (3 - 2 * c))(max(0.0, min(1.0, x))); _mx = lambda a, b, k: a + (b - a) * k
OSAKI = Vector(((147 - 281) / 500, -.292, (722 - 446) / 500 / math.cos(math.radians(13))))      # くちばしの先（絵の形の時）
def kumi(e, name, q, flap, tome=0.0):
    """体の部分ごとの姿。q 0＝牌の絵の形・1＝飛ぶ形。flap＝つばさの上げ下げ（+が上）・tome 0＝滑空 1＝その場でパタパタ（尾が少し上がり、足が下がる）"""
    Rx, Ry, Rz_ = (lambda a, x=x: Matrix.Rotation(a, 4, x) for x in "XYZ"); mw = lambda c, R: Matrix.Translation(Vector(c)) @ R @ Matrix.Translation(-Vector(c))
    o_ = mw((0, .14, .50), Rx(-q * _mx(1.34, .74, tome))); ku = mw((-.07, -.14, .31), Rx(q * _mx(.72, .42, tome)) @ Rz_(q * _mx(1.45, 1.15, tome))); as_ = mw((.03, .02, .25), Rx(q * _mx(1.45, .55, tome)))
    ha = {sd: mw((-.172 if sd < 0 else .114, 0, .394), Ry(-sd * flap * q) @ Rx(q * 1.36)) for sd in (-1, 1)}
    for o in list(e.children):
        n = o.name[len(name):]
        M = o_ if n.startswith(("_o", "_me", "_jiku", "_yoko")) else ku if n.startswith(("_kubi", "_atama", "_kuchi", "_hitomi", "_hikari", "_kan")) else as_ if n.startswith(("_ashi", "_yubi")) else ha[-1] if n.startswith("_hane-1") else ha[1] if n.startswith("_hane1") else None
        if M is not None: o.matrix_basis = M @ o.matrix_basis
    return ku @ OSAKI
def tori(p, k, f=1.0, M=None, hane=0.0, t=0.0, kubi=0.0, tobi=0.0, yure=1.0, name="tori", flap=0.0, tome=1.0):
    """一索の鳥。p＝足もと・k＝500px の大きさ・M＝向き。tobi 0＝立っている・1＝飛ぶ姿。e["saki"]＝くちばしの先（世界の場所）"""
    e = I3.ichiso(f, hane=hane * (1 - tobi), t=t, kubi=kubi * (1 - tobi), name=name, yure=yure); s = kumi(e, name, tobi, flap, tome) if tobi > 0 else OSAKI
    m = (M or Matrix.Identity(3)).to_4x4() @ Matrix.Diagonal((k, k, k, 1)); m.translation = Vector(p); e.matrix_world = m; e["saki"] = tuple(m @ s); return e
def gamen(sx, sy, d):
    """今のカメラで、画面の (sx, sy)（左上が 0,0）・カメラから d の所 → (世界の場所, その奥行きでの画面の横幅, カメラの向き)"""
    bpy.context.view_layer.update(); c = sc.camera; V = c.data.view_frame(scene=sc); x0, x1, y0, y1 = min(v.x for v in V), max(v.x for v in V), min(v.y for v in V), max(v.y for v in V); k = d / -V[0].z
    M = c.matrix_world; return M @ Vector(((x0 + (x1 - x0) * sx) * k, (y1 - (y1 - y0) * sy) * k, -d)), (x1 - x0) * k, M.to_3x3().normalized()
def gtori(sx, sy, d, t, haba=TH, yaw=0.0, pitch=0.0, roll=0.0, tobi=1.0, flap=0.0, tome=1.0, name="tori", li=0.0, **_):
    """画面の (sx, sy) に、鳥のまん中が来るように置く。yaw＝向き（0＝こちら・+＝画面の右）・pitch＝頭の上げ（+が上）・li＝鳥だけを照らす灯りの強さ（暗い場面で）"""
    p, w, R = gamen(sx, sy, d)
    if li > 0: l = bpy.data.lights.new("L", "POINT"); l.energy = li * d * d; l.color = (1, .94, .84); l.shadow_soft_size = .08 * d; o = bpy.data.objects.new("tori_li", l); sc.collection.objects.link(o); o.location = gamen(sx - .12, sy - .06, d * .72)[0]
    k = haba * w / _mx(.93, .94, tobi); F = Matrix((R.col[0], -R.col[2], R.col[1])).transposed() @ Matrix.Rotation(math.radians(13), 3, "X") @ Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(-pitch, 3, "X") @ Matrix.Rotation(roll, 3, "Y")
    c = Vector((0, .05, .60)).lerp(Vector((0, .20, .46)), tobi); return tori(p - F @ c * k, k, 1.0, F, 0, t, .25 * math.sin(t * 2.3), tobi, name=name, flap=flap, tome=tome)
def michi2(t, *K):
    """K＝(秒, sx, sy, yaw, haba) の並びを、なめらかに通る（**行きすぎて戻らない**曲線＝PCHIP。戻ると、鳥が一瞬うしろを向く）。返す (sx, sy, yaw, haba)"""
    T = [q[0] for q in K]
    if t <= T[0]: return tuple(K[0][1:])
    if t >= T[-1]: return tuple(K[-1][1:])
    i = max(j for j in range(len(T) - 1) if t >= T[j]); h = T[i + 1] - T[i]; f = (t - T[i]) / h; o = []
    for c in range(1, len(K[0])):
        s = lambda j: (K[j + 1][c] - K[j][c]) / (T[j + 1] - T[j]); g = lambda j: s(0) if j == 0 else s(len(K) - 2) if j == len(K) - 1 else 0.0 if s(j - 1) * s(j) <= 0 else 2 * s(j - 1) * s(j) / (s(j - 1) + s(j)); a, b, m0, m1 = K[i][c], K[i + 1][c], g(i) * h, g(i + 1) * h
        o.append((2 * f ** 3 - 3 * f * f + 1) * a + (f ** 3 - 2 * f * f + f) * m0 + (3 * f * f - 2 * f ** 3) * b + (f ** 3 - f * f) * m1)
    return tuple(o)
HZ = 3.4      # 1秒に羽ばたく回数
def sugata(t, K):
    """道から、姿を決める: 速い＝滑空・おそい＝その場でパタパタ・速くなる時とのぼる時＝パタパタ"""
    def v(s): a, b = michi2(s - .06, *K), michi2(s + .06, *K); return (b[0] - a[0]) / .12, (b[1] - a[1]) / .12 * 16 / 9
    (vx, vy), (ax, ay), (bx, by) = v(t), v(t - .14), v(t + .14); V = math.hypot(vx, vy); m = (math.hypot(*v(t - .10)) + V + math.hypot(*v(t + .10))) / 3; g = _sm((m - .14) / .34); up = _sm(-vy / .45); ac = _sm((math.hypot(bx, by) - math.hypot(ax, ay) - .10) / .5); pa = 1 - g * (1 - .85 * max(up, ac))
    x, y, yaw, h = michi2(t, *K); muki = 76 * math.tanh(vx / .16); yaw = _mx(yaw, muki, g); s = math.sin(t * math.tau * HZ); flap = _mx(-.06 + .03 * math.sin(t * 5), .05, pa) + .78 * pa * s
    return dict(sx=x + .003 * math.sin(t * 2.1), sy=y + .0055 * pa * math.sin(t * math.tau * HZ + 2.4), yaw=yaw, haba=h, pitch=_mx(.16, max(-.38, min(.38, -math.atan2(vy, abs(vx) + .12) * .55)), g), roll=-.30 * g * math.tanh(vx / .16), flap=flap, tome=1 - g)
def tobu(t, d, *K, mono=None, **k):
    """道のとおりに飛ばす。mono(くちばしの先, 鳥, カメラの向き)＝くわえている物を置く関数"""
    q = sugata(t, K); q.update({a: b for a, b in k.items() if a in ("li", "name", "roll", "tobi", "pitch")}); e = gtori(d=d, t=t, **q); mono and mono(Vector(e["saki"]), e, gamen(.5, .5, d)[2]); return e
def kuwae(t, d, xy, *K, **k):
    """**くちばしの先**が、画面の xy＝(x, y) に来るように飛ばす（物の場所が先に決まっている時）。姿は、道 K から決める"""
    from bpy_extras.object_utils import world_to_camera_view as wc
    q = sugata(t, K); q.update({a: b for a, b in k.items() if a in ("li", "name", "yaw")}); e = gtori(d=d, t=t, **q); bpy.context.view_layer.update(); s = wc(sc, sc.camera, Vector(e["saki"])); G = lambda x, y: gamen(x, y, s.z)[0]; D_ = G(*xy) - G(s.x, 1 - s.y); e.matrix_world = Matrix.Translation(D_) @ e.matrix_world; e["saki"] = tuple(Vector(e["saki"]) + D_); return e
def otosu(t, a, p0, p1, T=.26, hane=.10):
    """a 秒に口をはなした物の場所: p0（くちばし）→ だんだん速く落ちて p1（置く所）→ 小さく1回はねて止まる。返す (場所, 落ちた割合 0〜1)"""
    p0, p1 = Vector(p0), Vector(p1); u = (t - a) / T
    if u < 1: u = max(0.0, u); return p0.lerp(p1, u * u), u
    w = (u - 1) / .55; return p1 + (p0 - p1) * (hane * 4 * w * (1 - w) if w < 1 else 0), 1.0
def hakobu(t, a, P0, P1, mono, K, T=.26, hane=.10, **k):
    """**物をくちばしにくわえて運んできて、a 秒に P0 ではなし、P1 へ落とす**。K＝くちばしの先の道（来る道と、はなしたあとに行く所。画面の場所。P0 に着く点は自動で入る）。mono(くわえている所, 落ちた割合, ゆれ)＝物を置く関数"""
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); s = wc(sc, sc.camera, Vector(P0)); x, y = s.x, 1 - s.y; L = [q for q in K if q[0] < a - .2] + [(a - .14, x, y, K[0][3] * .9, K[0][4]), (a + .10, x, y, K[0][3] * .9, K[0][4])] + [q for q in K if q[0] > a + .1]; m = michi2(t, *L); e = kuwae(t, s.z, m[:2], *L, **k); vx = (michi2(t + .05, *L)[0] - michi2(t - .05, *L)[0]) / .1
    if t < a: q = _sm((t - a + .12) / .12); mono(Vector(e["saki"]).lerp(Vector(P0), q), 0.0, max(-.5, min(.5, vx * .35)) * (1 - q) + .07 * math.sin(t * 9) * (1 - q))
    else: p, w = otosu(t, a, P0, P1, T, hane); mono(p, w, 0.0)
    return e

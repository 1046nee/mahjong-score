# -*- coding: utf-8 -*-
"""**牌の一索の絵と、同じ姿の3Dの鳥**（2027-01-01 ユーザーの指定「リアルな一索がイラストと同じ姿に見える角度と、ぐるっと360度」）。
絵（assets/tiles3d/s1.glb の面・562×778）の座標で、羽・首・足を1つずつ置いてある。正面・少し上（MUKI 度）から長いレンズで見ると、牌の絵とぴったり重なる。回すと、尾羽・つばさ・体に奥行きがある。
  ichiso(f=1, hane=0, t=0, kubi=0) → 親の空の物
    f 0＝絵と同じ平らな姿 → 1＝立体（ふくらみ・奥行き・羽の毛すじが付く）・hane つばさの上げ下げ（ラジアン）・t ゆれの時間（秒）
  大きさ: 絵の 500px が 1。足もとが z=0。絵の中心は x=0。見る角度は cam(d, az)
見本: bpyvenv/bin/python tools/b3d/ichiso3d.py <出力のフォルダ> [名前…]"""
import bpy, math, sys, os, numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tori3d as T3
from tori3d import A, _nz, _cr, _obj, mz, sm, _tube, MIDORI, FUKA, WAKA, SHIRO, AKA, KURAKA
MUKI = 13.0; _S, _C = math.sin(math.radians(MUKI)), math.cos(math.radians(MUKI)); PX = 500.0; U0, V0 = 281.0, 722.0
AO = T3.C_("#175F2B"); AOK = T3.C_("#0D3F1E"); AK = T3.C_("#D52A22"); AKK = T3.C_("#8E1512")
# 尾羽の先（絵の上の点）と、根もと
TOGE = [((78, 278), (150, 338)), ((85, 253), (152, 304)), ((91, 228), (160, 284)), ((97, 202), (168, 268)), ((98, 172), (176, 250)), ((88, 120), (180, 234)), ((113, 121), (192, 222)), ((131, 117), (202, 208)), ((163, 127), (208, 205)), ((176, 117), (222, 200)), ((194, 68), (232, 190)), ((216, 60), (243, 180)), ((243, 54), (258, 170)), ((265, 57), (274, 165)), ((288, 78), (292, 162)), ((323, 90), (308, 162)), ((359, 55), (325, 165)), ((390, 58), (344, 168)), ((412, 73), (360, 172)), ((420, 97), (374, 178)), ((432, 117), (386, 186)), ((478, 104), (396, 195)), ((504, 118), (408, 207)), ((505, 152), (416, 216)), ((501, 184), (424, 226)), ((499, 209), (432, 238)), ((511, 238), (438, 254)), ((511, 259), (440, 270)), ((508, 280), (443, 288)), ((502, 297), (442, 306)), ((495, 317), (434, 328)), ((467, 339), (420, 344)), ((455, 354), (414, 357)), ((440, 370), (400, 375)), ((144, 357), (200, 374)), ((164, 380), (206, 388)), ((178, 395), (214, 402))]
MIDORI_SAKI = {21: .05, 22: .22, 23: .12, 24: .05, 26: .10, 27: .14, 28: .14, 29: .16, 30: .22}
ME = ((269, 189, 29, 25), (346, 188, 27, 25), (210, 247, 32, 30), (297, 251, 31, 29), (388, 237, 29, 26), (187, 320, 30, 27), (263, 316, 32, 29), (336, 309, 29, 26), (410, 301, 28, 26), (244, 385, 28, 25), (316, 390, 28, 27), (381, 357, 27, 24))
def zai(kind):      # 羽の材質（tori3d の虹色の膜は、絵の色がにごるので外す）
    n = "ichi_" + kind; old = bpy.data.materials.get(n)
    if old: return n
    m = T3._mat(n, kind); I = m.node_tree.nodes["Principled BSDF"].inputs; I["Thin Film Thickness"].default_value = 0; I["Sheen Weight"].default_value = .08; I["Roughness"].default_value = .55; return n
def W(u, v, y):
    """絵の点 (u, v) と奥行き y → 場所。正面・MUKI 度上から見ると、y によらず、絵の点に重なる"""
    u, v, y = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(y, float)); return np.stack(((u - U0) / PX, y, ((V0 - v) / PX - y * _S) / _C), -1)
def yo(u, v):      # 尾羽の奥行き: 上ほど後ろへたおれ、ふちは前へ反る（おわん）
    u, v = np.asarray(u, float), np.asarray(v, float); r2 = ((u - 295) / 210) ** 2 + ((v - 265) / 210) ** 2; return .30 + .34 * np.clip((430 - v) / 380, -.2, 1) - .20 * r2
def yw(u, v):      # つばさ: 上のふちが前、下が後ろ。先へ行くほど、後ろへ
    u, v = np.asarray(u, float), np.asarray(v, float); d = np.maximum(0, np.where(u < 270, 195 - u, u - 345)) / 160; return -.10 + .16 * (v - 495) / 110 + .22 * d ** 1.5
def obi(L, w, y, col, nl=16, nw=7, fuku=.35, zu=0.0, saki=.35, moto=.55, f=1.0, sen=0.0):
    """羽を1枚: 絵の上の線 L=[(u,v),…] に沿う帯。w 幅の半分（px）・y 奥行き（数か f(u,v)）・col(a, x)→色・fuku まん中のもり上がり"""
    s = np.linspace(0, 1, nl); P = _cr(np.asarray(L, float), s); D = _nz(np.gradient(P, axis=0)); N = np.stack((-D[:, 1], D[:, 0]), 1); x = np.linspace(-1, 1, nw); aa, xx = np.meshgrid(s, x, indexing="ij")
    pr = (moto + (1 - moto) * np.sin(np.minimum(1, aa / .5) * math.pi / 2)) * np.sqrt(np.clip(1 - np.clip((aa - (1 - saki)) / saki, 0, 1) ** 2.2, 0, 1)); q = P[:, None] + N[:, None] * (xx * pr * w)[..., None]
    yy = (y(q[..., 0], q[..., 1]) if callable(y) else np.interp(aa, np.linspace(0, 1, len(y)), y) if np.ndim(y) else y) + zu; yy = yy - fuku * w / PX * (1 - xx ** 2) * pr
    i, j = np.meshgrid(np.arange(nl - 1), np.arange(nw - 1), indexing="ij"); k = (i * nw + j).ravel(); return W(q[..., 0], q[..., 1], yy * f - .0).reshape(-1, 3), np.stack((k, k + 1, k + nw + 1, k + nw), 1), np.broadcast_to(col(aa, xx), (nl, nw, 3)).reshape(-1, 3), np.stack((xx * .5 + .5, aa), -1).reshape(-1, 2)
class Taba:      # 何枚もの羽を、1つの物にまとめる
    def __init__(s): s.v, s.f, s.c, s.u, s.n = [], [], [], [], 0
    def add(s, r): v, f, c, u = r; s.v.append(v); s.f.append(f + s.n); s.c.append(c); s.u.append(u); s.n += len(v)
    def out(s, name, par, mat="tori_hane", kind="hane"): return _obj(name, np.concatenate(s.v), np.concatenate(s.f), np.concatenate(s.c), np.concatenate(s.u), zai(kind), kind, par)
def tama(c, ax, n1=16, n2=26):      # だ円の玉の面（絵の点と奥行き）。ax=((du,dv), (du,dv), dy)
    th = np.linspace(0, math.pi, n1); ph = np.linspace(0, 2 * math.pi, n2, endpoint=False); a, b = np.meshgrid(th, ph, indexing="ij"); p, q, r = np.cos(a), np.sin(a) * np.cos(b), np.sin(a) * np.sin(b); (a1, a2, dy) = ax
    u, v, y = c[0] + p * a1[0] + q * a2[0], c[1] + p * a1[1] + q * a2[1], c[2] + r * dy; F = [(i * n2 + j, i * n2 + (j + 1) % n2, (i + 1) * n2 + (j + 1) % n2, (i + 1) * n2 + j) for i in range(n1 - 1) for j in range(n2)]; return u, v, y, F
def uroko(tb, c, ax, n, big, iro, f, seed=3, rows=14, kiri=None):
    """玉の面に、うろこの羽を植える。上（a1 の始め）から下へ重なる"""
    (a1, a2, dy) = ax; rn = np.random.RandomState(seed)
    for i in range(rows):
        th = math.pi * (.06 + .88 * i / (rows - 1)); m = max(4, int(n * math.sin(th)))
        for j in range(m):
            ph = 2 * math.pi * (j + .5 * (i % 2)) / m; g = lambda t, s: (c[0] + math.cos(t) * a1[0] + math.sin(t) * math.cos(s) * a2[0], c[1] + math.cos(t) * a1[1] + math.sin(t) * math.cos(s) * a2[1], c[2] + math.sin(t) * math.sin(s) * dy)
            if kiri and not kiri(*g(th, ph)): continue
            p0, p1 = W(*[np.array(x) for x in g(th, ph)]), W(*[np.array(x) for x in g(min(math.pi - .01, th + .05), ph)]); ce = W(c[0], c[1], c[2]); no = _nz(p0 - ce); d = p1 - p0; d = _nz(d - no * (d @ no)); sd = np.cross(d, no); L = big * 1.35 / PX; w = big / PX * .72; s = np.linspace(0, 1, 6); x = np.linspace(-1, 1, 5); aa, xx = np.meshgrid(s, x, indexing="ij"); pr = np.sqrt(np.clip(1 - np.clip((aa - .45) / .55, 0, 1) ** 2.2, 0, 1)) * (.6 + .4 * np.minimum(1, aa / .3))
            P = p0 + d * (L * (aa - .35))[..., None] + sd * (w * xx * pr)[..., None] + no * (.004 + .016 * aa - .008 * (xx * pr) ** 2)[..., None]; P[..., 1] *= f; P[..., 2] += 0
            if f < 1: P[..., 2] = P[..., 2] + (P[..., 1] / max(f, 1e-6) - P[..., 1]) * _S / _C if f > 1e-5 else P[..., 2]
            k = (np.arange(5)[:, None] * 5 + np.arange(4)[None]).ravel(); tb.add((P.reshape(-1, 3), np.stack((k, k + 1, k + 6, k + 5), 1), np.broadcast_to(iro(aa, xx, *g(th, ph), rn.rand()), (6, 5, 3)).reshape(-1, 3), np.stack((xx * .5 + .5, aa), -1).reshape(-1, 2)))
def ichiso(f=1.0, hane=0.0, t=0.0, kubi=0.0, name="ichiso", mabataki=0.0, yure=1.0):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); f = float(max(f, .004)); ye = .012 * math.sin(t * 2.2) * f * yure
    # --- 尾羽の赤い面: 根もとから扇に広がる羽 ---
    tb = Taba(); rn = np.random.RandomState(2); re = lambda a, x: mz(AKK * np.ones(a.shape + (3,)), AK, sm(a / .45)); n = 54
    rim = np.array([(214, 402), (190, 372), (160, 345), (150, 318), (158, 290), (168, 262), (182, 236), (202, 210), (226, 190), (252, 172), (280, 162), (308, 160), (336, 165), (362, 174), (386, 188), (408, 208), (424, 230), (436, 256), (441, 284), (437, 312), (424, 340), (406, 366), (384, 386), (360, 398), (340, 414), (318, 428), (300, 430), (280, 425), (262, 426), (244, 428), (226, 416)], float)
    for lay, (q, w_, zu) in enumerate(((1.0, 15, .010), (.74, 15, -.006), (.48, 15, -.020))):
        m = int(n * (1, .8, .6)[lay]); R_ = _cr(np.concatenate((rim, rim[:1])), (np.arange(m) + .5) / m); ce = np.array([284., 402.])
        for i, r in enumerate(R_):
            b = ce + np.array([rn.uniform(-6, 6), rn.uniform(-4, 4)]); tip = b + (r - b) * q; mid = (b + tip) / 2 + np.array([(tip[1] - b[1]) * .04 * math.sin(i), 0]); tb.add(obi([b, mid, tip], w_, lambda u, v: yo(u, v) + ye * (u - 280) / 200, re, 12, 5, .30, zu * f + .0015 * (i % 3), .30, .45, f))
    # --- まわりの細い羽 ---
    for i, (s, b) in enumerate(TOGE):
        s, b = np.array(s, float), np.array(b, float); g = MIDORI_SAKI.get(i, 0); w_ = 7.6 if i < 31 else 5.6; d = s - b; sg = np.array([-d[1], d[0]]) * .035 * (1 if s[0] < 290 else -1)
        tb.add(obi([b - d * .12, b + d * .35 + sg, b + d * .7 + sg, s], w_, lambda u, v: yo(u, v) + ye * (u - 280) / 120, lambda a, x, g=g: mz(AK * np.ones(a.shape + (3,)), AO, sm((a - (1 - g)) / .05) * (g > 0)), 16, 5, .55, -.012 * f, .22, .8, f))
    tb.out(name + "_o", e)
    for j, L in enumerate(([(174, 437, .02), (182, 470, .03), (200, 512, .05)], [(138, 444, .00), (164, 474, .02), (196, 516, .04)], [(120, 459, -.02), (154, 484, .0), (192, 520, .03)], [(363, 459, .02), (346, 482, .03), (326, 516, .05)], [(406, 453, .0), (366, 480, .02), (330, 518, .04)], [(427, 462, -.02), (376, 486, .0), (334, 522, .03)], [(262, 428, .19), (272, 462, .18), (276, 500, .16)], [(290, 428, .19), (288, 462, .18), (286, 500, .16)], [(312, 428, .19), (304, 462, .18), (296, 500, .16)])):      # 羽の白い軸。絵では白い地にとけて見えない
        P = _cr(np.array(L, float), np.linspace(0, 1, 10)); V, F = _tube(np.stack((P[:, 0], P[:, 1], P[:, 2] * PX), 1), 1.3 if j < 6 else 5.0, 8); _obj(f"{name}_jiku{j}", W(V[..., 0], V[..., 1], V[..., 2] / PX * f), F, np.tile(SHIRO, (V.size // 3, 1)), par=e)
    # --- 白い輪の玉もよう: 先が丸い羽の、まん中に赤い点 ---
    tb = Taba()
    for i, (u, v, ru, rv) in enumerate(ME):
        r = np.linspace(0, 1, 12); q = np.linspace(0, 2 * math.pi, 33); rr, qq = np.meshgrid(r, q, indexing="ij"); wob = 1 + .03 * np.sin(qq * 3 + i) ; uu, vv = u + rr * ru * np.cos(qq) * wob, v + rr * rv * np.sin(qq) * wob
        yy = yo(uu, vv) - .034 - .016 * (1 - rr ** 2) + .010 * np.exp(-((rr - .46) / .1) ** 2); k = np.arange(11)[:, None] * 33 + np.arange(32)[None]; k = k.ravel(); sj = .93 + .07 * np.sin(qq * 26)[..., None]; co = mz(AK * np.ones(rr.shape + (3,)), SHIRO, sm((rr - .42) / .05)) * sj; co = mz(co, AKK * .8, sm((rr - .955) / .03) * .6)
        tb.add((W(uu, vv, yy * f).reshape(-1, 3), np.stack((k, k + 1, k + 34, k + 33), 1), co.reshape(-1, 3), np.stack((qq / 6.283, rr), -1).reshape(-1, 2)))
    tb.out(name + "_me", e, "tori_ume", "ume")
    # --- 左右の、細い緑の羽 ---
    tb = Taba()
    for L, w_, y0 in (([(174, 435), (160, 402), (122, 370), (67, 348)], 7.5, (.02, .20)), ([(138, 443), (118, 420), (92, 402), (55, 394)], 6, (.00, .22)), ([(120, 459), (100, 452), (68, 444)], 4.6, (-.02, .16)), ([(363, 458), (400, 420), (440, 392), (489, 377)], 7.0, (.02, .22)), ([(406, 452), (440, 428), (487, 414)], 5.2, (.00, .20)), ([(427, 462), (455, 454), (483, 452)], 4.2, (-.02, .16))):
        aka = L[0] == (174, 435); tb.add(obi(L, w_, [y0[0], sum(y0) / 2, y0[1]], lambda a, x, aka=aka: mz(AO * np.ones(a.shape + (3,)), AK, (sm((a - .22) / .06) * sm((.72 - a) / .06) * sm((x + .0) / .2) if aka else 0 * a)), 18, 5, .6, 0, .5, .35, f))
    tb.out(name + "_yoko", e); tb = Taba()      # 尾といっしょに動かせるように、別の物にする（tori_tobu.py）
    # --- つばさ: 内がわに白いすじ・先に白いだ円。1枚ずつ重なる ---
    for sd, TIP, BASE in ((-1, [(108, 503), (86, 522), (68, 546), (56, 573), (48, 600), (48, 622)], [(194, 508), (195, 524), (196, 540), (198, 556), (200, 574), (204, 594)]), (1, [(444, 490), (470, 510), (490, 535), (504, 562), (513, 590), (515, 612)], [(338, 494), (336, 512), (334, 530), (332, 548), (328, 566), (322, 590)])):
        def iw(a, x, i, sd=sd):
            le = (.05, .52) if sd < 0 else (.05, .52 + .015 * i); ba = sm((a - le[0]) / .05) * sm((le[1] - .04 - a) / .05) * sm((.40 - np.abs(x)) / .08); ce_ = .76; da = sm((1.0 - np.sqrt(((a - ce_) / .125) ** 2 + (x / .56) ** 2)) / .14); g = mz(AOK * np.ones(a.shape + (3,)), AO, .25 + .75 * sm((1 - np.abs(x)) / .25)); return mz(g, SHIRO, np.maximum(ba, da))
        ka = W(195 if sd < 0 else 338, 530, 0) * A(1, 0, 1); c_, s_ = math.cos(sd * hane), math.sin(sd * hane); nn = Taba()
        for i, (tp, b) in enumerate(zip(TIP, BASE)):
            tp, b = np.array(tp, float), np.array(b, float); m = (tp + b) / 2 + np.array([0, -7. + 1.5 * i]); nn.add(obi([b, m, tp], 15.5 + (i == 5) * -3 + (i == 0) * -3, yw, lambda a, x, i=i: iw(a, x, i), 22, 9, .30, .014 * (i - 2.5) * f, .30, .8, f))
        for i in range(9):      # 肩をおおう、短い羽（上のふち）
            a = i / 8; p = _cr(np.array([(196, 500), (160, 499), (125, 506), (96, 524), (74, 552)] if sd < 0 else [(338, 489), (375, 481), (415, 479), (455, 493), (488, 524)], float), [a, min(1, a + .16)]); nn.add(obi([p[0], (p[0] + p[1]) / 2 + A(0, -1.5), p[1] if a < .9 else p[0] + (p[0] - _cr(np.array([(96, 524), (74, 552)] if sd < 0 else [(455, 493), (488, 524)], float), [.5])[0]) * .8], 7, yw, lambda a, x: mz(AO * np.ones(a.shape + (3,)), AOK, sm((np.abs(x) - .7) / .2) * .6), 8, 5, .6, -.05 * f, .5, .7, f))
        for q in nn.v: d = q - ka; q[:] = ka + np.stack((c_ * d[:, 0] - s_ * d[:, 2], d[:, 1], s_ * d[:, 0] + c_ * d[:, 2]), 1)
        nn.out(f"{name}_hane{sd}", e)
    # --- 体: 緑のうろこの背・白い胸・白い肩 ---
    se, mu, ka_ = ((270, 513, .07), ((36, -52), (38, 20), .25)), ((256, 570, -.07), ((-4, -31), (52, 2), .17)), ((312, 548, .00), ((-6, -50), (36, 4), .17))
    gr = lambda a, x, u, v, y, r: mz(mz(AOK * np.ones(a.shape + (3,)), AO, sm(a / .4)), SHIRO, sm((1 - np.sqrt(((a - .66) / .22) ** 2 + (x / .58) ** 2)) / .2)); wh = lambda a, x, u, v, y, r: mz(SHIRO * np.ones(a.shape + (3,)), T3.C_("#CFC9B4"), sm((np.sqrt(((a - .5) / .5) ** 2 + x ** 2) - .78) / .25) * .55)
    for (c, ax), co, nm in ((se, AO, "se"), (mu, SHIRO, "mune"), (ka_, SHIRO, "kata")): u, v, y, F = tama(c, ax); _obj(f"{name}_{nm}", W(u, v, y * f), F, np.tile(co, (u.size, 1)), par=e)
    uroko(tb, (286, 462, .18), ((0, -26), (28, 0), .06), 16, 12, wh, f, 6, 8); uroko(tb, *se, 30, 13.5, gr, f, 3, 15); uroko(tb, *mu, 22, 11, wh, f, 4, 10); uroko(tb, *ka_, 18, 12, wh, f, 5, 10)
    for L, w_, y0 in (([(196, 585), (212, 606), (240, 601), (268, 592), (300, 594)], 4.5, [-.20, -.19, -.17, -.14, -.10]), ([(284, 532), (304, 546), (314, 566), (304, 596)], 5, [-.14, -.17, -.17, -.12])): tb.add(obi(L, w_, y0, lambda a, x: AO * np.ones(a.shape + (3,)), 18, 5, .7, -.012 * f, .3, .6, f))
    tb.out(name + "_ume", e, "tori_ume", "ume")
    # --- 首と頭: 白い首・緑のふち ---
    K = np.array([(246, 574, -.16), (222, 578, -.22), (207, 562, -.27), (202, 535, -.29), (202, 510, -.29), (202, 492, -.28), (201, 480, -.28)], float); K[3:, 0] += kubi * np.array([2, 6, 10, 12]) * f; rr = np.array([30, 23, 16, 13.5, 13.5, 13.5, 11]); ns, nq = 34, 20; s = np.linspace(0, 1, ns); C = _cr(K, s); r = _cr(rr[:, None], s)[:, 0]; q = np.linspace(0, 2 * math.pi, nq, endpoint=False); D = _nz(np.gradient(C[:, :2], axis=0)); N = np.stack((-D[:, 1], D[:, 0]), 1)
    uv = C[:, None, :2] + N[:, None] * (r[:, None] * np.cos(q)[None])[..., None]; yy = C[:, None, 2] - r[:, None] / PX * np.sin(q)[None]; fu = sm((np.abs(np.cos(q)) - .80) / .14); fu = np.maximum(fu, sm((-np.sin(q) - .1) / .3)); co = mz(SHIRO * np.ones((ns, nq, 3)), AO, np.broadcast_to(fu[None], (ns, nq)) * sm((s[:, None] - .22) / .1)); F = [(i * nq + j, i * nq + (j + 1) % nq, (i + 1) * nq + (j + 1) % nq, (i + 1) * nq + j) for i in range(ns - 1) for j in range(nq)]; _obj(name + "_kubi", W(uv[..., 0], uv[..., 1], yy * f), F, co, par=e)
    hx = 12 * kubi * f; u, v, y, F = tama((199 + hx, 480, -.285), ((-7, -14), (14, -4), .036)); _obj(name + "_atama", W(u, v, y * f), F, mz(SHIRO * np.ones(u.shape + (3,)), AO, sm((u - (207 + hx)) / 4) * .9), par=e)
    for L, r0 in (([(184, 470), (172, 452), (151, 434)], 7.0), ([(184, 470), (165, 468), (143, 461)], 5.5)): P = _cr(np.array(L, float) + A(hx, 0), np.linspace(0, 1, 12)); w_ = r0 * (1 - np.linspace(0, 1, 12)) ** .7 + 1.1; V, F = _tube(np.stack((P[:, 0], P[:, 1], 0 * P[:, 0]), 1), w_, 12); _obj(f"{name}_kuchi{r0}", W(V[..., 0], V[..., 1], (-.292 + V[..., 2] / PX) * f), F, np.tile(AO, (V.size // 3, 1)), mat="tori_tsuya", kind="tsuya", par=e)
    for y0, r in ((-.316, 1), (-.254, .9)): u, v, y, F = tama((197 + hx, 487, y0), ((-5 * r, -9 * r * max(.1, 1 - mabataki)), (5.5 * r, -3 * r), .012)); _obj(f"{name}_hitomi{r}", W(u, v, y * f), F, np.tile(AOK * .45, (u.size, 1)), mat="tori_tsuya", kind="tsuya", par=e); u, v, y, F = tama((195 + hx, 483, y0 - .011 * (1 if r == 1 else -1)), ((0, -1.8), (1.8, 0), .003), 6, 10); _obj(f"{name}_hikari{r}", W(u, v, y * f), F, np.tile(A(1, 1, 1), (u.size, 1)), par=e)
    tb = Taba()
    for j, (L, w_) in enumerate((([(198, 468), (194, 463), (210, 465), (222, 478), (232, 486)], 3.4), ([(202, 468), (206, 456), (222, 462), (232, 474)], 2.4), ([(204, 470), (214, 466), (226, 474), (230, 480)], 2.4))): tb.add(obi(np.array(L, float) + A(hx, 0), w_, [-.285, -.25 + .02 * j, -.20 + .03 * j], lambda a, x: AO * np.ones(a.shape + (3,)), 14, 5, .6, 0, .4, .7, f))
    tb.out(name + "_kan", e)
    # --- 赤い足: 絵では切れて見える所は、白いももの羽 ---
    ug = lambda v: (V0 - v) / PX / _S      # 地面（z=0）にのる奥行き
    for j, (hip, kn, toes) in enumerate((((243, 590), (238, 690), ((177, 698), (190, 722), (253, 701))), ((302, 592), (303, 690), ((256, 713), (282, 722), (350, 709))))):
        ya = ug(706) * .55; a = np.linspace(0, 1, 16); u = hip[0] + (kn[0] - hip[0]) * a + 4 * np.sin(a * math.pi); v = hip[1] + (kn[1] + 6 - hip[1]) * a; y = .02 + (ya - .02) * a; w_ = np.where(a < .42, 20 - 20 * a, 11.0 - 2 * a); q = np.linspace(0, 2 * math.pi, 14, endpoint=False); Vu = u[:, None] + w_[:, None] * np.cos(q)[None]; Vy = y[:, None] - w_[:, None] / PX * np.sin(q)[None]; co = mz(SHIRO * np.ones((16, 14, 3)), AK, np.broadcast_to(sm((a[:, None] - .36) / .05), (16, 14))); F = [(i * 14 + k, i * 14 + (k + 1) % 14, (i + 1) * 14 + (k + 1) % 14, (i + 1) * 14 + k) for i in range(15) for k in range(14)]; _obj(f"{name}_ashi{j}", W(Vu, np.broadcast_to(v[:, None], Vu.shape), Vy * f), F, co, par=e)
        for n_, tp in enumerate(toes):
            a = np.linspace(0, 1, 12); u = kn[0] + (tp[0] - kn[0]) * a; yt = ug(tp[1]); y = ya + (yt - ya) * a; zt = .020 * (1 - a) + .012 + .012 * np.sin(a * math.pi); rr = np.where(a < .8, .0125, .0125 * (1 - (a - .8) / .21) + .0012); P = np.stack(((u - U0) / PX, y, zt), 1); V, F = _tube(P, rr, 10); v_ = V0 - PX * (V[..., 2] * _C + V[..., 1] * _S); _obj(f"{name}_yubi{j}{n_}", W(V[..., 0] * PX + U0, v_, V[..., 1] * f), F, np.tile(AK, (V.size // 3, 1)), par=e)
    return e
def cam(cm, d=9.0, az=0.0, el=MUKI, at=(0, 0, .66), lens=190):
    """鳥を見るカメラ。az 0＝牌の絵と同じ姿。360度回せる"""
    a, b = math.radians(az), math.radians(el); at = Vector(at); c = at + Vector((-math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))) * d; cm.location = c; cm.rotation_euler = (at - c).to_track_quat("-Z", "Y").to_euler(); cm.data.lens = lens
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); sc = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.9, .88, .80, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .62
    bpy.ops.mesh.primitive_plane_add(size=40); g = bpy.context.object; m = bpy.data.materials.new("yuka"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.86, .84, .76, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .9; g.data.materials.append(m)
    for loc, en, sz in (((-2.4, -3.6, 4.2), 190, 1.6), ((3.2, -2.0, 2.4), 50, 2.5), ((.5, 3.6, 3.4), 130, 1.6)): bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object; l.data.energy = en; l.data.size = sz; l.rotation_euler = (Vector((0, 0, .7)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("c"); cm = bpy.data.objects.new("c", cd); sc.collection.objects.link(cm); sc.camera = cm; sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 450, 620; sc.view_settings.view_transform = "Standard"
    P = [("f0", 0, 0), ("f5", .5, 0), ("a22", 1, 22), ("a200", 1, 205), ("a0", 1, 0), ("a45", 1, 45), ("a90", 1, 90), ("a135", 1, 135), ("a180", 1, 180), ("a270", 1, 270), ("a315", 1, 315)]
    for n, f, az in P:
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        e = ichiso(f, t=.4); cam(cm, az=az); sc.render.filepath = f"{out}/{n}.png"; bpy.ops.render.render(write_still=True)
        for x in list(e.children_recursive) + [e]: bpy.data.objects.remove(x, do_unlink=True)

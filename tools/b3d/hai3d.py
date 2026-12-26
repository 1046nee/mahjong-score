# -*- coding: utf-8 -*-
"""「麻雀牌ができるまで」の場面（台本＝daihon_an.py の hai・調べたこと＝docs/video-ideas.md「10」）。部品は kagaku3d.py
  bpyvenv/bin/python tools/b3d/hai3d.py --shots op,ami@.7 --size 360x640 --samples 24 --out <フォルダ> [--sim <hai_sim.py の npz>]"""
from kagaku3d import *
IV, KI = "#F5F1E6", "#E0A21E"      # 牌の白と、背の黄色
def s_op(u=.55):
    """手の上の牌が、上から粉になって、くずれ落ちる。粒は、牌の中の自分の高さに順番が来たら、重力で落ちて、手のひらに積もるか、指の間からこぼれる"""
    room("#16606E", "#0B3440", .6); lights(1.0); C = V3((0, 0, .76)); k = 3.0; T_ = 2.11; te((0, .10, .12), 1.75); H = TL * k; hd = lambda x: .5 - math.sin(math.asin(max(-1.0, min(1.0, 1 - 2 * x))) / 3); fr = lambda q: .56 - 1.10 * smooth((q - .14) / .80); q = fr(u)
    if q > -.5: o = tile(cut("z7", (0, q * TL, 0), (0, 1, 0), f"{q:.4f}") if q < .5 else "z7", C); M = (V3((0, -1, 0)), V3((0, 0, 1))); z = M[0]; y = M[1]; o.rotation_euler = Matrix((y.cross(z), y, z)).transposed().to_euler(); o.scale = (k,) * 3
    rd = random.Random(5); A, B, IA, IB = [], [], [], []; pz = lambda r: .10 + .26 * smooth((u - .30) / .65) * max(0, 1 - r) ** 1.3
    for i in range(26000):
        x, w, h = rd.uniform(-.5, .5), rd.uniform(-.5, .5), rd.uniform(-.5, .5); vx, vy, vz, e, f_, r_, a_ = rd.gauss(x * .55, .10), rd.gauss(w * .35 - .06, .08), rd.uniform(-.1, .5), rd.random(), rd.gauss(0, .024), rd.random() ** .5, rd.uniform(0, TAU); t = (u - (.14 + .80 * hd((.56 - h) / 1.10))) * T_
        if t < 0: continue
        p0 = C + V3((x * TW * k, w * TT * k, h * H)); G_ = 5.2; zf = pz(r_) if e > .34 else .10; tf = (vz + math.sqrt(max(0, vz * vz + 2 * G_ * (p0.z - zf)))) / G_
        if t < tf: p = V3((p0.x + vx * t, p0.y + vy * t, p0.z + vz * t - G_ * t * t / 2))
        elif e > .34: m_ = smooth((t - tf) / .16); a0 = p0 + V3((vx * tf, vy * tf, 0)); p = V3((lerp(a0.x, r_ * .50 * math.cos(a_), m_), lerp(a0.y, r_ * .40 * math.sin(a_), m_), pz(r_)))      # 手のひらに積もる
        else:      # 指の間からこぼれる
            t2 = t - tf; g = (-.25, 0, .25)[i % 3]; m_ = smooth(t2 / .22); a0 = p0 + V3((vx * tf, vy * tf, 0)); p = V3((lerp(a0.x, g + f_, m_), lerp(a0.y, -.72 + f_ * 1.6, m_), .10 - G_ * max(0, t2 - .14) ** 2 / 2))
            if p.z < -1.6: continue
        (B if w > .12 else A).append(p); (IB if w > .12 else IA).append(i)
    for P, I, c in ((A, IA, IV), (B, IB, KI)): P and tsubu(P, .0105, mat("ko" + c, c, .8), ids=I)
    cam((.25, -5.4, 1.35), (0, 0, .66), 88, 4)
def yama(C, R, H, seed, n=15000):
    rd = random.Random(seed); P = []
    for _ in range(n): r, a = rd.random() ** .5, rd.uniform(0, TAU); h = H * max(0, 1 - r) ** 1.15 * (1 + .10 * math.sin(3 * a + seed)); P.append((C[0] + R * r * math.cos(a), C[1] + R * r * math.sin(a), C[2] + h + rd.uniform(-.02, .012)))
    return P
def s_kona(u=.8):
    room("#7FB9C2", "#2D7482", .8, "#EDE8DA", 0, .9); lights(1.1); m = mat("ko1", IV, .8); P = yama((-.75, .3, 0), 1.7, 1.35, 1, 26000) + yama((1.05, .9, 0), 1.5, 1.0, 2, 22000) + yama((.2, 3.2, 0), 3.4, 2.2, 3, 26000); tsubu(P, .016, m); [cyl(c, r, h, m, 64, 0, .02) for c, r, h in (((-.75, .3, .62), 1.62, 1.26), ((1.05, .9, .46), 1.42, .92), ((.2, 3.2, 1.05), 3.3, 2.1))]
    b = add(bpy.data.objects.new("bt", None)); bm = mat("btn", "#2F9AA8", .22, coat=.6); d = mat("btd", "#174F5B", .5); cyl((0, 0, 0), .46, .12, bm, 64, .04).parent = b; fuchi((0, 0, .06), .39, bm, .05).parent = b; [setattr(cyl((x, y, .045), .065, .06, d, 24), "parent", b) for x in (-.11, .11) for y in (-.11, .11)]; [setattr(fuchi((x, y, .072), .067, bm, .012), "parent", b) for x in (-.11, .11) for y in (-.11, .11)]
    b.location = (1.05, .30, lerp(.1, 1.02, smooth(u))); b.rotation_euler = (math.radians(68), 0, .18); tile("z5", (-.75, -.42, .98), (1.15, .1, .25), 2.2); cam((.1, -5.6, 1.9), (.15, 0, .85), 66, 5)
def s_seibun(u=.5):
    room("#1B4E74", "#0A1B33", .7); lights(1.1); rd = random.Random(4); n = 0
    for x, y, z, w in ((-.95, 0, 2.55, 0), (.85, .3, 2.9, 1), (.35, -.6, 1.75, 0), (-.8, .5, 1.25, 1), (1.05, .6, 1.2, 0), (-.15, 1.0, .55, 1), (-1.6, 2, 3.4, 1), (1.7, 2.4, 2.1, 0), (0, 2.6, 3.7, 0), (-1.8, 2.2, .3, 0), (1.5, 2, .1, 1), (.2, 3.2, 2.2, 1)): n += 1; bunshi((UREA, FORM)[w], (x, y, z + .06 * math.sin(TAU * u + n)), (rd.uniform(-.5, .5) + .5 * math.sin(2.2 * u + n), rd.uniform(-.9, .9) + 1.5 * u * (1 if n % 2 else -1), rd.uniform(-.9, .9) + .4 * u), 1.08)
    f = mat("seni", "#F1DDB0", .7, sss=.2)
    for s in range(5): a = s * 1.3; sen([(-3.6 + 7.2 * i / 60, 1.3 + .8 * math.sin(a), .2 + s * .85 + .28 * math.sin(i * .13 + a) + .1 * math.sin(i * .37 + a)) for i in range(61)], .055, f)
    yuki(120, ((-2.5, 2.5), (-1.5, 4), (-.5, 4.5)), 3, (.006, .016)); cam((0, -6.4, 1.9), (0, 0, 1.75), 60, 5)
def s_press(u=.45):
    """型が下りてきて、みぞの付いた牌が、いっぺんに3枚できる"""
    room("#3A1712", "#120808", .5, "#2A2320", -1.2, .5); st = mat("hagane", "#8D979C", .28, metal=.9); dk = mat("hagane2", "#4B545A", .35, metal=.9); hot = mat("netsu", "#FF6A1E", .5, 9); z = lerp(2.0, .62, smooth(u))
    box((0, 0, -.55), (3.4, 2.4, 1.0), dk, bev=.04); box((0, 0, -.02), (3.0, 2.0, .10), st, bev=.02)
    for x, c in ((-.95, "m1"), (0, "p1"), (.95, "z7")): box((x, -.25, .035), (.70, .94, .02), hot); mizo(c, 2.7, mat("koiro", "#F3E3C8", .5, .25), .016, at=(x, -.25, .045), n=(150, 200))
    box((0, 0, z + 1.15), (3.4, 2.4, 1.5), dk, bev=.05); box((0, 0, z + .36), (3.0, 2.0, .14), st, bev=.02)
    for x, c in ((-.95, "m1"), (0, "p1"), (.95, "z7")): o = tile(nuri(c, mat("kata", "#C9A06A", .25, metal=.85), "kt"), (x, -.25, z + .26), (0, 0, 0), 2.7); o.scale = (2.7, 2.7, -1.5)
    [cyl((x, .7, 1.2), .13, 5, st, 32) for x in (-1.45, 1.45)]; point((0, -.6, .30), 60, "#FF6A20", .3); point((0, .8, .3), 60, "#FF4A10", .3); light((-3, -5, 3.5), (0, 0, .6), 420, "#FFD9B0", 2); light((3.5, -4, 1), (0, 0, .8), 220, "#9CC8FF", 2); light((0, -3.4, 2.2), (0, -.25, .2), 60, "#FFF0DC", .5); [yuge(x, .55, .30, u, 1.5, .040, j) for j, x in enumerate((-.62, .05, .66))]; cam((.9, -5.2, 2.75), (0, 0, .44), 62, 6)
def ami(n=(5, 4, 7), g=.52, seed=3):
    rd = random.Random(seed); return {(i, j, k): V3(((i - (n[0] - 1) / 2) * g + rd.uniform(-.09, .09), (j - (n[1] - 1) / 2) * g + rd.uniform(-.09, .09), k * g + rd.uniform(-.09, .09))) for i in range(n[0]) for j in range(n[1]) for k in range(n[2])}
def s_ami(u=.72):
    """粒ごとに、着く時（t）を先に決める。散らばった所から自分の場所へ入り（.8）、両方が着いたら線が伸びて、光がだんだん消える"""
    room("#5A2A1C", "#1A0C16", .7); lights(.9, "#FFC98A", "#9CC8FF"); P = ami(); rd = random.Random(8); r = mat("ude", "#C9D2D6", .3); hi = mat("tsunagi", "#FFC04A", .4, 7); now = u * 7.4; Q = {}
    for q, p in P.items():
        t = q[2] + rd.uniform(-.7, .7) + .7; d = V3([rd.uniform(-.5, .5) for _ in range(3)]) + V3((0, 0, .5)); e = V3([rd.gauss(0, 1) for _ in range(3)]).normalized() * .22; o = rd.random() < .33; c = p + d * (1 - smooth((now - t + .8) / .8)) + V3((.03 * math.sin(now * 2.1 + t * 9), 0, .03 * math.cos(now * 1.7 + t * 7))) * (1 - smooth((now - t + .8) / .8)); Q[q] = (c, t); a = "N" if sum(q) % 2 else "C"; tama(c, ATOM[a][1] * .82, mat("at" + a, ATOM[a][0], .22, coat=.5))
        if o: tama(c + e, .07, mat("atO", ATOM["O"][0], .22, coat=.5)); bou(c, c + e, .03, r)
    for q, (p, t) in Q.items():
        for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            w = tuple(a + b for a, b in zip(q, d)); y = rd.random(); z = rd.random() < .5
            if w not in Q or y >= .86: continue
            age = now - max(t, Q[w][1]); k = smooth(age / .35)
            if k > .02: h = p.lerp(Q[w][0], k); g = 1 - smooth((age - .5) / 1.3); n_ = "_%d%d%d%d" % (*q, d.index(1)); bou(p, h, .042, r).name = "sen" + n_; (setattr(bou(p, h, .042 + .010 * g, hi), "name", "hika" + n_), setattr(tama((p + h) / 2, .085 * g, hi), "name", "tama" + n_) if z and g > .1 else None) if g > .02 else None
    point((0, -1.2, 2.6), 60, "#FFB040", .3); yuki(90, ((-2, 2), (-1.6, 2), (0, 4.4)), 3, (.006, .018)); cam((1.5, -7.0, 2.1), (0, 0, 1.75), 66, 6)
def s_choco(u=.75):
    room("#4A2418", "#1C0D0B", .7, "#5B3A2A", -.12, .5); hot = mat("nessen", "#FF5A1A", .5, 6); cyl((0, .2, 0), 1.75, .16, mat("ita", "#2A2C30", .3, metal=.6), 96, .04); [fuchi((0, .2, .085), r, hot, .035, 90) for r in (.45, .8, 1.15, 1.5)]; ch = mat("choco", "#4A2415", .18, coat=.8); s = smooth(u)
    face("z6", (.62, .15, .12 + TL * 1.35), (-.18, -1, 0), k=2.7); C = V3((-.62, .1, .1)); h = lerp(.86, .22, s); box(C + V3((0, 0, h / 2)), (.62 + .12 * s, .42 + .1 * s, h), ch, (0, 0, .15), .12 + .06 * s)
    rd = random.Random(3); [tama(C + V3((math.cos(a) * r_, -.1 + math.sin(a) * r_ * .8, .0)), rr, ch, (1.3, 1.2, .26)) for a, r_, rr in [(rd.uniform(0, TAU), rd.uniform(.1, .62) * s, rd.uniform(.18, .34)) for _ in range(26)]]; [tama(C + V3((.18 * (i - 1), -.24 - .03 * i, h * .5)), .085, ch, (1, .7, 2.6)) for i in range(3)]
    [yuge(-.5 + i * .5, .9, .3, u, 1.7, .040, i) for i in range(3)]
    lights(1.0, "#FFD9A8"); point((0, -.9, .5), 25, "#FF7A30", .3); cam((.2, -5.2, 2.3), (0, 0, .50), 74, 5)
SHIRO = lambda: mat("shiroji", "#F3EFE4", .32, coat=.25, sss=.1)
def s_mizo(u=.5):
    room("#2C7F8C", "#0C3A45", .7, "#1D6673", 0, .5); k = 9.0; mizo("p1", k, SHIRO(), .013); light((-4.5, .8, 2.2), (0, 0, 1.4), 520, "#FFE2B0", .7); light((4, -4, 6), (0, 0, 1), 120, "#BFE6FF", 2); light((0, 5, 4), (0, 0, 1.5), 160, "#FFFFFF", 1); cam((lerp(-.5, .5, u), -3.6, 4.6), (0, -.05, 1.35), 50, 7)
SUKE = lambda: glass("suke", "#DFF3F0", .92, .03)
def jishaku(p, rot=(math.pi / 2, 0, 0), k=1.0): o = cyl(p, .055 * k, .028 * k, mat("jis", "#C7D0D6", .22, metal=.9), 48, .006 * k); o.rotation_euler = rot; f = fuchi(p, .058 * k, mat("jisw", "#7FE3FF", .5, 5), .006 * k, 48, rot); return o
def s_jishaku(u=.6):
    room("#1A4F63", "#07202B", .6, "#123F50", 0, .25); k = 6.2; z = TL * k / 2; o = face(nuri("p5", SUKE(), "sk"), (0, 0, z), (-.22, -1, 0), k=k); jishaku((0, 0, z), (math.pi / 2, 0, -.22), k); jiba((0, 0, z), k * (.7 + .3 * u), n=3, axis=(0, 0, -.22)); lights(.8); point((0, -.5, z), 14, "#7FE3FF", .2); face("s8", (1.35, .9, TL * 2.6 / 2), (.3, -1, 0), k=2.6); cam((-.3, -6.6, 1.5), (.05, 0, 1.05), 64, 6)
AKA, AO = "#FF5A3C", "#3C8BFF"      # 磁石の2つの極（説明のための色。どちらが何極かは言わない）
def futairo(p, r, h, ue=AKA, k=1.0, name="jf", yaw=0.0):
    """2色の磁石（上が ue の色）。yaw＝前後の軸でまわす角度"""
    e = add(bpy.data.objects.new(name, None)); sita = AO if ue == AKA else AKA
    for z, c in ((h / 4, ue), (-h / 4, sita)): o = cyl((0, 0, z), r, h / 2, mat("kyo" + c, c, .35, .35, coat=.4), 64, .012 * k); o.parent = e
    e.location = p; e.rotation_euler = (0, yaw, 0); return e
def oshi(x, z0, z1, q, col, n=3, r=.34):
    """押し合う力の輪（2つの面の間）。q＝強さ 0〜1"""
    for i in range(n): z = lerp(z0, z1, (i + 1) / (n + 1)); fuchi((x, 0, z), r * (.72 + .28 * abs(i - (n - 1) / 2)), mat("osi" + col, col, .5, 6), .004 + .016 * q, 64).name = f"osi{i}"
def hane(t, f=2.6, d=4.2): return math.exp(-d * t) * math.cos(TAU * f * t) if t > 0 else 1.0      # ばねのゆれ（だんだん小さく）
def s_kyoku(u=.7):
    """赤と赤を近づける → ぐいっと押しもどされて、ゆれる"""
    room("#1A4F63", "#07202B", .6, "#123F50", 0, .35); a = smooth((u - .10) / .38); t = max(0, u - .50) * 3.4; z1 = lerp(2.34, 1.42, a) if u < .50 else 1.42 + .62 * (1 - hane(t)); futairo((0, 0, .42), .78, .56, AKA, name="sita"); futairo((0, 0, z1), .78, .56, AO, name="ue", yaw=.05 * math.sin(t * 9) * math.exp(-2 * t) if u > .5 else 0)
    q = cl((2.35 - z1) / .9); oshi(0, .72, z1 - .30, q, "#FFB08A", 3, .62); lights(1.1); point((0, -1.0, 1.0), 16 * q, "#FF8A5A", .2); cam((.9, -6.4, 2.1), (0, 0, 1.18), 70, 7)
KY = 6.6; LZ = 1.08      # LZ＝円ばんの面の高さ（下の磁石が、床にかくれないように）
def yoko(yaw, z, x=0.0, sx=1.0):
    """すけた牌を、真横から（絵の面が上）。中の磁石は、上が青・下が赤。背の色の板で、表と裏が分かる"""
    e = add(bpy.data.objects.new("yoko", None)); w, h, t = TW * KY, TL * KY, TT * KY; g = SUKE(); box((0, 0, t * .13), (w, h, t * .74), g, bev=.10).parent = e; box((0, 0, -t * .375), (w, h, t * .25), glass("sukeki", "#FFC23C", .85, .05), bev=.08).parent = e
    o = tile("z7", (0, 0, 0), (0, 0, 0), KY * .985); o.parent = e; o.scale = (o.scale[0], o.scale[1], o.scale[2] * .02); o.location = (0, 0, t * .505); j = futairo((0, 0, 0), .40, .50, AO, name="naka"); j.parent = e; e.location = (x, 0, z); e.rotation_euler = (0, yaw, 0); return e
def taku_naka(x, q=0.0):
    """卓の円ばん（すける）と、その下をすべる磁石（赤が上）"""
    box((0, .2, LZ - .07), (4.4, 2.6, .12), glass("banS", "#9FE0D0", .80, .06), bev=.03); box((0, .2, LZ - .92), (4.4, 2.6, .10), mat("banU", "#0E3A33", .7), bev=.02); futairo((x, 0, LZ - .47), .62, .56, AKA, name="taku_jis")
OMC = ((1.0, -7.4, 2.45), (0, 0, 1.17), 74, 11)
def s_omote(u=.8):
    """表向きの牌の下へ、卓の磁石がすべってくる → 赤と赤が、向き合って光る"""
    room("#1D6A5B", "#07231F", .6, "#123F50", 0, .35); x = lerp(-1.95, 0, smooth((u - .22) / .42)); q = smooth((u - .60) / .18); z = LZ + TT * KY / 2; yoko(0, z); taku_naka(x); oshi(0, LZ - .20, z - .24, q, "#FFB08A", 3, .40); lights(1.0); point((0, -1.0, LZ), 14 * q, "#FF8A5A", .2); cam(*OMC)
def s_ura(u=.6):
    """押し返されて浮く → ためらう → 半回転 → ぱたんと下りる"""
    room("#1D6A5B", "#07231F", .6, "#123F50", 0, .35); a, r, b = smooth(u / .26), smooth((u - .34) / .34), smooth((u - .70) / .14); w, t = TW * KY, TT * KY; th = math.pi * r; z = LZ + t / 2 + .66 * a * (1 - b) + (abs(math.sin(th)) * w / 2 + abs(math.cos(th)) * t / 2 - t / 2) * .55; yoko(th, z); taku_naka(0); q = (1 - r) ** 2; q > .02 and oshi(0, LZ - .20, max(LZ, z - .60), q, "#FFB08A", 3, .40); lights(1.0); point((0, -1.0, LZ), 14 * q, "#FF8A5A", .2); cam(*OMC)
def s_hiku(u=.8):
    """下になった青と、卓の赤が引き合う → カチッ。卓の磁石がゆれても、牌は動かない"""
    room("#1D6A5B", "#07231F", .6, "#123F50", 0, .35); t = TT * KY; p = smooth((u - .34) / .10); s = cl((u - .60) / .34); x = .30 * math.sin(TAU * 1.5 * s) * math.sin(math.pi * s); z = LZ + t / 2 + .07 * (1 - p); e = yoko(math.pi, z); k = .05 * math.sin(math.pi * cl((u - .42) / .12)); e.scale = (1 + k, 1, 1 - k); taku_naka(x); m = mat("hikuG", "#8FE3FF", .5, 5)
    for i, a in enumerate((-.45, -.15, .15, .45)): q = cl((u - .16 - .03 * i) / .20); q > .02 and sen([(lerp(a + x, a * .8, h), -.44, lerp(LZ - .20, lerp(LZ - .20, z - .24, q), h)) for h in np.linspace(0, 1, 9)], .016, m).__setattr__("name", f"hiku{i}")
    lights(1.0); point((0, -1.0, LZ), 12 * p, "#7FD0FF", .2); cam(*OMC)
def s_zenbu(u=.5):
    room("#1D6A5B", "#0A2C2A", .65); cyl((0, .4, -.10), 2.5, .20, mat("enban", "#175A4B", .85), 128, .05); fuchi((0, .4, 0), 2.5, mat("fuchi", "#C08A3A", .3, metal=.7), .07, 128); rd = random.Random(12); wm = mat("jiw", "#7FE3FF", .5, 3); K = 1.75; P = []
    for i in range(8): a = TAU * (i / 8 - u * 1.2); p = V3((1.45 * math.cos(a), .4 + 1.45 * math.sin(a), .012)); [fuchi(p, r, wm, .010, 48) for r in (.16, .28)]
    for _ in range(4000):
        r, a = 2.15 * rd.random() ** .5, rd.uniform(0, TAU); q = (r * math.cos(a), .4 + r * math.sin(a))
        if all((q[0] - b[0]) ** 2 + (q[1] - b[1]) ** 2 > (.60 * (.86 if False else 1)) ** 2 for b in P): P.append(q)
        if len(P) > 28: break
    for i, (x, y) in enumerate(P):
        c = rd.choice(("p1", "s7", "m3", "z6", "z7", "p8", "s3", "m9", "z1")); w = rd.uniform(0, TAU); f = cl((u - .26 - .42 * ((.62 - math.atan2(y - .4, x) / TAU) % 1) + rd.uniform(-.03, .03)) / .16);      # 磁石が下を回っていく順に、くるっと裏返る
        th = math.pi * smooth(f); lift = .62 * math.sin(th) * K * .35
        o = tile(c, (x, y, TT * K / 2 + lift), (0, 0, 0), K); o.rotation_euler = (Matrix.Rotation(w, 3, "Z") @ Matrix.Rotation(th, 3, "X")).to_euler()
        if .02 < f < .98: g = math.sin(math.pi * f); [setattr(fuchi((x, y, .05 + j * .10), (.16 + .05 * j) * (.4 + .6 * g), wm, .008 * g + .0005, 40), "name", f"wa{i}_{j}") for j in range(3)]
    lights(1.15); cam((0, -5.4, 4.6), (0, .30, .20), 58, 7)
def s_ue(u=1.0):
    """正しい向きと逆さまの「一萬」→ 小さく上へ。下に、すけた牌を2枚: 左＝磁石がまん中・右＝まん中から、ずらした磁石（どちらへずらすかは、資料で分かれるので、すけた牌に絵は入れない）"""
    room("#255F78", "#0B2738", .65, "#184A5E", 0, .35); k = 4.0; a = smooth((u - .30) / .16); d = .025 * k * smooth((u - .66) / .20); g = smooth((u - .34) / .16); z = TL * k / 2 - 1.9 * (1 - g); w = mat("moji", "#FFFFFF", .4, .5); r = mat("aka_", "#FF5A3C", .4, 4)
    for x, ro, t0 in ((-1, 0.0, .02), (1, math.pi, .10)): q = smooth((u - t0) / .12); K = lerp(3.7, 1.75, a); face("m1", (x * lerp(.62, .34, a), .1 * a, lerp(.98, 1.86, a) + 1.6 * (1 - q)), (0, -1, 0), k=K, roll=ro * smooth((u - .12) / .14))
    if g > .01:
        for x, d_ in ((-.60, 0.0), (.60, d)): face(nuri("z5", SUKE(), "sk"), (x, 0, z), (0, -1, 0), k=k); jishaku((x, 0, z + d_), k=k); bou((x - .46, -.40, z), (x + .46, -.40, z), .006, w)
        for i in range(29): h = z - TL * k / 2 + i * TL * k / 28; bou((0 - (.09 if i % 5 == 0 else .05), -.41, h), (0 + (.09 if i % 5 == 0 else .05), -.41, h), .006, w)
        if d > .004: bou((.60 + .30, -.41, z), (.60 + .30, -.41, z + d), .016, r); [bou((.60 + .21, -.41, h), (.60 + .39, -.41, h), .010, r) for h in (z, z + d)]      # あとから出る物は最後に作る（前に作ると、目もりの名前が1つずつずれて、動きの検査が取りちがえる）
    lights(.9); point((.6, -.6, z), 8, "#7FE3FF", .2); cam((0, -6.2, 1.30), (0, 0, 1.02), 78, 7)
def s_seki(u=.55):
    """帯の上を流れる牌のうち、逆さまの「一萬」だけが、門で光に当たって、表を見せたまま外へはじかれる"""
    room("#2B5E50", "#0C2A26", .65, "#17473C", -.6, .6); st = mat("hagane", "#8D979C", .28, metal=.9); g = mat("mon", "#F0A21C", .3, coat=.4); hit = smooth((u - .26) / .05) * (1 - smooth((u - .46) / .12)); wm = mat("jiw", "#7FE3FF", .5, 3); K = 2.0; zb = TT * K / 2 - .04; dx = .66; mv = 1.25 * smooth(u / .27) + 1.5 * smooth((u - .52) / .48); box((0, .0, -.12), (6.4, .78, .16), mat("beruto", "#1B2B30", .7), bev=.03); [box((0, y, .02), (6.4, .06, .16), st, bev=.02) for y in (-.40, .40)]
    [box((((i * .5 + mv * .66) % 6.0) - 3.0, 0, -.036), (.03, .72, .008), st, bev=0) for i in range(12)]
    for i, c in enumerate(("m7", "p7", "z7", None, "m3", "z6", "m6", "s7")):      # 流れる牌（どれも、上下が見分けられる絵）。None＝逆さまの1枚の所
        x = 1.62 - i * dx + mv * dx * .75
        if c and -3 < x < 3: tile(c, (x, 0, zb), (0, 0, 0), K)
    [box((.35, y, .45), (.14, .10, 1.0), g, bev=.03) for y in (-.50, .50)]; box((.35, 0, 1.0), (.20, 1.14, .22), g, bev=.05); hit > .02 and box((.35, -.58, 1.0), (.12, .02, .10), mat("hikaruR", "#FF6A4A", .5, 9), bev=.01); [fuchi((.35, 0, .40 + j * .15), .16 + .07 * j, wm, .009, 40) for j in range(3)]
    x0 = 1.62 - 3 * dx + min(1.25, mv) * dx * .75; q = cl((u - .30) / .62); h = math.sin(math.pi * q); p = V3((x0 - .25 * q, -1.18 * q, zb + .80 * h - .30 * q)); o = tile("m1", p, (0, 0, 0), K); o.rotation_euler = (Matrix.Rotation(.92 * smooth(q * 1.8), 3, "X") @ Matrix.Rotation(math.pi + .16 * math.sin(math.pi * q), 3, "Z")).to_euler()
    hit > .05 and [sen([p + V3((s_ * (.34 + .10 * j), .10, -.10 + .20 * j)), p + V3((s_ * (.44 + .13 * j), .10, -.02 + .26 * j))], .012, mat("hajiku", "#FFFFFF", .5, 3)) for s_ in (-1, 1) for j in range(2)]; lights(1.1); cam((.25, -5.2, 3.7), (.05, -.30, .40), 74, 6)
def s_se(u=1.0):
    """右: 骨と竹が、左右から来て合わさる → 芽が出る。左: 今の牌が、横を向いて2色を見せる"""
    room("#C9A66B", "#6E4A24", .75, "#A97C45", 0, .7); K = 4.8; z = TL * K / 2; j = smooth((u - .22) / .30); me_ = smooth((u - .62) / .20); yw = lerp(1.15, 0, smooth(u / .34)); o = tile("z6", (-.66, 0, z), (0, 0, 0), K); y, zz = V3((0, 0, 1)), Matrix.Rotation(yw, 3, "Z") @ V3((-.96, -.28, 0)).normalized(); o.rotation_euler = Matrix((y.cross(zz), y, zz)).transposed().to_euler()
    e = add(bpy.data.objects.new("old", None)); e1, e2 = (add(bpy.data.objects.new(n, None)) for n in ("ho", "tk")); e1.parent = e2.parent = e; e1.location = (-.42 * (1 - j), -.5 * (1 - j), 0); e2.location = (.62 * (1 - j), .1 * (1 - j), 0); w, t = TW * K, TT * K; bn = mat("hone", "#EFE3C4", .45, sss=.15); tk = mat("take", "#C98F3E", .4); td = mat("take2", "#8F5E22", .5)
    box((-t * .22, 0, z), (t * .5, w, TL * K), bn, bev=.05, par=e1); box((t * .26, 0, z), (t * .46, w, TL * K), tk, bev=.05, par=e2); [box((t * .492, w * q, z), (.012, .012, TL * K * .94), td, bev=0, par=e2) for q in (-.35, -.18, .02, .2, .36)]; [box((t * .26, -w * .502, h * TL * K), (t * .44, .012, .02), td, bev=0, par=e2) for h in (.3, .72)]; [bou((-t * .02, y_ - .10, h), (-t * .02 + .16, y_ + .10, h), .025, td, None, e2) for y_ in (-w / 2,) for h in (.5, 1.2)]; tama((-t * .475, 0, z), .20, mat("beni", "#B8322A", .5), (.10, 1, 1), e1); e.location = (.66, .05, 0); e.rotation_euler = (0, 0, .30)
    L = mat("happa", "#4E9A3A", .5, sss=.2)
    if me_ > .02: q = bou((.86, 0, TL * K - .02), (.86, 0, TL * K + .16 * me_), .022, L); [tama(V3((.86 + .22 * s_ * me_, .0, TL * K + .16 * me_ + .05)), .17 * me_, L, (1.5, .30, .5)).__setattr__("rotation_euler", (0, -s_ * (.6 + .10 * math.sin(u * 14)), .2)) for s_ in (-1, 1)]
    lights(1.0); cam((0, -6.4, 1.6), (.03, 0, .90), 72, 6)
def s_migaku(u=.5):
    """たるの中（物理の計算の、ある瞬間）"""
    room("#6B3F22", "#1E1009", .55); R, W_ = 1.55, 1.7; f = arg("--sim", ""); wd = mat("taru", "#9A6432", .55); wd2 = mat("taru2", "#7E4E24", .6); ir = mat("tetsu", "#58636A", .35, metal=.9); C = V3((0, 0, 1.55))
    if f:
        PP, QQ, Z = butsuri(f); P_, Q_ = koma_(PP, QQ, u * (len(PP) - 1)); cs = ("p1", "p5", "s1", "s5", "m1", "m5", "z1", "z5", "z6", "z7", "p9", "s9", "m9", "z2"); rd = random.Random(2); q0 = 6 * u * .5
        for i, (p, q) in enumerate(zip(P_, Q_)): o = tile(nuri_se(rd.choice(cs), SHIRO(), "sj2"), V3([float(v) for v in p]) + C, (0, 0, 0), float(Z["k"])); o.rotation_euler = q.to_euler()
    a0 = u * 5
    for i in range(24): a = TAU * i / 24 + a0; box(C + V3((math.cos(a) * (R + .09), .05, math.sin(a) * (R + .09))), (.14, W_ + .1, .415), (wd, wd2)[i % 2], (0, -a, 0), .02)
    [setattr(cyl(C + V3((0, y, 0)), R + .1, .10, wd2, 96), "rotation_euler", (math.pi / 2, 0, 0)) for y in (W_ / 2 + .05,)]; [setattr(fuchi(C + V3((0, y, 0)), R + .19, ir, .055, 120), "rotation_euler", (math.pi / 2, 0, 0)) for y in (-W_ / 2, 0, W_ / 2)]
    light((-2.5, -5.5, 4.5), C, 460, "#FFDDA8", 1.8); light((3, -5, 1), C, 200, "#BFE0FF", 1.6); point(C + V3((0, -.9, .7)), 30, "#FFD9A0", .3); cam((.45, -6.6, 2.1), C, 62, 7)
def s_toki(u=.5): s_migaku(u)
def s_iro(u=.55):
    room("#EADFC8", "#9FB9B4", .85, "#D9CDB2", 0, .6); K = 8.6; h = TT * K; x = lerp(-.5, .5, u) * TW * K; mizo("p5", K, SHIRO(), .011, max(.01, u), mat("sekiiro", "#F2B700", .3, coat=.3))
    for y, c in ((.80, "#22406E"), (0.0, "#C62F2B"), (-.80, "#22406E")):      # 上から、とろりと落ちる色（五筒は、紺と赤だけ）
        m = mat("eno" + c, c, .12, coat=.8); sen([(x + .02 * math.sin(i * .6), y, h + .02 + i * .14) for i in range(16)], .055, m); tama((x, y, h + .03), .15, m, (1.2, 1.2, .35)); n = bou((x, y, h + 2.05), (x, y, h + 3.4), .09, mat("kuda", "#DDE6E8", .2, metal=.7), .24)
    lights(.9); cam((.9, -4.9, 4.9), (0, -.05, 1.45), 56, 7)
def s_me(u=.6):
    """虫めがねが、裏の列を見て回る → キズを見つけて止まる → その牌が、くるっと返って、中身が見える"""
    room("#27606C", "#0D2F38", .7, "#1A4E59", -.02, .6); K = 2.2; a, b = TW * K * 1.07, TL * K * 1.05; T_ = V3((0, 0, TT * K)); f = smooth((u - .62) / .24)
    for i in range(-5, 6):
        for j in range(-4, 8):
            if (i, j) != (0, 0): tile("z5", (i * a, j * b, TT * K / 2), (math.pi, 0, 0), K)
    o = tile("m5", (0, -.10 * f, TT * K / 2 + 1.05 * f), (math.pi - (math.pi - .62) * f, 0, 0), K); e = add(bpy.data.objects.new("kz", None)); e.location = o.location; e.rotation_euler = (-(math.pi - .62) * f, 0, 0); k = mat("kizu", "#5A3A06", .7); sen([(-.10 + .030 * i, -.04 + .035 * i + .012 * math.sin(i * 2), TT * K / 2 + .001) for i in range(8)], .016, k).parent = e
    W_ = ((0, (-1.05, .95)), (.16, (.95, .55)), (.33, (0, -.02)), (.60, (0, -.02)), (.78, (1.02, -.42)), (1, (1.05, -.45))); n = next(i for i in range(5) if u <= W_[i + 1][0]); q = smooth((u - W_[n][0]) / (W_[n + 1][0] - W_[n][0])); L = V3((lerp(W_[n][1][0], W_[n + 1][1][0], q), lerp(W_[n][1][1], W_[n + 1][1][1], q), 1.25))
    wood = mat("e", "#8A4E22", .4, coat=.3); fuchi(L, .62, mat("waku", "#D9A53A", .22, metal=.85), .06, 96, (.78, 0, 0)); lens = tama(L, .60, glass("lens", "#FFFFFF", 1.0, .0), (1, 1, .16)); lens.rotation_euler = (.78, 0, 0); bpy.data.materials["lens"].node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.12; d = V3((.66, -.52, -.52)).normalized(); bou(L + d * .66, L + d * 1.75, .085, wood, .11); hd, sv = mat("hada", SKIN, .55, sss=.15), mat("sode", "#177083", .8); g_ = L + d * 1.42; sd = d.cross(V3((0, 0, 1))).normalized(); up = sd.cross(d).normalized(); tama(g_ + sd * .13 - up * .04, .25, hd, (1, 1, .85)); [tama(g_ + d * q - sd * .07 + up * .10, .088, hd, (1.0, 1.0, 1.0)) for q in (-.20, -.04, .12, .26)]; tama(g_ - d * .16 + up * .16, .085, hd, (1.3, 1, .9)); bou(g_ + sd * .20 + d * .05, g_ + sd * .55 + d * 3.0 - up * .5, .17, sv, .24)      # 手: 柄をにぎる（袖は画面の外まで）
    lights(1.0); cam((0, -3.6, 4.0), (0, .05, .62), 46, 6)
def s_sorou(u=.62):
    room("#1D7484", "#0B3642", .75, "#177083", 0, .5); K = 1.25; C = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]; dx, dy = TW * K * 1.22, .62
    for i in range(136):
        r, c = divmod(i, 12); c -= 5.5; f = smooth((u * 1.9 - r / 12 - abs(c) * .02) / .45); th = lerp(math.pi / 2 * .98, 0, f); y0 = r * dy - 1.4; o = tile(C[i // 4], (0, 0, 0), (0, 0, 0), K); M = Matrix.Rotation(math.pi / 2 + -th * 1.0, 3, "X"); o.rotation_euler = M.to_euler(); o.location = (c * dx, y0 + math.sin(th) * TL * K / 2, math.cos(th) * TL * K / 2 + math.sin(th) * TT * K / 2)
    lights(1.3); cam((0, -8.6, 4.3), (0, 1.15, .10), 56, 9)      # 136枚が全部入る広さ
def s_te(u=.8):
    """山の1枚を取って、手元へ。背の黄色 → 表の白"""
    room("#1D7484", "#0B3642", .7, "#177083", 0, .5); e = smooth(u / .42); K = lerp(1.75, 3.1, e); yw = lerp(math.pi * .97, 0, smooth((u - .06) / .36)); p = V3((lerp(.75, 0, e), lerp(1.25, 0, e), lerp(.55, 1.12, e) + .025 * math.sin(u * 7) * e)); n = Matrix.Rotation(yw, 3, "Z") @ V3((-.10, -1, .06)); face("z5", p, n, k=K); te(p + V3((.05, .12, .92 * K / 3.1)), 1.7 * K / 3.1, yw, True)
    for i in range(-7, 8): [tile("z5", (i * TW * 1.6 * 1.03, 1.9, TT * 1.6 * (j + .5)), (math.pi, 0, 0), 1.6) for j in (0, 1) if (i, j) != (2, 1)]
    rd = random.Random(2); P, I = [], []      # 牌からこぼれる、最後の粉
    for i in range(700):
        x, y, t0, v = rd.gauss(0, .22), -.1 + rd.gauss(0, .12), rd.uniform(.40, 1.05), rd.uniform(.0, .4); t = (u - t0) * 2.25
        if t >= 0 and (z := p.z - TL * K / 2 - v * t - 2.6 * t * t) > -.05: P.append((x, y, z)); I.append(i)
    P and tsubu(P, .010, mat("ko" + IV, IV, .8), ids=I); lights(1.0); cam((-.1, -6.0, 1.7), (0, 0, 1.20), 72, 5)
SH = dict(op=s_op, kona=s_kona, seibun=s_seibun, press=s_press, ami=s_ami, choco=s_choco, mizo=s_mizo, jishaku=s_jishaku, kyoku=s_kyoku, omote=s_omote, ura=s_ura, hiku=s_hiku, zenbu=s_zenbu, ue=s_ue, seki=s_seki, se=s_se, migaku=s_migaku, iro=s_iro, me=s_me, sorou=s_sorou, te=s_te)
if __name__ == "__main__": main(SH, {})

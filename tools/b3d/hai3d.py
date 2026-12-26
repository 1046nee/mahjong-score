# -*- coding: utf-8 -*-
"""「麻雀牌ができるまで」の場面（台本＝daihon_an.py の hai・調べたこと＝docs/video-ideas.md「10」）。部品は kagaku3d.py
  bpyvenv/bin/python tools/b3d/hai3d.py --shots op,ami@.7 --size 360x640 --samples 24 --out <フォルダ> [--sim <hai_sim.py の npz>]"""
from kagaku3d import *
IV, KI = "#F5F1E6", "#E0A21E"      # 牌の白と、背の黄色
KOKUSHI = ("m1", "m9", "p1", "p9", "s1", "s9", "z1", "z2", "z3", "z4", "z5", "z6", "z6")      # 国士無双テンパイ（中だけが無い＝中のあがり）
KT = 1.10; TE_Y, YAMA_Y = -3.34, -2.62; AT = (3 * TW * KT * 1.012, YAMA_Y, TT * KT * 1.5)      # 卓は1＝10cm。手牌の列・自分の前の山（卓の真ん中から26.2cm＝全自動卓と同じ）・次に引く1枚（上の段）
def kawa():
    """4人の捨て牌（自分は8枚・ほかの3人は9枚）。136枚の中で、数が合うように選ぶ（中はまだ出ていない）"""
    rd = random.Random(8); Y = [c for c in [f"{x}{i}" for x in "mps" for i in range(2, 9)] for _ in range(4)] + [f"z{i}" for i in (1, 2, 3, 4, 5) for _ in range(2)] + ["m1", "p9", "s1", "p1"]; Y.remove("s6"); rd.shuffle(Y); return [[Y.pop() for _ in range(n)] for n in (8, 9, 9, 9)]
def sage(d=.10): sc.camera.data.shift_y = d      # 絵を少し下げる（点数の表示が、字幕の下に隠れないように）
PTS0, PTS1 = (18600, 31400, 27800, 22200), (50600, 15400, 19800, 14200)      # 対局の途中の点数（自分・右・向かい・左）→ 国士無双をツモったあと（親＝右の人が16,000点・ほかの2人が8,000点ずつ払う）。始めを25,000点ずつにしない（2026-12-26 ユーザーの指定）
def takumen(naka=1.0, led=PTS0):
    """あなたの目から見た、対局の途中の卓: 決まった形のわく（takukata.py）・まん中の台・山・王牌・ドラ表示牌・捨て牌。山は、自分の山の右はしの5つまでが、もう引かれている"""
    import takukata as TK
    L = TK.waku(led, on=True, kichafuda=2); L.scale = (10,) * 3; box((0, 0, -.10), (7.6, 7.6, .2), TK.FELTM, bev=0); D = TK.dai(); D.scale = (10,) * 3; w = TW * KT * 1.012
    for r, nokori in ((0, range(0, 12)), (3, range(5, 17))):      # 席 r の人から見て、左から i 番目。r＝3（左の人の山）は、右から 5つが生きた山・次の7つが王牌・残りは引かれた
        q = Matrix.Rotation(r * math.pi / 2, 3, "Z")
        for i in nokori:
            wan = r == 3 and i < 12; x = (i - 8) * w - (.10 if wan else 0)      # 王牌は、少しはなす
            for j in (0, 1):
                if r == 0 and j == 1 and i == 11: continue      # 引く1枚の所
                dora = wan and i == 7 and j == 1; tile("s6" if dora else "z5", q @ V3((x, YAMA_Y, TT * KT * (j + .5))), (0 if dora else math.pi, 0, r * math.pi / 2), KT)
    for r, L_ in enumerate(kawa()):
        q = Matrix.Rotation(r * math.pi / 2, 3, "Z"); rd = random.Random(20 + r)
        for i, c in enumerate(L_): tile(c, q @ V3(((i % 6 - 2.5) * w, -1.50 - (i // 6) * TL * KT * 1.02, TT * KT / 2)), (0, 0, r * math.pi / 2 + rd.uniform(-.02, .02)), KT)
def tehai(taoshi=lambda i: 0.0, migi=None):
    """手前の手牌。taoshi(i)＝0 立っている 〜 1 前へたおれて、表が上。migi＝右に置く「中」の (ずれ, 高さ, たおれ)"""
    w = TW * KT * 1.012; H = TL * KT; T = TT * KT
    for i, c in enumerate(KOKUSHI + (("z7",) if migi else ())):
        x = (i - 6.5) * w + (.10 if i == 13 else 0); k, z = (taoshi(i), 0.0) if i < 13 else (migi[2], migi[1]); a = k * math.pi / 2; y0 = TE_Y + T / 2      # 奥の下のかどを軸に、奥へたおれる
        cy, cz = -T / 2, H / 2; y, zz = cy * math.cos(a) + cz * math.sin(a), -cy * math.sin(a) + cz * math.cos(a)
        n = V3((0, -math.cos(a), math.sin(a))); up = V3((0, math.sin(a), math.cos(a))); o = face(c, (x, y0 + y, zz + z + .002), n, up, KT); nazuke(o, f"te{i}")
def hikari_te(k=1.0): light((-3, -5, 7), (0, -1.5, 0), 620 * k, "#FFE9C8", 2.4); light((4, -2, 5), (0, -1.5, .3), 260 * k, "#CFEAFF", 2.0); light((0, 4, 6), (0, 0, 0), 260 * k, "#FFFFFF", 2.6)
ME = ((.12, -9.0, 6.1), (.05, -1.85, -.10), 56)      # 自分の目線のカメラ
def tsumo(e):
    """山の1枚を引いて、目の前でめくる。e＝0 山の上 〜 1 目の前で表"""
    a, b = smooth(e / .62), smooth((e - .52) / .48); p = V3(AT).lerp(V3((.02, -5.70, 3.30)), a) + V3((0, 0, .55 * math.sin(math.pi * a))); d = (V3(ME[0]) - p).normalized();
    th = lerp(-math.pi / 2, math.atan2(d.z, -d.y), b); n = V3((0, -math.cos(th), math.sin(th))); up = V3((0, math.sin(th), math.cos(th))); o = face("z7", p, n, up, KT * lerp(1, 1.65, a)); nazuke(o, "hiku"); return p, a, b
def hand(p, a, b, nige=0.0):
    """引く手。画面の下から、ひじの先まで続けてのびる。めくったあとは、牌の下を持つ"""
    yw = lerp(-2.62, -2.16, b); r = V3((-math.sin(yw), math.cos(yw), 0)); h = te2(V3(p) + r * lerp(.52, .60, b) + V3((0, 0, lerp(.24, -.20, b))) + V3((1.8, -1.6, .2)) * nige, yw, lerp(1.05, .62, b), SODE[0], 1, lerp(.12, -.10, b), lerp(4.6, 7.0, b), .10); nazuke(h, "te_"); return h      # ひじは右の下。手牌をかくさない
def s_op(u=.4):
    """国士無双まであと1枚。山から1枚を引いて、目の前でめくる → 中。その瞬間に、まわりが全部消える"""
    if u < KIRI["op"]:
        v = u / KIRI["op"]; room("#1A3A40", "#0A1B20", .5, "#5B4636", -.9, .8); takumen(); tehai(); e = cl((v - .10) / .84); p, a, b = tsumo(e); hand(p, a, b) if e > 0 else hand(V3(AT) + V3((.0, -.25 * (1 - v / .10), .5 * (1 - v / .10))), 0, 0); hikari_te(); point(p + V3((0, -.9, .5)), 12 * b, "#FFD9A0", .2); z = smooth(v); cam(V3(ME[0]).lerp(V3((.10, -8.5, 5.4)), z), V3(ME[1]).lerp(V3((.06, -2.45, .35)), z), lerp(ME[2], 57, z)); sage(.16); return
    chun((u - KIRI["op"]) / (1 - KIRI["op"]))
def mawari(t): return 2.3 * (t - .35 * (1 - math.exp(-t / .35)))      # 「中」の回る角度（t＝まわりが消えてからの秒）。正面から始まって、1周と少し
CHUN_T = .94      # まわりが消えてから、くずれ始めるまでの秒
def chun(v, o=None):
    """闇の中に「中」だけ。ゆっくり回って、厚み・背中の黄色・角の丸みが見える（正面だけだと、牌に見えない。うしろの光の輪は、やめた。2026-12-26 ユーザーの指定）"""
    sora("#030C0F", "#0E3A44", .30, False); f = 1 - smooth(v / .30); K = 3.0 * (1 + .16 * f); C = V3((0, 0, .90)); a = mawari(v * CHUN_T); face("z7", C, (math.sin(a), -math.cos(a), .0), k=K) if o is None else None
    light((-3, -4.5, 4.5), C, 460 + 900 * f, "#FFE9C8", 1.6); light((3.6, -2.5, 2.0), C, 260, "#8FDCF0", 1.4); light((0, 3, 3.5), C, 620, "#FFB347", 1.6); cam((lerp(.0, .22, v * .4), lerp(-5.9, -5.5, v), 1.55), (0, 0, .84), 88)
def s_kuzu(u=.45):
    """回り続ける「中」が、上から、ぼろぼろと欠けて、かけらと粉になって落ちる。かけら（7×5×12のます）ごとに、くずれる時がちがうので、ふちがぎざぎざになる。粒は、くずれた時の牌の向きから落ちて、床に山になる"""
    chun(1.0, 0); C = V3((0, 0, .90)); k = 3.0; T_ = 2.43; H = TL * k; fr = lambda q: .62 - 1.26 * smooth((q - .02) / .84) ** .85; ZF = -.62; cyl((0, 0, ZF - .03), 5, .04, mat("kuroyuka", "#06161A", .28), 64, 0); N_ = (7, 5, 12); MU = .17; A = lambda q: mawari(CHUN_T + q * T_); a_now = A(u)
    rn = random.Random(9); NO = [[[rn.uniform(0, MU) for _ in range(N_[2])] for _ in range(N_[1])] for _ in range(N_[0])]; bw, bt, bh = TW * k / N_[0], TT * k / N_[1], H / N_[2]
    aka_ = lambda x, h: abs(x) < .34 and abs(h) < .36 and (abs(x) < .07 or abs(abs(h) - .16) < .06 and abs(x) < .30 or abs(abs(x) - .27) < .05 and abs(h) < .20)
    def itu(h):      # 高さ h が、くずれる割合
        lo, hi = 0.0, 1.0
        for _ in range(12): mi = (lo + hi) / 2; lo, hi = (mi, hi) if fr(mi) > h else (lo, mi)
        return lo
    R_ = lambda a, x, y: V3((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), 0)); q = min(.5, math.floor((fr(u) - MU * .0) * N_[2] + 6) / N_[2] - .5); q = fr(u) - .02; q = (math.floor((q + .5) * N_[2] - .001)) / N_[2] - .5      # ここより下は、まだ1つも欠けていない
    if q > -.5: o = tile(cut("z7", (0, q * TL, 0), (0, 1, 0), f"{q:.4f}") if q < .5 else "z7", C); z = V3((math.sin(a_now), -math.cos(a_now), 0)); y = V3((0, 0, 1)); o.rotation_euler = Matrix((y.cross(z), y, z)).transposed().to_euler(); o.scale = (k,) * 3; o.name = "chun"
    rd = random.Random(5); G_ = 6.4; ms = {c: mat("ko" + c, c, .7) for c in (IV, KI, "#C8241E")}
    for i in range(N_[0]):      # かけら
        for j in range(N_[1]):
            for l in range(N_[2]):
                x, w, h = (i + .5) / N_[0] - .5, (j + .5) / N_[1] - .5, (l + .5) / N_[2] - .5; vx, vz, sp = rd.uniform(-.35, .35), rd.uniform(.1, .7), rd.uniform(-6, 6); ku = rd.random() < .62
                if h < q: continue
                lo = itu(h - NO[i][j][l]); t = (u - lo) * T_; c = KI if w > .12 else "#C8241E" if j == 0 and aka_(x, h) else IV; s = 1.0
                if t <= 0: p = C + R_(a_now, x * TW * k, w * TT * k) + V3((0, 0, h * H)); ro = (0, 0, a_now)
                elif ku and t < .75: a = A(lo); p = C + R_(a, x * TW * k, w * TT * k) + V3((0, 0, h * H)) + R_(a, vx + x, w - .1) * t * .8 + V3((0, 0, vz * t - G_ * t * t / 2)); ro = (sp * t, sp * .7 * t, a); s = 1 - .75 * smooth(t / .75)
                else: continue
                if p.z > ZF + .05: b = box(p, (bw * s, bt * s, bh * s), ms[c], ro, bev=.008); b.name = f"kake{i}_{j}_{l}"
    G3 = {c: ([], []) for c in ms}; R0 = .95; pz = lambda r: ZF + .52 * smooth(u / .95) * max(0, 1 - r) ** 1.2
    for i in range(26000):
        x, w, h = rd.uniform(-.5, .5), rd.uniform(-.5, .5), rd.uniform(-.5, .5); vx, vy, vz, r_, a_ = rd.gauss(x * .8, .16), rd.gauss(w * .5 - .12, .14), rd.uniform(-.05, .75), rd.random() ** .5, rd.uniform(0, TAU); lo = itu(h - NO[int((x + .5) * N_[0])][int((w + .5) * N_[1])][int((h + .5) * N_[2])]) + rd.uniform(0, .10); t = (u - lo) * T_
        if t <= 0: continue
        p0 = C + R_(A(lo), x * TW * k, w * TT * k) + V3((0, 0, h * H)); zf = pz(r_); tf = (vz + math.sqrt(max(0, vz * vz + 2 * G_ * (p0.z - zf)))) / G_
        if t < tf: p = V3((p0.x + vx * t, p0.y + vy * t, p0.z + vz * t - G_ * t * t / 2))
        else: m_ = smooth((t - tf) / .18); a0 = p0 + V3((vx * tf, vy * tf, 0)); p = V3((lerp(a0.x, r_ * R0 * math.cos(a_), m_), lerp(a0.y, r_ * R0 * math.sin(a_) * .8, m_), pz(r_)))
        c = KI if w > .12 else "#C8241E" if w < -.36 and aka_(x, h) else IV; G3[c][0].append(p); G3[c][1].append(i)
    for c, (P, I) in G3.items(): P and tsubu(P, .0115, ms[c], ids=I)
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
KK = 5.0; KW, KL, KT_ = TW * KK, TL * KK, TT * KK; KZ0 = .10      # 型の場面の牌の大きさ・型の底の高さ
def mizo_(c, k, m, fuka):
    """mizo の表と横の面を、1つの親にまとめる"""
    a = set(sc.objects); mizo(c, k, m, fuka); e = add(bpy.data.objects.new("mizoE", None)); [setattr(o, "parent", e) for o in list(sc.objects) if o not in a and o is not e]; return e
DEP = .032      # でっぱりの高さ（牌の幅 .26 に対して。見て分かるように、本物より高い）
def deppari(e):
    """でっぱった所だけを、金色にする（高さで分ける）"""
    o = next(q for q in e.children if q.name.startswith("mizo")); me = o.data; z = np.array([v.co.z for v in me.vertices]); q = np.clip((z - TT * KK) / (DEP * KK) * 1.6 - .25, 0, 1)[:, None]; C = np.array(hx("#59636A")[:3]) * (1 - q) + np.array(hx("#FFC24A")[:3]) * q; a = me.color_attributes.new("iro", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.concatenate([C, np.ones((len(z), 1))], 1).astype(np.float32).ravel())
    m = mat("deppari", "#FFC24A", .32, 0, metal=.45); nt = m.node_tree; v = nt.nodes.new("ShaderNodeVertexColor"); v.layer_name = "iro"; nt.links.new(v.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); me.materials[0] = m
def kata_(netsu=0.0, glyph=True):
    """牌1枚分の、下の型。底に、「中」の形のでっぱり（牌のみぞの、逆の形）。手前の壁は、中が見えるように、すけた板"""
    st, dk = mat("hagane", "#9AA4A9", .28, metal=.9), mat("hagane2", "#59636A", .36, metal=.9); hot = mat("kataN%.2f" % netsu, "#B9A48C", .35, 0, metal=.6); b = hot.node_tree.nodes["Principled BSDF"].inputs; b["Emission Color"].default_value = hx("#FF3A08"); b["Emission Strength"].default_value = .55 * netsu
    w, l, h = KW + .03, KL + .03, KT_ * 1.35; box((0, 0, -.45), (3.3, 3.0, .9), dk, bev=.04); [box((s * (w / 2 + .32), 0, h / 2 + .02), (.64, l + 1.0, h), st if netsu < .05 else hot, bev=.03) for s in (-1, 1)]; box((0, l / 2 + .25, h / 2 + .02), (w, .50, h), st if netsu < .05 else hot, bev=.0)
    box((0, -l / 2 - .035, h / 2 + .02), (w, .06, h), glass("kabeS", "#CFE6EA", .90, .03), bev=0)
    if glyph: e = mizo_("z7", KK, mat("sokoK", "#6E787E", .34, metal=.85) if netsu < .05 else hot, -DEP); netsu < .05 and deppari(e); e.location = (0, 0, KZ0 - KT_); e.scale = (-1, 1, 1)      # 左右は逆（押すと、牌では正しい向きになる）
    return h
def kona_(z, u, ara=1.0):
    """型の中の粉のかたまり（高さ z まで）。ara＝表面のでこぼこ"""
    if z <= .01: return
    m = mat("ko1", IV, .85); box((0, 0, KZ0 + z / 2), (KW, KL, z), m, bev=.02)
    if ara > .02: rd = random.Random(6); tsubu([(rd.uniform(-.49, .49) * KW, rd.uniform(-.49, .49) * KL, KZ0 + z + ara * rd.uniform(-.02, .06)) for _ in range(5200)], .020, m); tsubu([(rd.uniform(-.49, .49) * KW, -KL / 2 + .002, KZ0 + rd.random() * z) for _ in range(2600)], .015 * ara + .001, m)
KCAM = ((.55, -4.9, 4.2), (0, -.05, .42), 62)
def s_kata(u=.7):
    """空っぽの型をのぞきこむ。底に「中」の形が、でっぱっている（横からの光が、でっぱりの上を通る）"""
    room("#2E4A52", "#0C1A20", .5, "#26333A", -.9, .5); kata_(); a = lerp(-1.0, 1.0, u); light((2.6 * a, -.6, 1.75), (0, 0, KZ0), 90, "#FFE6BE", .25); light((-3, -5, 5), (0, 0, .3), 330, "#FFF0DC", 2); light((3.5, -3, 4), (0, 0, .3), 200, "#BFE6FF", 2); z = smooth(u / .8); cam(V3((.2, -4.2, 5.0)).lerp(V3((.45, -3.1, 3.0)), z), V3((0, 0, .30)).lerp(V3((0, .02, .14)), z), 62, 7)
def s_press(u=.45):
    """粉が上から入る → 上の型が下りて、押す → 型全体が熱くなる（赤い光）。牌は、型の中にあるまま"""
    room("#3A2017", "#120A08", .5, "#2A2320", -.9, .5); T_ = 3.41; t = u * T_; full = KT_ * 1.24; ire = smooth(t / 1.15); osu = smooth((t - 1.55) / .75); n = smooth((t - 1.75) / .8); h = kata_(round(n, 2)); z = full * ire * (1 - osu) + KT_ * osu; kona_(z, u, 1 - osu)
    rd = random.Random(2); m = mat("ko1", IV, .85); P, I = [], []
    for i in range(5200):
        t0 = rd.uniform(-.25, 1.02); s = t - t0; x, y = rd.gauss(0, .13), rd.gauss(0, .17); vx, vy = rd.gauss(0, .35), rd.gauss(0, .42); zz = 3.1 - .8 * s - 3.4 * s * s
        if s > 0 and zz > KZ0 + z: P.append((max(-KW / 2, min(KW / 2, x + vx * s)), max(-KL / 2, min(KL / 2, y + vy * s)), zz)); I.append(i)
    P and tsubu(P, .020, m, ids=I)
    st = mat("hagane", "#9AA4A9", .28, metal=.9); dk = mat("hagane2", "#59636A", .36, metal=.9); zb = lerp(3.6, KZ0 + KT_ + .005, osu) + (.6 * (1 - smooth((t - 1.1) / .4))); box((0, 0, zb + .60), (KW - .01, KL - .01, 1.2), st, bev=.02); box((0, 0, zb + 1.55), (3.0, 2.7, .8), dk, bev=.05)
    point((0, -1.2, .7), 40 * n, "#FF6A20", .3); [yuge(x, -.9, 1.3, u, 1.5, .030, j) for j, x in enumerate((-.75, .05, .78))] if n > .6 else None; light((-3, -5, 4.5), (0, 0, .6), 380, "#FFE2C0", 2); light((3.5, -4, 2), (0, 0, .8), 200, "#9CC8FF", 2); cam(V3((.8, -5.2, 3.1)), (0, 0, .62), 60, 7)
SHIRO = lambda: mat("shiroji", "#F3EFE4", .32, coat=.25, sss=.1)
def s_mizo(u=.8):
    """上の型はもう無い。固まった牌が、型から持ち上がって、くるっと表を見せる → 「中」のみぞ。下の型には、同じ形のでっぱりが見える（熱の光は無い）"""
    room("#2C6F7C", "#0C303A", .6, "#1B4A55", -.9, .5); kata_(); T_ = 3.52; t = u * T_; a = smooth(t / .9); b = smooth((t - .75) / .95); e = mizo_("z7", KK, SHIRO(), .026); g = add(bpy.data.objects.new("mizoG", None)); e.parent = g; e.location = (0, 0, -KT_ / 2); g.location = (0, lerp(0, .12, b), KZ0 + KT_ / 2 + 1.75 * a + .02 * math.sin(t * 3) * b); g.rotation_euler = (math.pi - (math.pi - 1.02) * b, 0, 0)
    light((-3.2, -1.2, 4.2), (0, 0, 2.2), 330, "#FFE2B0", .5); light((3.5, -4, 4), (0, 0, 1), 190, "#BFE6FF", 2); light((2.4 * math.sin(t * 1.4), -.8, 1.7), (0, 0, KZ0), 60, "#FFE6BE", .25); z = smooth((t - .3) / 1.4); cam(V3((.8, -5.2, 3.1)).lerp(V3((.55, -5.7, 3.9)), z), V3((0, 0, .62)).lerp(V3((0, 0, 1.28)), z), 58, 8)
SUKE = lambda: glass("suke", "#DFF3F0", .92, .03)
def jishaku(p, rot=(math.pi / 2, 0, 0), k=1.0): o = cyl(p, .055 * k, .028 * k, mat("jis", "#C7D0D6", .22, metal=.9), 48, .006 * k); o.rotation_euler = rot; f = fuchi(p, .058 * k, mat("jisw", "#7FE3FF", .5, 5), .006 * k, 48, rot); return o
AKA, AO = "#FF5A3C", "#3C8BFF"      # 磁石の2つの極（説明のための色。どちらが何極かは言わない）
def futairo(p, r, h, ue=AKA, k=1.0, name="jf", yaw=0.0):
    """2色の磁石（上が ue の色）。yaw＝前後の軸でまわす角度"""
    e = add(bpy.data.objects.new(name, None)); sita = AO if ue == AKA else AKA
    for z, c in ((h / 4, ue), (-h / 4, sita)): o = cyl((0, 0, z), r, h / 2, mat("kyo" + c, c, .35, .35, coat=.4), 64, .012 * k); o.parent = e
    e.location = p; e.rotation_euler = (0, yaw, 0); return e
def oshi(x, z0, z1, q, col, n=3, r=.34):
    """押し合う力の輪（2つの面の間）。q＝強さ 0〜1"""
    for i in range(n): z = lerp(z0, z1, (i + 1) / (n + 1)); fuchi((x, 0, z), r * (.72 + .28 * abs(i - (n - 1) / 2)), mat("osi" + col, col, .5, 6), .004 + .016 * q, 64).name = f"osi{i}"
def ya(p, d, r, m, name="ya"):
    """矢印の先（小さな円すい）"""
    d = V3(d).normalized(); o = bou(V3(p) - d * r * 1.3, V3(p) + d * r * 1.5, r, m, .001); o.name = name; return o
def jibaya(k, t, n=2, L0=.30, par=None, tag="jy", futo=.0055):
    """磁石のまわりの、磁力の流れ: 赤い極から出て、ぐるっと回って、青い極へ入る線と、その上を流れる矢印（色＝出る側は赤・入る側は青）。磁石の軸は z（赤が上）。返すのは親"""
    e = add(bpy.data.objects.new(tag, None)); mr, mb = mat("jyR", "#FF3A1C", .5, 1.5), mat("jyB", "#1F6BFF", .5, 1.8)
    for i in range(n):
        R = L0 * (1 + .62 * i) * k; f = lambda a: V3((R * math.sin(a) ** 3, 0, R * math.sin(a) ** 2 * math.cos(a) * 1.5)); B = np.linspace(.30, math.pi - .30, 41)
        for s in (-1, 1):
            g = lambda a: (lambda q: V3((s * q.x, 0, q.z)))(f(a))
            for P, m in ((B[:21], mr), (B[20:], mb)): sen([g(a) for a in P], futo * k, m).parent = e
            for j in range(3 + i): x = (t * .32 + j / (3 + i)) % 1; a = lerp(.34, math.pi - .34, x); q = min(1, x / .08, (1 - x) / .08); o = ya(g(a), g(a + .02) - g(a - .02), max(.001, .030 * k * q), mr if x < .5 else mb, f"{tag}{i}{s}{j}"); o.parent = e
    e.parent = par; return e
def s_jishaku(u=.6):
    """すけた牌が、正面から横へ向く → 中に、赤と青の磁石。赤から青へ、磁力の矢印が流れる"""
    room("#1A4F63", "#07202B", .6, "#123F50", 0, .25); T_ = 2.18; t = u * T_; k = 5.2; z = 1.62 + .02 * math.sin(t * 2); a = lerp(.15, 1.12, smooth(t / .75)); n = V3((-math.sin(a), -math.cos(a), 0)); face(nuri("p5", SUKE(), "sk"), (0, 0, z), n, k=k)
    e = futairo((0, 0, 0), .088 * k, .085 * k, AKA, name="jsk"); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = n.to_track_quat("Z", "Y"); e.location = (0, 0, z); q = smooth((t - .60) / .35)
    if q > .02: g = add(bpy.data.objects.new("jskG", None)); g.location = (0, 0, z); g.rotation_euler = (0, -math.pi / 2, -.12); jibaya(k * lerp(.6, 1, q), t, 2, .26, g, "js_")
    lights(1.0); point((0, -1.2, z), 12, "#BFE9FF", .2); cam((0, -7.0, 2.0), (0, 0, 1.52), 58, 8)
def oshiya(z0, z1, q, t, x=0.0):
    """押し合う力: 下の磁石から上へ・上の磁石から下へ、赤い矢印がのびて、間でぶつかる"""
    m = mat("oshiM", "#FF4A14", .5, 2.0); mi = (z0 + z1) / 2; h = (z1 - z0) / 2; pu = 1 + .10 * math.sin(t * 13)
    for i, dx in enumerate((-.62, 0, .62)):
        for s in (-1, 1): b = z0 if s > 0 else z1; L = max(.02, h * .80 * q * pu); p0 = V3((x + dx, -.72, b)); p1 = p0 + V3((0, 0, s * L)); bou(p0, p1, .050 * q + .001, m).name = f"oy{i}{s}"; ya(p1, (0, 0, s), .125 * q + .001, m, f"oz{i}{s}")
def hane(t, f=2.6, d=4.2): return math.exp(-d * t) * math.cos(TAU * f * t) if t > 0 else 1.0      # ばねのゆれ（だんだん小さく）
def s_kyoku(u=.7):
    """赤と赤を近づける → ぐいっと押しもどされて、ゆれる"""
    room("#1A4F63", "#07202B", .6, "#123F50", 0, .35); a = smooth((u - .10) / .38); t = max(0, u - .50) * 3.4; z1 = lerp(2.34, 1.42, a) if u < .50 else 1.42 + .62 * (1 - hane(t)); futairo((0, 0, .42), .78, .56, AKA, name="sita"); futairo((0, 0, z1), .78, .56, AO, name="ue", yaw=.05 * math.sin(t * 9) * math.exp(-2 * t) if u > .5 else 0)
    q = cl((2.35 - z1) / .9); oshi(0, .72, z1 - .30, q, "#FFB08A", 3, .62); lights(1.1); point((0, -1.0, 1.0), 16 * q, "#FF8A5A", .2); cam((.9, -6.4, 2.1), (0, 0, 1.18), 70, 7)
KY = 6.6; LZ = 1.08      # LZ＝円ばんの面の高さ（下の磁石が、床にかくれないように）
def nisyoku(name, m1, m2, sakai, jiku="Z", ue=None):
    """1つの体に、2つの材質（境目は、物の座標 jiku＝sakai の面。境目より下が m2）。**表の白と背の色は、同じ仲間のプラスチックを、型の中で1つに固めた物なので、すき間もみぞも無い**（2026-12-27 ユーザーの指摘。大洋技研の工場の記事）。ue＝この高さ（Z）より上だけを m2 にする（途中まで色が付いた形）"""
    n = f"{name}{sakai:.4f}{jiku}{'' if ue is None else f'{ue:.4f}'}"; m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; [nt.nodes.remove(q) for q in list(nt.nodes)]; B = []
    for s in (m1, m2):      # 2つの材質の、値を写す
        b = nt.nodes.new("ShaderNodeBsdfPrincipled"); q = s.node_tree.nodes["Principled BSDF"]
        for a_ in b.inputs:
            c_ = q.inputs.get(a_.name)
            if c_ is not None and hasattr(a_, "default_value") and a_.type != "STRING": a_.default_value = c_.default_value[:] if hasattr(c_.default_value, "__len__") else c_.default_value
        B.append(b)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0]); k = nt.nodes.new("ShaderNodeMath"); k.operation = "LESS_THAN" if jiku == "Z" else "GREATER_THAN"; k.inputs[1].default_value = sakai; nt.links.new(sp.outputs[jiku], k.inputs[0]); f = k.outputs[0]
    if ue is not None: h = nt.nodes.new("ShaderNodeMath"); h.operation = "GREATER_THAN"; h.inputs[1].default_value = ue; nt.links.new(sp.outputs["Z"], h.inputs[0]); x = nt.nodes.new("ShaderNodeMath"); x.operation = "MULTIPLY"; nt.links.new(f, x.inputs[0]); nt.links.new(h.outputs[0], x.inputs[1]); f = x.outputs[0]
    mx = nt.nodes.new("ShaderNodeMixShader"); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(f, mx.inputs[0]); nt.links.new(B[0].outputs[0], mx.inputs[1]); nt.links.new(B[1].outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m
def yoko(yaw, z, x=0.0, sx=1.0):
    """すけた牌を、真横から（絵の面が上）。中の磁石は、上が青・下が赤。背の色の板で、表と裏が分かる"""
    e = add(bpy.data.objects.new("yoko", None)); w, h, t = TW * KY, TL * KY, TT * KY; g = SUKE(); o = box((0, 0, 0), (w, h, t), nisyoku("sukeN", SUKE(), glass("sukeki", "#FFC23C", .85, .05), t * -.25), bev=.10); o.parent = e
    o = tile("z7", (0, 0, 0), (0, 0, 0), KY * .985); o.parent = e; o.scale = (o.scale[0], o.scale[1], o.scale[2] * .02); o.location = (0, 0, t * .505); j = futairo((0, 0, 0), .40, .50, AO, name="naka"); j.parent = e; e.location = (x, 0, z); e.rotation_euler = (0, yaw, 0); return e
def taku_naka(x, q=0.0):
    """卓の円ばん（すける）と、その下をすべる磁石（赤が上）"""
    box((0, .2, LZ - .07), (4.4, 2.6, .12), glass("banS", "#9FE0D0", .80, .06), bev=.03); box((0, .2, LZ - .92), (4.4, 2.6, .10), mat("banU", "#0E3A33", .7), bev=.02); futairo((x, 0, LZ - .47), .62, .56, AKA, name="taku_jis")
OMC = ((1.0, -7.4, 2.45), (0, 0, 1.17), 74, 11)
def s_omote(u=.8):
    """表向きの牌の下へ、卓の磁石がすべってくる → 赤と赤が、向き合って光る"""
    room("#1D6A5B", "#07231F", .6, "#123F50", 0, .35); x = lerp(-1.95, 0, smooth((u - .22) / .42)); q = smooth((u - .60) / .18); z = LZ + TT * KY / 2 + .10 * q; yoko(0, z); taku_naka(x); q > .02 and oshiya(LZ - .34, z - .10, q, u * 2.72); lights(1.0); point((0, -1.0, LZ), 14 * q, "#FF8A5A", .2); cam(*OMC)
def s_ura(u=.6):
    """押し返されて浮く → ためらう → 半回転 → ぱたんと下りる"""
    room("#1D6A5B", "#07231F", .6, "#123F50", 0, .35); a, r, b = smooth(u / .26), smooth((u - .34) / .34), smooth((u - .70) / .14); w, t = TW * KY, TT * KY; th = math.pi * r; z = LZ + t / 2 + .66 * a * (1 - b) + (abs(math.sin(th)) * w / 2 + abs(math.cos(th)) * t / 2 - t / 2) * .55; yoko(th, z); taku_naka(0); q = (1 - r) ** 2; q > .02 and oshiya(LZ - .34, max(LZ + .3, z - .60), q, u * 1.68); lights(1.0); point((0, -1.0, LZ), 14 * q, "#FF8A5A", .2); cam(*OMC)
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
    """すけた牌を2枚、少しななめから。中に、赤と青の磁石（赤から青へ、磁力の矢印）。白い線＝牌のまん中。右の牌だけ、磁石が、すっと2ミリ上へ動く（オレンジの線と、ずれの幅）"""
    room("#255F78", "#0B2738", .65, "#184A5E", 0, .35); T_ = 3.81; t = u * T_; k = 4.3; zu = .030 * k; d = zu * smooth((t - 1.35) / .45); w = mat("moji", "#FFFFFF", .4, 2.2); r = mat("aka_", "#FF7A10", .4, 1.8); z = 1.22; ya_ = .42; n = V3((-math.sin(ya_), -math.cos(ya_), 0)); X_ = .72
    for i, (x, d_) in enumerate(((-X_, 0.0), (X_, d))):
        g = smooth((t + .15 - .18 * i) / .30); zi = z - 1.6 * (1 - g); face(nuri("z5", SUKE(), "sk"), (x, 0, zi), n, k=k); e = futairo((0, 0, 0), .080 * k, .085 * k, AKA, name=f"uej{i}"); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = n.to_track_quat("Z", "Y"); e.location = (x, 0, zi + d_)
        G = add(bpy.data.objects.new(f"ueG{i}", None)); G.location = (x, 0, zi + d_); G.rotation_mode = "QUATERNION"; G.rotation_quaternion = n.to_track_quat("Z", "Y"); jibaya(k * .62, t + i * .3, 1, .30, G, f"ue{i}_", .0065).rotation_euler = (0, 0, math.pi / 2)
        L = .62 * smooth((t - .45) / .3); L > .02 and bou((x - L, -.62, z), (x + L, -.62, z), .011, w).__setattr__("name", f"maru{i}")
    if d > .004: q = d / zu; bou((X_ - .58, -.63, z + d), (X_ + .58, -.63, z + d), .012, r); bou((X_ + .52, -.64, z), (X_ + .52, -.64, z + d), .018, r)
    lights(1.0); point((0, -1.4, z), 12, "#DFF3FF", .2); cam((0, -6.6, 1.55), (0, 0, 1.14), 70, 9)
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
    """①骨（白）と竹（茶色）の2枚が、はなれて並ぶ → 合わさって、昔の牌になる ②昔の牌が左へよって、右に、真っ白な今の牌が来る ③昔の竹と同じ所が、上から黄色に変わって、同じ2色になる（**1つの体のまま、色だけが変わる。境目に、すき間は無い**）。物どうしは、重ねない・芽は出さない（2026-12-26 ユーザーの指定）"""
    room("#C9A66B", "#6E4A24", .75, "#A97C45", 0, .7); T_ = 5.5; t = u * T_; K = 4.9; w, tt_, H = TW * K, TT * K, TL * K; z = H / 2; j = smooth((t - 1.15) / .55); y_ = smooth((t - 2.75) / .5); s = smooth((t - 3.55) / 1.0); YW = -.50
    bn, tk, td = mat("hone", "#EFE3C4", .45, sss=.15), mat("take", "#C98F3E", .4), mat("take2", "#8F5E22", .5); e = add(bpy.data.objects.new("old", None)); e1, e2 = (add(bpy.data.objects.new(n, None)) for n in ("ho", "tk")); e1.parent = e2.parent = e; e1.location = (-.40 * (1 - j), 0, 0); e2.location = (.40 * (1 - j), 0, 0)
    tb = tt_ * .54; tk_ = tt_ * .42; tb += tt_ * .04; box((-tt_ / 2 + tb / 2, 0, z), (tb, w, H), bn, bev=.018, par=e1); box((tt_ / 2 - tk_ / 2, 0, z), (tk_, w, H), tk, bev=.018, par=e2); [box((tt_ / 2 + .001, w * q, z), (.010, .012, H * .90), td, bev=0, par=e2) for q in (-.34, -.17, .02, .2, .35)]; [box((tt_ / 2 - tk_ / 2, -w / 2 - .001, h * H), (tk_ * .92, .010, .02), td, bev=0, par=e2) for h in (.32, .70)]; tama((-tt_ / 2, 0, z), .20, mat("beni", "#B8322A", .5), (.10, 1, 1), e1)      # 表の赤い丸（一筒）
    e.location = (lerp(0, -.72, y_), 0, .0); e.rotation_euler = (0, 0, YW)
    if y_ > .01:      # 今の牌: 白だけの形 → 背中のがわに、上から黄色
        g = add(bpy.data.objects.new("ima", None)); shi = mat("shiroI", "#F7F4EA", .25, coat=.4); kin = mat("kiI", KI, .25, coat=.4); box((0, 0, z), (tt_, w, H), nisyoku("ima", shi, kin, tt_ / 2 - tk_, "X", H / 2 - (H + .02) * s), bev=.05, par=g); tama((-tt_ / 2, 0, z), .20, mat("beni", "#B8322A", .5), (.10, 1, 1), g); g.location = (.72 + 2.4 * (1 - y_), 0, 0); g.rotation_euler = (0, 0, YW)
    lights(1.05); z_ = smooth((t - 2.6) / .8); cam(V3((0, -5.6, 1.75)).lerp(V3((0, -6.6, 1.75)), z_), (0, 0, .86), 66, 7)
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
    KM_ = V3((0, -3.6, 4.0)); KZ = V3((.005, .07, TT * K)); SURE = KZ + (KM_ - KZ) * ((1.25 - KZ.z) / (KM_.z - KZ.z)); SURE = V3((SURE.x, SURE.y + .02, 0))      # 虫めがねは牌より高い所にあるので、カメラとキズを結ぶ線の上に置く（そうしないと、レンズの真ん中からキズが外れて見える。2026-12-26 ユーザーの指摘）
    W_ = ((0, (-1.05, .95)), (.16, (.95, .55)), (.33, (0, -.02)), (.60, (0, -.02)), (.78, (1.02, -.42)), (1, (1.05, -.45))); n = next(i for i in range(5) if u <= W_[i + 1][0]); q = smooth((u - W_[n][0]) / (W_[n + 1][0] - W_[n][0])); L = V3((lerp(W_[n][1][0], W_[n + 1][1][0], q), lerp(W_[n][1][1], W_[n + 1][1][1], q), 1.25)) + SURE
    wood = mat("e", "#8A4E22", .4, coat=.3); fuchi(L, .62, mat("waku", "#D9A53A", .22, metal=.85), .06, 96, (.78, 0, 0)); lens = tama(L, .60, glass("lens", "#FFFFFF", 1.0, .0), (1, 1, .16)); lens.rotation_euler = (.78, 0, 0); bpy.data.materials["lens"].node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.12; d = V3((.66, -.52, -.52)).normalized(); bou(L + d * .66, L + d * 1.75, .085, wood, .11); hd, sv = mat("hada", SKIN, .55, sss=.15), mat("sode", "#177083", .8); g_ = L + d * 1.42; sd = d.cross(V3((0, 0, 1))).normalized(); up = sd.cross(d).normalized(); tama(g_, .27, hd, (1, 1, .92)); bou(g_ + V3((.10, -.10, .0)), g_ + V3((1.9, -2.3, .55)), .17, sv, .26)      # 手: 柄をにぎる（袖は画面の外まで）
    lights(1.0); cam(KM_, (0, .05, .62), 46, 6)
def s_sorou(u=.62):
    room("#1D7484", "#0B3642", .75, "#177083", 0, .5); K = 1.25; C = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]; dx, dy = TW * K * 1.22, .62
    for i in range(136):
        r, c = divmod(i, 12); c -= 5.5; f = smooth((u * 1.9 - r / 12 - abs(c) * .02) / .45); th = lerp(math.pi / 2 * .98, 0, f); y0 = r * dy - 1.4; o = tile(C[i // 4], (0, 0, 0), (0, 0, 0), K); M = Matrix.Rotation(math.pi / 2 + -th * 1.0, 3, "X"); o.rotation_euler = M.to_euler(); o.location = (c * dx, y0 + math.sin(th) * TL * K / 2, math.cos(th) * TL * K / 2 + math.sin(th) * TT * K / 2)
    lights(1.3); cam((0, -8.6, 4.3), (0, 1.15, .10), 56, 9)      # 136枚が全部入る広さ
def s_te(u=.6):
    """始めと同じ卓・同じ目線。136枚の旅を終えた1枚を引いて、めくる → 中"""
    room("#1A3A40", "#0A1B20", .5, "#5B4636", -.9, .8); takumen(); tehai(); e = cl((u - .06) / .70); p, a, b = tsumo(e); hand(p, a, b); hikari_te(); g = smooth((u - .62) / .20); point(p + V3((0, -.9, .5)), 12 * b + 14 * g, "#FFC860", .2); z = smooth(u / .85); cam(V3(ME[0]).lerp(V3((.10, -8.5, 5.4)), z), V3(ME[1]).lerp(V3((.06, -2.45, .35)), z), lerp(ME[2], 57, z)); sage()
def s_agari(u=.7):
    """中を右はしに置く → 13枚が、左から順に、ぱたぱたと開く。卓に光の輪が広がる"""
    room("#1A3A40", "#0A1B20", .5, "#5B4636", -.9, .8); takumen(); T_ = 1.80; t = u * T_; o_ = smooth(t / .20); k = lambda i: (lambda q: 1.0 if q >= 1 else q * q)(cl((t - .32 - .030 * i) / .22)); hane = .10 * abs(math.sin(math.pi * cl((t - .30) / .24))) * (1 - cl((t - .30) / .24)); tehai(k, (0, .9 * (1 - o_) ** 1.6 + hane, k(13)))
    hikari_te(1.0); x_ = 6.5 * TW * KT + .10; nige = smooth((t - .18) / .30); nige < 1 and hand(V3((x_, TE_Y, .35 + .9 * (1 - o_))), .5, .3, nige); r = cl((t - .62) / .9)
    if r > 0: w = .06 * (1 - r) + .002; nazuke(fuchi((0, TE_Y + .5, .06), .3 + 4.6 * smooth(r) ** .8, mat("kin", "#FFC24A", .4, 9), w, 90), "kinwa"); point((0, -4.0, 2.4), 90 * math.exp(-2.6 * r), "#FFD070", .5)
    rd = random.Random(3); P, I = [], []
    for i in range(420):
        x, y, t0, v, w = rd.uniform(-2.2, 2.2), rd.uniform(-3.8, -1.6), rd.uniform(.60, .80), rd.uniform(1.2, 3.2), rd.gauss(0, .5); s_ = t - t0
        if s_ > 0 and (z := .1 + v * s_ - 1.9 * s_ * s_) > .05: P.append((x + w * s_, y, z)); I.append(i)
    P and tsubu(P, .016, mat("kinko", "#FFD36A", .4, 6), ids=I); z = smooth(t / 1.6); cam(V3((.10, -8.5, 5.4)).lerp(V3((0, -8.0, 7.0)), z), V3((.06, -2.45, .35)).lerp(V3((0, -2.35, .10)), z), lerp(56, 58, z)); sage()
HYO = (0, -4.42, -.42)      # 自分の点数の表示の、真ん中のあたり
def ten_(q): d = [round(v * q / 100) * 100 for v in (-16000, -8000, -8000)]; return (PTS0[0] - sum(d), *[a + b for a, b in zip(PTS0[1:], d)])
def hako_kara(): bpy.data.batch_remove([o for o in bpy.data.objects if o.name.startswith("tboxkt") and o.name[7:8] in ("s", "d")])      # 点棒箱の棒は、この向きからは見えない（点数が増える途中で、本数がちらつくので置かない）
def s_harau(u=.6):
    """3人から、点棒が飛んでくる（右の親＝10,000・5,000・1,000点棒、ほかの2人＝5,000点棒1本と1,000点棒3本ずつ）→ 自分の表示の数字が、18,600 → 50,600 へ増える。カメラは、表示へ寄る"""
    import tenbo3d as TN
    T_ = 3.58; t = u * T_; room("#1A3A40", "#0A1B20", .5, "#5B4636", -.9, .8); q = smooth((t - .85) / 1.35); takumen(led=ten_(q)); hako_kara(); tehai(lambda i: 1.0, (0, 0, 1.0)); hikari_te(1.0); n = 0
    for s, L in ((1, (10000, 5000, 1000)), (2, (5000, 1000, 1000, 1000)), (3, (5000, 1000, 1000, 1000))):
        for i, v in enumerate(L):
            t0 = .10 + .13 * n * .75; n += 1; f = cl((t - t0) / .75); 
            if f <= 0 or f >= 1: continue
            a = V3({1: (3.7, -.6 + .22 * i, .5), 2: (-.5 + .3 * i, 3.4, .5), 3: (-3.7, -.4 + .22 * i, .5)}[s]); b = V3((-1.0 + .19 * n, -4.05, .15)); p = a.lerp(b, f) + V3((0, 0, 1.9 * math.sin(math.pi * f))); o = TN.bo(v, (0, 0, 0), .90); o.location = p; o.rotation_euler = (5.0 * f * (1 if n % 2 else -1), 2.6 * (1 - f), 1.2 * (1 - f) * (-1) ** n); nazuke(o, f"tb{n}_")
    z = smooth((t - .5) / 1.7); g = math.sin(math.pi * cl((t - .85) / 1.5)); point(V3(HYO) + V3((0, -.7, .5)), 14 * g, "#FFB060", .2); cam(V3((0, -8.0, 7.0)).lerp(V3((0, -9.3, 3.7)), z), V3((0, -2.35, .10)).lerp(V3((0, -4.40, -.45)), z), lerp(58, 74, z)); sage(lerp(.10, .0, z))
def s_nyu(u=.6):
    """harau のつづき。カメラが少し下を向いて、点数の表示が画面の上へ → 下のあいた所に、スマホが出る（スマホと字は clip_hai.py）"""
    t = u * 3.94; room("#1A3A40", "#0A1B20", .5, "#5B4636", -.9, .8); takumen(led=PTS1); hako_kara(); tehai(lambda i: 1.0, (0, 0, 1.0)); hikari_te(.8); z = smooth(t / .55); cam((0, -9.3, 3.7), (0, -4.40, -.45), 74); sage(lerp(0, -.60, z))
KIRI["op"] = .60
SH = dict(op=s_op, kuzu=s_kuzu, kona=s_kona, kata=s_kata, press=s_press, mizo=s_mizo, jishaku=s_jishaku, omote=s_omote, ura=s_ura, zenbu=s_zenbu, ue=s_ue, seki=s_seki, se=s_se, migaku=s_migaku, iro=s_iro, me=s_me, sorou=s_sorou, te=s_te, agari=s_agari, harau=s_harau, nyu=s_nyu)      # 分子の場面（s_seibun・s_ami）と、磁石の決まりの場面（s_kyoku・s_hiku）は、2026-12-26 に台本から外した
if __name__ == "__main__": main(SH, {})

# -*- coding: utf-8 -*-
"""クリスマスの動画の、人が出る場面の**動き**。xheya3d.py が --timeline の時に読む（wabi・kansei・narabu・minna と、締めの窓の中＝mado）。
コマの名前は xmas_v.py と同じ（t＋秒×10000）。秒だけで決まる（どの順・どの機械で描いても同じ）
  scene.py --scene xheya … --timeline <timeline.json> --fps 30 --part 0/4 --out <フォルダ>      … 4場面
  … --mado 1 --size 400x448 --out <フォルダ>      … 窓の中（締めの場面の秒と同じ数だけ。名前は f0000.png）→ xmas_v.py の --mado <フォルダ>
  --at 12.0,13.5 ＝その秒だけ・--yure 1 ＝絵を描かずに、震えと順番の検査"""
from ugoki import *
from onaji import Modosu
borrow("jansou3d.py", ["feet"]); REST = lambda i: tuple(PEOPLE[NM[i]]["body"]["R"]["rest"]); WALLP, RIVP = tuple(TB(.14, -.30, TOP + .10)), tuple(TB(-.02, -.29, TOP + .09)); borrow("sasou_v.py", ["uchi"])
TLX = json.load(open(arg("--timeline", ""), encoding="utf-8")); TX = {s["key"]: s for s in TLX}; SAYX = lambda k, j: TX[k]["say"][j][0] - TX[k]["t"][0]; MADO_ = "--mado" in sys.argv
STILL["xheya.mado"] = (k_okuri, ((0, -4.75, 2.15), (0, -.95, 1.13), 50, 8), (), .85)
KAO = ("joy", "smile", "joy", "smile")
def asobu(u):      # いつもの麻雀: 順番に山へ手をのばして切る。ときどき、みんなで笑う
    for i, s in ((4, 2), (1, 1), (2, 3), (3, 0)): w = ease(sg(math.sin(u * 1.3 + s * 1.1), .2, .5)); uchi(u + .5, i, s, KAO[s] if w < .5 else KAO[(s + 1) % 4], nod=.035 * abs(math.sin(u * 6.5 + s)) * w, T=2.4)
def v_wabi(u, d):      # 牌のセットを見て、うなだれる → 何もない部屋を見回す
    q = ease(sg(u, .30, .75)); r = ease(sg(u, 1.15, 1.55)); e = ease(sg(u, 2.25, 2.60)); h = tuple(mix((.12, -.62, 1.02), (.10, -.60, 1.05), q)); up = .04 * math.sin(math.pi * sg(u, .30, .95)); b = lambda x: V3((x[0], x[1], x[2] + up))
    sit_(0, 0, 2, "n" if u < .34 else "worry", (b(h), b((-h[0], h[1], h[2]))), mix(0, .42, r) - .74 * e, mix(-.02, -.20, q) + .16 * r - .10 * e + iki(u))
def v_kansei(u, d):      # 「完成」で、両手を上げて、1回はねる
    a = SAYX("kansei", 1) - .06; q = ease(sg(u, a - .04, a + .26)); w = .035 * math.sin((u - a) * 9) * q; bl = .10 * math.sin(math.pi * q); R_, L_ = mix((.14, -.62, 1.10), (.27 + w, -.66, 1.46), q), mix((-.14, -.62, 1.10), (-.27 - w, -.66, 1.46), q); R_, L_ = (R_[0] + bl, *R_[1:]), (L_[0] - bl, *L_[1:])      # 手は外側を通って上がる（まっすぐ上げると、体に当たって1コマはじかれる）
    sit_(4, 0, 2, "smile" if q < .5 else "joy", (V3(R_), V3(L_)), kyoro(u, 4, .10) * (1 - q), .03 * q + iki(u)); RT(4).location.z += hop(u, a + .20, .09)
def v_narabu(u, d):      # 1人ずつ、横から1歩入って、はねて、手をふる
    for j, i in enumerate((1, 4, 3, 2)):
        x0 = (j - 1.5) * .56; t0 = -.10 + .09 * abs(j - 1.5) * 2; e = ease(sg(u, t0, t0 + .34)); x = x0 + (1 - e) * .5 * (1 if x0 > 0 else -1); a = V3(wave(u * 1.0, i)); stand_(i, x, -2.45 + .05 * abs(j - 1.5), FR - (j - 1.5) * .06, ("smile", "joy", "smile", "joy")[j], ((a, L0), (a, V3(hidari(a))), (R0, V3(hidari(a))), (a, V3(hidari(a))))[j], turn=kyoro(u, i, .08), nod=iki(u, i, .02)); RT(i).location.z += hop(u, t0 + .30, .11)
def v_minna(u, d): asobu(u)
def fubuki(u, t0):      # 紙ふぶき: ひらひら落ちる（t0 から）
    for o, x, y, z, v, a, w in KAMI:
        t = u - t0
        if t < 0: continue
        zz = 2.5 + z * .5 - v * t * 1.25; o.location = (x + .07 * math.sin(a + t * w * .8), y, FL + zz) if zz > .02 else (0, 0, -60); o.rotation_euler = (a + t * w, .5 * math.sin(a + t * w), a)
def v_ichii(u, d):      # 1位の人が、はねて喜ぶ。3人が拍手
    a = SAYX("ichii", 0) + .62; q = ease(sg(u, a - .16, a + .18)); w = .04 * math.sin(u * 9) * q; bl = .14 * math.sin(math.pi * q); fubuki(u, a - .75)
    stand_(4, -.05, -1.75, FR, "smile" if q < .5 else "joy", (V3(mix(tuple(R0), (.25 + w, -.74, 1.45), q)) + V3((bl, 0, 0)), V3(mix(tuple(L0), (-.25 - w, -.74, 1.45), q)) - V3((bl, 0, 0))), nod=iki(u)); RT(4).location.z += hop(u, a + .12, .15) + hop(u, a + .52, .11)
    for i, x, y, f, t in ((1, -.98, -1.30, "smile", .42), (3, .86, -1.30, "joy", -.42), (2, -.50, -1.02, "joy", .30)): R_, L_ = clap(u, i); stand_(i, x, y, FR, f, (V3(R_), V3(L_)), turn=t, nod=iki(u, i, .03))
GX, GY = -.24, -1.62; NARABI = ((1, -1.14, -.70, "smile"), (3, -.56, -.62, "joy"), (4, .06, -.62, "joy"), (2, .62, -.70, "joy"))
def v_okuri(u, d):      # 3人が大きな箱を押してくる → ふたが飛んで、箱がひらき、新しい全自動卓
    T = SAYX("okuri", 1) - .16; e = ease(sg(u, 0, .75)); p = V3((GX, GY - 1.0 * 0 + (1 - e) * -1.15, FL)); wob = .05 * math.sin((u - T + .5) * 38) * ease(sg(u, T - .5, T - .1)) * (u < T); k = ease(sg(u, T, T + .55)); vis(OF, k < 1); vis(OB, u < T + .20); vis(ZT, u >= T)
    OBE.location = p; OBE.rotation_euler = (0, 0, wob); OBE.scale = (1 + .35 * sg(u, T, T + .20), 1 + .35 * sg(u, T, T + .20), max(.02, 1 - ease(sg(u, T, T + .20)))); OFE.location = p + V3((.9 * k, -.1 * k, .80 + 2.3 * k - 1.0 * k * k)); OFE.rotation_euler = (1.2 * k, 2.4 * k, wob); g = sg(u, T, T + .42) - 1; b = 1 + 2.5 * g ** 3 + 1.5 * g ** 2; ZTE.scale = (max(.05, b),) * 3; ZTE.location = p + V3((0, 0, .05 * math.sin(math.pi * sg(u, T, T + .4)))); fubuki(u, T - .55)
    q = ease(sg(u, T + .04, T + .26))
    for i, x, y, f in NARABI:
        w = .04 * math.sin(u * 9 + i) * q; me = i == 4; h0 = ((.12, -.60, 1.16), (-.12, -.60, 1.16)) if me else ((.20, -.70, 1.12), (-.20, -.70, 1.12)); stand_(i, x, y, FR, ("wow" if q < .5 else "joy") if me else f, (V3(mix(h0[0], (.25 + w, -.74, 1.45), q)), V3(mix(h0[1], (-.25 - w, -.74, 1.45), q))), turn=(0 if me else math.copysign(.35, .06 - x)) * (1 - q), nod=-.10 * (1 - q) + iki(u, i, .02)); RT(i).location.z += hop(u, T + .10 + .05 * (i % 3), .13 if me else .09)
def danshou(u):      # 新しい卓を囲んで、笑い合う
    for j, (i, x, y, f) in enumerate(NARABI):
        s_ = ease(sg(math.sin(u * 1.5 + j * 1.6), .15, .5)); la = abs(math.sin(u * 7.5 + j)) * s_; tn = (.45, .30, -.35, -.45)[j] * (.55 + .45 * math.sin(u * 1.1 + j * 2)); h = V3((.13 + .05 * math.sin(u * 2.3 + j), -.64, 1.10 + .10 * s_)); h2 = V3((-.16, -.64, 1.06 + .05 * math.sin(u * 1.9 + j * 1.3))); stand_(i, x, y, FR, "joy" if s_ > .5 else "smile", (h, h2), turn=tn, nod=.045 * la - .06 + iki(u, i, .02)); RT(i).location.z += .012 * la
def v_warai(u, d): danshou(u); fubuki(u + 1.9, 0)
def v_mado(u, d): danshou(u + TX["warai"]["t"][1] - TX["warai"]["t"][0])
CX = {"wabi": (((.12, -2.75, 1.72), (.02, -.80, 1.00), 62), ((.18, -3.75, 1.98), (.05, -.80, 1.08), 58), 6), "kansei": (((.55, -2.70, 1.62), (.0, -.95, .92), 58), ((-.10, -3.95, 2.05), (.10, -.80, 1.20), 56), 6),
      "narabu": (((0, -5.75, 1.75), (0, -1.6, 1.10), 39), ((0, -5.45, 1.62), (0, -1.6, 1.10), 39), 7), "minna": (((1.45, -3.75, 2.50), (-.06, -1.05, 1.06), 46), ((.45, -4.15, 2.30), (-.04, -1.05, 1.10), 46), 6), "ichii": (((-.05, -5.3, 1.75), (-.05, -1.5, 1.10), 47), ((-.05, -4.7, 1.62), (-.05, -1.5, 1.14), 47), 7), "okuri": (((.35, -5.4, 1.9), (-.24, -1.2, .98), 58), ((-.24, -5.0, 2.25), (-.24, -1.15, 1.0), 60), 7), "warai": (((-.75, -4.9, 2.05), (-.28, -1.1, 1.04), 56), ((-.10, -5.0, 2.2), (-.26, -1.1, 1.04), 57), 7), "mado": (((-.24, -4.6, 1.85), (-.24, -1.0, 1.10), 64),) * 2 + (8,)}
NOBU = ("kansei", "ichii", "okuri", "warai")      # のばした場面。t＝1000×(番号＋1)＋始まりからの秒（場面の終わりをこえても、その場面のまま）
def posex(t):
    if t >= 1000: k_ = NOBU[int(t // 1000) - 1]; t = TX[k_]["t"][0] + t % 1000
    else: k_ = None
    k = "mado" if MADO_ else k_ if k_ else next((s["key"] for s in TLX if s["t"][0] - 1e-6 <= t < s["t"][1] - 1e-6), TLX[-1]["key"]); s = TX["shiro" if k == "mado" else k]; u, d = t - s["t"][0], s["t"][1] - s["t"][0]; before("xheya." + k); globals()["v_" + k](u, d); after("xheya." + k); (p0, t0, l0), (p1, t1, l1), fs = CX[k]; q = ease(sg(u, 0, d * 1.02)) if k != "kansei" else ease(sg(u, 0, d * .72)); L, T = V3(mix(p0, p1, q)), V3(mix(t0, t1, q)); cam.location = L; cam.rotation_euler = (T - L).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = mix(l0, l1, q) * WIDE; cam_data.dof.focus_distance = (T - L).length; cam_data.dof.aperture_fstop = fs; bpy.context.view_layer.update(); return k
posex = Modosu(PEOPLE, (), globals()).wrap(posex); FX_ = int(arg("--fps", "30")); a_, b_ = TX["shiro"]["t"]
if MADO_: KX = [(a_ + k / FX_, f"f{k:04d}.png") for k in range(round((b_ - a_) * FX_))]
else: KX = [(k / FX_, f"t{round(k / FX_ * 10000):07d}.png") for k in range(round(TLX[-1]["t"][1] * FX_)) if next(s for s in TLX if k / FX_ < s["t"][1] - 1e-6)["key"] in ("wabi", "kansei", "narabu", "minna", "ichii", "okuri", "warai")]
if arg("--dake_ba", ""): KX = [q for q in KX if next(s for s in TLX if q[0] < s["t"][1] - 1e-6)["key"] in arg("--dake_ba", "").split(",")]      # この場面だけ
if arg("--at", ""): KX = [(float(x), f"t{round(float(x) * 10000):07d}.png") for x in arg("--at", "").split(",")]
if arg("--nobi", ""): KX = [(1000 * (NOBU.index(k_) + 1) + n_ / 30, f"n_{k_}_{n_:04d}.png") for k_, n_ in json.load(open(arg("--nobi", "")))["nobi"] if k_ in NOBU]
HB_ = {i: hako_(i) for i in range(5)}
def kao():
    """人の顔の場所（A〜E）と、端で切れる人（_cut: 顔の箱が、切れても残る範囲 safe.CROP の外に出た割合）"""
    o, c = {}, {}
    for i, (hd, lo, hi) in HB_.items():
        if PEOPLE[NM[i]]["root"].location.z < -20: continue
        q = [_wc(sc, cam, hd.matrix_world @ V3((x, y, z))) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]; x0, x1 = min(p.x for p in q), max(p.x for p in q); m = (x0 + x1) / 2; o["ABCDE"[i]] = [round(m, 3), round(1 - sum(p.y for p in q) / 8, 3)]; r = (x1 - x0) * .86 / 2      # 箱の角の分を引く
        if m - r < .1 or m + r > .9: c["ABCDE"[i]] = round(max(.1 - m + r, m + r - .9) / (2 * r), 2)
    return o, c
if arg("--json", ""):      # 絵は描かずに、顔の場所だけを、コマごとの .json に残す（字と音をのせる時の検査に使う）
    W_ = {}
    for t, n in KX: k = posex(t); o, c = kao(); json.dump({**o, "_cut": c}, open(os.path.join(OUT, n[:-4] + ".json"), "w")); [W_.setdefault((k, a), []).append(v) for a, v in c.items()]
    print("端で切れる:", {f"{k}の{a}": (len(v), max(v)) for (k, a), v in W_.items()} or "なし", flush=True); sys.exit(0)
if arg("--yure", ""):      # 頭・手・足もとの場所（幅1080で何px）が、行ったり来たり（A→B→A→B）していないか・組む順番で変わらないか
    def P_():
        o = {}
        for n, p in PEOPLE.items():
            if p["root"].location.z < -20: continue
            for k, m in (("頭", p["body"]["head"]), ("右手", p["body"]["R"]["hand"]), ("左手", p["body"]["L"]["hand"])): v = _wc(sc, cam, m.matrix_world.translation); o[n, k] = (v.x * 1080, (1 - v.y) * 1920)
        return o
    H, bad, big, keep, k0 = [], [], [], {}, None; SR_ = {}; KX = [q for q in KX if not arg("--dake", "") or any(abs(q[0] - float(x)) < .3 for x in arg("--dake", "").split(","))]      # --dake 32.7 ＝その前後だけ
    for q, (t, _) in enumerate(KX):
        k = posex(t); bodies_check(PEOPLE); P = P_(); H = (H if k == k0 else []) + [P]; k0 = k
        if q % 17 == 3: keep[q] = P
        if arg("--dake", ""): print(round(t, 3), {o: (round(p[0], 1), round(p[1], 1)) for o, p in P.items() if o[0] == "c4" or "4" in o[0]})
        if len(H) > 1: big += [(k, round(t, 2), o, round(math.dist(P[o], H[-2][o]))) for o in P if o in H[-2] and math.dist(P[o], H[-2][o]) > 130]
        if len(H) > 3:
            for o in P:
                for i in (0, 1):
                    x, y, z = [H[-3 + j][o][i] - H[-4 + j][o][i] for j in range(3)]
                    if x * y < 0 and y * z < 0 and min(map(abs, (x, y, z))) > 1.2: bad.append((k, round(t, 2), o))
    dz = 0
    for q in sorted(keep, key=lambda q: (q * 7919) % 1009): posex(KX[q][0]); P = P_(); dz = max(dz, max(math.dist(P[o], keep[q][o]) for o in keep[q]))
    print("震え:", "なし ○" if not bad else bad[:9], "｜飛んだ所:", "なし ○" if not big else big[:9], f"｜どの順でも同じ: {dz:.3f}px", "○" if dz < .05 else "×", flush=True); sys.exit(0)
i_, m_ = map(int, arg("--part", "0/1").split("/")); os.makedirs(OUT, exist_ok=True)
for q, (t, n) in enumerate(KX):
    fp = os.path.join(OUT, n)
    if (q // 12) % m_ != i_ or os.path.exists(fp) and not arg("--at", ""): continue
    t0 = time.time(); k = posex(t); r_.filepath = fp[:-4] + "_.png"; bpy.ops.render.render(write_still=True); os.replace(fp[:-4] + "_.png", fp); print("KOMA", k, round(t, 3), round(time.time() - t0, 1), flush=True)

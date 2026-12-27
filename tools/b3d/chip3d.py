# -*- coding: utf-8 -*-
"""「チップありの麻雀」（2026-12-24 ユーザーの依頼。台本は daihon.py の chip・事実の元は docs/video-ideas.md）。scene.py --scene chip
店・全自動卓・人は hataraku3d.py（＝雀荘の動画の店）を読んで、主役の卓の4人と、チップ・手牌・表彰台だけを足す。
人: もも＝c1（奥の席・こちら向き。アガる人／合わせて1位）・たくみ＝c2（右）・ひなた＝c3（左）・れん＝c0（手前の席。スコアはラス、チップは1位）
  … scene.py --scene chip --frames "nage,ron" … で静止画（出力は <出力先>/chip/<場面>.png と、頭の場所の .json）
チップは、アプリの「チップ」の印と同じ形（緑に白いしま）。お金を思わせる形（硬貨・札・カジノの字）にしない
"""
import time, traceback
_q = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hataraku3d.py"), encoding="utf-8").read(); _e = "if arg(\"--timeline\", \"\"):"; assert _q.count(_e) == 1; exec(compile(_q[:_q.index(_e)], "hataraku3d.py", "exec"))
from kurikaeshi import kuri, kiroku, MARK
_KURI0 = kiroku(); _BF0 = before; _KURI_ON = False
# ===== B（ここから下は、何度も読み直せる） =====
from kurikaeshi import wasureru
wasureru(globals())      # 読み直した時: 消した材質・形を、名前の控えから外す
CR, CH = .0205, .0056      # チップの半径・厚み（本物の麻雀用のチップに近い 41mm）。人が写る場面では KC 倍に大きくする（頭が大きい人形なので、本物の大きさだと点にしか見えない）
KC = [1.0]; CHIPS = []; CI = [0]; S_ON = {}; CRED = "#F7F5EC"
def chip_mesh(name, c1, c2="#F7F5EC"):
    """丸いチップ: ふちに白いしま8本・表に細い輪・まん中は一筒のような花（硬貨や札に見せない）。角は丸い"""
    m1, m2 = pmat("ch_" + name, c1, .34, .03), pmat("ch_w", c2, .4, .02); n = 48; top = [(.0, CH), (.10, CH), (.13, CH), (.24, CH), (.42, CH), (.52, CH), (.575, CH - .0004), (.655, CH - .0004), (.72, CH), (1 - .06, CH), (1, CH - .0012)]; P_ = [(CR * r, z) for r, z in top]; P_ += [(CR * r, CH - z) for r, z in reversed(top)]; V, F, M = [], [], []
    for r, z in P_:
        for a in range(n): t = math.tau * a / n; V.append((r * math.cos(t), r * math.sin(t), z - CH / 2))
    L = len(top)
    for j in range(len(P_) - 1):
        for a in range(n):
            b = (a + 1) % n; F.append((j * n + a, (j + 1) * n + a, (j + 1) * n + b, j * n + b)); q = min(j, 2 * L - 2 - j); s = (a % 6) in (0, 1); M.append(1 if (s and q >= 8) or q in (0, 6) or (q == 3 and a % 6 in (0, 1, 2)) else 0)
    me = bpy.data.meshes.new("chip_" + name); me.from_pydata(V, [], F); [me.materials.append(x) for x in (m1, m2)]; [setattr(p, "material_index", k) for p, k in zip(me.polygons, M)]; [setattr(p, "use_smooth", True) for p in me.polygons]; me.validate(); me.update(); return me
CM = [chip_mesh("a", "#12A3AC"), chip_mesh("b", "#E8743B"), chip_mesh("c", "#4A74C9"), chip_mesh("d", "#D9A62E")]
def chip(p, rot=(0, 0, 0), kind=0, k=None):
    """チップを1枚置く（毎コマ、使う数だけ取り出す）"""
    i = CI[0]; CI[0] += 1
    if i >= len(CHIPS): o = bpy.data.objects.new(f"chip{i:03d}", CM[kind]); add(o); CHIPS.append(o)
    o = CHIPS[i]; o.data = CM[kind]; o.hide_render = False; o.location = V3(p); o.rotation_euler = rot; o.scale = (k or KC[0],) * 3; return o
def tower(p, n, kind=0, seed=0, lean=0.0, k=None):
    """チップの柱。少しずつずれて積まれる。返すのは、てっぺんの場所"""
    r = random.Random(seed + 11); p = V3(p); k = k or KC[0]; h = CH * k
    for i in range(n): chip(p + V3((r.uniform(-.0012, .0012) * k + lean * (i / 20) ** 2, r.uniform(-.0012, .0012) * k, h / 2 + i * h)), (0, 0, r.uniform(0, 6)), kind, k)
    return p + V3((0, 0, n * h))
T0_ = TOP + .0012; at2 = lambda x, y, z=0.0: V3((x, y, T0_ + z))
def arc(a, b, k, h): q = V3(a).lerp(V3(b), k); return q + V3((0, 0, 4 * h * k * (1 - k)))
def fly(a, b, k, h=.20, kind=0, seed=0): r = random.Random(seed); s = math.sin(math.pi * k); return chip(arc(a, b, k, h), (r.uniform(-1, 1) * 1.5 * s, r.uniform(-1, 1) * 1.5 * s, r.uniform(0, 6)), kind)
# ---- 卓: チップありの卓だけ、マットの色がちがう（緑のチップが見える色）----
NAVY = pmat("ch_navy", "#22325F", .95, .06, 60, .15)
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith(("tfe", "tfc", "tmid", "trf", "lidfM")) and not o.name.startswith("tfelt"):      # 主役の卓（M）の、布の部品すべて
        for q in o.material_slots:
            if q.material is None or q.material.name.startswith(("tb_felt", "ch_navy")):      # None＝読み直しで前の紺が消えたもの
                q.link = "OBJECT"; q.material = NAVY
LIDS = [o for o in bpy.data.objects["lidM"].children_recursive]; DAI = bbox("ch_dai", (.738, .738, .002), V3((0, 0, TOP + .0002)), NAVY, r=.02)      # 寄りの場面では、まん中の台をかくして、1枚の布にする
def sprop(keys, f):
    a = set(bpy.data.objects); f(); L = [o for o in bpy.data.objects if o not in a]
    for k in keys.split(","): S_ON.setdefault(k, []).extend(L)
# ---- 牌・リーチ棒・点棒の箱 ----
def hai(key, code, p, k=1.0, rot=(0, 0, 0)): o = bpy.data.objects.new("cr_" + key, deck_mesh(code, BK_A)); add(o); o.location = V3(p); o.scale = (k,) * 3; o.rotation_euler = rot; return o
def neru(key, codes, C, k=1.0, s=0, yoko=(), gap_=.0014):
    """表向きに寝かせた牌の列（席 s から読める向き）。yoko＝横向きの番号"""
    L = []; w = [((TL if i in yoko else TW) + gap_) * k for i in range(len(codes))]; x = -sum(w) / 2
    for i, c in enumerate(codes): L.append(hai(f"{key}{i}", c, V3(C) + V3(Rz(s) @ V3((x + w[i] / 2, -(TL - TW) / 2 * k if i in yoko else 0, 0))) + V3((0, 0, TT / 2 * k)), k, (0, 0, s * math.pi / 2 + (math.pi / 2 if i in yoko else 0)))); x += w[i]
    return L
def tatsu(key, codes, C, k=1.0, gap_=.0014, lean=8): w = (TW + gap_) * k; return [hai(f"{key}{i}", c, V3(C) + V3(((i - (len(codes) - 1) / 2) * w, 0, TL / 2 * k)), k, (math.radians(90 - lean), 0, 0)) for i, c in enumerate(codes)]      # こちらを向いて立つ
def bou(key, C, k=1.0, a=0.0, c="#F2F2EE", dots=((0, .0032, "#D0342C"),)):
    e = bpy.data.objects.new("rb_" + key, None); add(e); e.location = V3(C) + V3((0, 0, .0044 * k)); e.rotation_euler = (0, 0, a); e.scale = (k,) * 3; L = [e, bbox("rb1" + key, (.112, .0125, .0088), V3((0, 0, 0)), pmat("ch_b" + c, c, .34, .02), (0, 0, 0), e, r=.3)]
    for x, r, q in dots: L.append(cyl_p("rb2" + key, r, .0092, V3((x, 0, 0)), pmat("ch_d" + q, q, .5, .02), e))
    return L
def hako(key, p, ten, k=1.0):
    n5 = tenbo.kazu(ten)      # 本数は点数から（tenbo.py）
    """点棒の箱。ten＝その人の点数"""
    e = bpy.data.objects.new("hk_" + key, None); add(e); e.location = V3(p); e.scale = (k,) * 3; d = pmat("hk_d", "#EFE8DA", .45, .03); i_ = pmat("hk_i", "#23282D", .5, .03); bbox("hk0" + key, (.172, .128, .006), V3((0, 0, .003)), i_, (0, 0, 0), e, r=.2)
    for sx in (-1, 1): bbox(f"hka{key}{sx}", (.006, .128, .022), V3((sx * .083, 0, .011)), d, (0, 0, 0), e, r=.2); bbox(f"hkb{key}{sx}", (.172, .006, .022), V3((0, sx * .061, .011)), d, (0, 0, 0), e, r=.2)
    for q in (-1, 0, 1): bbox(f"hkc{key}{q}", (.003, .120, .016), V3((q * .041, 0, .009)), d, (0, 0, 0), e, r=.2)
    for i5, ((v, _, c), n) in enumerate(zip(TENBO, n5)):
        q, j0 = TSLOT[i5][0], n5[0] if i5 == 1 else 0
        for j in range(j0, j0 + n): bbox(f"hkd{key}{q}{j}", (.0085, .108, .0070), V3((-.0615 + q * .041 + (j % 3 - 1) * .0105, 0, .0098 + .0074 * (j // 3))), pmat("ch_b" + c, c, .34, .02), (0, 0, 0), e, r=.3); cyl_p(f"hke{key}{q}{j}", .0022, .0074, V3((-.0615 + q * .041 + (j % 3 - 1) * .0105, 0, .0100 + .0074 * (j // 3))), pmat("ch_dw", "#FFFFFF" if v != 100 else "#3A3F42", .4, .02), e)
def batsu(key, C, k=1.0): return [bbox(f"bt{key}{a}", (.090 * k, .016 * k, .006 * k), V3(C) + V3((0, 0, .004 * k)), pmat("ch_red", "#E0453A", .4, .03), (0, 0, math.radians(a)), r=.3) for a in (-45, 45)]
def maru(key, C, k=1.0): o = ring_mesh("mr" + key, .030 * k, .043 * k, .006 * k, pmat("ch_ok", "#23C39A", .4, .03)); o.location = V3(C) + V3((0, 0, .002)); return [o]
KOKU = ["m2", "m3", "m4", "p5r", "p6", "p7", "s8", "s8", "s8", "s3", "s4", "s5", "z6", "z6"]
sprop("nage", lambda: neru("n", KOKU, at2(.02, .250), 1.0, 2)); sprop("nani", lambda: hako("a", at2(.130, .160), 25000, 1.1))
I_Y = (.215, .055, -.125); sprop("itsu", lambda: (bou("i", at2(-.085, I_Y[0]), 1.55), hai("i1", "s7", at2(-.122, I_Y[1], TT), 2.6), hai("i2", "s8", at2(-.046, I_Y[1], TT), 2.6), hai("i3", "p5r", at2(-.085, I_Y[2], TT * 1.1), 3.1)))
sprop("ura", lambda: (tatsu("u", ["s8"] * 3, at2(0, .02), 2.7), hai("u9", "s7", at2(.135, .06, .200), 2.3, (math.radians(62), .16, .10))))
sprop("aka", lambda: [neru(f"a{q}", ["m5", "m5r", "m5"], at2(q * .112, .085), 1.95, 0, (0,)) for q in (-1, 1)]); sprop("aka", lambda: (batsu("a", at2(.112, -.030), 1.0), bbox("ak_s", (.004, .26, .010), at2(0, .045, .004), pmat("ch_w2", "#EDE8DC", .5, .02), r=.3)))
sprop("yakuman", lambda: tatsu("y", ["z5"] * 3 + ["z6"] * 3 + ["z7"] * 3, at2(0, .02), 1.45, lean=10)); sprop("betsu", lambda: hako("b", at2(.135, .140), int(SCORES[2]), 1.1))
def dodai():      # 表彰台（店の通路）。スコア・？・チップ
    for x, h, c, tx in ((-.80, .30, "#2F62C0", "スコア"), (0, .68, "#D9A62E", ""), (.80, .30, "#149AA3", "チップ")):
        y = -3.30; bbox("dd0" + c, (.76, .62, h), V3((x, y, h / 2)), pmat("dd" + c, c, .5, .03), r=.05); bbox("dd1" + c, (.79, .66, .035), V3((x, y, h + .012)), pmat("dd_w", "#F6F4EE", .5, .03), r=.2)
        if tx: o = text3d("ddt" + tx, tx, V3((x, y - .325, h / 2 - .005)), .19, pmat("dd_w", "#F6F4EE", .5, .03), ext=.004)
sprop("dare,ap_end", dodai); sprop("dare", lambda: text3d("hatena", "？", V3((0, -3.30, 1.66)), 1.7, pmat("ch_gold", "#FFC93A", .35, .03), ext=.045)); sprop("ap_end", lambda: text3d("no1", "1", V3((0, -3.625, .245)), .80, pmat("dd_w", "#F6F4EE", .5, .03), ext=.004))
# ---- 人 ----
for _o in PEOPLE["c1"]["root"].children_recursive:      # もも: 白っぽい服は、明るい店の光で肌の色に見える → もも色の服
    if _o.type == "MESH":
        for _i, _m in enumerate(_o.data.materials):
            if _m and _m.name.startswith("uni"): _o.data.materials[_i] = pmat("momo_fuku", "#E8687E", .75, .02)
            elif _m and _m.name.startswith("collar"): _o.data.materials[_i] = pmat("momo_eri", "#FFF4EE", .7, .02)
MOMO, TAKU, HINA, REN = "c1", "c2", "c3", "c0"; ALLT = [o for o in (*SETA, *SETB) if o.type == "MESH"]; SAIK = [o for o in bpy.data.objects if o.name.startswith("dice")]; YOTSU = ("c0", "c1", "c2", "c3")
def hitori(nm, face="joy", up=True, turn=0.0, hands=None):
    """奥の席に1人だけ（こちら向き）"""
    away(*[n for n in YOTSU if n != nm], "c17", "c18"); sit_as(nm, "c2", face, None, turn); B = PEOPLE[nm]["body"]
    if up or hands: pose_body(B, *[V3(x) for x in (hands or ((.27, -.66, 1.46), (-.27, -.66, 1.46)))]); B["head"].rotation_euler[2] = turn
def yonin(faces, order=(REN, TAKU, MOMO, HINA), back=0.0, ups=()):
    """4人が卓に着く。order＝手前・右・奥・左の席の人。back＝卓から離す（真上から見る時、頭が卓にかぶさらないように）"""
    away("c17", "c18")
    for s, (nm, f) in enumerate(zip(order, faces)):
        sit_as(nm, f"c{s}", f); PEOPLE[nm]["root"].location += V3(Rz(s) @ V3((0, -back, 0)))
        if s in ups: pose_body(PEOPLE[nm]["body"], V3((.27, -.66, 1.46)), V3((-.27, -.66, 1.46)))
def c_nage():
    KC[0] = 1.7; hitori(MOMO); M_ = at2(0, .120); tower(M_, 6); q = 0
    for a, h in ((V3((-.36, -.30, .98)), .16), (V3((.36, -.22, .96)), .26), (V3((.05, -.50, 1.02)), .12)):
        for k in (.14, .42, .70): fly(a, M_ + V3((0, 0, .05)), k + .05 * (q % 3) / 3, h, 0, 7 + q); q += 1
def c_nani(): KC[0] = 1.6; hitori(MOMO, "smile", False); p = tower(at2(-.130, .125), 13); chip(p + V3((.004, 0, .050)), (.42, .22, 1))
def c_itsu():
    away(*YOTSU, "c17", "c18"); KC[0] = 2.3
    for j, y in enumerate(I_Y): chip(at2(.128, y, .006 if j < 2 else .070), (0, 0, .3 * j) if j < 2 else (.45, .30, .3))
def c_ura():
    KC[0] = 1.35; hitori(TAKU, "worry", False, 0, ((.050, -.655, 1.225), (-.30, -.52, 1.05)))
    for j in range(3): chip(at2((j - 1) * (TW + .0014) * 2.7, -.060, .005 if j < 2 else .050), (0, 0, j) if j < 2 else (.5, .2, 1))
def c_ron(ron=False):
    KC[0] = 4.0; yonin(("worry", "n" if ron else "worry", "joy", "n" if ron else "worry"), back=.16, ups=(2,)); G_ = at2(-.05, .245)
    for a in ((0, -.40),) if ron else ((0, -.40), (.40, 0), (-.40, 0)):
        for j, k in enumerate((.12, .42, .72)): p = V3((*a, T0_ + .03)).lerp(G_, k); chip(p + V3((0, 0, .03 + .03 * j)), (0, 0, j))
def c_aka(): KC[0] = 1.7; hitori(REN, "worry", False, .0, ((.20, -.60, 1.18), (-.20, -.60, 1.18))); chip(at2(-.112, -.040, .005), (0, 0, .2)); chip(at2(-.104, -.030, .045), (.4, .2, .9))
def c_yakuman():
    KC[0] = 1.5; hitori(MOMO); r = random.Random(5)
    for i in range(30): z = r.random(); chip((r.uniform(-.40, .40), r.uniform(.00, .50), 1.00 + .85 * z), (r.uniform(-1.4, 1.4), r.uniform(-1.4, 1.4), r.uniform(0, 6)))
    for i in range(16): x = r.uniform(-.34, .34); chip(at2(x, r.uniform(.10, .22), .005 + .009 * (i % 3)), (0, 0, i))
def c_betsu(): KC[0] = 2.1; hitori(REN); [tower(at2(x, y), n, 0, j) for j, (x, y, n) in enumerate(((-.225, .165, 11), (-.118, .185, 15), (-.165, .060, 7)))]
def c_dare(end=False):
    KC[0] = 2.0; [away(f"c{i}") for i in range(19)]
    def on(nm, x, h, f, hd, y=-3.30, turn=0.0): stand(nm, (x, y), FRONT_, hd, f, turn=turn); PEOPLE[nm]["root"].location.z += h
    if end: on(TAKU, -.80, .33, "smile", (UPR, LH0)); on(REN, .80, .33, "joy", (RH0, UPL)); on(MOMO, 0, .71, "joy", (UPR, UPL)); on(HINA, 0, 0, "smile", (RH0, LH0), -4.10)
    else: on(TAKU, -.80, .33, "joy", (UPR, LH0)); on(REN, .80, .33, "joy", (RH0, UPL)); stand(MOMO, (0, -4.45), FRONT_, ((.050, -.60, 1.16), LH0), "n", turn=.32); PEOPLE[MOMO]["body"]["head"].rotation_euler[0] += .12
    [tower((x, -3.54, .332), n, 0, j) for j, (x, n) in enumerate(((1.10, 15), (1.01, 11), (-1.10, 4)))]
def c_yaru(): KC[0] = 2.6; yonin(("n", "smile", "joy", "smile"), back=.04, ups=(2,)); [tower(V3(Rz(s) @ V3((.255, -.255, 0))) + V3((0, 0, T0_)), 10, 0, s) for s in range(4)]
# ---- 明かり: 夜の店。卓の上だけ明るくして、まわりは落とす ----
AK = []
for nm_, p_, e_, c_, sz in (("ck_key", (.10, -.30, 2.02), 26, "#FFE3BC", .55), ("ck_rim", (-.75, 1.45, 1.95), 22, "#9FC4FF", .50), ("ck_rim2", (.80, 1.40, 1.90), 18, "#FFC58A", .50), ("ck_fill", (0, -1.30, 1.25), 5, "#FFE9D2", .9)):
    L_ = bpy.data.lights.new(nm_, "AREA"); L_.size = sz; L_.energy = e_; L_.color = hexc(c_)[:3]; o_ = bpy.data.objects.new(nm_, L_); add(o_); o_.location = p_; o_.rotation_euler = (V3((0, .25, .95)) - V3(p_)).to_track_quat("-Z", "Y").to_euler(); o_.visible_camera = False; AK.append((o_, e_))
LF = bpy.data.lights.new("ck_mae", "AREA"); LF.size = 2.2; LF.energy = 170; LF.color = hexc("#FFE6C8")[:3]; MAE = bpy.data.objects.new("ck_mae", LF); add(MAE); MAE.location = (-1.2, -7.4, 2.5); MAE.rotation_euler = (V3((0, -3.4, .95)) - MAE.location).to_track_quat("-Z", "Y").to_euler(); MAE.visible_camera = False      # 表彰台の場面: 前から顔を照らす
def yoru(k=.10, key=1.0, exp=.10):
    for o, e0 in LE0: o.data.energy = 0 if o in KWL else e0 * k
    for L, e_ in LAMPS: L.energy = e_ * k
    for n_ in WARM.node_tree.nodes:
        for i_ in n_.inputs:
            if i_.name in ("Strength", "Emission Strength"): i_.default_value = WARM0 * max(.10, k)
    for o, e in AK: o.data.energy = e * key; o.hide_render = key <= 0
    w.node_tree.nodes["Background"].inputs[1].default_value = .10 if k < .5 else 1.0; moon.energy = 0 if k < .5 else 2.6; sc.view_settings.exposure = exp
_bf = _BF0; YORI = ("nage", "nani", "itsu", "ura", "aka", "yakuman", "betsu")
def before(nm, u=None, d=1.0):
    _bf("jansou" if nm not in ("dare", "ap_end") else "ap_end"); sparkle(-1, 0, (0, 0, 0), 1); CI[0] = 0; vis(CHIPS, False); [vis(L, False) for L in S_ON.values()]; vis(S_ON.get(nm, ()), True); vis(ALLT, nm == "yaru"); vis(SAIK, nm not in YORI); vis(LIDS, nm not in YORI); vis([DAI], nm in YORI)
    vis([o for o in bpy.data.objects if o.name.startswith("emat")], nm not in ("dare", "ap_end")); MAE.hide_render = nm not in ("dare", "ap_end")
    if nm in ("dare", "ap_end"): yoru(.30, 0, .15)
    else: vis(FRONT, True); vis(HIDE_M, nm in ("ron", "ron1", "yaru")); yoru()
    vis(CEIL, nm not in ("ron", "ron1", "yaru")); vis([o for o in OVER], nm not in ("ron", "ron1", "yaru")); vis([o for o in bpy.data.objects if o.name.startswith("lpM")], False)
STILL = {"nage": (c_nage, ((.02, -.62, 1.40), (-.01, .40, 1.03), 47, 11)), "nani": (c_nani, ((0, -.40, 1.24), (0, .34, .92), 41, 9)), "itsu": (c_itsu, ((0, -.10, 1.66), (0, .012, .76), 78, 16)), "ura": (c_ura, ((0, -.56, 1.14), (0, .30, .97), 46, 9)),
    "ron": (c_ron, ((0, -.10, 3.75), (0, -.02, .76), 66, 16)), "ron1": (lambda: c_ron(True), ((0, -.10, 3.75), (0, -.02, .76), 66, 16)), "aka": (c_aka, ((0, -.52, 1.56), (0, .22, .93), 41, 9)), "yakuman": (c_yakuman, ((0, -.66, 1.12), (0, .30, 1.06), 44, 9)), "betsu": (c_betsu, ((0, -.52, 1.28), (0, .36, 1.00), 43, 9)),
    "dare": (c_dare, ((0, -8.2, 1.35), (0, -3.3, .92), 78, 8)), "yaru": (c_yaru, ((.0, -1.75, 2.95), (.0, .05, .82), 58, 11)), "ap_end": (lambda: c_dare(True), ((0, -8.2, 1.35), (0, -3.3, .92), 78, 8))}
AGE = dict(nage=.10, nani=.075, itsu=.06, ura=.115, aka=.08, yakuman=.13, betsu=.115, dare=.03, ap_end=-.115)      # 見せる物を、字幕（高さ .70〜.76）より上に上げる分（画面の高さに対して）
def egaku(names, out):
    """静止画を描く。返すのは {場面: 頭の場所}"""
    H_o = {}; os.makedirs(out, exist_ok=True)
    for nm in names: t0 = time.time(); cam_data.shift_y = -AGE.get(nm, 0) * (16 / 9 if cam_data.sensor_fit == "HORIZONTAL" else 1); o = still(nm); fp = os.path.join(out, nm + ".png"); json.dump(o, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); H_o[nm] = o; print("STILL", nm, round(time.time() - t0), flush=True)
    return H_o
if not _KURI_ON:
    if arg("--timeline", ""):      # 動画（daihon.py chip --timeline の出力）。動きは chip_v.py
        from ugoki import *
        for f_ in ("daihon3d.py", "chip_v.py"): exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f_), encoding="utf-8").read(), f_, "exec"))
        sys.exit(0)
    if arg("--kuri", ""): kuri(globals(), os.path.join(os.path.dirname(os.path.abspath(__file__)), "chip3d.py"), arg("--kuri", ""), "egaku"); sys.exit(0)
    egaku([n for n in (arg("--frames", "") or ",".join(STILL)).split(",") if n in STILL], os.path.join(OUT, "chip"))

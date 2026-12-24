# -*- coding: utf-8 -*-
"""「チップありの麻雀」（2026-12-24 ユーザーの依頼。台本は daihon.py の chip・事実の元は docs/video-ideas.md）。scene.py --scene chip
店・全自動卓・人は hataraku3d.py（＝雀荘の動画の店）を読んで、主役の卓の4人と、チップ・手牌・表彰台だけを足す。
人: もも＝c1（奥の席・こちら向き。アガる人／合わせて1位）・たくみ＝c2（右）・ひなた＝c3（左）・れん＝c0（手前の席。スコアはラス、チップは1位）
  … scene.py --scene chip --frames "nage,ron" … で静止画（出力は <出力先>/chip/<場面>.png と、頭の場所の .json）
チップは、アプリの「チップ」の印と同じ形（緑に白いしま）。お金を思わせる形（硬貨・札・カジノの字）にしない
"""
_q = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hataraku3d.py"), encoding="utf-8").read(); _e = "if arg(\"--timeline\", \"\"):"; assert _q.count(_e) == 1; exec(compile(_q[:_q.index(_e)], "hataraku3d.py", "exec"))
CR, CH = .0205, .0056      # チップの半径・厚み（本物の麻雀用のチップに近い 41mm）
def chip_mesh(name, c1, c2="#F7F5EC"):
    """丸いチップ: ふちに白いしま8本・表に細い輪。角は丸い"""
    m1, m2, m3 = pmat("ch_" + name, c1, .38, .03), pmat("ch_w", c2, .4, .02), pmat("ch_f" + name, c1, .5, .02); n = 48; P_ = [(0, 0), (CR * .52, 0), (CR * .58, .0004), (CR * .66, .0004), (CR * .72, 0), (CR - .0012, 0), (CR, .0012), (CR, CH - .0012), (CR - .0012, CH), (CR * .72, CH), (CR * .66, CH - .0004), (CR * .58, CH - .0004), (CR * .52, CH), (0, CH)]; V, F, M = [], [], []
    for r, z in P_:
        for a in range(n): t = math.tau * a / n; V.append((r * math.cos(t), r * math.sin(t), z - CH / 2))
    for j in range(len(P_) - 1):
        for a in range(n): b = (a + 1) % n; F.append((j * n + a, j * n + b, (j + 1) * n + b, (j + 1) * n + a)); s = (a % 6) in (0, 1); M.append(1 if (s and 4 <= j <= 8) or j in (2, 10) else 0)
    me = bpy.data.meshes.new("chip_" + name); me.from_pydata(V, [], F); [me.materials.append(x) for x in (m1, m2)]; [setattr(p, "material_index", k) for p, k in zip(me.polygons, M)]; [setattr(p, "use_smooth", True) for p in me.polygons]; me.validate(); me.update(); return me
CM = [chip_mesh("a", "#1C8C94"), chip_mesh("b", "#E8743B"), chip_mesh("c", "#4A74C9"), chip_mesh("d", "#D9A62E")]; CHIPS = []; CI = [0]
def chip(p, rot=(0, 0, 0), kind=0):
    """チップを1枚置く（毎コマ、使う数だけ取り出す）"""
    k = CI[0]; CI[0] += 1
    if k >= len(CHIPS): o = bpy.data.objects.new(f"chip{k:03d}", CM[kind]); add(o); CHIPS.append(o)
    o = CHIPS[k]; o.data = CM[kind]; o.hide_render = False; o.location = V3(p); o.rotation_euler = rot; return o
def tower(p, n, kind=0, seed=0, lean=0.0):
    """チップの柱。少しずつずれて積まれる。返すのは、てっぺんの場所"""
    r = random.Random(seed + 11); p = V3(p)
    for i in range(n): chip(p + V3((r.uniform(-.0011, .0011) + lean * (i / 20) ** 2, r.uniform(-.0011, .0011), CH / 2 + i * CH)), (0, 0, r.uniform(0, 6)), kind)
    return p + V3((0, 0, n * CH))
SEATP_ = lambda s, x, y: V3(Rz(s) @ V3((x, y, 0))) + V3((0, 0, TOP + .001)); TRAY_ = lambda s: SEATP_(s, .285, -.345)      # 席 s の、右手の先のチップの置き場
def arc(a, b, k, h): q = V3(a).lerp(V3(b), k); return q + V3((0, 0, 4 * h * k * (1 - k)))
def fly(a, b, k, h=.20, kind=0, seed=0): r = random.Random(seed); return chip(arc(a, b, k, h), (r.uniform(-1, 1) * 2.6 * math.sin(math.pi * k), r.uniform(-1, 1) * 2.6 * math.sin(math.pi * k), r.uniform(0, 6)), kind)
# ---- 手牌・ドラ表示・リーチ棒 ----
def row(key, codes, C, s=0, gap_=.0012, back=BK_A, yoko=(), k=1.0, glow_=()):
    """表向きの牌の列（席 s から読める向き）。yoko＝横向きの番号・glow_＝下に光を敷く番号"""
    L = []; w = [(TL if i in yoko else TW) * k + gap_ for i in range(len(codes))]; x = -sum(w) / 2
    for i, c in enumerate(codes):
        o = bpy.data.objects.new(f"cr_{key}{i}", deck_mesh(c, back)); add(o); q = V3((x + w[i] / 2, -(TL - TW) / 2 * k if i in yoko else 0, 0)); o.location = V3(C) + V3(Rz(s) @ q) + V3((0, 0, TT / 2 * k)); o.scale = (k,) * 3; o.rotation_euler = (0, 0, s * math.pi / 2 + (math.pi / 2 if i in yoko else 0)); L.append(o)
        if i in glow_: L.append(bbox(f"cg_{key}{i}", ((TW + .006) * k, (TL + .006) * k, .0016), o.location - V3((0, 0, TT / 2 * k - .0010)), glow("cg_y", "#FFD35A", 5.0), (0, 0, s * math.pi / 2), r=.2))
        x += w[i]
    return L
def bou1000(key, C, a=0.0): e = bpy.data.objects.new("rb_" + key, None); add(e); e.location = V3(C) + V3((0, 0, .0045)); e.rotation_euler = (0, 0, a); b = bbox("rb1", (.112, .0125, .0088), V3((0, 0, 0)), STICKW, (0, 0, 0), e, r=.3); d = cyl_p("rb2", .0036, .0092, V3((0, 0, 0)), pmat("sk_rd", "#D0342C", .5, .02), e); return [e, b, d]
FT = V3((0, .02, TOP + .0008)); S_ON = {}
def sprop(keys, f):
    a = set(bpy.data.objects); f(); L = [o for o in bpy.data.objects if o not in a]
    for k in keys.split(","): S_ON.setdefault(k, []).extend(L)
KOKU = ["m2", "m3", "m4", "p5r", "p6", "p7", "s8", "s8", "s8", "s3", "s4", "s5", "z6", "z6"]      # 一発・裏ドラ1枚・赤1枚の例（ツモは s5）
sprop("nage", lambda: row("n", KOKU, V3((0, .245, TOP + .0008)), 0, k=1.0))
sprop("itsu", lambda: (row("i", KOKU, FT + V3((0, -.030, 0)), 0, glow_=(3,)), row("d", ["m9", "z2"], FT + V3((.115, .060, 0)), 0), bou1000("i", FT + V3((-.105, .062, 0)))))
sprop("ura", lambda: (row("u", KOKU, FT + V3((0, -.030, 0)), 0, glow_=(6, 7, 8)), row("ud", ["s7"], FT + V3((0, .062, 0)), 0, k=1.35, glow_=(0,))))
sprop("aka", lambda: [(row(f"a{s}", ["m5", "m5r", "m5"], FT + V3((s * .125, -.01, 0)), 0, yoko=(0,), k=1.25, glow_=(1,)),) for s in (-1, 1)])
sprop("yakuman", lambda: row("y", ["z5", "z5", "z5", "z6", "z6", "z6", "z7", "z7", "z7", "m2", "m3", "m4", "p8", "p8"], V3((0, .245, TOP + .0008)), 0, glow_=tuple(range(9))))
def dodai():      # 表彰台（店の通路）。スコア・？・チップ
    for x, h, c, tx in ((-.82, .30, "#2F62C0", "スコア"), (0, .46, "#D9A62E", "？"), (.82, .30, "#1C8C94", "チップ")):
        y = -3.30; bbox("dd0", (.72, .60, h), V3((x, y, h / 2)), pmat("dd" + c, c, .5, .03), r=.05); bbox("dd1", (.76, .64, .035), V3((x, y, h + .012)), pmat("dd_w", "#F6F4EE", .5, .03), r=.2); o = text3d("ddt" + tx, tx, V3((x, y - .305, h / 2)), .14 if len(tx) > 1 else .30, pmat("dd_w", "#F6F4EE", .5, .03), ext=.004); o.data.size = .145 if len(tx) > 1 else .30
sprop("dare,ap_end", dodai)
# ---- 人を卓に着かせる ----
MOMO, TAKU, HINA, REN = "c1", "c2", "c3", "c0"; ALLT = [o for o in (*SETA, *SETB)]
def table_off(): vis([o for o in ALLT if o.type == "MESH"], False); vis([o for o in bpy.data.objects if o.name.startswith(("dice", "chM0", "sdM0"))], False)
W4 = (V3((.36, -.50, 1.42)), V3((-.36, -.50, 1.42)))
def seats(faces=("joy", "worry", "worry"), hands=(None, None, None), turn=(0, .30, -.30), ren=False):
    """もも＝奥・たくみ＝右・ひなた＝左。れん（手前）は、画面をふさぐので、いる時だけ"""
    for nm, other, f, h, t in zip((MOMO, TAKU, HINA), ("c2", "c1", "c3"), faces, hands, turn): sit_as(nm, other, f, h, t)
    sit_as(REN, "c0", "worry") if ren else away(REN)
    away("c17", "c18")
def both_up(nm): q = PEOPLE[nm]; pose_body(q["body"], V3((.26, -.70, 1.42)), V3((-.26, -.70, 1.42)))
def three_to(k0, dst, n=3, h=.22, sp=.10, who=(1, 3, 0)):
    """3人（右・左・手前）の手元から、n 枚ずつ dst へ。k0＝進み具合（0〜1＋ずれ）"""
    j = 0
    for s in who:
        for i in range(n): k = max(0.0, min(1.0, k0 - sp * i - .03 * (s % 2))); a = TRAY_(s) + V3((0, 0, .03 + .012 * i)) if s else V3((.05 - .04 * i, -.62, TOP + .16)); fly(a, V3(dst) + V3((0, 0, CH * (j % 9))), k, h, 0, 40 + j) if 0 < k < 1 else None; j += 1
MT_ = TRAY_(2)      # もものチップの置き場（奥の席の右手＝画面の左）
def c_nage(): seats(); both_up(MOMO); tower(MT_, 20); [tower(TRAY_(s), 17, 0, s) for s in (1, 3)]; three_to(.80, MT_ + V3((0, 0, .13)))
def c_nani(): seats(("smile", "n", "n")); tower(MT_, 29); hako(); fly(MT_ + V3((.10, -.10, .10)), MT_ + V3((0, 0, .17)), .55, .03, 0, 3)
def hako(): vis(S_ON["nani"], True)
def _hako():      # 点棒の箱（もも の左手の先＝画面の右）
    p = SEATP_(2, -.255, -.335); bbox("hk0", (.150, .118, .020), p + V3((0, 0, .010)), pmat("hk_d", "#23282D", .4, .03), r=.06)
    for k, (v, n, c) in enumerate(TENBO):
        for j in range(n): bbox(f"hk1{k}{j}", (.0068, .100, .0068), p + V3((-.055 + k * .036 + (j % 3) * .0082 - .008, 0, .024 + .007 * (j // 3))), STICKW, r=.3); bbox(f"hk2{k}{j}", (.0072, .012, .0072), p + V3((-.055 + k * .036 + (j % 3) * .0082 - .008, 0, .0242 + .007 * (j // 3))), pmat("hkc" + c, c, .4, .02), r=.2)
sprop("nani", _hako)
def c_itsu(): away(MOMO, TAKU, HINA, REN, "c17", "c18"); [fly(p + V3((0, 0, .10)), p + V3((0, 0, .05)), .5, .012, 0, j) if j < 2 else chip(p + V3((0, 0, CH / 2)), (0, 0, .4)) for j, p in enumerate((FT + V3((-.105, .118, 0)), FT + V3((.129, .118, 0)), FT + V3((-.093, -.090, 0))))]
def c_ura(): away(MOMO, TAKU, HINA, REN, "c17", "c18"); [chip(FT + V3((-.0132 + (k - .5) * .044 - .012 + .02, -.092, CH / 2 + (.045 if k == 2 else 0))), (.5 if k == 2 else 0, .3 if k == 2 else 0, k)) for k in range(3)]
def c_ron():
    seats(("joy", "n", "n"), ren=True)
    for s in range(4): sit_as((REN, TAKU, MOMO, HINA)[s], f"c{s}", "joy" if s == 2 else "worry"); tower(TRAY_(s), 29 if s == 2 else 17, 0, s)
    c = SEATP_(2, 0, -.20)
    for s in (0, 1, 3): [chip(SEATP_(s, 0, -.30).lerp(c, .28 + .20 * i) + V3((0, 0, .02)), (0, 0, i), 0) for i in range(3)]
def c_aka(): away(MOMO, TAKU, HINA, REN, "c17", "c18"); chip(FT + V3((-.125, -.098, CH / 2)), (0, 0, .3)); chip(FT + V3((.125, -.098, CH / 2)), (0, 0, .3), 0)
def c_yakuman():
    seats(("joy", "worry", "worry")); both_up(MOMO); tower(MT_, 24, 0, 0, .006); r = random.Random(3)
    for i in range(24): chip((r.uniform(-.38, .38), r.uniform(-.22, .34), TOP + .10 + .62 * r.random()), (r.uniform(-2, 2), r.uniform(-2, 2), r.uniform(0, 6)), 0)
def c_betsu():
    sit_as(REN, "c2", "joy", turn=0); sit_as(TAKU, "c1", "n", turn=.45); sit_as(MOMO, "c3", "n", turn=-.45); away(HINA, "c17", "c18"); both_up(REN); [tower(SEATP_(2, .20 + .052 * j, -.30 - .012 * j), n, 0, j) for j, n in enumerate((18, 26, 14))]; tower(TRAY_(1), 6, 0, 5); tower(TRAY_(3), 9, 0, 6)
def c_dare(end=False):
    away("c17", "c18"); [away(f"c{i}") for i in range(19)]; k4 = 1.4
    def on(nm, x, h, f, hd, y=-3.30, turn=0.0): stand(nm, (x, y), FRONT_, hd, f, turn=turn); PEOPLE[nm]["root"].location.z += h
    if end: on(TAKU, -.82, .33, "smile", (UPR, LH0)); on(REN, .82, .33, "joy", (RH0, UPL)); on(MOMO, 0, .49, "joy", (UPR, UPL)); on(HINA, -.40, 0, "smile", (UPR, LH0), -3.98)
    else: on(TAKU, -.82, .33, "joy", (UPR, LH0)); on(REN, .82, .33, "joy", (RH0, UPL)); stand(MOMO, (.02, -4.10), FRONT_, (((.05, -.60, 1.14)), LH0), "n", turn=.35); PEOPLE[MOMO]["body"]["head"].rotation_euler[0] += .10
    [tower((.82 + .30, -3.58, .335), 34, 0, 1), tower((.82 + .245, -3.60, .335), 28, 0, 2), tower((-.82 - .29, -3.58, .335), 13, 0, 3)]
def c_yaru():
    seats(("joy", "smile", "smile"), (V3((.36, -.52, 1.40)), None, None), (0, .55, -.55)); [tower(TRAY_(s), 20, 0, s) for s in (1, 2, 3)]
STILL = {"nage": (c_nage, ((.02, -1.62, 1.74), (.02, .16, .90), 34, 8)), "nani": (c_nani, ((.02, -.52, 1.24), (.02, .40, .80), 40, 8)), "itsu": (c_itsu, ((0, -.62, 1.60), (0, .035, .765), 62, 11)), "ura": (c_ura, ((0, -.62, 1.60), (0, .020, .765), 66, 11)),
    "ron": (c_ron, ((0, -.62, 3.05), (0, -.02, .76), 47, 8)), "aka": (c_aka, ((0, -.62, 1.60), (0, -.01, .765), 62, 11)), "yakuman": (c_yakuman, ((.16, -1.52, 1.52), (.0, .14, .96), 34, 8)), "betsu": (c_betsu, ((-.14, -1.62, 1.66), (.02, .20, .94), 36, 8)),
    "dare": (c_dare, ((0, -8.2, 1.62), (0, -3.3, .92), 62, 8)), "yaru": (c_yaru, ((.10, -2.30, 1.98), (.0, .06, .92), 46, 6.3)), "ap_end": (lambda: c_dare(True), ((0, -8.4, 1.72), (0, -3.3, 1.0), 62, 8))}
_bf = before
def before(nm, u=None, d=1.0):
    _bf("jansou" if nm not in ("dare", "ap_end") else "ap_end"); CI[0] = 0; vis(CHIPS, False); [vis(L, False) for L in S_ON.values()]; vis(S_ON.get(nm, ()), True); table_off()
    if nm not in ("dare", "ap_end"): vis([o for o in FRONT], True)
ask = [n for n in (arg("--frames", "") or ",".join(STILL)).split(",") if n in STILL]
for nm in ask:
    os.makedirs(os.path.join(OUT, "chip"), exist_ok=True); t0 = time.time(); o = still(nm); fp = os.path.join(OUT, "chip", nm + ".png"); json.dump(o, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", nm, round(time.time() - t0), flush=True)

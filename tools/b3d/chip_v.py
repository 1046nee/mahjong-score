# -*- coding: utf-8 -*-
"""「チップありの麻雀」の**動きとカメラ**。chip3d.py が読む（場所・人・物・山の計算は chip3d.py、時刻は daihon.py の --timeline、部品は ugoki.py）。v_場面(u, d)＝u は場面の頭からの秒。
カメラは、言っている物へ寄る。1つの場面の中でも CUT で切り替える"""
import daihon as _dh
MV_ = dict(op=.68, nani=.36, itsu=.40, riichi=.60, yaku=.70, lasu=.68, kime=.40, naki=.50, nijuu=.40, harau=.60, owari=.50, dare=.50, ap_calc=.32, ap_g=.68, ap_rank=.68, ap_end=.72)
_dh.MOVE["chip"] = MV_      # 声のあとに、動きを見せる秒（clip_chip.py も、この1行を読む）。daihon.py の WAIT と同じ長さ＝作った動きの速さのまま（山のくずれ方が、本物の速さに見える）
_TL = json.load(open(arg("--timeline", ""), encoding="utf-8")); DUR = {s["key"]: s["t"][1] - s["t"][0] for s in _TL}; SAY = {s["key"]: [x[0] - s["t"][0] for x in s["say"]] for s in _TL}
def ika(s, u, a=.02): HD(ZA[s]).rotation_euler[0] += iki(u, s, a)
def kubi(s, yoko=0.0, tate=0.0, naname=0.0): h = HD(ZA[s]); h.rotation_euler[2] += yoko; h.rotation_euler[0] += tate; h.rotation_euler[1] += naname
def osu_te(s, C, u, t0, t1, sd="R"):
    """渡す手: チップの束 C（真ん中）のうしろに、手をそえて押す。t1 で手をはなして、ふちへ戻す"""
    b = Rz(s) @ V3((0, -1, 0)); k = ease(sg(u, t1, t1 + .30)); rest = SEKI(s, .048, -.43, .020); return (V3(C) + b * .052 + V3((0, 0, .020))).lerp(rest, k) if u > t0 else rest.lerp(V3(C) + b * .052 + V3((0, 0, .020)), ease(sg(u, t0 - .25, t0)))
def mannaka(L): return sum((V3(p) for p in L), V3((0, 0, 0))) / len(L)
def hashira20(n=(20, 20, 20, 20), seed=0): [tower(SEKI(s, YAMA_X, YAMA_Y), n[s], 40 + s) for s in range(4) if n[s]]
# ---- 0 裏ドラをめくる → 3人から3枚ずつ → 山がくずれる ----
def ura(u, t=.30, dt=.30):
    o = bpy.data.objects["cr_d1"]; k = ease(sg(u, t, t + dt)); a = math.pi * (1 - k); o.rotation_euler = (0, a, 0); o.location = at2(.0125 + .0, URA_Y, TT / 2 + .034 * math.sin(math.pi * k))
def v_op(u, d):
    suwaru_(("n", "n" if u < 1.2 else "worry", "n" if u < 1.2 else "wow", "n" if u < 1.2 else "worry"), inai=(0,)); ura(u); t8 = .72
    for j in range(3): bpy.data.objects[f"cr_n{6 + j}"].location.z = T0_ + TT / 2 + .018 * tap(u, t8 + .13 * j, .26)
    hashira20((0, 17, 17, 17)); L = yama("op", u); t0 = 1.72
    for s, a in ((2, 0), (3, 3), (1, 6)): dt = {2: 0, 3: .10, 1: .20}[s]; te(s, osu_te(s, mannaka(L[a:a + 3]), u, t0 + dt, 2.02 + dt + .17)); kubi(s, 0, .10 + .05 * math.sin(u * 2 + s))
# ---- 1 チップって何 ----
def v_nani(u, d):
    suwaru_(("joy" if u > SAY["nani"][2] else "smile", "n", "n", "n"), inai=(1, 2, 3)); yama("op", 4.55); ura(9); k = ease(sg(u, SAY["nani"][2] - .1, SAY["nani"][2] + .2)); te(0, SEKI(0, .15, -.44, .02 + .22 * k), SEKI(0, -.15, -.44, .02 + .22 * k)); kubi(0, .10 * math.sin(u * 2), .10 + un(u, .5, 2, .10))
# ---- 2 もらえる時は4つ ----
def v_itsu(u, d):
    suwaru_(("n",) * 4, inai=(0, 1, 2, 3)); s = SAY["itsu"]; T4 = (s[0] + .02, s[0] + .52, s[1] + .02, s[1] + .56); [chip(at2(ICX, I_Y[j], CH / 2), Quaternion(Z3, .3 * j)) for j in range(3)]; tower(at2(ICX, I_Y[3]), 10, 7)
    for j, L in enumerate((("rb_i0",), ("cr_i1a", "cr_i1b"), ("cr_i2",), ("cr_i30", "cr_i31", "cr_i32"))):
        for n in L: o = bpy.data.objects[n]; o.location.z = Z_IT[n] + .022 * tap(u, T4[j], .30)
Z_IT = {n: bpy.data.objects[n].location.z for n in ("rb_i0", "cr_i1a", "cr_i1b", "cr_i2", "cr_i30", "cr_i31", "cr_i32")}
# ---- 3 リーチ ----
def v_riichi(u, d):
    t = .55; k = ease(sg(u, .05, t)); o = bpy.data.objects["rb_r"]; a, b = SEKI(1, .0, -.235, .012), SEKI(1, 0, -.185); suwaru_(("n", "joy" if u > t else "n", "wow" if u > t + .1 else "n", "wow" if u > t + .15 else "n"), inai=(0, 3)); hashira20((20, 20, 20, 20)); o.location = a.lerp(b, k) + V3((0, 0, .0044 + .020 * math.sin(math.pi * k)))
    te(1, o.location + Rz(1) @ V3((.0, -.05, .016)) if u < t + .1 else (o.location + Rz(1) @ V3((.0, -.05, .016))).lerp(SEKI(1, .05, -.43, .02), ease(sg(u, t + .1, t + .4)))); kubi(1, 0, .06); w = ease(sg(u, t + .05, t + .25)); te(2, SEKI(2, .135, -.36, .02 + .09 * w).lerp(SEKI(2, .05, -.43, .02), 1 - w)); kubi(2, .55 * w, .05 - .10 * w + .02 * math.sin(u * 16) * w); PEOPLE[REN]["root"].location.z += .018 * tap(u, t + .05, .22)
# ---- 4 役満: 3人から5枚ずつ → 1本に積む → くずれる ----
def v_yaku(u, d):
    L = yama("yaku", u); suwaru_(("n", "worry", "smile" if u < 2.05 else "joy" if u > 2.9 else "wow", "worry"), inai=(0,)); hashira20((15, 15, 20, 15)); G_ = [mannaka(L[i:i + 5]) for i in (0, 5, 10)]
    for s, i, t0 in ((1, 0, .30), (3, 1, .36)): te(s, osu_te(s, G_[i], u, .04 + .06 * i, t0 + .22)); kubi(s, 0, .08 + .06 * sg(u, 2, 2.2))
    up = ease(sg(u, 2.12, 2.36)); b = W_(2, 0, -1); sb = Rz(2) @ V3((1, 0, 0)); hr, hl = SEKI(2, .07, -.40, .05), SEKI(2, -.07, -.40, .05)      # れんの手: 束を、左から、右から、柱に乗せる
    kl = sg(u, .85, 1.0) * (1 - sg(u, 1.30, 1.42)); kr = sg(u, 1.2, 1.32) * (1 - sg(u, 1.66, 1.78)); gl, gr = (G_[1], G_[2])
    hl = hl.lerp(gl + b * .030 - sb * .040 + V3((0, 0, .012)), ease(kl)); hr = hr.lerp(gr + b * .030 + sb * .040 + V3((0, 0, .012)), ease(kr)); w = .02 * math.sin(u * 15) * up; te(2, hr.lerp(SEKI(2, .24, -.50, .36 + w), up), hl.lerp(SEKI(2, -.24, -.50, .36 - w), up)); kubi(2, .05 * math.sin(u * 3), .14 * (1 - up) - .06 * up)
# ---- 5 ラスでも、チップで1位 ----
def v_lasu(u, d):
    s = SAY["lasu"]; up = ease(sg(u, s[1] + .05, s[1] + .35)); suwaru_(("n", "n", "worry" if up < .3 else "joy", "n"), inai=(0, 1, 3)); yama("lasu", u); w = .02 * math.sin(u * 13) * up; te(2, SEKI(2, .17, -.43, .02).lerp(SEKI(2, .25, -.50, .36 + w), up), SEKI(2, -.17, -.43, .02).lerp(SEKI(2, -.25, -.50, .36 - w), up)); kubi(2, .10 * math.sin(u * 2) * (1 - up), .26 * (1 - up) - .05 * up, .10 * (1 - up))
# ---- 6〜8 始める前に決める3つ ----
def v_kime(u, d):
    suwaru_(("n", "smile", "smile", "smile"), inai=(0,)); hashira20(); [kubi(s, 0, .14 + un(u, .9 + .12 * s, 2, .10)) for s in (1, 2, 3)]; [ika(s, u) for s in (1, 2, 3)]
def v_naki(u, d):
    s = SAY["naki"]; suwaru_(("n", "n", "worry" if u > s[1] - .2 else "n", "n"), inai=(0, 1, 3)); k = ease(sg(u, .25, .70)) - .55 * ease(sg(u, 1.0, 1.25)) + .40 * ease(sg(u, 1.45, 1.70)) - .45 * ease(sg(u, 1.95, 2.2)); C = SEKI(2, .0, -.300).lerp(SEKI(2, .0, -.225), k); chip(C + V3((0, 0, CH / 2)), Quaternion(Z3, .4)); tower(SEKI(2, YAMA_X, YAMA_Y), 19, 42); te(2, C + Rz(2) @ V3((0, -.046, .020))); kubi(2, .16 * math.sin(u * 2.6), .14, .16 * ease(sg(u, s[1] - .1, s[1] + .2)))
def v_nijuu(u, d):
    suwaru_(("smile",) * 4, inai=(2,)); hashira20(); [kubi(s, 0, .10 + un(u, SAY["nijuu"][1] + .1 * s, 1, .12)) for s in (0, 1, 3)]; [ika(s, u) for s in (0, 1, 3)]
# ---- 9 だれが払う ----
def taba(s, E_, u, t0, n=3, seed=0, z0=17):
    """席 s の人が、自分の柱の上から n枚を重ねたまま取って、E_ まですべらせる。返すのは、束の真ん中"""
    top, A = SEKI(s, YAMA_X, YAMA_Y, CH * z0 + .0009), SEKI(s, OSU_X, OSU_Y); k = ease(sg(u, t0, t0 + .28)); c = top.lerp(A, k) + V3((0, 0, .022 * math.sin(math.pi * k))); g = sg(u, t0 + .28, t0 + .85); g = g * g * (3 - 2 * g) if g < .5 else 1 - .5 * (2 - 2 * g) ** 2; c = c.lerp(V3(E_), g) if g > 0 else c; [chip(c + V3(((i - 1) * .011, (i - 1) * .005, CH * (i + .5) + .00005 * i)), Quaternion(Z3, .7 * i + seed)) for i in range(n)]; return c + V3((0, 0, CH * n / 2))
def v_harau(u, d):
    """見る人がアガった人。ロン＝振った1人（向かい）から3枚。ツモ＝3人から3枚ずつ"""
    m = SAY["harau"][3] - .08; ts = u >= m; v = u - m if ts else u; suwaru_(("n", "worry" if ts else "smile", "worry", "worry" if ts else "smile"), inai=(0,) if ts else (0, 1, 3)); hashira20((0, 17, 17, 17) if ts else (0, 0, 17, 0))
    for j, (s, x) in enumerate(((2, 0), (3, -.070), (1, .070)) if ts else ((2, 0),)): t0 = .08 + .07 * j if ts else .62; te(s, osu_te(s, taba(s, at2(x, -.130 if ts else -.060), v, t0, 3, s), v, t0 - .02, t0 + .55)); kubi(s, 0, .12)
# ---- 10 合計を確かめる ----
MAI = ((29, ((12, 0, 0), (10, .062, .006), (7, .030, .058))), (13, ((8, 0, 0), (5, .060, .004))), (34, ((12, 0, 0), (12, .062, .004), (10, .030, .058))), (4, ((4, 0, 0),)))      # 席0〜3の枚数と、柱の分け方（アプリの「チップ」の画面と同じ数。合計80枚）
assert sum(n for n, _ in MAI) == 80 and all(n == sum(a for a, _, _ in L) for n, L in MAI)
def mai_(only=None):
    for s, (n, L) in enumerate(MAI):
        if only is None or s in only: [tower(SEKI(s, .04 + x, -.305 + y), a, 80 + s * 5 + j) for j, (a, x, y) in enumerate(L)]
def v_owari(u, d): suwaru_(("smile",) * 4, inai=(0,)); mai_(); [kubi(s, 0, .16 + un(u, .7 + .12 * s, 2, .08)) for s in (1, 2, 3)]; [ika(s, u) for s in (1, 2, 3)]
# ---- 11 合わせた1位は？ ----
def v_dare(u, d):
    s = SAY["dare"]; q = ease(sg(u, s[2] - .05, s[2] + .25)); suwaru_(("n", "joy" if q < .5 else "worry", "joy" if q < .5 else "worry", "worry"), inai=(0,)); mai_(); a = ease(sg(u, .10, .35)) * (1 - q); b = ease(sg(u, s[1] - .05, s[1] + .2)) * (1 - q); w = .015 * math.sin(u * 13)
    te(1, SEKI(1, .07, -.43, .02).lerp(SEKI(1, .24, -.50, .36 + w), a), SEKI(1, -.07, -.43, .02).lerp(SEKI(1, -.24, -.50, .36 - w), a)); te(2, SEKI(2, .16, -.45, .02).lerp(SEKI(2, .24, -.50, .36 + w), b), SEKI(2, -.07, -.43, .02).lerp(SEKI(2, -.24, -.50, .36 - w), b))
    for k, g in ((1, .20), (2, -.20), (3, -.22)): kubi(k, 0, .04, g * q); ika(k, u)
# ---- 12〜14 まじゃすこ（手前のスマホは clip_chip.py） ----
def v_app(u, d, k0=0): suwaru_(("n", "smile", "smile", "smile"), inai=(0,)); mai_(); [(kubi(s, 0, .10 + un(u, .3 + .2 * s, 2, .08)), ika(s, u + k0, .03)) for s in (1, 2, 3)]
v_ap_calc = v_app
def v_ap_g(u, d): v_app(u, d, 1.3)
def v_ap_rank(u, d):
    if u < RK_ * d: v_app(u, d, 4.3); return
    w = .02 * math.sin(u * 14); suwaru_(("joy", "joy", "joy", "joy"), inai=(2,)); mai_(); h = tap(u, RK_ * d + .25, .36); te(0, SEKI(0, .25, -.52, .38 + w), SEKI(0, -.25, -.52, .38 - w)); kubi(0, .08 * math.sin(u * 5), -.02)
    for s in (1, 3): c = .030 + .035 * abs(math.sin(u * 9 + s)); te(s, SEKI(s, c, -.42, .16), SEKI(s, -c, -.42, .16)); kubi(s, .55 if s == 1 else -.55, 0)
RK_ = .46
def v_ap_end(u, d):
    [away(f"c{i}") for i in range(19)]
    for i, (n, x, y, hd) in enumerate(((TAKU, -.72, -3.30, "R"), (MOMO, -.24, -3.62, "RL"), (REN, .24, -3.62, "RL"), (HINA, .72, -3.30, "L"))): stand(n, (x, y), FRONT_, (wave(u, i) if "R" in hd else RH0, hidari(wave(u, i + 2)) if "L" in hd else LH0), "joy" if (i + int(u * 1.5)) % 2 else "smile", turn=kyoro(u, i, .12)); HD(n).rotation_euler[0] += iki(u, i, .03)
# ---- カメラ。1場面＝[(始まりの秒, カメラの場所, 見る所, レンズ, しぼり, 撮り方, 大きさ, 明かりを回す角度), …] ----
POV = ((0, -.95, 1.85), (0, .0, .765), 35, 11)
POVR = ((0, .95, 1.80), (0, .0, .775), 35, 11)      # 向かいの、れんの側から（ももの顔が見える）
CAM = dict(
    op=[(0, (.0, -.46, 1.14), (.002, -.262, .765), 52, 13, "yori", .8, 0), (1.36, *POV, "zoom", .5, 0), (2.42, (.05, -.50, 1.18), (.0, -.155, .735), 47, 13, "yori", .6, 0)],
    nani=[(0, (.16, .36, 1.28), (.01, -.30, .855), 41, 10, "mawari", .5, 180)],
    itsu=[(0, (0, -.26, 1.22), (0, -.035, .765), 62, 20, "yori", .5, 0)],
    riichi=[(0, (-.34, -.14, 1.18), (.26, .03, .905), 36, 10, "yori", .6, -70), (1.02, (-.56, -.56, 1.46), (.20, .20, .93), 34, 10, "mawari_", .4, -45)],
    yaku=[(0, *POV, "yori", .5, 0), (1.00, (.10, -.26, 1.24), (0, .30, .855), 35, 11, "yori", .7, 0)],
    lasu=[(0, (-.10, -.30, 1.13), (0, .42, 1.03), 44, 9, "yori", .5, 0), (1.42, (.10, -.24, 1.26), (0, .27, .865), 31, 11, "hiki", .5, 0)],
    kime=[(0, *POV, "zoom", .5, 0), (1.72, (0, -.30, 1.32), (0, -.035, .755), 52, 18, "yori", .6, 0)],
    naki=[(0, (-.05, -.20, 1.16), (0, .100, .775), 58, 14, "yori", .6, 0), (1.30, (-.07, -.26, 1.27), (.0, .17, .875), 33, 11, "mawari", .4, 0)],
    nijuu=[(0, *POVR, "sagari", .8, 180)],
    harau=[(0, (.08, -.44, 1.34), (0, .14, .865), 33, 11, "yori", .5, 0), (1.96, *POV, "zoom", .4, 0)],
    owari=[(0, (0, -.86, 1.78), (0, .0, .76), 31, 12, "zoom", .5, 0)],
    dare=[(0, (-.30, -.20, 1.16), (.55, .02, .955), 38, 9, "yori", .5, -70), (1.30, (-.06, -.32, 1.14), (0, .45, .93), 38, 9, "yori", .5, 0), (2.06, *POV, "hiki", .5, 0)],
    ap_calc=[(0, *POV, "yori", .3, 0)], ap_g=[(0, *POV, "mawari", .3, 0)], ap_rank=[(0, *POV, "tome", .3, 0), (RK_, *POVR, "zoom", .8, 180)],
    ap_end=[(0, (0, -8.2, 1.35), (0, -3.3, .95), 92, 8, "yori", .4, 0)])
def _cam(nm): return [(0 if i == 0 else c[0] if nm == "ap_rank" else c[0] / DUR[nm], *c[1:]) for i, c in enumerate(CAM[nm])]      # 始まりを、割合に直す
def rz_at(nm, u): return [c[7] for c in _cam(nm) if u / DUR[nm] >= c[0] - 1e-9][-1]
ISU2 = [o for o in bpy.data.objects if o.name.startswith(("chM2", "sdM2"))]      # 向かいの席のいす（れんの側から撮る時は、手前に大きく写るので出さない）
def _go(nm): return lambda u, d: (before(nm, u, d, rz_at(nm, u)), globals()["v_" + nm](u, d), vis(ISU2, nm != "ap_end" and rz_at(nm, u) != 180))
TOKU = dict(free=ZA)      # 主役の卓の4人は、画角の計算で消さない・引かない（カメラは、上の表のまま）
SCN = {}
for _k in CAM:
    _c = _cam(_k); _o = dict(must=(TAKU, REN, MOMO, HINA), top=.432) if _k == "ap_end" else TOKU; SCN[_k] = dict(go=_go(_k), cam=_c[0][1:5], move=(_c[0][5], _c[0][6]), **_o)
    if len(_c) > 1: SCN[_k]["cuts"] = [(c[0], c[1:5], (c[5], c[6]), dict(_o)) for c in _c[1:]]
def floor_(): return [[V3((a, b, TOP)) for a, b in ((-.45, -.45), (.45, -.45), (.45, .45), (-.45, .45))]]
def heads2():
    """頭の場所と、チップの山の場所（字の札を付ける所）"""
    o = heads_(); o["mai"] = [[round(v.x, 3), round(1 - v.y, 3)] for v in (_wc(sc, cam, SEKI(s, .07, -.28, .0)) for s in range(4))]; o["ity"] = [round(1 - _wc(sc, cam, at2(.021, y)).y, 3) for y in I_Y]; o["itx"] = round(_wc(sc, cam, at2(.021, 0)).x, 3); return o
def egaku(names, out):
    """静止画（場面@割合）。画角の計算なし"""
    from ugoki import camera
    os.makedirs(out, exist_ok=True)
    for x in names:
        nm, k = (x.split("@") + [".5"])[:2]; k = float(k); d = DUR[nm]; t0 = time.time(); SCN[nm]["go"](k * d, d); C = _cam(nm); j = max(i for i, c in enumerate(C) if k >= c[0] - 1e-9); c = C[j]; q1 = C[j + 1][0] if j + 1 < len(C) else 1.0
        L, T, z = camera(c[5], c[1], c[2], c[3], (k - c[0]) / (q1 - c[0]), c[6]); L, T = V3(L), V3(T); cam.location = L; cam.rotation_euler = (T - L).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = z * WIDE; cam_data.shift_x = cam_data.shift_y = 0; cam_data.dof.focus_distance = (T - L).length; cam_data.dof.aperture_fstop = c[4]; bpy.context.view_layer.update()
        try: bodies_check(PEOPLE)
        except Exception as e: print("体", x, e, flush=True)
        fp = os.path.join(out, x.replace("@", "_") + ".png"); json.dump(heads2(), open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", x, round(time.time() - t0, 1), flush=True)

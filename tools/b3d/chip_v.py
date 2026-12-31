# -*- coding: utf-8 -*-
"""「チップありの麻雀」の**動き**。chip3d.py が --timeline の時に読む（場所・人・物は chip3d.py、時刻とカメラは daihon3d.py、部品は ugoki.py）。v_場面(u, d)＝u は場面の頭からの秒。
チップは全部、重さのある動き（投げる＝放物線・落ちる＝だんだん速く）。置いたチップは、同じ秒なら同じ場所"""
import daihon as _dh
MV_ = dict(nage=.62, nani=.45, itsu=.55, ura=.60, ron=.60, aka=.55, yakuman=.70, betsu=.45, dare=.55, ap_calc=.30, ap_omosa=.45, ap_g=.60, ap_rank=.70, yaru=.60, ap_end=.72)
_dh.MOVE.setdefault("chip", MV_)      # 声のあとに、動きを見せる秒（clip_chip.py も、この1行を読む）
_TL = json.load(open(arg("--timeline", ""), encoding="utf-8")); _WP, _TA = _dh.retime("chip", _TL, [s["key"] for s in _TL]); SAY = {s["key"]: [_WP.old(x[0]) - s["old"][0] for x in s["say"]] for s in _TA}
HD = lambda n: PEOPLE[n]["body"]["head"]
def jun(p, i, seed=0):      # 柱の i 枚目の置き場所（少しずつずれる）
    r = random.Random(seed * 100 + i); k = KC[0]; return V3(p) + V3((r.uniform(-.0012, .0012) * k, r.uniform(-.0012, .0012) * k, CH * k * (i + .5))), (0, 0, r.uniform(0, 6))
def ochiru(p, rot, u, t, h=.30, dt=.26, seed=0):
    """h の高さから落ちて、小さく1回はねて止まる"""
    if u < t: return
    x = (u - t) / dt; r = random.Random(seed); z = h * (1 - x * x) if x < 1 else .022 * KC[0] / 1.7 * max(0, 1 - ((u - t - dt) / .07 - 1) ** 2) if u < t + dt + .14 else 0; q = max(0, 1 - x); chip(V3(p) + V3((0, 0, z)), (rot[0] + r.uniform(-1, 1) * q, rot[1] + r.uniform(-1, 1) * q, rot[2] + 3 * q))
def tobu(a, b, rot, u, t, dt=.50, h=.20, seed=0):
    """a から b へ投げる。着いたら、そこに残る"""
    if u < t: return
    k = min(1, (u - t) / dt); s = math.sin(math.pi * k); r = random.Random(seed); chip(arc(a, b, k, h), (r.uniform(-1, 1) * 1.5 * s, r.uniform(-1, 1) * 1.5 * s, rot[2] + 5 * (1 - k)))
def v_nage(u, d):
    KC[0] = 2.2; a = ease(sg(u, .02, .22)); R0_, L0_ = V3((.12, -.55, 1.02)), V3((-.12, -.55, 1.02)); w = .02 * math.sin(u * 9); hitori(MOMO, "joy", True, .06 * math.sin(u * 3), (R0_.lerp(V3((.27 + w, -.66, 1.46)), a), L0_.lerp(V3((-.27 - w, -.66, 1.46)), a))); HD(MOMO).rotation_euler[0] += -.06 * a + iki(u, 1, .02); M_ = at2(0, .120); S3 = (((-.36, -.30, .98), .16), ((.36, -.22, .96), .26), ((.05, -.50, 1.02), .14)); t1 = SAY["nage"][1]
    for i in range(9): s, h = S3[i % 3]; p, r = jun(M_, i); tobu(s, p, r, u, .10 + i * (t1 + .30 - .10) / 8, .46, h, i)
def v_nani(u, d):
    KC[0] = 2.1; hitori(MOMO, "smile", False, .10 * math.sin(u * 1.8)); HD(MOMO).rotation_euler[0] += .06 + un(u, SAY["nani"][3], 2, .10); P_ = at2(-.130, .125); [chip(*jun(P_, i)) for i in range(8)]; t = SAY["nani"][1]; [ochiru(*jun(P_, 8 + j), u, t + .22 * j, .34, .26, j) for j in range(6)]
def v_itsu(u, d):
    away(*YOTSU, "c17", "c18"); KC[0] = 2.3; s = SAY["itsu"]; T3 = (s[0] + .30, s[0] + .85, s[1] + .42)
    for j, y in enumerate(I_Y): ochiru(at2(.128, y, .006), (0, 0, .3 * j), u, T3[j], .36, .28, j)
    for k, j in (("i", 0), ("i1", 1), ("i2", 1), ("i3", 2)):      # 言った物が、ぽんと持ち上がる
        for o in [bpy.data.objects.get(n) for n in (("rb_i",) if k == "i" else ("cr_" + k,))]:
            if o: o.location.z = Z_IT[o.name] + .030 * tap(u, T3[j] - .12, .34)
Z_IT = {o.name: o.location.z for o in bpy.data.objects if o.name in ("rb_i", "cr_i1", "cr_i2", "cr_i3")}
def v_ura(u, d):
    KC[0] = 1.35; t = SAY["ura"][1]; hitori(TAKU, "wow" if u > t + 1.0 else "worry", False, .05 * math.sin(u * 2.2), ((.050, -.655, 1.225 + .02 * math.sin(u * 7)), (-.30, -.52, 1.05)))
    for j in range(3): ochiru(at2((j - 1) * (TW + .0014) * 2.7, -.060, .005), (0, 0, j), u, t + .10 + .36 * j, .30, .26, j); o = bpy.data.objects[f"cr_u{j}"]; o.location.z = Z_U[j] + .028 * tap(u, t + .02 + .36 * j, .34)
Z_U = [bpy.data.objects[f"cr_u{j}"].location.z for j in range(3)]
def v_ron(u, d):
    """真上。ロン＝振った人（手前）から3枚 → 片づく → ツモ＝3人から3枚ずつ"""
    KC[0] = 4.4; s = SAY["ron"]; m = s[2] - .10; tsu = u >= m; g = ease(sg(u, m + .3, m + .6)); yonin(("worry", "worry" if tsu else "n", "joy", "worry" if tsu else "n"), back=.03, ups=(2,)); G_ = at2(-.05, .235)
    for n in (REN, TAKU, HINA): HD(n).rotation_euler[0] += (.16 * g if n != REN else .16) + iki(u, int(n[1]), .02)
    if not tsu: [tobu(V3((0, -.42, T0_ + .03)), V3(G_) + V3(((j - 1) * .15, -.04 * (j % 2), .008 + .002 * j)), (0, 0, j), u, s[1] + .02 + .15 * j, .42, .16, j) for j in range(3)]
    else:
        for i in range(9): a = ((0, -.42), (.42, 0), (-.42, 0))[i % 3]; j = i // 3; tobu(V3((*a, T0_ + .03)), V3(G_) + V3(((j - 1) * .15, -.13 * (i % 3), .008 + .002 * i)), (0, 0, i), u, s[3] - .12 + .085 * i, .42, .16, i)
def v_aka(u, d):
    KC[0] = 1.7; s = SAY["aka"]; ng = u > s[4] + .35; hitori(REN, "worry" if ng else "smile", False, .22 * math.sin(math.pi * sg(u, s[3], s[4])) - .22 * ease(sg(u, s[4], s[4] + .3)) + .0, ((.20, -.60, 1.18 - .05 * ease(sg(u, s[4] + .3, s[4] + .6))), (-.20, -.60, 1.18))); ochiru(at2(-.112, -.040, .005), (0, 0, .2), u, s[3] + .05, .30, .26, 1)
    k = sg(u, s[4] - .05, s[4] + .30); b = ease(sg(u, s[4] + .42, s[4] + .85)); u >= s[4] - .05 and chip(arc((.112, -.36, .92), at2(.112, -.040, .05), k, .05) + V3((0, -.34 * b, .03 * b)), (.3 * (1 - k), 0, 2 * k))      # 出しかけて、もどる
    [vis([o], u > s[4] + .38) for o in bpy.data.objects if o.name.startswith("bta")]
def v_yakuman(u, d):
    KC[0] = 1.5; w = .03 * math.sin(u * 11); hitori(MOMO, "joy", True, .10 * math.sin(u * 5), ((.27 + w, -.66, 1.46 + w), (-.27 + w, -.66, 1.46 - w))); PEOPLE[MOMO]["root"].location.z += .02 * abs(math.sin(u * 5.5)); r = random.Random(5); n = 46
    for i in range(n):      # 雨のように降って、卓に積もる（卓の外へ落ちる物は、そのまま落ちていく）
        x, y, t, sx, sy, sz = r.uniform(-.40, .40), r.uniform(.02, .46), -.45 + (d + .1) * i / n, r.uniform(-7, 7), r.uniform(-7, 7), r.uniform(0, 6); v = u - t
        if v < 0: continue
        z = 1.98 - .35 * v - 1.55 * v * v; fl = T0_ + .006 + .008 * (i % 4); ta = (-.35 + math.sqrt(.35 ** 2 + 4 * 1.55 * (1.98 - fl))) / (2 * 1.55); q = min(v, ta)
        if v < ta: chip((x, y, z), (sx * (ta - v), sy * (ta - v), sz))
        elif y < .40: chip((x, y, fl + .018 * max(0, 1 - ((v - ta) / .08 - 1) ** 2) * (v < ta + .16)), (0, 0, sz))
def v_betsu(u, d):
    KC[0] = 2.1; t = SAY["betsu"][3]; up = ease(sg(u, SAY["betsu"][2] + .2, SAY["betsu"][2] + .5)); w = .02 * math.sin(u * 10); a, b = V3((.14, -.56, 1.03)), V3((-.14, -.56, 1.03)); hitori(REN, "joy" if up > .3 else "smile", True, .08 * math.sin(u * 2.4), (a.lerp(V3((.27 + w, -.66, 1.46)), up), b.lerp(V3((-.27 - w, -.66, 1.46)), up))); T3 = ((-.225, .165, 11), (-.118, .185, 15), (-.165, .060, 7)); k = 0
    for j, (x, y, n) in enumerate(T3):
        for i in range(n):
            p, q = jun(at2(x, y), i, j); n0 = n - 3 - j
            if i < n0: chip(p, q)
            else: ochiru(p, q, u, .30 + .17 * k, .30, .25, k); k += 1
def _dai(u, end):
    c_dare(end); a = wave(u, 0)
    if end: n = CI[0]
    for n, x, y, i, hd in ((TAKU, -.80, -3.30, 0, "R"), (REN, .80, -3.30, 1, "L")) + (((MOMO, 0, -3.30, 2, "RL"), (HINA, 0, -4.10, 3, "R")) if end else ()):
        q = PEOPLE[n]; z = q["root"].location.z; stand(n, (x, y), FRONT_, (wave(u, i) if "R" in hd else RH0, hidari(wave(u, i + 2)) if "L" in hd else LH0), "joy" if (i + int(u * 1.5)) % 2 else "smile", turn=kyoro(u, i, .12)); q["root"].location.z = z; HD(n).rotation_euler[0] += iki(u, i, .03)
def v_dare(u, d):
    s = SAY["dare"]; _dai(u, False); q = ease(sg(u, s[3], s[3] + .35)); stand(MOMO, (0, -4.45), FRONT_, (V3(RH0).lerp(V3((.050, -.60, 1.16)), q), LH0), "n", turn=mix(kyoro(u, 2, .4), .32, q)); HD(MOMO).rotation_euler[0] += .12 * q + iki(u, 2, .02); o = bpy.data.objects["hatena"]; k = ease(sg(u, s[3] - .1, s[3] + .2)); o.scale = (max(.001, k * (1 + .06 * math.sin(u * 6))),) * 3; o.rotation_euler[1] = .10 * math.sin(u * 2.6)
def v_app(n):
    """アプリの場面のうしろ（表彰台の4人を残す。手前のスマホは clip_chip.py が重ねる）。n＝0 そこで・1 そろえる・2 合わせた1位が分かる"""
    def f(u, d):
        _dai(u, False); stand(MOMO, (0, -4.45), FRONT_, ((UPR, UPL) if n == 2 and u > SAY["ap_rank"][1] else (RH0, LH0)), "n" if n == 0 else "smile" if n == 1 else "joy" if u > SAY["ap_rank"][1] else "smile", turn=kyoro(u, 2, .3)); o = bpy.data.objects["hatena"]; k = 1 - ease(sg(u, SAY["ap_rank"][1] - .1, SAY["ap_rank"][1] + .15)) if n == 2 else 1; o.scale = (max(.001, k * (1 + .06 * math.sin(u * 6))),) * 3
    return f
v_ap_calc, v_ap_g, v_ap_rank = v_app(0), v_app(1), v_app(2)
STILL.update({k: STILL["dare"] for k in ("ap_calc", "ap_g", "ap_rank")}); AGE.update({k: AGE.get("dare", 0) for k in ("ap_calc", "ap_g", "ap_rank")}); ONAJI = dict(ap_calc="dare", ap_g="dare", ap_rank="dare")
def v_yaru(u, d):
    KC[0] = 2.6; s = SAY["yaru"]; ups = (2,) if u > s[2] else (); yonin(("smile", "smile", "joy", "smile"), back=.04, ups=ups); [setattr(HD(n), "rotation_euler", (HD(n).rotation_euler[0] + un(u, s[2] + .1 * j, 2, .12) + iki(u, j, .02), 0, HD(n).rotation_euler[2] + kyoro(u, j, .12))) for j, n in enumerate((REN, TAKU, MOMO, HINA))]
    for s_ in range(4):
        C = V3(Rz(s_) @ V3((.255, -.255, 0))) + V3((0, 0, T0_))
        for i in range(10): p, q = jun(C, i, s_); ochiru(p, q, u, .06 + .085 * i + .05 * s_, .30, .24, i + 10 * s_)
def v_ap_end(u, d): KC[0] = 2.0; _dai(u, True); p, _ = jun(V3((1.10, -3.54, .332)), 15); chip(p + V3((0, 0, .030)), (math.pi / 2, 0, u * 6.5 * math.exp(-.12 * u)))
MOVE_ = dict(nage=("yori", 1.0), nani=("mawari", .6), itsu=("tome", 1.0), ura=("yori", .9), ron=("zoom", .6), aka=("mawari_", .5), yakuman=("hiki", .8), betsu=("mawari", .7), dare=("zoom", .8), ap_calc=("yori", .3), ap_g=("mawari", .4), ap_rank=("yori", .5), yaru=("sagari", .7), ap_end=("yori", .4))
MUST = dict(nage=(MOMO,), nani=(MOMO,), ura=(TAKU,), aka=(REN,), yakuman=(MOMO,), betsu=(REN,), dare=(TAKU, REN), ap_end=(TAKU, REN, MOMO, HINA), ron=YOTSU, yaru=YOTSU); FREE = {}
def cam_age(nm):
    """静止画で使った「絵を上げる分」（AGE）を、見る所を下げる形に直す"""
    l, t, f, a = STILL[nm][1]; l, t = V3(l), V3(t); D = (t - l).length; up = (t - l).normalized().to_track_quat("-Z", "Y") @ V3((0, 1, 0)); return tuple(l), tuple(t - up * (AGE.get(nm, 0) * D * 64 / f)), f, a
SCN = {k: dict(go=(lambda f, k: lambda u, d: (before(ONAJI.get(k, k), u, d), f(u, d)))(globals()[f"v_{k}"], k), cam=cam_age(k), move=m, **({"must": MUST[k]} if k in MUST else {}), **({"free": FREE[k]} if k in FREE else {}), **({"top": .432} if k == "ap_end" else {})) for k, m in MOVE_.items()}
def floor_(): return [[V3((a, b, TOP)) for a, b in ((-.45, -.45), (.45, -.45), (.45, .45), (-.45, .45))]]
daihon_run("chip", SCN, heads_, floor=floor_)

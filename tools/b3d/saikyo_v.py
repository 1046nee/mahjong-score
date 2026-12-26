# -*- coding: utf-8 -*-
"""「いちばん強いのは、だれ？」の**動き**。saikyo3d.py が --timeline の時に読む（場所・人・物は saikyo3d.py、時刻とカメラは daihon3d.py、部品は ugoki.py）。
書き方: v_場面(u, d)。u＝場面の頭からの秒・d＝長さ。声に合わせる所は SAY[場面][何個目]（言い始めの秒）を使う
"""
borrow("jansou3d.py", ["feet"]); REST = lambda i: tuple(PEOPLE[NM[i]]["body"]["R"]["rest"]); WALLP, RIVP = tuple(TB(.14, -.30, TOP + .10)), tuple(TB(-.02, -.29, TOP + .09)); borrow("sasou_v.py", ["uchi", "wv"]); T_ = lambda p: tuple(p); R0T, L0T = T_(R0), T_(L0); KU = tuple(map(tuple, KUMU))
import daihon as _dh
_TL = json.load(open(arg("--timeline", ""), encoding="utf-8"))
MV_ = dict(ore=.35, reki=.30, app=.62, ai=.35, yara=.45, damaru=.45, settai=.55, wasure=.55, ap_calc=.25, ap_in=.45, ap_rank=.45, hibi=.50, ap_saga=.35, top=.45, yappari=.60, ap_end=.72)
_dh.MOVE.setdefault("saikyo", MV_)      # 声のあとに、動きとふきだしを見せる秒（clip_saikyo.py も、この1行を読む）
_WP, _TA = _dh.retime("saikyo", _TL, [s["key"] for s in _TL if not s["key"].startswith("ap_") or s["key"] == "ap_end"]); SAY = {s["key"]: [_WP.old(x[0]) - s["old"][0] for x in s["say"]] for s in _TA}      # 言い始めの秒（詰めたあとの声に合うように、作った時の長さに直した物。場面の頭から）
FR_B = th_((BX, BY), (-.1, -5.8)); _H = lambda i: PEOPLE[NM[i]]["body"]["head"]
def both(a, b, q): return V3(mix(a[0], b[0], q)), V3(mix(a[1], b[1], q))
def bossv(u, x, y, th, face, hands, turn=0.0, nod=0.0, z=0.0, i=0): stand_(i, x, y, th, face, hands, turn, nod + iki(u, 9, .015), z)
def san(u, faces=("n", "n", "n"), hands=(None, None, None), tgt=None, k=1.0, nod=(0, 0, 0)):
    """こたつの3人（若手＝左・総務＝奥・課長＝右）。tgt＝見る場所・k＝見る割合"""
    three(faces, hands)
    for j, i in enumerate((1, 2, 3)):
        h = _H(i); a = h.rotation_euler[2]
        if tgt is not None: look_at(i, tgt, 1.1); h.rotation_euler[2] = mix(a, h.rotation_euler[2], k)
        h.rotation_euler[2] += kyoro(u, i, .07); h.rotation_euler[0] += iki(u, i, .02) + nod[j]
def robo_(p, rz, k=1.2, head=(0.0, 0.0), r=(0.0, 0.0), l=(0.0, 0.0), u=0.0): put(ROB, p, rz, 0, 0, k); ROBA["h"].rotation_euler = (head[0], 0, head[1] + .06 * math.sin(u * 2.3)); ROBA["r"].rotation_euler = (r[0], r[1], 0); ROBA["l"].rotation_euler = (l[0], l[1], 0)
def v_ore(u, d):      # 親指で自分をさす → 腕を組む。「俺だ」で、ぐっと胸をはる
    t = SAY["ore"][1]; a, b = ease(sg(u, .05, .30)), ease(sg(u, t + .35, t + .65)); me = ((.055, -.590, 1.135), L0T); h = both(both((R0T, L0T), me, a), KU, b); ku = ease(sg(u, d - .75, d - .45)); san(u, tgt=(BX, BY, 0), k=1 - .9 * ku); [setattr(_H(i), "rotation_euler", (_H(i).rotation_euler[0], 0, mix(_H(i).rotation_euler[2], x, ku))) for i, x in ((1, -1.0), (3, 1.0))]
    bossv(u, BX, BY, FR_B, "smile", h, turn=.10 * math.sin(u * 1.7) * (1 - b), nod=.02 + .10 * b - .06 * tap(u, t + .62, .3), z=hop(u, t + .30, .05)); kin()
def v_reki(u, d):      # カレンダーが1枚ずつ飛んで、足もとに積もる。紙が顔の前を通るたびに、上司が年を取る
    n = 9; t0, t1 = .08, d - .55; st = (t1 - t0) / n; K = [t0 + st * k for k in range(n)]; now = sum(u >= x + .10 for x in K); y = min((2006, 2010, 2014, 2018, 2022, 2026), key=lambda v: abs(v - (2006 + now * 20 / n))); who = 4 if u < K[2] + .525 else 5 if u < K[6] + .525 else 0; TK = [K[k_] + .525 for k_ in (2, 4, 6)]      # 時代が変わる秒（紙が、顔や物の前を通る時）
    uchi(u, who, 2, "n" if who != 0 or u < d - .7 else "smile", nod=-.04); uchi(u, 2, 1, "n", tsumo=False, turn=-.2); uchi(u, 3, 3, "n", tsumo=False, turn=.2); put(CAL, (-.05, Y1 - .16, FL + 1.70)); [vis([o], q == y) for q, o in YEARS.items()]; r = random.Random(5)
    for k in range(n):      # 飛ぶ道: カレンダー → 顔の前 → 手前の畳
        x = sg(u, K[k], K[k] + 1.05); e = (r.uniform(-.95, .95), r.uniform(-3.05, -2.55), FL + .012 + .006 * k); face = k in (3, 6); m = (.02 if face else r.uniform(-.55, .55), -1.12 if face else r.uniform(-.6, .4), 1.31 if face else r.uniform(1.55, 2.05)); a = (-.05, Y1 - .20, FL + 1.70); sp = (r.uniform(-1.6, 1.6), r.uniform(-.8, .8))
        if x <= 0: put(PAGE[k], (0, 0, -60)); continue
        q = tuple((1 - x) ** 2 * p0 + 2 * x * (1 - x) * p1 + x * x * p2 for p0, p1, p2 in zip(a, (m[0] * 2 - (a[0] + e[0]) / 2, m[1] * 2 - (a[1] + e[1]) / 2, m[2] * 2 - (a[2] + e[2]) / 2), e)); put(PAGE[k], q, sp[0] * x, math.radians(-90) * ease(sg(x, .35, 1.0)) + .5 * math.sin(6 * x) * (1 - x), sp[1] * math.sin(math.pi * x), .62)
_v_reki = v_reki
def v_reki(u, d):
    """部屋も、時代ごとに変わる: 道具は、その時代の間だけ、すっと下りてきて、すっと消える。壁・畳・ふすま・こたつ・服の色も、昔 → 今へ。最後は、今の部屋に、ロボット掃除機が走る"""
    _v_reki(u, d); n = 9; t0, t1 = .08, d - .55; st = (t1 - t0) / n; T = [t0 + st * k + .525 for k in (2, 4, 6)]; q = sum(ease(sg(u, t - .12, t + .12)) for t in T); jidai_(q)
    e_ = [(-9, T[0]), (T[0], T[1]), (T[1], T[2]), (T[2], 99)]
    for k, e in enumerate(JDAI):
        a, b = e_[k]; on = a - .02 <= u < b
        if not on: continue
        vis(e.children_recursive, True)
        if k < 3: z = .16 * (1 - ease(sg(u, a, a + .20))) if k else 0; put(e, (0, 0, z))
        else: w = sg(u, a + .05, d); put(e, (mix(1.75, .30, w), -2.95 + .18 * math.sin(3.2 * w), FL + .035), 1.9 - .5 * w)
    vis([ZOU, *ZOU.children_recursive], u >= T[2]); vis(HIBI + BAN, False)
def v_app(u, d):      # 前半: 若手が、スマホをぐいっと見せる。後半: 札が画面から飛び出して、上にならぶ。出そろったら、若手のふきだし（札と頭の間）
    s = SAY["app"]; q = ease(sg(u, .10, .42)); PH_ = (V3(mix(REST(1), tuple(PHN[0]), q)), None); th = th_((APX, BY), (0, -5.8)); san(u, ("joy", "n", "n"), (PH_, None, None), (APX, BY, 0)); hold(1, (0, .006, .072), 62, True); vis(PHONE[1], q > .02); w = ease(sg(u, s[2] + .3, s[2] + .6)); bossv(u, APX, BY, th, "n", KUMU, turn=.22 * math.sin(u * 1.2) + .30 * w * math.sin((u - s[2]) * 1.25), nod=.04); p0 = RT(1).matrix_basis @ (HAND(1) + V3((0, .02, .09)))
    for k in range(3):
        x = ease(sg(u, s[2 + k] - .04, s[2 + k] + .38)); a = FAP[k]; e = V3((a[0], a[1], a[2] + .016 * math.sin(u * 2.6 + k * 2)))
        if x <= 0: put(FUDA[k], (0, 0, -60)); continue
        put(FUDA[k], nage(p0, e, x, .22), a[3] * x + (1 - x) * 2.2, 0, 0, .10 + .84 * x)
CIR = [bpy.data.objects[f"hfm{k}"] for k in range(3)]
for c_ in CIR: c_.data.use_fill_caps = True
def v_ai(u, d):      # ロボットが、赤ペンで丸を付けていく。1つ、2つ、3つ。上司はそっぽを向いて、一度だけちらっと見る
    san(u, ("smile", "smile", "smile"), tgt=(.1, -2.6, 0), k=ease(sg(u, .1, .5))); bossv(u, *AIB[:2], th_(AIB[:2], AIB[2]), "n", KUMU, turn=.25 + .45 * tap(u, d * .55, .9), nod=.02); put(HAIFU, (-.10, -2.80, FL + .010), .10, 0, 0, 1.12); T = [.12 + (d - .55) * k / 3 for k in range(3)]; tm = (d - .55) / 3; X = [(HAIFU.matrix_basis @ V3((-.395 + c * .054 + (.05 if c == 12 else 0), .205 - r * .135, 0))) for r, c in ((0, 12), (2, 12), (3, 3))]
    k = min(2, sum(u >= t + tm * .72 for t in T)); a = X[k]; b = X[max(0, k - 1)]; q = ease(sg(u, T[k] - tm * .28, T[k])) if k else 1.0; tgt = b.lerp(a, q); dr = ease(sg(u, T[k], T[k] + tm * .62)); an = math.tau * dr
    robo_((tgt.x + .20, tgt.y + .30, FL + .012 * abs(math.sin(math.pi * q)) * (k > 0)), -.14 + .10 * math.sin(u * 3), 1.45, (math.radians(22), .12 * math.cos(an)), (math.radians(-38) + .07 * math.sin(an), math.radians(10) + .09 * math.cos(an)), (math.radians(-10), 0), u)
    for j, c in enumerate(CIR): z = ease(sg(u, T[j], T[j] + tm * .62)); c.data.bevel_factor_end = max(.001, z); vis([c], z > .01)
STOP_ = (V3((-.135, -.470, 1.215)), V3(KUMU[1]))
def v_yara(u, d):      # 札とロボットが近づく → てのひらで止められる → しょんぼり
    t = .42; p = ease(sg(u, t, t + .18)); g = 1 - (1 - sg(u, 0, t + .12)) ** 2; bk = .10 * ease(sg(u, t + .14, t + .40)); so = ease(sg(u, d * .62, d * .62 + .35)); san(u, tgt=(BX, BY, 0)); no = .16 * math.sin((u - t) * 9) * ease(sg(u, t + .15, t + .45)) * (1 - ease(sg(u, d - .75, d - .40))); bossv(u, BX + .56, BY, th_((BX + .56, BY), (.0, -5.8)), "n", both(KU, tuple(map(tuple, STOP_)), p), turn=.50 + no, nod=.06)
    kao("k" if so > .4 else "n"); robo_((-1.15 + (.70 * g) - .5 * bk, -2.86, FL), .95 - .5 * so, 1.2, (math.radians(4 + 26 * so), 0), (math.radians(-60 * (1 - so)), 0), (math.radians(-60 * (1 - so)), 0), u)
    for k, (*q, a, r_) in enumerate(FYA): x = (1 - g) * 1.3 + bk * .5; put(FUDA[k], (q[0] - x + .05, q[1], q[2] + .015 * math.sin(u * 3 + k)), a, .25 * so, r_ * (1 + 1.2 * so), .80)
def v_damaru(u, d):      # 顔を見合わせる → 3人とロボットが、順番に首をすくめる。うしろの上司は、うんうん
    b = SAY["damaru"][1] - .10; Q = [ease(sg(u, b + .10 * j, b + .10 * j + .24)) for j in range(4)]; rest = (REST(1), tuple(PEOPLE[NM[1]]["body"]["L"]["rest"])); SU_ = tuple(map(tuple, SUKUME)); san(u, ("n", "worry" if Q[1] > .5 else "n", "n"), tuple(both((REST(i), tuple(PEOPLE[NM[i]]["body"]["L"]["rest"])), SU_, Q[j]) for j, i in enumerate((1, 2, 3))))
    for j, (i, a) in enumerate(((1, -.62), (2, .55), (3, .62))): x = ease(sg(u, .05 + .08 * j, .35 + .08 * j)); _H(i).rotation_euler[2] = mix(0.0, a, x) * (1 - (.9 if i == 2 else 0) * Q[1]) + kyoro(u, i, .05); _H(i).rotation_euler[1] = .10 * Q[j] * (1 if i != 3 else -1)
    bossv(u, .66, .75, th_((.66, .75), (.2, -5.0)), "joy", KUMU, nod=-.10 - un(u, .10, 5, .15, .36)); kao("k"); robo_((-.40, -2.80, FL), .10, 1.10, (.12 * Q[3], .2 * Q[3]), (math.radians(-52 * Q[3]), 1.0 * Q[3]), (math.radians(-52 * Q[3]), -1.0 * Q[3]), u)
def v_settai(u, d):      # 3人が、にこにこ拍手。上司は、ぐっと胸をはって、うんうん。前を向いているすきに、3人は、ふっと真顔（拍手はつづく）→ また笑顔
    c = lambda i: tuple(map(V3, clap(u, i))); m = SAY["settai"][1] + .55; f = tuple("n" if m + .06 * j < u < m + .62 + .06 * j else "joy" for j in range(3)); san(u, f, (c(1), c(2), c(3)), tgt=(*SEB, 0), nod=tuple(.05 * abs(math.sin(5.6 * u + j)) for j in range(3))); kin()
    bossv(u, *SEB, th_(SEB, (.10, -5.8)), "smile" if u < m - .2 else "joy", KUMU, turn=-.16 + .08 * math.sin(u * 1.8), nod=-.10 - un(u, .25, 4, .10, .42)); k = abs(math.sin(5.6 * u)); robo_((-.66, -2.62, FL), .30, .95, (.05, 0), (math.radians(-80), -.75 - .22 * k), (math.radians(-80), .75 + .22 * k), u)
def v_wasure(u, d):      # 金の額をほれぼれと見る → 戸が開いて、ラスの日の額がなだれ落ちる → 背中で戸をおさえる
    t = SAY["wasure"][2] - .15; q, e = ease(sg(u, t - .10, t + .14)), ease(sg(u, t + .10, t + .46)); a, b = (-.02, 1.75), (-1.18, Y1 - .42); x, y = mix(a, b, e); th0, th1 = th_(a, (.33, Y1)), th_(b, (-.7, -2.0)); O_ = ((.31, -.80, 1.22), (-.31, -.80, 1.22)); W0 = ((.10, -.56, 1.10), (-.10, -.56, 1.10))
    boss_h = both(both((R0T, L0T), W0, ease(sg(u, .1, .4))), O_, e); stand_(0, x, y, muki(th0, th1, e), "joy" if q < .4 else "wow" if u < t + .75 else "worry", boss_h, 0.0, mix(.22, .03, q) + iki(u, 0), .16 * math.sin(math.pi * e)); FUSU[1].location.x = OX + OW / 4 - .52 * q; kin(); nadare(u - t + .10)
def v_hibi(u, d):      # 1つ目のカット: 像の顔に、ぴしっとひび → 札がかたむいて落ちる。2つ目: 固まる上司
    t = SAY["hibi"][1] + .10; vis(HIBI, True); [setattr(o.data, "bevel_factor_end", max(.001, ease(sg(u, t + .10 * k, t + .14 + .10 * k)))) for k, o in enumerate(HIBI)]; [vis([o], u > t + .10 * k) for k, o in enumerate(HIBI)]; f = u - t - .45; a = ease(sg(f, 0, .20)); z = max(0.0, f - .20); h = .5 * 9.8 * z * z; g = min(1, h / .19); put(ZFU, (-.02 * g, -.232 - .17 * g, .195 - .19 * g), .25 * g, math.radians(-50 * g), math.radians(-5 + 24 * a * (1 - g))); kin(); k = SAY["hibi"][2] - .10
    boss(.66, 1.12, (.62, -2.0), "wow", KUMU, nod=.02) if u >= k else boss(.66, 1.12, (1.36, 2.4), "n", KUMU, nod=.10)
def v_top(u, d):      # 頭の約1秒は、アプリのトップ率の画面（clip_saikyo.py）。そのあと: となりの若手が画面を見せる → 拍手 → 上司の顔が、少しずつ戻る。ロボットも来て拍手
    s = SAY["top"][1]; c = lambda i: tuple(map(V3, clap(u, i))); three(("joy",), (c(2),), ((2, 2),)); look_at(2, (*TOB, 0), 1.1); stand_(3, *TOK, th_(TOK, (0, -4.6)), "joy", c(3), .30, iki(u, 3, .03)); p = V3(PHN[0]) + V3((0, 0, .012 * math.sin(u * 5))); stand_(1, *TOW, th_(TOW, (.15, -4.4)), "joy", (p, None), -.35, iki(u, 1, .03)); hold(1, (0, .006, .072), 20, True)
    f = ("worry", "n", "smile")[(u > s + .20) + (u > s + .75)]; bossv(u, *TOB, th_(TOB, (-.30, -5.6)), f, STAND, turn=.10 * math.sin(u * 2.1), nod=mix(-.20, .08, ease(sg(u, s, s + .9)))); vis(HIBI, True); x = 1 - (1 - sg(u, s - .3, s + .5)) ** 2; k = abs(math.sin(5.6 * u)); robo_((mix(1.15, TOR[0], x), TOR[1], FL), mix(.9, -.25, x), .82, (.05, 0), (math.radians(-80), -.75 - .22 * k), (math.radians(-80), .75 + .22 * k), u)
def v_yappari(u, d):      # 別の日。像のとなりで、像と同じ腕組み。手前に、3人のスマホ（順位の画面）が、1台ずつそっと上がる
    a = ease(sg(u, .06, .36)); vis(HIBI + BAN, True); kin(); tel_put("saikyo.yappari", [ease(sg(u, d * .16 + .16 * j, d * .16 + .16 * j + .34)) for j in range(3)])
    bossv(u, *YAB, th_(YAB, (.35, -1.6)), "smile" if u < .30 else "joy", both((R0T, L0T), KU, a), turn=.05 * math.sin(u * 2), nod=.02 + .06 * a, z=hop(u, .08, .05))
def v_ap_end(u, d):
    for j, i in enumerate((2, 0, 1, 3)): w = wv(u, i); stand_(i, (j - 1.5) * .42 + .20, -2.05 + .08 * abs(j - 1.5), FR - (j - 1.5) * .07, "joy" if j % 2 else "smile", ((V3(w), L0), KUMU, (V3(w), V3(hidari(wv(u, 5)))), (R0, V3(hidari(w))))[j], turn=kyoro(u, i, .08), nod=iki(u, i, .03) - un(u, .5, 2, .10, .4) * (i == 0))
    vis(HIBI + BAN, True); put(ZOU, (.20, -.62, FL)); robo_((-.72, -2.25, FL), -.14, 1.05, (0, .1 * math.sin(u * 2)), (math.radians(-150), .5 + .35 * math.sin(u * 7)), (0, 0), u)
def nadare(t):
    """額縁のなだれ（saikyo_sim.py の計算）。t＝戸が開き始めてからの秒"""
    P, Q = koma.sim_koma(GAKU["pos"], GAKU["rot"], max(0.0, t) * 30)
    for i, e in enumerate(LAS): on = t > float(GAKU["t0"][i]) + .034; e.rotation_mode = "QUATERNION"; e.location = V3(P[i]) + V3((0, 0, FL)) if on else V3((0, 0, -60)); e.rotation_quaternion = Quaternion(Q[i]) if on else Quaternion()
SC_ = {"ore": ("agari", 1.0), "reki": ("yori", 1.0), "app": ("yoko", .8), "ai": ("mawari", .9), "yara": ("zoom", 1.0), "damaru": ("sagari", .8), "settai": ("agari", .5), "wasure": ("yori", 1.0), "hibi": ("tome", 1.0), "top": ("mawari_", .9), "yappari": ("yori", .8), "ap_end": ("hiki", .6)}
def cut_at(k, j): s = next(x for x in _TL if x["key"] == k); return (SAY[k][j] - .06) / (s["t"][1] - s["t"][0])
CUTS = {"app": [(cut_at("app", 2), STILL["saikyo.app"][1], ("yori", .8), dict(must=(0,)))], "wasure": [(cut_at("wasure", 2) - .02, STILL["saikyo.wasure"][1], ("hiki", 1.2), dict(must=(0,)))], "hibi": [(cut_at("hibi", 2), STILL["saikyo.hibi"][1], ("yori", 1.2), dict(must=(0,)))]}
CAM0 = {"app": ((-1.30, -4.30, 1.70), (-.66, -1.40, 1.20), 96, 5.6), "wasure": ((-.62, .10, 1.62), (.14, 2.60, 1.62), 60, 6.3), "hibi": ((1.10, 1.05, 1.86), (1.36, 2.50, 1.72), 66, 8)}
MUST = {"ore": (0,), "reki": (2, 3), "app": (1,), "ai": (), "yara": (0,), "damaru": (1, 2, 3), "settai": (0, 1, 2, 3), "wasure": (0,), "hibi": (), "top": (0,), "yappari": (0,), "ap_end": (0, 1, 2, 3)}
SCN = {k: dict(go=globals()[f"v_{k}"], cam=CAM0.get(k, STILL["saikyo." + k][1]), move=m, must=MUST[k], **({"cuts": CUTS[k]} if k in CUTS else {}), **({"free": (0, 1, 2, 3)} if k == "ai" else {}), **({"top": .432} if k == "ap_end" else {})) for k, m in SC_.items()}
def floor_(): return [[TC[0] + V3((a, b, TOP)) for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]] if not KOT[0][0].hide_render else []
daihon_run("saikyo", SCN, heads2, setup=lambda k: before("saikyo." + k), done=lambda k: after("saikyo." + k), floor=floor_, things={"ロボット": ROB, **{f"札{k}": FUDA[k] for k in range(3)}})

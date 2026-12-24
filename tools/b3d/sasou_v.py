# -*- coding: utf-8 -*-
"""家の居間の3本（gonin＝5人いたら・sasou＝友達を麻雀にさそう方法・line＝LINEに埋もれたスコア表）の**動き**。sasou3d.py が --timeline の時に読む（場所・人・物は sasou3d.py、時刻とカメラは daihon3d.py、部品は ugoki.py）。
書き方: v_動画_場面(u, d)。u＝場面の頭からの秒・d＝長さ（声の長さで変わるので、後半の動きは d の割合で書く）。A〜H＝0〜7
"""
VID = arg("--video", "gonin"); borrow("jansou3d.py", ["feet"]); REST = lambda i: tuple(PEOPLE[NM[i]]["body"]["R"]["rest"]); WALLP, RIVP = tuple(TB(.14, -.30, TOP + .10)), tuple(TB(-.02, -.29, TOP + .09))
def uchi(t, i, s, face="smile", turn=0.0, nod=0.0, k=0, T=2.7, tsumo=True):
    """こたつで打っている人: 順番に山へ手をのばして切る。まわりも、ちらっと見る"""
    h = utsu(t, s, REST(i), WALLP, RIVP, T) if tsumo else REST(i); sit_(i, k, s, face, (V3(h), None), turn + kyoro(t, i, .14), nod + iki(t, i, .02))
def yonin(t, faces=("smile", "joy", "smile", "joy"), look=None, lk=0.0, who=(0, 1, 2, 3)):
    """4人で打っている。look＝全員が見る場所・lk＝見る割合（0〜1）"""
    for s, i in enumerate(who):
        uchi(t, i, s, faces[s])
        if look is not None and lk > 0: h = PEOPLE[NM[i]]["body"]["head"]; a = h.rotation_euler[2]; look_at(i, look, 1.1); h.rotation_euler[2] = mix(a, h.rotation_euler[2], lk)
def aruku_(i, u, t0, t1, P, th=None, face="smile", hands=None, nod=0.0, turn=0.0, t_hands=None):
    """道 P を歩いて、着いたら th を向く。hands＝着いてからの手（t_hands 秒から）。歩いている間は、手をふる"""
    x, y, a, g, D, go = aruku(u, t0, t1, P); e = ease(sg(u, t1 - .14, t1 + .14)); a = a if th is None else muki(a, th, e); sw = .10 * math.sin(g * 9) * (1 - e); R, L = (tuple(v) for v in STAND); h0 = ((R[0], R[1] + sw, R[2]), (L[0], L[1] - sw, L[2])); q = ease(sg(u, t_hands if t_hands is not None else t1 - .05, (t_hands if t_hands is not None else t1 - .05) + .30)); h1 = hands or (R, L)
    B = put_person(i, V3((x, y, 0)), a, FL, 0, feet(g, D) if go else None, (V3(mix(h0[0], tuple(h1[0]), q)), V3(mix(h0[1], tuple(h1[1]), q)))); fc(i, face); B["head"].rotation_euler[2] = turn; B["head"].rotation_euler[0] += nod; vis(PHONE[i], False)
def tobi_(i, u, t0, t1, a, b, tha, thb, face="joy", h=.26):
    """席を立つ・座る: a → b へ、1回だけ跳んで移る（座る形と立つ形の間を通る）。a・b＝(x, y, 座っているか)"""
    k = sg(u, t0, t1); p = mix(a[:2], b[:2], ease(k)); s = mix(1.0 if a[2] else 0.0, 1.0 if b[2] else 0.0, ease(k)); z = 4 * h * k * (1 - k); B = put_person(i, V3((*p, 0)), muki(tha, thb, ease(k)), z + FL * (1 - s), s, None, (V3((.24, -.72, 1.10)), V3((-.24, -.72, 1.10))) if 0 < k < 1 else None); fc(i, face); legs(i, True); vis(PHONE[i], False); return k
SEATP = lambda k, s: (lambda p: (p.x, p.y, True))(TC[k] + Rz(s) @ V3((0, -.8 + SHIFT, 0)))
OUTR, OUTL = tuple(map(tuple, (UPR, UPL))), None; R0T, L0T = tuple(R0), tuple(L0); HOLD_ = tuple(map(tuple, HOLDP))
def wv(t, i=0): return wave(t, i)
# ================= 5人いたら =================
E5 = ((-2.75, -2.30), (-1.08, -2.22)); TH5 = th_((-1.08, -2.22), (.15, -4.8))
def v_gonin_go(u, d):      # 5人目が、いちばん元気に入ってくる → 席が無いと気づく
    q = ease(sg(u, d * .60, d * .60 + .30)); yonin(u, look=(-1.0, -2.2, 0), lk=ease(sg(u, .5, .8)) * (1 - ease(sg(u, d * .72, d * .72 + .3))))
    aruku_(4, u, .0, .85, E5, TH5, "joy" if q < .5 else "n", mix((wv(u * 1.0), tuple(UPL)), (R0T, L0T), q), turn=mix(0.0, -.75, q), nod=mix(0.0, .02, q)); RT(4).location.z += hop(u, .95, .13) * (q < .01)
def v_gonin_hima(u, d):      # ポケットに手を入れて、天井を見る。4人は楽しそうに打っている
    yonin(u + 3, ("joy", "smile", "joy", "smile")); q = ease(sg(u, .35, .85)); x = 1.10 + .012 * math.sin(u * 2.6); stand_(4, x, -2.16, th_((1.10, -2.16), (.1, -4.8)), "n", (V3((.118, -.705, .84)), V3((-.118, -.705, .84))), turn=mix(-.55, .18, q) + kyoro(u, 4, .10), nod=mix(.0, .30, q) - .10 * ease(sg(u, d * .72, d * .72 + .3)))
def v_gonin_miru(u, d):      # 後ろへ回って、手牌をのぞく → 5人目に急に光が当たる
    yonin(u + 1, ("n", "n", "smile", "n")); q = ease(sg(u, 1.05, 1.35)); P = ((1.75, -.72), (1.10, -.36), (.52, -.30)); aruku_(4, u, .0, .95, P, th_((.52, -.30), (.08, -1.5)), "n" if u < d * .72 else "joy", (V3((.05, -.60, 1.14)), L0), nod=-.26 * ease(sg(u, .8, 1.1)) + iki(u, 4))
    if u > .8: a = PEOPLE[NM[4]]["body"]["head"]; b = a.rotation_euler[2]; look_at(4, (0, -1.0, 0)); a.rotation_euler[2] = mix(b, a.rotation_euler[2], ease(sg(u, .8, 1.1)))
    LIT["gonin.miru"] = mix(1.0, .50, q); SPOT.energy = 260 * q
def v_gonin_chigau(u, d):      # 前の人が、思いがけない牌を切る → 5人目の目が、まんまるに
    for s in (0, 1, 3): uchi(u, s, s, "n", tsumo=False)
    g, k = ease(sg(u, .10, .34)), ease(sg(u, .40, .72)); a, b = V3((.030, -.420, TOP + .045)), V3((-.0050, -.206, TOP + .002)); w = V3(nage(tuple(a), tuple(b), k, .07)); KIRU.location = TC[0] + Rz(2) @ w; KIRU.rotation_euler = (math.radians(90) * (1 - k), 0, FR); bk = ease(sg(u, .82, 1.10)); h = mix(mix(REST(2), tuple(TB(a.x + .01, a.y - .035, a.z + .035)), g), tuple(TB(w.x + .010, w.y - .035, w.z + .045)), k); sit_(2, 0, 2, "n", (V3(mix(h, REST(2), bk)), None), nod=-.12 * (1 - bk)); vis([KIRU], True)
    o = ease(sg(u, .74, .90)); q = ease(sg(u, d * .60, d * .60 + .35)); stand_(4, .52, -.30, th_((.52, -.30), (.08, -1.5)), "n" if o < .5 or q > .5 else "wow", (V3(mix(mix((.05, -.60, 1.14), (.12, -.60, 1.16), o), (.040, -.600, 1.135), q)), V3(mix(mix(L0T, (-.12, -.60, 1.16), o), L0T, q))), nod=-.18 + .10 * o * (1 - q) + iki(u, 4)); look_at(4, (0, -1.0, 0)); PEOPLE[NM[4]]["body"]["head"].rotation_euler[1] = .14 * q      # 首をかしげて考える
def v_gonin_kotae(u, d):      # うなずきながら、メモを取る
    yonin(u + 2, ("n", "n", "smile", "n")); w = .010 * math.sin(u * 17) * (u > d * .42); stand_(4, .56, -.34, th_((.56, -.34), (.20, -3.2)), "smile" if u < .5 else "joy", (V3((.045 + w, -.545, 1.07 + w * .5)), V3((-.060, -.560, 1.02))), nod=-.12 - un(u, .35, 2, .16, .36), turn=kyoro(u, 4, .06)); h, h2 = HAND(4, "L"), HAND(4)
    bpy.data.objects["me1"].location = h + V3((0, .012, .050)); bpy.data.objects["me2"].location = h + V3((0, .036, .111)); [setattr(bpy.data.objects[n], "rotation_euler", (math.radians(-22), 0, 0)) for n in ("me1", "me2")]; bpy.data.objects["me3"].location = h2 + V3((-.010, .012, .035))
def v_gonin_naisho(u, d):      # 口の前に指を立てる → 4人が、いっせいにふり向く
    q = ease(sg(u, .30, .60)); k = ease(sg(u, d * .46, d * .46 + .22)); yonin(u, ("n",) * 4, look=(.56, -.34, 0), lk=k); stand_(4, .56, -.34, th_((.56, -.34), (.15, -3.2)), "smile", (V3(mix(R0T, (.030, -.640, 1.150), q)), L0), nod=iki(u, 4), turn=.16 * math.sin(u * 3.2) * q); p = HAND(4)
    for n, dz in (("sy0", .052), ("sy1", .080)): bpy.data.objects[n].location = p + V3((0, .008, dz)) if q > .6 else V3((0, 0, -60))
def v_gonin_koutai(u, d):      # 手前の人が席を立ち、5人目が座る。立った人は、もう後ろへ回る
    for i, s in ((1, 1), (2, 2), (3, 3)): uchi(u, i, s, "smile", nod=.02)
    s0 = SEATP(0, 0); a, b = (-1.08, -2.20, False), (1.02, -2.32, False); tha = th_((-1.08, -2.20), (.20, -4.8)); k = tobi_(0, u, .20, .72, s0, a, 0.0, tha)
    if k >= 1: q = ease(sg(u, .80, 1.05)); stand_(0, a[0], a[1], tha, "joy", (V3(mix((.24, -.72, 1.10), wv(u), q)), V3(mix((-.24, -.72, 1.10), L0T, q))))
    k = tobi_(4, u, .85, 1.40, b, s0, FR, 0.0)
    if k <= 0: stand_(4, b[0], b[1], FR, "smile", (V3(UPR), L0), turn=.30)
    elif k >= 1: uchi(u, 4, 0, "smile")
def v_gonin_toriai(u, d):      # 全員が後ろに回ろうとして、押し合う。卓は、からっぽ
    for i, x, y, f, h, t, sx in ((1, -.70, -.40, "joy", (UPR, L0), .30, -1), (3, -.34, -.12, "smile", (UPR, UPL), .15, -1), (4, .02, -.42, "joy", (UPR, UPL), 0, -1), (2, .38, -.12, "joy", (R0, UPL), -.15, 1), (0, .74, -.40, "smile", (R0, UPL), -.30, 1)):
        t1 = .85 + .10 * (i % 3); os_ = .045 * math.sin(u * 7.5 + i * 2.2) * ease(sg(u, t1, t1 + .3)); aruku_(i, u, .04 * i, t1, ((x + sx * 1.35, y - .10), (x, y)), FR + x * .35, f, h, turn=t); RT(i).location.x += os_; PEOPLE[NM[i]]["body"]["head"].rotation_euler[1] = os_ * 1.6
def v_gonin_ap_end(u, d):
    for j, i in enumerate((0, 1, 4, 2, 3)): a = wv(u, i); stand_(i, (j - 2) * .54, -2.0 + .12 * abs(j - 2), FR - (j - 2) * .08, "joy" if j in (1, 2, 4) else "smile", ((a, L0), (a, L0), (a, hidari(wv(u, i + 1))), (R0, hidari(a)), (R0, hidari(a)))[j], turn=kyoro(u, i, .10), nod=iki(u, i, .03)); RT(i).location.z += hop(u, .30, .10) * (j == 2)
# ================= 友達を麻雀にさそう方法 =================
def v_sasou_hitori(u, d):      # ぬいぐるみ相手に、1人で打つ
    q = ease(sg(u, .55, .90)); r = ease(sg(u, d * .62, d * .62 + .4)); sit_(0, 0, 2, "worry" if r > .4 else "n", (TB(mix(.12, .04, q), -.36, TOP + .10 + .02 * math.sin(u * 3)), None), turn=mix(kyoro(u, 0, .1), .42, q) * (1 - .4 * r), nod=-.10 - .12 * r + iki(u)); nu_seat(0, 0, 3); nu_seat(1, 0, 1); nu_seat(2, 0, 0)
def v_sasou_app(u, d):      # 2人でスマホの麻雀。画面を見せ合って笑う
    q = ease(sg(u, d * .48, d * .48 + .3)); w = lambda i: (V3((HOLD_[0][0], HOLD_[0][1], HOLD_[0][2] + .016 * tap((u + i * .23) % .62, .05))), V3(HOLD_[1])); sit_(0, 0, 2, "smile" if u < .5 else "joy", w(0), nod=-.12 + iki(u) + .05 * abs(math.sin(u * 8)) * q, turn=mix(-.05, -.42, q)); sit_(1, 0, 1, "joy", w(1), nod=-.10 + iki(u, 1) + .05 * abs(math.sin(u * 8 + 1)) * q, turn=mix(.05, .38, q)); vis(PHONE[0], True); vis(PHONE[1], True); nu_seat(1, 0, 3); nu(0, (1.10, -2.34, FL), .35, 1.05); nu(2, (-1.22, -2.30, FL), -.35, 1.05)
def v_sasou_sawaru(u, d):      # 牌を持ち上げて、目を丸くする → もう1回、打ってみる
    up = ease(sg(u, .25, .60)); b = tap(u, d * .56, .30) + tap(u, d * .56 + .42, .30); h = mix(tuple(TB(.10, -.30, TOP + .06)), (.175, -.620, 1.245), up); h = mix(h, tuple(TB(.10, -.30, TOP + .06)), min(1, b)); sit_(1, 0, 2, "wow" if up > .7 and u < d * .55 else "joy", (V3(h), None), turn=.10, nod=.04 * up); a = u > d * .5; sit_(0, 0, 1, "joy" if a else "smile", (TB(.05, -.28, TOP + .10), None), turn=-.45 + kyoro(u, 0, .06), nod=iki(u)); MOCHI.location = RT(1).matrix_basis @ (HAND(1) + V3((0, .014, .062))); MOCHI.rotation_euler = (math.radians(84), 0, .12); nu_shelf(2); nu_seat(1, 0, 3); nu(0, (1.16, -2.34, FL), .35, 1.05)
def v_sasou_yoru(u, d):      # 暗い部屋。スマホの光で、顔だけ明るい。うとうと → はっと起きる
    s = ease(sg(u, d * .40, d * .62)) * (1 - ease(sg(u, d * .66, d * .66 + .14))); sofa(1, OY, "smile" if s > .5 else "joy", (V3((HOLD_[0][0], HOLD_[0][1], HOLD_[0][2] + .014 * tap((u) % .55, .05) * (s < .2))), V3(HOLD_[1])), -.14 - .26 * s); vis(PHONE[1], True); pl_.location = RT(1).matrix_basis @ V3((0, -.50, 1.10)); PLIT.energy = 11 + .8 * math.sin(u * 9)
def v_sasou_f2(u, d):      # 友達が、次の友達を2人つれてくる
    a = wv(u); sit_(0, 0, 2, "joy", REACH if u < .6 else (a, None), nod=iki(u)); sit_(1, 0, 3, "joy", (V3((.24, -.70, 1.42 + .03 * math.sin(u * 9))), None), turn=-.55)
    for i, P, t0, t1, th, f, h in ((2, ((2.55, -.55), (.98, -.62)), .10, 1.00, th_((.98, -.62), (-.4, -3.4)), "smile", (V3(wv(u, 2)), L0)), (3, ((3.05, -.95), (1.50, -.98)), .10, 1.05, th_((1.50, -.98), (0, -3.6)), "joy", (R0, V3(hidari(wv(u, 3)))))): aruku_(i, u, t0, t1, P, th, f, h)
    nu_shelf(0, 2); nu(1, (-1.30, -2.25, FL), -.4, 1.05)
def v_sasou_f8(u, d):      # 4人が8人に: あとの4人が歩いてきて、2つめのこたつに座る
    yonin(u, look=(1.2, .6, 0), lk=ease(sg(u, .2, .5)) * (1 - ease(sg(u, 1.5, 1.9))))
    for j, s in enumerate((1, 0, 2, 3)):      # 右の席から順に。席の横まで歩いて、1回跳んで座る
        i = 4 + s; x, y, _ = SEATP(1, s); q = (x + (0, .42, 0, -.42)[s], y + (-.42, 0, .42, 0)[s]); W_ = ((x + 1.15, y - .50), q) if s == 0 else ((x + 1.45, y + .06), q) if s == 1 else ((x + 1.00, y + .62), q) if s == 2 else ((x - .30, y + 1.05), (x - .42, y + .40), q); t1 = .92 + .16 * j      # 2秒の場面なので、席の近く（1mほど）から歩く。遠くから来ると、走って見える
        if u < t1: aruku_(i, u, .02 * j, t1 - .02, W_, None, "smile")
        elif tobi_(i, u, t1, t1 + .42, (*q, False), SEATP(1, s), math.atan2(-(W_[-1][0] - W_[-2][0]), W_[-1][1] - W_[-2][1]), s * math.pi / 2, "joy", .20) >= 1: uchi(u, i, s, ("joy", "smile")[s % 2], k=1)
    nu_shelf(0, 1, 2)
def v_sasou_konai(u, d):      # ソファでみかん。スマホに途中の結果 → 手が止まる
    q = ease(sg(u, d * .46, d * .46 + .16)); e = tap(u % 1.1, .10, .6) * (1 - q); m = mix((-.215, -.640, 1.06), (-.060, -.640, 1.17), e); sofa(4, OK_, "wow" if q > .5 else "smile", (V3((.085, -.590, .985 + .03 * q)), V3(m)), -.10 - .06 * q); hold(4, (-.012, .004, .070), 8, False, "R", -30); bpy.data.objects["mkte"].location = HAND(4, "L") + V3((0, .02, .052))
def v_sasou_ap_end(u, d):
    for i in range(8): j = i % 4; a = wv(u, i); stand_(i, (j - 1.5) * .60 + (-.15 if i < 4 else .15), -2.10 if i < 4 else -1.28, FR + (j - 1.5) * .05, "joy" if i % 2 else "smile", ((a, L0), (R0, hidari(a)), (a, hidari(wv(u, i + 2))), (R0, hidari(a)))[j] if i < 4 else (a, hidari(wv(u, i + 1))) if i % 2 else (a, L0), turn=kyoro(u, i, .09), nod=iki(u, i, .03))
    [nu(k, ((k - 1) * .62 - .15, -2.62, FL), (1 - k) * .10 + .05 * math.sin(u * 2 + k), 1.10) for k in range(3)]
# ================= LINEに埋もれたスコア表 =================
def v_line_game(u, d): sit_(0, 0, 2, "joy" if u > .5 else "smile", (V3((HOLD_[0][0], HOLD_[0][1], HOLD_[0][2] + .016 * tap(u % .6, .05))), V3(HOLD_[1])), nod=.04 - un(u, d * .52, 2, .15, .34), turn=kyoro(u, 0, .05)); vis(PHONE[0], True); PLIT.energy = 1.2; pl_.location = RT(0).matrix_basis @ V3((0, -.48, 1.10))      # 得意げにうなずく
def v_line_tomo(u, d):      # 「友達と打った麻雀は？」 → 4人が、いっせいに目をそらす
    for i, a, n in ((0, .85, .12), (1, .80, .20), (2, -.70, .22), (3, -.85, .10)): q = ease(sg(u, d * .50 + .03 * i, d * .50 + .03 * i + .18)); uchi(u, i, i, "smile" if q < .5 else "n", tsumo=q < .1); PEOPLE[NM[i]]["body"]["head"].rotation_euler = (mix(math.radians(8) + iki(u, i), math.radians(8) + n, q), 0, mix(kyoro(u, i, .2), a, q))
def v_line_hiraku(u, d):      # 紙をめくって数える → お手上げ
    q = ease(sg(u, d * .58, d * .58 + .26)); s = math.sin(u * 5.2); sit_(0, 0, 2, "n" if q < .4 else "worry", (V3(mix(tuple(TB(.10 + .10 * s, -.30, TOP + .06 + .03 * abs(s))), (.175, -.665, 1.27), q)), V3(mix(tuple(TB(-.14, -.32, TOP + .05)), (-.175, -.665, 1.27), q))), nod=mix(.10, -.26, q), turn=mix(.10 * s, 0.0, q))
def v_line_ap_calc(u, d):      # 友達が、となりでスマホを見せる → 二度見
    q = ease(sg(u, .12, .45)); w = ease(sg(u, .55, .75)); sit_(0, 0, 2, "worry" if w < .5 else "wow", turn=mix(.05, -.42, ease(sg(u, .35, .60))) + .10 * tap(u, .62, .3), nod=iki(u)); sit_(1, 0, 1, "joy", (V3(REST(1)), V3(mix(tuple(TB(-.10, -.34, TOP + .10)), (-.225, -.610, 1.235), q))), turn=.12, nod=iki(u, 1)); hold(1, (0, .006, .072), 50, True, "L")
def v_line_yatta(u, d):      # 1位だった！ 紙の上では、ねこが丸くなっている
    b = banzai(u); q = ease(sg(u, .10, .40)); sit_(0, 0, 2, "joy", (V3(mix(REST(0), b[0], q)), V3(mix(tuple(TB(-.05, -.40, TOP + .02)), b[1], q))), nod=.05 * math.sin(u * 5)); sit_(1, 0, 1, "joy", (V3(REST(1)), V3(mix(tuple(TB(-.05, -.40, TOP + .02)), hidari(wv(u, 1)), ease(sg(u, .35, .65))))), turn=.22); bpy.data.objects["nk1"].scale = (1.35, 1.0, .62 * (1 + .035 * math.sin(u * 2.2)))
def v_line_ap_end(u, d):      # 今度は全員が、画面を見せてくる
    for i in range(4): a = wv(u, i); r = .012 * math.sin(u * 3 + i); stand_(i, (i - 1.5) * .60, -2.0 + .10 * abs(i - 1.5), FR - (i - 1.5) * .06, "joy" if i % 2 else "smile", (V3((.20, -.66, 1.18 + r)), hidari(a)) if i < 2 else (a, V3((-.20, -.66, 1.18 + r))), turn=kyoro(u, i, .08), nod=iki(u, i, .03)); hold(i, (0, .012, .076), 0, True, "R" if i < 2 else "L")
# ================= 場面の表（カメラは sasou3d.py の STILL と同じ所に着く） =================
LIT = {}; MOVE_ = {"gonin": dict(go=("yori", 1.0), hima=("mawari", .8), miru=("sagari", 1.0), chigau=("yori", 1.4), kotae=("mawari_", 1.0), naisho=("zoom", 1.0), koutai=("hiki", 1.0), toriai=("yoko", 1.0), ap_end=("yori", .6)),
                   "sasou": dict(hitori=("yori", 1.4), app=("mawari", 1.0), sawaru=("zoom", 1.2), yoru=("yoko", 1.0), f2=("hiki", 1.0), f8=("agari", 1.4), konai=("yori", 1.2), ap_end=("mawari", .5)),
                   "line": dict(game=("yori", 1.2), tomo=("mawari", 1.0), hiraku=("sagari", .8), ap_calc=("yoko", .8), yatta=("agari", .8), ap_end=("yori", .6))}[VID]
MUST = {"gonin.go": (4,), "gonin.hima": (4,), "gonin.miru": (4,), "gonin.chigau": (4, 2), "gonin.kotae": (4,), "gonin.naisho": (4,), "gonin.koutai": (0, 4), "gonin.toriai": (0, 1, 2, 3, 4), "gonin.ap_end": (0, 1, 2, 3, 4), "sasou.app": (0, 1), "sasou.sawaru": (1, 0), "sasou.f2": (0, 1, 2, 3), "sasou.ap_end": tuple(range(8)), "line.ap_calc": (0, 1), "line.yatta": (0, 1), "line.ap_end": (0, 1, 2, 3)}
SCN = {k: dict(go=globals()[f"v_{VID}_{k}"], cam=STILL[f"{VID}.{k}"][1], move=m, **({"must": MUST[f"{VID}.{k}"]} if f"{VID}.{k}" in MUST else {}), **({"top": .432} if k == "ap_end" else {})) for k, m in MOVE_.items()}
def floor_(): return [[TC[k] + V3((a, b, TOP)) for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))] for k in ((0, 1) if VID == "sasou" else (0,)) if not KOT[k][0].hide_render]
daihon_run(VID, SCN, heads_, setup=lambda k: before(f"{VID}.{k}"), done=lambda k: after(f"{VID}.{k}", LIT.get(f"{VID}.{k}")), floor=floor_, things={"切る牌": KIRU, "持つ牌": MOCHI, "ぬいぐるみ1": bpy.data.objects["nqk"], "ぬいぐるみ2": bpy.data.objects["nqu"], "ぬいぐるみ3": bpy.data.objects["nqc"]})

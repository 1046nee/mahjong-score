# -*- coding: utf-8 -*-
"""「もし雀荘で働くなら」の**動き**。hataraku3d.py が --timeline の時に読む（場所・人・物は hataraku3d.py、時刻とカメラは daihon3d.py、部品は ugoki.py）。c17＝主役の店員・c18＝飲み物を運ぶ店員・c8／c10＝言い合う2人・c4＝電話のお客さん"""
NM = ALLP; R0T, L0T = tuple(STAND_[0]), tuple(STAND_[1]); HD = lambda n: PEOPLE[n]["body"]["head"]; W2 = lambda n, w: tuple(PEOPLE[n]["root"].matrix_basis.inverted() @ V3(w))      # 世界の場所 → その人の体の中の場所
borrow("jansou3d.py", ["feet"]) if "feet" not in globals() else None
def aruku_(n, u, t0, t1, P, th=None, hands=None, face="smile", carry=False, turn=0.0, bow=0.0):
    """道 P を歩いて（走って）、着いたら th を向く。carry＝手に物を持っている（手をふらない）"""
    x, y, a, g, D, go = aruku(u, t0, t1, P); e = ease(sg(u, t1 - .14, t1 + .16)); a = a if th is None else muki(a, th, e); sw = 0 if carry else .11 * math.sin(g * 8) * (1 - e); h = hands or (R0T, L0T); q = 1.0 if carry else ease(sg(u, t1 - .05, t1 + .25)); stand(n, (x, y), a, (mix((R0T[0], R0T[1] + sw, R0T[2]), tuple(h[0]), q), mix((L0T[0], L0T[1] - sw, L0T[2]), tuple(h[1]), q)), face, bow, turn, feet(g, D) if go else None)
def utsu_(n, s, t, face="n", turn=0.0): sit_as(n, n, face, TB(.048, -.455, TOP + .03).lerp(TB(.10, -.27, TOP + .09), math.sin(math.pi * q)) if (q := (t * .42 + s * .43) % 1.7) < 1 else None, turn + kyoro(t, s, .10))
def v_op(u, d):      # 「どれ？」と、人さし指を立てる → 6つの道具を、右から左へ指でなぞる
    q = ease(sg(u, .18, .50)); k = ease(sg(u, d * .50, d * .92)); stand("c17", (0, -5.02), FRONT_, (mix(R0T, (.215 + .06 * math.sin(math.pi * k), -.66, 1.300 - .04 * math.sin(math.pi * k)), q), L0T), "smile" if u < d * .5 else "joy", 0, .22 * math.sin(k * math.tau) + kyoro(u, 0, .05)); HD("c17").rotation_euler[1] = .10 * q * math.sin(u * 2.4); away("c18"); p = V3(PEOPLE["c17"]["body"]["R"]["hand"].location)
    for n_, dz in (("yb0", .058), ("yb1", .088)): bpy.data.objects[n_].location = p + V3((0, 0, dz)) if q > .5 else V3((0, 0, -60))
def v_fuku(u, d):      # 卓いっぱいの牌を、布でふく（左右に行き来しながら、手前へ）
    away("c15", "c17", "c12"); a = (H_.x - .82, H_.y + .06); x = .085 * math.sin(u * 6.2); y = -.02 - .10 * sg(u, 0, d); stand("c17", a, facing(a, (H_.x + .35, H_.y - .34)), None, "smile", 7 + .8 * math.sin(u * 6.2)); reach("c17", (H_.x - .26 + x, H_.y + y, TOP + TT + .030), (H_.x - .46, H_.y + .20, TOP + .045)); h = HD("c17"); h.rotation_euler[2] = -.62 + x * .5; hw = PEOPLE["c17"]["root"].matrix_basis @ V3(PEOPLE["c17"]["body"]["R"]["hand"].location); bpy.data.objects["fk"].location = (hw.x + .03, hw.y, TOP + TT + .011); h.rotation_euler[0] -= .14 + iki(u)
def v_nomi(u, d):      # お盆を持って、通路をこちらへ歩いてくる
    x, y, a, g, D, go = aruku(u, -.35, d + .35, [(-.10, -2.35), (-.05, -4.25)]); stand("c18", (x, y), FRONT_ + .10, ((.13, -.56, .99), (-.13, -.56, .99)), "smile" if u < d * .5 else "joy", walk=feet(g, D), turn=kyoro(u, 1, .16)); HD("c18").rotation_euler[0] += iki(u, 1, .02)
def v_honso(u, d): pass      # 1席空いた卓へ、店員が歩いてきて座る（#0 の fill の場面を、この長さで）
def v_daiso(u, d):      # 電話のお客さんが席を外し、店員が代わりに打つ
    away("c18"); q = (u * .55 + .2) % 1.5; h = TB(.048, -.455, TOP + .03).lerp(TB(.10, -.27, TOP + .09), math.sin(math.pi * q)) if q < 1 else TB(.048, -.455, TOP + .03); sit_as("c17", "c4", "smile" if u < d * .7 else "worry", h, kyoro(u, 2, .12)); p = (-.62 + .16 * math.sin(u * 1.1), -3.10); stand("c4", p, facing((-.62, -3.10), (-3.9, -3.7)) + .15 * math.sin(u * 1.1), ((.185, -.74, 1.20), (L0T[0], L0T[1] - .10 * abs(math.sin(u * 3.1)), L0T[2] + .10 * abs(math.sin(u * 3.1)))), "smile", 2); HD("c4").rotation_euler[0] += un(u, .4, 3, .12, .42); grip("c4", PH4, (-.022, .012, .045))
PF0 = [(o, tuple(o.location), tuple(o.scale)) for o in bpy.data.objects if o.name.startswith("pf") and o.name[2:].isdigit()]
def v_tomaru(u, d):      # 卓から、けむり。店員が工具箱を持って走ってくる → 4人が同じ角度でのぞきこむ
    for k in range(4): sit_as(f"c{k}", f"c{k}", "worry", turn=kyoro(u, k, .05)); HD(f"c{k}").rotation_euler[0] -= .10 * ease(sg(u, d * .55, d * .55 + .25))
    away("c0"); vis([o for o in bpy.data.objects if o.name.startswith("chM0")], False); aruku_("c17", u, -.15, .95, [(-2.30, -3.05), (-1.05, -1.80), (-.55, -.98)], facing((-.55, -.98), (.5, -3.4)), ((.25, -.74, 1.45), (-.20, -.775, .90)), "n")
    for j, (o, p, s_) in enumerate(PF0): z = ((p[2] - TOP) + u * .34) % .46; r = z / .43; o.location = (p[0] * (.5 + 1.3 * r) + .012 * math.sin(u * 3 + j), p[1] * (.5 + 1.3 * r), TOP + z); o.scale = tuple(v * (.35 + .95 * r) * (1 - max(0, r - .82) / .30) for v in s_)      # けむり: 上へのぼりながら広がり、消える
BT_ = bpy.data.objects.new("sutehai", deck_mesh("m5", BK_A)); add(BT_)
def v_sanma(u, d):      # 萬子の2〜8を、1枚ずつ箱へ移す
    away("c15", "c17", "c12"); a = (H_.x + .82, H_.y + .06); T_ = .80; n, q = divmod(u, T_); k = q / T_; A, B = (H_.x + .10 - .045 * n, H_.y + .02, TOP + TT / 2 + .001), (H_.x + .27, H_.y - .02, TOP + .030); g = nage(A, B, ease(sg(k, .12, .52)), .09); h = mix(g, A if n >= 0 else A, ease(sg(k, .58, .96))); h = (h[0] - .045 * ease(sg(k, .58, .96)), h[1], max(h[2], TOP + TT) + .035)
    stand("c17", a, facing(a, (H_.x - .35, H_.y - .34)), None, "smile", 7); reach("c17", (H_.x + .46, H_.y + .20, TOP + .060), h); e = HD("c17"); e.rotation_euler[2] = .62 + .06 * math.sin(k * math.tau); e.rotation_euler[0] -= .14 + iki(u); BT_.location = g; BT_.rotation_euler = (0, 0, .5 * math.sin(math.pi * sg(k, .12, .52)))
def v_mome(u, d):      # 2人が、紙を持って言い合う。かわるがわる、ぐっと前へ出る。手は出さない
    for n, s in (("c9", 0), ("c11", 1)): sit_as(n, n, "worry", None, .30 * math.sin(u * 2.3) * (1 if s else -1))
    a, b = (S_.x - .46, S_.y - 1.22), (S_.x + .46, S_.y - 1.22); w = math.sin(u * 3.6); s = .012 * math.sin(u * 31); stand("c8", a, FRONT_ + .75, ((.10 + s, -.52, 1.02 + abs(s)), (-.10 + s, -.52, 1.02 + abs(s))), "n", 6 + 4 * w); stand("c10", b, FRONT_ - .75, ((.22, -.55 - .03 * w, 1.12 + .03 * math.sin(u * 9)), L0T), "n", 6 - 4 * w); away("c17", "c18")
    for n in (8, 10): vis(FACES[200 + n]["base"], False); vis(FACES[200 + n]["frown"], True); r = 1 + .16 * math.sin(u * 8 + n); [setattr(o, "scale", (r, .8 * r, .8 * r)) for o in bpy.data.objects if o.name.startswith(f"st{n}")]; [setattr(o, "scale", (1.0 + .10 * abs(math.sin(u * 3.6)), .45, .8 + .10 * abs(math.sin(u * 3.6)))) for o in bpy.data.objects if o.name.startswith(f"ck{n}")]
def v_ap_calc(u, d):      # 店員が2人の間でスマホを見せる → 2人が同時に首をかしげる → 笑う
    a, b = (S_.x - .66, S_.y - 1.05), (S_.x + .66, S_.y - 1.05); q = ease(sg(u, .20, .55)); k = tap(u, d * .42, .70); f = "n" if u < d * .75 else "smile"
    for n, p, s in (("c8", a, 1), ("c10", b, -1)): stand(n, p, FRONT_ + .35 * s, None, f, turn=.5 * s); HD(n).rotation_euler[1] = .20 * k * s
    stand("c17", (S_.x, S_.y - 1.42), FRONT_, (mix((.12, -.60, 1.02), (.235, -.64, 1.34), q), L0T), "joy", turn=kyoro(u, 3, .20)); grip("c17", PH17)
def v_zen(u, d):      # 店じゅうがスマホを見て笑う。店員が、はじめて座ってお茶を飲む
    for i in range(18):
        if i in (5, 17): continue
        q = PEOPLE[f"c{i}"]; legs_pose(q, 1); pose_body(q["body"], *[V3(x) for x in HOLDP]); h = q["body"]["head"].rotation_euler; h[0] -= .10 - .035 * abs(math.sin(u * 5 + i * 1.3)); h[2] = kyoro(u, i, .12); face_set(FACES, 200 + i, "joy" if i % 3 == 0 else "smile")
    for j, (n, x, y, f_) in enumerate((("c8", -1.16, -3.12, "joy"), ("c10", -.60, -2.92, "smile"), ("c9", .60, -2.92, "joy"), ("c4", 1.16, -3.12, "smile"))): stand(n, (x, y), FRONT_ + x * .15, HOLDP, f_, turn=kyoro(u, j, .18)); HD(n).rotation_euler[0] -= .10 - .035 * abs(math.sin(u * 5 + j))
    q = PEOPLE["c17"]; q["body"]["bow"] = 0; r = q["root"]; r.scale = (1.15,) * 3; r.rotation_euler = (0, 0, FRONT_); r.location = V3((0, -3.78, 0)) + V3((0, -.8 * 1.15, -SIT_DROP * 1.15)); k = ease(sg(u, .30, .70)) * (1 - ease(sg(u, d * .52, d * .52 + .35))); z = mix((.034, -.540, 1.02), (.034, -.590, 1.135), k); legs_pose(q, 1); pose_body(q["body"], V3(z), V3(hidari(z))); q["body"]["head"].rotation_euler[0] += .10 * k - .05 * tap(u, d * .66, .8); face_set(FACES, 217, "joy" if u > d * .6 else "smile"); p = (V3(q["body"]["R"]["hand"].location) + V3(q["body"]["L"]["hand"].location)) / 2
    bpy.data.objects["yn0"].location = p + V3((0, .016, .020)); bpy.data.objects["yn1"].location = p + V3((0, .016, .053)); away("c18")
def v_ap_end(u, d):
    away("c18")
    for j, (n, x, y, f_, hd) in enumerate((("c8", -.30, -3.42, "joy", "R"), ("c10", .30, -3.42, "joy", "L"), ("c4", -.92, -3.24, "smile", "R"), ("c17", .92, -3.24, "joy", "L"), ("c9", -.62, -2.62, "smile", "RL"), ("c11", 0, -2.62, "joy", "RL"), ("c0", .62, -2.62, "smile", "RL"), ("c1", -1.22, -2.52, "joy", "R"), ("c3", 1.22, -2.52, "smile", "L"))): a = wave(u, j); stand(n, (x, y), FRONT_ + x * .10, (a if "R" in hd else R0T, hidari(wave(u, j + 2)) if "L" in hd else L0T), f_, 0, kyoro(u, j, .10)); HD(n).rotation_euler[0] += iki(u, j, .03)
MOVE_ = dict(op=("yori", 1.0), fuku=("mawari", .8), nomi=("hiki", 1.6), honso=("yoko", .8), daiso=("zoom", 1.2), tomaru=("agari", .8), sanma=("mawari_", .8), mome=("yori", 1.4), ap_calc=("zoom", 1.0), zen=("sagari", 1.0), ap_end=("yori", .5)); MUST = dict(op=("c17",), nomi=("c18",), daiso=("c17", "c4"), tomaru=("c1", "c2", "c3", "c17"), mome=("c8", "c10"), ap_calc=("c8", "c10", "c17"), zen=("c17", "c9", "c10"), ap_end=("c8", "c10", "c4", "c17", "c9", "c11", "c0"))
SCN = {k: dict(go=globals()[f"v_{k}"], cam=STILL[k][1], move=m, **({"must": MUST[k]} if k in MUST else {}), **({"top": .432} if k == "ap_end" else {})) for k, m in MOVE_.items()}; TL_ = {s["key"]: s["t"][1] - s["t"][0] for s in json.load(open(arg("--timeline", ""), encoding="utf-8"))}
for k in SCN: SCN[k]["go"] = (lambda f, k: lambda u, d: (before(k, u, d), f(u, d)))(SCN[k]["go"], k)      # まわりの人も、毎コマ動かす
def floor_(): return [[C + V3((a, b, TOP)) for a, b in ((-.45, -.45), (.45, -.45), (.45, .45), (-.45, .45))] for C in (V3((0, 0, 0)), V3(H_), V3(F_), V3(S_))]
daihon_run("hataraku", SCN, heads_, floor=floor_, things={"ふきん": bpy.data.objects["fk"], "抜く牌": BT_, "湯のみ": bpy.data.objects["yn0"]})

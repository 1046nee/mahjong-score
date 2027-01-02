# -*- coding: utf-8 -*-
"""「麻雀牌の、変遷150年」の、人の出る場面（hitoire.py --video paihen が読む）。物の場面は paihen3d.py。部屋・人・紙は「集計係あるある」（shukei_hito.py）と同じ。
卓は、天板を裏返した緑の布の面。手前の席（0）は、見ている人の席なので、だれも座らせない（後頭部で卓をふさがない）"""
exec(compile(open(os.path.join(_D, "shukei_hito.py"), encoding="utf-8").read(), "shukei_hito.py", "exec")); FU.clear(); CAM.clear(); HITO.clear(); SHU = yomu("suwaru3d"); globals()["SW_"] = SHU
_K = yomu("paihen3d"); _K.SH.update({}); SW.SH = _K.SH; SHUU = tuple(_K.SH); SW = _K; EXPO = {}
T_K = dict(nokoru=3.388, deji=4.129, ap_end=5.062); NK = 1.93
def heya3():
    def f(): SHU.ie(add(bpy.data.objects.new("heya", None)), 0.0, hiza0=0); SHU.akari((1, 0, 0)); SHU.yamas(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(sc.objects) if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("heri") and abs(o.location.x) < .1]      # まん中の畳のふちは、こたつの1本足に見えるので、出さない
    oku_(f, (0, 0, TOPM), .1)
def s_nokoru(u):
    """こたつの緑の布の、まん中に紙のスコア表。3人がこまった顔 → 紙に寄る（合計の所が、空いている）"""
    t = u * T_K["nokoru"]; heya3(); hyo((0, .0, TOPM + .004), (0, 0, 0), .74); f = "worry"; kotatsu({1: f, 2: f, 3: f}, {}, {1: .12 + .05 * math.sin(t * 2), 3: -.12 + .05 * math.sin(t * 2 + 1)}, {1: .16, 2: .20 + .05 * math.sin(t * 2.4), 3: .16})
    if t < NK: q = t / NK; miru((0, .16, TOPM + .16), 1.84 - .16 * q, 28, 10 - 14 * q)
    else: q = (t - NK) / (T_K["nokoru"] - NK); miru((0, -.02, TOPM), .36 - .05 * nm_(q), 62, -5 + 6 * q)
def s_deji(u):
    """4人の部屋をうしろに残して、手前のスマホ（画面は、クリップで重ねる）に3人分の点数を入れる"""
    t = u * T_K["deji"]; heya3(); j = "joy" if t > 2.75 else "smile"; kotatsu({1: j, 2: j, 3: j}, {}, {1: .22, 3: -.22}, {1: .10, 2: .12, 3: .10}); miru((0, .16, TOPM + .18), 1.90 - .08 * u, 28, -5 + 8 * u)
def hori(i, x, kind, rot, face, hands, y=-.9, h=.84, usu=.34, hop=0.0):
    """牌（または紙の札）に浮き彫りになった人 i。rot＝牌の底のまん中から見た向き（3×3）。**体は、牌の前に、うすくつぶして重ねる**（手と顔は動く）"""
    k = h / _K.TL; at = {"kami": .012, "furu": _K.TT * k, "ima": _K.TT * k}[kind]; lo = min((rot @ V3((sx * _K.TW * k / 2, sy * at / 2, z))).z for sx in (-1, 1) for sy in (-1, 1) for z in (0, h)); B = V3((x, y, .012 - lo + hop)); E = Matrix.Translation(B) @ rot.to_4x4()
    e = _K.hero((0, 0, 0), k, kind, name=f"hp{i}", c="z5"); e.matrix_world = E @ Matrix.Translation((0, 0, h / 2)) @ (_K.TATSU if len(_K.TATSU.row) == 3 else _K.TATSU.to_3x3()).to_4x4() @ Matrix.Scale(k, 4)
    PEOPLE[NM[i]]["ukibori"] = True; tatsu(i, 0, 0, face, hands); bpy.context.view_layer.update(); s = h * 1.00; usu = .10 if kind == "kami" else usu; f = at / 2 + s * usu * .16; M0 = RT(i).matrix_world.copy(); RT(i).matrix_world = E @ Matrix.Translation((0, -f, h * .05)) @ Matrix.Diagonal((s, s * usu, s, 1)) @ M0
def s_end(u):
    """締め: 4つの困りごとが、そのまま4人になっている（2027-01-02 ユーザーの指定）。紙＝倒れる・竹＝ゆらゆら・表と裏＝くるくる・上下＝正しい向きになって、ニッコリ"""
    t = u * T_K["ap_end"]; studio(k=1.05, c="#2F98A8", c2="#17606E"); a = t * 5.2; RX_, RY_, R_ = (lambda w: Matrix.Rotation(w, 3, "X")), (lambda w: Matrix.Rotation(w, 3, "Y")), (lambda w: Matrix.Rotation(w, 3, "Z")); X_ = (-1.09, -.37, .37, 1.07)
    q = KG.cl((t - 1.35) / .42); ta = q * q * 1.50 - .10 * math.sin(math.pi * KG.cl((t - 1.77) / .22)); hori(1, X_[0], "kami", RX_(-ta), "smile" if t < 1.25 else "wow", (FURU(1, a), L0) if t < 1.3 else (FURU(1, 0), FURU(-1, 0)))
    hori(0, X_[1], "furu", R_(.50 * math.sin(t * 2.3)) @ RY_(.05 * math.sin(t * 4.6)), "joy", (FURU(1, a + 1), FURU(-1, a)))
    w = KG.cl((t - .1) / 4.0); hori(2, X_[2], "ima", R_(math.tau * 4 * (w * (2 - w)) ), "wow" if t < 3.9 else "joy", (FURU(1, a + 2), FURU(-1, a + 1)))
    v = nm_(KG.cl((t - 2.55) / .45)); hori(3, X_[3], "ima", RY_(math.pi * (1 - v)), "worry" if v < .9 else "joy", (R0, L0) if v < .9 else (FURU(1, a), FURU(-1, a + 2)), hop=.16 * math.sin(math.pi * v) + (.05 * abs(math.sin((t - 3.0) * 6)) if t > 3.0 else 0))
    cam_((.0, -5.9, 2.25), (0, -.70, 1.10), 74, 9)
FU.update(nokoru=s_nokoru, deji=s_deji, ap_end=s_end)

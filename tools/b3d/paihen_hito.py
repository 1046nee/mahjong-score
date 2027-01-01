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
def s_end(u): owari4(u)
FU.update(nokoru=s_nokoru, deji=s_deji, ap_end=s_end)

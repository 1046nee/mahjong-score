# -*- coding: utf-8 -*-
"""「麻雀牌の、変遷150年」の、人の出る場面（hitoire.py --video paihen が読む）。物の場面は paihen3d.py。部屋・人・スマホは「スコア計算の変遷」（kiroku_hito.py）と同じ"""
exec(compile(open(os.path.join(_D, "kiroku_hito.py"), encoding="utf-8").read(), "kiroku_hito.py", "exec")); FU.clear()
_K = yomu("paihen3d"); _K.SH.update({}); SW.SH = _K.SH; SHUU = tuple(_K.SH); SW = _K; EXPO = {}
T_K = dict(nokoru=3.39, deji=4.13, ap_end=5.06)
def s_nokoru(u):
    """アガった手牌のとなりで、4人が紙のスコア表をのぞきこんで困っている"""
    t = u * T_K["nokoru"]; heya("yama"); hyo(P0, (0, 0, math.pi), .70); g = es(t, 1.5, 1.85); q = es(t, 2.1, 2.35); f = "worry"
    kotatsu({0: f, 1: f, 2: "wow" if t < 1.5 else f, 3: f}, {2: {1: V3((-.05, .41, TOPM + .045 + .16 * g)), -1: V3((.13, .46, TOPM + .035))}}, {1: .16 + .05 * math.sin(t * 2), 3: -.16 + .05 * math.sin(t * 2 + 1)}, {0: .10, 1: .14, 2: .20 - .25 * g, 3: .14}); motsu(2, enpitsu, "R", (0, .035, .02), 1.0, (-.5, .3, 0))
    if q > .01: o = mj("合計は？", (0, -.02, TOPM + .265 + .010 * math.sin(t * 5)), .080, "#FFFFFF", 1.2, (math.pi / 2 - .5, 0, 0)); o.scale = (q * (1 + .3 * math.sin(math.pi * q)),) * 3
    miru((0, .16, TOPM + .20), 1.50 - .08 * u, 38, 8 - 10 * u)
FU.update(nokoru=s_nokoru, deji=s_deji, ap_end=s_end)

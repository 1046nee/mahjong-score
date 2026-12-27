# -*- coding: utf-8 -*-
"""「世界の麻雀を、1周」の人（hitoire.py が読む）。場面は sekai3d.py。人が出るのは hk2（捨て牌を、ぽいっ）・jp（曲がった1枚を、4人が同時に直そうとする）・ochi（7人が1つの卓に）・ap_end。ほかは道具と牌だけ"""
SW = yomu("sekai3d", [("Q = (0, 9); D = 1.36", "Q = (2, 9); D = 1.36"), ("isu_take((0, 2.45 + 1.0 * se_, -1.35), .55 * se_, 1.25); isu_take((2.55, .1, -1.35), -math.pi / 2, 1.2); isu_take((-2.55, -.1, -1.35), math.pi / 2, 1.2)", "0")]); EXPO = {}; NOW = [""]; HITOBA = ("hk2", "jp", "ochi", "sc"); _te2 = KG.te2
def te2(p, *a, **k):
    if NOW[0] not in HITOBA: return _te2(p, *a, **k)
    TE_L.append((len(TE_L), 1, V3(p), None)); return add(bpy.data.objects.new("te_nashi", None))
SW.te2 = te2
for _n, _f in list(SW.SH.items()): SW.SH[_n] = (lambda n, f: lambda u: (NOW.__setitem__(0, n), f(u))[1])(_n, _f)
KKS.update(sc=.250, hk2=.170, jp=TKK, ochi=.250)
def hk2(u):
    """4人が、まん中へ牌を投げる。手前の人は、うしろ姿"""
    H = [sekai(p) for _, _, p, _ in TE_L]; t = u * SW.SEC["hk2"]
    for j, (s, kao) in enumerate(((0, "n"), (2, "smile"), (1, "n"), (3, "smile"))):
        q = V3(Rz(s).inverted() @ H[j]); f = KG.cl((q.y + .50) / .30); suwaraseru(s, s, kao, {1: Rz(s) @ V3((.14, max(-.50, min(-.36, q.y)), TOPM + .06 + .16 * f))}, .05 + .10 * f, .02 if s else -.06, nod=.05 + .07 * f)
    miru((0, -.06 - .03 * u, TOPM), 1.86 - .06 * u, 58, 10 - 14 * u, -.055); X.light((0, -2.6, 2.6), (0, 0, .9), 60, "#FFE2C0", 1.6)
def ochi(u):
    """7人が、1つの丸い卓に。それぞれの道具を出すけれど、だれも始められない"""
    t = u * SW.SEC["ochi"]; H = [sekai(p) for _, _, p, _ in TE_L]; F = ("n", "smile", "n", "smile", "n", "smile", "n"); G = ("worry", "wow", "worry", "smile", "worry", "wow", "worry")
    for i in range(7):
        s = (-48 + 46 * i + 90) / 90; q = V3(Rz(s).inverted() @ H[i]); g = KG.smooth((t - 1.5) / .3); suwaraseru(i, s, (F if t < 1.62 else G)[i], {1: Rz(s) @ V3((.06, max(-.52, min(-.40, q.y)), TOPM + .05))}, .10, -.02, turn=.35 * math.sin(t * 2.6 + i * 2.1) * g, nod=.10 - .06 * g)
    miru((0, .10, TOPM + .10), 2.06 - .08 * u, 46, 6 - 9 * u, .01)
def jp(u):
    """向かいの人の河に、曲がった牌が1枚。4人が同時に身を乗り出して、向かいの人が直す"""
    t = u * SW.SEC["jp"]; g = KG.smooth((t - .90) / .32) * (1 - KG.smooth((t - 1.62) / .35)); d = KG.smooth((t - 1.55) / .2)
    for s in range(4): suwaraseru(s, s, "wow" if .95 < t < 1.6 else ("n", "smile", "smile", "smile")[s], {1: Rz(s) @ V3((.13 - .08 * g, -.50 + (.20 if s == 2 else .11) * g, TOPM + .04 + .05 * g))}, .05 + .12 * g, (0 if s else -.10) + .04 * g, nod=.05 + .05 * g)
    miru((0, .02, TOPM), 2.0 - .06 * u, 60, 0, -.055); X.light((0, -2.6, 2.6), (0, 0, .9), 45, "#FFFFFF", 1.6)
def sc_(u):
    """四川: 向かいの1人がアガって、席を離れる。残りの3人は、捨てつづける"""
    t = u * SW.SEC["sc"]; H = [sekai(p) for _, _, p, _ in TE_L]; g = KG.smooth((t - 1.35) / .25); se = KG.smooth((t - 1.90) / .55)
    for j, s in enumerate((0, 1, 3)): q = V3(Rz(s).inverted() @ H[j]); suwaraseru(s, s, "n" if t < 1.5 else "worry" if s == 1 else "smile", {1: Rz(s) @ V3((.13, max(-.50, min(-.34, q.y)), TOPM + .06))}, .06, -.08 if s == 0 else 0, nod=.06)
    suwaraseru(2, 2, "n" if t < 1.4 else "wow" if t < 1.7 else "smile", {sd: V3((-.16 * sd, .42 + .34 * se - .02 * g, TOPM + .06 + .26 * g * (1 - .4 * se))) for sd in (1, -1)}, .06 - .04 * g, 0, C=(0, .34 * se, 0))
    a = KG.smooth((t - .9) / .6); miru((0, lerp(.02, .10, a), TOPM + .04), lerp(1.80, 2.06, a), lerp(44, 54, a), lerp(-6, 5, u), -.03); X.light((0, -2.6, 2.6), (0, 0, .9), 60, "#FFF0D0", 1.6)
lerp = KG.lerp if hasattr(KG, "lerp") else lambda a, b, k: a + (b - a) * k
CAM.update(sc=sc_, jp=jp, hk2=hk2, ochi=ochi)
def owari(u):
    """締め: 牌尺・茶わん・香港の牌を手に。卓の上に、大きさのちがう白"""
    a = u * 24
    def oku(C, T_): [oku_(lambda c=c, k=k: X.tile(SW.back("z5", c), (0, 0, X.TT * k / 2), (0, 0, .15 * (j - 1.5)), k), C + V3((-.21 + .14 * j, -.30, T_)), SM * 1.25) for j, (c, k) in enumerate(((SW.SE["cn"], 1.3), (None, 1.0), (SW.SE["hk"], 1.42), (SW.SE["us"], 1.15)))]
    owari4(u, oku, {0: (MOTU(1, a), L0), 1: (MOTU(1, a + 1), L0), 2: (MOTU(1, a + 2), FURU(-1, a)), 3: (MOTU(1, a + 3), L0)}); motsu(0, lambda: SW.mono((0, 0, 0), 0, 1), "R", (0, .03, .03), .062, (0, 0, .25)); motsu(1, lambda: SW.chawan((0, 0, 0), 1, 0, 0, False), "R", (0, .02, .02), .16); motsu(2, tate(SW.back("z7", SW.SE["hk"])), "R", (0, .045, .055), SM * 3.4); motsu(3, lambda: X.face("z6", (0, 0, 0), (0, 1, 0), (0, 0, 1)), "R", (0, .045, .050), SM * 2.4)
FU["ap_end"] = owari

# -*- coding: utf-8 -*-
"""「麻雀が日本に来るまで」の、今の全自動卓の場面（shinkah3d.py --video tabi が読む）: ima 鳥が手牌の一索にもどってツモ・harau 1,000点棒を3本もらう・top 卓の点数が 38,000 に・deji 鳥がスマホを運んでくる
卓・点棒・人は hai_hito.py の物を、点数と手牌だけ変えて使う（2027-01-02 ユーザーの指定「点棒をもらい、全自動卓に表示された点数をまじゃすこに」）
手牌は、動画の始めと同じ 二三四萬・四五六筒・一二三索・七八九索・中中。親で、ツモ・ドラ1（七索）＝2翻30符＝1,000オール"""
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hai_hito.py"), encoding="utf-8").read()
for _a, _b in (('KOKUSHI = ("m1", "m9", "p1", "p9", "s1", "s9", "z1", "z2", "z3", "z4", "z5", "z6", "z6")', 'KOKUSHI = ("m2", "m3", "m4", "p4", "p5", "p6", "s2", "s3", "s7", "s8", "s9", "z7", "z7")'), ('MIGI_H = "z7"', 'MIGI_H = "s1"'),
    ("PTS0, PTS1 = (18600, 31400, 27800, 22200), (50600, 15400, 19800, 14200)", "PTS0, PTS1 = (35000, 27000, 21000, 17000), (38000, 26000, 20000, 16000)"), ("MORAU = ((1, (10000, 5000, 1000)), (2, (5000, 1000, 1000, 1000)), (3, (5000, 1000, 1000, 1000)))", "MORAU = ((1, (1000,)), (2, (1000,)), (3, (1000,)))"),
    ("== 32000 and", "== 3000 and"), ('Y.remove("s6");', 'Y = [c for c in Y if c not in ("s1", "s4")]; [Y.remove(c) for c in ("s6",) + KOKUSHI if c in Y];')): assert _s.count(_a) == 1, _a; _s = _s.replace(_a, _b)
exec(compile(_s, "hai_hito.py", "exec"))
_t = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tori_tobu.py"); from mathutils import Vector; exec(compile(open(_t, encoding="utf-8").read(), _t, "exec"))
SEC = dict(ima=3.1, harau=2.0, top=1.9, deji=3.9); SAY = {}; _f = arg("--tl", "") or os.environ.get("TABI_TL", "")
if _f: [(SEC.__setitem__(s["key"], s["t"][1] - s["t"][0]), SAY.__setitem__(s["key"], [x[0] - s["t"][0] for x in s["say"]])) for s in json.load(open(_f, encoding="utf-8"))]
S_ = lambda k, j: SAY[k][j] if k in SAY else 0.0
HAD, TOD = SEC["harau"], SEC["top"]; HAT.update({1: .12, 2: .30, 3: .48}); DB = .58      # 鳥の、カメラからのはなれ（m）
IM = S_("ima", 2) - .10      # 鳥が、手牌の右はしで、牌の一索になる秒
IMC = ((.035, -.88, 1.20), (.035, -.25, .815), 58)
def sage_(k, u): g = SAGE_H[k]; cam.data.shift_y = g(u) if callable(g) else g      # 鳥の場所は、絵を下げたあとの画面で決める
def s_t_ima(u):
    """今の卓の、自分の手牌（右はしが1枚ぶん、あいている）。鳥が、奥から飛んできて、そのすき間で一索にもどる → 金の輪 → 手牌が、左から順に開く"""
    t = u * SEC["ima"]; mise("00", 8.2); e = ba(); hako(e, BOX0); k = lambda i: (lambda q: 1.0 if q >= 1 else q * q)(sg(t, IM + .42 + .026 * i, IM + .64 + .026 * i)); x = 6.5 * w_ + .010
    te_narabu(k, (.030 * math.exp(-7 * (t - IM)) * abs(math.cos(13 * (t - IM))), k(13)) if t >= IM else None); m = 0.0      # ほかの3人は、手を上げない（自分がアガったと分かるように）
    aite(lambda i: "n" if t < IM + .5 else "worry", {i: tuple(te_(s_ * .14, -.40, .03).lerp(V3((s_ * .25, -.70, 1.30)), m) for s_ in (1, -1)) for i in (1, 2, 3)}, t=t); cam2(IMC, AGC[1], nami_(sg(t, IM + .25, SEC["ima"] - .1)), 8); sage_("ima", u)
    if t < IM:
        from bpy_extras.object_utils import world_to_camera_view as wc; bpy.context.view_layer.update(); p = seki(0, x, -.334, TLm * .5); q = wc(sc, cam, p); d = q.z; d1 = lerp_(DB, d, nami_(sg(t, IM - .45, IM))); W1 = gamen(.5, .5, d)[1]
        tobu(t, d1, (0, -.14, .20, 60, TH), (IM * .42, .34, .26, 40, TH), (IM * .72, .70, .36, 20, .20), (IM, q.x, 1 - q.y, 0, TWm * SM / SM * 1.05 / W1), tobi=1 - nami_(sg(t, IM - .26, IM)), li=.9)
    else:
        r = sg(t, IM, IM + .8)
        if r < 1: KG.fuchi(seki(0, x, -.335, TLm * .5), .012 + .16 * nami_(r) ** .8, X.mat("kin", "#FFC24A", .4, 6), .0035 * (1 - r) + .0002, 64, (math.pi / 2, 0, 0)).name = "kinwa"
def s_t_harau(u):
    """ほかの3人が、1,000点棒を1本ずつ出す。鳥が、上を飛びながら見ている"""
    s_h_harau(u); sage_("harau", u); t = u * HAD; tobu(t, DB, (0, .96, .12, -50, TH), (.5, .80, .255, -35, TH), (9, .78, .27, -25, TH), tilt=.25, li=.9)
def s_t_top(u):
    """点棒が箱に入って、35,000 → 38,000"""
    s_h_top(u); sage_("top", u); t = u * TOD; tobu(t, DB, (0, .78, .25, -25, TH), (.5, .74, .25, -15, TH), (9, .72, .25, -15, TH), tilt=.2, amp=1.0, li=.9)
SMQ = ((.06, 1.22, .03), (.52, .56, .128), (.78, .50, .130), (.90, .50, .130)); OTO = .90      # 鳥が、スマホを運んでくる道（秒, x, y）。clip_tabi.py のスマホも、同じ道を通る
def s_t_deji(u):
    """カメラが少し下を向いて、点数の表示が画面の上へ → 鳥が、スマホをつかんで下りてくる（スマホと画面は clip_tabi.py）→ 画面の横へよけて、見ている"""
    t = u * SEC["deji"]; s_h_nyu(min(1, t / 3.94)); sage_("deji", u)
    K = [(a, x, y, -50 if i == 0 else -25, TH) for i, (a, x, y) in enumerate(SMQ)] + [(1.42, .235, .335, 20, .21), (9, .245, .34, 35, .21)]; kuwae(t, DB, michi2(t, *K)[:2], *K, li=.9)      # くちばしの先が、スマホの上のふち。OTO 秒に、はなす
BA.clear(); BA.update(ima=s_t_ima, harau=s_t_harau, top=s_t_top, deji=s_t_deji)
SAGE_H = dict(ima=lambda u: lerp_(.07, .10, nami_(sg(u * SEC["ima"], IM + .25, SEC["ima"] - .1))), harau=lambda u: lerp_(.10, .02, nami_(sg(u, .02, .36))), top=lambda u: lerp_(.02, 0, nami_(sg(u, 0, .5))), deji=lambda u: lerp_(0, -.415, nami_(sg(u * SEC["deji"], 0, .55))))

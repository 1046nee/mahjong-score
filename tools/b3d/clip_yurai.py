# -*- coding: utf-8 -*-
"""「牌の絵の、正体」の、この動画だけの所（daihon_clip.py が読む）。絵は yurai3d.py（締めは、ほかの動画と共通）。人の顔が無い場面なので、ふきだしは場所を決めて出す"""
FUDA = {"pin": ("筒子 ＝ 銅のコイン", 1.22), "so": ("索子 ＝ 100枚の束", 2.28), "take": ("竹では、ない", .92), "man": ("萬子 ＝ 1万枚", 2.56), "eiyu": ("昔の、紙の札", .10), "seifu": ("伝説の虫　青蚨", .10), "nazo": ("わけは、今もなぞ", 1.38), "naka": ("中 ＝ まん中", 2.45), "hatsu": ("發財 ＝ 豊かになる", .10), "ryu": ("龍の牌と、鳳の牌", .10), "haku": ("白 ＝ 代わりの牌", 2.12), "shuyaku": ("今は、主役", .89)}      # 上に出す札と、出す秒（声に合わせる）
borrow("hen_kit.py", {"hyou_pai", "sageru"}); PAI7 = ("p1", "s5", "m1", "s1", "z7", "z6", "z5"); KP = {0: ("pin", 1.24), 1: ("so", 2.30), 2: ("man", 2.60), 3: ("ichi", 1.75), 4: ("naka", 2.45), 5: ("hatsu", 1.70), 6: ("haku", 2.30)}      # 7つの正体（分かると、表になる）
def OVER(im, k, u, d, A, s):
    sageru(im, dict(man=90, naka=80, seifu=80, bai=40, hatsu=40).get(k, 0))
    if k == "op" and u < 2.45: title(im, "牌の絵の、正体", u + .4, WHITE, 96, 352, INK)      # 動画の題は、1コマ目から
    if k not in ("op", "ap_end") or k == "op" and u >= 2.45: hyou_pai(im, k, u, PAI7, KP, t0=2.50)
    if k in FUDA: title(im, FUDA[k][0], u - FUDA[k][1], GR, 72, 510); 
    if k == "seifu": bubble(im, (.74, .50), "え、もどってきた", u - 2.75, 60, -150)      # 銭が出おわった、箱の上（手にのる銭をかくさない）
    if k == "ima": bubble(im, (.80, .60), "ツモ！", u - 2.10, 74, -60)
    return False
def CUES():
    c = [FO.cue(at_("op") + .60, "牌", -2), FO.cue(at_("op") + 1.45, "キラ", -3)] + [FO.cue(at_("op") + 2.6 + .13 * i, "牌", -3) for i in range(7)] + [FO.cue(at_(s) + d, "めくる", 0) for s, d in KP.values()] + [FO.cue(at_("pin") + .15 + .16 * i, "棒", -7) for i in range(4)] + [FO.cue(at_("pin") + 2.49, "ピッ", -4), FO.cue(at_("so") + .75, "シュー", -5)] + [FO.cue(at_("so") + 1.0 + .22 * i, "棒", -8 + i * .5) for i in range(6)]
    c += [FO.cue(at_("take") + .92, "シュー", -3), FO.cue(at_("man") + .70, "置く", -3), FO.cue(at_("man") + 1.55, "倒牌", 1), FO.cue(at_("man") + 2.56, "ドン", -2)] + [FO.cue(at_("bai") + x, "置く", g) for x, g in ((.10, -5), (.65, -3), (1.25, 0))] + [FO.cue(at_("eiyu") + .15, "めくる", 0)] + [FO.cue(at_("eiyu") + x, "ドン", -6) for x in (1.75, 2.18)]
    c += [FO.cue(at_("ichi") + 1.20, "キラ", -4), FO.cue(at_("seifu") + 1.10, "ブーン", -6), FO.cue(at_("seifu") + 2.75, "棒", -6), FO.cue(at_("nazo") + .15, "めくる", -3), FO.cue(at_("nazo") + 1.38, "ポン", -2)] + [FO.cue(at_("naka") + 1.60 + .17 * i, "牌", -5) for i in range(4)] + [FO.cue(at_("naka") + 2.45, "ドン", -3)]
    c += [FO.cue(at_("hatsu") + .52, "シュー", -4), FO.cue(at_("hatsu") + 1.65, "キラ", -4), FO.cue(at_("ryu") + .15, "シュー", -4), FO.cue(at_("ryu") + 1.0, "シュー", -4), FO.cue(at_("ryu") + 3.80, "ドン", -4), FO.cue(at_("haku") + 2.40, "牌", 3), FO.cue(at_("shuyaku") + .95, "拍手", -4), FO.cue(at_("ima") + 1.95, "牌", 5)]
    return c
ACTION = ("op", "pin", "so", "take", "man", "bai", "eiyu", "ichi", "seifu", "nazo", "naka", "hatsu", "ryu", "haku", "shuyaku", "ima")
KOE = {k_: (.12,) * len(K[k_]["say"]) for k_ in ("op", "man", "ryu", "ima")}; KOE["haku"] = (0,) + (.12,) * (len(K["haku"]["say"]) - 1)      # 声を少し後ろへ（動きを見せる場面のあとの、声のない間を 0.70秒までにする）

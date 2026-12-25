# -*- coding: utf-8 -*-
"""「牌の絵の、正体」の、この動画だけの所（daihon_clip.py が読む）。絵は yurai3d.py（締めは、ほかの動画と共通）。人の顔が無い場面なので、ふきだしは場所を決めて出す"""
FUDA = {"pin": ("筒子 ＝ 銅のコイン", 1.22), "so": ("索子 ＝ 100枚の束", 2.28), "take": ("竹では、ない", .92), "man": ("萬子 ＝ 1万枚", 2.56), "eiyu": ("昔の、紙の札", .10), "ichi": ("一索は、なぜ鳥？", .10), "seifu": ("伝説の虫　青蚨", .10), "nazo": ("わけは、今もなぞ", 1.38), "naka": ("中 ＝ まん中", 2.45), "hatsu": ("發財 ＝ 豊かになる", .10), "ryu": ("龍の牌と、鳳の牌", .10), "haku": ("白 ＝ 代わりの牌", 2.12), "shuyaku": ("今は、主役", .89)}      # 上に出す札と、出す秒（声に合わせる）
CHUI = {"pin": "※サイコロの目、という説もあります", "so": "※1,000枚で1本という数え方も", "eiyu": "※麻雀の前身とされる、紙の札", "seifu": "※19世紀の牌の例", "naka": "※由来には、いろいろな説があります", "ryu": "※19世紀の終わりごろの牌", "haku": "※予備の牌から生まれた、と言われます"}      # 言い切らないための、小さな注意（台本の note）
def OVER(im, k, u, d, A, s):
    if k == "op": title(im, "牌の絵の、正体", u + .4, WHITE, 96, 352, INK)      # 動画の題は、1コマ目から
    if k in FUDA: title(im, FUDA[k][0], u - FUDA[k][1], GR, 80, 352)
    if k in CHUI and u > .10: q = ease((u - .10) / .25); plate(im, W / 2, 1302, tw(CHUI[k], 36) + 48, 60, INK, int(200 * q)); ctext(im, W / 2, 1301, CHUI[k], 36, (255, 255, 255, int(255 * q)))
    if k == "seifu": bubble(im, (.70, .575), "え、もどってきた", u - 2.55, 60, -150)      # 銭が出おわった、箱の上（手にのる銭をかくさない）
    if k == "ima": bubble(im, (.50, .315), "ツモ！", u - 2.10, 74, -150)
    return False
def CUES():
    c = [FO.cue(at_("op") + .60, "牌", -2), FO.cue(at_("op") + 1.45, "キラ", -3)] + [FO.cue(at_("pin") + .15 + .16 * i, "棒", -7) for i in range(4)] + [FO.cue(at_("pin") + 2.49, "ピッ", -4), FO.cue(at_("so") + .75, "シュー", -5)] + [FO.cue(at_("so") + 1.0 + .22 * i, "棒", -8 + i * .5) for i in range(6)]
    c += [FO.cue(at_("take") + .92, "シュー", -3), FO.cue(at_("man") + .70, "置く", -3), FO.cue(at_("man") + 1.55, "倒牌", 1), FO.cue(at_("man") + 2.56, "ドン", -2)] + [FO.cue(at_("bai") + x, "置く", g) for x, g in ((.10, -5), (.65, -3), (1.25, 0))] + [FO.cue(at_("eiyu") + .15, "めくる", 0)] + [FO.cue(at_("eiyu") + x, "ドン", -6) for x in (1.75, 2.18)]
    c += [FO.cue(at_("ichi") + 1.20, "キラ", -4), FO.cue(at_("seifu") + 1.10, "ブーン", -6), FO.cue(at_("seifu") + 2.75, "棒", -6), FO.cue(at_("nazo") + .15, "めくる", -3), FO.cue(at_("nazo") + 1.38, "ポン", -2)] + [FO.cue(at_("naka") + 1.60 + .17 * i, "牌", -5) for i in range(4)] + [FO.cue(at_("naka") + 2.45, "ドン", -3)]
    c += [FO.cue(at_("hatsu") + .52, "シュー", -4), FO.cue(at_("hatsu") + 1.65, "キラ", -4), FO.cue(at_("ryu") + .15, "シュー", -4), FO.cue(at_("ryu") + 1.0, "シュー", -4), FO.cue(at_("ryu") + 3.80, "ドン", -4), FO.cue(at_("haku") + 2.40, "牌", 3), FO.cue(at_("shuyaku") + .95, "拍手", -4), FO.cue(at_("ima") + 1.95, "牌", 5)]
    return c
ACTION = ("op", "so", "man", "naka", "ryu", "haku", "ima")

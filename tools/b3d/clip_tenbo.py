# -*- coding: utf-8 -*-
"""「点棒は、なぜ読める？」の、この動画だけの所（daihon_clip.py が読む）。絵は tenbo3d.py（締めは hitob3d.py の tenbo.owari）"""
FUDA = {"take": ("100年ほど前の、上海", .10), "omosa": ("読み方1　重さ", 1.23), "denki": ("読み方2　電気", .10), "ic": ("読み方3　ICチップ", .10)}
def OVER(im, k, u, d, A, s):
    if k == "op": title(im, "点棒は、なぜ読める？", u + .4, WHITE, 84, 352, INK)
    if k in FUDA: title(im, FUDA[k][0], u - FUDA[k][1], GR, 80, 352)
    if k == "henji": bubble(im, (.47, .375), "はい、0417番！", u - .20, 66, -150, till=d / 2.99 - .12)      # いちばん上の棒が返事をしている間だけ
    return False
def CUES():
    c = [FO.cue(at_("op", x), "棒", g) for x, g in ((.10, 0), (.17, -3), (.26, -2), (.38, -5))] + [FO.cue(at_("op") + 1.52, "ピッ"), FO.cue(at_("naka") + .90, "ブーン", -2), FO.cue(at_("take") + .55, "棒", -2)]
    c += [FO.cue(at_("iro", (4.2 - i) / 5.2 if i else .80), "ピッ", -5) for i in range(5)] + [FO.cue(at_("omosa") + .25, "置く"), FO.cue(at_("omosa") + 1.23, "ピッ", -2)] + [FO.cue(at_("omosa_ng", x), "ブッ", -3) for x in (.17, .50, .84)]
    c += [FO.cue(at_("denki") + .10, "ビリ"), FO.cue(at_("denki") + 2.57, "ピッ"), FO.cue(at_("denki_ng") + 1.16, "ブッ"), FO.cue(at_("ic") + 1.73, "ピッ", -4), FO.cue(at_("yudo") + 1.07, "ブーン", 2), FO.cue(at_("yudo", .62), "キラ")] + [FO.cue(at_("ban", .14 + .055 * i), "タップ", -4) for i in range(1, 5)] + [FO.cue(at_("ban", .58 + .07 * i), "棒", -4) for i in range(3)] + [FO.cue(at_("hyou", x), "タップ", 1) for x in (.10, .28, .46)] + [FO.cue(at_("hyou", .78), "ピッ", 2), FO.cue(at_("card", .46), "ピッ", 4)]
    c += [FO.cue(at_("henji", i / 2.99) + .06, "ピッ", 2) for i in range(3)] + [FO.cue(at_("dakara", x), "棒", g) for x, g in ((.10, 1), (.18, 0), (.28, -2), (.40, -4))] + [FO.cue(at_("owari") + .85, "キラ", -3)]
    return c
ACTION = ("op", "naka", "iro", "omosa", "denki", "ban", "yudo", "henji", "hyou", "card", "dakara")

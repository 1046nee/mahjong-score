# -*- coding: utf-8 -*-
"""「全自動卓の、50年」の、この動画だけの所（daihon_clip.py が読む）。絵は shinka3d.py と、人の出る場面 hitob3d.py（shinka.*）"""
BUB = {("te_ng", 0): (.34, -128, 70), ("ten", 0): (.12, -165, 64, .43)}
FUDA = {"te": ("昔　手で積む", .10), "han": ("1970年代はじめ", .10), "zen": ("1976年ごろ", .10), "ten": ("1994年", .10), "hai": ("2000年代", .10), "jou": ("2020年", .10)}
SHOW = {"te_ng": "不便　長い・仕込める", "han_ng": "不便　積むのは、手", "ana_ng": "不便　前の並びが残る", "hai_ng": "不便　始まるまで長い", "jou_ng": "不便　上下がばらばら", "nokoru": "残った不便"}      # 不便は、同じ赤だいだいの札で、くり返す
def OVER(im, k, u, d, A, s):
    if k == "op": title(im, "全自動卓の、50年", u + .4, WHITE, 88, 352, INK)
    if k in FUDA: title(im, FUDA[k][0], u - FUDA[k][1], GR, 84, 352)
    if k in SHOW: title(im, SHOW[k], u - .05, OR, 72, 352)
    if k == "ten_gi": n = 0 if u < .92 else 1 if u < 1.61 else 2; title(im, ("重さ", "電気", "2002年　ICチップ")[n], u - (.10, .92, 1.61)[n], GR, 84, 352)
    return False
def CUES():
    c = [FO.cue(at_("op") + 1.04, "ブーン", -2)] + [FO.cue(at_("te", x), "倒牌", -3) for x in (.02, .48)] + [FO.cue(at_("te_ng") + 1.58, "牌", 2), FO.cue(at_("han") + 1.73, "倒牌", 2), FO.cue(at_("han_gi") + .10, "ブーン", 2)] + [FO.cue(at_("han_gi", x), "牌", -6) for x in (.42, .52, .60, .70, .80)]
    c += [FO.cue(at_("zen") + 1.59, "ドン", -4), FO.cue(at_("zen") + 1.80, "拍手", -5), FO.cue(at_("zen_gi") + .05, "倒牌", -3)] + [FO.cue(at_("zen_gi", x), "牌", -4) for x in (.30, .40, .50, .60, .70, .80)] + [FO.cue(at_("ana_ng", x), "置く", -5) for x in (.15, .35, .55, .75)] + [FO.cue(at_("ana") + 1.41, "ポン", 1)]
    c += [FO.cue(at_("dice", x), "牌", g) for x, g in ((.15, -2), (.28, -5), (.42, -8))] + [FO.cue(at_("ten") + 1.38, "ピッ", 1), FO.cue(at_("ten_gi") + .10, "置く"), FO.cue(at_("ten_gi") + .92, "ビリ"), FO.cue(at_("ten_gi") + 1.61, "ピッ", 1)] + [FO.cue(at_("hai", .06 + .028 * i), "牌", -9 + .4 * i) for i in range(13)]
    c += [FO.cue(at_("jou_ng", x), "牌", -3) for x in (.2, .6)] + [FO.cue(at_("jou") + 2.22, "ピッ"), FO.cue(at_("matome") + 1.56, "ドン", -3), FO.cue(at_("nokoru") + .20, "鉛筆", -7)]
    return c
ACTION = ("op", "te", "han", "han_gi", "zen", "zen_gi", "ana", "dice", "ten_gi", "hai", "jou", "matome")

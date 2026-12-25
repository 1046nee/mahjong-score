# -*- coding: utf-8 -*-
"""「ポンは、鉄砲の音？」の、この動画だけの所（daihon_clip.py が読む）。絵は densetsu3d.py。人のいない場面なので、ふきだしは場所を決めて出す"""
FUDA = {"pin": ("読み方1　筒子", .10), "so": ("読み方2　索子", .10), "man": ("読み方3　萬子", .10), "kaze": ("読み方4　風牌", .10), "chun": ("読み方5　中と白", .10), "hatsu": ("読み方6　發", .10), "ho": ("読み方7　和（ホー）", .10)}      # 上に出す札と、出す秒
def OVER(im, k, u, d, A, s):
    if k == "op": title(im, "ポンは、鉄砲の音？", u + .4, WHITE, 84, 352, INK)      # 動画の題は、1コマ目から
    if k in FUDA: title(im, FUDA[k][0], u - FUDA[k][1], GR, 80, 352)
    if k == "chun": bubble(im, (.58, .62), "今の、なし", u - 1.62, 66, -150)      # はずした番人（右の人形）
    if k == "pon": bubble(im, (.50, .29), "ポン！", u - 1.03, 74, -150)      # 3枚がそろった瞬間（花火の上・幕の所）
    if k == "demo": bubble(im, (.47, .63), "…ポン", u - 1.35, 66, -150, till=1.95)      # 倒した2枚の上。影絵が出たら消す
    return False
def CUES():
    c = [FO.cue(.05, "布", 2), FO.cue(at_("op") + 1.42, "置く", 2), FO.cue(at_("op") + 1.60, "キラ", -4), FO.cue(at_("kura") + .10, "めくる", 3), FO.cue(at_("kura") + .60, "紙", -2)] + [FO.cue(at_("kura") + 2.10 + .11 * i, "ポン", -5) for i in range(4)]
    c += [FO.cue(at_("pin") + .50, "棒", -2), FO.cue(at_("pin") + 1.16, "ドン", -4), FO.cue(at_("so") + .40, "棒", -3), FO.cue(at_("so") + 1.78, "置く", 2)] + [FO.cue(at_("man") + .46 + .20 * i, "牌", 2 - i) for i in range(4)] + [FO.cue(at_("man") + 1.10, "キラ", -2)]
    c += [FO.cue(at_("kaze") + .10, "布", -2), FO.cue(at_("kaze") + 1.05, "布", 3), FO.cue(at_("chun") + .17, "ポン", 0), FO.cue(at_("chun") + .55, "牌", 3), FO.cue(at_("chun") + .73, "ポン", -2), FO.cue(at_("chun") + 1.60, "めくる", 0)]
    c += [FO.cue(at_("hatsu") + .98, "置く", 3), FO.cue(at_("hatsu") + 1.22, "キラ", 0), FO.cue(at_("ho") + .30, "倒牌", -2), FO.cue(at_("ho") + 1.05, "布", 0), FO.cue(at_("pon") + 1.03, "牌", 6), FO.cue(at_("pon") + 1.05, "ドン", 2)] + [FO.cue(at_("pon") + x, "ドン", g) for x, g in ((1.33, -7), (1.55, -7), (1.85, -5))]
    c += [FO.cue(at_("na") + .38, "置く", 2), FO.cue(at_("na") + .54, "置く", 2), FO.cue(at_("na") + 1.27, "ポン", 0), FO.cue(at_("na") + 1.86, "置く", 0)] + [FO.cue(at_("uso") + x, "置く", 4) for x in (.68, 1.08, 1.34, 1.74)] + [FO.cue(at_("demo") + 1.40, "牌", 3), FO.cue(at_("demo") + 2.05, "キラ", -4)]
    return c
ACTION = ("op", "pin", "so", "kaze", "chun", "pon", "uso", "demo")

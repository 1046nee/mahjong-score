# -*- coding: utf-8 -*-
"""「麻雀が日本に来るまで」の、この動画だけの所（daihon_clip.py が読む）。絵は tabi3d.py"""
FUDA = {"fuda": ("400年ほど前", 1.47), "umi": ("1909年ごろ", 1.30), "yuki": ("雪の、樺太", 1.45), "america": ("1920年代", 1.32), }      # 上に出す札と、出す秒（字幕に同じ言葉が出ている間は、出さない）
def OVER(im, k, u, d, A, s):
    if k == "op": title(im, "麻雀が日本に来るまで", u + .4, WHITE, 78, 352, INK)      # 動画の題は、1コマ目から
    if k in FUDA: title(im, FUDA[k][0], u - FUDA[k][1], GR, 66 if k == "hone" else 80, 352)
    if k == "cafe": bubble(im, (.50, .28), "ポンって、何だ？", u - 2.70, 64, -150)      # 冊子をのぞく主役の上
    if k == "ima": bubble(im, (.47, .36), "ツモ！", u - 2.02, 84, -150)
    return False
def CUES():
    c = [FO.cue(at_("op") + .12, "牌"), FO.cue(at_("op", .47), "紙", -4)] + [FO.cue(at_("fuda") + .40, "めくる")] + [FO.cue(at_("fuda", x), "紙", -8) for x in (.62, .80)]
    c += [FO.cue(at_("zeni", .42), "牌", -4), FO.cue(at_("zeni", .78), "棒", -4), FO.cue(at_("hone", .385), "牌", 5), FO.cue(at_("hone", .82), "牌", -2)]
    c += [FO.cue(at_("umi", .48), "置く"), FO.cue(at_("umi", .62), "牌", -4), FO.cue(at_("yuki", .13), "置く", 1), FO.cue(at_("yuki", .40), "ポン", 1)]
    c += [FO.cue(at_("america", .20), "ブーン", -3), FO.cue(at_("america", .46), "倒牌", -3), FO.cue(at_("cafe", .22), "牌", -2), FO.cue(at_("cafe", .45), "置く", 2)] + [FO.cue(at_("cafe", .60 + .075 * i), "めくる", -3) for i in range(1, 6, 2)]
    c += [FO.cue(at_("machi", .30), "牌", 2), FO.cue(at_("machi", .42), "倒牌", 1), FO.cue(at_("akari", .10), "ピッ", -4), FO.cue(at_("akari", .55), "キラ")]      # 灯りが消える場面は、音を足さない
    c += [FO.cue(at_("riichi", .31), "牌", 3), FO.cue(at_("riichi", .43), "棒"), FO.cue(at_("riichi", .61), "牌", 1), FO.cue(at_("kotatsu", .30), "布"), FO.cue(at_("kotatsu", .53), "ドン", -4), FO.cue(at_("kotatsu", .66), "倒牌", -4), FO.cue(at_("ima", .60), "牌", 4), FO.cue(at_("ima", .78), "倒牌", 1)]
    return c
ACTION = ("op", "fuda", "zeni", "hone", "umi", "yuki", "america", "cafe", "machi", "akari", "kieru", "riichi", "kotatsu", "ima")
WARU = {("umi", 1): ("先生のかばんに入って", "日本へ")}      # 長い言葉の字幕を、2つに分けて出す
KOE = {"akari": (.13, .13, .13), "kieru": (.12, .12,)}      # 声を少し後ろへ（動きを見せる場面のあとの、声のない間を 0.70秒までにする）

# -*- coding: utf-8 -*-
"""「麻雀牌ができるまで」の、この動画だけの所（daihon_clip.py が読む）。絵は hai3d.py（締めは hitob3d.py の hai.owari）。人のいない場面の絵には .json が無いので、ふきだしは場所を決めて出す"""
FUDA = {"kona": ("ユリア樹脂", .97), "seibun": ("尿素 ＋ ホルムアルデヒド", .10), "press": ("約150度", .79), "kyoku": ("仕事1　表か裏か", .10), "omote": ("表向き ＝ 同じ極", 1.80), "hiku": ("裏向き ＝ ちがう極", .70), "ue": ("仕事2　上か下か", .95), "migaku": ("10時間", 3.06), "sorou": ("136枚", .10)}      # 上に出す札と、出す秒（声に合わせる）
SUBY = {"kuzu": "上"}      # 下に出すと、くずれる粉にかかる
def OVER(im, k, u, d, A, s):
    if k == "op": title(im, "麻雀牌ができるまで", u + .4, WHITE, 84, 352, INK)      # 動画の題は、1コマ目から
    if k in FUDA: title(im, FUDA[k][0], u - FUDA[k][1], GR, 80, 352)
    if k == "agari": title(im, "役満　国士無双", u - .55, (184, 134, 11), 88, 352); bubble(im, (.72, .52), "ツモ！", u - .22, 84, -150, till=1.25)
    return False
def CUES():
    c = [FO.cue(.12, "牌", 0), FO.cue(1.05, "牌", 2), FO.cue(at_("op", .60), "ドン", 3), FO.cue(at_("op", .60) + .02, "キラ", 0), FO.cue(at_("kuzu") + .10, "サー", 4), FO.cue(at_("kona", .5), "牌", -4), FO.cue(at_("press") + 1.70, "ドン"), FO.cue(at_("press") + 1.95, "シュー", -2), FO.cue(at_("choco") + 1.4, "シュー", -4), FO.cue(at_("mizo") + .10, "牌", -2)]
    c += [FO.cue(at_("ami", x), "ポン", -4) for x in (.22, .34, .46, .58, .70, .82)] + [FO.cue(at_("jishaku") + 1.25, "ブーン"), FO.cue(at_("kyoku", .50), "ブーン", 1), FO.cue(at_("omote", .62), "ブーン", -1), FO.cue(at_("ura") + .05, "ブーン", 3), FO.cue(at_("ura", .84), "牌", 2), FO.cue(at_("hiku", .43), "置く", 3), FO.cue(at_("zenbu") + .30, "ブーン", 1)] + [FO.cue(at_("zenbu", x), "牌", -8) for x in (.52, .60, .66, .74, .82)] + [FO.cue(at_("ue") + 2.62, "ピッ", -2), FO.cue(at_("seki") + 1.62, "牌", 5)]
    c += [FO.cue(at_("migaku", x), "倒牌", -6) for x in (.05, .52)] + [FO.cue(at_("iro") + .99, "とろり"), FO.cue(at_("me") + .15, "置く", -4)] + [FO.cue(at_("sorou", .10 + .11 * i), "牌", -6 + i) for i in range(7)] + [FO.cue(at_("te") + .15, "牌", 1), FO.cue(at_("te", .72), "キラ", 0), FO.cue(at_("agari") + .20, "置く", 6), FO.cue(at_("agari") + .36, "倒牌", 3), FO.cue(at_("agari") + .62, "ドン", 2), FO.cue(at_("agari") + .64, "キラ", 2), FO.cue(at_("agari") + .95, "拍手", -4)]
    return c
ACTION = ("op", "kuzu", "agari", "choco", "ami", "kyoku", "omote", "ura", "hiku", "zenbu", "seki", "migaku", "sorou", "te")

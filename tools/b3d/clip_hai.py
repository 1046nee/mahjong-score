# -*- coding: utf-8 -*-
"""「麻雀牌ができるまで」の、この動画だけの所（daihon_clip.py が読む）。絵は hai3d.py（締めは hitob3d.py の hai.owari）。人のいない場面の絵には .json が無いので、ふきだしは場所を決めて出す"""
FUDA = {"kona": ("ユリア樹脂", .97), "kata": ("底に、でっぱり", 1.05), "press": ("約150度", 1.10), "mizo": ("でっぱり → みぞ", 1.70), "omote": ("表向き → 押し合う", 1.98), "ura": ("裏返る", .62), "ue": ("2ミリ ずらす", 1.13), "migaku": ("10時間", 3.29), "sorou": ("136枚", .10)}      # 上に出す札と、出す秒
SUBY = {"kuzu": "上", "harau": "上"}      # 下に出すと、くずれる粉にかかる
HYOJI = ((562, 460, 250, 112), (902, 411, 172, 84), (556, 346, 172, 84), (216, 411, 172, 84))      # 卓の表示の、自分・右・向かい・左の数字の場所（hai3d.py の nyu のカメラで、動き終わったあと）
NYU = (.62, .115)      # 打ち始める秒・1字の秒
def nyu_(im, u):
    """上＝卓の点数の表示・下＝スマホ。表示の数字が光る → 同じ数字がスマホに入る → スコアと順位"""
    j = int((u - NYU[0]) / NYU[1]); n = META["in_n"]; g = "in_pick4" if j < 0 else f"in_t{j:02d}" if j < n else "in_filled" if u < 2.02 else "rank"; q = 1 - ease((u - .10) / .42); w = 352; put_phone(im, screen(g), w, W / 2, 982 + 1100 * q) if u > .10 else None
    k = j // 3 if 0 <= j < n else 3 if j >= n and u < 2.02 else -1
    if k >= 0: x, y, a, b = HYOJI[k]; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((x - a / 2, y - b / 2, x + a / 2, y + b / 2), 24, outline=(*OR, 255), width=9); im.alpha_composite(ov)
def OVER(im, k, u, d, A, s):
    if k == "op": title(im, "麻雀牌ができるまで", u + .4, WHITE, 84, 352, INK)      # 動画の題は、1コマ目から
    if k in FUDA: title(im, FUDA[k][0], u - FUDA[k][1], GR, 80, 352)
    if k == "harau": title(im, "+32,000点", u - 1.75, (184, 134, 11), 96, 1420)      # 点数の表示の、すぐ下に
    if k == "nyu": nyu_(im, u)
    if k == "agari": title(im, "役満　国士無双", u - .55, (184, 134, 11), 88, 352); bubble(im, (.72, .52), "ツモ！", u - .22, 84, -150, till=1.25)
    return False
def CUES():
    c = [FO.cue(.12, "牌", 0), FO.cue(1.05, "牌", 2), FO.cue(at_("op", .60), "ドン", 3), FO.cue(at_("op", .60) + .02, "キラ", 0), FO.cue(at_("kuzu") + .10, "サー", 4), FO.cue(at_("kona", .5), "牌", -4), FO.cue(at_("kata") + .5, "キラ", -2), FO.cue(at_("press") + .10, "サー", 3), FO.cue(at_("press") + 2.15, "ドン", 1), FO.cue(at_("press") + 2.45, "シュー", -2), FO.cue(at_("mizo") + .25, "ポン", 0), FO.cue(at_("mizo") + 1.6, "牌", 0)]
    c += [FO.cue(at_("jishaku") + .60, "ブーン"), FO.cue(at_("omote", .62), "ブーン", 0), FO.cue(at_("ura") + .05, "ブーン", 3), FO.cue(at_("ura", .84), "牌", 2), FO.cue(at_("zenbu") + .20, "ブーン", 1)] + [FO.cue(at_("zenbu", x), "牌", -8) for x in (.52, .60, .66, .74, .82)] + [FO.cue(at_("ue", .72), "ピッ", -2), FO.cue(at_("seki", .63), "牌", 5)]
    c += [FO.cue(at_("migaku", x), "倒牌", -6) for x in (.05, .52)] + [FO.cue(at_("iro", .53), "とろり"), FO.cue(at_("me") + .15, "置く", -4)] + [FO.cue(at_("sorou", .10 + .11 * i), "牌", -6 + i) for i in range(7)] + [FO.cue(at_("te") + .15, "牌", 1), FO.cue(at_("te", .72), "キラ", 0), FO.cue(at_("agari") + .20, "置く", 6), FO.cue(at_("agari") + .36, "倒牌", 3), FO.cue(at_("agari") + .62, "ドン", 2), FO.cue(at_("agari") + .64, "キラ", 2), FO.cue(at_("agari") + .95, "拍手", -4)] + [FO.cue(at_("se") + 1.65, "牌", 1), FO.cue(at_("se") + 3.6, "紙", 3)] + [FO.cue(at_("harau") + .85 + .098 * i, "棒", -2) for i in range(11)] + [FO.cue(at_("harau") + 2.2, "キラ", 3), FO.cue(at_("nyu") + 2.02, "ピッ", 2)] + [FO.cue(at_("nyu") + NYU[0] + NYU[1] * i, "タップ", -4) for i in range(META["in_n"])]
    return c
ACTION = ("op", "kuzu", "agari", "kata", "press", "mizo", "harau", "nyu", "ura", "zenbu", "seki", "sorou", "te")

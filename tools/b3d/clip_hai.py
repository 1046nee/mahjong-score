# -*- coding: utf-8 -*-
"""「麻雀牌ができるまで」の、この動画だけの所（daihon_clip.py が読む）。絵は hai3d.py（締めは hitob3d.py の hai.owari）。人のいない場面の絵には .json が無いので、ふきだしは場所を決めて出す"""
FUDA = {"kona": ("ユリア樹脂", .97), "kata": ("底に、でっぱり", 1.05), "press": ("約150度", 1.10), "mizo": ("でっぱり → みぞ", 1.70), "omote": ("表向き → 押し合う", 1.98), "ura": ("裏返る", .62), "ue": ("2ミリ ずらす", 1.13), "migaku": ("10時間", 3.29), "sorou": ("136枚", .10)}      # 上に出す札と、出す秒
KOE = {"op": (0, .12), "agari": (.09,), "jishaku": (0, .05)}      # 次の場面までの間が、無音で長くならないように
SUBY = {"kuzu": "上", "harau": 610, "top": "上", "op": 1363, "te": 1363, "agari": 1363}      # 下に出すと、くずれる粉にかかる
NYU = (.82, .105)      # 打ち始める秒・1字の秒
def nyu_(im, u, A):
    """上＝卓の点数の表示・下＝スマホ。表示の数字が光る → 同じ数字がスマホに入る → スコアと順位"""
    j = int((u - NYU[0]) / NYU[1]); n = META["in_n"]; g = "in_pick4" if j < 0 else f"in_t{j:02d}" if j < n else "in_filled" if u < 2.02 else "rank"; q = 1 - ease((u - .40) / .38); w = 410; put_phone(im, g, w, W / 2, 905 + 1200 * q) if u > .40 else None
    k = j // 3 if 0 <= j < n else 3 if j >= n and u < 2.02 else -1
    if k >= 0 and "pt" in A: x, y = A["pt"][f"su{k}"]; x, y, a, b = x * W, y * H, *((236, 92) if k == 0 else (160, 66));      # 表示の数字の場所は、3Dの絵の .json から
    if k >= 0 and "pt" in A: ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((x - a / 2, y - b / 2, x + a / 2, y + b / 2), 24, outline=(*OR, 255), width=9); im.alpha_composite(ov)
def OVER(im, k, u, d, A, s):
    if k == "op": title(im, "麻雀牌ができるまで", u + .4, WHITE, 84, 352, INK)      # 動画の題は、1コマ目から
    if k in FUDA: title(im, FUDA[k][0], u - FUDA[k][1], GR, 80, 352)
    if k == "harau" and "pt" in A:      # もらった点棒の本数（種類ごとに、並んだ点棒のすぐ上）
        for i_, (v, T_) in enumerate(((10000, (1.0,)), (5000, (1.14, 2.15, 2.35)), (1000, (1.28, 2.29, 2.43, 2.57, 2.49, 2.63, 2.77)))):
            n = sum(u >= x for x in T_); x, y = A["pt"][f"narabi{v}"]; x0 = max((x for x in T_ if u >= x), default=9)
            if not n: continue
            s_ = f"{v:,}点×{n}"; z = 38 + 8 * math.exp(-9 * (u - x0)); cx = W * .5 + (i_ - 1) * 266; cy = y * H - 74      # 札は等間隔にならべ、線で点棒とつなぐ
            ImageDraw.Draw(im).line((cx + max(-100, min(100, x * W - cx)), cy + 28, x * W, y * H - 8), fill=(18, 52, 59, 255), width=5)
            plate(im, cx, cy, tw("10,000点×1", 38) + 26, 58, (18, 52, 59), 240, 14); ctext(im, cx, cy - 2, s_, int(z), WHITE)
    if k == "top": title(im, "+32,000点", u - 1.0, (184, 134, 11), 96, 1420)      # 点棒箱の、すぐ下に
    if k == "nyu": nyu_(im, u, A)
    if k == "agari": title(im, "役満　国士無双", u - .55, (184, 134, 11), 88, 672); bubble(im, (.72, .52), "ツモ！", u - .22, 84, -150, till=1.25)
    return False
def CUES():
    c = [FO.cue(.12, "牌", 0), FO.cue(1.05, "牌", 2), FO.cue(at_("op", .60), "ドン", -3), FO.cue(at_("op", .60) + .02, "キラ", 0), FO.cue(at_("kuzu") + .10, "サー", 4), FO.cue(at_("kona", .5), "牌", -4), FO.cue(at_("kata") + .5, "キラ", -2), FO.cue(at_("press") + .10, "サー", 3), FO.cue(at_("press") + 2.15, "ドン", -6), FO.cue(at_("press") + 2.45, "シュー", -6), FO.cue(at_("mizo") + .25, "ポン", 0), FO.cue(at_("mizo") + 1.6, "牌", 0)]
    c += [FO.cue(at_("jishaku") + .60, "ブーン"), FO.cue(at_("omote", .62), "ブーン", 0), FO.cue(at_("ura") + .05, "ブーン", 3), FO.cue(at_("ura", .84), "牌", 2), FO.cue(at_("zenbu") + .20, "ブーン", 1)] + [FO.cue(at_("zenbu", x), "牌", -8) for x in (.52, .60, .66, .74, .82)] + [FO.cue(at_("ue", .72), "ピッ", -2), FO.cue(at_("seki", .63), "牌", 5)]
    c += [FO.cue(at_("migaku", x), "倒牌", -6) for x in (.05, .52)] + [FO.cue(at_("iro", .53), "とろり"), FO.cue(at_("me") + .15, "置く", -4)] + [FO.cue(at_("sorou", .10 + .11 * i), "牌", -6 + i) for i in range(7)] + [FO.cue(at_("te") + .15, "牌", 1), FO.cue(at_("te", .72), "キラ", 0), FO.cue(at_("agari") + .20, "置く", -2), FO.cue(at_("agari") + .36, "倒牌", -5), FO.cue(at_("agari") + .62, "ドン", -5), FO.cue(at_("agari") + .64, "キラ", 2), FO.cue(at_("agari") + .95, "拍手", -4)] + [FO.cue(at_("se") + 1.65, "牌", 1), FO.cue(at_("se") + 3.6, "紙", 3)] + [FO.cue(at_("harau") + x, "棒", -2) for x in (.97, 1.11, 1.25, 2.12, 2.26, 2.32, 2.40, 2.46, 2.54, 2.60, 2.74)] + [FO.cue(at_("top") + .60 + .085 * i, "棒", -3) for i in range(11)] + [FO.cue(at_("top") + 1.75, "キラ", 1), FO.cue(at_("nyu") + 2.02, "ピッ", 2)] + [FO.cue(at_("nyu") + NYU[0] + NYU[1] * i, "タップ", -4) for i in range(META["in_n"])]
    return c
ACTION = ("op", "kuzu", "agari", "kata", "press", "mizo", "harau", "top", "nyu", "ura", "zenbu", "seki", "sorou", "te", "kona", "se", "migaku", "me")      # 後ろの4つは4秒をこえるが、途中で絵が変わる（ボタンが出る・色が付く・たるが回る・キズが見つかる）

# -*- coding: utf-8 -*-
"""「点棒は、なぜ読める？」の、この動画だけの所（daihon_clip.py が読む）。絵は tenbo3d.py（締めは hitob3d.py の tenbo.owari）"""
FUDA = {"take": ("始まりは、竹の棒", .10), "ten8": ("昔は、点の模様", .05), "iro": ("今は、色", .05), "ban": ("ICチップって、何？", .05), "yudo": ("電池なしで、動く", .10), "henji": ("番号を、返す", .10), "hyou": ("番号から、点数へ", .10), "card": ("改札と、同じ", .10), "dakara": ("ゆれても、汚れても", .10), "owari": ("形は、そのまま", 1.48)}
DAN = {"omosa": 0, "omosa_ng": 0, "denki": 1, "denki_ng": 1, "ic": 2}      # 読み方の段（上に、重さ → 電気 → ICチップ を出し続けて、今どれかを光らせる）
def dan(im, n, ng, u):
    x = 540 - 838 / 2
    for i, (t, w) in enumerate((("重さ", 210), ("電気", 210), ("ICチップ", 330))):
        on = i == n; q = ease(u / .16) if on else 1; c = (OR if ng else GR) if on else (24, 44, 52); plate(im, x + w / 2, 352, w, 92 + (int(10 * q) if on else 0), c, 255 if on else 205, 20); ctext(im, x + w / 2, 350, t, 56 if on else 48, (*WHITE, 255 if on else 120)); x += w
        if i < 2: ctext(im, x + 22, 350, "→", 40, (*WHITE, 230)); x += 44
def OVER(im, k, u, d, A, s):
    if k == "op": title(im, "点棒は、なぜ読める？", u + .4, WHITE, 84, 352, INK)
    if k in FUDA: title(im, FUDA[k][0], u - FUDA[k][1], GR, 80, 352)
    if k in DAN: dan(im, DAN[k], k.endswith("_ng"), u if not k.endswith("_ng") else 9)
    if k == "henji": bubble(im, (.47, .375), "はい、0417番！", u - .20, 66, -150, till=d / 2.99 - .12)      # いちばん上の棒が返事をしている間だけ
    return False
def CUES():
    c = [FO.cue(at_("op") + x, "棒", g) for x, g in ((.10, 1), (.22, -1), (.34, 0), (.48, -2), (.62, -1), (.78, -3))] + [FO.cue(at_("op") + 1.00, "ピッ"), FO.cue(at_("op") + 1.30, "布", 1), FO.cue(at_("naka") + .55, "ブーン"), FO.cue(at_("naka") + .82, "キラ"), FO.cue(at_("take") + .35, "棒", -2)]
    c += [FO.cue(at_("ten8") + x, "ドン", g) for x, g in ((.72, -4), (2.12, -3))] + [FO.cue(at_("iro") + .10 + .05 * i, "ピッ", -6) for i in range(5)] + [FO.cue(at_("mitsu") + 1.60 + .34 * i, "置く", 1) for i in range(3)]
    for k in ("omosa", "denki", "ic"): c += [FO.cue(at_(k) + t0 + .30, "棒" if k != "omosa" or i else "ドン", g) for i, (t0, g) in enumerate(((.12, 1), (.46, 0), (.80, -2)))]
    c += [FO.cue(at_("omosa_ng") + x, "ドン", -2) for x in (.10, .72, 1.34)] + [FO.cue(at_("denki") + .46, "ビリ"), FO.cue(at_("denki_ng") + .40, "ブッ")] + [FO.cue(at_("ic") + t0 + .38, "ピッ", 1) for t0 in (.12, .46, .80)] + [FO.cue(at_("yudo") + .60, "ブーン", 1), FO.cue(at_("yudo", .62), "キラ")]
    c += [FO.cue(at_("ban", .14 + .055 * i), "タップ", -4) for i in range(1, 5)] + [FO.cue(at_("ban", .58 + .07 * i), "棒", -4) for i in range(3)] + [FO.cue(at_("hyou") + x, "タップ", 1) for x in (.45, .75, 1.05)] + [FO.cue(at_("hyou") + 1.80, "ドン", 0), FO.cue(at_("card", .46), "ピッ", 4)]
    c += [FO.cue(at_("henji", i / 2.99) + .06, "ピッ", 2) for i in range(3)] + [FO.cue(at_("dakara") + .85, "ドン", 2)] + [FO.cue(at_("owari") + x, "棒", 1) for x in (.16, .64)] + [FO.cue(at_("owari") + 1.45, "棒", -4), FO.cue(at_("owari") + 2.35, "キラ", -1)]
    return c
ACTION = ("op", "naka", "iro", "omosa", "omosa_ng", "denki", "denki_ng", "ic", "yudo", "henji", "hyou", "dakara", "owari")

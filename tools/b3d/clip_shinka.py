# -*- coding: utf-8 -*-
"""「全自動卓の、50年」の、この動画だけの所（daihon_clip.py が読む）。絵は shinka3d.py（機械）と、人の出る場面 shinkah3d.py・hitob3d.py（shinka.*）
上に出し続ける物: ①6つの仕事の表（手 → 機械 と変わる。時代ごとのちがいが、ひと目で分かる）②その下の札（赤だいだい＝困りごと・緑＝変えた所と年・紺＝しくみ）"""
BUB = {("te_ng", 0): (.34, -128, 70), ("ten_ng", 0): (.10, -120, 66)}
SIGOTO = ("裏返す", "混ぜる", "積む", "数える", "配る", "そろえる")
KIKAI = {0: ("han", 1.35), 1: ("han", 1.75), 2: ("zen", 1.90), 3: ("ten", 2.20), 4: ("hai", 1.75), 5: ("jou", 2.90)}      # 機械に変わる場面と、その秒
NAVY = (24, 52, 78)
ITA = {"te": (NAVY, "昔　全部、人の手"), "te_ng": (OR, "困りごと　長い・仕込める"), "han": (GR, "1970年代　裏返す・混ぜる"), "han_gi": (NAVY, "しくみ　磁石が、押し返す"), "han_ng": (OR, "困りごと　積むのは、手"), "zen": (GR, "1976年ごろ　山まで積む"),
       "zen_ma": (NAVY, "中で①　混ぜる"), "zen_su": (NAVY, "中で②　吸い上げる"), "zen_tu": (NAVY, "中で③　積む"), "ana_ng": (OR, "困りごと　並びが、残る"), "ana": (GR, "変えた所　入り口を4つに"), "dice": (OR, "困りごと　中に落ちる"),
       "ten_ng": (OR, "困りごと　点数は、聞く"), "ten": (GR, "1994年　点数が、出る"), "hai_ng": (OR, "困りごと　4枚ずつ、取る"), "hai": (GR, "2000年代　配牌まで、出る"), "hai_gi": (NAVY, "ちがい　先に、取り分ける"), "jou_ng": (OR, "困りごと　上下が、ばらばら"), "jou": (GR, "2020年　逆さまを、見分ける"), "matome": (GR, "6つとも、機械に"), "nokoru": (OR, "残ったのは、スコア計算")}
KAWARU = {"dice": (1.30, GR, "変えた所　ケースに、入れた")}      # 場面のとちゅうで、札が変わる
def hyou6(im, k, u):
    t = K[k]["t"][0] + u; w, g = 132, 8; x = 540 - (6 * w + 5 * g) / 2 + w / 2; now = max((n for n, (s, d) in KIKAI.items() if t >= K[s]["t"][0] + d), default=-1)
    for n, na in enumerate(SIGOTO):
        s, d = KIKAI[n]; q = t - (K[s]["t"][0] + d); on = q >= 0; h = 104 + int(16 * math.exp(-9 * q)) if on else 104; de = ease((t - .25 - .10 * n) / .18)      # 始めは、左から順に出る
        if de > 0: c = GR if on else (92, 78, 66); plate(im, x, 342, w, h, c, int(255 * de), 16); ctext(im, x, 320, na, 32 if len(na) > 3 else 36, (*WHITE, int(255 * de))); ctext(im, x, 366, "機械" if on else "手", 34, (*((190, 245, 220) if on else (255, 214, 160)), int(255 * de)))
        x += w + g
def OVER(im, k, u, d, A, s):
    if k != "ap_end": hyou6(im, k, u)
    if k in ITA:
        c, tx, t0 = (*ITA[k], .05)
        if k in KAWARU and u >= KAWARU[k][0]: t0, c, tx = KAWARU[k]
        title(im, tx, u - t0, c, 60, 478)
    if k == "op": title(im, "全自動卓の、50年", u + .4, WHITE, 76, 486, INK)
    for tx, (x, y, a) in ((q.split("\u200b")[0], v) for q, v in (A.get("fuda3d") or {}).items()):      # 部品の名札（3Dの部品の場所に、短い線でつなぐ）
        if k == "hai_ng": break      # 声と同じ言葉なので出さない
        if a > 0: px, py = x * W, y * H; q = tw(tx, 46) / 2 + 20; cx = min(max(px, SAFE[0] + q), SAFE[2] - q); cy = py - 104 if py - 104 > 575 else py + 104; ImageDraw.Draw(im).line((px, py, cx, cy + (34 if cy < py else -34)), fill=(255, 255, 255, 255), width=5); plate(im, cx, cy, 2 * q, 70, INK, int(235 * min(1, a)), 16); ctext(im, cx, cy - 2, tx, 46, (*WHITE, int(255 * min(1, a))))
    return False
def CUES():
    c = [FO.cue(at_("op") + .55, "ドン", 1), FO.cue(at_("op") + .60, "ブーン", 0)] + [FO.cue(at_("te", x), "倒牌", -3) for x in (.02, .40)] + [FO.cue(at_("te", x), "牌", -2) for x in (.70, .80, .90)] + [FO.cue(at_("te_ng") + 1.55, "牌", 2), FO.cue(at_("han") + 1.3, "倒牌", 2), FO.cue(at_("han_gi") + .10, "ブーン", 2)] + [FO.cue(at_("han_gi", x), "牌", -6) for x in (.55, .65, .75, .85)]
    c += [FO.cue(at_("zen") + 1.70, "ドン", -1), FO.cue(at_("zen_ma") + .10, "倒牌", -3)] + [FO.cue(at_("zen_su", x), "牌", -3) for x in (.30, .45, .60, .75)] + [FO.cue(at_("zen_tu", x), "置く", 0) for x in (.45, .80)] + [FO.cue(at_("ana_ng", x), "置く", -5) for x in (.2, .4, .6, .8)] + [FO.cue(at_("ana") + 1.0, "ポン", 1)]
    c += [FO.cue(at_("dice", x), "牌", g) for x, g in ((.15, -2), (.28, -5), (.60, -3))] + [FO.cue(at_("ten") + 1.2, "棒", 0), FO.cue(at_("ten") + 2.20, "ピッ", 2)] + [FO.cue(at_("hai_ng", x), "牌", -1) for x in (.25, .50, .75)] + [FO.cue(at_("hai") + 1.60, "ドン", -3), FO.cue(at_("hai_gi", .5), "牌", -2)]
    c += [FO.cue(at_("jou_ng", x), "牌", -3) for x in (.3, .7)] + [FO.cue(at_("jou") + 2.6, "ポン", 1), FO.cue(at_("matome") + 1.9, "ドン", 0), FO.cue(at_("nokoru") + .20, "鉛筆", -7)] + [FO.cue(at_(s) + d, "キラ", -4) for s, d in KIKAI.values()]
    return c
ACTION = ("op", "te", "han", "han_gi", "zen", "zen_ma", "zen_su", "zen_tu", "ana", "dice", "ten", "hai", "hai_gi", "jou", "matome")

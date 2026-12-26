# -*- coding: utf-8 -*-
"""「全自動卓の、変遷50年」の、この動画だけの所（daihon_clip.py が読む）。絵は shinka3d.py（機械）と、人の出る場面 shinkah3d.py・hitob3d.py（shinka.*）
上に出し続ける物: ①6つの仕事の表（手 → 機械 と変わる。時代ごとのちがいが、ひと目で分かる）②その下の札（赤だいだい＝困りごと・緑＝変えた所と年・紺＝しくみ）"""
BUB = {("te_ng", 0): (.34, -128, 70, .0), ("ten_ng", 0): (.10, -82, 60)}      # te_ng は、上の札の裏にかくれるので、OVER で顔の横に出す
SUBY = {k_: 1340 for k_ in NOTE}      # 補足（説がある、など）のある場面は、字幕を少し上げて、その下に補足を置く（2026-12-27 ユーザーの指定）
def note(im, tx, u=1):
    """補足（小さい黒い札）。**字幕のすぐ下**に置く"""
    q = ease(u / .25)
    if q > 0: plate(im, W / 2, 1462, tw(tx, 40, 700) + 50, 74, (16, 22, 26), int(205 * q), 12); ctext(im, W / 2, 1460, tx, 40, (255, 255, 255, int(255 * q)), 700)
SIGOTO = ("裏返す", "混ぜる", "積む", "数える", "配る", "そろえる")
KIKAI = {0: ("han", 1.35), 1: ("han", 1.75), 2: ("zen", 1.90), 3: ("ten", 2.20), 4: ("hai", 1.90), 5: ("jou", 1.95)}      # 機械に変わる場面と、その秒
NAVY = (24, 52, 78)
ITA = {"te": (NAVY, "昔　全部、人の手"), "te_ng": (OR, "困りごと　長い・仕込める"), "han": (GR, "1970年代　半自動卓"), "han_gi": (NAVY, "しくみ　磁石が、押し返す"), "han_ng": (OR, "困りごと　積むのは、手"), "zen": (GR, "1976年ごろ　山まで積む"),
       "zen_ma": (NAVY, "中で①　混ぜる"), "zen_su": (NAVY, "中で②　吸い上げる"), "zen_tu": (NAVY, "中で③　積む"), "ana_ng": (OR, "困りごと　並びが、残る"), "ana": (GR, "変えた所　入り口を4つに"), "dice": (OR, "困りごと　中に落ちる"),
       "ten_ng": (OR, "困りごと　点数は、聞く"), "ten": (GR, "1994年　点数が、出る"), "hai_ng": (OR, "困りごと　4枚ずつ、取る"), "hai": (GR, "2000年代　配牌まで、出る"), "hai_gi": (NAVY, "ちがい　先に、取り分ける"), "jou_ng": (OR, "困りごと　上下が、ばらばら"), "jou_gi": (GR, "2020年　磁石を、2ミリずらす"), "jou": (GR, "逆さまを、見つけて入れ直す"), "matome": (GR, "6つとも、機械に"), "nokoru": (OR, "スコア計算　紙に、手書き"), "deji": (OR, "スコア計算　紙に、手書き")}
NENDAI = ((0, "1970年代"), (.27, "1976年ごろ"), (.52, "1994年"), (.77, "2020年"))      # 冒頭で、卓が入れかわる所（shinka3d.py の HEN と同じ）
DT0, DT1 = 2.11, 3.45      # 点数を打ち始める秒・順位が出る秒
DEJI_T = .157 * 5.03      # 紙が、スマホに変わる秒
KAWARU = {"deji": (DEJI_T, GR, "スコア計算　スマホで、自動"), "dice": (1.30, GR, "変えた所　ケースに、入れた")}      # 場面のとちゅうで、札が変わる
def hyou6(im, k, u):
    t = K[k]["t"][0] + u; t_ = t - K["op"]["t"][0]; w, g = 132, 8; x = 540 - (6 * w + 5 * g) / 2 + w / 2; now = max((n for n, (s, d) in KIKAI.items() if t >= K[s]["t"][0] + d), default=-1)
    for n, na in enumerate(SIGOTO):
        s, d = KIKAI[n]; q = t - (K[s]["t"][0] + d); on = q >= 0; h = 104 + int(16 * math.exp(-9 * q)) if on else 104; de = ease((t_ - .15 - .10 * n) / .18)      # 始めは、左から順に出る
        if de > 0: c = GR if on else (92, 78, 66); plate(im, x, 342, w, h, c, int(255 * de), 16); ctext(im, x, 320, na, 28 if len(na) > 3 else 36, (*WHITE, int(255 * de))); ctext(im, x, 366, "機械" if on else "手", 34, (*((190, 245, 220) if on else (255, 214, 160)), int(255 * de)))
        x += w + g
_FD = {}; FUDA_DY = {("jou_gi", "磁石は、2ミリ下"): 190, ("jou_gi", "磁石が、上に"): -170, ("jou_gi", "まん中の線"): -200}      # 決めた向きに出す名札（牌の字にかからないように）
def fuda_y(k):
    """部品の名札を、部品の上下どちらへ・どれだけ離すか。場面の全部のコマの場所を先に見て、上の札・字幕・注意書き・ほかの名札に当たらない所を、1つに決める（場面の中では動かさない）"""
    if k in _FD: return _FD[k]
    a, b = K[k]["t"]; F = [json.load(open(FR[m][1][:-4] + ".json")).get("fuda3d") or {} for m in has(a, b) if os.path.exists(FR[m][1][:-4] + ".json")]; O = {}; shita = 1244 if k in NOTE else 1312
    def waku(tx, v, dy): q = tw(tx, 46) / 2 + 20; cx = min(max(v[0] * W, SAFE[0] + q), SAFE[2] - q); cy = v[1] * H + dy; return cx - q, cy - 35, cx + q, cy + 35
    def dame(tx, dy):
        n = 0
        for f in F:
            if tx not in f or f[tx][2] <= .02: continue
            r = waku(tx.split("\u200b")[0], f[tx], dy); n += r[1] < 572 or r[3] > shita
            for o_, e in O.items():
                if o_ in f and f[o_][2] > .02: z = waku(o_.split("\u200b")[0], f[o_], e); n += min(r[2], z[2]) - max(r[0], z[0]) > -16 and min(r[3], z[3]) - max(r[1], z[1]) > -16
        return n
    for tx in dict.fromkeys(q for f in F for q in f): c = [(dame(tx, dy), i, dy) for i, dy in enumerate((-104, 104, -180, 180, -256, 256, -330, 330))]; O[tx] = FUDA_DY.get((k, tx.split("\u200b")[0]), min(c)[2]); (k, tx.split("\u200b")[0]) not in FUDA_DY and k != "jou" and min(c)[0] and print("名札の置き場がない:", k, tx, min(c)[0], "コマ")
    _FD[k] = O; return O
def fuki_yoko(im, tx, x, y, saki, u, till):
    """顔の横のふきだし（三角の先＝saki。口の近く）"""
    q = ease(u / .18) * (1 - ease((u - till) / .15))
    if q <= .01: return
    w, h = tw(tx, 62) + 60, 116; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).polygon([(x - w / 2 + 34, y + h / 2 - 6), (x - w / 2 + 92, y + h / 2 - 6), saki], fill=(*WHITE, int(250 * q))); im.alpha_composite(ov); plate(im, x, y, w, h, WHITE, int(250 * q), 30); ctext(im, x, y - 2, tx, 62, (*INK, int(255 * q)))
def gamen(u):
    """スマホの中: 4人の点数を入れる → 残りの1人は自動 → 順位"""
    n = META["in_n"]; j = int((u - DT0) / .12); return "in_pick4" if j < 0 else f"in_t{j:02d}" if j < n else "in_filled" if u < DT1 else "rank"
def OVER(im, k, u, d, A, s):
    if k == "hensen":
        title(im, "全自動卓の、変遷50年", u + .4, WHITE, 88, 366, INK); t0, tx = [(a * d, q) for a, q in NENDAI if u >= a * d][-1]; v = u - t0; z = int(92 + 26 * math.exp(-11 * v)) if t0 else 92; plate(im, W / 2, 530, 470, 132, GR, 245, 22); ctext(im, W / 2, 527, tx, z if tw(tx, z) < 440 else 78, WHITE); return True      # 題名と同じ言葉なので、字幕は出さない
    if k == "deji" and "digi" in A and A["digin"] > .12: quad(im, phone(screen(gamen(u)), 560), A["digi"], 1.0)
    if k != "ap_end": hyou6(im, k, u)
    if k == "te_ng" and A.get("C"): fuki_yoko(im, s["bub"][0][1], 780, 640, (608, 766), u - .34 * d, d)
    if k in ITA:
        c, tx, t0 = (*ITA[k], .05)
        if k in KAWARU and u >= KAWARU[k][0]: t0, c, tx = KAWARU[k]
        title(im, tx, u - t0 + (.4 if k == "deji" and t0 < .1 else 0), c, 60, 486)
    for tx, (x, y, a), dy in ((q.split("\u200b")[0], v, fuda_y(k)[q]) for q, v in (A.get("fuda3d") or {}).items()):      # 部品の名札（3Dの部品の場所に、短い線でつなぐ）
        if k in ("hai_ng", "ten_ng") or k == "jou": continue      # 声と同じ言葉・顔にかかる物は出さない
        if a > 0: px, py = x * W, y * H; px = px + (330 - px) * (1 - ease((u - 3.25) / .35)) if (k, tx) == ("jou_gi", "磁石は、2ミリ下") else px; q = tw(tx, 46) / 2 + 20; cx = min(max(px, SAFE[0] + q), SAFE[2] - q); cy = py + dy; cx = min(cx, BTN[0] - q - 4) if cy > BTN[1] - 40 else cx; ImageDraw.Draw(im).line((px, py, cx, cy + (34 if cy < py else -34)), fill=(255, 255, 255, 255), width=5); plate(im, cx, cy, 2 * q, 70, INK, int(235 * min(1, a)), 16); ctext(im, cx, cy - 2, tx, 46, (*WHITE, int(255 * min(1, a))))
    return False
def CUES():
    c = [FO.cue(0.0, "ポン", 1)] + [FO.cue(at_("hensen", a), "ドン", 0) for a, _ in NENDAI[1:]] + [FO.cue(at_("op") + .02, "ドン", -6), FO.cue(at_("op") + .60, "ブーン", -3)] + [FO.cue(at_("te", x), "倒牌", -3) for x in (.02, .40)] + [FO.cue(at_("te", x), "牌", -2) for x in (.70, .80, .90)] + [FO.cue(at_("te_ng") + 1.55, "牌", 2), FO.cue(at_("han") + 1.3, "倒牌", 2), FO.cue(at_("han_gi") + .10, "ブーン", 2)] + [FO.cue(at_("han_gi", x), "牌", -6) for x in (.55, .65, .75, .85)]
    c += [FO.cue(at_("zen") + 1.70, "ドン", -1), FO.cue(at_("zen_ma") + .10, "倒牌", -3)] + [FO.cue(at_("zen_su", x), "牌", -3) for x in (.30, .45, .60, .75)] + [FO.cue(at_("zen_tu", x), "置く", 0) for x in (.45, .80)] + [FO.cue(at_("ana_ng", x), "置く", -5) for x in (.2, .4, .6, .8)] + [FO.cue(at_("ana") + 1.0, "ポン", 1)]
    c += [FO.cue(at_("dice", x), "牌", g) for x, g in ((.15, -2), (.28, -5), (.60, -3))] + [FO.cue(at_("ten") + 1.2, "棒", 0), FO.cue(at_("ten") + 2.20, "ピッ", 2)] + [FO.cue(at_("hai_ng", x), "牌", -1) for x in (.25, .50, .75)] + [FO.cue(at_("hai") + .20, "ドン", -5), FO.cue(at_("hai") + 1.05, "ブーン", -4), FO.cue(at_("hai") + 3.25, "倒牌", -1), FO.cue(at_("hai") + 3.42, "牌", 1), FO.cue(at_("hai_gi", .5), "牌", -2)]
    c += [FO.cue(at_("jou_ng", x), "牌", -3) for x in (.3, .7)] + [FO.cue(at_("jou_gi") + 2.35, "棒", 0), FO.cue(at_("jou_gi") + 3.9, "めくる", 2), FO.cue(at_("jou") + 1.82, "ポン", 1), FO.cue(at_("matome") + 1.9, "ドン", -6), FO.cue(at_("nokoru") + .20, "鉛筆", -7), FO.cue(at_("deji") + .15, "紙", 4), FO.cue(at_("deji") + .45, "めくる", 3), FO.cue(at_("deji") + DEJI_T, "キラ", 5), FO.cue(at_("deji") + DT1, "ピッ", 3)] + [FO.cue(at_("deji") + DT0 + .12 * j, "タップ", -4) for j in range(META["in_n"] + 1)] + [FO.cue(at_(s) + d, "キラ", -4) for s, d in KIKAI.values()]
    return c
ACTION = ("hensen", "jou_gi", "deji", "op", "te", "han", "han_gi", "zen", "zen_ma", "zen_su", "zen_tu", "ana", "dice", "ten", "hai", "hai_gi", "jou", "matome")

# -*- coding: utf-8 -*-
"""「点棒は、なぜ読める？」の、この動画だけの所（daihon_clip.py が読む）。絵は、家と卓の場面＝tenbo_hito.py・すけた点棒箱の中＝tenbo3d.py・締め＝hitob3d.py の tenbo.owari"""
FUDA = {"gomu": ("100点棒 × 5本 ＝ 500点", 2.10), "iro": ("今は、色で分かる", .55), "zen": ("今は、入れるだけ", .10), "mitsu": ("点棒箱の、中を見る", .20), "yudo": ("電池なしで、動く", .10), "henji": ("番号を、返す", .10), "card": ("改札と、同じ", .10), "dakara": ("ゆれても、汚れても", .10)}
DAN = {"omosa": 0, "omosa_ng": 0, "denki": 1, "denki_ng": 1, "ic": 2}      # 読み方の段（上に、重さ → 電気 → ICチップ を出し続けて、今どれかを光らせる）
KOE = {"harau": (.12, .52)}      # 点棒を受け取る場面: 「もらって、」を、点棒が並ぶ時に合わせる（並ぶ間が、無音にならない）
SUBY = {"harau": 610, "top": "上"}
borrow("clip_hai.py", {"nyu_"}); NYU = (.82, .105)      # 終わりは、牌の動画と同じ形（表示の数字が光る → 同じ数字がスマホに入る）
def dan(im, n, ng, u):
    x = 540 - 838 / 2
    for i, (t, w) in enumerate((("重さ", 210), ("電気", 210), ("ICチップ", 330))):
        on = i == n; q = ease(u / .16) if on else 1; c = (OR if ng else GR) if on else (24, 44, 52); plate(im, x + w / 2, 352, w, 92 + (int(10 * q) if on else 0), c, 255 if on else 205, 20); ctext(im, x + w / 2, 350, t, 56 if on else 48, (*WHITE, 255 if on else 120)); x += w
        if i < 2: ctext(im, x + 22, 350, "→", 40, (*WHITE, 230)); x += 44
def suuji(im, A, k, tx, u, dy=0):
    """点棒のすぐ横に、点数の札"""
    if u <= 0 or k not in A.get("pt", {}): return
    x, y = A["pt"][k]; z = 74 + 26 * math.exp(-9 * u) * math.cos(16 * u); plate(im, x * W, y * H + dy, tw(tx, 74) + 60, 104, (18, 52, 59), 245, 20); ctext(im, x * W, y * H + dy - 2, tx, int(z), WHITE)
def OVER(im, k, u, d, A, s):
    if k == "op" and u < 1.62: title(im, "点棒は、なぜ読める？", u + .4, WHITE, 84, 352, INK)      # このあと、カメラが動いて顔が題の高さへ来る
    if k == "op": bubble(im, (.285, .50), "はい、1,500点！", u - .10, 62, -150, till=1.25)
    if k in FUDA: title(im, FUDA[k][0], u - FUDA[k][1], GR, 80, 800 if k == "gomu" else 352)      # 輪ゴムの場面は、上に相手の顔があるので、束の上に出す
    if k in DAN: dan(im, DAN[k], k.endswith("_ng"), u if not k.endswith("_ng") else 9)
    if k == "ten8": suuji(im, A, "v1000", "1,000点", u - .95, -70); suuji(im, A, "v100", "100点", u - 2.55, -70)
    if k == "iro": suuji(im, A, "v500", "500点", u - 2.02, -70)
    if k == "henji": bubble(im, (.40, .43), "はい、0417番！", u - .12, 62, -150, till=.75)      # いちばん上の棒が返事をしている間だけ
    if k == "harau":
        for i_, (v, T_) in enumerate(((5000, (1.19,)), (1000, (1.33, 1.47, 1.61)))):      # もらった点棒の本数
            n = sum(u >= x for x in T_)
            if n and "pt" in A: x, y = A["pt"][f"narabi{v}"]; x0 = max(x_ for x_ in T_ if u >= x_); cx = W * .5 + (-1 if i_ == 0 else 1) * 150; cy = y * H - 74; ImageDraw.Draw(im).line((cx + max(-100, min(100, x * W - cx)), cy + 28, x * W, y * H - 8), fill=(18, 52, 59, 255), width=5); plate(im, cx, cy, tw("5,000点×1", 38) + 26, 58, (18, 52, 59), 240, 14); ctext(im, cx, cy - 2, f"{v:,}点×{n}", int(38 + 8 * math.exp(-9 * (u - x0))), WHITE)
    if k == "top": title(im, "+8,000点", u - 1.0, (184, 134, 11), 96, 1420)
    if k == "nyu": nyu_(im, u, A)
    return False
def CUES():
    c = [FO.cue(at_("op") + .30, "棒", -1), FO.cue(at_("op") + 1.72, "棒", 0)] + [FO.cue(at_("gomu") + .38 + .30 * i, "棒", -2) for i in range(5)] + [FO.cue(at_("gomu") + 2.20, "ポン", 1), FO.cue(at_("hako") + 1.50, "棒", 1), FO.cue(at_("hako") + 1.62, "置く", -2)]
    c += [FO.cue(at_("ten8") + .30, "棒", -2), FO.cue(at_("ten8") + 1.80, "棒", -2)] + [FO.cue(at_("iro") + .38 + .085 * i, "ピッ", -8) for i in range(7)] + [FO.cue(at_("iro") + 1.45, "ポン", 2), FO.cue(at_("iro") + 1.80, "キラ", -1)] + [FO.cue(at_("zen") + a, "棒", -1) for a in (.85, 1.25, 1.65)] + [FO.cue(at_("mitsu") + .30, "ブーン", -3)]
    for k in ("omosa", "denki", "ic"): c += [FO.cue(at_(k) + t0 + .30, "棒" if k != "omosa" or i else "ドン", g) for i, (t0, g) in enumerate(((.12, -6), (.46, -5), (.80, -4)) if k == "omosa" else ((.12, -1), (.46, -2), (.80, -4)))]
    c += [FO.cue(at_("omosa_ng") + x, "ドン", -4) for x in (.10, .72, 1.34)] + [FO.cue(at_("denki") + .46, "ビリ", -3), FO.cue(at_("denki_ng") + 1.15, "棒", -2), FO.cue(at_("denki_ng") + 1.45, "ブッ", -4)] + [FO.cue(at_("ic") + t0 + .38, "ピッ", -1) for t0 in (.12, .46, .80)] + [FO.cue(at_("yudo") + .60, "ブーン", -2), FO.cue(at_("yudo", .56), "キラ", -1)]
    c += [FO.cue(at_("henji") + .62 * i + .06, "ピッ", 0) for i in range(3)] + [FO.cue(at_("henji") + 2.10, "ドン", -5), FO.cue(at_("card", .46), "ピッ", 2), FO.cue(at_("dakara") + .55, "ドン", -2)]
    c += [FO.cue(at_("harau") + x, "棒", -2) for x in (1.17, 1.31, 1.45, 1.59)] + [FO.cue(at_("top") + .60 + .085 * i, "棒", -3) for i in range(4)] + [FO.cue(at_("top") + 1.65, "キラ", 0), FO.cue(at_("nyu") + 2.02, "ピッ", 0)] + [FO.cue(at_("nyu") + NYU[0] + NYU[1] * i, "タップ", -4) for i in range(META["in_n"])]
    return c
ACTION = ("op", "gomu", "hako", "iro", "zen", "mitsu", "omosa", "omosa_ng", "denki", "denki_ng", "ic", "yudo", "henji", "dakara", "harau", "top", "nyu")

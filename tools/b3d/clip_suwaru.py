# -*- coding: utf-8 -*-
"""「席に座ったら、まず何をする？」の、この動画だけの所（daihon_clip.py が読む）。絵は suwaru_hito.py（hitoire.py --video suwaru）。
**上に、進み具合の表は出さない**（2027-01-01 ユーザーの指定）。今していることの名前だけを、場面ごとに1つ出す。
3Dの中の物を指す札と、数字の丸（出目の足し算・仮の親・17枚・王牌の1〜7 など）は、コマの .json の _moji（場所・大きさ・出る割合）を読んで、ここで、くっきりした字で描く"""
FUDA = {"ie": ("友達の家", 1.40), "maze": ("1　混ぜる", .10), "tsumu": ("2　積む", .10), "kari": ("3　仮の親", .10), "oya": ("4　本当の親", .10), "mark": ("起家（チーチャ）", .95), "kiru": ("5　切る場所", .10), "wan": ("王牌（ワンパイ）", .70), "dora": ("6　ドラをめくる", .10), "rin": ("嶺上牌（リンシャンハイ）", .30),
        "kubaru": ("7　配牌", .10), "mata": ("半荘（ハンチャン）", 1.10), "tenbo": ("25,000点の例", .10), "jan": ("雀荘", 1.12), "shin": ("新しい雀荘", 1.52), "rure": ("親は、自分", 2.50)}      # 上に出す札と、出す秒
NOTE.pop("tenbo", None); BUB = {("oya", 0): (9, 0, 60), ("nose", 0): (9, 0, 60)}
def mojis(im, A):
    """3Dの中の物を指す札と、数字の丸。マットの色にとけない、濃い地に白いふち"""
    for kd, tx, x, y, r, q, c in A.get("_moji") or ():
        px, py, r_ = x * W, y * H, r * W * q; col = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        if not (0 < px < W and 0 < py < H) or r_ < 8: continue
        if kd == "maru": dr = ImageDraw.Draw(im); r_ = max(r_, 25 * min(1, q)); dr.ellipse((px - r_ * 1.13, py - r_ * 1.13, px + r_ * 1.13, py + r_ * 1.13), fill=WHITE); dr.ellipse((px - r_, py - r_, px + r_, py + r_), fill=(*col, 255)); z = int(r_ * (1.25 if len(tx) < 2 else 1.05)); ctext(im, px, py - 1, tx, z, WHITE, chk=False) if z > 9 else None
        else:
            z = int(max(44, min(104, r_ * 1.0)) * min(1, q) if q < 1 else max(44, min(104, r_))); e = tw(tx, z) / 2 + z * .42; px = min(max(px, SAFE[0] + e), SAFE[2] - e)
            if z > 9: plate(im, px, py, 2 * e, z * 1.46, INK, 240, int(z * .28)); ctext(im, px, py - 2, tx, z, (*col, 255))
borrow("hen_kit.py", {"temae"}); borrow("clip_shukei.py", {"kakudai"}); ME = (268, 390)      # マイページの、平均着順・通算スコア・トップ率の帯（アプリの px）
NANA_ = ("混ぜる", "積む", "仮の親", "本当の親", "切る場所", "ドラ", "配牌")
def tsuchi(im, na, tx, u, y, till):
    """スマホの通知: 友達からの「1人足りない！」。上から、すっと下りてくる"""
    q = ease(u / .22) * (1 - ease((u - .25 - till) / .15))
    if q <= .02: return
    w, h = 800, 168; y = y - 60 * (1 - q); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((W / 2 - w / 2, y - h / 2 + 12, W / 2 + w / 2, y + h / 2 + 12), 44, fill=(0, 0, 0, int(110 * q))); im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(14))); plate(im, W / 2, y, w, h, WHITE, int(250 * q), 44); d = ImageDraw.Draw(im); x = W / 2 - w / 2 + 88; d.ellipse((x - 54, y - 54, x + 54, y + 54), fill=(112, 72, 168, int(255 * q))); ctext(im, x, y - 3, na[0], 56, (*WHITE, int(255 * q))); ctext(im, x + 84 + tw(na, 42) / 2, y - 36, na, 42, (*INK, int(255 * q))); ctext(im, W / 2 + w / 2 - 66, y - 38, "今", 34, (110, 118, 122, int(255 * q))); ctext(im, x + 84 + tw(tx, 44) / 2, y + 32, tx, 44, (*INK, int(255 * q)))
def nanatsu(im, u):
    """卓の上に、1〜7の手順が、順にならぶ（始まりだけ）"""
    for i, n in enumerate(NANA_):
        q = ease((u - .09 * i) / .16)
        if q <= .02: continue
        c = i % 2; x, y = (335, 735)[c] + (200 if i == 6 else 0), 870 + 112 * (i // 2); z = 1 + .25 * math.exp(-8 * max(0, u - .09 * i)); e = 176; plate(im, x, y, 2 * e, 98, WHITE, int(246 * q), 49); d = ImageDraw.Draw(im); r = 38 * z; d.ellipse((x - e + 50 - r, y - r, x - e + 50 + r, y + r), fill=OR); ctext(im, x - e + 50, y - 2, str(i + 1), int(52 * z), WHITE); ctext(im, x + 40, y - 2, n, 52, INK)
SITA = {"ie", "oya"}      # 向かいの人の顔が上に写る場面は、札を、卓の下（字幕の上）へ
KESU = {"maze": 1.06, "oya": 2.0, "rin": 1.84}      # 札を消す秒
def OVER(im, k, u, d, A, s):
    mojis(im, A); S_ = lambda j: s["say"][j][0] - s["t"][0]
    if k == "op":      # 動画の題は、1コマ目から（短い言葉＋数）
        title(im, "急に麻雀に呼ばれた人が", u + .4, WHITE, 58, 322, INK); title(im, "やること 7つ", u + .4, OR, 82, 470); tsuchi(im, "れん", "1人足りない！今から来れる？", u + .25, 1060, S_(2) - .15); nanatsu(im, u - S_(2) - .05)
    if k in FUDA and u < KESU.get(k, 99): title(im, FUDA[k][0], u - FUDA[k][1], GR, 58 if k in SITA or len(FUDA[k][0]) > 11 else 68, 1240 if k in SITA else 340)
    if k == "owari": u < S_(1) - .05 and title(im, "アガリ", u - .36, OR, 84, 340); u > S_(1) and title(im, "引く牌が、もうない", u - S_(1) - .15, GR, 68, 340)
    if k == "nokoru": bubble(im, (.50, .40), "まかせて！", u - S_(1) - .25, 66, -90)
    if k == "kiroku_": n = META["in_n"]; j = int((u - .55) / .13); temae(im, "in_pick4" if j < 0 else f"in_t{j:02d}" if j < n else "in_filled" if u < d - .75 else "rank", u, .05, 480, None, 800)
    if k == "jibun_": temae(im, "rank" if u < S_(1) - .05 else "me0", u, -9, 480, None, 800); ME and kakudai(im, "me0", ME[0], ME[1], 800, ease((u - S_(2) - .05) / .2))
    if k == "nose": bubble(im, (.50, .33), "落ちる、落ちる！", u - .62, 62, -104, till=1.05)
    if k == "oya": bubble(im, (.15, .685), "え、ぼく！？", u - S_(3) - .55, 54, -60)
    return False
def CUES():
    V = lambda k, j=0, x=0.0: K[k]["say"][j][0] + x; T_ = lambda k, x: at_(k) + x; c = [FO.cue(T_("op", x), "倒牌", -7) for x in (.05, 1.3)] + [FO.cue(V("op", 2, .05 + .09 * i), "牌", -2) for i in range(7)]
    c += [FO.cue(V("ie", 1, .1), "布", 0), FO.cue(V("ie", 2, .22), "ドン", -6), FO.cue(T_("dasu", .32), "倒牌", 0), FO.cue(T_("dasu", .75), "倒牌", -2)] + [FO.cue(T_("maze", x), "牌", -4) for x in (.20, .50)] + [FO.cue(V("maze", 0, 1.0), "倒牌", -3)]
    c += [FO.cue(V("tsumu", 1, .30), "牌", 0), FO.cue(at_("tsumu", 1) - .28, "牌", 0), FO.cue(V("nose", 2, -.25), "牌", 3), FO.cue(V("nose", 2, .1), "牌", -2)] + [FO.cue(T_(k, x), "牌", g) for k in ("kari", "oya", "kiru") for x, g in ((.22, -3), (.48, -7))]
    c += [FO.cue(V("kari", 1, .12 + .232 * i), "ピッ", -8) for i in range(6)] + [FO.cue(V("oya", 1, .05 + .17 * i), "ピッ", -8) for i in range(8)] + [FO.cue(V("oya", 3, .44), "ポン", -2), FO.cue(T_("mark", .95), "置く", 2)] + [FO.cue(V("kiru", 1, .05 + .172 * i), "ピッ", -9) for i in range(0, 9, 2)] + [FO.cue(V("kiru", 2, .6), "牌", 1), FO.cue(V("wan", 1), "ピッ", -6), FO.cue(V("dora", 1, .05), "牌", 2), FO.cue(V("rin", 2, -.34), "牌", -2), FO.cue(V("rin", 2, .62), "牌", 1)]
    c += [FO.cue(T_("kubaru", .32 + .17 * i), "牌", -4) for i in range(4)] + [FO.cue(T_("kubaru", 1.1 + .11 * i), "牌", -7) for i in range(4)] + [FO.cue(V("chon", 1, x), "牌", 2) for x in (.04, .38)] + [FO.cue(V("chon", 2, x), "牌", -4) for x in (.04, .30, .56)] + [FO.cue(V("start", 1, -.14), "牌", 2), FO.cue(V("start", 1, .5), "牌", -4)]
    c += [FO.cue(T_("meguru", x), "牌", -3) for x in (.42, .9)] + [FO.cue(V("meguru", 1, .25 + .60 * i), "牌", -5) for i in range(4)] + [FO.cue(T_("owari", .42), "倒牌", 1), FO.cue(T_("mata", .05), "倒牌", -4)] + [FO.cue(V("mata", 1, .15 + .24 * i), "置く", -9) for i in range(0, 8, 2)] + [FO.cue(T_("tenbo", .16 + .22 * i), "棒", -3) for i in range(5)]
    c += [FO.cue(V("jan", 1, .1), "ブーン", 0), FO.cue(V("jan", 1, .8), "置く", -2), FO.cue(V("jan_dice", 1, .22), "ピッ", -2), FO.cue(V("jan_dice", 1, .40), "牌", -5), FO.cue(V("jan_dice", 1, .8), "牌", -9), FO.cue(T_("jan_next", .10), "倒牌", 0), FO.cue(V("jan_next", 1, .36), "ピッ", -2), FO.cue(V("jan_next", 2, .1), "ブーン", 0), FO.cue(T_("jan_zuru", .08), "倒牌", -6)]
    c += [FO.cue(T_("jan_ten", .30 + .36 * i), "棒", -3) for i in range(4)] + [FO.cue(T_("shin", .45), "ブーン", 0), FO.cue(T_("shin", 1.2), "牌", -2), FO.cue(V("shin", 1, .8), "牌", 0), FO.cue(T_("rure", .94), "ピッ", 0)] + [FO.cue(V("rure", 1, x), "ピッ", -8) for x in (.15, .38, .62)] + [FO.cue(V("rure", 2, .18), "ポン", -2), FO.cue(T_("hiku", .30), "牌", -3), FO.cue(V("hiku", 1, .42), "牌", 2), FO.cue(V("ic", 1), "ピッ", -4), FO.cue(V("ic", 3, .12), "棒", 0), FO.cue(V("ic", 3, .5), "棒", -3)]
    return c + [FO.cue(T_("kazu", .1), "置く", -2), FO.cue(V("kazu", 1, .05), "置く", -2), FO.cue(V("kazu", 1, .72), "置く", -1), FO.cue(V("nokoru", 1, .25), "ポン", -2)] + [FO.cue(T_("kiroku_", .55 + .13 * i), "タップ", -4) for i in range(META["in_n"])] + [FO.cue(at_("kiroku_", 1) - .75, "ピッ", 2), FO.cue(V("jibun_", 1, -.05), "めくる", 2), FO.cue(V("jibun_", 2, .05), "ポン", 0)]
ACTION = ("op", "ie", "dasu", "maze", "tsumu", "nose", "kari", "oya", "mark", "kiru", "wan", "dora", "rin", "kubaru", "chon", "start", "meguru", "owari", "mata", "jan", "jan_dice", "jan_next", "jan_zuru", "jan_ten", "shin", "rure", "hiku", "ic", "kazu", "nokoru", "kiroku_", "jibun_")

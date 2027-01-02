# -*- coding: utf-8 -*-
"""「捨て牌の向きには、気をつけろ」（中ビームと白バリア）の、この動画だけの所（daihon_clip.py が読む）。絵は beam_hito.py。アプリの画面は、8番（tabi）と同じ物
8つの場合は、番号1つ＋短い名前を上に出すだけ（カードの表は出さない）。答えは、向かいの人の点数（25,000 のまま）と字幕で分かる"""
S_ = lambda k, j: K[k]["say"][j][0] - K[k]["t"][0]
SUBY = {"deji": "上"}; BUB = {(k, 0): (9, 0, 60) for k in ("op", "bar_ng", "c1", "c2", "c4", "c5", "c7", "ton", "nishi")}; borrow("hen_kit.py", {"temae"}); MIZU, AKA, KIN = (20, 104, 140), (176, 32, 36), (150, 98, 10)
NANI = {"c1": (1, "3回で終わった"), "c2": (2, "ポンされた"), "c3": (3, "先に切った白"), "c4": (4, "撃たれてから白"), "c5": (5, "手の中の白"), "c6": (6, "となりの人の白"), "c7": (7, "リーチの中"), "c7_kotae": (7, "リーチの中"), "c8_ng": (8, "もらえる時は？")}
def mojis(im, A):
    """3Dの中の物を指す札（場所・大きさ・出る割合は、コマの .json の _moji）"""
    for kd, tx, x, y, r, q, c in A.get("_moji") or ():
        px, py = x * W, y * H; col = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)); z = int(max(40 if kd == "nuki" else 46, min(150, r * W)) * min(1.15, max(.3, q)))
        if kd == "maru": R_ = r * W * (1.5 - .5 * min(1, q)); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((px - R_, py - R_ * .78, px + R_, py + R_ * .78), outline=(*col, int(255 * min(1, q))), width=11); im.alpha_composite(ov); continue
        if kd == "nuki": ctext(im, px, py - 2, tx, z, (*col, 255)); continue
        e = tw(tx, z) / 2 + z * .42; px = min(max(px, SAFE[0] + e), SAFE[2] - e); plate(im, px, py, 2 * e, z * 1.46, OR if kd == "oita" else (28, 30, 34) if kd == "ten" else INK, 245, int(z * .28)); ctext(im, px, py - 2, tx, z, (*col, 255))
def bango(im, n, s, u, c=GR):
    q = ease(u / .18) if u < 9 else 1; z = 1 + .35 * math.exp(-9 * u); t = 66; w = tw(s, t); x0 = W / 2 - (w + 170) / 2; r = 66 * z * q
    if q <= 0: return
    plate(im, W / 2 + 50, 372, w + 130, 112, c, int(245 * q), 22); ctext(im, x0 + 148 + w / 2, 370, s, t, (*WHITE, int(255 * q))); d = ImageDraw.Draw(im); d.ellipse((x0 + 48 - r - 7, 372 - r - 7, x0 + 48 + r + 7, 372 + r + 7), fill=WHITE); d.ellipse((x0 + 48 - r, 372 - r, x0 + 48 + r, 372 + r), fill=(231, 86, 32)); ctext(im, x0 + 48, 369, str(n), max(12, int(96 * z * q)), WHITE, chk=False)
def fuda(im, x, y, tx, q, c=INK, z=58):
    if q > .02: e = tw(tx, z) / 2 + 30; plate(im, x, y, 2 * e, z + 44, c, int(245 * q), 18); ctext(im, x, y - 2, tx, z, (*WHITE, int(255 * q)))
def OVER(im, k, u, d, A, s):
    mojis(im, A); C, B = A.get("C"), A.get("B"); mae = (.27, .70)
    if k == "op": daimei(im, "初心者必見！捨て牌の向きには", "気をつけろ", "気をつけろ", u, y=290, z=124, till=2.05); bubble(im, C, "えー！？", u - 2.25, 70, -150)
    if k in NANI: n, tx = NANI[k]; bango(im, n, tx, 9 if k == "c7_kotae" else u, (150, 52, 16) if k == "c8_ng" else GR)
    if k == "tate": title(im, "中ビーム", u - S_(k, 2), AKA, 112, 380)
    if k == "bar_ng": title(im, "白バリア", u - S_(k, 1), MIZU, 112, 380)
    if k == "ton": title(im, "東ビーム", u - S_(k, 1), KIN, 112, 380)
    if k == "nishi": title(im, "西バリア", u - S_(k, 1), KIN, 112, 380)
    if k == "c1": bubble(im, mae, "あと1枚…", u - .35, 62, -120, till=S_(k, 2) - .5)
    if k == "c2": bubble(im, B, "ポン！", u - S_(k, 1) + .05, 78, -150, till=1.1)
    if k == "c4": bubble(im, C, "白バリア！", u - S_(k, 1) - .62, 62, -128, till=1.2)
    if k == "c5": bubble(im, C, "持ってるのに！", u - S_(k, 2) - .50, 54, -132, till=1.1)
    if k == "c7": bubble(im, B, "こっち！？", u - S_(k, 3) - .22, 60, -130)
    if k == "c8_ng": a = S_(k, 2); fuda(im, 318, 520, "4回目で、すぐ", ease((u - a) / .18), (23, 112, 131), 54); fuda(im, 772, 520, "流局した時", ease((u - a - .30) / .18), (150, 98, 10), 54)
    if k == "c7_kotae": fuda(im, W / 2, 506, "自分に向いた時も、0回", ease((u - S_(k, 2) - .30) / .18), INK, 50)
    if k == "mittsu": [fuda(im, W / 2, 372, tx, ease((u - S_(k, j) - .15) / .18), (23, 112, 131), 66) for j, tx in enumerate(("すぐ ／ 流局した時", "8,000点 ／ 12,000点", "4回目の前 ／ あとでも")) if u >= S_(k, j) + .15 and (j == 2 or u < S_(k, j + 1) + .15)]
    if k == "deji": temae(im, "in_filled" if u < 1.05 else "rank", u, .10, 340, None, 1120)
    return False
def CUES():
    a = lambda k, x: at_(k) + x; F = lambda k, x, n, g=0: FO.cue(a(k, x), n, g); D_ = lambda k: K[k]["t"][1] - K[k]["t"][0]; b = lambda k, x, g=0: [F(k, x, "シュー", g - 1), F(k, x + .12, "ドン", g - 3)]      # ビーム＝布のような風＋低いトン（高い金属音は使わない）
    c = [F("op", .26, "牌", 4)] + b("op", .50, -6) + b("op", 1.22, -5) + b("op", 2.02, -5) + [F("op", 2.30, "布", -4)] + [F("deru", .55, "めくる", 0)] + b("deru", S_("deru", 1) + .42, -3) + [F("tate", S_("tate", 1) - .35, "シュー", -4)] + [F("local", x, "牌", 3) for x in (.14, .38, .62, .86)] + b("local", .89, -4)
    c += [F("yon_ng", .05, "紙", 0), F("yon_ng", S_("yon_ng", 1), "キラ", -3)] + [F("kaku", .15 + .16 * i, "めくる", -7) for i in range(9)] + [F("kaku", S_("kaku", 1) + .45, "キラ", 1), F("bar_ng", .55, "置く", 3), F("bar_ng", S_("bar_ng", 1) - .25, "キラ", -4)] + b("bar_ng", S_("bar_ng", 1) + .48, -6) + [F("nana", .05, "布", -2)]
    c += [F("c1", S_("c1", 2) - .05, "布", -2), F("c2", .18, "シュー", -4), F("c2", S_("c2", 1), "ポン", 1), F("c2", S_("c2", 1) + .28, "牌", 2), F("c3", S_("c3", 1) + .28, "牌", 0)] + b("c3", S_("c3", 1) + .78, -2) + [F("c4", .22, "シュー", -2), F("c4", S_("c4", 1) + .60, "牌", -2), F("c4", S_("c4", 1) + .95, "ドン", -8)]
    c += [F("c5", S_("c5", 1) - .5 + .506 * i, "置く", -7) for i in range(3)] + b("c5", S_("c5", 2) + .18, -1) + [F("c6", S_("c6", 1), "キラ", -4)] + b("c6", S_("c6", 1) + .55, -1) + [F("c7", .30, "牌", 2), F("c7", .50, "棒", -3)] + b("c7", S_("c7", 3), 0) + [F("c7_kotae", S_("c7_kotae", 2), "ピッ", -5), F("c8_ng", .10, "シュー", -2)]
    c += [F("kimeru", .25 + .22 * i, "紙", -2) for i in range(3)] + [F("mittsu", S_("mittsu", i) + .35, "ピッ", -5) for i in range(3)] + [F("ton", .26 + .24 * i, "牌", 0) for i in range(4)] + b("ton", S_("ton", 1), 3) + [F("nishi", .55, "牌", 3), F("nishi", S_("nishi", 1) - .20, "キラ", -5)] + b("nishi", S_("nishi", 1) + .42, -7) + [F("mana", .6, "牌", -2), F("mana", S_("mana", 2) + .25, "めくる", -3)]
    return c + [F("modoru", .31 + .16 * i, "牌", -3) for i in range(5)] + [F("modoru", S_("modoru", 2) + .2, "棒", 0), F("deji", .12, "布", -3), F("deji", 1.05, "ポン", 0)]
ACTION = tuple(k for k in K if k != "ap_end")

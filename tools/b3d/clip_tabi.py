# -*- coding: utf-8 -*-
"""「麻雀が日本に来るまで」の、この動画だけの所（daihon_clip.py が読む）。絵は tabi3d.py（物）と tabi_hito.py（人）。
**上に、左から埋まる駅の表は出さない**（2027-01-01 ユーザーの指定）。旅の道すじは、地球の場面（chizu）で見せる。札は、絵の中の物を指す時と、読みや年がいる時だけ。字幕と同じ言葉は、同時に出さない"""
NOTEAT["akari"] = K["akari"]["say"][4][0] - K["akari"]["t"][0]      # 「1937年ごろ」は、約2,000軒と同時に
BUB = {("cafe", 0): (9, 0, 60), ("ima", 0): (9, 0, 60)}      # ふきだしは、下の OVER で、話す人の上に出す
S_ = lambda k, j: K[k]["say"][j][0] - K[k]["t"][0]
def fd(im, x, y, tx, q, col=INK, z=56, ink=WHITE):
    """物を指す札（白いふち）"""
    if q > .02: e = tw(tx, z) / 2 + 28; x = min(max(x, SAFE[0] + e), SAFE[2] - e); plate(im, x, y, 2 * e, z + 40, col, int(245 * q), 16); ctext(im, x, y - 2, tx, z, (*ink, int(255 * q)))
def ue(im, tx, u, a, b=99, y=400, z=60, col=INK): fd(im, W / 2, y, tx, ease((u - a) / .22) * (1 - ease((u - b) / .18)), col, z)
def OVER(im, k, u, d, A, s):
    F = A.get("fuda3d") or {}
    if k == "op": q = 1 - ease((u - .92) / .16); q > .02 and (plate(im, W / 2, 366, tw("麻雀が日本に来るまで", 82) + 76, 142, GR, int(245 * q), 20), ctext(im, W / 2, 364, "麻雀が日本に来るまで", 82, (*WHITE, int(255 * q))))      # 動画の題は、1コマ目から
    if k == "umi": ue(im, "1909年ごろ・中国", u, S_(k, 1), S_(k, 3) - .1)
    if k == "chizu":
        for tx, (x, y, a) in F.items(): fd(im, x * W, y * H, tx.strip("\u200b"), a, OR if "樺太" in tx else INK, 50)
    if k == "yuki": ue(im, "樺太（からふと）", u, .10)
    if k == "cafe":
        ue(im, "1920年代・東京", u, S_(k, 1) + .3, S_(k, 3) - .25); h = A.get("G")
        if h: bubble(im, h, "ポンって、何だ？", u - S_(k, 3), 62, -190, till=S_(k, 4) - S_(k, 3) - .12)
    if k == "machi":
        p = S_(k, 2) + .42; e = S_(k, 3) - .16
        for tx, (x, y, a) in F.items(): c = "チー" in tx; on = c and u > p; fd(im, x * W, y * H, "チーが取る" if on else tx.strip("\u200b"), a, OR if on else INK, 54)
        ue(im, "今のルールは、ポンが先", u, p + .10, e, 420, 56)
    if k == "riichi":
        for tx, (x, y, a) in F.items(): fd(im, x * W, y * H, tx.strip("\u200b"), a, INK, 52)
    if k == "ima": bubble(im, (.50, .36), "ツモ！", u - S_(k, 2) - .28, 84, -150)
    return False
def CUES():
    a = lambda k, x: at_(k) + x; c = [FO.cue(a("op", .05), "牌"), FO.cue(a("op", .90), "置く", 1), FO.cue(a("op", 1.45), "布", 2), FO.cue(a("mawaru", .30), "めくる", 0), FO.cue(a("fuda", .35), "紙", 2), FO.cue(a("fuda", S_("fuda", 2)), "めくる", -4), FO.cue(a("zeni", .55), "牌", -4), FO.cue(a("zeni", S_("zeni", 1) + .2), "棒", -4)]
    c += [FO.cue(a("hone", S_("hone", 1) + .42), "牌", 5)] + [FO.cue(a("hone", S_("hone", 2) + .10 + .13 * j), "牌", -3) for j in (0, 2)] + [FO.cue(a("umi", S_("umi", 3) + .80), "置く", 2), FO.cue(a("chizu", .05), "布", 0), FO.cue(a("yuki", S_("yuki", 1)), "牌", -4), FO.cue(a("america", .10), "ブーン", -4), FO.cue(a("america", 1.3), "倒牌", -3)]
    c += [FO.cue(a("cafe", .58), "牌", -2), FO.cue(a("cafe", S_("cafe", 4)), "めくる", -2), FO.cue(a("machi", .55), "牌", 2), FO.cue(a("machi", S_("machi", 1)), "牌", -2), FO.cue(a("machi", S_("machi", 2) + .42), "牌", 3), FO.cue(a("machi", S_("machi", 3) + .25), "倒牌", -4), FO.cue(a("akari", S_("akari", 2)), "ピッ", -6), FO.cue(a("akari", S_("akari", 3) + .1), "キラ", -2)]      # 灯りが消える場面は、音を足さない
    c += [FO.cue(a("riichi", .45), "牌", 2), FO.cue(a("riichi", .78), "棒"), FO.cue(a("riichi", S_("riichi", 1) + .6), "牌", 1), FO.cue(a("kotatsu", .70), "布"), FO.cue(a("kotatsu", S_("kotatsu", 2) + .05), "ドン", -4), FO.cue(a("kotatsu", S_("kotatsu", 2) + .5), "倒牌", -4), FO.cue(a("ima", 1.42), "牌", 3), FO.cue(a("ima", 1.85), "倒牌", 2)]; return c
ACTION = ("op", "mawaru", "fuda", "zeni", "hone", "umi", "chizu", "yuki", "america", "cafe", "machi", "akari", "kieru", "riichi", "kotatsu", "ima")

# -*- coding: utf-8 -*-
"""「牌の絵の、正体」の、この動画だけの所（daihon_clip.py が読む）。絵は yurai3d.py（締めは、ほかの動画と共通）。**上に、札や表は置かない**（2027-01-01 ユーザーの指定。話の進みは、マットの上の牌そのもので見せる）。題は、始めの2秒だけ"""
borrow("hen_kit.py", {"sageru", "temae"}); borrow("clip_shukei.py", {"kakudai"}); SAYT = lambda k, tx: next(x[0] for x in K[k]["say"] if tx in x[2]) - K[k]["t"][0]
JUN = [(r, i) for i in range(9) for r in range(4) if not (r == 2 and i == 8) and not (r == 3 and i in (2, 6, 7, 8))]      # 画面で、もう取れている31枚（4つの列が、左から順に育つ）
def clx(n):
    """コレクションの画面を、牌が n 枚そろった時の姿にする（n が小数なら、最後の1枚が、上から入るとちゅう）"""
    m = int(n); f = n - m; o = screen("clx0"); im = o.copy(); g = ImageDraw.Draw(im); have = {q: 1.0 for q in JUN[:m]}; f > .02 and m < len(JUN) and have.update({JUN[m]: f})
    for r, top in enumerate((745, 940, 1135, 1330)):
        for i in range(9):
            if (r, i) not in JUN: continue
            q = have.get((r, i), 0); x = 36 + 79.2 * i; b = (int(x), top - (14 if (r, i) == (1, 8) else 2), int(min(x + 76, 752)), top + 102)
            if q >= 1: continue
            pai = o.crop(b); g.rectangle(b, fill=(197, 226, 215)); g.rounded_rectangle((x + 4, top + 12, x + 68, top + 92), 14, fill=(176, 211, 198))
            if (r, i) == (1, 8): g.rectangle((b[0], b[1], b[2], top - 8), fill=im.getpixel((600, top - 20)))
            if q > 0: im.paste(pai, (b[0], b[1] - int(46 * (1 - q) ** 2)), Image.new("L", pai.size, int(255 * min(1, q * 2))))
        c = sum(1 for z in have if z[0] == r); y = top - 40; g.rectangle((640, y - 22, 745, y + 20), fill=im.getpixel((600, y))); g.text((738, y), f"{c} / {(9, 9, 9, 7)[r]}", font=font(28, 700), fill=(24, 110, 130) if c == 9 else (74, 104, 98), anchor="rm")
    g.rectangle((560, 185, 651, 243), fill=(255, 255, 255)); g.text((650, 236), str(len(have) + 2), font=font(58), fill=(24, 110, 130), anchor="rs"); return im
T_CLX = lambda k, u: (8 + 16 * min(1, max(0, (u - SAYT("atume", "打てば") - .15) / max(.1, K["atume"]["t"][1] - K["atume"]["t"][0] - SAYT("atume", "打てば") - .15))) if k == "atume" else 24 + 7 * min(1, max(0, u / 1.3)))
def OVER(im, k, u, d, A, s):
    if k == "mushi": sageru(im, int(64 - 34 * ease((u - 2.2) / .6)))      # 見出しが、牌の上にかからないように
    if k == "wake": sageru(im, -84)      # 牌の下が、字幕にかくれないように、絵を上げる
    if k == "op" and u < 2.05: title(im, "牌の絵の、正体", u + .4, WHITE, 96, 372, INK)      # 動画の題は、1コマ目から
    if k == "san" and u < 2.25: return True      # 「1枚・100枚・1万枚」は、マットの上の字で読ませる（同じ言葉を、字幕で重ねない）
    if k in ("mukasi", "mushi", "ryu", "chizu"): title(im, {"mukasi": "昔の中国の牌", "mushi": "昔の中国の牌　虫の一索"}.get(k, "昔の中国の牌　龍と鳳"), u - (.55 if k == "mukasi" else .15 if k in ("mushi", "ryu") else -1), (96, 66, 40), 84 if k == "mukasi" else 60, 372)      # 今の牌の話と、分ける
    if k == "chun": title(im, "中（ちゅん）", u - SAYT("chun", "まん中") + .1, GR, 76, 360)
    if k == "hatu": title(im, "發財＝お金持ちになる", u - .10, GR, 64, 360) if u < SAYT("hatu", "お正月") - .25 else None
    if k == "haku": title(im, "白（はく）", u - .10, GR, 76, 360)
    if k in ("atume", "tamaru"):      # 打つほど、牌が1枚ずつ増える（2027-01-02 ユーザーの指定「やればやるほど牌をコレクションできて、楽しく対局記録をつけられる」）
        p = clx(T_CLX(k, u)); a = k == "atume"; temae(im, p, u if a else 9, .10 if a else .0, 500, None, 800); kakudai(im, p, 296, 628, 810, ease((u - SAYT(k, "打てば") + .05) / .2) if a else 1); title(im, "打つほど、牌が集まる" if a else "楽しく、記録しよう", u - (SAYT(k, "打てば") if a else -1), OR, 72, 352)
    if k == "jaku": sageru(im, 26); title(im, "孔雀（くじゃく）" if u < SAYT(k, "雀にも、麻雀の") - .05 else "雀（すずめ）" if u < SAYT(k, "雀にも、麻雀の") + .62 else "麻雀（まーじゃん）", u - (SAYT(k, "孔雀") if u < SAYT(k, "雀にも、麻雀の") - .05 else -1), GR, 62, 338)
    return False
SUBY = dict(jaku=1440)      # 年の札（台の前の字）をかくさない
NOTEAT = dict(pin=1.0, taba=2.5, wake=.9, mawaru=2.1, mushi=2.6, chun=.4, hatu=2.9, haku=.5, atume=1.9, tamaru=-1, nihon=.5)
def CUES():
    o = lambda k, *L: [FO.cue(at_(k) + t, n, g) for t, n, g in L]; L = [FO.cue(at_("op") + .02 + .13 * i, "牌", -5) for i in range(6)] + o("op", (2.62, "倒牌", -4)) + [FO.cue(at_("narabi") + 1.55 + .42 * i, "牌", -5) for i in range(3)] + o("pin", (.92, "シュー", -7), (1.64, "棒", -3))
    for k, n, g in (("pin9", "棒", -9), ("so9", "棒", -8), ("man9", "置く", -8)): L += [FO.cue(at_(k) + .10 + .135 * i, n, g + .3 * i) for i in range(9)]
    L += o("so", (1.17, "置く", -2)) + o("taba", (.57, "シュー", -5), (2.14, "棒", -3), (3.00, "置く", -5)) + [FO.cue(at_("man") + .22 + .105 * i, "棒", -8) for i in range(10)] + o("man", (2.34, "ドン", -4)) + o("san", (2.80, "牌", 0)) + o("ichi", (.05, "シュー", -7), (1.95, "置く", 0), (2.25, "ブッ", -6)) + o("tori", (.45, "めくる", -3), (2.0, "布", -5), (2.9, "置く", -4)) + o("mawaru", (.3, "布", -7))
    L += o("wake", (2.6, "ビリ", -9), (3.85, "布", -6)) + o("mukasi", (.60, "置く", -5), (.88, "置く", -5), (1.16, "置く", -4)) + o("mushi", (2.85, "シュー", -6), *[(4.15 + .15 * i, "棒", -4) for i in range(5)]) + o("jaku", *[(SAYT("jaku", x) + d_, "牌", g) for x, d_, g in (("孔雀", .02, -3), ("雀にも、麻雀の", .02, -2), ("雀にも、麻雀の", .72, -1))], (SAYT("jaku", "雀の字"), "ポン", 0)) + o("chun", *[(SAYT("chun", "東西南北") + .05 + .22 * i, "牌", -4) for i in range(4)], (SAYT("chun", "まん中"), "牌", 2)) + o("hatu", *[(SAYT("hatu", "お金持ち") + .2 * i, "棒", -6) for i in range(3)], (SAYT("hatu", "お正月") + .1, "布", -4)) + o("haku", (.60, "牌", -5), (SAYT("haku", "なくした") + .44, "牌", 2)) + o("atume", (.12, "シュー", -5), *[(SAYT("atume", "打てば") + .2 + .2 * i, "牌", -6) for i in range(10)]) + o("tamaru", (.28, "めくる", 0), *[(.15 + .2 * i, "牌", -6) for i in range(6)]) + o("ryu", (.35, "めくる", -3), (.80, "めくる", -3), (2.2, "置く", -5)) + o("chizu", (.85, "ピッ", -7), (1.38, "置く", -2)) + o("nihon", (.35, "布", -7), (1.62, "置く", -4), (1.96, "置く", -4), (2.30, "置く", -3)) + o("ima", *[(SAYT("ima", "全部") + .10 * i, "牌", -5) for i in range(5)])
    return L
ACTION = tuple(k_ for k_ in K if k_ != "ap_end")
KOE = {"pin": (.05, .12), "ichi": (.1, .22), "tori": (.05, .22), "nihon": (.05, .12)}      # 声を、絵の動きに合わせて少し後ろへ

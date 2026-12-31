# -*- coding: utf-8 -*-
"""「席に座ったら、まず何をする？」の、この動画だけの所（daihon_clip.py が読む）。絵は suwaru3d.py（人の出る場面と締めは hitob3d.py）。人のいない場面の絵には .json が無いので、ふきだしは場所を決めて出す
3Dの絵の中に出している字（ここでは出さない）: 出目の足し算・仮の親・親・王牌・ドラ表示牌・嶺上牌・4/8/12・14枚/13枚・1周目/2周目・アガリ・引く牌がない・点数の表示"""
FUDA = {"ie": ("1つ目　友達の家", .10), "maze": ("1　混ぜる", .10), "tsumu": ("2　積む", .10), "nose": ("2　積む", .10), "kari": ("3　仮の親", .10), "oya": ("4　本当の親", .10), "mark": ("起家（チーチャ）", .10), "kiru": ("5　切る場所", .10), "wan": ("王牌（ワンパイ）", .10), "dora": ("6　ドラをめくる", .10), "rin": ("嶺上牌（リンシャンハイ）", .10),
        "kubaru": ("7　配牌", .10), "chon": ("7　配牌", .10), "start": ("ゲームスタート", 1.06), "mata": ("半荘（ハンチャン）", 2.0), "tenbo": ("25,000点の例", .10), "jan": ("2つ目　雀荘", .10), "jan_dice": ("サイコロは、ボタン", .10), "jan_ten": ("点数も、出る", .10), "shin": ("3つ目　新しい雀荘", .10), "rure": ("親決めは、光", .10), "ic": ("ICチップ", .80), "kazu": ("7つ → 5つ → 1つ", .10)}      # 上に出す札と、出す秒（声に合わせる）
borrow("hen_kit.py", {"hyou_n", "sageru"}); BUB = {("oya", 0): (9, 0, 60), ("nose", 0): (9, 0, 60)}; HIKI_ = "op ie maze start jan shin hiku mata kari oya kubaru meguru jan_next rure".split(); NAS = ("混ぜる", "積む", "仮の親", "親", "切る所", "ドラ", "配牌"); KI_ = {0: ("maze", 1.9), 1: ("nose", 2.3), 2: ("kari", 2.8), 3: ("oya", 2.3), 4: ("kiru", 2.9), 5: ("dora", 1.4), 6: ("chon", 2.6)}; KJ_ = {0: ("jan", 1.3), 1: ("jan", 1.9)}; KN_ = {0: ("shin", 1.55), 1: ("shin", 1.65), 5: ("shin", 2.3), 6: ("shin", 2.0), 4: ("shin", 2.7), 2: ("rure", 2.3)}
JK_, SK_ = ("jan", "jan_dice", "jan_next", "jan_zuru", "jan_ten"), ("shin", "rure", "hiku", "ic")
def nanatsu(im, k, u):
    """7つの手順の表。友達の家＝済んだ所・雀荘と新しい雀荘＝卓がしてくれる所"""
    if k in ("kazu", "nokoru", "ap_end") or k == "op": return
    if k in JK_: hyou_n(im, k, u, NAS, KJ_, "人", "卓", "jan")
    elif k in SK_: hyou_n(im, k, u, NAS, KN_, "人", "卓", "shin")
    else: hyou_n(im, k, u, NAS, KI_, "まだ", "できた", "ie")
def OVER(im, k, u, d, A, s):
    if k in HIKI_: sageru(im, 185)      # 向かいの人の顔を、上の表の下へ
    if k == "op": title(im, "席に座ったら、まず何をする？", u + .4, WHITE, 66, 352, INK)      # 動画の題は、1コマ目から
    nanatsu(im, k, u)
    if k in FUDA: title(im, FUDA[k][0], u - FUDA[k][1], GR, 60 if len(FUDA[k][0]) > 11 else 70, 486 if k != "kazu" else 352)
    if k == "nokoru": title(im, "残る仕事は、スコア計算", u - .10, OR, 66, 352)
    if k == "nose": bubble(im, (.50, .32), "落ちる、落ちる！", u - .55, 62, -104, till=1.9)
    if k == "oya": bubble(im, (.42, .70), "え、ぼく！？", u - 2.30, 68, -246)
    return False
def CUES():
    c = [FO.cue(at_("op", x), "布", -2) for x in (.30, .64)] + [FO.cue(at_("ie", .20), "倒牌", 0)] + [FO.cue(at_("ie", .50 + .055 * i), "置く", -6) for i in range(0, 7, 2)] + [FO.cue(at_("maze", x), "倒牌", -4) for x in (.05, .45)] + [FO.cue(at_("tsumu", x), "牌", g) for x, g in ((.16, -5), (.30, -6), (.50, -5), (.66, -6), (.80, 0))] + [FO.cue(at_("nose", .52), "牌", 3), FO.cue(at_("nose", .80), "牌", 1)]
    c += [FO.cue(at_(k, x), "牌", g) for k in ("kari", "oya", "kiru") for x, g in ((.10, -3), (.17, -7))] + [FO.cue(at_("kari", .33 + .07 * i), "ピッ", -8) for i in range(6)] + [FO.cue(at_("oya", .34 + .0457 * i), "ピッ", -8) for i in range(8)] + [FO.cue(at_("oya", .72), "ポン", -2), FO.cue(at_("mark", .56), "置く", 2)] + [FO.cue(at_("kiru", .36 + .049 * i), "ピッ", -9) for i in range(0, 9, 2)] + [FO.cue(at_("kiru", .86), "牌", 1), FO.cue(at_("wan", .27), "ピッ", -4), FO.cue(at_("dora", .54), "牌", 2), FO.cue(at_("rin", .52), "牌", -2), FO.cue(at_("rin", .82), "ブッ", -6)]
    c += [FO.cue(at_("kubaru", .15 + .062 * i), "牌", -5) for i in range(0, 12, 2)] + [FO.cue(at_("chon", x), "牌", g) for x, g in ((.40, 3), (.49, 3), (.64, -3), (.72, -3), (.80, -3))] + [FO.cue(at_("start", x), "牌", g) for x, g in ((.42, 2), (.56, -4))] + [FO.cue(at_("meguru", x), "牌", -4) for x in (.12, .30, .45, .58, .70, .80, .90)] + [FO.cue(at_("owari", .10), "倒牌", 1), FO.cue(at_("mata", .05), "倒牌", -4), FO.cue(at_("mata", .55), "倒牌", -5)]
    c += [FO.cue(at_("tenbo", .10 + .125 * i), "棒", -2) for i in range(5)] + [FO.cue(at_("jan", .44), "ブーン", 0), FO.cue(at_("jan", .80), "置く", -2), FO.cue(at_("jan_dice", .30), "ピッ", -2), FO.cue(at_("jan_dice", .42), "牌", -5), FO.cue(at_("jan_dice", .58), "牌", -8)] + [FO.cue(at_("jan_next", .10), "倒牌", 0), FO.cue(at_("jan_next", .49), "ピッ", -2), FO.cue(at_("jan_next", .57), "ブーン", 0), FO.cue(at_("jan_zuru", .05), "倒牌", -5)]
    c += [FO.cue(at_("jan_ten", x), "棒", -3) for x in (.20, .40, .60, .78)] + [FO.cue(at_("shin", .36), "ブーン", 0), FO.cue(at_("shin", .80), "牌", 0), FO.cue(at_("rure", .30), "ピッ", 0)] + [FO.cue(at_("rure", x), "ピッ", -8) for x in (.42, .50, .59)] + [FO.cue(at_("rure", .74), "ポン", 0), FO.cue(at_("hiku", .12), "牌", -4), FO.cue(at_("hiku", .84), "牌", 2), FO.cue(at_("ic", .25), "ブーン", -3), FO.cue(at_("ic", .78), "棒", 0), FO.cue(at_("ic", .92), "ピッ", 0)] + [FO.cue(at_("kazu", x), "置く", -2) for x in (.08, .45, .70)] + [FO.cue(at_("nokoru", .08), "鉛筆", 0)]
    return c
ACTION = ("op", "ie", "maze", "tsumu", "nose", "kari", "oya", "kiru", "dora", "kubaru", "chon", "meguru", "owari", "mata", "jan", "jan_next", "jan_zuru", "shin", "rure", "ic", "kazu")
SUBY = {"kari": 1430}      # 出目の数字を、字幕でかくさない

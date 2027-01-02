# -*- coding: utf-8 -*-
"""「雀荘の、変遷100年」の、この動画だけの所（daihon_clip.py が読む）。絵は jansohen_hito.py（JC ごと）。
**画面の上に、札の表・年の札は出さない**（2027-01-01 ユーザーの指定）。年と軒数は、かんばん・電車・地図の立て札・トラック・禁煙の札・黒板に書いてある"""
borrow("hen_kit.py", {"kawaru_yori"})
BUB = {("ima", 0): (9, 0, 60), ("kemuri_ng", 0): (9, 0, 60)}      # 場所を決めて出す（OVER）
DT0, DT1 = 2.11, 3.45
SUBY = {k: "上" for k in ("fue", "sen_ng", "peak", "heru_ng", "moga", "te_ng")}      # 地図の場面は、下の軒数の板（約2,000軒・36,173軒・6,351軒）をかくさない
NOTEAT["fue"] = 1.27      # 軒数の板が上がりきってから（早いと、板の下のふちに重なる）
def gamen(u): n = META["in_n"]; j = int((u - DT0) / .12); return "in_pick4" if j < 0 else f"in_t{j:02d}" if j < n else "in_filled" if u < DT1 else "rank"
def OVER(im, k, u, d, A, s):
    if k == "kinen": SUBY[k] = "上" if u > 2.72 else 1326      # ドリンクバーの2人をかくさない
    if k == "ima": SUBY[k] = "上" if u < 1.34 else 1326
    if k == "hensen": daimei(im, "雀荘は、100年で", "4回生まれ変わった", "4回", u, till=9); return True
    if k == "deji" and "digi" in A and A["digin"] > .25: quad(im, phone(screen(gamen(u)), 560), A["digi"], 1.0)
    if k == "ima" and "A" in A: bubble(im, A["A"], "ツモ！", u - 3.86, 84, -150)
    if k == "kemuri_ng" and "C" in A: bubble(im, A["C"], "窓、開けない？", u - .95, 62, -150)
    return False
HEN_T = (.45, .90, 1.35, 1.80)
def CUES():
    a = at_; c = [FO.cue(0.0, "牌", -2)] + [FO.cue(a("hensen") + x, "ドン", -8) for x in HEN_T] + [FO.cue(a("op") + x, "ふすま", -7) for x in (.25, 1.45)]
    c += [FO.cue(a("hajime") + .05, "ブーン", 1), FO.cue(a("hajime") + 1.2, "ピッ", 0), FO.cue(a("hajime") + 2.3, "ふすま", -5), FO.cue(a("moga") + .6, "牌", -3), FO.cue(a("moga") + 1.32, "めくる", 3), FO.cue(a("moga") + 2.7, "牌", -3), FO.cue(a("moga") + 3.5, "牌", -3)]
    c += [FO.cue(a("fue") + .15, "ブーン", -4), FO.cue(a("fue") + 1.55, "ドン", -3), FO.cue(a("sen_ng") + 2.15, "布", -3)]
    c += [FO.cue(a("modoru") + x, "ビリ", 3) for x in (1.30, 1.62)] + [FO.cue(a("modoru") + 1.88, "ポン", -2), FO.cue(a("cha") + 1.0, "牌", -4), FO.cue(a("cha") + 2.45, "置く", 0), FO.cue(a("menba") + 1.88, "置く", 2), FO.cue(a("menba") + 2.9, "牌", -2)]
    c += [FO.cue(a("te_ng") + x, "倒牌", -3) for x in (.05, .78)] + [FO.cue(a("te_ng") + 1.95, "倒牌", -1), FO.cue(a("jidou") + .05, "ブーン", 2), FO.cue(a("jidou") + 1.22, "置く", 2), FO.cue(a("jidou") + 2.75, "ブーン", 0), FO.cue(a("jidou") + 3.52, "ドン", -4)]
    c += [FO.cue(a("peak") + .15 + .2 * i, "牌", -5) for i in range(8)] + [FO.cue(a("peak") + 1.64, "ドン", 1), FO.cue(a("kinen") + .32, "置く", 1), FO.cue(a("kinen") + 3.0, "シュー", 0), FO.cue(a("heru_ng") + 1.42, "ドン", -8)] + [FO.cue(a("heru_ng") + 3.28 + .17 + .15 * i, "ピッ", -6) for i in range(5)]
    c += [FO.cue(a("ima") + 3.66, "倒牌", 1)] + [FO.cue(a("matome") + .25 + .5 * i, "ピッ", -5) for i in range(5)] + [FO.cue(a("nokoru") + .2, "鉛筆", -5), FO.cue(a("deji") + .12, "紙", 3), FO.cue(a("deji") + .95, "ポン", 1), FO.cue(a("deji") + DT1, "ピッ", 3)] + [FO.cue(a("deji") + DT0 + .12 * j, "タップ", -4) for j in range(META["in_n"] + 1)]
    return c
ACTION = ("hensen", "op", "hajime", "fue", "sen_ng", "modoru", "menba", "jidou", "peak", "kinen", "heru_ng", "ima", "matome", "deji")

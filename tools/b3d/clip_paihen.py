# -*- coding: utf-8 -*-
"""「麻雀牌の、変遷150年」の、この動画だけの所（daihon_clip.py が読む）。絵は paihen3d.py（物）と paihen_hito.py（人）"""
borrow("hen_kit.py", {"kawaru_yori", "nendai", "hyou_n", "fuda_ita", "temae", "nafuda", "sageru"}); SAGE5 = dict(nokoru=160, deji=110, kami=-45, ue=-80, jishaku_gi=60); DY = {"磁石が、2ミリ下": 172, "正しい向き": 40, "逆さま": 40}
NAVY = (24, 52, 78); NA = ("立てて並ぶ", "裏で分からない", "機械で裏返る", "上下がそろう"); KK = {0: ("hone", 3.85), 1: ("jushi_gi", 2.75), 2: ("jishaku_gi", 3.1), 3: ("ue", 4.32)}
ITA = {"kami": (GR, "400年ほど前　紙の札"), "kami_ng": (OR, "困りごと　立たない"), "hone": (GR, "1870年代　骨と竹の牌"), "hone_ng": (OR, "困りごと　裏で分かる"), "jushi": (GR, "1960年代　樹脂の牌"), "jushi_gi": (NAVY, "しくみ　同じ材料で固める"), "ura_ng": (OR, "困りごと　裏返せない"),
       "jishaku": (GR, "1970年代　磁石入りの牌"), "jishaku_gi": (NAVY, "しくみ　同じ極は押し合う"), "ue_ng": (OR, "困りごと　逆さま"), "ue": (GR, "2020年　2ミリずらす"), "matome": (GR, "4つとも、直った"), "nokoru": (OR, "残った困りごと　スコア計算"), "deji": (GR, "今　スコアは、スマホで")}
NEN = ((0, "紙の札"), (.55, "骨と竹"), (1.10, "樹脂"), (1.65, "磁石入り"))
DT0, DT1 = 1.35, 2.75
def gamen(u): n = META["in_n"]; j = int((u - DT0) / .12); return "in_pick4" if j < 0 else f"in_t{j:02d}" if j < n else "in_filled" if u < DT1 else "rank"
def OVER(im, k, u, d, A, s):
    sageru(im, SAGE5.get(k, 0))
    if k == "hensen": kawaru_yori(im, u, NEN); nendai(im, u, d, "麻雀牌の、変遷150年", NEN); return True
    if k == "deji": temae(im, gamen(u), u, .10, 400, None, 1005)
    if k != "ap_end": hyou_n(im, k, u, NA, KK, "まだ", "直った"); fuda_ita(im, k, u, ITA); nafuda(im, A, dy=DY, sage=SAGE5.get(k, 0))
    return False
def CUES():
    a = at_; c = [FO.cue(0.0, "紙", -14)] + [FO.cue(a("hensen") + x, "牌", -3) for x, _ in NEN[1:]] + [FO.cue(a("op") + .15, "ブーン", -2), FO.cue(a("op") + .35, "牌", 2), FO.cue(a("kami") + .10, "めくる", 3), FO.cue(a("kami") + 1.6, "牌", 3)]
    c += [FO.cue(a("kami_ng") + .92 + .11 * i, "紙", -2) for i in range(7)] + [FO.cue(a("kami_ng") + 1.95, "紙", 1), FO.cue(a("hone") + 1.0, "牌", 5)] + [FO.cue(a("hone") + 1.6 + .32 * i, "鉛筆", -4) for i in range(5)] + [FO.cue(a("hone") + 3.80, "牌", -5), FO.cue(a("hone_ng") + 1.6, "ポン", 0), FO.cue(a("hone_ng") + 2.7, "牌", 3)]
    c += [FO.cue(a("jushi") + 1.95 + .13 * i, "牌", -8) for i in range(6)] + [FO.cue(a("jushi") + 2.6, "ドン", 1), FO.cue(a("jushi") + 3.5, "キラ", 0), FO.cue(a("jushi_gi") + .8, "牌", 2)] + [FO.cue(a("jushi_gi") + 1.2 + .20 * i, "牌", -4) for i in range(8)] + [FO.cue(a("ura_ng") + .65, "倒牌", 0), FO.cue(a("ura_ng") + 1.5, "ポン", 0)]
    c += [FO.cue(a("jishaku") + 1.0, "牌", 6)] + [FO.cue(a("jishaku") + 1.3 + x, "牌", 1) for x in (.46, .66, .86, 1.06, 1.39)] + [FO.cue(a("jishaku_gi") + 1.0, "ブーン", -2), FO.cue(a("jishaku_gi") + 2.62, "牌", 2), FO.cue(a("jishaku_gi") + 3.1, "牌", 6)] + [FO.cue(a("ue_ng") + .4, "倒牌", -1)] + [FO.cue(a("ue_ng") + 1.05 + .2 * i, "牌", 0) for i in range(4)]
    c += [FO.cue(a("ue") + 1.4, "ピッ", 0), FO.cue(a("ue") + 3.78, "めくる", 2), FO.cue(a("ue") + 4.30, "牌", 6), FO.cue(a("matome") + .35, "牌", 0), FO.cue(a("matome") + .62, "牌", 1), FO.cue(a("matome") + 1.22, "牌", -6), FO.cue(a("matome") + 1.5, "牌", -5), FO.cue(a("matome") + 1.98, "ドン", -8)]
    c += [FO.cue(a("nokoru") + .3, "鉛筆", -3), FO.cue(a("nokoru") + 2.15, "ポン", -1)] + [FO.cue(a("deji") + DT0 + .12 * j, "タップ", -4) for j in range(META["in_n"] + 1)] + [FO.cue(a("deji") + DT1, "ピッ", 3)] + [FO.cue(a(s) + d, "キラ", -4) for s, d in KK.values()]
    return c
ACTION = ("hensen", "op", "kami", "hone", "hone_ng", "jushi", "jushi_gi", "jishaku", "jishaku_gi", "ue", "matome", "deji")

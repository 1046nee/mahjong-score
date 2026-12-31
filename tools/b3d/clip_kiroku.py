# -*- coding: utf-8 -*-
"""「スコア計算の、変遷60年」の、この動画だけの所（daihon_clip.py が読む）。絵は kiroku3d.py（物）と kiroku_hito.py（人）。画面は daihon_appshot.py shinka と同じ（点数を入れる → 順位）"""
borrow("hen_kit.py", {"kawaru_yori", "nendai", "hyou_n", "fuda_ita", "temae", "nafuda", "sageru"}); SAGE5 = dict(te=170, te_ng=150, sha=170, deji=110, deji2=130, shiki=40, mini=95, den_gi=70, den=-75, hyo=-75)      # 人の顔を、上の表と札の下へ
NAVY = (24, 52, 78); NA = ("書く", "計算する", "確かめる", "見せる", "残す"); KK = {1: ("mini", 1.35), 2: ("hyo", 3.3), 3: ("sha", 2.3), 4: ("deji2", 1.6)}
ITA = {"te": (NAVY, "昔　全部、人の手"), "shiki": (NAVY, "スコア計算とは"), "te_ng": (OR, "困りごと　合わない"), "den": (GR, "1964年　最初のころの電卓"), "den_gi": (NAVY, "しくみ　部品が約4,000個"), "den_ng": (OR, "困りごと　持っていけない"), "mini": (GR, "1972年　片手にのる電卓"), "mini_gi": (NAVY, "しくみ　1枚に、まとめた"), "mini_ng": (OR, "困りごと　最初から"),
       "hyo": (GR, "1979年　表計算"), "hyo_ng": (OR, "困りごと　見るのは、1人"), "sha": (GR, "2010年代　写真で送る"), "sha_ng": (OR, "困りごと　埋もれる"), "deji": (GR, "今　スマホで、全部"), "deji2": (GR, "今　全員に、残る"), "matome": (GR, "残ったのは、1つ")}
BUB = {("te_ng", 0): (9, 0, 60)}
NEN = ((0, "紙とえんぴつ"), (.55, "1964年"), (1.10, "1979年"), (1.65, "今"))
DT0, DT1 = 1.15, 2.55      # 点数を打ち始める秒・順位が出る秒
def gamen(u): n = META["in_n"]; j = int((u - DT0) / .12); return "in_pick4" if j < 0 else f"in_t{j:02d}" if j < n else "in_filled" if u < DT1 else "rank"
def OVER(im, k, u, d, A, s):
    sageru(im, SAGE5.get(k, 0))
    if k == "hensen": kawaru_yori(im, u, NEN); nendai(im, u, d, "スコア計算の、変遷60年", NEN, 80); return True
    if k == "te_ng": bubble(im, (.76, .43), "もう1回…", u - 1.55, 60, -150)
    if k == "deji": temae(im, gamen(u), u, .10, 400, None, 1005)
    if k != "ap_end": hyou_n(im, k, u, NA, KK, "人", "機械"); fuda_ita(im, k, u, ITA)
    return False
def CUES():
    c = [FO.cue(0.0, "紙", -14)] + [FO.cue(at_("hensen") + a, "ドン", -8) for a, _ in NEN[1:]] + [FO.cue(at_("op") + .10, "ブーン", -2), FO.cue(at_("te") + .3, "鉛筆", -3), FO.cue(at_("te") + 1.8, "倒牌", -4)] + [FO.cue(at_("shiki") + a, "ポン", -3) for a in (.1, 1.05, 2.05)] + [FO.cue(at_("shiki") + 3.1, "キラ", -2), FO.cue(at_("te_ng") + .2, "鉛筆", -3)]
    c += [FO.cue(at_("den") + .40, "ドン", -4), FO.cue(at_("den") + .52, "倒牌", -8), FO.cue(at_("den") + 3.35, "ポン", 0), FO.cue(at_("den_gi") + .2, "ブーン", -2), FO.cue(at_("den_ng") + 1.05, "布", -2), FO.cue(at_("den_ng") + 1.36, "ドン", -4), FO.cue(at_("mini") + .55, "めくる", 2), FO.cue(at_("mini") + 1.33, "置く", 3), FO.cue(at_("mini") + 3.1, "ポン", 0), FO.cue(at_("mini_gi") + .4, "ブーン", -3), FO.cue(at_("mini_gi") + 1.35, "キラ", 0), FO.cue(at_("mini_gi") + 2.5, "置く", 1)]
    c += [FO.cue(at_("mini_ng") + a, "タップ", 2) for a in (.55, 1.12)] + [FO.cue(at_("hyo") + 2.35 + .12 * i, "タップ", -1) for i in range(5)] + [FO.cue(at_("hyo") + 3.05, "ピッ", 1), FO.cue(at_("sha") + 1.0, "ピッ", 1), FO.cue(at_("sha") + 1.4, "めくる", 1)] + [FO.cue(at_("sha_ng") + .7 + .27 * i, "紙", -5) for i in range(6)]
    c += [FO.cue(at_("deji") + DT0 + .12 * j, "タップ", -4) for j in range(META["in_n"] + 1)] + [FO.cue(at_("deji") + DT1, "ピッ", 3), FO.cue(at_("deji2") + .4, "ポン", 0), FO.cue(at_("matome") + 1.65, "置く", 2), FO.cue(at_("matome") + 2.05, "ドン", -3)] + [FO.cue(at_(s) + d, "キラ", -4) for s, d in KK.values()]
    return c
ACTION = ("hensen", "op", "te", "shiki", "den", "den_gi", "mini", "mini_gi", "hyo", "sha", "deji", "deji2", "matome")

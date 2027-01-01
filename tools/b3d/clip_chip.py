# -*- coding: utf-8 -*-
"""「チップありの麻雀」の、この動画だけの所（daihon_clip.py が読む）。絵は chip3d.py・動きは chip_v.py・画面は daihon_appshot.py chip"""
import re as _re
daihon.MOVE.setdefault("chip", eval(_re.search(r"^MV_ = (dict\(.*?\))$", open(os.path.join(HERE, "chip_v.py"), encoding="utf-8").read(), _re.M).group(1)))      # 声のあとに見せる秒は、3Dと同じ表
WP, TL = daihon.retime(NAME, json.load(open(os.path.join(VD, "tl.json"), encoding="utf-8")), [k for k in ("nage", "nani", "itsu", "ura", "ron", "aka", "yakuman", "betsu", "dare", "ap_calc", "ap_g", "ap_rank", "yaru", "ap_end")]); K = {s["key"]: s for s in TL}; END = TL[-1]["t"][1]; END_T = end_times([[c, d] for _, d, c, _, _ in K["ap_end"]["say"]], LEAD)
SAY_ = lambda k, j: K[k]["say"][j][0] - K[k]["t"][0]; PA = lambda k, j, x=0.0: (SAY_(k, j) + x) / (K[k]["t"][1] - K[k]["t"][0])
BUB = {("nage", 0): (.02, -165, 84, .60), ("ura", 0): (PA("ura", 1, .9), -165, 74), ("aka", 0): (PA("aka", 4, .45), -165, 74), ("yakuman", 0): (.03, -165, 84, .5), ("betsu", 0): (PA("betsu", 3, -.1), -165, 78), ("dare", 0): (.04, -165, 64, PA("dare", 1, -.05)), ("dare", 1): (PA("dare", 1), -165, 64, PA("dare", 3, -.1)), ("yaru", 0): (PA("yaru", 2, .1), -165, 72)}
FUDA_ = {"itsu": (("一発", .58, .248, 0, .30), ("裏ドラ", .565, .425, 0, .85), ("赤牌", .565, .628, 1, .42)), "nani": (("チップ", .30, .655, 0, .1), ("点棒", .70, .655, 1, .1)), "aka": (("もらえる", .33, .535, 3, .1), ("もらえない", .67, .535, 4, .3)), "betsu": (("チップ 1位", .30, .655, 3, 0), ("順位 4位", .70, .655, 2, .1))}      # 物の名札（字・場所・何個目の言葉の・何秒後に出すか）
borrow("hen_kit.py", {"temae", "hyou_n", "sageru"}); NAVY = (24, 52, 78); NAC = ("いつもらう", "だれから", "赤牌", "役満", "合計の1位"); KC_ = {0: ("itsu", 2.7), 1: ("ron", 2.6), 2: ("aka", 3.0), 3: ("yakuman", 2.2), 4: ("ap_rank", .9)}; ATC = ("3つの時", "払う人", "所による", "10枚", "分かる")
def OVER(im, k, u, d, A, s):
    sageru(im, dict(itsu=50, ron=95).get(k, 0))      # 棒と顔を、上の表と札の下へ
    if k == "nage": title(im, "チップありの麻雀", u + .4, WHITE, 84, 352, INK)      # 動画の題は、1コマ目から
    for tx, x, y, j, dt in FUDA_.get(k, ()):
        q = ease((u - SAY_(k, j) - dt) / .18)
        if q > .02: w = tw(tx, 46) + 48; plate(im, x * W, y * H + 14 * (1 - q), w, 76, INK, int(225 * q), 14); ctext(im, x * W, y * H - 2 + 14 * (1 - q), tx, 46, (255, 255, 255, int(255 * q)))
    if k == "ron": m = SAY_("ron", 2) - .10; title(im, "ロン　3枚" if u < m else "ツモ　3枚 × 3人 ＝ 9枚", (u - SAY_("ron", 1) if u < m else u - SAY_("ron", 3)) - .1, GR, 66, 486)
    if k == "ap_calc": temae(im, "new", u, .25, 400, None, 1005)
    if k == "ap_g":
        a, b = SAY_("ap_g", 1), SAY_("ap_g", 2); n = "g_score" if u < a else "omosa" if u < b else "g_all"; temae(im, n, u, -9, 400, None, 1005); title(im, "スコアの1位は、たくみ" if u < a else "1点と1枚の重さを決める" if u < b else "同じ単位で、1つの順位に", u - (0 if u < a else a if u < b else b), NAVY if u < b else GR, 62, 486)
    if k == "ap_rank":
        w = SAY_("ap_rank", 1); temae(im, "g_all", u, -9, 400, None, 1005); title(im, "1位は、もも　+2,915G", u - w, OR, 66, 486)
    if k not in ("nage", "ap_end"): hyou_n(im, k, u, NAC, KC_, "？", ATC, hajime="betsu")
    return False
def new_(im, u, d): iri(im, "new", u); head(im, "そこで、まじゃすこ", "ダウンロードなしで、すぐ使える", u - .1)
def omosa_(im, u, d):
    P = scr(im, "omosa"); head(im, "好きな比率で、そろえる", "スコア1ptと、チップ1枚の重さを決めるだけ", u)
    for j, (x, y, w, h) in enumerate(META["seg"]): ring(im, P, x - 8, y - 24, x + w + 8, y + h + 6, OR, ease((u - SAY_("ap_omosa", 1) - .80 * j) / .2))
def g_(im, u, d):
    a, b = SAY_("ap_g", 0) + .35, SAY_("ap_g", 1) + .30; n = "g_score" if u < a else "g_chip" if u < b else "g_all"; scr(im, n); head(im, "スコアの順位" if n == "g_score" else "チップの順位" if n == "g_chip" else "どちらも、G に", "1位は、たくみ" if n == "g_score" else "1位は、れん" if n == "g_chip" else "同じ単位で、1つの順位に", u if u < a else u - a if u < b else u - b)
def rank_(im, u, d): P = scr(im, "g_all"); r = META["g_all"][0]; ring(im, P, 5, r[0] + 1, META["vw"] - 5, r[0] + r[1] - 1, OR, ease((u - SAY_("ap_rank", 1)) / .2)); head(im, "合わせた1位は、もも", "スコアもチップも2位なのに、合わせると1位", u)
APPS = {"ap_calc": None}      # 4人を残したまま、手前にスマホを出す（OVER）
def CUES():
    c = [FO.cue(old_("nage", .10 + i * .17 + .44), "棒", -4) for i in range(9)] + [FO.cue(at_("nage") + .04, "倒牌", 2)] + [FO.cue(at_("nani") + SAY_("nani", 1) + .26 + .22 * j, "棒", -5) for j in range(6)]
    c += [FO.cue(at_("itsu") + SAY_("itsu", j) + x + .26, "棒", -1) for j, x in ((0, .30), (0, .85), (1, .42))] + [FO.cue(at_("ura") + SAY_("ura", 1) + .36 + .36 * j, "棒", -1) for j in range(3)]
    c += [FO.cue(at_("ron") + SAY_("ron", 1) + .44 + .15 * j, "棒", -3) for j in range(3)] + [FO.cue(at_("ron") + SAY_("ron", 3) + .30 + .13 * j, "棒", -4) for j in range(6)] + [FO.cue(at_("aka") + SAY_("aka", 3) + .31, "棒"), FO.cue(at_("aka") + SAY_("aka", 4) + .40, "置く", -2)]
    c += [FO.cue(at_("yakuman") + .05, "倒牌", 3)] + [FO.cue(at_("yakuman") + .35 + .24 * j, "棒", -5) for j in range(11)] + [FO.cue(at_("betsu") + .55 + .4 * j, "棒", -5) for j in range(8)] + [FO.cue(at_("dare") + SAY_("dare", 3), "ポン", -2)]
    c += [FO.cue(at_("ap_calc") + .25, "めくる", 0), FO.cue(at_("ap_g") + SAY_("ap_g", 1), "タップ"), FO.cue(at_("ap_g") + SAY_("ap_g", 2), "ピッ"), FO.cue(at_("ap_rank") + SAY_("ap_rank", 1), "キラ", -2)]
    return c + [FO.cue(at_("yaru") + .3 + .13 * j, "棒", -5) for j in range(9)]
KOE = {"yakuman": (.09,) * len(K["yakuman"]["say"]), "ap_g": (.10,) * len(K["ap_g"]["say"]), "ap_rank": (.12,) * len(K["ap_rank"]["say"])}      # 前の場面の声を少し後ろへ（声のない間を 0.70秒までにする）
ACTION = ("nage", "nani", "itsu", "ura", "ron", "aka", "yakuman", "betsu", "dare", "ap_calc", "ap_g", "ap_rank", "yaru")

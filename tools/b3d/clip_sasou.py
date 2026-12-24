# -*- coding: utf-8 -*-
"""「友達を麻雀にさそう方法」の、この動画だけの所（daihon_clip.py が読む）。画面は daihon_appshot.py sasou・talk_shot.py sasou"""
BUB = {("hitori", 0): (.14, -165, 62), ("app", 0): (.16, -165, 62), ("sawaru", 0): (.22, -165, 72), ("yoru", 0): (.30, -165, 64), ("jansou", 0): (.28, -165, 60), ("konai", 0): (.48, -165, 62)}
FUDA = {"app": "1　スマホで", "sawaru": "2　本物の牌", "jansou": "3　雀荘へ"}      # 上に出す、順番の札
def OVER(im, k, u, d, A, s):
    if k == "hitori": title(im, "友達を、麻雀にさそう方法", u + .4, WHITE, 70, 350, INK)      # 動画の題は、1コマ目から
    if k in FUDA: title(im, FUDA[k], u, GR, 76, 352)
    if k == "f8": q = ease((u - d * .06) / .2); n = "2人 → 4人" if u < d * .46 else "4人 → 8人"; title(im, n, u if u < d * .46 else u - d * .46, OR, 88, 352)
    if k == "jansou": plate(im, W / 2, 1290, 470, 74, WHITE, 235, 16); ctext(im, W / 2, 1288, "雀荘は、18歳から", 42, INK)
    return False
def hi_(im, u, d): talk_(im, u, d, "「麻雀しない？」に、返事がすぐ", "人数がいれば、いつも誰かが空いている")
def in_(im, u, d): uchikomi(im, u, d, small="だれのスマホからでも、入れられる")
def circle_(im, u, d):      # 仲間ページ: 順位 → 下へ送る
    z = nami((u - d * .45) / .5); scr(im, Image.blend(screen("circle"), screen("circle_rank"), z) if 0 < z < 1 else "circle_rank" if z >= 1 else "circle"); head(im, "これまでの試合が、たまっていく", "4人で始まった集まりが、今は8人", u)
APPS = {"talk": hi_, "ap_calc": lambda im, u, d: calc_(im, u, d, "rank"), "ap_in": in_, "ap_circle": circle_}
def CUES(): return [FO.cue(old_("sawaru", .60), "牌", -2), FO.cue(at_("sawaru", .60), "牌", 4), FO.cue(at_("sawaru", .78), "牌", 4), FO.cue(at_("f8", .5), "置く", -2), FO.cue(at_("ap_circle", .45), "めくる", -2)] + [FO.cue(at_("talk", .10 + .12 * i), "タップ", -6) for i in range(5)] + uchi_oto("ap_in")
ACTION = ("hitori", "app", "sawaru", "yoru", "jansou", "f2", "f8", "talk", "konai", "ap_in")

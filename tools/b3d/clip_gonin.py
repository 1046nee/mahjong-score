# -*- coding: utf-8 -*-
"""「5人いたら、これがいい」の、この動画だけの所（daihon_clip.py が読む）。画面は daihon_appshot.py gonin"""
BUB = {("go", 0): (.18, -165, 70), ("hima", 0): (.16, -165, 66), ("miru", 0): (.46, -165, 60), ("chigau", 0): (.24, -165, 64), ("kotae", 0): (.14, -165, 66), ("naisho", 0): (.20, -165, 72), ("koutai", 0): (.05, -165, 72), ("toriai", 0): (.32, -165, 60), ("toriai", 1): (.64, -165, 60)}
def koutai_(im, u, d):
    """5×5の表: 5試合で、だれが見る番か（1試合ずつ増える）。全員が4回打って、1回見る"""
    N = "ABCDE"; q = ease(u / .25); X0, C, Y0, R = 250, 118, 372, 66; n = max(0, min(5, int((u - .35) / (d * .80 - .35) * 5) + 1)) if u > .35 else 0; plate(im, W / 2, 556, 820, 520, WHITE, int(248 * q), 24)
    if q < .6: return
    ctext(im, W / 2, 330, "1試合ごとに、見る人が交代", 44, INK)
    for i, c in enumerate(N): ctext(im, X0 + C * i + 70, Y0 + 16, c, 40, GR)
    for r in range(5):
        y = Y0 + 16 + 62 + R * r; ctext(im, 206, y, f"{r + 1}", 40, INK)
        for i in range(5):
            if r >= n: continue
            see = i == r; x = X0 + C * i + 70; k = ease((u - .35 - r * (d * .80 - .35) / 5) / .18); plate(im, x, y, 108 * k, 56 * k, OR if see else (201, 232, 214), 255, 12); k > .9 and ctext(im, x, y - 1, "見る" if see else "打つ", 34, WHITE if see else INK)
def OVER(im, k, u, d, A, s):
    if k == "go": title(im, "5人いたら、これがいい", u + .4, WHITE, 78, 350, INK)      # 動画の題は、1コマ目から
    if k == "koutai": koutai_(im, u, d)
    return False
def pick_(im, u, d): uchikomi(im, u, d, small="見ていた人が、入力できる")
def rank_(im, u, d):      # 5人の順位（いつも見ていた人が、上がってきている）→ 成績の表へ
    z = ease((u - d * .52) / .4); P = scr(im, Image.blend(screen("rank").crop((0, 0, 780, 1584)), screen("seiseki").crop((0, 0, 780, 1584)), z) if 0 < z < 1 else "seiseki" if z >= 1 else "rank"); r = META.get("rank") or []
    if r and z <= 0: ring(im, P, 5, r[0][0] + 1, META["vw"] - 5, r[0][0] + r[0][1] - 1, OR, ease((u - .35) / .2))
    head(im, "5人の順位も", "打った数がちがっても、比べられる", u) if z < .5 else head(im, "5人の成績も", "平均着順・トップ率・ラス回避", 9)
APPS = {"ap_pick": pick_, "ap_rank": rank_}
def CUES():
    c = [FO.cue(old_("go", .95), "置く", -2), FO.cue(old_("chigau", .72), "牌", 4), FO.cue(old_("koutai", .20), "布", -2), FO.cue(old_("koutai", 1.38), "置く", 0), FO.cue(at_("toriai", .1), "布", -2), FO.cue(at_("ap_rank", .52), "めくる", -2)]
    return c + uchi_oto("ap_pick")
ACTION = ("go", "hima", "miru", "chigau", "naisho", "koutai", "toriai", "ap_pick", "ap_rank")

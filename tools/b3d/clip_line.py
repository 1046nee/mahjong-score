# -*- coding: utf-8 -*-
"""「LINEに埋もれたスコア表」の、この動画だけの所（daihon_clip.py が読む）。画面は daihon_appshot.py line・talk_shot.py line"""
BUB = {("game", 0): (.40, -165, 72), ("hiraku", 0): (.60, -165, 70), ("ap_calc", 0): (.30, -165, 56), ("yatta", 0): (.14, -165, 72)}
def OVER(im, k, u, d, A, s):
    if k == "game": title(im, "友達との成績だけ、分からない", u + .4, WHITE, 62, 350, INK)      # 動画の題は、1コマ目から
    if k == "ap_calc": title(im, "そこで、まじゃすこ", u, GR, 92, 352); return True      # この動画だけ、友達が見せてくれる3Dの絵。上の題字と同じ言葉は、下に出さない
    return False
def talk1_(im, u, d): talk_(im, u, d, "記録は、トークの中の写真", "しかも、字が読めない", t1=.45)
def many_(im, u, d):      # 写真が何十枚も: 1枚の寄りから、一気に引く
    s = screen("many") if "many" in SC else Image.open(os.path.join(APPD, "many.png")).convert("RGB"); SC["many"] = s; z = nami(u / (d * .62)); k = 2.6 + (1.0 - 2.6) * z; w = s.width / k; h = w * H / W; cx, cy = s.width * (.27 + .23 * z), s.height * (.22 + .28 * z); x0 = max(0, min(s.width - w, cx - w / 2)); y0 = max(0, min(s.height - h, cy - h / 2)); im.paste(s.resize((W, H), Image.BILINEAR, (x0, y0, x0 + w, min(s.height, y0 + h))), (0, 0)); x = next((x for x in K["many"]["say"] if x[0] <= u + K["many"]["t"][0] < x[0] + x[1] + .4), None)
    if x: tx = x[2].rstrip("、。"); plate(im, W / 2, 1390, tw(tx, 84) + 100, 156, OR, 245); ctext(im, W / 2, 1387, tx, 84, WHITE)
def st_(name, big, small, row=None): return lambda im, u, d: (scr(im, name), head(im, big, small, u))
def open_(im, u, d): z = nami((u - .30) / .30); P = scr(im, "open", 0, 0, (170, 330, (u - .10) / .25) if u < .36 else None); head(im, "仲間のリンクを、開くだけ", "ログインも、ダウンロードもいらない", u)
def year_(im, u, d): z = nami((u - .42) / .25); scr(im, Image.blend(screen("avg"), screen("year"), z) if 0 < z < 1 else "year" if z >= 1 else "avg"); head(im, "ここ1年だけでも" if u < .5 else "平均着順が、上がっている", "期間を、選ぶだけ", u if u < .5 else u - .5)
APPS = {"talk": talk1_, "many": many_, "ap_calc": None, "ap_sel": open_, "ap_avg": st_("avg", "平均着順も、一目で", "写真をさかのぼらなくていい"), "ap_vs": st_("mx", "あの人には、勝ち越し？", "だれに何勝何敗か、総当たり表で"), "ap_year": year_}
def CUES(): return [FO.cue(at_("many", .02 + .05 * i), "めくる", -5) for i in range(7)] + [FO.cue(at_(k), "めくる", -3) for k in ("ap_avg", "ap_vs")] + [FO.cue(at_("ap_sel") + .10, "タップ", 2), FO.cue(at_("ap_year") + .42, "タップ", 1), FO.cue(at_("yatta") + .15, "拍手", -4), FO.cue(at_("hiraku", .1), "紙", -3)]
ACTION = ("game", "tomo", "talk", "many", "hiraku", "ap_calc", "ap_sel", "ap_avg", "ap_vs", "ap_year", "yatta")

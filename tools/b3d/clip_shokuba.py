# -*- coding: utf-8 -*-
"""「職場で麻雀大会」の、この動画だけの所（daihon_clip.py が読む）。絵は shokuba3d.py・画面は daihon_appshot.py と screen_shot.py"""
# スクリーンの字にかからないよう、小さめにして、出る時をずらす
BUB = {("kiku", 0): (.02, -128, 58), ("kiku", 1): (.52, -120, 58), ("tanomu", 0): (.04, -128, 58), ("tanomu", 1): (.46, -150, 58), ("nyu", 0): (.10, -88, 48), ("keisan", 0): (.46, -165, 72), ("awateru", 0): (.03, -128, 58), ("awateru", 1): (.48, -140, 58), ("qr", 0): (.58, -88, 50), ("mina", 0): (.40, -140, 60), ("uteru", 0): (.55, -150, 64)}
SUBY = {s["key"]: "上" for s in TL}      # 字幕は天井の所（下に出すと、人の顔とスマホがかくれる）
QR_UP = .86
def tie_(im, u, d):      # さっきの表と同じ点数。2人とも＋35.0・合計は0
    P = scr(im, "tie"); T = META["tie"]; ring(im, P, 5, T[0][0] + 1, META["vw"] - 5, T[1][0] + T[1][1] - 1, OR, ease((u - .30) / .2)); head(im, "同点でも、ウマオカまで計算", "35,000点が2人 → どちらも ＋35.0", u); z = ease((u - 1.30) / .22)
    if z > 0: y = P(0, T[3][0] + T[3][1])[1] + 150 + 24 * (1 - z); al = int(255 * z); plate(im, W / 2, y, 760, 206, WHITE, int(250 * z), 26); ctext(im, W / 2, y - 52, "35.0 ＋ 35.0 － 20.0 － 50.0", 46, (*INK, al)); ctext(im, W / 2 + 34, y + 38, "合計 0", 96, (28, 125, 84, al)); dr = ImageDraw.Draw(im); x = W / 2 - 200; dr.line([(x - 30, y + 40), (x - 8, y + 64), (x + 36, y + 10)], fill=(28, 125, 84, al), width=16, joint="curve")
def team_(im, u, d):      # 若手の行が上へ、社長の行が下へ
    P = scr(im, "team0" if u < .45 else gyou("team0", "team", META["team"][:2], (u - .85) / .45) if u < 1.30 else "team"); y, h = META["team"][0]; ring(im, P, 5, y + 1, META["vw"] - 5, y + h - 1, (230, 0, 18), ease((u - 1.32) / .2)); head(im, "点数が入ると…" if u < .85 else "若手チームが、1位に！", "チームの順位も、その場で変わる", u if u < .85 else 9)
def same_(im, u, d):      # 小林を押す → 選べる。同じチームの中村を押す → 断られる
    t0, t1 = .42, 1.30; n = "same0" if u < t0 + .10 else "same1" if u < t1 + .10 else "same2"; c = META["chip"][0 if u < 1.0 else 1]; q = max(0, 1 - (u - t1 - .10) / .35) if u > t1 + .10 else 0; P = scr(im, n, 11 * q * math.sin(u * 60), 0, (*c, (u - (t0 if u < 1.0 else t1)) / .32))
    if n == "same2": x0, y0, x1, y1 = META["toast"]; ring(im, P, x0 - 2, y0 - 3, x1 + 2, y1 + 3, OR, ease((u - t1 - .18) / .2))
    head(im, "味方同士は、選べない", "チームを決めておけば、入力まちがいなし", u)
APPS = {"ap_tie": tie_, "ap_team": team_, "ap_same": same_}
def OVER(im, k, u, d, A, s):
    if k != "qr" or u <= QR_UP * d: return False
    z = (u - QR_UP * d) / ((1 - QR_UP) * d); im.paste(Image.blend(im, app_bg(), ease(z))); scr(im, "team0", 0, 1150 * (1 - ease(z))); return True      # 開いた画面が、次の場面のスマホへつながる
def CUES():
    SR = SK.SR; q = np.arange(int(.38 * SR)) / SR; buzz = (np.sign(np.sin(math.tau * 185 * q)) * .5 + np.sin(math.tau * 185 * q) * .5) * np.exp(-5 * q) * np.minimum(1, q / .005)      # 「ブッ」（自分で作った音）: 表計算がこわれた瞬間
    c = [FO.cue(at_("nyu", .06 + .055 * i), "タップ", -8) for i in range(9)] + [FO.cue(at_("keisan", .04 + .10 * i), "タップ", -3) for i in range(5)] + [FO.cue(at_(k) + x, "めくる", -2) for k, x in (("ap_tie", 1.30), ("ap_team", .85))] + [FO.cue(old_(k, x), "めくる", -2) for k, x in (("tanomu", .95), ("tanomu", .68 * 3.75), ("qr", .65))]
    c += [FO.cue(at_("ap_same") + x, "タップ", 2) for x in (.42, 1.30)] + [FO.cue(old_("uteru", .96), "牌", 5), FO.cue(old_("uteru", 1.10), "拍手", -7)]
    return c + [(old_(k, x), buzz, g, "onset") for k, x, g in (("ss_tie", .30 * 2.73, -17), ("awateru", .34 * 2.66, -19), ("ss_same", .43 * 3.88, -17))] + [(at_("ap_same") + 1.42, buzz, -22, "onset")]
ACTION = ("kiku", "nyu", "ss_tie", "awateru", "ss_same", "ap_tie", "qr", "ap_team", "ap_same", "uteru", "zen", "tanomu")

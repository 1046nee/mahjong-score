# -*- coding: utf-8 -*-
"""「チップありの麻雀」の、この動画だけの字・スマホ・音（daihon_clip.py が読む）。絵は chip3d.py・動きは chip_v.py・画面は daihon_appshot.py chip
上のカードの表は出さない（2027-01-01 ユーザーの指定）。札は、今の話の数だけを、大きく1つ"""
import re as _re
daihon.MOVE["chip"] = eval(_re.search(r"^MV_ = (dict\(.*?\))", open(os.path.join(HERE, "chip_v.py"), encoding="utf-8").read(), _re.M).group(1))      # 声のあとに見せる秒は、3Dと同じ表
RK_ = float(_re.search(r"^RK_ = ([.\d]+)", open(os.path.join(HERE, "chip_v.py"), encoding="utf-8").read(), _re.M).group(1))      # 「合わせた1位」で、スマホ → ももに切り替わる割合
WP, TL = daihon.retime(NAME, json.load(open(os.path.join(VD, "tl.json"), encoding="utf-8")), [s["key"] for s in daihon.D[NAME]["scenes"]]); K = {s["key"]: s for s in TL}; END = TL[-1]["t"][1]; END_T = end_times([[c, d] for _, d, c, _, _ in K["ap_end"]["say"]], LEAD)
SAY_ = lambda k, j: K[k]["say"][j][0] - K[k]["t"][0]; NAVY = (24, 52, 78); DK = (18, 52, 59)
borrow("hen_kit.py", {"temae", "sageru"})
def fuda(im, tx, x, y, u, z=46, col=INK, big=0.0):
    """物の名札（x・y は 0〜1）。big＝出た時だけ、少し大きい"""
    q = ease(u / .16)
    if q > .02: z = int(z * (1 + big * math.exp(-9 * max(0, u)))); plate(im, x * W, y * H, tw(tx, z) + 44, z + 30, col, int(238 * q), 14); ctext(im, x * W, y * H - 2, tx, z, (255, 255, 255, int(255 * q)))
def naka(im, n, box, cy, u, hi=(), w=800):
    """スマホの画面の、今話している行だけを、大きく手前に出す。box＝アプリの画面の (左, 上, 右, 下)・hi＝[(左, 上, 右, 下, 秒), …] 囲む所"""
    q = ease(u / .22)
    if q <= .02: return
    s = screen(n).convert("RGB"); k0 = s.width / META["vw"]; c = s.crop(tuple(int(v * k0) for v in box)); k = w / (box[2] - box[0]); h = int((box[3] - box[1]) * k); m = .55 + .45 * q; c = c.resize((int(w * m), int(h * m)), Image.LANCZOS); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(ov); x0, y0 = W / 2 - w * m / 2, cy - h * m / 2; p = 14
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 - p + 6, y0 - p + 16, x0 + w * m + p + 6, y0 + h * m + p + 16), 30, fill=(0, 0, 0, int(130 * q))); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    g.rounded_rectangle((x0 - p, y0 - p, x0 + w * m + p, y0 + h * m + p), 28, fill=(255, 255, 255, 255), outline=(*GR, 255), width=7); ov.paste(c, (int(x0), int(y0))); G(f"{K_}の大きくした行", x0 - p, y0 - p, x0 + w * m + p, y0 + h * m + p)
    for a, b, a1, b1, t in hi:
        e = ease((u - t) / .18)
        if e > 0: g.rounded_rectangle((x0 + (a - box[0]) * k * m, y0 + (b - box[1]) * k * m, x0 + (a1 - box[0]) * k * m, y0 + (b1 - box[1]) * k * m), 20, outline=(*OR, int(255 * e)), width=8)
    im.alpha_composite(ov)
PH = dict(w=490, cx=None, cy=990); YT = 372      # 手前のスマホ（上 485・下 1495）と、題字の高さ
def OVER(im, k, u, d, A, s):
    sageru(im, -64 if k == "nani" else -54 if k == "lasu" and u >= 1.42 else -70 if k == "dare" and 1.30 <= u < 2.06 else 0)      # チップの山が、字幕にかくれないように、絵を少し上げる
    if k == "op":
        if u < 1.36: title(im, "チップありの麻雀", u + .4, WHITE, 92, YT, INK); fuda(im, "七索の次、八索が裏ドラ", .5, .265, u - .66, 50)
        elif u < 2.80: title(im, "3人から、3枚ずつ", u - 1.40, GR, 76, YT)
        else: title(im, "3枚 × 3人 ＝ 9枚", u - 2.80, OR, 84, YT)
    if k == "nani": fuda(im, "点数", .17, .522, u - SAY_("nani", 1), 48); fuda(im, "チップ", .43, .632, u - .15, 48, RED)
    if k == "itsu":
        T4 = (0, .50, SAY_(k, 1), SAY_(k, 1) + .54)
        for (tx, y), t in zip((("一発", 0), ("裏ドラ", 1), ("赤牌", 2), ("役満", 3)), T4): fuda(im, tx, A["itx"], A["ity"][y], u - t, 46, GR, .25)
    if k == "yaku":
        title(im, "5枚 × 3人 ＝ 15枚", u - .10, GR, 76, YT) if u < 1.0 else None
    if k == "lasu":
        fuda(im, "点数は、4位", .5, .195, u - .25, 62, NAVY) if u < 1.38 else fuda(im, "チップ34枚で、1位", .42, .660, u - 1.75, 50, OR, .2)
    if k in KIME and not (k == "naki" and u > 1.28): title(im, KIME[k], u - (SAY_("kime", 2) if k == "kime" else 0), GR, 66, 1248 if k == "naki" else YT)
    if k == "nijuu": fuda(im, "20枚 × 4人 ＝ 80枚", .5, .655, u - SAY_(k, 1), 52, INK)
    if k == "harau":
        m = SAY_(k, 3) - .08; title(im, "ロン　1人から、3枚" if u < m else "ツモ　3人から、3枚ずつ", u - SAY_(k, 1) if u < m else u - m, GR, 66, YT)
        if u < 1.90: fuda(im, "振った人", .80, .40, u - SAY_(k, 2), 48, OR)
    if k == "owari" and "mai" in A:
        for j, (n, (x, y)) in enumerate(zip((29, 13, 34, 4), A["mai"])): fuda(im, f"{n}枚", x + MX[j][0], y + MX[j][1], u - .15 - .12 * j, 44)
        title(im, "29＋13＋34＋4＝80枚", u - SAY_(k, 1), GR, 70, YT)
    if k == "dare":
        a, b = SAY_(k, 1), SAY_(k, 2); fuda(im, "スコア 1位　たくみ", .5, .195, u - .30, 60, NAVY) if u < a - .05 else fuda(im, "チップ 1位　れん", .5, .195, u - a, 60, NAVY) if u < b - .05 else title(im, "合わせた1位は、？", u - b, OR, 80, YT)
    if k == "ap_calc": temae(im, "new", u, .05, **PH); title(im, "そこで、まじゃすこ", u - .12, GR, 78, YT); return True
    if k == "ap_g": temae(im, "new", u, -9, **PH); naka(im, "new", GYO_G, 850, u - .10, [(180, 457, 326, 499, SAY_(k, 1)), (180, 507, 326, 549, SAY_(k, 1) + .40)])
    if k == "ap_rank":
        SUBY["ap_rank"] = "上" if u < RK_ * d else 1410
        if u < RK_ * d: r = META["g_all"][0]; temae(im, "g_all", u, -9, **PH); naka(im, "g_all", (8, r[0] - 1, 338, r[0] + r[1] + 1), 800, u - .05)
        else: title(im, "もも　+2,915G", u - RK_ * d - .05, OR, 84, YT)
    return False
GYO_G = (6, 452, 336, 553); MX = ((0, .045), (0, .04), (0, .04), (0, .04))
KIME = {"kime": "1　何で、何枚？", "naki": "2　鳴いた赤牌は？", "nijuu": "3　最初は、同じ枚数"}
SUBY = {k: "上" for k in ("ap_g", "ap_rank")}; APPS = {"ap_calc": None}      # 4人を残したまま、手前にスマホを出す（OVER）
def CUES():
    o = lambda k, x: at_(k) + x; c = [FO.cue(o("op", .30), "タップ", 6), FO.cue(o("op", .62), "牌", 0)] + [FO.cue(o("op", x), "棒", g) for x, g in ((1.98, -4), (2.44, 0), (2.52, 2), (2.60, 1), (2.72, -3))]
    c += [FO.cue(o("itsu", x), "棒", -4) for x in (.14, .64, SAY_("itsu", 1) + .1, SAY_("itsu", 1) + .62)] + [FO.cue(o("riichi", .56), "棒", 2)]
    c += [FO.cue(o("yaku", x), "棒", g) for x, g in ((.92, -2), (1.28, 0), (1.62, 1))] + [FO.cue(o("yaku", 2.20), "倒牌", 4)] + [FO.cue(o("yaku", x), "棒", g) for x, g in ((2.30, 3), (2.42, 2), (2.58, 0))]
    c += [FO.cue(o("lasu", 2.18), "倒牌", 3)] + [FO.cue(o("lasu", x), "棒", g) for x, g in ((2.28, 2), (2.45, 1), (2.65, -2))] + [FO.cue(o("naki", x), "棒", -5) for x in (.55, 1.55)]
    c += [FO.cue(o("harau", 1.46), "棒", -1)] + [FO.cue(o("harau", SAY_("harau", 3) + .85 + .07 * j), "棒", -2) for j in range(3)]
    return c + [FO.cue(o("ap_calc", .12), "めくる", 0), FO.cue(o("ap_g", .12), "タップ"), FO.cue(o("ap_g", SAY_("ap_g", 1)), "タップ"), FO.cue(o("ap_g", SAY_("ap_g", 1) + .4), "タップ"), FO.cue(o("ap_rank", RK_ * (K["ap_rank"]["t"][1] - K["ap_rank"]["t"][0]) + .05), "拍手", -4)]
KOE = {"lasu": (.01,) * len(K["lasu"]["say"]), "ap_rank": (.01,) * len(K["ap_rank"]["say"])}      # 声のない間を 0.70秒までに
ACTION = tuple(k for k in K if k != "ap_end")

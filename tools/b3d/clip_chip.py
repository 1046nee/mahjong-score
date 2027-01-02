# -*- coding: utf-8 -*-
"""「チップありの麻雀」の、この動画だけの字・数字・スマホ・音（daihon_clip.py が読む）。絵は chiptaku3d.py（hitoire.py --video chiptaku）・画面は daihon_appshot.py chip
**増減は、数字と絵の両方で見せる**（2027-01-02 ユーザーの指定）: 画面の上に、チップの絵が1枚ずつ増える「数え皿」と、大きな数字。3Dの束の上の枚数（_moji）も、同じ時に増える"""
SAY_ = lambda k, j: K[k]["say"][j][0] - K[k]["t"][0]; NAVY = (24, 52, 78); DK = (18, 38, 48); KIN = (255, 222, 110); AKA_ = (216, 56, 46); RK_ = .46
borrow("hen_kit.py", {"temae", "sageru"}); YT, YW = 372, 496      # YT＝ふつうの高さ・YW＝向かいの人の顔が写る絵では、胸の前（顔にかけない）
def mojis(im, A, dx=None):
    """3Dの中の物を指す札と、枚数の丸（場所・大きさ・出る割合は、コマの .json の _moji）"""
    for kd, tx, x, y, r, q, c in A.get("_moji") or ():
        px, py, r_ = x * W, y * H, r * W * min(1.4, q); col = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        if not (0 < px < W and 0 < py < H) or r_ < 8 or (kd == "maru" and not SAFE[0] + 40 < px < SAFE[2] - 20): continue      # 端で切れる丸は出さない（枚数は、皿にある）
        if kd == "maru": r_ = max(r_, 34 * min(1.3, q)); d = ImageDraw.Draw(im); d.ellipse((px - r_ - 6, py - r_ - 6, px + r_ + 6, py + r_ + 6), fill=WHITE); d.ellipse((px - r_, py - r_, px + r_, py + r_), fill=(*col, 255)); ctext(im, px, py - 2, tx, int(r_ * 1.35), WHITE, chk=False)
        else: z = int(max(44, min(84, r * W)) * min(1, q)); e = tw(tx, z) / 2 + z * .42 + 8; px = min(max(px, SAFE[0] + e), SAFE[2] - e); z > 9 and (plate(im, px, py, 2 * e - 16, z * 1.46, DK, 240, int(z * .28)), ctext(im, px, py - 2, tx, z, (*col, 255)))
def maru_chip(d, x, y, r):
    """チップの絵（上から見た形。赤い丸に、白いしま8本と、細い輪）"""
    d.ellipse((x - r, y - r + r * .16, x + r, y + r + r * .16), fill=(120, 24, 20, 255)); d.ellipse((x - r, y - r, x + r, y + r), fill=(*AKA_, 255))
    for i in range(8): d.pieslice((x - r, y - r, x + r, y + r), i * 45 - 9, i * 45 + 9, fill=(251, 246, 234, 255))
    d.ellipse((x - r * .74, y - r * .74, x + r * .74, y + r * .74), fill=(*AKA_, 255), outline=(251, 246, 234, 255), width=max(2, int(r * .09)))
def sara(im, L, u, y=496, r=50, ten=None, gumi=3, tx=None):
    """数え皿: チップが、L の秒に1枚ずつ、はねて乗る。右に、大きな数字。gumi＝何枚ごとに、すき間をあけるか。ten＝(秒, 点数の字) は、皿の下に出す"""
    n = sum(u > t - .10 for t in L); N = len(L)
    if u < L[0] - .25: return
    q = ease((u - L[0] + .25) / .2); st_ = min(r * 1.55, 560 / max(1, N + (N - 1) // gumi * .5)); xs = [i * st_ + (i // gumi) * st_ * .5 for i in range(N)]; w0 = xs[-1] + 2 * r; w = w0 + 220; x0 = W / 2 - w / 2; plate(im, W / 2, y, w + 70, 2 * r + 52, DK, int(236 * q), 30); d = ImageDraw.Draw(im)
    for i, t in enumerate(L):
        x = x0 + r + xs[i]; a = ease((u - t + .10) / .12)
        if a <= 0: d.ellipse((x - r * .8, y - r * .8, x + r * .8, y + r * .8), outline=(255, 255, 255, 90), width=4)
        else: z = 1 + .35 * math.exp(-9 * max(0, u - t)); maru_chip(d, x, y - 60 * (1 - a) ** 2, r * z * (.6 + .4 * a))
    k = max([t for t in L if u >= t], default=L[0]); z = int(104 * (1 + .30 * math.exp(-10 * max(0, u - k)))); cx = x0 + w0 + 124; ctext(im, cx - 26, y - 4, str(n), z if n < 10 else int(z * .86), KIN); ctext(im, cx + 62, y + 20, "枚", 46, WHITE)
    if ten and u >= ten[0]: fuda(im, ten[1], .5, (y + r + 94) / H, u - ten[0], 54, NAVY)
def fuda(im, tx, x, y, u, z=46, col=INK, big=.15):
    q = ease(u / .16)
    if q > .02: z = int(z * (1 + big * math.exp(-9 * max(0, u)))); plate(im, x * W, y * H, tw(tx, z) + 48, z + 32, col, int(238 * q), 14); ctext(im, x * W, y * H - 2, tx, z, (255, 255, 255, int(255 * q)))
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
PH = dict(w=490, cx=None, cy=990); GYO_G = (6, 452, 336, 553)
def jikan():
    """3D（chiptaku3d.py）と同じ秒: チップが1枚ずつ乗る時と、手もとに着く時"""
    k = SAY_; a = k("op", 1); t = k("tumo", 3) - .02; r = k("ron", 1); c = k("ron", 2) + .12; y = k("yaku", 2) + .02
    return dict(op=[a + 1.20 + .50 + .16 * j for j in range(3) for _ in range(3)], kazo=[k("kazo", 0) + .30, k("kazo", 1) + .30, k("kazo", 2) + .42], tumo=[t + .50 + .16 * j for j in range(3) for _ in range(3)], ron=[c + .5] * 3, bai=[k("bai", 2) - .42 + .36 * i for i in range(3)], yaku=[y + .50 + .16 * j for j in range(3) for _ in range(5)])
def zure(L, d=.035): return [t + d * i for i, t in enumerate(L)]      # 皿の上では、少しずつずらして、パラパラと増える
def OVER(im, k, u, d, A, s):
    J = jikan()
    if k == "nani": A = {**A, "_moji": [[q[0], {"点数": "点数 ＋12,000", "チップ": "チップ ＋9枚" if u >= SAY_(k, 2) - .25 else "チップ"}.get(q[1], q[1]), q[2], q[3] - (.016 if q[1] == "点数" else 0), *q[4:]] for q in A.get("_moji") or ()]}
    if k == "bai": A = {**A, "_moji": [[q[0], q[1].replace("から", ""), q[2], q[3] - (.022 if q[0] == "maru" else 0), *q[4:]] for q in A.get("_moji") or ()]}      # 2枚の札が重ならない長さに・丸はチップの上に
    if k not in ("ap_calc", "ap_g", "ap_rank"): mojis(im, A)
    if k == "op": title(im, "チップありの麻雀", u + .4, WHITE, 92, YT, INK) if u < J["op"][0] - .25 else sara(im, zure(J["op"]), u, r=40)
    if k == "kazo": sara(im, J["kazo"], u, y=392, r=62)
    if k == "tumo":
        if u < J["tumo"][0] - .28: title(im, "1人 4,000点 ＋ チップ", u - .30, GR, 66, YW)
        else: sara(im, zure(J["tumo"]), u, r=40, ten=(J["tumo"][0] + .25, "＋12,000点"))
    if k == "ron":
        if u < J["ron"][0] - .28: title(im, "ロン　1人から", u - .15, GR, 74, YW)
        else: sara(im, zure(J["ron"], .09), u, r=62, ten=(J["ron"][0] + .15, "＋12,000点"))
    if k == "bai": title(im, "点数は、同じ 12,000点", u - .15, NAVY, 66, YT) if u < SAY_(k, 1) + .05 else title(im, "ツモは、ロンの3倍！", u - J["bai"][2] - .05, OR, 84, YT) if u >= J["bai"][2] else title(im, "チップは？", u - SAY_(k, 1), GR, 76, YT)
    if k == "yaku":
        if u < J["yaku"][0] - .28: title(im, "大三元", u - .10, OR, 84, YW)
        else: sara(im, zure(J["yaku"], .015), u, r=34, gumi=5, ten=(J["yaku"][0] + .3, "＋48,000点"))
    if k == "lasu": fuda(im, "点数は、4位", .5, .435, u - .25, 64, NAVY) if u < SAY_(k, 2) - .05 else fuda(im, "チップ34枚で、1位", .5, .435, u - SAY_(k, 2), 64, AKA_)
    if k == "naki": title(im, "鳴いた赤牌は、場所しだい", u - SAY_(k, 1), GR, 62, YT)
    if k == "nijuu": title(im, "20枚 × 4人 ＝ 80枚", u - SAY_(k, 1), GR, 60, 436)
    if k == "owari": title(im, "＋9 −7 ＋14 −16 ＝ 0", u - SAY_(k, 3), GR, 60, 436)
    if k == "dare": a, b = SAY_(k, 1), SAY_(k, 2); fuda(im, "スコア 1位　たくみ", .40, .44, u - .30, 60, NAVY) if u < a - .05 else fuda(im, "チップ 1位　れん", .5, .44, u - a, 60, AKA_) if u < b - .05 else title(im, "合わせた1位は？", u - b, OR, 76, 1010)
    if k == "ap_calc": temae(im, "new", u, .05, **PH); title(im, "そこで、まじゃすこ", u - .12, GR, 78, YT); return True
    if k == "ap_g": temae(im, "new", u, -9, **PH); naka(im, "new", GYO_G, 850, u - .10, [(180, 457, 326, 499, SAY_(k, 1)), (180, 507, 326, 549, SAY_(k, 1) + .40)])
    if k == "ap_rank":
        SUBY["ap_rank"] = "上" if u < RK_ * d else 1410
        if u < RK_ * d: r = META["g_all"][0]; temae(im, "g_all", u, -9, **PH); naka(im, "g_all", (8, r[0] - 1, 338, r[0] + r[1] + 1), 800, u - .05)
        else: title(im, "もも　+2,915G", u - RK_ * d - .05, OR, 84, YW)
    if k == "hyosho":
        j = sum(u >= SAY_(k, q) - .02 for q in (1, 2)); title(im, ("スコア 1位　たくみ", "チップ 1位　れん", "総合 1位　もも")[j], u - (SAY_(k, j) if j else .1) + .05, ((47, 111, 192), (179, 38, 46), OR)[j], 78, 360)
    return False
SUBY = {**{k: "上" for k in ("ap_g", "ap_rank")}, "bai": 1420}; APPS = {"ap_calc": None}      # 4人を残したまま、手前にスマホを出す（OVER）
def CUES():
    o = lambda k, x: at_(k) + x; J = jikan(); S_ = SAY_; c = [FO.cue(o("op", S_("op", 1)), "牌", 5), FO.cue(o("op", S_("op", 1) + .36), "倒牌", 0), FO.cue(o("op", S_("op", 1) + .78), "棒", -2)] + [FO.cue(o("nani", S_("nani", j) + x), n, g) for j, x, n, g in ((1, .25, "棒", 0), (2, .05, "棒", 2))]
    for k in ("op", "tumo", "yaku"): L = J[k]; m = len(L) // 3; c += [FO.cue(o(k, L[m * j]), "棒", g) for j, g in enumerate((3, 1, 2))]
    c += [FO.cue(o("kazo", t), n, g) for t, n, g in zip(J["kazo"], ("棒", "棒", "棒"), (2, 3, 4))] + [FO.cue(o("kazo", S_("kazo", 2) + .05), "めくる", 2), FO.cue(o("kazo", S_("kazo", 3) + .15), "ポン", -2)]
    c += [FO.cue(o("tumo", S_("tumo", 1) + x), "棒", -2) for x in (.25, .62, .99)] + [FO.cue(o("ron", S_("ron", 1) + x), "棒", -2) for x in (.18, .38, .58)] + [FO.cue(o("ron", J["ron"][0]), "棒", 3)] + [FO.cue(o("yaku", .46 + .19 * i), "棒", -4 + i) for i in range(5)] + [FO.cue(o("bai", .60), "棒", -1)] + [FO.cue(o("bai", x), "棒", i) for i, x in enumerate(J["bai"])] + [FO.cue(o("bai", J["bai"][2] + .08), "ポン", 0)]
    c += [FO.cue(o("naki", S_("naki", 2) + .38), "棒", 2), FO.cue(o("naki", S_("naki", 3) + .30), "棒", -5)] + [FO.cue(o("nijuu", S_("nijuu", 1) - .2 + .08 * j), "棒", -4) for j in range(4)] + [FO.cue(o("owari", S_("owari", j) + .05), "ピッ", -8) for j in (1, 2)]
    return c + [FO.cue(o("ap_calc", .12), "めくる", 0), FO.cue(o("ap_g", .12), "タップ"), FO.cue(o("ap_g", S_("ap_g", 1)), "タップ"), FO.cue(o("ap_g", S_("ap_g", 1) + .4), "タップ"), FO.cue(o("ap_rank", RK_ * (K["ap_rank"]["t"][1] - K["ap_rank"]["t"][0]) + .05), "拍手", -4)] + [FO.cue(o("hyosho", S_("hyosho", j) + .12), "ポン", -3 + 2 * j) for j in range(3)] + [FO.cue(o("hyosho", S_("hyosho", 2) + .30), "拍手", -2)]
ACTION = tuple(k for k in K if k != "ap_end")

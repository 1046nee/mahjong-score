# -*- coding: utf-8 -*-
"""「麻雀が日本に来るまで」の、この動画だけの所（daihon_clip.py が読む）。絵は tabi3d.py（物）と tabi_hito.py（人）。
**鳥が主役**（2027-01-02）。札は、いつ・どこの話かと、物を指す時だけ。字幕と同じ言葉は、同時に出さない。鳥の場所は、3Dの側（tori_tobu.py）で決まる"""
NOTEAT["akari"] = K["akari"]["say"][4][0] - K["akari"]["t"][0]      # 「1937年ごろ」は、約2,000軒と同時に
BUB = {("cafe", 0): (9, 0, 60), ("ima", 0): (9, 0, 60)}      # ふきだしは、下の OVER で、話す人の上に出す
S_ = lambda k, j: K[k]["say"][j][0] - K[k]["t"][0]
def fd(im, x, y, tx, q, col=INK, z=56, ink=WHITE):
    """物を指す札（白いふち）"""
    if q > .02: e = tw(tx, z) / 2 + 28; x = min(max(x, SAFE[0] + e), SAFE[2] - e); plate(im, x, y, 2 * e, z + 40, col, int(245 * q), 16); ctext(im, x, y - 2, tx, z, (*ink, int(255 * q)))
def ue(im, tx, u, a, b=99, y=400, z=60, col=INK): fd(im, W / 2, y, tx, ease((u - a) / .22) * (1 - ease((u - b) / .18)), col, z)
BUB = {("cafe", 0): (9, 0, 60), ("ima", 0): (9, 0, 60)}
def toshi(u):
    """年の数字。2027 → 1600 へ、だんだん速く戻って、ゆっくり止まる（地球の回り方と同じ）"""
    D = K["toki"]["t"][1] - K["toki"]["t"][0]; x = min(1, max(0, u / (D - .45))); return int(round(2027 - 427 * (x * x * x * (x * (6 * x - 15) + 10))))
SMQ = ((.06, 1.22, .03), (.52, .56, .128), (.78, .50, .130), (.90, .50, .130)); OTO = .90; NYU = (1.34, .060); META = json.load(open(os.path.join(APP, "meta.json"), encoding="utf-8"))      # 鳥がスマホを運ぶ道（tabi_taku.py と同じ）・点数が入り始める秒と、1字の秒
def smaho(im, u, A):
    """鳥が、スマホの上のふちをつかんで下りてくる → 卓の数字が光る → 同じ数字が、まじゃすこに入る → 順位とスコア"""
    T = [q[0] for q in SMQ]; i = 0 if u <= T[0] else len(T) - 2 if u >= T[-1] else max(j for j in range(len(T) - 1) if u >= T[j]); f = min(1, max(0, (u - T[i]) / (T[i + 1] - T[i]))); g = lambda j: SMQ[min(3, max(0, j))][1:]; a, b, c, d_ = g(i - 1), g(i), g(i + 1), g(i + 2)
    x, y = (.5 * (2 * q + (r - p) * f + (2 * p - 5 * q + 4 * r - z) * f * f + (3 * q - p - 3 * r + z) * f ** 3) for p, q, r, z in zip(a, b, c, d_)); v = (u - OTO) / .24; y += .058 * (v * v if 0 < v < 1 else 1 - .16 * 4 * (w_ := (v - 1) / .6) * (1 - w_) if 1 <= v < 1.6 else 1 if v >= 1.6 else 0); j = int((u - NYU[0]) / NYU[1]) if u >= NYU[0] else -1; n = META["in_n"]; e = NYU[0] + NYU[1] * n + .28; nm = "in_pick4" if j < 0 else f"in_t{j:02d}" if j < n else "in_filled" if u < e else "rank"; w = 410; put_phone(im, nm, w, x * W, y * H + 118 + w * 1.03)
    k = j // 3 if 0 <= j < n else 3 if j >= n and u < e else -1
    if k >= 0 and "pt" in A: x, y = A["pt"][f"su{k}"]; x, y, a, b = x * W, y * H, *((236, 92) if k == 0 else (160, 66)); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((x - a / 2, y - b / 2, x + a / 2, y + b / 2), 24, outline=(*OR, 255), width=9); im.alpha_composite(ov)
def OVER(im, k, u, d, A, s):
    F = A.get("fuda3d") or {}
    if k == "op": daimei(im, "麻雀が日本に来るまで", "400年の旅", "400年", u, y=290, z=112)
    if k == "toki": n = toshi(u); z = 104 + (10 if n == 1600 and u < 2.3 else 0); plate(im, W / 2, 352, 430, 138, INK, 235, 24); ctext(im, W / 2, 348, f"{n}年", z, (255, 222, 92) if n == 1600 else WHITE)
    if k == "fuda": ue(im, "1600年ごろ・中国", u, .10, 99, 334, 56)
    if k == "michi":
        for tx, (x, y, a) in F.items(): fd(im, x * W, y * H, tx.strip("\u200b"), a, OR if "東" in tx else (184, 134, 11), 62)
    if k == "yuki": ue(im, "① 1909年ごろ・樺太（からふと）", u, .95, S_(k, 3) - .24, 334, 50)
    if k == "america": a = S_(k, 1); ue(im, "② 1920年代・アメリカ", u, .45, S_(k, 2) - .2, 334, 52)
    if k == "umi":
        for tx, (x, y, a) in F.items(): fd(im, x * W, y * H, tx.strip("\u200b"), a, OR, 62)
    if k == "cafe":
        ue(im, "② 1923年ごろ・東京", u, .08, 99, 334, 52); h = A.get("G")
        if h: bubble(im, h, "ポンって、何だ？", u - .55, 60, -190, till=S_(k, 2) - .75)
    if k == "machi":
        p = S_(k, 1) - .06; e = d - .1
        for tx, (x, y, a) in F.items(): c = "チー" in tx; on = c and u > p; fd(im, x * W, y * H, "チーが取る" if on else tx.strip("\u200b"), a, OR if on else INK, 54)
        ue(im, "今のルールは、ポンが優先", u, S_(k, 2) - .05, e, 334, 54)
    if k == "riichi":
        for tx, (x, y, a) in F.items(): fd(im, x * W, y * H, tx.strip("\u200b"), a, INK, 52)
    if k == "ima": bubble(im, (.70, .60), "ツモ！", u - S_(k, 2) - .36, 92, -150)
    if k == "harau": ue(im, "1,000点棒 × 3本", u, .95, 99, 424, 60, GR)
    if k == "top": ue(im, "＋3,000点", u, K[k]["say"][-1][0] + K[k]["say"][-1][1] - K[k]["t"][0] + .12, 99, 1290, 84, (184, 134, 11))
    if k == "deji": smaho(im, u, A)
    return False
def CUES():
    a = lambda k, x: at_(k) + x; c = [FO.cue(a("op", .05), "牌"), FO.cue(a("op", .90), "置く", 1), FO.cue(a("op", 1.45), "布", 2)]
    hane = lambda k, t0, n, g=-7: [FO.cue(a(k, t0 + .31 * i), "布", g) for i in range(n)]      # 羽ばたき
    c += [FO.cue(a("mawaru", .25), "めくる", 0)] + hane("mawaru", 1.22, 5, -1) + [FO.cue(a("toki", .05), "シュー", -2)] + hane("toki", .2, 4) + [FO.cue(a("toki", 2.05), "ポン", 0)] + hane("fuda", .05, 3) + [FO.cue(a("fuda", .35), "紙", 2)]
    c += hane("hone", .05, 3) + [FO.cue(a("hone", S_("hone", 1) + .22 + .34 * j), "牌", 3) for j in range(3)] + [FO.cue(a("michi", S_("michi", 1) - .1), "キラ", -3), FO.cue(a("michi", S_("michi", 1) + .30), "キラ", -1)] + hane("yuki", .05, 3) + [FO.cue(a("yuki", 1.40), "置く", 3)] + [FO.cue(a("yuki", S_("yuki", 3)), "牌", -4)]
    c += [FO.cue(a("america", .02), "シュー", -3)] + hane("america", .1, 3) + [FO.cue(a("america", S_("america", 2) + .64), "めくる", 2)] + [FO.cue(a("umi", .02), "シュー", -3)] + hane("umi", .1, 5) + [FO.cue(a("umi", K["umi"]["t"][1] - K["umi"]["t"][0] - .45), "キラ", -2)] + hane("cafe", .05, 2) + [FO.cue(a("cafe", S_("cafe", 2) + .1 + .08 * j), "牌", -2) for j in (0, 2, 4)] + [FO.cue(a("machi", .60), "牌", 3), FO.cue(a("machi", S_("machi", 1) + .05), "牌", 4)]
    c += hane("akari", .9, 3) + [FO.cue(a("akari", S_("akari", 2)), "ピッ", -6), FO.cue(a("akari", S_("akari", 3) + .1), "キラ", -2)] + hane("riichi", .05, 3) + [FO.cue(a("riichi", .40), "牌", 1), FO.cue(a("riichi", .68), "棒", 2), FO.cue(a("riichi", S_("riichi", 1) + .6), "牌", 2)]
    i_ = S_("ima", 2) - .10; c += hane("ima", .05, 4, -5) + [FO.cue(a("ima", i_), "キラ", 2), FO.cue(a("ima", i_ + .03), "牌", 5), FO.cue(a("ima", i_ + .46), "倒牌", 1)] + [FO.cue(a("harau", x), "棒", 0) for x in (.74, .92, 1.10)] + [FO.cue(a("top", .45), "棒", 1), FO.cue(a("top", .75), "ピッ", 0)]
    return c + hane("deji", .05, 4, -2) + [FO.cue(a("deji", OTO + .24), "置く", 1)] + [FO.cue(a("deji", NYU[0] + .18 * j), "タップ", -3) for j in range(3)] + [FO.cue(a("deji", NYU[0] + .54 + .30), "ポン", 2)] + hane("ap_end", .1, 4)
ACTION = ("op", "mawaru", "toki", "fuda", "hone", "michi", "yuki", "america", "umi", "cafe", "machi", "akari", "kieru", "riichi", "ima", "harau", "top", "deji")

# -*- coding: utf-8 -*-
"""「麻雀の集計係あるある」の、この動画だけの所（daihon_clip.py が読む）。絵は shukei_hito.py（hitoire.py --video shukei）・画面は daihon_appshot.py shukei（rireki.png＝6試合ためた画面の全体。meta.json）。
**上に、8つの丸は出さない**（2027-01-01 ユーザーの指定）。1つのあるあるに、大きな番号を1つだけ。
8つ目（写真は、LINEへ）は、ここで描くトークの画面（架空のアプリ。どのアプリにも似せない）"""
SAY_ = lambda k, j: K[k]["say"][j][0] - K[k]["t"][0]
BUB = {(k, j): (9, 0, 60) for k, j in (("op", 0), ("a2", 0), ("a7", 0), ("a7", 1), ("ochi", 0))}      # 9＝OVER で、場所を決めて出す
borrow("hen_kit.py", {"temae", "sageru"}); SUBY = {}; NOTEAT = {"a1": .3}
NANI = ("見ただけで分かる", "表が、消える", "マイナス、書く？", "自分の字が…", "たす？ ひく？", "ちょうど 10.0", "1位に、お願い", "写真は、消える"); FUKU4 = ((0, "友達の家でも"), (.5, "会社でも"), (1.0, "学校でも"), (1.5, "旅館でも"))
def mojis(im, A):
    """3Dの中の物を指す札（場所・大きさ・出る割合は、コマの .json の _moji）"""
    for kd, tx, x, y, r, q, c in A.get("_moji") or ():
        px, py, z = x * W, y * H, int(max(46, min(120, r * W)) * min(1.15, q)); col = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        if z < 10: continue
        e = tw(tx, z) / 2 + z * .42; px = min(max(px, SAFE[0] + e), SAFE[2] - e); plate(im, px, py, 2 * e, z * 1.46, OR if kd == "oita" else INK, 245, int(z * .28)); ctext(im, px, py - 2, tx, z, (*col, 255))
def bango(im, n, u, c=GR):
    """大きな番号と、あるあるの名前（1行）"""
    q = ease(u / .18); z = 1 + .35 * math.exp(-9 * u); s = NANI[n - 1]; t = 66; w = tw(s, t); x0 = W / 2 - (w + 170) / 2; r = 66 * z * q
    if q <= 0: return
    plate(im, W / 2 + 50, 352, w + 130, 112, c, int(245 * q), 22); ctext(im, x0 + 148 + w / 2, 350, s, t, (*WHITE, int(255 * q))); d = ImageDraw.Draw(im); d.ellipse((x0 + 48 - r - 7, 352 - r - 7, x0 + 48 + r + 7, 352 + r + 7), fill=WHITE); d.ellipse((x0 + 48 - r, 352 - r, x0 + 48 + r, 352 + r), fill=(231, 86, 32)); ctext(im, x0 + 48, 349, str(n), max(12, int(96 * z * q)), WHITE, chk=False)
def shiki(im, u):
    """その1の式: 35,000点 → ＋5.0 ／ 1位の点 → ＋50.0 ／ ＋55.0（30,000点返し・ウマ10-30・オカ20。アプリの画面の1位 +61.2 と、同じ決まり）"""
    b = SAY_("a1", 1)
    for (l, r_), t0, y in ((("35,000点", "＋5.0"), .35, 492), (("1位の点", "＋50.0"), .80, 616)):
        q = ease((u - t0) / .18)
        if q > 0: a = (255, 255, 255, int(255 * q)); plate(im, 540, y, 760, 96, INK, int(235 * q), 18); ctext(im, 350, y - 2, l, 64, a); ctext(im, 540, y - 2, "→", 60, a); ctext(im, 742, y - 2, r_, 68, (150, 232, 255, int(255 * q)))
    q = ease((u - b) / .16); z = int((118 + 40 * math.exp(-8 * max(0, u - b))) * max(.1, q)); q > 0 and (plate(im, 540, 770, tw("＋55.0", 118) + 90, 150, (120, 84, 8), 245, 24), ctext(im, 540, 767, "＋55.0", z, (255, 226, 122, 255)))
def kakudai(im, name, y0, y1, cy, q, w=780, x0=0, x1=None):
    """スマホの画面の一部（アプリの座標 y0〜y1）を、大きく写した帯。数字が読めるように"""
    if q <= .02: return
    s = screen(name) if isinstance(name, str) else name; c = s.convert("RGB").crop((int(x0 * KS), int(y0 * KS), int((x1 or META["vw"]) * KS), int(y1 * KS))); z = w * (.55 + .45 * q); h = z * c.height / c.width; c = c.resize((int(z), int(h)), Image.LANCZOS); m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 22, fill=255); x, y = int(W / 2 - z / 2), int(cy - h / 2); ImageDraw.Draw(im).rounded_rectangle((x - 9, y - 9, x + c.width + 9, y + c.height + 9), 30, fill=(*OR, 255)); im.paste(c, (x, y), m)
def OVER(im, k, u, d, A, s):
    if k == "a1": sageru(im, -170)      # 3人の体が、字幕にかくれないように
    mojis(im, A)
    if k == "op":
        if u < 2.04: title(im, "麻雀の集計係あるある", u + .4, WHITE, 78, 340, INK); t0, tx = [q for q in FUKU4 if u >= q[0]][-1]; title(im, tx, u - t0 + (.4 if not t0 else .1), GR, 66, 498)      # 動画の題は、1コマ目から
        bubble(im, A.get("D") and (A["D"][0] + .04, A["D"][1] - .01), "よろしく！", u - 2.24, 54, -120, till=.70)
    if k[0] == "a" and k[1:].isdigit() and k != "a8": bango(im, int(k[1:]), u, GR if k not in ("a6", "a7") else (150, 52, 16))
    if k == "a1": shiki(im, u)
    if k == "a2": bubble(im, A.get("B"), "見せて！", u - .15, 50, -120, till=.75); bubble(im, A.get("D"), "わたしも！", u - .95, 44, -120, till=.70); A.get("C") and yoko(im, A["C"], "表、どこ！？", u - 1.95, 46)
    if k == "a7": bubble(im, (.30, .30), "-10.0、させて！", u - .35, 52, -40, till=SAY_("a7", 1) - .40); bubble(im, (.72, .40), "なんで！？", u - SAY_("a7", 1) - .45, 62, -100)
    if k == "ochi": bubble(im, A.get("C"), "手が、勝手に…", u - .55, 62, -155)
    if k == "a8": a8t_(im, u, d)
    if k == "ap_calc": temae(im, "in_pick4", u, .05, 470, None, 805)
    if k == "ap_in": ap_in_(im, u)
    if k == "ap_mina":
        v = SAY_("ap_mina", 1); u < v - .1 and title(im, "全員のスマホに、同じ表", u, GR, 64, 340)
        if u >= v - .12: temae(im, rireki(u - v), u, v - .12, 470, None, 805); kakudai(im, "rireki", 448, 785, 790, ease((u - v - .95) / .2))
    return False
def yoko(im, p, tx, u, z):
    """顔の右横の吹き出し（しっぽは左の本人へ）"""
    k = ease(u / .18); w = tw(tx, z) + 50; h = z + 46; x = SAFE[2] - w / 2; y = max(490, p[1] * H)
    if k <= .01: return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); l = x - w / 2; ImageDraw.Draw(ov).polygon([(l + 4, y - 18), (l + 4, y + 18), (l - 34, y + 6)], fill=(*WHITE, int(250 * k))); im.alpha_composite(ov); plate(im, x, y, w, h, WHITE, int(250 * k), 26); ctext(im, x, y - 2, tx, z, (*INK, int(255 * k)))
def ap_in_(im, u):
    L = uchi_(); t, n, j = [x for x in L if u >= x[0]][-1]; ph = screen(n); temae(im, n, 9, .0, 470, None, 805); F = META["in_field"]; R_ = META["rows"][0]
    if "_t" in n: y = F[j][1]; kakudai(im, n, y - 30, y + 30, 700 + 80 * j, 1)
    elif n == "in_filled": y = F[3][1]; kakudai(im, n, y - 30, y + 30, 940, ease((u - t) / .15))
    elif n == "rank": kakudai(im, n, R_[0] - 3, R_[0] + R_[1] * 2 + 2, 800, ease((u - t - .25) / .18))
def rireki(u):
    """6試合ためた成績の画面を、下へ送る: 総合順位 → 1試合ごとの結果"""
    s = screen("rireki"); y = int(okuri(u, (-9, 0), (.40, 390)) * KS); y = max(0, min(s.height - 1584, y)); o = s.convert("RGB").crop((0, y, 780, y + 1584)); return o
_P = {}
def gamen(okutta, tsuki, kieta):
    """トークの画面。okutta＝写真を送った進み・tsuki＝日付・kieta＝写真が見られなくなった進み"""
    s = Image.new("RGBA", (780, 1584), (226, 236, 232, 255)); g = ImageDraw.Draw(s); g.rectangle((0, 0, 780, 150), fill=(24, 84, 96)); g.text((390, 96), "いつもの麻雀（4）", font=font(50, 800), fill=WHITE, anchor="mm")
    g.rounded_rectangle((250, 186, 530, 262), 34, fill=(180, 200, 195)); g.text((390, 223), tsuki, font=font(46, 800), fill=(30, 60, 62), anchor="mm")
    def fuki(x0, y0, x1, y1, c): g.rounded_rectangle((x0, y0, x1, y1), 34, fill=c)
    fuki(40, 300, 560, 416, WHITE); g.text((80, 357), "おつかれさま！", font=font(54, 700), fill=INK, anchor="lm")
    if okutta > 0:
        if "ph" not in _P: h = Image.open(os.environ["SHEET_HOOK"]).convert("RGB"); w0, h0 = h.size; q = min(w0, h0); _P["ph"] = h.crop(((w0 - q) // 2, (h0 - q) // 2, (w0 + q) // 2, (h0 + q) // 2)).resize((600, 600), Image.LANCZOS)
        q = ease(okutta); z = max(8, int(600 * (.5 + .5 * q))); f = _P["ph"].resize((z, z)); gr = Image.new("RGB", (z, z), (188, 196, 194)); d = ImageDraw.Draw(gr)
        if z > 400: d.rounded_rectangle((z / 2 - 80, z / 2 - 130, z / 2 + 80, z / 2), 12, outline=(110, 122, 120), width=9); d.line((z / 2 - 100, z / 2 + 24, z / 2 + 100, z / 2 - 150), fill=(110, 122, 120), width=9); d.text((z / 2, z / 2 + 90), "表示できません", font=font(66, 800), fill=(70, 82, 80), anchor="mm")
        f = Image.blend(f, gr, max(0, min(1, kieta))); m = Image.new("L", (z, z), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, z - 1, z - 1), 30, fill=int(255 * q)); s.paste(f, (740 - z, 460), m)
        if okutta > .9: fuki(230, 1096, 740, 1216, (176, 226, 206)); g.text((485, 1155), "今日の成績です", font=font(54, 700), fill=INK, anchor="mm")
    return s.convert("RGB")
def a8t_(im, u, d):
    a, b, c = SAY_("a8", 1), SAY_("a8", 2) - .10, SAY_("a8", 3); M = ("今日", "1か月前", "2か月前", "3か月前"); n = 0 if u < b else min(3, int((u - b) / .13)); temae(im, gamen(sg(u, a - .35, a - .05), M[n], sg(u, c - .12, c + .10)), u, .02, 470, None, 805)
    q = ease(u / .18); r = 66 * q; x, y = 196, 372; dr = ImageDraw.Draw(im); q > .05 and (dr.ellipse((x - r - 7, y - r - 7, x + r + 7, y + r + 7), fill=WHITE), dr.ellipse((x - r, y - r, x + r, y + r), fill=(*OR, 255)), ctext(im, x, y - 3, "8", max(12, int(96 * q)), WHITE, chk=False))
def uchi_():
    """[(秒, 画面, 何人目)]。声（3人分を・残りの1人も・計算も）に合わせる"""
    o, t = [(0, "in_pick4", 0)], .22; n = META["in_n"]; g = (SAY_("ap_in", 1) - .12 - t) / n
    for i in range(n): o.append((t, f"in_t{i:02d}", min(2, [0, 0, 0, 1, 1, 1, 2, 2, 2][i]))); t += g
    return o + [(SAY_("ap_in", 1) + .05, "in_filled", 3), (SAY_("ap_in", 2) - .05, "rank", 0)]
APPS = {"ap_calc": None}      # 部屋と4人を残したまま、手前にスマホを出す（OVER）
def CUES():
    c = [FO.cue(at_("op"), "ポン", -10)] + [FO.cue(at_("op") + x, "ポン", -8) for x in (.5, 1.0, 1.5)] + [FO.cue(at_("op") + 2.06, "布", -2), FO.cue(at_("op") + 3.0, "置く", 0), FO.cue(at_("op") + SAY_("op", 4) + .35, "ピッ", -2)] + [FO.cue(at_("a1") + .35, "ピッ", -6), FO.cue(at_("a1") + .80, "ピッ", -6), FO.cue(at_("a1") + SAY_("a1", 1), "キラ", -4)] + [FO.cue(at_("a2") + x, "紙", -2) for x in (.15, .78, 1.38)]
    c += [FO.cue(at_("a3") + .30, "紙"), FO.cue(at_("a4") + .05, "紙", -2), FO.cue(at_("a5") + .95, "ピッ", 2), FO.cue(at_("a5") + SAY_("a5", 1) + .25, "ピッ", -4), FO.cue(at_("a6") + SAY_("a6", 3) + .60, "置く", 0), FO.cue(at_("a7") + .30, "布", -2), FO.cue(at_("a7") + SAY_("a7", 1) + .35, "ポン", -4), FO.cue(at_("a8") + SAY_("a8", 1) - .1, "タップ"), FO.cue(at_("a8") + SAY_("a8", 3) - .1, "タップ")]
    return c + [FO.cue(at_("a8") + SAY_("a8", 2) - .05 + .13 * j, "めくる", -8) for j in range(3)] + [FO.cue(at_("ap_calc") + .25, "紙", -4)] + [FO.cue(at_("ap_in") + q[0], "タップ", -5) for q in uchi_()[1:]] + [FO.cue(at_("ap_mina") + .2, "布", -4), FO.cue(at_("ap_mina") + SAY_("ap_mina", 1), "めくる", -4)] + [FO.cue(at_("ochi") + .60 + .62 * j, "置く", -7) for j in range(3)]
ACTION = ("op", "a1", "a2", "a3", "a4", "a5", "a6", "a7", "a8", "ap_calc", "ap_in", "ap_mina", "ochi")

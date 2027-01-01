# -*- coding: utf-8 -*-
"""「麻雀の集計係あるある」の、この動画だけの所（daihon_clip.py が読む）。絵は shukei_hito.py（hitoire.py --video shukei）・画面は daihon_appshot.py shukei。
8つ目（写真は、LINEへ）は、ここで描くトークの画面（架空のアプリ。どのアプリにも似せない）"""
SAY_ = lambda k, j: K[k]["say"][j][0] - K[k]["t"][0]
BUB = {("op", 0): (9, 0, 60), ("a2", 0): (9, 0, 60), ("a7", 0): (9, 0, 60), ("a7", 1): (9, 0, 60), ("ochi", 0): (9, 0, 60)}      # 9＝OVER で、場所を決めて出す
borrow("hen_kit.py", {"temae", "sageru"}); SAGE8 = dict(a1=125, a2=165, a7=90, ap_calc=170, ap_mina=130, ochi=70); CHECK = {**{n: ("ap_in", 1.9 + .14 * i) for i, n in enumerate((1, 3, 5, 6, 7))}, **{n: ("ap_mina", 1.2 + .16 * i) for i, n in enumerate((2, 4, 8))}}      # まじゃすこで、直る場面と秒
def maru8(im, k, u):
    """8つの丸。1つ進むたびに、その場面の絵で埋まり、最後にチェックが付く"""
    t = K[k]["t"][0] + u; r = 46; g = 14; x = 540 - (8 * 2 * r + 7 * g) / 2 + r; y = 352; t_ = t - K["op"]["t"][0] - 2.6; plate(im, 540, y, 8 * (2 * r + g) + 16, 2 * r + 30, INK, int(200 * ease(t_ / .2)), 24)
    for n in range(1, 9):
        de = ease((t_ - .06 * n) / .18); a = K[f"a{n}"]["t"]; on = t >= a[0]; c, d = CHECK[n]; q = t - K[c]["t"][0] - d
        if de > .05:
            z = r * de * (1 + (.30 * math.exp(-7 * (t - a[0])) if on else 0) + (.25 * math.exp(-8 * q) if q > 0 else 0)); dr = ImageDraw.Draw(im); dr.ellipse((x - z, y - z, x + z, y + z), fill=(70, 96, 104, 255))
            if on:
                if n not in _M8: f = load(FR[int(np.argmin(np.abs(FN - (a[0] + (a[1] - a[0]) * (.30 if n == 8 else .72)) * 30)))][1]).convert("RGB"); w = f.width; s = int(w * .74); cx, cy = w // 2, int(f.height * .42); _M8[n] = f.crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2)).resize((160, 160), Image.LANCZOS)
                e = int(2 * z) - 6; h = _M8[n].resize((e, e), Image.LANCZOS); m = Image.new("L", (e * 2, e * 2), 0); ImageDraw.Draw(m).ellipse((0, 0, e * 2 - 1, e * 2 - 1), fill=255); im.paste(h, (int(x - e / 2), int(y - e / 2)), m.resize((e, e), Image.LANCZOS))
            now = a[0] <= t < a[1]; dr.ellipse((x - z, y - z, x + z, y + z), outline=OR if now else WHITE, width=7 if now else 4)
            if q > 0: dr.ellipse((x - z, y - z, x + z, y + z), fill=(*GR, 255), outline=WHITE, width=4); w = min(1, q / .15); P = [(x - 20, y + 2), (x - 6, y + 17), (x + 22, y - 16)]; dr.line([P[0], P[1]] + ([P[2]] if w >= 1 else []), fill=WHITE, width=10, joint="curve")
            elif not on: ctext(im, x, y - 2, str(n), 46, (200, 216, 220))
        x += 2 * r + g
_M8 = {}; NANI = ("見ただけで分かる", "表が、消える", "マイナスの書き方", "自分の字が読めない", "たす・ひくの間違い", "ちょうど 10.0 ずれる", "1位から、引く", "写真が、見られない"); FUKU4 = ((0, "友達の家でも"), (.5, "会社でも"), (1.0, "学校でも"), (1.5, "旅館でも"))
def OVER(im, k, u, d, A, s):
    sageru(im, SAGE8.get(k, 0))      # 人の顔と式を、上の丸と札の下へ
    if k == "op":
        if u < 2.6: title(im, "麻雀の集計係あるある", u + .4, WHITE, 78, 352, INK)
        if u < 2.05: t0, tx = [q for q in FUKU4 if u >= q[0]][-1]; title(im, tx, u - t0 + (.4 if not t0 else .1), GR, 68, 512)
        bubble(im, (.24, .40), "よろしく！", u - 2.30, 64, -150, till=1.0)      # 動画の題は、1コマ目から
    if k[0] == "a" and k[1:].isdigit(): title(im, f"{k[1:]}　{NANI[int(k[1:]) - 1]}", u + .1, GR if k not in ("a6", "a7", "a8") else OR, 62, 482)
    if k == "a2": bubble(im, (.80, .48), "ちょっと見せて！", u - .15, 60, -150, till=1.1); bubble(im, (.22, .55), "ちょっと見せて！", u - 1.35, 60, -150)
    if k == "a7": bubble(im, (.36, .41), "-10.0、させて！", u - .35, 62, -150, till=1.0); bubble(im, (.80, .52), "なんで！？", u - 1.42, 66, -140)
    if k == "ochi": bubble(im, (.50, .365), "手が、勝手に…", u - .55, 62, -150)
    if k == "a8": a8t_(im, u, d)
    if k == "ap_in": q = [x for x in uchi_() if u >= x[0]][-1]; temae(im, q[1], u, .05, 400, None, 1005); title(im, "計算は、全部、自動", u, GR, 62, 482)
    if k == "ap_mina": title(im, "全員のスマホに、同じ表", u, GR, 62, 482); temae(im, "rank", u, 1.55, 400, None, 1005)
    if k != "ap_end" and (k != "op" or u > 2.6): maru8(im, k, u)
    return False
_P = {}
def gamen(okutta, tsuki, kieta):
    """トークの画面。okutta＝写真を送った進み・tsuki＝日付・kieta＝写真が見られなくなった進み"""
    s = Image.new("RGB", (780, 1584), (226, 236, 232)); g = ImageDraw.Draw(s); s = s.convert("RGBA"); g = ImageDraw.Draw(s); g.rectangle((0, 0, 780, 150), fill=(24, 84, 96)); g.text((390, 96), "いつもの麻雀（4）", font=font(46, 800), fill=WHITE, anchor="mm")
    g.rounded_rectangle((290, 190, 490, 246), 28, fill=(180, 200, 195)); g.text((390, 217), tsuki, font=font(34, 700), fill=(30, 60, 62), anchor="mm")
    def fuki(x0, y0, x1, y1, c): g.rounded_rectangle((x0, y0, x1, y1), 34, fill=c)
    fuki(40, 290, 500, 396, WHITE); g.text((80, 343), "おつかれさま！", font=font(42, 700), fill=INK, anchor="lm")
    if okutta > 0:
        if "ph" not in _P: h = Image.open(os.environ["SHEET_HOOK"]).convert("RGB"); w0, h0 = h.size; q = min(w0, h0); _P["ph"] = h.crop(((w0 - q) // 2, (h0 - q) // 2, (w0 + q) // 2, (h0 + q) // 2)).resize((520, 520), Image.LANCZOS)
        q = ease(okutta); z = max(8, int(520 * (.5 + .5 * q))); f = _P["ph"].resize((z, z)); gr = Image.new("RGB", (z, z), (188, 196, 194)); d = ImageDraw.Draw(gr)
        if z > 400: d.rounded_rectangle((z / 2 - 70, z / 2 - 96, z / 2 + 70, z / 2 + 16), 12, outline=(120, 132, 130), width=8); d.line((z / 2 - 90, z / 2 + 40 - 20, z / 2 + 90, z / 2 - 116), fill=(120, 132, 130), width=8); d.text((z / 2, z / 2 + 90), "表示できません", font=font(44, 800), fill=(92, 104, 102), anchor="mm")
        f = Image.blend(f, gr, max(0, min(1, kieta))); m = Image.new("L", (z, z), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, z - 1, z - 1), 30, fill=int(255 * q)); s.paste(f, (740 - z, 440), m)
        fuki(300, 1000, 740, 1106, (176, 226, 206)) if okutta > .9 else None; okutta > .9 and g.text((520, 1053), "今日の成績です", font=font(42, 700), fill=INK, anchor="mm")
    return s.convert("RGB")
def a8_(im, u, d):
    a, b, c = SAY_("a8", 1), SAY_("a8", 2) - .10, SAY_("a8", 3); M = ("今日", "1か月前", "2か月前", "3か月前"); n = 0 if u < b else min(3, int((u - b) / .13)); P = scr(im, gamen(sg(u, a - .35, a - .05), M[n], sg(u, c - .12, c + .10)), 0, 0, (290, 330, (u - c + .30) / .25) if c - .30 <= u < c - .05 else None)
    head(im, "あるある 8／8", "写真を、トークに送っておく" if u < b else "あとで開いてみると…" if u < c else "もう、見られない", u + .3 if u < b else u - b if u < c else u - c)
def a8t_(im, u, d):
    a, b, c = SAY_("a8", 1), SAY_("a8", 2) - .10, SAY_("a8", 3); M = ("今日", "1か月前", "2か月前", "3か月前"); n = 0 if u < b else min(3, int((u - b) / .13)); temae(im, gamen(sg(u, a - .35, a - .05), M[n], sg(u, c - .12, c + .10)), u, .02, 400, None, 1005)
def uchi_():
    o, t = [(0, "in_pick4")], .45
    for n in range(META["in_n"]): o.append((t, f"in_t{n:02d}")); t += .13 + (.08 if n % 3 == 2 else 0)
    return o + [(t + .10, "in_filled"), (t + .55, "rank")]
def in_(im, u, d):
    o, t = [(0, "in_pick4", None)], .10
    for n in range(META["in_n"]): o.append((t, f"in_t{n:02d}", META["in_field"][n // 3] if n % 3 == 0 else None)); t += .15 + (.10 if n % 3 == 2 else 0)
    q = [x for x in o if u >= x[0]][-1]; scr(im, q[1], 0, 0, (*q[2], (u - q[0]) / .18) if q[2] else None); head(im, "点数を、入れるだけ", "計算は、全部、自動", u)
def zero_(im, u, d): t = SAY_("ap_zero", 1); P = scr(im, "in_typed" if u < t else "in_filled"); y = META["in_field"][3][1]; ring(im, P, 8, y - 27, META["vw"] - 8, y + 27, OR, ease((u - t) / .2)); head(im, "残りの1人は、自動", "だから、合計はいつも0", u)
def mina_(im, u, d): scr(im, "rank"); head(im, "全員のスマホに、同じ表" if u < SAY_("ap_mina", 1) else "前の成績も、いつでも", "「ちょっと見せて」が、いらない" if u < SAY_("ap_mina", 1) else "トークをさかのぼらなくていい", u if u < SAY_("ap_mina", 1) else u - SAY_("ap_mina", 1))
def iri_(im, u, d): iri(im, "in_pick4", u); head(im, "そこで、まじゃすこ", "ダウンロードなしで、すぐ使える", u - .1)
APPS = {"ap_calc": None}      # 部屋と4人を残したまま、手前にスマホを出す（OVER）
def CUES():
    c = [FO.cue(at_("op"), "ポン", -10)] + [FO.cue(at_("op") + x, "ポン", -8) for x in (.5, 1.0, 1.5, 2.0)] + [FO.cue(at_("op") + 2.1, "布", -2), FO.cue(at_("op") + 3.02, "置く", -2), FO.cue(at_("op") + 3.5, "ブーン", -2)] + [FO.cue(at_(s) + d, "キラ", -5) for s, d in CHECK.values()] + [FO.cue(at_("a1") + .25, "ピッ", -6), FO.cue(at_("a1") + .62, "ピッ", -6), FO.cue(at_("a1") + SAY_("a1", 1) - .05, "キラ", -2)] + [FO.cue(at_("a2") + x, "紙", -2) for x in (.1, .6, 1.1, 1.6)]
    c += [FO.cue(at_("a3") + .30, "紙"), FO.cue(at_("a4") + .60, "ポン", -4), FO.cue(at_("a5") + .24, "ピッ"), FO.cue(at_("a5") + .82, "ピッ"), FO.cue(at_("a5") + 1.36, "ピッ", 2), FO.cue(at_("a6") + .84, "ドン", -6), FO.cue(at_("a7") + .30, "布", -2), FO.cue(at_("a7") + 1.30, "ポン", -4), FO.cue(at_("a8") + SAY_("a8", 1) - .1, "タップ"), FO.cue(at_("a8") + SAY_("a8", 3) - .25, "タップ")]
    return c + [FO.cue(at_("a8") + SAY_("a8", 2) - .05 + .13 * j, "めくる", -8) for j in range(3)] + [FO.cue(at_("ap_calc") + .55 + .085 * j, "ピッ", -6) for j in range(0, 8, 2)] + [FO.cue(at_("ap_calc") + 1.25, "キラ", 0)] + [FO.cue(at_("ap_in") + q[0], "タップ", -5) for q in uchi_()[1:]]
ACTION = ("op", "a1", "a2", "a3", "a4", "a5", "a6", "a7", "a8", "ap_calc", "ap_in", "ap_mina", "ochi")

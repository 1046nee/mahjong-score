# -*- coding: utf-8 -*-
"""「麻雀の集計係あるある」の、この動画だけの所（daihon_clip.py が読む）。絵は shukei_hito.py（hitoire.py --video shukei）・画面は daihon_appshot.py shukei。
8つ目（写真は、LINEへ）は、ここで描くトークの画面（架空のアプリ。どのアプリにも似せない）"""
SAY_ = lambda k, j: K[k]["say"][j][0] - K[k]["t"][0]
BUB = {("op", 0): (9, 0, 60), ("a2", 0): (9, 0, 60), ("a7", 0): (9, 0, 60), ("a7", 1): (9, 0, 60), ("ochi", 0): (9, 0, 60)}      # 9＝OVER で、場所を決めて出す
def OVER(im, k, u, d, A, s):
    if k == "op": title(im, "麻雀の集計係あるある", u + .4, WHITE, 78, 352, INK); bubble(im, (.24, .37), "よろしく！", u - 1.02, 64, -150, till=1.3)      # 動画の題は、1コマ目から
    if k[0] == "a" and k[1:].isdigit(): title(im, f"あるある {k[1:]}／8", u + .3, GR, 70, 352)
    if k == "a2": bubble(im, (.80, .40), "ちょっと見せて！", u - .15, 60, -150, till=1.1); bubble(im, (.22, .47), "ちょっと見せて！", u - 1.35, 60, -150)
    if k == "a7": bubble(im, (.36, .36), "-10.0、させて！", u - .35, 62, -150, till=1.0); bubble(im, (.80, .47), "なんで！？", u - 1.42, 66, -140)
    if k == "ochi": bubble(im, (.50, .33), "手が、勝手に…", u - .55, 62, -150)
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
def in_(im, u, d):
    o, t = [(0, "in_pick4", None)], .10
    for n in range(META["in_n"]): o.append((t, f"in_t{n:02d}", META["in_field"][n // 3] if n % 3 == 0 else None)); t += .15 + (.10 if n % 3 == 2 else 0)
    q = [x for x in o if u >= x[0]][-1]; scr(im, q[1], 0, 0, (*q[2], (u - q[0]) / .18) if q[2] else None); head(im, "点数を、入れるだけ", "計算は、全部、自動", u)
def zero_(im, u, d): t = SAY_("ap_zero", 1); P = scr(im, "in_typed" if u < t else "in_filled"); y = META["in_field"][3][1]; ring(im, P, 8, y - 27, META["vw"] - 8, y + 27, OR, ease((u - t) / .2)); head(im, "残りの1人は、自動", "だから、合計はいつも0", u)
def mina_(im, u, d): scr(im, "rank"); head(im, "全員のスマホに、同じ表" if u < SAY_("ap_mina", 1) else "前の成績も、いつでも", "「ちょっと見せて」が、いらない" if u < SAY_("ap_mina", 1) else "トークをさかのぼらなくていい", u if u < SAY_("ap_mina", 1) else u - SAY_("ap_mina", 1))
def iri_(im, u, d): iri(im, "in_pick4", u); head(im, "そこで、まじゃすこ", "ダウンロードなしで、すぐ使える", u - .1)
APPS = {"a8": a8_, "ap_calc": iri_, "ap_in": in_, "ap_zero": zero_, "ap_mina": mina_}
def CUES():
    c = [FO.cue(at_("op") + .20, "布", -4), FO.cue(old_("op", 1.42), "置く", 3), FO.cue(at_("a1") + .25, "ピッ", -6), FO.cue(at_("a1") + .62, "ピッ", -6), FO.cue(at_("a1") + SAY_("a1", 1) - .05, "キラ", -2)] + [FO.cue(at_("a2") + x, "紙", -2) for x in (.1, .6, 1.1, 1.6)]
    c += [FO.cue(at_("a3") + .30, "紙"), FO.cue(at_("a4") + .60, "ポン", -4), FO.cue(at_("a5") + .24, "ピッ"), FO.cue(at_("a5") + .82, "ピッ"), FO.cue(at_("a5") + 1.36, "ピッ", 2), FO.cue(at_("a6") + .84, "ドン", 0), FO.cue(at_("a7") + .30, "布", -2), FO.cue(at_("a7") + 1.30, "ポン", -4), FO.cue(at_("a8") + SAY_("a8", 1) - .1, "タップ"), FO.cue(at_("a8") + SAY_("a8", 3) - .25, "タップ")]
    return c + [FO.cue(at_("a8") + SAY_("a8", 2) - .05 + .13 * j, "めくる", -8) for j in range(3)] + [FO.cue(at_("ap_in") + .10 + .19 * n, "タップ", -5) for n in range(8)] + [FO.cue(at_("ap_zero") + SAY_("ap_zero", 1), "タップ")]
ACTION = ("op", "a1", "a2", "a3", "a4", "a5", "a6", "a7", "a8", "ap_calc", "ap_in", "ap_zero", "ap_mina", "ochi")

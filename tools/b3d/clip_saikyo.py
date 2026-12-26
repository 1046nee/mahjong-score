# -*- coding: utf-8 -*-
"""「いちばん強いのは、だれ？」の、この動画だけの所（daihon_clip.py が読む）。絵は saikyo3d.py・動きは saikyo_v.py・画面は daihon_appshot.py saikyo"""
import re as _re
daihon.MOVE.setdefault("saikyo", eval(_re.search(r"^MV_ = (dict\(.*?\))$", open(os.path.join(HERE, "saikyo_v.py"), encoding="utf-8").read(), _re.M).group(1)))      # 声のあとに見せる秒は、3Dと同じ表（saikyo_v.py の MV_）
WP, TL = daihon.retime(NAME, json.load(open(os.path.join(VD, "tl.json"), encoding="utf-8"))); K = {s["key"]: s for s in TL}; END = TL[-1]["t"][1]; END_T = end_times([[c, d] for _, d, c, _, _ in K["ap_end"]["say"]], LEAD)
SAY_ = lambda k, j: K[k]["say"][j][0] - K[k]["t"][0]      # 場面の頭から、j 個目の言い始めまでの秒
BUB = {("app", 0): (9, 0, 54), ("yara", 0): (9, 0, 54), ("yappari", 0): (9, 0, 54), ("damaru", 0): (.36, -165, 64), ("settai", 0): (.12, -165, 60), ("wasure", 0): (.66, -165, 66), ("hibi", 0): (.56, -165, 70), ("top", 0): ((SAY_("top", 1) + .25) / (K["top"]["t"][1] - K["top"]["t"][0]), -165, 60)}      # 9＝ここでは出さない（OVER の fuki で、場所を決めて出す）
SUBY = {"damaru": "上", "hibi": "上", "yappari": "上"}      # 下に出すと、ロボット・上司の顔・スマホがかくれる場面
BUCHO, T13 = "木村部長", SAY_("top", 1) - .06      # T13＝13で、アプリの画面から3Dの絵へ切り替わる秒
def fuki(im, p, tx, u, z, dy, right):
    """ふきだしを、画面の横 right より左だけに出す（像や札にかけない）"""
    global SAFE
    o = SAFE; SAFE = (o[0], o[1], right, o[3]); bubble(im, p, tx, u, z, dy); SAFE = o
def kao_(im, x, y, r, q):
    """上司の顔を、丸く切りぬいて置く（どの行が上司かを、字を読まなくても分かるように）。1の場面の終わりのコマから"""
    if q <= 0: return
    a, b = K["ore"]["t"]; p = near(b - .1, a, b); hx, hy = json.load(open(p[:-4] + ".json"))["A"]; s = Image.open(p).convert("RGB"); w, h = s.size; c = .200 * w; cx, cy = hx * w, hy * h + .105 * w; r = max(2, int(r * q)); f = s.crop((int(cx - c), int(cy - c), int(cx + c), int(cy + c))).resize((2 * r, 2 * r), Image.LANCZOS); m = Image.new("L", (8 * r, 8 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 8 * r - 1, 8 * r - 1), fill=255); ImageDraw.Draw(im).ellipse((x - r - 7, y - r - 7, x + r + 7, y + r + 7), fill=OR); im.paste(f, (int(x - r), int(y - r)), m.resize((2 * r, 2 * r), Image.LANCZOS))
GY = lambda n: next(x for x in META["c_score"] if x[2] < 20)[1] - 8.6 + 49.75 * n      # 順位の n 行目の上端（1行目の名前の場所から）
def jun(im, P, n, u):
    """順位の n 行目（上から0）を枠で囲み、左に上司の顔"""
    y = GY(n); ring(im, P, 5, y, META["vw"] - 5, y + 49.5, OR, ease(u / .2)); kao_(im, 200, P(0, y + 25)[1], 66, ease((u - .06) / .2))
def calc(im, u, d): calc_(im, u, d, "in_pick4")      # 4人の名前が、もう並んでいる
def in_(im, u, d):      # 3人分を打つ → 残りの1人は自動 → 合計がそろう
    o, t = [(0, "in_pick4", None)], .10
    for n in range(META["in_n"]): o.append((t, f"in_t{n:02d}", META["in_field"][n // 3] if n % 3 == 0 else None)); t += .085 + (.05 if n % 3 == 2 else 0)
    o.append((t + .05, "in_filled", None)); q = [x for x in o if u >= x[0]][-1]; scr(im, q[1], 0, 0, (*q[2], (u - q[0]) / .18) if q[2] else None); head(im, "リアル麻雀でも", "3人分を入れると、残りの1人は自動", u)
def mina(im, u, d): scr(im, "rank"); head(im, "みんなで見られる", "4人のスマホに、同じ成績", u)
TAB = dict(score=(56, 194), avg=(156, 194), las=(238, 194), pmax=(226, 194), pmin=(252, 194), top=(241, 194))      # 押したあとに、項目のボタンがある所（アプリの画面の px）
def hanko(im, x, y, tx, q, col, rot=-7):
    """順位のはんこ（大きい所から、どんと押される）。表の下の空いている所に押して、上司の行の数字をかくさない"""
    if q <= 0: return
    e = ease(q); k = 1 + .8 * (1 - e); z = 128 if len(tx) < 4 else 84; w2 = int(tw(tx, z) / 2 + 34); h2 = int(z * .5 + 32); a, b = w2 + 40, h2 + 50; m = Image.new("RGBA", (2 * a, 2 * b), (0, 0, 0, 0)); ImageDraw.Draw(m).rounded_rectangle((a - w2, b - h2, a + w2, b + h2), 24, fill=(255, 255, 255, 245), outline=(*col, 255), width=11); _ct(m, a, b - 4, tx, z, (*col, 255), 900)
    m = m.rotate(rot, resample=Image.BICUBIC).resize((int(2 * a * k), int(2 * b * k)), Image.LANCZOS); m.putalpha(m.getchannel("A").point(lambda v: int(v * min(1, q * 2.5)))); im.alpha_composite(m, (int(x - m.width / 2), int(y - m.height / 2))) if m.width < W else None
def rank_(im, u, d):      # 成績表が流れる → 通算スコアの順位で止まる
    g, c = SAY_("ap_rank", 1) - .05, d * .66
    if u < g: scr(im, "c_games" if u < g * .55 else "c_games2"); head(im, "これまでの成績を、全部", "いつ・だれと・何点か、試合ごとに残る", u)
    elif u < c: scr(im, "c_grid" if u - g < (c - g) * .40 else "c_grid2" if u - g < (c - g) * .72 else "c_grid3"); head(im, "全部、管理できる", "17の項目を、自動で計算", u - g)
    else: P = scr(im, "c_score", 0, 0, (*TAB["score"], (u - c) / .2)); jun(im, P, 3, u - c - .12); head(im, "では、順位は？", "通算スコアの順位", u - c)
SAG = [("avg", 1, 3, "4位", 0), ("las", 2, 3, "4位", 0), ("pmin", 3, 0, "1位？", 1)]      # 項目・何個目の言葉で押すか・上司の行・はんこ
def saga(im, u, d):
    s = [("score", 0.0, 3, "", 0)] + [(m, SAY_("ap_saga", j) - .02, n, t, c) for m, j, n, t, c in SAG]; i = max(k for k, x in enumerate(s) if u >= x[1]); m, t, n, tx, c = s[i]; v = u - t; no = SAY_("ap_saga", 4)
    P = scr(im, "c_" + (m if v > .10 or i == 0 else s[i - 1][0]), 0, 0, (*TAB[m], v / .28) if i else None); q = u - no; jun(im, P, n, v - .14 if i else u)
    if i: x, y = P(170, 470); hanko(im, x, y, tx if q < 0 or i < 3 else "それじゃない", (v - .34) / .16 if q < 0 or i < 3 else q / .16, RED if (c == 0 or q >= 0) else GR)
    head(im, "1位の項目を、探せ", ("通算スコアは、4位", "平均着順も、4位", "ラス回避も、4位", "最低点数＝いちばん低い点" )[i], u)
APPS = {"ap_calc": calc, "ap_in": in_, "ap_mina": mina, "ap_rank": rank_, "ap_saga": saga}
def tel_e():      # 14のスマホの画面: 本物の順位の画面に、上司の行の赤い枠
    if "_telp" not in PC: s = screen("c_score").copy(); y = GY(3); ImageDraw.Draw(s).rounded_rectangle((8, int(y * KS), 772, int((y + 49.5) * KS)), 22, outline=RED, width=12); PC["_telp"] = phone(s, PW)
    return PC["_telp"]
def OVER(im, k, u, d, A, s):
    if k == "ore":
        title(im, "いちばん強いのは、だれ？", u + .4, WHITE, 88, 352, INK); q = ease((u - .15) / .2)      # 動画の題は、1コマ目から
        if A.get("A") and q > 0: x, y = A["A"][0] * W + 320, A["A"][1] * H + 300; plate(im, x, y, tw(BUCHO, 54) + 48, 88, INK, int(240 * q), 16); ctext(im, x, y - 2, BUCHO, 54, (*WHITE, int(255 * q)))      # 名札（上司＝木村部長）
        if u >= SAY_("ore", 1) - .03: v = {**s, "say": [[*s["say"][1][:2], "俺だ。", *s["say"][1][3:]]]}; subtitle(im, s["t"][0] + u, v); return True      # 題と同じ言葉は、くり返さない（題「だれ？」→ 字幕「俺だ」）
    if k == "app": fuki(im, A.get("B"), s["bub"][0][1], u - SAY_("app", 4) - .38, 54, -165, SAFE[2])      # 札が3枚とも出そろってから
    if k == "yara": fuki(im, A.get("A"), s["bub"][0][1], u - d * .28, 54, -205, 840)
    if k == "yappari":
        for q in A.get("_tel", ()): quad(im, tel_e(), q)
        fuki(im, A.get("A"), s["bub"][0][1], u - d * .10, 54, -140, 735)
    if k == "top" and u < T13: im.paste(app_bg(), (0, 0)); P = scr(im, "c_top" if u >= .22 else "c_pmin", 0, 0, (241, 194, (u - .08) / .28)); jun(im, P, 0, u - .32); x, y = P(170, 470); hanko(im, x, y, "1位！", (u - .50) / .16, (184, 134, 11)); head(im, "やっと、見つけた！", "トップ率 40%・30試合で12回", u); return True      # 証拠の画面を、先に約1秒
    return False
def CUES():
    c = [FO.cue(old_("ore", .30), "布", -3)] + [FO.cue(at_("reki", .05 + .085 * i), "めくる", -6) for i in range(9)] + [FO.cue(at_("app") + SAY_("app", j) + .30, "置く", -5) for j in (2, 3, 4)] + [FO.cue(at_("ai", x), "鉛筆", -3) for x in (.06, .34, .62)] + [FO.cue(at_("yara", .20), "布", -2)]
    c += [FO.cue(at_("wasure") + SAY_("wasure", 2) + x, "倒牌", g) for x, g in ((.15, -3), (.65, -5))] + [FO.cue(at_("ap_in") + .10 + .085 * n + .05 * (n // 3), "タップ", -5) for n in range(META["in_n"])] + [FO.cue(at_("hibi") + SAY_("hibi", 1) + .12, "棒", 2), FO.cue(at_("top") + .08, "タップ", 2), FO.cue(at_("top") + .52, "ドン", -1), *[FO.cue(at_("ap_saga") + SAY_("ap_saga", j) + x, w, g) for j in (1, 2, 3) for x, w, g in ((0, "タップ", 0), (.36, "置く", 3))], FO.cue(at_("ap_saga") + SAY_("ap_saga", 4) + .05, "棒", 1), FO.cue(at_("top") + T13 + .05, "拍手", -4), FO.cue(at_("settai") + .05, "拍手", -6)]
    return c
ACTION = ("ore", "reki", "app", "ai", "yara", "damaru", "settai", "wasure", "ap_in", "ap_rank", "ap_saga", "hibi", "top", "yappari")

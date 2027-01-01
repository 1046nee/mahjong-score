# -*- coding: utf-8 -*-
"""「雀荘の、変遷100年」の、この動画だけの所（daihon_clip.py が読む）。絵は jansohen3d.py（模型の部屋・町）と jansohen_hito.py（人）"""
borrow("hen_kit.py", {"kawaru_yori", "nendai", "hyou_n", "fuda_ita", "temae", "nafuda"})
NAVY = (24, 52, 78); NA = ("店の灯り", "積む時間", "店の煙", "子どもの参加"); KK = {0: ("modoru", 1.30), 1: ("jidou", 3.10), 2: ("kinen", 2.00), 3: ("ima", 3.35)}; ATO = ("戻った", "消えた", "消えた", "教室へ")
ITA = {"hajime": (GR, "1924年　東京に1軒"), "fue": (GR, "1937年　東京"), "sen_ng": (OR, "困りごと　灯りが消える"), "modoru": (GR, "戦後　灯りが戻る"), "te_ng": (OR, "困りごと　積む時間が長い"), "jidou": (GR, "1977年　全自動卓"), "peak": (GR, "1978年　いちばん多い年"), "kemuri_ng": (OR, "困りごと　煙"),
       "kinen": (GR, "2020年　原則、禁煙"), "heru_ng": (OR, "困りごと　店が減る"), "ima": (GR, "2026年7月　麻雀教室"), "matome": (GR, "100年が、1つの部屋に"), "nokoru": (OR, "変わらない　紙のスコア計算"), "deji": (OR, "変わらない　紙のスコア計算")}
BUB = {("ima", 0): (9, 0, 60), ("kemuri_ng", 0): (9, 0, 60)}      # 場所を決めて出す（OVER）
NEN = ((0, "1924年"), (.46, "1937年"), (.92, "1978年"), (1.38, "今"))
DEJI_T = .157 * 5.03; DT0, DT1 = 2.11, 3.45; KAWARU = {"deji": (DEJI_T, GR, "スコア計算　スマホで、自動")}
SUU = {"fue": ("東京", 1, 2000, .15, 1.75, "約"), "sen_ng": ("東京", 2000, 230, .45, 1.75, "約"), "peak": ("全国", 0, 36173, .15, 2.9, ""), "heru_ng": ("全国", 36173, 6351, .45, 3.0, "")}
def kazu_(im, k, u):
    """店の数（場所の札つき）。まわりながら、止まる"""
    ba, a, b, t0, t1, ya = SUU[k]; q = nami(min(1, max(0, (u - t0) / (t1 - t0)))); n = int(round(a + (b - a) * q)); z = 118 + int(26 * math.exp(-8 * max(0, u - t1)) * (u >= t1)); tx = f"{ya if q >= 1 else ''}{n:,}軒"; x0 = W / 2 - 390; plate(im, x0 + 80, 658, 160, 164, GR if ba == "東京" else OR, 255, 24); ctext(im, x0 + 80, 655, ba, 62, WHITE); plate(im, x0 + 184 + 298, 658, 596, 164, INK, 235, 24); ctext(im, x0 + 184 + 298, 654, tx, min(z, int(z * 560 / max(560, tw(tx, z)))), WHITE)
def gamen(u): n = META["in_n"]; j = int((u - DT0) / .12); return "in_pick4" if j < 0 else f"in_t{j:02d}" if j < n else "in_filled" if u < DT1 else "rank"
YORU = ("hajime", "fue", "sen_ng", "modoru")      # 夜の町。暗いままだと、小さい画面で何も見えない
_LUT = [int(255 * min(1, f0 + (1 - f0) * (i / 255) ** g)) for g, f0 in ((.80, .035), (.74, .075), (.66, .15)) for i in range(256)]
def OVER(im, k, u, d, A, s):
    if k in YORU: im.paste(im.convert("RGB").point(_LUT))
    if k == "hensen": kawaru_yori(im, u, NEN); nendai(im, u, d, "雀荘の、変遷100年", NEN); return True
    if k == "deji" and "digi" in A and A["digin"] > .12: quad(im, phone(screen(gamen(u)), 560), A["digi"], 1.0)
    if k != "ap_end": hyou_n(im, k, u, NA, KK, "まだ", ATO); fuda_ita(im, k, u, ITA, KAWARU)
    if k in SUU: kazu_(im, k, u)
    if k == "ima": bubble(im, (.52, .47), "ツモ！", u - 3.25, 76, -150)
    if k == "kemuri_ng": bubble(im, (.40, .52), "今、何切った？", u - 1.15, 64, -190)
    if k == "peak" and u > 3.35: q = min(1, (u - 3.35) / .15); plate(im, W / 2, 812, 620 * q, 84, GR, 240, 18); q >= 1 and ctext(im, W / 2, 809, "東京だけで 9,541軒", 58, WHITE)
    return False
def CUES():
    a = at_; c = [FO.cue(0.0, "ポン", -10)] + [FO.cue(a("hensen") + x, "ドン", -8) for x, _ in NEN[1:]] + [FO.cue(a("op") + .72, "倒牌", 1)] + [FO.cue(a("op") + x, "ポン", -2) for x in (.95, 1.2, 1.45)] + [FO.cue(a("hajime") + .6, "ピッ", -4), FO.cue(a("hajime") + 1.7, "牌", -4), FO.cue(a("fue") + .15, "ブーン", -3), FO.cue(a("fue") + 1.75, "キラ", 0)]
    c += [FO.cue(a("modoru") + x, "ピッ", -6) for x in (.2, .55, .9, 1.25)] + [FO.cue(a("te_ng") + x, "倒牌", -2) for x in (.05, .7, 1.3)] + [FO.cue(a("jidou") + 1.7, "ブーン", -5), FO.cue(a("jidou") + 2.35, "ドン", -7)] + [FO.cue(a("peak") + .2 + .22 * i, "牌", -4) for i in range(12)] + [FO.cue(a("peak") + 2.95, "ドン", 1), FO.cue(a("peak") + 3.4, "ポン", -1)]
    c += [FO.cue(a("kinen") + .5, "布", 2), FO.cue(a("kinen") + 2.0, "キラ", 0)] + [FO.cue(a("heru_ng") + .6 + .42 * i, "置く", -8) for i in range(6)] + [FO.cue(a("heru_ng") + 3.0, "ドン", -9), FO.cue(a("ima") + 3.2, "倒牌", 1), FO.cue(a("matome") + .85, "牌", 0), FO.cue(a("matome") + 1.13, "牌", -3), FO.cue(a("matome") + 1.42, "牌", -3), FO.cue(a("matome") + 1.95, "ドン", -7)]
    c += [FO.cue(a("nokoru") + .2, "鉛筆", -5), FO.cue(a("deji") + .15, "紙", 4), FO.cue(a("deji") + .45, "めくる", 3), FO.cue(a("deji") + DEJI_T, "キラ", 4), FO.cue(a("deji") + DT1, "ピッ", 3)] + [FO.cue(a("deji") + DT0 + .12 * j, "タップ", -4) for j in range(META["in_n"] + 1)] + [FO.cue(a(s) + d, "キラ", -4) for s, d in KK.values()]
    return c
ACTION = ("hensen", "op", "hajime", "fue", "sen_ng", "modoru", "jidou", "peak", "kinen", "heru_ng", "ima", "matome", "deji")

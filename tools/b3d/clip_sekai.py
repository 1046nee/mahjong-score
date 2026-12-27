# -*- coding: utf-8 -*-
"""「世界の麻雀を、1周」の、この動画だけの所（daihon_clip.py が読む）。絵は sekai3d.py（締めは、共通の締め）。人のいない場面の絵には .json が無いので、ふきだしは場所を決めて出す。
数字（26mm・約1.4倍・16枚・8枚・81種類・8点）は、3Dの絵の中に出るので、上の札は、場所の名前だけにする。塔の名前と枚数は、ここの札で出す"""
import math
FUDA = {"hk": ("香港", .10), "hk2": ("香港", -.2), "tw": ("台湾", .10), "sc": ("四川", .10), "vn": ("ベトナム", .10), "us": ("アメリカ", .10), "us2": ("アメリカ", -.2), "cn": ("中国の公式ルール", .10), "jp": ("日本", .10), "jp2": ("日本", -.2)}      # 上に出す札と、出す秒（声に合わせる。前の場面から続く札は、始めから）
TOU_FUDA = (("四川", "108", -2.44, 3.48, .62, -10), ("日本", "136", -1.28, 3.57, .86, 10), ("台湾・香港・中国", "144", -.06, 5.62, 1.30, -40), ("アメリカ", "152", 1.16, 4.46, 1.38, 14), ("ベトナム", "160", 2.32, 5.75, 1.66, 0))      # 名前・枚数・塔の場所 x・塔の高さ・積み終わる秒・札の横のずらし（sekai3d.py の TOU・TOT と同じ）
def tou_iti(t, p):
    """塔の場面のカメラ（sekai3d.py の s_tou の、最後の行と同じ式）で、3Dの場所 → 絵の場所"""
    sm = lambda k: (lambda k: k * k * (3 - 2 * k))(max(0, min(1, k))); le = lambda a, b, k: a + (b - a) * k; q, a = sm(t / 1.9), le(-.30, .12, sm(t / 3.33)); R = le(12.0, 13.6, q); c = (R * math.sin(a), -R * math.cos(a), le(8.0, 3.6, q)); g = (0, 0, le(.3, 2.75, q))
    n = lambda v: tuple(x / math.sqrt(sum(y * y for y in v)) for x in v); cr = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]); f = n([x - y for x, y in zip(g, c)]); r = n(cr(f, (0, 0, 1))); h = cr(r, f); d = [x - y for x, y in zip(p, c)]; dot = lambda a: sum(x * y for x, y in zip(a, d)); k = W * 68 / 36 / dot(f); return W / 2 + k * dot(r), H / 2 - k * dot(h)
def tou_fuda(im, t):
    """塔ごとの札（名前と枚数）。塔の上に、積み終わった順に出る"""
    for nm, n, x, z, t0, dx in TOU_FUDA:
        k = ease((t - t0 - .10) / .18)
        if k <= .02: continue
        px, py = tou_iti(t, (x, -.3, z)); w = max(tw(nm, 46), tw(n, 68)) + 16; h = 146; px = max(SAFE[0] + w / 2, min(SAFE[2] - w / 2, px + dx)); y = py - 24 - h / 2 + 30 * (1 - k); a = int(255 * k); plate(im, px, y, w, h, GR, int(240 * k), 18); ctext(im, px, y - 40, nm, 46, (*WHITE, a)); ctext(im, px, y + 28, n, 68, (255, 226, 122, a))
def OVER(im, k, u, d, A, s):
    if k == "op": title(im, "世界の麻雀を、1周", u + .4, WHITE, 84, 352, INK)      # 動画の題は、1コマ目から
    if k in FUDA and not (k == "cn" and u > 2.2): title(im, FUDA[k][0], u - FUDA[k][1], GR, 80, 352)
    if k == "tou": tou_fuda(im, u / d * 3.33)
    if k == "ochi": bubble(im, (.70, .36), "で、何枚配る？", u - 1.75, 66, -150)      # 「まずは」の声のあと
    return False
def CUES():
    c = [FO.cue(at_("op") + .86, "ドン", -5), FO.cue(at_("op") + .20, "牌", -2), FO.cue(at_("op") + 1.26, "牌", -4), FO.cue(at_("op") + 2.02, "牌", -8), FO.cue(at_("op") + 2.58, "牌", -8), FO.cue(at_("hk") + .05, "シュー", -4), FO.cue(at_("hk") + 1.55, "ピッ", -4)]
    c += [FO.cue(at_("hk2") + .10 + .155 * i, "牌", -9) for i in range(6)] + [FO.cue(at_("hk2") + 1.48, "牌", 4)]
    c += [FO.cue(at_("tw") + .24 + .36 * i, "牌", -5) for i in range(4)] + [FO.cue(at_("tw") + 2.60, "倒牌", 2)]
    c += [FO.cue(at_("sc") + .55, "シュー", -6), FO.cue(at_("sc") + 1.48, "倒牌", 2)] + [FO.cue(at_("sc") + 2.10 + .22 * i, "牌", -7) for i in range(6)]
    c += [FO.cue(at_("vn") + .60 + .115 * i, "ポン", -6) for i in range(8)] + [FO.cue(at_("us") + x, "牌", -3) for x in (.80, 1.52, 2.08)] + [FO.cue(at_("us2") + .10, "置く", -5), FO.cue(at_("us2") + 1.02, "ピッ", -3)]
    c += [FO.cue(at_("cn") + .35 + .12 * i, "ピッ", -10) for i in range(7)] + [FO.cue(at_("cn") + 2.44 + .08 * i, "ポン", -7) for i in range(7)] + [FO.cue(at_("cn") + 3.15, "ドン", -3)]
    c += [FO.cue(at_("jp") + .10 + .19 * i, "牌", -7) for i in range(6)] + [FO.cue(at_("jp") + 1.46, "牌", 3), FO.cue(at_("jp2") + 1.20, "ドン", -4)]
    c += [FO.cue(at_("tou") + x, "牌", 1) for x in (.62, .86, 1.12, 1.38, 1.66)] + [FO.cue(at_("tou") + 1.88, "ドン", -2), FO.cue(at_("ochi") + .30, "置く", -4), FO.cue(at_("ochi") + 1.75, "ポン", -3)]
    return c
BUB = {("ochi", 0): (9, 0, 60)}      # OVER で、場所を決めて出す
ACTION = ("op", "hk", "hk2", "tw", "sc", "vn", "us", "us2", "cn", "jp", "jp2", "tou", "ochi")
KOE = {"tou": (.12, .12, .12,)}      # 声を少し後ろへ（動きを見せる場面のあとの、声のない間を 0.70秒までにする）

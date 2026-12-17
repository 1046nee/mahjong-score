# -*- coding: utf-8 -*-
"""3D動画の名札（名前と小さな札）を、人のまわりの空いている所に出す共通の部品（gakuen_clip.py・chizu_clip.py）。
tags の1行: [名前, 小さな札の字, 置く点x, y（0〜1）, 奥行き, 頭の上x, y, あごx, y]（gakuen3d.py・chizu3d.py が gk_tags.json に書く）
"""
from make_clip import W, H, font, text_c
WHITE = (255, 255, 255)

PREV = {}
def name_tags(d, tags, col):
    """選手の名札（名前と「学年・年齢」）。ふつうは人の前（座る人は机のふち・立つ人は腰の前）。
    2026-12-17 ユーザーの指摘: 名札がほかのMリーガーにかぶる → 出す場所は決めうちにしない。人のまわりの候補（下・下の左右・頭の上・顔の左右）から、
    ほかの人の顔・ほかの名札・画面の字（上の札・字幕・右の道のり）にかからない所をえらぶ。前のコマと同じ場所を優先して、ころころ動かさない"""
    f1_, f2_ = font(38, 900), font(24, 900); ws = {}
    for r in tags: ws[r[0]] = max(d.textlength(r[0], font=f1_), d.textlength(r[1], font=f2_) + 20) + 30
    sf = 1.0; st = sorted(tags, key=lambda r: r[2])
    for i in range(len(st)):
        for j in range(i + 1, len(st)):
            a_, b_ = st[i], st[j]
            if abs(a_[3] - b_[3]) * H > 90: continue
            sf = min(sf, abs(b_[2] - a_[2]) * W / ((ws[a_[0]] + ws[b_[0]]) / 2 + 10))
    sf = max(.72, sf)
    faces = {}
    for r in tags:
        if len(r) >= 9:
            hx = (r[5] + r[7]) / 2 * W; ht = r[6] * H; hb = r[8] * H; fh = max(20, hb - ht); faces[r[0]] = (hx - fh * .5, ht, hx + fh * .5, hb)
    def ov(a, b): return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    ZONES = [(0, 0, W, 285), (0, 1520, W, H), (W - 112, 278, W, 870)]
    placed = []; out = []
    for r in sorted(tags, key=lambda r: r[4]):      # 近い人から場所を決める
        nm, gl, x, y, z = r[:5]; s_ = sf
        w = ws[nm] * s_; h = 84 * s_; ax, ay = x * W, y * H
        fc = faces.get(nm); hx = (fc[0] + fc[2]) / 2 if fc else ax; fw = (fc[2] - fc[0]) if fc else 80
        C = [("below", ax, ay + 12 * s_, 0.0), ("belowL", ax - w * .45, ay + 12 * s_, 1.5), ("belowR", ax + w * .45, ay + 12 * s_, 1.5)]
        if fc:
            C += [("above", hx, fc[1] - 16 * s_ - h, 2.5), ("left", fc[0] - 14 * s_ - w / 2, (fc[1] + fc[3]) / 2 - h * .2, 3.0), ("right", fc[2] + 14 * s_ + w / 2, (fc[1] + fc[3]) / 2 - h * .2, 3.0)]
        best = None
        for kind, cx, top, pref in C:
            R_ = (cx - w / 2, top, cx + w / 2, top + h); A = w * h; c = pref
            for on, fr in faces.items():
                if on != nm or kind in ("above", "left", "right"): c += 12 * ov(R_, fr) / A
            for q in placed: c += 15 * ov(R_, q) / A
            for zr in ZONES: c += 8 * ov(R_, zr) / A
            if R_[0] < 0 or R_[2] > W or R_[1] < 0 or R_[3] > H: c += 20
            if PREV.get(nm) == kind: c -= 2.0
            if best is None or c < best[0]: best = (c, kind, cx, top, R_)
        _, kind, cx, top, R_ = best; PREV[nm] = kind; placed.append(R_); out.append((z, nm, gl, kind, cx, top, s_, w, h, ax, ay, hx, fc))
    for z, nm, gl, kind, cx, top, s, w, h, ax, ay, hx, fc in sorted(out, key=lambda o: -o[0]):      # 遠い人から描く（近い人の札が上）
        f1 = font(int(38 * s), 900); f2 = font(int(24 * s), 900); w2 = d.textlength(gl, font=f2)
        if kind.startswith("below"): tri = [(cx - 9 * s + (ax - cx) * .6, top + 1), (cx + 9 * s + (ax - cx) * .6, top + 1), (ax, top - 12 * s)]
        elif kind == "above": tri = [(cx - 9 * s, top + h - 1), (cx + 9 * s, top + h - 1), (cx, top + h + 12 * s)]
        elif kind == "left": tri = [(cx + w / 2 - 1, top + h / 2 - 9 * s), (cx + w / 2 - 1, top + h / 2 + 9 * s), (cx + w / 2 + 12 * s, top + h / 2)]
        else: tri = [(cx - w / 2 + 1, top + h / 2 - 9 * s), (cx - w / 2 + 1, top + h / 2 + 9 * s), (cx - w / 2 - 12 * s, top + h / 2)]
        d.polygon(tri, fill=(*col, 255))
        d.rounded_rectangle((cx - w / 2, top, cx + w / 2, top + h), radius=16 * s, fill=(*WHITE, 240), outline=(*col, 255), width=max(3, int(4 * s)))
        text_c(d, cx, top + 26 * s, nm, f1, (31, 42, 40, 255))
        d.rounded_rectangle((cx - w2 / 2 - 10 * s, top + 48 * s, cx + w2 / 2 + 10 * s, top + 76 * s), radius=9 * s, fill=(*col, 255))
        text_c(d, cx, top + 62 * s, gl, f2, (*WHITE, 255))


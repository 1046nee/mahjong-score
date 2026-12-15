# -*- coding: utf-8 -*-
"""「役満の作り方」: scene.py --scene yakuman --anim のコマ（f0000.png〜）に、今までの3D動画と同じ部品
（make_clip.py の字・字幕の帯・読みがな・オレンジの札）で、次のものをのせて mp4 にする（2026-12-14 ユーザーの指定）:
  - 上の帯: 4人の点数と順位（メダル）＋ 手の高さのゲージ（満貫〜ダブル役満・1着ライン）
  - 手牌の帯: 自分の手牌を下に大きく（ツモは右に離して落とす・切る牌は上へ抜ける・テンパイなら待ちの牌）
  - 最後のツモで4人の点数が動き（プラス紺・マイナス赤＝アプリと同じ）、並びが入れかわる
  - 役の説明の板: 後ろが透けた黒い板に3Dの牌（assets/tiles3d/*.webp）を並べる。奥の人にかぶせる
  - テンパイのたびに「今アガると◯点 → ◯着」の札・見逃すと赤い×
  - 最後の役名（ダブル役満）と「※ダブル役満ありのルールの場合」
入り・締めの決まった場面は無し（ショート動画のテンポ）。声は VOICEVOX:白上虎太郎（yakuman_voice.py が OUT/voice に作る）・BGMは自作の案A（bgm_quirky.py）・効果音。字幕は縁どりの字（帯なし）。
実行: NOTO_JP_STATIC=<Noto Sans JP の ttf のフォルダ> python tools/b3d/yakuman_clip.py <コマのフォルダ> <出力.mp4>
  YK_ONLY=10,40 で、そのコマだけ ov/c0010.png … に作る（音と動画は作らない）
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageColor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_clip as MC
from make_clip import W, H, font, text_c, fit, ORANGE, INK
from yakuman_eps import EPISODES, BOARDS, SEAT_NAME, waits

SRC, OUTMP4 = sys.argv[1], sys.argv[2]
TL = json.load(open(os.path.join(SRC, "timeline.json"), encoding="utf-8"))
FPS = TL["fps"]; EP = TL["ep"]; E = EPISODES[EP]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RED, GOLD, SILVER, BRONZE = (201, 47, 66), (212, 160, 23), (110, 140, 168), (180, 192, 189)
RANKC = {1: GOLD, 2: SILVER, 3: (128, 142, 139), 4: RED}      # 3着は #B4C0BD だと白い字が読めないので少し濃く      # 着順の色（1着 金・2着 銀・3着 灰・ラス 赤）
DARK = (12, 20, 22); OR = (231, 86, 32); GR = (23, 112, 131)
WHITE = (255, 255, 255)
WIN = next((b for b in TL["beats"] if b.get("win")), None)
S0 = {int(k): v for k, v in E["scores"].items()}
S1 = dict(S0)
if WIN:
    S1[0] += 2 * E["win"]["ko"] + E["win"]["oya"]
    for s in (1, 2, 3): S1[s] -= E["win"]["oya"] if s == E["dealer"] else E["win"]["ko"]
def ranks(S): return {s: 1 + sum(1 for o in S if S[o] > S[s] or (S[o] == S[s] and o < s)) for s in S}
R0, R1 = ranks(S0), ranks(S1)
# 札: 直前の card を xcard で×にする
last = None
for b in TL["beats"]:
    if b.get("card"): last = b["card"]
    elif b.get("xcard"): b["_x"] = last

_tiles = {}
def tile_img(code, h):
    k = (code, h)
    if k not in _tiles:
        im = Image.open(os.path.join(ROOT, "assets", "tiles3d", code + ".webp")).convert("RGBA")
        _tiles[k] = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    return _tiles[k]

def pill(d, cx, cy, tx, size, bg, a=255, outline=True):
    ft = font(size, 900); w = d.textlength(tx, font=ft) + size * 1.4; h = round(size * 1.62)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=h // 2, fill=(*bg, a), outline=(255, 255, 255, a) if outline else None, width=5 if outline else 0)
    text_c(d, cx, cy - 2, tx, ft, (255, 255, 255, a))
    return w

NAVY, CRIM = (26, 35, 126), (198, 40, 40)      # まじゃすこの点数の上下の色（プラス＝紺・マイナス＝赤。アプリの .pos / .neg と同じ）
INKC = (31, 42, 40)

def medal(d, cx, cy, r, rk, a=255):
    """順位のメダル（アプリの金銀銅＋ラスの赤）"""
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*RANKC[rk], a))
    d.ellipse((cx - r * .78, cy - r * .78, cx + r * .78, cy + r * .78), outline=(255, 255, 255, int(a * .45)), width=max(2, int(r * .09)))
    text_c(d, cx, cy - 2, str(rk), font(int(r * 1.15), 900), (255, 255, 255, a))

def score_bar(d, t):
    """上の帯: 4人の点数（順位の順・白い札にメダル）。自分の札はオレンジのふち"""
    d.rounded_rectangle((24, 40, W - 24, 156), radius=34, fill=(*DARK, 190))
    order = sorted(S0, key=lambda s: R0[s]); cw = (W - 48 - 16 - 3 * 10) / 4
    for n, s in enumerate(order):
        x = 32 + n * (cw + 10); y = 52; h = 92; me = s == 0
        d.rounded_rectangle((x, y, x + cw, y + h), radius=22, fill=(255, 255, 255, 245), outline=(*(OR if me else (255, 255, 255)), 255), width=6 if me else 0)
        medal(d, x + 30, y + 30, 20, R0[s])
        nm = SEAT_NAME[s] + ("(親)" if s == E["dealer"] else "")
        d.text((x + 58, y + 12), nm, font=font(26, 900), fill=(*(OR if me else GR), 255))
        pt = f"{S0[s]:,}"; pf = font(40, 900)
        d.text((x + cw - 14 - d.textlength(pt, font=pf), y + 42), pt, font=pf, fill=(*INKC, 255))

# 手の値段のゲージ（満貫 → 跳満 → 倍満 → 役満 → ダブル役満）。1着ラインは役満のすぐ上
LV = ["", "満貫", "跳満", "倍満", "役満", "ダブル役満"]
def level_at(t):
    lv = 0
    for b in TL["beats"]:
        if b["t"][0] > t: break
        c = b.get("card")
        if c:
            for k, nm in enumerate(LV):
                if nm and nm in c[1]: lv = k
    h, ts = hand_at(t)
    if ts is None and len(h) == 13:
        w = waits(h)
        if not w: lv = 0
        elif len(w) >= 9: lv = 5
    if WIN and t >= WIN["t"][0]: lv = 5
    return lv

def gauge(d, t):
    lv = level_at(t)
    x0, x1, y = 60, W - 60, 196
    d.rounded_rectangle((24, 166, W - 24, 262), radius=30, fill=(*DARK, 190))
    d.text((44, 172), "手の高さ", font=font(24, 900), fill=(200, 225, 220, 255))
    xs = [x0 + 70 + (x1 - x0 - 90) * k / 5 for k in range(6)]
    d.rounded_rectangle((xs[0], y + 16, xs[5], y + 30), radius=7, fill=(255, 255, 255, 60))
    if lv: d.rounded_rectangle((xs[0], y + 16, xs[lv], y + 30), radius=7, fill=(*(GOLD if lv >= 5 else OR), 255))
    line_x = xs[4] + (xs[5] - xs[4]) * .3      # 1着ライン（役満ではわずかに届かない）
    d.line((line_x, y + 2, line_x, y + 46), fill=(255, 226, 120, 255), width=5)
    d.text((line_x + 8, y - 22), "1着ライン", font=font(22, 900), fill=(255, 226, 120, 255))
    for k in range(1, 6):
        on = k <= lv; f = font(22 if k < 5 else 20, 900)
        text_c(d, xs[k], y + 52, LV[k], f, (255, 255, 255, 255 if on else 120))
        d.ellipse((xs[k] - 9, y + 14, xs[k] + 9, y + 32), fill=(*(GOLD if (on and k >= 5) else OR if on else (90, 100, 100)), 255))

# ---- 手牌の帯（3Dの手牌が見にくいので、下に大きく並べる。ツモった牌は右に離して上から落とし、切る牌は上へ抜ける） ----
MY = []      # (時刻, 種類, 牌)
for a_ in TL["acts"]:
    if a_["kind"] == "me":
        MY.append((a_["t"] + .4, "draw", a_["draw"]))
        if a_.get("cut"): MY.append((a_["t"] + .55, "cut", a_["cut"])); MY.append((a_["t"] + .9, "sort", None))
    elif a_["kind"] == "cut" and a_["seat"] == 0:
        MY.append((a_["t"], "cut", a_["cut"])); MY.append((a_["t"] + .35, "sort", None))
def skey(c): return ("mpsz".index(c[0]), int(c[1]), c[2:])
def hand_at(t):
    """t 秒の手牌（並べた13枚か、ツモ牌を右に置いた形）→ (手牌, ツモ牌 or None)"""
    h = sorted(E["haipai"], key=skey); ts = None
    for (tt, k, c) in MY:
        if tt > t: break
        if k == "draw": ts = c
        elif k == "cut":
            if ts == c: ts = None
            else:
                h.remove(c)
                if ts: h.append(ts); ts = None
        elif k == "sort": h.sort(key=skey)
    return h, ts
def last_ev(t, kind):
    r = None
    for (tt, k, c) in MY:
        if tt > t: break
        if k == kind: r = (tt, c)
    return r

STRIP_Y = 1352; TH_ = 88
def strip(d, ov, t):
    h, ts = hand_at(t)
    tw = tile_img("m1", TH_).width; gap = 3
    n = len(h) + (1 if ts else 0); total = n * (tw + gap) + (22 if ts else 0)
    x0 = (W - total) / 2
    d.rounded_rectangle((x0 - 18, STRIP_Y - 16, x0 + total + 14, STRIP_Y + TH_ + 16), radius=24, fill=(0, 0, 0, 120))
    for k, c in enumerate(h):
        ov.alpha_composite(tile_img(c, TH_), (int(x0 + k * (tw + gap)), STRIP_Y))
    if ts:
        dr = last_ev(t, "draw"); u = min(1, (t - dr[0]) / .25) if dr else 1
        x = x0 + len(h) * (tw + gap) + 22; y = STRIP_Y - int((1 - u) * 70)
        ov.alpha_composite(tile_img(ts, TH_), (int(x), y))
        d.rounded_rectangle((x - 4, STRIP_Y - 4, x + tw + 4, STRIP_Y + TH_ + 4), radius=10, outline=(*OR, 255), width=5)
        text_c(d, x + tw / 2, STRIP_Y + TH_ + 26, "ツモ", font(24, 900), (255, 255, 255, 255), (0, 0, 0, 255), 4)
    ct = last_ev(t, "cut")      # 切った牌: 0.45秒かけて上へ抜けて消える
    if ct and t - ct[0] < .45:
        u = (t - ct[0]) / .45; im = tile_img(ct[1], TH_).copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * (1 - u))))
        ov.alpha_composite(im, (int(W / 2 + 300), int(STRIP_Y - 40 - u * 120)))
        text_c(d, W / 2 + 300 + tw / 2, STRIP_Y - 60 - u * 120, "切る", font(26, 900), (255, 255, 255, int(255 * (1 - u))), (0, 0, 0, int(255 * (1 - u))), 4)
    # 待ち（テンパイのときだけ）
    if ts is None and len(h) == 13:
        w = waits(h)
        if w:
            wh = 62; ww = tile_img("m1", wh).width; lab = "待ち"; lf = font(32, 900)
            lw = d.textlength(lab, font=lf) + 40; tot = lw + 12 + len(w) * (ww + 3)
            xs = (W - tot) / 2; y = STRIP_Y - wh - 34
            d.rounded_rectangle((xs - 10, y - 8, xs + tot + 10, y + wh + 8), radius=20, fill=(*GR, 235))
            text_c(d, xs + lw / 2, y + wh / 2 - 2, lab, lf, (255, 255, 255, 255))
            for k, c in enumerate(w): ov.alpha_composite(tile_img(c, wh), (int(xs + lw + 12 + k * (ww + 3)), y))

def board(d, ov, bid, lt, dur):
    """役の説明の板（後ろが透けた黒・奥の人にかぶせる）"""
    B = BOARDS[bid]
    a = min(1, lt / .3, max(0, (dur - lt) / .3)); A = int(255 * a)
    if A <= 0: return
    dy = int((1 - min(1, lt / .3)) * 40)
    y0 = 300 + dy; rows = B["rows"]; th = 110 if len(rows) == 1 else 90
    PH = 210 + len(rows) * (th + 26) + 6
    d.rounded_rectangle((30, y0, W - 30, y0 + PH), radius=44, fill=(0, 0, 0, int(150 * a)))
    nm_f = fit(d, B["name"], 80, 560)
    d.text((70, y0 + 22), B["name"], font=nm_f, fill=(255, 255, 255, A))
    nw = d.textlength(B["name"], font=nm_f)
    if B.get("yomi"): d.text((70 + nw + 20, y0 + 60), B["yomi"], font=font(30, 800), fill=(200, 225, 220, A))
    hw = d.textlength(B["han"], font=font(34, 900)) + 56
    d.rounded_rectangle((W - 70 - hw, y0 + 32, W - 70, y0 + 32 + 60), radius=30, fill=(*OR, A))
    text_c(d, W - 70 - hw / 2, y0 + 32 + 28, B["han"], font(34, 900), (255, 255, 255, A))
    lf = fit(d, B["lead"], 42, W - 140, 900)
    d.text((70, y0 + 126), B["lead"], font=lf, fill=(255, 226, 120, A))
    for ri, row in enumerate(rows):
        yy = y0 + 200 + ri * (th + 26)
        lab = (B.get("row_labels") or [""] * len(rows))[ri]
        x_start = 70
        if lab:
            d.text((70, yy + th / 2 - 22), lab, font=font(34, 900), fill=(255, 255, 255, A)); x_start = 70 + d.textlength(lab, font=font(34, 900)) + 24
        gap = 18; codes = [c for c in row if c != "|"]; gaps = row.count("|")
        tw_ = tile_img(codes[0], th).width
        sc_ = min(1.0, (W - 70 - x_start) / (len(codes) * (tw_ + 2) + gaps * gap))
        h_ = int(th * sc_); x = x_start
        for c in row:
            if c == "|": x += gap * sc_; continue
            im = tile_img(c, h_)
            if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
            ov.alpha_composite(im, (int(x), int(yy + (th - h_) / 2))); x += im.width + 2

def agari_card(d, c, lt, no):
    """「今アガると◯点 → ◯着」。見逃すと赤い×と「アガらない」。手牌の帯の上に置く"""
    PW = 760; PH = 170; x0 = (W - PW) / 2; y0 = 1028
    k = 1 if no else min(1, lt / .25); sc_ = 1 if no else MC._ease_pop(k); A = int(255 * k)
    xs = x0 + (1 - k) * 120
    d.rounded_rectangle((xs, y0, xs + PW, y0 + PH), radius=34, fill=(236, 236, 232, A) if no else (255, 255, 255, A), outline=(*GOLD, A), width=6)
    d.text((xs + 34, y0 + 18), c[0], font=font(32, 900), fill=(138, 106, 0, A))
    vf = fit(d, c[1], int(64 * sc_), PW - 300)
    d.text((xs + 34, y0 + 64), c[1], font=vf, fill=(120, 120, 120, A) if no else (*INKC, A))
    if len(c) > 2:
        rk = 4 if "4着" in c[2] else 3 if "3着" in c[2] else 2 if "2着" in c[2] else 1
        medal(d, xs + PW - 196, y0 + PH / 2, 40, rk, A)
        d.text((xs + PW - 146, y0 + PH / 2 - 26), c[2].replace(f"{rk}着", ""), font=font(34, 900), fill=(*RANKC[rk], A))
        if c[2].endswith("着"): d.text((xs + PW - 146, y0 + PH / 2 - 26), "着", font=font(40, 900), fill=(*RANKC[rk], A))
    if no:
        kx = min(1, lt / .25)
        for sg in (1, -1):
            xa, ya = W / 2 - PW * .52, y0 + PH / 2 - sg * PH * .6
            xb, yb = W / 2 + PW * .52, y0 + PH / 2 + sg * PH * .6
            d.line((xa, ya, xa + (xb - xa) * kx, ya + (yb - ya) * kx), fill=(*RED, 255), width=20)
        if lt > .2: pill(d, W / 2 + PW / 2 - 110, y0 - 10, "アガらない", 36, RED)

def win_overlay(d, ov, lt, dur):
    """ツモ → 役名 → 4人の点数が動き（まじゃすこの上下の色: プラス紺・マイナス赤）→ 並びが入れかわる"""
    name, yomi, han = E["final"]
    k = min(1, lt / .45); A = int(255 * k); s_ = 1.4 - .4 * (1 - (1 - k) ** 3)
    y0 = 60
    d.rounded_rectangle((36, y0, W - 36, y0 + 320), radius=52, fill=(*DARK, int(220 * k)))
    pill(d, W / 2, y0 + 64, han, 48, RED, a=A)
    text_c(d, W / 2, y0 + 184, name, fit(d, name, int(112 * s_), W - 140), (255, 226, 120, A), (60, 30, 0, A), 6)
    text_c(d, W / 2, y0 + 276, yomi, font(30, 800), (220, 235, 232, A))
    if lt < 1.0: return
    u = min(1, max(0, (lt - 1.4) / 1.2)); v = min(1, max(0, (lt - 2.9) / .7)); v = v * v * (3 - 2 * v)
    a2 = int(255 * min(1, (lt - 1.0) / .3))
    py = 430; RH = 142
    d.rounded_rectangle((40, py - 24, W - 40, py + 4 * RH + 4), radius=44, fill=(255, 255, 255, int(a2 * .94)))
    for s in (0, 1, 2, 3):
        pts = round((S0[s] + (S1[s] - S0[s]) * u) / 100) * 100
        rk = R1[s] if v >= .5 else R0[s]
        y = py + ((R0[s] - 1) + ((R1[s] - 1) - (R0[s] - 1)) * v) * RH
        me = s == 0; up = R0[s] - R1[s]
        if me: d.rounded_rectangle((52, y - 6, W - 52, y + RH - 18), radius=30, fill=(255, 237, 226, a2), outline=(*OR, a2), width=5)
        medal(d, 112, y + (RH - 24) / 2, 40, rk, a2)
        nm = SEAT_NAME[s] + ("（親）" if s == E["dealer"] else "")
        d.text((170, y + (RH - 24) / 2 - 26), nm, font=font(42, 900), fill=(*(OR if me else INKC), a2))
        pt = f"{pts:,}"; pf = font(60, 900); pw = d.textlength(pt, font=pf)
        d.text((W - 76 - pw, y + (RH - 24) / 2 - 40), pt, font=pf, fill=(*INKC, a2))
        dl = S1[s] - S0[s]
        if u > 0:      # 動いた点数（プラス紺・マイナス赤）。点数の左に、少し遅れて出る
            ka = int(a2 * min(1, u * 3)); dt = f"{dl:+,}".replace("-", "−"); df = font(36, 900)
            d.text((W - 76 - pw - 24 - d.textlength(dt, font=df), y + (RH - 24) / 2 - 22), dt, font=df, fill=(*(NAVY if dl > 0 else CRIM), ka))
        if up > 0 and v >= 1:      # 順位が上がった人に「▲3」
            pill(d, 360, y + (RH - 24) / 2, f"▲{up}", 30, NAVY, a=a2, outline=False)
    if E.get("note") and lt > 3.4: text_c(d, W / 2, py + 4 * RH + 40, E["note"], font(30, 800), (255, 255, 255, 235), (0, 0, 0, 220), 5)

def outline_sub(d, tx, k):
    """縁どりの字幕（白い太字＋黒い太い縁・読みがなも縁どり）。出るとき少しだけ大きく"""
    ps = MC.ruby_parts(tx); plain = "".join(p for p, r, t in ps)
    size = 70
    while d.textlength(plain, font=font(size, 900)) > W - 90 and size > 40: size -= 2
    sc_ = 1.0 + .08 * max(0, 1 - k / .12); ft = font(int(size * sc_), 900)
    l, t_, r, b = d.textbbox((0, 0), plain, font=ft); x = W / 2 - (r - l) / 2 - l; y = SUB_Y - (b - t_) / 2 - t_
    for p, rd, _ in ps:
        d.text((x, y), p, font=ft, fill=(255, 255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0, 255)); w = d.textlength(p, font=ft)
        if rd:
            rf = font(26, 900); rw = d.textlength(rd, font=rf)
            if rw > w + 10: rf = font(max(16, int(26 * (w + 10) / rw)), 900); rw = d.textlength(rd, font=rf)
            bb = d.textbbox((x, y), p, font=ft)
            d.text((x + w / 2 - rw / 2, bb[1] - 40), rd, font=rf, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255))
        x += w
SUB_Y = 1565

def overlay(t, ov):
    d = ImageDraw.Draw(ov)
    if WIN and t >= WIN["t"][0]:
        win_overlay(d, ov, t - WIN["t"][0], WIN["t"][1] - WIN["t"][0])
    else:
        score_bar(d, t); gauge(d, t); strip(d, ov, t)
        for a, b, bid in TL["boards"]:
            if a <= t < b: board(d, ov, bid, t - a, b - a)
        for bt in TL["beats"]:
            a, b = bt["t"]
            if a <= t < b:
                c = bt.get("card") or bt.get("_x")
                if c: agari_card(d, c, t - a, not bt.get("card"))
    # 字幕: 声の句（1秒前後）ごとに、縁どりの字（参考動画と同じ。帯は敷かない）
    cur = None
    for sy in TL["says"]:
        tt = sy["t"]
        for c, du in sy["chunks"]:
            if tt <= t < tt + du + .25: cur = (c, t - tt)
            tt += du + .08
    if cur: outline_sub(d, cur[0], cur[1])
    text_c(d, W / 2, 1840, "majasco.jp", font(34, 800), (255, 255, 255, 170))

out = os.path.join(SRC, "ov"); os.makedirs(out, exist_ok=True)
ONLY = {int(x) for x in os.environ.get("YK_ONLY", "").split(",") if x}
nf = int(math.ceil(TL["end"] * FPS)); n = 0
for f in range(nf):
    fp = os.path.join(SRC, f"f{f:04d}.png")
    if not os.path.exists(fp) or (ONLY and f not in ONLY): continue
    im = Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); overlay(f / FPS, ov); im.alpha_composite(ov)
    im.convert("RGB").save(os.path.join(out, f"c{f:04d}.png")); n += 1

def build_audio(path):
    """声（VOICEVOX:白上虎太郎・句ごと）＋ BGM 案A（bgm_quirky.py・自作）＋ 細かい効果音（参考動画のように、画面で何か起きるたびに1つ）"""
    import numpy as np, wave as _w, sfx, bgm_quirky as BQ
    SR = 44100; dur = TL["end"]; N = int(dur * SR) + SR
    def load(fp):
        with _w.open(fp) as f: sr_ = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(float) / 32768
        return np.interp(np.arange(int(len(x) * SR / sr_)) * sr_ / SR, np.arange(len(x)), x)
    voice = np.zeros(N); n = 0
    for sy in TL["says"]:
        tt = sy["t"]
        for j, (c, du) in enumerate(sy["chunks"]):
            fp = os.path.join(SRC, "voice", f"s{n:02d}_{j}.wav")
            if os.path.exists(fp):
                x = load(fp); i = int(tt * SR); voice[i:i + len(x)] += x[:N - i]
            tt += du + .08
        n += 1
    ev = []
    for a in TL["acts"]:
        t = a["t"]
        if a["kind"] == "o": ev += [(t + .26, "tap"), (t + .52, "clack")]
        elif a["kind"] == "me": ev += [(t + .4, "tap")] + ([(t + .9, "clack")] if a.get("cut") else [])
        elif a["kind"] == "cut": ev.append((t + .3, "clack"))
        else: ev += [(t + .45, "clack2")]
    for a, b, bid in TL["boards"]: ev.append((a + .05, "pop"))
    for bt in TL["beats"]:
        if bt.get("card") or bt.get("_x"): ev.append((bt["t"][0] + .05, "pop"))
        if bt.get("win"): ev += [(bt["t"][0] + .3, "slap"), (bt["t"][0] + .5, "chime")] + [(bt["t"][0] + 1.4 + j * .11, "tick") for j in range(12)] + [(bt["t"][0] + 3.0, "chime")]
    fx = sfx.render(sorted(ev), dur + 1, sfx.SR); fx = np.interp(np.arange(N) * sfx.SR / SR, np.arange(len(fx)), fx)[:N] if sfx.SR != SR else np.pad(fx, (0, max(0, N - len(fx))))[:N]
    bgm = BQ.master(BQ.song_a(dur + 1), .8)[:N]; bgm = np.pad(bgm, (0, N - len(bgm)))
    # 声のあいだはBGMを少し下げる（参考動画も声の下でずっと鳴っている。下げすぎない）
    env_ = np.sqrt(np.convolve(voice ** 2, np.ones(int(.2 * SR)) / int(.2 * SR), mode="same")); duck = 1 - .35 * np.clip(env_ / (env_.max() + 1e-9) * 4, 0, 1)
    mix = .95 * voice + .55 * fx + .2 * bgm * duck
    mix = mix / (np.abs(mix).max() + 1e-9) * .9
    y = (mix * 32000).astype(np.int16)
    with _w.open(path, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(y.tobytes())

if not ONLY and "--noenc" not in sys.argv:
    wav = os.path.join(SRC, "yk_audio.wav")
    try: build_audio(wav); aud = ["-i", wav]
    except Exception as e: print("音なし:", e); aud = []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(out, "c%04d.png"), *aud, "-vf", "fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    *(["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-shortest"] if aud else []), OUTMP4], check=True)      # 音の大きさはショート動画の -14 LUFS にそろえる
print("ok", n)

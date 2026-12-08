# -*- coding: utf-8 -*-
"""「家で麻雀を始めるとき」: scene.py --scene tezumi --anim のコマ（f0000.png〜）に、今までの3D動画と同じ部品
（make_clip.py の 題名のカード・確認のカード・手順の帯・見出し・字幕・まとめ・締め）をのせて mp4 にする（声・音はまだ）。
サイコロの回は、目のカード（3＋4＝7）と、振った人から反時計回りに 1・2・3… と数える札を席の上に出す（2026-12-07 ユーザーの指定「数字を示す・立ち位置や順番がわかるように」）。
実行: NOTO_JP_STATIC=<Noto Sans JP の ttf のフォルダ> python tools/b3d/tezumi_clip.py <コマのフォルダ> <出力.mp4>
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_clip as MC
from make_clip import W, H, font, text_c, ruby_c, fit, GREEN, ORANGE, INK, WHITE

SRC, OUTMP4 = sys.argv[1], sys.argv[2]
M = json.load(open(os.path.join(SRC, "tz_marks.json"), encoding="utf-8"))
FPS = M["fps"]; FR = M["frames"]

SC = dict(title="麻雀の始め方", kicker="家で打つとき（手積み）", sub="5つの手順で覚える", steps=[
    ("席決め", "せきぎめ", "{東南西北|トンナンシャーペー}を伏せて混ぜ、取った風の席に座る"),
    ("親決め", "おやぎめ", "サイコロを2回振って、最初の親（{起家|チーチャ}）を決める"),
    ("洗牌", "シーパイ", "牌を全部伏せて、4人が両手でよく混ぜる"),
    ("山積み", "やまづみ", "1人17枚×2段の山を作って、前に押し出す"),
    ("配牌", "ハイパイ", "親が振った目で山を割り、4枚ずつ取っていく"),
])
PRE = dict(head="手積みで打つとき", hold=1.6, concl=True, lines=[
    (0.3, "牌を{ 手で混ぜて積む }のが手積み"),
    (1.5, "{自動卓|じどうたく}なら、山も配牌も機械がやる"),
    (2.7, "使う牌は{ 136枚 }", "34種類×4枚"),
    (3.9, "始める前の準備は5つ"),
])
STEP_T = [(8.4, 33.0), (33.0, 46.8), (46.8, 52.8), (52.8, 61.6), (61.6, M["gs"])]      # 手順ごとの時刻（tezumi.py の動きと合わせる）
PRE_T = (4.0, 8.4)
SUM_T = (M["sum"], M["outro"])
GS = M["gs"]; DISC = M["disc"]; CH = M["chon"]; CHL = M["chon_lab"]; HE = M["hai_end"]
SUBS = [
    (8.4, 10.4, "東・南・西・北の4枚は、表にして自分の手前に。"),
    (10.4, 13.4, "伏せて両手で混ぜ、横一列に並べます。"),
    (13.4, 15.4, "並べた人の対面が、サイコロを振ります。"),
    (15.4, 16.4, "出た目は3と4。"),
    (16.4, 19.4, "振った人を1として反時計回りに数えます。7は対面。ここが「仮東」。"),
    (19.4, 21.4, "仮東がもう一度振ります。"),
    (21.4, 22.4, "出た目は2と4。"),
    (22.4, 25.2, "6は下家。下家から順に1枚ずつ取ります。"),
    (25.2, 29.2, "反時計回りに1人1枚。表にして、風を確かめます。"),
    (29.2, 33.0, "東を取った人が仮東の席に。ほかの人も、取った風の席に座ります。"),
    (33.0, 35.0, "次は親決め。仮東がサイコロを振ります。"),
    (35.0, 36.0, "出た目は1と5。"),
    (36.0, 38.6, "6は下家。この人が「仮親」です。"),
    (38.6, 40.4, "仮親がもう一度振ります。"),
    (40.4, 41.4, "出た目は4と6。"),
    (41.4, 44.6, "10は下家。この人が「起家」、最初の親です。"),
    (44.6, 46.8, "風牌は山に戻します。"),
    (46.8, 52.8, "牌を全部伏せたまま、4人が両手でよく混ぜます。これが洗牌です。"),
    (52.8, 56.2, "両手で17枚を、横一列に並べます。"),
    (56.2, 59.2, "その上にもう17枚。17枚×2段で34枚。"),
    (59.2, 61.6, "前に押し出します。4人で136枚の山です。"),
    (61.6, 63.6, "親がサイコロを振ります。"),
    (63.6, 64.6, "出た目は3と4。"),
    (64.6, 67.4, "7は対面。対面の山から取ります。"),
    (67.4, 70.4, "山の持ち主から見て右から、7つ数えて割ります。"),
    (70.4, 72.4, "右の14枚が王牌。3つ目の上をめくって、ドラ表示牌に。"),
    (72.4, CHL, "親から反時計回りに、4枚ずつ取ります。これを3回。"),
    (CHL, CH, "最後はチョンチョン。"),
    (CH, HE, "親は1つとばして上の2枚。子は1枚ずつ取ります。"),
    (HE, GS, "親は14枚、子は13枚。配牌の完成です。"),
    (GS, DISC, "ゲームスタート。親はもう14枚あるので、山からは取りません。"),
    (DISC, M["sum"], "いらない牌を1枚切って始めます。山から取ると多牌になるので注意。"),
]
HOUSE = {0: "振った人", 1: "下家", 2: "対面", 3: "上家"}
LEGEND = [("5・9", 0), ("2・6・10", 1), ("3・7・11", 2), ("4・8・12", 3)]
ROLE_AFTER = {0: "仮東", 2: "仮親", 3: "起家（親）"}      # 何回目のサイコロで、出た席にどの札を付けるか（0始まり）
WIND = {0: "東", 1: "北", 2: "西", 3: "南"}       # 取った風（入れかわる前）。入れかわったあとは席1＝南・席3＝北
WIND2 = {0: "東", 1: "南", 2: "西", 3: "北"}
GAMEW = {(M["oya"] + j) % 4: n for j, n in enumerate(("親", "南家", "西家", "北家"))}      # 配牌のときの呼び名

def P(p):
    if not p or p[2] <= 0 or not (-.05 < p[0] < 1.05 and -.05 < p[1] < 1.05): return None
    return p[0] * W, p[1] * H

OCC = []      # このコマで札・カードが占めている所（頭の上の札は、ここに重なるなら出さない）
def pill_size(d, tx, size):
    """札の幅と高さ。左右の余白＝文字の0.75倍・高さ＝文字の1.62倍（2026-12-08 ユーザーの指定「色塗りの丸カードのバランス」。前は余白0.55倍で窮屈だった）"""
    return d.textlength(tx, font=font(size, 900)) + size * 1.5, round(size * 1.62)
def pill(d, x, y, tx, bg, fg=WHITE, size=40, a=1.0, cy=None):
    """札（色のラベル）。x, y＝下のまん中（cy を渡すと上下のまん中）"""
    ft = font(size, 900); w, h = pill_size(d, tx, size)
    if cy is not None: y = cy + h / 2
    A = lambda c: c + (int(255 * a),) if len(c) == 3 else c
    bgc = tuple(int(bg[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(bg, str) else bg
    d.rounded_rectangle((x - w / 2, y - h, x + w / 2, y), radius=h / 2, fill=A(bgc), outline=(255, 255, 255, int(255 * a)), width=max(3, round(size * .1)))
    text_c(d, x, y - h / 2, tx, ft, (255, 255, 255, int(255 * a)) if fg == WHITE else fg)
    OCC.append((x - w / 2, y - h, x + w / 2, y))
def banner(d, tx, size, cy=700):
    """まん中の白いカード（34枚×4人＝136枚 など）。幅は文字に合わせる（前は幅が決まっていて、長い文字は端までつまっていた）"""
    ft = font(size); tw = d.textlength(tx, font=ft); w = tw + size * 1.9; h = round(size * 2.05)
    box = (W / 2 - w / 2, cy - h / 2, W / 2 + w / 2, cy + h / 2)
    d.rounded_rectangle(box, radius=h / 2, fill=(255, 255, 255, 245), outline=(231, 86, 32, 255), width=6)
    text_c(d, W / 2, cy, tx, ft, INK); OCC.append(box)
def num_circle(d, x, cy, n, r, bg=(231, 86, 32, 255), fs=None):
    """番号の丸。縁は半径に合わせて細く"""
    d.ellipse((x - r, cy - r, x + r, cy + r), fill=bg, outline=WHITE, width=max(3, round(r * .12)))
    text_c(d, x, cy, str(n), font(fs or round(r * 1.25)), WHITE); OCC.append((x - r, cy - r, x + r, cy + r))
def pin(d, x, y, tx, size=32):
    """頭の上の札（下向きの三角で、その人を指す）。x, y＝三角の先"""
    w, h = pill_size(d, tx, size); b = y - 14
    box = (x - w / 2, b - h, x + w / 2, b)
    if any(not (box[2] < o[0] or box[0] > o[2] or box[3] < o[1] or box[1] > o[3]) for o in OCC): return False
    d.polygon([(x - 13, b - 3), (x + 13, b - 3), (x, y)], fill=(231, 86, 32, 255), outline=WHITE)
    pill(d, x, b, tx, ORANGE, size=size); return True

def die_face(v, sz):
    """サイコロの目の絵（白・角丸・1だけ赤）"""
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, sz - 3, sz - 3), radius=sz * .2, fill=(250, 250, 247, 255), outline=(200, 205, 205, 255), width=3)
    P_ = {1: [(.5, .5)], 2: [(.28, .28), (.72, .72)], 3: [(.26, .26), (.5, .5), (.74, .74)], 4: [(.28, .28), (.72, .28), (.28, .72), (.72, .72)],
          5: [(.26, .26), (.74, .26), (.5, .5), (.26, .74), (.74, .74)], 6: [(.28, .24), (.72, .24), (.28, .5), (.72, .5), (.28, .76), (.72, .76)]}[v]
    r = sz * (.12 if v == 1 else .075)
    for x, y in P_: d.ellipse((x * sz - r, y * sz - r, x * sz + r, y * sz + r), fill=(201, 47, 66, 255) if v == 1 else (31, 42, 40, 255))
    return im

STEP_C = .2      # 1つ数える間（手早く。2026-12-07 ユーザーの指定「長引かせない」）
LEAD = .4       # 真上の画角になってから数え始めるまで
CARD_H = 262     # 目のカードの高さ（620〜882）。凡例4行が余白をもって入る高さ
CARD_B = 620 + CARD_H
def dice_card(d, r, ts, done):
    """サイコロの目（3＋4＝7）と、出目の数え方（5・9 振った人／2・6・10 下家／…）。振ったあとは、数え終わるまでずっと出す
    （2026-12-07 ユーザーの指定「5・9は自分、みたいなのがわかる演出を、サイコロを振った後には常に出しておく」）。done＝数え終えて、当たった行を光らせる"""
    s, t0, a, b, hs = r; a_ = min(1, ts * 5); y = 620 + int((1 - a_) * 20); h = CARD_H
    A = lambda v: int(v * a_)
    d.rounded_rectangle((60, y, W - 60, y + h), radius=40, fill=(12, 20, 22, A(220)), outline=(231, 86, 32, A(255)), width=6); OCC.append((60, y, W - 60, y + h))
    x = 104
    for n, v in enumerate((a, b)):
        im = die_face(v, 96)
        if a_ < 1: im.putalpha(im.getchannel("A").point(lambda q: int(q * a_)))
        d._image.alpha_composite(im, (x, y + h // 2 - 48)); x += 96
        if n == 0: text_c(d, x + 26, y + h // 2 - 2, "＋", font(50), (255, 255, 255, A(255))); x += 52
    text_c(d, x + 32, y + h // 2 - 2, "＝", font(50), (255, 255, 255, A(255)))
    d.ellipse((x + 62, y + h // 2 - 50, x + 162, y + h // 2 + 50), fill=(231, 86, 32, A(255)))
    text_c(d, x + 112, y + h // 2 - 2, str(a + b), font(64), (255, 255, 255, A(255)))
    lx = x + 196; d.line((lx - 20, y + 30, lx - 20, y + h - 30), fill=(255, 255, 255, A(70)), width=3)
    text_c(d, (lx + W - 80) / 2, y + 40, "出目の数え方（振った人＝1）", font(30, 800), (200, 215, 212, A(255)))
    hit = (hs - s) % 4
    for k, (nums, rel) in enumerate(LEGEND):
        yy = y + 74 + k * 44; on = done and rel == hit
        if on: d.rounded_rectangle((lx - 12, yy - 3, W - 100, yy + 40), radius=20, fill=(231, 86, 32, A(255)))
        d.text((lx, yy), nums, font=font(32, 900), fill=(255, 255, 255, A(255)) if on else (255, 200, 170, A(255)))
        d.text((lx + 172, yy), HOUSE[rel], font=font(32, 800), fill=(255, 255, 255, A(255)))

def count_ring(d, m, r, ts, role):
    """真上（振った人が画面の下）から、振った人を1として反時計回りに 1・2・3… を手早く出す。数え終わった席はオレンジで大きく＋札（仮東など）。
    席の下に、振った人から見た呼び名"""
    s, t0, a, b, hs = r; N = a + b
    for j in range(4):
        sj = (s + j) % 4; p = P(m["seatf"][str(sj)])
        if not p or p[1] <= 860: continue
        p = (p[0], max(p[1], CARD_B + 10 + 58))
        if p[1] > 1250:      # 下の席（振った人）は丸の左に、丸と上下をそろえて。下に出すと2行の字幕に隠れた
            tw, _ = pill_size(d, HOUSE[j], 28); pill(d, p[0] - 58 - 12 - tw / 2, 0, HOUSE[j], (12, 20, 22), size=28, a=.9, cy=p[1])
        else:      # ほかの席は丸のすぐ下（大きい丸でも小さい丸でも同じ位置）
            pill(d, p[0], p[1] + 58 + 10 + pill_size(d, HOUSE[j], 28)[1], HOUSE[j], (12, 20, 22), size=28, a=.9)
    shown = min(N, int(max(0.0, ts - LEAD) / STEP_C) + 1) if ts >= LEAD else 0
    last = {}
    for n in range(1, shown + 1): last[(s + n - 1) % 4] = n
    for sj, n in last.items():
        p = P(m["seatf"][str(sj)])
        if not p or p[1] < 860: continue
        fin = (n == N); rr = 58 if fin else 42
        p = (p[0], max(p[1], CARD_B + 10 + rr))      # 上の席の丸は、目のカードにかからない所まで下げる
        num_circle(d, p[0], p[1], n, rr, (231, 86, 32, 255) if fin else (23, 112, 131, 255), 64 if fin else 48)
        if fin and role and ts >= LEAD + N * STEP_C + .2:      # 札は丸の横に（上に出すと、上の席では目のカードに重なった）
            tw, _ = pill_size(d, role, 34); side = 1 if p[0] + rr + 12 + tw < W - 20 else -1
            pill(d, p[0] + side * (rr + 12 + tw / 2), 0, role, ORANGE, size=34, cy=p[1])
    # 反時計回りの矢印（はじめの席から次の席へ）
    p0, p1 = P(m["seatf"][str(s)]), P(m["seatf"][str((s + 1) % 4)])
    if p0 and p1 and ts < LEAD + 2 * STEP_C + .6:
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2; cx, cy = (p0[0] + (P(m["seatf"][str((s + 2) % 4)]) or p0)[0]) / 2, (p0[1] + (P(m["seatf"][str((s + 2) % 4)]) or p0)[1]) / 2
        vx, vy = mx - cx, my - cy; L = max(1, math.hypot(vx, vy)); ax, ay = mx + vx / L * 30, my + vy / L * 30
        tx, ty = p1[0] - p0[0], p1[1] - p0[1]; T = max(1, math.hypot(tx, ty)); tx, ty = tx / T, ty / T
        d.line((ax - tx * 60, ay - ty * 60, ax + tx * 40, ay + ty * 40), fill=(255, 200, 170, 255), width=10)
        d.polygon([(ax + tx * 66, ay + ty * 66), (ax + tx * 30 - ty * 22, ay + ty * 30 + tx * 22), (ax + tx * 30 + ty * 22, ay + ty * 30 - tx * 22)], fill=(255, 200, 170, 255))

def box_card(d, y, h):
    d.rounded_rectangle((60, y, W - 60, y + h), radius=44, fill=(12, 20, 22, 220), outline=(231, 86, 32, 255), width=6)

def xmark(d, x, y, r=34):
    d.ellipse((x - r - 5, y - r - 5, x + r + 5, y + r + 5), fill=(255, 255, 255, 255)); d.ellipse((x - r, y - r, x + r, y + r), fill=(201, 47, 66, 255))
    for sg in (1, -1): d.line((x - r * .45, y - r * .45 * sg, x + r * .45, y + r * .45 * sg), fill=WHITE, width=8)

def overlay(t, m, im):
    d = ImageDraw.Draw(im); OCC.clear()
    if t < PRE_T[0]:
        MC.title_card(d, SC, t, PRE_T[0]); return
    if t < PRE_T[1]:
        MC.pre_card(d, PRE, t - PRE_T[0]); return
    if t >= M["outro"]:
        MC.outro_card(im, t - M["outro"], M["end"] - M["outro"]); return
    if t >= SUM_T[0]:
        MC.summary(d, SC, t - SUM_T[0]); return
    if t >= GS:      # ゲームスタート（見取り図・頭の札は、注意のカードのあとで）: 帯は全部済み。見出しの代わりに注意のカード
        MC.rail(d, SC["steps"], len(STEP_T), done_all=True)
        k = min(1, (t - GS) * 4); y = 330 + int((1 - k) * 20)
        box_card(d, y, 356)
        text_c(d, W / 2, y + 66, "ゲームスタート", font(64), (255, 255, 255, int(255 * k)))
        MC.ruby_c(d, W / 2, y + 160, "親は配牌で{ 14枚 }。山から取らずに1枚切る", fit(d, "親は配牌で 14枚。山から取らずに1枚切る", 40, W - 180, 800), (255, 255, 255, int(255 * k)), 22)
        d.rounded_rectangle((110, y + 222, W - 110, y + 322), radius=28, fill=(201, 47, 66, int(255 * k)))
        MC.ruby_c(d, W / 2, y + 282, "山から取ると{多牌|ターハイ}（アガれない）", fit(d, "山から取ると多牌（アガれない）", 40, W - 260, 900), (255, 255, 255, int(255 * k)), 22)
        p = P(m.get("oyahand"))
        if p and p[1] > 720: pill(d, p[0], p[1] - 16, "親 14枚" if t < DISC + .3 else "親 13枚", ORANGE, size=36)
        pw = P(m.get("oyawall"))
        if pw and t < DISC and pw[1] > 720: xmark(d, pw[0], pw[1] - 30)
        pr = P(m.get("river"))
        if pr and t >= DISC + .6 and pr[1] > 720: pill(d, pr[0], pr[1] - 20, "1枚切る", GREEN, size=34)
        roles_layer(d, t, m)
        for a, b, s in SUBS:
            if a <= t < b: MC.subtitle(d, s, t - a)
        return
    cur = next((k for k, (a, b) in enumerate(STEP_T) if a <= t < b), len(STEP_T) - 1)
    MC.rail(d, SC["steps"], cur)
    MC.headline(d, cur, SC["steps"][cur], (t - STEP_T[cur][0]))
    # サイコロ: 止まったら、目と出目の数え方のカードを出し続ける。真上の画角で数える（ほかの札は出さない＝重ならない）
    for i, (r, (wa, wb)) in enumerate(zip(M["rolls"], M["count_win"])):
        if r[1] + 1.0 <= t < wb:
            dice_card(d, r, t - r[1] - 1.0, t >= wa + LEAD + (r[2] + r[3]) * STEP_C)
            if t >= wa: count_ring(d, m, r, t - wa, ROLE_AFTER.get(i))
    # 風牌を取る順（1〜4）と取った風
    if M["draw_t"]["1"] - .3 <= t < 33.0:
        wd = WIND if t < M["tswap"] else WIND2
        for n, s in enumerate((1, 2, 3, 0)):
            t_ = M["draw_t"][str(s)]; p = P(m["strip"][str(s)])
            if not p or p[1] < 860: continue
            if t_ - .3 <= t < t_ + .8 and t < 29.0:
                pill(d, p[0], p[1] - 28, f"{n + 1}番目", ORANGE, size=36)      # 取る所の真上に（浮かせると人の頭にかかった）
            elif t >= t_ + .8: pill(d, p[0], p[1] - 28, wd[s], GREEN, size=36)
    # 山の枚数
    if M["lo_a"] + 1.0 <= t < M["push"] + .9:
        a, b = (P(x) for x in m["walls"]["0"])
        if a and b and min(a[1], b[1]) > 900: pill(d, (a[0] + b[0]) / 2, min(a[1], b[1]) - 26, "17枚" if t < M["hi_a"] + .6 else "17枚×2段＝34枚", GREEN, size=40)
    if M["push"] + 1.0 <= t < 61.6:
        banner(d, "34枚×4人＝136枚", 56)
    # 開門: 山の持ち主から見て右から7つ数える（手早く）→ 王牌・ドラ表示牌
    if 67.8 <= t < 72.4:
        nn = min(7, int((t - 67.8) / .2) + 1)
        for j in range(nn):
            p = P(m["wall0"][16 - j])
            if p:
                num_circle(d, p[0], p[1] - 62, j + 1, 25, fs=32)
    if M["split"] + .6 <= t < 72.4:
        a, b = P(m["wall0"][10]), P(m["wall0"][16])
        if a and b: pill(d, (a[0] + b[0]) / 2, min(a[1], b[1]) - 98, "王牌（14枚）", GREEN, size=32)
    if M["dora_t"] + .6 <= t < 72.4:
        p = P(m["dora"])
        if p: pill(d, p[0], p[1] + 96, "ドラ表示牌", ORANGE, size=32)
    # 配牌: いま取っている人を光らせる（親・南家・西家・北家）
    if 72.4 <= t < HE:
        now = [s_ for (t_, s_) in M["take_ev"] if t_ - .35 <= t < t_ + .6]
        if t < CHL or t >= CH:
            for s in range(4):
                p = P(m["hand"][str(s)])
                if p and p[1] > 860: pill(d, p[0], p[1] - 10, GAMEW[s], ORANGE if s in now else (12, 20, 22), size=32, a=1 if s in now else .85)
        if t < CHL:
            nround = min(3, int((t - 72.6) / 2.0) + 1)
            banner(d, f"4枚ずつ × 3回（{nround}回目）", 48)
        else:
            banner(d, "チョンチョン：親は2枚・子は1枚", 44)
    # チョンチョン: 横から、取る5枚にだれが取るかの札（取ったら消す）
    if CHL <= t < HE and "chon" in m:
        lab = [f"{GAMEW[M['chon_who'][0]]}①", GAMEW[M["chon_who"][1]], GAMEW[M["chon_who"][2]], GAMEW[M["chon_who"][3]], f"{GAMEW[M['chon_who'][4]]}②"]
        tk = [CH, CH + 1.0, CH + 1.9, CH + 2.8, CH]
        for j in range(5):
            if t >= tk[j] + .1: continue
            p = P(m["chon"][j])
            if not p: continue
            up = j in (0, 2, 4)
            col = ORANGE if M["chon_who"][j] == M["oya"] else GREEN
            pill(d, p[0], p[1] - 60 if up else p[1] + 130, lab[j], col, size=30)
    if HE <= t < GS:
        for s in range(4):
            p = P(m["hand"][str(s)])
            if p and p[1] > 860: pill(d, p[0], p[1] - 10, "親 14枚" if s == M["oya"] else "13枚", ORANGE if s == M["oya"] else GREEN, size=36)
    roles_layer(d, t, m)
    # 字幕
    for a, b, s in SUBS:
        if a <= t < b: MC.subtitle(d, s, t - a)

def roles_now(t):
    """いま、だれが仮東・仮親・起家か（席→札）。決まってから、次の役に替わるまで出し続ける"""
    R_ = M["rolls"]; W_ = M["count_win"]; out = {}
    if W_[0][1] <= t < W_[3][1]: out[R_[0][4]] = "仮東"
    if W_[2][1] <= t < W_[3][1]: out[R_[2][4]] = "仮親"
    if t >= W_[3][1]: out[R_[3][4]] = "起家（親）" if t < 72.4 else "親"
    return out

def roles_layer(d, t, m):
    """仮東・仮親・起家（親）が、画角が変わってもわかるように（2026-12-08 ユーザーの指定）:
    ① その人の頭の上に下向きの札（画面の中で、ほかの札・カードに重ならないときだけ）
    ② 右下に「上から見た席」の小さな見取り図。画面の上＝卓の向こうになるように、カメラに合わせて回す（真上で数えている間は出さない）"""
    ro = roles_now(t)
    if not ro or t >= SUM_T[0]: return
    for s_, lab in ro.items():
        hp = m.get("phead", {}).get(str(s_)); bo = m.get("seato", {}).get(str(s_))
        if not hp or hp[2] <= 0: continue
        cands = [(hp[0], hp[1])]      # 頭の上。見出しの裏に隠れる寄りの画角では、胸のあたり（頭と椅子の間）を指す
        if bo and bo[2] > 0: cands += [(hp[0] + (bo[0] - hp[0]) * k, hp[1] + (bo[1] - hp[1]) * k) for k in (.45, .3)]
        for cx_, cy_ in cands:
            x, y = cx_ * W, cy_ * H
            if .06 * W < x < .94 * W and 700 < y < 1420 and pin(d, x, y, lab): break
    if any(a <= t < b + .6 for a, b in M["count_win"]) or "camup" not in m: return
    cx, cy, R0 = W - 60 - 120, 1318, 120      # カード 240×240（右下・字幕の上）
    box = (cx - R0, cy - R0 - 10, cx + R0, cy + R0)
    if any(not (box[2] < o[0] or box[0] > o[2] or box[3] < o[1] or box[1] > o[3]) for o in OCC): return
    d.rounded_rectangle(box, radius=30, fill=(12, 20, 22, 215), outline=(255, 255, 255, 90), width=3)
    text_c(d, cx, cy - R0 + 18, "上から見た席", font(22, 800), (200, 215, 212, 255))
    a = m["camup"]; tc = (cx, cy + 14)
    def sp(ang, r):      # 卓の向き ang（ワールドの角度）→ 見取り図の点。カメラの上の向き a が見取り図の上
        return tc[0] + r * math.cos(ang - (a - math.pi / 2)), tc[1] - r * math.cos(ang - a)
    corners = [sp(a0, 46 * math.sqrt(2)) for a0 in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)]
    d.polygon(corners, fill=(231, 86, 32, 255)); d.polygon([sp(a0, 36 * math.sqrt(2)) for a0 in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)], fill=(42, 157, 160, 255))
    for s_ in range(4):
        ang = -math.pi / 2 + s_ * math.pi / 2      # 席0＝ワールドの -y 側
        x, y = sp(ang, 74)
        if s_ in ro: pill(d, x, 0, ro[s_].replace("（親）", ""), ORANGE, size=22, cy=y)
        else: d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(120, 140, 136, 255), outline=WHITE, width=3)

def dim(t):
    dd = abs(t - M["tswap"]); return max(0.0, 1 - dd / .45)

os.makedirs(os.path.join(SRC, "ov"), exist_ok=True)
n = 0
ONLY = {int(x) for x in os.environ.get("TZ_ONLY", "").split(",") if x}      # 試しに一部のコマだけ作る（TZ_ONLY=105,170 …。音と動画は作らない）
for f, m in enumerate(FR):
    fp = os.path.join(SRC, f"f{f:04d}.png")
    if not os.path.exists(fp) or (ONLY and f not in ONLY): continue
    t = f / FPS
    im = Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS)
    dm = dim(t)
    if dm > 0: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * dm))))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t >= M["outro"]: overlay(t, m, im)
    else: overlay(t, m, ov); im.alpha_composite(ov)
    im.convert("RGB").save(os.path.join(SRC, "ov", f"c{f:04d}.png")); n += 1


def build_audio(path):
    """音（2026-12-07 ユーザーの指定「音も入れて」）: 牌を置く音（tezumi.py の SND）・洗牌のジャラジャラ・サイコロが転がる音・
    数える札とカードの「ポン」・ゲームスタートのチャイム ＋ 和モダンのBGM（入り・締めも。ほかの3D動画と同じ music.py）"""
    import numpy as np, sfx, music
    ev = []; last = -1.0
    for t, k in sorted(M["snd"]):      # 同じ瞬間にたくさん置く所（山積み・押し出し）は、間を空けて1つに
        if t - last >= .07: ev.append((t, k)); last = t
    # 洗牌: 牌と牌が当たる音（録音した tt）を、高さと強さを少しずつ変えて細かく重ねる（2026-12-08 ユーザーの指定。前のジャラジャラは作った雑音だった）
    rng = np.random.default_rng(12); n_ = 0
    def tt_hit(vol, pitch):
        x = sfx.SOUNDS["clackt"]() if os.path.isdir(sfx.REC) else sfx.clack(1.0, ring=.35)
        x = np.interp(np.arange(0, len(x) - 1, pitch), np.arange(len(x)), x); return vol * x
    a, b = M["shuffle"]; tt = a
    while tt < b:
        k = f"shuf{n_}"; v = .32 + .4 * rng.random(); pt = .9 + .3 * rng.random()
        sfx.SOUNDS[k] = (lambda v=v, pt=pt: tt_hit(v, pt)); ev.append((tt, k)); n_ += 1
        tt += .035 + .09 * rng.random()
    # サイコロ: 軽い「カラカラ」（小さく高い音が、はずむたびに弱く・間が短く。2026-12-08 ユーザーの指定「もっと軽く」。前は打牌の音で重かった）
    for j, (dt, v) in enumerate(((.05, .26), (.17, .2), (.27, .15), (.35, .11), (.42, .08), (.48, .06), (.53, .04))):
        k = f"dice{j}"
        sfx.SOUNDS[k] = (lambda v=v, j=j: v * sfx._modes([5600 + 300 * (j % 3), 8200, 10400], [1, .55, .35], [7, 5, 3], n_ms=45, click=.7, seed=70 + j))
    for r in M["rolls"]:
        for j, dt in enumerate((.05, .17, .27, .35, .42, .48, .53)): ev.append((r[1] + dt, f"dice{j}"))
    for r, (wa, wb) in zip(M["rolls"], M["count_win"]):
        ev.append((r[1] + 1.05, "pop"))      # 目のカード
        for n in range(r[2] + r[3]): ev.append((wa + LEAD + n * STEP_C, "tick"))
        ev.append((wa + LEAD + (r[2] + r[3]) * STEP_C, "chime"))
    for s_ in M["draw_t"].values(): ev.append((s_ + .8, "pop"))
    ev += [(M["push"] + 1.0, "pop"), (M["split"] + .6, "pop"), (M["dora_t"] + .6, "pop"), (CHL, "pop"), (HE, "chime"), (GS, "jingle")]
    ev += [(M["lo_a"] + 1.0, "pop"), (M["hi_a"] + .6, "pop")]
    for j in range(7): ev.append((67.8 + j * .2, "tick"))
    dur = M["end"]; fx = sfx.render(ev, dur, sfx.SR)[:int(dur * sfx.SR)] * .8
    mix, sr = music.score(fx, sfx.SR, bgm_from=3.0, outro_at=M["outro"] + .2)
    music.save(path, mix[:int(dur * sr)])


if "--noenc" not in sys.argv and not ONLY:
    wav = os.path.join(SRC, "tz_audio.wav"); build_audio(wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(SRC, "ov", "c%04d.png"), "-i", wav, "-vf", "fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", OUTMP4], check=True)
print("ok", n)

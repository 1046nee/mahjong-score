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
STEP_T = [(8.4, 32.4), (32.4, 45.0), (45.0, 51.0), (51.0, 60.0), (60.0, 82.4)]      # 手順ごとの時刻（tezumi.py の動きと合わせる）
PRE_T = (4.0, 8.4)
SUM_T = (82.4, M["outro"])
SUBS = [
    (8.4, 10.4, "東・南・西・北の4枚を、表にして自分の手前に置きます。"),
    (10.4, 13.4, "伏せて両手で混ぜ、横一列に並べます。"),
    (13.4, 15.8, "並べた人の対面が、サイコロを振ります。"),
    (15.8, 18.8, "振った人から反時計回りに数えます。7は対面。ここが「仮東」。"),
    (18.8, 21.2, "仮東がもう一度振ります。"),
    (21.2, 24.2, "6は下家。下家から順に1枚ずつ取ります。"),
    (24.2, 28.4, "反時計回りに1人1枚。表にして、風を確かめます。"),
    (28.4, 32.4, "東を取った人が仮東の席に。ほかの人も、取った風の席に座ります。"),
    (32.4, 34.8, "次は親決め。仮東がサイコロを振ります。"),
    (34.8, 37.6, "6は下家。この人が「仮親」です。"),
    (37.6, 39.8, "仮親がもう一度振ります。"),
    (39.8, 42.8, "10は下家。この人が「起家」、最初の親です。"),
    (42.8, 45.0, "風牌は山に戻します。"),
    (45.0, 51.0, "牌を全部伏せたまま、4人が両手でよく混ぜます。これが洗牌です。"),
    (51.0, 54.4, "両手で17枚を、横一列に並べます。"),
    (54.4, 57.4, "その上にもう17枚。17枚×2段で34枚。"),
    (57.4, 60.0, "前に押し出します。4人で136枚の山です。"),
    (60.0, 62.4, "親がサイコロを振ります。"),
    (62.4, 65.4, "7は対面。対面の山から取ります。"),
    (65.4, 68.0, "山の右から7つ数えて、そこで割ります。"),
    (68.0, 70.4, "右の14枚が王牌。3つ目の上をめくってドラ表示牌に。"),
    (70.4, 76.9, "親から順に、4枚ずつ取ります。これを3回。"),
    (76.9, 79.4, "最後は、親が2枚、子は1枚ずつ。"),
    (79.4, 82.4, "親は14枚、子は13枚。配牌の完成です。"),
]
HOUSE = {0: "振った人", 1: "下家", 2: "対面", 3: "上家"}
ROLE_AFTER = {0: "仮東", 2: "仮親", 3: "起家（親）"}      # 何回目のサイコロで、出た席にどの札を付けるか（0始まり）
WIND = {0: "東", 1: "北", 2: "西", 3: "南"}       # 取った風（入れかわる前）。入れかわったあとは席1＝南・席3＝北
WIND2 = {0: "東", 1: "南", 2: "西", 3: "北"}

def P(p):
    if not p or p[2] <= 0 or not (-.05 < p[0] < 1.05 and -.05 < p[1] < 1.05): return None
    return p[0] * W, p[1] * H

def pill(d, x, y, tx, bg, fg=WHITE, size=40, a=1.0, ring=None):
    """札（色のラベル）。x, y＝下のまん中"""
    ft = font(size, 900); w = d.textlength(tx, font=ft) + size * 1.1; h = size * 1.6
    A = lambda c: c + (int(255 * a),) if len(c) == 3 else c
    bgc = tuple(int(bg[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(bg, str) else bg
    d.rounded_rectangle((x - w / 2, y - h, x + w / 2, y), radius=h / 2, fill=A(bgc), outline=(255, 255, 255, int(255 * a)), width=5)
    text_c(d, x, y - h / 2 - 2, tx, ft, (255, 255, 255, int(255 * a)) if fg == WHITE else fg)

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
LEAD = .4       # 目のカードが出てから数え始めるまで
def dice_card(d, r, ts):
    """サイコロの目（3＋4＝7）と、だれになるか。見出しのカードの下（y 620〜820）。ts＝数える時間の始まりからの秒"""
    s, t0, a, b, hs = r; a_ = min(1, ts * 5); y = 620 + int((1 - a_) * 20); h = 200
    d.rounded_rectangle((90, y, W - 90, y + h), radius=40, fill=(12, 20, 22, int(215 * a_)), outline=(231, 86, 32, int(255 * a_)), width=6)
    x = 150
    for n, v in enumerate((a, b)):
        im = die_face(v, 120)
        if a_ < 1: im.putalpha(im.getchannel("A").point(lambda q: int(q * a_)))
        d._image.alpha_composite(im, (x, y + 40)); x += 120
        if n == 0: text_c(d, x + 34, y + 100, "＋", font(64), (255, 255, 255, int(255 * a_))); x += 68
    text_c(d, x + 48, y + 100, "＝", font(64), (255, 255, 255, int(255 * a_)))
    d.ellipse((x + 96, y + 36, x + 224, y + 164), fill=(231, 86, 32, int(255 * a_)))
    text_c(d, x + 160, y + 98, str(a + b), font(80), (255, 255, 255, int(255 * a_)))
    k2 = min(1, max(0, (ts - (LEAD + (a + b) * STEP_C)) / .2))
    if k2 > 0: text_c(d, x + 330, y + 98, f"→ {HOUSE[(hs - s) % 4]}", font(60), (255, 200, 170, int(255 * k2)))

def count_ring(d, m, r, ts, role):
    """振った人を1として反時計回りに、席の上へ 1・2・3… を手早く出す。数え終わった席はオレンジで大きく＋札（仮東など）。
    席の下に、振った人から見た呼び名（振った人・下家・対面・上家）"""
    s, t0, a, b, hs = r; N = a + b
    for j in range(4):
        sj = (s + j) % 4; p = P(m["seatf"][str(sj)])
        if p: pill(d, p[0], p[1] + 108, HOUSE[j], (12, 20, 22), size=30, a=.9)
    shown = min(N, int(max(0.0, ts - LEAD) / STEP_C) + 1) if ts >= LEAD else 0
    last = {}
    for n in range(1, shown + 1): last[(s + n - 1) % 4] = n
    for sj, n in last.items():
        p = P(m["seatf"][str(sj)])
        if not p: continue
        fin = (n == N)
        rr = 60 if fin else 44
        d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), fill=(231, 86, 32, 255) if fin else (23, 112, 131, 255), outline=(255, 255, 255, 255), width=6)
        text_c(d, p[0], p[1] - 2, str(n), font(66 if fin else 50), WHITE)
        if fin and role and ts >= LEAD + N * STEP_C + .2: pill(d, p[0], p[1] - rr - 8, role, ORANGE, size=36)

def overlay(t, m, im):
    d = ImageDraw.Draw(im)
    if t < PRE_T[0]:
        MC.title_card(d, SC, t, PRE_T[0]); return
    if t < PRE_T[1]:
        MC.pre_card(d, PRE, t - PRE_T[0]); return
    if t >= M["outro"]:
        MC.outro_card(im, t - M["outro"], M["end"] - M["outro"]); return
    if t >= SUM_T[0]:
        MC.summary(d, SC, t - SUM_T[0]); return
    cur = next((k for k, (a, b) in enumerate(STEP_T) if a <= t < b), len(STEP_T) - 1)
    MC.rail(d, SC["steps"], cur)
    MC.headline(d, cur, SC["steps"][cur], (t - STEP_T[cur][0]))
    # サイコロ: 真上の画角のあいだだけ、目のカードと数える札（ほかの札は出さない＝重ならない）
    for i, (r, (wa, wb)) in enumerate(zip(M["rolls"], M["count_win"])):
        if wa <= t < wb:
            dice_card(d, r, t - wa); count_ring(d, m, r, t - wa, ROLE_AFTER.get(i))
    # 取った風（表にした牌の上）。真上の画角では、その席の前に
    if M["draw_t"]["1"] + .8 <= t < 32.4:
        wd = WIND if t < M["tswap"] else WIND2
        for s in range(4):
            if t < M["draw_t"][str(s)] + .8: continue
            p = P(m["strip"][str(s)])
            if p and p[1] > 860: pill(d, p[0], p[1] - 28, wd[s], GREEN, size=36)
    # 山の枚数
    if M["lo_a"] + 1.0 <= t < M["push"] + .9:
        a, b = (P(x) for x in m["walls"]["0"])
        if a and b and min(a[1], b[1]) > 900: pill(d, (a[0] + b[0]) / 2, min(a[1], b[1]) - 26, "17枚" if t < M["hi_a"] + .6 else "17枚×2段＝34枚", GREEN, size=40)
    if M["push"] + 1.0 <= t < 60.0:
        d.rounded_rectangle((170, 640, W - 170, 760), radius=60, fill=(255, 255, 255, 245), outline=(231, 86, 32, 255), width=6)
        text_c(d, W / 2, 698, "34枚×4人＝136枚", font(60), INK)
    # 開門: 右から7つ数える（手早く）→ 王牌・ドラ表示牌
    if 65.8 <= t < 70.4:
        nn = min(7, int((t - 65.8) / .2) + 1)
        for j in range(nn):
            p = P(m["wall0"][16 - j])
            if p:
                d.ellipse((p[0] - 28, p[1] - 92, p[0] + 28, p[1] - 36), fill=(231, 86, 32, 255), outline=(255, 255, 255, 255), width=5)
                text_c(d, p[0], p[1] - 66, str(j + 1), font(36), WHITE)
    if M["split"] + .6 <= t < 70.4:
        a, b = P(m["wall0"][10]), P(m["wall0"][16])
        if a and b: pill(d, (a[0] + b[0]) / 2, min(a[1], b[1]) - 104, "王牌（14枚）", GREEN, size=34)
    if M["dora_t"] + .6 <= t < 70.4:
        p = P(m["dora"])
        if p: pill(d, p[0], p[1] + 104, "ドラ表示牌", ORANGE, size=34)
    # 配牌
    if 70.6 <= t < M["chon"]:
        nround = min(3, int((t - 70.6) / 2.0) + 1)
        d.rounded_rectangle((200, 640, W - 200, 760), radius=60, fill=(255, 255, 255, 245), outline=(231, 86, 32, 255), width=6)
        text_c(d, W / 2, 698, f"4枚ずつ × 3回（{nround}回目）", font(52), INK)
    if M["chon"] <= t < M["hai_end"]:
        d.rounded_rectangle((200, 640, W - 200, 760), radius=60, fill=(255, 255, 255, 245), outline=(231, 86, 32, 255), width=6)
        text_c(d, W / 2, 698, "親は2枚・子は1枚", font(56), INK)
    if 80.4 <= t < 82.4:      # 真上の画角になってから
        for s in range(4):
            p = P(m["hand"][str(s)])
            if p and p[1] > 860: pill(d, p[0], p[1] - 10, "親 14枚" if s == M["oya"] else "13枚", ORANGE if s == M["oya"] else GREEN, size=36)
    # 字幕
    for a, b, s in SUBS:
        if a <= t < b: MC.subtitle(d, s, t - a)

def dim(t):
    dd = abs(t - M["tswap"]); return max(0.0, 1 - dd / .45)

os.makedirs(os.path.join(SRC, "ov"), exist_ok=True)
n = 0
for f, m in enumerate(FR):
    fp = os.path.join(SRC, f"f{f:04d}.png")
    if not os.path.exists(fp): continue
    t = f / FPS
    im = Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS)
    dm = dim(t)
    if dm > 0: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * dm))))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t >= M["outro"]: overlay(t, m, im)
    else: overlay(t, m, ov); im.alpha_composite(ov)
    im.convert("RGB").save(os.path.join(SRC, "ov", f"c{f:04d}.png")); n += 1
if "--noenc" not in sys.argv:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(SRC, "ov", "c%04d.png"), "-vf", "fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", OUTMP4], check=True)
print("ok", n)

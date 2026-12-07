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
STEP_T = [(8.4, 42.6), (42.6, 58.6), (58.6, 66.6), (66.6, 81.6), (81.6, 108.6)]      # 手順ごとの時刻（tezumi.py の動きと合わせる）
PRE_T = (4.0, 8.4)
SUM_T = (108.6, M["outro"])
SUBS = [
    (8.6, 12.6, "まず、東・南・西・北の4枚を、自分の手前に表にして出します。"),
    (12.6, 14.6, "4枚を伏せて、"),
    (14.6, 18.2, "両手で混ぜて、横一列に並べます。"),
    (18.2, 20.6, "並べた人の対面が、サイコロを振ります。"),
    (20.6, 25.6, "振った人を1として、反時計回りに数えます。7は対面。"),
    (25.6, 26.0, "ここが「仮東」の席です。"),
    (26.0, 28.6, "仮東がもう一度振ります。"),
    (28.6, 32.0, "6は下家。下家から順に1枚ずつ取ります。"),
    (32.0, 37.8, "反時計回りに1人1枚。表にして、どの風かを見ます。"),
    (37.8, 42.6, "東を取った人が仮東の席に。ほかの人も、取った風の席に座ります。"),
    (42.6, 45.6, "次は親決め。仮東がサイコロを振ります。"),
    (45.6, 49.0, "6は下家。この人が「仮親」です。"),
    (49.0, 51.6, "仮親がもう一度振ります。"),
    (51.6, 55.6, "10は下家。この人が「起家」、最初の親です。"),
    (55.6, 58.6, "これで席と親が決まりました。風牌は山に戻します。"),
    (58.6, 66.6, "牌を全部伏せたまま、4人が両手でよく混ぜます。これが洗牌です。"),
    (66.6, 72.4, "自分の前に、両手で17枚を横一列に並べます。"),
    (72.4, 77.8, "その上にもう17枚。17枚×2段で、34枚の山です。"),
    (77.8, 81.6, "両手で前に押し出します。4人で136枚になります。"),
    (81.6, 84.0, "親がサイコロを振ります。"),
    (84.0, 87.6, "7は対面。対面の山から取ります。"),
    (87.6, 91.0, "その山の右から、出た目の数だけ数えて割ります。"),
    (91.0, 93.4, "右に残した14枚が王牌。3つ目の上をめくって、ドラ表示牌にします。"),
    (93.2, 103.0, "割った所から、親から順に2幢、4枚ずつ。これを3回くり返します。"),
    (103.0, 106.0, "最後は、親が上の牌を2枚、子は1枚ずつ取ります。"),
    (106.0, 108.6, "親は14枚、子は13枚。これで配牌の完成です。"),
]
HOUSE = {0: "振った人", 1: "下家", 2: "対面", 3: "上家"}
ROLE = [  # (席, 札, 出す時刻, 消す時刻)
    (0, "仮東", 25.4, 42.6), (1, "仮親", 48.4, 58.6), (2, "起家（親）", 55.0, 58.6), (2, "親", 81.6, 108.6),
]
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

def dice_card(d, r, ts):
    """サイコロの目（3＋4＝7）と、だれになるか。見出しのカードの下（y 610〜）。ts＝サイコロが止まってからの秒"""
    s, t0, a, b, hs = r; a_ = min(1, ts * 4); y = 620 + int((1 - a_) * 24); h = 200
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
    who = HOUSE[(hs - s) % 4]
    k2 = min(1, max(0, (ts - (1.0 + (a + b - 1) * STEP_C)) / .3))
    if k2 > 0: text_c(d, x + 330, y + 98, f"→ {who}", font(60), (255, 200, 170, int(255 * k2)))

STEP_C = .34
def count_ring(d, m, r, t_since):
    """振った人を1として、反時計回りに 1・2・3… と席の上に札を出す。最後の席はオレンジで大きく"""
    s, t0, a, b, hs = r; N = a + b
    rel = {0: "振った人", 1: "下家", 2: "対面", 3: "上家"}
    for j in range(4):      # 振った人から見た呼び名（うすく）
        sj = (s + j) % 4; p = P(m["seatf"][str(sj)])
        if p and p[1] > 760: pill(d, p[0], p[1] + 96, rel[j], (12, 20, 22), size=30, a=.85)
    shown = int(max(0, t_since - 1.0) / STEP_C) + 1 if t_since >= 1.0 else 0
    last = {}
    for n in range(1, min(N, shown) + 1): last[(s + n - 1) % 4] = n
    for sj, n in last.items():
        p = P(m["seatf"][str(sj)])
        if not p or p[1] < 760: continue
        fin = (n == N and shown >= N)
        rr = 62 if fin else 46
        cx, cy = p[0], p[1] - 30
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(231, 86, 32, 255) if fin else (23, 112, 131, 255), outline=(255, 255, 255, 255), width=6)
        text_c(d, cx, cy - 2, str(n), font(70 if fin else 52), WHITE)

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
    # サイコロ: 着いたら目のカード → 席の上で数える
    for r in M["rolls"]:
        ts = t - r[1]
        if 1.2 <= ts < 1.2 + 1.0 + (r[2] + r[3]) * STEP_C + 1.8:
            dice_card(d, r, ts - 1.2); count_ring(d, m, r, ts - 1.2)
    # 席の札（仮東・仮親・起家・親）
    for s, lab, a, b in ROLE:
        if a <= t < b and not any(1.2 <= t - r[1] < 1.2 + 1.0 + (r[2] + r[3]) * STEP_C + 1.8 for r in M["rolls"]):
            p = P(m["seatf"][str(s)])
            if p and p[1] > 700: pill(d, p[0], p[1] - 20, lab, ORANGE, size=40)      # 見出しのカードにかかる所には出さない
    # 取った風（表にした牌の上）
    if 33.0 <= t < 42.6:
        wd = WIND if t < M["tswap"] else WIND2
        for s, t_ in ((1, 32.8), (2, 34.1), (3, 35.4), (0, 36.7)):
            p = P(m["strip"][str(s)])
            if p and t >= t_ + .4: pill(d, p[0], p[1] - 34, wd[s], GREEN, size=36)
    # 山の枚数
    if 69.2 <= t < 77.8:
        a, b = (P(x) for x in m["walls"]["0"])
        if a and b: pill(d, (a[0] + b[0]) / 2, min(a[1], b[1]) - 30, "17枚" if t < 74.4 else "17枚×2段＝34枚", GREEN, size=40)
    if 79.2 <= t < 81.6:
        d.rounded_rectangle((170, 640, W - 170, 760), radius=60, fill=(255, 255, 255, 245), outline=(231, 86, 32, 255), width=6)
        text_c(d, W / 2, 698, "34枚×4人＝136枚", font(60), INK)
    # 開門: 右から数える → 王牌・ドラ表示牌
    if 87.8 <= t < 93.4:
        nn = min(7, int((t - 87.8) / .3) + 1)
        for j in range(nn):
            p = P(m["wall0"][16 - j])
            if p:
                d.ellipse((p[0] - 30, p[1] - 96, p[0] + 30, p[1] - 36), fill=(231, 86, 32, 255), outline=(255, 255, 255, 255), width=5)
                text_c(d, p[0], p[1] - 68, str(j + 1), font(38), WHITE)
    if M["split"] + .8 <= t < 93.4:
        a, b = P(m["wall0"][10]), P(m["wall0"][16])
        if a and b: pill(d, (a[0] + b[0]) / 2, min(a[1], b[1]) - 112, "王牌（14枚）", GREEN, size=36)
    if M["dora_t"] + .7 <= t < 93.4:
        p = P(m["dora"])
        if p: pill(d, p[0], p[1] + 110, "ドラ表示牌", ORANGE, size=36)
    # 配牌の回数
    if 93.4 <= t < M["chon"]:
        nround = min(3, int((t - 93.4) / 3.0) + 1)
        d.rounded_rectangle((200, 640, W - 200, 760), radius=60, fill=(255, 255, 255, 245), outline=(231, 86, 32, 255), width=6)
        text_c(d, W / 2, 698, f"4枚ずつ × 3回（{nround}回目）", font(52), INK)
    if M["chon"] <= t < 106.0:
        d.rounded_rectangle((200, 640, W - 200, 760), radius=60, fill=(255, 255, 255, 245), outline=(231, 86, 32, 255), width=6)
        text_c(d, W / 2, 698, "親は2枚・子は1枚", font(56), INK)
    if 106.0 <= t < 108.6:
        for s in range(4):
            p = P(m["hand"][str(s)])
            if p: pill(d, p[0], p[1] - 10, "14枚" if s == M["oya"] else "13枚", ORANGE if s == M["oya"] else GREEN, size=36)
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

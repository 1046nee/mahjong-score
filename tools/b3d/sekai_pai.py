# -*- coding: utf-8 -*-
"""「世界の麻雀を、1周」の、日本に無い牌の表の絵と、アメリカのカード（描く前に1回だけ動かす）
  CZ_FUDE=<筆の字> CZ_FONT=<ゴシック> python3.13 tools/b3d/sekai_pai.py <出力先＝SEKAI_TEX>
**本物の見た目に合わせた**（2027-01-02 ユーザーの指定）。元にした写真: sloperama の FAQ 7-EJ（特別なジョーカー）・McGill Mahjong のベトナムのページ。絵は写さず、決まり（字・色・番号の付け方）だけを合わせて、自分で描く
  - ベトナムのジョーカー8枚: 青＝總（何にでも）・筒・索・萬／赤＝合（数牌）・喜（風牌）・元（三元牌）・花（花牌）。1文字を彫って、色を入れる
  - ベトナムの花牌16枚: 春夏秋冬・梅蘭菊竹（絵＋字＋番号）と、一〜四の皇（青い数字・赤い字）・一〜四の后（赤い数字・緑の字）
  - アメリカのジョーカー: 「JOKER」の字と、道化師の絵
  - アメリカのカード: 三つ折り。数字のならびで、アガれる形を書く（ならびは、この動画のための例。本物の中身は写さない）"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); K = 2; W, H = 600 * K, 800 * K; AO, AKA, MI, KI, CHA, MU = (28, 62, 168), (206, 34, 40), (20, 122, 66), (232, 168, 30), (112, 66, 34), (126, 70, 170)
FU = lambda z: ImageFont.truetype(os.environ["CZ_FUDE"], int(z * K)); GO = lambda z: ImageFont.truetype(os.environ["CZ_FONT"], int(z * K))
def new(): im = Image.new("RGBA", (W, H), (255, 255, 255, 0)); return im, ImageDraw.Draw(im)
def sv(im, n): im.resize((im.width // K, im.height // K), Image.LANCZOS).save(os.path.join(OUT, n + ".png"))
def ji(d, tx, x, y, z, c, f=FU, fu=0): d.text((x * K, y * K), tx, font=f(z), fill=c, anchor="mm", stroke_width=int(fu * K), stroke_fill=c)
def el(d, x, y, a, b, c, rot=0, ol=None, w=3, im=None):
    P = [(x * K + (a * math.cos(t) * math.cos(rot) - b * math.sin(t) * math.sin(rot)) * K, y * K + (a * math.cos(t) * math.sin(rot) + b * math.sin(t) * math.cos(rot)) * K) for t in [i * math.tau / 40 for i in range(40)]]; d.polygon(P, fill=c); ol and d.line(P + [P[0], P[1]], fill=ol, width=w * K, joint="curve")
def sen(d, P, c, w):
    """なめらかな線（点を通る曲線。太さは w から、その半分へ）"""
    Q = []; n = len(P)
    for i in range(n - 1):
        a, b, e, f = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for q in range(70): t = q / 70; Q.append(tuple(.5 * (2 * b[k] + (e[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * e[k] - f[k]) * t * t + (-a[k] + 3 * b[k] - 3 * e[k] + f[k]) * t ** 3) for k in (0, 1)))
    Q.append(P[-1]); w = w if isinstance(w, tuple) else (w, w * .5)
    for i, (x, y) in enumerate(Q): r = (w[0] + (w[1] - w[0]) * i / len(Q)) / 2; d.ellipse(((x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K), fill=c)
def happa(d, x, y, l, h, rot, c, ol=None):
    P = [(x + math.cos(rot) * l * t - math.sin(rot) * h * s * math.sin(math.pi * t ** .8), y + math.sin(rot) * l * t + math.cos(rot) * h * s * math.sin(math.pi * t ** .8)) for s, R in ((1, range(0, 21)), (-1, range(20, -1, -1))) for t in [q / 20 for q in R]]; d.polygon([(a * K, b * K) for a, b in P], fill=c); ol and sen(d, [(x, y), (x + math.cos(rot) * l * .9, y + math.sin(rot) * l * .9)], ol, 4)
def ume(d, x, y, r, c=AKA, n=5, mu=KI):
    for i in range(n): a = -math.pi / 2 + i * math.tau / n; el(d, x + math.cos(a) * r * .62, y + math.sin(a) * r * .62, r * .44, r * .40, c, a, (255, 255, 255, 0), 1)
    for i in range(n * 2): a = i * math.pi / n; sen(d, [(x, y), (x + math.cos(a) * r * .42, y + math.sin(a) * r * .42)], mu, 4)
    el(d, x, y, r * .15, r * .15, mu)
# ---- ベトナム: ジョーカー ----
def joka():
    for i, (c, col) in enumerate((("總", AO), ("筒", AO), ("索", AO), ("萬", AO), ("合", AKA), ("喜", AKA), ("元", AKA), ("花", AKA))): im, d = new(); ji(d, c, 300, 392, 430, col, fu=7); sv(im, f"pai_vj{i}")
# ---- ベトナム: 花牌 ----
def hana():
    L = "春夏秋冬梅蘭菊竹"
    for i, c in enumerate(L):
        im, d = new(); iro = AKA if i < 4 else AO; ji(d, str(i % 4 + 1), 112, 118, 130, iro, GO); ji(d, c, 478, 130, 150, iro, fu=3)
        if c == "春":      # 桃の枝と、若い葉
            sen(d, [(120, 700), (220, 560), (300, 470), (420, 330)], CHA, (26, 9)); sen(d, [(250, 530), (380, 540), (480, 480)], CHA, (14, 6)); [happa(d, x, y, 92, 20, a, MI) for x, y, a in ((180, 620, -2.6), (330, 440, -.2), (420, 535, .7), (245, 530, 1.2))]; [ume(d, x, y, r, (226, 70, 116)) for x, y, r in ((420, 318, 66), (262, 452, 74), (482, 470, 58), (158, 640, 56))]
        if c == "夏":      # 蓮
            sen(d, [(300, 720), (292, 600), (310, 480)], MI, 16); sen(d, [(330, 720), (420, 650), (455, 600)], MI, 10); el(d, 440, 606, 118, 42, MI, -.12); el(d, 150, 668, 104, 36, MI, .08); [happa(d, 310, 500, l, h, a, q) for l, h, a, q in ((190, 44, -2.75, (232, 96, 134)), (190, 44, -.39, (232, 96, 134)), (210, 48, -2.25, (214, 44, 92)), (210, 48, -.89, (214, 44, 92)), (226, 54, -1.57, AKA))]
        if c == "秋":      # もみじ
            sen(d, [(110, 330), (260, 400), (420, 420), (500, 520)], CHA, (16, 6))
            for x, y, r, a0, q in ((220, 480, 120, .2, AKA), (410, 560, 138, -.3, (226, 104, 24)), (200, 672, 84, .5, KI)):
                for j in range(5): a = math.pi / 2 + a0 + (j - 2) * .78; happa(d, x, y - r * .2, r * (1 - .09 * abs(j - 2)), r * .15, a, q)
                sen(d, [(x, y - r * .2), (x - math.cos(math.pi / 2 + a0) * r * .5, y - r * .2 - r * .5)], CHA, 7)
        if c == "冬":      # 雪の松
            sen(d, [(90, 640), (240, 590), (360, 500), (500, 470)], CHA, (28, 12)); sen(d, [(250, 580), (300, 680), (400, 710)], CHA, (14, 7))
            for x, y in ((180, 530), (330, 430), (470, 410), (400, 650), (250, 660)):
                for j in range(15): a = -math.pi + j * math.pi / 14; sen(d, [(x, y + 30), (x + math.cos(a) * 82, y + 30 + math.sin(a) * 82)], MI, (7, 3))
            [(sen(d, [(x - 17 * math.cos(a), y - 17 * math.sin(a)), (x + 17 * math.cos(a), y + 17 * math.sin(a))], AO, (5, 5))) for x, y in ((110, 330), (250, 300), (520, 300), (350, 290), (520, 600), (130, 740)) for a in (0, 1.05, 2.1)]
        if c == "梅":
            sen(d, [(140, 720), (170, 600), (290, 510), (300, 400), (410, 300)], CHA, (34, 9)); sen(d, [(285, 515), (400, 510), (500, 430)], CHA, (16, 6)); sen(d, [(165, 610), (110, 520), (120, 420)], CHA, (14, 6)); [ume(d, x, y, r) for x, y, r in ((300, 392, 70), (412, 296, 56), (492, 424, 62), (398, 540, 66), (118, 410, 58), (200, 610, 60))]; [el(d, x, y, 15, 17, AKA) for x, y in ((350, 480, ), (160, 505), (455, 250))]
        if c == "蘭":
            for P in (((300, 720), (240, 540), (120, 420), (60, 430)), ((300, 720), (280, 500), (210, 310), (150, 270)), ((305, 720), (330, 500), (420, 360), (530, 340)), ((308, 720), (370, 590), (480, 520), (550, 560)), ((295, 720), (210, 640), (120, 620), (70, 670))): sen(d, P, MI, (22, 5))
            sen(d, [(300, 710), (310, 560), (300, 420)], (70, 140, 70), 8); [[happa(d, x, y, r, r * .20, a, MU) for a in (-1.57, -2.5, -.64, 2.6, .54)] + [el(d, x, y + 5, r * .17, r * .2, AKA)] for x, y, r in ((300, 410, 92), (392, 520, 76), (226, 540, 70))]
        if c == "菊":
            sen(d, [(310, 740), (290, 640), (310, 540)], MI, 16); [happa(d, x, y, 130, 36, a, MI) for x, y, a in ((300, 680, .25), (296, 650, 2.8), (300, 720, 2.5))]
            for R, n, q in ((178, 20, (226, 120, 20)), (132, 16, KI), (84, 12, (250, 206, 70))): [happa(d, 310, 440, R, R * .11, j * math.tau / n + R, q) for j in range(n)]
            el(d, 310, 440, 24, 24, CHA)
        if c == "竹":
            for x, w, y0 in ((210, 44, 300), (370, 36, 260)):
                for j in range(4): y = 740 - j * (740 - y0) / 4; h = (740 - y0) / 4 - 9; d.rounded_rectangle(((x - w / 2) * K, (y - h) * K, (x + w / 2) * K, y * K), 12 * K, fill=MI); d.line(((x - w / 4) * K, (y - h + 16) * K, (x - w / 4) * K, (y - 16) * K), fill=(150, 205, 150), width=5 * K)
            [happa(d, x, y, l, 20, a, (16, 98, 56)) for x, y, l, a in ((232, 410, 130, .5), (232, 410, 120, .05), (188, 520, 125, 2.5), (188, 520, 115, 3.0), (388, 380, 130, .6), (388, 380, 120, .1), (352, 380, 110, 2.6), (388, 600, 140, .5), (388, 600, 120, -.1))]
        sv(im, f"pai_vf{i}")
    for i, n in enumerate("一二三四"):
        im, d = new(); ji(d, n, 300, 205, 250, AO, fu=5); ji(d, "皇", 300, 525, 350, AKA, fu=6); sv(im, f"pai_vf{8 + i}")
        im, d = new(); ji(d, n, 300, 205, 250, AKA, fu=5); ji(d, "后", 300, 525, 350, MI, fu=6); sv(im, f"pai_vf{12 + i}")
# ---- アメリカ: ジョーカー ----
def doke():
    for v, (c1, c2) in enumerate(((AKA, AO), (AO, AKA))):
        im, d = new(); ji(d, "JOKER", 300, 112, 142, c1, GO, 2); ji(d, "JOKER", 300, 700, 142, c1, GO, 2); x, y = 300, 430
        for s, a, q in ((-1, 2.72, c1), (1, .42, c2), (0, -1.57, MI)): pass
        d.polygon([(p[0] * K, p[1] * K) for p in ((188, 402), (120, 300), (78, 404), (64, 360), (100, 226), (230, 250), (300, 352))], fill=c1); d.polygon([(p[0] * K, p[1] * K) for p in ((412, 402), (480, 300), (522, 404), (536, 360), (500, 226), (370, 250), (300, 352))], fill=c2); d.polygon([(p[0] * K, p[1] * K) for p in ((216, 380), (250, 250), (300, 196), (350, 250), (384, 380))], fill=MI)
        [el(d, *p, 22, 22, KI, 0, CHA, 4) for p in ((76, 416), (524, 416), (300, 190))]; el(d, x, y + 34, 100, 112, (255, 240, 222), 0, CHA, 6); d.rounded_rectangle((196 * K, 372 * K, 404 * K, 404 * K), 14 * K, fill=KI, outline=CHA, width=4 * K)
        for s in (-1, 1): el(d, x + s * 40, y + 12, 13, 18, CHA); el(d, x + s * 62, y + 62, 19, 14, (240, 130, 130))
        el(d, x, y + 44, 17, 17, AKA); d.arc(((x - 54) * K, (y + 22) * K, (x + 54) * K, (y + 108) * K), 20, 160, fill=CHA, width=9 * K)
        for j in range(7): a = math.pi * (j + .5) / 7; happa(d, x, y + 126, 128, 26, a, (c1, c2)[j % 2])
        [el(d, x + math.cos(math.pi * (j + .5) / 7) * 128, y + 126 + math.sin(math.pi * (j + .5) / 7) * 76 + 18, 10, 10, KI) for j in range(7)] if False else None; sv(im, f"pai_uj{v}")
# ---- アメリカ: 三つ折りのカード ----
REI = (("22", MI), ("44", MI), ("666", MI), ("888", AKA), ("8888", AO))      # 光らせる1行（14枚）
def card():
    """1面 600×1000。数字のならび＝アガれる形（1行が14枚）。色＝ちがう種類の牌"""
    for yr, c0, sd in ((2026, (176, 42, 62), 5), (2027, (26, 92, 130), 11)):
        rd = random.Random(sd)
        for pg in range(3):
            w, h = 600, 1000; im = Image.new("RGB", (w * K, h * K), (253, 250, 242)); d = ImageDraw.Draw(im); d.rectangle((0, 0, w * K, 92 * K), fill=c0); d.text((w / 2 * K, 46 * K), (f"{yr}", f"MAH JONGG {yr}", f"{yr}")[pg], font=GO((58, 52, 58)[pg]), fill=(255, 255, 255), anchor="mm"); y = 132; gr = ((("EVEN", 7), ("ANY LIKE", 5)), (("2 4 6 8", 6), ("RUN", 6)), (("WINDS", 6), ("3 6 9", 6)))[pg]
            for na, n in gr:
                d.text((w / 2 * K, (y + 8) * K), na, font=GO(36), fill=c0, anchor="mm"); y += 62
                for r in range(n):
                    if pg == 1 and na == "2 4 6 8" and r == 2 and yr == 2026: L = REI
                    else:
                        while 1:
                            G = [rd.choice((2, 2, 3, 3, 3, 4, 4)) for _ in range(rd.choice((4, 5)))]
                            if sum(G) == 14: break
                        D_ = [str(x) for x in ((2, 4, 6, 8) if na in ("EVEN", "2 4 6 8") else (3, 6, 9) if na == "3 6 9" else "NEWS" if na == "WINDS" else range(1, 10))]; s0 = rd.randrange(1, 5); V = [D_[(s0 + j) % len(D_)] for j in range(len(G))]; C_ = rd.sample((MI, AKA, AO), 3); L = [(v * g, C_[min(2, j * 3 // len(G))]) for j, (v, g) in enumerate(zip(V, G))]
                    f = GO(38); x = (w - sum(f.getlength(t) / K for t, _ in L) - 20 * (len(L) - 1)) / 2
                    for t, c in L: d.text((x * K, y * K), t, font=f, fill=c, anchor="lm"); x += f.getlength(t) / K + 20
                    if L is REI: print("REI y", y / h)
                    y += 52
                y += 22
            d.rectangle((0, 0, w * K - 1, h * K - 1), outline=c0, width=8 * K); sv(im, f"card{yr % 100}_{pg}")
        im = Image.new("RGB", (600 * K, 1000 * K), c0); d = ImageDraw.Draw(im); d.rounded_rectangle((40 * K, 40 * K, 560 * K, 960 * K), 24 * K, outline=(255, 232, 170), width=8 * K); [d.text((300 * K, yy * K), t, font=GO(z), fill=(255, 240, 200), anchor="mm") for t, yy, z in (("MAH", 330, 130), ("JONGG", 470, 130), (str(yr), 660, 170))]; sv(im, f"card{yr % 100}_h")
def tanzaku():
    """カードの1行を、大きく抜き出した紙（手牌と同じ14枚）"""
    im = Image.new("RGB", (1200 * K, 190 * K), (255, 252, 240)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1200 * K - 1, 190 * K - 1), outline=KI, width=12 * K); f = GO(118); g = 46; x = (1200 - sum(f.getlength(t) / K for t, _ in REI) - g * (len(REI) - 1)) / 2
    for t, c in REI: d.text((x * K, 92 * K), t, font=f, fill=c, anchor="lm"); x += f.getlength(t) / K + g
    sv(im, "card_rei")
joka(); hana(); doke(); card(); tanzaku()

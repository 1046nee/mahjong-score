# -*- coding: utf-8 -*-
"""「世界の麻雀を、1周」（sekai3d.py）の、絵のもと。描く前に1回だけ動かす
  NOTO_JP_STATIC=<Noto Sans JP の置き場> python3.13 tools/b3d/sekai_tex.py <元のフォルダ> <出力先>（出力先は、sekai3d.py の SEKAI_TEX）
<元のフォルダ> に、npm の2つを広げておく（`npm pack world-atlas@2.0.2`・`npm pack svg-country-flags@1.2.10`）
  - 地球: Natural Earth 1:50m の陸の形（world-atlas・パブリックドメイン）。**国境は描かない**（陸と海だけ）
  - 旗: svg-country-flags（パブリックドメイン・本物の比率の絵）。香港は地域の旗（区旗）・台湾は台湾で使われている旗。数えるときは「7か所」（「7か国」と言わない）
作る物: earth.jpg・earth_h.png（高さ）・hata_*.png・hanagara.png（台湾の花柄の布）・aizome.png（四川の藍染め）・yaku81.png（中国の公式ルールの81の役の名前）・card26.png / card27.png（アガれる形のカード。中身は、この動画のための例）・tablecloth など"""
import glob, json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
SRC, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__)); FP = glob.glob(os.path.join(os.environ["NOTO_JP_STATIC"], "**", "NotoSansJP_700Bold.ttf"), recursive=True)[0]; F = lambda z: ImageFont.truetype(FP, z)
def sv(im, n): im.save(os.path.join(OUT, n)); print(n, im.size)
def chikyu(W=8192, H=4096):
    T = json.load(open(glob.glob(os.path.join(SRC, "world-atlas*", "package", "land-50m.json"))[0])); (sx, sy), (tx, ty) = T["transform"]["scale"], T["transform"]["translate"]; A = []
    for a in T["arcs"]:
        x = y = 0; L = []
        for p in a: x += p[0]; y += p[1]; L.append((x * sx + tx, y * sy + ty))
        A.append(L)
    def ring(r):
        o = []
        for i in r: L = A[i] if i >= 0 else A[~i][::-1]; o += L[1:] if o else L
        return [((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in o]
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); G = T["objects"]["land"]["geometries"]
    for g in G:
        for P in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]):
            d.polygon(ring(P[0]), fill=255); [d.polygon(ring(h), fill=0) for h in P[1:]]
    land = np.asarray(m.filter(ImageFilter.GaussianBlur(1.0)), np.float32) / 255; w, h = W // 4, H // 4; lo = (np.arange(w) + .5) / w * 360 - 180; la = 90 - (np.arange(h) + .5) / h * 180; X, Y = np.meshgrid(lo, la); rs = np.random.RandomState(4)
    def noise(n): return np.asarray(Image.fromarray((rs.rand(n // 2, n) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), np.float32) / 255 - .5
    nz = .55 * noise(64) + .3 * noise(200) + .15 * noise(600)
    def dae(L): return np.clip(np.max([1.25 - np.hypot((X - a) / c, (Y - b) / e) for a, b, c, e in L], 0) * 2.2 + nz * 1.1, 0, 1)
    C = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32); mix = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]; sm = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    col = np.ones((h, w, 3), np.float32) * C("#7CBF55"); col = mix(col, C("#3F9A4A"), sm(18 - np.abs(Y) + nz * 14, 0, 9)); col = mix(col, C("#4E8F5A"), sm(Y + nz * 10, 50, 58)); col = mix(col, C("#A9CF6A"), np.clip(nz * 1.6, 0, .55))
    sabaku = dae([(8, 23, 27, 8), (25, 24, 12, 8), (46, 24, 10, 9), (57, 32, 8, 5), (84, 40, 9, 3.5), (104, 42, 9, 3.2), (71, 27, 4, 3), (131, -25, 13, 7), (-111, 35, 6, 5), (-104, 27, 4, 4), (19, -23, 5, 5), (-68, -45, 3, 7), (-69, -24, 1.6, 6), (64, 44, 10, 3.5)]); col = mix(col, C("#E8C77E"), sabaku)
    yama = dae([(87, 32, 12, 4), (76, 36, 5, 3), (98, 30, 4, 4), (-112, 44, 5, 8), (-122, 56, 4, 6), (-70, -20, 2, 12), (-75, 0, 2, 7), (10, 46.5, 4, 1.2), (43, 42.5, 4, 1), (138, 36.3, 1.0, 1.4), (38, 8, 4, 4)]); col = mix(col, C("#B99A6A"), yama * .8); col = mix(col, C("#FFFFFF"), sm(yama + nz * .5, .9, 1.1) * .8)
    koori = np.maximum(np.maximum(sm(Y + nz * 8, 71, 75), sm(-Y, 62, 64)), np.clip(1.3 - np.hypot((X + 41) / 15, (Y - 72) / 12) + nz, 0, 1)); col = mix(col, C("#F4FAFF"), np.clip(koori * 1.5, 0, 1))
    near = np.asarray(m.resize((w, h)).filter(ImageFilter.GaussianBlur(9)), np.float32) / 255; sea = mix(np.ones((h, w, 3), np.float32) * C("#1F62B0"), C("#57BFE6"), np.clip(near * 2.0, 0, 1)); sea += nz[..., None] * 16
    up = lambda a: np.asarray(Image.fromarray(np.clip(a, 0, 255).astype("uint8")).resize((W, H), Image.BICUBIC), np.float32)
    o = up(sea) * (1 - land[..., None]) + up(col) * land[..., None]; kishi = np.asarray(m.filter(ImageFilter.GaussianBlur(3.2)), np.float32) / 255; k = np.clip(1 - np.abs(kishi - .42) / .22, 0, 1)[..., None] * .75; o = o * (1 - k) + C("#FBF0CC") * k
    sv(Image.fromarray(o.astype("uint8")), "earth.png"); hh = np.asarray(m.resize((w, h)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255; hh = np.clip(hh * .45 + hh * (yama * .55 + np.clip(nz, 0, .5) * .16), 0, 1); sv(Image.fromarray((hh * 255).astype("uint8")), "earth_h.png")
WRC37 = "ar au at be br ca cl cn tw cz dk fi fr de hk hu id ie it jp nl no pl pt ro sg sk si kr es se ch ua gb us uy vn".split()      # 世界麻雀TOKYO2025 の、37の国と地域（大会の公式サイト wrc2025tokyo.com の選手の一覧・2025-06-11）
def hata37():
    """37の国旗（小さめ。たて横の比はそのまま、地を白にして同じ大きさの枠に入れる）"""
    for c in WRC37: q = Image.open(glob.glob(os.path.join(SRC, "svg-country-flags*", "package", "png1000px", c + ".png"))[0]).convert("RGBA"); q.thumbnail((300, 200), Image.LANCZOS); b = Image.new("RGBA", (300, 200), (255, 255, 255, 255)); b.alpha_composite(q, ((300 - q.width) // 2, (200 - q.height) // 2)); sv(b.convert("RGB"), f"wrc_{c}.png")
def hata():
    for c, n in (("jp", "jp"), ("hk", "hk"), ("tw", "tw"), ("cn", "cn"), ("vn", "vn"), ("us", "us"), ("fr", "fr"), ("at", "at")): sv(Image.open(glob.glob(os.path.join(SRC, "svg-country-flags*", "package", "png1000px", c + ".png"))[0]).convert("RGBA").convert("RGB"), f"hata_{n}.png")
def botan(d, x, y, r, c, c2, rot, s=1):
    """牡丹のような、重なった花びら"""
    for R, n, q in ((r, 8, c), (r * .72, 7, c2), (r * .46, 6, c)):
        for i in range(n): a = rot + i * math.tau / n + R; px, py, e = x + math.cos(a) * R * .62, y + math.sin(a) * R * .62, R * .46; d.ellipse((px - e, py - e, px + e, py + e), fill=q, outline=tuple(int(v * .82) for v in c), width=2)
    d.ellipse((x - r * .16, y - r * .16, x + r * .16, y + r * .16), fill=(250, 214, 92))
def nuno():
    n = 768; rd = random.Random(3)      # 台湾の花柄: 赤い地に、大きな桃色の牡丹と緑の葉（つながる柄）
    im = Image.new("RGB", (n, n), (200, 30, 48)); d = ImageDraw.Draw(im)
    for x, y, r in ((190, 200, 130), (560, 560, 140), (580, 170, 92), (180, 580, 96)):
        for k in range(6): a = k * math.tau / 6 + .4; px, py = x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05; q = Image.new("RGBA", (n, n), (0, 0, 0, 0)); ImageDraw.Draw(q).ellipse((n / 2 - 52, n / 2 - 22, n / 2 + 52, n / 2 + 22), fill=(40, 130, 86, 255), outline=(22, 90, 60, 255), width=3); q = q.rotate(-math.degrees(a)); im.paste(q, (int(px - n / 2), int(py - n / 2)), q)
    d = ImageDraw.Draw(im); [botan(d, x, y, r, (244, 126, 160), (255, 196, 210), r) for x, y, r in ((190, 200, 130), (560, 560, 140), (580, 170, 92), (180, 580, 96))]; sv(im, "hanagara.png")
    im = Image.new("RGB", (n, n), (34, 66, 128)); d = ImageDraw.Draw(im)      # 四川: 藍染めの、白い輪と花
    for x in range(0, n + 1, 192):
        for y in range(0, n + 1, 192):
            [d.ellipse((x - r, y - r, x + r, y + r), outline=(232, 238, 246), width=8) for r in (70, 48)]; [d.ellipse((x + math.cos(a) * 24 - 11, y + math.sin(a) * 24 - 11, x + math.cos(a) * 24 + 11, y + math.sin(a) * 24 + 11), fill=(232, 238, 246)) for a in [k * math.tau / 6 for k in range(6)]]; d.ellipse((x + 96 - 9, y + 96 - 9, x + 105, y + 105), fill=(232, 238, 246))
    sv(im, "aizome.png")
    im = Image.new("RGB", (n, n), (18, 98, 104)); d = ImageDraw.Draw(im); L = [(rd.uniform(0, n), rd.uniform(0, n), rd.uniform(36, 66)) for _ in range(40)]; P = []      # 香港: 青緑の地に、金と白の小花
    for x, y, r in L:
        if all(math.hypot(x - a, y - b) > r + c + 14 for a, b, c in P) and r < x < n - r and r < y < n - r: P.append((x, y, r)); botan(d, x, y, r, (240, 196, 92), (255, 240, 206), r)
    sv(im, "kohana.png")
YAKU = ("大四喜 大三元 緑一色 九蓮宝灯 四槓 連七対 十三么 清么九 小四喜 小三元 字一色 四暗刻 一色双竜会 一色四同順 一色四節高 一色四歩高 三槓 混么九 七対 七星不靠 全双刻 清一色 一色三同順 一色三節高 全大 全中 全小 清竜 三色双竜会 一色三歩高 全帯五 三同刻 三暗刻 全不靠 組合竜 大于五 小于五 三風刻 花竜 推不倒 三色三同順 三色三節高 無番和 妙手回春 海底撈月 槓上開花 搶槓和 碰碰和 混一色 三色三歩高 五門斉 全求人 双暗槓 双箭刻 全帯么 不求人 双明槓 和絶張 箭刻 圏風刻 門風刻 門前清 平和 四帰一 双同刻 双暗刻 暗槓 断么 一般高 喜相逢 連六 老少副 么九刻 明槓 欠一門 無字 辺張 嵌張 単吊将 自摸 花牌").split()
def yaku():
    """中国の公式ルールの、81の役の名前（88点 → 1点の順。9列×9段）。字は、日本で読める形にそろえた"""
    assert len(YAKU) == 81 and len(set(YAKU)) == 81, len(YAKU); n = 200; h = 150; im = Image.new("RGB", (9 * n, 9 * h), (122, 22, 26)); d = ImageDraw.Draw(im)
    for i, y in enumerate(YAKU): r, c = divmod(i, 9); d.rounded_rectangle((c * n + 7, r * h + 7, c * n + n - 7, r * h + h - 7), 16, fill=(255, 246, 224), outline=(226, 176, 74), width=5); z = 62 if len(y) <= 3 else 46 if len(y) == 4 else 37; d.text((c * n + n / 2, r * h + h / 2), y, font=F(z), fill=(122, 22, 26), anchor="mm")
    sv(im, "yaku81.png"); im = Image.new("RGB", (9 * n, 9 * h), (96, 18, 22)); d = ImageDraw.Draw(im); [d.rounded_rectangle((c * n + 7, r * h + 7, c * n + n - 7, r * h + h - 7), 16, fill=(116, 30, 32)) for r in range(9) for c in range(9)]; sv(im, "yaku0.png")
def card():
    """アガれる形のカード（中身は、この動画のための例。実在のカードの写しではない）"""
    T = lambda c, h: (lambda p: p.resize((int(h * p.width / p.height), h), Image.LANCZOS))(Image.open(os.path.join(HERE, "..", "..", "assets", "tiles3d", c + ".webp")).convert("RGBA"))
    L = {26: ("s2 s2 s2 s4 s4 s4 s4 s6 s6 s6 s8 s8 s8 s8", "z1 z1 z1 z1 p1 p1 p2 p2 p2 p3 p3 p3 z3 z3", "m3 m3 m3 m6 m6 m6 m9 m9 m9 m9 z7 z7 z7 z7", "p5 p5 p5 p5 s5 s5 s5 s5 m5 m5 m5 m5 z5 z5"), 27: ("z2 z2 z2 m1 m1 m1 m1 m2 m2 m2 m2 z4 z4 z4", "p7 p7 p8 p8 p8 p8 p9 p9 p9 p9 z6 z6 z6 z6", "s1 s1 s1 s3 s3 s3 s3 s5 s5 s5 s5 s7 s7 s7", "m8 m8 p8 p8 p8 p8 s8 s8 s8 s8 z5 z5 z5 z5")}
    for y, R in L.items():
        im = Image.new("RGB", (1200, 760), (255, 252, 240)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1200, 190), fill=((196, 60, 66), (34, 92, 160))[y - 26]); d.text((600, 92), f"20{y}", font=F(170), fill=(255, 255, 255), anchor="mm")
        for r, q in enumerate(R):
            x0 = 34; d.rounded_rectangle((18, 206 + r * 136, 1182, 206 + r * 136 + 122), 14, fill=((250, 232, 226), (226, 238, 250))[y - 26])
            for c in q.split(): p = T(c, 104); im.paste(p, (int(x0), 215 + r * 136), p); x0 += 81
        sv(im, f"card{y}.png")
chikyu(); hata(); nuno(); yaku(); card()
def kanban():
    """看板（実在の店の名前は使わない。食べ物や店の種類の字だけ）"""
    MP = glob.glob(os.path.join(os.environ["NOTO_JP_STATIC"], "..", "..", "**", "MPLUSRounded1c_700Bold.ttf"), recursive=True)[0]
    def neon(n, tx, c, tate=False, bg=(20, 14, 34), waku=True, fp=FP, z=150):
        f = ImageFont.truetype(fp, z); p = 26; w, h = (z + 2 * p + 12, int(z * 1.08 * len(tx)) + 2 * p) if tate else (int(f.getlength(tx)) + 2 * p + 20, int(z * 1.15) + 2 * p); m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
        if tate: [d.text((w / 2, p + z * 1.08 * (i + .5)), q, font=f, fill=255, anchor="mm") for i, q in enumerate(tx)]
        else: d.text((w / 2, h / 2), tx, font=f, fill=255, anchor="mm")
        waku and d.rounded_rectangle((9, 9, w - 9, h - 9), 20, outline=255, width=7); g = np.asarray(m.filter(ImageFilter.GaussianBlur(11)), np.float32)[..., None] / 255; s = np.asarray(m, np.float32)[..., None] / 255; C = np.array(c, np.float32); o = np.array(bg, np.float32) * (1 - s) + g * C * .75 * (1 - s) + s * (C * .72 + 255 * .28); sv(Image.fromarray(np.clip(o, 0, 255).astype("uint8")), f"kan_{n}.png")
    neon("chasan", "茶餐廳", (255, 70, 120), True); neon("hyou", "冰室", (60, 210, 255), True); neon("kaisen", "海鮮酒家", (255, 196, 50), True); neon("mahjong", "麻雀", (80, 255, 150), True); neon("tensin", "點心", (255, 120, 60))
    def futu(n, tx, fg, bg, z=150, fp=FP, sub="", fuchi=None):
        f = ImageFont.truetype(fp, z); w = int(f.getlength(tx)) + 90; h = int(z * 1.3) + (70 if sub else 0) + 24; im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im); fuchi and d.rounded_rectangle((8, 8, w - 8, h - 8), 16, outline=fuchi, width=8); d.text((w / 2, z * .68 + 10), tx, font=f, fill=fg, anchor="mm"); sub and d.text((w / 2, h - 52), sub, font=ImageFont.truetype(fp, 48), fill=fg, anchor="mm"); sv(im, f"kan_{n}.png")
    futu("pearl", "珍珠奶茶", (255, 255, 255), (222, 58, 72), fuchi=(255, 220, 120)); futu("jipai", "雞排", (122, 20, 20), (255, 208, 60), fuchi=(122, 20, 20)); futu("shoron", "小籠包", (255, 255, 255), (230, 120, 30), fuchi=(255, 240, 200)); futu("kudamono", "水果", (255, 255, 255), (40, 130, 200), fuchi=(255, 255, 255)); neon("yoichi", "夜市", (255, 110, 60), bg=(60, 12, 24))
    futu("chakan", "茶館", (255, 214, 120), (70, 26, 16), fuchi=(200, 150, 60)); futu("cafe", "CÀ PHÊ", (255, 240, 200), (120, 40, 26), fp=MP, fuchi=(240, 200, 110)); futu("home", "HOME", (210, 70, 80), (255, 250, 236), fp=MP, sub="sweet home", fuchi=(63, 169, 155)); futu("taikai", "国際麻将大会", (255, 226, 140), (142, 26, 34)); neon("jansou", "麻雀", (255, 190, 80), bg=(14, 50, 60))
    im = Image.new("RGB", (1440, 790), (255, 253, 245)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1440, 130), fill=(23, 112, 131)); d.text((720, 64), "当店のルール", font=F(84), fill=(255, 255, 255), anchor="mm"); [(d.text((70, 200 + 118 * i), a, font=F(70), fill=(40, 60, 66), anchor="lm"), d.text((1370, 200 + 118 * i), b, font=F(70), fill=(192, 50, 50), anchor="rm"), d.line((60, 256 + 118 * i, 1380, 256 + 118 * i), fill=(210, 205, 190), width=4)) for i, (a, b) in enumerate((("持ち点", "25,000点"), ("赤牌", "3枚"), ("東南戦", "あり"), ("一発・裏ドラ", "あり"), ("飲み物", "おかわり自由")))]; sv(im, "kan_rule.png")
kanban()

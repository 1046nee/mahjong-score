# -*- coding: utf-8 -*-
"""空想「Mリーグ学園」の3Dの部屋と町に貼る絵（テクスチャ）を作る（2026-12-16 ユーザーの指摘: 絵があっさりしすぎ。本物の学校の細かさを）。
黒板の字・学級目標・時間割・習字・子どもの絵・掲示物・本の背・窓の外の景色・カーテン・床の板・建物の正面（窓の列）など。
実在の人名・学校名は書かない（町は架空の「みどり町」）。
実行: NOTO_JP_STATIC=<Noto Sans JP の ttf のフォルダ> GK_FONTS=<手書きの書体のフォルダ> python tools/b3d/gakuen_tex.py <出力フォルダ>
  GK_FONTS には ZenKurenaido-Regular.ttf（チョーク・ペンの字）・YujiBoku-Regular.ttf（習字）。無ければ Noto Sans JP で代わりに書く
"""
import glob, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
R = random.Random(423)
_fc = {}
def font(kind, size):
    k = (kind, size)
    if k in _fc: return _fc[k]
    hand = os.environ.get("GK_FONTS", "")
    name = {"chalk": "ZenKurenaido-Regular.ttf", "brush": "YujiBoku-Regular.ttf"}.get(kind)
    if name and os.path.exists(os.path.join(hand, name)): _fc[k] = ImageFont.truetype(os.path.join(hand, name), size); return _fc[k]
    w = {"bold": 900, "chalk": 500, "brush": 900}.get(kind, 500)
    fs = sorted(glob.glob(os.path.join(os.environ.get("NOTO_JP_STATIC", ""), "**", "NotoSansJP_*.ttf"), recursive=True),
                key=lambda f: abs(int(os.path.basename(f).split("_")[1][:3]) - w))
    _fc[k] = ImageFont.truetype(fs[0], size) if fs else ImageFont.load_default(); return _fc[k]
def save(im, name): im.convert("RGB").save(os.path.join(OUT, name + ".png"))
def noise(im, amt=10, blur=0):
    px = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y][:3]; n = R.randint(-amt, amt); px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def vtext(d, x, y, s, f, fill, gap=1.0):
    """縦書き（1字ずつ下へ）"""
    for ch in s:
        if ch == " ": y += f.size * .6; continue
        w = d.textlength(ch, font=f); d.text((x - w / 2, y), ch, font=f, fill=fill); y += f.size * gap

# ---------- 床・壁・布 ----------
def floor_wood():
    im = Image.new("RGB", (1024, 1024)); d = ImageDraw.Draw(im); ph = 128
    for r in range(8):
        x = -R.randint(0, 600)
        while x < 1024:
            L = R.randint(380, 700); c = R.choice([(205, 165, 112), (196, 155, 100), (214, 176, 124), (188, 148, 96)])
            d.rectangle((x, r * ph, x + L, r * ph + ph), fill=c)
            for g in range(14):      # 木目
                yy = r * ph + R.randint(6, ph - 6); d.line((x, yy, x + L, yy + R.randint(-5, 5)), fill=tuple(v - R.randint(8, 22) for v in c), width=R.randint(1, 2))
            d.line((x, r * ph, x, r * ph + ph), fill=(120, 88, 55), width=3); x += L
        d.line((0, r * ph, 1024, r * ph), fill=(120, 88, 55), width=3)
    save(noise(im, 6, .6), "floor_wood")
def floor_tile(name, c1, c2):
    im = Image.new("RGB", (512, 512), c1); d = ImageDraw.Draw(im)
    for i in range(4):
        for j in range(4):
            if (i + j) % 2: d.rectangle((i * 128, j * 128, i * 128 + 127, j * 128 + 127), fill=c2)
    for k in range(0, 512, 128): d.line((k, 0, k, 512), fill=(170, 170, 165), width=2); d.line((0, k, 512, k), fill=(170, 170, 165), width=2)
    save(noise(im, 5, .5), name)
def curtain(name, c):
    im = Image.new("RGB", (512, 512)); d = ImageDraw.Draw(im)
    for x in range(512):
        k = .82 + .18 * math.sin(x / 512 * math.pi * 10) ** 2; d.line((x, 0, x, 512), fill=tuple(int(v * k) for v in c))
    save(noise(im, 4, .8), name)
def cork():
    im = Image.new("RGB", (512, 512), (186, 140, 92)); save(noise(im, 26, .7), "cork")
def grass():
    im = Image.new("RGB", (512, 512), (110, 170, 90)); px = im.load()
    for _ in range(9000):
        x, y = R.randrange(512), R.randrange(512); c = R.choice([(90, 150, 70), (130, 190, 100), (80, 135, 60), (140, 185, 95)])
        for k in range(R.randint(2, 6)): px[x, (y - k) % 512] = c
    save(im.filter(ImageFilter.GaussianBlur(.5)), "grass")
def soil():
    im = Image.new("RGB", (512, 512), (204, 176, 132)); d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y = R.randrange(512), R.randrange(512); r = R.randint(1, 3); c = R.choice([(185, 155, 112), (220, 196, 156), (170, 140, 100)]); d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    save(noise(im, 8, .8), "soil")
def asphalt():
    im = Image.new("RGB", (512, 512), (98, 102, 104)); save(noise(im, 18, .6), "asphalt")

# ---------- 黒板・ホワイトボード・スクリーン ----------
def board(name, items, bg=(34, 78, 58), ink=(240, 240, 228), w=1440, h=440, white=False, date=True):
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    if not white:     # チョークのかすれ・消したあと
        for _ in range(40):
            x, y = R.randrange(w), R.randrange(h); d.ellipse((x - 60, y - 14, x + 60, y + 14), fill=tuple(min(255, v + R.randint(4, 12)) for v in bg))
        im = im.filter(ImageFilter.GaussianBlur(6)); d = ImageDraw.Draw(im)
    for it in items:
        k = it[0]
        if k == "t": _, x, y, s, sz, *c = it; d.text((x, y), s, font=font("chalk", sz), fill=c[0] if c else ink)
        elif k == "v": _, x, y, s, sz, *c = it; vtext(d, x, y, s, font("chalk", sz), c[0] if c else ink)
        elif k == "l": _, x0, y0, x1, y1, *c = it; d.line((x0, y0, x1, y1), fill=c[0] if c else ink, width=4)
        elif k == "o": _, x, y, r, *c = it; d.ellipse((x - r, y - r, x + r, y + r), outline=c[0] if c else ink, width=4)
        elif k == "r": _, x0, y0, x1, y1, *c = it; d.rectangle((x0, y0, x1, y1), outline=c[0] if c else ink, width=4)
    if date and not white:
        vtext(d, w - 60, 30, "4月23日", font("chalk", 44), ink); vtext(d, w - 120, 30, "火曜日", font("chalk", 44), ink)
        vtext(d, w - 190, 30, "日直", font("chalk", 40), (255, 230, 120)); vtext(d, w - 250, 30, "たなか", font("chalk", 40), ink)
    save(im, name)
Y_ = (255, 230, 120); P_ = (255, 170, 190); B_ = (150, 210, 255)
def boards():
    board("bb_e2", [("t", 60, 40, "こくご", 70, Y_), ("t", 60, 140, "おんどく をしよう", 80), ("t", 80, 260, "◎ 大きな こえで", 56), ("t", 80, 330, "◎ ゆっくり はっきり", 56), ("o", 900, 230, 80, P_), ("l", 900, 310, 900, 400, (150, 220, 140)), ("t", 1010, 200, "はる", 60, P_)])
    board("bb_j1", [("t", 80, 50, "1年A組", 64, Y_), ("t", 80, 150, "部活 見学 今週まで！", 64), ("t", 80, 250, "4/26 身体測定", 56, B_), ("o", 860, 220, 70, P_), ("t", 820, 190, "♪", 60, P_), ("t", 960, 300, "なかよく！", 50, Y_)])
    board("bb_j3", [("t", 60, 40, "数学", 60, Y_), ("t", 60, 130, "x² + 5x + 6 = (x + 2)(x + 3)", 64), ("t", 60, 230, "x² − 9 = (x + 3)(x − 3)", 64), ("t", 60, 330, "中間テストまで あと14日", 56, P_), ("r", 40, 320, 760, 400, P_)])
    board("bb_h1", [("t", 120, 60, "転入生 紹介", 90, Y_), ("t", 120, 200, "ようこそ 1年1組へ！", 80), ("o", 1000, 220, 90, P_), ("t", 960, 180, "☆", 80, P_)])
    board("bb_h2", [("t", 60, 40, "古典", 60, Y_), ("v", 900, 40, "いまはむかし、", 52), ("v", 830, 40, "たけとりの翁と", 52), ("v", 760, 40, "いふものありけり。", 52), ("t", 60, 150, "竹取物語", 70), ("t", 60, 260, "・係り結び", 52, B_), ("t", 60, 330, "・歴史的かなづかい", 52, B_)])
    board("bb_e5", [("t", 60, 40, "理科", 64, Y_), ("t", 60, 130, "もののとけ方", 80), ("t", 60, 250, "食塩 ・ ミョウバン", 56, B_), ("l", 900, 120, 900, 360), ("l", 1080, 120, 1080, 360), ("l", 900, 360, 1080, 360), ("l", 900, 260, 1080, 260, B_), ("t", 1110, 230, "水 50mL", 44)])
    board("wb_g", [("t", 60, 40, "ゼミ 4/23", 56, (200, 40, 40)), ("t", 60, 130, "有効牌の数 → アガリまでの巡目", 54), ("t", 60, 220, "E[順位] = Σ p(i)・i", 60, (30, 80, 200)), ("l", 820, 380, 820, 120, (30, 30, 30)), ("l", 820, 380, 1300, 380, (30, 30, 30)), ("l", 830, 360, 1000, 260, (200, 40, 40)), ("l", 1000, 260, 1280, 150, (200, 40, 40))], bg=(250, 250, 248), ink=(30, 30, 30), white=True, date=False)
    im = Image.new("RGB", (1600, 900), (250, 250, 252)); d = ImageDraw.Draw(im)      # 大講義室のスクリーン（スライド）
    d.rectangle((0, 0, 1600, 150), fill=(23, 92, 140)); d.text((60, 32), "確率と統計  第3回  期待値", font=font("bold", 76), fill=(255, 255, 255))
    for i, s in enumerate(["・試行と事象", "・確率変数 X の期待値 E[X]", "・E[X] = Σ x・P(X = x)"]): d.text((80, 230 + i * 110), s, font=font("bold", 60), fill=(40, 40, 50))
    for i, v in enumerate([3, 6, 9, 6, 3]): d.rectangle((1050 + i * 90, 760 - v * 50, 1120 + i * 90, 760), fill=(46, 134, 193))
    d.line((1030, 760, 1520, 760), fill=(40, 40, 50), width=4); save(im, "scr_u")

# ---------- 掲示物 ----------
def paper(name, title, lines, w=420, h=560, col=(255, 255, 255), tc=(40, 40, 40), head=(23, 112, 131)):
    im = Image.new("RGB", (w, h), col); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 90), fill=head); f = font("bold", 46); tw = d.textlength(title, font=f); d.text(((w - tw) / 2, 16), title, font=f, fill=(255, 255, 255))
    for i, s in enumerate(lines): d.text((26, 120 + i * 62), s, font=font("reg", 34), fill=tc)
    d.rectangle((0, 0, w - 1, h - 1), outline=(200, 200, 200), width=3); save(im, name)
def posters():
    paper("goal_e", "学級目標", ["えがおで", "なかよく", "さいごまで", "がんばる"], 420, 520, (255, 250, 235), head=(231, 86, 32))
    paper("goal_j", "学級目標", ["一致団結", "全力で", "楽しむ"], 420, 420, (255, 250, 235), head=(66, 97, 170))
    im = Image.new("RGB", (560, 520), (255, 255, 255)); d = ImageDraw.Draw(im)      # 時間割
    d.rectangle((0, 0, 560, 70), fill=(23, 112, 131)); d.text((170, 8), "時間割", font=font("bold", 46), fill=(255, 255, 255))
    days = "月火水木金"; subj = ["国語", "算数", "理科", "社会", "体育", "音楽", "図工", "英語"]
    for i, dd in enumerate(days): d.text((110 + i * 90, 84), dd, font=font("bold", 32), fill=(40, 40, 40))
    for r in range(6):
        d.text((30, 140 + r * 62), str(r + 1), font=font("bold", 32), fill=(40, 40, 40))
        for i in range(5): d.text((100 + i * 90, 140 + r * 62), R.choice(subj), font=font("reg", 28), fill=(60, 60, 60))
        d.line((20, 128 + r * 62, 540, 128 + r * 62), fill=(200, 200, 200), width=2)
    save(im, "jikanwari")
    for k, s in enumerate(["春の風", "希望", "友情", "花", "大空", "元気"]):      # 習字（縦長の半紙）
        im = Image.new("RGB", (300, 760), (250, 248, 240)); d = ImageDraw.Draw(im)
        vtext(d, 160, 60, s, font("brush", 200 if len(s) <= 2 else 170), (20, 20, 20), 1.05)
        vtext(d, 48, 520, "たなか" if k % 2 else "すずき", font("brush", 46), (20, 20, 20)); d.rectangle((30, 700, 66, 736), fill=(200, 40, 40))
        save(noise(im, 3), f"shuji{k}")
    for k in range(6):      # 子どもの絵（クレヨン）
        im = Image.new("RGB", (480, 360), (255, 255, 252)); d = ImageDraw.Draw(im)
        d.ellipse((370, 20, 450, 100), fill=(255, 190, 40)); [d.line((410, 60, 410 + 70 * math.cos(a), 60 + 70 * math.sin(a)), fill=(255, 160, 30), width=6) for a in [i * .8 for i in range(8)]]
        d.rectangle((0, 290, 480, 360), fill=(120, 200, 90))
        if k % 3 == 0: d.polygon([(60, 180), (160, 100), (260, 180)], fill=(220, 60, 60)); d.rectangle((80, 180, 240, 290), fill=(250, 220, 150)); d.rectangle((140, 220, 180, 290), fill=(140, 90, 50))
        for j in range(2 + k % 2):      # 人
            x = 250 + j * 70 - (k % 3) * 60; c = R.choice([(230, 70, 90), (60, 120, 220), (250, 160, 40)])
            d.ellipse((x - 25, 160, x + 25, 210), outline=(40, 40, 40), width=5); d.line((x, 210, x, 260), fill=c, width=10); d.line((x - 30, 230, x + 30, 230), fill=c, width=8)
            d.line((x, 260, x - 20, 290), fill=(40, 40, 40), width=6); d.line((x, 260, x + 20, 290), fill=(40, 40, 40), width=6)
        if k % 3 == 2:
            for j in range(4): fx = 60 + j * 100; d.line((fx, 290, fx, 250), fill=(60, 150, 60), width=5); d.ellipse((fx - 18, 230, fx + 18, 266), fill=R.choice([(255, 120, 160), (255, 220, 60), (200, 120, 255)]))
        d.text((20, 20), R.choice(["ママ", "おうち", "おはな", "ともだち", "パパ", "せんせい"]), font=font("bold", 36), fill=(60, 60, 200))
        save(im, f"draw{k}")
    paper("notice_kondate", "4月 こんだて", ["23日 カレーライス", "24日 あげパン", "25日 やきそば", "26日 ハンバーグ", "27日 たけのこごはん"], 420, 520, head=(240, 140, 40))
    paper("notice_hoken", "ほけんだより", ["てあらい・うがい", "はやね はやおき", "4/26 身体そくてい"], 420, 420, head=(60, 170, 120))
    paper("notice_tosho", "図書室だより", ["新しい本が", "入りました！", "貸出は1人3さつ"], 420, 420, head=(140, 90, 190))
    paper("notice_bukatsu", "部活動 見学", ["野球部・サッカー部", "吹奏楽部・美術部", "4/30まで"], 420, 420, head=(66, 97, 170))
    paper("notice_lab", "実験のやくそく", ["1. ゴーグルをつける", "2. 走らない", "3. 先生の話をきく", "4. 後かたづけ"], 480, 440, head=(200, 60, 60))
    paper("notice_quiet", "図書室では", ["しずかに", "読みましょう"], 420, 300, head=(23, 112, 131))
    paper("notice_wash", "手洗い・消毒", ["入る前に", "かならず手を", "洗いましょう"], 420, 400, head=(230, 110, 150))
    paper("notice_seminar", "研究室 予定", ["4/23 ゼミ 14:00", "4/30 中間発表", "5/7 学会しめきり"], 440, 400, head=(60, 80, 100))
    for k, (s, c) in enumerate([("ひよこぐみ", (255, 200, 60)), ("ゆりぐみ", (240, 120, 160)), ("新生児室", (230, 120, 150)), ("1年A組", (66, 97, 170)), ("図書室", (140, 90, 190)), ("理科室", (60, 150, 90)), ("2年1組", (23, 112, 131)), ("3年A組", (66, 97, 170)), ("1年1組", (110, 90, 140)), ("研究室", (60, 80, 100))]):      # 入口の札
        im = Image.new("RGB", (520, 150), (255, 255, 255)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 519, 149), outline=c, width=10)
        f = font("bold", 80); tw = d.textlength(s, font=f); d.text(((520 - tw) / 2, 18), s, font=f, fill=c); save(im, f"plate{k}")
    im = Image.new("RGB", (1200, 300), (255, 255, 255)); d = ImageDraw.Draw(im)      # あいうえお表
    for i, ch in enumerate("あいうえおかきくけこさしすせそ"):
        c = [(230, 70, 90), (60, 120, 220), (250, 160, 40), (80, 170, 90), (150, 90, 200)][i % 5]; d.text((20 + (i % 15) * 79, 90), ch, font=font("bold", 72), fill=c)
    save(im, "aiueo")
    for k in range(2):     # ベビーベッドの名札（名前は書かない）
        im = Image.new("RGB", (300, 200), (255, 220, 230) if k == 0 else (210, 232, 250)); d = ImageDraw.Draw(im)
        d.text((30, 20), "4月23日", font=font("bold", 50), fill=(80, 80, 80)); d.text((30, 100), "おとこのこ" if k else "おんなのこ", font=font("bold", 46), fill=(80, 80, 80))
        save(im, f"babycard{k}")

# ---------- 本の背（棚の前に1枚で） ----------
def books(name, rows=5, w=1024, h=1024, shelf=(120, 84, 52)):
    im = Image.new("RGB", (w, h), shelf); d = ImageDraw.Draw(im); rh = h // rows
    for r in range(rows):
        x = 14; base = r * rh + rh - 16
        while x < w - 20:
            bw = R.randint(16, 40); bh = R.randint(int(rh * .6), rh - 26); c = R.choice([(178, 58, 72), (46, 94, 140), (61, 122, 76), (224, 168, 46), (240, 236, 220), (90, 60, 120), (30, 40, 60), (200, 110, 60), (120, 160, 190)])
            if R.random() < .05: d.polygon([(x, base), (x + bw, base), (x + bw + 20, base - bh), (x + 20, base - bh)], fill=c); x += bw + 22; continue
            d.rectangle((x, base - bh, x + bw, base), fill=c); d.rectangle((x + 3, base - bh + 14, x + bw - 3, base - bh + 22), fill=tuple(min(255, v + 60) for v in c))
            d.line((x, base - bh, x, base), fill=(0, 0, 0), width=1); x += bw + R.randint(0, 3)
        d.rectangle((0, r * rh + rh - 16, w, r * rh + rh), fill=tuple(v - 20 for v in shelf))
    save(noise(im, 6), name)

# ---------- 窓の外 ----------
def window_view(name, kind):
    w, h = 1024, 512; im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h): k = y / h; d.line((0, y, w, y), fill=(int(150 + 80 * k), int(200 + 40 * k), int(245 + 5 * k)))
    for _ in range(5): x, y = R.randrange(w), R.randint(20, 160); d.ellipse((x - 90, y - 24, x + 90, y + 24), fill=(250, 250, 255))
    d.polygon([(0, 330), (200, 260), (420, 300), (650, 240), (900, 290), (1024, 270), (1024, 512), (0, 512)], fill=(150, 185, 160))
    if kind == "town":
        for _ in range(26):
            x = R.randrange(w); bw = R.randint(40, 90); bh = R.randint(30, 70); y = 380 - bh + R.randint(0, 40); c = R.choice([(240, 236, 226), (220, 210, 196), (200, 214, 222)])
            d.rectangle((x, y, x + bw, 512), fill=c); d.polygon([(x - 6, y), (x + bw / 2, y - 24), (x + bw + 6, y)], fill=R.choice([(150, 70, 60), (70, 90, 120), (90, 90, 90)]))
    for _ in range(18): x = R.randrange(w); r = R.randint(30, 60); y = 400 + R.randint(-20, 30); d.ellipse((x - r, y - r, x + r, y + r), fill=R.choice([(80, 140, 70), (100, 160, 80), (70, 120, 60)]))
    if kind == "field": d.rectangle((0, 430, w, 512), fill=(205, 176, 130))
    save(im.filter(ImageFilter.GaussianBlur(2.5)), name)

# ---------- 建物の正面（窓の列・カーテン・雨どい） ----------
def facade(name, floors, cols, wall, frame=(220, 224, 226), band=None, w=1600, door=True, arch=False):
    fh = 300; h = floors * fh; im = Image.new("RGB", (w, h), wall); d = ImageDraw.Draw(im); cw = w / cols
    for f in range(floors):
        y0 = h - (f + 1) * fh
        if band: d.rectangle((0, y0 + fh - 26, w, y0 + fh), fill=band)
        for c in range(cols):
            x0 = c * cw + cw * .12; x1 = (c + 1) * cw - cw * .12; wy0 = y0 + fh * .22; wy1 = y0 + fh * .78
            if door and f == 0 and c == cols // 2: d.rectangle((x0, y0 + fh * .25, x1, y0 + fh), fill=(70, 90, 100)); d.line(((x0 + x1) / 2, y0 + fh * .25, (x0 + x1) / 2, y0 + fh), fill=frame, width=6); continue
            if arch: d.ellipse((x0, wy0 - (x1 - x0) / 2, x1, wy0 + (x1 - x0) / 2), fill=(150, 190, 215))
            d.rectangle((x0, wy0, x1, wy1), fill=(150, 190, 215))
            for _ in range(2): ry = R.uniform(wy0, wy1); d.line((x0, ry, x1, ry - 20), fill=(205, 228, 240), width=4)      # 映りこみ
            if R.random() < .45: cx = R.choice([x0, (x0 + x1) / 2]); d.rectangle((cx, wy0, cx + (x1 - x0) * R.uniform(.25, .5), wy1), fill=R.choice([(240, 232, 200), (232, 236, 240), (250, 240, 220)]))      # カーテン
            d.rectangle((x0, wy0, x1, wy1), outline=frame, width=8); d.line(((x0 + x1) / 2, wy0, (x0 + x1) / 2, wy1), fill=frame, width=6)
            d.rectangle((x0 - 6, wy1, x1 + 6, wy1 + 12), fill=tuple(v - 25 for v in wall))
    for x in (12, w - 24): d.rectangle((x, 0, x + 12, h), fill=tuple(v - 40 for v in wall))
    save(noise(im, 5, .4), name)
def facades():
    facade("fa_elem", 3, 10, (250, 240, 220), band=(200, 110, 90))
    facade("fa_junior", 3, 10, (226, 232, 238), band=(90, 112, 138))
    facade("fa_high", 4, 12, (236, 230, 242), band=(110, 90, 140))
    facade("fa_clinic", 3, 6, (248, 246, 242), band=(230, 150, 170))
    facade("fa_hoiku", 1, 6, (255, 228, 160), band=(240, 140, 90))
    facade("fa_hall", 2, 8, (172, 92, 70), frame=(240, 236, 226), arch=True)
    facade("fa_lab", 5, 8, (200, 214, 220), frame=(90, 100, 110), band=(150, 165, 175))
    facade("fa_side", 3, 5, (236, 232, 222), door=False)
    for k, (s, c) in enumerate([("みどり町立 みどり小学校", (60, 60, 60)), ("みどり町立 みどり中学校", (60, 60, 60)), ("県立 みどりが丘高校", (60, 60, 60)), ("みどり大学", (110, 70, 40)), ("みどり産院", (200, 80, 120)), ("みどり保育園", (230, 110, 40)), ("みどり大学 大学院 研究棟", (60, 80, 100))]):
        im = Image.new("RGB", (900, 160), (246, 244, 236)); d = ImageDraw.Draw(im); f = font("bold", 76); tw = d.textlength(s, font=f)
        if tw > 860: f = font("bold", int(76 * 860 / tw)); tw = d.textlength(s, font=f)
        d.text(((900 - tw) / 2, 30), s, font=f, fill=c); d.rectangle((0, 0, 899, 159), outline=(150, 150, 140), width=8); save(im, f"sign{k}")

floor_wood(); floor_tile("floor_tile", (232, 230, 222), (222, 222, 214)); floor_tile("floor_green", (170, 196, 176), (160, 188, 168))
curtain("curtain_beige", (232, 220, 190)); curtain("curtain_green", (150, 190, 160)); curtain("curtain_pink", (250, 210, 220)); curtain("curtain_blue", (190, 210, 235))
cork(); grass(); soil(); asphalt()
boards(); posters()
books("books"); books("books_lab", rows=4, shelf=(150, 150, 150))
window_view("view_town", "town"); window_view("view_field", "field")
facades()
print("ok", len(os.listdir(OUT)))

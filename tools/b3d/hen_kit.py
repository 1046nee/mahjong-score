# -*- coding: utf-8 -*-
"""「伸びた形」（docs/video-rules.md「2c」）の動画で共通の、画面の上に出す物（clip_<動画>.py が borrow して使う）: 早がわりの年の札・進み具合の表・その下の札（困りごと＝だいだい・変えたこと＝緑・しくみ＝紺）・手前のスマホ"""
def nendai(im, u, d, dai, L, z0=88, yy=None):
    """始めの早がわり: 題名と、年の札。L＝((秒, 字), …)"""
    dai and title(im, dai, u + .4, WHITE, z0, 366, INK); t0, tx = [q for q in L if u >= q[0]][-1]; v = u - t0; z = int(92 + 26 * math.exp(-11 * v)) if t0 else 92; y = yy or (530 if dai else 620); z = z if dai else int(z * .8); plate(im, W / 2, y, 500, 132 if dai else 108, GR, 245, 22); ctext(im, W / 2, y - 3, tx, z if tw(tx, z) < 460 else 76, WHITE)
def mieru(t, a, kk, n0=1.9):
    """表を出す強さ 0〜1。**始めの1回と、1つ解けた時だけ出す**（出しっぱなしだと、人の顔や主役にかぶる。2027-01-01 ユーザーの指定）。a＝始まり（秒）・kk の時刻の .35秒前 → 1.25秒後"""
    L = [(a, a + n0)] + [(K[s]["t"][0] + d - .35, K[s]["t"][0] + d + 1.25) for s, d in kk.values()]; return max(min(ease((t - p) / .18), ease((q - t) / .22)) for p, q in L)
def hyou_n(im, k, u, na, kk, mae, ato, hajime="op", itsumo=False):
    """進み具合の表。na＝項目・kk＝{何番目: (場面, 秒)}・mae/ato＝変わる前と後の字。出るのは mieru の間だけ（itsumo=True で出しっぱなし）"""
    t = K[k]["t"][0] + u; t_ = t - K[hajime]["t"][0]; v_ = 1 if itsumo else mieru(t, K[hajime]["t"][0], kk)
    if v_ <= .02: return
    n = len(na); g = 8; w = min(196, (820 - g * (n - 1)) / n); x = 540 - (n * w + (n - 1) * g) / 2 + w / 2
    for i, tx in enumerate(na):
        s, d = kk.get(i, (hajime, 9e9)); q = t - (K[s]["t"][0] + d); on = q >= 0; h = 104 + int(16 * math.exp(-9 * q)) if on else 104; de = ease((t_ - .15 - .10 * i) / .18) * v_
        if de > 0:
            z = 40
            while tw(tx, z) > w - 14: z -= 2
            c = GR if on else (92, 78, 66); plate(im, x, 342, w, h, c, int(255 * de), 16); ctext(im, x, 314, tx, z, (*WHITE, int(255 * de))); sx = (ato[i] if isinstance(ato, (list, tuple)) else ato) if on else mae; ctext(im, x, 372, sx, 34 if tw(sx, 34) <= w - 12 else 28, (*((190, 245, 220) if on else (255, 214, 160)), int(255 * de)))
        x += w + g
def fuda_ita(im, k, u, ITA, KAWARU={}):
    """表のすぐ下の札。KAWARU＝{場面: (秒, 色, 字)} … とちゅうで変わる"""
    if k not in ITA: return
    c, tx, t0 = (*ITA[k], .05)
    if k in KAWARU and u >= KAWARU[k][0]: t0, c, tx = KAWARU[k]
    title(im, tx, u - t0, c, 60, 486)
def temae(im, s, u, t0=.0, w=470, cx=None, cy=1010, t1=99):
    """部屋と人をうしろに残して、手前にスマホを出す（下から、すっと上がる）。s＝画面の名前"""
    q = nami(min(1, max(0, (u - t0) / .35))) * (1 - nami(min(1, max(0, (u - t1) / .3)))); cx = W / 2 if cx is None else cx
    if q <= .01: return
    p = phone(screen(s) if isinstance(s, str) else s, w); y = cy + (1 - q) * 1100; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((cx - w / 2 + 10, y - p.height / 2 + 26, cx + w / 2 + 10, y + p.height / 2 + 26), int(w * .15), fill=(0, 0, 0, 90)); im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(18))); im.paste(p, (int(cx - w / 2), int(y - p.height / 2)), p)
def nafuda(im, A, noke=(), dy=-104, y0=572, sage=0):
    """部品の名札（3Dの部品の場所に、短い線でつなぐ）"""
    for q, (x, y, a) in (A.get("fuda3d") or {}).items():
        tx = q.split("\u200b")[0]
        if a > 0 and tx not in noke: px, py = x * W, y * H + sage; e = tw(tx, 46) / 2 + 20; cx = min(max(px, SAFE[0] + e), SAFE[2] - e); cy = max(y0 + 40, py + (dy.get(tx, -104) if isinstance(dy, dict) else dy)); ImageDraw.Draw(im).line((px, py, cx, cy + (34 if cy < py else -34)), fill=(255, 255, 255, 255), width=5); plate(im, cx, cy, 2 * e, 70, INK, int(235 * min(1, a)), 16); ctext(im, cx, cy - 2, tx, 46, (*WHITE, int(255 * min(1, a))))
def hyou_pai(im, k, u, PAI, KK, hajime="op", t0=.15, y=356, w=96, hoka="ura"):
    """牌がならぶ表。PAI＝牌の記号のならび・KK＝{何番目: (場面, 秒)}＝その時に、裏向きの牌が表になる"""
    n = len(PAI); g = 14; t = K[k]["t"][0] + u; x = 540 - (n * w + (n - 1) * g) / 2 + w / 2; t_ = t - K[hajime]["t"][0]; plate(im, 540, y, n * (w + g) + 20, int(w * 1.34) + 34, INK, int(190 * ease((t_ - t0) / .2)), 20)
    for i, c in enumerate(PAI):
        de = ease((t_ - t0 - .07 * i) / .18); s, d = KK.get(i, (hajime, 9e9)); q = t - K[s]["t"][0] - d; f = min(1, max(0, q / .26)); on = f >= .5
        if de > .05:
            p = Image.open(os.path.join(HERE, "..", "..", "assets", "tiles3d", ("back" if not on else c) + ".webp")).convert("RGBA"); z = (1 + .22 * math.exp(-7 * (q - .13)) if on else 1) * de; ww = max(2, int(w * z * max(.06, abs(math.cos(math.pi * f))))); hh = int(w * z * p.height / p.width); im.alpha_composite(p.resize((ww, hh), Image.LANCZOS), (int(x - ww / 2), int(y - hh / 2)))
        x += w + g
def sageru(im, dy):
    """絵を dy だけ下げる（上の表と札が、人の顔にかからないように）。あいた上は、絵を鏡のようにうつして続ける"""
    if dy < 0: b = im.copy(); im.paste(b.crop((0, -dy, W, H)), (0, 0)); im.paste(b.crop((0, H + dy, W, H)).transpose(Image.FLIP_TOP_BOTTOM), (0, H + dy))      # 上げる（値段の札などが、字幕にかくれないように）
    if dy > 0: b = im.copy(); im.paste(b.crop((0, 0, W, H - dy)), (0, dy)); im.paste(b.crop((0, 0, W, dy)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0))
def kawaru_yori(im, u, L, k=.13):
    """始めの早がわり: 変わるたびに、寄った所から、すっと引く（0秒目から、よく動く）。L＝((秒, 字), …)"""
    v = u - [a for a, _ in L if u >= a][-1]; z = 1 + k * math.exp(-5.5 * v); w, h = int(W / z), int(H / z); x, y = (W - w) // 2, int((H - h) * .44); im.paste(im.crop((x, y, x + w, y + h)).resize((W, H), Image.BILINEAR), (0, 0))

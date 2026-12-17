# -*- coding: utf-8 -*-
"""空想「Mリーグ学園」: gakuen3d.py のコマ（f0000.png〜）に、字と音をのせて mp4 にする（2026-12-16 ユーザーの依頼）。
  - 外観: 場所の名前を大きく ／ 中: 左上に場所のバッジと部屋の名札、選手の頭の上に名前と年齢の札（gk_tags.json の位置）
  - 右: 産院→大学院の道のり（今の場所が光る）
  - 右上: 日付「1996.4.23」（最年少が生まれた日）
  - 字幕: 声の句ごとに縁どりの字（役満の動画と同じ）
  - はじめ: 題「空想 Mリーグ学園」 おわり: 「だれが何年生かは画像でチェック」
選手の名前と年齢を出すのはこの動画だけの例外（2026-12-16 ユーザーの指定）。声は gakuen_voice.py（VOICEVOX:白上虎太郎）、BGMは bgm_quirky.py の案A。
実行: NOTO_JP_STATIC=<Noto Sans JP の ttf のフォルダ> python tools/b3d/gakuen_clip.py <コマのフォルダ> <声のフォルダ> <出力.mp4>
  GK_ONLY=10,40 で、そのコマだけ ov/c0010.png … に作る（音と動画は作らない）
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_clip as MC
from make_clip import W, H, font, text_c

SRC, VDIR, OUTMP4 = sys.argv[1], sys.argv[2], sys.argv[3]
TL = json.load(open(os.path.join(SRC, "gk_timeline.json"), encoding="utf-8"))
VO = json.load(open(os.path.join(VDIR, "voice.json"), encoding="utf-8"))
TAGS = json.load(open(os.path.join(SRC, "gk_tags.json"), encoding="utf-8")) if os.path.exists(os.path.join(SRC, "gk_tags.json")) else {}
FPS = TL["fps"]; PLAN = TL["plan"]; LEAD = TL["lead"]
WHITE = (255, 255, 255); DARK = (12, 20, 22); OR = (231, 86, 32); GR = (23, 112, 131)
PCOL = {"産院": (226, 98, 140), "保育園": (240, 138, 60), "小学校": (22, 128, 74), "中学校": (66, 97, 170), "高校": (123, 75, 168), "大学": (200, 110, 30), "大学院": (23, 112, 131)}
STAGES = list(PCOL)

def say_times():
    """声の句の時刻: 場面（PLAN）の始まりの LEAD 秒後から"""
    out = []
    for n, L in enumerate(VO):
        tt = PLAN[n]["t"][0] + (LEAD if n else .3)
        for j, (c, du) in enumerate(L):
            out.append((tt, du, c, n, j)); tt += du + .08
    return out
SAYS = say_times()
def ease(k): k = max(0., min(1., k)); return 1 - (1 - k) ** 3
def cur_plan(t): return next((p for p in PLAN if p["t"][0] <= t < p["t"][1]), PLAN[-1])

def place_title(d, p, t):
    """外観: 場所の名前を大きく（上から下りてくる）"""
    k = ease((t - p["t"][0]) / .4); col = PCOL[p["place"]]; tx = p["place"]
    ft = font(96, 900); w = d.textlength(tx, font=ft) + 120; y = 230 - (1 - k) * 120; a = int(255 * k)
    d.rounded_rectangle((W / 2 - w / 2, y, W / 2 + w / 2, y + 150), radius=75, fill=(*col, int(a * .95)), outline=(*WHITE, a), width=8)
    text_c(d, W / 2, y + 72, tx, ft, (*WHITE, a))

# 学年を大きく（2026-12-17 ユーザーの指摘: 学年が大きく出ている方がおもしろい・何年生の違いをしっかり）: (上の小さい字, 大きい字, 年齢)
GBIG = {"newborn": ("産院", "0歳", "生まれた日"), "toddler": ("保育園", "1・2歳", None), "kinder": ("保育園", "年少〜年長", "3〜5歳"),
        "e2": ("小学", "2年生", "7歳"), "e3": ("小学", "3年生", "8歳"), "e4": ("小学", "4年生", "9歳"), "e5": ("小学", "5年生", "10歳"),
        "j1": ("中学", "1年生", "12歳"), "j2": ("中学", "2年生", "13歳"), "j3": ("中学", "3年生", "14歳"),
        "h1": ("高校", "1年生", "15歳"), "h2": ("高校", "2年生", "16歳"), "u": ("大学", "2〜4年生", "19〜21歳"), "g": ("大学院", "修士・博士", "22〜25歳")}
def room_plate(d, p, t):
    """中: 左上に場所のバッジ。となりに学年を大きく（数字がぽんと出る）と年齢、その下に部屋の名前"""
    u = t - p["t"][0]; k = ease(u / .35); col = PCOL[p["place"]]; x = 34 - (1 - k) * 560; y = 64
    lv = p["place"]
    d.ellipse((x, y, x + 132, y + 132), fill=(*col, 255), outline=(*WHITE, 255), width=6)
    text_c(d, x + 66, y + 66, lv, font(38 if len(lv) <= 2 else 30 if len(lv) == 3 else 25, 900), (*WHITE, 255))
    top, big, ag = GBIG.get(p["key"], ("", p["room"], None))
    pop = 1 + .35 * max(0, 1 - max(0, u - .15) / .3) if u > .15 else .6 + 2.6 * u      # 少しおくれて、大きく出てから元の大きさへ
    x1 = x + 146; maxw = W - 300 - x1
    fs = 128
    while fs > 60 and d.textlength(big, font=font(fs, 900)) + (d.textlength(ag, font=font(44, 900)) + 50 if ag else 0) > maxw: fs -= 4
    fb = font(int(fs * min(pop, 1.35)), 900); fbn = font(fs, 900)
    wb = d.textlength(big, font=fbn); f2 = font(34, 900); wt = d.textlength(top + "　" + p["room"], font=f2)
    wa = d.textlength(ag, font=font(44, 900)) + 44 if ag else 0
    cw = max(wt + 40, wb + wa + 60); ch = 60 + fs + 18
    d.rounded_rectangle((x1, y - 6, x1 + cw, y - 6 + ch), radius=30, fill=(*WHITE, 246), outline=(*col, 255), width=7)
    d.text((x1 + 22, y + 6), top + "　" + p["room"], font=f2, fill=(*col, 255))
    cy = y + 54 + fs * .52
    l_, t_, r_, b_ = d.textbbox((0, 0), big, font=fb); d.text((x1 + 22 + wb / 2 - (r_ - l_) / 2 - l_, cy - (b_ - t_) / 2 - t_), big, font=fb, fill=(*col, 255), stroke_width=2, stroke_fill=(*col, 255))
    if ag:
        fa = font(44, 900); w_ = d.textlength(ag, font=fa) + 36; ax = x1 + 22 + wb + 18
        d.rounded_rectangle((ax, cy - 34, ax + w_, cy + 34), radius=34, fill=(*OR, 255)); text_c(d, ax + w_ / 2, cy, ag, fa, (*WHITE, 255))

def stage_rail(d, t, p):
    """右はし: 産院→大学院の道のり（今の場所が光る）"""
    cur = p.get("place"); x = W - 96; y0 = 300; step = 78
    d.rounded_rectangle((x - 10, y0 - 22, x + 72, y0 + step * len(STAGES) - 10), radius=30, fill=(*DARK, 140))
    for i, st in enumerate(STAGES):
        cy = y0 + 18 + i * step; on = st == cur; col = PCOL[st]
        d.ellipse((x + 2, cy - 30, x + 62, cy + 30), fill=(*(col if on else (60, 70, 72)), 255), outline=(*WHITE, 255 if on else 80), width=4 if on else 2)
        lab = {"産院": "産", "保育園": "保", "小学校": "小", "中学校": "中", "高校": "高", "大学": "大", "大学院": "院"}[st]
        text_c(d, x + 32, cy - 2, lab, font(30, 900), (*WHITE, 255 if on else 140))

PREV = {}
def name_tags(d, f):
    """選手の名札（名前と「学年・年齢」）。ふつうは人の前（座る人は机のふち・立つ人は腰の前）。
    2026-12-17 ユーザーの指摘: 名札がほかのMリーガーにかぶる → 出す場所は決めうちにしない。人のまわりの候補（下・下の左右・頭の上・顔の左右）から、
    ほかの人の顔・ほかの名札・画面の字（上の札・字幕・右の道のり）にかからない所をえらぶ。前のコマと同じ場所を優先して、ころころ動かさない"""
    tags = TAGS.get(str(f), [])
    p = cur_plan(f / FPS); col = PCOL.get(p.get("place"), GR)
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

def date_chip(d):
    tx = "1996.4.23"; ft = font(34, 900); w = d.textlength(tx, font=ft) + 40
    d.rounded_rectangle((W - 40 - w, 76, W - 40, 130), radius=27, fill=(*OR, 240)); text_c(d, W - 40 - w / 2, 101, tx, ft, (*WHITE, 255))

def title(d, t, p):
    dur = p["t"][1]; a = int(255 * min(1, t / .4) * (1 if t < dur - .6 else max(0, (dur - t) / .6)))
    if a <= 0: return
    k = ease(t / .5); dy = (1 - k) * 60
    d.rounded_rectangle((70, 300 - dy, W - 70, 660 - dy), radius=50, fill=(23, 112, 131, int(a * .93)), outline=(*WHITE, a), width=8)
    text_c(d, W / 2, 380 - dy, "空想", font(54, 900), (255, 230, 150, a))
    text_c(d, W / 2, 480 - dy, "Mリーグ学園", font(120, 900), (*WHITE, a))
    text_c(d, W / 2, 595 - dy, "最年少が生まれた日、みんなは何歳？", font(40, 800), (*WHITE, a))

def ending(d, t, p):
    u = t - p["t"][0]
    if u < .4: return
    a = int(255 * min(1, (u - .4) / .5)); k = ease((u - .4) / .5); y = 1150 + (1 - k) * 80
    d.rounded_rectangle((90, y, W - 90, y + 300), radius=50, fill=(*WHITE, int(a * .96)), outline=(*OR, a), width=9)
    text_c(d, W / 2, y + 95, "Mリーグ学園", font(96, 900), (*GR, a))
    text_c(d, W / 2, y + 205, "あなたは誰と同級生？", font(48, 900), (*OR, a))

SUB_Y = 1600
def outline_sub(d, tx, k):
    ps = MC.ruby_parts(tx); plain = "".join(p for p, r, t in ps)
    size = 70
    while d.textlength(plain, font=font(size, 900)) > W - 90 and size > 40: size -= 2
    sc_ = 1.0 + .08 * max(0, 1 - k / .12); ft = font(int(size * sc_), 900)
    l, t_, r, b = d.textbbox((0, 0), plain, font=ft); x = W / 2 - (r - l) / 2 - l; y = SUB_Y - (b - t_) / 2 - t_
    d.text((x, y), plain, font=ft, fill=(255, 255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0, 255))

def overlay(t, ov, f):
    d = ImageDraw.Draw(ov); p = cur_plan(t)
    if p["kind"] == "air": title(d, t, p)
    elif p["kind"] == "ext": place_title(d, p, t); stage_rail(d, t, p); date_chip(d)
    elif p["kind"] == "in": name_tags(d, f); room_plate(d, p, t); stage_rail(d, t, p); date_chip(d)
    else: ending(d, t, p)
    cur = next(((c, t - tt) for tt, du, c, n, j in SAYS if tt <= t < tt + du + .25), None)
    if cur: outline_sub(d, cur[0], cur[1])
    text_c(d, W / 2, 1850, "majasco.jp", font(34, 800), (255, 255, 255, 170))

# 2026-12-17 ユーザーの指摘: シーンが変わるとき、切る所とズームイン・アウトの所を使い分ける
#  空→外観・外観→中（建物の入口へ寄ってから中へ）・最後: ズーム ／ 同じ場所の中の部屋→部屋: 横に流す（ホイップ）。テンポを上げたい所はカット ／ 中→つぎの場所の外観: カット
CUTS = {"e4", "j2", "j3"}
def trans_kind(i):
    if i <= 0: return "cut"
    a, b = PLAN[i - 1], PLAN[i]
    if b["kind"] in ("ext", "outro") and a["kind"] in ("air", "in") and b["kind"] != "ext": return "zoom"
    if a["kind"] == "air" or (a["kind"] == "ext" and b["kind"] == "in"): return "zoom"
    if a["kind"] == "in" and b["kind"] == "in": return "cut" if b["key"] in CUTS else "whip"
    return "cut"
TK = [trans_kind(i) for i in range(len(PLAN))]
def hblur(im, k):
    if k < 2: return im
    w, h = im.size; return im.resize((max(8, int(w / k)), h), Image.BILINEAR).resize((w, h), Image.BILINEAR)
def zoomed(im, z):
    if z <= 1.001: return im
    w, h = im.size; cw, ch = w / z, h / z; return im.crop((int((w - cw) / 2), int((h - ch) / 2), int((w + cw) / 2), int((h + ch) / 2))).resize((w, h), Image.LANCZOS)
def transition(im, t):
    i = next((j for j, p in enumerate(PLAN) if p["t"][0] <= t < p["t"][1]), len(PLAN) - 1); p = PLAN[i]
    ts, te = t - p["t"][0], p["t"][1] - t; flash = 0
    if TK[i] == "zoom" and ts < .45: k = ts / .45; im = zoomed(im, 1 + .45 * (1 - k) ** 2); flash = max(flash, (1 - k) * .75)
    if i + 1 < len(PLAN) and TK[i + 1] == "zoom" and te < .4: k = 1 - te / .4; im = zoomed(im, 1 + .6 * k * k); flash = max(flash, k * k * .75)
    if TK[i] == "whip" and ts < .4:
        k = 1 - ts / .4; sh = int(W * .55 * k * k); im = hblur(im, 1 + 14 * k); im2 = Image.new("RGBA", im.size); im2.paste(im, (sh, 0)); im2.paste(im.transpose(Image.FLIP_LEFT_RIGHT).crop((0, 0, max(1, sh), H)) if sh else im, (0, 0)); im = im2
    if i + 1 < len(PLAN) and TK[i + 1] == "whip" and te < .3:
        k = 1 - te / .3; sh = int(W * .45 * k * k); im = hblur(im, 1 + 14 * k); im2 = Image.new("RGBA", im.size); im2.paste(im, (-sh, 0)); im2.paste(im.transpose(Image.FLIP_LEFT_RIGHT).crop((W - max(1, sh), 0, W, H)), (W - sh, 0)) if sh else None; im = im2
    if flash > 0: im = Image.blend(im, Image.new("RGBA", im.size, (255, 255, 255, 255)), min(.85, flash))
    return im

out = os.path.join(SRC, "ov"); os.makedirs(out, exist_ok=True)
ONLY = {int(x) for x in os.environ.get("GK_ONLY", "").split(",") if x}
nf = int(math.ceil(TL["end"] * FPS)); n = 0
for f in range(nf):
    fp = os.path.join(SRC, f"f{f:04d}.png")
    if not os.path.exists(fp) or (ONLY and f not in ONLY): continue
    im = transition(Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS), f / FPS)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); overlay(f / FPS, ov, f); im.alpha_composite(ov)
    im.convert("RGB").save(os.path.join(out, f"c{f:04d}.png")); n += 1

def build_audio(path):
    """声 ＋ BGM 案A ＋ 効果音（部屋が変わるたびに「ぽん」、階が上がるときはエレベーターの「ちーん」）"""
    import numpy as np, wave as _w, sfx, bgm_quirky as BQ
    SR = 44100; dur = TL["end"]; N = int(dur * SR) + SR
    def load(fp):
        with _w.open(fp) as f: sr_ = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(float) / 32768
        return np.interp(np.arange(int(len(x) * SR / sr_)) * sr_ / SR, np.arange(len(x)), x)
    voice = np.zeros(N)
    for tt, du, c, n_, j in SAYS:
        fp = os.path.join(VDIR, "voice", f"s{n_:02d}_{j}.wav")
        if os.path.exists(fp): x = load(fp); i = int(tt * SR); voice[i:i + len(x)] += x[:N - i]
    ev = []
    for i_, p in enumerate(PLAN[1:], 1): ev.append((p["t"][0] + .02, "chime" if p["kind"] == "outro" else "whoosh" if TK[i_] in ("zoom", "whip") else "pop"))
    fx = sfx.render(sorted(ev), dur + 1, sfx.SR); fx = np.interp(np.arange(N) * sfx.SR / SR, np.arange(len(fx)), fx)[:N] if sfx.SR != SR else np.pad(fx, (0, max(0, N - len(fx))))[:N]
    bgm = BQ.master(BQ.song_a(dur + 1), .8)[:N]; bgm = np.pad(bgm, (0, N - len(bgm)))
    env_ = np.sqrt(np.convolve(voice ** 2, np.ones(int(.2 * SR)) / int(.2 * SR), mode="same")); duck = 1 - .35 * np.clip(env_ / (env_.max() + 1e-9) * 4, 0, 1)
    mix = .95 * voice + .5 * fx + .2 * bgm * duck
    mix = mix / (np.abs(mix).max() + 1e-9) * .9
    y = (mix * 32000).astype(np.int16)
    with _w.open(path, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(y.tobytes())

if not ONLY and "--noenc" not in sys.argv:
    wav = os.path.join(SRC, "gk_audio.wav")
    try: build_audio(wav); aud = ["-i", wav]
    except Exception as e: print("音なし:", e); aud = []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(out, "c%04d.png"), *aud, "-vf", "fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    *(["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-shortest"] if aud else []), OUTMP4], check=True)
print("ok", n)

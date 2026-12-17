# -*- coding: utf-8 -*-
"""Mリーガーの出身地の日本地図（chizu3d.py のコマ）に、字と音をのせて mp4 にする（2026-12-17 ユーザーの依頼）。
  はじめ: 題「現Mリーガー40人 出身地マップ」
  地方に寄るたび: 左上に地方の名前を大きく＋人数、選手に名前と出身地の札（tagcards.py。人の顔・ほかの札にかからない所へ）
  おわり: 「いちばん多いのは東京都」・「あなたの地元のMリーガーは？」
今の点数・成績は出さない（ユーザーの指定）。名前は、題に「Mリーグ」と明記しているので出す（2026-12-17 ユーザーの判断）。GK_NONAME=1 で名札を出さない。
実行: NOTO_JP_STATIC=<フォント> python tools/b3d/chizu_clip.py <コマのフォルダ> <出力.mp4>（GK_ONLY=10,40 でそのコマの絵だけ ov/ に）
"""
import collections, json, math, os, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_clip import W, H, font, text_c
import tagcards

SRC, OUTMP4 = sys.argv[1], sys.argv[2]
TL = json.load(open(os.path.join(SRC, "gk_timeline.json"), encoding="utf-8"))
TAGS = json.load(open(os.path.join(SRC, "gk_tags.json"), encoding="utf-8")) if os.path.exists(os.path.join(SRC, "gk_tags.json")) else {}
FPS = TL["fps"]; PLAN = TL["plan"]
WHITE = (255, 255, 255); GR = (23, 112, 131); OR = (231, 86, 32); DARK = (12, 20, 22)
RCOL = {"北海道": (66, 140, 200), "東北": (60, 150, 90), "茨城": (226, 110, 80), "埼玉・千葉": (226, 110, 80), "東京": (231, 86, 32), "神奈川": (226, 110, 80),
        "新潟・富山": (200, 150, 30), "長野": (200, 150, 30), "福井・愛知・滋賀": (200, 150, 30), "大阪・兵庫": (140, 90, 190), "長崎": (210, 80, 130)}
CAR = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "mleague_career.json"), encoding="utf-8"))["players"]
CNT = collections.Counter(p["pref"] for p in CAR)
def ease(k): k = max(0., min(1., k)); return 1 - (1 - k) ** 3
def cur(t): return next((p for p in PLAN if p["t"][0] <= t < p["t"][1]), PLAN[-1])

def title(d, t):
    a = int(255 * min(1, t / .5)); k = ease(t / .6); dy = (1 - k) * 60
    d.rounded_rectangle((80, 330 - dy, W - 80, 700 - dy), radius=50, fill=(*GR, int(a * .93)), outline=(*WHITE, a), width=8)
    text_c(d, W / 2, 420 - dy, "Mリーグ 2026-27シーズン 現Mリーガー40人", font(40, 900), (255, 230, 150, a))      # 名前を出す動画は「Mリーグ」と明記する（2026-12-17 ユーザーの判断）
    text_c(d, W / 2, 530 - dy, "出身地マップ", font(124, 900), (*WHITE, a))
    text_c(d, W / 2, 635 - dy, "みんな、どこの出身？", font(44, 800), (*WHITE, a))

def stop_plate(d, p, t):
    u = t - p["t"][0]; k = ease((u - .5) / .4); col = RCOL.get(p["key"], GR); x = 40 - (1 - k) * 700; y = 70
    nm = p["key"]; n = len(p["members"])
    f1 = font(96 if len(nm) <= 4 else 72 if len(nm) <= 6 else 58, 900); w = d.textlength(nm, font=f1) + 70
    d.rounded_rectangle((x, y, x + w, y + 150), radius=34, fill=(*col, 245), outline=(*WHITE, 255), width=7)
    text_c(d, x + w / 2, y + 74, nm, f1, (*WHITE, 255))
    cx = x + w + 20; d.rounded_rectangle((cx, y + 22, cx + 170, y + 128), radius=53, fill=(*WHITE, 245), outline=(*col, 255), width=6)
    text_c(d, cx + 70, y + 75, str(n), font(70, 900), (*col, 255)); text_c(d, cx + 132, y + 86, "人", font(36, 900), (*col, 255))
    pr = "・".join(f"{q}{CNT[q]}人" for q in p["prefs"]) if len(p["prefs"]) > 1 else ""
    if pr: f2 = font(32, 900); w2 = d.textlength(pr, font=f2) + 40; d.rounded_rectangle((x, y + 166, x + w2, y + 220), radius=27, fill=(*DARK, 170)); text_c(d, x + w2 / 2, y + 193, pr, f2, (*WHITE, 255))

def ending(d, t, p):
    u = t - p["t"][0]; a = int(255 * min(1, max(0, u - .3) / .5)); k = ease((u - .3) / .5); y = 1120 + (1 - k) * 80
    if a <= 0: return
    top = CNT.most_common(3)
    d.rounded_rectangle((80, y, W - 80, y + 380), radius=50, fill=(*WHITE, int(a * .96)), outline=(*OR, a), width=9)
    text_c(d, W / 2, y + 70, "いちばん多いのは", font(46, 900), (*GR, a))
    text_c(d, W / 2, y + 160, f"{top[0][0]} {top[0][1]}人", font(100, 900), (*OR, a))
    third = [q.rstrip("都道府県") for q, c in CNT.items() if c == top[2][1]]      # 3位は同じ人数の県をすべて
    text_c(d, W / 2, y + 250, f"2位 {top[1][0]} {top[1][1]}人　3位 {'・'.join(third)} {top[2][1]}人", font(34 if len(third) < 4 else 30, 900), (*GR, a))
    text_c(d, W / 2, y + 325, "あなたの地元のMリーガーは？", font(44, 900), (31, 42, 40, a))

def overlay(t, ov, f):
    d = ImageDraw.Draw(ov); p = cur(t)
    if p["kind"] in ("space", "japan") and t < PLAN[1]["t"][1] - .2: title(d, t)
    elif p["kind"] == "stop":
        if not os.environ.get("GK_NONAME"): tagcards.name_tags(d, TAGS.get(str(f), []), RCOL.get(p["key"], GR))
        stop_plate(d, p, t)
    elif p["kind"] == "outro": ending(d, t, p)
    text_c(d, W / 2, 1850, "majasco.jp", font(34, 800), (255, 255, 255, 170))

out = os.path.join(SRC, "ov"); os.makedirs(out, exist_ok=True)
ONLY = {int(x) for x in os.environ.get("GK_ONLY", "").split(",") if x}
nf = int(math.ceil(TL["end"] * FPS)); n = 0
for f in range(nf):
    fp = os.path.join(SRC, f"f{f:04d}.png")
    if not os.path.exists(fp) or (ONLY and f not in ONLY): continue
    im = Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); overlay(f / FPS, ov, f); im.alpha_composite(ov)
    im.convert("RGB").save(os.path.join(out, f"c{f:04d}.png")); n += 1

def build_audio(path):
    """BGM 案A＋地方に寄るたびに「ぽん」"""
    import numpy as np, wave as _w, sfx, bgm_quirky as BQ
    SR = 44100; dur = TL["end"]; N = int(dur * SR) + SR
    ev = [(p["t"][0] + 1.0, "pop") for p in PLAN if p["kind"] == "stop"] + [(PLAN[1]["t"][0], "whoosh"), (PLAN[-1]["t"][0] + .3, "chime")]
    fx = sfx.render(sorted(ev), dur + 1, sfx.SR); fx = np.interp(np.arange(N) * sfx.SR / SR, np.arange(len(fx)), fx)[:N] if sfx.SR != SR else np.pad(fx, (0, max(0, N - len(fx))))[:N]
    bgm = BQ.master(BQ.song_a(dur + 1), .8)[:N]; bgm = np.pad(bgm, (0, N - len(bgm)))
    mix = .6 * fx + .45 * bgm; mix = mix / (np.abs(mix).max() + 1e-9) * .9
    with _w.open(path, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32000).astype(np.int16).tobytes())

if not ONLY:
    wav = os.path.join(SRC, "cz_audio.wav")
    try: build_audio(wav); aud = ["-i", wav]
    except Exception as e: print("音なし:", e); aud = []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(out, "c%04d.png"), *aud, "-vf", "fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    *(["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-shortest"] if aud else []), OUTMP4], check=True)
print("ok", n)

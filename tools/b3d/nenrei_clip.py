# -*- coding: utf-8 -*-
"""Mリーガー40人を生まれた順に並べる3D動画（nenrei3d.py のコマ）に、字と音をのせて mp4 にする（2026-12-17 ユーザーの依頼）。
見本（原子力発電のしくみの3Dショート）と同じく、1文1カット・字幕は画面のまん中より下に短い1文・カットはそのまま切りかえる。
  上: 小さく「Mリーグ 2026-27シーズン 現Mリーガー40人 生まれた順」（名前を出す動画は「Mリーグ」と明記する決まり）・右上に「昭和」「平成」
  人: 名前と「〇年生まれ・〇歳」の札（tagcards.py）
  はじめ: 題 ／ おわり: 「いちばん上と下で25歳差」「あなたは何年生まれ？」
声は nenrei_voice.py（VOICEVOX:白上虎太郎）、BGM は bgm_quirky.py の案A。今の点数・成績は出さない。
実行: NOTO_JP_STATIC=<フォント> python tools/b3d/nenrei_clip.py <コマのフォルダ> <声のフォルダ> <出力.mp4>（GK_ONLY=10,40 でそのコマの絵だけ）
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_clip as MC
from make_clip import W, H, font, text_c
import tagcards

SRC, VDIR, OUTMP4 = sys.argv[1], sys.argv[2], sys.argv[3]
TL = json.load(open(os.path.join(SRC, "gk_timeline.json"), encoding="utf-8"))
VO = json.load(open(os.path.join(VDIR, "voice.json"), encoding="utf-8"))
TAGS = json.load(open(os.path.join(SRC, "gk_tags.json"), encoding="utf-8")) if os.path.exists(os.path.join(SRC, "gk_tags.json")) else {}
FPS = TL["fps"]; CUTS = TL["cuts"]
WHITE = (255, 255, 255); GR = (23, 112, 131); OR = (231, 86, 32); SHOWA = (192, 57, 43); HEISEI = (46, 100, 176)
LEAD = .15
def says():
    out = []
    for n, L in enumerate(VO):
        tt = CUTS[n]["t"][0] + LEAD
        for j, (c, du) in enumerate(L): out.append((tt, du, c, n, j)); tt += du + .08
    return out
SAYS = says()
def ease(k): k = max(0., min(1., k)); return 1 - (1 - k) ** 3
def cur(t): return next((c for c in CUTS if c["t"][0] <= t < c["t"][1]), CUTS[-1])
def era(c):
    if c["key"] in ("intro", "outro", "secret"): return None
    if c["key"] == "gate": return ("昭和→平成", HEISEI)
    return ("昭和", SHOWA) if c["years"] and c["years"][0] <= 1988 else ("平成", HEISEI)

def header(d):
    tx = "Mリーグ 2026-27シーズン 現Mリーガー40人 生まれた順"; f = font(30, 900); w = d.textlength(tx, font=f) + 44
    d.rounded_rectangle((W / 2 - w / 2, 70, W / 2 + w / 2, 124), radius=27, fill=(12, 20, 30, 170)); text_c(d, W / 2, 97, tx, f, (*WHITE, 235))
def era_chip(d, c, t):
    e = era(c)
    if not e: return
    tx, col = e; f = font(44, 900); w = d.textlength(tx, font=f) + 50; k = ease((t - c["t"][0]) / .25)
    x1 = W - 40; y = 150 - (1 - k) * 30
    d.rounded_rectangle((x1 - w, y, x1, y + 74), radius=37, fill=(*col, int(240 * k)), outline=(*WHITE, int(255 * k)), width=5); text_c(d, x1 - w / 2, y + 37, tx, f, (*WHITE, int(255 * k)))
def title(d, t, c):
    u = t - c["t"][0]; a = int(255 * min(1, u / .35) * (1 if u < c["t"][1] - c["t"][0] - .4 else max(0, (c["t"][1] - t) / .4)))
    if a <= 0: return
    k = ease(u / .45); dy = (1 - k) * 50
    d.rounded_rectangle((90, 520 - dy, W - 90, 860 - dy), radius=48, fill=(*GR, int(a * .93)), outline=(*WHITE, a), width=8)
    text_c(d, W / 2, 600 - dy, "Mリーグ 現Mリーガー40人", font(46, 900), (255, 230, 150, a))
    text_c(d, W / 2, 705 - dy, "生まれた順に並べてみた", font(78, 900), (*WHITE, a))
    text_c(d, W / 2, 805 - dy, "いちばん上と下で何歳ちがう？", font(40, 800), (*WHITE, a))
def ending(d, t, c):
    u = t - c["t"][0]
    if u < 1.2: return
    a = int(255 * min(1, (u - 1.2) / .4)); k = ease((u - 1.2) / .4); y = 640 + (1 - k) * 60
    d.rounded_rectangle((90, y, W - 90, y + 330), radius=48, fill=(*WHITE, int(a * .96)), outline=(*OR, a), width=9)
    text_c(d, W / 2, y + 80, "いちばん上と下で", font(46, 900), (*GR, a)); text_c(d, W / 2, y + 175, "25歳差", font(110, 900), (*OR, a))
    text_c(d, W / 2, y + 275, "あなたは何年生まれ？", font(46, 900), (31, 42, 40, a))
SUB_Y = 1660      # 牌の上の年の数字にかからない高さ
def sub(d, tx, k):
    plain = "".join(p for p, r, t in MC.ruby_parts(tx)); size = 64
    while d.textlength(plain, font=font(size, 900)) > W - 110 and size > 40: size -= 2
    ft = font(int(size * (1.0 + .06 * max(0, 1 - k / .12))), 900)
    l, t_, r, b = d.textbbox((0, 0), plain, font=ft); x = W / 2 - (r - l) / 2 - l; y = SUB_Y - (b - t_) / 2 - t_
    d.text((x, y), plain, font=ft, fill=(255, 255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0, 255))

def overlay(t, ov, f):
    d = ImageDraw.Draw(ov); c = cur(t)
    if c["key"] == "intro": title(d, t, c)
    elif c["key"] == "outro": ending(d, t, c)
    else:
        e = era(c); tagcards.name_tags(d, TAGS.get(str(f), []), e[1] if e else (123, 75, 168))
        header(d); era_chip(d, c, t)
    s = next(((cc, t - tt) for tt, du, cc, n, j in SAYS if tt <= t < tt + du + .2), None)
    if s: sub(d, s[0], s[1])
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
    import numpy as np, wave as _w, sfx, bgm_quirky as BQ
    SR = 44100; dur = TL["end"]; N = int(dur * SR) + SR
    def load(fp):
        with _w.open(fp) as f: sr_ = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(float) / 32768
        return np.interp(np.arange(int(len(x) * SR / sr_)) * sr_ / SR, np.arange(len(x)), x)
    voice = np.zeros(N)
    for tt, du, c, n_, j in SAYS:
        fp = os.path.join(VDIR, "voice", f"s{n_:02d}_{j}.wav")
        if os.path.exists(fp): x = load(fp); i = int(tt * SR); voice[i:i + len(x)] += x[:N - i]
    ev = [(c["t"][0] + .01, "pop") for c in CUTS[1:-1]] + [(CUTS[-1]["t"][0] + 1.2, "chime")]
    fx = sfx.render(sorted(ev), dur + 1, sfx.SR); fx = np.interp(np.arange(N) * sfx.SR / SR, np.arange(len(fx)), fx)[:N] if sfx.SR != SR else np.pad(fx, (0, max(0, N - len(fx))))[:N]
    bgm = BQ.master(BQ.song_a(dur + 1), .8)[:N]; bgm = np.pad(bgm, (0, N - len(bgm)))
    env_ = np.sqrt(np.convolve(voice ** 2, np.ones(int(.2 * SR)) / int(.2 * SR), mode="same")); duck = 1 - .35 * np.clip(env_ / (env_.max() + 1e-9) * 4, 0, 1)
    mix = .95 * voice + .35 * fx + .2 * bgm * duck; mix = mix / (np.abs(mix).max() + 1e-9) * .9
    with _w.open(path, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32000).astype(np.int16).tobytes())

if not ONLY:
    wav = os.path.join(SRC, "nr_audio.wav")
    try: build_audio(wav); aud = ["-i", wav]
    except Exception as e: print("音なし:", e); aud = []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(out, "c%04d.png"), *aud, "-vf", "fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    *(["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-shortest"] if aud else []), OUTMP4], check=True)
print("ok", n)

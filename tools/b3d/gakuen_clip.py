# -*- coding: utf-8 -*-
"""空想「Mリーグ学園」: gakuen3d.py のコマ（f0000.png〜）に、字と音をのせて mp4 にする（2026-12-16 ユーザーの依頼）。
  - 左上: 階のバッジ（1F〜6F・学校の色）と、部屋の名札（「5年1組」「小学5年生」）。部屋が変わるたびに横からすべりこむ
  - 右: エレベーターの階の表示（6F〜1F。今いる階が光る）
  - 右上: 日付「1996.4.23」（最年少が生まれた日）
  - 字幕: 声の句ごとに縁どりの字（役満の動画と同じ）
  - はじめ: 題「空想 Mリーグ学園」 おわり: 「だれが何年生かは画像でチェック」
3Dの動画には選手の名前を出さない（名前は画像の投稿で）。声は gakuen_voice.py（VOICEVOX:白上虎太郎）、BGMは bgm_quirky.py の案A。
実行: NOTO_JP_STATIC=<Noto Sans JP の ttf のフォルダ> python tools/b3d/gakuen_clip.py <コマのフォルダ> <声のフォルダ> <出力.mp4>
  GK_ONLY=10,40 で、そのコマだけ ov/c0010.png … に作る（音と動画は作らない）
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_clip as MC
from make_clip import W, H, font, text_c

SRC, VDIR, OUTMP4 = sys.argv[1], sys.argv[2], sys.argv[3]
TL = json.load(open(os.path.join(SRC, "gk_timeline.json"), encoding="utf-8"))
VO = json.load(open(os.path.join(VDIR, "voice.json"), encoding="utf-8"))
FPS = TL["fps"]; ROOMS = TL["rooms"]; LEAD = TL["lead"]
WHITE = (255, 255, 255); DARK = (12, 20, 22); OR = (231, 86, 32); GR = (23, 112, 131)
LEVEL = {1: ("保育園", (226, 98, 140)), 2: ("小学校", (22, 128, 74)), 3: ("中学校", (66, 97, 170)), 4: ("高校", (123, 75, 168)), 5: ("大学", (200, 110, 30)), 6: ("大学院", (23, 112, 131))}

# 声の句の時刻: 0＝はじめ（0.3秒から）・1〜13＝部屋（着いて LEAD 秒後から）・14＝おわり
def say_times():
    starts = [.3] + [r["t"][0] + LEAD for r in ROOMS] + [TL["outro_t"] + .5]
    out = []
    for n, L in enumerate(VO):
        tt = starts[n]
        for j, (c, du) in enumerate(L):
            out.append((tt, du, c, n, j)); tt += du + .08
    return out
SAYS = say_times()

def ease(k): k = max(0., min(1., k)); return 1 - (1 - k) ** 3

def room_plate(d, t):
    cur = next((i for i, r in enumerate(ROOMS) if r["t"][0] <= t < r["t"][1]), None)
    if cur is None: return
    r = ROOMS[cur]; k = ease((t - r["t"][0]) / .35); lv, col = LEVEL[r["floor"]]
    x = 40 - (1 - k) * 520; y = 70
    # 階のバッジ（丸）
    d.ellipse((x, y, x + 150, y + 150), fill=(*col, 255), outline=(*WHITE, 255), width=7)
    text_c(d, x + 75, y + 62, f'{r["floor"]}F', font(62, 900), (*WHITE, 255))
    text_c(d, x + 75, y + 112, lv, font(28 if len(lv) <= 3 else 24, 900), (*WHITE, 255))
    # 名札（白い板・学校の色のふち）
    nm = r["name"]; lb = r["label"]
    f1 = font(64, 900); f2 = font(32, 800)
    w = max(d.textlength(nm, font=f1), d.textlength(lb, font=f2)) + 60
    d.rounded_rectangle((x + 165, y + 12, x + 165 + w, y + 140), radius=26, fill=(*WHITE, 245), outline=(*col, 255), width=6)
    d.text((x + 195, y + 18), nm, font=f1, fill=(*col, 255))
    d.text((x + 197, y + 94), lb, font=f2, fill=(31, 42, 40, 255))

def elevator(d, t):
    """右はしのエレベーターの表示: 6F〜1F。今の階が学校の色で光る"""
    cur = next((r["floor"] for r in ROOMS if r["t"][0] <= t < r["t"][1]), None)
    x = W - 92; y0 = 330; step = 74
    d.rounded_rectangle((x - 8, y0 - 20, x + 68, y0 + step * 6 - 2), radius=30, fill=(*DARK, 150))
    for i, f in enumerate(range(6, 0, -1)):
        cy = y0 + 18 + i * step; on = f == cur; col = LEVEL[f][1]
        d.ellipse((x + 4, cy - 26, x + 56, cy + 26), fill=(*(col if on else (60, 70, 72)), 255), outline=(*WHITE, 255 if on else 90), width=4 if on else 2)
        text_c(d, x + 30, cy - 2, f"{f}F", font(24, 900), (*WHITE, 255 if on else 150))

def date_chip(d, t):
    tx = "1996.4.23"; ft = font(34, 900); w = d.textlength(tx, font=ft) + 40
    d.rounded_rectangle((W - 40 - w, 76, W - 40, 130), radius=27, fill=(*OR, 240))
    text_c(d, W - 40 - w / 2, 101, tx, ft, (*WHITE, 255))

def title(d, t):
    a = int(255 * min(1, t / .4) * (1 if t < TL["intro"] - .6 else max(0, (TL["intro"] - t) / .6)))
    if a <= 0: return
    k = ease(t / .5)
    d.rounded_rectangle((70, 300 - (1 - k) * 60, W - 70, 660 - (1 - k) * 60), radius=50, fill=(23, 112, 131, int(a * .93)), outline=(*WHITE, a), width=8)
    text_c(d, W / 2, 380 - (1 - k) * 60, "空想", font(54, 900), (255, 230, 150, a))
    text_c(d, W / 2, 480 - (1 - k) * 60, "Mリーグ学園", font(120, 900), (*WHITE, a))
    text_c(d, W / 2, 595 - (1 - k) * 60, "最年少が生まれた日、みんなは何年生？", font(40, 800), (*WHITE, a))

def ending(d, t):
    u = t - TL["outro_t"]
    if u < .6: return
    a = int(255 * min(1, (u - .6) / .5)); k = ease((u - .6) / .5)
    y = 1180 + (1 - k) * 80
    d.rounded_rectangle((90, y, W - 90, y + 300), radius=50, fill=(*WHITE, int(a * .96)), outline=(*OR, a), width=9)
    text_c(d, W / 2, y + 95, "Mリーグ学園", font(96, 900), (*GR, a))
    text_c(d, W / 2, y + 205, "だれが何年生かは 画像でチェック！", font(44, 900), (*OR, a))

SUB_Y = 1600
def outline_sub(d, tx, k):
    ps = MC.ruby_parts(tx); plain = "".join(p for p, r, t in ps)
    size = 70
    while d.textlength(plain, font=font(size, 900)) > W - 90 and size > 40: size -= 2
    sc_ = 1.0 + .08 * max(0, 1 - k / .12); ft = font(int(size * sc_), 900)
    l, t_, r, b = d.textbbox((0, 0), plain, font=ft); x = W / 2 - (r - l) / 2 - l; y = SUB_Y - (b - t_) / 2 - t_
    d.text((x, y), plain, font=ft, fill=(255, 255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0, 255))

def overlay(t, ov):
    d = ImageDraw.Draw(ov)
    if t < TL["intro"]: title(d, t)
    else:
        room_plate(d, t); elevator(d, t); date_chip(d, t)
    if t >= TL["outro_t"]: ending(d, t)
    cur = next(((c, t - tt) for tt, du, c, n, j in SAYS if tt <= t < tt + du + .25), None)
    if cur: outline_sub(d, cur[0], cur[1])
    text_c(d, W / 2, 1850, "majasco.jp", font(34, 800), (255, 255, 255, 170))

out = os.path.join(SRC, "ov"); os.makedirs(out, exist_ok=True)
ONLY = {int(x) for x in os.environ.get("GK_ONLY", "").split(",") if x}
nf = int(math.ceil(TL["end"] * FPS)); n = 0
for f in range(nf):
    fp = os.path.join(SRC, f"f{f:04d}.png")
    if not os.path.exists(fp) or (ONLY and f not in ONLY): continue
    im = Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); overlay(f / FPS, ov); im.alpha_composite(ov)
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
    ev = []; prev = None
    for r in ROOMS:
        ev.append((r["t"][0] + .02, "chime" if prev is not None and r["floor"] != prev else "pop")); prev = r["floor"]
    ev.append((TL["outro_t"] + .6, "chime"))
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

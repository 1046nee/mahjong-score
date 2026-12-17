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
from PIL import Image, ImageDraw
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

def room_plate(d, p, t):
    """中: 左上に場所のバッジと部屋の名札"""
    k = ease((t - p["t"][0]) / .35); col = PCOL[p["place"]]; x = 40 - (1 - k) * 560; y = 70
    lv = p["place"]
    d.ellipse((x, y, x + 150, y + 150), fill=(*col, 255), outline=(*WHITE, 255), width=7)
    text_c(d, x + 75, y + 75, lv, font(40 if len(lv) <= 2 else 32 if len(lv) == 3 else 27, 900), (*WHITE, 255))
    nm = p["room"]; lb = p["label"]; f1 = font(60, 900); f2 = font(30, 800)
    w = max(d.textlength(nm, font=f1), d.textlength(lb, font=f2)) + 60
    d.rounded_rectangle((x + 165, y + 10, x + 165 + w, y + 142), radius=26, fill=(*WHITE, 245), outline=(*col, 255), width=6)
    d.text((x + 195, y + 18), nm, font=f1, fill=(*col, 255)); d.text((x + 197, y + 94), lb, font=f2, fill=(31, 42, 40, 255))

def stage_rail(d, t, p):
    """右はし: 産院→大学院の道のり（今の場所が光る）"""
    cur = p.get("place"); x = W - 96; y0 = 300; step = 78
    d.rounded_rectangle((x - 10, y0 - 22, x + 72, y0 + step * len(STAGES) - 10), radius=30, fill=(*DARK, 140))
    for i, st in enumerate(STAGES):
        cy = y0 + 18 + i * step; on = st == cur; col = PCOL[st]
        d.ellipse((x + 2, cy - 30, x + 62, cy + 30), fill=(*(col if on else (60, 70, 72)), 255), outline=(*WHITE, 255 if on else 80), width=4 if on else 2)
        lab = {"産院": "産", "保育園": "保", "小学校": "小", "中学校": "中", "高校": "高", "大学": "大", "大学院": "院"}[st]
        text_c(d, x + 32, cy - 2, lab, font(30, 900), (*WHITE, 255 if on else 140))

def name_tags(d, f):
    """選手の名札（名前と「学年・年齢」）。gakuen3d.py が書く位置（座る人は前の机のふち・立つ人は腰の前）に札の上の辺を合わせる。
    人から動かさない（ずらさない・画面の中へ寄せない）。頭の上に出さないので、うしろの人の顔をかくさない（2026-12-16 ユーザーの指摘）"""
    tags = TAGS.get(str(f), [])
    p = cur_plan(f / FPS); col = PCOL.get(p.get("place"), GR)
    # となりの札と重ならない大きさにそろえる（その コマの札は全部同じ大きさ。人の間がつまると小さく）
    f1_, f2_ = font(38, 900), font(24, 900); ws = {}
    for nm, gl, x, y, z in tags: ws[nm] = max(d.textlength(nm, font=f1_), d.textlength(gl, font=f2_) + 20) + 30
    sf = 1.0; st = sorted(tags, key=lambda r: r[2])
    for i in range(len(st)):
        for j in range(i + 1, len(st)):
            a_, b_ = st[i], st[j]
            if abs(a_[3] - b_[3]) * H > 90: continue
            need = (ws[a_[0]] + ws[b_[0]]) / 2 + 10
            sf = min(sf, abs(b_[2] - a_[2]) * W / need)
    sf = max(.55, sf)
    for nm, gl, x, y, z in sorted(tags, key=lambda r: -r[4]):      # 遠い人から描く（近い人の札が上）
        s = sf
        f1 = font(int(38 * s), 900); f2 = font(int(24 * s), 900)
        w1 = d.textlength(nm, font=f1); w2 = d.textlength(gl, font=f2); w = max(w1, w2 + 20 * s) + 30 * s; h = 84 * s
        cx = x * W; top = y * H + 12 * s
        d.polygon([(cx - 9 * s, top + 1), (cx + 9 * s, top + 1), (cx, top - 12 * s)], fill=(*col, 255))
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

out = os.path.join(SRC, "ov"); os.makedirs(out, exist_ok=True)
ONLY = {int(x) for x in os.environ.get("GK_ONLY", "").split(",") if x}
nf = int(math.ceil(TL["end"] * FPS)); n = 0
for f in range(nf):
    fp = os.path.join(SRC, f"f{f:04d}.png")
    if not os.path.exists(fp) or (ONLY and f not in ONLY): continue
    im = Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS)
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
    for p in PLAN[1:]: ev.append((p["t"][0] + .02, "whoosh" if p["kind"] == "ext" else "chime" if p["kind"] == "outro" else "pop"))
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

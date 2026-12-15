# -*- coding: utf-8 -*-
"""「役満の作り方」: scene.py --scene yakuman --anim のコマ（f0000.png〜）に、今までの3D動画と同じ部品
（make_clip.py の字・字幕の帯・読みがな・オレンジの札）で、次のものをのせて mp4 にする（2026-12-14 ユーザーの指定）:
  - 上の帯: 4人の点数と順位（順位の色・メダル）。最後のツモで点数が動き、順位が入れかわる
  - 役の説明の板: 後ろが透けた黒い板に3Dの牌（assets/tiles3d/*.webp）を並べる。奥の人にかぶせる
  - テンパイのたびに「今アガると◯点 → ◯着」の札・見逃すと赤い×
  - 最後の役名（ダブル役満）と「※ダブル役満ありのルールの場合」
入り・締めの決まった場面は無し（ショート動画のテンポ）。声は VOICEVOX:白上虎太郎（yakuman_voice.py が OUT/voice に作る）・BGMは自作の案A（bgm_quirky.py）・効果音。字幕は縁どりの字（帯なし）。
実行: NOTO_JP_STATIC=<Noto Sans JP の ttf のフォルダ> python tools/b3d/yakuman_clip.py <コマのフォルダ> <出力.mp4>
  YK_ONLY=10,40 で、そのコマだけ ov/c0010.png … に作る（音と動画は作らない）
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageColor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_clip as MC
from make_clip import W, H, font, text_c, fit, ORANGE, INK
from yakuman_eps import EPISODES, BOARDS, SEAT_NAME

SRC, OUTMP4 = sys.argv[1], sys.argv[2]
TL = json.load(open(os.path.join(SRC, "timeline.json"), encoding="utf-8"))
FPS = TL["fps"]; EP = TL["ep"]; E = EPISODES[EP]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RED, GOLD, SILVER, BRONZE = (201, 47, 66), (212, 160, 23), (110, 140, 168), (180, 192, 189)
RANKC = {1: GOLD, 2: SILVER, 3: (128, 142, 139), 4: RED}      # 3着は #B4C0BD だと白い字が読めないので少し濃く      # 着順の色（1着 金・2着 銀・3着 灰・ラス 赤）
DARK = (12, 20, 22); OR = (231, 86, 32); GR = (23, 112, 131)
WHITE = (255, 255, 255)
WIN = next((b for b in TL["beats"] if b.get("win")), None)
S0 = {int(k): v for k, v in E["scores"].items()}
S1 = dict(S0)
if WIN:
    S1[0] += 2 * E["win"]["ko"] + E["win"]["oya"]
    for s in (1, 2, 3): S1[s] -= E["win"]["oya"] if s == E["dealer"] else E["win"]["ko"]
def ranks(S): return {s: 1 + sum(1 for o in S if S[o] > S[s] or (S[o] == S[s] and o < s)) for s in S}
R0, R1 = ranks(S0), ranks(S1)
# 札: 直前の card を xcard で×にする
last = None
for b in TL["beats"]:
    if b.get("card"): last = b["card"]
    elif b.get("xcard"): b["_x"] = last

_tiles = {}
def tile_img(code, h):
    k = (code, h)
    if k not in _tiles:
        im = Image.open(os.path.join(ROOT, "assets", "tiles3d", code + ".webp")).convert("RGBA")
        _tiles[k] = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    return _tiles[k]

def pill(d, cx, cy, tx, size, bg, a=255, outline=True):
    ft = font(size, 900); w = d.textlength(tx, font=ft) + size * 1.4; h = round(size * 1.62)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=h // 2, fill=(*bg, a), outline=(255, 255, 255, a) if outline else None, width=5 if outline else 0)
    text_c(d, cx, cy - 2, tx, ft, (255, 255, 255, a))
    return w

def chip(d, x, y, w, s, pts, rk, a=255, delta=None, big=False):
    """1人分の点数の札: 順位の丸（色）＋ 席の名前 ＋ 点数"""
    h = 112 if big else 84
    me = s == 0
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=(255, 255, 255, int(a * .96)), outline=(*(OR if me else RANKC[rk]), a), width=7 if me else 5)
    r = h // 2 - 10; cx, cy = x + h // 2, y + h // 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*RANKC[rk], a))
    text_c(d, cx, cy - 2, f"{rk}", font(int(r * 1.15), 900), (255, 255, 255, a))
    nm = SEAT_NAME[s] + ("（親）" if s == E["dealer"] else "")
    fs = 40 if big else 28
    d.text((x + h + 4, cy - fs * .68), nm, font=font(fs, 900), fill=(*(OR if me else GR), a))
    pt = f"{pts:,}"
    pf = font(52 if big else 34, 900); pw = d.textlength(pt, font=pf)
    if big:
        d.text((x + w - pw - 36, cy - 38), pt, font=pf, fill=(*ImageColor.getrgb(INK), a))
        if delta:      # 動いた点数は点数の左に（下に置くと札からはみ出した）
            dt = f"{delta:+,}"; df = font(34, 900)
            d.text((x + w - pw - 36 - 30 - d.textlength(dt, font=df), cy - 26), dt, font=df, fill=(*(GR if delta > 0 else RED), a))
    else:
        d.text((x + w - pw - 26, cy - 24), pt, font=pf, fill=(*ImageColor.getrgb(INK), a))

def score_bar(d, t):
    """上の帯: 題と、4人の点数（順位の順に左から）"""
    d.rounded_rectangle((30, 46, W - 30, 312), radius=44, fill=(*DARK, 200))
    pill(d, W / 2, 104, f"役満の作り方 #{EP}", 38, OR, outline=False)
    order = sorted(S0, key=lambda s: R0[s])
    cw = (W - 60 - 40 - 3 * 12) / 2; ch = 84
    for n, s in enumerate(order):      # 2列×2段
        x = 50 + (n % 2) * (cw + 12); y = 150 + (n // 2) * (ch + 12)
        chip(d, x, y, cw, s, S0[s], R0[s])

def board(d, ov, bid, lt, dur):
    """役の説明の板（後ろが透けた黒・奥の人にかぶせる）"""
    B = BOARDS[bid]
    a = min(1, lt / .3, max(0, (dur - lt) / .3)); A = int(255 * a)
    if A <= 0: return
    y0 = 340; rows = B["rows"]; th = 120 if len(rows) == 1 else 96
    PH = 230 + len(rows) * (th + 30) + 10
    d.rounded_rectangle((30, y0, W - 30, y0 + PH), radius=44, fill=(0, 0, 0, int(150 * a)))
    nm_f = fit(d, B["name"], 84, 560)
    d.text((70, y0 + 26), B["name"], font=nm_f, fill=(255, 255, 255, A))
    nw = d.textlength(B["name"], font=nm_f)
    if B.get("yomi"): d.text((70 + nw + 20, y0 + 66), B["yomi"], font=font(30, 800), fill=(200, 225, 220, A))
    hw = d.textlength(B["han"], font=font(36, 900)) + 56
    d.rounded_rectangle((W - 70 - hw, y0 + 36, W - 70, y0 + 36 + 62), radius=31, fill=(*OR, A))
    text_c(d, W - 70 - hw / 2, y0 + 36 + 29, B["han"], font(36, 900), (255, 255, 255, A))
    lf = fit(d, B["lead"], 44, W - 140, 900)
    d.text((70, y0 + 138), B["lead"], font=lf, fill=(255, 226, 120, A))
    for ri, row in enumerate(rows):
        yy = y0 + 222 + ri * (th + 30)
        lab = (B.get("row_labels") or [""] * len(rows))[ri]
        x_start = 70
        if lab:
            d.text((70, yy + th / 2 - 22), lab, font=font(34, 900), fill=(255, 255, 255, A)); x_start = 70 + d.textlength(lab, font=font(34, 900)) + 24
        gap = 18; codes = [c for c in row if c != "|"]; gaps = row.count("|")
        tw_ = tile_img(codes[0], th).width
        avail = W - 70 - x_start
        sc_ = min(1.0, avail / (len(codes) * (tw_ + 2) + gaps * gap))
        h_ = int(th * sc_); x = x_start
        for c in row:
            if c == "|": x += gap * sc_; continue
            im = tile_img(c, h_)
            if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
            ov.alpha_composite(im, (int(x), int(yy + (th - h_) / 2))); x += im.width + 2

def agari_card(d, c, lt, no):
    """「今アガると◯点 → ◯着」。次の場面では赤い×と「アガらない」"""
    y0 = 1170; PW = 820; PH = 236; x0 = (W - PW) / 2
    k = 1 if no else min(1, lt / .3); sc_ = 1 if no else MC._ease_pop(k); A = int(255 * k)
    d.rounded_rectangle((x0, y0, x0 + PW, y0 + PH), radius=40, fill=(236, 236, 232, A) if no else (255, 248, 230, A), outline=(*GOLD, A), width=7)
    text_c(d, W / 2, y0 + 44, c[0], font(36, 900), (138, 106, 0, A))
    text_c(d, W / 2, y0 + 112, c[1], fit(d, c[1], int(70 * sc_), PW - 60), (120, 120, 120, A) if no else (*ImageColor.getrgb(INK), A))
    if len(c) > 2:
        rk = 4 if "4着" in c[2] else 3 if "3着" in c[2] else 2 if "2着" in c[2] else 1
        pill(d, W / 2, y0 + 192, "→ " + c[2], 38, RANKC[rk], a=A, outline=False)
    if no:
        kx = min(1, lt / .25)
        for sg in (1, -1):
            xa, ya = W / 2 - PW * .55, y0 + PH / 2 - sg * PH * .65
            xb, yb = W / 2 + PW * .55, y0 + PH / 2 + sg * PH * .65
            d.line((xa, ya, xa + (xb - xa) * kx, ya + (yb - ya) * kx), fill=(*RED, 255), width=22)
        if lt > .2: pill(d, W / 2 + PW / 2 - 120, y0 + PH + 18, "アガらない", 40, RED)

def win_overlay(d, ov, lt, dur):
    """ツモ → 役名 → 点数が動いて、順位が入れかわる"""
    name, yomi, han = E["final"]
    k = min(1, lt / .45); A = int(255 * k); s_ = 1.4 - .4 * (1 - (1 - k) ** 3)
    y0 = 80
    d.rounded_rectangle((40, y0, W - 40, y0 + 330), radius=52, fill=(*DARK, int(215 * k)))
    pill(d, W / 2, y0 + 66, han, 50, RED, a=A)
    text_c(d, W / 2, y0 + 190, name, fit(d, name, int(112 * s_), W - 140), (255, 226, 120, A), (60, 30, 0, A), 6)
    text_c(d, W / 2, y0 + 285, yomi, font(32, 800), (220, 235, 232, A))
    # 4人の点数: 1.4秒から点数が動き、3.0秒から並びが入れかわる
    u = min(1, max(0, (lt - 1.4) / 1.3)); v = min(1, max(0, (lt - 3.0) / .8)); v = v * v * (3 - 2 * v)
    if lt < 1.0: return
    a2 = int(255 * min(1, (lt - 1.0) / .3))
    py = 470; RH = 132
    d.rounded_rectangle((60, py - 20, W - 60, py + 4 * RH + 6), radius=44, fill=(*DARK, int(a2 * .8)))
    for s in (0, 1, 2, 3):
        pts = round((S0[s] + (S1[s] - S0[s]) * u) / 100) * 100
        rk = R1[s] if v >= .5 else R0[s]
        y = py + ((R0[s] - 1) + ((R1[s] - 1) - (R0[s] - 1)) * v) * RH
        chip(d, 90, y, W - 180, s, pts, rk, a=a2, delta=(S1[s] - S0[s]) if u >= 1 else None, big=True)
    if E.get("note") and lt > 3.6: text_c(d, W / 2, py + 4 * RH + 50, E["note"], font(32, 800), (255, 255, 255, 235), (0, 0, 0, 200), 5)

def outline_sub(d, tx, k):
    """縁どりの字幕（白い太字＋黒い太い縁・読みがなも縁どり）。出るとき少しだけ大きく"""
    ps = MC.ruby_parts(tx); plain = "".join(p for p, r, t in ps)
    size = 70
    while d.textlength(plain, font=font(size, 900)) > W - 90 and size > 40: size -= 2
    sc_ = 1.0 + .08 * max(0, 1 - k / .12); ft = font(int(size * sc_), 900)
    l, t_, r, b = d.textbbox((0, 0), plain, font=ft); x = W / 2 - (r - l) / 2 - l; y = SUB_Y - (b - t_) / 2 - t_
    for p, rd, _ in ps:
        d.text((x, y), p, font=ft, fill=(255, 255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0, 255)); w = d.textlength(p, font=ft)
        if rd:
            rf = font(26, 900); rw = d.textlength(rd, font=rf)
            if rw > w + 10: rf = font(max(16, int(26 * (w + 10) / rw)), 900); rw = d.textlength(rd, font=rf)
            bb = d.textbbox((x, y), p, font=ft)
            d.text((x + w / 2 - rw / 2, bb[1] - 40), rd, font=rf, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255))
        x += w
SUB_Y = 1565

def overlay(t, ov):
    d = ImageDraw.Draw(ov)
    if WIN and t >= WIN["t"][0]:
        win_overlay(d, ov, t - WIN["t"][0], WIN["t"][1] - WIN["t"][0])
    else:
        score_bar(d, t)
        for a, b, bid in TL["boards"]:
            if a <= t < b: board(d, ov, bid, t - a, b - a)
        for bt in TL["beats"]:
            a, b = bt["t"]
            if a <= t < b:
                c = bt.get("card") or bt.get("_x")
                if c: agari_card(d, c, t - a, not bt.get("card"))
    # 字幕: 声の句（1秒前後）ごとに、縁どりの字（参考動画と同じ。帯は敷かない）
    cur = None
    for sy in TL["says"]:
        tt = sy["t"]
        for c, du in sy["chunks"]:
            if tt <= t < tt + du + .25: cur = (c, t - tt)
            tt += du + .08
    if cur: outline_sub(d, cur[0], cur[1])
    text_c(d, W / 2, 1840, "majasco.jp", font(34, 800), (255, 255, 255, 170))

out = os.path.join(SRC, "ov"); os.makedirs(out, exist_ok=True)
ONLY = {int(x) for x in os.environ.get("YK_ONLY", "").split(",") if x}
nf = int(math.ceil(TL["end"] * FPS)); n = 0
for f in range(nf):
    fp = os.path.join(SRC, f"f{f:04d}.png")
    if not os.path.exists(fp) or (ONLY and f not in ONLY): continue
    im = Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); overlay(f / FPS, ov); im.alpha_composite(ov)
    im.convert("RGB").save(os.path.join(out, f"c{f:04d}.png")); n += 1

def build_audio(path):
    """声（VOICEVOX:白上虎太郎・句ごと）＋ BGM 案A（bgm_quirky.py・自作）＋ 細かい効果音（参考動画のように、画面で何か起きるたびに1つ）"""
    import numpy as np, wave as _w, sfx, bgm_quirky as BQ
    SR = 44100; dur = TL["end"]; N = int(dur * SR) + SR
    def load(fp):
        with _w.open(fp) as f: sr_ = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(float) / 32768
        return np.interp(np.arange(int(len(x) * SR / sr_)) * sr_ / SR, np.arange(len(x)), x)
    voice = np.zeros(N); n = 0
    for sy in TL["says"]:
        tt = sy["t"]
        for j, (c, du) in enumerate(sy["chunks"]):
            fp = os.path.join(SRC, "voice", f"s{n:02d}_{j}.wav")
            if os.path.exists(fp):
                x = load(fp); i = int(tt * SR); voice[i:i + len(x)] += x[:N - i]
            tt += du + .08
        n += 1
    ev = []
    for a in TL["acts"]:
        t = a["t"]
        if a["kind"] == "o": ev += [(t + .26, "tap"), (t + .52, "clack")]
        elif a["kind"] == "me": ev += [(t + .4, "tap")] + ([(t + .9, "clack")] if a.get("cut") else [])
        elif a["kind"] == "cut": ev.append((t + .3, "clack"))
        else: ev += [(t + .45, "clack2")]
    for a, b, bid in TL["boards"]: ev.append((a + .05, "pop"))
    for bt in TL["beats"]:
        if bt.get("card") or bt.get("_x"): ev.append((bt["t"][0] + .05, "pop"))
        if bt.get("win"): ev += [(bt["t"][0] + .3, "slap"), (bt["t"][0] + .5, "chime")] + [(bt["t"][0] + 1.4 + j * .11, "tick") for j in range(12)] + [(bt["t"][0] + 3.0, "chime")]
    fx = sfx.render(sorted(ev), dur + 1, sfx.SR); fx = np.interp(np.arange(N) * sfx.SR / SR, np.arange(len(fx)), fx)[:N] if sfx.SR != SR else np.pad(fx, (0, max(0, N - len(fx))))[:N]
    bgm = BQ.master(BQ.song_a(dur + 1), .8)[:N]; bgm = np.pad(bgm, (0, N - len(bgm)))
    # 声のあいだはBGMを少し下げる（参考動画も声の下でずっと鳴っている。下げすぎない）
    env_ = np.sqrt(np.convolve(voice ** 2, np.ones(int(.2 * SR)) / int(.2 * SR), mode="same")); duck = 1 - .35 * np.clip(env_ / (env_.max() + 1e-9) * 4, 0, 1)
    mix = .95 * voice + .55 * fx + .2 * bgm * duck
    mix = mix / (np.abs(mix).max() + 1e-9) * .9
    y = (mix * 32000).astype(np.int16)
    with _w.open(path, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(y.tobytes())

if not ONLY and "--noenc" not in sys.argv:
    wav = os.path.join(SRC, "yk_audio.wav")
    try: build_audio(wav); aud = ["-i", wav]
    except Exception as e: print("音なし:", e); aud = []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(out, "c%04d.png"), *aud, "-vf", "fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    *(["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-shortest"] if aud else []), OUTMP4], check=True)      # 音の大きさはショート動画の -14 LUFS にそろえる
print("ok", n)

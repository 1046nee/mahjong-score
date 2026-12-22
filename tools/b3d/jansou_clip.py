# -*- coding: utf-8 -*-
"""「雀荘の仕組み」（jansou3d.py のコマ）に、字と音をのせて mp4 にする。
  NOTO_JP_STATIC=<フォント> python tools/b3d/jansou_clip.py <コマのフォルダ> <声のフォルダ> <sim.npz> <出力.mp4> [コマの間隔。30コマ毎秒の何コマおきに描いたか。既定1]
字: 1文1カットの字幕・題・部品の名前（3Dの場所に引き出し線でつく）・おわり
音: 声（VOICEVOX:青山龍星）・曲（Mixkit＝表記なしで使える。ファイルはリポジトリに入れない）・牌の音は**物理計算でぶつかった瞬間**に鳴らす（カメラが機械の中にいるときは近く明るく、外では遠くこもる）
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_clip as MC, sfx, soundkit as SK
from make_clip import W, H, font, text_c
SRC, VDIR, SIM, OUTMP4 = sys.argv[1:5]; STEP = int(sys.argv[5]) if len(sys.argv) > 5 else 1
TL = json.load(open(os.path.join(SRC, "timeline.json"), encoding="utf-8")); VO = json.load(open(os.path.join(VDIR, "voice.json"), encoding="utf-8")); AN = json.load(open(os.path.join(SRC, "anch.json")))
FPS = TL["fps"]; CUTS = TL["cuts"]; EV = TL["ev"]; K = {c["key"]: c["t"] for c in CUTS}; NF = int(math.ceil(TL["end"] * FPS))
WHITE = (255, 255, 255); GR = (23, 112, 131); OR = (231, 86, 32); YE = (255, 228, 90); INK = (31, 42, 40); RED = (201, 47, 66); GN = (30, 150, 100)
SAYS = []
for n, L in enumerate(VO):
    tt = CUTS[n]["t"][0] + CUTS[n]["lead"]
    for j, (c, d) in enumerate(L): SAYS.append((tt, d, c, n, j)); tt += d + .08
def say_t(key, j=0): n = [c["key"] for c in CUTS].index(key); return next(s[0] for s in SAYS if s[3] == n and s[4] == j)
def ease(k): k = max(0., min(1., k)); return 1 - (1 - k) ** 3
def fade(t, a, b, r=.25): return max(0., min(1., (t - a) / r, (b - t) / r))
def anch(f, k):
    a = AN.get(str(f), {}).get(k); return (a[0] * W, a[1] * H) if a else None
def label(d, f, t, key, tx, a, b, dx, dy, col=GR, size=52, sub=None):
    """部品の名前: 3Dの場所の点 → 引き出し線 → 札"""
    k = fade(t, a, b)
    p = anch(f, key)
    if k <= 0 or not p: return
    e = ease((t - a) / .35); al = int(255 * k); x, y = p; ft = font(size, 900); w = d.textlength(tx, font=ft) + 56; h = size + 40
    cx = max(w / 2 + 40, min(W - w / 2 - 40, x + dx)); cy = max(220, min(1380, y + dy)); ex, ey = x + (cx - x) * e, y + (cy - y) * e
    d.line((x, y, ex, ey), fill=(*WHITE, al), width=6); d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(*col, al), outline=(*WHITE, al), width=5)
    if e < .6: return
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=22, fill=(*col, int(al * .95)), outline=(*WHITE, al), width=5); text_c(d, cx, cy, tx, ft, (*WHITE, al))
def word(d, t, a, b, tx, sub, col):
    """上に大きく出す言葉（フリー・セット）"""
    k = fade(t, a, b)
    if k <= 0: return
    al = int(255 * k); y = 330 - (1 - ease((t - a) / .3)) * 50; w = max(d.textlength(tx, font=font(130, 900)), d.textlength(sub, font=font(46, 900))) + 110
    d.rounded_rectangle((W / 2 - w / 2, y - 140, W / 2 + w / 2, y + 145), radius=40, fill=(*col, int(al * .94)), outline=(*WHITE, al), width=8); text_c(d, W / 2, y - 40, tx, font(130, 900), (*WHITE, al)); text_c(d, W / 2, y + 90, sub, font(46, 900), (*WHITE, al))
def subtitle(d, t):
    s = next(((c, t - a) for a, du, c, n, j in SAYS if a <= t < a + du + .12), None)
    if not s: return
    tx, u = s; tx = tx.rstrip("、。"); size = 74
    while d.textlength(tx, font=font(size, 900)) > W - 110: size -= 2
    ft = font(int(size * (1 + .06 * max(0, 1 - u / .12))), 900); l, tp, r, b = d.textbbox((0, 0), tx, font=ft); d.text((W / 2 - (r - l) / 2 - l, 1500 - (b - tp) / 2 - tp), tx, font=ft, fill=(*WHITE, 255), stroke_width=11, stroke_fill=(10, 16, 22, 255))
def overlay(d, t, f):
    a, b = K["title"]; k = fade(t, a + 1.0, b + .2, .3)
    if k > 0:
        al = int(255 * k); y = 330 - (1 - ease((t - a - 1.0) / .4)) * 60
        d.rounded_rectangle((90, y - 150, W - 90, y + 170), radius=44, fill=(*GR, int(al * .94)), outline=(*WHITE, al), width=8); text_c(d, W / 2, y - 80, "店の中から、卓の中まで", font(48, 900), (*YE, al)); text_c(d, W / 2, y + 45, "雀荘の仕組み", font(134, 900), (*WHITE, al))
    label(d, f, t, "under", "次に使う牌", .9, K["hook"][1] - .1, 230, 330, OR)
    word(d, t, say_t("free", 2) - .05, K["free"][1] + .1, "フリー", "その場の人と打つ", GR)
    label(d, f, t, "clerk", "店員", K["member"][0] + .9, K["member"][1] + .1, -10, -190, OR)
    word(d, t, say_t("set", 2) - .05, K["set"][1] + .1, "セット", "4人で卓を借りる", GR)
    label(d, f, t, "drumA", "ドラム", say_t("drum", 0) + .3, K["drum"][1] - .1, 210, -560)
    label(d, f, t, "mag1", "磁石", say_t("magnet", 1), K["magnet"][1] - .05, 250, 380, OR)
    label(d, f, t, "wheel", "吸い込み口", say_t("suck", 0) + .25, K["suck"][1] - .2, 230, -520)
    label(d, f, t, "mid2", "真ん中の線", say_t("flip", 0) + .75, K["flip"][1], 60, -430, (150, 120, 10), 46); label(d, f, t, "mag2", "磁石", say_t("flip", 1), K["flip"][1], 60, 420, OR, 46)
    label(d, f, t, "mid3", "逆さま", say_t("reject", 0) + .2, EV["reject"] + .1, 0, -420, RED); k = fade(t, K["flip"][0] + .3, K["reject"][1] - .1)
    if k > 0: text_c(d, W / 2, 1625, "※この見分け方をする機種の場合", font(34, 800), (*WHITE, int(220 * k)))
    label(d, f, t, "wallA", "17枚 × 2段", say_t("stack", 1), K["stack"][1] - .1, 60, 420, GN)
    label(d, f, t, "topset", "今の局の牌", say_t("two", 0) + .1, K["two"][1] - .1, -260, -330, OR, 50); label(d, f, t, "lowset", "次の局の牌", K["wait"][0] + 1.35, K["two"][1] - .1, 250, 420, GN, 50)
    a = K["outro"][1] - 2.5; k = fade(t, a, K["outro"][1] + 1, .35)
    if k > 0:
        al = int(255 * k); y = 420 + (1 - ease((t - a) / .4)) * 50; d.rounded_rectangle((90, y - 150, W - 90, y + 150), radius=44, fill=(*WHITE, int(al * .96)), outline=(*OR, al), width=9); text_c(d, W / 2, y - 62, "打ったあとの、スコアの記録は", font(50, 900), (*GR, al)); text_c(d, W / 2, y + 48, "まじゃすこ", font(112, 900), (*OR, al))
    text_c(d, W / 2, 1850, "majasco.jp", font(36, 800), (*WHITE, 190))
_AS = {}
def asset(p, w):
    if (p, w) not in _AS: im = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", p)).convert("RGBA"); _AS[(p, w)] = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    return _AS[(p, w)]
def fun(ov, t):
    """締め: アプリの中にある立体のメダルと牌が、回りながら出てくる（可愛さを前に出す。2026-12-22 ユーザーの指定）"""
    a = K["outro"][1] - 2.3
    for i, (p, x, y, w) in enumerate((("medal/m2.webp", 250, 700, 190), ("medal/m1.webp", 540, 670, 250), ("medal/m3.webp", 830, 700, 190), ("tiles3d/z7.webp", 130, 930, 150), ("tiles3d/p1.webp", 950, 930, 150))):
        u = t - a - i * .09
        if u <= 0: continue
        e = ease(u / .45); pop_ = e * (1 + .22 * math.sin(min(1, u / .45) * math.pi)); c = math.cos(math.pi * 4 * max(0, 1 - u / 1.1) ** 2); im = asset(p, w); ww = max(4, int(w * pop_ * abs(c))); hh = max(4, int(im.height * pop_)); im = im.resize((ww, hh), Image.BILINEAR); ov.alpha_composite(im, (int(x - ww / 2), int(y - hh / 2 + 10 * math.sin(t * 3 + i))))
def audio(path):
    SR = SK.SR; N = int(TL["end"] * SR); voice = np.zeros(N)
    for a, du, c, n, j in SAYS:
        x = SK.decode(os.path.join(VDIR, "voice", f"s{n:02d}_{j}.wav"), SR); i = int(a * SR); voice[i:i + len(x)] += x[:N - i]
    voice *= .9 / (np.abs(voice).max() + 1e-9); S = np.load(SIM); P = S["pos"].astype(float); fps = 30
    acc = np.linalg.norm(np.diff(P, 2, axis=0), axis=2) * fps      # 速さの変わり方（m/s）＝ぶつかった強さ
    acc[:, np.abs(P[1:-1, :, 2]).max(0) > 2] = 0
    def up(x, sr): m = int(len(x) * SR / sr); return np.interp(np.arange(m) * sr / SR, np.arange(len(x)), x)
    BANK = [up(sfx.clack(.9, p, s, .16), sfx.SR) for p, s in ((.92, 3), (1.0, 7), (1.08, 11), (1.16, 5), (.86, 9))]; hits = np.zeros(N); rng = np.random.default_rng(5)
    def rattle(t0, t1, f0, sp, gain, cap):
        """動画の t0〜t1 秒に、計算の f0 コマ目から sp 倍の速さで鳴らす。1コマに cap 個まで（強い順）"""
        for f in range(int(f0), min(len(acc) - 1, int(f0 + (t1 - t0) * fps * sp))):
            a = acc[f]; o = np.argsort(-a)[:cap]
            for i in o:
                if a[i] < .28: break
                t = t0 + (f - f0 + rng.random()) / fps / sp; q = int(t * SR); x = BANK[int(rng.integers(5))] * min(1, a[i] / 1.6) * gain
                if 0 <= q < N: hits[q:q + len(x)] += x[:N - q]
    def low(x, n): return np.convolve(x, np.ones(n) / n, "same")
    rattle(0, K["title"][0] + 1.0, 330, 1, .10, 3); far = low(hits, 9); hits[:] = 0      # 外から聞くと、こもった音
    rattle(EV["drop"], K["drum"][1], 0, 1, .34, 5); rattle(K["drum"][1], K["stack"][1], (K["drum"][1] - EV["drop"]) * fps, 1, .10, 2); near = hits.copy(); hits[:] = 0
    rattle(EV["rb"], K["outro"][0] + .5, 0, 1.75, .26, 4); rattle(K["outro"][0] + .5, TL["end"] - .8, 200, 1, .06, 2); fx = far + near + hits; fx = fx / max(1, np.abs(fx).max() / .8)
    cues = []; ck = up(sfx.clack(.9, 1.0), sfx.SR)
    for n, p in enumerate(EV["picks"]):      # 山に1枚ずつそろう音（速いところは間引く）
        if n % (1 if p < K["stack"][0] else 6) == 0 and p + .75 < K["stack"][1]: cues.append((p + (1.3 if p < K["stack"][0] else .65), ck, -26, "onset"))
    try: cues.append((EV["btn"], SK.decode(SK.fetch("mixkit-2579"), SR), -10, "onset"))
    except Exception as e: print("ボタンの音なし", e)
    cues.append((EV["up"] + .78, ck, -8, "onset")); bed = None
    try: bed = (SK.decode(SK.fetch(os.environ.get("JS_BGM", "mixkit-silver-lining-1191")), SR), float(os.environ.get("JS_BGM_AT", "0")), 0.0)
    except Exception as e: print("曲なし", e)
    y = SK.mix(TL["end"], voice, bed, cues, [(EV["up"], .3)], bed_db=-17); y = y + fx[:len(y)]; y[-int(.4 * SR):] *= np.linspace(1, 0, int(.4 * SR)); SK.write_wav(path, y / (np.abs(y).max() + 1e-9) * .9, SR)
if __name__ == "__main__":
    out = os.path.join(SRC, "ov"); os.makedirs(out, exist_ok=True); ONLY = {int(x) for x in os.environ.get("GK_ONLY", "").split(",") if x}; n = 0
    wav = os.path.join(SRC, "audio.wav")
    if not ONLY: audio(wav)
    ff = None if ONLY else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS / STEP), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast",
                                             "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTMP4], stdin=subprocess.PIPE)
    for f in range(0, NF, STEP):
        if ONLY and f not in ONLY: continue
        fp = os.path.join(SRC, f"f{f:04d}.png")
        if not os.path.exists(fp): sys.exit(f"コマが無い: {f}")
        im = Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); overlay(d, f / FPS, f); subtitle(d, f / FPS); fun(ov, f / FPS); im.alpha_composite(ov); n += 1
        if ONLY: im.convert("RGB").save(os.path.join(out, f"c{f:04d}.png"))
        else: ff.stdin.write(im.convert("RGB").tobytes())
    if ff: ff.stdin.close(); assert ff.wait() == 0
    print("ok", n)

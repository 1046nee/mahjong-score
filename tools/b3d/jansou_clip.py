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
from make_clip import W, H, text_c
from PIL import ImageFont
_F = {}
def font(size, wt=900):
    """丸い太い字（M PLUS Rounded 1c・OFL。docs/design-basics.md）。ROUND_FONT＝800・900 の ttf が入ったフォルダ（npm の @expo-google-fonts/m-plus-rounded-1c）"""
    k = (int(size), "900Black" if wt >= 900 else "800ExtraBold")
    if k not in _F: _F[k] = ImageFont.truetype(os.path.join(os.environ["ROUND_FONT"], k[1], f"MPLUSRounded1c_{k[1]}.ttf"), k[0])
    return _F[k]
PAPER = (255, 251, 232); PAPERY = (255, 243, 184); BROWN = (106, 79, 59); NARR = (23, 82, 95); _P = {}
def paper(ov, cx, cy, w, h, col=PAPER, seed=3, al=255, rot=0.0, puff=.08, scale=1.0, tail=None):
    """ふちがゆるくふくらんだ、左右非対称の紙（kawaii.js の fukidashi と同じ形）。tail＝しっぽの先（画面の座標）"""
    rnd = np.random.default_rng(seed); p1, p2 = rnd.random(2) * math.tau; a = np.linspace(0, math.tau, 140, endpoint=False); c, s_ = np.cos(a), np.sin(a); e = 2 / 3.1
    k = 1 + puff * .30 * np.sin(2 * a + p1) + puff * .28 * np.sin(3 * a + p2); x = np.sign(c) * np.abs(c) ** e * w / 2 * (1 + (k - 1) * .5) * scale; y = np.sign(s_) * np.abs(s_) ** e * h / 2 * (k + puff * .9) * scale
    r = math.radians(rot); X, Y = cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r); pts = list(zip(X, Y)); polys = [pts]
    if tail and scale > .8:
        tx, ty = tail; bx = max(cx - w * .3, min(cx + w * .3, tx)); L = math.hypot(tx - bx, ty - cy) or 1; nx, ny = -(ty - cy) / L * 24, (tx - bx) / L * 24; polys.append([(bx + nx, cy + ny), (bx + (tx - bx) * .6 + nx * .55, cy + (ty - cy) * .6 + ny * .55), (tx, ty), (bx - nx, cy - ny)])
    xs = [q[0] for P_ in polys for q in P_]; ys = [q[1] for P_ in polys for q in P_]; x0, y0, x1, y1 = int(min(xs)) - 3, int(min(ys)) - 3, int(max(xs)) + 3, int(max(ys)) + 3
    m = Image.new("L", ((x1 - x0) * 2, (y1 - y0) * 2), 0); dm = ImageDraw.Draw(m)
    for P_ in polys: dm.polygon([((q[0] - x0) * 2, (q[1] - y0) * 2) for q in P_], fill=al)
    m = m.resize((x1 - x0, y1 - y0), Image.LANCZOS); sp = Image.new("RGBA", m.size, (*col, 0)); sp.putalpha(m); ov.alpha_composite(sp, (max(0, x0), max(0, y0)), (max(0, -x0), max(0, -y0)))
def boing(u, d=.4):
    """ぽよんと出る大きさ（少し行きすぎて戻る）"""
    if u <= 0: return 0.0
    k = min(1, u / d); return 1 + math.exp(-5.2 * k) * -math.cos(k * 9.5) * (1 - k * .2) if k < 1 else 1.0
OV = [None]
def ctext(cx, cy, tx, size, col, al=255, rot=0.0, wt=900):
    """まん中そろえの字。傾けるときは小さな絵にして回す"""
    ft = font(size, wt); l, t, r, b = ft.getbbox(tx); im = Image.new("RGBA", (r - l + 12, b - t + 12), (*col, 0)); ImageDraw.Draw(im).text((6 - l, 6 - t), tx, font=ft, fill=(*col, al))
    if rot: im = im.rotate(-rot, Image.BICUBIC, expand=True)
    OV[0].alpha_composite(im, (max(0, int(cx - im.width / 2)), max(0, int(cy - im.height / 2))))
def tw(tx, size, wt=900): return font(size, wt).getlength(tx)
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
    """部品の名前: ふくらんだ紙に、しっぽで場所を指す。しっぽの先に小さな丸"""
    k = fade(t, a, b); p = anch(f, key)
    if k <= 0 or not p: return
    al = int(255 * k); x, y = p; w = tw(tx, size) + 84; h = size + 58; cx = max(w / 2 + 30, min(W - w / 2 - 30, x + dx)); cy = max(230, min(1330, y + dy)); bo = boing(t - a); rot = (-3, 2.5, -2, 3)[len(tx) % 4]
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(*PAPER, al)); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(*col, al)); paper(OV[0], cx, cy, w, h, PAPER, len(tx) + size, al, rot, scale=max(.05, bo), tail=(x, y))
    if bo > .7: ctext(cx, cy - 2, tx, size, col, al, rot)
def word(d, t, a, b, tx, sub, col):
    """フリー・セット: 黄色い紙に一言、名札をふちに傾けて乗せる"""
    k = fade(t, a, b)
    if k <= 0: return
    al = int(255 * k); bo = boing(t - a, .45); w = tw(sub, 58) + 150; paper(OV[0], W / 2 + 20, 380, w, 190, PAPER, 6, al, 0, .09, max(.05, bo))
    if bo > .7: ctext(W / 2 + 20, 392, sub, 58, BROWN, al); nw = tw(tx, 74) + 90; paper(OV[0], W / 2 - w / 2 + nw / 2 - 10, 272, nw, 118, col, 11, al, -5, .10); ctext(W / 2 - w / 2 + nw / 2 - 10, 268, tx, 74, WHITE, al, -5)
def subtitle(d, t):
    """語りの字幕: 濃い青緑の紙（少し透ける）に白い字"""
    s = next(((c, t - a, n) for a, du, c, n, j in SAYS if a <= t < a + du + .12), None)
    if not s: return
    tx, u, n = s; tx = tx.rstrip("、。"); size = 66
    while tw(tx, size) > W - 190: size -= 2
    paper(OV[0], W / 2, 1500, max(560, tw(tx, size) + 130), 158, NARR, 20 + n, 222, 0, .07); ctext(W / 2, 1497, tx, size, WHITE)
def overlay(d, t, f):
    a, b = K["title"]; k = fade(t, a + 1.0, b + .2, .3)
    if k > 0:
        al = int(255 * k); bo = boing(t - a - 1.0, .5); paper(OV[0], W / 2, 350, 900, 250, PAPER, 5, al, 0, .09, max(.05, bo))
        if bo > .7: ctext(W / 2, 366, "雀荘の仕組み", 122, BROWN, al); paper(OV[0], 330, 218, 470, 92, OR, 12, al, -4, .10); ctext(330, 215, "店の中から 卓の中まで", 38, WHITE, al, -4)
    label(d, f, t, "under", "次に使う牌", .9, K["hook"][1] - .1, 230, 330, OR)
    word(d, t, say_t("free", 2) - .05, K["free"][1] + .1, "フリー", "その場の人と打つ", GR)
    label(d, f, t, "clerk", "店員", K["member"][0] + .9, K["member"][1] + .1, -10, -190, OR)
    word(d, t, say_t("set", 2) - .05, K["set"][1] + .1, "セット", "4人で卓を借りる", GR)
    label(d, f, t, "drumA", "ドラム", say_t("drum", 0) + .3, K["drum"][1] - .1, 210, -560)
    label(d, f, t, "mag1", "磁石", say_t("magnet", 1), K["magnet"][1] - .05, 250, 380, OR)
    label(d, f, t, "wheel", "吸い込み口", say_t("suck", 0) + .25, K["suck"][1] - .2, 230, -520)
    label(d, f, t, "mid2", "真ん中の線", say_t("flip", 0) + .75, K["flip"][1], 60, -430, (150, 120, 10), 46); label(d, f, t, "mag2", "磁石", say_t("flip", 1), K["flip"][1], 60, 420, OR, 46)
    label(d, f, t, "mid3", "逆さま", say_t("reject", 0) + .2, EV["reject"] + .1, 0, -420, RED); k = fade(t, K["flip"][0] + .3, K["reject"][1] - .1)
    if k > 0: ctext(W / 2, 1622, "※この見分け方をする機種の場合", 34, WHITE, int(225 * k), wt=800)
    label(d, f, t, "wallA", "17枚 × 2段", say_t("stack", 1), K["stack"][1] - .1, 60, 420, GN)
    label(d, f, t, "topset", "今の局の牌", say_t("two", 0) + .1, K["two"][1] - .1, -260, -330, OR, 50); label(d, f, t, "lowset", "次の局の牌", K["wait"][0] + 1.35, K["two"][1] - .1, 250, 420, GN, 50)
    a = K["outro"][1] - 2.5; k = fade(t, a, K["outro"][1] + 1, .35)
    if k > 0:
        al = int(255 * k); bo = boing(t - a, .5); paper(OV[0], W / 2, 400, 860, 260, PAPER, 9, al, 0, .09, max(.05, bo))
        if bo > .7: ctext(W / 2, 338, "打ったあとの 記録は", 52, BROWN, al); ctext(W / 2, 442, "まじゃすこ", 118, OR, al)
    ctext(W / 2, 1850, "majasco.jp", 38, WHITE, 210, wt=800)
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
        im = Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); OV[0] = ov; d = ImageDraw.Draw(ov); overlay(d, f / FPS, f); subtitle(d, f / FPS); fun(ov, f / FPS); im.alpha_composite(ov); n += 1
        if ONLY: im.convert("RGB").save(os.path.join(out, f"c{f:04d}.png"))
        else: ff.stdin.write(im.convert("RGB").tobytes())
    if ff: ff.stdin.close(); assert ff.wait() == 0
    print("ok", n)

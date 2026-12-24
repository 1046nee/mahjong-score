# -*- coding: utf-8 -*-
"""クリスマスの動画の仕上げ: コマ（xmas_v.py）＋字＋声＋曲＋牌の音 → mp4
  NOTO_JP_STATIC=… python3.13 tools/b3d/xmas_clip.py <コマのフォルダ> <声のフォルダ（timeline.json）> <出力.mp4> [fps=30]
曲は「ジングルベル」（1857年・作者の没後70年を過ぎた曲）を、music.py のオルゴールで自分で鳴らす（クレジットの表記はいらない）"""
import glob, io, json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import music as MU, sfx as FX, soundkit as SK
from safe import SAFE, BTN
D, VD, OUTP = sys.argv[1:4]; FPS = int(sys.argv[4]) if len(sys.argv) > 4 else 30; W, H = 1080, 1920; TL = json.load(open(os.path.join(VD, "timeline.json"), encoding="utf-8")); T = {s["key"]: s for s in TL}; END = TL[-1]["t"][1]; N = round(END * FPS); SR = MU.SR
FP = glob.glob(os.path.join(os.environ["NOTO_JP_STATIC"], "**", "*.ttf"), recursive=True); F9, F7 = (next(f for f in FP if k in f) for k in ("900", "700")); _f = {}
font = lambda z, b=True: _f.setdefault((z, b), ImageFont.truetype(F9 if b else F7, z)); GR, INK, RED, KIN = (14, 91, 105), (18, 40, 60), (190, 36, 46), (255, 214, 120)
say = lambda k, j: T[k]["say"][j][0]; ease = lambda k: 1 - (1 - max(0, min(1, k))) ** 3; BOX = {}
def ita(im, cx, cy, tx, z, bg, fg=(255, 255, 255), k=1.0, px=40, py=30, r=22, mark=None):
    """板と字（真ん中そろえ）。はみ出しは、いちばん始めに止める"""
    while font(z).getlength(tx) + px * 2 > (BTN[0] - W / 2) * 2: z -= 2
    f = font(z); w = f.getlength(tx); l, t, r_, b = f.getbbox(tx); h = z + py * 2; y = cy + (1 - k) * 26; a = int(255 * k); L = Image.new("RGBA", (W, int(h) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x0 = cx - w / 2 - px
    if bg: d.rounded_rectangle((x0, 30, cx + w / 2 + px, 30 + h), r, fill=(*bg, 238))
    else: d.text((cx - w / 2, 30 + h / 2 - (t + b) / 2), tx, font=f, fill=(0, 0, 0, 150)); L = L.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(L)
    d.text((cx - w / 2, 30 + h / 2 - (t + b) / 2), tx, font=f, fill=(*fg, 255)); q = (x0, y - h / 2, cx + w / 2 + px, y + h / 2)
    if k >= 1: assert q[0] >= SAFE[0] - 1 and q[2] <= SAFE[2] + 1 and q[1] >= SAFE[1] - 1 and q[3] <= SAFE[3] + 1, ("字が安全な範囲の外", tx, q); BOX.setdefault(mark or tx, q)
    if k < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * k)))
    im.alpha_composite(L, (0, max(0, int(y - h / 2 - 30))))
YOMI = {"緑一色": "リューイーソー", "紅孔雀": "ベニクジャク"}; LOGO = Image.open(os.path.join(HERE, "..", "..", "assets", "favicon.png")).convert("RGBA").resize((74, 74), Image.LANCZOS)
def ji(im, t):
    s = next((s for s in TL if t < s["t"][1] - 1e-6), TL[-1]); k_ = s["key"]; now = [w for w in s["say"] if t >= w[0] - .06]; tx = now[-1][2].rstrip("、。") if now else ""
    if k_ in ("tree", "kujaku"):      # 役の名前は、上に大きく（読みがなつき）
        q, nm = (1, "緑一色") if k_ == "tree" else (1, "紅孔雀"); u = t - say(k_, q)
        if u > -.06: k = ease((u + .06) / .22); ita(im, W / 2, 384, nm, 118 if k_ == "tree" else 132, GR if k_ == "tree" else RED, KIN, k, 54, 22, 26); ita(im, W / 2, 508, YOMI[nm], 40, None, (255, 255, 255), k, 10, 8)
        if tx == nm: tx = ""
    if k_ == "kyuso": ita(im, W / 2, 356, "麻雀牌のクリスマス", 88, None, KIN, 1.0, 10, 14)      # 題は1コマ目から
    if k_ == "owari":
        u = t - say(k_, 1)
        if u > -.06: ita(im, W / 2, 452, "メリークリスマス", 100, None, KIN, ease((u + .06) / .3), 10, 14); tx = ""
        if u > .9:
            k = ease((u - .9) / .4); L = Image.new("RGBA", (W, 100), (0, 0, 0, 0)); L.alpha_composite(LOGO, (int(W / 2 - 160), 13)); ImageDraw.Draw(L).text((W / 2 - 68, 50), "まじゃすこ", font=font(46), fill=(255, 255, 255, 255), anchor="lm"); L.putalpha(L.getchannel("A").point(lambda v: int(v * k))); im.alpha_composite(L, (0, 292))
    if tx: ita(im, W / 2, 1410, tx, 78, GR, k=ease((t - now[-1][0] + .06) / .14), mark="字幕 " + tx)
    if s["note"] and (k_ == "tree" and t > say("tree", 2) - .05 or k_ == "kujaku" and t > say("kujaku", 1) + .2): ita(im, W / 2, 1330 if k_ == "kujaku" else 1310, s["note"], 34, INK, k=1.0, px=22, py=13, r=14) if k_ == "kujaku" else ita(im, W / 2, 1312, s["note"], 33, INK, k=1.0, px=20, py=12, r=14)
# ---- 音 ----
def jingle(B=.43):
    q = [("E5", 1), ("E5", 1), ("E5", 2), ("E5", 1), ("E5", 1), ("E5", 2), ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", .5), ("E5", 4), ("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", .5), ("F5", 1), ("E5", 1), ("E5", 1), ("E5", .5), ("E5", .5)]; a = q + [("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1), ("D5", 2), ("G5", 2)]; b = q + [("G5", 1), ("G5", 1), ("F5", 1), ("D5", 1), ("C5", 4)]; buf = np.zeros(int((END + 3) * SR)); t = 0.0
    for n, d in a + b: MU.put(buf, MU.bell(MU.hz(n) * 2, 1.5, .20), t); MU.put(buf, MU.marimba(MU.hz(n), .9, .34), t); t += d * B
    C = {"C": ("C4", "E4", "G4"), "F": ("F4", "A4", "C5"), "G": ("G4", "B4", "D5"), "D": ("D4", "F#4", "A4")}
    for k, c in enumerate("C C C C F C D G C C C C F C G C".split()):
        at = k * 4 * B; MU.put(buf, MU.pad([MU.hz(x) for x in C[c]], 4 * B + .3, .13, 1200), at); MU.put(buf, MU.marimba(MU.hz(C[c][0]) / 2, .8, .30), at); MU.put(buf, MU.marimba(MU.hz(C[c][2]) / 2, .8, .22), at + 2 * B)
        for i in range(8): MU.put(buf, MU.hat(.10 if i % 2 == 0 else .055, True), at + i * B / 2)      # そりの鈴
    return buf[:int(END * SR)]
X_ = lambda x: np.interp(np.arange(int(len(x) * SR / FX.SR)) * FX.SR / SR, np.arange(len(x)), x)      # 牌の音の、1秒あたりの数をそろえる
def oto():
    v = np.zeros(int(END * SR))
    for s in TL:
        for a, d, _, k, j in s["say"]:
            with wave.open(os.path.join(VD, "voice", f"s{k:02d}_{j}.wav")) as f: r = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float) / 32768
            x = np.interp(np.arange(int(len(x) * SR / r)) / SR, np.arange(len(x)) / r, x); i = int(a * SR); v[i:i + len(x)] += x[:len(v) - i]
    v *= .75 / np.abs(v).max(); C = []; st = lambda k: T[k]["t"][0]; put = lambda t, g=-14: C.append((t, X_(FX.SOUNDS["clack"]()), g, "onset"))
    [put(-.20 + .20 * i + .31) for i in range(3)]; [put(st("atsume") + .04 + .075 * i + .40, -21) for i in (0, 4, 8)]; [put(say("atsume", 1) + .42 + .16 * i + .40, -18) for i in range(3)]; [put(say("wakeru", 1) + .25 + .16 * i, -20) for i in range(3)]
    A, B = say("tree", 0), say("tree", 1); [put(A + (B - A) * i / 5 + .35, -22) for i in range(5)]; A, B = say("te", 0), say("te", 1); [put(A + (B - A) * i / 4.6 + .30, -19) for i in range(5)]
    put(say("kujaku", 1) + .12, -13); put(say("kujaku", 1) + .30, -15); put(say("shichi", 0) + .10 + .30, -12); b = say("cake", 1) - st("cake"); [put(st("cake") - .10 + (b - .40) * (i + .5) / 5 + .26, -19) for i in range(5)]; put(say("cake", 1) + .22 + .28, -11)
    return SK.mix(END, v, (jingle(), 0, 0), C, fade_in=.05, fade_out=1.4, bed_db=-13.0, duck_db=-8.0, sr=SR)
def main():
    wv = OUTP[:-4] + ".wav"; SK.write_wav(wv, oto(), SR); miss = []; p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wv, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUTP], stdin=subprocess.PIPE)
    for k in range(N):
        t = k / FPS; fp = os.path.join(D, f"t{round(t * 10000):07d}.png")
        if not os.path.exists(fp): miss.append(round(t, 3)); fp = min(glob.glob(os.path.join(D, "t*.png")), key=lambda f: abs(int(os.path.basename(f)[1:8]) / 10000 - t))
        im = Image.open(fp).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA"); ji(im, t); p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close(); assert p.wait() == 0; print("ちょうどの秒のコマ:", "全部そろっている" if not miss else f"たりない {len(miss)}コマ {miss[:6]}"); print("文字の位置: 全部が安全な範囲の中"); print("ok", OUTP, round(END, 2), "秒")
if __name__ == "__main__": main()

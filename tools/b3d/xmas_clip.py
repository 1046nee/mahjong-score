# -*- coding: utf-8 -*-
"""クリスマスの動画の仕上げ: コマ（xmas_v.py）＋字＋声＋曲＋牌の音 → mp4
  NOTO_JP_STATIC=… python3.13 tools/b3d/xmas_clip.py <コマのフォルダ> <声のフォルダ（timeline.json）> <出力.mp4> [fps=30] [アプリの画面のフォルダ（xmas_appshot.py）]
曲は「ジングルベル」（1857年・作者の没後70年を過ぎた曲）を、music.py のオルゴールで自分で鳴らす（クレジットの表記はいらない）"""
import glob, io, json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import music as MU, sfx as FX, soundkit as SK
from safe import SAFE, BTN, Guard, cut_check, heads_check, dark_check, PHONE_W as PW, PHONE_CY as PY
from tempo import tempo_check
import ast
D, VD, OUTP = sys.argv[1:4]; FPS = int(sys.argv[4]) if len(sys.argv) > 4 else 30; W, H = 1080, 1920; TL = json.load(open(os.path.join(VD, "timeline.json"), encoding="utf-8")); SR = MU.SR
# 絵のコマ: n < n0 は、始めの版の時刻のコマ（t<秒>.png）・n0 から先は、描き足したコマ（n_<場面>_<コマ>.png）。xmas_voice.py の timeline.json
SRC = [(s_["key"], n) for s_ in TL for n in range(s_["h"], s_["n"])]
assert FPS == 30; T = {s["key"]: s for s in TL}; END = TL[-1]["t"][1]; N = len(SRC)
def moto(t):
    """その秒に使う、描いたコマのファイル"""
    k, n = SRC[max(0, min(N - 1, round(t * 30)))]; s_ = T[k]; return os.path.join(D, f"t{round(round((s_['moto'] + n / 30) * 30) / 30 * 10000):07d}.png" if n < s_["n0"] else f"n_{k}_{n:04d}.png")
FP = glob.glob(os.path.join(os.environ["NOTO_JP_STATIC"], "**", "*.ttf"), recursive=True); F9, F7 = (next(f for f in FP if k in f) for k in ("900", "700")); _f = {}
font = lambda z, b=True: _f.setdefault((z, b), ImageFont.truetype(F9 if b else F7, z)); GR, INK, RED, KIN = (14, 91, 105), (18, 40, 60), (190, 36, 46), (255, 214, 120)
APP = sys.argv[5] if len(sys.argv) > 5 else ""; SC = {}; PC = {}; META = json.load(open(os.path.join(APP, "meta.json"), encoding="utf-8")) if APP else {}; _j = ast.parse(open(os.path.join(HERE, "jansoucut_clip.py"), encoding="utf-8").read()); _j.body = [x for x in _j.body if isinstance(x, ast.FunctionDef) and x.name in ("screen", "phone", "put_phone")]; exec(compile(_j, "jansoucut_clip.py", "exec"))      # スマホの枠は、全動画に共通の形
say = lambda k, j: T[k]["say"][j][0]; ease = lambda k: 1 - (1 - max(0, min(1, k))) ** 3; BOX = {}; G = Guard()
def ita(im, cx, cy, tx, z, bg, fg=(255, 255, 255), k=1.0, px=40, py=30, r=22, mark=None):
    """板と字（真ん中そろえ）。はみ出しは、いちばん始めに止める"""
    while font(z).getlength(tx) + px * 2 > (BTN[0] - W / 2) * 2: z -= 2
    f = font(z); w = f.getlength(tx); l, t, r_, b = f.getbbox(tx); h = z + py * 2; y = cy + (1 - k) * 26; a = int(255 * k); L = Image.new("RGBA", (W, int(h) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x0 = cx - w / 2 - px
    if bg: d.rounded_rectangle((x0, 30, cx + w / 2 + px, 30 + h), r, fill=(*bg, 238))
    else: d.text((cx - w / 2, 30 + h / 2 - (t + b) / 2), tx, font=f, fill=(0, 0, 0, 150)); L = L.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(L)
    d.text((cx - w / 2, 30 + h / 2 - (t + b) / 2), tx, font=f, fill=(*fg, 255)); q = (x0, y - h / 2, cx + w / 2 + px, y + h / 2)
    if k >= 1: assert q[0] >= SAFE[0] - 1 and q[2] <= SAFE[2] + 1 and q[1] >= SAFE[1] - 1 and q[3] <= SAFE[3] + 1, ("字が安全な範囲の外", tx, q); BOX.setdefault(mark or tx, q); G(tx, *q); G._add(im, "板" if bg else "字", tx, *q)
    if k < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * k)))
    im.alpha_composite(L, (0, max(0, int(y - h / 2 - 30))))
LOGO = Image.open(os.path.join(HERE, "..", "..", "assets", "favicon.png")).convert("RGBA")
def ue(im, k, h=760):
    """上の字の下に敷く、暗い緑のぼかし"""
    g = np.zeros((H, 1), np.uint8); y = np.arange(H); g[:, 0] = np.clip(1 - (y - h + 240) / 240, 0, 1) * 215 * k; ov = Image.new("RGBA", (W, H), (*GR, 255)); ov.putalpha(Image.fromarray(g).resize((W, H))); im.alpha_composite(ov)
def ji(im, t):
    s = next((s for s in TL if t < s["t"][1] - 1e-6), TL[-1]); k_ = s["key"]; now = [w for w in s["say"] if t >= w[0] - .06]; tx = now[-1][2].replace("、", "" if len(now[-1][2]) > 11 else "、").rstrip("、。") if now else ""; j = len(now) - 1; ap = ease((t - now[-1][0] + .06) / .14) if now else 0; u0 = t - s["t"][0]
    if k_ == "sora": ita(im, W / 2, 372, "クリスマスの過ごし方", 92, None, KIN, 1.0, 10, 14)      # 題は1コマ目から
    if k_ in ("kiroku", "nen"): return
    if k_ == "ichii": ita(im, W / 2, 400, "今年の1位", 116, RED, KIN, ease((u0 - .62) / .22), 54, 24, 26) if .62 < u0 else None
    if k_ == "shiro" and t >= T_END - .02: endcard(im, t - T_END, T=END_T); return
    for a_, b_, tx_, c_ in LABEL:      # 上の見出し: 一般的な ↔ 麻雀好きの
        if a_ <= t < b_ and not YORI <= t < T["wabi"]["t"][1]: ita(im, W / 2, 352, tx_, 54, c_, k=ease((t - a_) / .2), px=34, py=16, r=18, mark="見出し " + tx_)
    if tx: ita(im, W / 2, 372 if YORI <= t < T["wabi"]["t"][1] else 1410, tx, 78, RED if (s["key"] in ("ki", "lease", "illumi", "kurosu", "cake", "shichi") and j) else GR, k=ap, mark="字幕 " + tx)      # 牌に変わる言葉は、赤い板
    if s["note"] and j: ita(im, W / 2, 1280, s["note"], 33, INK, k=ap, px=20, py=12, r=14)
YORI = say("wabi", 4) - .06      # ひらめく寄りの場面: 九索にかからないように、字幕を上に出す（見出しは休む）
LABEL = [(T["ie"]["t"][0], T["heya1"]["t"][1], "一般的な家庭のクリスマス", GR), (T["wabi"]["t"][0], T["kansei"]["t"][1], "麻雀好きの一人暮らし", RED)]
# ---- 締め（全動画に共通。ending.py・hachinin_clip.py の endcard）----
import foley as FO
from ending import CLICK, FIX as _EF
OR, WHITE = (231, 86, 32), (255, 255, 255)
def _borrow(fn, names):
    t_ = ast.parse(open(os.path.join(HERE, fn), encoding="utf-8").read()); t_.body = [x for x in t_.body if isinstance(x, ast.FunctionDef) and x.name in names]; assert len(t_.body) == len(names), fn; g = dict(globals()); g["font"] = lambda z, w=900: font(z, w >= 800); exec(compile(t_, fn, "exec"), g); return g
_E = _borrow("jansoucut_clip.py", {"tw", "ctext", "plate"}); _E.update({k: v for k, v in _borrow("hachinin_clip.py", {"endcard"}).items() if k == "endcard"}); import types; endcard = types.FunctionType(_E["endcard"].__code__, _E, "endcard", _E["endcard"].__defaults__)
_i = next(q for q, w in enumerate(T["shiro"]["say"]) if "スコア記録アプリは" in w[2]); T_END = T["shiro"]["say"][_i][0] - .12; END_T = {"まじゃすこ": T["shiro"]["say"][_i + 1][0] - T_END}
# ---- アプリの画面 ----
BGA = [None]; VW_ = META.get("vw", 340); KS = 780 / VW_
def at(n, y): i = screen(n); y = int(max(0, min(i.height - 1584, y * KS))); return i.crop((0, y, 780, y + 1584))
def scr(im, i, dy=0, tap=None):
    SC["_d"] = i; PC.pop(("_d", PW), None); put_phone(im, "_d", PW, W / 2, PY + dy); b = round(PW * .035); k = (PW - 2 * b) / VW_; ox, oy = W / 2 - PW / 2 + b, PY + dy - PW * 1.03 + b + round(PW * .10)
    if tap and 0 <= tap[2] < 1: r = 28 + 34 * tap[2]; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((ox + tap[0] * k - r, oy + tap[1] * k - r, ox + tap[0] * k + r, oy + tap[1] * k + r), fill=(231, 86, 32, int(165 * (1 - tap[2])))); im.alpha_composite(ov)
    return lambda x, y: (ox + x * k, oy + y * k)
UT = lambda q: .16 + .068 * (q - 1) + .06 * ((q - 1) // 3)      # 点数を1字ずつ打つ時刻
def app(k_, u, t):
    im = BGA[0].copy(); from safe import HEAD_ONE
    if k_ == "kiroku":
        n = META["n"]; q = max([0] + [i for i in range(1, n) if u >= UT(i)]); f = UT(n - 1) + .16; o = f + .24; scr(im, at("done", 0) if u >= o + .10 else at(f"in{n if u >= f else q}", 0), 1050 * (1 - ease(u / .32)), (*META["ok"], (u - o) / .32)); ita(im, W / 2, HEAD_ONE - 14, "結果は、まじゃすこに記録", 66, None, (255, 255, 255), ease((u - .04) / .2), 0, 6, mark="題 記録")
    else:
        b = T["nen"]; s2 = say("nen", 1) - b["t"][0]; p = META["all"]["pill"]; tp = .62; rk = META["y2026"]["rank"][1] - 118; q = ease((u - s2 + .10) / .55); rk = rk * (q * q * (3 - 2 * q)); f = scr(im, at("y2026" if u >= tp + .12 else "all", rk), 0, (p[0] + p[2] / 2, p[1] + p[3] / 2, (u - tp) / .36)); one = u < s2 - .06
        if tp + .12 < u < s2 - .1: x0, y0 = f(p[0] - 6, p[1] - 6); x1, y1 = f(p[0] + p[2] + 6, p[1] + p[3] + 6); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((x0, y0, x1, y1), 24, outline=(231, 86, 32, 255), width=7); im.alpha_composite(ov)
        if u > s2 + .75 and "row" in META: r = META["row"]; k = ease((u - s2 - .75) / .2); x0, y0 = f(r[0] + 4, r[1] - rk); x1, y1 = f(r[0] + r[2] - 4, r[1] + r[3] - rk); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((x0, y0, x1, y1), 16, outline=(212, 160, 23, int(255 * k)), width=8); im.alpha_composite(ov)
        ita(im, W / 2, HEAD_ONE - 14, "期間を、今年にすると" if one else "1年の成績が、一目でわかる", 66, None, (255, 255, 255), 1.0 if one else ease((u - s2 + .06) / .18), 0, 6, mark="題 期間" + str(one))
    return im
# ---- 音 ----
def jingle(B=.43):
    q = [("E5", 1), ("E5", 1), ("E5", 2), ("E5", 1), ("E5", 1), ("E5", 2), ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", .5), ("E5", 4), ("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", .5), ("F5", 1), ("E5", 1), ("E5", 1), ("E5", .5), ("E5", .5)]; a = q + [("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1), ("D5", 2), ("G5", 2)]; b = q + [("G5", 1), ("G5", 1), ("F5", 1), ("D5", 1), ("C5", 4)]; LP = 64 * B; NL = math.ceil(END / LP); buf = np.zeros(int((END + LP + 6) * SR)); t = 0.0
    for n, d in (a + b) * NL: MU.put(buf, MU.bell(MU.hz(n) * 2, 1.5, .20), t); MU.put(buf, MU.marimba(MU.hz(n), .9, .34), t); t += d * B
    C = {"C": ("C4", "E4", "G4"), "F": ("F4", "A4", "C5"), "G": ("G4", "B4", "D5"), "D": ("D4", "F#4", "A4")}
    for k, c in enumerate("C C C C F C D G C C C C F C G C".split() * NL):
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
    KR = json.load(open(os.path.join(VD, "moto.json"), encoding="utf-8")); kir = lambda k: st(k) + KR[k] - .12; bl = lambda n, g=.5, l=1.2: MU.bell(MU.hz(n), l, g)
    for k in ("ki", "lease", "illumi", "kurosu", "cake", "shichi"):      # 変わる瞬間: きらきら（低い音から高い音へ）→ 牌の音
        for i, n in enumerate(("C6", "E6", "G6", "C7", "E7")): C.append((kir(k) - .04 + .045 * i, bl(n), -27, "onset"))
    for k, n, a, d in (("ki", 5, .25, .10), ("lease", 5, .22, .10), ("illumi", 4, .30, .10), ("kurosu", 9, .30, .115), ("cake", 5, .16, .11)): [put(kir(k) + a + d * i, -27) for i in range(n)]
    put(kir("shichi") + .36, -21); put(kir("cake") + .87 + KR["naka"], -16); [put(st("kyuso") - .20 + .20 * i + .31, -14) for i in range(3)]; [C.append((YORI + .62 + .05 * i, bl(n, .5, 1.5), -25, "onset")) for i, n in enumerate(("G5", "C6", "E6", "G6"))]
    for q in (say("kansei", 1) + .42, say("ichii", 0) + .62, st("okuri") + 1.33): [C.append((q + .05 * i, bl(n, .5, 1.5), -25, "onset")) for i, n in enumerate(("G5", "C6", "E6", "G6"))]
    C.append((YORI + .62, X_(FX.SOUNDS["pop"]()), -16, "onset")); [put(YORI + .10 + .07 * i, -18) for i in range(3)]; C.append((st("okuri") + 1.43 - .16, X_(FX.SOUNDS["pop"]()), -18, "onset")); [C.append((st("kiroku") + UT(i), X_(FX.SOUNDS["tap"]()), -24, "onset")) for i in range(1, META.get("n", 1))]; [C.append((x, X_(FX.SOUNDS["tap"]()), -17, "onset")) for x in (st("kiroku") + UT(META.get("n", 2) - 1) + .40, st("nen") + .62)]; [put(st("minna") + x, -19) for x in (.25, .85, 1.40)]
    m = jingle(); C += [(t_, np.interp(np.arange(int(len(x) * SR / SK.SR)) * SK.SR / SR, np.arange(len(x)), x), g, w) for t_, x, g, w in (FO.cue(T_END + .05, "拍手", -6), FO.cue(T_END + END_T["まじゃすこ"] + CLICK, "クリック"))]
    return SK.mix(END, v, (m, 0, 0), C, fade_in=.05, fade_out=1.4, bed_db=-13.0, duck_db=-8.0, sr=SR)
def comp(t):
    u = t; """その秒の絵。コマが無い時は、近いコマで代わりにする（miss に残す）"""
    k_ = next((s for s in TL if t < s["t"][1] - 1e-6), TL[-1])["key"]
    if BGA[0] is None: BGA[0] = Image.blend(Image.open(moto(T["minna"]["t"][1] - .1)).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(26)), Image.new("RGB", (W, H), GR), .55).convert("RGBA")
    if k_ in ("kiroku", "nen"): return app(k_, t - T[k_]["t"][0], t).convert("RGB")
    fp = moto(t)
    if not os.path.exists(fp): MISS.append(os.path.basename(fp)); fp = next((moto(t + q * d / 30) for d in range(1, 90) for q in (-1, 1) if os.path.exists(moto(t + q * d / 30))), None)
    im = Image.open(fp).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA"); ji(im, u); return im.convert("RGB")
MISS = []
def main():
    if os.environ.get("XC_AT"): [comp(float(x)).resize((360, 640), Image.LANCZOS).save(f"{OUTP[:-4]}_{float(x):05.2f}.png") for x in os.environ["XC_AT"].split(",")]; return      # 字の置き場所の確かめ
    wv = OUTP[:-4] + ".wav"; SK.write_wav(wv, oto(), SR); p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wv, "-af", "loudnorm=I=-14.5:TP=-2.5:LRA=9", "-ar", "48000", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUTP], stdin=subprocess.PIPE)
    for k in range(N): p.stdin.write(comp(k / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; G.report(); FL = sorted({moto(k / FPS) for k in range(N) if SRC[k][0] not in ("kiroku", "nen")}); JS_ = [f for f in FL if os.path.exists(f[:-4] + ".json")]; assert JS_, "人の顔の場所の .json が無い（xheya_v.py の --json 1）"
    kb = lambda k, a: k + "（寄り）" if k == "wabi" and a >= YORI else k      # 一人暮らしの場面は、とちゅうで寄りに切りかわる
    tempo_check({kb(s["key"], a): (a, b) for s in TL for a, b in ([(s["t"][0], YORI), (YORI, s["t"][1])] if s["key"] == "wabi" else [s["t"]])}, [(a, d, c_, kb(s["key"], a)) for s in TL for a, d, c_, _, _ in s["say"]], ("sora", "ie", "tobira", "minna", "kiroku", "nen", "ichii", "kyuso", "ki", "lease", "illumi", "kurosu", "cake", "shichi", "kansei", "okuri", "warai"), end="shiro"); SK.voice_check(OUTP, [(a, d, c_, os.path.join(VD, "voice", f"s{k:02d}_{j}.wav")) for s in TL for a, d, c_, k, j in s["say"]]); dark_check(dict(enumerate(FL))); cut_check(JS_); heads_check([f[:-4] + ".json" for f in JS_[::15]], "人の場面"); print("ちょうどの秒のコマ:", "全部そろっている" if not MISS else f"たりない {len(MISS)}コマ {MISS[:6]}"); print("文字の位置: 全部が安全な範囲の中"); print("ok", OUTP, round(END, 2), "秒")
if __name__ == "__main__": main()

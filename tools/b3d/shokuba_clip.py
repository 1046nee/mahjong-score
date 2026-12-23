# -*- coding: utf-8 -*-
"""「職場で麻雀大会」（shokuba3d.py --timeline のコマ）に字・ふきだし・スマホの画面・音をのせて mp4 にする。
  NOTO_JP_STATIC=… SOUND_CACHE=… python3.13 tools/b3d/shokuba_clip.py <コマ> <声(daihon.py shokuba の出力。tl.json も)> <画面(daihon_appshot.py)> <出力.mp4> [毎秒のコマ数]
SC_AT="場面:割合,…" で、その場面の1枚だけを書く（確かめ用）
"""
import ast, glob, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_clip as MC, sfx, soundkit as SK, foley as FO
from make_clip import W, H
from ending import end_times
from safe import SAFE, BTN, Guard, PHONE_W, PHONE_CY, dark_check
SRC, VD, APP, OUTMP4 = sys.argv[1:5]; RATE = int(sys.argv[5]) if len(sys.argv) > 5 else 15
GR, OR, INK, WHITE, RED = (14, 91, 105), (231, 86, 32), (18, 52, 59), (255, 255, 255), (201, 47, 66); SC, PC = {}, {}; G = Guard(); K_ = ""
def borrow(fn, names):
    t = ast.parse(open(os.path.join(HERE, fn), encoding="utf-8").read()); t.body = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name in names]; assert len(t.body) == len(names), fn; exec(compile(t, fn, "exec"), globals())
borrow("jansoucut_clip.py", {"font", "tw", "ease", "ctext", "plate", "screen", "phone", "put_phone"}); _ct = ctext
def ctext(im, x, y, s, z, col, w=900, chk=True):
    if chk and (len(col) < 4 or col[3] > 8): q = tw(s, z, w) / 2; G(f"{K_}「{s}」", x - q, y - z * .5, x + q, y + z * .5)
    _ct(im, x, y, s, z, col, w)
borrow("hachinin_clip.py", {"bubble", "head", "endcard"}); LOGO = Image.open(os.path.join(APP, "logo.png")).convert("RGBA")
TL = json.load(open(os.path.join(VD, "tl.json"), encoding="utf-8")); K = {s["key"]: s for s in TL}; END = TL[-1]["t"][1]; FPS = 30; END_T = end_times([[c, d] for _, d, c, _, _ in K["ap_end"]["say"]])
FR = sorted((int(os.path.basename(f)[1:-4]), f) for f in glob.glob(os.path.join(SRC, "f*.png"))); FN = np.array([a for a, _ in FR]); _im = {}
def load(p):
    if p not in _im: _im.clear(); _im[p] = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    return _im[p].copy()
def near(t, a, b):      # 同じ場面のコマの中で、いちばん近い1枚
    m = np.where((FN >= a * FPS - .01) & (FN < b * FPS))[0]; assert len(m), ("コマが無い", t); return FR[m[np.abs(FN[m] - t * FPS).argmin()]][1]
def subtitle(im, t, s):
    x = next((x for x in s["say"] if x[0] <= t < x[0] + x[1] + .10), None)
    if not x: return
    tx = x[2].rstrip("、。"); z = 78
    while tw(tx, z) > 760: z -= 2
    plate(im, W / 2, 1410, tw(tx, z) + 90, z + 72, OR if s["ng"] else GR, 235); ctext(im, W / 2, 1408, tx, z, WHITE)
# ふきだし: (出す割合, 頭からの高さ, 字の大きさ)。スクリーンの字にかからないよう、小さめにして、出る時をずらす
BUB = {("kiku", 0): (.02, -128, 58), ("kiku", 1): (.52, -120, 58), ("tanomu", 0): (.04, -128, 58), ("tanomu", 1): (.50, -150, 58), ("nyu", 0): (.20, -128, 56), ("keisan", 0): (.30, -165, 66), ("awateru", 0): (.03, -128, 58), ("awateru", 1): (.48, -140, 58), ("qr", 0): (.70, -128, 60), ("mina", 0): (.45, -140, 60), ("uteru", 0): (.55, -150, 64)}
KEYB = {"c5": ("c5", "c6")}
BG = None
def phone_scene(names, big, small, u, sw=None):
    """スマホの画面。names が2枚なら、sw 秒で入れ替わる（点数が入って、順位が変わる）"""
    global BG
    if BG is None: a, b = K["mina"]["t"]; BG = Image.blend(load(near(b - .05, a, b)).convert("RGB").filter(ImageFilter.GaussianBlur(34)), Image.new("RGB", (W, H), (10, 58, 68)), .62).convert("RGBA")
    im = BG.copy(); y = PHONE_CY + 40 * (1 - ease(u / .3)); put_phone(im, names[0], PHONE_W, W / 2, y)
    if len(names) > 1 and u > sw:
        k = ease((u - sw) / .28); im2 = BG.copy(); put_phone(im2, names[1], PHONE_W, W / 2, y); im = Image.blend(im, im2, k)
        q = max(0, 1 - (u - sw) / .9)
        if q > 0: ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); r = PHONE_W / 2 + 14 + 26 * (1 - q); ImageDraw.Draw(ov).rounded_rectangle((W / 2 - r, y - r * 2.05, W / 2 + r, y + r * 2.05), 84, outline=(255, 255, 255, int(210 * q)), width=9); im.alpha_composite(ov)
    head(im, big, small, u); return im
APPS = {"ap_calc": (["calc"], "そこで、まじゃすこ", "ダウンロードなしで、すぐ使える", None), "ap_tie": (["tie"], "同点でも、ウマオカまで計算", "35,000点が2人 → ＋35.0ずつ", None),
        "ap_team": (["team0", "team"], "順位は、リアルタイム", "点数が入ると、すぐ変わる", 1.0), "ap_same": (["same"], "味方同士は、選べない", "チームを決めておけば、入力まちがいなし", None)}
def comp(t):
    global K_
    s = next((s for s in TL if s["t"][0] <= t < s["t"][1]), TL[-1]); k = s["key"]; a, b = s["t"]; u, d = t - a, b - a; K_ = k
    if k in APPS: n, big, small, sw = APPS[k]; return phone_scene(n, big, small, u, sw).convert("RGB")
    p = near(t, a, b); im = load(p); A = json.load(open(p[:-4] + ".json"))
    if k == "ap_end": endcard(im, u, "麻雀のスコア記録は", T=END_T); return im.convert("RGB")
    for j, (who, tx) in enumerate(s["bub"]):
        q, dy, z = BUB[k, j]; end = next((BUB[k, i][0] for i in range(j + 1, len(s["bub"]))), 9) * d - .05
        if u > q * d: bubble(im, next((A[w] for w in KEYB.get(who, (who,)) if w in A), None), tx, u - q * d, z, dy, till=end - q * d)
    subtitle(im, t, s); return im.convert("RGB")
def audio(path):
    SR = SK.SR; N = int(END * SR); v = np.zeros(N)
    for s in TL:
        for a, du, c, q, j in s["say"]: x = SK.decode(os.path.join(VD, "voice", f"s{q:02d}_{j}.wav"), SR); i = int(a * SR); x = x[:N - i]; v[i:i + len(x)] += x
    v *= .9 / (np.abs(v).max() + 1e-9); at = lambda k, r=0.0: K[k]["t"][0] + (K[k]["t"][1] - K[k]["t"][0]) * r
    cues = [FO.cue(at("nyu", .06 + .055 * i), "タップ", -8) for i in range(10)] + [FO.cue(at("keisan", .08 + .10 * i), "タップ", -3) for i in range(8)] + [FO.cue(at("ss_tie", .36), "ちがう", 0), FO.cue(at("ss_same", .34), "ちがう", 0)] if False else [FO.cue(at("nyu", .06 + .055 * i), "タップ", -8) for i in range(10)] + [FO.cue(at("keisan", .08 + .10 * i), "タップ", -3) for i in range(8)]
    cues += [FO.cue(at(k), "めくる", -2) for k in ("ap_calc", "ap_tie", "qr", "ap_team", "ap_same")] + [FO.cue(at("uteru", .30), "牌", 4), FO.cue(at("uteru", .55), "拍手", -7), FO.cue(at("ap_end") + .05, "拍手", -2)]
    q = np.arange(int(.38 * SR)) / SR; buzz = (np.sign(np.sin(math.tau * 185 * q)) * .5 + np.sin(math.tau * 185 * q) * .5) * np.exp(-5 * q) * np.minimum(1, q / .005)      # 「ブッ」（自分で作った音）: 表計算がこわれた瞬間
    cues += [(at("ss_tie", .36), buzz, -17, "onset"), (at("ss_same", .34), buzz, -17, "onset")]; bed = None
    try: bed = (SK.decode(SK.fetch(os.environ.get("JS_BGM", "mixkit-silver-lining-1191")), SR), 0.0, 0.0)
    except Exception as e: print("曲なし", e)
    y = SK.mix(END, v, bed, cues, [], bed_db=-17)[:N]; y[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); SK.write_wav(path, y / (np.abs(y).max() + 1e-9) * .9, SR)
if __name__ == "__main__":
    only = os.environ.get("SC_AT", "")
    if only:
        for x in only.split(","): k, u = (x.split(":") + [".6"])[:2]; a, b = K[k]["t"]; comp(a + (b - a) * float(u)).resize((432, 768)).save(os.path.join(os.path.dirname(OUTMP4), f"sc_{k}_{u}.png"))
        G.report(); print(round(END, 1)); sys.exit(0)
    wav = OUTMP4 + ".wav"; audio(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(RATE), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTMP4], stdin=subprocess.PIPE)
    for f in range(int(END * RATE)): ff.stdin.write(comp(f / RATE).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); G.report(); dark_check(dict(FR)); print("ok", round(END, 1), "秒")

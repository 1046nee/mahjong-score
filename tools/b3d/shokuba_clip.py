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
from ending import end_times, CLICK
from daihon import retime
from tempo import tempo_check, LEAD
from safe import SAFE, BTN, Guard, PHONE_W, PHONE_CY, dark_check, cut_check
from kasane import quad, phones
SRC, VD, APP, OUTMP4 = sys.argv[1:5]; RATE = int(sys.argv[5]) if len(sys.argv) > 5 else 15
GR, OR, INK, WHITE, RED = (14, 91, 105), (231, 86, 32), (18, 52, 59), (255, 255, 255), (201, 47, 66); SC, PC = {}, {}; G = Guard(); K_ = ""
def borrow(fn, names):
    t = ast.parse(open(os.path.join(HERE, fn), encoding="utf-8").read()); t.body = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name in names]; assert len(t.body) == len(names), fn; exec(compile(t, fn, "exec"), globals())
borrow("jansoucut_clip.py", {"font", "tw", "ease", "ctext", "plate", "screen", "phone", "put_phone"}); _ct = ctext
def ctext(im, x, y, s, z, col, w=900, chk=True):
    if chk and (len(col) < 4 or col[3] > 8): q = tw(s, z, w) / 2; G(f"{K_}「{s}」", x - q, y - z * .5, x + q, y + z * .5)
    _ct(im, x, y, s, z, col, w)
ctext, plate = G.watch(ctext, plate, tw)
borrow("hachinin_clip.py", {"bubble", "head", "endcard"}); LOGO = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "favicon.png")).convert("RGBA")
WP, TL = retime("shokuba", json.load(open(os.path.join(VD, "tl.json"), encoding="utf-8"))); K = {s["key"]: s for s in TL}; END = TL[-1]["t"][1]; FPS = 30; END_T = end_times([[c, d] for _, d, c, _, _ in K["ap_end"]["say"]], LEAD)      # 声のない間を詰めた時刻（tempo.py）
FR = sorted((int(os.path.basename(f)[1:-4]), f) for f in glob.glob(os.path.join(SRC, "f*.png"))); FN = np.array([a for a, _ in FR]); _im = {}
def load(p):
    if p not in _im: _im.clear(); _im[p] = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    return _im[p].copy()
def crisp(im, A):
    """スクリーン・パソコン・手に持つスマホに、もとの絵を重ねる（小さく書き出したコマでも、表の字とスマホの形がくっきり見える。kasane.py）"""
    for k in ("_scr", "_pc"):
        if k in A: quad(im, screen(A[k][0]), A[k][1])
    phones(im, A)
import koma; NEED = koma.Need()      # 動画のコマごとに、ちょうどその秒の絵を使ったか
def near(t, a, b):      # 同じ場面のコマの中で、いちばん近い1枚
    m = np.where((FN >= a * FPS - .01) & (FN < b * FPS))[0]; assert len(m), ("コマが無い", t); return FR[m[np.abs(FN[m] - t * FPS).argmin()]][1]
def subtitle(im, t, s):
    x = next((x for x in s["say"] if x[0] <= t < x[0] + x[1] + .10), None)
    if not x: return
    tx = x[2].rstrip("、。"); z = 78
    while tw(tx, z) > 760: z -= 2
    y = SAFE[1] + (z + 72) / 2 + 2; plate(im, W / 2, y, tw(tx, z) + 90, z + 72, OR if s["ng"] else GR, 235); ctext(im, W / 2, y - 2, tx, z, WHITE)      # 天井の所（下に出すと、人の顔とスマホがかくれる）
# ふきだし: (出す割合, 頭からの高さ, 字の大きさ)。スクリーンの字にかからないよう、小さめにして、出る時をずらす
BUB = {("kiku", 0): (.02, -128, 58), ("kiku", 1): (.52, -120, 58), ("tanomu", 0): (.04, -128, 58), ("tanomu", 1): (.46, -150, 58), ("nyu", 0): (.10, -88, 48), ("keisan", 0): (.46, -90, 62), ("awateru", 0): (.03, -128, 58), ("awateru", 1): (.48, -140, 58), ("qr", 0): (.58, -88, 50), ("mina", 0): (.40, -140, 60), ("uteru", 0): (.55, -150, 64)}
META = json.load(open(os.path.join(APP, "meta.json"))); KS = 780 / META["vw"]; PW, PY = PHONE_W, PHONE_CY; QR_UP = .86      # KS＝アプリの画面の1px → 絵のpx
def app_bg():
    global BG
    if BG is None: a, b = K["mina"]["t"]; BG = Image.blend(load(near(b - .05, a, b)).convert("RGB").filter(ImageFilter.GaussianBlur(34)), Image.new("RGB", (W, H), (10, 58, 68)), .62).convert("RGBA")
    return BG.copy()
BG = None
def scr(im, s, dx=0, dy=0, tap=None):
    """画面の絵 s（幅780）をスマホに入れて置く。tap=(x, y, 進み) は指で押した所（アプリの画面の座標）。返すのは、画面の座標 → 絵の場所"""
    if abs(dy) < 1: G(f"{K_}のスマホ", W / 2 - PW / 2, PY - PW * 1.03, W / 2 + PW / 2, PY + PW * 1.03)
    SC["_dyn"] = s; PC.pop(("_dyn", PW), None); put_phone(im, "_dyn", PW, W / 2 + dx, PY + dy); k = (PW - 2 * round(PW * .035)) / META["vw"]; ox, oy = W / 2 + dx - PW / 2 + round(PW * .035), PY + dy - PW * 1.03 + round(PW * .035) + round(PW * .10); P = lambda x, y: (ox + x * k, oy + y * k)
    if tap and 0 <= tap[2] < 1: x, y = P(*tap[:2]); r = 30 + 34 * tap[2]; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((x - r, y - r, x + r, y + r), fill=(*OR, int(170 * (1 - tap[2]))), outline=(*OR, int(255 * (1 - tap[2]))), width=6); im.alpha_composite(ov)
    return P
def ring(im, P, x0, y0, x1, y1, col, q, w=8):
    """行を囲む枠（字にかからないよう、行の外がわに）"""
    if q > 0: a, b = P(x0, y0), P(x1, y1); g = 14 * (1 - q); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((a[0] - g, a[1] - g, b[0] + g, b[1] + g), 20, outline=(*col, int(255 * q)), width=w); im.alpha_composite(ov)
def team_view(z):
    """チーム順位: メダルの列はそのまま、名前と点数の所だけが入れかわる。z<0＝点数が入った所（並びは前のまま）・0〜1＝若手の行が上へ、社長の行が下へ"""
    s = screen("team0").copy(); f = screen("team"); x0 = int(62 * KS); (y0, h), (y1, _) = META["team"][:2]; q = lambda y: int(round(y * KS)); A, B = (f.crop((x0, q(y) + 3, 780, q(y + h) - 3)) for y in (y0, y1)); z = max(0., min(1., z)); z = z * z * (3 - 2 * z); d = ImageDraw.Draw(s); d.rectangle((x0, q(y0) + 3, 780, q(y1 + h) - 3), fill=WHITE); s.paste(B, (x0, q(y0 + (y1 - y0) * z) + 3)); s.paste(A, (x0, q(y1 - (y1 - y0) * z) + 3))
    if 0 < z < 1: d.rounded_rectangle((x0 - 8, q(y1 - (y1 - y0) * z), 772, q(y1 - (y1 - y0) * z + h)), 18, outline=(230, 0, 18), width=6)
    return s
def app(k, u, d):
    """アプリの画面（本物の絵を、押す所・変わる所が分かるように動かす）"""
    im = app_bg()
    if k == "ap_calc": scr(im, screen("calc"), 0, 1100 * (1 - ease(u / .45))); head(im, "そこで、まじゃすこ", "ダウンロードなしで、すぐ使える", u - .1)
    elif k == "ap_tie":      # さっきの表と同じ点数。2人とも＋35.0・合計は0
        P = scr(im, screen("tie")); T = META["tie"]; ring(im, P, 5, T[0][0] + 1, META["vw"] - 5, T[1][0] + T[1][1] - 1, OR, ease((u - .30) / .2)); head(im, "同点でも、ウマオカまで計算", "35,000点が2人 → どちらも ＋35.0", u); z = ease((u - 1.30) / .22)
        if z > 0: y = P(0, T[3][0] + T[3][1])[1] + 150 + 24 * (1 - z); al = int(255 * z); plate(im, W / 2, y, 760, 206, WHITE, int(250 * z), 26); ctext(im, W / 2, y - 52, "35.0 ＋ 35.0 － 20.0 － 50.0", 46, (*INK, al)); ctext(im, W / 2 + 34, y + 38, "合計 0", 96, (28, 125, 84, al)); dr = ImageDraw.Draw(im); x = W / 2 - 200; dr.line([(x - 30, y + 40), (x - 8, y + 64), (x + 36, y + 10)], fill=(28, 125, 84, al), width=16, joint="curve")
    elif k == "ap_team":
        s_ = screen("team0") if u < .45 else team_view((u - .85) / .45) if u < 1.30 else screen("team"); P = scr(im, s_); y, h = META["team"][0]; ring(im, P, 5, y + 1, META["vw"] - 5, y + h - 1, (230, 0, 18), ease((u - 1.32) / .2)); head(im, "点数が入ると…" if u < .85 else "若手チームが、1位に！", "チームの順位も、その場で変わる", u if u < .85 else 9)
    else:      # ap_same: 小林を押す → 選べる。同じチームの中村を押す → 断られる
        t0, t1 = .42, 1.30; n = "same0" if u < t0 + .10 else "same1" if u < t1 + .10 else "same2"; c = META["chip"][0 if u < 1.0 else 1]; q = max(0, 1 - (u - t1 - .10) / .35) if u > t1 + .10 else 0; P = scr(im, screen(n), 11 * q * math.sin(u * 60), 0, (*c, (u - (t0 if u < 1.0 else t1)) / .32))
        if n == "same2": x0, y0, x1, y1 = META["toast"]; ring(im, P, x0 - 2, y0 - 3, x1 + 2, y1 + 3, OR, ease((u - t1 - .18) / .2))
        head(im, "味方同士は、選べない", "チームを決めておけば、入力まちがいなし", u)
    return im
def comp(t):
    global K_
    s = next((s for s in TL if s["t"][0] <= t < s["t"][1]), TL[-1]); k = s["key"]; a, b = s["t"]; u, d = t - a, b - a; K_ = k
    if k in ("ap_calc", "ap_tie", "ap_team", "ap_same"): return app(k, u, d).convert("RGB")
    p = near(t, a, b); NEED.got(t, koma.num(p, FPS), FPS); im = load(p); A = json.load(open(p[:-4] + ".json")); crisp(im, A)
    if k == "ap_end": endcard(im, u, T=END_T); return im.convert("RGB")
    for j, (who, tx) in enumerate(s["bub"]):
        q, dy, z = BUB[k, j]; end = next((BUB[k, i][0] for i in range(j + 1, len(s["bub"]))), 9) * d - .05
        if u > q * d: bubble(im, A.get(who), tx, u - q * d, z, dy, till=end - q * d)
    if k == "qr" and u > QR_UP * d: z = (u - QR_UP * d) / ((1 - QR_UP) * d); im = Image.blend(im, app_bg(), ease(z)); scr(im, screen("team0"), 0, 1150 * (1 - ease(z)))      # 開いた画面が、次の場面のスマホへつながる
    else: subtitle(im, t, s)
    return im.convert("RGB")
def audio(path):
    SR = SK.SR; N = int(END * SR); v = np.zeros(N)
    for s in TL:
        for a, du, c, q, j in s["say"]: x = SK.decode(os.path.join(VD, "voice", f"s{q:02d}_{j}.wav"), SR); i = int(a * SR); x = x[:N - i]; v[i:i + len(x)] += x
    v *= .9 / (np.abs(v).max() + 1e-9); at = lambda k, r=0.0: K[k]["t"][0] + (K[k]["t"][1] - K[k]["t"][0]) * r; old = lambda k, x: WP.new(K[k]["old"][0] + x)      # old＝3Dの動きに合わせる音（動きを作った時の、場面の頭からの秒）
    cues = [FO.cue(at("nyu", .06 + .055 * i), "タップ", -8) for i in range(9)] + [FO.cue(at("keisan", .04 + .10 * i), "タップ", -3) for i in range(5)]
    cues += [FO.cue(at(k) + x, "めくる", -2) for k, x in (("ap_calc", 0), ("ap_tie", 1.30), ("ap_team", .85))] + [FO.cue(old(k, x), "めくる", -2) for k, x in (("tanomu", .95), ("tanomu", .68 * 3.75), ("qr", .65))] + [FO.cue(at("ap_same") + x, "タップ", 2) for x in (.42, 1.30)] + [FO.cue(old("uteru", .96), "牌", 5), FO.cue(old("uteru", 1.10), "拍手", -7), FO.cue(at("ap_end") + .05, "拍手", -2), FO.cue(at("ap_end") + END_T["まじゃすこ"] + CLICK, "クリック")]
    q = np.arange(int(.38 * SR)) / SR; buzz = (np.sign(np.sin(math.tau * 185 * q)) * .5 + np.sin(math.tau * 185 * q) * .5) * np.exp(-5 * q) * np.minimum(1, q / .005)      # 「ブッ」（自分で作った音）: 表計算がこわれた瞬間
    cues += [(old(k, x), buzz, g, "onset") for k, x, g in (("ss_tie", .30 * 2.73, -17), ("awateru", .34 * 2.66, -19), ("ss_same", .43 * 3.88, -17))] + [(at("ap_same") + 1.42, buzz, -22, "onset")]; bed = None
    try: bed = (SK.decode(SK.fetch(os.environ.get("JS_BGM", "mixkit-silver-lining-1191")), SR), 0.0, 0.0)
    except Exception as e: print("曲なし", e)
    y = SK.mix(END, v, bed, cues, [], bed_db=-17)[:N]; y[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); SK.write_wav(path, y / (np.abs(y).max() + 1e-9) * .9, SR)
def tempo_(): return tempo_check({k: s["t"] for k, s in K.items()}, [(a, d, c, s["key"]) for s in TL for a, d, c, _, _ in s["say"]], ("kiku", "nyu", "ss_tie", "awateru", "ss_same", "ap_tie", "qr", "ap_team", "ap_same", "uteru", "zen", "tanomu"))
if __name__ == "__main__":
    only = os.environ.get("SC_AT", "")
    if only:
        for x in only.split(","): k, u = (x.split(":") + [".6"])[:2]; a, b = K[k]["t"]; comp(a + (b - a) * float(u)).resize((432, 768)).save(os.path.join(os.path.dirname(OUTMP4), f"sc_{k}_{u}.png"))
        G.report(); tempo_(); print(round(END, 1)); sys.exit(0)
    wav = OUTMP4 + ".wav"; audio(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(RATE), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTMP4], stdin=subprocess.PIPE)
    for f in range(int(END * RATE)): ff.stdin.write(comp(f / RATE).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); G.report(); SK.voice_check(OUTMP4, [(a, d, c, os.path.join(VD, "voice", f"s{q:02d}_{j}.wav")) for s in TL for a, d, c, q, j in s["say"]]); tempo_(); dark_check(dict(FR)); cut_check([f for _, f in FR]); NEED.report(); print("ok", round(END, 1), "秒")

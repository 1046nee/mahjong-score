# -*- coding: utf-8 -*-
"""「全自動卓の中」（taku3d.py のコマ）に字と音をのせ、最後にまじゃすこの紹介をつなげて mp4 にする。
  NOTO_JP_STATIC=… SHEET_HOOK=<スコア表の絵> SOUND_CACHE=… python3.13 tools/b3d/taku_clip.py <コマ> <卓の声(jansou_voice)> <足した声(taku_voice)> <アプリの画面> <締めのコマ(jansoucut3d の ap_end)> <sim.npz> <出力.mp4> [毎秒のコマ数]
部品の名前の札・字幕は jansou_clip.py、スマホ・題字・締めは jansoucut_clip.py と hachinin_clip.py の関数を借りる（見た目をそろえる）
"""
import ast, glob, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_clip as MC, sfx, soundkit as SK, foley as FO
from make_clip import W, H
from ending import end_times
from safe import SAFE, BTN, Guard, PHONE_W, PHONE_CY, dark_check, cut_check
from sheet_hook import Hook
SRC, VD, VD2, APP, ENDF, SIM, OUTMP4 = sys.argv[1:8]; RATE = int(sys.argv[8]) if len(sys.argv) > 8 else 15
GR, OR, INK, WHITE, RED, GN = (14, 91, 105), (231, 86, 32), (18, 52, 59), (255, 255, 255), (201, 47, 66), (30, 150, 100); SC, PC = {}, {}; G = Guard(); K_ = ""
def borrow(fn, names):
    t = ast.parse(open(os.path.join(HERE, fn), encoding="utf-8").read()); t.body = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name in names]; assert len(t.body) == len(names), fn; exec(compile(t, fn, "exec"), globals())
borrow("jansoucut_clip.py", {"font", "tw", "ease", "ctext", "plate", "screen", "phone", "put_phone"}); _ct = ctext
def ctext(im, x, y, s, z, col, w=900, chk=True):
    if chk and (len(col) < 4 or col[3] > 8): q = tw(s, z, w) / 2; G(f"{K_}「{s}」", x - q, y - z * .5, x + q, y + z * .5)
    _ct(im, x, y, s, z, col, w)
borrow("hachinin_clip.py", {"bubble", "title", "head", "endcard"}); LOGO = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "favicon.png")).convert("RGBA")
TL = json.load(open(os.path.join(SRC, "timeline.json"))); FPS = TL["fps"]; K = {c["key"]: c["t"] for c in TL["cuts"]}; T3 = TL["end"]; K["outro"] = [K["outro"][0], T3]; O = lambda o: o - TL["o_hand"] + TL["hand"]; EV = {k: O(v) for k, v in TL["ev"].items() if k != "picks"}; PICKS = [O(p) for p in TL["ev"]["picks"]]; EV_BELT = .76      # ローラーについてから、角に着くまで
V1 = json.load(open(os.path.join(VD, "voice.json"), encoding="utf-8")); V2 = dict(json.load(open(os.path.join(VD2, "voice.json"), encoding="utf-8"))); KEYS = "hook title free member set hand drop drum magnet suck flip reject stack wait two rise outro".split(); LEAD = {"rise": 1.0, "hook": .25, "outro": .7, "title": .35}
SAYS = []; PAUSE = dict(jibun=.35, sheet=.55, ap_calc=.5, ap_in=.9, ap_done=.8, ap_look=.7, ap_end=1.5); t_ = T3
def put(k, L, a, f, gap):
    for j, (c, d) in enumerate(L): SAYS.append((a, d, c, k, j, f(j))); a += d + gap
for k in K: put(k, V2["title"] if k == "title" else V1[KEYS.index(k)], K[k][0] + LEAD.get(k, .12), (lambda j: os.path.join(VD2, "voice", f"title_{j}.wav")) if k == "title" else (lambda j, k=k: os.path.join(VD, "voice", f"s{KEYS.index(k):02d}_{j}.wav")), .08)
for k, p in PAUSE.items(): d = sum(x[1] for x in V2[k]) + .06 * (len(V2[k]) - 1) + p; K[k] = [t_, t_ + d]; put(k, V2[k], t_ + .12, lambda j, k=k: os.path.join(VD2, "voice", f"{k}_{j}.wav"), .06); t_ += d
END = t_; say_t = lambda k, j=0: next(s[0] for s in SAYS if s[3] == k and s[4] == j); END_T = end_times(V2["ap_end"])
FR = sorted((int(os.path.basename(f)[1:-4]), f) for f in glob.glob(os.path.join(SRC, "f*.png"))); FN = np.array([a for a, _ in FR]); FE = sorted(glob.glob(os.path.join(ENDF, "f*.png")))[1:]; _im = {}
def load(p):
    if p not in _im: _im.clear(); _im[p] = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    return _im[p].copy()
def near(t): return FR[int(np.abs(FN - t * FPS).argmin())][1]
def fade(t, a, b, r=.22): return max(0., min(1., (t - a) / r, (b - t) / r))
def label(im, A, t, key, tx, a, b, dx, dy, col=GR, size=54):
    """部品の名前: 白い板から、指す場所へ細い線"""
    k = fade(t, a, b); p = A.get(key)
    if k <= 0 or not p: return
    al = int(255 * k); x, y = p[0] * W, p[1] * H; w, h = tw(tx, size) + 64, size + 46; cx = max(SAFE[0] + w / 2, min(BTN[0] - w / 2, x + dx)); cy = max(SAFE[1] + h / 2, min(1262, y + dy)); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); d.line((cx, cy, x, y), fill=(255, 255, 255, al), width=7); d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 255, 255, al)); d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(*col, al)); im.alpha_composite(ov); plate(im, cx, cy, w, h, WHITE, al); ctext(im, cx, cy - 2, tx, size, (*col, al))
def subtitle(im, t):
    s = next((s for s in SAYS if s[0] <= t < s[0] + s[1] + .12), None)
    if not s or s[3] == "ap_end" or (s[3].startswith("ap_")): return
    tx = s[2].rstrip("、。"); z = 78
    while tw(tx, z) > 760: z -= 2
    plate(im, W / 2, 368 if s[3] == "sheet" else 1410, tw(tx, z) + 90, z + 72, OR if s[3] in ("jibun", "sheet") else GR, 235); ctext(im, W / 2, (368 if s[3] == "sheet" else 1410) - 2, tx, z, WHITE)
HOOK = Hook(os.environ["SHEET_HOOK"]) if os.environ.get("SHEET_HOOK") else None; BG = None
def phone_scene(name, big, small, u, sub=None):
    global BG
    if BG is None: BG = Image.blend(load(FE[0]).convert("RGB").filter(ImageFilter.GaussianBlur(34)), Image.new("RGB", (W, H), (10, 58, 68)), .62).convert("RGBA")
    im = BG.copy(); put_phone(im, name, PHONE_W, W / 2, PHONE_CY + 40 * (1 - ease(u / .3))); head(im, big, small, u); return im
def comp(t):
    global K_
    k = next((k for k, (a, b) in K.items() if a <= t < b), "ap_end"); a, b = K[k]; u, d = t - a, b - a; K_ = k
    if t < T3 or k == "jibun":
        p = near(t); im = load(p); A = json.load(open(p[:-4] + ".json"))
        if k == "jibun": z = 1; w_, h_ = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - w_) / 2, (H - h_) * .40, (W + w_) / 2, (H - h_) * .40 + h_))
        label(im, A, t, "under", "次に使う牌", .9, K["hook"][1] - .5, 230, 330, OR)
        q = fade(t, K["title"][0] + .15, K["title"][1] + 1.5, .3)
        if q > 0: plate(im, W / 2, 384, 800, 178, WHITE, int(248 * q)); ctext(im, W / 2, 380, "全自動卓の中", 112, (*INK, int(255 * q)))
        label(im, A, t, "drumA", "ドラム", say_t("drum") + .3, K["drum"][1] - .1, 210, -520); label(im, A, t, "mag1", "磁石", say_t("magnet", 1), K["magnet"][1] - .05, 230, 330, OR); label(im, A, t, "wheel", "吸い込み口", say_t("suck") + .25, K["suck"][1] - .2, 200, -480)
        label(im, A, t, "mid2", "真ん中の線", say_t("flip") + .75, K["flip"][1], 60, -400, (150, 110, 10), 48); label(im, A, t, "mag2", "磁石", say_t("flip", 1), K["flip"][1], 60, 330, OR, 48); label(im, A, t, "mid3", "逆さま", say_t("reject") + .2, EV["reject"] + .1, 0, -400, RED)
        q = fade(t, K["flip"][0] + .3, K["reject"][1] - .1)
        if q > 0: plate(im, W / 2, 332, 640, 62, (16, 22, 26), int(190 * q), 10); ctext(im, W / 2, 330, "※ この見分け方をする機種の場合", 36, (255, 255, 255, int(255 * q)), 700)
        label(im, A, t, "wallA", "17枚 × 2段", say_t("stack", 1), K["stack"][1] - .1, 60, 330, GN); label(im, A, t, "btn", "ボタン", say_t("rise") + .5, EV["btn"] + .35, 520 - A.get("btn", [0])[0] * W, -900, OR)
        for q in range(2):      # ボタンが押された合図: 広がる光の輪
            u_ = (t - EV["btn"] - .22 * q) / .5
            if 0 < u_ < 1 and "btn" in A: x, y = A["btn"][0] * W, A["btn"][1] * H; r = 18 + 74 * ease(u_); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((x - r, y - r * .62, x + r, y + r * .62), outline=(*OR, int(255 * (1 - u_))), width=9); im.alpha_composite(ov)
        label(im, A, t, "topset", "今の局の牌", say_t("two") + .1, K["two"][1] - .1, 540 - A.get("topset", [0])[0] * W, -900, OR, 50); label(im, A, t, "lowset", "次の局の牌", K["wait"][0] + 1.35, K["two"][1] - .1, 230, 330, GN, 50)
        subtitle(im, t); return im.convert("RGB")
    if k == "sheet": im = HOOK(u, d, say_t("sheet", 1) - a); subtitle(im, t); return im.convert("RGB")
    if k == "ap_calc": return phone_scene("in0", "そこで、まじゃすこ", "ダウンロードなしで、すぐ使える", u).convert("RGB")
    if k == "ap_in": n = min(4, int(max(0, u - .35) / (d - .8) * 5)); return phone_scene(f"in{n}", "点数を入れるだけ", "卓に出ている、最後の点数", u + 1).convert("RGB")
    if k == "ap_done": return phone_scene("done", "スコア計算も、全自動", "順位も合計も、すぐ出る", u).convert("RGB")
    if k == "ap_look": return phone_scene("stats2", "これまでの成績も", "全員のスマホで見られる", u).convert("RGB")
    im = load(FE[min(len(FE) - 1, int(u / d * len(FE)))]); endcard(im, u, "麻雀のスコア記録は", T=END_T); return im.convert("RGB")
def audio(path):
    SR = SK.SR; N = int(END * SR); v = np.zeros(N)
    for a, du, c, k, j, f in SAYS: x = SK.decode(f, SR); i = int(a * SR); x = x[:N - i]; v[i:i + len(x)] += x
    v *= .9 / (np.abs(v).max() + 1e-9); Z = np.load(SIM); ACC = {k: np.linalg.norm(np.diff(Z[k + "_pos"].astype(float), 2, axis=0), axis=2) * 30 for k in "AM"}
    BANK = [FO.sound("牌")[0] for _ in range(4)]; hits = np.zeros(N); rng = np.random.default_rng(5)
    def rattle(t0, t1, f0, gain, cap, w="M"):      # 牌の音は、物理計算でぶつかった瞬間に鳴らす
        acc = ACC[w]
        for f in range(max(0, int(f0)), min(len(acc) - 1, int(f0 + (t1 - t0) * 30))):
            for i in np.argsort(-acc[f])[:cap]:
                if acc[f][i] < .28: break
                q = int((t0 + (f - f0 + rng.random()) / 30) * SR); x = BANK[int(rng.integers(4))] * min(1, acc[f][i] / 1.6) * gain
                if 0 <= q < N: x = x[:N - q]; hits[q:q + len(x)] += x
    rattle(0, K["hook"][1], EV["mix0"] * 30, .10, 3); far = np.convolve(hits, np.ones(9) / 9, "same"); hits[:] = 0      # 外から聞くと、こもった音
    rattle(EV["b0"], EV["drop"], 0, .20, 3, "A"); rattle(EV["drop"], K["drum"][1], (EV["drop"] - EV["b0"]) * 30, .34, 5, "A"); rattle(K["drum"][1], K["stack"][1], (K["drum"][1] - EV["b0"]) * 30, .10, 2, "A")
    rattle(EV["tsb"], EV["tsb"] + 6.6, 0, .24, 4); rattle(EV["tsb"] + 6.6, T3, 198, .06, 2); fx = far + hits; fx /= max(1, np.abs(fx).max() / .8)
    cues = [(p + EV_BELT, BANK[n % 4], -24 if K["suck"][0] < p < K["wait"][0] else -30, "onset") for n, p in enumerate(PICKS) if n % 3 == 0] + [(EV["up"] + .78, BANK[0], -8, "onset"), FO.cue(K["sheet"][0] + .3, "鉛筆"), FO.cue(K["ap_end"][0] + .05, "拍手", -3)] + [FO.cue(K["ap_in"][0] + .35 + i * (K["ap_in"][1] - K["ap_in"][0] - .8) / 5, "タップ") for i in range(1, 5)] + [FO.cue(K[k][0], "めくる") for k in ("ap_calc", "ap_done", "ap_look")]
    try: cues.append((EV["btn"], SK.decode(SK.fetch("mixkit-2579"), SR), -10, "onset"))
    except Exception as e: print("ボタンの音なし", e)
    bed = None
    try: bed = (SK.decode(SK.fetch(os.environ.get("JS_BGM", "mixkit-silver-lining-1191")), SR), 0.0, 0.0)
    except Exception as e: print("曲なし", e)
    y = SK.mix(END, v, bed, cues, [], bed_db=-17)[:N]; y = y + fx[:len(y)]; y[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); SK.write_wav(path, y / (np.abs(y).max() + 1e-9) * .9, SR)
if __name__ == "__main__":
    only = os.environ.get("TC_AT", "")
    if only:
        for x in only.split(","): k, u = (x.split(":") + [".6"])[:2]; a, b = K[k]; comp(a + (b - a) * float(u)).resize((432, 768)).save(os.path.join(os.path.dirname(OUTMP4), f"tc_{k}_{u}.png"))
        G.report(); print(round(END, 1)); sys.exit(0)
    wav = OUTMP4 + ".wav"; audio(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(RATE), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTMP4], stdin=subprocess.PIPE)
    for f in range(int(END * RATE)): ff.stdin.write(comp(f / RATE).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); G.report(); dark_check(dict(FR)); cut_check([f for _, f in FR]); print("ok", round(END, 1), "秒")

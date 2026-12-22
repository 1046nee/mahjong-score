# -*- coding: utf-8 -*-
"""「親戚16人でチーム戦」（shinseki3d.py のコマ）に、字幕・音・まじゃすこの紹介をのせて mp4 にする。
  NOTO_JP_STATIC=… SOUND_CACHE=… python tools/b3d/shinseki_clip.py <コマのフォルダ,…> <声のフォルダ> <アプリの画面のフォルダ> <出力.mp4> [毎秒のコマ数]   （HN_AT=場面,場面 で静止画だけ）
字の板・スマホ・ふきだしは jansoucut_clip.py の関数を借りる。
"""
import ast, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_clip as MC, sfx, soundkit as SK
from make_clip import W, H
DIRS, VDIR, APP, OUTMP4 = sys.argv[1].split(","), *sys.argv[2:5]; RATE = int(sys.argv[5]) if len(sys.argv) > 5 else 30
GR, OR, INK, WHITE = (14, 91, 105), (231, 86, 32), (18, 52, 59), (255, 255, 255); TC = [(208, 52, 44), (47, 98, 192), (46, 154, 88), (226, 124, 14)]
_t = ast.parse(open(os.path.join(HERE, "jansoucut_clip.py"), encoding="utf-8").read()); _n = {"font", "tw", "ease", "ctext", "plate", "frame3d", "screen", "phone", "put_phone", "head", "bubble"}; _t.body = [x for x in _t.body if isinstance(x, ast.FunctionDef) and x.name in _n]; assert len(_t.body) == len(_n); exec(compile(_t, "jansoucut_clip.py", "exec"))
TL = json.load(open(os.path.join(DIRS[0], "timeline.json"))); FPS = TL["fps"]; VO = json.load(open(os.path.join(VDIR, "voice.json"), encoding="utf-8")); VK = {k: (n, L) for n, (k, L) in enumerate(VO)}
SHOTS = [(s["key"], *s["t"]) for s in TL["shots"]]; t_ = SHOTS[-1][2]
for k, p in {"ap_calc": .7, "ap_team": 1.0, "ap_pick": 1.1, "ap_rank": 1.2, "ap_keep": 1.2, "ap_end": 1.9}.items(): d = sum(x[1] for x in VK[k][1]) + .06 * (len(VK[k][1]) - 1) + p; SHOTS.append((k, t_, t_ + d)); t_ += d
END = t_; ST = {k: (a, b) for k, a, b in SHOTS}; SAYS = []; FR = {}; _C = {}; SC = {}; PC = {}; BG = None
for k, a, b in SHOTS:
    u = a + .12
    for j, (c, d) in enumerate(VK[k][1]): SAYS.append((u, d, c, VK[k][0], j, k)); u += d + .06
for D in DIRS:
    for f in os.listdir(D):
        if f[0] == "f" and f.endswith(".png"): FR[int(f[1:5])] = os.path.join(D, f)
LOGO = Image.open(os.path.join(APP, "logo.png")).convert("RGBA")
def app_bg():
    global BG
    if BG is None: a, b = ST["pain"]; BG = Image.blend(frame3d(b - .05, "pain", a, b).filter(ImageFilter.GaussianBlur(34)), Image.new("RGB", (W, H), (10, 58, 68)), .62).convert("RGBA")
    return BG.copy()
def app(t, k, a, b):
    im = app_bg(); u = t - a; d = b - a; PW, CY = 660, 1140
    if k == "ap_calc": put_phone(im, "teams", PW, W / 2, CY + 1100 * (1 - ease(u / .5))); head(im, "そこで まじゃすこ", "麻雀のスコア記録", u - .1)
    elif k == "ap_team": put_phone(im, "teams", PW, W / 2, CY); head(im, "チームに分ける", "何人でも、何チームでも（四麻は4チームから）", u)
    elif k == "ap_pick": n = min(5, int(u / (d - .5) * 6)); put_phone(im, ("pick0", "pick1", "pick2", "pick3", "pick4", "filled")[n], PW, W / 2, CY); head(im, "打った人を選ぶ" if n < 5 else "点数を入れるだけ", "それぞれの卓のスマホから入れられる", u)
    elif k == "ap_rank": put_phone(im, "team" if u < d * .5 else "rank", PW, W / 2, CY); head(im, "チームの順位も" if u < d * .5 else "個人の成績も", "計算は自動", u)
    elif k == "ap_keep": put_phone(im, "team", 430, W / 2 - 330 * ease((u - .3) / .45), CY + 60); put_phone(im, "stats", 430, W / 2 + 330 * ease((u - .4) / .45), CY + 60); put_phone(im, "rank", 520, W / 2, CY); head(im, "来年も見返せる", "ログインしておくと、アカウントに残る", u)
    else:
        ImageDraw.Draw(im).rectangle((0, 0, W, H), fill=(*GR, int(235 * ease(u / .3)))); q = ease(u / .4); lg = LOGO.resize((int(300 * (.8 + .2 * q)),) * 2, Image.LANCZOS); im.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(700 - lg.height / 2)))
        ctext(im, W / 2, 980, "まじゃすこ", 150, WHITE); ctext(im, W / 2, 1110, "麻雀のスコア記録", 62, (205, 233, 234), 700); plate(im, W / 2, 1290, 640, 130, OR); ctext(im, W / 2, 1288, "majasco.jp", 78, WHITE); ctext(im, W / 2, 1420, "登録なし・無料", 46, WHITE, 700)
    return im
def tag(im, x, y, c, col, r=38):
    ImageDraw.Draw(im).ellipse((x - r, y - r, x + r, y + r), fill=col, outline=WHITE, width=5); ctext(im, x, y - 1, c, int(r * 1.15), WHITE)
def heads_at(t, a, b):
    c = [k for k in FR if a * FPS <= k < b * FPS]
    if not c: return {}
    k = min(c, key=lambda q: abs(q - t * FPS)); return json.load(open(FR[k][:-4] + ".json"))
def over(im, t, k, a, b):
    u = t - a; d = b - a; q = ease((u - .15) / .3)
    if k == "new": plate(im, W / 2, 330, 960, 180, WHITE, int(245 * q)); ctext(im, W / 2, 326, "親戚16人でチーム戦", 92, (*INK, int(255 * q)))
    if k in ("t0", "t1", "t2", "t3"):
        n = int(k[1]); plate(im, W / 2, 330, (640, 640, 640, 860)[n], 150, TC[n], int(250 * q)); ctext(im, W / 2, 327, ("お父さんチーム", "お母さんチーム", "大学生チーム", "中学生＋祖父母チーム")[n], 80, (255, 255, 255, int(255 * q)))
    if k == "tables":
        for n, (x, y) in heads_at(t, a, b).items(): tag(im, x * W, y * H, "父母大中"[int(n) // 4], TC[int(n) // 4], 30)
        plate(im, W / 2, 240, 660, 140, GR, int(245 * q)); ctext(im, W / 2, 237, "4チーム × 4卓", 84, (255, 255, 255, int(255 * q)))
    if k == "prize": plate(im, W / 2, 330, 860, 150, OR, int(245 * q)); ctext(im, W / 2, 327, "お年玉は、全員に", 84, (255, 255, 255, int(255 * q)))
    if k == "pain":
        for i, (x, y, s_) in enumerate(((330, 620, "これ、7？ 1？"), (720, 480, "4枚、足すの？"))): z = ease((u - .5 - i * .7) / .25); (plate(im, x, y, tw(s_, 56) + 60, 112, WHITE, int(248 * z)), ctext(im, x, y - 2, s_, 56, (*INK, int(255 * z)))) if z > 0 else None
def subtitle(im, t):
    s = next(((c, k) for a, du, c, n, j, k in SAYS if a <= t < a + du + .10), None)
    if not s or s[1].startswith("ap_"): return
    tx = s[0].rstrip("、。"); z = 78
    while tw(tx, z) > W - 170: z -= 2
    y = 400 if s[1] == "tables" else 1480; plate(im, W / 2, y, tw(tx, z) + 90, z + 72, OR if s[1] == "pain" else GR, 238); ctext(im, W / 2, y - 2, tx, z, WHITE)
def audio(path):
    SR = SK.SR; v = np.zeros(int(END * SR))
    for a, du, c, n, j, k in SAYS: x = SK.decode(os.path.join(VDIR, "voice", f"s{n:02d}_{j}.wav"), SR); i = int(a * SR); v[i:i + len(x)] += x[:len(v) - i]
    TLINE = (ST["line"][1] - ST["line"][0]) * .42      # 着替わる時刻（shinseki3d.py の sw と同じ）
    v *= .9 / (np.abs(v).max() + 1e-9); up = lambda x, sr: np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x); ck = [up(sfx.clack(.9, p, s, .16), sfx.SR) for p, s in ((.92, 3), (1.0, 7), (1.08, 11))]
    cues = [(ST[k][0] + d, ck[i % 3], g, "onset") for i, (k, d, g) in enumerate([("line", TLINE + i * .05, -13) for i in range(4)] + [("t0", .15, -11), ("t1", .15, -11), ("t2", .15, -11), ("t3", .15, -11), ("tables", .3, -12), ("tables", .6, -13), ("ap_pick", .5, -20), ("ap_pick", .9, -20), ("ap_pick", 1.4, -20), ("ap_end", .15, -10)])]
    bed = None
    try: bed = (SK.decode(SK.fetch(os.environ.get("JS_BGM", "mixkit-silver-lining-1191")), SR), 0.0, 0.0)
    except Exception as e: print("曲なし", e)
    y = SK.mix(END, v, bed, cues, [], bed_db=-16)[:len(v)]; y[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); SK.write_wav(path, y / (np.abs(y).max() + 1e-9) * .9, SR)
def comp(t):
    k, a, b = next((s for s in SHOTS if s[1] <= t < s[2]), SHOTS[-1])
    if k.startswith("ap_"): return app(t, k, a, b).convert("RGB")
    im = frame3d(t, k, a, b).convert("RGBA"); over(im, t, k, a, b); subtitle(im, t); return im.convert("RGB")
if __name__ == "__main__":
    if os.environ.get("HN_AT"):
        for x in os.environ["HN_AT"].split(","): x, _, u = x.partition(":"); a, b = ST[x]; comp(a + (b - a) * float(u or .7)).save(os.path.join(os.path.dirname(OUTMP4), f"at_{x}.png"))
        sys.exit(0)
    wav = OUTMP4 + ".wav"; audio(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(RATE), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTMP4], stdin=subprocess.PIPE)
    for f in range(int(END * RATE)): ff.stdin.write(comp(f / RATE).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); print("ok", round(END, 1), "秒")

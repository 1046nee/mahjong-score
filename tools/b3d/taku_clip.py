# -*- coding: utf-8 -*-
"""「全自動卓の中」（taku3d.py のコマ）に字と音をのせ、最後にまじゃすこの紹介をつなげて mp4 にする。
  NOTO_JP_STATIC=… SHEET_HOOK=<スコア表の絵> SOUND_CACHE=… python3.13 tools/b3d/taku_clip.py <コマ> <卓の声(jansou_voice)> <足した声(taku_voice)> <アプリの画面> <締めのコマ(jansoucut3d の ap_end)> <sim.npz> <出力.mp4> [毎秒のコマ数] [紙とペンのコマ(taku_kami.py)]
機能の説明のあとは「スコア計算は、まだ紙とペン」（jibun の後半・kaku・toki）→「スコア計算もデジタルに」（ap_calc）→ まじゃすこの使い方、の順（2026-12-24 ユーザーの指定）
部品の名前の札・字幕は jansou_clip.py、スマホ・題字・締めは jansoucut_clip.py と hachinin_clip.py の関数を借りる（見た目をそろえる）
"""
import ast, glob, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_clip as MC, sfx, soundkit as SK, foley as FO
from make_clip import W, H
from ending import end_times, gap, CLICK
from tempo import Warp, scene, tempo_check, LEAD, GAP
from safe import SAFE, BTN, Guard, PHONE_W, PHONE_CY, dark_check, cut_check
SRC, VD, VD2, APP, ENDF, SIM, OUTMP4 = sys.argv[1:8]; RATE = int(sys.argv[8]) if len(sys.argv) > 8 else 15; KAMI = sys.argv[9] if len(sys.argv) > 9 else SRC
GR, OR, INK, WHITE, RED, GN = (14, 91, 105), (231, 86, 32), (18, 52, 59), (255, 255, 255), (201, 47, 66), (30, 150, 100); SC, PC = {}, {}; G = Guard(); K_ = ""
def borrow(fn, names):
    t = ast.parse(open(os.path.join(HERE, fn), encoding="utf-8").read()); t.body = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name in names]; assert len(t.body) == len(names), fn; exec(compile(t, fn, "exec"), globals())
borrow("jansoucut_clip.py", {"font", "tw", "ease", "ctext", "plate", "screen", "phone", "put_phone"}); _ct = ctext
def ctext(im, x, y, s, z, col, w=900, chk=True):
    if chk and (len(col) < 4 or col[3] > 8): q = tw(s, z, w) / 2; G(f"{K_}「{s}」", x - q, y - z * .5, x + q, y + z * .5)
    _ct(im, x, y, s, z, col, w)
ctext, plate = G.watch(ctext, plate, tw)
borrow("hachinin_clip.py", {"bubble", "title", "head", "endcard"}); LOGO = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "favicon.png")).convert("RGBA")
TL = json.load(open(os.path.join(SRC, "timeline.json"))); FPS = TL["fps"]; K = {c["key"]: c["t"] for c in TL["cuts"]}; T3 = TL["end"]; K["outro"] = [K["outro"][0], T3]; O = lambda o: o - TL["o_hand"] + TL["hand"]; EV = {k: O(v) for k, v in TL["ev"].items() if k != "picks"}; PICKS = [O(p) for p in TL["ev"]["picks"]]; EV_BELT = .76      # ローラーについてから、角に着くまで
KO, EVO, PICKO, T3O = K, EV, PICKS, T3; SCAN = (.43, 1.18)      # コマを描いた時の時間。SCAN＝普通の卓が透ける間（taku3d.py と同じ）
V1 = json.load(open(os.path.join(VD, "voice.json"), encoding="utf-8")); V2 = dict(json.load(open(os.path.join(VD2, "voice.json"), encoding="utf-8"))); KEYS = "hook title free member set hand drop drum magnet suck flip reject stack wait two rise outro".split()
VOI = lambda k: V2[k] if k in V2 else V1[KEYS.index(k)]; WAVF = lambda k, j: os.path.join(VD2, "voice", f"{k}_{j}.wav") if k in V2 else os.path.join(VD, "voice", f"s{KEYS.index(k):02d}_{j}.wav")      # 足した声（taku_voice.py）に同じ場面があれば、そちらを使う
MORE = {"title": .55, "rise": .60, "drop": .30}; LD = {"rise": .36}      # 声のあと・声の前に、動きを見せる秒（題字・山が上がってくる所）。ほかは tempo.TAIL・LEAD
WP = Warp([(a, b, scene([x[1] for x in VOI(k)], MORE.get(k, 0)) + LD.get(k, 0)) for k, (a, b) in KO.items()]); K = {k: [WP.new(a), WP.new(b)] for k, (a, b) in KO.items()}; T3 = WP.end; EV = {k: WP.new(v) for k, v in EVO.items()}; PICKS = [WP.new(p) for p in PICKO]
XJ = json.load(open(os.path.join(KAMI, "x.json"))); XAT = {"jibun": -XJ["cut"], "kaku": XJ["dur"]["ana"], "toki": XJ["dur"]["ana"] + XJ["dur"]["kaku"]}; KAMI_S = ("jibun", "kaku", "toki")      # 紙とペンの場面の、コマ番号 2000 からの秒
SAYS = []; PAUSE = dict(jibun=.30, kaku=.26, toki=.30, ap_calc=.28, ap_in=.50, ap_done=.36, ap_look=.34, ap_end=.80); t_ = T3      # 場面の頭 .10〜.12 ＋ 声のあと（tempo.py のめやす）
def put(k, L, a, f, gp):
    for j, (c, d) in enumerate(L): SAYS.append((a, d, c, k, j, f(j))); a += d + (gp(c) if callable(gp) else gp)
for k in K: put(k, VOI(k), K[k][0] + LEAD + LD.get(k, 0), lambda j, k=k: WAVF(k, j), GAP)
for k, p in PAUSE.items(): d = sum(x[1] + gap(k, x[0]) for x in V2[k]) - .06 + p; K[k] = [t_, t_ + d]; put(k, V2[k], t_ + LEAD, lambda j, k=k: os.path.join(VD2, "voice", f"{k}_{j}.wav"), lambda c, k=k: gap(k, c)); t_ += d
END = t_; say_t = lambda k, j=0: next(s[0] for s in SAYS if s[3] == k and s[4] == j); END_T = end_times(V2["ap_end"], LEAD); FLIP_T = say_t("ap_calc", 1) + V2["ap_calc"][1][1] * .42      # 「スコア計算も｜デジタル化して」の、｜で裏返る
import koma; ALLF = koma.load(SRC, FPS); FR = sorted((a, f) for a, f in ALLF.items() if a < 2000); FN = np.array([a for a, _ in FR]); FE = [f for _, f in sorted(koma.load(ENDF, FPS).items())]; _im = {}; NEED = koma.Need()      # FE＝締めのコマ（雀荘の動画の、締めの場面の続いたコマ）
def load(p):
    if p not in _im: _im.clear(); _im[p] = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    return _im[p].copy()
def koma_at(L, N, t, need, a, b):
    """元の秒 t の、ちょうどのコマ（koma.py）。--need の時は、秒を集めるだけ"""
    t = need.ask(t, a, b)
    if NEEDF: return None
    i = int(np.round(np.abs(np.asarray(N) / FPS - t), 5).argmin()); need.got(t, N[i], FPS); return L[i]
NEEDF = sys.argv[sys.argv.index("--need") + 1] if "--need" in sys.argv else ""      # --need <times.json>＝描く秒の一覧だけを書き出す（絵は作らない）
def obi(im, t, a=25.45, b=27.15):
    """**ベルトのしま模様のチラつきを消す**: 赤と青のしまが、1コマに半分ずつずれて流れると、色が1コマおきに入れかわって見える（2026-12-25 本番の26秒。video_check.py の「震え」が見つけた）。皿への映りこみ・奥の細いしまも同じ。
    1つ前と1つ後のコマは似ているのに、今のコマだけちがう所（＝1コマおきに入れかわる所）だけを、前後のコマと半分ずつ混ぜる。ほかの所は、さわらない"""
    z = max(0., min(1., (t - a) / .1, (b - t) / .1))
    if z <= 0: return im
    from PIL import ImageFilter
    q = lambda x: np.asarray(x.convert("RGB")).astype(np.float32); X, Y, Z = q(load(near(t - 1 / 30))), q(im), q(load(near(t + 1 / 30)))
    def bl(D): return np.asarray(Image.fromarray(np.clip(D.max(2) * 2, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BOX).filter(ImageFilter.GaussianBlur(4))).astype(np.float32) / 2
    n_, f_ = np.minimum(bl(abs(Y - X)), bl(abs(Y - Z))), bl(abs(Z - X)); w = np.clip((n_ - 1.2) / 2.0, 0, 1) * np.clip((1.05 - f_ / (n_ + 1e-3)) / .35, 0, 1); w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)).astype(np.float32)[..., None] / 255 * z
    return Image.fromarray(np.clip(Y * (1 - w) + (Y * .5 + (X + Z) * .25) * w + .5, 0, 255).astype(np.uint8)).convert("RGBA")
def near(t): return koma_at([f for _, f in FR], FN, WP.old(t), NEED, 0, T3O)
XR = sorted((a, f) for a, f in koma.load(KAMI, FPS).items() if a >= 2000); XN = np.array([a for a, _ in XR]); X0 = XJ["first"] / XJ["fps"]; XE = X0 + sum(XJ["dur"].values())
def kami(k, u): return koma_at([f for _, f in XR], XN, X0 + XAT[k] + u, NEED, X0, XE)
def owari(u): return FE[min(len(FE) - 1, int(u * 30 + .5 + 1e-4))]      # 締めのコマ＝雀荘の動画（jansoucut3d.py の ap_end）の、続いたコマ（1/30秒おき）。1コマずつ順に使う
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
    y = 372 if s[3] in KAMI_S and not (s[3] == "jibun" and s[4] == 0) else 1410      # 紙とペンの場面は、上の壁に出す（紙と手をかくさない）
    plate(im, W / 2, y, tw(tx, z) + 90, z + 72, OR if s[3] in KAMI_S and y < 1000 else GR, 235); ctext(im, W / 2, y - 2, tx, z, WHITE)
BG = None
OKB = json.load(open(os.path.join(APP, "meta.json")))["ok"]; OK_T = .26      # 「入力完了」のボタンの場所（アプリの画面の座標・幅340）と、押す印を出す秒
def app_xy(x, y): b = round(PHONE_W * .035); k = (PHONE_W - 2 * b) / 340; return W / 2 - PHONE_W / 2 + b + x * k, PHONE_CY - round(PHONE_W * 2.06) / 2 + b + round(PHONE_W * .10) + y * k
def phone_scene(name, big, small, u, sub=None):
    global BG
    if BG is None: BG = Image.blend(load(FE[0]).convert("RGB").filter(ImageFilter.GaussianBlur(34)), Image.new("RGB", (W, H), (10, 58, 68)), .62).convert("RGBA")
    im = BG.copy(); put_phone(im, name, PHONE_W, W / 2, PHONE_CY + 40 * (1 - ease(u / .3))); head(im, big, small, u); return im
FLIP = .36      # 紙 → スマホに裏返る秒
def paper(cache={}):      # 書き終わりかけのスコアシート（合計が2人分まだ）。影つき
    if not cache:
        p = Image.open(os.path.join(KAMI, "sheet.png")).convert("RGBA"); w = 690; h = round(w * p.height / p.width); p = p.resize((w, h), Image.LANCZOS); o = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); ImageDraw.Draw(o).rounded_rectangle((30, 38, 30 + w, 38 + h), 8, fill=(0, 20, 26, 150)); o = o.filter(ImageFilter.GaussianBlur(12)); o.paste(p, (30, 30)); cache["p"] = o
    return cache["p"]
def calc_scene(u, tf):
    """紙のスコアシートが、くるっと裏返って、7試合までの数字がのったアプリの画面になる（8試合目は、次の場面で入れる。入れたあとと同じ画面を先に見せると、何も変わらない）。tf＝裏返り始める秒（「デジタル化して」の所）"""
    phone_scene("rank7", "", None, 0); im = BG.copy(); p = min(1, max(0, (u - tf) / FLIP)); q = math.cos(ease(p) * math.pi); a = ease(u / .25)
    if q > 0: c = paper().rotate(-3.5 * (1 - min(1, p * 3)), Image.BICUBIC, expand=True)
    else: c = PC["rank7", PHONE_W]; z = 1 + .05 * max(0, 1 - max(0, u - tf - FLIP) / .16) * -q; c = c.resize((round(c.width * z), round(c.height * z)), Image.LANCZOS) if z > 1.002 else c
    w = max(8, round(c.width * abs(q)))
    if w < c.width - 1: c = c.resize((w, c.height), Image.LANCZOS); dk = Image.new("RGBA", c.size, (0, 0, 0, 0)); dk.paste((0, 24, 30, round(120 * (1 - abs(q)))), (0, 0), c.getchannel("A")); c = Image.alpha_composite(c, dk)      # 横を向くほど暗く
    im.alpha_composite(c, (round(W / 2 - w / 2), round(PHONE_CY + 120 * (1 - a) - c.height / 2))); from safe import HEAD_BIG, HEAD_SMALL
    ctext(im, W / 2, HEAD_BIG, "スコア計算も、デジタルに", 70, (*WHITE, int(255 * ease((u - .05) / .22)))); k = ease((u - tf - .20) / .2); ctext(im, W / 2, HEAD_SMALL, "自動で、記録してくれる", 36, (205, 233, 234, int(255 * k)), 700) if k > 0 else None; return im
COL, COLY = ((188, 323), (328, 461), (466, 601), (606, 740)), (178, 1516)      # 成績の画面（stats2）の、1人ずつの列（780幅の絵の中）
def look_scene(u, d, tl):
    """成績の表: 「全員の成績が」で、4人の列を左から順に光らせ、最後に4人とも光る（tl＝その声の始まり）"""
    im = phone_scene("stats2", "1人が記録すれば", "全員の成績が、自動でたまる", u); b = round(PHONE_W * .035); k = (PHONE_W - 2 * b) / 780; x0, y0 = W / 2 - PHONE_W / 2 + b, PHONE_CY - round(PHONE_W * 2.06) / 2 + b + round(PHONE_W * .10); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(ov)
    for i, (l, r) in enumerate(COL):
        v = ease((u - tl - .20 * i) / .12); q = v * (1 if u > tl + .95 else max(.0, 1 - max(0, u - tl - .20 * i - .16) / .12))
        if u > tl + .95: q = ease((u - tl - .95) / .15)
        if q > .02: g.rounded_rectangle((x0 + l * k, y0 + COLY[0] * k, x0 + r * k, y0 + COLY[1] * k), 10, outline=(*OR, int(255 * q)), width=6)
    im.alpha_composite(ov); return im
def comp(t):
    global K_
    k = next((k for k, (a, b) in K.items() if a <= t < b), "ap_end"); a, b = K[k]; u, d = t - a, b - a; K_ = k
    if k in KAMI_S and (k != "jibun" or u >= XJ["cut"]): im = load(kami(k, u)); subtitle(im, t); return im.convert("RGB")
    if t < T3 or k == "jibun":
        p = near(t); im = obi(load(p), t); A = json.load(open(p[:-4] + ".json"))
        label(im, A, t, "under", "次に使う牌", WP.new(SCAN[1]) + .02, K["hook"][1] - .5, 230, 330, OR)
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
    if k == "ap_calc": return calc_scene(u, FLIP_T - a).convert("RGB")
    if k == "ap_in":
        n = min(4, int(max(0, u - .35) / (d - .8) * 5)); im = phone_scene(f"in{n}", "点数を入れるだけ", "卓に出ている、最後の点数", u + 1); q = (u - (d - OK_T)) / OK_T      # 終わりに「入力完了」を押す
        if q > 0: x, y = app_xy((OKB[0] + OKB[2]) / 2, (OKB[1] + OKB[3]) / 2); r = 34 + 46 * q; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((x - r, y - r, x + r, y + r), fill=(*OR, int(170 * (1 - q))), outline=(*OR, int(255 * (1 - q))), width=7); im.alpha_composite(ov)
        return im.convert("RGB")
    if k == "ap_done": return phone_scene("done", "スコアも順位も、全自動", "合計も、すぐ出る", u).convert("RGB")
    if k == "ap_look": return look_scene(u, d, say_t("ap_look", 1) - a).convert("RGB")
    im = load(owari(u)); endcard(im, u, "麻雀のスコア記録は", T=END_T); return im.convert("RGB")
def fuwa(SR):
    """光の線が通って、卓が透ける音（自分で作った、やわらかい風の音。低い → 高い）"""
    n = int(.66 * SR); r = np.random.default_rng(3).normal(size=n); f = np.fft.rfftfreq(n, 1 / SR); F = np.fft.rfft(r); band = lambda a, b: np.fft.irfft(F * np.exp(-((np.log2(np.maximum(f, 1)) - math.log2(math.sqrt(a * b))) / (math.log2(b / a) / 2)) ** 2), n); k = np.linspace(0, 1, n); lo, hi = band(260, 800), band(800, 2400); y = lo / np.abs(lo).max() * (1 - k) + hi / np.abs(hi).max() * k * .8; q = np.arange(n) / SR; return y * np.sin(math.pi * k) ** 1.4 + .10 * np.sin(math.tau * (420 * q + 330 * q * q)) * np.sin(math.pi * k) ** 2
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
                q = int(WP.new(t0 + (f - f0 + rng.random()) / 30) * SR); x = BANK[int(rng.integers(4))] * min(1, acc[f][i] / 1.6) * gain
                if 0 <= q < N: x = x[:N - q]; hits[q:q + len(x)] += x
    rattle(0, KO["hook"][1], EVO["mix0"] * 30, .10, 3); far = np.convolve(hits, np.ones(9) / 9, "same"); hits[:] = 0      # 外から聞くと、こもった音
    rattle(EVO["b0"], EVO["drop"], 0, .20, 3, "A"); rattle(EVO["drop"], KO["drum"][1], (EVO["drop"] - EVO["b0"]) * 30, .34, 5, "A"); rattle(KO["drum"][1], KO["stack"][1], (KO["drum"][1] - EVO["b0"]) * 30, .10, 2, "A")
    rattle(EVO["tsb"], EVO["tsb"] + 6.6, 0, .24, 4); rattle(EVO["tsb"] + 6.6, T3O, 198, .06, 2); fx = far + hits; fx /= max(1, np.abs(fx).max() / .8); dk = np.ones(N)      # 声が出ている間は、牌の音を下げる（落ちる音で、声が聞きとりにくかった）
    for a, du, *_ in SAYS: dk[int(a * SR):int((a + du) * SR)] = .42
    m = int(.06 * SR); fx *= np.convolve(np.pad(dk, m // 2, mode="edge"), np.ones(m) / m, "valid")[:N]
    cues = [(p + EV_BELT, BANK[n % 4], -24 if K["suck"][0] < p < K["wait"][0] else -30, "onset") for n, p in enumerate(PICKS) if n % 3 == 0] + [(EV["up"] + .78, BANK[0], -8, "onset"), FO.cue(K["jibun"][0] + XJ["cut"], "めくる"), FO.cue(K["jibun"][0] + XJ["cut"] + .4, "鉛筆", -5), FO.cue(K["kaku"][0] + .1, "鉛筆", 2), FO.cue(K["toki"][0] + .2, "鉛筆", -6), FO.cue(K["ap_end"][0] + .05, "拍手", -3), FO.cue(K["ap_end"][0] + END_T["まじゃすこ"] + CLICK, "クリック")] + [FO.cue(K["ap_in"][0] + .35 + i * (K["ap_in"][1] - K["ap_in"][0] - .8) / 5, "タップ") for i in range(1, 5)] + [FO.cue(K["ap_in"][1] - OK_T, "タップ", 4)] + [FO.cue(x, "めくる") for x in (FLIP_T, K["ap_done"][0], K["ap_look"][0])] + [FO.cue(say_t("ap_look", 1) + .20 * i, "タップ", -6) for i in range(4)]
    try: cues.append((EV["btn"], SK.decode(SK.fetch("mixkit-2579"), SR), -10, "onset"))
    except Exception as e: print("ボタンの音なし", e)
    cues.append((WP.new(sum(SCAN) / 2), fuwa(SR), -15, "peak"))
    bed = None
    try: bed = (SK.decode(SK.fetch(os.environ.get("JS_BGM", "mixkit-silver-lining-1191")), SR), 0.0, 0.0)
    except Exception as e: print("曲なし", e)
    y = SK.mix(END, v, bed, cues, [], bed_db=-17)[:N]; y = y + fx[:len(y)]; y[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); SK.write_wav(path, y / (np.abs(y).max() + 1e-9) * .9, SR)
if __name__ == "__main__":
    only = os.environ.get("TC_AT", "")
    if only:
        for x in only.split(","): k, u = (x.split(":") + [".6"])[:2]; a, b = K[k]; comp(a + (b - a) * float(u)).resize((432, 768)).save(os.path.join(os.path.dirname(OUTMP4), f"tc_{k}_{u}.png"))
        G.report(); tempo_check(K, SAYS, ("title", "rise", "ap_in", "jibun", "drop")); print(round(END, 1)); sys.exit(0)
    if NEEDF:
        for f in range(int(END * RATE)):
            t = f / RATE; k = next((k for k, (a, b) in K.items() if a <= t < b), "ap_end"); u = t - K[k][0]
            if k in KAMI_S and (k != "jibun" or u >= XJ["cut"]): kami(k, u)
            elif t < T3 or k == "jibun": near(t)
        NEED.save(NEEDF); sys.exit(0)
    wav = OUTMP4 + ".wav"; audio(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(RATE), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTMP4], stdin=subprocess.PIPE)
    for f in range(int(END * RATE)): ff.stdin.write(comp(f / RATE).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); G.report(); SK.voice_check(OUTMP4, [(a, d, c, f) for a, d, c, k, j, f in SAYS]); tempo_check(K, SAYS, ("title", "rise", "ap_in", "jibun", "drop")); dark_check(dict(FR)); dark_check(dict(XR)); cut_check([f for _, f in FR]); NEED.report(); print("ok", round(END, 1), "秒")

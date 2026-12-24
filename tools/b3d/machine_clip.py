# -*- coding: utf-8 -*-
"""「点数計算マシン」（machine3d.py のコマ）に、題・玉の上の点数・スマホ・音・締めをのせて mp4 にする。
  NOTO_JP_STATIC=… SOUND_CACHE=… python3.13 tools/b3d/machine_clip.py <コマのフォルダ,…> <締めの声のフォルダ> <アプリの画面(daihon_appshot.py machine)> <締めの絵(jansoucut3d の ap_end)> <domino.npz> <出力.mp4> [毎秒のコマ数]
  MC_AT=秒,秒,…    静止画だけ（出力のとなりに at_秒.png）
**声は最後の締めだけ**（2026-12-24 ユーザーの指定）。話は、玉の上の数字・短い字・音で伝える。秒と道は machine_t.py（3Dと同じ数字を使うので、字が玉からずれない）
音: 前半は、その場の物の音（倒れる牌・水・ひづめ）が主役で、曲は小さい。水の中では曲もこもる → **水面を出る瞬間（T_OUT）に、曲の盛り上がりの頭を合わせる**。最後の玉が画面に入る 48.1秒も、同じ曲の区切り（4小節ごと）
"""
import ast, bisect, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_clip as MC, soundkit as SK, foley as FO, koma, machine_t as M
from make_clip import W, H
from ending import end_times, gap, CLICK
from tempo import LEAD
from safe import SAFE, BTN, Guard, PHONE_W, PHONE_CY, dark_check, cut_check
DIRS, VDIR, APP, ENDF, DOM, OUTMP4 = sys.argv[1].split(","), *sys.argv[2:7]; RATE = int(sys.argv[7]) if len(sys.argv) > 7 and sys.argv[7].isdigit() else 30; FPS = 30
NEEDF = sys.argv[sys.argv.index("--need") + 1] if "--need" in sys.argv else ""      # --need <times.json>＝描く秒の一覧だけを書き出す（絵は作らない）
GR, OR, INK, WHITE = (14, 91, 105), (231, 86, 32), (18, 52, 59), (255, 255, 255); NAVY = (9, 24, 42); COL = [(255, 122, 110), (122, 182, 255), (104, 226, 152), (255, 214, 92)]; NAMES = "はるか ゆうと みなみ そうた".split()      # 玉の色（字に使う明るい色）・名前はアプリの画面と同じ
G = Guard(); SC, PC = {}, {}; ease = M.ease; sg = M.sg; out = lambda k: 1 - (1 - max(0., min(1., k))) ** 3
def borrow(fn, names):
    t = ast.parse(open(os.path.join(HERE, fn), encoding="utf-8").read()); t.body = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name in names]; assert len(t.body) == len(names), fn; exec(compile(t, fn, "exec"), globals())
borrow("jansoucut_clip.py", {"font", "tw", "ctext", "plate", "screen", "phone", "head", "finger"}); _ct = ctext
def ctext(im, x, y, s, z, col, w=900, chk=True):
    if chk and (len(col) < 4 or col[3] > 8): q = tw(s, z, w) / 2; G(f"「{s}」", x - q, y - z * .5, x + q, y + z * .5)
    _ct(im, x, y, s, z, col, w)
ctext, plate = G.watch(ctext, plate, tw)
def _ease3(k): return out(k)
borrow("hachinin_clip.py", {"endcard"}); LOGO = Image.open(os.path.join(HERE, "..", "..", "assets", "favicon.png")).convert("RGBA")
_END = endcard
def endcard(*a, **k):      # 締めは、借りてきた時の ease（3乗）で動かす
    g = globals(); e = g["ease"]; g["ease"] = out
    try: return _END(*a, **k)
    finally: g["ease"] = e
_HD = head
def head(*a, **k):
    g = globals(); e = g["ease"]; g["ease"] = out
    try: return _HD(*a, **k)
    finally: g["ease"] = e
# ---- 時間 ----
VO = dict(json.load(open(os.path.join(VDIR, "voice.json"), encoding="utf-8")))["ap_end"]; NV = [k for k, _ in json.load(open(os.path.join(VDIR, "voice.json"), encoding="utf-8"))].index("ap_end"); T3 = M.T_END; SAYS = []; u_ = T3 + LEAD
for j, (c, d) in enumerate(VO): SAYS.append((u_, d, c, os.path.join(VDIR, "voice", f"s{NV:02d}_{j}.wav"))); u_ += d + gap("ap_end", c)
END = round((SAYS[-1][0] + SAYS[-1][1] + .72) * 30) / 30; END_T = end_times(VO, LEAD)
CAP = [(5.10, 8.90, "4人の点数が、旅に出る"), (14.95, 17.35, "まず、30,000点を引く"), (27.30, 30.40, "ウマ＝順位の点"), (34.75, 38.20, "オカ＝1位だけの点"), (40.10, 42.35, "4人を足すと…")]      # 上の字（秒, 秒, 字）。玉が下を走るので、どの場面も上にそろえる
YAKU = [(17.55, 19.75, "河底撈魚", "ホウテイラオユイ"), (21.55, 24.95, "海底撈月", "ハイテイラオユエ")]      # 川の底・海の底は、役の名前にかけた場所
T_PH = 44.55; T_BACK = tuple(45.15 + .10 * i for i in range(4)); T_OK = 48.38; T_RES = 48.57; T_BYE = 51.12      # スマホが出る・玉の数字が、はじめの点数に戻る・入力完了を押す・結果が出る・スマホが小さくなって消える
HEADS = [(44.75, 46.35, "この長い計算も"), (46.35, T_RES, "点数を入れるだけ"), (T_RES, T_BYE + .10, "まじゃすこなら、一瞬")]
# ---- コマ ----
FR = koma.load(DIRS, FPS); KEYS = sorted(FR); NEED = koma.Need(); FE = [f for _, f in sorted(koma.load(ENDF, FPS).items())]; _im = {}
def load(p):
    if p not in _im: len(_im) > 3 and _im.clear(); _im[p] = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
    return _im[p].copy()
def frame(t):
    t = NEED.ask(t, 0, T3); k = koma.chikai(FR, t, 0, T3, FPS); NEED.got(t, k, FPS); return load(FR[k])
def owari(u): return load(FE[min(len(FE) - 1, max(0, int(u * 30 + .5 + 1e-4)))])      # 締めのコマ（1/30秒おきの続いたコマを、順に）
YY, XX = np.mgrid[0:480, 0:270].astype(np.float32)
def bloom(im, P, k=.55):
    """明るい所と4つの玉が、ふわっとにじむ（夢の中の光）。P＝玉の (x, y, 半径, 番号)"""
    a = np.asarray(im.resize((270, 480), Image.BOX), np.float32); l = a.max(2); s = l - a.min(2); b = a * (np.clip((l - 208) / 47, 0, 1) * (.07 + .93 * np.clip((s - 20) / 130, 0, 1)))[..., None]; b = Image.fromarray(np.uint8(b)); b = ImageChops.add(b.filter(ImageFilter.GaussianBlur(4)), b.filter(ImageFilter.GaussianBlur(13)))
    if P:
        g = np.zeros((480, 270, 3), np.float32)
        for x, y, r, i in P: g += (np.exp(-((XX - x / 4) ** 2 + (YY - y / 4) ** 2) / (2 * (r / 4 * 1.25) ** 2)) * .46)[..., None] * np.array(COL[i], np.float32)
        b = ImageChops.add(b, Image.fromarray(np.uint8(np.clip(g, 0, 255))))
    return ImageChops.screen(im, b.resize((W, H), Image.BILINEAR).point(lambda v: int(v * k)))
def _noise(w, h, seed):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); s = 0
    for c, a in ((6, 1.0), (14, .7), (34, .5), (80, .32)): o += a * np.asarray(Image.fromarray(r.random((max(2, int(c * h / w)), c)).astype(np.float32)).resize((w, h), Image.BICUBIC)); s += a
    o = o / s; lo, hi = np.percentile(o, (1, 99)); return np.clip((o - lo) / (hi - lo), 0, 1)
NZ = _noise(270, 1200, 5); AWA_A, AWA_B = .15, .40
def awa_k(u): return ease((u + AWA_A) / (AWA_A - .03)) if u < 0 else 1 - out((u - .03) / (AWA_B - .03)) if u > .03 else 1.0
def hare(t): return 1 - max([0] + [awa_k(t - T) for T in (M.T_DIVE, M.T_OUT) if -AWA_A < t - T < AWA_B])      # 泡の間は、数字も消す
def awa(im, t):
    """水に入る・水から出る瞬間に、レンズを流れる白い泡（空と水の色が切りかわる1コマを、泡がかくす）"""
    for T, d in ((M.T_DIVE, 1), (M.T_OUT, -1)):
        u = t - T
        if -AWA_A < u < AWA_B:
            c = awa_k(u); y = 360 + d * u * 420; y0 = int(y); f = y - y0; n = NZ[y0:y0 + 480] * (1 - f) + NZ[y0 + 1:y0 + 481] * f; a = np.clip((c * 1.42 - n) / .30, 0, 1); a = a * a * (3 - 2 * a); m = Image.fromarray(np.uint8(a * 250)).resize((W, H), Image.BICUBIC); n2 = NZ[y0 + 150:y0 + 630][:, ::-1]; col = np.stack([214 + 38 * n2, 244 + 10 * n2, np.full_like(n2, 252)], 2); im.paste(Image.fromarray(np.uint8(col)).resize((W, H), Image.BILINEAR), (0, 0), m)
    return im
# ---- 字の絵（ふち付き）。小数の場所に置いて、1px ずつカクカク動かないようにする ----
_S = {}
def moji(s, z, fill, ew=None, edge=NAVY):
    ew = max(3, round(z * .13)) if ew is None else ew; k = (s, z, fill, ew, edge)
    if k not in _S:
        len(_S) > 400 and _S.clear(); f = font(z); l, t, r, b = f.getbbox(s, stroke_width=ew); p = 14; im = Image.new("RGBA", (int(r - l) + 2 * p, int(b - t) + 2 * p), (*edge, 0)); sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).text((p - l, p - t + 4), s, font=f, fill=150, stroke_width=ew); im.putalpha(sh.filter(ImageFilter.GaussianBlur(5))); o = Image.new("RGBA", im.size, (*edge, 0)); ImageDraw.Draw(o).text((p - l, p - t), s, font=f, fill=(*fill, 255), stroke_width=ew, stroke_fill=(*edge, 255)); im.alpha_composite(o); _S[k] = im
    return _S[k]
def stamp(im, sp, x, y, k=1.0, a=1.0):
    """絵 sp の真ん中を (x, y) に、k 倍で"""
    if a <= .01 or k <= .02: return
    if k < .6: sp = sp.resize((max(2, round(sp.width * k)), max(2, round(sp.height * k))), Image.LANCZOS); k = 1.0
    w, h = sp.width * k, sp.height * k; x0, y0 = math.floor(x - w / 2) - 1, math.floor(y - h / 2) - 1; dx, dy = x - w / 2 - x0, y - h / 2 - y0; o = sp.transform((math.ceil(w) + 3, math.ceil(h) + 3), Image.AFFINE, (1 / k, 0, -dx / k, 0, 1 / k, -dy / k), Image.BICUBIC)
    if a < 1: o.putalpha(o.getchannel("A").point(lambda v: int(v * a)))
    cx, cy = max(0, -x0), max(0, -y0)
    if x0 >= W or y0 >= H or cx >= o.width or cy >= o.height: return
    o = o.crop((cx, cy, min(o.width, W - x0), min(o.height, H - y0))) if cx or cy or x0 + o.width > W or y0 + o.height > H else o
    if o.width > 0 and o.height > 0: im.alpha_composite(o, (max(0, x0), max(0, y0)))
# ---- 玉の上の数字 ----
def value(i, t):
    if t < T_BACK[i]: return M.num(i, t)
    return f"{M.PT[i]:,}", t - T_BACK[i]      # はじめの点数に、ぱっと戻る（アプリに入れるのは、この数字だけ）
def spot_(i, t, cam=None): x, y, z = M.project(M.orb(i, t), t, cam); return x * W, y * H, M.R * (cam or M.camera(t))[2] / 36 / max(z, .01) * H, z
def size_(r): return 33 + min(11, r * .27)      # 数字の大きさ（px）: 近い玉ほど大きく。33〜44
TAG0, NAME_T = 4.45, 8.70
def _layout():
    """数字の置き場所: 玉のすぐ上。となりの数字や玉と重なる時だけ、少しよける → 前後のコマとならして、なめらかに"""
    N = int(T3 * 30) + 1; A = np.zeros((N, 4, 2));
    for n in range(N):
        t = n / 30
        if t < TAG0 - .3: continue
        cam = M.camera(t); Q = [spot_(i, t, cam) for i in range(4)]; nm = t < NAME_T; L = []
        for i, (x, y, r, z) in enumerate(Q): s = size_(r); s_, _ = value(i, t); w = tw(s_ or "0", s) + 18; h = s * 1.12 + (34 if nm else 0); L.append([x, y - r * 1.12 - 8 - h / 2, w, h])
        P = [l[:] for l in L]
        for q in range(160):
            mv = 0
            for i in range(4):
                for j in range(i + 1, 4):
                    a, b = P[i], P[j]; ox = (a[2] + b[2]) / 2 + 6 - abs(a[0] - b[0]); oy = (a[3] + b[3]) / 2 + 4 - abs(a[1] - b[1])
                    if ox > 0 and oy > 0:
                        if ox < oy * 1.3: d = ox / 2 * (1 if a[0] >= b[0] else -1); a[0] += d; b[0] -= d
                        else: d = oy / 2 * (1 if a[1] >= b[1] else -1); a[1] += d; b[1] -= d
                        mv = 1
                for j in range(4):      # ほかの玉にかぶらない
                    if i == j or not M.orb_on(j, t): continue
                    x, y, r, z = Q[j]; a = P[i]; ox = a[2] / 2 + r * .9 - abs(a[0] - x); oy = a[3] / 2 + r * .9 - abs(a[1] - y)
                    if ox > 0 and oy > 0: a[1] -= min(oy, 14) * .5; mv = 1
            for a, l in zip(P, L) if q < 90 else (): a[0] += (l[0] - a[0]) * .03; a[1] += (l[1] - a[1]) * .03
            if not mv: break
        for i in range(4): A[n, i] = (P[i][0] - Q[i][0], P[i][1] - Q[i][1])
    r = 9; w = np.exp(-(np.arange(-r, r + 1) / 4.0) ** 2 / 2); w /= w.sum(); B = np.pad(A, ((r, r), (0, 0), (0, 0)), mode="edge"); return sum(w[k] * B[k:k + N] for k in range(2 * r + 1))
_LAY = None
def lay(i, t):
    global _LAY
    if _LAY is None: _LAY = _layout()
    x = max(0, min(len(_LAY) - 1.001, t * 30)); j = int(x); return _LAY[j, i] + (_LAY[j + 1, i] - _LAY[j, i]) * (x - j)
def tag(im, i, t, Q):
    """玉の上の数字（はじめの街だけ、名前も）"""
    s, u = value(i, t)
    if not s or t < TAG0 or t > M.T_GO[i] - .16: return
    x, y, r, z = Q; edge = min(x, W - x, y - 120, H - 60 - y); a = min(1, (t - TAG0 - .06 * i) / .3, (edge + 30) / 70, (M.T_GO[i] - .16 - t) / .14)
    if M.T_IN[i] - .02 < t < M.T_DIVE + .2: return      # 玉が先に水に入って、見えない間
    a = min(a, hare(t))
    if 33.95 < t < 38.9 and i: a = min(a, max(1 - (t - 33.95) / .3, (t - 38.6) / .3))      # オカの間は、1位の数字だけ
    if a <= 0: return
    sz = size_(r); dx, dy = lay(i, t); k = 1 + .34 * math.exp(-u * 5.5) * (u < 1.2); cx, cy = x + dx, y + dy; nm = 1 - ease((t - NAME_T) / .4); half = tw(s, sz) / 2 + 8; cx = max(SAFE[0] + half, min(SAFE[2] - half, cx)); cy = max(SAFE[1] + sz * .6, min(SAFE[3] - sz * .6, cy)); cx = min(cx, BTN[0] - half) if cy > BTN[1] - 20 else cx
    G(f"玉の数字 {t:.1f}秒", cx - half, cy - sz * .5, cx + half, cy + sz * .5); stamp(im, moji(s, 60, COL[i]), cx, cy + (17 * nm if t < NAME_T + .4 else 0), sz / 60 * k, a)
    if nm > .01: stamp(im, moji(NAMES[i], 40, WHITE), cx, cy - sz * .5 - 6, .80, a * nm)
def uki(im, i, s, u, Q, z=92):
    """玉から、ふわっと上がる「+30」"""
    if not 0 <= u < 1.25: return
    x, y, r, _ = Q; k = out(u / .22) * (1 + .25 * math.exp(-u * 7)); a = min(1, u / .08, (1.25 - u) / .4); w = tw(s, z) / 2; x = max(SAFE[0] + w, min(SAFE[2] - w, x)); stamp(im, moji(s, z, WHITE, edge=tuple(int(c * .55) for c in COL[i])), x, y - r - 118 - 66 * out(u / 1.1), k, a)
# ---- 字 ----
def fade(t, a, b, r=.22): return max(0., min(1., (t - a) / r, (b - t) / r))
def cap(im, t):
    for a, b, s in CAP:
        k = fade(t, a, b)
        if k <= 0: continue
        z = 72
        while tw(s, z) > 690: z -= 2
        y = 372 - 26 * (1 - out((t - a) / .3)); plate(im, W / 2, y, tw(s, z) + 90, z + 66, GR, int(238 * k), 20); ctext(im, W / 2, y - 2, s, z, (*WHITE, int(255 * k)))
    for a, b, s, yomi in YAKU:      # 役の名前: 4つの字が、水の底からひとつずつ浮いてくる
        if not a - .05 < t < b + .05: continue
        q = min(1., (b - t) / .3)
        for j, c in enumerate(s): u = (t - a - .10 * j); k = out(u / .5); stamp(im, moji(c, 122, WHITE, 11), W / 2 + (j - 1.5) * 140, 356 + 60 * (1 - k) + 4 * math.sin(1.9 * t + j * .8), 1.0, min(k, q)); G("役の名前", W / 2 + (j - 1.5) * 140 - 64, 292, W / 2 + (j - 1.5) * 140 + 64, 420)
        stamp(im, moji(yomi, 42, (206, 240, 246), 6), W / 2, 450, 1.0, min(out((t - a - .45) / .4), q))
def title(im, t):
    k = fade(t, -9, 3.25, .30); s = "点数計算中の、頭の中"
    if k <= 0: return
    z = 83; w = [tw("点数計算中の", z), tw("頭の中", z)]; g = z * .42; T = sum(w) + g; plate(im, W / 2, 372, T + 62, z + 64, GR, int(244 * k), 22); x = W / 2 - T / 2; ctext(im, x + w[0] / 2, 370, "点数計算中の", z, (*WHITE, int(255 * k))); ctext(im, x + w[0] + g + w[1] / 2, 370, "頭の中", z, (*WHITE, int(255 * k))); d = tw("、", z); f = font(z); ov = Image.new("RGBA", (int(d) + 8, z + 40), (255, 255, 255, 0)); ImageDraw.Draw(ov).text((4, 4), "、", font=f, fill=(*WHITE, int(255 * k))); l, t_, r, b = f.getbbox("点"); im.alpha_composite(ov, (int(x + w[0]) - 4, int(370 - (t_ + b) / 2) - 4))
# ---- スマホ ----
META = json.load(open(os.path.join(APP, "meta.json"))); B_, BAR = round(PHONE_W * .035), round(PHONE_W * .10); KP = (PHONE_W - 2 * B_) / META["vw"]; PH = round(PHONE_W * 2.06)
def at_ph(x, y): return W / 2 - PHONE_W / 2 + B_ + x * KP, PHONE_CY - PH / 2 + B_ + BAR + y * KP      # アプリの画面の px → 動画の px
FIELD = [at_ph(*p) for p in META["in_field"]]
def scr_at(t):
    n = sum(t >= g for g in M.T_GO); return "rank" if t >= T_RES else ("in_pick4", "in_t02", "in_t05", "in_t08", "in_filled")[n]
def orb2d(im, x, y, r, i, a=1.0):
    """スマホの手前を通る玉（3Dの玉と同じ色と大きさ）"""
    k = max(2, int(r * 4.2)); S = 2 * k + 1; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); fx, fy = x - math.floor(x), y - math.floor(y); d = np.hypot(xx - k - fx, yy - k - fy) / max(r, 1); c = np.array(COL[i], np.float32); core = np.clip((1 - d) * r / 1.4 + .5, 0, 1); hi = np.clip(1 - np.hypot(xx - k - fx + r * .26, yy - k - fy + r * .32) / (r * .44), 0, 1) ** .7; glow = np.exp(-(np.maximum(d - .6, 0) / .95) ** 2) * .62; al = np.maximum(core, glow) * a; rgb = c * (1 - hi[..., None]) + 255 * hi[..., None]; o = Image.fromarray(np.dstack([np.uint8(np.clip(rgb, 0, 255)), np.uint8(al * 255)]), "RGBA"); x0, y0 = math.floor(x) - k, math.floor(y) - k; cx, cy = max(0, -x0), max(0, -y0)
    if x0 < W and y0 < H and cx < S and cy < S: im.alpha_composite(o.crop((cx, cy, min(S, W - x0), min(S, H - y0))), (max(0, x0), max(0, y0)))
def mae(i, t):
    """スマホの手前を通る時の、玉の (x, y, 半径, 手前か)。最後は、点数の欄へ"""
    p = M.orb(i, t); x, y, r, z = spot_(i, t); w = ease(sg(t, M.T_GO[i] - .27, M.T_GO[i])); fx, fy = FIELD[i]; return x + (fx - x) * w, y + (fy - y) * w, r * (1 - .55 * w), p[1] < M.GC[1] - 1.0 or t > M.T_GO[i] - .56
def sumaho(im, t):
    if t < T_PH: return
    q = out((t - T_PH) / .75); bye = ease((t - T_BYE) / .44); k = (.06 + .94 * q) * (1 + .05 * math.sin(math.pi * min(1, (t - T_PH) / .75))) * (1 - .93 * bye); al = min(1, (t - T_PH) / .15, (1 - bye) / .3); g = M.project(M.GC, t); cx = g[0] * W + (W / 2 - g[0] * W) * q; cy = g[1] * H + (PHONE_CY - g[1] * H) * q + 210 * bye; n = scr_at(t); w, h = PHONE_W * k, PH * k
    pu = [(i, math.exp(-(t - x) * 4.2)) for i, x in enumerate(M.T_GO) if t >= x]; c = np.array((150, 214, 255), float); e = .55      # まわりの光: 玉が入るたびに、その玉の色で光る
    for i, v in pu: c = c * (1 - v) + np.array(COL[i], float) * v; e += .45 * v
    if t >= T_RES: v = math.exp(-(t - T_RES) * 2.2); c = c * (1 - v) + 255 * v; e += .4 * v
    pad = 150; s4 = 4; gw, gh = int(w / s4 + 2 * pad / s4), int(h / s4 + 2 * pad / s4); m = Image.new("L", (gw, gh), 0); ImageDraw.Draw(m).rounded_rectangle((pad / s4 - 3, pad / s4 - 3, gw - pad / s4 + 3, gh - pad / s4 + 3), max(2, w * .15 / s4), fill=int(255 * min(1, e) * al)); m = m.filter(ImageFilter.GaussianBlur(11)).resize((gw * s4, gh * s4), Image.BICUBIC); gl = Image.new("RGBA", m.size, (*[int(min(255, v)) for v in c], 0)); gl.putalpha(m); x0, y0 = int(cx - gl.width / 2), int(cy - gl.height / 2); im.alpha_composite(gl.crop((max(0, -x0), max(0, -y0), min(gl.width, W - x0), min(gl.height, H - y0))), (max(0, x0), max(0, y0)))
    if n not in PC: PC[n] = phone(n, PHONE_W)
    p = PC[n]
    if t >= T_RES and t < T_RES + .16: p = Image.blend(PC.setdefault("in_filled", phone("in_filled", PHONE_W)), p, ease((t - T_RES) / .16))
    if abs(k - 1) < .002 and bye == 0: im.alpha_composite(p, (int(round(W / 2 - PHONE_W / 2)), int(round(PHONE_CY - PH / 2)))); G("スマホ", W / 2 - PHONE_W / 2, PHONE_CY - PH / 2, W / 2 + PHONE_W / 2, PHONE_CY + PH / 2)
    else: stamp(im, p, cx, cy, k, al)
    if bye > 0: return
    d = lambda: ImageDraw.Draw(ov)
    for i, x in enumerate(M.T_GO):      # 入った欄が、その玉の色で光る
        u = t - x
        if 0 <= u < .6 and t < T_RES: ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); v = 1 - u / .6; e_ = 6 + 16 * (1 - v); fx, fy = FIELD[i]; d().rounded_rectangle((fx - 74 - e_, fy - 29 - e_, fx + 74 + e_, fy + 29 + e_), 16 + e_, outline=(*COL[i], int(255 * v)), width=8); im.alpha_composite(ov)
    if T_OK - .10 < t < T_RES + .1: finger(im, *at_ph(*META["in_ok"]), (t - T_OK + .10) / .34)
    if t >= T_RES:      # 結果: 上から順に、玉の色の枠
        for i, (y, h_) in enumerate(META["rows"]):
            u = t - T_RES - .30 - .20 * i
            if u > 0: ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); x0, y0 = at_ph(10, y + 2); x1, y1 = at_ph(META["vw"] - 10, y + h_ - 2); e_ = 14 * (1 - out(u / .22)); d().rounded_rectangle((x0 - e_, y0 - e_, x1 + e_, y1 + e_), 14 + e_, outline=(*[int(c_ * .82) for c_ in COL[i]], int(255 * min(1, u / .1))), width=5 + int(4 * math.exp(-u * 4))); im.alpha_composite(ov)
# ---- 1コマ ----
def comp(t):
    if t >= T3: im = owari(t - T3).convert("RGBA"); endcard(im, t - T3, T=END_T); return im.convert("RGB")
    cam = M.camera(t); Q = [spot_(i, t, cam) for i in range(4)]; on = [i for i in range(4) if M.orb_on(i, t) and t > M.T_HIT]; im = frame(t); im = bloom(im, [(*Q[i][:3], i) for i in on if -80 < Q[i][0] < W + 80 and -80 < Q[i][1] < H + 80 and Q[i][3] > 1]); im = awa(im, t).convert("RGBA"); fr = [i for i in on if t > T_PH + .3 and mae(i, t)[3]]
    for i in on:
        if i not in fr: tag(im, i, t, Q[i])
    if t < 3.3: title(im, t)
    for i in range(4): uki(im, i, f"{M.UMA[i]:+d}", t - M.T_UMA[i], Q[i])
    uki(im, 0, f"+{M.OKA}", t - M.T_LIGHT - .20, Q[0], 128)
    k = fade(t, 42.45, 43.75, .25); k and stamp(im, moji("合計 0", 150, WHITE, 14), W / 2, 560, 1 + .3 * math.exp(-(t - 42.45) * 6), k)
    cap(im, t); sumaho(im, t)
    for i in fr:      # スマホの手前を通る玉と、その尾
        for n in range(9, 0, -1):
            s = t - .030 * n; x, y, r, f = mae(i, s)
            if s > T_PH and f: orb2d(im, x, y, r * (.62 - .055 * n), i, .55 * (1 - n / 10))
        x, y, r, _ = mae(i, t); orb2d(im, x, y, r, i); tag(im, i, t, (x, y, r, 5))
    for a, b, s in HEADS:
        if a <= t < b: head(im, s, "", t - a)
    if t > T3 - .36: im = Image.blend(im.convert("RGB"), owari(0), ease((t - T3 + .36) / .36)).convert("RGBA")
    return im.convert("RGB")
# ---- 音 ----
def cues():
    z = np.load(DOM); F = z["fall"]; c = [FO.cue(float(F[k]) / M.DOM_SPEED, "牌", -7 + 7 * k / 14) for k in range(1, 15)]      # 牌が次の牌に当たる音が、だんだん大きく（録音した本物の牌の音）
    c += [FO.cue(M.T_LAND[0], "置く", 4), FO.cue(M.T_LAND[2], "牌", -4)] + [FO.cue(10.35 + .55 * k, "牌", -13) for k in range(4)] + [FO.cue(M.T_IN[0], "飛びこむ"), FO.cue(M.T_IN[3], "飛びこむ", -7)]
    c += [FO.cue(M.T_RIDE[3], "布", -4), FO.cue(27.55, "ひづめ"), FO.cue(M.T_TOP, "置く", 2)] + [FO.cue(x, "置く", 1 - i) for i, x in enumerate(M.T_PAN)]
    c += [FO.cue(x, "タップ", 3) for x in M.T_GO] + [FO.cue(T_OK, "タップ", 5), FO.cue(T_RES, "めくる", 4), FO.cue(T3 + .05, "拍手", -3), FO.cue(T3 + END_T["まじゃすこ"] + CLICK, "クリック")]; return c
TRACK = os.environ.get("MC_BGM", "mixkit-a-new-life-543"); HIT = float(os.environ.get("MC_BGM_HIT", "25.10"))      # 曲の、盛り上がりの頭（秒）→ 水面を出る瞬間に合わせる
def music(SR):
    """曲: 頭出し・水の中のこもり・静かな前半を聞こえる大きさに（ゆっくりしか変えない）"""
    x = SK.decode(SK.fetch(TRACK), SR); off = M.T_OUT - HIT; n = int(END * SR); y = np.zeros(n); a = int(max(0, off) * SR); s = x[int(max(0, -off) * SR):][:n - a]; y[a:a + len(s)] = s; y /= np.abs(y).max() + 1e-9
    b = SR // 10; m = len(y) // b; r = np.sqrt((y[:m * b].reshape(m, b) ** 2).mean(1) + 1e-12); w = np.exp(-(np.arange(-40, 41) / 14.0) ** 2 / 2); w /= w.sum(); rs = np.convolve(np.pad(r, 40, mode="edge"), w, "valid"); tt = np.arange(m) / 10; aim = 10 ** (np.interp(tt, (0, 1, 14, 24, 25.2), (-34, -30, -26.5, -24, -21)) / 20); g = np.where(tt < M.T_OUT - .45, np.clip(aim / np.maximum(rs, 1e-5), .3, 22), 1.0); y = y * np.interp(np.arange(n) / b, np.arange(m), g)      # 前半だけ、目標の大きさへ寄せる
    F = np.fft.rfft(y); f = np.fft.rfftfreq(n, 1 / SR); lo = np.fft.irfft(F / np.sqrt(1 + (f / 620) ** 6), n); t = np.arange(n) / SR; uw = np.clip((t - M.T_DIVE + .05) / .25, 0, 1) * (1 - np.clip((t - M.T_OUT + .55) / .5, 0, 1)); return y * (1 - uw) + lo * uw * 1.25
def audio(path):
    SR = SK.SR; v = np.zeros(int(END * SR))
    for a, d, c, f in SAYS: x = SK.decode(f, SR); i = int(a * SR); v[i:i + len(x)] += x[:len(v) - i]
    v *= .9 / (np.abs(v).max() + 1e-9); y = SK.mix(END, v, (music(SR), 0.0, 0.0), cues(), [], fade_in=.02, bed_db=-7.0, duck_db=-15.0)[:len(v)]; SK.write_wav(path, y / (np.abs(y).max() + 1e-9) * .9, SR)
def gain(wav):
    """全体を -14 LUFS に（小さい所だけを持ち上げる自動の処理は使わない。静かな前半 → 盛り上がり を残す）"""
    import re; e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", "pan=stereo|c0=c0|c1=c0,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; return -14.0 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
def tempo_():
    """声のない動画のテンポ: 新しい出来事（世界が変わる・数字が変わる・字が出る・玉が飛ぶ）の間が、4秒より長くないか"""
    E = sorted({0.0, 1.3, M.T_HIT, 7.3, *[a for a, _ in M.TM.values()], M.T_LAND[0], M.T_OFF[0], M.T_IN[0], M.T_DIV[0], M.T_PICK[3], M.T_OUT, M.T_RIDE[0], M.T_GATE[0], M.T_UMA[0], 33.1, M.T_OKA, M.T_LIGHT, *M.T_PAN, 42.45, T_PH, *M.T_GO, T_RES, T3, *[c[0] for c in CAP], *[y[0] for y in YAKU]}); g = [(b - a, a) for a, b in zip(E, E[1:])]; m = max(g); print(f"テンポ: 全体 {END:.1f}秒・出来事 {len(E)}・間はいちばん長くて {m[0]:.1f}秒（{m[1]:.1f}秒の所） ／ " + ("間のびなし" if m[0] <= 4.0 else "間のび")); return m
def main():
    if NEEDF:
        for f in range(int(round(T3 * RATE))): NEED.ask(f / RATE, 0, T3)
        NEED.save(NEEDF); return
    if os.environ.get("MC_AT"):
        for x in os.environ["MC_AT"].split(","): comp(float(x)).save(os.path.join(os.path.dirname(os.path.abspath(OUTMP4)), f"at_{float(x):05.2f}.png"))
        G.report(); tempo_(); return
    wav = OUTMP4 + ".wav"; audio(wav); g = gain(wav); N = int(round(END * RATE))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(RATE), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", os.environ.get("CRF", "20"), "-preset", "veryfast", "-r", "30", "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:level=false:attack=4:release=60", "-ac", "1", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTMP4], stdin=subprocess.PIPE)
    for f in range(N): ff.stdin.write(comp(f / RATE).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); G.report(); SK.voice_check(OUTMP4, SAYS); tempo_(); dark_check(FR); cut_check(list(FR.values())); NEED.report(); print("ok", round(END, 1), "秒")
if __name__ == "__main__": main()

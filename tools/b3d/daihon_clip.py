# -*- coding: utf-8 -*-
"""**daihon.py の台本の動画に、字・ふきだし・スマホの画面・音をのせて mp4 にする**（どの動画も共通。2026-12-24）。動画ごとにちがう所だけを clip_<動画>.py に書く。
  NOTO_JP_STATIC=… SOUND_CACHE=… [SHEET_HOOK=sheet3d.py の絵] python3.13 tools/b3d/daihon_clip.py <動画> <コマ> <声(tl.json も)> <画面> <出力.mp4> [毎秒のコマ数]
  SC_AT="場面:割合,…" で、その場面の1枚だけを書く（確かめ用）
clip_<動画>.py に書く物（この中の関数と同じ場所で読まれる。無い物は、ふつうの形になる）:
  BUB  {(場面, 何個目): (出す割合, 頭からの高さ, 字の大きさ[, 消す割合])}   … ふきだし。無ければ順に出す
  NOTEAT {場面: 秒}                                               … 台本の note（注意書き）を出す秒。**字幕のすぐ下**の、小さな黒い札（無ければ 0.35秒）
  APP  {場面: 関数(im, u, d)}                                     … アプリの画面の場面（scr・ring・head・gyou を使う）
  OVER 関数(im, k, u, d, A, s)                                    … 3Dの絵の上に足す物（題字・表・札）。True を返すと、字幕を出さない
  SUBY {場面: 高さ}                                               … 字幕を下に出すと、顔や手がかくれる場面
  CUES 関数() → [(秒, 音, 大きさ, 合わせ方), …]・ACTION (場面, …)  … 音と、動きを見せる場面（声のない間を 0.70秒まで）
"""
import ast, glob, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_clip as MC, sfx, soundkit as SK, foley as FO, daihon
from make_clip import W, H
from ending import end_times, CLICK
from tempo import tempo_check, LEAD
from safe import SAFE, BTN, Guard, PHONE_W, PHONE_CY, dark_check, cut_check
import shima
from kasane import quad, phones
from ugoki import ease as nami, sg, key      # nami＝ゆっくり始まって、ゆっくり止まる（ease は、すっと出て止まる）
NAME, SRC, VD, APPD, OUTMP4 = sys.argv[1:6]; RATE = int(sys.argv[6]) if len(sys.argv) > 6 else 30
GR, OR, INK, WHITE, RED = (14, 91, 105), (231, 86, 32), (18, 52, 59), (255, 255, 255), (201, 47, 66); SC, PC = {}, {}; G = Guard(); K_ = ""; APP = APPD
def borrow(fn, names):
    """ほかの動画のファイルから、名前を挙げた関数だけを読む"""
    t = ast.parse(open(os.path.join(HERE, fn), encoding="utf-8").read()); t.body = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name in names]; assert len(t.body) == len(names), fn; exec(compile(t, fn, "exec"), globals())
borrow("jansoucut_clip.py", {"font", "tw", "ease", "ctext", "plate", "screen", "phone", "put_phone", "note"}); _ct = ctext
def ctext(im, x, y, s, z, col, w=900, chk=True):
    if chk and (len(col) < 4 or col[3] > 8): q = tw(s, z, w) / 2; G(f"{K_}「{s}」", x - q, y - z * .5, x + q, y + z * .5)
    _ct(im, x, y, s, z, col, w)
_pl0 = plate
def plate(im, x, y, w, h, col, a=255, r=16):
    """字の板。濃い色の板には、白い細いふちを付ける（背景と同じ色でも、板の形が見えるように。2027-01-01）"""
    if min(w, h) >= 56 and sum(col[:3]) < 560 and a > 90:
        ov = Image.new("RGBA", (int(w) + 10, int(h) + 10), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((0, 0, w + 8, h + 8), r + 4, fill=(255, 255, 255, int(a * .82))); im.alpha_composite(ov, (max(0, int(x - w / 2 - 4)), max(0, int(y - h / 2 - 4))))
    _pl0(im, x, y, w, h, col, a, r)
ctext, plate = G.watch(ctext, plate, tw)
borrow("hachinin_clip.py", {"bubble", "head", "endcard", "title"}); LOGO = Image.open(os.path.join(HERE, "..", "..", "assets", "favicon.png")).convert("RGBA")
# ---- 時刻（声のない間を詰めたあと）とコマ ----
WP, TL = daihon.retime(NAME, json.load(open(os.path.join(VD, "tl.json"), encoding="utf-8"))); K = {s["key"]: s for s in TL}; END = TL[-1]["t"][1]; FPS = 30; END_T = end_times([[c, d] for _, d, c, _, _ in K["ap_end"]["say"]], LEAD)
FR = sorted((int(os.path.basename(f)[1:-4]), f) for f in glob.glob(os.path.join(SRC, "f*.png")) if os.path.basename(f)[1:-4].isdigit()); FN = np.array([a for a, _ in FR]); _im = {}; BG = None
META = json.load(open(os.path.join(APPD, "meta.json"))) if os.path.exists(os.path.join(APPD, "meta.json")) else {"vw": 340}; KS = 780 / META["vw"]; PW, PY = PHONE_W, PHONE_CY      # KS＝アプリの画面の1px → 絵のpx
def load(p):
    if p not in _im: _im.clear(); _im[p] = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    return _im[p].copy()
def crisp(im, A):
    """スクリーン・パソコン・手に持つスマホに、もとの絵を重ねる（小さく書き出したコマでも、字と形がくっきり見える。kasane.py）"""
    for k in ("_scr", "_pc"):
        if k in A: quad(im, screen(A[k][0]), A[k][1])
    phones(im, A)
def has(a, b): return np.where((FN >= a * FPS - .01) & (FN < b * FPS))[0]
import koma; NEED = koma.Need()      # 動画のコマごとに、ちょうどその秒の3Dの絵を使ったか（2コマごとの荒い見本では「無い所」が出る）
def near(t, a, b): m = has(a, b); assert len(m), ("コマが無い", t); return FR[m[np.abs(FN[m] - t * FPS).argmin()]][1]      # 同じ場面のコマの中で、いちばん近い1枚
def app_bg():
    """アプリの画面のうしろ: その前にいちばん近い3Dの場面を、ぼかして緑をかけた絵"""
    global BG
    if BG is None:
        ks = [s for s in TL if s["key"] not in APPS and s["key"] not in ("sheet", "ap_end") and len(has(*s["t"]))]; f = [s for s in TL if s["key"] in APPS]; s = ([q for q in ks if q["t"][0] < f[0]["t"][0]] or ks)[-1] if f else ks[-1]; a, b = s["t"]
        BG = Image.blend(load(near(b - .05, a, b)).convert("RGB").filter(ImageFilter.GaussianBlur(34)), Image.new("RGB", (W, H), (10, 58, 68)), .62).convert("RGBA")
    return BG.copy()
def scr(im, s, dx=0, dy=0, tap=None):
    """画面の絵 s（幅780・または screen の名前）をスマホに入れて置く。tap=(x, y, 進み 0〜1) は指で押した所（アプリの画面の座標）。返すのは、画面の座標 → 絵の場所"""
    s = screen(s) if isinstance(s, str) else s
    if abs(dy) < 1: G(f"{K_}のスマホ", W / 2 - PW / 2, PY - PW * 1.03, W / 2 + PW / 2, PY + PW * 1.03)
    SC["_dyn"] = s; PC.pop(("_dyn", PW), None); put_phone(im, "_dyn", PW, W / 2 + dx, PY + dy); k = (PW - 2 * round(PW * .035)) / META["vw"]; ox, oy = W / 2 + dx - PW / 2 + round(PW * .035), PY + dy - PW * 1.03 + round(PW * .035) + round(PW * .10); P = lambda x, y: (ox + x * k, oy + y * k)
    if tap and 0 <= tap[2] < 1: x, y = P(*tap[:2]); r = 30 + 34 * tap[2]; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((x - r, y - r, x + r, y + r), fill=(*OR, int(170 * (1 - tap[2]))), outline=(*OR, int(255 * (1 - tap[2]))), width=6); im.alpha_composite(ov)
    return P
def ring(im, P, x0, y0, x1, y1, col, q, w=8):
    """行を囲む枠（字にかからないよう、行の外がわに）。q＝0〜1 で出てくる"""
    if q > 0: a, b = P(x0, y0), P(x1, y1); g = 14 * (1 - q); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((a[0] - g, a[1] - g, b[0] + g, b[1] + g), 20, outline=(*col, int(255 * q)), width=w); im.alpha_composite(ov)
def at(name, y):
    """長い画面を、上から y（アプリの画面の px）だけ送った所。上の帯の色が変わらないようにそろえる"""
    s = screen(name); y = int(max(0, min(s.height - 1584, y * KS))); o = s.crop((0, y, 780, y + 1584))
    if y: o.paste(s.getpixel((390, 2)), (0, 0, 780, 4))
    return o
def okuri(u, *K): return key(u, *K, dur=.55)      # 画面を送る位置（秒, px）…
def gyou(s0, s1, rows, z, x0=62, col=(230, 0, 18)):
    """順位の2行が入れかわる絵。s0＝前・s1＝あとの画面の名前、rows＝[(上端, 高さ), (上端, 高さ)]（上の行・下の行）、z＝0〜1（0より前は、数字だけ入った所）。メダルの列（x0 まで）は動かない。前の順位を 0.6秒以上見せてから動かす"""
    s, f = screen(s0).copy(), screen(s1); (y0, h), (y1, _) = rows; q = lambda y: int(round(y * KS)); a = int(x0 * KS); A, B = (f.crop((a, q(y) + 3, 780, q(y + h) - 3)) for y in (y0, y1)); z = nami(z); d = ImageDraw.Draw(s); d.rectangle((a, q(y0) + 3, 780, q(y1 + h) - 3), fill=WHITE); s.paste(B, (a, q(y0 + (y1 - y0) * z) + 3)); s.paste(A, (a, q(y1 - (y1 - y0) * z) + 3))
    if 0 < z < 1: d.rounded_rectangle((a - 8, q(y1 - (y1 - y0) * z), 772, q(y1 - (y1 - y0) * z + h)), 18, outline=col, width=6)
    return s
def iri(im, name, u): scr(im, name, 0, 1100 * (1 - ease(u / .45)))      # スマホが下から入ってくる（「そこで、まじゃすこ」）
def utte(u, name="in", t0=.18, dt=.17, dk=.085):
    """4人を選ぶ → 3人分の点数を1字ずつ → 残りの1人は自動（daihon_appshot.py の typed の絵）。返すのは [(秒, 画面の名前, 押す所), …] と、u の時の1つ"""
    o = [(0, f"{name}_pick0", None)] + [(t0 + dt * i, f"{name}_pick{i + 1}", META[f"{name}_chip"][i]) for i in range(4)]; t = t0 + dt * 4 + .08
    for n in range(META[f"{name}_n"]): o.append((t, f"{name}_t{n:02d}", META[f"{name}_field"][n // 3] if n % 3 == 0 else None)); t += dk + (.06 if n % 3 == 2 else 0)
    o.append((t + .05, f"{name}_filled", None)); return o, [x for x in o if u >= x[0]][-1]
def uchikomi(im, u, d, big=("打った4人を選ぶ", "点数を入れるだけ", "残りの1人は、自動"), small="", name="in"):
    """点数を入れる場面（どの動画も同じ動き）"""
    o, q = utte(u, name); scr(im, q[1], 0, 0, (*q[2], (u - q[0]) / .18) if q[2] else None); head(im, big[0] if "_pick" in q[1] else big[1] if "_t" in q[1] else big[2], small, u)
def uchi_oto(k, name="in"): return [FO.cue(at_(k) + x[0], "タップ", 0 if "_pick" in x[1] else -5) for x in utte(0, name)[0][1:-1]]      # 押す音・打つ音
_TK = {}
def talk_(im, u, d, big="", small="", name="talk", t0=.10, t1=.72):
    """トーク画面: ふきだしが、上から1つずつ出てくる（talk_shot.py の絵を、地の色の行で区切る）"""
    s = screen(name).convert("RGB")
    if name not in _TK: a = np.asarray(s).astype(int); bg = a[-3, 5]; e = (np.abs(a - bg).max(2) < 6).all(1); L, y0 = [], None; [(L.append((y0, y)) or [0]) if e[y] and y0 is not None and not (y0 := None) else (y0 := y) if not e[y] and y0 is None else 0 for y in range(len(e))]; _TK[name] = [q for q in L if q[1] - q[0] > 16], tuple(int(v) for v in bg)
    S_, bg = _TK[name]; o = Image.new("RGB", s.size, bg); n = len(S_)
    for j, (a, b) in enumerate(S_):
        z = 1.0 if j < 2 else nami((u - t0 * d - (j - 2) * (t1 - t0) * d / max(1, n - 2)) / .16)      # はじめの2つ（題と日付）は、いつも出ている
        if z > 0: c = s.crop((0, a, s.width, b)); y = a + int(22 * (1 - z)); o.paste(Image.blend(Image.new("RGB", c.size, bg), c, z), (0, y))
    scr(im, o); head(im, big, small, u) if big else None
def calc_(im, u, d, name="calc"): iri(im, name, u); head(im, "そこで、まじゃすこ", "ダウンロードなしで、すぐ使える", u - .1)
def sheet_(t, a, b):
    """困りごと: 手書きのスコア表が読めない・合わない（sheet_hook.py。まじゃすこの説明の直前）"""
    u, d = t - a, b - a; S_ = K["sheet"]["say"]; cut = next(x[0] for x in S_ if "点数も" in x[2]) - a; im = HK(u, d, cut); m = HK.to(HK.p["mess"], u, d, cut); bub = K["sheet"]["bub"]; bubble(im, (m[0] / W, m[1] / H - .035), bub[0][1] if bub else "これ、なんて読む？", u - .25, 66, -150, till=cut - .45); q = u - cut - .55; m = HK.to(HK.p["total"], u, d, cut); bubble(im, (m[0] / W, m[1] / H - .045), "合計が +3？　0になるはず", q, 58, -160); return im
def subtitle(im, t, s):
    x = next((x for x in s["say"] if x[0] <= t < x[0] + x[1] + .10), None)
    if not x: return
    tx = x[2].rstrip("、。"); w_ = globals().get("WARU", {}).get((s["key"], s["say"].index(x))); z = 78
    if w_: r_ = np.cumsum([len(v) for v in w_]) / sum(len(v) for v in w_); tx = w_[int(np.searchsorted(r_, min(.999, max(0, (t - x[0]) / x[1])), "right"))]      # WARU＝長い言葉の字幕を、声の進みに合わせて分ける
    y = SUBY.get(s["key"], 1410)
    while tw(tx, z) > (760 if y == "上" else 700): z -= 2      # 下では、右のボタン（x 930〜）にかからない幅
    y = SAFE[1] + (z + 72) / 2 + 2 if y == "上" else y; rb = [(a_, r_) for a_, r_ in globals().get("RUBI", {}).items() if a_ in tx]      # RUBI＝{字: ふりがな}。字幕の、その字の上に出す
    plate(im, W / 2, y - (14 if rb else 0), tw(tx, z) + 90, z + (100 if rb else 72), OR if s["ng"] else GR, 235); ctext(im, W / 2, y - 2, tx, z, WHITE)
    for a_, r_ in rb: i = tx.index(a_); ctext(im, W / 2 - tw(tx, z) / 2 + tw(tx[:i], z) + tw(a_, z) / 2, y - z / 2 - 20, r_, 30, WHITE, 700)
# ---- 動画ごとの所 ----
BUB, APPS, SUBY, ACTION, CUES, HK, NOTEAT = {}, {}, {}, (), None, None, {}; NOTE = daihon.D[NAME].get("note") or {}; [print(f"× 注意書きが長い {k_}「{v_}」") for k_, v_ in NOTE.items() if tw(v_, 40, 700) + 50 > SAFE[2] - SAFE[0]]      # NOTE＝台本の注意書き（説がある・例である、など。言い切りにしないため、かならず出す）
def note(im, tx, u=1):
    """補足（小さい黒い札）。**字幕のすぐ下**に置く"""
    q = ease(u / .25)
    if q > 0: plate(im, W / 2, 1462, tw(tx, 40, 700) + 50, 74, (16, 22, 26), int(244 * q), 12); ctext(im, W / 2, 1460, tx, 40, (255, 255, 255, int(255 * q)), 700)
def daimei(im, s, b, key, u, y=296, till=2.05, z=138):
    """動画の始めの2秒の題。**表紙（samune.py）と同じ言葉・同じ形**: 小さい1行（何の話か）＋大きい1行（強い言葉。大事な所だけ黄色）。1コマ目から出す（2027-01-02 ユーザーの指定）"""
    q = 1 - ease((u - till) / .16)
    if u > till + .16 or q <= .02: return
    while tw(b, z) > 800: z -= 2
    zs = min(70, int(z * .60))
    while tw(s, zs) > 780: zs -= 2
    pw = max(tw(b, z), tw(s, zs)) + 92; ph = zs * 1.25 + z * 1.22 + 54; L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x = (W - pw) / 2; d.rounded_rectangle((x + 4, y + 12, x + pw + 4, y + ph + 12), 32, fill=(0, 0, 0, 90)); d.rounded_rectangle((x, y, x + pw, y + ph), 32, fill=(13, 66, 78, 255), outline=(255, 255, 255, 255), width=7); ctext(L, W / 2, y + 28 + zs * .62, s, zs, WHITE, chk=False); xx = (W - tw(b, z)) / 2; i = b.index(key); yb = y + 28 + zs * 1.25 + z * .58
    for p, c in ((b[:i], WHITE), (key, (255, 222, 92)), (b[i + len(key):], WHITE)):
        if p: ctext(L, xx + tw(p, z) / 2, yb, p, z, c, chk=False); xx += tw(p, z)
    if q < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * q)))
    im.alpha_composite(L); G("題「" + b + "」", x, y, x + pw, y + ph)
def OVER(im, k, u, d, A, s): return False
_f = os.path.join(HERE, f"clip_{NAME}.py"); exec(compile(open(_f, encoding="utf-8").read(), _f, "exec")); APPS = {k: v for k, v in {"ap_calc": calc_, **APPS}.items() if v}      # 3Dの絵で見せる時は、clip_ の側で "ap_calc": None
for s_ in TL:      # 声を出す時を、場面の中で後ろへずらす（clip_ の KOE = {"場面": (1つ目の秒, 2つ目の秒, …)}）
    if s_["key"] in globals().get("KOE", {}): s_["say"] = [[x[0] + z_, *x[1:]] for x, z_ in zip(s_["say"], KOE[s_["key"]], strict=True)]
SUBY = {**{k_: 1326 for k_ in NOTE}, **SUBY}      # 補足のある場面は、字幕を少し上げて、その下に補足を置く（2026-12-27 ユーザーの指定）
if "sheet" in K:
    from sheet_hook import Hook
    HK = Hook(os.environ["SHEET_HOOK"])
def bubs(im, s, u, d, A):
    n = len(s["bub"]); W_ = lambda j: BUB.get((s["key"], j), (.06 + .46 * j if n > 1 else .12, -150, 64))
    for j, (who, tx) in enumerate(s["bub"]):
        q, dy, z, *fin = W_(j); e = fin[0] * d if fin else W_(j + 1)[0] * d if j + 1 < n else 9 * d
        if u > q * d: bubble(im, A.get(who), tx, u - q * d, z, dy, till=e - q * d - .05)
def comp(t):
    global K_
    s = next((s for s in TL if s["t"][0] <= t < s["t"][1]), TL[-1]); k = s["key"]; a, b = s["t"]; u, d = t - a, b - a; K_ = k
    chuui = lambda im: note(im, NOTE[k], u - NOTEAT.get(k, .35)) if k in NOTE else None
    if k in APPS and k != "ap_end": im = app_bg(); APPS[k](im, u, d); chuui(im); return im.convert("RGB")
    if k == "sheet": im = sheet_(t, a, b); subtitle(im, t, {**s, "ng": True}); return im.convert("RGB")
    p = near(t, a, b); NEED.got(t, koma.num(p, FPS), FPS); im = load(p); im = shima.keshi(im, load(near(max(a, t - 1 / FPS), a, b)), load(near(min(b - .5 / FPS, t + 1 / FPS), a, b))) if k in globals().get("SHIMA", ()) else im; j = p[:-4] + ".json"; A = json.load(open(j)) if os.path.exists(j) else {}; crisp(im, A)
    if k == "ap_end": endcard(im, u, T=END_T, **({"top": "チップありの麻雀も"} if NAME == "chip" else {"kw": "majasco"} if NAME == "sekai" else {})); return im.convert("RGB")
    bubs(im, s, u, d, A)
    if not OVER(im, k, u, d, A, s): subtitle(im, t, s)
    chuui(im)
    return im.convert("RGB")
def at_(k, r=0.0): return K[k]["t"][0] + (K[k]["t"][1] - K[k]["t"][0]) * r      # 場面の中の割合 → 秒
def old_(k, x): return WP.new(K[k]["old"][0] + x)      # 3Dの動きに合わせる音: 動きを作った時の、場面の頭からの秒 → 今の秒
def audio(path):
    SR = SK.SR; N = int(END * SR); v = np.zeros(N)
    for s in TL:
        for a, du, c, q, j in s["say"]: x = SK.decode(os.path.join(VD, "voice", f"s{q:02d}_{j}.wav"), SR); i = int(a * SR); x = x[:N - i]; v[i:i + len(x)] += x
    v *= .9 / (np.abs(v).max() + 1e-9); cues = (CUES() if CUES else []) + [FO.cue(at_(k), "めくる", -2) for k in APPS if k == "ap_calc" and k in K] + [FO.cue(at_("ap_end") + .05, "拍手", -2), FO.cue(at_("ap_end") + END_T["まじゃすこ"] + CLICK, "クリック")]; bed = None
    if "sheet" in K: cues += [FO.cue(at_("sheet") + .02, "紙"), FO.cue(next(x[0] for x in K["sheet"]["say"] if "点数も" in x[2]) + .25, "鉛筆", 2)]
    try: bed = (SK.nagasu(SK.decode(SK.fetch(os.environ.get("JS_BGM", "mixkit-silver-lining-1191")), SR), END), 0.0, 0.0)      # 曲より長い動画では、続きをつなぐ
    except Exception as e: print("曲なし", e)
    y = SK.mix(END, v, bed, cues, [], bed_db=-17)[:N]; y[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); SK.write_wav(path, y / (np.abs(y).max() + 1e-9) * .9, SR)
def tempo_(): return tempo_check({k: s["t"] for k, s in K.items()}, [(a, d, c, s["key"]) for s in TL for a, d, c, _, _ in s["say"]], ACTION)
def main():
    only = os.environ.get("SC_AT", "")
    if only == "oto":      # 音だけ作って、声が効果音にかくれていないかを見る（1分以内）
        audio(OUTMP4 + ".wav"); m = OUTMP4 + ".oto.m4a"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", OUTMP4 + ".wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", m], check=True); os.remove(OUTMP4 + ".wav")
        SK.voice_check(m, [(a, d, c, os.path.join(VD, "voice", f"s{q:02d}_{j}.wav")) for s in TL for a, d, c, q, j in s["say"]]); return
    if only:
        for x in only.split(","): k, u = (x.split(":") + [".6"])[:2]; a, b = K[k]["t"]; comp(a + (b - a) * float(u)).resize((432, 768)).save(os.path.join(os.path.dirname(OUTMP4), f"sc_{k}_{u}.png"))
        G.report(); tempo_(); print(round(END, 1)); return
    wav = OUTMP4 + ".wav"; audio(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(RATE), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTMP4], stdin=subprocess.PIPE)
    for f in range(int(END * RATE)): ff.stdin.write(comp(f / RATE).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); G.report(); SK.voice_check(OUTMP4, [(a, d, c, os.path.join(VD, "voice", f"s{q:02d}_{j}.wav")) for s in TL for a, d, c, q, j in s["say"]]); tempo_(); dark_check(dict(FR)); cut_check([f for _, f in FR]); NEED.report(); print("ok", round(END, 1), "秒")
if __name__ == "__main__": main()

# -*- coding: utf-8 -*-
"""「8人集まったら」（hachinin3d.py のコマ）に、字幕・だれと何回あたったかの表・動くアプリの画面・音をのせて mp4 にする。
  NOTO_JP_STATIC=… SOUND_CACHE=… python tools/b3d/hachinin_clip.py <コマのフォルダ,…> <声のフォルダ> <アプリの画面のフォルダ> <出力.mp4> [毎秒のコマ数]   （SHEET_HOOK=sheet3d.py の絵）   （HN_AT=場面:割合,… で静止画だけ）
場面の順番は台本（hachinin_voice.py の LINES）のとおり。3Dの場面は timeline.json の同じ名前の場面、ap_ はアプリの画面（hachinin_appshot.py）。
字は全部 safe.py の範囲の中（Guard が確かめる）。効果音は foley.py（録音した本物の音だけ）。
"""
import ast, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_clip as MC, soundkit as SK, foley as FO
from make_clip import W, H
from ending import end_times, gap, CLICK
from tempo import tempo_check, LEAD, TAIL
from safe import SAFE, BTN, Guard, PHONE_W, PHONE_CY, dark_check, heads_check, cut_check
from sheet_hook import Hook
from hachinin_voice import ROUNDS, TEAMS
NAMES = {c: c for c in "ABCDEFGH"}      # 8人は A〜H。3Dの印・表・アプリの画面で同じ（2026-12-22 ユーザーの指定）
TNAME = ("赤牌", "青天井", "緑一色", "大蜜柑")
DIRS, VDIR, APP, OUTMP4 = sys.argv[1].split(","), *sys.argv[2:5]; RATE = int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5].isdigit() else 30
GR, OR, INK, WHITE, GOLD = (14, 91, 105), (231, 86, 32), (18, 52, 59), (255, 255, 255), (212, 160, 23); TC = [(208, 52, 44), (47, 98, 192), (46, 154, 88), (226, 124, 14)]
_t = ast.parse(open(os.path.join(HERE, "jansoucut_clip.py"), encoding="utf-8").read()); _n = {"font", "tw", "ease", "ctext", "plate", "frame3d", "screen", "phone", "put_phone"}; _t.body = [x for x in _t.body if isinstance(x, ast.FunctionDef) and x.name in _n]; assert len(_t.body) == len(_n); exec(compile(_t, "jansoucut_clip.py", "exec"))
G = Guard(); _ct = ctext
def ctext(im, x, y, s, z, col, w=900, chk=True):
    if chk and (len(col) < 4 or col[3] > 8): q = tw(s, z, w) / 2; G(s, x - q, y - z * .5, x + q, y + z * .5)
    _ct(im, x, y, s, z, col, w)
ctext, plate = G.watch(ctext, plate, tw)
TL = json.load(open(os.path.join(DIRS[0], "timeline.json"))); FPS = TL["fps"]; VO = json.load(open(os.path.join(VDIR, "voice.json"), encoding="utf-8")); T3 = {s["key"]: s["t"] for s in TL["shots"]}; META = json.load(open(os.path.join(APP, "meta.json")))
AP = {"sheet": .36, "ap_calc": .36, "ap_two": .45, "ap_pick": .70, "ap_rank": .60, "ap_graph": .36, "ap_keep": .36}      # 声が終わってから、次の声が出るまで（tempo.py の上限の中）
SHOTS = []; SAYS = []; FR = {}; _C = {}; SC = {}; PC = {}; BG = None; t_ = 0.0
for n, (k, L) in enumerate(VO):
    d = T3[k][1] - T3[k][0] if k in T3 else sum(x[1] for x in L) + .06 * (len(L) - 1) + AP[k]; SHOTS.append((k, t_, t_ + d)); u = t_ + .12
    for j, (c, q) in enumerate(L): SAYS.append((u, q, c, n, j, k)); u += q + gap(k, c)
    t_ += d
END = t_; ST = {k: (a, b) for k, a, b in SHOTS}
import koma; FR = koma.load(DIRS, FPS); NEED = koma.Need(); NEEDF = sys.argv[sys.argv.index("--need") + 1] if "--need" in sys.argv else ""      # --need <times.json>＝描く秒の一覧だけを書き出す（絵は作らない）
LOGO = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "favicon.png")).convert("RGBA")
# ---- 場面3D ----
def heads_at(t, a, b):
    k = koma.chikai(FR, t, a, b, FPS); return json.load(open(FR[k][:-4] + ".json")) if k is not None else {}
def bubble(im, p, tx, u, z=70, dy=-165, col=WHITE, ink=INK, till=9):
    """ふきだし。板は必ず安全な範囲の中（端の人の声でも、板だけ内側へ寄せて、三角で本人を指す）"""
    k = ease(u / .18) * (1 - ease((u - till) / .15))
    if k <= 0.01 or not p: return
    w = tw(tx, z) + 64; h = z + 56; hx, hy = p[0] * W, p[1] * H; x = max(SAFE[0] + w / 2, min(SAFE[2] - w / 2, hx)); y = max(SAFE[1] + 130 + h / 2, hy + dy); px = max(x - w / 2 + 44, min(x + w / 2 - 44, hx)); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).polygon([(px - 24, y + h / 2 - 4), (px + 24, y + h / 2 - 4), (px + (hx - px) * .5, y + h / 2 + 40)], fill=(*col, int(250 * k))); im.alpha_composite(ov); plate(im, x, y, w, h, col, int(250 * k), 30); ctext(im, x, y - 2, tx, z, (*ink, int(255 * k)))
def title(im, s, u, col=GR, z=88, y=368, ink=WHITE):
    q = ease((u - .1) / .25)
    while tw(s, z) > SAFE[2] - SAFE[0] - 70: z -= 2
    if q > 0: plate(im, W / 2, y, tw(s, z) + 70, z + 58, col, int(245 * q), 20); ctext(im, W / 2, y - 2, s, z, (*ink, int(255 * q)))
def tag(im, x, y, c, col, r=36): ImageDraw.Draw(im).ellipse((x - r, y - r, x + r, y + r), fill=col, outline=WHITE, width=5); ctext(im, x, y - 1, c, int(r * 1.15), WHITE)
def matrix(im, k, u, d):
    """8×8 の表: だれと何回、同じ卓になったか（まだ＝0）。1回終わるごとに増えて、増えたマスが光る"""
    done = [(-9 if k == "three" else .35)] + [(x + .30 if k == "three" else 99) for x in TL["three"][1:]]; q = ease((u - .05) / .25) if k == "swap" else 1.0; X0, C, Y0, R, HD = 148, 87, 380, 50, 88; N = "ABCDEFGH"
    n = sum(u >= x for x in done); fl = max([0] + [1 - (u - x) / .7 for x in done if 0 <= u - x < .7])
    plate(im, W / 2, 551, 836, 540, WHITE, int(250 * q), 22)
    if q < .6: return
    ctext(im, W / 2, 316, f"{n}回目まで　だれと何回あたった？" if n else "だれと何回あたった？", 42, INK)
    for i, c in enumerate(N): tag(im, X0 + HD + C * i + C / 2, Y0 + 2, NAMES[c][0], GR if i < 4 else OR, 23); tag(im, X0 + HD / 2, Y0 + R * (i + 1), NAMES[c][0], GR if i < 4 else OR, 23)
    for i, a in enumerate(N):
        for j, b in enumerate(N):
            x, y = X0 + HD + C * j + C / 2, Y0 + R * (i + 1)
            if i == j: plate(im, x, y, C - 8, R - 7, (206, 214, 212), 255, 8); continue
            cnt = [sum(a in t and b in t for t in r) for r in ROUNDS[:n]]; v = sum(cnt); hot = cnt and cnt[-1] and fl > 0
            col = (240, 243, 242) if not v else (201, 232, 214) if v == 1 else (120, 196, 158) if v == 2 else (46, 140, 104)
            if hot: col = tuple(int(c0 + (c1 - c0) * fl) for c0, c1 in zip(col, (255, 214, 92)))
            z = 1 + .12 * fl if hot else 1; plate(im, x, y, (C - 8) * z, (R - 7) * z, col, 255, 8); ctext(im, x, y - 1, str(v), 36, (165, 176, 174) if not v else WHITE if v > 2 and not hot else INK)
def over(im, t, k, a, b):
    u = t - a; d = b - a; h = heads_at(t, a, b)
    if k == "home": title(im, "8人集まったら", u + .4, WHITE, 100, 350, INK);      # 題字は、1コマ目からはっきり出す（一覧で表紙になる）
    if k == "home": bubble(im, h.get("B"), "ただいまー！", u - .35, 64, -150)
    if k == "play":      # わいわい打っている感じ
        bubble(im, h.get("D"), "うわー！", u - 1.62, 66); bubble(im, h.get("B"), "ロン！", u - 1.12, 74, -170, OR, WHITE)
    if k == "arrive":
        if u < d * .66: bubble(im, h.get("G"), "ただいま！", u - 1.15)
        else: bubble(im, h.get("A"), "おかえり！", u - d * .66 - .12)
    if k == "want": bubble(im, h.get("F"), "うちらもやりたい！", u - .35)
    if k == "two": title(im, "4人 × 2卓", u)
    if k in ("swap", "three"):
        for n, (x, y) in ((n, v) for n, v in h.items() if n[0] != "_"): tag(im, x * W, y * H, NAMES[n][0], GR if n in "ABCD" else OR)
        matrix(im, k, u, d)
        if k == "three" and u > TL["three"][2] + 1.0: bubble_ok(im, u - TL["three"][2] - 1.0)
    if k == "team":
        for i, (g, c, nm) in enumerate(zip(("A・E", "B・F", "C・G", "D・H"), TC, TNAME)):
            z = ease((u - d * .34 - .07 * i) / .25)
            if z > 0: x = W / 2 + (i - 1.5) * 206; plate(im, x, 355 + 20 * (1 - z), 196, 150, c, int(250 * z)); ctext(im, x, 326 + 20 * (1 - z), nm, 56, (255, 255, 255, int(255 * z))); ctext(im, x, 392 + 20 * (1 - z), g, 42, (255, 255, 255, int(255 * z)))
    if k == "pain": m = SAYS_AT3["pain", 1] - a; bubble(im, h.get("C"), "もう1回計算…", u - .3, till=m - .4); bubble(im, h.get("F"), "また違う！", u - m)
    if k == "cheer": m = SAYS_AT3["cheer", 1] - a - .1; bubble(im, h.get("A"), "赤牌、1位だ！", u - .1, col=TC[0], ink=WHITE, till=m - .25); bubble(im, h.get("B"), "次トップなら逆転！", u - m, dy=-190, col=TC[1], ink=WHITE)      # 言うのは、点差が近い2位の青天井（4位や3位が言うと、直前のアプリの点数と合わない）
    if k == "clap": title(im, "優勝　赤牌", u, TC[0], 104)
def bubble_ok(im, u): q = ease(u / .2); plate(im, W / 2, 1420, 640, 116, OR, int(245 * q)); ctext(im, W / 2, 1418, "全員と1回以上！", 66, (255, 255, 255, int(255 * q)))
SAYS_AT = {(k, j): a for a, d, c, n, j, k in SAYS}; END_T = end_times(dict(VO)["ap_end"])      # 締めの「まじゃすこ」と言い始める時刻
def subtitle(im, t):
    s = next(((c, k, a) for a, du, c, n, j, k in SAYS if a <= t < a + du + .10), None)
    if not s or s[1].startswith("ap_"): return
    if s[1] == "three" and t - ST["three"][0] > TL["three"][2] + 1.0: return      # 「全員と1回以上！」が出る所
    tx = s[0].rstrip("、。"); top = s[1] in ("swap", "three"); z = 62 if top else 74      # 組み替えの場面は、卓の下に小さめの字で置く（表と卓の間だと、席を移る印にかぶる）
    while tw(tx, z) > (BTN[0] - W / 2) * 2 - 60: z -= 2
    y = 1444 if top else 362 if s[1] == "sheet" else 1410; plate(im, W / 2, y, tw(tx, z) + 76, z + (48 if top else 60), OR if s[1] in ("pain", "sheet") else GR, 238); ctext(im, W / 2, y - 2, tx, z, WHITE)
# ---- アプリの画面（動く） ----
PW, PY = PHONE_W, PHONE_CY; VW_ = META["vw"]; KS = 780 / VW_; ROW = META["rows"]; RX = (VW_ - 32) / 2      # KS＝画面の1px → 絵のpx
def app_bg():
    global BG
    if BG is None: a, b = T3["pain"]; BG = Image.blend(frame3d(b - .05, "pain", a, b).filter(ImageFilter.GaussianBlur(34)), Image.new("RGB", (W, H), (10, 58, 68)), .62).convert("RGBA")
    return BG.copy()
def scr(im, s, dy=0, tap=None):
    """画面の絵 s（幅780）をスマホに入れて置く。tap=(x, y, 進み) は指で押した所（アプリの画面の座標）"""
    if abs(dy) < 1: G("スマホの絵", W / 2 - PW / 2, PY - PW * 1.03, W / 2 + PW / 2, PY + PW * 1.03)
    SC["_dyn"] = s; PC.pop(("_dyn", PW), None); put_phone(im, "_dyn", PW, W / 2, PY + dy); k = (PW - 2 * round(PW * .035)) / VW_; ox, oy = W / 2 - PW / 2 + round(PW * .035), PY + dy - PW * 1.03 + round(PW * .035) + round(PW * .10)
    if tap and 0 <= tap[2] < 1: r = 30 + 34 * tap[2]; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((ox + tap[0] * k - r, oy + tap[1] * k - r, ox + tap[0] * k + r, oy + tap[1] * k + r), fill=(*OR, int(150 * (1 - tap[2])))); im.alpha_composite(ov)
    return lambda x, y: (ox + x * k, oy + y * k)
def at(name, y):
    s = screen(name); y = int(max(0, min(s.height - 1584, y * KS))); o = s.crop((0, y, 780, y + 1584))
    if y: o.paste(s.getpixel((390, 2)), (0, 0, 780, 4))      # スマホの上の帯は、絵の上端の色になる。下へ送っても色が変わらないようにそろえる
    return o
def head(im, big, small, u):
    from safe import HEAD_BIG, HEAD_SMALL, HEAD_ONE
    a = ease(u / .25); z = 72
    if a <= 0: return
    while tw(big, z) > SAFE[2] - SAFE[0]: z -= 2
    ctext(im, W / 2, HEAD_BIG if small else HEAD_ONE, big, z, (255, 255, 255, int(255 * a))); ctext(im, W / 2, HEAD_SMALL, small, 36, (205, 233, 234, int(255 * a)), 700) if small else None
CHIP, OKB = META["chip"], META["ok"]      # 押す所・チーム順位の行（ROW: 上端・高さ）は、撮る時に測った座標
def seq(d):      # 選ぶ → 打つ の時刻 [(秒, 絵, 押す所)]
    o = [(.0, "pick0", None)]; t = .25
    for i in range(4): o.append((t, f"pick{i + 1}", CHIP[i])); t += .15
    t += .06
    for n in range(9): o.append((t, f"type{n:02d}", META["field"][n // 3] if n % 3 == 0 else None)); t += .075 + (.07 if n % 3 == 2 else 0)
    o.append((t + .05, "filled", None)); return o
def app(t, k, a, b):
    im = app_bg(); u = t - a; d = b - a
    if k == "ap_calc": scr(im, at("before", 0), 1150 * (1 - ease(u / .5))); head(im, "そこで、まじゃすこ", "ダウンロードなしで、すぐ使える", u - .1)
    elif k == "ap_two": two_(im, u, d)
    elif k == "ap_pick": q = [x for x in seq(d) if u >= x[0]][-1]; scr(im, screen(q[1]), 0, (*q[2], (u - q[0]) / .18) if q[2] else None); head(im, "4人を選んで、点数を入れる" if q[1] != "filled" else "残り1人は、自動で入る", "卓ごとに、打った4人だけ", u)
    elif k == "ap_rank":
        if u < .36: scr(im, screen("filled"), 0, (*OKB, (u - .12) / .24))
        else:
            z = (u - .75) / .40; s = at("before", 0) if z < 1 else at("after", 0)
            if 0 <= z < 1:      # 2位の赤が上へ、1位の青が下へ
                z = z * z * (3 - 2 * z); s = s.copy(); r = [s.crop((48, int(KS * y), 732, int(KS * (y + h_)))) for y, h_ in ROW[:2]]; ImageDraw.Draw(s).rectangle((48, int(KS * ROW[0][0]), 732, int(KS * sum(ROW[1]))), fill=(255, 255, 255)); dy = KS * (ROW[1][0] - ROW[0][0]) * z; s.paste(r[0], (48, int(KS * ROW[0][0] + dy))); s.paste(r[1], (48, int(KS * ROW[1][0] - dy)))
            P = scr(im, s)
            if u > 1.18: x0, y0 = P(18, ROW[0][0] - 2); x1, y1 = P(VW_ - 18, sum(ROW[0])); w_ = 7 + 5 * max(0, 1 - (u - 1.18) / .4); ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y1), 18, outline=TC[0], width=int(w_))
        head(im, "点数を入れると…" if u < .8 else "赤牌が、1位に！", "チームの順位も、その場で変わる", u)
    elif k == "ap_graph":
        c = META["top"]["chart"] - 70; f = (0 if u < .3 else 330 * ease((u - .3) / .35) if u < .85 else 330 + (c - 330) * (lambda z: z * z * (3 - 2 * z))(min(1, (u - .85) / .65))); scr(im, at("after", f)); head(im, "順位表も、グラフも", "点数を入れるだけで、自動でできる", u)
    elif k == "ap_keep":
        c_ = CIR["chart"] - 60; i = int(u > .75); f = c_ + (0 if u < 1.65 else (CIR["rank"] - 60 - c_) * (lambda z: z * z * (3 - 2 * z))(min(1, (u - 1.65) / .5))); scr(im, at(f"circle{i}", f)); head(im, "仲間ページに、たまっていく", "3年分の集まりも、推移と順位で", u)
    return im
def two_(im, u, d):
    """2つの卓のスマホ: 1卓のスマホから、URLが2卓へ飛ぶ → 同じ画面が開く → それぞれの卓の4人の点数を入れる → 両方に ✓（2026-12-24。人数が多い動画の良さ「だれのスマホからでも記録できる」）"""
    t1, t2 = SAYS_AT["ap_two", 1] - ST["ap_two"][0] - .06, SAYS_AT["ap_two", 2] - ST["ap_two"][0]; q = ease(u / .32); w = 396; cy = 942; XS = (W / 2 - 214, W / 2 + 214); arr = .86; base = screen("two"); OFF_ = Image.new("RGB", base.size, (24, 34, 37)); w0 = PW + (w - PW) * q; x0 = W / 2 + (XS[0] - W / 2) * q; y0 = PY + (cy - PY) * q
    for i in (1, 0):
        k_ = 1.0 if i == 0 else ease((u - .06) / .28)
        if k_ <= .02: continue
        v = 0 if i == 0 else ease((u - arr) / .22); x, y, ww = (x0, y0, w0) if i == 0 else (XS[1], cy + 70 * (1 - k_), w); s = base if i == 0 or v >= 1 else Image.blend(OFF_, base, v); z = ease((u - t1 - .10 * i) / .24)
        if z > 0:      # 点数入力の画面が、下から出てくる
            a, b = screen("two_" + "ab"[i]), int(1585 * (1 - z)); s = Image.blend(base, a, z) if z < .35 else a if z >= 1 else (lambda o: (o.paste(a.crop((0, 0, 780, 1585 - b)), (0, b)), o)[1])(Image.blend(base, Image.new("RGB", base.size, (0, 0, 0)), .45 * z))
        g = max(0, 1 - (u - arr) / .5) if i == 1 and u >= arr else 0
        if g > 0: m = 8 + 22 * (1 - g); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((x - ww / 2 - m, y - ww * 1.03 - m, x + ww / 2 + m, y + ww * 1.03 + m), ww * .15 + m, outline=(255, 214, 120, int(255 * g)), width=9); im.alpha_composite(ov)
        p = phone(s, int(round(ww))); im.alpha_composite(p, (int(round(x - p.width / 2)), int(round(y - p.height / 2)))); al = int(255 * (q if i == 0 else k_)); plate(im, x, cy - w * 1.03 - 52, 250, 70, WHITE, al, 35); ctext(im, x, cy - w * 1.03 - 54, f"{i + 1}卓のスマホ", 40, (*INK, al))
        c_ = (u - t2 - .14 * i) / .20
        if c_ > 0: r_ = 58 * ease(c_) * (1 + .25 * max(0, 1 - abs(c_ - .9) / .5)); x_, y_ = x + ww / 2 - 52, y + ww * 1.03 - 74; ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); g_ = ImageDraw.Draw(ov); g_.ellipse((x_ - r_, y_ - r_, x_ + r_, y_ + r_), fill=(28, 135, 84, 255), outline=WHITE, width=6); g_.line([(x_ - r_ * .42, y_ + r_ * .02), (x_ - r_ * .10, y_ + r_ * .34), (x_ + r_ * .46, y_ - r_ * .32)], fill=WHITE, width=11, joint="curve"); im.alpha_composite(ov)
    z = (u - .34) / (arr - .34)
    if 0 < z < 1: z = z * z * (3 - 2 * z); x = XS[0] + (XS[1] - XS[0]) * z; y = cy - 150 - 90 * 4 * z * (1 - z); plate(im, x, y, 180, 82, OR, 250, 41); ctext(im, x, y - 2, "URL", 50, WHITE)
    head(im, "URLを送るだけ" if u < t1 else "どちらの卓からでも、記録", "みんなのスマホで、同じゲームが開く" if u < t1 else "それぞれの卓で、打った4人の点数を入れる", u if u < t1 else u - t1)
CIR = json.load(open(os.path.join(APP, "circle.json"))) if os.path.exists(os.path.join(APP, "circle.json")) else None; HK = Hook(os.environ["SHEET_HOOK"])
def sheet_(t, a, b, key="sheet"):
    """困りごと: 手書きのスコアが読めない・合わない（どの動画でも、まじゃすこの説明の直前。sheet_hook.py）"""
    u = t - a; d = b - a; cut = SAYS_AT[key, 1] - a if (key, 1) in SAYS_AT else d * .5; im = HK(u, d, cut); m_ = HK.to(HK.p["mess"], u, d, cut); bubble(im, (m_[0] / W, m_[1] / H - .035), "これ、なんて読む？", u - .25, 66, -150, till=cut - .45); q = u - cut - .55; m_ = HK.to(HK.p["total"], u, d, cut); bubble(im, (m_[0] / W, m_[1] / H - .045), "合計が +3？　0になるはず", q, 58, -160); return im
def endcard(im, u, lead=None, up=0, T=None, top="麻雀のスコア記録アプリは", kw="まじゃすこ"):
    """締め（全動画に共通。ending.py）: みんなの笑顔の絵の上に緑のぼかしを敷き、**上から ロゴのマーク →「麻雀のスコア記録アプリは」→［検索窓: まじゃすこ］**（ロゴは 2026-12-23 ユーザーの指定で戻した。**「で。」は声だけで、字は出さない**＝同じ日の指定）。
    窓には、声に合わせて1字ずつ打たれ、打ち終わると虫めがねが押される。ほかの字は出さない（2026-12-23 ユーザーの指定）。up＝字の組を上へ詰める量（その分ロゴを小さくする）。lead は使わない。top＝窓の上の字（チップの動画だけ「チップありの麻雀も」。ending.py の CHIP_HEAD）。顔は y 830 より下に置く（framefit の top）"""
    from ending import CLICK, rows
    z, yt, y0, yb = rows(up); q = ease(u / .3); g = np.zeros((H, 1), np.uint8); y = np.arange(H); g[:, 0] = np.clip((1 - np.clip((y - yb + 20) / 150, 0, 1)) * 235, 0, 255) * q; ov = Image.new("RGBA", (W, H), (*GR, 255)); ov.putalpha(Image.fromarray(g).resize((W, H))); im.alpha_composite(ov); al = int(255 * q); t0 = T["まじゃすこ"] if T else .9
    pop = 1 + .10 * max(0., 1 - abs(u - .30) / .12); z2 = int(z * (.8 + .2 * q) * pop); lg = LOGO.resize((z2, z2), Image.LANCZOS); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * q))); plate(im, W / 2, 294 + z / 2, z2 + 12, z2 + 12, WHITE, int(255 * q), int(z2 * .17)); im.alpha_composite(lg, (int(W / 2 - z2 / 2), int(294 + z / 2 - z2 / 2)))      # ロゴのマーク（SAFE の上の端から。緑の地に溶けないように白いふち）
    ctext(im, W / 2, yt, top, 66, (255, 255, 255, al)); WD_, HT_ = 800, 150; plate(im, W / 2, y0, WD_, HT_, WHITE, al, 75); d = ImageDraw.Draw(im); n = max(0, min(len(kw), int((u - t0) / (.55 / len(kw))) + 1)) if u >= t0 else 0; tx = kw[:n]; x0 = W / 2 - WD_ / 2 + 62
    if n: ctext(im, x0 + tw(tx, 100) / 2, y0 - 4, tx, 100, (*INK, al))
    if int(u * 3) % 2 == 0: x_ = x0 + (tw(tx, 100) + 8 if n else 0); d.rectangle((x_, y0 - 48, x_ + 6, y0 + 46), fill=(*GR, al))      # 点滅するカーソル
    k = max(0., 1 - abs(u - t0 - CLICK) / .16); r = 55 + 5 * k; cx = W / 2 + WD_ / 2 - 75; d.ellipse((cx - r, y0 - r, cx + r, y0 + r), fill=(*OR, al)); d.ellipse((cx - 27, y0 - 30, cx + 15, y0 + 12), outline=(255, 255, 255, al), width=10); d.line((cx + 10, y0 + 8, cx + 30, y0 + 28), fill=(255, 255, 255, al), width=12)      # 虫めがねのボタン
    if k > 0: r2 = 59 + 34 * (1 - k); d.ellipse((cx - r2, y0 - r2, cx + r2, y0 + r2), outline=(255, 255, 255, int(200 * k)), width=6)
    m = u - t0 - CLICK; v = min(1., max(0., (m + .62) / .50)); v = v * v * (3 - 2 * v); a_ = int(255 * min(1., max(0., (m + .62) / .12), max(0., (1.0 - m) / .25)))      # マウスの矢印: 下から動いてきて、虫めがねを押し、少しして消える
    if a_ > 0: s_ = 4.3 * (1 - .14 * k); x_, y_ = cx + 46 * (1 - v), y0 + 4 + 250 * (1 - v); L_ = Image.new("RGBA", (W, H), (0, 0, 0, 0)); P_ = [(x_ + p * s_, y_ + r_ * s_) for p, r_ in ((0, 0), (0, 17), (3.9, 13.3), (6.6, 19.4), (9.4, 18.2), (6.7, 12.2), (12, 12.2))]; g_ = ImageDraw.Draw(L_); g_.polygon([(p + 4, r_ + 6) for p, r_ in P_], fill=(0, 0, 0, a_ // 4)); g_.polygon(P_, fill=(255, 255, 255, a_)); g_.line(P_ + P_[:2], fill=(*INK, a_), width=6, joint="curve"); im.alpha_composite(L_)
# ---- 音 ----
def cues():
    s = lambda k: ST[k][0]; d = lambda k: ST[k][1] - ST[k][0]; c = [FO.cue(s("home") + x, "置く", g) for x, g in ((.35, -9), (.95, -9))] + [FO.cue(s("play") + x, "牌", g) for x, g in ((.29, 3), (1.30, -3))]
    c += FO.opt(s("home") + .05, "キャリー") + FO.opt(s("home") + .05, "雪の足音")
    c += [FO.cue(s("arrive") + .05, "ふすま"), FO.cue(s("arrive") + 1.35, "置く", -2), FO.cue(s("watch") + .7, "牌", -2), FO.cue(s("two") + .15, "置く", 2), FO.cue(s("two") + .60, "置く", -3)]
    c += [FO.cue(s("swap") + .35, "めくる"), FO.cue(s("swap") + d("swap") - .15, "置く"), FO.cue(s("three") + TL["three"][1] + .05, "置く"), FO.cue(s("three") + TL["three"][1] + .30, "めくる"), FO.cue(s("three") + TL["three"][2] + .05, "置く"), FO.cue(s("three") + TL["three"][2] + .30, "めくる")]
    c += [FO.cue(s("team") + d("team") * .34 + .07 * i, "布", -1 - i) for i in (0, 2)] + [FO.cue(s("pain") + .35, "鉛筆"), FO.cue(s("sheet") + .02, "紙"), FO.cue(SAYS_AT["sheet", 1] + .25, "鉛筆", 2)]
    q = seq(d("ap_pick")); c += [FO.cue(s("ap_pick") + x[0], "タップ", 0 if x[1][:4] == "pick" else -4) for x in q[1:-1]] + [FO.cue(s("ap_rank") + .12, "タップ", 2), FO.cue(s("ap_rank") + .78, "めくる", 2)]
    c += [FO.cue(s("ap_two") + x, n_, g) for x, n_, g in ((.36, "めくる", 0), (.86, "置く", -1), (SAYS_AT["ap_two", 1] - s("ap_two") - .04, "めくる", 0), (SAYS_AT["ap_two", 2] - s("ap_two") + .04, "タップ", 2), (SAYS_AT["ap_two", 2] - s("ap_two") + .18, "タップ", 2))]
    c += [FO.cue(s("ap_end") + .05, "拍手", -3), FO.cue(s("ap_end") + END_T["まじゃすこ"] + CLICK, "クリック")] + [FO.cue(s("cheer") + .15, "牌", -2), FO.cue(s("clap") + .1, "拍手")] + [FO.cue(s("ap_keep") + x, "めくる", -2) for x in (.75,)]
    return c
def audio(path):
    SR = SK.SR; v = np.zeros(int(END * SR))
    for a, du, c, n, j, k in SAYS: x = SK.decode(os.path.join(VDIR, "voice", f"s{n:02d}_{j}.wav"), SR); i = int(a * SR); v[i:i + len(x)] += x[:len(v) - i]
    v *= .9 / (np.abs(v).max() + 1e-9); bed = None
    try: bed = (SK.decode(SK.fetch(os.environ.get("JS_BGM", "mixkit-silver-lining-1191")), SR), 0.0, 0.0)
    except Exception as e: print("曲なし", e)
    y = SK.mix(END, v, bed, cues(), [], bed_db=-16)[:len(v)]; SK.write_wav(path, y / (np.abs(y).max() + 1e-9) * .9, SR)
def comp(t):
    k, a, b = next((s for s in SHOTS if s[1] <= t < s[2]), SHOTS[-1])
    if k.startswith("ap_") and k not in T3: return app(t, k, a, b).convert("RGB")
    if k == "sheet": im = sheet_(t, a, b); subtitle(im, t); return im.convert("RGB")
    a3, b3 = T3[k]; o = a3 - a; im = frame3d(t + o, k, a3, b3).convert("RGBA"); (endcard(im, t - a, T=END_T) if k == "ap_end" else over(im, t + o, k, a3, b3)); subtitle(im, t); return im.convert("RGB")
_s = {k: ST[k][0] - T3[k][0] for k in T3}; SAYS_AT3 = {(k, j): v - _s.get(k, 0) for (k, j), v in SAYS_AT.items()}
def tempo_(): return tempo_check(ST, [(a, d, c, k, j) for a, d, c, n, j, k in SAYS], ("play", "arrive", "want", "two", "swap", "three", "team", "cheer", "clap", "ap_two", "ap_pick", "ap_rank"))
def main():
    if os.environ.get("HN_AT"):
        for x in os.environ["HN_AT"].split(","): x, _, u = x.partition(":"); a, b = ST[x]; comp(a + (b - a) * float(u or .7)).save(os.path.join(os.path.dirname(OUTMP4), f"at_{x}_{u or 7}.png"))
        G.report(); tempo_(); return
    if NEEDF:
        for f in range(int(END * RATE)):
            t = f / RATE; k, a, b = next((s for s in SHOTS if s[1] <= t < s[2]), SHOTS[-1])
            if k in T3: frame3d(t + T3[k][0] - a, k, *T3[k])
        app_bg(); NEED.save(NEEDF); sys.exit(0)
    wav = OUTMP4 + ".wav"; audio(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(RATE), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTMP4], stdin=subprocess.PIPE)
    for f in range(int(END * RATE)): ff.stdin.write(comp(f / RATE).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); G.report(); SK.voice_check(OUTMP4, [(a, d, c, os.path.join(VDIR, "voice", f"s{n:02d}_{j}.wav")) for a, d, c, n, j, k in SAYS]); tempo_(); dark_check(FR); cut_check(list(FR.values())); NEED.report(); [heads_check([x for x in [FR[max(q for q in FR if a3 * FPS <= q < b3 * FPS)][:-4] + ".json"] if os.path.exists(x)], k) for k, (a3, b3) in T3.items()]; print("ok", round(END, 1), "秒")
if __name__ == "__main__": main()

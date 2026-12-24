# -*- coding: utf-8 -*-
"""「親戚16人でチーム戦」（shinseki3d.py のコマ）に、字幕・音・まじゃすこの紹介をのせて mp4 にする。
  NOTO_JP_STATIC=… SOUND_CACHE=… python tools/b3d/shinseki_clip.py <コマのフォルダ,…> <声のフォルダ> <アプリの画面のフォルダ> <出力.mp4> [毎秒のコマ数]   （HN_AT=場面,場面 で静止画だけ）
字の板・スマホ・ふきだしは jansoucut_clip.py の関数を借りる。
"""
import ast, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_clip as MC, soundkit as SK, foley as FO
from make_clip import W, H
from ending import end_times, gap, CLICK
from safe import SAFE, BTN, Guard, PHONE_W, PHONE_CY, dark_check, heads_check, cut_check
DIRS, VDIR, APP, OUTMP4 = sys.argv[1].split(","), *sys.argv[2:5]; RATE = int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5].isdigit() else 30
GR, OR, INK, WHITE = (14, 91, 105), (231, 86, 32), (18, 52, 59), (255, 255, 255); TC = [(208, 52, 44), (47, 98, 192), (46, 154, 88), (226, 124, 14)]
_t = ast.parse(open(os.path.join(HERE, "jansoucut_clip.py"), encoding="utf-8").read()); _n = {"font", "tw", "ease", "ctext", "plate", "frame3d", "screen", "phone", "put_phone"}; _t.body = [x for x in _t.body if isinstance(x, ast.FunctionDef) and x.name in _n]; assert len(_t.body) == len(_n); exec(compile(_t, "jansoucut_clip.py", "exec"))
G = Guard(); _ct = ctext; PW, PY = PHONE_W, PHONE_CY; META = json.load(open(os.path.join(sys.argv[3], "meta.json"))); ROWS = META["rows"]; VW_ = META["vw"]; KS = 780 / VW_      # ROWS＝チーム順位の行（画面の座標）
_t = ast.parse(open(os.path.join(HERE, "hachinin_clip.py"), encoding="utf-8").read()); _n = {"ctext", "bubble", "title", "head", "scr", "at", "endcard"}; _t.body = [x for x in _t.body if isinstance(x, ast.FunctionDef) and x.name in _n]; assert len(_t.body) == len(_n); exec(compile(_t, "hachinin_clip.py", "exec"))      # 安全な範囲の中に置く字の板・ふきだし・見出し
ctext, plate = G.watch(ctext, plate, tw)      # 行の間が詰まっていないかも確かめる
TL = json.load(open(os.path.join(DIRS[0], "timeline.json"))); FPS = TL["fps"]; VO = json.load(open(os.path.join(VDIR, "voice.json"), encoding="utf-8")); VK = {k: (n, L) for n, (k, L) in enumerate(VO)}
SHOTS = [(s["key"], *s["t"]) for s in TL["shots"]]; FIN = SHOTS.pop()[1:]; OCHI = SHOTS.pop()[1:]; RAKU = SHOTS.pop()[1:]; t_ = SHOTS[-1][2]      # FIN＝締めの笑顔の場面（3Dの時刻）。アプリの紹介のあとに出す
for k, p in {"ap_calc": .3, "ap_team": .4, "ap_many": .5, "ap_pick": .5, "ap_rank": 1.4, "raku": .7, "ochi": 1.3, "ap_keep": .5, "ap_end": 1.5}.items(): d = sum(x[1] for x in VK[k][1]) + .06 * (len(VK[k][1]) - 1) + p; d = FIN[1] - FIN[0] if k == "ap_end" else d; SHOTS.append((k, t_, t_ + d)); t_ += d
END = t_; ST = {k: (a, b) for k, a, b in SHOTS}; SAYS = []; FR = {}; _C = {}; SC = {}; PC = {}; BG = None
for k, a, b in SHOTS:
    u = a + .12
    for j, (c, d) in enumerate(VK[k][1]): SAYS.append((u, d, c, VK[k][0], j, k)); u += d + gap(k, c)
SAYS_AT = {(k, j): a for a, d, c, n, j, k in SAYS}
from tempo import tempo_check
import koma; FR = koma.load(DIRS, FPS); NEED = koma.Need(); NEEDF = sys.argv[sys.argv.index("--need") + 1] if "--need" in sys.argv else ""      # --need <times.json>＝描く秒の一覧だけを書き出す（絵は作らない）
LOGO = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "favicon.png")).convert("RGBA")
def app_bg():
    global BG
    if BG is None: a, b = ST["shiranai"]; BG = Image.blend(frame3d(b - .05, "shiranai", a, b).filter(ImageFilter.GaussianBlur(34)), Image.new("RGB", (W, H), (10, 58, 68)), .62).convert("RGBA")
    return BG.copy()
def seq():      # 選ぶ → 打つ の時刻 [(秒, 絵, 押す所)]
    o = [(.0, "pick0", None)]; t = .35
    for i in range(4): o.append((t, f"pick{i + 1}", META["chip"][i])); t += .22
    o += [(t + .02, "scr1", None), (t + .07, "scr2", None)]; t += .12
    for n in range(9): o.append((t, f"type{n:02d}", META["field"][n // 3] if n % 3 == 0 else None)); t += .10 + (.09 if n % 3 == 2 else 0)
    o.append((t + .10, "filled", META["auto"])); f_ = max(1., (ST["ap_pick"][1] - ST["ap_pick"][0] - .9) / (t + .10)); return [(x[0] * f_, *x[1:]) for x in o]      # 声の長さに合わせて、ゆっくりにする      # 「残り1人を自動入力」を押すと、同じ場所が「入力完了」に変わる
BOX = [[int(v * KS) for v in q] for q in META["box"]]      # teams.png の、4チームの名前が入る所（上・下・左・右）。撮る時に測る
def teams(q):
    """チームの枠に、名前が順に入っていく（0〜1）"""
    n = int(max(0, min(1, q)) * 32); nm = f"teams@{n}"
    if nm not in SC:
        s = screen("teams").copy(); g = ImageDraw.Draw(s)
        for j, (y0, y1, x0, x1) in enumerate(BOX):
            z = max(0, min(1, n / 8 - j)); x = x0 + int((x1 - x0) * z)
            if z < 1: g.rectangle((x, y0, x1, y1), fill=(255, 255, 255))
        SC[nm] = s
    return nm
def rank3(z):
    """チーム順位: メダルの列はそのまま、3位の行が1位へ、1・2位の行が1つずつ下へ（名前と点数の所だけが動く）。z<0＝点数だけ変わった所"""
    B, A = at("before", 0).copy(), at("after", 0); x0 = int(62 * KS); q = lambda v: int(round(v * KS)); C = [A.crop((x0, q(y) + 3, 780, q(y + h) - 3)) for y, h in ROWS[:4]]; Y = [y for y, _ in ROWS[:4]]; z = max(0., min(1., z)); z = z * z * (3 - 2 * z); d = ImageDraw.Draw(B); d.rectangle((x0, q(Y[0]) + 3, 780, q(Y[3] + ROWS[3][1]) - 3), fill=WHITE)
    for m, n0 in ((3, 3), (1, 0), (2, 1), (0, 2)):      # 後の順位 m の行は、前は n0 番目にいた（最後に描く＝上がる行を手前に）
        y = q(Y[n0] + (Y[m] - Y[n0]) * z) + 3
        B.paste(C[m], (x0, y))
    return B
def app(t, k, a, b):
    im = app_bg(); u = t - a; d = b - a; CY = PY
    if k == "ap_calc": z = max(0, min(1, (u - 1.0) / 1.2)); scr(im, at("before", 330 * z * z * (3 - 2 * z)), 1100 * (1 - ease(u / .5))); head(im, "まじゃすこなら、全自動", "ダウンロードなしで、すぐ使える", u - .1)
    elif k == "ap_team": put_phone(im, teams(u / (d - .5)), PW, W / 2, CY); head(im, "Mリーグのようなチーム戦", "四麻は、4チームから", u)
    elif k == "ap_many":      # 家族も友人も: チームの枠が、下へどんどん続く
        s_ = screen("teams8"); h_ = screen("teams").height; z = max(0, min(1, (u - .15) / (d - .75))); z = z * z * (3 - 2 * z); n_ = f"many@{int(z * 90)}"
        if n_ not in SC:
            SC[n_] = s_.crop((0, int((s_.height - h_) * int(z * 90) / 90), 780, int((s_.height - h_) * int(z * 90) / 90) + h_))
            SC[n_].paste(screen("teams").getpixel((390, 2)), (0, 0, 780, 4))      # スマホの上の帯は、絵の上端の色になる。流れる間に色が変わらないようにそろえる
        put_phone(im, n_, PW, W / 2, CY); head(im, "何チームでも作れる", "家族でも、友人とでも", u)
    elif k == "ap_pick":
        q = [x for x in seq() if u >= x[0]][-1]; scr(im, screen(q[1]), 0, (*q[2], (u - q[0]) / .18) if q[2] else None); head(im, "打った人を選ぶ" if q[1][:4] == "pick" else "点数を入力するだけ", "それぞれの卓のスマホから、同時に入れられる" if q[1][:4] == "pick" else "中学生・高校生も、すぐにスコア計算ができる", u)
    elif k == "ap_rank":      # じいじのトップで、3位の「中学生と祖父母」が1位へ
        if u < .28: scr(im, screen("filled"), 0, (*META["ok"], (u - .04) / .24))
        else:
            z = (u - 1.08) / .42; f = 0 if u < 2.1 else 330 * ease((u - 2.1) / .4); s = at("before", 0) if z < 0 else rank3(z) if z < 1 else at("after", f); P = scr(im, s)      # 前の順位（3位・-21.3）を読ませてから、点数が変わると同時に行が1位へ上がる
            if z < 0: y, h = ROWS[2]; x0, y0 = P(5, y + 1); x1, y1 = P(VW_ - 5, y + h - 1); ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y1), 18, outline=TC[3], width=9)
            if z >= 1 and u < 2.1: y, h = ROWS[0]; x0, y0 = P(5, y + 1); x1, y1 = P(VW_ - 5, y + h - 1); ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y1), 18, outline=TC[3], width=9)
        head(im, "点数を入れると…" if u < 1.08 else "じいじで、逆転1位！" if u < 2.1 else "16人分も、一瞬で計算", "チームの順位が、その場で変わる" if u < 2.1 else "個人の順位も、自動", u)
    elif k == "ap_keep": c = META["top"]["chart"] - 70; f = c * (lambda z: z * z * (3 - 2 * z))(min(1, max(0, (u - .3) / (d - .7)))); scr(im, at("after", f)); head(im, "来年も見返せる", "ログインしておくと、アカウントに残る", u)
    return im
def tag(im, x, y, c, col, r=38):
    x = max(SAFE[0] + r, min(SAFE[2] - r, x)); ImageDraw.Draw(im).ellipse((x - r, y - r, x + r, y + r), fill=col, outline=WHITE, width=5); ctext(im, x, y - 1, c, int(r * 1.15), WHITE)
GF4 = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))
def seat_near(i, r): return (i % 4) ^ GF4[i // 4][r] == {1: 0, 2: 1, 3: 0}[r]      # 映している卓の4人か（shinseki3d.py の seat_r と同じ組み方）
def heads_at(t, a, b):
    k = koma.chikai(FR, t, a, b, FPS)
    if k is None: return {}
    return {n: v for n, v in json.load(open(FR[k][:-4] + ".json")).items() if n[0] != "_"}      # _ で始まる物（切れた人・スマホの場所）は、人の頭ではない
def over(im, t, k, a, b):
    u = t - a; d = b - a; q = ease((u - .15) / .3)
    if k == "kazoku": title(im, "お正月は、家族麻雀", u + 1, OR, 104, 350)
    if k in ("new", "room", "asobi", "game", "cook", "talk"): title(im, "日本のお正月の過ごし方", u + 1, WHITE, 76, 354, INK)
    h = heads_at(t, a, b); IN = lambda j: SAYS_AT[k, j] - ST[k][0]
    if k == "kazoku": bubble(im, h.get("12"), "ツモ！", u - .80, 74, -190)
    if k == "asobi": bubble(im, h.get("13"), "えいっ！", u - .16, 60, -190, till=.50); bubble(im, h.get("8"), "まわれ！", u - .90, 60, -150, till=.74); bubble(im, h.get("10"), "あがった！", u - 1.90, 60, -190)
    if k == "new": bubble(im, h.get("14"), "よく来たね！", u - .25, 66, -170)
    if k == "game": bubble(im, h.get("12"), "負けないぞ！", u - .15, 64, -170)
    if k == "cook": bubble(im, h.get("7"), "おせち、できたよ", u - .15, 60, -170)
    if k == "talk": bubble(im, h.get("14"), "お茶、おいしいねえ", u - .15, 62, -170)
    if k == "toshi":      # 子どもの目線で、いちばんの楽しみ
        z = ease((u - IN(1)) / .15)      # 大きい字は1つずつ（同じ場所で入れかわる）。ひとことは、後ろの列の人の頭の上＝だれの顔にもかからない
        if z < 1: title(im, "一番の醍醐味！", u, OR, 100)
        if z > 0: r = 1 + .05 * abs(math.sin((u - IN(1)) * 7)); plate(im, W / 2, 368, 740 * r, 150 * r, TC[0], int(255 * z), 30); ctext(im, W / 2, 365, "お年玉タイム！", int(94 * r), (255, 236, 150, int(255 * z)))
        bubble(im, h.get("8"), "待ってました！", u - .30, 62, -185, till=IN(1) - .1); bubble(im, h.get("13"), "これが楽しみ！", u - IN(1) - .20, 62, -185)
    if k == "unfair":
        for x, s_, c, j in ((340, "高校生", TC[2], 0), (740, "中学生", TC[3], 2)): z = ease((u - IN(j)) / .22); (plate(im, x, 520, 300, 130, c, int(245 * z)), ctext(im, x, 517, s_, 76, (255, 255, 255, int(255 * z)))) if z > 0 else None
        bubble(im, h.get("10"), "こんなに！", u - IN(1), 64, -170, till=IN(2) - IN(1)); bubble(im, h.get("12"), "不公平だ！", u - IN(3), 70, -170, OR, WHITE)
    if k == "gift" and u > IN(1): title(im, "1位に お年玉＋豪華賞品", u - IN(1), OR, 88)
    if k in ("t0", "t1", "t2", "t3"): n = int(k[1]); bubble(im, h.get(("1", "6", "9", "12")[n]), ("父の本気を見せる", "手加減は、なし！", "若さで勝つ！", "お年玉、取り返すぞ")[n], u - .25, 62, -190)      # チーム名は下の字幕だけ（同じ字を2回出さない）。上は一言
    if k == "pro": title(im, "祖父母は、元麻雀プロ！", u - 1.0, OR, 84); bubble(im, h.get("14"), "腕が鳴るのう", u - 1.55, 62, -170)
    if k == "tables":
        for n, (x, y) in heads_at(t, a, b).items(): tag(im, x * W, y * H, "父母高中"[int(n) // 4], TC[int(n) // 4], 30)
        title(im, "1試合目　4チーム × 4卓", u, GR, 72, 360)
    if k == "pain":
        title(im, "16人分 × 4試合", u - IN(1), OR, 88); bubble(im, h.get("14"), "えーと、7と8で…", u - .45, 60, -180)
    if k in ("m2", "m3", "m4"):
        n = int(k[1]); title(im, f"{n}試合目", u + 1, GR, 96, 372)
        w_, tx, a_ = {"m2": ("15", "ロン！", .95), "m3": ("10", "ツモ！", .75), "m4": ("14", "ロン！ 満貫！", 1.0)}[k]; bubble(im, h.get(w_), tx, u - a_, 66, -235)
        wx, wy = h.get(w_, (0, 0)); bw = tw(tx, 66) / 2 + 62; bx = max(SAFE[0] + bw - 30, min(SAFE[2] - bw + 30, wx * W)); by = wy * H - 235
        for i_, (x, y) in h.items():      # 卓の4人が、どのチームの人か（人は毎回かわる）。ふきだしに重なる印は、出ている間だけ消す
            if seat_near(int(i_), n - 1) and not (u > a_ and abs(x * W - bx) < bw and int(i_) > 3 and abs(y * H - 128 - by) < 91): tag(im, x * W, y * H + (175 if int(i_) < 4 else -128), "父母高中"[int(i_) // 4], TC[int(i_) // 4], 30)
    if k == "jikan": m = int(min(3, u / (d - .5) * 4)); title(im, ("10分経過", "20分経過", "30分経過", "40分経過")[m], u + 1, OR, 100); bubble(im, h.get("13"), "まだかな…", u - .55, 58, -165)
    if k == "shiranai": bubble(im, h.get("12"), "まじゃすこ知らないの？", u - IN(1) + .05, 56, -185); bubble(im, h.get("8"), "みんな使ってるよ！", u - IN(2) - .30, 58, -318, OR, WHITE)      # 2つめは上の段（重ねない）
def subtitle(im, t):
    s = next(((c, k) for a, du, c, n, j, k in SAYS if a <= t < a + du + .10), None)
    if not s or s[1].startswith("ap_") or s[1] in ("kazoku", "toshi") or s[1] == "shiranai" and "おじいちゃん" not in s[0]: return      # 上の字・ふきだしと同じ言葉は、下に出さない
    tx = s[0].rstrip("、。"); z = 78
    while tw(tx, z) > (BTN[0] - W / 2) * 2 - 60: z -= 2
    y = 980 if s[1] == "tables" else 510 if s[1] == "room" else 1410; z = min(z, 62) if s[1] == "tables" else z; plate(im, W / 2, y, tw(tx, z) + 90, z + 72, OR if s[1] in ("pain", "jikan") else TC[int(s[1][1])] if s[1] in ("t0", "t1", "t2", "t3") else TC[3] if s[1] == "pro" else GR, 238); ctext(im, W / 2, y - 2, tx, z, WHITE)
def audio(path):
    SR = SK.SR; v = np.zeros(int(END * SR))
    for a, du, c, n, j, k in SAYS: x = SK.decode(os.path.join(VDIR, "voice", f"s{n:02d}_{j}.wav"), SR); i = int(a * SR); v[i:i + len(x)] += x[:len(v) - i]
    TLINE = (ST["line"][1] - ST["line"][0]) * .42      # 着替わる時刻（shinseki3d.py の sw と同じ）
    v *= .9 / (np.abs(v).max() + 1e-9)
    cues = [FO.cue(ST[k][0] + d, n, g) for k, d, n, g in [("ap_end", .05, "拍手", -3), ("ap_end", END_T["まじゃすこ"] + CLICK, "クリック", 0), ("kazoku", .25, "牌", 0), ("kazoku", .78, "倒牌", 0), ("asobi", .10, "牌", -2), ("asobi", .72, "牌", -2), ("asobi", 1.34, "牌", -2), ("asobi", 1.96, "牌", -2)] + [("new", .5, "ふすま", -2), ("room", .55, "置く", -3), ("room", .95, "置く", -3), ("room", 1.4, "置く", -3), ("game", .15, "タップ", 0), ("game", .45, "タップ", -2), ("cook", .15, "置く", -4), ("cook", .5, "置く", -4), ("toshi", .5, "紙", 0), ("unfair", .4, "めくる", 0), ("unfair", 1.2, "めくる", 0), ("gift", 1.5, "拍手", -4)] + [("line", TLINE, "布", 0), ("line", TLINE + .2, "布", -2)] + [(f"t{i}", .15, "布", -1) for i in range(4)] + [("pro", .98, "置く", 1), ("pro", 1.02, "めくる", 2), ("pro", 1.3, "拍手", -5), ("tables", .3, "置く", 0), ("tables", .8, "牌", -2), ("m2", .02, "めくる", -1), ("m3", .02, "めくる", -1), ("m4", .02, "めくる", -1), ("m2", .95, "牌", 2), ("m3", .80, "牌", 2), ("m4", 1.0, "牌", 4), ("pain", .3, "鉛筆", 0), ("pain", 1.6, "鉛筆", 0), ("jikan", .2, "鉛筆", 0), ("jikan", 1.2, "鉛筆", 0), ("shiranai", .3, "置く", -2), ("raku", .1, "拍手", -3), ("ap_rank", .12, "タップ", 2), ("ap_rank", .75, "めくる", 0)] + [("ap_pick", x[0], "タップ", 0 if x[1][:4] == "pick" else -4) for x in seq()[1:-1]]] + sum((FO.opt(ST[k][0] + d, n) for k, d, n in (("new", .1, "雪の足音"), ("room", .3, "ざわめき"), ("game", .05, "ゲーム機"), ("cook", .05, "包丁"), ("cook", .1, "鍋"))), [])
    bed = None
    try: bed = (SK.decode(SK.fetch(os.environ.get("JS_BGM", "mixkit-silver-lining-1191")), SR), 0.0, 0.0)
    except Exception as e: print("曲なし", e)
    y = SK.mix(END, v, bed, cues, [], bed_db=-16)[:len(v)]; y[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); SK.write_wav(path, y / (np.abs(y).max() + 1e-9) * .9, SR)
def comp(t):
    k, a, b = next((s for s in SHOTS if s[1] <= t < s[2]), SHOTS[-1])
    if k == "ap_end": im = frame3d(t - a + FIN[0], k, *FIN).convert("RGBA"); endcard(im, t - a, "麻雀のスコア記録は", 45, T=END_T); return im.convert("RGB")
    if k == "ochi":
        t3 = t - a + OCHI[0]; im = frame3d(t3, k, *OCHI).convert("RGBA"); h = heads_at(t3, *OCHI); bubble(im, h.get("12"), "やったー！", t - a - .35, 70, -190, OR, WHITE, till=.95); bubble(im, h.get("8"), "うそでしょ…", t - a - 1.40, 60, -190); subtitle(im, t); return im.convert("RGB")
    if k == "raku":
        t3 = t - a + RAKU[0]; im = frame3d(t3, k, *RAKU).convert("RGBA"); h = heads_at(t3, *RAKU); bubble(im, h.get("12"), "それでね、じいじ！", t - a - .20, 60, -190, till=1.25); bubble(im, h.get("8"), "見て見て！", t - a - 1.50, 62, -190, till=1.10); bubble(im, h.get("14"), "幸せじゃのう！", t - a - 2.80, 70, -200, OR, WHITE); subtitle(im, t); return im.convert("RGB")
    if k.startswith("ap_"): return app(t, k, a, b).convert("RGB")
    im = frame3d(t, k, a, b); im = (tatami(im) if k == "line" else im).convert("RGBA"); over(im, t, k, a, b); subtitle(im, t); return im.convert("RGB")
def tatami(im, y0=1345, sg=5.0):
    """**畳の目のチラつきを消す**: 目の細いしま（約12px おき）が、カメラの横への動きで1コマに半分ずつずれると、明るい・暗いが1コマおきに入れかわって見える（2026-12-24 本番の23.7〜24.5秒。video_check.py の「震え」が見つけた）。
    y0 より下（床だけの所）で、目を横にならす。ふち（濃い線）はそのまま残す"""
    A = np.asarray(im.convert("RGB")).astype(np.float32); F = A[y0:]; L = F.mean(2); r = int(sg * 2.6); w = np.exp(-.5 * (np.arange(-r, r + 1) / sg) ** 2); w /= w.sum()
    g = lambda X: sum(w[i] * np.pad(X, ((0, 0), (r, r)), "edge")[:, i:i + X.shape[1]] for i in range(2 * r + 1)); m = (L > g(L) - 14).astype(np.float32); q = g(m) + 1e-6
    B = np.stack([g(F[..., c] * m) / q for c in range(3)], 2); k = np.clip((np.arange(len(F)) - 0) / 55., 0, 1)[:, None, None] * m[..., None]; A[y0:] = F * (1 - k) + B * k; return Image.fromarray(np.clip(A + .5, 0, 255).astype(np.uint8))
END_T = end_times(dict(VO)["ap_end"])      # 締めの「検索」「あえて」「ダウンロード」と言い始める時刻
if __name__ == "__main__":
    if os.environ.get("HN_AT"):
        for x in os.environ["HN_AT"].split(","): x, _, u = x.partition(":"); a, b = ST[x]; comp(a + (b - a) * float(u or .7)).save(os.path.join(os.path.dirname(OUTMP4), f"at_{x}_{u or 7}.png"))
        G.report(); sys.exit(0)
    if NEEDF:
        for f in range(int(END * RATE)):
            t = f / RATE; k, a, b = next((s for s in SHOTS if s[1] <= t < s[2]), SHOTS[-1]); q = dict(ap_end=FIN, ochi=OCHI, raku=RAKU).get(k)
            if q: frame3d(t - a + q[0], k, *q)
            elif not k.startswith("ap_"): frame3d(t, k, a, b)
        app_bg(); NEED.save(NEEDF); sys.exit(0)
    wav = OUTMP4 + ".wav"; audio(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(RATE), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTMP4], stdin=subprocess.PIPE)
    for f in range(int(END * RATE)): ff.stdin.write(comp(f / RATE).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); G.report(); SK.voice_check(OUTMP4, [(a, d, c, os.path.join(VDIR, "voice", f"s{n:02d}_{j}.wav")) for a, d, c, n, j, k in SAYS]); tempo_check(ST, [(a, d, c, k, j) for a, d, c, n, j, k in SAYS]); dark_check(FR); cut_check(list(FR.values())); NEED.report(); print("ok", round(END, 1), "秒")

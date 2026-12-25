# -*- coding: utf-8 -*-
"""場面ごとの静止画を、完成した動画と同じ見た目（字幕・ふきだし・スマホの枠・共通の締め）にして、1枚に並べる（書き出す前の確認用。docs/video-3d.md「作る順番」の2〜4）。
  NOTO_JP_STATIC=… python3.13 tools/b3d/story_sheet.py <表.json> <静止画のフォルダ> <アプリの画面のフォルダ> <スコア表の絵> <出力.png>
表は daihon.py <動画> --story で作る: {"title", "to", "scenes": [{key, name, line, chunk, bub, ng, img, over}]}
  img: 3d:<名前>[+<右上に小さく重ねる名前>]・3d:<左>|<右>（2枚を並べてくらべる）／app:<画面の名前>／sheet（手書きのスコア表）／full:<画面いっぱいに出す絵>
  over: lab:横,縦,色,字（物のそばの短い名前）／note:字 など。bub の人は「c1@.23,.36」のように場所も書ける（顔が大きい寄りで、顔にかぶらないように）
字の形・位置は動画と同じ関数（jansoucut_clip.py・hachinin_clip.py）を使うので、安全な範囲（safe.py）からはみ出すと知らせる
"""
import ast, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_clip as MC
from make_clip import W, H
from safe import SAFE, BTN, Guard, PHONE_W, PHONE_CY
SPEC, D, APP, SHEET, OUT = sys.argv[1:6]; J = json.load(open(SPEC, encoding="utf-8")); GR, OR, INK, WHITE = (14, 91, 105), (231, 86, 32), (18, 52, 59), (255, 255, 255); SC, PC = {}, {}; G = Guard()
def borrow(fn, names):
    t = ast.parse(open(os.path.join(HERE, fn), encoding="utf-8").read()); t.body = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name in names]; assert len(t.body) == len(names), fn; exec(compile(t, fn, "exec"), globals())
borrow("jansoucut_clip.py", {"font", "tw", "ease", "ctext", "plate", "screen", "phone", "put_phone"}); _ct = ctext
def ctext(im, x, y, s, z, col, w=900, chk=True):
    if chk and (len(col) < 4 or col[3] > 8): q = tw(s, z, w) / 2; G(f"{K_}「{s}」", x - q, y - z * .5, x + q, y + z * .5)
    _ct(im, x, y, s, z, col, w)
ctext, plate = G.watch(ctext, plate, tw)
borrow("hachinin_clip.py", {"bubble", "title", "head", "endcard"})
LOGO = Image.open(os.path.join(HERE, "..", "..", "assets", "favicon.png")).convert("RGBA")
full = lambda p: Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
_f = next(s for s in J["scenes"] if s["img"].startswith("3d:")); BG = Image.blend(full(os.path.join(D, _f["img"][3:].split("+")[0] + ".png")).convert("RGB").filter(ImageFilter.GaussianBlur(34)), Image.new("RGB", (W, H), (10, 58, 68)), .62).convert("RGBA")
def heads(n): p = os.path.join(D, n + ".json"); return json.load(open(p)) if os.path.exists(p) else {}
def table5(im):
    """5試合の表: だれが見る番か（1試合ごとに交代・全員が4回打つ）"""
    x0, y0, w, h = 250, 296, 120, 62; plate(im, W / 2, y0 + h * 2.5 + 2, 820, h * 6 + 36, WHITE, 245, 24)
    for c, n in enumerate(("はると", "みさき", "けんた", "あおい", "りく")): ctext(im, x0 + w * (c + 1), y0 - 2, n, 34, INK)
    for r in range(5):
        ctext(im, x0 - 34, y0 + h * (r + 1), f"{r + 1}試合", 32, (81, 102, 106), 700)
        for c in range(5): see = c == (4 - r) % 5; plate(im, x0 + w * (c + 1), y0 + h * (r + 1), 110, 52, OR if see else (228, 243, 236), 255, 12); ctext(im, x0 + w * (c + 1), y0 + h * (r + 1) - 1, "見る" if see else "打つ", 35, WHITE if see else GR)
def over(im, o, P={}):
    d = ImageDraw.Draw(im)
    if o == "x":
        cx, cy = (P["x"][0] * W, P["x"][1] * H) if "x" in P else (540, 850)
        for a, b in (((cx - 170, cy - 170), (cx + 170, cy + 170)), ((cx + 170, cy - 170), (cx - 170, cy + 170))): d.line((a, b), fill=(210, 44, 44), width=54); [d.ellipse((p[0] - 27, p[1] - 27, p[0] + 27, p[1] + 27), fill=(210, 44, 44)) for p in (a, b)]
        title(im, "積む より先に…", 9, OR, 92)
    elif o == "5x5": table5(im)
    elif o.startswith("title:"): title(im, o[6:], 9, OR, 92)
    elif o.startswith("lab:"):      # lab:横,縦（画面の割合）,色,字　… 物のそばに置く短い名前
        x, y, c, t = o[4:].split(",", 3); x, y = float(x) * W, float(y) * H; plate(im, x, y, tw(t, 50) + 48, 80, {"g": GR, "o": OR, "k": INK}[c], 240, 18); ctext(im, x, y - 2, t, 50, WHITE)
    elif o.startswith("note:"): plate(im, W / 2, 1290, tw(o[5:], 44) + 60, 78, INK, 225, 16); ctext(im, W / 2, 1288, o[5:], 44, WHITE)
def frame(s):
    global K_
    K_ = s["key"]; kind, _, nm = s["img"].partition(":"); P = {}
    if kind == "app": im = BG.copy(); put_phone(im, nm, PHONE_W, W / 2, PHONE_CY); G(K_ + " スマホ", W / 2 - PHONE_W / 2, PHONE_CY - PHONE_W * 1.03, W / 2 + PHONE_W / 2, PHONE_CY + PHONE_W * 1.03); head(im, s["head"], s.get("small", ""), 9)
    elif kind == "sheet":
        im = full(SHEET); m = json.load(open(SHEET[:-4] + ".json")) if os.path.exists(SHEET[:-4] + ".json") else {}
        if "t0" in m: d = ImageDraw.Draw(im); a, b = m["t0"], m["t1"]; an = np.arctan2((b[1] - a[1]) * H, (b[0] - a[0]) * W); L = np.hypot((b[0] - a[0]) * W, (b[1] - a[1]) * H) / 2 + 60; cx, cy = (a[0] + b[0]) / 2 * W, (a[1] + b[1]) / 2 * H; d.line([(min(W - 24, max(24, cx + L * np.cos(t) * np.cos(an) - 78 * np.sin(t) * np.sin(an))), cy + L * np.cos(t) * np.sin(an) + 78 * np.sin(t) * np.cos(an)) for t in np.linspace(0, 2 * np.pi, 90)], fill=(208, 44, 44), width=13, joint="curve")
    elif kind == "full": im = full(os.path.join(APP, nm + ".png"))
    else:
        if "|" in nm:      # 3d:左|右 … 2枚を左右に並べてくらべる
            im = BG.copy()
            for q_, n_ in enumerate(nm.split("|")): im.paste(full(os.path.join(D, n_ + ".png")).resize((605, 1075), Image.LANCZOS).crop((38, 60, 567, 960)), (8 + q_ * 536, 380))
        a, _, b = nm.partition("+"); im = im if "|" in nm else full(os.path.join(D, a + ".png")); P = heads(a.split("|")[-1])
        if b: q = full(os.path.join(D, b + ".png")).crop((0, 330, W, 1590)).resize((432, 504), Image.LANCZOS); ImageDraw.Draw(im).rounded_rectangle((526, 268, 974, 788), 22, fill=WHITE); im.paste(q, (534, 276))
    for o in s.get("over", []): over(im, o, P)
    done = []
    for j, (who, tx) in enumerate(reversed(s["bub"])):      # あとの言葉から置く（先に言う方が上に来て、読む順になる）
        if "@" in who: who, at_ = who.split("@"); P[who] = [float(v) for v in at_.split(",")]      # 人@横,縦: 顔が大きい寄りで、顔にかぶらない場所を自分で決める
        p = P.get(who) or [.30 + .4 * (j % 2), .34 + .12 * j]
        if who not in P and kind == "3d": print("ふきだしの人が画面にいない:", K_, who)
        q, dy = tw(tx, 62) / 2 + 32, -170; x = max(SAFE[0] + q, min(SAFE[2] - q, p[0] * W))
        while any(abs(x - x2) < q + q2 + 16 and abs(max(SAFE[1] + 189, p[1] * H + dy) - y2) < 134 for x2, y2, q2 in done) and p[1] * H + dy > SAFE[1] + 189: dy -= 20      # 2つのふきだしは重ねない（上へずらす）
        while any(abs(x - x2) < q + q2 + 16 and abs(max(SAFE[1] + 189, p[1] * H + dy) - y2) < 134 for x2, y2, q2 in done): dy += 20
        done.append((x, max(SAFE[1] + 189, p[1] * H + dy), q)); bubble(im, p, tx, 9, 62, dy, till=99)
    if s["key"] == "ap_end": endcard(im, 9, T={"まじゃすこ": 1}, **({"top": J["end_top"]} if J.get("end_top") else {})); return im.convert("RGB")
    if kind != "app":
        tx = s["chunk"].rstrip("、。"); z = 78
        while tw(tx, z) > (BTN[0] - W / 2) * 2 - 60: z -= 2
        y = 330 if kind == "sheet" else 1410; plate(im, W / 2, y, tw(tx, z) + 90, z + 72, OR if s["ng"] or kind == "sheet" else GR, 238); ctext(im, W / 2, y - 2, tx, z, WHITE)
    return im.convert("RGB")
def wrap(s, f, W_):
    L = [""]
    for c in s:
        if f.getlength(L[-1] + c) > W_ and c not in "、。」！？": L.append("")
        L[-1] += c
    return L
C, w, GAP = 4, 372, 18; TO = wrap(J["to"], font(25, 700), C * (w + GAP) - GAP); h = w * 16 // 9; TOPH = 86 + 32 * len(TO); ROW = h + 46 + 92; N = len(J["scenes"]); o = Image.new("RGB", (C * (w + GAP) + GAP, TOPH + -(-N // C) * ROW + 6), (247, 244, 236)); d = ImageDraw.Draw(o)
d.text((GAP, 14), J["title"], font=font(46, 900), fill=GR); [d.text((GAP, 74 + 32 * i), l, font=font(25, 700), fill=(81, 102, 106)) for i, l in enumerate(TO)]
for k, s in enumerate(J["scenes"]):
    x, y = GAP + k % C * (w + GAP), TOPH + k // C * ROW; t = f"{k + 1} {s['name']}"; z = 27
    while font(z, 900).getlength(t) > w: z -= 1
    d.text((x, y + 4), t, font=font(z, 900), fill=OR if s["ng"] else INK); im = frame(s); o.paste(im.resize((w, h), Image.LANCZOS), (x, y + 42))
    if "--frames" in sys.argv: im.save(os.path.join(sys.argv[sys.argv.index("--frames") + 1], f"{k + 1:02d}_{s['key']}.png"))
    for q, l in enumerate(wrap("声: " + s["line"], font(21, 700), w)[:3]): d.text((x, y + 46 + h + q * 27), l, font=font(21, 700), fill=(60, 78, 82))
G.report(); o.save(OUT); print("ok", o.size)

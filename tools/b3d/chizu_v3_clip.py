# -*- coding: utf-8 -*-
"""出身地マップ v3 をつなぐ（2026-12-20 ユーザーの指定「墨田区のような感じで作り直して」）。
  地図（chizu3d.py を CZ_V3=1 で書き出したコマ）→ 地方に寄る（2.2秒）→ 白い雲を抜けて、その地方の選手の町へ（1人＝1カット 2.4秒）→ つぎの地方 … → 締め（地図に引く）
  町のコマは tools/b3d/towns_render.py が書き出す（<町>_c0_fNNNN.png）。コマがとびとびなら（試しの5コマ毎秒など）、手前のコマをくり返す
  字: はじめの題（chizu_clip.py と同じ）・地方の札・町のカットの下に「名前／都道府県 市区町村」の札・締めの「いちばん多いのは」
今の点数・成績は出さない。名前は題に「Mリーグ」と明記しているので出す（2026-12-17 ユーザーの判断）
実行: NOTO_JP_STATIC=<フォント> python tools/b3d/chizu_v3_clip.py <地図のコマ> <町のコマ> <出力.mp4>
"""
import collections, json, math, os, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_clip import W, H, font, text_c

MAP, TWN, OUTMP4 = sys.argv[1], sys.argv[2], sys.argv[3]
TL = json.load(open(os.path.join(MAP, "gk_timeline.json"), encoding="utf-8")); FPS = TL["fps"]; PLAN = TL["plan"]
_D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
CAR = {p["name"]: p for p in json.load(open(os.path.join(_D, "mleague_career.json"), encoding="utf-8"))["players"]}
HOME = {p["name"]: p["home"] for p in json.load(open(os.path.join(_D, "mleague_hometown.json"), encoding="utf-8"))["players"]}
CNT = collections.Counter(p["pref"] for p in CAR.values())
TOWNKEY = {"苫小牧市": "tomakomai", "潟上市": "katagami", "仙台市": "sendai", "常総市": "joso", "日立市": "hitachi", "取手市": "toride", "所沢市": "tokorozawa",
           "さいたま市": "saitama", "埼玉県": "kawagoe", "松戸市": "matsudo", "勝浦市": "katsuura", "足立区": "adachi", "墨田区": "sumida", "世田谷区": "setagaya",
           "葛飾区": "katsushika", "練馬区": "nerima", "杉並区": "suginami", "町田市": "machida", "武蔵野市": "musashino", "川崎市": "kawasaki", "鎌倉市": "kamakura",
           "横浜市": "yokohama", "茅ヶ崎市": "chigasaki", "新発田市": "shibata", "長岡市": "nagaoka", "高岡市": "takaoka", "松本市": "matsumoto", "茅野市": "chino",
           "長野市": "nagano", "小浜市": "obama", "小牧市": "komaki", "田原市": "tahara", "豊橋市": "toyohashi", "近江八幡市": "omihachiman", "豊中市": "toyonaka",
           "神戸市": "kobe", "三田市": "sanda", "佐世保市": "sasebo"}
def tkey(n): return TOWNKEY[HOME[n].split("・")[0]]
TOWN_SEC = 2.4; FLASH = .25
WHITE = (255, 255, 255); GR = (23, 112, 131); OR = (231, 86, 32); DARK = (12, 20, 22)
RCOL = {"北海道": (66, 140, 200), "東北": (60, 150, 90), "茨城": (226, 110, 80), "埼玉・千葉": (226, 110, 80), "東京": (231, 86, 32), "神奈川": (226, 110, 80),
        "新潟・富山": (200, 150, 30), "長野": (200, 150, 30), "福井・愛知・滋賀": (200, 150, 30), "大阪・兵庫": (140, 90, 190), "長崎": (210, 80, 130)}
def ease(k): k = max(0., min(1., k)); return 1 - (1 - k) ** 3

# ---------------- つなぎの表（出力の1コマごとに: どの絵・どの字） ----------------
SEQ = []      # (種類, 絵の手がかり, 字の手がかり)
def add_map(p):
    for f in range(int(round(p["t"][0] * FPS)), int(round(p["t"][1] * FPS))): SEQ.append(("map", f, dict(p=p, t=f / FPS)))
for p in PLAN:
    add_map(p)
    if p["kind"] != "stop": continue
    seen = set()
    for n in p["members"]:
        k = tkey(n)
        if k in seen: continue
        seen.add(k); who = [m for m in p["members"] if tkey(m) == k]
        for f in range(int(TOWN_SEC * FPS)): SEQ.append(("town", (k, f), dict(p=p, who=who, u=f / FPS)))
print("コマ", len(SEQ), "秒", round(len(SEQ) / FPS, 1))

def nearest(path_fn, f):
    for g in range(f, -1, -1):
        fp = path_fn(g)
        if os.path.exists(fp): return fp
    return None

# ---------------- 字 ----------------
def title(d, t):
    a = int(255 * min(1, t / .5)); k = ease(t / .6); dy = (1 - k) * 60
    d.rounded_rectangle((80, 330 - dy, W - 80, 700 - dy), radius=50, fill=(*GR, int(a * .93)), outline=(*WHITE, a), width=8)
    text_c(d, W / 2, 420 - dy, "Mリーグ 2026-27シーズン 現Mリーガー40人", font(40, 900), (255, 230, 150, a))
    text_c(d, W / 2, 530 - dy, "出身地マップ", font(124, 900), (*WHITE, a))
    text_c(d, W / 2, 635 - dy, "みんな、どこの出身？", font(44, 800), (*WHITE, a))
def stop_plate(d, p, u, slide=True):
    k = ease((u - .3) / .4) if slide else 1.0; col = RCOL.get(p["key"], GR); x = 40 - (1 - k) * 700; y = 70; nm = p["key"]; n = len(p["members"])
    f1 = font(96 if len(nm) <= 4 else 72 if len(nm) <= 6 else 58, 900); w = d.textlength(nm, font=f1) + 70
    d.rounded_rectangle((x, y, x + w, y + 150), radius=34, fill=(*col, 245), outline=(*WHITE, 255), width=7); text_c(d, x + w / 2, y + 74, nm, f1, (*WHITE, 255))
    cx = x + w + 20; d.rounded_rectangle((cx, y + 22, cx + 170, y + 128), radius=53, fill=(*WHITE, 245), outline=(*col, 255), width=6)
    text_c(d, cx + 70, y + 75, str(n), font(70, 900), (*col, 255)); text_c(d, cx + 132, y + 86, "人", font(36, 900), (*col, 255))
def town_plate(d, p, who, u):
    """町のカットの名札（下の方・顔にかからない）: 名前（大きく）と「都道府県 市区町村」"""
    col = RCOL.get(p["key"], GR); k = ease((u - .15) / .35); a = int(255 * min(1, max(0, u - .1) / .25))
    y0 = 1500 + (1 - k) * 60; rows = len(who); hh = 150 + 110 * (rows - 1)
    d.rounded_rectangle((70, y0, W - 70, y0 + hh), radius=40, fill=(*DARK, int(a * .78)), outline=(*col, a), width=7)
    for i, n in enumerate(who):
        y = y0 + 20 + i * 110; f1 = font(78 if len(n) <= 5 else 64, 900)
        text_c(d, W / 2, y + 42, n, f1, (*WHITE, a))
    home = HOME[who[0]]; pref = CAR[who[0]]["pref"]; place = pref if home == pref else f"{pref} {home}"
    f2 = font(40, 900); tw = d.textlength(place, font=f2) + 60
    d.rounded_rectangle((W / 2 - tw / 2, y0 - 34, W / 2 + tw / 2, y0 + 26), radius=30, fill=(*col, a)); text_c(d, W / 2, y0 - 4, place, f2, (*WHITE, a))
def ending(d, u):
    a = int(255 * min(1, max(0, u - .3) / .5)); k = ease((u - .3) / .5); y = 1120 + (1 - k) * 80
    if a <= 0: return
    top = CNT.most_common(3)
    d.rounded_rectangle((80, y, W - 80, y + 380), radius=50, fill=(*WHITE, int(a * .96)), outline=(*OR, a), width=9)
    text_c(d, W / 2, y + 70, "いちばん多いのは", font(46, 900), (*GR, a)); text_c(d, W / 2, y + 160, f"{top[0][0]} {top[0][1]}人", font(100, 900), (*OR, a))
    third = [q.rstrip("都道府県") for q, c in CNT.items() if c == top[2][1]]
    text_c(d, W / 2, y + 250, f"2位 {top[1][0]} {top[1][1]}人　3位 {'・'.join(third)} {top[2][1]}人", font(34 if len(third) < 4 else 30, 900), (*GR, a))
    text_c(d, W / 2, y + 325, "あなたの地元のMリーガーは？", font(44, 900), (31, 42, 40, a))

out = os.path.join(MAP, "v3"); os.makedirs(out, exist_ok=True)
ONLY = {int(x) for x in os.environ.get("GK_ONLY", "").split(",") if x}
EVENTS = []      # 音の合図（秒, 種類）
prev = None
for i, (kind, src, info) in enumerate(SEQ):
    if kind == "town" and src[1] == 0: EVENTS.append((i / FPS, "whoosh")); EVENTS.append((i / FPS + .3, "pop"))
    if ONLY and i not in ONLY: continue
    p = info["p"]
    if kind == "map": fp = nearest(lambda g: os.path.join(MAP, f"f{g:04d}.png"), src)
    else: fp = nearest(lambda g, k=src[0]: os.path.join(TWN, f"{k}_c0_f{g:04d}.png"), src[1])
    if not fp: im = Image.new("RGBA", (W, H), (20, 30, 40, 255))
    else: im = Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    text_c(d, W / 2, 1850, "majasco.jp", font(34, 800), (255, 255, 255, 170))
    if kind == "map":
        t = info["t"]; u = t - p["t"][0]
        if p["kind"] in ("space", "japan") and t < PLAN[1]["t"][1] - .2: title(d, t)
        elif p["kind"] == "stop": stop_plate(d, p, u)
        elif p["kind"] == "outro": ending(d, u)
        left = p["t"][1] - t
        if p["kind"] == "stop" and left < FLASH: ov.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - left / FLASH)))))      # 雲に入る（白くなる）
    else:
        u = info["u"]; stop_plate(d, p, 1.0, False); town_plate(d, p, info["who"], u)
        if u < FLASH: ov = Image.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - u / FLASH)))), ov)      # 雲をぬけて町へ
        if TOWN_SEC - u < FLASH * .6: ov.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - (TOWN_SEC - u) / (FLASH * .6))))))
    im.alpha_composite(ov); im.convert("RGB").save(os.path.join(out, f"c{i:04d}.png"))

def build_audio(path, dur):
    """BGM 案A＋町に入るたびに「ひゅっ」と「ぽん」"""
    import numpy as np, wave as _w, sfx, bgm_quirky as BQ
    SR = 44100; N = int(dur * SR) + SR
    ev = EVENTS + [(PLAN[1]["t"][0], "whoosh")]
    fx = sfx.render(sorted(ev), dur + 1, sfx.SR); fx = np.interp(np.arange(N) * sfx.SR / SR, np.arange(len(fx)), fx)[:N] if sfx.SR != SR else np.pad(fx, (0, max(0, N - len(fx))))[:N]
    bgm = BQ.master(BQ.song_a(dur + 1), .8)[:N]; bgm = np.pad(bgm, (0, N - len(bgm)))
    mix = .55 * fx + .45 * bgm; mix = mix / (np.abs(mix).max() + 1e-9) * .9
    with _w.open(path, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32000).astype(np.int16).tobytes())
if not ONLY:
    wav = os.path.join(out, "v3_audio.wav")
    try: build_audio(wav, len(SEQ) / FPS); aud = ["-i", wav]
    except Exception as e: print("音なし:", e); aud = []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(out, "c%04d.png"), *aud, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    *(["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-shortest"] if aud else []), OUTMP4], check=True)
print("ok", len(SEQ))

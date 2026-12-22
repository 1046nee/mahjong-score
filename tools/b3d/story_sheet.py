# -*- coding: utf-8 -*-
"""場面ごとの静止画を、字幕とふきだしをのせて1枚に並べる（書き出す前にユーザーへ送る確認用。docs/video-3d.md「作る順番」の2〜4）。
  python3.13 tools/b3d/story_sheet.py <表.json> <静止画のフォルダ> <アプリの画面のフォルダ> <字のファイル.ttf> <出力.png>
表＝{"title": 題, "scenes": [[場面の名前, 見出し, セリフ, [[人, ふきだし], …]], …]}。場面の名前が app: で始まれば、アプリの画面をスマホの枠なしで置く。text: なら絵なし（これから作る）
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SPEC, D, APP, TTF, OUT = sys.argv[1:6]; J = json.load(open(SPEC, encoding="utf-8")); C, w, GAP = 5, 330, 16; h = w * 16 // 9
F = lambda z: ImageFont.truetype(TTF, z); GR, OR, INK = (14, 91, 105), (231, 86, 32), (18, 52, 59)
def wrap(s, f, W):
    if f.getlength(s) <= W: return [s]
    c_ = [k + 1 for k, c in enumerate(s[:-1]) if c in "、。？" and f.getlength(s[:k + 1]) <= W and f.getlength(s[k + 1:]) <= W]      # 2行にする時は、読点で分ける
    if c_: k = min(c_, key=lambda k: abs(k - len(s) / 2)); return [s[:k], s[k:]]
    L = [""]
    for c in s:
        if f.getlength(L[-1] + c) > W and c not in "、。」！？": L.append("")
        L[-1] += c
    return L
def cell(key, line, says):
    if key.startswith("app:"):
        a = Image.open(os.path.join(APP, key[4:] + ".png")).convert("RGB"); im = Image.new("RGB", (w, h), (10, 58, 68)); k = 214 / a.width; a = a.resize((214, int(a.height * k)), Image.LANCZOS).crop((0, 0, 214, 430)); im.paste((31, 42, 40), (51, 77, 279, 523)); im.paste(a, (58, 85)); P = {}
    else: im = Image.open(os.path.join(D, key + ".png")).convert("RGB").resize((w, h), Image.LANCZOS); P = json.load(open(os.path.join(D, key + ".json")))
    d = ImageDraw.Draw(im); f = F(18)
    for who, tx in says:
        p = P.get(who)
        if not p: raise SystemExit(f"{key}: {who} が画面の中にいない")
        x, y = p[0] * w, p[1] * h; q = f.getlength(tx) / 2 + 12; cx = max(q + 6, min(w - q - 6, x)); cy = max(60, y - 38); d.polygon([(cx - 7, cy + 14), (cx + 7, cy + 14), (cx + (x - cx) * .5, cy + 30)], fill="white"); d.rounded_rectangle((cx - q, cy - 17, cx + q, cy + 17), 10, fill="white"); d.text((cx, cy), tx, font=f, fill=INK, anchor="mm")
    f = F(19); L = wrap(line, f, w - 56); H = len(L) * 26 + 14; y = h - 104 - H // 2; q = max(f.getlength(s) for s in L) / 2 + 14; d.rounded_rectangle((w / 2 - q, y, w / 2 + q, y + H), 8, fill=OR if "困" in key or key in J.get("orange", []) else GR)
    for k, s in enumerate(L): d.text((w / 2, y + 7 + k * 26 + 13), s, font=f, fill="white", anchor="mm")
    return im
S_ = J["scenes"]; R = -(-len(S_) // C); W = C * (w + GAP) + GAP; o = Image.new("RGB", (W, 92 + R * (h + 52) + 8), (247, 244, 236)); d = ImageDraw.Draw(o); d.text((GAP, 20), J["title"], font=F(42), fill=GR)
for k, (key, name, line, says) in enumerate(S_):
    x, y = GAP + k % C * (w + GAP), 92 + k // C * (h + 52); t = f"{k + 1} {name}"; assert F(25).getlength(t) <= w, t; d.text((x, y), t, font=F(25), fill=INK); o.paste(cell(key, line, says), (x, y + 38))
o.save(OUT); print("ok", o.size)

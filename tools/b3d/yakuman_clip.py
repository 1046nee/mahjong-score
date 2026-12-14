# -*- coding: utf-8 -*-
"""「役満の作り方」: scene.py --scene yakuman --anim のコマ（f0000.png〜）に、今までの3D動画と同じ部品
（make_clip.py の字・字幕の帯・読みがな・オレンジの札）で、役の札・「今アガると」の札と赤い×・点差・最後の役名・点数と順位をのせて mp4 にする。
入り・締めの決まった場面は無し（ショート動画のテンポ。2026-12-14 ユーザーの指定）。音は効果音（札のポン）とBGMだけ（声はまだ）。
実行: NOTO_JP_STATIC=<Noto Sans JP の ttf のフォルダ> python tools/b3d/yakuman_clip.py <コマのフォルダ> <出力.mp4>
  YK_ONLY=10,40 で、そのコマだけ ov/c0010.png … に作る（音と動画は作らない）
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageColor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_clip as MC
from make_clip import W, H, font, text_c, ruby_c, fit, GREEN, ORANGE, INK, WHITE
from yakuman_eps import EPISODES

SRC, OUTMP4 = sys.argv[1], sys.argv[2]
TL = json.load(open(os.path.join(SRC, "timeline.json"), encoding="utf-8"))
FPS = TL["fps"]; EP = TL["ep"]
SC = EPISODES[EP]["scenes"]      # 字幕・札は台本（yakuman_eps.py）から。時刻は書き出したときの timeline と同じ
GAP = EPISODES[EP].get("gap", 0)
RED, GOLD = (201, 47, 66), (212, 160, 23)
DARK = (12, 20, 22)
last = None
for s in SC:
    if s.get("card"): last = s["card"]
    elif s.get("xcard"): s["_x"] = last
FIN = next((s["final"] for s in SC if s.get("final")), None)
NOTE = next((s["score"][1] for s in SC if s.get("score")), "")

def scene_at(t):
    for s in SC:
        if s["t"][0] <= t < s["t"][1]: return s
    return SC[-1]

def pill(d, cx, cy, tx, size, bg, fg=WHITE, a=255, outline=None):
    ft = font(size, 900); w = d.textlength(tx, font=ft) + size * 1.4; h = round(size * 1.6)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=h // 2, fill=(*bg, a), outline=outline, width=5 if outline else 0)
    text_c(d, cx, cy - 2, tx, ft, (*ImageColor.getrgb(fg), a) if isinstance(fg, str) else (*fg, a))
    return w

def top_bar(d, s, lt):
    """上の帯: 何の回か＋点数の状況（あなたはラス・トップとの差）"""
    d.rounded_rectangle((40, 60, W - 40, 250), radius=48, fill=(*DARK, 205))
    pill(d, W / 2, 112, f"役満の作り方 #{EP}", 40, ORANGE_RGB)
    big = bool(s.get("gap"))
    y = 196
    tx1, tx2 = "あなた 1,000点（ラス）", "トップ 67,000点"
    f_ = font(40 if not big else 44, 900)
    w1 = d.textlength(tx1, font=f_); w2 = d.textlength(tx2, font=f_); gapw = 60
    x = W / 2 - (w1 + w2 + gapw) / 2
    d.text((x, y - f_.size * .62), tx1, font=f_, fill=(255, 140, 150, 255))
    d.text((x + w1 + gapw, y - f_.size * .62), tx2, font=f_, fill=(255, 214, 110, 255))
    if big:      # 点差を大きく
        k = min(1, lt / .35); sc_ = MC._ease_pop(k)
        tx = f"トップまで {GAP:,}点"; ft = font(int(76 * sc_), 900); w = d.textlength(tx, font=ft) + 90
        d.rounded_rectangle((W / 2 - w / 2, 290, W / 2 + w / 2, 290 + 120 * sc_), radius=int(60 * sc_), fill=(*RED, 255), outline=(255, 255, 255, 255), width=6)
        text_c(d, W / 2, 290 + 58 * sc_, tx, ft, (255, 255, 255, 255))

ORANGE_RGB = (231, 86, 32)
GREEN_RGB = (23, 112, 131)

def yaku_card(d, st, lt):
    """役がついたときの札（yaku_board と同じ組み方: 暗い板＋白い丸い札に緑の字＋オレンジの翻）"""
    k = min(1, lt / .3); sc_ = MC._ease_pop(k); a = int(255 * k)
    name, yomi, han = st
    y0 = 300; PW = 860; PH = 300      # 上の行＝「役」と翻の札・まん中＝役の名前・下＝読み（札どうしを重ねない）
    x0 = (W - PW) / 2
    d.rounded_rectangle((x0, y0, x0 + PW, y0 + PH), radius=44, fill=(*DARK, int(210 * k)))
    d.text((x0 + 36, y0 + 18), "役", font=font(44, 900), fill=(255, 255, 255, a))
    hw = d.textlength(han, font=font(38, 900)) + 56
    d.rounded_rectangle((x0 + PW - hw - 28, y0 + 18, x0 + PW - 28, y0 + 18 + 64), radius=32, fill=(*ORANGE_RGB, a), outline=(255, 255, 255, a), width=4)
    text_c(d, x0 + PW - 28 - hw / 2, y0 + 18 + 30, han, font(38, 900), (255, 255, 255, a))
    ft = fit(d, name, int(92 * sc_), PW - 120)
    bw = d.textlength(name, font=ft) + 80; cx = W / 2
    d.rounded_rectangle((cx - bw / 2, y0 + 100, cx + bw / 2, y0 + 100 + 122), radius=61, fill=(255, 255, 255, a))
    text_c(d, cx, y0 + 100 + 58, name, ft, (*GREEN_RGB, a))
    text_c(d, cx, y0 + 258, yomi, font(30, 800), (220, 235, 232, a))

def agari_card(d, c, lt, no):
    """「今アガると」の札。次の場面では赤い×と「アガらない」"""
    y0 = 1210; PW = 760; PH = 190; x0 = (W - PW) / 2
    k = 1 if no else min(1, lt / .3); sc_ = 1 if no else MC._ease_pop(k); a = int(255 * k)
    bg = (236, 236, 232, int(240 * k)) if no else (255, 248, 230, int(245 * k))
    d.rounded_rectangle((x0, y0, x0 + PW, y0 + PH), radius=40, fill=bg, outline=(*GOLD, a), width=7)
    text_c(d, W / 2, y0 + 48, c[0], font(38, 900), (138, 106, 0, a))
    ft = fit(d, c[1], int(70 * sc_), PW - 60)
    text_c(d, W / 2, y0 + 124, c[1], ft, (120, 120, 120, a) if no else (*ImageColor.getrgb(INK), a))
    if no:      # 赤い×＋「アガらない」
        kx = min(1, lt / .25)
        for sg in (1, -1):
            xa, ya = W / 2 - PW * .55, y0 + PH / 2 - sg * PH * .7
            xb, yb = W / 2 + PW * .55, y0 + PH / 2 + sg * PH * .7
            d.line((xa, ya, xa + (xb - xa) * kx, ya + (yb - ya) * kx), fill=(*RED, 255), width=22)
        if lt > .2: pill(d, W / 2 + PW / 2 - 110, y0 + PH + 20, "アガらない", 40, RED, outline=(255, 255, 255, 255))

def final_card(d, lt, small=False):
    """最後の役名（ダブル役満）"""
    name, yomi, han = FIN
    if small:
        y0 = 300; d.rounded_rectangle((60, y0, W - 60, y0 + 250), radius=48, fill=(*DARK, 215))
        pill(d, W / 2, y0 + 56, han, 40, RED, outline=(255, 255, 255, 255))
        text_c(d, W / 2, y0 + 150, name, fit(d, name, 96, W - 200), (255, 226, 120, 255))
        text_c(d, W / 2, y0 + 216, yomi, font(28, 800), (220, 235, 232, 255))
        return
    k = min(1, lt / .45); s_ = 1.5 - .5 * (1 - (1 - k) ** 3); a = int(255 * k)
    y0 = 520; PH = 360
    d.rounded_rectangle((50, y0, W - 50, y0 + PH), radius=56, fill=(*DARK, int(225 * k)))
    pill(d, W / 2, y0 + 70, han, 52, RED, a=a, outline=(255, 255, 255, a))
    ft = fit(d, name, int(120 * s_), W - 160)
    text_c(d, W / 2, y0 + 200, name, ft, (255, 226, 120, a), (60, 30, 0, a), 6)
    text_c(d, W / 2, y0 + 300, yomi, font(34, 800), (220, 235, 232, a))

def score_card(d, s, lt):
    tot = int(s["score"][0].replace("計", "").replace(",", "").replace("点", ""))
    n = round(tot * min(1, lt / 1.6) / 100) * 100
    y0 = 1090; d.rounded_rectangle((90, y0, W - 90, y0 + 300), radius=48, fill=(*DARK, 220))
    text_c(d, W / 2, y0 + 90, f"+{n:,}点", font(108, 900), (255, 255, 255, 255))
    if lt >= 1.6:
        pill(d, W / 2 - 170, y0 + 228, "ラス", 46, RED)
        text_c(d, W / 2, y0 + 226, "→", font(60, 900), (255, 255, 255, 255))
        if lt >= 1.9:
            k = min(1, (lt - 1.9) / .3); sz = int(60 * MC._ease_pop(k))
            pill(d, W / 2 + 190, y0 + 226, "1着", max(10, sz), GOLD, outline=(255, 255, 255, 255))

def wait_pill(d, s, lt):
    a = int(255 * min(1, lt / .3))
    pill(d, W / 2, 640, f"待ち 一萬〜九萬（{len(s['wait'])}面）", 50, GREEN_RGB, a=a, outline=(255, 255, 255, a))

POPS = []
def overlay(t, ov):
    d = ImageDraw.Draw(ov); s = scene_at(t); lt = t - s["t"][0]
    if s.get("final") or s.get("score"):
        final_card(d, lt, small=bool(s.get("score")))
        if s.get("score"): score_card(d, s, lt)
        if NOTE: text_c(d, W / 2, 1440, NOTE, font(34, 800), (255, 255, 255, 235), (0, 0, 0, 200), 5)
    else:
        top_bar(d, s, lt)
        if s.get("stamp"): yaku_card(d, s["stamp"], lt)
        c = s.get("card") or s.get("_x")
        if c: agari_card(d, c, lt, not s.get("card"))
        if s.get("wait"): wait_pill(d, s, lt)
    if s.get("say"): MC.subtitle(d, s["say"], lt)
    text_c(d, W / 2, 1830, "majasco.jp", font(36, 800), (255, 255, 255, 170))

out = os.path.join(SRC, "ov"); os.makedirs(out, exist_ok=True)
ONLY = {int(x) for x in os.environ.get("YK_ONLY", "").split(",") if x}
nf = int(round(TL["end"] * FPS)); n = 0
for f in range(nf):
    fp = os.path.join(SRC, f"f{f:04d}.png")
    if not os.path.exists(fp) or (ONLY and f not in ONLY): continue
    im = Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); overlay(f / FPS, ov); im.alpha_composite(ov)
    im.convert("RGB").save(os.path.join(out, f"c{f:04d}.png")); n += 1

def build_audio(path):
    """札が出るたびに「ポン」・役満で「チャイム」＋ほかの3D動画と同じBGM（music.py）"""
    import numpy as np, sfx, music
    ev = []
    for s in SC:
        a = s["t"][0]
        if s.get("stamp") or s.get("card"): ev.append((a + .05, "pop"))
        if s.get("xcard"): ev.append((a + .1, "tick"))
        if s.get("gap"): ev.append((a + .05, "pop"))
        if s.get("final"): ev.append((a + .6, "chime"))
        if s.get("score"): ev += [(a + .1 + j * .12, "tick") for j in range(12)] + [(a + 1.9, "chime")]
    dur = TL["end"]; fx = sfx.render(ev, dur, sfx.SR)[:int(dur * sfx.SR)] * .8
    mix, sr = music.score(fx, sfx.SR, bgm_from=0.0, outro_at=dur - 1.0)
    music.save(path, mix[:int(dur * sr)])

if not ONLY and "--noenc" not in sys.argv:
    wav = os.path.join(SRC, "yk_audio.wav")
    try: build_audio(wav); aud = ["-i", wav]
    except Exception as e: print("音なし:", e); aud = []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(out, "c%04d.png"), *aud, "-vf", "fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    *(["-c:a", "aac", "-b:a", "160k", "-shortest"] if aud else []), OUTMP4], check=True)
print("ok", n)

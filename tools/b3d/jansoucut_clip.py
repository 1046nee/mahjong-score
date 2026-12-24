# -*- coding: utf-8 -*-
"""「雀荘ってどんな所？」（jansoucut3d.py のコマ）に、字幕・音・最後のまじゃすこの紹介をのせて mp4 にする。
  NOTO_JP_STATIC=<字のフォルダ> SOUND_CACHE=<音の置き場> python tools/b3d/jansoucut_clip.py <コマのフォルダ,…> <声のフォルダ> <アプリの画面のフォルダ> <sim.npz> <出力.mp4> [毎秒のコマ数]
コマが全部そろっていなくても作れる（同じ場面のいちばん近いコマを使い、ゆっくり寄る動きを足す）＝流れの確認用。
アプリの画面は本物（スタブで動かして撮った物・架空の人）。in0〜in4＝点数の入力・done＝入力の後・team／chart／stats
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_clip as MC, soundkit as SK, foley as FO
from make_clip import W, H
from ending import end_times, gap, CLICK
from tempo import Warp, scene, tempo_check, LEAD
from safe import SAFE, BTN, Guard, PHONE_W, PHONE_CY, dark_check, cut_check
from sheet_hook import Hook
DIRS, VDIR, APP, SIM, OUTMP4 = sys.argv[1].split(","), *sys.argv[2:6]; RATE = int(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6].isdigit() else 30
TL = json.load(open(os.path.join(DIRS[0], "timeline.json"))); FPS = TL["fps"]; VO = json.load(open(os.path.join(VDIR, "voice.json"), encoding="utf-8")); VK = {k: (n, L) for n, (k, L) in enumerate(VO)}
SHOTS_ = [(s["key"], *s["t"]) for s in TL["shots"]]; FIN = SHOTS_.pop()[1:]; DISP = SHOTS_.pop()[1:]      # コマを描いた時の時間（元の秒）
# 声のあとに、動きを見せる秒（ない場面は tempo.TAIL だけ）。前の長さより長くはしない（tempo.py・2026-12-24 ユーザーの指定「テンポよく」）
EXTRA = dict(kowai=.45, greet=.35, free2=.60, fill=.50, oshieru=.24, pay=.40, lasthan=.26, moshi=.45, time=.35, talk=.24, home=.50, auto=.45, dora=.60, nayami=.60, staff=.60, clock=.20)
APAUSE = dict(ap_calc=.22, ap_link=.50, ap_sugu=.40, ap_disp=.35, ap_input=.55, ap_sync=.26, ap_auto=.26, ap_edit=.60, ap_end=.72)
dur_ = lambda k, x=0.0: scene([c[1] for c in VK[k][1]], x, [gap(k, c[0]) for c in VK[k][1][:-1]])
WP = Warp([(a, b, min(b - a, dur_(k, EXTRA.get(k, 0)))) for k, a, b in SHOTS_]); SHOTS = [(k, WP.new(a), WP.new(b - 1e-6)) for k, a, b in SHOTS_]; T3 = t_ = WP.end; SHOTS[-1] = (*SHOTS[-1][:2], T3); OLD0 = {k: a for k, a, b in SHOTS_}
at_old = lambda k, d: WP.new(OLD0[k] + d)      # 場面 k の頭から、元の d 秒 → 今の秒（3Dの動きに合わせる音・印に使う）
for k in APAUSE: d = dur_(k, APAUSE[k]); SHOTS.append((k, t_, t_ + d)); t_ += d
END = t_; ST = {k: (a, b) for k, a, b in SHOTS}
SAYS = []
for k, a, b in SHOTS:
    u = a + LEAD
    for j, (c, d) in enumerate(VK[k][1]): SAYS.append((u, d, c, VK[k][0], j, k)); u += d + gap(k, c)
GR, OR, INK, WHITE = (14, 91, 105), (231, 86, 32), (18, 52, 59), (255, 255, 255)
def font(z, w=900): return MC.font(int(z), w)
def tw(s, z, w=900): return font(z, w).getlength(s)
def ease(k): k = max(0., min(1., k)); return 1 - (1 - k) ** 3
def ctext(im, x, y, s, z, col, w=900):
    d = ImageDraw.Draw(im); l, t, r, b = font(z, w).getbbox(s); p = (x - (l + r) / 2, y - (t + b) / 2)
    if len(col) > 3 and col[3] < 255 and im.mode == "RGBA": ov = Image.new("RGBA", im.size, (*col[:3], 0)); ImageDraw.Draw(ov).text(p, s, font=font(z, w), fill=col); im.alpha_composite(ov); return      # 半透明の字は、別の紙に書いて重ねる（じかに書くと、板が消えても字だけ濃く残る）
    d.text(p, s, font=font(z, w), fill=col)
def plate(im, x, y, w, h, col, a=255, r=16):
    ov = Image.new("RGBA", (int(w) + 2, int(h) + 2), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((0, 0, w, h), r, fill=(*col, a)); im.alpha_composite(ov, (max(0, int(x - w / 2)), max(0, int(y - h / 2))))
# ---- 3Dのコマ ----
import koma; FR = koma.load(DIRS, FPS); NEED = koma.Need(); NEEDF = sys.argv[sys.argv.index("--need") + 1] if "--need" in sys.argv else ""      # --need <times.json>＝描く秒の一覧だけを書き出す（絵は作らない）
_C = {}
def frame3d(t, key, a, b):      # コマを描いた時の秒で（shinseki_clip・hachinin_clip も借りる）
    t = NEED.ask(t, a, b); c = [k for k in FR if a * FPS - .01 <= k < b * FPS]
    if not c or NEEDF: return Image.new("RGB", (W, H), (20, 24, 28))
    k = koma.chikai(FR, t, a, b, FPS); NEED.got(t, k, FPS); im = _C.get(k)
    if im is None:
        im = Image.open(FR[k]).convert("RGB").resize((int(W * 1.12), int(H * 1.12)), Image.LANCZOS); jp = FR[k][:-4] + ".json"; A = json.load(open(jp)) if os.path.exists(jp) else {}
        if A.get("_ph"): from kasane import phones; im = im.convert("RGBA"); phones(im, A); im = im.convert("RGB")      # 手に持つスマホの画面と枠を、くっきり重ねる
        _C[k] = im
        for q in [q for q in _C if abs(q - k) > 40]: del _C[q]
    still = len(c) < 4; z = 1.02 + .10 * ease((t - a) / (b - a)) if still else 1.0; w, h = im.width / 1.12 * (1.12 / z if still else 1.12), im.height / 1.12 * (1.12 / z if still else 1.12); x, y = (im.width - w) / 2, (im.height - h) / 2
    return im.resize((W, H), Image.BILINEAR, box=(max(0, x), max(0, y), min(im.width, x + w), min(im.height, y + h)))
def frame_t(t, key, a, b): return frame3d(WP.old(t), key, WP.old(a), WP.old(b - 1e-6))      # 詰めたあとの秒で
# ---- まじゃすこの紹介 ----
SC = {}
def screen(n):
    if n not in SC: SC[n] = Image.open(os.path.join(APP, n + ".png")).convert("RGB")
    return SC[n]
def phone(name, w, scroll=0.0, bc=None):
    """スマホに画面を入れる（name＝画面の名前か、絵そのもの）。形は docs/image-tools.md「スマホの枠」の決まり: 高さ＝幅×2.06・枠3.5%・角15%/11.5%・上の帯10%の真ん中に黒い楕円（幅30%・高さ7%）。帯の色は画面の上端の色（下へ送った絵は bc で決める）。**何台ならべても、大きさだけを変えて、この形のまま、まるごと映す**"""
    s = (name if hasattr(name, "crop") else screen(name)).convert("RGB"); h = round(w * 2.06); b = round(w * .035); bar = round(w * .10); sw, sh = w - 2 * b, h - 2 * b; k = sw / s.width; im = s.resize((sw, int(s.height * k)), Image.LANCZOS); y = int(max(0, im.height - (sh - bar)) * scroll); body = Image.new("RGB", (sw, sh), bc or s.getpixel((s.width // 2, 2))); body.paste(im.crop((0, y, sw, min(im.height, y + sh - bar))), (0, bar)); g_ = sh - bar - im.height
    if g_ > 0: body.paste(im.crop((0, im.height - 1, sw, im.height)).resize((sw, g_)), (0, sh - g_))      # 絵が短い時は、いちばん下の色をのばす
    M = phone.__dict__.setdefault("mask", {})      # 角は4倍で描いて縮める（ぎざぎざにしない）。幅ごとに1回だけ作る
    if w not in M: r_ = lambda a, c, r: (lambda o: (ImageDraw.Draw(o).rounded_rectangle((0, 0, a * 4 - 1, c * 4 - 1), r * 4, fill=255), o.resize((a, c), Image.LANCZOS))[1])(Image.new("L", (a * 4, c * 4), 0)); nw, nh = round(w * .30), round(w * .07); M[w] = (r_(w, h, w * .15), r_(sw, sh, w * .115), r_(nw, nh, nh / 2))
    o, m, n = M[w]; fr = Image.new("RGBA", (w, h), (31, 42, 40, 255)); fr.paste(body, (b, b), m); fr.paste((31, 42, 40, 255), (round((w - n.width) / 2), b + round(w * .015)), n); fr.putalpha(o); return fr
PC = {}
def put_phone(im, name, w, cx, cy, al=1.0):
    k = (name, w)
    if k not in PC: PC[k] = phone(name, w)
    p = PC[k]; im.alpha_composite(p, (int(cx - p.width / 2), int(cy - p.height / 2))) if cy - p.height / 2 >= 0 and cx - p.width / 2 >= 0 and cx + p.width / 2 <= W else im.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)), p)
BG = None
def app_bg():
    global BG
    if BG is None:      # 最後の店の絵をぼかして暗くした上に
        k, a, b = SHOTS[[s[0] for s in SHOTS].index("sheet")]; g = frame_t(b - .05, k, a, b).filter(ImageFilter.GaussianBlur(34)); BG = Image.blend(g, Image.new("RGB", (W, H), (10, 58, 68)), .62).convert("RGBA")
    return BG.copy()
def head(im, big, small, u, col=WHITE):
    from safe import HEAD_BIG, HEAD_SMALL, HEAD_ONE
    a = ease(u / .3)
    if a <= 0: return
    z = 72; y_ = 36
    while tw(big, z) > SAFE[2] - SAFE[0]: z -= 2
    while small and tw(small, y_, 700) > SAFE[2] - SAFE[0]: y_ -= 1
    ctext(im, W / 2, HEAD_BIG if small else HEAD_ONE, big, z, (*col, int(255 * a)))
    if small: ctext(im, W / 2, HEAD_SMALL, small, y_, (205, 233, 234, int(255 * a)), 700)
# ---- 4人のスマホ（リアルタイムの同期を見せる）: 大きい1台（入力する人）＋小さい3台。どれも「スマホの枠」の形のまま、まるごと映す（2026-12-23 ユーザーの指定。上半分だけの四角い札にしない） ----
MT = json.load(open(os.path.join(APP, "meta.json"))); KP_ = 780 / 340; VH_ = 1585; WHO = ("ゆう", "さと", "けん", "みさ"); BIG = (355, 1006, 466); SML = [(698, 619 + 351 * q, 158) for q in range(3)]; OFF = Image.new("RGB", (780, VH_), (24, 34, 37)); X_ = int(62 * KP_); SUII = 1536      # SUII＝長い画面（rk0）の中の「スコア推移」の高さ
def smooth(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def top(n, y=0): return screen(n).crop((0, int(y * KP_), 780, int(y * KP_) + VH_))
def rank_screen(a, b, z):
    """総合順位の画面（本物）。z＝0〜1 で、名前と点数の所だけが、a の並びから b の並びへ動く（メダルの列はそのまま）。動き始めた時に、点数が先に変わる"""
    if z <= 0 or z >= 1: return top(b if z >= 1 else a)
    A, B = MT[a]["rows"], MT[b]["rows"]; im = top(a); d = ImageDraw.Draw(im); px = lambda v: int(round(v * KP_)); d.rectangle((X_, px(A[0][1]) + 3, 780, px(A[-1][1] + A[-1][2]) - 3), fill=WHITE); L_ = []
    for i, (n, y, h) in enumerate(A): j, yb = next((j, q[1]) for j, q in enumerate(B) if q[0] == n); L_.append((j < i, y + (B[j][1] - y) * smooth(z), h, screen(b).crop((X_, px(yb) + 3, 780, px(yb + h) - 3))))
    for up, y, h, row in sorted(L_, key=lambda q: q[0]):      # 上がる行を手前に
        im.paste(row, (X_, px(y) + 3))
        if up: d.rounded_rectangle((X_ - 8, px(y), 772, px(y + h)), 18, outline=OR, width=8)
    return im
def device(im, n_, view, pos, glow_=0.0, name=1.0, bc=None):
    """1人分のスマホ。pos＝(中心x, 中心y, 幅)。大きい時は名前を上に、小さい時は右に書く"""
    x, y, w = pos; w = int(round(w)); h = w * 2.06
    if glow_ > 0: g = (8 + 24 * (1 - glow_)) * (.5 + .5 * w / BIG[2]); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((x - w / 2 - g, y - h / 2 - g, x + w / 2 + g, y + h / 2 + g), w * .15 + g, outline=(255, 214, 120, int(255 * glow_)), width=max(5, round(w * .02))); im.alpha_composite(ov)
    p = phone(view, w, bc=bc); im.alpha_composite(p, (int(round(x - p.width / 2)), int(round(y - p.height / 2)))); big = (w - SML[0][2]) / (BIG[2] - SML[0][2]); al = int(255 * name)
    if al > 8 and big > .9: ctext(im, x, y - h / 2 - 38, WHO[n_] + "のスマホ", 46, (*WHITE, al))
    if al > 8 and big < .1: ctext(im, x + w / 2 + 80, y - 26, WHO[n_], 58, (*WHITE, al)); ctext(im, x + w / 2 + 80, y + 34, "のスマホ", 32, (205, 233, 234, al), 700)
def finger(im, x, y, k):
    if 0 < k < 1: r_ = 16 + 34 * k; ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((x - r_, y - r_, x + r_, y + r_), fill=(*OR, int(150 * (1 - k * .4))), outline=(*OR, 235), width=5); im.alpha_composite(ov)
def app(t, key, a, b):
    im = app_bg(); u = t - a; d = b - a; PW = PHONE_W; CY = PHONE_CY; at_ = lambda j: SAYS_AT[key, j] - a
    if key == "ap_calc": put_phone(im, "rank", PW, W / 2, CY + 1100 * (1 - ease(u / .5))); head(im, "そこで、まじゃすこ", "ダウンロードなしで、すぐ使える", u - .1)
    elif key == "ap_link":      # 1台から、URLが3台へ飛んで、届いた順に同じ画面が開く
        T0, T1 = .35, 1.05; arr = [T1 + .16 * i for i in range(3)]; q = ease(u / .35); x, y, w = BIG; device(im, 0, top("rk0"), (W / 2 + (x - W / 2) * q, PHONE_CY + (y - PHONE_CY) * q, PW + (w - PW) * q), 0, max(0, q * 5 - 4))      # 前の場面の1台が、左へよって、小さい3台が並ぶ
        for j, (x, y, w) in enumerate(SML): k_ = ease((u - .10 - .07 * j) / .30); v = ease((u - arr[j]) / .3); device(im, j + 1, Image.blend(OFF, top("rk0"), v), (x, y + 70 * (1 - k_), w), max(0, 1 - (u - arr[j]) / .6) if u >= arr[j] else 0, k_) if k_ > .02 else None
        for j, (x1, y1, _) in enumerate(SML):
            z = (u - T0 - .16 * j) / (T1 - T0)
            if 0 < z < 1: z = smooth(z); x = BIG[0] + (x1 - BIG[0]) * z; y = BIG[1] - 200 + (y1 - BIG[1] + 200) * z - 60 * 4 * z * (1 - z); plate(im, x, y, 170, 78, OR, 250, 39); ctext(im, x, y - 2, "URL", 48, WHITE)
        head(im, "URLを送るだけ" if u < T1 + .4 else "4人が つながった", "ログインいらず", u)
    elif key == "ap_sugu":      # 友達3人のスマホを横に並べる: いらない手順に線 → そのまま、順位・成績・推移の画面が開く（2026-12-24 ユーザーの要望「アプリをダウンロードする手間も省けて、すぐにスコアや成績を確認できる」）
        tb = at_(1) - .06; q = ease(u / .40); mix = lambda p, r: tuple(m + (n - m) * q for m, n in zip(p, r)); base = top("rk0")
        if q < .98: x, y, w = BIG; p = phone(base, w); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); lay.paste(p, (int(x - p.width / 2 - 620 * q), int(y - p.height / 2)), p); im.alpha_composite(lay)      # ゆうのスマホは、左へ出ていく
        for j in range(3):
            x, y, w = mix(SML[j], (250 + 272 * j, 872, 250)); v = ease((u - tb - .16 * j) / .22); w = int(round(w)); pop = 1 + .06 * max(0, 1 - abs(u - tb - .16 * j - .16) / .16); view = Image.blend(base, (base, screen("stats"), top("rk0", SUII))[j], v) if v > 0 else base; p = phone(view, int(w * pop)); im.alpha_composite(p, (int(x - p.width / 2), int(y - p.height / 2)))
            ctext(im, x, y - w * 1.03 - 34, WHO[j + 1], 46, (*WHITE, int(255 * ease((u - .25) / .2)))) if u > .27 else None
            k_ = ease((u - .30 - .08 * j) / .22) * (1 - ease((u - tb + .12) / .16)); yc = 1246
            if k_ > .02:      # いらない手順の札。1つずつ、オレンジの線で消える
                s_ = ("ストアで探す", "ダウンロード", "会員登録")[j]; c_ = max(0., min(1., (u - .72 - .36 * j) / .18)); al = int(255 * k_ * (1 - .45 * ease((c_ - .9) / .1))); plate(im, x, yc + 24 * (1 - k_), 250, 104, WHITE, al, 20); ctext(im, x, yc - 2 + 24 * (1 - k_), s_, 38, (*INK, al))
                if c_ > 0: ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).line((x - 112, yc + 26, x - 112 + 224 * c_, yc + 26 - 52 * c_), fill=(*OR, int(255 * k_)), width=13); im.alpha_composite(ov)
            if v > .02: plate(im, x, 1216 + 20 * (1 - v), 200, 88, GR, int(250 * v), 44); ctext(im, x, 1213 + 20 * (1 - v), ("順位", "成績", "推移")[j], 50, (*WHITE, int(255 * v)))
        head(im, *(("ダウンロード いらず", "URLを開くだけ。会員登録も、いらない") if u < tb else ("スコアも成績も すぐ見られる", "みんなのスマホで、いつでも確認")), u if u < tb else u - tb)
    elif key in ("ap_input", "ap_sync", "ap_auto", "ap_edit"):
        ed = key == "ap_edit"; seq_ = ("edit", "edit1", "edit2") if ed else ("in0", "in1", "in2", "in3", "in4"); A, B = ("rk1", "rk2") if ed else ("rk0", "rk1"); tp = at_(1) if ed else d if key == "ap_input" else 0.0; z = -1 if key == "ap_input" else (u - tp - .12) / .75 if key != "ap_auto" else 2; g = max(0, 1 - (u - tp) / .7) if key in ("ap_sync", "ap_edit") and u >= tp else 0; v = rank_screen(A, B, z)      # tp＝「入力完了」を押す時刻
        c = ease((u - .05) / .40) if ed else 0; mix = lambda p, q: tuple(m + (n - m) * c for m, n in zip(p, q)); pos = [mix(BIG, SML[2]), SML[0], SML[1], mix(SML[2], BIG)]; me_ = 3 if ed else 0      # 直す人が変わる時は、みさのスマホが大きくなって、ゆうのスマホと場所を入れかわる
        for n_ in sorted(range(4), key=lambda q: q == me_):      # 入力する人のスマホを、いちばん手前に
            w_ = v; bc = None
            if n_ == me_ and u < tp: w_ = top(seq_[min(len(seq_) - 1, int(max(0, u - (.55 if ed else .15)) / max(.1, tp - (.85 if ed else .55)) * len(seq_)))]) if not ed or u > .5 else v
            elif n_ == me_ and key == "ap_auto": w_ = top("rk1", (MT["rounds"][1] - 62) * smooth((u - .15) / .8)); bc = WHITE      # 下へ送ると、全部の試合の表が出る
            device(im, n_, w_, pos[n_], g, 1 if n_ in (1, 2) or not ed else max(0, c * 5 - 4), bc)
        if key == "ap_input" or ed: q = (BIG[2] - 2 * round(BIG[2] * .035)) / 340; ok = MT["ok"]; finger(im, BIG[0] + ((ok[0] + ok[2]) / 2 - 170) * q, BIG[1] - BIG[2] * 1.03 + BIG[2] * .135 + (ok[1] + ok[3]) / 2 * q, (u - tp + .30) / .32)
        if key == "ap_sync":      # 「リアルタイムで変わる」の声で、4台に順に ✓ がつく（同じ画面が止まって見えないように）
            for q_, (x, y, w) in enumerate(pos):
                k_ = (u - at_(2) + .10 - .13 * q_) / .22
                if k_ > 0: e_ = ease(k_) * (1 + .25 * max(0, 1 - abs(k_ - .9) / .5)); r_ = (64 if q_ == 0 else 40) * e_; x_, y_ = x + w / 2 - (74 if q_ == 0 else 8), y + w * 1.03 - (96 if q_ == 0 else 14); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); g_ = ImageDraw.Draw(ov); g_.ellipse((x_ - r_, y_ - r_, x_ + r_, y_ + r_), fill=(28, 135, 84, 255), outline=WHITE, width=max(3, int(r_ * .10))); g_.line([(x_ - r_ * .42, y_ + r_ * .02), (x_ - r_ * .10, y_ + r_ * .34), (x_ + r_ * .46, y_ - r_ * .32)], fill=WHITE, width=max(4, int(r_ * .20)), joint="curve"); im.alpha_composite(ov)
        big, small = {"ap_input": ("1人が 点数を入れると…", "卓に出ている点数を、そのまま"), "ap_sync": ("4台とも 同時に変わる", "スコアも順位も、リアルタイムで同期"), "ap_auto": ("計算も集計も 自動", "全部の試合のスコアが、表になる"), "ap_edit": ("誰が入れても 全員に同期", "みささんが、3試合目を直すと…" if u < tp else "4人の順位が、また同時に変わる")}[key]; head(im, big, small, u)
    return im
G = Guard(); _ct0 = ctext
def _gct(im, x, y, s, z, col, w=900):
    if len(col) < 4 or col[3] > 8: q = tw(s, z, w) / 2; G(s, x - q, y - z * .5, x + q, y + z * .5)
    _ct0(im, x, y, s, z, col, w)
ctext, plate = G.watch(_gct, plate, tw)      # ここから先の字は、安全な範囲（safe.py）の中か・行の間が詰まっていないか確かめる
import ast
_t = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hachinin_clip.py"), encoding="utf-8").read()); _t.body = [x for x in _t.body if isinstance(x, ast.FunctionDef) and x.name in ("endcard", "sheet_", "bubble")]; assert len(_t.body) == 3; exec(compile(_t, "hachinin_clip.py", "exec"))      # 締め（笑顔の絵の上に題字）・困りごとの場面・ふきだし
HK = Hook(os.environ["SHEET_HOOK"]); SAYS_AT = {(k, j): a for a, d, c, n, j, k in SAYS}
SHEET = Image.open(os.path.join(APP, "sheet.png")).convert("RGBA").resize((560, 700), Image.LANCZOS)
LOGO = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "favicon.png")).convert("RGBA")
TWO = {"最初は、知っている人同士がいい人には": (.21, "最初は", "知っている人同士がいい人には"), "みんな、麻雀が好きで集まった人": (.24, "みんな", "麻雀が好きで集まった人")}      # 1つの声が長くて字が小さくなる所は、字だけ2つに分けて出す（声のどこで替えるか・前・後）
def subtitle(im, t):
    s = next(((c, k) for a, du, c, n, j, k in SAYS if a <= t < a + du + .10), None)
    if not s or s[1].startswith("ap_"): return      # 始まりは上の題字と同じ言葉なので、下には出さない。紹介の間は、上の見出しが字幕の役目
    tx = s[0].rstrip("、。"); z = 78
    if tx in TWO: a, du = next((a, du) for a, du, c, n, j, k in SAYS if c == s[0]); tx = TWO[tx][1 if t < a + du * TWO[tx][0] else 2]
    while tw(tx, z) > (BTN[0] - W / 2) * 2 - 60: z -= 2
    y = 368 if s[1] == "messy" else 1410; col = OR if (s[1] in ("kowai", "sheet", "nayami", "staff", "clock")) else GR; plate(im, W / 2, y, tw(tx, z) + 90, z + 72, col, 235); ctext(im, W / 2, y - 2, tx, z, WHITE)      # 困りごと＝オレンジ・ほか＝緑
def chips(im, y, items, u, step, col):
    """料金の図: 1つずつ増えていく札"""
    w_ = 268; x0 = W / 2 - (len(items) - 1) * (w_ + 16) / 2
    for i, (a, b) in enumerate(items):
        k = ease((u - i * step) / .25)
        if k > 0: x = x0 + i * (w_ + 16); plate(im, x, y + 20 * (1 - k), w_, 170, WHITE, int(245 * k)); ctext(im, x, y - 32 + 20 * (1 - k), a, 50, (*INK, int(255 * k))); ctext(im, x, y + 36 + 20 * (1 - k), b, 44, (*col, int(255 * k)))
def spot_old(t, who, a, b):
    c = [k for k in FR if a * FPS - .01 <= k < b * FPS]
    if not c or NEEDF: return None
    k = koma.chikai(FR, t, a, b, FPS); j = FR[k][:-4] + ".json"; p = json.load(open(j)).get(who) if os.path.exists(j) else None
    if p and len(c) < 4: z = 1.02 + .10 * ease((t - a) / (b - a)); p = [.5 + (p[0] - .5) * z, .5 + (p[1] - .5) * z]
    return p
def spot(t, who, a, b): return spot_old(WP.old(t), who, WP.old(a), WP.old(b - 1e-6))
def note(im, tx, u=1):
    """字幕につける、小さい説明（黒い板）。字幕のすぐ上に置く"""
    q = ease(u / .25)
    if q > 0: plate(im, W / 2, 1272, tw(tx, 40, 700) + 50, 74, (16, 22, 26), int(205 * q), 12); ctext(im, W / 2, 1270, tx, 40, (255, 255, 255, int(255 * q)), 700)
def manga(im, u, d):
    """想像の中の怖い店: 牌をたたきつけた瞬間（場面の40%。jansoucut3d.py の kowai と同じ）に、漫画の集中線と「ドン！」"""
    h = d * .40; v = u - h
    if v < 0: return
    k = max(.30, 1 - v / .55); rg = np.random.default_rng(int(u * 12)); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov); cx, cy = W * .49, H * .50      # 線は 1/12 秒ごとに描き変える（手描きの感じ）
    for q in range(84):
        a = math.tau * (q + rg.uniform(-.35, .35)) / 84; w_ = rg.uniform(.004, .016) * (1 if v > .12 else 1.7); r0 = rg.uniform(.92, 1.25); p = [(cx + 1500 * math.cos(a + e), cy + 1500 * math.sin(a + e)) for e in (-w_, w_)]; dr.polygon([*p, (cx + W * .47 * r0 * math.cos(a), cy + H * .30 * r0 * math.sin(a))], fill=(255, 246, 226, int(150 * k)))
    im.alpha_composite(ov); z = 1 + 1.1 * max(0, 1 - v / .10) ** 2; f_ = os.environ.get("CZ_FUDE"); f = ImageFont.truetype(f_, int(176 * z)) if f_ and os.path.exists(f_) else font(170 * z); t_ = Image.new("RGBA", (1000, 620), (0, 0, 0, 0)); ImageDraw.Draw(t_).text((500, 310), "ドン！", font=f, fill=(255, 250, 238, 255), stroke_width=14, stroke_fill=(178, 24, 24, 255), anchor="mm"); t_ = t_.rotate(4, resample=Image.BICUBIC); im.alpha_composite(t_.crop((250, 0, 1000, 620)), (int(8 + 6 * math.sin(v * 90) * (v < .3)), int(H * .60) - 310))      # 左の下寄り（顔にかけない）
def over(im, t, k, a, b):
    u = t - a; d = b - a; uo = WP.old(t) - OLD0[k]      # uo＝元の秒（3Dの動きに合わせる所だけに使う）
    if k == "kowai": manga(im, u, d); note(im, "※ 行ったことがない人の、頭の中です", u - .2)
    if k == "suki": bubble(im, spot(t, "c9", a, b), "ようこそ！", u - .35, 62, -150, till=d * .48 - .35); bubble(im, spot(t, "c10", a, b), "一緒に打とう！", u - d * .5, 62, -150)
    if k == "oshieru": bubble(im, spot(t, "c4", a, b), "これ、何点…？", u - .15, 56, -170, till=d * .34); bubble(im, spot(t, "c18", a, b), "3,900点ですよ", u - d * .40, 60, -150, till=d * .30); bubble(im, spot(t, "c4", a, b), "なるほど！", u - d * .74, 60, -170)
    if k == "set": bubble(im, spot(t, "c10", a, b), "いつもの4人で！", u - d * .45, 58, -170)
    if k == "nayami":      # だんだん時間がたつ
        n_ = min(2, int(u / d * 3)); q = ease((u - d * n_ / 3) / .2); plate(im, W / 2, 356, 470, 120, OR, int(245 * q)); ctext(im, W / 2, 353, ("5分経過", "15分経過", "30分経過")[n_], 72, (255, 255, 255, int(255 * q)))
        for n_, s_, a0, a1 in (("c11", "ウマって、何？", .05, .32), ("c8", "えっと、-32.8…？", .34, .63), ("c9", "もう1回、最初から", .65, 9)): bubble(im, spot(t, n_, a, b), s_, u - a0 * d, 56, -170, till=(a1 - a0) * d)
    if k == "staff": bubble(im, spot(t, "c8", a, b), "計算、お願いできます？", u - .25, 54, -170, till=d * .36 - .25); bubble(im, spot(t, "c17", a, b), "すみません、セットは…", u - d * .42, 54, -170)
    if k == "greet": bubble(im, spot(t, "c18", a, b), "いらっしゃいませ！", u - .4, 66, -150)
    if k == "choose":
        for i, (x, s_, c, at) in enumerate(((W * .305, "フリー", GR, SAYS_AT["choose", 1] - a + .40), (W * .695, "セット", OR, SAYS_AT["choose", 1] - a + .90))): q = ease((u - at) / .25); (plate(im, x, 640, 380, 150, c, int(245 * q)), ctext(im, x, 636, s_, 84, (255, 255, 255, int(255 * q)))) if q > 0 else None
    if k in ("free", "free2", "fill", "oshieru", "pay", "lasthan", "moshi"): plate(im, 240, 342, 230, 96, GR, 245); ctext(im, 240, 340, "フリー", 54, WHITE)
    if k in ("set", "time", "talk"): plate(im, 240, 342, 230, 96, OR, 245); ctext(im, 240, 340, "セット", 54, WHITE)
    if k == "pay": bubble(im, spot(t, "c18", a, b), "ありがとうございます", u - 1.25, 54, -150); chips(im, 496, [("1試合", "500円"), ("2試合", "1,000円"), ("3試合", "1,500円")], u - .35, .45, GR); note(im, "例: 1試合500円の店（300〜600円が目安）", u - .4)
    if k == "fill":
        if u < d * .42: bubble(im, (.30, .40), "あと1人、足りない…", u - .1, 58, -60, till=d * .30)
        else: bubble(im, spot(t, "c17", a, b), "店員の、私が入ります！", u - d * .50, 60, -60)
        note(im, "店員が卓に入ることを「本走」と言う", u - .5)
    if k == "time":      # 1卓1時間1,600円の例で、3時間分を4人で割る
        at_ = lambda j: SAYS_AT["time", j] - a; q = [u - at_(1), u - at_(2), u - at_(3)]
        for (x, s1, s2, c), v in zip(((W / 2 - 284, "1時間", "1,600円", INK), (W / 2, "3時間", "4,800円", INK), (W / 2 + 284, "1人分", "1,200円", OR)), q):
            z = ease(v / .25)
            if z > 0: plate(im, x, 504 + 20 * (1 - z), 268, 176, WHITE, int(247 * z)); ctext(im, x, 464 + 20 * (1 - z), s1, 46, (*INK, int(255 * z))); ctext(im, x, 538 + 20 * (1 - z), s2, 60, (*c, int(255 * z)))
        note(im, "例: 1卓1時間1,600円を、4人で割る", q[0])
    if k == "lasthan": bubble(im, spot(t, "c4", a, b), "ラス半で！", u - .55); note(im, "ラス半＝次の試合でやめる、の合図", u - .95)
    if k == "moshi": bubble(im, spot(t, "c4", a, b), "もしラスで", u - .40); note(im, "もしラス＝次でやめるかもしれない", u - .50)
    if k == "record":      # どこかの店の物ではない、見本の札
        q = ease((u - .5) / .3)
        if q > 0:
            plate(im, W / 2, 560, 640, 330, WHITE, int(245 * q)); al = int(255 * q); ctext(im, W / 2, 450, "お店のアプリ（見本）", 40, (*GR, al), 700)
            for i, (n_, v_) in enumerate((("平均着順", "2.38"), ("トップ率", "28%"), ("打った数", "64"))): ctext(im, W / 2 + (i - 1) * 205, 545, n_, 34, (91, 107, 104, al), 700); ctext(im, W / 2 + (i - 1) * 205, 630, v_, 70, (*INK, al))
    if k == "talk":
        for i, (n_, s_, at, dy) in enumerate((("c10", "それロン！", .08, -170), ("c9", "うそでしょ", .62, -170), ("c11", "もう1回！", 1.16, -170))): bubble(im, spot(t, n_, a, b), s_, u - at, 62, dy, till=.50 if i < 2 else 9)
    if k == "dora" and uo > 1.25:      # めくれたドラを、丸と札で示す（真上の引いた絵なので、牌は小さい）
        p = spot(t, "dora", a, b); z = ease((uo - 1.25) / .25)
        if p: x, y = p[0] * W, p[1] * H; r = 62 + 50 * (1 - z); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((x - r, y - r, x + r, y + r), outline=(*OR, int(255 * z)), width=11); im.alpha_composite(ov); plate(im, x + 175, y, 170, 92, OR, int(245 * z)); ctext(im, x + 175, y - 2, "ドラ", 60, (255, 255, 255, int(255 * z)))
    if k == "dora": q = ease((uo - 1.3) / .25); (plate(im, W / 2, 360, 520, 130, GR, int(240 * q)), ctext(im, W / 2, 357, "ドラまで自動", 72, (255, 255, 255, int(255 * q)))) if q > 0 else None
    if k == "auto": plate(im, W / 2, 360, 620, 130, GR, int(240 * ease((u - .3) / .3))); ctext(im, W / 2, 357, "積まなくていい", 72, (255, 255, 255, int(255 * ease((u - .3) / .3))))
    if k == "clock":
        m = int(30 + u * 14); plate(im, W / 2, 1226, 640, 136, OR, 245); ctext(im, W / 2, 1223, f"＋{m}分　＋{int(m / 60 * 1600):,}円", 68, WHITE)
def audio(path):
    SR = SK.SR; N = int(END * SR); v = np.zeros(N)
    for a, du, c, n, j, k in SAYS: x = SK.decode(os.path.join(VDIR, "voice", f"s{n:02d}_{j}.wav"), SR); i = int(a * SR); v[i:i + len(x)] += x[:N - i]
    v *= .9 / (np.abs(v).max() + 1e-9); P = np.load(SIM)["M_pos"].astype(float); acc = np.linalg.norm(np.diff(P, 2, axis=0), axis=2) * 30; acc[:, np.abs(P[1:-1, :, 2]).max(0) > 2] = 0; hacc = np.linalg.norm(np.diff(np.load(os.path.join(os.path.dirname(SIM), "home.npz"))["pos"].astype(float), 2, axis=0), axis=2) * 30 * 2.2      # hacc＝家の手積み（home_sim.py。店の卓の計算より、ぶつかる勢いが弱いので、少し強める）
    BANK = [FO.sound("牌")[0] for _ in range(4)]; hits = np.zeros(N); rng = np.random.default_rng(5)
    def rattle(key, gain, cap, f0=None, acc=acc):      # 牌がぶつかった瞬間の音（計算から）
        s = next(s for s in TL["shots"] if s["key"] == key); f1 = (s["old"] - TL["drop"]) * 30 if f0 is None else f0; a, b = s["t"]
        for f in range(max(0, int(f1)), min(len(acc) - 1, int(f1 + (b - a) * 30))):
            for i in np.argsort(-acc[f])[:cap]:
                if acc[f][i] < .28: break
                q = int(WP.new(a + (f - f1 + rng.random()) / 30) * SR); x = BANK[int(rng.integers(4))] * min(1, acc[f][i] / 1.6) * gain
                if 0 <= q < N: hits[q:q + len(x)] += x[:N - q]
    rattle("home", .26, 5, 0, hacc); cues = [FO.cue(ST[k][0] + d, n, g) for k, d, n, g in (("ap_end", .05, "拍手", -3), ("ap_end", END_T["まじゃすこ"] + CLICK, "クリック", 0), ("pay", .35, "めくる", -1), ("pay", .8, "めくる", -1), ("pay", 1.25, "めくる", -1), ("time", SAYS_AT["time", 1] - ST["time"][0], "めくる", -1), ("time", SAYS_AT["time", 2] - ST["time"][0], "めくる", -1), ("time", SAYS_AT["time", 3] - ST["time"][0], "めくる", 1), ("fill", at_old("fill", 1.5) - ST["fill"][0], "置く", -2), ("sheet", .3, "鉛筆", 0), ("kowai", .40 * (ST["kowai"][1] - ST["kowai"][0]), "牌", 9), ("suki", .30, "拍手", -6), ("nayami", .3, "タップ", -4), ("nayami", .8, "タップ", -4), ("nayami", 1.3, "紙", -2), ("staff", .2, "紙", -2), *(("ap_disp", .30 + .22 * q_, "めくる", -2) for q_ in range(4)), ("auto", at_old("auto", .95) - ST["auto"][0], "倒牌", 5), ("dora", at_old("dora", .8) - ST["dora"][0], "牌", 0), ("dora", at_old("dora", 1.25) - ST["dora"][0], "牌", 4), ("ap_link", 1.05, "置く", -2), ("ap_link", 1.21, "置く", -2), ("ap_link", 1.37, "置く", -2), *(("ap_sugu", .72 + .36 * q_, "鉛筆", -2) for q_ in range(3)), *(("ap_sugu", SAYS_AT["ap_sugu", 1] - ST["ap_sugu"][0] - .06 + .16 * q_, "めくる", 0) for q_ in range(3)), ("ap_input", .4, "タップ", 0), ("ap_input", .7, "タップ", 0), ("ap_input", 1.0, "タップ", 0), ("ap_sync", .0, "タップ", 3), ("ap_sync", .15, "めくる", 3), *(("ap_sync", SAYS_AT["ap_sync", 2] - ST["ap_sync"][0] - .02 + .13 * q_, "タップ", -5) for q_ in range(4)), ("ap_edit", .5, "タップ", 0), ("ap_edit", SAYS_AT["ap_edit", 1] - ST["ap_edit"][0], "タップ", 3), ("ap_edit", SAYS_AT["ap_edit", 1] - ST["ap_edit"][0] + .15, "めくる", 3))]
    cues += sum((FO.opt(ST[k][0] + d, n) for k, d, n in (("choose", .1, "ざわめき"), ("auto", .1, "全自動卓"), ("clock", .05, "時計"))), [])
    q = np.arange(int(.7 * SR)) / SR; cues.append((ST["kowai"][0] + .40 * (ST["kowai"][1] - ST["kowai"][0]), np.sin(math.tau * (54 * q + 1.5 * (1 - np.exp(-26 * q)))) * np.exp(-6.5 * q), -9, "onset"))      # 「ドン」（自分で作った低い音）
    try: cues.append((ST["auto"][0] + .05, SK.decode(SK.fetch("mixkit-2579"), SR), -8, "onset"))
    except Exception as e: print("ボタンの音なし", e)
    bed = None
    try: bed = (SK.decode(SK.fetch(os.environ.get("JS_BGM", "mixkit-silver-lining-1191")), SR), 0.0, 0.0)
    except Exception as e: print("曲なし", e)
    fx = hits / max(1, np.abs(hits).max() / .8); dk = np.ones(N); m = int(.06 * SR)      # 声が出ている間は、牌の音を下げる（家の手積みの音で、声が聞きとりにくかった）
    for a, du, *_ in SAYS: dk[int(a * SR):int((a + du) * SR)] = .45
    fx *= np.convolve(np.pad(dk, m // 2, mode="edge"), np.ones(m) / m, "valid")[:N]
    y = SK.mix(END, v, bed, cues, [], bed_db=-16)[:N]; y = y + fx[:len(y)]; y[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); SK.write_wav(path, y / (np.abs(y).max() + 1e-9) * .9, SR)
def disp(t, a):
    """卓の4か所に出ている点数を、1つずつ札で示す"""
    t3 = t - a + DISP[0]; im = frame3d(t3, "ap_disp", *DISP).convert("RGBA"); u = t - a; title_ = ease(u / .25); plate(im, W / 2, 360, 760, 130, GR, int(245 * title_)); ctext(im, W / 2, 357, "卓に出ている点数を", 74, (255, 255, 255, int(255 * title_)))
    for n_, (x, y, ey) in enumerate(((W / 2, 1330, 52), (790, 690, -72), (W / 2, 560, -72), (290, 690, -72))):      # 札の場所は動かさない。線の先だけが、寄っていく数字を追う（数字には重ねない。重ねると「1」が「9」に見えた）
        p = spot_old(t3, f"d{n_}", *DISP); q = ease((u - .25 - .22 * n_) / .20)
        if p and q > 0: x0, y0 = p[0] * W, p[1] * H + ey; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); d.line((x, y, x0, y0), fill=(*OR, int(255 * q)), width=7); d.ellipse((x0 - 11, y0 - 11, x0 + 11, y0 + 11), fill=(*OR, int(255 * q)), outline=(255, 255, 255, int(255 * q)), width=3); im.alpha_composite(ov); plate(im, x, y, 296, 84, WHITE, int(248 * q)); ctext(im, x, y - 2, ("ゆう 40,200", "さと 17,500", "けん 25,100", "みさ 17,200")[n_], 46, (*INK, int(255 * q)))
    return im
def comp(t):
    k, a, b = next((s for s in SHOTS if s[1] <= t < s[2]), SHOTS[-1]); im = frame3d(t - a + FIN[0], k, *FIN).convert("RGBA") if k == "ap_end" else disp(t, a) if k == "ap_disp" else app(t, k, a, b) if k.startswith("ap_") else frame_t(t, k, a, b).convert("RGBA")
    if k == "ap_end": endcard(im, t - a, "麻雀のスコア記録は", T=END_T); return im.convert("RGB")
    if k == "messy": im = sheet_(t, a, b, "messy"); subtitle(im, t); return im.convert("RGB")      # 手書きのスコアが読めない・合わない（全動画に共通の場面）
    if not k.startswith("ap_"): over(im, t, k, a, b)
    if k == "night": q = ease((t + .3) / .3); (plate(im, W / 2, 1010, 836, 160, WHITE, int(245 * q)), ctext(im, W / 2, 1007, "雀荘ってどんな所？", 84, (*INK, int(255 * q)))) if q > 0 else None
    subtitle(im, t); return im.convert("RGB")
END_T = end_times(dict(VO)["ap_end"], LEAD)      # 締めの「検索」「あえて」「ダウンロード」と言い始める時刻
SAYS_ = [(a, d, c, k, j) for a, d, c, n, j, k in SAYS]; ACT_ = ("kowai", "free2", "fill", "moshi", "time", "auto", "dora", "nayami", "staff", "ap_link", "ap_sugu", "ap_input", "ap_edit", "pay", "greet", "home")
if __name__ == "__main__":
    only = os.environ.get("JC_AT", "")
    if only:
        for x in only.split(","): k, _, q = x.partition(":"); a, b = ST[k]; comp(a + (b - a) * float(q or .6)).save(os.path.join(os.path.dirname(OUTMP4), f"at_{x.replace(':', '_')}.png"))
        G.report(); tempo_check(ST, SAYS_, ACT_); sys.exit(0)
    if NEEDF:
        for f in range(int(END * RATE)):
            t = f / RATE; k, a, b = next((s for s in SHOTS if s[1] <= t < s[2]), SHOTS[-1]); frame3d(t - a + FIN[0], k, *FIN) if k == "ap_end" else frame3d(t - a + DISP[0], k, *DISP) if k == "ap_disp" else None if k.startswith("ap_") else frame_t(t, k, a, b)
        app_bg(); NEED.save(NEEDF); sys.exit(0)
    wav = OUTMP4 + ".wav"; audio(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(RATE), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTMP4], stdin=subprocess.PIPE)
    for f in range(int(END * RATE)): ff.stdin.write(comp(f / RATE).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); G.report(); SK.voice_check(OUTMP4, [(a, d, c, os.path.join(VDIR, "voice", f"s{n:02d}_{j}.wav")) for a, d, c, n, j, k in SAYS]); tempo_check(ST, SAYS_, ACT_); dark_check(FR); cut_check(list(FR.values())); NEED.report(); print("ok", round(END, 1), "秒")

# -*- coding: utf-8 -*-
"""「雀荘ってどんな所？」（jansoucut3d.py のコマ）に、字幕・音・最後のまじゃすこの紹介をのせて mp4 にする。
  NOTO_JP_STATIC=<字のフォルダ> SOUND_CACHE=<音の置き場> python tools/b3d/jansoucut_clip.py <コマのフォルダ,…> <声のフォルダ> <アプリの画面のフォルダ> <sim.npz> <出力.mp4> [毎秒のコマ数]
コマが全部そろっていなくても作れる（同じ場面のいちばん近いコマを使い、ゆっくり寄る動きを足す）＝流れの確認用。
アプリの画面は本物（スタブで動かして撮った物・架空の人）。in0〜in4＝点数の入力・done＝入力の後・team／chart／stats
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_clip as MC, soundkit as SK, foley as FO
from make_clip import W, H
from ending import end_times
from safe import SAFE, BTN, Guard, PHONE_W, PHONE_CY, dark_check
from sheet_hook import Hook
DIRS, VDIR, APP, SIM, OUTMP4 = sys.argv[1].split(","), *sys.argv[2:6]; RATE = int(sys.argv[6]) if len(sys.argv) > 6 else 30
TL = json.load(open(os.path.join(DIRS[0], "timeline.json"))); FPS = TL["fps"]; VO = json.load(open(os.path.join(VDIR, "voice.json"), encoding="utf-8")); VK = {k: (n, L) for n, (k, L) in enumerate(VO)}
SHOTS = [(s["key"], *s["t"]) for s in TL["shots"]]; FIN = SHOTS.pop()[1:]; DISP = SHOTS.pop()[1:]; T3 = SHOTS[-1][2]; APAUSE = {"ap_calc": .3, "ap_disp": .7, "ap_input": .7, "ap_look": .7, "ap_share": .7, "ap_all": .5, "ap_edit": .9, "ap_end": 1.5}; t_ = T3
for k in APAUSE: d = sum(x[1] for x in VK[k][1]) + .06 * (len(VK[k][1]) - 1) + APAUSE[k]; SHOTS.append((k, t_, t_ + d)); t_ += d
END = t_; ST = {k: (a, b) for k, a, b in SHOTS}; LEAD = .12
SAYS = []
for k, a, b in SHOTS:
    u = a + LEAD
    for j, (c, d) in enumerate(VK[k][1]): SAYS.append((u, d, c, VK[k][0], j, k)); u += d + .06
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
FR = {}
for D in DIRS:
    for f in os.listdir(D):
        if f[0] == "f" and f.endswith(".png"): FR[int(f[1:5])] = os.path.join(D, f)
_C = {}
def frame3d(t, key, a, b):
    f = t * FPS; c = [k for k in FR if a * FPS <= k < b * FPS]
    if not c: return Image.new("RGB", (W, H), (20, 24, 28))
    k = min(c, key=lambda q: abs(q - f)); im = _C.get(k)
    if im is None:
        im = Image.open(FR[k]).convert("RGB").resize((int(W * 1.12), int(H * 1.12)), Image.LANCZOS); _C[k] = im
        for q in [q for q in _C if abs(q - k) > 40]: del _C[q]
    still = len(c) < 4; z = 1.02 + .10 * ease((t - a) / (b - a)) if still else 1.0; w, h = im.width / 1.12 * (1.12 / z if still else 1.12), im.height / 1.12 * (1.12 / z if still else 1.12); x, y = (im.width - w) / 2, (im.height - h) / 2
    return im.resize((W, H), Image.BILINEAR, box=(max(0, x), max(0, y), min(im.width, x + w), min(im.height, y + h)))
# ---- まじゃすこの紹介 ----
SC = {}
def screen(n):
    if n not in SC: SC[n] = Image.open(os.path.join(APP, n + ".png")).convert("RGB")
    return SC[n]
def phone(name, w, scroll=0.0):
    """スマホに画面を入れる。形は docs/image-tools.md「スマホの枠」の決まり: 高さ＝幅×2.06・枠3.5%・角15%/11.5%・上の帯10%の真ん中に黒い楕円（幅30%・高さ7%）。帯の色は画面の上端の色"""
    s = screen(name).convert("RGB"); h = round(w * 2.06); b = round(w * .035); bar = round(w * .10); sw, sh = w - 2 * b, h - 2 * b; k = sw / s.width; im = s.resize((sw, int(s.height * k)), Image.LANCZOS); y = int(max(0, im.height - (sh - bar)) * scroll); body = Image.new("RGB", (sw, sh), s.getpixel((s.width // 2, 2))); body.paste(im.crop((0, y, sw, y + sh - bar)), (0, bar))
    Q = 4; o = Image.new("L", (w * Q, h * Q), 0); ImageDraw.Draw(o).rounded_rectangle((0, 0, w * Q - 1, h * Q - 1), w * .15 * Q, fill=255); fr = Image.new("RGBA", (w, h), (31, 42, 40, 255)); fr.putalpha(o.resize((w, h), Image.LANCZOS))      # 角は4倍で描いて縮める（ぎざぎざにしない）
    m = Image.new("L", (sw * Q, sh * Q), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw * Q - 1, sh * Q - 1), w * .115 * Q, fill=255); a = fr.getchannel("A"); fr.paste(body, (b, b), m.resize((sw, sh), Image.LANCZOS)); fr.putalpha(a)
    nw, nh = round(w * .30), round(w * .07); n = Image.new("L", (nw * Q, nh * Q), 0); ImageDraw.Draw(n).rounded_rectangle((0, 0, nw * Q - 1, nh * Q - 1), nh * Q / 2, fill=255); fr.paste((31, 42, 40, 255), (round((w - nw) / 2), b + round(w * .015)), n.resize((nw, nh), Image.LANCZOS)); return fr
PC = {}
def put_phone(im, name, w, cx, cy, al=1.0):
    k = (name, w)
    if k not in PC: PC[k] = phone(name, w)
    p = PC[k]; im.alpha_composite(p, (int(cx - p.width / 2), int(cy - p.height / 2))) if cy - p.height / 2 >= 0 and cx - p.width / 2 >= 0 and cx + p.width / 2 <= W else im.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)), p)
BG = None
def app_bg():
    global BG
    if BG is None:      # 最後の店の絵をぼかして暗くした上に
        k, a, b = SHOTS[[s[0] for s in SHOTS].index("sheet")]; g = frame3d(b - .05, k, a, b).filter(ImageFilter.GaussianBlur(34)); BG = Image.blend(g, Image.new("RGB", (W, H), (10, 58, 68)), .62).convert("RGBA")
    return BG.copy()
def head(im, big, small, u, col=WHITE):
    a = ease(u / .3)
    if a <= 0: return
    z = 80; y_ = 38
    while tw(big, z) > SAFE[2] - SAFE[0]: z -= 2
    while small and tw(small, y_, 700) > SAFE[2] - SAFE[0]: y_ -= 1
    ctext(im, W / 2, 298, big, z, (*col, int(255 * a)))
    if small: ctext(im, W / 2, 376, small, y_, (205, 233, 234, int(255 * a)), 700)
def app(t, key, a, b):
    im = app_bg(); u = t - a; d = b - a; PW = PHONE_W; CY = PHONE_CY
    if key == "ap_calc": put_phone(im, "in0", PW, W / 2, CY + 1100 * (1 - ease(u / .5))); head(im, "そこで、まじゃすこ", "ダウンロードなしで、すぐ使える", u - .1)
    elif key == "ap_input": n = min(5, int(u / (d - .3) * 6)); put_phone(im, ("in0", "in1", "in2", "in3", "in4", "done")[n], PW, W / 2, CY); head(im, "入れるだけ" if u < SAYS_AT[key, 1] - a else "計算も集計も 自動", "残り1人の点数も、自動で入る", u)
    elif key == "ap_look": n = min(2, int(u / d * 3)); put_phone(im, ("done", "stats2", "ichart")[n], PW, W / 2, CY); head(im, "すぐ見返せる", ("順位", "1人ずつの成績", "スコアの推移")[n], u)
    elif key in ("ap_share", "ap_all", "ap_edit"):      # 4人のスマホが、同時に同じ画面になる
        CUE = {"ap_share": d * .60, "ap_all": -9, "ap_edit": d * .50}[key]; on = u >= CUE; me_ = {"ap_share": 0, "ap_edit": 3}.get(key, -1); q = ease((u - CUE) / .22) if key != "ap_all" else 1
        for n_, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
            k_ = ease((u - .10 * n_) / .35) if key == "ap_share" else 1; x, y = W / 2 + sx * 196, 962 + sy * 268 + 60 * (1 - k_); s_ = ("done" if key != "ap_edit" else "stats2") if on else ("in4" if key == "ap_share" else "edit") if n_ == me_ else ("rank" if key == "ap_share" else "done")
            if k_ > .02: put_phone(im, s_, 246, x, y); ctext(im, x, y - 268, ("ゆう", "さと", "けん", "みさ")[n_], 1, (0, 0, 0, 0)) if False else None
            if n_ == me_ and CUE - .28 < u < CUE + .05: r_ = 20 + 34 * (u - CUE + .28) / .33; ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((x - r_, y + 118 - r_, x + r_, y + 118 + r_), fill=(*OR, 120), outline=(*OR, 230), width=5); im.alpha_composite(ov)      # 押す指
            if on and 0 < u - CUE < .55: z_ = (u - CUE) / .55; ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); g_ = 10 + 26 * z_; ImageDraw.Draw(ov).rounded_rectangle((x - 123 - g_, y - 253 - g_, x + 123 + g_, y + 253 + g_), 40 + g_, outline=(255, 214, 120, int(255 * (1 - z_))), width=9); im.alpha_composite(ov)      # 4台が同時に光る
        head(im, {"ap_share": "4人のスマホに すぐ反映", "ap_all": "全員のスマホがスコア表", "ap_edit": "誰が入れても 同期"}[key], {"ap_share": "URLを送るだけ・ログインいらず", "ap_all": "同じ画面を、4人とも見られる", "ap_edit": "点数の直しも、全員に届く"}[key], u)
    return im
G = Guard(); _ct0 = ctext
def _gct(im, x, y, s, z, col, w=900):
    if len(col) < 4 or col[3] > 8: q = tw(s, z, w) / 2; G(s, x - q, y - z * .5, x + q, y + z * .5)
    _ct0(im, x, y, s, z, col, w)
ctext = _gct      # ここから先の字は、安全な範囲（safe.py）の中か確かめる
import ast
_t = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hachinin_clip.py"), encoding="utf-8").read()); _t.body = [x for x in _t.body if isinstance(x, ast.FunctionDef) and x.name in ("endcard", "sheet_", "bubble")]; assert len(_t.body) == 3; exec(compile(_t, "hachinin_clip.py", "exec"))      # 締め（笑顔の絵の上に題字）・困りごとの場面・ふきだし
HK = Hook(os.environ["SHEET_HOOK"]); SAYS_AT = {(k, j): a for a, d, c, n, j, k in SAYS}
SHEET = Image.open(os.path.join(APP, "sheet.png")).convert("RGBA").resize((560, 700), Image.LANCZOS)
LOGO = Image.open(os.path.join(APP, "logo.png")).convert("RGBA")
def subtitle(im, t):
    s = next(((c, k) for a, du, c, n, j, k in SAYS if a <= t < a + du + .10), None)
    if not s or s[1].startswith("ap_") or s[1] == "night": return      # 始まりは上の題字と同じ言葉なので、下には出さない。紹介の間は、上の見出しが字幕の役目
    tx = s[0].rstrip("、。"); z = 78
    while tw(tx, z) > (BTN[0] - W / 2) * 2 - 60: z -= 2
    y = 330 if s[1] == "messy" else 1410; col = OR if (s[1] in ("sheet", "nayami", "staff", "clock")) else GR; plate(im, W / 2, y, tw(tx, z) + 90, z + 72, col, 235); ctext(im, W / 2, y - 2, tx, z, WHITE)      # 困りごと＝オレンジ・ほか＝緑
def chips(im, y, items, u, step, col):
    """料金の図: 1つずつ増えていく札"""
    w_ = 268; x0 = W / 2 - (len(items) - 1) * (w_ + 16) / 2
    for i, (a, b) in enumerate(items):
        k = ease((u - i * step) / .25)
        if k > 0: x = x0 + i * (w_ + 16); plate(im, x, y + 20 * (1 - k), w_, 170, WHITE, int(245 * k)); ctext(im, x, y - 32 + 20 * (1 - k), a, 50, (*INK, int(255 * k))); ctext(im, x, y + 36 + 20 * (1 - k), b, 44, (*col, int(255 * k)))
def spot(t, who, a, b):
    c = [k for k in FR if a * FPS <= k < b * FPS]
    if not c: return None
    k = min(c, key=lambda q: abs(q - t * FPS)); j = FR[k][:-4] + ".json"; p = json.load(open(j)).get(who) if os.path.exists(j) else None
    if p and len(c) < 4: z = 1.02 + .10 * ease((t - a) / (b - a)); p = [.5 + (p[0] - .5) * z, .5 + (p[1] - .5) * z]
    return p
def note(im, tx, u=1):
    """字幕につける、小さい説明（黒い板）。字幕のすぐ上に置く"""
    q = ease(u / .25)
    if q > 0: plate(im, W / 2, 1282, tw(tx, 40, 700) + 50, 74, (16, 22, 26), int(205 * q), 12); ctext(im, W / 2, 1280, tx, 40, (255, 255, 255, int(255 * q)), 700)
def over(im, t, k, a, b):
    u = t - a; d = b - a
    if k == "nayami":      # だんだん時間がたつ
        n_ = min(2, int(u / d * 3)); q = ease((u - d * n_ / 3) / .2); plate(im, W / 2, 330, 470, 120, OR, int(245 * q)); ctext(im, W / 2, 327, ("5分経過", "15分経過", "30分経過")[n_], 72, (255, 255, 255, int(255 * q)))
        for n_, s_, a0, a1 in (("c11", "ウマって、何？", .25, .95), ("c8", "えっと、-32.8…？", 1.05, 1.95), ("c9", "もう1回、最初から", 2.05, 9)): bubble(im, spot(t, n_, a, b), s_, u - a0, 56, -170, till=a1 - a0)
    if k == "staff": bubble(im, spot(t, "c8", a, b), "計算、お願いできます？", u - .25, 54, -170, till=d * .36 - .25); bubble(im, spot(t, "c17", a, b), "すみません、セットは…", u - d * .42, 54, -170)
    if k == "greet": bubble(im, spot(t, "c18", a, b), "いらっしゃいませ！", u - .4, 66, -150)
    if k == "choose":
        for i, (x, s_, c, at) in enumerate(((W * .305, "フリー", GR, .8), (W * .695, "セット", OR, 1.25))): q = ease((u - at) / .25); (plate(im, x, 640, 380, 150, c, int(245 * q)), ctext(im, x, 636, s_, 84, (255, 255, 255, int(255 * q)))) if q > 0 else None
    if k in ("free", "free2", "fill", "pay", "lasthan", "moshi", "record"): plate(im, 240, 308, 230, 96, GR, 245); ctext(im, 240, 306, "フリー", 54, WHITE)
    if k in ("set", "time", "talk"): plate(im, 240, 308, 230, 96, OR, 245); ctext(im, 240, 306, "セット", 54, WHITE)
    if k == "pay": bubble(im, spot(t, "c18", a, b), "ありがとうございます", u - 1.25, 54, -150); chips(im, 470, [("1試合", "500円"), ("2試合", "1,000円"), ("3試合", "1,500円")], u - .35, .45, GR); note(im, "例: 1試合500円の店（300〜600円が目安）", u - .4)
    if k == "fill":
        if u < d * .42: bubble(im, (.30, .40), "あと1人、足りない…", u - .1, 58, -60, till=d * .30)
        else: bubble(im, spot(t, "c17", a, b), "店員の、私が入ります！", u - d * .50, 60, -60)
        note(im, "店員が卓に入ることを「本走」と言う", u - .5)
    if k == "time":      # 1卓1時間1,600円の例で、3時間分を4人で割る
        at_ = lambda j: SAYS_AT["time", j] - a; q = [u - at_(1), u - at_(2), u - at_(3)]
        for (x, s1, s2, c), v in zip(((W / 2 - 284, "1時間", "1,600円", INK), (W / 2, "3時間", "4,800円", INK), (W / 2 + 284, "1人分", "1,200円", OR)), q):
            z = ease(v / .25)
            if z > 0: plate(im, x, 480 + 20 * (1 - z), 268, 176, WHITE, int(247 * z)); ctext(im, x, 440 + 20 * (1 - z), s1, 46, (*INK, int(255 * z))); ctext(im, x, 514 + 20 * (1 - z), s2, 60, (*c, int(255 * z)))
        note(im, "例: 1卓1時間1,600円を、4人で割る", q[0])
    if k == "lasthan": bubble(im, spot(t, "c4", a, b), "ラス半で！", u - .75);  note(im, "ラス半＝次の試合でやめる、の合図", u - 1.6)
    if k == "moshi": bubble(im, spot(t, "c4", a, b), "もしラスで", u - .55); note(im, "もしラス＝次でやめるかもしれない", u - .8)
    if k == "record":      # どこかの店の物ではない、見本の札
        q = ease((u - .5) / .3)
        if q > 0:
            plate(im, W / 2, 560, 640, 330, WHITE, int(245 * q)); al = int(255 * q); ctext(im, W / 2, 450, "お店のアプリ（見本）", 40, (*GR, al), 700)
            for i, (n_, v_) in enumerate((("平均着順", "2.38"), ("トップ率", "28%"), ("打った数", "64"))): ctext(im, W / 2 + (i - 1) * 205, 545, n_, 34, (91, 107, 104, al), 700); ctext(im, W / 2 + (i - 1) * 205, 630, v_, 70, (*INK, al))
    if k == "talk":
        for i, (n_, s_, at, dy) in enumerate((("c10", "それロン！", .10, -170), ("c9", "うそでしょ", .72, -170), ("c11", "もう1回！", 1.34, -170))): bubble(im, spot(t, n_, a, b), s_, u - at, 62, dy, till=.50 if i < 2 else 9)
    if k == "home": plate(im, W / 2, 330, 620, 130, OR, 240); ctext(im, W / 2, 327, "家だと 毎局これ", 72, WHITE)
    if k == "dora" and u > 1.25:      # めくれたドラを、丸と札で示す（真上の引いた絵なので、牌は小さい）
        p = spot(t, "dora", a, b); z = ease((u - 1.25) / .25)
        if p: x, y = p[0] * W, p[1] * H; r = 62 + 50 * (1 - z); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((x - r, y - r, x + r, y + r), outline=(*OR, int(255 * z)), width=11); im.alpha_composite(ov); plate(im, x + 175, y, 170, 92, OR, int(245 * z)); ctext(im, x + 175, y - 2, "ドラ", 60, (255, 255, 255, int(255 * z)))
    if k == "dora": q = ease((u - 1.3) / .25); (plate(im, W / 2, 330, 520, 130, GR, int(240 * q)), ctext(im, W / 2, 327, "ドラまで自動", 72, (255, 255, 255, int(255 * q)))) if q > 0 else None
    if k == "auto": plate(im, W / 2, 330, 620, 130, GR, int(240 * ease((u - .3) / .3))); ctext(im, W / 2, 327, "積まなくていい", 72, (255, 255, 255, int(255 * ease((u - .3) / .3))))
    if k == "clock":
        m = int(30 + u * 14); plate(im, W / 2, 1226, 640, 136, OR, 245); ctext(im, W / 2, 1223, f"＋{m}分　＋{int(m / 60 * 1600):,}円", 68, WHITE)
def audio(path):
    SR = SK.SR; N = int(END * SR); v = np.zeros(N)
    for a, du, c, n, j, k in SAYS: x = SK.decode(os.path.join(VDIR, "voice", f"s{n:02d}_{j}.wav"), SR); i = int(a * SR); v[i:i + len(x)] += x[:N - i]
    v *= .9 / (np.abs(v).max() + 1e-9); P = np.load(SIM)["pos"].astype(float); acc = np.linalg.norm(np.diff(P, 2, axis=0), axis=2) * 30; acc[:, np.abs(P[1:-1, :, 2]).max(0) > 2] = 0
    BANK = [FO.sound("牌")[0] for _ in range(4)]; hits = np.zeros(N); rng = np.random.default_rng(5)
    def rattle(key, gain, cap, f0=None):      # 牌がぶつかった瞬間の音（計算から）
        s = next(s for s in TL["shots"] if s["key"] == key); f1 = (s["old"] - TL["drop"]) * 30 if f0 is None else f0; a, b = s["t"]
        for f in range(max(0, int(f1)), min(len(acc) - 1, int(f1 + (b - a) * 30))):
            for i in np.argsort(-acc[f])[:cap]:
                if acc[f][i] < .28: break
                q = int((a + (f - f1 + rng.random()) / 30) * SR); x = BANK[int(rng.integers(4))] * min(1, acc[f][i] / 1.6) * gain
                if 0 <= q < N: hits[q:q + len(x)] += x[:N - q]
    rattle("home", .24, 4, 330); cues = [FO.cue(ST[k][0] + d, n, g) for k, d, n, g in (("ap_end", .05, "拍手", -3), ("pay", .35, "めくる", -1), ("pay", .8, "めくる", -1), ("pay", 1.25, "めくる", -1), ("time", SAYS_AT["time", 1] - ST["time"][0], "めくる", -1), ("time", SAYS_AT["time", 2] - ST["time"][0], "めくる", -1), ("time", SAYS_AT["time", 3] - ST["time"][0], "めくる", 1), ("fill", 1.5, "置く", -2), ("sheet", .3, "鉛筆", 0), ("nayami", .3, "タップ", -4), ("nayami", .8, "タップ", -4), ("nayami", 1.3, "紙", -2), ("staff", .2, "紙", -2), ("ap_disp", .35, "めくる", -2), ("ap_disp", .60, "めくる", -2), ("ap_disp", .85, "めくる", -2), ("ap_disp", 1.10, "めくる", -2), ("auto", .95, "倒牌", 5), ("dora", .8, "牌", 0), ("dora", 1.25, "牌", 4), ("ap_input", .5, "タップ", 0), ("ap_input", .9, "タップ", 0), ("ap_input", 1.3, "タップ", 0))]
    cues += sum((FO.opt(ST[k][0] + d, n) for k, d, n in (("choose", .1, "ざわめき"), ("auto", .1, "全自動卓"), ("clock", .05, "時計"))), [])
    try: cues.append((ST["auto"][0] + .05, SK.decode(SK.fetch("mixkit-2579"), SR), -8, "onset"))
    except Exception as e: print("ボタンの音なし", e)
    bed = None
    try: bed = (SK.decode(SK.fetch(os.environ.get("JS_BGM", "mixkit-silver-lining-1191")), SR), 0.0, 0.0)
    except Exception as e: print("曲なし", e)
    y = SK.mix(END, v, bed, cues, [], bed_db=-16); y = y[:N] + hits[:len(y[:N])] / max(1, np.abs(hits).max() / .8); y[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); SK.write_wav(path, y / (np.abs(y).max() + 1e-9) * .9, SR)
def disp(t, a):
    """卓の4か所に出ている点数を、1つずつ札で示す"""
    t3 = t - a + DISP[0]; im = frame3d(t3, "ap_disp", *DISP).convert("RGBA"); u = t - a; title_ = ease(u / .25); plate(im, W / 2, 330, 760, 130, GR, int(245 * title_)); ctext(im, W / 2, 327, "卓に出ている点数を", 74, (255, 255, 255, int(255 * title_)))
    for n_, (dx, dy) in enumerate(((0, 78), (0, 150), (0, -105), (0, -150))):
        p = spot(t3, f"d{n_}", *DISP); q = ease((u - .30 - .25 * n_) / .22)
        if p and q > 0: x, y = max(SAFE[0] + 150, min(BTN[0] - 150, p[0] * W + dx)), p[1] * H + dy; plate(im, x, y, 296, 84, WHITE, int(248 * q)); ctext(im, x, y - 2, ("ゆう 40,200", "さと 17,500", "けん 25,100", "みさ 17,200")[n_], 46, (*INK, int(255 * q)))
    return im
def comp(t):
    k, a, b = next((s for s in SHOTS if s[1] <= t < s[2]), SHOTS[-1]); im = frame3d(t - a + FIN[0], k, *FIN).convert("RGBA") if k == "ap_end" else disp(t, a) if k == "ap_disp" else app(t, k, a, b) if k.startswith("ap_") else frame3d(t, k, a, b).convert("RGBA")
    if k == "ap_end": endcard(im, t - a, "麻雀のスコア記録は", T=END_T); return im.convert("RGB")
    if k == "messy": im = sheet_(t, a, b, "messy"); subtitle(im, t); return im.convert("RGB")      # 手書きのスコアが読めない・合わない（全動画に共通の場面）
    if not k.startswith("ap_"): over(im, t, k, a, b)
    if k == "night": q = ease((t + .3) / .3); (plate(im, W / 2, 1010, 836, 160, WHITE, int(245 * q)), ctext(im, W / 2, 1007, "雀荘ってどんな所？", 84, (*INK, int(255 * q)))) if q > 0 else None
    subtitle(im, t); return im.convert("RGB")
END_T = end_times(dict(VO)["ap_end"])      # 締めの「検索」「あえて」「ダウンロード」と言い始める時刻
if __name__ == "__main__":
    only = os.environ.get("JC_AT", "")
    if only:
        for x in only.split(","): a, b = ST[x]; comp(a + (b - a) * .6).save(os.path.join(os.path.dirname(OUTMP4), f"at_{x}.png"))
        G.report(); sys.exit(0)
    wav = OUTMP4 + ".wav"; audio(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(RATE), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTMP4], stdin=subprocess.PIPE)
    for f in range(int(END * RATE)): ff.stdin.write(comp(f / RATE).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); G.report(); dark_check(FR); print("ok", round(END, 1), "秒")

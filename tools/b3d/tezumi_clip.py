# -*- coding: utf-8 -*-
"""「家で麻雀を始めるとき」の試しの動画: scene.py --scene tezumi --anim で書き出したコマ（f0000.png〜）に、
題名・手順の帯・字幕・札（サイコロの目・仮東・仮親・起家・枚数・王牌・ドラ表示牌）を HTML で重ねて mp4 にする（声・音はまだ）。
実行: python tools/b3d/tezumi_clip.py <コマのフォルダ> <出力.mp4> [書体のCSSのフォルダ]
書体は Noto Sans JP（fontsource の CSS と woff2 のフォルダ。無ければ端末の日本語の書体）。
"""
import json, os, subprocess, sys
from playwright.sync_api import sync_playwright

SRC, OUTMP4 = sys.argv[1], sys.argv[2]
FONTDIR = sys.argv[3] if len(sys.argv) > 3 else ""
M = json.load(open(os.path.join(SRC, "tz_marks.json"), encoding="utf-8"))
FPS = M["fps"]; FR = M["frames"]
W, H = 540, 960

STEPS = [("席決め", 8, 24), ("親決め", 24, 33), ("洗牌", 33, 40), ("山積み", 40, 54), ("配牌", 54, 81)]
SUBS = [
    (8.0, 11.5, "まず席決め。東・南・西・北の4枚を伏せて混ぜ、横に並べます"),
    (11.5, 14.2, "並べた人の対面がサイコロを振ります。出た目の人の場所が「仮東」"),
    (14.2, 16.6, "仮東がもう一度振ります。出た目の人から順に1枚ずつ取ります"),
    (16.6, 20.6, "反時計回りに1人1枚。めくって、どの風かを見ます"),
    (20.6, 24.0, "東を取った人が仮東の席へ。ほかの人も、取った風の席に座ります"),
    (24.0, 27.2, "次は親決め。仮東がサイコロを振り、出た目の人が「仮親」"),
    (27.2, 30.4, "仮親がもう一度振ります。出た目の人が「起家」＝最初の親です"),
    (30.4, 33.0, "これで席と親が決まりました。風牌は山に戻します"),
    (33.0, 40.0, "牌を全部伏せたまま、4人でよく混ぜます。これが「洗牌」"),
    (40.0, 45.2, "1人17枚を、自分の前に横一列に並べます"),
    (45.2, 50.2, "その上にもう17枚。17枚×2段＝34枚の山です"),
    (50.2, 54.0, "前に押し出して四角に。4人で136枚の山ができました"),
    (54.0, 57.2, "親がサイコロを振ります。出た目で、どの山から取るかが決まります"),
    (57.2, 60.3, "その山の右から、出た目の数だけ数えて"),
    (60.3, 64.2, "そこで割ります。右に残した14枚が王牌。3つ目の上をめくって、ドラ表示牌"),
    (64.2, 72.0, "割った所から、親から順に2幢（4枚）ずつ取ります。これを3回"),
    (72.0, 75.5, "最後は、親が上の牌を2枚（チョンチョン）、子は1枚ずつ"),
    (75.5, 81.0, "親は14枚、子は13枚。これで配牌の完成です"),
]
HOUSE = {0: "自分", 1: "下家", 2: "対面", 3: "上家"}
ROLE = [  # (席, 札, 出す時刻, 消す時刻)
    (0, "仮東", 13.3, 24.0), (1, "仮親", 25.8, 33.0), (2, "起家（親）", 28.8, 33.0), (2, "親", 54.0, 81.0),
]
WIND_BEFORE = {0: "西", 1: "南", 2: "東", 3: "北"}
WIND_AFTER = {0: "東", 1: "南", 2: "西", 3: "北"}

CSS_FONT = ""
if FONTDIR:
    for w in (500, 700, 900):
        p = os.path.join(FONTDIR, f"{w}.css")
        if os.path.exists(p):
            CSS_FONT += open(p, encoding="utf-8").read().replace("url(./files/", "url(file://" + os.path.join(FONTDIR, "files") + "/")

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>%s
* { box-sizing: border-box; }
html, body { margin: 0; width: %dpx; height: %dpx; overflow: hidden; font-family: 'Noto Sans JP', sans-serif; }
#bg { position: absolute; inset: 0; width: 100%%; height: 100%%; }
#dim { position: absolute; inset: 0; background: #000; opacity: 0; }
.band { position: absolute; left: 0; right: 0; top: 34px; display: flex; justify-content: center; align-items: center; gap: 0; }
.st { display: flex; flex-direction: column; align-items: center; width: 74px; position: relative; }
.st i { width: 24px; height: 24px; border-radius: 50%%; border: 2.5px solid #fff; background: rgba(0,0,0,.35); color: #fff; font-style: normal; font-weight: 900; font-size: 13px; display: flex; position: relative; z-index: 1; align-items: center; justify-content: center; }
.st b { margin-top: 4px; font-size: 11.5px; color: #fff; font-weight: 800; text-shadow: 0 1px 3px rgba(0,0,0,.8); white-space: nowrap; }
.st.done i { background: #177083; border-color: #177083; }
.st.now i { background: #E75620; border-color: #fff; width: 32px; height: 32px; font-size: 16px; }
.st.now b { font-size: 13.5px; }
.st + .st::before { content: ""; position: absolute; right: 50%%; width: 74px; top: 12px; height: 2.5px; background: rgba(255,255,255,.7); z-index: 0; }
.sub { position: absolute; left: 0; right: 0; top: 66%%; display: flex; justify-content: center; padding: 0 14px; }
.sub span { background: rgba(10,14,16,.86); color: #fff; font-weight: 800; font-size: 19px; line-height: 1.5; padding: 8px 14px; text-align: center; max-width: 100%%; }
.card { position: absolute; left: 22px; right: 22px; top: 26%%; background: rgba(10,14,16,.86); color: #fff; padding: 20px 18px; text-align: center; }
.card h1 { margin: 0; font-size: 34px; font-weight: 900; line-height: 1.3; }
.card .tag { display: inline-block; background: #E75620; color: #fff; font-weight: 900; font-size: 15px; padding: 3px 12px; margin-bottom: 10px; }
.card p { margin: 10px 0 0; font-size: 16px; font-weight: 700; line-height: 1.6; color: #E4F3EC; }
.card ol { margin: 6px 0 0; padding: 0; list-style: none; text-align: left; display: inline-block; }
.card li { font-size: 19px; font-weight: 800; line-height: 1.9; }
.card li em { font-style: normal; display: inline-block; width: 26px; height: 26px; border-radius: 50%%; background: #177083; text-align: center; line-height: 26px; font-size: 14px; margin-right: 8px; }
.tagp { position: absolute; transform: translate(-50%%, -100%%); background: #E75620; color: #fff; font-weight: 900; font-size: 15px; padding: 3px 10px; white-space: nowrap; border: 2px solid #fff; }
.tagg { position: absolute; transform: translate(-50%%, -100%%); background: #177083; color: #fff; font-weight: 900; font-size: 14px; padding: 2px 9px; white-space: nowrap; border: 2px solid #fff; }
.num { position: absolute; transform: translate(-50%%, -110%%); width: 22px; height: 22px; border-radius: 50%%; background: #E75620; color: #fff; font-weight: 900; font-size: 13px; display: flex; align-items: center; justify-content: center; border: 2px solid #fff; }
.dice { position: absolute; transform: translate(-50%%, -130%%); background: #fff; color: #1F2A28; font-weight: 900; font-size: 18px; padding: 4px 12px; border: 3px solid #E75620; white-space: nowrap; }
.dice small { font-size: 13px; color: #E75620; margin-left: 6px; }
.legend { position: absolute; right: 12px; top: 92px; background: rgba(10,14,16,.86); color: #fff; padding: 8px 10px; font-size: 12px; font-weight: 700; line-height: 1.55; }
.legend b { color: #FFB38F; }
.big { position: absolute; left: 0; right: 0; top: 44%%; text-align: center; }
.big span { background: #fff; color: #1F2A28; font-weight: 900; font-size: 24px; padding: 6px 16px; border: 3px solid #E75620; }
.logo { position: absolute; left: 0; right: 0; top: 40%%; text-align: center; color: #fff; }
.logo b { display: block; font-size: 22px; font-weight: 800; text-shadow: 0 2px 6px rgba(0,0,0,.8); }
.logo strong { display: inline-block; margin-top: 10px; font-size: 40px; font-weight: 900; background: #177083; padding: 4px 20px; }
</style></head><body><img id="bg"><div id="ov"></div><div id="dim"></div></body></html>"""


def pos(p):
    if not p or p[2] <= 0 or not (-.05 < p[0] < 1.05 and -.05 < p[1] < 1.05): return None
    return p[0] * W, p[1] * H


def overlay(t, m):
    h = []
    if t < 4.0:
        h.append('<div class="card"><div class="tag">麻雀の始め方</div><h1>家で麻雀を<br>始めるとき</h1><p>席決め・親決め・洗牌・山積み・配牌</p></div>')
        return "".join(h)
    if t < 8.0:
        h.append('<div class="card"><h1 style="font-size:24px">友だちの家で、<br>手で牌を積んで打つとき</h1><p>配牌まで自動で出てくる卓なら、<br>ここは機械がやってくれます</p></div>')
        return "".join(h)
    if t >= 85.0:
        h.append('<div class="logo"><b>麻雀のスコア記録は</b><strong>まじゃすこ</strong></div>')
        return "".join(h)
    if t >= 81.0:
        h.append('<div class="card"><h1 style="font-size:24px">始めるまでの流れ</h1><ol>' + "".join(f"<li><em>{k + 1}</em>{n}</li>" for k, (n, a, b) in enumerate(STEPS)) + "</ol></div>")
        return "".join(h)
    # 手順の帯
    cur = next((k for k, (n, a, b) in enumerate(STEPS) if a <= t < b), -1)
    h.append('<div class="band">' + "".join(f'<div class="st {"done" if k < cur else "now" if k == cur else ""}"><i>{k + 1}</i><b>{n}</b></div>' for k, (n, a, b) in enumerate(STEPS)) + "</div>")
    # 字幕
    for a, b, s in SUBS:
        if a <= t < b: h.append(f'<div class="sub"><span>{s}</span></div>')
    # 出目の数え方（はじめのサイコロのあいだ）
    if 11.8 <= t < 16.6:
        h.append('<div class="legend">出目の数え方（振った人＝1・反時計回り）<br><b>5・9</b> 自分　<b>2・6・10</b> 下家（右）<br><b>3・7・11</b> 対面　<b>4・8・12</b> 上家（左）</div>')
    # サイコロの目
    if "dice" in m and m.get("dt", 9) < 3.2:
        ps = [pos(p) for p in m["dice"]]
        ps = [p for p in ps if p]
        if ps:
            x = sum(p[0] for p in ps) / len(ps); y = min(p[1] for p in ps)
            r = next(r for r in M["rolls"] if abs(r[1] - (t - m["dt"])) < .01)
            who = HOUSE[(r[4] - r[0]) % 4]
            h.append(f'<div class="dice" style="left:{x:.0f}px;top:{y:.0f}px">{r[2]}＋{r[3]}＝{r[2] + r[3]}<small>→ {who}</small></div>')
    # 席の札（仮東・仮親・起家）
    for s, lab, a, b in ROLE:
        if a <= t < b:
            p = pos(m["seatf"][str(s)])      # 頭は画面の外に出やすいので、その席の卓のふちに
            if p: h.append(f'<div class="tagp" style="left:{p[0]:.0f}px;top:{p[1] - 34:.0f}px">{lab}</div>')
    # 取った風
    if 17.0 <= t < 24.0:
        wd = WIND_BEFORE if t < M["tswap"] else WIND_AFTER
        for s in range(4):
            p = pos(m["seatf"][str(s)])
            if p and (t >= 16.7 + [3, 0, 1, 2][s] * .9 + .7): h.append(f'<div class="tagg" style="left:{p[0]:.0f}px;top:{p[1] - 4:.0f}px">{wd[s]}</div>')
    # 山の枚数
    if 43.0 <= t < 50.2:
        a, b = m["walls"]["0"]; pa, pb = pos(a), pos(b)
        if pa and pb: h.append(f'<div class="tagg" style="left:{(pa[0] + pb[0]) / 2:.0f}px;top:{min(pa[1], pb[1]) - 14:.0f}px">{"17枚" if t < 48.6 else "17枚×2段＝34枚"}</div>')
    if 51.6 <= t < 54.0: h.append('<div class="big"><span>34枚×4人＝136枚</span></div>')
    # 開門: 右から数える
    if 57.4 <= t < 64.2:
        n = min(7, int((t - 57.4) / .32) + 1) if t < 60.3 else 7
        for j in range(n):
            p = pos(m["wall0"][16 - j])
            if p: h.append(f'<div class="num" style="left:{p[0]:.0f}px;top:{p[1]:.0f}px">{j + 1}</div>')
    if 60.8 <= t < 64.2:
        a, b = pos(m["wall0"][10]), pos(m["wall0"][16])
        if a and b: h.append(f'<div class="tagg" style="left:{(a[0] + b[0]) / 2:.0f}px;top:{min(a[1], b[1]) - 30:.0f}px">王牌（14枚）</div>')
    if 62.4 <= t < 64.2:
        p = pos(m["dora"])
        if p: h.append(f'<div class="tagp" style="left:{p[0]:.0f}px;top:{p[1] - 62:.0f}px">ドラ表示牌</div>')
    # 配牌の枚数
    if 64.6 <= t < 72.0: h.append(f'<div class="big" style="top:47%%"><span>4枚ずつ × 3回（{min(3, int((t - 65.0) / 2.32) + 1)}回目）</span></div>'.replace("%%", "%"))
    if 72.2 <= t < 75.0: h.append('<div class="big" style="top:47%"><span>親は2枚・子は1枚</span></div>')
    if 76.0 <= t < 81.0:
        for s in range(4):
            p = pos(m["hand"][str(s)])
            if p: h.append(f'<div class="{"tagp" if s == M["oya"] else "tagg"}" style="left:{p[0]:.0f}px;top:{p[1] - 6:.0f}px">{"14枚" if s == M["oya"] else "13枚"}</div>')
    return "".join(h)


def dim(t):
    d = abs(t - M["tswap"])
    return max(0.0, 1 - d / .5) if d < .5 else 0.0


os.makedirs(os.path.join(SRC, "ov"), exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
    open(os.path.join(SRC, "_page.html"), "w", encoding="utf-8").write(PAGE % (CSS_FONT, W, H))
    pg.goto("file://" + os.path.join(SRC, "_page.html")); pg.wait_for_timeout(300)
    for f, m in enumerate(FR):
        fp = os.path.join(SRC, f"f{f:04d}.png")
        if not os.path.exists(fp): continue
        t = f / FPS
        pg.evaluate("([src, html, d]) => { document.getElementById('bg').src = src; document.getElementById('ov').innerHTML = html; document.getElementById('dim').style.opacity = d; }",
                    ["file://" + fp, overlay(t, m), dim(t)])
        pg.wait_for_function("() => document.getElementById('bg').complete")
        pg.evaluate("() => document.fonts.ready.then(() => 1)")      # 新しい字の書体（分けて読む woff2）が届くまで待つ
        if f == 0: pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(SRC, "ov", f"c{f:04d}.png"))
    b.close()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(SRC, "ov", "c%04d.png"), "-vf", "fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", OUTMP4], check=True)
print("ok", OUTMP4)

# -*- coding: utf-8 -*-
"""本物の牌の表の絵（色の絵 <code>.png ＋ 彫りの形 <code>_h.png）を作る。 python tiletex.py <out> [codes...]
日本の標準の牌の絵に合わせる（2026-12-04 ユーザーが見せた見本の並び・形・色）: 萬子＝小さめの黒の数字＋大きな赤の萬、
筒子＝黒い輪の中に白い花（赤の筒子も同じ形）、索子＝両端に頭・真ん中に節のある竹（黒に近い深緑と赤）、一索＝孔雀、字牌＝黒（中は赤）。
絵は見本を写したものではなく、ここで描いたもの。彫りの形は 黒＝彫った所。real3d.py がこれで面をへこませ、彫った所に塗料の色を入れる"""
import os, sys, math
from playwright.sync_api import sync_playwright
FD = os.environ.get("TILE_FONT_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"))   # Yuji Boku（OFL）。github.com/google/fonts の ofl/yujiboku
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H = 100, 135                                   # 表の面（26×35mm）
INK, RED, GRN, BG = "#1A1B1D", "#C0242C", "#16402B", "#FFFDF6"   # 索子は黒に近い深緑
BR = "#5A2E1C"
PINK = "#2E3540"                                  # 筒子の黒は少し灰色がかった黒                                    # 孔雀の尾羽
FONT = "Tile"

def pin(cx, cy, r, col):
    """筒子の輪: 太い外の輪 → 白い細い輪 → 中の円に白い花びら6枚 → 中心の点"""
    s = f'<circle cx="{cx}" cy="{cy}" r="{r:.2f}" fill="{col}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r*.74:.2f}" fill="none" stroke="{BG}" stroke-width="{r*.12:.2f}"/>'
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 6; x, y = cx + r * .36 * math.cos(a), cy + r * .36 * math.sin(a)
        s += f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{r*.2:.2f}" ry="{r*.13:.2f}" transform="rotate({math.degrees(a):.1f} {x:.2f} {y:.2f})" fill="none" stroke="{BG}" stroke-width="{r*.07:.2f}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r*.13:.2f}" fill="{BG}"/><circle cx="{cx}" cy="{cy}" r="{r*.06:.2f}" fill="{col}"/>'
    return s

def pin1():
    cx, cy, R0 = 50, 67.5, 40
    s = f'<circle cx="{cx}" cy="{cy}" r="{R0}" fill="{INK}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{R0-3.2}" fill="none" stroke="{BG}" stroke-width="1.4"/>'
    for k in range(36):                                    # 外の帯の白い刻み
        a = 2 * math.pi * k / 36
        x1, y1, x2, y2 = cx + 27 * math.cos(a), cy + 27 * math.sin(a), cx + 34 * math.cos(a), cy + 34 * math.sin(a)
        s += f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{BG}" stroke-width="1.5" stroke-linecap="round"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="25" fill="{BG}"/><circle cx="{cx}" cy="{cy}" r="21.5" fill="{RED}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="17" fill="none" stroke="{BG}" stroke-width="1.6"/>'
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 6; x, y = cx + 8.5 * math.cos(a), cy + 8.5 * math.sin(a)
        s += f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="5.2" ry="3.4" transform="rotate({math.degrees(a):.1f} {x:.2f} {y:.2f})" fill="none" stroke="{BG}" stroke-width="1.3"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="3" fill="{BG}"/>'
    return s

PIN = {  # 半径, [(x, y, 色)]
    2: (17, [(50, 40, INK), (50, 95, INK)]),
    3: (14.5, [(24, 26, INK), (50, 67.5, RED), (76, 109, INK)]),
    4: (15.5, [(30, 42, INK), (70, 42, INK), (30, 93, INK), (70, 93, INK)]),
    5: (14.5, [(27, 31, INK), (73, 31, INK), (50, 67.5, RED), (27, 104, INK), (73, 104, INK)]),
    6: (13.8, [(31, 27, INK), (69, 27, INK), (31, 75, RED), (69, 75, RED), (31, 108, RED), (69, 108, RED)]),
    7: (12.6, [(22, 18, INK), (47, 25, INK), (74, 34, INK), (32, 78, RED), (68, 78, RED), (32, 110, RED), (68, 110, RED)]),
    8: (13.4, [(x, y, INK) for y in (24, 52, 80, 108) for x in (35, 65)]),
    9: (13.2, [(x, y, c) for y, c in ((30, INK), (67.5, RED), (105, INK)) for x in (22, 50, 78)]),
}

def stick(cx, cy, h, col, w=13.0):
    """索子の竹: 両端の丸い頭・細い首・真ん中の節。頭と節に白い横の筋、首に白い縦の筋"""
    t, b = cy - h / 2, cy + h / 2; neck = w * .5; cap = h * .16
    s = f'<rect x="{cx-neck/2:.2f}" y="{t:.2f}" width="{neck:.2f}" height="{h:.2f}" rx="{neck/2:.2f}" fill="{col}"/>'
    for yy in (t + cap / 2, b - cap / 2):
        s += f'<rect x="{cx-w/2:.2f}" y="{yy-cap/2:.2f}" width="{w:.2f}" height="{cap:.2f}" rx="{cap/2:.2f}" fill="{col}"/>'
    s += f'<rect x="{cx-w*.42:.2f}" y="{cy-cap*.42:.2f}" width="{w*.84:.2f}" height="{cap*.84:.2f}" rx="{cap*.4:.2f}" fill="{col}"/>'
    for yy in (t + cap / 2, b - cap / 2, cy):
        s += f'<line x1="{cx-w*.26:.2f}" y1="{yy:.2f}" x2="{cx+w*.26:.2f}" y2="{yy:.2f}" stroke="{BG}" stroke-width=".7" stroke-linecap="round"/>'
    for y0, y1 in ((t + cap + 1.2, cy - cap * .42 - 1.2), (cy + cap * .42 + 1.2, b - cap - 1.2)):
        if y1 > y0: s += f'<line x1="{cx}" y1="{y0:.2f}" x2="{cx}" y2="{y1:.2f}" stroke="{BG}" stroke-width=".8" stroke-linecap="round"/>'
    return s

def sou(n, red=False):
    G = RED if red else GRN; R_ = RED
    if n == 8:
        s = ""
        for top in (True, False):
            cy = 38 if top else 97
            for x in (15, 85): s += stick(x, cy, 50, G)
            for x, a in ((36, 1), (64, -1)):                  # 内側の2本は斜め（上は V・下は Λ）
                ang = (-22 if top else 22) * a
                s += f'<g transform="rotate({ang} {x} {cy})">{stick(x, cy, 52, G)}</g>'
        return s
    a, b, h2 = 38, 97, 50
    L = {2: [(50, a, h2, G), (50, b, h2, G)],
         3: [(50, a, h2, G), (28, b, h2, G), (72, b, h2, G)],
         4: [(32, a, h2, G), (68, a, h2, G), (32, b, h2, G), (68, b, h2, G)],
         5: [(22, a, h2, G), (78, a, h2, G), (50, 67.5, h2, R_), (22, b, h2, G), (78, b, h2, G)],
         6: [(x, y, h2, G) for y in (a, b) for x in (22, 50, 78)],
         7: [(50, 21, 30, R_)] + [(x, y, 34, G) for y in (64, 106) for x in (24, 50, 76)],
         9: [(x, y, 34, R_ if x == 50 else G) for y in (24, 67.5, 111) for x in (22, 50, 78)]}[n]
    return "".join(stick(x, y, h, c, 13 if h >= 35 else 11) for x, y, h, c in L)

def bird():
    """一索: 孔雀（後ろに丸く広がる尾羽＝目玉の模様・白い体にうろこ・赤い足とくちばし）"""
    k, r = INK, RED
    s = f'<circle cx="48" cy="42" r="27" fill="{BR}"/>'
    for ring, n_, rr in ((20, 12, 3.6), (11, 7, 3.4), (0, 1, 3.4)):
        for i in range(n_):
            a = 2 * math.pi * i / n_; x, y = 48 + ring * math.cos(a), 42 + ring * math.sin(a)
            s += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{rr}" fill="{BG}"/><circle cx="{x:.2f}" cy="{y:.2f}" r="{rr*.5:.2f}" fill="{BR}"/>'
    s += f'<path d="M26 92 C26 74 40 66 54 70 C70 74 80 86 82 96 C72 104 50 106 34 100 Z" fill="{BG}" stroke="{k}" stroke-width="1.6"/>'
    for row in range(3):
        for i in range(5):
            x = 38 + i * 9 + row * 3; y = 80 + row * 7
            s += f'<path d="M{x-4} {y} Q{x} {y+5} {x+4} {y}" fill="none" stroke="{k}" stroke-width="1.1"/>'
    s += f'<path d="M58 72 L70 66 L80 70 L74 76 L82 84 L70 82 Z" fill="none" stroke="{k}" stroke-width="1.4"/>'
    s += f'<path d="M30 72 C26 64 30 58 36 58 C42 58 44 64 40 70 Z" fill="{BG}" stroke="{k}" stroke-width="1.6"/>'
    s += f'<circle cx="35" cy="63" r="1.5" fill="{k}"/><path d="M29 64 L22 67 L29 69 Z" fill="{r}"/>'
    s += f'<path d="M36 57 L34 50 M38 57 L39 50" stroke="{r}" stroke-width="1.4" stroke-linecap="round"/>'
    s += f'<path d="M46 104 L44 116 M58 104 L60 116 M40 116 L48 116 M56 116 L64 116 M44 116 L42 120 M60 116 L62 120" stroke="{r}" stroke-width="2" stroke-linecap="round"/>'
    return s

KAN = "一二三四伍六七八九"
def text(ch, x, y, size, col, sw=0.0):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{col}" stroke="{col}" stroke-width="{size*sw:.2f}" stroke-linejoin="round" '
            f'text-anchor="middle" dominant-baseline="central">{ch}</text>')

def face(code):
    s, n = code[0], code[1]; red = code.endswith("r"); n = int(n) if n.isdigit() else 0
    if s == "m": return text(KAN[n-1], 50, 32, 40, RED if red else INK, .01) + text("萬", 50, 88, 60, RED, .01)
    if s == "p":
        if n == 1: return pin1()
        rr, L = PIN[n]; return "".join(pin(x, y, rr, RED if red else (PINK if c == INK else c)) for x, y, c in L)
    if s == "s": return bird() if n == 1 else sou(n, red)
    if s == "z":
        if n == 5: return ""
        ch, col = "東南西北白發中"[n-1], (RED if n == 7 else INK)
        return text(ch, 50, 67.5, 64 if n == 6 else 74, col)
    return ""

codes = sys.argv[2:] or [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)] + ["m5r", "p5r", "s5r"]
css = f"@font-face{{font-family:{FONT};src:url(YujiBoku-Regular.ttf)}} body{{margin:0}}"
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={"width": 800, "height": 1000}, device_scale_factor=1)
    for c in codes:
        body = face(c)
        for kind, bg, flt in (("", BG, ""), ("_h", "#FFFFFF", "filter:brightness(0)")):
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="600" height="810" style="display:block;background:{bg}"><g style="{flt}">{body}</g></svg>'
            hp = os.path.join(FD, "_t.html"); open(hp, "w").write(f'<meta charset="utf-8"><style>{css}</style>{svg}')
            pg.goto("file://" + hp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(30)
            pg.locator("svg").screenshot(path=os.path.join(OUT, c + kind + ".png"))
    br.close()
print("ok", len(codes))

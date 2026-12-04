# -*- coding: utf-8 -*-
"""本物の牌に近い表の絵（色の絵＋彫りの形 *_h.png）を作る。 python tiletex.py <out> [codes...]
表彰台の見本（lab/3d）の牌はこれで作り、real3d.py で Blender に貼る"""
import os, sys, math
from playwright.sync_api import sync_playwright
FD = os.environ.get("TILE_FONT_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"))   # Yuji Boku（OFL）を置く。github.com/google/fonts の ofl/yujiboku
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H = 100, 135                                   # 表の面（26×35mm 相当）
BLUE, GREEN, RED, BLACK = "#1B3F8F", "#14744A", "#C41E2A", "#17191C"
FONT = "Tile"

def circ(cx, cy, r, col, ornate=False):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r*.95:.2f}" fill="none" stroke="{col}" stroke-width="{r*.26:.2f}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r*.54:.2f}" fill="none" stroke="{col}" stroke-width="{r*.13:.2f}"/>'
    n = 8
    for k in range(n):
        a = 2 * math.pi * k / n
        s += f'<circle cx="{cx + r*.72*math.cos(a):.2f}" cy="{cy + r*.72*math.sin(a):.2f}" r="{r*.09:.2f}" fill="{col}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r*.26:.2f}" fill="{col}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r*.1:.2f}" fill="#FFFDF6"/>'
    return s

def pin1():
    cx, cy = 50, 67.5; s = ""
    s += f'<circle cx="{cx}" cy="{cy}" r="40" fill="none" stroke="{GREEN}" stroke-width="5"/>'
    for k in range(16):
        a = 2 * math.pi * k / 16
        s += f'<ellipse cx="{cx+33*math.cos(a):.2f}" cy="{cy+33*math.sin(a):.2f}" rx="4.2" ry="2.2" transform="rotate({math.degrees(a):.1f} {cx+33*math.cos(a):.2f} {cy+33*math.sin(a):.2f})" fill="{BLUE}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="26" fill="none" stroke="{RED}" stroke-width="3.2"/>'
    for k in range(12):
        a = 2 * math.pi * (k + .5) / 12
        s += f'<circle cx="{cx+20*math.cos(a):.2f}" cy="{cy+20*math.sin(a):.2f}" r="2.3" fill="{GREEN}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="14" fill="{RED}"/><circle cx="{cx}" cy="{cy}" r="9" fill="none" stroke="#FFFDF6" stroke-width="1.6"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="4" fill="#FFFDF6"/>'
    return s

PIN = {  # (x, y, 色) 半径
    2: (22, [(50, 35, GREEN), (50, 100, BLUE)]),
    3: (17.5, [(24, 25, BLUE), (50, 67.5, RED), (76, 110, GREEN)]),
    4: (20, [(27, 37, BLUE), (73, 37, GREEN), (27, 98, GREEN), (73, 98, BLUE)]),
    5: (17, [(24, 25, BLUE), (76, 25, GREEN), (50, 67.5, RED), (24, 110, GREEN), (76, 110, BLUE)]),
    6: (16.5, [(28, 22, GREEN), (72, 22, GREEN), (28, 70, RED), (72, 70, RED), (28, 113, RED), (72, 113, RED)]),
    7: (13.5, [(17, 16, GREEN), (50, 28, GREEN), (83, 40, GREEN), (28, 76, RED), (72, 76, RED), (28, 114, RED), (72, 114, RED)]),
    8: (15.5, [(x, y, BLUE) for y in (18, 51, 84, 117) for x in (28, 72)]),
    9: (14.5, [(x, y, c) for y, c in ((21, BLUE), (67.5, RED), (114, GREEN)) for x in (18, 50, 82)]),
}

def stick(cx, cy, h, col, w=14):
    """竹の棒（節が3つ）。中心 cx,cy・長さ h"""
    t, b = cy - h / 2, cy + h / 2
    s = f'<rect x="{cx-w/2:.2f}" y="{t:.2f}" width="{w}" height="{h:.2f}" rx="{w*.45:.2f}" fill="{col}"/>'
    s += f'<rect x="{cx-w*.09:.2f}" y="{t+3:.2f}" width="{w*.18:.2f}" height="{h-6:.2f}" rx="1" fill="#FFFDF6"/>'
    for yy in (t + h * .5,):
        s += f'<rect x="{cx-w/2-.8:.2f}" y="{yy-1.6:.2f}" width="{w+1.6:.2f}" height="3.2" rx="1.4" fill="{col}"/>'
    for yy in (t + 1.4, b - 1.4):
        s += f'<rect x="{cx-w/2-.6:.2f}" y="{yy-1.4:.2f}" width="{w+1.2:.2f}" height="2.8" rx="1.3" fill="{col}"/>'
    return s

def sou(n, red=False):
    G, R_, B_ = (RED, RED, RED) if red else (GREEN, RED, BLUE)
    L = []
    if n == 2: L = [(50, 36, 56, G), (50, 99, 56, B_)]
    if n == 3: L = [(50, 36, 56, G), (30, 99, 56, B_), (70, 99, 56, B_)]
    if n == 4: L = [(28, 36, 56, G), (72, 36, 56, B_), (28, 99, 56, B_), (72, 99, 56, G)]
    if n == 5: L = [(20, 36, 56, G), (80, 36, 56, B_), (50, 67.5, 56, R_), (20, 99, 56, B_), (80, 99, 56, G)]
    if n == 6: L = [(x, y, 56, G if y < 60 else B_) for y in (36, 99) for x in (20, 50, 80)]
    if n == 7: L = [(50, 20, 32, R_)] + [(x, y, 38, G if y < 80 else B_) for y in (63, 109) for x in (20, 50, 80)]
    if n == 9: L = [(x, y, 38, R_ if x == 50 else (G if y != 67.5 else B_)) for y in (23, 67.5, 112) for x in (18, 50, 82)]
    s = "".join(stick(x, y, h, c) for x, y, h, c in L)
    if n == 8:
        for top in (True, False):
            cy = 36 if top else 99; c = G if top else B_
            for x in (11, 89): s += stick(x, cy, 56, c, 12)
            for x, a in ((37, 1), (63, -1)):
                ang = 18 * a * (1 if top else -1)
                s += f'<g transform="rotate({ang} {x} {cy})">{stick(x, cy, 58, c, 12)}</g>'
    return s

def bird():
    """1索: 枝にとまる鳥（オリジナルの形）"""
    g, r, b = GREEN, RED, BLUE
    return f'''
    <path d="M18 112 C34 104 52 104 84 108" stroke="#6B4A2A" stroke-width="3" fill="none" stroke-linecap="round"/>
    <path d="M34 106 C30 96 26 88 22 74 C33 84 41 92 46 104 Z" fill="{g}"/>
    <path d="M42 104 C42 92 44 80 49 66 C53 82 54 93 52 104 Z" fill="{b}"/>
    <path d="M50 104 C56 94 62 86 74 76 C70 90 64 98 58 106 Z" fill="{g}"/>
    <ellipse cx="52" cy="62" rx="15" ry="20" fill="{g}"/>
    <path d="M44 56 C50 70 58 74 66 70 C62 80 50 82 44 70 Z" fill="{b}"/>
    <circle cx="55" cy="34" r="10.5" fill="{g}"/>
    <path d="M64 33 L76 36 L64 39 Z" fill="{r}"/>
    <circle cx="58" cy="32" r="2.6" fill="#FFFDF6"/><circle cx="58.6" cy="32" r="1.3" fill="{BLACK}"/>
    <path d="M50 24 C47 16 49 11 54 9 C53 15 55 19 57 24 Z" fill="{r}"/>
    <path d="M45 48 C40 44 39 50 44 54" stroke="{r}" stroke-width="2.4" fill="none" stroke-linecap="round"/>
    <path d="M47 100 L45 110 M55 100 L57 110" stroke="{r}" stroke-width="2.4" stroke-linecap="round"/>'''

KAN = "一二三四伍六七八九"
def text(ch, x, y, size, col, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{col}" stroke="{col}" stroke-width="{size*.03:.2f}" stroke-linejoin="round" text-anchor="middle" dominant-baseline="central" {extra}>{ch}</text>'

def face(code):
    s, n = code[0], code[1]; red = code.endswith("r"); n = int(n) if n.isdigit() else 0
    if s == "m":
        return text(KAN[n-1], 50, 35, 58, RED if red else BLACK) + text("萬", 50, 97, 64, RED)
    if s == "p":
        if n == 1: return pin1()
        rr, L = PIN[n]
        return "".join(circ(x, y, rr, RED if red else c) for x, y, c in L)
    if s == "s":
        return bird() if n == 1 else sou(n, red)
    if s == "z":
        if n == 5: return ""
        ch, col = "東南西北白發中"[n-1], (BLACK if n <= 4 else (GREEN if n == 6 else RED))
        return text(ch, 50, 67.5, 92, col)
    return ""

codes = sys.argv[2:] or [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)] + ["m5r", "p5r", "s5r"]
font_file = os.environ.get("TILE_FONT", "YujiBoku-Regular.ttf")
css = f"@font-face{{font-family:{FONT};src:url({font_file})}} body{{margin:0}}"
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={"width": 600, "height": 800}, device_scale_factor=1)
    for c in codes:
        body = face(c)
        for kind, bg, flt in (("", "#FFFDF6", ""), ("_h", "#FFFFFF", "filter:brightness(0)")):
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="500" height="675" style="display:block;background:{bg}"><g style="{flt}">{body}</g></svg>'
            hp = os.path.join(FD, "_t.html"); open(hp, "w").write(f'<meta charset="utf-8"><style>{css}</style>{svg}')
            pg.goto("file://" + hp); pg.evaluate("document.fonts.ready.then(()=>document.fonts.check('40px Tile'))")
            pg.wait_for_timeout(30)
            pg.locator("svg").screenshot(path=os.path.join(OUT, c + kind + ".png"))
    br.close()
print("ok", len(codes))

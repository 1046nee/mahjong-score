# -*- coding: utf-8 -*-
"""牌の表の絵（色の絵 <code>.png ＋ 彫りの形 <code>_h.png）を、牌のフォント GL-MahjongTile から作る。
  <bpyの入ったpython> glface.py <GL-MahjongTile.ttf> <out> [codes...]
GL-MahjongTile（(C) Gutenberg Labo・自由に使ってよい・商用可・改変可。http://gutenberg.osdn.jp/）は1色なので、
牌の枠を取りのぞき、形の場所で色を分ける（萬＝赤・中＝赤・赤の筒子／索子の場所＝赤・ほかは黒）。2026-12-04 ユーザーがこのフォントを渡した"""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from playwright.sync_api import sync_playwright

FONT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
INK, RED, BG = "#141517", "#C2232B", "#FFFFFF"           # 見本の写真の色（黒・赤）。地は白（3Dでは象牙の色に置きかわる）
KEY = {**{f"z{i}": str(i) for i in range(1, 8)},
       **{f"m{i+1}": k for i, k in enumerate("qwertyuio")},
       **{f"s{i+1}": k for i, k in enumerate("asdfghjkl")},
       **{f"p{i+1}": k for i, k in enumerate("zxcvbnm,.")}}
for s in "mps": KEY[f"{s}5r"] = KEY[f"{s}5"]

f = TTFont(FONT); gs = f.getGlyphSet(); cmap = f.getBestCmap()

def contours(ch):
    """字の形を、輪郭ごとに分ける（[(SVGのpath, (x0,y0,x1,y1))]）"""
    rp = RecordingPen(); gs[cmap[ord(ch)]].draw(rp)
    out, cur = [], []
    for op, args in rp.value:
        cur.append((op, args))
        if op in ("closePath", "endPath"):
            sp = SVGPathPen(gs); bp = BoundsPen(gs)
            for o, a in cur: getattr(sp, o)(*a); getattr(bp, o)(*a)
            if bp.bounds: out.append((sp.getCommands(), bp.bounds))
            cur = []
    return out

# 赤くする所（枠の内側を 0〜1 とした場所。y は下向き）。見本の写真の色: 字と輪と竹は黒、萬・中・赤の輪と竹は赤
def red_regions(code):
    s, n = code[0], int(code[1]) if code[1].isdigit() else 0
    if code.endswith("r") or code == "z7": return [("rect", 0, 0, 1, 1)]
    if s == "m": return [("rect", 0, .44, 1, 1)]
    if s == "p":
        return {1: [("circle", .5, .5, .2)], 3: [("circle", .5, .5, .17)], 5: [("circle", .5, .5, .17)],
                6: [("rect", 0, .36, 1, 1)], 7: [("rect", 0, .49, 1, 1)], 9: [("rect", 0, .36, 1, .64)]}.get(n, [])
    if s == "s":
        return {1: [("rect", 0, .86, 1, 1)], 5: [("rect", .37, .3, .63, .7)], 7: [("rect", 0, 0, 1, .3)],
                9: [("rect", .37, 0, .63, 1)]}.get(n, [])
    return []

def svg_for(code, mask=False):
    cs = contours(KEY[code])
    area = lambda b: (b[2] - b[0]) * (b[3] - b[1])
    cs.sort(key=lambda c: -area(c[1]))
    outer = cs[0][1]; frame = [c for c in cs if area(c[1]) > area(outer) * .8]
    x0, y0, x1, y1 = min((c[1] for c in frame), key=area)               # 枠の内側
    body = " ".join(d for d, b in cs if area(b) <= area(outer) * .8)
    w, h = x1 - x0, y1 - y0
    vw, vh = 100, 135; m = 5                                             # 表の面（26×35mm）に余白をとって入れる
    sc = min((vw - 2 * m) / w, (vh - 2 * m) / h)
    bx, by = (vw - w * sc) / 2, (vh - h * sc) / 2; bw, bh = w * sc, h * sc
    g = f'transform="translate({bx - x0 * sc:.3f} {by + y1 * sc:.3f}) scale({sc:.5f} {-sc:.5f})"'
    clip = ""
    for r in red_regions(code):
        if r[0] == "rect": clip += f'<rect x="{bx + r[1] * bw:.2f}" y="{by + r[2] * bh:.2f}" width="{(r[3] - r[1]) * bw:.2f}" height="{(r[4] - r[2]) * bh:.2f}"/>'
        else: clip += f'<circle cx="{bx + r[1] * bw:.2f}" cy="{by + r[2] * bh:.2f}" r="{r[3] * bw:.2f}"/>'
    col = "#000" if mask else INK
    out = f'<path {g} d="{body}" fill="{col}"/>'
    if clip and not mask: out += f'<clipPath id="r">{clip}</clipPath><g clip-path="url(#r)"><path {g} d="{body}" fill="{RED}"/></g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" width="600" height="810" style="display:block;background:{"#fff" if mask else BG}">{out}</svg>')

codes = sys.argv[3:] or [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)] + ["m5r", "p5r", "s5r"]
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={"width": 800, "height": 1000})
    for c in codes:
        for kind, mask in (("", False), ("_h", True)):
            if c == "z5":
                svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 135" width="600" height="810" style="display:block;background:{"#fff" if mask else BG}"></svg>'
            else:
                svg = svg_for(c, mask)
            pg.set_content(svg); pg.locator("svg").screenshot(path=os.path.join(OUT, c + kind + ".png"))
    br.close()
print("ok", len(codes))

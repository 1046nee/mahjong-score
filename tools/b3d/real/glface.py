# -*- coding: utf-8 -*-
"""牌の表の絵（色の絵 <code>.png ＋ 彫りの形 <code>_h.png）を、牌のフォント GL-MahjongTile から作る。
  <bpyの入ったpython> glface.py <GL-MahjongTile.ttf> <out> [--ref <小さい牌の絵のフォルダ>] [codes...]
・形の細かさは GL-MahjongTile（(C) Gutenberg Labo・自由に使ってよい・商用可・改変可。http://gutenberg.osdn.jp/）から（2026-12-04 ユーザーが渡した）
・絵の大きさと場所は、--ref の小さい牌の絵（30×40。ユーザーが渡した u_real_mdl）に合わせる（ユーザーの指定「イラストの大きさは
  こっちの方が近い。細かさに加えて、各デザインのサイズ感や位置関係を反映」）。黒い所と赤い所を別々に測って合わせる
  （萬子の数字と萬・六筒の上と下など）。輪や字がゆがまないよう、縦横の倍率の差はスートごとに上限を決める
・フォントは1色なので、牌の枠を取りのぞき、赤い所を場所で切り出して色をつける"""
import os, sys, io, re, math
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np

args = sys.argv[1:]
REF = None
if "--ref" in args: k = args.index("--ref"); REF = args[k + 1]; del args[k:k + 2]
FONT, OUT = args[0], args[1]; os.makedirs(OUT, exist_ok=True)
INK, RED, GRAY, BG = "#121314", "#8C2216", "#7D8187", "#FFFFFF"   # 本物の牌の写真の色: つやのある黒・れんが色の赤・筒子の中の灰色           # 見本の写真の色（黒・赤）。地は白（3Dでは象牙の色に置きかわる）
VW, VH = 100, 135                                        # 表の面（26×35mm）
KEY = {**{f"z{i}": str(i) for i in range(1, 8)},
       **{f"m{i+1}": k for i, k in enumerate("qwertyuio")},
       **{f"s{i+1}": k for i, k in enumerate("asdfghjkl")},
       **{f"p{i+1}": k for i, k in enumerate("zxcvbnm,.")}}
for s in "mps": KEY[f"{s}5r"] = KEY[f"{s}5"]
def ref_name(code):
    if code.endswith("r"): return code[0] + "e"
    return ("j" if code[0] == "z" else code[0]) + code[1]

f = TTFont(FONT); gs = f.getGlyphSet(); cmap = f.getBestCmap()

def glyph(ch):
    """枠を除いた字の形（SVG の path）と、枠の内側の大きさ。座標は枠の内側の左上が 0・y は下向き"""
    rp = RecordingPen(); gs[cmap[ord(ch)]].draw(rp)
    cs, cur = [], []
    for op, a in rp.value:
        cur.append((op, a))
        if op in ("closePath", "endPath"):
            sp = SVGPathPen(gs); bp = BoundsPen(gs)
            for o, aa in cur: getattr(sp, o)(*aa); getattr(bp, o)(*aa)
            if bp.bounds: cs.append((sp.getCommands(), bp.bounds))
            cur = []
    area = lambda b: (b[2] - b[0]) * (b[3] - b[1])
    big = max(area(b) for _, b in cs)
    frame = [b for _, b in cs if area(b) > big * .8]
    x0, y0, x1, y1 = min(frame, key=area)
    d = " ".join(p for p, b in cs if area(b) <= big * .8)
    BODY[d] = [(p, b) for p, b in cs if area(b) <= big * .8]
    return d, (x0, y1), (x1 - x0, y1 - y0)
BODY = {}

# 赤くする所（枠の内側を 0〜1。y は下向き）
def red_regions(code):
    s, n = code[0], int(code[1]) if code[1].isdigit() else 0
    if code.endswith("r") or code == "z7": return [("rect", 0, 0, 1, 1)]
    if s == "m": return [("rect", 0, .44, 1, 1)]
    if s == "p":
        return {1: [("circle", .5, .5, .2)], 3: [("circle", .5, .5, .17)], 5: [("circle", .5, .5, .17)],
                6: [("rect", 0, .36, 1, 1)], 7: [("rect", 0, .49, 1, 1)], 9: [("rect", 0, .36, 1, .64)]}.get(n, [])
    if s == "s":
        return {1: [("rect", 0, .86, 1, 1)], 5: [("rect", .37, .24, .63, .76)], 7: [("rect", 0, 0, 1, .3)],
                9: [("rect", .37, 0, .63, 1)]}.get(n, [])
    return []

def shapes(regs, w, h, fill):
    o = ""
    for r in regs:
        if r[0] == "rect": o += f'<rect x="{r[1]*w:.2f}" y="{r[2]*h:.2f}" width="{(r[3]-r[1])*w:.2f}" height="{(r[4]-r[2])*h:.2f}" fill="{fill}"/>'
        else: o += f'<circle cx="{r[1]*w:.2f}" cy="{r[2]*h:.2f}" r="{r[3]*w:.2f}" fill="{fill}"/>'
    return o

def groups(code):
    """別々に大きさを合わせるまとまり: ink（黒）と red（赤）。輪の中に赤がある牌・1色の牌は1つ"""
    regs = red_regions(code)
    # 筒子・索子は、フォントの並び（輪と輪・竹と竹の間隔）をそのまま使い、全体だけを合わせる（黒と赤を別々に合わせると間隔がそろわなかった）
    if code[0] == "m": return [("ink", "ink"), ("red", "red")]           # 萬子は赤5も、数字と萬に分けてほかの萬子とそろえる
    if not regs or code.endswith("r"): return [("all", None)]
    return [("ink", "ink"), ("red", "red")]

def layer(d, org, size, code, part, col_ink, col_red, mid):
    """1つのまとまりを、枠の内側の座標で描く（mask で黒の所・赤の所だけにする）"""
    (ox, oy), (w, h) = org, size
    path = f'<path transform="translate({-ox:.2f} {oy:.2f}) scale(1 -1)" d="{d}"/>'
    regs = red_regions(code)
    if code[0] == "m" and part in ("ink", "red"):
        # 萬子は、輪郭ごとに数字と萬を分ける（線で切ると、萬の上の先が黒い点になった）
        sel = [p_ for p_, b in BODY[d] if ((oy - (b[1] + b[3]) / 2) / h > .44) == (part == "red")]
        return f'<g fill="{col_red if (part == "red" or code.endswith("r")) else col_ink}"><path transform="translate({-ox:.2f} {oy:.2f}) scale(1 -1)" d="{" ".join(sel)}"/></g>'
    if part == "all":
        body = f'<g fill="{col_ink}">{path}</g>'
        if regs: body += f'<mask id="mr{mid}"><rect width="{w}" height="{h}" fill="#000"/>{shapes(regs, w, h, "#fff")}</mask><g fill="{col_red}" mask="url(#mr{mid})">{path}</g>'
        return body
    if part == "red":
        return f'<mask id="mr{mid}"><rect width="{w}" height="{h}" fill="#000"/>{shapes(regs, w, h, "#fff")}</mask><g fill="{col_red}" mask="url(#mr{mid})">{path}</g>'
    return f'<mask id="mi{mid}"><rect width="{w}" height="{h}" fill="#fff"/>{shapes(regs, w, h, "#000")}</mask><g fill="{col_ink}" mask="url(#mi{mid})">{path}</g>'

def png(pg, svg):
    pg.set_content(f'<body style="margin:0">{svg}</body>'); return Image.open(io.BytesIO(pg.locator("svg").screenshot()))

def bbox_of(img, test):
    a = np.array(img.convert("RGB")).astype(int); m = test(a)
    ys, xs = np.where(m)
    if not len(xs): return None
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

REDP = lambda a: (a[:, :, 0] > 70) & (a[:, :, 0] - np.maximum(a[:, :, 1], a[:, :, 2]) > 35)   # 小さい絵の赤は暗くにじんでいる
DARK = lambda a: ~REDP(a) & (a.max(2) < 140)
ANY = lambda a: a.min(2) < 170

def ref_boxes(code):
    """小さい牌の絵で、黒・赤・全体の絵の場所（表の面の座標 0〜VW, 0〜VH）"""
    im = Image.open(os.path.join(REF, ref_name(code) + ".png")).convert("RGB")
    a = np.array(im)[1:39, 1:29]                     # 縁を除いた表の面（28×38）
    fx, fy = VW / a.shape[1], VH / a.shape[0]
    # 黒と赤は、色ではなく場所で分ける（小さい絵の赤は暗くにじみ、萬の縁が黒に数えられて数字が大きくなりすぎた）
    H_, W_ = a.shape[:2]; yy, xx = np.mgrid[0:H_, 0:W_]; u, v = (xx + .5) / W_, (yy + .5) / H_
    inr = np.zeros((H_, W_), bool)
    for r in ([("rect", 0, .44, 1, 1)] if code[0] == "m" else red_regions(code)):
        inr |= ((u >= r[1]) & (u <= r[3]) & (v >= r[2]) & (v <= r[4])) if r[0] == "rect" else (((u - r[1]) ** 2 + ((v - r[2]) * H_ / W_) ** 2) <= r[3] ** 2)
    anyp = ANY(a); out = {}
    for k, m in (("ink", anyp & ~inr), ("red", anyp & inr), ("all", anyp)):
        ys, xs = np.where(m)
        if len(xs) > 3: out[k] = (xs.min() * fx, ys.min() * fy, (xs.max() + 1) * fx, (ys.max() + 1) * fy)
    return out

RATIO = {"p": 1.08, "m": 1.3, "s": 1.35, "z": 1.2}       # 縦横の倍率の差の上限（輪はほぼ同じ倍率）

# 本物の牌は角が丸いので、絵は思ったより内側に彫られている（2026-12-04 ユーザーの指摘）。絵全体を真ん中へ寄せる倍率
INSET = (.84, .86)                       # 本物の写真では、絵は表の面に広がっている（一度 .79・.81 まで縮めて戻した。2026-12-04）
Z_DOWN = 1.5
FACE_MM = (24.6, 33.2)   # この絵を貼る広さ（real3d.py の DW, DL と同じにする）
PIN_H_MM, PIN_W_MAX = 31.5, 23.5   # 筒子の絵の高さ・幅の上限（mm。本物の写真）
STROKE = 9          # 字の縁取りの太さ（フォントの単位。枠の幅は約520）
Z_SCALE = 1.07      # 字牌の字を少し大きく（本物の写真）
def finish(pg, code, body, mask):
    """絵のまとまりを表の面の真ん中に置き、内側へ寄せる。筒子・索子・萬子は絵の外形の真ん中、字牌は字の重心（墨の多い所）を真ん中にする"""
    M_ = 40                                                           # 測るときは まわりを広くとる（大きな絵が切れて、小さく測っていた）
    im = png(pg, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-M_} {-M_} {VW + 2*M_} {VH + 2*M_}" width="{(VW+2*M_)*6}" height="{(VH+2*M_)*6}" style="display:block;background:#fff">{body.replace(INK, "#000").replace(RED, "#000")}</svg>')
    a = np.array(im.convert("L")) < 128; ys, xs = np.where(a); xs = xs - M_ * 6; ys = ys - M_ * 6
    if code[0] == "z": ax, ay = xs.mean() / 6, (ys.min() + ys.max() + 1) / 12 - Z_DOWN / INSET[1]   # 横は字の重心、縦は外形の真ん中から少し下げる（重心だと 中 の長い縦線で下がりすぎた）
    elif code[0] == "m": ax, ay = VW / 2, VH / 2                       # 萬子は even_out でそろえた場所のまま
    else: ax, ay = (xs.min() + xs.max() + 1) / 12, (ys.min() + ys.max() + 1) / 12
    cx, cy = VW / 2, VH / 2
    sx, sy = INSET
    if code[0] == "p" and code[:2] != "p1":
        # 筒子は、輪の並びの高さを本物の写真に合わせる（表の面 35mm の約9割＝31.5mm。幅は 23.5mm まで）。縦横同じ倍率
        hu = (ys.max() - ys.min() + 1) / 6; wu = (xs.max() - xs.min() + 1) / 6
        k = min(PIN_H_MM / (hu * FACE_MM[1] / VH), PIN_W_MAX / (wu * FACE_MM[0] / VW))
        sx = sy = k
    g = f'<g transform="translate({cx} {cy}) scale({sx} {sy}) translate({-ax:.3f} {-ay:.3f})">{body}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="600" height="810" style="display:block;background:{"#fff" if mask else BG}">{g}</svg>'

# 筒子の並び（表の面の真ん中が 0・面の幅100×高さ135 の座標）。本物の牌は輪が大きく、輪と輪の間がせまい（2026-12-04 ユーザーの指摘
#   「筒子の丸の半径と距離感があってない。近づけるか径を大きくして、満な感じに」）。輪の絵は二筒の輪1つを はんこ にして置く
PIN_LAYOUT = {   # 半径, [(x, y, 赤)]。輪どうしは くっつくか ほんの少し重なる（間隔＝半径の約1.95倍）。4つ並ぶ所は真ん中に小さなひし形のすき間
    # ユーザーが撮った本物の牌の写真に合わせた（2026-12-04）。二〜五筒は小さい牌の絵との重なりで決めた値
    2: (33.5, [(0.0, -39.1, 0), (0.0, 39.1, 0)]),
    3: (24.0, [(-29.0, -46.7, 0), (0.0, 0.0, 1), (29.0, 46.7, 0)]),
    4: (25.5, [(-27.8, -47.0, 0), (27.8, -47.0, 0), (-27.8, 47.0, 0), (27.8, 47.0, 0)]),
    5: (24.7, [(-26.9, -46.4, 0), (26.9, -46.4, 0), (0.0, 0.0, 1), (-26.9, 46.4, 0), (26.9, 46.4, 0)]),
    6: (19.0, [(-18.6, -47.0, 0), (18.6, -47.0, 0), (-18.6, 4.5, 1), (18.6, 4.5, 1), (-18.6, 41.7, 1), (18.6, 41.7, 1)]),
    7: (17.9, [(-31.4, -51.5, 0), (0.0, -37.0, 0), (31.4, -22.4, 0), (-17.7, 10.1, 1), (17.7, 10.1, 1), (-17.7, 45.4, 1), (17.7, 45.4, 1)]),
    8: (16.8, [(-16.6, -49.7, 0), (16.6, -49.7, 0), (-16.6, -16.6, 0), (16.6, -16.6, 0), (-16.6, 16.6, 0), (16.6, 16.6, 0), (-16.6, 49.7, 0), (16.6, 49.7, 0)]),
    9: (17.3, [(-34.1, -46.2, 0), (0.0, -46.2, 0), (34.1, -46.2, 0), (-34.1, 0.0, 1), (0.0, 0.0, 1), (34.1, 0.0, 1), (-34.1, 46.2, 0), (0.0, 46.2, 0), (34.1, 46.2, 0)]),
}
PIN_R = 1.0      # 本物の写真どおり、輪はくっつくか少し重なる（2026-12-04 ユーザーの指摘「丸が重なっていない部分が多い」）
PIN_IN = 108 / 131         # 外の黒い輪の内側の半径（二筒の輪の形から）
PIN_GRAY_D, PIN_GRAY_L, PIN_RED_D, PIN_RED_L = "#26292E", "#9CA1A8", "#5E1C19", "#C99896"   # 輪の中の色（写真: 黒の筒子＝暗い地に灰色の模様、赤の筒子＝暗い赤の地に赤みのある明るい模様）
_stamp = None
def pin_stamp():
    """二筒の上の輪の形（半径1・中心0の座標にした path）"""
    global _stamp
    if _stamp: return _stamp
    rp = RecordingPen(); gs[cmap[ord(KEY["p2"])]].draw(rp)
    cs, cur = [], []
    for op, a_ in rp.value:
        cur.append((op, a_))
        if op in ("closePath", "endPath"):
            sp = SVGPathPen(gs); bp = BoundsPen(gs)
            for o, aa in cur: getattr(sp, o)(*aa); getattr(bp, o)(*aa)
            if bp.bounds: cs.append((sp.getCommands(), bp.bounds))
            cur = []
    area = lambda b: (b[2] - b[0]) * (b[3] - b[1]); big = max(area(b) for _, b in cs)
    body = [(p_, b) for p_, b in cs if area(b) <= big * .8]
    ymid = (min(b[1] for _, b in body) + max(b[3] for _, b in body)) / 2
    top = [(p_, b) for p_, b in body if (b[1] + b[3]) / 2 > ymid]
    x0 = min(b[0] for _, b in top); x1 = max(b[2] for _, b in top); y0 = min(b[1] for _, b in top); y1 = max(b[3] for _, b in top)
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2
    _stamp = (" ".join(p_ for p_, _ in top), cx, cy, r); return _stamp

# 筒子の輪の中の模様（ユーザーが撮った本物の牌の写真からなぞった。2026-12-04）: 外の太い黒の輪 → すぐ内側に細い明るい輪 →
#   暗い地に、輪の向きに沿って長い角の丸い穴が5つ（上に横長の1つ、左右の少し上に1つずつ、下の左右に1つずつ。上下で形が違う）→ 真ん中に明るい小さな輪と暗い点
#   (角度［上が90°］, 中心からの距離, 長さ, 太さ)。長さ・太さ・距離は輪の半径に対する割合
PIN_SLOTS = [(90 + 72 * k, .46, .42, .22) for k in range(5)]   # 正五角形の並び: 72°ごとに同じ形の穴が5つ（2026-12-04 ユーザーの指摘「5角形みたいな対称系」）
def pin_circle(X, Y, R, red, mask):
    """輪1つの中（外の黒い輪は pins_body が先に全部描く）"""
    K = "#000"
    if mask: dark = lite = K
    else: dark, lite = (PIN_RED_D, PIN_RED_L) if red else (PIN_GRAY_D, PIN_GRAY_L)
    o = f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="{R*.77:.2f}" fill="none" stroke="{lite}" stroke-width="{R*.05:.2f}"/>'
    o += f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="{R*.745:.2f}" fill="{dark}"/>'
    for ang, dist, ln, th in PIN_SLOTS:
        rad = math.radians(ang); px, py = X + R * dist * math.cos(rad), Y - R * dist * math.sin(rad)
        rot = 90 - ang                                  # 輪の向き（接線）に沿って長くする
        o += (f'<rect x="{px - R*ln/2:.2f}" y="{py - R*th/2:.2f}" width="{R*ln:.2f}" height="{R*th:.2f}" rx="{R*th/2:.2f}" '
              f'transform="rotate({rot} {px:.2f} {py:.2f})" fill="{lite}"/>')
    o += f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="{R*.19:.2f}" fill="{lite}"/>'
    o += f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="{R*.12:.2f}" fill="{dark}"/>'
    return o

def pins_body(code, mask):
    """筒子: 輪を1つずつ描く。重なる所は、あとの輪が前の輪の上に乗る（本物の写真の七筒など）"""
    n = int(code[1]); allred = code.endswith("r")
    rr, L = PIN_LAYOUT[n]
    # 先に全部の黒い外の輪を描き、あとで中を描く。重なった所は黒い輪が一つにつながる（ユーザーが撮った写真の七筒・八筒）
    ink = "#000" if mask else INK
    o = "".join(f'<circle cx="{VW/2 + x:.2f}" cy="{VH/2 + y:.2f}" r="{rr*PIN_R:.2f}" fill="{ink}"/>' for x, y, _ in L)
    return o + "".join(pin_circle(VW / 2 + x, VH / 2 + y, rr * PIN_R, red or allred, mask) for x, y, red in L)

def fit(sb, tb, code):
    sx0, sy0, sx1, sy1 = sb
    kx, ky = (tb[2] - tb[0]) / (sx1 - sx0), (tb[3] - tb[1]) / (sy1 - sy0)
    k = (kx * ky) ** .5; r = RATIO[code[0]] ** .5
    return [min(max(kx, k / r), k * r), min(max(ky, k / r), k * r), (tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2]

def plan(pg, code):
    """絵の置き方: [(まとまり, 元の外形, x倍率, y倍率, 置く中心x, 置く中心y)]"""
    d, org, (w, h) = glyph(KEY[code]); S = 600 / w
    refb = ref_boxes(code) if REF else {}
    def src(part):
        im = png(pg, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w*S:.0f}" height="{h*S:.0f}" style="display:block;background:#fff">{layer(d, org, (w, h), code, part, "#000", "#000", "m")}</svg>')
        b = bbox_of(im, lambda a: a.min(2) < 128); return tuple(v / S for v in b) if b else None
    parts = [p_ for p_, _ in groups(code)]
    if any(refb.get(p_) is None for p_ in parts): parts = ["all"]      # 見本でその色が見つからない時は、全体を1つで合わせる
    items = []
    for p_ in parts:
        sb = src(p_)
        if sb: items.append([p_, sb] + fit(sb, refb.get(p_) or (5, 5, VW - 5, VH - 5), code))
    return d, org, (w, h), items

def even_out(plans):
    """同じ種類の牌どうしで、大きさと場所をそろえる（2026-12-04 ユーザーの指摘「同じカテゴリーの牌と比べて違和感がないか」）
    萬子: 萬は9枚とも同じ大きさ・同じ場所。数字は同じ倍率で、上の段の同じ高さ。字牌・索子: 同じ倍率（場所は finish で真ん中）"""
    med = lambda v: float(np.median(v))
    cats = {"m": [c for c in plans if c[0] == "m"], "z": [c for c in plans if c[0] == "z"],
            "s": [c for c in plans if c[0] == "s" and c[:2] != "s1"]}
    for cat, cs in cats.items():
        if not cs: continue
        byp = {}
        for c in cs:
            for it in plans[c][3]: byp.setdefault(it[0], []).append(it)
        for p_, its in byp.items():
            kx, ky = med([i[2] for i in its]), med([i[3] for i in its])
            if cat == "m":
                k = (kx * ky) ** .5 if p_ == "ink" else None
                cx, cy = VW / 2, med([i[5] for i in its])
                for i in its:
                    i[2], i[3] = (k, k) if k else (kx, ky)
                    i[4], i[5] = cx, cy
            else:
                f_ = Z_SCALE if cat == "z" else 1.0
                for i in its: i[2], i[3] = kx * f_, ky * f_

PLANS = {}
def compose(pg, code, mask=False):
    if code[0] == "p" and code[:2] != "p1": return finish(pg, code, pins_body(code, mask), mask)
    if code == "z5": return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="600" height="810" style="display:block;background:{"#fff" if mask else BG}"></svg>'
    d, org, (w, h), items = PLANS.get(code) or plan(pg, code)
    ci, cr = ("#000", "#000") if mask else (INK, RED)
    body = ""
    for gi, (part, sb, kx, ky, tcx, tcy) in enumerate(items):
        scx, scy = (sb[0] + sb[2]) / 2, (sb[1] + sb[3]) / 2
        lay = layer(d, org, (w, h), code, part, ci, cr, f"g{gi}")
        if code[0] in "mz":                                # 本物の牌の字は線が太い（2026-12-04 写真）。同じ色の縁取りで太くする
            lay = re.sub(r'<g fill="(#[0-9A-Fa-f]+)"', lambda m_: f'<g fill="{m_.group(1)}" stroke="{m_.group(1)}" stroke-width="{STROKE}" stroke-linejoin="round"', lay)
        body += f'<g transform="translate({tcx - scx*kx:.3f} {tcy - scy*ky:.3f}) scale({kx:.5f} {ky:.5f})">{lay}</g>'
    return finish(pg, code, body, mask)

codes = args[2:] or [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)] + ["m5r", "p5r", "s5r"]

def hexrgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)])

def paint(img, code):
    """色の絵を仕上げる。筒子は 外の輪＝黒・中＝灰色（赤の筒子は中が暗い赤）。本物の牌の写真と同じ（2026-12-04）"""
    a = np.array(img.convert("RGB")).astype(int)
    if code[0] != "p" or code == "p1" or True: return img     # 筒子の中の色は pins_body で塗る
    from scipy import ndimage
    ink = a.min(2) < 200
    redp = (a[:, :, 0] - a[:, :, 1]) > 60
    sil = ndimage.binary_fill_holes(ink)
    dist = ndimage.distance_transform_edt(sil)
    rad = np.percentile(dist[sil], 99.5)                     # 輪の半径のめやす
    ring = dist < rad * .2
    out = a.copy()
    inner = ink & ~ring
    out[inner & ~redp] = hexrgb(GRAY); out[inner & redp] = hexrgb(RED)
    out[ink & ring] = hexrgb(INK)
    return Image.fromarray(out.astype(np.uint8))

with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1400, "height": 1400})
    allc = [f"{s_}{n}" for s_ in "ms" for n in range(1, 10)] + [f"z{n}" for n in (1, 2, 3, 4, 6, 7)] + ["m5r", "s5r"]
    for c in allc: PLANS[c] = plan(pg, c)             # そろえるため、同じ種類の全部の牌を先に測る
    even_out(PLANS)
    for c in codes:
        for kind, mask in (("", False), ("_h", True)):
            im = png(pg, compose(pg, c, mask))
            if not mask: im = paint(im, c)
            im.save(os.path.join(OUT, c + kind + ".png"))
    br.close()
print("ok", len(codes))

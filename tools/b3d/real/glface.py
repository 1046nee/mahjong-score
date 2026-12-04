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
        return {1: [("rect", .3, .79, .7, 1)], 5: [("rect", .37, .24, .63, .76)], 7: [("rect", 0, 0, 1, .3)],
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
    if not regs or code.endswith("r") or code == "s1": return [("all", None)]   # 一索は足だけ別に合わせると位置がずれる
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
        if code == "s1":                                   # 一索の上の尾羽（目玉の輪のある扇）は茶色（本物の写真）
            br = col_ink if col_ink == "#000" else S1_BROWN
            body += f'<mask id="mb{mid}"><rect width="{w}" height="{h}" fill="#000"/>{shapes([("circle", .5, .3, .4)], w, h, "#fff")}</mask><g fill="{br}" mask="url(#mb{mid})">{path}</g>'
        if regs: body += f'<mask id="mr{mid}"><rect width="{w}" height="{h}" fill="#000"/>{shapes(regs, w, h, "#fff")}</mask><g fill="{col_red}" mask="url(#mr{mid})">{path}</g>'
        return body
    if part == "red":
        return f'<mask id="mr{mid}"><rect width="{w}" height="{h}" fill="#000"/>{shapes(regs, w, h, "#fff")}</mask><g fill="{col_red}" mask="url(#mr{mid})">{path}</g>'
    out_ = f'<mask id="mi{mid}"><rect width="{w}" height="{h}" fill="#fff"/>{shapes(regs, w, h, "#000")}</mask><g fill="{col_ink}" mask="url(#mi{mid})">{path}</g>'
    if code == "s1" and col_ink != "#000":                 # 一索の上の尾羽（目玉の輪のある扇）は茶色（本物の写真）
        out_ += f'<mask id="mb{mid}"><rect width="{w}" height="{h}" fill="#000"/>{shapes([("circle", .5, .3, .4)], w, h, "#fff")}</mask><g fill="{S1_BROWN}" mask="url(#mb{mid})">{path}</g>'
    return out_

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
PIN_H_MM, PIN_W_MAX = 29.0, 21.6   # 萬子と大きさをそろえるため少し縮めた（2026-12-04 ユーザーの指摘）
S1_BROWN = "#6B2A17"   # 一索の尾羽の茶色（写真）
SOU_GRN = "#14382A"   # 索子の竹の色（本物の写真: 黒に近い深い緑）
SOU_H_MM, SOU_W_MAX = 30.0, 22.0   # 索子の絵の高さ・幅の上限（mm。本物の写真で、竹は筒子とほぼ同じ高さまで並ぶ）   # 筒子の絵の高さ・幅の上限（mm。本物の写真）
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
    if code == "p1" or code[:2] == "p1":
        sx = sy = 1.0                                              # 一筒は直径 20mm で描いてある
    elif code[:2] == "s1":
        hu = (ys.max() - ys.min() + 1) / 6; sx = sy = 28.0 / (hu * FACE_MM[1] / VH)
    elif code[0] == "s":
        sx = sy = 1.0                                              # 索子は写真で測った mm で描いてある
    elif code[0] in "ps":
        # 筒子・索子は、絵の高さを本物の写真に合わせてそろえる（筒子 31.5mm・索子 30mm）。幅は上限まで。縦横同じ倍率
        hu = (ys.max() - ys.min() + 1) / 6; wu = (xs.max() - xs.min() + 1) / 6
        Hm, Wm = (PIN_H_MM, PIN_W_MAX) if code[0] == "p" else (SOU_H_MM, SOU_W_MAX)
        sx = sy = min(Hm / (hu * FACE_MM[1] / VH), Wm / (wu * FACE_MM[0] / VW))
    elif code[:2] == "s1":                                         # 一索は、写真で高さ約26.5mm
        hu = (ys.max() - ys.min() + 1) / 6; sx = sy = 26.5 / (hu * FACE_MM[1] / VH)
    g = f'<g transform="translate({cx} {cy}) scale({sx} {sy}) translate({-ax:.3f} {-ay:.3f})">{body}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="600" height="810" style="display:block;background:{"#fff" if mask else BG}">{g}</svg>'

# 筒子の並び（表の面の真ん中が 0・面の幅100×高さ135 の座標）。本物の牌は輪が大きく、輪と輪の間がせまい（2026-12-04 ユーザーの指摘
#   「筒子の丸の半径と距離感があってない。近づけるか径を大きくして、満な感じに」）。輪の絵は二筒の輪1つを はんこ にして置く
PIN_LAYOUT = {   # 半径（絵の単位）, [(x, y, 赤)]。輪どうしは くっつくか ほんの少し重なる（間隔＝半径の約1.95倍）。4つ並ぶ所は真ん中に小さなひし形のすき間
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
U = 100 / 24.6           # 1mm あたりの絵の単位（絵の広さ 100×135 ＝ 24.6×33.2mm）
PIN_R = 1.0      # 本物の写真どおり、輪はくっつくか少し重なる（2026-12-04 ユーザーの指摘「丸が重なっていない部分が多い」）
PIN_IN = 108 / 131         # 外の黒い輪の内側の半径（二筒の輪の形から）
PIN_GRAY_D, PIN_GRAY_L, PIN_RED_D, PIN_RED_L = "#26292E", "#FFFFFF", "#5E1C19", "#F3D2CD"   # 明るい所は彫らない（出っ張る）。黒の筒子は牌の地の白、赤の筒子は少し赤みのある白（本物の写真）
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
    """輪1つの中（外の黒い輪は pins_body が先に全部描く）: 細い明るい輪 → 暗い地 → 輪に沿って曲がった5つの穴（正五角形の並び）→ 真ん中の明るい小さな輪と暗い点"""
    K = "#000"
    if mask: dark, lite = K, "#fff"                         # 明るい所は彫らない（出っ張って見える。本物の写真）
    else: dark, lite = (PIN_RED_D, PIN_RED_L) if red else (PIN_GRAY_D, PIN_GRAY_L)
    o = f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="{R*.77:.2f}" fill="none" stroke="{lite}" stroke-width="{R*.05:.2f}"/>'
    o += f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="{R*.745:.2f}" fill="{dark}"/>'
    rm, th, half = R * PIN_ARC_R, R * PIN_ARC_T, math.radians(PIN_ARC_SPAN / 2)
    for k_ in range(5):
        a = math.radians(90 + 72 * k_)
        x1, y1 = X + rm * math.cos(a + half), Y - rm * math.sin(a + half)
        x2, y2 = X + rm * math.cos(a - half), Y - rm * math.sin(a - half)
        o += f'<path d="M{x1:.2f} {y1:.2f} A{rm:.2f} {rm:.2f} 0 0 1 {x2:.2f} {y2:.2f}" fill="none" stroke="{lite}" stroke-width="{th:.2f}" stroke-linecap="round"/>'
    o += f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="{R*.19:.2f}" fill="{lite}"/>'
    o += f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="{R*.12:.2f}" fill="{dark}"/>'
    return o

PIN_ARC_R, PIN_ARC_T, PIN_ARC_SPAN = .47, .21, 24     # 穴は短い（2026-12-04 ユーザーの指摘「5つの棒はそこまで長くない」）     # 穴の弧: 中心からの距離・太さ（半径に対する割合）・角度（度）

def pin1_body(mask):
    """一筒（ユーザーが撮った写真からなぞった）: 外の黒い輪 → 黒い帯の中に明るい鉤形の模様 → 細い明るい輪 → ピンクの花びらの円 → 真ん中の暗い赤の車輪"""
    K = "#000"
    ink, lite, pink, dred = (K, "#fff", "#fff", K) if mask else (INK, PIN_GRAY_L, PIN_RED_L, PIN_RED_D)
    X, Y, R = VW / 2, VH / 2, 10.0 * U
    o = f'<circle cx="{X}" cy="{Y}" r="{R:.2f}" fill="{ink}"/>'
    o += f'<circle cx="{X}" cy="{Y}" r="{R*.9:.2f}" fill="none" stroke="{lite}" stroke-width="{R*.025:.2f}"/>'
    n = 18
    for k_ in range(n):                                       # 鉤形の模様（外向きに開いた C の形）
        a = 2 * math.pi * k_ / n; rr = R * .74
        cx_, cy_ = X + rr * math.cos(a), Y + rr * math.sin(a)
        r1 = R * .07; t = math.degrees(a)
        o += (f'<path transform="rotate({t:.1f} {cx_:.2f} {cy_:.2f})" d="M{cx_ + r1:.2f} {cy_ - r1:.2f} A{r1:.2f} {r1:.2f} 0 1 0 {cx_ + r1:.2f} {cy_ + r1:.2f}" '
              f'fill="none" stroke="{lite}" stroke-width="{R*.045:.2f}" stroke-linecap="round"/>')
    o += f'<circle cx="{X}" cy="{Y}" r="{R*.585:.2f}" fill="none" stroke="{lite}" stroke-width="{R*.025:.2f}"/>'
    o += f'<circle cx="{X}" cy="{Y}" r="{R*.55:.2f}" fill="{dred}"/>'
    m = 20
    for k_ in range(m):                                       # 花びら
        a = 360 * k_ / m; rr = R * .38
        px, py = X + rr * math.cos(math.radians(a)), Y + rr * math.sin(math.radians(a))
        o += f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{R*.15:.2f}" ry="{R*.055:.2f}" transform="rotate({a:.1f} {px:.2f} {py:.2f})" fill="{pink}"/>'
    o += f'<circle cx="{X}" cy="{Y}" r="{R*.24:.2f}" fill="{pink}"/>'
    o += f'<circle cx="{X}" cy="{Y}" r="{R*.2:.2f}" fill="none" stroke="{dred}" stroke-width="{R*.035:.2f}"/>'
    for k_ in range(5):                                       # 車輪の輻
        a = math.radians(-90 + 72 * k_)
        o += f'<line x1="{X}" y1="{Y}" x2="{X + R*.2*math.cos(a):.2f}" y2="{Y + R*.2*math.sin(a):.2f}" stroke="{dred}" stroke-width="{R*.035:.2f}"/>'
    o += f'<circle cx="{X}" cy="{Y}" r="{R*.05:.2f}" fill="{dred}"/>'
    return o

def pins_body(code, mask):
    """筒子: 先に全部の黒い外の輪を描き、あとで中を描く（重なった黒い輪が一つにつながる）。大きさと場所は mm で決める"""
    n = int(code[1]); allred = code.endswith("r")
    R, L = PIN_LAYOUT[n]                                       # 並びは前の形（ユーザーが良しとした）に戻し、finish で高さ 31.5mm にそろえる
    ink = "#000" if mask else INK
    P = [(VW / 2 + x, VH / 2 + y, red or allred) for x, y, red in L]
    o = "".join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{R:.2f}" fill="{ink}"/>' for x, y, _ in P)
    return o + "".join(pin_circle(x, y, R, red, mask) for x, y, red in P)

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
# 索子（ユーザーが撮った写真からなぞった）: 黒い太い縁の骨の形。上の頭は左右にふくらみ、中に上が広く下が細い明るい溝。
#   真ん中の節に明るい横線2本。下に細長い明るい溝。明るい所は牌の地（彫らない）。大きさは写真で 幅約20mm・高さ約27mm
SOU_LAYOUT = {   # [(x, y, 長さ, 傾き°, 赤)]（mm・表の面の真ん中が 0）。ユーザーが渡した正面の写真（28mm牌）で測った値（2026-12-04）
    2: [(0, -7.1, 12.6, 0, 0), (0, 7.1, 12.6, 0, 0)],
    3: [(0, -6.8, 12.9, 0, 0), (-6.75, 6.75, 12.9, 0, 0), (6.75, 6.75, 12.9, 0, 0)],
    4: [(x, y, 12.9, 0, 0) for y in (-6.9, 6.9) for x in (-4.6, 4.6)],
    5: [(x, y, 12.9, 0, 0) for y in (-6.8, 6.8) for x in (-6.3, 6.3)] + [(0, 0, 12.9, 0, 1)],
    6: [(x, y, 12.9, 0, 0) for y in (-6.95, 6.95) for x in (-6.7, 0, 6.7)],
    7: [(0, -9.9, 8.4, 0, 1)] + [(x, y, 8.4, 0, 0) for y in (0.0, 9.9) for x in (-5.9, 0, 5.9)],
    8: [(x, y, 12.9, 0, 0) for y in (-7.7, 7.7) for x in (-6.9, 6.9)] + [(-2.7, -7.7, 9.4, 28, 0), (2.7, -7.7, 9.4, -28, 0), (-2.7, 7.7, 9.4, -28, 0), (2.7, 7.7, 9.4, 28, 0)],   # 上は内側の2本が山（|/\\|）・下は谷（|\\/|）
    9: [(x, y, 8.4, 0, 1 if x == 0 else 0) for y in (-9.85, 0.0, 9.85) for x in (-6.0, 0, 6.0)],
}
def stick(cx, cy, L, ang, col, mask, n8=False, marks=None):
    """竹1本（mm）。cx, cy は中心、L は長さ。ユーザーの写真（28mm牌）からなぞった形（2026-12-04）:
    左右対称だが上下は違う（下の端が広く張り出し、上の端は小さめ）。真ん中の節は丸くふくらみ、
    つなぎ目の白い印は短い（長い竹は2本・短い竹は1本）。上下に縦長の細い白い溝"""
    W = (5.3 if L > 11 else 4.3) * (.85 if n8 else 1)       # 太さ（写真: 長い竹 5.3mm・短い竹 4.3mm）。八索は少し細く
    if marks is None: marks = 2 if L > 11 else 1
    ink = "#000" if mask else col; hole = "#fff" if mask else (PIN_RED_L if col == RED else BG)   # 赤い竹の中は少し赤みのある白
    u = lambda v: v * U
    hl = L / 2
    lt, lb = W * .22, W * .27                                # 上の端・下の端の左右のふくらみ（下が大きい）
    wt, wb = W * .84, W * 1.0                                # 上の端・下の端の幅
    def half(yv):                                            # yv: 上が負
        z = abs(yv) / hl
        w_ = W * .32                                         # 首
        w_ += W * .19 * math.exp(-(z / .2) ** 2)             # 節のふくらみ（端と同じくらいの幅まで丸く）
        w_ -= W * .035 * math.exp(-((z - .42) / .1) ** 2)    # くびれ（縁の波）
        if yv > 0: w_ += W * .05 * max(0, z - .55) / .45     # 下へ行くほど少し太く
        return w_
    top0, bot0 = -hl + lt * 1.2, hl - lb * 1.2
    ys_ = [top0 + (bot0 - top0) * k_ / 80 for k_ in range(81)]
    pts = [(half(y_), y_) for y_ in ys_]
    d_ = "M" + " L".join(f"{u(x_):.2f} {u(y_):.2f}" for x_, y_ in pts) + " L" + " L".join(f"{u(-x_):.2f} {u(y_):.2f}" for x_, y_ in reversed(pts)) + " Z"
    sil = f'<path d="{d_}"/>'
    for (yc, lr, wd, sg) in ((-hl + lt, lt, wt, -1), (hl - lb, lb, wb, 1)):
        sil += "".join(f'<circle cx="{u(sx_*(wd/2-lr)):.2f}" cy="{u(yc):.2f}" r="{u(lr):.2f}"/>' for sx_ in (-1, 1))
        sil += f'<rect x="{u(-wd/2+lr):.2f}" y="{u(yc-lr):.2f}" width="{u(wd-2*lr):.2f}" height="{u(lr*2):.2f}"/>'
    # 端の形（本物の写真）: 上の端はゆるい三角形に出っ張り、下の端はゆるい三角形にへこむ
    pk = W * .09                                              # ゆるい三角形（低く広い）
    sil += f'<path d="M{u(-wt*.42):.2f} {u(-hl+lt*.6):.2f} Q{u(-wt*.2):.2f} {u(-hl-pk*.55):.2f} 0 {u(-hl-pk):.2f} Q{u(wt*.2):.2f} {u(-hl-pk*.55):.2f} {u(wt*.42):.2f} {u(-hl+lt*.6):.2f} Z"/>'
    notch_bg = "#fff" if mask else BG
    notch = (f'<path d="M{u(-wb*.4):.2f} {u(hl+.4):.2f} L{u(-wb*.4):.2f} {u(hl):.2f} Q{u(-wb*.2):.2f} {u(hl-pk*.45):.2f} 0 {u(hl-pk):.2f} Q{u(wb*.2):.2f} {u(hl-pk*.45):.2f} {u(wb*.4):.2f} {u(hl):.2f} L{u(wb*.4):.2f} {u(hl+.4):.2f} Z" fill="{notch_bg}"/>')
    rw = W * .19                                             # 白い溝（細い）
    node = W * .55                                           # 節の高さ（つなぎ目は短い）
    holes = f'<rect x="{u(-rw/2):.2f}" y="{u(-hl + lt*1.0):.2f}" width="{u(rw):.2f}" height="{u(hl - lt*1.0 - node/2):.2f}" rx="{u(rw/2):.2f}"/>'
    holes += f'<rect x="{u(-rw/2):.2f}" y="{u(node/2):.2f}" width="{u(rw):.2f}" height="{u(hl - lb*1.15 - node/2):.2f}" rx="{u(rw/2):.2f}"/>'
    mw, mt = (W * .21, W * .13) if marks == 2 else (W * .15, W * .15)   # つなぎ目の白い印は丸みのある小さな楕円（短い竹は小さな丸1つ。本物の写真）
    for yy in ((-node * .15, node * .15) if marks == 2 else (0,)):
        holes += f'<ellipse cx="0" cy="{u(yy):.2f}" rx="{u(mw/2):.2f}" ry="{u(mt/2):.2f}"/>'
    return (f'<g transform="translate({VW/2 + u(cx):.2f} {VH/2 + u(cy):.2f}) rotate({ang})">'
            f'<g fill="{ink}">{sil}</g>{notch}<g fill="{hole}">{holes}</g></g>')

def sou8_inner(cy, flip, col, mask):
    """八索の内側: 外の竹の下の方から真ん中の頂点へ上がる2本の斜めの竹。頂点は白い線がつながって Y の形（上の組は棒が上・腕が下、下の組は上下逆）。
    ユーザーの写真からなぞった（2026-12-04）。flip=1 は下の組（上下を反転）"""
    ink = "#000" if mask else col; hole = "#fff" if mask else BG
    u = lambda v: v * U
    P = lambda x, y: (VW / 2 + u(x), VH / 2 + u(cy + flip * y))
    ex, ey, ax_, ay_ = 5.3, 3.3, 0.0, -0.9                  # 外の端・頂点（組の中心から mm。上の組の向き）
    sw = 3.2                                                # 斜めの竹の太さ
    o = ""
    for sx in (-1, 1):
        (x1, y1), (x2, y2) = P(sx * ex, ey), P(ax_, ay_)
        o += f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{ink}" stroke-width="{u(sw):.2f}" stroke-linecap="round"/>'
        mx, my = P(sx * ex * .55, ey + (ay_ - ey) * .45)
        o += f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="{u(sw*.62):.2f}" fill="{ink}"/>'      # 節のふくらみ
    (bx, by), (tx, ty) = P(0, ay_), P(0, ay_ - 1.8)
    o += f'<line x1="{bx:.2f}" y1="{by:.2f}" x2="{tx:.2f}" y2="{ty:.2f}" stroke="{ink}" stroke-width="{u(sw*.95):.2f}" stroke-linecap="round"/>'   # 頂点の上のこぶ
    o += f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{u(sw*.62):.2f}" fill="{ink}"/>'
    # 白: 頂点の Y（棒と2本の腕）、斜めの竹の節の楕円、外寄りの細い溝
    w = u(.55)
    for sx in (-1, 1):
        (x1, y1), (x2, y2) = P(0, ay_), P(sx * ex * .32, ay_ + (ey - ay_) * .32)
        o += f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{hole}" stroke-width="{w:.2f}" stroke-linecap="round"/>'
        mx, my = P(sx * ex * .55, ey + (ay_ - ey) * .45)
        o += f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="{u(.36):.2f}" fill="{hole}"/>'
        (x1, y1), (x2, y2) = P(sx * ex * .7, ey + (ay_ - ey) * .3), P(sx * ex * .93, ey + (ay_ - ey) * .07)
        o += f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{hole}" stroke-width="{w:.2f}" stroke-linecap="round"/>'
    (x1, y1), (x2, y2) = P(0, ay_), P(0, ay_ - 1.6)
    o += f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{hole}" stroke-width="{w:.2f}" stroke-linecap="round"/>'
    return o

def sou_body(code, mask):
    n = int(code[1]); allred = code.endswith("r")
    if n == 8:
        col = RED if allred else SOU_GRN
        o = "".join(stick(x, y, 12.9, 0, col, mask, True) for y in (-7.7, 7.7) for x in (-6.9, 6.9))
        return o + sou8_inner(-7.7, 1, col, mask) + sou8_inner(7.7, -1, col, mask)
    return "".join(stick(x, y, L, a, RED if (r or allred) else SOU_GRN, mask, n == 8) for x, y, L, a, r in SOU_LAYOUT[n])

def compose(pg, code, mask=False):
    if code[0] == "s" and code[:2] != "s1": return finish(pg, code, sou_body(code, mask), mask)
    if code[:2] == "p1": return finish(pg, code, pin1_body(mask), mask)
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

# -*- coding: utf-8 -*-
"""困りごとの場面「手書きのスコアは、読めない・合わない」（**すべての動画で、まじゃすこの説明に入る直前に入れる**。2026-12-22 ユーザーの指定）。
絵は sheet3d.py の1枚（<名前>.png と .json）。前半＝ぐしゃぐしゃに消した所へ寄る（読めない）／後半＝合計の行へ動き、赤い丸が付いて「合計 +3？」（本当は0になるはず＝合わない）。
  HK = Hook("sheet_ab.png"); im = HK(u, d, cut)   … u＝場面の秒・d＝長さ・cut＝「合わない」と言い始める秒。返すのは 1080×1920 の RGBA。字は呼ぶ側で足す（字幕は上の y330。下に置くと合計の行がかくれる）
"""
import json, math
from PIL import Image, ImageDraw
W, H = 1080, 1920
def _s(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
class Hook:
    def __init__(s, png): s.im = Image.open(png).convert("RGB"); s.p = json.load(open(png[:-4] + ".json"))
    def cam(s, u, d, cut):
        """(見る中心x, y, 倍率)。倍率1＝絵の幅いっぱい"""
        p = s.p; a = (.5, .50, 1.06); b = ((p["mess"][0] + p["mess2"][0]) / 2, p["mess"][1] + .03, 1.62); c = (p["total"][0], p["total"][1] - .06, 1.0); k = _s(u / .80); q = _s((u - cut + .10) / .38); z = lambda A, B, t: tuple(x + (y - x) * t for x, y in zip(A, B))
        v = z(z(a, b, k), c, q); return v[0], v[1], v[2] * (1 + .035 * (u / d) * (1 - q))
    def to(s, pt, u, d, cut): x, y, z = s.cam(u, d, cut); x, y = s._clip(x, y, z); return ((pt[0] - x) * z + .5) * W, ((pt[1] - y) * z + .5) * H
    def _clip(s, x, y, z): h = .5 / z; return max(h, min(1 - h, x)), max(h, min(1 - h, y))
    def __call__(s, u, d, cut):
        x, y, z = s.cam(u, d, cut); x, y = s._clip(x, y, z); w, h = s.im.size; im = s.im.resize((W, H), Image.BICUBIC, box=((x - .5 / z) * w, (y - .5 / z) * h, (x + .5 / z) * w, (y + .5 / z) * h)).convert("RGBA")
        k = _s((u - cut - .30) / .40)
        if k > 0:      # 合計の行に、赤えんぴつの丸をぐるっと描く
            a, b = (s.to(s.p[n], u, d, cut) for n in ("t0", "t1")); cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; r = math.hypot(b[0] - a[0], b[1] - a[1]) / 2 + 4; t = math.atan2(b[1] - a[1], b[0] - a[0]); Q = []
            for i in range(int(110 * k) + 1): f = -2.4 + i / 110 * (math.tau + .35); m = 1 + .05 * i / 110; px, py = r * m * math.cos(f), 82 * m * math.sin(f); Q.append((cx + px * math.cos(t) - py * math.sin(t), cy + px * math.sin(t) + py * math.cos(t)))
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(ov); g.line(Q, fill=(208, 44, 40, 235), width=13, joint="curve"); [g.ellipse((q[0] - 6, q[1] - 6, q[0] + 6, q[1] + 6), fill=(208, 44, 40, 235)) for q in (Q[0], Q[-1])]; im.alpha_composite(ov)
        return im

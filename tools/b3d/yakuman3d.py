# -*- coding: utf-8 -*-
"""3D動画「役満の作り方」の動き（2026-12-14 ユーザーの指定「雰囲気やステージは前のMリーグの雰囲気で、牌だけ3Dに。選手もMリーグの選手で」）。
scene.py --scene yakuman --anim --tiles3d assets/tiles3d --ep 1 から読む（scene.py の会場・卓・選手・山・ほかの席の牌をそのまま使う）。
自分（席0）の手牌だけ、yakuman_eps.py の台本どおりに場面ごとに入れかえる:
  - 手に残る牌は横へすべる・要らない牌は河へ飛ぶ・新しい牌は自分の山から弧をえがいて入る
  - hi＝持ち上げて光らせる組・wait＝9面待ちの見本（手牌の上に小さく浮かぶ）・fall＝アガリで倒す
書き出すもの: OUT/f0000.png〜（3Dだけ）と OUT/timeline.json（yakuman_clip.py が字幕・札をのせる）
"""
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yakuman_eps import EPISODES

EP = int(arg("--ep", "1"))
E = EPISODES[EP]; SC = E["scenes"]
for k_, s_ in enumerate(SC):
    if s_.get("hand") is None: s_["hand"] = SC[k_ - 1]["hand"]
T_END = SC[-1]["t"][1]
NF = int(math.ceil(T_END * FPS))

Z = TOP + .0005
for k_ in range(13):      # scene.py が置いた席0の手牌（チーの手）はしまう
    hide_tree(NAMED[f"hk{k_}"])
X0 = -(13 - 1) / 2 * HP - .03
DRAW_X = X0 + 13 * HP + .014
CX = (X0 + DRAW_X) / 2
STAND_R = Euler((math.pi / 2, 0, 0)); LIE_R = Euler((0, 0, 0))
def stand_at(x): return Vector((x, HY + TT, Z + TL / 2))
def hand_pos(k): return stand_at(DRAW_X if k >= 13 else X0 + k * HP)
RIV0 = len(RIVERS[0])      # 自分の河にもとからある枚数（このあとに並べる）
def river_pos(k):
    k += RIV0
    return Vector((RX0 + (k % 6) * RP, RY + RIVER_DY - (k // 6) * RIVER_PITCH, Z))
WALL_SRC = Vector((-.16, WY, Z + 2 * TT))      # 自分の山（左寄り）から取ってくる

def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)

# ---- 場面ごとに、どの牌（物）がどこへ行くか。同じ牌は同じ物のまま動かす ----
objs = []; state = []; river_n = 0
def take(pool, code):
    for k, x in enumerate(pool):
        if x["code"] == code: return pool.pop(k)
    return None
for si, s in enumerate(SC):
    t0 = s["t"][0]
    want = list(s["hand"]) + ([s["draw"]] if s.get("draw") else [])
    pool = list(state); new = []
    for k, code in enumerate(want):
        x = take(pool, code)
        if x is None:
            x = dict(o=tile(code, (0, 0, -5), None, "lie", name=f"yk{len(objs)}"), code=code, path=[]); objs.append(x)
            x["path"].append((0.0 if si == 0 else t0, "set" if si == 0 else "fly", k))
        else: x["path"].append((t0, "slide", k))
        new.append(x)
    for x in pool: x["path"].append((t0, "discard", river_n)); river_n += 1
    state = new; s["_objs"] = state

DUR = .7      # 1回の動きの長さ（秒）
def at(x, t, path=None):
    path = path or x["path"]
    seg = [p for p in path if p[0] <= t + 1e-6]
    if not seg: return None
    t_k, kind, data = seg[-1]; u = ease((t - t_k) / DUR)
    prev = [p for p in path if p[0] < t_k - 1e-6]
    src = at(x, t_k - 1e-4, prev) if prev else None
    if kind == "set": return hand_pos(data), STAND_R
    if kind == "slide":
        dst = hand_pos(data); s0 = src[0] if src else dst
        return s0.lerp(dst, u) + Vector((0, 0, .02 * math.sin(u * math.pi))), STAND_R
    if kind == "fly":
        dst = hand_pos(data); mid = (WALL_SRC + dst) / 2 + Vector((0, 0, .10))
        p = (1 - u) ** 2 * WALL_SRC + 2 * (1 - u) * u * mid + u * u * dst
        return p, Euler((math.pi / 2 * u + math.pi * (1 - u), 0, math.radians(180) * (1 - u)))      # 伏せた向きから起こして表を手前へ
    if kind == "discard":
        dst = river_pos(data); s0 = src[0] if src else dst
        mid = (s0 + dst) / 2 + Vector((0, 0, .08))
        p = (1 - u) ** 2 * s0 + 2 * (1 - u) * u * mid + u * u * dst
        return p, Euler((math.pi / 2 * (1 - u), 0, math.radians(360) * u * (1 - u) * 0 + 0))
    return None

FALL_T0 = next((z["t"][0] for z in SC if z.get("fall")), 1e9)
def extra(x, s, t, base):
    pos, rot = base; lt = t - s["t"][0]
    objs_s = s["_objs"]; k = objs_s.index(x) if x in objs_s else None
    if k is not None and s.get("hi"):
        groups = s["hi"]; dur = (s["t"][1] - s["t"][0] - .8) / len(groups)
        for gi, g in enumerate(groups):
            if k in g: pos = pos + Vector((0, 0, .014 * math.sin(max(0, min(1, (lt - .5 - gi * dur) / dur)) * math.pi)))
    if k is not None and s.get("fall"):
        f = ease((t - FALL_T0 - .6) / .5)
        rot = Euler((math.pi / 2 * (1 - f), 0, 0))
        lie = Vector((pos.x, HY + TL / 2, Z))
        pos = pos.lerp(lie, f) + Vector((0, 0, .012 * math.sin(f * math.pi)))
    return pos, rot

ghosts = []      # 9面待ちの見本
for s in SC:
    if s.get("wait"):
        for k, code in enumerate(s["wait"]):
            g = tile(code, (0, 0, -5), None, "lie", name=f"yg{k}"); ghosts.append((g, s["t"], k, len(s["wait"])))

def scene_at(t):
    for s in SC:
        if s["t"][0] <= t < s["t"][1]: return s
    return SC[-1]

# ---- カメラ（卓の座標・m）。自分の頭の前から手牌を見る（頭も胴も消さない＝2026-11-27 の決まり）----
V3 = lambda *a: Vector(a)
VIEWS = {
    "hand":  (V3(CX, -.57, 1.0), V3(CX, -.31, .775), 27),
    "three": (V3(CX + .19, -.57, .97), V3(CX - .02, -.31, .775), 26),
    "top":   (V3(CX, -.64, 1.10), V3(CX, -.20, .76), 22),
}
def cam_at(t):
    s = scene_at(t); u = (t - s["t"][0]) / (s["t"][1] - s["t"][0]); v = s["cam"]
    if v == "orbit":      # 斜めから、少し上の正面へ回りこむ
        a = VIEWS["three"]; b = (V3(CX - .08, -.56, 1.06), V3(CX, -.28, .77), 24); k = ease(u)
        return a[0].lerp(b[0], k), a[1].lerp(b[1], k), a[2] + (b[2] - a[2]) * k
    if v == "orbit2":     # 最後: 卓の外へ引いて、4人と卓を見せる
        k = ease(u); a = (V3(.55, -1.25, 1.35), V3(0, -.15, .85), 30); b = (V3(1.25, -2.2, 1.7), V3(0, .05, 1.0), 36)
        return a[0].lerp(b[0], k), a[1].lerp(b[1], k), a[2] + (b[2] - a[2]) * k
    loc, look, lens = VIEWS[v]
    return look + (loc - look) * (1 - .06 * u), look, lens      # 場面の中でゆっくり寄る

cam = anim_setup()
cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36
def pose(t):
    s = scene_at(t)
    for x in objs:
        r_ = at(x, t); o = x["o"]
        if r_ is None: o.location = (0, 0, -5); continue
        p_, ro_ = extra(x, s, t, r_)
        o.location = p_; o.rotation_euler = ro_
    for g, (a, b), k, n in ghosts:
        on = a + .8 <= t < b
        g.scale = (.55, .55, .55); g.rotation_euler = STAND_R
        g.location = (CX + (k - (n - 1) / 2) * HP * .6, HY + TT, Z + TL + .03 + .002 * math.sin(t * 6 + k)) if on else (0, 0, -5)
    loc, look, lens = cam_at(t)
    cam.location = loc; cam.rotation_euler = (look - loc).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens

json.dump(dict(ep=EP, title=E["title"], fps=FPS, end=T_END, gap=E.get("gap"),
               scenes=[{k: v for k, v in s.items() if not k.startswith("_")} for s in SC]),
          open(os.path.join(OUT, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(OUT, "fps.txt"), "w").write(str(FPS))
only = arg("--frames", "")
todo = range(NF)
if only:
    if "-" in only: a_, b_ = only.split("-"); todo = range(int(a_), min(NF, int(b_) + 1))
    else: todo = [int(v) for v in only.split(",")]
for f in todo:
    pose(f / FPS)
    shoot(os.path.join(OUT, f"f{f:04d}.png"), "FRAME", f, cam)
print("DONE", NF, flush=True)

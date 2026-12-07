# -*- coding: utf-8 -*-
"""家で麻雀を始めるとき（手積み）: 席決め → 親決め（2度振り）→ 洗牌 → 山積み → 開門 → 配牌（2026-12-07 ユーザーの指定で1本に）。
scene.py --scene tezumi --anim から読み込む（scene.py の部品・選手・卓をそのまま使う。牌は scene.py の build_tiles を使わず、ここで136枚を動かす）。
手順の正は docs/video-3d.md「手積みの所作で確かめたこと」（最高位戦日本プロ麻雀協会の競技規定）。
書き出すもの: OUT/f0000.png〜（1秒 FPS コマ）と OUT/tz_marks.json（字幕・札をのせる場所。tools/b3d/tezumi_clip.py が使う）
"""
import json, random
from mathutils import Quaternion

Z = TOP + .0005
HZ = TOP + TL + .012                 # 手の高さ（牌の上）
rnd = random.Random(20261207)
for nm_ in ("console", "console_led"):      # 手積みの卓なので、真ん中の自動卓の台は出さない
    if nm_ in bpy.data.objects: hide_tree(bpy.data.objects[nm_])

# ---------------- 時刻（秒）----------------
T_END = 88.0
TSWAP = 21.6                          # 取った風の席へ移る（暗転のあいだに入れかえる）
ROLLS = [  # (振る席, 時刻, 目1, 目2)。出目の家: 振った人を1として反時計回り（5・9 自分／2・6・10 下家／3・7・11 対面／4・8・12 上家）
    (2, 11.9, 3, 4),      # 並べた人（席0）の対面が振る → 7＝対面＝席0が仮東
    (0, 14.4, 2, 4),      # 仮東が振る → 6＝下家（席1）から取る
    (0, 24.4, 1, 5),      # 仮東が振る → 6＝下家（席1）が仮親
    (1, 27.4, 4, 6),      # 仮親が振る → 10＝下家（席2）が起家
    (2, 54.4, 3, 4),      # 起家（親）が振る → 7＝対面＝席0の山を割る
]
OYA = 2
def house(roller, v): return (roller + {1: 0, 2: 1, 3: 2, 0: 3}[v % 4]) % 4

# ---------------- 牌136枚 ----------------
codes = []
for s_ in "mps":
    for n_ in range(1, 10): codes += [f"{s_}{n_}"] * 4
for n_ in range(1, 8): codes += [f"z{n_}"] * 4
for s_ in "mps": codes[codes.index(f"{s_}5")] = f"{s_}5r"
rnd.shuffle(codes)
TILES = [tile(c, (0, 0, Z), None, "down", name=f"T{k:03d}_{c}") for k, c in enumerate(codes)]
# 山（はじめの散らばり）: 13×13 のます目から、真ん中の5×5 を空ける（風牌を並べる・サイコロを振る所）
SP = .036
SLOTS = [((i - 6) * SP, (j - 6) * SP) for i in range(13) for j in range(13) if not (4 <= i <= 8 and 4 <= j <= 8)]
def heap_layout(seed):
    r_ = random.Random(seed); sl = SLOTS[:]; r_.shuffle(sl)
    return [(Vector((x + r_.uniform(-.003, .003), y + r_.uniform(-.003, .003), Z + TT)), (math.pi, 0, r_.choice((0, math.pi / 2)) + r_.uniform(-.1, .1))) for (x, y) in sl[:136]], sl[136:]
H0, FREE0 = heap_layout(1)
# 風牌4枚（席決めに使う）。東南西北の1枚ずつ
WIND = {}
for c in ("z1", "z2", "z3", "z4"): WIND[c] = next(o for o in TILES if o.name.endswith("_" + c) and o not in WIND.values())

# ---------------- 動き（キーフレーム）----------------
TR = {o.name: [] for o in TILES}
CUR = {}
def place(o, loc, rot): CUR[o.name] = (Vector(loc), tuple(rot)); TR[o.name] = [(0.0, Vector(loc), tuple(rot), 0.0)]
def near_rot(r0, r1, down=False):
    """r1 の z の回りを、r0 にいちばん近い同じ向きにそろえる（伏せた牌は180度回しても同じ見た目）"""
    per = math.pi if down else 2 * math.pi
    z = r1[2] + per * round((r0[2] - r1[2]) / per)
    return (r1[0], r1[1], z)
def move(o, t0, t1, loc, rot, arc=0.0, down=False):
    l0, r0 = CUR[o.name]
    rot = near_rot(r0, rot, down)
    TR[o.name] += [(t0, l0, r0, 0.0), (t1, Vector(loc), rot, arc)]
    CUR[o.name] = (Vector(loc), rot)
def jump(o, t, loc, rot):      # その時刻に移す（暗転の中）
    l0, r0 = CUR[o.name]; TR[o.name] += [(t - 1e-3, l0, r0, 0.0), (t, Vector(loc), tuple(rot), 0.0)]; CUR[o.name] = (Vector(loc), tuple(rot))
def eval_tile(o, t):
    ks = TR[o.name]
    if t <= ks[0][0]: return ks[0][1], ks[0][2]
    for (ta, la, ra, _), (tb, lb, rb, arc) in zip(ks, ks[1:]):
        if ta <= t <= tb:
            k = ease((t - ta) / max(tb - ta, 1e-6))
            return la.lerp(lb, k) + Vector((0, 0, arc * math.sin(math.pi * k))), tuple(a + (b - a) * k for a, b in zip(ra, rb))
    return ks[-1][1], ks[-1][2]
for o, (l, rr) in zip(TILES, H0): place(o, l, rr)

DOWN = lambda s, rz=0.0: (math.pi, 0, s * math.pi / 2 + rz)
UP = lambda s: (0, 0, s * math.pi / 2)
STAND = lambda s: (math.pi / 2, 0, s * math.pi / 2)

# ---------------- 手（席ごと。席の座標）----------------
ARMEV = {s: [] for s in range(4)}      # (開始, 終わり, 右手のキー, 左手のキー)
def rest(s, side="R"): return Vector(ARMS[occ(s, 0)][side]["rest"])
def occ(s, t):
    """その時刻に席 s に座っている人（ARMS の番号）。TSWAP で席0と席2が入れかわる"""
    return {0: 2, 2: 0}.get(s, s) if t >= TSWAP else s
def reach(s, p):
    """腕が届く所まで（上体を倒しても届かない所は、その手前まで）"""
    sh = Vector(ARMS[s]["R"]["sh"]); p = Vector(p); d = p - sh; d.z = 0
    mx = .62
    if d.length > mx: q = sh + d.normalized() * mx; return Vector((q.x, q.y, p.z))
    return p
def arm_go(s, keys, lkeys=None):
    ARMEV[s].append((keys[0][0], keys[-1][0], keys, lkeys))
def local(s, p):
    a = -s * math.pi / 2; x, y, z = p
    return Vector((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z))
def arms_at(t):
    for s in range(4):
        p = occ(s, t); A = ARMS[p]; R = Vector(A["R"]["rest"]); L = Vector(A["L"]["rest"]); wl = None; w = R
        for (a, b, keys, lk) in ARMEV[s]:
            if a <= t <= b:
                w = hand_path(t, [(k, Vector(v) if v is not None else R) for k, v in keys])
                if lk: wl = hand_path(t, [(k, Vector(v) if v is not None else L) for k, v in lk])
                break
        pose_body(A, w, wl)

# ---------------- サイコロ ----------------
DICE = []
for i_ in range(2):
    bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "lab", "3d", "die.glb"))
    d_ = bpy.context.selected_objects[0]; d_.name = f"die{i_}"; d_.scale = (.016, .016, .016); d_.rotation_mode = "QUATERNION"
    d_.location = (-.02 + i_ * .04, .25, -1); DICE.append(d_)
FACE = {1: (0, 0, 1), 6: (0, 0, -1), 2: (0, -1, 0), 5: (0, 1, 0), 3: (1, 0, 0), 4: (-1, 0, 0)}      # 目の向き（die.glb を読み込んだ向き）
DIEV = []      # (時刻a, 時刻b, 席, [(始めの位置, 終わりの位置, 終わりの向き, 回す軸, 回す量)×2])
DIE_HOME = [Vector((-.03, .0, -1)), Vector((.03, .0, -1))]
for (s, t0, a, b) in ROLLS:
    hand_w = Vector(seat_w(s, (.03, -.30, HZ + .03)))
    land = [Vector((-.03 + k * .06 + rnd.uniform(-.006, .006), .04 + rnd.uniform(-.006, .006), Z + .008)) for k in range(2)]      # 真ん中の空けた所（風牌の列の奥）
    pl = []
    for k, v in enumerate((a, b)):
        qf = Vector(FACE[v]).rotation_difference(Vector((0, 0, 1)))
        qf = Quaternion((0, 0, 1), rnd.uniform(-.5, .5) + s * math.pi / 2) @ qf
        ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.3, .3))).normalized()
        pl.append((hand_w + Vector((k * .02 - .01, 0, 0)), land[k], qf, ax, rnd.uniform(3.5, 5.0) * math.pi))
    DIEV.append((t0, t0 + 1.3, s, pl, a + b))
    arm_go(s, [(t0 - .7, None), (t0 - .25, local(s, hand_w) + Vector((0, -.02, .02))), (t0 + .1, local(s, hand_w) + Vector((0, .1, 0))), (t0 + .7, None)])
def dice_at(t):
    cur = None
    for ev in DIEV:
        if t >= ev[0] - .25: cur = ev
    for k, d_ in enumerate(DICE):
        if cur is None: d_.location = (0, 0, -1); continue
        t0, t1, s, pl, _ = cur; p0, p1, qf, ax, ang = pl[k]
        if t < t0: d_.location = p0; d_.rotation_quaternion = Quaternion(ax, ang) @ qf; continue
        u = min(1.0, (t - t0) / (t1 - t0))
        kx = 1 - (1 - min(1.0, u / .75)) ** 2      # はじめ速く・着いてからゆっくり転がる
        pos = p0.lerp(p1, kx)
        bounce = .05 * abs(math.sin(math.pi * min(1.0, u / .45))) * (1 - u) + .012 * abs(math.sin(3 * math.pi * u)) * (1 - u) ** 2
        pos.z = p1.z + max(0.0, (p0.z - p1.z) * (1 - min(1.0, u / .3))) + bounce
        d_.location = pos; d_.rotation_quaternion = Quaternion(ax, ang * (1 - ease(u))) @ qf
    return cur

# ---------------- 席決め（8〜24秒）----------------
# 並べる人＝席0。風牌4枚を山から出して、伏せて真ん中に横一列 → 混ぜる
ROW = [Vector((-.054 + k * .036, -.035, Z + TT)) for k in range(4)]
order0 = ["z3", "z1", "z4", "z2"]
for k, c in enumerate(order0):
    o = WIND[c]; move(o, 8.6 + k * .25, 9.3 + k * .25, ROW[k], DOWN(0), .02, True)
arm_go(0, [(8.2, None), (8.6, (-.05, -.16, HZ)), (9.6, (.05, -.14, HZ)), (10.0, (0, -.12, HZ)), (11.0, (.0, -.10, HZ)), (11.4, None)],
       [(8.2, None), (8.6, (-.10, -.16, HZ)), (9.9, (-.06, -.14, HZ)), (11.2, None)])
perm = ["z2", "z4", "z1", "z3"]      # 混ぜたあとの並び（左から）
for k, c in enumerate(perm): move(WIND[c], 10.1, 11.0, ROW[k] + Vector((0, 0, 0)), DOWN(0, .0), .012, True)
# 取る: 席1 → 席2 → 席3 → 席0（2投目の出目6＝下家から・反時計回り）
DRAW = {1: "z2", 2: "z1", 3: "z4", 0: "z3"}      # 席1＝南・席2＝東・席3＝北・席0＝西
for j, s in enumerate((1, 2, 3, 0)):
    t0 = 16.7 + j * .9; o = WIND[DRAW[s]]
    dst = Vector(seat_w(s, (0, -.215, Z)))
    move(o, t0, t0 + .7, dst, UP(s), .05)
    src = local(s, ROW[perm.index(DRAW[s])]); src.z = HZ
    arm_go(s, [(t0 - .35, None), (t0, reach(s, src)), (t0 + .7, (0, -.23, HZ)), (t0 + 1.1, None)])
# 東を取った人（席2）が仮東の席（席0）へ。席0（西）は席2へ。風牌も一緒に
jump(WIND["z1"], TSWAP, seat_w(0, (0, -.215, Z)), UP(0))
jump(WIND["z3"], TSWAP, seat_w(2, (0, -.215, Z)), UP(2))
# 親決めのあと、風牌を山へ戻す
for k, c in enumerate(("z1", "z2", "z3", "z4")):
    x, y = FREE0[k]; move(WIND[c], 31.0 + k * .2, 31.8 + k * .2, (x, y, Z + TT), (math.pi, 0, 0), .04, True)
for s in range(4): arm_go(s, [(30.7, None), (31.0, (0, -.22, HZ)), (31.9, (0, -.08, HZ)), (32.4, None)])

# ---------------- 洗牌（33.5〜40秒）----------------
cur_heap = [CUR[o.name][0].xy[:] for o in TILES]
for step, (ta, tb) in enumerate(((33.6, 35.0), (35.0, 36.4), (36.4, 37.8), (37.8, 39.4))):
    lay, _ = heap_layout(100 + step)
    for o, (l, rr) in zip(TILES, lay): move(o, ta + rnd.uniform(0, .15), tb - rnd.uniform(0, .15), l, rr, .006, True)
for s in range(4):
    keys = [(33.2, None)]; lks = [(33.2, None)]
    for k in range(14):
        tk = 33.6 + k * .42; a_ = k * 1.9 + s
        keys.append((tk, (.07 + .07 * math.cos(a_), -.19 + .05 * math.sin(a_), HZ)))
        lks.append((tk, (-.07 + .07 * math.cos(-a_ + 1), -.19 + .05 * math.sin(-a_ + 1), HZ)))
    keys.append((39.8, None)); lks.append((39.8, None)); arm_go(s, keys, lks)

# ---------------- 山積み（40〜54秒）----------------
# 山の位置は scene.py と同じ（1人17幢＝17枚×2段）。まず手前に並べ、最後に前へ押し出す
NST = 17; WP = TW + .0008; WX0 = -(NST - 1) / 2 * WP; WY_B = WY - .04
ang_ = lambda o: (math.atan2(CUR[o.name][0].y, CUR[o.name][0].x) + math.pi / 2) % (2 * math.pi)      # 席0（手前）が0
srt = sorted(TILES, key=lambda o: (ang_(o) + math.pi / 4) % (2 * math.pi))
WALLT = {}
for s in range(4):
    mine = srt[s * 34:(s + 1) * 34]
    mine.sort(key=lambda o: local(s, CUR[o.name][0]).x)
    lo = mine[0::2]; hi = mine[1::2]
    WALLT[s] = (lo, hi)
    for k, o in enumerate(lo):
        t0 = 40.6 + k * .2; move(o, t0, t0 + .55, seat_w(s, (WX0 + k * WP, WY_B, Z + TT)), DOWN(s), .03, True)
    for k, o in enumerate(hi):
        t0 = 45.6 + k * .2; move(o, t0, t0 + .55, seat_w(s, (WX0 + k * WP, WY_B, Z + 2 * TT)), DOWN(s), .035, True)
    for o in lo + hi:
        l_ = local(s, CUR[o.name][0]); move(o, 50.4, 51.4, seat_w(s, (l_.x, WY, l_.z)), DOWN(s), 0, True)
    keys = [(40.2, None)] + [(40.6 + k * .2 + .3, (WX0 + k * WP + .01, WY_B - .03, HZ)) for k in range(0, 17, 2)] + [(44.4, None)]
    arm_go(s, keys)
    arm_go(s, [(45.2, None)] + [(45.6 + k * .2 + .3, (WX0 + k * WP + .01, WY_B - .03, HZ + TT)) for k in range(0, 17, 2)] + [(49.4, None)])
    arm_go(s, [(49.9, None), (50.4, (.10, WY_B - .03, HZ - .005)), (51.4, (.10, WY - .03, HZ - .005)), (51.9, None)],
           [(49.9, None), (50.4, (-.10, WY_B - .03, HZ - .005)), (51.4, (-.10, WY - .03, HZ - .005)), (51.9, None)])

# ---------------- 開門（54〜64秒）: 起家（席2）が振って7＝対面（席0）の山。右から7幢を残して割る ----------------
CUT = 7
WAN = list(range(NST - CUT, NST))      # 王牌の幢（席0の山の k＝10〜16）
def stack(s, k): lo, hi = WALLT[s]; return hi[k], lo[k]      # (上段, 下段)
for k in WAN:
    for o in stack(0, k):
        l_ = CUR[o.name][0]; move(o, 60.2, 60.8, (l_.x + .008, l_.y, l_.z), CUR[o.name][1], 0, True)
DORA_O = stack(0, NST - CUT + 2)[0]      # 割れ目から3幢目の上段
l_ = CUR[DORA_O.name][0]; move(DORA_O, 61.6, 62.3, (l_.x, l_.y, l_.z - TT + .0), (0, 0, 0), .03)
# ---------------- 配牌（64〜81秒）----------------
seq = [(0, k) for k in range(NST - CUT - 1, -1, -1)] + [(s_, k) for s_ in (3, 2, 1) for k in range(NST - 1, -1, -1)]
q = []      # 取る順の牌（幢ごとに上段 → 下段）
for (s_, k) in seq: q += list(stack(s_, k))
HAND = {s: [] for s in range(4)}
TAKERS = [OYA, (OYA + 1) % 4, (OYA + 2) % 4, (OYA + 3) % 4]
def hand_x(n): return (n - 6.5) * HP
def take(s, tiles, t0, dur=.5):
    src = local(s, CUR[tiles[0].name][0])
    for o in tiles:
        n = len(HAND[s]); HAND[s].append(o)
        move(o, t0, t0 + dur, seat_w(s, (hand_x(n), HY + TT, Z + TL / 2)), STAND(s), .05)
    arm_go(s, [(t0 - .3, None), (t0, reach(s, (src.x, src.y - .02, HZ))), (t0 + dur, (hand_x(len(HAND[s]) - 2), HY + .02, HZ)), (t0 + dur + .35, None)])
qi = 0; tt = 65.0
for rnd_ in range(3):
    for s in TAKERS:
        take(s, q[qi:qi + 4], tt); qi += 4; tt += .58
tt += .3
cc = q[qi:qi + 5]      # チョンチョン: 1幢目上・1幢目下・2幢目上・2幢目下・3幢目上
take(OYA, [cc[0], cc[4]], tt); tt += .62
for s, o in zip(TAKERS[1:], cc[1:4]): take(s, [o], tt); tt += .58
T_HAI_END = tt + .3      # 約74.3

# ---------------- カメラ ----------------
# 席と席のあいだ（右手前の角）から。人の真後ろからだと、頭で卓が隠れる
OV = (Vector((.86, -.86, 1.95)), Vector((0, 0, .77)), 29.0)
MID = (Vector((.66, -.66, 1.52)), Vector((0, -.01, .77)), 30.0)
DIC = (Vector((.44, -.44, 1.14)), Vector((0, .02, .77)), 32.0)
TOPV = (Vector((0, -.03, 2.55)), Vector((0, 0, .76)), 40.0)
WALL0 = (Vector((.10, -.66, 1.16)), Vector((.08, -.26, .77)), 30.0)
CAMK = [(4.0, OV), (8.0, OV), (8.8, MID), (11.6, MID), (12.2, DIC), (16.3, DIC), (16.9, OV), (24.0, OV), (24.4, DIC), (29.6, DIC), (30.4, OV), (40.0, OV), (41.2, TOPV),
        (54.0, TOPV), (54.6, DIC), (56.6, DIC), (57.3, WALL0), (63.4, WALL0), (64.4, TOPV), (76.0, TOPV), (77.0, OV), (81.0, OV), (81.8, TOPV), (85.0, TOPV)]
def cam_at(t, cam):
    if t < 4.0:      # 入り: 遠く高い所から回りこんで OV に着く
        u = t / 4.0; e = 1 - (1 - u) ** 1.6
        end, tg1 = OV[0], OV[1]; a1 = math.atan2(end.y, end.x); r1 = math.hypot(end.x, end.y)
        a = a1 - math.radians(170) * (1 - e); rr = r1 + (4.9 - r1) * (1 - e); z = end.z + (3.3 - end.z) * (1 - e)
        loc = Vector((math.cos(a) * rr, math.sin(a) * rr, z)); tgt = Vector((0, 0, .85)).lerp(tg1, e); lens = 26 + (OV[2] - 26) * e
    elif t > 85.0:   # 締め: 入りの逆
        u = 1 - (t - 85.0) / 3.0; e = 1 - (1 - max(0, u)) ** 1.6
        end, tg1 = OV[0], OV[1]; a1 = math.atan2(end.y, end.x); r1 = math.hypot(end.x, end.y)
        a = a1 - math.radians(170) * (1 - e); rr = r1 + (4.9 - r1) * (1 - e); z = end.z + (3.3 - end.z) * (1 - e)
        loc = Vector((math.cos(a) * rr, math.sin(a) * rr, z)); tgt = Vector((0, 0, .85)).lerp(tg1, e); lens = 26 + (OV[2] - 26) * e
        if t < 85.8:      # まとめの真上から、OV を通って引く
            k = ease((t - 85.0) / .8); loc = TOPV[0].lerp(loc, k); tgt = TOPV[1].lerp(tgt, k); lens = TOPV[2] + (lens - TOPV[2]) * k
    else:
        loc, tgt, lens = CAMK[-1][1]
        for (ta, ca), (tb, cb) in zip(CAMK, CAMK[1:]):
            if ta <= t <= tb:
                k = ease((t - ta) / (tb - ta)); loc = ca[0].lerp(cb[0], k); tgt = ca[1].lerp(cb[1], k); lens = ca[2] + (cb[2] - ca[2]) * k; break
    cam.data.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()

# ---------------- 1コマ ----------------
from bpy_extras.object_utils import world_to_camera_view
cd_ = bpy.data.cameras.new("tz"); cd_.clip_start = .01; CAMO = bpy.data.objects.new("cam_tz", cd_); add(CAMO); sc.camera = CAMO
PROOT = [bpy.data.objects[f"player{i}"] for i in range(4)]
def pose_at(t):
    for i, pr in enumerate(PROOT):
        seat = i if t < TSWAP else {0: 2, 2: 0}.get(i, i)
        pr.rotation_euler = (0, 0, seat * math.pi / 2)
        hide_tree(pr, 57.0 <= t <= 63.6 and seat == 0)      # 山を割る所を手前から見るあいだは、手前の人を消す
    for o in TILES:
        l, rr = eval_tile(o, t); o.location = l; o.rotation_euler = rr
    arms_at(t); ev = dice_at(t); cam_at(t, CAMO)
    return ev
def scr(p):
    v = world_to_camera_view(sc, CAMO, Vector(p)); return [round(v.x, 4), round(1 - v.y, 4), round(v.z, 3)]
HEAD = lambda s: seat_w(s, (0, -.74, 1.42))
def marks(t, ev):
    m = {"t": round(t, 3), "seat": {s: scr(HEAD(s)) for s in range(4)}, "seatf": {s: scr(seat_w(s, (0, -.30, Z))) for s in range(4)}}
    if ev: m["dt"] = round(t - ev[0], 3)
    if ev and t >= ev[0] + .9: m["dice"] = [scr(d_.location) for d_ in DICE]; m["dv"] = ev[4]; m["droll"] = ev[2]
    m["wall0"] = [scr(seat_w(0, (WX0 + k * WP + (.008 if k >= NST - CUT and t > 60.5 else 0), WY, Z + 2 * TT + .004))) for k in range(NST)]
    m["walls"] = {s: [scr(seat_w(s, (WX0, WY, Z + 2 * TT))), scr(seat_w(s, (-WX0, WY, Z + 2 * TT)))] for s in range(4)}
    m["dora"] = scr(DORA_O.location)
    m["hand"] = {s: scr(seat_w(s, (0, HY, Z + TL))) for s in range(4)}
    return m

if "--tzframes" in sys.argv or True:
    n = int(T_END * FPS); only = arg("--frames", "")
    todo = [int(x) for x in only.split(",")] if only else range(n)
    allm = []
    for f in range(n):
        ev = pose_at(f / FPS); bpy.context.view_layer.update(); allm.append(marks(f / FPS, ev))
    json.dump({"fps": FPS, "frames": allm, "rolls": [[s, t0, a, b, house(s, a + b)] for (s, t0, a, b) in ROLLS], "oya": OYA, "tswap": TSWAP, "hai_end": T_HAI_END},
              open(os.path.join(OUT, "tz_marks.json"), "w"), ensure_ascii=False)
    print("MARKS", n, flush=True)
    if "--marksonly" in sys.argv: sys.exit(0)
    for f in todo:
        pose_at(f / FPS)
        shoot(os.path.join(OUT, f"f{f:04d}.png"), "FRAME", f, CAMO)
    sys.exit(0)

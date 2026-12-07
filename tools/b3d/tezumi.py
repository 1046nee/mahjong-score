# -*- coding: utf-8 -*-
"""家で麻雀を始めるとき（手積み）: 席決め → 親決め（2度振り）→ 洗牌 → 山積み → 配牌（開門をふくむ）。2026-12-07 ユーザーの指定で1本に。
scene.py --scene tezumi --anim から読み込む（scene.py の部品・選手・卓をそのまま使う。牌は build_tiles を使わず、ここで136枚を動かす）。
手順の正は docs/video-3d.md「手積みの所作で確かめたこと」（最高位戦日本プロ麻雀協会の競技規定）。
決まり（2026-12-07 ユーザーの指定）:
  - 牌どうしを重ねない・埋めない（山は輪に並べ、混ぜるときは輪ごと回す。動かす牌は持ち上げてから運ぶ）
  - 混ぜる・手前に寄せる・押し出すは両手。取るときは腕をしっかりのばす（上体を倒して届かせる）
  - 風牌を並べる所・サイコロを振る所は、その人の手前（真ん中にしない）
書き出すもの: OUT/f0000.png〜 と OUT/tz_marks.json（札をのせる場所。tools/b3d/tezumi_clip.py が使う）
"""
import json, random
from mathutils import Quaternion

Z = TOP + .0005
HZ = TOP + TL + .012                 # 手の高さ（牌の上）
rnd = random.Random(20261207)
for nm_ in ("console", "console_led"):      # 手積みの卓なので、真ん中の自動卓の台は出さない
    if nm_ in bpy.data.objects: hide_tree(bpy.data.objects[nm_])
for A_ in ARMS: A_["lean_max"] = .56      # 向かいの山まで手をのばす

# ---------------- 時刻（秒）。台本（字幕・カード）は tezumi_clip.py の TL と合わせる ----------------
T_END = 116.0
TSWAP = 40.2                          # 取った風の席へ移る（暗転のあいだに入れかえる）
ROLLS = [  # (振る席, 時刻, 目1, 目2)。出目の家: 振った人を1として反時計回り（5・9 自分／2・6・10 下家／3・7・11 対面／4・8・12 上家）
    (2, 19.0, 3, 4),      # 並べた人（席0）の対面が振る → 7＝対面＝席0が仮東
    (0, 26.6, 2, 4),      # 仮東が振る → 6＝下家（席1）から取る
    (0, 43.4, 1, 5),      # 仮東が振る → 6＝下家（席1）が仮親
    (1, 49.6, 4, 6),      # 仮親が振る → 10＝下家（席2）が起家
    (2, 82.0, 3, 4),      # 起家（親）が振る → 7＝対面＝席0の山を割る
]
OYA = 2
def house(roller, v): return (roller + {1: 0, 2: 1, 3: 2, 0: 3}[v % 4]) % 4

def seat_l(s, p):
    """卓の座標 → 席 s の座標"""
    a = -s * math.pi / 2; x, y, z = p
    return Vector((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z))
W_ = lambda s, p: Vector(seat_w(s, tuple(p)))
DOWN = lambda s, rz=0.0: (math.pi, 0, s * math.pi / 2 + rz)
UP = lambda s: (0, 0, s * math.pi / 2)
STAND = lambda s: (math.pi / 2, 0, s * math.pi / 2)

# ---------------- 牌136枚 ----------------
codes = []
for s_ in "mps":
    for n_ in range(1, 10): codes += [f"{s_}{n_}"] * 4
for n_ in range(1, 8): codes += [f"z{n_}"] * 4
for s_ in "mps": codes[codes.index(f"{s_}5")] = f"{s_}5r"
rnd.shuffle(codes)
TILES = [tile(c, (0, 0, Z), None, "down", name=f"T{k:03d}_{c}") for k, c in enumerate(codes)]
# 山: 真ん中を中心に6つの輪。牌の長い辺を外向きに、となりと少しすき間をあける（重ならない）
RINGS = [.035 + .04 * k for k in range(6)]
SLOTS = []      # (輪, 角度)
for k_, r_ in enumerate(RINGS):
    n_ = int(2 * math.pi * r_ / .031); off_ = rnd.uniform(0, 2 * math.pi)
    SLOTS += [(k_, off_ + 2 * math.pi * j / n_) for j in range(n_)]
rnd.shuffle(SLOTS); SLOTS = SLOTS[:136]
JIT = [(rnd.uniform(-.002, .002), rnd.uniform(-.0012, .0012), rnd.uniform(-.05, .05)) for _ in range(136)]
def slot_pose(j, phi=0.0):
    k, a = SLOTS[j]; dr, dt, drz = JIT[j]; r = RINGS[k] + dr; a = a + phi + dt / RINGS[k]
    return Vector((r * math.cos(a), r * math.sin(a), Z + TT)), (math.pi, 0, a - math.pi / 2 + drz)
# 風牌4枚（東南西北）は、並べる人（席0）に近い外の輪から取る
near0 = sorted(range(136), key=lambda j: (-(SLOTS[j][0] >= 4), abs(((SLOTS[j][1] + math.pi / 2 + math.pi) % (2 * math.pi)) - math.pi)))
WIND = {}
for c in ("z1", "z2", "z3", "z4"):
    WIND[c] = next(o for o in TILES if o.name.endswith("_" + c) and o not in WIND.values())
for c, jw in zip(("z1", "z2", "z3", "z4"), near0[:4]):       # 風牌を、その場所の牌と入れかえる
    o = WIND[c]; jo = TILES.index(o); ow = TILES[jw]; TILES[jw], TILES[jo] = o, ow
SLOT_OF = {o.name: j for j, o in enumerate(TILES)}

# ---------------- 動き（キーフレーム）----------------
TR = {o.name: [] for o in TILES}
CUR = {}
def place(o, loc, rot): CUR[o.name] = (Vector(loc), tuple(rot)); TR[o.name] = [(0.0, Vector(loc), tuple(rot), 0.0)]
def near_rot(r0, r1, down=False):
    per = math.pi if down else 2 * math.pi
    return (r1[0], r1[1], r1[2] + per * round((r0[2] - r1[2]) / per))
def move(o, t0, t1, loc, rot, lift=0.0, down=False):
    """持ち上げてから運ぶ（lift＝持ち上げる高さ。はじめにすっと上がり、着くときに下りる＝となりの牌にめりこまない）"""
    l0, r0 = CUR[o.name]; rot = near_rot(r0, rot, down)
    TR[o.name] += [(t0, l0, r0, 0.0), (t1, Vector(loc), rot, lift)]
    CUR[o.name] = (Vector(loc), rot)
def keys_raw(o, ks):
    """(時刻, 位置, 向き) を細かく並べたもの（輪を回す・手で運ぶ）"""
    for t, l, r in ks: TR[o.name].append((t, Vector(l), tuple(r), 0.0))
    CUR[o.name] = (Vector(ks[-1][1]), tuple(ks[-1][2]))
def jump(o, t, loc, rot):
    l0, r0 = CUR[o.name]; TR[o.name] += [(t - 1e-3, l0, r0, 0.0), (t, Vector(loc), tuple(rot), 0.0)]; CUR[o.name] = (Vector(loc), tuple(rot))
def eval_tile(o, t):
    ks = TR[o.name]
    if t <= ks[0][0]: return ks[0][1], ks[0][2]
    for (ta, la, ra, _), (tb, lb, rb, lift) in zip(ks, ks[1:]):
        if ta <= t <= tb:
            u = (t - ta) / max(tb - ta, 1e-6); k = ease(u)
            return la.lerp(lb, k) + Vector((0, 0, lift * math.sqrt(max(0.0, math.sin(math.pi * u))))), tuple(a + (b - a) * k for a, b in zip(ra, rb))
    return ks[-1][1], ks[-1][2]
for j, o in enumerate(TILES): place(o, *slot_pose(j))

# ---------------- 手（席ごと。席の座標）----------------
ARMEV = {s: [] for s in range(4)}
def occ(s, t):
    """その時刻に席 s に座っている人（ARMS の番号）。TSWAP で席1と席3が入れかわる"""
    return {1: 3, 3: 1}.get(s, s) if t >= TSWAP else s
def arm_go(s, keys, lkeys=None): ARMEV[s].append((min(keys[0][0], lkeys[0][0] if lkeys else 1e9), max(keys[-1][0], lkeys[-1][0] if lkeys else 0), keys, lkeys))
def reach_pt(s, p, side="R"):
    """腕が届く所（上体を倒しても届かない所は、その手前まで）"""
    sh = Vector(ARMS[s][side]["sh"]); p = Vector(p); d = p - sh; d.z = 0
    if d.length > 1.06: q = sh + d.normalized() * 1.06; return Vector((q.x, q.y, p.z))
    return p
def hp(t, keys, rest):
    return hand_path(t, [(k, Vector(v) if v is not None else rest) for k, v in keys])
def arms_at(t):
    for s in range(4):
        A = ARMS[occ(s, t)]; R = Vector(A["R"]["rest"]); L = Vector(A["L"]["rest"]); w = R; wl = None
        for (a, b, keys, lk) in ARMEV[s]:
            if a <= t <= b:
                w = hp(t, keys, R) if keys and keys[0][0] <= t <= keys[-1][0] else R
                if lk and lk[0][0] <= t <= lk[-1][0]: wl = hp(t, lk, L)
                break
        pose_body(A, w, wl)
def hand_world(s, t, keys, rest):
    return W_(s, hp(t, keys, rest))

# ---------------- サイコロ（振る人の手前に転がす）----------------
DICE = []
for i_ in range(2):
    bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "lab", "3d", "die.glb"))
    d_ = bpy.context.selected_objects[0]; d_.name = f"die{i_}"; d_.scale = (.016, .016, .016); d_.rotation_mode = "QUATERNION"; d_.location = (0, 0, -1); DICE.append(d_)
FACE = {1: (0, 0, 1), 6: (0, 0, -1), 2: (0, -1, 0), 5: (0, 1, 0), 3: (1, 0, 0), 4: (-1, 0, 0)}      # 目の向き（die.glb を読み込んだ向き）
DIEV = []
for (s, t0, a, b) in ROLLS:
    hand_l = Vector((.13, -.40, HZ + .04))
    land = [W_(s, (.098 + k * .036 + rnd.uniform(-.004, .004), -.312 + rnd.uniform(-.004, .004), Z + .008)) for k in range(2)]
    pl = []
    for k, v in enumerate((a, b)):
        qf = Quaternion((0, 0, 1), rnd.uniform(-.4, .4) + s * math.pi / 2) @ Vector(FACE[v]).rotation_difference(Vector((0, 0, 1)))
        ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.3, .3))).normalized()
        pl.append((W_(s, hand_l + Vector((k * .02 - .01, 0, 0))), land[k], qf, ax, rnd.uniform(3.0, 4.0) * math.pi))
    DIEV.append((t0, t0 + 1.2, s, pl, a + b))
    arm_go(s, [(t0 - .8, None), (t0 - .3, hand_l + Vector((0, -.02, .02))), (t0, hand_l), (t0 + .25, hand_l + Vector((-.02, .07, -.01))), (t0 + .8, None)])
def dice_at(t):
    cur = None
    for ev in DIEV:
        if t >= ev[0] - .35: cur = ev
    for k, d_ in enumerate(DICE):
        if cur is None: d_.location = (0, 0, -1); continue
        t0, t1, s, pl, _ = cur; p0, p1, qf, ax, ang = pl[k]
        if t < t0: d_.location = p0; d_.rotation_quaternion = Quaternion(ax, ang) @ qf; continue
        u = min(1.0, (t - t0) / (t1 - t0)); kx = 1 - (1 - min(1.0, u / .7)) ** 2
        pos = p0.lerp(p1, kx)
        pos.z = p1.z + max(0.0, (p0.z - p1.z) * (1 - min(1.0, u / .3))) + .03 * abs(math.sin(math.pi * min(1.0, u / .5))) * (1 - u)
        d_.location = pos; d_.rotation_quaternion = Quaternion(ax, ang * (1 - ease(u))) @ qf
    if cur and t > cur[1] + 4.0 and not any(ev[0] - .35 <= t for ev in DIEV if ev[0] > cur[0]):
        pass
    return cur

# ---------------- ① 席決め（8〜42秒）: 並べる人＝席0（自分）。自分の手前に4枚を出す ----------------
ROWY = -.292
ROW = [Vector((-.054 + k * .036, ROWY, Z)) for k in range(4)]      # 席0の座標
# 山から1枚ずつ、表にして手前に並べる（左手で左の2枚・右手で右の2枚）
show_order = ["z1", "z2", "z3", "z4"]
for k, c in enumerate(show_order):
    o = WIND[c]; t0 = 9.0 + k * .7; dst = ROW[k]
    move(o, t0, t0 + .6, dst, UP(0), .045)
    src = seat_l(0, CUR[o.name][0]) if False else None
lk = [(8.6, None)]; rk = [(8.6, None)]
for k, c in enumerate(show_order):
    t0 = 9.0 + k * .7; p0 = seat_l(0, TR[WIND[c].name][0][1]); p1 = ROW[k]
    (lk if k < 2 else rk).extend([(t0, (p0.x, p0.y - .02, HZ)), (t0 + .6, (p1.x, p1.y - .025, HZ))])
lk += [(12.4, None)]; rk += [(12.4, None)]
arm_go(0, rk, lk)
# 伏せる（13.4〜14.4）→ 両手で混ぜる（14.8〜17.4。1枚ずつ持ち上げて入れかえる）→ 横一列にそろえる
for k, c in enumerate(show_order): move(WIND[c], 13.4 + k * .15, 13.9 + k * .15, ROW[k], DOWN(0), .03)
arm_go(0, [(13.0, None), (13.4, (.03, ROWY - .03, HZ)), (14.3, (.06, ROWY - .03, HZ)), (14.7, None)], [(13.0, None), (13.4, (-.06, ROWY - .03, HZ)), (14.3, (-.03, ROWY - .03, HZ)), (14.7, None)])
mix = [(14.9, 0, 3), (15.6, 1, 2), (16.3, 0, 1), (17.0, 2, 3)]      # (時刻, 入れかえる2つの場所)
pos_of = {c: k for k, c in enumerate(show_order)}
for (tm, a_, b_) in mix:
    ca = next(c for c, k in pos_of.items() if k == a_); cb = next(c for c, k in pos_of.items() if k == b_)
    move(WIND[ca], tm, tm + .6, ROW[b_], DOWN(0), .05, True); move(WIND[cb], tm, tm + .6, ROW[a_], DOWN(0), .015, True)
    pos_of[ca], pos_of[cb] = b_, a_
perm = sorted(pos_of, key=lambda c: pos_of[c])      # 混ぜたあとの並び（左から）
rk = [(14.5, None)]; lk = [(14.5, None)]
for (tm, a_, b_) in mix:
    rk += [(tm, (ROW[max(a_, b_)].x, ROWY - .02, HZ)), (tm + .6, (ROW[min(a_, b_)].x + .01, ROWY - .02, HZ))]
    lk += [(tm, (ROW[min(a_, b_)].x - .01, ROWY - .03, HZ)), (tm + .6, (ROW[max(a_, b_)].x - .02, ROWY - .03, HZ))]
rk += [(18.0, None)]; lk += [(18.0, None)]
arm_go(0, rk, lk)
# 取る: 席1 → 席2 → 席3 → 席0（2投目の出目6＝下家から・反時計回り）。手をのばして取り、自分の手前で表にする
DRAW = {1: "z4", 2: "z3", 3: "z2", 0: "z1"}      # 席1＝北・席2＝西・席3＝南・席0＝東（東を取った人＝仮東の席のまま）
for j, s in enumerate((1, 2, 3, 0)):
    t0 = 32.0 + j * 1.3; o = WIND[DRAW[s]]
    pick_w = W_(0, ROW[perm.index(DRAW[s])]); pick_l = seat_l(s, pick_w); hand_l = reach_pt(s, pick_l + Vector((0, 0, HZ - Z)))
    dst = W_(s, (-.06, -.31, Z))
    keys = [(t0 - .5, None), (t0, (hand_l.x, hand_l.y - .015, HZ)), (t0 + .7, (-.06, -.335, HZ)), (t0 + 1.2, None)]
    arm_go(s, keys)
    # 牌は手について動く
    ks = []
    for q in range(8):
        tt = t0 + .7 * q / 7; hw = hand_world(s, tt, keys, Vector(ARMS[s]["R"]["rest"])); pw = pick_w.lerp(Vector((hw.x, hw.y, Z + TT)) + (W_(s, (0, .015, 0)) - W_(s, (0, 0, 0))), ease(min(1, q / 2.0)) if q else 0)
        ks.append((tt, pw + Vector((0, 0, .02 * math.sin(math.pi * q / 7))), DOWN(0) if q < 6 else DOWN(s)))
    keys_raw(o, [(t0 - .01, CUR[o.name][0], CUR[o.name][1])] + ks)
    move(o, t0 + .75, t0 + 1.1, dst, UP(s), .03)
# 取った風の席へ（席1＝北と席3＝南が入れかわる）。風牌も一緒に
jump(WIND["z4"], TSWAP, W_(3, (-.06, -.31, Z)), UP(3))
jump(WIND["z2"], TSWAP, W_(1, (-.06, -.31, Z)), UP(1))
# ② 親決めのあと（56〜58秒）、風牌を伏せて山の元の場所へ戻す
for k, c in enumerate(("z1", "z2", "z3", "z4")):
    o = WIND[c]; s = {"z1": 0, "z2": 1, "z3": 2, "z4": 3}[c]
    move(o, 56.0, 56.5, CUR[o.name][0], DOWN(s), .03)
    l_, r_ = slot_pose(SLOT_OF[o.name]); move(o, 56.7 + k * .1, 57.5 + k * .1, l_, r_, .05, True)
    arm_go(s, [(55.6, None), (56.0, (-.06, -.33, HZ)), (56.8, (-.06, -.33, HZ)), (57.4, seat_l(s, l_) + Vector((0, -.02, HZ - Z - TT))), (58.0, None)])

# ---------------- ③ 洗牌（59〜66秒）: 輪ごとに回す（となりの輪と逆向き）。4人が両手で ----------------
SH_A, SH_B = 59.2, 65.6
AMT = [(1.4 if k % 2 == 0 else -1.2) * (1 + .15 * k) for k in range(len(RINGS))]
def phi_at(k, t):
    u = max(0.0, min(1.0, (t - SH_A) / (SH_B - SH_A)))
    return AMT[k] * (ease(u) + .12 * math.sin(3 * math.pi * u))
for j, o in enumerate(TILES):
    k = SLOTS[j][0]; ks = []
    for q in range(33):
        tt = SH_A + (SH_B - SH_A) * q / 32; l_, r_ = slot_pose(j, phi_at(k, tt)); ks.append((tt, l_, near_rot(CUR[o.name][1], r_, True) if q == 0 else r_))
    # 向きは連続させる
    fixed = []; prev = CUR[o.name][1]
    for tt, l_, r_ in ks:
        r2 = near_rot(prev, r_, True); fixed.append((tt, l_, r2)); prev = r2
    keys_raw(o, [(SH_A - .01, CUR[o.name][0], CUR[o.name][1])] + fixed)
for s in range(4):
    rk = [(58.6, None)]; lk = [(58.6, None)]
    for q in range(16):
        tt = SH_A + (SH_B - SH_A) * q / 15; a_ = q * 1.3 + s
        rk.append((tt, (.08 + .05 * math.cos(a_), -.20 + .04 * math.sin(a_), HZ)))
        lk.append((tt, (-.08 + .05 * math.cos(-a_ + 2), -.20 + .04 * math.sin(-a_ + 2), HZ)))
    rk.append((66.2, None)); lk.append((66.2, None)); arm_go(s, rk, lk)

# ---------------- ④ 山積み（67〜81秒）: 1人34枚。左手で左半分・右手で右半分を手前に並べ、上の段も同じ。最後に両手で押し出す ----------------
NST = 17; WP = TW + .0008; WX0 = -(NST - 1) / 2 * WP; WY_B = WY - .036
ang_ = lambda o: (math.atan2(CUR[o.name][0].y, CUR[o.name][0].x) + math.pi / 2) % (2 * math.pi)
srt = sorted(TILES, key=lambda o: (ang_(o) + math.pi / 4) % (2 * math.pi))
WALLT = {}
LO_A, HI_A, PUSH = 67.2, 72.6, 78.0
for s in range(4):
    mine = srt[s * 34:(s + 1) * 34]
    mine.sort(key=lambda o: (seat_l(s, CUR[o.name][0]).y < -.15, seat_l(s, CUR[o.name][0]).x), reverse=False)
    pool = sorted(mine, key=lambda o: seat_l(s, CUR[o.name][0]).length)      # 外の輪（手前）から取る
    lo_tiles, hi_tiles = [None] * NST, [None] * NST
    rk = [(LO_A - .5, None)]; lk = [(LO_A - .5, None)]
    for row, (T0, arr) in enumerate(((LO_A, lo_tiles), (HI_A, hi_tiles))):
        for j in range(9):
            for side, kslot in (("L", j), ("R", NST - 1 - j)):
                if side == "R" and kslot == j: continue
                cand = [o for o in pool if o not in lo_tiles and o not in hi_tiles]
                tx = WX0 + kslot * WP
                o = min(cand, key=lambda o: (seat_l(s, CUR[o.name][0]) - Vector((tx, -.2, 0))).length)
                arr[kslot] = o
                t0 = T0 + j * .55; src = seat_l(s, CUR[o.name][0])
                dst = (tx, WY_B, Z + TT + row * TT)
                move(o, t0 + .12, t0 + .5, W_(s, dst), DOWN(s), .035 + row * .02, True)
                (lk if side == "L" else rk).extend([(t0, (src.x, src.y - .02, HZ)), (t0 + .5, (tx, WY_B - .028, HZ + row * TT))])
        (lk if True else rk).append((T0 + 9 * .55, None)); rk.append((T0 + 9 * .55, None))
    # 押し出す（両手）
    for o in lo_tiles + hi_tiles:
        l_ = seat_l(s, CUR[o.name][0]); move(o, PUSH, PUSH + 1.0, W_(s, (l_.x, WY, l_.z)), DOWN(s), 0, True)
    rk += [(PUSH - .5, None), (PUSH, (.11, WY_B - .03, HZ - .006)), (PUSH + 1.0, (.11, WY - .03, HZ - .006)), (PUSH + 1.5, None)]
    lk += [(PUSH - .5, None), (PUSH, (-.11, WY_B - .03, HZ - .006)), (PUSH + 1.0, (-.11, WY - .03, HZ - .006)), (PUSH + 1.5, None)]
    # 同じ時刻のキーが並ぶと道すじが止まるので、時刻順に
    arm_go(s, sorted(rk, key=lambda x: x[0]), sorted(lk, key=lambda x: x[0]))
    WALLT[s] = (lo_tiles, hi_tiles)

# ---------------- ⑤ 配牌（82〜108秒）: 親（席2）が振って7＝対面（席0）の山。右から7幢を残して割る → 2幢ずつ3回 → チョンチョン ----------------
CUT = 7
def stack(s, k): lo, hi = WALLT[s]; return hi[k], lo[k]      # (上段, 下段)
SPLIT = 90.2
for k in range(NST - CUT, NST):
    for o in stack(0, k):
        l_ = CUR[o.name][0]; move(o, SPLIT, SPLIT + .6, (l_.x + .009, l_.y, l_.z), CUR[o.name][1], 0, True)
arm_go(0, [(SPLIT - .6, None), (SPLIT - .05, (WX0 + (NST - CUT) * WP + .01, WY - .03, HZ)), (SPLIT + .6, (WX0 + (NST - CUT) * WP + .02, WY - .03, HZ)), (SPLIT + 1.1, None)],
       [(SPLIT - .6, None), (SPLIT - .05, (WX0 + (NST - CUT - 1) * WP - .01, WY - .03, HZ)), (SPLIT + .6, (WX0 + (NST - CUT - 1) * WP - .01, WY - .03, HZ)), (SPLIT + 1.1, None)])
DORA_O = stack(0, NST - CUT + 2)[0]      # 割れ目から3幢目の上段
DORA_T = 92.0
l_ = CUR[DORA_O.name][0]; move(DORA_O, DORA_T, DORA_T + .7, (l_.x, l_.y, l_.z - TT), (0, 0, 0), .04)
dx_ = seat_l(0, l_)
arm_go(0, [(DORA_T - .5, None), (DORA_T, (dx_.x, dx_.y - .02, HZ)), (DORA_T + .7, (dx_.x, dx_.y - .03, HZ)), (DORA_T + 1.2, None)])
seq = [(0, k) for k in range(NST - CUT - 1, -1, -1)] + [(s_, k) for s_ in (3, 2, 1) for k in range(NST - 1, -1, -1)]
q = []
for (s_, k) in seq: q += list(stack(s_, k))
HAND = {s: [] for s in range(4)}
TAKERS = [OYA, (OYA + 1) % 4, (OYA + 2) % 4, (OYA + 3) % 4]
def hand_x(n): return (n - 6.5) * HP
def take(s, tiles, t0):
    """腕をのばして山の幢を取り、手もとへ運んで立てる"""
    cw = sum((CUR[o.name][0] for o in tiles), Vector()) / len(tiles)
    cl = seat_l(s, cw); hl = reach_pt(s, Vector((cl.x, cl.y - .022, HZ)))
    n0 = len(HAND[s]); mid = hand_x(n0 + (len(tiles) - 1) / 2)
    keys = [(t0 - .45, None), (t0, (hl.x, hl.y, HZ)), (t0 + .5, (mid, -.37, HZ + .01)), (t0 + .9, None)]
    arm_go(s, keys)
    R0 = Vector(ARMS[occ(s, t0)]["R"]["rest"])
    for o in tiles:
        off = CUR[o.name][0] - cw; r0 = CUR[o.name][1]; ks = [(t0, CUR[o.name][0], r0)]
        for qq in range(1, 6):
            tt = t0 + .5 * qq / 5; hw = hand_world(s, tt, keys, R0); hw.z = Z
            target = Vector((hw.x, hw.y, Z)) + W_(s, (0, .022, 0)) - W_(s, (0, 0, 0)) + off + Vector((0, 0, CUR[o.name][0].z - Z + .012 * math.sin(math.pi * qq / 5)))
            ks.append((tt, CUR[o.name][0].lerp(target, min(1.0, qq / 1.5)) if qq < 2 else target, r0))
        keys_raw(o, ks)
        n = len(HAND[s]); HAND[s].append(o)
        move(o, t0 + .52, t0 + .8, W_(s, (hand_x(n), HY + TT, Z + TL / 2)), STAND(s), .02)
tt = 93.4
for rnd_ in range(3):
    for s in TAKERS:
        take(s, q[:4], tt); q = q[4:]; tt += .75
tt += .4; CHON_T = tt
cc = q[:5]      # チョンチョン: 1幢目上・1幢目下・2幢目上・2幢目下・3幢目上
take(OYA, [cc[0], cc[4]], tt); tt += .8
for s, o in zip(TAKERS[1:], cc[1:4]): take(s, [o], tt); tt += .75
HAI_END = tt + .4

# ---------------- カメラ（見出しのカード＝上の3割・字幕＝下の2割をよけて、動きを真ん中に入れる）----------------
def V(*a): return Vector(a)
CAMS = {
    "ov":   (V(.80, -1.02, 2.05), V(0, .06, .77), 27.0),      # 右手前の高い所から卓の全体
    "sh0":  (V(.30, -.72, 1.46), V(.01, -.20, .77), 30.0),     # 自分（席0）の右肩の上から、自分の手前
    "row0": (V(.30, -.40, 1.36), V(-.01, -.29, .77), 31.0),      # 自分の手前の風牌に寄る（右から。肩ごしだと頭と腕で隠れた）
    "far2": (V(.12, -.06, 1.40), V(.10, .32, .77), 34.0),      # 右の席の上から、対面の手前（振る人の顔とサイコロ）
    "side1": (V(-.20, -.62, 1.46), V(.24, -.02, .77), 30.0),   # 自分の左肩ごしに、下家の手前
    "top":  (V(0, .30, 3.36), V(0, .33, .76), 26.0),            # 真上。卓を画面の下寄り（見出しとサイコロのカードの下）に置いて、4人の席と順番を見せる
    "wall0": (V(.30, -.70, 1.42), V(.12, -.27, .77), 33.0),    # 自分の山（割る所）。数えるあいだは手を出さない
}
CAMK = [(4.0, "ov"), (8.4, "ov"), (9.2, "sh0"), (12.6, "row0"), (17.8, "row0"), (18.4, "far2"), (20.4, "far2"), (21.0, "top"), (25.4, "top"), (25.9, "sh0"), (28.0, "sh0"),
        (28.6, "top"), (31.4, "top"), (31.9, "ov"), (38.0, "ov"), (38.6, "top"), (42.6, "top"), (43.0, "sh0"), (45.0, "sh0"), (45.6, "top"), (49.0, "top"), (49.4, "side1"),
        (51.0, "side1"), (51.6, "top"), (55.4, "top"), (56.0, "ov"), (58.6, "ov"), (59.4, "sh0"), (66.0, "sh0"), (66.8, "ov"), (77.6, "ov"), (78.4, "top"), (81.2, "top"),
        (81.6, "far2"), (83.4, "far2"), (84.0, "top"), (87.0, "top"), (87.6, "wall0"), (92.8, "wall0"), (93.4, "ov"), (108.0, "ov"), (108.8, "top"), (112.0, "top")]
INTRO_END, OUTRO_A = 4.0, 113.0
def cam_vals(nm): return CAMS[nm]
def drone(u, end):
    e = 1 - (1 - max(0.0, min(1.0, u))) ** 1.6
    a1 = math.atan2(end[0].y, end[0].x); r1 = math.hypot(end[0].x, end[0].y)
    a = a1 - math.radians(150) * (1 - e); rr = r1 + (4.9 - r1) * (1 - e); z = end[0].z + (3.3 - end[0].z) * (1 - e)
    return Vector((math.cos(a) * rr, math.sin(a) * rr, z)), V(0, 0, .85).lerp(end[1], e), 26 + (end[2] - 26) * e
def cam_at(t, cam):
    if t < INTRO_END: loc, tgt, lens = drone(t / INTRO_END, CAMS["ov"])
    elif t >= OUTRO_A:
        k = ease(min(1.0, (t - OUTRO_A) / .8)); l1, t1, z1 = drone(1 - (t - OUTRO_A) / (T_END - OUTRO_A), CAMS["ov"])
        l0, t0_, z0 = CAMS["top"]; loc = l0.lerp(l1, k); tgt = t0_.lerp(t1, k); lens = z0 + (z1 - z0) * k
    else:
        loc, tgt, lens = CAMS[CAMK[-1][1]]
        for (ta, ca), (tb, cb) in zip(CAMK, CAMK[1:]):
            if ta <= t <= tb:
                k = ease((t - ta) / (tb - ta)); A, B = CAMS[ca], CAMS[cb]
                loc = A[0].lerp(B[0], k); tgt = A[1].lerp(B[1], k); lens = A[2] + (B[2] - A[2]) * k; break
    cam.data.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()

# ---------------- 1コマ ----------------
from bpy_extras.object_utils import world_to_camera_view
cd_ = bpy.data.cameras.new("tz"); cd_.clip_start = .01; CAMO = bpy.data.objects.new("cam_tz", cd_); add(CAMO); sc.camera = CAMO
PROOT = [bpy.data.objects[f"player{i}"] for i in range(4)]
def pose_at(t):
    for i, pr in enumerate(PROOT):
        seat = {1: 3, 3: 1}.get(i, i) if t >= TSWAP else i
        pr.rotation_euler = (0, 0, seat * math.pi / 2)
    for o in TILES:
        l, rr = eval_tile(o, t); o.location = l; o.rotation_euler = rr
    arms_at(t); ev = dice_at(t); cam_at(t, CAMO)
    return ev
def scr(p):
    v = world_to_camera_view(sc, CAMO, Vector(p)); return [round(v.x, 4), round(1 - v.y, 4), round(v.z, 3)]
def marks(t, ev):
    m = {"t": round(t, 3), "seatf": {s: scr(seat_w(s, (0, -.43, TOP))) for s in range(4)}, "strip": {s: scr(seat_w(s, (-.06, -.31, Z + TT))) for s in range(4)}}
    if ev: m["dt"] = round(t - ev[0], 3); m["dice"] = [scr(d_.location) for d_ in DICE]; m["droll"] = ev[2]
    m["wall0"] = [scr(seat_w(0, (WX0 + k * WP + (.009 if k >= NST - CUT and t > SPLIT + .3 else 0), WY, Z + 2 * TT + .004))) for k in range(NST)]
    m["walls"] = {s: [scr(seat_w(s, (WX0, WY_B if t < PUSH + .5 else WY, Z + 2 * TT))), scr(seat_w(s, (-WX0, WY_B if t < PUSH + .5 else WY, Z + 2 * TT)))] for s in range(4)}
    m["dora"] = scr(DORA_O.location + Vector((0, 0, TT)))
    m["hand"] = {s: scr(seat_w(s, (0, HY, Z + TL + .01))) for s in range(4)}
    m["row"] = [scr(W_(0, r_ + Vector((0, 0, TT)))) for r_ in ROW]
    return m

n = int(T_END * FPS); only = arg("--frames", "")
todo = [int(x) for x in only.split(",")] if only else range(n)
allm = []
for f in range(n):
    ev = pose_at(f / FPS); bpy.context.view_layer.update(); allm.append(marks(f / FPS, ev))
json.dump({"fps": FPS, "frames": allm, "rolls": [[s, t0, a, b, house(s, a + b)] for (s, t0, a, b) in ROLLS], "oya": OYA, "tswap": TSWAP,
           "split": SPLIT, "dora_t": DORA_T, "push": PUSH, "chon": CHON_T, "hai_end": HAI_END, "outro": OUTRO_A, "end": T_END},
          open(os.path.join(OUT, "tz_marks.json"), "w"), ensure_ascii=False)
print("MARKS", n, "HAI_END", round(HAI_END, 2), flush=True)
if "--marksonly" in sys.argv: sys.exit(0)
for f in todo:
    pose_at(f / FPS)
    shoot(os.path.join(OUT, f"f{f:04d}.png"), "FRAME", f, CAMO)
sys.exit(0)

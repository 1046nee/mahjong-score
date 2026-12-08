# -*- coding: utf-8 -*-
"""家で麻雀を始めるとき（手積み）: 席決め → 親決め（2度振り）→ 洗牌 → 山積み → 配牌（開門をふくむ）。2026-12-07 ユーザーの指定で1本に。
scene.py --scene tezumi --anim から読み込む（scene.py の部品・選手・卓をそのまま使う。牌は build_tiles を使わず、ここで136枚を動かす）。
手順の正は docs/video-3d.md「手積みの所作で確かめたこと」（最高位戦日本プロ麻雀協会の競技規定）。
決まり（2026-12-07 ユーザーの指定）:
  - 牌どうしを重ねない・埋めない（山は輪に並べ、内側の輪ほど少なく。混ぜるときは輪ごと回す。運ぶ牌は持ち上げてから動かし、山の上を越えるときは山より高く）
  - 手が牌を貫通しない（手の高さは、その下にある牌の上＋手の厚み。押し出すときは山のうしろの面に指先をつける）
  - 混ぜる・手前に並べる・押し出すは両手。取るときは腕をのばす（上体を倒して届かせる）
  - 東南西北は、はじめから表向きで自分の手前に置いておく。サイコロは振る人の手前に転がす
  - 並べる・数えるところは手早く（長引かせない）
時刻は tezumi_clip.py の台本（字幕・カード）と合わせる。
書き出すもの: OUT/f0000.png〜 と OUT/tz_marks.json（札をのせる場所。tools/b3d/tezumi_clip.py が使う）
"""
import json, random
from mathutils import Quaternion

Z = TOP + .0005
HZ = TOP + TL + .012                 # 手の高さ（寝かせた牌・山の牌の上）
HZW = Z + 2 * TT + .024              # 2段の山の上に手を置く高さ
HZC = Z + 3 * TT + .03               # 取った幢を持って山の上を越える高さ
HAND_R = .028                        # 手のひらの厚みの半分（＋少しのすき間）
rnd = random.Random(20261207)
for nm_ in ("console", "console_led"):      # 手積みの卓なので、真ん中の自動卓の台は出さない
    if nm_ in bpy.data.objects: hide_tree(bpy.data.objects[nm_])
for A_ in ARMS: A_["lean_max"] = .66      # 向かいの山まで手をのばす

# ---------------- 時刻（秒）----------------
T_END = 96.4
OUTRO_A = 93.4
TSWAP = 31.0                          # 取った風の席へ移る（暗転のあいだに入れかえる）
ROLLS = [  # (振る席, 時刻, 目1, 目2)。出目の家: 振った人を1として反時計回り（5・9 自分／2・6・10 下家／3・7・11 対面／4・8・12 上家）
    (2, 14.4, 3, 4),      # 並べた人（席0）の対面が振る → 7＝対面＝席0が仮東
    (0, 20.4, 2, 4),      # 仮東が振る → 6＝下家（席1）から取る
    (0, 34.0, 1, 5),      # 仮東が振る → 6＝下家（席1）が仮親
    (1, 39.4, 4, 6),      # 仮親が振る → 10＝下家（席2）が起家
    (2, 62.6, 3, 4),      # 起家（親）が振る → 7＝対面＝席0の山を割る
]
COUNT_WIN = [(16.4, 19.4), (22.4, 25.0), (36.0, 38.6), (41.4, 44.6), (64.6, 67.2)]      # 真上から数える時間（このあいだカメラは top）
OYA = 2
def house(roller, v): return (roller + {1: 0, 2: 1, 3: 2, 0: 3}[v % 4]) % 4

def seat_l(s, p):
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
# 風牌4枚（東南西北の1枚ずつ）は、はじめから表向きで自分（席0）の手前に置く。のこりの132枚が山
WIND = {}
for c in ("z1", "z2", "z3", "z4"):
    WIND[c] = next(o for o in TILES if o.name.endswith("_" + c) and o not in WIND.values())
HEAP = [o for o in TILES if o not in WIND.values()]
# 山: 真ん中を中心に6つの輪。牌の長い辺を外向きに。輪の数は内側のふち（牌の内の端）で、となりとすき間ができる数にする（内側の輪で牌が重なった）
RINGS = [.04 + .04 * k for k in range(6)]
SLOTS = []      # (輪, 角度)
for k_, r_ in enumerate(RINGS):
    n_ = int(2 * math.pi * (r_ - TL / 2) / .0305); off_ = rnd.uniform(0, 2 * math.pi)
    SLOTS += [(k_, off_ + 2 * math.pi * j / n_) for j in range(n_)]
rnd.shuffle(SLOTS)
FREE = SLOTS[len(HEAP):]      # 空いている場所（あとで風牌を戻す）
JIT = [(rnd.uniform(-.0015, .0015), rnd.uniform(-.001, .001), rnd.uniform(-.04, .04)) for _ in range(len(SLOTS))]
def slot_pose(j, phi=0.0):
    k, a = SLOTS[j]; dr, dt, drz = JIT[j]; r = RINGS[k] + dr; a = a + phi + dt / RINGS[k]
    return Vector((r * math.cos(a), r * math.sin(a), Z + TT)), (math.pi, 0, a - math.pi / 2 + drz)
SLOT_OF = {o.name: j for j, o in enumerate(HEAP)}

# ---------------- 動き（キーフレーム）----------------
TR = {o.name: [] for o in TILES}
CUR = {}
def place(o, loc, rot): CUR[o.name] = (Vector(loc), tuple(rot)); TR[o.name] = [(0.0, Vector(loc), tuple(rot), 0.0)]
def near_rot(r0, r1, down=False):
    per = math.pi if down else 2 * math.pi
    return (r1[0], r1[1], r1[2] + per * round((r0[2] - r1[2]) / per))
SND = []      # 音（時刻, 種類）。tezumi_clip.py が鳴らす（2026-12-07 ユーザーの指定「音も入れて」）
def move(o, t0, t1, loc, rot, lift=0.0, down=False):
    """持ち上げてから運ぶ（lift＝持ち上げる高さ。はじめにすっと上がり、着くときに下りる＝となりの牌にめりこまない）"""
    l0, r0 = CUR[o.name]; rot = near_rot(r0, rot, down)
    if t1 > 4.0 and (Vector(loc) - l0).length > .004: SND.append((round(t1, 2), "clackt" if Vector(loc).z > Z + TT * 1.5 else "clack"))      # 置いた瞬間
    TR[o.name] += [(t0, l0, r0, 0.0), (t1, Vector(loc), rot, lift)]
    CUR[o.name] = (Vector(loc), rot)
def keys_raw(o, ks):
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
for j, o in enumerate(HEAP): place(o, *slot_pose(j))
ROWY = -.296
ROW = [Vector((-.054 + k * .036, ROWY, Z)) for k in range(4)]      # 席0の座標
for k, c in enumerate(("z1", "z2", "z3", "z4")): place(WIND[c], W_(0, ROW[k]), UP(0))

# ---------------- 手（席ごと。席の座標）----------------
ARMEV = {s: [] for s in range(4)}
def occ(s, t):
    """その時刻に席 s に座っている人（ARMS の番号）。TSWAP で席1と席3が入れかわる"""
    return {1: 3, 3: 1}.get(s, s) if t >= TSWAP else s
def arm_go(s, keys, lkeys=None): ARMEV[s].append((min(keys[0][0], lkeys[0][0] if lkeys else 1e9), max(keys[-1][0], lkeys[-1][0] if lkeys else 0), keys, lkeys))
def reach_pt(s, p, side="R"):
    sh = Vector(ARMS[s][side]["sh"]); p = Vector(p); d = p - sh; d.z = 0
    if d.length > 1.16: q = sh + d.normalized() * 1.16; return Vector((q.x, q.y, p.z))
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
def hand_world(s, t, keys, rest): return W_(s, hp(t, keys, rest))

# ---------------- サイコロ（振る人の手前に転がす）----------------
DICE = []
for i_ in range(2):
    bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "lab", "3d", "die.glb"))
    d_ = bpy.context.selected_objects[0]; d_.name = f"die{i_}"; d_.scale = (.016, .016, .016); d_.rotation_mode = "QUATERNION"; d_.location = (0, 0, -1); DICE.append(d_)
FACE = {1: (0, 0, 1), 6: (0, 0, -1), 2: (0, -1, 0), 5: (0, 1, 0), 3: (1, 0, 0), 4: (-1, 0, 0)}
DIEV = []
for (s, t0, a, b) in ROLLS:
    hand_l = Vector((.14, -.40, HZ + .04)) if t0 < 60 else Vector((.14, -.40, HZW + .02))
    land = [W_(s, (.11 + k * .036 + rnd.uniform(-.003, .003), (-.318 if t0 < 60 else -.20) + rnd.uniform(-.003, .003), Z + .008)) for k in range(2)]      # 山を積んだあとは、山の内側（自分の山の前）に
    pl = []
    for k, v in enumerate((a, b)):
        qf = Quaternion((0, 0, 1), rnd.uniform(-.4, .4) + s * math.pi / 2) @ Vector(FACE[v]).rotation_difference(Vector((0, 0, 1)))
        ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.3, .3))).normalized()
        pl.append((W_(s, hand_l + Vector((k * .02 - .01, 0, 0))), land[k], qf, ax, rnd.uniform(3.0, 4.0) * math.pi))
    DIEV.append((t0, t0 + 1.0, s, pl, a + b))
    arm_go(s, [(t0 - .6, None), (t0 - .2, hand_l + Vector((0, -.02, .02))), (t0, hand_l), (t0 + .2, hand_l + Vector((-.02, .06, -.005))), (t0 + .6, None)])
def dice_at(t):
    cur = None
    for ev in DIEV:
        if t >= ev[0] - .3: cur = ev
    for k, d_ in enumerate(DICE):
        if cur is None or (t > cur[1] + 6.0): d_.location = (0, 0, -1); continue      # 数え終わったら片づける
        t0, t1, s, pl, _ = cur; p0, p1, qf, ax, ang = pl[k]
        if t < t0: d_.location = p0; d_.rotation_quaternion = Quaternion(ax, ang) @ qf; continue
        u = min(1.0, (t - t0) / (t1 - t0)); kx = 1 - (1 - min(1.0, u / .7)) ** 2
        pos = p0.lerp(p1, kx)
        pos.z = p1.z + max(0.0, (p0.z - p1.z) * (1 - min(1.0, u / .3))) + .025 * abs(math.sin(math.pi * min(1.0, u / .5))) * (1 - u)
        d_.location = pos; d_.rotation_quaternion = Quaternion(ax, ang * (1 - ease(u))) @ qf
    return cur

# ---------------- ① 席決め（8.4〜32.4秒）----------------
# 伏せる（10.4〜11.0。両手で2枚ずつ）→ 3回入れかえて混ぜる（11.2〜13.0。1枚を持ち上げて、もう1枚は滑らせる）
for k, c in enumerate(("z1", "z2", "z3", "z4")): move(WIND[c], 10.5 + (k % 2) * .2, 10.9 + (k % 2) * .2, W_(0, ROW[k] + Vector((0, 0, TT))), DOWN(0), .03)
arm_go(0, [(10.1, None), (10.5, (ROW[2].x, ROWY - .045, HZ + .03)), (11.1, (ROW[3].x, ROWY - .045, HZ + .03)), (11.3, None)],
       [(10.1, None), (10.5, (ROW[0].x, ROWY - .045, HZ + .03)), (11.1, (ROW[1].x, ROWY - .045, HZ + .03)), (11.3, None)])
mix = [(11.4, 0, 3), (12.0, 1, 2), (12.6, 0, 1)]
pos_of = {c: k for k, c in enumerate(("z1", "z2", "z3", "z4"))}
for (tm, a_, b_) in mix:
    ca = next(c for c, k in pos_of.items() if k == a_); cb = next(c for c, k in pos_of.items() if k == b_)
    move(WIND[ca], tm, tm + .5, W_(0, ROW[b_] + Vector((0, 0, TT))), DOWN(0), .056, True)
    move(WIND[cb], tm, tm + .5, W_(0, ROW[a_] + Vector((0, 0, TT))), DOWN(0), .026, True)      # 2枚とも持ち上げる（高さを変えて、すれちがう。間の牌の上を通る）
    pos_of[ca], pos_of[cb] = b_, a_
perm = sorted(pos_of, key=lambda c: pos_of[c])
rk = [(11.1, None)]; lk = [(11.1, None)]
for (tm, a_, b_) in mix:
    rk += [(tm, (ROW[max(a_, b_)].x, ROWY - .05, HZ + .02)), (tm + .5, (ROW[min(a_, b_)].x + .012, ROWY - .05, HZ + .04))]      # 手は牌の手前・上（持ち上げた牌に当たらない）
    lk += [(tm, (ROW[min(a_, b_)].x - .012, ROWY - .052, HZ + .02)), (tm + .5, (ROW[max(a_, b_)].x - .02, ROWY - .052, HZ + .02))]
rk += [(13.4, None)]; lk += [(13.4, None)]
arm_go(0, rk, lk)
# 取る: 席1 → 席2 → 席3 → 席0（2投目の出目6＝下家から・反時計回り）。腕をのばして取り、自分の手前で表にする
DRAW = {1: "z4", 2: "z3", 3: "z2", 0: "z1"}      # 席1＝北・席2＝西・席3＝南・席0＝東（東を取った人＝仮東の席のまま）
DRAW_T = {}
for j, s in enumerate((1, 2, 3, 0)):
    t0 = 25.4 + j * .85; o = WIND[DRAW[s]]; DRAW_T[s] = t0
    pick_w = CUR[o.name][0]; pick_l = seat_l(s, pick_w); hand_l = reach_pt(s, Vector((pick_l.x, pick_l.y, HZ)))
    car_l = Vector((-.06, -.36, HZ + .02)); dst = W_(s, (-.06, -.318, Z))
    car_l.z = HZ + .045
    keys = [(t0 - .4, None), (t0, hand_l), (t0 + .1, hand_l + Vector((0, 0, .035))), (t0 + .45, car_l), (t0 + .8, None)]      # 取ったら、まず真上に（となりの山の牌に当たらない）
    arm_go(s, keys)
    R0 = Vector(ARMS[s]["R"]["rest"]); ks = [(t0, pick_w, CUR[o.name][1])]; HW0 = hand_world(s, t0, keys, R0)
    for tt in (t0 + .05, t0 + .1, t0 + .2, t0 + .3, t0 + .38, t0 + .45):      # 牌は手について動く（手が動いた分だけ）
        hw = hand_world(s, tt, keys, R0)
        ks.append((tt, pick_w + (hw - HW0), DOWN(0) if s in (0, 2) else DOWN(s)))
    keys_raw(o, ks)
    move(o, t0 + .45, t0 + .75, dst, UP(s), .015)
# 取った風の席へ（席1＝北と席3＝南が入れかわる）。風牌も一緒に
jump(WIND["z4"], TSWAP, W_(3, (-.06, -.318, Z)), UP(3))
jump(WIND["z2"], TSWAP, W_(1, (-.06, -.318, Z)), UP(1))
# ② 親決めのあと（43.0〜44.6）、風牌を伏せて山の空いている所へ戻す（両手で）
for k, c in enumerate(("z1", "z2", "z3", "z4")):
    o = WIND[c]; s = {"z1": 0, "z2": 1, "z3": 2, "z4": 3}[c]
    j_ = SLOTS.index(min(FREE, key=lambda sl: abs(((sl[1] - (s * math.pi / 2 - math.pi / 2) + math.pi) % (2 * math.pi)) - math.pi) + sl[0] * -.3)); FREE.remove(SLOTS[j_])
    SLOT_OF[o.name] = j_; l_, r_ = slot_pose(j_)
    move(o, 44.8, 45.2, CUR[o.name][0] + Vector((0, 0, TT)), DOWN(s), .025)
    move(o, 45.4, 46.1, l_, r_, .04, True)
    ll = seat_l(s, l_)
    arm_go(s, [(44.5, None), (44.8, (-.06, -.36, HZ + .03)), (45.4, (-.06, -.36, HZ + .04)), (46.1, (ll.x, ll.y - .03, HZ + .02)), (46.5, None)])
HEAP = HEAP + [WIND[c] for c in ("z1", "z2", "z3", "z4")]

# ---------------- ③ 洗牌（45.4〜50.6）: 輪ごとに回す（となりの輪と逆向き）。4人が両手で ----------------
SH_A, SH_B = 47.2, 52.4
AMT = [(1.3 if k % 2 == 0 else -1.1) * (1 + .15 * k) for k in range(len(RINGS))]
def phi_at(k, t):
    u = max(0.0, min(1.0, (t - SH_A) / (SH_B - SH_A)))
    return AMT[k] * (ease(u) + .12 * math.sin(3 * math.pi * u))
for o in HEAP:
    j = SLOT_OF[o.name]; k = SLOTS[j][0]; fixed = []; prev = CUR[o.name][1]
    for q in range(41):
        tt = SH_A + (SH_B - SH_A) * q / 40; l_, r_ = slot_pose(j, phi_at(k, tt)); r2 = near_rot(prev, r_, True); fixed.append((tt, l_, r2)); prev = r2
    keys_raw(o, [(SH_A - .01, CUR[o.name][0], CUR[o.name][1])] + fixed)
for s in range(4):
    rk = [(46.8, None)]; lk = [(46.8, None)]
    for q in range(14):
        tt = SH_A + (SH_B - SH_A) * q / 13; a_ = q * 1.3 + s
        rk.append((tt, (.08 + .05 * math.cos(a_), -.20 + .04 * math.sin(a_), HZ + .006)))
        lk.append((tt, (-.08 + .05 * math.cos(-a_ + 2), -.20 + .04 * math.sin(-a_ + 2), HZ + .006)))
    rk.append((52.8, None)); lk.append((52.8, None)); arm_go(s, rk, lk)

# ---------------- ④ 山積み（51〜60）: 1人34枚。左手で左半分・右手で右半分を手前に並べ、上の段も同じ。最後に両手で押し出す ----------------
NST = 17; WP = TW + .0008; WX0 = -(NST - 1) / 2 * WP; WY_B = WY - .036
ang_ = lambda o: (math.atan2(CUR[o.name][0].y, CUR[o.name][0].x) + math.pi / 2) % (2 * math.pi)
srt = sorted(HEAP, key=lambda o: (ang_(o) + math.pi / 4) % (2 * math.pi))
WALLT = {}
LO_A, HI_A, PUSH, DT_ST = 53.2, 56.2, 59.2, .3
FING = .072      # 手のひらの中心から指先まで
for s in range(4):
    pool = srt[s * 34:(s + 1) * 34]
    lo_tiles, hi_tiles = [None] * NST, [None] * NST
    rk = [(LO_A - .4, None)]; lk = [(LO_A - .4, None)]
    for row, (T0, arr) in enumerate(((LO_A, lo_tiles), (HI_A, hi_tiles))):
        for j in range(9):
            for side, kslot in (("L", j), ("R", NST - 1 - j)):
                if side == "R" and kslot == j: continue
                cand = [o for o in pool if o not in lo_tiles and o not in hi_tiles]
                tx = WX0 + kslot * WP
                o = min(cand, key=lambda o: (seat_l(s, CUR[o.name][0]) - Vector((tx, -.2, 0))).length)
                arr[kslot] = o
                t0 = T0 + j * DT_ST; src = seat_l(s, CUR[o.name][0])
                move(o, t0 + .06, t0 + DT_ST, W_(s, (tx, WY_B, Z + TT + row * TT)), DOWN(s), (.03 if side == "L" else .056) + row * .02, True)      # 左手と右手の牌は高さを変える（運ぶ道がまじわっても当たらない）
                (lk if side == "L" else rk).extend([(t0, (src.x, src.y - .03, HZ + .004)), (t0 + DT_ST - .02, (tx, WY_B - .03, HZ + row * TT + .004))])
        lk.append((T0 + 9 * DT_ST + .1, None)); rk.append((T0 + 9 * DT_ST + .1, None))
    for o in lo_tiles + hi_tiles:
        l_ = seat_l(s, CUR[o.name][0]); move(o, PUSH + .3, PUSH + .9, W_(s, (l_.x, WY, l_.z)), DOWN(s), 0, True)
    back0 = WY_B - TL / 2 - FING; back1 = WY - TL / 2 - FING      # 指先を山のうしろの面に
    hz_p = Z + TT + .006
    rk += [(PUSH - .2, None), (PUSH + .3, (.11, back0, hz_p)), (PUSH + .9, (.11, back1, hz_p)), (PUSH + 1.3, None)]
    lk += [(PUSH - .2, None), (PUSH + .3, (-.11, back0, hz_p)), (PUSH + .9, (-.11, back1, hz_p)), (PUSH + 1.3, None)]
    arm_go(s, sorted(rk, key=lambda x: x[0]), sorted(lk, key=lambda x: x[0]))
    WALLT[s] = (lo_tiles, hi_tiles)

# ---------------- ⑤ 配牌（60〜82.4）: 親（席2）が振って7＝対面（席0）の山。右から7幢を残して割る → 2幢ずつ3回 → チョンチョン ----------------
CUT = 7
def stack(s, k): lo, hi = WALLT[s]; return hi[k], lo[k]
SPLIT = 69.4
for k in range(NST - CUT, NST):
    for o in stack(0, k):
        l_ = CUR[o.name][0]; move(o, SPLIT, SPLIT + .5, (l_.x + .009, l_.y, l_.z), CUR[o.name][1], 0, True)
xs = WX0 + (NST - CUT) * WP
arm_go(0, [(SPLIT - .5, None), (SPLIT - .05, (xs + .01, WY - .006, HZW)), (SPLIT + .5, (xs + .019, WY - .006, HZW)), (SPLIT + .85, None)],
       [(SPLIT - .5, None), (SPLIT - .05, (xs - WP - .01, WY - .006, HZW)), (SPLIT + .5, (xs - WP - .01, WY - .006, HZW)), (SPLIT + .85, None)])
DORA_O = stack(0, NST - CUT + 2)[0]
DORA_T = 70.6
l_ = CUR[DORA_O.name][0]; move(DORA_O, DORA_T, DORA_T + .6, (l_.x, l_.y, l_.z - TT), (0, 0, 0), .045)
dx_ = seat_l(0, l_)
arm_go(0, [(DORA_T - .35, None), (DORA_T, (dx_.x, dx_.y - .03, HZW + .01)), (DORA_T + .3, (dx_.x, dx_.y - .05, HZW + .06)), (DORA_T + .7, None)])
seq = [(0, k) for k in range(NST - CUT - 1, -1, -1)] + [(s_, k) for s_ in (3, 2, 1) for k in range(NST - 1, -1, -1)]
q = []
for (s_, k) in seq: q += list(stack(s_, k))
HAND = {s: [] for s in range(4)}
TAKERS = [OYA, (OYA + 1) % 4, (OYA + 2) % 4, (OYA + 3) % 4]
def hand_x(n): return (n - 6.5) * HP
def take(s, tiles, t0):
    """腕をのばして山の幢の上に手を置き、持ち上げて山の上を越えて手もとへ運ぶ（運ぶあいだに、まとまりのまま自分の向きへ回す）。
    下の段から1枚ずつ、自分の手牌の場所の真上へ動かしてから、まっすぐ下ろして立てる（となりの牌にめりこまない）"""
    cw = sum((CUR[o.name][0] for o in tiles), Vector()) / len(tiles)
    cl = seat_l(s, cw); top = max(CUR[o.name][0].z for o in tiles)
    hl = reach_pt(s, Vector((cl.x, cl.y - .006, top + HAND_R)))
    n0 = len(HAND[s]); mid = hand_x(n0 + (len(tiles) - 1) / 2)
    carry = Vector((mid, -.375, HZC + .05))
    keys = [(t0 - .35, None), (t0, hl), (t0 + .12, hl + Vector((0, 0, 2 * TT + .008))),      # まず真上に、となりの幢より高く持ち上げる
            (t0 + .45, carry), (t0 + 1.05, carry + Vector((0, -.01, .01))), (t0 + 1.4, None)]
    arm_go(s, keys)
    R0 = Vector(ARMS[occ(s, t0)]["R"]["rest"]); HL_W = hand_world(s, t0, keys, R0)
    wrap = lambda a: math.atan2(math.sin(a), math.cos(a))
    # 伏せた牌は z の回りに180度回しても同じ形。まとまりを回す量（dz）が小さくなるほうに、はじめの向きをそろえる
    b0 = CUR[tiles[0].name][1][2]; tgt = s * math.pi / 2
    d1, d2 = wrap(tgt - b0), wrap(tgt - b0 - math.pi)
    base = b0 + (math.pi if abs(d2) < abs(d1) else 0.0); dz = min(d1, d2, key=abs)
    END = {}
    for o in tiles:
        rold = CUR[o.name][1]; r0 = (rold[0], rold[1], base)      # 向きのそろえは一瞬で（同じ形なので見た目は変わらない）
        off = CUR[o.name][0] - cw; off.z = CUR[o.name][0].z - top; ks = [(t0 - .002, CUR[o.name][0], rold), (t0, CUR[o.name][0], r0)]
        for tt in [t0 + .06, t0 + .12] + [t0 + .12 + .33 * qq / 5 for qq in range(1, 6)]:
            hw = hand_world(s, tt, keys, R0); al = dz * ease(max(0.0, (tt - t0 - .12) / .33))
            ox = off.x * math.cos(al) - off.y * math.sin(al); oy = off.x * math.sin(al) + off.y * math.cos(al)
            dv = hw - HL_W      # 手が動いた分だけ動かす（はじめは真上へ持ち上げる。横にずれると、となりの幢にめりこんだ）
            ks.append((tt, Vector((cw.x + ox + dv.x, cw.y + oy + dv.y, CUR[o.name][0].z + dv.z)), (r0[0], r0[1], r0[2] + al)))
        keys_raw(o, ks); END[o.name] = ks[-1]
    # 置く順と場所: 下の段から。左の牌を左の場所へ
    lay = sorted(tiles, key=lambda o: (round(END[o.name][1].z, 3), seat_l(s, END[o.name][1]).x))
    slots = {o.name: n0 + i for i, o in enumerate(lay)}
    for o in tiles: HAND[s].append(None)
    for o in tiles: HAND[s][slots[o.name]] = o
    groups = {}
    for o in lay: groups.setdefault(round(END[o.name][1].z, 3), []).append(o)
    tq = t0 + .48
    for zz in sorted(groups):
        g = groups[zz]; shift = sum(hand_x(slots[o.name]) - seat_l(s, END[o.name][1]).x for o in g)
        for o in (sorted(g, key=lambda o: -seat_l(s, END[o.name][1]).x) if shift > 0 else g):
            e = seat_l(s, END[o.name][1]); x_ = hand_x(slots[o.name])
            move(o, tq, tq + .08, W_(s, (x_, e.y, e.z)), (math.pi, 0, s * math.pi / 2), 0, True)
            move(o, tq + .08, tq + .22, W_(s, (x_, HY + TT, Z + TL / 2)), STAND(s), 0)
            tq += .07
TAKE_EV = []      # (時刻, 取る席)。tezumi_clip.py が「いま取っている人」を光らせる
tt = 72.6
for rnd_ in range(3):
    for s in TAKERS:
        take(s, q[:4], tt); TAKE_EV.append((tt, s)); q = q[4:]; tt += .5
CHON_LAB = tt + .2      # チョンチョンの5枚に「だれが取るか」の札を出す（横からの画角）
tt += 1.4; CHON_T = tt
cc = q[:5]      # チョンチョン: 1幢目上・1幢目下・2幢目上・2幢目下・3幢目上
CHON_TILES = list(cc)
CHON_WHO = [OYA, TAKERS[1], TAKERS[2], TAKERS[3], OYA]
take(OYA, [cc[0], cc[4]], tt); TAKE_EV.append((tt, OYA)); tt += 1.0      # ゆっくり（だれがどこを取るか見えるように）
for s, o in zip(TAKERS[1:], cc[1:4]): take(s, [o], tt); TAKE_EV.append((tt, s)); tt += .9
HAI_END = tt + .4
# ゲームスタート: 親は14枚あるので、山から取らずに1枚切って始める（多牌に注意）
GS_A = HAI_END + 1.6; DISC_T = GS_A + 2.4
dtile = HAND[OYA][-1]
move(dtile, DISC_T, DISC_T + .6, W_(OYA, (RX0, RY, Z)), UP(OYA), .05)
dl = seat_l(OYA, CUR[dtile.name][0])
arm_go(OYA, [(DISC_T - .4, None), (DISC_T, (hand_x(13), HY - .01, HZW + .01)), (DISC_T + .6, (RX0, RY - .03, HZ + .01)), (DISC_T + 1.0, None)])
SUM_A = DISC_T + 2.6

# ---------------- カメラ ----------------
# 名前: (位置, 見る点, レンズ, 画面の上の向き)。席ごとの画角は、その席の座標で書いて卓の座標へ回す（振る人・親の目線にそろえる。2026-12-07 ユーザーの指定）
def V(*a): return Vector(a)
UPZ = V(0, 0, 1)
CAMS = {
    "ov":   (V(.80, -1.02, 2.05), V(0, .06, .77), 27.0, UPZ),      # 右手前の高い所から卓の全体
    "row0": (V(.30, -.40, 1.36), V(-.01, -.29, .77), 31.0, UPZ),    # 自分の手前の風牌に寄る
}
def seat_cam(nm, s, loc, tgt, lens, up=None):
    CAMS[nm] = (W_(s, loc), W_(s, tgt), lens, (W_(s, up) - W_(s, (0, 0, 0))).normalized() if up else UPZ)
for s in range(4):
    seat_cam(f"roll{s}", s, (.16, .50, 1.30), (.03, -.42, 1.10), 22.0)        # 振る人の正面の少し右の上から（顔・振る手・手前に転がるサイコロ）
    seat_cam(f"dice{s}", s, (.13, -.44, 1.00), (.128, -.318, .77), 44.0)      # 止まったサイコロの目に寄る
    seat_cam(f"top{s}", s, (0, .30, 3.36), (0, .33, .76), 26.0, (0, 1, 0))     # 真上。振った人を画面の下に（振った人＝1から数える）
seat_cam("rollE", OYA, (.16, .50, 1.32), (.03, -.40, 1.10), 22.0)            # 山を積んだあとの親のサイコロ（山の内側に転がす）
seat_cam("diceE", OYA, (.13, -.34, 1.00), (.128, -.20, .77), 44.0)
seat_cam("povO", OYA, (.20, -.74, 1.58), (0, .12, .77), 29.0)                # 親の目線で卓の全体（配牌）
seat_cam("wallO", OYA, (-.06, -.26, 1.26), (-.10, .26, .77), 30.0)          # 親の目線で、対面の山の割る所（持ち主から見て右＝親から見て左）
seat_cam("handO", OYA, (.30, -.70, 1.40), (.0, -.22, .77), 30.0)             # 親の肩の上から、親の手牌と河（ゲームスタート）
# チョンチョン: 横から（山の内側の低い所から）。取る5枚の真ん中を見る
cc_c = sum((eval_tile(o, CHON_LAB)[0] for o in CHON_TILES), Vector()) / 5
nrm = V(-cc_c.x, -cc_c.y, 0).normalized(); side = V(-nrm.y, nrm.x, 0)
CAMS["chon"] = (cc_c + nrm * .34 + side * .10 + V(0, 0, .13), cc_c + V(0, 0, .012), 36.0, UPZ)
CW = dict(zip([r[1] for r in ROLLS], COUNT_WIN))
CAMK = [(4.0, "ov"), (8.4, "ov"), (9.2, "row0"), (13.0, "row0")]
for (s, t0, a, b) in ROLLS:
    late = t0 > 60; wa, wb = CW[t0]
    CAMK += [(t0 - .7, "rollE" if late else f"roll{s}"), (t0 + .9, "rollE" if late else f"roll{s}"), (t0 + 1.2, "diceE" if late else f"dice{s}"),
             (wa - .3, "diceE" if late else f"dice{s}"), (wa, f"top{s}"), (wb, f"top{s}")]
    if t0 == 20.4: CAMK += [(25.2, "ov"), (28.8, "ov"), (29.2, "top0"), (33.0, "top0")]      # 取る → 席へ
    if t0 == 39.4: CAMK += [(45.0, "ov"), (46.8, "ov"), (47.4, "top0"), (52.6, "top0")      # 洗牌は真上から（2026-12-07 ユーザーの指定）
                           , (53.2, "ov"), (59.4, "ov"), (59.8, "top0"), (61.4, "top0")]      # 戻す → 洗牌 → 山積み
    if t0 == 62.6: CAMK += [(67.6, "wallO"), (72.2, "wallO"), (72.6, f"top{OYA}"), (75.0, f"top{OYA}"), (75.5, "povO"),      # 取りはじめは真上から（親が画面の下。2026-12-07 ユーザーの指定）
                            (CHON_LAB - .3, "povO"), (CHON_LAB, "chon"), (HAI_END - .2, "chon"),
                            (HAI_END + .3, f"top{OYA}"), (GS_A - .2, f"top{OYA}"), (GS_A + .3, "handO"), (OUTRO_A, "handO")]
CAMK.sort(key=lambda x: x[0])
INTRO_END = 4.0
def drone(u, end):
    e = 1 - (1 - max(0.0, min(1.0, u))) ** 1.6
    a1 = math.atan2(end[0].y, end[0].x); r1 = math.hypot(end[0].x, end[0].y)
    a = a1 - math.radians(150) * (1 - e); rr = r1 + (4.9 - r1) * (1 - e); z = end[0].z + (3.3 - end[0].z) * (1 - e)
    return Vector((math.cos(a) * rr, math.sin(a) * rr, z)), V(0, 0, .85).lerp(end[1], e), 26 + (end[2] - 26) * e, UPZ
def look(loc, tgt, up):
    f = (tgt - loc).normalized(); zc = -f
    if abs(up.dot(f)) > .995: up = UPZ if abs(UPZ.dot(f)) < .995 else V(0, 1, 0)
    xc = up.cross(zc).normalized(); yc = zc.cross(xc)
    from mathutils import Matrix
    return Matrix((xc, yc, zc)).transposed().to_euler()
def cam_at(t, cam):
    if t < INTRO_END: loc, tgt, lens, up = drone(t / INTRO_END, CAMS["ov"])
    elif t >= OUTRO_A:
        k = ease(min(1.0, (t - OUTRO_A) / .8)); l1, t1, z1, u1 = drone(1 - (t - OUTRO_A) / (T_END - OUTRO_A), CAMS["ov"])
        l0, t0_, z0, u0 = CAMS[CAMK[-1][1]]; loc = l0.lerp(l1, k); tgt = t0_.lerp(t1, k); lens = z0 + (z1 - z0) * k; up = u0.lerp(u1, k)
    else:
        loc, tgt, lens, up = CAMS[CAMK[-1][1]]
        for (ta, ca), (tb, cb) in zip(CAMK, CAMK[1:]):
            if ta <= t <= tb:
                k = ease((t - ta) / max(tb - ta, 1e-6)); A, B = CAMS[ca], CAMS[cb]
                loc = A[0].lerp(B[0], k); tgt = A[1].lerp(B[1], k); lens = A[2] + (B[2] - A[2]) * k; up = A[3].lerp(B[3], k)
                if up.length < 1e-3: up = UPZ
                up = up.normalized(); break
    cam.data.lens = lens; cam.location = loc; cam.rotation_euler = look(loc, tgt, up)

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
    m = {"t": round(t, 3), "seatf": {s: scr(seat_w(s, (0, -.43, TOP))) for s in range(4)}, "seato": {s: scr(seat_w(s, (0, -.60, TOP))) for s in range(4)},
         "strip": {s: scr(seat_w(s, (-.06, -.318, Z + TT))) for s in range(4)}}
    # 人の頭の上（どの画角でも「仮東・起家」の札を出すため。2026-12-08 ユーザーの指定）と、画面の上が卓のどちら向きか（小さな見取り図を回す）
    sp = {({1: 3, 3: 1}.get(i, i) if t >= TSWAP else i): i for i in range(4)}
    m["phead"] = {s: scr(bpy.data.objects[f"head{sp[s]}"].matrix_world.translation + Vector((0, 0, .2))) for s in range(4)}
    up = CAMO.matrix_world.to_3x3() @ Vector((0, 1, 0)); fw = CAMO.matrix_world.to_3x3() @ Vector((0, 0, -1))
    v = Vector((up.x, up.y)) if abs(fw.z) > .9 else Vector((fw.x, fw.y))
    m["camup"] = round(math.atan2(v.y, v.x), 4)
    if ev: m["dt"] = round(t - ev[0], 3); m["droll"] = ev[2]
    m["wall0"] = [scr(seat_w(0, (WX0 + k * WP + (.009 if k >= NST - CUT and t > SPLIT + .3 else 0), WY, Z + 2 * TT + .004))) for k in range(NST)]
    m["walls"] = {s: [scr(seat_w(s, (WX0, WY_B if t < PUSH + .6 else WY, Z + 2 * TT))), scr(seat_w(s, (-WX0, WY_B if t < PUSH + .6 else WY, Z + 2 * TT)))] for s in range(4)}
    m["dora"] = scr(DORA_O.location + Vector((0, 0, TT)))
    m["hand"] = {s: scr(seat_w(s, (0, HY, Z + TL + .01))) for s in range(4)}
    if CHON_LAB - .5 <= t <= HAI_END: m["chon"] = [scr(o.location + Vector((0, 0, .004))) for o in CHON_TILES]
    if t >= GS_A - .5: m["oyahand"] = scr(seat_w(OYA, (0, HY, Z + TL + .01))); m["river"] = scr(seat_w(OYA, (RX0, RY, Z + .01))); m["oyawall"] = scr(seat_w(OYA, (0, WY, Z + 2 * TT)))
    return m

def obb(o):
    """牌の箱（中心・3つの軸・半分の長さ）。牌の形の原点は底面（伏せた牌は上面）"""
    M_ = o.matrix_world; ax = [M_.to_3x3() @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    return M_ @ Vector((0, 0, TT / 2)), [a.normalized() for a in ax], (TW / 2, TL / 2, TT / 2)
def obb_hit(A, B, tol=.0006):
    """2つの箱が tol より深く重なっているか（分離軸）"""
    ca, aa, ea = A; cb, ab, eb = B; d = cb - ca
    axes = aa + ab + [x.cross(y) for x in aa for y in ab]
    for L in axes:
        if L.length < 1e-6: continue
        L = L.normalized()
        ra = sum(e * abs(x.dot(L)) for e, x in zip(ea, aa)); rb = sum(e * abs(x.dot(L)) for e, x in zip(eb, ab))
        if abs(d.dot(L)) > ra + rb - tol: return False
    return True
if "--dbg" in sys.argv:
    for nm in arg("--dbg", "").split(","):
        o = bpy.data.objects[nm]
        for t in [float(x) for x in arg("--dbgt", "71.0,71.1,71.2").split(",")]:
            l, r = eval_tile(o, t); print("DBG", nm, t, [round(v, 4) for v in l], [round(v, 2) for v in r])
    sys.exit(0)
if "--check" in sys.argv:      # 牌どうしの重なり・手が牌に入っていないかを、全部のコマで調べる（2026-12-07 ユーザーの指定「埋まる・貫通しない」）
    bad = 0
    for f in range(int(T_END * FPS)):
        t = f / FPS; pose_at(t); bpy.context.view_layer.update()
        bx = [(o, obb(o)) for o in TILES]
        for i in range(len(bx)):
            ci = bx[i][1][0]
            for j in range(i + 1, len(bx)):
                if (bx[j][1][0] - ci).length > .05: continue
                if obb_hit(bx[i][1], bx[j][1]): bad += 1; print("TILE", round(t, 1), bx[i][0].name, bx[j][0].name, flush=True)
        for s in range(4):
            for side in ("R", "L"):
                h = ARMS[s][side]["hand"].matrix_world.translation
                for o, B in bx:
                    if (B[0] - h).length > .06: continue
                    c, ax, e = B; dd = h - c; q = c + sum((max(-ee, min(ee, dd.dot(a_))) * a_ for a_, ee in zip(ax, e)), Vector())
                    if (h - q).length < .016: bad += 1; print("HAND", round(t, 1), s, side, o.name, round((h - q).length, 4), flush=True)
    print("CHECK", bad, flush=True); sys.exit(0)
n = int(T_END * FPS); only = arg("--frames", "")
todo = [int(x) for x in only.split(",")] if only else range(n)
allm = []
for f in range(n):
    ev = pose_at(f / FPS); bpy.context.view_layer.update(); allm.append(marks(f / FPS, ev))
json.dump({"fps": FPS, "frames": allm, "rolls": [[s, t0, a, b, house(s, a + b)] for (s, t0, a, b) in ROLLS], "count_win": COUNT_WIN, "oya": OYA, "tswap": TSWAP,
           "split": SPLIT, "dora_t": DORA_T, "push": PUSH, "lo_a": LO_A, "hi_a": HI_A, "chon": CHON_T, "chon_lab": CHON_LAB, "chon_who": CHON_WHO, "take_ev": TAKE_EV, "gs": GS_A, "disc": DISC_T, "sum": SUM_A, "hai_end": HAI_END, "outro": OUTRO_A, "end": T_END, "draw_t": DRAW_T, "snd": SND, "shuffle": [SH_A, SH_B], "lo_hi": [LO_A, HI_A, DT_ST]},
          open(os.path.join(OUT, "tz_marks.json"), "w"), ensure_ascii=False)
print("MARKS", n, "HAI_END", round(HAI_END, 2), "CHON", round(CHON_T, 2), flush=True)
if "--marksonly" in sys.argv: sys.exit(0)
for f in todo:
    pose_at(f / FPS)
    shoot(os.path.join(OUT, f"f{f:04d}.png"), "FRAME", f, CAMO)
sys.exit(0)

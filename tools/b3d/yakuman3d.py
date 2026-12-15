# -*- coding: utf-8 -*-
"""3D動画「役満の作り方」の動き（2026-12-14 ユーザーの指定）。
会場・卓・選手は前のMリーグの3D動画（scene.py）のまま、牌だけ3Dの牌（--tiles3d）。配牌から1局を進める:
  4人が順に、山からツモって（手を伸ばして取る）・河へ切る。鳴き（ポン・チー）は河の牌と手の2枚を右端へ寄せる。
  自分の手牌は、ツモった牌を右に置き、切ったあと並べ直す。最後はツモって手牌を倒す。
scene.py --scene yakuman --anim --tiles3d assets/tiles3d --ep 1 --dora p2 から読む（先に yakuman_voice.py で OUT/voice.json を作る）。台本と時刻は yakuman_eps.py の build()。
書き出すもの: OUT/f0000.png〜（3Dだけ）と OUT/timeline.json（yakuman_clip.py が字幕・札・板・点数をのせる）
"""
import json, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yakuman_eps import EPISODES, build

EP = int(arg("--ep", "1"))
E = EPISODES[EP]
_vj = os.path.join(OUT, "voice.json")      # yakuman_voice.py が先に書く（声の長さで時刻を決める）
TLN = build(EP, json.load(open(_vj, encoding="utf-8")) if os.path.exists(_vj) else None)
T_END = TLN["end"]; NF = int(math.ceil(T_END * FPS))
Z = TOP + .0005
UP = Vector((0, 0, .028))      # 牌をつまむ手の高さ（牌の上）
bpy.context.view_layer.update()

def unparent(o):
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; o.rotation_mode = "QUATERNION"; return o
def Wp(i, p): return Vector(seat_w(i, p))
def Q(i, rx, rz=0.0): return Euler((rx, 0, i * math.pi / 2 + rz)).to_quaternion()
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)

# ---- 自分の手牌の場所 ----
X0 = -(13 - 1) / 2 * HP - .03
DRAW_X = X0 + 13 * HP + .014
CX = (X0 + DRAW_X) / 2
def hand_x(i, k): return (X0 if i == 0 else -6 * HP) + k * HP
def tsumo_x(i): return DRAW_X if i == 0 else -6 * HP + 13 * HP + .014
def stand(i, x): return Wp(i, (x, HY + TT, Z + TL / 2)), Q(i, math.pi / 2)
def river(i, k): return Wp(i, (RX0 + (k % 6) * RP, RY - (k // 6) * RIVER_PITCH, Z)), Q(i, 0)
def meld(i, j, side=False):
    """右端に晒す j 枚目（0＝いちばん右）。鳴いた牌は横向きで左端"""
    if side:
        x = MR - TW / 2 - 2 * (TW + .001) - TL / 2 + TW / 2 - .001
        return Wp(i, (x - (TL - TW) / 2, MY - (TL - TW) / 2, Z)), Q(i, 0, math.pi / 2)
    return Wp(i, (MR - TW / 2 - j * (TW + .001), MY, Z)), Q(i, 0)

# ---- 牌（物）の道すじ ----
CUR = {}; SEGS = {}; SWAP = {}
INIT = {}
def track(o, loc=None, q=None):
    """はじめて動かす物を卓の座標に移し、はじめの位置（INIT）を覚える"""
    if o.name not in CUR:
        unparent(o); SEGS[o.name] = []; SWAP[o.name] = []
        CUR[o.name] = (loc, q) if loc is not None else (o.matrix_world.to_translation(), o.matrix_world.to_quaternion())
        INIT[o.name] = CUR[o.name]
    elif loc is not None: CUR[o.name] = (loc, q)
def move(o, t0, t1, dst, arc=.03):
    track(o); src = CUR[o.name]
    SEGS[o.name].append((t0, t1, src, dst, arc)); CUR[o.name] = dst
def swap(o, t, code): track(o); SWAP[o.name].append((t, code))
def pose_of(o, t):
    p, q = INIT[o.name]
    for (a, b, src, dst, arc) in SEGS[o.name]:
        if t < a: break
        if t >= b: p, q = dst; continue
        u = ease((t - a) / (b - a))
        p = src[0].lerp(dst[0], u) + Vector((0, 0, arc * math.sin(u * math.pi))); q = src[1].slerp(dst[1], u)
        break
    return p, q

# 山: scene.py が置いた伏せた牌を、取る順に並べる（割れ目の左から時計回り・1幢ずつ上段→下段）
WALLOBJ = {}
for i in range(4):
    root = bpy.data.objects[f"seat{i}"]
    for o in list(root.children):
        if abs(o.rotation_euler.x - math.pi) > .01: continue
        x, y, z = o.location
        if abs(y - WY) > .02: continue
        k = round((x - WALL["x0"]) / WALL["WP"])
        if i == 0 and k > WALL["BRK"]: continue      # 王牌は取らない
        lv = round((z - Z) / TT - 1)
        WALLOBJ[(i, k, lv)] = o
n_, BRK = WALL["n"], WALL["BRK"]
order = [(0, k) for k in range(BRK, -1, -1)] + [(s_, k) for s_ in (3, 2, 1) for k in range(n_ - 1, -1, -1)]
WALLQ = [WALLOBJ[(s_, k, lv)] for (s_, k) in order for lv in (1, 0) if (s_, k, lv) in WALLOBJ]
wall_i = [0]
def next_wall():
    o = WALLQ[wall_i[0]]; wall_i[0] += 1; track(o); return o

# 手牌
for k_ in range(13): hide_tree(NAMED[f"hk{k_}"])      # scene.py が置いた席0の手牌（チーの手）はしまう
MINE = []      # 自分の手牌（物）。並べた順
for k_, c_ in enumerate(E["haipai"]):
    o = tile(c_, (0, 0, -5), None, "lie", name=f"me{k_}"); o.rotation_mode = "QUATERNION"
    p_, q_ = stand(0, hand_x(0, k_)); o.location = p_; o.rotation_quaternion = q_; o["code"] = c_
    track(o, p_, q_); MINE.append(o)
OTH = {i: [[NAMED[f"h{i}k{k}"], k] for k in range(13)] for i in (1, 2, 3)}      # ほかの人の手牌（物, 置き場所の番号）
for i in (1, 2, 3):
    for o, k in OTH[i]: track(o)
RIV = {i: [] for i in range(4)}      # 河の物
MELDN = {i: 0 for i in range(4)}
TSUMO = [None]      # 自分のツモ牌

# 手（腕）の動き: 席ごとに [(t0, t1, 種類, …)]。種類 go＝点から点へ・follow＝牌について行く
ARMSEG = {i: [] for i in range(4)}
def reach(s, o, ta, tb):
    """牌 o を ta〜tb に運ぶあいだ、席 s の右手を牌の上に。前後は休みの位置から寄る・戻る"""
    ARMSEG[s].append((ta - .18, ta, "to", o)); ARMSEG[s].append((ta, tb, "follow", o)); ARMSEG[s].append((tb, tb + .18, "back", o))
def to_seat(s, v):
    """卓の座標 → 席 s の座標（腕は選手の中にあるので、行き先は席の座標で渡す。卓の座標のまま渡すと、席1〜3の手が90度ずつずれた所へ伸びた。2026-12-15 ユーザーの指摘）"""
    a = -s * math.pi / 2; return Vector((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a), v.z))
def arm_at(s, t, rest):
    for (a, b, kind, o) in ARMSEG[s]:
        if a <= t < b:
            u = ease((t - a) / (b - a))
            if kind == "to": return rest.lerp(to_seat(s, pose_of(o, b)[0] + UP), u)
            if kind == "follow": return to_seat(s, pose_of(o, t)[0] + UP)
            if kind == "back": return to_seat(s, pose_of(o, a)[0] + UP).lerp(rest, u)
    return rest

def sort_key(o):
    c = o["code"]; return ("mpsz".index(c[0]), int(c[1]))
def relayout_me(t0, t1, objs=None):
    objs = objs if objs is not None else MINE
    for k, o in enumerate(sorted(objs, key=sort_key)):
        move(o, t0, t1, stand(0, hand_x(0, k)), arc=.006)
    MINE.sort(key=sort_key)

def rnd_slot(i, n):
    return zlib.crc32(f"{i}-{n}".encode()) % max(1, len(OTH[i]))

def snapshot_init(): pass

for a in TLN["acts"]:
    t = a["t"]; k = a["kind"]
    if k == "me":
        W = next_wall(); snapshot_init(); swap(W, t, a["draw"]); W["code"] = a["draw"]
        move(W, t, t + .4, stand(0, tsumo_x(0)), arc=.05); reach(0, W, t, t + .4)
        MINE.append(W); TSUMO[0] = W
        if a["cut"]:
            c = [o for o in MINE if o["code"] == a["cut"]]; o = c[0] if c[0] is not W or len(c) == 1 else c[1]
            MINE.remove(o); move(o, t + .55, t + .9, river(0, len(RIV[0])), arc=.04); reach(0, o, t + .55, t + .9); RIV[0].append(o)
            relayout_me(t + .9, t + 1.05)
    elif k == "cut" and a["seat"] == 0:
        c = [o for o in MINE if o["code"] == a["cut"]]; o = c[0]
        MINE.remove(o); move(o, t, t + .35, river(0, len(RIV[0])), arc=.04); reach(0, o, t, t + .35); RIV[0].append(o)
        relayout_me(t + .35, t + .5)
    elif k == "o":
        i = a["seat"]; W = next_wall(); snapshot_init()
        move(W, t, t + .26, stand(i, tsumo_x(i)), arc=.05); reach(i, W, t, t + .26)
        j = rnd_slot(i, int(t * 10)); o, slot = OTH[i][j]
        swap(o, t + .3, a["cut"]); move(o, t + .3, t + .52, river(i, len(RIV[i])), arc=.04); reach(i, o, t + .3, t + .52); RIV[i].append(o)
        move(W, t + .52, t + .6, stand(i, hand_x(i, slot)), arc=.01); OTH[i][j] = [W, slot]
    elif k == "cut":
        i = a["seat"]; j = rnd_slot(i, int(t * 10)); o, slot = OTH[i].pop(j); snapshot_init()
        swap(o, t, a["cut"]); move(o, t, t + .3, river(i, len(RIV[i])), arc=.04); reach(i, o, t, t + .3); RIV[i].append(o)
    elif k in ("pon", "chi"):
        i = a["seat"]; snapshot_init()
        cal = RIV[a["frm"]].pop(); move(cal, t, t + .45, meld(i, 2, side=True), arc=.05); reach(i, cal, t, t + .45)
        OTH[i].sort(key=lambda x: x[1])
        for n_k, cd in enumerate(a["use"]):
            o, slot = OTH[i].pop(); swap(o, t + .45, cd); move(o, t + .45, t + .85, meld(i, n_k), arc=.02)

# アガリ: 手牌を倒す（表を上に・絵の上を向こうへ）
WIN = next((b for b in TLN["beats"] if b.get("win")), None)
if WIN:
    tw = WIN["t"][0]
    for k_, o in enumerate(sorted([o for o in MINE if o is not TSUMO[0]], key=sort_key)):
        move(o, tw + .3, tw + .8, (Wp(0, (hand_x(0, k_), HY + TL / 2, Z)), Q(0, 0)), arc=.01)
    if TSUMO[0] is not None: move(TSUMO[0], tw + .3, tw + .8, (Wp(0, (tsumo_x(0), HY + TL / 2, Z)), Q(0, 0)), arc=.01)

# ---- カメラ ----
V3 = lambda *v: Vector(v)
VIEWS = {      # 2026-12-15 ユーザーの指定: 動き回るカメラは見にくい。カメラ1（自分の手牌の正面）とカメラ2（卓の俯瞰）を切りかえる
    "hand":  (V3(CX, -.53, .96), V3(CX, -.33, .785), 23),      # カメラ1: 自分の手牌を正面から（14枚が全部入る）
    "over":  (V3(0, .19, 3.3), V3(0, .192, .76), 80),          # 卓を画面の下寄りに（上は点数と説明の板・4人の河が板に隠れない）            # カメラ2: 卓の真上（4人の河・鳴き・山。斜めにすると手前の自分の頭が大きく入った）
    "win":   (V3(CX, -.55, 1.06), V3(CX, -.24, .76), 25),      # 倒した手牌
    "venue": (V3(.95, -1.6, 1.5), V3(0, .05, .9), 30),          # 入り: 会場の卓と4人
}
def _shots():
    """0.1秒ごとに、どのカメラかを決めて、短すぎるカットは前のカットにまとめる"""
    n = int(T_END * 10) + 1; lab = ["over"] * n
    for a_ in TLN["acts"]:
        if a_["kind"] == "me" or (a_["kind"] == "cut" and a_["seat"] == 0):
            for k in range(max(0, int((a_["t"] - .3) * 10)), min(n, int((a_["t"] + 1.3) * 10))): lab[k] = "hand"
    for b in TLN["beats"]:
        c = b.get("cam") or "hand"
        for k in range(max(0, int(b["t"][0] * 10)), min(n, int(b["t"][1] * 10) + 1)): lab[k] = c
    segs = []
    for k, c in enumerate(lab):
        if segs and segs[-1][2] == c: segs[-1][1] = (k + 1) / 10
        else: segs.append([k / 10, (k + 1) / 10, c])
    out = []
    for sg in segs:      # 1.4秒より短いカメラ2のカットは、前のカメラのまま（ぱたぱた切りかわらない）
        if out and sg[2] == "over" and sg[1] - sg[0] < 1.4: out[-1][1] = sg[1]; continue
        if out and out[-1][2] == sg[2]: out[-1][1] = sg[1]; continue
        out.append(sg)
    return out
SHOTS = _shots()
def view_at(t):
    """カットごとに決まったカメラ（切りかえは一瞬）。カットの中ではほんの少しだけ寄る"""
    sg = next((x for x in SHOTS if x[0] <= t < x[1]), SHOTS[-1])
    loc, look, lens = VIEWS[sg[2]]
    u = (t - sg[0]) / max(.1, sg[1] - sg[0])
    loc = look + (loc - look) * (1 - .04 * u)
    if WIN and t > WIN["t"][1] - 2.0:      # 最後の2秒は引いて、4人を見せる（自分の体を通らないよう、右へよけてから引く）
        u = ease((t - (WIN["t"][1] - 2.0)) / 2.0)
        P1, P2 = V3(.6, -.45, 1.15), V3(.95, -1.3, 1.5)
        loc = (1 - u) ** 2 * loc + 2 * (1 - u) * u * P1 + u * u * P2; look = look.lerp(V3(0, -.05, .85), u); lens = lens + (26 - lens) * u
    return loc, look, lens

cam = anim_setup()
cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36
for A_ in ARMS: A_["lean_max"] = .66      # 遠い山まで手を伸ばす（手積みの動画と同じ）
ARMS[0]["lean_max"] = 0.0      # 自分は体を倒さない（頭がカメラの前に来て、画面が真っ黒になった）
_mesh_cache = {}
def pose(t):
    for nm in SEGS:
        o = bpy.data.objects[nm]; p, q = pose_of(o, t); o.location = p; o.rotation_quaternion = q
        sw = [c for (a, c) in SWAP[nm] if a <= t]
        if sw: o.data = tile_mesh(sw[-1])
    for s in range(4):
        R = Vector(ARMS[s]["R"]["rest"]); pose_body(ARMS[s], arm_at(s, t, R))
    loc, look, lens = view_at(t)
    cam.location = loc; cam.rotation_euler = (look - loc).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens

json.dump(dict(ep=EP, fps=FPS, **TLN), open(os.path.join(OUT, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(OUT, "fps.txt"), "w").write(str(FPS))
if "--norender" in sys.argv: print("NF", NF, "END", T_END); sys.exit(0)
only = arg("--frames", "")
todo = range(NF)
if only:
    if "-" in only: a_, b_ = only.split("-"); todo = range(int(a_), min(NF, int(b_) + 1))
    else: todo = [int(v) for v in only.split(",")]
for f in todo:
    pose(f / FPS)
    shoot(os.path.join(OUT, f"f{f:04d}.png"), "FRAME", f, cam)
print("DONE", NF, flush=True)

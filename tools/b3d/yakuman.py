# -*- coding: utf-8 -*-
"""「役満の作り方」シリーズの3D（2026-12-14 ユーザーの指定。台本は Notion「3D動画 新シリーズの台本」）。
入り・締めの決まった場面は無し。いきなり手牌の寄りから始め、役を足して足して、テンパイしても見逃して、最後に役満をアガる。
牌は Blender で作った3Dの牌（assets/tiles3d/*.glb。アプリのコレクションと同じ）。字幕・役の札・点数は overlay（yakuman_overlay.py）で上に重ねる。

書き出し: <bpyの入ったpython> tools/b3d/yakuman.py --ep 1 --out <フォルダ> [--fps 5] [--size 540x960] [--samples 16] [--frames 0-40]
  → <フォルダ>/f0000.png …（3Dだけ）と <フォルダ>/timeline.json（overlay が読む）
"""
import json, math, os, sys

import bpy
from mathutils import Vector, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TILES = os.path.join(ROOT, "assets", "tiles3d")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]


def arg(name, default):
    return argv[argv.index(name) + 1] if name in argv else default


EP = int(arg("--ep", "1"))
OUT = arg("--out", os.path.join(ROOT, "_yakuman"))
FPS = int(arg("--fps", "5"))
W, H = map(int, arg("--size", "540x960").split("x"))
SAMPLES = int(arg("--samples", "16"))
FR = arg("--frames", "")

# ---- 台本（手牌の移り変わり）----
# 1つの場面＝(始まりの秒, 終わりの秒, 手牌13枚, ツモ牌(14枚目) or None, 出来事)。出来事: hi＝光らせる牌の並びの番号 / fall＝手牌を倒す
# 手牌は左から並べる順。前の場面から増えた牌は山から飛んでくる、減った牌は河へ飛んでいく（同じ牌は同じ物が動く）
M = lambda s: [c + "m" if c.isdigit() else c for c in s]   # 例: M("1112345678999")
EPISODES = {
    1: {
        "title": "九蓮宝燈",
        "scenes": [
            # 1 配牌: 萬子が多い・白中が2枚ずつ・筒子と索子が1枚ずつ
            dict(t=(0.0, 3.2), hand=["1m", "2m", "3m", "4m", "6m", "7m", "9m", "z5", "z5", "z7", "z7", "3p", "7s"], cam="hand",
                 say="この手からアガりたいなら、混一色を狙いましょう。"),
            # 2 筒子・索子が出て、五萬・八萬が入る → 混一色
            dict(t=(3.2, 6.4), hand=["1m", "2m", "3m", "4m", "5m", "6m", "7m", "8m", "9m", "z5", "z5", "z7", "z7"], cam="three",
                 say="萬子と字牌だけで作る役です。", stamp=("混一色", "ホンイツ", "3翻・鳴くと2翻")),
            # 3 一気通貫の3つが順に持ち上がる
            dict(t=(6.4, 10.0), hand=None, cam="top", hi=[[0, 1, 2], [3, 4, 5], [6, 7, 8]],
                 say="手を高くしたいなら、一気通貫も付けましょう。", stamp=("一気通貫", "イッキツウカン", "2翻")),
            # 4 白・中の対子でテンパイ
            dict(t=(10.0, 13.2), hand=None, cam="hand", hi=[[9, 10, 11, 12]],
                 say="白と中を2枚ずつ。もうテンパイです。", card=("今アガると", "6翻 跳満 12,000点")),
            # 5 見逃して、字牌を捨てて萬子だけに（清一色）
            dict(t=(13.2, 16.6), hand=["1m", "2m", "2m", "2m", "3m", "4m", "5m", "5m", "5m", "6m", "7m", "8m", "9m"], cam="three",
                 say="もっと高くしたいなら、字牌も捨てて清一色。", xcard=True, stamp=("清一色", "チンイツ", "6翻")),
            # 6 萬子だけのテンパイ
            dict(t=(16.6, 19.4), hand=None, cam="hand", say="萬子だけのテンパイ。", card=("今アガると", "8翻 倍満 16,000点")),
            # 7 見逃して、一萬・九萬を集める
            dict(t=(19.4, 23.0), hand=["1m", "1m", "1m", "2m", "3m", "4m", "5m", "5m", "6m", "7m", "8m", "9m", "9m"], cam="top",
                 say="まだアガりません。一萬と九萬を集めます。", xcard=True),
            # 8 九萬を引いて九蓮宝燈の形
            dict(t=(23.0, 26.4), hand=None, draw="9m", cam="hand", say="九萬を引いて、九蓮宝燈。",
                 stamp=("九蓮宝燈", "チューレンポウトウ", "役満"), card=("今アガると", "役満 32,000点")),
            # 9 トップまで66,000点。役満でも届かない
            dict(t=(26.4, 29.4), hand=None, draw="9m", cam="three", say="でも、トップまで66,000点。役満でも届きません。", xcard=True, gap=True),
            # 10 五萬を捨てて 1112345678999（9面待ち）
            dict(t=(29.4, 33.4), hand=M("1112345678999"), cam="top", wait=M("123456789"),
                 say="アガらずに五萬を捨てます。どれが来てもアガリの、9面待ち。"),
            # 11 次の巡目にツモ → 倒す
            dict(t=(33.4, 37.6), hand=None, draw="5m", cam="orbit", fall=True, say="ツモ。純正九蓮宝燈です。",
                 final=("純正九蓮宝燈", "ジュンセイチューレンポウトウ", "ダブル役満")),
            # 12 点数と順位
            dict(t=(37.6, 42.0), hand=None, draw="5m", cam="orbit2", fall=True, say="16,000点・32,000点。あなたは1着です。",
                 score=("計64,000点", "※ダブル役満ありのルールの場合")),
        ],
        "gap": 66000,
    },
}
E = EPISODES[EP]
SC = E["scenes"]
# hand=None は前の場面と同じ
for k, s in enumerate(SC):
    if s.get("hand") is None: s["hand"] = SC[k - 1]["hand"]
T_END = SC[-1]["t"][1]

# ---- 場面 ----
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.render.engine = "CYCLES"
scn.cycles.samples = SAMPLES
scn.cycles.use_denoising = True
try: scn.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception: pass
scn.render.resolution_x, scn.render.resolution_y = W, H
scn.render.film_transparent = False
scn.view_settings.view_transform = "AgX" if "AgX" in [i.name for i in type(scn.view_settings).bl_rna.properties["view_transform"].enum_items] else "Filmic"


def mat(name, col, rough=.5, emit=0.0, ecol=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*(ecol or col), 1); b.inputs["Emission Strength"].default_value = emit
    return m


def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


# 世界: 暗い会場の色（所作の会場の夜の色に寄せる）
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*srgb("#0B1A1F"), 1); bg.inputs[1].default_value = .6

# 卓（緑のマット＋木の縁）
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); felt = bpy.context.object
felt.data.materials.append(mat("felt", srgb("#1F6B4F"), rough=.95))
for k, (x, y, sx, sy) in enumerate([(0, 18.5, 40, 1.2), (0, -18.5, 40, 1.2), (18.5, 0, 1.2, 40), (-18.5, 0, 1.2, 40)]):
    bpy.ops.mesh.primitive_cube_add(location=(x, y, .3)); e = bpy.context.object; e.scale = (sx / 2, sy / 2, .3)
    e.data.materials.append(mat(f"rim{k}", srgb("#3A2618"), rough=.4))
# 河の目印（真ん中の卓の窓のような暗い四角）
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 9.5, .005)); cen = bpy.context.object; cen.scale = (6, 6, 1)
cen.data.materials.append(mat("center", srgb("#123B2D"), rough=.6))

# 光: 上からの柔らかい光＋手前の弱い光＋後ろからの縁の光
def area(name, loc, rot, size, power, col="#FFF4E0"):
    bpy.ops.object.light_add(type="AREA", location=loc); L = bpy.context.object; L.name = name
    L.data.size = size; L.data.energy = power; L.data.color = srgb(col); L.rotation_euler = rot
area("key", (2, -6, 14), (math.radians(25), 0, math.radians(8)), 12, 2600)
area("front", (0, -28, 12), (math.radians(55), 0, 0), 14, 3200)   # 手牌の面（−Y向き）を照らす
area("fill", (-8, -10, 5), (math.radians(70), 0, math.radians(-40)), 8, 500, "#DCEBFF")
area("rim", (0, 12, 6), (math.radians(-60), 0, 0), 10, 900, "#FFE2B0")

# 牌: glb を1種類1回読み、同じ牌は複製（形は共有）
SCALE = 40
_src = {}


def tile_src(code):
    if code in _src: return _src[code]
    before = set(bpy.data.objects)
    fn = code if code[0] in "mpsz" else code[-1] + code[:-1]      # 「5m」→ m5.glb
    bpy.ops.import_scene.gltf(filepath=os.path.join(TILES, f"{fn}.glb"))
    objs = [o for o in bpy.data.objects if o not in before]
    for o in objs: o.hide_render = True; o.hide_viewport = True
    _src[code] = objs
    return objs


def new_tile(code, name):
    root = bpy.data.objects.new(name, None); scn.collection.objects.link(root)
    src = tile_src(code)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in src:
        for v in o.bound_box:
            p = o.matrix_world @ Vector(v); mn = Vector(map(min, mn, p)); mx = Vector(map(max, mx, p))
    c = (mn + mx) / 2
    for o in src:
        d = o.copy(); d.data = o.data; d.hide_render = False; d.hide_viewport = False
        scn.collection.objects.link(d); d.parent = root
        d.matrix_parent_inverse.identity(); d.location = (o.location - c) * SCALE; d.scale = o.scale * SCALE; d.rotation_euler = o.rotation_euler
    root["code"] = code
    return root


TW, TH, TD = .026 * SCALE, .035 * SCALE, .021 * SCALE   # 牌の幅・高さ・厚み（立てたとき）
STAND = Euler((math.radians(90), 0, 0))    # 立てて、表をカメラ（-Y）に向ける
LIE = Euler((0, 0, 0))                     # 表を上に寝かせる
HAND_Y, HAND_Z = -14.0, TH / 2


def slot_x(i, n=13): return (i - (n - 1) / 2) * (TW + .04)


DRAW_X = slot_x(12) + TW + .6               # ツモ牌は少し離して右に
RIVER = [(-2.6 + (k % 6) * (TW + .05), 6.2 + (k // 6) * (TH + .08)) for k in range(30)]   # 河（手前の人の河。左から6枚ずつ）
WALL = Vector((-12, 4, 2.5))                # 山（左奥）から飛んでくる

# 場面ごとに、どの牌（物）がどこにあるかを決める。同じ牌はそのまま動かす
objs = []          # 1つずつの牌: dict(o, code, path=[(t, kind, data)])
river_n = 0


def take(pool, code):
    for k, x in enumerate(pool):
        if x["code"] == code: return pool.pop(k)
    return None


state = []          # 今の手牌の並び（物）
for si, s in enumerate(SC):
    t0, t1 = s["t"]
    want = list(s["hand"]) + ([s["draw"]] if s.get("draw") else [])
    pool = list(state); new_state = []
    for k, code in enumerate(want):
        x = take(pool, code)
        if x is None:   # 山から飛んでくる
            x = dict(o=new_tile(code, f"T{len(objs)}"), code=code, path=[]); objs.append(x)
            x["path"].append((0 if si == 0 else t0, "fly_in" if si else "set", k))
        else:
            x["path"].append((t0, "slide", k))
        new_state.append(x)
    for x in pool:      # 残った牌は河へ
        x["path"].append((t0, "discard", river_n)); river_n += 1
    state = new_state
    s["_objs"] = state


def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)


def hand_pos(k, n_hand):
    if k >= 13: return Vector((DRAW_X, HAND_Y, HAND_Z))
    return Vector((slot_x(k), HAND_Y, HAND_Z))


def tile_at(x, t):
    """t 秒の位置・向き"""
    pos, rot = None, STAND
    seg = [p for p in x["path"] if p[0] <= t + 1e-6]
    if not seg: return None   # まだ出ていない
    t_k, kind, data = seg[-1]
    prev = seg[-2] if len(seg) > 1 else None
    u = ease((t - t_k) / .7)
    if kind == "set":
        pos = hand_pos(data, 13)
    elif kind in ("slide", "fly_in"):
        dst = hand_pos(data, 13)
        if kind == "fly_in":
            src = WALL; mid = (src + dst) / 2 + Vector((0, 0, 4.0))
            p = (1 - u) ** 2 * src + 2 * (1 - u) * u * mid + u * u * dst
            if u >= 1: p = dst + Vector((0, 0, .35 * math.sin(min(1, (t - t_k - .7) / .25) * math.pi) * max(0, 1 - (t - t_k - .7) / .25)))
            pos = p; rot = Euler((math.radians(90 - 90 * (1 - u)), 0, math.radians(360 * (1 - u))))
        else:
            src = tile_at_prev(x, t_k)
            pos = src.lerp(dst, u) + Vector((0, 0, .5 * math.sin(u * math.pi))) if src is not None else dst
    elif kind == "discard":
        src = tile_at_prev(x, t_k)
        rx, ry = RIVER[data]; dst = Vector((rx, ry, TD / 2))
        mid = ((src or dst) + dst) / 2 + Vector((0, 0, 3.0))
        s0 = src or dst
        pos = (1 - u) ** 2 * s0 + 2 * (1 - u) * u * mid + u * u * dst
        rot = Euler((math.radians(90 * (1 - u) + 360 * u), 0, math.radians(200 * u)))
        if u >= 1: rot = LIE
    return pos, rot


def tile_at_prev(x, t_k):
    """場面が変わる直前（t_k）の位置"""
    seg = [p for p in x["path"] if p[0] < t_k - 1e-6]
    if not seg: return None
    tt = t_k - 1e-4
    r = tile_at(dict(path=seg, code=x["code"]), max(tt, seg[-1][0] + .71))
    return r[0] if r else None


def scene_at(t):
    for s in SC:
        if s["t"][0] <= t < s["t"][1]: return s
    return SC[-1]


FALL_T0 = next(z["t"][0] for z in SC if z.get("fall"))


# 光らせる・倒す（場面の中の動き）
def extra(x, s, t, base):
    pos, rot = base
    u = (t - s["t"][0])
    objs_s = s["_objs"]
    k = objs_s.index(x) if x in objs_s else None
    if k is not None and s.get("hi"):
        groups = s["hi"]; dur = (s["t"][1] - s["t"][0] - .8) / len(groups)
        for gi, g in enumerate(groups):
            if k in g:
                a = .5 + gi * dur
                lift = math.sin(max(0, min(1, (u - a) / dur)) * math.pi)
                pos = pos + Vector((0, 0, .9 * lift))
    if k is not None and s.get("fall"):
        f = ease((t - FALL_T0 - .6) / .5)
        rot = Euler((math.radians(90 - 90 * f), 0, 0))
        pos = pos + Vector((0, (TH / 2) * f * .9, -(TH / 2 - TD / 2) * f))
    return pos, rot


# 待ちの牌（9面待ちの見本）: 手牌の上に小さく浮かぶ
ghosts = []
for s in SC:
    if s.get("wait"):
        for k, code in enumerate(s["wait"]):
            g = new_tile(code, f"G{k}"); g["t"] = s["t"]; g["k"] = k; g["n"] = len(s["wait"]); ghosts.append(g)

# カメラ
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data); scn.collection.objects.link(cam); scn.camera = cam
cam_data.lens = 35; cam_data.sensor_width = 36; cam_data.sensor_fit = "HORIZONTAL"   # 縦長でも手牌14枚が横に収まる
TARGET = Vector((0, HAND_Y + 1.0, HAND_Z))
CX = (slot_x(0) + DRAW_X) / 2   # ツモ牌まで入れた手牌の真ん中
VIEWS = {
    "hand": (Vector((CX, HAND_Y - 15.5, 7.5)), Vector((CX, HAND_Y + 1.5, HAND_Z + .2)), 35),
    "three": (Vector((-10.0, HAND_Y - 12.0, 10.0)), Vector((CX, HAND_Y + 1.0, HAND_Z)), 32),
    "top": (Vector((CX, HAND_Y - 11.0, 13.0)), Vector((CX, HAND_Y + 2.5, 0)), 30),
}


def cam_at(t):
    s = scene_at(t); u = (t - s["t"][0]) / (s["t"][1] - s["t"][0])
    v = s["cam"]
    if v in ("orbit", "orbit2"):
        a0 = -math.pi / 2 if v == "orbit" else math.pi * .5
        a = a0 + (math.pi * ease(u) if v == "orbit" else .25 * u)
        r = 17.0 if v == "orbit" else 13.0; ctr = Vector((0, HAND_Y + 1.5, 0))
        loc = ctr + Vector((math.cos(a) * r, math.sin(a) * r, 9.0 - 2.0 * ease(u)))
        return loc, ctr + Vector((0, 0, .6)), 30
    loc, look, lens = VIEWS[v]
    # 場面の中でゆっくり寄る（止まって見えないように）
    loc = look + (loc - look) * (1 - .08 * u)
    return loc, look, lens


def look_at(o, loc, tgt):
    o.location = loc
    d = (tgt - loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# 1コマずつキーを打つ
NF = int(math.ceil(T_END * FPS))
scn.frame_start, scn.frame_end = 0, NF - 1
scn.render.fps = FPS
for f in range(NF):
    t = f / FPS
    s = scene_at(t)
    for x in objs:
        r = tile_at(x, t)
        o = x["o"]
        if r is None:
            o.location = (0, 0, -50); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f); continue
        pos, rot = extra(x, s, t, r)
        o.location = pos; o.rotation_euler = rot
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    for g in ghosts:
        a, b = g["t"]; on = a + .8 <= t < b
        k, n = g["k"], g["n"]
        g.location = (slot_x(k, n) * .62, HAND_Y + 1.5, HAND_Z + TH + 1.4 + .15 * math.sin(t * 6 + k)) if on else (0, 0, -50)
        g.rotation_euler = STAND; g.scale = (.6, .6, .6)
        g.keyframe_insert("location", frame=f); g.keyframe_insert("rotation_euler", frame=f); g.keyframe_insert("scale", frame=f)
    loc, look, lens = cam_at(t)
    look_at(cam, loc, look); cam_data.lens = lens
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cam_data.keyframe_insert("lens", frame=f)
# 補間しない（1コマずつ決めた値）
for o in list(objs_o for objs_o in [x["o"] for x in objs]) + ghosts + [cam]:
    ad = o.animation_data
    if ad and ad.action:
        try:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
        except AttributeError:
            pass

os.makedirs(OUT, exist_ok=True)
# overlay が読む台本（秒）
json.dump(dict(ep=EP, title=E["title"], fps=FPS, size=[W, H], end=T_END, gap=E.get("gap"),
               scenes=[{k: v for k, v in s.items() if not k.startswith("_")} for s in SC]),
          open(os.path.join(OUT, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if "--norender" in argv: sys.exit(0)
fr = range(NF)
if FR:
    a, b = FR.split("-"); fr = range(int(a), min(NF, int(b) + 1))
for f in fr:
    p = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(p): continue
    scn.frame_set(f); scn.render.filepath = p
    bpy.ops.render.render(write_still=True)
print("done", NF)

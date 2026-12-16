# -*- coding: utf-8 -*-
"""空想「Mリーグ学園」の3D動画（2026-12-16 ユーザーの依頼）。scene.py --scene gakuen から読む（選手の形・材質・腕の動きは scene.py のものを使う）。
最年少（阿久津翔太）が生まれた1996年4月の学年で、6階建ての学校（前の壁を外した断面＝ドールハウス）に40人を座らせる:
  1F 保育園（乳児室・幼児室）／2F 小学校（2〜5年）／3F 中学校（1〜3年）／4F 高校（1・2年＋年齢ひみつの転校生）／5F 大学（講義室）／6F 大学院（研究室）
年下ほど小さく（体と机をいっしょに縮める）。部屋ごとに、給食・受験勉強・居眠り・手を挙げる・本を読む…の動き。本当のその日の姿は小道具で（将棋盤・台本・麻雀牌）。
カメラは部屋の前を横に流れ、階ごとにエレベーターのように上がる。最後は建物の外へ引いて「Mリーグ学園」。
書き出すもの: OUT/f0000.png〜 と OUT/gk_timeline.json（gakuen_clip.py が部屋の名札・字幕・声をのせる）
学年は tools/mleague_gakuen_sheets.py と同じ計算（4月2日〜翌4月1日生まれが同じ学年）。
"""
import ast, datetime as dt, json, random, re as _re
# Blender の Python は古く、mleague_teams_sheet.py（新しい書き方の f文字列）を import できないので、生年月日の表だけを文字で読む
_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_src = open(os.path.join(_TOOLS, "mleague_teams_sheet.py"), encoding="utf-8").read()
_m = _re.search(r"^BIRTH = (\{.*?\})\n", _src, _re.S | _re.M)
_BIRTH = ast.literal_eval(_m.group(1))
NOW = {p["name"] for p in json.load(open(os.path.join(_TOOLS, "data", "mleague_career.json"), encoding="utf-8"))["players"]}
BIRTH = {n: dt.date.fromisoformat(v) for n, v in _BIRTH.items() if n in NOW}
YOUNG = max(BIRTH, key=BIRTH.get); DAY = BIRTH[YOUNG]
def entry(b): return b.year + 7 if (b.month, b.day) >= (4, 2) else b.year + 6
def grade(n): return DAY.year - entry(BIRTH[n]) + 1
NAME2PID = {v["name"]: k for k, v in _R["people"].items()}
G = {}
for n in BIRTH: G.setdefault(grade(n), []).append(n)
SECRET = sorted(NOW - set(BIRTH))
rnd = random.Random(1996)

# ---------------- 部屋の割りふり（階・部屋・人・動き） ----------------
# act: rest（手を机に）/ read（本を持つ）/ write（書く）/ hand（手を挙げる）/ sleep（机に伏せて居眠り）/ eat（給食）/ talk（となりと話す）/ play（積み木）/ crib（ゆりかご）
def ages(gs): return [n for g in gs for n in sorted(G.get(g, []), key=BIRTH.get)]
ROOMS = [   # (階, 部屋の名前, 学年の表示, 人, 動き, 大きさ, 壁の色, 部屋の種類)
    (1, "乳児室", "0〜2歳", ages([-6, -5, -4, -3]), "baby", .55, "#FFE4EC", "nursery"),
    (1, "ひよこ組", "年少・年中・年長", ages([-2, -1, 0]), "play", .6, "#FFF1C7", "kinder"),
    (2, "2年1組", "小学2年生", ages([2]), "hand", .7, "#E8F4E4", "class"),
    (2, "3年1組", "小学3年生", ages([3]), "draw", .72, "#E8F4E4", "class"),
    (2, "4年1組", "小学4年生", ages([4]), "write", .75, "#E8F4E4", "class"),
    (2, "5年1組", "小学5年生", ages([5]), "eat", .78, "#E8F4E4", "class"),
    (3, "1年A組", "中学1年生", ages([7]), "talk", .86, "#E4EEF8", "class"),
    (3, "2年A組", "中学2年生", ages([8]), "read", .88, "#E4EEF8", "class"),
    (3, "3年A組", "中学3年生", ages([9]), "study", .9, "#E4EEF8", "class"),
    (4, "1年1組", "高校1年生", ages([10]) + SECRET, "write", .95, "#F1E9F8", "class"),
    (4, "2年1組", "高校2年生", ages([11]), "sleep", .97, "#F1E9F8", "class"),
    (5, "大講義室", "大学2〜4年生", ages([16, 15, 14]), "lecture", 1.0, "#F4EFE6", "hall"),
    (6, "研究室", "大学院 修士・博士", ages([20, 19, 17]), "lab", 1.0, "#E6EEF0", "lab"),
]
# 人ごとの特別な動き・小道具（本当のその日の姿）
SPECIAL = {"鈴木大介": "shogi", "萩原聖人": "script", "多井隆晴": "mahjong", "黒沢咲": "transfer", "阿久津翔太": "crib", "瀬戸熊直樹": "pc", "鈴木たろう": "pc",
           "醍醐大": "sleep", "佐々木寿人": "sleep", "HIRO柴田": "write"}

RW, RD, RH = 6.0, 4.6, 3.0           # 部屋の幅・奥行き・高さ（m）
FL = 3.4                             # 1階の高さ
GAP = .35                            # 部屋と部屋の壁の厚み

def hide_tree(o, v=True):      # scene.py では、これより後ろで作るので、ここでも作る
    o.hide_render = v
    for c in o.children: hide_tree(c, v)
# ---------------- 材質 ----------------
def M(name, col, rough=.6, emit=0.0): return mat(name, col, rough, emit)
WHITE = M("g_white", "#F7F5EF", .7); WOOD = M("g_wood", "#C99A63", .55); WOODD = M("g_woodd", "#8A5E35", .5); METAL = M("g_metal", "#9AA3A8", .35)
BOARD = M("g_board", "#1F4F3A", .8); CHALK = M("g_chalk", "#F2F2E8", .9, .2); GLASS = M("g_glass", "#BFE3F2", .1, .8)
FLOOR = M("g_floor", "#D9B98C", .5); TILEF = M("g_tilef", "#E8E4D8", .5)

def cube(name, size, loc, m, bevel=.01, rot=(0, 0, 0), parent=None):
    return box(name, size, loc, m, bevel=bevel, rot=rot, parent=parent)

# ---------------- 建物 ----------------
FLOORS = sorted({r[0] for r in ROOMS})
def room_origin(fi, k): return Vector((k * (RW + GAP), 0, (fi - 1) * FL))
def build_room(fi, k, r):
    o = room_origin(fi, k); fl, name, lab, ppl, act, sc, wall, kind = r
    wm = M(f"wall_{name}{fi}", wall, .85)
    cube(f"fl_{fi}_{k}", (RW, RD, .12), o + Vector((0, 0, -.06)), TILEF if kind in ("lab", "hall") else FLOOR, 0)
    cube(f"bk_{fi}_{k}", (RW, .12, RH), o + Vector((0, RD / 2, RH / 2)), wm, 0)                  # 奥の壁
    cube(f"lw_{fi}_{k}", (.12, RD, RH), o + Vector((-RW / 2, 0, RH / 2)), wm, 0)                 # 左の壁
    cube(f"rw_{fi}_{k}", (.12, RD, RH), o + Vector((RW / 2, 0, RH / 2)), wm, 0)                  # 右の壁
    cube(f"cl_{fi}_{k}", (RW, RD, .1), o + Vector((0, 0, RH + .05)), WHITE, 0)                   # 天井
    # 天井の明かり（部屋ごと）
    ld = bpy.data.lights.new(f"L_{fi}_{k}", "AREA"); ld.energy = 140; ld.size = 3.2; ld.color = (1, .97, .9)
    lo = bpy.data.objects.new(f"L_{fi}_{k}", ld); add(lo); lo.location = o + Vector((0, -.2, RH - .05))
    # 窓（右の壁に明るい窓）
    for j in range(2):
        cube(f"win_{fi}_{k}_{j}", (.04, 1.2, 1.2), o + Vector((RW / 2 - .07, -1.0 + j * 1.6, 1.7)), GLASS, 0)
    if kind == "class":      # 黒板・時計・後ろの掲示
        cube(f"bb_{fi}_{k}", (.05, 3.0, 1.1), o + Vector((-RW / 2 + .09, .3, 1.65)), BOARD, .01)          # 黒板は左の壁
        cube(f"bbf_{fi}_{k}", (.06, 3.1, .06), o + Vector((-RW / 2 + .1, .3, 1.07)), WOODD, .01)
        for j in range(3): cube(f"chalk_{fi}_{k}_{j}", (.01, .5 + .3 * j, .04), o + Vector((-RW / 2 + .12, -.5 + j * .7, 1.9 - j * .22)), CHALK, 0)
        bpy.ops.mesh.primitive_cylinder_add(radius=.18, depth=.04, location=o + Vector((0, RD / 2 - .08, 2.55)), rotation=(math.pi / 2, 0, 0)); c = bpy.context.object; c.data.materials.append(WHITE)
        cube(f"kyo_{fi}_{k}", (.5, 1.2, .9), o + Vector((-RW / 2 + .6, -1.2, .45)), WOOD, .02)            # 教卓
        for j in range(5): cube(f"keiji_{fi}_{k}_{j}", (.5, .02, .4), o + Vector((-1.6 + j * .8, RD / 2 - .08, 2.15)), M(f"kj{j % 3}", ["#FFD7A8", "#BFE1F6", "#D8F0C8"][j % 3], .7), 0)   # 後ろの掲示
    elif kind == "nursery":  # 乳児室: ゆりかご・ぬいぐるみの玉・カラフルなマット
        for j, cc in enumerate(["#FF9DB5", "#9FD8F2", "#FFE07A", "#A8E6A1"]):
            cube(f"mat_{fi}_{k}_{j}", (1.4, 1.4, .03), o + Vector((-2.1 + j * 1.4, .2, .015)), M(f"mt{j}", cc, .8), 0)
        for j in range(5): sphere(f"ball_{fi}_{k}_{j}", .12, o + Vector((-2.4 + j * 1.1, 1.6, .12)), M(f"bl{j}", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7", "#FF9FF3"][j], .4))
    elif kind == "kinder":   # 幼児室: 積み木・絵本棚・おえかき
        cube(f"shelf_{fi}_{k}", (2.4, .4, 1.0), o + Vector((0, RD / 2 - .3, .5)), WOOD, .02)
        for j in range(8): cube(f"pb_{fi}_{k}_{j}", (.22, .3, .34), o + Vector((-1.0 + j * .28, RD / 2 - .32, 1.17)), M(f"pb{j % 4}", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7"][j % 4], .6), .01)
    elif kind == "hall":     # 大講義室: 大きなスクリーン
        cube(f"scr_{fi}_{k}", (.05, 3.4, 1.8), o + Vector((-RW / 2 + .09, .2, 1.85)), M("screen", "#EAF2F8", .4, .6), .01)
    elif kind == "lab":      # 研究室: ホワイトボード・本棚
        cube(f"wb_{fi}_{k}", (.05, 2.6, 1.2), o + Vector((-RW / 2 + .09, -.2, 1.65)), M("wb", "#FBFBFB", .3), .01)
        for j in range(4): cube(f"eq_{fi}_{k}_{j}", (.01, .5 + .25 * j, .04), o + Vector((-RW / 2 + .12, -.8 + j * .4, 1.95 - j * .2)), M("ink", "#2B4FA8", .5), 0)
        cube(f"bs_{fi}_{k}", (1.4, .4, 2.0), o + Vector((2.0, RD / 2 - .3, 1.0)), WOODD, .02)
        for j in range(12): cube(f"bk_{fi}_{k}_{j}", (.08, .28, .3), o + Vector((1.45 + (j % 6) * .2, RD / 2 - .32, .55 + (j // 6) * .7)), M(f"bk{j % 3}", ["#B23A48", "#2E5E8C", "#3D7A4C"][j % 3], .6), .005)

# 建物の外（屋根の上の看板・外壁の枠）
def build_outside():
    nmax = max(sum(1 for r in ROOMS if r[0] == f) for f in FLOORS)
    W = nmax * (RW + GAP); x0 = (W - RW - GAP) / 2
    top = len(FLOORS) * FL
    cube("roof", (W + .6, RD + .6, .3), Vector((x0, 0, top - .25)), M("roof", "#8A9BA3", .7), .02)
    cube("sign", (6.5, .3, 1.3), Vector((x0, -RD / 2 + .2, top + .7)), M("sign", "#177083", .5), .05)
    cube("ground", (200, 200, .1), Vector((x0, 0, -.2)), M("ground", "#7DB36A", .9), 0)
    for f in FLOORS: cube(f"slab{f}", (W + .4, RD + .4, .2), Vector((x0, 0, (f - 1) * FL - .16)), M("slab", "#E9E4DA", .8), 0)
    return x0, W, top

# ---------------- 人と机 ----------------
PEOPLE = {}      # 名前 → dict(root, body, room, act, seat)
FACE = {"class": 118, "hall": 118, "lab": 150, "nursery": 165, "kinder": 160}      # 体の向き（度）。0＝奥、180＝カメラ
def seat_people(fi, k, r):
    o = room_origin(fi, k); fl, name, lab, ppl, act, sc, wall, kind = r
    n = len(ppl); cols = min(n, 4 if kind != "hall" else 4); rows = (n + cols - 1) // cols
    for j, nm in enumerate(ppl):
        cx = (j % cols - (cols - 1) / 2) * 1.35; cy = -.4 - (j // cols) * 1.5 + (rows - 1) * .6
        if kind == "hall": cy = .2 - (j // cols) * 1.3; cx = (j % cols - (cols - 1) / 2) * 1.5
        idx = 100 + len(PEOPLE)
        pid = NAME2PID.get(nm)
        P = person(_R, pid)
        body = build_player(idx, P)
        root = bpy.data.objects[f"player{idx}"]
        for x in ("side", "spole"):      # サイドテーブルとペットボトルはしまう
            if f"{x}{idx}" in bpy.data.objects: hide_tree(bpy.data.objects[f"{x}{idx}"])
        for ob in bpy.data.objects:
            if ob.name.startswith(f"btl{idx}"): ob.hide_render = True
        # 机（体の前・腕を置ける高さ）。人といっしょに縮める
        dm = WOOD if kind != "lab" else M("labdesk", "#DDE3E6", .4)
        top_ = cube(f"desk{idx}", (.74, .46, .04), Vector((0, -.43, TOP - .02)), dm, .01, parent=root)
        for sx in (-1, 1):
            for sy in (-1, 1): limb(f"dl{idx}{sx}{sy}", (sx * .33, -.43 + sy * .19, 0), (sx * .33, -.43 + sy * .19, TOP - .04), .018, METAL, root)
        # 人の向き: 黒板（+Y）を向く。体は seat の y0=-.8 にあるので、根を「座る所 − 回した体の位置」に置く
        th = math.radians(FACE.get(kind, 120))      # 左（黒板）を向き、少しカメラ側へ。顔が見える
        root.rotation_euler = (0, 0, th); root.scale = (sc, sc, sc)
        root.location = o + Vector((cx - .8 * sc * math.sin(th), cy + .8 * sc * math.cos(th), 0))
        PEOPLE[nm] = dict(root=root, body=body, room=(fi, k), act=SPECIAL.get(nm, act), idx=idx, sc=sc, desk=Vector((cx, cy + .8 * sc - .43 * sc, TOP * sc)) + o)
        add_props(nm, root, idx)

def add_props(nm, root, idx):
    a = PEOPLE[nm]["act"]
    if a in ("read", "study", "script"):      # 本（台本）を立てて持つ
        bk = cube(f"book{idx}", (.24, .03, .30), Vector((0, -.50, TOP + .17)), M("bookc" + a, {"read": "#2E5E8C", "study": "#B23A48", "script": "#F2F2EE"}[a], .6), .005, rot=(math.radians(-18), 0, 0), parent=root)
    if a == "study":
        for j in range(3): cube(f"stk{idx}{j}", (.26, .2, .05), Vector((.22, -.36, TOP + .025 + j * .05)), M(f"stk{j}", ["#3D7A4C", "#E0A82E", "#2E5E8C"][j], .6), .005, parent=root)
    if a in ("write", "draw", "lecture"):
        cube(f"note{idx}", (.3, .22, .01), Vector((0, -.42, TOP + .005)), M("note", "#FAFAF5", .8), 0, parent=root)
    if a == "eat":           # 給食のトレイ（ご飯・おかず・牛乳）
        cube(f"tray{idx}", (.44, .32, .015), Vector((0, -.42, TOP + .008)), M("tray", "#E9C46A", .5), .005, parent=root)
        sphere(f"rice{idx}", .06, Vector((-.1, -.46, TOP + .04)), M("rice", "#FBFBF6", .7), (1, 1, .6), root)
        sphere(f"okazu{idx}", .055, Vector((.08, -.46, TOP + .04)), M("okazu", "#C0632F", .6), (1, 1, .55), root)
        limb(f"milk{idx}", (.15, -.33, TOP + .01), (.15, -.33, TOP + .12), .03, M("milk", "#FFFFFF", .5), root)
    if a == "shogi":         # 将棋盤と駒
        cube(f"ban{idx}", (.36, .36, .06), Vector((0, -.42, TOP + .03)), M("ban", "#E8C27A", .5), .005, parent=root)
        for j in range(8): cube(f"koma{idx}{j}", (.03, .03, .012), Vector((-.14 + (j % 4) * .09, -.5 + (j // 4) * .14, TOP + .066)), M("koma", "#F3DFA2", .5), .002, parent=root)
    if a == "mahjong":       # 麻雀牌（この前年にプロ入り）
        for j in range(8): cube(f"mj{idx}{j}", (.026, .02, .035), Vector((-.1 + j * .029, -.5, TOP + .018)), M("mjt", "#F4F1E6", .4), .003, parent=root)
    if a == "pc":            # ノートパソコン
        cube(f"pcb{idx}", (.34, .24, .015), Vector((0, -.42, TOP + .008)), METAL, .005, parent=root)
        cube(f"pcs{idx}", (.34, .015, .22), Vector((0, -.32, TOP + .12)), M("pcs", "#2A6FB0", .3, .8), .005, rot=(math.radians(-12), 0, 0), parent=root)
    if a == "play":          # 積み木
        for j in range(5): cube(f"tsumiki{idx}{j}", (.08, .08, .08), Vector((-.15 + (j % 3) * .1, -.45, TOP + .04 + (j // 3) * .08)), M(f"tk{j % 4}", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7"][j % 4], .5), .005, parent=root)
    if a == "transfer":      # 転校生の名札（？）
        cube(f"q{idx}", (.18, .02, .18), Vector((.25, -.62, TOP + .15)), M("qq", "#E75620", .5, .3), .01, parent=root)
    if a == "crib":          # ゆりかご（机の代わり）と風船
        hide_tree(bpy.data.objects[f"desk{idx}"])
        cube(f"crib{idx}", (.9, .6, .05), Vector((0, -.8, .45)), M("crib", "#F7D6E0", .6), .02, parent=root)
        for j in range(3): sphere(f"bal{idx}{j}", .14, Vector((-.3 + j * .3, -.5, 1.9 + .1 * (j % 2))), M(f"bal{j}", ["#FF6B9A", "#6CC4FF", "#FFD93D"][j], .3), (1, 1, 1.15), root)

# ---------------- 動き（t 秒）----------------
def pose_person(nm, t):
    p = PEOPLE[nm]; B = p["body"]; a = p["act"]; R = Vector(B["R"]["rest"]); L = Vector(B["L"]["rest"]); ph = (p["idx"] * .7) % 6.28
    head = B["head"]; head.rotation_euler = (math.radians(8), 0, 0)
    if a in ("read", "study", "script"):
        pose_body(B, Vector((.12, -.52, TOP + .17)), Vector((-.12, -.52, TOP + .17)))
        head.rotation_euler = (math.radians(14 + 3 * math.sin(t * 1.3 + ph)), 0, 0)
    elif a in ("write", "draw", "lecture"):
        pose_body(B, Vector((.05 + .04 * math.sin(t * 6 + ph), -.42 + .02 * math.sin(t * 9 + ph), TOP + .04)), None)
        head.rotation_euler = (math.radians(20), 0, 0)
    elif a == "hand":        # 順番に手を挙げる
        up = math.sin(t * 1.6 + ph) > .2
        pose_body(B, Vector((.22, -.66, 1.55)) if up else R, None)
    elif a == "eat":
        k = (math.sin(t * 3 + ph) + 1) / 2
        pose_body(B, R.lerp(Vector((.05, -.62, 1.12)), k), Vector((-.1, -.46, TOP + .05)))
    elif a == "talk":        # となりを向いて話す
        sgn = 1 if p["idx"] % 2 == 0 else -1
        head.rotation_euler = (math.radians(6), 0, math.radians(28 * sgn + 6 * math.sin(t * 4 + ph)))
        pose_body(B, R + Vector((0, 0, .05 * max(0, math.sin(t * 5 + ph)))), None)
    elif a == "sleep":       # 机に伏せて居眠り（上体を前へ・頭を下げる）
        pose_body(B, Vector((.1, -.48, TOP + .05)), Vector((-.1, -.48, TOP + .05)))
        B["torso"].rotation_euler = (B["torso_rx"] - .45, 0, 0); B["torso"].location = B["torso_loc"] + Vector((0, .1, -.1))
        B["collar"].location = B["collar_loc"] + Vector((0, .2, -.2))
        head.location = B["head_loc"] + Vector((0, .3, -.32 - .01 * math.sin(t * 2))); head.rotation_euler = (math.radians(55), 0, 0)
    elif a == "shogi":       # 駒を指す
        k = (math.sin(t * 2 + ph) + 1) / 2
        pose_body(B, R.lerp(Vector((.02, -.45, TOP + .1)), k), None); head.rotation_euler = (math.radians(24), 0, 0)
    elif a == "mahjong":     # 牌をならべる
        pose_body(B, Vector((.04 * math.sin(t * 4), -.5, TOP + .06)), Vector((-.08, -.5, TOP + .06))); head.rotation_euler = (math.radians(22), 0, 0)
    elif a == "pc":
        pose_body(B, Vector((.08, -.46, TOP + .04 + .01 * abs(math.sin(t * 12 + ph)))), Vector((-.08, -.46, TOP + .04 + .01 * abs(math.sin(t * 11)))))
        head.rotation_euler = (math.radians(10), 0, 0)
    elif a == "play":
        k = (math.sin(t * 2.2 + ph) + 1) / 2
        pose_body(B, R.lerp(Vector((.0, -.45, TOP + .18)), k), None)
    else:
        pose_body(B, R, None)

# ---------------- 組み立て ----------------
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)      # scene.py の会場は使わない
w = bpy.data.worlds.new("gw"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = hexc("#BFE3F5"); w.node_tree.nodes["Background"].inputs[1].default_value = .9
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 1.4; so = bpy.data.objects.new("sun", sun); add(so); so.rotation_euler = (math.radians(55), 0, math.radians(30))
cnt = {}
for r in ROOMS:
    fi = r[0]; k = cnt.get(fi, 0); cnt[fi] = k + 1
    build_room(fi, k, r); seat_people(fi, k, r)
X0, WALLW, TOPZ = build_outside()
print("PEOPLE", len(PEOPLE), flush=True)

# ---------------- カメラの道すじ ----------------
order = []; cnt = {}
for r in ROOMS:
    fi = r[0]; k = cnt.get(fi, 0); cnt[fi] = k + 1; order.append((fi, k, r))
# 秒数は声（gakuen_voice.py の voice.json）の長さで決める。句のあいだ .08 秒・前後に少し余白
VOICE = arg("--voice", "")
VL = [sum(d for _, d in L) + .08 * (len(L) - 1) for L in json.load(open(VOICE, encoding="utf-8"))] if VOICE else [5.0] + [3.6] * len(order) + [4.0]
LEAD = .35       # 部屋に着いてから声が始まるまで
INTRO = VL[0] + .6
SHOTS = [max(3.0, v + LEAD + .7) for v in VL[1:1 + len(order)]]
OUTRO = VL[-1] + 1.4
T0 = [INTRO]
for d in SHOTS: T0.append(T0[-1] + d)
T_END = T0[-1] + OUTRO
def room_cam(fi, k, u):
    o = room_origin(fi, k)
    x = -1.5 + 3.0 * u
    loc = o + Vector((x + .4, -RD / 2 - .55, 1.45)); look = o + Vector((x, .2, 1.0))
    return loc, look, 30
def outside_cam(u, rev=False):
    c = Vector((X0, 0, len(FLOORS) * FL / 2))
    a = math.radians(-90 + (25 if rev else -25) * (1 - u))
    d = 26 - 6 * u
    return c + Vector((math.cos(a) * d, math.sin(a) * d, 4 + 3 * (1 - u))), c, 26
def cam_at(t):
    if t < INTRO:      # 建物の外から寄る
        u = t / INTRO; loc, look, lens = outside_cam(u)
        a = room_cam(*order[0][:2], 0)
        k = max(0, (u - .6) / .4); k = k * k * (3 - 2 * k)
        return loc.lerp(a[0], k), look.lerp(a[1], k), lens + (a[2] - lens) * k
    i = max(j for j in range(len(T0)) if T0[j] <= t)
    if i >= len(order):        # 最後: 外へ引いて、屋上の看板まで
        u = min(1, (t - T0[-1]) / OUTRO); a = room_cam(*order[-1][:2], 1)
        c = Vector((X0, 0, len(FLOORS) * FL * .55)); b = (c + Vector((0, -30, 6)), c + Vector((0, 0, 2)), 26)
        k = u * u * (3 - 2 * u)
        return a[0].lerp(b[0], k), a[1].lerp(b[1], k), a[2] + (b[2] - a[2]) * k
    u = (t - T0[i]) / SHOTS[i]
    fi, k, r = order[i]
    TR = .55 / SHOTS[i]      # 次の部屋へ移る時間（0.55秒）
    if u > 1 - TR and i + 1 < len(order):      # 次の部屋へ（となりへ流れる／上の階へ上がる）
        nf, nk, _ = order[i + 1]; v = (u - (1 - TR)) / TR; v = v * v * (3 - 2 * v)
        a = room_cam(fi, k, 1); b = room_cam(nf, nk, 0)
        mid = (a[0] + b[0]) / 2 + Vector((0, -1.5, 0))
        loc = (1 - v) ** 2 * a[0] + 2 * (1 - v) * v * mid + v * v * b[0]
        return loc, a[1].lerp(b[1], v), 30
    return room_cam(fi, k, u / (1 - TR))

cam_data = bpy.data.cameras.new("gcam"); cam_data.sensor_fit = "HORIZONTAL"; cam_data.sensor_width = 36; cam_data.clip_end = 500
cam = bpy.data.objects.new("gcam", cam_data); add(cam); sc.camera = cam
def pose(t):
    for nm in PEOPLE: pose_person(nm, t)
    loc, look, lens = cam_at(t)
    cam.location = loc; cam.rotation_euler = (look - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = lens

tl = dict(fps=FPS, end=T_END, intro=INTRO, outro=OUTRO, lead=LEAD, outro_t=T0[-1],
          rooms=[dict(t=[T0[i], T0[i + 1]], floor=fi, name=r[1], label=r[2], people=r[3], act=r[4]) for i, (fi, k, r) in enumerate(order)],
          young=YOUNG, day=str(DAY))
json.dump(tl, open(os.path.join(OUT, "gk_timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
NF = int(math.ceil(T_END * FPS))
r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
r_.resolution_x, r_.resolution_y = SIZE; r_.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
if "--norender" in sys.argv: print("NF", NF, "END", T_END); sys.exit(0)
only = arg("--frames", "")
todo = range(NF)
if only:
    if "-" in only: a_, b_ = only.split("-"); todo = range(int(a_), min(NF, int(b_) + 1))
    else: todo = [int(v) for v in only.split(",")]
for f in todo:
    fp = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(fp): continue
    pose(f / FPS); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
print("DONE", NF, flush=True)

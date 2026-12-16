# -*- coding: utf-8 -*-
"""空想「Mリーグ学園」の3D動画 v2（2026-12-16 ユーザーの指定）。scene.py --scene gakuen から読む（選手の形・腕の動きは scene.py のもの）。
最年少（阿久津翔太）が生まれた1996年4月23日の「町」を、空から見て、下の年から順に1か所ずつ寄っていく:
  産院の新生児室（0歳）→ 保育園の部屋（1〜2歳）・園庭（3〜5歳）→ 小学校と中学校（同じ敷地・1つの校庭）→ 少しはなれた丘の上の高校 → 広いキャンパスの大学・大学院
建物の外を映してから、中へ入る。中は場面ごとの「セット」（町の外に置く）で、全身グレーのモブがガヤガヤする中に選手を置く。
選手の名前と年齢は gakuen_clip.py が頭の上に出す（このファイルが、コマごとの頭の画面の位置を gk_tags.json に書く）。
  名前を出すのはこの動画だけの例外（2026-12-16 ユーザーの指定）。
場面（SETS）・台本（gakuen_voice.py の LINES）・カメラ（PLAN）は同じ順番。秒数は声の長さ（--voice の voice.json）で決める。
"""
import ast, datetime as dt, json, random, re as _re
from bpy_extras.object_utils import world_to_camera_view
_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_src = open(os.path.join(_TOOLS, "mleague_teams_sheet.py"), encoding="utf-8").read()      # Blender の Python は古いので、生年月日の表だけ文字で読む
_BIRTH = ast.literal_eval(_re.search(r"^BIRTH = (\{.*?\})\n", _src, _re.S | _re.M).group(1))
NOW = {p["name"] for p in json.load(open(os.path.join(_TOOLS, "data", "mleague_career.json"), encoding="utf-8"))["players"]}
BIRTH = {n: dt.date.fromisoformat(v) for n, v in _BIRTH.items() if n in NOW}
YOUNG = max(BIRTH, key=BIRTH.get); DAY = BIRTH[YOUNG]
def entry(b): return b.year + 7 if (b.month, b.day) >= (4, 2) else b.year + 6
def grade(n): return DAY.year - entry(BIRTH[n]) + 1
def age(n): b = BIRTH[n]; return DAY.year - b.year - ((DAY.month, DAY.day) < (b.month, b.day))
NAME2PID = {v["name"]: k for k, v in _R["people"].items()}
G = {}
for n in BIRTH: G.setdefault(grade(n), []).append(n)
SECRET = sorted(NOW - set(BIRTH))
def ppl(*gs): return [n for g in gs for n in sorted(G.get(g, []), key=BIRTH.get)]
rnd = random.Random(1996)

def hide_tree(o, v=True):
    o.hide_render = v
    for c in o.children: hide_tree(c, v)
def M(name, col, rough=.6, emit=0.0): return mat(name, col, rough, emit)
# 速く作る: 同じ形（立方体・円柱・球）のメッシュを材質ごとに1つだけ作って使い回す（bpy.ops は物が増えるほど遅くなり、モブ数百人で40分以上かかった）
_MESH = {}
def _mesh(kind, m):
    k = (kind, m.name)
    if k not in _MESH:
        if kind == "cube": bpy.ops.mesh.primitive_cube_add(size=1)
        elif kind == "cyl": bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1, vertices=12)
        else: bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8)
        o = bpy.context.object; me = o.data; me.materials.append(m)
        for poly in me.polygons: poly.use_smooth = kind != "cube"
        bpy.data.objects.remove(o, do_unlink=True); _MESH[k] = me
    return _MESH[k]
def _obj(name, me, parent):
    o = bpy.data.objects.new(name, me); add(o)
    if parent: o.parent = parent
    return o
def cube(name, size, loc, m, bevel=.01, rot=(0, 0, 0), parent=None):
    o = _obj(name, _mesh("cube", m), parent); o.location = Vector(loc); o.scale = size; o.rotation_euler = rot; return o
def flimb(name, a, b, r, m, parent=None):
    a, b = Vector(a), Vector(b); d = b - a; o = _obj(name, _mesh("cyl", m), parent)
    o.location = (a + b) / 2; o.scale = (r, r, max(d.length, 1e-4)); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); return o
def fsphere(name, r, loc, m, scale=(1, 1, 1), parent=None):
    o = _obj(name, _mesh("sph", m), parent); o.location = Vector(loc); o.scale = (r * scale[0], r * scale[1], r * scale[2]); return o
WHITE = M("g_white", "#F7F5EF", .7); WOOD = M("g_wood", "#C99A63", .55); WOODD = M("g_woodd", "#8A5E35", .5); METAL = M("g_metal", "#9AA3A8", .35)
BOARD = M("g_board", "#1F4F3A", .8); CHALK = M("g_chalk", "#F2F2E8", .9, .2); GLASS = M("g_glass", "#BFE3F2", .1, .6)
FLOORW = M("g_floor", "#D9B98C", .5); TILEF = M("g_tilef", "#E8E4D8", .5); MOB = M("g_mob", "#A3A9AC", .75); MOBD = M("g_mobd", "#8E9497", .75)
PAPER = M("g_paper", "#FAFAF5", .8)

# ---------------- 場面（セット） ----------------
SETS = [
    dict(key="newborn", place="産院", room="新生児室", label="生まれたその日・0歳", people=ppl(-6), act="baby", sc=.40, wall="#FCE8EE"),
    dict(key="toddler", place="保育園", room="ひよこ組", label="1歳・2歳", people=ppl(-4, -3), act="blocks", sc=.48, wall="#FFF1C7"),
    dict(key="kinder", place="保育園", room="ゆり組", label="年少〜年長・3〜5歳", people=ppl(-2, -1, 0), act="draw", sc=.58, wall="#FDE7D2"),
    # 小学生は学年ごとにやっていることを変える（2026-12-16 ユーザーの指定: 国語・理科の実験・虫取り・おにごっこ）
    dict(key="e2", place="小学校", room="2年1組 国語", label="小学2年生・7歳", people=ppl(2), act="read", sc=.70, wall="#E8F4E4"),
    dict(key="e3", place="小学校", room="昼休みの校庭", label="小学3年生・8歳", people=ppl(3), act="run", sc=.72, wall=None),
    dict(key="e4", place="小学校", room="校庭のすみ", label="小学4年生・9歳", people=ppl(4), act="net", sc=.75, wall=None),
    dict(key="e5", place="小学校", room="理科室", label="小学5年生・10歳", people=ppl(5), act="exp", sc=.78, wall="#E9EEF0"),
    dict(key="j1", place="中学校", room="1年A組 休み時間", label="中学1年生・12歳", people=ppl(7), act="talk", sc=.86, wall="#E4EEF8"),
    dict(key="j2", place="中学校", room="図書室", label="中学2年生・13歳", people=ppl(8), act="read", sc=.88, wall="#EFE6D8"),
    dict(key="j3", place="中学校", room="3年A組", label="中学3年生・14歳", people=ppl(9), act="study", sc=.90, wall="#E4EEF8"),
    dict(key="h1", place="高校", room="1年1組", label="高校1年生・15歳", people=ppl(10) + SECRET, act="write", sc=.95, wall="#F1E9F8"),
    dict(key="h2", place="高校", room="2年1組", label="高校2年生・16歳", people=ppl(11), act="sleep", sc=.97, wall="#F1E9F8"),
    dict(key="u", place="大学", room="大講義室", label="大学2〜4年生・19〜21歳", people=ppl(14, 15, 16), act="lecture", sc=1.0, wall="#F4EFE6"),
    dict(key="g", place="大学院", room="研究室", label="大学院 修士・博士・22〜25歳", people=ppl(17, 19, 20), act="lab", sc=1.0, wall="#E6EEF0"),
]
SPECIAL = {"鈴木大介": "shogi", "萩原聖人": "script", "多井隆晴": "mahjong", "黒沢咲": "transfer", "瀬戸熊直樹": "pc", "鈴木たろう": "pc"}
def gname(g):
    if g <= -5: return "赤ちゃん"
    if g <= -3: return f"{g + 5}歳児"
    if g <= 0: return {-2: "年少", -1: "年中", 0: "年長"}[g]
    if g <= 6: return f"小学{g}年"
    if g <= 9: return f"中学{g - 6}年"
    if g <= 12: return f"高校{g - 9}年"
    if g <= 16: return f"大学{g - 12}年"
    if g <= 18: return f"修士{g - 16}年"
    return f"博士{g - 18}年"
GLABEL = {n: f"{gname(grade(n))}・{max(0, grade(n) + 5)}歳" for n in BIRTH}      # 学年＋その学年の年齢（学年＋5歳）
for n in SECRET: GLABEL[n] = "高校1年・転校生"

# ---------------- 人（選手）と、グレーのモブ ----------------
PEOPLE = {}
def school_chair(name, parent, local):
    """学校のいす（木の座面と背もたれ・4本の脚）"""
    e = bpy.data.objects.new(name, None); add(e); e.parent = parent; e.location = local
    cube(name + "s", (.42, .40, .04), Vector((0, 0, .46)), WOOD, .01, parent=e)
    cube(name + "b", (.42, .04, .32), Vector((0, -.2, .72)), WOOD, .01, parent=e)
    for sx in (-1, 1):
        for sy in (-1, 1): flimb(name + f"l{sx}{sy}", (sx * .18, sy * .17, 0), (sx * .18, sy * .17, .45), .014, METAL, e)
    return e
PANTS = M("g_pants", "#2E3A48", .7); SHOE = M("g_shoe", "#F2F2F2", .5)
def place_player(nm, loc, th, sc, act, desk=True, chair=True, stand=False, path=None):
    idx = 100 + len(PEOPLE); P = person(_R, NAME2PID.get(nm)); body = build_player(idx, P)
    root = bpy.data.objects[f"player{idx}"]
    for x in ("side", "spole", "seat", "back", "cpole", "cfoot"):      # 卓の椅子・サイドテーブルはしまう（学校のいすを置く）
        if f"{x}{idx}" in bpy.data.objects: hide_tree(bpy.data.objects[f"{x}{idx}"])
    for ob in bpy.data.objects:
        if ob.name.startswith(f"btl{idx}"): ob.hide_render = True
    if chair: school_chair(f"sch{idx}", root, Vector((0, -.83, 0)))
    if desk:
        cube(f"desk{idx}", (.64, .46, .03), Vector((0, -.43, TOP - .015)), WOOD, .01, parent=root)
        cube(f"deskb{idx}", (.6, .42, .12), Vector((0, -.40, TOP - .1)), M("deskbox", "#9AA3A8", .5), .005, parent=root)
        for sx in (-1, 1):
            for sy in (-1, 1): flimb(f"dl{idx}{sx}{sy}", (sx * .29, -.43 + sy * .19, 0), (sx * .29, -.43 + sy * .19, TOP - .04), .014, METAL, root)
    root.rotation_euler = (0, 0, th); root.scale = (sc, sc, sc)
    root.location = Vector(loc) - Vector((.8 * sc * math.sin(th), -.8 * sc * math.cos(th), 0))      # 体（体の中の y=-.8）が loc に来るように
    # 下半身（2026-12-16 ユーザーの指摘で作り直し）: 腰・もも・すね・靴。大きな頭の体に合わせて、脚は胴とほぼ同じ長さ（もも .31・すね .29）
    # 座る: ももは座面にそって前へ、すねは下へ。立つ: 体の高さはそのまま、脚をまっすぐ下へ。走る: move_runners が毎コマ動かす
    # 脚は scene.py の limb（半径 r・長さ1の円柱）で作る（set_limb で長さだけ変えて動かすため。速い flimb は形が違う）
    legs = []
    if act != "baby":
        y0 = -.80; HIP = .62
        cube(f"hip{idx}", (.36, .24, .14), Vector((0, y0, HIP + .02)), PANTS, parent=root)
        for sx in (-1, 1):
            hp = Vector((sx * .095, y0, HIP))
            if stand: kn = hp + Vector((0, 0, -.31)); an = kn + Vector((0, 0, -.29))
            else: kn = hp + Vector((0, .34, -.08)); an = kn + Vector((0, .03, -.44))
            th_ = limb(f"thigh{idx}{sx}", hp, kn, .072, PANTS, root); sh_ = limb(f"shin{idx}{sx}", kn, an, .06, PANTS, root)
            so_ = cube(f"shoe{idx}{sx}", (.11, .2, .07), an + Vector((0, .04, 0)), SHOE, parent=root)
            legs.append((th_, sh_, so_, sx, hp))
    PEOPLE[nm] = dict(root=root, body=body, act=SPECIAL.get(nm, act), idx=idx, sc=sc, base=root.location.copy(), th=th, path=path, stand=stand, legs=legs)
    add_props(nm, root, idx)
    return root
def run_path(c, rx, ry, w, ph):
    """だ円を走る道すじ（t → 位置・向き）"""
    def f(t):
        a = w * t + ph; p = c + Vector((rx * math.cos(a), ry * math.sin(a), 0))
        v = Vector((-rx * math.sin(a), ry * math.cos(a), 0)) * (1 if w > 0 else -1)
        return p, math.atan2(-v.x, v.y)
    return f

MOBS = []        # (根, 頭, 座る/立つ, 位相)
MOBRUN = []      # (根, 道すじ, 大きさ)
def mob(loc, th, sc, pose="sit", desk=True, path=None):
    """全身グレーのモブ（いすに座る／立つ）。顔なし"""
    i = len(MOBS); r = bpy.data.objects.new(f"mob{i}", None); add(r); r.location = loc; r.rotation_euler = (0, 0, th); r.scale = (sc, sc, sc)
    m = MOB if i % 3 else MOBD
    if pose == "sit":
        school_chair(f"mch{i}", r, Vector((0, -.03, 0)))
        cube(f"mt{i}", (.36, .22, .48), Vector((0, 0, .74)), m, .08, parent=r)
        cube(f"mth{i}", (.32, .42, .12), Vector((0, .17, .52)), m, .05, parent=r)          # もも
        for sx in (-1, 1): flimb(f"msh{i}{sx}", (sx * .08, .36, .5), (sx * .08, .38, .04), .05, m, r)
        hz = 1.18
        if desk:
            cube(f"md{i}", (.64, .46, .03), Vector((0, .40, TOP - .015)), WOOD, .01, parent=r)
            for sx in (-1, 1):
                for sy in (-1, 1): flimb(f"mdl{i}{sx}{sy}", (sx * .29, .40 + sy * .19, 0), (sx * .29, .40 + sy * .19, TOP - .04), .014, METAL, r)
        for sx in (-1, 1): flimb(f"ma{i}{sx}", (sx * .2, 0, .92), (sx * .16, .32, TOP + .03), .045, m, r)
    else:
        for sx in (-1, 1): flimb(f"ml{i}{sx}", (sx * .09, 0, 0), (sx * .09, 0, .82), .06, m, r)
        cube(f"mt{i}", (.38, .22, .56), Vector((0, 0, 1.1)), m, .08, parent=r)
        for sx in (-1, 1): flimb(f"ma{i}{sx}", (sx * .22, 0, 1.34), (sx * .26, .06, .86), .045, m, r)
        hz = 1.55
    hd = bpy.data.objects.new(f"mh{i}", None); add(hd); hd.parent = r; hd.location = (0, 0, hz)
    fsphere(f"mhs{i}", .14, Vector((0, 0, 0)), m, (1, 1, 1.1), hd)
    MOBS.append((r, hd, pose, rnd.random() * 6.28))
    if path: MOBRUN.append((r, path, sc))
    return r

def add_props(nm, root, idx):
    a = PEOPLE[nm]["act"]
    def on(name, size, loc, m, rot=(0, 0, 0)): return cube(f"{name}{idx}", size, Vector(loc), m, .005, rot=rot, parent=root)
    if a in ("read", "study", "script"): on("book", (.24, .03, .30), (0, -.50, TOP + .17), M("bookc" + a, {"read": "#2E5E8C", "study": "#B23A48", "script": "#F2F2EE"}[a], .6), (math.radians(-18), 0, 0))
    if a == "study":
        for j in range(3): on(f"stk{j}", (.26, .2, .05), (.22, -.36, TOP + .025 + j * .05), M(f"stk{j}", ["#3D7A4C", "#E0A82E", "#2E5E8C"][j], .6))
    if a in ("write", "lecture", "hand"): on("note", (.3, .22, .01), (0, -.42, TOP + .005), PAPER)
    if a == "draw":
        on("paper", (.42, .3, .005), (0, -.42, TOP + .003), PAPER)
        for j in range(4): on(f"cray{j}", (.08, .012, .012), (.18, -.5 + j * .03, TOP + .01), M(f"cr{j}", ["#E63946", "#2A9D8F", "#F4A261", "#457B9D"][j], .5))
    if a == "eat":
        on("tray", (.44, .32, .015), (0, -.42, TOP + .008), M("tray", "#E9C46A", .5))
        fsphere(f"rice{idx}", .06, Vector((-.1, -.46, TOP + .04)), M("rice", "#FBFBF6", .7), (1, 1, .6), root)
        fsphere(f"okazu{idx}", .055, Vector((.08, -.46, TOP + .04)), M("okazu", "#C0632F", .6), (1, 1, .55), root)
        flimb(f"milk{idx}", (.15, -.33, TOP + .01), (.15, -.33, TOP + .12), .03, M("milk", "#FFFFFF", .5), root)
    if a == "shogi":
        on("ban", (.36, .36, .06), (0, -.42, TOP + .03), M("ban", "#E8C27A", .5))
        for j in range(8): on(f"koma{j}", (.03, .03, .012), (-.14 + (j % 4) * .09, -.5 + (j // 4) * .14, TOP + .066), M("koma", "#F3DFA2", .5))
    if a == "mahjong":
        for j in range(10): on(f"mj{j}", (.026, .02, .035), (-.13 + j * .029, -.5, TOP + .018), M("mjt", "#F4F1E6", .4))
    if a == "pc":
        on("pcb", (.34, .24, .015), (0, -.42, TOP + .008), METAL)
        on("pcs", (.34, .015, .22), (0, -.32, TOP + .12), M("pcs", "#2A6FB0", .3, .8), (math.radians(-12), 0, 0))
    if a == "exp":           # ビーカーとフラスコ（色の水）
        flimb(f"beak{idx}", (.1, -.5, TOP), (.1, -.5, TOP + .14), .05, GLASS, root)
        flimb(f"beakw{idx}", (.1, -.5, TOP + .005), (.1, -.5, TOP + .07), .045, M("chem" + str(idx % 3), ["#59C3F0", "#F07CA8", "#8BE07A"][idx % 3], .1, .6), root)
        fsphere(f"flask{idx}", .06, Vector((-.12, -.48, TOP + .06)), GLASS, parent=root); flimb(f"flaskn{idx}", (-.12, -.48, TOP + .1), (-.12, -.48, TOP + .2), .018, GLASS, root)
    if a == "net":           # 虫取りあみ（右手に）
        hn = PEOPLE[nm]["body"]["R"]["hand"]
        flimb(f"netp{idx}", (0, 0, 0), (0, .05, .9), .012, M("netpole", "#E9C46A", .5), hn)
        bpy.ops.mesh.primitive_torus_add(major_radius=.16, minor_radius=.012, location=(0, .05, 1.05)); tr = bpy.context.object; tr.name = f"netr{idx}"; tr.data.materials.append(M("netring", "#F4F4F4", .4)); tr.parent = hn
        fsphere(f"netb{idx}", .15, Vector((0, .05, .95)), M("netmesh", "#E8F6EE", .9), (1, 1, 1.1), hn)
        cube(f"kago{idx}", (.18, .12, .16), Vector((-.25, -.75, .55)), M("kago", "#7FC8A9", .5), .03, parent=root)
    if a == "plush":         # 机の上にぬいぐるみ（くま）
        fsphere(f"plb{idx}", .1, Vector((0, -.45, TOP + .1)), M("plush" + str(idx % 3), ["#C68B59", "#F2C6DE", "#9AD0EC"][idx % 3], .9), (1, .9, 1.1), root)
        fsphere(f"plh{idx}", .075, Vector((0, -.45, TOP + .24)), M("plush" + str(idx % 3), ["#C68B59", "#F2C6DE", "#9AD0EC"][idx % 3], .9), parent=root)
        for sx in (-1, 1): fsphere(f"ple{idx}{sx}", .03, Vector((sx * .05, -.45, TOP + .31)), M("plush" + str(idx % 3), ["#C68B59", "#F2C6DE", "#9AD0EC"][idx % 3], .9), parent=root)
    if a == "blocks":
        for j in range(6): on(f"tsumiki{j}", (.08, .08, .08), (-.15 + (j % 3) * .1, -.45, TOP + .04 + (j // 3) * .08), M(f"tk{j % 4}", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7"][j % 4], .5))

# ---------------- 動き（t 秒）----------------
def pose_person(nm, t):
    p = PEOPLE[nm]; B = p["body"]; a = p["act"]; R = Vector(B["R"]["rest"]); ph = (p["idx"] * .7) % 6.28
    head = B["head"]; head.rotation_euler = (math.radians(8), 0, 0)
    if a in ("read", "study", "script"):
        pose_body(B, Vector((.12, -.52, TOP + .17)), Vector((-.12, -.52, TOP + .17))); head.rotation_euler = (math.radians(14 + 3 * math.sin(t * 1.3 + ph)), 0, 0)
    elif a in ("write", "draw", "lecture"):
        pose_body(B, Vector((.05 + .04 * math.sin(t * 6 + ph), -.42 + .02 * math.sin(t * 9 + ph), TOP + .04)), None); head.rotation_euler = (math.radians(20), 0, 0)
    elif a == "hand":
        up = math.sin(t * 1.6 + ph) > -.3
        pose_body(B, Vector((.22, -.66, 1.6)) if up else R, None); head.rotation_euler = (math.radians(-4), 0, 0)
    elif a == "eat":
        k = (math.sin(t * 3 + ph) + 1) / 2; pose_body(B, R.lerp(Vector((.05, -.62, 1.12)), k), Vector((-.1, -.46, TOP + .05)))
    elif a == "talk":
        sgn = 1 if p["idx"] % 2 == 0 else -1
        head.rotation_euler = (math.radians(4), 0, math.radians(30 * sgn + 8 * math.sin(t * 4 + ph)))
        pose_body(B, R + Vector((0, 0, .08 * max(0, math.sin(t * 5 + ph)))), None)
    elif a == "sleep":
        pose_body(B, Vector((.1, -.48, TOP + .05)), Vector((-.1, -.48, TOP + .05)))
        B["torso"].rotation_euler = (B["torso_rx"] - .45, 0, 0); B["torso"].location = B["torso_loc"] + Vector((0, .1, -.1))
        B["collar"].location = B["collar_loc"] + Vector((0, .2, -.2))
        head.location = B["head_loc"] + Vector((0, .3, -.32 - .01 * math.sin(t * 2))); head.rotation_euler = (math.radians(55), 0, 0)
    elif a == "shogi":
        k = (math.sin(t * 2 + ph) + 1) / 2; pose_body(B, R.lerp(Vector((.02, -.45, TOP + .1)), k), None); head.rotation_euler = (math.radians(24), 0, 0)
    elif a == "mahjong":
        pose_body(B, Vector((.04 * math.sin(t * 4), -.5, TOP + .06)), Vector((-.08, -.5, TOP + .06))); head.rotation_euler = (math.radians(22), 0, 0)
    elif a == "pc":
        pose_body(B, Vector((.08, -.46, TOP + .04 + .01 * abs(math.sin(t * 12 + ph)))), Vector((-.08, -.46, TOP + .04 + .01 * abs(math.sin(t * 11))))); head.rotation_euler = (math.radians(10), 0, 0)
    elif a == "plush":       # ぬいぐるみをなでる
        k = (math.sin(t * 2.5 + ph) + 1) / 2; pose_body(B, Vector((.06, -.47, TOP + .2 + .06 * k)), Vector((-.06, -.47, TOP + .14))); head.rotation_euler = (math.radians(16), 0, math.radians(8 * math.sin(t + ph)))
    elif a in ("blocks", "sand"):
        k = (math.sin(t * 2.2 + ph) + 1) / 2; pose_body(B, R.lerp(Vector((.0, -.45, TOP + .18)), k), None)
    elif a == "exp":
        k = (math.sin(t * 1.8 + ph) + 1) / 2; pose_body(B, R.lerp(Vector((.1, -.5, TOP + .12)), k), None); head.rotation_euler = (math.radians(22), 0, 0)
    elif a == "net":         # あみをふる
        k = math.sin(t * 2.4 + ph); pose_body(B, Vector((.25 + .12 * k, -.55, 1.2 + .15 * k)), None); head.rotation_euler = (math.radians(-6), 0, math.radians(10 * k))
    elif a == "run":         # 走る（腕をふる）
        k = math.sin(t * 9 + ph); pose_body(B, R + Vector((0, .12 * k, .05)), L_ := Vector(B["L"]["rest"]) + Vector((0, -.12 * k, .05))); head.rotation_euler = (math.radians(-2), 0, 0)
    elif a == "baby":        # ベビーベッドで手をばたばた
        pose_body(B, R + Vector((0, 0, .1 * math.sin(t * 5))), None); head.rotation_euler = (math.radians(-10), 0, math.radians(15 * math.sin(t * 1.5)))
    elif a == "transfer":    # 黒板の前であいさつ。少しおじぎ
        k = max(0, math.sin(t * 1.2)); head.rotation_euler = (math.radians(8 + 18 * k), 0, 0); pose_body(B, R, None)
    else: pose_body(B, R, None)
def move_runners(t):
    for nm, p in PEOPLE.items():
        if p["path"]:
            q, th = p["path"](t); r = p["root"]; sc_ = p["sc"]
            r.rotation_euler = (0, 0, th); r.location = q - Vector((.8 * sc_ * math.sin(th), -.8 * sc_ * math.cos(th), 0)) + Vector((0, 0, .03 * sc_ * abs(math.sin(t * 9))))
            for thg, shn, sho, sx, hp in p["legs"]:      # ももを前後にふって、ひざを曲げる
                ph_ = t * 9 + (0 if sx > 0 else math.pi); a = .6 * math.sin(ph_); kn = hp + Vector((0, .31 * math.sin(a), -.31 * math.cos(a)))
                bend = .9 * (.5 + .5 * math.sin(ph_ - 1.2)); an = kn + Vector((0, .29 * math.sin(a - bend), -.29 * math.cos(a - bend)))
                set_limb(thg, hp, kn); set_limb(shn, kn, an); sho.location = an + Vector((0, .04, 0))
    for r, path, sc_ in MOBRUN:
        q, th = path(t); r.location = q + Vector((0, 0, .03 * abs(math.sin(t * 9 + q.x)))); r.rotation_euler = (0, 0, th)
def pose_mobs(t):
    move_runners(t)
    for r, hd, pose, ph in MOBS:
        hd.rotation_euler = (math.radians(6 * math.sin(t * 2 + ph)), 0, math.radians(35 * math.sin(t * .9 + ph)))      # 横を向いておしゃべり
        hd.location.z = (1.18 if pose == "sit" else 1.55) + .015 * abs(math.sin(t * 6 + ph))

# ---------------- セット（中の場面）を町の外（y=+300）に並べる ----------------
SET_ORG = {}
def wallbox(key, o, w, d, h, wall, floor=FLOORW):
    wm = M(f"wall_{key}", wall, .85)
    cube(f"fl_{key}", (w, d, .12), o + Vector((0, 0, -.06)), floor, 0)
    cube(f"bk_{key}", (w, .12, h), o + Vector((0, -d / 2, h / 2)), wm, 0)                   # 後ろの壁（-Y）
    cube(f"lw_{key}", (.12, d, h), o + Vector((-w / 2, 0, h / 2)), wm, 0)
    cube(f"rw_{key}", (.12, d, h), o + Vector((w / 2, 0, h / 2)), wm, 0)
    cube(f"cl_{key}", (w, d, .1), o + Vector((0, 0, h + .05)), WHITE, 0)
    for j in range(3): cube(f"win_{key}{j}", (.04, 1.2, 1.3), o + Vector((w / 2 - .07, -d / 2 + 1.5 + j * 2.2, 1.7)), GLASS, 0)      # 窓（右の壁）
    for j in range(2):
        ld = bpy.data.lights.new(f"L_{key}{j}", "AREA"); ld.energy = 150; ld.size = 3; ld.color = (1, .97, .92)
        lo = bpy.data.objects.new(f"L_{key}{j}", ld); add(lo); lo.location = o + Vector((0, -d / 4 + j * d / 2, h - .05))
FRONT = {}       # セット → 前の壁の y（カメラはこれより内がわ）
def blackboard(key, o, d, h=3.0):
    """前（+Y）の壁に黒板・教卓。生徒は +Y を向く。カメラは黒板の側から生徒の顔を映す"""
    FRONT[key] = o.y + d / 2
    cube(f"bb_{key}", (3.6, .05, 1.1), o + Vector((0, d / 2 - .09, 1.6)), BOARD, .01)
    cube(f"bbf_{key}", (3.7, .06, .06), o + Vector((0, d / 2 - .1, 1.02)), WOODD, .01)
    for j in range(3): cube(f"ch_{key}{j}", (.5 + .3 * j, .01, .04), o + Vector((-1.2 + j * 1.0, d / 2 - .12, 1.85 - j * .22)), CHALK, 0)
    cube(f"kyo_{key}", (1.1, .5, .9), o + Vector((-1.2, d / 2 - .7, .45)), WOOD, .02)
    cube(f"fw_{key}", (8, .12, h), o + Vector((0, d / 2, h / 2)), M(f"wallf_{key}", "#E8F0EC", .85), 0)
def grid_seats(o, cols, rows, dx=1.15, dy=1.25, y0=1.2):
    """教室の机の並び（教室の向きにそろえる）。前（+Y）から"""
    return [o + Vector(((c - (cols - 1) / 2) * dx, y0 - r * dy, 0)) for r in range(rows) for c in range(cols)]
def fill(set_, seats, who, sc, act, desk=True, th=0.0):
    """選手は前のほうの真ん中寄りの席に・残りの席はモブ"""
    cx = sum(s.x for s in seats) / len(seats); ymax = max(s.y for s in seats)
    order = sorted(range(len(seats)), key=lambda k: abs(seats[k].x - cx) + (ymax - seats[k].y) * .9)
    chosen = order[:len(who)]
    for nm, k in zip(who, sorted(chosen, key=lambda k: seats[k].x)): place_player(nm, seats[k], th, sc, act, desk)
    for k, s in enumerate(seats):
        if k not in chosen: mob(s, th, sc * .95, "sit", desk)
    set_["targets"] = [seats[k] for k in chosen]

def build_sets():
    for k, s in enumerate(SETS):
        o = Vector((k * 60.0, 300.0, 0)); SET_ORG[s["key"]] = o; key = s["key"]; who = s["people"]; sc = s["sc"]
        if key == "newborn":      # 新生児室: ベビーベッドが2列。グレーの赤ちゃん。看護師
            wallbox(key, o, 7, 6, 2.8, s["wall"], TILEF)
            pos = [o + Vector((x, y, 0)) for y in (.8, -.9) for x in (-2.2, -.7, .8, 2.3)]
            for j, p in enumerate(pos):
                # ベビーベッド: 底板＋低いふち（上が開いた箱）。中に毛布。ふちは赤ちゃんの肩より下
                BW = M("bas", "#FFFFFF", .4); cube(f"bas{j}", (.9, .55, .08), p + Vector((0, 0, .6)), BW, .02)
                for sy in (-1, 1): cube(f"basf{j}{sy}", (.9, .04, .18), p + Vector((0, sy * .255, .73)), BW, .015)
                for sx in (-1, 1): cube(f"bass{j}{sx}", (.04, .55, .18), p + Vector((sx * .43, 0, .73)), BW, .015)
                cube(f"basin{j}", (.82, .47, .05), p + Vector((0, 0, .665)), M("blanket" + str(j % 3), ["#FBD3DF", "#CFE7F7", "#FFF0B8"][j % 3], .8), .02)
                for sx in (-1, 1):
                    for sy in (-1, 1): flimb(f"basl{j}{sx}{sy}", (p.x + sx * .4, p.y + sy * .22, 0), (p.x + sx * .4, p.y + sy * .22, .56), .018, METAL)
                if j != 1: fsphere(f"mbaby{j}", .1, p + Vector((-.22, 0, .76)), MOB); fsphere(f"mbabyb{j}", .14, p + Vector((.05, 0, .72)), MOB, (1, .8, .5))
            place_player(who[0], pos[1] + Vector((0, -.12, .52)), 0, sc, "baby", desk=False, chair=False)      # ベッドの中で起きあがって、肩から上がふちの上に出る高さ
            cube("lapbl", (.4, .26, .07), pos[1] + Vector((0, .02, .74)), M("blanket1", "#CFE7F7", .8), .03)      # ひざの毛布
            mob(o + Vector((2.6, -2.2, 0)), math.radians(150), 1.0, "stand")
            s["targets"] = [pos[1] + Vector((0, 0, .52))]
            for j in range(3): fsphere(f"mobile{j}", .07, pos[1] + Vector((-.15 + j * .15, 0, 1.75)), M(f"mobl{j}", ["#FF9DB5", "#9FD8F2", "#FFE07A"][j], .4, .3))
        elif key == "toddler":    # 保育園の部屋: マットの上の低い机で積み木。保育士
            wallbox(key, o, 8, 7, 2.8, s["wall"])
            for j, cc in enumerate(["#FF9DB5", "#9FD8F2", "#FFE07A", "#A8E6A1"]): cube(f"mat{j}", (1.8, 1.8, .03), o + Vector((-2.7 + j * 1.8, 0, .015)), M(f"mt{j}", cc, .8), 0)
            cube("shelf", (3, .4, 1.0), o + Vector((0, -3.2, .5)), WOOD, .02)
            for j in range(10): cube(f"pb{j}", (.22, .3, .34), o + Vector((-1.2 + j * .26, -3.2, 1.17)), M(f"pb{j % 4}", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7"][j % 4], .6), .01)
            fill(s, [o + Vector((x, y, 0)) for y in (.6, -.6) for x in (-1.8, -.6, .6, 1.8)], who, sc, "blocks")
            mob(o + Vector((2.8, -1.5, 0)), math.radians(200), 1.0, "stand")
            for j in range(8): cube(f"floorblk{j}", (.12, .12, .12), o + Vector((-2.5 + j * .7, 1.8 - (j % 2) * .4, .06)), M(f"tk{j % 4}", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7"][j % 4], .5), .01)
        elif key == "kinder":     # 年少〜年長: 低い机でお絵かき・ぬいぐるみ遊び。壁に子どもの絵
            wallbox(key, o, 8, 7, 2.8, s["wall"])
            for j in range(6): cube(f"kd_pic{j}", (.6, .02, .45), o + Vector((-3 + j * 1.2, -3.43, 1.7)), M(f"pic{j % 3}", ["#FFD6A5", "#CAFFBF", "#A0C4FF"][j % 3], .7), 0)
            cube("kd_rug", (5, 3.2, .03), o + Vector((0, .2, .015)), M("kdrug", "#FFD1DC", .8), 0)
            seats = [o + Vector((x, y, 0)) for y in (.7, -.7) for x in (-1.8, -.6, .6, 1.8)]
            acts = ["draw", "plush", "draw", "plush"]
            cx_ = sum(p_.x for p_ in seats) / len(seats); order_ = sorted(range(len(seats)), key=lambda k: abs(seats[k].x - cx_) + (max(p_.y for p_ in seats) - seats[k].y) * .9)
            chosen = order_[:len(who)]
            for j, (nm, k) in enumerate(zip(who, sorted(chosen, key=lambda k: seats[k].x))): place_player(nm, seats[k], 0, sc, acts[j % 4])
            for k, sp in enumerate(seats):
                if k not in chosen: mob(sp, 0, sc * .95, "sit")
            s["targets"] = [seats[k] for k in chosen]
            for j in range(5): fsphere(f"kd_bear{j}", .16, o + Vector((-2.6 + j * 1.3, -2.4, .16)), M(f"bear{j % 3}", ["#C68B59", "#F2C6DE", "#FFFFFF"][j % 3], .9), (1, .9, 1.1))
            mob(o + Vector((2.9, -1.4, 0)), math.radians(200), 1.0, "stand")
        elif s["act"] == "exp":   # 理科室: 黒い天板の実験台（4人ずつ）。ビーカー・フラスコ・人体模型の代わりの骨格標本は無し
            wallbox(key, o, 9, 8.5, 3.0, s["wall"], TILEF); blackboard(key, o, 8.5)
            seats = []
            for gx, gy in ((-2.2, 1.2), (2.2, 1.2), (-2.2, -1.8), (2.2, -1.8)):
                cube(f"lt{gx}{gy}", (2.0, 1.1, .08), o + Vector((gx, gy, TOP - .04)), M("labtop", "#22282B", .4), .01)
                cube(f"ltb{gx}{gy}", (1.8, .9, TOP - .1), o + Vector((gx, gy, (TOP - .1) / 2)), M("labbase", "#D9D2C2", .6), .01)
                flimb(f"tap{gx}{gy}", (o.x + gx, o.y + gy, TOP), (o.x + gx, o.y + gy, TOP + .35), .02, METAL)
                for dx in (-.5, .5): seats += [(o + Vector((gx + dx, gy - .95, 0)), 0.0), (o + Vector((gx + dx, gy + .95, 0)), math.pi)]
            chosen = [0, 2, 4, 6, 8, 10][:len(who)]      # 黒板の反対がわに座る席（顔がカメラ＝黒板の側に向く）
            for nm, k in zip(who, chosen): place_player(nm, seats[k][0], seats[k][1], sc, "exp", desk=False)
            for k, (sp, th) in enumerate(seats):
                if k not in chosen: mob(sp, th, sc * .95, "sit", desk=False)
            s["targets"] = [seats[k][0] for k in chosen]
            cube("shelfj", (2.4, .4, 1.8), o + Vector((-3.0, -3.9, .9)), WOODD, .02)
            for j in range(8): flimb(f"jar{j}", (o.x - 4 + j * .28, o.y - 3.85, 1.0), (o.x - 4 + j * .28, o.y - 3.85, 1.25), .06, GLASS)
        elif key == "e4":         # 校庭のすみの草むら: 虫取りあみをふる。木・花・ちょうちょ
            cube("grass_g", (56, 56, .1), o + Vector((0, 0, -.05)), M("grassg", "#7CC36A", .9), 0)
            for j in range(40):
                p_ = o + Vector((rnd.uniform(-6, 6), rnd.uniform(-5, 5), 0)); fsphere(f"flw{j}", .07, p_ + Vector((0, 0, .25)), M(f"flw{j % 4}", ["#FF7AA2", "#FFE14D", "#FFFFFF", "#B48CFF"][j % 4], .5))
                flimb(f"stm{j}", (p_.x, p_.y, 0), (p_.x, p_.y, .22), .008, M("stem", "#3E8E3E", .7))
            for j in range(6): tree(f"yt{j}", o + Vector((-7 + j * 2.8, -5.5 - (j % 2), 0)), 1.0)
            for j in range(4): fsphere(f"bush{j}", .8, o + Vector((-5 + j * 3.3, 3.8, .4)), M("bush", "#4E9A4A", .8), (1.4, 1, .7))
            spots = [o + Vector((x, y, 0)) for x, y in ((-2.1, .6), (-.6, 1.0), (.9, .5), (2.3, .9))]
            for j, (nm, sp) in enumerate(zip(who, spots)): place_player(nm, sp, math.radians(180 + (-20 + 13 * j)), sc, "net", desk=False, chair=False, stand=True)
            for j in range(6): mob(o + Vector((-4 + j * 1.6, -1.6 - (j % 2) * .9, 0)), math.radians(rnd.uniform(-40, 40)), .72, "stand")
            for j in range(3): fsphere(f"btf{j}", .05, o + Vector((-1.5 + j * 1.7, 0, 1.4 + .2 * j)), M(f"btf{j}", ["#FFD23F", "#FFFFFF", "#FF9F1C"][j], .4, .4), (2.2, .4, 1))
            s["targets"] = spots[:len(who)]
        elif s["act"] == "run":   # 昼休みの校庭: おにごっこ。みんな走る（だ円の道すじ）。うしろに校舎
            cube("field_s", (56, 56, .1), o + Vector((0, 0, -.05)), M("fields", "#CFAE7E", .95), 0)
            building("bgschool", o + Vector((0, 14, 0)), 30, 8, 3, "#FFF7E6", "#C0624A")
            for j in range(3): cube(f"line5{j}", (14, .2, .02), o + Vector((0, -2 + j * 2.5, .02)), M("line5", "#FFFFFF", .6), 0)
            for j, nm in enumerate(who):
                place_player(nm, o, 0, sc, "run", desk=False, chair=False, stand=True, path=run_path(o + Vector((0, .5, 0)), 3.4 - .25 * j, 2.2 - .15 * j, .55 * (1 if j % 2 == 0 else -1), j * 1.25))
            for j in range(8):
                mob(o, 0, .72, "stand", path=run_path(o + Vector((rnd.uniform(-.8, .8), rnd.uniform(-.5, .5), 0)), rnd.uniform(2, 4.2), rnd.uniform(1.2, 2.6), rnd.choice((-1, 1)) * rnd.uniform(.4, .7), rnd.uniform(0, 6.28)))
            s["targets"] = [o + Vector((-2.5, 0, 0)), o + Vector((2.5, 0, 0))]
            s["dyn"] = True
        elif key == "e4_lunch":   # （使わない）給食: 机を4つずつ向かい合わせて班に
            wallbox(key, o, 8, 8.5, 3.0, s["wall"]); blackboard(key, o, 8.5)
            seats = []
            for gx, gy in ((-2.1, 1.2), (2.1, 1.2), (-2.1, -1.9), (2.1, -1.9)):
                for dx in (-.55, .55): seats += [(o + Vector((gx + dx, gy - .62, 0)), 0.0), (o + Vector((gx + dx, gy + .62, 0)), math.pi)]
            chosen = [0, 2, 4, 6][:len(who)]      # 手前（黒板の反対）の席＝カメラ（黒板の側）に顔が向く
            for nm, k in zip(who, chosen): place_player(nm, seats[k][0], seats[k][1], sc, "eat")
            for k, (sp, th) in enumerate(seats):
                if k not in chosen: mob(sp, th, sc * .95, "sit")
            s["targets"] = [seats[k][0] for k in chosen]
            cube("haizen", (1.6, .6, .9), o + Vector((2.6, 3.4, .45)), M("haizen", "#E3E7E9", .5), .02)
        elif key == "j1":         # 休み時間: 座る選手のまわりに、立ってしゃべるモブ
            wallbox(key, o, 8, 8.5, 3.0, s["wall"]); blackboard(key, o, 8.5)
            fill(s, grid_seats(o, 5, 4), who, sc, "talk")
            for j in range(9): mob(o + Vector((rnd.uniform(-3, 3), rnd.uniform(-3, 2.6), 0)), rnd.uniform(0, 6.28), .92, "stand")
        elif key == "j2":         # 図書室: 本棚と大きな机
            wallbox(key, o, 9, 8, 3.0, s["wall"])
            for j in range(4):
                x = -3.4 + j * 2.3; cube(f"bs{j}", (1.9, .4, 2.2), o + Vector((x, -3.7, 1.1)), WOODD, .02)
                for b in range(18): cube(f"bk{j}{b}", (.09, .28, .3), o + Vector((x - .8 + (b % 9) * .2, -3.7, .55 + (b // 9) * .8)), M(f"bk{b % 3}", ["#B23A48", "#2E5E8C", "#3D7A4C"][b % 3], .6), .005)
            fill(s, [o + Vector((x, y, 0)) for y in (1.2, -.6) for x in (-2.4, -1.2, 0, 1.2, 2.4)], who, sc, "read")
        elif key == "u":          # 大講義室: 段になった長い机
            wallbox(key, o, 12, 11, 5.0, s["wall"], TILEF)
            FRONT[key] = o.y + 5.5
            cube("scr", (4.5, .05, 2.2), o + Vector((0, 5.4, 2.6)), M("screen", "#EAF2F8", .4, .6), .01)
            cube(f"fw_{key}", (12, .12, 5), o + Vector((0, 5.5, 2.5)), M(f"wall_{key}f", "#F4EFE6", .85), 0)
            seats = []
            for r in range(5):
                z = r * .38
                if r: cube(f"step{r}", (11, 1.3, z), o + Vector((0, 2.4 - r * 1.3, z / 2)), M("stepc", "#C8B8A0", .7), 0)
                for c in range(8): seats.append(o + Vector(((c - 3.5) * 1.25, 2.4 - r * 1.3, z)))
            fill(s, seats, who, sc, "lecture")
            mob(o + Vector((-2.5, 4.8, 0)), math.radians(180), 1.0, "stand")
        elif key == "g":          # 研究室: ホワイトボード・本棚・パソコン
            wallbox(key, o, 8, 7, 3.0, s["wall"], TILEF)
            FRONT[key] = o.y + 3.5
            cube("wb", (3, .05, 1.2), o + Vector((-.8, 3.4, 1.6)), M("wb", "#FBFBFB", .3), .01); cube(f"fw_{key}", (8, .12, 3), o + Vector((0, 3.5, 1.5)), M("wall_gf", "#E6EEF0", .85), 0)
            for j in range(4): cube(f"eq{j}", (.6 + .25 * j, .01, .04), o + Vector((-1.6 + j * .45, 3.36, 1.9 - j * .2)), M("ink", "#2B4FA8", .5), 0)
            cube("bsg", (1.6, .4, 2.0), o + Vector((2.8, -3.2, 1.0)), WOODD, .02)
            fill(s, [o + Vector((x, y, 0)) for y in (1.0, -.8) for x in (-2.2, -.8, .6, 2.0)], who, sc, "lab")
        else:                     # ふつうの教室: 机は教室の向きにそろえて5列
            wallbox(key, o, 8, 8.5, 3.0, s["wall"]); blackboard(key, o, 8.5)
            fill(s, grid_seats(o, 5, 5), [n for n in who if n not in SECRET], sc, s["act"])
            if key == "h1" and SECRET:      # 転校生は黒板の前に（いすに座って紹介を待つ）
                sp = o + Vector((1.4, 3.1, 0)); place_player(SECRET[0], sp, math.radians(180), sc, "transfer", desk=False)
                s["secret"] = sp; mob(o + Vector((-.6, 3.3, 0)), math.radians(180), 1.0, "stand")
            if key in ("h2", "e2", "e5", "j3"): mob(o + Vector((-1.8, 3.4, 0)), math.radians(180), 1.0, "stand")      # 先生

# ---------------- 町（外観）: 産院・保育園・小中学校・高校・大学 ----------------
TOWN = {}
def building(name, c, w, d, floors, col, roofc="#8A9BA3", fh=3.4, winc="#BFE3F2"):
    """箱の建物と窓の列。c は地面の中心"""
    h = floors * fh; cube(name, (w, d, h), c + Vector((0, 0, h / 2)), M(name + "m", col, .8), .05)
    cube(name + "r", (w + .4, d + .4, .3), c + Vector((0, 0, h + .15)), M(name + "rm", roofc, .7), .03)
    gm = M(name + "w", winc, .15, .35)
    for f in range(floors):
        n = max(2, int(w / 2.2))
        for k in range(n):
            x = -w / 2 + (k + .5) * w / n
            cube(f"{name}w{f}_{k}", (w / n * .55, .06, fh * .45), c + Vector((x, -d / 2 - .03, f * fh + fh * .55)), gm, 0)
    return h
def tree(name, p, s=1.0):
    flimb(name + "t", (p.x, p.y, p.z), (p.x, p.y, p.z + 1.6 * s), .15 * s, M("trunk", "#7A5230", .8))
    fsphere(name + "c", 1.3 * s, Vector((p.x, p.y, p.z + 2.5 * s)), M("leaf", "#4E9A4A", .8), (1, 1, 1.15))
def build_town():
    cube("ground", (700, 700, .1), Vector((0, 0, -.06)), M("ground", "#7DB36A", .9), 0)
    cube("road", (420, 8, .02), Vector((40, -34, .0)), M("road", "#6B7072", .8), 0)
    c = Vector((-95, 0, 0)); TOWN["産院"] = (c, building("clinic", c, 14, 10, 3, "#F6F3EE", "#C9D6DC")); cube("clinic_sign", (5, .3, 1.2), c + Vector((0, -5.3, 8.5)), M("clsign", "#E58FA8", .5, .2), .05)
    c = Vector((-62, 0, 0)); TOWN["保育園"] = (c, building("hoiku", c, 14, 9, 1, "#FFE3A3", "#F08A5D", 3.6))
    cube("hoiku_yard", (14, 10, .04), c + Vector((0, -10, .0)), M("hyard", "#D9C29A", .9), 0)
    for j, x in enumerate((-5, 0, 5)): fsphere(f"hball{j}", .6, c + Vector((x, -10, .6)), M(f"hb{j}", ["#FF6B6B", "#4ECDC4", "#FFD93D"][j], .4))
    c = Vector((0, 0, 0)); TOWN["小学校"] = (c + Vector((-14, 6, 0)), building("elem", c + Vector((-14, 6, 0)), 24, 9, 3, "#FFF7E6", "#C0624A"))
    TOWN["中学校"] = (c + Vector((16, 6, 0)), building("junior", c + Vector((16, 6, 0)), 22, 9, 3, "#E8EEF4", "#56708A"))
    cube("field", (52, 26, .04), c + Vector((1, -14, .0)), M("field", "#CFAE7E", .95), 0)
    for j in range(4): cube(f"track{j}", (40 - j * 6, .25, .02), c + Vector((1, -14 + (j - 1.5) * 4, .03)), M("line", "#FFFFFF", .6), 0)
    for k in range(10): tree(f"et{k}", c + Vector((-26 + k * 5.8, -29, 0)), .9)
    c = Vector((62, 40, 4)); fsphere("hill", 24, Vector((62, 40, -15)), M("hillm", "#86BB70", .9), (1.4, 1.1, .8))
    TOWN["高校"] = (c, building("high", c, 26, 10, 4, "#EDE6F2", "#6E5A8A")); cube("clock", (4, 4, 6), c + Vector((0, 0, 16.6)), M("clockm", "#EDE6F2", .8), .05)
    fsphere("clockface", 1.2, c + Vector((0, -2.05, 18)), M("clockf", "#FFFFFF", .4, .3), (1, .1, 1))
    c = Vector((150, 20, 0)); cube("lawn", (90, 60, .04), c + Vector((0, -10, .0)), M("lawn", "#6FB45E", .9), 0)
    TOWN["大学"] = (c + Vector((-18, 4, 0)), building("hall", c + Vector((-18, 4, 0)), 30, 16, 2, "#E9DCC8", "#8A6A4A", 4.5))
    for k in range(6): flimb(f"col{k}", (c.x - 30 + k * 5, c.y - 4.6, 0), (c.x - 30 + k * 5, c.y - 4.6, 8.5), .45, M("colm", "#F4EEE2", .6))
    TOWN["大学院"] = (c + Vector((22, 10, 0)), building("lab", c + Vector((22, 10, 0)), 18, 12, 5, "#D7E2E6", "#3E5E6A"))
    for k in range(12): tree(f"ut{k}", c + Vector((-38 + k * 7, -24, 0)), 1.2)

# ---------------- 組み立て ----------------
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
w = bpy.data.worlds.new("gw"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = hexc("#BFE3F5"); w.node_tree.nodes["Background"].inputs[1].default_value = .9
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.0; so = bpy.data.objects.new("sun", sun); add(so); so.rotation_euler = (math.radians(50), 0, math.radians(35))
build_town(); build_sets()
print("PEOPLE", len(PEOPLE), "MOBS", len(MOBS), flush=True)

# ---------------- カメラの道すじ ----------------
VOICE = arg("--voice", "")
VL = [sum(d for _, d in L) + .08 * (len(L) - 1) for L in json.load(open(VOICE, encoding="utf-8"))] if VOICE else None
PLAN = [("air", None)]      # 空から → (外観 → 中) を下の年から。外観は場所が変わるときだけ
prev = None
for s in SETS:
    if s["place"] != prev: PLAN.append(("ext", s["place"])); prev = s["place"]
    PLAN.append(("in", s["key"]))
PLAN.append(("outro", None))
LEAD = .3
DUR = [max(2.2 if k == "ext" else 3.4, (VL[i] if VL and i < len(VL) else 3) + LEAD + .55) for i, (k, _) in enumerate(PLAN)]
T0 = [0.0]
for d in DUR: T0.append(T0[-1] + d)
T_END = T0[-1]
SET = {s["key"]: s for s in SETS}
def look_at(loc, tgt): return (tgt - loc).to_track_quat("-Z", "Y").to_euler()
def cam_air(u):
    c = Vector((25, 10, 0)); a = math.radians(-120 + 50 * u); d = 170 - 40 * u
    return c + Vector((math.cos(a) * d, math.sin(a) * d, 80 - 20 * u)), c + Vector((0, 0, 4)), 30
def cam_ext(place, u):
    c, h = TOWN[place]; d = 40 - 14 * u + h * .6
    return c + Vector((-10 + 14 * u, -d, 5 + h * .5 - 2 * u)), c + Vector((0, 0, h * .45)), 30
def cam_in(key, u):
    s = SET[key]; T = sorted(s["targets"], key=lambda v: v.x); sc_ = s["sc"]
    if s.get("secret") is not None and u > .6:      # 転校生: 教室のまん中から前を向いて、黒板の前の転校生を映す
        q = s["secret"]; return q + Vector((.25, -2.3, 1.55)), q + Vector((0, 0, .95)), 34
    if s.get("secret") is not None: u = u / .6
    if len(T) > 1:          # 人から人へ（1人ずつ少し止まる）
        f = u * (len(T) - 1); i = min(int(f), len(T) - 2); k = f - i; k = k * k * (3 - 2 * k)
        p = T[i].lerp(T[i + 1], k)
    else: p = T[0]
    eye = .95 * sc_ + .35
    if s.get("dyn"):         # 走る人のまん中を、少し上から追う
        rs = [PEOPLE[n]["root"].location for n in s["people"]]; m_ = sum(rs, Vector()) / len(rs)
        return m_ + Vector((0, -3.3, 1.6)), m_ + Vector((0, 0, .8)), 30
    if key == "newborn": return p + Vector((.12, 1.05, .85)), p + Vector((0, -.08, .42)), 40      # 少し上から、ふちごしに顔を
    if key == "e4": return p + Vector((.3, -2.2 - 1.0 * sc_, 1.55)), p + Vector((0, 0, 1.15 * sc_)), 34
    dy = min(1.9 + 1.2 * sc_, FRONT.get(key, 1e9) - .35 - p.y)      # 前の壁の内がわ
    return p + Vector((.35, dy, eye + .55 + max(0, 1.9 + 1.2 * sc_ - dy) * .35)), p + Vector((0, 0, eye - .05)), 34 if dy > 1.6 else 28
def cam_at(t):
    i = max(j for j in range(len(PLAN)) if T0[j] <= t) if t < T_END else len(PLAN) - 1
    k, key = PLAN[i]; u = min(1, (t - T0[i]) / DUR[i])
    if k == "air": return cam_air(u)
    if k == "ext": return cam_ext(key, u)
    if k == "in": return cam_in(key, u)
    loc, tg, l = cam_air(1 - u * .6); return loc + Vector((0, 0, 20 * u)), tg, l
cam_data = bpy.data.cameras.new("gcam"); cam_data.sensor_fit = "HORIZONTAL"; cam_data.sensor_width = 36; cam_data.clip_end = 1500; cam_data.clip_start = .05
cam = bpy.data.objects.new("gcam", cam_data); add(cam); sc.camera = cam
def pose(t):
    for nm in PEOPLE: pose_person(nm, t)
    pose_mobs(t)
    loc, tgt, lens = cam_at(t); cam.location = loc; cam.rotation_euler = look_at(loc, tgt); cam_data.lens = lens

def _plan_info(k, key):
    if k == "in": return {"place": SET[key]["place"], "room": SET[key]["room"], "label": SET[key]["label"]}
    if k == "ext": return {"place": key}
    return {}
tl = dict(fps=FPS, end=T_END, lead=LEAD, plan=[dict(kind=k, key=key, t=[T0[i], T0[i + 1]], **_plan_info(k, key)) for i, (k, key) in enumerate(PLAN)], young=YOUNG, day=str(DAY))
json.dump(tl, open(os.path.join(OUT, "gk_timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
NF = int(math.ceil(T_END * FPS))
r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
r_.resolution_x, r_.resolution_y = SIZE; r_.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
if "--norender" in sys.argv: print("NF", NF, "END", T_END); sys.exit(0)
only = arg("--frames", "")
todo = range(NF)
if only:
    if "-" in only: a_, b_ = only.split("-"); todo = range(int(a_), min(NF, int(b_) + 1))
    else: todo = [int(v) for v in only.split(",")]
TAGF = os.path.join(OUT, "gk_tags.json")
TAGS = json.load(open(TAGF, encoding="utf-8")) if os.path.exists(TAGF) else {}
def tags_now():
    """選手の頭の上の画面の位置（0〜1・上が0）。カメラの前で、画面の中にいる人だけ"""
    out = []
    for nm, p in PEOPLE.items():
        hw = p["body"]["head"].matrix_world.translation + Vector((0, 0, .3 * p["sc"]))
        v = world_to_camera_view(sc, cam, hw)
        if 0 < v.z < 9 and -.05 < v.x < 1.05 and -.05 < v.y < 1.1:
            out.append([nm, GLABEL.get(nm, ""), round(v.x, 4), round(1 - v.y, 4), round(v.z, 2)])
    return out
for f in todo:
    fp = os.path.join(OUT, f"f{f:04d}.png")
    pose(f / FPS); bpy.context.view_layer.update(); TAGS[str(f)] = tags_now()
    if not os.path.exists(fp): r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
    json.dump(TAGS, open(TAGF, "w", encoding="utf-8"), ensure_ascii=False)
print("DONE", NF, flush=True)

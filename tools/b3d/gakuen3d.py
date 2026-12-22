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
_BASE = {}
def _mesh(kind, m):
    """形と色ごとのメッシュ。2回目からは最初のメッシュを copy して色だけかえる（bpy.ops は物が多いほど遅い。町を密にしたら組み立てが50分をこえた）"""
    k = (kind, m.name)
    if k not in _MESH and kind in _BASE:
        me = _BASE[kind].copy(); me.materials.clear(); me.materials.append(m); _MESH[k] = me
    if k not in _MESH:
        if kind == "cube": bpy.ops.mesh.primitive_cube_add(size=1)
        elif kind == "cyl": bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1, vertices=16)
        elif kind == "plane": bpy.ops.mesh.primitive_plane_add(size=1)
        elif kind == "prism":      # 切妻の屋根（三角の柱。底 -.5〜.5・高さ 1）
            me = bpy.data.meshes.new("prism_" + m.name)
            me.from_pydata([(-.5, -.5, 0), (.5, -.5, 0), (0, -.5, 1), (-.5, .5, 0), (.5, .5, 0), (0, .5, 1)], [], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)])
            me.update(); me.materials.append(m); _MESH[k] = me; _BASE[kind] = me; return me
        else: bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8)
        o = bpy.context.object; me = o.data; me.materials.append(m)
        for poly in me.polygons: poly.use_smooth = kind != "cube"
        bpy.data.objects.remove(o, do_unlink=True); _MESH[k] = me; _BASE[kind] = me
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
# 絵（テクスチャ）: tools/b3d/gakuen_tex.py が作る PNG（--gktex のフォルダ。なければ出力フォルダのとなりの gktex）。板（plane）に貼る
TEXD = arg("--gktex", os.path.join(os.path.dirname(os.path.abspath(OUT)), "gktex"))
ONLY_SETS = set(filter(None, arg("--sets", "").split(",")))      # ためしに一部の場面だけ組む（例: --sets e2,e3）
_IMAT = {}
def imat(name, rep=(1, 1), rough=.75, emit=0.0):
    k = (name, round(rep[0], 2), round(rep[1], 2), emit)
    if k in _IMAT: return _IMAT[k]
    m = bpy.data.materials.new(f"tx_{name}_{len(_IMAT)}"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(TEXD, name + ".png"), check_existing=True)
    if tuple(rep) != (1, 1):
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (rep[0], rep[1], 1)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough
    if emit: nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emit
    _IMAT[k] = m; return m
# 板の向き。名前を FACE にすると scene.py の FACE（目・鼻・口）を上書きして、鼻と口が消える
PLANE_DIR = {"-y": (math.pi / 2, 0, 0), "+y": (math.pi / 2, 0, math.pi), "+x": (math.pi / 2, 0, math.pi / 2), "-x": (math.pi / 2, 0, -math.pi / 2), "up": (0, 0, 0)}
def panel(name, w, h, loc, face, m, parent=None):
    """絵を貼る板。face＝おもての向き（-y・+y・+x・-x・up）"""
    o = _obj(name, _mesh("plane", m), parent); o.location = Vector(loc); o.scale = (w, h, 1); o.rotation_euler = PLANE_DIR[face]; return o

# ---------------- 場面（セット） ----------------
SETS = [
    dict(key="newborn", place="産院", room="新生児室", label="生まれたその日・0歳", people=ppl(-6), act="baby", sc=.40, wall="#FCE8EE"),
    dict(key="toddler", place="保育園", room="ひよこ組", label="1歳・2歳", people=ppl(-4, -3), act="fblocks", sc=.48, wall="#FFF1C7"),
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
    dict(key="h2", place="高校", room="2年1組 昼休み", label="高校2年生・16歳", people=ppl(11), act="eat", sc=.97, wall="#F1E9F8"),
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
PRE = {}
def prebuild():
    """選手の体（scene.py の build_player は bpy.ops で作るので、物が多いと遅い）を、部屋を作る前にまとめて作っておく"""
    for s_ in SETS:
        if ONLY_SETS and s_["key"] not in ONLY_SETS: continue
        for nm in s_["people"]:
            if nm in PRE: continue
            idx = 100 + len(PRE); PRE[nm] = (idx, build_player(idx, person(_R, NAME2PID.get(nm))))
def hachimaki(nm, m, z0=.052, w=.040, out=.034):
    """チームの色のハチマキ（2026-12-22 ユーザーの案）。髪の外側をまわる帯＋うしろの結び目と、たれた2本。頭の子にするので、うなずいても付いてくる。返り値＝部品（見せる・隠すに使う）"""
    idx = PRE[nm][0]; hd = bpy.data.objects[f"headroot{idx}"]; N = 64; V, F = [], []
    for j, (dz, dr) in enumerate(((-w / 2, 0), (-w * .3, .005), (w * .3, .005), (w / 2, 0), (w / 2, -.008), (-w / 2, -.008))):
        for a in range(N): t = math.tau * a / N; c, s = math.cos(t), math.sin(t); z = z0 + dz + .012 * s; r = math.sqrt(max(1e-6, .115 ** 2 - (z / 1.08) ** 2)) + out + dr; V.append((r * c, r * s, z))      # 前（+y）を少し高く
    for j in range(6):
        for a in range(N): b = (a + 1) % N; F.append((j * N + a, j * N + b, (j + 1) % 6 * N + b, (j + 1) % 6 * N + a))
    me = bpy.data.meshes.new(f"hachi{idx}"); me.from_pydata(V, [], F); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(f"hachi{idx}", me); add(o); o.parent = hd; L = [o]; yb = -(math.sqrt(.115 ** 2 - (z0 / 1.08) ** 2) + out + .004)
    L.append(fsphere(f"hachik{idx}", .017, (0, yb, z0 - .012), m, (1.2, .8, 1), hd))      # bpy.ops を使う sphere・box は、物が多い場面だと1つに何秒もかかる
    for sx in (-1, 1):      # たれた2本（少し外へ開いた薄い板）
        x0, x1, zt, zb = sx * .010, sx * .036, z0 - .014, z0 - .095; P = [(x0 - .012, yb, zt), (x0 + .012, yb, zt), (x1 + .014, yb - .022, zb), (x1 - .014, yb - .022, zb)]; P += [(x, y - .006, z) for x, y, z in P]
        me = bpy.data.meshes.new(f"hachit{idx}{sx}"); me.from_pydata(P, [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); me.materials.append(m); q = bpy.data.objects.new(f"hachit{idx}{sx}", me); add(q); q.parent = hd; L.append(q)
    return L
def place_player(nm, loc, th, sc, act, desk=True, chair=True, stand=False, path=None, floor=False):
    idx, body = PRE[nm]
    root = bpy.data.objects[f"player{idx}"]
    for x in ("side", "spole", "seat", "back", "cpole", "cfoot"):      # 卓の椅子・サイドテーブルはしまう（学校のいすを置く）
        if f"{x}{idx}" in bpy.data.objects: hide_tree(bpy.data.objects[f"{x}{idx}"])
    for ob in bpy.data.objects:
        if ob.name.startswith(f"btl{idx}"): ob.hide_render = True
    if chair: school_chair(f"sch{idx}", root, Vector((0, -.83, 0)))
    if desk: school_desk(f"desk{idx}", root, Vector((0, -.43, 0)))
    root.rotation_euler = (0, 0, th); root.scale = (sc, sc, sc)
    zoff = 0.0
    if SHORT and stand:      # 脚が短い分だけ下げて、足を床につける。全体の背がひくくなりすぎないよう、少しだけ大きくする
        sc *= 1.40; body["torso_rx"] = math.radians(-1.5); zoff = -LEG_DROP * sc; root.scale = (sc, sc, sc); body["R"]["rest"] = Vector((.178, -.772, .908)); body["L"]["rest"] = Vector((-.178, -.772, .908))
    elif SHORT and not floor and act != "baby": zoff = -globals().get("SIT_DROP", .25) * sc      # いすの高さに腰を合わせる
    root.location = Vector(loc) + Vector((0, 0, zoff)) - Vector((.8 * sc * math.sin(th), -.8 * sc * math.cos(th), 0))      # 体（体の中の y=-.8）が loc に来るように
    # 下半身（2026-12-16 ユーザーの指摘で作り直し）: 腰・もも・すね・靴。大きな頭の体に合わせて、脚は胴とほぼ同じ長さ（もも .31・すね .29）
    # 座る: ももは座面にそって前へ、すねは下へ。立つ: 体の高さはそのまま、脚をまっすぐ下へ。走る: move_runners が毎コマ動かす
    # 脚は scene.py の limb（半径 r・長さ1の円柱）で作る（set_limb で長さだけ変えて動かすため。速い flimb は形が違う）
    legs = []
    if act != "baby":
        y0 = -.80; HIP = HIP_Z; b_ = max(.9, min(1.1, body.get('build', 1.0)))
        if not SHORT: cube(f"hip{idx}", (.36, .24, .14), Vector((0, y0, HIP + .02)), PANTS, parent=root)
        # SHORT は腰の部品を作らない（2026-12-22 ユーザーの指定「腰は見えないように。上半身から細い足が生えている形に統一」）。足の付け根を服の中まで伸ばして、すき間を見せない
        for sx in (-1, 1):
            hp = Vector((sx * (.050 * b_ if SHORT else .095), y0, HIP))
            if stand: kn = hp + Vector((0, 0, -TH_LEN)); an = kn + Vector((0, 0, -SN_LEN))
            elif floor: kn = hp + Vector((sx * .05, TH_LEN, -.04)); an = kn + Vector((sx * .03, SN_LEN, -.02))      # 床にすわって足を前へ（長座）
            elif SHORT: kn = hp + Vector((0, .20, -.03)); an = kn + Vector((0, .05, -.15))      # 床に届かず、足がぶらぶらする
            else: kn = hp + Vector((0, .34, -.08)); an = kn + Vector((0, .03, -.44))
            th_ = limb(f"thigh{idx}{sx}", hp, kn, .040 if SHORT else .072, PANTS, root); sh_ = limb(f"shin{idx}{sx}", kn, an, .040 if SHORT else .06, PANTS, root)
            so_ = box(f"shoe{idx}{sx}", (.088, .150, .064), an + Vector((0, .028, .004)), SHOE, bevel=.030, parent=root) if SHORT else cube(f"shoe{idx}{sx}", (.11, .2, .07), an + Vector((0, .04, 0)), SHOE, parent=root)
            if SHORT: sphere(f"knee{idx}{sx}", .0395, Vector((0, 0, -.5)), PANTS, parent=th_)      # ひざのつなぎ目を丸く
            if SHORT: limb(f"legtop{idx}{sx}", hp, hp + Vector((0, 0, .085)), .040, PANTS, root); sphere(f"legjoint{idx}{sx}", .0398, hp, PANTS, parent=root)
            legs.append((th_, sh_, so_, sx, hp))
    # 名札の位置（体の中の座標）: 座る人は前の机のふち・立つ人は腰の前。gakuen_clip.py はここに札の上の辺を合わせる（人から動かない）
    anc = Vector((0, -.62, .78)) if stand else Vector((0, -.12, .66)) if floor else Vector((0, -.2, TOP - .02))
    if floor: root.location.z -= (HIP_Z - .08) * sc      # 腰が床に来るまで下げる
    PEOPLE[nm] = dict(root=root, body=body, act=SPECIAL.get(nm, act), idx=idx, sc=sc, base=root.location.copy(), th=th, path=path, stand=stand, legs=legs, anc=anc, zoff=zoff)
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
        if desk: school_desk(f"md{i}", r, Vector((0, .40, 0)), items=rnd.choice((1, 2, 2)))
        elif key_ in ("u", "g", "j2") and rnd.random() < .75:      # 長い机の上の物（ノート・ノートパソコン・スマホ・ペットボトル）
            q = rnd.random()
            if q < .35: cube(f"mlap{i}", (.32, .22, .015), Vector((0, .42, TOP + .008)), METAL, 0, parent=r); cube(f"mlaps{i}", (.32, .015, .2), Vector((0, .53, TOP + .1)), M("lapsc", "#2E3A48", .3, .3), 0, (math.radians(-15), 0, 0), r)
            elif q < .7: cube(f"mnote{i}", (.22, .3, .01), Vector((0, .38, TOP + .005)), PAPER, 0, parent=r)
            else: cube(f"mph{i}", (.07, .14, .01), Vector((.12, .36, TOP + .005)), M("phone", "#1C1F22", .25), 0, parent=r)
            if rnd.random() < .3: flimb(f"mbtl{i}", (-.2, .5, TOP), (-.2, .5, TOP + .2), .03, M("petb", "#CFEAF5", .1, .2), r)
        for sx in (-1, 1): flimb(f"ma{i}{sx}", (sx * .2, 0, .92), (sx * .16, .32, TOP + .03), .045, m, r)
    elif pose == "floor":     # 床にすわる（保育園）
        cube(f"mt{i}", (.36, .22, .46), Vector((0, 0, .36)), m, .08, parent=r)
        for sx in (-1, 1): flimb(f"ml{i}{sx}", (sx * .09, .05, .07), (sx * .1, .62, .06), .06, m, r)
        for sx in (-1, 1): flimb(f"ma{i}{sx}", (sx * .2, 0, .52), (sx * .14, .34, .2), .045, m, r)
        hz = .8
    else:
        for sx in (-1, 1): flimb(f"ml{i}{sx}", (sx * .09, 0, 0), (sx * .09, 0, .82), .06, m, r)
        cube(f"mt{i}", (.38, .22, .56), Vector((0, 0, 1.1)), m, .08, parent=r)
        q = rnd.random(); big = sc >= .85
        if big and q < .3:      # スマホを見る（右手を胸の前へ）
            flimb(f"ma{i}1", (.22, 0, 1.34), (.12, .25, 1.12), .045, m, r); flimb(f"ma{i}-1", (-.22, 0, 1.34), (-.26, .06, .86), .045, m, r)
            cube(f"mph{i}", (.08, .02, .15), Vector((.1, .3, 1.2)), M("phone", "#1C1F22", .25), 0, (math.radians(-30), 0, 0), r)
        else:
            for sx in (-1, 1): flimb(f"ma{i}{sx}", (sx * .22, 0, 1.34), (sx * .26, .06, .86), .045, m, r)
        if q > .65: cube(f"mbag{i}", (.12, .32, .3), Vector((.27, 0, .95)), M(f"mbagc{i % 4}", ["#1F2A36", "#3B4E7A", "#8E2B3D", "#6B4A2E"][i % 4], .6), 0, parent=r); flimb(f"mbst{i}", (.25, 0, 1.1), (-.12, 0, 1.38), .015, M("strap", "#1F2A36", .6), r)
        hz = 1.55
    hd = bpy.data.objects.new(f"mh{i}", None); add(hd); hd.parent = r; hd.location = (0, 0, hz)
    fsphere(f"mhs{i}", .14, Vector((0, 0, 0)), m, (1, 1, 1.1), hd)
    MOBS.append((r, hd, pose, rnd.random() * 6.28))
    if path: MOBRUN.append((r, path, sc))
    return r

def add_props(nm, root, idx):
    a = PEOPLE[nm]["act"]
    def on(name, size, loc, m, rot=(0, 0, 0)): return cube(f"{name}{idx}", size, Vector(loc), m, .005, rot=rot, parent=root)
    if key_ in ("e2", "j3", "h1", "j1", "h2") and a not in ("transfer",):       # 筆箱・横にかけたかばん（ランドセル／スクールバッグ）
        on("pcs", (.2, .06, .035), (.22, -.3, TOP + .018), M(f"pcase{idx % 4}", ["#3B6FB6", "#E46A8E", "#2E2E2E", "#6BB26B"][idx % 4], .5))
        if key_ == "e2": on("rand", (.24, .3, .32), (.4, -.75, .3), M(f"bag{idx % 7}", BAGC[idx % 7], .45))
        else: on("sbag", (.1, .42, .3), (.36, -.55, .28), M(f"sbag{idx % 3}", ["#1F2A36", "#3B4E7A", "#2B2F3A"][idx % 3], .6)); on("kh", (.04, .04, .06), (.36, -.4, .46), M(f"kh{idx % 3}", ["#FF8FA3", "#FFD166", "#7FC8F8"][idx % 3], .6))
    if key_ in ("j1", "h1", "u", "g") and a not in ("transfer", "pc"): on("sph", (.07, .14, .01), (-.24, -.36, TOP + .005), M("phone", "#1C1F22", .25), (0, 0, .4))
    if key_ in ("u", "g"): flimb(f"pbtl{idx}", (.27, -.3, TOP), (.27, -.3, TOP + .2), .03, M("petb", "#CFEAF5", .1, .2), root); on("pmug", (.07, .07, .09), (-.3, -.25, TOP + .045), M("mug", "#F2EBDD", .5))
    if a in ("read", "study", "script"): on("book", (.34, .24, .02), (0, -.42, TOP + .05), M("bookc" + a, {"read": "#2E5E8C", "study": "#B23A48", "script": "#F2F2EE"}[a], .6), (math.radians(28), 0, 0))
    if a == "study":
        for j in range(3): on(f"stk{j}", (.26, .2, .05), (.22, -.36, TOP + .025 + j * .05), M(f"stk{j}", ["#3D7A4C", "#E0A82E", "#2E5E8C"][j], .6))
    if a in ("write", "lecture", "hand"): on("note", (.3, .22, .01), (0, -.42, TOP + .005), PAPER)
    if a == "draw":
        on("paper", (.42, .3, .005), (0, -.42, TOP + .003), PAPER)
        for j in range(4): on(f"cray{j}", (.08, .012, .012), (.18, -.5 + j * .03, TOP + .01), M(f"cr{j}", ["#E63946", "#2A9D8F", "#F4A261", "#457B9D"][j], .5))
    if a == "eat":
        on("tray", (.30, .22, .05), (0, -.42, TOP + .025), M("bento", "#2B2B2B", .4)); on("trayin", (.27, .19, .01), (0, -.42, TOP + .05), M("bentoin", "#B23A2E", .5))
        on("cloth", (.5, .4, .005), (0, -.42, TOP + .003), M("furoshiki", "#3D6FB5", .8))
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
    if a == "fblocks":       # 床の積み木の塔とちらばった積み木
        for j in range(5): on(f"ftk{j}", (.09, .09, .09), (.02 * (j % 2), -.34, .125 + j * .09), M(f"tk{j % 4}", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7"][j % 4], .5), (0, 0, j * .3))
        for j in range(4): on(f"ftl{j}", (.09, .09, .09), (-.25 + j * .17, -.12 + (j % 2) * .1, .125), M(f"tk{(j + 1) % 4}", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7"][(j + 1) % 4], .5), (0, 0, j * .7))
    if a == "blocks":
        for j in range(6): on(f"tsumiki{j}", (.08, .08, .08), (-.15 + (j % 3) * .1, -.45, TOP + .04 + (j // 3) * .08), M(f"tk{j % 4}", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7"][j % 4], .5))

# ---------------- 動き（t 秒）----------------
def pose_person(nm, t):
    p = PEOPLE[nm]; B = p["body"]; a = p["act"]; R = Vector(B["R"]["rest"]); ph = (p["idx"] * .7) % 6.28
    head = B["head"]; head.rotation_euler = (math.radians(8), 0, 0)
    if a in ("read", "study", "script"):
        pose_body(B, Vector((.14, -.46, TOP + .07)), Vector((-.14, -.46, TOP + .07))); head.rotation_euler = (math.radians(5 + 3 * math.sin(t * 1.3 + ph)), 0, 0)
    elif a in ("write", "draw", "lecture"):
        pose_body(B, Vector((.05 + .04 * math.sin(t * 6 + ph), -.42 + .02 * math.sin(t * 9 + ph), TOP + .04)), None); head.rotation_euler = (math.radians(7), 0, 0)
    elif a == "hand":
        up = math.sin(t * 1.6 + ph) > -.3
        pose_body(B, Vector((.22, -.66, 1.6)) if up else R, None); head.rotation_euler = (math.radians(-4), 0, 0)
    elif a == "eat":
        k = .55 * (math.sin(t * 3 + ph) + 1) / 2; pose_body(B, R.lerp(Vector((.12, -.6, 1.02)), k), Vector((-.1, -.46, TOP + .05))); head.rotation_euler = (math.radians(3), 0, math.radians(6 * math.sin(t * .8 + ph)))
    elif a == "talk":
        sgn = 1 if p["idx"] % 2 == 0 else -1
        head.rotation_euler = (math.radians(2), 0, math.radians(14 * sgn + 6 * math.sin(t * 4 + ph)))
        pose_body(B, R + Vector((0, 0, .08 * max(0, math.sin(t * 5 + ph)))), None)
    elif a == "sleep":
        pose_body(B, Vector((.1, -.48, TOP + .05)), Vector((-.1, -.48, TOP + .05)))
        B["torso"].rotation_euler = (B["torso_rx"] - .45, 0, 0); B["torso"].location = B["torso_loc"] + Vector((0, .1, -.1))
        B["collar"].location = B["collar_loc"] + Vector((0, .2, -.2))
        head.location = B["head_loc"] + Vector((0, .3, -.32 - .01 * math.sin(t * 2))); head.rotation_euler = (math.radians(55), 0, 0)
    elif a == "shogi":
        k = (math.sin(t * 2 + ph) + 1) / 2; pose_body(B, R.lerp(Vector((.02, -.45, TOP + .1)), k), None); head.rotation_euler = (math.radians(8), 0, 0)
    elif a == "mahjong":
        pose_body(B, Vector((.04 * math.sin(t * 4), -.5, TOP + .06)), Vector((-.08, -.5, TOP + .06))); head.rotation_euler = (math.radians(8), 0, 0)
    elif a == "pc":
        pose_body(B, Vector((.08, -.46, TOP + .04 + .01 * abs(math.sin(t * 12 + ph)))), Vector((-.08, -.46, TOP + .04 + .01 * abs(math.sin(t * 11))))); head.rotation_euler = (math.radians(10), 0, 0)
    elif a == "plush":       # ぬいぐるみをなでる
        k = (math.sin(t * 2.5 + ph) + 1) / 2; pose_body(B, Vector((.06, -.47, TOP + .2 + .06 * k)), Vector((-.06, -.47, TOP + .14))); head.rotation_euler = (math.radians(5), 0, math.radians(8 * math.sin(t + ph)))
    elif a == "fblocks":     # 床で積み木（足のあいだの塔に手をのばす）
        k = (math.sin(t * 2.2 + ph) + 1) / 2; pose_body(B, Vector((.08, -.4, .3 + .14 * k)), Vector((-.1, -.42, .28))); head.rotation_euler = (math.radians(4), 0, math.radians(6 * math.sin(t + ph)))
    elif a in ("blocks", "sand"):
        k = (math.sin(t * 2.2 + ph) + 1) / 2; pose_body(B, R.lerp(Vector((.0, -.45, TOP + .18)), k), None)
    elif a == "exp":
        k = (math.sin(t * 1.8 + ph) + 1) / 2; pose_body(B, R.lerp(Vector((.1, -.5, TOP + .12)), k), None); head.rotation_euler = (math.radians(8), 0, 0)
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
            r.rotation_euler = (0, 0, th); r.location = q - Vector((.8 * sc_ * math.sin(th), -.8 * sc_ * math.cos(th), 0)) + Vector((0, 0, p["zoff"] + .03 * sc_ * abs(math.sin(t * 9))))
            for thg, shn, sho, sx, hp in p["legs"]:      # ももを前後にふって、ひざを曲げる
                ph_ = t * 9 + (0 if sx > 0 else math.pi); a = .6 * math.sin(ph_); kn = hp + Vector((0, TH_LEN * math.sin(a), -TH_LEN * math.cos(a)))
                bend = .9 * (.5 + .5 * math.sin(ph_ - 1.2)); an = kn + Vector((0, SN_LEN * math.sin(a - bend), -SN_LEN * math.cos(a - bend)))
                set_limb(thg, hp, kn); set_limb(shn, kn, an); sho.location = an + Vector((0, .04, 0))
    for r, path, sc_ in MOBRUN:
        q, th = path(t); r.location = q + Vector((0, 0, .03 * abs(math.sin(t * 9 + q.x)))); r.rotation_euler = (0, 0, th)
def pose_mobs(t):
    move_runners(t); fly_birds(t)
    for r, hd, pose, ph in MOBS:
        hd.rotation_euler = (math.radians(6 * math.sin(t * 2 + ph)), 0, math.radians(35 * math.sin(t * .9 + ph)))      # 横を向いておしゃべり
        hd.location.z = {"sit": 1.18, "floor": .8}.get(pose, 1.55) + .015 * abs(math.sin(t * 6 + ph))

# ---------------- 部屋の作り（2026-12-16 ユーザーの指摘: 絵があっさりしすぎ。本物の学校・保育園・病院の細かさで） ----------------
# 日本の教室の作り: 前に黒板・教卓・時計・スピーカー・テレビ・学級目標・時間割。左（生徒から見て）に窓とカーテン。右に廊下の戸・上の小窓・掲示板。
# 後ろにロッカー（ランドセル・かばん）・後ろの黒板や習字・掃除用具入れ。天井に蛍光灯。床は板。カメラは前から後ろを向くので、後ろの壁をいちばん細かく
SET_ORG = {}
FRONT = {}       # セット → 前の壁の y（カメラはこれより内がわ）
V = Vector
def lamp(key, p, e=120, size=2.5):
    ld = bpy.data.lights.new(f"L_{key}{len(bpy.data.lights)}", "AREA"); ld.energy = e; ld.size = size; ld.color = (1, .97, .92)
    lo = bpy.data.objects.new(ld.name, ld); add(lo); lo.location = p
def room(key, o, w, d, h, wall, floor="floor_wood", frep=2.4, view="view_town", cur="#E8DCBE", wains="#C9A97E", nwin=3, lights=True):
    """床・4つの壁・天井。左（-X）の壁に窓（外の景色・サッシ・カーテン・窓台）。下に腰壁。天井に蛍光灯"""
    wm = M(f"wall_{key}", wall, .85); FRONT[key] = o.y + d / 2
    panel(f"fl_{key}", w, d, o + V((0, 0, .002)), "up", imat(floor, (w / frep, d / frep), .55))
    cube(f"flb_{key}", (w, d, .1), o + V((0, 0, -.05)), WOODD, 0)
    cube(f"bk_{key}", (w, .12, h), o + V((0, -d / 2, h / 2)), wm, 0)
    cube(f"fw_{key}", (w, .12, h), o + V((0, d / 2, h / 2)), wm, 0)
    cube(f"rw_{key}", (.12, d, h), o + V((w / 2, 0, h / 2)), wm, 0)
    cube(f"cl_{key}", (w, d, .1), o + V((0, 0, h + .05)), WHITE, 0)
    wn = M(f"wains_{key}", wains, .6)
    for nm_, sz, lc in ((f"wb_{key}", (w, .03, .9), V((0, -d / 2 + .07, .45))), (f"wr_{key}", (.03, d, .9), V((w / 2 - .07, 0, .45)))): cube(nm_, sz, o + lc, wn, 0)
    for nm_, sz, lc in ((f"bb1_{key}", (w, .05, .1), V((0, -d / 2 + .08, .05))), (f"bb2_{key}", (.05, d, .1), V((w / 2 - .08, 0, .05)))): cube(nm_, sz, o + lc, WOODD, 0)      # 幅木
    # 窓の壁: 下（腰）・上・窓のあいだの柱。外は明るい景色の板
    x = o.x - w / 2; ww = min(1.9, (d - .8) / nwin - .35); ys = [o.y - d / 2 + (k + .5) * d / nwin for k in range(nwin)]
    cube(f"lwl_{key}", (.12, d, .9), V((x, o.y, .45)), wm, 0); cube(f"lwt_{key}", (.12, d, h - 2.35), V((x, o.y, (h + 2.35) / 2)), wm, 0)
    edges = [o.y - d / 2] + [v for y in ys for v in (y - ww / 2, y + ww / 2)] + [o.y + d / 2]
    for k in range(0, len(edges), 2): cube(f"lwp_{key}{k}", (.12, edges[k + 1] - edges[k], 1.45), V((x, (edges[k] + edges[k + 1]) / 2, 1.625)), wm, 0)
    panel(f"view_{key}", d + 6, 4.2, V((x - 2.5, o.y, 1.7)), "+x", imat(view, (1, 1), .9, 1.6))
    sash = M("sash", "#C9CED2", .35); curm = M(f"cur_{key}", cur, .9); sill = M("sill", "#E9E2D2", .6)
    cube(f"sill_{key}", (.32, d - .2, .05), V((x + .16, o.y, .92)), sill, 0)
    for k, y in enumerate(ys):
        for zz in (.95, 2.33): cube(f"sh_{key}{k}{zz}", (.06, ww, .05), V((x + .04, y, zz)), sash, 0)
        for yy in (y - ww / 2, y, y + ww / 2): cube(f"sv_{key}{k}{yy:.2f}", (.06, .05, 1.4), V((x + .04, yy, 1.64)), sash, 0)
        cube(f"sm_{key}{k}", (.05, ww, .03), V((x + .05, y, 1.75)), sash, 0)
        for s_ in (-1, 1):      # まとめたカーテン（太い円柱を3本）
            for j in range(3): flimb(f"cu_{key}{k}{s_}{j}", (x + .14 + j * .05, y + s_ * (ww / 2 - .06 - j * .07), .98), (x + .14 + j * .05, y + s_ * (ww / 2 - .06 - j * .07), 2.38), .07, curm)
        if k % 2 == 0:       # 窓台の植木
            flimb(f"pot_{key}{k}", (x + .18, y + .5, .95), (x + .18, y + .5, 1.1), .08, M("pot", "#B5653A", .7))
            fsphere(f"plt_{key}{k}", .16, V((x + .18, y + .5, 1.25)), M("leafs", "#4E8F45", .8), (1, 1, 1.2))
    flimb(f"rod_{key}", (x + .14, o.y - d / 2, 2.42), (x + .14, o.y + d / 2, 2.42), .012, sash)
    if lights:
        LM = M("fluor", "#FFFFFF", .3, 5.0)
        for i in (-1, 1):
            for j in range(3):
                p = o + V((i * w / 4, (j - 1) * d / 3, h - .04)); cube(f"fx_{key}{i}{j}", (.22, 1.3, .05), p, WHITE, 0); cube(f"fxl_{key}{i}{j}", (.1, 1.22, .02), p + V((0, 0, -.035)), LM, 0)
        for j in range(2): lamp(key, o + V((0, -d / 4 + j * d / 2, h - .15)), 110, 3)
def plate(key, x, y, z, k, face="+x"):
    panel(f"pl_{key}", .62, .18, V((x, y, z)), face, imat(f"plate{k}", (1, 1), .6))
def poster(name, tex, w, h, loc, face, frame=False):
    panel(name, w, h, loc, face, imat(tex, (1, 1), .8))
def front_wall(key, o, w, d, bb, goal, kids=True):
    """前の壁: 黒板（絵）・チョーク受け・教卓・時計・スピーカー・テレビ・学級目標・時間割"""
    y = o.y + d / 2 - .065
    cube(f"bbfr_{key}", (4.35, .03, 1.32), V((o.x, y, 1.58)), M("bbframe", "#7A5A3A", .6), 0)
    panel(f"bbp_{key}", 4.2, 1.2, V((o.x, y - .02, 1.58)), "-y", imat(bb, (1, 1), .85))
    cube(f"tray_{key}", (4.3, .1, .04), V((o.x, y - .06, .96)), M("tray_al", "#B8BDC0", .4), 0)
    for j in range(4): cube(f"chk_{key}{j}", (.07, .015, .015), V((o.x - 1.5 + j * .12, y - .07, .985)), M(f"chalk{j}", ["#FFFFFF", "#FFD84A", "#FF8FA8", "#7FC6FF"][j], .8), 0)
    cube(f"eraser_{key}", (.14, .05, .04), V((o.x + 1.2, y - .07, 1.0)), M("eraser", "#2D3A6E", .8), 0)
    k_ = V((o.x - 2.4, y - .7, 0)); cube(f"kyo_{key}", (1.0, .5, .82), k_ + V((0, 0, .41)), WOOD, 0); cube(f"kyot_{key}", (1.08, .56, .04), k_ + V((0, 0, .84)), WOODD, 0)
    cube(f"shusseki_{key}", (.24, .32, .02), k_ + V((.2, 0, .87)), M("shusseki", "#2E4F7A", .6), 0); fsphere(f"vase_{key}", .06, k_ + V((-.35, .1, .92)), GLASS); fsphere(f"flow_{key}", .09, k_ + V((-.35, .1, 1.05)), M("flowr", "#F27BA0", .6))
    flimb(f"clk_{key}", (o.x, y, 2.62), (o.x, y - .05, 2.62), .17, WHITE); flimb(f"clkr_{key}", (o.x, y + .005, 2.62), (o.x, y - .045, 2.62), .185, M("clkrim", "#3A3A3A", .5))
    cube(f"clkh_{key}", (.012, .01, .11), V((o.x + .03, y - .06, 2.66)), M("ink0", "#222222", .5), 0, (0, math.radians(-35), 0)); cube(f"clkm_{key}", (.01, .01, .15), V((o.x - .05, y - .06, 2.6)), M("ink0", "#222222", .5), 0, (0, math.radians(110), 0))
    cube(f"spk_{key}", (.42, .14, .3), V((o.x + 1.3, y - .07, 2.62)), M("spk", "#EDE8DC", .7), 0)
    tv = V((o.x + w / 2 - .7, y - .45, 2.35)); cube(f"tv_{key}", (.95, .1, .58), tv, M("tvb", "#1E2226", .35), 0, (0, 0, math.radians(-25))); cube(f"tvs_{key}", (.85, .01, .48), tv + V((-.02, -.055, 0)), M("tvs", "#3A4F60", .15, .3), 0, (0, 0, math.radians(-25)))
    cube(f"tvarm_{key}", (.08, .4, .08), tv + V((.15, .28, .05)), METAL, 0)
    poster(f"goal_{key}", goal, .62, .78 if goal == "goal_e" else .62, V((o.x - 2.75, y - .01, 1.85)), "-y")
    poster(f"jwari_{key}", "jikanwari", .72, .66, V((o.x + 2.75, y - .01, 1.75)), "-y")
def hall_wall(key, o, w, d, h, plate_k, notices):
    """右（+X）の壁: 前と後ろの引き戸（小窓つき）・上の小窓・掲示板（コルク）と掲示物"""
    x = o.x + w / 2 - .065; dm = M("door", "#B98E5E", .6)
    for y in (o.y + d / 2 - 1.0, o.y - d / 2 + 1.0):
        cube(f"door_{key}{y:.1f}", (.05, .95, 1.95), V((x - .01, y, .975)), dm, 0)
        cube(f"doorw_{key}{y:.1f}", (.02, .42, .5), V((x - .04, y, 1.45)), M("doorglass", "#D8EEF6", .1, .25), 0)
        cube(f"doorh_{key}{y:.1f}", (.03, .03, .16), V((x - .05, y - .38, 1.0)), METAL, 0)
    for k in range(5): cube(f"trans_{key}{k}", (.03, d / 5 - .15, .32), V((x - .02, o.y - d / 2 + (k + .5) * d / 5, h - .38)), M("transg", "#DCEFF5", .1, .35), 0)
    cube(f"cork_{key}", (.02, 3.0, 1.0), V((x - .02, o.y, 1.55)), M("corkc", "#B98C5C", .9), 0)
    for j, t in enumerate(notices): poster(f"nt_{key}{j}", t, .4, .5 if "kondate" in t else .42, V((x - .04, o.y - 1.0 + j * .7, 1.55 + (j % 2) * .06)), "-x")
    plate(key, x - .04, o.y + d / 2 - 1.0, 2.15, plate_k, "-x")
BAGC = ["#C0392B", "#1F2A36", "#8E2B3D", "#3B4E7A", "#6B4A2E", "#D96B8A", "#2F6B4F"]
def back_wall(key, o, w, d, h, kind):
    """後ろ（-Y）の壁: ロッカー（2段・ランドセルやかばん）・上に習字や後ろの黒板と掲示物・掃除用具入れ"""
    y = o.y - d / 2 + .06; n = int((w - 1.2) / .62); x0 = o.x - (n - 1) * .62 / 2 - .4
    cube(f"lkb_{key}", (n * .62 + .04, .42, .9), V((x0 + (n - 1) * .31, y + .21, .45)), M("lockerb", "#D6B98E", .6), 0)
    for r in range(2):
        for c in range(n):
            p = V((x0 + c * .62, y + .25, .08 + r * .43))
            cube(f"lkin_{key}{r}{c}", (.56, .36, .37), p + V((0, .03, .19)), M("lockerin", "#8A6A48", .7), 0)
            if rnd.random() < .85:
                if kind == "e": cube(f"rd_{key}{r}{c}", (.3, .22, .3), p + V((0, .1, .16)), M(f"bag{c % 7}", BAGC[(c * 3 + r) % 7], .45), 0); cube(f"rdf_{key}{r}{c}", (.3, .03, .2), p + V((0, .22, .2)), M(f"bagf{c % 7}", BAGC[(c * 3 + r) % 7], .35), 0)
                else: cube(f"bg_{key}{r}{c}", (.42, .2, .24 + .06 * rnd.random()), p + V((0, .12, .14)), M(f"bagj{c % 3}", ["#1F2A36", "#2B2F3A", "#3B4E7A"][c % 3], .6), 0)
        cube(f"lks_{key}{r}", (n * .62 + .04, .42, .03), V((x0 + (n - 1) * .31, y + .21, .43 * r + .44)), M("lockert", "#E6CFA5", .5), 0)
    for c in range(n + 1): cube(f"lkd_{key}{c}", (.03, .42, .87), V((x0 - .31 + c * .62, y + .21, .44)), M("lockert", "#E6CFA5", .5), 0)
    cube(f"soji_{key}", (.6, .45, 1.85), V((o.x + w / 2 - .45, y + .25, .925)), M("soji", "#9AA4AA", .45), 0)
    tz = .9; aq = V((x0 + .3, y + .22, tz))      # ロッカーの上
    cube(f"aq_{key}", (.6, .3, .36), aq + V((0, 0, .18)), M("aqg", "#CFEFF7", .05, .15), 0); cube(f"aqw_{key}", (.56, .26, .26), aq + V((0, 0, .14)), M("aqw", "#5CC3E8", .1, .4), 0)
    for j in range(3): fsphere(f"fish_{key}{j}", .03, aq + V((-.15 + j * .14, .14, .14 + .05 * (j % 2))), M("fish", "#FF7A1A", .4, .5), (1.6, 1, 1))
    for j in range(3): flimb(f"lpot_{key}{j}", V((x0 + 1.4 + j * .5, y + .22, tz)), V((x0 + 1.4 + j * .5, y + .22, tz + .14)), .07, M("pot", "#B5653A", .7)); fsphere(f"lplt_{key}{j}", .12, V((x0 + 1.4 + j * .5, y + .22, tz + .26)), M("leafs", "#4E8F45", .8), (1, 1, 1.3))
    for j in range(8): cube(f"bunko_{key}{j}", (.05, .2, .26), V((x0 + 3.0 + j * .07, y + .22, tz + .13)), M(f"rtbk{j % 3}", ["#B23A48", "#2E5E8C", "#3D7A4C"][j % 3], .6), 0)
    bk = V((o.x + w / 2 - 1.2, y + .7, 0)); cube(f"ballk_{key}", (.6, .6, .5), bk + V((0, 0, .25)), M("ballk", "#5A6B7A", .6), 0)
    for j in range(3): fsphere(f"ballx_{key}{j}", .13, bk + V((-.15 + j * .15, 0, .58)), M(f"bx{j}", ["#F4F4F4", "#E8A33D", "#D9534F"][j], .5))
    gb = V((o.x - w / 2 + .5, y + .5, 0)); cube(f"gomi_{key}", (.36, .36, .5), gb + V((0, 0, .25)), M("gomi", "#2F7D5B", .6), 0); cube(f"gomi2_{key}", (.36, .36, .5), gb + V((.42, 0, .25)), M("gomi2", "#2E5E8C", .6), 0)
    us = V((o.x + w / 2 - .5, o.y - d / 2 + 1.6, 0)); cube(f"kasa_{key}", (.3, .5, .5), us + V((0, 0, .25)), METAL, 0)
    for j in range(3): flimb(f"umb_{key}{j}", us + V((0, -.15 + j * .15, .1)), us + V((.05 * j, -.15 + j * .15, .9)), .03, M(f"umb{j}", ["#2E86C1", "#E46A8E", "#3A3A3A"][j], .5))
    for j in range(6): cube(f"tais_{key}{j}", (.22, .04, .28), V((x0 + j * .62, y + .44, .62)), M(f"tais{j % 3}", ["#E9E4F6", "#FBE3D0", "#DCEEDC"][j % 3], .8), 0)       # ロッカーの前の体操服袋
    for j in (-1, 1): ce = o + V((j * w / 4, 0, h - .25)); flimb(f"fanp_{key}{j}", ce + V((0, 0, .25)), ce, .02, WHITE); [cube(f"fanb_{key}{j}{q}", (.55, .09, .01), ce + V((.27 * math.cos(q * 2.09), .27 * math.sin(q * 2.09), 0)), WHITE, 0, (0, 0, q * 2.09)) for q in range(3)]
    if kind == "e":
        for j in range(8): poster(f"shuji_{key}{j}", f"shuji{j % 6}", .3, .76, V((o.x - 2.6 + j * .62, y + .02, 1.62)), "+y")
        poster(f"kd_{key}", "notice_kondate", .4, .5, V((o.x + 2.2, y + .02, 1.62)), "+y")
        poster(f"hoken_{key}", "notice_hoken", .4, .4, V((o.x + 2.65, y + .02, 1.6)), "+y")
    else:
        cube(f"bbb_{key}", (3.2, .03, 1.1), V((o.x - .6, y + .02, 1.65)), M("bbback", "#2A5A44", .85), 0)
        for j, t in enumerate(["notice_bukatsu", "notice_hoken", "notice_kondate"]): poster(f"bn_{key}{j}", t, .38, .4 if j < 2 else .47, V((o.x - 1.7 + j * .9, y + .045, 1.7)), "+y")
        poster(f"shj_{key}", "shuji1", .3, .76, V((o.x + 1.6, y + .02, 1.65)), "+y"); poster(f"shj2_{key}", "shuji4", .3, .76, V((o.x + 2.05, y + .02, 1.65)), "+y")
def school_desk(name, parent, local, items=0):
    """学校の机（木の天板・グレーの物入れ・パイプの脚）。items: 1=教科書とノート 2=筆箱も"""
    e = bpy.data.objects.new(name, None); add(e); e.parent = parent; e.location = local
    cube(name + "t", (.62, .44, .025), V((0, 0, TOP - .012)), WOOD, 0, parent=e)
    cube(name + "e", (.62, .01, .025), V((0, .22, TOP - .012)), WOODD, 0, parent=e)
    cube(name + "b", (.56, .38, .1), V((0, .01, TOP - .09)), M("deskbox", "#8E979C", .5), 0, parent=e)
    for sx in (-1, 1):
        for sy in (-1, 1): flimb(name + f"l{sx}{sy}", (sx * .28, sy * .19, 0), (sx * .28, sy * .19, TOP - .04), .013, METAL, e)
        flimb(name + f"f{sx}", (sx * .28, -.19, .06), (sx * .28, .19, .06), .01, METAL, e)
    if items:
        cube(name + "n", (.22, .3, .012), V((-.08, -.02, TOP + .006)), M(f"note{rnd.randrange(3)}", ["#F7F3E6", "#DDEBF7", "#F9E2E6"][rnd.randrange(3)], .7), 0, rot=(0, 0, rnd.uniform(-.2, .2)), parent=e)
        if rnd.random() < .6: cube(name + "tb", (.2, .27, .02), V((-.1, .0, TOP + .022)), M(f"tbook{rnd.randrange(4)}", ["#E07A5F", "#3D85C6", "#81B29A", "#F2CC8F"][rnd.randrange(4)], .6), 0, rot=(0, 0, rnd.uniform(-.3, .3)), parent=e)
        if items > 1: cube(name + "p", (.2, .06, .035), V((.18, .1, TOP + .018)), M(f"pcase{rnd.randrange(4)}", ["#3B6FB6", "#E46A8E", "#2E2E2E", "#6BB26B"][rnd.randrange(4)], .5), 0, parent=e)
        if rnd.random() < .5: flimb(name + "pen", (.05, -.05, TOP + .006), (.17, .02, TOP + .006), .005, M(f"pen{rnd.randrange(3)}", ["#F2C230", "#2E86C1", "#C0392B"][rnd.randrange(3)], .5), e); cube(name + "er", (.05, .025, .02), V((.2, -.1, TOP + .01)), WHITE, 0, parent=e)
        if key_ in ("e2", "j3") and rnd.random() < .3: flimb(name + "sui", (-.26, .12, TOP), (-.26, .12, TOP + .2), .035, M(f"suito{rnd.randrange(3)}", ["#4DB6E8", "#F28CB1", "#7BC67E"][rnd.randrange(3)], .4), e)
        if key_ in ("j1", "h1", "h2") and rnd.random() < .35: cube(name + "sp", (.07, .14, .01), V((.16, -.1, TOP + .005)), M("phone", "#1C1F22", .25), 0, rot=(0, 0, rnd.uniform(-.5, .5)), parent=e)
    if rnd.random() < .5: cube(name + "h", (.18, .05, .24), V((.33, -.05, TOP - .26)), M(f"kinchaku{rnd.randrange(3)}", ["#5D86C4", "#E08A4A", "#7C5BA6"][rnd.randrange(3)], .8), 0, parent=e)      # 横のフックの袋
    return e
def grid_seats(o, cols, rows, dx, dy, y0):
    """教室の机の並び（教室の向きにそろえる）。前（+Y）から"""
    return [o + V(((c - (cols - 1) / 2) * dx, y0 - r * dy, 0)) for r in range(rows) for c in range(cols)]
def fill(set_, seats, who, sc, act, desk=True, th=0.0, empty=.04):
    """選手は1列目の真ん中から横にならべる（となりどうし）。残りの席はモブ（ときどき空席）"""
    ymax = max(s.y for s in seats); cx = sum(s.x for s in seats) / len(seats)
    order = sorted(range(len(seats)), key=lambda k: (round(ymax - seats[k].y, 2), abs(seats[k].x - cx)))
    chosen = sorted(order[:len(who)], key=lambda k: seats[k].x)
    for nm, k in zip(who, chosen): place_player(nm, seats[k], th, sc, act, desk)
    for k, s in enumerate(seats):
        if k in chosen: continue
        if rnd.random() < empty:
            if desk: school_desk(f"ed{key_}{k}", None, s + V((0, .40 * sc, 0))).scale = (sc, sc, sc)
            continue
        mob(s, th, sc * .95, "sit", desk)
    set_["targets"] = [seats[k] for k in chosen]
key_ = ""
def classroom(s, o, kind, bb, goal, plate_k, notices, cols=7, rows=5, empty=.12):
    key = s["key"]; sc = s["sc"]; w, d, h = 7.6, 8.4, 3.0
    room(key, o, w, d, h, s["wall"], cur=("#E8DCBE" if kind == "e" else "#D9E4EC"))
    front_wall(key, o, w, d, bb, goal); hall_wall(key, o, w, d, h, plate_k, notices); back_wall(key, o, w, d, h, kind)
    dx = .5 + .42 * sc; dy = .62 + .4 * sc      # 机はくっつけ気味（本物の教室のつまり方）
    return grid_seats(o + V((-.1, 0, 0)), cols, rows, dx, dy, d / 2 - 2.9)
def bench(name, p, w=2.0, dd=1.0):
    """理科室の実験台（黒い天板・流し・蛇口・ガス栓）"""
    cube(name + "t", (w, dd, .06), p + V((0, 0, TOP - .03)), M("labtop", "#1F2427", .35), 0)
    cube(name + "b", (w - .1, dd - .12, TOP - .08), p + V((0, 0, (TOP - .08) / 2)), M("labbase", "#D9D2C2", .6), 0)
    for sx in (-1, 1):
        for j in range(4): cube(name + f"dr{sx}{j}", (.4, .01, .14), p + V((sx * (w / 2 - .35) * (j % 2 * 0 + 1) - sx * .45 * (j // 2), -dd / 2 + .055, .25 + (j % 2) * .22)), M("drawer", "#C7BFAE", .6), 0)
    cube(name + "sk", (.36, .3, .02), p + V((0, 0, TOP + .002)), M("sink", "#5C6366", .3), 0)
    flimb(name + "fa", p + V((0, .13, TOP)), p + V((0, .13, TOP + .3)), .015, METAL); flimb(name + "fb", p + V((0, .13, TOP + .3)), p + V((0, 0, TOP + .3)), .013, METAL)
    for sx in (-1, 1): cube(name + f"gas{sx}", (.08, .05, .05), p + V((sx * .7, 0, TOP + .03)), M("gas", "#E0B33A", .4), 0)
    for j in range(5): flimb(name + f"tt{j}", p + V((.45 + j * .035, .25, TOP)), p + V((.45 + j * .035, .25, TOP + .16)), .012, GLASS)
    cube(name + "ttr", (.22, .06, .05), p + V((.52, .25, TOP + .03)), WOOD, 0)
    flimb(name + "lamp", p + V((-.5, .25, TOP)), p + V((-.5, .25, TOP + .09)), .045, GLASS); flimb(name + "wick", p + V((-.5, .25, TOP + .09)), p + V((-.5, .25, TOP + .13)), .008, M("wick", "#3A3A3A", .7))
def shelf_books(name, p, w, h, face, tex="books", dpt=.35):
    """本棚（箱＋前の面に本の背の絵）"""
    sz = {"+y": (w, dpt, h), "-y": (w, dpt, h), "+x": (dpt, w, h), "-x": (dpt, w, h)}[face]
    cube(name, sz, p + V((0, 0, h / 2)), WOODD, 0)
    off = {"+y": V((0, dpt / 2 + .005, 0)), "-y": V((0, -dpt / 2 - .005, 0)), "+x": V((dpt / 2 + .005, 0, 0)), "-x": V((-dpt / 2 - .005, 0, 0))}[face]
    panel(name + "f", w - .06, h - .06, p + off + V((0, 0, h / 2)), face, imat(tex, (max(1, round(w / 1.6)), max(1, round(h / 1.6))), .7))
def garland(key, a, b, z, n=14):
    """三角の旗のかざり（保育園）"""
    for j in range(n):
        p = a.lerp(b, (j + .5) / n); sag = .25 * math.sin(math.pi * (j + .5) / n)
        cube(f"gar_{key}{j}", (.16, .01, .16), V((p.x, p.y, z - sag)), M(f"gar{j % 5}", ["#FF6B6B", "#FFD93D", "#4ECDC4", "#A78BFA", "#7ED957"][j % 5], .7), 0, (0, math.radians(45), 0))
    flimb(f"garl_{key}", V((a.x, a.y, z + .1)), V((b.x, b.y, z + .1)), .006, M("string", "#EEEEEE", .8))
def cubbies(key, o, w, y, rows=3, cols=8, h0=.1, z0=.0):
    """保育園のロッカー（色とりどりのかばん・名前シール）"""
    cw = .45; x0 = o.x - (cols - 1) * cw / 2
    cube(f"cb_{key}", (cols * cw + .04, .38, rows * .38 + .04), V((o.x, y + .19, rows * .19 + .02)), M("cubby", "#F4E3C3", .6), 0)
    for r in range(rows):
        for c in range(cols):
            p = V((x0 + c * cw, y + .25, .04 + r * .38))
            cube(f"cbi_{key}{r}{c}", (.4, .3, .33), p + V((0, 0, .17)), M("cubin", "#E2CDA6", .7), 0)
            cube(f"cbg_{key}{r}{c}", (.26, .14, .22), p + V((0, .1, .12)), M(f"kb{(r * cols + c) % 6}", ["#FF8FA3", "#7FC8F8", "#FFD166", "#95D5B2", "#C3A6FF", "#FFB570"][(r * cols + c) % 6], .7), 0)
            cube(f"cbn_{key}{r}{c}", (.12, .01, .06), p + V((0, .19, .3)), M(f"sticker{c % 3}", ["#FFFFFF", "#FFF3B0", "#FFE0EC"][c % 3], .6), 0)
def toys(key, o, c):
    """保育園の床のおもちゃ: 車・あひる・ボール・絵本・ぬいぐるみ・木琴・おままごとの台所"""
    TC = ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7", "#FF9F1C"]
    for j in range(5):      # おもちゃの車
        p = c + V((rnd.uniform(-2.8, 2.8), rnd.uniform(-1.6, -.6), 0)); cube(f"tcar_{key}{j}", (.22, .12, .08), p + V((0, 0, .07)), M(f"tc{j % 5}", TC[j % 5], .4), 0, (0, 0, rnd.uniform(0, 6)))
        for q in range(4): fsphere(f"tcw_{key}{j}{q}", .03, p + V(((q % 2 - .5) * .14, (q // 2 - .5) * .1, .03)), M("tire", "#1A1A1A", .8))
    for j in range(3): p = c + V((-2.2 + j * 1.9, -2.0, 0)); fsphere(f"duck_{key}{j}", .08, p + V((0, 0, .08)), M("duck", "#FFD93D", .4), (1.3, 1, .9)); fsphere(f"duckh_{key}{j}", .05, p + V((.07, 0, .17)), M("duck", "#FFD93D", .4)); cube(f"duckb_{key}{j}", (.04, .03, .015), p + V((.12, 0, .17)), M("beak", "#FF8C1A", .4), 0)
    for j in range(6): cube(f"ehon_{key}{j}", (.26, .2, .015), c + V((rnd.uniform(-3, 3), rnd.uniform(-2.2, .6), .008)), M(f"ehon{j % 4}", ["#F7C8D8", "#BDE0FE", "#FFE5A0", "#C8F0C0"][j % 4], .6), 0, (0, 0, rnd.uniform(0, 6)))
    for j in range(4): fsphere(f"tbl_{key}{j}", .1, c + V((rnd.uniform(-3, 3), rnd.uniform(-2.2, .4), .1)), M(f"tb{j % 3}", ["#FF6B6B", "#4ECDC4", "#FFD93D"][j % 3], .4))
    k_ = o + V((-3.3, 1.9, 0)); cube(f"kit_{key}", (.9, .45, .6), k_ + V((0, 0, .3)), M("kitchen", "#FBE7C6", .5), 0)      # おままごとの台所
    for q in range(2): flimb(f"kitb_{key}{q}", k_ + V((-.2 + q * .4, 0, .6)), k_ + V((-.2 + q * .4, 0, .62)), .1, M("burner", "#3A3A3A", .5))
    cube(f"kitd_{key}", (.4, .02, .35), k_ + V((0, -.235, .28)), M("kitdoor", "#F7B2C4", .5), 0)
    xy = o + V((3.2, 1.6, 0)); cube(f"xylo_{key}", (.5, .25, .05), xy + V((0, 0, .05)), WOOD, 0)
    for q in range(6): cube(f"xylk_{key}{q}", (.06, .2 - q * .015, .02), xy + V((-.2 + q * .08, 0, .09)), M(f"xk{q % 5}", TC[q % 5], .4), 0)
    for j in range(3): b_ = o + V((-1.5 + j * 1.5, 2.6, 0)); fsphere(f"pl_{key}{j}", .14, b_ + V((0, 0, .14)), M(f"bear{j % 3}", ["#C68B59", "#F2C6DE", "#FFFFFF"][j % 3], .9), (1, .9, 1.1)); fsphere(f"plh_{key}{j}", .1, b_ + V((0, 0, .32)), M(f"bear{j % 3}", ["#C68B59", "#F2C6DE", "#FFFFFF"][j % 3], .9))
def piano(key, p, th):
    e = bpy.data.objects.new(f"piano_{key}", None); add(e); e.location = p; e.rotation_euler = (0, 0, th)
    cube(f"pb_{key}", (1.4, .55, 1.15), V((0, 0, .575)), M("pianob", "#2A1E1A", .25), 0, parent=e)
    cube(f"pk_{key}", (1.25, .2, .04), V((0, .33, .74)), WHITE, 0, parent=e)
    for j in range(18): cube(f"pkb_{key}{j}", (.025, .1, .02), V((-.58 + j * .07, .38, .77)), M("pkey", "#151515", .3), 0, parent=e)
def monitor(name, p, th, tex):
    e = bpy.data.objects.new(name, None); add(e); e.location = p; e.rotation_euler = (0, 0, th)
    cube(name + "b", (.56, .04, .34), V((0, 0, .3)), M("mon", "#202326", .35), 0, parent=e)
    panel(name + "s", .52, .3, V((0, .025, .3)), "+y", imat(tex, (1, 1), .3, .9), parent=e)
    flimb(name + "n", (0, -.03, 0), (0, -.03, .14), .02, METAL, e); cube(name + "f", (.2, .16, .015), V((0, -.03, .008)), METAL, 0, parent=e)

def tree(name, p, s=1.0, col="#4E9A4A"):
    flimb(name + "t", (p.x, p.y, p.z), (p.x, p.y, p.z + 1.6 * s), .15 * s, M("trunk", "#7A5230", .8))
    lm = M("leaf" + col, col, .8)
    fsphere(name + "c", 1.2 * s, V((p.x, p.y, p.z + 2.5 * s)), lm, (1, 1, 1.1))
    for j in range(3): a = j * 2.1 + p.x; fsphere(name + f"c{j}", .75 * s, V((p.x + .8 * s * math.cos(a), p.y + .8 * s * math.sin(a), p.z + 2.2 * s + .3 * s * (j % 2))), lm)

def build_sets():
    global key_
    for k, s in enumerate(SETS):
        o = V((k * 60.0, 300.0, 0)); SET_ORG[s["key"]] = o; key = s["key"]; key_ = key; who = s["people"]; sc = s["sc"]
        if ONLY_SETS and key not in ONLY_SETS: continue
        if key == "newborn":      # 新生児室: ベビーベッドが2列（名札つき）。廊下がわの大きなガラス窓・棚・手洗い・看護師
            room(key, o, 7, 6, 2.8, s["wall"], "floor_tile", 1.2, cur="#F7D5DF", wains="#F2C9D4", nwin=2)
            y = o.y - 3 + .06
            cube(f"gw_{key}", (3.6, .04, 1.3), V((o.x - .6, y + .02, 1.6)), M("corrglass", "#E4F1F6", .1, .55), 0)
            sash = M("sash", "#C9CED2", .35)
            for xx in (-2.4, -.6, 1.2): cube(f"gwf_{key}{xx}", (.06, .06, 1.36), V((o.x + xx, y + .04, 1.6)), sash, 0)
            for zz in (.94, 2.26): cube(f"gwh_{key}{zz}", (3.66, .06, .06), V((o.x - .6, y + .04, zz)), sash, 0)
            cube(f"cab_{key}", (1.4, .45, 1.9), V((o.x + 2.5, y + .25, .95)), WHITE, 0)
            for j in range(6): cube(f"cabx_{key}{j}", (.3, .3, .22), V((o.x + 2.05 + (j % 3) * .45, y + .3, 1.2 + (j // 3) * .45)), M(f"supply{j % 3}", ["#BFE3F2", "#F7D5DF", "#FFFFFF"][j % 3], .6), 0)
            cube(f"sinkc_{key}", (.9, .5, .85), V((o.x - 2.9, y + .3, .425)), WHITE, 0); flimb(f"sinkf_{key}", V((o.x - 2.9, y + .15, .85)), V((o.x - 2.9, y + .15, 1.1)), .02, METAL)
            poster(f"wash_{key}", "notice_wash", .42, .4, V((o.x - 2.9, y + .02, 1.55)), "+y")
            flimb(f"wclk_{key}", V((o.x + 1.6, y, 2.35)), V((o.x + 1.6, y + .05, 2.35)), .17, WHITE)
            plate(key, o.x - .6, y + .02, 2.5, 2, "+y")
            pos = [o + V((x, yy, 0)) for yy in (.9, -.8) for x in (-2.2, -.7, .8, 2.3)]
            BW = M("bas", "#FFFFFF", .4)
            for j, p in enumerate(pos):
                cube(f"bas{j}", (.9, .55, .08), p + V((0, 0, .6)), BW, 0)
                for sy in (-1, 1): cube(f"basf{j}{sy}", (.9, .04, .18), p + V((0, sy * .255, .73)), M("basglass", "#EAF6FB", .1, .15), 0)
                for sx in (-1, 1): cube(f"bass{j}{sx}", (.04, .55, .18), p + V((sx * .43, 0, .73)), M("basglass", "#EAF6FB", .1, .15), 0)
                cube(f"basin{j}", (.82, .47, .05), p + V((0, 0, .665)), M("blanket" + str(j % 3), ["#FBD3DF", "#CFE7F7", "#FFF0B8"][j % 3], .8), 0)
                cube(f"basc{j}", (.6, .3, .5), p + V((0, 0, .3)), M("bascart", "#DADFE2", .5), 0)
                for sx in (-1, 1):
                    for sy in (-1, 1): flimb(f"basl{j}{sx}{sy}", (p.x + sx * .4, p.y + sy * .22, 0), (p.x + sx * .4, p.y + sy * .22, .56), .018, METAL)
                panel(f"bcard{j}", .2, .13, p + V((0, .28, .76)), "+y", imat(f"babycard{j % 2}", (1, 1), .6))
                if j != 1: fsphere(f"mbaby{j}", .1, p + V((-.22, 0, .76)), MOB); fsphere(f"mbabyb{j}", .14, p + V((.05, 0, .72)), M("blanketm" + str(j % 3), ["#FBD3DF", "#CFE7F7", "#FFF0B8"][j % 3], .8), (1, .8, .5))
            place_player(who[0], pos[1] + V((0, -.12, .52)), 0, sc, "baby", desk=False, chair=False)
            PEOPLE[who[0]]["anc_w"] = pos[1] + V((.25, .3, .84))
            cube("lapbl", (.4, .26, .07), pos[1] + V((0, .02, .74)), M("blanket1", "#CFE7F7", .8), 0)
            mob(o + V((2.6, -1.6, 0)), math.radians(150), 1.0, "stand")
            s["targets"] = [pos[1] + V((0, 0, .52))]
            for j in range(3): fsphere(f"mobile{j}", .07, pos[1] + V((-.15 + j * .15, 0, 1.75)), M(f"mobl{j}", ["#FF9DB5", "#9FD8F2", "#FFE07A"][j], .4, .3))
            flimb("mobstr", pos[1] + V((-.2, 0, 1.85)), pos[1] + V((.2, 0, 1.85)), .005, M("string", "#EEEEEE", .8))
        elif key in ("toddler", "kinder"):      # 保育園の部屋: ロッカーとかばん・あいうえお表・三角の旗・おもちゃ棚・マット（ひよこ）／絵とピアノと絵本（ゆり）
            w, d = 8, 7; room(key, o, w, d, 2.8, s["wall"], cur="#FFE3A3" if key == "toddler" else "#FFD1DC", wains="#F6D7A7", view="view_field")
            y = o.y - d / 2 + .06; FRONT[key] = o.y + d / 2
            cubbies(key, o + V((-1.2, 0, 0)), w, y, 2, 8)
            poster(f"aiueo_{key}", "aiueo", 2.4, .6, V((o.x - 1.2, y + .02, 1.6)), "+y")
            plate(key, o.x + w / 2 - .07, o.y - 1.0, 2.2, 0 if key == "toddler" else 1, "-x")
            garland(key, V((o.x - w / 2 + .3, o.y - 1.5, 0)), V((o.x + w / 2 - .3, o.y - 1.5, 0)), 2.5)
            garland(key + "b", V((o.x - w / 2 + .3, o.y + 1.0, 0)), V((o.x + w / 2 - .3, o.y + 1.0, 0)), 2.55)
            if key == "toddler":
                for j, cc in enumerate(["#FF9DB5", "#9FD8F2", "#FFE07A", "#A8E6A1"]): cube(f"mat{j}", (1.8, 1.8, .03), o + V((-2.7 + j * 1.8, .3, .015)), M(f"mt{j}", cc, .8), 0)
                cube("shelf", (1.8, .4, .8), V((o.x + 2.6, y + .25, .4)), WOOD, 0)
                for j in range(8): cube(f"toy{j}", (.18, .18, .18), V((o.x + 1.95 + (j % 4) * .43, y + .3, .9 + (j // 4) * .0)), M(f"tk{j % 4}", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7"][j % 4], .5), 0)
                for j in range(3): fsphere(f"tball{j}", .12, V((o.x + 2.1 + j * .4, y + .3, .55)), M(f"tb{j}", ["#FF6B6B", "#4ECDC4", "#FFD93D"][j], .4))
                c0 = o + V((0, .6, 0)); n_ = len(who); tg = []
                for j, nm in enumerate(who):
                    a_ = (j - (n_ - 1) / 2) * .5; sp = c0 + V((math.sin(a_) * .8, -math.cos(a_) * .3 + .3, 0))
                    place_player(nm, sp, -a_ * .6, sc, "fblocks", desk=False, chair=False, floor=True); tg.append(sp)
                s["targets"] = tg; ex = []
                for j, (dx_, dy_, th_) in enumerate(((-1.6, -.4, .5), (1.6, -.3, -.5), (-.9, -1.3, .2), (.8, -1.4, -.2), (2.4, -1.2, -.8), (-2.4, -1.1, .9))):      # まわりの子（床にすわる）
                    mp = c0 + V((dx_, dy_, 0)); mob(mp, th_, sc * .95, "floor"); ex.append(mp + V((0, 0, .8 * sc * .95)))
                    for q in range(3): cube(f"tkm{j}{q}", (.1, .1, .1), mp + V((.1 * q - .1, .3 * sc, .05 + (q == 1) * .1)), M(f"tk{(j + q) % 4}", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7"][(j + q) % 4], .5), 0, (0, 0, q))
                mob(o + V((0, -2.0, 0)), 0, 1.0, "stand")      # 保育士さん（うしろで見守る）
                for j in range(10): cube(f"floorblk{j}", (.12, .12, .12), o + V((-2.5 + j * .55, 2.0 - (j % 2) * .5, .06)), M(f"tk{j % 4}", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7"][j % 4], .5), 0, (0, 0, j * .5))
                mob(o + V((2.7, -1.0, 0)), math.radians(200), 1.0, "stand")
                toys(key, o, c0)
            else:
                cube("kd_rug", (5, 3.2, .03), o + V((0, .4, .015)), M("kdrug", "#FFD1DC", .8), 0)
                for j in range(6): poster(f"kdp_{key}{j}", f"draw{j}", .5, .375, V((o.x + w / 2 - .075, o.y - 2.3 + j * .62, 1.55 + (j % 2) * .45)), "-x")
                piano(key, V((o.x + 2.9, y + .45, 0)), 0)
                cube("bookrack", (1.2, .3, .9), V((o.x - 3.3, o.y - 1.0, .45)), WOOD, 0)
                panel("bookrackf", 1.1, .6, V((o.x - 3.14, o.y - 1.0, .62)), "+x", imat("books", (1, 1), .7))
                acts = ["draw", "plush", "draw", "plush", "draw"]; TM = M("lowtable", "#F3D9A4", .5); TL = M("lowtleg", "#E2B26A", .5)
                def longtable(nm_, c_, ln):
                    cube(nm_, (ln, .75, .04), c_ + V((0, 0, TOP * sc - .02)), TM, .01)
                    for sx in (-1, 1):
                        for sy in (-1, 1): cube(nm_ + f"l{sx}{sy}", (.05, .05, TOP * sc - .04), c_ + V((sx * (ln / 2 - .1), sy * .3, (TOP * sc - .04) / 2)), TL, 0)
                    for j in range(int(ln / .5)): cube(nm_ + f"cr{j}", (.08, .012, .012), c_ + V((-ln / 2 + .25 + j * .5, .25 * (j % 2 * 2 - 1) * .5, TOP * sc + .006)), M(f"cr{j % 4}", ["#E63946", "#2A9D8F", "#F4A261", "#457B9D"][j % 4], .5), 0, (0, 0, j))
                n_ = len(who); sp_ = .5; c0 = o + V((0, .3, 0)); tg = []
                longtable("ltab0", c0 + V((0, .45 * sc, 0)), n_ * sp_ + .9)
                for j, nm in enumerate(who):
                    sp = c0 + V(((j - (n_ - 1) / 2) * sp_, 0, 0)); place_player(nm, sp, 0, sc, acts[j], desk=False); tg.append(sp)
                s["targets"] = tg; ex = []
                for sx in (-1, 1):      # 机の両はしの子（横向き）
                    mp = c0 + V((sx * ((n_ * sp_ + .9) / 2 + .32), .45 * sc, 0)); mob(mp, math.radians(90 * sx), sc * .95, "sit", desk=False); ex.append(mp + V((0, 0, 1.18 * sc)))
                c1 = c0 + V((-.5, -1.7, 0)); longtable("ltab1", c1 + V((0, .45 * sc, 0)), 3.4)
                for j in range(5): mob(c1 + V((-1.3 + j * .65, 0, 0)), 0, sc * .95, "sit", desk=False)
                for j in range(4): mob(c1 + V((-1.0 + j * .65, .9 * sc + .45, 0)), math.pi, sc * .95, "sit", desk=False)
                for j in range(5): fsphere(f"kd_bear{j}", .16, o + V((-2.6 + j * 1.3, -2.2, .16)), M(f"bear{j % 3}", ["#C68B59", "#F2C6DE", "#FFFFFF"][j % 3], .9), (1, .9, 1.1))
                mob(o + V((2.9, -.6, 0)), math.radians(200), 1.0, "stand")
                toys(key, o, c0 + V((0, -.9, 0)))
                for j in range(n_ + 2): cube(f"crbox{j}", (.16, .1, .03), c0 + V((-(n_ * sp_ + .9) / 2 + .3 + j * .5, .62 * sc, TOP * sc + .015)), M(f"crb{j % 3}", ["#F2C230", "#E46A8E", "#3D85C6"][j % 3], .5), 0)
        elif key == "e5":         # 理科室: 黒い天板の実験台（流し・蛇口・ガス栓・試験管・アルコールランプ）・薬品の棚・暗幕・約束の掲示
            w, d = 9, 8.5; room(key, o, w, d, 3.0, s["wall"], "floor_tile", 1.2, cur="#3E5B4A", wains="#B9C4C0")
            front_wall(key, o, w, d, "bb_e5", "goal_e"); hall_wall(key, o, w, d, 3.0, 5, ["notice_lab", "notice_hoken"])
            y = o.y - d / 2 + .06
            for j in range(3):
                cube(f"chem_{key}{j}", (1.6, .04, 2.0), V((o.x - 2.6 + j * 1.8, y + .04, 1.0)), WOODD, 0)      # 薬品の棚（前があいた棚）
                for zz in (.02, .55, 1.1, 1.65, 2.0): cube(f"chs_{key}{j}{zz}", (1.6, .4, .03), V((o.x - 2.6 + j * 1.8, y + .22, zz)), WOODD, 0)
                for sx in (-1, 1): cube(f"chv_{key}{j}{sx}", (.03, .4, 2.0), V((o.x - 2.6 + j * 1.8 + sx * .8, y + .22, 1.0)), WOODD, 0)
                for b_ in range(12): flimb(f"jar_{key}{j}{b_}", V((o.x - 3.17 + j * 1.8 + (b_ % 4) * .38, y + .25, .58 + (b_ // 4) * .55)), V((o.x - 3.17 + j * 1.8 + (b_ % 4) * .38, y + .25, .58 + .1 + .14 * (b_ % 3) + (b_ // 4) * .55)), .07, M(f"jarc{b_ % 4}", ["#BFE3F2", "#E8D8A8", "#C9E8C0", "#F2C6CF"][b_ % 4], .1, .25))
            poster(f"lab2_{key}", "notice_lab", .55, .5, V((o.x + 2.9, y + .02, 1.6)), "+y")
            seats = []
            for gx, gy, bw in ((-.1, 1.5, 2.6), (.3, -.1, 2.6), (-3.2, 1.5, 2.0), (3.2, 1.5, 2.0), (-3.0, -1.9, 2.0), (3.0, -1.9, 2.0)):
                bench(f"bn{gx}{gy}", o + V((gx, gy, 0)), bw)
                for dx_ in ((-.85, 0, .85) if bw > 2.2 else (-.5, .5)): seats += [(o + V((gx + dx_, gy - .78, 0)), 0.0), (o + V((gx + dx_, gy + .78, 0)), math.pi)]
            fr = [k_ for k_ in range(len(seats)) if seats[k_][1] == 0.0 and abs(seats[k_][0].x - o.x) < 1.5]
            fr = sorted(fr, key=lambda k_: (-seats[k_][0].y, abs(seats[k_][0].x - o.x)))
            chosen = sorted(fr[:len(who)], key=lambda k_: (-seats[k_][0].y, seats[k_][0].x))
            for nm, k_ in zip(who, chosen): place_player(nm, seats[k_][0], seats[k_][1], sc, "exp", desk=False)
            for k_, (sp, th) in enumerate(seats):
                if k_ not in chosen and not (th != 0 and abs(sp.x - o.x) < 1.6) and not (abs(sp.x - o.x) < 1.6 and sp.y > o.y + .5 and th == 0): mob(sp, th, sc * .95, "sit", desk=False)
            s["targets"] = [seats[k_][0] for k_ in chosen]
            mob(o + V((-1.8, d / 2 - 1.0, 0)), math.radians(180), 1.0, "stand")
        elif key == "e4":         # 校庭のすみ: 草むら・花壇・フェンス・飼育小屋・百葉箱・木。虫取りあみ
            panel("grass_g", 60, 60, o + V((0, 0, .001)), "up", imat("grass", (20, 20), .9))
            for j in range(60):
                p_ = o + V((rnd.uniform(-6, 6), rnd.uniform(-5, 4), 0)); fsphere(f"flw{j}", .06, p_ + V((0, 0, .22)), M(f"flw{j % 4}", ["#FF7AA2", "#FFE14D", "#FFFFFF", "#B48CFF"][j % 4], .5))
                flimb(f"stm{j}", (p_.x, p_.y, 0), (p_.x, p_.y, .2), .008, M("stem", "#3E8E3E", .7))
            for j in range(50): fsphere(f"tuft{j}", .14, o + V((rnd.uniform(-7, 7), rnd.uniform(-5, 5), .03)), M("tuft", "#5E9E4C", .9), (1.3, 1.3, .5))
            fm = M("fence", "#3D7A5A", .5)
            for j in range(31): flimb(f"fp{j}", o + V((-9 + j * .6, 5.0, 0)), o + V((-9 + j * .6, 5.0, 1.8)), .02, fm)
            for zz in (.6, 1.2, 1.8): flimb(f"fh{zz}", o + V((-9, 5.0, zz)), o + V((9, 5.0, zz)), .015, fm)
            hut = o + V((-4.6, 3.9, 0)); cube("hut", (2.2, 1.4, 1.8), hut + V((0, 0, .9)), M("hutw", "#E9DCC0", .7), 0); cube("hutr", (2.5, 1.7, .1), hut + V((0, 0, 1.85)), M("hutr", "#4A7FA8", .6), 0, (math.radians(6), 0, 0))
            for j in range(10): flimb(f"hutm{j}", hut + V((-.9 + j * .2, -.72, .3)), hut + V((-.9 + j * .2, -.72, 1.6)), .008, METAL)
            hy = o + V((4.6, 3.7, 0)); cube("hyaku", (.7, .6, .8), hy + V((0, 0, 1.4)), WHITE, 0); cube("hyakur", (.8, .7, .06), hy + V((0, 0, 1.83)), WHITE, 0)
            for sx in (-1, 1):
                for sy in (-1, 1): flimb(f"hyl{sx}{sy}", hy + V((sx * .3, sy * .25, 0)), hy + V((sx * .3, sy * .25, 1.0)), .03, WHITE)
            for j in range(5): cube(f"brick{j}", (1.2, .2, .25), o + V((-2.6 + j * 1.25, 1.5, .125)), M("brick", "#B5553C", .8), 0)
            for j in range(12): fsphere(f"tulip{j}", .07, o + V((-3.0 + j * .5, 1.5, .45)), M(f"tul{j % 3}", ["#FF4D6D", "#FFD23F", "#FFFFFF"][j % 3], .5), (1, 1, 1.3)); flimb(f"tuls{j}", o + V((-3.0 + j * .5, 1.5, .27)), o + V((-3.0 + j * .5, 1.5, .4)), .01, M("stem", "#3E8E3E", .7))
            for j in range(6): tree(f"yt{j}", o + V((-8 + j * 3.2, 6.8 + (j % 2), 0)), 1.0)
            spots = [o + V((x, y_, 0)) for x, y_ in ((-.95, .15), (-.32, .45), (.32, .4), (.95, .1))]
            for j, (nm, sp) in enumerate(zip(who, spots)): place_player(nm, sp, math.radians(180 + (-18 + 12 * j)), sc, "net", desk=False, chair=False, stand=True)
            for j in range(10): mob(o + V((-3.6 + j * .8 + rnd.uniform(-.2, .2), 1.6 + (j % 3) * .7, 0)), math.radians(180 + rnd.uniform(-60, 60)), .72, "stand")      # 友だちは選手のうしろ（カメラの前をふさがない）
            for j in range(4): fsphere(f"btf{j}", .05, o + V((-1.2 + j * .9, 1.6, 1.2 + .2 * j)), M(f"btf{j % 3}", ["#FFD23F", "#FFFFFF", "#FF9F1C"][j % 3], .4, .4), (2.2, .4, 1))
            building("bge4", o + V((0, 18, 0)), 30, 8, 3, "#FFF7E6", "#C0624A", fac="fa_elem")
            s["targets"] = spots[:len(who)]
        elif key == "e3":         # 昼休みの校庭: おにごっこ。こちらへ走ってくる2人を、うしろ向きに下がりながら映す。うしろに校舎・遊具
            panel("field_s", 80, 80, o + V((0, 0, .001)), "up", imat("soil", (24, 24), .95))
            building("bgschool", o + V((0, 22, 0)), 34, 8, 3, "#FFF7E6", "#C0624A", fac="fa_elem")
            for j in range(4): cube(f"line5{j}", (.12, 30, .01), o + V((-6 + j * 4, 2, .006)), M("line5", "#FFFFFF", .6), 0)
            jg = o + V((-5, 12, 0))      # ジャングルジム
            for a_ in range(4):
                for b_ in range(4):
                    flimb(f"jgv{a_}{b_}", jg + V((a_ * .6, b_ * .6, 0)), jg + V((a_ * .6, b_ * .6, 1.8)), .025, M("jg", "#E8463A", .4))
                    for c_ in range(3): flimb(f"jgh{a_}{b_}{c_}", jg + V((0, b_ * .6, .6 + c_ * .6)), jg + V((1.8, b_ * .6, .6 + c_ * .6)), .022, M("jg2", "#F2C230", .4))
            for j in range(4): flimb(f"tetsu{j}", o + V((3 + j * 1.2, 11, 0)), o + V((3 + j * 1.2, 11, 1.0 + j * .15)), .04, M("tetsup", "#3F7FC0", .4))
            for j in range(3): flimb(f"tetsub{j}", o + V((3 + j * 1.2, 11, 1.0 + j * .15)), o + V((4.2 + j * 1.2, 11, 1.0 + j * .15)), .02, METAL)
            sl = o + V((8, 14, 0)); cube("slide", (.6, 3.4, .05), sl + V((0, 0, .9)), M("slidem", "#4ABEDF", .3), 0, (math.radians(-28), 0, 0)); cube("slidet", (1.0, 1.0, .1), sl + V((0, 1.9, 1.7)), M("slidet", "#F2C230", .4), 0)
            for sx in (-1, 1): flimb(f"slleg{sx}", sl + V((sx * .45, 2.3, 0)), sl + V((sx * .45, 2.3, 1.7)), .04, METAL)
            gl = o + V((-9, 6, 0))
            for sx in (-1, 1): flimb(f"goalp{sx}", gl + V((sx * 1.6, 0, 0)), gl + V((sx * 1.6, 0, 2.0)), .05, WHITE)
            flimb("goalb", gl + V((-1.6, 0, 2.0)), gl + V((1.6, 0, 2.0)), .05, WHITE)
            for j in range(8): tree(f"ft{j}", o + V((-16 + j * 4.6, 18, 0)), 1.1, "#5DA552")
            RUN0["o"] = o
            for j, nm in enumerate(who):
                place_player(nm, o, 0, sc, "run", desk=False, chair=False, stand=True, path=chase_path(o + V((-.42 + .84 * j, 4.5 + .25 * j, 0)), j, amp=.12))
            mob(o, 0, .74, "stand", path=chase_path(o + V((.9, 6.0, 0)), 5, oni=True))     # おに（後ろから追いかける）
            for j in range(16):
                p0 = o + V((rnd.choice((-1, 1)) * rnd.uniform(1.4, 6), rnd.uniform(4, 14), 0))
                mob(o, 0, .72, "stand", path=chase_path(p0, j + 7, sp_=rnd.uniform(.6, 1.6)))
            s["targets"] = [o + V((0, 4.5, 0))]
            s["dyn"] = True
        elif key == "j1":         # 休み時間: 机をくっつけて談笑する2人。まわりに立ってしゃべるモブのかたまり
            seats = classroom(s, o, "j", "bb_j1", "goal_j", 3, ["notice_bukatsu", "notice_hoken", "notice_kondate"])
            ymax = max(p_.y for p_ in seats); cxs = sorted([p_ for p_ in seats if abs(p_.y - ymax) < .01], key=lambda p_: p_.x)
            c0 = (cxs[2] + cxs[3]) / 2
            for j, nm in enumerate(who): place_player(nm, c0 + V(((j - .5) * 1.0, 0, 0)), math.radians(-22 if j == 0 else 22), sc, "talk")
            for p_ in seats:
                if abs(p_.y - ymax) < .01 and abs(p_.x - c0.x) < 1.0: continue
                if rnd.random() < .45: mob(p_, 0, sc * .95, "sit")
                elif rnd.random() < .5: school_desk(f"ed{key}{p_.x:.1f}{p_.y:.1f}", None, p_ + V((0, .40 * sc, 0))).scale = (sc, sc, sc)
            mob(c0 + V((0, -.85, 0)), 0, .9, "stand")     # 2人のうしろで話に入る友だち
            for g_ in range(3):
                gc = o + V((rnd.uniform(-2.6, 2.6), rnd.uniform(-3.2, -.8), 0))
                for j in range(3): a_ = j * 2.1 + g_; mob(gc + V((.5 * math.cos(a_), .5 * math.sin(a_), 0)), a_ + math.pi / 2, .9, "stand")
            s["targets"] = [c0]
        elif key == "j2":         # 図書室: 壁いっぱいの本棚・大きな机・カウンター・「しずかに」・地球儀・新聞
            w, d = 9, 8; room(key, o, w, d, 3.0, s["wall"], cur="#D9C8A8")
            y = o.y - d / 2 + .06
            for j in range(4): shelf_books(f"bs{j}", V((o.x - 3.3 + j * 2.2, y + .2, 0)), 2.1, 2.3, "+y")
            for j in range(3): shelf_books(f"bsr{j}", V((o.x + w / 2 - .2, o.y - 2.4 + j * 2.2, 0)), 2.1, 2.3, "-x")
            poster(f"quiet_{key}", "notice_quiet", .6, .43, V((o.x, y + .02, 2.6)), "+y")
            plate(key, o.x + w / 2 - .4, o.y + d / 2 - .9, 2.5, 4, "-x")
            cube("counter", (2.2, .7, 1.0), V((o.x + 2.6, o.y + 2.6, .5)), WOOD, 0); panel("tosho", .5, .5, V((o.x + 2.6, o.y + 2.24, .65)), "-y", imat("notice_tosho", (1, 1), .7))
            mob(o + V((2.6, 3.1, 0)), math.radians(180), 1.0, "sit", desk=False)
            fsphere("globe", .22, V((o.x - 3.4, o.y + 2.6, 1.2)), M("globe", "#3D8BD3", .3)); flimb("globes", V((o.x - 3.4, o.y + 2.6, 0)), V((o.x - 3.4, o.y + 2.6, .98)), .03, WOODD)
            for tx_, ty_ in ((-1.6, .9), (1.6, .9), (-1.6, -1.4), (1.6, -1.4)):
                cube(f"rt{tx_}{ty_}", (2.4, 1.1, .05), o + V((tx_, ty_, TOP - .025)), WOOD, 0)
                for sx in (-1, 1): cube(f"rtl{tx_}{ty_}{sx}", (.06, 1.0, TOP - .05), o + V((tx_ + sx * 1.1, ty_, (TOP - .05) / 2)), WOODD, 0)
                for j in range(3): cube(f"rtb{tx_}{ty_}{j}", (.24, .32, .03), o + V((tx_ - .8 + j * .8, ty_ + .1 * (j % 2), TOP + .015)), M(f"rtbk{j}", ["#B23A48", "#2E5E8C", "#3D7A4C"][j], .6), 0, (0, 0, j * .3))
            seats = [(o + V((-1.6 + dx_, .9 - .78, 0)), 0.0) for dx_ in (-.6, .6)] + [(o + V((1.6 + dx_, .9 - .78, 0)), 0.0) for dx_ in (-.6, .6)] + [(o + V((tx_ + dx_, -1.4 - .78, 0)), 0.0) for tx_ in (-1.6, 1.6) for dx_ in (-.6, .6)]
            for nm, (sp, th) in zip(who, seats[:len(who)]): place_player(nm, sp + V((.6, 0, 0)), th, sc, "read", desk=False)
            ex = []
            for dx_ in (-.08, 1.28): mp = seats[0][0] + V((dx_, 0, 0)); mob(mp, 0, sc * .95, "sit", desk=False); ex.append(mp + V((0, 0, 1.18 * sc)))
            s["extra"] = ex
            for sp, th in seats[2:]: mob(sp, th, sc * .95, "sit", desk=False) if rnd.random() < .85 else None
            for j in range(4): mob(o + V((-3.4 + j * 2.2, -3.2, 0)), math.pi + rnd.uniform(-.4, .4), .92, "stand")      # 本棚の前で本をさがす人
            s["targets"] = [seats[0][0] + V((.6, 0, 0))]
        elif key == "u":          # 大講義室: 段になった長い机・スクリーン（スライド）・教壇とマイク・横の窓
            w, d = 12, 11; room(key, o, w, d, 5.0, s["wall"], "floor_tile", 1.2, nwin=4, cur="#CFC6B4", lights=False)
            for j in range(3): lamp(key, o + V((0, -3 + j * 3, 4.8)), 260, 4)
            LM = M("fluor", "#FFFFFF", .3, 5.0)
            for i in range(3):
                for j in range(3): cube(f"dl_{key}{i}{j}", (.6, .6, .03), o + V(((i - 1) * 3.5, (j - 1) * 3.2, 4.97)), LM, 0)
            panel("scr", 4.6, 2.6, o + V((0, d / 2 - .08, 2.9)), "-y", imat("scr_u", (1, 1), .4, .9))
            cube("podium", (1.0, .6, 1.1), o + V((-2.8, d / 2 - 1.4, .55)), WOODD, 0); flimb("mic", o + V((-2.6, d / 2 - 1.55, 1.1)), o + V((-2.5, d / 2 - 1.75, 1.35)), .01, METAL)
            seats = []
            for r in range(6):
                z = r * .36; yy = 1.6 - r * 1.25
                if r: cube(f"step{r}", (w - .3, 1.25, z), o + V((0, yy, z / 2)), M("stepc", "#B9A88E", .7), 0)
                cube(f"ltab{r}", (w - 1.4, .5, .04), o + V((0, yy + .42, z + TOP - .02)), M("ltab", "#C9A97E", .5), 0)
                cube(f"ltabf{r}", (w - 1.4, .03, .5), o + V((0, yy + .66, z + TOP - .27)), M("ltabf", "#9C7F5E", .6), 0)
                for c in range(12): seats.append(o + V(((c - 5.5) * .82 + (.41 if r % 2 else 0), yy, z)))
            ord_ = sorted(range(len(seats)), key=lambda k_: (k_ // 12 > 1, abs(seats[k_].x - o.x - (.4 if k_ // 12 == 0 else 0)) - (k_ // 12) * .01))
            chosen = sorted(ord_[:len(who)], key=lambda k_: (k_ // 12, seats[k_].x))
            for nm, k_ in zip(who, chosen): place_player(nm, seats[k_], 0, sc, "lecture", desk=False)
            for k_, sp in enumerate(seats):
                if k_ not in chosen and rnd.random() < .88: mob(sp, 0, .97, "sit", desk=False)
            s["targets"] = [seats[k_] for k_ in chosen]
            mob(o + V((-1.8, d / 2 - 1.3, 0)), math.radians(180), 1.0, "stand")
        elif key == "g":          # 研究室: 机とモニター（横に置いて顔は見える）・本棚・ホワイトボード・ブラインド・コーヒー・段ボール
            w, d = 8, 7; room(key, o, w, d, 3.0, s["wall"], "floor_tile", 1.2, cur="#C9D2D8", wains="#AEB8BE")
            y = o.y - d / 2 + .06
            panel("wbg", 2.8, 1.1, V((o.x - 1.2, y + .03, 1.6)), "+y", imat("wb_g", (1, 1), .35)); cube("wbgf", (2.9, .03, 1.2), V((o.x - 1.2, y + .015, 1.6)), METAL, 0)
            shelf_books("bsg", V((o.x + 2.3, y + .2, 0)), 2.0, 2.2, "+y", "books_lab")
            poster("semi", "notice_seminar", .44, .4, V((o.x + .6, y + .02, 1.7)), "+y")
            for j in range(3): cube(f"box{j}", (.5, .4, .35), V((o.x - 3.2, y + .5 + j * .0, .175 + j * .35)), M("cardboard", "#C49A63", .8), 0)
            cube("cofft", (.6, .4, .9), V((o.x + w / 2 - .4, o.y + 2.5, .45)), WHITE, 0); cube("coffm", (.25, .25, .35), V((o.x + w / 2 - .4, o.y + 2.5, 1.07)), M("coffm", "#2B2B2B", .4), 0)
            fsphere("bigplant", .4, V((o.x - 3.4, o.y + 2.7, 1.1)), M("leafs", "#4E8F45", .8), (1, 1, 1.4)); flimb("bigpot", V((o.x - 3.4, o.y + 2.7, 0)), V((o.x - 3.4, o.y + 2.7, .5)), .2, M("pot", "#B5653A", .7))
            seats = [o + V((x + (.7 if yy < 0 else 0), yy, 0)) for yy in (1.0, -.6) for x in (-2.1, -.7, .7, 2.1)]
            for k_, sp in enumerate(seats):
                cube(f"gdesk{k_}", (1.2, .7, .04), sp + V((0, .55, TOP - .02)), M("gdesk", "#E6E2DA", .5), 0)
                for sx in (-1, 1): cube(f"gdl{k_}{sx}", (.04, .65, TOP - .04), sp + V((sx * .56, .55, (TOP - .04) / 2)), METAL, 0)
                sg = 1 if sp.x >= o.x + .3 else -1      # モニターは外がわ（うしろの人の顔をかくさない）
                monitor(f"mon{k_}", sp + V((.58 * sg, .7, TOP)), math.radians(180 + 20 * sg), "scr_u" if k_ % 2 else "wb_g")
                for j in range(2): cube(f"paper{k_}{j}", (.21, .29, .01), sp + V((-.3 + j * .05, .45, TOP + .005 + j * .01)), PAPER, 0, (0, 0, j * .3))
            pick = [1, 2, 5, 6][:len(who)] if len(who) >= 3 else [1, 2][:len(who)]
            for nm, k_ in zip(who, pick): place_player(nm, seats[k_], 0, sc, "lab", desk=False)
            for k_, sp in enumerate(seats):
                if k_ not in pick: mob(sp, 0, .97, "sit", desk=False)
            s["targets"] = [seats[k_] for k_ in pick]
            mob(o + V((-2.0, d / 2 - .9, 0)), math.radians(180), 1.0, "stand")
        else:                     # 教室（2年1組の国語・3年A組・高1・高2）
            kind = "e" if key == "e2" else "j" if key == "j3" else "h"
            bb = {"e2": "bb_e2", "j3": "bb_j3", "h1": "bb_h1", "h2": "bb_h2"}[key]
            seats = classroom(s, o, kind, bb, "goal_e" if kind == "e" else "goal_j", {"e2": 6, "j3": 7, "h1": 8, "h2": 8}[key],
                              ["notice_kondate", "notice_hoken", "notice_tosho"] if kind == "e" else ["notice_bukatsu", "notice_hoken", "notice_tosho"])
            if key == "h2":
                ymax = max(p_.y for p_ in seats); c0 = min((p_ for p_ in seats if abs(p_.y - ymax) < .01), key=lambda p_: abs(p_.x - o.x))
                place_player(who[0], c0, 0, sc, "eat"); s["targets"] = [c0]; ex = []
                for sx in (-1, 1):      # よこの2人（机を横に向けてくっつける）
                    mp = c0 + V((sx * .86 * sc, .38 * sc, 0)); mob(mp, math.radians(90 * sx), sc * .95, "sit"); ex.append(mp + V((0, 0, 1.18 * sc)))
                    cube(f"mbento{sx}", (.26, .18, .05), mp + V((-sx * .38 * sc, 0, TOP * sc + .03)), M("bento2", "#8C5A3C", .5), 0)
                for p_ in seats:
                    if (p_ - c0).length < 1.3: continue
                    if rnd.random() < .7: mob(p_, 0, sc * .95, "sit")
                    else: school_desk(f"ed{key}{p_.x:.1f}{p_.y:.1f}", None, p_ + V((0, .40 * sc, 0))).scale = (sc, sc, sc)
                for g_ in range(2):      # 机を寄せて食べるかたまり・立ち話
                    gc = o + V((rnd.uniform(-2.4, 2.4), rnd.uniform(-3.0, -1.0), 0))
                    for j in range(3): a_ = j * 2.1 + g_; mob(gc + V((.5 * math.cos(a_), .5 * math.sin(a_), 0)), a_ + math.pi / 2, .92, "stand")
                s["extra"] = ex
            else: fill(s, seats, [n for n in who if n not in SECRET], sc, s["act"])
            if key == "h1" and SECRET:      # 転校生は黒板の前に立つ
                sp = o + V((.9, 4.2 - 1.05, 0)); place_player(SECRET[0], sp, math.radians(180), sc, "transfer", desk=False, chair=False, stand=True)
                s["secret"] = sp; mob(o + V((-.3, 3.2, 0)), math.radians(180), 1.0, "stand")
            if key in ("e2", "j3"): mob(o + V((-3.1, 3.5, 0)), math.radians(150), 1.0, "stand")      # 先生（窓ぎわの前。カメラの前をふさがない）
            for nm in who:
                if nm in PEOPLE and PEOPLE[nm]["act"] in ("read", "study", "write", "sleep"): pass

RUN0 = {"o": None, "t0": 0.0}
def chase_path(p0, j, oni=False, sp_=1.0, amp=.35):
    """おにごっこ: カメラ（-Y）へ向かって走る。左右にゆれる。t0（場面の始まり）から"""
    def f(t):
        u = t - RUN0["t0"]; v = 1.5 * sp_
        x = p0.x + amp * math.sin(u * 2.2 + j) + (.15 * math.sin(u * 5) if oni else 0)
        p = V((x, p0.y - v * u, 0)); dx = amp * 2.2 * math.cos(u * 2.2 + j)
        return p, math.atan2(dx, v) + math.pi
    return f

# ---------------- 町（外観）: 産院・保育園・小中学校・高校・大学。家・道・電柱・車 ----------------
TOWN = {}
def building(name, c, w, d, floors, col, roofc="#8A9BA3", fh=3.4, winc="#BFE3F2", fac=None, side="fa_side"):
    """箱の建物。正面（-Y）に窓の列の絵・横にも窓の絵。屋上のふち・手すり。c は地面の中心"""
    h = floors * fh; cube(name, (w, d, h), c + V((0, 0, h / 2)), M(name + "m", col, .8), 0)
    cube(name + "r", (w + .3, d + .3, .35), c + V((0, 0, h + .17)), M(name + "rm", roofc, .7), 0)
    if fac:
        panel(name + "fa", w, h, c + V((0, -d / 2 - .02, h / 2)), "-y", imat(fac, (1, 1), .7))
        panel(name + "fb", w, h, c + V((0, d / 2 + .02, h / 2)), "+y", imat(fac, (1, 1), .7))
        for sx in (-1, 1): panel(name + f"fs{sx}", d, h, c + V((sx * (w / 2 + .02), 0, h / 2)), "+x" if sx > 0 else "-x", imat(side, (max(1, round(d / 10)), 1), .7))
    else:
        gm = M(name + "w", winc, .15, .35)
        for f in range(floors):
            n = max(2, int(w / 2.2))
            for k in range(n): cube(f"{name}w{f}_{k}", (w / n * .55, .06, fh * .45), c + V((-w / 2 + (k + .5) * w / n, -d / 2 - .03, f * fh + fh * .55)), gm, 0)
    for k in range(int(w / 1.2)): flimb(f"{name}rail{k}", c + V((-w / 2 + .3 + k * 1.2, -d / 2 + .2, h + .35)), c + V((-w / 2 + .3 + k * 1.2, -d / 2 + .2, h + 1.3)), .03, M("rail", "#D8DCDE", .4))
    flimb(name + "railt", c + V((-w / 2 + .2, -d / 2 + .2, h + 1.3)), c + V((w / 2 - .2, -d / 2 + .2, h + 1.3)), .04, M("rail", "#D8DCDE", .4))
    cube(name + "can", (4, 1.8, .2), c + V((0, -d / 2 - .9, 2.9)), M("canopy", "#E7E3DA", .6), 0)
    return h
def house(name, p, rot, col, roofc, w=7, d=6, h=5.6):
    e = bpy.data.objects.new(name, None); add(e); e.location = p; e.rotation_euler = (0, 0, rot)
    cube(name + "b", (w, d, h), V((0, 0, h / 2)), M("hs" + col, col, .8), 0, parent=e)
    r = _obj(name + "r", _mesh("prism", M("rf" + roofc, roofc, .7)), e); r.location = (0, 0, h); r.scale = (w + .8, d + .6, 2.2); r.rotation_euler = (0, 0, math.pi / 2) if d > w else (0, 0, 0)
    gm = M("hwin", "#B9D9EA", .15, .3)
    for f in range(2):
        for k in (-1, 1): cube(name + f"w{f}{k}", (1.2, .05, 1.0), V((k * w / 4, -d / 2 - .03, 1.3 + f * 2.6)), gm, 0, parent=e)
    cube(name + "dr", (1.0, .05, 2.0), V((0, -d / 2 - .03, 1.0)), M("hdoor", "#7A5A3A", .6), 0, parent=e)
def pole(name, p, h=9):
    flimb(name, p, p + V((0, 0, h)), .13, M("polec", "#9A9690", .7)); cube(name + "x", (1.6, .12, .12), p + V((0, 0, h - .6)), M("polec", "#9A9690", .7), 0)
def car(name, p, rot, col):
    e = bpy.data.objects.new(name, None); add(e); e.location = p; e.rotation_euler = (0, 0, rot)
    cube(name + "b", (1.8, 4.2, .8), V((0, 0, .65)), M("car" + col, col, .25, 0), 0, parent=e)
    cube(name + "c", (1.6, 2.2, .6), V((0, -.2, 1.35)), M("carw", "#2E3C48", .1), 0, parent=e)
    for sx in (-1, 1):
        for sy in (-1, 1): flimb(name + f"t{sx}{sy}", V((sx * .92, sy * 1.3, .35)), V((sx * .72, sy * 1.3, .35)), .34, M("tire", "#1A1A1A", .8), e)
def gate(name, c, sign_k, w=6):
    for sx in (-1, 1): cube(name + f"g{sx}", (.8, .8, 2.2), c + V((sx * w / 2, 0, 1.1)), M("gatec", "#C8C2B4", .8), 0)
    panel(name + "s", 2.4, .43, c + V((-w / 2 - .42, -.42, 1.5)), "-y", imat(f"sign{sign_k}", (1, 1), .6))
def fence(name, a, b, h=1.6):
    n = int((b - a).length / 2.5) + 1; fm = M("fencet", "#4F7F67", .5)
    for j in range(n + 1): flimb(name + f"p{j}", a.lerp(b, j / n), a.lerp(b, j / n) + V((0, 0, h)), .05, fm)
    for zz in (.3, h): flimb(name + f"h{zz}", a + V((0, 0, zz)), b + V((0, 0, zz)), .03, fm)
def build_town():
    panel("ground", 700, 700, V((0, 0, -.01)), "up", imat("grass", (140, 140), .9))
    am = imat("asphalt", (60, 1), .85); lm = M("lane", "#F4F4F0", .6)
    for y in (-34,): panel(f"road{y}", 420, 9, V((40, y, .0)), "up", am)
    for j in range(80): cube(f"lane{j}", (3, .15, .01), V((-160 + j * 5.2, -34, .01)), lm, 0)
    for x in (-78, -30, 46, 110):
        panel(f"roadv{x}", 8, 140, V((x, 30, .0)), "up", imat("asphalt", (1, 20), .85))
        for j in range(10): cube(f"zebra{x}{j}", (.5, 3.2, .01), V((x - 3.2 + j * .72, -28.6, .01)), lm, 0)
    for j in range(36): pole(f"pole{j}", V((-170 + j * 12, -39, 0)))
    for j in range(35): flimb(f"wire{j}", V((-170 + j * 12, -39, 8.4)), V((-158 + j * 12, -39, 8.4)), .02, M("wire", "#333333", .7))
    for j, (x, c_) in enumerate(((-120, "#C0392B"), (-60, "#2E86C1"), (5, "#F4F4F4"), (70, "#2B2B2B"), (130, "#E6B422"), (-10, "#7DCEA0"))): car(f"car{j}", V((x, -32 if j % 2 else -36, 0)), math.pi / 2, c_)
    hc = [("#F3EEE4", "#8C3B2F"), ("#E9E1D3", "#3F566E"), ("#F6F1E7", "#5B5B5B"), ("#EADCC8", "#6E4A35"), ("#DDE4E8", "#2F4F6F")]
    # 2026-12-17 ユーザーの指摘: 町の密集度が低い・謎の空間がある → 家の列をふやしてすきまをつめる。大通りぞいに店・マンション・街路樹・自販機
    k = 0
    def free(x, y):      # 施設・道の上には建てない
        if abs(y + 34) < 8: return False
        for xv in (-78, -30, 46, 110):
            if abs(x - xv) < 7.5 and y > -30: return False
        if -116 < x < -46 and -31 < y < 14: return False          # 産院・保育園（前の駐車場・園庭も）
        if -176 < x < -140 and 42 < y < 100: return False          # 公園と神社
        if 30 < x < 50 and -86 < y < -70: return False             # 給水塔
        if -30 < x < 38 and -32 < y < 32: return False             # 小中学校
        if 30 < x < 96 and 14 < y < 66: return False               # 高校の丘
        if 96 < x < 205 and -36 < y < 46: return False             # 大学
        return True
    for gx in range(-176, 236, 10):
        for gy in list(range(-48, -110, -11)) + list(range(42, 130, 11)) + list(range(-20, 40, 11)):
            x_ = gx + rnd.uniform(-1.2, 1.2)
            if not free(x_, gy) or rnd.random() > .93: continue
            if rnd.random() < .1: building(f"apt{k}", V((x_, gy, 0)), 9, 8, rnd.choice((3, 4, 5)), rnd.choice(("#EDE7DC", "#D9DEE2", "#F1E6D2")), "#8A9BA3", 2.9); k += 1; continue
            house(f"hs{k}", V((x_, gy, 0)), 0 if gy < -34 or gy > 40 else math.pi, *hc[k % 5], w=rnd.choice((6.5, 7, 7.5)), d=6, h=rnd.choice((5.2, 5.6, 6.0))); k += 1
    AW = ["#C0392B", "#2E86C1", "#27AE60", "#E67E22", "#8E44AD", "#D4AC0D"]
    for j, gx in enumerate(range(-172, 232, 8)):      # 大通りの南がわの店（ひさし・看板）
        if abs(gx + 30) < 6 or abs(gx - 46) < 6: continue
        e = V((gx, -43.5, 0)); cube(f"shop{j}", (7.4, 6, 6.2), e + V((0, 0, 3.1)), M("shopw" + str(j % 3), ["#F2EBDD", "#E6E0D4", "#EFE2CF"][j % 3], .8), 0)
        cube(f"shopg{j}", (6.2, .05, 2.2), e + V((0, 3.03, 1.3)), M("shopglass", "#9FC6D8", .1, .25), 0)
        cube(f"awn{j}", (7.0, 1.2, .08), e + V((0, 3.5, 2.75)), M("awn" + str(j % 6), AW[j % 6], .6), 0, (math.radians(-18), 0, 0))
        cube(f"kanban{j}", (4.5, .1, .9), e + V((0, 3.06, 4.6)), M("kanb" + str((j + 2) % 6), AW[(j + 2) % 6], .5), 0)
        if j % 3 == 0: cube(f"vend{j}", (.9, .7, 1.8), e + V((3.2, 3.6, .9)), M("vendm" + str(j % 2), ["#D93B3B", "#2D6FB7"][j % 2], .4), 0)
    for j in range(66):      # 街路樹（道の両がわ）
        x_ = -172 + j * 6.2
        for y_ in (-29.2, -39.0):
            if abs(x_ + 30) < 5 or abs(x_ - 46) < 5 or abs(x_ + 78) < 5 or abs(x_ - 110) < 5: continue
            if (j + (y_ < -30)) % 2: tree(f"st{j}{int(y_)}", V((x_, y_, 0)), .55, "#5E9E4C")
    for j in range(14): car(f"carx{j}", V((-150 + j * 27 + rnd.uniform(-3, 3), -32 if j % 2 else -36, 0)), math.pi / 2, ["#F4F4F4", "#2B2B2B", "#C0392B", "#7F8C8D", "#2E86C1", "#E6B422"][j % 6])
    for j in range(80):      # 町のうしろの林（空の下が空き地に見えないように）
        tree(f"fr{j}", V((-180 + (j % 40) * 11 + rnd.uniform(-3, 3), 140 + (j // 40) * 12 + rnd.uniform(-3, 3), 0)), rnd.uniform(1.4, 2.0), ["#4E8F45", "#5DA552", "#3F7F3A"][j % 3])
    c = V((-95, 0, 0)); TOWN["産院"] = (c, building("clinic", c, 16, 10, 3, "#F6F3EE", "#C9D6DC", fac="fa_clinic"))
    panel("clinic_sign", 6, 1.07, c + V((0, -5.3, 8.6)), "-y", imat("sign4", (1, 1), .5, .3))
    panel("clinic_park", 16, 8, c + V((0, -10, .01)), "up", imat("asphalt", (4, 2), .85))
    for j in range(5): cube(f"pk{j}", (.12, 4.6, .01), c + V((-6 + j * 3, -10, .02)), lm, 0)
    car("ccar", c + V((-4.5, -10, 0)), 0, "#E8E8E8")
    c = V((-62, 0, 0)); TOWN["保育園"] = (c, building("hoiku", c, 16, 9, 1, "#FFE3A3", "#F08A5D", 3.6, fac="fa_hoiku"))
    panel("hoiku_yard", 16, 10, c + V((0, -10, .01)), "up", imat("soil", (4, 3), .9))
    fence("hfence", c + V((-8, -15, 0)), c + V((8, -15, 0)), 1.2); gate("hgate", c + V((0, -15, 0)), 5, 4)
    cube("hslide", (.6, 3.0, .05), c + V((-4, -10, .9)), M("slidem", "#4ABEDF", .3), 0, (math.radians(-28), 0, 0)); cube("hsand", (3, 3, .2), c + V((4, -10, .1)), M("sandb", "#E9D5A6", .9), 0)
    for j, x in enumerate((-1, 1)): fsphere(f"hball{j}", .35, c + V((x, -9, .35)), M(f"hb{j}", ["#FF6B6B", "#4ECDC4"][j], .4))
    for j in range(10): mob(c + V((rnd.uniform(-6, 6), rnd.uniform(-13, -6), 0)), rnd.uniform(0, 6.28), .5, "stand")
    c = V((0, 0, 0)); TOWN["小学校"] = (c + V((-14, 6, 0)), building("elem", c + V((-14, 6, 0)), 26, 9, 3, "#FFF7E6", "#C0624A", fac="fa_elem"))
    TOWN["中学校"] = (c + V((16, 6, 0)), building("junior", c + V((16, 6, 0)), 24, 9, 3, "#E8EEF4", "#56708A", fac="fa_junior"))
    panel("field", 54, 28, c + V((1, -14, .01)), "up", imat("soil", (12, 6), .95))
    for j in range(2):
        a_ = c + V((1, -14, .02))
        for s_ in range(48): t_ = s_ / 48 * 6.283; cube(f"trk{j}{s_}", (.15, 1.6, .01), a_ + V(((16 + j * 1.6) * math.cos(t_), (8 + j * 1.6) * math.sin(t_), 0)), lm, 0, (0, 0, t_))
    gym = c + V((1, 22, 0)); cube("gym", (20, 14, 7), gym + V((0, 0, 3.5)), M("gymm", "#D9D4C8", .8), 0)
    gr = _obj("gymr", _mesh("cyl", M("gymr", "#5A7A8C", .6)), None); gr.location = gym + V((0, 0, 7)); gr.scale = (7.4, 3, 20.4); gr.rotation_euler = (0, math.pi / 2, 0)
    panel("pool", 12, 6, c + V((34, -2, .05)), "up", M("poolw", "#5CC3E8", .1, .3)); cube("poolf", (13, 7, .1), c + V((34, -2, .0)), WHITE, 0)
    fence("efence", c + V((-27, -29, 0)), c + V((29, -29, 0))); gate("egate", c + V((-10, -29, 0)), 0); gate("jgate", c + V((14, -29, 0)), 1)
    for k in range(10): tree(f"et{k}", c + V((-26 + k * 5.8, -27, 0)), .9, "#6BAF5B")
    for j in range(2): flimb(f"goal{j}", c + V((-18 + j * 38, -14, 0)), c + V((-18 + j * 38, -14, 2.2)), .08, WHITE)
    for j in range(36): mob(c + V((rnd.uniform(-22, 24), rnd.uniform(-24, -4), 0)), rnd.uniform(0, 6.28), .72, "stand")      # 校庭であそぶ子
    for j in range(8): cube(f"bike{j}", (.5, 1.7, 1.0), c + V((-24 + j * .7, 0, .5)), M("bike" + str(j % 3), ["#C0392B", "#2E86C1", "#7F8C8D"][j % 3], .5), 0)
    c = V((62, 40, 4)); fsphere("hill", 24, V((62, 40, -15)), M("hillm", "#86BB70", .9), (1.4, 1.1, .8))
    TOWN["高校"] = (c, building("high", c, 28, 10, 4, "#EDE6F2", "#6E5A8A", fac="fa_high")); cube("clock", (4, 4, 6), c + V((0, 0, 16.6)), M("clockm", "#EDE6F2", .8), 0)
    flimb("clockface", c + V((0, -2.0, 18)), c + V((0, -2.1, 18)), 1.3, WHITE); cube("clockh", (.15, .05, .9), c + V((.2, -2.15, 18.3)), M("ink0", "#222222", .5), 0, (0, math.radians(-30), 0))
    gate("hgate2", c + V((0, -14, -1.5)), 2)
    for k in range(8): tree(f"htr{k}", c + V((-20 + k * 5.6, -13, -1.2)), 1.0, "#5DA552")
    c = V((150, 20, 0)); panel("lawn", 100, 64, c + V((0, -10, .01)), "up", imat("grass", (20, 12), .9))
    TOWN["大学"] = (c + V((-18, 4, 0)), building("hall", c + V((-18, 4, 0)), 32, 16, 2, "#B05C46", "#6A4A3A", 4.5, fac="fa_hall"))
    for k in range(6): flimb(f"col{k}", (c.x - 31 + k * 5.2, c.y - 4.6, 0), (c.x - 31 + k * 5.2, c.y - 4.6, 8.5), .45, M("colm", "#F4EEE2", .6))
    cube("pedi", (30, 2.4, 1.0), c + V((-18, -4.6, 9.0)), M("colm", "#F4EEE2", .6), 0)
    TOWN["大学院"] = (c + V((22, 10, 0)), building("lab", c + V((22, 10, 0)), 20, 12, 5, "#C8D6DC", "#3E5E6A", fac="fa_lab"))
    gate("ugate", c + V((-18, -30, 0)), 3, 8); gate("lgate", c + V((22, -6, 0)), 6, 5)
    panel("upath", 6, 24, c + V((-18, -18, .02)), "up", M("pathm", "#D8CFC0", .8))
    for k in range(14): tree(f"ut{k}", c + V((-40 + k * 7, -26, 0)), 1.2, "#6DAE4F" if k % 2 else "#89B947")
    for j in range(12): mob(c + V((rnd.uniform(-30, 30), rnd.uniform(-24, -8), 0)), rnd.uniform(0, 6.28), 1.0, "stand")

BIRDS = []       # (根, 中心, 半径, 速さ, 位相, 高さ)
def build_sky():
    """2026-12-17 ユーザーの指摘: 世界の奥・空に遊びを。雲・鳥・飛行機・気球・凧・遠くの山"""
    CL = M("cloud", "#FFFFFF", .9, .35); CL2 = M("cloud2", "#F1F5F8", .9, .25)
    def cloud(name, c, s_):
        for j in range(6): fsphere(f"{name}{j}", s_ * rnd.uniform(.7, 1.2), c + V((rnd.uniform(-1.6, 1.6) * s_, rnd.uniform(-.6, .6) * s_, rnd.uniform(-.2, .4) * s_)), CL if j % 2 else CL2, (1.6, 1.0, .55))
    for j in range(34): cloud(f"cl{j}", V((rnd.uniform(-420, 520), rnd.uniform(-200, 520), rnd.uniform(70, 150))), rnd.uniform(7, 16))
    for j in range(26): cloud(f"cls{j}", V((rnd.uniform(-80, 900), rnd.uniform(330, 520), rnd.uniform(28, 70))), rnd.uniform(5, 11))      # 外の場面（y=300 あたり）から見える低めの雲
    for j in range(46):      # 山並み（青みがかった遠くの山）
        x_ = -500 + j * 34 + rnd.uniform(-8, 8); hh = rnd.uniform(50, 120)
        fsphere(f"mt{j}", 1, V((x_, 700 + rnd.uniform(-40, 40), -hh * .25)), M(f"mtn{j % 3}", ["#8FB2C4", "#9CBCCB", "#86A9BA"][j % 3], .95), (rnd.uniform(45, 80), 40, hh))
    for j in range(10): fsphere(f"mts{j}", 1, V((-420 + j * 70, -420, -10)), M("mtn0", "#8FB2C4", .95), (60, 40, 70))
    BM = M("bird", "#2F3A40", .6)
    for f_, (cx, cy, cz) in enumerate(((-40, 20, 34), (120, 10, 40), (260, 330, 16), (310, 320, 14), (-90, -10, 26))):      # 鳥の群れ（輪をかいて飛ぶ）
        for j in range(5):
            r = bpy.data.objects.new(f"bird{f_}{j}", None); add(r)
            for sx in (-1, 1): cube(f"bw{f_}{j}{sx}", (.55, .14, .03), V((sx * .25, 0, .06)), BM, 0, (0, sx * .45, 0), r)
            r.scale = (1.6, 1.6, 1.6) if cz > 20 else (.8, .8, .8)
            BIRDS.append((r, V((cx, cy, cz)), 10 + j * 1.6, .25 + .03 * j, j * .5, rnd.uniform(-1.5, 1.5)))
    pl_ = V((60, 260, 160)); flimb("plane", pl_, pl_ + V((14, 0, 0)), 1.1, WHITE); cube("planew", (5, 16, .3), pl_ + V((6, 0, 0)), WHITE, 0)
    cube("planet", (2, 6, .25), pl_ + V((13, 0, .5)), WHITE, 0); cube("planef", (2.5, .3, 3), pl_ + V((13.5, 0, 1.6)), M("planef", "#2E86C1", .4), 0)
    for j in range(2): flimb(f"trail{j}", pl_ + V((14, -2.5 + 5 * j, 0)), pl_ + V((260, -2.5 + 5 * j + 30, -12)), .5 + .4 * j, M("trail", "#FFFFFF", .9, .4))
    bl = V((-140, 60, 55)); fsphere("balloon", 7, bl, M("balloonm", "#F28C28", .5), (1, 1, 1.15))      # 気球（しま模様）
    for j in range(3): flimb(f"balb{j}", bl + V((0, 0, -4 + j * 3.2)), bl + V((0, 0, -3.7 + j * 3.2)), 7.05 * math.cos(math.asin((-4 + j * 3.2) / 8.05)), M("balloonb", "#FFE07A", .5))
    cube("basket", (2, 2, 1.6), bl + V((0, 0, -10)), M("basketm", "#8A5E35", .8), 0)
    for sx in (-1, 1): flimb(f"brope{sx}", bl + V((sx * .9, 0, -9.2)), bl + V((sx * 3, 0, -6.5)), .05, M("rope", "#6B5A44", .8))
    for j, (kx, ky, kz, cc) in enumerate(((246, 324, 18, "#E63946"), (296, 318, 15, "#2A9D8F"), (-10, -20, 30, "#F4A261"))):      # 凧
        cube(f"kite{j}", (1.4, .05, 1.8), V((kx, ky, kz)), M(f"kite{j}", cc, .5), 0, (0, math.radians(45), 0))
        flimb(f"kites{j}", V((kx, ky, kz - .8)), V((kx - 6, ky - 14, 1.5)), .015, M("string", "#EEEEEE", .8))
def fly_birds(t):
    for r, c, rad, w_, ph, dz in BIRDS:
        a = w_ * t + ph; r.location = c + V((rad * math.cos(a), rad * math.sin(a), dz + .6 * math.sin(t * 2 + ph)))
        r.rotation_euler = (0, 0, a + math.pi); flap = .45 * math.sin(t * 9 + ph * 3)
        for ch in r.children: ch.rotation_euler = (0, (1 if ch.location.x > 0 else -1) * flap, 0)
def build_town_extra():
    """町の中の遊び: 公園（池・木・ベンチ・すべり台）・神社（鳥居）・給水塔・鉄塔と電線・線路と電車・歩く人・自転車・犬"""
    pk = V((-158, 70, 0)); panel("park", 34, 56, pk + V((0, 0, .015)), "up", imat("grass", (6, 10), .9))
    fsphere("pond", 7, pk + V((2, 6, -.3)), M("pondw", "#5BA7C9", .1, .1), (1, .7, .06))
    for j in range(5): fsphere(f"lily{j}", .5, pk + V((rnd.uniform(-3, 6), rnd.uniform(3, 9), .1)), M("lily", "#5E9E4C", .8), (1, 1, .1))
    for j in range(14): tree(f"pt{j}", pk + V((rnd.uniform(-15, 15), rnd.uniform(-25, 25), 0)), rnd.uniform(1.0, 1.5), ["#4E8F45", "#6BAF5B", "#E9A0B8"][j % 3])
    for j in range(4): cube(f"pbench{j}", (2, .6, .5), pk + V((-10 + j * 6, -12, .45)), WOODD, 0)
    tor = pk + V((0, -26, 0)); TR = M("torii", "#D2402F", .5)
    for sx in (-1, 1): flimb(f"tor{sx}", tor + V((sx * 2.2, 0, 0)), tor + V((sx * 2.2, 0, 5)), .28, TR)
    cube("tork", (6.4, .6, .45), tor + V((0, 0, 5.2)), M("toriik", "#2A2A2A", .5), 0); cube("torn", (5.2, .4, .35), tor + V((0, 0, 4.3)), TR, 0)
    wt = V((40, -78, 0)); flimb("wtower", wt, wt + V((0, 0, 18)), .8, M("wt", "#C9D3D8", .6)); fsphere("wtank", 4.2, wt + V((0, 0, 21)), M("wt", "#C9D3D8", .6), (1, 1, .7))
    for j in range(5):      # 鉄塔と電線（遠く）
        b_ = V((-260 + j * 120, 200, 0)); flimb(f"tt{j}a", b_ + V((-3, 0, 0)), b_ + V((0, 0, 40)), .4, M("ttm", "#B9BFC3", .5)); flimb(f"tt{j}b", b_ + V((3, 0, 0)), b_ + V((0, 0, 40)), .4, M("ttm", "#B9BFC3", .5))
        cube(f"tt{j}c", (10, .4, .4), b_ + V((0, 0, 34)), M("ttm", "#B9BFC3", .5), 0)
        if j < 4: flimb(f"tw{j}", b_ + V((0, 0, 33)), b_ + V((120, 0, 33)), .08, M("wire", "#333333", .7))
    ry = -120; panel("rail", 500, 6, V((30, ry, .02)), "up", M("ballast", "#8E8A84", .9))
    for sy in (-.75, .75): cube(f"railr{sy}", (500, .12, .15), V((30, ry + sy, .12)), METAL, 0)
    for j in range(4): cube(f"train{j}", (19, 3, 3.6), V((-40 + j * 19.6, ry, 2.1)), M("trainm", "#E8EEF0", .4), 0); cube(f"trainb{j}", (19.05, 3.05, .5), V((-40 + j * 19.6, ry, 1.7)), M("trainb", "#2E9E5A", .4), 0)
    for j in range(40):      # 歩く人・自転車（歩道）
        x_ = -165 + j * 10 + rnd.uniform(-3, 3); y_ = rnd.choice((-29.6, -38.4))
        if rnd.random() < .7: mob(V((x_, y_, 0)), rnd.choice((math.pi / 2, -math.pi / 2)), rnd.uniform(.9, 1.05), "stand")
        else: cube(f"cyc{j}", (1.7, .45, 1.0), V((x_, y_, .5)), M("bike" + str(j % 3), ["#C0392B", "#2E86C1", "#7F8C8D"][j % 3], .5), 0)
    for j in range(3): d_ = V((-150 + j * 120, -38.6, 0)); cube(f"dog{j}", (.7, .3, .35), d_ + V((1, 0, .4)), M("dog", "#C68B59", .8), 0); fsphere(f"dogh{j}", .2, d_ + V((1.4, 0, .65)), M("dog", "#C68B59", .8))

# ---------------- 組み立て ----------------
if globals().get("GK_LIB_ONLY"): raise _GkLib()      # 出身地の地図など（chizu3d.py）は、ここまでの関数だけ使う
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
w = bpy.data.worlds.new("gw"); sc.world = w; w.use_nodes = True
# 空: 地平線は白っぽく、上ほど青く（見る向きの z で色を変える）
_wn = w.node_tree; _bg = _wn.nodes["Background"]; _bg.inputs[1].default_value = .95
_tc = _wn.nodes.new("ShaderNodeTexCoord"); _sp = _wn.nodes.new("ShaderNodeSeparateXYZ"); _cr = _wn.nodes.new("ShaderNodeValToRGB")
_wn.links.new(_tc.outputs["Generated"], _sp.inputs["Vector"]); _wn.links.new(_sp.outputs["Z"], _cr.inputs["Fac"]); _wn.links.new(_cr.outputs["Color"], _bg.inputs[0])
_cr.color_ramp.elements[0].position = 0.0; _cr.color_ramp.elements[0].color = hexc("#E9F3F7"); _cr.color_ramp.elements[1].position = .45; _cr.color_ramp.elements[1].color = hexc("#6FB4E6")
_e = _cr.color_ramp.elements.new(.08); _e.color = hexc("#CFE8F6")
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.0; sun.angle = math.radians(3); so = bpy.data.objects.new("sun", sun); add(so); so.rotation_euler = (0, math.radians(-50), math.radians(40))      # 左（-X）の窓から入る
# bpy.ops は呼ぶたびに場面全体を計算しなおす（物の数に比例。選手40人と町で1時間をこえた）。組み立てのあいだだけ止めて、最後に1回だけ計算する
import bpy.ops as _bo
_vlu = _bo._BPyOpsSubModOp._view_layer_update; _bo._BPyOpsSubModOp._view_layer_update = staticmethod(lambda c: None)
prebuild(); build_sets(); build_town(); build_town_extra(); build_sky()      # 選手の体（bpy.ops で作る）を先に
_bo._BPyOpsSubModOp._view_layer_update = _vlu; bpy.context.view_layer.update()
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
RUN0["t0"] = T0[PLAN.index(("in", "e3"))] if ("in", "e3") in PLAN else 0.0
SET = {s["key"]: s for s in SETS}
def look_at(loc, tgt): return (tgt - loc).to_track_quat("-Z", "Y").to_euler()
def cam_air(u):
    c = Vector((25, 10, 0)); a = math.radians(-120 + 50 * u); d = 170 - 40 * u
    loc, tg = c + Vector((math.cos(a) * d, math.sin(a) * d, 80 - 20 * u)), c + Vector((0, 0, 4))
    if u > .7: q = _ease((u - .7) / .3); tg = tg.lerp(Vector((-95, 0, 4)), q); return loc.lerp(Vector((-80, -60, 40)), q * .6), tg, 30 + 12 * q
    return loc, tg, 30
EXT = {"産院": "crane", "保育園": "low", "小学校": "track", "中学校": "push", "高校": "low", "大学": "rise", "大学院": "zoom"}
def cam_ext(place, u):
    c, h = TOWN[place]; m = EXT.get(place, "push"); k = _ease(u); door = c + V((0, 0, min(h * .3, 3.0)))
    if m == "crane":   loc = c + V((-4 + 6 * k, -24 + 8 * k, 28 - 24 * k)); tg = c + V((0, 0, h * (.6 - .3 * k))); ln = 26
    elif m == "low":   loc = c + V((-6 + 8 * k, (-21 + 5 * k) if place == "保育園" else (-11.5 + 2 * k), 1.1)); tg = c + V((0, 0, h * .75)); ln = 22      # 高校は木の列より内がわから見上げる
    elif m == "track": loc = c + V((-16 + 26 * k, -19, 3.0)); tg = c + V((-6 + 18 * k, 0, h * .4)); ln = 26
    elif m == "rise":  loc = c + V((2, -16 - 14 * k, 1.6 + 14 * k)); tg = c + V((0, 0, h * .5)); ln = 24
    elif m == "zoom":  loc = c + V((-10, -46, 6)); tg = c + V((0, 0, h * .5)); ln = 20 + 40 * k
    else:              loc = c + V((5 - 5 * k, -30 + 14 * k, 4.5 - 1.5 * k)); tg = c + V((0, 0, h * .45)); ln = 26
    if u > .78:        # 最後は入口へググっと（つぎの部屋へズームでつなぐ）
        q = ((u - .78) / .22) ** 2; loc = loc.lerp(door + V((0, -6, .5)), q * .7); tg = tg.lerp(door, q)
    return loc, tg, ln
# 2026-12-17 ユーザーの指摘: 1コマに全員が入っていない瞬間がある・もっと寄る・少し上からだけでなく目の高さからも。
# → 部屋ごとに「その場面の選手全員（頭の上〜名札）が画面に入る、いちばん近い位置」を毎コマ計算する。向き（左右のふり）と高さ（目の高さ〜少し上）は場面ごとに変える
HEADBOX = {}
def head_pts(nm):
    """頭の上・あごの位置（世界）。頭の箱は組み立てのときに1回だけはかる"""
    p = PEOPLE[nm]; hd = p["body"]["head"]
    if nm not in HEADBOX:
        zs = []
        def walk(o_):
            for ch in o_.children:
                if ch.type == "MESH": zs.extend((ch.matrix_world @ Vector(c)) for c in ch.bound_box)
                walk(ch)
        walk(hd); mi = hd.matrix_world.inverted()
        loc_ = [mi @ v for v in zs] or [Vector((0, 0, .3)), Vector((0, 0, -.1))]
        HEADBOX[nm] = (Vector((0, 0, max(v.z for v in loc_))), Vector((0, 0, min(v.z for v in loc_))))
    t_, b_ = HEADBOX[nm]; return hd.matrix_world @ t_, hd.matrix_world @ b_
LIM = dict(top=.70, bot=-.46, xt=.78, xb=.68)      # 画面の中の場所（-1〜1）。上は場所の札、下は字幕をよける。名札の幅の分だけ横は内がわ
def proj(loc, tgt, lens, p):
    f = (tgt - loc).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u_ = r.cross(f); v = p - loc; z = v.dot(f)
    if z < .15: return None
    th = 18 / lens; tv = th * SIZE[1] / SIZE[0]
    return v.dot(r) / z / th, v.dot(u_) / z / tv
def fit_cam(tops, bots, ctr, fdir, hz, lens, dmin=.6, front=None):
    """tops（頭の上）・bots（名札の下）が全部入る、いちばん近い距離。目の高さ hz から ctr を見る"""
    best = None
    for lens_ in (lens, lens * .85, lens * .72, lens * .6):
        d = dmin
        while d < 14:
            loc = ctr + fdir * d; loc.z = hz
            if front is not None and loc.y > front: break
            for tz in [min(b.z for b in bots) + (max(t.z for t in tops) - min(b.z for b in bots)) * k for k in (.35, .45, .55, .65, .75)]:
                tg = Vector((ctr.x, ctr.y, tz)); ok = True; ys = []
                for t in tops:
                    q = proj(loc, tg, lens_, t)
                    if not q or abs(q[0]) > LIM["xt"] or q[1] > LIM["top"]: ok = False; break
                    ys.append(q[1])
                if ok:
                    for b in bots:
                        q = proj(loc, tg, lens_, b)
                        if not q or abs(q[0]) > LIM["xb"] or q[1] < LIM["bot"]: ok = False; break
                if ok:
                    sc_ = abs(max(ys) - .5)
                    if best is None or sc_ < best[0]: best = (sc_, loc.copy(), tg, lens_)
            if best: return best[1], best[2], best[3]
            d += .05
    return ctr + fdir * 3 + Vector((0, 0, hz - ctr.z)), ctr, lens
# 場面ごとの撮り方: (左右のふり 始め→終わり [度], 高さ 始め→終わり [目の高さからのm], 引き→寄り, レンズ, 動き)
# 2026-12-17 ユーザーの指摘: カメラワークが一緒すぎる。横に動くだけでなく、ズーム・引き・ググっと寄る。そろえる所と変える所をつくる
#  そろえる所: どの動きでも、終わり（または いちばん寄った所）は「選手全員が入る いちばん近い位置」（fit_cam）。目の高さの近くで撮る
#  変える所（動き）:
#   orbit  左右に回りこみながら寄る        push  まっすぐググっと寄る（遠くから）      pullout  寄った所から引いて部屋を見せる
#   zoom   カメラは止めてレンズでズーム    crane 上から目の高さへ下りる               low      下から見上げて寄る
#   snap   はじめは引き・途中で一気に寄る  track 横へ平行に動く
SHOT = {"newborn": (0, 6, .9, .05, 1.0, 34, "crane"), "toddler": (14, -8, -.05, .1, 1.7, 26, "push"), "kinder": (-10, 10, .2, .3, 1.0, 26, "pullout"),
        "e2": (-20, 20, .05, .15, 1.0, 28, "track"), "e3": (0, 0, -.05, .15, 1.0, 26, "orbit"), "e4": (0, 4, -.35, -.25, 1.25, 24, "low"), "e5": (10, -6, .55, .4, 1.0, 26, "zoom"),
        "j1": (-16, 12, .05, .1, 1.9, 30, "snap"), "j2": (8, -4, .0, .05, 1.0, 30, "zoom"), "j3": (-14, 14, .35, .1, 1.15, 28, "orbit"),
        "h1": (14, -8, .05, .2, 1.6, 28, "push"), "h2": (-4, 4, -.25, -.15, 1.9, 30, "snap"), "u": (-6, 6, .5, 1.3, 1.0, 26, "pullout"), "g": (16, -14, .65, .25, 1.2, 26, "crane")}
FSTOP = {"newborn": 2.4, "j1": 2.8, "j2": 2.4, "h2": 2.4, "e5": 3.2, "toddler": 3.2, "h1": 3.2}
def _ease(k): return k * k * (3 - 2 * k)
def cam_group(key, u):
    s = SET[key]; who = [n for n in s["people"] if n in PEOPLE and n not in SECRET]
    a0, a1, h0, h1, pull, lens, mode = SHOT.get(key, (-15, 15, 0, .3, 1.3, 28, "orbit")); k = _ease(u)
    tops, bots = [], []
    for n in who:
        t_, b_ = head_pts(n); tops.append(t_); bots.append(PEOPLE[n].get("anc_w") or (PEOPLE[n]["root"].matrix_world @ PEOPLE[n]["anc"]))
    for e_ in s.get("extra", []): tops.append(e_ + Vector((0, 0, .15)))
    ctr = sum(tops + bots, Vector()) / len(tops + bots)
    fx = sum((-math.sin(PEOPLE[n]["root"].rotation_euler.z) for n in who)) ; fy = sum((math.cos(PEOPLE[n]["root"].rotation_euler.z) for n in who))
    base = math.atan2(fy, fx)
    if mode in ("orbit", "crane", "low", "push", "pullout", "snap"): ang = base + math.radians(a0 + (a1 - a0) * k)
    else: ang = base + math.radians((a0 + a1) / 2)
    fdir = Vector((math.cos(ang), math.sin(ang), 0))
    eye = sum(t.z for t in tops) / len(tops) - .1
    hz = eye + h0 + (h1 - h0) * k
    dmin = .5 + .5 * s["sc"]; front = (FRONT.get(key, 1e9) - .3) if fdir.y > .3 else None
    if mode == "track":       # 横へ平行に: 見る点を横にずらしながら、カメラも同じだけ横へ
        side = Vector((-fdir.y, fdir.x, 0)); off = side * (1.1 * (k - .5) * 2)
        loc, tg, ln = fit_cam(tops, bots, ctr + off * .25, fdir, hz, lens, dmin, front)
        loc = loc + off * .75; return loc, tg, ln
    loc, tg, ln = fit_cam(tops, bots, ctr, fdir, hz, lens, dmin, front)
    if mode == "zoom":        # カメラは遠くで止めて、レンズだけ長くする（はじめは広く・おわりに全員がちょうど入る）
        F = 2.2; far = tg + (loc - tg) * F
        if front is not None and far.y > front: F = max(1.0, (front - tg.y) / max(1e-3, loc.y - tg.y)); far = tg + (loc - tg) * F
        z_ = .45 + .55 * (1 - (1 - u) ** 2.2)
        return far, tg, ln * F * z_
    if mode == "push": pl = pull + (1 - pull) * (1 - (1 - u) ** 2.4)
    elif mode == "pullout": pl = 1.0 + (pull + .75 - 1.0) * _ease(max(0, (u - .15) / .85))
    elif mode == "snap":      # 前半は引き（部屋の様子）・.42〜.58 で一気に寄って、そのまま
        q = min(1, max(0, (u - .42) / .16)); pl = pull + (1 - pull) * (1 - (1 - q) ** 3)
    else: pl = pull + (1 - pull) * k
    if fdir.y > .3 and key in FRONT and loc.y > tg.y: pl = min(pl, max(1.0, (FRONT[key] - .3 - tg.y) / (loc.y - tg.y)))      # 前の壁の外へ出ない
    loc = tg + (loc - tg) * pl
    if os.environ.get("GK_DEBUG"): print("CAMDBG", key, mode, round(u, 2), tuple(round(c, 2) for c in loc), tuple(round(c, 2) for c in tg), round(ln, 1), flush=True)
    return loc, tg, ln
def cam_in(key, u):
    s = SET[key]; T = sorted(s["targets"], key=lambda v: v.x); sc_ = s["sc"]
    if s.get("secret") is not None and u > .6:      # 転校生: 教室のまん中から前を向いて、黒板の前の転校生を映す
        q = s["secret"]; return q + Vector((.2, -1.7, 1.45)), q + Vector((0, 0, 1.0)), 30
    if s.get("secret") is not None: u = u / .6
    return cam_group(key, u)
    if s.get("secret") is not None and u > .6:      # 転校生: 教室のまん中から前を向いて、黒板の前の転校生を映す
        q = s["secret"]; return q + Vector((.2, -1.7, 1.45)), q + Vector((0, 0, 1.0)), 30
    if s.get("secret") is not None: u = u / .6
    if len(T) > 1:          # 人から人へ（1人ずつ少し止まる）
        f = u * (len(T) - 1); i = min(int(f), len(T) - 2); k = f - i; k = k * k * (3 - 2 * k)
        p = T[i].lerp(T[i + 1], k)
    else: p = T[0]
    eye = .95 * sc_ + .35
    if s.get("dyn"):         # おにごっこ: 走ってくる2人の前を、うしろ向きに下がりながら
        rs = [PEOPLE[n]["root"].location for n in s["people"]]; m_ = sum(rs, Vector()) / len(rs)
        return m_ + Vector((.2, -1.75, 1.05)), m_ + Vector((0, 0, .7)), 30
    if key == "newborn": return p + Vector((.12, 1.05, .85)), p + Vector((0, -.08, .42)), 40      # 少し上から、ふちごしに顔を
    if key == "e5": return p + Vector((.2, 2.1, eye + .85)), p + Vector((0, 0, eye - .1)), 30      # 実験台ごしに少し上から
    if key == "e4": return p + Vector((.2, -1.55, 1.15)), p + Vector((0, 0, .95 * sc_)), 30
    dist = min(.55 + 1.1 * sc_, FRONT.get(key, 1e9) - .3 - p.y)      # 近くから（前の壁の内がわ）。小さい子ほど近く
    return p + Vector((.25 * sc_, dist, eye + .2 + .1 * sc_)), p + Vector((0, 0, eye - .1)), 28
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
    pose_mobs(t); bpy.context.view_layer.update()
    loc, tgt, lens = cam_at(t); cam.location = loc; cam.rotation_euler = look_at(loc, tgt); cam_data.lens = lens
    i = max(j for j in range(len(PLAN)) if T0[j] <= t) if t < T_END else len(PLAN) - 1; k_, key = PLAN[i]
    cam_data.dof.use_dof = k_ == "in"
    if k_ == "in": cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = FSTOP.get(key, 4.0) * lens / 28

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
        hw = p.get("anc_w") or (p["root"].matrix_world @ p["anc"])      # 名札の上の辺（机のふち・腰の前）
        v = world_to_camera_view(sc, cam, hw)
        if 0 < v.z < 9 and .06 < v.x < .94 and .05 < v.y < 1.0:
            ht, hb = head_pts(nm); vt = world_to_camera_view(sc, cam, ht); vb = world_to_camera_view(sc, cam, hb)      # 顔の位置（名札が ほかの人の顔にかからないように）
            out.append([nm, GLABEL.get(nm, ""), round(v.x, 4), round(1 - v.y, 4), round(v.z, 2), round(vt.x, 4), round(1 - vt.y, 4), round(vb.x, 4), round(1 - vb.y, 4)])
    return out
for f in todo:
    fp = os.path.join(OUT, f"f{f:04d}.png")
    pose(f / FPS); bpy.context.view_layer.update(); TAGS[str(f)] = tags_now()
    if not os.path.exists(fp): r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
    json.dump(TAGS, open(TAGF, "w", encoding="utf-8"), ensure_ascii=False)
print("DONE", NF, flush=True)

# -*- coding: utf-8 -*-
"""Mリーガー40人を生まれた順に並べる3D動画（2026-12-17 ユーザーの依頼「年齢ごとの動画」）。scene.py --scene nenrei から読む（人の作り・動きは gakuen3d.py の関数）。
作り方は docs/video-3d.md「ずっと見ていたくなる作り方」（見本＝原子力発電のしくみの3Dショート）:
  1文1カット（声は nenrei_voice.py の CUTS）・カットごとに主役（その年の人）を画面の6〜8割まで寄せる・主役を動かす・細部・暖色の主役と寒色の背景・ひとつの世界観
世界: 年の数字を入れた大きな麻雀牌を年表のように並べた道。その年に生まれた選手が牌の上に立つ。うしろに時代の小物（昭和の黒電話・ちゃぶ台・ブラウン管、80年代のラジカセ・カセット、
  90年代のポケベル・ガラケー・パソコン）。昭和と平成の境に門（霧はこの門のところだけ＝効果は必要な所にだけ。2026-12-17 ユーザーの指定）。生まれ年が非公表の黒沢咲は「？」の牌
名前と「〇年生まれ・〇歳」の札は nenrei_clip.py（題に「Mリーグ」と明記するので名前を出してよい）。今の点数・成績は出さない
"""
import datetime as _dt
_T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAR = {p["name"]: p for p in json.load(open(os.path.join(_T, "data", "mleague_career.json"), encoding="utf-8"))["players"]}
TODAY = _dt.date(2026, 12, 17)
def bdate(n): return _dt.date.fromisoformat(BIRTH_ALL[n]) if n in BIRTH_ALL else None
_src2 = open(os.path.join(_T, "mleague_teams_sheet.py"), encoding="utf-8").read()
BIRTH_ALL = ast.literal_eval(_re.search(r"^BIRTH = (\{.*?\})\n", _src2, _re.S | _re.M).group(1))
WHO = [n for n in CAR]
KNOWN = [n for n in WHO if n in BIRTH_ALL]; SECRETS = [n for n in WHO if n not in BIRTH_ALL]
def age_of(n): b = bdate(n); return TODAY.year - b.year - ((TODAY.month, TODAY.day) < (b.month, b.day))
BYY = {}
for n in sorted(KNOWN, key=bdate): BYY.setdefault(bdate(n).year, []).append(n)
DX = 4.4; TOPZ = .7; Y0, Y1 = 1970, 1996
def X(y): return (y - Y0) * DX
SECRET_X = X(1999)
VO = json.load(open(arg("--voice", ""), encoding="utf-8")) if arg("--voice", "") else None
CUTS = [("intro", []), ("1970", [1970]), ("1971", [1971]), ("1972-1974", [1972, 1973, 1974]), ("1975", [1975]), ("1976-1979", [1976, 1977, 1979]), ("1980", [1980]),
        ("1981", [1981]), ("1982-1984", [1982, 1983, 1984]), ("1985", [1985]), ("1986", [1986]), ("1987", [1987]), ("1988", [1988]), ("gate", []),
        ("1990-1992", [1990, 1991, 1992]), ("1994", [1994]), ("1996", [1996]), ("secret", []), ("outro", [])]

FONT = os.environ.get("CZ_FONT", "")
def text3d(name, txt, loc, size, col, rot=(math.radians(90), 0, 0), ext=.06, emit=0.0):
    if not FONT or not os.path.exists(FONT): return None
    cu = bpy.data.curves.new(name, "FONT"); cu.body = txt; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = size; cu.extrude = ext; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    o = bpy.data.objects.new(name, cu); add(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(M("tx" + col + str(emit), col, .4, emit)); return o
def look_at(loc, tgt): return (tgt - loc).to_track_quat("-Z", "Y").to_euler()
HEADBOX = {}
def head_pts(nm):
    p = PEOPLE[nm]; hd = p["body"]["head"]
    if nm not in HEADBOX:
        zs = []
        def walk(o_):
            for ch in o_.children:
                if ch.type == "MESH": zs.extend((ch.matrix_world @ Vector(c)) for c in ch.bound_box)
                walk(ch)
        walk(hd); mi = hd.matrix_world.inverted(); loc_ = [mi @ v for v in zs] or [Vector((0, 0, .3)), Vector((0, 0, -.1))]
        HEADBOX[nm] = (Vector((0, 0, max(v.z for v in loc_))), Vector((0, 0, min(v.z for v in loc_))))
    t_, b_ = HEADBOX[nm]; return hd.matrix_world @ t_, hd.matrix_world @ b_
def era_col(y): return "#C0392B" if y <= 1988 else "#2E64B0"

# ---------------- 年表の道（大きな麻雀牌） ----------------
IVORY = M("ivory", "#F4F0E2", .3); TGREEN = M("tgreen", "#1F8A5B", .35); MOVE = []      # (物, 種類, 位相)
def year_tile(y, txt=None):
    c = Vector((X(y), 0, 0))
    cube(f"tile{y}", (3.0, 2.8, .5), c + Vector((0, 0, TOPZ - .25)), IVORY, 0)
    cube(f"tileb{y}", (3.02, 2.82, .22), c + Vector((0, 0, .11)), TGREEN, 0)
    t = txt or str(y); col = era_col(y) if txt is None else "#7B4BA8"
    text3d(f"yr{y}", t, c + Vector((0, -.92, TOPZ + .005)), .95 if txt is None else 1.3, col, (0, 0, 0), ext=.05)      # 牌の上の手前に、大きく年の数字（足もとで読める）
    ec = M("edge" + col, col, .4)
    for sy in (-1, 1): cube(f"edge{y}{sy}", (2.9, .06, .02), c + Vector((0, sy * 1.33, TOPZ + .01)), ec, 0)      # 牌の上のふち取り（年代の色）
    for j in range(3):      # 牌の上に小さな麻雀牌と点棒（空いた白い所をつくらない）
        q = c + Vector((rnd.choice((-1.2, 1.2)) + rnd.uniform(-.1, .1), -1.0 + rnd.uniform(-.15, .15), TOPZ + .08))
        cube(f"mt{y}{j}", (.18, .13, .24), q, M("tilew2", "#F7F4EA", .35), 0, (math.radians(80), 0, rnd.uniform(-.6, .6)))
    cube(f"tb{y}", (.6, .05, .02), c + Vector((rnd.uniform(-1, 1), -1.25, TOPZ + .015)), M("stickw", "#FAFAFA", .4), 0, (0, 0, rnd.uniform(-.4, .4)))
    if txt is None and (y % 10 == 0 or y == Y0): text3d(f"dec{y}", f"{y}年代", Vector((X(y) + DX * 4.5, 9.5, 4.2)), 2.4, "#FFFFFF", emit=.35)      # 奥の壁の年代
    lamp(f"k{y}", c + Vector((0, -1.8, 3.6)), 230, 1.8)      # 主役を照らす暖色の光
    bpy.data.lights[-1].color = (1.0, .82, .62)
def stand(names, c):
    n = len(names); pos = []
    if n <= 4:
        sp = min(.85, 2.7 / max(1, n)); pos = [c + Vector(((i - (n - 1) / 2) * sp, -.1, 0)) for i in range(n)]
    else:
        f = (n + 1) // 2; b = n - f
        pos = [c + Vector(((i - (f - 1) / 2) * .85, -.3, 0)) for i in range(f)] + [c + Vector(((i - (b - 1) / 2) * .85 + .42, .5, 0)) for i in range(b)]
    for nm, p in zip(names, pos):
        place_player(nm, p + Vector((0, 0, TOPZ)), math.radians(180 + rnd.uniform(-10, 10)), 1.0, "wave", desk=False, chair=False, stand=True)
        PEOPLE[nm]["anc_w"] = p + Vector((0, -.3, TOPZ + .5))      # 名札はひざの高さ（足もとの年の数字にかからない）
def build_road():
    for y in range(Y0, Y1 + 1): year_tile(y)
    year_tile(1999, "？")
    for y, ns in BYY.items(): stand(ns, Vector((X(y), 0, 0)))
    stand(SECRETS, Vector((SECRET_X, 0, 0)))
    for k in range(Y0, 2000):      # 道のつなぎ目（牌と牌のあいだの小さな点棒）
        cube(f"stick{k}", (.5, .12, .05), Vector((X(k) + DX / 2, 0, .45)), M("stickw", "#FAFAFA", .4), 0)
        fsphere(f"dot{k}", .03, Vector((X(k) + DX / 2, -.07, .48)), M("dotr", "#C0392B", .4))
    panel("floor", 220, 60, Vector((X(1984), 6, 0)), "up", M("floorm", "#16243B", .25))
    cube("wall", (220, .3, 14), Vector((X(1984), 10, 7)), M("wallm", "#1B2B47", .8), 0)

# ---------------- 時代の小物（うしろの台の上） ----------------
def shelf(x0, x1):
    cube(f"shelf{x0}", (x1 - x0, 1.6, .9), Vector(((x0 + x1) / 2, 3.4, .45)), M("shelfm", "#6B4A2E", .6), 0)
def tv(c, era=70):
    cube(f"tvb{c.x:.0f}", (1.3, 1.0, 1.0), c + Vector((0, 0, .5)), M("tvwood", "#7A5230" if era == 70 else "#D8D2C4", .5), 0)
    s = cube(f"tvs{c.x:.0f}", (.95, .02, .72), c + Vector((-.08, -.51, .52)), M(f"tvscr{c.x:.0f}", "#8FB7C9", .2, 1.2), 0); MOVE.append((s, "flicker", c.x))
    for sx in (-1, 1): flimb(f"tva{c.x:.0f}{sx}", c + Vector((0, 0, 1.0)), c + Vector((sx * .45, 0, 1.6)), .015, METAL)
    for j in range(2): flimb(f"tvk{c.x:.0f}{j}", c + Vector((.52, -.5, .7 - j * .25)), c + Vector((.52, -.56, .7 - j * .25)), .06, M("knob", "#2A2A2A", .5))
def phone_black(c):
    cube(f"ph{c.x:.0f}", (.55, .45, .25), c + Vector((0, 0, .125)), M("bakelite", "#151515", .25), 0)
    flimb(f"phd{c.x:.0f}", c + Vector((0, -.1, .25)), c + Vector((0, -.1, .27)), .16, M("dial", "#E8E8E8", .4))
    cube(f"phr{c.x:.0f}", (.62, .14, .12), c + Vector((0, .05, .36)), M("bakelite", "#151515", .25), 0)
def chabudai(c):
    flimb(f"cbt{c.x:.0f}", c + Vector((0, 0, .38)), c + Vector((0, 0, .44)), .85, M("cbwood", "#8A5E35", .5))
    for a in range(4): flimb(f"cbl{c.x:.0f}{a}", c + Vector((.55 * math.cos(a * 1.57 + .78), .55 * math.sin(a * 1.57 + .78), 0)), c + Vector((.55 * math.cos(a * 1.57 + .78), .55 * math.sin(a * 1.57 + .78), .38)), .04, M("cbwood", "#8A5E35", .5))
    for j in range(2): flimb(f"yuno{c.x:.0f}{j}", c + Vector((-.3 + j * .5, 0, .44)), c + Vector((-.3 + j * .5, 0, .62)), .07, M("yunomi", "#3E6B5A", .5))
def clock(c):
    cube(f"clk{c.x:.0f}", (.6, .3, 1.7), c + Vector((0, 0, .85)), M("clkwood", "#5A3A22", .5), 0)
    flimb(f"clkf{c.x:.0f}", c + Vector((0, -.16, 1.35)), c + Vector((0, -.18, 1.35)), .22, WHITE)
    pd = bpy.data.objects.new(f"pend{c.x:.0f}", None); add(pd); pd.location = c + Vector((0, -.17, 1.05)); MOVE.append((pd, "pend", c.x))
    flimb(f"pendr{c.x:.0f}", Vector((0, 0, 0)), Vector((0, 0, -.55)), .012, M("brass", "#C9A24B", .3), pd); fsphere(f"pendb{c.x:.0f}", .08, Vector((0, 0, -.58)), M("brass", "#C9A24B", .3), parent=pd)
def radikase(c):
    cube(f"rk{c.x:.0f}", (1.4, .45, .75), c + Vector((0, 0, .375)), M("silver", "#B8BEC4", .25, 0), 0)
    for sx in (-1, 1):
        flimb(f"rks{c.x:.0f}{sx}", c + Vector((sx * .45, -.23, .38)), c + Vector((sx * .45, -.25, .38)), .22, M("spk", "#2A2A2A", .6))
    cube(f"rkc{c.x:.0f}", (.5, .02, .3), c + Vector((0, -.235, .4)), M("cwin", "#3A3A3A", .2), 0)
    for sx in (-1, 1):
        r = bpy.data.objects.new(f"reel{c.x:.0f}{sx}", None); add(r); r.location = c + Vector((sx * .1, -.25, .4)); r.rotation_euler = (math.radians(90), 0, 0); MOVE.append((r, "spin", sx))
        for k in range(3): cube(f"reelk{c.x:.0f}{sx}{k}", (.09, .015, .015), Vector((0, 0, 0)), WHITE, 0, (0, k * 1.05, 0), r)
    flimb(f"rkh{c.x:.0f}", c + Vector((-.6, 0, .85)), c + Vector((.6, 0, .85)), .03, METAL)
def cassettes(c):
    for j in range(5): cube(f"cas{c.x:.0f}{j}", (.5, .32, .06), c + Vector((rnd.uniform(-.2, .2), 0, .03 + j * .065)), M(f"cas{j % 3}", ["#F2F2EE", "#E8B923", "#D7262E"][j % 3], .4), 0, (0, 0, rnd.uniform(-.3, .3)))
def game_box(c):
    cube(f"gm{c.x:.0f}", (.9, .6, .2), c + Vector((0, 0, .1)), M("gmw", "#EDE6DA", .5), 0); cube(f"gmr{c.x:.0f}", (.9, .25, .06), c + Vector((0, .18, .22)), M("gmr", "#B0302A", .5), 0)
    for sx in (-1, 1): cube(f"pad{c.x:.0f}{sx}", (.34, .16, .05), c + Vector((sx * .55, -.6, .03)), M("gmw", "#EDE6DA", .5), 0, (0, 0, sx * .3))
def cube_puzzle(c):
    r = bpy.data.objects.new(f"cp{c.x:.0f}", None); add(r); r.location = c + Vector((0, 0, .45)); MOVE.append((r, "turn", c.x))
    cols = ["#D7262E", "#2E64B0", "#F2C500", "#1F8A5B", "#F28C28", "#F4F4F4"]
    for i in range(27):
        a, b_, d = i % 3 - 1, (i // 3) % 3 - 1, i // 9 - 1; cube(f"cpc{c.x:.0f}{i}", (.27, .27, .27), Vector((a * .29, b_ * .29, d * .29)), M(f"cpm{i % 6}", cols[(i * 7) % 6], .3), 0, parent=r)
def pager(c):
    cube(f"pg{c.x:.0f}", (.5, .18, .3), c + Vector((0, 0, .15)), M("pgb", "#1E2B57", .3), 0); cube(f"pgs{c.x:.0f}", (.36, .01, .12), c + Vector((0, -.095, .2)), M("pgscr", "#9BD13C", .2, 1.5), 0)
def keitai(c):
    cube(f"kt{c.x:.0f}", (.3, .12, .55), c + Vector((0, 0, .3)), M("ktb", "#9AA3A8", .25), 0, (math.radians(-12), 0, 0)); cube(f"kts{c.x:.0f}", (.22, .01, .2), c + Vector((0, -.08, .42)), M("ktscr", "#5FA8DB", .2, 1.2), 0, (math.radians(-12), 0, 0))
    flimb(f"kta{c.x:.0f}", c + Vector((.1, 0, .55)), c + Vector((.1, 0, .8)), .015, M("ktb", "#9AA3A8", .25))
def pc(c):
    cube(f"pcm{c.x:.0f}", (1.0, .9, .85), c + Vector((0, 0, .75)), M("beige", "#D8D2C4", .5), 0); s = cube(f"pcs{c.x:.0f}", (.72, .02, .55), c + Vector((0, -.46, .78)), M(f"pcscr{c.x:.0f}", "#2E64B0", .2, 1.4), 0); MOVE.append((s, "flicker", c.x))
    cube(f"pcb{c.x:.0f}", (1.2, .8, .3), c + Vector((0, .1, .15)), M("beige", "#D8D2C4", .5), 0); cube(f"pck{c.x:.0f}", (1.1, .4, .06), c + Vector((0, -.9, .03)), M("beige", "#D8D2C4", .5), 0)
def cd(c):
    r = bpy.data.objects.new(f"cd{c.x:.0f}", None); add(r); r.location = c + Vector((0, 0, .5)); MOVE.append((r, "cd", c.x))
    flimb(f"cdd{c.x:.0f}", Vector((0, -.01, 0)), Vector((0, .01, 0)), .4, M("cdm", "#D9E4EC", .05, .1), r); flimb(f"cdh{c.x:.0f}", Vector((0, -.012, 0)), Vector((0, .012, 0)), .06, M("cdh", "#16243B", .5), r)
PROPS = {1970: (tv, phone_black), 1971: (chabudai,), 1972: (phone_black, clock), 1973: (tv,), 1974: (chabudai, phone_black), 1975: (clock,), 1976: (tv,), 1977: (phone_black,),
         1978: (chabudai,), 1979: (tv, clock), 1980: (radikase,), 1981: (cassettes, game_box), 1982: (cube_puzzle,), 1983: (game_box,), 1984: (radikase,), 1985: (cassettes,),
         1986: (radikase, cube_puzzle), 1987: (game_box,), 1988: (cassettes, radikase), 1990: (pager,), 1991: (keitai,), 1992: (pc,), 1993: (cd,), 1994: (keitai, cd), 1995: (pager,), 1996: (pc,)}
def build_props():
    """その年の人の真うしろ（牌の上の奥）に、時代の小物を大きく置く。主役のカットに必ず時代が映る"""
    for y, fs in PROPS.items():
        for j, f in enumerate(fs):
            dx = (-.85 if j == 0 else .85) if len(fs) > 1 else .75
            f(Vector((X(y) + dx, .95, TOPZ)))
    for j in range(60):      # 奥に浮かぶ麻雀牌（ぼけて光る）
        p = Vector((rnd.uniform(-10, X(2001)), rnd.uniform(6, 9.5), rnd.uniform(1.5, 9))); r = bpy.data.objects.new(f"ft{j}", None); add(r); r.location = p; MOVE.append((r, "float", j))
        cube(f"ftf{j}", (.7, .5, .95), Vector((0, 0, 0)), M("ivoryg", "#F4F0E2", .3, .9), 0, parent=r); cube(f"ftb{j}", (.72, .2, .97), Vector((0, .2, 0)), M("tgreeng", "#1F8A5B", .35, .25), 0, parent=r)
    for j in range(90):      # 遠くの灯り（ぼけて丸く光る＝奥行き）
        o = fsphere(f"bok{j}", rnd.uniform(.05, .12), Vector((rnd.uniform(-10, X(2001)), rnd.uniform(8.5, 9.7), rnd.uniform(.8, 7))), M(f"bok{j % 3}", ["#FFD27A", "#7FC8F8", "#FF9DB5"][j % 3], .5, 6.0)); o.visible_shadow = False
        r.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
GX = X(1989)
def build_gate():
    """昭和と平成の門（1989年の空いた所）。霧はこの門のまわりだけ"""
    for sy in (-1, 1): flimb(f"gp{sy}", Vector((GX, sy * 2.3, 0)), Vector((GX, sy * 2.3, 4.2)), .2, M("gatew", "#B5332B", .5))
    cube("gbeam", (.5, 5.8, .35), Vector((GX, 0, 4.25)), M("gatek", "#2A2A2A", .5), 0); cube("gbeam2", (.4, 5.0, .25), Vector((GX, 0, 3.6)), M("gatew", "#B5332B", .5), 0)
    text3d("g_showa", "昭和", Vector((GX - .3, 0, 3.0)), .8, "#FFFFFF", (math.radians(90), 0, math.radians(-90)), emit=.4)
    text3d("g_heisei", "ここから平成", Vector((GX + 6.5, 1.6, 2.9)), .7, "#9FD0FF", (math.radians(90), 0, math.radians(-90)), emit=.6)      # 門をくぐった先に見える
    bpy.ops.mesh.primitive_cube_add(size=1, location=(GX, 0, 1.6)); fog = bpy.context.object; fog.name = "gatefog"; fog.scale = (5, 7, 3.2)
    fm = bpy.data.materials.new("fogm"); fm.use_nodes = True; nt = fm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = .022; pv.inputs["Color"].default_value = hexc("#DDEBFF")
    nt.links.new(pv.outputs["Volume"], nt.nodes["Material Output"].inputs["Volume"]); fog.data.materials.append(fm)
    lamp("gate", Vector((GX, -1, 5.5)), 120, 3); bpy.data.lights[-1].color = (.8, .88, 1.0)

def move_all(t):
    for o, kind, ph in MOVE:
        if kind == "pend": o.rotation_euler = (0, math.radians(14) * math.sin(t * 3.2 + ph), 0)
        elif kind == "spin": o.rotation_euler = (math.radians(90), t * 6 * ph, 0)
        elif kind == "turn": o.rotation_euler = (t * .6, t * .9, 0)
        elif kind == "cd": o.rotation_euler = (0, 0, t * 2.5)
        elif kind == "float": o.location.z += .004 * math.sin(t * 1.5 + ph); o.rotation_euler.z = t * .15 + ph
        elif kind == "flicker":
            m = o.data.materials[0]; m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.0 + .35 * math.sin(t * 23 + ph) + .2 * math.sin(t * 7)
HERO = set()
def pose_people(t):
    for n, p in PEOPLE.items():
        B = p["body"]; ph = (p["idx"] * .9) % 6.28
        if n in HERO:      # 主役は手をふる・少しはねる
            # 手は体の近くに上げる。顔は少し上向き（NR_TILT で試せる）
            k = math.sin(t * 7 + ph); pose_body(B, Vector((.30 + .06 * k, -.76, 1.52)), None); B["head"].rotation_euler = (math.radians(float(os.environ.get("NR_TILT", "-12"))), 0, math.radians(8 * math.sin(t * 1.3 + ph)))
            p["root"].location.z = p["base"].z + .05 * abs(math.sin(t * 3.5 + ph))
        else: pose_body(B, Vector(B["R"]["rest"]), None); B["head"].rotation_euler = (math.radians(4), 0, 0); p["root"].location.z = p["base"].z

# ---------------- 組み立て ----------------
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
w = bpy.data.worlds.new("nw"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = hexc("#0E1A2E"); w.node_tree.nodes["Background"].inputs[1].default_value = 1.1
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 1.6; sun.color = (.75, .85, 1.0); so = bpy.data.objects.new("sun", sun); add(so); so.rotation_euler = (math.radians(55), 0, math.radians(-20))
rim = bpy.data.lights.new("rim", "AREA"); rim.energy = 2600; rim.size = 40; rim.color = (.55, .72, 1.0); ro = bpy.data.objects.new("rim", rim); add(ro); ro.location = (X(1984), 7, 6); ro.rotation_euler = (math.radians(-70), 0, 0)      # うしろから輪郭を縁どる寒色の光
import bpy.ops as _bo
_vlu = _bo._BPyOpsSubModOp._view_layer_update; _bo._BPyOpsSubModOp._view_layer_update = staticmethod(lambda c: None)
SPECIAL.clear()
for i, n in enumerate(WHO): PRE[n] = (100 + i, build_player(100 + i, person(_R, NAME2PID.get(n))))
build_road(); build_props(); build_gate()
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "nenrei_rooms.py"), encoding="utf-8").read(), "nenrei_rooms.py", "exec"))      # 時代の部屋（2026-12-20）
_bo._BPyOpsSubModOp._view_layer_update = _vlu; bpy.context.view_layer.update()
print("PEOPLE", len(PEOPLE), flush=True)

# ---------------- カット（1文1カット・声の長さで秒数） ----------------
VL = [sum(d for _, d in L) + .08 * (len(L) - 1) for L in VO] if VO else [2.0] * len(CUTS)
DUR = [max(2.2, VL[i] + .55) + (.6 if k in ("intro", "outro") else 0) for i, (k, _) in enumerate(CUTS)]
T0 = [0.0]
for d in DUR: T0.append(T0[-1] + d)
T_END = T0[-1]
def members(ys): return [n for y in ys for n in BYY.get(y, [])]
def _ease(k): k = max(0., min(1., k)); return k * k * (3 - 2 * k)
def cut_at(t):
    i = max(j for j in range(len(CUTS)) if T0[j] <= t) if t < T_END else len(CUTS) - 1
    return i, min(1, (t - T0[i]) / DUR[i])
def cam_at(t):
    i, u = cut_at(t); key, ys = CUTS[i]; k = _ease(u); sgn = 1 if i % 2 else -1
    if key == "intro":      # 道のはじめから、40人がずらりと並ぶ道を見わたす（引きは入りと締めだけ）
        loc = Vector((X(1967) + 6 * k, -5.0 + 1.0 * k, 3.6 - .6 * k)); return loc, Vector((X(1976), 0, .9)), 26, None
    if key == "outro":      # 最後に高く引いて、全部を見せる
        loc = Vector((X(1983), -24 - 10 * k, 9 + 12 * k)); return loc, Vector((X(1983), 0, .5)), 30, None
    if key == "gate":       # 門の手前から、霧の門をくぐる
        loc = Vector((GX - 5.5 + 7 * k, -.4, 1.5 + .3 * math.sin(k * 3.14))); return loc, Vector((GX + 6, .2, 1.4)), 26, GX
    if key == "secret":     # 「？」の牌の黒沢咲を、少し下から
        c = Vector((SECRET_X, 0, TOPZ + 1.0)); loc = c + Vector((math.sin(math.radians(sgn * (8 - 16 * k))) * 3.4, -3.4 + .4 * k, -.25)); return loc, c + Vector((0, 0, .2)), 40, None
    if len(ys) > 1:         # 何年かまとめた文: 年から年へ横に流れる
        xs = [X(y) for y in ys]; x = xs[0] + (xs[-1] - xs[0]) * k; c = Vector((x, 0, TOPZ + .95))
        return c + Vector((0, -4.3, .6)), c + Vector((0, 0, -.15)), 40, None
    ms = members(ys); c = Vector((X(ys[0]), 0, TOPZ + (.95 if ms else .4)))
    r = max([abs(PEOPLE[n]["base"].x - c.x) for n in ms] + [.6]) + (.4 if len(ms) > 4 else 0)
    d = (1.95 + r * 1.25) * (1.08 - .12 * k); a = math.radians(sgn * (7 - 14 * k))      # その年の人が画面の6〜8割に入るまで寄り、ゆっくり回りこむ。少し上から＝足もとの年の数字が読める
    return c + Vector((math.sin(a) * d, -math.cos(a) * d, .6)), c + Vector((0, 0, -.15)), 40, None      # 見下ろしすぎると鼻と口が見えない → 顔の少し上の高さ
cam_data = bpy.data.cameras.new("ncam"); cam_data.sensor_fit = "HORIZONTAL"; cam_data.sensor_width = 36; cam_data.clip_end = 600; cam_data.clip_start = .05
cam = bpy.data.objects.new("ncam", cam_data); add(cam); sc.camera = cam
def pose(t):
    i, u = cut_at(t); key, ys = CUTS[i]
    HERO.clear(); HERO.update(members(ys) if ys else (SECRETS if key == "secret" else WHO if key in ("intro", "outro") else []))
    move_all(t); pose_people(t)
    for o_ in globals().get("ROOM_CEIL", []): o_.hide_render = key == "outro"      # 締めは高い所から見下ろすので、時代の部屋の天井をかくす
    loc, tgt, lens, _ = cam_at(t); cam.location = loc; cam.rotation_euler = look_at(loc, tgt); cam_data.lens = lens
    if os.environ.get("NR_FACECHECK") and HERO:      # 確かめ用: 主役の顔の正面にカメラを置く
        ht, hb = head_pts(sorted(HERO)[0]); f_ = (ht + hb) / 2; loc = f_ + Vector((0, -1.2, .05)); cam.location = loc; cam.rotation_euler = look_at(loc, f_); cam_data.lens = 50; tgt = f_
    cam_data.dof.use_dof = key not in ("intro", "outro"); cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = 2.2
    bpy.context.view_layer.update()
LABEL = {n: f"{bdate(n).year}年生まれ・{age_of(n)}歳" for n in KNOWN}; LABEL.update({n: "生まれ年はひみつ" for n in SECRETS})
tl = dict(fps=FPS, end=T_END, cuts=[dict(key=k, years=ys, t=[T0[i], T0[i + 1]]) for i, (k, ys) in enumerate(CUTS)])
json.dump(tl, open(os.path.join(OUT, "gk_timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
NF = int(math.ceil(T_END * FPS))
r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
r_.resolution_x, r_.resolution_y = SIZE; r_.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
if "--norender" in sys.argv: print("NF", NF, "END", T_END); sys.exit(0)
only = arg("--frames", ""); todo = range(NF)
if only:
    if "-" in only: a_, b_ = only.split("-"); todo = range(int(a_), min(NF, int(b_) + 1))
    else: todo = [int(v) for v in only.split(",")]
TAGF = os.path.join(OUT, "gk_tags.json"); TAGS = json.load(open(TAGF, encoding="utf-8")) if os.path.exists(TAGF) else {}
def tags_now():
    out = []
    for nm in HERO:
        if len(HERO) > 8: break      # 入り・締めの引きの絵では札を出さない
        p = PEOPLE[nm]; v = world_to_camera_view(sc, cam, p["anc_w"])
        if 0 < v.z < 60 and .04 < v.x < .96 and .05 < v.y < 1.0:
            ht, hb = head_pts(nm); vt = world_to_camera_view(sc, cam, ht); vb = world_to_camera_view(sc, cam, hb)
            out.append([nm, LABEL[nm], round(v.x, 4), round(1 - v.y, 4), round(v.z, 2), round(vt.x, 4), round(1 - vt.y, 4), round(vb.x, 4), round(1 - vb.y, 4)])
    return out
for f in todo:
    fp = os.path.join(OUT, f"f{f:04d}.png"); pose(f / FPS); TAGS[str(f)] = tags_now()
    if not os.path.exists(fp): r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
    json.dump(TAGS, open(TAGF, "w", encoding="utf-8"), ensure_ascii=False)
print("DONE", NF, flush=True)

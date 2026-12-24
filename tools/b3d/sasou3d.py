# -*- coding: utf-8 -*-
"""家の居間（hachinin3d.py）を使う3本の、構成を確かめる静止画。scene.py --scene sasou。
場面の名前は「動画.場面」で、台本（daihon.py）の key と同じ: sasou＝友達を麻雀にさそう方法／gonin＝5人いたら／line＝LINEに埋もれたスコア表
--frames に「動画.場面」をカンマで並べる（動画の名前だけなら、その動画の全部）。出力は <出力先>/<動画>/<場面>.png と、頭の場所の .json（人は A〜H）
雀荘の場面（sasou.jansou）は白い店なので hataraku3d.py、トーク画面は talk_shot.py、スコア表は score_sheet_tex.py＋sheet3d.py で作る
"""
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hachinin3d.py"), encoding="utf-8").read(); OSHO = []; assert _s.count("    oshogatsu(); tray(") == 1; _s = _s.replace("    oshogatsu(); tray(", "    _b0 = set(bpy.data.objects); oshogatsu(); OSHO.extend(o for o in bpy.data.objects if o not in _b0); tray(")      # お正月の飾りは、ふだんの集まりの動画では隠す
exec(compile(_s[:_s.index("from framefit import Fit")], "hachinin3d.py", "exec"))      # 8人の動画の、画角の計算より前まで（人・部屋・動きの関数だけ）
from bpy_extras.object_utils import world_to_camera_view as _wc
borrow("shinseki3d.py", ["lathe"])
nm2i = {s_[0]: i for i, s_ in enumerate(SHOTS)}; FR = math.pi; R0, L0 = STAND; UPR, UPL = V3((.25, -.74, 1.45)), V3((-.25, -.74, 1.45)); RT = lambda i: PEOPLE[NM[i]]["root"]; HAND = lambda i, s="R": V3(PEOPLE[NM[i]]["body"][s]["hand"].location)
HOLDP = (V3((.075, -.575, 1.06)), V3((-.075, -.575, 1.06))); KTM = [[o for o in KOT[k] if o.name.startswith(("st", "deck", "wl"))] for k in (0, 1)]
# --- こたつに入る人: 腰のまわりに掛かるふとん（無いと、服のすそがふとんの上に浮いて見える） ---
LAPS = {}
for k in (0, 1):
    for s in range(4): o = lathe(f"lap{k}{s}", [(.36, 0), (.335, .035), (.29, .09), (.235, .16), (.190, .225), (.152, .264), (.108, .280)], TC[k] + Rz(s) @ V3((0, -.755, 0)) + V3((0, 0, FL + .045)), bpy.data.materials[f"fut{k}m"], 40); o.scale = (1, .82, 1); o.rotation_euler = (0, 0, s * math.pi / 2); LAPS[k, s] = o
def legs(i, on): vis([x for l in PEOPLE[NM[i]]["legs"] for o in l[:3] for x in [o] + list(o.children_recursive)] + [bpy.data.objects[f"{n}{200 + i}{sx}"] for n in ("legtop", "legjoint") for sx in (-1, 1)], on)
# --- おどろいた顔（丸い口＋上がったまゆ） ---
WOW = []
for i in range(8):
    hd = bpy.data.objects[f"headroot{200 + i}"]; WOW.append([fsphere(f"wo{i}", .0150, V3((0, .1100, -.0735)), mat("mouth_wow", "#4A1C1E", .6), (1.05, .28, 1.0), hd)] + [_line(f"wb{i}{sx}", hd, [(sx * (.030 + .040 * q / 6), .040 + .010 * math.sin(math.pi * q / 6)) for q in range(7)], mat("eye", "#1E1A18", .35), .0032) for sx in (-1, 1)])
def fc(i, kind):
    face_(i, "n" if kind == "wow" else kind); vis(WOW[i], kind == "wow")
    if kind == "wow": vis(FACE_[i]["base"], False)
# --- 小物（場面ごとに出す） ---
PROPS = {}
def prop(keys, f):
    a = set(bpy.data.objects); f(); L = [o for o in bpy.data.objects if o not in a]
    for k in keys.split(","): PROPS.setdefault(k, []).extend(L)
    return L
YOBI = [o for o in bpy.data.objects if o.name.startswith(("nu0", "nu1", "nu2", "nu3"))]      # もとから部屋にあるぬいぐるみは、この3本では出さない（主役のぬいぐるみと見分けがつかなくなる）
NUI = [("nqk", "#B9783F", "#EBCFA0", "kuma"), ("nqu", "#F2B8C2", "#FFF3EE", "usagi"), ("nqc", "#8FB8DE", "#F7F3E8", "kuma")]; NUO = []
for n, c, c2, e_ in NUI: a = set(bpy.data.objects); nui(n, (0, 0, -60), 0, c, c2, 1.0, e_); NUO.append([o for o in bpy.data.objects if o not in a])
def nu(j, p, a=0.0, k=1.0): e = bpy.data.objects[NUI[j][0]]; e.location = V3(p); e.rotation_euler = (0, 0, a); e.scale = (k,) * 3
def nu_seat(j, k, s): nu(j, TC[k] + Rz(s) @ V3((0, -.70, 0)) + V3((0, 0, FL + .165)), math.pi + s * math.pi / 2, 1.18)      # こたつの席に座らせる（顔は天板の上に出る）
SHX = (-1.46, -1.10, -.74); SHZ = FL + 1.50
def nu_shelf(*js):
    for j in js: nu(j, (SHX[j], Y1 - .20, SHZ + .018), 0, .74)
TANA = [bbox("tn0", (1.16, .26, .035), V3((-1.10, Y1 - .15, SHZ)), WD, r=.08)] + [bbox(f"tn{sx}", (.03, .20, .14), V3((-1.10 + sx * .46, Y1 - .12, SHZ - .08)), WDD, r=.1) for sx in (-1, 1)]      # テレビの上の棚
def hold(i, off=(0, .004, .072), rz=0.0, show=False, side="R", rx=0.0):
    """スマホを、手の本当の場所に付ける（show＝画面を相手の側へ）"""
    a = PHONE[i][0]; a.location = HAND(i, side) + V3(off); a.rotation_euler = (math.radians(rx), 0, math.radians(rz)); a.children[0].rotation_euler[2] = math.pi if show else 0; vis(PHONE[i], True)
from mathutils import Euler
for i in range(8):      # こたつの天板に隠れないよう、スマホは胸の高さで持つ
    PHONE[i][0].location.z += .085
PH0 = [(PHONE[i][0].location.copy(), PHONE[i][0].rotation_euler.copy()) for i in range(8)]
MEMO = prop("gonin.kotae", lambda: (bbox("me1", (.105, .010, .140), V3((0, 0, 0)), M_WHITE, parent=RT(4), r=.04), bbox("me2", (.105, .014, .016), V3((0, 0, .066)), pmat("n_red", "#C8322B", .5, .05), parent=RT(4), r=.1), cyl_p("me3", .0055, .135, V3((0, 0, 0)), pmat("pg", "#1F7A4D", .35, .05), RT(4), (math.radians(35), 0, math.radians(-25)))))
prop("gonin.naisho", lambda: (cyl_p("sy0", .0125, .055, V3((0, 0, 0)), PEOPLE[NM[4]]["body"]["R"]["hand"].data.materials[0], RT(4)), fsphere("sy1", .0125, V3((0, 0, 0)), PEOPLE[NM[4]]["body"]["R"]["hand"].data.materials[0], (1, 1, 1), RT(4))))
def big_tile(name, code, k=1.0): o = bpy.data.objects.new(name, deck_mesh(code, BK_A)); add(o); o.scale = (k,) * 3; return o
KIRU = prop("gonin.chigau", lambda: big_tile("kiru", "m5r"))[0]
MOCHI = prop("sasou.sawaru", lambda: big_tile("mochi_t", "z6", 1.7))[0]
def heikin():      # 壁に貼った、自分で書いた紙
    e = koro("hk", (-1.10, Y1 - .035, FL + 1.60), 0); bbox("hk1", (1.06, .010, .40), V3((0, 0, 0)), M_WHITE, parent=e, r=.02); o = fit(text3d("hk2", "平均2.3着", V3((0, -.010, 0)), .3, pmat("sumi", "#1C1A18", .7), ext=.002), .90); o.parent = e; [bbox(f"hk3{sx}", (.07, .012, .028), V3((sx * .50, -.002, .185)), pmat("tape", "#F2C230", .6, .03), (0, sx * .6, 0), e, r=.1) for sx in (-1, 1)]
prop("line.game", heikin)
T0 = TC[0] + V3((0, 0, TOP))
def kami_():      # こたつの上の、スコア表の紙と、正の字（1画目だけ）のメモ・えんぴつ
    for j, (x, y, a) in enumerate(((-.27, .02, 9), (.25, .10, -12), (.20, -.22, 5))): o = bpy.data.objects.new(f"ks_{j}", me_); add(o); o.location = T0 + V3((x, y, .004 + j * .002)); o.rotation_euler = (0, 0, math.radians(a + 180)); o.scale = (.86,) * 3
    bbox("mm1", (.17, .21, .003), T0 + V3((-.03, -.28, .012)), M_WHITE, (0, 0, .08), r=.02); bbox("mm2", (.085, .008, .001), T0 + V3((-.03, -.27, .0145)), M_WIRE, (0, 0, .08), r=.2); cyl_p("mm3", .0055, .15, T0 + V3((.10, -.33, .012)), pmat("pg", "#1F7A4D", .35, .05), None, (math.radians(90), 0, .5))
prop("line.hiraku,line.yatta,line.ap_calc", kami_)
def neko(p, a):
    """紙の上で丸くなっているねこ（三毛）"""
    e = koro("neko", p, a); w, o_, b = pmat("nk_w", "#FBF7EF", .95, .05, 60, .2), pmat("nk_o", "#E8923C", .95, .05, 60, .2), pmat("nk_b", "#3A3230", .95, .05, 60, .2); fsphere("nk1", .150, V3((0, 0, .078)), w, (1.35, 1.0, .62), e); fsphere("nk2", .090, V3((.075, .02, .125)), o_, (1.2, 1.15, .50), e); fsphere("nk3", .070, V3((-.02, .075, .118)), b, (1.3, .9, .55), e)
    H = V3((-.155, -.075, .165)); fsphere("nk4", .086, H, w, (1.08, .95, .92), e); fsphere("nk5", .055, H + V3((.038, .030, .045)), o_, (1.0, 1.0, .75), e); fsphere("nk6", .050, H + V3((-.045, .034, .042)), b, (.9, 1.0, .75), e)
    for sx, m in ((-1, b), (1, o_)): fsphere(f"nke{sx}", .030, H + V3((sx * .050, .008, .082)), m, (.85, .45, 1.25), e); curve_line(f"nky{sx}", [H + V3((sx * .034 + .016 * u, -.082 + .010 * u * u, -.002 - .008 * (1 - u * u))) for u in (-1, -.5, 0, .5, 1)], .0030, pmat("sumi", "#1C1A18", .7)).parent = e
    fsphere("nkn", .0085, H + V3((0, -.086, -.018)), pmat("nk_p", "#EE8E9B", .5), (1.3, .6, .8), e); curve_line("nkt", [V3((.20 - .02 * math.cos(q * .5) - .030 * q, -.06 - .085 * math.sin(q * .34), .045)) for q in range(9)], .021, o_).parent = e; [fsphere(f"nkf{sx}", .030, V3((-.130 + sx * .042, -.145, .030)), w, (.9, 1.3, .7), e) for sx in (-1, 1)]
prop("line.yatta", lambda: neko(T0 + V3((.24, -.10, .008)), .15))
prop("sasou.app", lambda: (mikan("sam", T0 + V3((-.16, -.12, 0)), 6), [cyl_p(f"say{j}", .030, .06, T0 + V3((x, y, .03)), pmat("yunomi", "#3F6F7F", .4, .1)) for j, (x, y) in enumerate(((.04, .28), (.30, -.06)))]))
SPOT = bpy.data.lights.new("spot5", "SPOT"); SPOT.energy = 0; SPOT.spot_size = math.radians(30); SPOT.spot_blend = .5; SPOT.color = hexc("#FFF2D0")[:3]; SPOT.shadow_soft_size = .08; so_ = bpy.data.objects.new("spot5", SPOT); add(so_); so_.location = (.62, -1.05, FL + 2.45); so_.rotation_euler = (V3((.50, -.30, 1.15)) - V3(so_.location)).to_track_quat("-Z", "Y").to_euler()
PLIT = bpy.data.lights.new("plit", "POINT"); PLIT.energy = 0; PLIT.color = hexc("#BFE6FF")[:3]; PLIT.shadow_soft_size = .05; pl_ = bpy.data.objects.new("plit", PLIT); add(pl_)      # スマホの光
# --- 別の家の部屋（来られなかった人・その夜の友達）: ソファ・窓・スタンド。正面は -y ---
def heya(tag, O_, wall, sofa, cush, night):
    wl, sf, cs, wd = pmat(tag + "wl", wall, .9, .04, 3, .04), pmat(tag + "sf", sofa, .92, .06, 40, .12), pmat(tag + "cs", cush, .95, .06, 40, .15), pmat(tag + "wd", "#B98F62", .5, .2, 10, .2, dark="#8A6540"); B_ = lambda n, s, p, m, r=.04, rot=(0, 0, 0): bbox(tag + n, s, O_ + V3(p), m, rot, r=r)
    B_("fl", (7, 6, .1), (0, -.6, -.05), wd, .001); B_("bw", (7, .1, 6.4), (0, 1.25, 3.2), wl, .001); B_("bb", (7, .03, .10), (0, 1.19, .05), M_WHITE, .05); B_("rg", (2.5, 1.35, .012), (0, -.42, .008), pmat(tag + "rg", cush, 1, .06, 60, .2), .06)
    B_("s1", (1.86, .74, .34), (0, .55, .33), sf, .16); B_("s2", (1.86, .22, .62), (0, .88, .80), sf, .16); [B_(f"s3{sx}", (.22, .78, .46), (sx * .92, .55, .46), sf, .16) for sx in (-1, 1)]; [B_(f"s4{sx}", (.78, .60, .14), (sx * .395, .46, .545), sf, .22) for sx in (-1, 1)]; B_("cu", (.40, .16, .38), (.60, .66, .80), cs, .22, (math.radians(-14), 0, .1))
    WX, WZ = -1.35, 1.98; B_("w0", (1.30, .04, 1.30), (WX, 1.185, WZ), M_WHITE, .02); B_("w1", (1.18, .05, 1.18), (WX, 1.18, WZ), glow(tag + "sky", "#14264A" if night else "#2E4F86", .55), .005); [B_(f"w2{q}", s_, (WX, 1.150, WZ), M_WHITE, .02) for q, s_ in enumerate(((.035, .03, 1.18), (1.18, .03, .035)))]; r = random.Random(len(tag))
    for q in range(26): B_(f"w3{q}", (.030, .056, .036), (WX - .52 + .115 * (q % 10) + r.uniform(-.01, .01), 1.178, WZ - .54 + .10 * (q // 10) + r.uniform(-.01, .01)), glow("sg_win", "#FFD98A", 2.2), .05)
    fsphere(tag + "mo", .055, O_ + V3((WX + .34, 1.150, WZ + .36)), glow("sg_moon", "#FFF6D8", 2.6), (1, .2, 1)); [curve_line(f"{tag}ct{sx}{q}", [O_ + V3((WX + sx * (.70 + .055 * q) + .012 * math.sin(z * 9), 1.13, WZ + .76 - z)) for z in [w * .12 for w in range(15)]], .030, cs) for sx in (-1, 1) for q in range(4)]
    cyl_p(tag + "l1", .018, 1.42, O_ + V3((1.36, .72, .71)), STEEL); cyl_p(tag + "l2", .15, .03, O_ + V3((1.36, .72, .015)), STEEL); lathe(tag + "l3", [(.215, 0), (.145, .27), (.140, .27), (.210, 0)], O_ + V3((1.36, .72, 1.40)), glow(tag + "shade", "#FFE3B0", .35 if night else 1.7), 32)
    B_("t1", (.46, .40, .035), (-1.34, .42, .50), wd, .08); [cyl_p(f"{tag}t2{a}{b}", .016, .48, O_ + V3((-1.34 + a * .18, .42 + b * .15, .24)), wd) for a in (-1, 1) for b in (-1, 1)]; mikan(tag + "mk", O_ + V3((-1.40, .46, .518)), 6)
    B_("c1", (.21, .09, .115), (-1.22, .34, .575), M_WIRE, .12); o = text3d(tag + "c2", "2:13" if night else "7:40", O_ + V3((-1.22, .291, .575)), .205, glow("sg_clk", "#8CFFB0", 3.0), ext=.001)
    a = bpy.data.lights.new(tag + "A", "AREA"); a.size = 2.6; a.energy = 34 if night else 130; a.color = hexc("#6FA0FF" if night else "#FFE8C8")[:3]; q = bpy.data.objects.new(tag + "A", a); add(q); q.location = O_ + V3((-1.0, -2.6, 2.9)); q.rotation_euler = (O_ + V3((0, .5, .9)) - q.location).to_track_quat("-Z", "Y").to_euler()
    b = bpy.data.lights.new(tag + "B", "POINT"); b.energy = 0 if night else 22; b.color = hexc("#FFD49A")[:3]; b.shadow_soft_size = .12; q = bpy.data.objects.new(tag + "B", b); add(q); q.location = O_ + V3((1.36, .60, 1.48))
OK_, OY = V3((0, -20, 0)), V3((12, -20, 0)); prop("sasou.konai", lambda: heya("ko", OK_, "#E9E1D2", "#D9A441", "#3F8F86", False)); prop("sasou.yoru", lambda: heya("yo", OY, "#5A6B86", "#4A6FA5", "#D9728A", True))
def sofa(i, O_, face, hands, nod=-.05, turn=0.0):
    """ソファに座らせる（1.15倍・足はぶらぶら）"""
    q = PEOPLE[NM[i]]; k = 1.15; r = q["root"]; legs(i, True); r.scale = (k,) * 3; r.rotation_euler = (0, 0, FR); r.location = O_ + V3((0, .30, .02)) + V3((0, -.8 * k, -SIT_DROP * k)); legs_pose(q, 1); pose_body(q["body"], *hands); fc(i, face); q["body"]["head"].rotation_euler[0] += nod; q["body"]["head"].rotation_euler[2] = turn
# --- 人の置き方 ---
def sit_(i, k, s, face="n", hands=None, turn=0.0, nod=0.0):
    p, th = TC[k] + Rz(s) @ V3((0, -.8 + SHIFT, 0)), s * math.pi / 2; B = put_person(i, p, th, 0, 1, None, hands or (V3(PEOPLE[NM[i]]["body"]["R"]["rest"]), None)); fc(i, face); B["head"].rotation_euler[2] = turn; B["head"].rotation_euler[0] += nod; legs(i, False); vis([LAPS[k, s]], True); vis(PHONE[i], hands is HOLDP)
def stand_(i, x, y, th=FR, face="smile", hands=None, turn=0.0, nod=0.0, z=0.0): B = put_person(i, V3((x, y, 0)), th, FL + z, 0, None, hands or STAND); fc(i, face); B["head"].rotation_euler[2] = turn; B["head"].rotation_euler[0] += nod; vis(PHONE[i], hands is HOLDP)
def th_(a, b): return facing(V3((*a, 0)), V3((*b, 0)))
def look_at(i, w, lim=1.0):
    """頭だけを、世界の場所 w へ向ける"""
    r = RT(i); p = r.matrix_basis @ V3((0, -.8, 0)); d = V3(w) - p; a = (math.atan2(-d.x, d.y) - r.rotation_euler[2] + math.pi) % math.tau - math.pi; PEOPLE[NM[i]]["body"]["head"].rotation_euler[2] = max(-lim, min(lim, a))
def four(k=0, faces=("smile", "joy", "smile", "joy"), base=0):
    for s in range(4): sit_(base + s, k, s, faces[s])
REACH = (TB(.10, -.30, TOP + .11), None)
# 友達を麻雀にさそう方法（A＝主人公・B＝友達・C D＝友達の友達）
def s_hitori(): sit_(0, 0, 2, "worry", (TB(.04, -.36, TOP + .10), None), turn=.42, nod=-.10); nu_seat(0, 0, 3); nu_seat(1, 0, 1); nu_seat(2, 0, 0)
def s_app(): sit_(0, 0, 2, "joy", HOLDP, nod=-.12, turn=-.12); sit_(1, 0, 1, "joy", HOLDP, nod=-.10); nu_seat(1, 0, 3); nu(0, (1.10, -2.34, FL), .35, 1.05); nu(2, (-1.22, -2.30, FL), -.35, 1.05)
def s_sawaru():
    sit_(1, 0, 2, "wow", (V3((.175, -.620, 1.245)), None), turn=.10); sit_(0, 0, 1, "joy", (TB(.05, -.28, TOP + .10), None), turn=-.45); MOCHI.location = RT(1).matrix_basis @ (HAND(1) + V3((0, .014, .062))); MOCHI.rotation_euler = (math.radians(84), 0, .12); nu_shelf(2); nu_seat(1, 0, 3); nu(0, (1.16, -2.34, FL), .35, 1.05)
def s_yoru(): sofa(1, OY, "joy", HOLDP, -.14); vis(PHONE[1], True); w = RT(1).matrix_basis @ V3((0, -.50, 1.10)); pl_.location = w; PLIT.energy = 11
def s_f2():
    sit_(0, 0, 2, "joy", REACH); sit_(1, 0, 3, "joy", (V3((.24, -.70, 1.42)), None), turn=-.55); stand_(2, .98, -.62, th_((.98, -.62), (-.4, -3.4)), "smile", (UPR, L0)); stand_(3, 1.50, -.98, th_((1.50, -.98), (0, -3.6)), "joy", (R0, UPL)); nu_shelf(0, 2); nu(1, (-1.30, -2.25, FL), -.4, 1.05)
def s_f8(): four(); four(1, base=4, faces=("joy", "smile", "joy", "smile")); nu_shelf(0, 1, 2)
def s_konai(): sofa(4, OK_, "wow", (V3((.085, -.590, .985)), V3((-.215, -.640, 1.06))), -.10); hold(4, (-.012, .004, .070), 8, False, "R", -30); m = bpy.data.objects["mkte"]; m.location = HAND(4, "L") + V3((0, .02, .052))
prop("sasou.konai", lambda: fsphere("mkte", .036, V3((0, 0, 0)), pmat("mikan", "#F08A1C", .5, .08, 60, .12), (1, 1, .85), RT(4)))
def s_end():
    for i in range(8): j = i % 4; stand_(i, (j - 1.5) * .60 + (-.15 if i < 4 else .15), -2.10 if i < 4 else -1.28, FR + (j - 1.5) * .05, "joy" if i % 2 else "smile", ((UPR, L0), (R0, UPL), (UPR, UPL), (R0, UPL))[j] if i < 4 else (UPR, UPL) if i % 2 else (UPR, L0))
    [nu(k, ((k - 1) * .62 - .15, -2.62, FL), (1 - k) * .10, 1.10) for k in range(3)]      # はじめの相手だったぬいぐるみ3つも、いちばん前に並ぶ
# 5人いたら（E＝5人目）
def g_go(): four(); stand_(4, -1.08, -2.22, th_((-1.08, -2.22), (.15, -4.8)), "joy", (UPR, UPL))
def g_hima(): four(faces=("joy", "smile", "joy", "smile")); stand_(4, 1.10, -2.16, th_((1.10, -2.16), (.1, -4.8)), "n", (V3((.118, -.705, .84)), V3((-.118, -.705, .84))), turn=.18, nod=.30)
def g_miru(): four(faces=("n", "n", "smile", "n")); stand_(4, .52, -.30, th_((.52, -.30), (.08, -1.5)), "n", (V3((.05, -.60, 1.14)), L0), nod=-.26); look_at(4, (0, -1.0, 0)); SPOT.energy = 260
def g_chigau():
    four(faces=("n", "n", "n", "n")); w = TC[0] + Rz(2) @ V3((-.0050, -.206, TOP + .002)); KIRU.location = w; KIRU.rotation_euler = (0, 0, FR); q = Rz(2) @ V3((0, 0, 0)); sit_(2, 0, 2, "n", (TB(-.002, -.245, TOP + .055), None), nod=-.12); stand_(4, .52, -.30, th_((.52, -.30), (.08, -1.5)), "wow", (V3((.12, -.60, 1.16)), V3((-.12, -.60, 1.16))), nod=-.18); look_at(4, (0, -1.0, 0))
def g_kotae():
    four(faces=("n", "n", "smile", "n")); stand_(4, .56, -.34, th_((.56, -.34), (.20, -3.2)), "joy", (V3((.045, -.545, 1.07)), V3((-.060, -.560, 1.02))), nod=-.12); h, h2 = HAND(4, "L"), HAND(4)
    for n, d in (("me1", (0, .012, .050)), ("me2", (0, .012, .116))): bpy.data.objects[n].location = h + V3(d); bpy.data.objects[n].rotation_euler = (math.radians(-22), 0, 0)
    bpy.data.objects["me2"].location = h + V3((0, .036, .111)); bpy.data.objects["me3"].location = h2 + V3((-.010, .012, .035))
def g_naisho():
    four(faces=("n",) * 4); stand_(4, .56, -.34, th_((.56, -.34), (.15, -3.2)), "smile", (V3((.030, -.640, 1.150)), L0)); p = HAND(4)
    for n, dz in (("sy0", .052), ("sy1", .080)): bpy.data.objects[n].location = p + V3((0, .008, dz))
    for i in range(4): look_at(i, (.56, -.34, 0), 1.15)
def g_koutai():
    for i, s in ((1, 1), (2, 2), (3, 3)): sit_(i, 0, s, "smile")
    sit_(4, 0, 0, "smile"); stand_(0, -1.08, -2.20, th_((-1.08, -2.20), (.20, -4.8)), "joy", (UPR, L0))
def g_toriai():
    for i, x, y, f, h, t in ((1, -.70, -.40, "joy", (UPR, L0), .30), (3, -.34, -.12, "smile", (UPR, UPL), .15), (4, .02, -.42, "joy", (UPR, UPL), 0), (2, .38, -.12, "joy", (R0, UPL), -.15), (0, .74, -.40, "smile", (R0, UPL), -.30)): stand_(i, x, y, FR + x * .35, f, h, turn=t)
def g_end():
    for j, i in enumerate((0, 1, 4, 2, 3)): stand_(i, (j - 2) * .54, -2.0 + .12 * abs(j - 2), FR - (j - 2) * .08, "joy" if j in (1, 2, 4) else "smile", ((UPR, L0), (UPR, L0), (UPR, UPL), (R0, UPL), (R0, UPL))[j])
# LINEに埋もれたスコア表（A＝成績が分からない人・B＝点数を入れていた友達）
def l_game(): sit_(0, 0, 2, "joy", HOLDP, nod=.04); PLIT.energy = 1.2; pl_.location = RT(0).matrix_basis @ V3((0, -.48, 1.10))
def l_tomo(): four(faces=("n",) * 4); [setattr(PEOPLE[NM[i]]["body"]["head"], "rotation_euler", (math.radians(8) + n_, 0, a)) for i, a, n_ in ((0, .85, .12), (1, .80, .20), (2, -.70, .22), (3, -.85, .10))]
def l_hiraku(): sit_(0, 0, 2, "worry", (V3((.175, -.665, 1.27)), V3((-.175, -.665, 1.27))), nod=-.26)
def l_calc(): sit_(0, 0, 2, "wow", turn=-.42); sit_(1, 0, 1, "joy", (V3(PEOPLE[NM[1]]["body"]["R"]["rest"]), V3((-.225, -.610, 1.235))), turn=.12); hold(1, (0, .006, .072), 50, True, "L")
def l_yatta(): sit_(0, 0, 2, "joy", (UPR, UPL)); sit_(1, 0, 1, "joy", (V3(PEOPLE[NM[1]]["body"]["R"]["rest"]), UPL), turn=.22)
def l_neko(): sit_(0, 0, 2, "smile"); vis(PROPS["line.yatta"], True)
def l_end():
    for i in range(4): stand_(i, (i - 1.5) * .60, -2.0 + .10 * abs(i - 1.5), FR - (i - 1.5) * .06, "joy" if i % 2 else "smile", (V3((.20, -.66, 1.18)), UPL) if i < 2 else (UPR, V3((-.20, -.66, 1.18)))); hold(i, (0, .012, .076), 0, True, "R" if i < 2 else "L")
# 全自動卓の歴史の、昔の2場面（この部屋のこたつで、手で積む）
ST0 = [bpy.data.objects[f"stK0{i}"] for i in range(136)]; ST00 = [(o.location.copy(), o.rotation_quaternion.copy()) for o in ST0]
def put_t(i, p, q): ST0[i].rotation_quaternion = q; ST0[i].location = TC[0] + V3(p) - q @ V3((0, 0, TT / 2))
def r_te():
    """4人が両手で、牌をまぜる（重ならない並び。半分は裏向き）"""
    G_ = sorted(((x - 5.5) * .056, (y - 5.5) * .056) for x in range(12) for y in range(12)); G_ = sorted(G_, key=lambda v: v[0] ** 2 + v[1] ** 2)[:136]; r = random.Random(3); idx = list(range(136)); r.shuffle(idx)
    for i, (x, y) in zip(idx, G_): put_t(i, (x + r.uniform(-.004, .004), y + r.uniform(-.004, .004), TOP + TT / 2 + .001), Quaternion((0, 0, 1), r.uniform(0, 6.28)) @ (Q180 if r.random() < .55 else Quaternion()))
    for s in range(4): a = s * 1.7; sit_(s, 0, s, ("smile", "joy", "smile", "n")[s], (TB(.13 + .03 * math.cos(a), -.265 + .03 * math.sin(a), TOP + .060), TB(-.12 + .03 * math.cos(a + 2), -.265 + .03 * math.sin(a + 2), TOP + .060)), nod=-.10)
def r_ikasama():
    """ほかの人は山を積み終えた。奥の1人だけ、表向きの牌から選んで積んでいる（とぼけた顔で、口笛）。手前の席は見ている人の席＝だれも座らせない（大きな頭が卓をかくす）"""
    P_t, Q_t = walls(TOP); r = random.Random(4); n = 0
    for i in range(136):
        p, q = V3(P_t[i]), Quaternion(Q_t[i]); l = Rz(2).inverted() @ p
        if abs(l.y + WY) < .03 and l.x > -.02: put_t(i, Rz(2) @ V3((.02 + (n % 5) * .046, -.155 + (n // 5) * .050, TOP + TT / 2 + .001)), Rz(2) @ Quaternion((0, 0, 1), r.uniform(-.5, .5))); n += 1      # まだ積んでいない牌は、表向きで手元に
        else: put_t(i, p, q)
    sit_(1, 0, 1, "joy", turn=-.75); sit_(3, 0, 3, "smile", turn=.80); sit_(2, 0, 2, "joy", (TB(.085, -.285, TOP + .115), TB(-.12, -.30, TOP + .065)), turn=.22); vis(FACE_[2]["open"], False); vis(WOW[2][:1], True); h = RT(2).matrix_basis @ (HAND(2) + V3((0, .010, .030))); SIKO.location = h; SIKO.rotation_euler = (math.radians(70), 0, FR + .1)
SIKO = prop("rekishi.ikasama", lambda: big_tile("siko", "z7", 1.9))[0]
NEAR = ((.20, -4.15, 2.05), (0, -1.12, 1.04), 72, 5.6)
#        (置き方, カメラ (場所, 見る所, レンズ, しぼり), 牌を出す卓, 部屋の明るさ)
STILL = {"sasou.hitori": (s_hitori, ((.52, -4.05, 2.35), (.0, -1.20, .98), 66, 5.6), (0,), .62), "sasou.app": (s_app, ((.10, -4.75, 2.20), (0, -1.42, .92), 60, 5.6), (), 1), "sasou.sawaru": (s_sawaru, ((-.30, -4.05, 2.05), (.08, -1.12, 1.04), 68, 5.6), (0,), 1), "sasou.yoru": (s_yoru, (OY + V3((-.55, -3.05, 1.50)), OY + V3((-.22, .45, 1.12)), 60, 4), (), .5),
         "sasou.f2": (s_f2, ((.10, -4.90, 2.55), (.26, -1.15, .98), 58, 5.6), (0,), 1), "sasou.f8": (s_f8, ((.80, -4.70, 4.35), (.0, .05, .80), 56, 8), (0, 1), 1), "sasou.konai": (s_konai, (OK_ + V3((.42, -2.95, 1.55)), OK_ + V3((-.10, .45, 1.10)), 60, 4), (), .5), "sasou.ap_end": (s_end, ((.0, -5.75, 2.75), (-.06, -1.45, 1.22), 58, 7), (), 1),
         "gonin.go": (g_go, ((.05, -5.0, 2.45), (-.22, -1.42, .95), 54, 5.6), (0,), 1), "gonin.hima": (g_hima, ((-.05, -4.95, 2.35), (.24, -1.42, .98), 54, 5.6), (0,), 1), "gonin.miru": (g_miru, ((-.30, -1.84, 2.12), (.16, -.62, 1.02), 38, 5.6), (0,), .50), "gonin.chigau": (g_chigau, ((-.10, -1.82, 2.16), (.16, -.70, .98), 38, 5.6), (0,), 1),
         "gonin.kotae": (g_kotae, ((.02, -1.84, 2.06), (.28, -.56, 1.06), 40, 5.6), (0,), 1), "gonin.naisho": (g_naisho, ((-.16, -3.35, 3.05), (.14, -1.00, .98), 62, 6.3), (0,), 1), "gonin.koutai": (g_koutai, ((.10, -5.0, 2.55), (-.22, -1.42, .93), 54, 5.6), (0,), 1), "gonin.toriai": (g_toriai, ((.0, -4.25, 2.35), (0, -.88, 1.06), 64, 5.6), (0,), 1), "gonin.ap_end": (g_end, ((0, -5.7, 1.85), (0, -1.85, 1.08), 62, 6), (), 1),
         "line.neko": (l_neko, ((-.30, -2.55, 1.72), (.20, -1.42, .84), 74, 5.6), (), 1),      # トークに並ぶ写真の中の、1枚だけのねこ（talk_shot.py に渡す）
         "line.game": (l_game, ((.95, -3.75, 1.62), (-.14, -.90, 1.26), 66, 8), (), .34), "line.tomo": (l_tomo, ((.40, -4.20, 2.65), (0, -1.22, .98), 62, 5.6), (0,), 1), "line.hiraku": (l_hiraku, ((-.36, -3.65, 2.30), (0, -1.10, .98), 68, 5.6), (), .8), "line.ap_calc": (l_calc, ((-.40, -4.05, 2.05), (.20, -1.12, 1.03), 68, 5.6), (), 1), "line.yatta": (l_yatta, ((-.22, -4.20, 2.20), (.10, -1.20, 1.03), 64, 5.6), (), 1), "line.ap_end": (l_end, ((0, -5.5, 1.85), (0, -1.9, 1.10), 62, 6), (), 1)}
STILL.update({"rekishi.te": (r_te, ((.30, -3.35, 3.45), (0, -1.34, .82), 60, 6.3), (0,), 1), "rekishi.ikasama": (r_ikasama, ((-.16, -2.75, 2.06), (.02, -.80, .98), 50, 5.6), (0,), 1)})
OSHO += [o for o in bpy.data.objects if o.name.startswith(("kj", "sanbo", "mochi", "dai")) and o.name != "mochi_t"]; OUT0 = [o for o in bpy.data.objects if o.name.startswith(("ko", "yo")) and o.type == "LIGHT"]
LIG = [(o, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT" and o not in OUT0 and o.name not in ("spot5", "plit", "keyl")]
def before(nm):
    """場面 nm の部屋（飾り・明かり・小物）にして、全員を片づける。このあと、人を置く"""
    pose2(TS[nm2i["watch"]] + .3); _, (loc, tgt, lens, fs), tl, dim = STILL[nm]; away_ = nm in ("sasou.yoru", "sasou.konai"); row = nm.endswith("ap_end"); SPOT.energy = PLIT.energy = 0
    for k, L in PROPS.items(): vis(L, False)
    [(setattr(o, "location", p), setattr(o, "rotation_quaternion", q)) for o, (p, q) in zip(ST0, ST00)]; vis(PROPS.get(nm, ()), True); vis(KOT[0], not row); vis(list(LAPS.values()), False); vis(YOBI, False); vis(TANA, nm.startswith("sasou")); vis([o for e in NUO for o in e], nm.startswith("sasou")); [nu(j, (0, 0, -60)) for j in range(3)]
    for i in range(8):
        PEOPLE[NM[i]]["root"].scale = (1, 1, 1); legs(i, True); put_person(i, V3((0, 0, 0)), 0, 0, 0); RT(i).location = (0, 0, -60); vis(PHONE[i], False); vis(CARRY[i], False); vis(WOW[i], False); ZB[i].location = (0, 0, -50)
        PHONE[i][0].location, PHONE[i][0].rotation_euler = PH0[i]; PHONE[i][0].children[0].rotation_euler[2] = 0
    vis(OSHO, False); hi = loc[2] >= 3; vis([o for o in CEIL if o.type != "LIGHT"], not hi); vis([o for o in bpy.data.objects if o.name.startswith(("ks0", "ks1", "ksp", "ksb", "ksc"))], not hi); vis([o for o in bpy.data.objects if o.name.startswith("ksb")], not hi and dim > .4)
def after(nm, dim=None):
    """人を置いたあとの、卓の牌と明かり。dim＝部屋の明るさ（動かす時だけ渡す）"""
    _, _, tl, d_ = STILL[nm]; dim = d_ if dim is None else dim; away_ = nm in ("sasou.yoru", "sasou.konai"); [vis(KTM[k], k in tl) for k in (0, 1)]; vis(KOT[1], nm == "sasou.f8")
    if nm != "sasou.f8": vis([LAPS[1, s] for s in range(4)], False)
    for o, e in LIG: o.data.energy = e * dim if e else o.data.energy
    KEYL.energy = 0 if away_ else 60 * dim
def heads_():
    """人（A〜H）の頭の場所。コマの .json に残す（ふきだしの置き場）"""
    o = {}
    for i in range(8):
        v = _wc(sc, cam, PEOPLE[NM[i]]["body"]["head"].matrix_world.translation + V3((0, 0, .26)))
        if v.z > 0 and 0 < v.x < 1 and 0 < v.y < 1: o["ABCDEFGH"[i]] = [round(v.x, 3), round(1 - v.y, 3)]
    return o
def still(nm):
    f, (loc, tgt, lens, fs), _, _ = STILL[nm]; before(nm); f(); after(nm); loc, tgt = V3(loc), V3(tgt); cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = lens * WIDE; cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = fs; bpy.context.view_layer.update(); bodies_check(PEOPLE); return heads_()
if arg("--timeline", ""):      # 動画（--video sasou|gonin|line と、daihon.py --timeline の出力）。動きは sasou_v.py
    from ugoki import *
    for f_ in ("daihon3d.py", "sasou_v.py"): exec(compile(open(os.path.join(HERE, f_), encoding="utf-8").read(), f_, "exec"))
    sys.exit(0)
ask = (arg("--frames", "") or ",".join(STILL)).split(",")
for nm in [n for n in STILL if n in ask or n.split(".")[0] in ask]:
    v_, k_ = nm.split("."); os.makedirs(os.path.join(OUT, v_), exist_ok=True); o = still(nm); fp = os.path.join(OUT, v_, k_ + ".png"); json.dump(o, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", nm, flush=True)

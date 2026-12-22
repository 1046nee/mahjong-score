# -*- coding: utf-8 -*-
"""家の居間（hachinin3d.py）を使う動画の、構成を確かめる静止画。scene.py --scene sasou。
l_…＝「LINEに埋もれたスコア表」（同 6）
s_…＝「友達を麻雀にさそう方法」（docs/video-sokode.md の9）／g_…＝「5人いたら、これがいい」（同 2）
--frames に場面の名前をカンマで並べる（無ければ全部）。出力は <名前>.png と、頭の場所の <名前>.json（人は A〜H）
"""
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hachinin3d.py"), encoding="utf-8").read(); OSHO = []; assert _s.count("    oshogatsu(); tray(") == 1; _s = _s.replace("    oshogatsu(); tray(", "    _b0 = set(bpy.data.objects); oshogatsu(); OSHO.extend(o for o in bpy.data.objects if o not in _b0); tray(")      # お正月の飾りは、ふだんの集まりの動画では隠す
exec(compile(_s[:_s.index("NF2 = int(TS[-1] * FPS)")], "hachinin3d.py", "exec"))
from bpy_extras.object_utils import world_to_camera_view as _wc
nm2i = {s_[0]: i for i, s_ in enumerate(SHOTS)}; HOLDP = (V3((.075, -.575, 1.06)), V3((-.075, -.575, 1.06)))
for i in range(8):      # こたつの天板に隠れないよう、スマホは胸の高さで持つ
    for o in PHONE[i]: o.location.z += .085; UP1 = (V3((.25, -.74, 1.45)), None); FR = math.pi
KTM = [[o for o in KOT[k] if o.name.startswith(("st", "deck", "wl"))] for k in (0, 1)]
def legs(i, on): vis([x for l in PEOPLE[NM[i]]["legs"] for o in l[:3] for x in [o] + list(o.children_recursive)], on)      # 座る人の脚は、ふとんの中（外に出て見えないように隠す）
def st_(k, s, dy=0.0): return TC[k] + Rz(s) @ V3((0, -.8 + SHIFT - dy, 0)), s * math.pi / 2
def sit_(i, k, s, face="n", hands=None, turn=0.0, nod=0.0, dy=0.0):
    p, th = st_(k, s, dy); B = put_person(i, p, th, 0, 1, None, hands or (V3(PEOPLE[NM[i]]["body"]["R"]["rest"]), None)); face_(i, face); B["head"].rotation_euler[2] = turn; B["head"].rotation_euler[0] += nod; ZB[i].location = V3((p.x, p.y, FL + .035)); ZB[i].rotation_euler = (0, 0, th)
    vis(PHONE[i], hands is HOLDP); legs(i, False)
def stand_(i, x, y, th=FR, face="smile", hands=None, turn=0.0, nod=0.0): p = V3((x, y, 0)); B = put_person(i, p, th, FL, 0, None, hands or STAND); face_(i, face); B["head"].rotation_euler[2] = turn; B["head"].rotation_euler[0] += nod; vis(PHONE[i], hands is HOLDP)
def th_(a, b): return facing(V3((*a, 0)), V3((*b, 0)))
def four(k=0, n=4, faces=("smile", "joy", "smile", "joy"), base=0):
    for s in range(n): sit_(base + s, k, s, faces[s])
# --- さそう ---
def s_hitori(): sit_(0, 0, 2, "n", HOLDP, nod=-.1)
def s_app(): sit_(0, 0, 2, "smile", HOLDP, nod=-.05); sit_(1, 0, 1, "joy", HOLDP, turn=-.5)
def s_sawaru(): sit_(0, 0, 2, "smile", (TB(.05, -.28, TOP + .10), None)); sit_(1, 0, 1, "joy", (V3((.22, -.62, 1.22)), None), turn=-.35)
def s_yoru(): sit_(1, 0, 2, "joy", HOLDP, nod=-.05)
def s_f1(): sit_(0, 0, 2, "smile")
def s_f2(): sit_(0, 0, 2, "smile"); sit_(1, 0, 1, "joy")
def s_f4(): four()
def s_f8(): four(); four(1, base=4, faces=("joy", "smile", "joy", "smile"))
def s_konai(): sit_(4, 0, 2, "joy", HOLDP, nod=-.12)
def s_end():
    for i in range(8): j = i % 4; stand_(i, (j - 1.5) * .56 + (-.14 if i < 4 else .14), -2.05 if i < 4 else -1.45, FR, "joy" if i % 2 else "smile", (V3((.25, -.74, 1.45)), STAND[1]) if i < 4 else None)
# --- 5人 ---
def g_5(): four(); stand_(4, -1.05, -2.15, th_((-1.05, -2.15), (.2, -4.6)), "smile", UP1)
def g_hima(): four(faces=("joy", "smile", "joy", "smile")); stand_(4, 1.08, -2.12, th_((1.08, -2.12), (-.2, -4.6)), "worry", turn=.1, nod=.10)
def g_miru(): four(faces=("n",) * 4); stand_(4, .50, -.34, th_((.50, -.34), (.0, -1.5)), "n", (V3((.06, -.60, 1.12)), STAND[1]), nod=.20)
def g_kotae(): four(faces=("n", "n", "smile", "n")); stand_(4, .52, -.34, th_((.52, -.34), (.1, -2.6)), "joy", (V3((.16, -.62, 1.28)), STAND[1]))
def g_koutai():
    for i, s in ((1, 1), (2, 2), (3, 3)): sit_(i, 0, s, "smile")
    sit_(4, 0, 0, "smile"); stand_(0, -1.05, -2.15, th_((-1.05, -2.15), (.3, -4.6)), "smile", UP1)
def g_end():
    for i in range(5): stand_(i, (i - 2) * .52, -1.95 + .12 * abs(i - 2), FR - (i - 2) * .08, "joy" if i in (1, 2, 4) else "smile", (V3((.25, -.74, 1.45)), V3((-.25, -.74, 1.45))) if i == 2 else (V3((.03, -.545, 1.06)), V3((-.03, -.545, 1.06))))
# --- LINEに埋もれたスコア表（同 6） ---
def l_muri(): sit_(0, 0, 2, "worry", HOLDP, nod=.10)
def l_tomo(): sit_(0, 0, 2, "n", HOLDP); sit_(1, 0, 1, "joy", (V3((.22, -.62, 1.30)), None), turn=-.35)
def l_yatta(): sit_(0, 0, 2, "joy", (V3((.25, -.74, 1.45)), V3((-.25, -.74, 1.45)))); sit_(1, 0, 1, "smile", turn=-.4)
NEAR, WIDE_, T1 = ((.20, -4.15, 2.05), (0, -1.12, 1.04), 72, 5.6), ((.35, -4.45, 2.65), (0, -1.05, .98), 62, 5.6), ((.55, -4.25, 2.55), (0, -1.12, 1.00), 62, 5.6)
#        (置き方, カメラ, 牌を出す卓, 部屋の暗さ)
STILL = {"s_hitori": (s_hitori, NEAR, (), .55), "s_app": (s_app, NEAR, (), 1), "s_sawaru": (s_sawaru, ((-.55, -3.75, 2.15), (.08, -1.18, .98), 70, 5.6), (0,), 1), "s_yoru": (s_yoru, ((-.95, -3.95, 1.90), (0, -1.02, 1.05), 72, 5.6), (), .35),
         "s_f1": (s_f1, T1, (0,), 1), "s_f2": (s_f2, T1, (0,), 1), "s_f4": (s_f4, T1, (0,), 1), "s_f8": (s_f8, ((.75, -4.55, 4.35), (0, -.15, .80), 50, 8), (0, 1), 1), "s_konai": (s_konai, ((.75, -3.95, 1.95), (0, -1.02, 1.05), 72, 5.6), (), .6), "s_end": (s_end, ((0, -5.6, 2.15), (0, -1.7, 1.05), 62, 6), (), 1),
         "l_muri": (l_muri, ((-.75, -3.95, 1.90), (0, -1.02, 1.05), 72, 5.6), (), .45), "l_tomo": (l_tomo, NEAR, (), 1), "l_yatta": (l_yatta, NEAR, (), 1),
         "g_5": (g_5, ((.05, -5.2, 2.45), (-.18, -1.35, .95), 50, 5.6), (0,), 1), "g_hima": (g_hima, ((-.05, -5.1, 2.30), (.20, -1.35, .98), 50, 5.6), (0,), 1), "g_miru": (g_miru, ((-.35, -3.95, 2.30), (.12, -.98, 1.05), 66, 5.6), (0,), 1), "g_kotae": (g_kotae, ((-.10, -4.05, 2.20), (.15, -.95, 1.08), 66, 5.6), (0,), 1), "g_koutai": (g_koutai, ((.10, -5.2, 2.60), (-.18, -1.35, .93), 50, 5.6), (0,), 1), "g_end": (g_end, ((0, -5.6, 1.70), (0, -1.8, 1.10), 66, 6), (), 1)}
OSHO += [o for o in bpy.data.objects if o.name.startswith(("kj", "sanbo", "mochi", "dai"))]
LIG = [(o, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT"]
def still(nm):
    pose2(TS[nm2i["watch"]] + .3); f, (loc, tgt, lens, fs), tl, dim = STILL[nm]
    vis(KOT[0], nm not in ("s_end", "g_end"))
    for i in range(8): legs(i, True); put_person(i, V3((0, 0, 0)), 0, 0, 0); PEOPLE[NM[i]]["root"].location = (0, 0, -60); vis(PHONE[i], False); vis(CARRY[i], False); ZB[i].location = (0, 0, -50)
    vis(OSHO, False); vis([o for o in CEIL if o.type != "LIGHT"], loc[2] < 3); vis([o for o in bpy.data.objects if o.name.startswith(("ks", "ksp", "ksb", "ksc"))], loc[2] < 3); f(); [vis(KTM[k], k in tl) for k in (0, 1)]; vis(KOT[1], nm == "s_f8")
    for o, e in LIG: o.data.energy = e * dim if e else o.data.energy
    KEYL.energy = 60 * dim; loc, tgt = V3(loc), V3(tgt); cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = lens * WIDE; cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = fs; bpy.context.view_layer.update(); bodies_check(PEOPLE); o = {}
    for i in range(8):
        v = _wc(sc, cam, PEOPLE[NM[i]]["body"]["head"].matrix_world.translation + V3((0, 0, .26)))
        if v.z > 0 and 0 < v.x < 1 and 0 < v.y < 1: o["ABCDEFGH"[i]] = [round(v.x, 3), round(1 - v.y, 3)]
    return o
for nm in (arg("--frames", "") or ",".join(STILL)).split(","):
    o = still(nm); fp = os.path.join(OUT, nm + ".png"); json.dump(o, open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", nm, flush=True)

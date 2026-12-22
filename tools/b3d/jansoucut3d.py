# -*- coding: utf-8 -*-
"""「雀荘の仕組み」の2本目（2026-12-22 ユーザーの依頼「これらの動画を参考にして」）。scene.py --scene jansoucut。
お手本から学んだこと（真似るのは作り方だけ。題・絵・台詞は別）:
  話  … 困った → じゃあこうしよう → でも… を2〜3秒ごとに続ける。1回の字は5〜10字
  絵  … 手前のぼけた物ごしに見せる／夜の青と灯りの橙の対比／にじむ光／牌の接写／引き→寄り→真上 と大きさを毎回変える
動きは jansou3d.py（1本撮りの版）の「時刻 t の世界」をそのまま借りる。ここで決めるのは 編集（どの時刻を・どの速さで）・カメラ・光 だけ。
"""
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jansou3d.py"), encoding="utf-8").read()
exec(compile(_src[:_src.index('if __name__ == "__main__" or True:')], "jansou3d.py", "exec"))
OT = TT_      # OT("drop", .5) ＝ 前の版の場面の時刻

# ================= 見た目 =================
def recolor(m, c, rough=None):
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED": n.inputs["Base Color"].default_value = hexc(c); n.inputs["Roughness"].default_value = n.inputs["Roughness"].default_value if rough is None else rough
recolor(FELTM, "#0B5A43"); GOLD = pmat("j2_gold", "#E2B04A", .22, .05, metal=1.0); WOODT = pmat("j2_wood", "#4A2A1A", .28, .25, 14, .2, dark="#2C170D"); recolor(BODYM, "#3A2218", .3)      # 卓: 深い緑の布・こげ茶の木・金の細い縁
def trim(tag, C):
    """卓のふちの金の線（内と外）"""
    for h_, z in ((.372, TOP + .0005), (.498, TOP - .004)):
        for s in range(4): bbox(f"j2t{tag}{h_}{s}", (2 * h_, .005, .004), V3(C) + Rz(s) @ V3((0, -h_, z)), GOLD, (0, 0, s * math.pi / 2), r=.2)
BULB = [glow("j2_b0", "#FFC46A", 14), glow("j2_b1", "#FFE2B0", 14)]
def string_lights(name, a, b, n, sag, r=.022):
    """豆電球のひも（たるむ）"""
    a, b = V3(a), V3(b); pts = [a.lerp(b, k / n) - V3((0, 0, sag * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]; curve_line(name + "w", pts, .005, M_WIRE)
    for k in range(1, n): fsphere(f"{name}b{k}", r, pts[k] - V3((0, 0, r * 1.5)), BULB[k % 2])
def lantern(name, p, s=1.0):
    """角あんどん（和紙と木の枠）"""
    p = V3(p); bbox(name + "p", (.20 * s, .20 * s, .30 * s), p + V3((0, 0, .17 * s)), glow("j2_paper", "#FFB65C", 3.2), r=.04)
    for sx in (-1, 1):
        for sy in (-1, 1): bbox(f"{name}f{sx}{sy}", (.022 * s, .022 * s, .36 * s), p + V3((sx * .105 * s, sy * .105 * s, .18 * s)), WOODT, r=.05)
    for z in (.01, .35): bbox(f"{name}t{z}", (.25 * s, .25 * s, .025 * s), p + V3((0, 0, z * s)), WOODT, r=.05)
    light(name + "l", p + V3((0, 0, .5 * s)), 5 * s, "#FFA850", .12)
if not FAST:
    for tag, C in (("M", (0, 0, 0)), ("F", FC), ("S", SC_), ("G", OTH[0]), ("H", OTH[1])): trim(tag, C)
    n0 = set(bpy.data.objects)
    string_lights("sl_a", (-4.2, RY0 - .5, 3.05), (0, RY0 - .5, 3.05), 18, .22); string_lights("sl_b", (0, RY0 - .5, 3.05), (4.2, RY0 - .5, 3.05), 18, .22)
    for k, x in enumerate((-1.15, 1.15, -3.0, 3.35)): lantern(f"ld{k}", (x, RY0 - (.95 if k < 2 else 1.25), .03), 1.15 if k < 2 else .9)
    FRONT.extend(o for o in bpy.data.objects if o not in n0)
    for k in range(4): string_lights(f"si{k}", (-RX + .1, -3.6 + k * 2.2, 2.62), (RX - .1, -3.6 + k * 2.2, 2.62), 30, .30, .017)
    w.node_tree.nodes["Background"].inputs[0].default_value = hexc("#10245A"); w.node_tree.nodes["Background"].inputs[1].default_value = .8      # 夜は青く
    moon = bpy.data.lights.new("moon", "SUN"); moon.energy = .9; moon.color = hexc("#7FA8FF")[:3]; moon.angle = .05; mo = bpy.data.objects.new("moon", moon); add(mo); mo.rotation_euler = (math.radians(48), 0, math.radians(-28))
# きらっと光る粒（磁石・山がそろう・ボタン）。大きさは rad（飛ぶ広さ）の 1/60
SPKM = glow("j2_spk", "#FFE08A", 12); SPK = [fsphere(f"spk{k}", .5, V3((0, 0, -50)), SPKM) for k in range(26)]
for o in SPK: o["s0"] = list(o.scale)
def sparkle(t, t0, c, rad, dur=.7, seed=1):
    r = random.Random(seed); u = (t - t0) / dur
    for o in SPK:
        d = V3((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.4, 1))).normalized(); k = r.uniform(.5, 1); q = r.uniform(.6, 1.6); on = 0 < u < k; o.hide_render = not on
        if on: o.location = V3(c) + d * rad * (1 - (1 - u) ** 2) * k; z = 2 * (1 - u / k) * q * rad / 60; o.scale = [v * z for v in o["s0"]]
post(bloom=.55, threshold=1.1, disp=.004); sc.view_settings.look = "AgX - High Contrast"; sc.view_settings.exposure = .15

# ================= 編集 =================
# (名前, 秒, 借りる時刻の始め, 速さ, カメラの始め, 終わり, しぼり, 光る粒)  カメラ＝(場所, 見る所, レンズ)。始めから終わりへ、最後がゆっくり止まる動き
ST = V3((1.9, RY0 - .45, 2.05))      # 手前のちょうちん
SHOTS = [
    ("night",   0, OT("title", .52), 1.0, ((2.42, -9.4, 1.78), (-.2, -6.0, 2.35), 40), ((2.15, -9.0, 1.72), (-.2, -6.0, 2.35), 42), 1.4, None),
    ("alone",   0, OT("free", .04), .7, ((.95, -9.55, .95), "guest", 50), ((.75, -9.25, .95), "guest", 54), 2.4, None),
    ("free",    0, OT("free", .55), 1.0, ((.42, -5.6, 1.35), (-1.3, -3.3, .95), 32), ((-.30, -4.8, 1.30), (-1.8, -2.9, .92), 36), 2.8, None),
    ("three",   0, OT("member", .03), .7, ((-.55, -4.25, 2.05), (-2.40, -2.7, .80), 38), ((-.75, -4.05, 1.95), (-2.40, -2.7, .80), 40), 3.2, None),
    ("clerk",   0, OT("member", .42), 1.0, ((-1.05, -3.95, 1.45), (-2.75, -2.85, .95), 36), ((-1.15, -3.80, 1.38), (-2.75, -2.75, .95), 40), 2.8, None),
    ("set",     0, OT("set", .35), 1.0, ((.95, -3.9, 1.30), (2.35, -2.15, .92), 36), ((1.15, -3.7, 1.22), (2.35, -2.15, .92), 40), 2.8, None),
    ("tiles",   0, OT("hand", .00), .8, ((.40, -.02, 1.10), (-.02, -.30, .775), 40), ((.30, -.06, 1.02), (-.04, -.31, .775), 42), 4.0, None),
    ("mess",    0, OT("hand", .30), 1.0, ((.02, -.12, 2.25), (0, 0, .76), 40), ((.02, -.12, 2.05), (0, 0, .76), 42), 6.0, None),
    ("drop",    0, OT("drop", .02), 1.0, ((.44, -.58, 1.20), (0, 0, .75), 32), ((.32, -.42, 1.08), (0, 0, .72), 33), 4.5, None),
    ("drum",    0, OT("drum", .10), 1.0, ((-.14, -.17, .66), (.02, .03, .42), 26), ((.10, -.19, .64), (.0, .03, .42), 26), 8.0, None),
    ("suck",    0, OT("suck", .35), 1.0, ((-.02, -.03, .615), (-.185, -.185, .525), 36), ((.0, -.02, .640), (-.19, -.19, .535), 38), 6.0, None),
    ("magnet",  0, OT("magnet", .20), 1.0, ((-.028, -.170, .632), tuple(HP1), 62), ((-.018, -.158, .626), tuple(HP1), 70), 7.0, (1.1, HP1, .03)),
    ("flip",    0, OT("flip", .30), 1.0, ((-.030, -.190, .632), (-.046, -.0585, .600), 42), ((-.024, -.182, .628), (-.046, -.0585, .600), 44), 8.0, None),
    ("reject",  0, OT("reject", .30), 1.0, ((-.012, -.176, .636), (-.046, -.058, .594), 42), ((.01, -.15, .655), (-.035, -.04, .53), 40), 8.0, None),
    ("stack",   0, OT("stack", .30), 1.0, ((-.10, -.045, .665), (-.05, -.262, .612), 30), ((.06, -.040, .670), (.03, -.262, .612), 30), 9.0, None),
    ("two",     0, OT("wait", .70), 1.0, ((.86, -1.16, .96), (0, 0, .64), 38), ((.90, -1.06, .92), (0, 0, .62), 38), 5.0, None),
    ("button",  0, TBTN - .55, 1.0, ((.26, -.92, 1.06), (.0, -.42, .765), 52), ((.20, -.86, 1.02), (.0, -.42, .765), 56), 2.8, (.55, (0, -.425, TOP + .012), .05)),
    ("rise",    0, TUP - .25, 1.0, ((.36, -.74, 1.10), (-.02, -.10, .765), 34), ((.46, -.88, 1.24), (0, -.02, .765), 34), 4.0, (1.0, (0, -WY, TOP + .05), .16)),
    ("home",    0, TUP + .85, .45, ((.62, -.86, 1.52), (0, .10, .92), 30), ((.58, -.80, 1.46), (0, .10, .92), 31), 3.6, None),
]
VO2 = {k: sum(d for _, d in L) + .06 * (len(L) - 1) for k, L in json.load(open(arg("--voice2", ""), encoding="utf-8"))}      # 長さは声に合わせる（声＋間）
PAUSE = {"night": .75, "magnet": .75, "flip": 1.0, "reject": .5, "mess": .35, "drop": .7, "rise": .9, "stack": .55, "button": .25, "drum": .5}
SHOTS = [(s_[0], round(VO2.get(s_[0], 0) + PAUSE.get(s_[0], .42), 3)) + s_[2:] for s_ in SHOTS]; TS = [0.0]
for s_ in SHOTS: TS.append(TS[-1] + s_[1])
def pose2(t):
    i = max(0, min(len(SHOTS) - 1, next((k for k in range(len(SHOTS)) if t < TS[k + 1]), len(SHOTS) - 1))); nm, d, o0, sp, A, B_, fs, spk = SHOTS[i]; u = t - TS[i]; k = u / d; k = 1 - (1 - k) ** 2.2
    pose(o0 + u * sp); gp = (PEOPLE['c4']['body']['head'].matrix_world.translation + V3((0, 0, -.10))) if not FAST else V3(); a, b = [[gp if x == 'guest' else V3(x) for x in q[:2]] for q in (A, B_)]; loc = a[0].lerp(b[0], k); tgt = a[1].lerp(b[1], k)
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = A[2] + (B_[2] - A[2]) * k; cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = fs
    inside = max(abs(loc.x), abs(loc.y)) < .52 and loc.z < .78
    for o in CASE: o.hide_render = inside
    for o in CEIL: o.hide_render = loc.z > 2.8
    if spk: sparkle(u, *spk)
    else: sparkle(-1, 0, (0, 0, 0), 1)
    bpy.context.view_layer.update(); return nm
if "--list" in sys.argv: print([(s_[0], round(TS[i], 2)) for i, s_ in enumerate(SHOTS)], TS[-1])
only = arg("--frames", ""); NF2 = int(TS[-1] * FPS); nm2i = {s_[0]: i for i, s_ in enumerate(SHOTS)}
todo = eval(only, {"range": range, "NF": NF2, "S": lambda k, u=.6: int((TS[nm2i[k]] + SHOTS[nm2i[k]][1] * u) * FPS)}) if only else range(NF2)
json.dump(dict(fps=FPS, shots=[dict(key=s_[0], t=[TS[i], TS[i + 1]], old=s_[2], speed=s_[3]) for i, s_ in enumerate(SHOTS)], drop=T6, rb=RB, up=TUP, btn=TBTN), open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
import time
for f in ([todo] if isinstance(todo, int) else todo):
    fp = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(fp): continue
    t0 = time.time(); nm = pose2(f / FPS); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, nm, round(time.time() - t0, 1), flush=True)
print("DONE", flush=True)

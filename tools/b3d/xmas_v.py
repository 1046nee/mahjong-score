# -*- coding: utf-8 -*-
"""クリスマスの動画の動き（docs/video-ideas.md「19」）。形と場面の部品は xmas3d.py、時刻は xmas_voice.py の timeline.json。
**コマの絵は、秒だけで決まる**（前のコマの値を使わない＝どの順・どの機械で描いても同じ。docs/video-rules.md 3b）
  bpyvenv/bin/python tools/b3d/xmas_v.py --timeline <timeline.json> --fps 30 --size 270x480 --samples 8 --part 0/4 --out <フォルダ>
  --at 3.2,8.0 で、その秒だけ描く。--yure 0/1 で、絵を描かずに全部の物の場所を書き出す（震えの検査）"""
import json
from xmas3d import *
from xmas3d import _T
TL_ = json.load(open(arg("--timeline", ""), encoding="utf-8")); TIME = {s["key"]: s for s in TL_}; AN = []; CAMF = [None]; T0G = [0.0]
cl = lambda x, a=0.0, b=1.0: max(a, min(b, x)); lerp = lambda a, b, k: a + (b - a) * k
smooth = lambda k: (lambda k: k * k * (3 - 2 * k))(cl(k)); eout = lambda k: 1 - (1 - cl(k)) ** 3
def back(k, s=1.55): k = cl(k) - 1; return 1 + (s + 1) * k ** 3 + s * k ** 2      # 少し行きすぎて、もどる
def otosu(k):
    """落ちて、小さくはねる: 1（上）→ 0（着く）"""
    k = cl(k); return 1 - (k / .5) ** 2 if k < .5 else .075 * 4 * ((k - .5) / .5) * (1 - (k - .5) / .5)      # はねるのは1回だけ・6コマより長く（短いはねは、震えに見える）
def say(nm, j): return TIME[nm]["say"][j][0] - TIME[nm]["t"][0]      # 場面の始まりから、j番目の言葉まで
def anim(f): AN.append(f)
def pose(o, f):
    """f(u) → (場所の足し分, 回転の足し分（自分の軸）, 大きさの倍率, 見えるか)"""
    L0, R0, S0 = o.location.copy(), o.rotation_euler.to_matrix().to_4x4(), o.scale.copy()
    def g(u):
        d, r, k, v = f(u); v = v and k > .001; o.hide_render = not v
        if v: o.matrix_world = Matrix.Translation(L0 + V3(d)) @ R0 @ Euler(r).to_matrix().to_4x4() @ Matrix.Diagonal((*(S0 * k), 1))
    AN.append(g)
def camera(p0, t0, l0, p1, t1, l1, f=4.0, dur=None, ease=smooth, nm=None):
    cam(p0, t0, l0, f); c = sc.camera; D = dur or TIME[nm]["t"][1] - TIME[nm]["t"][0]
    def g(u):
        k = ease(u / D); p, t = V3(p0).lerp(V3(p1), k), V3(t0).lerp(V3(t1), k); c.location = p; c.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lerp(l0, l1, k); c.data.dof.focus_distance = (t - p).length
    AN.append(g)
_yuki0 = yuki
def yuki(n, box, seed=1, r=(.008, .022), keep=None):
    """降っている雪: 動画の通しの秒で落ちる（場面が変わっても、雪の速さが変わらない）"""
    old = set(bpy.data.objects); _yuki0(n, box, seed, r, None); L = [o for o in bpy.data.objects if o not in old]; rd = random.Random(seed + 50); z0, z1 = box[2]; P_ = [(o, o.location.copy(), rd.uniform(.35, .62), rd.uniform(0, TAU), rd.uniform(.03, .09)) for o in L]
    def g(u):
        t = u + T0G[0]
        for o, p, v, a, w in P_:
            q = V3((p.x + w * math.sin(a + t * 1.1), p.y, z0 + (p.z - z0 - v * t) % (z1 - z0))); o.location = q; o.hide_render = bool(keep and q.y < keep[3] and (V3((q.x, 0, q.z)) - V3((keep[0], 0, keep[1]))).length < keep[2])
    AN.append(g)
def tomoru(m, f):
    """光る材質の強さを、秒で変える"""
    e = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; AN.append(lambda u: setattr(e, "default_value", f(u)))
def denki(L, f): e0 = L.data.energy; AN.append(lambda u: setattr(L.data, "energy", e0 * f(u)))
def news(f): old = set(bpy.data.objects); f(); return [o for o in bpy.data.objects if o not in old]
# ---- 1 九索 ----
def v_kyuso():
    sora(); yukihara(); k = 3.05; w_ = TW * k * 1.04; me = mat("tsumori", "#F6FAFF", .7, sss=.3); rd = random.Random(5); z = .02 + TL * k / 2
    for i in (-1, 0, 1):
        G_ = [tile("s9", (i * w_, 0, z), (math.pi / 2, 0, 0), k)]; o = ball((i * w_, 0, z + TL * k / 2 + .005), 1, me, 24); o.scale = (TW * k * .46, TT * k * .44, .062); G_.append(o)
        for _ in range(5): b = ball((i * w_ + rd.uniform(-.27, .27), rd.uniform(-.15, .1), z + TL * k / 2 + .03), rd.uniform(.05, .10), me, 14); b.scale = (1.4, 1.2, .6); G_.append(b)
        a = -.20 + .20 * (i + 1)
        for o in G_: pose(o, lambda u, a=a: ((0, 0, 1.9 * otosu((u - a) / .62)), (0, 0, 0), 1, True))
    for i in range(17):
        t = i / 16; x = -1.62 + 3.24 * t; zz = z + 1.28 - .34 * math.sin(math.pi * ((t * 2) % 1)); c = ("#FF4A36", "#FFD35A", "#3FE07C")[i % 3]; m = mat(f"kz{i}", c, .4, 1); ball((x, -.42, zz), .052, m, 16); on = say("kyuso", 1) - .25 + .045 * i
        tomoru(m, lambda u, on=on: .25 + 9 * smooth((u - on) / .10) * (1 + .5 * math.exp(-max(0, u - on) * 6)))
        if i % 4 == 2: denki(point((x, -.60, zz), 7, c, .06), lambda u, on=on: smooth((u - on) / .10))
    light((-3, -5, 4), (0, 0, z), 330, "#FFF1DC", 2); light((3.2, -4, 1.2), (0, 0, z), 110, "#FFB27A", 1.4); light((0, 3.6, 4.6), (0, 0, 1.2), 320, "#8FB4FF", 2); yuki(280, ((-4, 4), (-4, 9), (-.1, 6.5)), 21, keep=(0, z, 1.0, .5)); camera((0, -8.9, 1.15), (0, 0, z + .20), 80, (0, -8.0, 1.0), (0, 0, z + .16), 98, 4, nm="kyuso")
# ---- 2・3 集める → 分ける（同じ場所のまま続く） ----
JUN = ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "z5", "z6", "z7"]
def narabi(nm):
    sora(); yukihara(); k = 2.15; go = {}
    for q, (L, x0) in enumerate(((RYU, -.80), (BENI, .80))):
        for i, c in enumerate(L): go[c] = V3((x0 + (((i % 2) - .5) * .66 if not (q == 1 and i == 4) else 0), 0, 3.42 - (i // 2) * .94))
    for i, c in enumerate(JUN):
        p = V3(((i % 3 - 1) * .66, 0, 3.62 - (i // 3) * .82)); o = tile(c, p, (math.pi / 2 - .05, 0, 0), k)
        if nm == "atsume":
            a = (.04 + .075 * i) if i < 9 else say(nm, 1) + .42 + .16 * (i - 9); rd = random.Random(i); f = V3((rd.uniform(-1.6, 1.6), rd.uniform(-2.5, -.6), -3.0)); pose(o, lambda u, a=a, f=f: (f * (1 - back((u - a) / .55, .9)), (0, (1 - eout((u - a) / .6)) * 5.2, 0), cl((u - a) / .12), u >= a))
        elif c == "z5":      # 白は、雪になって消える
            a = say(nm, 0) + .30; pose(o, lambda u, a=a: ((0, 0, .10 * smooth((u - a) / .5)), (0, 0, 0), 1 - smooth((u - a - .10) / .42), True)); rd = random.Random(2); m = mat("yuki", "#FFFFFF", .6, .9)
            for _ in range(120):
                d = V3((rd.uniform(-1, 1), rd.uniform(-1, 1), rd.uniform(-1, 1))); b = ball(p + V3((rd.uniform(-.24, .24), 0, rd.uniform(-.32, .32))), rd.uniform(.016, .045), m, 10); pose(b, lambda u, a=a, d=d: ((d.x * 1.5 * eout((u - a - .12) / 1.6), d.y * .8 * eout((u - a - .12) / 1.6) - .1, d.z * .9 * eout((u - a - .12) / 1.6) - .34 * max(0, u - a - .12) ** 2), (0, 0, 0), smooth((u - a - .10) / .12) * (1 - smooth((u - a - 1.7) / .8)), u > a + .08))
        else: a = say(nm, 1) - .10 + .045 * i; d = go[c] - p; pose(o, lambda u, a=a, d=d: (d * back((u - a) / .60, .8) + V3((0, -.5 * math.sin(math.pi * cl((u - a) / .60)), 0)), (0, 0, 0), 1, True))
    light((-3.4, -5, 4), (-.4, 0, 2.3), 380, "#E8FFF0", 2); light((3.4, -5, 4), (.4, 0, 2.3), 380, "#FFEDE6", 2); light((0, 4, 5), (0, 0, 2.6), 260, "#7FA8FF", 2); yuki(280, ((-4, 4), (.6, 9), (-.1, 6.5)), 21)
    if nm == "wakeru":
        for i in range(27): b = ball((0, .1, .95 + i * .115), .018, mat("sen", "#FFE3A0", .5, 18), 10); a = say(nm, 1) + .25 + i * .012; pose(b, lambda u, a=a: ((0, 0, 0), (0, 0, 0), smooth((u - a) / .12), True))
    camera(*(((0, -9.4, 2.2), (0, 0, 1.86), 76, (0, -9.0, 2.2), (0, 0, 1.88), 81) if nm == "atsume" else ((0, -9.0, 2.2), (0, 0, 1.88), 81, (0, -9.0, 2.2), (0, 0, 2.06), 84)), 5, nm=nm)
def v_atsume(): narabi("atsume")
def v_wakeru(): narabi("wakeru")
# ---- 4 緑一色の木 ----
def tobu(o, a, d=.62, seed=0, far=3.4):
    """牌が、木のまわりを回りながら飛んできて、ぴたっと付く"""
    p = o.location.copy(); rd = random.Random(seed); s_ = rd.choice((-1, 1))
    def f(u):
        e = eout((u - a) / d); q = 1 - e; an = s_ * 1.5 * q; r = 1 + q * far / max(.5, math.hypot(p.x, p.y)); x, y = p.x * r, p.y * r; return ((x * math.cos(an) - y * math.sin(an) - p.x, x * math.sin(an) + y * math.cos(an) - p.y, -1.5 * q), (0, q * 7 * s_, 0), cl((u - a) / .10), u >= a)
    pose(o, f)
def v_tree():
    sora(); yukihara(); L = news(ki); M = [o for o in L if o.data.name.startswith("t_")]; A_ = say("tree", 0) - .05; B_ = say("tree", 1)
    for i, o in enumerate(sorted(M, key=lambda o: (round(o.location.z, 2), math.atan2(o.location.y, o.location.x)))): tobu(o, A_ + (B_ - A_ - .15) * i / len(M), seed=i)
    for o in L:
        if o in M: continue
        if o.type == "LIGHT": denki(o, lambda u: smooth((u - B_ - .02) / .15)); continue
        if o.name.startswith("s"): pose(o, lambda u: ((0, 0, .9 * (1 - back((u - B_ + .22) / .45))), (0, 0, 0), back((u - B_ + .22) / .45), u > B_ - .22)); continue
        if o.data.materials and o.data.materials[0].name.startswith("dk"): z = o.location.z; pose(o, lambda u, z=z: ((0, 0, 0), (0, 0, 0), smooth((u - B_ - .10 - z * .10) / .12), True)); continue
        z0 = o.location.z; h = o.name.startswith("momi"); base = 0 if h else z0
        def g(u, o=o, z0=z0, s0=o.scale.copy()): k = lerp(.02, 1, back((u + .25) / .75, .7)); o.scale = s0 * k; o.location.z = z0 * k
        AN.append(g)
    yoru_light(); yuki(280, ((-4, 4), (-5, 9), (-.1, 6.5)), 21, keep=(0, 2, 1.5, 0)); camera((1.6, -9.0, .8), (0, 0, 2.05), 47, (-.9, -9.3, 1.7), (0, 0, 2.42), 51, 5, nm="tree")
# ---- 5 残りの5種類 ----
def v_te():
    sora(); yukihara(); k = 2.35; z = 4.05; a0 = say("te", 0) - .06; e = say("te", 1) + .12
    for q, g in enumerate(("s1", "s5", "s7", "s9", "z7")):
        n = TE.count(g)
        for i in range(n): o = tile(g, ((i - (n - 1) / 2) * TW * k * 1.03, 0, z), (math.pi / 2 - .06, 0, 0), k); a = a0 + (e - a0) * (q + i * .22) / 4.6; pose(o, lambda u, a=a: ((0, -1.6 * (1 - eout((u - a) / .34)), 0), ((1 - eout((u - a) / .40)) * -2.6, 0, 0), cl((u - a) / .08), u >= a))
        z -= TL * k * 1.09
    light((-3, -5, 4), (0, 0, 2.4), 520, "#FFE6C8", 2); light((3.2, -4, 1.5), (0, 0, 2.2), 200, "#FF8A6C", 1.4); light((0, 3.6, 5), (0, 0, 2.6), 300, "#8FB4FF", 2); yuki(260, ((-4, 4), (.6, 9), (-.1, 6.5)), 21); camera((-1.3, -8.8, 2.9), (0, 0, 2.15), 64, (.5, -9.0, 2.3), (0, 0, 1.92), 67, 5, nm="te")
# ---- 6 紅孔雀 ----
def v_kujaku():
    sora("#050B1E", "#1B2C5E", .5); yukihara(); C = V3((0, 0, 1.55)); n = 14; J = ("s9", "s7", "s5", "s1", "s9", "s7", "z7", "z7", "s1", "s5", "s7", "s9", "s1", "s5"); a0 = say("kujaku", 1) - .10
    hiraku = lambda u, q: (.035 + .965 * back((u - a0 - .10 * abs(q)) / .62, 1.25)) if u > a0 else .035 * smooth(u / .3)
    def eda(q, objs):      # objs は、まっすぐ上に作ってある。C を中心に、q（−1〜1）の向きへ開く
        P_ = [(o, o.matrix_world.copy()) for o in objs]
        def g(u):
            M = Matrix.Translation(C) @ Matrix.Rotation(math.radians(103) * q * hiraku(u, q) + .012 * math.sin(u * 2.4 + q * 3) * cl((u - a0 - .9) / .5), 4, "Y") @ Matrix.Translation(-C)
            for o, m in P_: o.matrix_world = M @ m
        AN.append(g)
    for i in range(27): L = news(lambda: hane(C, V3((0, 0, 1)), 2.62 if i % 2 == 0 else 2.20, .20, .34 + .004 * abs(i - 13))); bpy.context.view_layer.update(); eda((i - 13) / 13, L)
    for i in range(n):
        r = i % 2; o = face(J[i], C + V3((0, -.02 - .14 * r - .006 * abs(i - 6.5), 1.98 if r == 0 else 1.46)), (0, -1, .0), (0, 0, 1), 1.62); bpy.context.view_layer.update(); eda((i - 6.5) / 6.7, [o])
    o = face("s1", C + V3((0, -.62, -.10)), (0, -1, .06), (0, 0, 1), 3.0); pose(o, lambda u: ((0, 0, .05 * math.sin(math.pi * cl((u - a0) / .4))), (0, (1 - eout(u / .5)) * 6.28, 0), 1 + .10 * math.sin(math.pi * cl((u - a0) / .45)), True)); tomoru(mat("me", "#FFD35A", .3, 9), lambda u: .5 + 9 * smooth((u - a0 - .30) / .25))
    light((-3, -6, 4.5), (0, 0, 2), 640, "#FFE6C8", 2.2); light((3.4, -4.6, 1.2), (0, 0, 1.8), 260, "#FF7A5C", 1.4); light((0, 3.4, 5.0), (0, 0, 2.2), 480, "#8FB4FF", 2); denki(point((0, .75, 1.7), 220, "#FFB35A", .4), lambda u: .15 + .85 * smooth((u - a0) / .3) + 1.2 * math.exp(-((u - a0 - .25) / .16) ** 2)); yuki(240, ((-4, 4), (-5, 9), (-.1, 6.5)), 21, keep=(0, 2, 2.4, 0))
    D = TIME["kujaku"]["t"][1] - TIME["kujaku"]["t"][0]; cam((0, -6, 1.6), (0, 0, 1.6), 74, 5); c = sc.camera
    def g(u): k = smooth((u - a0 + .10) / .70); w = smooth(u / D); p = V3((lerp(-1.0, .9, w), lerp(-7.2, -10.4, k), lerp(1.5, 1.9, k))); t = V3((0, 0, lerp(1.55, 2.22, k))); c.location = p; c.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lerp(78, 63, k); c.data.dof.focus_distance = (t - p).length
    AN.append(g)
# ---- 7 七面鳥 ----
def v_shichi():
    L = news(s_shichi); a = say("shichi", 0) + .10; T_ = next(o for o in L if o.data and o.data.name.startswith("t_")); pose(T_, lambda u: ((0, 0, 2.3 * otosu((u - a) / .60)), (0, (1 - eout((u - a) / .52)) * -9.42, 0), 1, u >= a)); land = a + .30
    for o in L:
        if o.type == "MESH" and o.data.materials and o.data.materials[0].name in ("ha2", "mi"): x = math.hypot(o.location.x, o.location.y); pose(o, lambda u, x=x: ((0, 0, .10 * math.sin(math.pi * cl((u - land - .03 * x) / .24))), (0, 0, 0), 1, True))
    bpy.data.objects.remove(sc.camera); camera((-.9, -5.6, 2.3), (0, 0, .80), 52, (.3, -5.4, 2.1), (0, 0, .72), 59, 2.8, nm="shichi")
# ---- 8 ケーキ ----
def v_cake():
    L = news(s_cake); b1 = say("cake", 1); D = b1 - .10; sou = {}
    for o in L:
        if o.type == "CAMERA": continue
        nm, z = (o.data.name if o.data else ""), o.location.z
        if nm.startswith("t_z5"): d = round((z - .12) / TT - .5); an = (math.atan2(o.location.y, o.location.x) / TAU) % 1; a = -.10 + (D - .30) * (d + an * .75) / 5; pose(o, lambda u, a=a: ((0, 0, 1.5 * otosu((u - a) / .52)), (0, 0, 0), cl((u - a) / .06), u >= a))
        elif nm.startswith("t_z7"): big = o.scale.x > 1.2; a = b1 + .22 if big else b1 - .18 + .045 * ((math.atan2(o.location.y, o.location.x) / TAU) % 1) * 8; pose(o, lambda u, a=a, h=2.2 if big else 1.0: ((0, 0, h * otosu((u - a) / .56)), (0, 0, 0), cl((u - a) / .06), u >= a))
        elif o.type == "MESH" and o.data.materials and o.data.materials[0].name == "cream": a = b1 - .34 + .02 * ((math.atan2(o.location.y, o.location.x) / TAU) % 1) * 16; pose(o, lambda u, a=a: ((0, 0, 0), (0, 0, 0), back((u - a) / .22), u >= a))
        elif o.type == "MESH" and o.data.materials and (o.data.materials[0].name.startswith("ro#") or o.data.materials[0].name == "hi"): a = b1 + .10; pose(o, lambda u, a=a: ((0, 0, 1.1 * otosu((u - a) / .52)), (0, 0, 0), cl((u - a) / .06), u >= a))
        elif o.type == "LIGHT" and o.data.type == "POINT": denki(o, lambda u: smooth((u - b1 - .62) / .15))
    tomoru(mat("hi", "#FFC46A", .5, 26), lambda u: 26 * smooth((u - b1 - .62) / .15)); bpy.data.objects.remove(sc.camera); camera((1.3, -4.3, 1.5), (0, 0, .50), 48, (-.2, -4.3, 3.0), (0, 0, .70), 49, 2.4, nm="cake")
# ---- 9 締め ----
def v_owari():
    sora(); yukihara(); L = news(lambda: ki(kazari=BENI)); a0 = .05
    for o in L:
        if o.data and o.data.name[2:] in BENI: a = a0 + .16 * (o.location.z - .7) + .05 * ((o.location.x * 7) % 1); pose(o, lambda u, a=a: ((0, 0, 0), (0, (1 - eout((u - a) / .5)) * 6.28, 0), back((u - a) / .40), u >= a))
        elif o.data and o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dk"): m = o.data.materials[0]
    for q in (0, 1): tomoru(bpy.data.materials["dk" + str(q)], lambda u, q=q: 12 + 9 * math.sin(u * 3.4 + q * math.pi))
    H_ = news(lambda: hole(-3.6)); yoru_light(); light((-2.4, -7.2, 2.6), (0, -3.6, .8), 150, "#FFE2BD", 1.4); yuki(260, ((-4, 4), (-5, 9), (-.1, 6.5)), 21, keep=(0, 2, 1.7, 0)); b = say("owari", 1)
    for o in H_:
        if o.type == "LIGHT": denki(o, lambda u: smooth((u - b + .05) / .15) * (1 + .08 * math.sin(u * 13)))
    tomoru(mat("hi", "#FFC46A", .5, 26), lambda u: 26 * smooth((u - b + .05) / .15)); camera((0, -8.4, 1.9), (0, -3.0, .98), 60, (0, -11.6, 2.7), (0, -1.6, 2.02), 58, 5, dur=2.2, nm="owari")
V_ = {k[2:]: v for k, v in list(globals().items()) if k.startswith("v_")}; NOW = [None]
def kumu(nm):
    if NOW[0] == nm: return
    NOW[0] = nm; AN.clear(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]; [bpy.data.materials.remove(m) for m in list(bpy.data.materials) if not any(m in list(me.materials) for me in _T.values())]; [bpy.data.lights.remove(x) for x in list(bpy.data.lights)]; [bpy.data.worlds.remove(x) for x in list(bpy.data.worlds)]; V_[nm](); sc.view_settings.exposure = {"cake": .15, "shichi": .1}.get(nm, -.45)
def koma_(t):
    s = next((s for s in TL_ if s["t"][0] - 1e-6 <= t < s["t"][1] - 1e-6), TL_[-1]); kumu(s["key"]); T0G[0] = s["t"][0]; [f(t - s["t"][0]) for f in AN]; bpy.context.view_layer.update(); return s["key"]
if __name__ == "__main__":
    fps = float(arg("--fps", "30")); N = round(TL_[-1]["t"][1] * fps); i_, m_ = map(int, arg("--part", arg("--yure", "0/1")).split("/")); s_ = 12; T = [k / fps for k in range(N) if (k // s_) % m_ == i_]
    if "--at" in sys.argv: T = [float(x) for x in arg("--at", "").split(",")]
    if "--yure" in sys.argv:      # 震え・刻みの検査: 全部のコマで、全部の物の画面の場所（幅1080で何px）を出し、行ったり来たり（A→B→A→B）を探す。順番を変えて組み直しても同じ場所かも見る
        from bpy_extras.object_utils import world_to_camera_view as wv
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; W_ = lambda: {o.name: wv(sc, sc.camera, o.matrix_world.translation) for o in bpy.data.objects if o.type == "MESH" and not o.hide_render}
        px = lambda v: (v.x * 1080, (1 - v.y) * 1920); bad, H3, key0, n_ = [], [], None, 0; keep = {}
        for k in range(N):
            nm = koma_(k / fps); P = {a_: px(v) for a_, v in W_().items() if v.z > 0 and -.05 < v.x < 1.05 and -.05 < v.y < 1.05}
            if nm != key0: H3 = []; key0 = nm
            H3.append(P); n_ += len(P)
            if k % 41 == 7: keep[k] = P
            if len(H3) >= 4:
                a_, b_, c_, d_ = H3[-4:]
                for o in set(a_) & set(b_) & set(c_) & set(d_):
                    for i in (0, 1):
                        x, y, z = b_[o][i] - a_[o][i], c_[o][i] - b_[o][i], d_[o][i] - c_[o][i]
                        if x * y < 0 and y * z < 0 and min(abs(x), abs(y), abs(z)) > 1.6: bad.append((nm, round(k / fps, 2), o, round(x, 1), round(y, 1), round(z, 1)))
        dz = 0.0; bad = [b for b in bad if max(map(abs, b[3:])) < 400]      # 雪が下に着いて、上にもどる所は除く
        for k in sorted(keep, key=lambda k: (k * 7919) % 1009):
            NOW[0] = None if k % 2 else NOW[0]; koma_(k / fps); Q = W_(); dz = max([dz] + [max(abs(px(Q[o])[0] - p[0]), abs(px(Q[o])[1] - p[1])) for o, p in keep[k].items() if o in Q])
        print(f"震え・刻み: {'なし ○' if not bad else '× ' + str(len(bad)) + 'か所'}（{N}コマ・のべ{n_}個）", bad[:12]); print(f"どの順でも同じ絵: いちばん大きいずれ {dz:.3f}px", "○" if dz < .05 else "×"); sys.exit(0)
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(arg("--samples", "8")); sc.cycles.use_denoising = True; sc.render.use_persistent_data = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.resolution_x, sc.render.resolution_y = map(int, arg("--size", "270x480").split("x")); sc.render.threads_mode = "FIXED" if "--threads" in sys.argv else "AUTO"
    if "--threads" in sys.argv: sc.render.threads = int(arg("--threads", "2"))
    for t in T:
        fp = os.path.join(OUT, f"t{round(t * 10000):07d}.png")
        if os.path.exists(fp) and "--at" not in sys.argv: continue
        t0 = time.time(); nm = koma_(t); sc.render.filepath = fp[:-4] + "_.png"; bpy.ops.render.render(write_still=True); os.replace(fp[:-4] + "_.png", fp); print("KOMA", nm, round(t, 3), round(time.time() - t0, 1), flush=True)

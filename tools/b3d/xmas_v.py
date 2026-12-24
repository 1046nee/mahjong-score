# -*- coding: utf-8 -*-
"""クリスマスの動画の動き（docs/video-ideas.md「19」）。形と場面の部品は xmas3d.py、時刻は xmas_voice.py の timeline.json。
**コマの絵は、秒だけで決まる**（前のコマの値を使わない＝どの順・どの機械で描いても同じ。docs/video-rules.md 3b）
  bpyvenv/bin/python tools/b3d/xmas_v.py --timeline <timeline.json> --fps 30 --size 270x480 --samples 8 --part 0/4 --out <フォルダ>
  --at 3.2,8.0 で、その秒だけ描く。--yure 0/1 で、絵を描かずに全部の物の場所を書き出す（震えの検査）"""
import json
from xmas3d import *
from xmas3d import _T
import xmas3d as X3
from xmas3d import _mesh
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
nobi = lambda u, D: max(0.0, u - D) ** 2 / (max(0.0, u - D) + .8)      # 場面をのばした所: 止まったカメラが、そっと動きつづける（始まりの速さは0）
NOSERU = [0.0]      # ケーキの「中」が落ちてくるのを、遅らせる秒（声「中を載せます」に合わせる）
def camera(p0, t0, l0, p1, t1, l1, f=4.0, dur=None, ease=smooth, nm=None):
    cam(p0, t0, l0, f); c = sc.camera; D = dur or TIME[nm]["t"][1] - TIME[nm]["t"][0]
    def g(u):
        k = ease(u / D) + .05 * nobi(u, D); p, t = V3(p0).lerp(V3(p1), k), V3(t0).lerp(V3(t1), k); c.location = p; c.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lerp(l0, l1, k); c.data.dof.focus_distance = (t - p).length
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
    X3.haikei(); sorano(); k = 3.05; w_ = TW * k * 1.04; me = mat("tsumori", "#F6FAFF", .7, sss=.3); rd = random.Random(5); z = .02 + TL * k / 2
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
# ---- 本物 → 牌 の変化 ----
def sorano():
    """夜空の動き: オーロラがゆれ、花火がくり返しひらく（動画の通しの秒で動く）"""
    for i, m in enumerate(X3.OORA): AN.append(lambda u, m=m, i=i: setattr(m.inputs["Location"], "default_value", ((u + T0G[0]) * (.32 - .55 * i), 0, 0)))
    for C, R, L, t0 in X3.HANABI:
        P_ = [(o, d, o.scale.copy(), o.location.copy() - C - d * R) for o, d, _ in L]
        def g(u, C=C, R=R, P_=P_, t0=t0):
            t = (u + T0G[0] + 2.0 - t0) % 2.3; k = eout(t / .8); q = smooth(t / .12) * (1 - smooth((t - 1.35) / .8))
            for o, d, s0, e in P_: o.location = C + (d * R + e) * k + V3((0, 0, -.25 * t * t)); o.scale = s0 * max(.001, q); o.hide_render = q < .01      # 見えない間に、真ん中へもどす
        AN.append(g)
def kiri(nm): return say(nm, 1) - .12      # 変わる瞬間（2つめの言葉の、少し前）
def kieru(L, C, T, d=.26):
    """本物が、くるっと回りながら、はじけて消える"""
    C = V3(C)
    for i, o in enumerate(L):
        e = (o.location - C); e.y *= .5; pose(o, lambda u, e=e: (e * (.55 * eout((u - T) / d)), (0, 0, 5 * smooth((u - T) / d)), 1 + .25 * math.sin(math.pi * cl((u - T) / .12)) - smooth((u - T - .08) / (d - .08)) * 1.0, u < T + d))
def hibana(C, R, T, n=90, seed=3):
    """変わる瞬間の、金色の粒と光"""
    rd = random.Random(seed); m = mat("kona", "#FFD98A", .4, 14); C = V3(C)
    for i in range(n):
        d = V3((rd.gauss(0, 1), rd.gauss(0, .7), rd.gauss(0, 1))).normalized() * rd.uniform(.55, 1.25); o = ball(C + d * R * .35, .034 * rd.uniform(.5, 1.6) * max(1, R * .7), m, 10); w = rd.uniform(.7, 1.15); pose(o, lambda u, d=d, w=w: (d * R * eout((u - T) / .8) - V3((0, 0, .7 * max(0, u - T) ** 2)), (0, 0, 0), smooth((u - T) / .07) * (1 - smooth((u - T - .45 * w) / .55)), u > T))
    L = point(C + V3((0, -R * 1.1, .2)), 160 * R, "#FFE3A0", .4); denki(L, lambda u: math.exp(-((u - T - .06) / .10) ** 2))
def tiles_(L): return [o for o in L if o.type == "MESH" and o.data.name.startswith("t_")]
def v_ki():
    X3.haikei(); sorano(); r0 = X3.RYU; X3.RYU = X3.BENI; L = news(ki); X3.RYU = r0; M = tiles_(L); T = kiri("ki"); Z = []
    for i in range(62): t = (i + .5) / 62; a = i * 2.4; r = 1.6 * (1 - t) * 1.03 + .05; Z.append((math.cos(a) * r, math.sin(a) * r, .50 + t * 3.7))
    B = news(lambda: maru_kazari(Z, .135, KZC, 5)); kieru(B, (0, 0, 2.2), T); hibana((0, -.6, 2.3), 1.9, T, 120)
    for i, o in enumerate(sorted(M, key=lambda o: (round(o.location.z, 2), math.atan2(o.location.y, o.location.x)))): tobu(o, T + .02 + .62 * i / len(M), .46, i, 2.2)
    yoru_light(); yuki(260, ((-4, 4), (-5, 9), (-.1, 6.5)), 21, keep=(0, 2, 1.5, 0)); camera((1.0, -9.0, 1.0), (0, 0, 2.15), 48, (-.7, -9.0, 1.7), (0, 0, 2.40), 51, 5, nm="ki")
def v_lease():
    L = nc(s_lease); C = V3((0, 0, 2.35)); M = tiles_(L); T = kiri("lease"); B = []
    for i, o in enumerate(M): d = (o.location - C).normalized(); c = KZC[i % 5]; B += [tama(C + d * 1.45 + V3((0, -.38, 0)), .20, mat("kz" + c, c, .16, .15, .35, .8)), tama(C + d * 1.12 + V3((0, -.36, .10)), .10, mat("kzK", "#FFCF5A", .16, .15, .35, .8))]
    kieru(B, C, T); hibana(C + V3((0, -.8, 0)), 1.7, T, 110)
    for i, o in enumerate(M): a = T + .03 + .46 * i / len(M); d = (o.location - C).normalized(); pose(o, lambda u, a=a, d=d: (d * 1.8 * (1 - eout((u - a) / .42)) + V3((0, -1.6 * (1 - eout((u - a) / .42)), 0)), (0, 0, (1 - eout((u - a) / .5)) * 4), cl((u - a) / .08), u >= a))
    camera((1.0, -8.2, 2.8), (0, 0, 2.32), 54, (-.3, -8.8, 2.5), (0, 0, 2.28), 60, 5, nm="lease")
def v_illumi():
    L = nc(s_illumi); sorano(); T = kiri("illumi"); M = [o for o in tiles_(L)]; cs = ("#FFD35A", "#FF6A4A", "#4AE08A", "#4AA8FF")
    for i, o in enumerate(M):
        a = T + .035 * i; c = cs[i % 4]; b = tama(o.location + V3((0, 0, .06)), .21, mat("dqB" + c, c, .3, 5), (1, 1, 1.25)); b2 = cyl(o.location + V3((0, 0, .34)), .09, .14, mat("srg", "#FFCF5A", .25, .3, .8), 20); kieru([b, b2], b.location, a, .20)
        pose(o, lambda u, a=a, i=i: ((0, 0, .45 * otosu((u - a - .06) / .46)), (0, 0, 9.42 * (1 - eout((u - a - .06) / .42)) + .10 * math.sin((u - a) * 7) * math.exp(-max(0, u - a) * 1.8)), back((u - a - .06) / .26), u >= a + .06))
    hibana((0, -1.0, 2.9), 2.0, T, 120); Mt = [m for m in bpy.data.materials if m.name.startswith("dq")]; [tomoru(m, lambda u, i=i: 3 + 8 * (.5 + .5 * math.sin((u + T0G[0]) * 6 + i * 1.57))) for i, m in enumerate(Mt)]; camera((-.9, -9.0, 1.7), (0, 0, 2.60), 58, (.4, -9.2, 2.3), (0, 0, 2.60), 63, 5, nm="illumi")
def v_kurosu():
    L = nc(s_kurosu); M = tiles_(L); T = kiri("kurosu"); D = TIME["kurosu"]["t"][1] - TIME["kurosu"]["t"][0] - T - .62; g_ = TL * 1.045
    for o in M:
        x, y = o.location.x, o.location.y; i, j = round(x / g_) + 6, round(y / g_) + 6; a = T + D * ((x + 2.2) / 4.4 * .5 + (y + 2.2) / 4.4 * .5); c = box((x, y, .025), (g_ * .999, g_ * .999, .02), mat(("kuA", "kuB")[(i + j) % 2], ("#F7F2E8", "#C8322B")[(i + j) % 2], .85), bev=0); AN.append(lambda u, c=c, a=a: setattr(c, "hide_render", u > a + .20)); pose(o, lambda u, a=a: ((0, 0, .75 * otosu((u - a) / .44)), ((1 - eout((u - a) / .30)) * math.pi, 0, 0), cl((u - a) / .06), u >= a))
    hibana((0, 0, .5), 1.9, T, 100); camera((.9, -4.5, 4.3), (0, -.1, 0), 46, (-.3, -3.4, 6.0), (0, .1, 0), 52, 5, nm="kurosu")
def v_cake():
    L = nc(s_cake); T = kiri("cake"); top = .12 + TT * 5; B, I = X3.honmono_cake(top); hibana((0, -.4, .9), 1.35, T, 110)
    for i in range(0, len(I), 4): kieru(I[i:i + 4], I[i].location, T + .30, .20)
    for o in L:
        nm, z = (o.data.name if o.data else ""), o.location.z; r = V3((o.location.x, o.location.y, 0)); an = (math.atan2(o.location.y, o.location.x) / TAU) % 1
        if nm.startswith("t_z5"):
            d = round((z - .12) / TT - .5); a = T + .02 + .50 * (d + an) / 5
            if d < 4: pose(o, lambda u, a=a, r=r: (r * 1.9 * (1 - eout((u - a) / .34)), (0, 0, 0), cl((u - a) / .06), u >= a))
            else: pose(o, lambda u, a=a: ((0, 0, 1.2 * otosu((u - a) / .42)), (0, 0, 0), cl((u - a) / .06), u >= a))
        elif nm.startswith("t_z7"): big = o.scale.x > 1.2; a = T + NOSERU[0] + (.62 if big else .42 + .16 * an); pose(o, lambda u, a=a, h=1.6 if big else 1.0: ((0, 0, h * otosu((u - a) / .50)), (0, 0, 0), cl((u - a) / .06), u >= a))
    tomoru(mat("hi", "#FFC46A", .5, 26), lambda u: 26 + 5 * math.sin((u + T0G[0]) * 13)); camera((1.0, -4.5, 2.1), (0, 0, .72), 46, (-.2, -4.4, 2.9), (0, 0, .82), 48, 2.6, nm="cake")
def v_shichi():
    L = nc(s_shichi); T = kiri("shichi"); a = T + .06; T_ = tiles_(L)[0]; B = X3.honmono_shichi(); kieru(B, (0, 0, .6), T, .24); hibana((0, -.5, .8), 1.4, T, 110); pose(T_, lambda u: ((0, 0, 2.0 * otosu((u - a) / .60)), (0, (1 - eout((u - a) / .52)) * -9.42, 0), 1, u >= a)); land = a + .30
    for o in L:
        if o.type == "MESH" and o.data.materials and o.data.materials[0].name in ("ha2", "mi") and o.location.z < .4: x = math.hypot(o.location.x, o.location.y); pose(o, lambda u, x=x: ((0, 0, .10 * math.sin(math.pi * cl((u - land - .03 * x) / .24))), (0, 0, 0), 1, True))
    camera((-.8, -5.6, 2.2), (0, 0, .84), 52, (.3, -5.4, 2.0), (0, 0, .82), 57, 3.2, nm="shichi")
# ---- 4 緑一色の木 ----
def tobu(o, a, d=.62, seed=0, far=3.4):
    """牌が、木のまわりを回りながら飛んできて、ぴたっと付く"""
    p = o.location.copy(); rd = random.Random(seed); s_ = rd.choice((-1, 1))
    def f(u):
        e = eout((u - a) / d); q = 1 - e; an = s_ * 1.5 * q; r = 1 + q * far / max(.5, math.hypot(p.x, p.y)); x, y = p.x * r, p.y * r; return ((x * math.cos(an) - y * math.sin(an) - p.x, x * math.sin(an) + y * math.cos(an) - p.y, -1.5 * q), (0, q * 7 * s_, 0), cl((u - a) / .10), u >= a)
    pose(o, f)
def v_tree(K="tree"):
    sora(); yukihara(); L = news(ki); M = [o for o in L if o.data.name.startswith("t_")]; A_ = -.55 if K == "ki" else say("tree", 0) - .05; B_ = say("ki", 0) + .62 if K == "ki" else say("tree", 1)
    for i, o in enumerate(sorted(M, key=lambda o: (round(o.location.z, 2), math.atan2(o.location.y, o.location.x)))): tobu(o, A_ + (B_ - A_ - .15) * i / len(M), seed=i)
    for o in L:
        if o in M: continue
        if o.type == "LIGHT": denki(o, lambda u: smooth((u - B_ - .02) / .15)); continue
        if o.name.startswith("s"): pose(o, lambda u: ((0, 0, .9 * (1 - back((u - B_ + .22) / .45))), (0, 0, 0), back((u - B_ + .22) / .45), u > B_ - .22)); continue
        if o.data.materials and o.data.materials[0].name.startswith("dk"): z = o.location.z; pose(o, lambda u, z=z: ((0, 0, 0), (0, 0, 0), smooth((u - B_ - .10 - z * .10) / .12), True)); continue
        z0 = o.location.z; h = o.name.startswith("momi"); base = 0 if h else z0
        def g(u, o=o, z0=z0, s0=o.scale.copy()): k = 1 if K == "ki" else lerp(.02, 1, back((u + .25) / .75, .7)); o.scale = s0 * k; o.location.z = z0 * k
        AN.append(g)
    yoru_light(); yuki(280, ((-4, 4), (-5, 9), (-.1, 6.5)), 21, keep=(0, 2, 1.5, 0)); camera((1.6, -9.0, .8), (0, 0, 2.05), 47, (-.9, -9.3, 1.7), (0, 0, 2.42), 51, 5, nm=K)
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
# ---- 8 ケーキ ----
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
# ==== 新しい構成（2026-12-25）====
X3.yuki = yuki      # s_○○ の中の雪も、降るようにする
def nc(f):
    """場面を組んで、カメラだけ外す（カメラは動きの方で作る）"""
    L = news(f); c = [o for o in L if o.type == "CAMERA"]; L = [o for o in L if o.type != "CAMERA"]; [bpy.data.objects.remove(o) for o in c]; return L
DUR = lambda k: TIME[k]["t"][1] - TIME[k]["t"][0]
def v_sora():
    X3.HIP.clear(); L = nc(s_sora); sorano(); R_ = next(o for o in L if o.name.startswith("santa")); D = DUR("sora"); T_ = [o for o in L if o.name.startswith("tonakai")]; K_ = [o for o in L if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "kona"]; P0 = R_.location.copy(); Z = [(o, o.location.copy()) for o in T_]; Q = [(o, o.location - P0, i) for i, o in enumerate(K_)]; H_ = list(X3.HIP)
    def g(u):
        k = u / D; x = lerp(-3.4, 3.6, k); R_.location = P0 + V3((x, 0, x * .245 + .10 * math.sin(u * 2.1))); R_.rotation_euler = (0, -.24 - .04 * math.cos(u * 2.1), 0)
        for i, (o, p) in enumerate(Z): o.location = p + V3((0, 0, .07 * math.sin(u * 11 + i * 1.1))); o.rotation_euler = (0, .07 * math.sin(u * 11 + i * 1.1 + .9), 0)
        for h, f, q, s_ in H_: h.rotation_euler = (0, X3.ashi(f + u * 11, q, s_), 0)
        for o, d, i in Q: o.location = R_.location + d + V3((0, .05 * math.sin(i + u * 3), -.10 * ((u * .9 + i * .37) % 1))); o.scale = (.35 + .65 * abs(math.sin(u * 5 + i * 1.7)),) * 3
    AN.append(g); camera((-.6, -14.4, 2.2), (0, 0, 2.9), 46, (.3, -13.2, 1.2), (0, 0, 2.0), 50, 8, nm="sora")
def v_ie(): nc(s_ie); sorano(); camera((-2.2, -13.0, 5.2), (0, 0, 2.7), 40, (-.1, -8.6, 1.75), (.02, 0, 1.95), 42, 6, nm="ie")
def v_tobira():
    L = nc(s_tobira); sorano(); e = next(o for o in L if o.name.startswith("tobira") and o.type == "EMPTY"); AN.append(lambda u: setattr(e, "rotation_euler", (0, 0, math.radians(-116 * back((u - .02) / .85, .35))))); P_ = [o for o in L if o.type == "LIGHT" and o.data.type == "POINT" and o.location.y > .5]; [denki(o, lambda u: .1 + .9 * smooth(u / .5)) for o in P_]
    camera((-.05, -6.6, 1.62), (.02, .4, 1.52), 45, (.03, -1.05, 1.50), (.0, 2.4, 1.12), 40, 5, ease=lambda k: smooth(max(0, k - .12) / .88) ** 1.25, nm="tobira")
def v_heya1():
    L = nc(s_heya1); tomoru(bpy.data.materials["hi"], lambda u: 26 + 5 * math.sin(u * 13) + 3 * math.sin(u * 21)); camera((-.75, -1.55, 1.62), (-.05, 1.7, 1.06), 40, (.55, -1.25, 1.92), (.04, 1.7, .98), 45, 4, nm="heya1")
def v_hako():
    L = nc(lambda: X3.__dict__.__setitem__("_hk", s_hako())); f_, se = X3._hk; a = say("hako", 0) + .62; L1, R1, Z0 = f_.location.copy(), f_.rotation_euler.copy(), se.location.copy(); b = say("hako", 1) - .12; rd = random.Random(8); m = mat("kona", "#FFD98A", .4, 14)
    def g(u):
        k = smooth((u - a) / .62); f_.location = V3((0, 0, 1.02)).lerp(L1, k) + V3((0, 0, 1.25 * math.sin(math.pi * k))); f_.rotation_euler = (R1.x * k, 0, 0); q = back((u - b + .30) / .55, 1.2); se.location = Z0 + V3((0, 0, .75 * (q if u > b - .30 else 0) - .02)); se.rotation_euler = (.34 * smooth((u - b + .30) / .55), 0, 0)
    AN.append(g)
    for i in range(60): d = V3((rd.uniform(-1, 1), rd.uniform(-.8, .8), rd.uniform(.5, 1.6))); o = ball((d.x * 1.6, d.y * 1.2, .7), .035 * rd.uniform(.6, 1.6), m, 10); pose(o, lambda u, d=d: (d * 2.2 * eout((u - a - .25) / 1.4) - V3((0, 0, .5 * max(0, u - a - .25) ** 2)), (0, 0, 0), smooth((u - a - .22) / .1) * (1 - smooth((u - a - .9) / .7)), u > a + .2))
    camera((-1.6, -7.2, 5.4), (0, .2, .7), 46, (.2, -6.4, 7.6), (0, .45, .85), 53, 5, nm="hako")
HIKI = 3.0      # 締めの引きの長さ（大きいほど、遠くまで引く）
def v_shiro():
    """締め: 窓の中の4人から、だんだん引く。空から「白」が、雪のように降る"""
    X3.MADO.clear(); L = nc(s_shiro); sorano(); H_ = list(X3.FURU); S_ = next(o for o in L if o.name.startswith("santa")); S0 = S_.location.copy(); AN.append(lambda u: setattr(S_, "location", S0 + V3((-5.5 + 7.5 * u / DUR("shiro"), 0, -1.6 + 2.2 * u / DUR("shiro") + .12 * math.sin(u * 2.4))))); D = DUR("shiro"); rd = random.Random(31); P_ = [(o, o.location.copy(), o.rotation_euler.copy(), rd.uniform(.75, 1.25), rd.uniform(0, TAU), rd.uniform(.6, 1.5), rd.choice((-1, 1))) for o in H_]; z0, z1 = -.3, 14.0; Y = arg("--mado", os.path.join(OUT, "mado"))
    def g(u):
        for o, p, r, v, a, w, s_ in P_: o.location = (p.x + .35 * math.sin(a + u * w), p.y, z0 + (p.z - z0 - v * u) % (z1 - z0)); o.rotation_euler = (r.x + .35 * math.sin(a + u * w * 1.3), r.y + s_ * .5 * u * w, r.z + .3 * math.cos(a + u * w)); o.hide_render = o.location.y < -2 and u < .9
    AN.append(g); F = sorted(f for f in os.listdir(Y) if f.endswith(".png")) if os.path.isdir(Y) else []
    if F:
        m = bpy.data.materials.new("madoE"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.35; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = .25; x, w_, h_ = -1.56, .41, .46; me = bpy.data.meshes.new("t"); me.from_pydata([(x - w_, -.079, 1.62 - h_), (x + w_, -.079, 1.62 - h_), (x + w_, -.079, 1.62 + h_), (x - w_, -.079, 1.62 + h_)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); add(bpy.data.objects.new("madoE", me))
        def gm(u):
            i = min(len(F) - 1, max(0, round(u * 30))); nm = "MD" + F[i]; im = bpy.data.images.get(nm)
            if not im: [bpy.data.images.remove(q) for q in list(bpy.data.images) if q.name.startswith("MD")]; im = bpy.data.images.load(os.path.join(Y, F[i])); im.name = nm
            t.image = im
        AN.append(gm)
    W = V3((-1.56, 0, 1.62)); cam((0, -5, 2), (0, 0, 2), 50, 8); c = sc.camera
    def gc(u):
        U0 = .55 + (D - 1.2) / 2; v0 = 1.5 / (D - 1.2); k = smooth((u - .55) / (D - 1.2)) if u <= U0 else .5 + v0 * HIKI * (1 - math.exp(-(u - U0) / HIKI))      # まん中から先は、だんだんゆっくりになりながら、長く引き続ける
        d = 1.55 * (17.0 / 1.55) ** k; q = (math.log(d / 1.55) / math.log(17.0 / 1.55)); t = W.lerp(V3((0, 0, 4.3)), smooth(q)); p = V3((lerp(-1.56, .5, smooth(q)), -d, lerp(1.62, 5.2, smooth(q)))); c.location = p; c.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lerp(50, 44, k); c.data.dof.focus_distance = (V3((t.x, 0, t.z)) - p).length
    AN.append(gc)
V_ = {k[2:]: v for k, v in list(globals().items()) if k.startswith("v_")}; NOW = [None]
def kumu(nm):
    if NOW[0] == nm: return
    NOW[0] = nm; AN.clear(); X3._MC.clear(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]; [bpy.data.materials.remove(m) for m in list(bpy.data.materials) if not any(m in list(me.materials) for me in _T.values())]; [bpy.data.lights.remove(x) for x in list(bpy.data.lights)]; [bpy.data.worlds.remove(x) for x in list(bpy.data.worlds)]; V_[nm](); sc.view_settings.exposure = {"cake": .15, "shichi": .1, "heya1": 0, "tobira": -.25, "hako": 0, "lease": 0, "kurosu": .1}.get(nm, -.45)
def koma_n(key, n, fps=30):
    """場面 key の n コマ目（場面の長さをこえてもよい）。xmas_voice.py の plan.json の nobi を描く時に使う"""
    kumu(key); T0G[0] = TIME[key]["t"][0]; [f(n / fps) for f in AN]; bpy.context.view_layer.update()
def koma_(t):
    s = next((s for s in TL_ if s["t"][0] - 1e-6 <= t < s["t"][1] - 1e-6), TL_[-1]); kumu(s["key"]); T0G[0] = s["t"][0]; [f(t - s["t"][0]) for f in AN]; bpy.context.view_layer.update(); return s["key"]
if __name__ == "__main__":
    fps = float(arg("--fps", "30")); N = round(TL_[-1]["t"][1] * fps); i_, m_ = map(int, arg("--part", arg("--yure", "0/1")).split("/")); s_ = 12; T = [k / fps for k in range(N) if (k // s_) % m_ == i_ and next(s for s in TL_ if k / fps < s["t"][1] - 1e-6)["key"] in V_ and not ("--nashi" in sys.argv and next(s for s in TL_ if k / fps < s["t"][1] - 1e-6)["key"] in arg("--nashi", "").split(","))]      # 人の出る場面（wabi など）は xheya3d.py が描く
    if "--at" in sys.argv: T = [float(x) for x in arg("--at", "").split(",")]
    if "--yure" in sys.argv:      # 震え・刻みの検査: 全部のコマで、全部の物の画面の場所（幅1080で何px）を出し、行ったり来たり（A→B→A→B）を探す。順番を変えて組み直しても同じ場所かも見る
        from bpy_extras.object_utils import world_to_camera_view as wv
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; W_ = lambda: {o.name: wv(sc, sc.camera, o.matrix_world.translation) for o in bpy.data.objects if o.type == "MESH" and not o.hide_render}
        px = lambda v: (v.x * 1080, (1 - v.y) * 1920); bad, H3, key0, n_ = [], [], None, 0; keep = {}
        KE = [q for q in TL_ if q["key"] in V_][i_::m_]      # 場面ごとに手分けできる（--yure 0/4）
        for k in [k for k in range(N) if any(q["t"][0] - 1e-6 <= k / fps < q["t"][1] - 1e-6 for q in KE)]:
            nm = koma_(k / fps); P = {a_: px(v) for a_, v in W_().items() if v.z > 0 and -.05 < v.x < 1.05 and -.05 < v.y < 1.05}
            if nm != key0: H3 = []; key0 = nm
            H3.append(P); n_ += len(P)
            if k % 41 == 7: keep[k] = P
            if len(H3) >= 4:
                a_, b_, c_, d_ = H3[-4:]
                for o in set(a_) & set(b_) & set(c_) & set(d_):
                    if max(math.dist(p_[o], q_[o]) for p_, q_ in ((a_, b_), (b_, c_), (c_, d_))) > 260: continue      # 雪が下に着いて、上にもどる所
                    for i in (0, 1):
                        x, y, z = b_[o][i] - a_[o][i], c_[o][i] - b_[o][i], d_[o][i] - c_[o][i]
                        if x * y < 0 and y * z < 0 and min(abs(x), abs(y), abs(z)) > 1.6: bad.append((nm, round(k / fps, 2), o, round(x, 1), round(y, 1), round(z, 1)))
        dz = 0.0; bad = [b for b in bad if max(map(abs, b[3:])) < 400]      # 雪が下に着いて、上にもどる所は除く
        for k in sorted(keep, key=lambda k: (k * 7919) % 1009):
            NOW[0] = None if k % 2 else NOW[0]; nm = koma_(k / fps); Q = W_(); QP = {o: px(q) for o, q in Q.items()}; E_ = [(round(max(abs(QP[o][0] - p[0]), abs(QP[o][1] - p[1])), 2), o, nm, round(k / fps, 2)) for o, p in keep[k].items() if o in QP]; E_ = [e if e[0] < .05 else (round(min(math.dist(q, keep[k][e[1]]) for q in QP.values()), 2), *e[1:]) for e in E_]      # 組み直すと、物の名前の番号だけが入れかわることがある → 同じ場所に物があれば、同じ絵
            dz = max([dz] + [e[0] for e in E_]); print('ずれ', sorted(E_)[-3:]) if E_ and max(E_)[0] > .05 else None
        print(f"震え・刻み: {'なし ○' if not bad else '× ' + str(len(bad)) + 'か所'}（{len(KE)}場面 のべ{n_}個）", bad[:12]); print(f"どの順でも同じ絵: いちばん大きいずれ {dz:.3f}px", "○" if dz < .05 else "×"); sys.exit(0)
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(arg("--samples", "8")); sc.cycles.use_denoising = True; sc.render.use_persistent_data = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.resolution_x, sc.render.resolution_y = map(int, arg("--size", "270x480").split("x")); sc.render.threads_mode = "FIXED" if "--threads" in sys.argv else "AUTO"
    if "--threads" in sys.argv: sc.render.threads = int(arg("--threads", "2"))
    if arg("--nobi", ""):      # のばした分だけ描く: [[場面, 何コマ目], …] → n_<場面>_<コマ>.png
        PL = json.load(open(arg("--nobi", ""))); NOSERU[0] = PL["noseru"]; Q = [q for q in PL["nobi"] if q[0] in V_]; ks = set(arg("--dake", "").split(",")) - {""}; Q = [q for q in Q if not ks or q[0] in ks]
        for key, n in [q for j, q in enumerate(Q) if (j // 6) % m_ == i_]:
            fp = os.path.join(OUT, f"n_{key}_{n:04d}.png")
            if os.path.exists(fp): continue
            t0 = time.time(); koma_n(key, n); sc.render.filepath = fp[:-4] + "_.png"; bpy.ops.render.render(write_still=True); os.replace(fp[:-4] + "_.png", fp); print("NOBI", key, n, round(time.time() - t0, 1), flush=True)
        sys.exit(0)
    for t in T:
        fp = os.path.join(OUT, f"t{round(t * 10000):07d}.png")
        if os.path.exists(fp) and "--at" not in sys.argv: continue
        t0 = time.time(); nm = koma_(t); sc.render.filepath = fp[:-4] + "_.png"; bpy.ops.render.render(write_still=True); os.replace(fp[:-4] + "_.png", fp); print("KOMA", nm, round(t, 3), round(time.time() - t0, 1), flush=True)

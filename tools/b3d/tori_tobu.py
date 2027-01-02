# -*- coding: utf-8 -*-
"""一索の鳥を、**画面の中の場所と大きさで**飛ばす道具（tabi3d.py・tabi_hito.py・tabi_taku.py が、同じ物を読む）。形は ichiso3d.py
2027-01-02 ユーザーの指定: 鳥が主役。どの場面にも出す・**画面の中の大きさをそろえる**。gtori の haba は、画面の横幅を1とした鳥の幅（ふだんは TH）"""
import math, ichiso3d as I3
TH = .25      # ふだんの鳥の幅（画面の横幅の何割か）
def tori(p, k, f=1.0, M=None, hane=0.0, t=0.0, kubi=0.0, tobi=0.0, yure=1.0, name="tori"):
    """一索の鳥。p＝足もと・k＝500px の大きさ・M＝向き。tobi 1＝飛ぶ姿: **尾は開いたまま**、つばさを大きく上げ下げし、足を後ろへたたむ"""
    e = I3.ichiso(f, hane=hane, t=t, kubi=kubi, name=name, yure=yure)
    if tobi > 0:
        g = bpy.data.objects.new(name + "_mom", None); sc.collection.objects.link(g); g.parent = e; c = Vector((0, .02, .30)); R = Matrix.Rotation(-1.25 * tobi, 4, "X"); g.matrix_basis = Matrix.Translation(c) @ R @ Matrix.Diagonal((1, 1, 1 - .28 * tobi, 1)) @ Matrix.Translation(-c)
        for o in list(e.children):
            if o.name.startswith((name + "_ashi", name + "_yubi")): o.parent = g
    m = (M or Matrix.Identity(3)).to_4x4() @ Matrix.Diagonal((k, k, k, 1)); m.translation = Vector(p); e.matrix_world = m; return e
def gamen(sx, sy, d):
    """今のカメラで、画面の (sx, sy)（左上が 0,0）・カメラから d の所 → (世界の場所, その奥行きでの画面の横幅, カメラの向き)"""
    bpy.context.view_layer.update(); c = sc.camera; V = c.data.view_frame(scene=sc); x0, x1, y0, y1 = min(v.x for v in V), max(v.x for v in V), min(v.y for v in V), max(v.y for v in V); k = d / -V[0].z
    M = c.matrix_world; return M @ Vector(((x0 + (x1 - x0) * sx) * k, (y1 - (y1 - y0) * sy) * k, -d)), (x1 - x0) * k, M.to_3x3().normalized()
def gtori(sx, sy, d, t, haba=TH, yaw=0.0, tilt=.35, amp=.80, hz=3.2, roll=0.0, tobi=1.0, hane=None, name="tori", li=0.0):
    """画面の (sx, sy) に、鳥のまん中が来るように飛ばす。yaw＝向き（0＝こちら・+＝画面の右・180＝奥）・tilt＝前へ倒す（進む速さ）・d＝カメラからのはなれ・li＝鳥だけを照らす灯りの強さ（暗い場面で）"""
    p, w, R = gamen(sx, sy, d)
    if li > 0: l = bpy.data.lights.new("L", "POINT"); l.energy = li * d * d; l.color = (1, .94, .84); l.shadow_soft_size = .08 * d; o = bpy.data.objects.new("tori_li", l); sc.collection.objects.link(o); o.location = gamen(sx - .12, sy - .06, d * .72)[0]
    k = haba * w / .93; F = Matrix((R.col[0], -R.col[2], R.col[1])).transposed() @ Matrix.Rotation(math.radians(13), 3, "X") @ Matrix.Rotation(roll, 3, "Y") @ Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(-tilt, 3, "X")
    a = math.sin(t * math.tau * hz); return tori(p - F @ Vector((0, .05, .60)) * k, k, 1.0, F, hane=amp * a if hane is None else hane, t=t, kubi=.25 * math.sin(t * 2.3), tobi=tobi, name=name)
def michi2(t, *K):
    """K＝(秒, sx, sy, yaw, haba) の並びを、なめらかに通る（Catmull-Rom）。返す (sx, sy, yaw, haba)。上下に、羽ばたきと同じ小さなゆれ"""
    T = [q[0] for q in K]
    if t <= T[0]: v = K[0][1:]
    elif t >= T[-1]: v = K[-1][1:]
    else:
        i = max(j for j in range(len(T) - 1) if t >= T[j]); f = (t - T[i]) / (T[i + 1] - T[i]); g = lambda j: K[min(len(K) - 1, max(0, j))][1:]; A, B, C, D = g(i - 1), g(i), g(i + 1), g(i + 2)
        v = tuple(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d_) * f * f + (3 * b - a - 3 * c + d_) * f ** 3) for a, b, c, d_ in zip(A, B, C, D))
    return v[0] + .004 * math.sin(t * 2.1), v[1] + .006 * math.sin(t * math.tau * 1.1), v[2], v[3]
def tobu(t, d, *K, **k):
    sx, sy, yaw, h = michi2(t, *K); return gtori(sx, sy, d, t, h, yaw, **k)

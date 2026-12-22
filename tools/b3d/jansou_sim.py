# -*- coding: utf-8 -*-
"""「雀荘の仕組み」の牌136枚の物理計算（Blender の剛体）。卓の真ん中の穴から落ちて、回るドラムの中で混ざる動きを npz に書く。
  <bpyのpython> tools/b3d/jansou_sim.py <出力.npz>
牌は小さい（2.6cm）ので、計算は10倍の大きさ・10倍の重力で行い（Bullet は小さい物が苦手）、書くときに 1/10 に戻す。
npz: pos[コマ, 136, 3]・rot[コマ, 136, 4]（クォータニオン）・ang[コマ]（ドラムの角度）・fps。ドラムの形（DRUM）は jansou3d.py と同じ値を使う
"""
import math, random, sys
import bpy, numpy as np
from mathutils import Euler, Quaternion, Vector
K = 10.0; FPS = 30
TW, TL, TT = .0264, .0352, .0187
DRUM = dict(z=.36, r0=.09, r1=.255, h=.13)      # 底の高さ・真ん中の山の半径・外の半径・ふちの高さ
HOLE = .15; TOP = .76
N = 136; DROP_T = 2.4; SPIN = math.tau / 2.6; NF = int(30 * 25)
def bowl(name, ribs=True, seg=48):
    """ドラム: 真ん中が少し高い皿＋立ち上がったふち＋羽根4枚"""
    prof = [(0.0, .055), (.05, .045), (.10, .012), (.17, 0.0), (.215, .012), (DRUM["r1"], .05), (DRUM["r1"] + .01, DRUM["h"] + .10)]
    V = []; F = []
    for (r, z) in prof:
        for a in range(seg): V.append((r * math.cos(math.tau * a / seg) if r else 0, r * math.sin(math.tau * a / seg) if r else 0, z))
    for i in range(len(prof) - 1):
        for a in range(seg): F.append((i * seg + a, i * seg + (a + 1) % seg, (i + 1) * seg + (a + 1) % seg, (i + 1) * seg + a))
    if ribs:
        for q in range(4):
            a = math.tau * q / 4; b = len(V); d = Vector((math.cos(a), math.sin(a), 0)); n = Vector((-d.y, d.x, 0)) * .006
            for r, z0, z1 in ((.09, .0, .062), (.24, .015, .062)):
                for s in (-1, 1): V += [tuple(d * r + n * s + Vector((0, 0, z0))), tuple(d * r + n * s * .5 + Vector((0, 0, z1)))]
            F += [(b, b + 1, b + 5, b + 4), (b + 2, b + 6, b + 7, b + 3), (b + 1, b + 3, b + 7, b + 5), (b, b + 4, b + 6, b + 2), (b, b + 2, b + 3, b + 1), (b + 4, b + 5, b + 7, b + 6)]
    return V, F
def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = NF; sc.gravity = (0, 0, -9.81 * K)
    bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.substeps_per_frame = 24; w.solver_iterations = 20; w.point_cache.frame_start = 0; w.point_cache.frame_end = NF
    w.collection = bpy.data.collections.new("rb"); rnd = random.Random(7)
    def mesh(name, V, F, loc=(0, 0, 0)):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(c * K for c in v) for v in V], [], F); me.update()
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location = tuple(c * K for c in loc); return o
    V, F = bowl("drum"); d = mesh("drum", V, F, (0, 0, DRUM["z"])); w.collection.objects.link(d)
    rb = d.rigid_body; rb.type = "PASSIVE"; rb.kinematic = True; rb.collision_shape = "MESH"; rb.mesh_source = "BASE"; rb.friction = .55; rb.restitution = .1; rb.use_margin = True; rb.collision_margin = .004
    ang = []
    for f in range(NF + 1):      # 0.8秒からゆっくり回り始める
        t = f / FPS; u = max(0, t - .8); ang.append(SPIN * (u * u / 2.4 if u < 1.2 else u - .6)); d.rotation_euler = (0, 0, ang[-1]); d.keyframe_insert("rotation_euler", frame=f)
    chute = mesh("chute", [(rr * math.cos(math.tau * a / 32), rr * math.sin(math.tau * a / 32), z) for rr, z in ((HOLE + .012, TOP + .25), (HOLE + .012, TOP - .02), (DRUM["r1"] + .012, TOP - .14), (DRUM["r1"] + .012, DRUM["z"] + .2)) for a in range(32)],
                 [(i * 32 + a, i * 32 + (a + 1) % 32, (i + 1) * 32 + (a + 1) % 32, (i + 1) * 32 + a) for i in range(3) for a in range(32)]); w.collection.objects.link(chute)
    rb = chute.rigid_body; rb.type = "PASSIVE"; rb.collision_shape = "MESH"; rb.friction = .2; rb.use_margin = True; rb.collision_margin = .004
    hw = [TW / 2, TL / 2, TT / 2]; bv = [(sx * hw[0], sy * hw[1], sz * hw[2]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; bf = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    ts = []
    for i in range(N):      # はじめは卓の上に散らばる → 押されて穴へ → 穴の上で放す
        o = mesh(f"t{i}", bv, bf); w.collection.objects.link(o); rb = o.rigid_body; rb.type = "ACTIVE"; rb.collision_shape = "BOX"; rb.mass = .25; rb.friction = .35; rb.restitution = .15; rb.use_margin = True; rb.collision_margin = .004; rb.angular_damping = .1; rb.linear_damping = .02
        a = i * 2.39996; r = HOLE + .05 + .17 * math.sqrt((i + .5) / N); p0 = Vector((r * math.cos(a), r * math.sin(a), TOP + TT / 2 + .002 + (.019 if i % 3 == 0 else 0)))
        order = r + rnd.uniform(-.03, .03); ts.append([o, p0, order, a, rnd.uniform(0, 6.28), rnd.random() < .5])
    for k, i in enumerate(sorted(range(N), key=lambda i: ts[i][2])):
        o, p0, _, a, rz, up = ts[i]; rel = int((.35 + DROP_T * k / N) * FPS) + 1; st = max(0, rel - 16); rb = o.rigid_body
        q0 = Euler((0 if up else math.pi, 0, rz)); p1 = Vector((.105 * math.cos(a), .105 * math.sin(a), TOP + .012))
        o.rotation_euler = q0; o.location = p0 * K; o.keyframe_insert("location", frame=0); o.keyframe_insert("location", frame=st); o.keyframe_insert("rotation_euler", frame=st)
        o.location = p1 * K; o.rotation_euler = (q0[0] + math.sin(a) * .5, -math.cos(a) * .5, rz); o.keyframe_insert("location", frame=rel); o.keyframe_insert("rotation_euler", frame=rel)
        rb.kinematic = True; rb.keyframe_insert("kinematic", frame=0); rb.keyframe_insert("kinematic", frame=rel); rb.kinematic = False; rb.keyframe_insert("kinematic", frame=rel + 1)
    P = np.zeros((NF + 1, N, 3), np.float32); Q = np.zeros((NF + 1, N, 4), np.float32)
    for f in range(NF + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for i, t in enumerate(ts):
            m = t[0].evaluated_get(dg).matrix_world; P[f, i] = m.translation / K; Q[f, i] = m.to_quaternion()
    np.savez_compressed(out, pos=P, rot=Q, ang=np.array(ang, np.float32), fps=FPS)
    e = P[-1]; rr = np.hypot(e[:, 0], e[:, 1]); print("外へ出た牌", int(((rr > DRUM["r1"] + .02) | (e[:, 2] < DRUM["z"] - .02)).sum()), "まだ上", int((e[:, 2] > .62).sum()), "最後の高さ", e[:, 2].min(), e[:, 2].max(), flush=True)
    v = np.linalg.norm(P[1:] - P[:-1], axis=2) * FPS
    for f in range(0, NF, 45): print(f, "平均の速さ", round(float(v[f].mean()), 3), "落ちた", int((P[f, :, 2] < .62).sum()))
if __name__ == "__main__": main(sys.argv[-1])

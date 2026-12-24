# -*- coding: utf-8 -*-
"""「牌ができるまで」の、たるの中で牌が転がる物理の計算（MuJoCo）。横にねた円いたる（軸は y）が、ゆっくり回る。
  <mujoco の python> tools/b3d/hai_sim.py <出力.npz> [枚数] [秒]
npz: pos[コマ, 枚数, 3]・rot[コマ, 枚数, 4]（たるの真ん中が原点）・k（牌の倍率。TW×TL×TT に掛ける）。毎秒30コマ。始めの2秒（落ちて落ち着くまで）は捨てる"""
import math, sys
import numpy as np, mujoco
N = int(sys.argv[2]) if len(sys.argv) > 2 else 150; SEC = float(sys.argv[3]) if len(sys.argv) > 3 else 4.5; K = 1.15; R, W = 1.55, 1.7; hx, hy, hz = .24 * K / 2, .32 * K / 2, .17 * K / 2; G = 12.0; dt = .002; OM = 1.5; rng = np.random.default_rng(4); M = 24
walls = "".join(f'<geom type="box" size=".10 {W / 2 + .2} {math.pi * R / M * 1.12:.4f}" pos="{(R + .10) * math.cos(a):.5f} 0 {(R + .10) * math.sin(a):.5f}" euler="0 {-math.degrees(a):.4f} 0" friction=".9 .01 .001"/>' for a in np.linspace(0, math.tau, M, endpoint=False)) + "".join(f'<geom type="box" size=".07 {W / 2} .05" pos="{(R - .05) * math.cos(a):.5f} 0 {(R - .05) * math.sin(a):.5f}" euler="0 {-math.degrees(a):.4f} 0"/>' for a in np.linspace(0, math.tau, 6, endpoint=False))
B = ""; i = 0
for z in np.arange(-1.0, 1.3, .30):
    for y in np.arange(-W / 2 + .25, W / 2 - .15, .44):
        for x in np.arange(-1.3, 1.31, .44):
            if x * x + z * z < 1.18 ** 2 and i < N: q = rng.normal(size=4); q /= np.linalg.norm(q); B += f'<body name="t{i}" pos="{x:.3f} {y:.3f} {z:.3f}" quat="{q[0]:.4f} {q[1]:.4f} {q[2]:.4f} {q[3]:.4f}"><freejoint/><geom type="box" size="{hx - .012:.4f} {hy - .012:.4f} {hz - .012:.4f}" mass=".02" margin=".012" friction=".45 .005 .0005"/></body>'; i += 1
N = i; X = f'<mujoco><compiler angle="degree"/><option timestep="{dt}" gravity="0 0 {-G}" integrator="implicitfast" iterations="12"/><size memory="400M"/><worldbody><body name="drum"><joint name="j" type="hinge" axis="0 1 0" damping="0"/><inertial pos="0 0 0" mass="500" diaginertia="900 900 900"/>{walls}</body><geom type="plane" pos="0 {-W / 2} 0" euler="-90 0 0" size="4 4 .1" friction=".1 .001 .0001"/><geom type="plane" pos="0 {W / 2} 0" euler="90 0 0" size="4 4 .1" friction=".1 .001 .0001"/>{B}</worldbody></mujoco>'
m = mujoco.MjModel.from_xml_string(X); d = mujoco.MjData(m); d.qvel[0] = OM; P, Q = [], []; st = round(1 / 30 / dt)
for f in range(int((SEC + 2) * 30)):
    for _ in range(st): d.qvel[0] = OM; mujoco.mj_step(m, d)
    if f >= 60: P.append(d.xpos[2:].copy()); Q.append(d.xquat[2:].copy())
P, Q = np.array(P, np.float32), np.array(Q, np.float32); np.savez_compressed(sys.argv[1], pos=P, rot=Q, k=K); r = np.hypot(P[..., 0], P[..., 2]); print("枚数", N, "コマ", len(P), "たるの外に出た", int((r > R + .1).sum()), "高さ", round(float(P[..., 2].min()), 2), round(float(P[..., 2].max()), 2))

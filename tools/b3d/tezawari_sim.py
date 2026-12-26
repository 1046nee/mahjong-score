# -*- coding: utf-8 -*-
"""「シャカシャカケース」の中身の物理の計算（MuJoCo）。すけたケースの中で、小さな牌・点棒・星・玉が、ふられて舞い、落ちて積もる。
  <mujoco の python> tools/b3d/tezawari_sim.py <出力.npz>
ケースを止めたまま、ふる動き（ケースの加速）を重力に足して計算する。絵の側で、同じ hx・hz だけケースを動かす。npz: pos[コマ,個,3]・rot[コマ,個,4]・kind・size・hx/hz[コマ]。毎秒30コマ
単位: 1＝1cm くらいの見かけ。ケースの内がわ W×D×H の真ん中が原点（x＝右・y＝奥・z＝上）"""
import math, sys
import numpy as np, mujoco
W, D, H = 3.2, .62, 4.2; K = 2.05; TW, TL, TT = .24 * K, .32 * K, .17 * K; rng = np.random.default_rng(11); dt = .001; G = 16.0
KD = ["z7", "s1", "p1", "m5r", "z6", "z1", "p5r", "s5r", "z5", "m1", "z7", "p9", "s8", "z3", "p7", "z6"]; N1 = len(KD); BO = [10000, 5000, 1000, 1000, 500, 100, 100]; N2 = len(BO); N3 = 26      # 牌・点棒・星の代わりの小さな玉
B = ""; n = 0; spots = [(x, z) for z in np.arange(-1.5, 1.9, .62) for x in np.arange(-1.2, 1.21, .58)]; rng.shuffle(spots); tama = [(x, z) for z in np.arange(-1.85, 1.9, .30) for x in np.arange(-1.45, 1.46, .29)]
def q_(): q = rng.normal(size=4) * [1, .25, .25, 1]; q /= np.linalg.norm(q); return " ".join(f"{v:.4f}" for v in q)
F = 'friction=".35 .004 .0004" margin=".006" solref=".006 .8"'; E90 = "0.7071 0.7071 0 0"      # 牌は、表を手前に向けて立つ形から始める
S = []
for i in range(N1 + N2):
    x, z = spots[i]; th = rng.uniform(-.7, .7); a = np.array([math.cos(math.pi / 4), math.sin(math.pi / 4), 0, 0]); c, s = math.cos(th / 2), math.sin(th / 2); b = np.array([c, 0, s, 0]); q = np.array([b[0] * a[0] - b[2] * a[2], b[0] * a[1] + b[2] * a[3], b[0] * a[2] + b[2] * a[0], b[0] * a[3] - b[2] * a[1]])      # y 軸まわりの回り × 立てる
    sz = (TW / 2, TL / 2, TT / 2) if i < N1 else (.40, .042, .030); S.append(sz); B += f'<body pos="{x:.3f} 0 {z:.3f}" quat="{q[0]:.4f} {q[1]:.4f} {q[2]:.4f} {q[3]:.4f}"><freejoint/><geom type="box" size="{sz[0] - .006:.4f} {sz[1] - .006:.4f} {sz[2] - .006:.4f}" mass="{.05 if i < N1 else .012}" {F}/></body>'
for i in range(N3): x, z = tama[int(rng.integers(len(tama)))]; r = float(rng.choice([.07, .085, .10])); S.append((r, r, r)); B += f'<body pos="{x:.3f} {(-1) ** i * .18:.3f} {z:.3f}"><freejoint/><geom type="sphere" size="{r}" mass=".004" {F}/></body>'
wall = lambda p, e: f'<geom type="plane" pos="{p}" zaxis="{e}" size="9 9 .1" {F}/>'
X = f'<mujoco><option timestep="{dt}" gravity="0 0 {-G}" integrator="implicitfast" iterations="30"/><size memory="200M"/><worldbody>{wall(f"0 0 {-H / 2}", "0 0 1")}{wall(f"0 0 {H / 2}", "0 0 -1")}{wall(f"{-W / 2} 0 0", "1 0 0")}{wall(f"{W / 2} 0 0", "-1 0 0")}{wall(f"0 {-D / 2} 0", "0 1 0")}{wall(f"0 {D / 2} 0", "0 -1 0")}{B}</worldbody></mujoco>'
m = mujoco.MjModel.from_xml_string(X); d = mujoco.MjData(m); st = round(1 / 30 / dt); P, Q, HX, HZ = [], [], [], []
def yure(t):      # ふる動き（秒 → 横・縦のずれ）: 0.35〜2.2秒に、だんだん強く、横にシャカシャカ・最後に上へひとふり
    e = max(0.0, math.sin(math.pi * min(1, max(0, (t - .30) / 2.0)))) ** .7; return .42 * e * math.sin(2 * math.pi * 3.6 * (t - .30)), .34 * e * math.sin(2 * math.pi * 3.6 * (t - .30) * .5 + .6)
PRE = 1.4; T = 4.4
for f in range(int((PRE + T) * 30)):
    for k in range(st):
        t = d.time - PRE; h = 1e-3; a, b, c = yure(t - h), yure(t), yure(t + h); m.opt.gravity[:] = (-(a[0] - 2 * b[0] + c[0]) / h ** 2 * .55, 0, -G - (a[1] - 2 * b[1] + c[1]) / h ** 2 * .55); mujoco.mj_step(m, d)
    if d.time >= PRE: P.append(d.xpos[1:].copy()); Q.append(d.xquat[1:].copy()); x, z = yure(d.time - PRE); HX.append(x); HZ.append(z)
P = np.array(P, np.float32); np.savez_compressed(sys.argv[1], pos=P, rot=np.array(Q, np.float32), kind=np.array(KD + [str(v) for v in BO] + ["tama"] * N3), size=np.array(S), hx=HX, hz=HZ, k=K, box=(W, D, H)); print("個", P.shape, "外", int((np.abs(P) > np.array([W, D, H]) / 2 + .1).sum()), "速さの最大", round(float(np.abs(np.diff(P, axis=0)).max()), 2), "止まった時の高さ", round(float(P[-1, :N1, 2].mean()), 2))

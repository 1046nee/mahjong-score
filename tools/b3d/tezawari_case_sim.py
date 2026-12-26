# -*- coding: utf-8 -*-
"""シャカシャカのスマホケースの、中身の物理の計算（MuJoCo）。背面のうすいすき間の中で、アクリルの板（牌の絵）・チップ・点棒が（**星は入れない。牌とチップと点棒だけ**。2026-12-26 ユーザーの指定）、ふられて動く。カメラの出っぱりは、よける
  <mujoco の python> tools/b3d/tezawari_case_sim.py <出力.npz>
絵の側（tezawari_b.py の case）で、同じ hx・hz だけケースを動かす。x＝右・y＝奥・z＝上。原点＝背面の真ん中"""
import math, sys
import numpy as np, mujoco
W, D, H = 2.84, .17, 6.05; CX, CZ, CW, CH = -.52, 1.98, 1.62, 1.80      # CX…＝カメラの出っぱりの真ん中と大きさ
rng = np.random.default_rng(5); dt = .001; G = 11.0; AT = .115      # AT＝アクリルの厚さ
KD = ["z7", "s1", "p1", "m5r", "z6", "z1", "p5r", "s5r", "z5", "m1", "p9", "s8", "z3"]; w, h = .60, .76
L = [(k, w / 2, h / 2) for k in KD] + [("chip%d" % (j % 4), .205, .205) for j in range(7)] + [("bo%d" % v, .40, .065) for v in (10000, 5000, 1000, 500, 100, 1000)]
sp = [(x, z) for z in np.arange(-2.55, .9, .84) for x in np.arange(-1.02, 1.03, .68)]; sp2 = [(x, z) for z in (1.05, 1.52, 1.99, 2.46) for x in (.62, 1.09)] + [(x, z) for z in (.93,) for x in (-1.1, -.5)] + [(x, -2.93) for x in (-1.05, -.35, .35, 1.05)]
B = ""; S = []; F = 'friction=".22 .002 .0002" margin=".004" solref=".006 .8"'
for i, (k, a, b) in enumerate(L):
    x, z = sp[i] if i < len(KD) else sp2[i - len(KD)]; th = rng.uniform(-.38, .38) if i < len(KD) else 0; S.append((a, AT / 2, b))
    g = f'<geom type="box" size="{a - .004:.4f} {AT / 2:.4f} {b - .004:.4f}" mass="{.03 if i < len(KD) else .008}" {F}/>' if not k.startswith("chip") else f'<geom type="cylinder" euler="90 0 0" size="{a:.3f} {AT / 2:.4f}" mass=".006" {F}/>'
    B += f'<body pos="{x:.3f} 0 {z:.3f}" euler="0 {math.degrees(th):.2f} 0"><freejoint/>{g}</body>'
wall = lambda p, e: f'<geom type="plane" pos="{p}" zaxis="{e}" size="9 9 .1" {F}/>'
X = f'<mujoco><option timestep="{dt}" gravity="0 0 {-G}" integrator="implicitfast" iterations="40"/><size memory="200M"/><worldbody>{wall(f"0 0 {-H / 2}", "0 0 1")}{wall(f"0 0 {H / 2}", "0 0 -1")}{wall(f"{-W / 2} 0 0", "1 0 0")}{wall(f"{W / 2} 0 0", "-1 0 0")}{wall(f"0 {-D / 2} 0", "0 1 0")}{wall(f"0 {D / 2} 0", "0 -1 0")}<geom type="box" pos="{CX} 0 {CZ}" size="{CW / 2} .3 {CH / 2}" {F}/>{B}</worldbody></mujoco>'
m = mujoco.MjModel.from_xml_string(X); d = mujoco.MjData(m); st = round(1 / 30 / dt); P, Q, HX, HZ = [], [], [], []
def yure(t):      # ふる動き: 0.3〜2.5秒に、横と縦へシャカシャカ
    e = max(0.0, math.sin(math.pi * min(1, max(0, (t - .30) / 2.2)))) ** .6; return .40 * e * math.sin(2 * math.pi * 3.3 * (t - .30)), .46 * e * math.sin(2 * math.pi * 3.3 * (t - .30) * .5 + .5)
PRE = 1.6; T = 4.0
for f in range(int((PRE + T) * 30)):
    for k in range(st):
        t = d.time - PRE; h_ = 1e-3; a, b, c = yure(t - h_), yure(t), yure(t + h_); m.opt.gravity[:] = (-(a[0] - 2 * b[0] + c[0]) / h_ ** 2 * 1.15, 0, -G - (a[1] - 2 * b[1] + c[1]) / h_ ** 2 * 1.15); mujoco.mj_step(m, d)
    if d.time >= PRE: P.append(d.xpos[1:].copy()); Q.append(d.xquat[1:].copy()); x, z = yure(d.time - PRE); HX.append(x); HZ.append(z)
P = np.array(P, np.float32); np.savez_compressed(sys.argv[1], pos=P, rot=np.array(Q, np.float32), kind=np.array([k for k, _, _ in L]), size=np.array(S), hx=HX, hz=HZ, box=(W, D, H), cam=(CX, CZ, CW, CH), at=AT)
print("個", P.shape, "外", int((np.abs(P) > np.array([W, D, H]) / 2 + .02).sum()), "速さの最大", round(float(np.abs(np.diff(P, axis=0)).max()), 2), "いちばん高い所", round(float(P[..., 2].max()), 2), "終わりの高さ", round(float(P[-1, :, 2].max()), 2))

# -*- coding: utf-8 -*-
"""「点棒は、なぜ読める？」の物理の計算（MuJoCo）。点棒が箱へ落ちて、はねて、重なる。
  <mujoco の python> tools/b3d/tenbo_sim.py <出力.npz>
npz: v[本数]（点数。25,000点の13本×組）・pos[コマ, 本数, 3]・rot[コマ, 本数, 4]。毎秒30コマ。点棒は長さ1・幅.09・厚み.055、箱の内側は 1.30×.80（底が z=0）"""
import sys
import numpy as np, mujoco
from tenbo import VAL, kazu
def run(kumi, seed, sec, dt=.001):
    rng = np.random.default_rng(seed); v = [x for _ in range(kumi) for x, n in zip(VAL, kazu(25000)) for _ in range(n)]; rng.shuffle(v); B = ""
    for i in range(len(v)):
        a, t = rng.uniform(-.5, .5), rng.uniform(-.5, .5); q = np.array([np.cos(a / 2) * np.cos(t / 2), np.sin(t / 2) * .3, np.cos(a / 2) * np.sin(t / 2), np.sin(a / 2)]); q /= np.linalg.norm(q)
        B += f'<body pos="{rng.uniform(-.08, .08):.3f} {rng.uniform(-.25, .25):.3f} {.7 + i * .20:.3f}" quat="{q[0]:.4f} {q[1]:.4f} {q[2]:.4f} {q[3]:.4f}"><freejoint/><geom type="box" size=".5 .045 .0275" mass=".01" friction=".35 .004 .0004" solref=".006 .55"/></body>'
    W = "".join(f'<geom type="box" pos="{x} {y} 4" size="{a} {b} 5" friction=".1 .001 .0001"/>' for x, y, a, b in ((-.70, 0, .05, .5), (.70, 0, .05, .5), (0, -.45, .75, .05), (0, .45, .75, .05)))
    m = mujoco.MjModel.from_xml_string(f'<mujoco><option timestep="{dt}" gravity="0 0 -10" integrator="implicitfast"/><size memory="200M"/><worldbody><geom type="plane" size="3 3 .1" friction=".5 .005 .0005"/>{W}{B}</worldbody></mujoco>'); d = mujoco.MjData(m); P, Q = [], []
    for f in range(int(sec * 30)):
        P.append(d.xpos[1:].copy()); Q.append(d.xquat[1:].copy())
        for _ in range(round(1 / 30 / dt)): mujoco.mj_step(m, d)
    P, Q = np.array(P, np.float32), np.array(Q, np.float32); print("本数", len(v), "止まった時の高さ", P[-1, :, 2].max().round(2), "箱の外", int((np.abs(P[-1, :, 0]) > .7).sum()), "最後の動き", np.abs(P[-1] - P[-4]).max().round(4)); return np.array(v), P, Q
if __name__ == "__main__":
    a, b = run(1, 3, 3.0), run(2, 5, 4.0); np.savez_compressed(sys.argv[1], **{k + s: x for s, r in (("1", a), ("4", b)) for k, x in zip(("v", "pos", "rot"), r)})

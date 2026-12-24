# -*- coding: utf-8 -*-
"""「いちばん強いのは、だれ？」の、押し入れから**ラスの日の額縁がなだれ落ちる**動き（物理エンジン MuJoCo）。saikyo3d.py の「負けは、忘れる」の場面が読む。
  <mujoco の python> tools/b3d/saikyo_sim.py <出力.npz>      （数秒。終わりに、床の上に落ち着いたか・めり込みが無いかを出す）
場所は部屋と同じ座標（床＝z 0・奥の壁＝y 3.05・押し入れのすき間＝x -.44〜.10）。額は 38×28×3cm・約0.5kg。0秒＝戸が開き始める瞬間
npz: pos[コマ,14,3]・rot[コマ,14,4]（w,x,y,z）・t0[14]（出てくる秒）。毎秒30コマ"""
import sys
import numpy as np
FPS, N, LEN = 30, 14, 3.6; W, D, H = .38, .030, .28; Y1 = 3.05; X0, X1 = -.44, .10
def main(out):
    import mujoco
    r = np.random.default_rng(7); box = lambda p, s, f=.6: f'<geom type="box" pos="{p[0]} {p[1]} {p[2]}" size="{s[0]} {s[1]} {s[2]}" friction="{f} .01 .001"/>'
    wall = box((X0 - 1.0, Y1 + .3, 1.2), (1.0, .34, 1.2), .3) + box((X1 + 1.0, Y1 + .3, 1.2), (1.0, .34, 1.2), .3) + box((0, Y1 + .3, 2.4), (2, .34, .55), .3) + box((-1.18, 2.60, .55), (.17, .12, .55), .4) + box((1.45, 2.70, .06), (.88, .35, .06))      # 押し入れの両側・上・上司・床の間
    z0 = [.22 + .125 * i for i in range(N)]; body = "".join(f'<body name="g{i}" pos="0 {9 + i} 1"><freejoint/><geom type="box" size="{W / 2} {D / 2} {H / 2}" mass=".5" friction=".45 .01 .001"/></body>' for i in range(N))
    m = mujoco.MjModel.from_xml_string(f'<mujoco><option timestep=".002" integrator="implicitfast" cone="elliptic"/><default><geom solref=".008 1" solimp=".92 .97 .001" condim="4"/></default><worldbody><geom type="plane" size="6 6 .1" friction=".55 .01 .001"/>{wall}{body}</worldbody></mujoco>'); d = mujoco.MjData(m)
    order = list(range(N)); t0 = np.zeros(N); st = []
    for k, i in enumerate(order):      # 下にある額から、すこしずつ早く出る。上のほうは、あとから落ちてくる
        t0[i] = .12 + .072 * k + r.uniform(0, .03); st.append((np.array([r.uniform(X0 + .20, X1 - .20), Y1 + .16, z0[i]]), np.array([r.uniform(-.35, .35), -r.uniform(1.0, 1.9), r.uniform(.1, .7)]), np.array([-r.uniform(1.5, 5.0), r.uniform(-1.2, 1.2), r.uniform(-2.2, 2.2)])))
    P, Q = [], []; step = round(1 / FPS / m.opt.timestep); on = np.zeros(N, bool)
    for s in range(int(LEN / m.opt.timestep) + 1):
        t = s * m.opt.timestep
        for i in range(N):
            if on[i]: continue
            p, v, w = st[i]; d.qpos[7 * i:7 * i + 3] = p if t >= t0[i] else (0, 9 + i, 1); d.qpos[7 * i + 3:7 * i + 7] = (1, 0, 0, 0); d.qvel[6 * i:6 * i + 3] = v if t >= t0[i] else 0; d.qvel[6 * i + 3:6 * i + 6] = w if t >= t0[i] else 0
            if t >= t0[i]: on[i] = True
        if s % step == 0: q = d.qpos.reshape(N, 7); P.append(q[:, :3].copy()); Q.append(q[:, 3:].copy())
        mujoco.mj_step(m, d)
    P, Q = np.array(P, np.float32), np.array(Q, np.float32); np.savez_compressed(out, pos=P, rot=Q, t0=t0.astype(np.float32)); v = np.linalg.norm(P[-1] - P[-4], axis=1) * FPS / 3; f = [int(np.ceil(t0[i] * FPS)) + 1 for i in range(N)]
    print(f"{len(P)}コマ ／ 出てくる秒 {np.round(t0, 2).tolist()}"); print("終わりの速さ（m/秒）いちばん大きい", round(float(v.max()), 3), "・いちばん低い所", round(float(min(P[f[i]:, i, 2].min() for i in range(N))), 3), "・手前まで", round(float(P[-1, :, 1].min()), 2), "・左右", np.round((P[-1, :, 0].min(), P[-1, :, 0].max()), 2).tolist())
if __name__ == "__main__": main(sys.argv[1])

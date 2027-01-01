# -*- coding: utf-8 -*-
"""「席に座ったら、まず何をする？」（suwaru3d.py）の、ばらばらの牌136枚の動き（物理エンジン MuJoCo）。牌どうしが重ならず、つきぬけない。
  <mujoco の python> tools/b3d/suwaru_sim.py <出力.npz>      （1〜2分。最後に、いちばん深い食いこみを出す）
長さは3Dの場面の単位（1＝10cm。牌 .24×.32×.17・卓の面 z 0）。毎秒30コマ。npz: <名>_p[コマ,136,3]・<名>_q[コマ,136,4]（w,x,y,z。牌の表が +z）
  dasu … 箱をかたむけて、ザーッと出す ／ maze … 伏せた牌を、4人の8つの手で混ぜる ／ otosu … 全自動卓の、まん中の穴へ落とす"""
import math, sys
import numpy as np
TW, TL, TT, N, FPS = .24, .32, .17, 136, 30
HX, HY = (.62, .80, .80, .80), (2.25, 2.80, 2.80, 2.80)      # 混ぜる手の円の真ん中（席から見て、横・卓の真ん中からの遠さ）。自分だけ、少し奥まで
def hand(s, sd, t):
    """混ぜる手の場所（席 s から見た x, y）。sd＝右1・左-1"""
    a = math.tau * 1.45 * (1 + .05 * math.sin(s * 2.3 + sd)) * t + s * 1.7 + (0 if sd > 0 else .9); return sd * (HX[s] + .26 + .46 * math.cos(a)), -HY[s] + (.50 if s == 0 else .34) * math.sin(a)
def hako(t):
    """牌の箱の、場所と、かたむき（x 軸まわり。奥へたおす）。t＝秒"""
    k = lambda a, b: (lambda q: q * q * (3 - 2 * q))(max(0., min(1., (t - a) / (b - a)))); return (0., -2.1 + .5 * k(.0, .7), 1.25 + .75 * k(.0, .6)), -2.45 * k(.08, .62)
HK = (3.3, 1.5, .95, .08)      # 箱の外がわ 横・奥・高さ・板の厚さ
def oshi(s, sd, t):
    """穴へ寄せる手"""
    q = max(0., min(1., t / 1.1)); return sd * (1.15 - .25 * q), -(3.35 - (1.25 if s == 0 else .75) * q)
W = lambda s, x, y: (math.cos(s * math.pi / 2) * x - math.sin(s * math.pi / 2) * y, math.sin(s * math.pi / 2) * x + math.cos(s * math.pi / 2) * y)
def sim(name, P0, Q0, sec, extra="", mocap=None, palm=None, F0=None, pre=0.0, hole=None, seki=range(4)):
    import mujoco
    G = f'type="box" size="{TW / 2 - .002:.4f} {TL / 2 - .002:.4f} {TT / 2 - .002:.4f}" mass=".02"'; B = "".join(f'<body name="t{i}" pos="{p[0]:.4f} {p[1]:.4f} {p[2]:.4f}" quat="{q[0]:.5f} {q[1]:.5f} {q[2]:.5f} {q[3]:.5f}"><freejoint/><geom {G}/></body>' for i, (p, q) in enumerate(zip(P0, Q0)))
    fl = '<geom type="plane" size="20 20 .1"/>' if hole is None else "".join(f'<geom type="box" pos="{x} {y} -.5" size="{a} {b} .5"/>' for x, y, a, b in ((hole + 2, 0, 2, 5), (-hole - 2, 0, 2, 5), (0, hole + 2, hole, 2), (0, -hole - 2, hole, 2))) + '<geom type="plane" pos="0 0 -4" size="20 20 .1"/>'; R = 3.86
    wl = "".join(f'<geom type="box" pos="{x} {y} 1" size="{a} {b} 1.2" friction=".05 .001 .0001"/>' for x, y, a, b in ((R + .2, 0, .2, 5), (-R - .2, 0, .2, 5), (0, R + .2, 5, .2), (0, -R - .2, 5, .2)))
    m = mujoco.MjModel.from_xml_string(f'<mujoco><option timestep=".002" integrator="implicitfast" cone="elliptic" gravity="0 0 -60"/><size memory="400M"/><default><geom friction=".34 .01 .0005" solref=".006 1" solimp=".93 .98 .004" condim="4"/></default><worldbody>{fl}{wl}{extra}{B}</worldbody></mujoco>'); d = mujoco.MjData(m); n0 = 7 * 0; P, Q = [], []; nxt = 0
    for k in range(int(round((pre + sec) / .002)) + 1):
        t = k * .002 - pre; x = d.qpos.reshape(N, 7); v = d.qvel.reshape(N, 6)
        if mocap: p, a = mocap(max(0, t)); d.mocap_pos[0] = p; d.mocap_quat[0] = (math.cos(a / 2), math.sin(a / 2), 0, 0)
        if palm:
            F, T = np.zeros((N, 2)), np.zeros(N)
            for s in seki:
                for sd in (1, -1):
                    h, h2 = np.array(W(s, *palm(s, sd, t))), np.array(W(s, *palm(s, sd, t + .002))); hv = (h2 - h) / .002; r = x[:, :2] - h; w = np.clip((.50 - np.linalg.norm(r, axis=1)) / .18, 0, 1) * (x[:, 2] < .7); f = 1.0 * (hv - v[:, :2]); l = np.linalg.norm(f, axis=1, keepdims=True) + 1e-9; f = f / l * np.minimum(l, 2.2) * w[:, None]; F += f; T += -.10 * (r[:, 0] * f[:, 1] - r[:, 1] * f[:, 0])
            d.xfrc_applied[1:, :2] = F; d.xfrc_applied[1:, 5] = T
        if F0: d.xfrc_applied[1 if not mocap else 2:, :3] = d.xfrc_applied[1 if not mocap else 2:, :3] * (1 if palm else 0) + F0(t, x, v)
        if t >= nxt - 1e-6: P.append(x[:, :3].copy()); Q.append(x[:, 3:].copy()); nxt += 1 / FPS
        mujoco.mj_step(m, d)
    P, Q = np.array(P, np.float32), np.array(Q, np.float32); up = 1 - 2 * (Q[-1, :, 1] ** 2 + Q[-1, :, 2] ** 2); pen = min([c.dist for c in d.contact[:d.ncon]] or [0]); print(f"{name}: {len(P)}コマ・表 {(up > .9).sum()}・裏 {(up < -.9).sum()}・ほか {(abs(up) <= .9).sum()}・食いこみ {pen:.4f}・広がり {np.abs(P[-1, :, :2]).max():.2f}・面より下 {(P[-1, :, 2] < -.1).sum()}", flush=True); return {name + "_p": P, name + "_q": Q}
def yaw(a, omote=False): return (math.cos(a / 2), 0, 0, math.sin(a / 2)) if omote else (0, math.cos(a / 2), math.sin(a / 2), 0)
def main(out):
    rd = np.random.default_rng(5); O = {}; w, l, h, e = HK; (bx, by, bz), _ = hako(0); g = [(ix, iy, iz) for iz in range(5) for iy in range(3) for ix in range(10)][:N]; P0 = [(bx + (ix - 4.5) * .30, by + (iy - 1) * .40, bz - h / 2 + e + .10 + iz * .185) for ix, iy, iz in g]; Q0 = [yaw(rd.uniform(-.1, .1), rd.random() < .5) for _ in g]
    bxs = "".join(f'<geom type="box" pos="{x} {y} {z}" size="{a} {b} {c}" friction=".08 .001 .0001" rgba="0 0 1 .3"/>' for x, y, z, a, b, c in ((0, 0, -h / 2 + e / 2, w / 2, l / 2, e / 2), (w / 2 - e / 2, 0, 0, e / 2, l / 2, h / 2), (-w / 2 + e / 2, 0, 0, e / 2, l / 2, h / 2), (0, l / 2 - e / 2, 0, w / 2, e / 2, h / 2), (0, -l / 2 + e / 2, 0, w / 2, e / 2, h / 2)))
    O.update(sim("dasu", P0, Q0, 2.2, f'<body name="hako" mocap="true" pos="{bx} {by} {bz}">{bxs}</body>', hako, pre=.25))
    c = [(x, y) for y in (np.arange(13) - 6) * .52 for x in (np.arange(13) - 6) * .52]; rd.shuffle(c); c = c[:N]; P0 = [(x + rd.uniform(-.03, .03), y + rd.uniform(-.03, .03), TT / 2 + .002) for x, y in c]; Q0 = [yaw(rd.uniform(0, 6.28)) for _ in c]
    O.update(sim("maze", P0, Q0, 3.0, palm=hand, pre=1.6)); O.update(sim("op", P0, Q0, 3.2, palm=hand, pre=1.0, seki=(1, 2, 3)))      # op＝自分は、まだ混ぜていない
    c = [(x, y) for y in (np.arange(15) - 7) * .43 for x in (np.arange(15) - 7) * .43 if max(abs(x), abs(y)) > 1.5]; rd.shuffle(c); c = c[:N]; P0 = [(x, y, TT / 2 + .002) for x, y in c]; Q0 = [yaw(rd.uniform(0, 6.28), rd.random() < .4) for _ in c]
    def yose(t, x, v): r = np.linalg.norm(x[:, :2], axis=1, keepdims=True); f = np.zeros((N, 3)); f[:, :2] = (-x[:, :2] / r * 4.6 - v[:, :2]) * .25 * np.clip((t - .05 - .18 * (r - 1.2)) / .2, 0, 1) * (x[:, 2:3] > -.2); return f
    O.update(sim("otosu", P0, Q0, 1.9, palm=None, F0=yose, hole=1.26))
    np.savez_compressed(out, **O)
if __name__ == "__main__": main(sys.argv[1])

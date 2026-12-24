# -*- coding: utf-8 -*-
"""家の手積み: 伏せた牌136枚を、4人の8つの手でガシャガシャかき混ぜる動き（物理エンジン MuJoCo）。jansoucut3d.py の「家だと 毎局これ」の場面が読む。
  <mujoco の python> tools/b3d/home_sim.py <出力.npz>      （約1分。最後に、重なり・伏せている枚数・動いた長さを出す）
2026-12-24 ユーザーの指摘: 前は、山や手牌が並んだまま、卓ごと回っていた。本当の家の麻雀は、牌を全部伏せて、ばらばらに散らして手でかき混ぜる。
手のひらは牌の上にのせて動かす。手のひらの下の牌は、こすれて手と同じ方へ引っぱられ（摩擦の上限つき）、ほかの牌に当たって押し合う。
npz: pos[コマ,136,3]・rot[コマ,136,4]（w,x,y,z）。30コマ毎秒。0コマ目＝場面の頭（もう混ぜている途中から始まる）
"""
import math, sys
import numpy as np
FPS = 30; TW, TL, TT = .0264, .0352, .0187; TOP = .76; N = 136; PRE, LEN = 1.6, 3.0      # PRE＝場面の頭までに、先に混ぜておく秒
HALF = .335                      # 牌が動ける広さ（緑のマットの内側）
CX, RX_, HZ = .095, .060, 1.5; CY = (-.165, -.180, -.275, -.180); RY_ = (.090, .085, .040, .085)      # 手の円: 体の真ん中からの横・横の大きさ・1秒に回る数・（席ごとの）卓の真ん中からの距離と前後の大きさ。向かいの人（席2）は顔も体も映るので、腕の届く所だけ
DY = (.06, .06, .08, .06)        # 体を卓へ寄せる量
PALM = .050                      # 手のひらの半径
def hand(k, sx, t):
    """席 k の手（sx=1 右・-1 左）の、席から見た場所 (x, y)。t＝場面の頭からの秒。左右は、外へ開く向きに回る。4人の速さとずれを少し変えて、そろわないようにする"""
    a = math.tau * HZ * (1 + .06 * math.sin(k * 2.3 + sx)) * (t + PRE) + k * 1.7 + (0 if sx > 0 else .9); return sx * (CX + RX_ * math.cos(a)), CY[k] + RY_[k] * math.sin(a)
def world(k, x, y): c, s = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2); return c * x - s * y, s * x + c * y
def main(out):
    import mujoco
    rng = np.random.default_rng(12); xs = (np.arange(12) - 5.5) * .0415; g = [(x, y) for y in xs for x in xs]; rng.shuffle(g); g = g[:N]
    body = "".join(f'<body name="t{i}" pos="{x + rng.uniform(-.003, .003):.4f} {y + rng.uniform(-.003, .003):.4f} {TT / 2 + .001 + .012 * (i % 3):.4f}" euler="180 0 {rng.uniform(0, 360):.1f}"><freejoint/><geom type="box" size="{TW / 2 - .0003:.5f} {TL / 2 - .0003:.5f} {TT / 2 - .0002:.5f}" mass=".021" friction=".22 .004 .0001"/></body>' for i, (x, y) in enumerate(g))
    wall = "".join(f'<geom type="box" pos="{x} {y} .02" size="{a} {b} .03" friction=".1 .001 .0001"/>' for x, y, a, b in ((HALF + .02, 0, .02, .5), (-HALF - .02, 0, .02, .5), (0, HALF + .02, .5, .02), (0, -HALF - .02, .5, .02)))
    m = mujoco.MjModel.from_xml_string(f'<mujoco><compiler angle="degree" eulerseq="XYZ"/><option timestep=".002" integrator="implicitfast" cone="elliptic"/><default><geom solref=".006 1" solimp=".92 .97 .001" condim="4"/></default><worldbody><geom type="plane" size="1 1 .1" friction=".30 .004 .0001"/>{wall}{body}</worldbody></mujoco>'); d = mujoco.MjData(m)
    P, Q = [], []; n = int((PRE + LEN) / m.opt.timestep); step = 1 / FPS / m.opt.timestep; nxt = PRE / m.opt.timestep; qa = np.arange(N) * 7
    for s in range(n):
        t = s * m.opt.timestep - PRE; p = d.qpos.reshape(N, 7)[:, :2]; v = d.qvel.reshape(N, 6)[:, :2]; F = np.zeros((N, 2)); T = np.zeros(N); up = ease((t + PRE) / .5)
        for k in range(4):
            for sx in (1, -1):
                h = np.array(world(k, *hand(k, sx, t))); hv = (np.array(world(k, *hand(k, sx, t + .002))) - np.array(world(k, *hand(k, sx, t - .002)))) / .004; r = p - h; w = np.clip((PALM + .012 - np.linalg.norm(r, axis=1)) / .020, 0, 1)
                f = 1.1 * (hv - v); l = np.linalg.norm(f, axis=1, keepdims=True) + 1e-9; f = f / l * np.minimum(l, .55) * w[:, None] * up; F += f; T += -.35 * (r[:, 0] * f[:, 1] - r[:, 1] * f[:, 0])      # 手のひらのこすれ（強さの上限つき）と、はしを引っぱられて回る力
        d.xfrc_applied[1:, :2] = F; d.xfrc_applied[1:, 2] = -.12 * (np.linalg.norm(F, axis=1) > .01); d.xfrc_applied[1:, 5] = T; mujoco.mj_step(m, d)
        if s >= nxt - 1e-6: q = d.qpos.reshape(N, 7); a = q[:, :3].copy(); a[:, 2] += TOP; P.append(a); Q.append(q[:, 3:].copy()); nxt += step
    P, Q = np.array(P, np.float32), np.array(Q, np.float32); np.savez_compressed(out, pos=P, rot=Q)
    up_ = 1 - 2 * (Q[..., 1] ** 2 + Q[..., 2] ** 2); mv = np.linalg.norm(np.diff(P[..., :2], axis=0), axis=2).sum(0); print(f"{len(P)}コマ ／ 伏せている牌 {int((up_[-1] < -.9).sum())}枚・表 {int((up_[-1] > .9).sum())}枚・立っている {int((abs(up_[-1]) <= .9).sum())}枚 ／ 動いた長さ 真ん中の値 {np.median(mv) * 100:.0f}cm・いちばん短い {mv.min() * 100:.1f}cm ／ 広がり {np.abs(P[-1, :, :2]).max():.3f}m ／ いちばん高い {P[..., 2].max() - TOP:.3f}m")
def ease(k): k = max(0., min(1., k)); return k * k * (3 - 2 * k)
if __name__ == "__main__": main(sys.argv[1])

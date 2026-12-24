# -*- coding: utf-8 -*-
"""「点数計算マシン」の、牌のドミノの動き（物理エンジン MuJoCo）。machine3d.py が読む npz を書く。
  <mujoco の python> tools/b3d/machine_sim.py <出力.npz>      （pip install mujoco numpy。1分たらず）
国士無双の14枚が S の字に倒れていき、最後にリーチ棒（1,000点棒）が倒れて、卓のふちに乗った4つの玉を押し出す。
大きさは3Dの場面の単位（牌の高さ 約1.13）。重力 G=17 は、牌を大きく撮ったスローモーションの速さ（machine_t.py と同じ）
npz: pos[コマ, 15, 3]・rot[コマ, 15, 4]（0〜13＝牌・14＝リーチ棒。体の真ん中と向き）・orb[コマ, 4, 3]・fall[14]（倒れ始めた秒）・hit（玉が動きだした秒）。毎秒30コマ
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine_t import DOMINO, HT, WT, DT, STICK, RIM_Y, RIM_W, RIM_H, ORB_R, G
FPS, SEC, dt = 30, 9.0, .0005
def run(mu=.08, up=.12, W=3.0):
    """mu＝牌と牌のまさつ（床は .95。床まですべると、次の牌が倒れずに押されて動く）・up＝牌の重心を上げる量（本物の牌は厚くて、押されても倒れきらない。少しだけ頭を重くすると、きれいに続けて倒れる）"""
    import mujoco
    q = lambda th: f"{math.cos(th / 2):.6f} 0 0 {math.sin(th / 2):.6f}"; con = f'friction="{mu} .005 .0005" solref=".004 1.0" solimp=".95 .99 .001"'
    B = "".join(f'<body name="t{k}" pos="{x:.5f} {y:.5f} {HT / 2 + .0005:.5f}" quat="{q(th)}"><freejoint/><geom type="box" size="{WT / 2 - .03:.5f} {DT / 2 - .03:.5f} {HT / 2 - .03:.5f}" mass="0.001" {con} margin=".03" gap="0"/><inertial pos="0 0 {up}" mass="1" diaginertia="{(HT ** 2 + DT ** 2) / 12:.4f} {(HT ** 2 + WT ** 2) / 12:.4f} {(WT ** 2 + DT ** 2) / 12:.4f}"/></body>' for k, (x, y, th) in enumerate(DOMINO))
    B += f'<body name="stick" pos="0 {STICK[0]:.5f} {STICK[3] / 2 + .0005:.5f}"><freejoint/><geom type="box" size="{STICK[1] / 2:.5f} {STICK[2] / 2:.5f} {STICK[3] / 2:.5f}" mass="1.1" {con}/></body>'
    B += "".join(f'<body name="o{i}" pos="{(i - 1.5) * .62:.5f} {RIM_Y:.5f} {RIM_H + ORB_R + .0005:.5f}"><freejoint/><geom type="sphere" size="{ORB_R}" mass=".25" friction=".5 .01 .012" condim="6" solref=".006 .5"/></body>' for i in range(4))
    M = mujoco.MjModel.from_xml_string(f'<mujoco><option timestep="{dt}" gravity="0 0 {-G}" cone="elliptic"/><worldbody><geom type="plane" size="40 40 .1" friction=".95 .005 .0005" priority="1" solref=".004 1.0" solimp=".95 .99 .001"/><geom type="box" size="8 {RIM_W / 2} {RIM_H / 2}" pos="0 {RIM_Y} {RIM_H / 2}" {con}/>{B}</worldbody></mujoco>'); D = mujoco.MjData(M)
    th = DOMINO[0][2]; vy, vz = W * HT / 2, W * DT / 2; D.qvel[:6] = (-vy * math.sin(th), vy * math.cos(th), vz, -W, 0, 0); P, Q, O = [], [], []; st = round(1 / FPS / dt)      # 1枚目を、前（おく）へ押す。下の前の辺を軸に回る速さ（体の真ん中の速さも合わせないと、床にはじかれて倒れない）
    for f in range(int(SEC * FPS)):
        P.append(D.xpos[1:16].copy()); Q.append(D.xquat[1:16].copy()); O.append(D.xpos[16:20].copy())
        for _ in range(st): mujoco.mj_step(M, D)
    P, Q, O = map(np.array, (P, Q, O)); up = 1 - 2 * (Q[..., 1] ** 2 + Q[..., 2] ** 2); ang = np.degrees(np.arccos(np.clip(up, -1, 1)))
    fall = np.array([(np.argmax(ang[:, k] > 4) if (ang[:, k] > 4).any() else 999) / FPS for k in range(15)]); mv = np.linalg.norm(O - O[8:9], axis=2)[8:].max(1); hit = (8 + np.argmax(mv > .02)) / FPS if (mv > .02).any() else -1
    return P, Q, O, fall, hit, ang
if __name__ == "__main__":
    P, Q, O, fall, hit, ang = run(); np.savez_compressed(sys.argv[1], pos=P.astype(np.float32), rot=Q.astype(np.float32), orb=O.astype(np.float32), fall=fall, hit=hit)
    print("倒れ始め", np.round(fall, 2)); print("止まった時の傾き", np.round(ang[-1]).astype(int)); print("玉が動く", round(hit, 2), "秒・3秒後の玉", np.round(O[min(len(O) - 1, int((hit + .6) * FPS))], 2).tolist())

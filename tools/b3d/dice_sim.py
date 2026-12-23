# -*- coding: utf-8 -*-
"""アプリの「サイコロ」の転がり方を、物理の計算（MuJoCo）で作る（2026-12-24）。結果は assets/dice.js が読む（assets/dice/roll.json）。
2つの角の丸いサイコロを、手前（自分の席）から、牌の山にかこまれた中へ投げる。目は、面の付け方をあとから変えて出すので、転がり方と目は関係ない（どの目も同じ確率。乱数はアプリの側）。
  pip install mujoco numpy → python dice_sim.py <出力 roll.json> [試す回数]
形: 1本＝{n: コマ数, d: [サイコロ2つ分の base64（1コマ＝位置3つ・向き4つを 16ビットの整数）], up: [止まった時に上を向く面 0〜5（+x -x +y -y +z -z）], hit: [[秒, 強さ]…]（音と振動）}
"""
import base64, json, sys
import numpy as np, mujoco

A = .145 / 2; R = .30 * A      # 半分の大きさ・角の丸み（assets/dice.js と同じ）
IN = .2512; WALLH = .070      # 牌の山の内がわ（dice3d.py: .284 − 牌の長さの半分）・山の高さ
FPS = 60; DT = .0005; G = -26

def rounded(n=5):
    P = []; h = A - R
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for i in range(n):
                    for j in range(n):
                        a, b = i / (n - 1) * np.pi / 2, j / (n - 1) * np.pi / 2; v = np.array([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)]); P.append((np.array([h, h, h]) + v * R) * [sx, sy, sz])
    return np.unique(np.round(np.array(P), 6), axis=0)
V = " ".join(f"{x:.6f}" for x in rounded().ravel())
CON = 'friction=".62 .004 .0008" solref="-90000 -190" solimp=".95 .99 .001"'
W = "".join(f'<geom type="box" size="{sx} {sy} {h}" pos="{x} {y} {h}" {CON}/>' for x, y, sx, sy, h in ((0, -IN - .03, .4, .03, WALLH / 2), (0, IN + .03, .4, .03, .5), (-IN - .03, 0, .03, .4, .5), (IN + .03, 0, .03, .4, .5)))
XML = f'''<mujoco><option timestep="{DT}" gravity="0 0 {G}" cone="elliptic" impratio="5"/><asset><mesh name="die" vertex="{V}"/></asset><worldbody><geom type="plane" size="2 2 .1" {CON}/>{W}
{"".join(f'<body name="d{k}"><freejoint/><geom type="mesh" mesh="die" mass=".1" {CON}/></body>' for k in range(2))}</worldbody></mujoco>'''
M = mujoco.MjModel.from_xml_string(XML); D = mujoco.MjData(M)

def rot(q): r = np.zeros(9); mujoco.mju_quat2Mat(r, q); return r.reshape(3, 3)
def trial(rng):
    mujoco.mj_resetData(M, D); side = rng.choice([-1, 1]); x0 = side * rng.uniform(.0, .14)
    for k in range(2):
        q = rng.normal(size=4); q /= np.linalg.norm(q); o = 7 * k
        D.qpos[o:o + 3] = [x0 + (k - .5) * .20, -1.06 - .07 * rng.uniform(-1, 1), .50 + .05 * rng.uniform(-1, 1)]; D.qpos[o + 3:o + 7] = q
        v = 6 * k; D.qvel[v:v + 3] = [-x0 * 1.3 + rng.uniform(-.45, .45) + (k - .5) * .2, rng.uniform(3.5, 4.5), rng.uniform(.9, 1.9)]; D.qvel[v + 3:v + 6] = rng.normal(size=3) * 7 + [-16, 0, 0]
    F, hits, prev, quiet = [], [], None, 0; st = round(1 / FPS / DT)
    for f in range(int(2.2 * FPS)):
        F.append(D.qpos.copy()); imp = 0
        for _ in range(st):
            v0 = D.qvel.copy(); mujoco.mj_step(M, D); dv = np.linalg.norm((D.qvel - v0)[[0, 1, 2, 6, 7, 8]] - np.array([0, 0, G * DT] * 2)); imp += dv
        hits.append(imp); e = np.linalg.norm(D.qvel[[0, 1, 2, 6, 7, 8]]) + .06 * np.linalg.norm(D.qvel[[3, 4, 5, 9, 10, 11]]); quiet = quiet + 1 if e < .02 else 0
        if quiet >= 3: break
    return np.array(F), np.array(hits), quiet >= 3

def judge(F):
    """見やすい止まり方だけを選ぶ。点が低いほどよい。だめなら None"""
    a, b = F[-1][:7], F[-1][7:]; up = []
    for p in (a, b):
        m = rot(p[3:]); z = m[2]; i = int(np.argmax(np.abs(z)))
        if abs(z[i]) < .9995 or abs(p[2] - A) > .002 or max(abs(p[0]), abs(p[1])) > IN - A * 1.02: return None
        up.append(i * 2 + (0 if z[i] > 0 else 1))
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1]); T = len(F) / FPS
    if dx < .165 or np.hypot(dx, dy) > .33 or dy > .16 or not .95 <= T <= 1.45 or min(a[1], b[1]) < -.085: return None      # 手前の山に近いと、山のかげで下が見えない
    if F[20:, [2, 9]].max() > .36: return None
    turn = 0      # 転がった量（少ないと、すべっただけに見える）
    for o in (3, 10): q = F[:, o:o + 4]; turn += np.degrees(2 * np.arccos(np.clip(np.abs((q[1:] * q[:-1]).sum(1)), 0, 1))).sum()
    if turn < 900: return None
    cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    return abs(cx) * 2 + abs(cy) * 1.2 + abs(T - 1.2) + dy, up, round(T, 2), round(turn)

if __name__ == "__main__":
    out = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 500; rng = np.random.default_rng(20261224); C = []
    for t in range(n):
        F, H, ok = trial(rng)
        if not ok: continue
        j = judge(F)
        if j: C.append((j[0], F, H, *j[1:]))
    C.sort(key=lambda c: c[0]); print("使えるもの", len(C), "/", n)
    pick = []
    for c in C:      # 止まる場所が似たものは1つにする
        e = c[1][-1][[0, 1, 7, 8]]; m = e[[2, 3, 0, 1]]
        if all(min(np.linalg.norm(e - p[1][-1][[0, 1, 7, 8]]), np.linalg.norm(m - p[1][-1][[0, 1, 7, 8]])) > .10 for p in pick): pick.append(c)
        if len(pick) == 8: break
    J = []
    for s, F, H, up, T, turn in pick:
        d = []
        for k in range(2):
            X = F[:, 7 * k:7 * k + 7].copy()
            for i in range(1, len(X)):
                if (X[i, 3:] * X[i - 1, 3:]).sum() < 0: X[i, 3:] *= -1
            X[:, :3] = np.clip(X[:, :3], -1, 1); d.append(base64.b64encode(np.round(X * 32000).astype("<i2").tobytes()).decode())
        hv = [[round(i / FPS, 3), round(float(min(1, H[i] / 6)), 2)] for i in range(1, len(H)) if H[i] > .9 and H[i] == H[max(0, i - 2):i + 3].max()]
        J.append(dict(n=len(F), d=d, up=up, hit=hv)); print("点", round(s, 3), "長さ", T, "回転", turn, "上の面", up, "止まる所", np.round(F[-1][[0, 1, 7, 8]], 3), "当たり", len(hv), "いちばん高い", round(float(F[:, [2, 9]].max()), 2))
    open(out, "w").write(json.dumps(dict(by="tools/b3d/dice_sim.py", fps=FPS, half=A, round=R, s=32000, r=J), separators=(",", ":")) + "\n"); import os; print("書いた", out, os.path.getsize(out), "バイト")

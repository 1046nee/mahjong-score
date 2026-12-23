# -*- coding: utf-8 -*-
"""全自動卓の牌136枚の動き（物理エンジン MuJoCo）。jansou3d.py が読む npz を書く。
  <mujoco の python> tools/b3d/jansou_sim.py <出力.npz>      （pip install mujoco numpy。2つを同時に計算して4〜8分）
流れ: 打ち終わった形 → 8つの手で真ん中へ寄せる → 四角いふたが上がり、四角い穴へ落ちる → 回る皿と逆に回る羽根で混ざる
  → 4か所の磁石のローラーが1枚ずつくっつけて持ち上げる → 斜めのベルト → 角で2枚重ね → 押し板が17列の山へ押しこむ
  牌どうし・牌と卓・皿・羽根・手は、全部ぶつかり合いの計算。ローラーにくっついたあとは、ローラーとベルトの面の速さで進む。山は、押し板がふれた分だけ列ごと動く
npz: A_* ＝1組目（拾って山にするまで）・M_* ＝2組目（拾わずに混ぜつづける）。pos[コマ,136,3]・rot[コマ,136,4]・ang（皿）・fin（羽根）。30コマ毎秒。0コマ目＝打ち終わった形
     push[コマ,4]＝押し板の、席から見た x。pick＝[牌, 席, 何枚目, 秒]
時刻（秒）と形の値は、下の定数を jansou3d.py も使う
"""
import math, os, sys
import numpy as np
FPS = 30; TW, TL, TT = .0264, .0352, .0187; TOP = .76; N = 136
HOLE = .125                      # 四角いふた・穴の、真ん中から辺まで
T_OPEN = 3.10; T_LID = .55       # 手で寄せ始めてから、ふたが上がりきるまで・上がるのにかかる時間
T_SHUT = 6.0                     # ふたが下り始める
T_PICK = 8.0; T_ALLUP = 22.0    # 拾い始め・全部拾い終わる目標
LEN = 25.4                       # 計算する長さ
DRUM = dict(z=.535, r1=.262, slope=.14, hub=.040, hub_h=.024, cap_h=.022, fin_z=.040, fin_h=.028); BASE = .487      # 皿: 真ん中が高く、ふちへ下がる円すい
WY = .262; ZW = .665; HALF = 17 * TW / 2
RP = .020; RC = .222; ZC = .613  # 磁石のローラー: 半径・卓の真ん中からの距離・軸の高さ
VB = .32                         # ベルトの速さ
def floor_z(r): return DRUM["z"] + DRUM["slope"] * (DRUM["r1"] - np.minimum(r, DRUM["r1"]))
def ease(k): k = max(0., min(1., k)); return k * k * (3 - 2 * k)
def sg(t, a, b): return max(0., min(1., (t - a) / (b - a)))
LIM = [float(x) for x in os.environ.get("SIM_LIM", ".045,.05").split(",")]      # 磁石がとどく距離（すぐ・待つほど遠くまで）
def lid_up(tau): return ease(sg(tau, T_OPEN - T_LID, T_OPEN)) * (1 - ease(sg(tau, T_SHUT, T_SHUT + .7)))
LIFT = .20
def spin(tau):      # 皿の回る速さ（ふたが開いたら、ゆっくり回り始める）
    return (2.5 + 1.0 * sg(tau, 17, 20)) * ease(sg(tau, T_OPEN - .1, T_OPEN + 1.3)) * math.tanh(3.2 * math.cos(math.pi * max(0, min(16.8, tau) - 8.4) / 4.2)) / math.tanh(3.2)      # 洗濯機のように、4秒ごとに回る向きが変わる（同じ向きだけだと、ローラーの間で牌がつまって動かなくなった）
# ---------- 手（描く側も同じ動きを使う） ----------
HK = [(0, .048, -.455, .0), (.40, .13, -.385, .03), (1.05, .12, -.265, .025), (1.30, .16, -.30, .06), (1.55, .20, -.385, .03), (2.15, .15, -.25, .025), (2.45, .18, -.31, .06), (2.70, .14, -.36, .03), (3.35, .11, -.225, .025),
      (3.60, .17, -.30, .06), (3.85, .21, -.36, .03), (4.40, .13, -.225, .025), (5.0, .13, -.21, .025), (5.6, .048, -.455, .0)]
def hand(s, sx, tau):
    """席 s の手（sx=1 右・-1 左）の、席から見た場所（卓の面からの高さ）"""
    t = tau - (0 if tau <= 0 else .10 * math.sin(s * 2.1 + (sx > 0) * 1.3) * sg(tau, 0, .5)); i = 0
    while i < len(HK) - 2 and t > HK[i + 1][0]: i += 1
    a, b = HK[i], HK[i + 1]; k = ease(sg(t, a[0], b[0])); return tuple((a[j] + (b[j] - a[j]) * k) * (sx if j == 1 else 1) for j in (1, 2, 3))
# ---------- 四元数 ----------
def qm(a, b): w, x, y, z = a; W, X, Y, Z = b; return np.array([w*W-x*X-y*Y-z*Z, w*X+x*W+y*Z-z*Y, w*Y-x*Z+y*W+z*X, w*Z+x*Y-y*X+z*W])
def qz(a): return np.array([math.cos(a / 2), 0, 0, math.sin(a / 2)])
def qR(q): w, x, y, z = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)], [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)], [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]])
def Rq(M):
    t = np.trace(M)
    if t > 0: s = math.sqrt(t + 1) * 2; q = [s / 4, (M[2, 1] - M[1, 2]) / s, (M[0, 2] - M[2, 0]) / s, (M[1, 0] - M[0, 1]) / s]
    else:
        i = int(np.argmax(np.diag(M))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-12, 1 + M[i, i] - M[j, j] - M[k, k])) * 2; q = [0] * 4; q[0] = (M[k, j] - M[j, k]) / s; q[i + 1] = s / 4; q[j + 1] = (M[j, i] + M[i, j]) / s; q[k + 1] = (M[k, i] + M[i, k]) / s
    return np.array(q) / np.linalg.norm(q)
def slerp(a, b, k):
    d = float(a @ b)
    if d < 0: b, d = -b, -d
    if d > .9995: q = a + (b - a) * k; return q / np.linalg.norm(q)
    th = math.acos(min(1, d)); return (math.sin((1 - k) * th) * a + math.sin(k * th) * b) / math.sin(th)
Q180 = np.array([0., 1, 0, 0])
# ---------- 席0の、ローラー → ベルト → 角 の道 ----------
Ev = np.array([-1, -1, 0]) / math.sqrt(2); Zv = np.array([0, 0, 1.]); CP = Ev * RC + Zv * ZC; ST = np.array([-.262, -WY, ZW + TT / 2])
def _beta():
    lo, hi = -.2, 1.4
    for _ in range(60):
        b = (lo + hi) / 2; p = CP + (RP + TT / 2) * (-Ev * math.sin(b) + Zv * math.cos(b)); v = ST - p; g = math.atan2(v @ Zv, v @ Ev)
        if g > b: lo = b
        else: hi = b
    return b
BETA = _beta(); NB = -Ev * math.sin(BETA) + Zv * math.cos(BETA); DB = Ev * math.cos(BETA) + Zv * math.sin(BETA); RT = RP + TT / 2; ARC = RT * (math.pi - BETA); P1 = CP + RT * NB; LB = float((ST - P1) @ DB); T_ARC = ARC / VB; T_BELT = T_ARC + LB / VB
def carry(u):
    """くっついてから u 秒後の、牌の真ん中と向き（席0）。牌の表がローラーとベルトの面につく → 角では表が下"""
    s = max(0., min(ARC + LB, u * VB))
    if s < ARC: th = s / RT; n = -Zv * math.cos(th) - Ev * math.sin(th); d = -Ev * math.cos(th) + Zv * math.sin(th); return CP + RT * n, Rq(np.stack([np.cross(d, -n), d, -n], 1))
    q = Rq(np.stack([np.cross(DB, -NB), DB, -NB], 1)); k = ease(sg(s, ARC + LB - .055, ARC + LB)); return P1 + DB * (s - ARC), slerp(q, Q180, k)
PUSH0 = ST[0] - TW / 2 - .004; T_PUSH = .20      # 押し板の待つ場所・押す時間
def rail(tk):
    """席0の34枚の、くっついた時刻 tk[j] → 関数(j, t)＝角に着いた後の場所 と、押し板の x(t)"""
    arr = [t + T_BELT for t in tk]; st = [arr[2 * p + 1] + .05 if 2 * p + 1 < len(arr) else 1e9 for p in range(17)]; x0 = -HALF + TW / 2; XE = x0 - TW / 2
    def px(t):
        for p in range(17):
            if st[p] <= t < st[p] + T_PUSH: return PUSH0 + (XE - PUSH0) * ease((t - st[p]) / T_PUSH)
            if st[p] + T_PUSH <= t < st[p] + T_PUSH + .10: return XE + (PUSH0 - XE) * ease((t - st[p] - T_PUSH) / .10)
        return PUSH0
    def at(j, t):
        p = j // 2; up = j % 2 == 0; x = ST[0]
        for r in range(p, 17):      # 押し板が前の列にふれた所から、列ごと右へ動く
            if t < st[r]: break
            f = max(px(t), PUSH0) if t < st[r] + T_PUSH else XE; x = max(x, f + TW / 2 + TW * (r - p))
        z = ZW + TT / 2 + (TT + .0004) * (ease(sg(t, arr[j] + .02, arr[j] + .12)) if up else 0); z += .0012 * ease(sg(t, arr[j] + .02, arr[j] + .12)) * (1 - ease(sg(t, st[p], st[p] + .05))) if up else 0
        return np.array([x, ST[1], z]), Q180
    return at, px, arr
RIICHI = (1, 2)      # リーチ棒を出している席
def play():
    P = np.zeros((N, 3)); Q = np.zeros((N, 4)); face = np.array([math.sqrt(.5), math.sqrt(.5), 0, 0]); n = 0
    rot = lambda s, v: qR(qz(s * math.pi / 2)) @ np.array(v)
    W = [(rot(i // 34, (-HALF + TW * ((i % 34) // 2 + .5), -WY, TOP + TT * (1 - i % 2 + .5) + .0004 * (1 - i % 2))), qm(qz((i // 34) * math.pi / 2), Q180)) for i in range(N)]
    for s in range(4):
        for j in range(13): P[n] = rot(s, (-.170 + j * .0268, -.335, TOP + TL / 2)); Q[n] = qm(qz(s * math.pi / 2), face); n += 1
        for j in range(9): P[n] = rot(s, (-.070 + (j % 6) * .0275, -.168 - (j // 6) * .038, TOP + TT / 2 + .001)); Q[n] = qz(s * math.pi / 2); n += 1
        if s in RIICHI: P[n - 1] = rot(s, (-.070 + 2 * .0275 + .0046, -.206, TOP + TT / 2 + .001)); Q[n - 1] = qz(s * math.pi / 2 + math.pi / 2)      # リーチした人の最後の捨て牌は横向き
    for i in range(n, N): P[i], Q[i] = W[i]
    return P, Q
def model():
    import mujoco
    seg = 48; r1 = DRUM["r1"]; v = [(r * math.cos(math.tau * a / seg), r * math.sin(math.tau * a / seg), z) for r, z in ((.02, DRUM["slope"] * (r1 - .02)), (r1, 0), (r1, -.03)) for a in range(seg)]
    X = ['<mujoco><compiler angle="radian"/><option timestep="0.002" cone="elliptic" impratio="3" iterations="12" tolerance="1e-7"><flag multiccd="enable"/></option><size memory="800M"/>',
         '<default><geom solref="0.005 1" solimp="0.9 0.98 0.001" friction="0.32 0.002 0.0001" contype="2" conaffinity="0"/></default>', f'<asset><mesh name="cone" vertex="{" ".join(f"{c:.5f}" for p in v for c in p)}"/><mesh name="cap" vertex="{" ".join(f"{r_*math.cos(math.tau*a/16):.5f} {r_*math.sin(math.tau*a/16):.5f} {z_:.4f}" for r_, z_ in ((.046, 0), (.019, DRUM["cap_h"])) for a in range(16))}"/></asset><worldbody>']
    B = lambda p, h, extra="": X.append(f'<geom type="box" pos="{p[0]} {p[1]} {p[2]}" size="{h[0]} {h[1]} {h[2]}" {extra}/>')
    m = (HOLE + .003 + .50) / 2; w = (.50 - HOLE - .003) / 2
    for sx in (-1, 1): B((sx * m, 0, TOP - .02), (w, .5, .02)); B((0, sx * m, TOP - .02), (HOLE + .003, w, .02))
    for sx in (-1, 1): B((sx * .395, 0, TOP + .03), (.02, .42, .05), 'friction="0.1 0.001 0.0001"'); B((0, sx * .395, TOP + .03), (.42, .02, .05), 'friction="0.1 0.001 0.0001"')
    ns = 40
    for a in range(ns): t = math.tau * (a + .5) / ns; B(((r1 + .010) * math.cos(t), (r1 + .010) * math.sin(t), .625), (.012, r1 * math.pi / ns + .004, .11), f'euler="0 0 {t}" friction="0.08 0.001 0.0001"')
    X.append(f'<geom type="cylinder" pos="0 0 .76" size=".018 .20" friction="0.1 0.001 0.0001"/>')
    for s in range(4):      # ローラー（くっついていない牌には、ただの丸い棒）
        t = s * math.pi / 2 + math.radians(225); c = (RC * math.cos(t), RC * math.sin(t), ZC); a = (-math.sin(t) * .024, math.cos(t) * .024)
        X.append(f'<geom type="capsule" fromto="{c[0]-a[0]} {c[1]-a[1]} {c[2]} {c[0]+a[0]} {c[1]+a[1]} {c[2]}" size="{RP-.002}" friction="0.05 0.001 0.0001"/>')
    X.append(f'<body name="disk" pos="0 0 {DRUM["z"]}"><joint name="jd" type="hinge" axis="0 0 1" armature="500"/><geom type="mesh" mesh="cone" mass="5" friction="0.26 0.002 0.0001"/></body>')
    X.append(f'<body name="fin" pos="0 0 {DRUM["z"]}"><joint name="jf" type="hinge" axis="0 0 1" armature="500"/><geom type="cylinder" pos="0 0 {DRUM["hub"]+.004}" size=".045 {DRUM["hub_h"]/2}" mass="1"/><geom type="mesh" mesh="cap" pos="0 0 {DRUM["hub"]+.004+DRUM["hub_h"]/2}" mass="1" friction="0.05 0.001 0.0001"/>')
    for q in range(3): t = math.tau * q / 3; X.append(f'<geom type="box" pos="{.105*math.cos(t)} {.105*math.sin(t)} {DRUM["fin_z"]}" size=".065 .005 {DRUM["fin_h"]/2}" euler="0 {math.atan(DRUM["slope"])} {t}" mass="1" friction="0.15 0.001 0.0001"/>')
    X.append('</body>'); X.append(f'<body name="lid" mocap="true" pos="0 0 {TOP-.004}"><geom type="box" size="{HOLE} {HOLE} .008"/></body>')
    for i in range(8): X.append(f'<body name="h{i}" mocap="true" pos="0 0 2"><geom type="box" size=".034 .010 .024" friction="0.15 0.001 0.0001"/></body>')
    P, Q = play()
    for i in range(N): X.append(f'<body name="t{i}" pos="{P[i][0]} {P[i][1]} {P[i][2]}" quat="{Q[i][0]} {Q[i][1]} {Q[i][2]} {Q[i][3]}"><freejoint/><geom type="box" size="{TW/2-.0002} {TL/2-.0002} {TT/2-.0002}" mass=".02" contype="1" conaffinity="3"/></body>')
    X.append('</worldbody></mujoco>'); return mujoco.MjModel.from_xml_string("\n".join(X))
def run(out, pick):
    import mujoco, time
    m = model(); d = mujoco.MjData(m); rng = np.random.default_rng(3 if pick else 8); nf = int(LEN * FPS) + 1; dt = m.opt.timestep; sub = 16; dt = m.opt.timestep = 1 / FPS / sub
    jt = np.array([m.joint(j).qposadr[0] for j in range(m.njnt) if m.jnt_type[j] == 0]); jv = np.array([m.joint(j).dofadr[0] for j in range(m.njnt) if m.jnt_type[j] == 0]); bt = np.array([m.body(f"t{i}").id for i in range(N)]); gt = np.array([m.body_geomadr[b] for b in bt])
    qd, qf = m.joint("jd").qposadr[0], m.joint("jf").qposadr[0]; vd, vf = m.joint("jd").dofadr[0], m.joint("jf").dofadr[0]; ml = m.body("lid").mocapid[0]; mh = [m.body(f"h{i}").mocapid[0] for i in range(8)]
    PO = np.zeros((nf, N, 3)); RO = np.zeros((nf, N, 4)); AN = np.zeros(nf); FN = np.zeros(nf); PU = np.full((nf, 4), PUSH0); cap = {}; tk = [[] for _ in range(4)]; ids = [[] for _ in range(4)]; done = np.zeros(N, bool); per = (T_ALLUP - T_PICK - .4) / 34; hz = np.array([.09 * math.sin(i * 7.7) for i in range(N)]); t0 = time.time()
    rs = [qz(s * math.pi / 2) for s in range(4)]; RS_ = [qR(q) for q in rs]; gate = [T_PICK + .09 * s for s in range(4)]
    for f in range(nf):
        PO[f] = d.xpos[bt] if f else m.body_pos[bt]; RO[f] = d.xquat[bt] if f else m.body_quat[bt]; AN[f] = d.qpos[qd]; FN[f] = d.qpos[qf]
        for k in range(sub):
            tau = f / FPS + k * dt; w = spin(tau); d.qvel[vd] = w; d.qvel[vf] = -w * .75
            d.mocap_pos[ml] = (0, 0, TOP - .004 + LIFT * lid_up(tau))
            for i in range(8):
                s, sx = i // 2, 1 if i % 2 else -1; x, y, z = hand(s, sx, tau); d.mocap_pos[mh[i]] = RS_[s] @ np.array((x, y, TOP + (z if tau < 5.5 else .3))); d.mocap_quat[mh[i]] = qm(rs[s], qz(sx * .25))
            p = d.qpos[jt[:, None] + np.arange(3)]; v = d.qvel[jv[:, None] + np.arange(3)]; F = np.zeros((N, 3)); on = (p[:, 2] > TOP) & (tau > .35)
            if on.any() and tau < 7.5:      # 手がならして寄せる力（卓の上の牌だけ・上限つき）
                r = np.maximum(np.abs(p[:, 0]), np.abs(p[:, 1])); op = tau > T_OPEN - .25; dr = -p[:, :2] / (np.linalg.norm(p[:, :2], axis=1)[:, None] + 1e-6); c_, s_ = np.cos(hz * 4 * math.sin(tau * 3)), np.sin(hz * 4 * math.sin(tau * 3)); dr = np.stack([dr[:, 0] * c_ - dr[:, 1] * s_, dr[:, 0] * s_ + dr[:, 1] * c_], 1)
                sp = (.16 + .20 * sg(tau, 3.9, 5.0) if op else .17) * ease(sg(tau, .5, 1.1)); vv = dr * (sp * (on & (op | (r > HOLE + .03))))[:, None]; a = (vv - v[:, :2]) * 30; na = np.linalg.norm(a, axis=1)[:, None]; a *= np.minimum(1, (6.5 + 3 * sg(tau, 3.9, 5.0) if op else 6.0) / (na + 1e-6)); F[:, :2] = np.where(on[:, None], a, 0) * .02
            d.xfrc_applied[bt, :3] = F; T_ = np.zeros((N, 3))
            for s in range(4):      # 手牌は、手で前へたおす
                if .12 + .05 * s < tau < .34 + .05 * s: T_[s * 22:s * 22 + 13] = RS_[s] @ np.array((-.0042, 0, 0))
            d.xfrc_applied[bt, 3:] = T_
            if pick:
                for s in range(4):
                    if len(tk[s]) < 34 and tau >= gate[s]:
                        c = RS_[s] @ (Ev * RC) + np.array([0, 0, ZC - RP - .020]); q = d.qpos[jt[:, None] + np.arange(3, 7)]; up = 1 - 2 * (q[:, 1] ** 2 + q[:, 2] ** 2); dist = np.linalg.norm((p - c) * (1, 1, .5), axis=1); dist[done] = 9; late = tau - gate[s]
                        lim = LIM[0] + LIM[1] * min(1, late / .4) + .035 * max(0, min(1, (late - .4) / .5)); sc = dist + .03 * (up < .5) + .03 * (up < -.5); i = int(np.argmin(sc))
                        if dist[i] < lim and (up[i] > .6 or late > .06):
                            done[i] = True; j = len(tk[s]); tk[s].append(tau); ids[s].append(i); gate[s] = max(gate[s] + per, tau + per * .72); vq = d.qvel[jv[i]:jv[i] + 3].copy(); q0 = q[i].copy(); y = np.array([[1, 0, 0, 0], [0, 0, 0, 1]])
                            tgt = qm(rs[s], carry(0)[1]); best = max(y, key=lambda o: abs(q0 @ qm(tgt, o))); cap[i] = (s, j, tau, p[i].copy(), vq, q0, best)
                for i, (s, j, t1, p0, v0, q0, ysym) in cap.items():
                    u = tau + dt - t1
                    if u > T_BELT: d.qpos[jt[i]:jt[i] + 3] = (0, i * .1, 5); d.qvel[jv[i]:jv[i] + 6] = 0; continue
                    P, Q = carry(u); P = RS_[s] @ P; Q = qm(qm(rs[s], Q), ysym); H = .20 + .10 * min(1, float(np.linalg.norm(p0 - RS_[s] @ carry(0)[0])) / .1)
                    if u < H: k_ = u / H; e_ = ease(k_); a = p0 + v0 * u; P = a + (P - a) * e_; Q = slerp(q0, Q, e_)
                    d.qpos[jt[i]:jt[i] + 3] = P; d.qpos[jt[i] + 3:jt[i] + 7] = Q; d.qvel[jv[i]:jv[i] + 6] = 0
                    if u > .12: m.geom_contype[gt[i]] = m.geom_conaffinity[gt[i]] = 0
            mujoco.mj_step(m, d)
        if f % 30 == 0: z = d.xpos[bt][:, 2]; print("A" if pick else "M", f / FPS, "落ちた", int((z < .7).sum()), "拾った", int(done.sum()), "ncon", d.ncon, round(time.time() - t0), "s", flush=True)
    if pick:      # 角に着いた後: 2枚重ね → 押し板
        ys = {i: c[6] for i, c in cap.items()}
        for s in range(4):
            at, px, arr = rail(tk[s] + [1e6] * (34 - len(tk[s])))
            for f in range(nf):
                t = f / FPS; PU[f, s] = px(t)
                for j, i in enumerate(ids[s]):
                    u = t - tk[s][j]
                    if u >= .31: P, Q = carry(u) if u < T_BELT else at(j, t); PO[f, i] = RS_[s] @ P; RO[f, i] = qm(qm(rs[s], Q), ys[i])
    lost = int(((PO[-1, :, 2] < DRUM["z"] - .03) | (np.hypot(PO[-1, :, 0], PO[-1, :, 1]) > .45)).sum()); print("A" if pick else "M", "抜けた牌", lost, "拾った", int(done.sum()), "最後に着いた", max([t[-1] + T_BELT for t in tk], default=0) if pick else "", flush=True)
    np.savez_compressed(out, pos=PO.astype(np.float32), rot=RO.astype(np.float32), ang=AN, fin=FN, push=PU.astype(np.float32), pick=np.array([(i, s, j, t) for s in range(4) for j, (i, t) in enumerate(zip(ids[s], tk[s]))], float).reshape(-1, 4))
if __name__ == "__main__":
    from multiprocessing import Process
    out = sys.argv[1]; ps = [Process(target=run, args=(out + f".{k}.npz", k == "A")) for k in "AM"]; [p.start() for p in ps]; [p.join() for p in ps]
    np.savez_compressed(out, fps=FPS, **{f"{k}_{n}": v for k in "AM" for n, v in np.load(out + f".{k}.npz").items()}); [os.remove(out + f".{k}.npz") for k in "AM"]; print("書いた", out)

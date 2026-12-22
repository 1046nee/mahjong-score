# -*- coding: utf-8 -*-
"""半自動卓（マグジャン）で、牌が磁石の力で裏返って混ざる動きの計算（2026-12-22 ユーザーが送った本物の映像に合わせる）。
速さと勢いは、この値でよい（2026-12-22 ユーザーが確認ずみ）。変えない。
本物の動き:
  1. 表向きの牌を、手で真ん中へ寄せてスイッチを入れる
  2. 卓の下で磁石が時計回りに回る。牌は時計回りにくるくる動きながら外へ広がり、1枚ずつ次々に裏返る（一度に全部ではない。大半は1秒たらず）。真ん中が空いた輪の形になる
  3. 磁石の届かない外側の牌は表のまま残る。それを手で真ん中へ押し戻す（2〜3回）
  4. 7〜8秒で、ほとんどが裏向きの輪になって止まる。山は、ここから手で積む
結果: npz（pos[コマ, 牌, 3]・yaw・flip（0＝表〜1＝裏）・spin）。3Dの場面（まだ無い）と、確かめ用の平面の映像の両方で使う
  python tools/b3d/magjan_sim.py <出力.npz> [確かめ用.mp4]
"""
import math, subprocess, sys
import numpy as np
FPS, SEC, N = 30, 8.0, 136; TW, TL, TT = .0264, .0352, .0187; R0 = .0185; REACH, OMEGA = .205, 2 * math.pi * 1.5      # 牌の大きさ（本物の1.1倍）・当たりの半径・磁石の届く半径・回る速さ
PUSH = [(1.7, 2.6), (3.1, 3.9), (4.5, 5.6)]      # 手で真ん中へ寄せる時間
STOP = 6.9
def run(seed=4):
    g = np.random.default_rng(seed); r = .150 * np.sqrt(g.random(N)); a = g.random(N) * 2 * math.pi; p = np.stack([r * np.cos(a), r * np.sin(a)], 1); v = np.zeros((N, 2)); yaw = g.random(N) * 2 * math.pi; w = np.zeros(N); up = np.ones(N, bool); ft = np.full(N, -1.); fd = np.full(N, .2); sub = 4; dt = 1 / FPS / sub
    P, Y, F, Z = [], [], [], []
    for f in range(int(SEC * FPS)):
        for s in range(sub):
            t = (f * sub + s) * dt; on = np.clip(t / .15, 0, 1) * np.clip((STOP - t) / .5, 0, 1); d = np.hypot(*p.T) + 1e-9; er = p / d[:, None]; et = np.stack([er[:, 1], -er[:, 0]], 1)      # et＝時計回り
            ang = np.arctan2(p[:, 1], p[:, 0]); near = np.zeros(N)
            for k in range(3): m = -OMEGA * t + k * 2 * math.pi / 3; near = np.maximum(near, np.exp(-((np.angle(np.exp(1j * (ang - m)))) / .42) ** 2))      # 3つの磁石が通る所だけ強く押される
            inr = np.clip((REACH + .02 - d) / .03, 0, 1) * on
            v += (et * (3.6 * near * inr)[:, None] + er * (2.6 * np.clip((.165 - d) / .05, -.35, 1) * near * inr)[:, None]) * dt; w += -40 * near * inr * dt * (.4 + g.random(N))
            for a0, a1 in PUSH:      # 両手（右手前から）で、外の牌を真ん中へ
                if a0 < t < a1: k = math.sin(math.pi * (t - a0) / (a1 - a0)); out = np.clip((d - .10) / .05, 0, 1); v += -er * (3.4 * k * out)[:, None] * dt
            v *= math.exp(-6.5 * dt); w *= math.exp(-5 * dt); p += v * dt; yaw += w * dt
            go = (near * inr > .5) & (ft < 0) & up & (g.random(N) < 5.2 * dt); ft[go] = t; fd[go] = .14 + .12 * g.random(go.sum()); dn = (ft >= 0) & (t > ft + fd); up[dn & up] = False      # 磁石が下を通ったとき、表の牌だけがひっくり返る（裏向きになると、そのまま）
            for _ in range(3):      # 重ならないように押し合う
                D = p[:, None] - p[None]; q = np.sqrt((D ** 2).sum(2)) + 1e-9; np.fill_diagonal(q, 9); o = np.clip(2 * R0 - q, 0, None); p += (D / q[..., None] * (o * .30)[..., None]).sum(1)
            lim = .36; p = np.clip(p, -lim, lim)
        u = np.where(ft < 0, 0, np.clip((t - ft) / fd, 0, 1)); P.append(p.copy()); Y.append(yaw.copy()); F.append(u * u * (3 - 2 * u)); Z.append(.030 * np.sin(math.pi * u) * (u < 1))
    P = np.array(P); return dict(pos=np.dstack([P, np.array(Z)]), yaw=np.array(Y), flip=np.array(F))
def movie(R, fp):
    from PIL import Image, ImageDraw
    Wd = 720; sc = Wd / .80; ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{Wd}x{Wd}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", fp], stdin=subprocess.PIPE)
    for f in range(len(R["yaw"])):
        im = Image.new("RGB", (Wd * 2, Wd * 2), (18, 116, 84)); d = ImageDraw.Draw(im); K = 2 * sc; d.rectangle((0, 0, Wd * 2 - 1, Wd * 2 - 1), outline=(104, 34, 36), width=36)
        for i in np.argsort(R["pos"][f, :, 2]):
            x, y, z = R["pos"][f, i]; th = R["yaw"][f, i]; fl = R["flip"][f, i]; c = math.cos(math.pi * fl); ux, uy = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)]); hw = TW / 2 * abs(c) + TT / 2 * abs(math.sin(math.pi * fl)); g = 1 + z * 4
            Q = [(np.array([x, y]) + ux * sx * hw * g + uy * sy * TL / 2 * g) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; pt = [(Wd + a[0] * K, Wd - a[1] * K) for a in Q]
            d.polygon([(a + 5 + z * 300, b + 7 + z * 300) for a, b in pt], fill=(10, 78, 56)); d.polygon(pt, fill=(250, 248, 240) if c > 0 else (236, 150, 62), outline=(120, 100, 70))
            if c > .5: n = [(np.array([x, y]) + ux * sx * hw * .45 + uy * sy * TL * .28) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; d.polygon([(Wd + a[0] * K, Wd - a[1] * K) for a in n], outline=(40, 80, 130))
        ff.stdin.write(im.resize((Wd, Wd), Image.LANCZOS).tobytes())
    ff.stdin.close(); assert ff.wait() == 0
if __name__ == "__main__":
    R = run(); np.savez_compressed(sys.argv[1], **R); n = R["flip"]; print("裏向きの枚数", {round(t, 1): int((n[int(t * FPS)] > .5).sum()) for t in (.5, 1, 1.6, 3, 5, 7, 7.9)})
    d = np.hypot(R["pos"][-1, :, 0], R["pos"][-1, :, 1]); a = np.unwrap(np.arctan2(R["pos"][..., 1], R["pos"][..., 0]), axis=0); print("最後の輪: 真ん中から", d.min().round(3), "〜", d.max().round(3), "m・回った向き", "時計回り" if np.median(a[-1] - a[0]) < 0 else "反時計回り", round(float(np.median(a[-1] - a[0]) / 2 / math.pi), 2), "周")
    if len(sys.argv) > 2: movie(R, sys.argv[2])

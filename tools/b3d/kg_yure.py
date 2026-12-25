# -*- coding: utf-8 -*-
"""kagaku3d.py の ugokasu が記録した「全部の物の、画面の中の場所」（--yure <pickle>）から、震え・飛び・点滅を見つける（docs/video-rules.md「3b」）。
  python3.13 tools/b3d/kg_yure.py <記録のファイル …>
震え＝1コマごとに行ったり来たり（A→B→A→B。幅1080のうち 1.6px をこえる。場面で1回きり・5px 以下の、着地のはね返りは除く）／飛び＝1コマだけ、前後の3倍より速く、10px をこえて動く／点滅＝1〜2コマだけ出る・消える（画面の中で）"""
import pickle, sys
import numpy as np
def _nm(o): return o[0].rsplit(".", 1)[0]
def bango(o, v, A, B_):
    """物が増えたり減ったりして、同じ形の物の番号（.001 …）が1つずれただけか: 動いた先（B_）の、すぐ前のコマ（A）に、同じ形の別の物がもう居た"""
    q = B_[o]; lim = max(4, 3 * v); return any(p != o and p[1] == o[1] and _nm(p) == _nm(o) and np.hypot(A[p][0] - q[0], A[p][1] - q[1]) <= lim and abs(A[p][2] - q[2]) < .25 * q[2] for p in A)
K = sorted((r for p in sys.argv[1:] for r in pickle.load(open(p, "rb"))), key=lambda r: r[0]); B = {}
for a in range(len(K)):
    f, k, P = K[a]
    if a + 3 >= len(K) or K[a + 3][0] != f + 3 or K[a + 3][1] != k: continue
    Q = [K[a + j][2] for j in range(4)]; n = f + 1
    for o in Q[0]:
        if any(o not in q for q in Q[1:]): continue
        p = np.array([q[o] for q in Q]); z_ = p[:, 2]; d = np.diff(p[:, :2], axis=0)
        for i in (0, 1):
            x, y, z = d[:, i]
            if x * y < 0 and y * z < 0 and min(abs(x), abs(y), abs(z)) > 1.6 and z_.min() > 8 and not any(bango(o, 1, Q[j], Q[j + 1]) for j in range(3)): B.setdefault((k, "震え"), {}).setdefault(o[0], []).append((n, round(float(min(abs(x), abs(y), abs(z))), 1)))
        v = np.hypot(*d.T)
        if v[1] > 10 and v[1] > 3 * max(v[0], v[2], 1) and min(z_[1], z_[2]) > 14 and not bango(o, max(v[0], v[2]), Q[1], Q[2]):      # 小さくなって消えてから、はじめの場所へもどる粒は、飛びに数えない
            B.setdefault((k, "飛び"), {}).setdefault(o[0], []).append((n, round(float(v[1]), 1)))
    c = [q for q in Q[1] if q not in Q[0] and q not in Q[2] or q not in Q[3] and q not in Q[0]]
    if c and len(Q[1]) and all(0 < Q[1][q][0] < 1080 and 0 < Q[1][q][1] < 1920 for q in c[:1]): B.setdefault((k, "点滅"), {}).setdefault(c[0][0], []).append((n, len(c)))
for (k, w), L in list(B.items()):      # 落ちた物が、床で1回だけ小さくはねるのは、震えではない（同じ場面で1回きり・5px 以下）
    if w == "震え": [L.pop(o) for o in [o for o, v in L.items() if len(v) == 1 and v[0][1] <= 5]]; L or B.pop((k, w))
print("見たコマ", len(K), "・場面", len({k for _, k, _ in K}))
for (k, w), L in sorted(B.items()): q = sorted(L.items(), key=lambda x: -len(x[1])); print(f"× {k} {w}: {len(L)}個・", "／".join(f"{o} {len(v)}回 例 {v[0]}" for o, v in q[:4]))
print("震え・飛び・点滅: なし ○" if not B else "×")

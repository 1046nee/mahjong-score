# -*- coding: utf-8 -*-
"""**動きの部品**（すべての3D動画に共通・2026-12-24）。場面の動き v_場面(u, d) を、短い行で書くための道具。
u＝場面の頭からの秒・d＝場面の長さ。**Blender を読まない**ので、動きの計算だけを、普通の Python で確かめられる:  python3.13 tools/b3d/ugoki.py
決まり（docs/video-rules.md の「6. 見せ方」）: 急に現れない・飛ばない／歩く足は進んだ距離から／跳ぶのは放物線で1〜2回／となりの場面で同じ撮り方を続けない
"""
import math
__all__ = ["ease", "sg", "mix", "key", "iki", "kyoro", "un", "tap", "wave", "hidari", "clap", "banzai", "utsu", "hop", "nage", "aruku", "muki"]      # 場面のファイルで from ugoki import * した時に入る名前（ほかの場面の名前と重ねない）
TAU = math.tau
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def sg(u, a, b): return max(0.0, min(1.0, (u - a) / (b - a)))
def mix(a, b, k):
    """a → b を k（0〜1）でまぜる。数・場所（3つの数）・字（真ん中で切り替え）・None（b か a のまま）"""
    if k <= 0 or b is None: return a
    if k >= 1 or a is None: return b
    if isinstance(a, str) or isinstance(b, str) or isinstance(a, bool): return b if k >= .5 else a
    if hasattr(a, "__len__"): return tuple(mix(x, y, k) for x, y in zip(a, b))
    return a + (b - a) * k
def key(u, *K, dur=.30):
    """時刻ごとの値。key(u, (0, A), (.8, B), (1.5, C)) ＝ 0.8秒から dur 秒かけて A → B、1.5秒から B → C。(秒, 値, 長さ) と書くと、そこだけ長さを変える。前の動きの途中でも、つながったまま次へ動く"""
    v = K[0][1]
    for k in K[1:]: v = mix(v, k[1], ease(sg(u, k[0], k[0] + (k[2] if len(k) > 2 else dur))))
    return v
# ---- くり返す小さな動き（人が止まって見えないように。i は人の番号＝人ごとにずらす） ----
def iki(t, i=0, a=.012): return a * math.sin(t * 2.1 + i * 1.9)      # 息（うなずきに足す）
def kyoro(t, i=0, a=.10): return a * .6 * math.sin(t * .9 + i * 2.1) + a * .4 * math.sin(t * .37 + i * 1.1)      # ちらちら見る（首の向きに足す）
def un(u, t0, n=2, a=.16, w=.34): x = (u - t0) / w; return a * abs(math.sin(math.pi * x)) if 0 < x < n else 0.0      # うなずく（n回）
def tap(u, t, w=.22): x = (u - t) / w; return math.sin(math.pi * x) if 0 < x < 1 else 0.0      # 1回押す・たたく（0 → 1 → 0）
def wave(t, i=0, z=1.42): return (.25 + .05 * math.sin(t * 9 + i), -.74, z)      # 右手をふる（左手は x を負に）
def hidari(p): return (-p[0], p[1], p[2])      # 右手の場所 → 左手
def clap(t, i=0): x = .026 + .050 * abs(math.sin(5.6 * t + i)); return (x, -.545, 1.06), (-x, -.545, 1.06)
def banzai(t, i=0): a = .04 * math.sin(t * 9 + i); return (.25 + a, -.74, 1.45), (-.25 - a, -.74, 1.45)
def utsu(t, i, rest, wall, river, T=2.6):
    """打っている人の右手の行き先: 山へ取りに行く → 手もとへ戻す → 河へ切る → 休む。4人が順番に（T秒で1周）"""
    x = ((t / T + (4 - i % 4) * .25) % 1.0) * 4      # 自分の番は 0〜1
    if x >= 1: return rest
    return mix(rest, wall, ease(x / .28)) if x < .28 else mix(wall, rest, ease((x - .28) / .24)) if x < .52 else mix(rest, river, ease((x - .52) / .22)) if x < .74 else mix(river, rest, ease((x - .74) / .26))
# ---- 移動 ----
G_ = 9.8
def hop(u, t0, h=.16):
    """重力どおりに1回跳ぶ高さ（h＝いちばん高い所）。続けて跳ぶ時は t0 をずらして足す"""
    T = 2 * math.sqrt(2 * h / G_); x = u - t0; return max(0.0, G_ * T / 2 * x - G_ * x * x / 2) if 0 < x < T else 0.0
def nage(p0, p1, k, h=.10):
    """p0 → p1 へ、弧をえがいて運ぶ・投げる（h＝まん中のふくらみ）"""
    q = mix(tuple(p0), tuple(p1), k); return (q[0], q[1], q[2] + 4 * h * k * (1 - k))
def aruku(u, t0, t1, P):
    """道 P＝[(x, y), …] を t0〜t1 で歩く。返すのは (x, y, 向き, 進んだ距離, 全体の距離, 歩いているか)。足は feet(進んだ距離, 全体の距離) に渡す。歩き始めと終わりは、ゆっくり"""
    S = [math.dist(a, b) for a, b in zip(P, P[1:])]; D = sum(S); k = sg(u, t0, t1); r = .12; k = (k * k / (2 * r) if k < r else k - r / 2 if k < 1 - r else 1 - r - (1 - k) ** 2 / (2 * r) + 0) / (1 - r) if 0 < k < 1 else k; g = D * max(0.0, min(1.0, k)); x = g
    for (a, b), s in zip(zip(P, P[1:]), S):
        if x <= s or (a, b) == (P[-2], P[-1]): q = min(1.0, x / s) if s else 1.0; break
        x -= s
    return a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, math.atan2(-(b[0] - a[0]), b[1] - a[1]), g, D, 0 < sg(u, t0, t1) < 1
def muki(a, b, k):
    """向き a → b（ラジアン）を、近いほうへ回す"""
    d = (b - a + math.pi) % TAU - math.pi; return a + d * k
# ---- 撮り方（カメラの動き）。k＝0〜1。loc・tgt＝(x, y, z) ----
CAM = ("yori", "hiki", "mawari", "mawari_", "sagari", "agari", "yoko", "yoko_", "zoom", "tome")
def camera(kind, loc, tgt, lens, k, a=1.0):
    """動かした (場所, 見る所, レンズ)。k=1 で、表に書いたカメラの場所に着く（着いた絵で、画角を確かめればよい）。
    yori＝寄る・hiki＝引く・mawari / mawari_＝左 / 右から回りこむ・sagari＝上から下りる・agari＝下から上がる・yoko / yoko_＝横へ流れる・zoom＝レンズで寄る・tome＝止める。a＝動きの大きさ（1がふつう）"""
    assert kind in CAM, kind; q = 1 - ease(.5 * k + .5 * ease(k)); L, T = list(loc), list(tgt); v = [x - y for x, y in zip(L, T)]; D = math.sqrt(sum(x * x for x in v))
    if kind == "yori": L = [t + x * (1 + .07 * a * q) for t, x in zip(T, v)]
    elif kind == "hiki": L = [t + x * (1 - .06 * a * q) for t, x in zip(T, v)]
    elif kind in ("mawari", "mawari_"): r = math.radians(9 * a) * q * (1 if kind == "mawari" else -1); L = [T[0] + v[0] * math.cos(r) - v[1] * math.sin(r), T[1] + v[0] * math.sin(r) + v[1] * math.cos(r), L[2]]
    elif kind in ("sagari", "agari"): L[2] += D * .11 * a * q * (1 if kind == "sagari" else -1)
    elif kind in ("yoko", "yoko_"): n = math.hypot(v[0], v[1]) or 1; s = D * .07 * a * q * (1 if kind == "yoko" else -1); dx, dy = -v[1] / n * s, v[0] / n * s; L[0] += dx; L[1] += dy; T[0] += dx; T[1] += dy
    elif kind == "zoom": lens = lens * (1 - .08 * a * q)
    return tuple(L), tuple(T), lens
def cam_check(S):
    """S＝[(場面, 撮り方), …]。となりの場面で、同じ撮り方が続いていないか。返すのは、直す所"""
    bad = [f"{a}→{b}（{k}）" for (a, k), (b, m) in zip(S, S[1:]) if k.rstrip("_") == m.rstrip("_") and k != "tome"]; print("撮り方:", "となりと同じ: " + "・".join(bad) if bad else "となりの場面と、全部ちがう"); return bad
# ---- なめらかさの検査 ----
class Nameraka:
    """毎コマ、頭・手・物の場所を渡すと、**1コマで飛んだ所**（急に現れる・瞬間に移る・手が抜ける）を見つける。場面が変わる所と、出していない物（z<-20）は数えない。数字は、1秒に進む長さ（m）"""
    LIM = {"頭": 4.0, "手": 7.5, "物": 9.0}
    def __init__(s, fps=30): s.fps, s.p, s.bad, s.n = fps, None, {}, 0
    def add(s, f, scene, P):
        """f＝コマの番号・P＝{("頭"|"手"|"物", 名前): (x, y, z)}"""
        s.n += 1
        if s.p and s.p[1] == scene and f > s.p[0]:
            dt = (f - s.p[0]) / s.fps
            for k, a in P.items():
                b = s.p[2].get(k)
                if b is None or a[2] < -20 and b[2] < -20: continue
                v = 99.0 if (a[2] < -20) != (b[2] < -20) else math.dist(a, b) / dt
                if v > s.LIM[k[0]] and v > s.bad.get((scene, k), (0, 0))[0]: s.bad[scene, k] = (v, f)
        s.p = (f, scene, dict(P))
    def report(s):
        o = [f"{sc}の{n}（{h}）{'急に出る・消える' if v > 90 else f'秒速{v:.0f}m'}@{f}コマ" for (sc, (h, n)), (v, f) in sorted(s.bad.items(), key=lambda q: -q[1][0])]; print("なめらかさ:", "・".join(o[:12]) + (f" ほか{len(o) - 12}" if len(o) > 12 else "") if o else f"飛んだ所なし（{s.n}コマ）"); return s.bad
if __name__ == "__main__":      # 部品の確かめ
    near = lambda a, b, e=1e-6: all(abs(x - y) < e for x, y in zip(a if hasattr(a, "__len__") else [a], b if hasattr(b, "__len__") else [b]))
    assert key(0, (0, 1.0), (1, 3.0)) == 1 and key(2, (0, 1.0), (1, 3.0)) == 3 and near(key(1.15, (0, 1.0), (1, 3.0)), 2) and key(1.2, (0, "n"), (1, "joy")) == "joy" and key(5, (0, (0, 0, 0)), (1, (1, 2, 3))) == (1, 2, 3)
    assert near(max(hop(x / 1000, 0, .16) for x in range(500)), .16, 1e-3) and hop(.5, 0, .16) == 0
    R = [aruku(x / 100, .2, 1.2, [(0, 0), (1, 0), (1, 1)]) for x in range(141)]; assert R[0][:2] == (0, 0) and near(R[-1][:2], (1, 1)) and all(math.dist(a[:2], b[:2]) < .03 for a, b in zip(R, R[1:])), max(math.dist(a[:2], b[:2]) for a, b in zip(R, R[1:]))
    for k in CAM: l, t, z = camera(k, (0, -5, 2), (0, 0, 1), 50, 1); assert near(l, (0, -5, 2)) and near(t, (0, 0, 1)) and z == 50, k      # 着いた所は、表のカメラ
    P = [utsu(x / 100, 0, (0, 0, 0), (1, 0, 0), (0, 1, 0)) for x in range(261)]; assert max(math.dist(a, b) for a, b in zip(P, P[1:])) < .15 and max(p[0] for p in P) > .95 and max(p[1] for p in P) > .95
    N = Nameraka(); [N.add(f, "a", {("手", "x"): (f * .1, 0, 0), ("頭", "y"): (0, 0, 0 if f < 5 else -60)}) for f in range(10)]; b = N.report(); assert set(b) == {("a", ("頭", "y"))}; assert cam_check([("a", "yori"), ("b", "yori"), ("c", "mawari"), ("d", "mawari_")]) and not cam_check([("a", "yori"), ("b", "hiki")]); print("ok")

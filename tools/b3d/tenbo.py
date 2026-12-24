# -*- coding: utf-8 -*-
"""点棒の本数を、点数の表示に合わせる（2026-12-24 ユーザーの決まり。docs/video-rules.md「8. 麻雀と物の正しさ」）。
赤＝10,000・黄＝5,000・青＝1,000・緑＝500・白＝100。25,000点は 赤1・黄2・青4・緑1・白5。
**3Dの点棒の箱は、本数を手で書かず、点数から kazu() で出す**（点数の表示と点棒が、かならず合う）。Blender なしで動く
  python3.13 tools/b3d/tenbo.py 40200 17500   … 本数を見る（数を書かなければ、0〜100,000点の全部で、合計が合うかを確かめる）"""
import functools, itertools, sys
VAL = (10000, 5000, 1000, 500, 100); BASE = (1, 2, 4, 1, 5); IRO = ("赤", "黄", "青", "緑", "白")
def goukei(n5): return sum(v * n for v, n in zip(VAL, n5))
@functools.lru_cache(None)
def kazu(ten):
    """点数 → 5種類の本数。はじめの 25,000点の持ち方（BASE）から、いちばん両替が少ない組み合わせ。1つのしきりは5本まで（赤と黄は同じしきり）。入りきらない大きな点数だけ、2段（10本まで）"""
    ten = int(ten); assert ten % 100 == 0, f"100点より細かい点数: {ten}"
    if ten <= 0: return (0,) * 5
    for cap in (5, 10):
        o = []
        for y, b, g in itertools.product(range(cap + 1), repeat=3):
            for w in range(cap + 1):
                r = ten - 5000 * y - 1000 * b - 500 * g - 100 * w
                if r >= 0 and r % 10000 == 0 and r // 10000 + y <= cap: n = (r // 10000, y, b, g, w); o.append((sum(abs(p - q) * c for p, q, c in zip(n, BASE, (3, 2, 1, 1, 1))), sum(n), n))
        if o: n = min(o)[2]; assert goukei(n) == ten; return n
    raise ValueError(f"箱に入りきらない点数: {ten}")
def tashikame(ten, n5):
    """手で本数を書いた時の確かめ（合わなければ止まる）"""
    assert goukei(n5) == int(ten), f"点数 {ten} と点棒 {n5}＝{goukei(n5)} が合わない"; return tuple(n5)
if __name__ == "__main__":
    assert kazu(25000) == BASE
    for t in map(int, sys.argv[1:] or range(0, 100001, 100)):
        n = kazu(t); assert goukei(n) == t
        if sys.argv[1:]: print(f"{t:,}点:", "・".join(f"{c}{k}" for c, k in zip(IRO, n) if k))
    print("点数と点棒: 全部合っている ○")

# -*- coding: utf-8 -*-
"""手分けして描いたコマを、mp4 にする前に確かめる（2026-12-25 クリスマスの動画の失敗から）。
  python3.13 tools/b3d/koma_check.py tobi <場面の一覧.json> <コマのフォルダ>    … 急に絵が飛ぶ所（となりのコマとの差が、前後の1.7倍より大きい）。一覧＝[{"key":…, "koma":["t0123456", …]}, …]。クリスマスの形（h・n・n0・moto）も読める
  python3.13 tools/b3d/koma_check.py nidai <フォルダA> <フォルダB>              … 2台が描いた同じ名前のコマを見くらべる（機械ごとに変わる所が無いか）
見つかること: 配った時刻表・道具の版のまちがい（場面のつなぎ目や、6コマ・12コマのかたまりで絵が飛ぶ）／作るたびに並びが変わる部品（名前が同じでも、場所がちがう）"""
import glob, json, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
op = lambda f, z=None: np.asarray(Image.open(f).convert("RGB") if z is None else Image.open(f).convert("L").resize(z)).astype(float)
def narabi(s):
    if "koma" in s: return s["koma"]
    return [f"t{round(round((s['moto'] + n / 30) * 30) / 30 * 10000):07d}" if n < s["n0"] else f"n_{s['key']}_{n:04d}" for n in range(s["h"], s["n"])]
def tobi(a):
    s, d = a; P, o, L, miss = None, {}, narabi(s), 0
    for i, nm in enumerate(L):
        f = os.path.join(d, nm + ".png"); A = op(f, (135, 240)) if os.path.exists(f) else None; miss += A is None
        if A is not None and P is not None: o[i] = float(np.abs(A - P).mean())
        P = A
    return s["key"], len(L), miss, [(L[i], round(v, 1), round(max(o[i - 1], o[i + 1]), 1)) for i, v in o.items() if i - 1 in o and i + 1 in o and v > 1.0 and v > 1.7 * max(o[i - 1], o[i + 1], .3)]
def nidai(a):
    A, B = op(a[0]), op(a[1])
    if A.shape != B.shape: return os.path.basename(a[0]), 999, 999999, (0, 0)
    d = np.abs(A - B).max(2); h, w = d.shape; g = (d[:h // 20 * 20, :w // 20 * 20] > 40).reshape(h // 20, 20, w // 20, 20).sum((1, 3)); q = np.unravel_index(g.argmax(), g.shape); return os.path.basename(a[0]), round(float(np.abs(A - B).mean()), 2), int((d > 40).sum()), (int(q[1] * 20), int(q[0] * 20))
if __name__ == "__main__":
    ng = 0
    with Pool(4) as p:
        if sys.argv[1] == "tobi":
            R = [s for s in json.load(open(sys.argv[2], encoding="utf-8")) if narabi(s) and any(os.path.exists(os.path.join(sys.argv[3], x + ".png")) for x in narabi(s))]
            for k, n, miss, b in p.imap(tobi, [(s, sys.argv[3]) for s in R]): ng += bool(b or miss); print("○" if not (b or miss) else "×", k, f"{n}コマ", f"足りない {miss}" if miss else "", "飛び（コマ・差・前後の差）" + str(b) if b else "")
        else:
            L = [(f, os.path.join(sys.argv[3], os.path.basename(f))) for f in sorted(glob.glob(os.path.join(sys.argv[2], "*.png"))) if os.path.exists(os.path.join(sys.argv[3], os.path.basename(f)))]; Q = p.map(nidai, L); B = [q for q in Q if q[1] > 2 or q[2] > 100]; ng = len(B); print("同じ名前のコマ", len(Q), "・ちがう", len(B)); [print("×", *q) for q in B[:20]]
    print("○ 問題なし" if not ng else "× わざと切りかえた所（カット）でなければ、直す"); sys.exit(1 if ng else 0)

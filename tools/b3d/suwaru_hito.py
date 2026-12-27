# -*- coding: utf-8 -*-
"""「席に座ったら、まず何をする？」の4人（hitoire.py が読む）。場面は suwaru3d.py。引いた絵＝向かいと左右の3人は体ごと。主役は、自分の目で見る絵なので手だけ・寄りの絵＝主役の手だけ"""
SW = yomu("suwaru3d")
EXPO = {}; NOW = [""]; UU = [0.0]; _ude, _kam = SW.ude, SW.kam
# 引いた絵: (横幅, 見下ろす角度, 見る所の奥行き)。4人の頭が、左右の端で切れない幅にする
HIKI = {k: (16.8, 60, .7) for k in "op ie maze start jan shin hiku nokoru mata kari oya kubaru meguru jan_toru jan_next rure".split()}; HIKI.update({k: (15.4, 85, .1) for k in ("jan_toru", "rure", "hiku")}); HIKI["nokoru"] = (8.4, 56, -1.5); JIBUN = set(HIKI) - {"nokoru"}; OOKI = 1.28      # OOKI＝引いた分、数字の丸と字を大きく
SAGE = {"nose": (.76, .10), "owari": (.42, .02)}      # 仕事が終わったら、引いた絵になる前に手を下げる（引いた絵に、腕だけが長くのびるのを防ぐ）
def ude(s, x, y, z, n, side=1, k=1.25, yaw=0.0, roll=0.0, pitch=0.0, L=8, ag=1.6, par=None):
    if s == 0 and NOW[0] in SAGE: y -= 40 * KG.smooth((UU[0] - SAGE[NOW[0]][0]) / SAGE[NOW[0]][1])
    if s == 0 and NOW[0] not in JIBUN: return _ude(s, x, y, z, n, side, k, yaw, roll, pitch, L, ag, par)
    oboeru(s, SW.W_(s, (max(-2.4, min(2.4, x)), y, z)), side, par); return None
def kam(t, w, el, az=0.0, sh=.035, f=None, d=None):
    if NOW[0] in HIKI:
        W, E, y = HIKI[NOW[0]]
        if NOW[0] == "op": q = KG.smooth(UU[0] * 3.29 / 1.1); W, E, y = W - 5.2 * (1 - q), E - 8 * (1 - q), y + .8 * (1 - q)      # つかみ: 卓に寄った所から、引く
        return _kam((0, y, 0), W, E, az * .4, sh, None, d)
    return _kam(t, w, el, az, sh, f, d)
_maru, _moji = SW.maru, SW.moji
agaru = lambda p: V3(p) + (V3((0, .25, .7)) if NOW[0] in HIKI and V3(p).y < -2 else V3())      # 自分の前の字は、自分の頭にかくれない高さへ
SW.maru = lambda tx, p, r, *a, **k: _maru(tx, agaru(p), r * (OOKI if NOW[0] in HIKI else 1), *a, **k); SW.moji = lambda tx, p, z, *a, **k: _moji(tx, agaru(p), z * (OOKI if NOW[0] in HIKI else 1), *a, **k)
SW.ude, SW.kam = ude, kam
for _n, _f in list(SW.SH.items()): SW.SH[_n] = (lambda n, f: lambda u: (NOW.__setitem__(0, n), UU.__setitem__(0, u), f(u))[2])(_n, _f)
F4 = ("n", "smile", "n", "smile"); JAN = "op jan jan_toru jan_next shin rure hiku nokoru".split()
def suwari(yuka, k=.8, seki=(0, 1, 2, 3), **q0):
    """手を出していない時は、少しさがって座る。手を出した分だけ、卓へ寄って前にかがむ"""
    def f(u):
        q = [max([0.0] + [KG.cl((V3(SW.Rz(-s * math.pi / 2) @ (V3(p) if par is None else V3(par.matrix_world.inverted() @ (par.matrix_world @ V3(p))))).y + 5.0) / 2.2) for s_, sd, p, par in TE_L if s_ == s]) for s in range(4)]; q[1:] = [x * k for x in q[1:]]; M = (-.12, 0, -.05, 0); return dict(dict(seki=seki, yuka=yuka, kao=F4, lean=[.05 + .24 * x for x in q], yoru=[m + (.12 - m * .8) * x for m, x in zip(M, q)], nod=[.04 + .08 * x for x in q]), **q0)
    return f
HITO.update({k: suwari(k not in JAN) for k in HIKI}); HITO["op"] = lambda u, f=(suwari(True), suwari(False)): f[u * 3.29 > 1.30](u); HITO.update(maze=suwari(True, .25), mata=suwari(True, .3), nokoru=suwari(False, seki=(2,)))
def owari(u):
    """締め: 主役が、起家マークの「東」を大事そうに持つ"""
    a = u * 24; owari4(u, None, {0: (MOTU(1, a), L0)}, dict(c="#C98A4A", c2="#5A3218", floor="#A8693A", warm="#FFE0B8")); motsu(0, tate("z1"), "R", (0, .045, .055), SM * 3.4)
FU["ap_end"] = owari
def op(u):
    """つかみ: 主役が、上から「ドスン」と座らされる"""
    t = u * 3.29; q = min(1, t / .24); z = .42 * (1 - q * q) + .035 * abs(math.sin(math.pi * max(0, min(1, (t - .24) / .22)))); ATO["op"] = z
CAM["op"] = op

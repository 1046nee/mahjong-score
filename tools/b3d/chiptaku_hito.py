# -*- coding: utf-8 -*-
"""「チップありの麻雀」の人（hitoire.py --video chiptaku が読む）。場面は chiptaku3d.py。自分（席0＝もも）の目で見る絵: 自分は手だけ・右＝たくみ・向かい＝れん・左＝ひなた。作りは suwaru_hito.py と同じ"""
_x = open(os.path.join(_D, "suwaru_hito.py"), encoding="utf-8").read(); assert _x.count('yomu("suwaru3d")') == 1; _x = _x.replace('yomu("suwaru3d")', 'yomu("chiptaku3d")'); exec(compile(_x[:_x.index('HITO.update(')], "suwaru_hito.py", "exec"))
V4 = lambda k, j, d: SW.V_(k, j, d) / SW.L_(k)
def kao(k, u):
    if k == "op": return ("n",) * 4 if u < V4(k, 1, 1.1) else ("n", "worry", "wow", "worry")
    if k in ("tumo", "yaku"): return ("n", "worry", "worry", "worry") if u < .75 or k == "tumo" else ("n", "wow", "wow", "wow")
    if k == "ron": return ("n", "smile", "worry", "joy")
    if k == "lasu": return ("n", "n", "worry" if u < V4(k, 2, 1.8) else "joy", "n")
    if k == "owari": return ("n", "worry", "joy", "worry")
    if k == "dare": return ("n", "joy", "joy", "smile") if u < V4(k, 2, 2.08) else ("n", "worry", "worry", "worry")
    if k == "ap_rank" and u >= SW.RK_: return ("n", "joy", "joy", "joy")
    return ("n", "smile", "smile", "smile")
def suwari(k):
    def f(u):
        q = [max([0.0] + [KG.cl(((SW.Rz(-s * math.pi / 2) @ V3(p)).y + 4.05) / 1.5) for s_, sd, p, par in TE_L if s_ == s]) for s in range(4)]; z = k == "dare" and u >= V4(k, 2, 2.08); return dict(seki=() if SW.ZEN[0] < 0 else (1, 2, 3), kao=kao(k, u), lean=[.03 + .04 * x for x in q], yoru=[.02 + .02 * x for x in q], nod=[.06 + .05 * x + (.03 * math.sin(u * 9 + s)) for s, x in enumerate(q)], tilt=[0.0, .18, -.16, -.18] if z else 0.0)
    return f
HITO.update({k: suwari(k) for k in SW.SH})
def owari(u): owari4(u, None, None, dict(c="#2F98A8", c2="#17606E"))
FU["ap_end"] = lambda u: (MJ_.clear(), owari(u))[1]

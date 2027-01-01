# -*- coding: utf-8 -*-
"""「牌の絵の、正体」の人（hitoire.py が読む）。人が出るのは締めだけ。ほかの場面は yurai3d.py"""
SW = yomu("yurai3d"); EXPO = {}
def owari(u):
    """締め: 一筒・一索・一萬・白を手に、4人が笑う"""
    a = u * 24; owari4(u, None, {0: (MOTU(1, a), L0), 1: (MOTU(1, a + 1), L0), 2: (MOTU(1, a + 2), L0), 3: (MOTU(1, a + 3), L0)}, dict(c="#EBD3A0", c2="#CBA96E", floor="#C9A46A", warm="#FFE2B0")); [motsu(i, tate(c), "R", (0, .045, .055), SM * 3.2) for i, c in enumerate(("p1", "s1", "m1", "z5"))]
FU["ap_end"] = owari

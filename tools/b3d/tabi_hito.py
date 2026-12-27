# -*- coding: utf-8 -*-
"""「麻雀が日本に来るまで」の人（hitoire.py が読む）。人が出るのは締めだけ。ほかの場面の主役は、羽の生えた一索（tabi3d.py）"""
SW = yomu("tabi3d"); EXPO = {}; SHUU = tuple(SW.SH)
def owari(u):
    """締め: 旅を終えた一索が、4人の上で、ふわふわ飛んでいる。うしろに旅の線"""
    a = u * 24; owari4(u); P = V3((.55 * math.sin(a * .16 + 2.6), -.95, 1.66 + .05 * math.sin(a * .5))); oku_(lambda: SW.shu((0, 0, 0), Matrix.Rotation(.22 * math.sin(a * .3), 3, "Z"), 1.0, "ima", 1.0, u * 5.06 * 11), P, SM * 3.0)
FU["ap_end"] = owari

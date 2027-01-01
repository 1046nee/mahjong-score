# -*- coding: utf-8 -*-
BA.clear(); KIRE.clear(); FUDA3D.clear()
BA["narabi"] = narabi
def miseG(k):
    def f(u): omise(k, False); vis(HEYA[k + "mae"] + HEYA[k + "kan"], True); tobira(k, 0 if u < .3 else 1); michi_(-6, 6); densha((-4.5, -5.0, 0)) if k == "24" and u > .8 else None; torakku((0, -4.6, 0)) if k == "78" and u > .8 else None; cam_((1.0, -12.5, 3.2), (0, .0, 1.9), 62, 20)
    return f
BA.update({"g" + k: miseG(k) for k in MS})
EXPO_J, SAGE_J = {k: .6 for k in BA}, {}

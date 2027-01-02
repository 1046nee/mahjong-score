# -*- coding: utf-8 -*-
"""「席に座ったら、まず何をする？」の人（hitoire.py が読む）。場面は suwaru3d.py。**全部、自分（席0）の目で見る絵**: 自分は手だけ（頭で卓をふさがない）・右どなり＝1・向かい＝2・左どなり＝3 は体ごと"""
SW = yomu("suwaru3d")
EXPO = {}; sc.render.resolution_x <= 360 and [setattr(sc.cycles, *q) for q in (("denoising_prefilter", "FAST"), ("denoising_quality", "BALANCED"))]; NOW = [""]; _ude = SW.ude
def ude(s, x, y, z, n, side=1, k=1.0, yaw=0.0, roll=0.0, pitch=0.0, L=8, ag=.9, par=None):
    if SW.ZEN[0] < 0 or (s == 0 and not SW.ZEN[0]): return _ude(s, x, y, z, n, side, k, yaw, roll, pitch, L, ag, par)
    oboeru(s, SW.W_(s, (x, y, z)), side, par); return None
SW.ude = ude
# 札（字の板）と、数字の丸は、3Dで作らずに、場所だけを .json の _moji に残す（clip_suwaru.py が、くっきりした字で重ねる）
MJ_ = []
def _utsu(p, r):
    """場面の中の点 → 画面の場所（0〜1）と、長さ r が画面の幅の何割か"""
    from bpy_extras.object_utils import world_to_camera_view as wc
    c = sekai(p); R_ = cam.matrix_world.to_3x3().col[0].normalized(); a, b = wc(sc, cam, c), wc(sc, cam, c + R_ * r * KK); return a.x, 1 - a.y, b.x - a.x
SW.moji = lambda tx, p, z, rot, n, q=1.0, col="#FFFFFF", emit=1.0, ita=True: q > .03 and MJ_.append(("ita", tx, V3(p), z, min(1.0, q) if q <= 1 else q, col))
SW.maru = lambda tx, p, r_, rot, n, q=1.0, col="#177083", jc="#FFFFFF", hi=0.0: q > .03 and MJ_.append(("maru", tx, V3(p), r_, q * (1 + hi), col))
_heads = heads_
def heads_(): bpy.context.view_layer.update(); return {**_heads(), "_moji": [[k, tx, *[round(v, 4) for v in _utsu(p, z)], round(q, 3), c] for k, tx, p, z, q, c in MJ_]}
for _n, _f in list(SW.SH.items()): SW.SH[_n] = (lambda n, f: lambda u: (NOW.__setitem__(0, n), SW.ZEN.__setitem__(0, 0), MJ_.clear(), f(u))[3])(_n, _f)
JAN = "jan jan_next shin rure hiku".split()
KAO = {"op": ("n", "joy", "smile", "joy"), "oya": ("n", "joy", "joy", "smile"), "nokoru": ("n", "smile", "joy", "smile"), "kiroku_": ("n", "joy", "smile", "joy"), "jibun_": ("n", "joy", "joy", "joy"), "jan": ("n", "smile", "wow", "smile"), "shin": ("n", "wow", "wow", "wow"), "mata": ("n", "n", "worry", "n"), "ie": ("n", "smile", "wow", "smile")}
def suwari(k, seki=(1, 2, 3)):
    """手を出した分だけ、卓へ寄って前にかがむ"""
    def f(u):
        q = [max([0.0] + [KG.cl(((SW.Rz(-s * math.pi / 2) @ V3(p)).y + 4.05) / 1.5) for s_, sd, p, par in TE_L if s_ == s]) for s in range(4)]; return dict(seki=() if SW.ZEN[0] < 0 else seki + (0,) * SW.ZEN[0], yuka=k not in JAN and not (k in ("op", "nokoru") and u >= SW.KIRI[k][0]), kao=KAO.get(k, ("n", "smile", "n", "smile")), lean=[.04 + (.05 if k == "meguru" else .16) * x for x in q], yoru=[.03 + (.02 if k == "meguru" else .10) * x for x in q], nod=[.05 + .05 * x for x in q])
    return f
HITO.update({k: suwari(k) for k in SW.SH}); HITO["ie"] = suwari("ie", (2,))
def ie_futari(u):
    """こたつの板を持ち上げる、左右の2人（ひざ立ちで、板の横のはしを持つ）"""
    z, q = SW.ITA; up = max(0, z + .16) / 4.75; dz = .30 * up
    for s, sg_ in ((1, 1), (3, -1)):
        e = SW.Rz(s * math.pi / 2); H = {sd: sekai(e @ V3((sd * .55, -4.42, z + .02))) - V3((0, 0, dz)) for sd in (1, -1)}; w = KG.smooth(KG.cl(q * 12)) if q < .9 else 1; suwaraseru(s, s, "smile" if q < .3 or q > .9 else "wow", H, .06, .05, True, 0, .02); RT(s).location.z += dz
CAM["ie"] = ie_futari
def owari(u):
    """締め: 自分が、起家マークの「東」を大事そうに持つ"""
    a = u * 24; owari4(u, None, {0: (MOTU(1, a), L0)}, dict(c="#C98A4A", c2="#5A3218", floor="#A8693A", warm="#FFE0B8")); motsu(0, tate("z1"), "R", (0, .045, .055), SM * 3.4)
FU["ap_end"] = lambda u: (MJ_.clear(), owari(u))[1]

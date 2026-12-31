# -*- coding: utf-8 -*-
"""「雀荘の、変遷100年」（daihon_hen.py の jansohen）の、物の場面: 4つの時代の模型の部屋・夜の町の灯り・看板の町。人の出る場面は jansohen_hito.py（shinkah3d.py の雀荘を借りる）。
町の灯りは tabi3d.py の 2,000軒の家（1軒＝1つの灯り）。1/6 に減る看板は 36枚 → 6枚。事実の元は docs/video-ideas.md「28〜30」"""
import kagaku3d as K3
from kiroku3d import *
import tenbo3d as TB
D = dict(hensen=1.99, op=2.54, hajime=3.37, fue=2.16, sen_ng=2.48, modoru=2.0, peak=5.08, heru_ng=4.26, matome=2.83)
KIRI.clear(); K3.FUDA.clear()
# ---- 模型の部屋 ----
ERA = ("1924", "1937", "1978", "ima"); FUKU = {"1924": ("#2E3F5C", "#7A2E3A", "#4A5A3A", "#3A2E2A"), "1937": ("#5A6E8A", "#8A5A2C", "#3E6B5A", "#6A3E4E"), "1978": ("#C8562A", "#2F6FA8", "#D9A72E", "#6A8E4E"), "ima": ("#177083", "#D9A72E", "#8A5AA8", "#4E9A5A")}
KABE = {"1924": ("#6A3E22", "#3E2212", "#7E2F2A"), "1937": ("#D8C79A", "#6E4A2C", "#8A6A3E"), "1978": ("#C9A86A", "#5E3820", "#7A5A3C"), "ima": ("#EDEBE4", "#B98A5A", "#5F6E78")}      # かべ・木・ゆか
def ningyo(p, yaw, fuku, par, kami="#2B1D17", bou_=None, n="ng", t=0.0):
    """模型の部屋の、小さな人形（指も腕も作らない）"""
    e = kara(n, V3(p) + V3((0, 0, .02 * math.sin(t * 5 + yaw * 3))), (0, 0, yaw), par); cyl((0, 0, .18), .20, .36, mat("isu_m", "#5A3A26", .6), 24, .03).parent = e; m = mat("fk" + fuku, fuku, .7); bou((0, 0, .36), (0, 0, .98), .27, m, .15, e); tama((0, 0, 1.22), .29, mat("hada", SKIN, .55, sss=.15), (1, .96, .98), e); tama((0, -.045, 1.30), .305, mat("kami" + kami, kami, .6), (1, .96, .86), e)
    [tama((s * .10, .270, 1.20), .032, mat("me_m", "#1A1512", .2), (.8, .5, 1.25), e) for s in (-1, 1)]; [tama((s * .17, .235, 1.13), .045, mat("hoho", "#F09A86", .7), (1, .4, .6), e) for s in (-1, 1)]
    if bou_: c = mat("bou" + bou_, bou_, .8); cyl((0, -.02, 1.44), .40, .035, c, 40, .01).parent = e; cyl((0, -.02, 1.55), .24, .22, c, 40, .05).parent = e; cyl((0, -.02, 1.475), .246, .05, mat("obi_b", "#1C1614", .8), 40, 0).parent = e
    return e
def taku_m(era, par, t=0.0):
    """模型の卓。1978 と今は、全自動卓（箱の形の胴）"""
    zen = era in ("1978", "ima"); c = {"1924": "#4A2A18", "1937": "#7A4E2C", "1978": "#5B3A28", "ima": "#2B3238"}[era]; hk((0, 0, .88), (1.84, 1.84, .10), c, .25, par, .4); hk((0, 0, .935), (1.62, 1.62, .02), "#1C7A57", .2, par, .95)
    if zen: hk((0, 0, .66), (1.55, 1.55, .36), c, .15, par, .4); hk((0, 0, .30), (.5, .5, .5), c, .2, par); hk((0, 0, .06), (1.0, 1.0, .08), c, .3, par); hk((0, 0, .95), (.36, .36, .03), "#20282C", .2, par)
    else: [hk((sx * .74, sy * .74, .43), (.12, .12, .84), c, .2, par) for sx in (-1, 1) for sy in (-1, 1)]
    if era == "ima": [ji("25000", RZ(s * math.pi / 2) @ V3((0, -.125, .975)), .055, "#FF8A3A", 5, (0, 0, s * math.pi / 2), par) for s in range(4)]
    for s in range(4):
        R = RZ(s * math.pi / 2)
        for i in range(8):
            for j in (0, 1): o = tile("z5" if era not in ("1924", "1937") else TA.furu("z5"), R @ V3(((i - 3.5) * TW * .52 * 1.02, -.50, .945 + TT * .52 * (j + .5))), (math.pi, 0, s * math.pi / 2), .52); o.parent = par; o.name = f"tm{s}{i}{j}"
        for i in range(6): o = tile(("m1", "p5", "z7", "s3", "z6", "p1", "m9", "s7")[(i * 3 + s) % 8], R @ V3(((i % 3 - 1) * TW * .52 * 1.04, -.235 - (i // 3) * 0, .945 + TT * .26)), (0, 0, s * math.pi / 2), .46) if i < 3 else None; o and (setattr(o, "parent", par), setattr(o, "name", f"kw{s}{i}"))
RW, RH = 5.0, 3.1
def heya_m(era, p=(0, 0, 0), k=1.0, yaw=0.0, hiraki=0.0, t=0.0, name=None, hito=True):
    """模型の部屋（手前のかべは無い）。hiraki＝3つのかべの、外へのたおれ（0〜1）"""
    n = name or "hm" + era; e = kara(n, p, (0, 0, yaw), None, k); kb, ki, yu = KABE[era]; hk((0, 0, -.10), (RW, RW, .20), yu, .15, e, .7); hk((0, -RW / 2 + .05, -.10), (RW + .1, .12, .26), ki, .3, e); hk((0, 0, .008), (3.4, 3.4, .016), {"1924": "#8E3A34", "1937": "#C9B27A", "1978": "#8A6E4A", "ima": "#46606A"}[era], .1, e, .95); K_ = {}
    for w, (x, y, r) in {"oku": (0, RW / 2, 0), "hidari": (-RW / 2, 0, math.pi / 2), "migi": (RW / 2, 0, -math.pi / 2)}.items():      # かべ（その座標の -y が、部屋の中）
        b = kara(n + w, (x, y, 0), (RZ(r) @ RX(-math.pi / 2 * hiraki)).to_euler(), e); K_[w] = b; hk((0, .05, RH / 2), (RW + .02, .10, RH), kb, .1, b, .85); hk((0, -.02, .42), (RW - .04, .05, .84), ki, .1, b, .5) if era != "ima" else hk((0, -.01, .08), (RW - .04, .04, .16), ki, .1, b); hk((0, -.02, RH - .05), (RW, .10, .10), ki, .2, b, .5)
    o, h, m = K_["oku"], K_["hidari"], K_["migi"]
    def mado_(b, x, c, e_=2.0, w=1.0, hh=1.15, z=1.80): hk((x, -.03, z), (w + .16, .07, hh + .16), ki, .15, b, .5); hk((x, -.07, z), (w, .02, hh), c, .05, b, .3, e_); hk((x, -.085, z), (.05, .03, hh), ki, .1, b); hk((x, -.085, z), (w, .03, .05), ki, .1, b)
    if era == "1924":
        [mado_(b, x, "#F2B45A", 1.6, .8, 1.3) for b, x in ((h, 0), (o, -1.5), (o, 1.5))]; hk((0, -.05, 1.95), (1.1, .06, .85), "#C9A24A", .1, o, .4, metal=.6); ji("麻雀", (0, -.095, 1.95), .40, "#2A1810", 0, par=o); hk((1.2, -.45, .45), (.8, .6, .9), ki, .06, m, .5); tama((1.2, -.45, 1.0), .16, mat("shinchu", "#C9963A", .25, metal=.9), (1, 1, .6), m); q = bou((1.2, -.45, 1.05), (1.0, -.85, 1.75), .05, mat("shinchu", "#C9963A", .25, metal=.9), .36, m)
        kasa = "#D8742E"
    elif era == "1937":
        [mado_(b, x, "#9FC4D8", 1.0, 1.0, 1.1) for b, x in ((h, 0), (o, 1.4))]; hk((-1.0, -.05, 1.90), (1.7, .05, .75), "#8E2A22", .1, o, .6); ji("麻雀倶楽部", (-1.0, -.09, 1.90), .235, "#F6E7C0", .3, par=o); hk((-.6, -.04, 1.9), (.55, .03, .8), "#F4EEDC", .05, m); ji("8", (-.6, -.07, 1.95), .34, "#B0301E", 0, par=m); [hk((1.0, -.25, 1.1 + .4 * j), (1.3, .4, .05), ki, .2, m) for j in range(3)]; [cyl((.6 + .27 * j, -.25, 1.26 + .4 * i), .08, .24, mat("bin%d" % ((i + j) % 3), ("#3E7A5A", "#8A4A2C", "#D9CDB0")[(i + j) % 3], .3), 20, .03).__setattr__("parent", m) for i in range(2) for j in range(4)]
        kasa = "#F4EFE0"
    elif era == "1978":
        mado_(h, 0, "#8A3A8E", 1.8, 1.5, 1.0); mado_(o, -1.5, "#2E6EA8", 1.6, 1.2, 1.0); [(hk((.15 + .36 * j, -.05, 1.85), (.27, .02, 1.05), "#F2E8CC", .05, o), [ji(c, (.15 + .36 * j, -.07, 2.20 - .24 * i), .165, "#B0301E" if j % 2 == 0 else "#2A221C", 0, par=o) for i, c in enumerate(tx)]) for j, tx in enumerate(("ラ|メン", "カレ|", "お茶", "そ|だ"[:0] or "うどん"))]; hk((1.1, -.40, .55), (1.1, .6, 1.1), ki, .06, m, .5); hk((1.1, -.42, 1.17), (.42, .36, .12), "#17181A", .3, m, .3); hk((1.1, -.42, 1.29), (.50, .10, .08), "#17181A", .4, m, .3); hk((-1.0, -.35, .62), (.7, .55, 1.0), "#C9C3B4", .1, m, .4); hk((-1.0, -.64, .62), (.5, .03, .5), "#FF7A2E", .1, m, .4, 2.2)
        kasa = "#2E6A48"
    else:
        [hk((-2.2 + .19 * j, -.05, 1.62), (.09, .07, 2.7), ki, .15, o) for j in range(10)]; hk((1.15, -.06, 1.85), (1.75, .08, 1.05), "#15181A", .1, o, .3); hk((1.15, -.105, 1.85), (1.62, .02, .92), "#1F8A6A", .05, o, .4, 1.2); ji("1位", (1.15, -.13, 1.85), .42, "#FFFFFF", 1.5, par=o); mado_(h, 0, "#BFE3F2", 1.6, 1.7, 1.4); cyl((1.4, -.45, .28), .26, .56, mat("hachi", "#E9E4DA", .5), 32, .04).parent = m; [tama((1.4 + .26 * math.cos(a), -.45 + .20 * math.sin(a), .85 + .28 * (j % 3)), .27, mat("ha%d" % (j % 2), ("#3E8F56", "#2E7646")[j % 2], .6), (1, .8, 1.1), m) for j, a in enumerate(np.linspace(0, TAU, 9)[:-1])]; hk((-1.1, -.35, .55), (1.5, .55, 1.1), "#DCD6CA", .06, m)
        kasa = "#23282B"
    if hiraki < .02 or True:      # 天井からの灯り（部屋の上に、うく）
        lz = 2.75; cyl((0, 0, lz), .44, .24, mat("kasa" + kasa, kasa, .4), 48, 0, .15).parent = e; tama((0, 0, lz - .13), .15, mat("denkyu", "#FFE6B0", .4, 9), None, e) if False else None; g = tama((0, 0, lz - .12), .17, mat("denkyu", "#FFE6B0", .4, 9), (1, 1, .6), e); g.name = n + "dk"; c = bou((0, 0, lz + .1), (0, 0, lz + 1.6), .012, mat("kodo", "#1E1A17", .7), None, e)
    taku_m(era, e, t)
    if hito: [ningyo(RZ(s * math.pi / 2) @ V3((0, -1.32, 0)), s * math.pi / 2, FUKU[era][s], e, ("#2B1D17", "#4A2F22", "#1C1512", "#5A3A26" if era != "ima" else "#8A5A34")[s], ("#3A2E28" if s == 3 else "#D9C48A" if s == 1 else None) if era == "1924" else ("#4E4438" if s == 3 else None) if era == "1937" else None, f"{n}h{s}", t) for s in range(4)]
    return e
def tukiya(c="#8FB7A6", c2="#1C4A4C"): room(c, c2, .75); box((0, 0, -.40), (60, 60, .40), mat("dai_m" + c2, iro(c2, "#FFFFFF", .10), .6), bev=0)
MC = ((-.6, -12.6, 8.6), (0, .2, 1.05), 71)
HEN = (0, .46, .92, 1.38)
SORA_ = {"1924": ("#8A4A2A", "#3A1E12"), "1937": ("#B08A4A", "#4A3820"), "1978": ("#7A4A8A", "#2E1C3A"), "ima": ("#3E9FAC", "#174850")}
def s_hensen(u=.1):
    """同じ場所の模型の部屋が、1924年 → 1937年 → 1978年 → 今"""
    t = u * D["hensen"]; i = sum(t >= a for a in HEN) - 1; a = HEN[i]; er = ERA[i]; h = pon(t, a) if i else 0; tukiya(*SORA_[er]); heya_m(er, (0, 0, .35 * math.exp(-(t - a) * 13) if i else 0), 1 + .06 * h, .10, t=t); i and wa("waH", (0, 0, -.12), 4.6, (t - a) / .38, mat("wah", "#FFE27A", .5, 4)); hikari(); cam((lerp(-1.5, -.8, u), *MC[0][1:]), MC[1], MC[2], 9)
KIRI["hensen"] = tuple(a / D["hensen"] for a in HEN[1:])
def hikari(k=1.0): light((-5, -9, 10), (0, 0, 1), 2500 * k, "#FFE8CC", 4); light((7, -7, 6), (0, 0, 1), 1000 * k, "#CFE6FF", 4); light((0, 5, 9), (0, 0, 1), 900 * k, "#FFFFFF", 4); point((0, 0, 2.4), 60 * k, "#FFDFA8", .3)
RING = {"1924": (-3.0, 5.2), "1937": (3.0, 5.2), "1978": (0, 9.6)}      # まわりの3つの部屋の場所
def s_op(u=.7):
    """今の部屋のかべが、外へぱたんと開く → うしろに、昔の3つの部屋"""
    t = u * D["op"]; q = es(t, .15, .75); q = min(1, q + .06 * abs(pon(t, .75, 18, 7))); c = es(t, .35, 1.6); tukiya(iro(SORA_["ima"][0], "#1A4F63", c), iro(SORA_["ima"][1], "#07202B", c)); heya_m("ima", (0, 0, 0), 1, .10 * (1 - c), q * .985, t)
    for j, (er, (x, y)) in enumerate(RING.items()): v = es(t, .62 + .22 * j, 1.12 + .22 * j); v > .01 and heya_m(er, (x, y, 2.4 + 1.25 * j * (j > 1) - 4.5 * (1 - v)), .84 * v + .001, -.0 - .05 * x, 0, t)
    hikari(); light((0, -2, 12), (0, 6, 2), 2200 * c, "#FFF0DC", 5); cam((lerp(-.8, .6, u), lerp(-12.6, -18.5, c), lerp(8.6, 9.6, c)), (0, lerp(.2, 1.6, c), lerp(1.05, 2.0, c)), lerp(71, 66, c), 14)
def s_matome(u=.8):
    """4つの部屋が、重なりながらもどって、今の部屋のかべが閉まる"""
    t = u * D["matome"]; c = 1 - es(t, .75, 2.0); q = 1 - es(t, 1.45, 1.95); tukiya(iro(SORA_["ima"][0], "#1A4F63", c), iro(SORA_["ima"][1], "#07202B", c)); heya_m("ima", (0, 0, .05 * abs(pon(t, 1.95, 22, 8))), 1, .10 * (1 - c), q * .985, t)
    for j, (er, (x, y)) in enumerate(RING.items()): v = 1 - es(t, .30 + .28 * j, .95 + .28 * j); p = V3((x, y, 2.4 + 1.25 * j * (j > 1))) * v + V3((0, 0, .5 + 3.0 * math.sin(math.pi * v))) * (1 - v); v > .01 and heya_m(er, p, .84 * v + .001, -.05 * x * v + (1 - v) * 3, 0, t)
    wa("waM", (0, 0, -.12), 4.6, (t - 1.95) / .42, mat("wah", "#FFE27A", .5, 4)); hikari(); light((0, -2, 12), (0, 6, 2), 2200 * c, "#FFF0DC", 5); cam((lerp(.6, -.8, u), lerp(-12.6, -18.5, c), lerp(8.6, 9.6, c)), (0, lerp(.2, 1.6, c), lerp(1.05, 2.0, c)), lerp(71, 66, c), 14)
# ---- 夜の町 ----
def ie_y(p, w, d, h, c, on=0.0, yaw=0.0, n="iy", kage=False):
    """夜の、木の家。on＝窓の灯り。kage＝窓に、卓を囲む人の影"""
    e = kara(n, p, (0, 0, yaw)); hk((0, 0, h / 2), (w, d, h), c, .02, e, .9); t = w * .30; me = bpy.data.meshes.new("hafu"); me.from_pydata([(-w / 2, -d / 2, h), (w / 2, -d / 2, h), (0, -d / 2, h + t), (-w / 2, d / 2, h), (w / 2, d / 2, h), (0, d / 2, h + t)], [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)]); me.materials.append(mat("hk" + c + "00.9", c, .9)); add(bpy.data.objects.new("hafu", me)).parent = e; a = math.atan2(t, w / 2); L = math.hypot(t, w / 2) + .16; [box((s * math.cos(a) * L / 2, 0, h + t - math.sin(a) * L / 2 + .05), (L, d + .22, .12), mat("kawara", "#27303E", .7), (0, s * a, 0), .02, e) for s in (-1, 1)]
    if on > .01: m = mat(f"madoH{round(on, 1)}", "#FFC46A", .5, 4.5 * on); box((0, -d / 2 - .01, h * .50), (w * .62, .03, h * .46), m, bev=.0, par=e)
    else: box((0, -d / 2 - .01, h * .50), (w * .62, .03, h * .46), mat("madoK", "#1A2436", .3), bev=0, par=e)
    k = mat("sashi", "#1A120C", .9); [box((x * w, -d / 2 - .03, h * .50), (.025, .03, h * .46), k, bev=0, par=e) for x in (-.31, -.155, 0, .155, .31)]; [box((0, -d / 2 - .03, h * z), (w * .62, .03, .03), k, bev=0, par=e) for z in (.27, .50, .73)]
    if kage: s_ = mat("kage", "#2A1408", .9); [(tama((x * w, -d / 2 - .035, h * .52), h * .075, s_, (1, .12, 1), e), tama((x * w, -d / 2 - .035, h * .39), h * .11, s_, (1, .1, 1), e)) for x in (-.21, -.07, .07, .21)]; box((0, -d / 2 - .045, h * .325), (w * .50, .02, h * .05), s_, bev=0, par=e)
    return e
def s_hajime(u=.7):
    """夜の町。1軒だけ、窓に灯り。卓を囲む4人の影と、「麻雀」の提灯。窓の外に、猫"""
    t = u * D["hajime"]; sora("#0A1224", "#2A3A5E", .55, False); box((0, 0, -.1), (60, 60, .2), mat("jimen_h", "#2A3142", .95), bev=0); on = es(t, .55, .85); on = on * (1 - .4 * math.exp(-max(0, t - .7) * 9) * abs(math.sin(t * 40))) if t < 1.3 else 1.0; rd = random.Random(5)
    for i, (x, y, w, h) in enumerate(((-2.9, .4, 2.2, 1.9), (2.95, .3, 2.3, 2.1), (-4.4, 3.6, 2.4, 2.0), (-1.5, 3.9, 2.3, 2.3), (1.4, 3.7, 2.2, 1.9), (4.3, 3.9, 2.5, 2.3), (-2.9, 7.0, 2.5, 2.2), (.1, 7.2, 2.4, 2.4), (3.0, 7.1, 2.4, 2.1))): ie_y((x, y, 0), w, 1.8, h, ("#3A3040", "#33384A", "#403438")[i % 3], 0, rd.uniform(-.06, .06), f"iy{i}")
    ie_y((0, 0, 0), 2.9, 2.0, 2.3, "#5A3A28", on, 0, "iyH", True); point((0, -1.9, 1.0), 110 * on, "#FFB85A", .4)
    c = kara("cho", (1.72, -1.15, 1.75), (.0, .06 * math.sin(t * 2.2), 0)); tama((0, 0, 0), .30, mat("chochin%.1f" % on, "#E8452E", .6, 1.6 * on + .05), (1, 1, 1.35), c); [cyl((0, 0, z), .16, .07, mat("chofuchi", "#1E1512", .6), 24, .01).__setattr__("parent", c) for z in (-.40, .40)]; ji("麻", (0, -.32, .14), .20, "#FFF2D0", 1.0 * on, par=c); ji("雀", (0, -.32, -.14), .20, "#FFF2D0", 1.0 * on, par=c); bou((1.72, -1.15, 2.2), (1.72, -1.15, 2.75), .015, mat("kodo", "#1E1A17", .7)); bou((1.30, -1.0, 2.75), (1.80, -1.17, 2.75), .03, mat("kodo", "#1E1A17", .7))
    nx = lerp(-3.6, -.95, es(t, .9, 2.2)); ne = kara("neko", (nx, -1.75, 0), (0, 0, 0)); mk = mat("neko", "#15110F", .8); hop = .06 * abs(math.sin(t * 9)) * (1 - es(t, 2.0, 2.2)); tama((0, 0, .26 + hop), .22, mk, (1.15, .8, 1.05), ne); tama((.12, 0, .60 + hop), .17, mk, (1, .95, .92), ne); [bou((.12 + s * .09, 0, .70 + hop), (.12 + s * .12, 0, .86 + hop), .06, mk, .005, ne) for s in (-1, 1)]; sen([(-.22, 0, .14), (-.42, 0, .20), (-.50, 0, .42), (-.44 + .05 * math.sin(t * 4), 0, .60)], .035, mk).parent = ne
    light((-6, -7, 10), (0, 0, 0), 900, "#8FB0FF", 4); q = es(t, 0, 2.6); cam((lerp(-2.0, .3, q), lerp(-12.0, -8.6, q), lerp(5.6, 2.9, q)), (0, 0, lerp(1.6, 1.55, q)), lerp(52, 60, q), 9)
MO = (0, -2.05)
def _cam_m(q): cam((0, lerp(-7.0, -1.2, q), lerp(2.6, 14.4, q)), (0, lerp(-1.6, .28, q), lerp(.5, 0, q)), lerp(58, 84, q))
def s_fue(u=.6):
    """1軒の灯りから、町じゅうへ。2,000軒"""
    sora("#010205", "#010205", .35, False); on = lambda x, y, a, b: smooth((u - (.04 + .72 * (math.hypot(x - MO[0], y - MO[1]) / 5.0) ** .55 + .06 * a)) / .06); TA.machi_no_akari(on, 3.6); tama((*MO, .16), .07, mat("hajime", "#FFE3A0", .5, 12), (max(.001, 1 - smooth((u - .2) / .1)),) * 3); light((-4, -5, 8), (0, 0, 0), 1150, "#8FB0FF", 4); _cam_m(smooth(u / .92))
NOKORI = .115      # 2,000軒のうち 230軒
def s_sen_ng(u=.6):
    """灯りが、いっせいに消える。残るのは 230軒"""
    sora("#04070F", iro("#142240", "#0A1222", u), .35, False); on = lambda x, y, a, b: 1.0 if b < NOKORI else 1 - smooth((u - (.16 + .50 * a)) / .06); TA.machi_no_akari(on, 3.6); light((-4, -5, 8), (0, 0, 0), lerp(1150, 520, u), "#7F9FFF", 4); cam((0, -1.2, lerp(14.4, 13.4, u)), (0, .28, 0), 84)
def s_modoru(u=.6):
    """ぽつ、ぽつ、と灯りが戻る"""
    sora("#050912", iro("#0A1222", "#1E2C4A", u), .35, False); on = lambda x, y, a, b: 1.0 if b < NOKORI else smooth((u - (.08 + .74 * a)) / .06); TA.machi_no_akari(on, 3.6); light((-4, -5, 8), (0, 0, 0), lerp(520, 1150, u), "#8FB0FF", 4); q = smooth(u); cam((lerp(0, -1.0, q), lerp(-1.2, -3.4, q), lerp(13.4, 11.6, q)), (0, .28, 0), 84)
# ---- 看板の町 ----
def _machi():
    if not hasattr(_machi, "L"):
        rd = random.Random(1978); L = []
        for r in range(6):
            for c in range(6): x = (c - 2.5) * 1.55 + (.32 if c > 2 else -.32); y = r * 1.75 - 2.2; L.append((x + rd.uniform(-.06, .06), y, rd.uniform(1.15, 1.35), rd.uniform(1.1, 1.3), rd.uniform(1.0, 2.6) + r * .16, rd.randrange(5), rd.random()))
        _machi.L = L; I = list(range(36)); rd.shuffle(I); _machi.N = {8, 3, 16, 25, 22, 35}; J = [i for i in I if i not in _machi.N]; _machi.K = {i: n for n, i in enumerate(J)}
    return _machi.L
KBI = ("#E2A23C", "#C8503A", "#2F8F8A", "#5A6EB0", "#B85A8A")
def kanban_machi(kan, t, akari_=lambda i: 1.0):
    """36のビルと、「麻雀」の看板。kan(i)＝看板の (大きさ, かたむき, 落ち)・akari_(i)＝窓の灯り"""
    box((0, 3, -.1), (60, 60, .2), mat("michi_k", "#4A5058", .95), bev=0); box((0, 3, .005), (.9, 40, .01), mat("michi_n", "#6A7078", .95), bev=0); [hk((0, -5 + .9 * i, .015), (.05, .4, .01), "#F2EFE4", 0, None, .9) for i in range(20)]
    for i, (x, y, w, d, h, c, a) in enumerate(_machi()):
        e = kara(f"bl{i}", (x, y, 0)); hk((0, 0, h / 2), (w, d, h), ("#B9A88C", "#8FA0A8", "#C2B49C", "#9A8E9E", "#A8B0A0")[c], .03, e, .85); hk((0, 0, h + .04), (w + .08, d + .08, .10), "#6A6058", .2, e); g = akari_(i); m = mat("mdK%.1f" % g, "#FFD890", .5, 2.6 * g) if g > .05 else mat("mdoff", "#3A4650", .4); [box((-w / 2 + w * (j + .5) / 3, -d / 2 - .01, .42 + .55 * f), (w * .20, .02, .28), m, bev=0, par=e) for f in range(int(h / .55)) for j in range(3)]
        s, tl, dz = kan(i)
        if s > .01:
            q = kara(f"kb{i}", (w * (.20 if x < 0 else -.20), -d / 2 - .10, min(h * .62 + .25, h - .1) + .25 - dz), (0, tl, 0), e, s); hk((0, 0, 0), (.62, .10, 1.10), KBI[c], .12, q, .45, .55, n=f"kbi{i}"); hk((0, -.045, 0), (.70, .04, 1.18), "#FFF6E0", .1, q, .5, .4, n=f"kbf{i}"); hk((0, -.07, 0), (.60, .03, 1.08), KBI[c], .1, q, .45, .7, n=f"kbg{i}"); [ji(ch, (0, -.09, z), .40, "#FFFFFF", 1.4, par=q, n=f"kbj{i}{ch}") for ch, z in (("麻", .25), ("雀", -.25))]
def s_peak(u=.7):
    """通りに、看板が、つぎつぎに立つ。36枚"""
    t = u * D["peak"]; sora("#F2B27A", "#5A6EA0", .85, False); I = sorted(range(36), key=lambda i: _machi()[i][1] + _machi()[i][6]); O = {i: n for n, i in enumerate(I)}
    def kan(i): a = .10 + 2.5 * (O[i] / 35) ** .8; q = es(t, a, a + .22); return q * (1 + .22 * abs(pon(t, a + .2, 18, 8))), .10 * pon(t, a + .15, 16, 5) + .02 * math.sin(t * 2 + i), 0
    kanban_machi(kan, t); light((-7, -9, 12), (0, 2, 0), 3600, "#FFD9A8", 4); light((8, -4, 8), (0, 2, 0), 1300, "#BFD0FF", 4); q = es(t, 0, 3.2); cam((lerp(-1.2, .8, u), lerp(-9.0, -13.0, q), lerp(3.8, 10.2, q)), (0, lerp(-.6, 2.0, q), lerp(1.5, .7, q)), lerp(48, 57, q), 14)
def s_heru_ng(u=.7):
    """看板が、1つずつ下りて、窓が暗くなる。残るのは 6枚（6分の1）"""
    t = u * D["heru_ng"]; g = es(t, .3, 3.0); sora(iro("#F2B27A", "#2A3450", g), iro("#5A6EA0", "#1A2238", g), .7, False); _machi(); T_ = lambda i: .45 + 2.35 * _machi.K[i] / 29
    def kan(i):
        if i in _machi.N: return 1 + .10 * es(t, 3.1, 3.4), .02 * math.sin(t * 2 + i), 0
        v = sg(t, T_(i), T_(i) + .42); return 1 - es(v, .75, 1), .5 * v * (-1) ** i, 1.6 * v * v
    kanban_machi(kan, t, lambda i: 1.0 if i in _machi.N else round(1 - es(t, T_(i), T_(i) + .3), 1)); [point((_machi()[i][0], _machi()[i][1] - 1.1, 1.8), 16 * g, "#FFD08A", .2) for i in _machi.N]; light((-7, -9, 12), (0, 2, 0), lerp(3600, 1100, g), iro("#FFD9A8", "#A8BCFF", g), 4); light((8, -4, 8), (0, 2, 0), lerp(1300, 700, g), "#BFD0FF", 4); cam((lerp(.8, -.8, u), -13.0, 10.2), (0, 2.0, .7), 57, 14)
SH = {k: globals()["s_" + k] for k in D}
if __name__ == "__main__": main(SH, {})

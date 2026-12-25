# -*- coding: utf-8 -*-
"""「点棒は、なぜ読める？」の場面（台本＝daihon_an.py の tenbo・調べたこと＝docs/video-ideas.md「21」）。部品は kagaku3d.py
  CZ_FONT=<Noto Sans JP の太字> bpyvenv/bin/python tools/b3d/tenbo3d.py --shots op,yudo@.7 --size 360x640 --samples 24 --out <フォルダ> --sim <tenbo_sim.py の npz>
点棒の模様と色は tools/table_art.py と同じ（本物の写真で確かめた物）。点数の表示は、箱の中の本数から計算する"""
from kagaku3d import *
from mathutils import Quaternion
from tenbo import goukei, kazu
SHIROI = {100: [(x, y, .0106, "k") for x in (-.0417, -.0139, .0139, .0417) for y in (-.0144, .0144)], 1000: [(0, 0, .02, "r")]}
SHIROI[5000] = [(0, 0, .02, "r")] + [(x, y, .0106, "r") for x in (-.036, .036) for y in (-.02, .02)]
SHIROI[10000] = SHIROI[5000] + [(-.0667, 0, .0106, "r"), (.0667, 0, .0106, "r"), (-.133, 0, .019, "k"), (.133, 0, .019, "k")]
MOYO = {**SHIROI, 500: [(x, 0, .0106, "k") for x in (-.0667, -.0333, 0, .0333, .0667)]}
IRO = {10000: "#E02424", 5000: "#F5C400", 1000: "#1F6FD1", 500: "#16A05A", 100: "#F2F2EE"}
def bo(v, p, k=1.0, rot=(0, 0, 0), kind="iro", q=None, f=None):
    """点棒1本（長さ k・x の向き・模様が上と下）。kind: iro＝色・shiro＝白・take＝竹・suke＝すける"""
    f = f or (1.0 if q is not None else 1.65); e = add(bpy.data.objects.new("bo", None)); c = {"iro": lambda: mat("tb" + IRO[v], IRO[v], .3, coat=.4), "shiro": lambda: mat("tbs", "#F6EFDC", .35, coat=.3), "take": lambda: mat("tbt", "#D9A95A", .5), "suke": lambda: glass("tbg" + str(v), IRO[v] if v != 1000 else "#8FC1FF", .9, .03)}[kind](); b = box((0, 0, 0), (1, .09 * f, .055 * f), c, bev=.024 * f, par=e)
    for x, y, r, z in MOYO[v]:
        m = mat("dw", "#FFFFFF", .4) if kind in ("iro", "suke") and v != 100 else mat("dg", "#8D9393", .4) if kind in ("iro", "suke") else mat("d" + z, dict(r="#D8321E", k="#1B2226")[z], .4)
        for s in (-1, 1): tama((x * (1 + (f - 1) * .75), y * f, s * .0272 * f), r * (1 + (f - 1) * .85), m, (1, 1, .12), e)
    e.location = p; e.rotation_euler = Quaternion(q).to_euler() if q is not None else rot; e.scale = (k,) * 3; return e
_F = [None]
def ji(tx, p, size, col="#FFFFFF", emit=0, rot=(math.pi / 2, 0, 0)):
    c = bpy.data.curves.new("ji", "FONT"); _F[0] = bpy.data.fonts.load(os.environ["CZ_FONT"], check_existing=True); c.font = _F[0]; c.body = tx; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .01 * size; c.materials.append(mat("ji" + col + str(emit), col, .4, emit)); o = add(bpy.data.objects.new("ji", c)); o.location = p; o.rotation_euler = rot; return o
def hyouji(n, p, s=1.0, col="#FF4A36"): box(V3(p) + V3((0, .05 * s, 0)), (2.0 * s, .08 * s, .70 * s), mat("hy", "#11181B", .3, coat=.5), bev=.05 * s); ji(f"{n:,}", V3(p) + V3((0, -.005, 0)), .70 * s, col, 6)
def hako(p, k=1.0, col="#22454D"):
    """点棒の箱（手前のかべは、すける）"""
    p = V3(p); m = mat("hako" + col, col, .4, coat=.3); g = glass("hakog", "#DCEFF0", .95, .02); box(p + V3((0, 0, -.04 * k)), (1.44 * k, .94 * k, .08 * k), m, bev=.02); [box(p + V3((s * .69 * k, 0, .20 * k)), (.06 * k, .94 * k, .48 * k), m, bev=.015) for s in (-1, 1)]; box(p + V3((0, .44 * k, .20 * k)), (1.44 * k, .06 * k, .48 * k), m, bev=.015); box(p + V3((0, -.44 * k, .14 * k)), (1.32 * k, .04 * k, .34 * k), g, bev=.01)
def yama_(n, sec, p, k, kind="iro"):
    """物理の計算の、sec 秒の点棒を置く。返すのは、箱に入った分の点数"""
    PP, QQ, Z = butsuri(arg("--sim", ""), n, 3 if n == "4" else 2); P, Q = koma_(PP, QQ, sec * 30); v = Z["v" + n]; [bo(int(a), V3(p) + V3([float(w) for w in x]) * k, k, kind=kind, q=q) for a, x, q in zip(v, P, Q)]; return int(sum(int(a) for a, x in zip(v, P) if x[2] < .9))
def chip(p, k=1.0, on=False):
    """棒の中: 細い線のうず（アンテナ）と、小さなチップ"""
    p = V3(p); cu = mat("dou" + str(on), "#FF9A3C", .25, 2.2 if on else .15, metal=.0 if on else .9); [sen([(p.x + sx * (.42 - .022 * i) * k, p.y - .004 * k * i, p.z + sz * (.058 - .008 * i) * k) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .0022 * k, cu, True) for i in range(5)]; box(p, (.075 * k, .03 * k, .052 * k), mat("chip" + str(on), "#FFE08A" if on else "#20282C", .3, 9 if on else 0), bev=.004 * k)
def usui(q): return max(.02, min(1, q / .10, (1 - q) / .22))      # 輪の太さ: 出る時と消える時は細い（いきなり出たり消えたりしない）
def nami(p, u, n=4, col="#7FE3FF", R=2.4, rot=(math.pi / 2, 0, 0)):
    """広がる輪。1つずつ名前を付ける（端まで行った輪と、次に出る輪は、別の物）"""
    for i in range(n): q = (i / n + u) % 1; fuchi(p, .12 + R * q, mat("nm%s%03d" % (col, int(99 * (1 - q))), col, .5, .6 + 5 * (1 - q)), .010 * usui(q), 72, rot).name = f"nami{i}_{int(i / n + u)}"
def s_op(u=.45): room("#16606E", "#0B3440", .65, "#135260", 0, .5); K = 1.5; hako((0, 0, .08), K); n = yama_("1", u * 3, (0, 0, .08), K); hyouji(n, (0, .95, 2.15), 1.0); lights(1.1); cam((.25, -6.4, 2.9), (0, .1, 1.05), 78, 6)
def s_naka(u=.7): room("#143B52", "#071C2A", .6, "#0F3246", 0, .3); z = .95; bo(1000, (0, 0, z), 2.3, (math.pi / 2, 0, 0), "suke"); chip((0, 0, z), 2.2, u > .5); point((0, -.6, z), 12, "#FFC060", .1); [bo(v, (x, y, .05), 1.1, (0, 0, r)) for v, x, y, r in ((100, -.7, .8, .4), (5000, .6, 1.2, -.3), (10000, 0, 1.7, .1), (500, -.5, 2.2, -.2))]; lights(1.2); cam((0, -6, 1.7), (0, 0, .85), 72, 5)
def s_take(u=.6):
    room("#5A2C1A", "#1C0C08", .7, "#4A2616", 0, .6); w = mat("tutu", "#8E2F22", .4, coat=.4); rd = random.Random(3); C = V3((.35, .3, 0)); cyl(C + V3((0, 0, .55)), .42, 1.1, w, 64, .03); [fuchi(C + V3((0, 0, h)), .43, mat("kin", "#E0AE48", .25, metal=.9), .03) for h in (.12, 1.0)]
    for i in range(11): a, r = rd.uniform(0, TAU), .28 * rd.random() ** .5; b = bo(rd.choice((100, 1000, 5000)), C + V3((r * math.cos(a), r * math.sin(a), 1.05 + rd.uniform(-.06, .12))), 1.15, (0, -math.pi / 2, 0), "take"); b.rotation_euler = (Matrix.Rotation(.18 * math.cos(a), 3, "Y") @ Matrix.Rotation(-.18 * math.sin(a), 3, "X") @ Matrix.Rotation(-math.pi / 2, 3, "Y") @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler()
    b = bo(5000, C + V3((-.05, -.1, 1.45 + .75 * u)), 1.35, (0, 0, 0), "take"); b.rotation_euler = (Matrix.Rotation(-.12, 3, "Y") @ Matrix.Rotation(-math.pi / 2, 3, "Y") @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler(); te(C + V3((-.16, .0, 2.55 + .75 * u)), 1.0, 0, True); bo(1000, (-.75, -.55, .05), 1.2, (0, 0, .5), "take"); [tile(c, (x, -.2 + y, TT * 1.1 / 2), (0, 0, r), 1.1) for c, x, y, r in (("z7", -1.0, .5, .3), ("s1", -.62, .75, -.2))]
    ch = mat("andon", "#FFB45A", .6, 3); tama((-1.15, 1.5, 2.6), .42, ch, (1, 1, 1.15)); point((-1.0, .9, 2.4), 90, "#FFA84A", .3); lights(1.0, "#FFC98A", "#B08AFF"); cam((0, -6.6, 2.0), (-.05, 0, 1.65), 62, 5)
def narabe(L, kind, u=1.0, z0=.55, dz=.52, k=1.75, hi=None): [bo(v, (0, 0, z0 + dz * (len(L) - 1 - i)), k * (1 if hi != v else 1.08), (math.pi / 2, 0, 0), kind) for i, v in enumerate(L)]
def s_ten(u=.8): room("#B9A47C", "#5E4A2C", .75, "#A48A5C", 0, .7); narabe((10000, 5000, 1000, 100), "shiro", z0=.6, dz=.58, k=2.15); lights(1.0); cam((0, -6.4, 1.7), (0, 0, 1.42), 72, 7)
def s_ten8(u=1.0): room("#B9A47C", "#5E4A2C", .75, "#A48A5C", 0, .7); bo(1000, (0, 0, 2.0), 2.3, (math.pi / 2, 0, 0), "shiro"); ji("1,000", (0, -.05, 2.42), .60, "#C62F2B"); bo(100, (0, 0, .75), 2.3, (math.pi / 2, 0, 0), "shiro"); ji("100", (0, -.05, 1.17), .60, "#1B2226"); lights(1.0); cam((0, -6.4, 1.6), (0, 0, 1.50), 76, 7)
def s_iro(u=1.0): room("#1D7484", "#0B3642", .75, "#177083", 0, .45); [(bo(v, (-.46, 0, .62 + .52 * i), 1.42, (math.pi / 2, 0, 0), "iro" if i > 4 - 5.2 * u else "shiro"), ji(f"{v:,}", (.86, 0, .62 + .52 * i), .52, "#FFFFFF", .5)) for i, v in enumerate((100, 500, 1000, 5000, 10000))]; lights(1.1); cam((0, -6.6, 1.8), (.03, 0, 1.52), 72, 7)
def hakari(d, tilt=0.0, n=8800, col="#FF4A36", L=((10000, 0), (5000, 1), (1000, 2))):
    """すけるはかり: ばねが d だけ縮む"""
    z = 1.35 - d; g = glass("hkg", "#DCEFF0", .94, .02); st = mat("hagane", "#8D979C", .28, metal=.9); sp = mat("bane", "#E9EEF0", .2, metal=.95); box((0, 0, .06), (1.9, 1.2, .12), mat("dai", "#1E3A44", .4), bev=.04); sen([(.34 * math.cos(a), .34 * math.sin(a), .14 + (z - .2) * a / (TAU * 7)) for a in np.linspace(0, TAU * 7, 260)], .035, sp); cyl((0, 0, z / 2 + .05), .07, z - .05, st, 32); o = cyl((0, 0, z), .95, .07, g, 96, .02); o.rotation_euler = (0, tilt, 0); q = fuchi((0, 0, z + .04), .95, st, .025, 96, (0, tilt, 0)); [bo(v, (.06 * i - .05, -.22 + .22 * i, z + .10 - math.sin(tilt) * .06 * i), 1.35, (0, tilt, .10 * (i - 1))) for v, i in L]
    hyouji(n, (0, -.72, .50), .72, col)
def s_omosa(u=.7): room("#2A5C74", "#0B2432", .7, "#1D4A60", 0, .4); hakari(.35 * smooth(u), 0, 16000); bo(1000, (0, .05, 2.35 - .4 * u), 1.35, (.2, .25, .2)); lights(1.0); cam((.3, -6.4, 2.6), (0, 0, 1.12), 66, 6)
def s_omosa_ng(u=.3):
    room("#5C2A2A", "#200E10", .7, "#4A2020", 0, .45); hakari(.35 + .10 * math.sin(TAU * u * 3), .13 * math.sin(TAU * u * 3 + .6), 19900 if int(u * 6) % 2 == 0 else 20100, "#FFB040", ((10000, 0), (5000, 1), (5000, 2))); te((1.10, -.55, .30), 1.1, -.5); w = mat("yure", "#FFB040", .5, 4); [sen([(s * (1.12 + .12 * j), 0, 1.0 + .3 * i - .15 + (.04 if i % 2 else -.04)) for i in range(4)], .016, w) for s in (-1, 1) for j in (0, 1)]; lights(.9); cam((.1, -6.4, 2.5), (.08, 0, 1.05), 66, 6)
def kairo(L, sabi=False, u=.4):
    """金具と金具の間に棒を渡す。値の高い棒ほど、光のつぶがたくさん通る"""
    cu = mat("kanagu", "#D98A4A", .25, metal=.95); tb = mat("tb_", "#FFE27A", .4, 8); rd = random.Random(5); [box((s * 1.02, 0, 1.42), (.10, .34, 2.3), cu, bev=.03) for s in (-1, 1)]; [box((s * 1.02, .0, .16), (.24, .5, .28), mat("dai", "#1E3A44", .4), bev=.04) for s in (-1, 1)]
    for i, (v, n) in enumerate(L):
        z = .62 + .55 * i; bo(v, (0, 0, z), 1.94, (math.pi / 2, 0, 0), "suke"); P = []
        I = []
        for j in range(n): g = rd.random() + u; x = g % 1; w_ = sabi and j % 6; x = .02 + .22 * rd.random() if w_ else x; I.append(j + (0 if w_ else 1000 * int(g))); P.append(((x - .5) * 2.0, rd.uniform(-.03, .03), z + rd.uniform(-.05, .05)))
        tsubu(P, .017, tb, ids=I); [(tama((-1.0 + rd.uniform(-.03, .10), -.17 + rd.uniform(-.03, .02), z + rd.uniform(-.12, .12)), rd.uniform(.03, .07), mat("sabi" + str(k % 2), ("#7A3A1C", "#9A4E24")[k % 2], .95)) if sabi else None) for k in range(16)]
def s_denki(u=.4): room("#1C3F5E", "#081726", .6, "#143349", 0, .3); kairo(((100, 8), (1000, 30), (5000, 80), (10000, 150)), False, u); hyouji(16100, (0, .7, 3.1), .82); lights(1.0); cam((.3, -6.8, 1.75), (0, 0, 1.56), 70, 7)
def s_denki_ng(u=.4): room("#52291C", "#1C0C0A", .65, "#42200F", 0, .5); kairo(((100, 8), (1000, 30), (5000, 80), (10000, 150)), True, u); hyouji(11600, (0, .7, 3.1), .82, "#FFB040"); lights(.75, "#FFC98A"); cam((-.5, -6.6, 1.75), (0, 0, 1.56), 68, 7)
def s_ic(u=.6): room("#143B52", "#071C2A", .6, "#0F3246", 0, .3); z = 1.25; bo(1000, (0, 0, z), 3.4, (math.pi / 2, 0, 0), "suke"); chip((0, 0, z), 3.3); rd = random.Random(1); m = mat("suna", "#D9B377", .9); P = [(rd.gauss(0, .5), -.5 + rd.gauss(0, .22), .02 + .16 * rd.random() ** 2) for _ in range(1600)]; tsubu(P, .018, m); lights(1.0); point((0, -.8, z + .3), 14, "#FFE0B0", .2); cam((.8, -5.2, 1.7), (.1, 0, 1.02), 82, 5)
def s_yudo(u=.65):
    room("#12304F", "#050F1E", .55, "#0D2740", 0, .3); z = 1.45; box((-1.55, .1, z), (.16, 1.2, 2.6), mat("hakow", "#22454D", .4, coat=.3), bev=.05); an = mat("ant", "#FF9A3C", .3, 3); [fuchi((-1.45, .1, z), r, an, .016, 64, (0, math.pi / 2, 0)) for r in (.35, .5, .65)]
    for i in range(6): q = (i / 6 + u) % 1; m = mat("nmy%03d" % int(99 * (1 - q)), "#7FE3FF", .5, .8 + 5 * (1 - q)); fuchi((-1.4 + 2.9 * q, .05, z), .42 + .75 * q, m, .012 * usui(q), 72, (0, math.pi / 2, 0)).name = f"nami{i}_{int(i / 6 + u)}"
    on = u > .5; bo(1000, (.45, 0, z), 1.75, (math.pi / 2, 0, 0), "suke"); chip((.45, 0, z), 1.7, on); rd = random.Random(4)
    if on: tsubu([(.45 + sx * 1.7 * (.42 if j % 2 else rd.uniform(0, .42)), -.05, z + rd.choice((-1, 1)) * .055 * rd.uniform(.6, 1)) for j in range(70) for sx in (-1, 1)], .012, mat("tb_", "#FFE27A", .4, 8)); point((.45, -.5, z), 25, "#FFC860", .1); [bou((.45 + .16 * math.cos(a), -.14, z + .16 * math.sin(a)), (.45 + .28 * math.cos(a), -.14, z + .28 * math.sin(a)), .010, mat("hika", "#FFE27A", .4, 8)) for a in np.linspace(0, TAU, 10, endpoint=False)]
    lights(1.0); cam((.35, -6.4, 2.1), (-.05, 0, z), 64, 6)
def s_henji(u=.55):
    room("#12304F", "#050F1E", .55, "#0D2740", 0, .3); L = (1000, 5000, 10000); n = 1 + int(u * 2.99)
    for i, v in enumerate(L):
        z = 2.35 - .58 * i; bo(v, (-.15, 0, z), 1.6, (math.pi / 2, 0, 0), "suke"); chip((-.15, -.0, z), 1.55, i < n)
        for j in range(3):      # 返事の波: 棒の右の端から、1つずつ外へ広がる
            q = (u * 2.99 - i) * 1.35 - .16 * j
            if 0 < q < 1: sen([(.72 + .52 * q + .16 * math.cos(a), -.1, z + (.13 + .20 * q) * math.sin(a)) for a in np.linspace(-1.0, 1.0, 20)], .016 * usui(q), mat("he", "#FFD35A", .4, 6)).name = f"he{i}_{j}"
    hyouji(sum(L[:n]), (0, -.25, .58), .95); lights(1.0); [point((-.15, -.5, 2.35 - .58 * i), 7, "#FFC860", .1) for i in range(n)]; cam((.2, -6.6, 2.0), (.03, 0, 1.50), 62, 6)
def s_dakara(u=1.0): room("#1D7484", "#0B3642", .7, "#177083", 0, .5); K = 1.5; hako((0, 0, .08), K); n = yama_("4", u * 3.9, (0, 0, .08), K); hyouji(n, (0, .95, 2.05), 1.0, "#5CF0A0"); nami((0, .60, .45), .3, 3, "#7FE3FF", 1.3); lights(1.2); cam((.25, -6.4, 3.4), (0, .1, 1.0), 76, 7)
def s_owari(u=1.0): room("#16606E", "#0B3440", .65, "#135260", 0, .4); k = 1.95; [bo(1000, (0, 0, z), k, (math.pi / 2, 0, 0), q) for z, q in ((2.25, "take"), (1.5, "shiro"), (.75, "suke"))]; chip((0, 0, .75), 1.9, True); point((0, -.5, .75), 14, "#FFC860", .1); lights(1.0); cam((0, -6.4, 1.8), (0, 0, 1.48), 76, 7)
SH = dict(op=s_op, naka=s_naka, take=s_take, ten=s_ten, ten8=s_ten8, iro=s_iro, omosa=s_omosa, omosa_ng=s_omosa_ng, denki=s_denki, denki_ng=s_denki_ng, ic=s_ic, yudo=s_yudo, henji=s_henji, dakara=s_dakara, owari=s_owari)
if __name__ == "__main__": main(SH, {})

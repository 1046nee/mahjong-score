# -*- coding: utf-8 -*-
"""「点棒は、なぜ読める？」の場面（台本＝daihon_an.py の tenbo・調べたこと＝docs/video-ideas.md「21」）。部品は kagaku3d.py
  CZ_FONT=<Noto Sans JP の太字> bpyvenv/bin/python tools/b3d/tenbo3d.py --shots op,yudo@.7 --size 360x640 --samples 24 --out <フォルダ> --sim <tenbo_sim.py の npz>
点棒の模様と色は tools/table_art.py と同じ（本物の写真で確かめた物）。点数の表示は、箱の中の本数から計算する"""
from kagaku3d import *
from mathutils import Quaternion
from tenbo import goukei, kazu
import takukata as TK
SHIROI = {100: [(x, y, .0106, "k") for x in (-.0417, -.0139, .0139, .0417) for y in (-.0144, .0144)], 1000: [(0, 0, .02, "r")]}
SHIROI[5000] = [(0, 0, .02, "r")] + [(x, y, .0106, "r") for x in (-.036, .036) for y in (-.02, .02)]
SHIROI[10000] = SHIROI[5000] + [(-.0667, 0, .0106, "r"), (.0667, 0, .0106, "r"), (-.133, 0, .019, "k"), (.133, 0, .019, "k")]
MOYO = {**SHIROI, 500: [(x, 0, .0106, "k") for x in (-.0667, -.0333, 0, .0333, .0667)]}
IRO = {10000: "#E02424", 5000: "#F5C400", 1000: "#1F6FD1", 500: "#16A05A", 100: "#F2F2EE"}
def bo(v, p, k=1.0, rot=(0, 0, 0), kind="iro", q=None, f=None):
    """点棒1本（長さ k・x の向き・模様が上と下）。kind: iro＝色・shiro＝白・take＝竹・suke＝すける"""
    f = f or (1.0 if q is not None else 1.65); e = add(bpy.data.objects.new("bo", None)); c = {"iro": lambda: mat("tb" + IRO[v], IRO[v], .3, coat=.4), "shiro": lambda: mat("tbs", "#F6EFDC", .55, coat=.05), "take": lambda: mat("tbt", "#D9A95A", .5), "suke": lambda: glass("tbg" + str(v), IRO[v] if v != 1000 else "#8FC1FF", .9, .03)}[kind](); b = box((0, 0, 0), (1, .09 * f, .055 * f), c, bev=.024 * f, par=e)
    for x, y, r, z in MOYO[v]:
        m = mat("dw", "#FFFFFF", .4) if kind in ("iro", "suke") and v != 100 else mat("dg", "#8D9393", .4) if kind in ("iro", "suke") else mat("d" + z, dict(r="#D8321E", k="#1B2226")[z], .4)
        for s in (-1, 1): tama((x * (1 + (f - 1) * .75), y * f, s * .0272 * f), r * (1 + (f - 1) * .85), m, (1, 1, .12), e)
    e.location = p; e.rotation_euler = Quaternion(q).to_euler() if q is not None else rot; e.scale = (k,) * 3; return e
_F = [None]
def ji(tx, p, size, col="#FFFFFF", emit=0, rot=(math.pi / 2, 0, 0)):
    c = bpy.data.curves.new("ji", "FONT"); _F[0] = bpy.data.fonts.load(os.environ["CZ_FONT"], check_existing=True); c.font = _F[0]; c.body = tx; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .01 * size; c.materials.append(mat("ji" + col + str(emit), col, .4, emit)); o = add(bpy.data.objects.new("ji", c)); o.location = p; o.rotation_euler = rot; return o
def hyouji(n, p, s=1.0, col="#FF4A36"): box(V3(p) + V3((0, .05 * s, 0)), (2.0 * s, .08 * s, .70 * s), mat("hy", "#11181B", .3, coat=.5), bev=.05 * s); ji(f"{n:,}", V3(p) + V3((0, -.005, 0)), .70 * s, col, 6)
def hako(p, k=1.0, col="#CFC8B8"):      # 仕組みを見せる場面の箱。色は、卓の側面とそろえる
    """点棒の箱（手前のかべは、すける）"""
    p = V3(p); m = mat("hako" + col, col, .4, coat=.3); g = glass("hakog", "#DCEFF0", .95, .02); box(p + V3((0, 0, -.04 * k)), (1.44 * k, .94 * k, .08 * k), m, bev=.02); [box(p + V3((s * .69 * k, 0, .20 * k)), (.06 * k, .94 * k, .48 * k), m, bev=.015) for s in (-1, 1)]; box(p + V3((0, .44 * k, .20 * k)), (1.44 * k, .06 * k, .48 * k), m, bev=.015); box(p + V3((0, -.44 * k, .14 * k)), (1.32 * k, .04 * k, .34 * k), g, bev=.01)
def yogosu(e, i):
    """点棒に、サビ色の汚れと、手の汗を付ける"""
    rd = random.Random(40 + i); [tama((rd.uniform(-.44, .44), rd.uniform(-.03, .03), s * .0276), rd.uniform(.016, .034), mat(f"yogo{j % 2}", ("#6E3A1A", "#8E5526")[j % 2], .95), (rd.uniform(1, 1.8), rd.uniform(.6, 1), .10), e) for s in (-1, 1) for j in range(6)]; [tama((rd.uniform(-.4, .4), rd.uniform(-.02, .02), s * .030), .013, glass("ase", "#E8F6FF", .95, .02), (1, 1, .7), e) for s in (-1, 1) for _ in range(3)]
def yama_(n, sec, p, k, kind="iro", yogo=()):
    """物理の計算の、sec 秒の点棒を置く。返すのは、箱に入った分の点数"""
    PP, QQ, Z = butsuri(arg("--sim", ""), n, 3 if n == "4" else 2); P, Q = koma_(PP, QQ, sec * 30); v = Z["v" + n]; [(lambda e, i: yogosu(e, i) if i in yogo else None)(bo(int(a), V3(p) + V3([float(w) for w in x]) * k, k, kind=kind, q=q), i) for i, (a, x, q) in enumerate(zip(v, P, Q))]; return int(sum(int(a) for a, x in zip(v, P) if x[2] < .9))
def chip(p, k=1.0, on=False):
    """棒の中: 細い線のうず（アンテナ）と、小さなチップ"""
    p = V3(p); cu = mat("dou" + str(on), "#FF9A3C", .25, 2.2 if on else .15, metal=.0 if on else .9); [sen([(p.x + sx * (.42 - .022 * i) * k, p.y - .004 * k * i, p.z + sz * (.058 - .008 * i) * k) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .0022 * k, cu, True) for i in range(5)]; box(p, (.075 * k, .03 * k, .052 * k), mat("chip" + str(on), "#FFE08A" if on else "#20282C", .3, 9 if on else 0), bev=.004 * k)
def usui(q): return max(.02, min(1, q / .10, (1 - q) / .22))      # 輪の太さ: 出る時と消える時は細い（いきなり出たり消えたりしない）
def nami(p, u, n=4, col="#7FE3FF", R=2.4, rot=(math.pi / 2, 0, 0)):
    """広がる輪。1つずつ名前を付ける（端まで行った輪と、次に出る輪は、別の物）"""
    for i in range(n): q = (i / n + u) % 1; fuchi(p, .12 + R * q, mat("nm%s%03d" % (col, int(99 * (1 - q))), col, .5, .6 + 5 * (1 - q)), .010 * usui(q), 72, rot).name = f"nami{i}_{int(i / n + u)}"
HAKO13 = [(v, d) for v, n in zip((10000, 5000, 1000, 500, 100), kazu(25000)) for d in range(n)]; SIK = {10000: 0, 5000: 0, 1000: 1, 500: 2, 100: 3}; NAGE = (1, 8, 3, 0, 9, 4, 7, 10, 2, 5, 11, 6, 12)      # 25,000点の13本（赤1・黄2・青4・緑1・白5）と、入れる順
def takubako(u, t0, dt, bara=False, S_=6.6, z=1.25):
    """卓の決まった形の側面（takukata.py）に寄り、点棒が1本ずつ点棒箱に入る。入った分だけ、すぐ上の表示が増える。bara＝しきりを守らず、汚れた棒を入れる"""
    ts = {q: t0 + dt * r for r, q in enumerate(NAGE)}; n = sum(HAKO13[q][0] for q, t in ts.items() if u >= t + .10); L = TK.waku(jibun=n); L.location = (0, .50 * S_, z); L.scale = (S_,) * 3; g = TK.sokumen(L); [setattr(o_, "name", f"tensu{n}") for o_ in g.children if o_.name.startswith("tledkt00") and not o_.name.startswith("tledkt00o")]; f = box((0, .50 * S_, z - .02 * S_), (.76 * S_, .76 * S_, .04 * S_), TK.FELTM, bev=0)
    [tile("z5", (x * .0269 * S_, .50 * S_ - .262 * S_, z + TT * .11 * S_ * (j + .5)), (math.pi, 0, 0), .11 * S_) for x in range(-8, 9) for j in (0, 1)]
    rd = random.Random(12); kazu_ = [0] * 4
    for q in range(13):
        v, d = HAKO13[q]; a = rd.uniform(-.09, .09); r0 = rd.uniform(-1.2, 1.2); x0 = rd.uniform(-.03, .03); sk = SIK[v] if not bara else (0, 2, 3, 1, 2, 0, 3, 1, 1, 0, 2, 3, 2)[q]; d = d if not bara and v != 5000 else d + 1 if not bara else kazu_[sk]; kazu_[sk] += 1
        if u < ts[q]: continue
        h = cl((u - ts[q]) / .10); p_ = TK.bou_iti(sk, d); y = p_ + V3((x0 * (1 - h), .012 * (1 - h), .20 * (1 - h * h))); e = bo(v, y, .078, (0, 0, (a if bara else 0) * h + r0 * (1 - h)), f=1.25); e.parent = g; yogosu(e, q) if bara and q % 3 != 1 else None; nazuke(e, f"nage{q}")
    return n
def s_op(u=.45): room("#16606E", "#0B3440", .65, "#135260", 0, .5); takubako(u, .02, .058); lights(1.1); cam((.0, -6.0, 5.2), (0, .10, .86), 88, 9)
def s_naka(u=.7): room("#143B52", "#071C2A", .6, "#0F3246", 0, .3); z = .95; bo(1000, (0, 0, z), 2.3, (math.pi / 2, 0, 0), "suke"); chip((0, 0, z), 2.2, u > .5); point((0, -.6, z), 12, "#FFC060", .1); [bo(v, (x, y, .05), 1.1, (0, 0, r)) for v, x, y, r in ((100, -.7, .8, .4), (5000, .6, 1.2, -.3), (10000, 0, 1.7, .1), (500, -.5, 2.2, -.2))]; lights(1.2); cam((0, -6, 1.7), (0, 0, .85), 72, 5)
def chochin(p, r, yure=0.0):
    """ちょうちん（赤い紙・骨の輪・上下の黒い口・ふさ）"""
    e = add(bpy.data.objects.new("cho", None)); m = mat("chochin", "#F0452A", .7, 1.6); k = mat("choK", "#1A1212", .5); g = mat("choG", "#E0AE48", .3, metal=.8); tama((0, 0, 0), r, m, (1, 1, 1.12), e)
    for i in range(-3, 4): z = r * 1.12 * i / 4.0; fuchi((0, 0, z), r * math.sqrt(max(0, 1 - (z / (r * 1.12)) ** 2)) * 1.005, mat("choR", "#8E1F12", .7), .010, 48).parent = e
    for s in (-1, 1): cyl((0, 0, s * r * 1.10), r * .42, r * .16, k, 32, .01).parent = e; fuchi((0, 0, s * r * 1.03), r * .43, g, .012, 40).parent = e
    bou((0, 0, r * 1.18), (0, 0, r * 6), .012, k, None, e); [bou((x, 0, -r * 1.18), (x * 1.6, 0, -r * 1.75), .010, mat("fusa", "#E0AE48", .7), None, e) for x in (-.05, 0, .05)]; e.location = p; e.rotation_euler = (0, yure, 0); return e
def s_take(u=.6):
    room("#5A2C1A", "#1C0C08", .7, "#4A2616", 0, .6); w = mat("tutu", "#8E2F22", .4, coat=.4); rd = random.Random(3); C = V3((.35, .3, 0)); cyl(C + V3((0, 0, .55)), .42, 1.1, w, 64, .03); [fuchi(C + V3((0, 0, h)), .43, mat("kin", "#E0AE48", .25, metal=.9), .03) for h in (.12, 1.0)]
    for i in range(11): a, r = rd.uniform(0, TAU), .28 * rd.random() ** .5; b = bo(rd.choice((100, 1000, 5000)), C + V3((r * math.cos(a), r * math.sin(a), 1.05 + rd.uniform(-.06, .12))), 1.15, (0, -math.pi / 2, 0), "take"); b.rotation_euler = (Matrix.Rotation(.18 * math.cos(a), 3, "Y") @ Matrix.Rotation(-.18 * math.sin(a), 3, "X") @ Matrix.Rotation(-math.pi / 2, 3, "Y") @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler()
    b = bo(5000, C + V3((-.05, -.1, 1.45 + .75 * u)), 1.35, (0, 0, 0), "take"); b.rotation_euler = (Matrix.Rotation(-.12, 3, "Y") @ Matrix.Rotation(-math.pi / 2, 3, "Y") @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler(); te(C + V3((-.10, -.02, 2.30 + .75 * u)), 1.0, 0, True); bo(1000, (-.75, -.55, .05), 1.2, (0, 0, .5), "take"); [furuhai(c, (x, -.2 + y, TT * 1.3 / 2), (0, 0, r), 1.3) for c, x, y, r in (("z7", -1.08, .40, .3), ("s1", -.66, .75, -.2))]
    chochin((-1.02, 1.3, 2.75 + .03 * math.sin(u * 5)), .46, .05 * math.sin(u * 4)); point((-1.0, .9, 2.4), 90, "#FFA84A", .3); lights(1.0, "#FFC98A", "#B08AFF"); cam((0, -6.6, 2.0), (-.05, 0, 1.65), 62, 5)
def narabe(L, kind, u=1.0, z0=.55, dz=.52, k=1.75, hi=None): [bo(v, (0, 0, z0 + dz * (len(L) - 1 - i)), k * (1 if hi != v else 1.08), (math.pi / 2, 0, 0), kind) for i, v in enumerate(L)]
POP = lambda t, d=.16: smooth(t / d) * (1 + .22 * math.sin(math.pi * cl(t / (d * 1.8))))      # ぽんと出る大きさ
def ochiru(v, z, t, k, kind, d=.40, h=3.0):
    """上から、くるっと1回まわりながら下りてきて、ぴたっと止まる点棒。t＝動き始めてからの秒"""
    q = cl(t / d); e = 1 - (1 - q) ** 3
    return bo(v, (0, 0, z + h * (1 - e)), k, (math.pi / 2 + TAU * (1 - e), 0, 0), kind) if t > 0 else None
def furutaku():
    """昔の卓（木の天板と、すみの牌）"""
    room("#6B4A28", "#24160C", .7, "#5A3A1E", -1.2, .6); w = mat("furuki", "#7A4A28", .82); box((0, 0, -.12), (7.4, 6.4, .24), w, bev=.05); [box((0, y, .001), (7.4, .012, .006), mat("furuki2", "#5E3A1E", .6), bev=0) for y in (-2.1, -.75, .75, 2.1)]
def ochi_(v, x, y, rz, t, k, d=.32):
    """天板の上へ落ちて、1回だけ小さくはねて止まる点棒"""
    if t <= 0: return None
    f = min(1, t / d); h = 2.6 * (1 - f * f) if f < 1 else .10 * max(0, math.sin(math.pi * min(1, (t - d) / .16))); q = 1 - smooth(t / (d + .16)); return bo(v, (x, y, .0275 * 1.65 * k + h), k, (.9 * q, .35 * q, rz + 1.1 * q), "shiro")
def s_ten(u=.95):
    furutaku(); [ochi_(v, x, y, rz, u * 2.07 - .02 - .17 * i, 2.0) for i, (v, x, y, rz) in enumerate(((10000, -.10, 1.05, .20), (5000, .12, .38, .16), (1000, -.14, -.30, .22), (100, .10, -.98, .17)))]
    [furuhai(c, (x, y, TT * 1.35 / 2), (0, 0, r), 1.35) for c, x, y, r in (("z7", 1.30, 1.25, .5), ("m1", -1.42, -.75, -.3), ("p1", -1.30, 1.55, .2), ("s1", 1.42, -1.25, -.4))]; akarui(); cam((.0, -4.1, 4.6), (0, -.12, 0), 66, 6)
def akarui(): light((-3.4, -3.0, 5.2), (0, 0, 0), 620, "#FFE0B0", 2); light((3.6, -2.4, 3.6), (0, 0, 0), 210, "#FFD2A0", 1.8); light((0, 4, 4), (0, 0, 0), 230, "#FFF1DC", 2)
def s_ten8(u=1.0):
    """赤1つの棒に大きく寄る → 1,000。すべるように、黒8つの棒へ → なのに 100"""
    furutaku(); t = u * 2.97; q = smooth((t - 1.18) / .42); k = 3.3; w = mat("suji_ji", "#FFFFFF", .4, .6); [bo(v, (0, y, .0275 * 1.65 * k), k, (0, 0, .10), "shiro") for v, y in ((1000, 1.35), (100, -1.35))]
    for tx, y, t0 in (("1,000", 1.35, .80), ("100", -1.35, 2.18)):
        if t > t0: o = ji(tx, (.0, y + .62, .28), .62, "#FFFFFF", .5, (.75, 0, 0)); o.scale = (POP(t - t0),) * 3
    [furuhai(c, (x, y, TT * 1.5 / 2), (0, 0, r), 1.5) for c, x, y, r in (("z5", -1.0, .15, .5), ("m1", 1.05, -.15, -.3))]; akarui(); y = lerp(1.35, -1.35, q); cam((.10, y - 2.9, 3.3), (0, y + .22, .05), 66, 5)
def s_iro(u=1.0): room("#1D7484", "#0B3642", .75, "#177083", 0, .45); [(bo(v, (-.46, 0, .62 + .52 * i), 1.42, (math.pi / 2, 0, 0), "iro" if i > 4 - 5.2 * u else "shiro"), ji(f"{v:,}", (.86, 0, .62 + .52 * i), .52, "#FFFFFF", .5)) for i, v in enumerate((100, 500, 1000, 5000, 10000))]; lights(1.1); cam((0, -6.6, 1.8), (.03, 0, 1.52), 72, 7)
def hakari(d, tilt=0.0, n=8800, col="#FF4A36", L=((10000, 0), (5000, 1), (1000, 2))):
    """すけるはかり: ばねが d だけ縮む"""
    z = 1.35 - d; g = glass("hkg", "#DCEFF0", .94, .02); st = mat("hagane", "#8D979C", .28, metal=.9); sp = mat("bane", "#E9EEF0", .2, metal=.95); box((0, 0, .06), (1.9, 1.2, .12), mat("dai", "#1E3A44", .4), bev=.04); sen([(.34 * math.cos(a), .34 * math.sin(a), .14 + (z - .2) * a / (TAU * 7)) for a in np.linspace(0, TAU * 7, 260)], .035, sp); cyl((0, 0, z / 2 + .05), .07, z - .05, st, 32); o = cyl((0, 0, z), .95, .07, g, 96, .02); o.rotation_euler = (0, tilt, 0); q = fuchi((0, 0, z + .04), .95, st, .025, 96, (0, tilt, 0)); [nazuke(bo(v, (.06 * i - .05, -.22 + .22 * i, z + .10 - math.sin(tilt) * .06 * i), 1.35, (0, tilt, .10 * (i - 1))), f"omo{i}") for v, i in L]
    hyouji(n, (0, -.72, .50), .72, col)
OMO = ((10000, .30, .20), (5000, 1.25, .11), (1000, 2.10, .035))      # はかりに落ちる点棒: 点数・落ち始める秒・沈む量（重いほど大きい）
def s_omosa(u=.7):
    """1本ずつ落ちるたびに、重さの分だけ沈んで、数字が増える"""
    room("#2A5C74", "#0B2432", .7, "#1D4A60", 0, .4); t = u * 3.74; FL = .42; d = 0.0; L = []; n = 0
    for i, (v, t0, w) in enumerate(OMO):
        q = t - t0 - FL
        if q >= 0: d += w * (1 - math.exp(-6.5 * q) * math.cos(17 * q)); L.append((v, i)); n += v
    hakari(d, 0, n, L=L)
    for i, (v, t0, w) in enumerate(OMO):
        q = (t - t0) / FL
        if q < 1: h = 2.6 - 2.6 * max(0, q) ** 2; nazuke(bo(v, (.06 * i - .05, -.22 + .22 * i, 1.35 - d + .10 + h), 1.35, (.9 * h / 2.6, 0, .10 * (i - 1) + .8 * h / 2.6)), f"omo{i}") if h < 2.59 else None
    lights(1.0); cam((.3, -6.4, 2.6), (0, 0, 1.12), 66, 6)
DON = (.06, .40, .74)      # 手が、卓をつく瞬間（u）
def s_omosa_ng(u=.46):
    """はかりは、卓がゆれるとまちがえる（正しくは 16,000。のっているのは、前の場面と同じ3本）"""
    room("#5C2A2A", "#200E10", .7, "#4A2020", 0, .45); n = sum(u >= t for t in DON); q = (u - DON[n - 1]) * 2.07 if n else 9.0; A = math.exp(-3.6 * q); hakari(.345 + .085 * A * math.sin(26 * q), .13 * A * math.sin(21 * q), 16000 if A < .16 else (15900, 16100)[int(q * 8) % 2], "#FFB040", ((10000, 0), (5000, 1), (1000, 2)))
    nx = next((t for t in DON if t > u), None); up = 1.0 if not n else smooth((q - .10) / .22); dn = smooth(((u - nx) * 2.07 + .13) / .13) if nx else 0; h = .62 * up * (1 - dn) if nx else .62 * up; te2((1.02, -.52, .19 + h), -math.pi / 2 + .35, .86, "#177083", -1, .10 - .35 * h, 4.2, 1.9)
    w = mat("yure", "#FFB040", .5, 4); [setattr(sen([(s * (1.10 + .12 * j) + .03 * math.sin(26 * q), .1, 1.0 + .3 * i - .15 + (.04 if i % 2 else -.04)) for i in range(4)], .016 * min(1, A * 1.6) + .0004, w), "name", f"yure{s}{j}") for s in (-1, 1) for j in (0, 1)]; lights(.9); cam((.1, -6.4, 2.5), (.08, 0, 1.05), 66, 6)
def kairo(L, sabi=0.0, u=.4, st=None, sp=3.0):
    """金具と金具の間に棒を渡す。値の高い棒ほど、光のつぶがたくさん通る。st＝棒ごとの、電気が流れ始める u・sabi＝サビの大きさ 0〜1（さびると、左でつかえて、少ししか通らない）"""
    cu = mat("kanagu", "#D98A4A", .25, metal=.95); tb = mat("tb_", "#FFE27A", .4, 8); rd = random.Random(5); [box((s * 1.02, 0, 1.42), (.10, .34, 2.3), cu, bev=.03) for s in (-1, 1)]; [box((s * 1.02, .0, .16), (.24, .5, .28), mat("dai", "#1E3A44", .4), bev=.04) for s in (-1, 1)]
    for i, (v, n) in enumerate(L):
        z = .62 + .55 * i; bo(v, (0, 0, z), 1.94, (math.pi / 2, 0, 0), "suke"); P = []; I = []
        for j in range(n):
            r0, y, h, tm = rd.random(), rd.uniform(-.03, .03), rd.uniform(-.05, .05), .02 + .22 * rd.random(); of = st[i] if st else -9; g = r0 + (u - of) * sp; x = g % 1; id_ = j + 1000 * int(g); ue = of + (math.ceil(r0 + (.28 - of) * sp) - r0) / sp
            if g < 1: continue
            if sabi > 0 and j % 6 != 0 and u >= ue: x = min((u - ue) * sp, tm); id_ = j + 900000      # サビのあとに入ってきた粒は、左でつかえて止まる（先に入っていた粒は、そのまま流れきる）
            I.append(id_); P.append(((x - .5) * 2.0, y, z + h))
        P and tsubu(P, .017, tb, ids=I)
        for k in range(44):      # サビ: 金具と棒のつなぎ目に、うすい、ざらざらの皮が広がる
            q = (-1.0 + rd.gauss(.0, .045), -.172 - .010 * rd.random(), z + rd.gauss(0, .075)); r, w_, h_, c = rd.uniform(.016, .042), rd.uniform(.7, 1.7), rd.uniform(.6, 1.4), rd.randrange(3); sabi > .02 and setattr(tama(q, r * sabi, mat(f"sabi{c}", ("#7A3A1C", "#A4551F", "#4E2412")[c], .98), (w_, .22, h_)), "name", f"sabi{i}_{k}")
        for k in range(5): x, d, v_ = rd.uniform(-.62, .62), rd.uniform(.6, 1.2), rd.uniform(.02, .06); sabi > 0 and setattr(tama((x, -.105, z + .03 - v_ * sabi), .026 * d * min(1, sabi * 3), glass("ase", "#E8F6FF", .95, .02), (.8, .7, 1.15)), "name", f"ase{i}_{k}")      # 手の汗
DEN = ((100, 8), (1000, 30), (5000, 80), (10000, 150))
def s_denki(u=.4):
    """下の棒から順に電気が流れて、合計が増える"""
    room("#1C3F5E", "#081726", .6, "#143349", 0, .3); st = (.04, .20, .36, .52); kairo(DEN, 0, u, st); hyouji(sum(v for (v, _), t in zip(DEN, st) if u > t + .10), (0, .7, 3.1), .82); lights(1.0); cam((.3, -6.8, 1.75), (0, 0, 1.68), 68, 7)
def s_denki_ng(u=.7):
    """サビが出て、流れがつかえ、数字がくるう"""
    room("#52291C", "#1C0C0A", .65, "#42200F", 0, .5); r = smooth((u - .16) / .30); kairo(DEN, r, u); hyouji(16100 if u < .36 else (11600, 15100, 6100, 11100, 11600)[min(4, int((u - .36) / .12))], (0, .7, 3.1), .82, "#FFB040"); lights(.75, "#FFC98A"); cam((-.5, -6.6, 1.75), (0, 0, 1.68), 66, 7)
def uzu(p, k, q, on):
    """アンテナの線が、チップの上から左右に伸びて、ぐるっと囲む（中の輪から外の輪へ、少しずつ遅れて。q＝0〜1）"""
    p = V3(p); cu = mat("dou" + str(on), "#FF9A3C", .25, 2.2 if on else .15, metal=.0 if on else .9)
    for i in range(5):
        g = smooth((q - .11 * (4 - i)) / .56); w, h = (.42 - .022 * i) * k, (.058 - .008 * i) * k; y = p.y - .004 * k * i
        if g <= .01: continue
        for s in (-1, 1):
            P = [(0, h), (w, h), (w, -h), (0, -h)]; L = [math.dist(a, b) for a, b in zip(P, P[1:])]; r = g * sum(L); O_ = [P[0]]
            for a, b, l in zip(P, P[1:], L):
                if r <= 0: break
                O_.append(tuple(x + (z - x) * min(1, r / l) for x, z in zip(a, b))); r -= l
            sen([(p.x + s * x, y, p.z + z) for x, z in O_], .0022 * k, cu).name = f"uzu{i}_{s + 1}"
def s_ic(u=.92):
    """青い棒のふたが開く → 砂つぶの中から、小さなチップが飛びこむ → アンテナの線が伸びる"""
    room("#143B52", "#071C2A", .6, "#0F3246", 0, .3); z = 1.25; k = 3.4; t = u * 3.39; op = smooth((t - .85) / .50); h = .09 * 1.65 * k; bl = mat("tb" + IRO[1000], IRO[1000], .3, coat=.4); in_ = mat("naka", "#0E3E78", .6); box((0, .11, z), (k, .12, h), bl, bev=.05); box((0, .055, z), (k * .97, .03, h * .84), in_, bev=.01)
    if op < .999: e = bo(1000, (0, -.05 - .55 * op, z + 2.9 * op), k, (math.pi / 2 - .5 * op, 0, 0)); e.scale = (k, k, k * .55)
    c = smooth((t - 1.62) / .55); p = V3((lerp(.55, 0, c), lerp(-.62, -.02, c), lerp(.22, z, c) + .34 * math.sin(math.pi * c))); on = t > 2.60
    if t > .9: box(p, (.075 * k, .03 * k, .052 * k), mat("chipk" + str(on), "#FFE08A" if on else "#E8B84A", .3, 9 if on else .9), (3.0 * (1 - c), 0, 2.2 * (1 - c)), .004 * k)
    if t > 2.50: uzu((0, .025, z), k * .97, smooth((t - 2.50) / .55), on)
    rd = random.Random(1); m = mat("suna", "#D9B377", .9); P = [(rd.gauss(0, .5), -.5 + rd.gauss(0, .22), .02 + .16 * rd.random() ** 2) for _ in range(1600)]; tsubu(P, .018, m); lights(1.0); point((0, -.8, z + .3), 14, "#FFE0B0", .2); cam((.8, -5.2, 1.7), (.1, 0, 1.02), 82, 5)
def s_yudo(u=.72):
    """点棒の箱の底のコイルから、電波の輪がのぼる → 棒の中の線が受けて、光る"""
    room("#12304F", "#050F1E", .55, "#0D2740", 0, .3); hako((0, .05, .10), 1.35); an = mat("ant", "#FF9A3C", .3, 3); [fuchi((0, .05, .16), r, an, .020, 72) for r in (.16, .26, .36, .46)]; zs = 2.02
    for i in range(5): q = (i / 5 + u * 1.6) % 1; m = mat("nmy%03d" % int(99 * (1 - q)), "#7FE3FF", .5, .8 + 5 * (1 - q)); fuchi((0, .05, .30 + 2.35 * q), .40 + .62 * q, m, .014 * usui(q), 72).name = f"nami{i}_{int(i / 5 + u * 1.6)}"
    on = u > .62; bo(1000, (0, 0, zs), 1.75, (math.pi / 2, 0, 0), "suke"); chip((0, 0, zs), 1.7, on); rd = random.Random(4)
    if on:
        k = smooth((u - .62) / .08); tsubu([(sx * 1.7 * (.42 if j % 2 else rd.uniform(0, .42)), -.05, zs + rd.choice((-1, 1)) * .055 * rd.uniform(.6, 1)) for j in range(70) for sx in (-1, 1)], .012 * k, mat("tb_", "#FFE27A", .4, 8), ids=range(140)); point((0, -.5, zs), 25 * k, "#FFC860", .1); [bou((.16 * math.cos(a), -.14, zs + .16 * math.sin(a)), ((.16 + .13 * k) * math.cos(a), -.14, zs + (.16 + .13 * k) * math.sin(a)), .010, mat("hika", "#FFE27A", .4, 8)) for a in np.linspace(0, TAU, 10, endpoint=False)]
    point((0, -.2, .5), 10, "#FF9A3C", .2); lights(1.0); cam((.35, -6.6, 2.7), (0, 0, 1.22), 70, 6)
BAN = (("0417", 1000), ("0532", 5000), ("0108", 10000))      # 見本の番号と、点数
def s_ban(u=.8):
    """ICチップへ、ぐっと寄る: 中の細かい回路と、覚えている番号 → となりに、番号のちがう棒が3本"""
    room("#143B52", "#071C2A", .6, "#0F3246", 0, .3); b = smooth((u - .50) / .16); kk = lerp(1.0, .50, b); z = lerp(1.50, 2.28, b); e = add(bpy.data.objects.new("bigchip", None)); par = lambda o: setattr(o, "parent", e); kin_ = mat("chipkin", "#E8B84A", .28, .5, metal=.9)
    par(box((0, 0, 0), (1.70, .16, 1.24), mat("chipkuro", "#17252C", .35, coat=.5), bev=.05)); [par(box((sx * .95, 0, (r - 1.5) * .28), (.24, .06, .13), kin_, bev=.015)) for sx in (-1, 1) for r in range(4)]; rd = random.Random(9); ln = mat("kairo", "#2FA0B0", .4, 1.6)
    for r in range(9):
        for sx in (-1, 1): y0 = (r - 4) * .125; x1 = rd.uniform(.50, .62) if abs(y0) < .30 else rd.uniform(.12, .5); par(sen([(sx * .78, -.088, y0), (sx * x1, -.088, y0), (sx * x1, -.088, y0 * .82)], .007, ln))
    n = min(4, int(max(0, u - .14) / .055)); g = ji(BAN[0][0][:max(1, n)], (0, -.095, 0), .92, "#FFE27A", 7); n and par(g); [setattr(g, "hide_render", True)] if not n else None; e.location = (0, 0, z); e.scale = (kk,) * 3; e.rotation_euler = (0, 0, .10 * math.sin(u * 3))
    for i, (no, v) in enumerate((("0417", 1000), ("0418", 1000), ("0419", 1000))):
        q = smooth((u - .54 - .07 * i) / .12)
        if q > .01: x = 2.6 * (1 - q); zz = 1.42 - .46 * i; bo(v, (x - .46, 0, zz), 1.25, (math.pi / 2, 0, 0), "suke"); chip((x - .46, 0, zz), 1.2, True); ji(no, (x + .72, -.05, zz), .52, "#FFE27A", 5)
    lights(1.0); point((-1.6, -1.6, z + 1.2), 30, "#FFE0B0", .2); cam((.25, -6.2, 1.75), (0, 0, 1.36), 76, 7)
def s_henji(u=.55):
    """ICチップが1つずつ目をさまして、番号を電波で返す → 下の読み取り機に、番号がならぶ"""
    room("#12304F", "#050F1E", .55, "#0D2740", 0, .3); n = 1 + int(u * 2.99)
    for i, (no, v) in enumerate(BAN):
        z = 2.35 - .52 * i; bo(v, (-.15, 0, z), 1.6, (math.pi / 2, 0, 0), "suke"); chip((-.15, -.0, z), 1.55, i < n)
        for j in range(3):      # 返事の波: 棒の右の端から、1つずつ外へ広がる
            q = (u * 2.99 - i) * 1.35 - .16 * j
            if 0 < q < 1: sen([(.72 + .52 * q + .16 * math.cos(a), -.1, z + (.13 + .20 * q) * math.sin(a)) for a in np.linspace(-1.0, 1.0, 20)], .016 * usui(q), mat("he", "#FFD35A", .4, 6)).name = f"he{i}_{j}"
    box((0, -.20, .72), (2.1, .08, .50), mat("hy", "#11181B", .3, coat=.5), bev=.05); [ji(BAN[i][0], (-.66 + .66 * i, -.255, .72), .50, "#FFE27A", 6) for i in range(n)]; lights(1.0); [point((-.15, -.5, 2.35 - .52 * i), 7, "#FFC860", .1) for i in range(n)]; cam((.2, -6.6, 2.0), (.03, 0, 1.50), 62, 6)
def s_hyou(u=.8):
    """番号と点数の表: 返ってきた番号の行が、1つずつ光って、下の合計が増える"""
    room("#143B52", "#071C2A", .6, "#0F3246", 0, .3); n = 0 if u < .10 else 1 if u < .28 else 2 if u < .46 else 3; kb = mat("hyban", "#F2EFE6", .5); box((0, .08, 1.80), (2.30, .08, 1.62), kb, bev=.06); ji("番号", (-.62, .03, 2.44), .34, "#4C5B58"); ji("点数", (.52, .03, 2.44), .34, "#4C5B58")
    for i, (no, v) in enumerate(BAN):
        z = 2.12 - .40 * i; on = i < n; now = i == n - 1 and u < .62; box((0, .035, z), (2.12, .03, .34), mat("gyo" + ("n" if now else "o" if on else "f"), "#FFD35A" if now else "#CFE9DE" if on else "#E3E0D6", .5, .6 if now else 0), bev=.03); setattr(ji(no, (-.62, .01, z), .50, "#17373E"), "name", f"bango{i}"); on and (setattr(bou((-.18, .01, z), (.02, .01, z), .012, mat("yaj", "#177083", .5)), "name", f"yaj{i}"), setattr(ji(f"{v:,}", (.52, .01, z), .50, "#17373E"), "name", f"tensu_{i}"))
    q = smooth((u - .62) / .16); t = sum(v for _, v in BAN[:n]) if u >= .62 else 0; hyouji(int(round(t * q / 1000)) * 1000, (0, -.15, .58), .95); lights(1.2); cam((.25, -6.6, 1.95), (.0, 0, 1.45), 62, 7)
def s_card(u=.7):
    """改札の読み取り部に、ICカードがふれる → 輪が広がって光る。カードの中に、ICチップとアンテナ"""
    room("#2A6C7A", "#0B2E38", .65, "#1C5866", 0, .4); a = smooth((u - .10) / .34); on = u > .46; wh = mat("kaisatu", "#DDE4E3", .35, coat=.4); box((0, .3, .50), (1.75, 2.2, 1.0), wh, bev=.14); box((0, -.82, .55), (1.4, .04, .5), mat("kaiS", "#24434B", .5), bev=.02); T = Matrix.Rotation(.24, 3, "X"); C0 = V3((0, -.05, 1.10)); pd = box(C0, (1.24, 1.10, .16), mat("pad" + str(on), "#3BB4E8" if on else "#2B4A57", .3, 2.6 if on else .2), (.24, 0, 0), .10); w = mat("padW", "#EAF7FA", .4, 1.2 if on else .2)
    [setattr(fuchi(C0 + T @ V3((0, 0, .086)), r, w, .012, 64, (.24, 0, 0)), "name", f"padw{k}") for k, r in enumerate((.16, .28, .40))]
    e = add(bpy.data.objects.new("card", None)); cg = glass("cardG", "#5FC7A4", .55, .10); box((0, 0, 0), (1.30, .82, .035), cg, bev=.06).parent = e; cu = mat("cdou" + str(on), "#FF9A3C", .25, 2.4 if on else .15, metal=.0 if on else .9); [setattr(sen([(sx * (.58 - .030 * k), sy * (.34 - .030 * k), .004) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .0065, cu, True), "parent", e) for k in range(4)]; box((.34, .12, .008), (.17, .15, .03), mat("cchip" + str(on), "#FFE08A" if on else "#E8B84A", .3, 7 if on else .4), bev=.01).parent = e
    P = C0 + T @ V3((0, .02, .30)); e.location = P + V3((1.7 * (1 - a), -.5 * (1 - a), 1.35 * (1 - a) - .10 * math.sin(math.pi * cl((u - .42) / .10)))); e.rotation_euler = (.24 + .5 * (1 - a), -.5 * (1 - a), .3 * (1 - a) - .06)
    if on: [setattr(fuchi(C0 + V3((0, 0, .10 + 1.5 * q)), .50 + .75 * q, mat("nmc%03d" % int(99 * (1 - q)), "#7FE3FF", .5, .6 + 5 * (1 - q)), .016 * usui(q), 72), "name", f"namic{k}") for k in range(3) for q in [(u - .46) / .30 - .34 * k] if 0 < q < 1]
    lights(1.15); on and point((0, -.6, 1.6), 14, "#7FD8FF", .2); cam((1.5, -5.8, 3.7), (0, 0, 1.12), 74, 7)
def s_dakara(u=1.0): room("#1D7484", "#0B3642", .7, "#177083", 0, .5); takubako(u, .04, .058, True); nami((0, -.74, .46), .3 + u * .9, 2, "#7FE3FF", .34, (.82, 0, 0)); lights(1.2); cam((.0, -6.0, 5.2), (0, .10, .86), 88, 9)
def s_owari(u=.42):
    """竹の棒 → うしろから白い棒と電波の棒が出てくる → 3本が重なって、同じ形"""
    room("#16606E", "#0B3440", .65, "#135260", 0, .4); k = 1.95; t = u * 3.42; a = smooth((t - .55) / .45); b = smooth((t - 1.70) / .60); g = a * (1 - b); on = t > 2.55; q0 = 1 - (1 - cl(t / .32)) ** 3
    for i, kd in enumerate(("take", "shiro", "suke")): bo(1000, (0, .16 * (i - 1) * -1 * (1 if b > 0 else 1), 1.5 + .75 * (1 - i) * g + (2.6 * (1 - q0) if i == 0 else 0)), k * (1 if i == 0 or a > 0 else .98), (math.pi / 2, 0, 0), kd) if i == 0 or a > .001 else None
    if a > .001: chip((0, -.16, 1.5 - .75 * g), 1.9, on)
    if on: q = (t - 2.55) / .87; fuchi((0, -.16, 1.5), .5 + 1.5 * q, mat("nmo%03d" % int(99 * (1 - q)), "#7FE3FF", .5, .6 + 5 * (1 - q)), .012 * usui(min(.98, q + .08)), 72, (math.pi / 2, 0, 0)).name = "nami_o"
    point((0, -.7, 1.5 - .75 * g), 14 if on else 3, "#FFC860", .1); lights(1.0); cam((0, -6.4, 1.8), (0, 0, 1.48), 76, 7)
SH = dict(op=s_op, naka=s_naka, take=s_take, ten=s_ten, ten8=s_ten8, iro=s_iro, omosa=s_omosa, omosa_ng=s_omosa_ng, denki=s_denki, denki_ng=s_denki_ng, ic=s_ic, ban=s_ban, yudo=s_yudo, henji=s_henji, hyou=s_hyou, card=s_card, dakara=s_dakara, owari=s_owari)
if __name__ == "__main__": main(SH, {})

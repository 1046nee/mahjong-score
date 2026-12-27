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
def hyouji(n, p, s=1.0, col="#FF4A36"): box(V3(p) + V3((0, .05 * s, 0)), (2.0 * s, .08 * s, .70 * s), mat("hy", "#11181B", .3, coat=.5), bev=.05 * s); ji(f"{n:,}", V3(p) + V3((0, -.005, 0)), 1.22 * s, col, 6).name = f"suji{n}"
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
def takubako(u, t0, dt, bara=False, S_=6.6, z=1.25, taka=.20, d_=.10, kiza=0):
    """卓の決まった形の側面（takukata.py）に寄り、点棒が1本ずつ点棒箱に入る。入った分だけ、すぐ上の表示が増える。bara＝しきりを守らず、汚れた棒を入れる"""
    ts = {q: t0 + dt * r for r, q in enumerate(NAGE)}; n = sum(HAKO13[q][0] for q, t in ts.items() if (int(u * kiza + 1e-6) / kiza if kiza else u) >= t + d_); L = TK.waku(jibun=n); L.location = (0, .50 * S_, z); L.scale = (S_,) * 3; g = TK.sokumen(L); [setattr(o_, "name", f"tensu{n}") for o_ in g.children if o_.name.startswith("tledkt00") and not o_.name.startswith("tledkt00o")]; f = box((0, .50 * S_, z - .02 * S_), (.76 * S_, .76 * S_, .04 * S_), TK.FELTM, bev=0)
    [tile("z5", (x * .0269 * S_, .50 * S_ - .262 * S_, z + TT * .11 * S_ * (j + .5)), (math.pi, 0, 0), .11 * S_) for x in range(-8, 9) for j in (0, 1)]
    rd = random.Random(12); kazu_ = [0] * 4
    for q in range(13):
        v, d = HAKO13[q]; a = rd.uniform(-.09, .09); r0 = rd.uniform(-1.2, 1.2); x0 = rd.uniform(-.03, .03); sk = SIK[v] if not bara else (0, 2, 3, 1, 2, 0, 3, 1, 1, 0, 2, 3, 2)[q]; d = d if not bara and v != 5000 else d + 1 if not bara else kazu_[sk]; kazu_[sk] += 1
        if u < ts[q]: continue
        h = cl((u - ts[q]) / d_); p_ = TK.bou_iti(sk, d); y = p_ + V3((x0 * (1 - h), .012 * (1 - h), taka * (1 - h * h) + .012 * abs(math.sin(math.pi * cl((u - ts[q] - d_) / (d_ * .8)))) * (u < ts[q] + d_ * 1.8))); e = bo(v, y, .078, (0, 0, (a if bara else 0) * h + r0 * (1 - h)), f=1.25); e.parent = g; yogosu(e, q) if bara and q % 3 != 1 else None; nazuke(e, f"nage{q}")
    return n
def s_op(u=.45):
    """25,000点分の13本が、いっきに点棒箱へなだれ落ちる。数字は1本ごとに増える。終わりに、1本がはね上がって、こちらへ飛んでくる"""
    room("#16606E", "#0B3440", .65, "#135260", 0, .5); k = smooth((u - .62) / .38); takubako(u, -.09, .034, taka=.62, d_=.15, kiza=13); q = cl((u - .60) / .40)
    if q > 0: p = V3((.42, -.10, 1.05)).lerp(V3((0, -4.35, 4.15)), q ** 1.25) + V3((0, 0, .9 * math.sin(math.pi * q) * (1 - q))); nazuke(bo(1000, p, .52 + .30 * q, (lerp(.7, math.pi / 2 - .62, smooth(q)) + TAU * 1.0 * smooth(q), 0, .5 * (1 - smooth(q)))), "tobi")
    lights(1.1); e = smooth(u / .50); w = smooth((u - .42) / .58); cam((lerp(1.0, -.45, e) + .45 * w, lerp(-5.0, -6.0, e) + .55 * w, lerp(4.4, 5.2, e) - .35 * w), (0, lerp(-.15, .10, e) - .10 * w, lerp(.95, .86, e) + .10 * w), lerp(84, 90, u), 9 if u < .6 else lerp(9, 5, q))
def s_naka(u=.7):
    """飛んできた1本が、目の前で止まる → すけて、中で何かが光る → かくれるように消える"""
    room("#143B52", "#071C2A", .6, "#0F3246", 0, .3); z = 1.25; a = 1 - (1 - cl(u / .28)) ** 3; suke = u > .34; on = .50 < u < .90; rx = math.pi / 2 - .9 * (1 - a); P = (0, -.9 * (1 - a), z + .35 * (1 - a)); nazuke(bo(1000, P, lerp(3.4, 2.4, a), (rx, 0, .25 * (1 - a)), "suke" if suke else "iro"), "naka"); suke and chip((0, 0, z), 2.3, on); f = math.exp(-14 * (u - .34)) if u > .34 else 0
    if on: h = math.sin(math.pi * cl((u - .50) / .40)); point((0, -.6, z), 40 * h, "#FFC060", .1); m = mat("hika", "#FFE27A", .4, 8); [setattr(bou((.22 * math.cos(b_), -.16, z + .22 * math.sin(b_)), ((.22 + .22 * h) * math.cos(b_), -.16, z + (.22 + .22 * h) * math.sin(b_)), .012, m), "name", f"hika{j}") for j, b_ in enumerate(np.linspace(0, TAU, 10, endpoint=False))]
    lights(1.2 + 1.6 * f); cam((lerp(.5, -.15, u), -6, 1.9), (0, 0, 1.12), lerp(70, 78, u), 5)
def chochin(p, r, yure=0.0):
    """ちょうちん（赤い紙・骨の輪・上下の黒い口・ふさ）"""
    e = add(bpy.data.objects.new("cho", None)); m = mat("chochin", "#F0452A", .7, 1.6); k = mat("choK", "#1A1212", .5); g = mat("choG", "#E0AE48", .3, metal=.8); tama((0, 0, 0), r, m, (1, 1, 1.12), e)
    for i in range(-3, 4): z = r * 1.12 * i / 4.0; fuchi((0, 0, z), r * math.sqrt(max(0, 1 - (z / (r * 1.12)) ** 2)) * 1.005, mat("choR", "#8E1F12", .7), .010, 48).parent = e
    for s in (-1, 1): cyl((0, 0, s * r * 1.10), r * .42, r * .16, k, 32, .01).parent = e; fuchi((0, 0, s * r * 1.03), r * .43, g, .012, 40).parent = e
    bou((0, 0, r * 1.18), (0, 0, r * 6), .012, k, None, e); [bou((x, 0, -r * 1.18), (x * 1.6, 0, -r * 1.75), .010, mat("fusa", "#E0AE48", .7), None, e) for x in (-.05, 0, .05)]; e.location = p; e.rotation_euler = (0, yure, 0); return e
def s_take(u=.6):
    room("#5A2C1A", "#1C0C08", .7, "#4A2616", 0, .6); w = mat("tutu", "#8E2F22", .4, coat=.4); rd = random.Random(3); C = V3((.35, .3, 0)); cyl(C + V3((0, 0, .55)), .42, 1.1, w, 64, .03); [fuchi(C + V3((0, 0, h)), .43, mat("kin", "#E0AE48", .25, metal=.9), .03) for h in (.12, 1.0)]
    for i in range(11): a, r = rd.uniform(0, TAU), .28 * rd.random() ** .5; b = bo(rd.choice((100, 1000, 5000)), C + V3((r * math.cos(a), r * math.sin(a), 1.05 + rd.uniform(-.06, .12))), 1.15, (0, -math.pi / 2, 0), "take"); b.rotation_euler = (Matrix.Rotation(.18 * math.cos(a), 3, "Y") @ Matrix.Rotation(-.18 * math.sin(a), 3, "X") @ Matrix.Rotation(-math.pi / 2, 3, "Y") @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler()
    b = bo(5000, C + V3((-.05, -.1, 1.45 + .75 * u)), 1.35, (0, 0, 0), "take"); b.rotation_euler = (Matrix.Rotation(-.12, 3, "Y") @ Matrix.Rotation(-math.pi / 2, 3, "Y") @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler(); te(C + V3((-.10, -.02, 2.30 + .75 * u)), 1.0, 0, True); bo(1000, (-.75, .15, .05), 1.2, (0, 0, .5), "take"); [furuhai(c, (x, -.2 + y, TT * 1.3 / 2), (0, 0, r), 1.3) for c, x, y, r in (("z7", -1.08, .40, .3), ("s1", -.66, .75, -.2))]
    chochin((-1.02, 1.3, 2.75 + .03 * math.sin(u * 5)), .46, .05 * math.sin(u * 4)); point((-1.0, .9, 2.4), 90, "#FFA84A", .3); lights(1.0, "#FFC98A", "#B08AFF"); cam((lerp(.4, -.2, u), -6.8, 1.7), (-.05, 0, 1.10), lerp(55, 59, u), 5)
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
    """赤1つの棒 → 1,000。すべるように、黒8つの棒へ → なのに 100。数字は、声の言葉と同時に出る"""
    furutaku(); t = u * 2.94; q = smooth((t - 1.12) / .34); k = 2.55; [bo(v, (0, y, .0275 * 1.65 * k), k, (0, 0, .06), "shiro") for v, y in ((1000, 1.25), (100, -1.25))]
    for tx, y, t0 in (("1,000", 1.25, .72), ("100", -1.25, 2.12)):
        if t > t0: o = ji(tx, (.0, y + .78, .30), .95, "#FFFFFF", .5, (.75, 0, 0)); o.scale = (POP(t - t0, .10),) * 3; o.name = "su" + tx
    akarui(); y = lerp(1.25, -1.25, q); cam((.10, y - 2.9, 3.5), (0, y + .30, .05), 58, 5)
def s_iro(u=1.0):
    """白い棒に、左から色がざあっと流れて、点数がいっせいに出る（緑だけ、ひと呼吸おくれる）"""
    room("#1D7484", "#0B3642", .75, "#177083", 0, .45); t = u * 1.48
    for i, v in enumerate((100, 500, 1000, 5000, 10000)):
        a = .10 + .05 * (4 - i) + (.22 if v == 500 else 0); q = smooth((t - a) / .22); z = 1.10 + .50 * i; nazuke(bo(v, (-.46, 0, z), 1.42 * (1 + .10 * math.sin(math.pi * q)), (math.pi / 2 + TAU / 2 * q, 0, 0), "iro" if q > .5 and v != 100 else "shiro"), f"iro{v}")
        if q > .5: o = ji(f"{v:,}", (.86, 0, z), .66, "#FFFFFF", .5); o.scale = (POP(t - a - .11, .10),) * 3; o.name = f"iroji{v}"
    lights(1.1); cam((.15 - .3 * u, -6.6, 2.1), (.03, 0, 1.72), 70, 7)
# ---- 3つの読み方: **同じ箱・同じカメラ・同じ3本**（10,000・5,000・1,000＝16,000）。中の仕組みだけが入れかわる ----
SAN = ((10000, .12, .30), (5000, .46, .17), (1000, .80, .08)); FL_ = .30      # 点数・落ち始める秒・重さの方法で沈む深さ
HW, HD, HH, HZ = 1.18, .62, 1.12, .52      # 箱の半分の幅と奥行き・高さ・底の高さ
def yomibako(how, t, ng=False, A=0.0, sabi=0.0, tome=None, prefix=""):
    """how＝omosa（底の板が、ばねごと沈む）・denki（左右の金具に棒がのって、電気が流れる）・ic（底から電波。棒は重なったまま、中のICチップが光る）。t＝秒（ng の時は、もう3本とも入っている）。A＝ゆれ。返すのは、読めている点数"""
    hai_ = mat("hbk", "#4A656F", .4, coat=.3); g = glass("hbg", "#DDF1F3", .95, .02); st = mat("hagane", "#8D979C", .28, metal=.9); N = lambda o, n: setattr(o, "name", prefix + n) or o
    N(box((0, 0, HZ - .30), (2 * HW + .30, 2 * HD + .30, .24), hai_, bev=.06), "dai"); [N(box((s * HW, 0, HZ + HH / 2 - .16), (.05, 2 * HD, HH), g, bev=.01), f"kabe{s}") for s in (-1, 1)]; N(box((0, HD, HZ + HH / 2 - .16), (2 * HW, .05, HH), g, bev=.01), "oku"); N(box((0, -HD, HZ + .06), (2 * HW, .04, .44), g, bev=.01), "mae"); [N(box((s * HW, y, HZ + HH / 2 - .16), (.07, .07, HH + .04), st, bev=.01), f"hasira{s}{y}") for s in (-1, 1) for y in (-HD, HD)]
    d = 0.0; n = 0; P = []
    for i, (v, t0, w) in enumerate(SAN):
        q = 9.0 if ng else t - t0 - FL_
        if q >= 0: n += v; d += w * (1 - (0 if ng else math.exp(-9 * q) * math.cos(20 * q)))
        P.append((i, v, q, cl((t - t0) / FL_) if not ng else 1.0))
    if how != "omosa": d = 0.0
    d += .10 * A; tl = .10 * A
    if how == "omosa":      # 底の板・4本のばね・右の目盛りと針
        zf = HZ + .78 - d; N(box((0, 0, zf), (2 * HW - .16, 2 * HD - .12, .06), mat("sokoita", "#C9D3D6", .3, metal=.7), (0, tl, 0), bev=.02), "ita"); sp = mat("bane", "#FF8A2A", .35, .5)
        for j, (x, y) in enumerate(((-.8, -.36), (.8, -.36), (-.8, .36), (.8, .36))): z1 = zf - .03 - x * tl; N(sen([(x + .16 * math.cos(a), y + .16 * math.sin(a), HZ - .17 + (z1 - HZ + .17) * a / (TAU * 5)) for a in np.linspace(0, TAU * 5, 110)], .032, sp), f"bane{j}")
        X_ = HW + .26; N(box((X_, -.30, HZ + .42), (.06, .10, 1.02), mat("mono", "#F4F1E6", .5), bev=.01), "mono"); [N(box((X_ - .01, -.36, HZ + .02 + .10 * j), (.10 if j % 2 else .17, .02, .014), mat("mmm", "#1B2A30", .5), bev=0), f"me{j}") for j in range(9)]; r_ = mat("hari", "#E8402A", .4, 1.5); N(box((HW + .10, -.37, HZ + .02 + (zf - HZ) * 1.05), (.42, .03, .05), r_, bev=.01), "hari")
        top = lambda i: zf + .085
    elif how == "denki":      # 左右の銅の金具（棒は、金具の上にのる）と、数字へのびる線
        cu = mat("kanagu", "#D98A4A", .25, metal=.95); [N(box((s * 1.0, 0, HZ + .22), (.16, 2 * HD - .14, .66), cu, bev=.03), f"kana{s}") for s in (-1, 1)]; zf = HZ + .55; top = lambda i: zf + .085
        prefix or [N(sen([(s * 1.0, HD - .06, HZ + .50), (s * 1.0, HD + .20, HZ + .9), (s * .80, HD + .24, 2.35)], .022, cu), f"sen{s}") for s in (-1, 1)]; rd = random.Random(7)
        for i in range(3):
            for k in range(26): q = (s_ := 1 if k % 2 else -1) * (1.0 - .085 + rd.gauss(0, .03)); y = -.32 + .32 * i + rd.gauss(0, .05); r = rd.uniform(.016, .040); c = rd.randrange(3); sabi > .02 and N(tama((q, y, zf + .02 + rd.gauss(.03, .03)), r * sabi, mat(f"sabi{c}", ("#7A3A1C", "#A4551F", "#4E2412")[c], .98), (1.2, 1, .8)), f"sabi{i}_{k}")
    elif how in ('nasi', 'kara'): top = lambda i: HZ - .02
    else:      # 底のコイルから、電波の輪がのぼる
        an = mat("antb", "#FF9A3C", .3, .9); N(box((0, 0, HZ - .12), (2 * HW - .10, 2 * HD - .10, .05), mat("kiban", "#0F5A4A", .4), bev=.01), "kiban"); [N(setattr(o, "scale", (1.6, .82, 1)) or o, f"koil{j}") for j, r in enumerate((.16, .27, .38, .49)) for o in [fuchi((0, 0, HZ - .08), r, an, .017, 64)]]; top = lambda i: HZ + (.12, .24, .36)[i]
        for j in range(4): q = (j / 4 + t * .95) % 1; o = N(fuchi((0, 0, HZ + 1.25 * q), .50 + .22 * q, mat("nmy%03d" % int(99 * (1 - q)), "#7FE3FF", .5, .4 + 2.2 * (1 - q)), .012 * usui(q), 72), f"nami{j}_{int(j / 4 + t * .95)}"); o.scale = (1.55, .80, 1)
    if how == 'kara': return 0
    for i, v, q, h in P:
        if h <= 0: continue
        y0 = -.32 + .32 * i; rz = 0.0; rx = 0.0
        if how == "ic": y0, rz, rx = ((-.10, .16, 0), (.12, -.34, 0), (-.02, .55, .0))[i]
        fz = 2.1 * (1 - h * h) + (.07 * abs(math.sin(math.pi * cl(q / .16))) * (0 <= q < .16)); w_ = 1 - h; z = top(i) + fz - (0 if how != "omosa" else 0); on = q >= .06; kd = "iro" if how in ("omosa", "nasi") else "suke"; ry = tl if how == "omosa" else (.05 * (i - 1) if how == "ic" else 0)
        nazuke(bo(v, (0, y0, z), 2.02, (rx + 1.1 * w_, ry, rz + .5 * w_), kd), prefix + f"bou{i}")
        if how == "denki" and q > 0:
            tb = mat("tb_", "#FFE27A", .4, 8); rd = random.Random(20 + i); L_, I_ = [], []
            for j in range({10000: 150, 5000: 80, 1000: 34}[v]):
                r0, yy, zz, k_ = rd.random(), rd.uniform(-.05, .05), rd.uniform(-.03, .03), rd.random(); g_ = r0 + q * 1.5 if not ng else r0 + 9 + t * 1.5; x = g_ % 1
                if not ng and g_ < 1: x = g_ if r0 < 0 else None
                if x is None: continue
                if ng and i == 2 and int(g_) == int(r0 + 9 + 1.725) and (r0 + 9 + 1.725) % 1 > .80: continue      # 青い棒が入った瞬間（1.15秒）に、右の端にいた粒は出さない（1コマだけ光って消える）
                if ng and tome and (tk := tome(k_)) is not None and t >= (tw_ := (math.ceil(r0 + 9 + tk * 1.5) - r0 - 9) / 1.5): x = min((t - tw_) * 1.5, .02 + .10 * k_); g_ = 900 * (x > -1)      # サビが出たあとに入ってきた粒は、左でつかえる（先に入っていた粒は、そのまま流れきる）
                L_.append(((x - .5) * 1.94, y0 + yy, z + .055 + zz)); I_.append(j + 1000 * int(g_))
            L_ and N(tsubu(L_, .017, tb, ids=I_), f"nagare{i}")
        if how == "ic":
            e = add(bpy.data.objects.new(prefix + f"ce{i}", None)); a_ = set(sc.objects); chip((0, 0, 0), 2.0, on); [setattr(o, "parent", e) or N(o, f"chip{i}_{j}") for j, o in enumerate(sorted((o for o in sc.objects if o not in a_), key=lambda o: o.name))]; e.location = (0, y0, z); e.rotation_euler = (rx + 1.1 * w_ - math.pi / 2, ry, rz + .5 * w_); on and point((.0, y0 - .25, z + .30), 3.5 * min(1, (q - .06) / .08), "#FFC860", .1)
    return n
def takuwaku(mae=0.0, yure=0.0):
    """**すけた点棒箱は、全自動卓の側面に埋まっている**（2026-12-27 ユーザーの指定「点棒箱の中で行われているはず」）。箱のまわりを、卓の側面・点数の表示の板・緑の布・牌の山で囲む。mae＝手前の板の濃さ（1 ふつうの卓 → 0 すける）"""
    c = mat("takuC", "#EDE7DA", .42, coat=.25); W_, D0 = HW + .10, -HD - .10; e = add(bpy.data.objects.new("takuwaku", None)); L = [box((s * (W_ + 1.9), .55, .55), (3.8, 2.5, 2.5), c, bev=.09) for s in (-1, 1)] + [box((0, .55, -.42), (2 * W_ + .3, 2.5, 1.0), c, bev=.05), box((0, HD + .55, 1.80), (9.0, .86, 2.4), c, bev=.09)]
    f = mat("nunoG", "#17804E", .95); L += [box((0, HD + 3.6, 2.94), (12, 5.4, .12), f, bev=.02)]; q = 1.05
    for j in (0, 1):
        for i in range(-8, 9): t_ = tile("z5", (i * TW * q * .80 * 1.01, HD + 1.75, 3.0 + TT * q * .8 * (j + .5)), (math.pi, 0, 0), q * .8); L.append(t_)
    if mae > .01: m = mat("maeita%02d" % int(20 * mae), "#EDE7DA", .42, coat=.25); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = mae; L.append(box((0, -HD - .05, HZ + .40), (2 * W_ + .1, .06, 1.62), m, bev=.02))
    for i, o in enumerate(L): o.parent = e; o.name = f"tw{i}"
    e.location = (yure * .05, 0, yure * .03); return e
def heya(c1, c2, *a): room(c1, c2, *a)
YCAM = lambda u=0.0: cam((lerp(.55, .15, u), -6.7, 3.55), (.06, 0, 1.20), 69, 7)      # 3つの読み方で、同じカメラ
def suji(n, col="#FF4A36", z=2.30): hyouji(n, (0, HD + .04, z), .95, col)      # 数字は箱の上（字幕にかからない）
def s_mitsu(u=.8):
    """ふつうの点棒箱（手前の板で、中は見えない）→ 光の線が下りて、板がすうっとすける → 中に、点棒が見える"""
    room("#17424F", "#081E27", .6, "#113642", 0, .4); t = u * 1.72; q = smooth((t - .30) / .75); takuwaku(1 - q); yomibako("nasi", 9.0, True); suji(16000); z = lerp(1.62, .02, cl((t - .25) / .75)); 0 < (t - .25) < .80 and box((0, -HD - .10, z), (2 * HW + .2, .02, .025), mat("hikasen", "#9CF4FF", .4, 9), bev=0).__setattr__("name", "hikasen"); point((0, -1.6, 1.4), 26 * q, "#CFF6FF", .4); lights(1.0); cam((lerp(.9, .55, u), lerp(-7.6, -6.7, smooth(u)), lerp(3.9, 3.55, u)), (.06, 0, lerp(1.30, 1.20, u)), 69, 7)
def s_omosa(u=.7):
    """1本落ちるたびに、底の板が、重さの分だけ沈む → 針が下がって、数字が出る"""
    room("#2A5C74", "#0B2432", .7, "#1D4A60", 0, .4); takuwaku(); suji(yomibako("omosa", u * 2.52)); lights(1.0); YCAM(u)
def s_omosa_ng(u=.46):
    """卓がゆれると、底が上下して、数字が迷う（正しくは 16,000）"""
    room("#5C2A2A", "#200E10", .7, "#4A2020", 0, .45); t = u * 2.02; D_ = (.10, .72, 1.34); m = sum(t >= x for x in D_); q = t - D_[m - 1] if m else 9.0; A = sum(math.exp(-2.8 * (t - x)) * (1 - math.exp(-14 * (t - x))) * math.sin(17 * (t - x)) for x in D_ if t > x); takuwaku(0, A); yomibako("omosa", 9.0, True, A); suji(16000 if not m else (15900, 16100, 15800, 16200)[int(t * 9) % 4], "#FFB040")
    nx = next((x for x in D_ if x > t), None); up = 1.0 if not m else smooth((q - .08) / .20); dn = smooth((t - nx + .12) / .12) if nx else 0; h = .60 * up * (1 - dn); nazuke(te2((1.72, -.95, .20 + h), -2.45, .95, "#177083", 1, .10 - .3 * h, 3.6, .6), "tetsuku"); lights(.9); YCAM(u); c = sc.camera; c.location += V3((.03 * A, 0, .06 * A))
def s_denki(u=.4):
    """棒が左右の金具にのると、光のつぶが中を流れる。高い棒ほど、たくさん流れる。底は、もう沈まない"""
    room("#1C3F5E", "#081726", .6, "#143349", 0, .3); takuwaku(); suji(yomibako("denki", u * 2.55)); lights(1.0); YCAM(u)
def yogore(e, i, k=1.0):
    """点棒の汚れ: 黒ずみ・飲み物のしみ（輪）・指のあと（うず）・手の汗。e＝太さ 1.65 の棒"""
    rd = random.Random(70 + i); C = ("#3A2416", "#5A3A1E", "#241A14"); zt, yf = .0275 * 1.65, -.045 * 1.65
    for j in range(7): x = rd.uniform(-.42, .42); top = j % 2; o = tama((x, rd.uniform(-.045, .045) if top else yf, zt if top else rd.uniform(-.02, .02)), rd.uniform(.032, .060) * k, mat(f"yg{j % 3}", C[j % 3], .97), (rd.uniform(1.1, 2.0), rd.uniform(.5, .9) if top else .07, .07 if top else rd.uniform(.4, .7)), e); o.name = f"yg{i}_{j}"
    x = (-.22, .20, .02)[i % 3]; o = fuchi((x, 0, zt + .001), .040 * k, mat("simi", "#6B4320", .9), .0045, 40); o.parent = e; o.name = f"simi{i}"
    for j, r in enumerate((.010, .017, .024, .031)): o = sen([(x + .27 * (1 if x < 0 else -1) + r * math.cos(a) * .85, r * 1.25 * math.sin(a), zt + .001) for a in np.linspace(.35 * j, .35 * j + 4.7, 22)], .0017, mat("yubi", "#4A3322", .9)); o.parent = e; o.name = f"yubi{i}_{j}"
    for j in range(4): o = tama((rd.uniform(-.4, .4), rd.uniform(-.05, .05), zt + .004), rd.uniform(.008, .014) * k, glass("ase", "#E8F6FF", .95, .02), (1.1, 1, .7), e); o.name = f"ase{i}_{j}"
def gomi(q):
    """箱の底のほこりと、ガラスの手前の手あか"""
    rd = random.Random(9)
    for j in range(26): o = tama((rd.uniform(-1.0, 1.0), rd.uniform(-.5, .5), HZ - .10), rd.uniform(.010, .030) * q, mat(f"yg{j % 3}", "#3A2416", .97), (1.3, 1, .6)); o.name = f"gomi{j}"
def yogobou(k=1.0):
    """箱に入っている3本を、汚す"""
    for i in range(3):
        e = next((o for o in sc.objects if o.name == f"bou{i}"), None)
        if e and k > .02: yogore(e, i, k)
def s_denki_ng(u=.7):
    """手の汗・黒ずみ・しみが、点棒に広がる。金具にはサビ。つぶがつかえて、数字が減っていく"""
    room("#52291C", "#1C0C0A", .65, "#42200F", 0, .5); t = u * 3.3; s_ = smooth((t - .25) / .9); takuwaku(); yomibako("denki", t, True, 0, s_, tome=lambda k_: .45 + .90 * k_ if k_ < .84 else None); yogobou(.35 + .65 * s_); gomi(s_ + .001); f = smooth((t - .75) / .40)      # 汗と黒ずみの付いた青い棒を、手が持ってきて、入れる
    if t < 1.15: K_ = [o for o in sc.objects if o.name == "bou2" or o.name.startswith("nagare2")]; bpy.data.batch_remove(list({c for o in K_ for c in (o, *o.children_recursive)}))
    if t < 1.15: e = bo(1000, V3((-.05, -1.15, 1.98)).lerp(V3((0, .32, HZ + .64)), f), lerp(1.75, 2.02, f), (.95 * (1 - f), 0, .12 * (1 - f)), "iro"); e.name = "mochi"; yogore(e, 2, 1.25)
    k = smooth((t - .95) / .5); k < 1 and nazuke(te2(V3((.98, -1.32, 1.86)).lerp(V3((1.05, .10, HZ + .80)), f) + V3((1.6 * k, -1.8 * k, .5 * k)), math.pi + .55, .62, SODE[0], 1, .10, 6, .9), "motu"); f = 0
    suji(15000 if t < 1.15 else (14800, 13200, 11400, 9300, 7600, 6100)[min(5, int((t - 1.15) / .26))], "#FFB040"); lights(.95, "#FFD9B0"); cam((lerp(.45, .10, u), lerp(-6.7, -5.5, smooth(u)), lerp(3.55, 3.30, u)), (.04, 0, lerp(1.20, 1.16, u)), 69, 7)
def s_ic(u=.92):
    """金具もばねも無い。底から電波の輪がのぼって、重なった棒の中のICチップが、1つずつ光る"""
    room("#0F3E46", "#051A20", .6, "#0C3239", 0, .3); takuwaku(); suji(yomibako("ic", u * 2.76), "#7DFFB0"); lights(.95); YCAM(u)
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
def s_yudo(u=.72):
    """すけた点棒箱の中の1本に寄る。箱の底のコイルから、電波の輪がのぼる → 棒の中の線が受けて、光る"""
    room("#12304F", "#050F1E", .55, "#0D2740", 0, .3); takuwaku(); yomibako("ic", u * 3.78, prefix="yd") if False else yomibako("kara", 9.0, True); an = mat("ant", "#FF9A3C", .3, 3); [fuchi((0, 0, HZ - .06), r, an, .018, 72) for r in (.16, .27, .38, .49)]; zs = 1.34
    for i in range(5): q = (i / 5 + u * 1.9) % 1; m = mat("nmy%03d" % int(99 * (1 - q)), "#7FE3FF", .5, .8 + 5 * (1 - q)); o = fuchi((0, 0, HZ + 1.15 * q), .40 + .30 * q, m, .014 * usui(q), 72); o.name = f"nami{i}_{int(i / 5 + u * 1.9)}"; o.scale = (1.5, .82, 1)
    on = u > .56; bo(1000, (0, -.05, zs), 1.90, (math.pi / 2, 0, 0), "suke"); chip((0, -.05, zs), 1.85, on); rd = random.Random(4)
    if on:
        k = smooth((u - .56) / .08); tsubu([(sx * 1.85 * (.42 if j % 2 else rd.uniform(0, .42)), -.10, zs + rd.choice((-1, 1)) * .055 * rd.uniform(.6, 1)) for j in range(70) for sx in (-1, 1)], .012 * k, mat("tb_", "#FFE27A", .4, 8), ids=range(140)); point((0, -.5, zs), 25 * k, "#FFC860", .1); [bou((.16 * math.cos(a), -.19, zs + .16 * math.sin(a)), ((.16 + .13 * k) * math.cos(a), -.19, zs + (.16 + .13 * k) * math.sin(a)), .010, mat("hika", "#FFE27A", .4, 8)) for a in np.linspace(0, TAU, 10, endpoint=False)]
    point((0, -.2, .7), 10, "#FF9A3C", .2); lights(1.0); w = smooth(u / .5); cam((lerp(.45, .20, u), lerp(-6.2, -5.0, w), lerp(3.4, 2.55, w)), (0, 0, lerp(1.20, 1.10, w)), 69, 6)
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
        if q > .01: x = 1.2 * (1 - q); zz = 1.64 - .38 * i; bo(v, (x - .52, 0, zz), 1.25, (math.pi / 2, 0, 0), "suke"); chip((x - .52, 0, zz), 1.2, True); ji(no, (x + .62, -.05, zz), .80, "#FFE27A", 5)
    lights(1.0); point((-1.6, -1.6, z + 1.2), 30, "#FFE0B0", .2); cam((.25, -6.2, 1.75), (0, 0, 1.36), 76, 7)
def s_henji(u=.55):
    """箱の中の3本のICチップが、1つずつ目をさまして、番号を電波で返す → 上の表示に番号がならぶ → 点数に変わって、合計が出る"""
    room("#12304F", "#050F1E", .55, "#0D2740", 0, .3); takuwaku(); yomibako("kara", 9.0, True); t = u * 2.74; g = t / .62; n = min(3, 1 + int(g)); owa = t > 2.10
    for i, (no, v) in enumerate(BAN):
        z = 1.62 - .42 * i; bo(v, (-.20, -.05, z), 1.50, (math.pi / 2, 0, 0), "suke"); chip((-.20, -.05, z), 1.45, i < n)
        for j in range(3):      # 返事の波: 棒の右の端から、1つずつ外へ広がる
            q = (g - i) * 1.35 - .16 * j
            if 0 < q < 1: sen([(.60 + .40 * q + .14 * math.cos(a), -.15, z + (.12 + .16 * q) * math.sin(a)) for a in np.linspace(-1.0, 1.0, 20)], .016 * usui(q), mat("he", "#FFD35A", .4, 6)).name = f"he{i}_{j}"
    if owa: suji(16000, "#7DFFB0")
    else: box((0, HD + .09, 2.30), (2.1, .08, .66), mat("hy", "#11181B", .3, coat=.5), bev=.05); [setattr(ji(BAN[i][0], (-.66 + .66 * i, HD + .035, 2.30), .72, "#FFE27A", 6), "name", f"ban{i}") for i in range(n)]
    lights(1.0); [point((-.2, -.5, 1.62 - .42 * i), 7, "#FFC860", .1) for i in range(n)]; cam((lerp(.35, .10, u), -6.0, 3.1), (.03, 0, 1.36), 69, 6)
def s_hyou(u=.8):
    """番号と点数の表: 3つの行が、ぱぱぱっと光って、合計が、どんと出る"""
    room("#143B52", "#071C2A", .6, "#0F3246", 0, .3); t = u * 3.09; n = sum(t >= x for x in (.45, .75, 1.05)); kb = mat("hyban", "#F2EFE6", .5); box((0, .08, 2.12), (2.60, .08, 1.80), kb, bev=.06); ji("番号", (-.68, .03, 2.80), .56, "#4C5B58"); ji("点数", (.62, .03, 2.80), .56, "#4C5B58")
    for i, (no, v) in enumerate(BAN):
        z = 2.42 - .46 * i; on = i < n; now = i == n - 1 and t < 1.7; box((0, .035, z), (2.40, .03, .41), mat("gyo" + ("n" if now else "o" if on else "f"), "#FFD35A" if now else "#CFE9DE" if on else "#E3E0D6", .5, .5 if now else 0), bev=.03); setattr(ji(no, (-.68, .01, z), .84, "#17373E"), "name", f"bango{i}"); on and (setattr(bou((-.20, .01, z), (.02, .01, z), .014, mat("yaj", "#177083", .5)), "name", f"yaj{i}"), setattr(ji(f"{v:,}", (.62, .01, z), .84, "#17373E"), "name", f"tensu_{i}"))
    q = smooth((t - 1.75) / .20); hyouji(16000 if t > 1.75 else 0, (0, -.15 - .55 * math.sin(math.pi * q), .78), 1.12); lights(1.2); cam((lerp(.45, .05, u), -6.8, 2.1), (.0, 0, 1.62), 64, 7)
def s_card(u=.7):
    """改札の読み取り部に、ICカードがふれる → 輪が広がって光る。カードの中に、ICチップとアンテナ"""
    room("#2A6C7A", "#0B2E38", .65, "#1C5866", 0, .4); a = smooth((u - .10) / .34); on = u > .46; wh = mat("kaisatu", "#DDE4E3", .35, coat=.4); box((0, .3, .50), (1.75, 2.2, 1.0), wh, bev=.14); box((0, -.82, .55), (1.4, .04, .5), mat("kaiS", "#24434B", .5), bev=.02); T = Matrix.Rotation(.24, 3, "X"); C0 = V3((0, -.05, 1.10)); pd = box(C0, (1.24, 1.10, .16), mat("pad" + str(on), "#3BB4E8" if on else "#2B4A57", .3, 2.6 if on else .2), (.24, 0, 0), .10); w = mat("padW", "#EAF7FA", .4, 1.2 if on else .2)
    [setattr(fuchi(C0 + T @ V3((0, 0, .086)), r, w, .012, 64, (.24, 0, 0)), "name", f"padw{k}") for k, r in enumerate((.16, .28, .40))]
    e = add(bpy.data.objects.new("card", None)); cg = glass("cardG", "#5FC7A4", .55, .10); box((0, 0, 0), (1.30, .82, .035), cg, bev=.06).parent = e; cu = mat("cdou" + str(on), "#FF9A3C", .25, 2.4 if on else .15, metal=.0 if on else .9); [setattr(sen([(sx * (.58 - .030 * k), sy * (.34 - .030 * k), .004) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .0065, cu, True), "parent", e) for k in range(4)]; box((.34, .12, .008), (.17, .15, .03), mat("cchip" + str(on), "#FFE08A" if on else "#E8B84A", .3, 7 if on else .4), bev=.01).parent = e
    P = C0 + T @ V3((0, .02, .30)); e.location = P + V3((1.7 * (1 - a), -.5 * (1 - a), 1.35 * (1 - a) - .10 * math.sin(math.pi * cl((u - .42) / .10)))); e.rotation_euler = (.24 + .5 * (1 - a), -.5 * (1 - a), .3 * (1 - a) - .06)
    if on: [setattr(fuchi(C0 + V3((0, 0, .10 + .85 * q)), .50 + .45 * q, mat("nmc%03d" % int(99 * (1 - q)), "#7FE3FF", .5, .6 + 5 * (1 - q)), .016 * usui(q), 72), "name", f"namic{k}") for k in range(3) for q in [(u - .46) / .30 - .34 * k] if 0 < q < 1]
    lights(1.15); on and point((0, -.6, 1.6), 14, "#7FD8FF", .2); cam((1.5, -5.8, 3.4), (0, 0, .66), 66, 7)
def s_dakara(u=1.0):
    """同じ箱・同じカメラ。汚れた棒が重なったまま、卓に手がぶつかって、ゆれる。でも、数字は 16,000 のまま動かない"""
    room("#1D7484", "#0B3642", .7, "#177083", 0, .5); t = u * 2.46; q = t - .55; A = (math.exp(-2.8 * q) * (1 - math.exp(-14 * q)) * math.sin(17 * q)) if q > 0 else 0.0; takuwaku(0, A); a_ = set(sc.objects); yomibako("ic", t, True); yogobou(); gomi(1.0); e = add(bpy.data.objects.new("yure", None)); [setattr(o, "parent", e) for o in list(sc.objects) if o not in a_ and o.parent is None and o != e]; e.location = (.06 * A, 0, .03 * A); e.rotation_euler = (0, .03 * A, 0); suji(16000, "#7DFFB0"); up = smooth((q - .10) / .25); h = .60 * up + .6 * (1 - smooth((q + .16) / .16)) * (q < 0); nazuke(te2((1.72 + .5 * up, -.95 - .4 * up, .20 + h), -2.45, .95, "#177083", 1, .10 - .3 * h, 3.6, .6), "tetsuku"); lights(1.1); YCAM(u); c = sc.camera; c.location += V3((.03 * A, 0, .05 * A))
def s_owari(u=.42):
    """木の机に、竹の棒・白い棒・青い棒が、上から順に、ことんと置かれる。最後の1本は、ころがってきて止まる → すけて、中のICチップが光る"""
    furutaku(); t = u * 3.35; k = 2.35; h_ = .0275 * 1.65 * k
    for v, y, t0, kd in ((1000, 1.35, -.06, "take"), (1000, .45, .42, "shiro")):
        q = t - t0
        if q > 0: f = min(1, q / .22); h = 1.5 * (1 - f * f) + .05 * abs(math.sin(math.pi * cl((q - .22) / .12))) * (q < .34); nazuke(bo(v, (0, y, h_ + h), k, (0, .10 * (1 - f), .10 * (1 - f)), kd), "ow" + kd)
    q = cl((t - .92) / .62); e = 1 - (1 - q) ** 2; on = t > 2.35
    if t > .92: y = lerp(-2.6, -.45, e); w = h_ * 1.35; an = (y + .45) / w * .62; nazuke(bo(1000, (0, y, h_ + .03 * abs(math.sin(2 * an)) * (1 - e)), k, (round(an / math.pi) * math.pi * 0 - an, 0, .05 * (1 - e)), "suke" if on else "iro"), "owic")
    if on: a_ = set(sc.objects); chip((0, 0, 0), 2.3, True); c = add(bpy.data.objects.new("owce", None)); [setattr(o, "parent", c) for o in list(sc.objects) if o not in a_ and o.parent is None and o != c]; c.location = (0, -.45, h_ + .02); c.rotation_euler = (-math.pi / 2, 0, 0); point((0, -.7, .7), 16 * smooth((t - 2.35) / .15), "#FFC860", .15)
    akarui(); cam((lerp(.5, .0, u), -4.3, 5.0), (0, .28, 0), lerp(58, 63, u), 6)
SH = dict(op=s_op, naka=s_naka, take=s_take, ten8=s_ten8, iro=s_iro, mitsu=s_mitsu, omosa=s_omosa, omosa_ng=s_omosa_ng, denki=s_denki, denki_ng=s_denki_ng, ic=s_ic, ban=s_ban, yudo=s_yudo, henji=s_henji, hyou=s_hyou, card=s_card, dakara=s_dakara, owari=s_owari)
if __name__ == "__main__": main(SH, {})

# -*- coding: utf-8 -*-
"""ばらばらにできる全自動卓の模型（架空の形。メーカー名・機種名は出さない）。「全自動卓の、50年」（shinka3d.py）と、人の出る場面（hitob3d.py）で同じ物を使う。
xmas3d.py の部品だけで作るので、読む側が先に X（xmas3d）を用意する。大きさは、外がわの幅 3.6・天板の高さ HT・牌は KT 倍
  B = build()              … 部品の名前 → 親（empty）。親を動かすと、部品ごと動く
  bara(B, u)               … u＝0 で組み上がった形、1 でばらばら（縦に並ぶ）。同じ u なら、いつも同じ形"""
import math, random
import xmas3d as X
from mathutils import Vector as V3, Matrix
KT = .41; W, HT = 3.6, 2.05; TAU = math.tau; tw, tl, tt = X.TW * KT, X.TL * KT, X.TT * KT; WALL = 1.02      # WALL＝卓の真ん中から山まで
SIRO = lambda: X.mat("tkW", "#EEF1EF", .32, coat=.45); KURO = lambda: X.mat("tkK", "#1E2A31", .38, coat=.2); MIDORI = lambda: X.mat("tkG", "#177A55", .92); HAG = lambda: X.mat("tkS", "#9FAAB0", .26, metal=.92); DOU = lambda: X.mat("tkC", "#D98A4A", .25, metal=.95); DAI = lambda: X.mat("tkO", "#F0A21C", .35, coat=.4)
TENB = ((10000, "#E02424"), (5000, "#F5C400"), (1000, "#1F6FD1"), (500, "#16A05A"), (100, "#F2F2EE"))
def _e(n): return X.add(X.bpy.data.objects.new(n, None))
def _rot(o, a): o.rotation_euler = (0, 0, a); return o
def _into(e, f):
    old = set(X.bpy.data.objects); f()
    for o in [o for o in X.bpy.data.objects if o not in old]:
        if o.parent is None and o is not e: o.parent = e
    return e
def haguruma(p, r, h, m, n=16, axis=None):
    """歯車（歯・穴・輪）"""
    e = _e("gear"); X.cyl((0, 0, 0), r, h, m, 48, .006).parent = e; X.cyl((0, 0, 0), r * .30, h * 1.5, HAG(), 24, .004).parent = e
    for i in range(n): a = TAU * i / n; X.box((math.cos(a) * r * 1.06, math.sin(a) * r * 1.06, 0), (r * .20, r * .19, h * .92), m, (0, 0, a), .004, e)
    for i in range(5): a = TAU * i / 5; X.cyl((math.cos(a) * r * .63, math.sin(a) * r * .63, h * .5), r * .15, h * .06, KURO(), 20, 0).parent = e
    e.location = p; e.rotation_euler = axis or (0, 0, 0); return e
def moto_(p, rot=(0, 0, 0), k=1.0): e = _e("motor"); X.cyl((0, 0, 0), .15, .30, HAG(), 32, .02).parent = e; X.cyl((0, 0, .17), .155, .06, DAI(), 32, .01).parent = e; X.cyl((0, 0, .26), .035, .16, HAG(), 16, .004).parent = e; [X.box((0, s * .11, -.18), (.05, .02, .07), DOU(), bev=.003, par=e) for s in (-1, 1)]; e.location = p; e.rotation_euler = rot; e.scale = (k,) * 3; return e
def neji(p, k=1.0, rot=(0, 0, 0)):
    e = _e("neji"); X.cyl((0, 0, .06), .045, .035, HAG(), 6, .004).parent = e; X.cyl((0, 0, -.02), .020, .15, HAG(), 14, .002).parent = e; [setattr(X.cyl((0, 0, -.075 + .022 * i), .025, .007, HAG(), 14, 0), "parent", e) for i in range(6)]; e.location = p; e.rotation_euler = rot; e.scale = (k,) * 3; return e
def coil(p, r=.17, h=.34, n=9, on=False, rot=(0, 0, 0)):
    """電磁石（銅の線を巻いた、鉄の棒）"""
    e = _e("coil"); X.cyl((0, 0, 0), r * .62, h * 1.16, HAG(), 32, .01).parent = e; cu = X.mat("tkCu" + str(on), "#E08A42", .25, .5 if on else 0, .9, .3); [X.cyl((0, 0, s * h * .55), r * 1.08, h * .09, KURO(), 40, .01).__setattr__("parent", e) for s in (-1, 1)]
    for i in range(n): o = X.add(X.bpy.data.objects.new("wa", X.bpy.data.meshes.get(f"wa{r:.3f}") or _wa(r, h / n * .56))); o.data.materials.clear(); o.data.materials.append(cu); o.location = (0, 0, (i - (n - 1) / 2) * h / n); o.parent = e
    e.location = p; e.rotation_euler = rot; return e
def _wa(r, t):
    import bmesh; me = X.bpy.data.meshes.new(f"wa{r:.3f}"); V, F, a, b = [], [], 40, 8
    for i in range(a):
        for j in range(b): p, q = TAU * i / a, TAU * j / b; V.append(((r * .84 + t * math.cos(q)) * math.cos(p), (r * .84 + t * math.cos(q)) * math.sin(p), t * math.sin(q))); F.append((i * b + j, ((i + 1) % a) * b + j, ((i + 1) % a) * b + (j + 1) % b, i * b + (j + 1) % b))
    me.from_pydata(V, [], F); me.shade_smooth(); return me
def sara(n=46, seed=3, k=1.0):
    """回る皿（ふちへ下がる円すい）と、羽根・まざっている牌"""
    e = _e("sara"); m = X.mat("tkSara", "#5C8FA8", .35, coat=.3); X.cyl((0, 0, -.05), 1.06, .05, m, 96, .02).parent = e; X.cyl((0, 0, .02), 1.02, .10, m, 96, .01, .30).parent = e; rd = random.Random(seed); P = []
    L = _fuchi(1.06, .035, m); L.parent = e; X.cyl((0, 0, .15), .20, .13, DAI(), 48, .02, .10).parent = e; [X.box((math.cos(a) * .42, math.sin(a) * .42, .12), (.50, .05, .08), DAI(), (0, .10, a), .012, e) for a in [TAU * q / 3 for q in range(3)]]
    for _ in range(4000):
        r, a = .92 * rd.random() ** .5, rd.uniform(0, TAU); q = (r * math.cos(a), r * math.sin(a))
        if r > .30 and all((q[0] - b[0]) ** 2 + (q[1] - b[1]) ** 2 > .020 for b in P): P.append(q)
        if len(P) >= n: break
    for i, (x, y) in enumerate(P): t = X.tile(rd.choice(("p1", "s7", "m3", "z6", "z7", "p8", "s3", "m9", "z1", "z5")), (x, y, .17 - .10 * math.hypot(x, y) + rd.uniform(0, .05)), (rd.choice((0, math.pi)) + rd.uniform(-.3, .3), rd.uniform(-.3, .3), rd.uniform(0, TAU)), KT); t.parent = e
    return e
def _fuchi(r, t, m, n=96):
    c = X.bpy.data.curves.new("fu", "CURVE"); c.dimensions = "3D"; c.bevel_depth = t; c.bevel_resolution = 3; s = c.splines.new("POLY"); s.points.add(n - 1); [setattr(q, "co", (r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), 0, 1)) for i, q in enumerate(s.points)]; s.use_cyclic_u = True; c.materials.append(m); return X.add(X.bpy.data.objects.new("fu", c))
def roller(p, a, k=1.0):
    """磁石のローラー（黒い輪に、磁石の板が2色）"""
    e = _e("roll"); X.cyl((0, 0, 0), .15, .25, KURO(), 40, .01).parent = e; [X.cyl((0, 0, s * .135), .165, .02, DAI(), 40, .004).__setattr__("parent", e) for s in (-1, 1)]; [X.box((math.cos(q) * .145, math.sin(q) * .145, 0), (.03, .055, .21), X.mat("tkM" + str(i % 2), ("#36C2E8", "#F2F6F8")[i % 2], .3, .4 if i % 2 == 0 else 0, .2), (0, 0, q), .004, e) for i, q in enumerate([TAU * j / 10 for j in range(10)])]
    e.location = p; e.rotation_euler = (math.pi / 2, 0, a); e.scale = (k,) * 3; return e
def yama(e=None, back="z5", n=17, seed=0, lift=0.0, faces=None):
    """1辺の山（17枚・2段。裏が上）。席 0 の向き"""
    e = e or _e("yama")
    for i in range(n):
        for j in range(2): o = X.tile(back, ((i - 8) * tw * 1.004, 0, tt * (j + .5) + lift), (math.pi, 0, 0), KT); o.parent = e
    return e
def waku(led=(25000,) * 4, on=True, ji=None, furui=False):
    """上のわく（4辺。ななめの面に、点数の表示と点棒の箱）"""
    e = _e("waku"); H = W / 2; b = .40; w = X.mat("tkFuru", "#B98A52", .45, coat=.3) if furui else SIRO(); k = KURO()      # furui＝初めのころの卓（木目の茶色・表示も点棒の箱も無い）
    for s in range(4):
        f = _rot(_e(f"waku{s}"), s * math.pi / 2); f.parent = e; X.box((0, -H + b / 2 - .02, -.055), (W + .02 if s % 2 == 0 else W - 2 * b + .06, b, .15), w, bev=.05, par=f); X.box((0, -H + b + .0, .015), (W - 2 * b + .1, .05, .04), k, bev=.01, par=f)
        if furui: X.box((0, -H - .012, -.17), (1.70, .05, .06), X.mat("tkFuru2", "#7C5630", .5), (.30, 0, 0), .02, f); continue
        X.box((0, -H - .012, -.17), (1.70, .05, .26), k, (.30, 0, 0), .02, f); X.box((-.42, -H - .045, -.165), (.62, .03, .17), X.mat("tkL0", "#0B1114", .25, coat=.6), (.30, 0, 0), .012, f)
        for j, (v, c) in enumerate(TENB): X.box((.16 + .135 * j, -H - .050, -.165), (.085, .03, .17), X.mat("tkT" + c, c, .35, coat=.3), (.30, 0, 0), .008, f)
        if ji and on: o = ji(f"{led[s]:,}", (-.42, -H - .064, -.171), .215, "#FF4A36", 7, (math.pi / 2 + .30, 0, 0)); o.parent = f
    return e
def nuno(ana=True):
    """緑の天板（山の口が4つ・真ん中に四角い穴）"""
    e = _e("nuno"); g = MIDORI(); h = W / 2 - .38; X.box((0, 0, -.03), (2 * h, 2 * h, .06), g, bev=.012, par=e)
    if ana: [X.box((R @ V3((0, -WALL, .002))), (17 * tw + .10, tl + .07, .006), KURO(), (0, 0, s * math.pi / 2), .002, e) for s in range(4) for R in (Matrix.Rotation(s * math.pi / 2, 3, "Z"),)]; [X.box((R @ V3((0, -WALL, .006))), (17 * tw + .05, tl + .02, .006), X.mat("tkG2", "#12664A", .9), (0, 0, s * math.pi / 2), .002, e) for s in range(4) for R in (Matrix.Rotation(s * math.pi / 2, 3, "Z"),)]
    return e
PIP = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, y) for y in (-1, 0, 1)] + [(1, y) for y in (-1, 0, 1)]}
def sai(p, a=.17, rot=(0, 0, 0), top=1):
    """サイコロ（向かい合う面の合計は7・赤は1の目だけ）。top＝上の目"""
    e = _e("sai"); X.box((0, 0, 0), (a, a, a), X.mat("tkSai", "#FBF8F0", .25, coat=.6), bev=a * .16, par=e); S = {1: (2, 3), 2: (3, 1), 3: (1, 2), 4: (2, 1), 5: (1, 3), 6: (3, 2)}[top]; F = (((0, 0, 1), top), ((0, 0, -1), 7 - top), ((0, -1, 0), S[0]), ((0, 1, 0), 7 - S[0]), ((1, 0, 0), S[1]), ((-1, 0, 0), 7 - S[1]))
    for n, v in F:
        n = V3(n); u = V3((0, 0, 1)) if abs(n.z) < .5 else V3((0, 1, 0)); r = u.cross(n); m = X.mat("tkPr", "#D8321E", .35) if v == 1 else X.mat("tkPk", "#14191C", .35)
        for x, y in PIP[v]: o = X.tama(n * a * .497 + r * x * a * .25 + u * y * a * .25, a * (.17 if v == 1 else .10), m, (1, 1, 1), e); o.rotation_euler = n.to_track_quat("Z", "Y").to_euler(); o.scale = (1, 1, .16)
    e.location = p; e.rotation_euler = rot; return e
def chuo(dome=True, sais=((-.13, .02, .5, 3), (.13, -.03, -.35, 5)), h=0.0, furui=False):
    """真ん中: 黒い台・ボタン・すけるケースの中のサイコロ"""
    if furui: e = _e("chuo"); X.cyl((0, 0, .015), .46, .05, KURO(), 64, .015).parent = e; X.cyl((0, 0, .05), .30, .02, X.mat("tkFuru2", "#7C5630", .5), 64, .01).parent = e; X.cyl((.0, -.38, .05), .045, .03, X.mat("tkB#F0A21C", "#F0A21C", .3, .6), 24, .01).parent = e; [sai((x, y, .085), .165, (0, 0, r), v).__setattr__("parent", e) for x, y, r, v in ((-.62, .30, .5, 3), (-.40, .52, -.35, 5))]; return e      # ふたとボタンだけ。サイコロは、卓の上へ手でふる
    e = _e("chuo"); X.box((0, 0, .02), (.98, .98, .07), KURO(), bev=.03, par=e); X.cyl((0, 0, .06), .36, .03, X.mat("tkTr", "#E8EEF0", .6), 64, .01).parent = e
    for s in range(4): R = Matrix.Rotation(s * math.pi / 2, 3, "Z"); [setattr(X.cyl(R @ V3((x, -.42, .065)), .045, .035, X.mat("tkB" + c, c, .3, .6), 24, .01), "parent", e) for x, c in ((-.10, "#F0A21C"), (.10, "#2FB5C4"))]
    for x, y, r, v in sais: sai((x, y, .16 + h), .165, (0, 0, r), v).parent = e
    if dome: g = _suke("tkDome", "#F4FCFD", 1.0, 1.03); o = X.tama((0, 0, .06), .37, g, (1, 1, .82), e); _hanbun(o)
    return e
def _suke(name, col, a, ior=1.08):
    m = X.mat(name, col, .02); b = m.node_tree.nodes["Principled BSDF"].inputs; b["Transmission Weight"].default_value = a; b["IOR"].default_value = ior; return m
def _hanbun(o):
    """玉を、上半分だけにする"""
    import bmesh; me = o.data.copy(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context="VERTS"); bm.to_mesh(me); bm.free(); o.data = me
def dou():
    """胴（下へ細くなる白い箱。上はあいている）"""
    import bmesh; e = _e("dou"); a, b, h = 1.02, W / 2 - .06, .86; V = [(sx * q, sy * q, z) for q, z in ((a, 0), (b, h)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = [(0, 3, 2, 1)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]; me = X.bpy.data.meshes.new("dou"); me.from_pydata(V, [], F); me.materials.append(SIRO()); me.materials.append(KURO()); o = X.add(X.bpy.data.objects.new("dou_", me)); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .06; m.offset = 1; m.material_offset = 1; m.material_offset_rim = 0; q = o.modifiers.new("b", "BEVEL"); q.width = .03; q.segments = 3; o.parent = e; return e
def ashi():
    e = _e("ashi"); k = KURO(); X.box((0, 0, .06), (2.3, .42, .12), k, bev=.05, par=e); X.box((0, 0, .06), (.42, 2.3, .12), k, bev=.05, par=e); X.box((0, 0, .56), (.62, .62, .96), k, bev=.05, par=e); [setattr(X.cyl((x, y, .0), .10, .06, HAG(), 24, .01), "parent", e) for x, y in ((1.0, 0), (-1.0, 0), (0, 1.0), (0, -1.0))]; return e
def kiban():
    """電気の板（緑の板に、黒い部品と金の線）"""
    e = _e("kiban"); X.box((0, 0, 0), (1.15, .82, .035), X.mat("tkPcb", "#0E7A5F", .4, coat=.4), bev=.01, par=e); rd = random.Random(4); g = X.mat("tkAu", "#F2C14E", .3, .15, .8)
    [X.box((x, y, .045), s, KURO(), bev=.006, par=e) for x, y, s in ((-.30, .12, (.30, .30, .06)), (.14, .20, (.22, .14, .05)), (.36, -.16, (.18, .30, .05)), (-.10, -.24, (.26, .10, .05)))]; [X.box((rd.uniform(-.5, .5), rd.uniform(-.35, .35), .021), (rd.uniform(.08, .30), .012, .008), g, (0, 0, rd.choice((0, math.pi / 2))), 0, e) for _ in range(34)]; [setattr(X.cyl((x, y, .08), .035, .13, X.mat("tkCap" + c, c, .4), 20, .006), "parent", e) for x, y, c in ((.44, .28, "#3B6FD0"), (.34, .32, "#3B6FD0"), (-.50, -.28, "#D8322B"))]; [X.tama((x, .34, .035), .018, X.mat("tkLed" + c, c, .4, 6), (1, 1, 1), e) for x, c in ((-.12, "#5CF0A0"), (-.04, "#FFB03A"))]; return e
# ---- 組み立て: 名前 → (組んだ時の場所, ばらした時の場所, ばらした時の回り) ----
OKI = {"ashi": ((0, 0, 0), (0, 0, -.55), .10), "dou": ((0, 0, 1.02), (0, 0, .78), -.10), "kiban": ((.0, -.30, 1.14), (-1.30, -.55, 2.10), .5), "sara": ((0, 0, 1.36), (0, 0, 2.62), .9), "nuno": ((0, 0, HT), (0, 0, 4.02), -.16), "waku": ((0, 0, HT), (0, 0, 4.72), .14), "chuo": ((0, 0, HT), (0, 0, 5.52), .5)}
for _i in range(4):
    _a = _i * math.pi / 2; _c, _s = math.cos(_a), math.sin(_a); _r = lambda x, y, c=_c, s=_s: (c * x - s * y, s * x + c * y)
    OKI[f"yama{_i}"] = ((*_r(0, -WALL), HT + .004), (*_r(0, -1.30), 3.40), 0.0); OKI[f"roll{_i}"] = ((*_r(0, -.98), 1.46), (*_r(.25, -1.62), 2.72 + .10 * (_i % 2)), .8); OKI[f"moto{_i}"] = ((*_r(.70, -.62), 1.22), (*_r(1.10, -1.25), 1.52 + .16 * (_i % 2)), 1.4)
    OKI[f"gear{_i}"] = ((*_r(.42, -.42), 1.10), (*_r(.62, -.80), 1.98 + .12 * (_i % 2)), 2.2); OKI[f"coil{_i}"] = ((*_r(.95, -.10), 1.24), (*_r(1.62, .30), 2.12 + .18 * (_i % 3)), 1.0)
for _i in range(18): _a = TAU * _i / 18; _q = random.Random(_i + 40); OKI[f"neji{_i}"] = ((1.5 * math.cos(_a), 1.5 * math.sin(_a), HT - .12), ((1.75 + .45 * _q.random()) * math.cos(_a + .3), (1.75 + .45 * _q.random()) * math.sin(_a + .3), _q.uniform(.4, 5.9)), _q.uniform(2, 5))
def build(led=(25000,) * 4, ji=None, dome=True, furui=False, on=True):      # on＝点数の表示が光っている
    B = {"ashi": ashi(), "dou": dou(), "kiban": kiban(), "sara": sara(), "nuno": nuno(), "waku": waku(led, on, ji, furui), "chuo": chuo(dome, furui=furui)}
    for i in range(4): a = i * math.pi / 2; e = _e(f"y{i}"); yama().parent = e; B[f"yama{i}"] = e; B[f"roll{i}"] = _into(_e(f"r{i}"), lambda: roller((0, 0, 0), a)); B[f"moto{i}"] = _into(_e(f"m{i}"), lambda: moto_((0, 0, 0))); B[f"gear{i}"] = _into(_e(f"g{i}"), lambda: haguruma((0, 0, 0), (.24, .17)[i % 2], .07, (DOU(), DAI())[i % 2], (18, 13)[i % 2])); B[f"coil{i}"] = _into(_e(f"c{i}"), lambda: coil((0, 0, 0), .13, .26, 8))
    for i in range(18): B[f"neji{i}"] = _into(_e(f"n{i}"), lambda: neji((0, 0, 0), 1.15))
    bara(B, 0); return B
JUN = lambda n: dict(ashi=.0, dou=.04, kiban=.10, sara=.14, nuno=.24, waku=.28, chuo=.32).get(n, .06 + .20 * (sum(map(ord, n)) * 37 % 100) / 100)      # 部品ごとの、動き出しのずれ
def bara(B, u, t=0.0, taiki=True):
    """u＝ばらけた割合（0〜1）。はじけて飛び出し、空気のあらさで、ふわっと止まる（速さが指数で落ちる）。t＝浮いている間の、ゆっくりした回り"""
    for n, e in B.items():
        a, b, r = OKI[n]; v = max(0.0, min(1.0, (u * 1.35 - JUN(n)) / 1.0)); k = (1 - math.exp(-4.2 * v)) / (1 - math.exp(-4.2)); y0 = {"yama": int(n[-1]) * math.pi / 2}.get(n[:-1], 0) if n[-1].isdigit() else 0
        p = V3(a).lerp(V3(b), k); h = math.sin(math.pi * k) * .10; sm = n[:4] in ("neji", "gear", "moto", "coil"); w = math.sin(t * 1.3 + JUN(n) * 40) * .035 * k if taiki else 0; e.location = p + V3((0, 0, h + w)); e.rotation_euler = ((r * .8 * k + .25 * t * k) if sm else (.02 * math.sin(t + JUN(n) * 30) * k), (r * .5 * k + .18 * t * k) if sm else 0, y0 + r * k + (.12 * t * k if not n.startswith("yama") else 0))

# -*- coding: utf-8 -*-
"""「麻雀が日本に来るまで」の場面（台本＝daihon_an.py の tabi・調べたこと＝docs/video-ideas.md「8」）。締め（ap_end）は、ほかの動画と共通なので、ここには無い
  bpyvenv/bin/python tools/b3d/tabi3d.py --shots op,fuda@.7 --size 360x640 --samples 24 --out <フォルダ>
**主役は、どの場面でも、羽の生えた1枚の「一索」**（鳥の牌）。左から入り、右へ抜ける。材料だけが、紙の札 → 骨と竹 → 今の牌、と変わる。うしろに、金の「旅の線」を引く"""
from kagaku3d import *
from tori3d import tori as _tori
import tenbo3d as TB, takumodel as TM
bo = TB.bo
RX = lambda a: Matrix.Rotation(a, 3, "X"); RY = lambda a: Matrix.Rotation(a, 3, "Y"); RZ = lambda a: Matrix.Rotation(a, 3, "Z")
C34 = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]
def iro(a, b, k): a, b = a.lstrip("#"), b.lstrip("#"); k = cl(k); return "#" + "".join(f"{int(round(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), k))):02X}" for i in (0, 2, 4))
def kugiri(u, *K):
    """K＝(u, 値) の並び。間は、ゆっくり始まって、ゆっくり止まる"""
    if u <= K[0][0]: return K[0][1]
    for (a, p), (b, q) in zip(K, K[1:]):
        if u <= b: return p + (q - p) * smooth((u - a) / (b - a))
    return K[-1][1]
def michi(u, *K):
    """K＝(u, (x, y, z)) の並びを、なめらかに通る道（とちゅうで止まらない）"""
    T = [k[0] for k in K]; P = [V3(k[1]) for k in K]; u = cl(u, T[0], T[-1]); i = next(j for j in range(len(T) - 1) if u <= T[j + 1]); h = T[i + 1] - T[i]; s = (u - T[i]) / h
    v = lambda j: V3((0, 0, 0)) if j in (0, len(T) - 1) and False else (P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]) / (T[min(j + 1, len(T) - 1)] - T[max(j - 1, 0)])
    return P[i] * (2 * s ** 3 - 3 * s * s + 1) + v(i) * h * (s ** 3 - 2 * s * s + s) + P[i + 1] * (3 * s * s - 2 * s ** 3) + v(i + 1) * h * (s ** 3 - s * s)
def akari(C=(0, 0, 0), s=1.0, k=1.0, warm="#FFE2B8", cool="#BFE6FF"):
    C = V3(C); [light(C + V3(p) * s, C, e * k * s * s, c, z * s) for p, e, c, z in (((-4, -5, 5.2), 520, warm, 2.6), ((4.6, -4, 2.4), 260, cool, 2.2), ((1, 5, 4.4), 330, "#FFFFFF", 2))]
# ---- 主役: 羽の生えた一索 ----
KW, KL = .235, .37      # 紙の札の大きさ（牌より細長い）
def fuda_mesh(c="s1"):
    """紙の札（うすい紙に、一索の鳥）。表は +Z"""
    n = c + "kami"
    if n not in X3._T:
        X, Y, d, col = omote(c, (110, 150)); h, w = d.shape; base = np.array(hx("#E9D7A6")[:3]); C = np.where((d > .22)[..., None], np.clip(col, 0, 1) ** 2.2 * .90, base); V = np.stack([X * .90, Y * 1.02, np.full_like(X, .0072)], -1).reshape(-1, 3); I = np.arange(h * w).reshape(h, w); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); k = len(V)
        B = [(sx * KW / 2, sy * KL / 2, z) for z in (-.006, .006) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; G = [(0, 3, 2, 1), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]; me = bpy.data.meshes.new("kami_" + c); me.from_pydata(V.tolist() + B, [], F.tolist() + [tuple(k + q for q in f) for f in G])
        ca = me.color_attributes.new("iro", "FLOAT_COLOR", "POINT"); A = np.concatenate([C.reshape(-1, 3), np.tile(base, (8, 1))]); ca.data.foreach_set("color", np.concatenate([A, np.ones((len(A), 1))], -1).astype(np.float32).ravel()); m = mat("kamiiro", "#E9D7A6", .85); nt = m.node_tree; q = nt.nodes.new("ShaderNodeVertexColor"); q.layer_name = "iro"; nt.links.new(q.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); me.materials.append(m); X3._T[n] = me
    return n
def furu(c): o = furuhai(c, (0, 0, -90)); bpy.data.objects.remove(o, do_unlink=True); return c + "furu"
def pai(p, M, k=2.4, kind="ima", tag="pai"):
    """1枚の一索（材料だけが変わる）。kind＝ima 今の牌・furu 骨と竹・kami 紙の札"""
    e = add(bpy.data.objects.new(tag, None)); e.location = p; e.rotation_euler = (M @ RX(math.pi / 2)).to_euler(); e.scale = (k,) * 3; kd = kind if isinstance(kind, dict) else {kind: 1.0}
    for n, g in kd.items(): o = tile(fuda_mesh() if n == "kami" else furu("s1") if n == "furu" else "s1", (0, 0, 0), (0, 0, 0), max(.001, g)); o.name = f"{tag}_{n}"; o.parent = e
    return e
_V = [V3((0, 0, 0))]
def TO(F, u): _V[0] = (F(min(1, u + .015)) - F(max(0, u - .015))) / .03; return F(u)      # 道 F の u の所。進む向きも、おぼえておく（鳥の頭の向き）
def shu(p, M, k=2.4, kind="ima", hane=1.0, t=0.0, tag="shu", hiraki=None, kubi=(0, 0), mae=.75):
    """主役＝一索の牌からぬけ出した、本物の鳥（tori3d.py。2026-12-31 ユーザーの指定「平面ではなく、本当の鳥みたいに」）。p＝鳥の真ん中・k 大きさ（前の、羽の生えた牌と同じ決め方）・hane 1＝飛ぶ／.5 より下＝立つ。頭は、進む向きへ（少しだけ、こちらへ向ける）"""
    f = smooth((hane - .5) / .4); v = _V[0].copy(); _V[0] = V3((0, 0, 0)); sp = v.length; v.z *= .45; d = (v / max(1e-6, sp)) * min(1, sp / 1.2) + V3((0, -mae, 0)); d.z *= f; d.normalize(); y = -d; x = y.cross(V3((0, 0, 1))).normalized(); z = x.cross(y); R = Matrix((x, y, z)).transposed(); q = k * .40
    c = V3(p) - z * lerp(TL * k / 2, .74 * q, f); return _tori(c, R @ RY(cl(-v.x * .10, -.35, .35) * f), max(.001, q), hiraki=(.10 * f + .16 * (1 - f)) if hiraki is None else hiraki, tobi=f, hane=f, mai=.12 + .72 * math.sin(t), kubi=kubi, t=t * .16, name=tag)
def ato(F, u, d=.20, r=.018, n=30, k=1.0):
    """旅の線: 主役の通ったあとに、だんだん細くなる金の線"""
    P = [F(max(0, u - d * i / n)) + V3((0, .06, 0)) for i in range(n)]; o = sen(P, r, mat("tabisen", "#FFC94A", .5, 5)); [setattr(p, "radius", max(.001, (1 - i / (n - 1)) * k)) for i, p in enumerate(o.data.splines[0].points)]; o.name = "tabisen"; return o
def T(name, c, p, M=None, k=1.0):
    """名前つきの牌。M＝向き（単位行列で、寝かせて表が上）"""
    o = tile(c, p, (0, 0, 0), k); o.name = name
    if M: o.rotation_euler = M.to_euler()
    return o
TATSU = RX(math.pi / 2)      # 立てて、表を手前へ
def wa(name, p, r, h, m, rot=(0, 0, 0)):
    """広がって消える輪。h＝進み 0〜1"""
    o = fuchi(p, max(.001, r * smooth(h * 1.2)), m, .022 * max(.001, math.sin(math.pi * cl(h))), 64, rot); o.name = name; return o
def ochi(t, h=1.4, n=.10):
    """落ちて、小さく1回はねる高さ。t＝0 で h・1 で床"""
    if t <= 0: return h
    if t < 1: return h * (1 - t * t)
    q = (t - 1) / .5; return n * 4 * q * (1 - q) if q < 1 else 0.0
FUDE = lambda tx, p, s, m, rot=(0, 0, 0), par=None: _fude(tx, p, s, m, rot, par)
def _fude(tx, p, s, m, rot, par):
    c = bpy.data.curves.new("fude", "FONT"); c.font = bpy.data.fonts.load(os.environ.get("CZ_FUDE") or os.environ["CZ_FONT"], check_existing=True); c.body = tx; c.size = s; c.align_x = "CENTER"; c.align_y = "CENTER"; c.materials.append(m); o = add(bpy.data.objects.new("fude", c)); o.location = p; o.rotation_euler = rot; o.parent = par; return o
# ---- 1 はじまり: 今の手牌から、一索が飛び出して、紙の札になる ----
TE14 = ("m2", "m3", "m4", "p4", "p5", "p6", "s1", "s2", "s3", "s7", "s8", "s9", "z7", "z7")      # 二三四・四五六・一二三・七八九・中中（始めと終わりで同じ手）
KT_ = 1.0; XT = lambda i: (i - 6.5) * TW * KT_ * 1.03; HERO = 6
def ima_taku():
    """緑の卓と、ほかの3辺の山（裏向き・2段）"""
    box((0, 0, -.20), (9, 9, .40), TM.MIDORI(), bev=0); k = .80
    for s, n in ((0, 17), (1, 13), (3, 15)):
        for i in range(n):
            for j in (0, 1): T(f"yama{s}_{i}_{j}", "z5", V3((0, 2.0, 0)) + RZ(s * math.pi / 2) @ V3(((i - 8) * TW * k * 1.01, 1.72, TT * k * (j + .5))) + V3((0, .3, 0)), RZ(s * math.pi / 2) @ RX(math.pi), k)
def s_op(u=.4):
    """手の中の一索が、同じ場所のまま 今の牌 → 骨と竹の牌 → 紙の札 とさかのぼる → 札の絵から、本物の鳥が飛び出す（牌には、絵が残らない）"""
    s = u * OPS; q = smooth((s - 1.75) / 1.6); sora(iro("#0A2F3A", "#2A150A", smooth((s - .5) / 1.1)), iro("#1D7484", "#8A5A2C", smooth((s - .5) / 1.1)), .75, False); ima_taku(); A, B, C_ = .62, 1.24, 1.86
    for i, c in enumerate(TE14):
        if i != HERO: T(f"te{i}", c, (XT(i), 0, TL * KT_ / 2), RX(-.14) @ TATSU, KT_)
    pon = lambda a: math.exp(-max(0, s - a) * 9) * math.sin(max(0, s - a) * 26) * (s > a); h = .12 + .30 * smooth(s / .3); k = 2.0 * (1 + .10 * (pon(A) + pon(B))); P = V3((XT(HERO), -.42, .52 + h * .6 + .05 * (pon(A) + pon(B)))); kd = "ima" if s < A else "furu" if s < B else "kami"; g_ = 1 - smooth((s - C_ - .7) / .5); mei = RZ(.16 * math.sin(s * 2.2)) @ RX(-.06)
    if s < C_: pai(P, mei, k, kd)
    elif g_ > .01: o = T("nuke", "z5", P, mei @ RX(math.pi / 2), k * g_)      # 絵がぬけて、まっ白
    F = lambda v: michi(v, (0, tuple(P)), (.16, (P.x + .15, -1.15, 1.45)), (.42, (-.25, -1.45, 1.80)), (.72, (.10, -1.60, 1.95)), (1.0, (1.0, -1.4, 2.7))); v = cl((s - C_ + .06) / (OPS - C_ + .06))
    if s > C_ - .06: shu(TO(F, v), None, lerp(1.0, 2.8, smooth(v / .22)), hane=.5 + .5 * smooth(v / .10), t=s * 11, hiraki=lerp(.9, .12, smooth((v - .10) / .25))); ato(lambda x: F(x), v, .30)
    g = mat("hikaru_op", "#FFD98A", .5, 4)
    for j, a in enumerate((A, B, C_)): wa(f"wa{j}", P + V3((0, .15, 0)), .62 + .25 * (j == 2), (s - a) / .45, g, (math.pi / 2, 0, 0))
    akari((0, -.6, .9), 1.0, 1.0); z_ = smooth((s - 1.7) / 1.5); cam((lerp(XT(HERO) - .20, .5, z_), lerp(-3.7, -6.4, z_), lerp(1.15, 2.2, z_)), (lerp(XT(HERO), 0, z_), -.5, lerp(.74, 1.35, z_)), lerp(80, 60, z_), 6)
OPS = 4.04      # 始めの場面の秒（声の長さで決まる）
# ---- 2 400年ほど前の、紙の札 ----
def lampu(p, u, k=1.0):
    """油の灯り（小さな皿と、ゆれる火）"""
    p = V3(p); d = mat("touki", "#6B4A32", .7); cyl(p + V3((0, 0, .04 * k)), .20 * k, .08 * k, d, 32, .02); cyl(p + V3((0, 0, .36 * k)), .05 * k, .58 * k, d, 24); cyl(p + V3((0, 0, .68 * k)), .13 * k, .10 * k, d, 32, .01, .24 * k); f = tama(p + V3((0, 0, .86 * k)), .075 * k, mat("hi", "#FFB64A", .5, 22), (1, 1, 2.0 + .22 * math.sin(u * 21))); f.name = "hi"; point(p + V3((0, -.12, .95 * k)), 75 * k * k * (1 + .07 * math.sin(u * 17)), "#FFB45C", .10)
def mafuda(name, i, e):
    """昔の札の絵: 銭（丸）・ひもに通した銭（棒）・萬の字。1枚の親 e に付ける。大きさは KW×KL の2.2倍"""
    s = 2.2; w, h = KW * s, KL * s * 1.15; b = box((0, 0, 0), (w, h, .012), mat("fudagami" + str(i % 3), ("#E9D7A6", "#E2CC96", "#EEDDB2")[i % 3], .85), bev=.004, par=e); b.name = name; ink, red = mat("sumi", "#2A2018", .8), mat("shu_", "#A8342A", .7); fr = [box((x, y, .0065), d, ink, bev=0, par=e) for x, y, d in ((0, h / 2 - .03, (w - .05, .010, .003)), (0, -h / 2 + .03, (w - .05, .010, .003)), (w / 2 - .03, 0, (.010, h - .05, .003)), (-w / 2 + .03, 0, (.010, h - .05, .003)))]; g = i % 3; n = i // 3 % 5 + 1
    [setattr(tama((-w / 2 + .075, h / 2 - .10 - .075 * j, .008), .030, (red, ink, mat("ai", "#2C5A6E", .8))[g], ((1, 1, .1), (.5, 1.2, .1), (1.1, .6, .1))[g], e), "name", f"{name}i{j}") for j in range(1 + n % 3)]      # 左上の、小さな印（扇に開いた時に、ここだけ見える）
    if g == 0: [fuchi((0, h * (.30 - .15 * j), .009), .055, red if j % 2 else ink, .010, 24).__setattr__("parent", e) for j in range(n)]
    elif g == 1: [box((-.10 + .10 * (j % 3), h * (.22 - .34 * (j // 3)), .008), (.030, .22, .004), ink if j % 2 else red, bev=0, par=e) for j in range(n)]
    else: FUDE("一二三四五"[n - 1], (0, h * .25, .008), .27, ink, (0, 0, 0), e); FUDE("萬", (0, -h * .10, .008), .30, red, (0, 0, 0), e)
def s_fuda(u=.6):
    room("#3A2010", "#0D0705", .35, "#5A3218", 0, .75); lampu((-1.25, .75, 0), u, 1.5); lampu((1.45, 1.2, 0), u + .3, 1.3); op = smooth((u - .10) / .42); N = 40; O = V3((0, .25, -.35))
    for i in range(N):      # 40枚が、扇に開く。まん中は、主役の入る所
        a = ((i - (N - 1) / 2) / (N - 1)) * 2.45 * op; e = add(bpy.data.objects.new(f"ogi{i}", None)); up = .10 * math.sin(math.pi * cl((u * 1.7 - .75 - i / N * .55) / .25)); R = RX(-.16) @ RY(a); e.rotation_euler = (R @ TATSU).to_euler(); e.location = O + R @ V3((0, -.0065 * i, 1.36 + up)); mafuda(f"fd{i}", i, e)
    F = lambda v: michi(v, (0, (-1.7, -.9, 1.7)), (.15, (-.6, -1.2, 1.95)), (.46, (.05, -.85, 1.52)), (.70, (.02, -.85, 1.40)), (.86, (.25, -1.0, 1.75)), (1.0, (1.5, -1.2, 2.35)))
    shu(TO(F, u), RZ(.35 * math.cos(u * 5)) @ RY(kugiri(u, (0, .30), (.4, 0), (.8, 0), (1, .35))), 2.6, "kami", kugiri(u, (0, 1), (.42, 1), (.52, .55), (.72, .55), (.82, 1)), u * 34); ato(F, u, .22)
    rd = random.Random(3)
    for j in range(6):      # 「遊んでいた」: 札が、つぎつぎに出される
        x, y, r = -.95 + .38 * j + rd.uniform(-.05, .05), -1.0 + rd.uniform(-.16, .16), rd.uniform(-.4, .4); t = (u - .52 - .06 * j) / .15; q = smooth(t); e = add(bpy.data.objects.new(f"da{j}", None)); e.location = (x * lerp(.4, 1, q), lerp(-.35, y, q), .015 + .012 * j + lerp(1.0, 0, q) + .35 * math.sin(math.pi * q)); e.rotation_euler = (1.3 * (1 - q), 0, r + 1.2 * (1 - q)); e.scale = (max(.001, .62 * smooth(t / .3)),) * 3; mafuda(f"daf{j}", j * 4 + 1, e)
    light((-3, -5, 4), (0, 0, 1), 420, "#FFC98A", 2); light((3, -4, 2), (0, 0, 1), 120, "#8FB0FF", 2); cam((lerp(.5, -.3, u), -6.6, 2.7), (0, 0, 1.02), 62, 7)
# ---- 3 索子は、ひもに通したお金 ----
def zeni(p, r, m, name, par=None, seg=28):
    """まん中に四角い穴のあいた、昔のお金（軸は Z）"""
    k = "zeni_%.4f" % r
    if k not in X3._T:
        n = 32; h = r * .11; q = r * .26; A = [(r * math.cos(TAU * i / n + math.pi / 4), r * math.sin(TAU * i / n + math.pi / 4)) for i in range(n)]; B = [(lambda a: (q * math.cos(a) / max(abs(math.cos(a)), abs(math.sin(a))), q * math.sin(a) / max(abs(math.cos(a)), abs(math.sin(a)))))(TAU * i / n + math.pi / 4) for i in range(n)]; C = [(x * .82, y * .82) for x, y in A]; L = [(A, -h), (A, h), (C, h), (C, h * .55), (B, h * .55), (B, -h * .55), (C, -h * .55), (C, -h)]; me = bpy.data.meshes.new(k); me.from_pydata([(x, y, z) for P, z in L for x, y in P], [], [(i + n * a, (i + 1) % n + n * a, (i + 1) % n + n * ((a + 1) % 8), i + n * ((a + 1) % 8)) for a in range(8) for i in range(n)]); me.materials.append(m); me.name = k; X3._T[k] = me
    o = add(bpy.data.objects.new(name, X3._T[k])); o.location = p; o.parent = par; return o
def s_zeni(u=.6):
    room("#7A5A24", "#241505", .6, "#8A6A35", 0, .8); K = 6.0; z = TL * K / 2 + .02; T("s6", furu("s6"), (0, .55, z), RX(-.06) @ TATSU, K); kin, midori, him = mat("dou_", "#D79A3C", .30, metal=.85), mat("take_", "#2C8F5B", .45, coat=.3), mat("himo", "#B8322B", .7); YF = .55 - TT * K / 2 - .02
    for i in range(6):      # 六索の棒が、手前へ飛び出して、ひもに通した銭の束になる
        c, r = i % 3 - 1, i // 3; b = V3((c * .37, YF, z + (.42 if r == 0 else -.42))); g = smooth((u - .12 - .02 * i) / .18); hen = smooth((u - .34 - .025 * i) / .20); p = b + V3((c * .30 * g, -.85 * g, (.12 if r == 0 else -.02) * g)); yr = .10 * math.sin(u * 11 + i) * hen; e = add(bpy.data.objects.new(f"taba{i}", None)); e.location = p; e.rotation_euler = (0, yr, .5 * hen); nuke = smooth((u - .70) / .1) if i == 5 else 0
        o = cyl((0, 0, 0), .105, .70, midori, 24, .03); o.parent = e; o.name = f"bou{i}"; o.scale = ((max(.001, g * (1 - hen)),) * 2 + (max(.001, g),)); hm = bou((0, 0, -.50), (0, 0, .50), .022, him, None, e); hm.name = f"himo{i}"; hm.scale = (max(.001, hen),) * 3; mu = fuchi((0, 0, .54), .06, him, .018, 24, (math.pi / 2, 0, 0)); mu.parent = e; mu.name = f"musu{i}"; mu.scale = (max(.001, hen),) * 3
        for j in range(9):
            q = smooth((hen - j * .05) / .55); rt = cl((u - .66 - .022 * (8 - j)) / .30) if i == 5 else 0      # 右下の1本は、ひもがほどけて、銭がころがる
            if rt <= 0: s_ = zeni((0, 0, -.34 + .085 * j), .165, kin, f"zeni{i}_{j}", e); s_.scale = (max(.001, q),) * 3; s_.rotation_euler = (0, 0, j * .8)
            else: w = p + V3((0, 0, -.34 + .085 * j)); y1 = -1.25 - .10 * j; h = max(.165, lerp(w.z, .165, cl(rt * 3.0) ** 2)); fx = smooth(rt * 1.05) * (-(.45 + .22 * j) if j % 2 else .06 * j); s_ = zeni((w.x + fx, lerp(w.y, y1, smooth(rt * 2)), h), .165, kin, f"zeni{i}_{j}"); s_.rotation_euler = (RZ(.15 * (j - 4)) @ RY(fx / .165) @ RX(math.pi / 2 * smooth(rt * 4))).to_euler()
    ztop = TL * K + .02; F = lambda v: michi(v, (0, (-1.7, -.2, 2.0)), (.20, (-.5, .3, ztop + .75)), (.34, (-.35, .5, ztop + .42)), (.52, (.10, .3, ztop + .52)), (.68, (.85, -.55, 1.25)), (.80, (.95, -.5, 1.85)), (1, (1.7, -.4, 2.7)))
    shu(TO(F, u), RY(kugiri(u, (0, .25), (.3, 0), (.55, 0), (.67, .8), (.8, 0), (1, .3))), 2.1, "kami", 1, u * 28); ato(F, u, .22); akari((0, -.3, 1), 1.0, 1.15, "#FFE0A8"); cam((lerp(-.9, .7, smooth(u)), -6.6, 2.35), (0, 0, 1.16), 61, 7)
# ---- 4 紙の札が、骨の牌と出会う ----
def honepai(name, p, M, k, me):
    """絵の代わりに、さいころの目のある骨の札。me＝目の大きさ（0 で消える）"""
    e = add(bpy.data.objects.new(name, None)); e.location = p; e.rotation_euler = (M @ TATSU).to_euler(); e.scale = (k,) * 3; box((0, 0, TT * .22), (TW, TL, TT * .56), mat("furuhone2", "#E8DAB4", .5, sss=.1), bev=.02, par=e).name = name + "h"; box((0, 0, -TT * .28), (TW, TL, TT * .44), mat("furutake", "#B9803A", .5), bev=.02, par=e).name = name + "t"
    for j, (x, y) in enumerate([(sx * .055, .09 + sy * .040) for sx in (-1, 1) for sy in (-1, 1)] + [(0, -.085)]): o = tama((x, y, TT / 2), .021 if j < 4 else .034, mat("me" + str(j == 4), "#1F2A30" if j < 4 else "#B8322B", .5), (max(.001, me), max(.001, me), .15), e); o.name = f"{name}m{j}"
    return e
def s_hone(u=.5):
    A = .385; hit = smooth((u - A) / .10); room(iro("#5B2F1C", "#7D6A3A", hit), iro("#170A08", "#20160A", hit), .6, "#4A3420", 0, .75); K = 4.0; C = V3((0, -.2, 1.55))
    if u < A: q = (u / A) ** 1.6; pk = lerp(-.98, -.02, q); pai(C + V3((pk, -.40 * (1 - q) - .40, .25 * math.sin(math.pi * q))), RZ(.75 * (1 - q)) @ RY(.12 * math.sin(u * 20)), K, "kami"); honepai("hp", C + V3((-pk * 1.0, .05, -.25 * math.sin(math.pi * q))), RZ(-.9 * (1 - q)) @ RY(-.35 * (1 - q)), K, 1.0)
    else:
        v = (u - A) / (1 - A); a = TAU * 2 * smooth(v / .62); z = C.z + .55 * math.sin(math.pi * cl(v / .42)) if v < .42 else lerp(C.z, TL * K / 2 + .02, smooth((v - .42) / .22)) + ochi(max(0, (v - .64) / .22) + 1, 0, .06) * (v > .64); pai((0, -.2, z), RZ(a), K * (1 + .10 * math.sin(math.pi * cl(v / .2))), "furu")
    g = mat("hikaru_h", "#FFE3A0", .5, 6); [wa(f"wa{j}", C + V3((0, .3, 0)), 1.15 + .35 * j, (u - A - .03 * j) / .30, g, (math.pi / 2, 0, 0)) for j in range(3)]; rd = random.Random(5); P = [(rd.uniform(0, TAU), rd.uniform(.7, 1.7), rd.uniform(.5, 1.0), rd.uniform(-.5, .3)) for _ in range(26)]; t = cl((u - A) / .34)
    for j, (a, r, s, y) in enumerate(P): o = box(C + V3((math.cos(a) * r * smooth(t * 1.2), y, math.sin(a) * r * smooth(t * 1.2) - .6 * t * t)), (.09, .012, .06), mat("kamikire" + str(j % 2), ("#EAD8A8", "#C99A52")[j % 2], .8), (a + t * 7, t * 5, a), 0); o.name = f"kire{j}"; o.scale = (max(.001, s * math.sin(math.pi * t)),) * 3
    for j, c in enumerate(("m1", "p1", "z6", "s5", "z1", "p8")):      # 「麻雀になった」: ほかの牌も、下からならぶ
        q = smooth((u - .60 - .03 * j) / .14); x = (-1.12, -.78, -.44, .44, .78, 1.12)[j]; T(f"nk{j}", furu(c), (x * 1.02, .75, lerp(-.5, TL * 1.8 / 2, q)), RX(-.10) @ TATSU, 1.35 * 1.0)
    ztop = TL * K + .02; Fb = lambda v: michi(v, (0, (1.6, .5, 2.9)), (.36, (.95, .4, 2.55)), (.60, (.70, .2, 2.35)), (.80, (0, -.2, ztop + TL * 1.5 / 2)), (1, (0, -.2, ztop + TL * 1.5 / 2))); shu(TO(Fb, u), None, lerp(2.1, 1.5, smooth((u - .55) / .2)), hane=1 - smooth((u - .70) / .10), t=u * 30, kubi=(0, -.8 * smooth((u - .84) / .08)))
    akari(C, .95, 1.1, "#FFD9A0"); point(C + V3((0, -.8, .2)), 90 * math.sin(math.pi * cl((u - A) / .25)), "#FFE0A0", .3); cam((lerp(.8, -.5, u), -6.4, 1.9), (0, 0, .92), 66, 7)
# ---- 5 かばんに入って、海を渡る ----
def umi(u, c="#1C6E8C", z=0.0, amp=.07, sp=9.0, dx=0.0):
    """波の立つ海（格子の高さを、式で決める）"""
    x, y = np.meshgrid(np.linspace(-13, 13, 150), np.linspace(-6, 22, 150)); X = x + dx; h = z + amp * (np.sin(X * 1.7 + y * .6 - u * sp) + .6 * np.sin(-X * 1.1 + y * 1.9 + u * sp * .8) + .35 * np.sin(X * 3.3 + y * 2.4 + u * sp * 1.3)); I = np.arange(150 * 150).reshape(150, 150); me = bpy.data.meshes.new("umi"); me.from_pydata(np.stack([x, y, h], -1).reshape(-1, 3).tolist(), [], np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4).tolist()); me.materials.append(mat("umi" + c, c, .28, coat=.2)); me.shade_smooth(); o = add(bpy.data.objects.new("umi", me)); return o
def kaban(e, aki, k=1.0):
    """革のかばん（ふたは、奥を軸に開く。aki＝開き 0〜1）。底が z=0・幅 1.1"""
    r, r2, kn = mat("kawa", "#8A4E26", .5, coat=.2), mat("kawa2", "#5E3216", .55), mat("kanagu", "#D9A53A", .25, metal=.9); b = add(bpy.data.objects.new("kb", None)); b.parent = e; b.scale = (k,) * 3
    [box(p, d, m, bev=.02, par=b) for p, d, m in (((0, 0, .03), (1.10, .50, .06), r2), ((0, -.23, .30), (1.10, .05, .56), r), ((0, .23, .30), (1.10, .05, .56), r), ((-.53, 0, .30), (.05, .50, .56), r), ((.53, 0, .30), (.05, .50, .56), r))]; [box((x, -.262, .30), (.09, .02, .58), r2, bev=.005, par=b) for x in (-.32, .32)]; [box((x, -.28, .44), (.12, .02, .09), kn, bev=.008, par=b) for x in (-.32, .32)]
    h = add(bpy.data.objects.new("futa", None)); h.parent = b; h.location = (0, .25, .58); h.rotation_euler = (1.75 * aki, 0, 0); box((0, -.25, .05), (1.12, .52, .10), r, bev=.03, par=h); [box((x, -.25, .055), (.09, .53, .10), r2, bev=.01, par=h) for x in (-.32, .32)]; o = fuchi((0, -.53, .06), .11, r2, .022, 40, (0, 0, 0)); o.parent = h; return b
def fune(e, u):
    """昔の蒸気船（黒い船体・木の甲板・1本のえんとつ）。長さ 4・甲板は z=.62。右（+x）が前"""
    P = [(-2.0, .42), (-1.7, .58), (1.0, .60), (1.75, .34), (2.15, .02)]; H = [(.62, 1.0), (.30, .96), (-.25, .72)]; V, F = [], []
    for z, s in H: V += [(x * (.93 + .07 * s), y * s, z + .16 * max(0, x) ** 2 / 4) for x, y in P] + [(x * (.93 + .07 * s), -y * s, z + .16 * max(0, x) ** 2 / 4) for x, y in reversed(P)]
    n = 10; me = bpy.data.meshes.new("sentai"); me.from_pydata(V, [], [(i + n * (j + 1), (i + 1) % n + n * (j + 1), (i + 1) % n + n * j, i + n * j) for j in range(2) for i in range(n)] + [tuple(range(n))]); me.materials.append(mat("kurofune", "#23303A", .5)); me.materials.append(mat("akafune", "#A33A2C", .6)); me.materials.append(mat("kanpan", "#B98A52", .7))
    for i, p in enumerate(me.polygons): p.material_index = 2 if i == 20 else 1 if i >= 10 else 0
    o = add(bpy.data.objects.new("sentai", me)); o.parent = e; w = mat("shirofune", "#EDE6D6", .6); [box(p, d, m, bev=.02, par=e) for p, d, m in (((-1.15, 0, .86), (.95, .70, .50), w), ((-1.20, 0, 1.18), (.66, .56, .16), w))]; c = cyl((-1.15, 0, 1.62), .15, .80, mat("entotsu", "#C0562E", .5), 32, .01); c.parent = e; c = cyl((-1.15, 0, 1.93), .155, .16, mat("kurofune", "#23303A", .5), 32, .005); c.parent = e; [setattr(cyl((x, -.36, .88), .06, .02, mat("madog", "#FFD98A", .5, 3), 20), "rotation_euler", (math.pi / 2, 0, 0)) or setattr(bpy.context.scene.objects[-1], "parent", e) for x in (-1.45, -1.15, -.85)] if False else [setattr(tama((x, -.355, .88), .065, mat("madog", "#FFD98A", .5, 3), (1, .2, 1), e), "name", f"mado{x}") for x in (-1.45, -1.15, -.85)]
    bou((1.35, 0, .6), (1.35, 0, 2.0), .03, mat("hobashira", "#7A5230", .6), .02, e); m = glass("kemuri_f", "#F4EEE4", .0); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .55
    for i in range(9): s = (i / 9 + u * 1.1) % 1; o = tama((-1.15 - 1.5 * s, .1 * math.sin(i * 2), 2.05 + 1.0 * s ** .8), .30, m, (max(.001, .35 + 1.0 * s) * min(1, s / .08, (1 - s) / .25) + .001,) * 3, e); o.name = f"kemu{i}_{int(i / 9 + u * 1.1)}"
def s_umi(u=.55):
    sora("#3E7C9E", "#F2C58A", .9, False); umi(u, "#1F6E86", 0, .07, 8, u * 5); e = add(bpy.data.objects.new("fune", None)); ex = lerp(-.25, .30, smooth(u)); e.location = (ex, 0, .05 + .05 * math.sin(u * 8)); e.rotation_euler = (0, .035 * math.sin(u * 8 + 1), .0); fune(e, u)
    k = add(bpy.data.objects.new("kbO", None)); k.parent = e; k.location = (.35, -.05, .66); k.rotation_euler = (0, 0, .10); aki = kugiri(u, (0, 1), (.50, 1), (.62, .0), (.70, .0), (.82, .24)); kaban(k, aki, 1.05); hx_ = ex + .35
    F = lambda v: michi(v, (0, (-1.6, -.9, 2.8)), (.11, (-.9, -.9, 2.85)), (.34, (.20, -.35, 2.30)), (.46, (.42, -.08, 1.75)), (.56, (.42, -.08, 1.02)), (1.0, (.65, -.08, 1.02)))
    p = F(u); q = smooth((u - .72) / .12); p = p + V3((0, -.16 * q, .27 * q)); shu(p, RZ(.3 * math.sin(u * 7) * (1 - smooth((u - .4) / .1))) @ RY(kugiri(u, (0, .35), (.4, .0), (1, 0))), kugiri(u, (0, 2.7), (.34, 2.6), (.50, 1.65), (1, 1.65)), "furu", 1 - smooth((u - .36) / .10), u * 34); ato(F, u, .22, k=1 - smooth((u - .5) / .12))
    for j in range(8):      # かばんの中の、ほかの牌
        T(f"nk{j}", furu(("p3", "m7", "z6", "s4", "z1", "p7", "m2", "z7")[j]), (0, 0, 0), RZ(.4 * (j % 3 - 1)) @ RX(-.3) @ TATSU, .95).__setattr__("parent", k); sc.objects[f"nk{j}"].location = (-.40 + .113 * j, .10, .42 + .03 * (j % 2))
    s = mat("shibuki", "#F2FAFC", .6); rd = random.Random(8); Q = [(rd.random(), rd.uniform(-.25, .25), rd.uniform(.5, 1.0)) for _ in range(22)]
    for i, (a, y, r) in enumerate(Q): v = a + u * 4.5; f = v % 1; o = tama((ex + 1.95 - 1.5 * f, -.45 * f - .15 + y, .12 + .30 * math.sin(math.pi * f) * r), .055, s, (max(.001, r * math.sin(math.pi * f)),) * 3); o.name = f"shi{i}_{int(v)}"
    light((-5, -6, 6), (0, 0, 1), 900, "#FFD9A0", 3); light((5, -5, 3), (0, 0, 1), 260, "#BFE6FF", 3); light((3, 6, 4), (0, 0, 1), 500, "#FFB877", 3); cam((lerp(1.0, -.4, u), -8.6, 3.2), (.05, 0, 1.33), kugiri(u, (0, 68), (.45, 67), (1, 60)), 9)
# ---- 6 着いたのは、雪の樺太 ----
def yukifuri(u, n, B, r, seed=2, sp=1.0, kaze=.5):
    rd = random.Random(seed); P, I = [], []; H = B[2][1] - B[2][0]
    for i in range(n): x, y, z, s, a = rd.uniform(*B[0]), rd.uniform(*B[1]), rd.random(), rd.uniform(.8, 1.3), rd.uniform(0, TAU); v = z + u * s * sp; f = v % 1; P.append((x + kaze * f + .10 * math.sin(u * 6 + a), y, B[2][1] - H * f)); I.append(i + 1000 * int(v))
    return tsubu(P, r, mat("yuki_", "#FFFFFF", .6, .8), ids=I)
def ie(p, w, d, h, c, k=1.0, yaw=0.0):
    """雪をかぶった、木の家"""
    e = add(bpy.data.objects.new("ie", None)); e.location = p; e.rotation_euler = (0, 0, yaw); e.scale = (k,) * 3; box((0, 0, h / 2), (w, d, h), mat("ita" + c, c, .8), bev=.01, par=e); t = w * .30; me = bpy.data.meshes.new("hafu"); me.from_pydata([(-w / 2, -d / 2, h), (w / 2, -d / 2, h), (0, -d / 2, h + t), (-w / 2, d / 2, h), (w / 2, d / 2, h), (0, d / 2, h + t)], [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)]); me.materials.append(mat("ita" + c, c, .8)); add(bpy.data.objects.new("hafu", me)).parent = e; an = math.atan2(t, w / 2); L_ = math.hypot(t, w / 2) + .14; [box((s * (math.cos(an) * L_ / 2 - .0), 0, h + t - math.sin(an) * L_ / 2 + .05), (L_, d + .18, .13), mat("yukiyane", "#F2F7FF", .8, sss=.2), (0, s * an, 0), .05, e) for s in (-1, 1)]; [box((x, -d / 2 - .01, h * .52), (.22, .03, .30), mat("madoY", "#FFC96A", .5, 5), bev=.01, par=e) for x in np.linspace(-w * .32, w * .32, max(2, int(w / .5)))]
def s_yuki(u=.6):
    sora("#54708F", "#C9D8E8", .75, False); yukihara(0, 3, 50); [ie((x, y, 0), w, 1.1, h, c, 1.0, r) for x, y, w, h, c, r in ((-1.7, 5.4, 2.0, 1.2, "#7A5236", .15), (1.5, 6.0, 2.6, 1.5, "#6A4630", -.10), (-4.2, 7.5, 2.2, 1.3, "#7F5A3C", .2), (4.4, 8.0, 2.4, 1.2, "#7A5236", -.2))]
    k = add(bpy.data.objects.new("kbO", None)); k.location = (-.10, .20, .02 + ochi(u / .13, .55, .05)); k.rotation_euler = (0, 0, .16); aki = kugiri(u, (.24, 0), (.42, 1)); kaban(k, aki, 1.35)
    F = lambda v: michi(v, (0, (-.10, .15, .42)), (.30, (-.10, .12, .46)), (.46, (-.05, -.30, 1.95)), (.62, (.05, -.70, 2.05)), (.80, (.10, -.95, 1.80)), (1, (.60, -1.1, 2.15))); a = kugiri(u, (.32, 0), (.66, TAU)); shu(TO(F, u), RZ(a) @ RY(.08 * math.sin(u * 12)), kugiri(u, (0, .001), (.25, .001), (.33, 1.6), (.52, 3.5), (1, 3.7)), "furu", smooth((u - .32) / .12), u * 26); ato(F, u, .26, k=smooth((u - .30) / .08))
    for j, c in enumerate(("m5", "z7", "p5", "z6", "s8", "p1")): t = cl((u - .36 - .02 * j) / .42); an = (-1.05, 1.15, -.70, .85, -1.25, 1.35)[j]; g = smooth(t / .12); T(f"tobi{j}", furu(c), (-.10 + an * .95 * t, .15 - .75 * t, .40 + 2.9 * t * (1 - t) + (TT * 1.5 / 2 + .02 - .40) * t), RZ(an * 2 * t) @ RX(TAU * smooth(t)), max(.001, 1.5 * g))
    yukifuri(u, 420, ((-3.4, 3.0), (-2.6, 6), (-.2, 5.4)), .024, 2, .45, .5); light((-4, -5, 6), (0, 0, 1), 520, "#FFE9CC", 2.5); light((4, -4, 3), (0, 0, 1), 300, "#AFCBFF", 2.5); point((-.1, .1, .9), 30 * aki, "#FFD08A", .2); cam((lerp(-.6, .5, u), -7.4, 2.5), (0, 0, 1.22), 64, 6)
# ---- 7 アメリカでも、大流行 ----
def s_america(u=.6):
    room("#C9784A", "#2A3F6E", .9, "#2C5570", 0, .75); K = 1.42; w, h = TW * K * 1.04, TL * K * 1.03; rd = random.Random(7); n = 0
    for b, (x, y, cols, rows, t0) in enumerate(((-1.02, .9, 3, 6, .06), (1.05, .7, 3, 7, .02), (0, 2.0, 4, 9, .10), (-2.15, 2.6, 4, 7, .12), (2.25, 2.5, 4, 8, .08))):      # ビルは、立てた牌を積んだ山。上へ行くほど細い
        g = smooth((u - t0 + .12) / .34); H = rows * h
        for r in range(rows):
            c_ = cols if r < rows - 3 else cols - 1 if r < rows - 1 else max(1, cols - 2)
            for c in range(c_):
                n += 1; nm = C34[rd.randrange(34)]; nm = "p2" if nm == "s1" else nm; f = smooth((u - .42 - .020 * r - .02 * b - rd.uniform(0, .05)) / .13); T(f"b{b}_{r}_{c}", furu(nm), (x + (c - (c_ - 1) / 2) * w, y, h * (r + .5) - (H + .2) * (1 - g)), RZ(math.pi * (1 - f)) @ TATSU, K)
        t = V3((x, y, H - (H + .2) * (1 - g))); bou(t, t + V3((0, 0, .50)), .035, mat("kin_b", "#E8B64A", .3, .6, .6), .006)
    F = lambda v: michi(v, (0, (-1.75, -1.1, 1.0)), (.22, (-.75, -1.3, 1.35)), (.45, (.15, -1.6, 1.75)), (.66, (.25, -1.8, 2.35)), (.84, (.10, -1.8, 2.62)), (1, (.85, -1.5, 3.0))); shu(TO(F, u), RZ(kugiri(u, (.36, 0), (.66, TAU))) @ RY(kugiri(u, (0, .35), (.4, .05), (.8, 0), (1, .3))), 3.1, "furu", 1, u * 32); ato(F, u, .28); point(F(u) + V3((-.5, -1.2, .5)), 42, "#FFF0DC", .3)
    Q = [(rd.uniform(-1.9, 1.9), rd.uniform(-.9, .4), rd.random(), rd.uniform(0, TAU), rd.uniform(.6, 1.1)) for _ in range(60)]; on = smooth((u - .44) / .12)      # 紙ふぶき
    for i, (x, y, z, a, s) in enumerate(Q): v = z + u * 1.1; f = v % 1; o = box((x + .15 * math.sin(a + u * 7), y, 4.6 - 4.6 * f), (.075, .012, .05), mat("fubuki" + str(i % 3), ("#FFD35A", "#F4F0E4", "#E8604A")[i % 3], .5, .3), (a + u * 9, u * 7 + a, a), 0); o.name = f"fub{i}_{int(v)}"; o.scale = (max(.001, s * on * min(1, f / .10, (1 - f) / .16)),) * 3
    akari((0, 0, 1.8), 1.25, 1.35, "#FFD08A", "#A9B8FF"); cam((lerp(-1.1, .6, smooth(u)), -8.2, lerp(1.0, 2.0, u)), (0, .3, lerp(1.45, 1.85, u)), 62, 8)
# ---- 8 東京のカフェ。英語の10ページ ----
def s_cafe(u=.8):
    room("#6E3F2C", "#1C0E0A", .6, "#4A2A1C", -1.6, .7); cyl((0, .1, -.08), 1.85, .16, mat("dairiseki", "#E6DDD0", .55), 96, .04); fuchi((0, .1, -.08), 1.85, mat("shinchu", "#C9963A", .3, metal=.85), .05, 128); cyl((0, .1, -1.0), .16, 1.7, mat("ashi_t", "#2A2320", .5), 32)
    w = mat("jiki", "#F4F0E8", .3, coat=.4); C = V3((1.18, 1.05, 0)); cyl(C + V3((0, 0, .03)), .34, .04, w, 48, .01); cyl(C + V3((0, 0, .21)), .15, .30, w, 48, .01, .22); cyl(C + V3((0, 0, .345)), .195, .02, mat("kohi", "#3A1E10", .4), 48); fuchi(C + V3((.25, 0, .22)), .09, w, .024, 32, (math.pi / 2, 0, 0)); [yuge(C.x - .07 + .14 * i, C.y, .40, u, .8, .022, i) for i in range(2)]
    for i, c in enumerate(("m1", "p5", "z6", "s7", "z1", "m8", "p1", "z7", "s3", "p9")):      # 牌が届く: 主役のあとについて、すべって来る
        q = smooth((u - .10 - .016 * i) / .20); r, l = i // 5, i % 5; tx, ty = -1.05 + .30 * l, 1.05 + .42 * r; T(f"todo{i}", furu(c), (lerp(-3.6, tx, q), ty, TL * 1.15 / 2), RX(-.08) @ TATSU, 1.15)
    kz, sumi = mat("sasshi", "#F1E6C8", .8), mat("sumi2", "#4A4038", .8); O = V3((lerp(-.55, .0, smooth((u - .47) / .10)), -.62, .30 + ochi((u - .34) / .11, 6.0, .05))); W_, H_ = .78, 1.12; e = add(bpy.data.objects.new("sasshi", None)); e.location = O; e.rotation_euler = (.50, 0, -.03); e.scale = (1.45,) * 3; hy = smooth((u - .47) / .10)
    def ichimai(name, a, j):
        """1まいの紙（とじ目が軸。a＝0 右・π 左）。両面に、読めない英語の行"""
        g = add(bpy.data.objects.new(name, None)); g.parent = e; g.rotation_euler = (0, -a, 0); g.location = (0, 0, .004 * (5 - j) if a < math.pi / 2 else .004 * j); box((W_ / 2, 0, .012), (W_, H_, .003), kz if j else mat("hyoushi", "#8C2F2A", .7), bev=0, par=g).name = name + "k"; rd = random.Random(20 + j)
        for s in (-1, 1):
            if j == 0: continue
            [setattr(box((.09 + l / 2, .30 - .085 * i, .012 + s * .003), (l, .022, .001), sumi, bev=0, par=g), "name", f"{name}g{s}{i}") for i, l in enumerate([rd.uniform(.40, .62) for _ in range(9)])]; t = FUDEJI(("PUNG ?", "CHOW ?", "KONG ?", "RULES", "TILES")[j % 5], (W_ / 2, .43, .012 + s * .0035), .15, mat("aka_ji", "#A8342A", .7), (0, 0 if s > 0 else math.pi, 0), g); t.name = f"{name}t{s}"
        return g
    box((W_ / 2, 0, -.004), (W_ + .02, H_ + .02, .006), mat("hyoushi", "#8C2F2A", .7), bev=0, par=e); ichimai("hyo", math.pi * hy, 0); t = FUDEJI("RULES", (W_ / 2, .22, .0165), .20, mat("kinji", "#F0D28A", .5), (0, 0, 0), sc.objects["hyo"]); t.name = "daimei"
    [ichimai(f"pg{j}", math.pi * smooth((u - (.55 + .075 * j)) / .11) if j < 5 else 0, j) for j in range(1, 6)]      # 5枚＝10ページ
    F = lambda v: michi(v, (0, (-1.8, -.3, 1.5)), (.13, (-.75, -.2, 1.45)), (.28, (-.10, .3, 1.55)), (.42, (.05, .55, 1.62)), (.60, (.0, .50, 1.55)), (.80, (.12, .50, 1.62)), (1, (.05, .45, 1.66))); ka = kugiri(u, (0, .3), (.28, 0), (.62, 0), (.74, -.45), (.88, .45), (1, .35)); shu(TO(F, u), RX(kugiri(u, (.45, 0), (.6, .30))) @ RY(ka), 2.4, "furu", 1, u * 38); ato(F, u, .16, k=1 - smooth((u - .30) / .12))
    akari((0, 0, .5), 1.0, 1.0, "#FFD9A0"); point((-1.3, 1.6, 2.4), 60, "#FFC27A", .25); cam((lerp(.5, -.25, u), -5.8, lerp(3.5, 4.1, u)), (0, .15, .55), 58, 8)
def FUDEJI(tx, p, s, m, rot, par): c = bpy.data.curves.new("eiji", "FONT"); c.font = bpy.data.fonts.load(os.environ["CZ_FONT"], check_existing=True); c.body = tx; c.size = s; c.align_x = "CENTER"; c.align_y = "CENTER"; c.materials.append(m); o = add(bpy.data.objects.new("eiji", c)); o.location = p; o.rotation_euler = rot; o.parent = par; return o
# ---- 9 はじめは、まちがいだらけ ----
def s_machi(u=.55):
    """主役が、ドミノのように並んだ牌の、はじめの1枚にぶつかる → 将棋倒し。ほかの3人も、置き方が全部ちがう"""
    room("#8A4A2A", "#2C120A", .7, "#5E3020", -.42, .7); box((0, 0, -.14), (4.4, 4.4, .28), mat("mokutaku", "#7A4A28", .6), bev=.05); box((0, 0, .003), (3.9, 3.9, .02), mat("rasha0", "#2F6B50", .95), bev=.005); K = 1.30; h, d = TL * K, TT * K; Z0 = .013; N = 13; A = .30
    pos = lambda s: V3((lerp(-1.45, 1.45, s), -1.05 + .42 * math.sin(s * TAU * .95), 0)); S = [i / (N - 1) for i in range(N)]
    for i, s in enumerate(S):
        p = pos(s); v = (pos(min(1, s + .02)) - pos(max(0, s - .02))).normalized(); yaw = math.atan2(v.y, v.x); t = cl((u - A - .032 * i) / .13); th = (math.pi / 2 if i == N - 1 else 1.02) * t * t; c = C34[(i * 7 + 3) % 27]; c = "p3" if c == "s1" else c; piv = V3((d / 2, 0, 0)); R = RZ(yaw) @ RY(th); T(f"dom{i}", furu(c), p + V3((0, 0, Z0)) + RZ(yaw) @ piv + R @ V3((-d / 2, 0, h / 2)), R @ RZ(-math.pi / 2) @ TATSU, K)
    for i, c in enumerate(("m1", "m2", "z6", "p5", "p6", "p7")): T(f"ne{i}", furu(c), (-1.50, -.25 + .33 * i, Z0 + d / 2), RZ(-math.pi / 2 + .12 * math.sin(i * 5)), K)      # 左の人: 寝かせて、全部見せている
    for i, c in enumerate(("s2", "s4", "m5", "p8", "z7", "z7", "s6")): T(f"mk{i}", furu(c), (-.88 + .335 * i, 1.55, Z0 + h / 2), RX(-.05) @ RY(math.pi * (i in (1, 4, 5))) @ TATSU, K)      # 向こうの人: 表を相手に見せて、立てている。上下もばらばら
    for i in range(7): yr = .05 * math.sin(u * 17) * i / 6; T(f"to{i}", furu(("z1", "p1", "m9", "z4", "p4", "s8", "m4")[i]), (1.42 + yr, .45, Z0 + d * (i + .5)), RZ(.25 * math.sin(i * 2.3)) @ RX(math.pi if i % 2 else 0), K)      # 右の人: 積み木のように、高く積んでいる
    F = lambda v: michi(v, (0, (-1.35, -1.6, 1.75)), (.12, (-1.50, -1.35, 1.25)), (.27, (-1.62, -1.05, .42)), (.36, (-1.55, -1.0, .75)), (.55, (-.55, -.35, 1.55)), (.78, (.15, -.05, 1.75)), (1, (.35, -.1, 1.70))); a = kugiri(u, (.02, 0), (.27, .9), (.42, .3), (.55, 0)); shu(TO(F, u), RZ(.4 * math.sin(max(0, u - .55) * 26) * smooth((u - .55) / .1)) @ RY(a), kugiri(u, (0, 1.9), (.30, 1.7), (.60, 2.6), (1, 2.7)), "furu", 1, u * 32); ato(F, u, .20)
    r = mat("bikkuri", "#FF8A3C", .5, 4); [wa(f"wa{j}", pos(1) + V3((.10, 0, .10)), .45 + .2 * j, (u - .78 - .03 * j) / .2, r) for j in range(2)]; akari((0, 0, .4), 1.05, 1.1, "#FFD0A0"); cam((lerp(-.8, .5, u), -6.0, 5.0), (0, .05, .28), 53, 8)
# ---- 10・11 町の灯り ----
NX, NY = 40, 50      # 40×50＝2,000軒
_MA = {}
def machinami():
    """2,000軒の、場所・大きさ・灯りの色（一索の絵の色）。1度だけ決める"""
    if not _MA:
        rd = random.Random(1937); X, Y, d, col = omote("s1", (NX * 6, NY * 6)); d6 = d.reshape(NY, 6, NX, 6).mean((1, 3)); w = d[..., None]; c6 = (col * w).reshape(NY, 6, NX, 6, 3).sum((1, 3)) / np.maximum(w.reshape(NY, 6, NX, 6, 1).sum((1, 3)), 1e-3); L = []
        for j in range(NY):
            for i in range(NX): L.append((((i - (NX - 1) / 2) * .10 + (i // 5 - 3.5) * .045 + rd.uniform(-.012, .012), (j - (NY - 1) / 2) * .10 + (j // 5 - 4.5) * .045 + rd.uniform(-.012, .012)), rd.uniform(.05, .13), float(d6[j, i]), c6[j, i], rd.random(), rd.random()))
        _MA["L"] = L
    return _MA["L"]
def hako_mesh(name, B, m, C=None):
    """たくさんの箱を、1つの網にする。B＝(x, y, z の下, 幅, 奥行き, 高さ)・C＝箱ごとの色"""
    B = np.array(B, float); n = len(B); c = np.array([(sx, sy, sz) for sz in (0, 1) for sx, sy in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]); V = (B[:, None, :3] + c[None] * B[:, None, 3:]).reshape(-1, 3); f = np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); F = (f[None] + 8 * np.arange(n)[:, None, None]).reshape(-1, 4); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(m)
    if C is not None: ca = me.color_attributes.new("iro", "FLOAT_COLOR", "POINT"); A = np.repeat(np.concatenate([np.array(C), np.ones((n, 1))], 1), 8, 0); ca.data.foreach_set("color", A.astype(np.float32).ravel())
    return add(bpy.data.objects.new(name, me))
def machi_no_akari(on, k=6.0):
    """町と灯り。on(x, y, a, b)＝その家の灯りの大きさ 0〜1"""
    L = machinami(); hako_mesh("ie_", [(x, y, 0, .082, .082, h) for (x, y), h, *_ in L], mat("ie_yoru", "#3A4C74", .8)); m = mat("akari_", "#FFC96A", .5, k); nt = m.node_tree
    if "iro" not in nt.nodes: q = nt.nodes.new("ShaderNodeVertexColor"); q.name = "iro"; q.layer_name = "iro"; b = nt.nodes["Principled BSDF"].inputs; nt.links.new(q.outputs[0], b["Emission Color"]); nt.links.new(q.outputs[0], b["Base Color"])
    B, C = [], []; warm = np.array(hx("#FFB347")[:3])
    for (x, y), h, d, c, a, b in L: g = on(x, y, a, b); e = d > .16; w = (.074 if e else .034) * g; B.append((x, y, h * .6, max(1e-4, w), max(1e-4, w), h * .4 + .012 if g > .02 else 1e-4)); C.append(np.clip(np.clip(c, 0, 1) ** 2.6 * 1.3 + .01, 0, 1) if e else warm * .55)
    hako_mesh("akari", B, m, C); box((0, 0, -.06), (40, 40, .1), mat("jimen_y", "#0C1424", .9), bev=0)
def s_akari(u=.8):
    sora("#010205", "#010205", .35, False); O = (0, -2.05)
    def on(x, y, a, b): r = math.hypot(x - O[0], y - O[1]) / 5.0; return smooth((u - (.10 + .62 * r ** .55 + .06 * a)) / .06)
    machi_no_akari(on, 3.6); tama((O[0], O[1], .16), .07, mat("hajime", "#FFE3A0", .5, 12), (max(.001, (.5 + .5 * smooth(u / .08)) * (1 - smooth((u - .3) / .1))),) * 3)
    F = lambda v: michi(v, (0, (-1.3, -3.0, .9)), (.16, (-.2, -2.5, .95)), (.34, (.9, -1.6, 1.3)), (.52, (.2, -.2, 1.7)), (.70, (-1.0, .8, 1.9)), (.86, (-1.75, 2.0, 1.9)), (1, (-1.2, 3.3, 1.9))); q = smooth((u - .05) / .72); shu(TO(F, u), RX(-lerp(.35, 1.45, q)) @ RY(.3 * math.sin(u * 6)), lerp(2.0, 1.9, q), "furu", 1, u * 34); ato(F, u, .30, .022)
    light((-4, -5, 8), (0, 0, 0), 1150, "#8FB0FF", 4); point(F(u) + V3((-.3, -.7, 1.1)), 45, "#FFE2B8", .3); cam((0, lerp(-7.0, -1.2, q), lerp(2.6, 14.4, q)), (0, lerp(-1.6, .28, q), lerp(.5, 0, q)), lerp(58, 84, q))
SAIGO = 20 + 11 * NX      # 最後まで残る1軒
def s_kieru(u=.5):
    sora("#04070F", iro("#142240", "#0A1222", u), .35, False); (sx, sy), sh = machinami()[SAIGO][:2]
    def on(x, y, a, b): return 1.0 if (x, y) == (sx, sy) else 1 - smooth((u - (.02 + .70 * b ** .8)) / .06)
    machi_no_akari(on, 3.6); q = smooth(u / .92); p = V3((sx, sy, sh)); F = lambda v: michi(v, (0, (1.5, 3.0, 1.8)), (.30, (.9, 1.0, 1.7)), (.60, (.2, -.9, 1.3)), (.82, (sx + .02, sy + .05, sh + .50)), (1, (sx, sy, sh + TL * .95 / 2 + .02))); tama((sx, sy, sh + .02), .055, mat("saigo", "#FFC96A", .5, 9)); point((sx, sy - .30, sh + .22), 1.6 + 2.2 * q, "#FFC06A", .08)
    shu(TO(F, u), RX(-lerp(1.45, .35, q)) @ RY(.22 * math.sin(u * 6) * (1 - q)), lerp(1.9, .95, q), "furu", kugiri(u, (0, 1), (.9, 1), (1, .5)), u * 20); ato(F, u, .22, .014, k=1 - .8 * q); light((-4, -5, 8), (0, 0, 0), 800, "#7F9FFF", 4); point(F(u) + V3((-.25, -.7, lerp(1.1, .5, q))), lerp(45, 9, q), "#FFE2B8", .25); cam((lerp(0, sx - .25, q), lerp(-1.2, sy - 3.1, q), lerp(14.4, 1.75, q)), (lerp(0, sx, q), lerp(.28, sy, q), lerp(0, sh + .10, q)), lerp(84, 62, q))
# ---- 12 リーチと、ドラ ----
def s_riichi(u=.6):
    room("#C98F5A", "#4A5E7A", .75, "#8A6A48", -.5, .75); box((0, 0, -.14), (6, 6, .28), mat("rasha1", "#2B7A58", .95), bev=.03); K = 1.62; w, l, d = TW * K * 1.03, TL * K * 1.05, TT * K; Z = d / 2 + .003
    for i, c in enumerate(("z4", "m9", "p1", "z3", "s9")): T(f"kawa{i}", furu(c), ((i - 3.0) * w, -.95, Z), None, K)
    x1 = 2.0 * w + (TL - TW) * K / 2 + .02; q = smooth((u - .10) / .16); yk = smooth((u - .27) / .10); F = lambda v: michi(v, (0, (-1.0, -2.3, 1.4)), (.10, (-.2, -2.1, 1.15)), (.24, (x1, -1.05, .50)), (.31, (x1, -.95, Z)), (.32, (x1, -.95, Z)), (1, (x1, -.95, Z))); M = RX(-math.pi / 2 * smooth((u - .08) / .18)); pai(F(u) if u < .31 else V3((x1, -.95, Z)), RZ(math.pi / 2 * yk) @ M, K, "furu"); Fb = lambda v: michi(v, (0, (1.9, -1.6, 2.0)), (.22, (1.40, -1.95, 1.35)), (.42, (1.02, -2.10, .24)), (1, (1.02, -2.10, .24))); shu(TO(Fb, u), None, 1.5, hane=1 - smooth((u - .32) / .10), t=u * 30, kubi=(-1.2 * smooth((u - .46) / .06) + .7 * smooth((u - .66) / .06), -.3))
    t = smooth((u - .22) / .13); bo(1000, (-.1, lerp(-4.6, -1.62, t), .04), 1.25, (0, 0, .04 + .5 * (1 - t))).name = "ribou"; g = mat("wa_r", "#FFB040", .5, 4); wa("waR", (x1, -.95, .05), .62, (u - .36) / .22, g)
    for i in range(7):      # 王牌。左から3列目の上が、めくれて、ドラ表示牌
        for j in (0, 1):
            dora = i == 2 and j == 1; f = smooth((u - .47) / .15) if dora else 0; T(f"wan{i}_{j}", furu("p7" if dora else "z5"), ((i - 3) * w, .55 , Z + d * j + (.55 * math.sin(math.pi * f) if dora else 0)), RX(math.pi * (1 - f)), K)
    h = mat("wa_d", "#FFE27A", .5, 5); [wa(f"waD{j}", (-w, .55, d * 2 + .06), .55 + .22 * j, (u - .61 - .05 * j) / .26, h) for j in range(2)]; point((-w, .1, 1.3), 34 * smooth((u - .55) / .12), "#FFE27A", .2); akari((0, 0, .3), 1.0, 1.05, "#FFDDA8"); c = smooth((u - .30) / .35); cam((lerp(.9, -.7, u), lerp(-5.0, -4.6, c), lerp(4.0, 4.4, c)), (0, lerp(-.75, -.30, c), .1), lerp(62, 57, c), 8)
# ---- 13 こたつの天板を返すと、麻雀卓 ----
def s_kotatsu(u=.6):
    room("#B98A5A", "#5E3E2A", .75); m, h_ = mat("tatami", "#C2B173", .9), mat("heri", "#31523F", .8); box((0, 0, -1.05), (30, 30, .1), m, bev=0); [box((i * 3.4 + 1.7, 0, -.996), (.20, 30, .012), h_, bev=0) for i in range(-2, 3)]
    box((0, 6.0, 1.5), (16, .1, 5), mat("kabe", "#D8C49A", .9), bev=0); w = mat("wakugi", "#7A5230", .6); [box((x, 5.9, 1.2), (.09, .08, 4.4), w, bev=.01) for x in (-3.0, -1.5, 0, 1.5, 3.0)]; [box((0, 5.9, z), (6.0, .07, .06), w, bev=.01) for z in (.1, 1.2, 2.3)]; box((0, 5.95, 1.2), (6, .02, 4.4), mat("shoji", "#FFF4DC", .8, .6), bev=0)
    fu = mat("futon", "#B8443A", .9); fu2 = mat("futon2", "#E9C46A", .9); [box((0, 0, -.80 + .16 * j), (4.3 - .42 * j, 4.3 - .42 * j, .34), fu, bev=.15) for j in range(5)]; rd = random.Random(4)
    for s in range(4):
        for j in range(4):
            for i in range(5): q = RZ(s * math.pi / 2) @ V3((-1.3 + .65 * i, -2.12 + .21 * j - .04, -.80 + .16 * j + .02)); o = tama(q, .085, fu2, (1, 1, 1)); o.scale = (1, .35, 1) if s % 2 == 0 else (.35, 1, 1)
    f = smooth((u - .27) / .24); z = .10 + 1.35 * math.sin(math.pi * cl((u - .22) / .32)) ** 1.2 if .22 < u < .54 else .10; R = RX(-math.pi * f); e = add(bpy.data.objects.new("tenban", None)); e.location = (0, 0, z); e.rotation_euler = R.to_euler(); S_ = 3.0; box((0, 0, .02), (S_, S_, .09), mat("tenban_", "#8E5B32", .45, coat=.2), bev=.03, par=e); box((0, 0, -.035), (S_ - .22, S_ - .22, .04), mat("rasha2", "#1E8A5A", .95), bev=.005, par=e); [box((x, y, -.045), d_, mat("tenban_", "#8E5B32", .45, coat=.2), bev=.02, par=e) for x, y, d_ in ((0, S_ / 2 - .055, (S_, .11, .06)), (0, -S_ / 2 + .055, (S_, .11, .06)), (S_ / 2 - .055, 0, (.11, S_, .06)), (-S_ / 2 + .055, 0, (.11, S_, .06)))]
    top = .10 + .065; mk, hp = mat("mikan", "#F08A1C", .45), mat("heta", "#3F7A32", .6)      # みかん: 1つずつ、天板からころがって落ちる
    for i, (x, y, sg) in enumerate(((.45, .20, 1), (.78, .05, 1), (.60, -.20, 1))): t = cl((u - .02 - .02 * i) / .18); r = .17; xx = lerp(x, 1.84, t ** 1.4); g_ = cl((xx - 1.52) / .32); zz = lerp(top + r, -.47 + r, g_ ** 1.6); yy = y + (1 - i) * .42 * t; o = add(bpy.data.objects.new(f"mi{i}", None)); o.location = (xx, yy, zz); o.rotation_euler = (0, (xx - x) / r, 0); tama((0, 0, 0), r, mk, (1, 1, .88), o).name = f"mik{i}"; tama((0, 0, r * .86), .03, hp, (1, 1, .5), o).name = f"het{i}"
    K = 1.12; F = lambda v: michi(v, (0, (-.45, -.25, top + TL * 1.9 / 2)), (.12, (-.45, -.25, top + TL * 1.9 / 2 + .03)), (.20, (-.45, -1.1, 1.75)), (.28, (-.40, -2.2, 2.15)), (.40, (-.30, -2.35, 2.25)), (.50, (0, -2.1, 2.2)), (.62, (0, -.6, 1.25)), (.72, (0, -.20, top + TL * 1.0)), (1, (0, -.20, top + TL * 1.0))); shu(TO(F, u), RZ(kugiri(u, (.22, 0), (.62, TAU))) @ RX(-.10), kugiri(u, (0, 1.9), (.40, 2.6), (.62, 2.6), (.74, 2.0), (1, 2.0)), dict(furu=0 if u > .42 else 1, ima=1 if u > .42 else 0), kugiri(u, (.12, .5), (.26, 1), (.68, 1), (.80, .6)), u * 30); ato(F, u, .20, k=smooth((u - .2) / .1) * (1 - smooth((u - .66) / .1)))
    k2 = .62      # 山が、4辺にぱたぱたとならぶ（17枚・2段）
    for s in range(4):
        for i in range(17):
            for j in (0, 1): t = (u - .56 - .009 * i - .03 * s - .05 * j) / .12; g = smooth(t / .3); T(f"ym{s}_{i}_{j}", "z5", RZ(s * math.pi / 2) @ V3(((i - 8) * TW * k2 * 1.01, -1.06, top - .012 + TT * k2 * (j + .5) + 1.0 * (1 - cl(t)) ** 2)), RZ(s * math.pi / 2) @ RX(math.pi), max(.001, k2 * g))
    bou((0, 1.0, 4.2), (0, 1.0, 3.2), .015, mat("kodo", "#3A2A20", .6)); cyl((0, 1.0, 3.12), .55, .22, mat("kasa", "#F2E8CF", .6, .8), 48, .02, .15); akari((0, 0, .6), 1.1, 1.1, "#FFDCA0"); cam((lerp(-.7, .55, smooth(u)), -7.6, 4.0), (0, 0, .55), 53, 9)
# ---- 14 そして今、あなたの手の中に ----
def s_ima(u=.6):
    sora("#0A2F3A", "#1D7484", .75, False); ima_taku(); IN = .60; ta = lambda i: smooth((u - .73 - .012 * abs(i - HERO)) / .13)      # 主役が入った所から、外へ向かって倒れる
    def pose(i): a = ta(i); th = lerp(.14, math.pi / 2, a * a); h = TL * KT_ / 2; piv = V3((XT(i), TT * KT_ / 2, 0)); R = RX(-th); return piv + R @ V3((0, -TT * KT_ / 2, h)), R      # うしろの下の角を軸に、表を上にして倒れる
    for i, c in enumerate(TE14):
        if i != HERO: p, R = pose(i); T(f"te{i}", c, p, R @ TATSU, KT_)
    g0 = pose(HERO)[0]; F = lambda v: michi(v, (0, (-1.35, -1.2, 2.2)), (.11, (-.55, -1.6, 1.75)), (.34, (-.10, -1.75, 1.45)), (.44, (-.12, -1.55, 1.40)), (.54, (XT(HERO), -.30, .80)), (IN, (XT(HERO), 0, TL * KT_ / 2))); a = kugiri(u, (.02, -.5), (.26, 0), (.32, 0), (.38, .16), (.44, 0)); q = smooth((u - .42) / .16)
    p, R = pose(HERO); T(f"te{HERO}", "s1" if u >= IN - .02 else "z5", p, R @ TATSU, KT_)      # 鳥がもどるまでは、絵の無い、まっ白の牌
    if u < IN - .005: shu(TO(F, u), None, kugiri(u, (0, 3.0), (.34, 3.4), (.44, 3.2), (.595, .25), (1, .2)), hane=1, t=u * 40, hiraki=lerp(.1, .8, smooth((u - .28) / .08) * (1 - smooth((u - .42) / .08)))); ato(F, min(u, IN), .26, k=1 - smooth((u - .32) / .12))
    Q = [(XT(HERO) + .75 * math.sin(v * 5.2) * v ** .7, .36 + 1.75 * v, .025) for v in np.linspace(0, 1, 90)]; o = sen(Q, .020, mat("tabisen", "#FFC94A", .5, 5)); o.name = "tabisen2"; [setattr(p_, "radius", max(.001, smooth((smooth((u - .70) / .26) * 1.12 - i / 89) / .10))) for i, p_ in enumerate(o.data.splines[0].points)]      # 旅の線が、入った一索から、遠くへのびて残る
    g = mat("wa_i", "#FFD35A", .5, 5); [wa(f"wa{j}", (XT(HERO), -.12, .20), .55 + .35 * j, (u - IN + .02 - .03 * j) / .26, g, (math.pi / 2 - .3, 0, 0)) for j in range(2)]; rd = random.Random(12); P = [(rd.uniform(-1, 1), rd.uniform(.9, 1.8), rd.uniform(0, TAU), rd.uniform(-.8, .3)) for _ in range(34)]; t = cl((u - .72) / .28)
    for j, (x, z, r, y) in enumerate(P): o = box((x * 1.5 * smooth(t * 1.3) ** .6 if t > 0 else 0, y, .2 + z * 2.6 * t * (1.25 - t)), (.07, .012, .05), mat("iwai" + str(j % 3), ("#FFD35A", "#5CC79A", "#F4F0E4")[j % 3], .5, .5), (r + t * 8, t * 6, r), 0); o.name = f"iw{j}"; o.scale = (max(.001, math.sin(math.pi * cl(t * .85))),) * 3
    akari((0, -.6, .7), 1.0, 1.05); point((XT(HERO), -.7, .9), 30 * smooth((u - .55) / .08), "#FFE2A0", .3); c = smooth((u - .45) / .4); cam((lerp(.6, -.2, u), lerp(-6.4, -4.1, c), lerp(2.2, 5.0, c)), (0, lerp(-.7, .10, c), lerp(1.35, .10, c)), 60, 7)
SH = dict(op=s_op, fuda=s_fuda, zeni=s_zeni, hone=s_hone, umi=s_umi, yuki=s_yuki, america=s_america, cafe=s_cafe, machi=s_machi, akari=s_akari, kieru=s_kieru, riichi=s_riichi, kotatsu=s_kotatsu, ima=s_ima)
if __name__ == "__main__": main(SH, {})

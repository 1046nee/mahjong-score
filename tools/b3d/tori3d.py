# -*- coding: utf-8 -*-
"""一索の鳥（3Dの本物の鳥。2026-12-31 ユーザーの指定「平面ではなく、本当の鳥みたいに」）。どの動画でも、一索の鳥は、これを使う（平らな牌の絵を羽ばたかせない）。
牌の絵のとおり: 赤い大きな尾羽に、白い輪の目玉もよう・緑の羽・緑のうろこもようの背と首・白い腹・赤い足。羽は1枚ずつ、骨組みから毎コマ計算して植える（同じ値なら、いつも同じ形）。
  tori(p, R, k, hiraki=1, tobi=0, hane=0, mai=0, kubi=(0, 0), t=0)
    p 足もとの場所・R 向き（Matrix 3x3。何もしないと -Y を向く）・k 大きさ（1＝高さ約1.3）
    hiraki 尾羽の開き 0〜1・tobi 立つ 0 → 飛ぶ 1・hane つばさの開き 0〜1・mai 羽ばたきの角度（ラジアン。上が+）・kubi（左右, 上下）首の向き・t ゆれの時間（秒）
見本: bpyvenv/bin/python tools/b3d/tori3d.py <出力のフォルダ>"""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
A = lambda *v: np.array(v, float)
def _nz(v): return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))
def _cr(P, s):
    """点のならびを、なめらかにつなぐ（s＝0〜1 の並び）"""
    P = np.asarray(P, float); n = len(P) - 1; x = np.clip(np.asarray(s, float), 0, 1) * n; i = np.minimum(x.astype(int), n - 1); f = (x - i)[:, None]
    g = lambda j: P[np.clip(j, 0, n)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
C_ = lambda h: A(*[((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)])
MIDORI, FUKA, WAKA, SHIRO, AKA, KURAKA, KIN = C_("#12804F"), C_("#0A4A38"), C_("#6CC48A"), C_("#FBF6E8"), C_("#D3281F"), C_("#7E1414"), C_("#F2B544")
# ---------------- 材質 ----------------
def _mat(n, kind):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]; I = b.inputs
    def se(k, v):
        if k in I: I[k].default_value = v
    at = N.new("ShaderNodeVertexColor"); at.layer_name = "Col"; col = at.outputs[0]
    if kind in ("hane", "ume", "o"):
        uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UV"; sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0])
        def ma(op, a, b_=None, c=None):
            q = N.new("ShaderNodeMath"); q.operation = op
            for i, x in enumerate((a, b_, c)):
                if x is None: continue
                if isinstance(x, (int, float)): q.inputs[i].default_value = x
                else: L.new(x, q.inputs[i])
            return q.outputs[0]
        ax = ma("ABSOLUTE", ma("SUBTRACT", sp.outputs[0], .5)); ph = ma("ADD", ma("MULTIPLY", sp.outputs[1], 60 if kind == "ume" else 210), ma("MULTIPLY", ax, -30 if kind == "ume" else -95)); w = ma("MULTIPLY_ADD", ma("SINE", ph), .5, .5)      # 羽の、ななめの細いすじ
        jiku = ma("LESS_THAN", ax, .0 if kind == "ume" else .022)      # まん中の軸
        if kind == "o":      # 白い輪: 羽の幅をもとにした円。縦と横の比は、羽ごとに Col の A に入っている
            dy = ma("MULTIPLY", ma("MULTIPLY", ma("SUBTRACT", sp.outputs[1], .86), at.outputs[1]), 20.0); d = ma("SQRT", ma("ADD", ma("POWER", ma("MULTIPLY", ax, 2.0), 2.0), ma("POWER", dy, 2.0)))
            wa = ma("MULTIPLY", ma("SMOOTH_MIN", 1.0, ma("MAXIMUM", ma("MULTIPLY", ma("SUBTRACT", d, .30), 14.0), 0.0), .1), ma("MINIMUM", 1.0, ma("MAXIMUM", ma("MULTIPLY", ma("SUBTRACT", .76, d), 14.0), 0.0)))
            m0 = N.new("ShaderNodeMix"); m0.data_type = "RGBA"; L.new(wa, m0.inputs[0]); L.new(col, m0.inputs[6]); m0.inputs[7].default_value = (*SHIRO, 1); col = m0.outputs[2]; jiku = ma("MULTIPLY", jiku, ma("SUBTRACT", 1.0, wa))
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; L.new(ma("MULTIPLY", w, .34), mx.inputs[0]); L.new(col, mx.inputs[6]); mx.inputs[7].default_value = (.35, .35, .35, 1)
        m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; L.new(ma("MULTIPLY", jiku, .7), m2.inputs[0]); L.new(mx.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (*(WAKA * .9), 1); col = m2.outputs[2]
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .004; L.new(w, bp.inputs["Height"]); L.new(bp.outputs[0], I["Normal"])
    L.new(col, I["Base Color"]); se("Roughness", .42); se("Sheen Weight", .25); se("Sheen Roughness", .4); se("Specular IOR Level", .5)
    if kind in ("hane", "ume", "o"): se("Thin Film Thickness", 330.0); se("Thin Film IOR", 1.38)
    if kind == "tsuya": se("Roughness", .12); se("Coat Weight", 1.0); se("Sheen Weight", 0)
    return m
def _obj(name, V, F, C, U=None, mat="tori_hada", kind="hada", par=None, smooth=True, al=None):
    me = bpy.data.meshes.new(name); me.from_pydata(V.reshape(-1, 3).tolist(), [], F.tolist() if hasattr(F, "tolist") else F); a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); c = np.ones((len(me.vertices), 4), np.float32); c[:, :3] = C.reshape(-1, 3); c[:, 3] = 1 if al is None else al.ravel(); a.data.foreach_set("color", c.ravel())
    if U is not None:
        l = me.uv_layers.new(name="UV"); ix = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", ix); l.data.foreach_set("uv", U.reshape(-1, 2)[ix].astype(np.float32).ravel())
    me.materials.append(_mat(mat, kind)); me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = par; return o
# ---------------- 羽を、まとめて植える ----------------
_G = {}
def _grid(nl, nw):
    if (nl, nw) not in _G: i, j = np.meshgrid(np.arange(nl - 1), np.arange(nw - 1), indexing="ij"); a = (i * nw + j).ravel(); _G[nl, nw] = np.stack((a, a + 1, a + nw + 1, a + nw), 1)
    return _G[nl, nw]
def hane_mesh(R, D, N, L, W, iro, nl=9, nw=5, sori=.12, maru=.10, saki=.55, moto=.35, naname=0.0, tsume=1.0):
    """羽を n枚。R 根もと・D のびる向き・N 表の向き・L 長さ・W 幅（半分）。iro(a, x, k)→色（a 長さ0〜1・x 幅-1〜1・k 何枚目）。sori 長さのそり・maru 幅の丸み・saki 先の丸み・moto 根もとの細さ・naname 左右のかたより"""
    n = len(R); D = _nz(D); N = _nz(N - (N * D).sum(-1, keepdims=True) * D); S = np.cross(D, N); L, W = np.broadcast_to(L, (n,)), np.broadcast_to(W, (n,)); nn = np.broadcast_to(naname, (n,))
    a = 1 - (1 - np.linspace(0, 1, nl)) ** tsume; x = np.linspace(-1, 1, nw); aa, xx = np.meshgrid(a, x, indexing="ij")
    pr = (moto + (1 - moto) * np.sin(np.minimum(1, aa / .62) * math.pi / 2)) * np.sqrt(np.clip(1 - np.clip((aa - (1 - saki)) / saki, 0, 1) ** 2.4, 0, 1))      # 幅の形
    wd = xx * pr; P = R[:, None, None] + D[:, None, None] * (L[:, None, None] * aa)[..., None] + S[:, None, None] * (W[:, None, None] * (wd + nn[:, None, None] * pr * .35))[..., None]
    P = P + N[:, None, None] * ((-sori * L[:, None, None] * aa ** 2) - maru * W[:, None, None] * wd ** 2 * 2)[..., None]
    C = iro(aa[None], xx[None], np.arange(n)[:, None, None]); F = (_grid(nl, nw)[None] + (np.arange(n) * nl * nw)[:, None, None]).reshape(-1, 4); U = np.broadcast_to(np.stack((xx * .5 + .5, aa), -1), (n, nl, nw, 2))
    return P, F, np.broadcast_to(C, P.shape), U
mz = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]
sm = lambda x: (lambda y: y * y * (3 - 2 * y))(np.clip(x, 0, 1))
def _tube(P, r, n=10):
    P = np.asarray(P, float); T = _nz(np.gradient(P, axis=0)); X = _nz(np.cross(T, A(.13, .31, 1.0))); Y = np.cross(T, X); q = np.linspace(0, 2 * math.pi, n, endpoint=False); r = np.broadcast_to(r, (len(P),))
    V = P[:, None] + r[:, None, None] * (np.cos(q)[None, :, None] * X[:, None] + np.sin(q)[None, :, None] * Y[:, None]); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]
    return V, F + [tuple(range(n))[::-1], tuple((len(P) - 1) * n + j for j in range(n))]
def tori(p=(0, 0, 0), R=None, k=1.0, hiraki=1.0, tobi=0.0, hane=0.0, mai=0.0, kubi=(0.0, 0.0), t=0.0, name="tori", mabataki=0.0):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); M = (R.to_4x4() if R is not None else Matrix.Identity(4)); e.matrix_world = Matrix.Translation(Vector(p)) @ M @ Matrix.Scale(k, 4)
    f, h, o = float(tobi), float(sm(hane)), float(sm(hiraki)); lp = lambda a, b, q=f: np.asarray(a, float) * (1 - q) + np.asarray(b, float) * q; iki = .006 * math.sin(t * 2.4)
    # --- 体と首（1本の背骨） ---
    c0, c1 = kubi; tate = [(0, .36, .56), (0, .24, .60), (0, .06, .60), (0, -.14, .61), (0, -.27, .69), (0, -.29, .84), (.05 * c0, -.245, .99), (.10 * c0, -.255, 1.13 + .04 * c1), (.15 * c0, -.315, 1.215 + .06 * c1)]; yoko = [(0, .36, .60), (0, .24, .61), (0, .06, .60), (0, -.14, .60), (0, -.30, .62), (.02 * c0, -.45, .66), (.05 * c0, -.585, .70 + .03 * c1), (.09 * c0, -.70, .735 + .05 * c1), (.13 * c0, -.79, .75 + .07 * c1)]
    K = lp(tate, yoko); K[4:, 2] += .010 * math.sin(t * 1.9); rr = [.045, .115, .185 + iki, .190 + iki, .140, .086, .060, .058, .070]; ns, nq = 46, 22; s = np.linspace(0, 1, ns); C = _cr(K, s); r = _cr(np.array(rr)[:, None], s)[:, 0]; T = _nz(np.gradient(C, axis=0)); X = _nz(np.cross(T, A(0, 0, 1)) * -1 + A(1e-4, 0, 0)); X[:] = _nz(X * np.sign(X[:, :1])); 
    Z = np.cross(X, T); Z *= np.where((Z[:, 2:] * 1 + Z[:, 1:2] * .8) < 0, -1, 1)      # 背中の方
    q = np.linspace(0, 2 * math.pi, nq, endpoint=False); V = C[:, None] + r[:, None, None] * (np.cos(q)[None, :, None] * X[:, None] * .92 + np.sin(q)[None, :, None] * Z[:, None]); V = np.concatenate((V, ), 0)
    hara = lambda ss, qq: sm((-np.sin(qq) + .12) / .5) * sm((.66 - ss) / .16) * sm((ss - .02) / .10)      # 白い腹の割合
    ss, qq = np.meshgrid(s, q, indexing="ij"); col = mz(mz(MIDORI, FUKA, sm((ss - .5) / .3) * .35), SHIRO, hara(ss, qq)); F = [(i * nq + j, i * nq + (j + 1) % nq, (i + 1) * nq + (j + 1) % nq, (i + 1) * nq + j) for i in range(ns - 1) for j in range(nq)] + [tuple(range(nq))]
    _obj(name + "_karada", V, F, col, par=e)
    # --- 体をおおう、うろこのような短い羽 ---
    Rf, Df, Nf, Lf, Wf, Cf = [], [], [], [], [], []
    for i in range(44):
        sr = .055 + .885 * (i / 43) ** .96; m = int(11 + 8 * math.sin(math.pi * min(1, sr / .82)) ** 1.0); cq = np.array([sr]); cc = _cr(K, cq)[0]; ra = _cr(np.array(rr)[:, None], cq)[0, 0]; j = min(ns - 1, int(sr * (ns - 1))); th = (np.arange(m) + .5 * (i % 2)) / m * 2 * math.pi
        nv = np.cos(th)[:, None] * X[j] * .92 + np.sin(th)[:, None] * Z[j]; j2 = max(0, j - 4); n2 = np.cos(th)[:, None] * X[j2] * .92 + np.sin(th)[:, None] * Z[j2]; hou = _nz((C[j2] + n2 * r[j2]) - (C[j] + nv * r[j])); no = _nz(np.cross(np.cross(hou, nv), hou)); Rf.append(C[j] + nv * r[j] * .97); Df.append(hou + no * .16); Nf.append(no); big = .066 + .046 * math.sin(math.pi * min(1, sr / .7)); Lf.append(np.full(m, big * 1.25)); Wf.append(np.full(m, max(.017, ra * math.pi / m * 1.22))); Cf.append(hara(np.full(m, sr), th))
    Rf, Df, Nf, Lf, Wf, Cf = map(np.concatenate, (Rf, Df, Nf, Lf, Wf, Cf)); rn = np.random.RandomState(4).rand(len(Rf))
    def ir(a, x, i): b = Cf[i]; g = mz(mz(FUKA, MIDORI, sm((a - .1) / .5) + 0 * i), WAKA, sm((np.sqrt(((a - .55) / .55) ** 2 + (x * .9) ** 2) - .62) / .22) * (.40 + .35 * rn[i])); return mz(g, SHIRO * (.90 + .10 * a[..., None]), b + 0 * a)
    P_, F_, C2, U_ = hane_mesh(Rf, Df, Nf, Lf, Wf, ir, 6, 5, .10, .16, .62, .55); _obj(name + "_uroko", P_, F_, C2, U_, "tori_ume", "ume", e)
    # --- つばさ ---
    for sd in (-1, 1):
        S0 = _cr(K, [.36])[0] + A(sd * .165, 0, .070); am = float(mai) * h; g = lambda a, b: S0 + A(*[x * w for x, w in zip(lp(a, b, h), (sd, 1, 1))])
        E, W_, H = g((.040, .16, -.050), (.27, .05, .03)), g((.050, -.03, -.040), (.56, -.10, .04)), g((.048, .20, -.070), (.80, -.03, .03))
        def mawasu(P, D, N, soto):
            """羽ばたき: 肩を中心に、体の前後の軸で回す。先の方は、少しおくれてしなる"""
            a = sd * (am * (1.0 + .45 * soto)); c, s_ = np.cos(a), np.sin(a); Ro = lambda v, o_=0: np.stack((c * (v[:, 0] - o_ * S0[0]) + s_ * -1 * (v[:, 2] - o_ * S0[2]) * 1, v[:, 1], s_ * (v[:, 0] - o_ * S0[0]) + c * (v[:, 2] - o_ * S0[2])), 1) + (np.stack((np.full(len(v), S0[0]), 0 * a, np.full(len(v), S0[2])), 1) if o_ else 0); return Ro(P, 1), Ro(D), Ro(N)
        up = _nz(lp((sd * .95, 0, .35), (0, .05, 1), h)[None])[0]; out = []
        def retsu(n, a, b, d0, d1, dt, L0, L1, W0, lift, kind, u0, u1):
            u = np.linspace(0, 1, n); P = a[None] * (1 - u[:, None]) + b[None] * u[:, None] + up[None] * lift; an = np.radians(d0 + (d1 - d0) * u); Do = np.stack((sd * np.cos(an), np.sin(an), 0 * an - .02), 1); Dt = np.stack((sd * (.02 + 0 * u), 1 + 0 * u, -.16 - .10 * dt * u), 1); D = _nz(Do * h + Dt * (1 - h)); N = np.tile(up, (n, 1)); so = u0 + (u1 - u0) * u; out.append((*mawasu(P, D, N, so), (L0 + (L1 - L0) * u) * (.82 + .18 * h), np.full(n, W0), np.full(n, kind), u))
        retsu(10, W_, H, 78, 8, 1.0, .47, .56, .070, .000, 0, .55, 1.0); retsu(10, E, W_, 96, 80, .6, .37, .46, .066, .004, 0, .2, .55); retsu(4, S0 + A(sd * .02, .04, 0), E, 100, 96, .3, .30, .36, .064, .006, 0, 0, .2)
        retsu(9, W_, H, 74, 14, .9, .27, .24, .056, .014, 1, .55, 1.0); retsu(11, S0, W_, 98, 78, .5, .22, .26, .056, .018, 1, 0, .55); retsu(16, S0 + A(0, -.02, .0), H, 96, 40, .5, .135, .12, .050, .026, 2, 0, 1.0); retsu(18, S0 + A(0, -.05, .0), H, 92, 50, .4, .10, .085, .042, .034, 2, 0, 1.0)
        R_, D_, N_, L_, Wd, Kd, Ux = map(np.concatenate, zip(*out))
        def iw(a, x, i):
            kd = Kd[i]; e_ = np.sqrt(((a - .60) / .20) ** 2 + ((np.abs(x) - .42) / .34) ** 2); shi = (1 - sm((e_ - .75) / .3)) * (kd < 2); base = mz(FUKA, MIDORI, sm((a - .05) / .6) + 0 * i); tip = sm((a - .82) / .12)
            return mz(mz(mz(base, WAKA, tip * (.35 + .4 * (kd == 2))), SHIRO, shi * (.92 - .30 * (kd == 0) * (a < .3))), WAKA, sm((np.abs(x) - .86) / .1) * .5)
        P_, F_, C2, U_ = hane_mesh(R_, D_, N_, L_, Wd, iw, 12, 7, -.05 + .10 * h, .22, .34, .45, .25 * sd); _obj(f"{name}_hane{sd}", P_, F_, C2, U_, "tori_hane", "hane", e)
        if h < .98:      # たたんだ時の肩: 短い羽でおおった、なめらかな丸み（前から見て、つけ根が見えないように）
            gg = 1 - h; m1, m2 = 7, 12; a_, b_ = np.meshgrid(np.linspace(.25, 2.2, m1), np.linspace(0, 2 * math.pi, m2, endpoint=False), indexing="ij"); nn_ = np.stack((np.sin(a_) * np.cos(b_), -np.cos(a_), np.sin(a_) * np.sin(b_)), -1).reshape(-1, 3); ce_ = S0 + A(sd * .012, .055, -.020); rd_ = A(.046, .115, .074) * gg; ps = ce_ + nn_ * rd_; dr = np.stack((nn_[:, 0] * .2, 1 + 0 * nn_[:, 0], nn_[:, 2] * .1 - .10), 1) - nn_ * (dr_ := (nn_ * A(0, 1, 0)).sum(-1, keepdims=True)) + nn_ * .10
            P_, F_, C2, U_ = hane_mesh(ps, dr, nn_, .075 * gg + 1e-4, .034 * gg + 1e-4, lambda a, x, i: mz(mz(FUKA, MIDORI, sm((a - .1) / .5) + 0 * i), WAKA, sm((np.sqrt(((a - .55) / .55) ** 2 + (x * .9) ** 2) - .66) / .22) * .5 + 0 * i), 6, 5, .10, .16, .62, .55); _obj(f"{name}_kata{sd}", P_, F_, C2, U_, "tori_ume", "ume", e)
        ude, _, _ = mawasu(np.array([S0, E, W_, H]), np.zeros((4, 3)), np.zeros((4, 3)), np.array([0, .2, .55, 1.0])); V, F = _tube(_cr(ude + up * .012, np.linspace(0, 1, 14)), np.linspace(.036, .013, 14) * (.75 + .25 * h), 10); _obj(f"{name}_ude{sd}", V, F, np.tile(MIDORI, (V.size // 3, 1)), par=e)
    # --- 尾羽: 開くと、うしろに立つ赤い扇。白い輪の目玉もよう ---
    B = _cr(K, [.02])[0]; R_, D_, N_, L_, Wd, Kd = [], [], [], [], [], []
    for n, Lo, Lt, sp, kn, w, back in ((25, 1.02, 1.10, 112, 0, .062, .02), (20, .84, .92, 104, 1, .062, -.005), (15, .66, .74, 94, 1, .060, -.03), (10, .46, .54, 82, 1, .056, -.055)):
        u = (np.arange(n) - (n - 1) / 2) / ((n - 1) / 2); an = np.radians(sp * u) * o; yure = .030 * np.sin(t * 2.1 + u * 5 + kn) * (.4 + .6 * f); Do = np.stack((np.sin(an), .30 + 0 * u, np.cos(an)), 1); Dt = np.stack((u * (.10 + .10 * f), 1 + 0 * u, -.20 + .22 * f + .03 * np.cos(u * 3) + yure), 1); D = _nz(_nz(Do) * o + _nz(Dt) * (1 - o)); R_.append(B[None] + np.stack((u * .035, back * o + 0 * u, .02 * np.cos(u * 1.5) + back * .4 * (1 - o)), 1)); D_.append(D)
        N_.append(np.tile(_nz((A(0, -1, .30) * o + A(0, .15, 1) * (1 - o))[None])[0], (n, 1))); L_.append(Lt * (1 - o) + Lo * o * (1 - .06 * u ** 2) + 0 * u); Wd.append(np.full(n, w)); Kd.append(np.full(n, kn))
    R_, D_, N_, L_, Wd, Kd = map(np.concatenate, (R_, D_, N_, L_, Wd, Kd))
    def it(a, x, i):
        red = mz(KURAKA, AKA, sm((a - .15) / .55) + 0 * i); red = mz(red, MIDORI, sm((.42 - a) / .25) * .85 + 0 * i); return mz(red, MIDORI, sm((a - .945) / .03) * .85 + 0 * i + 0 * x)
    P_, F_, C2, U_ = hane_mesh(R_, D_, N_, L_, Wd, it, 22, 7, -.10 * o + .10 * (1 - o), .16, .13, .16, tsume=2.0); _obj(name + "_o", P_, F_, C2, U_, "tori_o", "o", e, al=np.broadcast_to((L_ / Wd / 20)[:, None, None], P_.shape[:3]))
    # --- 頭: くちばし・目・かんむり ---
    Hd = C[-1]; Fw = _nz(lp((.55 * c0, -1, -.10 + .5 * c1), (.4 * c0, -1, -.06 + .4 * c1))[None])[0]; Sd = _nz(np.cross(Fw, A(0, 0, 1))[None])[0]; Up = np.cross(Sd, Fw)
    n1, n2 = 12, 18; th = np.linspace(0, math.pi, n1); ph = np.linspace(0, 2 * math.pi, n2, endpoint=False); a_, b_ = np.meshgrid(th, ph, indexing="ij"); loc = np.stack((np.sin(a_) * np.cos(b_) * .078, np.cos(a_) * .098, np.sin(a_) * np.sin(b_) * .080), -1); V = Hd + Fw * .012 + loc[..., :1] * Sd + loc[..., 1:2] * Fw + loc[..., 2:] * Up; F = [(i * n2 + j, i * n2 + (j + 1) % n2, (i + 1) * n2 + (j + 1) % n2, (i + 1) * n2 + j) for i in range(n1 - 1) for j in range(n2)]
    fc = sm((np.abs(loc[..., 0]) / .078 - .35) / .3) * sm((loc[..., 1] + .01) / .04) * sm((.055 - np.abs(loc[..., 2] + .006)) / .02); _obj(name + "_atama", V, F, mz(MIDORI * np.ones(V.shape), SHIRO, fc), par=e)
    for up_, L0, z0, c in ((1, .125, .010, KIN), (-1, .098, -.016, KIN * .8)):
        u = np.linspace(0, 1, 9); P = Hd + Fw[None] * (.085 + L0 * u)[:, None] + Up[None] * (z0 - (.040 if up_ > 0 else .012) * u ** 2)[:, None]; V, F = _tube(P, (.026 if up_ > 0 else .020) * (1 - u) ** .8 + .0015, 12); _obj(f"{name}_kuchi{up_}", V, F, np.tile(c, (V.size // 3, 1)), mat="tori_tsuya", kind="tsuya", par=e)
    for sd in (-1, 1):
        ce = Hd + Sd * sd * .050 + Fw * .040 + Up * .014
        for nm, rd, cc, ofs, sq in (("shiro", .0290, SHIRO, 0, 1), ("kuro", .0245, A(.006, .006, .006), .0070, 1), ("hikari", .0060, A(1, 1, 1) * 1.0, .0262, 1)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=rd); q_ = bpy.context.object; q_.name = f"{name}_{nm}{sd}"; me = q_.data; ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", np.tile(np.append(cc, 1.0), len(me.vertices)).astype(np.float32)); me.materials.append(_mat("tori_tsuya", "tsuya")); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); q_.parent = e; q_.matrix_parent_inverse = Matrix.Identity(4)
            di = _nz((Sd * sd * .86 + Fw * .50)[None])[0]; q_.location = ce + di * ofs + (Up * .010 + Fw * .004 if nm == "hikari" else 0); q_.scale = (1, 1, max(.08, 1 - mabataki))
    n = 7; u = np.linspace(-1, 1, n); Rk = np.tile(Hd + Up * .066 - Fw * .015, (n, 1)); Dk = Up[None] * 1.0 - Fw[None] * (.35 + .55 * u[:, None]) + Sd[None] * (.10 * np.sin(u * 4))[:, None]; tip = Rk + _nz(Dk) * (.125 - .02 * u ** 2)[:, None]
    for i in range(n): V, F = _tube(np.linspace(Rk[i], tip[i], 5), .0032, 6); _obj(f"{name}_kan{i}", V, F, np.tile(MIDORI, (V.size // 3, 1)), par=e)
    P_, F_, C2, U_ = hane_mesh(tip - _nz(Dk) * .012, Dk, np.tile(Sd, (n, 1)), .052, .020, lambda a, x, i: mz(MIDORI, AKA, sm((a - .45) / .2) + 0 * i + 0 * x), 7, 5, 0, .1, .6, .3); _obj(name + "_kansaki", P_, F_, C2, U_, "tori_hane", "hane", e)
    # --- 赤い足 ---
    for sd in (-1, 1):
        hip = A(sd * .075, .02, .47); st = [hip, (sd * .085, -.015, .33), (sd * .085, .055, .215), (sd * .085, .010, .035)]; fl = [hip, (sd * .07, .10, .46), (sd * .065, .26, .47), (sd * .06, .42, .49)]; Q = lp(st, fl); V, F = _tube(_cr(Q, np.linspace(0, 1, 18)), np.concatenate((np.linspace(.055, .020, 6), np.full(12, .0155))), 10); cl_ = np.tile(AKA, (V.size // 3, 1)); cl_[:60] = SHIRO; _obj(f"{name}_ashi{sd}", V, F, cl_, par=e)
        for ang, L0 in ((-38, .125), (0, .150), (38, .125), (180, .075)):
            r_ = math.radians(ang); d = A(math.sin(r_) * sd, -math.cos(r_), 0); u = np.linspace(0, 1, 8); P = Q[3][None] + d[None] * (L0 * u)[:, None] * (1 - .45 * f) + np.stack((0 * u, .10 * f * u, (-.022 + .020 * np.sin(u * math.pi)) * (1 - f) - .03 * f * u), 1); V, F = _tube(P, np.where(u < .82, .0135, .0135 * (1 - (u - .82) / .19) + .002), 8); _obj(f"{name}_yubi{sd}_{ang}", V, F, np.tile(AKA, (V.size // 3, 1)), par=e)
    return e
if __name__ == "__main__":
    import sys, os
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); sc = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    RZ = lambda a: Matrix.Rotation(a, 3, "Z"); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.32, .52, .60, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
    bpy.ops.mesh.primitive_plane_add(size=30); g = bpy.context.object; m = bpy.data.materials.new("yuka"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.02, .16, .10, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .9; g.data.materials.append(m)
    for loc, en, sz in (((-2.4, -3.2, 4.2), 330, 2.0), ((3.2, -1.6, 2.4), 110, 2.5), ((.5, 3.2, 3.6), 260, 1.6)): bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object; l.data.energy = en; l.data.size = sz; l.rotation_euler = (Vector((0, 0, .8)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("c"); cm = bpy.data.objects.new("c", cd); sc.collection.objects.link(cm); sc.camera = cm; cd.lens = 62; sc.render.engine = "CYCLES"; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 480, 600; sc.view_settings.view_transform = "Standard"
    P = [("tatsu", dict(hiraki=1, t=.4), ((-1.5, -4.9, 1.6), (0, 0, .98))), ("yoko", dict(hiraki=.0, t=.4, kubi=(.0, .1)), ((-4.6, -1.5, 1.4), (0, .25, .75))), ("tobu", dict(p=(0, 0, .5), hiraki=.12, tobi=1, hane=1, mai=.45, t=.4), ((-2.9, -4.5, 2.1), (0, .1, 1.15))), ("kao", dict(hiraki=1, t=.4, kubi=(-.5, .1)), ((-.75, -2.15, 1.35), (0, -.2, 1.08)))]
    for n, kw, (c, a) in P:
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        e = tori(**kw); cm.location = c; cm.rotation_euler = (Vector(a) - Vector(c)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = f"{out}/{n}.png"; bpy.ops.render.render(write_still=True)
        for x in list(e.children_recursive) + [e]: bpy.data.objects.remove(x, do_unlink=True)

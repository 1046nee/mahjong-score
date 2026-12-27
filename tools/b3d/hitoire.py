# -*- coding: utf-8 -*-
"""**手だけの場面に、体ごとの4人を座らせる道具**（2026-12-26 ユーザーの指定「腕だけを画面の外から長くのばさない」）。
kagaku3d.py の部品で作った場面（suwaru3d.py・sekai3d.py など）は、卓の面が z 0・1m＝10。ここで 1/10 にして、scene.py の人（hitob3d.py の4人）の世界へ置く。
場面の中の「席 s の手」（ude など）は、腕を描かずに場所だけ覚えて、そこへ手が届くように人を座らせる。自分（席0）だけは、自分の目で見る絵なので、袖が画面の下から入る形のまま
  <bpyの入ったpython> hitoire.py --video suwaru --frames op@.2,kari@.8 --size 270x480 --samples 8 --out <出力先> （ほかの引数は hitob3d.py と同じ）
  コマ: … --video suwaru --tl rt.json --part 0/4 --out <出力先>　検査: … --tl rt.json --yure <記録>.pkl
動画ごとの決まりは <動画>_hito.py（SRC＝場面のファイル・HITO＝場面ごとの人・CAM＝撮り方の直し・FU＝足す場面）"""
import os, sys
if "_HITOIRE" not in globals():
    _d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d); _src = open(os.path.join(_d, "scene.py"), encoding="utf-8").read(); _a = 'SCENE + "3d.py"'; assert _a in _src
    sys.argv += ["--scene", "hitob"]; _g = {"__name__": "__main__", "__file__": os.path.join(_d, "scene.py"), "_HITOIRE": 1}; exec(compile(_src.replace(_a, '"hitoire.py"'), "scene.py", "exec"), _g); sys.exit(0)
_D = os.path.dirname(os.path.abspath(__file__)); _h = open(os.path.join(_D, "hitob3d.py"), encoding="utf-8").read(); _i, _j, _k = _h.index("BA = {"), _h.index("def kesu():"), _h.index('if arg("--tl"'); exec(compile(_h[:_i], "hitob3d.py", "exec"))
VIDEO = arg("--video", ""); KK = .1; HITO, CAM, FU, KKS, ATO = {}, {}, {}, {}, {}      # KKS＝場面ごとの縮め方（場面の1が、何mか。無ければ .1）
_pc = os.environ.get("PAI_CACHE", "")
if _pc and os.path.exists(_pc):
    with bpy.data.libraries.load(_pc) as (_f, _t): _t.meshes = [n for n in _f.meshes if n.startswith("t_") and n[2:] not in X._T]
    for _m in _t.meshes: _m.use_fake_user = True; X._T[_m.name[2:]] = _m
MESH0 |= {m.name for m in bpy.data.meshes}
TE_L = []      # この場面で覚えた手 [(席, 右+1/左-1, 場所, 親)]
def sekai(p, par=None):
    """場面の中の場所 → 人のいる世界"""
    p = V3(p); p = par.matrix_world @ p if par else p; return V3((p.x * KK, p.y * KK, p.z * KK + TOPM))
def oboeru(s, p, side=1, par=None): TE_L.append((s, 1 if side > 0 else -1, V3(p), par))
def isu2(s, back, C=(0, 0, 0)): return isu(0, s, C, back)
def suwaraseru(i, s, face, H, lean, yoru, yuka=False, turn=0.0, nod=0.0, C=(0, 0, 0), tilt=0.0):
    """席 s に座らせる。H＝{1: 右手, -1: 左手}（世界の場所）。手の無いほうは、卓のふちに置く。yuka＝床に座る（いすと足を出さない。こたつのふとんが隠す）"""
    c = V3(C); L = lambda sd: V3(Rz(s).inverted() @ (V3(H[sd]) - c)) if sd in H else TB(.15 * sd, -.50, TOPM + .035)      # 席から見た場所
    B = PEOPLE[NM[i]]["body"]; o = B.get("lean_max"); B["lean_max"] = lean; h = tuple(L(sd) - V3((0, yoru, 0)) for sd in (1, -1))
    try: suwaru(i, s, face, h, turn=turn, nod=nod, C=C, back=-yoru, stool=not yuka, ashi=not yuka, tilt=tilt)
    finally: B.pop("lean_max") if o is None else B.__setitem__("lean_max", o)
def yomu(fn, kae=()):
    """場面のファイルを読んで、名前つきの箱（モジュール）にする。kae＝読む時に書きかえる所 [(前, 後)]"""
    import types; m = types.ModuleType(fn); m.__file__ = os.path.join(_D, fn + ".py"); x = open(m.__file__, encoding="utf-8").read()
    for a, b in kae: assert x.count(a) == 1, a; x = x.replace(a, b)
    exec(compile(x, fn + ".py", "exec"), m.__dict__); m.sc = sc; return m
def miru(t, w, el, az=0.0, sh=.035, k=3.2, fs=8.0):
    """人の世界のカメラ。t（m）を、画面の上から46%に置く。w＝そこの横幅（m）・el＝見下ろす角度・az＝右へ回りこむ角度"""
    e, a = math.radians(el), math.radians(az); D = w * k; t = V3(t); cam.location = t + V3((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * D; cam.rotation_euler = (math.pi / 2 - e, 0, a); cam_data.lens = 36 * D / w; cam_data.sensor_width = 36; cam_data.shift_x = 0; cam_data.shift_y = -sh * 16 / 9; cam_data.dof.focus_distance = D; cam_data.dof.aperture_fstop = fs; sc.camera = cam
def owari4(u, f=None, H=None, haikei={}, T_=.56):
    """締め（全動画で同じ形）: 卓を囲んで、4人が手をふって笑う。f(C, T_)＝卓の上の物・H＝{人: (右手, 左手)} 物を持つ人の手"""
    studio(**dict(dict(k=1.05, c="#2F98A8", c2="#17606E"), **haikei)); C = V3((0, -1.16, 0)); taku_(C, top=T_, led=(25000,) * 4); a = u * 24; h = [(FURU(1, a), L0), (FURU(1, a + 1), FURU(-1, a)), (FURU(1, a + 2), FURU(-1, a + 1)), (R0, FURU(-1, a + 2))]
    for i, v in (H or {}).items(): h[i] = v
    narabu4(tuple(h), ("joy", "smile", "joy", "smile"), u=u); f and f(C, T_); cam_((.0, -5.6, 1.95), (0, -.70, 1.06), 74, 8)
MOTU = lambda s, a=0.0: V3((s * (.31 + .012 * math.sin(a)), -.68, 1.30 + .015 * math.sin(a * 1.3)))      # 物を高く持つ手
exec(compile(open(os.path.join(_D, VIDEO + "_hito.py"), encoding="utf-8").read(), VIDEO + "_hito.py", "exec"))
def utsusu():
    """場面のカメラを、人の世界のカメラ（cam）へ写す"""
    c = sc.camera; d = c.data
    if c is not cam:
        c.parent = None; cam.location = sekai(c.location); cam.rotation_euler = c.rotation_euler; sc.camera = cam
        for n in ("lens", "shift_x", "shift_y", "sensor_width", "sensor_fit"): setattr(cam_data, n, getattr(d, n))
        cam_data.dof.use_dof = d.dof.use_dof; cam_data.dof.focus_distance = d.dof.focus_distance * KK; cam_data.dof.aperture_fstop = d.dof.aperture_fstop; cam_data.clip_start = .02; cam_data.clip_end = 60
BA = {}
def hiraku(k):
    def f(u):
        global KK
        KK = KKS.get(k, .1); TE_L.clear(); r, _ = oku_(lambda: SW.SH[k](u), (0, 0, TOPM), KK); bpy.context.view_layer.update(); utsusu(); q = HITO.get(k)
        if k in CAM: CAM[k](u)
        if q is None: return
        q = dict(q(u) if callable(q) else q); yk = q.get("yuka", False)
        for s in q.get("seki", (1, 2, 3)):
            H = {sd: V3(p) for s_, sd, p, par in TE_L if s_ == s}; H = {sd: sekai(p) for sd, p in H.items()}; g = lambda n, d: q[n][s] if isinstance(q.get(n), (tuple, list)) else q.get(n, d); suwaraseru(s, s, g("kao", "n"), H, g("lean", .30), g("yoru", .08), yk, g("turn", 0.0), g("nod", .06), tilt=g("tilt", 0.0))
        if ATO.get(k): RT(0).location.z += ATO[k]      # 上から落ちて座る人
    return f
BA.update({k: hiraku(k) for k in SW.SH if k not in FU}); BA.update(FU)
_q = _h[_j:_k]
for _a, _b in (("[bpy.data.objects.remove(o, do_unlink=True) for o in [o for o in bpy.data.objects if o.name not in MOTO]]", "bpy.data.batch_remove([o for o in bpy.data.objects if o.name not in MOTO])"),
    ("[bpy.data.meshes.remove(m) for m in [m for m in bpy.data.meshes", "bpy.data.batch_remove([m for m in bpy.data.meshes"), ('not m.name.startswith("wa0")]]', 'not m.name.startswith("wa0")])')): assert _q.count(_a) == 1, _a; _q = _q.replace(_a, _b)
exec(compile("W0 = sc.world\n" + _q, "hitob3d.py", "exec")); _haichi = haichi; _BCg = bbox.__globals__["_BC"]; _BC0 = dict(_BCg)
def haichi(nm, u): _BCg.clear(); _BCg.update(_BC0); cam_data.shift_x = cam_data.shift_y = 0; _haichi(nm, u); sc.view_settings.exposure = EXPO.get(nm, 0)
KG.KIRI.update(getattr(SW, "KIRI", {}))
if arg("--tl", ""): KG.OUT = OUT; [KG.ugokasu(haichi, BA, heads_)]; sys.exit(0)
for q_ in (arg("--frames", "") or ",".join(BA)).split(","):
    nm, u_ = (q_.split("@") + [None])[:2]; t0 = time.time(); haichi(nm, float(u_) if u_ else .5); fp = os.path.join(OUT, q_.replace("@", "_") + ".png"); json.dump(heads_(), open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", q_, round(time.time() - t0, 1), flush=True)

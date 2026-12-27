# -*- coding: utf-8 -*-
"""「全自動卓の、50年」の、機械の場面（A の担当: op・han・han_gi・zen_ma・zen_su・zen_tu・ana_ng・ana・dice・hai_gi・jou・matome）。人の場面は shinkah3d.py（B の担当）。
  CZ_FONT=<Noto Sans JP の太字> bpyvenv/bin/python tools/b3d/shinka3d.py --shots op@.1,ana@.7 --tag --size 360x640 --samples 24 --out <フォルダ> --mag <magjan_sim.py の npz> --jan <jansou_sim.py の npz>
全部の場面が、同じ雀荘・同じ卓・同じ機械（jansou3d.py の部品の関数と寸法を、そのまま読んで使う。写しを作らないので、形がずれない）。大きさは m（牌は KM 倍）。
卓は原点・卓の面は TOP・皿は JS.DRUM・山の通り道は y=-WY, z=ZW。昔の卓は、同じ形から「無い物」を引いて作る（furui）
FUDA3D: 部品に付ける札の場所 {"場面": [("字", (x, y, z) 世界の座標, 出る秒の割合), …]}"""
from kagaku3d import *
import kagaku3d as K3, xmas3d as X3, ast, tenbo
import jansou_sim as JS
from mathutils import Quaternion, Euler
B3 = os.path.dirname(os.path.abspath(K3.__file__)); KM = JS.TW / TW; tw, tl, tt = JS.TW, JS.TL, JS.TT; TOP, ZW, WY = JS.TOP, JS.ZW, JS.WY
SEC = dict(hensen=2.25, op=2.70, han=4.25, han_gi=4.03, zen_ma=2.56, zen_su=2.59, zen_tu=2.79, ana_ng=3.22, ana=3.77, dice=2.78, hai_gi=2.62, jou_gi=5.78, jou=2.87, matome=2.76)      # 場面の長さ（rt.json。物の速さを、秒で決めるため）
FUDA3D = {}
C34 = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]
_N = {}
def npz(k):
    if k not in _N: _N[k] = {q: v for q, v in np.load(arg("--" + k, "")).items()}
    return _N[k]
sg = lambda t, a, b: cl((t - a) / (b - a)); ease = smooth
# ================= 本物の機械（jansou3d.py）の関数を読む =================
def _yomu(f, kan=(), atai=(), G=None):
    """ファイル f の中の、関数 kan と、決まった値 atai だけを、名前の場所 G に作る"""
    t = ast.parse(open(os.path.join(B3, f), encoding="utf-8").read())
    def na(n): return {e.id for q in n.targets for e in (q.elts if isinstance(q, ast.Tuple) else [q]) if isinstance(e, ast.Name)}
    t.body = [n for n in t.body if (isinstance(n, ast.FunctionDef) and n.name in kan) or (isinstance(n, ast.Assign) and na(n) & set(atai))]
    for n in t.body:      # 店は、中だけ（おもての通りは作らない）
        if isinstance(n, ast.FunctionDef) and n.name == "room": i = next(i for i, x in enumerate(n.body) if isinstance(x, ast.Assign) and "fb" in na(x)); n.body = n.body[:i]
    exec(compile(t, f, "exec"), G); return G
J = dict(bpy=bpy, math=math, random=random, os=os, np=np, Vector=Vector, V3=V3, Matrix=Matrix, Quaternion=Quaternion, Euler=Euler, add=add, JS=JS, tenbo=tenbo, sc=sc, TOP=TOP, TW=tw, TL=tl, TT=tt, SCENE="shinka", _MESH={}, _BASE={}, _PM={}, _BC={}, FONT=os.environ.get("CZ_FONT", ""), rj=random.Random(3), ph_ok=lambda: False, ease=JS.ease, sg=JS.sg)
_yomu("scene.py", ("hexc",), (), J); _yomu("towns3d.py", ("_nodes", "pmat", "glow", "bbox", "curve_line", "light"), (), J); _yomu("gakuen3d.py", ("_mesh", "_obj", "flimb", "fsphere"), (), J)
J["mat"] = lambda n, c, r=.5, e=0, me=0: mat("jm_" + n, c, r, e, me)
_NT = {}
def deck_mesh(c, bk=None):
    """牌の形（m の大きさ・底が z=0）。bk＝背の色"""
    k = c + (bk or "")
    if k not in _NT:
        me = tile_mesh(c).copy(); me.transform(Matrix.Translation((0, 0, tt / 2)) @ Matrix.Scale(KM, 4)); me.use_fake_user = True
        if bk: [me.materials.__setitem__(i, mat("se" + bk, bk, .3, coat=.3)) for i, m in enumerate(me.materials) if m.name.startswith("back")]
        _NT[k] = me
    return _NT[k]
J["tile_mesh"] = J["deck_mesh"] = lambda c, bk=None: deck_mesh(c, bk if isinstance(bk, str) else None)
pmat, glow, hexc = J["pmat"], J["glow"], J["hexc"]
J.update(M_WHITE=pmat("jt_white", "#F7F6F2", .4, .03), M_RED=pmat("jt_red", "#C8321E", .4, .05), M_WIRE=pmat("jt_wire", "#1E1E20", .5, 0), M_WOODK=pmat("jt_woodk", "#7A5536", .55, .3, 14, .25))
_yomu("jansou3d.py", ("text3d", "xmat", "set_x", "clear_mat", "Rz", "ring_mesh", "lathe", "drum_build", "cyl_p", "carry", "seg7", "side_tone", "rr_pts", "_mk", "frame_mesh", "holed", "cover", "kicha_seat", "kicha", "side_plate", "pocket", "score_panel", "point_box", "die", "center_unit", "sq_ring", "table_shell", "machine", "chair", "side_table", "lampshade", "carpet", "room", "wall_slot", "walls", "play"),
    ("BODYM", "BODYD", "FELTM", "DRUMM", "RIMM", "STEEL", "DARKS", "RUBBER", "ORNG", "COPPER", "PCB", "BRASS", "MAGR", "MAGB", "LEDG", "LEDR", "WARM", "CYAN", "ACRY", "WY", "ZW", "HALF", "Q180", "FINS", "STILL_", "CASE", "MLS", "LID", "GEAR2", "CPR", "EVR", "NBLT", "BDIR", "STN", "HSQ", "SEG7", "SCORES", "LEDA", "STICKW", "CLEARD", "LCDB", "FR_IN", "SIDE_A", "S_C", "SD0", "WINS", "WIN_V", "KICS", "KIC_AT", "BODYK", "LCDS", "KIC", "SCORE_AT", "TENBO", "TSLOT", "RX", "FC", "SC_", "OTH", "CEIL", "FRONT", "LAMPS", "BK_A", "BK_B", "TRAYS", "PLATES"), J)
_xm = J["xmat"]; J["xmat"] = lambda name, *a, **k: bpy.data.materials.get(name) or _xm(name, *a, **k)      # 毎コマ、同じ材質を作り直さない
J["carry"] = lambda u: (lambda p, q: (V3(p), Quaternion(q)))(*JS.carry(u)); Rz = J["Rz"]; J["KICF"] = None; J["side_tone"]("#E9E4D8"); [setattr(J[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", v) for k, v in (("MAGR", .9), ("MAGB", .9))]
bbox, cyl_p, flimb, fsphere, curve_line, text3d, set_x = (J[k] for k in ("bbox", "cyl_p", "flimb", "fsphere", "curve_line", "text3d", "set_x")); HALF = J["HALF"]; CPR, EVR, NBLT, BDIR, STN = (J[k] for k in ("CPR", "EVR", "NBLT", "BDIR", "STN")); MID = "#1C8A5F"; KI = "#F0A21C"      # 牌の背の色（2組）
def kizu(m, k=14.0, fuka=.10, abura=.25):
    """鉄: 細い傷（1方向にのびた むら）と、うすい油のむら（つやの差）"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; r0 = b.inputs["Roughness"].default_value; N, L = nt.nodes, nt.links; g = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (k * 30, k * 1.2, k * 1.2); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1; n.inputs["Detail"].default_value = 3; n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = k * 1.6
    L.new(g.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], n.inputs["Vector"]); L.new(g.outputs["Object"], n2.inputs["Vector"]); a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = abura; a.inputs[2].default_value = r0 - abura * .45; mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = abura * .8; L.new(n2.outputs["Fac"], a.inputs[0]); L.new(n.outputs["Fac"], mx.inputs[0]); L.new(a.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], b.inputs["Roughness"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = fuka; bp.inputs["Distance"].default_value = .001; L.new(n.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
[kizu(J[k]) for k in ("STEEL", "DARKS", "BRASS", "COPPER")]; kizu(J["DRUMM"], 8, .06, .15)
def nuno(m, col, k=900):
    """卓の布: 細い毛羽（色のむらと、でこぼこ）"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes, nt.links; g = N.new("ShaderNodeNewGeometry"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = k; n.inputs["Detail"].default_value = 4; n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 9; r = N.new("ShaderNodeValToRGB"); c = hexc(col); r.color_ramp.elements[0].color = (*[q * .62 for q in c[:3]], 1); r.color_ramp.elements[1].color = (*[min(1, q * 1.25) for q in c[:3]], 1); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72; a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = .25
    [L.new(g.outputs["Position"], q.inputs["Vector"]) for q in (n, n2)]; L.new(n2.outputs["Fac"], a.inputs[0]); s = N.new("ShaderNodeMath"); s.operation = "MULTIPLY"; s.inputs[1].default_value = .75; L.new(n.outputs["Fac"], s.inputs[0]); L.new(s.outputs[0], a.inputs[2]); L.new(a.outputs[0], r.inputs[0]); [L.remove(l) for l in list(b.inputs["Base Color"].links)]; L.new(r.outputs[0], b.inputs["Base Color"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .0006; L.new(n.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); b.inputs["Roughness"].default_value = 1; b.inputs["Sheen Weight"].default_value = .3; b.inputs["Specular IOR Level"].default_value = .1
nuno(J["FELTM"], "#17805A")
# ================= 組み立て（毎コマ、始めから） =================
def oya(name, L, p=(0, 0, 0)):
    """部品 L（親の無い物だけ）を、1つの親に付ける（親を動かすと、まとまりで動く）"""
    e = add(bpy.data.objects.new(name, None))
    for o in L:
        if o.parent is None and o is not e: o.parent = e
    e.location = p; return e
def shin(f, *a, **k):
    """f を呼んで、新しくできた物の列を返す"""
    old = {o.name for o in bpy.data.objects}; f(*a, **k); return [o for o in bpy.data.objects if o.name not in old]
def kakusu(L):
    for o in L: o.hide_render = True
def kesu_(L): [bpy.data.objects.remove(o, do_unlink=True) for o in list(L)]
def takudai():
    """主役の卓: 上（わく・布）・箱・足に分ける。箱は、底と4枚の板（中が見えるように外せる）"""
    J["CASE"] = []; J["KICF"] = None; L = shin(J["table_shell"], "M", (0, 0, 0), True); kesu_([o for o in L if o.name.startswith("tcase")]); J["CASE"] = []; L = [o for o in bpy.data.objects if o.name.startswith(("tfM", "tfe", "tfc", "tside", "tmid", "tpoleM", "tfootM"))]
    ur = pmat("uraita", "#4A4038", .75, .25, 30, .1); L += [bbox(f"uraM{q}", s_, p, ur, r=.01) for q, (s_, p) in enumerate([(( .740, .080, .008), (0, y * .326, TOP - .0165)) for y in (-1, 1)] + [((.080, .570, .008), (x * .326, 0, TOP - .0165)) for x in (-1, 1)] + [((.476, .110, .008), (0, y * .184, TOP - .0165)) for y in (-1, 1)] + [((.110, .258, .008), (x * .184, 0, TOP - .0165)) for x in (-1, 1)])]
    G = dict(ue=oya("Gue", [o for o in L if not o.name.startswith(("tpole", "tfoot"))]), asi=oya("Gasi", [o for o in L if o.name.startswith(("tpole", "tfoot"))])); cm = J["BODYD"]; zc, h = JS.BASE + .085, .19
    G["soko"] = oya("Gsoko", [bbox("hakosoko", (.80, .80, .014), (0, 0, JS.BASE - .008), cm, r=.02)]); G["ita"] = []
    for s in range(4): e = oya(f"Gita{s}", [bbox(f"hakoita{s}", (.80, .012, h), (0, -.394, zc), cm, r=.02), *[bbox(f"hakorib{s}{q}", (.012, .010, h * .8), (-.3 + .2 * q, -.385, zc), J["DARKS"], r=.05) for q in range(4)]]); e.rotation_euler = (0, 0, s * math.pi / 2); G["ita"].append(e)
    return G
def kikai(wa=(0, 1, 2, 3)):
    """卓の中の機械（jansou3d.machine）。wa＝吸い上げる輪のある席。返す: futa（真ん中の台）・dan（山の板 4つ）・kuchi（山の出口のふた 4つ）・michi（輪・ベルト・押し板 4つ）・dai（底の板・モーター・柱）"""
    for k in ("PLATES", "TRAYS", "WHEELS", "RIBS", "PUSHERS", "CASE", "MLS"): J[k] = []
    J["rj"].seed(3); J["LID"] = J["GEAR2"] = None; shin(J["machine"]); N = dict(futa=J["LID"], dan=J["TRAYS"], kuchi=[o for o, _ in J["PLATES"]], wheels=J["WHEELS"], push=J["PUSHERS"], gear=J["GEAR2"], mls=J["MLS"]); N["michi"] = [bpy.data.objects[f"lane{s}"] for s in range(4)]; N["ribs"] = list(J["RIBS"])
    for s in range(4):      # 小さいねじ
        for x in (-.33, .33): cyl_p(f"neji{s}{x}", .005, .004, (x, -.365, JS.BASE + .006), J["STEEL"], N["michi"][s])
    for s in set(range(4)) - set(wa):
        d = [o for o in N["michi"][s].children_recursive if not o.name.startswith(("tb", "cb", "neji"))]; q = {o.name for o in d}
        for k in ("ribs", "wheels", "push"): N[k] = [o for o in N[k] if o.name not in q]
        kesu_(d)
    for s, c in enumerate(("#7A1F18", "#1E1E20", "#B08A2E", "#23405C")): o = bpy.data.objects[f"wire{s}"]; o.data.materials.clear(); o.data.materials.append(pmat("haisen" + c, c, .55, .05))
    for i, o in enumerate(N["mls"]): o.name = f"hikari{i}"
    N["dai"] = oya("Gdai", [o for o in bpy.data.objects if o.name.startswith(("motor", "mfin", "pcb", "chip", "pled", "mbase", "gear2", "wire", "fr1", "fr-1"))]); return N
def sara():
    """回る皿と、逆に回る羽根。返す: 皿の親・羽根の親・まわりのすけた壁"""
    J["FINS"].clear(); J["STILL_"].clear(); e = J["drum_build"]("M", V3((0, 0, 0))); return e, J["FINS"]["M"], J["STILL_"]["M"][:2]
def mawasu(N, D, run, aD, aF):
    """輪とベルト（run＝面が進んだ長さ m）・皿（aD）・羽根（aF）"""
    for w_ in N["wheels"]: w_.rotation_quaternion = Quaternion(w_["q"]) @ Quaternion((0, 0, 1), run / JS.RP)
    for o in N["ribs"]: s_ = (o["k"] + run) % o["L"]; g_ = max(.02, min(1, s_ / .012, (o["L"] - s_) / .012)); o.location = V3(o["b0"]) + BDIR * s_; o.scale = [c * g_ for c in (.0022, .0346, .0012)]; o.name = f"rib_{o.parent.name}_{o['k']:.3f}_{int((o['k'] + run) // o['L'])}"
    if D: D[0].rotation_euler = (0, 0, aD); D[1].rotation_euler = (0, 0, aF); N["gear"].rotation_euler = (0, 0, -aD * 7)
def sim(tau, w="A"):
    """物理の計算（sim8.npz）の tau 秒目 → 場所・向き・皿・羽根・押し板。細かい震えは、前後2コマでならしてある"""
    k = "J" + w
    if k not in _N:
        Z = npz("jan"); P, Q = Z[w + "_pos"].astype(float), Z[w + "_rot"].astype(float).copy()
        for i in range(1, len(Q)): Q[i][(Q[i] * Q[i - 1]).sum(-1) < 0] *= -1
        def na(A): B = np.concatenate([A[:1], A[:1], A, A[-1:], A[-1:]]); return sum(c * B[q:len(A) + q] for q, c in enumerate((1, 4, 6, 4, 1))) / 16
        P, Q = na(na(P)), na(na(Q)); _N[k] = (P, Q / np.linalg.norm(Q, axis=-1, keepdims=True), Z[w + "_ang"].astype(float), Z[w + "_fin"].astype(float), Z[w + "_push"].astype(float))
    P, Q, A, F, U = _N[k]; f = max(0., min(len(P) - 1.001, tau * 30)); a = int(f); q = f - a; m = lambda X: X[a] + (X[a + 1] - X[a]) * q; R = m(Q); return m(P), R / np.linalg.norm(R, axis=1)[:, None], float(m(A)), float(m(F)), m(U)
_dk = [c for c in C34 for _ in range(4)]
def yama_c(seed): d = _dk[:]; random.Random(seed).shuffle(d); return d
def hai(c, p, q=None, bk=None, name=None, k=1.0):
    """牌を置く（p＝牌の真ん中・q＝向き・m）"""
    o = add(bpy.data.objects.new(name or "hai", deck_mesh(c, bk))); q = Quaternion(q) if q is not None else Quaternion(); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q; o.location = V3(p) - q @ V3((0, 0, tt / 2 * k)); o.scale = (k,) * 3; return o
def kumi(P, Q, bk=None, seed=11, tag="A", dame=(), kae={}):
    """1組136枚。dame＝描かない番号・kae＝{番号: 別の牌}"""
    d = yama_c(seed); return {i: hai(kae.get(i, d[i]), P[i], Q[i], bk, f"{tag}{i}") for i in range(136) if i not in dame}
def yama4(z, bk=None, tag="Y", seats=range(4), seed=12):
    """できあがった山（17枚2段が4つ。裏が上）。z＝台の上の高さ"""
    d = yama_c(seed); return [hai(d[i], *J["wall_slot"](i // 34, (i % 34) // 2, 1 - i % 2, z), bk, f"{tag}{i}") for i in range(136) if i // 34 in seats]
YAY, FUY = -.245, -.342      # 配牌まで出す卓の、山と、伏せた手牌の場所（shinkah3d.py の taku00 と同じ）
def yama00(z, zt=None, bk=None, ita=False, zu=0.0):
    """今の卓: 山は42列（84枚）と、**伏せた配牌13枚×4**。z＝山の台の高さ・zt＝手牌の台の高さ。ita＝手牌の下に、せり上げる板も描く（卓が分かれて見える時）。zu＝天板が浮いている高さ。
    せり上がる所のふたは、山と手牌の幅に合わせる（昔の卓の、17列分の長い穴は、布でふさぐ）"""
    zt = z if zt is None else zt; su, fu = mat("sujiG", "#0F5C44", .95), mat("futaG", "#1A8560", .92)
    for s, n in enumerate((11, 11, 10, 10)):
        q = Rz(s); f = lambda x, y, z_: (q @ V3((x, y, z_)), q @ Quaternion((1, 0, 0), math.pi)); [hai("z5", *f((i - (n - 1) / 2) * tw * 1.01, YAY, z + tt * (l + .5) + .0004 * l), bk, f"Y{s}_{i}_{l}") for i in range(n) for l in (0, 1)]; [hai("z5", *f((i - 6) * tw * 1.02, FUY, zt + tt * .5), bk, f"T{s}_{i}") for i in range(13)]
        for nm, y_, w, d, dz, m_ in (("ana", -WY, 17 * tw, .022, .0004, J["FELTM"]), ("sy", YAY, n * tw * 1.01, .014, .0010, su), ("fy", YAY, n * tw * 1.01, .008, .0016, fu), ("st", FUY, 13 * tw * 1.02, .014, .0010, su), ("ft", FUY, 13 * tw * 1.02, .008, .0016, fu)): o = bbox(f"{nm}{s}", (w + d, tl + d, .0016), (0, 0, 0), m_, r=.02); o.location = q @ V3((0, y_, TOP + zu + dz)); o.rotation_euler = (0, 0, s * math.pi / 2)
        if ita: o = bbox(f"teita{s}", (13 * tw * 1.02 + .012, .040, .008), (0, 0, 0), J["STEEL"], r=.05); o.location = q @ V3((0, FUY, zt - .0045)); o.rotation_euler = (0, 0, s * math.pi / 2)
# ---- 店 ----
def mise(akari=1.0, isu=(1, 2, 3), hoka=True, sora_="#141C33", k=.45):
    """雀荘の中（jansou3d.room の壁・腰板・額・時計・棚・じゅうたん・天井の灯り）と、奥のほかの卓。akari＝店の灯りの強さ・isu＝主役の卓の、いすを置く席。
    動かない物なので、1度だけ作って集まり（MISE）に入れ、毎コマはその写しを1つ置く（作り直しと消すのが速い）"""
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"].inputs; b[0].default_value = hexc(sora_); b[1].default_value = k * akari; m = pmat("chair_m", "#2B3A44", .6, .1); C_ = bpy.data.collections.get("MISE") or bpy.data.collections.new("MISE")
    if not len(C_.objects):
        old = {o.name for o in bpy.data.objects}; J["CEIL"] = []; J["LAMPS"].clear(); J["rj"].seed(3); J["room"](); J["lampshade"]("lpM", V3((0, 0, 0)))
        for t_, C, bk in (("G", J["OTH"][0], KI), ("H", J["OTH"][1], MID)):
            J["KICF"] = None; J["table_shell"](t_, C); J["lampshade"]("lp" + t_, C); [J["chair"](f"ch{t_}{s}", C, s, m) for s in range(4)]; J["side_table"]("sd" + t_, C, 1); P, Q = J["play"](); d = yama_c(21 + ord(t_)); [hai(d[i], C + V3(P[i]), Q[i], bk, f"st{t_}{i}") for i in range(136)]
        kesu_([o for o in bpy.data.objects if o.name.startswith("aisle")])
        for o in [o for o in bpy.data.objects if o.name not in old]:
            if o.type == "LIGHT": o["e"] = 5.0 if o.name.startswith("picl") else o.data.energy
            C_.objects.link(o); sc.collection.objects.unlink(o)
    for o in C_.objects:
        if o.type == "LIGHT": o.data.energy = o["e"] * akari
    e = add(bpy.data.objects.new("mise", None)); e.instance_type = "COLLECTION"; e.instance_collection = C_
    for s in isu: J["chair"](f"chM{s}", V3((0, 0, 0)), s, m)
    J["WARM"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 * akari
lt = light
def kam(p, t, lens, f=None, sh=0.0, near=.006):
    """カメラ（m）。sh＝絵を上下にずらす（＋で、主役が下がる）"""
    cam(p, t, lens, f); c = sc.camera.data; c.clip_start = near; c.shift_y = sh; c.clip_end = 60
def meguru(C, r, a, z):
    """C のまわり、角度 a（0＝手前 -y）・遠さ r・高さ z の所"""
    return V3(C) + V3((r * math.sin(a), -r * math.cos(a), z))
def yaj(P, r, m, name="yaj", saki=3.2, k=1.0):
    """矢印（なめらかな線と、先の三角）。k＝どこまで伸びたか"""
    n = max(2, int(len(P) * k + .5)); P = [V3(p) for p in P][:n]; o = sen(P, r, m); o.name = name; v = (P[-1] - P[-2]).normalized(); c = cyl(P[-1] + v * r * saki * .9, r * saki, r * saki * 2.2, m, 20, 0, r * .05); c.rotation_euler = v.to_track_quat("Z", "Y").to_euler(); c.name = name + "s"; return o
# ---- 場面で使う部品 ----
def iro(col="#E9E4D8"):
    """卓の側面の色（白い今の卓・木の昔の卓）"""
    J["side_tone"](col)
    for m in (J["BODYM"],): m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = hexc(col)
    [set_x(J[k], 1) for k in ("BODYM", "BODYK", "BODYD", "FELTM", "DRUMM")]
def moku(name="mokume", c="#6A3B1E", d="#3A1D0E"):
    """木目（節のある、つや消しぎみのニス塗り）"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, c, .38, coat=.25); nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]; g = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 22, 22); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.2; n.inputs["Detail"].default_value = 7; n.inputs["Distortion"].default_value = .8; r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = hexc(d); r.color_ramp.elements[1].color = hexc(c); r.color_ramp.elements[0].position = .34; r.color_ramp.elements[1].position = .62
    L.new(g.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], n.inputs["Vector"]); L.new(n.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .15; bp.inputs["Distance"].default_value = .001; L.new(n.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); return m
def furui():
    """昔の卓: 点数の表示・点棒箱・起家札の穴を、ふたでふさぐ（わくの形は同じ）"""
    kesu_([o for o in bpy.data.objects if o.name.startswith(("tledM", "tdspM", "tboxM", "tkicM", "tkipM"))]); [setattr(o, "hide_render", False) for o in bpy.data.objects if o.name.startswith(("tcvwM", "tcvbM", "tcvkM"))]
def kiru(L, co, no, m=None):
    """物 L を、面（co を通り、no の向きの側を捨てる）で切る。切り口は m でふさぐ"""
    import bmesh; bpy.context.view_layer.update(); m = m or pmat("kiri", "#D9A66A", .7, .25, 40); co, no = V3(co), V3(no).normalized()
    for o in list(L):
        if o.type != "MESH": continue
        B = [(o.matrix_world @ V3(b) - co).dot(no) for b in o.bound_box]
        if max(B) <= 1e-5: continue
        if min(B) >= -1e-5: bpy.data.objects.remove(o, do_unlink=True); continue
        me = o.data.copy(); me.transform(o.matrix_world); bm = bmesh.new(); bm.from_mesh(me); g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True); ed = [e for e in g["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]; me.materials.append(m)
        bmesh.ops.remove_doubles(bm, verts=list({v for e in ed for v in e.verts}), dist=1e-5); ed = [e for e in bm.edges if e.is_boundary and all(abs((v.co - co).dot(no)) < 1e-4 for v in e.verts)]; f = bmesh.ops.triangle_fill(bm, use_beauty=True, edges=ed)["geom"] if ed else []
        for q in f:
            if isinstance(q, bmesh.types.BMFace): q.material_index = len(me.materials) - 1; q.smooth = False
        bm.to_mesh(me); bm.free(); me.attributes.get("custom_normal") and me.attributes.remove(me.attributes["custom_normal"]); o.data = me; o.parent = None; o.matrix_world = Matrix()
def mae(o): return [q for q in o.children_recursive]
LANE0 = JS.LB + JS.ARC      # 吸いついてから、角までの道の長さ
def michi_iti(d, s=0):
    """牌の道。d＝角から先の長さ（m）。d<0 は、ベルト（斜め）と輪の上。角から先は、山の通り道を右へ。返す: 場所・向き・大きさの割合"""
    if d >= 0: P, Q, g = V3((STN.x + d, -WY, ZW + tt / 2)), Quaternion((1, 0, 0), math.pi), 1
    else: e = LANE0 + d * 1.36; P, Q = J["carry"](max(0, e) / JS.VB); g = cl((e + .012) / .012, .01)
    q = Rz(s); return q @ P, q @ Q, g
def tsubo(x, y=-WY): return V3((x, y, ZW + tt / 2))
def pon(t, k=7.0, w=10.0): return 0 if t <= 0 else 1 - math.exp(-k * t) * math.cos(w * t)      # ばねで、行きすぎてから止まる
def shikomi(n=1.0, k=1.0):
    """機械の中の小さい灯り（すき間からもれる光）"""
    for o in J["MLS"]: o.data.energy = {"hikari0": .55, "hikari1": .45, "hikari2": .55, "hikari3": .35, "hikari4": .3}[o.name] * k * n
# ================= 場面 =================
def bunkai(E, t, ts, rise, akari, neji=0.0, rise2=None):
    """卓を、まとまりごとに持ち上げて分けた形。E＝まとまりごとの割合（0＝組み上がり・1＝分かれた形）。t＝時間・ts＝計算の秒・rise＝山のせり上がり"""
    def senkesi(): kakusu([o for o in bpy.data.objects if o.name.startswith("wire")])      # 箱が分かれると、宙に浮いた線に見えるので、線は出さない
    iro(); mise(akari, ()); m = pmat("chair_m", "#2B3A44", .6, .1); D_ = dict(futa=.62, ue=.47, dan=.47, michi=.075, sara=.0, dai=-.10)
    for s in (1, 2, 3): e = Rz(s) @ V3((0, -.42, 0)); J["chair"](f"chM{s}", e, s, m)
    G = takudai(); N = kikai(); senkesi(); D = sara(); P, Q, a, f, U = sim(ts); mawasu(N, D, ts * JS.VB, a, f); z = {k: v * E[k] for k, v in D_.items()}
    G["ue"].location.z = z["ue"]; N["futa"].location.z = TOP + z["futa"]; G["asi"].location.z = min(0, z["dai"]) * .4; G["soko"].location.z = N["dai"].location.z = z["dai"]; [setattr(o.location, "z", z["dai"] + q.z) for o, q in ((N["gear"], V3((0, 0, 0))),)] if N["gear"].parent else None
    for e in N["michi"]: e.location.z = z["michi"]
    for s, o in enumerate(N["push"]): o.location.x = float(U[s]) - .003
    for o in (D[0], D[1], *D[2]): o.location.z += z["sara"]
    for i, e in enumerate(G["ita"]):      # 箱の板: 外へ開いて、下がる
        k = E["ita"]; q = Rz(i); e.location = q @ V3((0, -.20 * k, 0)) + V3((0, 0, -.13 * k)); e.rotation_euler = (Matrix.Rotation(i * math.pi / 2, 3, "Z") @ Matrix.Rotation(.10 * k, 3, "X")).to_euler()
    up = (TOP - ZW) * rise; [setattr(e.location, "z", ZW + up + z["dan"] + (z["ue"] - z["dan"]) * .0) for e in N["dan"]]; kakusu(N["kuchi"]) if rise > .02 else None
    r2 = rise if rise2 is None else rise2; yama00(ZW + up + z["dan"], ZW + (TOP - ZW) * r2 + z["dan"], KI, True, z["ue"]); kakusu(N["kuchi"])      # 今の卓（配牌まで出る）
    for i, o in kumi(P, Q, MID).items(): o.location.z += lerp(z["sara"], z["michi"], smooth((P[i][2] - .575) / .05))
    kakusu([bpy.data.objects["lidp"]]); ex = E["michi"]; shikomi(1, 3 + 9 * ex); [setattr(o.location, "z", o.location.z + z["michi"]) for o in N["mls"]]
    if neji: 
        for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): n_ = 1 - sg(neji, .16 * i, .16 * i + .45); e = add(bpy.data.objects.new(f"neji_{i}", None)); st = J["STEEL"]; cyl_p(f"nejia{i}", .0125, .007, (0, 0, .0035), st, e); cyl_p(f"nejib{i}", .006, .045, (0, 0, -.022), st, e); bbox(f"nejic{i}", (.018, .003, .002), (0, 0, .0072), J["RUBBER"], (0, 0, 0), e); bbox(f"nejid{i}", (.003, .018, .002), (0, 0, .0072), J["RUBBER"], (0, 0, 0), e); e.location = (sx * .405, sy * .405, TOP + .30 * n_ ** 1.5); e.rotation_euler = (0, 0, 16 * n_)
    return G, N, D
def s_op(u=.5):
    """hensen のつづき（同じカメラ）。すぐに、卓が空中で分かれて、動いている機械が見える"""
    t = u * SEC["op"]; r = lerp(.30, 1, 1 - (1 - sg(t, -.05, .62)) ** 2.2); r = 1; T1 = .10; p = lambda d, k=6.5, w=8.5: pon(t - T1 - d, k, w); E = dict(futa=p(0), ue=p(.03), dan=p(.03), michi=p(.12), sara=0, dai=p(.05), ita=p(.02, 6, 7)); hi = smooth((t - .06) / .5)
    bunkai(E, t, 13.0 + t * 1.25, r, lerp(.85, .34, hi)); q = smooth((t + .02) / .62); a = lerp(-.62, .10, smooth(t / 2.5)) + .10 * t; n = smooth((t - .85) / 1.5); R = lerp(1.44, 1.86, q) - .05 * t - .46 * n; z = lerp(.62, .90, q) - .10 * n; kam(meguru((0, 0, .70), R, a, z), (0, 0, lerp(.735, .80, q) - .10 * n), lerp(42, 41, q), 6, sh=lerp(-.13, -.05, q))
    lt(meguru((0, 0, 1.0), 1.7, -1.0, 1.2), (0, 0, .75), lerp(14, 34, hi), "#FFE2B8", .5); lt(meguru((0, 0, .7), 1.9, 1.3, .5), (0, 0, .7), 16 * hi + 2, "#BFE6FF", .4); lt((0, 1.5, 1.5), (0, 0, .8), 22 * hi, "#FFD9A0", .4)
    f = t - .75      # 牌が1枚、部品の間をすりぬけて落ちていく
    if f > 0: hai("z7", V3((.20 + .10 * f, -.30 - .10 * f, 1.18 + .55 * f - 1.35 * f * f)), Euler((1.2 + 5.5 * f, .4 + 2.5 * f, .3)).to_quaternion(), KI, "ochiru", 1.0 * smooth(f / .15) + .001)
FUDA3D["op"] = []
def dodai():
    """昔の半自動卓: 1枚の布の天板。真ん中の台も、山の口も無い（今の卓から、引いた形）"""
    iro(); G = takudai(); furui(); w_ = moku(); [o.data.materials.__setitem__(i, w_) for o in G["ue"].children_recursive if o.type == "MESH" for i, m_ in enumerate(o.data.materials) if m_ and m_.name.startswith("tb_body")]; kesu_([o for o in bpy.data.objects if o.name.startswith(("tfe", "tfc", "tmid", "uraM"))]); G["nuno"] = bbox("nunoM", (.744, .744, .010), (0, 0, TOP - .005), J["FELTM"], r=.002); G["ita_"] = bbox("betaM", (.744, .744, .014), (0, 0, TOP - .0175), pmat("beniya", "#C79A62", .7, .3, 60, .1), r=.002); return G
HEN = (0, .27, .52, .77)      # 変遷の場面で、次の卓に変わる所（場面の中の割合）
def s_hensen(u=.5):
    """0.0秒から、同じ場所で、卓が年代順に4回、入れ変わる（木の卓・牌を裏返す → 山が出る → 点数が出る → 今の卓）。最後の形は、次の op の始めと同じ"""
    t = u * SEC["hensen"]; n = max(i for i, x in enumerate(HEN) if u >= x); v = (u - HEN[n]) * SEC["hensen"]; up = 1 - math.exp(-9 * (v + (.25 if n == 0 else 0))); iro(); mise(.85, ())
    m = pmat("chair_m", "#2B3A44", .6, .1); [J["chair"](f"chM{s}", Rz(s) @ V3((0, -.42, 0)), s, m) for s in (1, 2, 3)]
    if n == 0: dodai(); mag(.45 + t * 1.0)
    else:
        G = takudai(); kikai()
        if n == 1: furui(); w_ = moku(); [o.data.materials.__setitem__(i, w_) for o in G["ue"].children_recursive if o.type == "MESH" for i, m_ in enumerate(o.data.materials) if m_ and m_.name.startswith("tb_body")]
        N = [o for o in bpy.data.objects if o.name.startswith("lidp")]; kakusu(N); rise = (TOP - ZW) * up; n == 2 and [o.data.materials.__setitem__(i, mat("mukasi", "#B9A27A", .5)) for o in G["ue"].children_recursive if o.type == "MESH" for i, m_ in enumerate(o.data.materials) if m_ and m_.name.startswith("tb_body")]
        yama00(ZW + rise, None, KI) if n == 3 else yama4(ZW + rise, KI)      # 2020年の卓だけ、伏せた配牌も出る
    k = 1 + .09 * math.exp(-8 * v) * (n > 0)      # 変わった瞬間だけ大きくなって、なめらかに戻る（行ったり来たりさせると、震えに見える）
    q = t / SEC["hensen"]; kam(meguru((0, 0, .70), lerp(1.52, 1.44, q) / k, lerp(-1.05, -.62, q), lerp(.86, .62, smooth(q))), (0, 0, .735), 42, 6, sh=-.13); f = math.exp(-9 * v) * (n > 0)
    lt(meguru((0, 0, 1.0), 1.7, -1.0, 1.2), (0, 0, .75), 14 + 60 * f, "#FFE2B8", .5); lt((0, 1.5, 1.5), (0, 0, .8), 8 * (1 - q) + 40 * f, "#FFD9A0", .4)
FUDA3D["hensen"] = []; K3.KIRI["hensen"] = HEN[1:]
def mag(t, fi=0.0, dame=()):
    """表向きの牌が、磁石で次々に裏返る（物理の計算 mag）。fi＝全体の回り"""
    Z = npz("mag"); q = max(0, min(len(Z["yaw"]) - 1.001, t * 30)); a = int(q); w = q - a; m = lambda k: Z[k][a] * (1 - w) + Z[k][a + 1] * w; P, F = m("pos"), m("flip"); Y = Z["yaw"][a] + ((Z["yaw"][a + 1] - Z["yaw"][a])) * w; d = yama_c(8); R = Quaternion((0, 0, 1), fi); o = {}
    for i in range(136):
        if i in dame: continue
        o[i] = hai(d[i], R @ V3((P[i][0], P[i][1], 0)) + V3((0, 0, TOP + float(P[i][2]) + tt / 2)), R @ Quaternion((0, 0, 1), float(Y[i])) @ Quaternion((0, 1, 0), math.pi * float(F[i])), KI, f"mg{i}")
    return o
def s_han(u=.4):
    """1970年代の卓。つまみを回す → 表向きの牌が、波のように次々と裏返りながら回る"""
    t = u * SEC["han"]; mise(.75, (1, 2, 3)); dodai(); mag(max(0, t - .42)); k = smooth((t - .12) / .28); e = oya("tsumami", [cyl_p("tm0", .019, .004, (0, 0, .002), J["STEEL"]), cyl_p("tm1", .014, .016, (0, 0, .010), J["RUBBER"]), bbox("tm2", (.004, .024, .006), (0, 0, .019), J["M_WHITE"], r=.2)], (.315, -.410, TOP)); e.rotation_euler = (0, 0, -1.4 * k); cyl_p("rampu0", .009, .006, (.262, -.410, TOP + .002), J["STEEL"]); fsphere("rampu", .0062, (.262, -.410, TOP + .005), mat("rampu" + str(int(k > .5)), "#FF5A2C", .4, 9 if k > .5 else .15))
    lt((-1.0, -1.1, 2.0), (0, 0, .76), 20, "#FFD9A0", .5); a = lerp(-.12, .42, u); k = smooth((t - .3) / 1.5); kam(meguru((0, 0, TOP), lerp(1.12, .66, k) - .03 * u, a, lerp(.98, .66, k)), (0, lerp(-.03, 0, k), TOP), 42, 6, sh=-.03)
FUDA3D["han"] = [("磁石で裏返す卓", (0, .30, TOP + .03), .45)]
def suke_hai(c, key="suke", a=1.0):
    """中の磁石が見える、すけた牌（表の絵と背の色は残す）"""
    if a < 1: key += f"{int(a * 20)}"
    k = c + key
    if k not in _NT:
        me = deck_mesh(c, KI).copy(); me.use_fake_user = True; g = J["xmat"]("sukeT", "#F4F1E6", .12, 0, "#FFFFFF", .5); set_x(g, .16); b = J["xmat"]("sukeB", KI, .3, 0, "#FFD27A", .6); set_x(b, .42)
        for i, m in enumerate(me.materials): 
            if m.name.startswith("face"):
                if a < 1:
                    n = m.name + key; f = bpy.data.materials.get(n)
                    if not f: f = m.copy(); f.name = n; nt = f.node_tree; out = nt.nodes["Material Output"]; q = out.inputs["Surface"].links[0].from_socket; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = a; nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(q, mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
                    me.materials[i] = f
                continue
            me.materials[i] = b if m.name.startswith("se") else g
        _NT[k] = me
    return _NT[k]
def jisha(par, p, k=1.0, name="js"):
    """牌の中の、小さい磁石（赤と青の2つの極）"""
    e = add(bpy.data.objects.new(name, None)); e.parent = par; e.location = p; e.scale = (k,) * 3; cyl_p(name + "a", .0050, .0036, (0, 0, .0018), J["MAGR"], e); cyl_p(name + "b", .0050, .0036, (0, 0, -.0018), J["MAGB"], e); return e
def s_han_gi(u=.5):
    """卓を、手前で切った絵。布の下で、鉄の腕の先の磁石が回る → 上を通った牌が、押し返されて裏返る（寄って、ゆっくり）"""
    import magjan_sim as MS
    t = u * SEC["han_gi"]; CUT = -.232; HY = -.176; r0, r1, s1, s2 = .75, .16, 1.15, 1.75; I = lambda x: .25 + r0 * min(x, s1) + (sum(lerp(r0, r1, smooth((i + .5) / 40)) for i in range(int(40 * cl((x - s1) / (s2 - s1))))) + lerp(r0, r1, smooth((int(40 * cl((x - s1) / (s2 - s1))) + .5) / 40)) * ((40 * cl((x - s1) / (s2 - s1))) % 1)) / 40 * (s2 - s1) + r1 * max(0, x - s2)
    ts = I(t); TP = 2.62; fi = (-math.pi / 2 + MS.OMEGA * I(TP)) % (TAU / 3)      # 主役の牌の真下を、ちょうど TP 秒に磁石が通るように、全体を回しておく
    mise(.42, (1, 2, 3)); G = dodai(); kesu_([o for o in bpy.data.objects if o.name.startswith(("hakoita0", "hakorib0"))]); kiru([o for o in G["ue"].children_recursive] + [G["nuno"], G["ita_"]] + [o for e in G["ita"] for o in e.children_recursive] + list(G["soko"].children), (0, CUT, 0), (0, -1, 0))
    if "mgd" not in _N:      # 切り口から はみ出す牌・主役のとなりの牌は、置かない
        Z = npz("mag"); n1 = int(I(4.1) * 30) + 2; R = np.array([[math.cos(fi), -math.sin(fi)], [math.sin(fi), math.cos(fi)]]); P = Z["pos"][:n1, :, :2] @ R.T; _N["mgd"] = {i for i in range(136) if P[:, i, 1].min() < CUT + .020 or np.hypot(P[int(30 * I(1.0)):, i, 0], P[int(30 * I(1.0)):, i, 1] - HY).min() < .041}
    mag(ts, fi, _N["mgd"]); st, dk = J["STEEL"], J["DARKS"]; an = fi - MS.OMEGA * ts; cyl_p("jiku", .020, .19, (0, 0, .600), st); cyl_p("jikub", .055, .10, (0, 0, .540), dk); [bbox(f"mbane{q}", (.004, .012, .085), (math.cos(q * TAU / 12) * .057, math.sin(q * TAU / 12) * .057, .540), dk, (0, 0, q * TAU / 12)) for q in range(12)]; cyl_p("jikuc", .057, .014, (0, 0, .597), J["COPPER"]); e = add(bpy.data.objects.new("ude", None)); e.location = (0, 0, .672); e.rotation_euler = (0, 0, an)
    cyl_p("hub", .036, .026, (0, 0, 0), dk, e); cyl_p("hub2", .014, .012, (0, 0, .018), J["BRASS"], e)
    for q in range(3):
        a = q * TAU / 3; c = V3((math.cos(a), math.sin(a), 0)); bbox(f"udeb{q}", (.150, .024, .010), c * .095, st, (0, 0, a), e, r=.1); cyl_p(f"mgsita{q}", .027, .008, c * .170 + V3((0, 0, .007)), dk, e); cyl_p(f"mgb{q}", .023, .012, c * .170 + V3((0, 0, .017)), J["MAGB"], e); cyl_p(f"mgr{q}", .023, .012, c * .170 + V3((0, 0, .029)), J["MAGR"], e); point(e.matrix_basis @ (c * .170 + V3((0, 0, .02))) + V3((0, -.05, -.02)), .10, "#FF9A6A", .02)
    h = t - TP + .10; q = smooth(h / .62); up = .036 * math.sin(math.pi * cl(h / .66)) if h > 0 else 0; o = add(bpy.data.objects.new("shuyaku", suke_hai("m5"))); o.rotation_mode = "QUATERNION"; Q = Quaternion((0, 1, 0), math.pi * q) ; o.rotation_quaternion = Q; o.location = V3((0, HY, TOP + tt / 2 + up)) - Q @ V3((0, 0, tt / 2)); jisha(o, (0, 0, tt / 2), 1.0)
    c = J["CYAN"]; k = smooth((t - TP + .55) / .35) * (1 - smooth((t - TP - .30) / .35))      # 押し返す力の線
    for j in range(3): v = t * 1.8 + j / 3; g_ = v % 1; w_ = fuchi((0, HY, TOP + .001 + .030 * g_), .015 + .007 * g_, c, .0009 * k * math.sin(math.pi * g_) + 1e-6, 40); w_.name = f"osu{j}_{int(v)}"
    lt((-.9, -1.3, 1.5), (0, -.1, .72), 15, "#FFE2B8", .4); lt((.7, -1.2, .62), (0, 0, .66), 5, "#BFE6FF", .4); point((-.20, -.05, .60), 1.0, "#FFC890", .05); point((.22, .10, .60), .8, "#FFC890", .05); z = smooth((t - 1.10) / 1.0); a = lerp(-.34, .16, smooth(t / 4)); kam(V3((0, 0, .72)).lerp(V3((0, HY, TOP - .004)), z) + V3((math.sin(a), -math.cos(a), 0)) * lerp(.98, .215, z) + V3((0, 0, lerp(.090, .055, z))), V3((0, -.06, .715)).lerp(V3((0, HY, TOP - .012)), z), lerp(46, 48, z), 7 if z < .5 else 9)
FUDA3D["han_gi"] = [("回る磁石", (.15, -.232, .70), .19), ("牌の中の磁石", (0, -.176, .775), .38)]
def naka(akari=.45, isu=(), wa=(0, 1, 2, 3), ue=True, mae_=True):
    """卓の中を見る場面の土台: 今の卓・機械・皿。ue＝天板（わくと布）を残す・mae_＝手前の板を残す"""
    iro(); mise(akari, isu); G = takudai(); N = kikai(wa); D = sara(); [setattr(e.location, "z", ZW) for e in N["dan"]]; ue or kesu_(list(G["ue"].children_recursive)); mae_ or kesu_(list(G["ita"][0].children_recursive)); return G, N, D
def s_zen_ma(u=.5):
    """穴から落ちてきた牌が、回る皿の上でころがって混ざる"""
    t = u * SEC["zen_ma"]; ts = 3.75 + t * 1.05; G, N, D = naka(1.0); P, Q, a, f, U = sim(ts); mawasu(N, D, t * JS.VB, a, f); kumi(P, Q, KI); N["futa"].location.z = TOP + JS.LIFT * JS.lid_up(ts); shikomi(1.0, 2.6)
    g = J["CYAN"]; k = smooth((t - .85) / .5); R = .285; b0 = -2.55 + a * 0
    if k > 0: yaj([(R * math.cos(b), R * math.sin(b), .572) for b in np.linspace(-2.45, -.75, 40)], .0032, g, k=k)
    lt((0, 0, 1.35), (0, 0, .5), 9, "#FFE6C4", .22); c = lerp(-.075, .065, smooth(u)); kam((c, -.212, .705), (-.10 * c, .035, .615), 20.5, 9)
FUDA3D["zen_ma"] = [("回る皿", (.12, -.20, .56), .40)]
def s_zen_su(u=.5):
    """磁石の輪に、牌が1枚ずつカチッとくっついて、上へ運ばれる"""
    t = u * SEC["zen_su"]; ts = 10.2 + t * 1.15; G, N, D = naka(.8); P, Q, a, f, U = sim(ts); mawasu(N, D, ts * JS.VB, a, f); kumi(P, Q, KI)
    for s, o in enumerate(N["push"]): o.location.x = float(U[s]) - .003
    shikomi(1, 3.0); k = smooth(u); lt((.10, .10, .735), (-.18, -.18, .62), .9, "#FFE6C4", .08); lt((-.30, .05, .72), (-.18, -.18, .62), .5, "#BFE6FF", .06); kam(V3((.035, -.080, .690)).lerp(V3((-.030, .020, .668)), k), (-.176, -.180, .628), 30, 9)
FUDA3D["zen_su"] = [("磁石の輪", tuple(CPR), .06)]
def danmen(akari=.45, cut=-WY - .0225, cue=None, **k):
    """手前で切った卓（han_gi と同じ見せ方）。中の通り道が、正面から見える"""
    G, N, D = naka(akari, (1, 2, 3), mae_=False, **k); kiru([o for o in G["ue"].children_recursive], (0, cut if cue is None else cue, 0), (0, -1, 0)); kiru([o for e in G["ita"] for o in e.children_recursive] + list(G["soko"].children) + [o for o in N["dai"].children_recursive if o.name.startswith(("mbase", "fr"))], (0, cut, 0), (0, -1, 0)); kesu_([o for o in bpy.data.objects if o.name.startswith(("wire0", "cb0"))]); kakusu([N["kuchi"][0]]); return G, N, D
def ochiru(ts, N, D, t, bk=KI, seats=(1, 2, 3)):
    """奥の機械（ほかの3つの席）を、計算のとおりに動かす。手前の席0の牌は、場面が自分で動かす"""
    P, Q, a, f, U = sim(ts); mawasu(N, D, ts * JS.VB, a, f); pk = {int(r[0]) for r in npz("jan")["A_pick"] if int(r[1]) == 0 and r[3] < ts + 1.5}; kumi(P, Q, bk, dame=pk)
    for s in seats: N["push"][s].location.x = float(U[s]) - .003
def s_zen_tu(u=.5):
    """17枚が1列にならぶ → 上へよけて、下に次の17枚 → 2段のまま、板が持ち上げて、卓の上へ"""
    t = u * SEC["zen_tu"]; G, N, D = danmen(.45); ochiru(15.5 + t, N, D, t); d = yama_c(12); V = 1.05; XR = HALF - tw / 2
    lift = smooth((t - 1.98) / .60) * (TOP - ZW); N["dan"][0].location.z = ZW + lift; h = smooth((t - .80) / .16); ku = .013 * h * (1 - smooth((t - 1.78) / .14)); nok = lambda s: 0 if s <= 0 else s * s / .2 if s < .1 else s - .05
    for r in (0, 1):
        for i in range(17):
            xf = XR - i * tw; ta = (-1.0 + .105 * i if i < 16 else .76) if r == 0 else 1.30 + .027 * i; D1 = xf - STN.x; dd = D1 - V * nok(ta - t); 
            if dd < -LANE0 / 1.36 - .012: continue
            P, Q, g = michi_iti(dd); P = V3(P); P.z += lift + ((tt + .0004) * h + ku if r == 0 else 0); hai(d[r * 17 + i], P, Q, KI, f"ln{r}_{i}", g)
    bh = tt * 2.0 + .0035 + .040 * (1 - h) + .030 * smooth((t - 1.78) / .16) + lift * .0; bar = oya("tsuri", [bbox("tsuriba", (2 * HALF, .030, .006), (0, 0, .003), J["DARKS"], r=.1), *[bbox(f"tsurim{q}", (.014, .026, .004), ((q - 8) * tw, 0, -.001), J["MAGR"], r=.1) for q in range(17)], *[cyl_p(f"tsurip{q}", .0035, .05, (x, 0, .03), J["STEEL"]) for q, x in enumerate((-.15, .15))]], (0, -WY + .0, ZW + bh + ku)); bar.scale = (1, 1, 1) if t < 1.80 else (1 - smooth((t - 1.82) / .14) + .001,) * 3
    N["push"][0].location.x = JS.PUSH0 - .003; shikomi(1, 4); lt((-.7, -1.2, 1.35), (0, -.25, .69), 11, "#FFE2B8", .35); lt((.8, -1.1, .60), (0, -.2, .66), 4, "#BFE6FF", .3); k = smooth((t - 1.75) / .9); a = lerp(-.74, -.10, smooth(u)); kam(V3((0, -WY, .69)) + V3((math.sin(a), -math.cos(a), 0)) * lerp(.56, .72, k) + V3((0, 0, lerp(.20, .33, k))), (0, -WY, lerp(.680, .730, k)), 44, 8, sh=.02)
FUDA3D["zen_tu"] = [("1列に17枚", (0, -.262, .672), .05), ("2段に", (0, -.262, .69), .46), ("持ち上げる板", (.10, -.262, .655), .69)]
HERO = ("s4", "s5", "s6"); AKA = "#1F62E0"
def kosei(ue=False):
    """皿を、上から見る形: 天板の布を外して、わくは残す（どこを見ているか、分かるように）"""
    kesu_([o for o in bpy.data.objects if o.name.startswith(("tfe", "tfc", "tmid", "uraM"))]); kesu_(list(bpy.data.objects["lidM"].children_recursive)); kesu_([o for o in bpy.data.objects if o.name.startswith(("plate", "trf"))])
def hero_iti(j, t, tk, s, a0, r0, dh):
    """並びの3枚の動き: 皿の上を、a0 の向きから輪 s の前まで回ってきて、tk 秒に吸いつき、ベルトから通り道へ。dh＝通り道で止まる所（角からの長さ）"""
    ap = -3 * math.pi / 4 + s * math.pi / 2;  q = cl(t / tk); b = a0 + (ap - a0) * (q * .55 + .45 * q * q); r = lerp(r0, .196, smooth(q * 1.05)); P0 = V3((r * math.cos(b), r * math.sin(b), JS.floor_z(r) + .040 + tt / 2)); Q0 = Quaternion((0, 0, 1), b - math.pi / 2) @ Quaternion((1, 0, 0), .10)
    if t < tk: return P0, Q0, 1
    e = t - tk; P1, Q1, g = michi_iti(min(dh, -LANE0 / 1.36 + e * JS.VB * 1.25), s); k = smooth(e / .26); Pe = V3((.196 * math.cos(ap), .196 * math.sin(ap), JS.floor_z(.196) + .040 + tt / 2)); y = Q1 @ Quaternion((0, 0, 1), math.pi) if abs(Q0.dot(Q1 @ Quaternion((0, 0, 1), math.pi))) > abs(Q0.dot(Q1)) else Q1; return Pe.lerp(P1, k), Q0.slerp(y, k), 1
def waku_hai(P, Q, k, name):
    """牌1枚を囲む、光る線（どの牌の話かが分かるように）"""
    if k <= .01: return
    m = mat("wakuhai", "#0A48FF", .4, 1.6); w, h = tw * .74, tl * .70; q = Quaternion(Q); o = sen([(x, y, 0) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))], .0030 * k, m, True); o.name = name; o.location = P; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q
def s_ana_ng(u=.6):
    """皿のわきに、輪が1つだけ。4・5・6の並びが、並びのまま、1列で吸われていく"""
    t = u * SEC["ana_ng"]; G, N, D = naka(.6, (2,), (0,)); kosei(); P, Q, a, f, U = sim(12.0 + t * .55, "M"); mawasu(N, D, t * JS.VB * 1.25, a, f); shikomi(1, 3); TK = (.95, 1.27, 1.59); H = [hero_iti(j, t, TK[j], 0, 1.15 - .215 * j, .165, .175 - j * tw * 1.02) for j in range(3)]; hp = [h[0] for h in H]
    kumi(P, Q, KI, dame={i for i in range(136) if i % 5 > 2}); [hai(HERO[j], *H[j][:2], AKA, f"hero{j}", 1.25) for j in range(3)]; d = yama_c(33)
    for i in range(9): P1, Q1, g = michi_iti(min(.440 - i * tw * 1.02, .440 - i * tw * 1.02 + (t - .1 * i) * .4)); hai(d[i], P1, Q1, KI, f"mae{i}", g)
    k = smooth((t - 1.35) / .3); g = mat("kakomiA", "#FFB040", .4, 7); [waku_hai(h[0], h[1], smooth(t / .25), f"wh{j}") for j, h in enumerate(H)]
    if t > 2.25: q = smooth((t - 2.25) / .3); c = (hp[0] + hp[2]) / 2 + V3((0, 0, tt * .6)); w_, h_ = tw * 1.95 * lerp(1.5, 1, q), tl * .85 * lerp(1.5, 1, q); o = sen([c + V3((x, y, 0)) for x, y in ((-w_, -h_), (w_, -h_), (w_, h_), (-w_, h_))], .0022 * q, g, True); o.name = "kakomi"
    lt((-.7, -.6, 1.9), (0, 0, .6), 8, "#FFD0A0", .4); lt((.9, .5, 1.6), (0, 0, .6), 5, "#FFE6CC", .4); a_ = lerp(.05, -.30, smooth(u)); k = smooth((t - 1.5) / 1.4); kam(meguru((0, 0, .6), lerp(.40, .36, k), a_, lerp(.98, .82, k)), V3((0, -.01, .6)).lerp(V3((-.045, -.11, .63)), k), lerp(50, 56, k), 8)
FUDA3D["ana_ng"] = [("入り口は1つ", (-.17, -.17, .64), .05), ("さっきと同じ並び", (-.114, -.262, .69), .74)]
def s_ana(u=.6):
    """同じ皿・同じ向き。輪が 1つ → 4つ に増える。4・5・6の3枚が、別々の輪へ分かれていく"""
    t = u * SEC["ana"]; G, N, D = naka(.9, (2,)); kosei(); P, Q, a, f, U = sim(12.0 + t * .7, "M"); mawasu(N, D, t * JS.VB * 1.25, a, f); shikomi(1, 4); d = yama_c(33)
    for j, s in enumerate((1, 2, 3)):
        q = pon(t - .45 - .27 * j, 9, 9); e = N["michi"][s]; e.location.z = .26 * (1 - q); k = smooth((t - .40 - .27 * j) / .16); [setattr(o, "scale", V3(o.scale) * max(k, .001)) for o in e.children if not o.name.startswith(("tb", "cb", "neji", "rib", "wheel", "belt", "push"))]; [setattr(o, "hide_render", k < .02) for o in e.children_recursive if not o.name.startswith(("tb", "cb", "neji"))]
        for o in [o for o in e.children_recursive if o.name.startswith("rib")]:      # 輪が出てきた時に、ちょうどベルトの終わりに居た桟は、次の回りから見せる（1コマだけ光って見えないように）
            r0, r1 = o["k"] + (.38 + .27 * j) * JS.VB * 1.25, o["k"] + t * JS.VB * 1.25; o.hide_render = o.hide_render or (r0 % o["L"] > o["L"] - .05 and r0 // o["L"] == r1 // o["L"])
    TK = (2.10, 2.22, 2.34); SS = (3, 2, 1); A0 = (1.15, .935, .72); H = [hero_iti(j, t, TK[j], SS[j], A0[j], .165, .12) for j in range(3)]; kumi(P, Q, KI, dame={i for i in range(136) if i % 5 > 2}); [hai(HERO[j], *H[j][:2], AKA, f"hero{j}", 1.25) for j in range(3)]
    [waku_hai(h[0], h[1], 1, f"wh{j}") for j, h in enumerate(H)]
    for s in range(4):      # 4つの輪が、同時に吸っていく
        for i in range(8):
            t0 = 1.35 + .30 * i + .05 * s
            if abs(t0 - TK[SS.index(s)] if s in SS else 9) < .2 or t < t0: continue
            P1, Q1, g = michi_iti(min(.440 - i * tw * 1.02, -LANE0 / 1.36 + (t - t0) * JS.VB * 1.25), s); hai(d[s * 8 + i], P1, Q1, KI, f"su{s}_{i}", g)
    [point(Rz(s) @ (CPR + V3((.03, .03, .07))), .25 * smooth((t - .45 - .27 * (s - 1)) / .3 if s else 1), "#7FE3FF", .02) for s in range(4)]
    lt((-.7, -.6, 1.9), (0, 0, .6), 8.5, "#FFEBCF", .4); lt((.9, .5, 1.6), (0, 0, .6), 6, "#CFEBFF", .4); a_ = lerp(-.30, .28, smooth(u)); kam(meguru((0, 0, .6), .40, a_, lerp(.90, .98, smooth(t / 1.6))), (0, -.01, .6), 50, 8)
FUDA3D["ana"] = [("入り口", (-.17, -.17, .64), .30), ("入り口", (.17, -.17, .64), .33), ("入り口", (.17, .17, .64), .36), ("入り口", (-.17, .17, .64), .39)]
def saikoro(p, Q, name, k=1.0, fc=(5, 1, 4)):
    e = J["die"](name, .019, V3(p), 0, None, fc); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = Q; e.scale = (k,) * 3; return e
def s_dice(u=.7):
    """サイコロが、開いた穴から中へ落ちる → まん中に、ケースの付いた台がはまって、中でサイコロがはねる"""
    t = u * SEC["dice"]; G, N, D = naka(.75, (1, 2, 3)); P, Q, a, f, U = sim(12 + t * .6, "M"); mawasu(N, D, t * JS.VB, a, f); kumi(P, Q, MID); shikomi(1, 3); yama4(TOP, KI); kakusu(N["kuchi"]); [setattr(e.location, "z", TOP) for e in N["dan"]]; kesu_([o for o in N["futa"].children_recursive if o.name.startswith("dice")]); kesu_([o for o in N["futa"].children if o.name.startswith("lidp")]); TF = .86; TL_ = 1.42
    for j, (x0, y0, x1, y1, tf, r) in enumerate(((-.10, -.215, .015, -.02, 1.45, 1.0), (.115, -.225, -.03, .03, 1.95, 1.4))):      # 布の上をころがって、ふちから落ちる
        q = t / tf; v = (V3((x1, y1, 0)) - V3((x0, y0, 0))); p = V3((x0, y0, 0)) + v * (q if q < 1 else 1 + (q - 1) * .55); ax = V3((-v.y, v.x, 0)).normalized(); te_ = next(s_ / 200 for s_ in range(800) if max(abs((V3((x0, y0, 0)) + v * (s_ / 200 / tf)).x), abs((V3((x0, y0, 0)) + v * (s_ / 200 / tf)).y)) < .121); fz = max(0, t - te_); z = TOP + .0098 + .022 * abs(math.sin(q * 7 * r)) * (1 - cl(q * 1.4)) - 1.7 * fz * fz
        if z > .575: saikoro((p.x, p.y, z), Quaternion(ax, q * 7.4 * r + .3) @ Quaternion((0, 0, 1), r), f"sai{j}", fc=(5, 1, 4) if j else (3, 1, 2))
    q = pon(t - TL_ + .22, 11, 9); L = N["futa"]; g = smooth((t - TL_ + .30) / .12); L.location.z = TOP + .20 * (1 - q); L.scale = (max(.001, g),) * 3
    if g < .01: kakusu(L.children_recursive)
    h = max(0, t - TL_ - .12)      # ケースの中で、はねる（だんだん小さく）
    for j, (x, y, w, k_, r0) in enumerate(((-.018, -.008, 6.2, 1.5, .35), (.019, .010, 7.1, 1.7, 2.2))): b = .0042 * abs(math.sin(h * w)) * math.exp(-h * .8) * smooth(h / .1); e = saikoro((x + .004 * math.sin(h * 5 + j), y + .004 * math.cos(h * 4.1 + j * 2), .0005 - .0015 + b), Quaternion((0, 0, 1), r0 + h * k_ * 1.6) @ Quaternion((1, 0, 0), b * 60), f"kes{j}", max(g, .001) if g < 1 else 1, (5, 1, 4) if j else (4, 1, 2)); e.parent = L
    lt((-.6, -.7, 1.7), (0, 0, .76), 9, "#FFEBCF", .35); point((0, 0, .60), .5 * (1 - g), "#FFC890", .05); k = smooth((t - 1.3) / 1.1); a_ = lerp(.30, -.16, smooth(u)); kam(meguru((0, 0, TOP), lerp(.42, .205, k), a_, lerp(.40, .215, k)), (0, -.005, TOP - .005), 40, 9, sh=.02)
FUDA3D["dice"] = [("穴", (0, .06, .74), .10), ("ケース", (0, 0, .775), .55)]
def s_hai_gi(u=.5):
    """1列で進む牌が、分かれ道で、手前の「手牌の板」と、奥の「山の板」へ分かれる"""
    t = u * SEC["hai_gi"]; FY = -.338; CUTY = -.365; G, N, D = danmen(.5, CUTY, -.232); ochiru(15.5 + t, N, D, t); d = yama_c(17); V = .62; st, dk, fl = J["STEEL"], J["DARKS"], J["FELTM"]; HZ = ZW - .040; X0 = -.150
    kesu_([o for o in N["michi"][0].children if o.name.startswith("neji")]); bbox("teita", (13 * tw + .012, .042, .008), (.0, FY, HZ - .004), st, r=.05); bbox("teita2", (13 * tw + .012, .042, .002), (0, FY, HZ + .0005), fl, r=.05); [cyl_p(f"teitap{x}", .006, .12, (x, FY, HZ - .066), J["BRASS"]) for x in (-.12, .12)]; c = J["ORNG"]; bbox("teitaf", (13 * tw + .012, .003, .010), (0, FY - .0215, HZ - .004), mat("teitaf", "#FF8A3C", .4, .7), r=.1); bbox("yamaf", (2 * HALF + .010, .003, .008), (0, -WY - .0235, ZW - .0062), mat("yamaf", "#2FB884", .4, .6), r=.1)
    XR = HALF - tw / 2; TT_ = .145; L = []; nh = ny = 0
    for i in range(34):
        te_ = i % 3 != 2 if i > 5 else i % 2 == 0; k = nh if te_ else ny; nh += te_; ny += not te_; L.append((i, te_, k))
    for i, te_, k in L:
        tg = -1.35 + TT_ * i      # 分かれ道（X0）を通る時刻
        if te_ and k >= 13: continue
        g0 = X0 - STN.x + V * (t - tg)
        if g0 < -LANE0 / 1.36 - .012: continue
        if not te_: P, Q, g = michi_iti(min(g0, XR - k * tw - STN.x)); hai(d[i], P, Q, KI, f"bk{i}", g); continue
        if t < tg: P, Q, g = michi_iti(g0); hai(d[i], P, Q, KI, f"bk{i}", g); continue
        e = t - tg; xf = (6 - k) * tw; q = smooth(e / .20); x = min(xf, X0 + V * e) if xf > X0 else lerp(X0, xf, q); hai(d[i], (x, lerp(-WY, FY, q), lerp(ZW, HZ + .0015, q ** 1.6) + tt / 2 + .010 * math.sin(math.pi * q)), Quaternion((1, 0, 0), math.pi + .5 * math.sin(math.pi * q)), KI, f"bk{i}")
    ph = (t + 1.35) / TT_ + .40; i = int(ph + .5); on = lambda i: next((1.0 if a else 0.0) for n, a, _ in L if n == max(0, min(33, i))); w = lerp(on(i - 1), on(i), smooth((ph + .5 - i) / .95)); e = add(bpy.data.objects.new("wakare", None)); e.location = (X0 + .012, -WY + .020, ZW + .010); e.rotation_euler = (0, 0, lerp(0, -1.05, w)); bbox("wakareb", (.046, .003, .018), (.023, 0, 0), mat("wakare", "#FFC23C", .35, .6), parent=e, r=.2); cyl_p("wakarep", .005, .034, (0, 0, 0), st, e)
    shikomi(1, 4); lt((-.7, -1.3, 1.35), (0, -.28, .66), 12, "#FFE2B8", .35); lt((.8, -1.2, .60), (0, -.2, .66), 4, "#BFE6FF", .3); a = lerp(.34, -.10, smooth(u)); k = smooth(u); kam(V3((-.01, -.29, .655)) + V3((math.sin(a), -math.cos(a), 0)) * lerp(.54, .47, k) + V3((0, 0, lerp(.40, .33, k))), (-.0, -.292, .650), 45, 8, sh=.02)
FUDA3D["hai_gi"] = [("手牌の板", (.10, -.36, .625), .30), ("山の板", (.12, -.262, .69), .60)]
def s_jou_gi(u=.5):
    """すけた牌を2枚、大きく見せる。左＝まん中の線（白）より、磁石が2ミリ下。右＝同じ牌が逆さまに回ると、磁石は線の上へ行く"""
    t = u * SEC["jou_gi"]; iro(); mise(.55, ()); G = takudai(); kikai(); yama4(TOP, KI); C = V3((0, -.02, 1.06)); K = 1.0; ZK = .0045; UP = Quaternion((1, 0, 0), math.pi / 2); k0 = pon(t + .10, 9, 12); q2 = smooth((t - JG[0]) / .35); kai = math.pi * (lambda x: x * x * (3 - 2 * x))(sg(t, JG[1], JG[1] + .55)); dx = lerp(0, .0215, q2)
    for i, (x, rz, g) in enumerate(((-dx, 0, k0), (lerp(.11, .0215, q2), kai, 1.0 if t > JG[0] - .05 else 0))):
        if g <= 0: continue
        o = add(bpy.data.objects.new(f"jg{i}", suke_hai("z1", key="sukeG", a=.62))); o.rotation_mode = "QUATERNION"; q = Quaternion((0, 1, 0), rz) @ UP; o.rotation_quaternion = q; o.location = C + V3((x, 0, 0)) - q @ V3((0, 0, tt / 2)); o.scale = (g * K,) * 3; jisha(o, (0, -ZK, tt / 2), 1.25, f"jgj{i}")
        z = -ZK * math.cos(rz); a = smooth((t - 2.35) / .2) if i == 0 else smooth((t - JG[1] - .45) / .2)
        if a > 0: om = mat("zureM", "#FF7A2E", .4, 3.0); L = .0165 * a; bbox(f"zu{i}", (2 * L, .0005, .0007), C + V3((x, -tt / 2 - .0012, z)), om, r=.1); s_ = -1 if i == 0 else 1; [bbox(f"zv{i}", (.0008, .0005, ZK * a), C + V3((x + s_ * .0148, -tt / 2 - .0012, z / 2)), om, r=.1)]      # オレンジの線＝磁石のまん中。縦の短い線＝ずれの幅
    s = smooth((t - 1.65) / .30)
    if s > 0: bbox("mannaka", (.034 * s + .046 * q2 * s, .0005, .0007), C + V3((0, -tt / 2 - .0011, 0)), mat("mannakaM", "#FFFFFF", .4, 3.2), r=.1)
    lt(C + V3((-.25, -.35, .25)), C, 1.3, "#FFF3E0", .14); lt(C + V3((.25, -.20, .05)), C, .7, "#CFEBFF", .10); lt(C + V3((0, .25, .15)), C, 1.2, "#BFF5E6", .15); k = q2; kam(C + V3((lerp(-.018, .012, smooth(u)), -lerp(.086, .120, k), .006)), C + V3((0, 0, -.001)), 45, 11, sh=.0)
JG = (3.25, 3.90)      # 2枚目が入ってくる・逆さまに回る秒
FUDA3D["jou_gi"] = [("まん中の線", (.012, -.036, 1.0600), .31, .55), ("磁石は、2ミリ下", (-.0215, -.036, 1.0555), .44), ("磁石が、上に", (.0215, -.036, 1.0645), .78)]
def s_jou(u=.5):
    """1列で進む牌。中の磁石が、まん中から2ミリずれている。逆さまの1枚だけが、ポンとはじかれて、皿へもどる"""
    t = u * SEC["jou"]; G, N, D = danmen(.6, -WY - .034, -.075); kesu_(list(N["futa"].children_recursive)); kesu_([o for o in bpy.data.objects if o.name.startswith(("tsuri", "hang0", "hangp0"))]); ochiru(12 + t * .8, N, D, t); kesu_([o for o in N["push"][0:1]]); st, dk = J["STEEL"], J["DARKS"]; V = .064; PT = .0535; XG = .0
    zb = ZW; bbox("obi", (.62, .050, .004), (0, -WY, zb - .002), J["RUBBER"], r=.05); [bbox(f"obir{i}_{int((i * .02 + t * V) // .60)}", (.0016, .046, .001), (-.30 + ((i * .02 + t * V) % .60), -WY, zb + .0003), st, r=.1) for i in range(30)] and None; [bbox(f"obih{s}", (.62, .003, .012), (0, -WY + s * .0275, zb + .001), st, r=.1) for s in (-1, 1)]
    H = ("m3", "z6", "p7", "m7", "m4", "z7", "m1", "z6", "m9", "p7"); BAD = 4; TB = (.47 + .16) * SEC["jou"]; x0 = XG - V * TB + BAD * PT      # BAD の牌が、TB 秒に、門の真ん中へ来る
    for i, c in enumerate(H):
        x = x0 - i * PT + V * t; bad = i == BAD; se = cl(1 - (abs(x - XG) - .040) / .030); g = max(.001, cl((.30 - abs(x)) / .03)); fr = "su" if abs(x - XG) < .085 else "f"; p = V3((x, -WY, zb + tt / 2 + .0005)); q = Quaternion((0, 0, 1), math.pi if bad else 0)
        if bad and t > TB: e = t - TB; p = V3((XG + V * .3 * e, -WY + .40 * e, zb + tt / 2 + .92 * e - 2.05 * e * e)); q = Quaternion((1, 0, 0), -6.6 * e) @ Quaternion((0, 0, 1), math.pi + 1.2 * e)
        if bad and t > TB and p.z < .600: continue
        o = add(bpy.data.objects.new(f"jo{i}", suke_hai(c, a=round(1 - .5 * se, 2)))); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q; o.location = p - q @ V3((0, 0, tt / 2)); o.scale = (g,) * 3; jisha(o, (0, -.0045, tt / 2), 1.05, f"jj{i}")
        if not bad or t < TB: m = mat("chuosen", "#FFFFFF", .4, 2.2); sen_ = bbox(f"sen{i}", (tw * .92, .0006, .0006), p + V3((0, 0, tt / 2 + .0006)), m, r=.1); sen_.scale = [v * g for v in sen_.scale]
    bad_ = smooth((t - TB + .28) / .10); ok = mat("monok", "#4FE0A0", .4, 5); ng = mat("monng", "#FF4A2C", .4, 9); lamp = ng if .5 < bad_ and t < TB + .9 else ok; bbox("mon1", (.026, .012, .086), (XG, -WY + .040, zb + .037), dk, r=.15); bbox("monu", (.030, .066, .012), (XG, -WY + .013, zb + .078), dk, r=.2); bbox("monl", (.018, .046, .003), (XG, -WY + .012, zb + .0855), lamp, r=.2); bbox("monl2", (.022, .0025, .005), (XG, -WY - .0205, zb + .078), lamp, r=.2); [cyl_p(f"monk{s}", .006, .010, (XG, -WY + s * .010, zb + .070), J["COPPER"]) for s in (-1, 1)]; point((XG, -WY - .02, zb + .062), .05, "#FF6A4A" if lamp is ng else "#7FFFC0", .01)
    e = sg(t, TB - .02, TB + .06) * (1 - sg(t, TB + .16, TB + .42)); o = bbox("hane", (.022, .030, .004), (XG, -WY, zb + .0005 + .020 * e), J["ORNG"], (-.5 * e, 0, 0), r=.1); 
    shikomi(1, 4.5); lt((-.5, -.9, 1.35), (0, -.2, .66), 6, "#FFEBCF", .3); lt((.6, -.8, .9), (0, -.2, .66), 2.4, "#CFEBFF", .25); a = lerp(-.42, .14, smooth(u)); k = smooth((t - .4) / 1.2) * (1 - smooth((t - TB - .02) / .55)); kam(V3((XG, -WY + .02, zb)) + V3((math.sin(a), -math.cos(a), 0)) * lerp(.27, .150, k) + V3((0, 0, lerp(.34, .205, k))), V3((XG, -.205, zb - .01)).lerp(V3((XG, -WY + .010, zb + .018)), k), 42, 9, sh=.02)
FUDA3D["jou"] = [("まん中から2ミリずれた磁石", (0, -.267, .69), .27), ("逆さま", (0, -.262, .76), .55)]
def s_matome(u=.5):
    """op の逆回し: 空中の部品が、年の順に戻ってきて、カチッと1台に組み上がる → 山と、伏せた配牌が、せり上がる"""
    t = u * SEC["matome"]; q = lambda a, d=.34: 1 - (lambda k: k * k * (2.7 * k - 1.7) if k < 1 else 1)(sg(t, a, a + d)); E = dict(dai=q(.10), sara=0, michi=q(.38), dan=q(.62), ita=q(.86), ue=q(1.12, .36), futa=q(1.34, .34)); hi = smooth((t - 1.45) / .6)
    r = smooth((t - 1.72) / .48); bunkai(E, t, 13.0 + t * 1.1, r, lerp(.34, .95, hi), cl(t - 1.50, .001), smooth((t - 1.90) / .48)); a = lerp(.42, -.30, smooth(u)) ; R = lerp(1.80, 1.40, smooth((t - .9) / 1.7)); kam(meguru((0, 0, .70), R, a, lerp(.58, .74, smooth(u))), (0, 0, lerp(.82, .74, smooth((t - .8) / 1.4))), 41, 6, sh=.02)
    lt(meguru((0, 0, 1.0), 1.7, -1.0, 1.2), (0, 0, .75), 28, "#FFE2B8", .5); lt(meguru((0, 0, .7), 1.9, 1.3, .5), (0, 0, .7), 14, "#BFE6FF", .4); lt((0, 1.5, 1.5), (0, 0, .8), 20, "#FFD9A0", .4)
FUDA3D["matome"] = [("裏返す・混ぜる", (0, 0, .58), .10), ("積む", (0, -.262, .70), .25), ("サイコロ", (0, 0, .80), .52), ("点数", (0, -.52, .70), .48)]
def kesu():
    """前のコマの物を、まとめて消す（1つずつ消すと、店の中は物が多くて1コマに7秒かかった）。コマの間で使い回す形（牌・箱・柱）と材質は、捨てない"""
    C_ = bpy.data.collections.get("MISE"); nk = {o.name for o in C_.objects} if C_ else set(); bpy.data.batch_remove([o for o in bpy.data.objects if o.name not in nk]); X3._MC.clear(); nk = {m.as_pointer() for L in (X3._T, _NT, *(J[k] for k in ("_MESH", "_BASE", "_BC"))) for m in L.values()}
    bpy.data.batch_remove([m for m in bpy.data.meshes if m.users == 0 and m.as_pointer() not in nk] + [c for c in bpy.data.curves if c.users == 0] + [c for c in bpy.data.lights if c.users == 0] + [c for c in bpy.data.cameras if c.users == 0] + [w for w in bpy.data.worlds if w != sc.world])
K3.kesu = kesu
SH = {k: globals()["s_" + k] for k in ("hensen", "op", "han", "han_gi", "zen_ma", "zen_su", "zen_tu", "ana_ng", "ana", "dice", "hai_gi", "jou_gi", "jou", "matome")}      # A の12場面だけ（ほかの部品の s_te などを、まぎれこませない）
K3.FUDA.update({k: v for k, v in FUDA3D.items() if k not in ("han", "matome")})      # 上の札・表と同じ言葉の名札は出さない
if __name__ == "__main__": main(SH, {})

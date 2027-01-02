# -*- coding: utf-8 -*-
"""「世界の麻雀を、1周」の部品: 地球・旗・7か所の部屋・牌と道具（台本＝daihon_an.py の sekai・調べたこと＝docs/video-ideas.md「9」）。**場面は sekai_hito.py**（hitoire.py が読む）
大きさは全部メートル。卓のまん中が (0, 0)・床が z 0・卓の面が TOP。手前が -y。部屋は matomeru() で1つの形にまとめて、1回だけ作る（毎コマ作ると遅い）
絵のもと（地球・旗・布・役の表・看板）は sekai_tex.py で先に作り、SEKAI_TEX に置く。**国境は描かない**。旗は「7か所」の印
牌の大きさ: 日本を1として、たての長さ（docs の表）で決める。四川・中国の公式は、決まった大きさが無いので、数字は出さない"""
from kagaku3d import *
import tenbo3d as TB, takumodel as TM
TOP = .76; SM = .0264 / TW; WT, LT, AT = TW * SM, TL * SM, TT * SM      # 日本の牌（幅・たて・厚み m）
TEX = os.environ.get("SEKAI_TEX") or os.path.join(os.path.dirname(os.environ.get("PH_CACHE", "/tmp/x")), "sekai", "tex")
MM = dict(jp=26, hk=37, tw=36, vn=36, us=30); OK_ = {k: v / 26 for k, v in MM.items()}; OK_.update(sc=1.30, cn=1.30)
SE = dict(jp=None, hk="#1F8F5A", tw="#2A6FB8", sc="#3FA7A0", vn="#C8452E", us="#E58CA6", cn="#1D4F8F")      # 背の色（場所の見分け。架空）
C34 = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]
T = lambda t, a, d=.3: smooth((t - a) / d)
def soto(t, a, d): return 1 - (1 - cl((t - a) / d)) ** 3      # すっと出て、ゆっくり止まる
def hane(t, a, d=.28): q = cl((t - a) / d); return q * (1 + 1.1 * math.sin(math.pi * q) * (1 - q) * 1.6)      # ぽんと出て、少し行きすぎる
# ---- 材質と形 ----
def M(c, r=.6, e=0.0, me=0.0, co=0.0): return mat(f"sk{c}{r}{e}{me}{co}", c, r, e, me, co)
def B(p, d, c, rot=(0, 0, 0), bev=.006, **k): return box(p, d, M(c, **k) if isinstance(c, str) else c, rot, bev)
def C(p, ra, h, c, rot=None, seg=32, r2=None, bev=0, **k):
    o = cyl(p, ra, h, M(c, **k) if isinstance(c, str) else c, seg, bev, r2)
    if rot: o.rotation_euler = rot
    return o
def S(p, ra, c, s=(1, 1, 1), rot=None, **k):
    o = tama(p, ra, M(c, **k) if isinstance(c, str) else c, s)
    if rot: o.rotation_euler = rot
    return o
def L(a, b, ra, c, r2=None, **k): return bou(a, b, ra, M(c, **k) if isinstance(c, str) else c, r2)
def H(P, ra, c, closed=False, **k): return sen([V3(p) for p in P], ra, M(c, **k) if isinstance(c, str) else c, closed)
def W(p, ra, c, tube=.004, rot=(0, 0, 0), n=40, **k): return fuchi(p, ra, M(c, **k) if isinstance(c, str) else c, tube, n, rot)
def e_mat(n, emit=0.0, rough=.7, alpha=False, box_=0.0):
    """絵をはった材質。box_＞0 … 服の布（形の場所で、くり返しはる。box_＝1mに何回）"""
    k = f"e_{n}{emit}{box_}"; m = bpy.data.materials.get(k)
    if m: return m
    m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; x = nt.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(os.path.join(TEX, n + ".png"), check_existing=True); nt.links.new(x.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if box_: c = nt.nodes.new("ShaderNodeTexCoord"); p = nt.nodes.new("ShaderNodeMapping"); p.inputs["Scale"].default_value = (box_,) * 3; x.projection = "BOX"; x.projection_blend = .15; nt.links.new(c.outputs["Object"], p.inputs[0]); nt.links.new(p.outputs[0], x.inputs[0])
    if emit: nt.links.new(x.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if alpha: nt.links.new(x.outputs[1], b.inputs["Alpha"])
    return m
def ita(n, p, w, h, rot=(math.pi / 2, 0, 0), emit=0.0, alpha=False, rough=.7, name="ita"):
    """絵の板（手前向き）"""
    me = bpy.data.meshes.new("ita"); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(e_mat(n, emit, rough, alpha)); o = add(bpy.data.objects.new(name, me)); o.location = p; o.rotation_euler = rot; return o
def kanban(n, p, h, emit=2.2, rot=0.0, c="#20242C", d=.05):
    """光る看板（sekai_tex.py の kan_<n>.png。横と縦の比は絵のまま）"""
    w_, h_ = bpy.data.images.load(os.path.join(TEX, f"kan_{n}.png"), check_existing=True).size; w = h * w_ / h_; R = Matrix.Rotation(rot, 3, "Z"); B(p, (w * 1.04 + .01, d, h * 1.04 + .01), c, (0, 0, rot), .01); ita("kan_" + n, V3(p) + R @ V3((0, -d / 2 - .004, 0)), w, h, (math.pi / 2, 0, rot), emit)
def yuka_(c1, c2, w, x=3.2, y0=-3.0, y1=3.4, rough=.35, z=0.0):
    """市松の床（1つの網に、2色）"""
    nx, ny = int(2 * x / w), int((y1 - y0) / w); V = [(-x + i * w, y0 + j * w, z) for j in range(ny + 1) for i in range(nx + 1)]; me = bpy.data.meshes.new("yuka"); me.from_pydata(V, [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]); [me.materials.append(M(c, rough, co=.3)) for c in (c1, c2)]; [setattr(p, "material_index", (k // nx + k % nx) % 2) for k, p in enumerate(me.polygons)]; add(bpy.data.objects.new("yuka", me))
def matomeru(nm, f, moto):
    """f() で作った物を、1つの形にまとめて、しまっておく。返すのは、その部屋の物（形1つ＋光）。moto＝毎コマ消さない物の名前の集まり"""
    a = {o.name for o in bpy.data.objects}; f(); N = [o for o in bpy.data.objects if o.name not in a]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); CO, LV, PS, MI, UV, MT, nv = [], [], [], [], [], [], 0; out = [o for o in N if o.type == "LIGHT"]
    for o in N:
        if o.type not in ("MESH", "CURVE", "FONT"): continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); n, l, q = len(me.vertices), len(me.loops), len(me.polygons)
        if q:
            co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); m = np.array(o.matrix_world); co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; lv = np.empty(l, np.int32); me.loops.foreach_get("vertex_index", lv); ps = np.empty(q, np.int32); me.polygons.foreach_get("loop_total", ps); mi = np.empty(q, np.int32); me.polygons.foreach_get("material_index", mi); sm = np.empty(q, bool); me.polygons.foreach_get("use_smooth", sm); uv = np.zeros(l * 2, np.float32); me.uv_layers.active and me.uv_layers.active.data.foreach_get("uv", uv); ms = [s.material for s in o.material_slots] or [M("#CCCCCC")]
            for x in ms:
                if x not in MT: MT.append(x)
            LUT = np.array([MT.index(x) for x in ms]); CO.append(co); LV.append(lv + nv); PS.append(ps); MI.append(np.stack([LUT[np.minimum(mi, len(ms) - 1)], sm], 1)); UV.append(uv); nv += n
        ev.to_mesh_clear()
    me = bpy.data.meshes.new("heya_" + nm); lv = np.concatenate(LV); ps = np.concatenate(PS); mi = np.concatenate(MI); me.vertices.add(nv); me.vertices.foreach_set("co", np.concatenate(CO).ravel()); me.loops.add(len(lv)); me.loops.foreach_set("vertex_index", lv); me.polygons.add(len(ps)); me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(ps)[:-1]]).astype(np.int32)); [me.materials.append(x) for x in MT]; me.polygons.foreach_set("material_index", mi[:, 0].astype(np.int32)); me.polygons.foreach_set("use_smooth", mi[:, 1].astype(bool)); u = me.uv_layers.new(); u.data.foreach_set("uv", np.concatenate(UV)); me.update(calc_edges=True); me.validate()
    o = add(bpy.data.objects.new("heya_" + nm, me)); X3._T["heya_" + nm] = me; out.append(o); [bpy.data.objects.remove(q, do_unlink=True) for q in N if q.type != "LIGHT"]
    for i, q in enumerate(out): q.name = f"heya_{nm}_{i}"; moto.add(q.name)
    return out
# ---- 牌 ----
def back(c, col):
    """背の色だけを変えた牌（表の絵と形は、そのまま）"""
    if not col: return c
    k = c + "se" + col
    if k not in X3._T: q = X3.tile_mesh(c).copy(); [q.materials.__setitem__(i, mat("se" + col, col, .32, coat=.4)) for i in range(len(q.materials)) if q.materials[i].name.startswith("back")]; X3._T[k] = q
    return k
def etile(n, se):
    """表に、絵（sekai_pai.py の pai_<n>.png）を彫って色を入れた牌。日本に無い牌（花牌・ジョーカー）"""
    k = f"et{n}{se}"
    if k not in X3._T:
        import bmesh
        q = X3.tile_mesh(back("z5", se)).copy(); q.materials.append(e_mat("pai_" + n, rough=.45, alpha=True)); w, h = TW * .43, TL * .43; bm = bmesh.new(); bm.from_mesh(q); u = bm.loops.layers.uv.active or bm.loops.layers.uv.new(); f = bm.faces.new([bm.verts.new((x * w, y * h, TT / 2 + .0009)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); f.material_index = len(q.materials) - 1
        for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[u].uv = c
        bm.to_mesh(q); bm.free(); X3._T[k] = q
    return k
def hai(n, c, p, rot=(0, 0, 0), k=1.0): o = tile(c, p, rot, SM * k); o.name = n; return o      # 寝かせた牌（表が上）
RZ = lambda s: Matrix.Rotation(s * math.pi / 2, 3, "Z")
def tatsu(n, c, x, y, k=1.0, z=TOP, yaw=0.0, lean=0.0, pitch=0.0):
    """立っている牌（表が手前。底のまん中が (x, y, z)）。pitch＝うしろへ倒す角度・lean＝左右。角が、面の下に入らない"""
    Q = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(lean, 3, "Y") @ Matrix.Rotation(-pitch, 3, "X"); lo = min((Q @ V3((sx * WT * k / 2, sy * AT * k / 2, 0))).z for sx in (-1, 1) for sy in (-1, 1)); o = hai(n, c, V3((x, y, z - lo)) + Q @ V3((0, 0, LT * k / 2)), (0, 0, 0), k); o.rotation_euler = (Q @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler(); return o
def te_hai(s, cs, k=1.0, col=None, y=-.345, tag="te", mae=0.0):
    """席 s の手牌（持ち主を向いて立つ）。mae＝うしろへ少しかたむける"""
    for i, c in enumerate(cs): p = RZ(s) @ V3(((i - (len(cs) - 1) / 2) * WT * k * 1.015, y, 0)); tatsu(f"{tag}{s}_{i}", back(c, col), p.x, p.y, k, TOP + .0015, s * math.pi / 2, 0, mae)
def yama(s, n=17, k=1.0, col=None, y=-.235, tag="ym", zure=0.0, seed=0, oku=0.0):
    """席 s の前の山（n列・2段・裏向き）。zure＝ガタガタの量 0〜1・oku＝前へ押した量"""
    rd = random.Random(seed + s)
    for i in range(n):
        for j in (0, 1): d, a = rd.uniform(-.016, 0) * zure, rd.uniform(-.14, .14) * zure; p = RZ(s) @ V3(((i - (n - 1) / 2) * WT * k * (1.01 + .0 * zure), y + d + oku, 0)); hai(f"{tag}{s}_{i}_{j}", back("z5", col), (p.x, p.y, TOP + .0015 + AT * k * (j + .5)), (math.pi, 0, s * math.pi / 2 + a), k)
def jitile(tx, col="#1F5FB8", size=.15, hosi=True, se="#C8452E"):
    """字の入った牌（ジョーカー）。まん中に大きい字、下に JOKER"""
    k = f"jk{tx}{col}{se}"
    if k not in X3._T:
        a = {o.name for o in bpy.data.objects}; tile(back("z5", se), (0, 0, 0)); TB.ji(tx, (0, .035, TT / 2 + .0008), (.36 if len(tx) == 1 else .20 / (.35 * len(tx))), col, 0, (0, 0, 0)); TB.ji("JOKER", (0, -.115, TT / 2 + .0008), .20, "#D8322B", 0, (0, 0, 0)); moto = set(); matomeru("tmp_" + k, lambda: None, moto) if False else None
        N = [o for o in bpy.data.objects if o.name not in a]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); import bmesh; bm = bmesh.new(); MT = []
        for o in N:
            me = o.evaluated_get(dg).to_mesh(); me = me.copy() if False else me; b0 = len(MT); MT += [q.material for q in o.material_slots]; n0 = len(bm.faces); v0 = len(bm.verts); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
            for v in bm.verts[v0:]: v.co = o.matrix_world @ v.co
            for f in bm.faces[n0:]: f.material_index += b0
            o.evaluated_get(dg).to_mesh_clear()
        me = bpy.data.meshes.new(k); bm.to_mesh(me); bm.free(); [me.materials.append(x) for x in MT]; X3._T[k] = me; [bpy.data.objects.remove(o, do_unlink=True) for o in N]
    return k
def hana(p, r, t=1.0, c="#F27BA0", c2="#FFD24A", rot=(0, 0, 0), name="hana"):
    """咲く花（花びら6枚・まん中）。t＝0〜1 で開く"""
    if t <= .01: return
    e = add(bpy.data.objects.new(name, None)); m, g = M(c, .5), M(c2, .4, .3)
    for i in range(6): a = i * TAU / 6; o = tama((math.cos(a) * r * .55 * t, math.sin(a) * r * .55 * t, r * .18), r * .40, m, (1.1, .72, .30), e); o.rotation_euler = (0, -.45 + .2 * t, a); o.name = f"{name}_{i}"
    o = tama((0, 0, r * .26), r * .24, g, (1, 1, .7), e); o.name = name + "_c"; e.location = p; e.scale = (max(.01, hane(t, 0, 1)),) * 3; e.rotation_euler = rot; return e
# ---- 卓と、いす ----
FELT = "#1F7F58"
def tukue(c="#6A2E1E", c2="#8E4630", ashi="maru", w=.90):
    """手で積む卓（緑の布）。面が TOP"""
    B((0, 0, TOP - .030), (w, w, .056), c, bev=.010, co=.4); B((0, 0, TOP - .002), (w - .10, w - .10, .006), FELT, bev=.001, r=.95); [B((sx * (w / 2 - .026) if ax else 0, 0 if ax else sx * (w / 2 - .026), TOP + .006), ((.050, w, .022) if ax else (w, .050, .022)), c2, bev=.006, co=.5) for sx in (-1, 1) for ax in (0, 1)]; B((0, 0, TOP - .10), (w - .10, w - .10, .09), c, bev=.008, co=.3)
    for sx in (-1, 1):
        for sy in (-1, 1): L((sx * (w / 2 - .07), sy * (w / 2 - .07), TOP - .1), (sx * (w / 2 - .05), sy * (w / 2 - .05), .005), .026, c, .018, co=.3)
SD = .74      # いすのまん中までの、卓のまん中からの長さ
def isu_(s, f, r=SD):
    """席 s に、いす f() を置く（f は、前が +y・座る人の場所が原点）"""
    a = {o.name for o in bpy.data.objects}; f(); e = add(bpy.data.objects.new("isuE", None)); [setattr(o, "parent", e) for o in bpy.data.objects if o.name not in a and o.parent is None and o is not e]; p = RZ(s) @ V3((0, -r, 0)); e.location = p; e.rotation_euler = (0, 0, s * math.pi / 2)
ZH = .565      # 座る高さ
def isu_ki(c="#7A3A24", seat="#B8392E", se=True):
    B((0, 0, ZH - .02), (.36, .34, .04), c, bev=.012, co=.4); B((0, 0, ZH + .008), (.32, .30, .03), seat, bev=.014); [L((sx * .15, sy * .14, ZH - .03), (sx * .17, sy * .16, 0), .016, c, co=.3) for sx in (-1, 1) for sy in (-1, 1)]; [L((sx * .16, -.16, .2), (sx * .16, .16, .2), .010, c) for sx in (-1, 1)]
    if se: [L((sx * .15, -.155, ZH), (sx * .16, -.20, ZH + .46), .015, c) for sx in (-1, 1)]; B((0, -.198, ZH + .40), (.34, .022, .12), c, (.1, 0, 0), .01); [B((x, -.18, ZH + .18), (.03, .014, .34), c, (.1, 0, 0), .004) for x in (-.07, 0, .07)]
def isu_take_(c="#D9AE58", d="#9A7030"):
    """竹のいす（ひじかけつき）"""
    for x in (-.20, .20): L((x, .16, 0), (x, .16, ZH + .20), .017, c, co=.3); L((x, -.17, 0), (x, -.21, ZH + .50), .017, c, co=.3); L((x, .18, ZH + .20), (x, -.20, ZH + .22), .015, c, co=.3); L((x, .16, .16), (x, -.17, .16), .011, c); [C((x, y, z), .0195, .008, d, seg=16) for y, z in ((.16, .2), (.16, .42), (.16, .62), (-.175, .25), (-.185, .48))]
    [L((-.20, y, ZH - .01), (.20, y, ZH - .01), .013, c, co=.3) for y in np.linspace(-.16, .16, 12)]; [L((-.205, -.205, z), (.205, -.205, z), .014, c, co=.3) for z in (ZH + .46, ZH + .24)]; [L((x, -.19, ZH), (x, -.205, ZH + .46), .009, c) for x in np.linspace(-.15, .15, 8)]
def isu_pura(c="#D8352C"):
    """屋台の丸いす"""
    C((0, 0, ZH - .015), .165, .03, c, bev=.01, co=.4); [L((sx * .09, sy * .09, ZH - .03), (sx * .15, sy * .15, 0), .018, c, .014, co=.3) for sx in (-1, 1) for sy in (-1, 1)]; W((0, 0, .22), .155, c, .010)
def isu_50(c="#3FA99B"):
    """1950年代ふうの、クロムの足のいす"""
    g = M("#D8DEE0", .15, me=.95); B((0, 0, ZH), (.37, .35, .06), c, bev=.028, co=.5); B((0, -.20, ZH + .33), (.36, .05, .26), c, (.12, 0, 0), .024, co=.5); [L((sx * .15, .14, ZH - .03), (sx * .17, .17, 0), .010, g) for sx in (-1, 1)]; [H([(sx * .15, -.13, 0), (sx * .15, -.15, ZH - .03), (sx * .15, -.19, ZH + .1), (sx * .15, -.235, ZH + .44)], .010, g) for sx in (-1, 1)]; W((0, 0, ZH), .0, g, .001)
def isu_ofi(c="#2A3A48", c2="#5A6A78"):
    """雀荘・大会の、ひじかけつきのいす"""
    B((0, 0, ZH), (.40, .36, .08), c, bev=.03); B((0, -.21, ZH + .34), (.40, .07, .50), c, (.10, 0, 0), .03); C((0, 0, .32), .025, .44, c2, me=.7, r=.3); [L((0, 0, .07), (math.cos(a) * .22, math.sin(a) * .22, .04), .016, c2, me=.7) for a in [k * TAU / 5 + .3 for k in range(5)]]; [S((math.cos(a) * .22, math.sin(a) * .22, .025), .025, "#15181B") for a in [k * TAU / 5 + .3 for k in range(5)]]
# ---- 道具 ----
def chawan(p, k=1.0, aku=0.0, name="cw"):
    """ふた付きの茶わん（受け皿・わん・ふた）"""
    w, b = M("#F7F8F3", .15, co=.8), M("#2C5FA8", .25, co=.6); e = add(bpy.data.objects.new(name, None)); L_ = [C((0, 0, .004), .030, .006, w, r2=.050), C((0, 0, .034), .022, .054, w, r2=.044), W((0, 0, .061), .044, b, .0016), W((0, 0, .030), .034, b, .0022), C((0, 0, .058), .041, .002, "#C9962E", r=.1, co=.8)]; f = add(bpy.data.objects.new(name + "f", None)); F_ = [S((0, 0, 0), .042, w, (1, 1, .32)), W((0, 0, .008), .030, b, .0014), C((0, 0, .018), .008, .010, w, r2=.012)]
    [setattr(o, "parent", e) for o in L_ + [f]]; [setattr(o, "parent", f) for o in F_]; f.location = (.046 * aku, 0, .064 + .010 * aku); f.rotation_euler = (0, .9 * aku, 0); e.location = p; e.scale = (k,) * 3; return e
def mono(p, yaw=0.0, L_=.66, name="mono", h=.018):
    """牌尺（長い物差し。明るい木・目もり・赤いはし）"""
    e = add(bpy.data.objects.new(name, None)); w, d = M("#EFC67C", .4, co=.4), M("#6A3E16"); O = [box((0, 0, 0), (L_, .012, h), w, bev=.002)] + [box((x, -.0063, .004), (.0014, .0006, .008 if i % 5 == 0 else .005), d, bev=0) for i, x in enumerate(np.linspace(-L_ / 2 + .012, L_ / 2 - .012, 61))] + [box((s * (L_ / 2 - .004), 0, 0), (.010, .0128, h + .0006), M("#C0392B", .4, co=.4), bev=.002) for s in (-1, 1)]; [(setattr(o, "parent", e), setattr(o, "name", f"{name}{i}")) for i, o in enumerate(O)]; e.location = p; e.rotation_euler = (0, 0, yaw); return e
def rakku(s, c="#C0392B", L_=.44, y=-.352):
    """牌をのせる台（アメリカ）"""
    R = RZ(s); g = M("#E6C05A", .25, me=.8); q = lambda p, d, m, rx=0.0: box(R @ V3(p), d, M(m, .25, co=.6) if isinstance(m, str) else m, (Matrix.Rotation(s * math.pi / 2, 3, "Z") @ Matrix.Rotation(rx, 3, "X")).to_euler(), .003); q((0, y, TOP + .006), (L_, .060, .008), c); q((0, y - .026, TOP + .013), (L_, .008, .012), c); q((0, y + .024, TOP + .026), (L_, .008, .042), c, -.22); [q((sx * (L_ / 2 + .004), y, TOP + .016), (.010, .066, .030), g) for sx in (-1, 1)]
def te_rakku(s, cs, k, col, y=-.352, tag="rk"):
    for i, c in enumerate(cs): p = RZ(s) @ V3(((i - (len(cs) - 1) / 2) * WT * k * 1.015, y + .002, 0)); tatsu(f"{tag}{s}_{i}", back(c, col), p.x, p.y, k, TOP + .0105, s * math.pi / 2, 0, .20)
def chochin_(p, r, c="#E8382A", tate=1.12, e=1.6, name="cho", fusa=True):
    """灯り（色の布・骨の輪・ふさ）"""
    m = M(c, .7, e); k, g = M("#1A1212", .5), M("#E0AE48", .3, me=.8); S(p, r, m, (1, 1, tate)); p = V3(p)
    for i in range(8): a = i * TAU / 8; H([p + V3((math.cos(a) * r * 1.012 * math.sin(b), math.sin(a) * r * 1.012 * math.sin(b), r * tate * 1.012 * math.cos(b))) for b in np.linspace(.35, math.pi - .35, 9)], r * .016, g)
    [C(p + V3((0, 0, s * r * tate * .97)), r * .36, r * .14, g, seg=20) for s in (-1, 1)]
    if fusa: L(p - V3((0, 0, r * tate)), p - V3((0, 0, r * tate + r * .75)), r * .05, c, r * .12); L(p + V3((0, 0, r * tate)), p + V3((0, 0, r * tate + .25)), .003, k)
def seiro(p, n=3, k=1.0, open_=True):
    """せいろ（竹の輪を重ねて、いちばん上に点心）"""
    p = V3(p); h = .036 * k; r = .085 * k
    for i in range(n): z = h * (i + .5); C(p + V3((0, 0, z)), r, h * .92, "#D9A860", seg=40); W(p + V3((0, 0, z + h * .30)), r * 1.01, "#A97838", .0035 * k); W(p + V3((0, 0, z - h * .30)), r * 1.01, "#A97838", .0035 * k)
    z = h * n; W(p + V3((0, 0, z + .004 * k)), r * .96, "#C4914A", .007 * k); C(p + V3((0, 0, z - .002)), r * .9, .004, "#F3E7C8")
    for i in range(4): a = i * TAU / 4 + .5; q = p + V3((math.cos(a) * r * .46, math.sin(a) * r * .46, z + .012 * k)); S(q, .026 * k, ("#FFF6E8", "#F6D66A")[i % 2], (1, 1, .72), co=.2); S(q + V3((0, 0, .017 * k)), .007 * k, ("#F2A0B0", "#E8652C")[i % 2])
def kyusu(p, c="#B5563A", k=1.0):
    p = V3(p); S(p + V3((0, 0, .045 * k)), .05 * k, c, (1, 1, .82), co=.5); C(p + V3((0, 0, .086 * k)), .024 * k, .008 * k, c); S(p + V3((0, 0, .096 * k)), .009 * k, c); L(p + V3((.04 * k, 0, .04 * k)), p + V3((.085 * k, 0, .078 * k)), .012 * k, c, .007 * k); H([p + V3((-.045 * k - .03 * k * math.sin(a), 0, .045 * k + .028 * k * math.cos(a))) for a in np.linspace(0, math.pi, 10)], .005 * k, c)
def tapioka(p, k=1.0, c="#C98E5E"):
    """タピオカのお茶（すけるカップ・黒い玉・太いストロー）"""
    p = V3(p); C(p + V3((0, 0, .055 * k)), .027 * k, .105 * k, c, r2=.035 * k, r=.15, co=.8); C(p + V3((0, 0, .114 * k)), .0365 * k, .008 * k, "#F8F6F0", co=.5); rd = random.Random(5)
    for i in range(22): a, z = rd.uniform(0, TAU), rd.uniform(.008, .040); S(p + V3((math.cos(a) * .0285 * k, math.sin(a) * .0285 * k, z * k)), .0058 * k, "#1E1210", r=.2)
    L(p + V3((.004, 0, .10 * k)), p + V3((.018 * k, 0, .165 * k)), .0055 * k, "#F06A9A")
def biru(x, y, w, d, h, seed, z0=-3.0, c="#1A2550", on_=.55, e=1.6):
    """ビル（窓の明かりは、面に並べた四角）"""
    rd = random.Random(seed); box((x, y, z0 + h / 2), (w, d, h), M(c, .7), bev=0); nx, nz = max(2, int(w / .22)), int(h / .26); V, F, I = [], [], []
    for i in range(nx):
        for j in range(nz):
            if rd.random() > on_: continue
            a, b = w * ((i + .2) / nx - .5), w * ((i + .8) / nx - .5); z, z2 = z0 + h * (j + .25) / nz, z0 + h * (j + .72) / nz; q = len(V); V += [(x + a, y - d / 2 - .01, z), (x + b, y - d / 2 - .01, z), (x + b, y - d / 2 - .01, z2), (x + a, y - d / 2 - .01, z2)]; F.append((q, q + 1, q + 2, q + 3)); I.append(rd.randrange(4))
    me = bpy.data.meshes.new("mado"); me.from_pydata(V, [], F); [me.materials.append(M(q, .5, e)) for q in ("#FFD98A", "#FFB45C", "#9CD8FF", "#F7F0DC")]; [setattr(p, "material_index", i) for p, i in zip(me.polygons, I)]; add(bpy.data.objects.new("mado", me))
def ha(p, k, yaw, pitch, col="#3E9A4A", w=.42, fushi=True):
    """1まいの葉（先がとがる・まん中が折れる・長さ k）"""
    V, F = [], []; n = 12
    for i in range(n + 1): s = i / n; q = .5 * math.sin(math.pi * min(1, s * .92 + .06)) ** .8 * w; z = .34 * s - .52 * s * s; V += [(-q, s, z - q * .35), (0, s, z), (q, s, z - q * .35)]
    for i in range(n): a = 3 * i; F += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    me = bpy.data.meshes.new("ha"); me.from_pydata(V, [], F); me.materials.append(M(col, .5)); me.shade_smooth(); o = add(bpy.data.objects.new("ha", me)); o.location = p; o.scale = (k,) * 3; o.rotation_euler = (pitch, 0, yaw); return o
def take(x, y, h=3.6, r=.030, seed=0):
    rd = random.Random(seed); sw = rd.uniform(-.15, .15); L((x, y, 0), (x + sw, y, h), r, "#67A844", r * .7, co=.2); [C((x + sw * z / h, y, z), r * 1.12, .012, "#3F7428", seg=16) for z in np.arange(.2, h, .24)]
    for i in range(20): z = rd.uniform(1.0, h); ha((x + sw * z / h, y, z), rd.uniform(.22, .42), rd.uniform(0, TAU), rd.uniform(-.7, .1), ("#6DB04A", "#4E9438", "#86C25A")[i % 3], .22)
def hachi(p, k=1.0, c="#B8542E", ha_="#3F9A4E", n=12, l=.34, w=.4):
    p = V3(p); C(p + V3((0, 0, .10 * k)), .07 * k, .20 * k, c, r2=.10 * k); rd = random.Random(int(p.x * 91)); [ha(p + V3((0, 0, .18 * k)), l * k * rd.uniform(.7, 1.2), a, rd.uniform(.3, 1.15), ha_, w) for a in np.linspace(0, TAU, n, endpoint=False)]
def panda(p, k=1.0, yaw=0.0, t=0.0, name="pd"):
    """すわって竹を食べるパンダ"""
    e = add(bpy.data.objects.new(name, None)); w, b = M("#F8F6F0", .9), M("#22201F", .9); q = lambda *a: a; kami = .012 * math.sin(t * 9); R = lambda o: (setattr(o, "parent", e), o)[1]
    [R(tama(c, r, m, s)) for c, r, m, s in (((0, 0, .26), .25, w, (1, .92, 1.05)), ((0, .02, .40), .235, b, (1.0, .84, .42)), ((0, -.05, .60), .20, w, (1.12, .98, .94)), ((-.15, -.02, .765), .065, b, (1, .7, 1)), ((.15, -.02, .765), .065, b, (1, .7, 1)), ((-.085, -.215, .625), .050, b, (.85, .5, 1.15)), ((.085, -.215, .625), .050, b, (.85, .5, 1.15)), ((-.078, -.240, .632), .016, w, (1, .6, 1)), ((.078, -.240, .632), .016, w, (1, .6, 1)), ((0, -.235, .555), .060, w, (1.15, .7, .8)), ((0, -.280, .575), .020, b, (1.3, .7, .8)), ((-.19, -.19, .09), .095, b, (.9, 1.25, .9)), ((.19, -.19, .09), .095, b, (.9, 1.25, .9)))]
    R(bou((-.20, -.02, .40), (-.08, -.25, .42 + kami), .068, b, .062)); R(bou((.20, -.02, .40), (.10, -.25, .36), .068, b, .062)); o = R(bou((-.16, -.30, .40 + kami), (.06, -.30, .53 + kami), .015, M("#6DB04A", .5))); h = ha((-.16, -.30, .40), .14, 1.2, .1, "#4E9438", .3); h.parent = e; h = ha((-.13, -.31, .42), .12, 2.0, .2, "#6DB04A", .3); h.parent = e; e.location = p; e.scale = (k,) * 3; e.rotation_euler = (0, 0, yaw); return e
def taxi(p, k=1.0, yaw=0.0, name="tx"):
    """赤い車体に、銀の屋根のタクシー（横向き。前が +x）"""
    e = add(bpy.data.objects.new(name, None)); r, g, k_, w = M("#D8202A", .25, .15, co=.8), M("#DDE2E6", .25, me=.5), M("#15181B", .5), M("#FFF2C4", .4, 5); P = lambda o: setattr(o, "parent", e); [P(box(*a)) for a in (((0, 0, .50), (1.9, .78, .36), r, (0, 0, 0), .09), ((-.08, 0, .80), (1.05, .70, .34), M("#20303C", .1, .1, co=.8), (0, 0, 0), .10), ((-.08, 0, .965), (.86, .66, .05), g, (0, 0, 0), .02), ((-.08, 0, 1.03), (.26, .16, .09), w, (0, 0, 0), .03), ((.94, -.26, .50), (.05, .16, .09), w, (0, 0, 0), .02), ((.94, .26, .50), (.05, .16, .09), w, (0, 0, 0), .02), ((-.94, -.26, .52), (.05, .16, .09), M("#FF3A2A", .4, 3), (0, 0, 0), .02), ((-.08, -.352, .80), (.05, .01, .32), r, (0, 0, 0), 0), ((0, -.395, .40), (1.7, .012, .05), g, (0, 0, 0), 0))]
    for x in (-.60, .60):
        for y in (-.36, .36): o = cyl((x, y, .24), .19, .14, k_, 32); o.rotation_euler = (math.pi / 2, 0, 0); P(o); o = cyl((x, y * 1.10, .24), .10, .10, g, 24); o.rotation_euler = (math.pi / 2, 0, 0); P(o)
    e.location = p; e.scale = (k,) * 3; e.rotation_euler = (0, 0, yaw); return e
exec(compile(open(os.path.join(HERE, "sekai_chikyu.py"), encoding="utf-8").read(), "sekai_chikyu.py", "exec"))
exec(compile(open(os.path.join(HERE, "sekai_heya.py"), encoding="utf-8").read(), "sekai_heya.py", "exec"))
KIRI = {}; SH_ = {}      # 切りかえる所は sekai_hito.py が入れる
SH_KEYS = ("op", "hk", "hk2", "tw", "tw2", "sc", "sc2", "vn", "vn2", "vn3", "us", "us2", "us3", "cn", "cn2", "jp", "jp2", "tou", "ochi", "wrc", "wrc2", "wrc3", "wrc4", "share"); SH_ = {k: None for k in SH_KEYS}

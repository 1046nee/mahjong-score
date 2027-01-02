# -*- coding: utf-8 -*-
"""「雀荘の、変遷100年」の場面（jansohen_ba.py から）。JC＝顔ぶれで、描ける場面がちがう:
  ie: hensen・op・matome ／ 1924: hajime・moga・fue・sen_ng ／ 1978: modoru・cha・menba・te_ng・jidou・peak・kemuri_ng・heru_ng ／ ima: kinen・nokoru・deji・ap_end ／ kodomo: ima"""
_end0 = BA["ap_end"]; BA.clear(); KIRE.clear(); FUDA3D.clear(); exec(compile(yomu_("jansohen_ma.py"), "jansohen_ma.py", "exec")); borrow("jansou3d.py", ["feet"])
DUR_ = dict(hensen=2.19, op=2.54, hajime=3.48, moga=4.24, fue=2.87, sen_ng=3.17, modoru=3.12, cha=3.22, menba=3.85, te_ng=3.22, jidou=5.56, peak=5.07, kemuri_ng=2.31, kinen=4.20, heru_ng=5.41, ima=5.12, matome=3.0, nokoru=2.74, deji=5.03, ap_end=5.06)
es = lambda t, a, b: ease(sg(t, a, b)); na3 = lambda x: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, x))); ns = lambda t, a, b: na3((t - a) / (b - a)); CK = lambda A, B, q, fs=14: cam2(A, B, q, fs)
def kiru(k, *T): KIRE[k] = Kire(tuple(x / DUR_[k] for x in T))      # 場面の中の、カメラの切りかえ（秒）
# ---------------- 動かない人（ほかのお客さん・通りの人）: 生きた人の形を写して、1つの網にする ----------------
NP = os.environ.get("JS_NPC", os.path.join(OUT, "npc")); KYAKU = {}
NASI_ = {o for L in CARRY for o in L} | set(HACHI if not isinstance(HACHI[0], (list, tuple)) else [o for L in HACHI for o in L])
def utsusu_(i, n):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); b = bmesh.new(); MT = []
    for o in _kids(RT(i)):
        if o.type not in ("MESH", "CURVE") or o.hide_render or re.match(r"hachi|hs[0-9bhpw]|su\d|ph\d|btl|cfoot|cpole|back\d|seat\d|side\d|spole|bag|bx|cr\d", o.name) or o in NASI_: continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(o.matrix_world); f0 = len(b.faces); b.from_mesh(me); b.faces.ensure_lookup_table(); sl = [m for m in me.materials] or [None]
        for q in range(f0, len(b.faces)): f = b.faces[q]; m = sl[min(f.material_index, len(sl) - 1)]; m in MT or MT.append(m); f.material_index = MT.index(m)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(n); b.to_mesh(me); b.free(); [me.materials.append(m) for m in MT]; n0 = len(me.polygons); o = add(bpy.data.objects.new("dec", me)); q = o.modifiers.new("d", "DECIMATE"); q.ratio = min(1, 16000 / max(1, n0)); bpy.context.view_layer.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); m2.name = n; m2.use_fake_user = True; print("NPC", n, n0, len(m2.polygons), flush=True); return m2
YO = {"1924": "0ab1ab2ab3ab4ot6b7a", "1978": "0abu1ab2abu3a4ot5ot6au7abu", "ima": "0a1a2a3a4ot6ab7a", "kodomo": "0a1au2a3abu4nt6au7a"}      # 写す人と形（a b＝座る・u＝うしろ姿・o＝お盆・t＝手をふる・n＝立つ）
YOP = dict(a="suwa", b="suwb", u="ushiro", o="obon", t="te", n="tatsu")
def obon(i, f=None):
    """お盆を、両手で持つ。f(親)＝のせる物"""
    r = RT(i); a, b = HAND(i, "R"), HAND(i, "L"); c = (a + b) / 2 + V3((0, -.085 * 0 + .075, .010)); e = add(bpy.data.objects.new("obon", None)); e.parent = r; e.location = c; X.cyl((0, 0, .008), .135, .014, nuri_("#6A2A1C", .35, coat=.4), 48, .004).parent = e; KG.fuchi((0, 0, .018), .132, nuri_("#4A1A10", .4), .006, 48).parent = e; f and oku_(lambda: f(), (0, 0, .016), 1.0, 0, e); return e
OB = (V3((.115, -.620, .985)), V3((-.115, -.620, .985)))
def nose(kind):
    """お盆の上の物"""
    def f():
        if kind == "ocha": [shokki((x, y, 0), "yunomi", j) for j, (x, y) in enumerate(((-.06, .04), (.05, .05), (.0, -.045)))]; [hako_((-.085, -.05 + .035 * q, .012), (.07, .026, .022), nuri_("#FBFAF4", .9), .4) for q in (0, 1)]
        elif kind == "kohi": [shokki((x, y, 0), "kohi", j) for j, (x, y) in enumerate(((-.065, .03), (.06, .04), (.0, -.06)))]
        elif kind == "kare": kare((0, 0, 0))
        elif kind == "juice": [shokki((x, y, 0), "gurasu", j) for j, (x, y) in enumerate(((-.06, .04), (.05, .05), (.0, -.045)))]
    return f
def kare(C, k=1.0):
    C = V3(C); maru(C + V3((0, 0, .006)), .105 * k, .010, nuri_("#F6F4EC", .25, coat=.5)); KG.fuchi(C + V3((0, 0, .013)), .100 * k, nuri_("#3E6FB0", .3), .003, 48); X.tama(C + V3((-.035 * k, .01, .016)), .060 * k, nuri_("#FFFDF4", .8), (1, 1.25, .45)); X.tama(C + V3((.035 * k, .0, .014)), .058 * k, nuri_("#8A4A16", .22, coat=.5), (.95, 1.3, .32)); [X.tama(C + V3(((.03 + .022 * math.cos(a)) * k, .035 * math.sin(a) * k, .030)), .012 * k, nuri_(c, .4), (1, 1, .8)) for a, c in ((.4, "#E8832A"), (2.2, "#E9D08A"), (4.0, "#E8832A"), (5.2, "#E9D08A"))]; [X.tama(C + V3((-.055 * k, -.055 * k + .012 * q, .024)), .009 * k, nuri_("#C22E1E", .5)) for q in range(3)]; X.bou(C + V3((.13 * k, -.07 * k, .008)), C + V3((.13 * k, .05 * k, .008)), .004, nuri_("#C9CDCB", .2, metal=.9)); X.tama(C + V3((.13 * k, .07 * k, .009)), .017 * k, nuri_("#C9CDCB", .2, metal=.9), (1, 1.5, .25))
def yuge_(p, t, n=3, h=.22, r=.010):
    for q in range(n): o = KG.yuge(0, 0, 0, (t * .16 + q * .3) % 1, 1.0, .05, q * 2.1); o.scale = (h * .9, h * .9, h); o.location = V3(p) + V3(((q - (n - 1) / 2) * .035, 0, 0))
if arg("--yaku", ""):      # 人を写して、ファイルに書く
    L = set(); g = [None]
    for i in range(8):
        for pz in [YOP[c] for c in (re.search(rf"{i}([a-z]*)", YO[JC]) or [0, ""])[1]]:
            modosu(); _mae = set(bpy.data.objects); [legs(j, True) for j in range(8)]; [tati(j, False) for j in range(8)]
            if pz[:3] == "suw": suwaru(i, 0, "smile" if pz == "suwa" else "n", tuple(V3(h) - V3((0, .06, 0)) for h in (te_(.13, -.385, .035), te_(-.14, -.40, .035))), back=-.06, stool=False, nod=.10, turn=.12 if pz == "suwa" else -.15)
            else: tati(i, True); tatsu(i, 0, 0, {"te": "joy", "obon": "smile"}.get(pz, "n" if pz == "ushiro" else "smile"), OB if pz == "obon" else (FURU(1, 0), L0) if pz == "te" else (R0, L0), FR, nod=-.10 if pz == "ushiro" else 0); pz == "obon" and obon(i, nose({"1924": "kohi", "1978": "ocha"}.get(JC, "juice")))
            L.add(utsusu_(i, f"{JC}_{i}_{pz}")); bpy.data.batch_remove([o for o in bpy.data.objects if o not in _mae])
    bpy.data.libraries.write(os.path.join(NP, JC + ".blend"), L, fake_user=True); print("YAKU", len(L)); sys.exit(0)
for f_ in [j + ".blend" for j in YO if JC in (j, "ie") and os.path.exists(os.path.join(NP, j + ".blend"))]:
    with bpy.data.libraries.load(os.path.join(NP, f_)) as (a_, b_): b_.meshes = [n for n in a_.meshes if re.match(r"(1924|1978|ima|kodomo)_\d_", n)]
    for m_ in b_.meshes: m_.use_fake_user = True; KYAKU[m_.name] = m_; MESH0.add(m_.name)
def hito_n(n, p=(0, 0, 0), yaw=0.0, k=1.0, name=None):
    """写した人を置く"""
    o = add(bpy.data.objects.new(name or "np" + n, KYAKU[n])); o.location = V3(p); o.rotation_euler = (0, 0, yaw); o.scale = (k,) * 3; return o
def taku_kyaku(C, era, L, rz=0.0):
    """ほかの卓のお客さんと、いす。L＝{席: 人}"""
    for s, n in L.items():
        kd = n.startswith("kodomo") and n.split("_")[1] in ("0", "1", "3", "6"); q = math.tau / 4 * s + rz; o = hito_n(n, V3(C) + V3((0, 0, .02 if kd else 0)), q); e = isu_((0, 0, 0), 0, era, -.06); e.location = V3(C) + Matrix.Rotation(q, 3, "Z") @ V3(e.location); e.rotation_euler = (0, 0, q)
        if era == "26":
            for c in e.children: pass
TKU = {"24": (((-1.42, 1.62, 0), .12), ((1.48, 1.22, 0), -.10)), "55": (((-1.38, 1.75, 0), .10), ((1.46, 1.20, 0), -.08)), "78": (((-1.42, 1.62, 0), .10), ((.82, 1.95, 0), -.06)), "20": (((-1.38, 1.55, 0), .10), ((1.36, 1.22, 0), -.08)), "26": (((-1.40, 1.50, 0), .10), ((1.42, 1.25, 0), -.08))}
ISU_ = {"24": "24", "55": "55", "78": "70", "20": "20", "26": "26"}
OKU = {"24": ({1: "1924_7_suwa", 2: "1924_6_suwb", 3: "1924_2_suwa"}, {1: "1924_0_suwb", 2: "1924_1_suwa", 3: "1924_3_suwb"}), "55": ({1: "1978_7_suwa", 2: "1978_0_suwb", 3: "1978_6_suwa"}, {1: "1978_2_suwa", 2: "1978_7_suwb", 3: "1978_0_suwa"}),
       "78": ({1: "1978_7_suwa", 2: "1978_1_suwb", 3: "1978_0_suwa"}, {1: "1978_3_suwa", 3: "1978_2_suwb"}), "20": ({1: "ima_7_suwa", 2: "ima_6_suwb", 3: "ima_0_suwa"}, {1: "ima_3_suwa", 2: "ima_7_suwa", 3: "ima_6_suwa"}), "26": ({1: "kodomo_7_suwa", 2: "kodomo_6_suwa", 3: "kodomo_3_suwa"}, {1: "kodomo_1_suwa", 2: "kodomo_2_suwa", 3: "kodomo_0_suwa"})}
def kyakutachi(k, nashi=()): [taku_kyaku(C, ISU_[k], {s: n for s, n in L.items() if (j, s) not in nashi}, rz) for j, ((C, rz), L) in enumerate(zip(TKU[k], OKU[k]))]
def te_taku0(k):
    if k == "24": te_taku((0, 0, 0), ki_("#5E3320", "#2E160C"))
    elif k == "55": te_taku((0, 0, 0), ki_("#8A5E38", "#5E3C1E"))
    else: zen_taku((0, 0, 0), 0, {"78": "#8A5A30", "20": "#F0EEE8", "26": "#FAF6EA"}[k], {"78": "#1F7A56", "20": "#2A7F78", "26": "#2F8F5E"}[k])
def uchikake(z=None, tag="tt", kawa=True):
    """打っている途中の卓: 4人の前に13枚の手牌・そのぶん減った山（手前と左の山は使い終わり、奥の山も少し減っている）"""
    for o in [o for o in bpy.data.objects if o.name.startswith((f"{tag}0", f"{tag}3", *[f"{tag}2{i}" + j for i in range(14, 17) for j in "01"])) and o.name not in MOTO and abs(o.location.x) < .5 and abs(o.location.y) < .5]: bpy.data.objects.remove(o, do_unlink=True)
    for s in range(4): [hai(f"te{s}_{j}", "z5" if s else ("m2", "m3", "m4", "p4", "p5", "p6", "s2", "s3", "s4", "s7", "s8", "z7", "z7")[j], seki(s, (j - 6) * TWm * 1.02, -.335, TLm / 2), (math.pi / 2, 0, s * math.pi / 2)) for j in range(13)]
def suw(i, s, k, face="n", H=None, lean=.14, yoru=.06, **q):
    """主役の卓に座る（H＝席から見た、右手・左手の場所）"""
    H = H or ((.13, -.385, .035), (-.13, -.385, .035)); tati(i, False); mae_isu(i, s, ISU_[k], face, tuple(None if h is None else te_(*h) for h in H), lean=lean, yoru=yoru, **q)
def kid(i, s, face, H=None, k=.80, dz=.085, **q):
    """子どもは、ひとまわり小さい。いすの上の台で、手が卓に届く高さに"""
    suw(i, s, "26", face, H, **q); r = RT(i); S_ = Rz(s) @ V3((0, -.66, 0)); L_0 = V3(r.location); z = HIP_Z - SIT_DROP; r.scale = (k,) * 3; r.location = S_ + (L_0 - S_) * k; r.location.z = z + (L_0.z - z) * k + dz; hako_(Rz(s) @ V3((0, -.69, z - .045)), (.34, .32, dz + .02), nuri_(("#F2B632", "#3E9BD0", "#E8705A", "#5CB87A")[s], .5), .3, (0, 0, s * math.pi / 2)); legs(i, False)
def aruku(i, P0, P1, q, face="smile", hands=None, th=None):
    """歩く（置いた足は、すべらない）"""
    a, b = V3((*P0, 0)), V3((*P1, 0)); d = b - a; D_ = d.length; p = a.lerp(b, q); ya = math.atan2(-d.x, d.y) if th is None else th; s = q * D_; B = put_person(i, p, ya, FL + .012 * abs(math.sin(s * 9)), 0, feet(s, D_) if 0 < q < 1 else None, hands or STAND); RT(i).location.z -= FL; fc(i, face); legs(i, True); tati(i, True); vis(PHONE[i], False); return p, ya
def yoru(c="#0E1730", e=.5): w = bpy.data.worlds.new("Wyoru"); w.use_nodes = True; b = w.node_tree.nodes["Background"].inputs; b[0].default_value = hexc(c); b[1].default_value = e; sc.world = w
def sora2(c0, c1, e=1.0):
    """たての色の変わる空（c0＝地平・c1＝上）"""
    w = bpy.data.worlds.new("Wsora"); w.use_nodes = True; nt = w.node_tree; g = nt.nodes.new("ShaderNodeTexCoord"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB"); m = nt.nodes.new("ShaderNodeMapRange"); m.inputs[1].default_value = -.05; m.inputs[2].default_value = .40; r.color_ramp.elements[0].color = hexc(c0); r.color_ramp.elements[1].color = hexc(c1); L = nt.links; L.new(g.outputs["Generated"], s.inputs[0]); L.new(s.outputs["Z"], m.inputs[0]); L.new(m.outputs[0], r.inputs[0]); b = nt.nodes["Background"].inputs; L.new(r.outputs[0], b[0]); b[1].default_value = e; sc.world = w
HK = {}
def hikari_mat(L):
    """光る材質と、もとの強さ"""
    D = {}
    for o in L:
        for m in (o.data.materials if getattr(o, "data", None) and hasattr(o.data, "materials") else ()):
            if m and m.use_nodes and m.node_tree.nodes.get("Principled BSDF"): e = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; e.default_value > 0 and D.setdefault(m.name, e.default_value)
    return D
for k_ in TOBI: HK[k_] = hikari_mat(HEYA[k_ + "mae"] + HEYA[k_ + "kan"])
def tomoru(k, q): [setattr(bpy.data.materials[n].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", e * q) for n, e in HK[k].items()]
def deru(k, *w, ten=False, ka=1.0):
    omise(k, ten, ka); [vis(HEYA[k + x], True) for x in w]
    if w and ten: vis([o for o in HEYA[k + "ten"] if o.location.y < RY0 - 1], False)      # 外から見る時は、中の床の続きを出さない
# ================= 5つの店の通り（JC=ie） =================
JUN = ("24", "55", "78", "20", "26"); DX = 5.55; TENIN = {"24": "1924_4_obon", "55": "1978_4_obon", "78": "1978_5_obon", "20": "ima_4_obon", "26": "kodomo_4_tatsu"}; SHU = {"24": ("1924_0_suwa", "1924_1_suwb", "1924_2_suwb", "1924_3_suwa"), "55": ("1978_0_suwa", "1978_2_suwb", "1978_6_suwa", "1978_7_suwb"), "78": ("1978_0_suwa", "1978_1_suwa", "1978_2_suwb", "1978_3_suwa"), "20": tuple(f"ima_{i}_suwa" for i in range(4)), "26": ("kodomo_2_suwa", "kodomo_1_suwa", "kodomo_0_suwa", "kodomo_3_suwb")}
JIKU = {}
if JC == "ie":
    for j_, k_ in enumerate(JUN):
        a_ = ALL0(); te_taku0(k_); [(hito_n(n, (0, 0, .02 if k_ == "26" and s else 0), s * math.pi / 2, name=f"s{k_}{s}"), isu_((0, 0, 0), s, ISU_[k_], -.06)) for s, n in enumerate(SHU[k_]) if s]; kyakutachi(k_); hito_n(TENIN[k_], (.98 if k_ != "78" else -.55, -1.15 if k_ != "78" else .95, 0), -.35); HEYA[k_ + "kya"] = [o for o in bpy.data.objects if o not in a_]; e_ = add(bpy.data.objects.new("jk" + k_, None)); JIKU[k_] = e_; bpy.context.view_layer.update()
        for o in [o for x in ("", "ten", "mae", "kan", "kya") for o in HEYA[k_ + x]] + TOBI[k_]:
            if o.parent is None: o.parent = e_
        e_.location = (DX * j_, 0, 0); MOTO |= {o.name for o in bpy.data.objects}; MESH0 |= {m.name for m in bpy.data.meshes}; CURVE0 |= {c.name for c in bpy.data.curves}; vis(HEYA[k_ + "kya"], False)
def toori(V, mae=True):
    """通りに、店 V を出す"""
    for n, L in HEYA.items(): vis(L, n in [k + x for k in V for x in ("", "kan", "kya") + (("mae",) if mae else ())])
    for k in JUN: k in V and [setattr(o.data, "energy", e) for o, e in MISEL[k]]
HEN = (0, .45, .90, 1.35, 1.80)
def s_hensen(u):
    """同じ場所の店が、1924年 → 1955年ごろ → 1978年 → 2020年 → 2026年。年は、屋根の上のかんばん"""
    t = u * DUR_["hensen"]; j = sum(t >= a for a in HEN) - 1; k = JUN[j]; v = t - HEN[j]; x = DX * j; toori((k,), False); [tomoru(q, 1) for q in JUN]; sora2("#E9B48C", "#4A5C96", .55); michi_(x - 30, x + 30); q = math.exp(-9 * v) if j else .0; JIKU[k].scale = (1, 1, 1 + .05 * q * math.cos(v * 26)); X.light((x - 4, -9, 8), (x, 0, 1), 620, "#FFE2C0", 4); X.light((x + 5, -8, 5), (x, 0, 1), 260, "#CFDcFF", 4)
    cam_((x + lerp_(-1.5, .5, u), -8.1 + .5 * q + .3 * (1 - u), 3.7), (x, .15, 1.72), 46, 20)
kiru("hensen", *HEN[1:])
def s_op(u):
    """通りを、今から昔へ。店の正面が、とびらのように開いていく"""
    t = u * DUR_["op"]; q = ns(t, .05, 2.45) * .55 + sg(t, .05, 2.45) * .45; cx = DX * 4 * (1 - q); toori([k for j, k in enumerate(JUN) if abs(DX * j - cx) < 8.6]); [tomoru(k, 1) for k in JUN]; sora2("#E9B48C", "#4A5C96", .55); michi_(-14, 36)
    for j, k in enumerate(JUN): JIKU[k].scale = (1, 1, 1); d = DX * j - cx; tobira(k, 1 if j == 4 else na3((d + 4.6) / 3.6))
    X.light((cx - 4, -11, 8), (cx, 0, 1), 760, "#FFE2C0", 4); X.light((cx + 5, -9, 5), (cx, 0, 1), 300, "#CFDCFF", 4); w = ns(t, 0, .5); w2 = ns(t, 2.0, 2.5); cam_((cx + lerp_(.5, 1.2, w) - 1.2 * w2, lerp_(-8.1, -9.6, w) + .8 * w2, lerp_(3.7, 4.0, w)), (cx - .2 * w, .15, 1.72), lerp_(46, 48, w), 20)
def s_matome(u):
    """同じ通りの夜。灯りが、昔から今へ、順につく。お店の人が、外で手をふる"""
    t = u * DUR_["matome"]; q = ns(t, .0, 2.55); cx = DX * 4 * q; toori([k for j, k in enumerate(JUN) if abs(DX * j - cx) < 8.6]); [vis(HEYA[k + "kya"], False) for k in JUN]; yoru("#1A2444", .55); michi_(-14, 36, "#5E5A62", "#2E3038")
    for j, k in enumerate(JUN): JIKU[k].scale = (1, 1, 1); d = DX * j - cx; g = na3((3.6 - d) / 1.8); tobira(k, 0); tomoru(k, .03 + 1.1 * g); [setattr(o.data, "energy", 0) for o, e in MISEL[k]]; X.point((DX * j, -3.6, 1.9), 60 * g, "#FFC98A", .5); n = TENIN[k].replace("obon", "te").replace("tatsu", "te"); abs(d) < 9 and hito_n(n, (DX * j + .15, -3.35 + .0, .025 * abs(math.sin(t * 7 + j))), .06 * math.sin(t * 9 + j), name="te" + k)
    X.light((cx - 5, -10, 9), (cx, 0, 1), 260, "#9FB8FF", 4); w = ns(t, 2.0, 2.9); cam_((cx - 1.5 + 1.5 * q, -10.4 + 1.3 * w, 2.0), (cx + .3 * (1 - q), -2.2, 1.90), 54, 20)
# ================= 1924 =================
def yoru_machi(x0=-11, x1=11):
    """となりの家なみ（灯りは消えている）"""
    rd = random.Random(4); x = -3.9
    for s in (-1, 1):
        x = s * 4.25
        for j in range(3): w = rd.uniform(2.2, 2.9); h = rd.uniform(2.3, 3.0); cx = x + s * w / 2 * 0; hako_((cx, FY + 1.2, h / 2), (w, 2.4, h), awai(("#4A4250", "#3E4456", "#504640")[j], ("#433B48", "#383D4E", "#484038")[j]), .01); hako_((cx, FY + 1.1, h + .14), (w + .3, 2.9, .28), nuri_("#262C38", .7), .3); [hako_((cx + q * w * .22, FY - .01, 1.35), (w * .26, .04, .8), nuri_("#1A2030", .3), .05) for q in (-1, 1)]; x += s * (w + .1)
def s_hajime(u):
    """夜の町。「1924年」の路面電車が通りすぎると、暗い店。ぱっと灯りがつき、とびらが開く"""
    t = u * DUR_["hajime"]; on = ns(t, 1.18, 1.34) * (1 - .55 * math.exp(-max(0, t - 1.30) * 8) * abs(math.sin(t * 34))); deru("24", "mae", "kan", ten=True, ka=on); tomoru("24", .02 + on); yoru("#16203E", .50); michi_(-14, 14, "#5E5A62", "#34363E"); yoru_machi(); q = ns(t, 2.25, 3.25); tobira("24", q); te_taku0("24"); [(hito_n(n, (0, 0, 0), s * math.pi / 2), isu_((0, 0, 0), s, "24", -.06)) for s, n in enumerate(SHU["24"]) if s]; kyakutachi("24")
    [hako_((0, FY - 2.9 + s * .35, -.082), (30, .05, .02), nuri_("#8A8F94", .3, metal=.8), 0) for s in (-1, 1)]; X.light((-6, -9, 8), (0, 0, 1), 330, "#9FB8FF", 4); densha((-1.9 + 9.6 * sg(t, 0, 1.05) ** 1.25, FY - 2.9, -.02), t) if t < 1.05 else None; t < 1.05 and X.point((-1.9 + 9.6 * sg(t, 0, 1.05) ** 1.25, FY - 4.6, 1.9), 60, "#FFD9A0", .6); gaitou(-2.9, FY - 1.25, 2.7); X.point((-2.9, FY - 1.6, 2.7), 40, "#FFD9A0", .2)
    X.point((0, FY - 1.5, 1.7), 75 * on, "#FFC070", .4); hi = X.mat("hai24", "#F4ECD8", .4); [o_ for o_ in (hai("kb7", "z7", (1.13 - .0, FY - .32, 2.28), (math.pi / 2, 0, 0), 9.0),)]; X.bou((1.13, FY - .1, 2.72), (1.13, FY - .42, 2.72), .02, nuri_("#26292B"))
    w = ns(t, .9, 3.45); CK(((-.9, -13.6, 2.5), (0, FY, 1.75), 62), ((.0, -7.2, 1.95), (0, -.4, 1.38), 54), w, 14)
def zasshi(i, side="L", k=1.0):
    """雑誌「麻雀」を、手に持つ（表紙が、相手の側）"""
    def f(): hako_((0, 0, 0), (.20, .016, .28), nuri_("#C8392B", .5), .05); hako_((0, .0095, .0), (.185, .003, .262), nuri_("#F4E6C0", .7), .02); moji("麻雀", (0, .0125, .075), .078, nuri_("#8E2420", .6), (math.pi / 2, 0, math.pi)); X.cyl((0, .012, -.035), .058, .003, nuri_("#2E6A5A", .6), 40).rotation_euler = (math.pi / 2, 0, 0); X.face("z7", (0, .0145, -.035), (0, 1, 0), (0, 0, 1), .30); moji("大特集", (0, .0125, -.112), .036, nuri_("#241C16", .6), (math.pi / 2, 0, math.pi))
    return motsu(i, f, side, (0, .030, .10), k, (-.10, 0, 0))
def s_moga(u):
    """作家が雑誌を持って打つ → 雑誌に寄る → 店の全体（女給さんがコーヒーを運ぶ・店主がカウンターに）"""
    t = u * DUR_["moga"]; deru("24", ten=True); te_taku0("24"); uchikake(); C = sum(t >= x for x in (1.30, 2.16)); g = lambda i: .010 * math.sin(t * 5 + i * 2); k = "24"
    suw(1, 1, k, "smile" if C < 2 else "joy", ((.13, -.37 + g(1), .05 + g(1)), (-.13, -.385, .035)), nod=.08, turn=.25 * math.sin(t * 1.6)); suw(3, 2, k, "smile" if C != 1 else "joy", ((.14, -.37 + g(3), .04), (-.20, -.47, .32) if C < 2 else (-.19, -.47, .26)), nod=.06, turn=.10 * math.sin(t * 2), lean=.05, yoru=.02); zasshi(3)
    suw(2, 3, k, "smile", ((.12, -.37 - g(2), .05 - g(2)), (-.13, -.385, .035)), nod=.10, turn=-.25 * math.sin(t * 1.4)); X.point((.1, -1.1, 1.9), 11, "#FFE2BC", .5)
    if C == 0: tatsu(4, .78, 1.15, "smile", OB, FR - .25); obon(4, nose("kohi")); tati(4, True); CK(((-.55, -2.45, 1.62), (.02, .35, 1.02), 44), ((-.30, -2.15, 1.55), (.02, .42, 1.05), 44), u * 3, 7)
    elif C == 1: tatsu(4, .78, 1.15, "smile", OB, FR - .25); obon(4, nose("kohi")); tati(4, True); v = sg(t, 1.30, 2.16); CK(((.20, -1.20, 1.45), (.13, .50, 1.14), 54), ((.16, -.98, 1.38), (.16, .50, 1.13), 54), v, 5)
    else:
        v = sg(t, 2.16, 4.24); suw(0, 0, k, "smile", nod=.10); kyakutachi("24"); tatsu(5, 1.35, 2.98, "smile", (V3((.13, -.56, 1.12)), V3((-.13, -.56, 1.12))), FR, turn=.3 * math.sin(t * 1.5)); tati(5, True)
        aruku(4, (1.95, -.05), (.98, -1.02), ns(v, .02, .75), "smile", OB); obon(4, nose("kohi")); CK(((1.10, -2.72, 2.20), (.10, .72, .88), 33), ((.10, -2.72, 2.00), (-.05, .78, .90), 35), ns(v, 0, 1), 14)
kiru("moga", 1.30, 2.16)
def tsukue(t, k=1.0, kurai=0.0):
    """地図を広げた、暗い部屋のつくえ。電気スタンドの灯り"""
    for L in HEYA.values(): vis(L, False)
    yoru("#1A1410", .30 * (1 - .4 * kurai)); X.light((-1.3, -.9, 2.5), (0, .0, .77), 46 * k * (1 - .62 * kurai), "#FFD9A0", .7); X.light((1.6, -1.6, 2.4), (0, 0, .8), 15 * k * (1 - .4 * kurai), "#BFD0FF", 1.2)
    if k: C = V3((.86, .55, .74)); shokki(C, "kohi"); K_ = V3((-.92, .78, .74)); maru(K_ + V3((0, 0, .02)), .11, .04, nuri_("#2E5A48", .35, coat=.4))
def s_fue(u):
    """東京の古い地図。山手線の電車が走り、店の灯りが、1 → 2,000 と広がる"""
    t = u * DUR_["fue"]; tsukue(t); q = ns(t, .12, 1.55); n = 1 + 1999 * q ** 1.7; ny = 1924 + 13 * ns(t, .1, .75); tokyo(n if q < 1 else 2100, None, t, 0, f"{int(round(ny))}年", f"約{2000:,}軒" if q >= 1 else f"{int(n):,}軒", .05 + t * .33, pop=ns(t, .70, .95)); x, y = tf(*EKI["東京"]); w = ns(t, .0, 1.5); CK(((x + .05, y - .85, 1.75), (x, y - .04, .77), 62), ((.0, -1.62, 2.66), (0, -.10, .77), 74), w, 16)
def s_sen_ng(u):
    """同じ地図の灯りが、しずかに消えて 230軒 → 店の窓に、黒い布"""
    t = u * DUR_["sen_ng"]
    if t < 2.02: q = sg(t, .10, 1.05); tsukue(t, 1, ns(t, .1, 1.3)); n = 2000 - 1770 * ns(q, 0, 1); tokyo(0, 1.02 - 1.12 * ns(q, 0, 1), t, .0, "1942年" if q >= 1 else "1937年から", "約230軒" if q >= 1 else f"{int(n):,}軒", None); w = sg(t, 0, 2.02); CK(((.0, -1.62, 2.66), (0, -.10, .77), 74), ((.0, -1.52, 2.56), (0, -.10, .77), 76), w, 16); return
    v = t - 2.02; q = ns(v, .12, .86); deru("24", "mae", ka=0); on = 1 - .96 * ns(v, .30, .95); tomoru("24", .75 * on); yoru("#0E1526", .55); michi_(-9, 9, "#4A4850", "#26282E"); tobira("24", 0); X.light((-4, -8, 7), (0, 0, 1), 420, "#8FA8E8", 3); nu = nuno_("kuronuno", "#14141A", "#0E0E12", 120, .6); H_ = 1.34 * q + .03; X.point((1.56, FY - 1.0, 1.6), 10 * on, "#FFC070", .3); W_ = [(s * 1.56, 2.20, 1.20, H_) for s in (-1, 1)] + [(0, 2.06, 1.30, min(1.34, H_ * 1.05))]
    for x, z, w, h in W_:
        hako_((x, FY - .17, z), (w + .10, .05, .05), nuri_("#3A2414"), .2); [X.cyl((x - w / 2 + w * (j + .5) / 9, FY - .165, z - h / 2), w / 9 * .62, h, nu, 20).__setattr__("scale", (1, .34, 1)) for j in range(9)]
    CK(((.9, -7.0, 1.75), (.55, FY, 1.42), 60), ((.75, -6.5, 1.70), (.55, FY, 1.42), 60), sg(v, 0, 1.15), 12)
kiru("sen_ng", 2.02)
# ================= 戦後 =================
def eki_(x, y):
    """駅。三角の屋根・大きな時計・「駅」の字"""
    w = awai("#E2D6BA", "#D2C5A4"); wd = ki_("#6A4426", "#442A14"); hako_((x, y + 1.6, 1.5), (5.2, 3.0, 3.0), w, .01); hako_((x, y + 1.5, 3.10), (5.7, 3.5, .22), nuri_("#8E4A34", .6), .3); me = bpy.data.meshes.new("sankaku"); me.from_pydata([(x - 1.5, y - .05, 3.0), (x + 1.5, y - .05, 3.0), (x, y - .05, 4.75), (x - 1.5, y + 2.5, 3.0), (x + 1.5, y + 2.5, 3.0), (x, y + 2.5, 4.75)], [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)]); me.materials.append(w); add(bpy.data.objects.new("sankaku", me)); L = math.hypot(1.5, 1.75) + .2; an = math.atan2(1.75, 1.5); [hako_((x + s * .78, y + 1.15, 3.95), (L, 2.8, .12), nuri_("#8E4A34", .6), .2, (0, s * an, 0)) for s in (-1, 1)]
    e = tokei_("eki", (x, y - .12, 3.72), .36, nuri_("#3A3028", .4)); jikoku("eki", 6.5); hako_((x, y - .10, 2.72), (2.6, .08, .46), wd, .08); moji("中央駅", (x, y - .15, 2.72), .34, em("ekiji", "#FFF2D0", 1.3)); [hako_((x + q * 1.25, y - .03, 1.05), (.95, .05, 2.1), em("ekimado", "#FFDFA0", 1.0), .02) for q in (-1, 0, 1)]; [hako_((x + q * .62, y - .08, 1.15), (.14, .14, 2.3), wd, .05) for q in (-3, -1, 1, 3)]
def s_modoru(u):
    """戦後の駅前。時計 → 街頭テレビに集まる人 → 「麻雀」のネオンが、じじっと光って、つく"""
    t = u * DUR_["modoru"]; n1 = (t > 1.30) * (1 if t > 1.52 or int(t * 30) % 3 else .25); n2 = (t > 1.62) * (1 if t > 1.86 or int(t * 30) % 3 else .25); deru("55", "mae", "kan", ten=True, ka=.5 * n2); tobira("55", 0); tomoru("55", .25 + .85 * n2); sora2("#C9788A", "#2A3466", .50); michi_(-16, 12, "#7A7268", "#55504C"); eki_(-6.6, FY - .2); [gaitou(x, FY - 1.5, 2.9) for x in (-3.4, 3.3)]
    hako_((3.15, FY - .55, 2.1), (.62, .16, 2.5), nuri_("#1E1C2A", .4), .1); [hako_((3.15 + s * .30, FY - .64, 2.1), (.035, .03, 2.45), em("neokan%d" % (n1 > .5), "#5CD0E8", 6 * n1 + .05), .4) for s in (-1, 1)]; [KG.fuchi((3.15, FY - .66, 2.72 - 1.2 * j), .36, em(f"neowa{j}{int(4 * g)}", "#FFD34A", 5 * g + .05), .018, 40, (math.pi / 2, 0, 0)) for j, g in ((0, n1), (1, n2))]; [moji(c, (3.15, FY - .68, 2.72 - 1.2 * j), .50, em(f"neoji{j}{int(4 * g)}", "#FF5A6A", 7 * g + .10)) for j, (c, g) in enumerate((("麻", n1), ("雀", n2)))]; X.point((2.9, FY - 1.6, 2.2), 55 * max(n1, n2), "#FF8A8A", .4); X.point((0, FY - 1.6, 1.8), 45 * n2, "#FFC98A", .4)
    wd = ki_("#6A4426", "#442A14"); T = V3((-2.3, FY - 1.25, 0)); [X.bou(T + V3((s * .42, 0, 0)), T + V3((s * .42, 0, 1.75)), .05, wd) for s in (-1, 1)]; hako_(T + V3((0, 0, 1.95)), (1.15, .62, .88), wd, .08); hako_(T + V3((0, -.32, 1.95)), (.90, .03, .68), nuri_("#1A1816", .4), .12); X.tama(T + V3((0, -.28, 1.95)), .42, em("gaitv", "#C9D2D4", 1.4), (.98, .2, .74)); hako_(T + V3((0, 0, 2.46)), (1.4, .9, .08), nuri_("#8E4A34", .6), .2); q = .05 * math.sin(t * 9); [hako_(T + V3((s * .17 + q * s, -.372, 1.88)), (.13, .006, .34), em("tvhito", "#3A4448", .5), .4) for s in (-1, 1)]; X.point(T + V3((0, -1.0, 1.9)), 14, "#DCE8F0", .4)
    for j, (n, x, y) in enumerate((("1978_0_ushiro", -2.75, -1.35), ("1978_7_ushiro", -2.15, -1.55), ("1978_6_ushiro", -1.55, -1.30), ("1978_2_ushiro", -3.25, -1.75))): hito_n(n, T + V3((x + 2.3, y, .02 * abs(math.sin(t * 6 + j)))), math.pi + .15 * (1.5 - j), name=f"gaiS{j}")
    X.light((-8, -11, 9), (-2, 0, 1), 760, "#FFCFB0", 4); w = ns(t, .15, 1.75); w2 = ns(t, 1.9, 3.1); CK(((-7.0, -12.2, 2.3), (-6.3, FY, 2.45), 58), ((.3 + .5 * w2, -12.4 + 2.0 * w2, 2.3), (.45 + .75 * w2, FY, 1.90), 54), w, 16)
def s_cha(u):
    """おかみさんが、お茶とおしぼりを運ぶ（店の全体） → カレーの寄り"""
    t = u * DUR_["cha"]; deru("55", ten=True); te_taku0("55"); uchikake(); k = "55"; g = lambda i: .010 * math.sin(t * 5 + i * 2); X.point((.1, -1.1, 1.9), 10, "#FFF0DC", .5)
    if t < 1.96:
        v = t / 1.96; suw(7, 1, k, "smile", ((.13, -.37, .05 + g(1)), (-.13, -.385, .035)), nod=.06, turn=.3 * v); suw(2, 2, k, "joy" if v > .5 else "n", nod=.06, turn=-.35 * ns(v, .3, .7)); suw(6, 3, k, "smile", nod=.08, turn=-.2); suw(0, 0, k, "smile", nod=.10); kyakutachi("55"); tatsu(5, 1.45, 3.0, "smile", (V3((.13, -.56, 1.08)), V3((-.13, -.56, 1.08))), FR, turn=.3 * math.sin(t * 2)); tati(5, True); aruku(4, (1.95, -.10), (.98, -1.02), ns(v, .0, .85), "smile", OB); obon(4, nose("ocha")); yuge_(V3((-2.02, .20, 1.0)), t, 2, .45); CK(((-1.10, -2.72, 2.20), (-.10, .72, .88), 33), ((-.10, -2.72, 2.00), (-.05, .78, .90), 35), ns(v, 0, 1), 14); return
    v = (t - 1.96) / 1.26; wk = ki_("#9A6A3C", "#6A431F"); S_ = V3((.60, -.30, 0)); q = ns(v, 0, .45)
    suw(2, 2, k, "joy", ((.16, -.40, .05), (-.13, -.385, .035)), nod=.04, turn=-.20); suw(7, 1, k, "wow" if v < .55 else "joy", nod=.06, turn=-.15); tatsu(4, 1.52, .02, "smile", (V3((.10, -.64, .93)), V3((-.13, -.62, .96))), FR - 1.05, nod=.12); tati(4, True); W_ = V3((.98, -.42, 0)); hako_(W_ + V3((0, 0, .66)), (.42, .40, .03), wk, .1); X.bou(W_ + V3((0, 0, .65)), W_, .03, wk); maru(W_ + V3((0, 0, .02)), .16, .04, wk); C = W_ + V3((-.02, -.02, .677)); kare(C + V3((0, 0, .12 * (1 - q))), 1.35); yuge_(C + V3((0, .03, .06)), t, 2, .16); shokki(W_ + V3((.16, .12, .677)), "yunomi", 0)
    CK(((.50, -2.45, 1.85), (.66, -.02, .96), 46), ((.60, -2.20, 1.70), (.74, -.06, .94), 47), v, 7)
kiru("cha", 1.96)
def s_menba(u):
    """席が1つ空いている → 店の人が来て、すとんと座る → 4人になって、打ち始める"""
    t = u * DUR_["menba"]; deru("55", ten=True); te_taku0("55"); k = "55"; X.point((.1, -1.1, 1.9), 10, "#FFF0DC", .5); A = t < 1.72; uchikake() if not A else None; T_ = lambda a, b: ns(t, a, b); kyakutachi("55", ((1, 1),)); ge = .25 * (A and 1)
    f = ("worry" if t < 1.05 else "wow") if A else "joy" if t > 1.95 else "wow"; suw(0, 1, k, f, nod=.03, turn=(-.30 * (1 - T_(.9, 1.2)) + .1) if A else .0); suw(2, 2, k, f, nod=.03, turn=-.55 * T_(.8, 1.2) if A else -.35 * (1 - T_(2.6, 3.0))); tatsu(4, .30, 1.85, "smile", OB, FR + .1); tati(4, True); obon(4, nose("ocha"))
    if A: isu_((0, 0, 0), 3, k, 0); suw(7, 0, k, "n", nod=.02, turn=-.5 * T_(.7, 1.1)) if False else None; aruku(5, (-1.05, 2.05), (-1.12, .55), T_(.45, 1.62), "joy", (V3((.25, -.72, 1.42 + .02 * math.sin(t * 12))), L0)); CK(((.55, -2.70, 1.95), (-.08, .30, .95), 38), ((.35, -2.60, 1.88), (-.12, .32, .97), 39), t / 1.72, 9); return
    v = t - 1.72; h = .16 * (1 - sg(v, 0, .16) ** 2) + .025 * abs(math.sin(math.pi * sg(v, .16, .34))) * (v > .16); g = .02 * math.sin(t * 11); up = T_(2.45, 2.7); suw(5, 3, k, "joy", ((.13 + .10 * up, -.385 - .16 * up, .035 + .50 * up + g * up), (-.13, -.385, .035)), nod=.02); RT(5).location.z += h; suw(6, 0, k, "smile", nod=.08) if False else None; CK(((-1.55, -1.85, 1.75), (.22, .12, .98), 40), ((-1.30, -1.45, 1.62), (.36, .10, 1.00), 43), ns(v, 0, 2.1), 7)
kiru("menba", 1.72)
MAZE = None
def maze(t):
    """混ぜる牌。同じ中心の輪ごとに、ゆっくり行き来する（となりの牌に、重ならない）"""
    global MAZE
    if MAZE is None: rd = random.Random(9); MAZE = [(j, i, n, rd.uniform(0, 6), rd.randrange(34), rd.random() < .5) for j, n in enumerate((3, 9, 15, 21, 27, 33, 28)) for i in range(n)][:136]
    return [((.030 + .0475 * j), i / n * math.tau + .55 * math.sin(t * (1.9 + .25 * j) + j * 1.7), a + 1.1 * math.sin(t * 2.3 + a), c, f) for j, i, n, a, c, f in MAZE]
def s_te_ng(u):
    """混ぜる（真上ぎみ） → 17枚の列を、持ち上げて積む → 時計の針がぐるぐる・お店の人が、あくび"""
    t = u * DUR_["te_ng"]; deru("55", ten=True, ji_=7.3 if False else None) if False else omise("55", True, 1.0, 7.0 + (2.8 * sg(t, 2.1, 3.2))); k = "55"; wk = ki_("#8A5E38", "#5E3C1E"); te_taku((0, 0, 0), wk, yama=False); X.point((.1, -.9, 1.9), 9, "#FFF0DC", .5); vis([o for o in HEYA["55"] if o.type != "LIGHT" and abs(o.location.x) < .02 and abs(o.location.y) < .02 and o.location.z > 1.9], False)
    if t < 1.60:
        for j, (r, a, b, c, f) in enumerate(maze(t)): hai(f"mz{j}", SK.C34[c], (r * math.cos(a), r * math.sin(a), T0_ + TTm / 2 + .0005), (math.pi if f else 0, 0, b))
        for s, i in ((1, 7), (2, 2), (3, 6)): a = t * 6.2 + s * 1.6; suw(i, s, k, ("n", "worry", "worry", "n")[s], ((.11 + .035 * math.cos(a), -.27 + .03 * math.sin(a), .062), (-.11 + .035 * math.cos(a + 2), -.27 + .03 * math.sin(a + 2), .062)), lean=.16, yoru=.10 if s else .02, nod=.14, turn=.08 * math.sin(t * 2.4 + s * 2))
        CK(((.10, -1.05, 2.45), (.0, .09, .78), 44), ((-.05, -.95, 2.30), (.0, .09, .78), 46), t / 1.6, 12); return
    if t < 2.12:
        v = (t - 1.6) / .52; q = ns(v, .02, .9); z = lerp_(0, TTm, ease(min(1, q * 2.2))) + .020 * math.sin(math.pi * q); y1 = .285; y = lerp_(y1 - .055, y1, ease(sg(q, .15, .90)))
        for i in range(17): hai(f"st{i}", "z5", ((i - 8) * TWm * 1.01, y1, T0_ + TTm / 2)); hai(f"ue{i}", "z5", ((i - 8) * TWm * 1.01, y, T0_ + TTm / 2 + z))
        for s, n in ((0, 17), (1, 17), (3, 17)): yama_(s, 17, {0: 15, 1: 9, 3: 13}[s])
        e_ = 8.5 * TWm + .020; suw(2, 2, k, "n", ((e_, -y - .012, TTm + z + .012), (-e_, -y - .012, TTm + z + .012)), lean=.24, yoru=.12, nod=.20); suw(7, 1, k, "n", nod=.14); suw(6, 3, k, "n", nod=.14); CK(((.28, -1.25, 1.42), (.0, .22, .88), 50), ((.16, -1.10, 1.38), (.0, .24, .88), 51), v, 8); return
    v = (t - 2.12) / 1.10; [yama_(s, 17, 17) for s in range(4)]; a = ns(v, .12, .40); tatsu(4, .98, 2.28, "wow" if v > .12 else "n", (R0.lerp(V3((.055, -.60, 1.155)), a), V3((-.10, -.58, .95))), FR + .10, nod=-.20 * a, turn=.0); tati(4, True); tokei = None; CK(((.10, -.75, 1.62), (1.12, 2.6, 1.42), 46), ((.15, -.50, 1.60), (1.14, 2.6, 1.44), 47), v, 12)
kiru("te_ng", 1.60, 2.12)
# ================= 1970年代 =================
def s_jidou(u):
    """「1977年 新発売」のトラックが着く → 店の卓のみぞから、山がいっせいにせり上がる → 4人がばんざい"""
    t = u * DUR_["jidou"]
    if t < 2.24:
        deru("78", "mae", ten=True, ka=.5); tobira("78", 0); tomoru("78", 1); hako_((0, FY - .02, FH + .55), (4.3, .22, .95), nuri_("#241C2E", .4), .06); moji("麻雀荘", (0, FY - .15, FH + .55), .62, em("neo78k", "#FF5A4A", 5)); [X.tama((-2.0 + .4 * q_, FY - .14, FH + .55 + s_ * .46), .045, em("den78a", "#FFD34A", 7)) for q_ in range(11) for s_ in (-1, 1)]; sora2("#5A4A86", "#161C40", .55); michi_(-14, 14, "#6A6068", "#33343C"); q = 1 - (1 - sg(t, 0, 1.25)) ** 2.4; x = -6.4 + 6.6 * q; b = .02 * math.sin(t * 40) * (1 - sg(t, .9, 1.3)); torakku((x, FY - 2.6, b)); X.point((x - .6, FY - 4.6, 2.3), 70, "#FFD9B0", .7); X.point((0, FY - 1.3, 2.9), 45, "#FF7A5A", .4)
        h = ns(t, 1.30, 1.55); g = .03 * math.sin(t * 12); tatsu(6, -1.75, FY - 3.95, "joy", (FURU(1, t * 9).lerp(R0, 1 - h), L0), FR - .10, hop=.05 * abs(math.sin(math.pi * sg(t, 1.35, 1.6)))) if t > 1.28 else None; tati(6, True); hako_((3.35, FY - .55, 2.1), (.66, .16, 2.6), nuri_("#1E1C2A", .4), .1); [moji(c, (3.35, FY - .66, 2.72 - 1.2 * j), .54, em("neo78j", "#FF5A6A", 7)) for j, c in enumerate("麻雀")]; X.light((-6, -12, 8), (0, FY, 1), 520, "#BFC8FF", 4); CK(((-1.6, -13.0, 2.3), (-.3, FY - 2.0, 1.75), 56), ((-.1, -12.3, 2.1), (.25, FY - 2.0, 1.75), 56), ns(t, 0, 2.2), 16); return
    v = t - 2.24; deru("78", ten=True); up = [1 - ns(v, .55 + .03 * i, 1.28 + .03 * i) for i in range(4)]; taku_(sage=up, furui=True); mokume("kt_body#B98A52", "#A8743E", "#6E431F"); q = ns(v, .12, .50); dk = X.mat("kuti", "#0B0A09", .9); n = ns(v, 1.15, 1.45); g = lambda i: .02 * math.sin(t * 9 + i); X.point((.1, -.9, 1.9), 9, "#FFE2BC", .5)
    for s in range(4): o = X.box(seki(s, 0, -.262, .0052), (17 * TWm + .012, .046, .004), dk, (0, 0, s * math.pi / 2), 0); o.name = f"kuti{s}"; o.scale = (1, max(.001, q), 1)
    for i, s in ((1, 1), (2, 2), (3, 3)): a0 = ((.13, -.44, .02), (-.13, -.44, .02)); a1 = ((.28 + g(i), -.56, .58), (-.28 - g(i), -.56, .58)); suw(i, s, "78", "n" if v < .55 else "wow" if v < 1.5 else "joy", tuple(tuple(lerp_(a, b, n) for a, b in zip(p, r)) for p, r in zip(a0, a1)), lean=.14 - .10 * n, yoru=.04, nod=.16 * q * (1 - n), turn=(0, .08, 0, -.08)[s])
    tatsu(5, .62, 1.30, "wow" if v > .6 else "n", (V3((.05, -.60, 1.14)) if v < 1.2 else V3((.25, -.72, 1.40 + g(5))), L0), FR - .2); tati(5, True); kyakutachi("78", ((1, 1), (1, 3)))
    if v < 1.45: CK(((.34, -1.30, 1.06), (.0, .04, .84), 45), ((.22, -1.22, 1.10), (.0, .05, .84), 45), v / 1.45, 9)
    else: CK(((.70, -2.45, 1.80), (.0, .22, 1.00), 47), ((.30, -2.30, 1.70), (.0, .25, 1.02), 48), ns(v, 1.45, 3.3), 9)
kiru("jidou", 2.24, 2.24 + 1.45)
def s_peak(u):
    """海の上を、九州から北へ飛ぶ。看板が、日本じゅうに立つ → 引いて全体 → 東京の山へ寄る"""
    t = u * DUR_["peak"]
    for L in HEYA.values(): vis(L, False)
    sora2("#CDE8F2", "#6FB4DC", .85); q = sg(t, .0, 1.85); nihon78(q * 1.08, t); X.light((-9, -12, 16), (0, 0, 0), 3600, "#FFF0D8", 5); X.light((10, -6, 12), (0, 0, 0), 1300, "#DCE8FF", 5); n = int(36173 * ns(t, .15, 1.62)); w = ns(t, .05, 1.70); w2 = ns(t, 2.35, 4.6); pp = ns(t, 1.05, 1.35)
    tatefuda("1978年", (3.6, -3.55, 0), .86, "#FFFFFF", "#2A4A6A", .5, k=pp); tatefuda(f"{36173 if t > 1.62 else n:,}軒", (2.55, -5.85, 0), 1.36, "#FFE27A", "#8E2420", .6, k=pp)
    A = (V3((-7.4, -12.5, 4.6)), V3((-4.4, -3.9, .1)), 52); B_ = (V3((.3, -15.5, 25.5)), V3((.25, -.55, 0)), 82); C = (V3((2.2, -11.5, 12.5)), V3((2.3, -2.5, .3)), 66); m = lambda P, Q, k: (P[0].lerp(Q[0], k), P[1].lerp(Q[1], k), lerp_(P[2], Q[2], k)); P = m(A, B_, w) if t < 2.35 else m(B_, C, w2); cam_(*P, 30)
def kemuri_(k=1.0, t=0.0):
    """天井の下の、うすい煙（平たい層を重ねるだけ。顔と牌は、かくさない）"""
    m = X.mat("usukemu", "#E9E6DE", 1.0, .12); nt, bs = nd(m)
    if "kn" not in nt.nodes: n = nt.nodes.new("ShaderNodeTexNoise"); n.name = "kn"; n.inputs["Scale"].default_value = 1.1; n.inputs["Detail"].default_value = 4; g = nt.nodes.new("ShaderNodeNewGeometry"); a = nt.nodes.new("ShaderNodeVectorMath"); a.name = "ka"; r = nt.nodes.new("ShaderNodeMapRange"); r.name = "kr"; r.inputs[1].default_value = .30; r.inputs[2].default_value = .78; nt.links.new(g.outputs["Position"], a.inputs[0]); nt.links.new(a.outputs[0], n.inputs["Vector"]); nt.links.new(n.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], bs.inputs["Alpha"])
    nt.nodes["ka"].inputs[1].default_value = (-t * .35, 0, t * .05); nt.nodes["kr"].inputs[4].default_value = .34 * k
    for j in range(7): me = bpy.data.meshes.new("kemu"); z = 1.78 + .10 * j; me.from_pydata([(-2.44, -1.6, z), (2.44, -1.6, z), (2.44, 3.18, z), (-2.44, 3.18, z)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = add(bpy.data.objects.new("kemu", me)); o.visible_shadow = False
def s_kemuri_ng(u):
    """1970年代の店の全体。天井の下に、うすい煙。おかみさんが、うちわであおぐ"""
    t = u * DUR_["kemuri_ng"]; deru("78", ten=True); taku_(furui=True, sage=[0] * 4); mokume("kt_body#B98A52", "#A8743E", "#6E431F"); kemuri_(1.0, t); kyakutachi("78"); X.point((.1, -1.2, 1.6), 12, "#FFE2BC", .5); g = lambda i: .010 * math.sin(t * 5 + i * 2)
    for i, s, f in ((0, 0, "n"), (1, 1, "worry"), (2, 2, "worry"), (3, 3, "worry")): suw(i, s, "78", f, ((.13, -.385, .035 + g(i)), (-.13, -.385, .035)), nod=(.05, .04, -.16, .04)[i], turn=(.0, .12, .0, -.12)[i] * math.sin(t * 3 + i))
    a = .30 * math.sin(t * 11); tatsu(5, -.62, 1.02, "worry", (V3((.20 + .05 * a, -.70, 1.34)), L0), FR + .15, nod=-.10); tati(5, True); motsu(5, lambda: (X.tama((0, 0, .12), .085, nuri_("#F2E6C6", .8), (1, .06, 1)), X.tama((0, .004, .12), .050, nuri_("#3E8FD0", .8), (1, .07, 1)), X.bou((0, 0, .05), (0, 0, -.05), .008, ki_("#C9A25E", "#A37A48"))), "R", (0, .02, .03), 1.15, (0, a, 0))
    CK(((.95, -2.72, 1.72), (.05, .70, 1.10), 34), ((.25, -2.62, 1.60), (.0, .72, 1.12), 36), ns(u, 0, 1), 14)
def s_heru_ng(u):
    """宇宙から見た、夜の日本。灯りが減っていく → 6つの看板のうち、5つが消える"""
    t = u * DUR_["heru_ng"]
    for L in HEYA.values(): vis(L, False)
    if t < 3.28:
        q = ns(t, .15, 1.42); yoru("#05070F", .5); yoru_nihon(362 - 298 * q + 8 * (1 - q), t); X.light((-10, 8, 12), (0, 0, 0), 1500, "#9FC0FF", 5); X.light((8, -12, 10), (0, 0, 0), 700, "#6F8FD8", 5); n = int(round(36173 + (6351 - 36173) * q)); tatefuda("2025年末" if q >= 1 else "1978年から", (1.55, -1.62, -.02), .46, "#FFFFFF", "#26406A", .8, tilt=-.95); tatefuda(f"{n:,}軒", (.95, -2.85, -.08), .84, "#FFC24A", "#14203C", 1.6, tilt=-.95); w = sg(t, 0, 3.28); rd = random.Random(6); cam_((lerp_(-.5, .3, w), lerp_(-9.6, -8.8, w), lerp_(13.6, 12.8, w)), (.12, .10, -.1), 66, 40); return
    v = t - 3.28; yoru("#10162A", .55); hako_((0, .35, 1.6), (8, .3, 5), awai("#3A3444", "#332E3C"), .001); [hako_((0, .19, .2 * j), (8, .012, .012), nuri_("#26222E", .9), 0) for j in range(22)]; KS_ = 3
    for j in range(6):
        on = 1.0 if j == KS_ else 1 - ns(v, .14 + .15 * (j if j < KS_ else j - 1), .24 + .15 * (j if j < KS_ else j - 1)); x = (j % 3 - 1) * .98; z = 2.42 - 1.36 * (j // 3); c = KBC[j % 5] if on > .5 else "#4A4854"; wi = 1 if j != KS_ or not (1.45 < v < 1.55) else .2; hako_((x, .0, z), (.80, .20, 1.18), nuri_("#22202C", .5), .08); hako_((x, -.105, z), (.70, .02, 1.08), em(f"kb25{j}{int(on * 4)}{int(wi * 4)}", KBC[j % 5], (.9 * on * wi) + .004) if on > .05 else nuri_("#3A3844", .7), .06); [moji(ch, (x, -.125, z + .25 - .50 * q), .44, em(f"kj25{int(on * 4)}{int(wi * 4)}", "#FFFFFF", 1.8 * on * wi + .01) if on > .05 else nuri_("#5A5866", .7)) for q, ch in enumerate("麻雀")]; X.bou((x, .1, z + .6), (x, .25, z + .72), .02, nuri_("#15141A"))
        if on > .05: X.point((x, -.7, z), 9 * on * wi, KBC[j % 5], .3)
    X.light((-3, -6, 5), (0, 0, 1.7), 150, "#8FA8E8", 3); CK(((-.5, -6.4, 1.85), (0, 0, 1.62), 72), ((.1, -5.9, 1.80), (0, 0, 1.62), 72), sg(v, 0, 2.1), 14)
kiru("heru_ng", 3.28)
# ================= 2020年 =================
def kinen_fuda(u=0.0):
    """「2020年4月から 店内 禁煙」の札"""
    P = V3((-1.15, 3.10, 1.28)); hako_(P + V3((0, 0, .30 * u)), (.86, .03, .80), nuri_("#FFFFFF", .5), .05); z = .30 * u; moji("2020年4月から", P + V3((0, -.02, .28 + z)), .100, nuri_("#2A2E32", .6)); KG.fuchi(P + V3((0, -.03, .0 + z)), .17, nuri_("#D8322B", .5), .024, 48, (math.pi / 2, 0, 0)); hako_(P + V3((0, -.03, z)), (.33, .016, .045), nuri_("#D8322B", .5), .1, (0, math.pi / 4, 0)); hako_(P + V3((-.01, -.024, z)), (.20, .01, .035), nuri_("#3A3E44", .6), .2); moji("店内 禁煙", P + V3((0, -.02, -.285 + z)), .135, nuri_("#D8322B", .6))
def s_kinen(u):
    """「2020年4月から 禁煙」の札をかける店の人 → 明るい店の全体 → ドリンクバー"""
    t = u * DUR_["kinen"]; deru("20", ten=True); C = sum(t >= x for x in (1.58, 2.72)); g = lambda i: .010 * math.sin(t * 5 + i * 2)
    if C == 0:
        v = t / 1.58; q = ns(v, .0, .35); kinen_fuda(1 - q)
        tatsu(5, -.50, 2.62, "smile", (V3((.20, -.66, 1.18)), L0), FR + .55, turn=.2); tati(5, True); CK(((-.75, .35, 1.42), (-.98, 3.1, 1.22), 50), ((-.90, .70, 1.40), (-1.00, 3.1, 1.22), 50), v, 10); return
    kinen_fuda()
    if C == 1:
        v = (t - 1.58) / 1.14; taku_(led=(25000,) * 4); [suw(i, i, "20", "smile" if i % 2 else "joy", nod=.06, turn=.15 * math.sin(t * 2 + i * 2)) for i in range(4)]; kyakutachi("20"); tatsu(5, 2.0, 2.95, "smile", (V3((.13, -.56, 1.12)), V3((-.13, -.56, 1.12))), FR); tati(5, True); aruku(4, (1.75, -.10), (.98, -1.02), ns(v, 0, .9), "smile", OB); obon(4, nose("juice")); CK(((-1.05, -2.72, 2.20), (-.05, .75, .88), 33), ((.15, -2.72, 2.00), (.0, .80, .90), 35), ns(v, 0, 1), 14); return
    v = (t - 2.72) / 1.48; B = V3((.10, 2.55, .965)); q = sg(v, .15, .75); a = ns(v, .0, .15); tatsu(6, .28, 2.08, "joy" if v > .7 else "smile", (V3((.10, -.56, 1.02)), L0), FR + math.pi - 1.0, turn=.35); tati(6, True); w = add(bpy.data.objects.new("nomi", None)); w.location = V3((.10, 2.66, .985)); X.cyl((0, 0, .055), .036, .11, KG.glass("gura2", "#EAF6F4", .8, .05), 32).parent = w; c = X.cyl((0, 0, .05), .031, .095, nuri_("#D8632E", .15), 32); c.parent = w; c.scale = (1, 1, max(.02, q)); c.location.z = .003 + .0475 * q; 0 < q < 1 and X.bou((.10, 2.66, 1.18), (.10, 2.66, 1.00), .006, nuri_("#D8632E", .15))
    tatsu(4, .98, 2.20, "smile", (V3((.16, -.62, 1.10)), V3((-.10, -.58, 1.00))), FR + .18, turn=.25); tati(4, True); motsu(4, lambda: (hako_((0, 0, 0), (.20, .012, .14), nuri_("#22262A", .3), .1), hako_((0, .008, 0), (.18, .002, .12), em("tabu", "#BFE8F4", 1.0), .05)), "L", (.03, .05, .06), 1.0, (-.4, 0, 0)); CK(((-.55, .10, 1.62), (.48, 2.5, 1.18), 44), ((-.30, .35, 1.55), (.50, 2.5, 1.18), 45), ns(v, 0, 1), 9)
kiru("kinen", 1.58, 2.72)
# ---- スコア計算 → スマホ ----
NY, NZ = -1.40, .345; NH = NZ + .655
def tsukue4(kami=True):
    """4人が囲む、低い丸テーブル。紙のスコア表・電卓"""
    wd = ki_("#D2AC78", "#B08A58"); X.cyl((0, NY + .02, NZ - .02), .80, .045, wd, 96, .01).scale = (1, .44, 1); X.cyl((0, NY + .02, NZ / 2 - .02), .05, NZ - .04, nuri_("#3A4044", .4), 32); X.cyl((0, NY + .02, .015), .28, .03, nuri_("#3A4044", .4), 48, .008)
    if kami: kami4((0, NY + .02, NZ + .003), 1.10)
XS4 = (-.78, -.27, .27, .78)
def s_nokoru(u):
    """今の店。4人が、紙のスコア表を囲んで困っている（間をあけて、顔が重ならない）。うしろで、店の人が指を折る"""
    t = u * DUR_["nokoru"]; deru("20", ten=True, ka=.62); zen_taku((0, .55, 0), 0, "#F0EEE8", "#2A7F78"); tsukue4(); X.light((-1.2, -3.2, 2.2), (0, -1.2, .8), 26, "#FFF0DC", 1.0)
    for i, x in enumerate(XS4):
        w = .010 * math.sin(t * 13 + i); kaku = i in (0, 2); y = NY + (.34 if i in (1, 2) else .16); th = -x * .38; q = ns(t, 1.2, 1.7); R = V3((.055 + w, -.575, NH + .085 + .004 * math.sin(t * 17 + i))) if kaku else V3((.09, -.63 + .01 * q, NH + .36)) if i == 1 else V3((.12, -.60, NH + .07)); tatsu(i, x, y, "worry", (R, V3((-.13, -.62, NH + .06)) if i != 3 else V3((-.06, -.64, NH + .33))), FR - th, nod=.14 + .04 * math.sin(t * 3 + i), turn=(.06, .08, -.08, -.06)[i]); tati(i, True)
        if kaku: motsu(i, enpitsu, "R", (.0, .036, -.010), 1.15, (-.62, .18, 0))
    t < 1.72 and CK(((-.22, -4.0, 2.02), (0, -1.14, .60), 58), ((.02, -3.84, 1.96), (0, -1.15, .59), 58), t / 1.72, 5); t >= 1.72 and CK(((.16, -2.75, 1.98), (0, -1.16, .74), 62), ((.05, -2.55, 1.90), (0, -1.16, .74), 62), sg(t, 1.72, 2.74), 5)
DJ = (.10, .62, .86); DJW = .44; DJY = .438      # 紙が起き上がる・こちらを向いて止まる・スマホに変わる（秒）
kiru("nokoru", 1.72)
def s_deji(u):
    """紙が、机から起き上がって、こちらを向いて止まる → その場でスマホに変わる（1回だけ、ふちを軸に回る）。4人は左右へよける"""
    t = u * DUR_["deji"]; deru("20", ten=True, ka=.50); zen_taku((0, .55, 0), 0, "#F0EEE8", "#2A7F78"); tsukue4(False); X.light((-1.2, -3.2, 2.2), (0, -1.2, .8), 24, "#FFF0DC", 1.0); CK(((.12, -3.72, 1.92), (0, -1.16, .58), 58), ((.06, -3.64, 1.90), (0, -1.16, .60), 58), ease(u), 3.2); bpy.context.view_layer.update(); M = cam.matrix_world; k = cam.data.lens / 36; d = 1.72; w = DJW * d / k; m = M @ Matrix.Translation((0, (.5 - DJY) * (16 / 9) * d / k, -d)) @ Matrix.Rotation(math.radians(-90), 4, "X"); P1 = m.translation
    q = ns(t, DJ[0], DJ[1]); kw = t >= DJ[2] + .10; kai = math.pi * ns(t, DJ[2] - .02, DJ[2] + .24)
    if not kw:
        P0 = V3((0, NY + .02, NZ + .006)); R0_ = Matrix.Rotation(-math.pi / 2, 3, "X"); R = R0_.to_quaternion().slerp(m.to_3x3().normalized().to_quaternion(), q).to_matrix() @ Matrix.Rotation(kai, 3, "Z"); e = add(bpy.data.objects.new("dgk", None)); e.location = P0.lerp(P1, q) + V3((0, -.10 * math.sin(math.pi * q), .06 * math.sin(math.pi * q))); e.rotation_euler = R.to_euler(); o = add(bpy.data.objects.new("dgp", me_)); o.parent = e; o.rotation_euler = (math.pi / 2, 0, 0); o.scale = (1.1 + .75 * q,) * 3; me_.materials[0].use_backface_culling = False
    else: SMH_ALL.clear(); e = add(bpy.data.objects.new("dgs", None)); e.location = P1; e.rotation_euler = (m.to_3x3().normalized() @ Matrix.Rotation(kai - math.pi, 3, "Z")).to_euler(); sumaho("dgsp", e, (0, 0, 0), w * lerp_(.80, 1, ns(t, DJ[2] + .10, DJ[2] + .30)), (0, 0, 0), "rank")
    y_ = ns(t, .15, .9); hi = ns(t, 1.0, 1.5); a = t * 4.8
    for i, x in enumerate(XS4):
        s = -1 if i < 2 else 1; x1 = (-.90, -.52, .52, .90)[i]; y = NY + (.34 if i in (1, 2) else .16); y1 = NY + (.62 if i in (1, 2) else .20); H0 = (V3((.10, -.59, NH + .07)), V3((-.13, -.62, NH + .06))); H1 = (FURU(1, a + i), H0[1]) if i >= 2 else (H0[0], FURU(-1, a + i)); tatsu(i, lerp_(x, x1, y_), lerp_(y, y1, y_), "worry" if t < .35 else "wow" if t < 1.2 else ("smile", "joy", "joy", "smile")[i], tuple(p.lerp(c, hi) for p, c in zip(H0, H1)), FR + x * .38, nod=.10 * (1 - y_), turn=-.22 * s * y_ * (1 - hi * .5)); tati(i, True)
    if kw: bpy.context.view_layer.update(); from bpy_extras.object_utils import world_to_camera_view as wc; o, w_, h_, yy = SMH_ALL[-1]; Q = [wc(sc, cam, o.matrix_world @ V3((x_ * w_ / 2, yy, z_ * h_ / 2))) for x_, z_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; DG["q"] = [[round(p.x, 5), round(1 - p.y, 5)] for p in Q]; DG["n"] = round((o.matrix_world.to_3x3() @ V3((0, -1, 0))).normalized().dot((M.translation - o.matrix_world.translation).normalized()), 4)
def s_ap_end(u):
    """締め（全動画で同じ形）: 今の店で、4人が卓を囲んで手をふる"""
    t = u * DUR_["ap_end"]; deru("20", ten=True, ka=.9); C = V3((0, -1.16, 0)); T_ = .56; taku00(led=(31200, 24300, 18500, 26000), C=C, top=T_, te=True); a = t * 4.8; F = lambda s, p: FURU(s, a + p); narabu4(((F(1, 0), L0), (F(1, 1), F(-1, 0)), (F(1, 2), F(-1, 1)), (R0, F(-1, 2))), u=u); [tati(i, True) for i in range(4)]; CK(((.0, -5.3, 1.95), (0, -.70, 1.08), 78), ((.0, -4.95, 1.90), (0, -.70, 1.08), 80), ease(u), 8)
# ================= 2026年の教室 =================
TE14_ = ("m2", "m3", "m4", "p4", "p5", "p6", "s2", "s3", "s4", "s7", "s8", "s9", "z7", "z7")
def s_ima(u):
    """黒板の前の先生 → 教室の全体 → 子どもがアガる"""
    t = u * DUR_["ima"]; C = sum(t >= x for x in (1.34, 3.36)); deru("26", ten=True); g = lambda i: .010 * math.sin(t * 5 + i * 2); SB = lambda: motsu(4, lambda: X.bou((0, 0, -.06), (0, 0, .36), .007, ki_("#C9A25E", "#A37A48"), .004), "R", (0, .02, .02), 1.0, (-.35, .30, 0))
    if C == 0: v = t / 1.34; h = V3((.27, -.60, 1.34 + .03 * math.sin(t * 7))); tatsu(4, .28, 2.55, "smile" if v > .3 else "joy", (h, L0), FR - .25, turn=-.15); tati(4, True); SB(); [hito_n(n, (x, 1.20 + .0, .0), math.pi + a, .82, f"se{x}") for n, x, a in (("kodomo_3_ushiro", -1.25, .1), ("kodomo_6_ushiro", -.45, -.05), ("kodomo_1_ushiro", .45, -.15))]; CK(((-.15, -1.9, 1.72), (-.55, 3.0, 1.52), 41), ((-.30, -1.3, 1.68), (-.55, 3.0, 1.52), 42), ns(v, 0, 1), 14); return
    _, B_ = taku_(led=(25000,) * 4); C == 2 and [bpy.data.objects.remove(o, do_unlink=True) for y_ in ("yama2", "yama3") for o in list(B_[y_].children_recursive)]; C == 2 and [hai(f"kw{s}{j}", ("z1", "m9", "p1", "z4", "s9", "z2", "p9", "m1")[(s * 3 + j * 5) % 8], seki(s, (j - 2.5) * TWm * 1.02, -.155, TTm / 2), (0, 0, s * math.pi / 2)) for s in range(4) for j in range(6)]; ag = ns(t, 3.62, 3.82); up = ns(t, 3.85, 4.05); gu = .02 * math.sin(t * 11); jo = t > 3.8
    kid(0, 2, "n" if t < 3.55 else "wow" if t < 3.8 else "joy", ((.13 + .12 * up, -.385 - .12 * up, .035 + .46 * up + gu * up), (-.13 - .12 * up, -.385 - .12 * up, .035 + .46 * up - gu * up)), nod=.06, turn=.06 * math.sin(t * 2)); RT(0).location.z += .05 * abs(math.sin(math.pi * 2.5 * sg(t, 4.0, 4.9))); kid(1, 1, "smile" if not jo else "wow", ((.13, -.385, .035 + g(1)), (-.13, -.385, .035)), nod=.06, turn=.10 - .2 * jo); kid(3, 3, "smile" if not jo else "joy", ((.13, -.385, .035 - g(1)), (-.13, -.385, .035)), nod=.06, turn=-.10 + .2 * jo)
    [hai(f"ag{j}", c, V3((0, 0, T0_)) + Rz(2) @ V3(((j - 6.5) * TWm * 1.02, -.335 + .03 * ag, lerp_(TLm / 2, TTm / 2, ag))), (math.pi / 2 * (1 - ag), 0, math.pi)) for j, c in enumerate(TE14_)]; [hai(f"tk{s}{j}", "z5", seki(s, (j - 6) * TWm * 1.02, -.335, TLm / 2), (math.pi / 2, 0, s * math.pi / 2)) for s in (1, 3) for j in range(13)]; a = ns(t, 2.2, 2.6); tatsu(4, -.55, 1.42, "smile" if not jo else "joy", (V3((.22, -.60, 1.12)).lerp(V3((.34, -.52, 1.36 + gu)), a), L0), FR + .12, nod=.10); tati(4, True); X.point((.1, -1.2, 2.0), 9, "#FFF6E4", .5)
    if C == 1: v = sg(t, 1.34, 3.36); suw(2, 0, "26", "smile", nod=.08); kyakutachi("26"); tatsu(5, 1.10, -.98, "smile", OB, FR + .9); tati(5, True); obon(5, nose("juice")); CK(((1.05, -2.72, 2.20), (.05, .72, .88), 33), ((.05, -2.70, 1.98), (-.05, .78, .92), 35), ns(v, 0, 1), 14)
    else: v = sg(t, 3.36, 5.12); CK(((.26, -.95, 1.66), (.0, .40, .94), 40), ((.06, -.50, 1.56), (.0, .40, .90), 39), ns(v, 0, 1), 7)
kiru("ima", 1.34, 3.36)
BAS = {"ie": ("hensen", "op", "matome"), "1924": ("hajime", "moga", "fue", "sen_ng"), "1978": ("modoru", "cha", "menba", "te_ng", "jidou", "peak", "kemuri_ng", "heru_ng"), "ima": ("kinen", "nokoru", "deji", "ap_end"), "kodomo": ("ima",)}
KAKUSU = [o for o in IE_O if o.type not in ("LIGHT", "CAMERA")]      # 共通の部品が建てた、別の動画の家（電気のかさなどが、写りこむ）
BA.update({k: (lambda f: lambda u: (f(u), vis(KAKUSU, False))[0])(globals()["s_" + k]) for k in BAS[JC]})
EXPO_J = dict(hensen=.35, op=.35, matome=.55, hajime=.45, moga=.55, fue=.35, sen_ng=.45, modoru=.35, cha=.60, menba=.60, te_ng=.55, jidou=.50, peak=.0, kemuri_ng=.55, heru_ng=.35, kinen=-.10, nokoru=.15, deji=.05, ap_end=.0, ima=-.08); SAGE_J = {}
if arg("--sagasu", ""):      # 画面の中の1点に写っている物の名前を出す（確かめ用）: --sagasu 場面@.3:.8:.2
    k_, x_, y_ = arg("--sagasu", "").split(":"); nm_, uu = k_.split("@"); BA[nm_](float(uu)); bpy.context.view_layer.update(); f_ = cam.data.view_frame(scene=sc); q_ = f_[2].lerp(f_[1], 1 - float(y_)).lerp(f_[3].lerp(f_[0], 1 - float(y_)), float(x_)); d_ = (cam.matrix_world @ q_ - cam.matrix_world.translation).normalized(); print("SAGASU", sc.ray_cast(bpy.context.evaluated_depsgraph_get(), cam.matrix_world.translation, d_)[3:5]); sys.exit(0)

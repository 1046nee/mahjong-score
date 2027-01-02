# -*- coding: utf-8 -*-
"""「全自動卓の、50年」の、部屋と人の場面（te・te_ng・han_ng・zen・ten_ng・ten・hai_ng・hai・jou_ng・nokoru・ap_end）。機械の場面は shinka3d.py。
置く場所は tools/b3d/（hitob3d.py・scene.py と同じ所）。共通のファイルは書き替えずに読むだけ
  試し描き: <bpyの入ったpython> shinkah3d.py --frames te@.2,te@.8 --size 270x480 --samples 10 --out <出力先> （ほかの引数は hitob3d.py と同じ。--home・--roster・--tex・--tiles3d・--gktex・--sheet_png・--voice2）
  コマ:     … shinkah3d.py --tl rt.json --part 0/4 --out <出力先>       検査: … --tl rt.json --yure <記録>.pkl
人は hitob3d.py の体・座り方・手。部屋は昭和の茶の間（heya_ie）と、時代ちがいの雀荘3つ（heya_mise "70"・"94"・"00"）を、始めに1回だけ建てて、場面ごとに出し入れする。
**同じ u なら、いつ描いても同じ形**（人も物も、毎コマ始めの形から置き直す）"""
import os, sys
if "_SHINKAH" not in globals():      # 直接動かした時: scene.py を、この場面で動かす（scene.py は書き替えない）
    _d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d); _src = open(os.path.join(_d, "scene.py"), encoding="utf-8").read(); _a = 'SCENE + "3d.py"'; assert _a in _src
    sys.argv += ["--scene", "hitob"]; _g = {"__name__": "__main__", "__file__": os.path.join(_d, "scene.py"), "_SHINKAH": 1}
    exec(compile(_src.replace(_a, '"shinkah3d.py"'), "scene.py", "exec"), _g); sys.exit(0)
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hitob3d.py"), encoding="utf-8").read(); _i, _j, _k = _h.index("BA = {"), _h.index("def kesu():"), _h.index('if arg("--tl"'); exec(compile(_h[:_i], "hitob3d.py", "exec"))

# 札の場所 {場面: [(字, (x, y, z) 世界の座標, 出る秒の割合, 消える割合)]}（画面の座標へは、カメラでこちらと同じ u の時に直す。--fuda で画面の座標の表を書き出せる）
FUDA3D = {}
# ================= 部屋の部品 =================
HEYA = {}      # 部屋の名前 → 物の一覧
ALL0 = lambda: set(bpy.data.objects)
def tateru(nm, f, sora_, k_):
    """部屋 nm を f で建てて、しまっておく。sora_・k_＝まわりの弱い光"""
    a = ALL0(); f(); L = [o for o in bpy.data.objects if o not in a and not o.hide_render]; HEYA[nm] = L; w = bpy.data.worlds.new("HW" + nm); w.use_nodes = True; b = w.node_tree.nodes["Background"].inputs; b[0].default_value = hexc(sora_); b[1].default_value = k_; w.use_fake_user = True; vis(L, False)
def dasu(nm):
    """部屋 nm だけを出す"""
    for k, L in HEYA.items(): vis(L, k == nm)
    sc.world = bpy.data.worlds["HW" + nm]
def nd(m): return m.node_tree, m.node_tree.nodes["Principled BSDF"]
def nuno_(name, c, c2, sc_=300, b_=.3):
    """布: 織り目と、色のむら"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = nd(m); L = nt.links; g = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 9; n.inputs["Detail"].default_value = 8; r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = hexc(c2); r.color_ramp.elements[1].color = hexc(c)
    L.new(g.outputs["Object"], n.inputs["Vector"]); L.new(n.outputs["Fac"], r.inputs["Fac"]); L.new(r.outputs[0], bs.inputs["Base Color"]); v = nt.nodes.new("ShaderNodeTexNoise"); v.inputs["Scale"].default_value = sc_; L.new(g.outputs["Object"], v.inputs["Vector"]); p = nt.nodes.new("ShaderNodeBump"); p.inputs["Strength"].default_value = b_; p.inputs["Distance"].default_value = .002; L.new(v.outputs["Fac"], p.inputs["Height"]); L.new(p.outputs["Normal"], bs.inputs["Normal"]); bs.inputs["Roughness"].default_value = .95; bs.inputs["Sheen Weight"].default_value = .15; return m
def igusa(name, c, c2, ax):
    """畳の表: い草の細い目（ax＝目の向き）と、日に焼けたむら"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = nd(m); L = nt.links; g = nt.nodes.new("ShaderNodeNewGeometry"); w = nt.nodes.new("ShaderNodeTexWave"); w.bands_direction = ax; w.inputs["Scale"].default_value = 55; w.inputs["Distortion"].default_value = .6; w.inputs["Detail"].default_value = 2; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.5; n.inputs["Detail"].default_value = 10; r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = hexc(c2); r.color_ramp.elements[1].color = hexc(c)
    L.new(g.outputs["Position"], w.inputs["Vector"]); L.new(g.outputs["Position"], n.inputs["Vector"]); L.new(n.outputs["Fac"], r.inputs["Fac"]); x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs["Factor"].default_value = .30; L.new(r.outputs[0], x.inputs[6]); L.new(w.outputs["Color"], x.inputs[7]); L.new(x.outputs[2], bs.inputs["Base Color"]); p = nt.nodes.new("ShaderNodeBump"); p.inputs["Strength"].default_value = .35; p.inputs["Distance"].default_value = .002; L.new(w.outputs["Fac"], p.inputs["Height"]); L.new(p.outputs["Normal"], bs.inputs["Normal"]); bs.inputs["Roughness"].default_value = .8; return m
def zara(name, c, c2, sc_=60, b_=.4):
    """塗り壁（じゅらく・しっくい）: ざらざらと、うすい汚れ"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = nd(m); L = nt.links; g = nt.nodes.new("ShaderNodeNewGeometry"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 12; r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = hexc(c2); r.color_ramp.elements[1].color = hexc(c); v = nt.nodes.new("ShaderNodeTexNoise"); v.inputs["Scale"].default_value = sc_; v.inputs["Detail"].default_value = 6
    [L.new(g.outputs["Position"], q.inputs["Vector"]) for q in (n, v)]; L.new(n.outputs["Fac"], r.inputs["Fac"]); L.new(r.outputs[0], bs.inputs["Base Color"]); p = nt.nodes.new("ShaderNodeBump"); p.inputs["Strength"].default_value = b_; p.inputs["Distance"].default_value = .004; L.new(v.outputs["Fac"], p.inputs["Height"]); L.new(p.outputs["Normal"], bs.inputs["Normal"]); bs.inputs["Roughness"].default_value = .9; return m
def hako_(p, s, m, r=.05, rot=(0, 0, 0), par=None): return bbox("hb", s, V3(p), m, rot, par, r)
def maru(p, r, h, m, rot=(0, 0, 0), par=None): return cyl_p("mb", r, h, V3(p), m, par, rot)
def moji(tx, p, sz, m, rot=(math.pi / 2, 0, 0), w=None):
    """字（手前向き）。Noto Sans JP の太字"""
    c = bpy.data.curves.new("moji", "FONT"); c.font = bpy.data.fonts.load(os.environ["CZ_FONT"], check_existing=True); c.body = tx; c.size = sz; c.extrude = .0008; c.align_x = c.align_y = "CENTER"; c.materials.append(m); o = add(bpy.data.objects.new("moji", c)); o.location = V3(p); o.rotation_euler = rot; return o
def neon_(name, base, spots, e):
    """すりガラスごしの、夜の街の灯り（ぼけた色の玉）。spots＝(x, z, 大きさ, 色)…世界の座標"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = nd(m); L = nt.links; g = nt.nodes.new("ShaderNodeNewGeometry"); src = None; col_ = hexc(base)
    for x, z, r, c in spots:
        d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "MULTIPLY_ADD"; d.inputs[1].default_value = (1, 0, 1); d.inputs[2].default_value = (-x, 0, -z); L.new(g.outputs["Position"], d.inputs[0]); n = nt.nodes.new("ShaderNodeVectorMath"); n.operation = "LENGTH"; L.new(d.outputs[0], n.inputs[0]); q = nt.nodes.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs[1].default_value = 0; q.inputs[2].default_value = r; q.inputs[3].default_value = 1; q.inputs[4].default_value = 0; L.new(n.outputs["Value"], q.inputs[0]); k = nt.nodes.new("ShaderNodeMix"); k.data_type = "RGBA"; L.new(q.outputs[0], k.inputs["Factor"]); k.inputs[7].default_value = hexc(c); (L.new(src, k.inputs[6]) if src else setattr(k.inputs[6], "default_value", col_)); src = k.outputs[2]
    L.new(src, bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = e; bs.inputs["Base Color"].default_value = (0, 0, 0, 1); bs.inputs["Roughness"].default_value = .5; return m
def hikaru(name, c, e): m = X.mat(name, c, .5, e); return m
def shoumei(p, tgt, e, c, s, s2=None): o = X.light(p, tgt, e, c, s); o.visible_camera = False; (setattr(o.data, "shape", "RECTANGLE"), setattr(o.data, "size_y", s2)) if s2 else None; return o
HARI = {}      # 時計の針 {時計: (長い針, 短い針, ふりこ)}
def tokei_(nm, p, r, waku_, furiko=False):
    """壁の時計（手前向き）。針は HARI[nm]。furiko＝柱時計（八角のわく・ふりこの箱）"""
    e = bpy.data.objects.new("tk" + nm, None); add(e); e.location = V3(p); f = pmat("tkface", "#EFE6CC", .5, .05); k = pmat("tkink", "#221C16", .5, .02); y = -.045
    if furiko:
        [hako_((0, .0, 0), (r * 2.42, .075, r * 1.02), waku_, .08, (0, a, 0), e) for a in (0, math.pi / 4, math.pi / 2, -math.pi / 4)]; hako_((0, .004, -r * 1.85), (r * 1.35, .07, r * 1.75), waku_, .10, par=e); hako_((0, -.034, -r * 1.85), (r * 1.02, .004, r * 1.40), pmat("tkoku", "#1C120B", .6, .05), .2, par=e)
        g = pmat("tkau", "#C99A3E", .28, .05, metal=.9); hako_((0, .0, -r * 2.80), (r * .9, .065, r * .28), waku_, .3, par=e); q = bpy.data.objects.new("furiko", None); add(q); q.parent = e; q.location = (0, -.040, -r * .95); hako_((0, 0, -r * .55), (.006, .003, r * 1.1), g, .2, par=q); maru((0, 0, -r * 1.15), r * .20, .006, g, (math.pi / 2, 0, 0), q)
        X.fuchi = None; [hako_((sx * r * .53, -.040, -r * 1.85), (.010, .008, r * 1.45), g, .3, par=e) for sx in (-1, 1)]
    else: maru((0, .0, 0), r * 1.14, .05, waku_, (math.pi / 2, 0, 0), e); q = None
    maru((0, -.014 if furiko else -.004, 0), r, .055, f, (math.pi / 2, 0, 0), e)
    for i in range(12):
        a = math.tau * i / 12; h = .22 if i % 3 == 0 else .13; o = hako_((math.sin(a) * r * (.90 - h / 2), y, math.cos(a) * r * (.90 - h / 2)), (r * (.055 if i % 3 == 0 else .03), .003, r * h), k, .05, (0, a, 0), e)
    H = []
    for l, w in ((.74, .045), (.50, .070)): c = bpy.data.objects.new("hari", None); add(c); c.parent = e; c.location = (0, y - .006 - .003 * len(H), 0); hako_((0, 0, r * l * .42), (r * w, .003, r * l * 1.1), k, .2, par=c); H.append(c)
    maru((0, y - .013, 0), r * .05, .008, k, (math.pi / 2, 0, 0), e); HARI[nm] = (*H, q); return e
def jikoku(nm, ji_, fu=0.0):
    """時計を ji_ 時（小数）にする。fu＝ふりこの位相"""
    a, b, q = HARI[nm]; a.rotation_euler = (0, math.tau * (ji_ % 1), 0); b.rotation_euler = (0, math.tau * (ji_ % 12) / 12, 0); q and setattr(q, "rotation_euler", (0, .16 * math.sin(fu), 0))
# ================= 昭和の茶の間 =================
FZ = TOPM - 1.35 * SM / .5; IW, IY0, IY1, IH = 1.85, -3.7, 1.95, 2.22      # 床の高さ・部屋の半分の幅・手前・奥・天井まで
FAN = []; SHOJI = []; IEL = {}
def heya_ie():
    z = FZ; ki = pmat("ie_ki", "#7A4E2C", .5, .30, 14, .3, dark="#4A2C17"); ki2 = pmat("ie_ki2", "#4E301B", .45, .30, 16, .3, dark="#2B190D"); kabe = zara("ie_kabe", "#A99A6C", "#8C7C52"); heri = nuno_("ie_heri", "#2C4636", "#1F3428", 500)
    # 畳（1枚 .9×1.8。たがいちがいに敷く。へりは長い辺だけ）
    def jou(cx, cy, yoko): w, l = (1.80, .90) if yoko else (.90, 1.80); hako_((cx, cy, z - .03), (w - .004, l - .004, .06), igusa("ie_i" + str(int(yoko)), "#C4BA88", "#ABA06E", "Y" if yoko else "X"), .02); [hako_((cx, cy + s * (l / 2 - .016), z + .0008) if yoko else (cx + s * (w / 2 - .016), cy, z + .0008), (w - .004, .030, .002) if yoko else (.030, l - .004, .002), heri, .1) for s in (-1, 1)]
    for cx, cy, y_ in ((-1.35, 1.35, 0), (-.45, 1.35, 0), (.90, 1.80, 1), (.90, .90, 1), (-.90, 0, 1), (.45, -.45, 0), (1.35, -.45, 0), (-.90, -.90, 1), (-1.35, -2.25, 0), (-.45, -2.25, 0), (.90, -1.80, 1), (.90, -2.70, 1), (-.9, -3.6, 1), (.9, -3.6, 1)): jou(cx, cy, y_)
    hako_((0, -.9, z - .09), (4.2, 6.0, .06), ki2, .01)
    # 奥の壁: 左に障子4枚、右に塗り壁（柱時計・茶だんす）
    H = IH; hako_((1.16, IY1 + .06, z + H / 2), (1.45, .08, H), kabe, .01); hako_((-.6, IY1 + .06, z + H - .23), (2.6, .08, .46), kabe, .01); pw = .555; sh = 1.72
    kami = X.mat("ie_shoji", "#FFE9C8", .9, 1.0); SHOJI.append(kami)
    for k in range(4):
        cx = -IW + .03 + pw * (k + .5); cy = IY1 + (.012 if k % 2 else .040); hako_((cx, cy + .010, z + .04 + sh / 2), (pw - .05, .002, sh - .05), kami, .01); [hako_((cx + s * (pw / 2 - .016), cy, z + .03 + sh / 2), (.032, .026, sh), ki, .1) for s in (-1, 1)]; [hako_((cx, cy, zz), (pw, .026, h_), ki, .1) for zz, h_ in ((z + .03 + .13, .26), (z + .03 + sh - .02, .04))]
        [hako_((cx + (q - 1) * (pw - .06) / 3, cy - .004, z + .29 + (sh - .30) / 2), (.009, .012, sh - .30), ki, .1) for q in (.5, 1.5)]; [hako_((cx, cy - .004, z + .29 + (sh - .30) * q / 6), (pw - .05, .012, .009), ki, .1) for q in range(1, 6)]
    for x in (-IW, .40, IW): hako_((x, IY1 - .005, z + H / 2), (.105, .105, H), ki, .06)
    hako_((-.73, IY1, z + .012), (2.2, .11, .035), ki, .1); hako_((-.73, IY1 - .005, z + sh + .075), (2.2, .11, .05), ki, .1); hako_((0, IY1 - .03, z + sh + .155), (2 * IW, .05, .09), ki, .1); hako_((1.13, IY1 - .01, z + .03), (1.40, .03, .06), ki, .1)
    # 左右の壁: 左はふすま、右は塗り壁と押し入れ
    [hako_((s * (IW + .06), -.9, z + H / 2), (.08, 6.0, H), kabe, .01) for s in (-1, 1)]; fus = zara("ie_fusuma", "#D8CDB0", "#C9BB98", 25, .15); kuro = pmat("ie_kuro", "#241812", .35, .05)
    for sx in (-1, 1):
        for k in range(3): cy = 1.35 - .90 * k; x = sx * (IW - .005 - .018 * (k % 2)); hako_((x, cy, z + .03 + sh / 2), (.020, .88, sh), fus, .02); [hako_((x - sx * .003, cy + s * .435, z + .03 + sh / 2), (.026, .020, sh), kuro, .1) for s in (-1, 1)]; [hako_((x - sx * .003, cy, zz), (.026, .88, .022), kuro, .1) for zz in (z + .04, z + .02 + sh)]; maru((x - sx * .013, cy + .34, z + .86), .032, .006, kuro, (0, math.pi / 2, 0))
        hako_((sx * (IW - .02), -.9, z + sh + .075), (.10, 6, .05), ki, .1); hako_((sx * (IW - .03), -.9, z + sh + .155), (.05, 6, .09), ki, .1); hako_((sx * (IW - .01), -.93, z + H / 2), (.10, .105, H), ki, .06)
    # 天井（さお縁）
    ita = pmat("ie_ten", "#8A6540", .7, .30, 7, .25, dark="#6B4A2C"); hako_((0, -.9, z + H + .02), (4.0, 6.0, .03), ita, .01); [hako_((0, IY1 - .28 - .45 * k, z + H - .006), (4.0, .026, .030), ki, .1) for k in range(12)]
    # 茶だんすと、上のラジオ・こけし・電話
    C = V3((1.12, IY1 - .26, z)); hako_(C + V3((0, 0, .44)), (.98, .40, .84), ki2, .03); hako_(C + V3((0, -.01, .87)), (1.04, .44, .03), ki2, .2); hako_(C + V3((0, -.01, .02)), (1.0, .42, .04), kuro, .1)
    for k in range(2): x = (k - .5) * .47; hako_(C + V3((x, -.204, .62)), (.42, .010, .34), pmat("ie_naka", "#2A1A10", .7, .05), .05); [hako_(C + V3((x + q * .205, -.210, .62)), (.022, .014, .36), ki, .1) for q in (-1, 1)]; [hako_(C + V3((x, -.210, .62 + q * .172)), (.43, .014, .020), ki, .1) for q in (-1, 0, 1)]; [maru(C + V3((x - .12 + q * .08, -.216 + .012, .62 + .012 + .035)), .026, .05, pmat("ie_yu" + str(q % 3), ("#3E6B5A", "#D8D2C2", "#6A4A3A")[q % 3], .3, .05)) for q in range(4)]
    for k in range(4): x = (k % 2 - .5) * .47; hako_(C + V3((x, -.206, .32 - .17 * (k // 2))), (.44, .016, .15), ki, .06); maru(C + V3((x, -.222, .32 - .17 * (k // 2))), .016, .02, pmat("ie_kan", "#9A7A3A", .35, .05, metal=.8), (math.pi / 2, 0, 0))
    R = C + V3((-.20, .0, .885)); hako_(R + V3((0, 0, .125)), (.42, .20, .25), pmat("ie_raji", "#8A4B22", .3, .25, 12, .2, dark="#5A2C12"), .12); hako_(R + V3((-.085, -.103, .135)), (.20, .006, .17), nuno_("ie_spk", "#D0B27A", "#B5945C", 160, .8), .1); hako_(R + V3((.105, -.103, .175)), (.15, .006, .075), hikaru("ie_dial", "#FFD48A", 1.4), .1); hako_(R + V3((.12, -.108, .175)), (.004, .004, .07), hikaru("ie_dialR", "#D8322B", .5), .1); [maru(R + V3((x, -.112, .070)), .022, .022, pmat("ie_tumami", "#EFE3C6", .35, .03), (math.pi / 2, 0, 0)) for x in (.065, .145)]
    for j, (x, h, c) in enumerate(((.17, .16, "#C8432E"), (.26, .12, "#2E6A4A"))): maru(C + V3((x, .0, .885 + h * .40)), .024, h * .8, pmat("ie_kok" + str(j), c, .5, .1)); fsphere(f"kok{j}", .032, C + V3((x, 0, .885 + h * .95)), pmat("ie_kokf", "#EBCFA0", .5, .05)); fsphere(f"kokh{j}", .033, C + V3((x, .004, .885 + h * .95 + .007)), pmat("ie_kuro", "#241812", .35), (1, 1, .85))
    T = C + V3((.40, -.02, .885)); kd = pmat("ie_denwa", "#17181A", .22, .02); hako_(T + V3((0, 0, .035)), (.17, .19, .07), kd, .3); hako_(T + V3((0, .02, .085)), (.10, .10, .05), kd, .3); maru(T + V3((0, -.055, .078)), .052, .012, pmat("ie_daia", "#E9E4D6", .4, .02), (.45, 0, 0)); [maru(T + V3((math.sin(a) * .035, -.055 - math.cos(a) * .034, .086 + math.cos(a) * .016)), .008, .006, kd, (.45, 0, 0)) for a in [i * .55 for i in range(10)]]; hako_(T + V3((0, .02, .125)), (.20, .034, .030), kd, .45); [fsphere(f"juwa{s}", .030, T + V3((s * .088, .02, .112)), kd, (1, 1, .8)) for s in (-1, 1)]
    # 柱時計（まん中の柱）・日めくり
    tokei_("ie", (.40, IY1 - .095, z + 1.50), .125, ki2, True); hako_((1.55, IY1 + .008, z + 1.40), (.22, .012, .30), pmat("ie_kami", "#F2EBDA", .85, .03), .02); hako_((1.55, IY1 + .000, z + 1.57), (.24, .020, .05), pmat("ie_aka", "#A5392B", .6, .05), .1); moji("20", (1.55, IY1 - .001, z + 1.395), .16, pmat("ie_sumi", "#1E1A17", .8)); moji("八月", (1.55, IY1 - .001, z + 1.505), .035, pmat("ie_sumi", "#1E1A17", .8))
    # 扇風機（右のすみ・首ふり）
    P = V3((-1.42, 1.28, z)); ao = pmat("ie_ao", "#5FA39A", .35, .04); hk = pmat("ie_hagane", "#C9CDCB", .25, .03, metal=.8); maru(P + V3((0, 0, .022)), .15, .044, ao); hako_(P + V3((.0, -.10, .048)), (.10, .04, .012), hk, .2); maru(P + V3((0, 0, .24)), .017, .42, hk); f = bpy.data.objects.new("fankubi", None); add(f); f.location = P + V3((0, 0, .50)); maru((0, .055, 0), .050, .12, ao, (math.pi / 2, 0, 0), f); h = bpy.data.objects.new("fanhane", None); add(h); h.parent = f; h.location = (0, -.045, 0)
    for k in range(4): a = k * math.pi / 2; o = fsphere(f"hane{k}", .075, V3((math.cos(a) * .075, 0, math.sin(a) * .075)), pmat("ie_hane", "#7FC0B8", .25, .02), (1, .06, .72), h); o.rotation_euler = (.35, -a, 0)
    maru((0, -.012, 0), .028, .03, hk, (math.pi / 2, 0, 0), h)
    for yy, rr in ((-.085, .165), (-.020, .172), (-.092, .110), (-.094, .055)): o = KG.fuchi((0, yy, 0), rr, hk, .0032, 64, (math.pi / 2, 0, 0)); o.parent = f
    for k in range(22): a = math.tau * k / 22; o = KG.sen([(math.cos(a) * .03, -.094, math.sin(a) * .03), (math.cos(a) * .12, -.092, math.sin(a) * .12), (math.cos(a) * .172, -.06, math.sin(a) * .172), (math.cos(a) * .172, -.02, math.sin(a) * .172), (math.cos(a) * .10, .02, math.sin(a) * .10)], .0014, hk); o.parent = f
    FAN.extend((f, h))
    # 蚊取り線香のぶた・うちわ・お盆と湯のみ・きゅうす
    B = V3((-1.02, .92, z)); bt = pmat("ie_buta", "#EFE6D8", .4, .04); fsphere("buta", .105, B + V3((0, 0, .095)), bt, (1, 1.15, .86)); o = maru(B + V3((.03, -.118, .10)), .052, .035, bt, (math.pi / 2, 0, .2)); maru(B + V3((.034, -.133, .10)), .042, .012, pmat("ie_yami", "#3A2A20", .8), (math.pi / 2, 0, .2)); [fsphere(f"butam{s}", .008, B + V3((s * .05 + .03, -.105, .158)), pmat("ie_kuro", "#241812", .35)) for s in (-1, 1)]; [fsphere(f"butay{s}", .024, B + V3((s * .062 + .02, -.05, .178)), bt, (.6, .5, 1.1)) for s in (-1, 1)]; [maru(B + V3((sx * .055, sy * .06, .015)), .02, .035, bt) for sx in (-1, 1) for sy in (-1, 1)]
    U = V3((.98, -.98, z + .006)); o = fsphere("uchiwa", .115, U, pmat("ie_uti", "#E9E2CF", .8, .03), (1, .92, .02)); fsphere("uchiwae", .055, U + V3((-.02, .01, .0012)), pmat("ie_uti2", "#2E5E8C", .8, .05), (1, 1, .03)); hako_(U + V3((.10, -.115, 0)), (.014, .17, .007), pmat("ie_take", "#C9A25E", .5, .1), .3, (0, 0, .72))
    B = V3((-1.02, -.86, z)); maru(B + V3((0, 0, .010)), .165, .020, pmat("ie_bon", "#7A2A1C", .3, .05)); maru(B + V3((0, 0, .021)), .150, .004, pmat("ie_bon2", "#5C1C12", .35, .05)); tm = pmat("ie_kyusu", "#8C4A34", .45, .08); fsphere("kyusu", .062, B + V3((-.05, .04, .070)), tm, (1, 1, .8)); maru(B + V3((-.05, .04, .118)), .026, .012, tm); fsphere("kyusut", .010, B + V3((-.05, .04, .130)), tm); X.bou(B + V3((.0, .05, .075)), B + V3((.040, .058, .108)), .011, tm, .008); X.bou(B + V3((-.05, -.01, .080)), B + V3((-.05, -.075, .098)), .010, tm, .012)
    for j, (x, y) in enumerate(((.07, -.05), (-.03, -.09), (.08, .055))): maru(B + V3((x, y, .050)), .028, .056, pmat("ie_yu" + str(j), ("#3E6B5A", "#D8D2C2", "#6A4A3A")[j], .3, .05)); maru(B + V3((x, y, .0785)), .024, .002, pmat("ie_ocha", "#8FA03C", .1, .02))
    # 電灯: ひだのある乳白のかさ・裸電球・コード
    e = V3((0, .10, z + 1.63)); X.bou(e + V3((0, 0, .10)), (e.x, e.y, z + H), .004, pmat("ie_cord", "#2A211A", .6)); maru(e + V3((0, 0, .085)), .024, .07, pmat("ie_kuro", "#241812", .35)); N = 72; V = []; pr = ((.030, .055), (.075, .050), (.130, .030), (.172, .002), (.178, -.010))
    for r, h_ in pr: V += [(r * (1 + (.030 * math.cos(24 * math.tau * a / N) if r > .1 else 0)) * math.cos(math.tau * a / N), r * (1 + (.030 * math.cos(24 * math.tau * a / N) if r > .1 else 0)) * math.sin(math.tau * a / N), h_) for a in range(N)]
    me = bpy.data.meshes.new("kasa"); me.from_pydata(V, [], [(j * N + a, j * N + (a + 1) % N, (j + 1) * N + (a + 1) % N, (j + 1) * N + a) for j in range(len(pr) - 1) for a in range(N)]); me.shade_smooth(); me.materials.append(X.mat("ie_kasa", "#F6EBD2", .35, .55, sss=.2)); o = add(bpy.data.objects.new("kasa", me)); o.location = e; fsphere("tama_", .034, e + V3((0, 0, .005)), hikaru("ie_tama", "#FFD9A0", 22), (1, 1, 1.25)); fsphere("mametama", .010, e + V3((.05, 0, .0)), hikaru("ie_mame", "#FF9A40", 4))
    IEL["kasa"] = shoumei(e + V3((0, 0, -.06)), e + V3((0, 0, -1)), 30, "#FFDDB0", .30); IEL["yu"] = shoumei((-.75, IY1 - .12, z + 1.0), (-.2, 0, z + .5), 16, "#FF9A5C", 1.9, 1.4); IEL["mae"] = shoumei((-1.0, -2.9, z + 1.75), (0, .2, z + .45), 26, "#FFE6CA", 1.3); IEL["ten"] = shoumei((0, -.3, z + 2.1), (0, -.3, z), 14, "#FFEBD2", 2.6)
def ie(u=0.0, t=0.0, yoru=0.0, ji_=7.6):
    """茶の間を出す。t＝秒（扇風機・ふりこ）・yoru＝外の暗さ（0 夕方〜1 夜）・ji_＝時計の時刻"""
    dasu("ie"); jikoku("ie", ji_, t * 5.2); f, h = FAN; f.rotation_euler = (-.08, 0, .55 + .45 * math.sin(t * .9)); h.rotation_euler = (0, t * 4.3, 0); b = SHOJI[0].node_tree.nodes["Principled BSDF"].inputs; c = [lerp_(p, q, yoru) for p, q in zip(hexc("#FF9A52")[:3], hexc("#2C4A86")[:3])]; b["Emission Color"].default_value = (*c, 1); b["Emission Strength"].default_value = lerp_(1.15, .42, yoru); IEL["yu"].data.color = c; IEL["yu"].data.energy = lerp_(16, 5, yoru)
# ================= 雀荘（時代ちがいの3つ） =================
MW, MY0, MY1, MH = 3.1, -4.6, 3.3, 2.55
def ptile(name, c1, c2, w_=.30, rough=.45):
    """床の板タイル（市松・すり傷）"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = nd(m); L = nt.links; g = nt.nodes.new("ShaderNodeNewGeometry"); q = nt.nodes.new("ShaderNodeTexChecker"); q.inputs["Scale"].default_value = 1 / w_; q.inputs["Color1"].default_value = hexc(c1); q.inputs["Color2"].default_value = hexc(c2); o_ = nt.nodes.new("ShaderNodeVectorMath"); o_.inputs[1].default_value = (0, 0, .37); L.new(g.outputs["Position"], o_.inputs[0]); L.new(o_.outputs[0], q.inputs["Vector"]); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 7; n.inputs["Detail"].default_value = 14; L.new(g.outputs["Position"], n.inputs["Vector"]); x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "OVERLAY"; x.inputs["Factor"].default_value = .55; L.new(q.outputs["Color"], x.inputs[6]); L.new(n.outputs["Fac"], x.inputs[7]); L.new(x.outputs[2], bs.inputs["Base Color"]); r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[3].default_value = rough; r.inputs[4].default_value = min(1, rough + .35); L.new(n.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], bs.inputs["Roughness"]); return m
def isu_(C, s, era, back=0.0):
    """雀荘のいす（背もたれつき）。座る高さは、体の腰に合わせる"""
    h = HIP_Z - SIT_DROP - .075; e = bpy.data.objects.new("isu_", None); add(e); e.location = V3(C) + Rz(s) @ V3((0, -.8 + SHIFT - back, 0)); e.rotation_euler = (0, 0, s * math.pi / 2)
    c, l, st = {"70": ("#7A2E26", "#54201A", "#B9BEC0"), "94": ("#2F5E66", "#22464D", "#24282B"), "00": ("#33373C", "#24272B", "#C6CBCE")}[era]; k = X.mat("isuK" + era, c, .42, coat=.25); p = X.mat("isuP" + era, st, .25, metal=.9 if era != "94" else 0); w = X.mat("isuL" + era, l, .5)
    X.box((0, .0, h - .035), (.40, .38, .07), k, bev=.028, par=e); X.box((0, .0, h - .075), (.37, .35, .02), w, bev=.006, par=e)
    if era == "70": X.box((0, -.215, h + .27), (.36, .045, .20), k, (.10, 0, 0), .018, e); [X.bou((x * .17, -.17, h - .07), (x * .165, -.225, h + .34), .011, p, None, e) for x in (-1, 1)]; [X.bou((x * .16, y * .15, h - .08), (x * .19, y * .19, .0), .011, p, None, e) for x in (-1, 1) for y in (-1, 1)]; [X.bou((-.18, y * .175, .16), (.18, y * .175, .16), .008, p, None, e) for y in (-1, 1)]
    else: X.box((0, -.225, h + .25), (.38, .05, .36), k, (.12, 0, 0), .024, e); X.bou((0, -.16, h - .08), (0, -.235, h + .12), .018, p, None, e); X.cyl((0, 0, h / 2 - .02), .026, h - .12, p, 24).parent = e; [(X.bou((0, 0, .07), (math.cos(a) * .22, math.sin(a) * .22, .045), .016, p, None, e), X.tama((math.cos(a) * .22, math.sin(a) * .22, .022), .022, X.mat("isuC", "#17191B", .5), (1, 1, 1), e)) for a in [math.tau * q / 5 + .3 for q in range(5)]]
    return e
def wakizukue(C, s, era, cup=True):
    """席の左の、わき机（湯のみ・グラス・おしぼり）"""
    e = bpy.data.objects.new("wakiz", None); add(e); e.location = V3(C); e.rotation_euler = (0, 0, s * math.pi / 2); w = X.mat("wkT" + era, {"70": "#6E4526", "94": "#C9B594", "00": "#3A3D40"}[era], .45, coat=.2); p = X.mat("wkP" + era, "#9AA2A6", .3, metal=.9); q = V3((-.70, -.72, 0)); X.box(q + V3((0, 0, .56)), (.30, .26, .025), w, bev=.008, par=e); X.cyl(q + V3((0, 0, .28)), .016, .55, p, 20).parent = e; X.cyl(q + V3((0, 0, .012)), .12, .022, p, 40, .006).parent = e
    if cup:
        if era == "70": X.cyl(q + V3((-.05, .02, .605)), .032, .065, X.mat("wkY" + str(s % 2), ("#3E6B5A", "#CFC8B6")[s % 2], .35), 32, .006).parent = e
        else: X.cyl(q + V3((-.05, .02, .625)), .030, .105, KG.glass("wkG", "#EAF6F4", .8, .05), 32).parent = e; X.cyl(q + V3((-.05, .02, .615)), .026, .075, X.mat("wkO", "#A85A1C", .1), 32).parent = e
        X.box(q + V3((.07, -.02, .583)), (.055, .12, .022), X.mat("wkS", "#F2F0EA", .9), (0, 0, .2), .010, e)
    return e
def oku_taku(C, era, rz=0.0):
    """奥の、ほかの卓（かんたんな形。いす4つ・牌つき）"""
    C = V3(C); w = X.mat("otW" + era, {"70": "#6E3A22", "94": "#D9D2C2", "00": "#2B2F33"}[era], .4, coat=.3); X.box(C + V3((0, 0, .70)), (.90, .90, .12), w, (0, 0, rz), .03); X.box(C + V3((0, 0, .765)), (.70, .70, .012), X.mat("otG" + era, {"70": "#1A6A48", "94": "#1C6E56", "00": "#1D5F7A"}[era], .95), (0, 0, rz), .004); X.box(C + V3((0, 0, .35)), (.34, .34, .60), X.mat("otD" + era, "#26211E", .5), (0, 0, rz), .03); X.box(C + V3((0, 0, .02)), (.62, .62, .04), X.mat("otD" + era, "#26211E", .5), (0, 0, rz), .02)
    R = Matrix.Rotation(rz, 3, "Z"); K = SM; [X.tile("z5", C + R @ (Rz(s) @ V3(((i - 8) * X.TW * K * 1.01, -.262, .772 + X.TT * K * (j + .5)))), (math.pi, 0, rz + s * math.pi / 2), K) for s in range(4) for i in range(17) for j in (0, 1)]
    for s in range(4): e = isu_(C, s, era); e.location = C + R @ (Rz(s) @ V3((0, -.72, 0))); e.rotation_euler = (0, 0, rz + s * math.pi / 2)
MISEL = {}
def heya_mise(era):
    W, Y0, Y1, H = MW, MY0, MY1, MH; ki = pmat("ms_ki" + era, {"70": "#5E3820", "94": "#A98254", "00": "#8E6A48"}[era], .5, .30, 14, .3, dark={"70": "#321B0E", "94": "#8A673E", "00": "#6E4F33"}[era]); al = X.mat("ms_al", "#B8BEC2", .3, metal=.8)
    if era == "70": fl = ptile("ms_fl70", "#8E7A5A", "#5E3F2C", .30, .72); kb = zara("ms_kb70", "#C9B68C", "#B09A6C", 30, .2); tn = zara("ms_tn70", "#BFAF8C", "#A8966F", 20, .1)
    elif era == "94": borrow("jansou3d.py", ["carpet"]); fl = carpet("ms_fl94", "#6A3038", "#5A2830"); kb = zara("ms_kb94", "#D6D0C2", "#C6BFAE", 120, .25); tn = zara("ms_tn94", "#DAD7CC", "#CBC7BA", 40, .1)
    else: fl = carpet("ms_fl00", "#565E66", "#474E56"); kb = zara("ms_kb00", "#DDDCD6", "#D0CFC8", 90, .12); tn = zara("ms_tn00", "#E2E1DC", "#D6D5CF", 40, .05)
    hako_((0, (Y0 + Y1) / 2, -.05), (2 * W, Y1 - Y0, .1), fl, .001); hako_((0, (Y0 + Y1) / 2, H + .04), (2 * W, Y1 - Y0, .08), tn, .001); hako_((0, Y1 + .05, H / 2), (2 * W, .1, H), kb, .001); [hako_((s * (W + .05), (Y0 + Y1) / 2, H / 2), (.1, Y1 - Y0, H), kb, .001) for s in (-1, 1)]
    if era in ("70", "00"):      # 腰板
        n = 26 if era == "70" else 0; hh = .98 if era == "70" else .30
        hako_((0, Y1 - .012, hh / 2), (2 * W, .024, hh), ki, .01); [hako_((s * (W - .012), (Y0 + Y1) / 2, hh / 2), (.024, Y1 - Y0, hh), ki, .01) for s in (-1, 1)]; hako_((0, Y1 - .025, hh + .015), (2 * W, .05, .035), ki, .2); [hako_((s * (W - .025), (Y0 + Y1) / 2, hh + .015), (.05, Y1 - Y0, .035), ki, .2) for s in (-1, 1)]; sm = pmat("ms_smi", "#26150B", .7, .05); [hako_((-W + 2 * W * (k + .5) / n, Y1 - .026, hh / 2), (.006, .004, hh - .04), sm, .01) for k in range(n)]; [hako_((s * (W - .026), Y0 + (Y1 - Y0) * (k + .5) / 30, hh / 2), (.004, .006, hh - .04), sm, .01) for s in (-1, 1) for k in range(30 if n else 0)]
    else: hako_((0, Y1 - .01, .05), (2 * W, .02, .10), ki, .05); [hako_((s * (W - .01), (Y0 + Y1) / 2, .05), (.02, Y1 - Y0, .10), ki, .05) for s in (-1, 1)]
    zu = pmat("ms_kami", "#EFE6D0", .85, .04); su = pmat("ms_sumi", "#241E1A", .8)
    if era == "70":
        # 窓（木のわく・すりガラスの外にネオン）・お品書きの短冊・黒板・黒電話の台・石油ストーブ・すすけた傘の電灯
        X0 = -1.35; gl = neon_("ms_madoN", "#141A34", ((X0 - .45, 1.42, .55, "#C2452A"), (X0 + .10, 1.90, .42, "#2E5E8A"), (X0 + .48, 1.55, .50, "#C98A2E"), (X0 + .05, 1.30, .30, "#8A2E50")), .75)
        hako_((X0, Y1 - .02, 1.62), (1.50, .02, .88), gl, .01); [hako_((X0 + x, Y1 - .045, 1.62), (.05, .05, .98), ki, .1) for x in (-.77, -.02, .03, .77)]; [hako_((X0, Y1 - .045, zz), (1.62, .055, .055), ki, .1) for zz in (1.16, 1.62, 2.08)]; [hako_((X0 + sx * (.98 - .03 * abs(k - 2)) + k * .05 * sx, Y1 - .07, 1.58), (.055, .05, 1.12), nuno_("ms_katen", "#A8642C", "#8A4C1E", 200), .45) for sx in (-1, 1) for k in range(4)]; hako_((X0, Y1 - .08, 2.16), (2.35, .02, .03), al, .3)
        for k, tx in enumerate(("ラーメン", "カレー", "お茶", "おにぎり", "ソーダ")): x = .55 + k * .17; hako_((x, Y1 - .006, 1.78 + .01 * (k % 2)), (.115, .004, .50), zu, .01, (0, .012 * (k % 3 - 1), 0)); [moji(ch, (x, Y1 - .009, 1.78 + (len(tx) / 2 - j - .5) * .10), .085, pmat("ms_aka", "#B0301E", .7) if k % 2 == 0 else su) for j, ch in enumerate("｜" if ch == "ー" else ch for ch in tx)]
        tokei_("70", (1.75, Y1 - .03, 1.90), .16, ki); C = V3((1.35, Y1 - .30, 0)); hako_(C + V3((0, 0, .45)), (1.30, .42, .90), ki, .03); hako_(C + V3((0, -.01, .915)), (1.40, .48, .035), pmat("ms_dai70", "#C9A878", .4, .1, 9), .1)
        T = C + V3((-.42, -.04, .933)); kd = X.mat("ie_denwa2", "#17181A", .22, coat=.4); hako_(T + V3((0, 0, .04)), (.19, .21, .08), kd, .3); maru(T + V3((0, -.06, .088)), .058, .014, X.mat("ms_daia", "#E9E4D6", .4), (.45, 0, 0)); hako_(T + V3((0, .03, .135)), (.23, .038, .034), kd, .45); [fsphere(f"jw70{s}", .034, T + V3((s * .10, .03, .118)), kd, (1, 1, .8)) for s in (-1, 1)]; [maru(C + V3((.02 + .075 * k, -.02, .933 + .035)), .030, .07, X.mat("wkY" + str(k % 2), ("#3E6B5A", "#CFC8B6")[k % 2], .35)) for k in range(6)]; hako_(C + V3((.50, .04, .933 + .10)), (.20, .14, .20), pmat("ms_raji7", "#B4452E", .35, .04), .15); maru(C + V3((.46, -.034, .933 + .11)), .055, .01, pmat("ms_spk7", "#2A2624", .6), (math.pi / 2, 0, 0)); X.bou(C + V3((.57, .04, 1.13)), C + V3((.72, .06, 1.40)), .003, al)
        S = V3((-2.45, 2.55, 0)); [oku_taku(p, era, r) for p, r in (((-1.95, 1.75, 0), .12),)]
        shp = X.mat("ms_kasa70", "#1E5A40", .35, coat=.5); [(X.cyl((x, y, z_ + .08), .27, .16, shp, 64, 0, .06), X.cyl((x, y, z_ + .002), .262, .004, hikaru("ms_kasaU", "#FFE0AE", 5), 64), X.bou((x, y, z_ + .15), (x, y, H), .005, X.mat("ms_cord", "#1E1A17", .6))) for x, y, z_ in ((0, 0, 1.98), (-1.95, 1.75, 1.92))]
        L = [shoumei((0, 0, 1.96), (0, 0, 0), 46, "#FFD8A0", .46), shoumei((-1.95, 1.75, 1.90), (-1.95, 1.75, 0), 26, "#FFD09A", .46), shoumei((X0, Y1 - .15, 1.6), (X0, 0, .8), 5, "#E08A5A", 1.4, .8), shoumei((1.4, 2.0, 2.35), (1.4, 3.3, 1.3), 18, "#FFDDAE", .7), shoumei((-1.6, -3.2, 2.2), (0, 0, .9), 46, "#FFDDB4", 1.5), shoumei((1.7, -1.6, 2.3), (0, 0, .9), 24, "#FFE6C8", 1.3), shoumei((0, .4, 2.45), (0, .4, 0), 22, "#FFE3BE", 4.0)]
    elif era == "94":
        # 天井の蛍光灯の列・ブラウン管のテレビ・観葉植物・牌の額・ジュースの冷蔵庫・ホワイトボードの成績
        fl_ = hikaru("ms_keikou", "#F0F6FF", 5.5); [(hako_((x, y, H - .02), (1.25, .30, .05), X.mat("ms_kigu", "#EDEDE8", .4), .1), [hako_((x, y + s * .07, H - .050), (1.15, .030, .020), fl_, .4) for s in (-1, 1)]) for x in (-1.3, 1.3) for y in (-1.6, .2, 2.0)]
        tokei_("94", (.0, Y1 - .03, 2.05), .17, X.mat("ms_tkw", "#2B4F7A", .4)); [(hako_((x, Y1 - .02, 1.62), (.44, .03, .56), ki, .05), setattr(X.face(c, (x, Y1 - .055, 1.62), (0, -1, 0), (0, 0, 1), 1.25), "name", "gaku")) for x, c in ((-.95, "z7"), (-.38, "p1"))]
        T = V3((1.05, Y1 - .34, 1.70)); hako_(T + V3((0, .10, -.02)), (.62, .52, .03), ki, .1); hako_(T + V3((0, .02, .24)), (.56, .44, .46), X.mat("ms_tvk", "#25282B", .45), .08); o = fsphere("tvg", .26, T + V3((-.03, -.165, .26)), hikaru("ms_tvg", "#7FB0E0", 1.1), (.80, .18, .62)); [hako_(T + V3((.235, -.206, .33 - .06 * k)), (.03, .01, .03), X.mat("ms_tvb", "#8A9095", .4), .2) for k in range(4)]
        F = V3((2.35, Y1 - .40, 0)); hako_(F + V3((0, .04, .85)), (.66, .58, 1.70), X.mat("ms_rz", "#E6E8E6", .3), .03); hako_(F + V3((0, -.255, .90)), (.56, .01, 1.36), hikaru("ms_rzg", "#DCEFFA", 1.3), .02); [maru(F + V3((-.22 + .11 * k, -.275, .36 + .32 * j)), .034, .19, X.mat("ms_can" + str((k + j) % 4), ("#D8432E", "#2E8A5A", "#3466B0", "#E9B92E")[(k + j) % 4], .3)) for j in range(4) for k in range(5)]; [hako_(F + V3((0, -.275, .255 + .32 * j)), (.56, .06, .012), al, .2) for j in range(4)]
        [oku_taku(p, era, r) for p, r in (((-2.05, 1.95, 0), -.08), ((2.15, 1.35, 0), .06))]; ph_ok() and ph_model("ue94", "potted_plant_02", V3((-2.75, Y1 - .35, 0)), .6, 1.3)
        L = [shoumei((x, y, H - .08), (x, y, 0), 21, "#F2F6FF", 1.1, .3) for x in (-1.3, 1.3) for y in (-1.6, .2, 2.0)] + [shoumei((0, -3.4, 2.1), (0, 0, .9), 38, "#FFF0DC", 1.6), shoumei((0, 0, 2.4), (0, 0, 0), 20, "#FFF6E8", .9)]
    else:
        # 木の格子の壁・間接の灯り・うすいテレビ・受付のカウンター・黒い傘の灯り
        for k in range(22): hako_((-2.9 + k * .125, Y1 - .03, 1.45), (.045, .05, 2.2), ki, .1)
        hako_((-1.55, Y1 - .005, 1.45), (2.75, .008, 2.2), hikaru("ms_kansetu", "#FFC78A", .8), .01); tokei_("00", (.45, Y1 - .03, 1.98), .15, X.mat("ms_tkk", "#23272A", .4)); T = V3((1.60, Y1 - .05, 1.75)); hako_(T, (1.10, .05, .64), X.mat("ms_tvk2", "#15181A", .3), .1); hako_(T + V3((0, -.027, 0)), (1.05, .004, .59), hikaru("ms_tvg2", "#3F88B8", .8), .01); hako_(T + V3((-.2, -.030, -.08)), (.45, .004, .24), hikaru("ms_tvg3", "#4FB08A", .9), .05)
        C = V3((1.75, Y1 - .45, 0)); hako_(C + V3((0, 0, .50)), (1.9, .50, 1.0), ki, .02); hako_(C + V3((0, -.02, 1.02)), (2.0, .60, .045), X.mat("ms_ct", "#E9E6DE", .25, coat=.4), .2); hako_(C + V3((.45, 0, 1.17)), (.34, .03, .24), X.mat("ms_pc", "#22262A", .4), .1); hako_(C + V3((-.45, 0, 1.10)), (.20, .14, .11), X.mat("ms_ty", "#D8432E", .4), .15)
        [oku_taku(p, era, r) for p, r in (((-2.0, 1.75, 0), .08), ((2.15, .95, 0), -.06))]; ph_ok() and ph_model("ue00", "potted_plant_02", V3((.42, Y1 - .40, 0)), .3, 1.4)
        sk = X.mat("ms_kasa00", "#1D2124", .4, coat=.3); [(X.cyl((x, y, z_ + .05), .24, .10, sk, 64, 0, .16), X.cyl((x, y, z_ + .001), .23, .004, hikaru("ms_kasaU0", "#FFF0D8", 6), 64), X.bou((x, y, z_ + .10), (x, y, H), .004, sk)) for x, y, z_ in ((-2.0, 1.75, 1.90), (2.15, .95, 1.90))]; [hako_((x, y, H - .004), (.12, .12, .01), hikaru("ms_dl", "#FFF2DC", 7), .3) for x in (-1.9, -.7, .7, 1.9) for y in (-1.8, -.4, 1.0, 2.5)]
        L = [shoumei((x, y, H - .03), (x, y, 0), 13, "#FFF0DA", .35) for x in (-1.3, 1.3) for y in (-1.8, .2, 2.4)] + [shoumei((-1.55, Y1 - .25, .3), (-1.55, Y1, 1.6), 10, "#FFB870", 2.4, .1), shoumei((0, -3.4, 2.1), (0, 0, .9), 40, "#FFF0DC", 1.6), shoumei((0, 0, 2.42), (0, 0, 0), 26, "#FFF8EC", .9)]
    [wakizukue((0, 0, 0), s, era) for s in (1, 2, 3)]; MISEL[era] = [(o, o.data.energy) for o in L]
def mise(era, ji_=8.2, k=1.0):
    """雀荘を出す。k＝店の灯りの強さ"""
    dasu(era); jikoku(era, ji_); [setattr(o.data, "energy", e * k) for o, e in MISEL[era]]
tateru("ie", heya_ie, "#5A4632", .16); tateru("70", lambda: heya_mise("70"), "#5A4430", .14); tateru("94", lambda: heya_mise("94"), "#8A8F92", .20); tateru("00", lambda: heya_mise("00"), "#8A857C", .18)
_pc = os.environ.get("PAI_CACHE", "")      # 牌の形の作り置き（あれば読む。1枚0.8秒の読み込みを省くだけで、形は同じ）
if _pc and os.path.exists(_pc):
    with bpy.data.libraries.load(_pc) as (_f, _t): _t.meshes = [n for n in _f.meshes if n.startswith("t_") and n[2:] not in X._T]
    for _m in _t.meshes: _m.use_fake_user = True; X._T[_m.name[2:]] = _m
elif _pc:
    for _c in sorted(f[:-4] for f in os.listdir(X.T3) if f.endswith(".glb")): X.tile_mesh(_c)
    bpy.data.libraries.write(_pc, set(X._T.values()), fake_user=True); print("PAI", len(X._T)); sys.exit(0)
MOTO |= {o.name for o in bpy.data.objects}; MESH0 |= {m.name for m in bpy.data.meshes}; CURVE0 |= {c.name for c in bpy.data.curves}
# ================= 場面の道具 =================
Kv = SM; TWm, TLm, TTm = X.TW * SM, X.TL * SM, X.TT * SM; T0_ = TOPM
class Kire(tuple):
    """場面の中で、絵を切りかえる所（2つ以上）。検査は、切ったあとを別の場面として見る"""
    def __le__(s, u): return sum(u >= x for x in s)
KIRE = {}
def cam2(A, B, q, fs=7.0):
    """カメラを A から B へ（それぞれ 場所・見る所・レンズ）"""
    q = max(0.0, min(1.0, q)); cam_(V3(A[0]).lerp(V3(B[0]), q), V3(A[1]).lerp(V3(B[1]), q), lerp_(A[2], B[2], q), fs)
def hai(n, c, p, rot=(math.pi, 0, 0), k=1.0): o = X.tile(c, p, rot, SM * k); o.name = n; return o
def muki(o, M): o.rotation_euler = M.to_euler(); return o
def yama_(s, n1, n2, y=-.285, tag="y", nashi=()):
    """席 s の前の山（下の段 n1 枚・上の段 n2 枚。左から）。背が上"""
    for j, n in enumerate((n1, n2)):
        for i in range(n):
            if (i, j) not in nashi: hai(f"{tag}{s}_{i}_{j}", "z5", V3((0, 0, T0_)) + Rz(s) @ V3(((i - 8) * TWm * 1.01, y, TTm * (j + .5))), (math.pi, 0, s * math.pi / 2))
def seki(s, x, y, z): return V3((0, 0, T0_)) + Rz(s) @ V3((x, y, z))      # 席 s から見た場所 → 世界（z は卓の面から）
def te_(x, y, z): return TB(x, y, T0_ + z)
def akaku(o, k=1.0, tag="aka"):
    """赤く光る牌（すけた赤いおおい＋灯り）"""
    m = X.mat("akahikari", "#E00A00", .4, .9); b = m.node_tree.nodes["Principled BSDF"].inputs; b["Alpha"].default_value = .45; q = X.box((0, 0, 0), (X.TW * 1.07, X.TL * 1.06, X.TT * 1.10), m, bev=.02, par=o); q.name = tag; q.scale = (k,) * 3; return q
def jibun(i):
    """自分の目で見る絵: 自分の頭と胴は映さない（手と腕だけが、画面の下から入る。胴は、カメラのうしろ）"""
    B = PEOPLE[NM[i]]["body"]; vis([x for k in ("head", "torso", "collar") for x in _kids(B[k])], False)
def modosu():
    """かくした頭と胴を、毎コマ始めに戻す"""
    for i in range(4): B = PEOPLE[NM[i]]["body"]; vis([x for k in ("torso", "collar") for x in _kids(B[k])] + [x for x in UDE0 if x.name in UDE0N] + migiude() + [B["head"]] + [x for x in _kids(B["head"]) if x.name in ATAMA[i]], True)
UDE0 = [x for k in ("ua", "fa", "eb", "shd", "hand", "slv") for x in _kids(PEOPLE[NM[0]]["body"]["L"][k])]; UDE0R = [x.name for k in ("ua", "fa", "eb", "shd", "hand", "slv") for x in _kids(PEOPLE[NM[0]]["body"]["R"][k]) if not x.hide_render]; UDE0N = {x.name for x in UDE0 if not x.hide_render}; migiude = lambda: [o for o in map(bpy.data.objects.get, UDE0R) if o]      # 自分の左腕（画面の外へおろした時に映さない）
ATAMA = [{x.name for x in _kids(PEOPLE[NM[i]]["body"]["head"]) if not x.hide_render} for i in range(8)]
def nagaude(w, moto, hada=.115):
    """自分の目で見る絵の、右手（手首 w・場所は卓の面から）。**袖が、画面の外の moto まで1本でつながる**ので、肩や腕の付け根が写らない（2026-12-27 ユーザーの指摘「腕の付け根が写っていて、ちょっと怖い」）。手は体の部品の写し。体のほうの腕は消す"""
    vis([x for x in UDE0 if x.name in UDE0N] + migiude(), False); A = PEOPLE[NM[0]]["body"]["R"]; h = A["hand"]; sk, sd = h.data.materials[0], A["slv"].data.materials[0]; a, b = seki(0, *w), seki(0, *moto); d = (a - b).normalized(); L = (a - b).length
    e = add(bpy.data.objects.new("nagaude", None)); e.location = a; e.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
    for i, o in enumerate([h, *h.children]):
        if o.name not in UDE0R: continue
        c = add(bpy.data.objects.new(f"nagate{i}", o.data)); c.parent = e; c.matrix_local = Matrix.Diagonal((*h.scale, 1)) if o is h else Matrix.Diagonal((*h.scale, 1)) @ o.matrix_parent_inverse @ o.matrix_basis
    for n, r, y0, y1, m in (("hada", .0265, 0, hada + .02, sk), ("sode", .043, hada, L, sd)): o = X.cyl((0, -(y0 + y1) / 2, 0), r, y1 - y0, m, 40, 0); o.rotation_euler = (math.pi / 2, 0, 0); o.parent = e; o.name = "naga" + n
    return e
def chabu():
    """手積みの低い卓: 木のわくと、緑の布"""
    k = SM / .5; wd = pmat("ch_ki", "#84532C", .42, .28, 14, .3, dark="#5A3419")
    oku_(lambda: (X.box((0, 0, -.16), (4.15, 4.15, .24), wd, bev=.07), X.box((0, 0, -.02), (3.62, 3.62, .06), nuno_("ch_nuno", "#1F7A56", "#17654A", 40, .5), bev=.02), [X.box((sx * 1.75, sy * 1.75, -.8), (.26, .26, 1.1), wd, bev=.04) for sx in (-1, 1) for sy in (-1, 1)]), (0, 0, T0_), k)
def isuza(i, s, era, face="n", hands=None, back=0.0, **k):
    """雀荘のいすに座る"""
    B = suwaru(i, s, face, hands, back=back, stool=False, **k); e = isu_((0, 0, 0), s, era, back); return B, e
def mae_isu(i, s, era, face, hands, lean=.30, yoru=.10, **k):
    """いすごと卓へ寄って、前かがみで座る（短い腕でも、牌に手が届く）"""
    B = PEOPLE[NM[i]]["body"]; o = B.get("lean_max"); B["lean_max"] = lean
    try: suwaru(i, s, face, tuple(None if h is None else V3(h) - V3((0, yoru, 0)) for h in hands), back=-yoru, stool=False, **k)
    finally: B.pop("lean_max") if o is None else B.__setitem__("lean_max", o)
    isu_((0, 0, 0), s, era, -yoru)
def mokume(nm, c, c2):
    """初めのころの卓の、木目の側面（つやは弱く）"""
    m = bpy.data.materials[nm]; nt, bs = nd(m); L = nt.links
    if "mok" in nt.nodes: return
    g = nt.nodes.new("ShaderNodeTexCoord"); p = nt.nodes.new("ShaderNodeMapping"); p.inputs["Scale"].default_value = (3, 3, 26); n = nt.nodes.new("ShaderNodeTexNoise"); n.name = "mok"; n.inputs["Scale"].default_value = 2.2; n.inputs["Detail"].default_value = 9; n.inputs["Distortion"].default_value = .35; r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .65; r.color_ramp.elements[0].color = hexc(c2); r.color_ramp.elements[1].color = hexc(c)
    L.new(g.outputs["Object"], p.inputs[0]); L.new(p.outputs[0], n.inputs["Vector"]); L.new(n.outputs["Fac"], r.inputs["Fac"]); L.new(r.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .55; bs.inputs["Coat Weight"].default_value = .08
# ================= te 昔は、裏返す → 混ぜる → 積む =================
TE_A, TE_C = .420, .600      # 「混ぜるのも」「積むのも」の頭
KIRE["te"] = Kire((TE_A, TE_C)); TE_S = 3.258
FUDA3D["te"] = [("裏返す", (.0, .20, T0_ + .10), .05, .40), ("混ぜる", (0, 0, T0_ + .12), .43, .59), ("17枚ずつ、2段に積む", (0, .285, T0_ + .12), .62, .98)]
TE_TOME = ((.150, -.245), (.070, -.175), (.175, -.160), (.085, -.255)); TE_T = (.045, .135, .225, .315)      # 手が裏返す所（席から見た、右手の場所）と、その時刻
TE_SAGE = (0, .055, 0, .055)      # 左右の人は、少し手前（画面のはしに、大きな頭が入らないように）
def _te_ura():
    """どの牌を、いつ裏返すか（1度だけ決める）"""
    if not hasattr(_te_ura, "r"):
        PP, QQ, _ = KG.butsuri(arg("--home", "")); L = []
        for i in range(136):
            p = V3([float(v) for v in PP[0][i]]); C = [((V3((*(Rz(s) @ V3((sx * x, y - TE_SAGE[s], 0))).to_2d(), 0)) - V3((p.x, p.y, 0))).length, j, s, sx, x, y) for s in range(4) for sx in (1, -1) for j, (x, y) in enumerate(TE_TOME)]; d, j, s, sx, x, y = min(C); L.append((TE_T[j] + .012 + .55 * d * (.6 + .4 * ((i * 37) % 10) / 10), Rz(s) @ V3((sx, 0, 0))) if d < .068 else None)
        _te_ura.r = L
    return _te_ura.r
def _te_te(s, sx, u):
    """裏返す手: 1か所ずつ、外へ払うように動く → 混ぜる手（home_sim）の始めの場所へ"""
    import home_sim as HS
    K = [(-.03, TE_TOME[0][0], TE_TOME[0][1] - TE_SAGE[s], .055)]
    for (x, y), t in zip([(a, b - TE_SAGE[s]) for a, b in TE_TOME], TE_T): K += [(t - .010, x - .030, y - .012, .048), (t + .036, x + .032, y + .008, .050)]
    h = HS.hand(s, sx, 0); K.append((9, *K[-1][1:])); k = max(j for j in range(len(K) - 1) if u >= K[j][0]) if u >= K[0][0] else 0; a, b = K[k], K[k + 1]; q = ease((u - a[0]) / (b[0] - a[0])); up = .022 * math.sin(math.pi * q) if k % 2 == 0 else 0; return sx * lerp_(a[1], b[1], q), lerp_(a[2], b[2], q), lerp_(a[3], b[3], q) + up
def s_te(u):
    import home_sim as HS
    t = u * TE_S; ie(u, t, .0, 7.55 + u * .02); chabu(); PP, QQ, _ = KG.butsuri(arg("--home", ""))
    if u < TE_C:
        f = max(0.0, (u - TE_A) * TE_S * 30 * 1.25); P, Q = KG.koma_(PP, QQ, f); L = _te_ura()
        for i in range(136):
            p = V3([float(v) for v in P[i]]); p.z += T0_ - (HS.TOP if P[i][2] > .5 else 0); a = 0.0
            if L[i]: a = math.pi * (1 - ease(sg(u, L[i][0], L[i][0] + .055)))
            o = hai(f"m{i}", SK.C34[i // 4], p); M = Q[i].to_matrix(); y = M @ V3((0, 1, 0)); d = 1 if L[i] and (V3((0, 0, 1)).cross(y)).dot(L[i][1]) > 0 else -1; o.rotation_euler = (Matrix.Rotation(d * a, 3, y) @ M).to_euler(); o.location.z += abs(math.sin(a)) * (TWm / 2 - TTm / 2 + .012)
        for s in range(4):
            if u < TE_A: hs = [te_(*_te_te(s, sx, u)) for sx in (1, -1)]
            else: ts = f / 30; hs = [te_(*HS.hand(s, sx, ts), .062) for sx in (1, -1)]
            maekagami(s, s, ("n", "smile", "smile", "n")[s] if u < TE_A else ("smile", "n", "joy", "smile")[s], hs, fz=FZ, lean=((.30, .10, .26, .10) if u < TE_A else (.05, .20, .16, .20))[s], yoru=((.20, .03, .17, .03) if u < TE_A else (-.06, .13, .15, .13))[s], nod=.12 + .02 * math.sin(t * 5 + s), turn=.06 * math.sin(t * 2.4 + s * 2))
        if u < TE_A: jibun(0); cam2(((.05, -.42, 1.56), (.0, .085, .80), 52), ((-.03, -.36, 1.50), (.0, .085, .80), 52), u / TE_A, 8)
        else: cam2(((-.10, -1.40, 2.46), (0, -.02, .80), 66), ((.16, -1.36, 2.46), (0, -.02, .80), 70), sg(u, TE_A, TE_C), 8)
        return
    # 自分の目線: 17枚の列を、両手ではさんで持ち上げ、もう1列の上へ。向かいと左右の人も、少しずつおくれて同じことをする
    v = (u - TE_C) / (1 - TE_C); e_ = 8.5 * TWm + .016; L = {0: (.24, .74), 2: (.10, .60), 3: (.34, .88), 1: (.02, .46)}
    for s, (a, b) in L.items():
        q = ease(sg(v, a, b)); z = lerp_(0, TTm, ease(min(1, q * 2.4))) + .034 * math.sin(math.pi * q); y = lerp_(-.345, -.285, ease(sg(q, .25, .92)))
        for i in range(17): x = (i - 8) * TWm * 1.01; r = (math.pi, 0, s * math.pi / 2); hai(f"sita{s}_{i}", "z5", seki(s, x, -.285, TTm / 2), r); hai(f"ue{s}_{i}", "z5", seki(s, x, y, TTm / 2 + z), r)
        pat = .012 * math.sin(math.pi * sg(v, b + .02, b + .14)); hz = TTm * .7 + z + .014; maekagami(s, s, "joy" if v > b and s else "smile" if s == 2 else "n", (te_(e_ - pat, y - .006, hz), te_(-e_ + pat, y - .006, hz)), fz=FZ, yoru=.12 if s else .06, lean=.24, nod=.14, turn=(0, .10, 0, -.10)[s])
    jibun(0); cam2(((.10, -.62, 1.44), (-.012, .055, .82), 49), ((-.01, -.59, 1.42), (-.002, .055, .82), 50), ease(v), 9)
# ================= te_ng 時間がかかる・仕込む =================
TN_C = .325; KIRE["te_ng"] = Kire((TN_C,)); FUDA3D["te_ng"] = [("1回に、何分も", (.40, 1.80, FZ + 1.72), .06, .31), ("ほしい牌を、自分の山へ", (0, .262, T0_ + .08), .36, .95)]
TN_SEKI = (4, 9, 12, 14)      # 仕込んだ牌の場所（自分の山の、上の段。右から数えて置く）
def s_te_ng(u):
    t = u * 2.566
    if u < TN_C:
        v = u / TN_C; q = v * v * (3 - 2 * v) * .7 + v * .3; ie(u, t, ease(v), 7.60 + 2.9 * q); chabu()
        for s, n in ((2, 17), (1, 17), (3, 17)): yama_(s, n, int(4 + s * 2))
        for i, s in ((1, 1), (2, 2), (3, 3)): r = .020 * math.sin(v * 7 + i * 2); maekagami(i, s, "worry" if i == 2 else "n", (te_(.11 + r, -.32, .055 + abs(r) * .8), te_(-.11 + r, -.32, .055 + .016 - abs(r) * .8)), fz=FZ, yoru=.08, nod=.12, turn=.10 * math.sin(v * 3 + i))
        cam2(((-.10, -1.40, 1.32), (.22, 1.9, 1.58), 104), ((-.04, -1.22, 1.33), (.22, 1.9, 1.60), 108), v, 9); return
    v = (u - TN_C) / (1 - TN_C); ie(u, t, 1.0, 10.5 + .02 * v); chabu(); y1 = .300; h = TTm; yama_(1, 17, 12); yama_(3, 17, 9)
    for i in range(17): hai(f"si{i}", "z5", ((i - 8) * TWm * 1.01, y1, T0_ + h / 2))
    for i in range(10): o = hai(f"su{i}", "z7" if i in TN_SEKI else "z5", ((i - 8) * TWm * 1.01, y1, T0_ + h * 1.5)); i in TN_SEKI and akaku(o, 1, f"aka{i}")
    rd = random.Random(4)
    for i in range(44): a, r = i * 2.4, .026 * math.sqrt(i + .6); hai(f"yb{i}", "z5", (r * math.cos(a) * 1.15, -.05 + r * .80 * math.sin(a), T0_ + h / 2), (math.pi, 0, rd.uniform(0, 6)))
    # 中を2枚: 牌の山から引きぬいて、表をちらっと見て、伏せて、自分の山へ
    W = []; HP0 = V3((.17, .20, T0_ + .06)); hp = None
    for j, (a, b, tx) in enumerate(((.0, .44, 10), (.54, .97, 11))):
        w = sg(v, a, b); p0 = V3(((.05, -.04)[j], (.075, .055)[j], T0_ + h * .5)); pm = V3(((-.02, .02)[j], .215, T0_ + .118)); p1 = V3(((tx - 8) * TWm * 1.01, y1, T0_ + h * 1.5)); q1, q2 = ease(sg(w, .0, .30)), ease(sg(w, .52, .92)); p = p0.lerp(pm, q1).lerp(p1, q2) + V3((0, 0, .035 * math.sin(math.pi * q2))); o = hai(f"naka{j}", "z7", p); ang = lerp_(math.pi, math.radians(56), q1) if q2 <= 0 else lerp_(math.radians(56), -math.pi, q2); o.rotation_euler = (ang if q2 <= 0 else lerp_(math.radians(56), math.pi, q2), 0, lerp_((.5, -.7)[j], 0, q1)); akaku(o, .001 + .999 * ease(sg(w, .10, .30)), f"akan{j}")
        g = V3((0, .034, .012)); W.append((a, b, p + g))
    a0, b0, h0 = W[0]; a1, b1, h1 = W[1]; q = ease(sg(v, b0 - .035, a1 + .03)); hw = h0.lerp(h1, q) + V3((0, 0, .03 * math.sin(math.pi * q))); hw = hw if v < b1 else hw
    X.point(hw + V3((0, -.09, .03)), .55, "#FF4A30", .04)
    loc = lambda p: te_(-p.x, -p.y, p.z - T0_)
    maekagami(2, 2, "smile", (te_(.20, -.30, .055), loc(hw)), fz=FZ, yoru=.17, lean=.24, nod=.10 + .04 * math.sin(v * 6), turn=.34 * ease(sg(v, .28, .40)) - .55 * ease(sg(v, .60, .72)) + .30 * ease(sg(v, .88, 1)))
    for i in (1, 3): r_ = .014 * math.sin(v * 8 + i); maekagami(i, i, "n", (te_(.11 + r_, -.315, .055 + r_ * .5), te_(-.10 + r_, -.315, .055 - r_ * .5)), fz=FZ, yoru=.08, nod=.18)
    cam2(((-.34, -.60, 1.33), (.03, .27, .90), 58), ((-.24, -.52, 1.30), (.05, .27, .90), 60), ease(v), 6)
# ================= han_ng 半自動卓: 積むのは、まだ手 =================
FUDA3D["han_ng"] = [("積むのは、まだ手", (0, .262, T0_ + .10), .35, .97)]
def _hakobu(s, k, n0, u, a, b, src):
    """席 s の人が、2枚（たて1組）を牌の海から取って、山の n0 番目に置く。返すのは手の場所（席の座標）"""
    w = sg(u, a, b); q = ease(sg(w, .22, .86)); p0 = V3((*src, 0)); p1 = V3(((n0 - 8) * TWm * 1.01, -.262, 0)); p = p0.lerp(p1, q) + V3((0, 0, .055 * math.sin(math.pi * q))); r = lerp_((.6, -.5, .4, -.7)[s] + k, 0, ease(min(1, q * 1.4)))
    for j in (0, 1): hai(f"hk{s}_{k}_{j}", "z5", seki(s, p.x, p.y, p.z + TTm * (j + .5)), (math.pi, 0, s * math.pi / 2 + r))
    dn = ease(sg(w, 0, .22)); up = ease(sg(w, .86, 1)); return p + V3((.012, -.030, .050 + .045 * (1 - dn) + .030 * up))
def s_han_ng(u):
    t = u * 1.54; mise("70", 8.35); handai(); b = bpy.data.materials["aka70"].node_tree.nodes["Principled BSDF"].inputs; b["Roughness"].default_value = .62; b["Coat Weight"].default_value = .06; rd = random.Random(7); ue = {0: 11, 1: 8, 2: 7, 3: 10}
    for s in range(4): yama_(s, ue[s], ue[s], -.262)
    n = 0
    for i in range(80):
        a, r = i * 2.4, .0205 * math.sqrt(i + 1.0); x, y, th = r * math.cos(a), r * math.sin(a), rd.uniform(0, 6)
        if n < 54 and r > .02: hai(f"um{i}", "z5", (x, y, T0_ + TTm / 2), (math.pi, 0, th)); n += 1
    for i, s in ((0, 0), (1, 1), (2, 2), (3, 3)):
        if s in (1, 3): r_ = .010 * math.sin(t * 6 + s); mae_isu(i, s, "70", "n" if u < .5 else "worry", (te_(.10 + r_, -.292, .058), te_(-.13 - r_, -.292, .058)), lean=.22, yoru=.12, nod=.14); continue
        f = (.04, .12, .0, .18)[s]; A = ((-.12 + f, .40 + f), (.40 + f, .92 + f)); H = [_hakobu(s, k, ue[s] + k, u, a, b, ((-.02 + .05 * k), -.125 + .03 * k)) for k, (a, b) in enumerate(A)]; q = ease(sg(u, A[0][1] - .06, A[1][0] + .06)); h = H[0].lerp(H[1], q); mae_isu(i, s, "70", "n" if u < .45 + .06 * i else "worry", (te_(*h), te_(-.15, -.315, .052)), lean=(.26, .20, .26, .20)[s], yoru=(.10, .06, .10, .06)[s], nod=.14 + .10 * ease(sg(u, .55, .85)), turn=.05 * math.sin(u * 4 + i))
    bpy.context.view_layer.update()
    for i in (2,):
        w = ease(sg(u, .62, 1.0)); M = PEOPLE[NM[i]]["body"]["head"].matrix_world; d = (M.to_3x3() @ V3((0, 1, 0))).normalized(); d = (d + V3((0, 0, -.45)) if i != 2 else d + V3((.75, 0, -.2))).normalized(); m = X.mat("tameiki", "#FFFFFF", .9, .4); [setattr(X.tama(M.translation + d * (.19 + .10 * w + .05 * j) + V3((0, 0, -.03 - .02 * j)), (.026 - .005 * j) * max(.001, w), m, (1.2, 1, .85)), "name", f"iki{i}_{j}") for j in range(3)]
    jibun(0); cam2(((-.10, -.56, 1.46), (.0, .055, .80), 56), ((.02, -.62, 1.49), (.0, .075, .83), 50), ease(u), 9)
# ================= zen 山まで、積んで出す卓 =================
ZE_C = .470; KIRE["zen"] = Kire((ZE_C,)); FUDA3D["zen"] = [("山が、上がってくる", (0, -.262, T0_ + .12), .50, .97)]
def s_zen(u):
    t = u * 3.316; mise("70", 8.6); up = [1 - ease(sg(u, .476 + .010 * i, .680 + .010 * i)) for i in range(4)]; r, B = taku_(sage=up, furui=True); mokume("kt_body#B98A52", "#A8743E", "#6E431F"); q = ease(sg(u, .22, .40)); dk = X.mat("kuti", "#0B0A09", .9)
    for s in range(4): o = X.box(seki(s, 0, -.262, .0052), (17 * TWm + .012, .046, .004), dk, (0, 0, s * math.pi / 2), 0); o.name = f"kuti{s}"; o.scale = (1, max(.001, q), 1); X.point(seki(s, 0, -.262, -.0) + V3((0, 0, .035)), .35 * q, "#FFC878", .05)
    n = ease(sg(u, .54, .66)); g = lambda i: .02 * math.sin(t * 9 + i)
    if u < ZE_C:
        for i, s in ((0, 0), (1, 1), (2, 2), (3, 3)): isuza(i, s, "70", "n" if u < .28 else "wow", (te_(.13, -.44, .02), te_(-.13, -.44, .02)) if i != 1 else (te_(.10, -.42, .10 + g(1)), None), nod=.10 * q, turn=(0, .10, 0, -.10)[s] * math.sin(t * 2 + i))
        cam2(((1.45, -2.35, 2.02), (.0, .05, .95), 47), ((.92, -1.62, 1.86), (.0, .04, .88), 47), ease(u / ZE_C), 9); return
    v = (u - ZE_C) / (1 - ZE_C)
    for i, s in ((0, 0), (1, 1), (2, 2), (3, 3)):
        B_ = PEOPLE[NM[i]]["body"]; a0 = (te_(.13, -.44, .02), te_(-.13, -.44, .02)); a1 = (V3((.30 + g(i), -.70, 1.40)), V3((-.30 - g(i), -.70, 1.40))); isuza(i, s, "70", "wow", tuple(a.lerp(b, n) for a, b in zip(a0, a1)), back=.10 * n, tilt=.20 * n, nod=.10 - .10 * n, ashi=s in (1, 2))
    cam2(((.36, -.62, 1.02), (-.06, .0, .79), 38), ((.74, -.94, 1.40), (-.04, .06, .92), 38), ease(sg(v, .10, .95)), 8)
BA = {"te": s_te, "te_ng": s_te_ng, "han_ng": s_han_ng, "zen": s_zen}
# ================= ten_ng 点数は、口で聞くしかなかった =================
BO_IRO = [10000, 5000, 5000, 5000] + [1000] * 5 + [500, 500, 100, 100]; assert sum(BO_IRO) == 31200
def bo_(n, v, k=.078, f=1.45): o = TB_.bo(v, (0, 0, 0), k, f=f); o.name = n; [setattr(c, "name", f"{n}_{j}") for j, c in enumerate(list(o.children))]; return o
FUDA3D["ten_ng"] = [("点棒を、1本ずつ数える", seki(1, .02, -.33, .10), .10, .97)]
TEN_CAM = (((-.58, -.84, 1.66), (.27, .20, .93), 42), ((-.50, -.75, 1.62), (.28, .20, .93), 43))
def _kiku(u, a, b):
    """紫の人が、右の人のほうへ体を向けて、口に手をそえて聞く"""
    q = ease(sg(u, a, b)); return dict(turn=.62 * q, nod=.03), (te_(.13, -.42, .02).lerp(V3((.155, -.60, 1.27)), q), te_(-.13, -.42, .02))
def s_ten_ng(u):
    t = u * 2.101; mise("94", 7.4); taku_(furui=True, sage=[1] * 4); mokume("kt_body#B98A52", "#A8743E", "#6E431F")
    # 点棒: 右の山から1本ずつ、左へ数えて移す
    K, hx, hy, hz = 6, .11, -.335, .05; A = [.03 + .115 * k for k in range(K)]
    for i, v in enumerate(BO_IRO):
        x0 = .020 + .0155 * i; x1 = -.150 + .0155 * i; w = ease(sg(u, A[i] + .02, A[i] + .085)) if i < K else 0; o = bo_(f"bo{i}", v); o.location = seki(1, lerp_(x0, x1, w), -.285, .0035 + .018 * math.sin(math.pi * w)); o.rotation_euler = (0, 0, math.pi / 2 + math.pi / 2 + (.10 * math.sin(i * 5.1)) * (1 - w))
    P = [(-1, .02, 0)]      # 手: 取る → 置く → 次へ
    for k in range(K): P += [(A[k] + .02, .020 + .0155 * k, 0), (A[k] + .085, -.150 + .0155 * k, 0)]
    P += [(.80, -.02, .05), (9, -.02, .05)]; j = max(j for j in range(len(P)) if u >= P[j][0]); a, b = P[j], P[j + 1]; q = ease((u - a[0]) / (b[0] - a[0])); hx = lerp_(a[1], b[1], q); hz = lerp_(a[2], b[2], q) + .030 * math.sin(math.pi * q)
    k_ = ease(sg(u, .70, .84)); mae_isu(1, 1, "94", "n" if u < .72 else "worry", (te_(hx + .012, -.318, .050 + hz), te_(-.19, -.34, .045)), lean=.28, yoru=.13, nod=.24 - .20 * k_, turn=-.10 + .14 * math.sin(hx * 9) - .30 * k_)
    kw, H = _kiku(u, .02, .30); mae_isu(2, 2, "94", "wow" if u < .66 else "worry", H, lean=.20, yoru=.06, **kw)
    cam2(*TEN_CAM, ease(u), 8)
# ================= ten 点数が、数字で出る =================
TEN_A, TEN_B = .358, .574; KIRE["ten"] = Kire((TEN_A, TEN_B)); FUDA3D["ten"] = [("点棒を入れるだけ", (0, -.50, .80), .40, .56), ("4人の点数が、数字で出る", (0, -.47, .82), .62, .98)]
SOROE = [(v, a, n) for a, L in enumerate(((10000, 5000, 5000, 5000), (1000,) * 5, (500, 500), (100, 100))) for n, v in enumerate(L)]
def s_ten(u):
    t = u * 3.756; mise("94", 8.6); on = u >= TEN_B; taku_(led=(31200, 24300, 18500, 26000), on=on, sage=[1] * 4)
    bpy.context.view_layer.update(); e = next(o for o in bpy.data.objects if o.name.startswith("tslpkt0") and not o.hide_render); [bpy.data.objects.remove(o, do_unlink=True) for o in list(e.children) if o.name.startswith(("tboxkt0s", "tboxkt0d"))]      # 自分の箱は、はじめは空
    if u < TEN_A:      # ten_ng と同じ席・同じ向き。卓だけが新しい
        v = u / TEN_A; kw, H = _kiku(v, .05, .45); mae_isu(2, 2, "94", "wow" if v > .30 else "n", H, lean=.20, yoru=.06, **kw); q = ease(sg(v, .25, .75))
        mae_isu(1, 1, "94", "smile", (te_(.11, -.36, .06).lerp(te_(.05, -.44, .02), q) + V3((0, 0, .02 * math.sin(math.pi * q))), te_(-.13, -.42, .03)), lean=.22, yoru=.04, nod=.10 + .10 * q, turn=-.10); cam2(*TEN_CAM, ease(v), 8); return
    T0, DT, D = TEN_A + .012, .0105, .050
    for i, (n_, a, n) in enumerate(SOROE):      # 自分の点棒箱へ、手から、しゃらっと入る
        q = sg(u, T0 + DT * i, T0 + DT * i + D); p = TM.TK.bou_iti(a, n); r = (.9, -.7, .5, -1.1)[i % 4]
        if q <= 0: continue
        o = bo_(f"ib{i}", n_, .078 * ease(min(1, q * 4)), 1.2); o.location = p + V3((.03 * r * (1 - q), .02 * (1 - q), .105 * (1 - q * q))); o.rotation_euler = (0, 0, r * (1 - ease(q))); o.parent = e
    M = e.matrix_world; hq = sg(u, T0 - .01, T0 + DT * 13 + .01); out = ease(sg(u, T0 + DT * 13, T0 + DT * 13 + .07)); h = M @ (TM.TK.bou_iti(0, 2).lerp(TM.TK.bou_iti(3, 2), hq) + V3((-.050, -.020, .100))); h = h.lerp(V3((-.15, -.58, .74)), out)
    if not on: mae_isu(0, 0, "94", "smile", (te_(.15, -.66, -.15), te_(h.x, h.y, h.z - T0_)), lean=.12, yoru=-.06, nod=.26, turn=-.10)
    k_ = ease(sg(u, TEN_B + .01, TEN_B + .12)); mae_isu(2, 2, "94", "n" if u < TEN_B + .02 else "wow" if u < .74 else "joy", (te_(.13, -.42, .02).lerp(V3((.26, -.70, 1.34 + .012 * math.sin(t * 9))), k_), te_(-.13, -.42, .02).lerp(V3((-.26, -.70, 1.34 - .012 * math.sin(t * 9))), k_)), lean=.12, yoru=.06, nod=.10)
    for i in (1, 3): mae_isu(i, i, "94", "smile", (te_(.12, -.42, .03), te_(-.12, -.42, .03)), lean=.10, yoru=0, nod=.10)
    # 箱の底が、点棒を読む（青い光が、左から右へ走る）
    s = sg(u, .515, TEN_B); x = lerp_(-.17, .17, s); g = math.sin(math.pi * s) ** .5 if 0 < s < 1 else 0; o = X.box((x, -.128, .004), (.010, .060, .003), X.mat("yomu", "#5FE6FF", .4, 7), bev=.001); o.name = "yomu"; o.parent = e; o.scale = (max(.001, g),) * 3; X.point(M @ V3((x, -.128, .03)), .30 * g, "#6FE6FF", .02)
    fl = max(0, 1 - (u - TEN_B) / .10) if on else 0; X.point(M @ V3((0, .048, .10)), (.10 + .45 * fl) if on else 0, "#FF7A4A", .05)
    if not on: q = sg(u, TEN_A, TEN_B); cam2(((.76, -.98, 1.20), (.03, -.54, .80), 62), ((.66, -.99, 1.15), (.03, -.54, .77), 66), ease(q), 9); return
    c = M @ V3((0, .048, 0)); q = ease(sg(u, TEN_B, .80)); cam2((V3((.06, -1.22, 1.08)), c + V3((0, .03, .05)), 60), (V3((.0, -1.16 + .03 * sg(u, .80, 1), 1.02)), c + V3((0, .03, .012)), 73), q, 9)
# ================= hai_ng 4枚ずつ取る手間 =================
HN = (.400, .672); KIRE["hai_ng"] = Kire(HN); FUDA3D["hai_ng"] = [("4枚", (.10, -.20, T0_ + .10), .06, .39), ("また4枚", (-.10, -.20, T0_ + .10), .42, .66), ("まだ、つづく", (-.40, 0, T0_ + .16), .70, .98)]
TEH = ("m2", "p7", "s5", "z6", "p1", "m8", "z1", "s3", "m5", "p3", "s7", "z7", "m9"); TY = -.338      # 自分の手牌（まだ、ばらばらの順）・並べる所
def kara_(B): [bpy.data.objects.remove(o, do_unlink=True) for i in range(4) for o in list(B[f"yama{i}"].children_recursive)]
def te_hai(k): return ((k - 6) * TWm * 1.02, TY, TLm / 2)
def tatteru(s, n, tag="tm"): [hai(f"{tag}{s}_{k}", "z5", seki(s, *te_hai(k)), (math.pi / 2, 0, s * math.pi / 2)) for k in range(n)]
def yon(s, tag, codes, c0, k0, w):
    """席 s の人が、山の4枚（右から c0・c0+1 番目の2列）を取って、手前に立てて並べる。返すのは手の場所（席の座標）"""
    q = ease(sg(w, .18, .78)); r = ease(sg(w, .50, .86)); xa = (8 - c0 - .5) * TWm * 1.01; xb = (k0 + 1.5 - 6) * TWm * 1.02; P = V3((xa, -.262, 0)).lerp(V3((xb, TY + .016, .004)), q) + V3((0, 0, .062 * math.sin(math.pi * q)))
    for j in range(4):
        a, b = j % 2, j // 2; p = P + V3(((a - .5) * TWm * 1.01, 0, TTm * (b + .5))); z = V3(te_hai(k0 + j)); p = p.lerp(z, r) + V3((0, 0, .008 * math.sin(math.pi * r) * (1 + b))); hai(f"{tag}{j}", codes[j], seki(s, *p), (lerp_(math.pi, math.pi / 2, r), 0, s * math.pi / 2))
    dn = ease(sg(w, 0, .20)); up = ease(sg(w, .84, 1)); return V3((lerp_(P.x, xb, r) + .010, P.y - .034 - .012 * r, P.z + TTm * 2 + .022 + .05 * (1 - dn) + .025 * up))
def s_hai_ng(u):
    t = u * 2.502; mise("00", 6.2); r, B = taku_(led=(25000,) * 4); kara_(B); c = KIRE["hai_ng"] <= u; a, b = ((0, HN[0]), HN, (HN[1], 1))[c]; w = (u - a) / (b - a); g = lambda i: .008 * math.sin(t * 6 + i * 2)
    # もう取った列（右から0番で数える）。自分は3・4番、次は11・12番。左の人は、左の山の0・1番（親から順に、時計まわりに山がなくなる）
    gone0 = {0: {3, 4}, 1: set(range(3, 13)), 2: set(range(3, 17))}[c]; gone3 = {0: set(), 1: set(), 2: {0, 1}}[c]; no = lambda S: {(16 - x, j) for x in S for j in (0, 1)}
    yama_(0, 17, 17, -.262, nashi=no(gone0)); yama_(1, 17, 17, -.262); yama_(2, 17, 17, -.262); yama_(3, 17, 17, -.262, nashi=no(gone3))
    n_ = (0, 4, 8)[c]; [hai(f"jt{k}", TEH[k], seki(0, *te_hai(k)), (math.pi / 2, 0, 0)) for k in range(n_)]; tatteru(1, (0, 4, 8)[c]); tatteru(2, (0, 4, 8)[c]); tatteru(3, (0, 4, 4)[c])
    kao = lambda i: ("n", "n", "worry")[c]
    if c < 2:
        h = yon(0, "yo", TEH[n_:n_ + 4], (3, 11)[c], n_, sg(w, .02, .96)); mae_isu(0, 0, "00", "n", (te_(*h), te_(-.19, -.40, .03)), lean=.20, yoru=.06)
        for i in (1, 2, 3): mae_isu(i, i, "00", kao(i), (te_(.13 + g(i), -.375, .040), te_(-.13 - g(i), -.375, .040)), lean=.16, yoru=.06, nod=.14, turn=(0, .05, .0, -.05)[i] + .06 * math.sin(t * 1.4 + i))
        jibun(0); A = (((.05, -.76, 1.50), (.02, .03, .79), 56), ((.03, -.74, 1.47), (.02, .01, .79), 57)) if c == 0 else (((-.12, -.66, 1.40), (-.035, -.16, .79), 74), ((-.09, -.65, 1.38), (-.035, -.165, .79), 75)); cam2(*A, ease(w), 7); return
    # 左の人が取る番。みんな、待っている
    h = yon(3, "yo", ("z5",) * 4, 0, 4, sg(w, .10, 1.10)); mae_isu(3, 3, "00", "worry", (te_(*h), te_(-.17, -.39, .03)), lean=.24, yoru=.09, nod=.20, turn=-.10); mae_isu(2, 2, "00", "worry", (te_(.12 + g(2), -.375, .040), te_(-.12, -.375, .040)), lean=.16, yoru=.05, nod=.06, turn=-.55 * ease(sg(w, 0, .4)))
    mae_isu(1, 1, "00", "worry", (te_(.12, -.375, .040), te_(-.12, -.375, .040 + g(1))), lean=.16, yoru=.05, nod=.06); cam2(((.52, -.80, 1.52), (-.27, .13, .94), 41), ((.44, -.74, 1.49), (-.28, .12, .94), 41), ease(w), 8)
# ================= hai 13枚が、並んで出てくる =================
FUDA3D["hai"] = [("13枚が、並んで出てくる", (0, -.30, T0_ + .11), .42, .97)]
TEJ = ("m2", "m3", "m4", "m7", "p3", "p5", "p7", "s2", "s4", "s6", "z1", "z6", "z7")
YAY, FUY = -.245, -.342      # 配牌まで出す卓の、山のふたの場所・手牌のふたの場所（席の手前 −y）
def taku00(q=1.0, up=1.0, led=(25000,) * 4, C=(0, 0, 0), top=None, te=False):
    """配牌まで出す卓: 山は42列（84枚）。**せり上がる所のふたは、山と手牌の幅に、それぞれ合わせる**（17列分の長いふたは、この卓には無い。黒いすき間も出さない。2026-12-27 ユーザーの指定）。te＝伏せた配牌13枚×4も置く。C・top＝卓の場所と高さ"""
    r, B = taku_(led=led) if top is None else taku_(C, top=top, led=led); kara_(B); mae = set(bpy.data.objects.keys()); [bpy.data.objects.remove(o, do_unlink=True) for o in list(B["nuno"].children)[1:]]; su, fu = X.mat("sujiG", "#0F5C44", .95), X.mat("futaG", "#1A8560", .92)
    for s, n in enumerate((11, 11, 10, 10)):
        [hai(f"y{s}_{i}_{j}", "z5", seki(s, (i - (n - 1) / 2) * TWm * 1.01, YAY, TTm * (j + .5) - (1 - up) * .06), (math.pi, 0, s * math.pi / 2)) for i in range(n) for j in (0, 1)]
        for nm, y, w in (("yama", YAY, n * TWm * 1.01), ("te", FUY, 13 * TWm * 1.02)): a, b = (X.box(seki(s, 0, y, z), (w + d, TLm + d, .002), m, (0, 0, s * math.pi / 2), 0) for z, d, m in ((.0002, .014, su), (.0010, .008, fu))); a.name, b.name = f"suji{nm}{s}", f"futa{nm}{s}"      # ふたと、まわりの細いすじ
        te and [hai(f"tf{s}_{k}", "z5", seki(s, (k - 6) * TWm * 1.02, FUY, TTm * .5 + .0014), (math.pi, 0, s * math.pi / 2)) for k in range(13)]
    if top is not None:
        for o in [o for o in bpy.data.objects if o.name not in mae and o.parent is None]: o.location = o.location + V3(C) + V3((0, 0, top - T0_))
    return B
HAI_A, HAI_O = (.195, .415), (.665, .800)      # 伏せた13枚が、せり上がる割合・起こす割合
def okosu(q):
    """伏せた牌（q＝0）→ 自分のほうへ起こして、立てた牌（q＝1）。手前のふちが持ち上がる。返す: 牌の真ん中の y・z と、かたむき"""
    f = q * math.pi / 2; yf = lerp_(FUY + TLm / 2, TY - TTm / 2, q); return yf - TLm / 2 * math.cos(f) + TTm / 2 * math.sin(f), TLm / 2 * math.sin(f) + TTm / 2 * math.cos(f), math.pi - f
def s_hai(u):
    """山が出る → **伏せられた13枚**が、ならんだまま、せり上がる → 4人が、両はしを持って、自分に見えるように起こす（2026-12-27 ユーザーの指定）"""
    t = u * 4.502; mise("00", 7.1); taku00(1, ease(sg(u, .02, .17))); O_ = lambda s: (lambda x: x * x * (3 - 2 * x))(sg(u, HAI_O[0] + .018 * s, HAI_O[1] + .018 * s))
    for s in range(4):
        y, h, a = okosu(O_(s))
        for k in range(13): z = ease(sg(u, HAI_A[0] + .012 * s, HAI_A[1] + .012 * s)); hai(f"te{s}_{k}", TEJ[k] if s == 0 else "z5", seki(s, te_hai(k)[0], y, h - (1 - z) * (TTm + .012)), (a, 0, s * math.pi / 2))
    g = lambda i: .006 * math.sin(t * 5 + i); X_ = 6.5 * TWm * 1.02 + .026
    for i in range(4):
        m = ease(sg(u, .50 + .015 * i, .63 + .015 * i)); y, h, a = okosu(O_(i)); H = [te_(s_ * lerp_(.27, X_, m), lerp_(-.45, y - .018, m), lerp_(.03, h + .012, m) + .05 * math.sin(math.pi * m) + (g(i) if m < .1 else 0)) for s_ in (1, -1)]; f = "n" if u < .30 else "wow" if u < .56 else "n" if u < HAI_O[1] else "joy"
        mae_isu(i, i, "00", f, tuple(H), lean=(.16, .03, .16, .03)[i], yoru=(.05, -.05, .05, -.05)[i], nod=(.05 + .11 * ease(sg(u, .26, .44))) if i else 0, turn=(0, .04, 0, -.04)[i] * math.sin(t * 1.5 + i))
    jibun(0); cam2(((.0, -.98, 1.50), (0, .14, .84), 50), ((.0, -.90, 1.30), (0, -.04, .82), 58), ease(sg(u, .05, .95)), 8)
BA.update(ten_ng=s_ten_ng, ten=s_ten, hai_ng=s_hai_ng, hai=s_hai)
# ================= jou_ng 牌の上下は、ばらばら =================
FUDA3D["jou_ng"] = [("上下が、ばらばら", (0, TY, T0_ + .085), .10, .97)]
SAKA = {1, 3, 4, 6, 9, 11}; NAOSU = ((3, .10, .44), (6, .50, .86))      # さかさまの牌（向きの分かる牌だけ）・直している牌と、その時刻
TEJ2 = ("m2", "m5", "p7", "z7", "m8", "s7", "z6", "p3", "z1", "m3", "z2", "s3", "m7")
def s_jou_ng(u):
    t = u * 1.92; mise("00", 7.2); taku00(1, 1); hx = None
    for s in (1, 2, 3): [hai(f"te{s}_{k}", "z5", seki(s, *te_hai(k)), (math.pi / 2, 0, s * math.pi / 2)) for k in range(13)]
    for k in range(13):
        x, y, z = te_hai(k); a = math.pi if k in SAKA else 0; yy = 0
        for kk, t0, t1 in NAOSU:
            if k == kk: w = sg(u, t0, t1); up = math.sin(math.pi * w) ** .8 if 0 < w < 1 else 0; a = math.pi * (1 - ease(sg(w, .22, .78))); z += .050 * up; yy = -.010 * up
        o = hai(f"te0_{k}", TEJ2[k], seki(0, x, y + yy, z)); o.rotation_euler = (Matrix.Rotation(a, 3, "Y") @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler()
    # 手: つまんで、くるっと回して、もどす → 次の牌へ
    (k0, a0, b0), (k1, a1, b1) = NAOSU; q = ease(sg(u, b0 - .02, a1 + .02)); X_ = lerp_(te_hai(k0)[0], te_hai(k1)[0], q); w = sg(u, a0, b0) if u < b0 else sg(u, a1, b1); up = math.sin(math.pi * w) ** .8 if 0 < w < 1 else 0; ot = 1 - ease(sg(u, 0, a0)) + ease(sg(u, b1, 1))
    mae_isu(0, 0, "00", "n", (te_(X_ + .030 + .02 * ot, TY - .042 - .03 * ot, .030 + .050 * up + .02 * math.sin(math.pi * q)), te_(-.40, -.78, -.12)), lean=.16, yoru=.05)
    g = lambda i: .010 * math.sin(t * 7 + i * 2)
    for i in (1, 2, 3): mae_isu(i, i, "00", "worry", (te_(.08 + g(i), -.385, .045 + g(i)), te_(-.13, -.385, .04)), lean=.16, yoru=.05, nod=.22, turn=.10 * math.sin(t * 2 + i))
    jibun(0); legs(0, False); vis([x for x in UDE0 if x.name in UDE0N], False); cam2(((-.10, -.83, 1.20), (-.012, -.245, .835), 65), ((.03, -.81, 1.18), (.004, -.255, .835), 67), ease(u), 7)
# ================= nokoru 残った仕事は、スコア計算、だけ =================
FUDA3D["nokoru"] = [("手で書く、スコア", (0, -1.42, 1.02), .30, .97)]; NY, NZ = -1.40, .345; NH = NZ + .655      # NH＝体の座標での、机の高さ
def s_nokoru(u):
    t = u * 2.421; mise("00", 9.4); taku00(led=(31200, 24300, 18500, 26000), te=True); g = .5 + .5 * math.sin(t * 5.5); X.point((0, -.02, 1.02), 1.5 + 2.0 * g, "#9FE8FF", .15)
    for s in (1, 2, 3): o = isu_((0, 0, 0), s, "00", .05)
    wd = pmat("nk_ki", "#A9794C", .5, .2, 12, .3, dark="#7E5532"); hako_((0, NY, NZ - .02), (1.40, .52, .04), wd, .06); hako_((0, NY, NZ - .07), (1.30, .42, .06), wd, .05); [hako_((x, y, (NZ - .06) / 2), (.045, .045, NZ - .06), wd, .1) for x in (-.63, .63) for y in (NY - .20, NY + .20)]
    kami4((0, NY + .075, NZ + .002), 1.05); kk = X.mat("dentaku", "#2B3034", .45); hako_((.43, NY - .06, NZ + .012), (.085, .13, .020), kk, .2, (0, 0, -.2)); hako_((.436, NY - .022, NZ + .023), (.066, .028, .003), X.mat("dentakuM", "#A9C2A8", .3), .2, (0, 0, -.2)); [hako_((.43 + (c - 1.5) * .017 + r * .004, NY - .052 - r * .018, NZ + .024), (.012, .012, .005), X.mat("dentakuB", "#D9D9D4", .5), .3, (0, 0, -.2)) for c in range(4) for r in range(4)]
    for i, x, th, f in ((0, -.54, .26, "worry"), (1, -.18, .08, "n"), (2, .18, -.08, "worry"), (3, .54, -.26, "worry")):
        w = .010 * math.sin(t * 13 + i); kaku = i in (0, 2); q = ease(sg(u, .45, .70)); R = V3((.05 + w, -.55, NH + .075 + .004 * math.sin(t * 17 + i))) if kaku else V3((.10, -.62 + .02 * q, NH + .42 - .03 * q)) if i == 1 else V3((.10, -.58, NH + .06)); L = V3((-.12, -.60, NH + .055)); tatsu(i, x, NY + .385 - .05 * (abs(x) > .3), f, (R, L), FR + th, nod=.12 + .05 * math.sin(t * 3 + i), turn=(.10, .10, -.10, -.12)[i] * (1 if i != 1 else 1 - 2 * q))
        if kaku: motsu(i, enpitsu, "R", (0, .030, .010), 1.0, (-.45, .30, 0))
    cam2(((-.12, -3.45, 1.86), (0, -1.12, .50), 64), ((.10, -3.24, 1.80), (0, -1.14, .48), 64), ease(u), 9)
# ================= deji 紙 → スマホ =================
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sumaho3d.py"), encoding="utf-8").read(), "sumaho3d.py", "exec"))
DEJI = (.026, .230, .157); DGW = .335; DGY = .492      # 紙が浮く・スマホが正面に着く・紙がスマホに変わる（真横を向いた瞬間）割合／スマホの映る幅・高さ（画面の割合）
DG = {}
def s_deji(u):
    """nokoru のつづき（同じ机・同じ4人・同じカメラ）。手書きの表が、机から浮いて回る → 真横を向いた瞬間にスマホに変わって、正面で止まる → 4人が喜ぶ。画面の中身は clip_shinka.py が、4すみ（DG["q"]）に重ねる"""
    t = u * 5.03; mise("00", 9.4); taku00(led=(31200, 24300, 18500, 26000), te=True); [isu_((0, 0, 0), s, "00", .05) for s in (1, 2, 3)]; X.point((0, -.02, 1.02), 1.5, "#9FE8FF", .15)
    wd = pmat("nk_ki", "#A9794C", .5, .2, 12, .3, dark="#7E5532"); hako_((0, NY, NZ - .02), (1.40, .52, .04), wd, .06); hako_((0, NY, NZ - .07), (1.30, .42, .06), wd, .05); [hako_((x, y, (NZ - .06) / 2), (.045, .045, NZ - .06), wd, .1) for x in (-.63, .63) for y in (NY - .20, NY + .20)]
    cam2(((.10, -3.24, 1.80), (0, -1.14, .48), 64), ((.06, -3.16, 1.78), (0, -1.14, .50), 64), ease(u), 9); bpy.context.view_layer.update(); M = cam.matrix_world; k = cam.data.lens / 36
    q = nami_(sg(u, DEJI[0], DEJI[1])); d = 1.62; w = DGW * d / k; h = w * 2.06; kawatta = u >= DEJI[2]; m = M @ Matrix.Translation((0, (.5 - DGY - .0) * (16 / 9) * d / k, -d)) @ Matrix.Rotation(math.radians(-90), 4, "X"); P1 = m.translation + V3((0, 0, .006 * math.sin(t * 2.2) * sg(u, .3, .5)))
    s_ = nami_(sg(u, DEJI[0] + .02, DEJI[1])); qs = sg(u, DEJI[0], DEJI[1]); kai = math.pi * 3 * (2 * qs - qs * qs); kai = (math.pi * 2.5 * nami_(sg(u, DEJI[0] + .02, DEJI[2]))) if not kawatta else math.pi * 2.5 + math.pi * 1.5 * (1 - (1 - sg(u, DEJI[2], DEJI[1] + .03)) ** 2)
    for j, (x, y, a) in enumerate(((-.10, .02, 7), (.12, -.03, -9))):
        P0 = V3((x * 1.05, NY + .075 + y * 1.05, NZ + .006 + j * .002)); R0 = Matrix.Rotation(math.radians(a), 3, "Z") @ Matrix.Rotation(-math.pi / 2, 3, "X"); qq = q if j == 0 else nami_(sg(u, DEJI[0] + .015, DEJI[1])); R = (R0.to_quaternion().slerp(m.to_3x3().normalized().to_quaternion(), min(1, qq * 1.5)).to_matrix() @ Matrix.Rotation(kai, 3, "Z")); P = P0.lerp(P1, qq) + V3((0, 0, .10 * math.sin(math.pi * qq)))
        if not kawatta: e = bpy.data.objects.new(f"dgk{j}", None); add(e); e.location = P; e.rotation_euler = R.to_euler(); o = bpy.data.objects.new(f"dgp{j}", me_); add(o); o.parent = e; o.rotation_euler = (math.pi / 2, 0, 0); o.scale = (1.0 + 1.0 * qq,) * 3; me_.materials[0].use_backface_culling = False
        elif j == 0: SMH_ALL.clear(); e = bpy.data.objects.new("dgs", None); add(e); e.location = P; e.rotation_euler = R.to_euler(); sumaho("dgsp", e, (0, 0, 0), w * lerp_(.72, 1, sg(u, DEJI[2], DEJI[1])), (0, 0, 0), "rank")
    f = math.exp(-14 * max(0, u - DEJI[2])) if kawatta else 0; X.point(P1 + V3((0, -.25, 0)), 9 * f + .001, "#D8FFF2", .25)
    kie = 1 - sg(u, DEJI[2] - .05, DEJI[2] + .02)
    if kie > .01: kk = X.mat("dentaku", "#2B3034", .45); hako_((.43, NY - .06, NZ + .012), (.085 * kie, .13 * kie, .020 * kie), kk, .2, (0, 0, -.2))
    yo = sg(u, DEJI[2], DEJI[2] + .07); hi = nami_(sg(u, .187, .29)); a = t * 4.8
    for i, x, x1, y1, th in ((0, -.54, -.60, 0, .20), (1, -.18, -.37, .16, .08), (2, .18, .37, .16, -.08), (3, .54, .60, 0, -.20)):
        g = nami_(sg(u, .05, .205)); s = -1 if i < 2 else 1; H0 = (V3((.07, -.55, NH + .08)), V3((-.12, -.60, NH + .055))); H1 = (FURU(1, a + i), H0[1]) if i in (1, 3) else (H0[0], FURU(-1, a + i)); H = tuple(p.lerp(c, hi) for p, c in zip(H0, H1)); tatsu(i, lerp_(x, x1, g), NY + .385 - .05 * (abs(x) > .3) + y1 * g, "worry" if u < .085 else "wow" if u < .255 else ("smile", "joy", "smile", "joy")[i], H, FR + th, nod=.10 * (1 - g), turn=-.25 * s * g * (1 - hi * .5))
    if kawatta: bpy.context.view_layer.update(); from bpy_extras.object_utils import world_to_camera_view as wc; o, w_, h_, y_ = SMH_ALL[-1]; Q = [wc(sc, cam, o.matrix_world @ V3((x_ * w_ / 2, y_, z_ * h_ / 2))) for x_, z_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; DG["q"] = [[round(p.x, 5), round(1 - p.y, 5)] for p in Q]; DG["n"] = round((o.matrix_world.to_3x3() @ V3((0, -1, 0))).normalized().dot((M.translation - o.matrix_world.translation).normalized()), 4)
nami_ = lambda x: x * x * (3 - 2 * x)
_heads = heads_
PTW = {}      # 名前 → 世界の座標。コマの .json の pt に、画面の中の場所（0〜1）で残す（字や枠をのせるため）
def pt_():
    if not PTW: return {}
    from bpy_extras.object_utils import world_to_camera_view as wc; bpy.context.view_layer.update(); return {"pt": {k: [round(v.x, 4), round(1 - v.y, 4)] for k, p in PTW.items() for v in [wc(sc, cam, V3(p))]}}
def heads_(): return {**_heads(), **pt_(), **({"digi": DG["q"], "digin": DG["n"]} if "q" in DG else {})}
# ================= ap_end 締め =================
def s_ap_end(u):
    t = u * 5.062; mise("00", 9.6); C = V3((0, -1.16, 0)); T_ = .56; taku00(led=(31200, 24300, 18500, 26000), C=C, top=T_, te=True); a = t * 4.8; k = 1 - ease(sg(u, .80, 1)) * .5; F = lambda s, p: FURU(s, a + p)
    narabu4(((F(1, 0), L0), (F(1, 1), F(-1, 0)), (F(1, 2), F(-1, 1)), (R0, F(-1, 2))), u=u * 1.0)
    v = min(1, u / .20); z = .50 * (1 - v * v) + .05 * abs(math.sin(math.pi * sg(u, .20, .29))) + .012 * abs(math.sin(math.pi * sg(u, .29, .34))); o = hai("chaku", "z7", C + V3((.0, -.392, T_ + TLm * .5 + z)), (math.pi / 2 + .9 * (1 - v), .5 * (1 - v), .6 * (1 - v))); [vis(_kids(o_), False) for o_ in HEYA["00"] if o_.name.startswith("wakiz")]; X.point(C + V3((0, -.42, T_ + .10)), .5 * ease(sg(u, .19, .24)) * (1 - .6 * ease(sg(u, .3, .6))), "#FFE2A0", .05)
    cam2(((.0, -5.1, 1.95), (0, -.70, 1.08), 82), ((.0, -4.9, 1.90), (0, -.70, 1.08), 82), ease(u), 8)
BA.update(jou_ng=s_jou_ng, nokoru=s_nokoru, deji=s_deji, ap_end=s_ap_end)
for _f in dict(hai=("hai_hito.py",), tenbo=("hai_hito.py", "tenbo_hito.py"), jansohen=("jansohen_hito.py",), tabi=("tabi_taku.py",)).get(arg("--video", ""), ()): exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), _f), encoding="utf-8").read(), _f, "exec"))      # 「麻雀牌ができるまで」の、卓と人のいる場面
# ================= 描く =================
_q = _h[_j:_k]      # 消す所だけ、まとめて消す形に（1つずつ消すと、1コマに2秒かかる。消える物は同じ）
for _a, _b in (("[bpy.data.objects.remove(o, do_unlink=True) for o in [o for o in bpy.data.objects if o.name not in MOTO]]", "bpy.data.batch_remove([o for o in bpy.data.objects if o.name not in MOTO])"),
    ("[bpy.data.meshes.remove(m) for m in [m for m in bpy.data.meshes", "bpy.data.batch_remove([m for m in bpy.data.meshes"), ('not m.name.startswith("wa0")]]', 'not m.name.startswith("wa0")])')): assert _q.count(_a) == 1, _a; _q = _q.replace(_a, _b)
exec(compile("W0 = sc.world\n" + _q, "hitob3d.py", "exec")); _haichi = haichi
EXPO = EXPO_J if arg("--video", "") == "jansohen" else {} if arg("--video", "") in ("hai", "tabi") else EXPO_T if arg("--video", "") == "tenbo" else dict(te=.15, te_ng=.25, han_ng=.05, zen=.25)
_BCg = bbox.__globals__["_BC"]; _BC0 = dict(_BCg)      # 角を丸めた箱の、使い回しの形（前のコマで消えた物は、忘れる）
SAGE = SAGE_J if arg("--video", "") == "jansohen" else SAGE_H if arg("--video", "") in ("hai", "tenbo", "tabi") else dict(te=.27, te_ng=.10, han_ng=.20, zen=.13, ten_ng=.14, hai_ng=.29, hai=.21, ten=lambda u: .14 if u < TEN_A else 0 if u < TEN_B else .32)      # 絵を下げる量（上の「6つの仕事の表」と札が、人の顔に重ならないように）
def haichi(nm, u): DG.clear(); PTW.clear(); _BCg.clear(); _BCg.update(_BC0); modosu(); _haichi(nm, u); sc.view_settings.exposure = EXPO.get(nm, .30); g = SAGE.get(nm, 0); cam.data.shift_y = g(u) if callable(g) else g
KG.KIRI.clear(); KG.KIRI.update(KIRE)
if arg("--fuda", ""):      # 札の、画面の中の場所（0〜1。左上が 0,0）を、1コマごとに書き出す: --tl <表> --fuda <出力.json>
    from bpy_extras.object_utils import world_to_camera_view as _w2; TL_ = json.load(open(arg("--tl", ""), encoding="utf-8")); D_ = {}
    for f_, k_, u_ in KG.komawari(TL_, BA, "0/1", arg("--only", "")):
        L_ = [q for q in FUDA3D.get(k_, []) if q[2] <= u_ <= q[3]]
        if L_: haichi(k_, u_); D_[f_] = [(q[0], round(v.x, 4), round(1 - v.y, 4)) for q in L_ for v in [_w2(sc, cam, V3(q[1]))]]
    json.dump(D_, open(arg("--fuda", ""), "w"), ensure_ascii=False); sys.exit(0)
KG.FUDA.update({k: v for k, v in FUDA3D.items() if k in ("ten_ng", "hai_ng")})      # 声や上の札と同じ言葉の名札は出さない（字が3つ重なって読みにくい）
if arg("--tl", ""): KG.OUT = OUT; KG.ugokasu(haichi, BA, heads_); sys.exit(0)
for q_ in (arg("--frames", "") or ",".join(BA)).split(","):
    nm, u_ = (q_.split("@") + [None])[:2]; t0 = time.time(); haichi(nm, float(u_) if u_ else .5); fp = os.path.join(OUT, q_.replace("@", "_") + ".png"); json.dump(heads_(), open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", q_, round(time.time() - t0), flush=True)

# -*- coding: utf-8 -*-
"""生まれた順の3D動画（nenrei3d.py）の「時代の部屋」（2026-12-20 ユーザーの指定「墨田区のような感じで作り直して」）。
nenrei3d.py が年の牌の道と小物を組んだあとに exec する（NR_ROOMS=0 で前の紺の空間のまま）。
年の牌の道のうしろ（奥）に、時代ごとの本物らしい部屋をつなげて建てる:
  昭和（1970〜79）: 畳・障子（うしろから夕方の光）・柱と長押・裸電球のかさ・ちゃぶ台・茶だんす
  80年代（1980〜88）: 板の間・花がらの壁紙・木の窓わく（夕焼けの空）・丸い蛍光灯・こたつ・ブラウン管のテレビ台
  門（1989）: 昭和と平成のさかい（nenrei3d.py の門と霧）
  90年代〜（1990〜）: フローリング・白い壁とポスター（字なし）・夜の街の窓・机とパソコン・CDの棚
質感は Poly Haven（CC0）の写真の素材とモデル。光は部屋の電灯（暖色）＋窓の外（寒色）＋うしろからの縁どり。仕上げは光のにじみ・空気感（うすい霧）・被写界深度
"""
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "towns3d.py"), encoding="utf-8").read(), "towns3d.py", "exec"))      # 材質・形・Poly Haven の道具
kit()
for nm_ in ("floor", "wall"):
    if nm_ in bpy.data.objects: bpy.data.objects[nm_].hide_render = True      # 前の紺の床と壁はかくす
ERA = [("showa", X(1964), X(1979) + DX / 2), ("eighties", X(1979) + DX / 2, X(1988) + DX / 2), ("gate", X(1988) + DX / 2, X(1989) + DX / 2), ("heisei", X(1989) + DX / 2, X(2004))]      # 入りの引きの絵で、部屋の外（黒い所）が映らないよう前後を長く
WY = 9.6; FY0 = -12.0      # 奥の壁の線・床の手前のはし
ROOM_CEIL = []      # 天井（締めの高い引きの絵ではかくす）
def ceiling(nm, x0, x1, m): o = bbox(nm, (x1 - x0, WY - FY0, .15), Vector(((x0 + x1) / 2, (WY + FY0) / 2, 7.1)), m, r=.001); ROOM_CEIL.append(o); return o

def tatami(name):
    """畳: い草の細い縦じま＋へり（黒い布）。1畳＝約0.9×1.8"""
    if name in _PM: return _PM[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m)
    g = nt.nodes.new("ShaderNodeNewGeometry"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"; wv.inputs["Scale"].default_value = 14; wv.inputs["Distortion"].default_value = .4
    nt.links.new(g.outputs["Position"], wv.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 1.8; br.inputs["Row Height"].default_value = .9; br.inputs["Mortar Size"].default_value = .03
    br.inputs["Color1"].default_value = hexc("#B8B070"); br.inputs["Color2"].default_value = hexc("#A8A060"); br.inputs["Mortar"].default_value = hexc("#2A2A24"); nt.links.new(g.outputs["Position"], br.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = .25; nt.links.new(br.outputs["Color"], mx.inputs[6]); nt.links.new(wv.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .75
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .25; nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    _PM[name] = m; return m
def shoji(name, glow_k=1.2, col="#FFE6C0"):
    """障子: 白い紙（うしろから光る）＋細い木の格子"""
    if name in _PM: return _PM[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m)
    g = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"], sp.inputs["Vector"])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sp.outputs["X"], cb.inputs["X"]); nt.links.new(sp.outputs["Z"], cb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0; br.squash = 1; br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = .32; br.inputs["Row Height"].default_value = .26; br.inputs["Mortar Size"].default_value = .018
    br.inputs["Color1"].default_value = hexc("#F4EEDF"); br.inputs["Color2"].default_value = hexc("#F0E8D6"); br.inputs["Mortar"].default_value = hexc("#7A5A3E"); nt.links.new(cb.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .8
    iv = nt.nodes.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; nt.links.new(br.outputs["Fac"], iv.inputs[1])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = glow_k; nt.links.new(iv.outputs[0], mu.inputs[0])
    bs.inputs["Emission Color"].default_value = hexc(col); nt.links.new(mu.outputs[0], bs.inputs["Emission Strength"])
    _PM[name] = m; return m
def wallpaper(name, col="#E8DCC4", col2="#D8C8A8", scale=6.0):
    """花がらの壁紙（ボロノイの小さな模様）"""
    if name in _PM: return _PM[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, bs = _nodes(m)
    g = nt.nodes.new("ShaderNodeNewGeometry"); vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale; nt.links.new(g.outputs["Position"], vo.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .12; cr.color_ramp.elements[0].color = hexc(col2); cr.color_ramp.elements[1].position = .16; cr.color_ramp.elements[1].color = hexc(col)
    nt.links.new(vo.outputs["Distance"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .85
    _PM[name] = m; return m
def era_model(nm, id_, p, rot=0.0, s=1.0):
    try: return ph_model(nm, id_, p, rot, s) if ph_ok() else None
    except Exception as e: print("モデルなし", id_, e); return None

def room_showa(x0, x1):
    """昭和の茶の間"""
    bbox("rs_floor", (x1 - x0, WY - FY0, .1), Vector(((x0 + x1) / 2, (WY + FY0) / 2, -.05)), tatami("rs_tatami"), r=.001)
    WD = pmat("rs_wood", "#6E4A2E", .55, .25, 10, .3, dark="#4A2E1A")
    ceiling("rs_ceil", x0, x1, G("rs_ceilm", "brown_planks_05", .5, "#9A7A5A", "#8A6A4A"))
    bbox("rs_wall", (x1 - x0, .2, 7), Vector(((x0 + x1) / 2, WY + .1, 3.5)), shoji("rs_shoji", 1.4), r=.001)
    bbox("rs_nageshi", (x1 - x0, .3, .25), Vector(((x0 + x1) / 2, WY - .05, 4.6)), WD, r=.05)
    bbox("rs_kamoi", (x1 - x0, .3, .2), Vector(((x0 + x1) / 2, WY - .05, 3.6)), WD, r=.05)
    bbox("rs_ranma", (x1 - x0, .15, 1.6), Vector(((x0 + x1) / 2, WY + .02, 5.6)), pmat("rs_ranmam", "#5A3A22", .6, .2, 30, .5), r=.01)
    x = x0
    while x <= x1 + .1: bbox(f"rs_pillar{x:.1f}", (.32, .32, 7), Vector((x, WY - .1, 3.5)), WD, r=.06); x += 4.4
    light("rs_behind", Vector(((x0 + x1) / 2, WY + 3, 3)), 0, "#FFB070")
    for k in range(int((x1 - x0) / 4.4)):
        cx = x0 + 2.2 + k * 4.4
        # 裸電球のかさ（コード・白い笠・光る電球）
        flimb(f"rs_cord{k}", Vector((cx, 3.6, 7)), Vector((cx, 3.6, 4.5)), .012, M_WIRE)
        fsphere(f"rs_kasa{k}", .55, Vector((cx, 3.6, 4.45)), pmat("rs_kasam", "#F2EEE4", .5, .05), (1, 1, .35))
        fsphere(f"rs_bulb{k}", .12, Vector((cx, 3.6, 4.3)), glow("rs_bulbm", "#FFD8A0", 25))
        light(f"rs_bulbL{k}", Vector((cx, 3.6, 4.2)), 120, "#FFC890", .2)
        if k % 3 == 0:      # 茶だんす（ガラス戸の中に湯のみ）
            c = Vector((cx + 1.2, WY - .9, 0)); bbox(f"rs_tansu{k}", (1.8, .9, 1.8), c + Vector((0, 0, .9)), WD, r=.03)
            bbox(f"rs_tg{k}", (1.6, .02, .7), c + Vector((0, -.46, 1.35)), M_GLASS, r=.05)
            for q in range(4): cyl(f"rs_yn{k}{q}", .07, .14, c + Vector((-.5 + q * .33, -.2, 1.1)), pmat("rs_yunomi", "#3E6B5A", .4))
        if k % 3 == 1: era_model(f"rs_clk{k}", "vintage_grandfather_clock_01", Vector((cx, WY - .6, 0)), 0, 1.5)
        if k % 3 == 2: era_model(f"rs_tea{k}", "tea_set_01", Vector((cx - 1.2, 3.0, .45)), 0, 1.6)
    for k in range(6): era_model(f"rs_zab{k}", "throw_pillows_01", Vector((x0 + 3 + k * 7.3, 2.6, 0)), TR.uniform(0, 6), 1.5)
    fog("rs_haze", Vector(((x0 + x1) / 2, 3, 3.5)), (x1 - x0, 16, 7), .006, "#FFE0C0")

def room_eighties(x0, x1):
    """80年代の居間"""
    bbox("re_floor", (x1 - x0, WY - FY0, .1), Vector(((x0 + x1) / 2, (WY + FY0) / 2, -.05)), G("re_wood", "wood_floor", .6, "#B08A60", "#9A7450"), r=.001)
    ceiling("re_ceil", x0, x1, pmat("re_ceilm", "#E8E2D4", .8, .06, 3, .05))
    bbox("re_wall", (x1 - x0, .2, 7), Vector(((x0 + x1) / 2, WY + .1, 3.5)), wallpaper("re_wp", "#E8D8B8", "#C8A878", 5), r=.001)
    bbox("re_haba", (x1 - x0, .25, .35), Vector(((x0 + x1) / 2, WY - .05, .17)), pmat("re_habam", "#6E4A2E", .5), r=.05)
    for k in range(int((x1 - x0) / 8.8)):
        cx = x0 + 4.4 + k * 8.8
        # 窓（木のわく・夕焼けの空が光る・レースのカーテン）
        bbox(f"re_win{k}", (3.4, .1, 2.4), Vector((cx, WY - .02, 3.6)), pmat("re_sky", "#FFB080", .5, 0, emit=3.0, ecol="#FF9A60"), r=.02)
        for dz in (-1.25, 1.25): bbox(f"re_wf{k}{dz}", (3.6, .2, .15), Vector((cx, WY - .1, 3.6 + dz)), pmat("re_wfm", "#8A6040", .5), r=.1)
        for dx in (-1.75, 0, 1.75): bbox(f"re_wv{k}{dx}", (.12, .2, 2.5), Vector((cx + dx, WY - .1, 3.6)), pmat("re_wfm", "#8A6040", .5), r=.1)
        bbox(f"re_lace{k}", (1.2, .05, 2.6), Vector((cx - 2.1, WY - .25, 3.5)), pmat("re_lacem", "#F8F4EC", .7, 0, emit=.4, ecol="#FFE0C0"), r=.05)
        light(f"re_winL{k}", Vector((cx, WY - 1.0, 3.6)), 220, "#FFA070", 1.6)
        # 丸い蛍光灯（天井から）
        flimb(f"re_cord{k}", Vector((cx - 4.4, 3.4, 7)), Vector((cx - 4.4, 3.4, 4.9)), .015, M_WIRE)
        bpy.ops.mesh.primitive_torus_add(major_radius=.55, minor_radius=.06, location=(cx - 4.4, 3.4, 4.85)); tr_ = bpy.context.object; tr_.name = f"re_flu{k}"; tr_.data.materials.append(glow("re_flum", "#F2F8FF", 12))
        fsphere(f"re_fshade{k}", .7, Vector((cx - 4.4, 3.4, 4.95)), pmat("re_fsh", "#F4F2EC", .4), (1, 1, .2))
        light(f"re_fluL{k}", Vector((cx - 4.4, 3.4, 4.6)), 160, "#EEF4FF", .6)
        # テレビ台（木）とブラウン管・ラジカセ・こたつ
        c = Vector((cx + 2.6, WY - 1.0, 0)); bbox(f"re_tvdai{k}", (2.2, .9, .7), c + Vector((0, 0, .35)), pmat("re_tvd", "#5A3A22", .5, .2, 10, .2), r=.03)
        era_model(f"re_tv{k}", "Television_01", c + Vector((0, 0, .7)), math.pi, 1.6)
        if k % 2 == 0: era_model(f"re_bb{k}", "boombox", Vector((cx - 2.0, WY - 1.0, 0)), 0, 2.0)
        else: era_model(f"re_cp{k}", "cassette_player", Vector((cx - 2.0, WY - 1.0, .9)), 0, 2.4); bbox(f"re_shelf{k}", (1.6, .8, .9), Vector((cx - 2.0, WY - 1.0, .45)), pmat("re_tvd", "#5A3A22", .5), r=.03)
    for k in range(3):
        c = Vector((x0 + 6 + k * 13, 3.4, 0)); bbox(f"re_kotatsu{k}", (1.8, 1.8, .08), c + Vector((0, 0, .75)), pmat("re_kt", "#B88A5A", .4, .1, 8, .2), r=.08)
        bbox(f"re_futon{k}", (2.4, 2.4, .6), c + Vector((0, 0, .42)), pmat("re_ft" + str(k), ("#C84A3A", "#3A5A8A", "#D89A3A")[k], .9, .2, 6, .4), r=.25)
        for q in range(4): fsphere(f"re_mikan{k}{q}", .1, c + Vector((-.3 + q * .2, .1 * (q % 2), .86)), pmat("re_mikanm", "#F28A1A", .5, .1))
    fog("re_haze", Vector(((x0 + x1) / 2, 3, 3.5)), (x1 - x0, 16, 7), .005, "#FFD0B0")

def room_heisei(x0, x1):
    """90年代〜の部屋（夜）"""
    bbox("rh_floor", (x1 - x0, WY - FY0, .1), Vector(((x0 + x1) / 2, (WY + FY0) / 2, -.05)), G("rh_wood", "wood_floor_worn", .6, "#C8B090", "#B8A080"), r=.001)
    ceiling("rh_ceil", x0, x1, pmat("rh_ceilm", "#F2F2EE", .8, .04, 3, .03))
    bbox("rh_wall", (x1 - x0, .2, 7), Vector(((x0 + x1) / 2, WY + .1, 3.5)), pmat("rh_wallm", "#E8ECEF", .8, .05, 3, .05), r=.001)
    for k in range(int((x1 - x0) / 8.8) + 1):
        cx = x0 + 4.4 + k * 8.8
        # 夜の街の窓（ビルの明かりが点々・青い夜空）
        bbox(f"rh_win{k}", (3.6, .1, 2.6), Vector((cx, WY - .02, 3.8)), facade(f"rh_city", "#0A1428", "#101A30", "#FFE2A8", .25, (.25, .35), emit=4), r=.01)
        bbox(f"rh_wfr{k}", (3.8, .2, 2.8), Vector((cx, WY + .02, 3.8)), pmat("rh_alu", "#C8CCD0", .3, metal=.6), r=.02)
        light(f"rh_winL{k}", Vector((cx, WY - 1.0, 3.8)), 120, "#6E90FF", 1.6)
        # ポスター（字なし・色の面だけ）
        for q in range(2): bbox(f"rh_poster{k}{q}", (1.0, .03, 1.4), Vector((cx + 3.0 + q * 1.3, WY - .02, 3.4 + .2 * q)), pmat("rh_ps" + str((k + q) % 4), ("#2E64B0", "#E8752E", "#8A3AB8", "#2E9A6A")[(k + q) % 4], .5, .3, 3, 0, emit=.3), r=.02)
        # 机とパソコン・CDの棚・ノートパソコン
        c = Vector((cx - 2.6, WY - 1.2, 0)); bbox(f"rh_desk{k}", (2.4, 1.1, .08), c + Vector((0, 0, 1.1)), pmat("rh_desk", "#D8D0C0", .4), r=.05)
        for sx in (-1.1, 1.1): bbox(f"rh_dl{k}{sx}", (.08, 1.0, 1.1), c + Vector((sx, 0, .55)), M_METALK, r=.2)
        if k % 2: era_model(f"rh_lap{k}", "classic_laptop", c + Vector((0, 0, 1.14)), math.pi, 2.2)
        else: era_model(f"rh_game{k}", "gaming_console", c + Vector((0, 0, 1.14)), math.pi, 2.2)
        sh = Vector((cx + 1.2, WY - .5, 0)); bbox(f"rh_cdr{k}", (.8, .5, 2.2), sh + Vector((0, 0, 1.1)), pmat("rh_cdrm", "#2A2E34", .4), r=.02)
        for q in range(30): bbox(f"rh_cd{k}{q}", (.68, .3, .06), sh + Vector((0, -.05, .2 + q * .066)), pmat("rh_cdc" + str(q % 5), ("#E8E8E8", "#2E64B0", "#C8362E", "#F2C200", "#1A1A1A")[q % 5], .2), r=.2)
        flimb(f"rh_pend{k}", Vector((cx - 4.4, 3.4, 7)), Vector((cx - 4.4, 3.4, 5.0)), .012, M_WIRE)
        fsphere(f"rh_shade{k}", .4, Vector((cx - 4.4, 3.4, 4.9)), pmat("rh_shm", "#E8752E", .4, .1, emit=.6), (1, 1, .7)); light(f"rh_pL{k}", Vector((cx - 4.4, 3.4, 4.6)), 140, "#FFD8A8", .3)
    era_model("rh_plant", "potted_plant_02", Vector((x0 + 3, WY - 1, 0)), 0, 2.0)
    fog("rh_haze", Vector(((x0 + x1) / 2, 3, 3.5)), (x1 - x0, 16, 7), .004, "#B8C8FF")

if os.environ.get("NR_ROOMS", "1") != "0":
    for key, a_, b_ in ERA:
        if key == "showa": room_showa(a_, b_)
        elif key == "eighties": room_eighties(a_, b_)
        elif key == "heisei": room_heisei(a_, b_)
    bbox("rg_floor", (ERA[2][2] - ERA[2][1], WY - FY0, .1), Vector(((ERA[2][1] + ERA[2][2]) / 2, (WY + FY0) / 2, -.05)), pmat("rg_floorm", "#2A3040", .4, .1, 6, .2), r=.001)      # 門の所（暗い通り道）
    for sx_ in (ERA[1][1], ERA[2][1], ERA[3][1]): bbox(f"r_div{sx_:.0f}", (.4, 1.2, 7), Vector((sx_, WY - .5, 3.5)), pmat("r_divm", "#3A2A1E", .5), r=.03)      # 時代のさかいの柱
    post(.7, 1.0, .004, .2)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = .35

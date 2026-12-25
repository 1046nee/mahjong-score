# -*- coding: utf-8 -*-
"""「全自動卓の中」の動画の、機能の説明のあと（2026-12-24 ユーザーの指定）: 牌は全自動なのに、スコア計算はまだ紙とペン。taku3d.py から読む（--voice3＝taku_voice.py の声・--store＝store_sheet_tex.py の絵）。
コマ番号 2000 から、3つの場面を続けて描く: ana＝卓の4人。奥の1人が書いている／kaku＝書く人の目線。ペンが8回戦の点数を1字ずつ書く／toki＝待っている2人と、進む時計
- 書く人は、バインダーにはさんだ紙を手に持つ（雀荘でよく見る形）。腕が短く（肩から手まで 22cm）、卓に置いた紙には手が届かない。紙は、本人の右手の前（体のまん中より右）に置く
場面の長さは <出力>/x.json（taku_clip.py が読む）
"""
XV = dict(json.load(open(arg("--voice3", ""), encoding="utf-8"))); ln = lambda k: sum(d_ for _, d_ in XV[k]) + .06 * (len(XV[k]) - 1); XCUT = .12 + XV["jibun"][0][1] + .05; XD = {"ana": .12 + ln("jibun") + .30 - XCUT, "kaku": .12 + ln("kaku") + .22, "toki": .12 + ln("toki") + .45}
SD_ = arg("--store", ""); PENJ = json.load(open(os.path.join(SD_, "pen.json"))); SHW, SHH = .215, .215 * PENJ["size"][1] / PENJ["size"][0]; n0_ = set(bpy.data.objects)
SIMG = [bpy.data.images.load(os.path.join(SD_, f"t{q:02d}.png")) for q in range(PENJ["n"] + 1)]; stm = bpy.data.materials.new("store_sheet"); stm.use_nodes = True; nt_, bs_ = _nodes(stm); STX = nt_.nodes.new("ShaderNodeTexImage"); STX.image = SIMG[0]; dk_ = nt_.nodes.new("ShaderNodeGamma"); dk_.inputs[1].default_value = 1.9; nt_.links.new(STX.outputs[0], dk_.inputs[0]); nt_.links.new(dk_.outputs[0], bs_.inputs["Base Color"]); bs_.inputs["Roughness"].default_value = .8      # ガンマ: 紙が白く飛んで字がうすくなるので、絵を少し暗くしてから使う
# バインダー（紙・板・金具）。XR の +z が紙の表・+y が紙の上
XR = bpy.data.objects.new("xsheet", None); add(XR)
me_ = bpy.data.meshes.new("xpaper"); me_.from_pydata([(-SHW / 2, -SHH / 2, 0), (SHW / 2, -SHH / 2, 0), (SHW / 2, SHH / 2, 0), (-SHW / 2, SHH / 2, 0)], [], [(0, 1, 2, 3)]); uv_ = me_.uv_layers.new(); [setattr(uv_.data[k_], "uv", c_) for k_, c_ in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me_.materials.append(stm); po_ = bpy.data.objects.new("xpaper", me_); add(po_); po_.parent = XR
bbox("xpad", (SHW + .002, SHH + .002, .0020), V3((0, 0, -.0016)), pmat("xpadw", "#E9ECE6", .8, .03), parent=XR, r=.02); bbox("xboard", (SHW + .020, SHH + .040, .0040), V3((0, .006, -.0050)), pmat("xbd", "#23303A", .45, .04), parent=XR, r=.06)
bbox("xclip", (.095, .026, .008), V3((0, SHH / 2 + .008, .002)), STEEL, parent=XR, r=.2); cyl_p("xclip2", .0045, .100, V3((0, SHH / 2 + .020, .006)), STEEL, XR, (0, math.pi / 2, 0))
XPEN = bpy.data.objects.new("xpen", None); add(XPEN); XPEN.rotation_mode = "QUATERNION"; cyl_p("xpen1", .0056, .100, V3((0, 0, .066)), pmat("xpg", "#1F3F8F", .3, .04), XPEN); cyl_p("xpen2", .0036, .012, V3((0, 0, .011)), STEEL, XPEN); cyl_p("xpen3", .0012, .006, V3((0, 0, .003)), DARKS, XPEN); cyl_p("xpen4", .0060, .010, V3((0, 0, .118)), pmat("xpg2", "#16306F", .3, .04), XPEN); bbox("xpen5", (.0030, .0030, .030), V3((0, .0072, .102)), STEEL, parent=XPEN, r=.3)
XC = bpy.data.objects.new("xcal", None); add(XC); XC.location = Rz(2) @ V3((-.215, -.300, TOP + .0075)); XC.rotation_euler = (0, 0, math.pi + math.radians(-10)); bbox("xc1", (.092, .140, .014), V3((0, 0, 0)), DARKS, parent=XC, r=.08); bbox("xc2", (.076, .030, .003), V3((0, .046, .0075)), pmat("lcd", "#B9CDA8", .3, .02), parent=XC, r=.05)
for q in range(20): bbox(f"xk{q}", (.0135, .0125, .005), V3((-.029 + (q % 4) * .0193, .018 - (q // 4) * .0180, .0085)), ORNG if q % 4 == 3 else M_WHITE, parent=XC, r=.2)
seg7("xcn", "-225", V3((.032, .038, .0095)), .016, DARKS, XC, 1)
XHD = [bpy.data.objects[n_2] for n_2 in ("j2hh", "j2hm") if n_2 in bpy.data.objects]      # 壁の時計の針（待つ場面で、40分くらい進む）。店の針（jansoucut3d.py の HANDS）を、そのまま動かす。足すと、針が4本に見える
for nm_, L_, wd_ in () if XHD else (("xh", .12, .020), ("xm", .175, .013)): e_ = bpy.data.objects.new(nm_, None); add(e_); e_.location = (0, RY1 - .148, 2.15); bbox("x" + nm_, (wd_, .010, L_), V3((0, 0, L_ / 2 - .01)), M_WIRE, parent=e_, r=.1); XHD.append(e_)
STK = [o for o in set(bpy.data.objects) - n0_ if o.type != "EMPTY"]; vis(STK, False)
json.dump(dict(first=X0F, fps=FPS, cut=XCUT, dur=XD), open(os.path.join(OUT, "x.json"), "w"), indent=1); __import__("shutil").copy(os.path.join(SD_, f"t{PENJ['n']:02d}.png"), os.path.join(OUT, "sheet.png"))      # 書き終わりかけの紙（taku_clip.py が、アプリの画面へ裏返す）
XCAM = {"ana": (((.26, -.66, 1.50), (-.03, .48, 1.14), 36), ((.25, -.57, 1.48), (-.02, .48, 1.13), 38)), "kaku": ((.40, 44), (.36, 46)), "toki": (((.66, -1.16, 1.36), (-.24, .40, 1.13), 36), ((.54, -1.06, 1.34), (-.24, .40, 1.13), 37))}
XB = dict(sh=.10, c=(-.06, .315, .955), tilt=38, turn=-4)      # 書く人を寄せる量・バインダーの真ん中・手前へ傾ける角度・ねじり

def clock_(h): XHD[0].rotation_euler = (0, math.tau * h / 12, 0); XHD[1].rotation_euler = (0, math.tau * h, 0)      # 壁の時計を h 時にする
def nigiru(H, M_, tip):
    """ペンを持つ手: 親指と人さし指でつまみ、中指で下から支え、薬指と小指は曲げる（指をのばしたままだと、ペンが手の甲に乗って見える）。返すのは、ペンの向き（親指と人さし指の間を通って、手の甲の上へ）"""
    HM = M_ @ Matrix.LocRotScale(H.location, H.rotation_euler, H.scale); Li = HM.inverted(); d = (HM @ V3((-.026, .006, .030)) - tip).normalized(); P = lambda s_: Li @ (tip + d * s_); K_ = sorted((c for c in H.children if c.name.startswith("fing")), key=lambda c: c.location.x); th = next(c for c in H.children if c.name.startswith("thumb"))
    for o, b, t, w_ in ((K_[0], V3((-.020, .026, .012)), P(.027) + V3((.004, .009, .006)), 1.15), (K_[1], V3((-.004, .030, .004)), P(.020) + V3((.011, .002, -.002)), 1.1), (K_[2], V3((.012, .028, .000)), V3((.010, .040, -.024)), 1.15), (K_[3], V3((.026, .020, -.002)), V3((.022, .030, -.026)), 1.1), (th, V3((-.034, -.006, -.002)), P(.030) + V3((-.010, -.004, .000)), 1.1)):
        v = t - b; o.location = (b + t) / 2; o.rotation_euler = v.to_track_quat("Y", "Z").to_euler(); o.scale = (w_, max(1.2, v.length / 2 / .0105 + .55), w_)
    return d
def pose_x(x):
    """x＝2000番からの秒"""
    keys = list(XD); a_ = 0.0
    for key in keys:
        if x < a_ + XD[key] or key == keys[-1]: break
        a_ += XD[key]
    u, d = x - a_, XD[key]; k = u / d; NOW[0] = 0; tb = T_HAND + TUP - .04 - TI["hand"]; pose_raw(tb); d_ = NEARD(tb)
    while NEAR_H: NEAR_H.pop().hide_render = False
    for k_ in (0, 1): PEOPLE[f"c{k_}"]["root"].location = PEOPLE[f"c{k_}"]["root"].location + Rz(k_) @ V3((0, d_, 0)); pull_chair(f"chM{k_}", (0, 0, 0), k_, 0)
    vis(STK, True); vis(FRONT, False)
    nP = PENJ["n"]; r8 = PENJ["row8"]; v_ = {"ana": 0.0, "kaku": min(float(r8), max(0, u - .10) / (d - .25) * r8), "toki": min(float(nP), r8 + u / d * (nP - r8))}[key]; n_ = int(v_); STX.image = SIMG[n_]
    # バインダー: 奥の人（席2）の手の中。手前（本人の側）へ傾ける
    ph_ = math.radians(XB["tilt"]); up_ = V3((0, -math.cos(ph_), math.sin(ph_))); nr_ = V3((0, math.sin(ph_), math.cos(ph_))); rt_ = up_.cross(nr_); XR.location = V3((XB["c"][0], XB["c"][1], XB["c"][2] + .004 * math.sin(u * 1.9))); XR.rotation_euler = (Matrix((rt_, up_, nr_)).transposed() @ Matrix.Rotation(math.radians(XB["turn"]), 3, "Z")).to_euler(); MX = XR.matrix_basis.copy()
    wr = lambda px, py, h=0: MX @ V3(((px - .5) * SHW, (.5 - py) * SHH, h)); q9 = u * 15; j_ = min(nP, n_ + (key == "kaku" and n_ < r8)); pp = [a_1 + (b_1 - a_1) * ramp(v_ - n_, 0, .95) for a_1, b_1 in zip(PENJ["pen"][max(0, j_ - 1)] if key != "ana" else PENJ["pen"][j_], PENJ["pen"][j_])];      # 次の字へは、ペンをすべらせて動かす（1コマで飛ばない）
    busy = 1.0 if key != "toki" else ease(sg(math.sin(u * 2.4 + .4), .1, .5)); tip = wr(pp[0] + .008 * math.sin(q9), pp[1] + .009 * math.cos(q9 * 1.3), .0008 + .030 * (1 - busy))
    q = PEOPLE["c2"]; B = q["body"]; q["root"].location = q["root"].location + Rz(2) @ V3((0, XB["sh"], 0)); pull_chair("chM2", (0, 0, 0), 2, -XB["sh"]); legs_pose(q, 1); M_ = Matrix.LocRotScale(q["root"].location, q["root"].rotation_euler, q["root"].scale); Mi = M_.inverted(); lm_ = B.get("lean_max"); B["lean_max"] = .05
    ax_ = (rt_ * .46 - up_ * .34 + nr_ * .82).normalized(); g_ = tip + ax_ * .046; hl_ = MX @ V3((-SHW / 2 - .020, -SHH / 2 + .030, -.012)); f_ = (up_ * .8 - rt_ * .5).normalized()      # ペンの向き（右手前へ寝かせる）・指でつまむ所・紙の左のふちを持つ左手
    for _ in range(2): pose_body(B, Mi @ (g_ - f_ * .036 - nr_ * .004), Mi @ hl_); f_ = (M_ @ V3(B["R"]["hand"].location) - M_ @ V3(B["R"]["eb"].location)).normalized()
    B["lean_max"] = lm_
    vis([sh for _, sh_, so_, _, _ in q["legs"] for sh in [sh_, so_] + list(sh_.children_recursive) + list(so_.children_recursive)], False)
    h_ = M_ @ V3(B["R"]["hand"].location) + f_ * .036 + nr_ * .006; XPEN.location = tip; XPEN.rotation_quaternion = nigiru(B["R"]["hand"], M_, tip).to_track_quat("Z", "Y"); B["head"].rotation_euler = (math.radians(24), 0, math.radians(4) + .04 * math.sin(u * 2.1)); face_set(FACES, 202, "worry")
    for i_, nm_ in enumerate(("c0", "c1", "c3")):      # 待つ人: 頬づえ・よそ見
        b_ = PEOPLE[nm_]["body"]; R0_, L0_ = V3(b_["R"]["rest"]), V3(b_["L"]["rest"]); w_ = ease(sg(math.sin(u * 1.3 + i_ * 1.9 + (1.0 if key == "toki" else 0)), .0, .7)); pose_body(b_, R0_.lerp(V3((.045, -.590, 1.190)), w_), L0_); b_["head"].rotation_euler = (b_["head"].rotation_euler[0], .10 * w_, .22 * math.sin(u * 1.1 + i_ * 2.2)); face_set(FACES, 200 + int(nm_[1]), "worry")
    k = 1 - (1 - k) ** 1.6
    if key == "kaku":      # 書く人の目線: 紙に正対した上から
        (h0, l0), (h1, l1) = XCAM[key]; hh = h0 + (h1 - h0) * k; tgt = wr(.5, .50); loc = tgt + nr_ * hh + up_ * -.05; cam_data.lens = (l0 + (l1 - l0) * k) * WIDE; cam.location = loc; z_ = (loc - tgt).normalized(); x_ = up_.cross(z_).normalized(); cam.rotation_euler = Matrix((x_, z_.cross(x_), z_)).transposed().to_euler()
    else:
        A_, B_c = XCAM[key]; loc, tgt = V3(A_[0]).lerp(V3(B_c[0]), k), V3(A_[1]).lerp(V3(B_c[1]), k); cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = (A_[2] + (B_c[2] - A_[2]) * k) * WIDE
    cam_data.shift_x = cam_data.shift_y = 0; cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = 4.0 if key == "kaku" else 5.6
    if key == "kaku":      # 腕だけ残して、体と頭をかくす（カメラが頭の中にいる）
        keep = set(); [keep.update([a_] + list(a_.children_recursive)) for S_ in "RL" for a_ in (B[S_].get(q_) for q_ in ("ua", "fa", "hand", "eb", "shd", "slv")) if a_]
        for o in q["root"].children_recursive:
            if o not in keep and o.type != "EMPTY" and not o.hide_render: o.hide_render = True; NEAR_H.append(o)
        for o in bpy.data.objects:
            if o.name.startswith("chM2") and o.type != "EMPTY" and not o.hide_render: o.hide_render = True; NEAR_H.append(o)
    out_ = {"ana": (0, 1, 3), "kaku": (0, 1, 3), "toki": (0, 1)}[key]      # 画面の端や首で切れて写る人は、いすごと出さない（この動画のほかの寄りの絵と同じ）
    for o in [o for n_2 in out_ for o in PEOPLE[f"c{n_2}"]["root"].children_recursive] + [o for o in bpy.data.objects if o.name.startswith(tuple(f"chM{n_2}" for n_2 in out_))]:
        if o.type != "EMPTY" and not o.hide_render: o.hide_render = True; NEAR_H.append(o)
    for o in (bpy.data.objects["ch"], bpy.data.objects["cm"]): o.hide_render = True; NEAR_H.append(o)
    clock_(7.2 + (.15 + .70 * u / d if key == "toki" else 0))
    for o in CASE: o.hide_render = False
    INW.hide_render = True; [setattr(o_, "hide_render", True) for o_ in INC]; vis(CEIL, True); sc.view_settings.exposure = .10; bpy.context.view_layer.update()

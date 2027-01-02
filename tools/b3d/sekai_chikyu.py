# -*- coding: utf-8 -*-
"""地球と旗（sekai3d.py が読む）。地球は、半径1・まん中が (0, 0, 0)・北が +z・東経0度が +x。陸は少しもり上げる。国境は描かない"""
BASHO = dict(hk=(114.2, 22.3), tw=(121.0, 23.8), sc=(104.1, 30.7), vn=(107.9, 16.0), us=(-98.0, 39.0), cn=(116.4, 39.9), jp=(138.5, 36.2), w14=(2.35, 48.86), w17=(-115.1, 36.2), w22=(16.4, 48.2), w25=(139.7, 35.7), w28=(-74.0, 40.7))      # w＝世界麻雀の開催地（パリ・ラスベガス・ウィーン・東京・ニューヨーク）  旗を立てる所（経度, 緯度）。ベトナムは中部・アメリカは国のまん中
JUN = ("hk", "tw", "sc", "vn", "us", "cn", "jp"); NAMAE = dict(hk="香港", tw="台湾", sc="四川", vn="ベトナム", us="アメリカ", cn="中国の公式ルール", jp="日本"); HATA = dict(hk="hk", tw="tw", sc="cn", vn="vn", us="us", cn="cn", jp="jp", w14="fr", w17="us", w22="at", w25="jp", w28="us")
def gp(lo, la, r=1.0): a, b = math.radians(lo), math.radians(la); return V3((math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b))) * r
def waku3(lo, la): a = math.radians(lo); n = gp(lo, la); e = V3((-math.sin(a), math.cos(a), 0)); return e, n.cross(e), n      # 東・北・上
def chikyu_mesh():
    if "chikyu" in X3._T: return X3._T["chikyu"]
    im = bpy.data.images.load(os.path.join(TEX, "earth_h.png"), check_existing=True); w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); hh = px.reshape(h, w, 4)[..., 0]; nx, ny = 900, 450; lo = np.linspace(-180, 180, nx + 1); la = np.linspace(-90, 90, ny + 1); X_, Y_ = np.meshgrid(lo, la); r = 1 + .016 * hh[np.clip(((Y_ + 90) / 180 * h).astype(int), 0, h - 1), ((X_ + 180) / 360 * w).astype(int) % w]; a, b = np.radians(X_), np.radians(Y_); V = np.stack([np.cos(b) * np.cos(a) * r, np.cos(b) * np.sin(a) * r, np.sin(b) * r], -1).reshape(-1, 3); I = np.arange((nx + 1) * (ny + 1)).reshape(ny + 1, nx + 1); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1)
    me = bpy.data.meshes.new("chikyu"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel().astype(np.float32)); me.loops.add(len(F)); me.loops.foreach_set("vertex_index", F.astype(np.int32)); n = len(F) // 4; me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(n, dtype=np.int32) * 4); me.polygons.foreach_set("use_smooth", np.ones(n, bool)); u = me.uv_layers.new(); uv = np.stack([(X_ + 180) / 360, (Y_ + 90) / 180], -1).reshape(-1, 2)[F]; u.data.foreach_set("uv", uv.ravel().astype(np.float32)); me.update(calc_edges=True); me.materials.append(e_mat("earth", .10, .75)); X3._T["chikyu"] = me; return me
def chikyu(p=(0, 0, 0), k=1.0, rot=(0, 0, 0)):
    o = add(bpy.data.objects.new("chikyu", chikyu_mesh())); o.location = p; o.scale = (k,) * 3; o.rotation_euler = rot; m = bpy.data.materials.get("taiki")
    if not m: m = mat("taiki", "#8FD0FF", .5, 1.0); nt = m.node_tree; w = nt.nodes.new("ShaderNodeLayerWeight"); w.inputs["Blend"].default_value = .35; q = nt.nodes.new("ShaderNodeMapRange"); q.inputs[1].default_value = .55; q.inputs[2].default_value = .97; q.inputs[3].default_value = 0; q.inputs[4].default_value = .55; b = nt.nodes["Principled BSDF"].inputs; nt.links.new(w.outputs["Facing"], q.inputs[0]); nt.links.new(q.outputs[0], b["Alpha"]); b["Base Color"].default_value = (0, 0, 0, 1)
    a = tama(p, 1.035 * k, m); a.name = "taiki"; a.visible_shadow = False; return o
def hosizora():
    """星空（まわりの暗い青と、小さな星）"""
    sora("#060B2A", "#16256A", 1.0, False); rd = random.Random(8); P = []
    for _ in range(500): z = rd.uniform(-1, 1); a = rd.uniform(0, TAU); q = math.sqrt(1 - z * z); P.append((26 * q * math.cos(a), 26 * q * math.sin(a), 26 * z))
    for j, r in enumerate((.022, .034, .055)): o = tsubu(P[j::3], r, M("#FFF3D0", .5, 7), 6); o.name = f"hosi{j}"
def nuno_hata(n, w, h, q=1.0, t=0.0, fuka=.10, name="hataN"):
    """はためく旗の布（左はしが x 0・上が z 0。x は東・z は上）。q＝開いた割合"""
    nx, nz = 26, 8; V = []
    for j in range(nz + 1):
        for i in range(nx + 1): s = i / nx; A = fuka * w * s ** .8 * (1 + 1.2 * (1 - q)); V.append((w * s * (.06 + .94 * q), A * math.sin(s * 7.5 - t * 11) * .55, -h * j / nz - .10 * h * s * math.sin(s * 5 - t * 11 + 1) * .5 - (1 - q) * .5 * h * s))
    me = bpy.data.meshes.new("hata"); me.from_pydata(V, [], [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)]); u = me.uv_layers.new(); [setattr(u.data[l], "uv", ((me.loops[l].vertex_index % (nx + 1)) / nx, 1 - (me.loops[l].vertex_index // (nx + 1)) / nz)) for l in range(len(me.loops))]; me.materials.append(e_mat("hata_" + n, .28, .8)); me.shade_smooth(); return add(bpy.data.objects.new(name, me))
def hata(n, M4, k=1.0, q=1.0, t=0.0, name="hata", sao=1.0):
    """旗（さお・金の玉・布）。M4＝置く所（x＝東・z＝さおの向き）。k＝布の幅（m）。sao＝さおの長さの倍"""
    e = add(bpy.data.objects.new(name, None)); h = k * (10 / 19 if n == "us" else 2 / 3); Z = h * 1.9 * sao; g = M("#F2C65A", .25, .2, .8); O = [cyl((0, 0, Z / 2), k * .022, Z, M("#F4F4F0", .3, co=.4), 16), tama((0, 0, Z + k * .03), k * .045, g), cyl((0, 0, k * .012), k * .09, k * .024, g, 24)]
    c = nuno_hata(n, k, h, q, t, name=name + "N"); c.location = (k * .022, 0, Z - k * .01); O.append(c); [(setattr(o, "parent", e), setattr(o, "name", f"{name}_{i}")) for i, o in enumerate(O)]; e.matrix_world = M4; return e
def hata_g(kk, k=.15, q=1.0, t=0.0, kata=.9, ue=0.0):
    """地球の上の旗。kata＝さおを北へ倒す割合（手前から見て、立って見える）。四川とベトナムは、西へなびかせる（となりの旗と重ならないように。布のうら側が見える形）"""
    E, N, U = waku3(*BASHO[kk]); z = (U + N * kata).normalized(); x = E * (-1 if kk in ("sc", "vn") else 1); y = z.cross(x); R = Matrix((x, y, z)).transposed().to_4x4(); R.translation = gp(*BASHO[kk], 1.012 + ue); return hata(HATA[kk], R, k, q, t, f"hg_{kk}")
def gcam(lo, la, d, sita=24, lens=50, me=0.0, yoko=0.0, fs=None):
    """地球を見るカメラ: (lo, la) の上を、南へ sita 度ずれた所から見る。d＝地球のまん中からの長さ・me＝見る所を、北へずらす度"""
    p = gp(lo + yoko, la - sita, d); cam(p, gp(lo, la + me, 1.0) if d < 2.2 else gp(lo, la + me, 1.0) * max(0, 1 - (d - 2.2) / 1.2), lens, fs); c = sc.camera; return c
def gtaiyo(lo, la, k=1.0):
    """カメラの左上から照らす日の光"""
    E, N, U = waku3(lo, la); p = (U * 1.0 + N * .55 - E * .75) * 6; l = bpy.data.lights.new("L", "SUN"); l.energy = 4.2 * k; l.angle = .05; l.color = hx("#FFF3DC")[:3]; o = add(bpy.data.objects.new("taiyo", l)); o.rotation_euler = (-p).to_track_quat("-Z", "Y").to_euler(); l = bpy.data.lights.new("L", "SUN"); l.energy = .9 * k; l.angle = .3; l.color = hx("#9CC8FF")[:3]; o = add(bpy.data.objects.new("taiyo2", l)); o.rotation_euler = (-(U + E * .9 - N * .3)).to_track_quat("-Z", "Y").to_euler()
def tobu_hai(a, b, q, h=.16, c="z7", col=None, k=.30, nagai=False):
    """a → b へ、地球の上を飛ぶ牌と、金の点の道。q＝0〜1。nagai＝東まわりで、遠いほうを通る"""
    (x0, y0), (x1, y1) = BASHO[a], BASHO[b]; dx = (x1 - x0 + 180) % 360 - 180; dx = dx + 360 if (nagai or b in ("us", "cn")) and dx < 0 else dx; P = lambda s: gp(x0 + dx * s, lerp(y0, y1, s) + (14 if abs(dx) > 60 else 0) * math.sin(math.pi * s), 1.03 + h * math.sin(math.pi * s)); n = max(8, int(abs(dx) / 4))
    for i in range(1, n):
        s = i / n
        if s < q: tama(P(s), .0062 + .0042 * (abs(dx) > 60), M("#FFD24A", .4, 2.5)).name = f"michi{i}"
    if q < .995:
        p, d = P(q), (P(min(1, q + .01)) - P(max(0, q - .01))).normalized(); u = p.normalized(); R = Matrix((d.cross(u), d, u)).transposed(); o = tile(back(c, col), p, (0, 0, 0), k * (.9 + .5 * math.sin(math.pi * q))); o.rotation_euler = (R @ Matrix.Rotation(TAU * q, 3, "Y")).to_euler(); o.name = "tobuhai"
    return lambda s: (x0 + dx * s, lerp(y0, y1, s) + (8 if abs(dx) > 60 else 0) * math.sin(math.pi * s))

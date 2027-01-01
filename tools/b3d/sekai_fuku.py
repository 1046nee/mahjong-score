# -*- coding: utf-8 -*-
"""7か所の人の、髪・服・帽子（sekai_hito.py が読む）。**体の作り・顔の大きさは共通のまま**（scene.py）。頭（顔と髪）は、その人の分を build_player で作って、いつもの体の頭に付けかえる。服は、胴・そで・ズボンの色と布を替えて、えり・ボタン・帯などを足す
服は、その場所で本当に着られる物だけ: 香港＝旗袍（チーパオ）と、えりの立った上着／台湾＝花柄の布の服・屋台の前かけ／四川＝藍染め・麻の上着／ベトナム＝アオザイと、すげ笠・布を巻いた帽子／アメリカ＝カーディガンと真珠／大会＝そろいのポロシャツと名札／日本＝会社帰りのシャツ・パーカー"""
_bp = build_player; CC = {}; NOW_F = {}; FMOTO = []
def _men(b, h):
    """胴の前の面の y（胴の中の x, z から）"""
    Wd, D, R_, H_ = .124 * b, .0925 * b, .072, .14 * h
    def f(x, z, d=.0022, s=1): k = .5 - z / (2 * H_); x0 = x / (.93 + .15 * k); dx, dz = max(0, abs(x0) - (Wd - R_)), max(0, abs(z) - (H_ - R_)); return s * (((D - R_) + math.sqrt(max(0, R_ * R_ - dx * dx - dz * dz))) * (.95 + .13 * k) + d)
    return f
def katamari(nm, f, par):
    """f() の形を1つにまとめて、par（胴・頭）に付ける"""
    L = SW.matomeru(nm, f, MOTO); o = L[0]; o.parent = par; o.matrix_parent_inverse = Matrix(); return o
def _eri(b, h, c, c2=None, t=.026):      # 立ちえり
    z = .14 * h; SW.C((0, -.004, z + .004), .077, t, c, seg=40, r2=.072); SW.W((0, -.004, z + .004 + t / 2), .0725, c2 or c, .0028, n=40); SW.W((0, -.004, z - .008), .079, c2 or c, .0024, n=40)
def _hin(f, x, z, c, r=.0062, yoko=True):      # 布のボタン（結び玉と、左右の輪）
    y = f(x, z, .004); SW.S((x, y, z), r, c); yoko and [SW.H([(x + s * .006, y, z), (x + s * .016, f(x + s * .016, z + .004, .003), z + .004), (x + s * .024, f(x + s * .024, z, .003), z), (x + s * .016, f(x + s * .016, z - .004, .003), z - .004), (x + s * .006, y, z)], .0017, c) for s in (-1, 1)]
def f_qipao(c2):
    def g(b, h):
        f = _men(b, h); H_ = .14 * h; _eri(b, h, c2[0], c2[1]); P = [(.0 + .088 * b * s, H_ - .030 - .070 * s ** 1.6) for s in np.linspace(0, 1, 12)]; SW.H([(x, f(x, z, .003), z) for x, z in P], .0030, c2[1]); SW.H([(x, f(x, z, .003), z - .007) for x, z in P], .0016, c2[1]); [_hin(f, *P[i], c2[1], .0055) for i in (1, 6, 10)]; SW.H([(x, f(x, -H_ + .010, .003), -H_ + .010) for x in np.linspace(-.095 * b, .095 * b, 14)], .0026, c2[1])
    return g
def f_tang(c, c2):
    def g(b, h):
        f = _men(b, h); H_ = .14 * h; _eri(b, h, c, c2); SW.H([(0, f(0, z, .0015), z) for z in np.linspace(H_ - .022, -H_ + .02, 12)], .0016, c2); [_hin(f, 0, H_ - .040 - .052 * i, c2) for i in range(4)]; [SW.B((s * .062, f(s * .062, -.060, .001), -.060), (.048, .004, .046), c, bev=.002) for s in (-1, 1)]; [SW.B((s * .062, f(s * .062, -.040, .0025), -.038), (.050, .004, .008), c2, bev=.001) for s in (-1, 1)]
    return g
def f_ao(c, c2, hana_=True):      # アオザイ: 立ちえり・肩から脇への合わせ・胸の花の刺しゅう
    def g(b, h):
        f = _men(b, h); H_ = .14 * h; _eri(b, h, c, c2, .030); P = [(.020 + .070 * b * s, H_ - .026 - .050 * s) for s in np.linspace(0, 1, 9)]; SW.H([(x, f(x, z, .0025), z) for x, z in P], .0018, c2); [SW.S((x, f(x, z, .004), z), .0042, c2) for x, z in P[1::3]]
        if hana_:
            for x, z, r, q in ((-.040, .030, .021, "#F7D04A"), (-.010, -.030, .024, "#F58AA8"), (.040, -.062, .019, "#F7D04A"), (-.052, -.078, .017, "#FFFFFF")): [SW.S((x + math.cos(a) * r * .55, f(x, z, .0035), z + math.sin(a) * r * .55), r * .42, q, (1, .22, 1)) for a in np.linspace(0, math.tau, 6)[:-1]]; SW.S((x, f(x, z, .006), z), r * .28, "#F0852A", (1, .5, 1))
            SW.H([(-.055 + .11 * s, f(-.055 + .11 * s, .05 - .15 * s + .02 * math.sin(s * 9), .002), .05 - .15 * s + .02 * math.sin(s * 9)) for s in np.linspace(0, 1, 16)], .0020, "#3F8A4E")
    return g
def s_ao(c):      # アオザイの、前と後ろに長くたれる布（立つ時だけ）
    def g(b, h):
        for s in (1, -1):
            V = []; n = 10
            for j in range(n + 1): q = j / n; w = .084 * b + .022 * q; z = -.14 * h + .030 - .195 * q; y = s * (.088 * b + .012 * q + .004 * math.sin(q * 6)); V += [(-w, y * .80, z), (-w * .5, y, z), (w * .5, y, z), (w, y * .80, z)]
            me = bpy.data.meshes.new("suso"); me.from_pydata(V, [], [(4 * j + i, 4 * j + i + 1, 4 * j + i + 5, 4 * j + i + 4) for j in range(n) for i in range(3)]); me.materials.append(c if not isinstance(c, str) else SW.M(c, .7)); me.shade_smooth(); o = add(bpy.data.objects.new("suso", me)); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .004
    return g
def s_skirt(c, l=.13, hiroi=.045):
    def g(b, h): o = SW.C((0, .0, -.14 * h + .020 - l / 2), .135 * b + hiroi, l, c, seg=48, r2=.122 * b) if isinstance(c, str) else X.cyl((0, .0, -.14 * h + .020 - l / 2), .135 * b + hiroi, l, c, 48, 0, .122 * b); o.scale = (1, .82, 1)
    return g
def f_cardi(c, c2):      # カーディガン: 白いブラウスの前・丸いえり・真珠の首かざり・ボタン
    def g(b, h):
        f = _men(b, h); H_ = .14 * h; wm = SW.M("#FFFDF6", .7); n = 14; V = []
        for j in range(n + 1): q = j / n; z = H_ - .012 - (2 * H_ - .030) * q; w = .046 - .030 * q; V += [(x, f(x, z, .0020), z) for x in (-w, -w / 2, 0, w / 2, w)]
        me = bpy.data.meshes.new("mae"); me.from_pydata(V, [], [(5 * j + i, 5 * j + i + 1, 5 * j + i + 6, 5 * j + i + 5) for j in range(n) for i in range(4)]); me.materials.append(wm); me.shade_smooth(); add(bpy.data.objects.new("mae", me)); [SW.H([V[5 * j + i] for j in range(n + 1)], .0026, c2) for i in (0, 4)]
        [SW.S((s * .040, .050, H_ + .004), .036, wm, (1.05, .62, .22), (.75, s * .30, s * -.55)) for s in (-1, 1)]; SW.C((0, -.004, H_ - .002), .078, .012, wm)
        for i in range(25): a = math.pi * (i / 24) * 1.16 - .08 * math.pi; x, q = .070 * math.cos(a), math.sin(a); z = H_ + .010 - .034 * max(0, q); SW.S((x, .006 + .068 * max(-.3, q) + .010, z), .0072, "#FFFDF8", r=.15, co=.8)
        [SW.S((.0, f(0, H_ - .075 - .040 * i, .004), H_ - .075 - .040 * i), .0052, "#F4E3B8", co=.6) for i in range(4)]
    return g
def f_apron(c):
    def g(b, h):
        f = _men(b, h); H_ = .14 * h; V = []; n = 10
        for j in range(n + 1): q = j / n; z = .060 - (H_ + .050) * q; w = .058 + .040 * min(1, q * 2); V += [(x, f(x, z, .0035), z) for x in np.linspace(-w, w, 9)]
        me = bpy.data.meshes.new("mk"); me.from_pydata([tuple(v) for v in V], [], [(9 * j + i, 9 * j + i + 1, 9 * j + i + 10, 9 * j + i + 9) for j in range(n) for i in range(8)]); me.materials.append(SW.M(c, .8)); me.shade_smooth(); add(bpy.data.objects.new("mk", me)); [SW.H([(s * (.056 - .004 * q), f(s * .054, .060 + .070 * q, .003), .060 + .070 * q) for q in (0, .5, 1)], .0045, c) for s in (-1, 1)]; SW.B((0, f(0, -.050, .0055), -.050), (.070, .004, .050), "#F4E3B8", bev=.002); SW.S((-.018, f(0, -.046, .009), -.046), .010, "#3A1E14", (1, .3, 1)); SW.S((.004, f(0, -.050, .009), -.056), .010, "#3A1E14", (1, .3, 1)); SW.S((.022, f(0, -.044, .009), -.042), .010, "#3A1E14", (1, .3, 1))
        [SW.L((s * .072, .0, H_ + .006), (s * .040, .080, H_ - .030), .014, "#FFFFFF", .011) for s in (-1, 1)]; SW.H([(.076 * math.cos(a), -.004 + .074 * math.sin(a), H_ + .006) for a in np.linspace(math.pi, math.tau, 14)], .014, "#FFFFFF")
    return g
def f_meisatu(c="#F2C65A", tx="#B8242E"):      # 大会の名札
    def g(b, h): f = _men(b, h); H_ = .14 * h; [SW.H([(s * .060 * (1 - q) ** .8, f(s * .05 * (1 - q), H_ - .02 - .13 * q, .004), H_ - .010 - .135 * q) for q in np.linspace(0, 1, 8)], .0030, tx) for s in (-1, 1)]; SW.B((0, f(0, -.045, .006), -.045), (.066, .005, .050), "#FFFFFF", bev=.003); SW.B((0, f(0, -.045, .0095), -.028), (.064, .003, .014), tx, bev=.001); [SW.B((0, f(0, -.045, .0095), -.046 - .011 * i), (.044 - .012 * i, .002, .005), "#4A5670", bev=.0008) for i in range(2)]
    return g
def f_parka(c, c2):
    def g(b, h): f = _men(b, h); H_ = .14 * h; SW.W((0, -.010, H_ - .006), .080, c, .020, n=40); SW.S((0, -.090, H_ - .018), .060, c, (1.2, .55, .62)); [(SW.L((s * .026, f(.026, H_ - .03, .006), H_ - .022), (s * .028, f(.028, H_ - .09, .005), H_ - .088), .0035, c2), SW.S((s * .028, f(.028, H_ - .09, .005), H_ - .092), .0050, c2)) for s in (-1, 1)]; SW.B((0, f(0, -.070, .004), -.072), (.120, .012, .058), c, bev=.006); SW.H([(x, f(x, -.042, .010), -.043) for x in np.linspace(-.054, .054, 8)], .0022, c2)
    return g
def f_maru(c):      # 丸くびのTシャツ
    def g(b, h): SW.W((0, -.004, .14 * h - .006), .078, c, .0085, n=40)
    return g
def f_shirt(c, c2="#FFFFFF"):      # 開いたえりのシャツ・胸ポケット
    def g(b, h): f = _men(b, h); H_ = .14 * h; [SW.S((s * .040, .052, H_ - .004), .038, c, (.92, .55, .20), (.95, s * .25, s * -.60)) for s in (-1, 1)]; [SW.S((0, f(0, H_ - .060 - .045 * i, .003), H_ - .060 - .045 * i), .0052, c2, (1, .5, 1)) for i in range(4)]; SW.B((.055, f(.055, .020, .002), .016), (.050, .005, .050), c, bev=.002); SW.B((.055, f(.055, .020, .0045), .040), (.052, .004, .008), c2, bev=.001)
    return g
# ---- 頭の物（頭の中の座標。頭の半径 .115・目の高さ -.02・大きさは 1.5倍で出る）
def a_hana(x=.118, y=.02, z=.075, c="#E0303A", c2="#FFD24A"):
    def g(): [SW.S((x + .006 * math.cos(a), y + .022 * math.cos(a), z + .022 * math.sin(a)), .0165, c, (.55, 1, 1)) for a in np.linspace(0, math.tau, 6)[:-1]]; SW.S((x + .012, y, z), .0095, c2)
    return g
def a_mimi(c="#F7F3E8", r=.0115):
    def g(): [SW.S((s * .117, .030, -.070), r, c, r=.15, co=.8) for s in (-1, 1)]
    return g
def a_kasa():      # すげ笠（三角の、葉を編んだ笠）・あごのひも
    def g():
        n = 60; V, F = [], []; R_, Z0, Z1 = .222, .052, .232; L_ = [(0.0, Z1)] + [(R_ * q, Z1 - (Z1 - Z0) * q ** 1.04) for q in np.linspace(.12, 1, 9)]
        for r, z in L_[1:]: V += [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z + .0011 * (i % 2)) for i in range(n)]
        V.append((0, 0, Z1)); [F.append((i, (i + 1) % n, len(V) - 1)) for i in range(n)]; [F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n)) for j in range(len(L_) - 2) for i in range(n)]; me = bpy.data.meshes.new("kasa"); me.from_pydata(V, [], F); me.materials.append(SW.M("#F0DDAE", .75)); me.shade_smooth(); o = add(bpy.data.objects.new("kasa", me)); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .003
        [SW.W((0, 0, z), r, "#CFA868", .0017, n=60) for r, z in L_[2:]]; SW.S((0, 0, Z1 + .002), .009, "#CFA868")
    return g
def a_makimono(c, c2):      # 布を巻いた帽子（輪のような形。正装）
    def g(): [SW.W((0, -.010, .070 + .012 * i), .128 + .004 * math.sin(i * 1.2), (c, c2)[i % 2], .0125, (-.16, 0, 0), 48) for i in range(5)]; SW.S((0, -.022, .112), .118, c, (1, 1, .36), (-.16, 0, 0))
    return g
def a_boushi(c, c2):      # つばの広い布の帽子
    def g(): SW.C((0, -.004, .098), .140, .090, c, seg=48, r2=.108); SW.S((0, -.004, .142), .108, c, (1, 1, .16)); SW.C((0, -.004, .054), .182, .020, c, seg=48, r2=.140); SW.W((0, -.004, .068), .1415, c2, .0065, n=48)
    return g
def a_boushi2(c, c2):      # 前につばのある帽子
    def g(): SW.S((0, -.006, .052), .143, c, (1, 1, .80)); SW.S((0, .120, .060), .085, c, (1.05, 1.0, .10), (-.12, 0, 0)); SW.S((0, -.006, .167), .012, c2)
    return g
def a_kami(c):      # 髪かざりの帯
    def g(): SW.H([(.136 * math.cos(a), .020, .020 + .150 * math.sin(a)) for a in np.linspace(.12, math.pi - .12, 20)], .0085, c)
    return g
NU = lambda n, k=5.0: SW.e_mat(n, 0, .8, False, k); IR = lambda c: SW.M(c, .75)
def GARA(k, cs): return pattern_mat("skg_" + k + "".join(cs), k, list(cs))
#  名前: 髪・目・めがね・女性か・肌 ｜ 胴の布・そで・長そでか・ズボン・くつ・えり(色かNone)・足す服・頭の物・立つ時のすそ
LOOK = dict(
    hk1=dict(hair=("updo", "#1A1614"), eyes="matsuge", fem=True, mune=lambda: NU("kohana"), eri=None, pants=SKIN, kutu="#C23A30", fu=f_qipao(("#0E5A60", "#F2C65A")), at=(a_hana(), a_mimi("#F2C65A", .009)), suso=lambda: s_skirt(NU("kohana"), .115, .004)),
    hk2=dict(hair=("slick", "#1E1A18"), eyes="nikkori", mune=lambda: IR("#F6EFD8"), eri=None, pants="#3A3A44", fu=f_shirt("#FFF9E8", "#B8392E")),
    hk3=dict(hair=("side_part", "#8C8C8C"), eyes="pachi", glasses=["#2A2420", "round"], mune=lambda: IR("#7A2430"), sode="#7A2430", naga=True, eri=None, pants="#22242A", fu=f_tang("#7A2430", "#F2C65A")),
    tw1=dict(hair=("bob", "#2A1E1A"), eyes="matsuge", fem=True, mune=lambda: NU("hanagara", 4.6), eri=None, pants="#2E4F8A", fu=f_maru("#2E8A56"), at=(a_hana(.120, .03, .070, "#FFFFFF", "#F2C65A"),)),
    tw2=dict(hair=("kakugari2", "#1E1A18"), eyes="nikkori", mune=lambda: IR("#F4F4EE"), eri=None, pants="#3A4650", fu=f_apron("#2E9A6A"), at=(a_boushi("#E8C23A", "#C8452E"),)),
    tw3=dict(hair=("mush", "#3A2418"), eyes="pachi", glasses=["#22303A", "round_thick"], mune=lambda: GARA("rings", ("#F7F3E6", "#2F7FC8")), eri=None, pants="#5A6A78", fu=f_maru("#2F7FC8")),
    sc1=dict(hair=("bun_pony", "#1E1816"), eyes="matsuge", fem=True, mune=lambda: NU("aizome", 5.5), eri=None, pants="#2A3348", fu=f_tang("#22427F", "#F4F6FA"), at=(a_mimi("#4FB0A0"),)),
    sc2=dict(hair=("slick", "#C9C6C0"), eyes="nikkori", glasses=["#3A2A20", "round"], beard=["mustache", "#D8D5CF"], mune=lambda: IR("#EDE3CC"), sode="#EDE3CC", naga=True, eri=None, pants="#5A4A3A", kutu="#2A2422", fu=f_tang("#EDE3CC", "#8A5A2E")),
    sc3=dict(hair=("short_messy", "#241C18"), eyes="pachi", mune=lambda: IR("#E0662E"), eri=None, pants="#3A4250", fu=f_maru("#FFF3DC")),
    vn1=dict(hair=("long", "#16110F"), eyes="matsuge", fem=True, mune=lambda: IR("#F7C8D6"), sode="#F7C8D6", naga=True, eri=None, pants="#FFFFFF", kutu="#F4A8BE", fu=f_ao("#F7C8D6", "#C8386E"), at=(a_kasa(),), suso=lambda: s_ao("#F7C8D6")),
    vn2=dict(hair=("updo", "#16110F"), eyes="matsuge", fem=True, mune=lambda: IR("#F2B52E"), sode="#F2B52E", naga=True, eri=None, pants="#FFFFFF", kutu="#D8322B", fu=f_ao("#F2B52E", "#C8322B"), at=(a_makimono("#E0A01E", "#F7D05A"),), suso=lambda: s_ao("#F2B52E")),
    vn3=dict(hair=("kakugari2", "#16110F"), eyes="pachi", mune=lambda: IR("#2458A8"), sode="#2458A8", naga=True, eri=None, pants="#FFFFFF", kutu="#22242A", fu=f_ao("#2458A8", "#F2C65A", False), at=(a_makimono("#1C3F80", "#2F6AC0"),), suso=lambda: s_ao("#2458A8")),
    us1=dict(hair=("curly", "#D9A04A"), eyes="matsuge", fem=True, mune=lambda: IR("#F4A0B4"), sode="#F4A0B4", naga=True, eri=None, pants=SKIN, kutu="#D8425A", fu=f_cardi("#F4A0B4", "#D8607E"), at=(a_mimi(),), suso=lambda: s_skirt("#FFFDF6", .13, .06)),
    us2=dict(hair=("curly", "#1E1412"), eyes="matsuge", fem=True, skin="#9A6240", glasses=["#C8323A", "oval"], mune=lambda: IR("#F7D24A"), sode="#F7D24A", naga=True, eri=None, pants="#9A6240", kutu="#3FA99B", fu=f_cardi("#F7D24A", "#E0A01E"), at=(a_mimi("#E8503A"),), suso=lambda: s_skirt("#3FA99B", .13, .06)),
    us3=dict(hair=("perm", "#E4E0DA"), eyes="nikkori", fem=True, glasses=["#4A6A9A", "round"], mune=lambda: IR("#8ED8C4"), sode="#8ED8C4", naga=True, eri=None, pants=SKIN, kutu="#E8785A", fu=f_cardi("#8ED8C4", "#3FA99B"), at=(a_mimi(),), suso=lambda: s_skirt("#F7B8C4", .13, .06)),
    cn1=dict(hair=("ponytail", "#1E1816"), eyes="matsuge", fem=True, mune=lambda: IR("#C8242E"), eri="#FFFFFF", pants="#22304E", fu=f_meisatu()),
    cn2=dict(hair=("short", "#1E1A18"), eyes="pachi", glasses=["#22242A", "rect"], mune=lambda: IR("#F7F7F2"), eri="#C8242E", pants="#22304E", fu=f_meisatu()),
    cn3=dict(hair=("two_block", "#241C18"), eyes="tsuri", mune=lambda: IR("#22407A"), eri="#F2C65A", pants="#22242A", fu=f_meisatu()),
    jp1=dict(hair=("medium", "#4A2E20"), eyes="matsuge", fem=True, mune=lambda: IR("#F4F7FA"), sode="#9CC4E0", naga=True, eri="#FFFFFF", pants="#3A4A5E", fu=f_maru("#9CC4E0")),
    jp2=dict(hair=("side_part", "#1E1A18"), eyes="pachi", glasses=["#22242A", "rect"], mune=lambda: GARA("suit", ("#26364E", "#34486A", "#FFFFFF", "#C8323A")), sode="#26364E", naga=True, eri="#FFFFFF", pants="#26364E", kutu="#22201F"),
    jp3=dict(hair=("short_messy", "#5A3A26"), eyes="nikkori", mune=lambda: IR("#4FA88A"), sode="#4FA88A", naga=True, eri=None, pants="#3A4250", fu=f_parka("#4FA88A", "#FFFFFF")),
    jp4=dict(hair=("side_part", "#1E1A18"), eyes="nikkori", mune=lambda: GARA("suit", ("#26364E", "#34486A", "#FFFFFF", "#C8323A")), sode="#26364E", naga=True, eri="#FFFFFF", pants="#26364E", kutu="#22201F"))
def _tane(i, lk):
    """体 i に、見た目 lk の頭と服を作って、付ける（1回だけ）"""
    d = LOOK[lk]; idx = 200 + i; n = 600 + len(CC); P0 = FOLK[i]; P_0 = dict(P0); [P_0.pop(k, None) for k in ("glasses", "beard", "acc", "strands", "skin", "hair2", "fringe", "belly", "sleeve", "hairline", "nape")]; P_0.update(uniform=("lines", ["#888888"] * 2), collar="#888888", hair=d["hair"], eyes=d["eyes"], fem=d.get("fem", False), **{k: d[k] for k in ("glasses", "beard", "skin") if k in d}); a = {o.name for o in bpy.data.objects}; import bpy.ops as bo; v_ = bo._BPyOpsSubModOp._view_layer_update; bo._BPyOpsSubModOp._view_layer_update = staticmethod(lambda c: None)
    try: _bp(n, P_0)
    finally: bo._BPyOpsSubModOp._view_layer_update = v_
    hd = bpy.data.objects[f"headroot{n}"]; me = bpy.data.objects[f"headroot{idx}"]; L = [o for o in hd.children]
    for o in L: o.parent = me
    K = set(L) | {c for o in L for c in kids(o)}; [bpy.data.objects.remove(o, do_unlink=True) for o in [o for o in bpy.data.objects if o.name not in a and o not in K]]; MOTO.update(o.name for o in K); MESH0.update(o.data.name for o in K if o.type == "MESH"); CURVE0.update(o.data.name for o in K if o.type == "CURVE"); tor = PEOPLE[NM[i]]["body"]["torso"]; b = 1 + (P0["build"] - 1) * .6; h = P0["height"]; E = [katamari(f"fu_{lk}_{i}", lambda: d["fu"](b, h), tor)] if d.get("fu") else []; E += [katamari(f"at_{lk}_{i}{j}", f, me) for j, f in enumerate(d.get("at", ()))]; su = [katamari(f"su_{lk}_{i}", lambda: d["suso"]()(b, h), tor)] if d.get("suso") else []
    CC[i, lk] = dict(kao=list(K), fu=E, suso=su, base=[o for o in K if o.name.startswith(f"mouth{n}")], eyes=[o for o in K if re.match(rf"(eyeo|eyew|iris|pupil|hl|lid|lash|nik|eye){n}-?1", o.name)])
MOTO_KAO = {}
def _mt(o, m): 
    if o.data.materials[0] is not m: o.data.materials[0] = m
def fuku(i, lk, tatu=False):
    """体 i を、見た目 lk にする"""
    idx = 200 + i; hd = bpy.data.objects[f"headroot{idx}"]
    if i not in MOTO_KAO: f = FACE_[i]; keep = set(f["open"] + f["frown"] + f["arc"] + f["brow"] + WOW[i] + HACHI[i]); MOTO_KAO[i] = [o for o in kids(hd) if o not in keep]; f["base0"], f["eyes0"] = f["base"], f["eyes"]
    if (i, lk) not in CC: _tane(i, lk)
    k0 = next((k for k in ("n", "smile", "joy") if 0), None); vis(MOTO_KAO[i], False)
    for (j, l), c in CC.items():
        if j == i: vis(c["kao"] + c["fu"], l == lk); vis(c["suso"], l == lk and tatu)
    c, d = CC[i, lk], LOOK[lk]; FACE_[i]["base"], FACE_[i]["eyes"] = c["base"], c["eyes"]; G = lambda n: bpy.data.objects[n]; _mt(PEOPLE[NM[i]]["body"]["torso"], d["mune"]()); sk = SW.M(d.get("skin", SKIN), .6); so = IR(d["sode"]) if d.get("sode") else d["mune"](); ud = so if d.get("naga") else sk; er = d.get("eri"); B = [G(n) for n in (f"cflap{idx}-1", f"cflap{idx}1", f"placket{idx}", *(f"btn{idx}{k}" for k in range(3)))]; vis(B, er is not None); vis([G(f"cband{idx}")], er is not None); er and [_mt(o, SW.M(er, .6)) for o in B[:3] + [G(f"cband{idx}")]]
    for sx in (-1, 1): [_mt(G(f"{n}{idx}{sx}"), m) for n, m in (("uarm", ud), ("farm", ud), ("elb", ud), ("slv", so), ("shd", so), ("hand", sk))]; [_mt(o, sk) for o in G(f"hand{idx}{sx}").children if o.type == "MESH" and o.data.materials]; pt = SW.M(d["pants"], .7); [_mt(G(f"{n}{idx}{sx}"), pt) for n in ("thigh", "shin", "knee", "legtop", "legjoint")]; _mt(G(f"shoe{idx}{sx}"), SW.M(d.get("kutu", "#F2F2F2"), .5))

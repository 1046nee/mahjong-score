# -*- coding: utf-8 -*-
"""出身地マップ v3 の町（東京・神奈川。墨田区・鎌倉市は towns3d.py）。towns3d.py から exec される（towns3d_east.py の _face_lights・_cams を使う）"""

def _pair(P):
    """2人の町（世田谷区・川崎市）: 2人の立つ所"""
    return [P + Vector((-.6, 0, 0)), P + Vector((.6, .1, 0))]
def _arcade_lights(nm, O, y0, y1, x, col="#FFE2B0"):
    for i in range(int((y1 - y0) / 6)): light(f"{nm}{i}", O + Vector((x, y0 + i * 6, 4)), 300, col, 1.0)

# ---------------- 足立区（石井一馬）: 夕方 ----------------
def town_adachi(O):
    """荒川の広い河川敷と土手・首都高の高架（車のライトが流れる）・河川敷の野球・自転車の人・遠くに西新井大師の山門"""
    kit(); sky("dusk", .6, math.radians(240))
    P = O + Vector((0, 1, 0)); GR = G("ad_grass", "leafy_grass", .3, "#A8A070", "#7A9A4A")
    terrain("ad_dote", O + Vector((0, 0, 0)), 320, 40, GR, lambda x, y: 4 * max(0, 1 - abs(y) / 16) ** .7 - 4 + .08 * fbm(x * .2, y * .2), 90)
    bbox("ad_path", (320, 3, .1), O + Vector((0, 0, .02)), G("ad_asph", "asphalt_02", .4, None, "#6A6A6E"), r=.001)
    terrain("ad_kasen", O + Vector((0, 120, -4)), 900, 200, GR, None, 60, .2)
    bbox("ad_river", (1200, 120, .2), O + Vector((0, 190, -4.2)), water("ad_w", "#B07A6A", .04, 1.0, .3), r=0)
    # 首都高（川に沿って走る高架・車のライトの流れ）
    bbox("ad_hw", (1200, 18, 2.0), O + Vector((0, 260, 14)), M_CONC, r=.005)
    for i in range(24): bbox(f"ad_hwp{i}", (3, 6, 14), O + Vector((-600 + i * 52, 260, 3)), M_CONC, r=.02)
    for sy in (-9, 9): bbox(f"ad_hwf{sy}", (1200, .3, 1.4), O + Vector((0, 260 + sy, 15.6)), pmat("ad_hwf", "#B8BCC0", .5), r=.1)
    CARS = []
    for i in range(30):
        d = 1 if i % 2 else -1; c = fsphere(f"ad_cl{i}", .35, O + Vector((TR.uniform(-500, 500), 260 + d * 4, 15.8)), glow("ad_hl" + str(d), "#FFF6E0" if d > 0 else "#FF3030", 25), (2, 1, 1)); CARS.append((c, c.location.x, d))
    ANIMS.append(("adachi", lambda t: [setattr(c.location, "x", ((x0 - O.x + d * 22 * t + 500) % 1000) - 500 + O.x) for c, x0, d in CARS]))
    # 河川敷: 野球場・サッカーのゴール・自転車の人（動く）
    D = O + Vector((-60, 70, -4)); bbox("ad_dia", (40, 40, .05), D, pmat("ad_dirt", "#B8946A", .95, .2, 10, .2), (0, 0, math.radians(45)), r=.001)
    fence("ad_bf", D + Vector((-25, 30, 0)), D + Vector((25, 30, 0)), 5, pmat("ad_net", "#6E7478", .5), 3)
    crowd("ad_play", D, 10, -15, 15, -15, 15, 0, ("#F4F4F4", "#2E5FA8"), (.9, 1.0))
    BK = []
    for i in range(4):
        b = person_mob(f"ad_bike{i}", O + Vector((TR.uniform(-60, 60), TR.choice((-.6, .6)), .3)), math.pi / 2 if i % 2 else -math.pi / 2, None, .95)
        for sx in (-.5, .5): fsphere(f"ad_bw{i}{sx}", .33, Vector((0, sx, -.0)), M_BLACKW, (.15, 1, 1), b)
        BK.append((b, b.location.x, 1 if i % 2 else -1))
    ANIMS.append(("adachi", lambda t: [setattr(b.location, "x", x0 + d * 4 * t) for b, x0, d in BK]))
    # 遠くの町並み・西新井大師の山門（土手の手前の下）
    for j in range(40): building(f"ad_bd{j}", O + Vector((-600 + j * 30, 340 + TR.uniform(0, 100), -4)), 18, 14, TR.uniform(10, 50), TR.choice(("#A8A49A", "#C8C4BC", "#8E949A")), .25)
    temple("ad_sanmon", O + Vector((-70, -60, -4)), 14, 8, 7, 0, "#7A4A32", "#3A3F44")
    for i in range(12): house(f"ad_h{i}", O + Vector((-40 + i * 10, -34 - TR.uniform(0, 10), -4)), 8, 8, 5.6, 0, TR.choice(("#E6E0D4", "#D8D0C0", "#C8D0D8")), "#55595E", lit=.4)
    for i in range(8): fsphere(f"ad_kusa{i}", .9, O + Vector((TR.uniform(-12, 12), TR.uniform(3, 8), -1.2)), M_LEAF2, (1.5, 1, .7))
    _face_lights("ad", O, P, "#FFD0A0", "#FF9A60")
    post(.7, 1.0, .004, .6)
    TOWNS["adachi"] = dict(light="dusk", sun=(3.0, (84, 0, 240), "#FFA060"), stand=[P], face=0.0, members=["石井一馬"], exposure=-.8,
                           cams=_cams(O, P, O + Vector((20, 200, 6)), 26, Vector((.1, .3, 0)), O + Vector((60, 260, 15)), 1.2, 1.0, 4.6))

# ---------------- 世田谷区（黒沢咲・岡田紗佳）: 春の昼 ----------------
def town_setagaya(O):
    """2両の小さな路面電車が住宅のあいだを走る（踏切の横）。豪徳寺の招き猫がずらりと並ぶ棚・閑静な住宅街・多摩川の土手"""
    kit(); sky("day", 1.0, math.radians(140))
    P = O + Vector((0, 2.6, 0))
    bbox("sg_road", (6, 80, .2), O + Vector((0, 20, -.1)), G("sg_asph", "asphalt_02", .4, None, "#6A6A6E"), r=.001)
    bbox("sg_side", (200, 200, .2), O + Vector((0, 40, -.12)), G("sg_pave", "rectangular_paving", .5, "#B8B0A4", "#A8A098"), r=.001)
    RY = 12.0; track("sg_trk", O + Vector((-120, RY, -.3)), O + Vector((120, RY, -.3)), 1.372, True)
    TM = train("sg_tram", O + Vector((-50, RY, .15)), 0, 2, "#F2F2EA", "#C8362E", "#F2B800", 13, 2.5, 3.4)
    ANIMS.append(("setagaya", lambda t, r=TM, x0=O.x - 50: setattr(r.location, "x", x0 + 6.5 * t)))
    for sx in (-1, 1):      # 踏切（黒と黄色のしま・赤い灯・しゃだん機の棒）
        p = O + Vector((sx * 3.6, RY - sx * 2.6, 0)); cyl(f"sg_fk{sx}", .08, 3.2, p, M_WHITE)
        for k in range(6): bbox(f"sg_fks{sx}{k}", (.18, .16, .22), p + Vector((0, 0, .3 + k * .44)), pmat("fk" + str(k % 2), ["#1A1A1A", "#F2C200"][k % 2], .5), r=.1)
        for dx in (-.3, .3): fsphere(f"sg_fkl{sx}{dx}", .14, p + Vector((dx, -.1, 2.7)), glow("fkred", "#FF3030", 6))
        bbox(f"sg_bar{sx}", (5, .08, .08), p + Vector((-sx * 2.5, 0, 1.0)), pmat("sg_barm", "#F2C200", .5), r=.3)
    for i in range(16):      # 住宅（線路の両側にぎっしり）
        x = -60 + i * 8 + TR.uniform(-1, 1)
        if abs(x) < 6: continue
        house(f"sg_hn{i}", O + Vector((x, RY + 8 + TR.uniform(0, 2), 0)), 7, 8, 5.6, 0, TR.choice(("#E6E0D4", "#F0EDE6", "#D8D0C0", "#C8D0D8")), TR.choice(("#55595E", "#7A4A3A", "#3E4A5A")))
        house(f"sg_hs{i}", O + Vector((x, RY - 9 - TR.uniform(0, 2), 0)), 7, 8, 5.6, math.pi, TR.choice(("#E6E0D4", "#F0EDE6", "#D8D0C0")), TR.choice(("#55595E", "#7A4A3A")))
    for i in range(6): pole(f"sg_pole{i}", O + Vector((-3.6, -4 + i * 14, 0)))
    for i in range(5): wires(f"sg_w{i}", [O + Vector((-3.6 + d, -4 + i * 14, 7.9)) for d in (-.7, 0, .7)], [O + Vector((-3.6 + d, -4 + (i + 1) * 14, 7.9)) for d in (-.7, 0, .7)], .4)
    # 招き猫の棚（手前の右）: 白い猫が手をあげて、ずらり
    for k in range(4):
        y = 4 + k * .5; bbox(f"sg_tana{k}", (3.6, .45, .05), O + Vector((4.6, y, .5 + k * .35)), M_WOODK, r=.2)
        for q in range(9):
            c = O + Vector((3.0 + q * .4, y, .55 + k * .35)); M = pmat("sg_neko", "#F6F4EE", .4, .03)
            fsphere(f"sg_nb{k}{q}", .11, c + Vector((0, 0, .1)), M, (1, .9, 1.1)); fsphere(f"sg_nh{k}{q}", .1, c + Vector((0, 0, .27)), M)
            flimb(f"sg_np{k}{q}", c + Vector((.08, -.02, .18)), c + Vector((.1, -.03, .33)), .025, M)
            for sx in (-1, 1): fsphere(f"sg_ne{k}{q}{sx}", .03, c + Vector((sx * .06, 0, .36)), M)
            bbox(f"sg_nc{k}{q}", (.12, .02, .03), c + Vector((0, -.09, .18)), pmat("sg_collar", "#C8362E", .5), r=.3)
    for i in range(4): sakura(f"sg_sk{i}", O + Vector((TR.choice((-1, 1)) * TR.uniform(8, 14), TR.uniform(-2, 24), 0)), 6, 5)
    falling("sg_pt", "setagaya", O, 90, (.05, .04, .005), (-8, 8, -2, 16, 0, 7), pmat("sg_ptm", "#FFD8E4", .6, .1), .5, 1.2, True)
    vending("sg_vm", O + Vector((-4.8, 6, 0)), math.radians(-90))
    for i in range(3): car(f"sg_car{i}", O + Vector((1.4 if i % 2 else -1.4, 20 + i * 12, 0)), math.pi / 2 if i % 2 else -math.pi / 2)
    _face_lights("sg", O, P)
    post(.4, 1.3, .004, .1)
    TOWNS["setagaya"] = dict(light="day", sun=(3.8, (48, 0, 140), "#FFF6E8"), stand=_pair(P), face=0.0, members=["黒沢咲", "岡田紗佳"],
                             cams=_cams(O, P, O + Vector((-6, 30, 2)), 28, Vector((0, .25, 0)), O + Vector((-20, RY, 3)), 1.3, .9, 5.0))

# ---------------- 葛飾区（多井隆晴）: 冬の昼 ----------------
def town_katsushika(O):
    """柴又帝釈天の二天門と参道: 草だんごの店先（湯気）・せんべい屋・提灯・下町の路地"""
    kit(); sky("clear", .9, math.radians(150))
    P = O + Vector((0, 3, 0))
    bbox("ks_sando", (7, 90, .2), O + Vector((0, 35, -.1)), G("ks_ishi", "cobblestone_floor_01", .5, "#A8A49A", "#8A867E"), r=.001)
    WD = pmat("ks_wood", "#4A3424", .75, .25, 10, .4)
    for sx in (-1, 1):
        for i in range(9):
            p = O + Vector((sx * 7.0, 2 + i * 8, 0)); h = TR.uniform(6, 7.5)
            bbox(f"ks_s{sx}{i}", (7, 7.6, h), p + Vector((0, 0, h / 2)), WD, r=.01)
            rf = prism(f"ks_rf{sx}{i}", (8, 8.2, 2.4), p + Vector((0, 0, h)), kawara("ks_kw", "#3A3F44", .25)); rf.rotation_euler = (0, 0, 0)
            bbox(f"ks_hs{sx}{i}", (2.2, 7.6, .25), p + Vector((-sx * 4.3, 0, 3.0)), kawara("ks_kw", "#3A3F44", .25), (0, sx * math.radians(18), 0), r=.02)
            bbox(f"ks_mise{sx}{i}", (.2, 6.6, 2.6), p + Vector((-sx * 3.55, 0, 1.3)), glow("ks_shop", "#FFE0B0", 1.6), r=.02)
            bbox(f"ks_nr{sx}{i}", (.04, 6.2, .9), p + Vector((-sx * 3.75, 0, 2.4)), pmat("ks_nr" + str(i % 3), ("#2E3E6E", "#5A2A1E", "#E8E0D0")[i % 3], .8), r=.02)
            bbox(f"ks_cnt{sx}{i}", (1.0, 5.4, .9), p + Vector((-sx * 4.0, 0, .45)), M_WOODK, r=.04)
            for q in range(10):      # 店先の品（だんご・せんべいの並び）
                c = p + Vector((-sx * 4.0, -2.4 + q * .53, .95)); fsphere(f"ks_it{sx}{i}{q}", .12, c, pmat("ks_dango" if i % 2 else "ks_senbei", "#6E9A4A" if i % 2 else "#B8844A", .6), (1, 1, .6 if i % 2 == 0 else 1))
            chochin(f"ks_cl{sx}{i}", p + Vector((-sx * 4.6, -2.6, 3.0)), "#FF6A3C", 4, .8); chochin(f"ks_cl2{sx}{i}", p + Vector((-sx * 4.6, 2.6, 3.0)), "#FF6A3C", 4, .8)
            if i % 2: plume(f"ks_yuge{sx}{i}", "katsushika", p + Vector((-sx * 4.0, 0, 1.1)), 2.5, .25, vol_mat("ks_stm", "#FFFFFF", .5, 4), Vector((-sx * .2, 0, 0)), 5, .3)
    # 二天門（朱ではなく木の色・彫刻の多い2層の門）
    G_ = O + Vector((0, 80, 0)); temple("ks_nitenmon", G_, 12, 8, 8, 0, "#5A3A28", "#3A3F44")
    hiproof("ks_nt2", 10, 6, 3, G_ + Vector((0, 0, 16.5)), kawara("ks_kw", "#3A3F44", .25), 0, .3)
    for sx in (-1, 1): bbox(f"ks_gate_dark{sx}", (3, .2, 5), G_ + Vector((sx * 3.5, -4.3, 3.5)), M_BLACKW, r=.02)
    pine("ks_pine", G_ + Vector((-9, 4, 0)), 12); pine("ks_pine2", G_ + Vector((10, 6, 0)), 10)
    crowd("ks_crowd", O, 22, -2.5, 2.5, 8, 70, 0, ("#3A3A4A", "#7A2E2E", "#E8E2D0", "#2E4A6A", "#5A4A3A"))
    _face_lights("ks", O, P)
    post(.5, 1.2, .004, .3)
    TOWNS["katsushika"] = dict(light="day", sun=(3.2, (66, 0, 150), "#FFF0DA"), stand=[P], face=0.0, members=["多井隆晴"],
                               cams=_cams(O, P, O + Vector((0, 80, 9)), 28, Vector((0, .35, 0)), G_ + Vector((0, 0, 19)), 1.3, .8, 4.6))

# ---------------- 練馬区（白鳥翔）: 冬の朝 ----------------
def town_nerima(O):
    """練馬大根の畑と、大根を干す棚（白い大根がずらりと垂れる）・石神井公園の池とボート・住宅地"""
    kit(); sky("morning", 1.0, math.radians(100))
    P = O + Vector((0, 3, 0))
    terrain("nm_g", O + Vector((0, 40, 0)), 200, 120, G("nm_soil", "farm_soil", .3, "#7A6048", "#6E5A44"), None, 80, .12)
    LEAF = pmat("nm_leaf", "#3E7A2E", .8, .35, 6, .6)
    for r_ in range(14):      # 大根の畝（葉の列と、のぞく白い根）
        x = -18 + r_ * 2.0
        if -1.6 < x < 1.6: continue
        for k in range(40):
            q = O + Vector((x + TR.uniform(-.1, .1), 6 + k * 1.2, 0)); fsphere(f"nm_l{r_}_{k}", .35, q + Vector((0, 0, .3)), LEAF, (1.3, 1.3, .8)); fsphere(f"nm_r{r_}_{k}", .1, q + Vector((0, 0, .08)), M_WHITE, (1, 1, 1.2))
    # 大根を干す棚（竹の棚に白い大根）
    for j in range(3):
        a = O + Vector((-14 + j * 9, 18 + j * 4, 0))
        for q in range(4): flimb(f"nm_hp{j}{q}", a + Vector((q * 2.4, 0, 0)), a + Vector((q * 2.4, 0, 3.2)), .06, pmat("nm_bamboo", "#C8B070", .5))
        for zz in (2.0, 3.0): flimb(f"nm_hb{j}{zz}", a + Vector((0, 0, zz)), a + Vector((7.2, 0, zz)), .05, pmat("nm_bamboo", "#C8B070", .5))
        for k in range(40):
            c = a + Vector((k * .18, 0, (3.0 if k % 2 else 2.0) - .1)); flimb(f"nm_dk{j}{k}", c, c - Vector((0, 0, .8)), .06, pmat("nm_daikon", "#F4F2EA", .5, .04)); fsphere(f"nm_dl{j}{k}", .12, c + Vector((0, 0, .05)), LEAF, (1, 1, .8))
    # 池とボート（右の奥）・木・住宅
    bbox("nm_pond", (60, 40, .2), O + Vector((40, 70, -.2)), water("nm_pw", "#4A6A6E", .04, 1.2, .25), r=.002)
    BT = []
    for i in range(4):
        b = boat(f"nm_bt{i}", O + Vector((30 + i * 6, 64 + i * 3, -.1)), TR.uniform(0, 6), 3.2, "#F2F2EE", "#F2F2EE", False); BT.append((b, b.location.copy(), i))
    ANIMS.append(("nerima", lambda t: [setattr(b, "location", p0 + Vector((math.sin(t * .4 + i) * 1.5, math.cos(t * .3 + i), 0))) for b, p0, i in BT]))
    for i in range(30): tree(f"nm_tr{i}", O + Vector((TR.uniform(10, 80), TR.uniform(90, 120), 0)), TR.uniform(9, 14), 5, pmat("nm_wleaf", "#5E6A44", .8, .3, 4, .4), 9)
    for i in range(14): house(f"nm_h{i}", O + Vector((-70 + i * 9, 110 + TR.uniform(0, 10), 0)), 8, 8, 5.6, 0, TR.choice(("#E6E0D4", "#D8D0C0", "#C8D0D8")), "#55595E")
    for i in range(0): fsphere(f"nm_frost{i}", .5, O + Vector((TR.uniform(-6, 6), TR.uniform(1, 6), 0)), pmat("nm_frm", "#E8EEF2", .6), (1.5, 1.5, .2))
    plume("nm_breath", "nerima", P + Vector((0, -.4, 1.45)), .6, .06, vol_mat("nm_br", "#FFFFFF", .6, 6), Vector((0, -.5, .2)), 4, .2)
    _face_lights("nm", O, P, "#FFF0E0", "#FFE0B0")
    post(.5, 1.2, .004, .3)
    TOWNS["nerima"] = dict(light="day", sun=(3.0, (74, 0, 100), "#FFE8C8"), stand=[P], face=0.0, members=["白鳥翔"],
                           cams=_cams(O, P, O + Vector((-4, 30, 1)), 26, Vector((0, .3, 0)), None, 1.1, 1.0, 4.8))

# ---------------- 杉並区（佐野ひなこ）: 夏の夜 ----------------
def town_suginami(O):
    """高架を走るオレンジ色の電車・阿波おどりの連（はっぴ・笠・提灯。おどる）・商店街のアーケード"""
    kit(); sky("night", .2)
    P = O + Vector((0, 3, 0))
    bbox("sn_road", (10, 120, .2), O + Vector((0, 50, -.1)), G("sn_tile", "rectangular_paving", .5, "#9A948A", "#8A847A", wet=.3), r=.001)
    for sx in (-1, 1):      # アーケードの店（光る店先・看板）
        for i in range(10):
            p = O + Vector((sx * 8.2, 2 + i * 7.2, 0)); bbox(f"sn_shop{sx}{i}", (6, 7, 9), p + Vector((0, 0, 4.5)), pmat("sn_wall", "#C8C2B8", .7), r=.01)
            bbox(f"sn_sf{sx}{i}", (.2, 6.4, 3.0), p + Vector((-sx * 3.0, 0, 1.6)), glow("sn_front" + str(i % 3), ("#FFF2D8", "#FFE0B0", "#E8F2FF")[i % 3], 3), r=.02)
            sign_board(f"sn_sb{sx}{i}", p + Vector((-sx * 3.1, 0, 3.8)), 5.6, .9, TR.choice(("#C8362E", "#2E5FA8", "#F2B800", "#3E8A4A")), math.pi / 2, 2.0)
    for i in range(20): bbox(f"sn_arc{i}", (16, .3, .3), O + Vector((0, i * 4, 7.6)), pmat("sn_arcm", "#E8ECEF", .4, metal=.4), r=.2)
    bbox("sn_arcroof", (16, 80, .05), O + Vector((0, 38, 7.9)), pmat("sn_arcglass", "#2A3440", .1), r=.001)
    _arcade_lights("sn_al", O, 0, 72, 0)
    # 高架とオレンジの電車（アーケードの出口の上を横切る）
    bbox("sn_via", (600, 12, 1.6), O + Vector((0, 84, 10)), M_CONC, r=.005)
    for i in range(14): bbox(f"sn_vp{i}", (2.4, 8, 10), O + Vector((-300 + i * 46, 84, 5)), M_CONC, r=.02)
    T1 = train("sn_t1", O + Vector((-120, 82, 10.8)), 0, 8, "#D9DCDF", "#F07820", None, 20, 2.9, 3.7, lit=1)
    ANIMS.append(("suginami", lambda t, r=T1, x0=O.x - 120: setattr(r.location, "x", x0 + 14 * t)))
    # 阿波おどりの連（笠の女おどり・はっぴの男おどり・提灯）
    DN = []
    for i in range(16):
        x = TR.uniform(-3.4, 3.4); y = 12 + (i // 4) * 5 + TR.uniform(-1, 1)
        d = person_mob(f"sn_od{i}", O + Vector((x, y, 0)), math.pi, "#2E3E6E" if i % 2 else "#E8B0C0", 1.0)
        fsphere(f"sn_kasa{i}", .32, Vector((0, 0, 1.75)), pmat("sn_kasam", "#C9A86A", .8), (1.4, .7, .6), d)
        for sx in (-1, 1): flimb(f"sn_arm{i}{sx}", Vector((sx * .25, 0, 1.3)), Vector((sx * .45, -.1, 1.95)), .05, pmat("mob#E8E2D0", "#E8E2D0", .7), d)
        DN.append((d, d.location.copy(), i))
    ANIMS.append(("suginami", lambda t: [(setattr(d, "location", p0 + Vector((0, -.6 * t, .12 * abs(math.sin(t * 5 + i))))), setattr(d, "rotation_euler", (0, math.radians(8 * math.sin(t * 5 + i)), math.pi))) for d, p0, i in DN]))
    for i in range(12): chochin(f"sn_cl{i}", O + Vector((TR.uniform(-3.5, 3.5), 12 + i * 1.6, 2.5)), "#FF6A3C", 6, .8)
    crowd("sn_crowd", O, 18, -4.4, -3.6, 6, 40, -math.pi / 2); crowd("sn_crowd2", O, 18, 3.6, 4.4, 6, 40, math.pi / 2)
    _face_lights("sn", O, P, "#FFD8B0", "#FF9A60", 1.1)
    post(.9, .9, .006, .4)
    TOWNS["suginami"] = dict(light="night", stand=[P], face=0.0, members=["佐野ひなこ"],
                             cams=_cams(O, P, O + Vector((0, 80, 13)), 24, Vector((0, .35, 0)), O + Vector((0, 84, 14)), .9, .8, 4.6))

# ---------------- 町田市（鈴木大介）: 秋の昼 ----------------
def town_machida(O):
    """薬師池公園の池と古い民家（かやぶき屋根）・紅葉・リスが木を走る・多摩丘陵の住宅地"""
    kit(); sky("autumn", 1.0, math.radians(130))
    P = O + Vector((0, 3, 0))
    terrain("mc_g", O + Vector((0, 20, 0)), 200, 120, G("mc_ground", "forest_leaves_02", .3, None, "#7A5A3A"), lambda x, y: .2 * fbm(x * .1, y * .1) * min(1, abs(y + 17) / 6), 80)
    bbox("mc_pond", (50, 30, .2), O + Vector((0, 30, -.25)), water("mc_pw", "#3E5A4A", .03, 1.2, .2), r=.002)
    stone_wall("mc_edge", O + Vector((-25, 15, -.6)), O + Vector((25, 15, -.6)), .7, M_STONE, .5)
    # 古い民家（かやぶき屋根の大きな寄棟）
    MH = O + Vector((-6, 62, 0))
    bbox("mc_mh", (16, 10, 3.2), MH + Vector((0, 0, 1.6)), pmat("mc_mhw", "#6E4E36", .8, .25, 10, .4), r=.01)
    for q in range(8): bbox(f"mc_shoji{q}", (1.6, .1, 1.8), MH + Vector((-6 + q * 1.7, -5.05, 1.4)), pmat("mc_shoji", "#F2ECDC", .8), r=.02)
    hiproof("mc_kaya", 19, 13, 6.5, MH + Vector((0, 0, 3.2)), pmat("mc_kayam", "#8A7A54", .95, .3, 18, .9, dark="#5A4A34"), 0, .8)
    bbox("mc_munek", (8, .8, .8), MH + Vector((0, 0, 9.6)), pmat("mc_mune", "#3A3430", .7), r=.2)
    MOMI = [pmat("mc_m" + c, c, .8, .35, 4, .5) for c in ("#D84A2A", "#E8782A", "#C83A2E", "#F2B03A")]
    for i in range(16): tree(f"mc_tr{i}", O + Vector((TR.choice((-1, 1)) * TR.uniform(14, 40), TR.uniform(8, 70), 0)), TR.uniform(7, 11), 5, TR.choice(MOMI), 10)
    for i in range(20): tree(f"mc_trb{i}", O + Vector((TR.uniform(-80, 80), TR.uniform(80, 120), 0)), TR.uniform(10, 15), 6, TR.choice(MOMI + [M_LEAF]), 9)
    # 太鼓橋（池の上・朱）
    for k in range(9):
        a = math.pi * k / 8; bbox(f"mc_br{k}", (2.4, 1.4, .3), O + Vector((14, 30 - 6 + 12 * k / 8, -.2 + 1.8 * math.sin(a))), pmat("mc_brm", "#C8362E", .5), (math.radians(-60 * math.cos(a)), 0, 0), r=.08)
    # リス（木を走る）
    SQ = []
    for i in range(3):
        s = bpy.data.objects.new(f"mc_sq{i}", None); add(s); M = pmat("mc_sqm", "#8A5A3A", .8)
        fsphere(f"mc_sqb{i}", .12, Vector((0, 0, 0)), M, (1.5, 1, 1), s); fsphere(f"mc_sqh{i}", .08, Vector((.16, 0, .06)), M, parent=s); fsphere(f"mc_sqt{i}", .1, Vector((-.2, 0, .12)), M, (1, .7, 1.8), s)
        SQ.append((s, O + Vector((TR.choice((-4, 5)), 8 + i * 4, 0)), i))
    ANIMS.append(("machida", lambda t: [setattr(s, "location", b + Vector((.3 * math.sin(t * 3 + i), 0, .3 + ((t * 1.5 + i) % 3)))) for s, b, i in SQ]))
    for i, (x, y) in enumerate(((-4, 8), (5, 12), (-5, 16))): flimb(f"mc_sqtree{i}", O + Vector((x, y, 0)), O + Vector((x, y, 6)), .25, M_TRUNK)
    falling("mc_lf", "machida", O, 140, (.1, .08, .005), (-9, 9, -2, 20, 0, 9), MOMI[1], .6, 1.2, True)
    crowd("mc_mob", O, 5, -14, -6, 10, 20, 0)
    _face_lights("mc", O, P)
    post(.5, 1.2, .004, .4)
    TOWNS["machida"] = dict(light="day", sun=(3.4, (58, 0, 130), "#FFE6C4"), stand=[P], face=0.0, members=["鈴木大介"],
                            cams=_cams(O, P, O + Vector((-4, 60, 4)), 26, Vector((0, .3, 0)), MH + Vector((0, 0, 9)), 1.2, .9, 4.8))

# ---------------- 武蔵野市（仲林圭）: 春の昼 ----------------
def town_musashino(O):
    """井の頭公園の池とスワンのボート・満開の桜（池に花びら）・吉祥寺の細い横丁"""
    kit(); sky("day", 1.0, math.radians(120))
    P = O + Vector((0, 3, 0))
    bbox("ms_bridge", (4, 14, .3), O + Vector((0, 3, -.15)), G("ms_plank", "brown_planks_05", .5, None, "#7A5A3E"), r=.01)      # 池の上の橋
    for sx in (-2, 2): flimb(f"ms_rail{sx}", O + Vector((sx, -4, 1.0)), O + Vector((sx, 10, 1.0)), .05, M_WOODK); [cyl(f"ms_rp{sx}{q}", .06, 1.0, O + Vector((sx, -4 + q * 2, 0)), M_WOODK) for q in range(8)]
    bbox("ms_pond", (200, 160, .2), O + Vector((0, 60, -.8)), water("ms_pw", "#4A6A6A", .03, 1.2, .25), r=0)
    SW = []
    for i in range(8):      # スワンのボート（白い首・オレンジのくちばし）
        b = bpy.data.objects.new(f"ms_sw{i}", None); add(b); b.location = O + Vector((TR.uniform(-25, 25), TR.uniform(14, 50), -.7)); b.rotation_euler = (0, 0, TR.uniform(0, 6))
        fsphere(f"ms_swb{i}", 1.0, Vector((0, 0, .4)), M_WHITE, (1.4, .9, .6), b); flimb(f"ms_swn{i}", Vector((1.0, 0, .6)), Vector((1.2, 0, 1.8)), .2, M_WHITE, b)
        fsphere(f"ms_swh{i}", .3, Vector((1.3, 0, 1.9)), M_WHITE, parent=b); fsphere(f"ms_swk{i}", .1, Vector((1.6, 0, 1.85)), pmat("ms_beak", "#F28A2A", .5), (1.8, .8, .8), b)
        SW.append((b, b.location.copy(), i))
    ANIMS.append(("musashino", lambda t: [setattr(b, "location", p0 + Vector((math.sin(t * .3 + i) * 1.6, math.cos(t * .25 + i) * 1.2, .03 * math.sin(t * 2 + i)))) for b, p0, i in SW]))
    SK = pmat("sakura", "#F6C6D4", .7, .2, 8, .4, dark="#E8A2B8")
    for i in range(30):
        a = TR.uniform(0, 6.28); r_ = TR.uniform(32, 50); sakura(f"ms_sk{i}", O + Vector((math.cos(a) * r_ * 1.3, 50 + math.sin(a) * r_, -.4)), TR.uniform(7, 10), 7, SK)
    for i in range(30): fsphere(f"ms_pf{i}", TR.uniform(.5, 1.2), O + Vector((TR.uniform(-30, 30), TR.uniform(8, 60), -.68)), pmat("ms_hanaikada", "#F8D8E2", .7), (1.6, 1, .02))      # 花いかだ（水に浮く花びら）
    falling("ms_pt", "musashino", O, 160, (.05, .04, .005), (-10, 10, -2, 18, 0, 9), pmat("ms_ptm", "#FFD8E4", .6, .1), .5, 1.2, True)
    crowd("ms_mob", O, 6, -1.6, 1.6, 6, 10, 0)      # 橋の奥だけ（カメラの前に人が立つと、大きな塊が映った）
    # 吉祥寺の横丁（左の奥: 小さな店がぎっしり・提灯）
    for i in range(14):
        p = O + Vector((-60 + i * 4, 120, 0)); h = TR.uniform(5, 8); bbox(f"ms_yk{i}", (3.8, 6, h), p + Vector((0, 0, h / 2)), pmat("ms_ykw" + str(i % 3), ("#8A6E54", "#C8B8A0", "#5A4A3E")[i % 3], .8), r=.02)
        sign_board(f"ms_ys{i}", p + Vector((0, -3.1, h - 1)), 3.2, .8, TR.choice(("#C8362E", "#F2B800", "#2E5FA8")), 0, 1.5); chochin(f"ms_yc{i}", p + Vector((0, -3.4, 2.8)), "#FF7040", 4, .7)
    for j in range(16): building(f"ms_bd{j}", O + Vector((-120 + j * 18, 160 + TR.uniform(0, 30), 0)), 14, 12, TR.uniform(12, 30), TR.choice(("#C8C4BC", "#A8B0B8")), 0)
    _face_lights("ms", O, P)
    post(.5, 1.2, .004, .2)
    TOWNS["musashino"] = dict(light="day", sun=(3.6, (52, 0, 120), "#FFF4E4"), stand=[P], face=0.0, members=["仲林圭"],
                              cams=_cams(O, P, O + Vector((0, 50, 3)), 26, Vector((0, .3, 0)), None, 1.3, .9, 5.0))

# ---------------- 川崎市（HIRO柴田・尻無濱航）: 夜 ----------------
def town_kawasaki(O):
    """京浜の工場夜景: 配管・タンク・煙突の炎・照明（運河ごし）。手前は運河の岸と手すり"""
    kit(); sky("night", .15)
    P = O + Vector((0, 3, 0))
    bbox("kz_quay", (120, 14, .3), O + Vector((0, 1, -.15)), G("kz_conc", "concrete_wall_008", .5, "#6E6C68", "#5E5C58", wet=1.0), r=.001)
    RL = pmat("kz_rail", "#3A3E44", .35, .05, metal=.6)
    for i in range(30): cyl(f"kz_rp{i}", .05, 1.1, O + Vector((-30 + i * 2, 8, 0)), RL)
    bbox("kz_rtop", (60, .1, .06), O + Vector((0, 8, 1.1)), RL, r=.3)
    bbox("kz_canal", (800, 140, .2), O + Vector((0, 78, -2.2)), water("kz_cw", "#0A1018", .02, 1.0, .5), r=0)
    # 工場（運河の向こう）: タンク・塔・配管の格子・光の点
    F = O + Vector((0, 160, 0)); PIPE = pmat("kz_pipe", "#B8BCC0", .4, .1, metal=.6, emit=.3, ecol="#FFE8C0"); LAMP = glow("kz_lamp", "#FFE0A0", 18); LAMPW = glow("kz_lampw", "#E8F4FF", 14)
    bbox("kz_fground", (600, 120, 2), F + Vector((0, 30, -1)), M_CONC, r=.002)
    for j in range(10):
        c = F + Vector((-200 + j * 44 + TR.uniform(-6, 6), TR.uniform(-10, 30), 0))
        kind = j % 3
        if kind == 0:
            cyl(f"kz_tank{j}", TR.uniform(8, 12), TR.uniform(14, 22), c, pmat("kz_tankm", "#D8D8D4", .5))
        elif kind == 1:
            h = TR.uniform(30, 55)
            for sx in (-1, 1):
                for sy in (-1, 1): flimb(f"kz_tw{j}{sx}{sy}", c + Vector((sx * 4, sy * 4, 0)), c + Vector((sx * 3, sy * 3, h)), .25, PIPE)
            for z in range(0, int(h), 6):
                bbox(f"kz_tl{j}{z}", (8, 8, .3), c + Vector((0, 0, z)), PIPE, r=.05)
                for q in range(4): fsphere(f"kz_tll{j}{z}{q}", .25, c + Vector((TR.choice((-4, 4)), TR.uniform(-4, 4), z + .5)), TR.choice((LAMP, LAMPW)))
        else:
            cyl(f"kz_col{j}", 2.5, TR.uniform(35, 50), c, PIPE)
        for q in range(6): flimb(f"kz_pp{j}{q}", c + Vector((0, 0, TR.uniform(3, 20))), c + Vector((44, TR.uniform(-5, 5), TR.uniform(3, 20))), TR.uniform(.3, .7), PIPE)
    for k in range(3):      # 煙突の炎と煙
        c = F + Vector((-120 + k * 110, 50, 0)); cyl(f"kz_stack{k}", 2, 80, c, pmat("kz_stk", "#8A8E92", .5))
        for q in range(4): fsphere(f"kz_ch{k}{q}", .6, c + Vector((0, -2.1, 20 + q * 18)), glow("avred", "#FF2A2A", 12))
        fl = fsphere(f"kz_flame{k}", 2.6, c + Vector((0, 0, 83)), glow("kz_fl", "#FF9A30", 40), (1, 1, 2.2))
        ANIMS.append(("kawasaki", lambda t, o=fl, k=k: setattr(o, "scale", (1 + .15 * math.sin(t * 9 + k), 1 + .15 * math.cos(t * 7 + k), 2.2 + .5 * math.sin(t * 11 + k)))))
        light(f"kz_flL{k}", c + Vector((0, 0, 86)), 2e5, "#FF9A40", 3)
        plume(f"kz_smk{k}", "kawasaki", c + Vector((0, 0, 90)), 60, 4, vol_mat("kz_smoke", "#8A8078", .03, 1.5, .3, "#FF8A40"), Vector((.6, .3, .2)), 7, 1.2)
    for i in range(30): light(f"kz_fl{i}", F + Vector((TR.uniform(-220, 220), TR.uniform(-20, 40), TR.uniform(5, 40))), TR.uniform(2e3, 8e3), TR.choice(("#FFE0A0", "#E8F4FF")), 2)
    for i in range(6): boat(f"kz_tug{i}", O + Vector((-100 + i * 40, 60 + i * 8, -2.2)), TR.uniform(0, 6), 10, "#2A2E34", "#D8D8D4", True, 2)
    fog("kz_fog", O + Vector((0, 160, 20)), (800, 200, 60), .004, "#FFB880")
    _face_lights("kz", O, P, "#FFD8B0", "#7FB2FF", 1.2)
    post(1.0, .8, .006, .2)
    TOWNS["kawasaki"] = dict(light="night", stand=_pair(P), face=0.0, members=["HIRO柴田", "尻無濱航"],
                             cams=_cams(O, P, O + Vector((0, 160, 30)), 26, Vector((0, .3, 0)), F + Vector((0, 50, 84)), 1.3, .9, 5.0))

# ---------------- 横浜市（松本吉弘）: 夜 ----------------
def town_yokohama(O):
    """みなとみらいの観覧車（光の模様が変わる）・高層ビル・帆船。赤レンガの倉庫・港の手すり"""
    kit(); sky("night", .2)
    P = O + Vector((0, 3, 0))
    bbox("yk_quay", (200, 16, .3), O + Vector((0, 0, -.15)), G("yk_brick", "brick_pavement", .5, "#8A6E64", "#7A5E54", wet=1.2), r=.001)
    RL = pmat("yk_rail", "#2A2E34", .35, .05, metal=.6)
    for i in range(50): cyl(f"yk_rp{i}", .05, 1.1, O + Vector((-50 + i * 2, 8, 0)), RL)
    bbox("yk_rtop", (100, .12, .06), O + Vector((0, 8, 1.1)), RL, r=.3); bbox("yk_led", (100, .04, .02), O + Vector((0, 7.95, 1.05)), glow("led", "#FFE9C8", 6), r=.3)
    bbox("yk_sea", (1600, 900, .2), O + Vector((0, 460, -2.2)), water("yk_w", "#060C18", .02, .9, .5), r=0)
    W = ferris("yk_ferris", O + Vector((-60, 300, -2)), 50, 60, math.radians(-10))
    ANIMS.append(("yokohama", lambda t, w=W: setattr(w, "rotation_euler", (0, t * .05, 0))))
    # 高層ビル（いちばん高い1本と、帆の形のホテル）
    LT = O + Vector((60, 420, -2)); bbox("yk_lt", (60, 60, 296), LT + Vector((0, 0, 148)), facade("yk_ltf", "#8A9098", lit_frac=.45, win=(1.8, 3.6)), r=.01)
    for k in range(4): bbox(f"yk_lts{k}", (60 - k * 6, 60 - k * 6, 8), LT + Vector((0, 0, 296 - k * 2)), pmat("yk_ltt", "#B8BCC2", .4), r=.03)
    fsphere("yk_ltred", 1.5, LT + Vector((0, 0, 306)), glow("avred", "#FF2A2A", 12))
    H = O + Vector((-20, 360, -2)); fsphere("yk_hotel", 60, H + Vector((0, 0, 50)), facade("yk_htf", "#C8D0D8", lit_frac=.5, win=(1.6, 3.2)), (1, .4, 1.6))
    for j in range(20): building(f"yk_bd{j}", O + Vector((-300 + j * 32, 480 + TR.uniform(0, 80), -2)), 26, 26, TR.uniform(40, 140), TR.choice(("#7A8088", "#9098A0", "#6A7078")), .4)
    # 帆船（白い船体・4本マスト・帆をたたんだ桁・電飾）
    SH = O + Vector((70, 120, -2))
    bbox("yk_ship", (90, 13, 8), SH + Vector((0, 0, 2)), M_WHITE, r=.08); fsphere("yk_bow", 7, SH + Vector((46, 0, 3.5)), M_WHITE, (2, 1, .6))
    for k in range(4):
        mx = SH + Vector((-30 + k * 20, 0, 6)); flimb(f"yk_mast{k}", mx, mx + Vector((0, 0, 46 - abs(k - 1.5) * 4)), .5, M_WHITE)
        for z in range(4): flimb(f"yk_yard{k}{z}", mx + Vector((0, -10 + z * 1.5, 14 + z * 9)), mx + Vector((0, 10 - z * 1.5, 14 + z * 9)), .25, M_WHITE)
    for k in range(3): curve_line(f"yk_dress{k}", [SH + Vector((-46 + q * 3, 0, 8 + 40 * math.sin(math.pi * q / 30) ** .5)) for q in range(31)], .05, glow("yk_bulb", "#FFF2D0", 8)) if k == 0 else None
    # 赤レンガの倉庫（左）
    for k in range(2):
        b = O + Vector((-140 + k * 0, 60 + k * 50, 0)); bbox(f"yk_rb{k}", (24, 140, 18), b + Vector((0, 0, 9)), G("yk_redbrick", "red_brick_03", .6, None, "#9A4A3A"), r=.005)
        for q in range(20): bbox(f"yk_rbw{k}{q}", (.3, 2, 3), b + Vector((12.1, -60 + q * 6.4, 10)), glow("yk_rbwin", "#FFC890", 2.5), r=.05)
    for i in range(6): streetlamp(f"yk_sl{i}", O + Vector((-24 + i * 10, 6.8, 0)), 4.5, 5, "#FFE2B0")
    crowd("yk_mob", O, 8, -16, 16, 6.2, 7.4, 0)
    fog("yk_fog", O + Vector((0, 300, 20)), (1000, 500, 60), .0015, "#3A4868")
    _face_lights("yk", O, P, "#FFE2C0", "#7FB2FF", 1.1)
    post(1.0, .85, .007)
    TOWNS["yokohama"] = dict(light="night", stand=[P], face=0.0, members=["松本吉弘"],
                             cams=_cams(O, P, O + Vector((0, 300, 60)), 26, Vector((-.05, .3, 0)), O + Vector((-60, 300, 108)), 1.4, 1.1, 5.0))

# ---------------- 茅ヶ崎市（萩原聖人）: 夏の夕方 ----------------
def town_chigasaki(O):
    """烏帽子岩（海の中のとがった岩）と相模湾の夕日・サーファー・海沿いの道・C の字の大きなモニュメント"""
    kit(); sky("sunset", .7, math.radians(180))
    P = O + Vector((0, 3, 0))
    terrain("cg_sand", O + Vector((0, 20, 0)), 300, 60, G("cg_sandm", "coast_sand_01", .4, "#D8C0A0", "#C8B090"), lambda x, y: -max(0, y - 4) * .06 + .08 * fbm(x * .2, y * .2), 90)
    bbox("cg_sea", (3000, 2000, .2), O + Vector((0, 1040, -1.4)), water("cg_w", "#C87A5A", .03, .7, .45), r=0)
    WV = []
    for i in range(6):
        w_ = bbox(f"cg_wave{i}", (300, 1.2, .25), O + Vector((0, 46 + i * 12, -1.2)), pmat("cg_foam", "#FFF4E8", .5), r=.3); WV.append((w_, w_.location.copy(), i))
    ANIMS.append(("chigasaki", lambda t: [setattr(o.location, "y", p0.y - (t * 4 + k * 12) % 72 + 20) for o, p0, k in WV]))
    # 烏帽子岩（とがった岩の島）と夕日
    E = O + Vector((-60, 700, -2)); mountain("cg_eboshi", E, 40, 30, mtn_mat("cg_rock", "#3A3430", "#5A524A", None, 0, 30), .3, 0, (1, 1), 2, 60, [(0, 0, 1.0, .35), (.3, 0, .4, .8)])
    fsphere("cg_sun", 60, O + Vector((60, 4200, 60)), glow("cg_sunm", "#FFB060", 25))
    bbox("cg_sunpath", (60, 2400, .05), O + Vector((60, 1400, -1.25)), pmat("cg_glit", "#FFC890", .1, 0, emit=1.5), r=.01)
    mountain("cg_fuji", O + Vector((-2600, 9000, -2)), 3000, 1900, mtn_mat("cg_fm", "#4A4A6A", "#6A6A8A", "#E8D8E8", 0, 1900, 1400), .08, .04, (1.2, 1), 5)
    # サーファー（波の上で動く）
    SF = []
    for i in range(5):
        b = bbox(f"cg_board{i}", (2.0, .5, .08), O + Vector((TR.uniform(-40, 40), TR.uniform(50, 90), -1.1)), pmat("cg_bd" + str(i % 3), ("#F2F2EE", "#F2B800", "#2E8AC8")[i % 3], .3), r=.4)
        person_mob(f"cg_surf{i}", Vector((0, 0, .05)), 0, "#1A1A1A", 1.0).parent = b; SF.append((b, b.location.copy(), i))
    ANIMS.append(("chigasaki", lambda t: [setattr(b, "location", p0 + Vector((math.sin(t * .8 + i) * 3, -t * 2.2, .2 * math.sin(t * 2 + i)))) for b, p0, i in SF]))
    # C の字のモニュメント（砂浜の上・人がくぐれる大きさ）
    C = O + Vector((9, 16, 0))
    for k in range(14):
        a0 = math.radians(40 + k * 20); a1 = math.radians(40 + (k + 1) * 20)
        flimb(f"cg_c{k}", C + Vector((math.cos(a0) * 2.6, 0, 3 + math.sin(a0) * 2.6)), C + Vector((math.cos(a1) * 2.6, 0, 3 + math.sin(a1) * 2.6)), .35, pmat("cg_cm", "#E8E4DA", .4, .05, metal=.3))
    # 海沿いの道（うしろ）とヤシ・自転車
    bbox("cg_road", (300, 6, .1), O + Vector((0, -8, .05)), G("cg_asph", "asphalt_02", .4, None, "#6A6A6E"), r=.001)
    for i in range(10):
        p = O + Vector((-45 + i * 10, -3.5, 0)); flimb(f"cg_palm{i}", p, p + Vector((.6, 0, 7)), .2, pmat("cg_palmt", "#7A6A54", .9))
        for k in range(7): a = k * .9; flimb(f"cg_pf{i}{k}", p + Vector((.6, 0, 7)), p + Vector((.6 + math.cos(a) * 3, math.sin(a) * 3, 6)), .15, M_LEAF)
    for i in range(6): crowd(f"cg_mob{i}", O + Vector((TR.uniform(-40, 40), TR.uniform(6, 20), 0)), 1, 0, 1, 0, 1, math.pi)
    _face_lights("cg", O, P, "#FFC890", "#FF9A60", 1.0)
    post(.7, 1.0, .004, .7)
    TOWNS["chigasaki"] = dict(light="dusk", sun=(3.4, (86, 0, 180), "#FF9A50"), stand=[P], face=0.0, members=["萩原聖人"], exposure=-.8,
                              cams=_cams(O, P, O + Vector((-30, 300, 4)), 26, Vector((0, .3, 0)), E + Vector((0, 0, 30)), .8, 1.0, 4.8))

TOWN_FUNCS.update({"adachi": town_adachi, "setagaya": town_setagaya, "katsushika": town_katsushika, "nerima": town_nerima, "suginami": town_suginami,
                   "machida": town_machida, "musashino": town_musashino, "kawasaki": town_kawasaki, "yokohama": town_yokohama, "chigasaki": town_chigasaki})

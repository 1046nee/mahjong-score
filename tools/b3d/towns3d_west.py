# -*- coding: utf-8 -*-
"""出身地マップ v3 の町（新潟〜長崎。近江八幡市は towns3d.py）。towns3d.py から exec される（towns3d_east.py の _face_lights・_cams を使う）"""

# ---------------- 新発田市（堀慎吾）: 春の昼 ----------------
def town_shibata(O):
    """新発田城の三階櫓（T字の屋根に鯱が3つ）と堀・石垣・桜・越後平野の田んぼ（水を張った田）"""
    kit(); sky("day", 1.0, math.radians(150))
    P = O + Vector((0, 3, 0))
    terrain("sb_g", O + Vector((0, 0, 0)), 120, 16, G("sb_grass", "leafy_grass", .3, None, "#6E9A4A"), None, 40, .08)
    bbox("sb_moat", (300, 36, .2), O + Vector((0, 26, -1.8)), water("sb_mw", "#3E5A52", .03, 1.2, .25), r=0)
    stone_wall("sb_sw1", O + Vector((-60, 8.2, -2)), O + Vector((60, 8.2, -2)), 2.0, M_STONE, .7)
    stone_wall("sb_sw2", O + Vector((-90, 44, -2)), O + Vector((90, 44, -2)), 7.0, M_STONE, 1.2)
    bbox("sb_island", (180, 60, 1), O + Vector((0, 74, 4.5)), G("sb_grass", "leafy_grass", .3), r=.002)
    C = O + Vector((-6, 62, 5)); jcastle("sb_yagura", C, 3, (12, 10), 4.6, "#F2EFE6", "#4A5A62", False, 2.0, False)
    for q, (dx, dy) in enumerate(((-5, 0), (5, 0), (0, -4))): fsphere(f"sb_shachi{q}", .45, C + Vector((dx * .5, dy * .5, 2 + 3 * 4.6 * .9 + 1.6)), pmat("sb_shm", "#4A5A62", .4, .1, metal=.5), (.6, .8, 1.4))      # 鯱が3つ（T字の屋根）
    for i in range(20): bbox(f"sb_wall{i}", (8, 1.2, 2.4), O + Vector((-80 + i * 8, 46, 6.2)), M_PLASTER, r=.02); prism(f"sb_wr{i}", (1.8, 8.2, .9), O + Vector((-80 + i * 8, 46, 7.4)), kawara("sb_kw", "#4A5A62", .25)).rotation_euler = (0, 0, math.pi / 2)
    gate = O + Vector((40, 50, 5)); temple("sb_gate", gate, 10, 6, 5, 0, "#3A3430", "#4A5A62")
    SK = pmat("sakura", "#F6C6D4", .7, .2, 8, .4, dark="#E8A2B8")
    for i in range(12):
        x_ = -50 + i * 9 + TR.uniform(-2, 2)
        if abs(x_) > 8: sakura(f"sb_sk{i}", O + Vector((x_, 5 + TR.uniform(-2, 1), 0)), TR.uniform(6, 8), 6, SK)      # カメラの前はあける
    for i in range(8): sakura(f"sb_skf{i}", O + Vector((-70 + i * 18, 52, 5)), 7, 6, SK)
    paddy("sb_pd", O, -400, 400, 110, 600, (30, 20), "#9AB0B8")
    for i in range(10): house(f"sb_h{i}", O + Vector((TR.uniform(-300, 300), TR.uniform(200, 500), 0)), 9, 9, 6, TR.uniform(0, 3), "#E6E0D4", "#3E4A5A")
    mountain("sb_iide", O + Vector((800, 9000, 0)), 4000, 2100, mtn_mat("sb_im", "#4A5A6A", "#7A7E84", "#F4F6F8", 0, 2100, 1100), .1, 0, (1.6, 1), 9)
    falling("sb_pt", "shibata", O, 120, (.05, .04, .005), (-10, 10, -2, 16, 0, 8), pmat("sb_ptm", "#FFD8E4", .6, .1), .5, 1.2, True)
    for i in range(10): fsphere(f"sb_hanaikada{i}", TR.uniform(.6, 1.4), O + Vector((TR.uniform(-30, 30), TR.uniform(12, 30), -1.68)), pmat("ms_hanaikada", "#F8D8E2", .7), (1.6, 1, .02))
    _face_lights("sb", O, P)
    post(.4, 1.3, .004, .1)
    TOWNS["shibata"] = dict(light="day", sun=(3.8, (50, 0, 150), "#FFF6E8"), stand=[P], face=0.0, members=["堀慎吾"],
                            cams=_cams(O, P, O + Vector((-6, 62, 14)), 28, Vector((0, .3, .02)), C + Vector((0, 0, 18)), 1.1, .9, 4.6))

# ---------------- 長岡市（滝沢和典）: 夏の夜 ----------------
def town_nagaoka(O):
    """信濃川の長岡まつり大花火: 正三尺玉（とても大きい）・横に長いフェニックス。河川敷の観客・長生橋（トラスの橋）"""
    kit(); sky("night", .12)
    P = O + Vector((0, 3, 0))
    terrain("na_g", O + Vector((0, 20, 0)), 300, 60, G("na_grass", "leafy_grass", .3, "#4A5A3A", "#3A4A2A"), None, 60, .1)
    for i in range(30): bbox(f"na_mat{i}", (2.2, 1.8, .02), O + Vector((TR.uniform(-30, 30), TR.uniform(4, 30), .02)), pmat("na_matm" + str(i % 3), ("#2E5FA8", "#C8362E", "#3E8A4A")[i % 3], .6), (0, 0, TR.uniform(-.3, .3)), r=.05)      # レジャーシート
    crowd("na_crowd", O, 70, -40, 40, 5, 40, math.pi, ("#2E3E6E", "#E8E0D0", "#B8486A", "#E8B0C0", "#3E6A5A", "#1E2A3A"), (.8, 1.0))
    for i in range(10): bbox(f"na_glow{i}", (.06, .01, .12), O + Vector((TR.uniform(-20, 20), TR.uniform(5, 30), 1.4)), glow("phone", "#DDEBFF", 4), r=.2)
    bbox("na_river", (2000, 400, .2), O + Vector((0, 260, -.6)), water("na_w", "#050A14", .02, .8, .5), r=0)
    # 長生橋（トラスの連なり・灯り）
    BR = pmat("na_br", "#6E7880", .5, .1, metal=.5); y0 = 240
    for i in range(9):
        x0 = -400 + i * 90
        for sy in (-4, 4):
            for q in range(10):
                a = x0 + q * 9; z0 = 6 + 10 * math.sin(math.pi * q / 10); z1 = 6 + 10 * math.sin(math.pi * (q + 1) / 10)
                flimb(f"na_tt{i}{sy}{q}", O + Vector((a, y0 + sy, z0)), O + Vector((a + 9, y0 + sy, z1)), .3, BR); flimb(f"na_tv{i}{sy}{q}", O + Vector((a, y0 + sy, 6)), O + Vector((a, y0 + sy, z0)), .2, BR)
        cyl(f"na_pier{i}", 2.4, 7, O + Vector((x0, y0, -.6)), M_CONC)
    bbox("na_deck", (820, 9, .8), O + Vector((-40, y0, 6)), M_CONC, r=.005)
    for i in range(40): fsphere(f"na_bl{i}", .3, O + Vector((-440 + i * 21, y0 - 4.5, 7)), glow("na_bll", "#FFE0A0", 10))
    hills("na_hill", O, 6, -3000, 3000, 2200, 3000, 600, 1000, 120, 300, mtn_mat("na_hm", "#141A20", "#1A2028", None, 0, 300))
    fireworks("nagaoka", O, [((0, 700, 500), "#FFD27A", .2, "kiku"), ((-300, 650, 200), "#FF7AB8", 1.4, "phoenix"), ((260, 640, 220), "#9FE0FF", 1.6, "phoenix"),
                             ((-120, 680, 300), "#B8FF9A", 2.4, "botan"), ((160, 720, 380), "#FFB060", .9, "kiku"), ((60, 650, 180), "#FF9A5C", 2.8, "botan")], 220, 3.6, 4e7)
    sm = bbox("na_smoke", (1600, 500, 900), O + Vector((0, 700, 450)), pmat("fogdummy", "#FFFFFF"), r=0); sm.data = sm.data.copy(); sm.data.materials.clear(); sm.data.materials.append(vol_mat("na_smk", "#B8B0C0", .006, 2.2))
    fog("na_fog", O + Vector((0, 400, 40)), (1600, 600, 80), .001, "#3A4868")
    _face_lights("na", O, P, "#FFE2C0", "#7FB2FF", 1.0)
    post(1.0, .85, .008)
    TOWNS["nagaoka"] = dict(light="night", stand=[P], face=0.0, members=["滝沢和典"],
                            cams=_cams(O, P, O + Vector((0, 700, 300)), 24, Vector((0, .3, .05)), O + Vector((0, 700, 720)), .9, 1.0, 4.8))

# ---------------- 高岡市（本田朋広）: 冬の昼 ----------------
def town_takaoka(O):
    """高岡大仏（銅の大仏・頭のうしろに光背の輪）・前の通りを走る路面電車・雨晴海岸の向こうに雪の立山連峰"""
    kit(); sky("clear", .9, math.radians(160))
    P = O + Vector((0, 3, 0))
    bbox("ta_road", (14, 120, .2), O + Vector((0, 40, -.1)), G("ta_asph", "asphalt_02", .4, None, "#6A6A6E", wet=.5), r=.001)
    bbox("ta_side", (200, 200, .2), O + Vector((0, 40, -.12)), G("ta_pave", "rectangular_paving", .5, "#B0AAA0", "#A09A90"), r=.001)
    track("ta_trk", O + Vector((-120, 9, -.3)), O + Vector((120, 9, -.3)), 1.067, False)
    TM = train("ta_tram", O + Vector((-40, 9, .2)), 0, 1, "#E8E8E2", "#2E5FA8", "#C8362E", 13, 2.4, 3.4)
    ANIMS.append(("takaoka", lambda t, r=TM, x0=O.x - 40: setattr(r.location, "x", x0 + 6 * t)))
    catenary("ta_cat", O + Vector((-120, 9, 0)), O + Vector((120, 9, 0)), 30, 5.4)
    B = O + Vector((0, 40, 1.5)); bbox("ta_base", (20, 16, 1.5), O + Vector((0, 40, .75)), M_STONE, r=.02)
    daibutsu("ta_db", B, .7, pmat("ta_bronze", "#5A4E3A", .45, .3, 2.5, .5, metal=.55, dark="#3A3226"), True)
    for sx in (-1, 1):
        for i in range(2): bbox(f"ta_tor{sx}{i}", (.8, .8, 2.2), O + Vector((sx * 6, 26 + i * 6, 1.1)), M_STONE, r=.1)
    for sx in (-1, 1):
        for i in range(6):
            p = O + Vector((sx * 16, 10 + i * 12, 0)); house(f"ta_h{sx}{i}", p, 9, 10, 6.5, -sx * math.pi / 2, TR.choice(("#E6E0D4", "#5A4A3E", "#D8D0C0")), "#3E4248")
            bbox(f"ta_snowroof{sx}{i}", (10, 11, .3), p + Vector((0, 0, 8.3)), pmat("ta_snow", "#EEF2F6", .6), r=.3)
    for i in range(30): fsphere(f"ta_snowpile{i}", TR.uniform(.4, .8), O + Vector((TR.choice((-1, 1)) * TR.uniform(7.5, 9), TR.uniform(-2, 60), 0)), pmat("ta_snow", "#EEF2F6", .6), (1.5, 1.2, .5))
    MT = mtn_mat("ta_tm", "#5A6A7A", "#8A8E94", "#F6F8FC", 0, 3000, 1400)
    for j, (dx, h, r) in enumerate(((-3000, 2900, 3000), (0, 3015, 3500), (3500, 2800, 3000), (7000, 2600, 2600))): mountain(f"ta_tate{j}", O + Vector((dx, 26000, 0)), r * 1.4, h, MT, .2, 0, (1.4, 1), j * 3.1)
    sea("ta_sea", O + Vector((0, 9000, 0)), 40000, 14000, "#3A6A8A", -1)
    for i in range(6): pole(f"ta_pole{i}", O + Vector((7.6, -2 + i * 14, 0)))
    crowd("ta_mob", O, 8, -6, 6, 14, 30, 0, ("#2A2A2A", "#5A4A3A", "#3E5A7A"))
    _face_lights("ta", O, P)
    post(.5, 1.2, .004, .2)
    TOWNS["takaoka"] = dict(light="day", sun=(3.0, (64, 0, 160), "#FFF0DA"), stand=[P], face=0.0, members=["本田朋広"],
                            cams=_cams(O, P, O + Vector((0, 40, 7)), 28, Vector((0, .3, .02)), B + Vector((0, 0, 11)), .9, .8, 4.6))

# ---------------- 松本市（内川幸太郎）: 冬の朝 ----------------
def town_matsumoto(O):
    """松本城の黒い天守と赤い橋（埋橋）・堀の白鳥と鯉・石垣・雪の北アルプス"""
    kit(); sky("clear", .9, math.radians(80))
    P = O + Vector((0, 3, 0))
    terrain("mm_g", O + Vector((0, 0, 0)), 140, 16, G("mm_grass", "snow_02", .4, "#D8E0EA", "#DDE4EE"), None, 40, .05)
    bbox("mm_moat", (400, 80, .2), O + Vector((0, 48, -1.4)), water("mm_mw", "#2E4A5A", .02, 1.2, .2), r=0)
    stone_wall("mm_sw", O + Vector((-60, 8.2, -1.6)), O + Vector((60, 8.2, -1.6)), 1.6, M_STONE, .6)
    C = O + Vector((10, 110, 0)); bbox("mm_island", (160, 60, 1.6), O + Vector((0, 116, .8)), G("mm_grass", "snow_02", .4), r=.002)
    jcastle("mm_tenshu", C + Vector((0, 0, 1.6)), 5, (20, 16), 5.2, "#F2EFE6", "#3A3E42", True, 4.0)
    jcastle("mm_inui", C + Vector((-26, 4, 1.6)), 3, (12, 10), 4.4, "#F2EFE6", "#3A3E42", True, 3.0, False)
    for i in range(14): bbox(f"mm_br{i}", (3, 2.2, .4), O + Vector((-40, 14 + i * 2.2, .2 + .8 * math.sin(math.pi * i / 13))), pmat("mm_red", "#B8302A", .5), r=.05)      # 赤い橋
    for sx in (-1.4, 1.4): curve_line(f"mm_brr{sx}", [O + Vector((-40 + sx, 13 + i * 2.2, 1.2 + .8 * math.sin(math.pi * i / 13))) for i in range(14)], .06, pmat("mm_red", "#B8302A", .5))
    SW = []
    for i in range(4):
        s = bpy.data.objects.new(f"mm_sw{i}", None); add(s); s.location = O + Vector((TR.uniform(-20, 20), TR.uniform(18, 40), -1.3)); s.rotation_euler = (0, 0, TR.uniform(0, 6))
        fsphere(f"mm_swb{i}", .5, Vector((0, 0, .15)), M_WHITE, (1.4, .8, .6), s); flimb(f"mm_swn{i}", Vector((.5, 0, .3)), Vector((.6, 0, 1.0)), .08, M_WHITE, s); fsphere(f"mm_swh{i}", .14, Vector((.68, 0, 1.05)), M_WHITE, parent=s)
        fsphere(f"mm_swk{i}", .06, Vector((.82, 0, 1.0)), pmat("ms_beak", "#F28A2A", .5), (1.8, .8, .8), s); SW.append((s, s.location.copy(), i))
    ANIMS.append(("matsumoto", lambda t: [setattr(s, "location", p0 + Vector((math.sin(t * .3 + i) * 1.2, math.cos(t * .25 + i), 0))) for s, p0, i in SW]))
    for i in range(8): fsphere(f"mm_koi{i}", .25, O + Vector((TR.uniform(-10, 10), TR.uniform(12, 20), -1.45)), pmat("mm_koim" + str(i % 3), ("#E8782A", "#F2F2EE", "#C8362E")[i % 3], .4), (2, .8, .4))
    MT = mtn_mat("mm_alps", "#4A5A6A", "#8A8E94", "#F6F8FC", 0, 3000, 1200)
    for j in range(7): mountain(f"mm_alp{j}", O + Vector((-12000 + j * 4000, 30000 + TR.uniform(-2000, 2000), 0)), 4500, TR.uniform(2400, 3100), MT, .25, 0, (1.2, 1), j * 2.3)
    for i in range(10): pine(f"mm_pine{i}", O + Vector((-70 + i * 14, 100 + TR.uniform(0, 30), 1.6)), TR.uniform(8, 11))
    for i in range(20): fsphere(f"mm_snowpile{i}", TR.uniform(.3, .6), O + Vector((TR.choice((-1, 1)) * TR.uniform(3, 20), TR.uniform(-2, 7), 0)), pmat("ta_snow", "#EEF2F6", .6), (1.5, 1.2, .4))
    plume("mm_breath", "matsumoto", P + Vector((0, -.4, 1.45)), .6, .06, vol_mat("nm_br", "#FFFFFF", .6, 6), Vector((0, -.5, .2)), 4, .2)
    _face_lights("mm", O, P, "#FFF0E0", "#BFD8FF")
    post(.5, 1.2, .004, .2)
    TOWNS["matsumoto"] = dict(light="day", sun=(3.0, (72, 0, 80), "#FFEAD0"), stand=[P], face=0.0, members=["内川幸太郎"], exposure=-.2,
                              cams=_cams(O, P, O + Vector((0, 110, 20)), 28, Vector((0, .3, .02)), C + Vector((0, 0, 36)), 1.0, .9, 4.6))

# ---------------- 茅野市（日向藍子）: 冬の朝 ----------------
def town_chino(O):
    """八ヶ岳の雪山・寒天の天日干し（田んぼに白い棒の列）・御柱の巨木・吐く息"""
    kit(); sky("clear", .9, math.radians(70))
    P = O + Vector((0, 3, 0))
    terrain("cn_g", O + Vector((0, 60, 0)), 260, 160, G("cn_frost", "snow_03", .4, "#C8C8C0", "#C8C8C0"), None, 80, .08)
    KT = pmat("cn_kanten", "#F4F2E8", .6, .05, 20, .4); ST = pmat("cn_straw", "#C8A870", .9, .3, 30, .6)
    for r_ in range(10):      # 寒天の干し場（低い棚の上のわらと、白い寒天の棒）
        x = -16 + r_ * 3.6
        if -1.8 < x < 1.8: continue
        bbox(f"cn_rack{r_}", (1.6, 60, .08), O + Vector((x, 40, .7)), ST, r=.05)
        for q in range(14): cyl(f"cn_leg{r_}{q}", .04, .7, O + Vector((x - .7, 12 + q * 4.4, 0)), M_WOODK); cyl(f"cn_leg2{r_}{q}", .04, .7, O + Vector((x + .7, 12 + q * 4.4, 0)), M_WOODK)
        for q in range(120): bbox(f"cn_k{r_}_{q}", (.04, .3, .04), O + Vector((x - .6 + (q % 4) * .4, 10.5 + (q // 4) * 2.0, .8)), KT, r=.2)
    # 御柱（皮をむいた巨木・ロープ）
    OB = O + Vector((-10, 30, 0)); flimb("cn_onb", OB, OB + Vector((0, .5, 16)), .6, pmat("cn_log", "#D8C8A8", .7, .1, 10, .3)); prism("cn_onbt", (1.3, 1.3, 1.4), OB + Vector((0, .5, 16)), pmat("cn_log", "#D8C8A8", .7))
    for k in range(4): curve_line(f"cn_rope{k}", sag(OB + Vector((0, 0, 3 + k * 2)), OB + Vector((-8 + k * 2, -6, 0)), .5, 6), .05, pmat("cn_ropem", "#E8DCC0", .8))
    # 八ヶ岳（とがった峰がつらなる）
    MT = mtn_mat("cn_yatsu", "#3E4E40", "#7A7A80", "#F6F8FC", 0, 2900, 1600)
    for j, (dx, h) in enumerate(((-3000, 2700), (-1500, 2850), (0, 2899), (1300, 2800), (2700, 2600), (4200, 2500))): mountain(f"cn_y{j}", O + Vector((dx * .5, 8000, 0)), 2000, h * .9, MT, .25, 0, (1, 1), j * 1.7)
    hills("cn_h", O, 8, -6000, 6000, 6000, 9000, 1200, 2000, 200, 500, mtn_mat("cn_hm", "#3E4A3E", "#5E5E5A", None, 0, 500))
    for i in range(8): house(f"cn_h{i}", O + Vector((TR.uniform(-80, 80), TR.uniform(120, 200), 0)), 9, 9, 6, TR.uniform(0, 3), "#E6E0D4", "#3E4A5A")
    for i in range(3): person_mob(f"cn_work{i}", O + Vector((-8 + i * 7, 20 + i * 8, 0)), TR.uniform(0, 6), "#3E4A5A")
    plume("cn_breath", "chino", P + Vector((0, -.4, 1.45)), .6, .06, vol_mat("nm_br", "#FFFFFF", .6, 6), Vector((0, -.5, .2)), 4, .2)
    falling("cn_dust", "chino", O, 60, (.03, .03, .03), (-8, 8, -2, 14, 0, 6), pmat("cn_dia", "#FFFFFF", .2, 0, emit=2), .2, .4)      # ダイヤモンドダスト
    _face_lights("cn", O, P, "#FFF0E0", "#BFD8FF")
    post(.6, 1.1, .004, .1)
    TOWNS["chino"] = dict(light="day", sun=(3.2, (76, 0, 70), "#FFE4C0"), stand=[P], face=0.0, members=["日向藍子"], exposure=-.2,
                          cams=_cams(O, P, O + Vector((0, 200, 60)), 26, Vector((0, .3, 0)), O + Vector((0, 16000, 2850)), .9, .9, 4.8))

# ---------------- 長野市（竹内元太）: 秋の朝 ----------------
def town_nagano(O):
    """善光寺の本堂（大きな屋根）と山門・石畳の参道・宿坊・りんごの木・そば屋・鳩"""
    kit(); sky("morning", 1.0, math.radians(110))
    P = O + Vector((0, 3, 0))
    bbox("ng_sando", (10, 220, .2), O + Vector((0, 100, -.1)), G("ng_ishi", "cobblestone_floor_01", .6, "#A8A49A", "#8A867E"), r=.001)
    bbox("ng_side", (200, 220, .2), O + Vector((0, 100, -.12)), G("ng_grav", "gravel_floor", .5, "#B8AE98", "#A89E88"), r=.001)
    temple("ng_sanmon", O + Vector((0, 60, 0)), 20, 10, 9, 0, "#6E4A32", "#4A5048")
    hiproof("ng_sm2", 18, 8, 4, O + Vector((0, 60, 19.5)), kawara("ng_kw", "#4A5048", .3), 0, .3)
    temple("ng_hondo", O + Vector((0, 150, 0)), 30, 54, 14, 0, "#6E4A32", "#3A3F44", lit=.5)
    for sx in (-1, 1):
        for i in range(8):
            p = O + Vector((sx * 14, 8 + i * 12, 0)); bbox(f"ng_sb{sx}{i}", (10, 10, 6), p + Vector((0, 0, 3)), pmat("ng_wall", "#E8E2D4", .8), r=.01)
            prism(f"ng_sbr{sx}{i}", (11, 11, 2.6), p + Vector((0, 0, 6)), kawara("ng_kw", "#4A5048", .3)).rotation_euler = (0, 0, math.pi / 2)
            bbox(f"ng_sbd{sx}{i}", (.2, 6, 2.4), p + Vector((-sx * 5.05, 0, 1.2)), pmat("ng_kousi", "#4A3424", .7, .2, 30, .5), r=.02)
            if i % 2: chochin(f"ng_cl{sx}{i}", p + Vector((-sx * 5.4, 0, 2.8)), "#FFE0B0", 3, .8)
        for i in range(12): bbox(f"ng_tor{sx}{i}", (.6, .6, 1.8), O + Vector((sx * 5.6, 10 + i * 8, .9)), M_STONE, r=.1); prism(f"ng_torr{sx}{i}", (1.2, 1.2, .5), O + Vector((sx * 5.6, 10 + i * 8, 1.9)), M_STONE)
    bbox("ng_koro", (2, 2, 1.4), O + Vector((0, 100, .7)), pmat("ng_bronze", "#4A4438", .4, .2, metal=.6), r=.1); plume("ng_senko", "nagano", O + Vector((0, 100, 1.6)), 5, .4, vol_mat("ng_smk", "#E8E8E8", .3, 4), Vector((.2, .1, 0)), 6, .3)
    APL = pmat("ng_apple", "#C8302A", .4, .1)
    for i in range(4):
        p = O + Vector((-8 + i * 16 if i < 2 else 8 + (i - 2) * 4, 6 + i * 3, 0)); tree(f"ng_at{i}", p + Vector((-12 if i < 2 else 3, 0, 0)), 4, 2.4, M_LEAF, 8)
        for q in range(10): fsphere(f"ng_ap{i}{q}", .08, p + Vector((-12 if i < 2 else 3, 0, 0)) + Vector((TR.uniform(-1, 1), TR.uniform(-1, 1), TR.uniform(2.4, 3.6))), APL)
    PG = []
    for i in range(12):
        g = fsphere(f"ng_pigeon{i}", .12, O + Vector((TR.uniform(-3, 3), TR.uniform(6, 16), .12)), pmat("ng_pg", "#7A808A", .7), (1.4, 1, 1)); PG.append((g, g.location.copy(), i))
    ANIMS.append(("nagano", lambda t: [setattr(g, "location", p0 + Vector((.2 * math.sin(t * 2 + i), .15 * math.cos(t * 1.7 + i), .05 * abs(math.sin(t * 6 + i))))) for g, p0, i in PG]))
    KY = [pmat("sa_k" + c, c, .8, .35, 4, .5) for c in ("#C87A2A", "#D89A3A", "#A85A2A")]
    for i in range(14): tree(f"ng_ky{i}", O + Vector((TR.choice((-1, 1)) * TR.uniform(22, 50), TR.uniform(60, 200), 0)), TR.uniform(12, 16), 6, TR.choice(KY), 10)
    hills("ng_h", O, 6, -2000, 2000, 1500, 2500, 600, 1000, 200, 500, mtn_mat("ng_hm", "#6A5A3A", "#7A7468", None, 0, 500))
    crowd("ng_mob", O, 14, -3, 3, 8, 110, 0)
    _face_lights("ng", O, P)
    post(.5, 1.2, .004, .3)
    TOWNS["nagano"] = dict(light="day", sun=(3.4, (66, 0, 110), "#FFE6C4"), stand=[P], face=0.0, members=["竹内元太"],
                           cams=_cams(O, P, O + Vector((0, 60, 10)), 26, Vector((0, .35, 0)), O + Vector((0, 60, 23)), 1.2, .8, 4.6))

# ---------------- 小浜市（朝倉康心）: 夏の昼 ----------------
def town_obama(O):
    """若狭湾の青い海と岩の入り江・焼き鯖の店（串に刺した鯖を焼く煙）・漁港・山の上に明通寺の三重塔"""
    kit(); sky("clear", 1.0, math.radians(200))
    P = O + Vector((0, 3, 0))
    bbox("ob_quay", (120, 16, 2), O + Vector((0, 1, -1)), G("ob_conc", "concrete_wall_008", .5, "#B8B4AC", "#A8A49C"), r=.002)
    sea("ob_sea", O + Vector((0, 700, 0)), 4000, 1380, "#1E7AA8", -1.6, .45, 1.1)
    for i in range(5): boat(f"ob_boat{i}", O + Vector((-40 + i * 16, 24, -1.6)), math.radians(90 + TR.uniform(-6, 6)), 12, "#F2F2EE", "#F4F4F2", True, 0)
    # 入り江の岩と山（緑の山が海に落ちる）
    MT = mtn_mat("ob_mt", "#2E5A2A", "#5A5A4A", None, 0, 400)
    for j, (x, y, r, h) in enumerate(((-260, 300, 220, 220), (300, 420, 260, 300), (-80, 900, 400, 420), (500, 1100, 500, 500))): mountain(f"ob_m{j}", O + Vector((x, y, -2)), r, h, MT, .3, 0, (1.3, 1), j * 2.2)
    for i in range(20): fsphere(f"ob_rock{i}", TR.uniform(2, 6), O + Vector((TR.uniform(-200, -60), TR.uniform(120, 240), -2)), M_STONE, (1.3, 1, .7))
    pagoda("ob_pagoda", O + Vector((300, 420, 270)), 3, 8, 5)
    # 焼き鯖の店（手前の左: 炭の上に串の鯖がずらり・煙）
    S = O + Vector((-5.5, 5, 0)); bbox("ob_stall", (3.6, 2.2, 1.0), S + Vector((0, 0, .5)), M_WOODK, r=.04)
    bbox("ob_sumi", (3.2, 1.2, .2), S + Vector((0, 0, 1.05)), glow("ob_coal", "#FF5A20", 3), r=.1)
    for q in range(10):
        c = S + Vector((-1.4 + q * .32, 0, 1.4)); flimb(f"ob_kushi{q}", c - Vector((0, .7, .2)), c + Vector((0, .7, .2)), .015, pmat("ob_kushim", "#D8C8A0", .6))
        fsphere(f"ob_saba{q}", .14, c, pmat("ob_sabam", "#8A6A3A", .5, .3, 12, .3), (.6, 2.4, .5))
    plume("ob_smoke", "obama", S + Vector((0, 0, 1.6)), 4, .6, vol_mat("ob_smk", "#D8D0C8", .2, 3), Vector((.3, .2, 0)), 6, .4)
    bbox("ob_roof", (4.2, 3, .1), S + Vector((0, .3, 2.6)), pmat("ob_tent", "#2E5FA8", .7), (math.radians(-8), 0, 0), r=.05)
    for q in ((-1.9, -1), (1.9, -1), (-1.9, 1.4), (1.9, 1.4)): cyl(f"ob_tp{q}", .05, 2.6, S + Vector((q[0], q[1], 0)), M_WOODK)
    person_mob("ob_cook", S + Vector((0, 1.4, 0)), math.pi, "#E8E2D0")
    for i in range(6): crowd(f"ob_mob{i}", O + Vector((TR.uniform(-20, 20), TR.uniform(4, 8), 0)), 1, 0, 1, 0, 1, TR.uniform(0, 6))
    GL = []
    for i in range(6):
        g = bpy.data.objects.new(f"ob_gull{i}", None); add(g); g.location = O + Vector((TR.uniform(-20, 20), TR.uniform(25, 60), TR.uniform(8, 16)))
        fsphere(f"ob_gb{i}", .2, Vector((0, 0, 0)), M_WHITE, (2, 1, .8), g)
        for sy in (-1, 1): bbox(f"ob_gw{i}{sy}", (.3, .9, .03), Vector((0, sy * .5, 0)), M_WHITE, parent=g, r=.3)
        GL.append((g, g.location.copy(), i))
    ANIMS.append(("obama", lambda t: [setattr(g, "location", p0 + Vector((math.sin(t * .5 + i) * 8, math.cos(t * .4 + i) * 5, math.sin(t + i)))) for g, p0, i in GL]))
    _face_lights("ob", O, P)
    post(.4, 1.3, .004, .1)
    TOWNS["obama"] = dict(light="day", sun=(4.0, (40, 0, 200), "#FFF8EE"), stand=[P], face=0.0, members=["朝倉康心"],
                          cams=_cams(O, P, O + Vector((40, 300, 30)), 26, Vector((0, .3, 0)), O + Vector((300, 420, 300)), 1.3, 1.0, 4.8))

# ---------------- 小牧市（三浦智博）: 春の昼 ----------------
def town_komaki(O):
    """小牧山の上の城と、近くの飛行場へ降りる飛行機（頭の上を）・桜・住宅地"""
    kit(); sky("day", 1.0, math.radians(120))
    P = O + Vector((0, 3, 0))
    bbox("km2_road", (8, 120, .2), O + Vector((0, 40, -.1)), G("km2_asph", "asphalt_02", .4, None, "#6A6A6E"), r=.001)
    terrain("km2_g", O + Vector((0, 60, 0)), 300, 160, G("km2_grass", "leafy_grass", .3, None, "#6E9A4A"), None, 60, .1)
    mountain("km2_yama", O + Vector((0, 260, 0)), 160, 86, mtn_mat("km2_ym", "#3E6A2E", "#4E6A3A", None, 0, 86), .25, .15, (1.2, 1), 1.3)
    jcastle("km2_castle", O + Vector((0, 260, 72)), 3, (14, 11), 4.4, "#F2EFE6", "#4A5A62", False, 2.0)
    SK = pmat("sakura", "#F6C6D4", .7, .2, 8, .4, dark="#E8A2B8")
    for i in range(30): a = TR.uniform(0, 6.28); r_ = TR.uniform(60, 140); sakura(f"km2_skm{i}", O + Vector((math.cos(a) * r_, 260 + math.sin(a) * r_ * .8, 86 * max(0, 1 - r_ / 160) ** 1.6)), 7, 7, SK)
    for sx in (-1, 1):
        for i in range(6): sakura(f"km2_sk{sx}{i}", O + Vector((sx * 6, 6 + i * 12, 0)), 6.5, 6, SK)
        for i in range(8): house(f"km2_h{sx}{i}", O + Vector((sx * TR.uniform(14, 22), 4 + i * 14, 0)), 8, 9, 5.6, -sx * math.pi / 2, TR.choice(("#E6E0D4", "#F0EDE6", "#D8D0C0")), TR.choice(("#55595E", "#7A4A3A")))
    JT = jet("km2_jet", O + Vector((-160, 120, 90)), (0, math.radians(-4), math.radians(10)), 1.0, "#F4F5F6", "#C9CED3", "#3E8A5A")
    ANIMS.append(("komaki", lambda t, j=JT, p0=JT.location.copy(): setattr(j, "location", p0 + Vector((math.cos(math.radians(10)) * 55 * t, math.sin(math.radians(10)) * 55 * t, -3.5 * t)))))
    for g in range(2):
        for k in (-1, 1): fsphere(f"km2_gear{g}{k}", .6, Vector((2 - g * 8, k * 2.2 if g else 0, -3.4)), M_BLACKW, (1, .4, 1), JT)
    falling("km2_pt", "komaki", O, 120, (.05, .04, .005), (-10, 10, -2, 18, 0, 8), pmat("sb_ptm", "#FFD8E4", .6, .1), .5, 1.2, True)
    for i in range(5): pole(f"km2_pole{i}", O + Vector((4.6, -2 + i * 20, 0)))
    for i in range(4): wires(f"km2_w{i}", [O + Vector((4.6 + d, -2 + i * 20, 7.9)) for d in (-.7, 0, .7)], [O + Vector((4.6 + d, -2 + (i + 1) * 20, 7.9)) for d in (-.7, 0, .7)], .4)
    crowd("km2_mob", O, 6, -3, 3, 10, 40, 0)
    _face_lights("km2", O, P)
    post(.4, 1.3, .004, .1)
    TOWNS["komaki"] = dict(light="day", sun=(3.8, (46, 0, 120), "#FFF6E8"), stand=[P], face=0.0, members=["三浦智博"],
                           cams=_cams(O, P, O + Vector((0, 200, 60)), 26, Vector((0, .3, .02)), O + Vector((0, 260, 98)), .7, .9, 4.6))

# ---------------- 田原市（永井孝典）: 冬の夜 ----------------
def town_tahara(O):
    """夜に光る電照菊の温室（ビニールハウスが一面にあたたかく光る）・伊良湖岬の灯台（光がまわる）・キャベツ畑"""
    kit(); sky("night", .2)
    P = O + Vector((0, 3, 0))
    terrain("th_g", O + Vector((0, 0, 0)), 60, 20, G("th_soil", "farm_soil", .3, "#5A4A3A", "#5A4A3A"), None, 40, .1)
    CB = pmat("th_cab", "#6E9A5A", .6, .2, 6, .6, dark="#4E7A3E")
    for r_ in range(8):
        x = -14 + r_ * 1.6
        if -1.6 < x < 1.6: continue
        for k in range(10): fsphere(f"th_cab{r_}{k}", .3, O + Vector((x, 1 + k * .9, .22)), CB, (1, 1, .75))
    GH = pmat("th_gh", "#FFF2D0", .3, .05, emit=3.0, ecol="#FFE6A8")      # 光るビニール
    FR = pmat("th_frame", "#C8C8C0", .4, metal=.5)
    for gx in range(8):
        for gy in range(10):
            c = O + Vector((-140 + gx * 36, 30 + gy * 26, 0)); L_ = 30; W_ = 8
            if abs(c.x) < 20 and gy < 2: continue      # カメラのすぐ前に大きな筒が立ちふさがった（2026-12-21）
            for q in range(3):      # かまぼこ形のハウス（半分うまった筒）と骨組みの線
                b0 = c + Vector((-L_ / 2, q * (W_ + .6), 0)); flimb(f"th_gh{gx}{gy}{q}", b0, b0 + Vector((L_, 0, 0)), W_ / 2, GH)
                for z in range(5): flimb(f"th_ghr{gx}{gy}{q}{z}", b0 + Vector((z * L_ / 4, 0, 0)), b0 + Vector((z * L_ / 4 + .01, 0, 0)), W_ / 2 + .05, FR)
    for i in range(16): light(f"th_ghL{i}", O + Vector((-120 + (i % 4) * 70, 40 + (i // 4) * 60, 8)), 1.5e4, "#FFE2A0", 10)
    hills("th_h", O, 6, -2000, 2000, 1400, 2200, 400, 800, 60, 160, mtn_mat("th_hm", "#141A20", "#1A2028", None, 0, 160))
    sea("th_sea", O + Vector((1600, 2000, 0)), 3000, 2000, "#050A14", -1)
    LH = O + Vector((520, 1400, 30)); BM = lighthouse("th_lh", LH, 15)
    ANIMS.append(("tahara", lambda t, b=BM: setattr(b, "rotation_euler", (0, 0, t * 1.2))))
    mountain("th_cape", O + Vector((560, 1420, -2)), 120, 32, mtn_mat("th_cm", "#1A2418", "#2A2A2A", None, 0, 32), .3, 0, (1.4, 1))
    for i in range(6): pole(f"th_pole{i}", O + Vector((-4, -2 + i * 24, 0)))
    falling("th_star", "tahara", O, 0, (.02, .02, .02), (0, 1, 0, 1, 0, 1), M_WHITE)
    _face_lights("th", O, P, "#FFE2B0", "#9CC8FF", 1.0)
    post(.9, .9, .006, .3)
    TOWNS["tahara"] = dict(light="night", stand=[P], face=0.0, members=["永井孝典"],
                           cams=_cams(O, P, O + Vector((0, 160, 2)), 24, Vector((0, .3, .02)), None, 2.0, .9, 5.0))

# ---------------- 豊橋市（鈴木優）: 夏の夜 ----------------
def town_toyohashi(O):
    """手筒花火（人が抱えた竹の筒から火の粉が噴き上がる）・神社の境内・路面電車"""
    kit(); sky("night", .15)
    P = O + Vector((0, 3, 0))
    bbox("tb_keidai", (60, 60, .2), O + Vector((0, 20, -.1)), G("tb_grav", "gravel_floor", .5, "#8A8478", "#7A7468"), r=.001)
    temple("tb_shaden", O + Vector((0, 46, 0)), 18, 12, 6, 0, "#6E4A32", "#3A3F44", lit=.5)
    torii("tb_torii", O + Vector((0, 26, 0)), 8, "#C8362E")
    for sx in (-1, 1):
        for i in range(5): chochin(f"tb_cl{sx}{i}", O + Vector((sx * 6, 12 + i * 6, 2.6)), "#FFB070", 5, 1.0)
    crowd("tb_crowd", O, 40, -20, 20, 22, 40, math.pi, ("#2E3E6E", "#E8E0D0", "#B8486A", "#3E6A5A", "#1E2A3A"), (.85, 1.0))
    # 手筒花火: 3人がそれぞれ竹の筒を抱え、火の粉の柱（たくさんの光る粒が上へ噴いて落ちる）
    SP = []; SPM = glow("tb_spark", "#FFC060", 40)
    for j, x in enumerate((-7, 0, 7)):
        b = O + Vector((x, 16, 0)); m_ = person_mob(f"tb_te{j}", b, 0, "#F2F2EE", 1.0)
        flimb(f"tb_tube{j}", b + Vector((.2, -.3, .9)), b + Vector((.45, -.5, 1.9)), .14, pmat("tb_bamboo", "#C8B070", .6))
        for q in range(140): o = fsphere(f"tb_sp{j}_{q}", .05, b, SPM); SP.append((o, b + Vector((.45, -.5, 1.95)), TR.uniform(0, 1), TR.uniform(-1, 1), TR.uniform(-1, 1), TR.uniform(9, 14)))
        light(f"tb_tL{j}", b + Vector((.4, -.5, 3)), 6000, "#FFB050", 1.5)
    def sp(t):
        for o, base, ph, vx, vy, v0 in SP:
            u = (t * .9 + ph) % 1.0; tt = u * 2.0; o.location = base + Vector((vx * 2 * tt, vy * 2 * tt, v0 * tt - 4.9 * tt * tt))
            o.hide_render = o.location.z < base.z - 1.5
    ANIMS.append(("toyohashi", sp))
    smk = fog("tb_smoke", O + Vector((0, 16, 10)), (30, 10, 20), .02, "#C8B8A8")
    track("tb_trk", O + Vector((-80, -6, -.3)), O + Vector((80, -6, -.3)), 1.067, False)
    TM = train("tb_tram", O + Vector((-20, -6, .2)), 0, 1, "#E8E8E2", "#3E8A4A", None, 13, 2.4, 3.4, lit=1)
    ANIMS.append(("toyohashi", lambda t, r=TM, x0=O.x - 20: setattr(r.location, "x", x0 + 5 * t)))
    for i in range(20): tree(f"tb_tr{i}", O + Vector((TR.choice((-1, 1)) * TR.uniform(22, 40), TR.uniform(10, 70), 0)), TR.uniform(10, 16), 6, M_LEAF, 9)
    _face_lights("tb", O, P, "#FFD8B0", "#FFB060", 1.0)
    post(1.0, .85, .006, .4)
    TOWNS["toyohashi"] = dict(light="night", stand=[P], face=0.0, members=["鈴木優"],
                              cams=_cams(O, P, O + Vector((0, 20, 5)), 26, Vector((0, .3, .02)), O + Vector((0, 16, 12)), 1.0, .9, 5.0))

# ---------------- 豊中市（逢川恵夢）: 夕方 ----------------
def town_toyonaka(O):
    """頭の上すれすれに降りてくる旅客機（空港のそばの川の土手）・住宅地・土手で見上げる人"""
    kit(); sky("dusk", 1.1, math.radians(250))
    P = O + Vector((0, 3, 0)); GR = G("tn_grass", "leafy_grass", .3, "#A0A070", "#7A9A4A")
    terrain("tn_dote", O + Vector((0, 4, 0)), 200, 40, GR, lambda x, y: -1.5 * max(0, min(1, (abs(y) - 3) / 8)) + .06 * fbm(x * .2, y * .2), 60)
    bbox("tn_river", (300, 10, .2), O + Vector((0, 16, -2.8)), water("tn_w", "#6A6A7A", .04, 1.2, .2), r=0)
    for i in range(14): house(f"tn_h{i}", O + Vector((-60 + i * 9, 34 + TR.uniform(0, 6), -1.5)), 8, 8, 5.6, 0, TR.choice(("#E6E0D4", "#D8D0C0", "#C8D0D8")), "#55595E", lit=.4)
    # 空港の進入灯（赤と白の光の列）
    for i in range(14): fsphere(f"tn_al{i}", .35, O + Vector((0, 60 + i * 12, 3 + i * .1)), glow("tn_appr", "#FF4A3A" if i < 3 else "#FFF2D8", 25))
    JT = jet("tn_jet", O + Vector((0, -70, 48)), (0, math.radians(3), math.radians(-90)), 1.3, "#F4F5F6", "#C9CED3", "#2E5FA8")
    for g in range(2):
        for k in (-1, 1): fsphere(f"tn_gear{g}{k}", .6, Vector((2 - g * 8, k * 2.2 if g else 0, -3.4)), M_BLACKW, (1, .4, 1), JT)
    for sy in (-1, 1): light(f"tn_ll{sy}", Vector((14, sy * 3, -1)), 0, "#FFF6E0")
    LL = light("tn_land", O + Vector((0, -120, 50)), 4e4, "#FFF6E0", 1.0)
    ANIMS.append(("toyonaka", lambda t, j=JT, l=LL, p0=JT.location.copy(): (setattr(j, "location", p0 + Vector((0, 70 * t, -3.6 * t))), setattr(l, "location", p0 + Vector((0, 70 * t + 20, -3.6 * t - 1))))))
    crowd("tn_spot", O, 9, -12, 12, 1, 6, math.pi * .9, ("#3E5A7A", "#2A2A2A", "#E8E2D0"), (.9, 1.0))
    for i in range(3): bbox(f"tn_cam{i}", (.15, .25, .15), O + Vector((-8 + i * 7, 3, 1.6)), M_BLACKW, r=.2)
    for i in range(6): pole(f"tn_pole{i}", O + Vector((-36 + i * 14 + (6 if i >= 3 else 0), 30, -1.5)))
    _face_lights("tn", O, P, "#FFD0A0", "#FF9A60")
    post(.7, 1.0, .004, .6)
    TOWNS["toyonaka"] = dict(light="dusk", sun=(3.0, (84, 0, 250), "#FFA060"), stand=[P], face=0.0, members=["逢川恵夢"],
                             cams=[dict(loc=P + Vector((.6, -3.4, .6)), tgt=O + Vector((0, 6, 30)), lens=22, focus=P + Vector((0, 0, 1.2)), push=Vector((0, .1, 0)),
                                        keep=[P + Vector((0, 0, .05)), P + Vector((0, 0, 1.7)), O + Vector((0, 40, 44))]),
                                   dict(loc=P + Vector((.9, -2.4, 1.2)), tgt=P + Vector((0, 0, 1.3)), lens=40)])

# ---------------- 神戸市（園田賢）: 夜 ----------------
def town_kobe(O):
    """赤い鼓の形のポートタワーと白い網目の海洋博物館・メリケンパークの岸・港の船・山の夜景（六甲の光）"""
    kit(); sky("night", .2)
    P = O + Vector((0, 3, 0))
    bbox("kb_quay", (200, 16, .3), O + Vector((0, 0, -.15)), G("kb_pave", "rectangular_paving", .5, "#7A766E", "#6A665E", wet=1.2), r=.001)
    RL = pmat("kb_rail", "#2A2E34", .35, .05, metal=.6)
    for i in range(50): cyl(f"kb_rp{i}", .05, 1.1, O + Vector((-50 + i * 2, 8, 0)), RL)
    bbox("kb_rtop", (100, .12, .06), O + Vector((0, 8, 1.1)), RL, r=.3)
    bbox("kb_sea", (1600, 900, .2), O + Vector((0, 460, -2.2)), water("kb_w", "#060C18", .02, .9, .5), r=0)
    # ポートタワー（108m・鼓の形＝赤い管を斜めに組んだ双曲面）
    T = O + Vector((-40, 160, 0)); RED = pmat("kb_red", "#D8302A", .35, .05, emit=1.2, ecol="#FF4030")
    for q in range(32):
        a = 2 * math.pi * q / 32
        for sgn in (-1, 1):
            b0 = T + Vector((math.cos(a) * 14, math.sin(a) * 14, 0)); a2 = a + sgn * math.radians(110); b1 = T + Vector((math.cos(a2) * 14, math.sin(a2) * 14, 100))
            flimb(f"kb_pt{q}{sgn}", b0, b1, .35, RED)
    for z, r in ((0, 14), (50, 6.2), (100, 14)): cyl(f"kb_ring{z}", r + .6, 1.0, T + Vector((0, 0, z)), RED)
    cyl("kb_deck", 12, 6, T + Vector((0, 0, 92)), facade("kb_deckf", "#D8302A", "#2A3644", "#FFE7C0", .7, (1.0, 2.0), emit=3))
    cyl("kb_ant", .8, 14, T + Vector((0, 0, 102)), RED); light("kb_tflood", T + Vector((0, -60, 20)), 8e5, "#FF5040", 10)
    # 海洋博物館（白い帆の網目）
    M_ = O + Vector((50, 170, 0)); WH = pmat("kb_white", "#F4F8FF", .4, .02, emit=1.5, ecol="#E8F2FF")
    for k in range(16):
        x = -40 + k * 5.3
        for sgn in (-1, 1): flimb(f"kb_mm{k}{sgn}", M_ + Vector((x, 0, 0)), M_ + Vector((x + sgn * 22, 0, 30 * math.sin(math.pi * (k + 1) / 17))), .3, WH)
    bbox("kb_mmb", (90, 30, 10), M_ + Vector((0, 8, 5)), facade("kb_mmf", "#E8ECEF", lit_frac=.6, win=(2, 3)), r=.01)
    # 山の夜景（六甲山の斜面に光の点）
    MT = mtn_mat("kb_rokko", "#0E1218", "#141820", None, 0, 900)
    for j, (dx, h) in enumerate(((-2400, 700), (-800, 930), (800, 850), (2400, 750))): mountain(f"kb_m{j}", O + Vector((dx, 4000, 0)), 1800, h, MT, .2, 0, (1.4, 1), j * 2)
    for i in range(600):
        x = TR.uniform(-4000, 4000); y = TR.uniform(2400, 3400); fsphere(f"kb_nl{i}", TR.uniform(2, 4), O + Vector((x, y, TR.uniform(0, 200) * (y - 2400) / 1000)), glow("kb_nlm" + str(i % 2), ("#FFD9A0", "#E8F2FF")[i % 2], 20))
    for j in range(24): building(f"kb_bd{j}", O + Vector((-400 + j * 34, 600 + TR.uniform(0, 300), -2)), 24, 24, TR.uniform(30, 100), TR.choice(("#7A8088", "#9098A0")), .45)
    for i in range(3): boat(f"kb_ship{i}", O + Vector((-100 + i * 90, 300 + i * 40, -2.2)), math.radians(TR.uniform(-10, 10)), 40, "#F2F2EE", "#F4F4F2", True, 6)
    for i in range(6): streetlamp(f"kb_sl{i}", O + Vector((-24 + i * 10, 6.8, 0)), 4.5, 5, "#FFE2B0")
    crowd("kb_mob", O, 8, -16, 16, 6, 7.4, 0)
    fog("kb_fog", O + Vector((0, 300, 20)), (1000, 500, 60), .0015, "#3A4868")
    _face_lights("kb", O, P, "#FFE2C0", "#7FB2FF", 1.1)
    post(1.0, .85, .007)
    TOWNS["kobe"] = dict(light="night", stand=[P], face=0.0, members=["園田賢"],
                         cams=_cams(O, P, O + Vector((-10, 160, 50)), 26, Vector((0, .3, 0)), T + Vector((0, 0, 115)), 1.0, 1.0, 4.8))

# ---------------- 三田市（伊達朱里紗）: 秋の昼 ----------------
def town_sanda(O):
    """有馬富士（三角の山）・黒豆の畑・稲刈りの田んぼ・牛"""
    kit(); sky("autumn", 1.0, math.radians(140))
    P = O + Vector((0, 3, 0))
    terrain("sd2_g", O + Vector((0, 40, 0)), 300, 120, G("sd2_grass", "leafy_grass", .3, "#A8A060", "#8A9A4A"), None, 60, .1)
    bbox("sd2_aze", (2, 100, .25), O + Vector((0, 40, .05)), pmat("pd_aze", "#7A6A4E", .9, .3, 12, .4), r=.2)
    paddy("sd2_pd", O, 2, 120, -10, 100, (20, 14), rice=True, gold=True)
    BEAN = pmat("sd2_bean", "#5A6A2A", .8, .35, 6, .6, dark="#3A4A1E")
    for r_ in range(10): crop_rows(f"sd2_mame{r_}", O, -60, -2, -6 + r_ * 1.4, -6 + r_ * 1.4, 1.4, BEAN, .9)
    for i in range(30): fsphere(f"sd2_pod{i}", .05, O + Vector((TR.uniform(-20, -2), TR.uniform(-6, 7), .8)), pmat("sd2_podm", "#2A2A1E", .6), (1, 1, 2.2))
    mountain("sd2_arimafuji", O + Vector((-40, 900, 0)), 420, 374, mtn_mat("sd2_am", "#4A6A3A", "#6A5A3A", None, 0, 374), .14, 0, (1, 1), 4)
    hills("sd2_h", O, 8, -2000, 2000, 1400, 2200, 500, 900, 120, 300, mtn_mat("sd2_hm", "#5A6A44", "#7A6A50", None, 0, 300))
    for i in range(6): house(f"sd2_h{i}", O + Vector((TR.uniform(-150, 150), TR.uniform(200, 320), 0)), 10, 9, 6, TR.uniform(0, 3), "#E6E0D4", "#3E4A5A")
    COW = []
    for i in range(4):
        c = bpy.data.objects.new(f"sd2_cow{i}", None); add(c); c.location = O + Vector((TR.uniform(-40, -10), TR.uniform(24, 44), 0)); c.rotation_euler = (0, 0, TR.uniform(0, 6))
        BK = pmat("sd2_cowm", "#1A1614", .7)
        fsphere(f"sd2_cb{i}", .8, Vector((0, 0, 1.2)), BK, (1.6, .8, .8), c); fsphere(f"sd2_ch{i}", .4, Vector((1.3, 0, 1.4)), BK, (1.2, .8, .9), c)
        for sx in (-.8, .8):
            for sy in (-.35, .35): flimb(f"sd2_cl{i}{sx}{sy}", Vector((sx, sy, .9)), Vector((sx, sy, 0)), .12, BK, c)
        COW.append((c, i))
    ANIMS.append(("sanda", lambda t: [setattr(c, "rotation_euler", (0, 0, c.rotation_euler.z + .0)) for c, i in COW]))
    fence("sd2_fence", O + Vector((-45, 20, 0)), O + Vector((-5, 20, 0)), 1.2, M_WOODK, 2)
    HZ = pmat("js_haza", "#C8A048", .9, .3, 20, .6)
    for j in range(3):
        a = O + Vector((10 + j * 16, 14 + j * 8, 0)); b = a + Vector((10, 0, 0))
        for q in range(5): flimb(f"sd2_hp{j}{q}", a.lerp(b, q / 4), a.lerp(b, q / 4) + Vector((0, 0, 2.2)), .05, M_WOODK)
        bbox(f"sd2_hz{j}", (10, .5, 1.1), a + Vector((5, 0, 1.6)), HZ, r=.3)
    DR = []
    for i in range(10):
        d_ = bbox(f"sd2_tombo{i}", (.08, .02, .02), O + Vector((TR.uniform(-4, 4), TR.uniform(0, 10), TR.uniform(1, 2.5))), pmat("kg_tb", "#D04020", .4), r=.3); DR.append((d_, d_.location.copy(), i))
    ANIMS.append(("sanda", lambda t: [setattr(o, "location", p0 + Vector((math.sin(t * 1.5 + i) * 1.2, math.cos(t * 1.1 + i) * .8, .2 * math.sin(t * 4 + i)))) for o, p0, i in DR]))
    _face_lights("sd2", O, P)
    post(.4, 1.3, .004, .3)
    TOWNS["sanda"] = dict(light="day", sun=(3.6, (54, 0, 140), "#FFE8C8"), stand=[P], face=0.0, members=["伊達朱里紗"],
                          cams=_cams(O, P, O + Vector((-30, 600, 120)), 28, Vector((0, .3, .02)), O + Vector((-40, 900, 380)), 1.0, .9, 4.6))

# ---------------- 佐世保市（瑞原明奈）: 夕方 ----------------
def town_sasebo(O):
    """展望台の手すりから見下ろす九十九島（緑の小さな島が無数に浮かぶ海）・遊覧船・港"""
    kit(); sky("sunset", 1.1, math.radians(200))
    P = O + Vector((0, 3, 0))
    bbox("ss_deck", (14, 10, .3), O + Vector((0, 3, -.15)), G("ss_plank", "brown_planks_05", .5, None, "#7A5A3E"), r=.01)
    RL = pmat("ss_rail", "#5A4A3A", .6, .2)
    for i in range(15): cyl(f"ss_rp{i}", .06, 1.1, O + Vector((-7 + i, 7.6, 0)), RL)
    bbox("ss_rtop", (14, .14, .08), O + Vector((0, 7.6, 1.1)), RL, r=.3)
    for sx in (-7, 7): bbox(f"ss_rside{sx}", (.14, 10, .08), O + Vector((sx, 3, 1.1)), RL, r=.3)
    terrain("ss_slope", O + Vector((0, 60, 0)), 300, 100, mtn_mat("ss_sl", "#2E4A2A", "#4A5A3A", None, -160, 0), lambda x, y: -160 * max(0, min(1, (y + 51) / 45)) ** .8 + 2 * fbm(x * .05, y * .05) * min(1, max(0, (y + 51) / 10)), 80)
    for i in range(40):
        x_ = TR.choice((-1, 1)) * TR.uniform(12, 60); y_ = TR.uniform(9, 30); tree(f"ss_tr{i}", O + Vector((x_, y_, -160 * max(0, min(1, (y_ - 9) / 45)) ** .8)), TR.uniform(5, 8), 4, M_LEAF, 7)      # 正面（島の見える所）は空ける
    sea("ss_sea", O + Vector((0, 2000, 0)), 6000, 4000, "#C88A6A", -160, .35, .6)
    MT = mtn_mat("ss_isl", "#2E4A2A", "#4A5A3A", None, -160, -100)
    for j in range(70):
        x = TR.uniform(-1600, 1600); y = TR.uniform(250, 3000); r = TR.uniform(20, 90) * (1 + y / 2000)
        mountain(f"ss_isl{j}", O + Vector((x, y, -161)), r, r * TR.uniform(.35, .6), MT, .3, 0, (TR.uniform(1, 1.6), 1), j, 32)
    BT = boat("ss_boat", O + Vector((-200, 700, -160)), math.radians(20), 30, "#F2F2EE", "#F4F4F2", True, 4)
    ANIMS.append(("sasebo", lambda t, b=BT, p0=BT.location.copy(): setattr(b, "location", p0 + Vector((math.cos(math.radians(20)) * 6 * t, math.sin(math.radians(20)) * 6 * t, 0)))))
    WAKE = bbox("ss_wake", (60, 3, .1), O + Vector((-230, 690, -159.9)), pmat("ss_wakem", "#FFF4E8", .5), (0, 0, math.radians(20)), r=.3)
    fsphere("ss_sun", 70, O + Vector((200, 6000, 80)), glow("cg_sunm", "#FFB060", 25))
    for i in range(4): crowd(f"ss_mob{i}", O + Vector((-5 + i * 3, 6.6, 0)), 1, 0, .3, 0, .3, 0)
    sign_board("ss_board", O + Vector((5.5, 7.2, 1.4)), 2.4, 1.2, "#3E6A4A", 0)
    _face_lights("ss", O, P, "#FFD0A0", "#FF9A60")
    post(.7, 1.0, .004, .6)
    TOWNS["sasebo"] = dict(light="dusk", sun=(3.0, (84, 0, 200), "#FFA060"), stand=[P], face=0.0, members=["瑞原明奈"],
                           cams=[dict(loc=P + Vector((.8, -2.6, 2.2)), tgt=O + Vector((0, 500, -160)), lens=24, focus=P + Vector((0, 0, 1.2)), push=Vector((0, .25, 0)),
                                      keep=[P + Vector((0, 0, .05)), P + Vector((0, 0, 1.7)), O + Vector((0, 400, -160))]),
                                 dict(loc=P + Vector((.9, -2.4, 1.2)), tgt=P + Vector((0, 0, 1.3)), lens=40)])

TOWN_FUNCS.update({"shibata": town_shibata, "nagaoka": town_nagaoka, "takaoka": town_takaoka, "matsumoto": town_matsumoto, "chino": town_chino,
                   "nagano": town_nagano, "obama": town_obama, "komaki": town_komaki, "tahara": town_tahara, "toyohashi": town_toyohashi,
                   "toyonaka": town_toyonaka, "kobe": town_kobe, "sanda": town_sanda, "sasebo": town_sasebo})

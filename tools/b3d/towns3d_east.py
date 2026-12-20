# -*- coding: utf-8 -*-
"""出身地マップ v3 の町（北海道〜千葉）。towns3d.py から exec される。設計は docs/video-3d.md「町ごとの情景」。
どの町も: 奥に主役の名所（本物に近い大きさ・遠く）・中に町の景色・手前（選手のまわり）に小物・動くもの・空の写真・太陽・顔を照らす光。
カメラ0＝名所と選手が入る引き（ゆっくり寄る）、カメラ1＝顔の寄り。選手は O の近く（y=2〜4）に立ち、カメラ（-y）を向く。"""

def _face_lights(nm, O, P, key="#FFE2C0", rim="#9CC8FF", k=1.0):
    """顔を照らす光（正面の主光・横の補い・うしろの縁どり）。P＝立つ所"""
    light(nm + "_key", P + Vector((1.6, -2.4, 1.8)), 160 * k, key, 1.0); light(nm + "_fill", P + Vector((-1.8, -1.8, 1.5)), 50 * k, key, .8)
    light(nm + "_rim", P + Vector((-.8, 1.6, 2.2)), 140 * k, rim, .5)
def _cams(O, P, far, lens=24, push=Vector((0, .3, -.03)), keep_far=None, h=1.2, dx=1.0, back=4.6, close_h=1.2):
    """カメラ0（選手のすぐうしろの低い所から、名所を見上げる。墨田区と同じ撮り方）とカメラ1（顔の寄り）。
    back は 2.8m まで・高さは 1.55m 以上にする（遠く低いと、選手が小さく地面ばかり映った。2026-12-20）"""
    back = min(back, 2.8); h = max(h, 1.55); dx = max(-1.2, min(1.2, dx))
    c0 = dict(loc=P + Vector((dx, -back, h)), tgt=far, lens=lens, focus=P + Vector((0, 0, 1.2)), push=push, keep=[P + Vector((0, 0, .05)), P + Vector((0, 0, 1.7))] + ([keep_far] if keep_far else []))
    c1 = dict(loc=P + Vector((.9, -2.4, close_h)), tgt=P + Vector((0, 0, 1.3)), lens=40)
    return [c0, c1]

# ---------------- 苫小牧市（茅森早香）: 冬の朝・雪 ----------------
def town_tomakomai(O):
    """製紙工場の紅白の大煙突と白い煙・雪の樽前山（頂上の溶岩ドーム）。手前は雪の屋外リンクでアイスホッケーをする子ども・雪かきの跡・港のフェリー"""
    kit(); sky("clear", .8, math.radians(40))
    SN = G("tk_snow", "snow_02", .4, "#C8D2E0", "#DDE4EE")
    terrain("tk_g", O + Vector((0, 40, 0)), 220, 160, SN, lambda x, y: .4 * fbm(x * .05, y * .05) * max(0, min(1, (y - 20) / 40)), 120)      # 手前（選手とリンク）は平ら
    P = O + Vector((0, 3, 0))
    # 雪かきの山（道の両わき）と、除雪した道
    bbox("tk_road", (6, 120, .05), O + Vector((-6, 40, .02)), G("tk_asn", "asphalt_snow", .4, None, "#7A7E84"), r=.01)
    for i in range(30):
        for sx in (-1, 1): fsphere(f"tk_bank{sx}{i}", TR.uniform(.7, 1.1), O + Vector((-6 + sx * 3.6, -10 + i * 4 + TR.uniform(-1, 1), .2)), SN, (1.6, 1.3, .55))
    # 屋外リンク（板のかこい・氷・ゴール・子ども）
    R = O + Vector((5, 17, 0)); ICE = pmat("tk_ice", "#DCEAF2", .05, .05, 3, .05)
    bbox("tk_ice", (30, 15, .08), R + Vector((0, 0, .04)), ICE, r=.002)
    for sx in (-1, 1):
        bbox(f"tk_bdx{sx}", (30, .12, 1.1), R + Vector((0, sx * 7.5, .55)), M_WHITE, r=.05); bbox(f"tk_bdy{sx}", (.12, 15, 1.1), R + Vector((sx * 15, 0, .55)), M_WHITE, r=.05)
        bbox(f"tk_bdr{sx}", (30, .14, .12), R + Vector((0, sx * 7.5, .2)), pmat("tk_bred", "#C8362E", .5), r=.1)
        g = R + Vector((sx * 12.5, 0, 0)); [flimb(f"tk_goal{sx}{q}", g + Vector((0, q, 0)), g + Vector((0, q, 1.2)), .04, M_RED) for q in (-.9, .9)]; flimb(f"tk_goalt{sx}", g + Vector((0, -.9, 1.2)), g + Vector((0, .9, 1.2)), .04, M_RED)
    KIDS = []
    for i in range(6):
        k_ = person_mob(f"tk_kid{i}", R + Vector((TR.uniform(-10, 10), TR.uniform(-5, 5), .08)), TR.uniform(0, 6.28), TR.choice(("#C8362E", "#2E5FA8", "#F2C200")), .7)
        flimb(f"tk_stick{i}", Vector((.2, -.1, .9)), Vector((.5, -.5, .02)), .025, M_WOODK, k_); KIDS.append((k_, k_.location.copy(), TR.uniform(0, 6)))
    puck = fsphere("tk_puck", .08, R + Vector((0, 0, .12)), M_BLACKW, (1, 1, .4))
    ANIMS.append(("tomakomai", lambda t: ([setattr(k, "location", p0 + Vector((2.5 * math.sin(t * .9 + ph), 1.2 * math.cos(t * .7 + ph), 0))) for k, p0, ph in KIDS], setattr(puck, "location", R + Vector((6 * math.sin(t * 1.3), 2.5 * math.sin(t * 2.1), .12))))))
    for i in range(10): light(f"tk_rl{i}", R + Vector((-14 + i * 3.2, -8.2, 6)), 0, "#FFF2D8")      # 夜用（朝は消しておく）
    for sx in (-1, 1): cyl(f"tk_rlp{sx}", .12, 9, R + Vector((sx * 16, -8.5, 0)), M_POLE); bbox(f"tk_rlh{sx}", (1.6, .4, .8), R + Vector((sx * 16, -8.5, 9.2)), M_WHITE)
    # 工場と紅白の大煙突（奥）・白い煙
    F = O + Vector((-60, 260, 0))
    for j in range(8): bbox(f"tk_fac{j}", (TR.uniform(30, 60), TR.uniform(20, 40), TR.uniform(14, 30)), F + Vector((j * 45 - 120, TR.uniform(-20, 40), 10)), pmat("tk_facw", "#C9CCD0", .8, .15, 2, .1), r=.004)
    SMK = vol_mat("tk_smoke", "#F4F4F6", .012, 2.5)
    for j, (dx, hh) in enumerate(((0, 150), (60, 130), (130, 160))):
        c = F + Vector((dx, 30, 0))
        for k in range(10): cyl(f"tk_ch{j}_{k}", 4.2 - k * .12, hh / 10 + .01, c + Vector((0, 0, k * hh / 10)), pmat("tk_red", "#C8362E", .6, .1) if k % 2 else M_WHITE)
        for k in range(3): fsphere(f"tk_chl{j}{k}", .7, c + Vector((0, -3.6, hh * (k + 1) / 3.4)), glow("avred", "#FF2A2A", 12))
        plume(f"tk_pl{j}", "tomakomai", c + Vector((0, 0, hh + 6)), 120, 9, SMK, Vector((.9, .2, .25)), 9, 1.5)
    # 樽前山（頂上が平らな溶岩ドーム）と山なみ・雪
    MT = mtn_mat("tk_mtn", "#3A4A3A", "#7A746C", "#F6F8FC", 0, 900, 260)
    mountain("tk_tarumae", O + Vector((900, 7000, -5)), 3000, 1000, MT, .14, .1, (1.4, 1), 3.0)
    fsphere("tk_dome", 260, O + Vector((900, 7000, 905)), pmat("tk_domec", "#5E5854", .9, .3, 2, .6), (1.5, 1.1, .4))
    hills("tk_hill", O, 7, -6000, 5000, 7500, 9000, 1500, 2600, 300, 700, mtn_mat("tk_hillm", "#3E4E40", "#8A8C90", "#F2F4F8", 0, 600, 300))
    # 港のフェリー（右の奥）と、ホッキ貝の看板の食堂（左の手前）
    sea("tk_sea", O + Vector((300, 600, 0)), 600, 600, "#2A4A5E", -1.0)
    fe = bbox("tk_ferry", (160, 26, 20), O + Vector((260, 380, 8)), M_WHITE, r=.03)
    for k in range(4): bbox(f"tk_fw{k}", (150 - k * 12, 26.2, 1.6), O + Vector((260, 380, 10 + k * 4)), pmat("tk_fwin", "#2A3644", .1), r=.1)
    bbox("tk_fband", (160.2, 26.3, 3), O + Vector((260, 380, 1.5)), pmat("tk_fblue", "#2E5FA8", .4), r=.03); cyl("tk_ffun", 6, 16, O + Vector((230, 380, 26)), pmat("tk_red", "#C8362E", .6, .1))
    sh = O + Vector((-9, 9, 0)); house("tk_shop", sh, 8, 7, 4.4, math.radians(20), "#E4DDD0", "#6A5040", lit=.6)
    sign_board("tk_sign", sh + Vector((0, -4.3, 4.0)), 5, 1.1, "#F2E2C8", math.radians(8))
    fsphere("tk_hokki", .6, sh + Vector((2.0, -4.5, 4.0)), pmat("tk_shell", "#E8A070", .5, .2), (1, .3, .8))      # 貝の形（文字は出さない）
    plume("tk_steam", "tomakomai", sh + Vector((3, 2, 5)), 4, .5, vol_mat("tk_stm", "#FFFFFF", .3, 3), Vector((.3, 0, 0)), 5, .4)
    for i in range(4): tree(f"tk_tr{i}", O + Vector((-22 + i * 5, 30 + TR.uniform(-3, 3), 0)), 7, 2.6, pmat("tk_snowleaf", "#E8EEF2", .8, .2, 4, .4, dark="#7A8A80"), 8)
    for i in range(5): pole(f"tk_pole{i}", O + Vector((-3.4, 4 + i * 24, 0)))
    for i in range(4): wires(f"tk_w{i}", [O + Vector((-3.4 + d, 4 + i * 24, 7.9)) for d in (-.7, 0, .7)], [O + Vector((-3.4 + d, 4 + (i + 1) * 24, 7.9)) for d in (-.7, 0, .7)], .5)
    for i in range(8):      # 雪をかぶった家（屋根に雪）
        hp = O + Vector((TR.choice((-1, 1)) * TR.uniform(16, 40), 20 + i * 18, 0)); house(f"tk_h{i}", hp, 8, 8, 5.4, TR.uniform(-.3, .3), TR.choice(("#E4DDD0", "#C8D2D8", "#D8C8B0")), "#5A6068")
        bbox(f"tk_hs{i}", (9, 9, .35), hp + Vector((0, 0, 6.6)), SN, r=.3)
    vending("tk_vm", O + Vector((-4.6, 6, 0)), math.radians(-70))
    # 雪が降る・吐く息
    falling("tk_snowf", "tomakomai", O, 260, (.05, .05, .05), (-12, 12, -4, 26, 0, 14), pmat("tk_flake", "#FFFFFF", .5, 0, emit=.4), 1.0, .5)
    _face_lights("tk", O, P, "#FFF0E0", "#BFD8FF", .8)
    post(.5, 1.2, .004)
    TOWNS["tomakomai"] = dict(light="day", sun=(3.2, (62, 0, 40), "#FFF0DE"), stand=[P], face=0.0, members=["茅森早香"],
                              exposure=-.4, cams=_cams(O, P, O + Vector((0, 200, 60)), 28, Vector((0, .3, .02)), F + Vector((0, 30, 150)), .7, .9, 4.4))

# ---------------- 潟上市（東城りお）: 夏の夕方 ----------------
def town_katagami(O):
    """八郎潟の干拓地: 地平線まで真っすぐな田んぼと一本道・防風林（松の列）・八郎湖のしじみ漁の小舟・遠くに竿燈まつりの竿燈"""
    kit(); sky("sunset", 1.2, math.radians(200))
    P = O + Vector((0, 3, 0))
    bbox("kg_road", (4.2, 1400, .1), O + Vector((0, 690, .05)), G("kg_asph", "asphalt_02", .4, "#9A9488", "#7A7670"), r=.001)
    for sx in (-1, 1):
        flimb(f"kg_line{sx}", O + Vector((sx * 1.95, -10, .11)), O + Vector((sx * 1.95, 1400, .11)), .06, M_LINE)
        paddy(f"kg_pd{sx}", O, sx * 2.6 if sx > 0 else -900, 900 if sx > 0 else -2.6, -20, 1400, (60, 40), rice=True, n_rice=0)
    RICE = pmat("kg_rice", "#6E9A3A", .8, .35, 30, .8, dark="#3E6A22")
    for i in range(900):      # 手前の稲（株を1つずつ。奥はあぜの面）
        sx = TR.choice((-1, 1)); q = O + Vector((sx * TR.uniform(2.8, 26), TR.uniform(-6, 40), 0))
        for k in range(3): flimb(f"kg_rc{i}_{k}", q, q + Vector((TR.uniform(-.12, .12), TR.uniform(-.12, .12), TR.uniform(.6, .85))), .012, RICE)
    for sx in (-1, 1):      # 防風林（黒松の列。道の両わきに地平線まで）
        for i in range(60): pine(f"kg_pine{sx}{i}", O + Vector((sx * 70, 30 + i * 22, 0)), TR.uniform(9, 12))
    for i in range(16): pole(f"kg_pole{i}", O + Vector((2.8, 12 + i * 40, 0)), 9)
    for i in range(15): wires(f"kg_w{i}", [O + Vector((2.8 + dx, 12 + i * 40, 8.4)) for dx in (-.7, 0, .7)], [O + Vector((2.8 + dx, 12 + (i + 1) * 40, 8.4)) for dx in (-.7, 0, .7)], .5)
    # 八郎湖（右の奥）と小舟
    sea("kg_lake", O + Vector((520, 900, 0)), 700, 900, "#C88A6A", -.4, .3, 1)
    for i in range(4): boat(f"kg_boat{i}", O + Vector((260 + i * 50, 700 + i * 60, -.4)), TR.uniform(0, 6.28), 6, "#E8E2D2", "#F4F2EC", False)
    # 竿燈（遠くの土手に3本: 竹の竿に46の提灯・横に9段）
    for j in range(3):
        b = O + Vector((-40 + j * 30, 520, 0)); flimb(f"kg_kt{j}", b, b + Vector((0, 0, 12)), .1, pmat("kg_bamboo", "#C8B070", .5))
        for k in range(9):
            for q in range(5): chochin(f"kg_kc{j}{k}{q}", b + Vector((-2 + q, 0, 4 + k * .9)), "#FFB060", 8, .9)
    crowd("kg_crowd", O + Vector((-40, 514, 0)), 30, -10, 70, -4, 4, math.pi)
    # 手前: 赤とんぼ（飛ぶ）・農道の標識・用水路
    DR = []
    for i in range(14):
        d_ = bbox(f"kg_tombo{i}", (.08, .02, .02), O + Vector((TR.uniform(-4, 4), TR.uniform(0, 10), TR.uniform(1, 2.5))), pmat("kg_tb", "#D04020", .4), r=.3)
        for sy in (-1, 1): bbox(f"kg_tw{i}{sy}", (.03, .12, .005), Vector((0, sy * .07, 0)), pmat("kg_tbw", "#F0F0FF", .1), parent=d_, r=.1)
        DR.append((d_, d_.location.copy(), TR.uniform(0, 6)))
    ANIMS.append(("katagami", lambda t: [setattr(o, "location", p0 + Vector((math.sin(t * 1.5 + ph) * 1.2, math.cos(t * 1.1 + ph) * .8, .2 * math.sin(t * 4 + ph)))) for o, p0, ph in DR]))
    bbox("kg_canal", (1.2, 600, .3), O + Vector((-3.4, 290, -.1)), water("kg_cw", "#8A6A5A", .05, 3, .2), r=.001)
    cyl("kg_sgp", .05, 2.6, O + Vector((2.5, 8, 0)), M_METALK); sign_board("kg_sg", O + Vector((2.5, 8, 2.6)), .8, .8, "#2E5FA8")
    _face_lights("kg", O, P, "#FFD0A0", "#FFB070", .9)
    post(.6, 1.0, .004, .6)
    TOWNS["katagami"] = dict(light="dusk", sun=(3.5, (84, 0, 200), "#FFB070"), stand=[P], face=0.0, members=["東城りお"],
                             cams=_cams(O, P, O + Vector((0, 400, 6)), 28, Vector((0, .4, 0)), None, 1.5, .9, 6.0))

# ---------------- 仙台市（佐々木寿人）: 冬の夜・光のページェント ----------------
def town_sendai(O):
    """定禅寺通りのケヤキ並木に何十万の電球（オレンジの光の木のトンネル）。中央の遊歩道・彫刻・ベンチ・雪・歩く人・牛たん屋の煙"""
    kit(); sky("night", .25)
    P = O + Vector((0, 3, 0))
    bbox("sd_walk", (10, 260, .2), O + Vector((0, 120, -.1)), G("sd_pave", "rectangular_paving", .5, "#8A8680", "#6E6A66", wet=1.0), r=.001)
    for sx in (-1, 1): bbox(f"sd_road{sx}", (16, 260, .2), O + Vector((sx * 13, 120, -.12)), G("sd_asph", "asphalt_02", .4, None, "#3A3C40", wet=1.4), r=.001)
    BULB = glow("sd_bulb", "#FFB35A", 14); TR_K = pmat("sd_trunk", "#2A2422", .9, .3, 8, .5)
    def keyaki(nm, p, h=16.0):
        top = p + Vector((0, 0, h * .3)); flimb(nm + "t", p, top, .35, TR_K)
        for j in range(7):
            a = j * .9 + TR.uniform(-.3, .3); e = top + Vector((math.cos(a) * h * .35, math.sin(a) * h * .3, h * TR.uniform(.45, .7)))
            flimb(f"{nm}b{j}", top, e, .16, TR_K)
            for q in range(3):
                a2 = a + TR.uniform(-.8, .8); e2 = e + Vector((math.cos(a2) * h * .18, math.sin(a2) * h * .18, h * TR.uniform(.05, .18))); flimb(f"{nm}c{j}{q}", e, e2, .06, TR_K)
                for k in range(16):      # 枝にそって電球
                    u = TR.uniform(0, 1); c = (top.lerp(e, u) if k < 6 else e.lerp(e2, u)) + Vector((TR.uniform(-.5, .5), TR.uniform(-.5, .5), TR.uniform(-.5, .5)))
                    fsphere(f"{nm}l{j}{q}{k}", .07, c, BULB)
    for sx in (-1, 1):
        for i in range(18): keyaki(f"sd_k{sx}{i}", O + Vector((sx * (5.6 + TR.uniform(-.3, .3)), -4 + i * 12, 0)), TR.uniform(15, 18))
    for i in range(14): light(f"sd_tl{i}", O + Vector((0, i * 16, 9)), 2200, "#FFA850", 6)      # 電球の光が路面と人を照らす
    for i in range(10):      # ベンチ・彫刻
        y = 8 + i * 22; bbox(f"sd_bench{i}", (2.0, .5, .08), O + Vector((-3.6, y, .45)), M_WOODK, r=.2); [bbox(f"sd_bl{i}{sx}", (.08, .5, .45), O + Vector((-3.6 + sx * .8, y, .22)), M_METALK, r=.2) for sx in (-1, 1)]
        if i % 3 == 1: bbox(f"sd_stb{i}", (1, 1, 1.2), O + Vector((3.4, y, .6)), M_STONE, r=.1); fsphere(f"sd_st{i}", .6, O + Vector((3.4, y, 1.9)), pmat("sd_bronze", "#5A6E5A", .4, .3, metal=.6), (.6, .6, 1.4))
    for i in range(16):      # 車（ライトの流れ）
        car(f"sd_car{i}", O + Vector((TR.choice((-11, -15, 11, 15)), TR.uniform(0, 240), 0)), math.pi / 2 if i % 2 else -math.pi / 2)
    WALK = []
    for i in range(24):
        m_ = person_mob(f"sd_mob{i}", O + Vector((TR.uniform(-3, 3), TR.uniform(8, 120), 0)), 0 if i % 2 else math.pi, TR.choice(("#3A3A4A", "#7A2E2E", "#E8E2D0", "#2E4A6A")))
        WALK.append((m_, m_.location.copy(), 1 if i % 2 else -1))
    ANIMS.append(("sendai", lambda t: [setattr(o.location, "y", p0.y + d * .9 * t) for o, p0, d in WALK]))
    for j in range(20): building(f"sd_bd{j}", O + Vector((TR.choice((-1, 1)) * TR.uniform(28, 40), j * 14, 0)), 12, 12, TR.uniform(18, 45), "#6E747C", lit=.3)
    plume("sd_gyutan", "sendai", O + Vector((24, 30, 6)), 6, .8, vol_mat("sd_smk", "#C8C0B8", .12, 2), Vector((.2, 0, 0)), 6, .5)
    falling("sd_snow", "sendai", O, 320, (.04, .04, .04), (-8, 8, -3, 30, 0, 14), pmat("sd_flake", "#FFFFFF", .5, 0, emit=1.2), .8, .5)
    fog("sd_fog", O + Vector((0, 120, 6)), (60, 260, 16), .006, "#FFCF98")
    _face_lights("sd", O, P, "#FFC890", "#FFB060", 1.0)
    post(1.0, .8, .006, .4)
    TOWNS["sendai"] = dict(light="night", stand=[P], face=0.0, members=["佐々木寿人"],
                           cams=_cams(O, P, O + Vector((0, 120, 5)), 24, Vector((0, .45, 0)), None, 1.45, .7, 6.2))

# ---------------- 常総市（鈴木たろう）: 秋の昼 ----------------
def town_joso(O):
    """鬼怒川の広い土手・1両の気動車が渡る鉄橋・遠くに筑波山（二つの峰）。刈り入れ後の田んぼとはざかけ・水海道の古い商家"""
    kit(); sky("autumn", 1.0, math.radians(120))
    P = O + Vector((0, 1, 0)); GR = G("js_grass", "leafy_grass", .3, "#B8A870", "#8A9A5A")
    terrain("js_dote", O + Vector((0, 0, 0)), 260, 30, GR, lambda x, y: 3.5 * max(0, 1 - abs(y) / 15) ** .6 - 3.5 + .1 * fbm(x * .2, y * .2), 80)      # 土手（上を歩く）
    bbox("js_path", (260, 3, .1), O + Vector((0, 0, .02)), G("js_gravel", "gravel", .4, "#B8AE9A", "#A89E8A"), r=.001)
    terrain("js_kasen", O + Vector((0, 110, -3.5)), 600, 190, GR, None, 60, .3)
    bbox("js_river", (600, 60, .2), O + Vector((0, 120, -3.6)), water("js_w", "#5A7A82", .05, 1.5, .3), r=0)
    # 鉄橋（トラス）と気動車（1両・白に青と赤の帯）
    BR = pmat("js_br", "#7A8288", .5, .1, metal=.5); y0 = 92
    for i in range(10):
        x = -150 + i * 30; cyl(f"js_pier{i}", 1.6, 10, O + Vector((x, y0, -3.6)), M_CONC)
    for sy in (-2.2, 2.2):
        flimb(f"js_tb{sy}", O + Vector((-150, y0 + sy, 6.4)), O + Vector((150, y0 + sy, 6.4)), .3, BR); flimb(f"js_tt{sy}", O + Vector((-150, y0 + sy, 12)), O + Vector((150, y0 + sy, 12)), .3, BR)
        for i in range(21): flimb(f"js_td{sy}{i}", O + Vector((-150 + i * 15, y0 + sy, 6.4)), O + Vector((-150 + (i + .5) * 15, y0 + sy, 12)), .2, BR); flimb(f"js_te{sy}{i}", O + Vector((-150 + (i + .5) * 15, y0 + sy, 12)), O + Vector((-150 + (i + 1) * 15, y0 + sy, 6.4)), .2, BR)
    track("js_trk", O + Vector((-150, y0, 6.0)), O + Vector((150, y0, 6.0)), 1.067, False)
    DC = train("js_dc", O + Vector((-60, y0, 6.4)), 0, 1, "#F2F2EE", "#2E5FA8", "#C8362E", 20, 2.9, 3.6)
    ANIMS.append(("joso", lambda t, r=DC, x0=O.x - 60: setattr(r.location, "x", x0 + 9 * t)))
    # 筑波山（男体山と女体山の2つの峰）
    mountain("js_tsukuba", O + Vector((-300, 5200, -5)), 1600, 877, mtn_mat("js_tm", "#4A5E3E", "#6E6A5A", None, 0, 800), .12, 0, (1.4, 1), 7, 110, [(-.08, 0, .97, .5), (.08, 0, 1.0, .5), (0, 0, .7, 1.2)])
    hills("js_h", O, 6, -3000, 3000, 4500, 6000, 800, 1400, 100, 260, mtn_mat("js_hm", "#5A6A54", "#7A7A70", None, 0, 300))
    # 土手の手前（土手の下）: 刈り入れ後の田んぼ・はざかけ・古い商家
    paddy("js_pd", O, -120, 120, -120, -18, (24, 16), rice=True, gold=True)
    HZ = pmat("js_haza", "#C8A048", .9, .3, 20, .6)
    for j in range(5):
        a = O + Vector((-40 + j * 18, -30 - j * 6, 0)); b = a + Vector((12, 0, 0))
        for q in range(5): flimb(f"js_hp{j}{q}", a.lerp(b, q / 4), a.lerp(b, q / 4) + Vector((0, 0, 2.2)), .05, M_WOODK)
        bbox(f"js_hz{j}", (12, .5, 1.1), a + Vector((6, 0, 1.6)), HZ, r=.3)
    for i in range(6): house(f"js_sh{i}", O + Vector((-110 + i * 14, -60, 0)), 10, 9, 6.2, 0, "#E6E0D0" if i % 2 else "#3A3430", "#3E4248")
    for i in range(10): fsphere(f"js_susuki{i}", .6, O + Vector((TR.uniform(-12, 12), TR.uniform(4, 10), -1.0)), pmat("js_ss", "#E8DCC0", .9, .2, 30, .5), (.6, .6, 1.6))
    _face_lights("js", O, P)
    post(.4, 1.3, .004, .2)
    TOWNS["joso"] = dict(light="day", sun=(3.6, (52, 0, 120), "#FFE8C8"), stand=[P], face=0.0, members=["鈴木たろう"],
                         cams=_cams(O, P, O + Vector((-40, 100, 10)), 24, Vector((.1, .3, 0)), O + Vector((-300, 5200, 870)), .9, 1.8, 6.0))

# ---------------- 日立市（阿久津翔太）: 春の朝 ----------------
def town_hitachi(O):
    """海の上に建つようなガラス張りの駅舎（海が見える）と太平洋。かみね公園の桜（花びらが舞う）・工場の町と細い大煙突"""
    kit(); sky("morning", 1.0, math.radians(270))
    P = O + Vector((0, 3, 0))
    # ガラスの箱（床・細い柱・大きなガラス）。選手はガラスの前に立つ
    bbox("ht_floor", (24, 14, .3), O + Vector((0, 4, -.15)), G("ht_wood", "wood_floor", .5, None, "#9A7A5A"), r=.002)
    GL = pmat("ht_glass", "#E8F2F8", .02, .02)
    bs = GL.node_tree.nodes["Principled BSDF"]; bs.inputs["Transmission Weight"].default_value = .96; bs.inputs["IOR"].default_value = 1.45
    bbox("ht_gfront", (24, .06, 7), O + Vector((0, 10.8, 3.5)), GL, r=.002)
    for sx in (-1, 1): bbox(f"ht_gside{sx}", (.06, 14, 7), O + Vector((sx * 12, 4, 3.5)), GL, r=.002)
    MF = pmat("ht_frame", "#E8ECEF", .3, .02, metal=.6)
    for i in range(9): bbox(f"ht_mul{i}", (.08, .12, 7), O + Vector((-12 + i * 3, 10.8, 3.5)), MF, r=.2)
    bbox("ht_roof", (25, 15, .4), O + Vector((0, 4, 7.2)), M_WHITE, r=.01); bbox("ht_rail", (24, .1, .06), O + Vector((0, 10.6, 1.05)), MF, r=.3)
    for i in range(4): bbox(f"ht_bench{i}", (2, .5, .45), O + Vector((-8 + i * 5, 9.4, .22)), M_WOODK, r=.1)
    # 海（太平洋・朝日）と岩・波
    sea("ht_sea", O + Vector((0, 600, 0)), 3000, 1180, "#3A6A8A", -12, .5, .8)
    for i in range(14): fsphere(f"ht_rock{i}", TR.uniform(2, 5), O + Vector((TR.uniform(-60, 60), TR.uniform(30, 70), -12)), M_STONE, (1.3, 1, .6))
    WV = []
    for i in range(8):
        w_ = bbox(f"ht_wave{i}", (80, .8, .2), O + Vector((0, 40 + i * 9, -11.9)), pmat("ht_foam", "#F4F8FA", .5), r=.3); WV.append((w_, w_.location.copy(), i))
    ANIMS.append(("hitachi", lambda t: [setattr(o.location, "y", p0.y - (t * 3 + k * 9) % 70 + 20) for o, p0, k in WV]))
    bbox("ht_cliff", (300, 40, 14), O + Vector((0, 22, -17)), mtn_mat("ht_cl", "#6E6A5E", "#8A8270", None, -14, 0), r=.01)
    sun_ = fsphere("ht_sun", 30, O + Vector((-400, 2400, 160)), glow("ht_sunm", "#FFE6B0", 30))
    # 左右: 桜の木（かみね公園の山）と、工場の町・細い大煙突（陸側）
    SK = pmat("sakura", "#F6C6D4", .7, .2, 8, .4, dark="#E8A2B8")
    for i in range(10): sakura(f"ht_sk{i}", O + Vector((-34 + TR.uniform(-6, 6), -4 + i * 5, 0)), TR.uniform(6, 8), 5.5, SK)
    for i in range(6): sakura(f"ht_skr{i}", O + Vector((30 + TR.uniform(-4, 4), -6 + i * 6, 0)), TR.uniform(6, 8), 5.5, SK)
    cyl("ht_ohkemuri", 2.4, 156, O + Vector((-160, -200, 0)), pmat("ht_chm", "#D8D4CC", .7, .1))
    for j in range(10): bbox(f"ht_fac{j}", (TR.uniform(20, 40), 20, TR.uniform(10, 20)), O + Vector((-260 + j * 30, -160, 5)), pmat("ht_facw", "#B8BCC0", .8), r=.004)
    falling("ht_petal", "hitachi", O, 160, (.05, .04, .005), (-14, 14, -4, 12, 0, 8), pmat("ht_pt", "#FFD8E4", .6, .1), .6, 1.2, True)
    for i in range(3):
        g_ = bbox(f"ht_gull{i}", (.6, .1, .05), O + Vector((-10 + i * 8, 30, 6 + i)), M_WHITE, r=.3)
        ANIMS.append(("hitachi", lambda t, o=g_, p0=g_.location.copy(), i=i: setattr(o, "location", p0 + Vector((math.sin(t * .6 + i) * 6, math.cos(t * .5 + i) * 3, .5 * math.sin(t * 2 + i))))))
    _face_lights("ht", O, P, "#FFF0E0", "#FFE0B0", .8)
    post(.6, 1.1, .004, .2)
    TOWNS["hitachi"] = dict(light="day", sun=(3.0, (75, 0, 200), "#FFE8C8"), stand=[P], face=0.0, members=["阿久津翔太"],
                            cams=_cams(O, P, O + Vector((0, 200, -4)), 24, Vector((0, .3, 0)), None, 1.4, 1.0, 5.6))

# ---------------- 取手市（高宮まり）: 春の昼 ----------------
def town_toride(O):
    """利根川の大きな河川敷と、電車が渡る長い鉄橋。菜の花の土手・河川敷の野球・遠くの駅前の建物"""
    kit(); sky("day", 1.0, math.radians(160))
    P = O + Vector((0, 3, 0)); GR = G("tr_grass", "leafy_grass", .3, None, "#6E9A4A")
    terrain("tr_dote", O + Vector((0, 10, 0)), 300, 80, GR, lambda x, y: -4 * max(0, min(1, (y + 6) / 14)) + .1 * fbm(x * .2, y * .2), 90)      # 土手の斜面（下へ）
    bbox("tr_top", (300, 4, .1), O + Vector((0, -4, .02)), G("tr_asph", "asphalt_02", .4, None, "#6A6A6E"), r=.001)
    terrain("tr_kasen", O + Vector((0, 160, -4.1)), 800, 220, GR, None, 60, .2)
    bbox("tr_river", (900, 90, .2), O + Vector((0, 230, -4.3)), water("tr_w", "#5A7A8A", .05, 1.3, .3), r=0)
    NANA = pmat("tr_nana", "#F2D82A", .7, .3, 40, .6, dark="#C8A818"); NL = pmat("tr_nleaf", "#5E8A3A", .8)
    for i in range(700):
        x = TR.uniform(-40, 40); y = TR.uniform(2, 18); z = -4 * max(0, min(1, (y - 4) / 14))
        if abs(x) < 1.5 and y < 5: continue
        q = O + Vector((x, y, z)); flimb(f"tr_ns{i}", q, q + Vector((0, 0, .6)), .015, NL); fsphere(f"tr_nf{i}", .14, q + Vector((0, 0, .65)), NANA, (1, 1, .8))
    # 鉄橋（長いトラス・常磐線の電車＝銀に緑と青の帯）
    BR = pmat("tr_br", "#5E6870", .5, .1, metal=.5); y0 = 210
    for i in range(16): cyl(f"tr_pier{i}", 2, 12, O + Vector((-240 + i * 32, y0, -4.3)), M_CONC)
    for sy in (-3, 3):
        for zz in (7.4, 14): flimb(f"tr_tc{sy}{zz}", O + Vector((-240, y0 + sy, zz)), O + Vector((240, y0 + sy, zz)), .35, BR)
        for i in range(30): flimb(f"tr_td{sy}{i}", O + Vector((-240 + i * 16, y0 + sy, 7.4)), O + Vector((-240 + (i + 1) * 16, y0 + sy, 14)), .22, BR)
    T1 = train("tr_t1", O + Vector((-140, y0 - 1.3, 7.6)), 0, 6, "#D9DCDF", "#2E8A4A", "#2E5FA8", 20, 2.9, 3.7)
    T2 = train("tr_t2", O + Vector((160, y0 + 1.3, 7.6)), math.pi, 5, "#D9DCDF", "#2E5FA8", None, 20, 2.9, 3.7)
    ANIMS.append(("toride", lambda t, a=T1, b=T2, x1=O.x - 140, x2=O.x + 160: (setattr(a.location, "x", x1 + 14 * t), setattr(b.location, "x", x2 - 12 * t))))
    # 河川敷の野球場（フェンス・ベンチ・選手）
    D = O + Vector((70, 120, -4.1)); bbox("tr_diamond", (40, 40, .05), D, pmat("tr_dirt", "#B8946A", .95, .2, 10, .2), (0, 0, math.radians(45)), r=.001)
    fence("tr_bf", D + Vector((-30, 30, 0)), D + Vector((30, 30, 0)), 4, pmat("tr_net", "#6E7478", .5), 3)
    crowd("tr_play", D, 9, -15, 15, -15, 15, 0, ("#F4F4F4",), (.9, 1.0))
    # 遠くの駅前（ビル）
    for j in range(24): building(f"tr_bd{j}", O + Vector((-400 + j * 34, 420 + TR.uniform(0, 80), -4)), 20, 16, TR.uniform(12, 40), TR.choice(("#C8C4BC", "#A8B0B8", "#E0DCD2")), 0)
    for i in range(4): flags(f"tr_koi{i}", O + Vector((-30 + i * 2, 20, -4)), O + Vector((-30 + i * 2, 20, -4)), 1, ["#2E5FA8", "#C8362E", "#F2F2F2"][i % 3:], .9)
    _face_lights("tr", O, P)
    post(.4, 1.3, .004, .1)
    TOWNS["toride"] = dict(light="day", sun=(3.8, (48, 0, 160), "#FFF6E8"), stand=[P], face=0.0, members=["高宮まり"],
                           cams=_cams(O, P, O + Vector((20, 210, 10)), 24, Vector((0, .3, .05)), O + Vector((0, 210, 14)), .7, 1.3, 6.5))

# ---------------- 所沢市（浅見真紀）: 初夏の昼 ----------------
def town_tokorozawa(O):
    """航空公園の双発のプロペラ旅客機・狭山茶の茶畑（かまぼこの列）・遠くにドーム球場の屋根・飛行機雲"""
    kit(); sky("clear", 1.0, math.radians(80))
    P = O + Vector((0, 3, 0))
    terrain("tz_g", O + Vector((0, 60, 0)), 300, 200, G("tz_soil", "farm_soil", .3, "#8A6E54", "#7A5E44"), None, 80, .15)
    TEA = pmat("tz_tea", "#3E7A2E", .7, .35, 6, .8, dark="#2A5A1E")
    for i in range(16):      # 茶畑の列（かまぼこの形）。カメラから奥へのびる
        x = -22 + i * 1.8 + (2.2 if i >= 12 else 0)
        if -1.5 < x < 1.8: continue
        bbox(f"tz_row{i}", (1.45, 80, 1.3), O + Vector((x, 44, .45)), TEA, r=.45)
    for i in range(30): tree(f"tz_tr{i}", O + Vector((TR.uniform(-80, 80), TR.uniform(90, 140), 0)), TR.uniform(8, 14), 4, n=8)
    for i in range(4): cyl(f"tz_fan{i}", .08, 7, O + Vector((-8 + i * 6, 30, 0)), M_POLE); bbox(f"tz_fanb{i}", (.9, .2, .9), O + Vector((-8 + i * 6, 30, 7.2)), M_WHITE, r=.4)      # 霜よけの扇風機
    # 双発のプロペラ旅客機（台の上に展示）
    A = O + Vector((24, 70, 2.5)); r = jet("tz_ys", A, (0, 0, math.radians(-150)), 1.0, "#F2F2EE", "#C8CDD2", "#C8362E")
    for o in [c for c in r.children if c.name.startswith("tz_yse")]: o.hide_render = True
    PR = []
    for sy in (-1, 1):
        n_ = Vector((6.5, sy * 6.0, -.6)); flimb(f"tz_ysn{sy}", n_ - Vector((4, 0, 0)), n_ + Vector((2.4, 0, 0)), 1.0, pmat("tz_nac", "#D9DCDF", .3, metal=.4), r)
        hub = bpy.data.objects.new(f"tz_prop{sy}", None); add(hub); hub.parent = r; hub.location = n_ + Vector((2.6, 0, 0))
        for k in range(4): bbox(f"tz_bl{sy}{k}", (.1, .3, 3.0), Vector((0, 0, 1.5)), M_BLACKW, (math.radians(k * 90), 0, 0), parent=hub, r=.3)
        PR.append(hub)
    ANIMS.append(("tokorozawa", lambda t: [setattr(h, "rotation_euler", (t * .8, 0, 0)) for h in PR]))
    for sx in (-6, 6): bbox(f"tz_stand{sx}", (1.2, 1.2, 2.6), A + Vector((sx * .6, sx * .3, -2.4)), M_CONC, r=.05)
    bbox("tz_plaza", (40, 30, .1), A + Vector((0, 0, -2.5)), G("tz_pave", "rectangular_paving", .5, None, "#B8B0A4"), r=.001)
    crowd("tz_crowd", A + Vector((0, 0, -2.5)), 8, -14, 14, -12, 10, math.pi * .7)
    # ドーム球場の屋根（遠く・白い膜）と飛行機雲
    fsphere("tz_dome", 120, O + Vector((-500, 1400, -60)), pmat("tz_domem", "#F4F4F2", .4, .05), (1.2, 1, .38))
    CT = bbox("tz_contrail", (900, 2.0, 2.0), O + Vector((0, 2600, 620)), pmat("tz_ct", "#FFFFFF", .5, 0, emit=.8), (0, 0, math.radians(20)), r=.4)
    ANIMS.append(("tokorozawa", lambda t, o=CT: setattr(o, "scale", (900 + 60 * t, 2.0, 2.0))))
    falling("tz_cho", "tokorozawa", O, 6, (.12, .02, .08), (-6, 6, 2, 14, .5, 2.5), pmat("tz_butterfly", "#F4E8A0", .5), .05, 1.5, True)
    _face_lights("tz", O, P)
    post(.4, 1.3, .004, .1)
    TOWNS["tokorozawa"] = dict(light="day", sun=(4.0, (40, 0, 80), "#FFF8EE"), stand=[P], face=0.0, members=["浅見真紀"],
                               cams=_cams(O, P, O + Vector((10, 60, 3)), 24, Vector((.05, .35, 0)), A + Vector((0, 0, 4)), 1.5, 1.6, 6.5))

# ---------------- さいたま市（渡辺太）: 秋の朝 ----------------
def town_saitama(O):
    """大宮の氷川神社の長い参道とケヤキ並木・朱の大鳥居・落ち葉。盆栽村の盆栽の棚・鉄道の町の線路と車両"""
    kit(); sky("morning", 1.0, math.radians(110))
    P = O + Vector((0, 3, 0))
    bbox("sa_sando", (9, 400, .2), O + Vector((0, 190, -.1)), G("sa_grav", "gravel_floor", .5, "#C8BEA8", "#B8AE98"), r=.001)
    for sx in (-1, 1): bbox(f"sa_side{sx}", (40, 400, .2), O + Vector((sx * 24.5, 190, -.12)), G("sa_leaves", "dry_decay_leaves", .3, None, "#8A6A3A"), r=.001)
    torii("sa_torii", O + Vector((0, 42, 0)), 16, "#C8362E")
    torii("sa_torii2", O + Vector((0, 220, 0)), 11, "#C8362E")
    KY = [pmat("sa_k" + c, c, .8, .35, 4, .5) for c in ("#C87A2A", "#D89A3A", "#A85A2A", "#8A9A3A")]
    for sx in (-1, 1):
        for i in range(26): tree(f"sa_ky{sx}{i}", O + Vector((sx * (6.5 + TR.uniform(0, 1.5)), -6 + i * 14, 0)), TR.uniform(15, 19), 7, TR.choice(KY), 12)
        for i in range(20): bbox(f"sa_tor{sx}{i}", (.5, .5, 1.6), O + Vector((sx * 4.9, 6 + i * 14, .8)), M_STONE, r=.12); bbox(f"sa_torl{sx}{i}", (.75, .75, .55), O + Vector((sx * 4.9, 6 + i * 14, 1.9)), glow("sa_tl", "#FFE2B0", .8), r=.1)
    temple("sa_shaden", O + Vector((0, 380, 0)), 22, 14, 7, 0, "#C8362E", "#3E4A42", red=True)
    # 盆栽の棚（手前の左）
    for i in range(3):
        y = 8 + i * 1.4; bbox(f"sa_shelf{i}", (5, .6, .08), O + Vector((-9, y, .9 + i * .25)), M_WOODK, r=.2)
        for q in range(4):
            b = O + Vector((-10.8 + q * 1.2, y, .95 + i * .25)); bbox(f"sa_pot{i}{q}", (.5, .35, .2), b + Vector((0, 0, .1)), pmat("sa_pot", "#5A4A3E", .5), r=.2)
            flimb(f"sa_bt{i}{q}", b + Vector((0, 0, .2)), b + Vector((.15, 0, .55)), .04, M_TRUNK); fsphere(f"sa_bl{i}{q}", .25, b + Vector((.15, 0, .65)), TR.choice(KY[:2] + [M_LEAF]), (1.3, 1, .6))
    # 鉄道（右の奥を横切る高架）
    bbox("sa_via", (600, 10, 1.4), O + Vector((0, 160, 9)), M_CONC, r=.01)
    for i in range(12): bbox(f"sa_viap{i}", (2, 6, 9), O + Vector((-300 + i * 55, 160, 4.5)), M_CONC, r=.02)
    TT = train("sa_train", O + Vector((-160, 158, 9.9)), 0, 6, "#E8E8E8", "#2E8A4A", None)
    ANIMS.append(("saitama", lambda t, r=TT, x0=O.x - 160: setattr(r.location, "x", x0 + 12 * t)))
    falling("sa_leaf", "saitama", O, 180, (.1, .07, .005), (-9, 9, -3, 26, 0, 12), KY[0], .7, 1.2, True)
    crowd("sa_mob", O, 10, -3, 3, 12, 60, 0)
    _face_lights("sa", O, P)
    post(.4, 1.2, .004, .4)
    TOWNS["saitama"] = dict(light="day", sun=(3.4, (64, 0, 110), "#FFE6C4"), stand=[P], face=0.0, members=["渡辺太"],
                            cams=_cams(O, P, O + Vector((0, 60, 8)), 26, Vector((0, .35, 0)), O + Vector((0, 42, 16)), 1.2, .8, 6.0))

# ---------------- 埼玉県（中田花奈）: 夏祭りの夕方・川越 ----------------
def town_kawagoe(O):
    """川越の時の鐘（木の鐘つき堂）と蔵造りの町並み（黒い土蔵・観音びらき・のれん）・風鈴・祭りの山車"""
    kit(); sky("dusk", 1.0, math.radians(250))
    P = O + Vector((0, 3, 0))
    bbox("kw_road", (10, 200, .2), O + Vector((0, 90, -.1)), G("kw_asph", "asphalt_02", .4, "#8A8680", "#6A6660", wet=.4), r=.001)
    KURA = pmat("kw_kura", "#1C1A18", .35, .12, 8, .2)
    for sx in (-1, 1):
        for i in range(10):
            p = O + Vector((sx * 10, 6 + i * 11, 0)); w = 10.6; h = TR.uniform(8, 10)
            bbox(f"kw_k{sx}{i}", (8, w, h), p + Vector((0, 0, h / 2)), KURA, r=.01)
            rf = prism(f"kw_rf{sx}{i}", (9.4, w + .6, 3.2), p + Vector((0, 0, h)), kawara("kw_kawara", "#262A2E", .22)); rf.rotation_euler = (0, 0, 0)
            bbox(f"kw_mune{sx}{i}", (1.4, w + .8, 1.4), p + Vector((0, 0, h + 3.3)), KURA, r=.1)      # 厚い棟（箱棟）
            for sy in (-1, 1): fsphere(f"kw_oni{sx}{i}{sy}", .7, p + Vector((0, sy * (w / 2 + .3), h + 3.6)), KURA, (.6, .6, 1.2))
            bbox(f"kw_mise{sx}{i}", (.3, w - 1, 3.2), p + Vector((-sx * 4.1, 0, 1.6)), glow("kw_shop", "#FFC890", 2.0), r=.02)
            bbox(f"kw_noren{sx}{i}", (.05, w - 1.6, 1.0), p + Vector((-sx * 4.35, 0, 2.8)), pmat("kw_nr" + str(i % 3), ("#2E3E6E", "#8A2E2E", "#E8E0D0")[i % 3], .8), r=.02)
            bbox(f"kw_hisashi{sx}{i}", (1.8, w, .3), p + Vector((-sx * 4.6, 0, 3.6)), kawara("kw_kawara", "#262A2E", .22), (0, sx * math.radians(18), 0), r=.02)
            for q in range(2): bbox(f"kw_mado{sx}{i}{q}", (.4, 1.6, 1.4), p + Vector((-sx * 4.05, -2.4 + q * 4.8, h - 2.2)), pmat("kw_madow", "#E8E2D4", .7), r=.05)
            chochin(f"kw_cl{sx}{i}", p + Vector((-sx * 5.0, 0, 3.0)), "#FF7040", 5, .7)
    # 時の鐘（約16m・3層の木の塔・瓦の屋根）
    B = O + Vector((-14, 70, 0)); W = pmat("kw_bw", "#5A3E2A", .8, .25, 8, .4)
    for k in range(3):
        s = 5 - k * 1.1; z = k * 5
        for sx in (-1, 1):
            for sy in (-1, 1): flimb(f"kw_bp{k}{sx}{sy}", B + Vector((sx * s / 2, sy * s / 2, z)), B + Vector((sx * s * .45, sy * s * .45, z + 5)), .22, W)
        hiproof(f"kw_br{k}", s + 2, s + 2, 1.2, B + Vector((0, 0, z + 5)), kawara("kw_kawara", "#262A2E", .22), 0, .2)
    fsphere("kw_bell", 1.1, B + Vector((0, 0, 12.5)), pmat("kw_bronze", "#5A5038", .4, .2, metal=.7), (1, 1, 1.3))
    flimb("kw_bpole", B + Vector((0, 0, 14.5)), B + Vector((0, 0, 17.5)), .1, W)
    # 祭りの山車（人形・提灯・ゆれる）
    D = bpy.data.objects.new("kw_dashi", None); add(D); D.location = O + Vector((1.5, 54, 0))
    bbox("kw_dsb", (4, 5, 2), Vector((0, 0, 1.6)), pmat("kw_lacq", "#2A1A14", .3), parent=D, r=.04)
    for sx in (-1.6, 1.6):
        for sy in (-1.8, 1.8): fsphere(f"kw_dw{sx}{sy}", .7, Vector((sx, sy, .7)), pmat("kw_wheel", "#5A3E2A", .7), (.3, 1, 1), D)
    bbox("kw_dsm", (3, 3.6, 3), Vector((0, 0, 4.1)), pmat("kw_maku", "#B8302A", .8), parent=D, r=.04)
    bbox("kw_dst", (2.2, 2.6, 2.4), Vector((0, 0, 6.8)), pmat("kw_gold", "#C8A040", .4, .2, metal=.6), parent=D, r=.04)
    person_mob("kw_ningyo", Vector((0, 0, 8.0)), 0, "#E8D8A0", 1.2).parent = D
    for i in range(10): fsphere(f"kw_dc{i}", .16, Vector((math.cos(i * .63) * 2.2, math.sin(i * .63) * 2.4, 5.7)), glow("chFFB060", "#FFB060", 6), (1, 1, 1.25), D)
    ANIMS.append(("kawagoe", lambda t, d=D, y0=O.y + 54: (setattr(d.location, "y", y0 - .7 * t), setattr(d, "rotation_euler", (0, math.radians(1.5 * math.sin(t * 3)), 0)))))
    crowd("kw_crowd", O, 40, -4, 4, 14, 90, 0, ("#2E3E6E", "#E8E0D0", "#B8486A", "#E8B0C0", "#3E6A5A"))      # ゆかたの人
    # 風鈴（手前・ゆれる）と、かき氷ののぼり
    FU = []
    for i in range(12):
        f_ = bpy.data.objects.new(f"kw_fu{i}", None); add(f_); f_.location = O + Vector((-4.2 + i * .25, 7.8, 3.4))
        fsphere(f"kw_fug{i}", .09, Vector((0, 0, 0)), pmat("kw_fglass", "#B8E8FF", .05, .1), (1, 1, .9), f_); bbox(f"kw_fut{i}", (.05, .01, .3), Vector((0, 0, -.3)), pmat("kw_tanzaku" + str(i % 3), ("#F2E2A0", "#FFB0C0", "#A0D8F0")[i % 3], .8), parent=f_, r=.1)
        FU.append((f_, i))
    ANIMS.append(("kawagoe", lambda t: [setattr(o, "rotation_euler", (math.radians(12 * math.sin(t * 3 + i)), 0, 0)) for o, i in FU]))
    flags("kw_nobori", O + Vector((4.5, 6, 0)), O + Vector((4.5, 12, 0)), 3, ["#F2F2F2", "#2E6FB7"])
    _face_lights("kw", O, P, "#FFD8B0", "#FFB070", 1.0)
    post(.8, .9, .005, .5)
    TOWNS["kawagoe"] = dict(light="dusk", sun=(2.5, (80, 0, 250), "#FFA868"), stand=[P], face=0.0, members=["中田花奈"],
                            cams=_cams(O, P, O + Vector((-6, 70, 9)), 26, Vector((0, .35, .02)), B + Vector((0, 0, 17)), 1.3, 1.0, 6.0))

# ---------------- 松戸市（醍醐大）: 夏の夕方 ----------------
def town_matsudo(O):
    """江戸川と矢切の渡しの小舟（船頭がこぐ）・梨棚の梨畑（袋をかけた梨）・土手の草"""
    kit(); sky("sunset", 1.0, math.radians(230))
    P = O + Vector((0, 3, 0)); GR = G("md_grass", "leafy_grass", .3, "#9AA060", "#7A9A4A")
    terrain("md_g", O + Vector((0, -10, 0)), 240, 40, GR, None, 60, .15)
    bbox("md_pier", (3, 10, .2), O + Vector((0, 10, -.3)), G("md_plank", "brown_planks_05", .5, None, "#7A5A3E"), r=.01)      # 船着き場（板）
    for sx in (-1.4, 1.4):
        for q in range(4): cyl(f"md_pp{sx}{q}", .12, 2.4, O + Vector((sx, 6.5 + q * 2.6, -2.4)), M_WOODK)
    bbox("md_river", (900, 160, .2), O + Vector((0, 92, -1.3)), water("md_w", "#C8906A", .04, .9, .3), r=0)
    terrain("md_far", O + Vector((0, 230, -1)), 900, 120, GR, None, 60, .3)
    for i in range(30): tree(f"md_ftr{i}", O + Vector((TR.uniform(-300, 300), TR.uniform(185, 230), 0)), TR.uniform(8, 13), 5, n=8)
    # 渡し舟（船頭が竿・客2人）
    SB = bpy.data.objects.new("md_boat", None); add(SB); SB.location = O + Vector((-10, 40, -1.15))
    WD = pmat("md_bw", "#8A6A48", .6, .3, 10, .3)
    bbox("md_bh", (8, 1.7, .5), Vector((0, 0, 0)), WD, parent=SB, r=.3); fsphere("md_bbow", .9, Vector((4.0, 0, .15)), WD, (1.2, .95, .35), SB)
    for q in range(2): person_mob(f"md_bp{q}", Vector((-1 + q * 1.6, 0, -.1)), math.pi / 2, None, .62).parent = SB
    g_ = person_mob("md_sendo", Vector((-3.0, 0, .2)), 0, "#2E3A4A", 1.0); g_.parent = SB
    fsphere("md_kasa", .55, Vector((-3.0, 0, 1.9)), pmat("md_kasam", "#C9A86A", .8, .2), (1, 1, .28), SB)
    flimb("md_sao", Vector((-3.3, .2, .8)), Vector((-5.0, .6, -2.2)), .035, pmat("md_saom", "#C8B48A", .6), SB)
    ANIMS.append(("matsudo", lambda t, r=SB, x0=O.x - 10: (setattr(r.location, "x", x0 + 1.2 * t), setattr(r, "rotation_euler", (math.radians(1.5 * math.sin(t * 1.7)), 0, 0)))))
    # 梨畑（左手前: 低い棚・白い袋の梨）
    NET = pmat("md_net", "#6E7478", .5)
    for i in range(8):
        for j in range(6): cyl(f"md_np{i}{j}", .05, 1.9, O + Vector((-30 + i * 3, -10 + j * 3, 0)), M_WOODK)
    bbox("md_tana", (24, 16, .05), O + Vector((-19.5, -2.5, 1.9)), pmat("md_tl", "#4E7A3A", .8, .35, 6, .5), r=.01)
    for k in range(120): bbox(f"md_pear{k}", (.14, .14, .18), O + Vector((TR.uniform(-31, -9), TR.uniform(-10, 5), 1.7)), pmat("md_bag", "#F2EEDC", .8), r=.3)
    for i in range(10): fsphere(f"md_kusa{i}", .8, O + Vector((TR.uniform(4, 14), TR.uniform(2, 8), 0)), M_LEAF2, (1.5, 1, .7))
    cyl("md_signp", .06, 2.2, O + Vector((1.6, 6, 0)), M_WOODK); sign_board("md_sign", O + Vector((1.6, 6, 2.2)), 1.2, .7, "#F4ECDC")
    _face_lights("md", O, P, "#FFD0A0", "#FFB070")
    post(.7, 1.0, .004, .6)
    TOWNS["matsudo"] = dict(light="dusk", sun=(3.2, (84, 0, 230), "#FFA060"), stand=[P], face=0.0, members=["醍醐大"],
                            cams=_cams(O, P, O + Vector((-4, 60, 0)), 26, Vector((.1, .3, 0)), SB.location + Vector((0, 0, 1.0)), 1.4, 1.2, 6.0))

# ---------------- 勝浦市（瀬戸熊直樹）: 朝 ----------------
def town_katsuura(O):
    """朝市の屋台（干物・野菜・魚）の通りから、漁港のカツオ漁船と、海の中に立つ海中展望塔（橋でつながる）。カモメ"""
    kit(); sky("morning", 1.0, math.radians(300))
    P = O + Vector((0, 3, 0))
    bbox("ku_road", (12, 60, .2), O + Vector((0, 20, -.1)), G("ku_asph", "asphalt_02", .4, None, "#6A6A6E", wet=.6), r=.001)
    TENT = [pmat("ku_tent" + c, c, .8, .1) for c in ("#2E5FA8", "#F2F2F2", "#C8362E", "#3E8A4A")]
    for sx in (-1, 1):
        for i in range(6):
            p = O + Vector((sx * 4.6, 6 + i * 4.2, 0)); T_ = TR.choice(TENT)
            for q in ((-1.6, -1.4), (1.6, -1.4), (-1.6, 1.4), (1.6, 1.4)): cyl(f"ku_tp{sx}{i}{q}", .04, 2.4, p + Vector((q[0] * .6, q[1], 0)), M_METALK)
            bbox(f"ku_tent{sx}{i}", (2.4, 3.4, .1), p + Vector((0, 0, 2.5)), T_, (0, sx * math.radians(10), 0), r=.05)
            bbox(f"ku_tbl{sx}{i}", (1.6, 3.0, .8), p + Vector((-sx * .2, 0, .4)), M_WOODK, r=.05)
            for q in range(8):
                kind = (i + q) % 3; c = p + Vector((-sx * .2 + TR.uniform(-.5, .5), TR.uniform(-1.3, 1.3), .85))
                if kind == 0: fsphere(f"ku_fish{sx}{i}{q}", .1, c, pmat("ku_fishm", "#B8C0C8", .3, .2, metal=.4), (2.4, .6, .4))
                elif kind == 1: fsphere(f"ku_veg{sx}{i}{q}", .1, c, pmat("ku_veg" + str(q % 3), ("#C8362E", "#E8A030", "#5E8A3A")[q % 3], .6), (1, 1, 1))
                else: bbox(f"ku_himono{sx}{i}{q}", (.3, .14, .02), c, pmat("ku_himonom", "#C8985A", .6), r=.4)
            person_mob(f"ku_seller{sx}{i}", p + Vector((sx * 1.0, 0, 0)), -sx * math.pi / 2, TR.choice(("#3A3A4A", "#E8E2D0", "#7A2E2E")))
    crowd("ku_crowd", O, 14, -2.5, 2.5, 10, 30, 0)
    # 漁港（岸壁・カツオ漁船）と海・海中展望塔
    bbox("ku_quay", (200, 30, 2), O + Vector((0, 46, -1)), M_CONC, r=.01)
    sea("ku_sea", O + Vector((0, 600, 0)), 2000, 1100, "#2E6A8A", -1.6, .45, 1)
    for i in range(6): boat(f"ku_boat{i}", O + Vector((-50 + i * 18, 70, -1.6)), math.radians(90 + TR.uniform(-8, 8)), 22, "#F2F2EE", "#F4F4F2", True, 6)
    TW = O + Vector((80, 300, -1.6))
    cyl("ku_tower", 4, 24, TW, pmat("ku_tw", "#EDEAE2", .6)); fsphere("ku_twtop", 5.5, TW + Vector((0, 0, 24)), pmat("ku_tw", "#EDEAE2", .6), (1, 1, .45))
    bbox("ku_bridge", (3, 200, 1.2), TW + Vector((0, -100, 4)), M_CONC, r=.01)
    for k in range(20): cyl(f"ku_brp{k}", .6, 4, TW + Vector((0, -200 + k * 10, -1)), M_CONC)
    for i in range(14): fsphere(f"ku_rock{i}", TR.uniform(3, 7), O + Vector((TR.uniform(-200, 200), TR.uniform(200, 400), -2)), M_STONE, (1.3, 1, .6))
    mountain("ku_cape", O + Vector((-320, 520, -2)), 200, 70, mtn_mat("ku_cm", "#3E5E34", "#6E6A5E", None, 0, 70), .25, 0, (1.4, 1))
    GL = []
    for i in range(9):
        g = bpy.data.objects.new(f"ku_gull{i}", None); add(g); g.location = O + Vector((TR.uniform(-20, 20), TR.uniform(25, 70), TR.uniform(8, 18)))
        fsphere(f"ku_gb{i}", .2, Vector((0, 0, 0)), M_WHITE, (2, 1, .8), g)
        for sy in (-1, 1): bbox(f"ku_gw{i}{sy}", (.3, .9, .03), Vector((0, sy * .5, 0)), M_WHITE, parent=g, r=.3)
        GL.append((g, g.location.copy(), TR.uniform(0, 6)))
    ANIMS.append(("katsuura", lambda t: [setattr(g, "location", p0 + Vector((math.sin(t * .5 + ph) * 10, math.cos(t * .4 + ph) * 6, math.sin(t * 1.1 + ph)))) for g, p0, ph in GL]))
    _face_lights("ku", O, P)
    post(.5, 1.2, .004, .2)
    TOWNS["katsuura"] = dict(light="day", sun=(3.4, (70, 0, 300), "#FFF0DA"), stand=[P], face=0.0, members=["瀬戸熊直樹"],
                             cams=_cams(O, P, O + Vector((20, 120, 6)), 24, Vector((0, .35, 0)), TW + Vector((0, 0, 27)), 1.4, 1.0, 5.6))

TOWN_FUNCS.update({"tomakomai": town_tomakomai, "katagami": town_katagami, "sendai": town_sendai, "joso": town_joso, "hitachi": town_hitachi,
                   "toride": town_toride, "tokorozawa": town_tokorozawa, "saitama": town_saitama, "kawagoe": town_kawagoe, "matsudo": town_matsudo,
                   "katsuura": town_katsuura})

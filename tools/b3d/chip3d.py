# -*- coding: utf-8 -*-
"""「チップありの麻雀」（2027-01-01 に全部作り直した。台本は daihon.py の chip・事実の元は docs/video-ideas.md）。scene.py --scene chip
店・全自動卓・人は hataraku3d.py（＝雀荘の動画の店）を読んで、主役の卓の4人と、チップ・牌だけを足す。動きとカメラは chip_v.py
席（動画のはじめから終わりまで同じ）: 手前 0＝もも（見る人の目線の時は写さない）・右 1＝たくみ・向かい 2＝れん・左 3＝ひなた
**チップの大きさは CR・CH の1つだけ**（どの場面でも変えない。小さく見える時は、カメラを寄せる）。**チップは、かならずだれかの前の山から、重ねたまま、手で押して渡す**（空から降らせない・急に出さない）
山がくずれる動きは、Blender の剛体の計算（下の SIMS_・結果は PH_CACHE に残す。同じ計算なら、いつも同じ動き）
  scene.py --scene chip --frames "op@.1,yaku@.8" … 静止画（場面@割合）／ --kuri <フォルダ> … 組んだまま、くり返し描く（kurikaeshi.py）
"""
import time, traceback
_q = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hataraku3d.py"), encoding="utf-8").read(); _e = "if arg(\"--timeline\", \"\"):"; assert _q.count(_e) == 1; exec(compile(_q[:_q.index(_e)], "hataraku3d.py", "exec"))
from kurikaeshi import kuri, kiroku, MARK
_KURI0 = kiroku(); _BF0 = before; _KURI_ON = False
# ===== B（ここから下は、何度も読み直せる） =====
from kurikaeshi import wasureru
wasureru(globals())      # 読み直した時: 消した材質・形を、名前の控えから外す
CR, CH = .0245, .0044      # チップの半径・厚み。本物は直径 39mm・牌の高さは 28mm＝約1.4倍。この動画の牌は高さ 35mm（TL）なので、直径 49mm。**場面ごとに変えない**
CHIPS, CI, S_ON = [], [0], {}; Q1 = Quaternion((1, 0, 0, 0)); Z3 = V3((0, 0, 1))
def chip_mesh(name, c1, c2="#FBF6EA"):
    """丸いチップ: ふちに白いしま8本・表に細い輪（硬貨や札に見せない）。角は丸い"""
    m1, m2 = pmat("ch_" + name, c1, .34, .03), pmat("ch_w", c2, .4, .02); n = 48; top = [(.0, CH), (.10, CH), (.13, CH), (.24, CH), (.42, CH), (.52, CH), (.575, CH - .0003), (.655, CH - .0003), (.72, CH), (1 - .05, CH), (1, CH - .0009)]; P_ = [(CR * r, z) for r, z in top]; P_ += [(CR * r, CH - z) for r, z in reversed(top)]; V, F, M = [], [], []
    for r, z in P_:
        for a in range(n): t = math.tau * a / n; V.append((r * math.cos(t), r * math.sin(t), z - CH / 2))
    L = len(top)
    for j in range(len(P_) - 1):
        for a in range(n):
            b = (a + 1) % n; F.append((j * n + a, (j + 1) * n + a, (j + 1) * n + b, j * n + b)); q = min(j, 2 * L - 2 - j); s = (a % 6) in (0, 1); M.append(1 if (s and q >= 8) or q in (0, 6) else 0)
    me = bpy.data.meshes.new("chip_" + name); me.from_pydata(V, [], F); [me.materials.append(x) for x in (m1, m2)]; [setattr(p, "material_index", k) for p, k in zip(me.polygons, M)]; [setattr(p, "use_smooth", abs(p.normal.z) < .9) for p in me.polygons]; me.validate(); me.update(); return me
CM = chip_mesh("aka", "#D8382E")      # 緑のマットの上で、いちばん目立つ赤
T0_ = TOP + .0012; at2 = lambda x, y, z=0.0: V3((x, y, T0_ + z)); SEKI = lambda s, x, y, z=0.0: Rz(s) @ V3((x, y, 0)) + V3((0, 0, T0_ + z))      # SEKI＝席 s から見た場所（y は手前がマイナス）
def chip(p, q=None):
    """チップを1枚置く（毎コマ、使う数だけ取り出す）。p＝真ん中の場所"""
    i = CI[0]; CI[0] += 1
    if i >= len(CHIPS): o = bpy.data.objects.new(f"chip{i:03d}", CM); o.rotation_mode = "QUATERNION"; add(o); CHIPS.append(o)
    o = CHIPS[i]; o.hide_render = False; o.location = V3(p); o.rotation_quaternion = q or Q1; return o
def jit(seed, i): r = random.Random(seed * 977 + i * 13 + 5); return r.uniform(-.0008, .0008), r.uniform(-.0008, .0008), r.uniform(0, 6)
def tower(p, n, seed=0, i0=0):
    """チップの柱（p＝いちばん下の、面の上の場所）。i0＝下から何枚目からか"""
    for i in range(i0, i0 + n): x, y, a = jit(seed, i); chip(V3(p) + V3((x, y, CH * (i - i0 + .5) + .00005 * i)), Quaternion(Z3, a))
# ---- 卓: 緑のマット。真ん中の台は、どの場面でも布にする（チップをすべらせて渡すため） ----
MIDORI = pmat("ch_midori", "#1E7B4B", .95, .05, 60, .12)
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith(("tfe", "tfc", "tmid", "trf", "lidfM")):
        for q in o.material_slots:
            if q.material is None or q.material.name.startswith(("tb_felt", "ch_")): q.link = "OBJECT"; q.material = MIDORI
LIDS = [o for o in bpy.data.objects["lidM"].children_recursive]; DAI = bbox("ch_dai", (.738, .738, .002), V3((0, 0, TOP + .0002)), MIDORI, r=.02)
def sprop(keys, f):
    a = set(bpy.data.objects); f(); L = [o for o in bpy.data.objects if o not in a]
    for k in keys.split(","): S_ON.setdefault(k, []).extend(L)
# ---- 牌・リーチ棒・点棒の箱 ----
def hai(key, code, p, rot=(0, 0, 0), bk=BK_A): o = bpy.data.objects.new("cr_" + key, deck_mesh(code, bk)); add(o); o.location = V3(p); o.rotation_euler = rot; return o
def neru(key, codes, C, s=0, yoko=(), gap_=.0014, agari=False):
    """表向きに寝かせた牌の列（席 s から読める向き）。yoko＝横向きの番号・agari＝最後の1枚（アガリ牌）を少しはなす"""
    L = []; w = [(TL if i in yoko else TW) + gap_ for i in range(len(codes))]; x = -sum(w) / 2
    for i, c in enumerate(codes): L.append(hai(f"{key}{i}", c, V3(C) + V3(Rz(s) @ V3((x + w[i] / 2 + (.010 if agari and i == len(codes) - 1 else 0), -(TL - TW) / 2 if i in yoko else 0, 0))) + V3((0, 0, TT / 2)), (0, 0, s * math.pi / 2 + (math.pi / 2 if i in yoko else 0)))); x += w[i]
    return L
def tateru(key, codes, C, s=0):
    """手牌を立てて並べる（席 s の人に表を向ける。ほかの人からは背中だけ）"""
    w = TW + .0014; return [hai(f"{key}{i}", c, V3(C) + V3(Rz(s) @ V3(((i - (len(codes) - 1) / 2) * w, 0, 0))) + V3((0, 0, TL / 2)), (math.pi / 2, 0, s * math.pi / 2), BK_B) for i, c in enumerate(codes)]
def bou(key, C, a=0.0, c="#F2F2EE", dots=((0, .0032, "#D0342C"),)):
    e = bpy.data.objects.new("rb_" + key, None); add(e); e.location = V3(C) + V3((0, 0, .0044)); e.rotation_euler = (0, 0, a); bbox("rb1" + key, (.112, .0125, .0088), V3((0, 0, 0)), pmat("ch_b" + c, c, .34, .02), (0, 0, 0), e, r=.3)
    for x, r, q in dots: cyl_p("rb2" + key, r, .0092, V3((x, 0, 0)), pmat("ch_d" + q, q, .5, .02), e)
    return e
def hako(key, p, ten, rz=0.0, k=1.0):
    """点棒の箱。ten＝その人の点数（本数は tenbo.py）"""
    n5 = tenbo.kazu(ten); e = bpy.data.objects.new("hk_" + key, None); add(e); e.location = V3(p); e.scale = (k,) * 3; e.rotation_euler = (0, 0, rz); d = pmat("hk_d", "#EFE8DA", .45, .03); i_ = pmat("hk_i", "#23282D", .5, .03); bbox("hk0" + key, (.172, .128, .006), V3((0, 0, .003)), i_, (0, 0, 0), e, r=.2)
    for sx in (-1, 1): bbox(f"hka{key}{sx}", (.006, .128, .022), V3((sx * .083, 0, .011)), d, (0, 0, 0), e, r=.2); bbox(f"hkb{key}{sx}", (.172, .006, .022), V3((0, sx * .061, .011)), d, (0, 0, 0), e, r=.2)
    for q in (-1, 0, 1): bbox(f"hkc{key}{q}", (.003, .120, .016), V3((q * .041, 0, .009)), d, (0, 0, 0), e, r=.2)
    for i5, ((v, _, c), n) in enumerate(zip(TENBO, n5)):
        q, j0 = TSLOT[i5][0], n5[0] if i5 == 1 else 0
        for j in range(j0, j0 + n): bbox(f"hkd{key}{q}{j}", (.0085, .108, .0070), V3((-.0615 + q * .041 + (j % 3 - 1) * .0105, 0, .0098 + .0074 * (j // 3))), pmat("ch_b" + c, c, .34, .02), (0, 0, 0), e, r=.3); cyl_p(f"hke{key}{q}{j}", .0022, .0074, V3((-.0615 + q * .041 + (j % 3 - 1) * .0105, 0, .0100 + .0074 * (j // 3))), pmat("ch_dw", "#FFFFFF" if v != 100 else "#3A3F42", .4, .02), e)
# アガリの形（どちらも14枚）: 裏ドラの例＝八索が3枚（裏の表示牌が七索）。赤牌は入れない（入れると、チップの枚数が変わる）／役満＝大三元
TE_A = ["m2", "m3", "m4", "p5", "p6", "p7", "s8", "s8", "s8", "s3", "s4", "s5", "z2", "z2"]; TE_Y = ["z5"] * 3 + ["z6"] * 3 + ["z7"] * 3 + ["m2", "m3", "m4", "p9", "p9"]; HY = -.305; URA_Y = -.232
sprop("op,nani", lambda: neru("n", TE_A, at2(0, HY), 0, agari=True)); sprop("op,nani", lambda: (hai("d0", "m9", at2(-.018, URA_Y, TT / 2)), hai("d1", "s7", at2(.0125, URA_Y, TT / 2), (0, 0, 0), BK_B)))
sprop("nani", lambda: hako("a", at2(.235, -.215), 25000))
I_Y = (.110, .044, -.022, -.104); IX, ICX = -.072, .086      # 「もらえる時」の4つ: 左に物・右にチップ（上から 一発・裏ドラ・赤牌・役満）
sprop("itsu", lambda: (bou("i0", at2(IX, I_Y[0])), hai("i1a", "s7", at2(IX - .034, I_Y[1], TT / 2)), hai("i1b", "s8", at2(IX + .034, I_Y[1], TT / 2)), hai("i2", "p5r", at2(IX, I_Y[2], TT / 2)), [hai(f"i3{j}", c, at2(IX + (j - 1) * (TW + .002), I_Y[3], TT / 2)) for j, c in enumerate(("z5", "z6", "z7"))], bbox("iya", (.014, .005, .003), at2(IX, I_Y[1], .002), pmat("ch_w", "#FBF6EA", .4, .02), r=.2)))
sprop("riichi", lambda: (tateru("r", ["m3", "m4", "m5", "p2", "p3", "p4", "s6", "s7", "s8", "s2", "s2", "p6", "p7"], SEKI(1, -.01, -.300), 1), bou("r", SEKI(1, 0, -.20), math.pi / 2), [hai(f"rk{j}", c, SEKI(1, -.055 + j * (TW + .002), -.118, TT / 2), (0, 0, math.pi / 2)) for j, c in enumerate(("z1", "m9", "z4"))], hai("rk3", "s1", SEKI(1, -.055 + 3 * (TW + .002) + .005, -.1225, TT / 2), (0, 0, math.pi))))
sprop("yaku", lambda: neru("y", TE_Y, SEKI(2, 0, -.345), 2))
sprop("naki", lambda: neru("f", ["m5", "m5r", "m5"], at2(0, .045), 0, (0,)))
def kami():
    """ルールの紙（白い紙に、4行）"""
    bbox("km0", (.250, .290, .0016), at2(0, KY, .0008), pmat("km_p", "#E9E3D0", .9, .02), r=.1); k_ = pmat("km_k", "#0A1A1E", .9, .0); r_2 = pmat("km_r", "#B3121F", .9, .0); text3d("km1", "チップの決まり", at2(0, KY + .100, .0023), .058, k_, (0, 0, 0), .0006)
    for j, (a, b) in enumerate(KIMARI): y = KY + .050 - .050 * j; text3d(f"km2{j}", a, at2(-.114, y + .001, .0023), .066, k_, (0, 0, 0), .0006, "LEFT"); text3d(f"km3{j}", b, at2(.056, y + .001, .0023), .066, r_2, (0, 0, 0), .0006, "CENTER"); bbox(f"km4{j}", (.226, .0012, .0006), at2(0, y - .0195, .0018), pmat("km_l", "#B9C4C6", .8, .02), r=.1)
    text3d("km5", "役満のツモは、5枚ずつ", at2(0, KY - .1315, .0023), .046, k_, (0, 0, 0), .0006, "CENTER")
KY = -.005; KIMARI = (("一発", "1枚"), ("裏ドラ", "1つ1枚"), ("赤牌", "1つ1枚"), ("役満", "ロン10枚"))
sprop("kime", kami)
# ---- 人 ----
for _o in PEOPLE["c1"]["root"].children_recursive:      # もも: もも色の服（白っぽい服は、明るい店の光で肌の色に見える）
    if _o.type == "MESH":
        for _i, _m in enumerate(_o.data.materials):
            _k = _o.get(f"momo{_i}") or ("uni" if _m and _m.name.startswith("uni") else "eri" if _m and _m.name.startswith("collar") else "")      # 読み直しで前の色が消えても、場所を覚えておく
            if _k: _o[f"momo{_i}"] = _k; _o.data.materials[_i] = pmat("momo_fuku", "#E8687E", .75, .02) if _k == "uni" else pmat("momo_eri", "#FFF4EE", .7, .02)
MOMO, TAKU, REN, HINA = "c1", "c2", "c0", "c3"; ZA = (MOMO, TAKU, REN, HINA); YOTSU = ZA; ALLT = [o for o in (*SETA, *SETB) if o.type == "MESH"]; YOSE = .105      # YOSE＝体を卓へ寄せる（短い腕が、自分の前のチップに届くように）
def suwaru_(faces, inai=(), yose=YOSE, turns=(0, 0, 0, 0)):
    """4人が、いつもの席に着く。faces＝席0〜3の顔。inai＝出さない席"""
    away("c17", "c18")
    for s, (nm, f) in enumerate(zip(ZA, faces)):
        if s in inai: away(nm); continue
        sit_as(nm, f"c{s}", f, None, turns[s]); PEOPLE[nm]["root"].location += Rz(s) @ V3((0, yose, 0))
def te(s, r=None, l=None):
    """席 s の人の手を、世界の場所へ。届かない分は、手前で止まる。首の向きは残す"""
    q = PEOPLE[ZA[s]]; h = q["body"]["head"]; z = h.rotation_euler[2]; iv = (Matrix.Translation(q["root"].location) @ q["root"].rotation_euler.to_matrix().to_4x4() @ Matrix.Diagonal((*q["root"].scale, 1))).inverted(); pose_body(q["body"], iv @ V3(r) if r is not None else V3(q["body"]["R"]["rest"]), iv @ V3(l) if l is not None else None); h.rotation_euler[2] = z
HD = lambda n: PEOPLE[n]["body"]["head"]
# ---- チップの山がくずれる計算（剛体） ----
SK, SFPS = 50.0, 60      # 計算の中の大きさ（小さい物は、計算があばれるため 50倍で）・1秒のコマ
def _osu(a, b, t0, v, n, seed, z0=0.0, tower_=None, tl=.30):
    """n枚を重ねたまま a から b へ押す。b で手をはなす（その時の速さ v）。tower_＝はじめに乗っている柱のてっぺん（そこから a へ、弧をえがいて下ろす。tl秒）。返すのは [(場所の関数, はなす秒), …]"""
    a, b = V3(a), V3(b); L = (b - a).length; T = 2 * L / v; o = []
    for i in range(n):
        x, y, rz = jit(seed, i); z = CH * (i + .5) + .00005 * i
        def path(t, x=x, y=y, z=z, rz=rz):
            if t < t0:
                if not tower_ or t <= t0 - tl: c = V3(tower_ or a)
                else: k = ease((t - t0 + tl) / tl); c = V3(tower_).lerp(a, k) + V3((0, 0, .022 * math.sin(math.pi * k)))
            else: u = min(1, (t - t0) / T); c = a + (b - a) * u * u + (b - a) / L * v * max(0, t - t0 - T)
            return V3((c.x + x, c.y + y, c.z + z)), Quaternion(Z3, rz)
        o.append((path, t0 + T))
    return o
W_ = lambda s, x, y, z=0.0: Rz(s) @ V3((x, y, 0)) + V3((0, 0, z)); YAMA_X, YAMA_Y = .135, -.300      # 山の計算の中では、面が z=0。YAMA＝自分のチップの柱（自分の右手の前）
OSU_X, OSU_Y = .055, -.300      # 渡す束を、いったん下ろす所
def spec_op():      # 3人から3枚ずつ。手もとでぶつかる
    t = 2.02; c = []
    for s, e, dt, v in ((2, (0.016, .012), .0, 1.44), (3, (-.002, 0.03), 0.1, 1.46), (1, (.006, 0.034), 0.17, 1.42)): A = W_(s, OSU_X, OSU_Y); d = V3((*e, 0)) - V3((0, .118, 0)) - A; c += _osu(A, A + d.normalized() * .105, t + dt, v, 3, 10 + s, tower_=W_(s, YAMA_X, YAMA_Y, CH * 17 + .0009), tl=.30)
    hako_ = [(0, HY, TT / 2, 14 * (TW + .0014) + .012, TL, TT, 0), (-.003, URA_Y, TT / 2, .060, TL, TT, 0)] + [(*W_(s, YAMA_X, YAMA_Y, .040)[:3], .05, .05, .08, 0) for s in range(4)]
    return dict(chips=c, box=hako_, mat=0.58, mu=.34, dur=4.6)
def spec_yaku():      # 5枚ずつが着く → れんが1本に積む → 15枚の柱がゆれて、くずれる
    C = W_(2, 0, YK_Y); o = []; n0 = 0
    for q, (s, t0, off, t1) in enumerate(((1, .30, 1, None), (3, .36, -1, 1.02), (0, .42, 0, 1.34))):
        A = W_(s, OSU_X, OSU_Y); E_ = C + (V3((0, 0, 0)) if q == 0 else W_(2, -.066 if q == 1 else .066, .004)); T = .62
        for i in range(5):
            x, y, rz = jit(20 + q, i); z = CH * (i + .5) + .00005 * i; lv = (q * 5 + i) / 14
            def path(t, A=A, E_=E_, T=T, t0=t0, t1=t1, x=x, y=y, z=z, rz=rz, q=q, i=i, lv=lv, top=W_(s, YAMA_X, YAMA_Y, CH * 15 + .0009)):
                if t < t0: k = ease((t - t0 + .28) / .28); c = top.lerp(A, k) + V3((0, 0, .022 * math.sin(math.pi * k)))
                else: k = min(1, (t - t0) / T); k = k * k * (3 - 2 * k) if k < .5 else 1 - .5 * (2 - 2 * k) ** 2.2; c = A.lerp(E_, k)
                if t1 and t > t1: k = ease((t - t1) / .28); c = E_.lerp(C + V3((0, 0, (CH + .00005) * 5 * q)), k) + V3((0, 0, .052 * math.sin(math.pi * k) * (1 - .3 * k)))
                yr = max(0, t - 1.62); g = lv ** 1.6; c = c + V3((g * .008 * math.sin(yr * 17) * min(1, yr * 5) + (.026 * math.sin(lv * 7.5) + .016 * math.sin((q * 5 + i) * 2.2)) * min(1.2, yr / .48) ** 3, .020 * math.sin((q * 5 + i) * 1.7 + 1) * min(1.2, yr / .48) ** 3 - g * (.004 * math.sin(yr * 11) * min(1, yr * 4) + .046 * min(1.2, yr / .48) ** 3), 0))      # ゆれて、こちらへかたむく
                return V3((c.x + x, c.y + y, c.z + z)), Quaternion(Z3, rz)
            o.append((path, YK_T))
    return dict(chips=o, box=[(*W_(2, 0, -.345, TT / 2)[:3], 14 * (TW + .0014), TL, TT, 0)] + [(*W_(s, YAMA_X, YAMA_Y, .035)[:3], .05, .05, .07, 0) for s in range(4)], mat=.50, mu=.34, dur=3.6)
YK_Y, YK_T = -.262, 2.10
def spec_lasu():      # 34枚（12＋12＋10）。10枚の柱が、かたむいてくずれる
    o = []
    for j, ((x, y), n) in enumerate(zip(LASU_XY, (12, 12, 10))):
        for i in range(n):
            a, b, rz = jit(30 + j, i); z = CH * (i + .5) + .00005 * i; lv = i / (n - 1)
            def path(t, x=x, y=y, a=a, b=b, rz=rz, z=z, lv=lv, j=j, i=i): r = max(0, t - LASU_T - .09 * j + .55); c = W_(2, x, y); g = lv ** 1.5; f = min(1.2, r / .55) ** 3; c = c + Rz(2) @ V3((g * .006 * math.sin(r * 19 + j) * min(1, r * 5) + ((-.030, .006, .034)[j] * g + .010 * math.sin(lv * 6 + 2 * j) + .008 * math.sin(i * 2.3 + j)) * f, ((.040, .056, .044)[j] * g + .012 * math.sin(i * 1.9 + 2 * j)) * f, 0)); return V3((c.x + a, c.y + b, z)), Quaternion(Z3, rz)
            o.append((path, LASU_T + .09 * j))
    return dict(chips=o, box=[], mat=.50, mu=.36, dur=3.6)
LASU_XY, LASU_T = ((-.088, -.272), (.000, -.262), (.088, -.272)), 2.05
def _butsuri(sp):
    """剛体の計算。返すのは 場所[コマ,個,3]・向き[コマ,個,4]（m。面が z=0）。1秒ほど"""
    sc0 = bpy.context.scene; s_ = bpy.data.scenes.new("rb"); N = int(sp["dur"] * SFPS) + 2; mk = []
    with bpy.context.temp_override(scene=s_, view_layer=s_.view_layers[0]):
        s_.render.fps = SFPS; s_.frame_start = 1; s_.frame_end = N; s_.gravity = (0, 0, -9.81 * SK); bpy.ops.rigidbody.world_add(); w_ = s_.rigidbody_world; w_.substeps_per_frame = 40; w_.solver_iterations = 60; w_.point_cache.frame_start = 1; w_.point_cache.frame_end = N; col = bpy.data.collections.new("rb"); w_.collection = col
        def rb(o, typ, shape, fr):
            s_.collection.objects.link(o); mk.append(o)
            with bpy.context.temp_override(scene=s_, view_layer=s_.view_layers[0], object=o, active_object=o, selected_objects=[o]): bpy.ops.rigidbody.object_add(type=typ)
            b = o.rigid_body; b.collision_shape = shape; b.friction = fr; b.restitution = .04; b.mass = 1; b.use_margin = True; b.collision_margin = .003; b.linear_damping = .02; b.angular_damping = .10; return b
        def hako_(c, z, a, fr): me = bpy.data.meshes.new("rbb"); q = [(x * z[0] / 2 * SK, y * z[1] / 2 * SK, h * z[2] / 2 * SK) for h in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; me.from_pydata(q, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); o = bpy.data.objects.new("rbb", me); o.location = V3(c) * SK; o.rotation_euler[2] = a; rb(o, "PASSIVE", "BOX", fr)
        hako_((0, 0, -.05), (.76, .76, .1), 0, sp["mat"])
        [hako_((a * .374, c * .374, .004), (.008, .76, .012) if a else (.76, .008, .012), 0, .4) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))]      # マットのふち
        for b in sp["box"]: hako_(b[:3], b[3:6], b[6], .35)
        n = 40; cm = bpy.data.meshes.new("rbc"); cm.from_pydata([(CR * SK * math.cos(math.tau * a / n), CR * SK * math.sin(math.tau * a / n), h * CH / 2 * SK) for h in (-1, 1) for a in range(n)], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(a, (a + 1) % n, n + (a + 1) % n, n + a) for a in range(n)]); L = []
        for path, tr in sp["chips"]:
            o = bpy.data.objects.new("rbc", cm); o.rotation_mode = "QUATERNION"; b = rb(o, "ACTIVE", "CYLINDER", sp["mu"]); L.append(o); fr = int(tr * SFPS) + 1 if tr else 0
            for f in range(1, max(1, fr + 1) + 1): p, q = path((f - 1) / SFPS); o.location = p * SK; o.rotation_quaternion = q; (o.keyframe_insert("location", frame=f), o.keyframe_insert("rotation_quaternion", frame=f)) if tr else None
            if tr: b.kinematic = True; o.keyframe_insert("rigid_body.kinematic", frame=fr); b.kinematic = False; o.keyframe_insert("rigid_body.kinematic", frame=fr + 1)
        P, Q = [], []
        for f in range(1, N + 1): s_.frame_set(f); dg = s_.view_layers[0].depsgraph; mw = [o.evaluated_get(dg).matrix_world for o in L]; P.append([tuple(x.translation / SK) for x in mw]); Q.append([tuple(x.to_quaternion()) for x in mw])
        bpy.ops.rigidbody.world_remove()
    bpy.data.scenes.remove(s_); [bpy.data.objects.remove(o) for o in mk]; bpy.data.collections.remove(col); return np.array(P, np.float32), np.array(Q, np.float32)
def sim_get(nm):
    import hashlib
    sp = globals()["spec_" + nm](); T = np.linspace(0, sp["dur"], 60); key_ = hashlib.sha1(repr([[[round(v, 5) for v in p(t)[0]] for t in T] + [tr] for p, tr in sp["chips"]] + [sp["box"], sp["mat"], sp["mu"], sp["dur"], CR, CH]).encode()).hexdigest()[:12]; fp = os.path.join(os.environ.get("PH_CACHE") or OUT, f"chipsim_{nm}_{key_}.npz")
    if not os.path.exists(fp):
        P, Q = _butsuri(sp); np.savez(fp + f".{os.getpid()}.npz", P=P, Q=Q); os.replace(fp + f".{os.getpid()}.npz", fp); up = np.array([abs((Quaternion(x) @ Z3).z) for x in Q[-1]]); print("山の計算", nm, "枚数", len(up), "平ら", int((up > .9976).sum()), "最大の傾き", round(float(np.degrees(np.arccos(up.min()))), 1), "終わりの動き", round(float(np.abs(P[-1] - P[-7]).max() * 1000), 2), "mm 範囲", P[-1][:, :2].min(0).round(2), P[-1][:, :2].max(0).round(2), "低い所", round(float(P[:, :, 2].min()), 4), flush=True)
    d = np.load(fp); return d["P"], d["Q"]
SIMD = {n: sim_get(n) for n in ("op", "yaku", "lasu")}
def yama(nm, u):
    """計算した山を、場面の頭から u 秒の形で出す。返すのは、真ん中の場所の並び"""
    import koma
    P, Q = SIMD[nm]; p, q = koma.sim_koma(P, Q, u * SFPS); L = [V3(x) + V3((0, 0, T0_)) for x in p]; [chip(a, Quaternion(b)) for a, b in zip(L, q)]; return L
# ---- 明かり: 卓の上を明るくして、まわりは少し落とす ----
AK = []
for nm_, p_, e_, c_, sz in (("ck_key", (.10, -.30, 2.02), 24, "#FFEBD0", .55), ("ck_rim", (-.75, 1.45, 1.95), 20, "#BFD6FF", .50), ("ck_rim2", (.80, 1.40, 1.90), 16, "#FFD0A0", .50), ("ck_fill", (0, -1.30, 1.45), 7, "#FFF0E0", .9)):
    L_ = bpy.data.lights.new(nm_, "AREA"); L_.size = sz; L_.energy = e_; L_.color = hexc(c_)[:3]; o_ = bpy.data.objects.new(nm_, L_); add(o_); o_.location = p_; o_.rotation_euler = (V3((0, .25, .95)) - V3(p_)).to_track_quat("-Z", "Y").to_euler(); o_.visible_camera = False; AK.append((o_, e_, V3(p_)))
LF = bpy.data.lights.new("ck_mae", "AREA"); LF.size = 2.2; LF.energy = 170; LF.color = hexc("#FFE6C8")[:3]; MAE = bpy.data.objects.new("ck_mae", LF); add(MAE); MAE.location = (-1.2, -7.4, 2.5); MAE.rotation_euler = (V3((0, -3.4, .95)) - MAE.location).to_track_quat("-Z", "Y").to_euler(); MAE.visible_camera = False      # 締めの場面: 前から顔を照らす
def akari(k=.10, key=1.0, exp=.10, rz=0.0):
    """rz＝卓の明かりを、カメラの向きに合わせて回す（度）。どこから見ても、顔に光が当たる"""
    for o, e0 in LE0: o.data.energy = 0 if o in KWL else e0 * k
    for L, e_ in LAMPS: L.energy = e_ * k
    for n_ in WARM.node_tree.nodes:
        for i_ in n_.inputs:
            if i_.name in ("Strength", "Emission Strength"): i_.default_value = WARM0 * max(.10, k)
    R_ = Matrix.Rotation(math.radians(rz), 4, "Z")
    for o, e, p in AK: o.data.energy = e * key; o.hide_render = key <= 0; o.location = R_ @ p; o.rotation_euler = (R_ @ V3((0, .25, .95)) - R_ @ p).to_track_quat("-Z", "Y").to_euler()
    w.node_tree.nodes["Background"].inputs[1].default_value = .10 if k < .5 else 1.0; moon.energy = 0 if k < .5 else 2.6; sc.view_settings.exposure = exp
_bf = _BF0; MARUMIE = ()      # 真上に近い所から見る場面（天井と明かりの箱を出さない）
def before(nm, u=None, d=1.0, rz=0.0):
    _bf("ap_end" if nm == "ap_end" else "jansou"); sparkle(-1, 0, (0, 0, 0), 1); CI[0] = 0; vis(CHIPS, False); [vis(L, False) for L in S_ON.values()]; vis(S_ON.get(nm, ()), True); vis(ALLT, False); vis(LIDS, False); vis([DAI], True)
    vis([o for o in bpy.data.objects if o.name.startswith("emat")], nm != "ap_end"); MAE.hide_render = nm != "ap_end"
    if nm == "ap_end": akari(.30, 0, .15)
    else: vis(FRONT, True); vis(HIDE_M, False); akari(rz=rz)
    vis(CEIL, nm not in MARUMIE); vis([o for o in OVER], nm not in MARUMIE); vis([o for o in bpy.data.objects if o.name.startswith("lpM")], False)
from ugoki import *
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "chip_v.py"), encoding="utf-8").read(), "chip_v.py", "exec"))
if not _KURI_ON:
    if arg("--timeline", "") and not arg("--kuri", "") and "@" not in arg("--frames", ""):      # 動画（daihon.py chip --timeline の出力）
        exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "daihon3d.py"), encoding="utf-8").read(), "daihon3d.py", "exec")); daihon_run("chip", SCN, heads2, floor=floor_); sys.exit(0)
    if arg("--kuri", ""): kuri(globals(), os.path.join(os.path.dirname(os.path.abspath(__file__)), "chip3d.py"), arg("--kuri", ""), "egaku"); sys.exit(0)
    egaku(arg("--frames", "").split(","), OUT)

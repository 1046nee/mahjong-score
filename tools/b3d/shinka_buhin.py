# -*- coding: utf-8 -*-
"""人の出る場面（hitob3d.py・shinkah3d.py）が使う、手・畳・時計などの部品と、前の版の「50年」の場面。今の「50年」の機械の場面は shinka3d.py。
前の版の説明: 「全自動卓の、50年」の、機械の場面（台本＝daihon_an.py の shinka・調べたこと＝docs/video-ideas.md「22」）。人の出る場面は hitob3d.py。部品は kagaku3d.py・tenbo3d.py・takumodel.py（ばらばらにできる卓）
  CZ_FONT=<Noto Sans JP の太字> bpyvenv/bin/python tools/b3d/shinka3d.py --shots op,ana@.7 --size 360x640 --samples 24 --out <フォルダ> --home <home_sim.py の npz> --mag <magjan_sim.py の npz> --jan <jansou_sim.py の npz>
牌の動きは物理の計算の結果を読む（混ぜる＝home・裏返る＝mag・皿と磁石の輪＝jan）。卓は架空の形"""
from kagaku3d import *
import tenbo3d as TB, takumodel as TM
from takumodel import KT, W, HT, tw, tl, tt, WALL, KURO, SIRO, MIDORI, HAG, DOU, DAI
from mathutils import Quaternion
bo, ji, hyouji = TB.bo, TB.ji, TB.hyouji
C34 = [f"{s}{n}" for s in "mps" for n in range(1, 10)] + [f"z{n}" for n in range(1, 8)]
_N = {}
def npz(k):
    if k not in _N: _N[k] = np.load(arg("--" + k, ""))
    return _N[k]
def akari(C=(0, 0, 0), s=1.0, k=1.0, warm="#FFE2B8", cool="#BFE6FF"):
    """明かり3つを、場面の大きさ s に合わせて置く"""
    C = V3(C); [light(C + V3(p) * s, C, e * k * s * s, c, z * s) for p, e, c, z in (((-4, -5, 5.2), 520, warm, 2.6), ((4.6, -4, 2.4), 260, cool, 2.2), ((1, 5, 4.4), 330, "#FFFFFF", 2))]
def oku(c, p, q, k): o = tile(c, p, (0, 0, 0), k); o.rotation_euler = Quaternion(q).to_euler(); return o
def tokei(p, r, h, m_, f="#F7F3E8"):
    """時計（手前向き）。h・m_＝長い針と短い針の、回った割合"""
    p = V3(p); o = cyl(p, r, .10 * r, mat("tkF", f, .5), 64, .01); o.rotation_euler = (math.pi / 2, 0, 0); fuchi(p + V3((0, -.05 * r, 0)), r, mat("tkR", "#177083", .3, coat=.5), .07 * r, 96, (math.pi / 2, 0, 0)); d = mat("tkH", "#1B2A30", .5)
    for i in range(12): a = TAU * i / 12; bou(p + V3((math.sin(a) * r * .80, -.07 * r, math.cos(a) * r * .80)), p + V3((math.sin(a) * r * (.68 if i % 3 == 0 else .73), -.07 * r, math.cos(a) * r * (.68 if i % 3 == 0 else .73))), .022 * r, d)
    for a, l, w in ((TAU * m_, .46, .045), (TAU * h, .66, .030)): bou(p + V3((0, -.09 * r, 0)), p + V3((math.sin(a) * l * r, -.09 * r, math.cos(a) * l * r)), w * r, d)
    tama(p + V3((0, -.10 * r, 0)), .06 * r, mat("tkO2", "#E0A21E", .3), (1, .6, 1))
def suji(P, m, r=.012): return sen(P, r, m)
# ---- 1 はじめ: 最新の卓が、空中で分解する ----
def s_op(u=.55):
    room("#16606E", "#071F29", .55); B = TM.build((31200, 24300, 18500, 26000), ji); TM.bara(B, min(1, u * 1.75), u * 3.0); z = lerp(7.0, .2, u); o = tile("z7", (.95, -2.3, z), (0, 0, 0), 1.9); o.rotation_euler = (1.15 + u * 3.2, .35 + u * 1.7, .2)
    akari((0, 0, 2.6), 1.7, 1.7); light((-6, 4, 4), (0, 0, 2.6), 1500, "#7FE3FF", 2); light((6, 4, 3), (0, 0, 2.6), 1200, "#FFC98A", 2); point((0, -2.6, 3.3), 60, "#7FE3FF", .4); a = lerp(-.42, .30, u); R = 13.2; cam((R * math.sin(a), -R * math.cos(a), lerp(5.2, 6.6, u)), (0, 0, lerp(1.7, 2.65, smooth(u * 1.6))), 70, 9)
# ---- 2 手積み: 8本の手が、牌をまぜる ----
KM = .50; FM = .24 * KM / .0264
def tatami(z=-1.35, col="#CDBE84"):
    m, h, d = mat("tatami", col, .9), mat("heri", "#31523F", .8), mat("tatame", "#BFAF74", .95); box((0, 0, z - .1), (30, 30, .2), m, bev=0)
    for i in range(-2, 3): box((i * 3.4 + 1.7, 0, z + .003), (.20, 30, .012), h, bev=0)
    for j in (-1, 1): box((0, j * 5.2, z + .001), (30, .03, .010), d, bev=0)
def zabuton(p, c, r=0.0): box(p, (1.9, 1.8, .30), mat("zb" + c, c, .9), (0, 0, r), .14)
def s_te(u=.35):
    """手で混ぜて → 手で積む（言葉に合わせて、絵を替える）"""
    return te_maze(u / TE_CUT) if u < TE_CUT else te_tsumu((u - TE_CUT) / (1 - TE_CUT))
TE_CUT = .70
def te_tsumu(u):
    """17枚の列を両手ではさんで持ち上げ、もう1列の上に乗せる"""
    sora("#4A3826", "#7A5C3A", .6, False); tatami(); wd = mat("ki_", "#8A5A30", .45, coat=.3); box((0, 0, -.16), (4.15, 4.15, .24), wd, bev=.07); box((0, 0, -.02), (3.62, 3.62, .06), mat("mat_", "#1C7A57", .95), bev=.02); k = KM * 1.0; w, l, h = TW * k, TL * k, TT * k; zt = .012; q = smooth((u - .10) / .62); y0, y1 = -1.42, -1.12; z = lerp(0, h, smooth(q * 2.2)) + .30 * math.sin(math.pi * q); y = lerp(y0, y1, smooth((q - .15) / .75))
    [setattr(tile("z5", ((i - 8) * w * 1.01, y1, zt + h / 2), (math.pi, 0, 0), k), "name", f"sita{i}") for i in range(17)]; [setattr(tile("z5", ((i - 8) * w * 1.01, y, zt + h / 2 + z), (math.pi, 0, 0), k), "name", f"ue{i}") for i in range(17)]
    for s_, (n1, n2) in enumerate(((17, 17), (17, 9), (17, 17))):      # ほかの3辺: 積み終わった山と、積みかけの山
        R = Matrix.Rotation((s_ + 1) * math.pi / 2, 3, "Z"); [tile("z5", R @ V3(((i - 8) * w * 1.01, -1.12, zt + h * (j + .5))), (math.pi, 0, (s_ + 1) * math.pi / 2), k) for j, n in enumerate((n1, n2)) for i in range(n)]
    for sx in (-1, 1): te2((sx * (8.6 * w + .16), y - .10, zt + h * .5 + z + .10), math.pi + sx * .34, .62, SODE[0], sx, .10, 8.0, 2.6)
    light((-4, -3, 7), (0, 0, 0), 900, "#FFDDA8", 2.4); light((4, 2, 6), (0, 0, 0), 420, "#FFF1DC", 2.6); cam((.20, -4.9, 4.1), (0, -.62, .0), 66, 9)
def te_maze(u):
    import home_sim as HS
    sora("#4A3826", "#7A5C3A", .6, False); tatami(); wd = mat("ki_", "#8A5A30", .45, coat=.3); box((0, 0, -.16), (4.15, 4.15, .24), wd, bev=.07); box((0, 0, -.02), (3.62, 3.62, .06), mat("mat_", "#1C7A57", .95), bev=.02); [box((sx * 1.75, sy * 1.75, -.8), (.26, .26, 1.1), wd, bev=.04) for sx in (-1, 1) for sy in (-1, 1)]; [zabuton((x, y, -1.22), c, r) for x, y, c, r in ((3.05, 0, "#3D6E9E", 1.5), (0, 3.05, "#C28A2E", -.05), (-3.05, 0, "#6A8E4E", 1.62))]
    PP, QQ, _ = butsuri(arg("--home", "")); f = u * (len(PP) - 1); t = f / 30; P, Q = koma_(PP, QQ, f); [oku(C34[i // 4], V3([float(v) for v in P[i]]) * FM - V3((0, 0, HS.TOP * FM if P[i][2] > .5 else 0)), Q[i], KM) for i in range(136)]
    for k in range(4):
        for sx in (1, -1): x, y = HS.world(k, *HS.hand(k, sx, t)); te2((x * FM, y * FM, .30), math.pi + k * math.pi / 2 + sx * .20, .74, SODE[k], -sx, .10, 7.0, 2.3)
    light((-4, -3, 7), (0, 0, 0), 900, "#FFDDA8", 2.4); light((4, 2, 6), (0, 0, 0), 420, "#FFF1DC", 2.6); cam((.35, -5.0, 6.8), (0, -.10, -.1), 60, 9)
# ---- 4 半自動卓: 牌が波のように裏返る ----
KG_ = .46; FG = .24 * KG_ / .0264
def magjan(t, z=0.0, hikari=None):
    Z = npz("mag"); q = min(len(Z["yaw"]) - 1.001, t * 30); a = int(q); w = q - a; d = [C34[i // 4] for i in range(136)]; random.Random(8).shuffle(d); P = Z["pos"][a] * (1 - w) + Z["pos"][a + 1] * w; Y = Z["yaw"][a] * (1 - w) + Z["yaw"][a + 1] * w; F = Z["flip"][a] * (1 - w) + Z["flip"][a + 1] * w; out = []
    for i in range(136): o = tile(d[i], (P[i][0] * FG, P[i][1] * FG, z + P[i][2] * FG + TT * KG_ / 2), (0, 0, 0), KG_); o.rotation_euler = (Matrix.Rotation(float(Y[i]), 3, "Z") @ Matrix.Rotation(math.pi * float(F[i]), 3, "Y")).to_euler(); out.append((o, float(F[i])))
    return out
def fuchi4(h, w, m, z=.05, t=.26): [box((0, s * (h + w / 2), z), (2 * h + 2 * w, w, t), m, bev=.05) for s in (-1, 1)]; [box((s * (h + w / 2), 0, z), (w, 2 * h, t), m, bev=.05) for s in (-1, 1)]
def s_han(u=.12):
    room("#8A4A26", "#2C140C", .7, "#6E3A20", -1.6, .6); magjan(.25 + u * 3.0); box((0, 0, -.06), (3.5, 3.5, .12), mat("mat2", "#15724F", .95), bev=.01); fuchi4(1.72, .28, mat("aka70", "#7A2A22", .35, coat=.5)); [setattr(cyl((x, -2.02, .10), .07, .06, mat("sw" + c, c, .3, .5), 24, .01), "rotation_euler", (0, 0, 0)) for x, c in ((1.35, "#E0A21E"), (1.60, "#D8322B"))]; box((0, 0, -1.0), (1.3, 1.3, 1.2), mat("dk70", "#2A1A14", .5), bev=.06)
    akari((0, 0, 0), 1.0, 1.15, "#FFD9A0"); cam((.45, -4.9, 5.2), (0, -.05, 0), 74, 8)
# ---- 5 しくみ: 天板がすけて、下で磁石が回る ----
def s_han_gi(u=.10):
    import magjan_sim as MS
    room("#1D5566", "#061A24", .55); t = .25 + u * 3.0; z = .55; g = glass("ganban", "#CFEFEA", .93, .02); o = cyl((0, 0, z - .05), 1.75, .08, g, 128, .02); fuchi((0, 0, z - .05), 1.75, mat("fc", "#C08A3A", .3, metal=.7), .055, 128); L = magjan(t, z); h = mat("hikaru", "#7FE3FF", .5, 4)
    cyl((0, 0, -1.25), .34, .5, KURO(), 48, .04); cyl((0, 0, -.90), .12, .5, HAG(), 32, .01); TM.haguruma((0, 0, -1.02), .62, .12, DOU(), 22)
    for k in range(3):
        a = -MS.OMEGA * t + k * TAU / 3; p = V3((math.cos(a) * .66, math.sin(a) * .66, 0)); box((p.x / 2, p.y / 2, -.72), (.78, .20, .10), HAG(), (0, 0, a), .02); TM.coil((p.x, p.y, -.34), .24, .52, 10, True); point((p.x, p.y, .12), 5, "#7FE3FF", .1); [fuchi((p.x, p.y, .02 + .14 * j), .30 + .05 * j, h, .012, 48) for j in range(3)]
    for o, f in L:      # 裏返る牌のまわりの輪（いつも全員分を作り、裏返る間だけ大きくする。数が変わると、ちらつく）
        for j in range(2): r = fuchi((o.location.x, o.location.y, z + .02 + .09 * j) if .001 < f < .999 else (0, 0, -60), .11 + .03 * j, h, .007, 32); r.scale = (max(.001, math.sin(math.pi * f)),) * 3
    akari((0, 0, 0), .95, 1.0); point((0, -1.6, -.6), 40, "#FFD9A0", .3); cam((.4, -6.0, 2.75), (0, 0, -.12), 63, 7)
# ---- 8 しくみ: 回る皿 → 磁石の輪 → ならべる → 2段に ----
def s_zen_gi(u=.45):
    import jansou_sim as JS
    K = 1.30; F = .24 * K / .0264; room("#17495A", "#06161E", .5); Z = npz("jan"); q = (10.0 + u * 2.4) * 30; a = int(q); w = q - a; f0, f1 = float(Z["A_fin"][a]), float(Z["A_fin"][a + 1]); FN = f0 + w * ((f1 - f0 + math.pi) % TAU - math.pi); O = V3((0, 0, JS.DRUM["z"])); P = Z["A_pos"][a] * (1 - w) + Z["A_pos"][a + 1] * w; T = lambda p: (V3([float(v) for v in p]) - O) * F
    d = [C34[i // 4] for i in range(136)]; random.Random(5).shuffle(d)
    for i in range(136):
        q0, q1 = Quaternion([float(v) for v in Z["A_rot"][a][i]]), Quaternion([float(v) for v in Z["A_rot"][a + 1][i]]); p_ = T(P[i])
        if p_.z > .55 and p_.x + p_.y < 1.0: continue      # ほかの入り口から吸われる牌は、画面の外（描かない）
        o = tile(d[i], p_, (0, 0, 0), K); o.name = f"H{i:03d}"; o.rotation_euler = q0.slerp(q1, w).to_euler()
    m = mat("tkSara", "#5C8FA8", .35, coat=.3); r1, hb = JS.DRUM["r1"] * F, JS.DRUM["slope"] * JS.DRUM["r1"] * F; e = add(bpy.data.objects.new("sr", None)); cyl((0, 0, hb / 2 - .03), r1, hb, m, 128, 0, .02).parent = e; fuchi((0, 0, .03), r1 + .02, m, .06, 128).parent = e; cyl((0, 0, JS.DRUM["slope"] * .2 * F + .10), .045 * F, .20, KURO(), 48, .02).parent = e; [box((math.cos(q_) * .105 * F, math.sin(q_) * .105 * F, JS.DRUM["fin_z"] * F + .02), (.130 * F, .010 * F, .028 * F), DAI(), (0, math.atan(JS.DRUM["slope"]), q_), .02, e) for q_ in [TAU * j / 3 + FN for j in range(3)]]; box((0, 0, -.30), (9, 9, .10), KURO(), bev=.02)
    for s in (2,):      # 初めの卓は、入り口が1つ（次の場面の「でも、入り口は1つ」につながる）
        R = Matrix.Rotation(s * math.pi / 2, 3, "Z"); f = add(bpy.data.objects.new("lane", None)); f.rotation_euler = (0, 0, s * math.pi / 2); c = T(JS.CP); ax = V3((0, 0, 1)).cross(V3([float(v) for v in JS.Ev])).normalized(); nb, db = V3([float(v) for v in JS.NB]), V3([float(v) for v in JS.DB]); rp = JS.RP * F; e_ = add(bpy.data.objects.new("wh", None)); e_.parent = f; e_.location = c; e_.rotation_euler = (V3((0, 0, 1)).rotation_difference(ax) @ Quaternion((0, 0, 1), q / 30 * JS.VB / JS.RP)).to_euler(); cyl((0, 0, 0), rp - .03, .046 * F, KURO(), 40, .01).parent = e_; [setattr(cyl((0, 0, sx * .0245 * F), rp + .015, .006 * F, DAI(), 40, .005), "parent", e_) for sx in (-1, 1)]; [box((math.cos(b) * (rp - .03), math.sin(b) * (rp - .03), 0), (.05, .010 * F, .038 * F), mat("tkM" + str(j % 2), ("#36C2E8", "#F2F6F8")[j % 2], .3, 1.2 if j % 2 == 0 else 0), (0, 0, b), .006, e_) for j, b in enumerate([TAU * j / 10 for j in range(10)])]
        L_ = float(JS.LB - .026) * F; b0 = c + nb * (rp - .015); b1 = b0 + db * L_; M_ = Matrix((db, ax, db.cross(ax))).transposed(); o = box((b0 + b1) / 2 - nb * .03, (L_, .036 * F, .05), mat("gomu", "#22313A", .7), M_.to_euler(), .01, f); go = q / 30 * JS.VB * F / L_; [setattr(box(b0 + db * (s_ * L_) - nb * .002, (.16 * g_, .034 * F * g_, .014 * g_), DAI(), M_.to_euler(), 0, f), "name", f"me{s}_{j}_{int(j / 3 + go)}") for j in range(3) for s_ in [(j / 3 + go) % 1] for g_ in [max(.01, min(1, s_ / .16, (1 - s_) / .16))]]
        (box((0, -JS.WY * F, (JS.ZW - JS.DRUM["z"]) * F - .05), ((2 * JS.HALF + .01) * F, .046 * F, .08), HAG(), bev=.01, par=f) if s else None); [setattr(o_, "parent", f) for o_ in (box((JS.PUSH0 * F - .05 + float(Z["A_push"][a][s] * (1 - w) + Z["A_push"][a + 1][s] * w - JS.PUSH0) * F, -JS.WY * F, (JS.ZW - JS.DRUM["z"] + JS.TT) * F), (.07, .034 * F, .036 * F), DAI(), bev=.01),)]
        point(R @ (c + V3((0, .25, .55))), 9, "#7FE3FF", .15)
    for p in ((3, 3), (-3, 3)): cyl((*p, .5), .10, 1.7, HAG(), 24, .01)
    akari((0, 0, .6), 1.15, 1.0); a_ = lerp(-.12, .30, u); cam((-1.25, -1.65, 3.25), (1.22, 1.42, 1.02), 46, 9)
# ---- 9 困った: 入り口が1つ（前の並びのまま） ----
def ude(a, b, m, r=.035): """つないだ手（まん中がたれる）"""; a, b = V3(a), V3(b); c = (a + b) / 2 + V3((0, -.02, -.10)); sen([a.lerp(c, smooth(i / 8)) if i < 8 else c.lerp(b, smooth((i - 8) / 8)) for i in range(17)], r, m); tama(c, r * 1.7, m)
def hashiru(c, p, yaw, k, t, me=True):
    """歩く牌（立って、短い足で歩く）"""
    p = V3(p); h = abs(math.sin(t)) * .05; o = tile(c, p + V3((0, 0, .15 + TL * k / 2 + h)), (0, 0, 0), k); M = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(math.pi / 2, 3, "X") @ Matrix.Rotation(.05 * math.sin(t), 3, "Z"); o.rotation_euler = M.to_euler(); s = mat("kutu_", "#22313A", .4, coat=.4); R = Matrix.Rotation(yaw, 3, "Z")
    for x in (-1, 1): q = R @ V3((x * TW * k * .24, -.06 * math.sin(t + (0 if x > 0 else math.pi)), .05 + max(0, .07 * math.cos(t + (0 if x > 0 else math.pi))))); tama(p + q, .075, s, (1, 1.5, .7)).rotation_euler = (0, 0, yaw); bou(p + R @ V3((x * TW * k * .24, 0, .20 + h)), p + q, .028, s)
    return p
def mon(p, yaw, col, k=1.0, h=1.24):
    """機械の入り口（光る四角いわく）"""
    e = add(bpy.data.objects.new("mon", None)); w = SIRO(); g = mat("mg" + col, col, .4, 4); box((0, .5, h / 2), (1.5, 1.0, h), w, bev=.08, par=e); box((0, .5, h + .005), (1.1, .60, .02), g, bev=.008, par=e) if h < 1 else None; box((0, -.02, .46), (.82, .06, .80), KURO(), bev=.03, par=e); [box((x, -.06, .46), (.05, .05, .86), g, bev=.015, par=e) for x in (-.43, .43)]; box((0, -.06, .89), (.91, .05, .05), g, bev=.015, par=e); box((0, -.30, .015), (.80, .60, .03), mat("rail", "#22313A", .6), bev=.01, par=e); e.location = p; e.rotation_euler = (0, 0, yaw); e.scale = (k,) * 3; return e
def s_ana_ng(u=.5):
    room("#7E3F26", "#2A110B", .7, "#6A3422", 0, .6); K = 1.75; hm = mat("hada", SKIN, .55, sss=.15); mon((0, 2.6, 0), 0, "#FFB040", 1.35); d = lerp(0, .95, u)
    for g in range(3):
        y = 1.35 - g * 1.55 + d
        if y > 2.35: continue
        X_ = (-.62, 0, .62); q = [(x * cl((2.7 - y) / 1.6, .25, 1), y, 0) for x in X_]; [hashiru(c, p, .0, K, u * 14 + g * 2 + i) for i, (c, p) in enumerate(zip(("s4", "s5", "s6"), q))]; [ude((q[i][0] + TW * K * .52, q[i][1] - .10, .52), (q[i + 1][0] - TW * K * .52, q[i + 1][1] - .10, .52), hm) for i in range(2)]
    akari((0, 0, .6), 1.0, 1.0, "#FFD0A0"); cam((.7, -6.3, 3.4), (0, .25, .66), 66, 7)
# ---- 10 変えた: 入り口を4つに ----
def s_ana(u=.5):
    room("#1D7484", "#07262F", .7, "#155A68", 0, .5); K = 1.05; cs = ("#36C2E8", "#5CF0A0", "#FFB040", "#C58BFF"); m = mat("sara2", "#5C8FA8", .4, coat=.3); cyl((0, 0, .03), 1.75, .06, m, 128, .02); fuchi((0, 0, .06), 1.75, mat("fc", "#C08A3A", .3, metal=.7), .05, 128); [mon((2.05 * math.sin(a), -2.05 * math.cos(a), 0), a + math.pi, c, .92, .96) for a, c in zip([math.pi / 4 + i * math.pi / 2 for i in range(4)], cs)]; hm = mat("hada", SKIN, .55, sss=.15)
    for c, g in (("s4", 1), ("s5", 2), ("s6", 3)):      # 手をつないでいた3枚が、別々の入り口へ
        a = math.pi / 4 + g * math.pi / 2; P = V3((1.36 * math.sin(a), -1.36 * math.cos(a), .06)); hashiru(c, P, 0, 1.75, u * 16 + g); [(sen([P + V3((s_ * .21, -.08, .50)), P + V3((s_ * .36, -.10, .66 + .05 * math.sin(u * 30 + g))), P + V3((s_ * .34, -.10, .94 + .06 * math.sin(u * 30 + g)))], .032, hm), tama(P + V3((s_ * .34, -.10, .96 + .06 * math.sin(u * 30 + g))), .055, hm)) for s_ in (-1, 1)]
    rd = random.Random(9); L = [c for c in C34 for _ in range(2)]; rd.shuffle(L)
    for i, c in enumerate(L[:44]):      # 真ん中から、4つの入り口へ、うずを巻きながら流れこむ
        g = i % 4; s = ((i // 4) / 13 + u * .85 + rd.uniform(-.02, .02)) % 1; a = math.pi / 4 + g * math.pi / 2; r = lerp(.15, 1.85, s ** .8); b = a - 1.5 * (1 - s) ** 1.6 + rd.uniform(-.30, .30) * (1 - s); p = V3((r * math.sin(b), -r * math.cos(b), .06 + TT * K / 2 + .10 * abs(math.sin(s * 9 + i)) * (1 - s))); o = tile(c, p, (0, 0, 0), K * max(.001, min(1, s / .07, (1 - s) / .08))); o.rotation_euler = (Matrix.Rotation(b + rd.uniform(-1, 1) * (1 - s), 3, "Z") @ Matrix.Rotation(rd.choice((0, math.pi)) * 1.0, 3, "X")).to_euler()
    for g, c in enumerate(cs):
        a = math.pi / 4 + g * math.pi / 2; mm = mat("nag" + c, c, .5, 3); [sen([(r * math.sin(b), -r * math.cos(b), .10) for r, b in [(lerp(.35 + .1 * j, 1.55, s), a - 1.5 * (1 - s) ** 1.6 + .16 * (j - 1)) for s in np.linspace(.15, .95, 16)]], .010, mm) for j in (0, 2)]
    akari((0, 0, .4), 1.1, 1.1); cam((.3, -5.8, 6.6), (0, .06, .20), 58, 9)
# ---- 11 サイコロは、ケースへ ----
def s_dice(u=.72):
    """決まった形の台（takukata.py）: サイコロは、台を掘ったくぼみの中でころがる。口には、透明の板が平らにはまっている"""
    room("#1D7484", "#07262F", .7); k = 3.0; f = .046; S_ = TM.M_ * k; hq = .125 * S_ - .02; soko = (.011 - f) * S_; [box(((hq + 4.5) / 2 * sx, 0, -.20), (4.5 - hq, 9, .40), MIDORI(), bev=0) for sx in (-1, 1)]; [box((0, (hq + 4.5) / 2 * sy, -.20), (2 * hq, 4.5 - hq, .40), MIDORI(), bev=0) for sy in (-1, 1)]
    q = cl((u - .38) / .62); a, b = (.17 * abs(math.sin(q * 9.0)) * math.exp(-q * 1.3), .15 * abs(math.sin(q * 10.4 + .8)) * math.exp(-q * 1.2)); c = TM.chuo(True, (), fuka=f); c.scale = (k,) * 3; z1 = .0135 * S_; hl = mat("hl", "#FFFFFF", .4, 2.2); [sen([(x_, .30, z1), (x_ + .16, -.02, z1)], .008, hl) for x_ in (-.44, -.34)]      # 板のつや
    for x, y, h, r, v in ((-.23, .06, a, 1.0, 3), (.23, -.08, b, 2.2, 5)): o = TM.sai((x, y, soko + .135 + h), .23, (0, 0, 0), v); o.rotation_euler = (h * 5.0 * r, h * 3.4 * r, r + q * 2)
    point((0, 0, .02), 9, "#FFF2D8", .1)
    box((0, 2.35, .003), (3.2, .52, .02), KURO(), bev=.01); s = cl(u / .5); o = TM.sai((lerp(-1.7, .2, s), 2.35 - .1 * (1 - s), .22 - max(0, s - .72) * 3.2), .40, (0, s * 7.5, .3), 1)      # 奥の山の口へ、ころころ落ちていく（前の卓の困りごと）
    akari((0, 0, .5), 1.0, 1.1); cam((.55, -5.6, 3.3), (0, .46, .44), 70, 7)
# ---- 13 点数の読み方: 重さ → 電気 → 電波 ----
def s_ten_gi(u=.86):
    room("#1A4A60", "#061722", .55); st = HAG(); z1, z2, z3 = 3.55, 2.05, .62; n = min(2, int(u * 3)); a = cl(u * 3 - n); hot = lambda i: 7 if i == n else 2.2
    g = glass("hkg", "#DCEFF0", .94, .02); d = .14 * (smooth(a * 2) if n == 0 else 1 - smooth(a / .16) if n == 1 else 0); box((0, .55, z1 - .52), (1.9, .10, .06), st, bev=.01); sen([(.24 * math.cos(q), .24 * math.sin(q), z1 - .50 + (.36 - d) * q / (TAU * 5)) for q in np.linspace(0, TAU * 5, 160)], .026, st); cyl((0, 0, z1 - .10 - d), .86, .06, g, 96, .02); fuchi((0, 0, z1 - .07 - d), .86, mat("w0" + str(n == 0), "#FFB040", .4, hot(0)), .022, 96); box((0, 0, z1 - .56), (1.5, .9, .10), KURO(), bev=.03)
    [box((s * .98, 0, z2), (.12, .34, .50), DOU(), bev=.03) for s in (-1, 1)]; [box((s * .90, 0, z2), (.05, .22, .30), mat("w1" + str(n == 1), "#FFE27A", .4, hot(1)), bev=.01) for s in (-1, 1)]; box((0, .10, z2 - .36), (2.3, .5, .08), KURO(), bev=.03)
    [fuchi((0, 0, z3 + .17 * (j - 1)), .92 + .10 * (j == 1), mat("w2" + str(n == 2), "#7FE3FF", .5, hot(2)), .026, 96) for j in range(3)]; box((0, 0, z3 - .48), (1.7, 1.2, .10), KURO(), bev=.03)
    Z3 = (z1 + .05, z2, z3); mv = smooth(a / .30) if n else 1; z = (Z3[n] if mv == 1 else lerp(Z3[n - 1], Z3[n], mv)) - d; b = bo(1000, (0, -.02 - .55 * math.sin(math.pi * mv) * (n > 0), z), 1.70, (math.pi / 2 * (mv if n == 1 else n > 0), 0, 0), "suke")
    if n == 1 and mv == 1: rd = random.Random(4); g_ = [q_ for q_ in [(i, rd.random() + (u - 1.3 / 3) * 8, rd.uniform(-.05, .02), rd.uniform(-.05, .05)) for i in range(90)] if q_[1] >= 1 and u - q_[1] % 1 / 8 < .54]; g_ and tsubu([((x % 1 - .5) * 1.84, y, z + h_) for _, x, y, h_ in g_], .016, mat("tb_", "#FFE27A", .4, 8), ids=[i + 1000 * int(x) for i, x, _, _ in g_])
    if n == 2 and mv == 1: TB.chip((0, -.02, z), 1.65, True); point((0, -.6, z), 14, "#FFC860", .1)
    [point((0, -.7, q), 22, c, .2) for q, c in ((z1, "#FFB040"), (z2, "#FFE27A"), (z3, "#7FE3FF"))]; akari((0, 0, 1.9), 1.15, 1.7); light((0, -7, 3), (0, 0, 2), 500, "#FFFFFF", 3); cam((.9, -8.2, 4.45), (0, 0, 1.52), 68, 8)
# ---- 15 配牌まで、自動 ----
def s_hai(u=.85):
    """手牌13枚が、ふちの口からせり上がる。山は配ったあとの84枚（向かい17・左17・右8 の2段）。上の段の1枚が、その場で返って、ドラ表示牌になる"""
    room("#1D7484", "#07262F", .7); K = 1.0; k = TW * K; S_ = 17 * k / 2 + .16; Y = S_ + .66; box((0, 0, -.20), (2 * Y + 1.6, 2 * Y + 1.6, .40), MIDORI(), bev=.05); H = ("m2", "m3", "m4", "p3", "p4", "p5", "s6", "s7", "s8", "z1", "z1", "z5", "z7"); up = smooth(u * 1.5); RZ = lambda s_: Matrix.Rotation(s_ * math.pi / 2, 3, "Z"); f = smooth((u - .55) / .30)
    for s_ in range(4):
        R = RZ(s_); box(R @ V3((0, -Y - .02, .004)), (13 * k + .22, .42, .02), KURO(), (0, 0, s_ * math.pi / 2), .01)
        for i in range(13): g = smooth((u * 1.7 - .035 * i) / .75); th = lerp(0, math.pi / 2 - .12, g); o = tile(H[i] if s_ == 0 else "z5", R @ V3(((i - 6) * k * 1.01, -Y, lerp(-.42, TL * K / 2, g))), (th, 0, s_ * math.pi / 2), K)
    for s_, I in ((2, range(17)), (3, range(17)), (1, range(9, 17))):
        for i in I:
            for j in (0, 1):
                dora = s_ == 2 and i == 12 and j == 1; p = RZ(s_) @ V3(((i - 8) * k * 1.005, -S_, TT * K * (j + .5))); o = tile("p1" if dora else "z5", p + V3((0, 0, .42 * math.sin(math.pi * f) if dora else 0)), (math.pi * (1 - f) if dora else math.pi, 0, s_ * math.pi / 2), K)
    hm = mat("hikaru2", "#FFD35A", .5, 5); p = RZ(2) @ V3((4 * k * 1.005, -S_, TT * K * 2 + .03)); [fuchi(p, (.26 + .11 * j) * smooth((u - .84) / .08), hm, .013, 48) for j in range(2)] if u > .845 else None
    c = TM.chuo(True, ((-.13, .02, .5, 2), (.13, -.03, -.35, 6)), 0); c.scale = (1.5,) * 3; g = mat("suji", "#BFF6FF", .5, 6); [box((0, -Y + y, .012), (13 * k + .30, .018, .012), g, bev=0) for y in (-.23, .23)]
    point((0, -Y - .4, .5), 20 * up, "#BFF6FF", .3); akari((0, 0, .3), 1.5, 1.05); cam((.25, -9.3, 6.3), (0, -.55, .10), 66, 8)
# ---- 16 困った: 牌の上下が、ばらばら ----
def s_jou_ng(u=.5):
    room("#7E3F26", "#2A110B", .7); box((0, 1, -.20), (12, 9, .40), mat("mat3", "#2A6E52", .95), bev=0); K = 1.34; k = TW * K * 1.02; H = ("m1", "m2", "m3", "m7", "m8", "m9", "z1", "z4"); G = (1, 0, 1, 0, 1, 1, 0, 1); n = len(H)
    for i, (c, g) in enumerate(zip(H, G)):
        th = math.pi * g; z = TL * K / 2; x = (i - (n - 1) / 2) * k
        if i == 4: z += .46 * math.sin(math.pi * min(1, u * 1.1)) + .30; th = math.pi * (1 - smooth(u * 1.1)); P = (x, 0, z)
        o = tile(c, (x, 0, z), (0, 0, 0), K); o.rotation_euler = (Matrix.Rotation(math.pi / 2 - .10, 3, "X") @ Matrix.Rotation(th, 3, "Z")).to_euler()
    te((P[0] + .02, .10, P[2] + .52), 1.0, .0, True); w = mat("yaj", "#FFB040", .5, 4); a0 = 2.4; Q = [(P[0] + .42 * math.cos(a), -.18, P[2] + .42 * math.sin(a)) for a in np.linspace(a0, a0 - 1.9 * math.pi * .62, 24)]; sen(Q, .018, w); v = (V3(Q[-1]) - V3(Q[-2])).normalized(); cy = cyl(V3(Q[-1]) + v * .05, .06, .14, w, 20, 0, .001); cy.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    akari((0, 0, .5), .9, 1.0, "#FFD0A0"); cam((-.35, -5.8, 1.9), (0, 0, .72), 66, 6)
# ---- 17 上下も、そろう: 逆さまの1枚だけが、はじかれる ----
def jishaku_(p, k):
    """牌の中の磁石（まん中から、少しずれている）と、まん中の線"""
    q = V3(p); cyl(q, .062 * k, .030 * k, mat("jis", "#C7D0D6", .22, metal=.9), 40, .006 * k); fuchi(q + V3((0, 0, .018 * k)), .066 * k, mat("jisR", "#FF5A3C", .4, 6), .008 * k, 40); bou((q.x - TW * k * .46, 0, q.z + TT * k * .52), (q.x + TW * k * .46, 0, q.z + TT * k * .52), .008, mat("jisW", "#FFFFFF", .4, 2))
def s_jou(u=.55):
    room("#1D7484", "#07262F", .7, "#155A68", -1.0, .5); K = 1.7; st = HAG(); g = mat("mon4", "#EEF1EF", .32, coat=.45); wm = mat("hikaru", "#7FE3FF", .5, 4); rd_ = mat("hikaruR", "#FF6A4A", .5, 6); L = 9.0; dx = TW * K * 1.42; s = u * dx * 2.0
    box((0, 0, -.10), (L, TL * K * 1.16, .14), mat("beruto", "#1B2B30", .7), bev=.03); [box((((i + s / .5) % 18 - 9) * .5, 0, -.026), (.03, TL * K * 1.10, .008), st, bev=0) for i in range(18)]; [box((0, y, .02), (L, .07, .20), st, bev=.02) for y in (-TL * K * .62, TL * K * .62)]
    H = ("p1", "s9", "m5", "z6", "p7", "s1", "z7", "m9", "p2", "z5"); X0 = .35
    for i, c in enumerate(H):
        x = 2.55 - i * dx + s
        if abs(x) > 4.2 or c == "z7": continue
        mae = {o_.name for o_ in bpy.data.objects}; zt = TT * K / 2 - .03; se = 1 - smooth((abs(x - X0) - .20) / .16)      # 門を通る間だけ、中がすけて見える
        if se < .5: tile(c, (x, 0, zt), (0, 0, 0), K)
        else: tile(nuri(c, glass("sukeH", "#E6F7F4", .93, .02), "skH"), (x, 0, zt), (0, 0, 0), K); jishaku_((x, .19, zt), K)
        [setattr(o_, "name", f"nagare{i}_{int(se >= .5)}_{k_}") for k_, o_ in enumerate(sorted((o_ for o_ in bpy.data.objects if o_.name not in mae), key=lambda o_: o_.name))]      # 牌ごとの名前（検査が、となりの牌と取りちがえない）
    gs = glass("monS", "#EAF6F6", .92, .03); [box((X0, y, .50), (.16, .10, 1.06), gs, bev=.03) for y in (-.52, .52)]; box((X0, 0, 1.12), (.26, 1.20, .24), g, bev=.05); box((X0, -.62, 1.12), (.12, .02, .10), rd_, bev=.01); [bou((X0, 0, 1.0), (X0 + .28 * q, -.06, .04), .010, rd_) for q in (-.6, -.3, 0, .3, .6)]; [fuchi((X0, 0, .42 + j * .16), .16 + .07 * j, wm, .010, 40) for j in range(3)]
    q = cl((u - .18) / .72); p = V3((X0 - .15 - .45 * q, -.15 - 2.05 * q, .30 + 3.3 * q * (1 - q) - .50 * q)); o = tile("z7", p, (0, 0, 0), K * lerp(1.0, .60, smooth(q))); o.rotation_euler = (Matrix.Rotation(-.55, 3, "Y") @ Matrix.Rotation(.9 - 2.9 * q, 3, "X") @ Matrix.Rotation(math.pi * (1 - q * .0), 3, "Z")).to_euler(); [sen([p + V3((.10 + .13 * j, .22 + .10 * i, -.18 - .16 * i - .05 * j)) for i in range(5)], .012, mat("ugoki", "#FFFFFF", .5, 1.5)) for j in (-1, 0, 1)]      # 門ではじかれて、下の皿へもどる
    sr = TM.sara(60, 5); sr.location = (.10, -2.35, -.62); sr.scale = (1.22,) * 3; sr.rotation_euler = (0, 0, u * 1.6); akari((0, -.6, .5), 1.05, 1.1); cam((-.55, -6.5, 5.3), (.06, -1.35, -.10), 64, 7)
# ---- 18 まとめ: 部品が、年の順に戻ってきて、組み上がる ----
def s_matome(u=.45):
    room("#1D7484", "#07262F", .65); B = TM.build((31200, 24300, 18500, 26000), ji); q = 1 - smooth(u * 1.12); TM.bara(B, q * .92, 2 + u * 2.4); w = mat("suji2", "#BFF6FF", .5, 3); rd = random.Random(6)
    if .05 < u < .85:
        for i in range(26): a = rd.uniform(0, TAU); r0 = rd.uniform(2.0, 2.9); z = rd.uniform(.2, 5.6); s_ = rd.random() + u * 2; s = s_ % 1; r = r0 * (1 - .45 * s); l = .28 + .3 * rd.random(); u - s / 2 < .72 and setattr(bou((r * math.cos(a), r * math.sin(a), z), ((r + l) * math.cos(a), (r + l) * math.sin(a), z + .12 * (z - 2) * l), .009 * max(.02, min(1, s / .15, (1 - s) / .25, (u - .05) / .06, (.85 - u) / .06)), w), "name", f"suji{i}_{int(s_)}")
    n = smooth((u - .80) / .15); akari((0, 0, 2.4), 1.7, 1.5 + .4 * n); point((0, -2.6, 2.6), 50, "#FFD9A0", .4); a = lerp(.75, -.15, smooth(u)); R = lerp(13.4, 11.8, u); cam((R * math.sin(a), -R * math.cos(a), lerp(6.6, 5.4, u)), (0, 0, lerp(2.55, 1.55, smooth(u))), 70, 9)
SH = dict(op=s_op, han=s_han, han_gi=s_han_gi, zen_gi=s_zen_gi, ana_ng=s_ana_ng, ana=s_ana, dice=s_dice, ten_gi=s_ten_gi, hai=s_hai, jou_ng=s_jou_ng, jou=s_jou, matome=s_matome)
if __name__ == "__main__": main(SH, {})      # 手積み（te）は、人の出る場面（hitob3d.py）

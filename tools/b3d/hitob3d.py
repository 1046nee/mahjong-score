# -*- coding: utf-8 -*-
"""「なるほど」の動画（牌ができるまで＝hai・点棒＝tenbo・全自動卓の50年＝shinka）の、人が出る場面。scene.py --scene hitob
機械だけの場面（hai3d.py・tenbo3d.py・shinka3d.py）と同じ色のスタジオに、いつもの体の4人（scene.py の HITO）と、同じ模型の卓（takumodel.py）を置く
  … scene.py --scene hitob --frames "shinka.zen,shinka.owari@.6" … で静止画（出力は <出力先>/<動画>_<場面>.png と、頭の場所の .json）
人: 0＝青緑・1＝黄・2＝紫（めがね）・3＝緑。服の色は shinka3d.py の SODE（手だけの場面の袖）と同じ
1コマごとに、物を全部作って、描いたら消す。**同じ秒なら、いつ描いても同じ絵**（人の形は、毎コマ置き直す）"""
YONIN = '''[P_(["#177083"] * 2, ("short_messy", "#3A2A20"), "pachi"), P_(["#D9A72E"] * 2, ("bob", "#5A3A26"), "matsuge", True), P_(["#8A5AA8"] * 2, ("mush", "#1E1A18"), "tare", glasses="#2A2A2A"), P_(["#4E9A5A"] * 2, ("wavy", "#6B4226"), "nikkori")]'''
_q = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sasou3d.py"), encoding="utf-8").read(); _a = "exec(compile(_s[:_s.index(\"from framefit import Fit\")]"; assert _q.count(_a) == 1
_q = _q.replace(_a, "for _x, _y in (('for i_, (p_, u_) in MLG.items(): FOLK[i_]', 'FOLK[:4] = eval(YONIN)\\nfor i_, (p_, u_) in (): FOLK[i_]'),): assert _s.count(_x) == 1, _x; _s = _s.replace(_x, _y)\n" + _a)
_e = "if arg(\"--timeline\", \"\"):"; assert _q.count(_e) == 1; exec(compile(_q[:_q.index(_e)], "sasou3d.py", "exec"))      # 書き出しの前まで（人・置き方の関数）。家の部屋は、この動画では出さない
import importlib; os.environ["XMAS_LIB"] = os.environ["KAGAKU_LIB"] = "1"; X = importlib.import_module("xmas3d"); X.sc = sc; KG = importlib.import_module("kagaku3d"); TB_ = importlib.import_module("tenbo3d"); TM = importlib.import_module("takumodel"); SK = importlib.import_module("shinka3d")
for m_ in (KG, TB_, SK): m_.sc = sc
def _kids(o): return [o] + list(o.children_recursive)
bpy.context.view_layer.update(); HITO_O = {o.name for i in range(8) for o in _kids(RT(i))}; MOTO = {o.name for o in bpy.data.objects}; IE_O = [o for o in bpy.data.objects if o.name not in HITO_O]
MESH0, CURVE0 = {m.name for m in bpy.data.meshes}, {c.name for c in bpy.data.curves}
SM = .0264 / X.TW      # 1つの場面の大きさ → m（牌の幅 26.4mm）
def oku_(f, p=(0, 0, 0), k=1.0, rz=0.0, par=None, e=1.0):
    """X・KG・TM の部品を、k 倍で p に置く。返すのは、親（empty）と、f が返した物"""
    a = {o.name for o in bpy.data.objects}; r_ = f(); L = [o for o in bpy.data.objects if o.name not in a]; r = bpy.data.objects.new("oku", None); add(r)
    for o in L:
        if o.parent is None: o.parent = r
        if o.type == "LIGHT": o.data.energy *= k * k * e; o.data.shadow_soft_size = max(.01, o.data.shadow_soft_size * k)
    r.location = V3(p); r.scale = (k,) * 3; r.rotation_euler = (0, 0, rz); r.parent = par; return r, r_
def studio(c="#2A8C9C", c2="#0D3F4C", floor="#1F7A88", k=1.0, warm="#FFE2B8", rough=.55):
    KG.room(c, c2, .7, floor, 0, rough); X.light((-1.9, -3.4, 3.2), (0, -.3, .9), 230 * k, warm, 1.5); X.light((2.4, -3.0, 1.9), (0, -.3, .9), 115 * k, "#BFE6FF", 1.4); X.light((.4, 2.4, 2.9), (0, -.2, 1.0), 110 * k, "#FFFFFF", 1.0)
TKK = .92 / TM.W; TOPM = .76      # 卓の外がわの幅 0.92m・天板の高さ 0.76m
def taku_(C=(0, 0, 0), led=(31200, 24300, 18500, 26000), sage=None, top=None, rz=0.0, furui=False, on=True):
    """新しい模型の全自動卓。sage＝山を下げる量（4辺。0＝上がりきった・1＝中）・furui＝初めのころの卓（点数の表示・点棒箱・サイコロのケースが、まだ無い）"""
    top = top or TOPM; assert sum(led) == 100000; r, B = oku_(lambda: TM.build(led, TB_.ji, furui=furui, on=on), V3(C) + V3((0, 0, top - TM.HT * TKK)), TKK, rz); dz = (top - TM.HT * TKK) / TKK; B["ashi"].scale = (1, 1, 1 + dz / 1.04); B["ashi"].location.z = -dz
    for i in range(18): bpy.data.objects.remove(B.pop(f"neji{i}"), do_unlink=True)
    if sage is not None: [setattr(B[f"yama{i}"].location, "z", TM.HT + .004 - s * 2.05 * TM.tt) for i, s in enumerate(sage)]
    return r, B
def isu(i, s, C, back):
    """丸いいす（座る高さは、体の腰に合わせる）"""
    h = HIP_Z - SIT_DROP - .075; p = V3(C) + Rz(s) @ V3((0, -.8 + SHIFT - back, 0)); e = bpy.data.objects.new("isu", None); add(e); w = X.mat("isuW", "#EEF1EF", .4, coat=.4); d = X.mat("isuD", "#1E2A31", .4); [setattr(o, "parent", e) for o in (X.cyl((0, 0, h - .025), .165, .05, w, 48, .02), X.cyl((0, 0, h / 2), .025, h - .04, d, 24), X.cyl((0, 0, .012), .15, .024, d, 48, .008))]; e.location = p; return e
def suwaru(i, s, face="n", hands=None, turn=0.0, nod=0.0, C=(0, 0, 0), back=0.0, tilt=0.0, stool=True, yuka=0.0, ashi=True):
    """卓の席 s に座る。back＝卓からさがる量・tilt＝うしろへのけぞる角度（いすごと）"""
    q = PEOPLE[NM[i]]; p = V3(C) + Rz(s) @ V3((0, -.8 + SHIFT - back, 0)); th = s * math.pi / 2; B = put_person(i, p, th, yuka, 1, None, hands or (V3(q["body"]["R"]["rest"]), None)); fc(i, face); B["head"].rotation_euler[2] = turn; B["head"].rotation_euler[0] += nod; legs(i, ashi); vis(PHONE[i], False); e = isu(i, s, C, back) if stool else None
    if tilt:
        r = RT(i); P0 = V3(r.location) + Matrix.Rotation(th, 3, "Z") @ V3((0, -.8 - .14, -r.location.z)); R = (Matrix.Rotation(th, 3, "Z") @ Matrix.Rotation(tilt, 3, "X")); r.rotation_euler = R.to_euler(); r.location = P0 + R @ (Matrix.Rotation(th, 3, "Z").inverted() @ (V3(p) - V3((.8 * math.sin(th), -.8 * math.cos(th), 0)) + V3((0, 0, yuka - SIT_DROP)) - P0))
        if e: e.rotation_euler = R.to_euler(); e.location = P0 + R @ (Matrix.Rotation(th, 3, "Z").inverted() @ (V3(e.location) - P0))
    return B
def tatsu(i, x, y, face="smile", hands=None, th=FR, turn=0.0, nod=0.0, hop=0.0): stand_(i, x, y, th, face, hands, turn, nod, z=hop - FL); legs(i, True); vis(PHONE[i], False)
def motsu(i, f, side="R", off=(0, .03, .05), k=1.0, rot=(0, 0, 0)):
    """手の場所に、物を付ける（体の座標。前は +y）"""
    r, _ = oku_(f, HAND(i, side) + V3(off), k, 0, RT(i)); r.rotation_euler = rot; return r
def tate(c): return lambda: X.face(c, (0, 0, 0), (0, 1, 0), (0, 0, 1))      # 立てた牌（表が、体の前を向く）
def cam_(loc, tgt, lens, fs=6.0, foc=None): loc, tgt = V3(loc), V3(tgt); cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam_data.lens = lens * WIDE; cam_data.shift_x = cam_data.shift_y = 0; cam_data.dof.focus_distance = ((V3(foc) if foc else tgt) - loc).length; cam_data.dof.aperture_fstop = fs
def hibi(P, m, r=.006): return KG.sen([V3(p) for p in P], r, m)
def tameiki(p, d, u):
    """ため息（白い小さなけむり）"""
    m = X.mat("tameiki", "#FFFFFF", .9, .5); p, d = V3(p), V3(d); [X.tama(p + d * (.05 + .10 * u + .055 * j) + V3((0, 0, .012 * math.sin(j * 2 + u * 5))), (.030 - .005 * j) * min(1, u * 3), m, (1.2, 1, .85)) for j in range(3)]
# ---------------- 全自動卓の50年 ----------------
KOMARU = dict(c="#A85C38", c2="#43200F", floor="#8E4C2E", warm="#FFD0A0")      # 困った場面の色
def ie_(ki="#7A5236"):
    """手積みの家: たたみ・低い卓"""
    KG.room(ki, "#24140C", .7); fz = TOPM - 1.35 * SM / .5; k = SM / .5; oku_(lambda: SK.tatami(), (0, 0, TOPM), k); wd = X.mat("ki_", "#8A5A30", .45, coat=.3); oku_(lambda: (X.box((0, 0, -.16), (4.15, 4.15, .24), wd, bev=.07), X.box((0, 0, -.02), (3.62, 3.62, .06), X.mat("mat_", "#1C7A57", .95), bev=.02), [X.box((sx * 1.75, sy * 1.75, -.8), (.26, .26, 1.1), wd, bev=.04) for sx in (-1, 1) for sy in (-1, 1)]), (0, 0, TOPM), k); return fz
ZABU = ("#3D6E9E", "#C28A2E", "#7A3340", "#6A8E4E")
def agura(s, fz, y=.70):
    """席 s の、ざぶとんと、あぐらの足（無いと、畳から浮いて見える）"""
    M = lambda q: Rz(s) @ V3((-q[0], -q[1], q[2])); zb = X.mat("zabu" + str(s), ZABU[s], .9); pt = X.mat("zubon", "#2B3138", .8); X.box(M((0, y, fz + .022)), (.50, .46, .044), zb, (0, 0, s * math.pi / 2), .02)
    [(X.bou(M((q * .06, y + .03, fz + .090)), M((q * .205, y - .125, fz + .082)), .058, pt, .050), X.tama(M((q * .205, y - .125, fz + .082)), .052, pt), X.bou(M((q * .205, y - .125, fz + .078)), M((-q * .02, y - .18 + .035 * (q + 1), fz + .072)), .048, pt, .040)) for q in (-1, 1)]
def maekagami(i, s, face, hands, lean=.34, yoru=.10, fz=None, **k):
    """低い卓に体を寄せて、前かがみで座る（短い腕でも、手が牌に届く）"""
    B = PEOPLE[NM[i]]["body"]; o = B.get("lean_max"); B["lean_max"] = lean
    try: suwaru(i, s, face, tuple(V3(h) - V3((0, yoru, 0)) for h in hands), back=-yoru, stool=False, ashi=False, **k)
    finally: B.pop("lean_max") if o is None else B.__setitem__("lean_max", o)
    agura(s, fz, .70 - yoru)
def k_te(u):
    """手で混ぜて → 手で積む（言葉に合わせて、絵を替える）。4人とも、体ごと卓を囲む（腕だけを長くのばさない。2026-12-26 ユーザーの指定）"""
    fz = ie_(); K = SM; w = X.TW * K; h = X.TT * K; cu = SK.TE_CUT
    if u < cu:      # 牌も手も、home_sim.py の物理計算の道
        import home_sim as HS; PP, QQ, _ = KG.butsuri(arg("--home", "")); f = u / cu * (len(PP) - 1); t = f / 30; P, Q = KG.koma_(PP, QQ, f); [SK.oku(SK.C34[i // 4], V3([float(v) for v in P[i]]) + V3((0, 0, TOPM - (HS.TOP if P[i][2] > .5 else 0))), Q[i], K) for i in range(136)]
        for i in range(4): hs = [TB(x, y, TOPM + .062 + .006 * math.sin(t * 19 + i * 2 + q)) for q, (x, y) in enumerate((HS.hand(i, 1, t), HS.hand(i, -1, t)))]; maekagami(i, i, ("smile", "n", "joy", "smile")[i], hs, fz=fz, lean=(.05, .20, .14, .20)[i], yoru=(-.06, .13, .15, .13)[i], nod=.10 + .03 * math.sin(t * 5 + i), turn=.05 * math.sin(t * 3 + i * 2))
        X.light((-1.6, -1.8, 3.0), (0, 0, .85), 150, "#FFDDA8", .9); X.light((1.6, 1.2, 2.8), (0, 0, .85), 80, "#FFE8C8", 1.1); cam_(*MAZEC)
    else:      # 奥の人が、17枚の列を両手ではさんで持ち上げ、もう1列の上に乗せる
        v = (u - cu) / (1 - cu); q = ease(sg(v, .10, .72)); z = lerp_(0, h, ease(min(1, q * 2.2))) + .016 * math.sin(math.pi * q); y1 = .285; y = lerp_(y1 - .050, y1, ease(sg(q, .15, .90))); G = lambda i, yy, zz, n: setattr(X.tile("z5", ((i - 8) * w * 1.01, yy, TOPM + .001 + h / 2 + zz), (math.pi, 0, 0), K), "name", n)
        [(G(i, y1, 0, f"sita{i}"), G(i, y, z, f"ue{i}")) for i in range(17)]
        for s_, ns in ((1, (17, 9)), (3, (17, 17)), (0, (17, 17))): Rm = Matrix.Rotation(s_ * math.pi / 2, 3, "Z"); [X.tile("z5", Rm @ V3(((i - 8) * w * 1.01, -.285, TOPM + .001 + h * (j + .5))), (math.pi, 0, s_ * math.pi / 2), K) for j, n in enumerate(ns) for i in range(n)]
        e_ = 8.5 * w + .020; maekagami(2, 2, "smile", (TB(e_, -y - .012, TOPM + h + z + .012), TB(-e_, -y - .012, TOPM + h + z + .012)), fz=fz, yoru=.12, nod=.10)
        for i in (1, 3): r_ = .010 * math.sin(v * 7 + i); maekagami(i, i, "n", (TB(.12, -.33 + r_, TOPM + .070), TB(-.12, -.33 - r_, TOPM + .070)), fz=fz, yoru=.08, nod=.10)
        X.light((-1.6, -2.4, 2.6), (0, .1, .85), 135, "#FFDDA8", .9); X.light((1.8, -1.8, 1.7), (0, .1, .85), 62, "#FFE8C8", 1.1); X.light((.3, 1.9, 2.2), (0, .3, 1.0), 70, "#FFC98A", .9); cam_(*TSUMC)
MAZEC = ((.10, -1.62, 3.05), (0, -.05, .78), 76, 7); TSUMC = ((.12, -2.30, 2.05), (0, .16, .80), 68, 6)
def k_te_ng(u):
    """手積みの時代: 1人だけ、赤く光る牌をえらんで積む"""
    fz = ie_()
    K = SM; w = X.TW * K; h = X.TT * K; rd = random.Random(4); red = X.mat("akahi", "#FF2E1E", .4, 5); AK = {(6, 1), (8, 1), (10, 1)}
    for i in range(17):
        for j in range(2):
            if j == 1 and i > 11: continue
            p = V3(((i - 8) * w * 1.01, .262, TOPM + h * (j + .5))); o = X.tile("z7", p, (math.pi, 0, 0), K)
            if (i, j) in AK: X.box(p, (w * 1.04, X.TL * K * 1.03, h * 1.05), KG.glass("akag", "#FF5A40", .85, .1), bev=.002); [hibi([(p.x + sx * w * .5, p.y - X.TL * K * .52, p.z + sz * h * .5) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], red, .0014)]
    for i in range(46): a, r = rd.uniform(0, math.tau), .20 * rd.random() ** .5; X.tile("z5", (r * math.cos(a), -.06 + r * .75 * math.sin(a), TOPM + h * .5 + (h if rd.random() < .3 else 0)), (math.pi, 0, rd.uniform(0, 6)), K)
    q = ease(min(1, u * 1.3)); hx = (12 - 8) * w; H = V3((-hx, -.8 + .8 + (-.262 + .0) , 0)); tp = V3((hx, .262, TOPM + .020 + h * 1.5 + .10 * (1 - q))); B0 = suwaru(2, 2, "smile", (TB(.16, -.30, TOPM + .05), TB(-hx - .004, -.262 - .035, TOPM + h * 2 + .050 + .10 * (1 - q))), turn=.20, nod=.02, stool=False, yuka=0.0, ashi=False)
    agura(2, fz)
    o = X.tile("z7", tp, (math.radians(62), 0, 0), K * 1.5); X.point(tp + V3((0, -.06, .03)), 1.2, "#FF4A30", .02); [hibi([tp + V3((math.cos(a) * r, -.02, math.sin(a) * r)) for r in (.055, .075)], red, .0018) for a in [math.tau * t / 10 for t in range(10)]]
    for i in (1, 3): maekagami(i, i, "n", tuple(TB(g * .085, -.30 + .010 * math.sin(u * 9 + g), TOPM + .055 + .008 * math.sin(u * 11 + g)) for g in (1, -1)), fz=fz, yoru=.08, nod=.12)      # 何も知らずに積んでいる、左右の人
    X.light((-1.6, -2.4, 2.6), (0, .1, .85), 135, "#FFDDA8", .9); X.light((1.8, -1.8, 1.7), (0, .1, .85), 62, "#FFE8C8", 1.1); X.light((.3, 1.9, 2.2), (0, .3, 1.0), 70, "#FFC98A", .9); cam_((.10, -1.95, 1.62), (.0, .20, .95), 58, 5)
def handai(C=(0, 0, 0)):      # 半自動卓（木のわく・緑の布）
    def f(): X.box((0, 0, -.06), (3.5, 3.5, .12), X.mat("mat2", "#15724F", .95), bev=.01); SK.fuchi4(1.72, .28, X.mat("aka70", "#7A2A22", .35, coat=.5)); X.box((0, 0, -.55), (3.0, 3.0, .85), X.mat("dk70", "#3A221A", .5), bev=.08); X.box((0, 0, -2.0), (.7, .7, 2.6), X.mat("dk71", "#241612", .5), bev=.05); X.box((0, 0, -3.35), (2.3, 2.3, .16), X.mat("dk71", "#241612", .5), bev=.05); X.tama((1.45, -2.02, .10), .06, X.mat("lampG", "#5CF0A0", .4, 7))
    oku_(f, V3(C) + V3((0, 0, TOPM)), .22)
def k_han_ng(u):
    """半自動卓: 混ぜるのは機械。積むのは、まだ手"""
    studio(**KOMARU); handai(); K = SM; w, l, h = X.TW * K, X.TL * K, X.TT * K; rd = random.Random(7)
    for s, n1, n2 in ((0, 9, 4), (1, 11, 6), (2, 10, 5), (3, 12, 7)):
        for i in range(17):
            for j in range(2):
                if i < (n1 if j == 0 else n2): o = X.tile("z5", Rz(s) @ V3(((i - 8) * w * 1.01, -.262, 0)) + V3((0, 0, TOPM + h * (j + .5))), (math.pi, 0, s * math.pi / 2), K)
    for i in range(58): a, r = i * 2.4, .023 * math.sqrt(i + 1); X.tile("z5", (r * math.cos(a), r * math.sin(a), TOPM + h * .5), (math.pi, 0, a * 1.7), K)
    y = .012 * math.sin(u * 8)
    for i, s in ((1, 1), (2, 2), (3, 3)): suwaru(i, s, "worry", (TB(.075, -.285, TOPM + .055 + y), TB(-.075, -.285, TOPM + .055 - y)), nod=.10 + .05 * math.sin(u * 3), turn=(.0, .25, .0, -.25)[s])
    for i in (1, 2, 3): bpy.context.view_layer.update(); hd = PEOPLE[NM[i]]["body"]["head"]; M = hd.matrix_world; d = (M.to_3x3() @ V3((0, 1, 0))).normalized(); tameiki(M.translation + (V3((.150, -.150, -.045)) if i == 2 else d * .16 + V3((0, 0, .02))), V3((1.0, -.25, -.05)) if i == 2 else d + V3((0, 0, -.25)), min(1, u * 1.2))      # まん中の人は、口のわきから横へ（正面へ出すと、鼻に重なる）
    cam_((.05, -3.05, 2.05), (0, .08, .84), 56, 7)
def k_zen(u):
    """初めての全自動卓: 山が、光といっしょに上がってくる。3人が、いすごとのけぞる"""
    studio(k=.9); q = ease(sg(u, .12, .62)); r, B = taku_(sage=[1 - ease(sg(u, .12 + .05 * i, .60 + .05 * i)) for i in range(4)], furui=True)
    c = X.mat("beamA", "#FFE9A8", .5, 1.0); b = c.node_tree.nodes["Principled BSDF"].inputs; b["Alpha"].default_value = .035; e_ = math.sin(math.pi * min(1, u * 1.05)) ** .5
    for s in range(4):
        R = Rz(s); [X.box(R @ V3((0, -.262 + y, TOPM + .004)), (.45, .0045, .003), X.mat("fuchiH", "#FFE27A", .4, 5), (0, 0, s * math.pi / 2), 0) for y in (-.026, .026)]; [X.box(R @ V3((0, -.262 + y, TOPM + .06 * (1 + e_))), (.45, .003, .12 * (1 + e_)), c, (0, 0, s * math.pi / 2), 0) for y in (-.024, .024) if s != 2]; X.point(R @ V3((0, -.262, TOPM + .10)), .75 * e_, "#FFD98A", .08)
    rd = random.Random(3); m = X.mat("kira", "#FFF3C8", .4, 8); [X.tama((rd.uniform(-.34, .34), rd.uniform(-.34, .34), TOPM + .04 + ((rd.random() + u * .8) % 1) * .34), rd.uniform(.0025, .006), m) for _ in range(70)]
    n = ease(sg(u, .25, .48)); up = lambda a: (V3((.30 + .02 * math.sin(u * 20 + a), -.70, 1.42)), V3((-.30 - .02 * math.sin(u * 20 + a), -.70, 1.42)))
    for i, s in ((1, 1), (2, 2), (3, 3)): B_ = PEOPLE[NM[i]]["body"]; h0 = (V3(B_["R"]["rest"]), V3(B_["L"]["rest"])); h1 = up(i) if i != 2 else (TB(.20, -.425, TOPM + .030), TB(-.20, -.425, TOPM + .030)); suwaru(i, s, "wow" if u > .22 else "n", tuple(a.lerp(b_, n) for a, b_ in zip(h0, h1)), back=(.12 if i != 2 else 0) * n, tilt=(.26 if i != 2 else -.13) * n, nod=(-.06 if i != 2 else .12) * n, yuka=0 if i != 2 else -.03, ashi=i != 2)      # まん中の人は、卓に手をついて身を乗り出す（うしろへ倒すと、立って見える）
    cam_((.16, -3.2, 2.25), (0, .10, .92), 52, 7)
TEN_CUT = .452      # 「点数が、」の頭で、表示の寄りに変える
def k_ten(u):
    """点数が、数字で出る卓。「今、何点？」と聞こうとした口が、開いたまま止まる → 手前の、赤い数字に寄る"""
    studio(); on = u >= TEN_CUT; taku_(led=(24300, 31200, 18500, 26000), on=on); fl = max(0, 1 - (u - TEN_CUT) / .10) if on else 0
    if on: X.point((0, -.66, .90), .5 + 1.6 * fl, "#FF7A4A", .06)
    if not on: suwaru(1, 1, "smile", None, turn=.45, nod=.12); suwaru(2, 2, "wow" if u > .30 else "smile", (TB(.13, -.40, TOPM + .20), None), nod=.05); suwaru(3, 3, "smile", None, turn=-.45, nod=.12); cam_((.20, -2.75, 1.40), (0, -.10, .84), 51, 7); return
    q = ease(min(1, (u - TEN_CUT) / (1 - TEN_CUT)))
    X.light((-.6, -1.6, 1.7), (0, -.5, .72), 12, "#FFE2B8", .5); cam_((0, -1.34 + .10 * q, 1.42 - .07 * q), (0, -.505, .700), 104, 6, (0, -.505, .72))      # 表示が、画面の幅の7割
HAI_CUT = .545      # 「4枚ずつ、」の頭で、手もとの寄りに変える
def _tori(v):
    """4枚（2枚・2段）を、つかんで持ってくる。自分の前には、もう8枚"""
    studio(**KOMARU, k=.42); r, B = taku_(); K = SM; w, l, h = X.TW * K, X.TL * K, X.TT * K; [bpy.data.objects.remove(o, do_unlink=True) for i in range(4) for o in list(B[f"yama{i}"].children_recursive)]
    for i in range(9): [X.tile("z5", (-.262 + i * w * 1.01, .150, TOPM + h * (j + .5)), (math.pi, 0, 0), K) for j in range(2)]      # 奥の山（右のほうは、もう取った）
    for k, c in enumerate(("m2", "m3", "p4", "p5", "s3", "s7", "z1", "z6")): X.tile(c, (-.150 + k * w * 1.02, -.190, TOPM + l / 2), (math.pi / 2 - .22, 0, 0), K)
    q0 = ease(min(1, v / .26)); q1 = ease(min(1, max(0, (v - .34) / .58))); x0 = -.262 + 9.5 * w * 1.01; P0 = V3((x0, .150, TOPM)); P1 = V3((.105, -.085, TOPM + .085)); P = P0.lerp(P1, q1) + V3((0, 0, .055 * math.sin(math.pi * q1)))
    for a in (0, 1): [X.tile("z5", P + V3(((a - .5) * w * 1.01, 0, h * (j + .5))), (math.pi, 0, 0), K) for j in range(2)]
    H = P + V3((.066, -.036, h * 2 + .006 + .10 * (1 - q0))); SK.te2(H, math.pi + .95, .140, SK.SODE[0], 1, .10, 4.4, .75)
    X.light((-.5, -.9, 1.7), (0, .0, .78), 8, "#FFE2B8", .5); cam_((-.04, -.98, 1.50), (-.02, .005, .770), 96, 6)
def k_hai_ng(u):
    """配牌は、まだ手で。時計の針が、どんどん回る → 4枚ずつ取る手もとに寄る"""
    if u >= HAI_CUT: return _tori((u - HAI_CUT) / (1 - HAI_CUT))
    studio(**KOMARU); r, B = taku_(); K = SM; w, l, h = X.TW * K, X.TL * K, X.TT * K; [bpy.data.objects.remove(o, do_unlink=True) for i in (0, 1) for o in list(B[f"yama{i}"].children_recursive) if o.type == "MESH" and (i == 0 or o.matrix_local.translation.x < .1)]
    for i, s, n in ((1, 1, 8), (2, 2, 4), (3, 3, 8)):
        [X.tile("z5", Rz(s) @ V3(((j - 5) * w, -.375, 0)) + V3((0, 0, TOPM + l / 2)), (math.pi / 2, 0, s * math.pi / 2 + math.pi), K) for j in range(n)]; up = .06 + .05 * abs(math.sin(u * 7 + i)); H = TB(.10, -.27, TOPM + .05 + up) if i != 3 else TB(.14, -.33, TOPM + .20)
        suwaru(i, s, "n" if i == 1 else "worry", (H, None), turn={1: .15, 2: 0, 3: -.30}[i], nod=.10 if i != 3 else -.03)
        if i != 3: P = V3((0, 0, TOPM)) + Rz(s) @ V3((.10, -.235, .035 + up - .02)); [X.tile("z5", P + Rz(s) @ V3(((a - .5) * w, 0, b * h)), (math.pi, 0, s * math.pi / 2), K) for a in (0, 1) for b in (0, 1)]
    oku_(lambda: SK.tokei((0, 0, 0), 1.0, u * 2.6, .30 + u * .22), (0, 1.35, 1.78), .27); m = X.mat("mawaru", "#FFB040", .5, 4); [hibi([(math.sin(a) * .325, 1.32, 1.78 + math.cos(a) * .325) for a in np.linspace(a0 + u * 9, a0 + u * 9 + 1.6, 18)], m, .006) for a0 in (0, math.pi)]
    cam_((.05, -3.15, 2.0), (0, .20, 1.05), 50, 8)
def kami4(C, k=1.0):      # 手書きのスコア表と、えんぴつ・消しゴムのかす
    for j, (x, y, a) in enumerate(((-.10, .02, 7), (.12, -.03, -9))): o = bpy.data.objects.new(f"ks4{j}", me_); add(o); o.location = V3(C) + V3((x * k, y * k, .004 + j * .002)); o.rotation_euler = (0, 0, math.radians(a)); o.scale = (.95 * k,) * 3
    rd = random.Random(3); [X.tama(V3(C) + V3((rd.uniform(-.2, .2), rd.uniform(-.13, .13), .008)), .004, X.mat("kasu", "#3A3F42", .9), (1.8, .8, .6)) for _ in range(16)]
def enpitsu(): X.bou((0, 0, -.05), (0, 0, .085), .0065, X.mat("enp", "#F0A21C", .4, coat=.3)); X.bou((0, 0, -.072), (0, 0, -.05), .0012, X.mat("enp2", "#E9CFA0", .7), .0065); X.tama((0, 0, .09), .0068, X.mat("enp3", "#D8322B", .5))
def k_nokoru(u):
    """できあがった卓のわきで、4人が紙とえんぴつを囲む。卓のほうが、手伝いたそうに光る"""
    studio(**KOMARU); taku_((0, .72, 0), rz=.10); g = .5 + .5 * math.sin(u * 14); X.point((0, .10, .72), 5 * g, "#7FE3FF", .12); m = X.mat("tetsudai", "#7FE3FF", .5, 5); [hibi([(s * (.52 + .045 * j), .24, .80 + .10 * math.cos(a) + .02 * j) for a in np.linspace(0, math.pi, 10)], m, .005) for s in (-1, 1) for j in range(2)] if g > .4 else None
    Y = -1.02; X.box((0, Y, .47), (.92, .50, .035), X.mat("tsukue", "#C99A62", .5, coat=.2), bev=.01); [X.bou((x, y, 0), (x, y, .46), .014, X.mat("isuD", "#1E2A31", .4)) for x in (-.41, .41) for y in (Y - .20, Y + .20)]; kami4((0, Y - .02, .488), 1.15)
    for i, x, y, th, f, h in ((0, -.62, -.64, -.42, "worry", 1), (1, -.21, -.46, -.12, "worry", 0), (2, .21, -.46, .12, "worry", 0), (3, .62, -.64, .42, "worry", 1)):
        w = .015 * math.sin(u * 16 + i); H = (V3((.07 + w, -.53, 1.02)), V3((-.13, -.60, 1.00))) if h else (V3((.10, -.56, 1.30)), STAND[1]) if i == 1 else (STAND[0], V3((-.08, -.55, 1.32))); tatsu(i, x, y, f, H, FR + th, nod=.24)
        if h: motsu(i, enpitsu, "R", (0, .035, .02), 1.0, (-.5, .3, 0))
    cam_((.0, -4.1, 2.32), (0, -.36, .76), 60, 8)
def narabu4(H, F=("smile", "joy", "smile", "joy"), turn=(0, 0, 0, 0), nod=(0, 0, 0, 0), y=-.28, u=0.0, W_=(-.87, -.29, .29, .87)): [tatsu(i, x, y - .10 * (abs(x) > .5), F[j], H[j], FR + x * .16, turn[j], nod[j], hop=max(0, .035 * min(1, u * 5) * math.sin(u * 9 + j * 1.7))) for j, (i, x) in enumerate(zip((0, 1, 2, 3), W_))]
FURU = lambda s, a: V3((s * (.25 + .035 * math.sin(a)), -.74, 1.45))
def k_owari(u):
    """締め: できあがった卓を囲んで、4人が笑う。牌が1枚、卓に着地する"""
    studio(k=1.05); C = V3((0, -1.16, 0)); T_ = .56; taku_(C, top=T_); a = u * 24; narabu4(((FURU(1, a), L0), (FURU(1, a + 1), FURU(-1, a)), (FURU(1, a + 2), FURU(-1, a + 1)), (R0, FURU(-1, a + 2))), u=u); t = min(1, u / .22); z = .55 * (1 - t * t) + .06 * abs(math.sin(math.pi * min(1, max(0, (u - .22) / .10)))); o = X.tile("z7", C + V3((.22, -.13, T_ + X.TT * SM * .75 + z)), (.8 * (1 - t), .5 * (1 - t), .4), SM * 1.5); cam_((.0, -5.6, 1.95), (0, -.70, 1.06), 74, 8)
def k_hai_owari(u):
    """締め: 牌を手に、4人が笑う。白を引いた人だけ、牌をじっと見ている"""
    studio(k=1.05); C = V3((0, -1.16, 0)); T_ = .56; taku_(C, top=T_); H = V3((.13, -.60, 1.20)); a = u * 10; J = V3((.22 + .015 * math.sin(a), -.70, 1.38)); narabu4(((J, L0), (J, L0), (H, L0), (J, L0)), ("smile", "joy", "n", "joy"), (0, 0, -.10, 0), (0, 0, .16, 0), u=max(0, u - .2))
    for i, c, o_ in ((0, "s1", (0, .03, .055)), (1, "m5r", (0, .03, .055)), (3, "p1", (0, .03, .055))): motsu(i, tate(c), "R", o_, SM * 3.0)
    r = motsu(2, tate("z5"), "R", (0, .045, .05), SM * 3.0); cam_((.0, -5.6, 1.95), (0, -.70, 1.06), 74, 8)
def k_tenbo_owari(u):
    """締め: 点棒を箱へ流しこんで、4人が笑う。最後の1本が、ふちに引っかかる"""
    studio(k=1.05); C = V3((0, -1.16, 0)); T_ = .56; taku_(C, top=T_); k = .33; bz = T_ + .035; oku_(lambda: TB_.hako((0, 0, .08)), C + V3((0, -.02, T_)), k); rd = random.Random(5); V = (10000, 5000, 5000, 1000, 1000, 1000, 1000, 500, 100, 100, 100, 100, 100) * 2
    for j, v in enumerate(V): oku_(lambda: TB_.bo(v, (0, 0, 0), 1.0), C + V3((rd.uniform(-.045, .045), rd.uniform(-.09, .09), bz + .012 * (j // 5) + .004)), k * .95, rd.uniform(-.35, .35))
    for j in range(12):      # 手から、流れ落ちてくる
        q = (j / 12 + u * 1.6) % 1; s = -1 if j % 2 else 1; p = C + V3((s * lerp_(.36, .05, q), -.10 + .08 * q, T_ + .19 - .13 * q * q)); e, _ = oku_(lambda: TB_.bo(V[j], (0, 0, 0), 1.0), p, k * .72 * min(1, 8 * q, 8 * (1 - q))); e.rotation_euler = (q * 2 + j, (.35 + q * .6) * s, .3 * s)
    e, _ = oku_(lambda: TB_.bo(1000, (0, 0, 0), 1.0), C + V3((-.215, -.10, T_ + .125)), k * .95); e.rotation_euler = (0, -.75, .2)
    a = u * 12; J = V3((.10, -.50, 1.16 + .02 * math.sin(a))); J2 = V3((-.10, -.50, 1.16 - .02 * math.sin(a))); narabu4(((FURU(1, a * 2), L0), (J, J2), (J, J2), (R0, FURU(-1, a * 2))), ("joy", "smile", "smile", "joy"), u=0); [motsu(i, lambda v=v: TB_.bo(v, (0, 0, 0), 1.0), sd, (0, .03, .05), .30, (math.pi / 2, .5, 0)) for i, sd, v in ((0, "R", 10000), (3, "L", 5000))]; cam_((.0, -5.6, 1.95), (0, -.70, 1.06), 74, 8)
def lerp_(a, b, k): return a + (b - a) * k
BA = {"shinka.te": k_te, "shinka.te_ng": k_te_ng, "shinka.han_ng": k_han_ng, "shinka.zen": k_zen, "shinka.ten": k_ten, "shinka.hai_ng": k_hai_ng, "shinka.nokoru": k_nokoru, "shinka.owari": k_owari, "hai.owari": k_hai_owari, "tenbo.owari": k_tenbo_owari}
U0 = {"shinka.ten": .75, "shinka.hai_ng": .85, "shinka.zen": .5, "shinka.han_ng": .7, "shinka.te_ng": .6, "shinka.nokoru": .11}; W0 = sc.world
def kesu():
    """前のコマの物を、全部消す"""
    [bpy.data.objects.remove(o, do_unlink=True) for o in [o for o in bpy.data.objects if o.name not in MOTO]]
    no = {m.name for m in X._T.values()} | MESH0; X._MC.clear(); [bpy.data.meshes.remove(m) for m in [m for m in bpy.data.meshes if m.users == 0 and m.name not in no and not m.name.startswith("wa0")]]; [bpy.data.curves.remove(c) for c in [c for c in bpy.data.curves if c.users == 0 and c.name not in CURVE0]]
def haichi(nm, u):
    """場面 nm の u（0〜1）の形にする"""
    kesu(); [bpy.data.worlds.remove(w_) for w_ in [w_ for w_ in bpy.data.worlds if w_.name.startswith("W") and w_ is not W0 and w_ is not sc.world]]; vis(IE_O, False)
    for i in range(8): r = RT(i); r.scale = (1, 1, 1); legs(i, True); put_person(i, V3((0, 0, 0)), 0, 0, 0); r.location = (0, 0, -60); fc(i, "n"); vis(PHONE[i], False); vis(CARRY[i], False); vis(HACHI[i], False)
    [vis(L, False) for L in HOMEB]
    BA[nm](u); sc.view_settings.exposure = 0; bpy.context.view_layer.update(); bodies_check(PEOPLE)
if arg("--tl", ""):      # 動き: --video <hai|tenbo|shinka> --tl <表>。機械の場面と同じ道具（kagaku3d.py の ugokasu）で、人の場面のコマだけを描く
    vd = arg("--video", ""); KG.OUT = OUT; KG.KIRI.update(te=SK.TE_CUT, ten=TEN_CUT, hai_ng=HAI_CUT); KG.ugokasu(lambda k, u: haichi(f"{vd}.{'owari' if k == 'ap_end' else k}", u), {q.split(".")[1].replace("owari", "ap_end") for q in BA if q.startswith(vd + ".")}, heads_); sys.exit(0)
for q_ in (arg("--frames", "") or ",".join(BA)).split(","):
    nm, u_ = (q_.split("@") + [None])[:2]; t0 = time.time(); haichi(nm, float(u_) if u_ else U0.get(nm, .5)); fp = os.path.join(OUT, q_.replace(".", "_", 1).replace("@", "_") + ".png"); json.dump(heads_(), open(fp[:-4] + ".json", "w")); r_.filepath = fp; bpy.ops.render.render(write_still=True); print("STILL", q_, round(time.time() - t0), flush=True)

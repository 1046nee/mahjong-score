# -*- coding: utf-8 -*-
"""「チップありの麻雀」の人（hitoire.py --video chiptaku が読む）。場面は chiptaku3d.py。自分（席0＝もも）の目で見る絵: 自分は手だけ・右＝たくみ・向かい＝れん・左＝ひなた。作りは suwaru_hito.py と同じ"""
_x = open(os.path.join(_D, "suwaru_hito.py"), encoding="utf-8").read(); assert _x.count('yomu("suwaru3d")') == 1; _x = _x.replace('yomu("suwaru3d")', 'yomu("chiptaku3d")'); exec(compile(_x[:_x.index('HITO.update(')], "suwaru_hito.py", "exec"))
V4 = lambda k, j, d: SW.V_(k, j, d) / SW.L_(k)
def kao(k, u):
    if k == "op": return ("n",) * 4 if u < V4(k, 1, 1.1) else ("n", "worry", "wow", "worry")
    if k in ("tumo", "yaku"): return ("n", "worry", "worry", "worry") if u < .75 or k == "tumo" else ("n", "wow", "wow", "wow")
    if k == "ron": return ("n", "smile", "worry", "joy")
    if k == "lasu": return ("n", "n", "worry" if u < V4(k, 2, 1.8) else "joy", "n")
    if k == "owari": return ("n", "worry", "joy", "worry")
    if k == "dare": return ("n", "joy", "joy", "smile") if u < V4(k, 2, 2.08) else ("n", "worry", "worry", "worry")
    if k == "ap_rank" and u >= SW.RK_: return ("n", "joy", "joy", "joy")
    return ("n", "smile", "smile", "smile")
def suwari(k):
    def f(u):
        q = [max([0.0] + [KG.cl(((SW.Rz(-s * math.pi / 2) @ V3(p)).y + 4.05) / 1.5) for s_, sd, p, par in TE_L if s_ == s]) for s in range(4)]; z = k == "dare" and u >= V4(k, 2, 2.08); return dict(seki=() if SW.ZEN[0] < 0 or k == "bai" else (1, 2, 3), kao=kao(k, u), lean=[.03 + .04 * x for x in q], yoru=[.02 + .02 * x for x in q], nod=[.06 + .05 * x + (.03 * math.sin(u * 9 + s)) for s, x in enumerate(q)], tilt=[0.0, .18, -.16, -.18] if z else 0.0)
    return f
HITO.update({k: suwari(k) for k in SW.SH})
# ================= 表彰台（2027-01-02 ユーザーの指定） =================
KIN_ = lambda: X.mat("kinH", "#E9B53A", .25, metal=.85)
def noseru(oya, f):
    """f() が作った物を、体の部品 oya（頭など）に付ける（部品の中の座標。頭は 半径 .115）"""
    a = {o.name for o in bpy.data.objects}; f()
    for o in [o for o in bpy.data.objects if o.name not in a and o.parent is None]: o.parent = oya
def chip1(p, r, rot=(0, 0, 0), n="hc"):
    o = add(bpy.data.objects.new(n, SW._chipme())); o.location = V3(p); o.scale = (r / SW.CR,) * 3; o.rotation_euler = rot; return o
def boh(v, p, k, rot, f=1.9): return SW.bo(v, V3(p), k, rot, f=f)
def dai_(x, h, tx, c, w=.565, y=-.30):
    """表彰台の1段（前に、何の1位かの字）"""
    X.box((x, y, h / 2), (w - .012, .52, h), X.mat("dai" + c, c, .45), bev=.02); X.box((x, y, h - .012), (w + .012, .54, .03), KIN_(), bev=.008); a, b = tx
    for s_, z, d in ((a, .115, .095), (b, .100, -.045)): o = SW.TB.ji(s_, (x, y - .266, h / 2 + d * min(1, h / .34)), z * 2.0 * min(1, h / .30), "#FFFFFF", .3, (math.pi / 2, 0, 0)); o.name = "daj" + s_ + a
def k_chip(q):
    """チップ1位: チップの王かん・首かざり・大きなチップ"""
    B = PEOPLE[NM[2]]["body"]; noseru(B["head"], lambda: [chip1((.112 * math.sin(a) * q, .112 * math.cos(a) * q, .092 + .008 * (j % 2)), .046 * q, (-math.pi / 2, 0, -a), f"okan{j}") for j, a in enumerate([math.tau * j / 10 for j in range(10)])])
    bpy.context.view_layer.update(); h = B["head"].matrix_world.translation; [chip1(h + V3((.150 * math.sin(a), -.030 - .125 * math.cos(a) , -.205 - .060 * math.cos(a))), .036 * q, (math.pi / 2 - .5, 0, .55 * math.sin(a)), f"kubi{j}") for j, a in enumerate([(j - 4) * .36 for j in range(9)])]
    motsu(2, lambda: chip1((0, 0, 0), .165 * q, (math.pi / 2, 0, 0), "dekachip"), "L", (0, .03, .15), 1.0)
def k_ten(q):
    """スコア1位: 点棒の王かんと、大きな点棒の花束"""
    B = PEOPLE[NM[1]]["body"]; V = (10000, 5000, 1000, 500, 100); noseru(B["head"], lambda: [boh(V[j % 5], (.118 * math.sin(a), .118 * math.cos(a), .120), .125 * q, (0, math.pi / 2, -a + math.pi / 2), 1.5) for j, a in enumerate([math.tau * j / 9 for j in range(9)])])
    def taba():
        for j, v in enumerate((100, 10000, 5000, 1000, 500)): a = (j - 2) * .26; o = boh(v, (math.sin(a) * .20, .014 * (j % 2), math.cos(a) * .20 + .03), .44 * q, (0, -math.pi / 2 + a, 0), 1.7)
        X.cyl((0, .005, -.02), .030 * q, .11, X.mat("ribA", "#C8322B", .5), 24)
    motsu(1, taba, "R", (0, .03, .03), 1.0)
def k_sogo(q, x, hp):
    """総合1位: 金の王かん・赤いマント・チップと点棒が入ったトロフィー"""
    B = PEOPLE[NM[0]]["body"]; g = KIN_()
    def okan():
        X.cyl((0, 0, .104), .102 * q, .040, g, 48, .003)
        for j in range(7): a = math.tau * j / 7; d = V3((math.sin(a), math.cos(a), 0)); X.cyl(d * .094 * q + V3((0, 0, .145)), .026 * q, .058, g, 4, 0, .002); X.tama(d * .094 * q + V3((0, 0, .178)), .0105 * q, X.mat("tamaH" + "rg"[j % 2], ("#D8322B", "#2F8F5E")[j % 2], .2, coat=.6))
    noseru(B["head"], okan); bpy.context.view_layer.update(); h = B["head"].matrix_world.translation; n, m = 28, 9; V, F = [], []
    for j in range(m):
        w = j / (m - 1); z = lerp_(h.z - .165, hp + .05, w); r_ = lerp_(.150, .285, w ** .8) * (.3 + .7 * q)
        for i_ in range(n): a = lerp_(-.10, math.pi + .10, i_ / (n - 1)); rr = r_ * (1 + .035 * w * math.sin(i_ * 1.55)); V.append((x + rr * math.cos(a), h.y + .035 + rr * .78 * math.sin(a), z))
    F = [(j * n + i_, j * n + i_ + 1, (j + 1) * n + i_ + 1, (j + 1) * n + i_) for j in range(m - 1) for i_ in range(n - 1)]; me = bpy.data.meshes.new("manto"); me.from_pydata(V, [], F); me.materials.append(X.mat("mantoA", "#B8202A", .6)); [setattr(f_, "use_smooth", True) for f_ in me.polygons]; o = add(bpy.data.objects.new("manto", me)); md = o.modifiers.new("t", "SOLIDIFY"); md.thickness = .012
    w_ = X.mat("fur", "#FBF6EA", .95); [setattr(X.tama((x + .152 * math.cos(a), h.y + .03 + .125 * math.sin(a), h.z - .172), .040 * q, w_), "name", f"fur{k}") for k, a in enumerate([-.5 + (math.pi + 1.0) * k / 13 for k in range(14)])]; [setattr(X.tama((V[(m - 1) * n + i_][0], V[(m - 1) * n + i_][1], hp + .055), .030 * q, w_), "name", f"fus{i_}") for i_ in range(0, n, 2)]
    def cup():
        X.cyl((0, 0, -.145), .062, .05, X.mat("daiK", "#2A1C18", .3), 32, .006); X.cyl((0, 0, -.105), .020, .05, g, 24); [X.cyl((0, 0, -.075 + .018 * k), r1, .019, g, 40, 0, r2) for k, (r1, r2) in enumerate(((.030, .062), (.062, .082), (.082, .093), (.093, .099), (.099, .102), (.102, .104), (.104, .104)))]
        for s_ in (-1, 1): KG.sen([V3((s_ * (.100 + .048 * math.sin(math.pi * k / 10)), 0, .045 - .100 * k / 10)) for k in range(11)], .009, g)
        [boh(v, (-.050 + .025 * k, .0, .095 + .012 * (k % 2)), .17, (0, -math.pi / 2 + .22 * (k - 1.5), 0), 1.6) for k, v in enumerate((10000, 5000, 1000))]; chip1((.050, -.010, .085), .046, (math.pi / 2, 0, .2), "cupc")
    motsu(0, cup, "R", (-.115, .06, .10), max(.02, q))
nm_ = lambda u: min(1.0, max(0.0, u)) ** 2 * (3 - 2 * min(1.0, max(0.0, u)))
DX = {1: -.44, 0: .13, 2: .70}; DH = {1: .24, 0: .42, 2: .24}
def hyosho(u, t3, end=False):
    """t3＝スコア・チップ・総合の、呼ばれてからの秒"""
    studio(c="#2F98A8" if end else "#3A5FA8", c2="#17606E" if end else "#16264E", floor="#1F7A88" if end else "#2A4684", k=1.0); q = [POP(v, .22) for v in t3]; a = u * 24
    dai_(DX[1], DH[1], ("スコア", "1位"), "#2F6FC0"); dai_(DX[0], DH[0], ("総合", "1位"), "#C2481E"); dai_(DX[2], DH[2], ("チップ", "1位"), "#B3262E"); hop = lambda v: .07 * abs(math.sin(math.pi * min(1, max(0, v) / .36))); p = .05 * abs(math.sin(a * .8))
    tatsu(1, DX[1], -.30, "joy" if t3[0] > 0 else "smile", (MOTU(1, a) if t3[0] > 0 else R0, L0), FR + .08, hop=DH[1] + .01 + hop(t3[0])); tatsu(2, DX[2], -.30, "joy" if t3[1] > 0 else "smile", (R0, MOTU(-1, a + 1) if t3[1] > 0 else L0), FR - .08, hop=DH[2] + .01 + hop(t3[1]))
    tatsu(0, DX[0], -.30, "joy" if t3[2] > 0 else "smile", (V3((.115, -.66, 1.02)), V3((-.115, -.66, 1.02))) if t3[2] > 0 else (R0, L0), FR, hop=DH[0] + .01 + hop(t3[2])); tatsu(3, -1.06, -.55, "joy", (V3((.05 + p, -.62, 1.16)), V3((-.05 - p, -.62, 1.16))), FR + .42); bpy.context.view_layer.update()
    q[0] > .03 and k_ten(q[0]); q[1] > .03 and k_chip(q[1]); q[2] > .03 and k_sogo(q[2], DX[0], DH[0])
def s_hyosho(u):
    k = "hyosho"; t = u * SW.L_(k); T_ = [SW.V_(k, j, d) for j, d in ((0, .1), (1, 1.3), (2, 2.4))]; hyosho(u, [t - v - .12 for v in T_]); z = nm_(u); cam_((lerp_(-.55, .15, z), -6.0, 1.62), (lerp_(-.14, -.05, z), -.30, .86), lerp_(84, 90, z), 9)
POP = lambda v, d=.2: 0.0 if v <= 0 else min(1.0, v / d) * (1 + .5 * math.sin(math.pi * min(1.0, v / d)) * (1 - min(1.0, v / d)))
def owari(u): hyosho(u, [9, 9, 9], True); cam_((0, -6.4, 1.95), (-.08, -.30, 1.12), 89, 9)
FU["hyosho"] = lambda u: (MJ_.clear(), s_hyosho(u))[1]
FU["ap_end"] = lambda u: (MJ_.clear(), owari(u))[1]

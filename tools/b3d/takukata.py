# -*- coding: utf-8 -*-
"""**全自動卓の決まった形**（どの動画も、この形。決まりは docs/video-rules.md「8. 麻雀と物の正しさ」）。元は雀荘の動画の卓（jansou3d.py）で、その関数と寸法を、そのまま読んで使う＝写しを作らないので、形がずれない。
  斜めの側面（47度）に、点数の表示（4人全員分）と、そのすぐ下の点棒箱（4つのしきり）を掘って埋めこむ・サイコロは真ん中の台の中（上は平らな透明の板）・台の4辺にリーチ棒のみぞ・わくの右手側に起家札のくぼみ
使う側: xmas3d.py の部品で作る動画（takumodel.py 経由で shinka3d・hitob3d など）。大きさは m のまま作り、親（empty）を K 倍する
  waku(led, on, furui, hako)  … わくと側面。原点＝卓の面の真ん中。led＝席0から反時計回りの点数・on＝表示が光る・furui＝表示も点棒箱も起家札も無い昔の卓（穴をふたでふさぐ）
  dai(dice, fuka, kabuse)     … 真ん中の台。原点＝卓の面。dice＝((x, y, 回り, (上, 手前, 右の目)), …)・fuka＝くぼみの深さ"""
import ast, math, os
import bpy, tenbo
import xmas3d as X
from mathutils import Vector, Matrix
_KAN = {"seg7", "rr_pts", "_mk", "frame_mesh", "holed", "cover", "kicha_seat", "kicha", "side_plate", "pocket", "score_panel", "point_box", "die", "center_unit"}
_ATAI = {"SEG7", "FR_IN", "SIDE_A", "S_C", "SD0", "WINS", "WIN_V", "KICS", "KIC_AT", "KIC", "SCORE_AT", "TENBO", "TSLOT"}
_t = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jansou3d.py"), encoding="utf-8").read())
def _na(n): t = n.targets[0]; return {e.id for e in (t.elts if isinstance(t, ast.Tuple) else [t]) if isinstance(e, ast.Name)}
_t.body = [n for n in _t.body if (isinstance(n, ast.FunctionDef) and n.name in _KAN) or (isinstance(n, ast.Assign) and _na(n) & _ATAI)]
class _JS: RIICHI = ()
JS = _JS; HSQ = .125; TOP = .76; V3 = Vector; KICF = None
Rz = lambda s: Matrix.Rotation(s * math.pi / 2, 3, "Z")
add = X.add; pmat = lambda n, c, r=.5, *_, metal=0, **k: X.mat("kt_" + n, c, r, 0, metal)
def _oya(o, p, name): o.parent = p; o.name = name; return o
def bbox(name, s, p, m, rot=(0, 0, 0), parent=None, r=.1): return _oya(X.box(p, s, m, rot, bev=min(s) * min(r, .45)), parent, name)
def cyl_p(name, r, h, p, m, parent=None, rot=(0, 0, 0)): o = X.cyl(p, r, h, m, 32, 0); o.rotation_euler = rot; return _oya(o, parent, name)
def fsphere(name, r, p, m, s=(1, 1, 1), parent=None): return _oya(X.tama(p, r, m, s), parent, name)
def text3d(name, tx, p, size, m, rot=(0, 0, 0), ext=.0): c = bpy.data.curves.new(name, "FONT"); c.font = bpy.data.fonts.load(os.environ["CZ_FONT"], check_existing=True); c.body = tx; c.size = size; c.extrude = ext; c.align_x = c.align_y = "CENTER"; c.materials.append(m); o = add(bpy.data.objects.new(name, c)); o.location = p; o.rotation_euler = rot; return o
exec(compile(_t, "jansou3d.py", "exec")); assert all(k in globals() for k in _KAN), "jansou3d.py から読めない関数がある"
_seg7 = seg7; _pocket = pocket; FUKA = [0]
def _zai(col="#E9E4D8"):
    """材質（毎コマ消える動画があるので、作る時に毎回とる）。col＝側面の色。点棒箱の内がわ・表示のふち＝同じ色を少し濃く"""
    h = [int(col[i:i + 2], 16) for i in (1, 3, 5)]; koi = "#" + "".join(f"{round(c * k):02X}" for c, k in zip(h, (.79, .77, .74)))      # 見た目で、元の (.60, .57, .52) と同じ濃さ
    globals().update(BODYM=X.mat("kt_body" + col, col, .32, coat=.4), BODYK=X.mat("kt_bodyk" + col, koi, .45), LCDS=X.mat("kt_lcds", "#14110F", .16, coat=.6), LCDB=X.mat("kt_lcd", "#0B0D0F", .22, coat=.4), DARKS=X.mat("kt_dark", "#30363C", .4, 0, .5), STEEL=X.mat("kt_steel", "#AEB6BD", .28, 0, .9),
        FELTM=X.mat("tkG", "#177A55", .92), M_RED=X.mat("kt_red", "#D8321E", .35), M_WHITE=X.mat("kt_white", "#F7F6F2", .4), RUBBER=X.mat("kt_rub", "#17191B", .7), ORNG=X.mat("kt_or", "#E75620", .4, .4), CYAN=X.mat("kt_cy", "#6FE0FF", .4, 1.5), LEDR=X.mat("kt_ledr", "#FF4030", .4, 6), LEDA=X.mat("kt_leda", "#FFB03A", .4, 4.5), STICKW=X.mat("kt_stk", "#F6F3EA", .35), CLEARD=_suke(), KICF=None, KIC={})
def _suke():
    m = X.mat("kt_clear", "#F2FBFD", .03); b = m.node_tree.nodes["Principled BSDF"].inputs; b["Alpha"].default_value = .14; return m
def waku(led=(25000,) * 4, on=True, furui=False, col="#E9E4D8", kichafuda=0, jibun=None):
    """わく・斜めの側面・点数の表示・点棒箱・起家札。4辺の親の名前は waku0〜3。jibun＝点棒を入れている途中の、席0の点数（箱は空にする。棒は使う側が sokumen(L) の上に bou_iti で置く）"""
    _zai("#B98A52" if furui else col); assert sum(led) + 1000 * round((100000 - sum(led)) / 1000) == 100000 and 0 <= 100000 - sum(led) <= 4000, led;      # 足りない分は、場に出たリーチ棒（1,000点ずつ）
    g = globals(); g["SCORES"] = [str(v) for v in led]; g["seg7"] = _seg7 if on else (lambda *a, **k: None); L = add(bpy.data.objects.new("waku", None)); frame_mesh("ktwaku", BODYM, (0, 0, -TOP)).parent = L
    for s in range(4):
        e = add(bpy.data.objects.new(f"waku{s}", None)); e.parent = L; e.rotation_euler = (0, 0, s * math.pi / 2); e.location = (0, 0, -TOP); p = side_plate("kt", s, e, BODYM); kicha_seat("kt", s, e, BODYM, s == kichafuda and not furui)
        if furui:
            for o in [o for q in (p, *e.children) for o in q.children if o.name.startswith("tcv")]: o.hide_render = False
        else:
            point_box("kt", s, p); g["SCORES"][0] = str(led[0] if jibun is None else jibun); score_panel("kt", s, p); g["SCORES"][0] = str(led[0]); s == 0 and jibun is not None and [bpy.data.objects.remove(o, do_unlink=True) for o in list(p.children) if o.name.startswith(("tboxkt0s", "tboxkt0d"))]
            [bpy.data.objects.remove(o, do_unlink=True) for o in list(p.children) if not on and o.name.startswith("tled")]
    return L
def dai(dice=((-.017, -.008, .35, (5, 1, 4)), (.018, .010, -.5, (4, 1, 2))), fuka=.0225, riichi=(), futa=True):
    """真ん中の四角い台。サイコロは、台を掘ったくぼみの中。口には透明の板が平らにはまる（上に飛び出したケースにしない）"""
    _zai(); g = globals(); JS.RIICHI = tuple(riichi); D = []; g["die"] = lambda name, a, loc, rz, par, fc: None
    def pk(name, b, v, prof, m, par): return _pocket(name, b, v, [(d, z + (fuka - .0225 if z > .01 else 0), i) for d, z, i in prof], m, par)
    g["pocket"] = pk; L = center_unit("kt", (0, 0, 0)); g["pocket"] = _pocket; g["die"] = _die
    if not futa: [bpy.data.objects.remove(o, do_unlink=True) for o in list(L.children) if o.name.startswith("lid3")]
    for k, (x, y, rz, fc) in enumerate(dice): _die(f"ktdice{k}", .019, V3((x, y, .011 - fuka + .0100)), rz, L, fc)
    return L
_die = die
def sokumen(L): return next(o for o in L.children_recursive if o.name.startswith("tslpkt0"))      # 席0の側面（x＝右・y＝面を上る向き・z＝打つ人の方へ）
def bou_iti(sikiri, dan):
    """点棒箱の中の1本の場所（側面の座標・m）。sikiri＝0〜3（左から）・dan＝下から何本目（5本で2段目）。棒の長さは .078"""
    wi = BOXS[0] - .0044; return V3(((sikiri - 1.5) * wi / 4, -BOX_V + (dan % 5 - 2) * .0113, -BOXS[3] + .0058 + dan // 5 * .0055))

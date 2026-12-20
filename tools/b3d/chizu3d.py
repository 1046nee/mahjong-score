# -*- coding: utf-8 -*-
"""Mリーガーの出身地の日本地図（3D動画。2026-12-17 ユーザーの依頼「日本地図上（地球上）でどこ出身かを表した映像」）。
scene.py --scene chizu から読む（人の作り・動きは gakuen3d.py の関数。GK_LIB_ONLY で組み立ての前まで読む）。
  宇宙から地球 → 日本に下りる → 北から南へ、地方ごとに寄る（その土地に選手が立って手をふる）→ 最後に全体を引きで
地図は tools/data/japan_outline.json（Natural Earth・world-atlas 2.0.2・ISC。メルカトルの SVG パス）を押し出した板。地方ごとに地の色を変える（japan_map.REGIONS と同じ色）。
出身地は tools/data/mleague_career.json の pref（Mリーグ公式の選手紹介）と tools/data/mleague_hometown.json の home（市区町村）。市区町村の緯度経度は下の CITY（役所のおおよその位置）。
今の点数・成績は出さない（2026-12-17 ユーザーの指定）。名前は出す（題に「Mリーグ」と明記した動画だけ出してよい。2026-12-17 ユーザーの判断）。GK_NONAME=1 で名札を出さない。
書き出し: コマ f0000.png… と gk_timeline.json・gk_tags.json（gakuen_clip.py と同じ形）→ tools/b3d/chizu_clip.py で字と音をのせる
"""
import bmesh, re
class JM:      # tools/japan_map.py と同じ投影と地方の色（Blender の Python は古くて japan_map.py を読めない）
    JP = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "japan_outline.json"), encoding="utf-8"))
    REGIONS = [((139.0, 146.5, 41.35, 46.0), "#CDE8F6"), ((139.0, 143.0, 37.0, 41.35), "#D6EFD8"), ((138.5, 141.2, 34.8, 37.0), "#FDE3D6"),
               ((135.9, 138.9, 34.5, 37.9), "#FFF1C7"), ((134.2, 136.5, 33.3, 35.9), "#E9DDF5"), ((130.8, 134.6, 32.7, 36.0), "#D9EFEA"), ((128.5, 132.2, 30.0, 34.3), "#FBD9E3")]
    @staticmethod
    def pos(lo, la):
        m = math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2))); J = JM.JP
        return ((lo - J["L0"]) / (J["L1"] - J["L0"]) * J["W"], (J["T"] - m) / (J["T"] - J["B"]) * J["H"])

CITY = {"苫小牧市": (141.60, 42.63), "潟上市": (140.03, 39.85), "仙台市": (140.87, 38.27), "常総市": (139.99, 36.02), "日立市": (140.65, 36.60),
        "所沢市": (139.47, 35.80), "さいたま市": (139.65, 35.86), "松戸市": (139.90, 35.79), "勝浦市": (140.32, 35.15), "墨田区": (139.80, 35.71),
        "世田谷区": (139.65, 35.645), "葛飾区": (139.85, 35.74), "練馬区": (139.65, 35.74), "杉並区": (139.64, 35.70), "町田市": (139.44, 35.55),
        "武蔵野市": (139.57, 35.72), "川崎市": (139.70, 35.53), "鎌倉市": (139.55, 35.32), "横浜市": (139.64, 35.44), "茅ヶ崎市": (139.40, 35.33),
        "新発田市": (139.33, 37.95), "長岡市": (138.85, 37.45), "高岡市": (137.02, 36.75), "松本市": (137.97, 36.24), "茅野市": (138.16, 35.99),
        "長野市": (138.19, 36.65), "小浜市": (135.75, 35.50), "小牧市": (136.91, 35.29), "田原市": (137.27, 34.67), "豊橋市": (137.39, 34.77),
        "神戸市": (135.18, 34.69), "三田市": (135.23, 34.89), "佐世保市": (129.72, 33.18),
        "足立区": (139.80, 35.775), "取手市": (140.05, 35.91), "豊中市": (135.47, 34.78), "近江八幡市": (136.10, 35.13)}
PREFC = {"北海道": (141.35, 43.06), "秋田県": (140.10, 39.72), "宮城県": (140.87, 38.27), "茨城県": (140.45, 36.37), "埼玉県": (139.55, 35.98),
         "千葉県": (140.12, 35.60), "東京都": (139.70, 35.69), "神奈川県": (139.38, 35.45), "新潟県": (139.02, 37.90), "富山県": (137.21, 36.70),
         "長野県": (138.18, 36.65), "福井県": (136.22, 36.06), "愛知県": (136.91, 35.18), "滋賀県": (135.87, 35.00), "大阪府": (135.50, 34.69),
         "兵庫県": (135.18, 34.69), "長崎県": (129.87, 32.75)}
# 北から南へ寄る順（地方の名前, 都道府県）
STOPS = [("北海道", ["北海道"]), ("東北", ["秋田県", "宮城県"]), ("茨城", ["茨城県"]), ("埼玉・千葉", ["埼玉県", "千葉県"]), ("東京", ["東京都"]),
         ("神奈川", ["神奈川県"]), ("新潟・富山", ["新潟県", "富山県"]), ("長野", ["長野県"]), ("福井・愛知・滋賀", ["福井県", "愛知県", "滋賀県"]),
         ("大阪・兵庫", ["大阪府", "兵庫県"]), ("長崎", ["長崎県"])]
_T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAR = {p["name"]: p for p in json.load(open(os.path.join(_T, "data", "mleague_career.json"), encoding="utf-8"))["players"]}
HOME = {p["name"]: p for p in json.load(open(os.path.join(_T, "data", "mleague_hometown.json"), encoding="utf-8"))["players"]}
S = 1 / 4.0          # SVG の1 → 0.25（日本の南北が約360）
LAND_T = .6          # 地面の厚み（上の面の高さ）
def lonlat(lo, la):
    x, y = JM.pos(lo, la); return Vector((x * S, -y * S, LAND_T))

# ---------------- 地図の板 ----------------
def map_texture(path):
    """地方ごとの色をぬった絵（上の面に貼る）。Blender の Python には PIL がないので numpy で作る"""
    import numpy as np
    W_, H_ = 1000, int(1000 * JM.JP["H"] / JM.JP["W"]); k = W_ / JM.JP["W"]
    im = np.zeros((H_, W_, 3)); im[:] = (155 / 255, 200 / 255, 140 / 255)
    for (lo0, lo1, la0, la1), c in JM.REGIONS:
        ax, ay = JM.pos(lo0, la1); bx, by = JM.pos(lo1, la0); im[max(0, int(ay * k)):int(by * k), max(0, int(ax * k)):int(bx * k)] = hexc(c)[:3]
    for ax_ in (0, 1):      # ぼかし（境目をやわらかく）
        for _ in range(3):
            c_ = np.cumsum(np.pad(im, [(6, 6) if a_ == ax_ else (0, 0) for a_ in range(3)], mode="edge"), axis=ax_)
            im = (np.take(c_, range(12, c_.shape[ax_]), axis=ax_) - np.take(c_, range(0, c_.shape[ax_] - 12), axis=ax_)) / 12
    img = bpy.data.images.new("chizu_map", W_, H_); rgba = np.ones((H_, W_, 4)); rgba[..., :3] = im[::-1]
    img.pixels = rgba.ravel().tolist(); img.filepath_raw = path; img.file_format = "PNG"; img.save(); return img
def build_map():
    rings = []
    for part in re.findall(r"M[^M]+", JM.JP["d"]):
        pts = [tuple(map(float, p.split(","))) for p in re.findall(r"[-\d.]+,[-\d.]+", part)]
        if len(pts) >= 3: rings.append(pts)
    tex = os.path.join(OUT, "_chizu_map.png"); TEXIMG = map_texture(tex)
    me = bpy.data.meshes.new("japan"); bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    for pts in rings:
        top = [bm.verts.new((x * S, -y * S, LAND_T)) for x, y in pts]; bot = [bm.verts.new((x * S, -y * S, -1.0)) for x, y in pts]
        try:
            f = bm.faces.new(top)
            for lp in f.loops: lp[uv].uv = (lp.vert.co.x / S / JM.JP["W"], 1 + lp.vert.co.y / S / JM.JP["H"])
        except ValueError: pass
        n = len(pts)
        for i in range(n):
            try: bm.faces.new((top[i], top[(i + 1) % n], bot[(i + 1) % n], bot[i]))
            except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("japan_m"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = TEXIMG; nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .85
    me.materials.append(m); o = bpy.data.objects.new("japan", me); add(o)
    side = mat("coast", "#E9DFC6", .9)      # 側面は砂浜の色（上の面と同じ絵が伸びないように、側面だけ別の材質）
    me.materials.append(side)
    for p in me.polygons:
        if abs(p.normal.z) < .5: p.material_index = 1
    return o

def build_globe():
    """地球: 日本の真ん中で地図の下に接する大きな球（海）。宇宙から見ると、日本だけ陸のある青い星"""
    c = lonlat(137.5, 37.0); R = 20000.0
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R, segments=256, ring_count=256, location=(c.x, c.y, -R + .02))      # 細かい球（あらいと日本のまわりの海が斜めになる）
    o = bpy.context.object; o.name = "globe"; o.data.materials.append(M("sea", "#3E8FC9", .35, .05))
    for p in o.data.polygons: p.use_smooth = True
    return c

# ---------------- 人 ----------------
def spot(n):
    h = HOME.get(n, {}).get("home"); pref = CAR[n]["pref"]
    for k in (h or "").split("・"):
        if k in CITY: return CITY[k], k
    return PREFC[pref], None
def label(n):
    pref = CAR[n]["pref"]; _, city = spot(n); s = f"{pref}{city}" if city else pref
    b = HOME.get(n, {}).get("born")
    if b and b not in s and b != pref: s += f"（{b}生まれ）"
    return s
WHO = [p["name"] for p in CAR.values()]
POS = {}
SC = 3.0             # 人の大きさ（地図にくらべて大きく。1だと寄っても豆粒だった）
def layout():
    """地方ごとに、本当の場所から地方のまん中へ寄せて（0.35倍）立たせ、重ならないように押しあう"""
    for n in WHO: (lo, la), _ = spot(n); POS[n] = lonlat(lo, la)
    for _, prefs in STOPS:
        ms = [n for n in WHO if CAR[n]["pref"] in prefs]; c = sum((POS[n] for n in ms), Vector()) / len(ms)
        for n in ms: POS[n] = c + (POS[n] - c) * .35
    base = {n: POS[n].copy() for n in WHO}; R0 = 2.5
    for it in range(400):
        for i, a in enumerate(WHO):
            for b in WHO[i + 1:]:
                d = POS[a] - POS[b]; d.z = 0; L = d.length
                if L < R0:
                    v = (d.normalized() if L > 1e-4 else Vector((math.cos(i), math.sin(i), 0))) * (R0 - L) / 2; POS[a] += v; POS[b] -= v
        for n in WHO: POS[n] = POS[n].lerp(base[n], .02); POS[n].z = LAND_T
    return base
def build_people():
    SPECIAL.clear()      # 学園の特別な小道具（将棋盤など）は出さない
    for i, n in enumerate(WHO):
        if n not in PRE: PRE[n] = (100 + i, build_player(100 + i, person(_R, NAME2PID.get(n))))
    base = layout()
    for n in WHO:
        p = POS[n]; th = math.radians(180 + rnd.uniform(-25, 25))      # 南（カメラ）を向く
        tcol = MT_TCOL.get(CAR[n]["team"], "#177083")      # ボードゲームのこまのように、チームの色の丸い台に立つ
        flimb(f"base_{n}", p, p + Vector((0, 0, .35)), 1.0, M("base" + tcol, tcol, .4)); flimb(f"baset_{n}", p + Vector((0, 0, .35)), p + Vector((0, 0, .38)), .92, M("basew", "#FFFFFF", .5))
        place_player(n, p + Vector((0, 0, .38)), th, SC, "wave", desk=False, chair=False, stand=True)
        PEOPLE[n]["anc_w"] = p + Vector((0, 0, .1))
MT_TCOL = {"EARTH JETS": "#1E7A3C", "赤坂ドリブンズ": "#5E8F1E", "EX風林火山": "#D7262E", "KADOKAWAサクラナイツ": "#E58FAA", "KONAMI麻雀格闘倶楽部": "#E50012",
           "渋谷ABEMAS": "#B49A5E", "セガサミーフェニックス": "#E8541E", "TEAM RAIDEN / 雷電": "#F5C400", "BEAST X": "#13294B", "U-NEXT Pirates": "#1E8FD0"}

# ---------------- 名所と遊び（2026-12-17 ユーザーの指定: 何もない空間を残さない。現実の物とファンタジーの物を両方） ----------------
FONT = os.environ.get("CZ_FONT", "")
def text3d(name, txt, loc, size, col, rot_z=0.0, ext=.25):
    if not FONT or not os.path.exists(FONT): return None
    cu = bpy.data.curves.new(name, "FONT"); cu.body = txt; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = size; cu.extrude = ext; cu.align_x = "CENTER"
    o = bpy.data.objects.new(name, cu); add(o); o.location = loc; o.rotation_euler = (math.radians(90), 0, rot_z); o.data.materials.append(M("tx" + col, col, .5)); return o
CONES = []      # (中心, 半径, 高さ)。カメラが山の中に入らないように（長野で画面がまっ黒になった）
def cone(name, p, r, h, col, snow=False):
    CONES.append((p.copy(), r, h))
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=0, depth=h, vertices=10, location=(p.x, p.y, p.z + h / 2)); o = bpy.context.object; o.name = name; o.data.materials.append(M("mt" + col, col, .9))
    if snow: bpy.ops.mesh.primitive_cone_add(radius1=r * .34, radius2=0, depth=h * .34 + .02, vertices=10, location=(p.x, p.y, p.z + h - h * .17)); s_ = bpy.context.object; s_.data.materials.append(M("snow", "#FFFFFF", .6))
    return o
def castle(name, p, k=1.0, gold=False):
    for j, (w, hh) in enumerate(((3.0, 1.4), (2.3, 1.2), (1.6, 1.1))):
        z = p.z + sum(x[1] for x in ((3.0, 1.4), (2.3, 1.2), (1.6, 1.1))[:j]) * k
        cube(f"{name}w{j}", (w * k, w * .8 * k, hh * k), Vector((p.x, p.y, z + hh * k / 2)), M("castlew", "#F5F2EA", .7), 0)
        cube(f"{name}r{j}", (w * 1.15 * k, w * .95 * k, .25 * k), Vector((p.x, p.y, z + hh * k)), M("castler", "#3E6B5A" if not gold else "#2E3A3A", .5), 0)
    cube(f"{name}base", (3.8 * k, 3.4 * k, 1.2 * k), Vector((p.x, p.y, p.z + .0)), M("stone", "#9A958A", .9), 0)
    if gold:
        for sx in (-1, 1): cube(f"{name}sh{sx}", (.25, .5, .6), Vector((p.x + sx * .7 * k, p.y, p.z + 4.1 * k)), M("gold", "#E8B923", .25, .2), 0)
def tower(name, p, h, col="#E8452E"):
    for sx in (-1, 1):
        for sy in (-1, 1): flimb(f"{name}l{sx}{sy}", p + Vector((sx * 1.3, sy * 1.3, 0)), p + Vector((sx * .15, sy * .15, h)), .12, M("tw" + col, col, .5))
    for j, z in enumerate((h * .35, h * .62)):
        cube(f"{name}d{j}", (2.6 - j * 1.1, 2.6 - j * 1.1, .35), p + Vector((0, 0, z)), M("twd", "#F4F4F4", .5), 0)
    flimb(f"{name}a", p + Vector((0, 0, h)), p + Vector((0, 0, h * 1.25)), .08, M("tw" + col, col, .5))
def buddha(name, p, k):
    fsphere(f"{name}b", 1.6 * k, p + Vector((0, 0, 1.4 * k)), M("bronze", "#5E7D74", .5), (1, .8, 1.0)); fsphere(f"{name}h", .8 * k, p + Vector((0, 0, 3.1 * k)), M("bronze", "#5E7D74", .5))
def tile(name, p, k, rot):
    cube(f"{name}f", (1.4 * k, .9 * k, 1.9 * k), p + Vector((0, 0, .95 * k - .6)), M("tilew", "#F4F1E6", .35), 0, (0, 0, rot))
    cube(f"{name}b", (1.42 * k, .45 * k, 1.92 * k), p + Vector((-math.sin(rot) * .42 * k, math.cos(rot) * .42 * k, .95 * k - .6)), M("tileg", "#1F8A5B", .35), 0, (0, 0, rot))
    return p
MOVERS = []      # (根, 道の点, 速さ, 位相)
def mover(name, pts, speed, ph, build):
    r = bpy.data.objects.new(name, None); add(r); build(r); MOVERS.append((r, pts, speed, ph)); return r
def along(pts, d):
    L = [ (pts[i + 1] - pts[i]).length for i in range(len(pts) - 1) ]; tot = sum(L); d = d % tot
    for i, l in enumerate(L):
        if d <= l: q = pts[i].lerp(pts[i + 1], d / l); dv = pts[i + 1] - pts[i]; return q, math.atan2(dv.y, dv.x)
        d -= l
    return pts[-1], 0.0
def build_landmarks():
    L = lambda lo, la: lonlat(lo, la)
    cone("fuji", L(138.73, 35.36), 9, 10, "#6C7FA6", True)      # 富士山（大きめ）
    for j in range(46):      # 山脈: 北海道の中央・東北の奥羽・日本アルプス・中国山地・九州
        lo, la, rr = rnd.choice(((142.8, 43.6, .9), (140.6, 39.5, 1.3), (137.6, 36.3, .8), (138.2, 36.0, .6), (133.5, 35.0, 1.2), (131.0, 32.8, .8), (139.7, 37.2, .9)))
        cone(f"mtn{j}", L(lo + rnd.uniform(-rr, rr) * .6, la + rnd.uniform(-rr, rr)), rnd.uniform(2.5, 5), rnd.uniform(2.5, 6.5), rnd.choice(("#6E9E5A", "#5E8A4E", "#7FA866")), la > 35.8 and rnd.random() < .6)
    t = L(139.745, 35.659); tower("tokyotower", t, 8)      # 東京タワーとビル街
    for j in range(70):
        q = t + Vector((rnd.uniform(-10, 10), rnd.uniform(2, 11), 0)); h = rnd.uniform(1, 4.5)      # ビルは塔のうしろ（北）だけ。カメラ（南）と人のあいだに建てない
        if min((q - POS[n]).length for n in WHO) < 4 or (q - t).length < 2: continue      # 人の前・塔の足もとには建てない
        cube(f"bld{j}", (.8, .8, h), q + Vector((0, 0, h / 2)), M("bld" + str(j % 3), ["#C9D3DC", "#AFC0CF", "#E4E2DC"][j % 3], .4), 0)
    castle("osakajo", L(135.526, 34.687), 1.0); castle("nagoyajo", L(136.90, 35.185), .9, gold=True); castle("himeji", L(134.69, 34.84), .9)
    tower("kobetower", L(135.186, 34.682), 5, "#D7262E")
    buddha("kamakura", L(139.535, 35.317), 1.0); buddha("ushiku", L(140.22, 35.98), 1.5)
    lake = L(136.08, 35.25); o = fsphere("biwa", 1, lake + Vector((0, 0, .02)), M("lake", "#4FA3D8", .1, .1), (3, 9, .05)); o.rotation_euler = (0, 0, math.radians(-15))
    for j in range(8): fsphere(f"matsu{j}", .5, L(141.1, 38.36) + Vector((rnd.uniform(-3, 3), rnd.uniform(-3, 0) - 2, -.2)), M("pine", "#3F6B3A", .8))      # 松島
    for j in range(24): cube(f"rice{j}", (2.2, 1.6, .04), L(139.0 + rnd.uniform(-.5, .5), 37.7 + rnd.uniform(-.4, .4)) + Vector((0, 0, .02)), M("rice" + str(j % 2), ["#C9D96A", "#8FC45E"][j % 2], .9), 0)      # 新潟の田んぼ
    for j in range(16): cube(f"lav{j}", (2.0, .5, .1), L(142.4, 43.4) + Vector((rnd.uniform(-5, 5), rnd.uniform(-4, 4), .05)), M("lav", "#A98BD8", .8), 0, (0, 0, .3))      # 北海道の花畑
    for j in range(6): cube(f"cow{j}", (.8, .4, .45), L(143.2, 43.0) + Vector((rnd.uniform(-4, 4), rnd.uniform(-3, 3), .3)), M("cow", "#F4F4F4", .7), 0, (0, 0, rnd.uniform(0, 3)))
    d = L(136.5, 36.08); fsphere("dino", 1.2, d + Vector((0, 0, 1.4)), M("dino", "#5FAE4E", .6), (1.6, .8, .8)); fsphere("dinoh", .6, d + Vector((1.6, 0, 2.6)), M("dino", "#5FAE4E", .6)); flimb("dinon", d + Vector((.9, 0, 1.7)), d + Vector((1.5, 0, 2.5)), .35, M("dino", "#5FAE4E", .6)); flimb("dinot", d + Vector((-1.6, 0, 1.3)), d + Vector((-3.2, 0, .6)), .3, M("dino", "#5FAE4E", .6))
    for j, (lo, la) in enumerate(((144.5, 37.0), (143.5, 34.5), (136.5, 32.0), (131.5, 37.8), (141.5, 33.0))):      # 海に浮かぶ大きな麻雀牌の島（ファンタジー）
        tile(f"tileis{j}", L(lo, la) + Vector((0, 0, -.6)), 4.0, rnd.uniform(0, 3))
    w = L(144.0, 41.0); fsphere("whale", 2.2, w + Vector((0, 0, -.6)), M("whale", "#3A4E6A", .4), (2.4, 1, .7)); flimb("spout", w + Vector((1.5, 0, .9)), w + Vector((1.5, 0, 3.4)), .3, M("spout", "#DFF3FF", .3, .3))
    # 新幹線（新青森→東京→名古屋→新大阪→博多）を白い電車が走る。線路は灰色の細い線
    route = [L(*q) + Vector((0, 0, .08)) for q in ((140.73, 40.83), (141.1, 39.7), (140.87, 38.27), (140.4, 37.4), (139.77, 35.68), (139.1, 35.3), (138.4, 34.98), (136.88, 35.17), (135.5, 34.73), (134.0, 34.7), (132.5, 34.4), (130.42, 33.59))]
    for i in range(len(route) - 1): flimb(f"rail{i}", route[i], route[i + 1], .12, M("railc", "#8A8F94", .6))
    def train(r):
        for k in range(3): cube(f"tr{k}", (1.6, .45, .45), Vector((-k * 1.7, 0, .3)), M("trainw", "#F7F7F5", .3), 0, parent=r); cube(f"trb{k}", (1.62, .47, .1), Vector((-k * 1.7, 0, .22)), M("trainb", "#2E64B0", .4), 0, parent=r)
    mover("shinkansen", route, 9.0, 0.0, train); mover("shinkansen2", route[::-1], 9.0, 40.0, train)
    def ship(r): cube("hull", (2.6, .9, .6), Vector((0, 0, .1)), M("hull", "#E8E4DA", .5), 0, parent=r); cube("cabin", (1.0, .7, .7), Vector((-.3, 0, .7)), M("cabin", "#F4F4F4", .5), 0, parent=r); cube("funnel", (.3, .3, .6), Vector((.3, 0, 1.2)), M("funnel", "#D7262E", .5), 0, parent=r)
    for j, (a_, b_) in enumerate((((139.9, 34.6), (142.5, 36.5)), ((135.2, 34.4), (132.3, 33.8)), ((141.0, 41.6), (140.7, 42.4)), ((130.0, 33.5), (129.5, 32.6)))):
        mover(f"ship{j}", [L(*a_) + Vector((0, 0, -.5)), L(*b_) + Vector((0, 0, -.5)), L(*a_) + Vector((0, 0, -.5))], 2.0, j * 5, ship)
    def plane(r): cube("pb", (3.0, .5, .5), Vector((0, 0, 0)), WHITE, 0, parent=r); cube("pw", (.8, 3.4, .12), Vector((.2, 0, 0)), WHITE, 0, parent=r); cube("pt", (.5, 1.2, .1), Vector((-1.3, 0, .35)), WHITE, 0, parent=r)
    mover("plane", [L(130.5, 33.6) + Vector((0, 0, 16)), L(139.8, 35.55) + Vector((0, 0, 16)), L(141.7, 42.8) + Vector((0, 0, 16))], 14.0, 0, plane)
    for n, (lo, la) in PREFC.items():      # 都道府県の名前（選手がいる所だけ）。立てた文字で、南から読める
        text3d(f"pn_{n}", n, L(lo, la) + Vector((0, 4.5, 0)), 2.2, "#1F2A28")
def move_all(t):
    for r, pts, sp, ph in MOVERS:
        q, a = along(pts, sp * t + ph); r.location = q; r.rotation_euler = (0, 0, a)

def pose_wave(t):
    move_all(t)
    for n, p in PEOPLE.items():
        B = p["body"]; ph = (p["idx"] * .9) % 6.28; k = math.sin(t * 7 + ph)
        pose_body(B, Vector((.28 + .07 * k, -.62, 1.62)), None); B["head"].rotation_euler = (math.radians(-6), 0, math.radians(8 * math.sin(t * 1.3 + ph)))

def look_at(loc, tgt): return (tgt - loc).to_track_quat("-Z", "Y").to_euler()
HEADBOX = {}
def head_pts(nm):
    """頭の上・あご（世界）。gakuen3d.py の head_pts と同じ"""
    p = PEOPLE[nm]; hd = p["body"]["head"]
    if nm not in HEADBOX:
        zs = []
        def walk(o_):
            for ch in o_.children:
                if ch.type == "MESH": zs.extend((ch.matrix_world @ Vector(c)) for c in ch.bound_box)
                walk(ch)
        walk(hd); mi = hd.matrix_world.inverted(); loc_ = [mi @ v for v in zs] or [Vector((0, 0, .3)), Vector((0, 0, -.1))]
        HEADBOX[nm] = (Vector((0, 0, max(v.z for v in loc_))), Vector((0, 0, min(v.z for v in loc_))))
    t_, b_ = HEADBOX[nm]; return hd.matrix_world @ t_, hd.matrix_world @ b_

# ---------------- 組み立て ----------------
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "tools/b3d", "towns3d.py"), encoding="utf-8").read(), "towns3d.py", "exec"))      # 町（CZ_TOWNTEST なら町だけ写して終わる）
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)
w = bpy.data.worlds.new("cw"); sc.world = w; w.use_nodes = True
_wn = w.node_tree; _bg = _wn.nodes["Background"]; _bg.inputs[1].default_value = 1.0
_tc = _wn.nodes.new("ShaderNodeTexCoord"); _sp = _wn.nodes.new("ShaderNodeSeparateXYZ"); _cr = _wn.nodes.new("ShaderNodeValToRGB")
_wn.links.new(_tc.outputs["Generated"], _sp.inputs["Vector"]); _wn.links.new(_sp.outputs["Z"], _cr.inputs["Fac"]); _wn.links.new(_cr.outputs["Color"], _bg.inputs[0])
_cr.color_ramp.elements[0].position = 0.0; _cr.color_ramp.elements[0].color = hexc("#DDEFF8"); _cr.color_ramp.elements[1].position = .5; _cr.color_ramp.elements[1].color = hexc("#0B1E3A")
_e = _cr.color_ramp.elements.new(.12); _e.color = hexc("#7DBBE6")
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.2; sun.angle = math.radians(4); so = bpy.data.objects.new("sun", sun); add(so); so.rotation_euler = (math.radians(40), 0, math.radians(25))
import bpy.ops as _bo
_vlu = _bo._BPyOpsSubModOp._view_layer_update; _bo._BPyOpsSubModOp._view_layer_update = staticmethod(lambda c: None)
build_map(); GC = build_globe(); build_people(); build_landmarks()
for j in range(28):      # 雲（高く・小さめ。影は落とさない＝地図に黒いしみができた）
    c_ = lonlat(rnd.uniform(129, 146), rnd.uniform(31, 45)) + Vector((0, 0, rnd.uniform(26, 34)))
    for q in range(4):
        o = fsphere(f"cl{j}{q}", rnd.uniform(1.2, 2.2), c_ + Vector((rnd.uniform(-2.5, 2.5), rnd.uniform(-1.5, 1.5), rnd.uniform(-.3, .3))), M("cloud", "#FFFFFF", .9, .35), (1.6, 1, .45)); o.visible_shadow = False
for j in range(260):     # 宇宙の星（遠い球の内がわ）と月
    a_ = rnd.uniform(0, 6.28); b_ = rnd.uniform(-.3, 1.2); R_ = 150000
    o = fsphere(f"star{j}", rnd.uniform(150, 420), GC + Vector((R_ * math.cos(a_) * math.cos(b_), R_ * math.sin(a_) * math.cos(b_), R_ * math.sin(b_) - 20000)), M("star", "#FFFFFF", .5, 6.0)); o.visible_shadow = False
STARM = bpy.data.materials["star"]
for j in range(70):      # 海の白い波がしら（何もない海にしない）
    q = lonlat(rnd.uniform(128, 147), rnd.uniform(30, 46)); q.z = -.55
    o = fsphere(f"wave{j}", rnd.uniform(.6, 1.4), q, M("wavec", "#F4FBFF", .5), (2.2, .5, .12)); o.rotation_euler = (0, 0, rnd.uniform(0, 3))
GCL = []
for j in range(110):     # 地球の雲（宇宙から見たときだけ出す。低い所からは地平線の白い壁に見えた）
    a_ = rnd.uniform(0, 6.28); b_ = rnd.uniform(.25, 1.45); R_ = 20000 * 1.004
    o = fsphere(f"gcl{j}", rnd.uniform(350, 1100), GC + Vector((R_ * math.cos(a_) * math.cos(b_), R_ * math.sin(a_) * math.cos(b_), R_ * math.sin(b_) - 20000)), M("cloud", "#FFFFFF", .9, .35), (2.2, 1, .2))
    o.rotation_euler = (math.pi / 2 - b_, 0, a_ + math.pi / 2); o.visible_shadow = False; GCL.append(o)
fsphere("moon", 3200, GC + Vector((-26000, 30000, 8000)), M("moon", "#D8D6CF", .9, .15))
_bo._BPyOpsSubModOp._view_layer_update = _vlu; bpy.context.view_layer.update()
print("PEOPLE", len(PEOPLE), flush=True)

# ---------------- カメラ ----------------
def group(prefs): return [n for n in WHO if CAR[n]["pref"] in prefs]
V3 = os.environ.get("CZ_V3") == "1"      # v3: 地方に寄るのは短く（2.2秒）、そのあと町のカット（chizu_v3_clip.py がつなぐ）
PLAN = [("space", None, 4.5), ("japan", None, 3.0)] + [("stop", s, 2.2 if V3 else 3.2 + .45 * len(group(p))) for s, p in STOPS] + [("outro", None, 4.0)]
T0 = [0.0]
for _, _, d in PLAN: T0.append(T0[-1] + d)
T_END = T0[-1]; FLY = 1.1      # 場所から場所へ飛ぶ秒数（つぎの場面のはじめ）
# 地方ごとの撮り方（2026-12-17 ユーザーの指定: 斜め上からだけでなく、正面・手前・奥・近さを変える）: (動き, カメラの向き[度。0＝東から・-90＝南から], レンズ)
STOPCAM = {"北海道": ("front", -100, 32), "東北": ("orbit", -60, 28), "茨城": ("front", -55, 28), "埼玉・千葉": ("track", -90, 30), "東京": ("crane", -95, 28),
           "神奈川": ("low", 10, 24), "新潟・富山": ("close", -80, 40), "長野": ("front", -70, 26), "福井・愛知・滋賀": ("orbit", -110, 28), "大阪・兵庫": ("front", -80, 30), "長崎": ("close", -100, 38)}
EYE = .38 + 1.45 * SC
def stop_view(prefs, u, key=None):
    ms = group(prefs); ps = [POS[n] for n in ms]; c = sum(ps, Vector()) / len(ps)
    r = max([(p - c).length for p in ps] + [0]); mode, az, ln = STOPCAM.get(key, ("front", -90, 30)); k = _ease(u)
    d = 6.0 + r * 2.1 + SC * 1.2
    if mode == "front": a, el, d = az, 4, d * (1.15 - .25 * k)                 # 正面・目の高さでまっすぐ寄る
    elif mode == "orbit": a, el = az - 35 + 70 * k, 14                          # 回りこむ
    elif mode == "low": a, el, d = az + 10 * (k - .5), -3, d * .9               # 足もとから見上げる（うしろに名所）
    elif mode == "track": a, el = az, 10                                          # 横に流れる
    elif mode == "crane": a, el, d = az, 55 - 48 * k, d * (1.6 - .6 * k)        # 上から下りる
    else: a, el, d = az + 8 * (k - .5), 6, d * .62                              # 寄り（顔のアップ）
    a = math.radians(a); el = math.radians(el)
    tg = c + Vector((0, 0, EYE * (.62 if mode != "low" else .8)))
    loc = tg + Vector((math.cos(a) * math.cos(el) * d, math.sin(a) * math.cos(el) * d, math.sin(el) * d))
    if mode == "track": side = Vector((-math.sin(a), math.cos(a), 0)); off = side * (r + 2) * (k - .5) * 1.6; loc += off; tg += off * .7
    loc.z = max(loc.z, LAND_T + .6)
    return clear(loc, tg), tg, ln
def clear(loc, tg):
    """カメラを山・人の中に入れない（茨城で人の体の中、長野で山の中に入った）"""
    for _ in range(30):
        bad = False
        for c, r, h in CONES:
            d = Vector((loc.x - c.x, loc.y - c.y, 0)).length
            if d < r and loc.z < c.z + h * (1 - d / r) + .8: loc.z = c.z + h * (1 - d / r) + .8; bad = True
        for n in WHO:
            p = POS[n]; d = Vector((loc.x - p.x, loc.y - p.y, 0)).length
            if d < 2.8 and loc.z < p.z + .38 + 1.9 * SC:      # 人の近く（頭が大きいので広めに）→ 見る点から遠ざかる向きへ下がる
                v = loc - tg; v.z = 0; loc += v.normalized() * (2.9 - d) if v.length > 1e-4 else Vector((0, -1, 0)); bad = True
        if not bad: break
    return loc
JC = lonlat(137.6, 37.4)
def overview(u): return JC + Vector((0, -150 + 20 * u, 330 - 30 * u)), JC + Vector((0, 8, 0)), 34
def cam_at(t):
    i = max(j for j in range(len(PLAN)) if T0[j] <= t) if t < T_END else len(PLAN) - 1
    k, key, dur = PLAN[i]; u = min(1, (t - T0[i]) / dur)
    if k == "space":      # 宇宙 → 日本（距離を指数で縮める）
        d = 60000 * (400 / 60000) ** _ease(u); return JC + Vector((0, -d * .35, d)), JC, 34
    if k == "japan": return overview(u)
    if k == "outro": loc, tg, ln = overview(1 - u); return loc + Vector((0, 0, 40 * u)), tg, ln
    prefs = dict(STOPS)[key]; loc, tg, ln = stop_view(prefs, u, key)
    tin = t - T0[i]
    if tin < FLY:         # 前の場所から飛んでくる（いったん高く上がって下りる）
        pk, pkey, pd = PLAN[i - 1]
        a_loc, a_tg, _ = overview(1) if pk == "japan" else stop_view(dict(STOPS)[pkey], 1, pkey)
        q = _ease(tin / FLY); h = math.sin(math.pi * q) * (6 + (a_tg - tg).length * .35)
        return a_loc.lerp(loc, q) + Vector((0, -h * .4, h)), a_tg.lerp(tg, q), ln
    return loc, tg, ln
def _ease(k): k = max(0., min(1., k)); return k * k * (3 - 2 * k)
cam_data = bpy.data.cameras.new("ccam"); cam_data.sensor_fit = "HORIZONTAL"; cam_data.sensor_width = 36; cam_data.clip_end = 200000; cam_data.clip_start = .05
cam = bpy.data.objects.new("ccam", cam_data); add(cam); sc.camera = cam
SKY = (hexc("#E4F3FA"), hexc("#9ED0F0"), hexc("#4F9BD9")); SPACE = (hexc("#050914"), hexc("#060B18"), hexc("#02040A"))
def pose(t):
    pose_wave(t)
    loc, tgt, lens = cam_at(t); cam.location = loc; cam.rotation_euler = look_at(loc, tgt); cam_data.lens = lens
    k = max(0., min(1., (math.log10(max(loc.z, 1)) - 2.6) / 1.0))      # 高さ400で昼の空、4000より上は宇宙
    els = _cr.color_ramp.elements; cols = [Vector(a_[:3]).lerp(Vector(b_[:3]), k) for a_, b_ in zip(SKY, SPACE)]
    els[0].color = (*cols[0], 1); els[2].color = (*cols[2], 1); els[1].color = (*cols[1], 1)
    STARM.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0 * k      # 星は宇宙のときだけ
    for o_ in GCL: o_.hide_render = loc.z < 3000
    i = max(j for j in range(len(PLAN)) if T0[j] <= t) if t < T_END else len(PLAN) - 1
    cam_data.dof.use_dof = PLAN[i][0] == "stop"
    if cam_data.dof.use_dof: cam_data.dof.focus_distance = (tgt - loc).length; cam_data.dof.aperture_fstop = 4.0
    bpy.context.view_layer.update()
GLABEL.clear(); GLABEL.update({n: label(n) for n in WHO})
tl = dict(fps=FPS, end=T_END, lead=0, plan=[dict(kind=k, key=key, t=[T0[i], T0[i + 1]], members=group(dict(STOPS)[key]) if k == "stop" else [], prefs=dict(STOPS)[key] if k == "stop" else [])
                                        for i, (k, key, _) in enumerate(PLAN)])
json.dump(tl, open(os.path.join(OUT, "gk_timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
NF = int(math.ceil(T_END * FPS))
r_ = sc.render; r_.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
r_.resolution_x, r_.resolution_y = SIZE; r_.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
if "--norender" in sys.argv: print("NF", NF, "END", T_END); sys.exit(0)
only = arg("--frames", ""); todo = range(NF)
if only:
    if "-" in only: a_, b_ = only.split("-"); todo = range(int(a_), min(NF, int(b_) + 1))
    else: todo = [int(v) for v in only.split(",")]
TAGF = os.path.join(OUT, "gk_tags.json"); TAGS = json.load(open(TAGF, encoding="utf-8")) if os.path.exists(TAGF) else {}
def tags_now(t):
    i = max(j for j in range(len(PLAN)) if T0[j] <= t) if t < T_END else len(PLAN) - 1
    if PLAN[i][0] != "stop" or t - T0[i] < FLY * .8: return []
    out = []
    for nm in group(dict(STOPS)[PLAN[i][1]]):
        p = PEOPLE[nm]; v = world_to_camera_view(sc, cam, p["anc_w"])
        if 0 < v.z < 60 and .04 < v.x < .96 and .05 < v.y < 1.0:
            ht, hb = head_pts(nm); vt = world_to_camera_view(sc, cam, ht); vb = world_to_camera_view(sc, cam, hb)
            out.append([nm, GLABEL[nm], round(v.x, 4), round(1 - v.y, 4), round(v.z, 2), round(vt.x, 4), round(1 - vt.y, 4), round(vb.x, 4), round(1 - vb.y, 4)])
    return out
for f in todo:
    fp = os.path.join(OUT, f"f{f:04d}.png"); t = f / FPS
    pose(t); TAGS[str(f)] = tags_now(t)
    if not os.path.exists(fp): r_.filepath = fp; bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
    json.dump(TAGS, open(TAGF, "w", encoding="utf-8"), ensure_ascii=False)
print("DONE", NF, flush=True)

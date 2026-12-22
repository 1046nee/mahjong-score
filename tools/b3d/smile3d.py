# -*- coding: utf-8 -*-
"""表情（笑顔・大笑い・困り顔）の部品。borrow("smile3d.py", ["_line", "smile_kit", "face_set"]) で借りる。hachinin3d.py と同じ作り"""
def _line(name, hd, pts, m, w):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = w; cu.bevel_resolution = 2; cu.use_fill_caps = True; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for k, (x, z) in enumerate(pts): sp.points[k].co = (x, math.sqrt(max(1e-6, .115 ** 2 - x * x - (z / 1.08) ** 2)) + .0022, z, 1)
    o = bpy.data.objects.new(name, cu); add(o); o.parent = hd; cu.materials.append(m); return o
def smile_kit(ids):
    """体の番号 → 表情の部品。{番号: 部品}"""
    import re
    F = {}
    for k_ in ids:
        hd = bpy.data.objects[f"headroot{k_}"]; mm_ = mat("mouth", "#8A4A3C", .6); em_ = mat("eye", "#1E1A18", .35); U = [q / 8 * 2 - 1 for q in range(9)]
        me = bpy.data.meshes.new(f"mopen{k_}"); V = [(0, 0, 0)] + [(0, 0, 0)] * 24; V = []      # 開いた口: 上が平らな半円
        for q in range(25): a = math.pi * q / 24; x, z = .025 * math.cos(a), -.061 - .024 * math.sin(a); V.append((x, math.sqrt(.115 ** 2 - x * x - (z / 1.08) ** 2) + .0016, z))
        me.from_pydata(V, [], [tuple(range(25))]); me.materials.append(mat("mouth_in", "#7A2E2A", .5)); mo_ = bpy.data.objects.new(f"mopen{k_}", me); add(mo_); mo_.parent = hd
        F[k_] = (dict(base=[o for o in hd.children if o.name.startswith(f"mouth{k_}")], eyes=[o for o in hd.children if re.match(rf"(eyeo|eyew|iris|pupil|hl|lid|lash|nik|eye){k_}-?1", o.name)], open=[mo_],
        frown=[_line(f"mfr{k_}", hd, [(u * .019, -.066 - .007 * u * u) for u in U], mm_, .0032)], arc=[_line(f"arc{k_}{sx}", hd, [(sx * .05 + u * .018, -.024 + .012 * (1 - u * u)) for u in U], em_, .0036) for sx in (-1, 1)],
        brow=[_line(f"brow{k_}{sx}", hd, [(sx * (.034 + .034 * q / 4), .030 - .013 * q / 4) for q in range(5)], em_, .0030) for sx in (-1, 1)]))
    return F
def face_set(F, k_, kind):
    """n＝ふつう／smile＝口を開けて笑う／joy＝目も笑う／worry＝八の字のまゆ・への字の口"""
    f = F[k_]; vis(f["base"], kind == "n"); vis(f["open"], kind in ("smile", "joy")); vis(f["arc"], kind == "joy"); vis(f["eyes"], kind != "joy"); vis(f["frown"], kind == "worry"); vis(f["brow"], kind == "worry")

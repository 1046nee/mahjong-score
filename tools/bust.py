# -*- coding: utf-8 -*-
"""投稿の1枚で、Mリーガーの名前の横に置く3Dの上半身（2026-12-11 ユーザーの判断: 実在の選手と直接結びつけず、3Dのキャラの横に名前を書くのはOK）。
3Dの選手は tools/b3d/scene.py の --sheet <id> --bust で書き出した PNG（透明な地）。名簿（実名）は非公開の まじゃすこ素材/3d/roster.json、
画像は まじゃすこ素材/3d/bust/<id>_bust.png。名簿にいない人（今季のMリーガーでない人）は None を返す。
書き出し: <bpyの入ったpython> tools/b3d/scene.py --roster まじゃすこ素材/3d/roster.json --sheet p01 --bust --out まじゃすこ素材/3d/bust --size 400x400 --samples 24
（環境変数 BUST_Y=.42 BUST_Z=1.40 BUST_TZ=1.30 で頭の上に少し余白）
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D3 = os.path.join(ROOT, "まじゃすこ素材", "3d")
_R = None


def _roster():
    global _R
    if _R is None:
        p = os.path.join(D3, "roster.json")
        _R = {v["name"]: k for k, v in json.load(open(p, encoding="utf-8"))["people"].items()} if os.path.exists(p) else {}
    return _R


def bust(name, face=False):
    """名前 → 余白を切った上半身の PNG の file:/// URL（無ければ None）。face=True は頭の所だけ（丸の中に大きく入れる顔）"""
    pid = _roster().get(name)
    if not pid: return None
    src = os.path.join(D3, "bust", f"{pid}_bust.png")
    if not os.path.exists(src): return None
    out = os.path.join(D3, "bust", f"{pid}_{'face' if face else 'trim'}.png")
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src):
        from PIL import Image
        im = Image.open(src).convert("RGBA"); bb = im.getbbox()
        if bb:
            l, t, r, b = bb; w = r - l; side = max(w, b - t)      # 正方形に（顔が上・胴が下）
            if face: side = int((b - t) * .62)                      # 頭（髪のてっぺんから首のあたりまで）
            cx = (l + r) // 2; top = t - (int(side * .04) if face else 0)
            im = im.crop((cx - side // 2, top, cx - side // 2 + side, top + side))
        im.save(out)
    return "file:///" + out.replace("\\", "/")


def img_tag(name, cls="bu", face=False):
    u = bust(name, face)
    return f'<img class="{cls}" src="{u}">' if u else ""

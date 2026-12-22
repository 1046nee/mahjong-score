# -*- coding: utf-8 -*-
"""動画に1〜2人混ぜる、特徴のある人（2026-12-22 ユーザーの指定）。
髪型・髪の色・眼鏡は名簿のMリーガーをもとにし、**服は架空のユニフォーム**（どのチームの柄・色の組み合わせとも違う物）。
最後にまじゃすこを紹介する＝宣伝の動画なので、実在の選手と分かる見た目にしない（ユーザーの決定）。名前もチーム名も出さない。
使い方: FOLK[席] = guest(person(_R, "p01"), "緑ぎざ")
"""
FAKE = {"赤しま": (("rings", ["#C9362E", "#F6F4EE"]), "#F6F4EE", "#F6F4EE"),      # (胴の柄, えり, そで)
        "緑ぎざ": (("zigzag", ["#2F9362", "#F4E9C8"]), "#F4E9C8", "#2F9362"),
        "赤チェック": (("plaid", ["#B8343A", "#F3E3C6", "#6E1F2A"]), "#F3E3C6", "#B8343A"),
        "緑水玉": (("dots", ["#4DB089", "#FFFFFF"]), "#FFFFFF", "#4DB089"),
        "紫ぎざ": (("zigzag", ["#6B4FA0", "#F2C94C"]), "#F2C94C", "#6B4FA0"),
        "水色しま": (("rings", ["#4AA8C9", "#FFFFFF"]), "#FFFFFF", "#FFFFFF")}
def guest(P, name):
    u, c, s = FAKE[name]; P = dict(P, uniform=u, collar=c, sleeve=s); P.pop("belly", None); return P

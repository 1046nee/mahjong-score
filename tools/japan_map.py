# -*- coding: utf-8 -*-
"""日本地図（SVG）の共通部品（2026-12-09〜。Mリーグのショップとイベントの1枚で同じ見た目にする）。
輪郭は tools/data/japan_outline.json（Natural Earth・world-atlas 2.0.2・ISC から作った。メルカトル）。
地方ごとに地の色を変えたカラフルな地図。範囲は北海道の北端（宗谷・知床）から九州の南端・屋久島まで（沖縄は入れない）。
使い方: svg = japan_svg(marks)  marks = [(経度, 緯度, 札の文字, 色, (札のずれx, ずれy), 大きさ"l"|"m"|"s", 点線か)]
"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JP = json.load(open(os.path.join(ROOT, "tools", "data", "japan_outline.json"), encoding="utf-8"))
VIEW = (40, -10, 990, 1095)      # x, y, 幅, 高さ（宗谷 y≈21・知床 x≈955・屋久島 y≈1060 が入る）
# 地方の地の色（経度・緯度の四角で大まかに塗り、輪郭で切り抜く）。一気通貫ツアーの地図のように地方ごとに色を分ける
REGIONS = [((139.0, 146.5, 41.35, 46.0), "#CDE8F6"),      # 北海道
           ((139.0, 143.0, 37.0, 41.35), "#D6EFD8"),      # 東北
           ((138.5, 141.2, 34.8, 37.0), "#FDE3D6"),       # 関東
           ((135.9, 138.9, 34.5, 37.9), "#FFF1C7"),       # 中部
           ((134.2, 136.5, 33.3, 35.9), "#E9DDF5"),       # 近畿
           ((130.8, 134.6, 32.7, 36.0), "#D9EFEA"),       # 中国・四国
           ((128.5, 132.2, 30.0, 34.3), "#FBD9E3")]       # 九州


def merc(la): return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))
def pos(lo, la): return ((lo - JP["L0"]) / (JP["L1"] - JP["L0"]) * JP["W"], (JP["T"] - merc(la)) / (JP["T"] - JP["B"]) * JP["H"])


def japan_svg(marks, cls="map"):
    def band(lo0, lo1, la0, la1):
        ax, ay = pos(lo0, la1); bx, by = pos(lo1, la0); return f'<rect x="{ax:.0f}" y="{ay:.0f}" width="{bx - ax:.0f}" height="{by - ay:.0f}"'
    fills = "".join(f'{band(*r)} fill="{c}"/>' for r, c in REGIONS)
    pins = labels = ""
    SZ = {"l": (16, 6, 56, 34), "m": (12, 5, 52, 31), "s": (10, 4, 48, 29)}      # 点の半径・白い縁・札の高さ・文字
    for lo, la, txt, c, (dx, dy), sz, dash in marks:
        r, sw, h, fs = SZ[sz]; x, y = pos(lo, la); w = fs * len(txt) * .98 + 36
        lx, ly = x + dx, y + dy
        labels += (f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{lx:.0f}" y2="{ly:.0f}" stroke="{c}" stroke-width="{4 if sz == "l" else 3}"{" stroke-dasharray=\"8 6\"" if dash else ""}/>'
                   f'<rect x="{lx - w / 2:.0f}" y="{ly - h / 2:.0f}" width="{w:.0f}" height="{h}" rx="{h / 2:.0f}" fill="{c}" stroke="#fff" stroke-width="5"/>'
                   f'<text x="{lx:.0f}" y="{ly + fs * .36:.0f}" text-anchor="middle" font-size="{fs}" font-weight="900" fill="#fff">{txt}</text>')
        pins += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{c}" stroke="#fff" stroke-width="{sw}"/>'
    x, y, w, h = VIEW
    return (f'<svg viewBox="{x} {y} {w} {h}" class="{cls}"><defs><clipPath id="jpc"><path d="{JP["d"]}"/></clipPath></defs>'
            f'<path d="{JP["d"]}" fill="#F4F8F7"/><g clip-path="url(#jpc)">{fills}</g>'
            f'<path d="{JP["d"]}" fill="none" stroke="#7FB5AA" stroke-width="3"/>{labels}{pins}</svg>')

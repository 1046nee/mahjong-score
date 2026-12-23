# -*- coding: utf-8 -*-
"""「職場で麻雀大会」の奥の壁に映す、イラスト入りのポスター（2026-12-23 ユーザーの指定「キャッチーな雰囲気」）。
  python3 tools/b3d/poster_shot.py <出力.png>   → 1800x750。shokuba3d.py に環境変数 POSTER_PNG で渡す
絵: 社内の掲示らしい白地に、ハチマキをした牌のキャラ2人と牌4枚だけ（「キャッチー過ぎず、ほどよい感じで」＝ユーザーの指定。光や紙ふぶきは足さない）。牌の絵は assets/tiles
"""
import os, sys
from playwright.sync_api import sync_playwright
R_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); OUT = sys.argv[1]
import base64
T = lambda n: "data:image/svg+xml;base64," + base64.b64encode(open(os.path.join(R_, "assets", "tiles", n + ".svg"), "rb").read()).decode()
INK = "#23323A"
def chara(x, y, t, col, tilt, mouth, armL, armR):
    """牌のキャラ: 牌が体。上の余白に顔、ハチマキ、ネクタイ、手足"""
    L = lambda d: f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>'
    return f'''<g transform="translate({x} {y}) rotate({tilt})">{L("M-38 150 L-46 212 L-66 214")}{L("M38 150 L50 208 L72 206")}{L(armL)}{L(armR)}
    <rect x="-96" y="-150" width="192" height="306" rx="30" fill="#fff" stroke="{INK}" stroke-width="9"/><path d="M-91 118 V126 Q-91 151 -66 151 H66 Q91 151 91 126 V118Z" fill="#F2A33C"/>
    <rect x="-103" y="-128" width="206" height="36" rx="10" fill="{col}" stroke="{INK}" stroke-width="7"/><path d="M100 -112 l44 -20 l-8 26 l12 24z" fill="{col}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>
    <circle cx="-34" cy="-56" r="11" fill="{INK}"/><circle cx="34" cy="-56" r="11" fill="{INK}"/><circle cx="-58" cy="-34" r="12" fill="#F7A9A0"/><circle cx="58" cy="-34" r="12" fill="#F7A9A0"/>{mouth}
    <image href="{T(t)}" x="-56" y="-8" width="112" height="128" preserveAspectRatio="xMidYMid meet"/></g>'''
OPEN = f'<path d="M-24 -42 H24 Q22 -10 0 -10 Q-22 -10 -24 -42Z" fill="#C93A2E" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'; SM = f'<path d="M-18 -38 Q0 -18 18 -38" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
tile = lambda x, y, n, a, w=104: f'<image href="{T(n)}" x="{x - w / 2}" y="{y - w * .68}" width="{w}" height="{w * 1.36}" transform="rotate({a} {x} {y})"/>'
H = f'''<style>*{{margin:0}}body{{width:1800px;height:750px;overflow:hidden}}</style><svg width="1800" height="750" viewBox="0 0 1800 750" font-family="Noto Sans JP" font-weight="900"><rect width="1800" height="750" fill="#FBFAF4"/><rect y="640" width="1800" height="110" fill="#DDEFE6"/><rect x="22" y="22" width="1756" height="706" rx="22" fill="none" stroke="#177083" stroke-width="8"/>
<g transform="translate(330 500) scale(.86) translate(0 0)">{chara(0, 0, "z7", "#E5483B", -5, SM, "M-92 10 L-140 -50 L-128 -112", "M92 30 L136 64 L104 100")}</g><g transform="translate(1470 500) scale(.86)">{chara(0, 0, "p1", "#2F7DD1", 5, SM, "M-92 30 L-136 64 L-104 100", "M92 10 L140 -50 L128 -112")}</g>
<g text-anchor="middle"><text x="900" y="140" font-size="70" fill="{INK}" letter-spacing="6">本日の議題</text><path d="M690 172 H1110" stroke="#177083" stroke-width="8" stroke-linecap="round"/><text x="900" y="452" font-size="270" letter-spacing="14" fill="#D8362C">麻雀</text></g>
{tile(690, 602, "m1", -4)}{tile(830, 602, "s1", 2)}{tile(970, 602, "z6", -2)}{tile(1110, 602, "p5", 4)}</svg>'''
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 1800, "height": 750}); g.set_content(H); g.wait_for_timeout(400); g.screenshot(path=OUT); b.close()

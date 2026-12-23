# -*- coding: utf-8 -*-
"""Xに出す1枚: 雀魂「天上の戦」に入れるのは444人に1人（2026-12-23）。記事 blog-jantama-tenjou と同じ数字（make_tenjou_article.py から読む）。
場所＝夜の卓に、裏向きの牌が444枚。1枚だけ金色に光る。出力: まじゃすこ素材/x/jantama-tenjou/tenjou.png（1080×1350を2倍）
使い方: python3 tools/jantama_tenjou_sheet.py   （Playwright。通信でフォントを読む）
"""
import os, re, sys, base64
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from playwright.sync_api import sync_playwright
src = open(os.path.join(ROOT, "tools/make_tenjou_article.py"), encoding="utf-8").read()
ALL4, KON4 = map(int, re.search(r"^ALL4, KON4.*?= (\d+), (\d+)", src, re.M).groups())
ONE = round(ALL4 / KON4); assert ONE == 444
C, RW, W, H = 37, 12, 25, 33
OUT = os.path.join(ROOT, "まじゃすこ素材/x/jantama-tenjou"); os.makedirs(OUT, exist_ok=True)
gx, gy = 18, 5
hai = "".join(f'<i style="left:{x * (W + 2)}px;top:{y * (H + 3)}px"></i>' for y in range(RW) for x in range(C) if not (abs(x - gx) <= 1 and abs(y - gy) <= 1))
n = hai.count("<i") + 9
assert n == ONE
hai += "".join(f'<i style="left:{x * (W + 2)}px;top:{y * (H + 3)}px"></i>' for y in range(gy - 1, gy + 2) for x in range(gx - 1, gx + 2) if (x, y) != (gx, gy))
html = f'''<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@700;900&family=Barlow+Condensed:wght@800&display=swap" rel="stylesheet">
<style>*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1350px;font-family:"Noto Sans JP";font-weight:900;color:#fff;background:radial-gradient(circle at 50% 46%,#1C7A80 0,#0E5B69 38%,#07343E 78%);position:relative;overflow:hidden}}
b.n{{font-family:"Barlow Condensed";font-weight:800;color:#FFC93C;line-height:.8}}
h1{{position:absolute;left:0;right:0;top:52px;text-align:center;font-size:46px;line-height:1.3}}
.big{{position:absolute;left:0;right:0;top:122px;text-align:center;font-size:92px;line-height:1;white-space:nowrap}}.big b{{font-size:214px;letter-spacing:-2px;margin:0 6px}}
.f{{position:absolute;left:{(1080 - C * (W + 2) + 2) // 2}px;top:352px;width:{C * (W + 2)}px;height:{RW * (H + 3)}px}}
.f i{{position:absolute;width:{W}px;height:{H}px;border-radius:4px;background:linear-gradient(#4FA3AF 0 80%,#F7F2E3 80%)}}
.k{{position:absolute;left:{gx * (W + 2) + W / 2 - 58}px;top:{gy * (H + 3) + H / 2 - 78}px;width:116px;height:156px;border-radius:15px;background:linear-gradient(#FFE9A6,#FFC93C 55%,#E0A100);box-shadow:0 0 0 7px #07343E,0 0 70px 34px rgba(255,201,60,.62);display:flex;align-items:center;justify-content:center;font-size:44px;line-height:1.05;color:#5A3B00;text-align:center}}
.d{{position:absolute;left:0;right:0;top:796px;text-align:center;font-size:23px;font-weight:700;color:#BFE0DC}}
.r{{position:absolute;left:60px;right:60px;display:flex;align-items:center;gap:24px}}.r .l{{width:424px;text-align:right;white-space:nowrap;font-size:34px}}.r .l b{{font-size:80px;margin-right:4px}}.r p{{font-size:32px;line-height:1.35}}.r small{{display:block;font-size:22px;font-weight:700;color:#BFE0DC}}
.e{{position:absolute;left:60px;right:60px;bottom:34px;display:flex;justify-content:space-between;align-items:center;font-size:19px;font-weight:700;color:#BFE0DC;line-height:1.5}}</style>
<h1>雀魂「天上の戦」に入れるのは</h1><div class="big"><b class="n">{ONE}</b>人に<b class="n">1</b>人</div>
<div class="f">{hai}<div class="k">魂<br>天</div></div>
<div class="d">牌は{ONE}枚。光っている1枚だけが、卓に着ける</div>
<div class="r" style="top:858px"><div class="l">約<b class="n">4,100</b>人</div><p>入れる人（四麻・推計）<small>魂天に着いたアカウントの累計</small></p></div>
<div class="r" style="top:962px"><div class="l"><b class="n">1,000〜2,000</b>人</div><p>実際に打つ人の予想<small>まじゃすこの見立て。順位表で答え合わせ</small></p></div>
<div class="r" style="top:1066px"><div class="l">上位<b class="n">100</b>人</div><p>段位アイコンの絵が変わる<small>10位までは称号、1位はフレームも</small></p></div>
<div class="r" style="top:1170px"><div class="l"><b class="n">56</b>日</div><p>12/23 12:00 〜 2/17 5:59<small>段位は下がらない。動くのは新しいレート「MR」</small></p></div>
<div class="e"><span>人数は非公式の集計（2026年11月22日）から計算。非公式の投稿です</span><span style="font-size:26px;font-weight:900;color:#fff">majasco.jp</span></div>'''
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    g.set_content(html); g.wait_for_timeout(1500); g.evaluate("document.fonts.ready")
    print("字体", g.evaluate("[document.fonts.check('900 20px \"Noto Sans JP\"','魂'),document.fonts.check('800 20px \"Barlow Condensed\"')]"))
    print("はみ出し", g.evaluate("[...document.querySelectorAll('.r .l,.r p,.big,.e span')].filter(e=>e.scrollWidth>e.clientWidth+1&&e.clientWidth).map(e=>e.textContent)"))
    g.screenshot(path=os.path.join(OUT, "tenjou.png")); b.close()

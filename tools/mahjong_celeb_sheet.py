# -*- coding: utf-8 -*-
"""麻雀プロの資格を持つ芸能人・麻雀好きで知られる芸能人（Xの投稿用の1枚。2026-12-11 ユーザーの依頼）。
プロ資格・団体・合格の時期・麻雀の実績はすべて Wikipedia の各人の記事で確かめた（2026-12-11 に取得）。
顔写真は使わない（本人の写真の権利の問題があるため）。文字と団体の色だけで見せる。
出力: まじゃすこ素材/x/mahjong-celeb/mahjong-celeb.png
実行: python tools/mahjong_celeb_sheet.py
"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402
from bust import img_tag  # noqa: E402
from catchy import CSS as CY, FONT_LINK, ICON  # noqa: E402


def pai(n): return f'<span class="pai">{n[0]}</span>'      # 顔のない人は、名前の頭の1字を麻雀牌の形の札に

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mahjong-celeb")
D = {k: v[0] for k, v in MT.DANTAI.items()}

# Mリーガーになった芸能人: (名前, 本業, 団体, Mリーグのチーム, ひとこと)
ML = [("萩原聖人", "俳優・声優", "連盟", "TEAM RAIDEN / 雷電", "2018年の開幕からMリーガー。芸能界きっての打ち手"),
      ("鈴木大介", "将棋のプロ棋士", "連盟", "BEAST X", "2019年度の麻雀最強戦で最強位。将棋と麻雀の両方のプロ"),
      ("岡田紗佳", "モデル・タレント", "連盟", "KADOKAWAサクラナイツ", "元non-no専属モデル"),
      ("伊達朱里紗", "声優", "連盟", "KONAMI麻雀格闘倶楽部", "81プロデュース所属の声優"),
      ("中田花奈", "元乃木坂46", "連盟", "BEAST X", "在籍中から麻雀好きを公言。冠番組も"),
      ("佐野ひなこ", "グラビア・女優", "最高位戦", "セガサミーフェニックス", "2024年1月にプロテスト合格")]
# プロ資格を持つ芸能人: (名前, 本業, 団体, 合格・入会, ひとこと)
PRO = [("児嶋一哉", "アンジャッシュ", "協会", "2003年入会", "麻雀サイト「こじまーじゃん」。番組MCも"),
       ("熊切あさ美", "タレント", "協会", "第6期", "番組の企画をきっかけに受験して合格"),
       ("篠原冴美", "グラビア", "連盟", "2017年に協会で合格→今は連盟", "麻雀最強戦2023「女たちの殴り合い」優勝"),
       ("山本ひかる", "女優", "RMU", "2018年", "YouTube「山本ひかるの麻雀教室」"),
       ("椿彩奈", "モデル・タレント", "協会", "2021年8月", "SNSで合格を報告"),
       ("兼光タカシ", "プラス・マイナス", "協会", "2021年11月", "合格と結婚を同時に発表"),
       ("田口淳之介", "元KAT-TUN", "協会", "2022年3月", "リーグ戦・放送対局に出場"),
       ("浅香唯", "歌手", "協会", "2022年", "YouTubeの対局でダブル役満をアガったのが話題に")]
# 麻雀好きで知られる: (名前, 本業, 実績)
FAN = [("風間杜夫", "俳優", "『THEわれめDEポン』で8回優勝（うち5連覇）"),
       ("坂上忍", "俳優・司会", "『われポン』の常連。麻雀牌だけは潔癖症でも平気"),
       ("堀江貴文", "実業家", "麻雀最強戦の著名人代表で2016年・2020年に優勝"),
       ("じゃい", "インスタントジョンソン", "腕前はプロ級。AbemaTVの新春オールスター麻雀でチーム優勝"),
       ("小沢一敬", "スピードワゴン", "児嶋一哉いわく「全員の配牌を覚えている」"),
       ("本郷奏多", "俳優", "AbemaTVの新春オールスター麻雀大会に出演")]


def chip(d): return f'<i class="dt" style="--d:{D.get(d, "#8A9A97")}">{d}</i>'


def html():
    ml = "".join(f'<div class="c ml" style="--t:{MT.TCOL[t][0]};--f:{"#1F1F1F" if "雷電" in t else "#fff"}">{img_tag(n)}<div><b>{n}</b><span class="jb">{job}</span>{chip(d)}<p><u>{t}</u>{s}</p></div></div>' for n, job, d, t, s in ML)
    pro = "".join(f'<div class="c">{pai(n)}<b>{n}</b><span class="jb">{job}</span>{chip(d)}<em>{y}</em><p>{s}</p></div>' for n, job, d, y, s in PRO)
    fan = "".join(f'<div class="c fan">{pai(n)}<b>{n}</b><span class="jb">{job}</span><p>{s}</p></div>' for n, job, s in FAN)
    leg = "".join(f'<span>{chip(k)}{v}</span>' for k, v in [("連盟", "日本プロ麻雀連盟"), ("協会", "日本プロ麻雀協会"), ("最高位戦", "最高位戦日本プロ麻雀協会"), ("RMU", "RMU")])
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
{FONT_LINK}<style>
{CY}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 28px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 9px 12px; }}
header h1 {{ flex: 1; font-size: 26px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.leg {{ display: flex; flex-wrap: wrap; gap: 4px 12px; background: #fff; border-radius: 10px; padding: 6px 10px; margin-top: 7px; font-size: 10.5px; font-weight: 800; color: #4F5C5A; }}
.sc {{ margin-top: 8px; }} .sc .g {{ position: relative; padding: 6px 7px 7px; }} .sc .wm {{ width: 130px; height: 130px; }}
h2 {{ position: relative; display: flex; align-items: center; gap: 6px; font-size: 15px; font-weight: 900; color: #fff; background: var(--s); padding: 3px 9px 4px; }} h2 .hi svg {{ width: 17px; height: 17px; display: block; }} h2 small {{ font-size: 11px; color: #fff; opacity: .85; margin-left: 6px; }}
.g {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 5px; }} .g4 {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }}
.c {{ background: #fff; border-radius: 9px; padding: 5px 8px 6px; position: relative; box-shadow: 0 1px 2px rgba(0,0,0,.10); }}
.pai {{ float: left; width: 30px; height: 40px; margin: 1px 7px 2px 0; border-radius: 5px; background: #FFFDF6; border: 2px solid var(--s); box-shadow: 0 3px 0 var(--s); display: flex; align-items: center; justify-content: center; padding-bottom: 2px; font-size: 17px; font-weight: 900; color: var(--s); }}
.c b {{ font-size: 15px; font-weight: 900; margin-right: 4px; }} .jb {{ font-size: 10px; font-weight: 800; color: #6B7A77; }}
.dt {{ font-style: normal; display: inline-block; font-size: 9.5px; font-weight: 900; color: #fff; background: var(--d); border-radius: 4px; padding: 0 5px; margin-left: 4px; vertical-align: 1px; }}
.c em {{ font-style: normal; display: block; font-size: 10px; font-weight: 900; color: #177083; margin-top: 1px; }}
.c p {{ font-size: 10px; font-weight: 700; color: #33403D; line-height: 1.45; margin-top: 2px; }}
.ml {{ display: flex; gap: 6px; align-items: flex-start; }} .ml > div {{ min-width: 0; }} .ml .bu {{ flex: none; width: 50px; height: 50px; border-radius: 9px; background: color-mix(in srgb, var(--t) 25%, #fff); border: 2px solid var(--t); object-fit: contain; object-position: bottom; }} .ml u {{ text-decoration: none; display: table; font-size: 9.5px; font-weight: 900; color: var(--f); background: var(--t); border-radius: 4px; padding: 1px 5px 0; margin-bottom: 2px; }}
.fan {{ background: #fff; }}
.src {{ font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 6px; line-height: 1.5; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 8px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><h1>麻雀プロの資格を持つ芸能人、こんなにいる<small>Mリーガーになった人から、プロテストに合格したタレント・芸人・歌手まで</small></h1>{logo_html()}</header>
<div class="leg">{leg}</div>
<div class="sc cy" style="--s:#C92F42;--c:#C92F42"><span class="wm">{ICON["crown"]}</span><h2><span class="hi">{ICON["crown"]}</span>Mリーガーになった芸能人<small>{len(ML)}人・今季も出場中</small></h2><div class="g">{ml}</div></div>
<div class="sc cy" style="--s:#177083;--c:#177083"><span class="wm">{ICON["star"]}</span><h2><span class="hi">{ICON["star"]}</span>プロテストに合格した芸能人<small>{len(PRO)}人</small></h2><div class="g g4">{pro}</div></div>
<div class="sc cy" style="--s:#E07A1F;--c:#E07A1F"><span class="wm">{ICON["heart"]}</span><h2><span class="hi">{ICON["heart"]}</span>プロではないけど、麻雀好きで知られる<small>番組や大会での実績</small></h2><div class="g">{fan}</div></div>
<p class="src">プロの資格・団体・時期・実績は Wikipedia の各人の記事で確かめた（2026年12月11日時点）。合格の時期は記事に書かれている年・期。所属団体は変わることがある。</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>2026年12月11日時点</span></footer>
<script>document.fonts.ready.then(() => document.body.dataset.fit = 1);</script>
</body></html>"""


def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(html())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(400)
        h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
        from catchy import CENTER_JS; print("文字の上下のずれ", pg.evaluate(CENTER_JS))
        over = pg.evaluate("[...document.querySelectorAll('.c')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mahjong-celeb.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over)
    os.remove(hp)


if __name__ == "__main__":
    render()

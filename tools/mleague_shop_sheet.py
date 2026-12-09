# -*- coding: utf-8 -*-
"""Mリーグ オフィシャルショップの紹介（Xの投稿用の1枚。2026-12-09 ユーザーの依頼）。
ショップで買えるもの・できること・全国の店舗（地図）・店舗限定のアイテムを、ショップの商品画像を使って細かく紹介する。
商品と値段は m-league.jp の「M.LEAGUE OFFICIAL SHOP 情報」のラインナップ（2026-27。ドラフトの新しい選手のタオルがある）、
店舗と期間は同じページと POP UP STORE のお知らせ（2026-12-09 に確認）。
商品画像は公式のラインナップの画像から切り出したもの（非公開の素材リポジトリ まじゃすこ素材/x/mleague-shop/src/）。公開サイトには載せない。
地図は tools/data/japan_outline.json（mleague_events_map.py と同じ）。
出力: まじゃすこ素材/x/mleague-shop/mleague-shop.png
実行: python tools/mleague_shop_sheet.py
"""
import io, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-shop"); SRC = os.path.join(OUT, "src")
JP = json.load(open(os.path.join(ROOT, "tools", "data", "japan_outline.json"), encoding="utf-8"))
TODAY = "2026-12-09"


def img(name): return "file:///" + os.path.join(SRC, name).replace("\\", "/")
def merc(la): return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))
def pos(lo, la): return ((lo - JP["L0"]) / (JP["L1"] - JP["L0"]) * JP["W"], (JP["T"] - merc(la)) / (JP["T"] - JP["B"]) * JP["H"])


# 常設の4店（名前, 地図の札, 経度, 緯度, 店, 階, 時間, 限定パーカーの色の画像, 色）
SHOPS = [("東京", 139.774, 35.682, "丸善 日本橋店", "3階", "9:30〜20:30", "parka_tokyo", "金"),
         ("大阪", 135.499, 34.707, "MARUZEN＆ジュンク堂書店 梅田店", "2階", "11:00〜20:00", "parka_osaka", "黄緑"),
         ("札幌", 141.355, 43.059, "MARUZEN＆ジュンク堂書店 札幌店", "地下2階", "10:00〜21:00", "parka_sapporo", "水色"),
         ("博多", 130.420, 33.590, "丸善 博多店（JR博多シティ）", "8階", "10:00〜20:00", "parka_hakata", "ピンク")]
# 期間限定の POP UP STORE（2026-27）
POPS = [("名古屋", 136.906, 35.170, "丸善 名古屋本店", "2026-09-12", "2026-10-02", "9/12〜10/2"),
        ("高松", 134.050, 34.341, "ジュンク堂書店 高松店（瓦町FLAG）", "2026-10-10", "2026-10-23", "10/10〜10/23"),
        ("伊勢崎", 139.197, 36.311, "丸善 スマーク伊勢崎店", "2026-11-14", "2026-11-29", "11/14〜11/29"),
        ("滋賀", 135.960, 35.022, "ジュンク堂書店 滋賀草津店", "2026-12-05", "2026-12-18", "12/5〜12/18"),
        ("新潟", 139.060, 37.912, "ジュンク堂書店 新潟店（プラーカ1）", "2026-12-19", "2026-12-31", "12/19〜12/31")]
GOODS = [("towel.jpg", "ジャガードフェイスタオル", "3,630円", "40人全員。選手の名前入り"),
         ("tee.jpg", "チームロゴ エナメルプリントTシャツ", "4,400円", "10チーム・M/L/XL"),
         ("tag.jpg", "ウーブン（織）フライトタグ", "1,320円", "10チーム"),
         ("bear.jpg", "ご当地ベア ボールチェーンマスコット", "2,750円", "チームカラーのくま（GOTOUCHI BEAR）"),
         ("mug.jpg", "サーモマグ", "3,630円", "チームロゴ・リーグロゴ"),
         ("kurutoga.jpg", "クルトガ アドバンス", "1,320円", "10チーム"),
         ("jetstream.jpg", "ジェットストリーム 4&1", "2,420円", "Lite touch ink")]


def html():
    # 地図: 常設＝緑の大きな丸・POP UP＝オレンジ（終わったものは灰）
    OFF = {"東京": (95, 50), "大阪": (20, 140), "札幌": (-140, 0), "博多": (10, -75),
           "名古屋": (70, 90), "高松": (-90, 95), "伊勢崎": (-130, -50), "滋賀": (-60, -85), "新潟": (-130, -40)}
    pins = labels = ""
    def tag(x, y, t, c, w):
        return (f'<rect x="{x - w / 2:.0f}" y="{y - 27:.0f}" width="{w}" height="54" rx="27" fill="{c}" stroke="#fff" stroke-width="5"/>'
                f'<text x="{x:.0f}" y="{y + 12:.0f}" text-anchor="middle" font-size="32" font-weight="900" fill="#fff">{t}</text>')
    for n, lo, la, *_ in SHOPS:
        x, y = pos(lo, la); dx, dy = OFF[n]
        labels += f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + dx:.0f}" y2="{y + dy:.0f}" stroke="#177083" stroke-width="4"/>' + tag(x + dx, y + dy, n, "#177083", 110)
        pins += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="14" fill="#177083" stroke="#fff" stroke-width="5"/>'
    for n, lo, la, _, a, b, _ in POPS:
        x, y = pos(lo, la); dx, dy = OFF[n]; c = "#9AA8A4" if b < TODAY else "#E75620"
        labels += f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + dx:.0f}" y2="{y + dy:.0f}" stroke="{c}" stroke-width="3"/>' + tag(x + dx, y + dy, n, c, 34 * len(n) + 40)
        pins += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{c}" stroke="#fff" stroke-width="4"/>'
    x0, y0 = pos(128.9, 44.6); x1, y1 = pos(145.9, 31.0)
    svg = f'<svg viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}" class="map"><path d="{JP["d"]}" fill="#fff" stroke="#9FC3BD" stroke-width="3"/>{labels}{pins}</svg>'

    shops = "".join(f'<div class="sp"><b>{n}</b><p>{s}<br><small>{f}・{t}</small></p></div>' for n, _, _, s, f, t, _, _ in SHOPS)
    def pst(a, b): return "終了" if b < TODAY else ("開催中" if a <= TODAY else "これから")
    pops = "".join(f'<div class="pp {"dn" if b < TODAY else "now" if a <= TODAY else "nx"}"><em>{pst(a, b)}</em><b>{n}</b><span>{d}</span><small>{s}</small></div>' for n, _, _, s, a, b, d in POPS)
    lim = [(n, img, col) for n, _, _, _, _, _, img, col in SHOPS] + [("名古屋", "parka_nagoya", "赤"), ("POP UP", "parka_popup", "青緑"), ("EC", "parka_ec", "白")]
    parkas = "".join(f'<div class="pk"><span class="ph"><img src="{img(f + ".jpg")}"></span><b>{n}限定</b><small>{c}</small></div>' for n, f, c in lim)
    goods = "".join(f'<div class="gd"><span class="gi"><img src="{img(f)}"></span><b>{nm}</b><p><u>{pr}</u>{sub}</p></div>' for f, nm, pr, sub in GOODS)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=block" rel="stylesheet">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 14px 18px 30px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 8px 14px; }}
header .ml {{ flex: none; background: #fff; border-radius: 8px; width: 62px; height: 52px; display: flex; align-items: center; justify-content: center; margin-right: 12px; }} header .ml img {{ max-height: 44px; max-width: 54px; display: block; }}
header h1 {{ flex: 1; font-size: 26px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 13px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.box {{ background: #fff; border-radius: 12px; padding: 10px 13px; margin-top: 10px; }}
h3 {{ font-size: 18px; font-weight: 900; color: #177083; margin-bottom: 6px; display: flex; align-items: baseline; gap: 8px; }} h3 small {{ font-size: 12px; color: #5E6B69; font-weight: 800; }}
.lead {{ font-size: 13.5px; font-weight: 700; line-height: 1.6; color: #33403D; margin: 10px 4px 0; }} .lead b {{ color: #E75620; }}
.can {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; }}
.can div {{ background: #F2F8F6; border-radius: 10px; padding: 7px 8px; }} .can b {{ display: block; font-size: 14px; font-weight: 900; color: #177083; }} .can p {{ font-size: 11.5px; font-weight: 700; line-height: 1.5; color: #33403D; }}
/* 限定パーカー */
.pks {{ display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; }}
.pk {{ text-align: center; }} .pk .ph {{ display: flex; align-items: center; justify-content: center; height: 132px; border-radius: 12px; overflow: hidden; background: #fff; border: 2px solid #E6EEEC; }}
.pk img {{ max-width: 100%; max-height: 128px; display: block; }} .pk b {{ display: block; font-size: 13px; font-weight: 900; margin-top: 3px; }} .pk small {{ font-size: 11px; font-weight: 800; color: #5E6B69; }}
.pkn {{ display: flex; gap: 14px; align-items: center; font-size: 12.5px; font-weight: 700; margin-top: 6px; color: #33403D; line-height: 1.5; }} .pkn u {{ text-decoration: none; font-size: 24px; font-weight: 900; color: #E75620; white-space: nowrap; }}
/* 地図と店舗 */
.mp {{ display: grid; grid-template-columns: 430px minmax(0, 1fr); gap: 10px; align-items: start; }} .map {{ width: 100%; display: block; }}
.sp {{ display: grid; grid-template-columns: 46px minmax(0, 1fr); gap: 6px; align-items: center; padding: 5px 0; border-top: 1px solid #E3ECEA; }} .sp:first-child {{ border-top: 0; }}
.sp b {{ font-size: 15px; font-weight: 900; color: #fff; background: #177083; border-radius: 14px; text-align: center; padding: 2px 0; }} .sp p {{ font-size: 12.5px; font-weight: 800; line-height: 1.4; }} .sp small {{ font-size: 11.5px; color: #5E6B69; }}
.pp {{ display: grid; grid-template-columns: 58px 58px minmax(0, 1fr); gap: 2px 6px; align-items: center; padding: 4px 0; border-top: 1px dashed #E3ECEA; }} .pp em {{ font-style: normal; font-size: 10.5px; font-weight: 900; color: #fff; border-radius: 8px; text-align: center; padding: 1px 0; }}
.pp.dn em {{ background: #9AA8A4; }} .pp.now em {{ background: #E75620; }} .pp.nx em {{ background: #177083; }} .pp b {{ font-size: 14px; font-weight: 900; }} .pp span {{ font-size: 12px; font-weight: 900; color: #33403D; }} .pp small {{ grid-column: 2 / span 2; font-size: 11px; font-weight: 700; color: #5E6B69; }}
.pp.dn b, .pp.dn span {{ color: #8A9A97; }}
.sub {{ font-size: 13px; font-weight: 900; color: #177083; margin: 6px 0 2px; }}
/* グッズ */
.gds {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; }}
.gd {{ border: 1.5px solid #E3ECEA; border-radius: 10px; padding: 6px; }} .gd .gi {{ display: block; height: 130px; display: flex; align-items: center; justify-content: center; overflow: hidden; }} .gd img {{ max-width: 100%; max-height: 130px; display: block; }}
.gd b {{ display: block; font-size: 13.5px; font-weight: 900; margin-top: 4px; }} .gd p {{ font-size: 11.5px; font-weight: 700; color: #5E6B69; }} .gd u {{ text-decoration: none; font-size: 16px; font-weight: 900; color: #E75620; margin-right: 6px; }}
.gd.wide {{ grid-column: span 2; }}
.nv {{ display: grid; grid-template-columns: 170px minmax(0, 1fr); gap: 10px; align-items: center; }} .nv img {{ width: 100%; border-radius: 8px; display: block; }}
.nv p {{ font-size: 13px; font-weight: 700; line-height: 1.65; }} .nv p b {{ color: #E75620; }}
.src {{ font-size: 10.5px; font-weight: 700; color: #6B7A77; margin-top: 8px; line-height: 1.5; }}
footer {{ position: absolute; left: 18px; right: 18px; bottom: 9px; display: flex; justify-content: space-between; font-size: 10.5px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><span class="ml">{MT.logo("mleague", "M")}</span><h1>Mリーグ オフィシャルショップに行こう<small>買えるもの・できること・全国の店舗（12月9日時点）</small></h1>{logo_html()}</header>
<p class="lead">Mリーグの公式グッズは、丸善・ジュンク堂書店の中にある<b>オフィシャルショップ</b>で買える。常設は<b>東京・大阪・札幌・博多の4店</b>。そのほか、全国を回る<b>POP UP STORE</b>がある。</p>
<div class="box"><h3>ショップでできること</h3><div class="can">
  <div><b>グッズを買う</b><p>ショップでしか買えないアパレル・雑貨。今季の新作は9月から順に発売</p></div>
  <div><b>店舗限定を手に入れる</b><p>店ごとに色がちがう「字牌刻子」パーカー</p></div>
  <div><b>ノベルティをもらう</b><p>5,000円以上買うと先着で「麻雀牌ぷっくりシールセット」</p></div>
  <div><b>選手に会う</b><p>サイン本の受け渡し・2ショット撮影会など。東京店で今年も多数</p></div>
</div></div>
<div class="box"><h3>店舗限定 フルジップパーカー【字牌刻子】<small>L/XL・各9,900円</small></h3>
  <div class="pks">{parkas}</div>
  <div class="pkn"><u>7色</u><span>背中の刻子の字牌と色が、店ごとにちがう。東京＝「東」、博多＝「南」、大阪＝「西」、札幌＝「北」。名古屋・POP UP・ECにも限定の色。リーグロゴは刺しゅう</span></div></div>
<div class="box"><h3>全国のショップ</h3><div class="mp">
  {svg}
  <div><p class="sub">常設のオフィシャルショップ</p>{shops}<p class="sub" style="margin-top:8px">POP UP STORE（2026-27）</p>{pops}</div>
</div></div>
<div class="box"><h3>今季のグッズ<small>オフィシャルショップで発売中のもの（一部）</small></h3><div class="gds">{goods}
  <div class="gd"><span class="gi"><img src="{img('parka_tokyo.jpg')}"></span><b>店舗限定 フルジップパーカー</b><p><u>9,900円</u>上の7色。前はリーグロゴの刺しゅう</p></div>
</div></div>
<div class="box"><h3>買うともらえる</h3><div class="nv"><img src="{img('seal.jpg')}"><p>オフィシャルショップと POP UP STORE で<b>5,000円以上</b>（税込）買うと、先着で<b>「Mリーグ 麻雀牌ぷっくりシールセット」</b>（非売品）。なくなり次第終わり</p></div></div>
<p class="src">商品・値段・店舗・期間は Mリーグ公式サイトの「M.LEAGUE OFFICIAL SHOP 情報」と POP UP STORE のお知らせ（2026年12月9日に確認）。商品の写真は公式のラインナップの画像から。売り切れの場合あり。最新情報は各店舗の公式Xで。公式オンラインストアは現在停止中（2026年10月の不正アクセスのため）</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>Mリーグ公式の発表をもとに作成</span></footer>
<script>document.fonts.ready.then(() => {{ Promise.all([...document.images].map(i => i.complete ? 1 : new Promise(r => i.onload = i.onerror = r))).then(() => document.body.dataset.fit = 1); }});</script>
</body></html>"""


def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(html())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(500)
        h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
        over = pg.evaluate("[...document.querySelectorAll('.gd b, .pk b, .sp p, .pp b')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleague-shop.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over)
    os.remove(hp)


if __name__ == "__main__":
    render()

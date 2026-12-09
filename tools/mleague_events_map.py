# -*- coding: utf-8 -*-
"""Mリーグ 2026-27 のイベントの地図（Xの投稿用。2026-12-09 ユーザーの依頼）。
Mリーグが主催するイベント（全国一気通貫ツアー・開幕のPV・プレミアムナイト・キッズ麻雀フェスティバル）の会場を日本地図に番号で示し、
1つずつ日付・会場・内容を書く。終わったもの（灰）とこれから（オレンジ）を分ける。
日付・会場・出演者は m-league.jp のお知らせ（2026-12-09 に確認）。チームの主催や放送局の主催のイベントは入れない。
地図の形は Natural Earth（world-atlas 2.0.2・ISC）から作った日本の輪郭（tools/data/japan_outline.json）。
出力: まじゃすこ素材/x/mleague-events/mleague-events.png
実行: python tools/mleague_events_map.py
"""
import io, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-events")
JP = json.load(open(os.path.join(ROOT, "tools", "data", "japan_outline.json"), encoding="utf-8"))
TODAY = "2026-12-09"

# (番号, 種類, 名前, 日付(並べる用), 日付の表示, 会場, 都道府県, 経度, 緯度, 内容)
EV = [
    (1, "fest", "キッズ麻雀フェスティバル2026", "2026-08-24", "8/24（月）", "新宿住友ビル 三角広場", "東京", 139.693, 35.692,
     "子どもの大会（抽選100人）・Mリーガーとの対局・質問コーナー。Mリーガー19人が参加"),
    (2, "pv", "開幕戦パブリックビューイング", "2026-09-14", "9/14（月）", "ベルサール汐留", "東京", 139.762, 35.663,
     "開幕式と第1試合を会場で。昨季優勝の風林火山がシャーレを返還"),
    (3, "tour", "全国一気通貫ツアー 北陸", "2026-10-13", "10/13（火）", "ユナイテッド・シネマ金沢", "石川", 136.656, 36.561,
     "解説 HIRO柴田・鈴木たろう・伊達朱里紗"),
    (4, "tour", "全国一気通貫ツアー 北海道", "2026-10-27", "10/27（火）", "ローソン・ユナイテッドシネマ札幌", "北海道", 141.354, 43.068,
     "解説 白鳥翔・朝倉康心・石井一馬"),
    (5, "tour", "全国一気通貫ツアー 東海", "2026-11-10", "11/10（火）", "ユナイテッド・シネマ稲沢", "愛知", 136.807, 35.249,
     "解説 内川幸太郎・竹内元太"),
    (6, "tour", "全国一気通貫ツアー 東北", "2026-11-17", "11/17（火）", "ユナイテッド・シネマ フォルテ宮城大河原", "宮城", 140.730, 38.049,
     "解説 二階堂亜樹・醍醐大"),
    (7, "tour", "全国一気通貫ツアー 九州", "2026-12-01", "12/1（火）", "ユナイテッド・シネマ キャナルシティ13", "福岡", 130.411, 33.589,
     "解説 尻無濱航・松本吉弘ほか"),
    (8, "tour", "全国一気通貫ツアー 近畿", "2026-12-08", "12/8（火）", "ユナイテッド・シネマ大津", "滋賀", 135.880, 35.000,
     "解説 佐々木寿人・瀬戸熊直樹"),
    (9, "night", "プレミアムナイト", "2026-12-17", "12/17（木）", "カナデビアホール", "東京", 139.718, 35.703,
     "全40選手が登壇。抽選会・グッズ販売のあと、2試合を選手と観戦"),
    (10, "tour", "全国一気通貫ツアー 中国", "2027-01-12", "1/12（火）", "MOVIX広島駅", "広島", 132.475, 34.397,
     "中国地方で初めて。解説 園田賢・岡田紗佳・本田朋広"),
    (11, "tour", "全国一気通貫ツアー 四国（1泊2日）", "2027-01-26", "1/26（火）〜27", "湯ノ浦温泉 汐の丸", "愛媛", 132.928, 34.002,
     "選手と写真・宴会のあとPV。ゲスト 日向藍子・東城りお・瑞原明奈（申込は締切）"),
]
KIND = {"tour": ("全国一気通貫ツアー", "#177083"), "pv": ("パブリックビューイング", "#4261AA"), "night": ("プレミアムナイト", "#7B4BA8"), "fest": ("キッズ麻雀フェスティバル", "#16804A")}


def merc(la): return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))
def pos(lo, la): return ((lo - JP["L0"]) / (JP["L1"] - JP["L0"]) * JP["W"], (JP["T"] - merc(la)) / (JP["T"] - JP["B"]) * JP["H"])


def html():
    done = lambda e: e[3] < TODAY
    # 地図: 札は1つずつ置き場所を決める（近い会場で重ならないように）。(dx, dy)＝点から札のまん中までのずれ
    OFF = {"北海道": (-150, 10), "宮城": (120, 0), "石川": (-20, -70), "愛知": (40, 75), "滋賀": (-40, -70), "福岡": (30, -80), "広島": (-40, 95), "愛媛": (110, 75)}
    pins, labels = "", ""
    def tag(x, y, t, c, w=150):
        return (f'<rect x="{x - w / 2:.0f}" y="{y - 27:.0f}" width="{w}" height="54" rx="27" fill="{c}" stroke="#fff" stroke-width="5"/>'
                f'<text x="{x:.0f}" y="{y + 12:.0f}" text-anchor="middle" font-size="33" font-weight="900" fill="#fff">{t}</text>')
    for e in EV:
        if e[6] == "東京": continue
        x, y = pos(e[7], e[8]); c = "#9AA8A4" if done(e) else "#E75620"; dx, dy = OFF[e[6]]
        labels += f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + dx:.0f}" y2="{y + dy:.0f}" stroke="{c}" stroke-width="4"/>' + tag(x + dx, y + dy, f"{e[0]} {e[6]}", c)
        pins += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="11" fill="{c}" stroke="#fff" stroke-width="4"/>'
    tx, ty = pos(139.70, 35.69)
    for k, e in enumerate([e for e in EV if e[6] == "東京"]):
        c = "#9AA8A4" if done(e) else "#E75620"; lx, ly = tx + 150, ty - 10 + k * 64
        labels += f'<line x1="{tx:.0f}" y1="{ty:.0f}" x2="{lx - 75:.0f}" y2="{ly:.0f}" stroke="{c}" stroke-width="3"/>' + tag(lx, ly, f"{e[0]} 東京", c)
    pins += f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="12" fill="#E75620" stroke="#fff" stroke-width="4"/>'
    x0, y0 = pos(128.6, 44.6); x1, y1 = pos(146.0, 30.9)      # 沖縄は会場がないので入れない
    svg = (f'<svg viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}" class="map"><path d="{JP["d"]}" fill="#fff" stroke="#9FC3BD" stroke-width="3"/>{labels}{pins}</svg>')

    def card(e):
        n, k, name, _, d, venue, pref, _, _, body = e
        nm, col = KIND[k]; dn = done(e)
        return (f'<div class="ev{" dn" if dn else ""}" style="--k:{col}"><span class="no">{n}</span><div class="bd">'
                f'<p class="top"><em>{d}</em><i>{"終了" if dn else "これから"}</i></p><h4>{name}</h4>'
                f'<p class="vn">{venue}（{pref}）</p><p class="tx">{body}</p></div></div>')
    cards = "".join(card(e) for e in EV)
    up = [e for e in EV if not done(e)]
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
.top2 {{ display: grid; grid-template-columns: 470px minmax(0, 1fr); gap: 12px; margin-top: 10px; }}
.map {{ width: 100%; display: block; }}
.side {{ display: flex; flex-direction: column; gap: 8px; }}
.box {{ background: #fff; border-radius: 12px; padding: 10px 13px; }} .box h3 {{ font-size: 16px; font-weight: 900; color: #177083; margin-bottom: 4px; }}
.box p {{ font-size: 12.5px; font-weight: 700; line-height: 1.6; color: #33403D; }} .box p b {{ color: #E75620; }}
.box .big {{ font-size: 52px; margin: 2px 0 4px; font-weight: 900; color: #177083; line-height: 1; font-weight: 900; color: #177083; line-height: 1; }} .big small {{ font-size: 15px; }}
.tk {{ display: grid; grid-template-columns: auto 1fr; gap: 2px 8px; font-size: 12.5px; font-weight: 700; margin-top: 4px; }} .tk b {{ color: #177083; }}
.lg {{ display: flex; gap: 12px; font-size: 12px; font-weight: 800; margin-top: 2px; }} .lg span::before {{ content: ""; display: inline-block; width: 12px; height: 12px; border-radius: 50%; margin-right: 4px; vertical-align: -1px; }} .lg .a::before {{ background: #E75620; }} .lg .b::before {{ background: #9AA8A4; }}
.evs {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-top: 10px; }}
.ev {{ background: #fff; border-radius: 10px; padding: 8px 10px; display: grid; grid-template-columns: 34px minmax(0, 1fr); gap: 8px; align-items: start; }}
.ev .no {{ width: 32px; height: 32px; border-radius: 50%; background: #E75620; color: #fff; font-size: 16px; font-weight: 900; display: flex; align-items: center; justify-content: center; }} .ev.dn .no {{ background: #9AA8A4; }}
.ev .top {{ display: flex; align-items: center; gap: 6px; }} .ev .top em {{ font-style: normal; font-size: 15px; font-weight: 900; color: #E75620; }} .ev.dn .top em {{ color: #5E6B69; }}
.ev .top i {{ font-style: normal; font-size: 10.5px; font-weight: 900; color: #fff; background: #E75620; border-radius: 8px; padding: 0 7px; }} .ev.dn .top i {{ background: #9AA8A4; }}
.ev h4 {{ font-size: 14.5px; font-weight: 900; color: var(--k); line-height: 1.3; }}
.ev .vn {{ font-size: 12px; font-weight: 800; color: #1F2A28; }} .ev .tx {{ font-size: 11.5px; font-weight: 700; color: #5E6B69; line-height: 1.45; }}
.src {{ font-size: 10.5px; font-weight: 700; color: #6B7A77; margin-top: 8px; line-height: 1.5; }}
footer {{ position: absolute; left: 18px; right: 18px; bottom: 9px; display: flex; justify-content: space-between; font-size: 10.5px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><span class="ml">{MT.logo("mleague", "M")}</span><h1>Mリーグ 2026-27 イベントマップ<small>Mリーグ主催のイベントと会場（12月9日時点）</small></h1>{logo_html()}</header>
<div class="top2">
  <div class="box" style="padding:6px">{svg}<div class="lg" style="justify-content:center"><span class="a">これから</span><span class="b">終了</span></div></div>
  <div class="side">
    <div class="box"><h3>全国一気通貫ツアー</h3><p>全国の映画館などで試合を大きな画面で観戦する、Mリーグのパブリックビューイングのツアー。<b>選手が解説</b>につき、会場ごとに出演者が変わる。全国9地域を回る予定</p>
      <div class="tk"><b>A席</b><span>9,900円 選手との写真・サイン入りカードほか</span><b>B席</b><span>6,600円 サイン入りカード・バルーン</span><b>時間</b><span>開場18:30・観戦18:50〜23:00</span></div></div>
    <div class="box"><h3>次の開催</h3><div class="big">12/17<small>（木）17:00開演</small></div><p><b>プレミアムナイト</b>（カナデビアホール）。全40選手が登壇。グッズ販売は13:00〜15:00で、チケットがなくても買える</p></div>
    <div class="box"><h3>関東のツアー</h3><p>9か所目の関東は、セミファイナルの期間に開催予定（会場・日付は未発表）</p></div>
  </div>
</div>
<div class="evs">{cards}</div>
<p class="src">Mリーグ（一般社団法人Mリーグ機構）主催のイベント。チームや放送局が主催するものは入れていない。日付・会場・出演者は Mリーグ公式サイトのお知らせ（2026年12月9日に確認）。出演者は変わることがある。チケットはローソンチケットほか</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>Mリーグ公式の発表をもとに作成</span></footer>
<script>document.fonts.ready.then(() => {{ document.body.dataset.fit = 1; }});</script>
</body></html>"""


def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(html())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(500)
        h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
        over = pg.evaluate("[...document.querySelectorAll('.ev h4, .ev .vn, .tk span')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleague-events.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over)
    os.remove(hp)


if __name__ == "__main__":
    render()

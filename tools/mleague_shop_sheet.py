# -*- coding: utf-8 -*-
"""Mリーグ オフィシャルショップの紹介（Xの投稿用の1枚。2026-12-09 ユーザーの依頼・同日作り直し）。
2026-12-09 ユーザーの指定: 今季だけでなく定番も紹介／バランスより記事のように詰め込む／地図は一気通貫ツアーの紹介のようにカラフルに／
キッチン雑貨（湯呑・ビアジョッキなど）・ユニフォーム・アクリルスタンド・麻雀牌キーホルダーをメインに／麻雀牌キーホルダーはがっつり。
商品名・値段・説明・画像は丸善ジュンク堂ネットストア（Mリーグのオフィシャルショップの公式EC）の商品データ（2026-12-09 に取得）。
麻雀牌キーホルダーの限定の絵柄は公式の告知画像（ユーザーから受け取ったもの）。ユニフォームは m-league.jp のお知らせ。
店舗と期間は m-league.jp の「M.LEAGUE OFFICIAL SHOP 情報」と POP UP STORE のお知らせ。
画像は非公開の素材リポジトリ まじゃすこ素材/x/mleague-shop/src/（p_<商品番号>.jpg ほか）。公開サイトには載せない。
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


# 常設の4店（名前, 経度, 緯度, 店, 階・時間, 札の色, 限定の牌）
SHOPS = [("東京", 139.774, 35.682, "丸善 日本橋店", "3階・9:30〜20:30", "#E75620", "東"),
         ("大阪", 135.499, 34.707, "MARUZEN＆ジュンク堂書店 梅田店", "2階・11:00〜20:00", "#7B4BA8", "西"),
         ("札幌", 141.355, 43.059, "MARUZEN＆ジュンク堂書店 札幌店", "地下2階・10:00〜21:00", "#1E8FD0", "北"),
         ("博多", 130.420, 33.590, "丸善 博多店（JR博多シティ）", "8階・10:00〜20:00", "#D6336C", "南")]
POPS = [("名古屋", 136.906, 35.170, "丸善 名古屋本店", "2026-09-12", "2026-10-02", "9/12〜10/2"),
        ("高松", 134.050, 34.341, "ジュンク堂書店 高松店", "2026-10-10", "2026-10-23", "10/10〜10/23"),
        ("伊勢崎", 139.197, 36.311, "丸善 スマーク伊勢崎店", "2026-11-14", "2026-11-29", "11/14〜11/29"),
        ("滋賀", 135.960, 35.022, "ジュンク堂書店 滋賀草津店", "2026-12-05", "2026-12-18", "12/5〜12/18"),
        ("新潟", 139.060, 37.912, "ジュンク堂書店 新潟店", "2026-12-19", "2026-12-31", "12/19〜12/31")]
# 地方の地の色（一気通貫ツアーの地図のように、地方ごとに色を分ける）: (経度の範囲, 緯度の範囲, 色) を大まかに
REGIONS = [("北海道", "#CDE8F6"), ("東北", "#D6EFD8"), ("関東", "#FDE3D6"), ("中部", "#FFF1C7"), ("近畿", "#E9DDF5"), ("中国・四国", "#D9EFEA"), ("九州", "#FBD9E3")]

KITCHEN = [("p_2110000041748.jpg", "湯呑【役名】", "1,650円", "Mリーグで使う全39種の役名入り。熱々のお茶で観戦"),
           ("p_2110000043063.jpg", "ビアジョッキ 親役満", "3,850円", "目盛りが親役満までの点数。ショップ伝統の役満ジョッキが復活"),
           ("p_2110000040444.jpg", "牌型醤油皿セット【赤牌】", "3,300円", "醤油を注ぐと赤牌が浮かびあがる。3枚入り"),
           ("p_2110000041731.jpg", "マグカップ【赤牌】", "2,200円", "お湯を注ぐと赤五萬・五筒・五索が浮かぶ"),
           ("p_2110000043247.jpg", "ペアグラス 一筒一索セット", "3,300円", "赤箱入りで贈り物にも"),
           ("p_2110000036966.jpg", "湯呑【選手名】", "1,540円", "2023-24の選手名入り。底に「あがり」の文字")]
MORE = [("p_2110000042479.jpg", "牌型クッション【赤牌】", "2,750円", "Mリーガーにも楽屋で人気"),
        ("p_2110000148447.jpg", "ファーチャームキーホルダー【赤牌】", "2,420円", "モコモコの赤牌"),
        ("p_2110000042035.jpg", "アクリルキーホルダー【役名】", "990円", "国士無双・大三元・一気通貫など"),
        ("p_2110000044176.jpg", "手ぬぐい【牌ならべ】", "2,420円", "かまわぬとのコラボ・注染"),
        ("p_2110000150556.jpg", "中華ネオンポーチ 赤牌三種", "2,200円", "新定番の中華ネオン柄"),
        ("p_2110000148874.jpg", "中華ネオンTシャツ 麻雀熱狂", "4,400円", "背中に麻雀とチームのモチーフ"),
        ("p_2110000150563.jpg", "ラウンドコインケース 一索", "2,200円", "一筒・リーグロゴもある"),
        ("p_2110000151904.jpg", "サーモマグ", "3,630円", "全10チーム・リーグロゴ・一索")]


def jmap():
    pins = labels = ""
    def tag(x, y, t, c, w, fs=32):
        return (f'<rect x="{x - w / 2:.0f}" y="{y - 27:.0f}" width="{w}" height="54" rx="27" fill="{c}" stroke="#fff" stroke-width="5"/>'
                f'<text x="{x:.0f}" y="{y + 12:.0f}" text-anchor="middle" font-size="{fs}" font-weight="900" fill="#fff">{t}</text>')
    OFF = {"東京": (120, 40), "大阪": (10, 150), "札幌": (-150, 0), "博多": (20, -85), "名古屋": (80, 95), "高松": (-100, 95), "伊勢崎": (-150, -55), "滋賀": (-70, -85), "新潟": (-140, -40)}
    for n, lo, la, _, _, c, hai in SHOPS:
        x, y = pos(lo, la); dx, dy = OFF[n]
        labels += f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + dx:.0f}" y2="{y + dy:.0f}" stroke="{c}" stroke-width="5"/>' + tag(x + dx, y + dy, f"{n}「{hai}」", c, 170)
        pins += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="16" fill="{c}" stroke="#fff" stroke-width="6"/>'
    for n, lo, la, _, a, b, _ in POPS:
        x, y = pos(lo, la); dx, dy = OFF[n]; c = "#9AA8A4" if b < TODAY else "#2FA05A"
        labels += f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + dx:.0f}" y2="{y + dy:.0f}" stroke="{c}" stroke-width="3" stroke-dasharray="8 6"/>' + tag(x + dx, y + dy, n, c, 34 * len(n) + 40, 30)
        pins += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="{c}" stroke="#fff" stroke-width="4"/>'
    x0, y0 = pos(128.9, 44.6); x1, y1 = pos(145.9, 31.0)
    # 地方の色: 輪郭を地方ごとの帯で塗る（クリップ）。境目は経度・緯度で大まかに
    def band(lo0, lo1, la0, la1):
        ax, ay = pos(lo0, la1); bx, by = pos(lo1, la0); return f'<rect x="{ax:.0f}" y="{ay:.0f}" width="{bx - ax:.0f}" height="{by - ay:.0f}"'
    fills = "".join(f'{band(*r)} fill="{c}"/>' for r, c in [((139, 146, 41.3, 46), "#CDE8F6"), ((139, 143, 36.9, 41.3), "#D6EFD8"), ((138.4, 141, 34.8, 36.9), "#FDE3D6"),
                                                         ((135.8, 139, 34.5, 37.9), "#FFF1C7"), ((134.3, 136.5, 33.3, 35.8), "#E9DDF5"), ((131.0, 135.0, 32.7, 36.0), "#D9EFEA"), ((128.9, 132.2, 30.9, 34.3), "#FBD9E3")])
    return (f'<svg viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}" class="map"><defs><clipPath id="jp"><path d="{JP["d"]}"/></clipPath></defs>'
            f'<path d="{JP["d"]}" fill="#F4F8F7"/><g clip-path="url(#jp)">{fills}</g><path d="{JP["d"]}" fill="none" stroke="#7FB5AA" stroke-width="3"/>{labels}{pins}</svg>')


def html():
    def card(f, nm, pr, sub, cls=""):
        return f'<div class="gd {cls}"><span class="gi"><img src="{img(f)}"></span><b>{nm}</b><p><u>{pr}</u>{sub}</p></div>'
    kitchen = "".join(card(*g) for g in KITCHEN)
    more = "".join(card(*g, "sm") for g in MORE)
    shops = "".join(f'<div class="sp"><b style="background:{c}">{n}</b><p>{s}<small>{t}</small></p><em style="color:{c}">「{h}」</em></div>' for n, _, _, s, t, c, h in SHOPS)
    def pst(a, b): return "終了" if b < TODAY else ("開催中" if a <= TODAY else "これから")
    pops = "".join(f'<div class="pp {"dn" if b < TODAY else "now" if a <= TODAY else "nx"}"><em>{pst(a, b)}</em><b>{n}</b><span>{d}</span><small>{s}</small></div>' for n, _, _, s, a, b, d in POPS)
    common = [("一筒", "イーピン"), ("一索", "イーソー"), ("赤五萬", "アカウーマン"), ("赤五筒", "アカウーピン"), ("赤五索", "アカウーソー")]
    lim = [("東", "トン", "東京", "#E75620"), ("南", "ナン", "博多", "#D6336C"), ("西", "シャー", "大阪", "#7B4BA8"), ("北", "ペー", "札幌", "#1E8FD0"),
           ("發", "ハツ", "POP UP", "#2FA05A"), ("白", "ハク", "EC（ネット）", "#33403D"), ("中", "チュン", "名古屋", "#C92F42")]
    tiles_c = "".join(f'<span class="tl c"><b>{a}</b><small>{r}</small></span>' for a, r in common)
    tiles_l = "".join(f'<span class="tl l" style="--c:{c}"><b>{a}</b><small>{r}</small><i>{w}</i></span>' for a, r, w, c in lim)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=block" rel="stylesheet">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 28px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 8px 12px; }}
header .ml {{ flex: none; background: #fff; border-radius: 8px; width: 58px; height: 50px; display: flex; align-items: center; justify-content: center; margin-right: 10px; }} header .ml img {{ max-height: 42px; max-width: 50px; display: block; }}
header h1 {{ flex: 1; font-size: 25px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12.5px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.box {{ background: #fff; border-radius: 10px; padding: 9px 11px; margin-top: 7px; }}
h2 {{ font-size: 19px; font-weight: 900; line-height: 1.3; margin-bottom: 5px; }} h2 em {{ font-style: normal; color: #E75620; }} h2 small {{ font-size: 12px; color: #5E6B69; font-weight: 800; margin-left: 6px; }}
.lead {{ font-size: 13px; font-weight: 700; line-height: 1.6; color: #33403D; }} .lead b {{ color: #E75620; }}
/* 麻雀牌キーホルダー */
.kh {{ display: grid; grid-template-columns: 300px minmax(0, 1fr); gap: 10px; align-items: start; }}
.kh img {{ width: 100%; display: block; border-radius: 8px; }}
.kh h3 {{ font-size: 13.5px; font-weight: 900; margin: 4px 0 3px; color: #177083; }}
.tls {{ display: flex; flex-wrap: wrap; gap: 4px; }}
.tl {{ display: inline-flex; flex-direction: column; align-items: center; width: 56px; border-radius: 7px; padding: 4px 0 3px; background: #F7F4EC; border: 2px solid #D9CFB4; }}
.tl b {{ font-size: 20px; font-weight: 900; line-height: 1.1; }} .tl small {{ font-size: 9px; font-weight: 800; color: #6B7A77; }}
.tl.c b {{ font-size: 15px; color: #C92F42; }} .tl.c:first-child b, .tl.c:nth-child(2) b {{ color: #177083; }}
.tl.l {{ border-color: var(--c); background: color-mix(in srgb, var(--c) 9%, #fff); }} .tl.l b {{ color: var(--c); }} .tl.l i {{ font-style: normal; font-size: 9.5px; font-weight: 900; color: #fff; background: var(--c); border-radius: 6px; padding: 0 5px; margin-top: 2px; white-space: nowrap; }}
.spec {{ display: grid; grid-template-columns: auto 1fr; gap: 1px 8px; font-size: 12px; font-weight: 700; margin-top: 6px; }} .spec b {{ color: #177083; white-space: nowrap; }}
.big {{ font-size: 30px; font-weight: 900; color: #E75620; line-height: 1; }} .big small {{ font-size: 13px; color: #33403D; }}
/* グッズ */
.gds {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }} .gds.s4 {{ grid-template-columns: repeat(4, 1fr); }}
.gd {{ border: 1.5px solid #E3ECEA; border-radius: 9px; padding: 5px; }} .gd .gi {{ display: flex; align-items: center; justify-content: center; height: 150px; overflow: hidden; }} .gd img {{ max-width: 100%; max-height: 150px; display: block; }}
.gd.sm .gi {{ height: 104px; }} .gd.sm img {{ max-height: 104px; }}
.gd b {{ display: block; font-size: 13px; font-weight: 900; margin-top: 3px; line-height: 1.3; }} .gd.sm b {{ font-size: 11.5px; }}
.gd p {{ font-size: 11px; font-weight: 700; color: #4F5C5A; line-height: 1.45; }} .gd.sm p {{ font-size: 10px; }} .gd u {{ text-decoration: none; font-size: 15px; font-weight: 900; color: #E75620; margin-right: 5px; }} .gd.sm u {{ font-size: 13px; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 7px; }}
.wide img {{ width: 100%; display: block; border-radius: 8px; }}
.as {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }} .as img {{ width: 100%; display: block; border-radius: 6px; border: 1px solid #E3ECEA; }}
.note2 {{ font-size: 11.5px; font-weight: 700; line-height: 1.55; color: #33403D; margin-top: 4px; }} .note2 b {{ color: #E75620; }}
/* 地図と店舗 */
.mp {{ display: grid; grid-template-columns: 420px minmax(0, 1fr); gap: 8px; align-items: start; }} .map {{ width: 100%; display: block; }}
.sp {{ display: grid; grid-template-columns: 44px minmax(0, 1fr) 40px; gap: 5px; align-items: center; padding: 4px 0; border-top: 1px solid #E3ECEA; }} .sp:first-of-type {{ border-top: 0; }}
.sp b {{ font-size: 14px; font-weight: 900; color: #fff; border-radius: 12px; text-align: center; padding: 1px 0; }} .sp p {{ font-size: 11.5px; font-weight: 800; line-height: 1.35; }} .sp small {{ display: block; font-size: 10.5px; color: #5E6B69; }} .sp em {{ font-style: normal; font-size: 15px; font-weight: 900; }}
.pp {{ display: grid; grid-template-columns: 50px 50px minmax(0, 1fr); gap: 0 5px; align-items: center; padding: 3px 0; border-top: 1px dashed #E3ECEA; }} .pp em {{ font-style: normal; font-size: 10px; font-weight: 900; color: #fff; border-radius: 8px; text-align: center; }}
.pp.dn em {{ background: #9AA8A4; }} .pp.now em {{ background: #E75620; }} .pp.nx em {{ background: #2FA05A; }} .pp b {{ font-size: 13px; font-weight: 900; }} .pp span {{ font-size: 11px; font-weight: 900; }} .pp small {{ grid-column: 2 / span 2; font-size: 10px; font-weight: 700; color: #5E6B69; }} .pp.dn b, .pp.dn span {{ color: #8A9A97; }}
.sub {{ font-size: 12.5px; font-weight: 900; color: #177083; margin: 5px 0 1px; }}
.can {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; margin-top: 4px; }} .can div {{ background: #F2F8F6; border-radius: 8px; padding: 5px 7px; }} .can b {{ display: block; font-size: 12.5px; font-weight: 900; color: #177083; }} .can p {{ font-size: 10.5px; font-weight: 700; line-height: 1.45; }}
.src {{ font-size: 10px; font-weight: 700; color: #6B7A77; margin-top: 6px; line-height: 1.5; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 8px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><span class="ml">{MT.logo("mleague", "M")}</span><h1>Mリーグ オフィシャルショップ完全ガイド<small>麻雀牌キーホルダーの限定牌・キッチン雑貨・アクスタ・全国の店舗（12月9日時点）</small></h1>{logo_html()}</header>

<div class="box"><h2>本物の牌でできた<em>麻雀牌キーホルダー</em>、店ごとに<em>限定の牌</em>がある<small>各880円</small></h2>
<div class="kh"><img src="{img('keyholder_lineup.jpg')}">
<div>
<p class="lead">Mリーグの公式サプライヤー<b>大洋技研</b>とのコラボ。<b>本物の麻雀牌</b>（ユリア樹脂）を使ったキーホルダーで、裏はMリーグのロゴ。全店で買える5種に加えて、<b>店や売り場ごとにしか買えない牌</b>がある。</p>
<h3>全店共通（常設4店・POP UP・EC）</h3><div class="tls">{tiles_c}</div>
<h3>その店だけの限定の牌</h3><div class="tls">{tiles_l}</div>
<div class="spec"><b>方角</b><span>常設4店は、その町の方角の風牌。東京＝東、博多＝南、大阪＝西、札幌＝北</span>
<b>POP UP</b><span>「發」は全国を回るPOP UP STOREの開催中だけ</span><b>名古屋</b><span>「中」は名古屋のPOP UP限定</span>
<b>EC</b><span>「白」は公式ネットストア（丸善ジュンク堂）限定。EC限定は2026年7月に登場</span>
<b>大きさ</b><span>本体 縦85×横20×厚16mm・約20g</span></div>
<p class="note2">全部集めると<b>東南西北白發中＋一筒・一索・赤五3種＝12種</b>。4つの店を回って風牌をそろえる楽しみも</p>
</div></div></div>

<div class="box"><h2>観戦のお供に。<em>キッチン雑貨</em>がおもしろい</h2><div class="gds">{kitchen}</div></div>

<div class="two">
<div class="box"><h2>推しを飾る<em>アクリルスタンド</em></h2>
<div class="as"><img src="{img('p_2110000152987.jpg')}"><img src="{img('p_2110000153021.jpg')}"></div>
<p class="note2"><b>プレイヤーズアクリルスタンド 2026-27</b>（3,630円）。毎年恒例の選手アクスタで、全10チーム。本体約90×35mm。持ち歩いて推しと写真も</p>
<div class="as" style="margin-top:5px"><img src="{img('p_2110000150402.jpg')}"><img src="{img('p_2110000149727.jpg')}"></div>
<p class="note2"><b>サンリオキャラクターズ</b>がチームのユニフォームを着たコラボ。アクスタ10チームセット 9,900円・ぬいぐるみ 4,400円など</p></div>
<div class="box"><h2>応援の主役<em>ユニフォーム</em>まわり</h2>
<div class="wide"><img src="{img('uniform2627.png')}"></div>
<p class="note2"><b>2026-27の新ユニフォーム</b>（8月28日発表）。レプリカは毎年、公式オンラインストアで販売（2025-26は<b>16,500円</b>、サポーター向けの<b>ネーム入り18,500円</b>）。今季の販売は未発表</p>
<div class="as" style="margin-top:5px"><img src="{img('p_2110000151362.jpg')}"><img src="{img('p_2110000152642.jpg')}"></div>
<p class="note2"><b>ユニフォーム型アクリルキーホルダー</b>（カプセルトイ・全40人）と、選手の顔と異名入りの<b>フォトマフラータオル</b>（3,630円）</p></div>
</div>

<div class="box"><h2>ほかにも、麻雀好きにささる定番</h2><div class="gds s4">{more}</div></div>

<div class="box"><h2>全国のショップ<small>常設4店＋全国を回るPOP UP STORE</small></h2><div class="mp">
  {jmap()}
  <div><p class="sub">常設のオフィシャルショップ（限定の牌）</p>{shops}<p class="sub">POP UP STORE（2026-27）</p>{pops}
  <div class="can" style="grid-template-columns:1fr 1fr"><div><b>買うともらえる</b><p>5,000円以上で先着「麻雀牌ぷっくりシールセット」（非売品）</p></div><div><b>選手に会える</b><p>サイン本の受け渡し・2ショット撮影会を不定期に開催</p></div></div></div>
</div></div>
<p class="src">商品名・値段・説明・写真は丸善ジュンク堂ネットストア（オフィシャルショップの公式EC）の商品ページ（2026年12月9日に確認）。キーホルダーの限定の牌は公式の告知画像。店舗・期間・ユニフォームは Mリーグ公式サイトのお知らせ。売り切れ・終売の場合あり。店頭の品ぞろえは店ごとにちがう。Mリーグ公式のオンラインショップは2026年10月の不正アクセスで停止中（丸善ジュンク堂のネットストアは別）</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>Mリーグ公式・オフィシャルショップの情報をもとに作成</span></footer>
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
        over = pg.evaluate("[...document.querySelectorAll('.gd b, .sp p, .pp b, .tl i, h2')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleague-shop.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over)
    os.remove(hp)


if __name__ == "__main__":
    render()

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
from japan_map import japan_svg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-shop"); SRC = os.path.join(OUT, "src")
JP = json.load(open(os.path.join(ROOT, "tools", "data", "japan_outline.json"), encoding="utf-8"))
TODAY = "2026-12-09"


def img(name): return "file:///" + os.path.join(SRC, name).replace("\\", "/")


def trim(name):
    """商品写真のまわりの白い余白を切った画像（アクスタ・ぬいぐるみが小さく写らないように。全身は切らない）"""
    from PIL import Image, ImageChops
    out = "trim_" + os.path.splitext(name)[0] + ".png"; op = os.path.join(SRC, out)
    if not os.path.exists(op):
        im = Image.open(os.path.join(SRC, name)).convert("RGB")
        diff = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).convert("L").point(lambda v: 255 if v > 18 else 0)
        bb = diff.getbbox() or (0, 0, *im.size); pad = 8
        im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), min(im.height, bb[3] + pad))).save(op)
    return img(out)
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
    OFF = {"東京": (130, 60), "大阪": (50, 150), "札幌": (-170, 30), "博多": (40, -110), "名古屋": (70, 110), "高松": (-120, 110), "伊勢崎": (-170, -60), "滋賀": (-80, -90), "新潟": (-160, -50)}
    mk = [(lo, la, f"{n}「{h}」", c, OFF[n], "l", False) for n, lo, la, _, _, c, h in SHOPS]
    mk += [(lo, la, n, "#9AA8A4" if b < TODAY else "#2FA05A", OFF[n], "s", True) for n, lo, la, _, a, b, _ in POPS]
    return japan_svg(mk)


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
    # 牌は公式のEC限定「白」の告知画像の下の列（正面向き）から切り出した tile_*.png。白は告知画像でも無地なので同じ形で描く
    TF = {"一筒": "p1", "一索": "s1", "赤五萬": "m5", "赤五筒": "p5", "赤五索": "s9", "東": "ton", "南": "nan", "西": "nishi", "北": "pei", "發": "hatsu", "中": "chun"}
    def tile(a, r, w=None, c=None):
        im = f'<img src="{img("tile_" + TF[a] + ".png")}">' if a in TF else '<span class="haku"><i></i><small>M.LEAGUE</small></span>'
        return f'<span class="tl{" l" if w else ""}"{f" style=--c:{c}" if c else ""}>{im}<b>{a}</b><small>{r}</small>{f"<i>{w}</i>" if w else ""}</span>'
    tiles_c = "".join(tile(a, r) for a, r in common)
    tiles_l = "".join(tile(a, r, w, c) for a, r, w, c in lim)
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
h2 {{ font-size: 17px; font-weight: 900; line-height: 1.3; margin-bottom: 5px; }} h2 em {{ font-style: normal; color: #E75620; }} h2 small {{ font-size: 12px; color: #5E6B69; font-weight: 800; margin-left: 6px; }}
.lead {{ font-size: 12px; font-weight: 700; line-height: 1.6; color: #33403D; }} .lead b {{ color: #E75620; }}
/* 麻雀牌キーホルダー */
.kh {{ display: grid; grid-template-columns: 200px minmax(0, 1fr); gap: 10px; align-items: start; }}
.kh img {{ width: 100%; display: block; border-radius: 8px; }}
.kh h3 {{ font-size: 13.5px; font-weight: 900; margin: 4px 0 3px; color: #177083; }}
.tls {{ display: flex; flex-wrap: wrap; gap: 4px; }}
.tl {{ display: inline-flex; flex-direction: column; align-items: center; width: 62px; }} .tl img {{ width: 45px; height: 64px; display: block; box-sizing: border-box; border: 1px solid #CFCFC6; border-radius: 4px; background: #fff; box-shadow: 0 2px 3px rgba(0,0,0,.2); }}
.tl .haku {{ width: 45px; height: 64px; box-sizing: border-box; border-radius: 4px; background: #FBFBF8; border: 1px solid #CFCFC6; box-shadow: 0 2px 3px rgba(0,0,0,.2); display: flex; flex-direction: column; align-items: center; justify-content: flex-end; padding-bottom: 6px; }} .tl .haku small {{ font-size: 5.5px; letter-spacing: .05em; color: #555; }}
.tl b {{ font-size: 12px; font-weight: 900; line-height: 1.2; margin-top: 2px; }} .tl > small {{ font-size: 8.5px; font-weight: 800; color: #6B7A77; line-height: 1.1; }}

.tl.l b {{ color: var(--c); }} .tl.l i {{ font-style: normal; font-size: 9.5px; font-weight: 900; color: #fff; background: var(--c); border-radius: 6px; padding: 0 5px; margin-top: 2px; white-space: nowrap; }}
.spec {{ display: grid; grid-template-columns: auto 1fr; gap: 0 8px; font-size: 11px; font-weight: 700; margin-top: 6px; }} .spec b {{ color: #177083; white-space: nowrap; }}
.big {{ font-size: 30px; font-weight: 900; color: #E75620; line-height: 1; }} .big small {{ font-size: 13px; color: #33403D; }}
/* グッズ */
.gds {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 5px; }} .gds.s4 {{ grid-template-columns: repeat(8, 1fr); gap: 4px; }}
.gd {{ border: 1.5px solid #E3ECEA; border-radius: 9px; padding: 5px; }} .gd .gi {{ display: flex; align-items: center; justify-content: center; height: 92px; overflow: hidden; }} .gd img {{ max-width: 100%; max-height: 92px; display: block; }}
.gd.sm .gi {{ height: 70px; }} .gd.sm img {{ max-height: 70px; }}
.gd {{ padding: 4px; }} .gd {{ min-width: 0; overflow: hidden; }} .gd b {{ display: block; font-size: 11px; font-weight: 900; margin-top: 2px; line-height: 1.25; word-break: break-all; }} .gd.sm b {{ font-size: 9.5px; }}
.gd p {{ word-break: break-all; font-size: 9.5px; font-weight: 700; color: #4F5C5A; line-height: 1.35; }} .gd.sm p {{ font-size: 8.5px; }} .gd u {{ display: block; text-decoration: none; font-size: 13px; font-weight: 900; color: #E75620; }} .gd.sm u {{ font-size: 11.5px; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 7px; }}
.wide img {{ width: 100%; display: block; border-radius: 8px; }}
.as {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4px; }} .as img {{ height: 92px; object-fit: contain; background: #fff; padding: 2px; }} .as img {{ width: 100%; display: block; border-radius: 6px; border: 1px solid #E3ECEA; }}
.note2 {{ font-size: 10.5px; font-weight: 700; line-height: 1.55; color: #33403D; margin-top: 4px; }} .note2 b {{ color: #E75620; }}
/* 地図と店舗 */
.mp {{ display: grid; grid-template-columns: 400px minmax(0, 1fr); gap: 8px; align-items: start; }} .map {{ width: 100%; display: block; }}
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

<div class="box k-map"><h2>全国のショップ<small>常設4店＋全国を回るPOP UP STORE</small></h2><div class="mp">
  {jmap()}
  <div><p class="sub">常設のオフィシャルショップ（限定の牌）</p>{shops}<p class="sub">POP UP STORE（2026-27）</p>{pops}
  <div class="can" style="grid-template-columns:1fr 1fr"><div><b>買うともらえる</b><p>5,000円以上で先着「麻雀牌ぷっくりシールセット」（非売品）</p></div><div><b>選手に会える</b><p>サイン本の受け渡し・2ショット撮影会を不定期に開催</p></div></div></div>
</div></div>
<div class="box k-kh"><h2>本物の牌でできた<em>麻雀牌キーホルダー</em>、店ごとに<em>限定の牌</em>がある<small>各880円</small></h2>
<div class="kh"><div><img src="{img('kh_photo.png')}"><img src="{img('keyholder_lineup.jpg')}" style="margin-top:5px"></div>
<div>
<p class="lead">Mリーグの公式サプライヤー<b>大洋技研</b>とのコラボ。<br><b>本物の麻雀牌</b>（ユリア樹脂）を使っていて、裏はMリーグのロゴ。<br>全店で買える5種に加えて、<b>その店でしか買えない牌</b>がある。</p>
<h3>全店共通（常設4店・POP UP・EC）</h3><div class="tls">{tiles_c}</div>
<h3>その店だけの限定の牌</h3><div class="tls">{tiles_l}</div>
<div class="spec"><b>方角</b><span>常設4店はその町の方角の風牌<br>東京＝東・博多＝南・大阪＝西・札幌＝北</span>
<b>POP UP</b><span>「發」は全国を回るPOP UP STOREの開催中だけ</span>
<b>名古屋</b><span>「中」は名古屋のPOP UP限定</span>
<b>EC</b><span>「白」は公式ネットストア（丸善ジュンク堂）限定。2026年7月に登場</span>
<b>大きさ</b><span>本体 縦85×横20×厚16mm・約20g</span></div>
<p class="note2">全部で<b>12種</b>（東南西北白發中＋一筒・一索・赤五3種）。<br>4つの店を回って、風牌をそろえる楽しみも</p>
</div></div></div>

<div class="box k-kit"><h2>いまアツいのは<em>キッチン雑貨</em>。家での観戦が楽しくなる</h2><div class="gds">{kitchen}</div></div>

<div class="two">
<div class="box k-as"><h2>推しを飾る<em>アクリルスタンド</em></h2>
<div class="as"><img src="{trim('p_2110000152987.jpg')}"><img src="{trim('p_2110000153021.jpg')}"></div>
<p class="note2"><b>プレイヤーズアクリルスタンド 2026-27</b>（3,630円）。毎年恒例の選手アクスタで、全10チーム。本体約90×35mm。持ち歩いて推しと写真も</p>
<div class="as" style="margin-top:5px"><img src="{trim('p_2110000150402.jpg')}"><img src="{trim('p_2110000149727.jpg')}"></div>
<p class="note2"><b>サンリオキャラクターズ</b>がチームのユニフォームを着たコラボ。アクスタ10チームセット 9,900円・ぬいぐるみ 4,400円など</p></div>
<div class="box k-uni"><h2>応援の主役<em>ユニフォーム</em>まわり</h2>
<div class="wide"><img src="{img('uniform2627.png')}"></div>
<p class="note2"><b>2026-27の新ユニフォーム</b>（8月28日発表）。レプリカは毎年、公式オンラインストアで販売（2025-26は<b>16,500円</b>、サポーター向けの<b>ネーム入り18,500円</b>）。今季の販売は未発表</p>
<div class="as" style="margin-top:5px"><img src="{trim('p_2110000151362.jpg')}"><img src="{trim('p_2110000152642.jpg')}"></div>
<p class="note2"><b>ユニフォーム型アクリルキーホルダー</b>（カプセルトイ・全40人）と、選手の顔と異名入りの<b>フォトマフラータオル</b>（3,630円）</p></div>
</div>

<div class="box k-more"><h2>ほかにも、麻雀好きにささる定番</h2><div class="gds s4">{more}</div></div>

<p class="src">商品名・値段・説明・写真は丸善ジュンク堂ネットストア（オフィシャルショップの公式EC）の商品ページ（2026年12月9日に確認）。キーホルダーの限定の牌は公式の告知画像。店舗・期間・ユニフォームは Mリーグ公式サイトのお知らせ。売り切れ・終売の場合あり。店頭の品ぞろえは店ごとにちがう。Mリーグ公式のオンラインショップは2026年10月の不正アクセスで停止中（丸善ジュンク堂のネットストアは別）</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>Mリーグ公式・オフィシャルショップの情報をもとに作成</span></footer>
<script>document.fonts.ready.then(() => {{ Promise.all([...document.images].map(i => i.complete ? 1 : new Promise(r => i.onload = i.onerror = r))).then(() => document.body.dataset.fit = 1); }});</script>
</body></html>"""


STYLE = os.environ.get("STYLE", "color")      # 2026-12-11 から color が既定（ユーザーの指定: これから出す画像はすべてキャッチーに）。plain＝白いカードだけの古い版      # color＝カードの地と見出しを区切りごとに塗り分けた版（2026-12-09 ユーザーの依頼）
COLOR_CSS = """
.box {{ border: 3px solid var(--bc, #E3ECEA); overflow: hidden; background: repeating-linear-gradient(135deg, var(--bg, #fff) 0 9px, color-mix(in srgb, var(--bg, #fff) 45%, #fff) 9px 18px); }}
.box h2 {{ background: var(--bc); color: #fff; margin: -9px -11px 7px; padding: 6px 11px; border-radius: 8px 8px 0 0; }} .box h2 em {{ color: #FFF1C7; }} .box h2 small {{ color: #fff; opacity: .85; }}
.k-map {{ --bc: #177083; --bg: #E4F3EC; }} .k-kh {{ --bc: #C92F42; --bg: #FCE8EA; }} .k-kit {{ --bc: #E07A1F; --bg: #FFF0E0; }}
.k-as {{ --bc: #7B4BA8; --bg: #F1EAFA; }} .k-uni {{ --bc: #1E8FD0; --bg: #E3F1FA; }} .k-more {{ --bc: #2FA05A; --bg: #E4F5EA; }}
.gd {{ background: #fff; border-color: #fff; box-shadow: 0 1px 2px rgba(0,0,0,.10); }} .can div {{ background: #fff; box-shadow: 0 1px 2px rgba(0,0,0,.08); }}
""".replace("{{", "{").replace("}}", "}")


def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    page = html()
    if STYLE == "color": page = page.replace("</style>", COLOR_CSS + "</style>", 1)
    hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(page)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(500)
        h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
        from catchy import OVERLAP_JS; print("札と文字の重なり", pg.evaluate(OVERLAP_JS))
        over = pg.evaluate("[...document.querySelectorAll('.gd b, .gd p, .sp p, .pp b, .tl i, .tl b, h2, .note2, .spec span, .lead')].filter(e => e.scrollWidth > e.clientWidth + 1 || e.getBoundingClientRect().right > e.closest('.box, .gd, body').getBoundingClientRect().right + 1).map(e => e.textContent.slice(0, 16))")
        # カードの中で重なり（画像と文字）がないか
        over += pg.evaluate("[...document.querySelectorAll('.gd')].filter(g => { const i = g.querySelector('.gi').getBoundingClientRect(), b = g.querySelector('b').getBoundingClientRect(); return b.top < i.bottom - 1; }).map(g => 'overlap ' + g.querySelector('b').textContent.slice(0, 10))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleague-shop.png" if STYLE == "color" else f"mleague-shop-{STYLE}.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over)
    os.remove(hp)


if __name__ == "__main__":
    render()

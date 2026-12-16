# -*- coding: utf-8 -*-
"""Mリーガーの「経歴シリーズ」7枚（Xの投稿用。2026-12-16 ユーザーの依頼。職歴の投稿が伸びたので、その続き）。
  1 road      … プロになってから、Mリーガーになるまで何年？（プロ入りの年 → ドラフトの年）
  2 proage    … 何歳でプロになった？（遅咲きも）
  3 hometown  … 出身地マップ
  4 tsunagari … Mリーガー同士のつながり図（同期・同じ雀荘・きっかけ…公に語られたものだけ）
  6 onaidoshi … 同い年のMリーガー（生まれた年ごと）
  7 draft     … ドラフトの歴史（今の40人は、いつ・どのチームに・何番目に指名された？）
  9 youtube   … YouTubeチャンネルの登録者数
データ: tools/data/mleague_career.json（Wikipedia の各選手の記事・各チャンネルのページ。2026-12-16 に確認）。生年月日は mleague_teams_sheet.BIRTH。
顔は tools/bust.py（3D動画の上半身）。チームの色は mleague_teams_sheet.TCOL（ドリブンズは緑）。
出力: まじゃすこ素材/x/mleague-career/<名前>.png
実行: python tools/mleague_career_sheets.py [road proage …]（無ければ全部）
"""
import io, json, os, re, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402
from bust import img_tag  # noqa: E402
from catchy import CSS as CY, FONT_LINK  # noqa: E402
from japan_map import japan_svg, pos as jpos  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-career")
D = json.load(open(os.path.join(ROOT, "tools", "data", "mleague_career.json"), encoding="utf-8"))
P = D["players"]; BY = {p["name"]: p for p in P}
CHECKED = "2026年12月16日"
SHORT = {"EARTH JETS": "JETS", "赤坂ドリブンズ": "ドリブンズ", "EX風林火山": "風林火山", "KADOKAWAサクラナイツ": "サクラナイツ", "KONAMI麻雀格闘倶楽部": "KONAMI",
         "渋谷ABEMAS": "ABEMAS", "セガサミーフェニックス": "フェニックス", "TEAM RAIDEN / 雷電": "雷電", "BEAST X": "BEAST X", "U-NEXT Pirates": "Pirates"}
def tc(team): return MT.TCOL[team][0]
def fg(team): return "#1F1F1F" if team == "TEAM RAIDEN / 雷電" else "#fff"
def by(n): return int(MT.BIRTH[n][:4]) if n in MT.BIRTH else None
def face(n, cls="bu bu3"): return img_tag(n, cls=cls)
def npill(n, team=None):
    t = team or BY[n]["team"]; return f'<span class="pill" style="--c:{tc(t)};--f:{fg(t)}">{n}</span>'


def page(title, sub, body, css="", src=""):
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
{FONT_LINK}<style>
{CY}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 30px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 10px 12px; }}
header h1 {{ flex: 1; font-size: 27px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12.5px; font-weight: 700; color: #DDF0EC; margin-top: 2px; }}
{LOGO_CSS}
.num {{ font-family: 'Montserrat', sans-serif; font-weight: 900; }}
.src {{ font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 7px; line-height: 1.55; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 9px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
.pill {{ font-size: 11px; padding: 1px 7px 2px; border-radius: 6px; white-space: nowrap; }}
{css}
</style></head><body>
<header><h1>{title}<small>{sub}</small></h1>{logo_html()}</header>
{body}
<p class="src">{src}</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>{CHECKED}時点</span></footer>
<script>document.fonts.ready.then(() => document.body.dataset.fit = 1);</script>
</body></html>"""


# ---------------- 1 プロ入り → Mリーガーまで ----------------
def road():
    rows = sorted([p for p in P if p["pro_year"]], key=lambda p: (-(p["draft_year"] - p["pro_year"]), p["pro_year"]))
    Y0, Y1 = 1994, 2027
    def X(y): return (y - Y0) / (Y1 - Y0) * 100
    ticks = "".join(f'<i style="left:{X(y)}%"><b>{y}</b></i>' for y in range(1995, 2027, 5))
    body = ""
    for k, p in enumerate(rows):
        n = p["name"]; yrs = p["draft_year"] - p["pro_year"]; c = tc(p["team"])
        lab = "同じ年！" if yrs == 0 else f'<b class="num">{yrs}</b>年'
        body += (f'<div class="rw{" top" if k < 3 else ""}{" zero" if yrs == 0 else ""}">{face(n, "bu bu3 f")}<div class="nm">{npill(n)}</div>'
                 f'<div class="tl"><span class="bar" style="left:{X(p["pro_year"])}%;width:{max(.8, X(p["draft_year"]) - X(p["pro_year"]))}%;--c:{c}"></span>'
                 f'<span class="d0" style="left:{X(p["pro_year"])}%">{p["pro_year"]}</span><span class="d1" style="left:{X(p["draft_year"])}%;--c:{c}"></span>'
                 f'<span class="yr" style="left:calc({X(p["draft_year"])}% + 9px)">{lab}</span></div></div>')
    css = """
.ax { position: relative; height: 22px; margin: 8px 0 0 176px; margin-right: 52px; } .ax i { position: absolute; top: 0; height: 22px; border-left: 1px dashed #9DB9B2; } .ax b { position: absolute; left: 3px; top: 2px; font: 900 11px Montserrat; color: #5C7A73; }
.leg { display: flex; gap: 14px; align-items: center; font-size: 11.5px; font-weight: 800; margin: 8px 2px 0; } .leg span { display: inline-flex; align-items: center; gap: 5px; }
.leg .a { width: 10px; height: 10px; border-radius: 50%; background: #fff; border: 3px solid #5C7A73; } .leg .b { width: 12px; height: 12px; background: #E75620; border-radius: 3px; transform: rotate(45deg); }
.list { background: #fff; border: 3px solid #177083; border-radius: 12px; padding: 4px 8px; margin-top: 2px; }
.rw { display: flex; align-items: center; height: 29.5px; border-bottom: 1px solid #EEF3F1; } .rw:last-child { border: 0; }
.rw.top { background: repeating-linear-gradient(135deg, #FFF4D6 0 8px, #FFFBEF 8px 16px); border-radius: 6px; }
.rw.zero { background: repeating-linear-gradient(135deg, #E4F3EC 0 8px, #F3FAF6 8px 16px); border-radius: 6px; }
.rw .f { width: 27px; height: 27px; flex: none; border-width: 1.5px; border-radius: 7px; --c: #177083; }
.nm { width: 136px; flex: none; padding-left: 6px; } .nm .pill { font-size: 11.5px; }
.tl { position: relative; flex: 1; height: 100%; margin-right: 44px; }
.bar { position: absolute; top: 11px; height: 8px; border-radius: 4px; background: var(--c); }
.d0 { position: absolute; top: 3px; transform: translateX(-50%); width: 0; } .d0::before { content: ""; position: absolute; left: -6px; top: 6px; width: 7px; height: 7px; border-radius: 50%; background: #fff; border: 3px solid #5C7A73; }
.d0 { font-size: 0; }
.d1 { position: absolute; top: 9px; width: 12px; height: 12px; margin-left: -6px; background: #E75620; border-radius: 3px; transform: rotate(45deg); }
.yr { position: absolute; top: 5px; font-size: 12px; font-weight: 900; color: #1F2A28; white-space: nowrap; } .yr b { font-size: 16px; color: #E75620; }
.rw.zero .yr { color: #16804A; }
"""
    body = f'<div class="leg"><span><i class="a"></i>プロになった年</span><span><i class="b"></i>Mリーグのドラフトで指名された年</span></div><div class="ax">{ticks}</div><div class="list">{body}</div>'
    return page("プロになってから、Mリーガーになるまで何年？", "今の39人の「プロ入り → ドラフト指名」。いちばん長いのは24年、プロになったその年に指名された人も", body, css,
                "プロになった年・ドラフトの年は Wikipedia の各選手の記事（2026-12-16 に確認）。ほかの団体から移った人は、最初にプロになった年。仲林圭はプロになった年が確かめられないので入れていない。")


# ---------------- 2 何歳でプロになった？ ----------------
def proage():
    items = []
    for p in P:
        b = by(p["name"])
        if p["pro_year"] and b: items.append((p["pro_year"] - b, p))
    G = [("10代", 0, 19, "#4261AA"), ("20〜24歳", 20, 24, "#177083"), ("25〜29歳", 25, 29, "#16804A"), ("30代", 30, 39, "#E75620"), ("40代", 40, 49, "#C92F42")]
    cardsG = []
    for lab, a, b_, c in G:
        g = sorted([x for x in items if a <= x[0] <= b_], key=lambda x: x[0])
        cards = "".join(f'<div class="pc tile">{face(p["name"], "bu bu3 f")}<b class="num">{age}<small>歳</small></b>{npill(p["name"])}<em>{p["pro_year"]}年</em></div>' for age, p in g)
        cardsG.append(f'<div class="grp cy" style="--c:{c}"><div class="hd"><span>{lab}</span><span class="cnt"><b class="num">{len(g)}</b>人</span></div><span class="wmt">{lab[:2]}</span><div class="pcs">{cards}</div></div>')
    late = sorted(items, key=lambda x: -x[0])[:3]
    hl = "".join(f'<div class="lt">{face(p["name"], "bu bu3 f")}<div><b class="num">{age}<small>歳</small></b>{npill(p["name"])}<p>{NOTE_LATE.get(p["name"], "")}</p></div></div>' for age, p in late)
    css = """
.flow { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 8px; } .flow > * { flex: 1 1 auto; }
.late { border: 3px solid #C92F42; border-radius: 12px; background: repeating-linear-gradient(135deg, #FDE7EA 0 8px, #FFF5F6 8px 16px); padding: 6px 8px 8px; max-width: 420px; }
.late h2 { font-size: 15px; font-weight: 900; color: #C92F42; margin: 0 2px 5px; } .lts { display: flex; flex-direction: column; gap: 5px; }
.lt { display: flex; gap: 7px; align-items: center; background: #fff; border-radius: 9px; padding: 5px 6px; } .lt .f { width: 50px; height: 50px; --c: #C92F42; flex: none; }
.lt > div { display: grid; grid-template-columns: auto 1fr; column-gap: 8px; align-items: center; } .lt b { font-size: 26px; line-height: 1; color: #C92F42; } .lt b small { font-size: 13px; }
.lt .pill { justify-self: start; } .lt p { grid-column: 1 / -1; font-size: 10px; font-weight: 700; color: #5C6B68; margin-top: 3px; line-height: 1.35; }
.grp .hd { font-size: 15px; justify-content: space-between; } .cnt { font-size: 12px; } .cnt b { font-size: 17px; }
.grp .wmt { font-size: 90px; bottom: -16px; }
.pcs { position: relative; display: flex; flex-wrap: wrap; gap: 5px; padding: 6px; }
.pc { flex: 1 1 76px; display: flex; flex-direction: column; align-items: center; padding: 5px 3px 4px; } .pc .f { width: 46px; height: 46px; --c: var(--c); }
.pc b { font-size: 19px; line-height: 1.05; margin-top: 3px; color: var(--c); } .pc b small { font-size: 10px; } .pc .pill { font-size: 9.5px; padding: 0 4px 1px; margin-top: 2px; max-width: 100%; overflow: hidden; }
.pc em { font-style: normal; font-size: 9px; font-weight: 800; color: #6B7A77; margin-top: 2px; }
"""
    body = f'<div class="flow">{cardsG[0]}<div class="late"><h2>遅咲きトップ3</h2><div class="lts">{hl}</div></div>{"".join(cardsG[1:])}</div>'
    return page("何歳でプロになった？ Mリーガー39人", "いちばん若いのは18歳。40代でプロになって、Mリーガーになった人も", body, css,
                "年齢は「プロになった年 − 生まれた年」で数えた（誕生日の前後で1歳ずれることがある）。プロになった年・生年月日は Wikipedia の各選手の記事（2026-12-16 に確認）。黒沢咲は生年月日を公表していない・仲林圭はプロになった年が確かめられないので入れていない。")
NOTE_LATE = {"鈴木大介": "将棋のプロ棋士と二刀流。2023年に麻雀のプロに", "萩原聖人": "俳優。2018年に連盟に入り、その年にドラフト1位", "渡辺太": "2023年にプロ、その年にドラフトで指名"}


# ---------------- 3 出身地マップ ----------------
PREF_LL = {"北海道": (141.35, 43.06), "秋田県": (140.10, 39.72), "宮城県": (140.87, 38.27), "茨城県": (140.45, 36.34), "埼玉県": (139.65, 35.86), "千葉県": (140.12, 35.60),
           "東京都": (139.69, 35.69), "神奈川県": (139.64, 35.45), "新潟県": (139.02, 37.90), "富山県": (137.21, 36.70), "長野県": (138.18, 36.65), "愛知県": (136.91, 35.18),
           "福井県": (136.22, 36.07), "滋賀県": (135.87, 35.00), "大阪府": (135.52, 34.69), "兵庫県": (135.18, 34.69), "長崎県": (129.87, 32.75)}
def hometown():
    G = defaultdict(list)
    for p in P: G[p["pref"]].append(p["name"])
    order = sorted(G, key=lambda k: (-len(G[k]), -PREF_LL[k][0]))
    marks = [(PREF_LL[k][0], PREF_LL[k][1], "", "#E75620" if len(G[k]) >= 3 else "#177083", (0, 0), "l" if len(G[k]) >= 3 else "m", False) for k in G]
    svg = japan_svg([]) .replace("</svg>", "".join(
        f'<circle cx="{jpos(*PREF_LL[k])[0]:.0f}" cy="{jpos(*PREF_LL[k])[1]:.0f}" r="{12 + 6 * len(G[k])}" fill="{"#E75620" if len(G[k]) >= 3 else "#177083"}" fill-opacity=".85" stroke="#fff" stroke-width="5"/>'
        f'<text x="{jpos(*PREF_LL[k])[0]:.0f}" y="{jpos(*PREF_LL[k])[1] + 13:.0f}" text-anchor="middle" font-size="{30 + 3 * len(G[k])}" font-weight="900" fill="#fff" font-family="Montserrat">{len(G[k])}</text>'
        for k in G) + "</svg>")
    cards = ""
    for k in order:
        c = "#E75620" if len(G[k]) >= 3 else "#177083"
        ppl = "".join(f'<div class="pp">{face(n, "bu bu3 f")}{npill(n)}</div>' for n in G[k])
        cards += f'<div class="pf cy{" w2" if len(G[k]) >= 4 else ""}" style="--c:{c}"><div class="hd"><span>{k}</span><span class="cnt"><b class="num">{len(G[k])}</b>人</span></div><div class="pps">{ppl}</div></div>'
    css = """
.wrap { display: grid; grid-template-columns: repeat(4, 1fr); grid-auto-flow: row dense; gap: 6px; margin-top: 8px; align-items: stretch; }
.mapbox { grid-column: span 2; grid-row: span 3; } .pf.w2 { grid-column: span 2; }
.rgs { grid-column: span 3; } .rgw { position: relative; display: flex; gap: 6px; padding: 8px; } .rg { flex: 1; background: #fff; border-radius: 9px; text-align: center; padding: 6px 2px; }
.rg b { display: block; font-size: 11px; font-weight: 900; color: #4261AA; } .rg .num { font-size: 26px; color: #1F2A28; } .rg em { font-style: normal; font-size: 11px; font-weight: 800; }
.mapbox { background: #fff; border: 3px solid #177083; border-radius: 12px; padding: 4px; position: sticky; } .map { width: 100%; display: block; }
.mapbox p { font-size: 11px; font-weight: 800; color: #33403D; padding: 4px 6px 2px; line-height: 1.45; } .mapbox p b { color: #E75620; }
.pfs { display: contents; }
.pf .hd { font-size: 13px; justify-content: space-between; } .cnt { font-size: 11px; } .cnt b { font-size: 15px; }
.pps { position: relative; display: flex; flex-wrap: wrap; gap: 4px; padding: 5px; }
.pp { display: flex; flex-direction: column; align-items: center; flex: 1 1 60px; max-width: 84px; } .pp .f { width: 44px; height: 44px; --c: var(--c); } .pp .pill { font-size: 9.5px; padding: 0 4px 1px; margin-top: 2px; max-width: 80px; overflow: hidden; }
"""
    top = order[0]
    REG = {"北海道・東北": ["北海道", "秋田県", "宮城県"], "関東": ["茨城県", "埼玉県", "千葉県", "東京都", "神奈川県"], "中部": ["新潟県", "富山県", "長野県", "愛知県", "福井県"],
           "近畿": ["滋賀県", "大阪府", "兵庫県"], "九州": ["長崎県"]}
    reg = "".join(f'<div class="rg"><b>{r}</b><span class="num">{sum(len(G[k]) for k in ks if k in G)}</span><em>人</em></div>' for r, ks in REG.items())
    cards += f'<div class="pf cy rgs" style="--c:#4261AA"><div class="hd"><span>地方べつ</span><span class="cnt">中国・四国は0人</span></div><div class="rgw">{reg}</div></div>'
    body = (f'<div class="wrap"><div class="mapbox">{svg}<p>いちばん多いのは<b>{top}の{len(G[top])}人</b>。'
            f'40人の出身地は{len(G)}の都道府県に。</p></div><div class="pfs">{cards}</div></div>')
    return page("Mリーガー40人の出身地マップ", "あなたの地元のMリーガーは？ 2026-27シーズンの40人", body, css,
                "出身地は Wikipedia の各選手の記事（2026-12-16 に確認）。中田花奈は大阪府生まれ・埼玉県出身。地図の形は Natural Earth（world-atlas・ISC）から作った。")


# ---------------- 4 つながり図 ----------------
# (人A, 人B, ひとこと, 種類) 公に語られたもの（Wikipedia の各選手の記事。2026-12-16 に確認）だけ
LINKS = [
    ("HIRO柴田", "勝又健志", "連盟の同期", "doki"), ("内川幸太郎", "佐々木寿人", "連盟の同期", "doki"),
    ("鈴木たろう", "堀慎吾", "19歳から同じ雀荘で働いた仲", "jan"), ("鈴木優", "茅森早香", "同じ雀荘で働いた", "jan"),
    ("仲林圭", "堀慎吾", "2005年ごろからの仲。愛称「じゃが」の名付け親は堀", "naka"), ("渡辺太", "仲林圭", "仲林の誘いでジム通い", "naka"),
    ("永井孝典", "竹内元太", "「永井軍団」の仲間", "naka"), ("佐々木寿人", "滝沢和典", "2人のYouTube「タキヒサ麻雀ラボ」", "naka"),
    ("萩原聖人", "瀬戸熊直樹", "連盟に入ったきっかけは瀬戸熊の声かけ", "kikke"), ("二階堂亜樹", "黒沢咲", "二階堂姉妹の父にプロ入りを勧められた", "kikke"),
    ("二階堂亜樹", "永井孝典", "監督としてドラフトで指名", "kikke"), ("逢川恵夢", "仲林圭", "新人王戦で仲林らを抑えて優勝", "kikke"),
    ("朝倉康心", "鈴木大介", "アマチュア時代に同じチームで優勝", "naka"), ("滝沢和典", "鈴木たろう", "たろういわく滝沢は「教科書」", "kikke"),
]
KIND = {"doki": ("同期", "#4261AA"), "jan": ("同じ雀荘", "#16804A"), "naka": ("仲間・コンビ", "#E75620"), "kikke": ("きっかけ・縁", "#7B4BA8")}
POS = {   # 図の中の置き場所（x, y）。線が重ならないように手で置く
    "HIRO柴田": (90, 70), "勝又健志": (290, 70),
    "内川幸太郎": (520, 70), "佐々木寿人": (690, 150), "滝沢和典": (560, 340), "鈴木たろう": (300, 300), "堀慎吾": (120, 420),
    "仲林圭": (300, 540), "渡辺太": (110, 640), "逢川恵夢": (520, 700),
    "鈴木優": (680, 430), "茅森早香": (680, 590),
    "永井孝典": (230, 790), "竹内元太": (90, 900), "二階堂亜樹": (430, 870), "黒沢咲": (690, 830),
    "萩原聖人": (90, 1000), "瀬戸熊直樹": (390, 1000), "朝倉康心": (400, 1120), "鈴木大介": (700, 1120),
}
def tsunagari():
    W, H = 766, 1185
    lines = ""; labels = ""
    for a, b, t, k in LINKS:
        (x1, y1), (x2, y2) = POS[a], POS[b]; c = KIND[k][1]
        lines += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="5" stroke-linecap="round"/>'
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        labels += f'<div class="lk" style="left:{mx}px;top:{my}px;--c:{c}">{t}</div>'
    nodes = "".join(f'<div class="nd" style="left:{x}px;top:{y}px;--c:{tc(BY[n]["team"])}">{face(n, "bu bu3 f")}{npill(n)}</div>' for n, (x, y) in POS.items())
    leg = "".join(f'<span><i style="background:{c}"></i>{l}</span>' for l, c in KIND.values())
    css = f"""
.leg {{ display: flex; gap: 14px; font-size: 12px; font-weight: 800; margin: 8px 4px 0; }} .leg span {{ display: inline-flex; align-items: center; gap: 5px; }} .leg i {{ width: 22px; height: 6px; border-radius: 3px; }}
.net {{ position: relative; width: {W}px; height: {H}px; margin-top: 6px; background: #fff; border: 3px solid #177083; border-radius: 12px; overflow: hidden;
  background-image: radial-gradient(#DCEBE7 1.2px, transparent 1.3px); background-size: 18px 18px; }}
.net svg {{ position: absolute; inset: 0; }}
.nd {{ position: absolute; transform: translate(-50%, -50%); display: flex; flex-direction: column; align-items: center; }}
.nd .f {{ width: 64px; height: 64px; border-width: 3px; }} .nd .pill {{ font-size: 11.5px; margin-top: -6px; position: relative; }}
.lk {{ position: absolute; transform: translate(-50%, -50%); max-width: 150px; text-align: center; font-size: 10.5px; font-weight: 900; line-height: 1.3; color: #fff; background: var(--c); border: 2.5px solid #fff; border-radius: 8px; padding: 3px 7px 4px; box-shadow: 0 1px 3px rgba(0,0,0,.15); }}
"""
    body = f'<div class="leg">{leg}</div><div class="net"><svg width="{W}" height="{H}">{lines}</svg>{nodes}{labels}</div>'
    return page("Mリーガー同士の、意外なつながり", "同期・同じ雀荘で働いた仲・プロになったきっかけ…チームをこえた縁", body, css,
                "本人や記事で公に語られたものだけ（Wikipedia の各選手の記事。2026-12-16 に確認）。ほかにもつながりはたくさんある。")


# ---------------- 6 同い年 ----------------
def onaidoshi():
    G = defaultdict(list)
    for p in P:
        b = by(p["name"])
        if b: G[b].append(p["name"])
    cards = ""
    for y in sorted(G):
        ns = sorted(G[y], key=lambda n: MT.BIRTH[n]); big = len(ns) >= 3
        ppl = "".join(f'<div class="pp">{face(n, "bu bu3 f")}{npill(n)}<em>{int(MT.BIRTH[n][5:7])}/{int(MT.BIRTH[n][8:10])}</em></div>' for n in ns)
        cards += (f'<div class="yc cy{" big" if big else ""}" style="--c:{"#E75620" if big else "#177083"};flex:{len(ns)} 1 {max(150, min(len(ns), 6) * 82 + 14)}px"><div class="hd"><span class="num">{y}</span><span>年生まれ</span>'
                  f'<span class="cnt"><b class="num">{len(ns)}</b>人</span></div><span class="wmt">{str(y)[2:]}</span><div class="pps">{ppl}</div></div>')
    css = """
.ys { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; } .ys > * { flex: 1 1 auto; }
.pp em { font-style: normal; font: 900 11px Montserrat; color: var(--c); margin-top: 1px; }
.yc .hd { font-size: 12px; gap: 3px; white-space: nowrap; } .yc .hd .num { font-size: 17px; } .yc .cnt { margin-left: auto; font-size: 11px; } .yc .cnt b { font-size: 15px; }
.yc .wmt { font-size: 80px; bottom: -14px; }
.pps { position: relative; display: flex; flex-wrap: wrap; gap: 4px; padding: 5px; }
.pp { display: flex; flex-direction: column; align-items: center; flex: 1 1 66px; max-width: 90px; } .pp .f { width: 44px; height: 44px; --c: var(--c); } .pp .pill { font-size: 9.5px; padding: 0 4px 1px; margin-top: 2px; max-width: 72px; overflow: hidden; }
"""
    body = f'<div class="ys">{cards}</div>'
    most = max(G, key=lambda y: len(G[y]))
    return page("同い年のMリーガーは誰？", f"生まれた年ごとに、誕生日つき。いちばん多いのは{most}年生まれの{len(G[most])}人", body, css,
                "生年月日は Wikipedia の各選手の記事（2026-11-22 に確認）。黒沢咲は生年月日を公表していないので入れていない。学年ではなく、生まれた年（1〜12月）で分けた。")


# ---------------- 7 ドラフトの歴史 ----------------
def draft():
    G = defaultdict(list)
    for p in P: G[p["draft_year"]].append(p)
    cols = ""
    for y in sorted(G):
        ps = sorted(G[y], key=lambda p: (MT.INFO[p["draft_team"]][2] if p["draft_team"] in MT.INFO else "", p["draft_pick"]))
        rows = "".join(f'<div class="dp tile" style="--c:{tc(p["draft_team"])}">{face(p["name"], "bu bu3 f")}<div><b>{p["name"]}</b><span class="pill" style="--c:{tc(p["draft_team"])};--f:{fg(p["draft_team"])}">{SHORT[p["draft_team"]]}</span><em>{p["draft_pick"]}</em></div></div>' for p in ps)
        cols += f'<div class="yr cy{" first" if y == 2018 else ""}" style="--c:{"#E75620" if y == 2018 else "#177083"};flex:{min(len(ps), 4)} 1 {max(185, min(len(ps), 4) * 138)}px"><div class="hd"><span class="num">{y}</span><span>年のドラフト</span><span class="cnt"><b class="num">{len(ps)}</b>人</span></div><div class="dps">{rows}</div></div>'
    css = """
.yrs { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 8px; } .yrs > * { flex: 1 1 auto; } .yr .hd { font-size: 12.5px; gap: 4px; white-space: nowrap; } .yr .hd .num { font-size: 18px; } .yr .cnt { margin-left: auto; } .yr .cnt b { font-size: 15px; }
.dps { position: relative; display: flex; flex-wrap: wrap; gap: 4px; padding: 5px; }
.dp { flex: 1 1 128px; display: flex; gap: 5px; align-items: center; padding: 4px; border-left: 0; min-width: 0; } .dp .f { width: 38px; height: 38px; flex: none; --c: var(--c); }
.dp b { display: block; font-size: 12px; font-weight: 900; line-height: 1.2; white-space: nowrap; } .dp .pill { font-size: 9px; padding: 0 4px 1px; display: inline-block; margin-top: 1px; }
.dp em { display: block; font-style: normal; font-size: 9px; font-weight: 800; color: #5C6B68; margin-top: 1px; white-space: nowrap; }
"""
    body = f'<div class="yrs">{cols}</div>'
    n18 = len(G[2018])
    return page("今のMリーガー、いつ指名された？", f"ドラフトの歴史。2018年の最初のドラフトで指名された人のうち{n18}人が、今もMリーガー", body, css,
                "ドラフトの年・順位・指名したチームは Wikipedia の各選手の記事（2026-12-16 に確認）。順位の書き方は年によってちがう（〇巡目・全体〇番目）。チームを移った人は、最初に指名したチーム。")


# ---------------- 9 YouTube ----------------
def man(v): return f"{v / 10000:.1f}万"      # 細かい数は変わるので、小数1けたの万で（0.8万など。2026-12-16 ユーザーの指定）
def subs(s):
    s = s.replace(",", "")
    return int(float(s[:-1]) * 10000) if s.endswith("万") else int(s)
FIXNAME = {"冥府ちゃん白鳥翔)": "冥府ちゃん（白鳥翔）"}      # ページの題の括弧が欠けていた
def youtube():
    ch = {}
    for p in P:
        for c in p["youtube"]:
            if c["name"] in ch: ch[c["name"]]["who"].append(p["name"]); continue
            ch[c["name"]] = dict(c, who=[p["name"]])
    rows = sorted(ch.values(), key=lambda c: -subs(c["subs"]))
    mx = subs(rows[0]["subs"]); body = ""; small = ""
    for k, c in enumerate(rows):
        n = c["who"][0]; v = subs(c["subs"]); col = tc(BY[n]["team"]); c["name"] = FIXNAME.get(c["name"], c["name"])
        who = "".join(face(w, "bu bu3 f") for w in c["who"])
        tag = '<u>2人のチャンネル</u>' if c.get("joint") else ""
        val = man(v).replace("万", "<small>万</small>")
        if k < 10:
            body += (f'<div class="yr{" t3" if k < 3 else ""}" style="--c:{col}"><span class="rk num">{k + 1}</span><span class="fs">{who}</span>'
                     f'<div class="mid"><div class="tt">{"".join(npill(w) for w in c["who"])}{tag}</div><b class="cn">{c["name"]}</b>'
                     f'<span class="bar"><i style="width:{max(2, v / mx * 100):.1f}%"></i></span></div><b class="v num">{val}<small>人</small></b></div>')
        else:
            small += (f'<div class="ys tile" style="--c:{col}"><span class="rk num">{k + 1}</span><span class="fs">{who}</span><div class="mid">{"".join(npill(w) for w in c["who"])}'
                      f'<b class="cn">{c["name"]}</b></div><b class="v num">{val}</b></div>')
    css = """
.list { background: #fff; border: 3px solid #C92F42; border-radius: 12px; padding: 4px 8px; margin-top: 8px; }
.yr { display: flex; align-items: center; gap: 7px; padding: 4px 2px; border-bottom: 1px solid #F1E9EA; } .yr:last-child { border: 0; }
.yr.t3 { background: repeating-linear-gradient(135deg, #FFF4D6 0 8px, #FFFBEF 8px 16px); border-radius: 8px; }
.rk { width: 26px; text-align: center; font-size: 17px; color: #8A9A97; flex: none; } .t3 .rk { color: #D4A017; font-size: 21px; }
.fs { display: flex; flex: none; } .fs .f { width: 38px; height: 38px; --c: var(--c); } .fs .f + .f { margin-left: -8px; }
.mid { flex: 1; min-width: 0; } .tt { display: flex; gap: 4px; align-items: center; } .tt .pill { font-size: 10px; padding: 0 5px 1px; }
.tt u { text-decoration: none; font-size: 9px; font-weight: 900; color: #7B4BA8; border: 1.5px solid #7B4BA8; border-radius: 5px; padding: 0 4px 1px; }
.cn { display: block; font-size: 11px; font-weight: 800; color: #33403D; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-top: 1px; }
.bar { display: block; height: 7px; background: #F3ECEC; border-radius: 4px; margin-top: 2px; } .bar i { display: block; height: 100%; border-radius: 4px; background: #C92F42; }
.v { width: 96px; text-align: right; font-size: 20px; color: #1F2A28; flex: none; } .v small { font-size: 11px; font-family: 'Noto Sans JP'; }
"""
    css += """
.rest { display: grid; grid-template-columns: repeat(3, 1fr); gap: 5px; margin-top: 7px; }
.ys { display: flex; align-items: center; gap: 4px; padding: 4px 5px; border: 2px solid #F1E0E2; } .ys .rk { width: 20px; font-size: 13px; } .ys .fs .f { width: 30px; height: 30px; }
.ys .mid .pill { font-size: 9px; padding: 0 3px 1px; } .ys .cn { font-size: 8.5px; } .ys .v { width: auto; font-size: 14px; } .ys .v small { font-size: 9px; }
"""
    return page("Mリーガーの YouTube 登録者数ランキング", "麻雀の解説・配信・日常…チャンネルを持つMリーガー", f'<div class="list">{body}</div><div class="rest">{small}</div>', css,
                f"{CHECKED}に各チャンネルのページで確かめた登録者数を、0.1万人の位まで（数は日々変わる）。本人のチャンネル・本人が出ている2人のチャンネル。チャンネルは Wikipedia の各選手の記事に載っているもの。")


SHEETS = {"road": road, "proage": proage, "hometown": hometown, "tsunagari": tsunagari, "onaidoshi": onaidoshi, "draft": draft, "youtube": youtube}


def render(keys):
    from playwright.sync_api import sync_playwright
    from catchy import CENTER_JS, OVERLAP_JS
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for k in keys:
            hp = os.path.join(OUT, f"_{k}.html"); io.open(hp, "w", encoding="utf-8").write(SHEETS[k]())
            pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
            pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(400)
            h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
            over = pg.evaluate("[...document.querySelectorAll('.pill, b, .lk, .cn')].filter(e => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow !== 'visible').map(e => e.textContent.slice(0, 14))")
            print(k, "高さ", h, "ずれ", pg.evaluate(CENTER_JS)[:5], "重なり", pg.evaluate(OVERLAP_JS), "はみ出し", over[:6])
            pg.set_viewport_size({"width": 794, "height": h})
            pg.screenshot(path=os.path.join(OUT, f"mleague-{k}.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); pg.close()
            os.remove(hp)
        b.close()


if __name__ == "__main__":
    render([a for a in sys.argv[1:] if a in SHEETS] or list(SHEETS))

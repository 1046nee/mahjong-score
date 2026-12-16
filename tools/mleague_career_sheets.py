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


# ---------------- 敷きつめ（2026-12-16 ユーザーの指定）: 同じ大きさの札を左から順に。組の頭に色の札（見出し）を置いて、組が変わっても続けて並べる ----------------
CARD_CSS = """
.gcs { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; align-items: flex-start; }
.gbr { flex-basis: 100%; height: 0; margin-top: -8px; }
.gc { border: 3px solid var(--c); border-radius: 12px; overflow: hidden; background: color-mix(in srgb, var(--c) 10%, #fff); }
.gb { height: 30px; background: var(--c); color: #fff; display: flex; align-items: center; justify-content: center; gap: 3px; white-space: nowrap; padding: 0 8px;
  background-image: repeating-linear-gradient(135deg, rgba(255,255,255,.16) 0 6px, transparent 6px 12px); }
.gb b { font: 900 16px Montserrat, 'Noto Sans JP'; } .gb small { font-size: 10.5px; font-weight: 800; } .gb i { font-style: normal; font-size: 11px; font-weight: 900; margin-left: 5px; background: rgba(255,255,255,.25); border-radius: 5px; padding: 0 5px 1px; }
.gb img { height: 21px; max-width: 34px; object-fit: contain; background: #fff; border-radius: 4px; padding: 1px 2px; margin-right: 4px; }
.gb .s, .sl .s { display: none; } .gb.n .l, .gb.n i, .sl.n .l, .sl.n i { display: none; } .gb.n .s, .sl.n .s { display: inline; } .gb.n b { font-size: 14px; }
.gbd { display: grid; grid-template-columns: repeat(var(--cols), 70px); gap: 6px 5px; padding: 6px 5px; }
.sb { background: color-mix(in srgb, var(--c) 24%, #fff); border-radius: 8px; padding: 0 3px 3px; display: flex; flex-direction: column; }
.sl { height: 21px; color: var(--c); display: flex; align-items: center; justify-content: center; gap: 2px; white-space: nowrap; }
.sl b { font: 900 13px Montserrat, 'Noto Sans JP'; } .sl small { font-size: 9.5px; font-weight: 800; } .sl i { font-style: normal; font-size: 9.5px; font-weight: 900; margin-left: 3px; }
.sl.c { opacity: .75; }
.st { display: grid; grid-template-columns: repeat(var(--n), 1fr); gap: 3px; flex: 1; }
.ft { background: #fff; border-radius: 6px; display: flex; flex-direction: column; align-items: center; padding: 4px 1px 3px; min-width: 0; position: relative; }
.ft .f { width: 46px; height: 46px; --c: var(--c); } .ft .pill { font-size: 9.5px; padding: 0 4px 1px; margin-top: 3px; max-width: 100%; overflow: hidden; }
.ft em { font-style: normal; font: 900 11px Montserrat; color: var(--c); margin-top: 2px; white-space: nowrap; } .ft em small { font-family: 'Noto Sans JP'; font-size: 8.5px; }
.ft .sub { font-size: 8.5px; font-weight: 800; color: #5C6B68; margin-top: 1px; white-space: nowrap; }
.ft .mm { font-size: 8px; font-weight: 800; color: #33403D; line-height: 1.25; text-align: center; margin-top: 2px; padding: 2px 2px 0; border-top: 1.5px dotted color-mix(in srgb, var(--c) 45%, #fff); width: 92%; word-break: keep-all; }
.ft .ph { width: 46px; height: 46px; border-radius: 50%; background: #DCE5E2; display: flex; align-items: flex-end; justify-content: center; overflow: hidden; }
.ft .ph svg { width: 34px; height: 38px; }
.fx { flex: 1 1 100%; align-self: stretch; border: 3px dashed #9DB9B2; border-radius: 12px; background: #F6FBF9; padding: 10px 14px; font-size: 11.5px; font-weight: 700; color: #33403D; line-height: 1.65; display: flex; flex-direction: column; justify-content: center; }
.fx ul { list-style: none; } .fx li { padding-left: 1em; text-indent: -1em; } .fx li::before { content: "・"; color: #E75620; font-weight: 900; }
.fx b { color: #177083; font-weight: 900; } .fx h3 { font-size: 12.5px; font-weight: 900; color: #177083; margin-bottom: 2px; }
"""
PH = '<span class="ph"><svg viewBox="0 0 34 38"><circle cx="17" cy="12" r="8" fill="#A9B8B4"/><path d="M2 38c0-10 7-15 15-15s15 5 15 15z" fill="#A9B8B4"/></svg></span>'      # 3Dの顔がまだない人


def cards(groups, cols=10, extra=None, inline=False):
    """カードで並べる（2026-12-16 ユーザーの指定）。groups: [(色, 帯のHTML, 中身)]。中身は札の列、または [(中見出しのHTML, [札…]), …]。
    1つのグループ＝1枚のカード（上に縞の帯）。札は同じ大きさで、カードの左から順に。中見出しは、名札と札をくっつけた小さな箱。
    1行に入らないときだけ折り返す（1行に入るものは行をまたがせない・1人だけはみ出させない）。
    inline=False: どのカードも左はしから（次のカードは次の行）。inline=True: 小さいカードは横に並べる"""
    out = []
    for col, head, items in groups:
        subs = items if items and isinstance(items[0], tuple) else [(None, items)]
        rows = [[]]; used = 0
        for sh, tl in subs:
            rest = list(tl); cont = False
            while rest:
                left = cols - used
                if used and (left == 0 or (len(rest) > left and (left < 2 or len(rest) <= cols))):
                    rows.append([]); used = 0; left = cols
                take, rest = rest[:left], rest[left:]
                rows[-1].append((sh, take, cont, used)); used += len(take); cont = True
        nc = cols if len(rows) > 1 else used
        body = ""
        for ri, row in enumerate(rows):
            for sh, take, cont, c0 in row:
                pos = f"grid-row:{ri + 1};grid-column:{c0 + 1} / span {len(take)}"
                if sh is None:
                    body += "".join(t.replace('class="ft"', f'class="ft" style="grid-row:{ri + 1};grid-column:{c0 + k + 1}"', 1) for k, t in enumerate(take))
                else:
                    body += (f'<div class="sb" style="{pos}"><div class="sl{" n" if len(take) == 1 else ""}{" c" if cont else ""}">{sh}</div>'
                             f'<div class="st" style="--n:{len(take)}">{"".join(take)}</div></div>')
        out.append(f'<div class="gc" style="--c:{col}"><div class="gb{" n" if nc <= 1 else ""}">{head}</div><div class="gbd" style="--cols:{nc}">{body}</div></div>')
        if not inline: out.append('<div class="gbr"></div>')
    if out and out[-1] == '<div class="gbr"></div>': out.pop()
    if extra: out.append(f'<div class="fx"><div>{extra}</div></div>')
    return f'<div class="gcs">{"".join(out)}</div>'
def tile(n, em="", sub="", team=None, tag="", memo=""):
    f = face(n, "bu bu3 f") or PH
    return (f'<div class="ft">{tag}{f}{npill(n, team)}{f"<em>{em}</em>" if em else ""}{f"<span class=sub>{sub}</span>" if sub else ""}'
            f'{f"<span class=mm>{memo}</span>" if memo else ""}</div>')
# 選手ごとの一言メモの材料（Wikipedia の各選手の記事の基本情報。2026-12-16 に確認）
CITY = {"HIRO柴田": "川崎市", "三浦智博": "小牧市", "中田花奈": "大阪府生まれ", "浅見真紀": "所沢市", "竹内元太": "長野市", "堀慎吾": "新発田市", "二階堂亜樹": "鎌倉市", "仲林圭": "武蔵野市", "伊達朱里紗": "三田市", "佐々木寿人": "仙台市",
        "佐野ひなこ": "杉並区", "内川幸太郎": "松本市", "勝又健志": "墨田区", "園田賢": "神戸市", "多井隆晴": "葛飾区", "岡田紗佳": "世田谷区", "日向藍子": "茅野市",
        "朝倉康心": "小浜市", "本田朋広": "高岡市", "東城りお": "潟上市", "松本吉弘": "横浜市", "永井孝典": "田原市", "渡辺太": "さいたま市", "滝沢和典": "長岡市",
        "瀬戸熊直樹": "勝浦市", "瑞原明奈": "佐世保市", "白鳥翔": "練馬区", "醍醐大": "松戸市", "鈴木たろう": "常総市", "鈴木優": "豊橋市", "鈴木大介": "町田市",
        "阿久津翔太": "日立市", "茅森早香": "苫小牧市", "萩原聖人": "茅ヶ崎市", "黒沢咲": "世田谷区<br>札幌市生まれ"}
CATCH = {"HIRO柴田": "紅顔のアサシン", "三浦智博": "実戦5万半荘の<wbr>感覚派", "中田花奈": "純卓の<wbr>インフルエンサー", "二階堂亜樹": "卓上の舞姫", "多井隆晴": "最速最強",
         "尻無濱航": "天然王子ワタル", "本田朋広": "北陸の役満プリンス", "東城りお": "ミス・パーフェクト", "浅見真紀": "守備を忘れた<wbr>特攻シンデレラ", "滝沢和典": "麻雀バガボンド",
         "瑞原明奈": "気高き女海賊", "白鳥翔": "麻雀ハイブリッド", "鈴木優": "戦闘民族", "阿久津翔太": "我慢が嫌いな<wbr>喰いしん坊", "黒沢咲": "強気のヴィーナス"}
TITLE = {"HIRO柴田": "鳳凰位", "三浦智博": "十段位", "二階堂亜樹": "女流桜花", "仲林圭": "雀王", "伊達朱里紗": "桜蕾戦", "佐々木寿人": "鳳凰位3回", "内川幸太郎": "十段位",
         "堀慎吾": "雀王", "多井隆晴": "令昭位5回", "本田朋広": "グランプリMAX", "浅見真紀": "女流最高位", "滝沢和典": "王位2回", "瀬戸熊直樹": "鳳凰位3回",
         "瑞原明奈": "女流最高位", "白鳥翔": "鳳凰位2回", "石井一馬": "王位", "逢川恵夢": "永世女流雀王", "醍醐大": "最高位", "鈴木大介": "最強位", "阿久津翔太": "若獅子",
         "黒沢咲": "プロクイーン", "岡田紗佳": "女流日本<wbr>シリーズ", "高宮まり": "女流日本<wbr>シリーズ"}
DSHORT = {"日本プロ麻雀連盟": "連盟", "最高位戦日本プロ麻雀協会": "最高位戦", "日本プロ麻雀協会": "協会"}



# ---------------- 2 何歳でプロになった？ ----------------
DECCOL = {1970: "#4261AA", 1980: "#E75620", 1990: "#177083"}      # 年代の色
AGECOL = {10: "#4261AA", 20: "#177083", 30: "#E75620", 40: "#C92F42"}
def proage():
    items = []
    for p in P:
        b = by(p["name"])
        if p["pro_year"] and b: items.append((p["pro_year"] - b, p))
    items.sort(key=lambda x: (x[0], x[1]["pro_year"]))
    groups = []
    for dec in (10, 20, 30, 40):
        g = [x for x in items if x[0] // 10 * 10 == dec]
        ages = sorted({a for a, _ in g})
        subs = [(f'<b>{a}</b><small>歳</small><i>{sum(1 for x, _ in g if x == a)}人</i>', [tile(p["name"], f'{p["pro_year"]}<small>年</small>', DSHORT.get(p["dantai"], p["dantai"])) for x, p in g if x == a]) for a in ages]
        groups.append((AGECOL[dec], f'<b>{dec}代</b><small class="l">でプロに</small><i>{len(g)}人</i>', subs))
    avg = sum(a for a, _ in items) / len(items)
    cnt = {d: sum(1 for a, _ in items if a // 10 * 10 == d) for d in (10, 20, 30, 40)}
    late = [p for a, p in items if a >= 30]
    extra = (f'<h3>ひとことメモ</h3><ul><li>39人の平均は<b>{avg:.1f}歳</b>。いちばん多いのは<b>23歳の6人</b>で、20代でプロになった人が<b>{cnt[20]}人</b>と7割</li>'
             '<li>いちばん若いのは<b>18歳</b>の二階堂亜樹・勝又健志（どちらも1999年に連盟）</li>'
             '<li>いちばん上は<b>49歳</b>の鈴木大介。将棋のプロ棋士で、2023年に連盟に入ってすぐBEAST Xからドラフト3巡目</li>'
             f'<li>萩原聖人は俳優で、<b>47歳</b>でプロになったその年（2018年）にドラフト1巡目。30代・40代でプロになった{len(late)}人のうち<b>{sum(1 for p in late if p["draft_year"] - p["pro_year"] <= 5)}人</b>は、プロになって5年以内にMリーガーに（その年のうちに指名は{sum(1 for p in late if p["draft_year"] == p["pro_year"])}人）</li>'
             '<li>札の下は、プロになった年と、今の所属団体（堀慎吾は協会でプロになり、今は連盟）</li></ul>')
    return page("何歳でプロになった？ 現Mリーガー39人", "2026-27シーズンの現Mリーガー。いちばん若いのは18歳、40代でプロになった人も", cards(groups, 10, extra), CARD_CSS,
                "年齢は「プロになった年 − 生まれた年」で数えた（誕生日の前後で1歳ずれることがある）。プロになった年・生年月日は Wikipedia の各選手の記事（2026-12-16 に確認）。黒沢咲は生年月日を公表していない・仲林圭はプロになった年が確かめられないので入れていない。")


# ---------------- 3 出身地マップ ----------------
PREF_LL = {"北海道": (141.35, 43.06), "秋田県": (140.10, 39.72), "宮城県": (140.87, 38.27), "茨城県": (140.45, 36.34), "埼玉県": (139.65, 35.86), "千葉県": (140.12, 35.60),
           "東京都": (139.69, 35.69), "神奈川県": (139.64, 35.45), "新潟県": (139.02, 37.90), "富山県": (137.21, 36.70), "長野県": (138.18, 36.65), "愛知県": (136.91, 35.18),
           "福井県": (136.22, 36.07), "滋賀県": (135.87, 35.00), "大阪府": (135.52, 34.69), "兵庫県": (135.18, 34.69), "長崎県": (129.87, 32.75)}
REGIONS_ORDER = ["北海道", "秋田県", "宮城県", "茨城県", "埼玉県", "千葉県", "東京都", "神奈川県", "新潟県", "富山県", "長野県", "福井県", "愛知県", "滋賀県", "大阪府", "兵庫県", "長崎県"]
HOME = {x["name"]: x for x in json.load(open(os.path.join(ROOT, "tools", "data", "mleague_hometown.json"), encoding="utf-8"))["players"]}
def bornhome(n):
    """札の下の2行: 生まれ（書いてある出典があるときだけ）と出身（出典の「出身地」）。分からないときは「情報なし」"""
    h = HOME.get(n, {}); na = '<span class="na">情報なし</span>'
    return f'<span class="bh"><i>生まれ</i>{h.get("born") or na}</span><span class="bh"><i>出身</i>{h.get("home") or na}</span>'
REGION = [("北海道・東北", "#4261AA", {"北海道", "秋田県", "宮城県"}), ("関東", "#E75620", {"茨城県", "埼玉県", "千葉県", "東京都", "神奈川県"}),
          ("中部", "#177083", {"新潟県", "富山県", "長野県", "福井県", "愛知県"}), ("近畿", "#16804A", {"滋賀県", "大阪府", "兵庫県"}), ("九州", "#7B4BA8", {"長崎県"})]
def hometown():
    G = defaultdict(list)
    for p in P: G[p["pref"]].append(p["name"])
    order = [k for k in REGIONS_ORDER if k in G]      # 北から順に
    svg = japan_svg([]).replace("</svg>", "".join(
        f'<circle cx="{jpos(*PREF_LL[k])[0]:.0f}" cy="{jpos(*PREF_LL[k])[1]:.0f}" r="{12 + 6 * len(G[k])}" fill="{next(c for _, c, ps in REGION if k in ps)}" fill-opacity=".85" stroke="#fff" stroke-width="5"/>'
        f'<text x="{jpos(*PREF_LL[k])[0]:.0f}" y="{jpos(*PREF_LL[k])[1] + 13:.0f}" text-anchor="middle" font-size="{30 + 3 * len(G[k])}" font-weight="900" fill="#fff" font-family="Montserrat">{len(G[k])}</text>'
        for k in G) + "</svg>")
    groups = []
    for reg, col, prefs in REGION:
        ks = [k for k in order if k in prefs]
        if not ks: continue
        subs = [(f'<b style="font-family:Noto Sans JP">{k}</b><i>{len(G[k])}人</i>', [tile(n, memo=bornhome(n)) for n in G[k]]) for k in ks]
        groups.append((col, f'<b style="font-family:Noto Sans JP;font-size:14px">{reg}</b><i>{sum(len(G[k]) for k in ks)}人</i>', subs))
    kanto = sum(len(G[k]) for k in REGION[1][2] if k in G)
    rank = sorted(G, key=lambda k: -len(G[k]))
    nb = sum(1 for x in HOME.values() if x["born"])
    memo = (f'<h3>ひとことメモ</h3><ul><li>関東が<b>{kanto}人</b>で半分以上。いちばん多いのは<b>{rank[0]}の{len(G[rank[0]])}人</b>、次が{rank[1]}の{len(G[rank[1]])}人</li>'
            '<li>生まれた所と出身がちがう人：黒沢咲は<b>札幌市生まれ・世田谷区出身</b>（Mリーグ公式の出身地は北海道）、中田花奈は<b>大阪府生まれ・埼玉県出身</b>。'
            '岡田紗佳は日本で生まれ、<b>6歳から6年間は上海</b>で暮らした（出身は世田谷区）。東城りおは秋田県潟上市（旧・飯田川町）、鈴木たろうは常総市（旧・水海道市）</li>'
            f'<li>「〇〇生まれ」と書いてある出典が見つかったのは<b>{nb}人</b>。ほかの人は、どのプロフィールも「出身地」だけ（生まれは情報なし）</li>'
            '<li>中国・四国の出身はまだ<b>0人</b>。九州は長崎県佐世保市の瑞原明奈だけ</li>'
            f'<li>40人で<b>{len(G)}の都道府県</b>（北から順に並べた）</li></ul>')
    body = cards(groups, 10, memo, inline=True)
    css = CARD_CSS + """.ft .mm { padding-top: 3px; } .bh { display: flex; gap: 3px; justify-content: center; align-items: baseline; line-height: 1.6; text-align: left; }
.bh i { font-style: normal; font-size: 7px; font-weight: 900; color: #fff; background: color-mix(in srgb, var(--c) 70%, #fff); border-radius: 3px; padding: 0 2px; flex: none; }
.bh .na { color: #9AA7A4; font-weight: 700; }"""
    return page("現Mリーガー40人の出身地", "あなたの地元のMリーガーは？ 2026-27シーズンの現Mリーガー40人を地方・都道府県ごとに", body, css,
                "都道府県はMリーグ公式サイトの各チームの選手紹介（2026年指名の3人と黒沢咲は Wikipedia・キンマWeb）。生まれ・出身は Wikipedia の各選手の記事・キンマWebの雀士名鑑・最高位戦の会員ページ・本人の公式サイトなどをくらべた（2026-12-16 に確認）。「生まれ」は「〇〇生まれ」と書いてある出典があるときだけ。")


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
    groups = []
    for dec in sorted({y // 10 * 10 for y in G}):
        ys = [y for y in sorted(G) if y // 10 * 10 == dec]
        subs = [(f'<b>{y}</b><small class="l">年生まれ</small><small class="s">年</small><i>{len(G[y])}人</i>',
                 [tile(n, f'{int(MT.BIRTH[n][5:7])}/{int(MT.BIRTH[n][8:10])}') for n in sorted(G[y], key=lambda n: MT.BIRTH[n])]) for y in ys]
        groups.append((DECCOL[dec], f'<b>{dec}</b><small class="l">年代生まれ</small><small class="s">年代</small><i>{sum(len(G[y]) for y in ys)}人</i>', subs))
    most = max(G, key=lambda y: len(G[y]))
    names = [n for y in G for n in G[y]]
    bd = defaultdict(list)
    for n in names: bd[MT.BIRTH[n][5:]].append(n)
    same = [(k, v) for k, v in sorted(bd.items()) if len(v) >= 2]
    dec = {d: sum(len(G[y]) for y in G if y // 10 * 10 == d) for d in (1970, 1980, 1990)}
    tm86 = sorted({SHORT[BY[n]["team"]] for n in G[most]})
    pairs = defaultdict(list)
    for n in G[most]: pairs[BY[n]["team"]].append(n)
    dup = [v for v in pairs.values() if len(v) >= 2]
    none = [y for y in range(min(G), max(G) + 1) if y not in G]
    extra = (f'<h3>ひとことメモ</h3><ul><li>いちばん多いのは<b>{most}年生まれの{len(G[most])}人</b>。{len(tm86)}チームに分かれていて、'
             + ("".join(f'{"・".join(v)}は同じ{SHORT[BY[v[0]]["team"]]}の同い年' for v in dup) or "同じチームの同い年はいない") + '</li>'
             f'<li>年代で見ると1970年代{dec[1970]}人・<b>1980年代{dec[1980]}人</b>・1990年代{dec[1990]}人。半分以上が1980年代生まれ</li>'
             f'<li>いちばん上は1970年生まれの瀬戸熊直樹、いちばん下は1996年生まれの阿久津翔太で、<b>26歳差</b>。{"・".join(f"{y}年" for y in none)}生まれは0人</li>'
             + "".join(f'<li>誕生日が同じ<b>{int(k[:2])}月{int(k[3:])}日</b>：{"・".join(f"{n}（{MT.BIRTH[n][:4]}年）" for n in v)}</li>' for k, v in same)
             + '</ul>')
    return page("同い年の現Mリーガーは誰？", f"2026-27シーズンの現Mリーガーを生まれた年ごとに、誕生日つき。いちばん多いのは{most}年生まれの{len(G[most])}人", cards(groups, 10, extra), CARD_CSS,
                "生年月日は Wikipedia の各選手の記事（2026-11-22 に確認）。黒沢咲は生年月日を公表していないので入れていない。学年ではなく、生まれた年（1〜12月）で分けた。")


# ---------------- 7 ドラフトの歴史 ----------------
DRAFT = json.load(open(os.path.join(ROOT, "tools", "data", "mleague_draft.json"), encoding="utf-8"))      # 2018〜2026年の指名の全員（Wikipedia「Mリーグ20xx-yy」各シーズンの記事）
NOWTEAM = {p: t for t, ps in MT.TEAMS for p, _ in ps}
YEARCOL = ["#E75620", "#177083", "#4261AA", "#16804A", "#7B4BA8", "#C92F42", "#B8860B", "#0E7C9A", "#5E6B2E"]
def stay(n, t):
    """その人がそのチームにいた年（MT.PAST）。今もいる人は「2026-27も出場」"""
    if NOWTEAM.get(n) == t: return '<span style="white-space:nowrap;font-size:7.5px">2026-27も出場</span>'
    for pn, _, y0, y1, to in MT.PAST.get(t, []):
        if pn == n: return f"{y0}〜{y1}年" + (f"<br>→{to}へ" if to and to != "復帰" else "")
    return ""
def draft():
    groups = []
    for k, y in enumerate(sorted({d["year"] for d in DRAFT})):
        ds = [d for d in DRAFT if d["year"] == y]
        if y == 2018: tord = list(dict.fromkeys(d["team"] for d in ds))      # 2018年は表の順（全体の順番がない）
        else: tord = sorted({d["team"] for d in ds}, key=lambda t: min(d["overall"] for d in ds if d["team"] == t))
        subs = []
        for t in tord:
            xs = sorted([d for d in ds if d["team"] == t], key=lambda d: (d["overall"] or 0, d["round"] or 0))
            subs.append((f'{MT.logo(MT.INFO[t][0], t)}<b class="tn">{SHORT[t]}</b>',
                         [tile(d["name"], f'{d["round"]}<small>巡目</small>' if d["has_round"] else f'全体{d["overall"]}<small>番目</small>',
                               (f'全体{d["overall"]}番目' if d["overall"] else "") if d["has_round"] else ("新チームの指名" if d["expansion"] else ""), team=t,
                               tag='<span class="now">現</span>' if NOWTEAM.get(d["name"]) == t else "") for d in xs]))
        groups.append((YEARCOL[k % len(YEARCOL)], f'<b>{y}</b><small class="l">年のドラフト</small><small class="s">年</small><i>{len(ds)}人</i>', subs))
    n = len(DRAFT); now = sum(1 for d in DRAFT if NOWTEAM.get(d["name"]) == d["team"])
    by_team = defaultdict(int)
    for d in DRAFT: by_team[d["team"]] += 1
    top = max(by_team, key=by_team.get)
    extra = (f'<h3>ひとことメモ</h3><ul><li>2018〜2026年の9回のドラフトで、指名は<b>のべ{n}人</b>。そのうち<b>{now}人</b>が、指名したチームで2026-27シーズンも出場中の現Mリーガー（「現」の印）</li>'
             '<li>最初の2018年は7チームが3人ずつ<b>21人</b>。3巡目で鈴木たろうをドリブンズ・ABEMAS・Piratesの3チームが指名し、抽選でドリブンズに。重なって指名されたのは、今もこの1回だけ</li>'
             '<li>2019年からは前のシーズンの下位から1人ずつ指名する順番に。新しく入ったチームは<b>最初にまとめて指名</b>（2019年サクラナイツ3人・2023年 BEAST X 4人・2025年 JETS 4人）。'
             'このまとめての指名には「巡目」がなく、公式の発表も指名の順番だけなので、全体の何番目かで書いた。2019年・2020年も1人ずつの1回だけなので巡目なし</li>'
             '<li>2020年は<b>堀慎吾の1人だけ</b>。指名がいちばん少ない年</li>'
             f'<li>指名がいちばん多いチームは{SHORT[top]}の<b>のべ{by_team[top]}人</b></li>'
             '<li>2回指名された人も4人（朝倉康心・東城りお・滝沢和典・内川幸太郎）。顔のない人は、これから作る</li></ul>')
    css = CARD_CSS + """.ft .now { position: absolute; top: 2px; left: 2px; font-size: 9px; font-weight: 900; color: #fff; background: var(--c); border-radius: 4px; padding: 0 3px 1px; line-height: 1.3; }
.ft .sub { font-size: 7.5px; } .sl b.tn { font-family: 'Noto Sans JP'; font-size: 11.5px; } .sl.n b.tn { font-size: 9.5px; } .sl.n img { display: none; } .sl img { height: 15px; max-width: 24px; object-fit: contain; background: #fff; border-radius: 3px; padding: 1px; margin-right: 3px; }"""
    return page("Mリーグ ドラフト指名の全員", f"2018〜2026年の9回、のべ{n}人。年ごとに、指名したチームと何巡目・全体の何番目か", cards(groups, 10, extra, inline=True), css,
                "指名の年・巡目・全体の順番・チームは Wikipedia「Mリーグ2018-19」〜「Mリーグ2026-27」の記事のドラフトの表（2026-12-16 に確認）。2018年は全体の順番がない。BEAST Japanext（2023年）は今の BEAST X で書いた。新チームのまとめての指名は、Mリーグ公式の発表（2025年）・BEAST Japanext の発表（2023年）とも指名の順番だけで巡目がない。")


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

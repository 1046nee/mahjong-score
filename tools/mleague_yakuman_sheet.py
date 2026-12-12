# -*- coding: utf-8 -*-
"""Mリーグで出た役満の全記録（Xの投稿用の1枚。2026-12-11 ユーザーの依頼）。
役満の一覧（日付・何戦目・局・役・東南西北の席・アガった人・振り込んだ人）は Wikipedia「Mリーグ」の「役満」の表。
その試合の最終順位とポイントは Mリーグ公式サイトの成績データ（m-league.jp/api/mleague/data?kind=games&year=…&phase=…）を
日付と4人の顔ぶれで突き合わせた（34回すべて一致）。データは tools/data/mleague_yakuman.json。
手牌・捨て牌・巡目・局の途中の持ち点は公開のデータがないので載せていない。
出力: まじゃすこ素材/x/mleague-yakuman/mleague-yakuman.png
実行: python tools/mleague_yakuman_sheet.py
"""
import io, json, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402
from catchy import CSS as CY, FONT_LINK  # noqa: E402
from bust import img_tag  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-yakuman")
Y = json.load(open(os.path.join(ROOT, "tools", "data", "mleague_yakuman.json"), encoding="utf-8"))
YCOL = {"四暗刻": "#177083", "国士無双": "#C92F42", "大三元": "#2FA05A", "小四喜": "#7B4BA8"}
SEAT = "東南西北"
# 役満のテンパイまで行った「幻の役満」（Wikipedia の同じ節の注記）
TENPAI = [("2023/2/9", "黒沢咲", "清老頭", "東1局2本場"), ("2024/1/22", "松ヶ瀬隆弥", "緑一色", "東3局1本場"), ("2024/3/29", "堀慎吾", "小四喜・字一色（ダブル役満）", "南2局")]


def tcol(team):
    k = team.replace(" ", "")
    for t, (c1, _) in MT.TCOL.items():
        if t.replace(" ", "") == k: return c1
    return "#8A9A97"


def row(y):
    res = {r["name"]: r for r in y["result"]}
    w = y["win"][0]; lose = y["lose"][0] if y["lose"] else ""
    wr = res[w]; yk = y["yaku"].replace("（単騎）", ""); tanki = "単騎" if "単騎" in y["yaku"] else ""
    how = f'<em class="ron">ロン<small>←{lose}</small></em>' if lose else '<em class="tsumo">ツモ</em>'
    seats = ""
    for k, n in enumerate(y["seats"]):
        r = res[n]; cls = "w" if n == w else ("l" if n == lose else "")
        seats += f'<span class="st {cls}" style="--c:{tcol(r["team"])}"><i>{SEAT[k]}</i><b>{n}</b><u class="r{r["rank"]}">{r["rank"]}着</u><small>{r["point"]:+.1f}</small></span>'
    ser = "" if y["series"] == "レギュラー" else f'<i class="ser">{y["series"][:2] if y["series"] != "ファイナル" else "決勝"}</i>'
    top = "" if wr["rank"] == 1 else ' class="nt"'
    g = y["game"].replace("白卓", "白").replace("黒卓", "黒")
    return (f'<div class="rw"><span class="no">{y["no"]}</span><span class="dt">{y["date"]}<small>{g}{ser}</small></span><span class="ky">{y["kyoku"]}</span>'
            f'<span class="yk" style="--y:{YCOL[yk]}">{yk}<small>{tanki}</small></span>'
            f'<span class="wn{" hf" if img_tag(w) else ""}" style="--c:{tcol(wr["team"])}">{img_tag(w, "fc", face=True)}<b>{w}</b>{how}<span{top}>{wr["rank"]}着</span></span><span class="sts">{seats}</span></div>')


def html():
    # シーズンごとに太い枠＋塗った帯の箱（2026-12-11 キャッチーに。上のまとめの箱はやめた）
    rows, last = "", ""
    for y in Y:
        if y["season"] != last:
            n = sum(1 for z in Y if z["season"] == y["season"])
            rows += ('</div></div>' if last else '') + f'<div class="sea cy" style="--c:#177083"><span class="wmt">{y["season"][2:4]}</span><div class="hd">{y["season"]}<small>{n}回</small></div><div class="sb">'; last = y["season"]
        rows += row(y)
    rows += '</div></div>'
    cnt = Counter(y["yaku"].replace("（単騎）", "") for y in Y)
    # まだ一度も出ていない役満も「0回」で並べる（2026-12-11 ユーザーの指定）
    NOT_YET = ["大四喜", "字一色", "緑一色", "清老頭", "九蓮宝燈", "四槓子", "天和", "地和"]
    yk = "".join(f'<span style="--y:{YCOL[k]}"><i>{k}</i><b>{v}</b>回</span>' for k, v in cnt.most_common()) + "".join(f'<span class="z0"><i>{k}</i><b>0</b>回</span>' for k in NOT_YET if k not in cnt)
    wins = Counter(y["win"][0] for y in Y).most_common()
    top = [n for n, c in wins if c == wins[0][1]]; second = [n for n, c in wins if c == 2]
    nt = [y for y in Y if [r for r in y["result"] if r["name"] == y["win"][0]][0]["rank"] != 1]
    tsumo = sum(1 for y in Y if not y["lose"])
    loses = Counter(y["lose"][0] for y in Y if y["lose"]).most_common(1)[0]
    ten = "".join(f'<li><i>{d}</i><b>{n}</b>{yk2}<small>{k}</small></li>' for d, n, yk2, k in TENPAI)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
{FONT_LINK}
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=swap" rel="stylesheet"><style>
{CY}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 28px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 9px 12px; }}
header h1 {{ flex: 1; font-size: 26px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.sum {{ display: grid; grid-template-columns: 1.25fr 1fr 1fr; gap: 6px; margin-top: 7px; }}
.sum > div {{ background: #fff; border-radius: 10px; padding: 6px 10px; }} .sum h3 {{ font-size: 11px; font-weight: 900; color: #177083; margin-bottom: 2px; }}
.yks {{ display: flex; flex-wrap: wrap; gap: 3px 8px; }} .yks span {{ font-size: 11px; font-weight: 800; }} .yks i {{ font-style: normal; color: #fff; background: var(--y); border-radius: 4px; padding: 0 5px 2px; margin-right: 3px; font-weight: 900; }} .yks b {{ font-size: 18px; font-weight: 900; color: var(--y); }}
.sum p {{ font-size: 12px; font-weight: 900; line-height: 1.45; }} .sum p small {{ display: block; font-size: 10px; font-weight: 700; color: #6B7A77; line-height: 1.4; }} .sum p em {{ font-style: normal; color: #C92F42; font-size: 18px; }}
.tb {{ background: #fff; border-radius: 10px; padding: 4px 8px 6px; margin-top: 7px; }}
.ss {{ display: flex; align-items: baseline; gap: 6px; margin-top: 5px; padding: 2px 0 1px; border-bottom: 2px solid #177083; }} .ss b {{ font-size: 12.5px; font-weight: 900; color: #177083; }} .ss span {{ font-size: 10px; font-weight: 800; color: #6B7A77; }}
.rw {{ display: grid; grid-template-columns: 18px 62px 54px 54px 132px minmax(0, 1fr); gap: 4px; align-items: center; padding: 2px 0; border-bottom: 1px solid #EEF3F1; }}
.no {{ font-size: 9.5px; font-weight: 900; color: #9AA8A4; text-align: right; }}
.dt {{ font-size: 10px; font-weight: 900; line-height: 1.15; }} .dt small {{ display: flex; align-items: center; gap: 2px; margin-top: 2px; font-size: 8.5px; color: #6B7A77; font-weight: 700; }}      /* 決勝・セミの札が日付にかからないよう行を分ける（2026-12-11） */
.ser {{ font-style: normal; font-size: 8px; line-height: 1.2; color: #fff; background: #D4A017; border-radius: 3px; padding: 1px 4px 2px; }}
.ky {{ font-size: 9.5px; font-weight: 800; color: #33403D; line-height: 1.2; }}
.yk {{ font-size: 10.5px; font-weight: 900; color: #fff; background: var(--y); border-radius: 5px; text-align: center; padding: 1px 0 3px; line-height: 1.1; }} .yk small {{ display: block; font-size: 8px; opacity: .9; }}
.wn {{ display: grid; grid-template-columns: 1fr auto; align-items: center; background: color-mix(in srgb, var(--c) 16%, #fff); border: 2px solid var(--c); border-radius: 6px; padding: 1px 4px; line-height: 1.15; }}
.wn b {{ font-size: 11.5px; font-weight: 900; }} .wn > span {{ grid-row: 1 / span 2; grid-column: 2; font-size: 10px; font-weight: 900; color: #D4A017; }} .wn > span.nt {{ color: #C92F42; background: #FCE8EA; border-radius: 4px; padding: 1px 3px; }}
.wn em {{ font-style: normal; font-size: 8.5px; font-weight: 900; }} .wn em small {{ font-size: 8.5px; color: #C92F42; margin-left: 1px; }} .ron {{ color: #C92F42; }} .tsumo {{ color: #177083; }}
.sts {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 2px; }}
.st {{ display: grid; grid-template-columns: 15px minmax(0, 1fr) auto; grid-template-rows: auto auto; column-gap: 3px; background: #F6F9F8; border-radius: 4px; padding: 1px 3px; }}
.st i {{ grid-row: 1 / span 2; font-style: normal; font-size: 8.5px; font-weight: 900; color: #fff; background: var(--c); border-radius: 3px; text-align: center; align-self: center; line-height: 1.5; }}
.st b {{ font-size: 9px; font-weight: 800; white-space: nowrap; overflow: hidden; }} .st u {{ text-decoration: none; font-size: 8.5px; font-weight: 900; text-align: right; }}
.st small {{ grid-column: 2 / span 2; font-size: 8px; font-weight: 700; color: #6B7A77; }}
.st.w {{ background: #FFF6D8; }} .st.w b {{ font-weight: 900; }} .st.l {{ background: #FCE8EA; }}
.r1 {{ color: #D4A017; }} .r2 {{ color: #6E8CA8; }} .r3 {{ color: #8A9A97; }} .r4 {{ color: #C92F42; }}
.ten {{ background: #fff; border-radius: 10px; padding: 6px 10px; margin-top: 7px; display: grid; grid-template-columns: auto 1fr; gap: 10px; align-items: center; }}
.ten h3 {{ font-size: 13px; font-weight: 900; color: #7B4BA8; line-height: 1.25; }} .ten h3 small {{ display: block; font-size: 9.5px; color: #6B7A77; font-weight: 700; }}
.ten ul {{ list-style: none; display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }} .ten li {{ font-size: 11px; font-weight: 800; line-height: 1.35; border-left: 3px solid #7B4BA8; padding-left: 5px; }}
.ten li i {{ font-style: normal; display: block; font-size: 9px; color: #6B7A77; }} .ten li b {{ margin-right: 4px; }} .ten li small {{ display: block; font-size: 9px; color: #6B7A77; }}
.src {{ font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 6px; line-height: 1.5; }}
/* キャッチーな見た目（2026-12-11）: シーズンごとに太い枠＋色帯＋しま模様、行は白い札。幻の役満は紫の太い枠 */
.tbs {{ display: grid; gap: 5px; margin-top: 6px; }}
.sea > .hd {{ font-size: 12px; padding: 0 9px 1px; }} .sea > .hd small {{ margin-left: auto; font-size: 11px; font-weight: 900; background: #fff; color: #177083; border-radius: 9px; padding: 0 8px 1px; }}
.sea .wmt {{ font-size: 80px; bottom: -18px; }}
.sb {{ position: relative; padding: 3px 5px 4px; display: grid; gap: 2px; }}
.rw {{ background: #fff; border-radius: 7px; padding: 1px 5px; border-bottom: 0; box-shadow: 0 1px 1px rgba(0,0,0,.06); }}
.ten {{ border: 3px solid #7B4BA8; background: repeating-linear-gradient(135deg, #F3EEFA 0 8px, #FBF8FE 8px 16px); }}
.ten li {{ border-left: 0; padding: 4px 7px; background: #fff; border-radius: 7px; box-shadow: 0 1px 1px rgba(0,0,0,.06); }}
.yks2 {{ display: flex; flex-wrap: wrap; gap: 3px 8px; margin-top: 6px; background: #fff; border: 3px solid #D4A017; border-radius: 10px; padding: 5px 9px; align-items: center; }}
.yks2 .z0 {{ color: #8A9A97; }} .yks2 .z0 i {{ background: #B4C0BD; }}
.yks2 > b {{ font-size: 11.5px; font-weight: 900; color: #8A6406; margin-right: 2px; }} .yks2 span {{ font-size: 11px; font-weight: 800; }} .yks2 i {{ font-style: normal; color: #fff; background: var(--y); border-radius: 4px; padding: 0 5px 2px; margin-right: 3px; }}
/* アガった人に3D動画の顔（2026-12-11 ユーザーの希望）。名簿にいない元Mリーガーは無し */
.wn.hf {{ grid-template-columns: 24px 1fr auto; column-gap: 4px; }} .wn.hf > span {{ grid-column: 3; }} .wn.hf b, .wn.hf em {{ grid-column: 2; }}
.wn .fc {{ grid-row: 1 / span 2; width: 24px; height: 24px; border-radius: 50%; background: #fff; object-fit: cover; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 8px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><h1>Mリーグで出た役満、全{len(Y)}回<small>2018-19〜2026-27（12月11日時点）　いつ・どの局で・誰が・誰から　その試合の最終順位まで</small></h1>{logo_html()}</header>
<div class="yks2"><b>役ごとの回数</b>{yk}</div>
<div class="tbs">{rows}</div>
<div class="ten"><h3>テンパイまで行った<br>幻の役満<small>まだ一度も出ていない役（清老頭・緑一色・字一色）</small></h3><ul>{ten}</ul></div>
<p class="src">役満の一覧（日付・局・席・アガった人・振り込んだ人）は Wikipedia「Mリーグ」の役満の表。最終順位・ポイントは Mリーグ公式サイトの成績データ。席は役満が出た局の家（東南西北）。黄色がアガった人、赤が振り込んだ人。白・黒は2卓同時開催の卓。</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>Wikipedia・Mリーグ公式の成績データをもとに作成</span></footer>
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
        from catchy import OVERLAP_JS; print("札と文字の重なり", pg.evaluate(OVERLAP_JS))
        over = pg.evaluate("[...document.querySelectorAll('.st b, .wn b, .dt, .ky, .yk, .sum p')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleague-yakuman.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over)
    os.remove(hp)


if __name__ == "__main__":
    render()

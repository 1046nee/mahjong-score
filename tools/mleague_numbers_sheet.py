# -*- coding: utf-8 -*-
"""数字で読むMリーグ（Xの投稿用の1枚。2026-12-08 ユーザーの依頼「Mリーグ関係の数字に、経緯・歴史・人・チームの説明を」）。
16の数字を「しくみ・試合・人・記録」の4つに分け、それぞれに経緯や人・チームの一言を付ける。
「歴代の優勝チームと個人賞」の1枚（mleague_history_sheet.py）と中身が重ならないように、優勝と個人賞の一覧は載せない。
見た目は全10チームの1枚（mleague_teams_sheet.py）と同じ: 薄い緑の地・緑の見出しの左にMリーグのロゴ・右にまじゃすこのロゴ。
数字は記事 blog-mleague-history・blog-mleague-2026（Mリーグ公式・公式X・Wikipedia で確かめたもの）と同じ。2026年12月時点。
ロゴは非公開の素材リポジトリ まじゃすこ素材/x/mleague-teams/src/ から読む。公開サイトには載せない。
出力: まじゃすこ素材/x/mleague-numbers/mleague-numbers.png
実行: python tools/mleague_numbers_sheet.py
"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-numbers")
DR, PI, FU, SA, KO, AB, PH, RA, BX, EJ = "赤坂ドリブンズ", "U-NEXT Pirates", "EX風林火山", "KADOKAWAサクラナイツ", "KONAMI麻雀格闘倶楽部", "渋谷ABEMAS", "セガサミーフェニックス", "TEAM RAIDEN / 雷電", "BEAST X", "EARTH JETS"
SHORT = {EJ: "EARTH JETS", DR: "ドリブンズ", FU: "風林火山", SA: "サクラナイツ", KO: "格闘倶楽部", AB: "ABEMAS", PH: "フェニックス", RA: "雷電", BX: "BEAST X", PI: "Pirates"}


def logo(team, h):
    return f'<span class="mi" style="height:{h}px;width:{int(h * 1.25)}px">{MT.logo(MT.INFO[team][0], team)}</span>'


def tc(team):
    return f"color-mix(in srgb, {MT.TCOL[team][0]} 62%, #1F2A28)"


def tm(team):      # ロゴ＋チームの色の字（塗りつぶさない）
    return f'<span class="tm">{logo(team, 18)}<b style="color:{tc(team)}">{SHORT[team]}</b></span>'


# ---- 小さな図 ----
def bars():      # 1チームのレギュラーシーズンの試合数
    v = [("18", 80), ("19", 90), ("20", 90), ("21", 90), ("22", 94), ("23", 96), ("24", 96), ("25", 120)]
    return '<div class="bars">' + "".join(f'<span><i style="height:{n / 120 * 34:.1f}px"{" class=hi" if n == 120 else ""}></i><em>{n}</em><small>{y}</small></span>' for y, n in v) + "</div>"


def orgs():      # 40人の所属団体（記事 blog-mleague-2026 と同じ色）
    o = [("連盟", 20, "#16804A"), ("最高位戦", 14, "#2F5DA8"), ("協会", 5, "#E07A1F"), ("RMU", 1, "#7B4BA8")]
    bar = "".join(f'<i style="flex:{n};background:{c}"></i>' for _, n, c in o)
    leg = "".join(f'<span><i style="background:{c}"></i>{k} {n}</span>' for k, n, c in o)
    return f'<div class="org"><div class="ob">{bar}</div><div class="ol">{leg}</div></div>'


def flow():      # 10 → 6 → 4 → 1
    st = [("10", "レギュラー"), ("6", "セミファイナル"), ("4", "ファイナル"), ("1", "優勝")]
    out = []
    for k, (n, l) in enumerate(st):
        out.append(f'<span class="fs"><b>{n}</b><small>{l}</small></span>')
        if k < 3: out.append('<span class="fa">½</span>')
    return '<div class="flow">' + "".join(out) + "</div>"


def joins():
    j = [("2018", "7チームで開幕", None), ("2019", "", SA), ("2023", "", BX), ("2025", "", EJ)]
    return '<div class="joins">' + "".join(f'<span><em>{y}</em>{tm(t) if t else f"<b>{s}</b>"}</span>' for y, s, t in j) + "</div>"


def orig():      # 最初のシーズンから同じチーム（13人）
    g = [(AB, 3), (RA, 3), (DR, 2), (KO, 2), (FU, 2), (PH, 1)]
    return '<div class="orig">' + "".join(f'<span>{logo(t, 18)}<b>{n}</b></span>' for t, n in g) + "</div>"


# (区分, 色, [(数字, 単位, 見出し, 説明, 図 or 札)])
SEC = [
    ("しくみ", "#177083", [
        ("2018", "年", "開幕の年", "プロ団体の垣根をこえて選ばれた選手が、企業がオーナーのチームで戦うリーグとして始まった。全試合をABEMAで生配信", ""),
        ("7→10", "チーム", "チームの数", "7チームで始まり、新しいチームが加わり、8シーズン目（2025-26）に10チームに", joins()),
        ("½", "", "ポイントは半分で持ち越し", "勝ち上がるたびに半分になるので差も半分。2019-20はレギュラー6位の" + tm(PI) + "が優勝", flow()),
        ("+50", "", "1位の順位点", "25,000点持ち・30,000点返し。ウマ+30とオカ+20で、1位は+50（2位+10・3位−10・4位−30）", ""),
    ]),
    ("試合", "#4261AA", [
        ("120", "試合", "1チームのレギュラーシーズン", "チームが増えるたびに増え、最初の80試合の1.5倍", bars()),
        ("2", "卓", "同時に対局する日", "試合が増えても放送の日を増やしすぎないように、2025-26から2卓同時の日。2026-27は9月21日〜12月25日の全試合日が2卓", ""),
        ("20", "試合", "1人が出る試合数の下限", "2025-26から。どの選手も20試合以上に出る", ""),
        ("週4", "日", "月・火・木・金の夜7時", "全試合をABEMAで無料で生配信。ハイライトは翌日に公式YouTubeで", ""),
    ]),
    ("人", "#16804A", [
        ("40", "人", "選手（1チーム4人）", "最初は1チーム3人。2019-20に男女混成が必須になり、2022-23から4人に固定", ""),
        ("20", "人", "日本プロ麻雀連盟の選手", "40人の半分。全員がどこかのプロ団体に所属するプロ雀士", orgs()),
        ("13", "人", "最初から同じチームの選手", "2018-19の開幕から移籍せずに戦い続けている（2026-27）", orig()),
        ("3", "人", "2026年のドラフトで加入", "前のシーズンの順位が下のチームから1人ずつ指名。抽選はなし。朝倉康心は最初のシーズンにいた" + tm(PI) + "へ復帰", ""),
    ]),
    ("記録", "#A8283A", [
        ("112,800", "点", "1試合の最高スコア", "鈴木たろう（" + tm(DR) + "・2023-24）。前のシーズンに黒沢咲（" + tm(RA) + "）が出した112,700点を100点上回った", ""),
        ("+1115.5", "", "チームのレギュラー最高", tm(DR) + "（2024-25）。それまでの記録は" + tm(PI) + "の+887.6（2023-24）", ""),
        ("−1256.1", "", "チームのレギュラー最低", tm(RA) + "（2021-22）。8シーズンでまだ優勝のないチームの1つ", ""),
        ("+614.0", "", "歴代でいちばん高い個人スコア賞", "下石戟（" + tm(BX) + "・2025-26）。それまでで最高だった佐々木寿人の+494.1を100以上上回った", ""),
    ]),
]


def card(num, unit, head, desc, fig, col):
    return f"""<div class="cd" style="--c:{col}">
  <div class="nm"><b>{num}</b><small>{unit}</small></div>
  <div class="tx"><h4>{head}</h4><p>{desc}</p>{fig}</div>
</div>"""


def html():
    secs = "".join(f'<section><h2 style="--c:{c}"><span>{n}</span></h2><div class="grid">{"".join(card(*x, c) for x in cs)}</div></section>' for n, c, cs in SEC)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=block" rel="stylesheet">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #EEF6F3; padding: 14px 22px 30px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; justify-content: space-between; background: #177083; color: #fff; border-radius: 8px; padding: 9px 16px; }}
header .ml {{ flex: none; background: #fff; border-radius: 8px; width: 74px; height: 62px; display: flex; align-items: center; justify-content: center; margin-right: 14px; }} header .ml img {{ max-height: 54px; max-width: 64px; display: block; }}
header h1 {{ flex: 1; font-size: 27px; font-weight: 900; line-height: 1.15; }} header h1 small {{ display: block; font-size: 12.5px; font-weight: 700; color: #DDF0EC; margin-top: 4px; }}
{LOGO_CSS}
.mi {{ display: inline-flex; align-items: center; justify-content: center; flex: none; }} .mi img {{ max-height: 100%; max-width: 100%; display: block; }}
section {{ margin-top: 10px; }}
h2 {{ display: flex; align-items: center; gap: 8px; font-size: 15px; font-weight: 900; color: var(--c); margin-bottom: 5px; }}
h2 span {{ background: var(--c); color: #fff; border-radius: 6px; padding: 1px 12px; }}
h2::after {{ content: ""; flex: 1; height: 2px; background: var(--c); opacity: .35; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 7px; }}
.cd {{ background: #fff; border-radius: 10px; border-left: 6px solid var(--c); padding: 8px 10px 8px 9px; display: grid; grid-template-columns: 112px minmax(0, 1fr); gap: 8px; align-items: center; box-shadow: 0 1px 2px rgba(0,0,0,.06); }}
.nm {{ text-align: center; line-height: 1; white-space: nowrap; }}
.nm b {{ display: inline-block; font-size: 34px; font-weight: 900; color: var(--c); letter-spacing: -.04em; }}
.nm small {{ font-size: 13px; font-weight: 900; color: var(--c); margin-left: 1px; }}
.tx h4 {{ font-size: 13.5px; font-weight: 900; line-height: 1.3; white-space: nowrap; }}
.tx p {{ font-size: 10.5px; font-weight: 700; color: #4F5C5A; line-height: 1.55; margin-top: 2px; }}
.tm {{ display: inline-flex; align-items: center; gap: 2px; vertical-align: -4px; white-space: nowrap; }} .tm b {{ font-weight: 900; }}
.bars {{ display: flex; align-items: flex-end; gap: 4px; margin-top: 4px; height: 58px; }}
.bars span {{ display: flex; flex-direction: column; align-items: center; justify-content: flex-end; width: 26px; height: 100%; }}
.bars i {{ display: block; width: 15px; background: #A9BBE0; border-radius: 3px 3px 0 0; order: 2; }} .bars i.hi {{ background: #4261AA; }}
.bars em {{ font-style: normal; font-size: 9px; font-weight: 900; color: #33403D; order: 1; }} .bars small {{ font-size: 8.5px; font-weight: 700; color: #6B7A77; order: 3; }}
.org {{ margin-top: 5px; }} .ob {{ display: flex; height: 11px; border-radius: 6px; overflow: hidden; gap: 1px; }}
.ol {{ display: flex; flex-wrap: wrap; gap: 0 8px; margin-top: 3px; font-size: 9.5px; font-weight: 800; color: #33403D; }} .ol i {{ display: inline-block; width: 8px; height: 8px; border-radius: 2px; margin-right: 2px; }}
.flow {{ display: flex; align-items: center; gap: 3px; margin-top: 5px; }}
.fs {{ display: flex; flex-direction: column; align-items: center; background: #E4F3EC; border-radius: 6px; padding: 1px 5px; }} .fs b {{ font-size: 13px; font-weight: 900; color: #177083; line-height: 1.2; }} .fs small {{ font-size: 8px; font-weight: 800; color: #4F5C5A; white-space: nowrap; }}
.fa {{ font-size: 11px; font-weight: 900; color: #E25A1C; }}
.joins {{ display: grid; grid-template-columns: 1fr 1fr; gap: 2px 8px; margin-top: 4px; font-size: 10px; font-weight: 800; }}
.joins span {{ display: flex; align-items: center; gap: 4px; white-space: nowrap; }} .joins em {{ font-style: normal; font-weight: 900; color: #177083; }} .joins b {{ color: #33403D; }}
.orig {{ display: flex; flex-wrap: nowrap; gap: 3px 5px; margin-top: 4px; }} .orig span {{ display: flex; align-items: center; gap: 2px; }} .orig b {{ font-size: 11px; font-weight: 900; color: #16804A; }}
.tip {{ margin-top: 10px; border: 1.5px solid #E25A1C; border-radius: 6px; padding: 6px 10px; font-size: 11.5px; font-weight: 700; line-height: 1.6; background: #FFF5EF; }} .tip b {{ color: #E25A1C; }}
.src {{ font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 5px; line-height: 1.5; }}
footer {{ position: absolute; left: 22px; right: 22px; bottom: 9px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><span class="ml">{MT.logo("mleague", "M")}</span><h1>数字で読むMリーグ<small>しくみ・試合・人・記録。16の数字と、その裏にある経緯</small></h1>{logo_html()}</header>
{secs}
<div class="tip">仲間内でも<b>25,000点持ち・30,000点返し・ウマ10-30</b>にすれば、Mリーグと同じ形でスコアを出せます。通算順位も、まじゃすこで自動で。</div>
<div class="src">2026年12月時点。チーム数・試合数は1チームのレギュラーシーズン。記録はレギュラーシーズンのもの（チームはその年の所属）。数字はMリーグ公式の発表・公式X・Wikipedia「Mリーグ」をもとに作成。</div>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>くわしくは「Mリーグの歴史」</span></footer>
<script>      // 入らない字は、入るまで小さくする
document.fonts.ready.then(() => {{ for (const e of document.querySelectorAll('.nm, .tx h4')) {{ let f = parseFloat(getComputedStyle(e.querySelector('b') || e).fontSize); while (e.scrollWidth > e.clientWidth + 1 && f > 10) {{ f -= .5; (e.querySelector('b') || e).style.fontSize = f + 'px'; }} }} document.body.dataset.fit = 1; }});
</script>
</body></html>"""


def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(html())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(600)
        h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
        over = pg.evaluate("[...document.querySelectorAll('.nm, .tx h4, .tx p, .joins span, header h1')].filter(e => e.scrollWidth > e.clientWidth + 1 || e.getBoundingClientRect().right > (e.closest('.cd, header') || document.body).getBoundingClientRect().right - 2).map(e => e.textContent.slice(0, 20))")
        pg.set_viewport_size({"width": 794, "height": h}); print("高さ", h, "はみ出し", over)
        pg.screenshot(path=os.path.join(OUT, "mleague-numbers.png"), full_page=True); b.close()
    os.remove(hp)
    assert not over, over


if __name__ == "__main__":
    render()

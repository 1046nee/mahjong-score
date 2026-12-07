# -*- coding: utf-8 -*-
"""Mリーグ 歴代の優勝チームと個人賞（2018-19〜2025-26）の1枚（Xの投稿用。2026-12-07 ユーザーの依頼）。
見た目は「全10チーム40人の1枚」（tools/mleague_teams_sheet.py）と同じ: 薄い緑の地・緑の見出しの左にMリーグのロゴ・右にまじゃすこのロゴ。
2026-12-07 ユーザーの指定で作り直し:
  - 時系列が流れで分かるように、左に年表の線（開幕 → 各シーズン → 2026-27 開催中）。チーム数が増えた所に印
  - 各シーズンのベスト4（ファイナルの1〜4位）をチームの小さいロゴと順位の数字で
  - まだ優勝していないチームを右の端に
  - チーム名は塗りつぶした札にしない（遠目で読みにくい）。ロゴ＋チームの色の字に
  - 個人賞は公式の賞の名前（個人スコア賞・最高スコア賞・4着回避率賞・最多トップ賞。2018-19 は最高スコア賞の代わりに平均打点賞）
数字は記事 blog-mleague-history と Wikipedia「Mリーグ」の個人タイトルの表（2026-12-07 に確認）。
ロゴはユーザーから受け取った画像（非公開の素材リポジトリ まじゃすこ素材/x/mleague-teams/src/）。公開サイトには載せない。
出力: まじゃすこ素材/x/mleague-history/mleague-history.png
実行: python tools/mleague_history_sheet.py
"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-history")
SHORT = {"EARTH JETS": "EARTH JETS", "赤坂ドリブンズ": "ドリブンズ", "EX風林火山": "風林火山", "KADOKAWAサクラナイツ": "サクラナイツ", "KONAMI麻雀格闘倶楽部": "格闘倶楽部",
         "渋谷ABEMAS": "ABEMAS", "セガサミーフェニックス": "フェニックス", "TEAM RAIDEN / 雷電": "雷電", "BEAST X": "BEAST X", "U-NEXT Pirates": "Pirates"}
DR, PI, FU, SA, KO, AB, PH, RA, BX, EJ = "赤坂ドリブンズ", "U-NEXT Pirates", "EX風林火山", "KADOKAWAサクラナイツ", "KONAMI麻雀格闘倶楽部", "渋谷ABEMAS", "セガサミーフェニックス", "TEAM RAIDEN / 雷電", "BEAST X", "EARTH JETS"
# (シーズン, チーム数, ファイナル1〜4位, レギュラーシーズン1位, ひとこと, 個人賞 [(賞, 選手, その年のチーム, 数字)])
S = [
    ("2018-19", 7, [DR, FU, AB, KO], FU, "開幕。1チーム3人", [("個人スコア賞", "多井隆晴", AB, "+476.3"), ("平均打点賞", "茅森早香", PH, "7,873点"), ("4着回避率賞", "滝沢和典", FU, ".9000")]),
    ("2019-20", 8, [PI, PH, AB, SA], PH, "レギュラー6位から優勝", [("個人スコア賞", "魚谷侑未", PH, "+451.4"), ("最高スコア賞", "魚谷侑未", PH, "94,400点"), ("4着回避率賞", "近藤誠一", PH, ".9545")]),
    ("2020-21", 8, [FU, SA, AB, DR], AB, "", [("個人スコア賞", "佐々木寿人", KO, "+494.1"), ("最高スコア賞", "佐々木寿人", KO, "94,000点"), ("4着回避率賞", "小林剛", PI, ".9677")]),
    ("2021-22", 8, [SA, PH, AB, KO], PI, "", [("個人スコア賞", "瑞原明奈", PI, "+440.6"), ("最高スコア賞", "伊達朱里紗", KO, "105,500点"), ("4着回避率賞", "多井隆晴", AB, ".9600")]),
    ("2022-23", 8, [AB, KO, RA, FU], KO, "1チーム4人に", [("個人スコア賞", "伊達朱里紗", KO, "+320.2"), ("最高スコア賞", "黒沢咲", RA, "112,700点"), ("4着回避率賞", "勝又健志", FU, ".9130")]),
    ("2023-24", 9, [PI, DR, SA, FU], PI, "全部1位の完全優勝", [("個人スコア賞", "鈴木優", PI, "+437.7"), ("最高スコア賞", "鈴木たろう", DR, "112,800点"), ("4着回避率賞", "伊達朱里紗", KO, ".9000")]),
    ("2024-25", 9, [PH, PI, DR, RA], DR, "", [("個人スコア賞", "醍醐大", PH, "+438.6"), ("最高スコア賞", "鈴木大介", BX, "91,300点"), ("4着回避率賞", "日向藍子", AB, ".9500")]),
    ("2025-26", 10, [FU, KO, RA, BX], FU, "レギュラー1位から優勝", [("個人スコア賞", "下石戟", BX, "+614.0"), ("最高スコア賞", "内川幸太郎", FU, "104,700点"), ("4着回避率賞", "白鳥翔", AB, ".8571"), ("最多トップ賞", "滝沢和典", KO, "14回")]),
]
AWC = {"個人スコア賞": "#A8283A", "最高スコア賞": "#4261AA", "平均打点賞": "#4261AA", "4着回避率賞": "#16804A", "最多トップ賞": "#B7791F"}
NEWT = {"2019-20": "サクラナイツ", "2023-24": "BEAST X", "2025-26": "EARTH JETS"}
TROPHY = MT.TROPHY
RK = {1: "#D4A017", 2: "#8A9AA6", 3: "#B07A4A", 4: "#6B7A77"}


def logo(team, h):
    return f'<span class="mi" style="height:{h}px;width:{int(h * 1.25)}px">{MT.logo(MT.INFO[team][0], team)}</span>'


def tc(team):      # チームの色の字（暗めにして読みやすく）
    return f"color-mix(in srgb, {MT.TCOL[team][0]} 62%, #1F2A28)"


def row(s, last):
    se, n, fin, reg, note, aw = s
    win = fin[0]
    best = "".join(f'<span class="b4">{logo(t, 28)}<i style="background:{RK[k + 1]}">{k + 1}</i></span>' for k, t in enumerate(fin))
    aws = "".join(f'<span class="aw"><em style="color:{AWC[a]};border-color:{AWC[a]}">{a}</em><b>{p}</b><small style="color:{tc(t)}">{SHORT[t]}</small><u>{v}</u></span>' for a, p, t, v in aw)
    reg_t = "（レギュラー1位も）" if reg == win else ""
    return f"""<div class="rw">
  <div class="rail"><span class="node" style="border-color:{MT.TCOL[win][0]}"></span><b>{se}</b><small>{n}チーム</small>{f'<em class="nt">＋{NEWT[se]}</em>' if se in NEWT else ""}</div>
  <div class="cd" style="--w:{MT.TCOL[win][0]}">
    <div class="top">
      <span class="wl">{logo(win, 54)}</span>
      <div class="wt"><span class="wb">{TROPHY}優勝</span><b style="color:{tc(win)}">{win}</b><small>{note}{reg_t if not note else ""}</small></div>
      <div class="best"><span class="lb">ベスト4</span>{best}</div>
    </div>
    <div class="aws">{aws}</div>
  </div>
</div>"""


def html():
    cnt = {}
    for s in S: cnt[s[2][0]] = cnt.get(s[2][0], 0) + 1
    order = sorted(cnt, key=lambda t: (-cnt[t], [s[2][0] for s in S].index(t)))
    wins = "".join(f'<div class="wc">{logo(t, 40)}<div><b style="color:{tc(t)}">{SHORT[t]}</b><em>{"".join(TROPHY for _ in range(cnt[t]))}<i>{cnt[t]}回</i></em></div></div>' for t in order)
    best4 = {t: sum(1 for s in S if t in s[2]) for t, _ in MT.TEAMS}
    none = "".join(f'<div class="wc no">{logo(t, 40)}<div><b style="color:{tc(t)}">{SHORT[t]}</b><small>{MT.INFO[t][2][:4]}年から<br>ベスト4 {best4[t]}回</small></div></div>' for t, _ in sorted(MT.TEAMS, key=lambda x: MT.INFO[x[0]][2]) if t not in cnt)
    rows = "".join(row(s, k == len(S) - 1) for k, s in enumerate(S))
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
.main {{ display: grid; grid-template-columns: minmax(0, 1fr) 146px; gap: 10px; margin-top: 10px; }}
.mi {{ display: inline-flex; align-items: center; justify-content: center; flex: none; }} .mi img {{ max-height: 100%; max-width: 100%; display: block; }}
/* 年表 */
.start, .now {{ display: grid; grid-template-columns: 82px minmax(0, 1fr); align-items: center; }}
.start .rail, .now .rail {{ align-self: stretch; }}
.start b, .now b {{ font-size: 12px; font-weight: 900; color: #177083; }}
.rw {{ display: grid; grid-template-columns: 82px minmax(0, 1fr); }}
.rail {{ position: relative; display: flex; flex-direction: column; align-items: flex-start; justify-content: center; padding-left: 22px; }}
.rail::before {{ content: ""; position: absolute; left: 8px; top: 0; bottom: 0; width: 4px; background: #177083; border-radius: 2px; }}
.now .rail::before {{ background: repeating-linear-gradient(180deg, #177083 0 6px, transparent 6px 11px); bottom: 50%; }}
.start .rail::before {{ top: 50%; }}
.node {{ position: absolute; left: 1px; top: 50%; margin-top: -9px; width: 18px; height: 18px; border-radius: 50%; background: #fff; border: 5px solid #177083; }}
.rail b {{ font-size: 14.5px; font-weight: 900; letter-spacing: -.03em; line-height: 1.1; white-space: nowrap; }} .rail small {{ font-size: 10px; font-weight: 700; color: #5E6B69; }}
.rail em.nt {{ white-space: nowrap; font-style: normal; font-size: 8.5px; font-weight: 900; color: #177083; line-height: 1.2; margin-top: 1px; }}
.sdot {{ position: absolute; left: 3px; top: 50%; margin-top: -7px; width: 14px; height: 14px; border-radius: 50%; background: #177083; }}
.cd {{ background: #fff; border-radius: 10px; border-left: 7px solid var(--w); padding: 7px 10px 7px 10px; margin: 4px 0; box-shadow: 0 1px 2px rgba(0,0,0,.06); }}
.top {{ display: flex; align-items: center; gap: 8px; }}
.wl {{ flex: none; }}
.wt {{ flex: 1; min-width: 0; }}
.wb {{ display: inline-flex; align-items: center; gap: 2px; font-size: 10.5px; font-weight: 900; color: #8A6A00; background: #FFF1C2; border: 1.5px solid #D4A017; border-radius: 9px; padding: 0 7px 0 4px; }} .wb svg {{ width: 12px; height: 12px; }}
.wt b {{ display: block; font-size: 16.5px; font-weight: 900; line-height: 1.2; margin-top: 1px; white-space: nowrap; letter-spacing: -.02em; }}
.wt small {{ display: block; font-size: 10.5px; font-weight: 800; color: #C2410C; white-space: nowrap; min-height: 14px; }}
.best {{ flex: none; display: flex; align-items: flex-end; gap: 3px; }}
.best .lb {{ font-size: 9.5px; font-weight: 900; color: #5E6B69; writing-mode: vertical-rl; letter-spacing: .1em; margin-right: 2px; align-self: center; }}
.b4 {{ display: flex; flex-direction: column; align-items: center; gap: 2px; width: 38px; }}
.b4 i {{ font-style: normal; width: 17px; height: 17px; border-radius: 50%; color: #fff; font-size: 10.5px; font-weight: 900; display: flex; align-items: center; justify-content: center; }}
.aws {{ display: grid; grid-template-columns: minmax(0, .9fr) minmax(0, 1.1fr); gap: 3px 10px; margin-top: 6px; padding-top: 6px; border-top: 1.5px dashed #DCE7E4; }}
.aw {{ display: flex; align-items: baseline; gap: 5px; white-space: nowrap; min-width: 0; }}
.aw em {{ flex: none; font-style: normal; font-size: 9px; font-weight: 900; border: 1.5px solid; border-radius: 4px; padding: 0 4px; background: #fff; line-height: 1.5; }}
.aw b {{ font-size: 12.5px; font-weight: 900; }} .aw small {{ font-size: 9.5px; font-weight: 800; }} .aw u {{ text-decoration: none; margin-left: auto; font-size: 11.5px; font-weight: 900; color: #33403D; }}
/* 右の端 */
.side {{ display: flex; flex-direction: column; gap: 8px; }}
.box {{ background: #fff; border: 2px solid #177083; border-radius: 8px; padding: 7px 8px; }}
.box h3 {{ font-size: 12.5px; font-weight: 900; color: #177083; margin-bottom: 4px; line-height: 1.25; }}
.box.gr {{ border-color: #8A9A97; }} .box.gr h3 {{ color: #5E6B69; }}
.wc {{ display: flex; align-items: center; gap: 6px; padding: 5px 0; border-top: 1px solid #E3ECEA; }} .wc:first-of-type {{ border-top: 0; }}
.wc b {{ display: block; font-size: 12px; font-weight: 900; line-height: 1.2; white-space: nowrap; }}
.wc em {{ font-style: normal; display: flex; align-items: center; }} .wc em svg {{ width: 13px; height: 13px; }} .wc em i {{ font-style: normal; font-size: 11px; font-weight: 900; color: #8A6A00; margin-left: 2px; }}
.wc small {{ display: block; font-size: 9px; font-weight: 700; color: #6B7A77; line-height: 1.35; }}
.box p {{ font-size: 10px; font-weight: 700; color: #4F5C5A; line-height: 1.5; margin-top: 4px; }}
.leg {{ font-size: 10px; font-weight: 700; color: #4F5C5A; line-height: 1.6; }} .leg em {{ font-style: normal; font-weight: 900; }}
.tip {{ margin-top: 8px; border: 1.5px solid #E25A1C; border-radius: 6px; padding: 6px 10px; font-size: 11.5px; font-weight: 700; line-height: 1.6; background: #FFF5EF; }} .tip b {{ color: #E25A1C; }}
.src {{ font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 5px; line-height: 1.5; }}
footer {{ position: absolute; left: 22px; right: 22px; bottom: 9px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><span class="ml">{MT.logo("mleague", "M")}</span><h1>Mリーグ 歴代の優勝チームと個人賞<small>2018年の開幕から8シーズン。各シーズンのベスト4と個人賞の受賞者</small></h1>{logo_html()}</header>
<div class="main">
<div>
  <div class="start"><div class="rail" style="height:26px"><span class="sdot"></span></div><b>2018年10月 開幕（7チーム）</b></div>
  {rows}
  <div class="now"><div class="rail" style="height:34px"><span class="node" style="border-style:dashed"></span></div><b>2026-27 開催中（10チーム）　次の優勝は？</b></div>
</div>
<div class="side">
  <div class="box"><h3>チーム別の<br>優勝回数</h3>{wins}</div>
  <div class="box gr"><h3>まだ優勝なし</h3>{none}</div>
  <div class="box gr"><h3>見方</h3><div class="leg">左の線が年表。カードの左の色は優勝チーム。<br>ベスト4はファイナルの順位（小さいロゴと数字）。<br><em style="color:#A8283A">個人スコア賞</em>＝シーズンのポイント1位（MVP）</div></div>
</div>
</div>
<div class="tip">レギュラーシーズン1位からそのまま優勝したのは<b>2回だけ</b>（2023-24 Pirates・2025-26 風林火山）。ポイントを半分ずつ持ち越すしくみで、<b>レギュラー6位からの優勝</b>（2019-20 Pirates）も起きています。</div>
<div class="src">個人賞はレギュラーシーズンの成績（チームはその年の所属）。2018-19は最高スコア賞の代わりに平均打点賞。最多トップ賞は2025-26から。2018-19はセミファイナルなし。数字はMリーグ公式の発表をもとに作成。</div>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>くわしくは「Mリーグの歴史」</span></footer>
<script>      // 入らない字は、入るまで小さくする（長いチーム名・選手名）
document.fonts.ready.then(() => {{ for (const e of document.querySelectorAll('.wt b, .aw, .wc b, .wc small')) {{ let f = parseFloat(getComputedStyle(e).fontSize); while (e.scrollWidth > e.clientWidth + 1 && f > 8) {{ f -= .5; e.style.fontSize = f + 'px'; for (const c of e.querySelectorAll('b, small, u, em')) c.style.fontSize = (parseFloat(getComputedStyle(c).fontSize) * .97) + 'px'; }} }} document.body.dataset.fit = 1; }});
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
        over = pg.evaluate("[...document.querySelectorAll('.wt b, .aw, .wc b, .wc small, .rail b, header h1')].filter(e => e.scrollWidth > e.clientWidth + 1 || e.getBoundingClientRect().right > (e.closest('.cd, .box, header, .rw') || document.body).getBoundingClientRect().right - 2).map(e => e.textContent.slice(0, 20))")
        pg.set_viewport_size({"width": 794, "height": h}); print("高さ", h, "はみ出し", over)
        pg.screenshot(path=os.path.join(OUT, "mleague-history.png"), full_page=True); b.close()
    os.remove(hp)
    assert not over, over


if __name__ == "__main__":
    render()

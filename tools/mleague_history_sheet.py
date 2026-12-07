# -*- coding: utf-8 -*-
"""Mリーグ 歴代の優勝チームとMVP（2018-19〜2025-26）の1枚（Xの投稿用。2026-12-07 ユーザーの依頼）。
見た目は「全10チーム40人の1枚」（tools/mleague_teams_sheet.py）と同じ: 薄い緑の地・緑の見出しの左にMリーグのロゴ・右にまじゃすこのロゴ・チームのロゴとチームカラー。
数字は記事 blog-mleague-history と同じ（Mリーグ公式の発表と、各シーズンの記録をまとめた公開情報）。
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
# (シーズン, チーム数, 1チームの試合数, 優勝, レギュラーシーズン1位, ファイナル2〜4位, MVP（選手, その年のチーム）, 1試合最高（選手, チーム, 点）, ひとこと)
S = [
    ("2018-19", 7, 80, "赤坂ドリブンズ", "EX風林火山", ["EX風林火山", "渋谷ABEMAS", "KONAMI麻雀格闘倶楽部"], ("多井隆晴", "渋谷ABEMAS"), ("佐々木寿人", "KONAMI麻雀格闘倶楽部", "81,700"), "開幕。1チーム3人"),
    ("2019-20", 8, 90, "U-NEXT Pirates", "セガサミーフェニックス", ["セガサミーフェニックス", "渋谷ABEMAS", "KADOKAWAサクラナイツ"], ("魚谷侑未", "セガサミーフェニックス"), ("魚谷侑未", "セガサミーフェニックス", "94,400"), "レギュラー6位からの優勝"),
    ("2020-21", 8, 90, "EX風林火山", "渋谷ABEMAS", ["KADOKAWAサクラナイツ", "渋谷ABEMAS", "赤坂ドリブンズ"], ("佐々木寿人", "KONAMI麻雀格闘倶楽部"), ("佐々木寿人", "KONAMI麻雀格闘倶楽部", "94,000"), ""),
    ("2021-22", 8, 90, "KADOKAWAサクラナイツ", "U-NEXT Pirates", ["セガサミーフェニックス", "渋谷ABEMAS", "KONAMI麻雀格闘倶楽部"], ("瑞原明奈", "U-NEXT Pirates"), ("伊達朱里紗", "KONAMI麻雀格闘倶楽部", "105,500"), ""),
    ("2022-23", 8, 94, "渋谷ABEMAS", "KONAMI麻雀格闘倶楽部", ["KONAMI麻雀格闘倶楽部", "TEAM RAIDEN / 雷電", "EX風林火山"], ("伊達朱里紗", "KONAMI麻雀格闘倶楽部"), ("黒沢咲", "TEAM RAIDEN / 雷電", "112,700"), "1チーム4人に"),
    ("2023-24", 9, 96, "U-NEXT Pirates", "U-NEXT Pirates", ["赤坂ドリブンズ", "KADOKAWAサクラナイツ", "EX風林火山"], ("鈴木優", "U-NEXT Pirates"), ("鈴木たろう", "赤坂ドリブンズ", "112,800"), "全部1位の完全優勝"),
    ("2024-25", 9, 96, "セガサミーフェニックス", "赤坂ドリブンズ", ["U-NEXT Pirates", "赤坂ドリブンズ", "TEAM RAIDEN / 雷電"], ("醍醐大", "セガサミーフェニックス"), ("鈴木大介", "BEAST X", "91,300"), ""),
    ("2025-26", 10, 120, "EX風林火山", "EX風林火山", ["KONAMI麻雀格闘倶楽部", "TEAM RAIDEN / 雷電", "BEAST X"], ("下石戟", "BEAST X"), ("内川幸太郎", "EX風林火山", "104,700"), "レギュラー1位からの優勝"),
]
TROPHY = MT.TROPHY; MEDAL = MT.MEDAL


def chip(team, big=False):
    c1, c2 = MT.TCOL[team]
    return f'<span class="ch{" big" * big}" style="--t1:{c1};--t2:{c2}">{SHORT[team]}</span>'


def mini(team, h=30):
    key = MT.INFO[team][0]
    return f'<span class="mi" style="height:{h}px">{MT.logo(key, team)}</span>'


def row(s):
    se, n, g, win, reg, fin, mvp, hi, note = s
    c1, c2 = MT.TCOL[win]
    fins = "".join(f'<span class="fr"><b>{k + 2}位</b>{chip(t)}</span>' for k, t in enumerate(fin))
    same = '<em class="same">そのまま優勝</em>' if reg == win else ""
    return f"""<div class="rw" style="--t1:{c1};--t2:{c2};--tg:{MT.TGRAD.get(win, c1)}">
  <div class="se"><b>{se}</b><small>{n}チーム・{g}試合</small></div>
  <div class="wn"><span class="lg">{MT.logo(MT.INFO[win][0], win)}</span><span class="wt"><i>{TROPHY}優勝</i><b>{win}</b>{f'<small>{note}</small>' if note else ""}</span></div>
  <div class="ot">
    <div class="ln"><span class="lb">ファイナル</span>{fins}</div>
    <div class="ln"><span class="lb">レギュラー1位</span>{chip(reg)}{same}</div>
    <div class="ln pp"><span class="lb mv">{MEDAL}MVP</span><b>{mvp[0]}</b>{chip(mvp[1])}</div>
    <div class="ln pp"><span class="lb hs">1試合最高</span><b>{hi[0]}</b>{chip(hi[1])}<em class="pt">{hi[2]}点</em></div>
  </div>
</div>"""


def html():
    cnt = {}
    for s in S: cnt[s[3]] = cnt.get(s[3], 0) + 1
    order = sorted(cnt, key=lambda t: (-cnt[t], [s[3] for s in S].index(t)))
    wins = "".join(f'<span class="wc" style="--t1:{MT.TCOL[t][0]}">{mini(t, 40)}<b>{SHORT[t]}</b><em>{"".join(TROPHY for _ in range(cnt[t]))}<i>{cnt[t]}回</i></em></span>' for t in order)
    none = "・".join(SHORT[t] for t, _ in MT.TEAMS if t not in cnt)
    rows = "".join(row(s) for s in S)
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
.sum {{ display: flex; align-items: center; gap: 8px; background: #fff; border: 2px solid #177083; border-radius: 8px; padding: 8px 10px; margin: 8px 0; }}
.sum > b {{ flex: none; font-size: 13px; font-weight: 900; color: #177083; line-height: 1.25; margin-right: 2px; }}
.wcs {{ flex: 1; display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 6px; }}
.wc {{ display: flex; flex-direction: column; align-items: center; gap: 1px; border-left: 1.5px solid #DCE7E4; padding-left: 4px; }} .wc:first-child {{ border-left: 0; }}
.wc b {{ font-size: 11.5px; font-weight: 900; color: color-mix(in srgb, var(--t1) 55%, #1F2A28); white-space: nowrap; }}
.wc em {{ font-style: normal; display: flex; align-items: center; gap: 1px; }} .wc em svg {{ width: 15px; height: 15px; }} .wc em i {{ font-style: normal; font-size: 11px; font-weight: 900; color: #8A6A00; margin-left: 3px; }}
.mi {{ display: flex; align-items: center; justify-content: center; }} .mi img {{ max-height: 100%; max-width: 64px; display: block; }}
.none {{ font-size: 10.5px; font-weight: 700; color: #5E6B69; margin: -2px 0 8px 4px; }} .none b {{ color: #33403D; }}
.rw {{ display: grid; grid-template-columns: 82px 262px minmax(0, 1fr); gap: 8px; align-items: center; border-radius: 10px; padding: 8px 10px; margin-bottom: 7px;
       border: 5px solid transparent; background: linear-gradient(135deg, color-mix(in srgb, var(--tg) 14%, #fff) 0%, #fff 50%) padding-box, repeating-linear-gradient(135deg, var(--t1) 0 12px, var(--t2) 12px 24px) border-box; }}
.se b {{ display: block; font-size: 19px; font-weight: 900; letter-spacing: -.02em; }} .se small {{ display: block; font-size: 10px; font-weight: 700; color: #5E6B69; margin-top: 1px; white-space: nowrap; }}
.wn {{ display: flex; align-items: center; gap: 8px; min-width: 0; }}
.wn .lg {{ flex: none; width: 64px; height: 64px; display: flex; align-items: center; justify-content: center; }} .wn .lg img {{ max-width: 64px; max-height: 64px; display: block; }}
.wt {{ min-width: 0; }} .wt i {{ font-style: normal; display: inline-flex; align-items: center; gap: 2px; font-size: 10.5px; font-weight: 900; color: #8A6A00; background: #FFF1C2; border: 1.5px solid #D4A017; border-radius: 9px; padding: 0 7px 0 4px; }} .wt i svg {{ width: 12px; height: 12px; }}
.wt b {{ display: block; font-size: 15px; font-weight: 900; color: color-mix(in srgb, var(--t1) 55%, #1F2A28); line-height: 1.2; margin-top: 2px; white-space: nowrap; letter-spacing: -.02em; }}
.wt small {{ display: block; font-size: 10.5px; font-weight: 800; color: #C2410C; margin-top: 1px; white-space: nowrap; }}
.ot {{ min-width: 0; display: flex; flex-direction: column; gap: 3px; }}
.ln {{ display: flex; align-items: center; gap: 4px; font-size: 11.5px; font-weight: 800; white-space: nowrap; }}
.lb {{ flex: none; font-size: 9.5px; font-weight: 900; color: #fff; background: #8A9A97; border-radius: 4px; padding: 1px 5px; display: inline-flex; align-items: center; gap: 2px; }}
.lb.mv {{ background: #A8283A; }} .lb.mv svg {{ width: 11px; height: 11px; }} .lb.hs {{ background: #4261AA; }}
.fr {{ display: inline-flex; align-items: center; gap: 2px; }} .fr b {{ font-size: 10px; font-weight: 900; color: #5E6B69; }}
.ch {{ display: inline-block; font-size: 10.5px; font-weight: 900; color: #fff; background: var(--t1); border-radius: 4px; padding: 0 5px; line-height: 1.6; box-shadow: inset 0 -2px 0 var(--t2); }}
.ln.pp b {{ font-size: 12.5px; font-weight: 900; }}
em.pt {{ font-style: normal; font-size: 12px; font-weight: 900; color: #1A237E; }}
em.same {{ font-style: normal; font-size: 10px; font-weight: 900; color: #C2410C; }}
.tip {{ margin-top: 6px; border: 1.5px solid #E25A1C; border-radius: 6px; padding: 6px 10px; font-size: 11.5px; font-weight: 700; line-height: 1.6; background: #FFF5EF; }} .tip b {{ color: #E25A1C; }}
.src {{ font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 5px; line-height: 1.5; }}
footer {{ position: absolute; left: 22px; right: 22px; bottom: 9px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><span class="ml">{MT.logo("mleague", "M")}</span><h1>Mリーグ 歴代の優勝チームとMVP<small>2018-19〜2025-26の8シーズン。ファイナルの順位・MVP・1試合の最高スコアも</small></h1>{logo_html()}</header>
<div class="sum"><b>チーム別の<br>優勝回数</b><div class="wcs">{wins}</div></div>
<div class="none"><b>まだ優勝なし：</b>{none}</div>
{rows}
<div class="tip">レギュラーシーズン1位からそのまま優勝したのは<b>2回だけ</b>（2023-24 Pirates・2025-26 風林火山）。ポイントを半分ずつ持ち越すしくみで、<b>レギュラー6位からの優勝</b>（2019-20 Pirates）も起きています。</div>
<div class="src">MVPはレギュラーシーズンの個人成績1位。1試合最高はレギュラーシーズンの記録（チームはその年の所属）。2018-19はセミファイナルなし。数字はMリーグ公式の発表をもとに作成。2026-27シーズンは開催中。</div>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>くわしくは「Mリーグの歴史」</span></footer>
</body></html>"""


def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(html())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(1200)
        h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
        over = pg.evaluate("[...document.querySelectorAll('.rw .ln, .wt b, .wc b, .se small, header h1')].filter(e => e.scrollWidth > e.clientWidth + 1 || e.getBoundingClientRect().right > e.closest('.rw, .sum, header').getBoundingClientRect().right - 3).map(e => e.textContent.slice(0, 20))")
        pg.set_viewport_size({"width": 794, "height": h}); print("高さ", h, "はみ出し", over)
        pg.screenshot(path=os.path.join(OUT, "mleague-history.png"), full_page=True); b.close()
    os.remove(hp)
    assert not over, over


if __name__ == "__main__":
    render()

# -*- coding: utf-8 -*-
"""Mリーガーの誕生日カレンダー（Xの投稿用の1枚。2026-12-11 ユーザーの依頼）。
今季（2026-27）の選手40人を月ごとに並べる。誕生日は tools/mleague_teams_sheet.py の BIRTH（Wikipedia の各選手の記事で確認）。
黒沢咲は生年月日を公表していないので「非公表」として載せる。年齢は誕生日を迎えたときの年齢（その年の誕生日で何歳になるか）。
出力: まじゃすこ素材/x/mleague-birthday/mleague-birthday.png
実行: python tools/mleague_birthday_sheet.py
"""
import io, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402
from bust import img_tag  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-birthday")
YEAR = 2027          # 何歳になるかを数える年（1〜12月の並びで、投稿の時期から見た次の誕生日）
TODAY = (12, 11)
SHORT = {"EARTH JETS": "JETS", "赤坂ドリブンズ": "ドリブンズ", "EX風林火山": "風林火山", "KADOKAWAサクラナイツ": "サクラナイツ", "KONAMI麻雀格闘倶楽部": "KONAMI",
         "渋谷ABEMAS": "ABEMAS", "セガサミーフェニックス": "フェニックス", "TEAM RAIDEN / 雷電": "雷電", "BEAST X": "BEAST X", "U-NEXT Pirates": "Pirates"}
SEASON = ["", "冬", "冬", "春", "春", "春", "夏", "夏", "夏", "秋", "秋", "秋", "冬"]


def team_of(n):
    for t, ps in MT.TEAMS:
        if any(p == n for p, _ in ps): return t
    return ""


def html():
    ppl = []
    for t, ps in MT.TEAMS:
        for n, _ in ps:
            b = MT.BIRTH.get(n)
            if b: y, m, d = map(int, b.split("-")); ppl.append((m, d, n, t, y))
            elif n == "黒沢咲": ppl.append((10, 6, n, t, None))      # 誕生日は公表・生まれ年は非公表
    by = {m: sorted([p for p in ppl if p[0] == m], key=lambda p: p[1]) for m in range(1, 13)}
    # 12月の残りは今年、1月からは来年の年齢
    def age(m, d, y): return "" if y is None else YEAR - y
    cnt = Counter(p[0] for p in ppl); top_m = max(cnt, key=cnt.get)
    same = Counter((p[0], p[1]) for p in ppl); twins = [(m, d) for (m, d), c in same.items() if c > 1]
    def cell(m):
        rows = ""
        for mm, d, n, t, y in by[m]:
            c1 = MT.TCOL[t][0]; soon = ' class="soon"' if (m, d) >= TODAY and m == 12 else ""; fg = "#1F1F1F" if t == "TEAM RAIDEN / 雷電" else "#fff"
            rows += f'<li{soon} style="--c:{c1};--f:{fg}">{img_tag(n)}<i>{d}<small>日</small></i><b>{n}<span>{SHORT[t]}</span></b><em>{age(m, d, y)}</em></li>'
        if m == 1: pass
        hot = ' hot' if m == top_m else ''
        return f'<div class="mo{hot} s{SEASON[m]}"><h3>{m}<small>月</small><span>{len(by[m])}人</span></h3><ul>{rows or "<li class=none>誕生日の選手なし</li>"}</ul></div>'
    months = "".join(cell(m) for m in range(1, 13))
    yp = [p for p in ppl if p[4]]; oldest = min(yp, key=lambda p: (p[4], p[0], p[1])); youngest = max(yp, key=lambda p: (p[4], p[0], p[1]))
    tw = "・".join(f"{m}月{d}日（{'と'.join(p[2] for p in ppl if (p[0], p[1]) == (m, d))}）" for m, d in twins)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=swap" rel="stylesheet"><style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 28px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 9px 12px; }}
header h1 {{ flex: 1; font-size: 26px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.lead {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-top: 7px; }}
.lead div {{ background: #fff; border-radius: 10px; padding: 6px 10px; }} .lead b {{ display: block; font-size: 11px; font-weight: 900; color: #177083; }} .lead p {{ font-size: 12.5px; font-weight: 900; line-height: 1.45; }} .lead small {{ font-size: 10px; color: #6B7A77; font-weight: 700; }}
.cal {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 6px; margin-top: 7px; }}
.mo {{ background: #fff; border-radius: 10px; overflow: hidden; border: 3px solid var(--sc); }}
.s冬 {{ --sc: #4F8FD6; }} .s春 {{ --sc: #E58FAA; }} .s夏 {{ --sc: #2FA05A; }} .s秋 {{ --sc: #E07A1F; }}
.mo.hot {{ background: #FFF9E6; }}
h3 {{ display: flex; align-items: baseline; gap: 2px; font-size: 22px; font-weight: 900; color: #fff; background: var(--sc); line-height: 1.1; padding: 3px 8px 4px; }} h3 small {{ font-size: 12px; }} h3 span {{ margin-left: auto; font-size: 11px; color: #fff; opacity: .9; }}
ul {{ padding: 2px 6px 5px; }}
ul {{ list-style: none; }}
li {{ display: grid; grid-template-columns: 38px 30px minmax(0, 1fr) 24px; align-items: center; gap: 3px; padding: 2px 0; border-top: 1px dashed #E3ECEA; }} li:first-child {{ border-top: 0; }}
li .bu {{ width: 38px; height: 38px; border-radius: 8px; background: color-mix(in srgb, var(--c) 25%, #fff); border: 2px solid var(--c); object-fit: contain; object-position: bottom; }}
li i {{ font-style: normal; font-size: 14px; font-weight: 900; color: #33403D; text-align: right; white-space: nowrap; }} li i small {{ font-size: 8px; }}
li b {{ font-size: 12px; font-weight: 900; white-space: nowrap; line-height: 1.15; }} li b span {{ display: table; margin-top: 1px; }}
li span {{ font-size: 8.5px; font-weight: 900; color: var(--f); background: var(--c); border-radius: 4px; padding: 0 4px; white-space: nowrap; }}
li em {{ font-style: normal; font-size: 10px; font-weight: 800; color: #6B7A77; text-align: right; }} li em:not(:empty)::after {{ content: "歳"; font-size: 8px; }}
li.soon b {{ color: #C92F42; }} li.none {{ display: block; font-size: 11px; color: #9AA8A4; font-weight: 700; }}
.note {{ background: #fff; border-radius: 10px; padding: 6px 11px; margin-top: 7px; font-size: 11px; font-weight: 700; line-height: 1.6; color: #33403D; }} .note b {{ color: #177083; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 8px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><h1>Mリーガー誕生日カレンダー<small>2026-27シーズンの選手　年齢は2027年の誕生日で何歳になるか</small></h1>{logo_html()}</header>
<div class="lead"><div><b>いちばん多い月</b><p>{top_m}月に{cnt[top_m]}人</p></div>
<div><b>同じ誕生日</b><p>{tw or "なし"}</p></div>
<div><b>最年長と最年少</b><p>{oldest[2]}（{oldest[4]}年生まれ）<br><small>最年少は</small> {youngest[2]}（{youngest[4]}年生まれ）</p></div></div>
<div class="cal">{months}</div>
<p class="note">誕生日は各選手の公表しているプロフィール（Wikipedia の各選手の記事で確認）。<b>黒沢咲</b>（雷電）は生まれた年を公表していないので年齢なし。チームの札は今季の所属。</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>2026年12月11日時点</span></footer>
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
        over = pg.evaluate("[...document.querySelectorAll('li, .lead p')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleague-birthday.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over)
    os.remove(hp)


if __name__ == "__main__":
    render()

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
YEAR = 2026          # 「2026年のカレンダー」: 2026年の誕生日で何歳になったか（2026-12-11 ユーザーの指定）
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
    ICON = {"冬": '<svg viewBox="0 0 24 24"><g stroke="currentColor" stroke-width="2.2" stroke-linecap="round" fill="none"><path d="M12 2v20M3.3 7l17.4 10M3.3 17l17.4-10M9 3.5l3 2.5 3-2.5M9 20.5l3-2.5 3 2.5"/></g></svg>',
            "春": '<svg viewBox="0 0 24 24"><g fill="currentColor">' + "".join(f'<ellipse cx="12" cy="6.2" rx="3.4" ry="5" transform="rotate({a} 12 12)"/>' for a in (0, 72, 144, 216, 288)) + '</g><circle cx="12" cy="12" r="2.4" fill="#FFF3C4"/></svg>',
            "夏": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="5" fill="currentColor"/><g stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3M4.6 4.6l2.1 2.1M17.3 17.3l2.1 2.1M4.6 19.4l2.1-2.1M17.3 6.7l2.1-2.1"/></g></svg>',
            "秋": '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2l2 4.5 4.5-1-1.5 4.5L21 12l-4 1.5 1 4.5-4.5-1.5L12 21l-1.5-4.5L6 18l1-4.5L3 12l4-2-1.5-4.5L10 6.5z"/><path d="M12 21v2" stroke="currentColor" stroke-width="2"/></svg>'}
    EN = ["", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    def cell(m):
        rows = ""
        for mm, d, n, t, y in by[m]:
            c1 = MT.TCOL[t][0]; fg = "#1F1F1F" if t == "TEAM RAIDEN / 雷電" else "#fff"
            a = age(m, d, y)
            rows += (f'<li style="--c:{c1};--f:{fg}"><span class="cd"><u>{m}月</u><i>{d}</i></span>{img_tag(n)}'
                     f'<b{" class=ln" if len(n) >= 5 else ""}>{n}<span>{SHORT[t]}</span></b>{f"<em>{a}<small>歳に</small></em>" if a != "" else "<em class=na>年齢<br>非公表</em>"}</li>')
        body = f"<ul>{rows}</ul>" if rows else f'<div class="none">{ICON[SEASON[m]]}<p>この月生まれの<br>選手はいない</p></div>'
        return (f'<div class="mo s{SEASON[m]}"><span class="wm">{m}</span><h3><b>{m}</b><small>月</small><em>{EN[m]}</em><span class="ic">{ICON[SEASON[m]]}</span><span class="n">{len(by[m])}人</span></h3>{body}</div>')
    months = "".join(cell(m) for m in range(1, 13))
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&family=Montserrat:wght@800;900&display=swap" rel="stylesheet"><style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 28px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 9px 12px; }}
header h1 {{ flex: 1; font-size: 26px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.cal {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 7px; margin-top: 8px; }}
.s冬 {{ --sc: #4F8FD6; --sl: #E7F0FB; }} .s春 {{ --sc: #E2779D; --sl: #FCEAF1; }} .s夏 {{ --sc: #2FA05A; --sl: #E4F5EA; }} .s秋 {{ --sc: #E07A1F; --sl: #FDEEDF; }}
.mo {{ position: relative; border-radius: 12px; overflow: hidden; border: 3px solid var(--sc);
  background: repeating-linear-gradient(135deg, var(--sl) 0 8px, color-mix(in srgb, var(--sl) 55%, #fff) 8px 16px); }}
.wm {{ position: absolute; right: -6px; bottom: -26px; font-family: 'Montserrat', sans-serif; font-size: 120px; font-weight: 900; line-height: 1; color: var(--sc); opacity: .10; pointer-events: none; }}
h3 {{ position: relative; display: flex; align-items: baseline; gap: 2px; color: #fff; background: var(--sc); padding: 2px 8px 3px; }}
h3 b {{ font-family: 'Montserrat', sans-serif; font-size: 26px; font-weight: 900; line-height: 1.05; }} h3 small {{ font-size: 12px; font-weight: 900; }}
h3 em {{ font-style: normal; font-family: 'Montserrat', sans-serif; font-size: 10px; font-weight: 800; letter-spacing: .12em; opacity: .8; margin-left: 4px; }}
h3 .ic {{ width: 18px; height: 18px; margin-left: auto; align-self: center; color: #fff; opacity: .9; }} h3 .ic svg {{ width: 18px; height: 18px; display: block; }}
h3 .n {{ font-size: 11px; font-weight: 900; background: #fff; color: var(--sc); border-radius: 9px; padding: 0 7px; margin-left: 5px; align-self: center; }}
ul {{ list-style: none; position: relative; padding: 5px 5px 6px; display: flex; flex-direction: column; gap: 4px; }}
li {{ display: grid; grid-template-columns: 30px 38px minmax(0, 1fr) auto; align-items: center; gap: 4px; background: #fff; border-radius: 9px; padding: 3px 6px 3px 4px; box-shadow: 0 1px 2px rgba(0,0,0,.08); }}
.cd {{ display: flex; flex-direction: column; border-radius: 5px; overflow: hidden; border: 1.5px solid var(--sc); background: #fff; text-align: center; }}
.cd u {{ text-decoration: none; font-size: 7.5px; font-weight: 900; color: #fff; background: var(--sc); line-height: 1.5; }}
.cd i {{ font-style: normal; font-family: 'Montserrat', sans-serif; font-size: 15px; font-weight: 900; line-height: 1.15; color: #1F2A28; }}
li .bu {{ width: 38px; height: 38px; border-radius: 9px; background: radial-gradient(circle at 50% 35%, #fff 0, color-mix(in srgb, var(--c) 30%, #fff) 75%); border: 2px solid var(--c); object-fit: contain; object-position: bottom; }}
li b {{ font-size: 12px; font-weight: 900; white-space: nowrap; line-height: 1.15; min-width: 0; overflow: hidden; }}
li b.ln {{ font-size: 10.5px; letter-spacing: -.03em; }} li b span {{ display: table; margin-top: 3px; font-size: 8px; font-weight: 900; line-height: 1.25; color: var(--f); background: var(--c); border-radius: 4px; padding: 1.5px 5px; }}      /* 字が枠のぎりぎりにならないよう上下に余白（2026-12-11） */
li em {{ font-style: normal; font-family: 'Montserrat', sans-serif; font-size: 15px; font-weight: 900; color: var(--sc); line-height: 1; text-align: center; }}
li em small {{ display: block; font-family: 'Noto Sans JP', sans-serif; font-size: 7.5px; color: #8A9A97; font-weight: 800; margin-top: 1px; }}
li em.na {{ font-family: 'Noto Sans JP', sans-serif; font-size: 8px; color: #8A9A97; line-height: 1.2; }}
.none {{ position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; padding: 26px 8px; color: var(--sc); }}
.none svg {{ width: 46px; height: 46px; opacity: .55; }} .none p {{ font-size: 11px; font-weight: 900; text-align: center; line-height: 1.5; color: color-mix(in srgb, var(--sc) 70%, #33403D); }}
.note {{ background: #fff; border-radius: 10px; padding: 6px 11px; margin-top: 7px; font-size: 11px; font-weight: 700; line-height: 1.6; color: #33403D; }} .note b {{ color: #177083; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 8px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><h1>2026年 Mリーガー誕生日カレンダー<small>2026-27シーズンの選手　2026年の誕生日でみんな何歳になった？</small></h1>{logo_html()}</header>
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
        from catchy import CENTER_JS; print("文字の上下のずれ", pg.evaluate(CENTER_JS))
        from catchy import OVERLAP_JS; print("札と文字の重なり", pg.evaluate(OVERLAP_JS))
        over = pg.evaluate("[...document.querySelectorAll('li b')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleague-birthday.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over)
    os.remove(hp)


if __name__ == "__main__":
    render()

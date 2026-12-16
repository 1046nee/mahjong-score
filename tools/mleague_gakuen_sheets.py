# -*- coding: utf-8 -*-
"""空想の「Mリーグ学園」（Xの投稿用。2026-12-16 ユーザーの依頼）。
2026-27シーズンの選手の生年月日から、学年（4月2日〜翌4月1日生まれが同じ学年）を出して、
  gakuen  … 最年少（阿久津翔太）が生まれた日、ほかのMリーガーは何年生だった？ を学校の形で（保育園〜大学・先生・校長）
  class   … Mリーグ学園のクラス名簿（同じ学年＝同級生ごと）
みんなが浪人・留年せずに進み、23歳の学年より上は大学院（修士・博士）に進んだとした「空想」。実際の歩み（その日すでにプロ棋士・俳優など）は「実は」で少し添える。
生年月日は mleague_teams_sheet.BIRTH（Wikipedia の各選手の記事）。黒沢咲は生年月日を公表していないので「年齢ひみつの転校生」。
出力: まじゃすこ素材/x/mleague-gakuen/mleague-gakuen.png・mleague-class.png
実行: python tools/mleague_gakuen_sheets.py
"""
import datetime as dt, io, os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mleague_teams_sheet as MT  # noqa: E402
from mleague_career_sheets import page, face, npill, OUT as _O  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-gakuen")
NOW = {p for t, ps in MT.TEAMS for p, _ in ps}
B = {n: dt.date.fromisoformat(v) for n, v in MT.BIRTH.items() if n in NOW}
YOUNG = max(B, key=B.get); DAY = B[YOUNG]
SECRET = sorted(NOW - set(B))      # 生年月日を公表していない人
def entry(b): return b.year + 7 if (b.month, b.day) >= (4, 2) else b.year + 6      # 小学校に入る年
def fy(b): return entry(b) - 7                                                       # 何年度生まれ（4月2日〜翌4月1日）
def grade(n):
    s = DAY.year if (DAY.month, DAY.day) >= (4, 1) else DAY.year - 1
    return s - entry(B[n]) + 1
# 実際は（その日の本当の姿。Wikipedia の各選手の記事。2026-12-16 に確認）
REAL = {"鈴木大介": "実は1994年から将棋のプロ棋士。この年、早指し新鋭戦で優勝", "萩原聖人": "実は1987年デビューの俳優。金八先生にも生徒役で出ていた",
        "瀬戸熊直樹": "実は大学生。鳶のアルバイトをしながら麻雀", "多井隆晴": "この前年（1995年）にプロ入り"}


def gakuen():
    G = defaultdict(list)
    for n in sorted(B, key=B.get): G[grade(n)].append(n)
    def ppl(ns, big=False):
        return "".join(f'<div class="pp{" bg" if big else ""}">{face(n, "bu bu3 f")}{npill(n)}{f"<small>{REAL[n]}</small>" if n in REAL else ""}</div>' for n in ns)
    def cell(lab, sub, ns, cls=""):
        return f'<div class="gc{cls}"><span class="gl"><b>{lab}</b><em>{sub}</em></span><div class="pps">{ppl(ns, cls == " st")}</div></div>'
    secs = []
    # 23歳の学年より上は、先生ではなく大学院（修士2年・博士3年。2026-12-16 ユーザーの指定）
    GR = {17: "修士1年", 18: "修士2年", 19: "博士1年", 20: "博士2年", 21: "博士3年"}
    cells = "".join(cell(GR.get(g, "博士課程"), "", G[g], " st") for g in sorted([g for g in G if g >= 17], reverse=True))
    secs.append(("大学院", "#7B4BA8", cells, "w2"))
    for name, lo, hi, col, span in (("大学", 13, 16, "#4261AA", ""), ("高校", 10, 12, "#177083", ""), ("中学校", 7, 9, "#16804A", ""), ("小学校", 1, 6, "#E75620", "w2")):
        cells = "".join(cell(f"{g - lo + 1}年生", "", G[g]) for g in range(hi, lo - 1, -1) if g in G)
        if cells: secs.append((name, col, cells, span))
    cells = "".join(cell(lab, "", G[g]) for g, lab in ((0, "年長"), (-1, "年中"), (-2, "年少")) if g in G)
    for g in sorted([g for g in G if g < -2], reverse=True):
        a = (DAY - B[G[g][0]]).days // 365
        cells += cell("生まれた日！" if G[g][0] == YOUNG else f"{a}歳", "", G[g], " born" if G[g][0] == YOUNG else "")
    secs.append(("保育園", "#D4A017", cells, "w2"))
    sec = "".join(f'<div class="pp">{face(n, "bu bu3 f")}{npill(n)}</div>' for n in SECRET)
    for k_, x in enumerate(secs):      # 年齢ひみつの転校生は、高校の空いた所に（生年月日を公表していない）
        if x[0] == "高校": secs[k_] = (x[0], x[1], x[2] + cell("転校生", "年齢ひみつ", SECRET, " tk"), x[3])
        if x[0] == "中学校": secs[k_] = (x[0], x[1], x[2], "w2")
    html = '<div class="secs">' + "".join(f'<div class="sc cy {span}" style="--c:{col}"><div class="hd"><span>{name}</span></div><span class="wmt">{name[0]}</span><div class="gcs">{cells}</div></div>' for name, col, cells, span in secs) + "</div>"
    css = """
.day { margin-top: 8px; display: flex; align-items: center; gap: 10px; background: #fff; border: 3px solid #E75620; border-radius: 12px; padding: 6px 10px; }
.day .f { width: 62px; height: 62px; --c: #E75620; } .day b { font-size: 21px; font-weight: 900; } .day b .num { color: #E75620; } .day p { font-size: 12px; font-weight: 700; color: #4A5956; margin-top: 2px; }
.secs { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; margin-top: 7px; } .sc.w2 { grid-column: span 2; }
.sc .hd { font-size: 16px; gap: 8px; } .sc .hd em { font-style: normal; font-size: 10.5px; opacity: .85; margin-left: auto; }
.sc .wmt { font-size: 100px; font-family: 'Noto Sans JP'; bottom: -20px; }
.gcs { position: relative; display: flex; flex-wrap: wrap; gap: 5px; padding: 6px; }
.gc { background: #fff; border-radius: 9px; padding: 4px 5px 5px; box-shadow: 0 1px 2px rgba(0,0,0,.1); flex: 1 1 auto; }
.gc.born { background: #FFF4D6; border: 2px solid #E75620; } .gc.tk { background: #F1F4F3; border: 2px dashed #8A9A97; }
.gl { display: flex; align-items: baseline; gap: 5px; padding: 0 2px 2px; } .gl b { font-size: 14px; font-weight: 900; color: var(--c); } .gl em { font-style: normal; font-size: 10px; font-weight: 800; color: #5C6B68; }
.pps { display: flex; flex-wrap: wrap; gap: 3px; }
.pp { display: flex; flex-direction: column; align-items: center; width: 64px; } .pp .f { width: 44px; height: 44px; --c: var(--c); } .pp .pill { font-size: 9.5px; padding: 0 4px 1px; margin-top: 2px; max-width: 70px; overflow: hidden; }
.pp.bg { width: 140px; } .pp small { display: block; font-size: 8.5px; font-weight: 700; color: #5C6B68; line-height: 1.3; text-align: center; margin-top: 2px; }
"""
    head = (f'<div class="day">{face(YOUNG, "bu bu3 f")}<div><b><span class="num">{DAY.year}</span>年<span class="num">{DAY.month}</span>月<span class="num">{DAY.day}</span>日、'
            f'{YOUNG}が生まれた日</b><p>今季いちばん若いMリーガー。この日、ほかの{len(B) - 1}人は何年生だった？</p></div></div>')
    return page("空想「Mリーグ学園」 最年少が生まれた日、みんなは何年生？", "みんなが浪人・留年せずに進んだとしたら。いちばん上の瀬戸熊直樹は大学院の博士課程", head + html, css,
                "学年は生年月日から出した（4月2日〜翌4月1日生まれが同じ学年）。浪人・留年・就職の時期は考えない空想。「実は」は本当のその日の姿（Wikipedia の各選手の記事。2026-12-16 に確認）。黒沢咲は生年月日を公表していない。")


def klass():
    G = defaultdict(list)
    for n in sorted(B, key=B.get): G[fy(B[n])].append(n)
    cards = ""
    for y in sorted(G):
        ns = G[y]; big = len(ns) >= 3; col = "#E75620" if big else "#177083"
        ppl = "".join(f'<div class="pp">{face(n, "bu bu3 f")}{npill(n)}</div>' for n in ns)
        cards += (f'<div class="kc cy{" big" if big else ""}" style="--c:{col};flex:{len(ns)} 1 {max(150, min(len(ns), 6) * 82 + 14)}px"><div class="hd"><span class="num">{y}</span><span>年度生まれ組</span><span class="cnt"><b class="num">{len(ns)}</b>人</span></div>'
                  f'<span class="wmt">{str(y)[2:]}</span><div class="pps">{ppl}</div></div>')
    css = """
.ks { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; } .ks > * { flex: 1 1 auto; }
.kc .hd { font-size: 11.5px; gap: 3px; white-space: nowrap; } .kc .hd .num { font-size: 17px; } .kc .cnt { margin-left: auto; font-size: 11px; } .kc .cnt b { font-size: 15px; }
.kc .wmt { font-size: 80px; bottom: -14px; }
.pps { position: relative; display: flex; flex-wrap: wrap; gap: 4px; padding: 5px; }
.pp { display: flex; flex-direction: column; align-items: center; flex: 1 1 66px; max-width: 90px; } .pp .f { width: 44px; height: 44px; --c: var(--c); } .pp .pill { font-size: 9.5px; padding: 0 4px 1px; margin-top: 2px; max-width: 68px; overflow: hidden; }
"""
    most = max(G, key=lambda y: len(G[y]))
    return page("空想「Mリーグ学園」クラス名簿", f"同じ学年＝同級生でクラス分け。いちばん大きいのは{most}年度生まれ組の{len(G[most])}人", f'<div class="ks">{cards}</div>', css,
                "学年は生年月日から出した（4月2日〜翌4月1日生まれが同じ学年。1〜3月生まれは前の年の組）。生年月日は Wikipedia の各選手の記事。黒沢咲は生年月日を公表していないので入れていない。")


def render():
    from playwright.sync_api import sync_playwright
    from catchy import CENTER_JS, OVERLAP_JS
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for k, f in (("gakuen", gakuen), ("class", klass)):
            hp = os.path.join(OUT, f"_{k}.html"); io.open(hp, "w", encoding="utf-8").write(f())
            pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
            pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(400)
            h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
            print(k, "高さ", h, "ずれ", pg.evaluate(CENTER_JS)[:5], "重なり", pg.evaluate(OVERLAP_JS))
            pg.set_viewport_size({"width": 794, "height": h})
            pg.screenshot(path=os.path.join(OUT, f"mleague-{k}.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); pg.close(); os.remove(hp)
        b.close()


if __name__ == "__main__":
    render()

# -*- coding: utf-8 -*-
"""Mリーガーの「数字」シリーズ（Xの投稿用。2026-12-17 ユーザーの依頼「成績や数値に関する情報を載せたい・全部作ってみて」）。
  now      … 今季（2026-27 レギュラーシーズン）の個人ポイント 40人（途中経過）
  leaders  … 今季の部門別1位（トップ率・ラス回避率・平均打点・ベストスコア・アガリ率・放銃率の低さ・リーチ率・副露率）
  career   … Mリーグ通算ポイント（2018-19〜今季。レギュラー・セミファイナル・ファイナルの合計）
  records  … 通算の記録（試合数・トップの回数・ベストスコア・平均打点・ラス回避率・出たシーズン数）
  teams    … 今季のチーム順位（途中経過）
  ytvideos … YouTube の動画の本数（登録者数の1枚は mleague_career_sheets.py youtube）
データ: tools/data/mleague_stats.json（Mリーグ公式サイトの成績データ m-league.jp/api/mleague/data?kind=stats&year=<年>&phase=regular|semi|final を合計。2026-12-17 に確認）
       tools/data/mleague_career.json の youtube（各チャンネルのページ。2026-12-17 に確認）
見た目は経歴シリーズ（mleague_career_sheets.py）と同じ。顔は tools/bust.py。チームの色は mleague_teams_sheet.TCOL。
出力: まじゃすこ素材/x/mleague-stats/mleague-<名前>.png
実行: python tools/mleague_stats_sheets.py [now leaders …]（無ければ全部）
"""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mleague_career_sheets as MC  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402

ROOT = MC.ROOT
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-stats")
ST = json.load(open(os.path.join(ROOT, "tools", "data", "mleague_stats.json"), encoding="utf-8"))
CUR, CAR = ST["current"], ST["career"]
MC.CHECKED = "2026年12月17日"
face, npill, tc, SHORT = MC.face, MC.npill, MC.tc, MC.SHORT
PREFIX = "mleague-"      # 出力の名前の頭（majasco_play_posts.py は majasco-）
MING = 10           # 率の部門は 10試合以上の人だけ（試合が少ないと率がぶれる）
SEASON = "2026-27シーズン"

def team_of(n): return MC.BY[n]["team"]
def pct(v, d=1): return f"{v * 100:.{d}f}<small>%</small>"
def pt(v): return f'{"+" if v > 0 else ""}{v:,.1f}'

BASE_CSS = """
.list { background: #fff; border: 3px solid var(--lc, #177083); border-radius: 12px; padding: 4px 8px; margin-top: 8px; }
.r { display: flex; align-items: center; gap: 7px; padding: 3px 2px; border-bottom: 1px solid #EEF3F1; } .r:last-child { border: 0; }
.r.t3 { background: repeating-linear-gradient(135deg, #FFF4D6 0 8px, #FFFBEF 8px 16px); border-radius: 8px; }
.rk { width: 26px; text-align: center; font-size: 16px; color: #8A9A97; flex: none; } .t3 .rk { color: #D4A017; font-size: 20px; }
.r .f { width: 34px; height: 34px; flex: none; }
.nm { width: 118px; flex: none; } .nm .pill { font-size: 11.5px; } .nm em { display: block; font-style: normal; font-size: 9px; font-weight: 800; color: #6B7A77; margin-top: 1px; }
.v { width: 92px; text-align: right; font-size: 19px; flex: none; } .v small { font-size: 10px; font-family: 'Noto Sans JP'; }
.v.p { color: #1A237E; } .v.m { color: #C62828; }
"""


# ---------------- 今季の個人ポイント（40人） ----------------
def now():
    rows = sorted(CUR.items(), key=lambda kv: -kv[1]["ポイント"])
    mx = max(abs(r["ポイント"]) for _, r in rows); half = (len(rows) + 1) // 2; cols = ["", ""]
    for k, (n, r) in enumerate(rows):
        v = r["ポイント"]; w = abs(v) / mx * 46
        bar = f'<span class="zb"><i class="{"p" if v >= 0 else "m"}" style="width:{w:.1f}%;--c:{tc(team_of(n))}"></i></span>'
        cols[k >= half] += (f'<div class="r{" t3" if k < 3 else ""}" style="--c:{tc(team_of(n))}"><span class="rk num">{k + 1}</span>{face(n, "bu bu3 f")}<div class="nm">{npill(n)}<em>{r["試合数"]}試合・トップ{r["1位"]}回</em></div>'
                            f'{bar}<b class="v num {"p" if v >= 0 else "m"}">{pt(v)}</b></div>')
    css = BASE_CSS + """
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; } .two .list { padding: 3px 6px; }
.r .f { width: 46px; height: 46px; } .nm { width: 112px; } .nm .pill { font-size: 13px; } .nm em { font-size: 9.5px; } .v { width: 66px; font-size: 16.5px; } .r { padding: 2px 1px; gap: 5px; } .rk { width: 22px; font-size: 14px; } .t3 .rk { font-size: 17px; }
.zb { position: relative; flex: 1; height: 12px; } .zb::before { content: ""; position: absolute; left: 50%; top: -3px; bottom: -3px; border-left: 1.5px solid #B8C6C2; }
.zb i { position: absolute; top: 2px; height: 8px; border-radius: 4px; background: var(--c); } .r .bar i { background: var(--c); } .zb i.p { left: 50%; } .zb i.m { right: 50%; opacity: .55; }
"""
    body = f'<div class="two"><div class="list">{cols[0]}</div><div class="list">{cols[1]}</div></div>'
    return MC.page(f"現Mリーガー40人の今季ポイント", f"{SEASON} レギュラーシーズンの途中経過（{MC.CHECKED}時点）。トップに立つのは誰？", body, css,
                   f"Mリーグ公式サイトの成績データ（{ST['current_season']}）。シーズンの途中なので、数字は試合ごとに変わる。棒はチームの色。")


# ---------------- 今季の部門別1位 ----------------
CATS = [("トップ率", "トップ率", True, lambda v: pct(v), "1着の割合"), ("ラス回避率", "ラス回避率", True, lambda v: pct(v), "4着にならなかった割合"),
        ("平均打点", "平均打点", True, lambda v: f"{v:,.0f}<small>点</small>", "アガったときの平均"), ("ベストスコア", "ベストスコア", True, lambda v: f"{v:,.0f}<small>点</small>", "1試合の最高の持ち点"),
        ("アガリ率", "アガリ率", True, lambda v: pct(v), "アガった局の割合"), ("放銃率", "放銃率の低さ", False, lambda v: pct(v), "振りこんだ局の割合"),
        ("リーチ率", "リーチ率", True, lambda v: pct(v), "リーチをかけた局の割合"), ("副露率", "副露率", True, lambda v: pct(v), "鳴いた局の割合")]
CCOL = ["#D4A017", "#16804A", "#C92F42", "#E75620", "#177083", "#4261AA", "#7B4BA8", "#2A9D8F"]
def leaders():
    body = ""
    for i, (key, lab, hi, fmt, note) in enumerate(CATS):
        pool = [(n, r) for n, r in CUR.items() if r["試合数"] >= MING or key == "ベストスコア"]
        pool.sort(key=lambda kv: (-kv[1][key] if hi else kv[1][key]))
        n0, r0 = pool[0]; c = CCOL[i]
        sub = "".join(f'<div class="s2"><i class="n num">{k + 2}</i>{face(n, "bu bu3 f")}{npill(n)}<b class="num">{fmt(r[key])}</b></div>' for k, (n, r) in enumerate(pool[1:3]))
        body += (f'<div class="cy cat" style="--c:{c}"><div class="hd"><span>{lab}</span><small>{note}</small></div>'
                 f'<div class="one">{face(n0, "bu bu3 big")}<div><div class="crown">1位</div>{npill(n0)}<em>{SHORT[team_of(n0)]}・{r0["試合数"]}試合</em><b class="num bv">{fmt(r0[key])}</b></div></div>'
                 f'<div class="sub">{sub}</div></div>')
    css = """
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin-top: 9px; }
.cat .hd { font-size: 17px; } .cat .hd small { font-size: 10.5px; font-weight: 700; opacity: .9; margin-left: auto; }
.one { display: flex; gap: 14px; align-items: center; padding: 8px 12px 4px; } .one .big { width: 132px; height: 132px; flex: none; }
.crown { display: inline-block; font-size: 12px; font-weight: 900; color: #fff; background: var(--c); border-radius: 5px; padding: 0 7px 1px; margin-bottom: 4px; }
.one .pill { font-size: 20px; display: table; } .one em { display: block; font-style: normal; font-size: 12px; font-weight: 800; color: #5C6B68; margin-top: 3px; }
.bv { display: block; font-size: 44px; color: var(--c); line-height: 1.1; margin-top: 2px; } .bv small { font-size: 15px; font-family: 'Noto Sans JP'; }
.sub { display: grid; grid-template-columns: 1fr 1fr; gap: 4px; padding: 2px 8px 8px; }
.s2 { display: flex; align-items: center; gap: 4px; background: #fff; border-radius: 7px; padding: 3px 5px; } .s2 > .n { font-style: normal; font-size: 12px; color: #8A9A97; }
.s2 .f { width: 36px; height: 36px; flex: none; } .s2 .pill { font-size: 9.5px; padding: 0 3px 1px; white-space: nowrap; } .s2 b { margin-left: auto; font-size: 13px; white-space: nowrap; } .s2 { gap: 3px; } .s2 b small { font-size: 8.5px; }
"""
    return MC.page("今季の部門別1位は誰？", f"{SEASON} レギュラーシーズンの途中経過（{MC.CHECKED}時点）。8つの数字の1位と2位・3位", f'<div class="grid">{body}</div>', css,
                   f"Mリーグ公式サイトの成績データ（{ST['current_season']}）。ベストスコア以外は {MING}試合以上の人だけ。放銃率は低いほど上。シーズンの途中なので数字は変わる。")


# ---------------- 通算ポイント ----------------
def career():
    rows = sorted(CAR.items(), key=lambda kv: -kv[1]["point"])[:15]
    mx = rows[0][1]["point"]; body = ""
    for k, (n, c) in enumerate(rows):
        body += (f'<div class="r{" t3" if k < 3 else ""}" style="--c:{tc(team_of(n))}"><span class="rk num">{k + 1}</span>{face(n, "bu bu3 f")}<div class="nm">{npill(n)}<em>{c["seasons"]}シーズン・{c["games"]}試合</em></div>'
                 f'<span class="bar"><i style="width:{max(2, c["point"] / mx * 100):.1f}%;--c:{tc(team_of(n))}"></i></span><b class="v num p">{pt(c["point"])}</b></div>')
    css = BASE_CSS + """
.bar { flex: 1; height: 12px; background: #EEF3F1; border-radius: 6px; } .bar i { display: block; height: 100%; border-radius: 6px; background: var(--c); }
.r .f { width: 56px; height: 56px; } .nm { width: 160px; } .nm .pill { font-size: 15px; } .nm em { font-size: 10px; } .v { width: 100px; font-size: 21px; }
"""
    return MC.page("Mリーグ通算ポイント TOP15", f"2026-27シーズンの現Mリーガー。2018-19の開幕から今季（{MC.CHECKED}）までの合計", f'<div class="list">{body}</div>', css,
                   "Mリーグ公式サイトの成績データを、シーズンごとにレギュラーシーズン・セミファイナル・ファイナルを足した。今季はレギュラーシーズンの途中まで。")


# ---------------- 通算の記録 ----------------
def records():
    big = [n for n, c in CAR.items() if c["games"] >= 100]
    items = [("出た試合の数", "games", True, CAR, lambda c: f'{c["games"]}<small>試合</small>', "#177083"),
             ("トップの回数", "r1", True, CAR, lambda c: f'{c["r1"]}<small>回</small>', "#D4A017"),
             ("1試合の最高の持ち点", "best", True, CAR, lambda c: f'{c["best"]:,}<small>点</small>', "#E75620"),
             ("平均打点（100試合以上）", "daten", True, {n: CAR[n] for n in big}, lambda c: f'{c["daten"]:,.0f}<small>点</small>', "#C92F42"),
             ("ラス回避率（100試合以上）", "last_avoid", True, {n: CAR[n] for n in big}, lambda c: pct(c["last_avoid"], 2), "#16804A"),
             ("平均着順（100試合以上）", "avg_rank", False, {n: CAR[n] for n in big}, lambda c: f'{c["avg_rank"]:.3f}<small>位</small>', "#4261AA")]
    body = ""
    for lab, key, hi, pool, fmt, col in items:
        rs = sorted(pool.items(), key=lambda kv: (-kv[1][key] if hi else kv[1][key]))[:5]
        n0, c0 = rs[0]
        rest = "".join(f'<div class="s2"><i class="n num">{k + 2}</i>{face(n, "bu bu3 f")}{npill(n)}<b class="num">{fmt(c)}</b></div>' for k, (n, c) in enumerate(rs[1:]))
        body += (f'<div class="cy cat" style="--c:{col}"><div class="hd"><span>{lab}</span></div><div class="one">{face(n0, "bu bu3 big")}<div><div class="crown">1位</div>{npill(n0)}'
                 f'<em>{SHORT[team_of(n0)]}・{c0["seasons"]}シーズン</em><b class="num bv">{fmt(c0)}</b></div></div><div class="sub">{rest}</div></div>')
    nine = [n for n, c in CAR.items() if c["seasons"] >= 9]
    body9 = "".join(f'<span class="nn">{face(n, "bu bu3 f")}{npill(n)}</span>' for n in sorted(nine, key=lambda n: -CAR[n]["games"]))
    css = """
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin-top: 9px; }
.cat .hd { font-size: 16px; } .one { display: flex; gap: 14px; align-items: center; padding: 8px 12px 4px; } .one .big { width: 124px; height: 124px; flex: none; }
.crown { display: inline-block; font-size: 12px; font-weight: 900; color: #fff; background: var(--c); border-radius: 5px; padding: 0 7px 1px; margin-bottom: 4px; }
.one .pill { font-size: 20px; display: table; } .one em { display: block; font-style: normal; font-size: 12px; font-weight: 800; color: #5C6B68; margin-top: 3px; }
.bv { display: block; font-size: 40px; color: var(--c); line-height: 1.1; margin-top: 2px; } .bv small { font-size: 14px; font-family: 'Noto Sans JP'; }
.sub { display: grid; grid-template-columns: 1fr 1fr; gap: 4px; padding: 2px 8px 8px; }
.s2 { display: flex; align-items: center; gap: 4px; background: #fff; border-radius: 7px; padding: 3px 5px; } .s2 > .n { font-style: normal; font-size: 12px; color: #8A9A97; }
.s2 .f { width: 36px; height: 36px; flex: none; } .s2 .pill { font-size: 9.5px; padding: 0 3px 1px; white-space: nowrap; } .s2 b { margin-left: auto; font-size: 13px; white-space: nowrap; } .s2 { gap: 3px; } .s2 b small { font-size: 8.5px; }
.nine { margin-top: 9px; } .nine .hd { font-size: 15px; } .nine .in { display: flex; flex-wrap: wrap; gap: 5px; padding: 8px; }
.nn { display: flex; align-items: center; gap: 4px; background: #fff; border-radius: 7px; padding: 3px 7px 3px 3px; } .nn .f { width: 48px; height: 48px; } .nn .pill { font-size: 13px; } .nine .in { display: grid; grid-template-columns: repeat(5, 1fr); }
"""
    body += ""
    full = f'<div class="grid">{body}</div><div class="cy nine" style="--c:#177083"><div class="hd"><span>開幕の2018-19から今季まで、9シーズンずっと出ている{len(nine)}人</span></div><div class="in">{body9}</div></div>'
    return MC.page("Mリーグ通算の記録 6部門", f"2026-27シーズンの現Mリーガー。2018-19の開幕から今季（{MC.CHECKED}）まで", full, css,
                   "Mリーグ公式サイトの成績データを、シーズンごとにレギュラーシーズン・セミファイナル・ファイナルを足した。平均打点・ラス回避率・平均着順は通算100試合以上の人だけ。今季はレギュラーシーズンの途中まで。")


# ---------------- 今季のチーム順位 ----------------
def teams():
    rk = json.load(open(os.path.join(ROOT, "tools", "data", "mleague_team_ranking.json"), encoding="utf-8"))
    mx = max(abs(t["points"]) for t in rk["teams"]); body = ""
    for t in rk["teams"]:
        nm = t["name"]; c = MT.TCOL[nm][0]; v = t["points"]; w = abs(v) / mx * 46
        mem = "".join(face(n, "bu bu3 f") for n in sorted([n for n in CUR if team_of(n) == nm], key=lambda n: -CUR[n]["ポイント"]))
        body += (f'<div class="tr{" t3" if t["rank"] <= 6 else ""}" style="--c:{c}"><span class="rk num">{t["rank"]}</span><span class="lg">{MT.logo(t["key"], nm)}</span>'
                 f'<div class="tn"><b>{nm}</b><span class="mem">{mem}</span></div><span class="zb"><i class="{"p" if v >= 0 else "m"}" style="width:{w:.1f}%"></i></span>'
                 f'<b class="v num {"p" if v >= 0 else "m"}">{pt(v)}</b></div>')
    css = BASE_CSS + """
.tr { display: flex; align-items: center; gap: 8px; padding: 6px 4px; border-bottom: 1px solid #EEF3F1; } .tr:last-child { border: 0; }
.tr.t3 { background: repeating-linear-gradient(135deg, #E4F3EC 0 8px, #F3FAF6 8px 16px); border-radius: 8px; }
.lg { width: 80px; height: 80px; flex: none; display: flex; align-items: center; justify-content: center; } .lg img, .lg svg, .lg > * { max-width: 80px; max-height: 80px; }
.tn { width: 262px; flex: none; } .tn b { display: block; font-size: 17px; font-weight: 900; color: var(--c); white-space: nowrap; } .mem { display: flex; gap: 5px; margin-top: 3px; } .mem .f { width: 58px; height: 58px; }
.zb { position: relative; flex: 1; height: 16px; } .zb::before { content: ""; position: absolute; left: 50%; top: -4px; bottom: -4px; border-left: 1.5px solid #B8C6C2; }
.zb i { position: absolute; top: 2px; height: 12px; border-radius: 6px; background: var(--c); } .zb i.p { left: 50%; } .zb i.m { right: 50%; opacity: .55; }
.v { width: 96px; font-size: 24px; } .leg2 { font-size: 11px; font-weight: 800; color: #16804A; margin-top: 6px; }
"""
    body = f'<div class="list">{body}</div><p class="leg2">緑のしま＝今の6位まで（レギュラーシーズンの上位6チームがセミファイナルへ進む）</p>'
    return MC.page("今季のチーム順位", f"{SEASON} レギュラーシーズンの途中経過（{MC.CHECKED}時点）。顔は今季ポイントの順", body, css,
                   f"Mリーグ公式サイトのチーム順位（{rk['season']}）。シーズンの途中なので、順位は試合ごとに変わる。")


# ---------------- YouTube 動画の本数 ----------------
def ytvideos():
    ch = {}
    for p in MC.P:
        for c in p["youtube"]:
            if c["name"] in ch: ch[c["name"]]["who"].append(p["name"]); continue
            ch[c["name"]] = dict(c, who=[p["name"]])
    rows = sorted([c for c in ch.values() if c.get("videos")], key=lambda c: -int(c["videos"].replace(",", "")))
    mx = int(rows[0]["videos"].replace(",", "")); body = ""
    for k, c in enumerate(rows[:15]):
        v = int(c["videos"].replace(",", "")); n = c["who"][0]
        who = "".join(face(w, "bu bu3 f") for w in c["who"]); nm = MC.shortname(MC.FIXNAME.get(c["name"], c["name"]))
        body += (f'<div class="r{" t3" if k < 3 else ""}" style="--c:{tc(team_of(n))}"><span class="rk num">{k + 1}</span><span class="fs">{who}</span><div class="nm">{"".join(npill(w) for w in c["who"])}<em>{nm}</em></div>'
                 f'<span class="bar"><i style="width:{max(2, v / mx * 100):.1f}%"></i></span><b class="v num">{v:,}<small>本</small></b></div>')
    css = BASE_CSS + """
.fs { display: flex; flex: none; } .fs .f + .f { margin-left: -10px; } .r .f { width: 52px; height: 52px; }
.nm { width: 200px; } .nm .pill { font-size: 14px; } .nm em { font-size: 10px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.bar { flex: 1; height: 12px; background: #F3ECEC; border-radius: 6px; } .r .bar i { display: block; height: 100%; border-radius: 6px; background: #C92F42; }
.v { width: 96px; font-size: 21px; }
"""
    return MC.page("YouTube の動画の本数ランキング", "2026-27シーズンの現Mリーガーのチャンネル。毎日のように出す人は？", f'<div class="list" style="--lc:#C92F42">{body}</div>', css,
                   f"{MC.CHECKED}に各チャンネルのページで確かめた動画の本数（ページに出ている本数）。チャンネルは Wikipedia の各選手の記事に載っているもの。")


SHEETS = {"now": now, "leaders": leaders, "career": career, "records": records, "teams": teams, "ytvideos": ytvideos, "youtube": MC.youtube}      # youtube＝登録者数の1枚（経歴シリーズの作り方のまま、今日の数で）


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
            over = pg.evaluate("[...document.querySelectorAll('.pill, b, em')].filter(e => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow !== 'visible').map(e => e.textContent.slice(0, 14))")
            print(k, "高さ", h, "ずれ", pg.evaluate(CENTER_JS)[:5], "重なり", pg.evaluate(OVERLAP_JS), "はみ出し", over[:6])
            pg.set_viewport_size({"width": 794, "height": h})
            pg.screenshot(path=os.path.join(OUT, f"{PREFIX}{k}.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); pg.close()
            os.remove(hp)
        b.close()


if __name__ == "__main__":
    render([a for a in sys.argv[1:] if a in SHEETS] or list(SHEETS))

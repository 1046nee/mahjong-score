# -*- coding: utf-8 -*-
"""Mリーガーの「年齢」で見る3枚（Xの投稿用。2026-12-17 ユーザーの依頼「全部作ってみて」）。
  sedai     … 世代別ドリームチーム（生まれた年で4つに分けて、今季のポイントを合計したら？）
  heikin    … チームの平均年齢ランキング（いちばん上・いちばん下の人も）
  toshinosa … いちばん年の差がある2人（全体・チームの中）
生年月日は mleague_teams_sheet.BIRTH（黒沢咲は生まれ年を公表していないので入れない）。今季のポイントは tools/data/mleague_stats.json（Mリーグ公式の成績データ）。
見た目は経歴シリーズ（mleague_career_sheets.py）と同じ。出力: まじゃすこ素材/x/mleague-age/mleague-<名前>.png
実行: python tools/mleague_age_sheets.py [sedai heikin toshinosa]（Python 3.12 以上）
"""
import datetime as dt, io, json, os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mleague_career_sheets as MC  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402
import mleague_stats_sheets as MS  # noqa: E402

OUT = os.path.join(MC.ROOT, "まじゃすこ素材", "x", "mleague-age")
MC.CHECKED = "2026年12月17日"; TODAY = dt.date(2026, 12, 17)
face, npill, tc, SHORT = MC.face, MC.npill, MC.tc, MC.SHORT
CUR = MS.CUR
def team_of(n): return MC.BY[n]["team"]
def bday(n): return dt.date.fromisoformat(MT.BIRTH[n])
def age(n): b = bday(n); return TODAY.year - b.year - ((TODAY.month, TODAY.day) < (b.month, b.day))
WHO = [p["name"] for p in MC.P if p["name"] in MT.BIRTH]
NOTE = "黒沢咲は生まれ年を公表していないので入れていない。"


# ---------------- 世代別ドリームチーム ----------------
GENS = [("1970年代生まれ", 1970, 1979, "#4261AA"), ("1980〜84年生まれ", 1980, 1984, "#16804A"), ("1985〜89年生まれ", 1985, 1989, "#E75620"), ("1990年代生まれ", 1990, 1999, "#C92F42")]
def sedai():
    cards = []
    for lab, y0, y1, col in GENS:
        ms = sorted([n for n in WHO if y0 <= bday(n).year <= y1], key=lambda n: -CUR[n]["ポイント"])
        tot = sum(CUR[n]["ポイント"] for n in ms); cards.append((tot, lab, col, ms))
    order = sorted(cards, key=lambda c: -c[0]); body = ""
    for rk, (tot, lab, col, ms) in enumerate(order, 1):
        avg = tot / len(ms)
        mem = "".join(f'<div class="m">{face(n, "bu bu3 f")}<div>{npill(n)}<em class="num {"p" if CUR[n]["ポイント"] >= 0 else "m"}">{MS.pt(CUR[n]["ポイント"])}</em></div></div>' for n in ms)
        body += (f'<div class="cy gen" style="--c:{col}"><div class="hd"><span class="rkb num">{rk}</span><span class="gl">{lab}</span><small>{len(ms)}人</small>'
                 f'<b class="tot num">{MS.pt(tot)}<small>pt</small></b></div><div class="sub2">1人あたり <b class="num">{MS.pt(avg)}</b></div><div class="mems">{mem}</div></div>')
    css = """
.gen { margin-top: 9px; } .gen .hd { font-size: 19px; gap: 8px; } .gen .hd small { font-size: 12px; opacity: .9; }
.rkb { display: inline-flex; width: 30px; height: 30px; align-items: center; justify-content: center; border-radius: 50%; background: #fff; color: var(--c); font-size: 18px; }
.tot { margin-left: auto; font-size: 26px; } .tot small { font-size: 13px; margin-left: 2px; }
.sub2 { padding: 4px 12px 0; font-size: 12px; font-weight: 800; color: #5C6B68; } .sub2 b { font-size: 15px; color: var(--c); }
.mems { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; padding: 6px 10px 10px; }
.m { display: flex; align-items: center; gap: 5px; background: #fff; border-radius: 8px; padding: 3px 5px; } .m .f { width: 54px; height: 54px; flex: none; }
.m .pill { font-size: 12.5px; } .m em { display: block; font-style: normal; font-size: 16px; margin-top: 2px; } .m em.p { color: #1A237E; } .m em.m { color: #C62828; }
"""
    return MC.page("世代でチームを組んだら、どこが強い？", f"2026-27シーズンの現Mリーガーを生まれた年で4つに分け、今季のポイントを足した（{MC.CHECKED}時点）", body, css,
                   f"今季のポイントはMリーグ公式サイトの成績データ（2026-27レギュラーシーズンの途中経過）。人数がちがうので「1人あたり」も。{NOTE}")


# ---------------- チームの平均年齢 ----------------
def heikin():
    t = defaultdict(list)
    for n in WHO: t[team_of(n)].append(n)
    rows = sorted(t.items(), key=lambda kv: -sum(age(n) for n in kv[1]) / len(kv[1])); body = ""
    A0, A1 = 28, 58
    def X(a): return (a - A0) / (A1 - A0) * 100
    for k, (team, ms) in enumerate(rows):
        avg = sum(age(n) for n in ms) / len(ms); c = tc(team)
        dots = ""; last = {False: -99, True: -99}; shown = set()
        for n in sorted(ms, key=age):      # 数字は年齢ごとに1つ。近い数字は上と下に分けて重ねない
            x = X(age(n)); lab = age(n) not in shown; shown.add(age(n)); up = False
            if lab:
                up = x - last[False] < 6 and x - last[True] >= 6; last[up] = x
            dots += f'<span class="dt{" up" if up else ""}" style="left:{x:.1f}%">{face(n, "bu bu3 f")}<i class="num"{"" if lab else " style=visibility:hidden"}>{age(n)}</i></span>'
        body += (f'<div class="tr" style="--c:{c}"><span class="rk num">{k + 1}</span><div class="tn"><b>{team}</b><em>{len(ms)}人{"（黒沢咲をのぞく）" if team == "TEAM RAIDEN / 雷電" else ""}</em></div>'
                 f'<div class="ax"><span class="rg" style="left:{X(min(age(n) for n in ms)):.1f}%;width:{X(max(age(n) for n in ms)) - X(min(age(n) for n in ms)):.1f}%"></span>'
                 f'<span class="av" style="left:{X(avg):.1f}%"></span>{dots}</div><b class="v num">{avg:.1f}<small>歳</small></b></div>')
    ticks = "".join(f'<i style="left:{X(a):.1f}%"><b>{a}歳</b></i>' for a in range(30, 58, 5))
    css = """
.list { background: #fff; border: 3px solid #177083; border-radius: 12px; padding: 4px 8px; margin-top: 4px; }
.tr { display: flex; align-items: center; gap: 8px; height: 78px; border-bottom: 1px solid #EEF3F1; } .tr:last-child { border: 0; }
.rk { width: 24px; text-align: center; font-size: 17px; color: #8A9A97; flex: none; }
.tn { width: 168px; flex: none; } .tn b { display: block; font-size: 13px; font-weight: 900; color: var(--c); line-height: 1.25; } .tn em { font-style: normal; font-size: 9.5px; font-weight: 800; color: #6B7A77; }
.ax { position: relative; flex: 1; height: 100%; } .rg { position: absolute; top: 24px; height: 5px; border-radius: 3px; background: color-mix(in srgb, var(--c) 35%, #fff); }
.av { position: absolute; top: 12px; width: 4px; height: 26px; margin-left: -2px; background: #E75620; border-radius: 2px; }
.dt { position: absolute; top: 4px; transform: translateX(-50%); display: flex; flex-direction: column; align-items: center; } .dt .f { width: 44px; height: 44px; --c: var(--c); }
.dt.up { flex-direction: column-reverse; top: -10px; } .dt i { font-style: normal; font-size: 12px; color: #33403D; margin-top: 1px; }
.v { width: 74px; text-align: right; font-size: 22px; color: #1F2A28; flex: none; } .v small { font-size: 11px; font-family: 'Noto Sans JP'; }
.tk { position: relative; height: 20px; margin: 8px 82px 0 208px; } .tk i { position: absolute; top: 0; height: 20px; border-left: 1px dashed #9DB9B2; } .tk b { position: absolute; left: 3px; top: 2px; font: 900 10.5px Montserrat; color: #5C7A73; white-space: nowrap; }
.leg { font-size: 11px; font-weight: 800; color: #5C6B68; margin-top: 6px; } .leg i { display: inline-block; width: 4px; height: 13px; background: #E75620; border-radius: 2px; vertical-align: -2px; margin: 0 3px; }
"""
    body = f'<div class="tk">{ticks}</div><div class="list">{body}</div><p class="leg">顔の下の数字＝年齢　<i></i>＝チームの平均</p>'
    return MC.page("チームの平均年齢ランキング", f"2026-27シーズンの全10チーム。いちばん若いチーム・ベテランぞろいのチームは？（{MC.CHECKED}の年齢）", body, css,
                   f"年齢は公表されている生年月日から、{MC.CHECKED}の時点で数えた。{NOTE}")


# ---------------- 年の差 ----------------
def toshinosa():
    old = max(WHO, key=lambda n: (age(n), -bday(n).toordinal())); young = min(WHO, key=lambda n: (age(n), -bday(n).toordinal()))
    days = (bday(young) - bday(old)).days; yrs = days // 365.25
    t = defaultdict(list)
    for n in WHO: t[team_of(n)].append(n)
    rows = []
    for team, ms in t.items():
        a = min(ms, key=bday); b = max(ms, key=bday); rows.append(((bday(b) - bday(a)).days, team, a, b))
    rows.sort(reverse=True); body = ""
    for d, team, a, b in rows:
        y = int(d // 365.25)
        body += (f'<div class="pr" style="--c:{tc(team)}"><span class="tm">{SHORT[team]}</span><div class="row"><div class="a">{face(a, "bu bu3 f")}<div>{npill(a)}<em>{bday(a).year}年生まれ</em></div></div>'
                 f'<span class="gap"><b class="num">{y}</b>歳差</span><div class="a">{face(b, "bu bu3 f")}<div>{npill(b)}<em>{bday(b).year}年生まれ</em></div></div></div></div>')
    big = (f'<div class="hero"><div class="pp" style="--c:{tc(team_of(old))}">{face(old, "bu bu3 big")}{npill(old)}<em>最年長・{age(old)}歳</em><small>{bday(old).year}年{bday(old).month}月生まれ</small></div>'
           f'<div class="mid"><span>年の差</span><b class="num">{int(yrs)}</b><span>歳</span><small>生まれた日の差は {days:,}日</small></div>'
           f'<div class="pp" style="--c:{tc(team_of(young))}">{face(young, "bu bu3 big")}{npill(young)}<em>最年少・{age(young)}歳</em><small>{bday(young).year}年{bday(young).month}月生まれ</small></div></div>')
    css = """
.hero { display: flex; align-items: center; justify-content: center; gap: 18px; background: #fff; border: 3px solid #E75620; border-radius: 14px; padding: 14px; margin-top: 9px; }
.pp { display: flex; flex-direction: column; align-items: center; gap: 4px; width: 190px; } .pp .big { width: 150px; height: 150px; } .pp .pill { font-size: 19px; }
.pp em { font-style: normal; font-size: 14px; font-weight: 900; color: #1F2A28; } .pp small { font-size: 11px; font-weight: 700; color: #6B7A77; }
.mid { display: flex; flex-direction: column; align-items: center; color: #E75620; font-weight: 900; } .mid span { font-size: 16px; } .mid b { font-size: 92px; line-height: 1; } .mid small { font-size: 11px; color: #5C6B68; margin-top: 4px; }
.sec { font-size: 16px; font-weight: 900; color: #177083; margin: 12px 2px 4px; }
.prs { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
.pr { background: #fff; border: 2px solid var(--c); border-radius: 10px; padding: 4px 8px 6px; }
.pr .tm { display: block; font-size: 11px; font-weight: 900; color: var(--c); } .row { display: flex; align-items: center; gap: 6px; }
.a { display: flex; align-items: center; gap: 5px; flex: 1; min-width: 0; } .a .f { width: 58px; height: 58px; flex: none; } .a .pill { font-size: 13px; }
.a em { display: block; font-style: normal; font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 1px; }
.gap { flex: none; text-align: center; font-size: 11px; font-weight: 900; color: #E75620; } .gap b { font-size: 26px; display: block; line-height: 1; }
"""
    body = big + f'<p class="sec">チームの中で、いちばん年の差がある2人</p><div class="prs">{body}</div>'
    return MC.page(f"いちばん上と下で、{int(yrs)}歳ちがう", f"2026-27シーズンの現Mリーガー。最年長と最年少、チームの中の年の差（{MC.CHECKED}の年齢）", body, css,
                   f"年齢は公表されている生年月日から。年の差は生まれた日の差を年に直して切り捨て。{NOTE}")


SHEETS = {"sedai": sedai, "heikin": heikin, "toshinosa": toshinosa}

if __name__ == "__main__":
    MS.OUT = OUT; MS.SHEETS = SHEETS
    MS.render([a for a in sys.argv[1:] if a in SHEETS] or list(SHEETS))

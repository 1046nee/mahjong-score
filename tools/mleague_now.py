# -*- coding: utf-8 -*-
"""「今季のMリーグ」（/mleague/）を、最新のデータで作り直す（2026-12-31〜 ユーザーの依頼）。
  python3 tools/mleague_now.py          データを取り直して、ページも作る（標準の部品だけで動く＝GitHub Actions でもそのまま使える）
  python3 tools/mleague_now.py --page   手元のデータ（tools/data/mleague_now.json）からページだけ作る
もと: 成績＝Mリーグ公式サイトが自分のページで使っているデータ（m-league.jp/api/mleague/data）。動画＝YouTubeが配っているチャンネルごとの新着の一覧（RSS。キーはいらない）
- 1回に取るのは、成績2つ＋チャンネルの数だけ。1日1回まで（相手のサイトに負担をかけない）
- おかしい時は書かない: 試合の数が前より減った・試合を足した合計と公式の合計が違う・10チーム40人そろわない → エラーで止まり、今のページが残る
- 選手の写真は使わない。絵は assets/mleague/p（自作のデフォルメ）、ロゴは assets/mleague/t。ページの下に権利の一文を必ず出す
"""
import datetime as dt, html, json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "tools", "data"); NOW = os.path.join(D, "mleague_now.json"); YT = os.path.join(D, "mleague_yt.json"); OUT = os.path.join(ROOT, "mleague", "index.html")
API = "https://m-league.jp/api/mleague/data?kind="; UA = {"User-Agent": "Mozilla/5.0 (compatible; majasco.jp updater)", "Accept-Language": "ja"}; JST = dt.timezone(dt.timedelta(hours=9)); WD = "月火水木金土日"
# slug → (短い名前, 帯の色, 帯の字の色)
TEAM = {"jets": ("EARTH JETS", "#1E7A3C", "#fff"), "drivens": ("赤坂ドリブンズ", "#4F7D18", "#fff"), "furinkazan": ("EX風林火山", "#C4212A", "#fff"), "sakuraknights": ("サクラナイツ", "#C2587A", "#fff"), "fightclub": ("麻雀格闘倶楽部", "#C8102E", "#fff"), "abemas": ("渋谷ABEMAS", "#7A6430", "#fff"), "phoenix": ("フェニックス", "#CF4513", "#fff"), "raiden": ("TEAM雷電", "#F5C400", "#1F1F1F"), "beast": ("BEAST X", "#13294B", "#fff"), "pirates": ("U-NEXT Pirates", "#1577B0", "#fff")}
# せまい所（2列の順位・左の帯）で切れずに出す呼び名
SHORT = {"jets": "JETS", "drivens": "ドリブンズ", "furinkazan": "風林火山", "sakuraknights": "サクラナイツ", "fightclub": "格闘倶楽部", "abemas": "ABEMAS", "phoenix": "フェニックス", "raiden": "雷電", "beast": "BEAST X", "pirates": "Pirates"}
REG = 300  # レギュラーシーズンの試合の数（10チーム×120試合÷4。予定の一覧にはセミファイナルとファイナルも入っているので、数えずに決めておく）
SEMI = 6  # レギュラーシーズンの上位6チームがセミファイナルへ
rd = lambda p, d=None: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d
E = lambda s: html.escape(str(s), quote=True)
def get(u, n=3):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25).read().decode("utf-8", "replace")
        except Exception:
            if i == n - 1: raise
            time.sleep(3 * (i + 1))
def wr(p, v): open(p, "w", encoding="utf-8", newline="\n").write(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=1) + "\n")
nm = lambda s: re.sub(r"\s", "", s or "")

def fetch():
    G, S = json.loads(get(API + "games")), json.loads(get(API + "stats")); slug = {p["teamId"]: p["slug"] for g in G["games"] for p in g["players"]}; games, nxt = [], []
    for g in G["games"]:
        t = dt.datetime.fromisoformat(g["date"].replace("Z", "+00:00")).astimezone(JST); r = {"d": t.strftime("%Y-%m-%d"), "k": g["desk"], "n": g["no"]}
        if g["complete"]: games.append({**r, "p": [[p["slug"], nm(p["name"]), round(float(p["point"]), 1), int(p["rank"])] for p in sorted(g["players"], key=lambda p: p["rank"])]})
        else: nxt.append({**r, "t": [p["slug"] for p in g["players"]]})
    games.sort(key=lambda g: (g["d"], g["n"], g["k"])); nxt.sort(key=lambda g: (g["d"], g["n"], g["k"])); teams = {}
    for t in S["stats"]["teams"]:
        M = {m["name"]: m["values"] for m in t["metrics"]}; teams[slug[t["id"]]] = [{"name": nm(n), "g": M["試合数"][i], "pt": round(M["ポイント"][i], 1), "avg": round(M["平着"][i], 2), "r": [M[f"{k}位"][i] for k in (1, 2, 3, 4)], "best": M["ベストスコア"][i], "riichi": round(M["リーチ率"][i] * 100, 1), "naki": round(M["副露率"][i] * 100, 1), "win": round(M["アガリ率"][i] * 100, 1), "deal": round(M["放銃率"][i] * 100, 1), "val": round(M["平均打点"][i])} for i, n in enumerate(t["players"])]
    new = {"season": S["season"]["name"], "phase": S["season"]["phase"], "at": dt.datetime.now(JST).strftime("%Y-%m-%d"), "games": games, "next": nxt, "teams": teams, "videos": videos()}; old = rd(NOW); check(new, old)
    if not new["videos"] and old: new["videos"] = old["videos"]  # 動画が1本も取れない日は、前の一覧を残す
    if old and {**old, "at": ""} == {**new, "at": ""}: print("前と同じ（日付だけの更新はしない）"); return old
    wr(NOW, new); return new
def check(new, old):
    T = new["teams"]; assert set(T) == set(TEAM) and all(len(v) >= 4 for v in T.values()), "チームか選手がそろわない"
    if old and old["season"] == new["season"]: assert len(new["games"]) >= len(old["games"]), "試合の数が前より減った"
    sm = {k: 0 for k in T}
    for g in new["games"]:
        assert len(g["p"]) == 4 and sorted(p[3] for p in g["p"]) in ([1, 2, 3, 4], [1, 1, 3, 4], [1, 2, 2, 4], [1, 2, 3, 3], [1, 1, 1, 4], [1, 1, 3, 3]), g
        for p in g["p"]: sm[p[0]] += p[2]
    for k, v in T.items(): assert abs(sm[k] - sum(p["pt"] for p in v)) < .35, f"{k}: 試合の合計 {sm[k]:.1f} と公式の合計が違う"
def videos():
    ids = rd(YT, {}); C = {}
    for p in rd(os.path.join(D, "mleague_career.json"))["players"]:
        for c in p.get("youtube") or []: C.setdefault(c["url"], [c["name"], []])[1].append(p["name"])
    def one(it):
        u, (name, who) = it
        try:
            if u not in ids: ids[u] = re.search(r'"externalId":"(UC[\w-]+)"', get(urllib.parse.quote(u, safe=":/@"))).group(1)
            x = get("https://www.youtube.com/feeds/videos.xml?channel_id=" + ids[u], 2); e = re.findall(r"(?s)<entry>.*?</entry>", x)
            return [{"id": re.search(r"<yt:videoId>(.*?)<", v).group(1), "t": html.unescape(re.search(r"<title>(.*?)</title>", v).group(1)), "at": re.search(r"<published>(.*?)<", v).group(1)[:10], "ch": name, "who": who} for v in e[:1]]
        except Exception as ex: print("動画を取れない:", name, str(ex)[:60]); return []
    with ThreadPoolExecutor(4) as x: V = [v for r in x.map(one, C.items()) for v in r]
    wr(YT, dict(sorted(ids.items()))); return sorted(V, key=lambda v: v["at"], reverse=True)[:12]

# ---------- ページ ----------
FACE = rd(os.path.join(D, "mleague_faces.json"), {})
sg = lambda v: ("+" if v > 0 else "−" if v < 0 else "±") + f"{abs(v):,.1f}"
pt = lambda v, c="": f'<b class="pt {"p" if v > 0 else "m" if v < 0 else ""} {c}">{sg(v)}</b>'
day = lambda s: (lambda d: f"{d.month}月{d.day}日（{WD[d.weekday()]}）")(dt.date.fromisoformat(s))
logo = lambda k, z=40: f'<img class="lg" src="/assets/mleague/t/{k}.webp" alt="{E(TEAM[k][0])}のロゴ" width="{z}" height="{z}" loading="lazy">'
# 選手の絵は、いつも全身（顔だけに切り抜かない。2026-12-31 ユーザーの指定。docs/design-basics.md「キャラ」）
def face(n, k, h=80): return f'<span class="fc" style="--tc:{TEAM[k][1]};--h:{h}px">' + (f'<img src="/assets/mleague/p/{FACE[n]}.webp" alt="" width="170" height="300" loading="lazy">' if n in FACE else f"<i>{E(n[0])}</i>") + "</span>"
def trend(d, rank):
    days = sorted({g["d"] for g in d["games"]}); cum = {k: [0] for k in TEAM}
    for x in days:
        a = {k: 0 for k in TEAM}
        for g in d["games"]:
            if g["d"] == x:
                for p in g["p"]: a[p[0]] += p[2]
        for k in TEAM: cum[k].append(cum[k][-1] + a[k])
    hi, lo = max(max(v) for v in cum.values()), min(min(v) for v in cum.values()); W, H, L, R, T, B = 440, 290, 42, 100, 8, 20; X = lambda i: L + (W - L - R) * i / len(days); Y = lambda v: T + (H - T - B) * (hi - v) / (hi - lo)
    o = "".join(f'<path d="M{L} {Y(v):.1f}H{W - R}" stroke="{"#8FA09B" if v == 0 else "#E1E8E6"}" stroke-dasharray="{"4 4" if v == 0 else "0"}"/><text x="{L - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{"+" if v > 0 else ""}{v:,}</text>' for v in range(int(lo // 250 + 1) * 250, int(hi) + 1, 250)); last = None
    for i, x in enumerate(days, 1):
        m = int(x[5:7])
        if m != last: o += f'<text x="{X(i):.1f}" y="{H - 6}">{m}月</text>'; last = m
    ys = []; 
    for k in rank:      # 右の端の名前が重ならないように、上から順に間をあける
        y = Y(cum[k][-1]) + 4; ys.append(max(y, ys[-1] + 13) if ys else max(y, 14))
    over = max(0, ys[-1] - (H - B + 4)); ys = [y - over * i / (len(ys) - 1) for i, y in enumerate(ys)]
    for i, k in enumerate(rank): c = TEAM[k][1] if k != "raiden" else "#C79A00"; o += f'<polyline points="{" ".join(f"{X(j):.1f},{Y(v):.1f}" for j, v in enumerate(cum[k]))}" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/><text class="nm" x="{W - R + 8}" y="{ys[i]:.1f}" fill="{c}">{E(TEAM[k][0])}</text>'
    return f'<div class="tr-sc"><svg viewBox="0 0 {W} {H}" role="img" aria-label="チームのポイントの推移">{o}</svg></div>'

CSS = """
.bs-list .blog-hero.hero-ml { min-height: 0; height: auto; padding-top: 10px; padding-bottom: 10px; } .bs-list .hero-ml h1 { margin: 2px 0 0; font-size: 21px; } .bs-list .hero-ml p { margin: 0; font-size: 12px; }
main.ml { background: #fff; box-shadow: 0 0 0 100vmax #fff; clip-path: inset(0 -100vmax); } .ml { max-width: 960px; margin: 0 auto; padding: 0 12px 20px; color: #1F2A28; } .ml section { padding: 14px 0 0; } .ml h2 { display: flex; align-items: baseline; flex-wrap: wrap; gap: 0 8px; margin: 0 0 6px; padding-left: 8px; border-left: 4px solid #6D28D9; font-size: 16px; font-weight: 900; line-height: 1.35; } .ml h2 small { font-size: 11.5px; font-weight: 600; color: #5F6E6B; } .ml p { font-size: 11.5px; line-height: 1.6; color: #4B5A57; margin: 6px 0 0; }
.ml .pt { font-weight: 800; font-variant-numeric: tabular-nums; white-space: nowrap; } .ml .pt.p { color: #1A237E; } .ml .pt.m { color: #C62828; } .ml .lg { flex: none; object-fit: contain; }
.fc { display: grid; place-items: end center; height: var(--h, 80px); } .fc img { display: block; width: auto; height: var(--h, 80px); } .fc i { display: grid; place-items: center; width: 36px; height: 36px; border-radius: 50%; border: 2px solid var(--tc); font-style: normal; font-weight: 800; }
.rk { display: grid; place-items: center; width: 18px; height: 19px; border-radius: 3px; font-size: 12px; font-weight: 800; background: #6E8CA8; color: #fff; } .rk.r1 { background: #D4A017; color: #3B2C00; } .rk.r3 { background: #B4C0BD; color: #1F2A28; } .rk.r4 { background: #C92F42; }
/* 1試合＝1段。4人の全身を横に並べる */
.rs { display: grid; gap: 0 22px; border-top: 1px solid #CFC2EE; } .rs > div { display: grid; grid-template-columns: 26px minmax(0, 1fr); border-bottom: 1px solid #CFC2EE; } .rs h3 { display: grid; place-content: center; margin: 0; background: #F1EBFD; color: #4C1D95; font-size: 11px; font-weight: 800; line-height: 1.25; text-align: center; } .rs h3 b { font-size: 16px; } .rs ol { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); margin: 0; padding: 5px 0 5px; list-style: none; }
.rs li { position: relative; min-width: 0; text-align: center; font-size: 12.5px; font-weight: 800; line-height: 1.25; white-space: nowrap; } .rs li .rk { position: absolute; left: 4px; top: 0; } .rs li small { display: block; overflow: hidden; text-overflow: ellipsis; font-size: 10px; font-weight: 600; color: #5F6E6B; } .rs li .pt { display: block; font-size: 14px; }
.nx { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); margin: 0; padding: 0; list-style: none; border-block: 1px solid #DDE6E3; } .nx li { min-width: 0; padding: 5px 2px; text-align: center; font-size: 11px; font-weight: 800; line-height: 1.35; } .nx li + li { border-left: 1px solid #E6ECEA; } .nx .lg { display: block; margin: 0 auto 2px; } .nx b:not(.pt) { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.tr-sc { max-width: 680px; margin: 6px auto 0; } .tr-sc svg { display: block; width: 100%; height: auto; font-size: 11px; font-weight: 600; fill: #5F6E6B; } .tr-sc .nm { font-weight: 800; }
/* 1チーム＝1段。左にチーム、右に4人の全身 */
.tm { display: grid; gap: 0 22px; border-top: 1px solid #DDE6E3; } .tm article { display: grid; grid-template-columns: 92px minmax(0, 1fr); border-bottom: 1px solid #DDE6E3; background: color-mix(in srgb, var(--tc) 8%, #fff); } .tm h3 { display: grid; align-content: center; justify-items: center; gap: 1px; min-width: 0; margin: 0; padding: 4px 3px; background: var(--tc); color: var(--ti); font-size: 11px; font-weight: 800; line-height: 1.25; text-align: center; } .tm h3 .lgw { display: grid; place-items: center; width: 38px; height: 38px; background: #fff; border-radius: 7px; } .tm h3 span { max-width: 100%; white-space: nowrap; } .tm h3 strong { font-size: 14px; font-variant-numeric: tabular-nums; }
.tm ul { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); margin: 0; padding: 5px 0 4px; list-style: none; } .tm li { min-width: 0; text-align: center; font-size: 11.5px; font-weight: 800; line-height: 1.3; white-space: nowrap; } .tm li .pt { display: block; font-size: 12px; }
.ps { overflow-x: auto; -webkit-overflow-scrolling: touch; border-top: 1px solid #1F2A28; } .ps table { width: 100%; min-width: 620px; border-collapse: collapse; font-size: 12.5px; font-variant-numeric: tabular-nums; } .ps th { padding: 4px; background: #F4F1FB; font-size: 10.5px; font-weight: 700; color: #4B5A57; text-align: right; white-space: nowrap; } .ps td { padding: 1px 4px; border-bottom: 1px solid #E6ECEA; text-align: right; white-space: nowrap; } .ps .who { position: sticky; left: 0; z-index: 1; min-width: 128px; background: #fff; text-align: left; box-shadow: 1px 0 0 #DDE6E3; } .ps th.who { background: #F4F1FB; } .ps .who > div { display: flex; align-items: center; gap: 5px; font-size: 13px; font-weight: 800; line-height: 1.2; } .ps .who em { flex: none; width: 17px; font-style: normal; text-align: center; color: #5F6E6B; } .ps .who small { display: block; font-size: 10px; font-weight: 600; color: #5F6E6B; } .ps .fc { flex: none; width: 28px; }
.ps:not(.all) tr:nth-child(n+11) { display: none; } .ps thead tr { display: table-row !important; } .ps-b { display: block; width: 100%; min-height: 44px; margin: 8px 0 0; border: 1.5px solid #6D28D9; border-radius: 12px; background: #fff; color: #4C1D95; font: inherit; font-size: 14px; font-weight: 800; cursor: pointer; }
.vd { display: flex; gap: 10px; margin: 0 -12px; padding: 0 12px 4px; overflow-x: auto; -webkit-overflow-scrolling: touch; list-style: none; } .vd li { flex: none; width: 148px; } .vd a { display: block; color: inherit; text-decoration: none; } .vd img { display: block; width: 148px; height: 83px; object-fit: cover; background: #111; border-radius: 6px; } .vd b { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; margin-top: 4px; font-size: 12px; font-weight: 700; line-height: 1.4; } .vd small { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 10.5px; font-weight: 600; color: #5F6E6B; }
.rd { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 14px; margin: 0; padding: 0; list-style: none; } .rd a { display: flex; align-items: center; min-height: 44px; border-bottom: 1px solid #DDE6E3; color: #2F56A8; font-size: 12.5px; font-weight: 800; line-height: 1.35; text-decoration: none; } .ml .src { margin-top: 16px; padding-top: 10px; border-top: 1px solid #DDE6E3; font-size: 11px; } .ml .src a { color: #2F56A8; }
@media (max-width: 359px) { .tm article { grid-template-columns: 82px minmax(0, 1fr); } .tm h3 { font-size: 10px; } .tm li { font-size: 10.5px; letter-spacing: -.04em; } .rs li { font-size: 11.5px; } }
@media (min-width: 760px) { .rs, .tm { grid-template-columns: repeat(2, minmax(0, 1fr)); } .ml-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 22px; align-items: start; } .rd { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
"""

def standing(d, rank, tot, prev, z=26):  # 10チームの順位を2列×5段に（左が1〜5位）。このページと、麻雀のひろばで同じ物。見た目は assets/blog.css の .stg
    reg = d["phase"] == "regular"; mk = lambda i, k: (lambda u: f'<u class="{"up" if u > 0 else "dn" if u < 0 else ""}">{"▲" if u > 0 else "▼" if u < 0 else ""}</u>')(prev.index(k) - i)
    return '<ol class="stg">' + "".join(f'<li{" class=on" if reg and i < SEMI else ""}><i>{i + 1}{mk(i, k)}</i>{logo(k, z)}<span>{SHORT[k]}</span>{pt(tot[k])}</li>' for i, k in enumerate(rank)) + "</ol>"
def calc(d):
    tot = {k: round(sum(p["pt"] for p in v), 1) for k, v in d["teams"].items()}; LG = [g for g in d["games"] if g["d"] == d["games"][-1]["d"]]; mv = {k: round(sum(p[2] for g in LG for p in g["p"] if p[0] == k), 1) for k in TEAM}
    return tot, sorted(tot, key=lambda k: -tot[k]), sorted(tot, key=lambda k: -(tot[k] - mv[k])), LG
def page(d):
    tot, rank, prev, LG = calc(d); ld = d["games"][-1]["d"]; reg = d["phase"] == "regular"
    P = sorted(({**p, "k": k} for k, v in d["teams"].items() for p in v), key=lambda p: -p["pt"]); yr = d["season"][:7]; ttl = f"今季のMリーグ {yr} の順位・結果・個人成績"; desc = f"Mリーグ{yr}の最新の順位と結果、次の対戦カード、40人の個人成績、選手のYouTubeの新着をまとめたページ。{day(ld)}の対局まで。"
    o = []; nx = ""
    if d["next"]:
        nd = d["next"][0]["d"]; ks = []
        for g in d["next"]:
            if g["d"] == nd: ks += [k for k in g["t"] if k not in ks]
        nx = f'<section id="next"><h2>次の対局<small>{day(nd)}</small></h2><ul class="nx">' + "".join(f'<li>{logo(k, 34)}<b>{SHORT[k]}</b>{rank.index(k) + 1}位</li>' for k in sorted(ks, key=rank.index)) + "</ul></section>"
    o.append(f'<section id="result"><h2>最新の結果<small>{day(ld)}</small></h2><div class="rs">' + "".join(f'<div><h3><b>{"AB"[g["k"]]}</b>卓<br>{g["n"]}戦</h3><ol>' + "".join(f'<li><span class="rk r{r}">{r}</span>{face(n, k, 84)}{E(n)}<small>{E(TEAM[k][0])}</small>{pt(v)}</li>' for k, n, v, r in g["p"]) + "</ol></div>" for g in sorted(LG, key=lambda g: (g["k"], g["n"]))) + "</div></section>")
    o.append(f'<div class="ml-2"><div><section id="team"><h2>チーム順位<small>{len(d["games"])}{f" / {REG}" if reg else ""}試合が終わった時点</small></h2>{standing(d, rank, tot, prev)}<p>{f"色の付いた{SEMI}位までが、セミファイナルへ進みます。" if reg else ""}▲▼は前の対局日からの上がり下がり。</p></section>{nx}</div><section id="trend"><h2>ポイントの推移</h2>{trend(d, rank)}</section></div>')
    o.append('<section id="player"><h2>個人成績<small>ポイントの順（横に動かせます）</small></h2><div class="ps" id="ps"><table><thead><tr><th class="who">選手</th><th>ポイント</th><th>試合</th><th>平均着順</th><th>1-2-3-4着</th><th>最高点</th><th>アガリ率</th><th>放銃率</th><th>リーチ率</th><th>副露率</th><th>平均打点</th></tr></thead><tbody>' + "".join(f'<tr><td class="who"><div><em>{i}</em>{face(p["name"], p["k"], 46)}<span>{E(p["name"])}<small>{E(TEAM[p["k"]][0])}</small></span></div></td><td>{pt(p["pt"])}</td><td>{p["g"]}</td><td>{p["avg"]:.2f}</td><td>{"-".join(map(str, p["r"]))}</td><td>{p["best"]:,}</td><td>{p["win"]}%</td><td>{p["deal"]}%</td><td>{p["riichi"]}%</td><td>{p["naki"]}%</td><td>{p["val"]:,}</td></tr>' for i, p in enumerate(P, 1)) + f'</tbody></table></div><button type="button" class="ps-b" onclick="document.getElementById(\'ps\').classList.add(\'all\');this.remove()">{len(P)}人全部を見る</button></section>')
    o.append('<section id="teams"><h2>チームと選手</h2><div class="tm">' + "".join(f'<article style="--tc:{TEAM[k][1]};--ti:{TEAM[k][2]}"><h3><span class="lgw">{logo(k, 34)}</span><span>{i}位 {SHORT[k]}</span><strong>{sg(tot[k])}</strong></h3><ul>' + "".join(f'<li>{face(p["name"], k, 68)}{E(p["name"])}{pt(p["pt"])}</li>' for p in sorted(d["teams"][k], key=lambda p: -p["pt"])) + "</ul></article>" for i, k in enumerate(rank, 1)) + "</div></section>")
    if d["videos"]: o.append('<section id="video"><h2>選手のYouTubeの新着<small>横に動かせます</small></h2><ul class="vd">' + "".join(f'<li><a href="https://www.youtube.com/watch?v={E(v["id"])}" target="_blank" rel="noopener"><img src="https://i.ytimg.com/vi/{E(v["id"])}/mqdefault.jpg" alt="" width="148" height="83" loading="lazy"><b>{E(v["t"])}</b><small>{int(v["at"][5:7])}/{int(v["at"][8:])}　{E("・".join(v["who"]))}</small></a></li>' for v in d["videos"]) + "</ul></section>")
    o.append('<section id="read"><h2>Mリーグの読みもの</h2><ul class="rd">' + "".join(f'<li><a href="{u}">{t}</a></li>' for u, t in (("/blog-mleague-kansen.html", "はじめてのMリーグの見方"), ("/blog-mleague-points.html", "ポイントは2回半分になる（図解）"), ("/blog-mleague-2026.html", "全チーム・選手・ルール"), ("/blog-mleaguer-keireki.html", "Mリーガーの前職・出身地"), ("/blog-mleague-yakuman.html", "Mリーグで出た役満一覧"), ("/pro/", "Mリーグ・プロの記事をすべて見る"))) + "</ul></section>")
    o.append('<p class="src">データ：<a href="https://m-league.jp/games/" target="_blank" rel="noopener">Mリーグ公式サイト</a>　動画：各選手のYouTubeチャンネル<br>まじゃすこが作っている、非公式のファンページです。チームロゴの著作権・商標権は各チームと一般社団法人Mリーグ機構に帰属します。選手の絵は、まじゃすこが作ったイラストです。<a href="/contact.html">修正や削除のご依頼</a>には速やかに対応します。</p>')
    n = open(os.path.join(ROOT, "news", "index.html"), encoding="utf-8").read(); head, rest = n.split("</head>", 1); a, b = rest.split('<nav class="cat-nav"', 1)[0], rest[rest.index('<div class="app-banner">'):]
    for x, y in (("お知らせ | まじゃすこ / majasco", f"{ttl} | まじゃすこ"), ("https://majasco.jp/news/\"", "https://majasco.jp/mleague/\"")): head = head.replace(x, y)
    head = re.sub(r'((?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m.group(1) + E(desc), head); ld_ = json.dumps({"@context": "https://schema.org", "@type": "WebPage", "name": ttl, "url": "https://majasco.jp/mleague/", "dateModified": d["at"], "description": desc}, ensure_ascii=False)
    hero = f'<section class="blog-hero hero-pro hero-ml"><div class="hero-txt"><nav class="crumbs"><a href="/">トップ</a> ＞ <a href="/blog.html">麻雀のひろば</a> ＞ 今季のMリーグ</nav><h1>今季のMリーグ</h1><p>{E(d["season"])}・{day(ld)}の対局まで</p></div></section>'
    h = head + f'<style>{CSS}</style>\n<script type="application/ld+json">{ld_}</script>\n</head>' + a + hero + '\n<main class="ml">\n' + "\n".join(o) + "\n</main>\n" + b; assert "https://majasco.jp/mleague/" in h and "お知らせ |" not in h; wr(OUT, h)
    m = os.path.join(ROOT, "sitemap.xml"); s = open(m, encoding="utf-8").read(); L = f"    <loc>https://majasco.jp/mleague/</loc>\n    <lastmod>{d['at']}</lastmod>\n"
    s = re.sub(r"    <loc>https://majasco\.jp/mleague/</loc>\n    <lastmod>.*?</lastmod>\n", L, s) if "majasco.jp/mleague/<" in s else s.replace("</urlset>", f"  <url>\n{L}    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>"); open(m, "w", encoding="utf-8", newline="").write(s); print(f"/mleague/ {len(h) // 1024}KB・{len(d['games'])}試合・動画{len(d['videos'])}本・{ld}まで")
# 麻雀のひろば（blog.html）の一番上の「今季のMリーグ」。<!-- ml-now --> と <!-- /ml-now --> の間を書き直す
def gate(d):
    tot, rank, prev, LG = calc(d); nx = d["next"][0]["d"] if d["next"] else ""; top = sorted(((p["pt"], p["name"], k) for k, v in d["teams"].items() for p in v), reverse=True)[:5]
    h = f'<a class="hb-ml" href="/mleague/"><span class="hb-t"><b>今季のMリーグ</b><small>{day(d["games"][-1]["d"])}まで{"・次は" + day(nx) if nx else ""}</small></span>{standing(d, rank, tot, prev, 24).replace("<ol", "<span").replace("</ol>", "</span>").replace("<li", "<span").replace("</li>", "</span>")}<span class="hb-p">' + "".join(f'<span><i>{i}</i>{face(n, k, 70)}<em>{E(n)}</em>{pt(v)}</span>' for i, (v, n, k) in enumerate(top, 1)) + '</span><span class="hb-go">最新の結果・40人の成績を見る ›</span></a>'
    p = os.path.join(ROOT, "blog.html"); s = open(p, encoding="utf-8").read(); t, n = re.subn(r"(?s)(<!-- ml-now -->).*?(<!-- /ml-now -->)", lambda m: m.group(1) + h + m.group(2), s); assert n == 1; wr(p, t)
def main():
    d = rd(NOW) if "--page" in sys.argv else fetch(); page(d); gate(d)
if __name__ == "__main__": main()

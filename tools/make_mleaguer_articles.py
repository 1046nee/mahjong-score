# -*- coding: utf-8 -*-
"""Mリーガーの記事を、投稿画像と同じデータから作る（2026-12-22 ユーザーの依頼「作った画像や投稿から、記事にまとめられるものは全部記事に」）。
  nenrei  → blog-mleaguer-nenrei.html   年齢・誕生日（mleague_teams_sheet.BIRTH）
  imyou   → blog-mleaguer-imyou.html    異名（mleague_nickname_sheet.NICK）
  yakuman → blog-mleague-yakuman.html   役満の全記録（data/mleague_yakuman.json）
  keireki → blog-mleaguer-keireki.html  前職・出身地・プロ歴（mleague_otherface_sheet.SECT・data/mleague_career.json）
顔は3Dのキャラ（非公開の素材 3d/bust → 公開用に小さくした assets/mlp/<id>.webp）。色はチームの色。**公式のロゴ・宣材写真は使わない**。
実行: python3.13 tools/make_mleaguer_articles.py [nenrei …]  → このあと docs/blog-spec.md「記事の追加手順」（サムネ・BLOG_POSTS・blog_cats・build_post_lists・ルビ・表・OGP）
シーズンやデータが変わったら、データの方を直してもう一度動かす（HTMLを手で直さない）。
"""
import datetime as dt, html as H, json, os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mleague_teams_sheet as MT, mleague_nickname_sheet as NK, mleague_otherface_sheet as OF  # noqa: E402
from bust import _roster, bust, D3  # noqa: E402
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = "https://majasco.jp"; PUB = "2026-12-22"; TODAY = dt.date(2026, 12, 22)
CAR = json.load(open(os.path.join(ROOT, "tools/data/mleague_career.json"), encoding="utf-8")); CP = {p["name"]: p for p in CAR["players"]}
YK = json.load(open(os.path.join(ROOT, "tools/data/mleague_yakuman.json"), encoding="utf-8"))
SHORT = {"EARTH JETS": "JETS", "赤坂ドリブンズ": "ドリブンズ", "EX風林火山": "風林火山", "KADOKAWAサクラナイツ": "サクラナイツ", "KONAMI麻雀格闘倶楽部": "KONAMI", "渋谷ABEMAS": "ABEMAS", "セガサミーフェニックス": "フェニックス", "TEAM RAIDEN / 雷電": "雷電", "BEAST X": "BEAST X", "U-NEXT Pirates": "Pirates"}
TEAM = {n: t for t, ps in MT.TEAMS for n, _ in ps}
INKC = {"TEAM RAIDEN / 雷電": "#1F1F1F"}
def team_of(raw):
    k = raw.replace(" ", ""); return next((t for t in SHORT if t.replace(" ", "") == k), raw)
def face(n, s=44):
    """3Dの顔。名簿にいない人は、色の丸だけ"""
    from PIL import Image
    bust(n); pid = _roster().get(n); src = os.path.join(D3, "bust", f"{pid}_trim.png") if pid else ""
    if not pid or not os.path.exists(src): return f'<span class="mp-no" style="width:{s}px;height:{s}px" aria-hidden="true"></span>'
    out = os.path.join(ROOT, "assets/mlp", f"{pid}.webp"); os.makedirs(os.path.dirname(out), exist_ok=True)
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src): m = Image.open(src).convert("RGBA"); m.thumbnail((168, 168), Image.LANCZOS); m.save(out, quality=80, method=6)
    c = MT.TCOL.get(TEAM.get(n), ("#8A9A97",))[0]
    return f'<img class="mp-f" src="/assets/mlp/{pid}.webp" alt="" width="{s}" height="{s}" loading="lazy" decoding="async" style="background:{c}22">'
def chip(t): c = MT.TCOL.get(t, ("#6B7A77",))[0]; return f'<span class="mp-t" style="background:{c};color:{INKC.get(t, "#fff")}">{SHORT.get(t, t)}</span>'
def who(n, sub="", t=None): return f'<div class="mp">{face(n)}<span><b>{n}</b>{chip(t or TEAM.get(n, ""))}{f"<small>{sub}</small>" if sub else ""}</span></div>'
def born(n): return dt.date(*map(int, MT.BIRTH[n].split("-"))) if n in MT.BIRTH else None
def age(b, d=TODAY): return d.year - b.year - ((d.month, d.day) < (b.month, b.day))
def agespan(n): b = born(n); return f'<span class="age" data-b="{b.isoformat()}">{age(b)}</span>歳'
CSS = """
.mp { display: flex; gap: 9px; align-items: center; min-width: 0; } .mp > span { min-width: 0; line-height: 1.45; } .mp b { display: block; font-size: 14px; color: #1F2A28; white-space: nowrap; } .mp b + .mp-t { margin-top: 3px; } /* チーム名は、いつも名前の下（2026-12-25 ユーザーの指定） */
.mp small { display: block; font-size: 12px; color: #5F6E6B; line-height: 1.55; }
.mp-f { flex: none; border-radius: 50%; object-fit: cover; object-position: 50% 0; } .mp-no { flex: none; display: inline-block; border-radius: 50%; background: #E4EBE9; }
.mp-t { display: inline-block; font-size: 10.5px; font-weight: 800; line-height: 1; padding: 4px 7px; border-radius: 4px; white-space: nowrap; }
.blog-post td .mp { gap: 7px; } .blog-post table td { vertical-align: middle; }
.tmh { display: flex; align-items: center; gap: 10px; margin: 26px 0 0 !important; padding: 9px 14px !important; border: 0 !important; font-size: 16px; font-weight: 900; } .tmh::before { display: none !important; }
.tml { border: 3px solid; border-top: 0; margin: 0 0 18px; } .tml > div { padding: 10px 12px; border-top: 1px solid #E6EEEB; } .tml > div:first-child { border-top: 0; }
.tml .nk { font-size: 17px; font-weight: 900; color: #1F2A28; line-height: 1.4; display: block; }
.avg { list-style: none; padding: 0 !important; } .avg li { display: grid; grid-template-columns: 108px 1fr 52px; gap: 8px; align-items: center; margin: 0 0 8px !important; font-size: 13.5px !important; line-height: 1.3 !important; font-weight: 700; } .avg i { display: block; height: 16px; } .avg em { font-style: normal; font-weight: 900; text-align: right; }
.cal { display: grid; grid-template-columns: 1fr 1fr; gap: 0 18px; margin: 0 0 18px; } .cal > div { border-top: 2px solid #177083; padding: 8px 0 14px; } .cal h3 { margin: 0 0 6px !important; font-size: 15px !important; color: #177083 !important; } .cal p { margin: 0 0 4px !important; font-size: 13.5px !important; line-height: 1.6 !important; } .cal p i { display: inline-block; width: 34px; font-style: normal; font-weight: 800; color: #5F6E6B; }
.vs2 { display: flex; align-items: center; justify-content: space-around; gap: 10px; background: #F4F7F6; padding: 18px 10px; margin: 0 0 18px; text-align: center; } .vs2 img { width: 104px; height: 104px; } .vs2 b { display: block; font-size: 15px; } .vs2 small { font-size: 12px; color: #5F6E6B; } .vs2 strong { font-size: 40px; line-height: 1.1; color: #E75620 !important; }
.yk { font-weight: 900; }
.ykl { border-top: 2px solid #177083; margin: 0 0 18px; } .ykl > div { display: flex; gap: 12px; align-items: center; padding: 10px 2px; border-bottom: 1px solid #E6EEEB; } .ykl p { margin: 0 !important; line-height: 1.6 !important; font-size: 14px !important; min-width: 0; } .ykl .yk { font-size: 17px; margin-right: 10px; color: #C92F42; } .ykl span { font-size: 12.5px; color: #5F6E6B; } .ykl .mp-t { font-size: 10.5px; color: #fff; margin-left: 7px; } .ykl small { display: block; font-size: 12.5px; color: #5F6E6B; }
 @media (max-width: 480px) { .cal { gap: 0 12px; } .vs2 img { width: 82px; height: 82px; } }
"""
AGEJS = """<script>document.querySelectorAll('.age').forEach(function(e){var b=e.dataset.b.split('-').map(Number),d=new Date();e.textContent=d.getFullYear()-b[0]-((d.getMonth()+1)*100+d.getDate()<b[1]*100+b[2]?1:0)});</script>"""      # 年齢は、見た日に合わせて数え直す
def table(head, rows, cls=""): return f'<div class="tbl-scroll"><table{f" class={cls}" if cls else ""}><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table></div>"
CTA = '<p>まじゃすこは、仲間内の麻雀のスコア記録アプリです。持ち点・返し点・順位点をMリーグと同じ（25,000点持ち・30,000点返し・ウマ10-30）にすれば、点数を入れるだけでMリーグと同じ形のポイントが出ます。</p>'
NOTE = '<p class="cap">似顔のキャラクターは、まじゃすこが作った3Dの絵です。Mリーグ・各チーム・選手の公式のものではありません。</p>'
def page(slug, short, title, desc, ans, toc, lead, body, faq, nexts, src, ctaline):
    t = open(os.path.join(ROOT, "blog-mleague-kansen.html"), encoding="utf-8").read(); url = f"{SITE}/{slug}.html"; e = H.escape; og = f"{SITE}/assets/og/{slug}.png"
    t = re.sub(r"<title>.*?</title>", f"<title>{e(title)} | まじゃすこ</title>", t); t = t.replace(f"{SITE}/blog-mleague-kansen.html", url).replace(f"{SITE}/assets/og/blog-mleague-kansen-2.png", og)
    for k in ('name="description"', 'property="og:description"', 'name="twitter:description"'): t = re.sub(rf'<meta {k} content="[^"]*">', lambda m: f'<meta {k} content="{e(desc)}">', t)
    for k in ('property="og:title"', 'name="twitter:title"'): t = re.sub(rf'<meta {k} content="[^"]*">', lambda m: f'<meta {k} content="{e(title)}">', t)
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc, "image": og, "datePublished": PUB, "dateModified": PUB, "author": {"@type": "Person", "name": "むにぃ", "url": SITE + "/about.html"}, "publisher": {"@type": "Organization", "name": "まじゃすこ", "url": SITE, "logo": {"@type": "ImageObject", "url": SITE + "/assets/favicon.png"}}, "mainEntityOfPage": url}
    old = re.search(r'<script type="application/ld\+json">(\{.*?"@type": "Article".*?)</script>', t, re.S); 
    try: o = json.loads(old.group(1)); ld["author"] = o.get("author", ld["author"]); ld["publisher"] = o.get("publisher", ld["publisher"])
    except Exception: pass
    t = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', "", t, flags=re.S)
    fl = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in faq]}
    t = t.replace('<link rel="stylesheet" href="/assets/blog.css">', f'<style>{CSS}</style>\n<link rel="stylesheet" href="/assets/blog.css">\n' + "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld, fl)), 1)
    t = re.sub(r'(<nav class="crumbs">.*?＞ )[^＞<]*</nav>', lambda m: m.group(1) + short + "</nav>", t, flags=re.S)
    i = t.index('<article class="blog-post">'); j = t.index('<div class="post-illust small"', i); k = t.index('<div class="cta-wrap">'); illust = t[j:t.index('<div class="ad-slot" data-ad="article_bottom"', j)]
    ul = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    art = f'''<article class="blog-post">
  <h1>{title}</h1>
  <p class="post-meta">{PUB.replace("-", ".")}</p>

  <figure class="eyecatch"><img src="/assets/thumbs/{slug}.webp" alt="{short}のイメージ" width="320" height="240" fetchpriority="high"></figure>

  <div class="post-ans"><p class="pa-h">この記事の結論</p>{ul(ans)}</div>
  <div class="post-toc"><b>この記事でわかること</b>{"".join(f'<a href="#{a}">{b}</a>' for a, b in toc)}</div>

  <p>{lead}</p>

  <div class="ad-slot" data-ad="article_top" style="margin:6px 0 10px"></div>

{body}

  <h2 id="faq">よくある質問</h2>
{"".join(f"  <h3>Q. {q}</h3>{chr(10)}  <p>{a}</p>{chr(10)}" for q, a in faq)}
  <h2 id="next">次に読む記事</h2>
  {ul(f'<a href="/{u}.html">{x}</a>' for u, x in nexts)}
  <p class="cap">{src}</p>
  {NOTE}

{illust}<div class="ad-slot" data-ad="article_bottom" style="margin:28px 0 0"></div>

  '''
    t = t[:i] + art + t[k:]; t = re.sub(r'(<div class="cta-wrap">\s*<p>).*?(</p>)', lambda m: m.group(1) + ctaline + m.group(2), t, count=1, flags=re.S)
    if 'class="age"' in t: t = t.replace("</body>", AGEJS + "\n</body>")
    open(os.path.join(ROOT, slug + ".html"), "w", encoding="utf-8").write(t); print(slug, len(t) // 1024, "KB")
N26, NHIS, NKAN = ("blog-mleague-2026", "Mリーグ2026-27 完全ガイド（全10チーム・40選手）"), ("blog-mleague-history", "Mリーグの歴史（年表・歴代優勝・個人賞）"), ("blog-mleague-kansen", "Mリーグ観戦ガイド（卓の見方7つ）")
NNEN, NIMY, NYAK, NKEI = ("blog-mleaguer-nenrei", "Mリーガー40人の年齢・誕生日一覧"), ("blog-mleaguer-imyou", "Mリーガー40人の異名一覧"), ("blog-mleague-yakuman", "Mリーグで出た役満の全記録"), ("blog-mleaguer-keireki", "Mリーガーの前職・出身地・プロ歴")

def nenrei():
    L = sorted((n for n in TEAM if born(n)), key=born); old, yng = L[0], L[-1]; gap = age(born(old)) - age(born(yng)); med = sum(age(born(n)) for n in L) / len(L)
    avg = sorted(((sum((TODAY - born(n)).days / 365.2425 for n, _ in ps if born(n)) / sum(1 for n, _ in ps if born(n)), t) for t, ps in MT.TEAMS), reverse=True); lo = 30
    bars = '<ul class="avg">' + "".join(f'<li><span>{SHORT[t]}</span><i style="width:{(a - lo) / (54 - lo) * 100:.0f}%;background:{MT.TCOL[t][0]}"></i><em>{a:.1f}歳</em></li>' for a, t in avg) + "</ul>"
    cal = '<div class="cal">'
    for m in range(1, 13):
        x = sorted(((born(n).day, n) for n in L if born(n).month == m)); x = x + ([("6", "黒沢咲")] if False else []); cal += f"<div><h3>{m}月（{len(x)}人）</h3>" + ("".join(f"<p><i>{d}日</i>{n}</p>" for d, n in x) or "<p>この月生まれの選手はいない</p>") + "</div>"
    cal += "</div>"; yr = defaultdict(list); [yr[born(n).year].append(n) for n in L]; same = sorted(((y, v) for y, v in yr.items() if len(v) >= 2), key=lambda q: (-len(q[1]), q[0])); big = same[0]
    gaps = sorted(((born(max(q, key=born)) - born(min(q, key=born))).days / 365.2425, t, min(q, key=born), max(q, key=born)) for t, ps in MT.TEAMS for q in [[n for n, _ in ps if born(n)]]); mx, mn = gaps[-1], gaps[0]
    dec = Counter(age(born(n)) // 10 * 10 for n in L)
    body = f'''  <h2 id="list">Mリーガーの年齢一覧（年齢順）</h2>
  <p>2026-27シーズンのMリーガーを、年上の人から順に並べました。年齢は、このページを開いた日に合わせて自動で変わります。いちばん多いのは<strong>{max(dec, key=dec.get)}代の{max(dec.values())}人</strong>です（{"、".join(f"{k}代{v}人" for k, v in sorted(dec.items()))}。{TODAY.year}年{TODAY.month}月{TODAY.day}日時点）。</p>
  {table(["選手", "年齢", "生年月日"], [[who(n), agespan(n), f"{born(n).year}年{born(n).month}月{born(n).day}日"] for n in L] + [[who("黒沢咲"), "非公表", "生まれ年は非公表"]])}

  <h2 id="gap">最年長と最年少は{gap}歳ちがう</h2>
  <div class="vs2"><div>{face(old, 104)}<b>{old}</b><small>最年長・{born(old).year}年生まれ</small></div><div><strong>{gap}</strong><br><small>歳の差</small></div><div>{face(yng, 104)}<b>{yng}</b><small>最年少・{born(yng).year}年生まれ</small></div></div>
  <p>最年長は{SHORT[TEAM[old]]}の{old}、最年少は{SHORT[TEAM[yng]]}の{yng}です。親子ほど離れた2人が、同じ卓で同じルールで戦うのもMリーグの面白さです。同じチームの中では、<strong>{SHORT[mx[1]]}の{mx[2]}と{mx[3]}</strong>が約{mx[0]:.0f}歳差でいちばん離れていて、いちばん近いのは{SHORT[mn[1]]}（最大でも約{mn[0]:.0f}歳差）です。</p>

  <h2 id="team">チームの平均年齢</h2>
  <p>いちばん高いのは<strong>{SHORT[avg[0][1]]}の{avg[0][0]:.1f}歳</strong>、いちばん低いのは<strong>{SHORT[avg[-1][1]]}の{avg[-1][0]:.1f}歳</strong>です（{TODAY.year}年{TODAY.month}月{TODAY.day}日時点。雷電は生まれ年を公表していない黒沢咲をのぞく3人の平均）。</p>
  {bars}

  <h2 id="cal">誕生日カレンダー</h2>
  <p>応援している選手の誕生日が近いか、月ごとに見てみましょう。{"・".join(f"{m}月" for m in range(1, 13) if not any(born(n).month == m for n in L))}生まれの選手は、2026-27シーズンにはいません。</p>
  {cal}

  <h2 id="same">同い年のMリーガー</h2>
  <p>いちばん多いのは<strong>{big[0]}年生まれの{len(big[1])}人</strong>（{"・".join(big[1])}）です。同い年どうしの直接対決は、観戦の楽しみになります。</p>
  {table(["生まれた年", "選手"], [[f"{y}年", "・".join(v)] for y, v in sorted(same)])}'''.replace("同い年どうし", "同い年同士")
    page("blog-mleaguer-nenrei", "Mリーガーの年齢・誕生日", f"【2026-27】Mリーガー40人の年齢・誕生日一覧｜最年長と最年少は{gap}歳差", f"Mリーガー40人の年齢を年上から順に一覧で。最年長は{old}、最年少は{yng}。チームの平均年齢ランキング、月ごとの誕生日カレンダー、同い年の選手も。",
         [f"最年長は<strong>{old}</strong>（{born(old).year}年生まれ）、最年少は<strong>{yng}</strong>（{born(yng).year}年生まれ）", f"平均は<strong>{med:.0f}歳</strong>。いちばん多いのは{max(dec, key=dec.get)}代", f"平均年齢が高いのは<strong>{SHORT[avg[0][1]]}</strong>、低いのは<strong>{SHORT[avg[-1][1]]}</strong>"],
         [("list", "年齢順の一覧"), ("gap", "最年長と最年少"), ("team", "チームの平均"), ("cal", "誕生日カレンダー"), ("same", "同い年の選手"), ("faq", "よくある質問")],
         "Mリーグには、30歳から50代半ばまでの選手が出ています。「この選手、何歳？」「誕生日はいつ？」がすぐ分かるように、2026-27シーズンの40人を年齢順の一覧と誕生日カレンダーにまとめました。", body,
         [("Mリーガーの最年長は誰ですか？", f"2026-27シーズンの最年長は{old}（{born(old).year}年{born(old).month}月{born(old).day}日生まれ）です。"), ("Mリーガーの最年少は誰ですか？", f"2026-27シーズンの最年少は{yng}（{born(yng).year}年{born(yng).month}月{born(yng).day}日生まれ）です。"), ("黒沢咲の年齢は？", "生まれ年を公表していないため、この記事でも年齢は載せていません。")],
         [NKEI, NIMY, N26, NHIS], "生年月日は、Wikipedia の各選手の記事で確かめました（2026年11月）。", "好きな選手と同じルールで、仲間と打ってみよう。")

def imyou():
    order = sorted(MT.TEAMS, key=lambda x: MT.INFO[x[0]][2]); body = '  <h2 id="list">チーム別・Mリーガーの異名一覧</h2>\n  <p>異名は、選手が入場するときや対局の節目で、実況が名前の前に付ける「二つ名」です。チームが参入した順に並べました。</p>\n'
    for t, ps in order:
        c = MT.TCOL[t][0]; body += f'  <h3 class="tmh" style="background:{c};color:{INKC.get(t, "#fff")}">{t}</h3>\n  <div class="tml" style="border-color:{c}">' + "".join(f'<div><div class="mp">{face(n, 56)}<span><span class="nk">「{NK.NICK[n][0]}」</span><b>{n}</b>{f"<small>{NK.NICK[n][1]}</small>" if NK.NICK[n][1] else ""}</span></div></div>' for n, _ in ps) + "</div>\n"
    chg = [(n, v[1]) for n, v in NK.NICK.items() if "前は" in v[1]]
    body += f'''
  <h2 id="words">異名によく出てくる言葉</h2>
  <p>並べてみると、同じ言葉が何度も使われています。いちばん多いのは<strong>「麻雀」の5人</strong>、次が<strong>「卓上の」の4人</strong>。「卓上の」は、麻雀卓を舞台に見立てた言い方です。</p>
  {table(["言葉", "異名"], [[f"「{w}」", x] for w, x in NK.WORDS])}

  <h2 id="change">異名が変わった選手</h2>
  <p>異名はずっと同じとは限りません。はっきり変わったことが分かっているのは、次の{len(chg)}人です。</p>
  {table(["選手", "今の異名", "変わり方"], [[who(n), f"「{NK.NICK[n][0]}」", x] for n, x in chg])}

  <h2 id="play">仲間内でも、異名を付けてみよう</h2>
  <p>異名は、仲間内の麻雀でも盛り上がります。コツは「打ち方の特徴＋強そうな言葉」の組み合わせです。リーチが多い人なら「直線番長」、鳴きが多い人なら「副露の貴公子」のように、その人らしさが伝わると、名前を呼ぶたびに笑いが起きます。</p>
  {CTA}'''
    page("blog-mleaguer-imyou", "Mリーガーの異名", "【40人全員】Mリーガーの異名一覧｜「卓上の魔術師」は誰？二つ名をチーム別に", "Mリーガー40人の異名（キャッチフレーズ）をチーム別に全員分。「魔王」「最速最強」「卓上の舞姫」は誰の異名？変わった異名と、よく使われる言葉もまとめました。",
         ["「卓上の魔術師」は<strong>園田賢</strong>、「魔王」は<strong>佐々木寿人</strong>、「最速最強」は<strong>多井隆晴</strong>", "よく使われる言葉は<strong>「麻雀」が5人・「卓上の」が4人</strong>", "異名は変わることがある。萩原聖人は2025年10月から<strong>「R･M･O!」</strong>"],
         [("list", "チーム別の一覧"), ("words", "よく出てくる言葉"), ("change", "変わった異名"), ("play", "仲間内で付ける"), ("faq", "よくある質問")],
         "「卓上の魔術師・園田賢！」。Mリーグの中継を見ていると、選手の名前の前に付く異名が気になってきます。2026-27シーズンの40人全員の異名を、チームごとに並べました。", body,
         [("「卓上の魔術師」は誰の異名ですか？", "赤坂ドリブンズの園田賢の異名です。"), ("「魔王」と呼ばれているMリーガーは誰ですか？", "KONAMI麻雀格闘倶楽部の佐々木寿人です。「麻雀攻めダルマ」とも呼ばれます。"), ("異名は誰が決めているのですか？", "決め方は公表されていません。タイトル戦の紹介や漫画から広まった異名もあり、瀬戸熊直樹の「卓上の暴君」は、片山まさゆきの漫画の表現が始まりとされています。")],
         [NNEN, NKEI, NKAN, N26], "異名は、Wikipedia の各選手の記事の「キャッチフレーズ」、キンマWeb の雀士名鑑、2026-27シーズン版の異名のまとめで確かめました（2026年12月20日時点）。", "仲間に異名を付けたら、対局の結果もまじゃすこに残そう。")

def yakuman():
    nm = lambda y: y["yaku"].replace("（単騎）", ""); C = Counter(map(nm, YK)); W = Counter(y["win"][0] for y in YK); LO = Counter(y["lose"][0] for y in YK if y["lose"]); ts = sum(1 for y in YK if not y["lose"]); n = len(YK); S = Counter(y["season"] for y in YK)
    rk = Counter(next(r["rank"] for r in y["result"] if r["name"] == y["win"][0]) for y in YK); topw = W.most_common(); two = [(a, b) for a, b in topw if b >= 2]; full = lambda y: next(r for r in y["result"] if r["name"] == y["win"][0])
    seas = ""; 
    for s in sorted(S):
        seas += f'  <h3>{s}シーズン（{S[s]}回）</h3>\n  <div class="ykl">' + "".join(f'<div>{face(y["win"][0], 52)}<p><b class="yk">{y["yaku"]}</b><span>{y["date"].replace("/", ".")}{"・" + y["series"] if y["series"] != "レギュラー" else ""}</span><br><b>{y["win"][0]}</b>{chip(team_of(full(y)["team"]))}<small>{("ロン（" + y["lose"][0] + "から）") if y["lose"] else "ツモ"}・{y["kyoku"]}・その試合は{full(y)["rank"]}着（{full(y)["point"]:+.1f}）</small></p></div>' for y in YK if y["season"] == s) + "</div>\n"
    import mleague_yakuman_sheet as YS
    body = f'''  <h2 id="count">どの役満が、何回出た？</h2>
  <p>2018年の開幕から、記録に残っている役満は<strong>{n}回</strong>。出たのは{len(C)}種類だけで、<strong>{C.most_common(1)[0][0]}が{C.most_common(1)[0][1]}回</strong>と半分以上を占めます。</p>
  {table(["役満", "回数", "割合"], [[k, f"{v}回", f"{v / n * 100:.0f}%"] for k, v in C.most_common()])}
  <p>ツモが{ts}回、ロンが{n - ts}回です。役満をアガった試合の着順は1着が{rk[1]}回で、<strong>{n}回のうち{n - rk[1]}回は、役満をアガってもトップを取れていません</strong>。役満でも試合が決まらないことがあるのが、Mリーグの厳しさです。</p>

  <h2 id="who">いちばん役満をアガった選手</h2>
  <p>2回以上アガったことがあるのは{len(two)}人です。</p>
  {table(["選手", "回数", "役満"], [[who(a, t=team_of(next(full(y)["team"] for y in reversed(YK) if y["win"][0] == a))), f"{b}回", "・".join(nm(y) for y in YK if y["win"][0] == a)] for a, b in two])}
  <p class="cap">チームは、最後に役満をアガったときの所属です。</p>

  <h2 id="all">全{n}回の記録（シーズン別）</h2>
{seas}
  <h2 id="tenpai">テンパイまで行った、幻の役満</h2>
  <p>アガりには届かなかったものの、めずらしい役満をテンパイした場面もありました。</p>
  {table(["日付", "選手", "役満", "局"], [[d.replace("/", "."), p, y, k] for d, p, y, k in YS.TENPAI])}

  <h2 id="home">仲間内で役満が出たら</h2>
  <p>役満は、プロの舞台でも1シーズンに数回。仲間内で出たら、一生の思い出です。いつ・誰が・何の役満をアガったかは、その場で残しておかないと忘れてしまいます。まじゃすこなら試合の結果と一緒に日付が残るので、あとから「あの日の1着」をすぐ見つけられます。役満の種類は「<a href="/blog-yaku-ichiran.html">役一覧</a>」、出やすさは「<a href="/blog-yaku-ranking.html">役の出やすさランキング</a>」で確かめられます。</p>'''
    body = body.replace("アガり方", "アガリ方").replace("アガりには", "アガリには")
    page("blog-mleague-yakuman", "Mリーグの役満一覧", f"【全{n}回】Mリーグで出た役満一覧｜誰が・いつ・何の役満をアガった？", f"Mリーグで出た役満{n}回を、日付・役・アガった選手・振り込んだ選手・その試合の着順まで全部一覧に。いちばん多い役満と、2回以上アガった選手も。",
         [f"2018年の開幕から<strong>{n}回</strong>（2026年12月11日時点）", f"いちばん多いのは<strong>{C.most_common(1)[0][0]}の{C.most_common(1)[0][1]}回</strong>。出たのは{len(C)}種類だけ", f"最も多くアガったのは<strong>{'・'.join(a for a, b in topw if b == topw[0][1])}の{topw[0][1]}回</strong>"],
         [("count", "役満ごとの回数"), ("who", "多くアガった選手"), ("all", "全記録"), ("tenpai", "幻の役満"), ("home", "仲間内で出たら"), ("faq", "よくある質問")],
         "Mリーグでは、どんな役満が、何回出ているのでしょう。開幕した2018年から2026年12月11日までの記録を全部集め、その試合の最終順位と合わせて一覧にしました。", body,
         [("Mリーグでいちばん多く出ている役満は？", f"{C.most_common(1)[0][0]}です。{n}回のうち{C.most_common(1)[0][1]}回を占めます（2026年12月11日時点）。"), ("Mリーグで天和や九蓮宝燈は出ましたか？", f"この記録の中にはありません。出ているのは{'・'.join(C)}の{len(C)}種類です。"), ("役満をアガれば必ずトップになりますか？", f"いいえ。{n}回のうち{n - rk[1]}回は、2着以下で終わっています。")],
         [("blog-yakuman-rules", "役満のルールの違い（ダブル役満・複合・パオ）"), ("blog-yaku-ranking", "役の出やすさランキング"), NHIS, NKAN], "役満の一覧は Wikipedia「Mリーグ」の「役満」の表、試合の最終順位とポイントは Mリーグ公式サイトの成績データと突き合わせました（2026年12月11日時点）。それより後に出た役満は入っていません。", "役満が出た日の結果も、まじゃすこに残しておこう。")

def keireki():
    P = [p for p in CAR["players"]]; pref = defaultdict(list); [pref[p["pref"]].append(p["name"]) for p in P if p.get("pref")]; pr = sorted(pref.items(), key=lambda q: (-len(q[1]), q[0])); Y = sorted((p for p in P if p["pro_year"]), key=lambda p: (p["pro_year"], p["name"]))
    wait = sorted(((p["draft_year"] - p["pro_year"], p) for p in Y), key=lambda q: -q[0]); fast = [p["name"] for w_, p in wait if w_ <= 1]; ag = sorted(((p["pro_year"] - born(p["name"]).year, p["name"]) for p in Y if born(p["name"]))); d18 = sum(1 for p in P if p["draft_year"] == 2018)
    sect = ""; ids = ["job", "ent", "shop", "net", "comic"]
    leads = ["医師免許を持つ人、プラントを設計していた人、証券マン。プロ一本になる前の仕事は、びっくりするほどばらばらです。", "俳優・声優・将棋の棋士など、麻雀のほかにも名前を知られている選手たちです。", "若いうちに、自分で麻雀店を始めた選手もいます。", "オンライン麻雀「天鳳」で名を上げてから、リアルの舞台に来た選手です。天鳳位は、天鳳でいちばん上の段位です。", "その人生や打ち方が、作品になった選手です。"]
    for (h, c, ps), i, l in zip(OF.SECT, ids, leads): h = h.replace("ネット麻雀の頂点", "ネット麻雀で名を上げた"); sect += f'  <h2 id="{i}">{h}</h2>\n  <p>{l}</p>\n  {table(["選手", "経歴"], [[who(n), f"<b>{a}</b><br>{b}"] for n, a, b in ps])}\n\n'
    body = sect + f'''  <h2 id="pref">出身地がいちばん多いのは{pr[0][0]}</h2>
  <p>40人の出身地は{len(pr)}の都道府県など。いちばん多いのは<strong>{pr[0][0]}の{len(pr[0][1])}人</strong>です。地元の選手がいるか、探してみてください。</p>
  {table(["出身地", "選手"], [[f"{k}（{len(v)}人）", "・".join(v)] for k, v in pr])}

  <h2 id="pro">プロになってから、Mリーガーになるまで</h2>
  <p>プロ入りからMリーガーになるまでがいちばん長かったのは<strong>{wait[0][1]["name"]}の{wait[0][0]}年</strong>（{wait[0][1]["pro_year"]}年→{wait[0][1]["draft_year"]}年）。{f"反対に{'・'.join(fast)}は、1年以内にMリーガーになっています。" if fast else ""}Mリーグが始まったのは2018年なので、それより前からの選手は開幕を待っていた年数も入ります。</p>
  {table(["選手", "プロ入り", "Mリーガーに", "かかった年"], [[who(p["name"]), f'{p["pro_year"]}年', f'{p["draft_year"]}年', f"{w_}年"] for w_, p in wait])}
  <p class="cap">仲林圭は、プロ入りの年が確かめられなかったので入れていません。</p>

  <h2 id="school">出身大学</h2>
  {table(["大学", "選手"], [[re.sub(r"（.*", "", x), re.search(r"（(.*)）", x).group(1)] for x in OF.SCHOOL.split("／")])}
  <p>会社員をしながら、お店をやりながら、芸能の仕事をしながら。Mリーガーの経歴を見ると、麻雀は何歳からでも、何をしながらでも続けられる遊びだと分かります。</p>
  {CTA}'''
    page("blog-mleaguer-keireki", "Mリーガーの前職・出身地", "【40選手】Mリーガーの前職・出身地・大学まとめ｜元医師・元証券マン・乃木坂46", "Mリーガーの前の仕事、本業、出身地、出身大学、プロ入りからMリーガーになるまでの年数を一覧に。元内科医、元証券マン、将棋の棋士、俳優など、意外な経歴も。",
         ["前職は<strong>内科の勤務医・証券マン・プラント設計</strong>など。会社員のまま続ける選手も", f"出身地は<strong>{pr[0][0]}がいちばん多く{len(pr[0][1])}人</strong>", f"プロ入りからMリーガーまで最長は<strong>{wait[0][1]['name']}の{wait[0][0]}年</strong>"],
         [("job", "前の仕事"), ("ent", "芸能・別の勝負"), ("shop", "お店を開いた"), ("net", "ネット麻雀"), ("pref", "出身地"), ("pro", "プロ入りの年"), ("school", "出身大学"), ("faq", "よくある質問")],
         "Mリーガーは、麻雀プロになる前に何をしていたのでしょう。前の仕事・本業・出身地・大学・プロ入りの年を、2026-27シーズンの選手でまとめました。", body,
         [("Mリーガーに医師はいますか？", "赤坂ドリブンズの渡辺太は医師免許を持ち、北海道の病院の内科に勤めていました。"), ("Mリーガーに将棋の棋士はいますか？", "BEAST Xの鈴木大介は、将棋と麻雀の両方のプロです。"), ("会社員のままMリーガーになれますか？", "なれます。KADOKAWAサクラナイツの尻無濱航は、外資系メーカーの営業の仕事を続けながら出場しています。")],
         [NNEN, NIMY, ("blog-mahjong-pro", "麻雀プロになるには"), N26], f"経歴は Wikipedia の各選手の記事（2026年12月11日）、出身地・プロ入り・ドラフトの年は Mリーグ公式サイト・Wikipedia・キンマWeb の雀士名鑑（2026年12月16日）で確かめました。経歴のすべてを載せたものではありません。", "麻雀は、仕事をしながらでも楽しめる。仲間との結果はまじゃすこに。")

if __name__ == "__main__":
    F = dict(nenrei=nenrei, imyou=imyou, yakuman=yakuman, keireki=keireki)
    for k in sys.argv[1:] or F: F[k]()

# -*- coding: utf-8 -*-
"""台本（18本）を、ユーザーが読む1枚のページにする。**台本を直したら、作り直して同じリンクに出し直す**（リンクは docs/video-ideas.md）。
  python3 tools/b3d/daihon.py --naga suwaru hai sekai tabi shukei yoru sanma yusho jouken --json 長さ.json      … 場面ごとの秒（VOICEVOX がいる。tenbo も入れる）
  python3 tools/b3d/daihon_page.py 長さ.json 出力.html
"""
import base64, html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daihon as d
import jansou_voice as JV
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "tiles3d"); e = html.escape
LIST = [("beam", "z7"), ("kiroku", "p5"), ("paihen", "m1"), ("jansohen", "z1"), ("shukei", "p8"), ("chip", "p9"), ("tabi", "s1"), ("sekai", "z4"), ("suwaru", "z2"), ("yurai", "p1"), ("densetsu", "s8"), ("hai", "z5"), ("tenbo", "s2"), ("shinka", "z6"), ("yoru", "z3"), ("sanma", "p3"), ("yusho", "z7"), ("jouken", "m4")]      # 並び＝作る順。牌は中身に合わせた目印
WHY = dict(beam="新しい台本です。3Dは、この台本がOKになってから作ります。もらえる時・親の点数・白がいつまで間に合うかは、調べても決まりが1つに決まらなかったので、「先に決める」と言っています", kiroku="いったん、なし", paihen="見本を送りました。題は「麻雀牌が直してきた／困りごと4つ」。最後は、牌になった4人（紙は倒れる・竹・くるくる回る・上下が直ってニッコリ）", jansohen="見本を送りました。題は「雀荘は、100年で／4回生まれ変わった」",
    chip="見本を送りました。題は「点数は4位。でも／チップは1位」。ツモはロンの3倍もらえる場面を足しました",
yurai="見本を送りました。題は「萬子・筒子・索子は／全部、お金」。終わりは、牌をコレクションしながら対局を記録できる、という説明です", densetsu="23番の続きの案です。中国で広まっている伝説で、証拠はないと最後に言います", suwaru="見本を送りました。題は「急に麻雀に誘われたら見る動画／やること7つ」。始まりは、友達からの通知です", hai="粉の中身と、固まるわけ、磁石の2つの仕事を足しました", tenbo="重さ、電気、電波の順に、困りごとが次の方法を生みます", shinka="不便、変えたこと、しくみ、の順にくり返します。年は、食い違う所を「ごろ」にしています", sekai="見本を送りました。題は「世界の麻雀／ルールの違い7か所」。世界麻雀の紹介と、国をこえた記録の場面を足しました。今、3Dを描いています", tabi="見本を送りました。題は「麻雀が日本に来るまで／400年の旅」。新しい台本は、一索から飛び出した鳥が、全部の場面を飛んで案内します。今、3Dを描いています", shukei="見本を送りました。題は「麻雀の集計係／あるある8つ」", yoru="後回し。コメントで答えたくなる終わり方です", sanma="後回し。困りごとは、三麻の点数計算です", yusho="後回し。数字は、計算して確かめた物です", jouken="後回し。今のアプリの画面だけで作れます")
KIND = lambda k, s: ("end", "締め") if k == "ap_end" else ("app", "アプリの画面") if k.startswith("ap_") else ("ng", "困りごと") if s["ng"] else ("", "")
R = json.load(open(sys.argv[1])); img = lambda t: "data:image/webp;base64," + base64.b64encode(open(os.path.join(ROOT, t + ".webp"), "rb").read()).decode()
NAME = dict(kawaru="早がわり", hiraku="中を開く", kazu="数の約束", modoru="もどる")
def nobi(x):
    q = x.get("nobi")
    return '<dl>' + "".join(f"<dt>{v}</dt><dd>{e(q[k])}</dd>" for k, v in NAME.items()) + '</dl>' if q else ""
nav, body = [], []
for n, tile in LIST:
    x = d.D[n]; sec = R[n]; T = sum(sec.values())
    nav.append(f'<a href="#{n}"><img src="{img(tile)}" alt=""><b>{e(x["title"])}</b><span>{T:.0f}秒</span></a>')
    strip = "".join(f'<i class="{KIND(s["key"], s)[0]}" style="flex-grow:{sec[s["key"]]}">{k}</i>' for k, s in enumerate(x["scenes"], 1)); rows = []
    for k, s in enumerate(x["scenes"], 1):
        c, tag = KIND(s["key"], s); say = "麻雀のスコア記録アプリは、まじゃすこで。（全部の動画に共通）" if s["key"] == "ap_end" else s["say"]
        bub = "".join(f"<q>{e(b)}</q>" for _, b in s["bub"]); note = x.get("note", {}).get(s["key"], "")
        rows.append(f'<li class="{c}"><em>{k}</em><div><p class="say">{e(JV.disp(say))}{bub}</p>{f"<small>{tag}</small>" if tag else ""}</div><p class="pic">{e(s["pic"])}{f"<small>小さく出す字「{e(note)}」</small>" if note else ""}</p><p class="fun">{e(s["fun"])}</p></li>')
    body.append(f'''<section id="{n}"><header><img src="{img(tile)}" alt=""><div><h2>{x["no"]}　{e(x["title"])}</h2><p class="core">{e(x["core"])}</p></div><p class="sec"><b>{T:.0f}</b>秒</p></header>
<p class="meta">見せる相手は、{e(x["to"])}。{e(WHY[n])}。</p>{nobi(x)}<div class="strip" aria-hidden="true">{strip}</div>
<div class="head"><span></span><span>声</span><span>絵</span><span>遊び</span></div><ol>{"".join(rows)}</ol></section>''')
CSS = """
:root{color-scheme:light dark;--bg:light-dark(#f3f8f8,#0d1f24);--ink:light-dark(#14333a,#e6f1f1);--sub:light-dark(#4b6a70,#9fbcc0);--line:light-dark(#cfe0e1,#24434a);--taku:light-dark(#0e5b69,#0a3f49);--main:light-dark(#177083,#5cc0cf);--soft:light-dark(#dcecec,#17363d);--ng:light-dark(#b8323f,#ff8f97);--app:light-dark(#9a6a00,#ffcf5c)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:16px}
body{background:var(--bg);color:var(--ink);font:16px/1.7 "Noto Sans JP",sans-serif;overflow-x:clip}
h1,h2,p,ol{margin:0;padding:0}a{color:inherit}a:focus-visible{outline:3px solid #ffc93c;outline-offset:4px;border-radius:6px}
.top{background:var(--taku);color:#fff;margin-top:calc(-1*env(safe-area-inset-top,0px));padding-top:calc(env(safe-area-inset-top,0px) + clamp(28px,5vw,64px));padding-bottom:clamp(24px,4vw,48px)}
.top,.wrap{padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.in{max-width:1180px;margin-inline:auto}h1{font-size:clamp(32px,6vw,52px);font-weight:900;line-height:1.15}.lead{max-width:38em;margin-top:12px;color:#d6ecee}
nav{display:grid;grid-template-columns:repeat(9,minmax(0,1fr));gap:12px;margin-top:clamp(24px,4vw,44px);align-items:start}
nav a{text-decoration:none;display:grid;justify-items:center;text-align:center;gap:4px}nav img{width:min(100%,84px);height:auto;filter:drop-shadow(0 6px 0 #0004)}nav b{font-size:13px;line-height:1.45;margin-top:8px;word-break:auto-phrase}nav span,.sec b{font-family:"Barlow Condensed","Noto Sans JP",sans-serif}nav span{color:#ffd76a;font-size:18px;font-weight:700}
section{padding-block:clamp(36px,5vw,72px);border-bottom:1px solid var(--line)}
header{display:flex;gap:18px;align-items:center}header img{width:64px;height:auto;flex:none}header div{flex:1}h2{font-size:clamp(22px,3.4vw,32px);font-weight:900;line-height:1.3;word-break:auto-phrase}.core{color:var(--main);font-weight:700}
.sec{flex:none;color:var(--sub)}.sec b{font-size:clamp(40px,6vw,60px);line-height:1;color:var(--ink);font-weight:700}.meta{margin-top:12px;color:var(--sub);max-width:44em}
.strip{display:flex;gap:2px;margin-top:20px}.strip i{flex-basis:0;font:600 13px/28px "Barlow Condensed",sans-serif;text-align:center;background:var(--soft);color:var(--sub);overflow:hidden}
.strip .ng{background:var(--ng)}.strip .app{background:var(--app)}.strip .end{background:var(--main)}.strip :is(.ng,.app,.end){color:var(--bg)}
.head,li{display:grid;grid-template-columns:34px minmax(0,1.15fr) minmax(0,1.5fr) minmax(0,1.05fr);gap:6px 20px}.head{margin-top:26px;color:var(--sub);font-size:14px;font-weight:700}
ol{list-style:none}li{padding-block:13px;border-top:1px solid var(--line)}em{font:700 20px/1.5 "Barlow Condensed",sans-serif;color:var(--sub)}.say{font-weight:700;font-size:17px;line-height:1.6}.pic,.fun{font-size:15px}.fun{color:var(--main)}
q{display:block;font-weight:400;font-size:15px;color:var(--sub)}small{display:block;font-size:13px;color:var(--sub);margin-top:2px}.ng em,.ng small{color:var(--ng)}.app em,.app div small{color:var(--app)}.end em,.end div small{color:var(--main)}small{font-weight:700}.pic small{font-weight:400}
dl{display:grid;grid-template-columns:auto minmax(0,1fr);gap:4px 16px;margin:16px 0 0;font-size:15px}dt{font-weight:700;color:var(--main)}dd{margin:0}
footer{padding-block:32px 56px;color:var(--sub);font-size:14px}
@media(max-width:820px){nav{grid-template-columns:repeat(3,minmax(0,1fr));gap:22px 12px}nav img{width:62px}.head{display:none}ol{margin-top:20px}li{grid-template-columns:30px minmax(0,1fr)}.pic,.fun{grid-column:2}.fun::before{content:"遊び　";font-weight:700}.strip i{font-size:0}header img{width:48px}header{gap:12px}}
"""
out = f'''<title>動画の台本</title>
<meta name="claude:search" content="まだ動きを作っていないショート動画の台本を、18本ならべたページ。1本ごとに、場面の番号・声・絵・遊びが並び、場面の長さが帯で分かる。上の麻雀牌を押すと、その台本へ飛ぶ。台本、絵コンテ、構成案。">
<meta name="claude:viewport-fit-sides" content="cover">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Noto+Sans+JP:wght@400;700;900&display=swap" rel="stylesheet">
<style>{CSS}</style>
<div class="top"><div class="in"><h1>動画の台本、18本</h1><p class="lead">いちばん始めが、新しい「中ビーム」です。3番目から10番目の8本は、音つきの見本を送った台本です（2027年1月2日の版）。直したい所は「雀荘の変遷の7番」のように、題と番号で教えてください。</p><nav>{"".join(nav)}</nav></div></div>
<main class="wrap"><div class="in">{"".join(body)}<footer>秒数は、声の道具で測った見こみ。声は 青山龍星。どの動画も、最後は共通の締めで終わります。</footer></div></main>'''
open(sys.argv[2], "w", encoding="utf-8").write(out); print(len(out) // 1024, "KB")

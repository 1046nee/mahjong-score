# -*- coding: utf-8 -*-
"""まじゃすこにつなげる投稿（Xの投稿用。2026-12-17 ユーザーの依頼「まじゃすこのアプリにつなげるものも欲しい・全部作ってみて」）。
  quiz_q   … 「2着なのに持ち点はスタートより少ない。スコアはプラス？マイナス？」（問題）
  quiz_a   … その答え（計算の式と、同じ試合のアプリの画面 howto-step-3）
  gyakuten … 素点の合計は1位なのに、総合は2位（3半荘の例）
  rules    … 同じ半荘でも、ルールでスコアはこう変わる（Mリーグと同じ・ウマ5-10・オカなし）
  gokko    … 仲間内で「Mリーグごっこ」をするやり方（チーム戦・仲間ページの通算順位）
  aruaru   … 対局のあとの集計あるある（4コマ）
スコアはアプリと同じ計算（(持ち点−返し点)÷1000＋ウマ、トップにオカ）。クイズの試合は assets/screens/howto-step-3.jpg と同じ点数（48,300・26,700・18,200・6,800）。
画面は assets/screens/ の本物の画面。スマホの枠は make_sns_v3.phone_frame（決まりどおり）。見た目は数字シリーズ（mleague_career_sheets.page）と同じ。
出力: まじゃすこ素材/x/majasco-play/<名前>.png
実行: python tools/majasco_play_posts.py [quiz_q …]（Python 3.12 以上）
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mleague_career_sheets as MC  # noqa: E402
import mleague_stats_sheets as MS  # noqa: E402
import make_sns_v3 as V3  # noqa: E402

OUT = os.path.join(MC.ROOT, "まじゃすこ素材", "x", "majasco-play")
MC.CHECKED = "2026年12月17日"
SCR = os.path.join(MC.ROOT, "assets", "screens")
MED = ["#D4A017", "#6E8CA8", "#B4C0BD", "#C92F42"]      # 着順の色（アプリと同じ）
PLUS, MINUS = "#1A237E", "#C62828"

def score(points, start=25000, ret=30000, uma=(30, 10, -10, -30)):
    """アプリと同じ: (持ち点−返し点)÷1000＋ウマ、トップにオカ（(返し−持ち)×人数÷1000）"""
    order = sorted(range(len(points)), key=lambda i: -points[i]); oka = (ret - start) * len(points) / 1000; out = [0.0] * len(points)
    for rk, i in enumerate(order): out[i] = round((points[i] - ret) / 1000 + uma[rk] + (oka if rk == 0 else 0), 1)
    return out, order
def sgn(v): return f'{"+" if v > 0 else ""}{v:.1f}'
def col(v): return PLUS if v >= 0 else MINUS

PH_CSS = """
.ph { position: relative; background: #1F2A28; box-shadow: 0 20px 40px rgba(16,40,36,.22); flex: none; }
.ph .scr { overflow: hidden; display: flex; flex-direction: column; } .ph .bar { flex: none; display: flex; justify-content: center; align-items: center; }
.ph .bar i { display: block; border-radius: 999px; background: #1F2A28; } .ph .shot { flex: none; overflow: hidden; position: relative; } .ph .shot img { display: block; width: 100%; }
"""
def phone(img, w, crop_top=0):
    body, h, strip, inner, b = V3.phone_frame(w, V3.topcolor(img), f'<img src="{V3.furl(os.path.join(SCR, img))}" style="margin-top:-{crop_top}px">', "#fff")
    return f'<div class="ph" style="width:{w}px;height:{h}px;padding:{b}px;border-radius:{round(w * V3.PH_R)}px">{body}</div>'

BASE = """
.rule { display: inline-flex; gap: 6px; flex-wrap: wrap; margin-top: 9px; } .rule span { background: #fff; border: 2px solid #177083; color: #177083; font-size: 13px; font-weight: 900; border-radius: 8px; padding: 2px 9px 3px; }
.med { display: inline-flex; width: 30px; height: 30px; border-radius: 50%; align-items: center; justify-content: center; color: #fff; font: 900 15px Montserrat; flex: none; }
.big { font-family: 'Montserrat', sans-serif; font-weight: 900; }
.cta { display: flex; align-items: center; gap: 10px; background: #fff; border: 3px solid #E75620; border-radius: 12px; padding: 10px 14px; margin-top: 10px; font-size: 15px; font-weight: 900; color: #1F2A28; }
.cta b { color: #E75620; } .cta small { display: block; font-size: 11px; font-weight: 700; color: #5C6B68; margin-top: 2px; }
"""
PTS = [48300, 26700, 18200, 6800]; NAMES = ["A", "B", "C", "D"]


# ---------------- クイズ ----------------
def quiz_q():
    rows = ""
    for k, (n, p) in enumerate(zip(NAMES, PTS)):
        hl = " hl" if n == "B" else ""
        rows += (f'<div class="qr{hl}"><span class="med" style="background:{MED[k]}">{k + 1}</span><b class="nm">{n}さん</b><span class="pt big">{p:,}<small>点</small></span>'
                 f'<span class="sc">{"？" if n == "B" else ""}</span></div>')
    css = BASE + """
.q { background: #fff; border: 3px solid #177083; border-radius: 14px; padding: 12px 16px; margin-top: 10px; }
.qr { display: flex; align-items: center; gap: 12px; padding: 8px 6px; border-bottom: 1px solid #EEF3F1; } .qr:last-child { border: 0; }
.qr.hl { background: repeating-linear-gradient(135deg, #FFF1E8 0 8px, #FFF8F3 8px 16px); border-radius: 10px; }
.nm { font-size: 22px; width: 90px; } .pt { font-size: 32px; } .pt small { font-size: 14px; font-family: 'Noto Sans JP'; margin-left: 2px; }
.sc { margin-left: auto; font-size: 54px; font-weight: 900; color: #E75620; line-height: 1; }
.ask { text-align: center; margin-top: 14px; font-size: 28px; font-weight: 900; line-height: 1.45; } .ask b { color: #E75620; }
.ch { display: flex; gap: 12px; justify-content: center; margin-top: 12px; } .ch span { font-size: 26px; font-weight: 900; border-radius: 12px; padding: 8px 26px 10px; color: #fff; }
.hint { text-align: center; font-size: 13px; font-weight: 800; color: #5C6B68; margin-top: 10px; }
"""
    body = (f'<div class="rule"><span>四麻</span><span>25,000点持ち・30,000点返し</span><span>ウマ 10-30</span></div><div class="q">{rows}</div>'
            f'<p class="ask">Bさんは<b>2着</b>。でも持ち点は<br>返しの30,000点に<b>届かない</b>26,700点。<br>Bさんのスコアは？</p>'
            f'<div class="ch"><span style="background:{PLUS}">プラス</span><span style="background:{MINUS}">マイナス</span></div><p class="hint">答えは2枚目で。リプライで予想してみて</p>')
    return MC.page("スコアクイズ　この半荘、Bさんは何点？", "麻雀の対局のあとの「スコア」は、持ち点だけでは決まらない", body, css,
                   "スコア＝(持ち点−返し点)÷1,000＋ウマ。1着にはオカ（返し点と持ち点の差×4人）も。")

def quiz_a():
    sc, order = score(PTS); rows = ""
    for k, i in enumerate(order):
        n, p, v = NAMES[i], PTS[i], sc[i]; base = (p - 30000) / 1000; uma = [30, 10, -10, -30][k]
        oka = ' <span class="ok">＋オカ20</span>' if k == 0 else ""
        rows += (f'<div class="ar{" hl" if n == "B" else ""}"><span class="med" style="background:{MED[k]}">{k + 1}</span><b class="nm">{n}</b>'
                 f'<span class="ex">({p:,}−30,000)÷1,000 ＝ <b style="color:{col(base)}">{sgn(base)}</b>　ウマ <b style="color:{col(uma)}">{sgn(uma)}</b>{oka}</span>'
                 f'<span class="v big" style="color:{col(v)}">{sgn(v)}</span></div>')
    css = BASE + PH_CSS + """
.wrap { display: flex; gap: 14px; align-items: flex-start; margin-top: 10px; } .left { flex: 1; }
.ans { background: #fff; border: 3px solid #E75620; border-radius: 14px; padding: 10px 14px; text-align: center; }
.ans p { font-size: 16px; font-weight: 900; } .ans .big { font-size: 62px; color: #1A237E; line-height: 1.05; } .ans .big small { font-size: 20px; }
.ans em { display: block; font-style: normal; font-size: 13px; font-weight: 800; color: #5C6B68; }
.list { background: #fff; border: 3px solid #177083; border-radius: 12px; padding: 4px 10px; margin-top: 10px; }
.ar { display: flex; align-items: center; gap: 8px; padding: 7px 2px; border-bottom: 1px solid #EEF3F1; } .ar:last-child { border: 0; }
.ar.hl { background: repeating-linear-gradient(135deg, #FFF1E8 0 8px, #FFF8F3 8px 16px); border-radius: 8px; }
.ar .nm { font-size: 18px; width: 18px; } .ex { flex: 1; font-size: 11.5px; font-weight: 800; color: #33403D; line-height: 1.5; } .ex b { font-family: Montserrat; }
.ok { color: #D4A017; font-weight: 900; } .ar .v { font-size: 22px; width: 76px; text-align: right; }
.cap { font-size: 11px; font-weight: 800; color: #177083; text-align: center; margin-top: 6px; }
"""
    left = (f'<div class="ans"><p>答え　Bさんは</p><div class="big">{sgn(sc[1])}<small>pts</small></div><em>持ち点は返し点より少ないけれど、2着のウマ＋10で<b>プラス</b></em></div>'
            f'<div class="list">{rows}</div>'
            f'<div class="cta"><div>この計算、<b>点数を入れるだけ</b>で<br>アプリが自動でやります<small>共有URLで、みんなのスマホに同じ結果。無料・登録なし</small></div></div>')
    body = f'<div class="wrap"><div class="left">{left}</div><div>{phone("howto-step-3.jpg", 236)}<p class="cap">同じ半荘を まじゃすこ に入れた画面</p></div></div>'
    return MC.page("答え　Bさんのスコアは +6.7", "25,000点持ち・30,000点返し・ウマ10-30（よくあるルール）のとき", body, css,
                   "スコア＝(持ち点−返し点)÷1,000＋ウマ。1着にはオカ（(30,000−25,000)×4人＝20）。4人のスコアを足すと0になる。")


# ---------------- 素点1位なのに総合2位 ----------------
G = [[80000, 12000, 5000, 3000], [15000, 34000, 18000, 33000], [17000, 33000, 32000, 18000]]
def gyakuten():
    rs = [score(g) for g in G]; tot = [round(sum(r[0][i] for r in rs), 1) for i in range(4)]; raw = [sum(g[i] for g in G) for i in range(4)]
    head = "".join(f"<th>{n}</th>" for n in NAMES)
    body_rows = ""
    for k, (g, (s_, order)) in enumerate(zip(G, rs)):
        rk = {i: r + 1 for r, i in enumerate(order)}
        body_rows += f'<tr><th>{k + 1}半荘目</th>' + "".join(f'<td><b style="color:{col(s_[i])}">{sgn(s_[i])}</b><small><i style="background:{MED[rk[i] - 1]}">{rk[i]}</i>{g[i]:,}</small></td>' for i in range(4)) + "</tr>"
    rawr = sorted(range(4), key=lambda i: -raw[i]); totr = sorted(range(4), key=lambda i: -tot[i])
    body_rows += '<tr class="raw"><th>素点の合計</th>' + "".join(f'<td><b>{raw[i]:,}</b><small>{rawr.index(i) + 1}位</small></td>' for i in range(4)) + "</tr>"
    body_rows += '<tr class="tot"><th>スコアの合計</th>' + "".join(f'<td><b style="color:{col(tot[i])}">{sgn(tot[i])}</b><small>{totr.index(i) + 1}位</small></td>' for i in range(4)) + "</tr>"
    a, b = rawr[0], totr[0]
    css = BASE + """
.hero { display: flex; gap: 10px; margin-top: 10px; } .hc { flex: 1; background: #fff; border: 3px solid var(--c); border-radius: 14px; padding: 10px 12px; text-align: center; }
.hc p { font-size: 15px; font-weight: 900; color: var(--c); } .hc .big { font-size: 46px; line-height: 1.1; color: #1F2A28; } .hc em { display: block; font-style: normal; font-size: 13px; font-weight: 800; color: #5C6B68; }
table { width: 100%; border-collapse: separate; border-spacing: 0; background: #fff; border: 3px solid #177083; border-radius: 12px; overflow: hidden; margin-top: 10px; }
th, td { padding: 6px 6px; text-align: center; border-bottom: 1px solid #EEF3F1; } thead th { background: #177083; color: #fff; font-size: 17px; }
tbody th { font-size: 13px; color: #33403D; width: 110px; } td b { display: block; font: 900 19px Montserrat; } td small { display: flex; justify-content: center; align-items: center; gap: 4px; font-size: 11px; font-weight: 800; color: #6B7A77; }
td small i { display: inline-flex; width: 16px; height: 16px; border-radius: 50%; color: #fff; font: 900 10px Montserrat; align-items: center; justify-content: center; font-style: normal; }
tr.raw { background: #F6FAF8; } tr.tot { background: repeating-linear-gradient(135deg, #FFF1E8 0 8px, #FFF8F3 8px 16px); } tr.tot b { font-size: 23px; }
.why { background: #fff; border-radius: 12px; padding: 10px 14px; margin-top: 10px; font-size: 13.5px; font-weight: 800; line-height: 1.65; } .why b { color: #E75620; }
"""
    body = (f'<div class="rule"><span>四麻・3半荘</span><span>25,000点持ち・30,000点返し</span><span>ウマ 10-30</span></div>'
            f'<div class="hero"><div class="hc" style="--c:#4261AA"><p>素点の合計 1位</p><div class="big">{NAMES[a]}さん</div><em>{raw[a]:,}点（大きなトップ1回）</em></div>'
            f'<div class="hc" style="--c:#E75620"><p>スコアの合計 1位</p><div class="big">{NAMES[b]}さん</div><em>{sgn(tot[b])}（トップ2回）</em></div></div>'
            f'<table><thead><tr><th></th>{head}</tr></thead><tbody>{body_rows}</tbody></table>'
            f'<p class="why">{NAMES[a]}さんは1半荘目に80,000点の大きなトップ。でも残りの2回はラスで、ウマ<b>−30</b>を2回。<br>'
            f'{NAMES[b]}さんは1回目こそ2着でも、そのあと<b>2回トップ</b>。ウマ＋30とオカ＋20が2回ずつ入って逆転。</p>'
            f'<div class="cta"><div>順位とウマ・オカの計算は、<b>まじゃすこ</b>が毎半荘ぜんぶ自動で<small>総合順位・素点・平均着順も、終わった瞬間にみんなのスマホに</small></div></div>')
    return MC.page("素点はダントツ1位なのに、総合は2位", "ウマとオカがあると、大きなトップ1回より、トップ2回のほうが強いことも", body, css,
                   "スコア＝(持ち点−返し点)÷1,000＋ウマ（1着+30・2着+10・3着−10・4着−30）、1着にオカ+20。数字は説明のための例。")


# ---------------- ルールでスコアはこう変わる ----------------
RULES = [("Mリーグと同じ", "25,000点持ち・30,000点返し・ウマ10-30", 25000, 30000, (30, 10, -10, -30), "#177083"),
         ("ウマを小さく", "25,000点持ち・30,000点返し・ウマ5-10", 25000, 30000, (10, 5, -5, -10), "#4261AA"),
         ("オカなし", "25,000点持ち・25,000点返し・ウマ10-20", 25000, 25000, (20, 10, -10, -20), "#E75620")]
def rules():
    cards = ""
    for lab, sub, st, rt, um, c in RULES:
        sc, order = score(PTS, st, rt, um); rows = ""
        for k, i in enumerate(order):
            rows += f'<div class="rr"><span class="med" style="background:{MED[k]}">{k + 1}</span><b>{NAMES[i]}</b><span class="v big" style="color:{col(sc[i])}">{sgn(sc[i])}</span></div>'
        gap = sc[order[0]] - sc[order[3]]
        cards += f'<div class="cy rc" style="--c:{c}"><div class="hd"><span>{lab}</span></div><p class="rs">{sub}</p><div class="rl">{rows}</div><p class="gp">1着と4着の差 <b class="big">{gap:.1f}</b></p></div>'
    pts = "".join(f'<span><i class="med" style="background:{MED[k]}">{k + 1}</i>{NAMES[k]} <b class="big">{p:,}</b>点</span>' for k, p in enumerate(PTS))
    css = BASE + """
.pts { display: flex; gap: 8px; flex-wrap: wrap; background: #fff; border-radius: 12px; padding: 8px 12px; margin-top: 10px; font-size: 14px; font-weight: 900; align-items: center; }
.pts .med { width: 22px; height: 22px; font-size: 12px; font-style: normal; margin-right: 4px; vertical-align: middle; } .pts b { font-size: 18px; } .pts > span { display: inline-flex; align-items: center; margin-right: 8px; }
.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 9px; margin-top: 10px; }
.rc .hd { font-size: 18px; } .rs { font-size: 10.5px; font-weight: 800; color: #33403D; padding: 6px 10px 0; line-height: 1.4; }
.rl { padding: 4px 10px; } .rr { display: flex; align-items: center; gap: 8px; background: #fff; border-radius: 8px; padding: 5px 8px; margin-top: 5px; } .rr b { font-size: 18px; }
.rr .med { width: 24px; height: 24px; font-size: 12px; } .rr .v { margin-left: auto; font-size: 24px; }
.gp { padding: 4px 10px 10px; font-size: 12px; font-weight: 900; color: var(--c); } .gp b { font-size: 20px; }
"""
    body = (f'<p class="pts">同じ半荘の持ち点　{pts}</p><div class="grid">{cards}</div>'
            f'<div class="cta"><div>仲間内のルールを、<b>まじゃすこ</b>に1回決めておくだけ<small>持ち点・返し点・ウマ（順位の点数で切りかえも）・チップ・焼き鳥・トビ賞まで。計算はぜんぶ自動</small></div></div>')
    return MC.page("同じ半荘でも、ルールでスコアはこんなに変わる", "持ち点がまったく同じでも、返し点とウマで1着と4着の差が40ポイントもちがう", body, css,
                   "スコア＝(持ち点−返し点)÷1,000＋ウマ、1着にオカ（(返し点−持ち点)×4人÷1,000）。")


# ---------------- Mリーグごっこ ----------------
def gokko():
    steps = [("チームを決める", "4人で1チームなど。チームの数は、1試合の人数（四麻なら4）以上"),
             ("ゲームを作るとき「チーム戦」に", "メンバーとチームを入れるだけ。同じチームどうしは同じ卓に入らない"),
             ("打つたびにスコアを入れる", "チーム順位と個人の順位が、その場でみんなのスマホに出る"),
             ("仲間ページで1年間の通算順位", "ゲームを仲間ページに入れると、通算の順位が「合計・個人戦・チーム戦」で見られる")]
    st = "".join(f'<div class="st"><span class="n big">{k + 1}</span><div><b>{a}</b><small>{b}</small></div></div>' for k, (a, b) in enumerate(steps))
    css = BASE + PH_CSS + """
.wrap { display: flex; gap: 16px; align-items: center; margin-top: 10px; } .left { flex: 1; }
.lead { background: #fff; border-radius: 12px; padding: 10px 14px; font-size: 15px; font-weight: 900; line-height: 1.6; } .lead b { color: #E75620; }
.st { display: flex; gap: 10px; align-items: flex-start; background: #fff; border: 3px solid #177083; border-radius: 12px; padding: 9px 12px; margin-top: 8px; }
.st .n { flex: none; width: 34px; height: 34px; border-radius: 50%; background: #177083; color: #fff; display: flex; align-items: center; justify-content: center; font-size: 18px; }
.st b { display: block; font-size: 17px; } .st small { display: block; font-size: 12px; font-weight: 700; color: #5C6B68; margin-top: 2px; line-height: 1.5; }
.cap { font-size: 11px; font-weight: 800; color: #177083; text-align: center; margin-top: 6px; }
"""
    left = (f'<p class="lead">Mリーグを見ていると、仲間内でも<b>チームを組んで1年戦いたく</b>なる。<br>まじゃすこなら、チーム戦の記録と通算の順位がそのままできます。</p>{st}'
            f'<div class="cta"><div><b>まじゃすこ</b>は無料・登録なし<small>majasco.jp をひらいて「ゲームを作る」から</small></div></div>')
    body = f'<div class="wrap"><div class="left">{left}</div><div>{phone("lp-rank.jpg", 250)}<p class="cap">仲間ページの通算順位（合計・個人戦・チーム戦）</p></div></div>'
    return MC.page("仲間内で「Mリーグごっこ」をするやり方", "チームを組んで、1年間の通算順位で優勝を決める。記録と計算はアプリにまかせる", body, css,
                   "画面は見本のデータ。チーム戦は四麻・三麻のどちらでも使える。")


# ---------------- 集計あるある ----------------
SVG = {
    "memo": '<svg viewBox="0 0 64 64"><rect x="12" y="6" width="40" height="52" rx="5" fill="#fff" stroke="#1F2A28" stroke-width="3"/><path d="M20 20h24M20 30h24M20 40h16" stroke="#9AA4AA" stroke-width="3" stroke-linecap="round"/><path d="M40 44l12-12 4 4-12 12-6 2z" fill="#E75620"/></svg>',
    "calc": '<svg viewBox="0 0 64 64"><rect x="14" y="4" width="36" height="56" rx="6" fill="#1F2A28"/><rect x="19" y="10" width="26" height="12" rx="2" fill="#BFE3D0"/>' + "".join(f'<rect x="{19 + (k % 3) * 9}" y="{27 + (k // 3) * 9}" width="7" height="7" rx="1.5" fill="#fff"/>' for k in range(9)) + '</svg>',
    "bad": '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="26" fill="#FDE8E8" stroke="#C92F42" stroke-width="3"/><text x="32" y="42" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="26" fill="#C92F42">±?</text></svg>',
}
def aruaru():
    koma = [("memo", "対局が終わったら", "点数をメモ帳に書く。誰の何点だっけ…", "#4261AA"),
            ("calc", "スマホの電卓で", "返し点を引いて、ウマを足して、オカは誰に…", "#16804A"),
            ("bad", "足しても0にならない", "どこかで計算がずれてる。もう一回はじめから", "#C92F42")]
    ks = "".join(f'<div class="cy k" style="--c:{c}"><div class="hd"><span class="big">{i + 1}</span><span>{t}</span></div><div class="kb"><span class="ic">{SVG[ic]}</span><p>{s}</p></div></div>' for i, (ic, t, s, c) in enumerate(koma))
    css = BASE + PH_CSS + """
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 10px; }
.k .hd { font-size: 18px; gap: 8px; } .kb { display: flex; flex-direction: column; align-items: center; padding: 12px; gap: 8px; } .ic svg { width: 96px; height: 96px; }
.kb p { font-size: 15px; font-weight: 900; text-align: center; line-height: 1.5; }
.k4 .kb { flex-direction: row; align-items: center; } .k4 .kb p { text-align: left; font-size: 15px; } .k4 .kb p b { color: #E75620; font-size: 18px; }
"""
    k4 = (f'<div class="cy k k4" style="--c:#E75620"><div class="hd"><span class="big">4</span><span>まじゃすこなら</span></div><div class="kb">{phone("howto-step-3.jpg", 120)}'
          f'<p>点数を入れるだけ。<br><b>スコアも順位も自動</b>で、<br>共有URLでみんなのスマホに。</p></div></div>')
    body = f'<div class="grid">{ks}{k4}</div><div class="cta"><div>対局のあとの集計は、<b>まじゃすこ</b>に<small>無料・登録なし。majasco.jp</small></div></div>'
    return MC.page("対局のあとの集計あるある", "楽しかった対局のあとに、いちばん時間がかかるのは…", body, css, "")


SHEETS = {"quiz_q": quiz_q, "quiz_a": quiz_a, "gyakuten": gyakuten, "rules": rules, "gokko": gokko, "aruaru": aruaru}

if __name__ == "__main__":
    MS.OUT = OUT; MS.SHEETS = SHEETS; MS.PREFIX = "majasco-"
    MS.render([a for a in sys.argv[1:] if a in SHEETS] or list(SHEETS))

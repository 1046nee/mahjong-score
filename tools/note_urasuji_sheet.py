# -*- coding: utf-8 -*-
"""Xに出す1枚: note の記事「裏スジはスジの約2.8倍当たる ― Mリーグのリーチ1,896件を牌譜集計して検証」（麻雀解析ラボ・2026-12-24・全文無料）の図解（2026-12-24 ユーザーの依頼）。
https://note.com/mahjong_kaiseki_/n/n7bf2c56439c4
- **見た目は今までの投稿と同じ**（2026-12-24 ユーザーの指定）: 地 #E6F1EC・緑の見出し帯・色枠のカード（catchy.py の .cy）・白い札・Montserrat の数字。土台は mleague_career_sheets.page()。字の大きさもそろえる（題27・カードの題16・本文11.5〜13）
- **4枚に分けず、1枚に全部まとめる**。記事の見出しの順に ①宣言牌のまわり ②待ちの形 ③巡目 ④捨て牌 ⑤2つ鳴いた人 ⑥見る順番
- 数字は全部この記事のもの。図は自分で組む（**記事の図・文章は転載しない**）。画像の中に、記事名・書いた人・「非公式の牌譜の集計」を入れる
- 3種類以上の待ち 8.7% だけは、100% から引いた数（記事に無い）
出力: まじゃすこ素材/x/note-urasuji/note-urasuji.png
実行: python3.13 tools/note_urasuji_sheet.py（Python 3.12 以上・通信でフォントを読む）
"""
import io, os, pathlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mleague_career_sheets as MC  # noqa: E402
from catchy import CENTER_JS, OVERLAP_JS  # noqa: E402

OUT = os.path.join(MC.ROOT, "まじゃすこ素材", "x", "note-urasuji")
TD = pathlib.Path(MC.ROOT, "tools", "machi_sheet", "tiles3d_front").as_uri()
MC.CHECKED = "2026年12月24日"
RED, ORG, GRN, BLU, PUR, TEAL = "#C92F42", "#E75620", "#16804A", "#4261AA", "#7B4FB0", "#177083"

def tl(c, w=24, st=""): return f'<img class="t" src="{TD}/{c}.webp" style="width:{w}px;{st}" alt="">'
def yoko(c, w=24):      # 横に倒した牌（リーチの宣言牌）
    h = round(w * 203 / 154); return f'<span class="yk" style="width:{h}px;height:{w}px"><img class="t" src="{TD}/{c}.webp" style="width:{w}px;left:{(h - w) / 2}px;top:{(w - h) / 2}px" alt=""></span>'
STICK = f'<img class="stk" src="{pathlib.Path(MC.ROOT, "assets", "tiles").as_uri()}/ct1000.svg" alt="">'
WAIT = {"両面": "#E02424", "嵌張": "#1F6FD1", "辺張": "#8E3FD0", "双碰": "#16A05A", "単騎": "#E8730C"}      # 待ち方の色（docs/image-tools.md の決まり）
def eg(nm, hand, wait): return f'<span class="e1"><span class="pill" style="--c:{WAIT[nm]}">{nm}</span>{"".join(tl(c, 20) for c in hand)}<i>▶</i>{"".join(tl(c, 20) for c in wait)}</span>'
def man(c): return f'<svg class="mn" viewBox="0 0 24 30" style="color:{c}"><circle cx="12" cy="8" r="6.6" fill="currentColor"/><path d="M1.5 30c0-9 4-13.4 10.5-13.4S22.5 21 22.5 30z" fill="currentColor"/></svg>'
def big(v, u="%", s=26, c="inherit"): return f'<b class="num" style="font-size:{s}px;color:{c}">{v}</b><small class="u" style="color:{c};font-size:{round(s * .5)}px">{u}</small>'
def card(n, c, title, right, inner, cls=""):
    return f'<div class="cy sec {cls}" style="--c:{c}"><div class="hd"><i class="no num">{n}</i><span>{title}</span><small>{right}</small></div><div class="in">{inner}</div></div>'

# ---------- 調べた対局 ----------
STRIP = (f'<div class="stp tile"><b>調べた対局</b><span class="who">{MC.face("渡辺太")}{MC.npill("渡辺太")}</span><span class="who">{MC.face("佐々木寿人")}{MC.npill("佐々木寿人")}</span>'
         f'<span>が出た <b class="num">231</b>試合・<b class="num">2,822</b>局。同じ卓の相手の<em>リーチ <b class="num">1,896</b>件</em>・<em>2つ鳴き <b class="num">704</b>件</em></span></div>')

# ---------- 1 宣言牌のまわり ----------
COL = [("p2", 2.8, GRN, "スジ"), ("p3", 6.6, ORG, "またぎスジ"), ("p4", 7.7, RED, "裏スジ"), ("p5", 0, "", ""), ("p6", 7.7, RED, "裏スジ"), ("p7", 6.6, ORG, "またぎスジ"), ("p8", 2.8, GRN, "スジ")]
def chart():
    s = ""
    for c, v, k, nm in COL:
        if not v: s += f'<div class="co dc"><p class="say">リーチ！</p>{STICK}{yoko(c, 50)}<span class="nm2">宣言牌</span></div>'; continue
        s += f'<div class="co"><p style="color:{k}">{big(v, "%", 23)}</p><i class="ba" style="height:{v * 9.4:.0f}px;background:{k}"></i>{tl(c, 50)}<span class="pill" style="--c:{k}">{nm}</span></div>'
    return f'<div class="ch tile">{s}</div>'
C1 = card(1, RED, "リーチ宣言牌の「となり」が、いちばん当たる", "5筒を切ってリーチした例。％＝その牌が待ちだった割合",
          chart() + f'''<div class="c1r"><div class="tile x28"><p>裏スジが当たる割合は<br>スジの</p><div>約<b class="num">2.8</b>倍</div></div>
<div class="tile"><p class="q">裏スジのどれかが待ちだったリーチ</p><div class="hb"><span>宣言牌が 2〜8</span><i style="width:{17.4 * 5.6:.0f}px;background:{RED}"></i>{big(17.4, "%", 17, RED)}</div><div class="hb"><span>宣言牌が 1・9</span><i style="width:{10.5 * 5.6:.0f}px;background:#DE8A95"></i>{big(10.5, "%", 17, "#B4505E")}</div></div>
<div class="tile nt"><p><b style="color:{ORG}">となり・2つとなり</b>は、まとめて危険</p><p><b style="color:{GRN}">スジ</b>も2.8%は当たる。<mark>安全牌ではない</mark></p></div></div>''', "s1")

# ---------- 2 待ちの形 ----------
C2 = card(2, BLU, "リーチの待ちは、63.4%が両面", "",
          f'''<div class="tile p2"><div class="sb"><span style="width:66.4%;background:{BLU}">待ちが2種類 {big(66.4, "%", 19)}</span><span style="width:24.9%;background:#DCE4F5;color:#2C4687">1種類 {big(24.9, "%", 15)}</span><span class="ho" style="width:8.7%;background:#C9D3D0;color:#33403D">ほか<br>{big(8.7, "%", 10)}</span></div>
<div class="eg"><p>待ちが2種類</p><div>{eg("両面", ["m3", "m4"], ["m2", "m5"])}{eg("双碰", ["m3", "m3", "m7", "m7"], ["m3", "m7"])}</div><p>待ちが1種類</p><div>{eg("嵌張", ["m3", "m5"], ["m4"])}{eg("辺張", ["m1", "m2"], ["m3"])}{eg("単騎", ["z1"], ["z1"])}</div></div></div>
<div class="tw"><div class="tile"><p>リーチした人のアガリ率</p>{big(45.8, "%", 25, BLU)}</div><div class="tile"><p>待ちが1種類だけの人も<b style="color:{ORG}">4人に1人</b>。<br><mark>現物とスジで粘る価値</mark>はある</p></div></div>''')

# ---------- 3 巡目 ----------
def river(a, b, hi, c): return '<div class="rv">' + "".join(f'<span class="{"on" if k in hi else ""}" style="--k:{c}">{tl("z5", 28)}<b class="num">{k}</b></span>' for k in range(a, b)) + "</div>"
C3 = card(3, PUR, "「早いリーチほど良い形」は、ちがった", "",
          f'''<div class="tile ju">{river(1, 7, range(1, 7), BLU)}<p><b style="color:{BLU}">6巡目まで</b><br>形の悪い待ち・単騎が多め<em style="background:{BLU}">現物とスジで粘る</em></p></div>
<div class="tile ju">{river(7, 13, range(10, 13), RED)}<p><b style="color:{RED}">10〜12巡目</b><br>両面がいちばん多い<em style="background:{RED}">両面のつもりで降りる</em></p></div>
<div class="tile why"><p>早いリーチは<b style="color:{BLU}">速さ優先</b>。10〜12巡目は<b style="color:{RED}">形を整えてから</b>リーチ</p></div>''')

# ---------- 4 捨て牌 ----------
hb = lambda nm, v, u, w, c, k=17: f'<div class="hb"><span>{nm}</span><i style="width:{w:.0f}px;background:{c}"></i>{big(v, u, k, c)}</div>'
C4 = card(4, GRN, "リーチ前の捨て牌で、分かること", "手から切った牌を見る",
          f'''<div class="tile r4"><div class="ic">{tl("z1", 21)}{tl("z5", 21)}{tl("z7", 21)}</div><div class="tx"><b>字牌を1枚も切っていないと、<em>単騎待ちが約1.7倍</em></b>{hb("ふだん", 8.3, "%", 8.3 * 10, "#7FA890", 14)}{hb("字牌0枚", 13.9, "%", 13.9 * 10, GRN, 18)}</div></div>
<div class="tile r4"><div class="ic">{tl("z6", 21)}{tl("p5r", 21, "margin-left:3px")}</div><div class="tx w"><b>リーチは平均で何巡目？</b>{hb("役牌を切っていない", 6.9, "巡目", 6.9 * 9.6, GRN)}{hb("役牌を切っている", 9.5, "巡目", 9.5 * 9.6, "#7FA890")}{hb("ドラを切ってから", 10.4, "巡目", 10.4 * 9.6, "#7FA890")}</div></div>
<div class="tile r4"><div class="ic">{tl("m9", 21)}{tl("p1", 21)}{tl("s9", 21)}</div><div class="tx"><b>最初に切った色と、待ちの色</b><p>同じだったのは3回に1回もない。<br><mark>待ちの色の読みには使えない</mark></p></div><div class="nb">{big("30.9", "%", 27, RED)}</div></div>''')

# ---------- 5 二副露 ----------
MEN = "".join(man(ORG if k < 5 else "#F6B58F" if k < 9 else "#C9D3D0") for k in range(10))
C5 = card(5, ORG, "2つ鳴いた人は、半分がテンパイ", "2副露 704件",
          f'''<div class="tile te"><div class="l"><p>2つ目を鳴いた直後<br>（平均8.4巡目）</p>{big("52.7", "%", 34, ORG)}</div><div class="r"><div class="ms">{MEN}</div><div class="br"><i style="width:50%;--k:{ORG}">テンパイ</i><i style="width:40%;--k:#D98A5E">1つ手前</i></div><p>10人なら<b style="color:{ORG}">9人</b>が、テンパイか1つ手前</p></div></div>
<table class="tb"><tr><th>鳴いた中に、役牌のポンかドラが</th><th>アガリ率</th><th>アガリの平均</th></tr><tr><td><b style="color:{RED}">見える</b>（高くてアガりやすい）</td><td>{big("39.0", "%", 19, RED)}</td><td>{big("4,470", "点", 19, RED)}</td></tr><tr><td><b style="color:{TEAL}">見えない</b>（安め。押し返す手も）</td><td>{big("31.6", "%", 19, TEAL)}</td><td>{big("4,082", "点", 19, TEAL)}</td></tr></table>
<div class="f3"><div class="tile"><p>2つ鳴いた人の<br>アガリ率</p>{big("36.9", "%", 19, ORG)}</div><div class="tile"><p>アガるまで<br>平均</p>{big("3.3", "巡以内", 19, ORG)}</div><div class="tile"><p>同じ色を2つ<br>→染め手だった</p>{big("16.9", "%", 19, ORG)}</div><div class="tile"><p>捨て牌のスジが<br>待ちだった</p>{big("15.5", "%", 19, ORG)}</div></div>''')

# ---------- 6 見る順番 ----------
L1 = [("何巡目？", f'6巡目まで<b style="color:{BLU}">粘る寄り</b>・10巡目から<b style="color:{RED}">降りる寄り</b>'), ("宣言牌は？", f'2〜8なら<b style="color:{RED}">となりと2つとなりは危険牌</b>'), ("字牌は？", "0枚なら、<b>場に出ていない字牌</b>を切らない"), ("役牌・ドラは？", "役牌を切らない早いリーチは<b>役牌を持っている</b>"), ("最初の色は？", "待ちの色の<b>手がかりにしない</b>")]
L2 = [("テンパイ？", f'<b style="color:{RED}">もうテンパイのつもり</b>で、すぐ危ない牌を止める'), ("役牌・ドラは？", "見えたら高い。見えなければ<b>押し返す手も</b>"), ("同じ色が2つ？", "それだけで<b>染め手と決めない</b>"), ("何を切る？", f'<b style="color:{GRN}">現物がいちばん</b>。スジも安全牌ではない'), ("いつ危ない？", "鳴いた<b>直後の数巡</b>をしのぐ")]
LI = lambda L: "".join(f'<li class="tile"><i class="num">{k + 1}</i><b class="k">{a}</b><span>{b}</span></li>' for k, (a, b) in enumerate(L))
C6 = card(6, TEAL, "押すか降りるか、見る順番", "記事のチェックリストを短くまとめたもの",
          f'<div class="ls"><div><h3>リーチを受けたら</h3><ul>{LI(L1)}</ul></div><div><h3>2つ鳴かれたら</h3><ul>{LI(L2)}</ul></div></div>', "s6")

SRC = f'''<div class="cta"><span class="nt2">もとの記事</span><div><b>裏スジはスジの約2.8倍当たる</b> ― Mリーグのリーチ1,896件を牌譜集計して検証<small>麻雀解析ラボ（note・全文無料）。くわしい表と解説は、記事で読めます</small></div></div>'''

CSS = """
i { font-style: normal; } mark { background: linear-gradient(transparent 58%, #FFE08A 58%); color: inherit; font-weight: 900; } img.t { display: block; flex: none; } .u { font-weight: 900; margin-left: 1px; }
.sec { margin-top: 7px; } .sec > .hd { font-size: 16.5px; padding: 4px 10px 6px 8px; line-height: 1.25; } .sec > .hd small { margin-left: auto; font-size: 10px; font-weight: 700; opacity: .95; white-space: nowrap; }
.no { flex: none; width: 21px; height: 21px; border-radius: 50%; background: #fff; color: var(--c); font-size: 13px; display: inline-flex; align-items: center; justify-content: center; }
.in { padding: 6px; } .two { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; align-items: stretch; } .two > .sec { display: flex; flex-direction: column; } .two .in { flex: 1; display: flex; flex-direction: column; gap: 5px; justify-content: space-between; }
.stp { display: flex; align-items: center; gap: 8px; margin-top: 7px; padding: 3px 12px; font-size: 12.5px; font-weight: 800; white-space: nowrap; } .stp > b { font-weight: 900; color: #177083; } .stp .num { font-size: 16px; } .stp em { font-style: normal; font-weight: 900; color: #E75620; } .who { display: inline-flex; align-items: center; gap: 4px; } .who .bu { width: 38px; height: 38px; --c: #177083; }
.s1 .in { display: grid; grid-template-columns: 1fr 266px; gap: 7px; }
.ch { display: flex; justify-content: space-between; align-items: flex-end; padding: 6px 14px 7px; } .co { display: flex; flex-direction: column; align-items: center; width: 60px; } .co p { line-height: 1; white-space: nowrap; margin-bottom: 4px; } .co .ba { width: 38px; border-radius: 6px 6px 0 0; } .co .t { margin-top: 3px; } .co .pill { margin-top: 5px; font-size: 10.5px; }
.dc { width: 72px; } .dc .say { font-size: 15px; font-weight: 900; color: #1F2A28; margin-bottom: 7px; } .stk { width: 58px; display: block; margin-bottom: 11px; } .yk { position: relative; display: block; } .yk .t { position: absolute; margin: 0; transform: rotate(90deg); } .nm2 { margin-top: 5px; font-size: 11px; font-weight: 900; line-height: 17px; }
.c1r { display: flex; flex-direction: column; gap: 5px; } .c1r .tile { padding: 4px 11px 5px; flex: auto; display: flex; flex-direction: column; justify-content: center; }
.c1r .x28 { flex-direction: row; align-items: center; justify-content: space-between; } .x28 p { font-size: 12.5px; font-weight: 900; line-height: 1.45; } .x28 div { font-size: 17px; font-weight: 900; color: #C92F42; line-height: 1; white-space: nowrap; } .x28 .num { font-size: 46px; letter-spacing: -.02em; }
.q { font-size: 11.5px; font-weight: 900; } .hb { display: flex; align-items: center; gap: 6px; margin-top: 4px; line-height: 1; } .hb span { font-size: 11px; font-weight: 800; width: 74px; } .hb i { height: 13px; border-radius: 3px; } .hb .u { margin-left: -5px; }
.nt p { font-size: 12px; font-weight: 800; line-height: 1.5; } .nt b { font-weight: 900; }
.p2 { padding: 6px 8px 6px; } .sb { display: flex; height: 31px; border-radius: 7px; overflow: hidden; color: #fff; font-size: 12px; font-weight: 900; } .sb span { display: flex; align-items: center; justify-content: center; white-space: nowrap; gap: 4px; } .sb .u { margin-left: -3px; } .sb .ho { flex-direction: column; font-size: 8.5px; line-height: 1.1; gap: 0; display: block; text-align: center; padding-top: 4px; } .sb .ho .u { font-size: 7px !important; margin: 0; }
.eg p { font-size: 10px; font-weight: 900; color: #4261AA; margin: 4px 0 1px; line-height: 1.2; } .eg > div { display: flex; align-items: center; justify-content: space-between; padding-right: 2px; } .e1 { display: inline-flex; align-items: center; } .e1 .pill { font-size: 10px; padding: 1px 5px 2px; margin-right: 4px; } .e1 i { font-size: 8px; margin: 0 4px; color: #8A9A97; }
.tw { display: grid; grid-template-columns: 124px 1fr; gap: 6px; } .tw .tile { padding: 4px 9px 5px; line-height: 1.05; } .tw p { font-size: 11px; font-weight: 800; line-height: 1.5; } .tw .tile:first-child p { white-space: nowrap; font-size: 10.5px; } .tw .tile:last-child { display: flex; align-items: center; } .tw b { font-weight: 900; }
.why { padding: 5px 9px 6px; } .why p { font-size: 11px; font-weight: 800; white-space: nowrap; } .why b { font-weight: 900; } .ju { display: flex; align-items: center; gap: 9px; padding: 6px 8px; flex: 1; } .rv { display: flex; gap: 1px; } .rv span { position: relative; opacity: .45; } .rv span.on { opacity: 1; } .rv span b { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-size: 12px; color: #5C6B68; } .rv .on b { color: var(--k); font-size: 13px; }
.ju p { font-size: 11.5px; font-weight: 800; line-height: 1.45; white-space: nowrap; } .ju p > b { font-size: 15px; font-weight: 900; } .ju em { display: table; font-style: normal; font-weight: 900; color: #fff; border-radius: 5px; padding: 0 8px 1px; margin-top: 3px; }
.r4 { display: flex; align-items: center; gap: 8px; padding: 5px 9px 5px 8px; flex: 1; } .r4 .ic { flex: none; width: 67px; height: 38px; display: flex; align-items: center; justify-content: center; gap: 0; background: #F2F8F6; border-radius: 7px; } .r4 .tx { flex: 1; min-width: 0; } .tx > b { font-size: 12.5px; font-weight: 900; white-space: nowrap; display: block; line-height: 1.35; } .tx em { font-style: normal; color: #16804A; } .tx .hb { margin-top: 2px; } .tx .hb span { width: 46px; } .tx.w .hb span { width: 98px; } .tx p { font-size: 10.5px; font-weight: 700; line-height: 1.4; color: #33403D; white-space: nowrap; }
.nb { flex: none; } .nb.one { text-align: right; line-height: 1; white-space: nowrap; } .nb.one > small:first-child { font-size: 10px; font-weight: 800; color: #5C6B68; margin-right: 3px; } .nb .u { font-size: 10.5px !important; }
.mb { display: flex; align-items: center; gap: 4px; line-height: 1.15; font-size: 9.5px; font-weight: 800; color: #5C6B68; } .mb span { width: 34px; text-align: right; } .mb i { height: 9px; border-radius: 2px; } .mb b { font-size: 12px; } .mb small { font-size: 8px; } .mb.on { color: #16804A; } .mb.on b { font-size: 18px; } .dr { font-size: 10.5px; font-weight: 900; color: #fff; background: #E75620; border-radius: 5px; padding: 1px 5px 2px; margin-right: 4px; }
.te { display: flex; align-items: center; gap: 12px; padding: 7px 10px; } .te .l { text-align: center; line-height: 1; white-space: nowrap; } .te .l p { font-size: 11.5px; font-weight: 900; line-height: 1.35; margin-bottom: 3px; } .te .r { flex: 1; } .ms { display: grid; grid-template-columns: repeat(10, 1fr); } .mn { width: 19px; display: block; margin: 0 auto; } .br { display: flex; margin-top: 3px; } .br i { font-size: 10px; font-weight: 900; text-align: center; color: var(--k); border-top: 3px solid var(--k); margin: 0 1px; line-height: 1.5; } .te .r p { font-size: 11px; font-weight: 800; margin-top: 1px; }
.tb { width: 100%; border-collapse: separate; border-spacing: 0; background: #fff; border-radius: 9px; overflow: hidden; } .tb th { background: #FBE3D8; font-size: 10.5px; font-weight: 900; padding: 3px 6px 4px; text-align: center; } .tb th:first-child, .tb td:first-child { text-align: left; padding-left: 10px; } .tb td { font-size: 11.5px; font-weight: 800; text-align: center; padding: 2px 6px 3px; line-height: 1.1; border-top: 1px solid #F4E3DA; white-space: nowrap; } .tb td b { font-weight: 900; }
.f3 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 5px; } .f3 .tile { padding: 4px 4px 5px; text-align: center; line-height: 1.05; } .f3 p { font-size: 9.5px; font-weight: 800; margin-bottom: 3px; white-space: nowrap; line-height: 1.3; }
.ls { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; } .ls h3 { font-size: 13.5px; font-weight: 900; color: #177083; margin: -2px 2px 3px; line-height: 1.35; } .ls ul { list-style: none; display: flex; flex-direction: column; gap: 3px; } .ls li { display: flex; align-items: center; gap: 7px; padding: 3px 8px 4px 6px; font-size: 11.5px; font-weight: 700; white-space: nowrap; } .ls li i { flex: none; width: 17px; height: 17px; border-radius: 50%; background: #177083; color: #fff; font-size: 10.5px; display: flex; align-items: center; justify-content: center; } .ls .k { flex: none; width: 82px; font-weight: 900; color: #177083; font-size: 12px; } .ls span b { font-weight: 900; }
.cta { display: flex; align-items: center; gap: 12px; background: #fff; border: 3px solid #E75620; border-radius: 12px; padding: 4px 12px 6px; margin-top: 7px; font-size: 13px; font-weight: 800; } .cta b { font-size: 15.5px; font-weight: 900; color: #E75620; } .cta small { display: block; font-size: 11px; font-weight: 700; color: #33403D; margin-top: 1px; } .nt2 { flex: none; font-size: 12px; font-weight: 900; color: #fff; background: #E75620; border-radius: 6px; padding: 3px 9px 4px; }
"""

def html():
    body = STRIP + C1 + f'<div class="two">{C2}{C3}</div><div class="two">{C4}{C5}</div>' + C6 + SRC
    return MC.page("裏スジは、スジの約2.8倍当たる", "Mリーグのリーチ1,896件を牌譜から数えた、noteの記事（麻雀解析ラボ）を1枚に図解", body, CSS,
                   "2023-24〜2026-27シーズン（2026年10月30日まで）。非公式の牌譜の集計で、Mリーグ公式の記録ではない。数%の差は誤差の範囲。待ちの「ほか8.7%」は、100%から引いた数。")

def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True); hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(html())
    with sync_playwright() as p:
        exe = "/opt/pw-browsers/chromium"; b = p.chromium.launch(**({"executable_path": exe} if os.path.exists(exe) else {})); g = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        g.goto(pathlib.Path(hp).as_uri()); g.evaluate("document.fonts.ready"); g.wait_for_function("document.body.dataset.fit"); g.wait_for_timeout(600)
        h = g.evaluate("Math.ceil(document.body.getBoundingClientRect().height)"); g.set_viewport_size({"width": 794, "height": h})
        over = g.evaluate("""() => { const o = []; for (const e of document.body.querySelectorAll('.tile, .hd, .in, td, th, li, .tx, .tx b, .tx p, .f3 p, .sb span, header h1, .cta, .cta div, .ju p')) { if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline') o.push('幅 ' + e.className + ' ' + e.textContent.trim().slice(0, 18) + ' ' + (e.scrollWidth - e.clientWidth)); }
          for (const e of document.body.querySelectorAll('.tile, .tb')) { const R = e.getBoundingClientRect(), w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { if (!n.textContent.trim()) continue; const r = document.createRange(); r.selectNodeContents(n); for (const q of r.getClientRects()) if (q.right > R.right - 3 || q.left < R.left + 3 || q.bottom > R.bottom + 3) { o.push('外 ' + n.textContent.trim().slice(0, 14) + ' ' + [R.right - q.right, q.left - R.left, R.bottom - q.bottom].map(Math.round)); break; } } }
          return o.slice(0, 20); }""")
        print("高さ", h, "比", round(794 / h, 3), "字体", g.evaluate("[document.fonts.check('900 20px \"Noto Sans JP\"','裏'),document.fonts.check('900 20px Montserrat')]"), "\nずれ", g.evaluate(CENTER_JS)[:14], "\n重なり", g.evaluate(OVERLAP_JS), "\nはみ出し", over)
        g.screenshot(path=os.path.join(OUT, "note-urasuji.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
    os.remove(hp)

if __name__ == "__main__":
    render()

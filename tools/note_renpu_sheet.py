# -*- coding: utf-8 -*-
"""Xに出す1枚: note の記事「0切れの連風牌と孤立の2・8、どっちを残す？NAGA・ミズチの答え」（HAIF・2026-12-27・全文無料）の図解（2026-12-28 ユーザーの依頼）。
https://note.com/haif/n/nd0199a74c3e9
- 見た目と部品は note_yakuhai_sheet.py・note_urasuji_sheet.py と同じ。主役は「ダブ東・ダブ南と、孤立した2・8のどちらを残すか」
- 数字は全部この記事のもの。図は自分で組む（記事の図・文章は転載しない）。画像の中に、記事名・書いた人・「非公式の集計」を入れる
出力: まじゃすこ素材/x/note-renpu/note-renpu.png
実行: python3.13 tools/note_renpu_sheet.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import note_yakuhai_sheet as Y  # noqa: E402
from note_yakuhai_sheet import MC, AI, ch, bars, tl, big, card, RED, ORG, GRN, PUR, TEAL  # noqa: E402

MC.CHECKED = "2026年12月28日"; BLK = AI[1][1]
STRIP = '<div class="stp tile"><b>調べたもの</b><span>Mリーグの <b class="num">76</b>半荘・<b class="num">949</b>局の<em>1〜9巡目</em>。麻雀AI「NAGA」の3つの型が、どちらを残すかを数えた</span></div>'
# ---------- 1 主役 ----------
FU = f'''<div class="fu"><div class="k1">{tl("z2", 62)}<span class="pill" style="--c:{RED}">連風牌（レンフォンパイ）</span><small>場風と自風が同じ牌<br>まだ1枚も出ていない</small></div><b class="vs num">VS</b><div class="k1"><span class="sab">{tl("s2", 42)}{tl("s8", 42)}</span><span class="pill" style="--c:{TEAL}">孤立した2・8</span><small>近くに、つながる<br>牌がない</small></div></div>'''
C1 = card(1, RED, "ダブ東・ダブ南と、孤立した2・8。どっちを残す？", "手が苦しくなる序盤の、よくある1枚",
  f'''<div class="tile fx">{FU}</div><div class="tile bx"><p class="q2">連風牌のほうを、残した割合</p>{bars((93.3, 81.1, 87.3), 132, (0, 1, 2), 17, "bg", 34)}<p class="ha">3つの型とも、<b style="color:{RED}">8割以上が連風牌を残した</b></p></div>
<div class="tile gy"><span class="say_">よく言われること</span><p>ブロックが足りない時は、<b>孤立した2・8を残す</b></p><i>▶</i><span class="say_ on">NAGAの答え</span><p><mark>ブロックが足りない時ほど、連風牌を残す</mark></p></div>''', "m1")
# ---------- 2 ものさし ----------
def mono(c, nm, sub, v, k, two=""): return f'<div class="mo"><span class="mt">{tl(c, 27)}</span><p><b>{nm}</b><small>{sub}</small></p><span class="mb"><i style="width:{v}%;background:{k}"></i></span>{big(v, "%", 17, k)}</div>'
C2 = card(2, TEAL, "役牌の強さを、2・8とくらべると", "ウロボロスの場合", f'''<div class="tile mw"><p class="q2">孤立した2・8より、役牌を残した割合</p>{mono("z2", "連風牌", "0枚切れ", 81.1, RED)}{mono("z3", "自風", "0枚切れ", 69.6, ORG)}{mono("z2", "連風牌", "1枚切れ", 58.6, "#C98A1E")}{mono("z6", "三元牌", "0枚切れ", 49.4, "#7D8C89")}{mono("z1", "場風だけ", "0枚切れ", 44.6, "#7D8C89")}<p class="ha">三元牌は、2・8と<b style="color:{TEAL}">ほぼ五分</b></p></div>
<div class="tile eq"><p>連風牌と五分なのは、孤立した<b>3・7</b></p><div>{tl("z2", 34)}<b class="num">47.4<small>%</small></b><i>＝</i>{tl("s3", 34)}{tl("s7", 34)}</div></div>''', "s2")
# ---------- 3 いつ残す ----------
def hb(nm, sub, v, n, k): return f'<div class="tile h3_"><p><b>{nm}</b><small>{sub}</small></p><div><span class="mb"><i style="width:{v}%;background:{k}"></i></span>{big(v, "%", 21, k)}<small class="n_">{n}</small></div></div>'
C3 = card(3, ORG, "遠い手ほど、連風牌を残す", "ウロボロスの場合", hb("4ブロックの手", "あと1つ足りない", 100, "12回中12回", RED) + hb("5ブロック以上", "形はそろっている", 72.5, "40回中29回", ORG) + '<div class="tile no3"><p>重なれば<b>2翻</b>で、<b>鳴いてアガリに向かえる</b>。2・8は、くっついても苦しい形が増えるだけ</p></div>')
C4 = card(4, PUR, "連風牌を先に切る、2つの例外", "ウロボロスの場合", hb("2・8が、ドラのそば", "ドラと2つ以内", 40, "5回中2回", PUR) + hb("タンヤオに向かう手", "ドラが多い・形が良い", 33.3, "6回中2回", PUR) + f'<p class="cap">％は、連風牌を残した割合。5ブロックそろっている時の話</p>')
# ---------- 5 実例 ----------
def hand(L, tm, cut, ttl, sub, res, k, why):
    assert len(L) == 13 and cut in L; done = False; h = ""
    for c in L:
        on = c == cut and not done; done |= on; h += f'<span class="{"ct" if on else ""}" style="--k:{k}">{tl(c, 40)}</span>'
    return f'<div class="tile ex"><div class="et"><b style="color:{k}">{ttl}</b><small>{sub}</small></div><div class="er"><div class="hv">{h}<span class="tm">{tl(tm, 40)}</span></div><div class="ea" style="--k:{k}"><span>{ch(0, 27)}{ch(1, 27)}{ch(2, 27)}</span><b>3つとも {res}</b></div></div><p>{why}</p></div>'
C5 = card(5, "#4261AA", "3つの型が、そろって同じ答えを出した手", "右の1枚はツモ・上に出ている牌を切る",
  hand("m4 m4 m5 p5 p6 p7 p8 s2 s2 s3 s5r s8 z2".split(), "p8", "s8", "基本: 8索を切って、南を残す", "南3局・4巡目・南家・ドラ1筒", "打 8索", RED, "8索はどこにもつながらない。連風牌の南は、重なるのを待つ")
  + hand("m4 m6 m7 m8 m9 p1 p2 p6 p7 s2 s6 s8 z1".split(), "s6", "z1", "例外: 5ブロックそろって、東を切る", "東1局・2巡目・東家・ドラ6索", "打 東", PUR, "ドラ2枚で打点は十分。親のダブ東でも、待たずに切る")
  + hand("m2 m3 m3 m7 m8 m9 p4 p5r p6 p8 p8 s8 z2".split(), "m5", "z2", "例外: 8索がドラのそばで、南を切る", "南1局・6巡目・南家・ドラ6索", "打 南", PUR, "8索は、7索を引けばドラの6索を使える形になる"), "s5_")
# ---------- 6 まとめ ----------
C6 = card(6, GRN, "迷ったら、この2行", "", f'''<div class="tile ma"><i class="num">1</i><p>基本は、<mark>連風牌を残して、孤立した2・8を切る</mark></p></div><div class="tile ma"><i class="num">2</i><p>連風牌を先に切るのは、<b>5ブロックそろったタンヤオ・ドラの多い手</b>か、<b>2・8がドラのそば</b>の時だけ</p></div>''', "s6_")
SRC = '''<div class="cta"><span class="nt2">もとの記事</span><div><b>0切れの連風牌と孤立の2・8、どっちを残す？</b><small>HAIF（note・全文無料）。くわしい条件と、対局の再生は、記事で読めます</small></div></div>'''
CSS = Y.CSS + """
.m1 .k1 { width: 158px; } .m1 .fu { gap: 4px; } .m1 .k1 small { white-space: normal; text-align: center; line-height: 1.35; font-size: 10px; } .m1 .k1 .pill { font-size: 11.5px; } .sab { display: flex; gap: 4px; align-items: center; height: 82px; }
.gy { grid-column: 1 / -1; display: flex; align-items: center; gap: 8px; padding: 9px 12px; } .gy p { font-size: 12.5px; font-weight: 800; white-space: nowrap; } .gy b { font-weight: 900; } .gy > i { font-size: 12px; color: #8A9A97; margin: 0 1px; } .say_ { flex: none; font-size: 10.5px; font-weight: 900; color: #5C6B68; background: #E8EEEC; border-radius: 99px; padding: 3px 9px; white-space: nowrap; } .say_.on { background: #C92F42; color: #fff; }
.mw { padding: 8px 11px 9px; flex: 1; } .mo { display: flex; align-items: center; gap: 7px; margin-top: 6px; line-height: 1; } .mt { flex: none; line-height: 0; } .mo p { flex: none; width: 58px; } .mo p b { display: block; font-size: 12.5px; font-weight: 900; white-space: nowrap; } .mo p small { display: block; font-size: 10px; font-weight: 800; color: #5C6B68; margin-top: 3px; } .mb { position: relative; display: block; flex: 1; height: 16px; background: #E8EEEC; border-radius: 4px; overflow: hidden; } .mb i { display: block; height: 100%; } .mb::after { content: ""; position: absolute; left: 50%; top: 0; bottom: 0; width: 1.5px; background: rgba(255,255,255,.9); } .mo .num { width: 42px; text-align: right; } .mo .u, .h3_ .u { margin-left: -5px; }
.eq { padding: 8px 11px 9px; text-align: center; } .eq p { font-size: 12.5px; font-weight: 800; } .eq p b { font-weight: 900; color: #177083; } .eq div { display: flex; align-items: center; justify-content: center; gap: 6px; margin-top: 5px; } .eq .num { font-size: 21px; color: #177083; } .eq .num small { font-size: 11px; } .eq i { font-size: 18px; font-weight: 900; color: #8A9A97; }
.h3_ { padding: 6px 11px 7px; } .h3_ p { line-height: 1.3; } .h3_ p b { font-size: 13px; font-weight: 900; margin-right: 6px; } .h3_ p small { font-size: 10.5px; font-weight: 800; color: #5C6B68; } .h3_ > div { display: flex; align-items: center; gap: 8px; line-height: 1; margin-top: 2px; } .h3_ .mb { height: 13px; } .n_ { flex: none; font-size: 10px; font-weight: 800; color: #5C6B68; width: 58px; text-align: right; } .no3 { padding: 6px 11px 7px; flex: 1; display: flex; align-items: center; } .no3 p { font-size: 11.5px; font-weight: 800; line-height: 1.55; } .no3 b { font-weight: 900; color: #C2461A; } .cap { font-size: 10px; font-weight: 800; color: #4F5F5C; padding: 0 3px; line-height: 1.4; }
.col { display: flex; flex-direction: column; gap: 8px; min-width: 0; } .col > * { flex: 0 0 auto !important; margin: 0 !important; } .two > .col { justify-content: space-between; margin-top: 7px; }
.s5_ .in { display: flex; flex-direction: column; gap: 6px; } .ex { padding: 7px 12px 8px; } .et b { font-size: 14.5px; font-weight: 900; margin-right: 9px; } .et small { font-size: 11px; font-weight: 800; color: #5C6B68; } .er { display: flex; align-items: flex-end; justify-content: space-between; margin-top: 10px; } .er .hv { gap: 1px; } .hv > span { line-height: 0; } .ct { transform: translateY(-8px); border-radius: 5px; box-shadow: 0 0 0 2.5px var(--k); } .ea { flex: none; text-align: center; padding: 0 2px 2px 8px; } .ea span { display: flex; justify-content: center; gap: 3px; } .ea b { display: block; font-size: 15px; font-weight: 900; color: var(--k); white-space: nowrap; line-height: 1.3; } .ex > p { font-size: 11.5px; font-weight: 800; margin-top: 5px; }
.s6_ .in { display: flex; flex-direction: column; gap: 6px; } .ma { display: flex; align-items: center; gap: 10px; padding: 7px 12px 8px; } .ma i { flex: none; width: 21px; height: 21px; border-radius: 50%; background: #16804A; color: #fff; font-size: 12px; display: flex; align-items: center; justify-content: center; } .ma p { font-size: 13px; font-weight: 800; line-height: 1.5; } .ma b { font-weight: 900; color: #16804A; } .ma mark { font-size: 15px; font-weight: 900; }
"""
def html():
    body = STRIP + C1 + f'<div class="two">{C2}<div class="col">{C3}{C4}</div></div>' + C5 + C6 + SRC
    return MC.page("ダブ東と孤立の2・8、どっちを残す？", "麻雀AI「NAGA」の3つの型の答えを数えた、noteの記事（HAIF）を1枚に図解", body, CSS,
                   "2026年11月2日〜12月21日のMリーグ76半荘（ミズチは12月15〜21日の16半荘）をAIで調べた、記事の筆者による非公式の集計。NAGA公式・Mリーグ公式とは無関係。だれもリーチ・鳴きをしていない場面。①はドラそばの2・8を除く（ミズチ15回・ウロボロス53回・アナンタ55回）。④は回数が少ないので、傾向として見る。©株式会社ドワンゴ")

if __name__ == "__main__":
    Y.OUT = os.path.join(MC.ROOT, "まじゃすこ素材", "x", "note-renpu"); Y.html = html; Y.NAME = "note-renpu.png"; Y.render()

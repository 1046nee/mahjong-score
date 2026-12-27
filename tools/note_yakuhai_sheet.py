# -*- coding: utf-8 -*-
"""Xに出す1枚: note の記事「序盤の字牌と1・9牌、ミズチは何から切る？生牌役牌を急ぐ競技AIの手組み｜NAGAミズチ解析」（HAIF・2026-12-25・全文無料）の図解（2026-12-26 ユーザーの依頼「役牌の切る優先度がAIによって変わるので、記事を簡潔にまとめてXで投稿する」）。
https://note.com/haif/n/n1dc877cebd6a
- 見た目と部品は note_urasuji_sheet.py と同じ。主役は「生牌の役牌と、1枚切れの役牌、どちらを先に切るか」
- 数字は全部この記事のもの。図は自分で組む（記事の図・文章は転載しない）。画像の中に、記事名・書いた人・「非公式の集計」を入れる
- AIごとの色は、画像の中でいつも同じ（ミズチ＝金・ウロボロス＝黒・アナンタ＝薄紫。キャラの体の色）
出力: まじゃすこ素材/x/note-yakuhai/note-yakuhai.png
実行: python3.13 tools/note_yakuhai_sheet.py
"""
import io, os, pathlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mleague_career_sheets as MC  # noqa: E402
from catchy import CENTER_JS, OVERLAP_JS  # noqa: E402
import note_urasuji_sheet as U  # noqa: E402
from note_urasuji_sheet import tl, big, card, RED, ORG, GRN, PUR, TEAL  # noqa: E402

OUT = os.path.join(MC.ROOT, "まじゃすこ素材", "x", "note-yakuhai"); MC.CHECKED = "2026年12月26日"; NAME = "note-yakuhai.png"
AI = (("ミズチ", "#B0740E"), ("ウロボロス", "#2B2B38"), ("アナンタ", "#7A62C4"))      # 色は、公式のキャラの体の色
NG = pathlib.Path(MC.ROOT, "assets", "naga").as_uri()      # 公式のキャラクター（ガイドラインで、商用も可。2026-12-26 ユーザー「NAGAのキャラは全て使用していい」）
def ch(k, w, st=""): return f'<img class="ch_" src="{NG}/type-{("mizuchi", "ouroboros", "ananta")[k]}.webp" style="width:{w}px;{st}" alt="">'
def bars(v, w=250, hi=(0,), k=18, cls="", ic=0):      # 3つのAIの横棒（長さは％のまま）
    return "".join(f'<div class="ab {cls}">{ch(j, ic) if ic else ""}<span style="color:{c}">{n}</span><i class="tr" style="width:{w}px"><i style="width:{x}%;background:{c}"></i></i>{big(x, "%", k if j not in hi else k + 6, c)}</div>' for j, ((n, c), x) in enumerate(zip(AI, v)))

STRIP = '<div class="stp tile"><b>調べたもの</b><span>Mリーグの <b class="num">16</b>半荘・<b class="num">191</b>局の<em>1〜6巡目</em>。同じ手牌で、麻雀AI「NAGA」の3つの型が何を切るかを比べた</span></div>'
# ---------- 1 主役 ----------
FUTA = f'''<div class="fu"><div class="k1">{tl("z6", 62)}<span class="pill" style="--c:{ORG}">生牌（ションパイ）の役牌</span><small>場に1枚も出ていない</small></div><b class="vs num">VS</b><div class="k1"><span class="cut">{tl("z7", 62)}{tl("z7", 34, "position:absolute;right:-30px;bottom:0;opacity:.55")}</span><span class="pill" style="--c:{GRN}">1枚切れの役牌</span><small>もう1枚、場に出ている</small></div></div>'''
C1 = card(1, RED, "役牌が2種類浮いた。先に切るのは、どっち？", "％＝生牌の役牌を先に切る割合",
  f'''<div class="tile fx">{FUTA}</div><div class="tile bx"><p class="q2">生牌の役牌を、先に切る割合</p>{bars((56.7, 43.3, 43.3), 132, (0,), 21, "bg", 34)}<p class="ha">半分をこえたのは、<b style="color:{AI[0][1]}">ミズチだけ</b></p></div>
<div class="tile rs" style="--k:{AI[0][1]}">{ch(0, 104)}<div><b>ミズチ</b><small>素点も大事な競技ルール向け</small><p><mark>鳴かれる前に、生牌を切る</mark><br>1枚切れは、安全牌として残す</p></div></div><div class="tile rs" style="--k:{AI[1][1]}">{ch(1, 104)}<div><b>ウロボロス</b><small>トップをねらう段位戦向け</small><p><mark>生牌を残して、重なりを待つ</mark><br>鳴きと打点の種にする</p></div></div>''', "m1")
# ---------- 2 手の良さ ----------
def te(nm, sub, v): return f'<div class="tile th"><p><b>{nm}</b><small>{sub}</small></p>{bars(v, 104, (0,), 14, "sm")}</div>'
C2 = card(2, AI[0][1], "手が良くても、ミズチは生牌から", "", te("遠い手", "アガリの見込み 10%未満", (70.5, 61.4, 56.8)) + te("ふつうの手", "10〜25%", (51.5, 38.6, 37.6)) + te("勝負手", "25%以上", (53.8, 30.8, 42.3)))
# ---------- 3 共通 ----------
def jn(n, c, nm, sub, k): return f'<div class="jn"><i class="num" style="background:{k}">{n}</i>{tl(c, 58)}<b>{nm}</b><small>{sub}</small></div>'
C3 = card(3, TEAL, "生牌同士の順番は、3つとも同じ", "", f'''<div class="tile js">{jn(1, "z1", "場風", "全員の役牌", RED)}<i class="ya">▶</i>{jn(2, "z5", "三元牌", "全員の役牌", ORG)}<i class="ya">▶</i>{jn(3, "z3", "自風", "自分だけの役牌", GRN)}</div>
<div class="tw2"><div class="tile"><p>三元牌より場風が先</p>{big("95.8", "%", 22, AI[0][1])}</div><div class="tile"><p>自風より三元牌が先</p>{big("97.1", "%", 22, AI[0][1])}</div></div><div class="tile no2"><p>％はミズチの場合。<b>他の人に鳴かれる牌ほど早く</b>切る</p></div>''')
# ---------- 4 実例 ----------
HAND = ["m3", "m3", "m3", "m5", "m7", "m8", "p2", "p7", "p9", "s1", "s7", "z4", "z6"]; assert len(HAND) == 13
C4 = card(4, PUR, "同じ手で、答えが割れた", "南1局2本場・2巡目・北家・3着目・ドラ1索",
  f'''<div class="tile hn"><div class="hv">{"".join(tl(c, 41) for c in HAND)}<span class="tm">{tl("p4", 41)}<small>ツモ</small></span></div><p>北は1枚切れの自風・發は生牌</p></div>
<div class="an"><div class="tile" style="--k:{AI[0][1]}">{ch(0, 58)}{tl("z6", 34)}<div><b>ミズチは 發</b><p>鳴かれる牌を、すぐ処理</p></div>{big("91.3", "%", 26, AI[0][1])}</div><div class="tile" style="--k:{AI[1][1]}">{ch(1, 58)}{tl("z4", 34)}<div><b>ウロボロスは 北</b><p>發が重なるのを待つ</p></div>{big("90.9", "%", 26, AI[1][1])}</div></div>''', "s4")
# ---------- 5・6 ----------
C5 = card(5, GRN, "1枚切れの役牌は、1・9牌より残す", "", f'''<div class="tile c5"><p class="q2">1枚切れの役牌のほうを、先に切る割合</p>{bars((8.6, 14.7, 16.6), 150, (0,), 19, "bg", 34)}<p class="ha">ミズチは<b style="color:{AI[0][1]}">9割以上</b>で、役牌を安全牌に残す</p></div>''')
C6 = card(6, "#4261AA", "1・9牌とオタ風は、スジで変わる", "", f'''<div class="tile c5"><p class="q2">オタ風<small>（自分の役にならない風）</small>を、先に切る割合</p><table class="tb t6"><tr><th></th>{"".join(f'<th style="color:{c}">{ch(j, 30)}{n}</th>' for j, (n, c) in enumerate(AI))}</tr><tr><td>{tl("m1", 23)}<span>だけ</span></td><td>{big("74.3", "%", 17, AI[0][1])}</td><td>{big("75.9", "%", 17, AI[1][1])}</td><td>{big("68.3", "%", 17, AI[2][1])}</td></tr><tr><td>{tl("m1", 23)}{tl("m4", 23)}<span>のスジ</span></td><td class="on">{big("43.6", "%", 20, AI[0][1])}</td><td>{big("61.5", "%", 17, AI[1][1])}</td><td>{big("31.2", "%", 17, AI[2][1])}</td></tr></table><p class="ha">スジの1・9牌を先に切るのは、<b style="color:{AI[0][1]}">ミズチ</b>と<b style="color:{AI[2][1]}">アナンタ</b></p></div>''')
SRC = '''<div class="cta"><span class="nt2">もとの記事</span><div><b>序盤の字牌と1・9牌、ミズチは何から切る？</b><small>HAIF（note・全文無料）。巡目ごとの数字と、ほかの実例は、記事で読めます</small></div></div>'''
CSS = U.CSS + """
.stp { font-size: 12px; } .m1 .in { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px; } .fx { display: flex; align-items: center; justify-content: center; padding: 9px; } .fu { display: flex; align-items: center; gap: 12px; } .k1 { display: flex; flex-direction: column; align-items: center; width: 146px; } .k1 .pill { margin-top: 7px; font-size: 12px; white-space: nowrap; } .k1 small { font-size: 10.5px; font-weight: 800; margin-top: 3px; white-space: nowrap; color: #33403D; } .cut { position: relative; display: block; } .vs { font-size: 24px; color: #8A9A97; margin-top: -40px; }
.bx { padding: 8px 14px 9px; display: flex; flex-direction: column; justify-content: center; } .q2 { font-size: 13px; font-weight: 900; line-height: 1.4; } .q2 small { font-size: 10.5px; font-weight: 800; } .ab { display: flex; align-items: center; gap: 8px; line-height: 1; margin-top: 4px; } .ab > span { flex: none; width: 74px; font-size: 13px; font-weight: 900; white-space: nowrap; } .ab .tr { display: block; height: 17px; background: #E8EEEC; border-radius: 4px; overflow: hidden; flex: none; } .ab .tr i { display: block; height: 100%; } .ab.sm { gap: 5px; margin-top: 2px; } .ab.sm > span { width: 60px; font-size: 11px; } .ab.sm .tr { height: 11px; } .ab .u { margin-left: -7px; } .ab.sm .u { margin-left: -4px; } .ha { font-size: 12.5px; font-weight: 800; margin-top: 6px; line-height: 1.4; } .ha b { font-weight: 900; }
.ch_ { display: block; flex: none; height: auto; } .ab.bg { margin-top: 1px; } .t6 th .ch_ { margin: 0 auto -1px; } .rs { padding: 5px 12px 6px 10px; display: flex; align-items: center; gap: 11px; } .rs > div > b { font-size: 16px; font-weight: 900; color: var(--k); margin-right: 7px; } .rs > div > small { font-size: 11px; font-weight: 800; color: #5C6B68; } .rs p { font-size: 12.5px; font-weight: 800; line-height: 1.6; margin-top: 2px; } .rs mark { font-size: 14px; }
.th { display: flex; align-items: center; gap: 0; padding: 5px 9px 6px; flex: 1; flex-wrap: wrap; } .th p { width: 100%; line-height: 1.3; } .th p b { font-size: 13px; font-weight: 900; margin-right: 6px; } .th p small { font-size: 10.5px; font-weight: 800; color: #5C6B68; } .th .ab { width: 100%; } .th .ab .tr { width: 214px !important; }
.js { display: flex; align-items: center; justify-content: space-between; padding: 9px 14px; flex: 1; } .jn { position: relative; display: flex; flex-direction: column; align-items: center; width: 84px; } .jn > i { position: absolute; left: 2px; top: -5px; width: 20px; height: 20px; border-radius: 50%; color: #fff; font-size: 12px; display: flex; align-items: center; justify-content: center; } .jn b { font-size: 16px; font-weight: 900; margin-top: 4px; line-height: 1.3; } .jn small { font-size: 10.5px; font-weight: 800; color: #5C6B68; white-space: nowrap; } .ya { font-size: 13px; color: #8A9A97; margin-top: -26px; }
.tw2 { display: grid; grid-template-columns: 1fr 1fr; gap: 5px; } .tw2 .tile { text-align: center; padding: 5px 6px 6px; line-height: 1.05; } .tw2 p { font-size: 11px; font-weight: 800; margin-bottom: 3px; } .no2 { padding: 5px 9px 6px; } .no2 p { font-size: 11.5px; font-weight: 800; white-space: nowrap; } .no2 b { font-weight: 900; color: #177083; }
.s4 .in { display: flex; flex-direction: column; gap: 6px; } .hn { padding: 9px 10px 7px; } .hv { display: flex; justify-content: center; align-items: flex-end; gap: 1px; } .tm { position: relative; margin-left: 11px; } .tm small { position: absolute; left: 0; right: 0; top: -1px; display: none; } .hn p { font-size: 12px; font-weight: 800; text-align: center; margin-top: 5px; } .an { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; } .an .tile { display: flex; align-items: center; gap: 9px; padding: 7px 11px; } .an .tile > div { flex: 1; } .an b { font-weight: 900; } .an div > b { font-size: 15px; color: var(--k); white-space: nowrap; } .an p { font-size: 11px; font-weight: 800; white-space: nowrap; line-height: 1.4; } .an .u { margin-left: -8px; }
.c5 { padding: 7px 11px 8px; flex: 1; display: flex; flex-direction: column; justify-content: center; } .t6 { margin-top: 3px; } .t6 th { background: none; font-size: 10.5px; padding: 1px 2px; } .t6 td { padding: 3px 2px; } .t6 td:first-child { display: flex; align-items: center; padding-left: 2px; border-top: 1px solid #F4E3DA; min-height: 36px; } .t6 td span { margin-left: 4px; font-size: 11px; font-weight: 900; white-space: nowrap; } .t6 .on { background: #FBF0D8; border-radius: 6px; }
"""
def html():
    body = STRIP + C1 + f'<div class="two">{C2}{C3}</div>' + C4 + f'<div class="two">{C5}{C6}</div>' + SRC
    return MC.page("役牌は、どれから切る？ AIで答えが割れた", "NAGAの3つの型の序盤1〜6巡目を比べた、noteの記事（HAIF）を1枚に図解", body, CSS,
                   "2026年12月15〜21日のMリーグ16半荘をAIで調べた、記事の筆者による非公式の集計。NAGA公式・Mリーグ公式とは無関係。①は171場面・②の勝負手は26場面と数が少ない所もあり、傾向として見る。©株式会社ドワンゴ")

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
        g.screenshot(path=os.path.join(OUT, NAME), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
    os.remove(hp)

if __name__ == "__main__":
    render()

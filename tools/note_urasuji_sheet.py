# -*- coding: utf-8 -*-
"""Xに出す4枚: note の記事「裏スジはスジの約2.8倍当たる ― Mリーグのリーチ1,896件を牌譜集計して検証」（麻雀解析ラボ・2026-12-24・全文無料）の図解（2026-12-24 ユーザーの依頼）。
https://note.com/mahjong_kaiseki_/n/n7bf2c56439c4
- 数字は全部この記事のもの。図は自分で組む（**記事の図・文章は転載しない**）。どの1枚にも、出典（記事名・書いた人）と「非公式の牌譜の集計」を入れる。くわしい中身は記事へ送る
- 3種以上の待ち 8.7% だけは、100% から引いた計算（記事に無い）
- 場所＝灯りの落ちた卓（docs/design-basics.md）。牌は3D（素材リポジトリ 3d/tiles600。scene.py --tileimgs で書き出した物）
使い方: python3 tools/note_urasuji_sheet.py   → まじゃすこ素材/x/note-urasuji/1.png〜4.png（1080×1350 を2倍）。通信でフォントを読む
"""
import base64, os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "tools"))
from catchy import CENTER_JS, OVERLAP_JS
SZ = next(p for p in (os.path.join(ROOT, "まじゃすこ素材"), "/home/user/majasco-assets") if os.path.isdir(os.path.join(p, "3d"))); OUT = os.path.join(SZ, "x/note-urasuji"); os.makedirs(OUT, exist_ok=True)
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
T = lambda c, w, cls="", st="": f'<img class="t {cls}" src="data:image/webp;base64,{b64(os.path.join(SZ, "3d/tiles600", c + ".webp"))}" style="width:{w}px;{st}" alt="">'
LOGO = f'<img src="data:image/png;base64,{b64(os.path.join(ROOT, "assets/favicon.png"))}" style="width:40px;height:40px;border-radius:9px" alt="">'
STICK = '<svg viewBox="0 0 220 20" class="st"><rect x="1" y="1" width="218" height="18" rx="6" fill="#F7F4EA" stroke="#CFC8B4"/><circle cx="110" cy="10" r="6.4" fill="#D6293A"/></svg>'      # リーチ棒（1,000点棒）
CSS = '''*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:1350px;font-family:"Noto Sans JP";font-weight:900;color:#fff;background:radial-gradient(circle at 50% 42%,#1C7A80 0,#0E5B69 42%,#07343E 86%);position:relative;overflow:hidden;font-feature-settings:"palt"}
body::before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(45deg,rgba(255,255,255,.016) 0 3px,transparent 3px 7px)}
body>*{position:absolute}
b.n{font-family:"Barlow Condensed";font-weight:800;line-height:.8;letter-spacing:-.01em}.g{color:#FFC93C}.r{color:#FF7462}.o{color:#FFAE4A}.b{color:#7FE0D2}
.top{left:60px;right:60px;top:44px;display:flex;justify-content:space-between;align-items:center;font-size:26px;font-weight:700;color:#BFE0DC}
h1{left:60px;right:60px;top:98px;font-size:62px;line-height:1.24;letter-spacing:.01em}
.t{display:block;filter:drop-shadow(0 10px 10px rgba(0,0,0,.34))}
.ft{left:60px;right:60px;bottom:36px;display:flex;justify-content:space-between;align-items:flex-end;gap:24px;font-size:20px;font-weight:700;color:#BFE0DC;line-height:1.5}.ft div:last-child{display:flex;align-items:center;gap:10px;font-size:26px;font-weight:900;color:#fff;white-space:nowrap}
.st{display:block;filter:drop-shadow(0 5px 5px rgba(0,0,0,.35))}
.pp{background:#fff;color:#12343B;border-radius:18px;overflow:hidden;box-shadow:0 14px 30px rgba(0,0,0,.28)}
.pp table{width:100%;border-collapse:collapse}.pp th{background:#2A98A0;color:#fff;font-size:26px;padding:12px 10px 14px;text-align:center}.pp td{border-top:2px solid #DCE9E6;padding:14px 18px;text-align:center;font-size:30px;line-height:1.35}.pp td:first-child{text-align:left}
.pp b.n{font-size:64px}.pp .r{color:#D93A2B}.pp .b{color:#177083}
.h2{font-size:34px;line-height:1.3;color:#fff}.h2 small{display:block;font-size:23px;font-weight:700;color:#BFE0DC;margin-top:4px}'''
FT = lambda n: f'<div class="ft"><div>数字の出典: 麻雀解析ラボ（note）<br>「裏スジはスジの約2.8倍当たる」2026年12月24日<br>非公式の牌譜の集計。Mリーグ公式の記録ではありません</div><div>{LOGO}majasco.jp</div></div>'
TOP = lambda n, t: f'<div class="top"><span>{t}</span><span>{n} / 4</span></div>'

# 1枚目: 宣言牌のまわりの危険度
COL = [("p2", 2.8, "b", "スジ"), ("p3", 6.6, "o", "またぎスジ"), ("p4", 7.7, "r", "裏スジ"), ("p5", None, "", "宣言牌"), ("p6", 7.7, "r", "裏スジ"), ("p7", 6.6, "o", "またぎスジ"), ("p8", 2.8, "b", "スジ")]
HEX = {"b": "#4FBFB2", "o": "#FF9F2E", "r": "#F2503E"}
W, G, CW = 120, 10, 178; X0 = (1080 - 6 * W - CW - 6 * G) / 2; BASE = 838      # 棒の足もとの高さ。真ん中（横に倒した宣言牌）の列だけ幅が広い
def col(k, c, v, h, nm):
    x = X0 + k * (W + G) + (CW - W if k > 3 else 0); w = CW if k == 3 else W; s = ""
    if v:
        ht = v * 30; s += f'<div style="left:{x + 10}px;top:{BASE - ht}px;width:{W - 20}px;height:{ht}px;border-radius:14px 14px 0 0;background:linear-gradient({HEX[h]},{HEX[h]}cc)"></div><div class="{h}" style="left:{x - 20}px;width:{W + 40}px;top:{BASE - ht - 66}px;text-align:center;font-size:30px;white-space:nowrap"><b class="n" style="font-size:70px">{v}</b>%</div>'
        s += f'<div style="left:{x}px;top:{BASE + 12}px">{T(c, W)}</div>'
    else: h_ = round((W - 6) * 327 / 236); s += f'<div style="left:{x + (CW - h_) / 2}px;top:{BASE + 12 + W * 327 / 236 - (W - 6)}px;width:{h_}px;height:{W - 6}px">{T(c, W - 6, "", f"position:absolute;left:{(h_ - W + 6) / 2}px;top:{(W - 6 - h_) / 2}px;transform:rotate(90deg)")}</div><div style="left:{x + 4}px;top:{BASE - 44}px;width:{CW - 8}px">{STICK}</div><div style="left:{x}px;width:{CW}px;top:{BASE - 104}px;text-align:center;font-size:32px;line-height:1.3">リーチ！</div>'
    return s + f'<div class="{h}" style="left:{x - 14}px;width:{w + 28}px;top:{BASE + 194}px;text-align:center;font-size:27px;line-height:1.2;white-space:nowrap">{nm}</div>'
P1 = TOP(1, "Mリーグのリーチ 1,896件の集計") + f'''<h1>リーチ宣言牌の「となり」は、</h1><div style="left:60px;right:60px;top:196px;font-size:74px;line-height:1;white-space:nowrap;display:flex;align-items:flex-end;gap:14px"><span style="padding-bottom:12px">スジの</span><span class="g" style="padding-bottom:12px;font-size:56px">約</span><b class="n g" style="font-size:250px">2.8</b><span class="g" style="padding-bottom:12px">倍</span><span style="padding-bottom:12px">当たる</span></div>
<div style="left:60px;right:60px;top:440px;font-size:25px;font-weight:700;color:#BFE0DC">5筒を切ってリーチした時の例。％＝その牌が待ち牌だった割合</div>''' + "".join(col(k, *c) for k, c in enumerate(COL)) + '''
<div style="left:60px;right:60px;top:1112px;display:flex;flex-direction:column;gap:10px;font-size:31px;line-height:1.4"><div><span class="o">2つとなり（またぎスジ）</span>も、となりに近い危なさ</div><div><span class="b">スジ</span>も100回に3回くらいは当たる。安全牌ではない</div></div>''' + FT(1)

# 2枚目: リーチの待ち
river = "".join(f'<i class="{"e" if k < 6 else "l" if 9 <= k < 12 else ""}">{k + 1}</i>' for k in range(12))
P2 = TOP(2, "リーチの待ちの形") + f'''<h1>リーチの待ち、</h1><div style="left:60px;right:60px;top:176px;font-size:74px;line-height:1;white-space:nowrap;display:flex;align-items:flex-end;gap:12px"><b class="n g" style="font-size:210px">63.4</b><span class="g" style="padding-bottom:8px">%</span><span style="padding-bottom:8px;margin-left:10px">が両面</span></div>
<div style="left:60px;right:60px;top:388px;height:104px;display:flex;border-radius:16px;overflow:hidden;box-shadow:0 10px 22px rgba(0,0,0,.28);line-height:1.15;text-align:center"><div style="width:66.4%;background:#F2503E;display:flex;align-items:center;justify-content:center;gap:16px;font-size:32px">待ちが2種類<span><b class="n" style="font-size:62px">66.4</b>%</span></div><div style="width:24.9%;background:#1C5FA8;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:24px">1種類だけ<span><b class="n" style="font-size:48px">24.9</b>%</span></div><div style="width:8.7%;background:#5C7378;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:18px">ほか<span><b class="n" style="font-size:36px">8.7</b>%</span></div></div>
<div class="h2" style="left:60px;right:60px;top:536px">何巡目のリーチかで、形が変わる</div>
<style>.rv{{left:60px;right:60px;top:600px;display:grid;grid-template-columns:repeat(12,1fr);gap:8px}}.rv i{{height:104px;border-radius:10px;background:linear-gradient(#F0C531 0 14%,#FBF8EE 14%);color:#12343B;font:800 48px/1 "Barlow Condensed";display:flex;align-items:center;justify-content:center;padding-top:14px;box-shadow:0 6px 8px rgba(0,0,0,.25)}}.rv i.e{{background:linear-gradient(#F0C531 0 14%,#BFE6FF 14%)}}.rv i.l{{background:linear-gradient(#F0C531 0 14%,#FFC2B8 14%)}}
.br{{top:716px;height:20px;border:4px solid;border-top:0;border-radius:0 0 12px 12px}}</style><div class="rv">{river}</div>
<div class="br" style="left:60px;width:473px;border-color:#8FD0FF"></div><div class="br" style="left:783px;width:237px;border-color:#FF9C8E"></div>
<div style="left:60px;width:480px;top:748px;font-size:31px;line-height:1.36"><span style="color:#A9DBFF">早いリーチ</span>は、<br>形の悪い待ちや単騎が多め<div style="font-size:27px;color:#BFE0DC;margin-top:4px">→ 現物とスジで、粘る</div></div>
<div style="left:600px;width:420px;top:748px;font-size:31px;line-height:1.36;text-align:right"><span style="color:#FFB0A4">10〜12巡目</span>は、<br>両面がいちばん多い<div style="font-size:27px;color:#BFE0DC;margin-top:4px">→ 両面のつもりで、降りる</div></div>
<div style="left:60px;right:60px;top:936px;height:250px;border-radius:20px;background:rgba(4,34,41,.55)"></div>
<div style="left:92px;top:976px;display:flex;gap:6px">{T("z1", 96)}{T("z7", 96)}</div>
<div class="h2" style="left:320px;top:962px;width:680px">字牌を1枚も切っていないリーチは、<br>単騎待ちが<span class="g">約1.7倍</span></div>
<div style="left:320px;top:1074px;width:690px;display:grid;grid-template-columns:120px 1fr;gap:12px 14px;align-items:center;font-size:25px;line-height:1"><span>ふだん</span><div style="display:flex;align-items:center;gap:12px"><span style="width:{8.3 * 25}px;height:34px;border-radius:7px;background:#6E9AA0"></span><span><b class="n" style="font-size:46px">8.3</b>%</span></div><span class="g">字牌0枚</span><div style="display:flex;align-items:center;gap:12px"><span style="width:{13.9 * 25}px;height:34px;border-radius:7px;background:#FFC93C"></span><span class="g"><b class="n" style="font-size:46px">13.9</b>%</span></div></div>''' + FT(2)

# 3枚目: 2副露
men = "".join(f'<div class="m {"a" if k < 5 else "b2" if k < 9 else "c"}"></div>' for k in range(10))
P3 = TOP(3, "2副露（2つ鳴いた人）704件の集計") + f'''<h1>2つ鳴いた直後、</h1><div style="left:60px;right:60px;top:176px;font-size:70px;line-height:1;white-space:nowrap;display:flex;align-items:flex-end;gap:12px"><b class="n g" style="font-size:210px">52.7</b><span class="g" style="padding-bottom:8px">%</span><span style="padding-bottom:8px;margin-left:10px">がもうテンパイ</span></div>
<style>.ms{{left:60px;right:60px;top:402px;display:grid;grid-template-columns:repeat(10,1fr);gap:12px}}.m{{height:118px;border-radius:12px;box-shadow:0 8px 10px rgba(0,0,0,.28)}}.a{{background:linear-gradient(#F0B400 0 12%,#FFD863 12%)}}.b2{{background:linear-gradient(#C8B98A 0 12%,#FBF8EE 12%)}}.c{{background:linear-gradient(#2E8C93,#1B6A72);border:3px solid #49A9AF}}.br{{height:20px;border:4px solid;border-top:0;border-radius:0 0 12px 12px;top:532px}}</style><div class="ms">{men}</div>
<div class="br" style="left:60px;width:474px;border-color:#FFC93C"></div><div class="br" style="left:546px;width:378px;border-color:#FBF8EE"></div>
<div style="left:60px;width:474px;top:566px;text-align:center;font-size:32px" class="g">テンパイ</div><div style="left:500px;width:470px;top:566px;text-align:center;font-size:32px">あと1枚でテンパイ</div>
<div style="left:60px;right:60px;top:622px;font-size:24px;font-weight:700;color:#BFE0DC;text-align:center">10人に置きかえた図。合わせて9割が、テンパイかその1つ手前（2つ目の鳴きは平均8.4巡目）</div>
<div class="pp" style="left:60px;right:60px;top:690px"><table><tr><th style="text-align:left;padding-left:18px">鳴いた中に…</th><th>アガリ率</th><th>アガった時の平均</th></tr><tr><td>役牌のポンか、ドラが<span class="r">見える</span></td><td class="r"><b class="n">39.0</b>%</td><td class="r"><b class="n">4,470</b>点</td></tr><tr><td>どちらも<span class="b">見えない</span></td><td class="b"><b class="n">31.6</b>%</td><td class="b"><b class="n">4,082</b>点</td></tr></table></div>
<style>.f3{{left:60px;right:60px;top:1000px;display:grid;grid-template-columns:repeat(3,1fr)}}.f3>div{{text-align:center;padding:0 14px;font-size:26px;line-height:1.4}}.f3>div+div{{border-left:3px solid rgba(255,255,255,.2)}}.f3 b.n{{display:block;font-size:100px;margin:16px 0 16px}}.f3 b small{{font:900 34px "Noto Sans JP"}}</style>
<div class="f3"><div>アガる時は、平均<b class="n g">3.3<small>巡以内</small></b>直後がいちばん危ない</div><div>同じ色を2つ鳴いても<b class="n g">16.9<small>%</small></b>だけが染め手になった</div><div>捨て牌のスジでも<b class="n g">15.5<small>%</small></b>は待ちに当たる</div></div>''' + FT(3)

# 4枚目: 見る所のまとめ＋記事の紹介
ROWS = [("何巡目のリーチ？", '<span style="white-space:nowrap;font-size:27.5px">6巡目まで <i>→ 粘る寄り</i>　10巡目から <i>→ 降りる寄り</i></span>'), ("宣言牌は？", '<em>となり・2つとなりは危険</em>。スジも安心しない'), ("字牌を切っている？", '1枚も無ければ、<em>字牌の単騎・シャンポン</em>に注意'), ("最初に切った色は？", '待ちと同じ色は30.9%だけ。<em>当てにしない</em>'), ("2つ鳴いている？", '<em>もうテンパイのつもり</em>で。いちばん安全なのは現物')]
P4 = TOP(4, "まとめ") + '''<h1>押すか、降りるか。<br>見る所は<b class="n g" style="font-size:132px;margin:0 10px 0 14px;vertical-align:-6px">5</b>つ</h1>
<style>.pp.k td{padding:22px 22px 24px;font-size:29px;line-height:1.45}.pp.k td:first-child{width:292px;background:#EAF6F3;color:#0E5B69;font-size:29px;white-space:nowrap}.pp.k td+td{text-align:left}.pp.k tr:first-child td{border-top:0}.pp.k i{font-style:normal;color:#177083}.pp.k em{font-style:normal;color:#D93A2B}</style>
<div class="pp k" style="left:60px;right:60px;top:318px"><table>''' + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in ROWS) + f'''</table></div>
<div style="left:60px;right:60px;top:848px;padding:30px 34px 32px;border-radius:20px;background:#FFC93C;color:#3C2B00;box-shadow:0 14px 30px rgba(0,0,0,.28)"><div style="font-size:25px;font-weight:700">くわしい表と、実戦のチェックリストは、もとの記事で（note・全文無料）</div><div style="font-size:42px;line-height:1.35;margin-top:12px">裏スジはスジの約2.8倍当たる<br>― Mリーグのリーチ1,896件を牌譜集計して検証</div><div style="font-size:30px;margin-top:14px">書いた人: 麻雀解析ラボ</div></div>
<div style="left:60px;right:60px;top:1146px;font-size:21px;font-weight:700;line-height:1.55;color:#BFE0DC">対象は2023-24〜2026-27シーズンの231試合・2,822局（2026年10月30日まで）。数%の差は誤差の範囲</div>''' + FT(4)

if __name__ == "__main__":
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
        for n, h in enumerate((P1, P2, P3, P4), 1):
            g.set_content(f'<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@700;900&family=Barlow+Condensed:wght@800&display=swap" rel="stylesheet"><style>{CSS}</style>{h}'); g.wait_for_timeout(1500); g.evaluate("document.fonts.ready")
            bad = g.evaluate("""() => { const o = []; for (const e of document.body.querySelectorAll('*')) { if (!['DIV','SPAN','B','H1','TD','TH','I','EM','SMALL'].includes(e.tagName) || !e.textContent.trim()) continue; const r = e.getBoundingClientRect(); if (r.width && (r.left < 24 || r.right > 1056 || r.bottom > 1330)) o.push(e.textContent.trim().slice(0, 20) + ' ' + [r.left, r.right, r.bottom].map(Math.round)); if (e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).display !== 'inline' && e.clientWidth) o.push('幅 ' + e.textContent.trim().slice(0, 20)); } return o.slice(0, 8); }""")
            print(n, "字体", g.evaluate("[document.fonts.check('900 20px \"Noto Sans JP\"','裏'),document.fonts.check('800 20px \"Barlow Condensed\"')]"), "はみ出し", bad)
            g.screenshot(path=os.path.join(OUT, f"{n}.png"))
        b.close()

# -*- coding: utf-8 -*-
"""「二重パオ」と300点の1枚（Xの投稿用。2026-12-22 ユーザーの投稿文に合わせて）。
元の記事: https://qiita.com/shosy/items/dd68340ea6cc9a30afc6 （2026-12-22 に全文を読んで確かめた）。条文は Mリーグ公式ルール 第8章（m-league.jp/about。同日に確かめた）。
出力: まじゃすこ素材/x/double-pao/pao-300.png   実行: python tools/double_pao_sheet.py（Python 3.12 以上）
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mleague_career_sheets as MC, mleague_stats_sheets as MS, make_sns_v3 as V3  # noqa: E402
OUT = os.path.join(MC.ROOT, "まじゃすこ素材", "x", "double-pao"); MC.CHECKED = "2026年12月22日"
T3 = lambda c: V3.furl(os.path.join(MC.ROOT, "tools", "machi_sheet", "tiles3d_front", c + ".webp")); BK = V3.furl(os.path.join(MC.ROOT, "assets", "tiles3d", "back.webp"))
S_, W_ = "#1F6FD1", "#E8730C"      # 南家・西家の色
def ti(c, cls=""): return f'<img class="t {cls}" src="{T3(c)}">' if c != "back" else '<i class="t bk"></i>'
def kan(c, turn=None): return "".join(ti(c, "yo" if k == turn else "") if turn is not None else ti("back" if k in (0, 3) else c) for k in range(4))
def stick(w=150, half=False): return f'<svg width="{w}" height="{w * .11:.0f}" viewBox="0 0 150 17"><rect x="1" y="1" width="148" height="15" rx="7.5" fill="#FFFDF6" stroke="#A79E87" stroke-width="1.6"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="1.9" fill="#1F2A28"/>' for x in (66, 72, 78, 84) for y in (6, 11)) + '</svg>'
CSS = f"""
.bx {{ background: #fff; border: 3px solid #177083; border-radius: 12px; margin-top: 10px; overflow: hidden; }} .bx > h2 {{ background: #177083; color: #fff; font-size: 18px; font-weight: 900; padding: 6px 14px 8px; display: flex; align-items: baseline; gap: 10px; }} .bx > h2 small {{ font-size: 12px; font-weight: 700; color: #DDF0EC; }}
.t {{ height: 45px; width: auto; display: block; }} .t.yo {{ transform: rotate(-90deg); margin: 0 6.5px -6.5px; }} .t.bk {{ width: 32px; height: 45px; border-radius: 5px; background: linear-gradient(#F3B64A, #E39A21); border: 1px solid #B97A12; }}
.hand {{ display: grid; grid-template-columns: repeat(4, 1fr) auto; gap: 0 12px; padding: 12px 12px 12px; }} .m {{ text-align: center; }} .m .r {{ display: flex; justify-content: center; align-items: flex-end; height: 48px; }} .m p {{ font-size: 13px; font-weight: 900; margin-top: 7px; line-height: 1.45; }} .m p span {{ display: block; color: #fff; border-radius: 6px; padding: 4px 4px 3px; margin-top: 4px; font-size: 13px; }} .m p small {{ display: block; font-size: 11.5px; font-weight: 700; color: #6B7A77; margin-top: 4px; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 10px; }} .pp {{ border: 3px solid var(--c); border-radius: 12px; overflow: hidden; background: #fff; display: grid; grid-template-columns: 92px 1fr; }} .pp > b {{ background: var(--c); color: #fff; font-size: 25px; display: flex; align-items: center; justify-content: center; }} .pp div {{ padding: 8px 12px 10px; background: repeating-linear-gradient(135deg, #fff 0 9px, color-mix(in srgb, var(--c) 6%, #fff) 9px 18px); }} .pp div p {{ font-size: 13.5px; font-weight: 900; }} .pp div strong {{ font: 900 32px/1.1 Montserrat; color: var(--c); }} .pp div strong small {{ font: 900 14px 'Noto Sans JP'; }}
.q3 {{ border: 4px solid #E75620; border-radius: 14px; margin-top: 10px; overflow: hidden; background: repeating-linear-gradient(135deg, #FFF1E8 0 10px, #FFF8F3 10px 20px); }} .q3 .top {{ display: flex; align-items: center; gap: 20px; padding: 14px 18px 12px; }} .q3 .st {{ display: grid; gap: 7px; }} .q3 .st svg {{ filter: drop-shadow(0 2px 2px rgba(80,40,10,.25)); display: block; }}
.q3 .big {{ font-size: 33px; font-weight: 900; line-height: 1.3; }} .q3 .big b {{ color: #E75620; font: 900 50px/1 Montserrat; }} .q3 .big small {{ display: block; font-size: 14px; font-weight: 700; color: #5C6B68; margin-top: 4px; }}
.op {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; padding: 0 14px 14px; }} .op > div {{ background: #fff; border-radius: 10px; border: 2px solid #F0C4AE; text-align: center; padding: 10px 8px 11px; }} .op h3 {{ font-size: 16px; font-weight: 900; }} .op .n {{ font: 900 28px/1.25 Montserrat; }} .op .n small {{ font: 900 13px 'Noto Sans JP'; }} .op p {{ font-size: 12.5px; font-weight: 700; color: #4A5452; line-height: 1.5; margin-top: 3px; }} .op em {{ font-style: normal; display: block; font-size: 15px; font-weight: 900; color: #C92F42; margin-top: 5px; }}
.jo {{ background: #1F2A28; color: #fff; font-size: 16px; font-weight: 900; text-align: center; padding: 8px 10px 10px; }} .jo b {{ color: #FFD65C; }} .jo small {{ font-size: 11.5px; font-weight: 700; color: #C9D4D1; margin-left: 8px; }}
.fl {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 0 20px; padding: 12px 14px 12px; }} .fl > div {{ position: relative; text-align: center; border-radius: 10px; background: #EAF5F1; padding: 9px 6px 11px; }} .fl > div + div::before {{ content: ""; position: absolute; left: -16px; top: 50%; margin-top: -8px; border-left: 12px solid #177083; border-top: 8px solid transparent; border-bottom: 8px solid transparent; }} .fl i {{ font: 900 22px/1 Montserrat; color: #177083; display: block; }} .fl p {{ font-size: 14px; font-weight: 900; line-height: 1.5; margin-top: 5px; }} .fl .ng {{ background: #C92F42; color: #fff; }} .fl .ng i {{ color: #FFD65C; }}
.end {{ margin: 0 14px 14px; border-top: 2px dashed #B9D3CC; padding-top: 11px; text-align: center; font-size: 19px; font-weight: 900; line-height: 1.6; }} .end b {{ background: linear-gradient(transparent 62%, #FFD9C6 62%); }}
"""
def pao():
    m = lambda tiles, cap, who, c, sm="": f'<div class="m"><div class="r">{tiles}</div><p>{cap}' + (f'<span style="background:{c}">{who}</span>' if c else f'<small>{who}</small>') + '</p></div>'
    hand = m(kan("z5"), "白を暗槓", "自分でそろえた", "") + m(kan("z6"), "發を暗槓", "自分でそろえた", "") + m(kan("z7", 3), "中を大明槓", "南家が鳴かせた", S_) + m(kan("m1", 1), "一萬を大明槓", "西家が鳴かせた", W_) + m(ti("p2") + ti("p2"), "二筒", "ツモ", "")
    body = f'''<div class="bx"><h2>東家が、大三元＋四槓子をツモアガリ<small>1本場・親の役満は48,000点</small></h2><div class="hand">{hand}</div></div>
<div class="two"><div class="pp" style="--c:{S_}"><b>南家</b><div><p>大三元のパオ</p><strong>48,000<small> 点払う</small></strong></div></div><div class="pp" style="--c:{W_}"><b>西家</b><div><p>四槓子のパオ</p><strong>48,000<small> 点払う</small></strong></div></div></div>
<div class="q3"><div class="top"><div class="st">{stick(190) * 3}</div><div class="big">1本場の<b>300</b>点は、<br>だれが払う？</div></div>
<div class="op"><div><h3>2人で半分ずつ</h3><div class="n">150<small>点ずつ</small></div><p>点棒は100点が最小</p><em>払えない</em></div><div><h3 style="color:{S_}">南家が全部</h3><div class="n">300<small>点</small></div><p>先にパオになった</p><em>決め手がない</em></div><div><h3 style="color:{W_}">西家が全部</h3><div class="n">300<small>点</small></div><p>後からパオになった</p><em>決め手がない</em></div></div>
<div class="jo">「積み場は<b>鳴かせた者</b>が負担する」<small>Mリーグ公式ルール 第8章</small>　…でも、2人いる</div></div>
<div class="bx"><h2>穴が見つかったのは、証明が通ったあと</h2><div class="fl"><div><i>1</i><p>「2人で等分」と<br>ルールを決めた</p></div><div><i>2</i><p>その通りに動くと<br>証明できた</p></div><div><i>3</i><p>点数を点棒に<br>替えようとした</p></div><div class="ng"><i>4</i><p>150点は<br>払えない！</p></div></div>
<p class="end">証明できるのは<b>「決めたとおりに動くこと」</b>。<br>「決めたことが正しいこと」ではなかった。</p></div>'''
    return MC.page("たった300点が、だれも決められない", "Mリーグのルールをプログラムで厳密に書いたら見つかった「二重パオ」の穴", body, CSS,
                   "元の記事: shosy「Lean 4を用いてMリーグ（麻雀）ルールを形式化したところ、考慮漏れを発見した」（Qiita）。記事のアプリでは「最初にパオになった人が払う」と決め直している。パオ＝役満を確定させる牌を鳴かせた人の責任払い。リーチ棒は除く。")
if __name__ == "__main__": MS.OUT = OUT; MS.SHEETS = {"300": pao}; MS.PREFIX = "pao-"; MS.render(["300"])

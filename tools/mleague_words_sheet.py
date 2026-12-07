# -*- coding: utf-8 -*-
"""Mリーグ観戦でよく聞く言葉（16語）の1枚（Xの投稿用。2026-12-07 ユーザーの依頼）。
見た目は「全10チーム40人の1枚」（tools/mleague_teams_sheet.py）と同じ: 薄い緑の地・緑の見出しの左にMリーグのロゴ・右にまじゃすこのロゴ。
言葉と意味は記事 blog-mleague-kansen の「実況・解説でよく聞く言葉」と同じ（まず覚える8語＋ほかの8語）。ポイントの例も記事と同じ数字。
Mリーグのロゴはユーザーから受け取った画像（非公開の素材リポジトリ まじゃすこ素材/x/mleague-teams/src/mleague.png）。公開サイトには載せない。
出力: まじゃすこ素材/x/mleague-words/mleague-words.png
実行: python tools/mleague_words_sheet.py
"""
import io, os, pathlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-words")
T = pathlib.Path(ROOT, "assets", "tiles").as_uri()
def tl(c, w=22): return f'<img class="t" src="{T}/{c}.svg" style="width:{w}px">'
SLOT = '<span class="slot">?</span>'
# まず覚える8語: (言葉, 読み・別名, 絵, 意味)
FIRST = [
    ("テンパイ", "聴牌", tl("m2") + tl("m3") + SLOT, "あと1枚でアガれる状態"),
    ("リーチ", "", tl("m5-yoko", 29) + f'<img class="bo" src="{T}/ct1000.svg">', "テンパイを宣言して1,000点を出す。役が無くてもアガれる"),
    ("ダマ", "ダマテン", tl("m2") + tl("m3") + '<span class="sh">しーっ</span>', "テンパイでも、リーチをかけない。相手に気づかれにくい"),
    ("鳴き", "チー・ポン・カン", tl("m6-yoko", 29) + tl("m4") + tl("m5"), "人の捨て牌をもらって面子を作る"),
    ("放銃", "ほうじゅう・振り込み", tl("m9") + '<span class="ar">→ ロン</span>', "自分の捨てた牌でロンされる"),
    ("ベタオリ", "", '<span class="sf">安全な牌</span>', "アガリをあきらめて、安全な牌だけを捨てる"),
    ("連荘", "レンチャン", '<span class="oy">親</span><span class="x2">×2</span>', "同じ人が続けて親をする（親がアガる・流局で親がテンパイ）"),
    ("オーラス", "", '<span class="ol">南4局</span>', "最後の局。順位を上げるのに何点いるか（条件）が話題に"),
]
# ほかの8語: (言葉, 読み, 意味)
MORE = [
    ("ツモ／ロン", "", "自分で引いてアガる／人の捨てた牌でアガる"),
    ("押し引き", "おしひき", "攻め続けるか、守りに回るかの判断。解説でいちばんよく出る言葉"),
    ("ツモ切り／手出し", "", "引いた牌をそのまま捨てる／手の中の牌を捨てる。相手の手の進みを読む手がかり"),
    ("親かぶり", "おやかぶり", "子がツモでアガったとき、親が子より多く払うこと"),
    ("流局・ノーテン罰符", "ノーテンばっぷ", "だれもアガらずに終わる。テンパイしていない人が、テンパイの人に合計3,000点を払う"),
    ("裏ドラ", "うらドラ", "ドラ表示牌の下の牌によるドラ（リーチでアガった人だけ）"),
    ("満貫・跳満・倍満", "マンガン・ハネマン・バイマン", "点数の大きなアガリ。子の満貫は8,000点"),
    ("トップ・ラス", "", "1着・4着。Mリーグではラス（4着）を避けることがとても大事"),
]
PTS = [("1着", "45,000点", "+15.0", "+50", "+65.0", "p"), ("2着", "30,000点", "0.0", "+10", "+10.0", "p"), ("3着", "16,000点", "−14.0", "−10", "−24.0", "m"), ("4着", "9,000点", "−21.0", "−30", "−51.0", "m")]


def html():
    cards = "".join(f'<div class="cd"><div class="ic">{ic}</div><div class="tx"><b>{w}</b>{f"<small>{r}</small>" if r else ""}<p>{m}</p></div></div>' for w, r, ic, m in FIRST)
    more = "".join(f'<tr><th>{w}{f"<small>{r}</small>" if r else ""}</th><td>{m}</td></tr>' for w, r, m in MORE)
    pts = "".join(f'<tr><th>{a}</th><td>{b}</td><td class="{c_}">{c}</td><td class="u">{u}</td><td class="tot {c_}">{t}pt</td></tr>' for a, b, c, u, t, c_ in PTS)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=block" rel="stylesheet">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #EEF6F3; padding: 14px 22px 30px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; justify-content: space-between; background: #177083; color: #fff; border-radius: 8px; padding: 9px 16px; }}
header .ml {{ flex: none; background: #fff; border-radius: 8px; width: 74px; height: 62px; display: flex; align-items: center; justify-content: center; margin-right: 14px; }} header .ml img {{ max-height: 54px; max-width: 64px; display: block; }}
header h1 {{ flex: 1; font-size: 27px; font-weight: 900; line-height: 1.15; }} header h1 small {{ display: block; font-size: 12.5px; font-weight: 700; color: #DDF0EC; margin-top: 4px; }}
{LOGO_CSS}
.bar {{ display: flex; align-items: baseline; gap: 10px; color: #fff; background: #177083; border-radius: 6px 6px 0 0; padding: 4px 12px; font-size: 17px; font-weight: 900; margin-top: 10px; }}
.bar small {{ font-size: 11.5px; font-weight: 700; color: #DDF0EC; }} .bar.o {{ background: #E25A1C; }} .bar.o small {{ color: #FFE7DA; }}
.grid {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0; background: #fff; border: 1.5px solid #177083; border-top: 0; border-radius: 0 0 6px 6px; }}
.cd {{ display: flex; align-items: center; gap: 10px; padding: 9px 12px; border-bottom: 1px solid #DCE7E4; min-width: 0; }} .cd:nth-child(odd) {{ border-right: 1px solid #DCE7E4; }} .cd:nth-last-child(-n+2) {{ border-bottom: 0; }}
.ic {{ flex: none; width: 108px; height: 44px; display: flex; align-items: flex-end; justify-content: center; gap: 1px; }}
.tx {{ min-width: 0; }} .tx b {{ font-size: 19px; font-weight: 900; color: #177083; }} .tx small {{ font-size: 10.5px; font-weight: 800; color: #5E6B69; margin-left: 6px; }} .tx p {{ font-size: 12px; font-weight: 700; line-height: 1.45; margin-top: 1px; }}
img.t {{ display: block; }} img.bo {{ width: 40px; margin-left: 5px; align-self: center; }}
.slot {{ width: 22px; height: 30px; border: 2px dashed #E25A1C; border-radius: 4px; display: inline-flex; align-items: center; justify-content: center; color: #E25A1C; font-weight: 900; font-size: 14px; margin-left: 3px; }}
.sh {{ font-size: 12px; font-weight: 900; color: #6B7A77; align-self: center; margin-left: 5px; }} .ar {{ font-size: 13px; font-weight: 900; color: #E25A1C; align-self: center; margin-left: 5px; white-space: nowrap; }}
.sf, .ol {{ align-self: center; font-size: 13px; font-weight: 900; border-radius: 6px; padding: 4px 9px; white-space: nowrap; }} .sf {{ color: #16A05A; background: #E4F3EC; border: 2px solid #16A05A; }} .ol {{ color: #fff; background: #1F2A28; }}
.oy {{ align-self: center; width: 30px; height: 30px; border-radius: 50%; background: #E25A1C; color: #fff; font-size: 15px; font-weight: 900; display: inline-flex; align-items: center; justify-content: center; }} .x2 {{ align-self: center; font-size: 15px; font-weight: 900; color: #E25A1C; margin-left: 4px; }}
table {{ width: 100%; border-collapse: collapse; background: #fff; }}
.more th {{ width: 168px; text-align: left; font-size: 14px; font-weight: 900; color: #177083; padding: 6px 10px; border: 1px solid #8FA29D; background: #F4F9F7; line-height: 1.25; }} .more th small {{ display: block; font-size: 9.5px; color: #5E6B69; font-weight: 800; }}
.more td {{ font-size: 12px; font-weight: 700; padding: 6px 10px; border: 1px solid #8FA29D; line-height: 1.45; }}
.pt {{ display: grid; grid-template-columns: minmax(0, 1fr) 300px; gap: 12px; align-items: center; background: #fff; border: 1.5px solid #E25A1C; border-top: 0; border-radius: 0 0 6px 6px; padding: 10px 12px; }}
.pt .f {{ font-size: 15px; font-weight: 900; }} .pt .f em {{ font-style: normal; color: #E25A1C; }} .pt p {{ font-size: 11.5px; font-weight: 700; line-height: 1.55; margin-top: 4px; }} .pt p b {{ color: #E25A1C; }}
.pts {{ font-size: 12px; font-weight: 800; }} .pts th, .pts td {{ border-bottom: 1px solid #DCE7E4; padding: 3px 4px; text-align: right; white-space: nowrap; }} .pts th {{ text-align: left; }} .pts thead th {{ font-size: 9.5px; color: #5E6B69; font-weight: 800; text-align: right; }}
.pts .p {{ color: #1A237E; }} .pts .m {{ color: #C62828; }} .pts .u {{ color: #E25A1C; }} .pts .tot {{ font-weight: 900; font-size: 13px; }}
.cta {{ margin-top: 8px; font-size: 11.5px; font-weight: 700; color: #33403D; }} .cta b {{ color: #177083; }}
footer {{ position: absolute; left: 22px; right: 22px; bottom: 9px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><span class="ml">{MT.logo("mleague", "M")}</span><h1>Mリーグ観戦でよく聞く言葉<small>実況・解説についていける16語。まずは上の8語から</small></h1>{logo_html()}</header>
<div class="bar">まず覚える8語<small>これだけで、解説の話にだいたいついていける</small></div>
<div class="grid">{cards}</div>
<div class="bar">もう8語<small>解説でよく出る言葉</small></div>
<table class="more">{more}</table>
<div class="bar o">Mリーグのポイント<small>持ち点そのままではなく、ポイント（pt）で順位を決める</small></div>
<div class="pt"><div><div class="f">ポイント＝<em>素点</em>＋<em>順位点</em></div><p>素点は、終わったときの持ち点から30,000点を引いて、1,000点を1ptとして数えたもの。順位点は 1着+50・2着+10・3着−10・4着−30。<b>4着は−30が重いので、「ラスを避ける」が大きな見どころ</b>になります。</p></div>
<table class="pts"><thead><tr><th></th><th>持ち点</th><th>素点</th><th>順位点</th><th>ポイント</th></tr></thead><tbody>{pts}</tbody></table></div>
<div class="cta">同じ計算は、仲間内の麻雀でも使えます。<b>まじゃすこ</b>で持ち点・返し・順位点をMリーグと同じにすると、点数を入れるだけで同じポイントが出ます。</div>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>くわしくは「Mリーグの見方」</span></footer>
</body></html>"""


def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(html())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(1200)
        h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
        over = pg.evaluate("[...document.querySelectorAll('.cd, .ic, .tx, header h1, .pts, .more td')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        pg.set_viewport_size({"width": 794, "height": h}); print("高さ", h, "はみ出し", over)
        pg.screenshot(path=os.path.join(OUT, "mleague-words.png"), full_page=True); b.close()
    os.remove(hp)
    assert not over, over


if __name__ == "__main__":
    render()

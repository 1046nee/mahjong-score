# -*- coding: utf-8 -*-
"""Mリーガーが書いた本のまとめ（Xの投稿用の1枚。2026-12-11 ユーザーの依頼・同日作り直し）。
2026-12-11 ユーザーの指定: 縦に伸ばしすぎない／写真集・フォトエッセイは載せない（数が増えすぎる）／表紙は小さくてよいので、
人ごとに出している本の名前を列挙する／代表作1冊を表紙で見せる／文章を増やしてよい／Kindle＋（読み放題）は気にしない。
本の一覧は tools/data/mleaguer_books.json（人ごとの書名・年・ISBN）。国立国会図書館サーチ（opensearch・NDC 797）と
竹書房の書誌ページで集め、麻雀の本（戦術書・入門書・読み物・自伝）だけを残した。写真集・フォトエッセイ・DVD・雑誌は入れない。
表紙は代表作だけ。非公開の素材リポジトリ まじゃすこ素材/x/mleaguer-books/src/<ISBN>.jpg に置く（公開サイトには載せない）。
出力: まじゃすこ素材/x/mleaguer-books/mleaguer-books.png
実行: python tools/mleaguer_books_sheet.py
"""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
from bust import img_tag  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleaguer-books"); SRC = os.path.join(OUT, "src")
DATA = json.load(open(os.path.join(ROOT, "tools", "data", "mleaguer_books.json"), encoding="utf-8"))
# 書店・Amazon で買える市販の本（ISBN のある本）だけ数える。note・X・ブログの投稿や同人誌は入れない（2026-12-11 ユーザーの指定）
for _p in DATA["people"]: _p["books"] = [b for b in _p["books"] if len(b.get("isbn", "")) == 13]
DATA["people"] = [p for p in DATA["people"] if p["books"]]
TODAY = "2026年12月11日"
# 人ごとの色（カードの名前の帯）。チームは移籍があるので書かず、色は見分けのためだけ
PAL = ["#177083", "#2FA05A", "#7B4BA8", "#1E8FD0", "#C92F42", "#B8860B", "#4261AA", "#E07A1F", "#0F8C7E", "#A23E8C"]


def img(isbn): return "file:///" + os.path.join(SRC, isbn + ".jpg").replace("\\", "/")


def person(p, k):
    books = sorted(p["books"], key=lambda b: b["y"], reverse=True)
    rep = p.get("rep") or books[0].get("isbn")
    cv = f'<span class="cv"><img src="{img(rep)}"></span>' if rep and os.path.exists(os.path.join(SRC, rep + ".jpg")) else ""
    li = "".join(f'<li{" class=r" if b.get("isbn") == rep else ""}><i>{b["y"]}</i>{b["t"]}</li>' for b in books)
    note = f'<p class="nt">{p["note"]}</p>' if p.get("note") else ""
    return (f'<div class="pc" style="--c:{PAL[k % len(PAL)]}"><div class="ph">{img_tag(p["name"], "fc", face=True)}<b>{p["name"]}</b><span>{len(books)}冊</span></div>'
            f'<div class="pb">{cv}<div><ul>{li}</ul>{note}</div></div></div>')


def html():
    ppl = sorted(DATA["people"], key=lambda p: (-len(p["books"]), -max(b["y"] for b in p["books"]), p["name"]))
    total = len({b["isbn"] or b["t"] for p in ppl for b in p["books"]})      # 共著は1冊と数える
    multi = [p for p in ppl if len(p["books"]) > 1]; single = [p for p in ppl if len(p["books"]) == 1]
    cards = "".join(person(p, k) for k, p in enumerate(multi))
    ones = "".join(f'<div class="one" style="--c:{PAL[(len(multi) + k) % len(PAL)]}">{f"<img src={chr(34)}{img(p[chr(114)+chr(101)+chr(112)])}{chr(34)}>" if os.path.exists(os.path.join(SRC, p["rep"] + ".jpg")) else ""}<div><b>{img_tag(p["name"], "fc2", face=True)}{p["name"]}</b><p><i>{p["books"][0]["y"]}</i>{p["books"][0]["t"]}</p></div></div>' for k, p in enumerate(single))
    rel = "".join(f'<div class="rb"><span class="cv"><img src="{img(r["isbn"])}"></span><b>{r["t"]}</b><p>{r["s"]}</p></div>' for r in DATA["related"])
    new26 = sum(1 for p in ppl for b in p["books"] if b["y"] == 2026)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=swap" rel="stylesheet"><style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 28px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 9px 12px; }}
header h1 {{ flex: 1; font-size: 26px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.lead {{ background: #fff; border-radius: 10px; padding: 8px 12px; margin-top: 7px; display: grid; grid-template-columns: auto 1fr; gap: 12px; align-items: center; }}
.lead .n {{ font-size: 13px; font-weight: 900; color: #33403D; white-space: nowrap; }} .lead .n em {{ font-style: normal; font-size: 40px; color: #177083; line-height: 1; }}
.lead p {{ font-size: 11.5px; font-weight: 700; line-height: 1.6; color: #33403D; }} .lead p b {{ color: #E75620; }}
.grid {{ column-count: 4; column-gap: 7px; margin-top: 7px; }}
.pc {{ break-inside: avoid; background: #fff; border-radius: 9px; margin-bottom: 7px; overflow: hidden; }}
.ph {{ display: flex; align-items: baseline; justify-content: space-between; background: var(--c); color: #fff; padding: 3px 9px; }}
.ph b {{ font-size: 13px; font-weight: 900; margin-right: auto; }} .ph {{ align-items: center !important; gap: 5px; }} .ph .fc {{ width: 24px; height: 24px; border-radius: 50%; background: #fff; border: 1.5px solid #fff; object-fit: cover; flex: none; margin: -1px 0; }}
.fc2 {{ width: 18px; height: 18px; border-radius: 50%; background: color-mix(in srgb, var(--c) 18%, #fff); object-fit: cover; vertical-align: -4px; margin-right: 3px; }}      /* 3D動画の顔（2026-12-11 ユーザーの希望: Mリーガーの名前には顔を）。名簿にいない元Mリーガーは無し */ .ph span {{ font-size: 11px; font-weight: 900; opacity: .9; }}
.pb {{ display: flex; gap: 5px; padding: 4px 6px 6px; }} .pb > div {{ min-width: 0; flex: 1; }}
.cv {{ flex: none; width: 34px; }} .cv img {{ width: 34px; display: block; box-shadow: 0 1px 4px rgba(0,0,0,.3); border-radius: 2px; }}
ul {{ list-style: none; }} li {{ font-size: 9px; font-weight: 700; line-height: 1.35; color: #33403D; padding-left: 24px; text-indent: -24px; }}
li i {{ font-style: normal; display: inline-block; width: 24px; text-indent: 0; color: #8A9A97; font-weight: 800; }} li.r {{ color: var(--c); font-weight: 900; }}
.nt {{ font-size: 9px; font-weight: 700; color: #6B7A77; line-height: 1.4; margin-top: 3px; border-top: 1px dashed #E3ECEA; padding-top: 3px; }}
.box {{ background: #fff; border-radius: 10px; padding: 8px 11px 9px; margin-bottom: 7px; }}
.ones {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 5px 8px; }} .one {{ display: flex; gap: 5px; align-items: center; border: 2px solid var(--c); background: color-mix(in srgb, var(--c) 10%, #fff); border-radius: 8px; padding: 3px 5px; }} .one b {{ color: color-mix(in srgb, var(--c) 70%, #1F2A28); }} .one img {{ width: 26px; flex: none; box-shadow: 0 1px 3px rgba(0,0,0,.3); }} .one b {{ font-size: 11px; font-weight: 900; }} .one p {{ font-size: 9px; font-weight: 700; color: #33403D; line-height: 1.3; }} .one i {{ font-style: normal; color: #8A9A97; margin-right: 3px; }} .onebox h2 em {{ color: #177083; }}
h2 {{ font-size: 15px; font-weight: 900; margin-bottom: 5px; }} h2 em {{ font-style: normal; color: #7B4BA8; }} h2 small {{ font-size: 11px; color: #5E6B69; font-weight: 800; margin-left: 6px; }}
.rel {{ display: grid; grid-template-columns: repeat(11, minmax(0, 1fr)); gap: 6px; }}
.rb .cv {{ width: auto; height: 82px; display: flex; align-items: flex-end; justify-content: center; }} .rb .cv img {{ width: auto; max-width: 100%; max-height: 82px; }}
.rb b {{ display: block; font-size: 9px; font-weight: 900; line-height: 1.3; margin-top: 3px; }} .rb p {{ font-size: 8.5px; font-weight: 700; color: #6B7A77; line-height: 1.3; }}
.src {{ font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 6px; line-height: 1.5; }}
/* キャッチーな見た目（2026-12-11）: 人ごとに色の太い枠＋名前の帯、中はしま模様。箱は太い枠＋塗った見出しの帯 */
.lead {{ border: 3px solid #177083; background: repeating-linear-gradient(135deg, #E4F3EC 0 9px, #F6FBF9 9px 18px); }}
.pc {{ border: 2.5px solid var(--c); }} .pb {{ background: repeating-linear-gradient(135deg, color-mix(in srgb, var(--c) 9%, #fff) 0 7px, #fff 7px 14px); }}
.box {{ border: 3px solid #7B4BA8; overflow: hidden; padding-top: 0; background: repeating-linear-gradient(135deg, #F3EEFA 0 9px, #FCFAFE 9px 18px); }}
.box.onebox {{ border-color: #177083; background: repeating-linear-gradient(135deg, #E4F3EC 0 9px, #F6FBF9 9px 18px); }}
.box h2 {{ margin: 0 -11px 7px; padding: 3px 11px 4px; background: #7B4BA8; color: #fff; }} .box.onebox h2 {{ background: #177083; }} .box h2 em {{ color: #FFE08A; }} .box h2 small {{ color: #fff; opacity: .85; }}
.one {{ background: #fff !important; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 8px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><h1>Mリーガーが書いた麻雀の本、人ごとに全部並べた<small>{len(ppl)}人・{total}冊　戦術書・入門書・読み物（{TODAY}時点）</small></h1>{logo_html()}</header>
<div class="lead"><div class="n"><em>{total}</em>冊</div>
<p>{DATA["lead"]}　2026年に出た本だけでも<b>{new26}冊</b>。表紙は1人1冊（色の濃い書名がその本）。</p></div>
<div class="grid">{cards}</div>
<div class="box onebox"><h2>1冊ずつ<small>{len(single)}人</small></h2><div class="ones">{ones}</div></div>
<div class="box"><h2>Mリーガーを<em>描いた・語った</em>本<small>マンガ・名鑑・対談集など</small></h2><div class="rel">{rel}</div></div>
<p class="src">Mリーガー（元Mリーガーを含む）が書いた・監修した麻雀の本（共著を含む）。書店・Amazonで買える市販の本（ISBNのある本）だけで、noteやSNSの投稿は数えない。国立国会図書館サーチと出版社の書誌ページで確かめた。写真集・フォトエッセイ・DVD・雑誌は入れていない。年は発行年。</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>国立国会図書館サーチ・出版社の書誌情報をもとに作成</span></footer>
<script>document.fonts.ready.then(() => {{ Promise.all([...document.images].map(i => i.complete ? 1 : new Promise(r => i.onload = i.onerror = r))).then(() => document.body.dataset.fit = 1); }});</script>
</body></html>"""


def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(html())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(500)
        h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
        from catchy import CENTER_JS; print("文字の上下のずれ", pg.evaluate(CENTER_JS))
        from catchy import OVERLAP_JS; print("札と文字の重なり", pg.evaluate(OVERLAP_JS))
        over = pg.evaluate("[...document.querySelectorAll('li, .ph b, .rb b, header h1')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        bad = pg.evaluate("[...document.images].filter(i => !i.naturalWidth).map(i => i.src.slice(-20))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleaguer-books.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over, "読めない画像", bad)
    os.remove(hp)


if __name__ == "__main__":
    render()

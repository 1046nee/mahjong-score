# -*- coding: utf-8 -*-
"""Mリーガーが主人公・モデルのマンガ（Xの投稿用の1枚。2026-12-11 ユーザーの依頼）。
作品・作者・巻・発売日・内容は竹書房の書誌ページ（近代麻雀コミックス・近代麻雀戦術シリーズの一覧。2026-12-11 に取得）。
多井隆晴が『オーラ打ち！言霊マンボ』の主人公のモデルなのは Wikipedia の多井隆晴の記事。『aki』の映画化は二階堂亜樹の記事。
表紙は非公開の素材リポジトリ まじゃすこ素材/x/mleague-manga/src/<ISBN>.jpg（竹書房の書誌ページの画像）。公開サイトには載せない。
出力: まじゃすこ素材/x/mleague-manga/mleague-manga.png
実行: python tools/mleague_manga_sheet.py
"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402
from bust import img_tag  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-manga"); SRC = os.path.join(OUT, "src")
# (表紙のISBN[複数可], 作品名, 主役のMリーガー, 関わり, 作者, 巻・発売, 内容, 区分)
W = [
    (["9784801933903"], "泣き虫マーメイド 魚谷侑未物語", "魚谷侑未", "主人公", "三尾じゅん太・原作 須田良規", "全1巻・2022年12月", "プロ試験はギリギリ合格の劣等生から、小さな身体で卓上を泳ぐまでの人生", "伝記"),
    (["9784801936997", "9784801939509"], "朱色のステラ 伊達朱里紗", "伊達朱里紗", "主人公", "笹倉綾人", "全2巻・2023年9月〜2024年4月", "声優とプロ雀士の二刀流。Mリーグまでの道", "伝記"),
    (["9784801944046", "9784801948891"], "明け凪のメーテル 瑞原明奈物語", "瑞原明奈", "主人公・監修", "カタケイ・須田良規", "2巻まで・2025年4月〜2026年4月", "映画が大好きだった少女が麻雀のドラマ性にひかれ、結婚を経てMリーグへ", "伝記"),
    (["9784801929074", "9784801944435", "9784801995727"], "追憶のM", "Mリーガーたち", "主人公", "しおざき忍・原作 ZERO", "全5巻＋熱狂編4巻・2021年〜2026年11月", "Mリーガー一人ひとりの、麻雀と出会うまで・プロになるまでの人生を描く", "伝記"),
    (["9784812476963"], "aki", "二階堂亜樹", "協力（自伝的作品）", "大崎充", "全2巻・2011年〜2012年", "雀荘の家に生まれた亜樹の半生。2017年に『女流闘牌伝 aki-アキ-』として映画化", "伝記"),
    (["9784812464359"], "オーラ打ち！言霊マンボ", "多井隆晴", "主人公のモデル", "片山まさゆき", "全2巻・2006年", "「大口叩いて勝ちまくる」天才麻雀プロ・多口万棒。闘牌は全て実戦譜から", "モデル"),
    (["9784801937468"], "マンガでわかる小林剛の麻雀必勝法", "小林剛", "戦術の監修", "谷和也・小林剛", "全1巻・2023年10月", "小林剛の戦術を6ページずつのマンガで。どこから読んでも強くなれる", "戦術"),
    (["9784801982567"], "ピークアウト", "渋川難波", "闘牌監修", "塚脇永久", "5巻まで・2024年3月〜2026年9月", "トッププロがしのぎを削る世界に挑んだ少年の物語。対局シーンを渋川難波が監修", "監修"),
]
TAG = {"伝記": ("#C92F42", "本人の物語"), "モデル": ("#7B4BA8", "モデル"), "戦術": ("#177083", "戦術マンガ"), "監修": ("#E07A1F", "闘牌を監修")}


def img(i): return "file:///" + os.path.join(SRC, i + ".jpg").replace("\\", "/")


def team_col(n):
    for t, ps in MT.TEAMS:
        if any(p == n for p, _ in ps): return MT.TCOL[t][0]
    return "#8A9A97"


def card(isbns, t, who, rel, au, vol, txt, kind):
    c, lab = TAG[kind]
    ov = {1: 0, 2: 38, 3: 62}[len(isbns)]
    cv = "".join(f'<img src="{img(i)}" style="z-index:{9 - k};margin-left:{-ov if k else 0}px">' for k, i in enumerate(isbns))
    return (f'<div class="w" style="--k:{c}"><span class="tg">{lab}</span><div class="cv">{cv}</div><b>{t}</b>'
            f'<p class="who" style="--c:{team_col(who)}">{img_tag(who, "fc", face=True)}<em>{who}</em>{rel}</p><p class="tx">{txt}</p><p class="mt">{au}<br>{vol}</p></div>')


def html():
    cards = "".join(card(*w) for w in W)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=swap" rel="stylesheet"><style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 28px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 9px 12px; }}
header h1 {{ flex: 1; font-size: 26px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.lead {{ background: #fff; border-radius: 10px; padding: 7px 12px; margin-top: 7px; font-size: 11.5px; font-weight: 700; line-height: 1.6; color: #33403D; }} .lead b {{ color: #C92F42; }}
.grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 7px; margin-top: 7px; }}
.w {{ background: #fff; border-radius: 10px; padding: 8px 9px 9px; position: relative; display: flex; flex-direction: column; }}
.tg {{ position: absolute; top: 6px; right: 6px; z-index: 20; font-size: 9px; font-weight: 900; color: #fff; background: var(--k); border-radius: 4px; padding: 0 5px; }}
.cv {{ height: 150px; overflow: hidden; display: flex; align-items: flex-end; justify-content: center; padding-top: 4px; }}
.cv img {{ height: 140px; width: auto; display: block; box-shadow: 0 2px 6px rgba(0,0,0,.3); border-radius: 2px; position: relative; }}
.w b {{ display: block; font-size: 13px; font-weight: 900; line-height: 1.3; margin-top: 7px; }}
.who {{ font-size: 10px; font-weight: 800; color: #6B7A77; margin-top: 3px; }} .who em {{ font-style: normal; font-size: 12px; font-weight: 900; color: #fff; background: var(--c); border-radius: 4px; padding: 0 5px 1px; margin-right: 4px; }}
.tx {{ font-size: 10.5px; font-weight: 700; line-height: 1.5; color: #33403D; margin-top: 4px; }}
.mt {{ font-size: 9px; font-weight: 700; color: #8A9A97; line-height: 1.4; margin-top: auto; padding-top: 4px; }}
.src {{ font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 6px; line-height: 1.5; }}
/* キャッチーな見た目（2026-12-11）: 作品ごとに種類の色の太い枠＋上の色帯、表紙の後ろはしま模様 */
.lead {{ border: 3px solid #C92F42; background: repeating-linear-gradient(135deg, #FCECEE 0 9px, #FFF8F9 9px 18px); font-size: 12px; }}
.w {{ border: 3px solid var(--k); overflow: hidden; padding: 0 9px 9px; }}
.tg {{ position: static; display: block; margin: 0 -9px; border-radius: 0; text-align: center; font-size: 11px; padding: 2px 0 3px; }}
.cv {{ margin: 0 -9px; padding: 8px 0 6px; height: 160px; background: repeating-linear-gradient(135deg, color-mix(in srgb, var(--k) 14%, #fff) 0 8px, color-mix(in srgb, var(--k) 5%, #fff) 8px 16px); }}
.who {{ display: flex; align-items: center; flex-wrap: wrap; gap: 0 4px; }} .who .fc {{ width: 26px; height: 26px; border-radius: 50%; background: color-mix(in srgb, var(--c) 20%, #fff); border: 2px solid var(--c); object-fit: cover; flex: none; }}      /* 3D動画の顔（2026-12-11） */
footer {{ position: absolute; left: 14px; right: 14px; bottom: 8px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><h1>Mリーガーが主人公のマンガ、8作品<small>本人の半生を描いた物語から、主人公のモデル・闘牌の監修まで</small></h1>{logo_html()}</header>
<p class="lead">対局を見ているだけでは分からない<b>「麻雀と出会うまで」「プロになるまで」</b>が描かれているのが伝記マンガ。推しの選手の作品から読むのがおすすめ。<br>『追憶のM』は1冊で何人ものMリーガーの人生を描くシリーズで、熱狂編は2026年11月に4巻が出たばかり。</p>
<div class="grid">{cards}</div>
<p class="src">作品・作者・巻・発売日・内容は竹書房の書誌ページ（2026年12月11日時点）。名前の札の色は今季のチームの色（灰は今季はMリーガーでない選手）。</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>竹書房の書誌情報をもとに作成</span></footer>
<script>document.fonts.ready.then(() => {{ Promise.all([...document.images].map(i => i.complete ? 1 : new Promise(r => i.onload = i.onerror = r))).then(() => document.body.dataset.fit = 1); }});</script>
</body></html>"""


def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(html())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(400)
        h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
        from catchy import CENTER_JS; print("文字の上下のずれ", pg.evaluate(CENTER_JS))
        from catchy import OVERLAP_JS; print("札と文字の重なり", pg.evaluate(OVERLAP_JS))
        over = pg.evaluate("[...document.querySelectorAll('.w b, .who, .tx, .mt')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        bad = pg.evaluate("[...document.images].filter(i => !i.naturalWidth).map(i => i.src.slice(-24))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleague-manga.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over, "読めない画像", bad)
    os.remove(hp)


if __name__ == "__main__":
    render()

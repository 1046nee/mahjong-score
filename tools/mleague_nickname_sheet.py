# -*- coding: utf-8 -*-
"""Mリーガーの異名（キャッチフレーズ）一覧（Xの投稿用の1枚。2026-12-11 ユーザーの依頼）。
今季（2026-27）の40人。異名は Wikipedia の各選手の記事の「キャッチフレーズ」と、2026-27版の異名のまとめ（pirorikin.blog）で確かめた。
萩原聖人は2025年10月に「R･M･O!」に変わった（前は「雪原の求道者」）。
2026-12-20 に確かめ直した（ユーザーの指摘）: 浅見真紀＝聡明なるバイプレイヤー・中田花奈＝才媛インフィニティ（2026-27から）・下石戟＝鬼神（第六天魔王は協会のサイトの異名）・
  尻無濱航＝ついてこい俺の麻雀（ヴァース）（天然王子ワタルは最強戦の異名）。出典は各選手の Wikipedia と雀士名鑑（キンマWeb）。
出力: まじゃすこ素材/x/mleague-nickname/mleague-nickname.png
実行: python tools/mleague_nickname_sheet.py
"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402
from bust import img_tag  # noqa: E402
from catchy import CSS as CY, FONT_LINK  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-nickname")
NICK = {
    "石井一馬": ("三冠王（トリプルクラウン）", ""), "三浦智博": ("変幻自在の感覚派", ""), "逢川恵夢": ("天真爛漫ドリーマー", ""), "HIRO柴田": ("紅顔のアサシン", ""),
    "園田賢": ("卓上の魔術師", ""), "鈴木たろう": ("ゼウスの選択", ""), "浅見真紀": ("聡明なるバイプレイヤー", "前は「守備を忘れた特攻シンデレラ」"), "渡辺太": ("麻雀シンギュラリティ", ""),
    "二階堂亜樹": ("卓上の舞姫", ""), "勝又健志": ("麻雀IQ220", "麻雀軍師とも"), "永井孝典": ("三河の猛将", ""), "内川幸太郎": ("真紅の烈風", "手順マエストロとも"),
    "岡田紗佳": ("完全武装アフロディーテ", ""), "堀慎吾": ("小さな天才", ""), "阿久津翔太": ("我慢が嫌いな喰いしん坊", ""), "尻無濱航": ("ついてこい俺の麻雀（ヴァース）", ""),
    "佐々木寿人": ("魔王", "麻雀攻めダルマとも"), "高宮まり": ("レディ・ベルセルク", ""), "伊達朱里紗": ("朱きヴァルキュリア", ""), "滝沢和典": ("麻雀バガボンド", ""),
    "多井隆晴": ("最速最強", ""), "白鳥翔": ("麻雀ハイブリッド", ""), "松本吉弘": ("卓上のヒットマン", ""), "日向藍子": ("笑顔のサンシャイン", "ラブフェニックスとも"),
    "茅森早香": ("天才すぎるオンナ雀士", ""), "醍醐大": ("孤高の探求者", ""), "竹内元太": ("無敵のタイタン", ""), "佐野ひなこ": ("麻雀小悪魔", ""),
    "萩原聖人": ("R･M･O!", "2025年10月から。前は「雪原の求道者」"), "瀬戸熊直樹": ("卓上の暴君", ""), "黒沢咲": ("強気のヴィーナス", ""), "本田朋広": ("北陸の役満プリンス", ""),
    "鈴木大介": ("二刀流ブルドーザー", ""), "中田花奈": ("才媛インフィニティ", "2026-27から。前は「純卓のインフルエンサー」"), "下石戟": ("鬼神", ""), "東城りお": ("ミス・パーフェクト", ""),
    "瑞原明奈": ("気高き女海賊", ""), "鈴木優": ("戦闘民族", ""), "仲林圭": ("龍を継ぐ者", ""), "朝倉康心": ("天馬行空", ""),
}
WORDS = [("卓上の", "卓上の魔術師・卓上の舞姫・卓上のヒットマン・卓上の暴君"), ("麻雀", "麻雀シンギュラリティ・麻雀バガボンド・麻雀ハイブリッド・麻雀IQ220・麻雀小悪魔"),
         ("魔", "魔王・卓上の魔術師・麻雀小悪魔")]


def html():
    cards = ""
    for t, ps in sorted(MT.TEAMS, key=lambda x: MT.INFO[x[0]][2]):
        c1, c2 = MT.TCOL[t]; key = MT.INFO[t][0]
        fg = "#1F1F1F" if t == "TEAM RAIDEN / 雷電" else "#fff"
        pl = "".join(f'<div class="pl tile">{img_tag(n, cls="bu bu3")}<div><b{" class=lg3" if len(NICK[n][0]) > 9 else (" class=lg2" if len(NICK[n][0]) > 6 else "")}><q>「</q>{NICK[n][0]}<q>」</q></b><span class="pill">{n}</span>{f"<small>{NICK[n][1]}</small>" if NICK[n][1] else ""}</div></div>' for n, _ in ps)
        cards += f'<div class="tm cy" style="--c:{c1};--t2:{c2};--f:{fg}"><span class="wm">{MT.logo(key, t)}</span><div class="hd"><span class="lg">{MT.logo(key, t)}</span><span>{t}</span></div><div class="pls">{pl}</div></div>'
    words = "".join(f'<div><b>「{w}」</b><p>{x}</p></div>' for w, x in WORDS)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
{FONT_LINK}<style>
{CY}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 28px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 9px 12px; }}
header h1 {{ flex: 1; font-size: 26px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 7px; margin-top: 8px; }}
.tm .hd {{ font-size: 12.5px; }} .tm .wm {{ width: 110px; height: 110px; right: -10px; bottom: -10px; opacity: .13; filter: grayscale(.2); }} .tm .wm img {{ object-fit: contain; }}
.hd .lg {{ width: 24px; height: 24px; background: #fff; border-radius: 6px; display: flex; align-items: center; justify-content: center; }} .hd .lg img {{ max-width: 22px; max-height: 22px; }} .hd .lg .ph {{ width: 20px; height: 20px; font-size: 8px; }}
.pls {{ position: relative; display: grid; grid-template-columns: 1fr 1fr; gap: 5px; padding: 6px; }}
.pl {{ display: flex; gap: 6px; align-items: center; padding: 5px 6px; min-width: 0; }} .pl > div {{ min-width: 0; }}
.pl .bu {{ flex: none; width: 50px; height: 50px; }}
.pl b {{ display: block; font-size: 14.5px; font-weight: 900; line-height: 1.25; color: #1F2A28; letter-spacing: -.01em; }} .pl b.lg2 {{ font-size: 12.5px; }} .pl b.lg3 {{ font-size: 11px; }}
.pl q {{ quotes: none; color: var(--c); font-weight: 900; }}
.pl .pill {{ font-size: 10px; margin: 4px 0 1px; }}
.pl small {{ display: block; font-size: 9px; font-weight: 700; color: #6B7A77; margin-top: 3px; line-height: 1.3; }}
.wd {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-top: 7px; }}
.wd div {{ background: repeating-linear-gradient(135deg, #FFF4D6 0 8px, #FFFBEF 8px 16px); border: 3px solid #D4A017; border-radius: 10px; padding: 6px 10px; color: #1F2A28; }} .wd b {{ font-size: 14px; font-weight: 900; color: #8A6406; }} .wd p {{ font-size: 10.5px; font-weight: 700; line-height: 1.45; color: #33403D; }}
.src {{ font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 6px; line-height: 1.5; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 8px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><h1>実況で呼ばれる、Mリーガー40人の異名<small>選手が登場するとき名前の前につく「二つ名」。2026-27シーズン</small></h1>{logo_html()}</header>
<div class="grid">{cards}</div>
<div class="wd">{words}</div>
<p class="src">Wikipedia の各選手の記事の「キャッチフレーズ」と、2026-27シーズン版の異名のまとめで確かめた（2026年12月20日時点）。異名は変わることがある。</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>2026年12月20日時点</span></footer>
<script>document.fonts.ready.then(() => {{
  // 1行に入る異名は、字を小さくして1行に（2026-12-20 ユーザーの指定）。9px まで小さくしても入らないものは、もとの大きさで2行
  document.querySelectorAll(".pl b").forEach(b => {{
    const s0 = parseFloat(getComputedStyle(b).fontSize); b.style.whiteSpace = "nowrap"; let s = s0;
    while (b.scrollWidth > b.clientWidth + .5 && s > 9) {{ s -= .25; b.style.fontSize = s + "px"; }}
    if (b.scrollWidth > b.clientWidth + .5) {{ b.style.whiteSpace = ""; b.style.fontSize = ""; }}
  }});
  document.body.dataset.fit = 1;
}});</script>
</body></html>"""


def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(html())
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None); pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(400)
        h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
        from catchy import CENTER_JS; print("文字の上下のずれ", pg.evaluate(CENTER_JS))
        from catchy import OVERLAP_JS; print("札と文字の重なり", pg.evaluate(OVERLAP_JS))
        over = pg.evaluate("[...document.querySelectorAll('.pl b, .pl span, .hd')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleague-nickname.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over)
    os.remove(hp)


if __name__ == "__main__":
    render()

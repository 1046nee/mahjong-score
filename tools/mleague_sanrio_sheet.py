# -*- coding: utf-8 -*-
"""Mリーグ×サンリオキャラクターズの「チーム×キャラ」の組み合わせ一覧（Xの投稿用の1枚。2026-12-11 ユーザーの依頼）。
組み合わせ・商品名・値段・写真は丸善ジュンク堂ネットストア（Mリーグのオフィシャルショップの公式EC）の商品データ
（商品名に「チーム名|キャラ名」が入っている。2026-12-11 に取得）。コラボの発表は m-league.jp のお知らせ（2025-09-15）。
写真は非公開の素材リポジトリ まじゃすこ素材/x/mleague-sanrio/src/<商品番号>.jpg。公開サイトには載せない。
出力: まじゃすこ素材/x/mleague-sanrio/mleague-sanrio.png
実行: python tools/mleague_sanrio_sheet.py
"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-sanrio"); SRC = os.path.join(OUT, "src")

# チーム, ロゴのキー, キャラ, ぬいぐるみ, マスコット, 選手アクスタ, フォト風カード, ひとこと（キャラの組み合わせの見どころ）
PAIRS = [
    ("EARTH JETS", "earthjets", "ハンギョドン", "2110000149680", "2110000149789", "2110000148980", "2110000149086", "緑のユニフォームが半魚人の色にぴったり"),
    ("赤坂ドリブンズ", "drivens", "けろけろけろっぴ", "2110000149697", "2110000149796", "2110000148997", "2110000149093", "チームの黄緑とカエルの緑"),
    ("EX風林火山", "furinkazan", "キキ&ララ", "2110000149703", "2110000149802", "2110000149000", "2110000149109", "唯一の2人組。ぬいぐるみも2体セット"),
    ("KADOKAWAサクラナイツ", "sakura", "マイメロディ", "2110000149710", "2110000149819", "2110000149017", "2110000149116", "ピンク同士の組み合わせ"),
    ("KONAMI麻雀格闘倶楽部", "konami", "ハローキティ", "2110000149727", "2110000149826", "2110000149024", "2110000149123", "赤いユニフォームとキティの赤リボン"),
    ("渋谷ABEMAS", "abemas", "ポムポムプリン", "2110000149734", "2110000149833", "2110000149031", "2110000149130", "金色のチームに黄色のプリン"),
    ("セガサミーフェニックス", "phoenix", "バッドばつ丸", "2110000149741", "2110000149840", "2110000149048", "2110000149147", "オレンジの不死鳥に、いたずら好きのペンギン"),
    ("TEAM RAIDEN / 雷電", "raiden", "クロミ", "2110000149758", "2110000149857", "2110000149055", "2110000149154", "黄と黒の雷電に、黒が似合うクロミ"),
    ("BEAST X", "beastx", "ポチャッコ", "2110000149765", "2110000149864", "2110000149062", "2110000149161", "紺のユニフォームのポチャッコ"),
    ("U-NEXT Pirates", "pirates", "シナモロール", "2110000149772", "2110000149871", "2110000149079", "2110000149178", "水色同士。海賊のシナモン"),
]
PRICE = {"2110000149703": "7,700円（2体）", "2110000149802": "5,500円（2体）", "2110000149017": "2,970円", "2110000149079": "2,970円", "2110000149048": "2,970円"}
SETS = [("2110000150402", "アクリルスタンド", "10チームセット 9,900円／ブラインド 990円"), ("2110000150419", "アクリルキーホルダー", "セット 9,900円／ブラインド 990円"),
        ("2110000150440", "缶バッジ", "セット 6,600円／ブラインド 660円"), ("2110000150426", "ステッカー", "セット 5,500円／ブラインド 550円"),
        ("2110000150433", "コレクションカード", "セット 5,500円／ブラインド 550円")]


def trim(h):
    """白い余白を切った写真（小さく写らないように。全体は切らない）"""
    from PIL import Image, ImageChops
    op = os.path.join(SRC, f"trim_{h}.png")
    if not os.path.exists(op):
        im = Image.open(os.path.join(SRC, h + ".jpg")).convert("RGB")
        diff = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).convert("L").point(lambda v: 255 if v > 18 else 0)
        bb = diff.getbbox() or (0, 0, *im.size); pad = 6
        im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), min(im.height, bb[3] + pad))).save(op)
    return "file:///" + op.replace("\\", "/")


def cutout(h):
    """ぬいぐるみの写真の白い地を透かし、下の小さな表記の行を外した PNG（色の丸の上にのせるため）"""
    from PIL import Image, ImageDraw
    import numpy as np
    op = os.path.join(SRC, f"cut_{h}.png")
    if not os.path.exists(op):
        im = Image.open(os.path.join(SRC, h + ".jpg")).convert("RGB"); w, hh = im.size
        mk = im.copy()
        for x, y in [(0, 0), (w - 1, 0), (0, hh - 1), (w - 1, hh - 1), (w // 2, 0), (w // 2, hh - 1), (0, hh // 2), (w - 1, hh // 2)]:
            ImageDraw.floodfill(mk, (x, y), (255, 0, 255), thresh=28)
        a = np.array(mk); alpha = np.where((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255), 0, 255).astype("uint8")
        rows = np.where(alpha.max(1) > 0)[0]
        runs, st = [], rows[0]
        for i in range(1, len(rows)):
            if rows[i] != rows[i - 1] + 1: runs.append((st, rows[i - 1])); st = rows[i]
        runs.append((st, rows[-1])); y0, y1 = max(runs, key=lambda r: r[1] - r[0])      # いちばん高い塊＝キャラ（下の表記の行は外す）
        alpha[:y0] = 0; alpha[y1 + 1:] = 0
        out = im.convert("RGBA"); out.putalpha(Image.fromarray(alpha))
        out.crop(out.getbbox()).save(op)
    return "file:///" + op.replace("\\", "/")


def card(t, key, ch, plush, masc, acs, pc, note):
    c1, c2 = MT.TCOL[t]
    fg = "#1F1F1F" if t == "TEAM RAIDEN / 雷電" else "#fff"
    # カードにしない: チームの色の丸にぬいぐるみをのせ、名前とチームの札を下に置く（2026-12-11 ユーザーの指定「色の線だけのカードは禁止」）
    return (f'<div class="tm" style="--t1:{c1};--t2:{c2};--f:{fg}"><div class="pl"><span class="ring"></span><img src="{cutout(plush)}"><span class="lg">{MT.logo(key, t)}</span></div>'
            f'<p class="ch">{ch}</p><p class="tn">{t}</p>'
            f'<div class="sm"><img src="{trim(masc)}"><img src="{trim(acs)}"><img src="{trim(pc)}"></div>'
            f'<p class="nt">{note}</p>'
            f'<p class="pr">ぬいぐるみ {PRICE.get(plush, "4,400円")}<br>マスコット {PRICE.get(masc, "3,300円")}・選手アクスタ {PRICE.get(acs, "3,850円")}</p></div>')


def html():
    cards = "".join(card(*p) for p in PAIRS)
    sets = "".join(f'<div class="st"><span><img src="{trim(h)}"></span><b>{n}</b><p>{p}</p></div>' for h, n, p in SETS)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=swap" rel="stylesheet"><style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #FFF1F5; padding: 12px 14px 28px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: linear-gradient(90deg, #E2557E, #F08DA8); color: #fff; border-radius: 8px; padding: 9px 12px; }}
header h1 {{ flex: 1; font-size: 26px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12px; font-weight: 700; color: #FFE9EF; }}
{LOGO_CSS}
.lead {{ background: #fff; border-radius: 10px; padding: 7px 12px; margin-top: 7px; font-size: 11.5px; font-weight: 700; line-height: 1.6; color: #33403D; }} .lead b {{ color: #D63E6C; }}
.grid {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px 6px; margin-top: 10px; background: #fff; border-radius: 14px; padding: 10px 6px 8px; }}
.tm {{ display: flex; flex-direction: column; align-items: center; text-align: center; min-width: 0; }}
.pl {{ position: relative; width: 128px; height: 124px; display: flex; align-items: flex-end; justify-content: center; }}
.ring {{ position: absolute; left: 8px; right: 8px; bottom: 2px; height: 112px; border-radius: 50%; background: radial-gradient(circle at 50% 40%, color-mix(in srgb, var(--t1) 22%, #fff) 0 55%, color-mix(in srgb, var(--t1) 38%, #fff) 100%); }}
.pl img {{ position: relative; max-width: 112px; max-height: 120px; display: block; filter: drop-shadow(0 3px 3px rgba(0,0,0,.18)); }}
.pl .lg {{ position: absolute; right: 2px; bottom: 0; width: 30px; height: 30px; background: #fff; border-radius: 50%; box-shadow: 0 1px 3px rgba(0,0,0,.25); display: flex; align-items: center; justify-content: center; }} .pl .lg img {{ max-width: 22px; max-height: 22px; filter: none; }} .pl .lg .ph {{ width: 22px; height: 22px; font-size: 8px; }}
.ch {{ font-size: 15px; font-weight: 900; color: color-mix(in srgb, var(--t1) 55%, #1F2A28); margin-top: 4px; line-height: 1.2; }}
.tn {{ display: inline-block; font-size: 9.5px; font-weight: 900; color: var(--f); background: var(--t1); border-radius: 10px; padding: 1px 8px; margin-top: 3px; line-height: 1.4; max-width: 100%; }}
.sm {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 3px; width: 100%; padding: 0 4px; height: 44px; margin-top: 5px; }} .sm img {{ width: 100%; height: 44px; object-fit: contain; }}
.nt {{ font-size: 9.5px; font-weight: 800; line-height: 1.35; color: #33403D; padding: 4px 4px 0; }}
.pr {{ font-size: 8.5px; font-weight: 700; color: #6B7A77; line-height: 1.4; padding: 2px 4px 0; }}
.box {{ background: #fff; border-radius: 10px; padding: 8px 11px 9px; margin-top: 7px; }}
h2 {{ font-size: 15px; font-weight: 900; margin-bottom: 5px; }} h2 em {{ font-style: normal; color: #D63E6C; }} h2 small {{ font-size: 11px; color: #5E6B69; font-weight: 800; margin-left: 6px; }}
.sets {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; }}
.st span {{ display: flex; align-items: center; justify-content: center; height: 70px; }} .st img {{ max-width: 100%; max-height: 70px; }}
.st b {{ display: block; font-size: 10.5px; font-weight: 900; margin-top: 3px; }} .st p {{ font-size: 9px; font-weight: 700; color: #6B7A77; line-height: 1.35; }}
.src {{ font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 6px; line-height: 1.5; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 8px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><h1>Mリーグ×サンリオ　10チームの「相棒キャラ」一覧<small>キャラがチームのユニフォームを着たコラボ。ぬいぐるみ・マスコット・選手アクスタ・カード</small></h1>{logo_html()}</header>
<p class="lead">2025年9月にコラボを発表。<b>2026-27の10チーム全部</b>にそれぞれ1キャラがつき（コラボしていないチームはなし）、キャラがチームのユニフォームを着ている。<br>チームの色とキャラの色の組み合わせにも注目。風林火山だけは<b>キキ&ララの2人組</b>で、ぬいぐるみも2体セット。</p>
<div class="grid">{cards}</div>
<div class="box"><h2>10チームまとめて買える<em>セット</em>・どれが出るかお楽しみの<em>ブラインド</em></h2><div class="sets">{sets}</div></div>
<p class="src">組み合わせ・商品名・値段・写真は丸善ジュンク堂ネットストア（Mリーグのオフィシャルショップの公式EC）の商品データ（2026年12月11日に確認。値段は税込）。各チームの小さな写真は左からマスコット・選手アクスタ・フォト風カード。売り切れの場合あり。</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>Mリーグ公式・オフィシャルショップの情報をもとに作成</span></footer>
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
        over = pg.evaluate("[...document.querySelectorAll('.tn, .ch, .nt, .pr, .st b, .st p, header h1')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        bad = pg.evaluate("[...document.images].filter(i => !i.naturalWidth).map(i => i.src.slice(-24))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleague-sanrio.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over, "読めない画像", bad)
    os.remove(hp)


if __name__ == "__main__":
    render()

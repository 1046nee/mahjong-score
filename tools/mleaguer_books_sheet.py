# -*- coding: utf-8 -*-
"""Mリーガーが書いた本のまとめ（Xの投稿用の1枚。2026-12-11 ユーザーの依頼）。
表紙・書名・著者・発売日・Kindle＋（読み放題。Amazonの表示は「Kindle+」）で読めるか。読めるものはリプ欄に Amazon のリンク（tag=majasco-22）を貼る。
本の一覧: 竹書房の「近代麻雀戦術シリーズ」「近代麻雀シリーズ」の一覧ページ（著者・出版年月日・ISBN・表紙）＋ほかの出版社の本
（ISBN と発売日は出版社のページ・国立国会図書館サーチで確かめた）。Mリーガー（元を含む）は Wikipedia の Mリーグの記事の選手で確かめた。
表紙は竹書房の書誌ページの画像・丸善ジュンク堂ネットストアの商品データ・楽天ブックスの書影。非公開の素材リポジトリ
まじゃすこ素材/x/mleaguer-books/src/<ISBN>.jpg に置く。公開サイトには載せない。
読み放題（Kindle＋）は時期で入れかわる。KU に入れた ISBN と、確かめた日（KU_DATE）を書く。空なら印を出さない。
出力: まじゃすこ素材/x/mleaguer-books/mleaguer-books.png ／ リプ欄の文: 同じ場所の replies.txt
実行: python tools/mleaguer_books_sheet.py
"""
import io, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleaguer-books"); SRC = os.path.join(OUT, "src")
TAG = "majasco-22"

# (ISBN13, 書名, 著者の表示, 数えるMリーガー, 出版社, 発売日, 区分)
B = [
    ("9784801937062", "麻雀で勝ち続ける技術", "多井隆晴", "多井隆晴", "竹書房", "2026-10-05", "戦術"),
    ("9784801995079", "勝つために考える麻雀の宿題", "勝又健志ほか", "勝又健志", "竹書房", "2026-09-14", "戦術"),
    ("9784910903156", "猿でもわかるフリー雀荘デビュー入門", "猿川真寿", "猿川真寿", "星天出版", "2026-09-14", "入門"),
    ("9784801994614", "渡辺太が導く新時代の麻雀ロジック 最適解", "渡辺太・梶本琢程", "渡辺太", "竹書房", "2026-09-01", "戦術"),
    ("9784522442968", "マンガでわかる！二階堂亜樹 いちばんやさしい麻雀入門", "二階堂亜樹", "二階堂亜樹", "永岡書店", "2026-08", "入門"),
    ("9784839987916", "何切る？どうする？ 勝ち組になるための麻雀教室", "竹内元太", "竹内元太", "マイナビ出版", "2026-05", "戦術"),
    ("9784048118569", "まずはネットで！ 今日からはじめる麻雀の教科書", "渡辺太", "渡辺太", "KADOKAWA", "2026-03-19", "入門"),
    ("9784801946293", "軍師の兵法 勝利を手にする麻雀計略30", "勝又健志", "勝又健志", "竹書房", "2025-09-22", "戦術"),
    ("9784801946033", "孤高の麻雀", "醍醐大・成田裕和", "醍醐大", "竹書房", "2025-09-16", "戦術"),
    ("9784801946132", "渋川難波のチンイツトレーニング", "渋川難波", "渋川難波", "竹書房", "2025-09-01", "戦術"),
    ("9784801945500", "園田流麻雀の勝ち方", "園田賢", "園田賢", "竹書房", "2025-07-04", "戦術"),
    ("9784048112741", "渡辺太×麻雀AI「NAGA」 AIが迷う何切る80", "渡辺太・小田桐優理", "渡辺太", "KADOKAWA", "2025-03", "戦術"),
    ("9784801941540", "僕の嫌いな麻雀常識", "松本吉弘", "松本吉弘", "竹書房", "2024-09-30", "戦術"),
    ("9784801941427", "推しと楽しむ ゼロからの麻雀入門", "日向藍子", "日向藍子", "竹書房", "2024-09-24", "入門"),
    ("9784801941137", "麻雀 攻撃特化の書", "鈴木優", "鈴木優", "竹書房", "2024-08-30", "戦術"),
    ("9784801940642", "麻雀IQ220の読みの教科書", "勝又健志", "勝又健志", "竹書房", "2024-08-26", "戦術"),
    ("9784528024496", "イラスト見るだけ！ Mリーガー佐々木寿人の麻雀戦術", "佐々木寿人 監修", "佐々木寿人", "日東書院本社", "2024-08-19", "入門"),
    ("9784801940956", "攻める ヒサト流麻雀必勝法", "佐々木寿人", "佐々木寿人", "竹書房", "2024-08-05", "戦術"),
    ("9784801939837", "常識を疑え！小林剛の麻雀新セオリー", "小林剛", "小林剛", "竹書房", "2024-05-07", "戦術"),
    ("9784910825199", "逆算から勝つ麻雀", "仲林圭", "仲林圭", "ART NEXT", "2024-03-21", "戦術"),
    ("9784801936980", "冥府の麻雀", "白鳥翔", "白鳥翔", "竹書房", "2023-09-15", "戦術"),
    ("9784801933910", "フルカラー改訂版 1秒で見抜く麻雀心理術", "鈴木優", "鈴木優", "竹書房", "2022-12-07", "戦術"),
    ("9784801931886", "無敵の麻雀", "多井隆晴", "多井隆晴", "竹書房", "2022-07-07", "戦術"),
    ("9784046058713", "麻雀 至極の戦略", "堀慎吾", "堀慎吾", "KADOKAWA", "2022-06-23", "戦術"),
    ("9784801928442", "魔神ラーニング", "渋川難波", "渋川難波", "竹書房", "2021-10-15", "戦術"),
    ("9784801926851", "麻雀無敗の手筋", "多井隆晴", "多井隆晴", "竹書房", "2021-06-03", "戦術"),
    ("9784801925755", "麻雀 理論と直感力の使い方", "近藤誠一", "近藤誠一", "竹書房", "2021-03-03", "戦術"),
    ("9784801923706", "麻雀強者の流儀", "鈴木大介・梶本琢程", "鈴木大介", "竹書房", "2020-08-03", "戦術"),
    ("9784801923201", "必勝！麻雀実戦対局問題集", "多井隆晴", "多井隆晴", "竹書房", "2020-06-01", "戦術"),
    ("9784801920286", "麻雀が強くなるための心と技術", "魚谷侑未", "魚谷侑未", "竹書房", "2019-10-02", "戦術"),
    ("9784839970857", "現代麻雀の絶対手順", "内川幸太郎", "内川幸太郎", "マイナビ出版", "2019-10-29", "戦術"),
    ("9784801917897", "麻雀IQ220の選択", "勝又健志", "勝又健志", "竹書房", "2019-08-01", "戦術"),
    ("9784801919327", "麻雀の失敗学", "朝倉康心", "朝倉康心", "竹書房", "2019-07-01", "戦術"),
    ("9784801918856", "麻雀 逆境の凌ぎ方", "萩原聖人", "萩原聖人", "竹書房", "2019-06-01", "戦術"),
    ("9784801915770", "麻雀 だから君は負けるんです", "堀慎吾", "堀慎吾", "竹書房", "2018-08-16", "戦術"),
    ("9784839960094", "二階堂亜樹の勝てる麻雀の基本", "二階堂亜樹", "二階堂亜樹", "マイナビ出版", "2016-06-24", "入門"),
    ("9784801907393", "スーパーデジタル麻雀", "小林剛", "小林剛", "竹書房", "2016-05-16", "戦術"),
    ("9784839955496", "黒いデジタル麻雀 現代流データ戦術を斬る", "石橋伸洋", "石橋伸洋", "マイナビ出版", "2015", "戦術"),
    ("9784801995758", "森羅万象 高宮まり1stフォトエッセイ", "高宮まり", "高宮まり", "竹書房", "2026-12-04", "エッセイ"),
    ("9784801994904", "黒沢咲フォトエッセイ 牌想い笑み咲きほこれ華ふぶき", "黒沢咲", "黒沢咲", "竹書房", "2026-10-01", "エッセイ"),
    ("9784801994379", "Leap 白鳥翔1stフォトエッセイ", "白鳥翔", "白鳥翔", "竹書房", "2026-08-26", "エッセイ"),
    ("9784801946248", "できることは全部やる", "園田賢", "園田賢", "竹書房", "2025-11-04", "エッセイ"),
    ("9784801945357", "Sai:", "東城りお", "東城りお", "竹書房", "2025-06-24", "エッセイ"),
    ("9784801937574", "十人十色", "日向藍子", "日向藍子", "竹書房", "2023-12-01", "エッセイ"),
    ("9784046061560", "麻雀つれづれ日記 切った牌はもどらない", "瑞原明奈", "瑞原明奈", "KADOKAWA", "2023-02-24", "エッセイ"),
]
# Kindle＋（読み放題。旧 Kindle Unlimited）で読めると確かめた本: ISBN13 → Kindle版の ASIN（分からなければ ""＝紙の本のページへ）
KU = {}
KU_DATE = ""          # 例 "2026年12月11日"
TODAY = "2026年12月11日"

SECT = [("戦術", "勝ち方を学ぶ<em>戦術書</em>", "#177083", 11), ("入門", "始める人の<em>入門書</em>", "#2FA05A", 3), ("エッセイ", "人となりが分かる<em>エッセイ・写真集</em>", "#7B4BA8", 4)]


def img(isbn): return "file:///" + os.path.join(SRC, isbn + ".jpg").replace("\\", "/")
def isbn10(i13):
    core = i13[3:12]; s = sum((10 - k) * int(c) for k, c in enumerate(core)); c = (11 - s % 11) % 11
    return core + ("X" if c == 10 else str(c))
def amazon(i13):
    a = KU.get(i13) or isbn10(i13)
    return f"https://www.amazon.co.jp/dp/{a}?tag={TAG}"
def ymd(d):
    p = d.split("-")
    return f"{p[0]}.{int(p[1])}.{int(p[2])}" if len(p) == 3 else (f"{p[0]}.{int(p[1])}" if len(p) == 2 else p[0])


def card(b):
    i, t, au, _, pub, d, _ = b
    ku = '<i class="ku">Kindle+</i>' if i in KU else ""
    new = '<i class="nw">発売前</i>' if d > "2026-12-11" else ('<i class="nw">NEW</i>' if d >= "2026" else "")
    cv = f'<img src="{img(i)}">' if os.path.exists(os.path.join(SRC, i + ".jpg")) else f'<span class="nocv">{t}<small>表紙は未公開</small></span>'
    return f'<div class="bk"><span class="cv">{cv}{new}{ku}</span><b>{t}</b><p><u>{au}</u>{ymd(d)}・{pub}</p></div>'


def html():
    cnt = Counter(b[3] for b in B)
    top = [(n, c) for n, c in cnt.most_common() if c >= 2]
    rank = "".join(f'<span><b>{n}</b>{c}冊</span>' for n, c in top)
    def sec(key, h, col, nc):
        bs = sorted([b for b in B if b[6] == key], key=lambda b: b[5], reverse=True)
        return f'<div class="box" style="--c:{col}"><h2>{h}<small>{len(bs)}冊・新しい順</small></h2><div class="bks" style="grid-template-columns:repeat({nc},minmax(0,1fr))">{"".join(card(b) for b in bs)}</div></div>'
    secs = sec(*SECT[0]) + f'<div class="pair">{sec(*SECT[1])}{sec(*SECT[2])}</div>'
    n_ku = len(KU)
    ku_lead = (f'<br><b class="kuc">Kindle+</b>の印は読み放題で読める本（{KU_DATE}時点で{n_ku}冊）。リンクはリプ欄に' if KU else "")
    new26 = sum(1 for b in B if "2026" <= b[5] < "2027")
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=swap" rel="stylesheet"><style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 28px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 9px 12px; }}
header h1 {{ flex: 1; font-size: 27px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12.5px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.sum {{ display: grid; grid-template-columns: 210px minmax(0, 1fr); gap: 8px; margin-top: 7px; }}
.sum > div {{ background: #fff; border-radius: 10px; padding: 8px 11px; }}
.big {{ font-size: 13px; font-weight: 900; color: #33403D; line-height: 1.5; }} .big em {{ font-style: normal; font-size: 38px; color: #177083; line-height: 1.05; }} .big u {{ text-decoration: none; color: #E75620; font-size: 20px; }}
.rk h3 {{ font-size: 12.5px; font-weight: 900; color: #177083; margin-bottom: 4px; }}
.rk div {{ display: flex; flex-wrap: wrap; gap: 4px 5px; }} .rk span {{ font-size: 11px; font-weight: 800; background: #F2F8F6; border-radius: 12px; padding: 2px 8px; color: #4F5C5A; }} .rk span b {{ color: #1F2A28; font-weight: 900; margin-right: 3px; }}
.rk span:nth-child(-n+2) {{ background: #177083; color: #DDF0EC; }} .rk span:nth-child(-n+2) b {{ color: #fff; }}
.rk p {{ font-size: 10.5px; font-weight: 700; color: #4F5C5A; line-height: 1.5; margin-top: 4px; }} .kuc {{ background: #1E8FD0; color: #fff; border-radius: 4px; padding: 0 4px; font-size: 10px; }}
.box {{ background: #fff; border-radius: 10px; padding: 9px 11px 10px; margin-top: 7px; border-top: 4px solid var(--c); }}
h2 {{ font-size: 17px; font-weight: 900; line-height: 1.3; margin-bottom: 6px; }} h2 em {{ font-style: normal; color: var(--c); }} h2 small {{ font-size: 11.5px; color: #5E6B69; font-weight: 800; margin-left: 6px; }}
.bks {{ display: grid; gap: 7px 6px; }} .pair {{ display: grid; grid-template-columns: 3fr 4fr; gap: 7px; }}
.bk {{ min-width: 0; }}
.cv {{ position: relative; display: flex; align-items: flex-end; justify-content: center; height: 106px; }}
.cv img {{ max-width: 100%; max-height: 106px; display: block; box-shadow: 0 2px 5px rgba(0,0,0,.25); border-radius: 2px; }}
.nocv {{ width: 74px; height: 106px; background: linear-gradient(160deg, #F1EAFA, #E3D5F3); border: 1px dashed #B79AD6; border-radius: 3px; display: flex; flex-direction: column; justify-content: center; padding: 5px; font-size: 9.5px; font-weight: 900; color: #5B3C82; line-height: 1.3; }} .nocv small {{ display: block; font-size: 8px; color: #8A6FAE; margin-top: 4px; }}
.cv i {{ position: absolute; font-style: normal; font-size: 8.5px; font-weight: 900; color: #fff; border-radius: 4px; padding: 1px 5px; box-shadow: 0 1px 2px rgba(0,0,0,.3); }}
.cv .nw {{ top: 0; left: -3px; background: #C92F42; }} .cv .ku {{ bottom: 4px; right: -3px; background: #1E8FD0; }}
.bk b {{ display: block; font-size: 9.5px; font-weight: 900; line-height: 1.3; margin-top: 4px; word-break: break-all; }}
.bk p {{ font-size: 8.5px; font-weight: 700; color: #6B7A77; line-height: 1.35; margin-top: 1px; word-break: break-all; }} .bk u {{ display: block; text-decoration: none; font-size: 9.5px; font-weight: 900; color: var(--c); }}
.src {{ font-size: 10px; font-weight: 700; color: #6B7A77; margin-top: 6px; line-height: 1.5; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 8px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><h1>Mリーガーが書いた本、ぜんぶ並べてみた<small>戦術書・入門書・エッセイ・写真集{len(B)}冊　表紙・著者・発売日（{TODAY}時点）</small></h1>{logo_html()}</header>
<div class="sum"><div class="big"><em>{len(B)}</em>冊<br>そのうち<br>2026年に出た本は<u>{new26}冊</u><br>今年はフォトエッセイも続々、<br>1月には写真集も</div>
<div class="rk"><h3>いちばん多く書いているのは？（2冊以上）</h3><div>{rank}</div>
<p>多井隆晴・勝又健志が4冊でトップ。渡辺太は2025〜2026年で3冊を出した。{ku_lead}</p></div></div>
{secs}
<p class="src">Mリーガー（元Mリーガーを含む）が書いた・監修した本。竹書房の書誌ページ・各出版社のページ・国立国会図書館サーチで確かめた。同じ本の旧版・マンガ化・編集部の本は入れていない。発売日は出版社の表記。</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>出版社の書誌情報をもとに作成</span></footer>
<script>document.fonts.ready.then(() => {{ Promise.all([...document.images].map(i => i.complete ? 1 : new Promise(r => i.onload = i.onerror = r))).then(() => document.body.dataset.fit = 1); }});</script>
</body></html>"""


def replies():
    """リプ欄に貼る文（読み放題の本の Amazon リンク）"""
    ku = [b for b in sorted(B, key=lambda b: b[5], reverse=True) if b[0] in KU]
    if not ku:
        return "（読み放題の本をまだ確かめていない）\n"
    head = f"Kindle＋（読み放題）で読めるMリーガーの本（{KU_DATE}時点）\n※読み放題の対象は入れかわります。読む前に本のページで確かめてください\n#PR\n"
    body = "".join(f"\n{b[1]}（{b[2]}）\n{amazon(b[0])}\n" for b in ku)
    return head + body


def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(html())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(500)
        h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
        over = pg.evaluate("[...document.querySelectorAll('.bk b, .bk p, h2, header h1, .rk span')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        bad = pg.evaluate("[...document.images].filter(i => !i.naturalWidth).map(i => i.src.slice(-20))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleaguer-books.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over, "読めない画像", bad)
    os.remove(hp)
    io.open(os.path.join(OUT, "replies.txt"), "w", encoding="utf-8").write(replies())


if __name__ == "__main__":
    render()

# -*- coding: utf-8 -*-
"""Mリーガーの「麻雀以外の顔」（Xの投稿用の1枚。2026-12-11 ユーザーの依頼）。
今季（2026-27）の選手の前職・本業・芸能・学歴・ネット麻雀・漫画のモデルなど。出典は Wikipedia の各選手の記事（2026-12-11 に取得）。
出力: まじゃすこ素材/x/mleague-otherface/mleague-otherface.png
実行: python tools/mleague_otherface_sheet.py
"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402
from bust import img_tag  # noqa: E402
from catchy import CSS as CY, FONT_LINK, ICON, CENTER_JS  # noqa: E402
SICON = ["briefcase", "mic", "shop", "monitor", "book"]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-otherface")

# (見出し, 色, [(名前, 大きく見せる一言, 補足)])
SECT = [
    ("前の仕事・今の仕事", "#177083", [
        ("渡辺太", "元・内科の勤務医", "東大理Iに現役合格→医学部へ入り直し、医師免許を取って北海道の病院に勤務"),
        ("永井孝典", "元・化学プラントの設計者", "住友精化でプラントエンジニア。Mリーガーになって会社を辞め上京"),
        ("尻無濱航", "本業は外資系メーカーの営業", "会社員のままMリーガーに"),
        ("多井隆晴", "元・証券マン", "高校卒業後に証券会社へ。26歳で退社してプロ一本に"),
        ("黒沢咲", "元・人事コンサル会社員", "上智大学理工学部化学科を卒業して就職"),
        ("園田賢", "2019年まで会社員", "慶應卒。Excelで最高位戦の配信のテロップシステムを自作"),
        ("醍醐大", "元・システム会社の営業", "「醍醐」は会社に内緒で打つための母の旧姓"),
        ("松本吉弘", "元・商社のサラリーマン", "2015年に退社してプロ一本に"),
        ("瀬戸熊直樹", "元・建設会社のサラリーマン", "兼業時代に雀荘で妻と出会う"),
        ("勝又健志", "元・学習塾の講師", "早稲田大学卒。剣道三段"),
    ]),
    ("芸能・別の勝負の世界", "#C92F42", [
        ("萩原聖人", "俳優・声優", "母のバーでドラマのスタッフにスカウトされデビュー"),
        ("鈴木大介", "将棋のプロ棋士", "史上初の「将棋と麻雀の両方のプロ」。升田幸三賞も受賞"),
        ("伊達朱里紗", "声優", "大学を中退して上京し声優に。81プロデュース所属"),
        ("中田花奈", "元・乃木坂46", "今は雀荘カフェの経営者でもある"),
        ("岡田紗佳", "元・non-no専属モデル", "グラビア・タレント・歌手。子どものころ上海で祖母と暮らす"),
        ("佐野ひなこ", "グラビア・女優", "ドラマにも多数出演"),
        ("高宮まり", "グラビア", "連盟のカレンダーの水着モデルがきっかけ"),
        ("東城りお", "パチンコ・パチスロの777リーグ", "Mリーガーで初めての777リーガー"),
    ]),
    ("お店を開いた", "#E07A1F", [
        ("本田朋広", "25歳で麻雀店を開業", "金沢星稜大学卒。自分がオーナー"),
        ("鈴木優", "地元・豊橋で雀荘を経営", "働きに来た魚谷侑未の姿に感化されプロに復帰"),
        ("内川幸太郎", "20歳で雀荘を共同経営", "松本市の雀荘を前のマスターから引き継ぐ"),
    ]),
    ("ネット麻雀の頂点", "#7B4BA8", [
        ("朝倉康心", "初代天鳳位", "東京農工大学在学中に「ASAPIN」で達成。2回目の天鳳位も"),
        ("渡辺太", "天鳳位3回", "4麻と3麻で天鳳位。同じIDでの3麻＋4麻は初"),
        ("瑞原明奈", "天鳳九段", "早稲田大学卒。一般企業に勤めていたころから打ち始める"),
    ]),
    ("漫画・映画になった", "#2FA05A", [
        ("二階堂亜樹", "自伝漫画『aki』が映画に", "2017年『女流闘牌伝 aki-アキ-』"),
        ("多井隆晴", "漫画の主人公のモデル", "片山まさゆき『オーラ打ち 言霊マンボ』の多口万棒"),
        ("瀬戸熊直樹", "異名は漫画から", "「卓上の暴君」は片山まさゆきの漫画の表現が始まり"),
    ]),
]
SCHOOL = "慶應（園田賢・白鳥翔）／早稲田（勝又健志・瑞原明奈）／青山学院（岡田紗佳・松本吉弘）／上智（黒沢咲）／千葉大学大学院（浅見真紀）／東京農工大（朝倉康心）"


def fgc(n):
    return "#1F1F1F" if team_col(n) == MT.TCOL["TEAM RAIDEN / 雷電"][0] else "#fff"


def team_col(n):
    for t, ps in MT.TEAMS:
        if any(p == n for p, _ in ps): return MT.TCOL[t][0]
    return "#8A9A97"


def html():
    sec = []
    for h, col, ps in SECT:
        rows = "".join(f'<div class="p" style="--c:{team_col(n)};--f:{fgc(n)}">{img_tag(n)}<div><b>{big}</b><span>{n}</span><small>{sub}</small></div></div>' for n, big, sub in ps)
        k = len(sec)
        sec.append(f'<div class="sc cy" style="--s:{col};--c:{col}"><span class="wm">{ICON[SICON[k]]}</span><h2><span class="hi">{ICON[SICON[k]]}</span>{h}<small>{len(ps)}人</small></h2><div class="ps">{rows}</div></div>')
    body = sec[0] + sec[1] + f'<div class="two">{sec[2]}{sec[3]}</div>' + sec[4]
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
{FONT_LINK}<style>
{CY}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 28px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 9px 12px; }}
header h1 {{ flex: 1; font-size: 26px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.sc {{ margin-top: 8px; border-color: var(--s); background: repeating-linear-gradient(135deg, color-mix(in srgb, var(--s) 13%, #fff) 0 8px, color-mix(in srgb, var(--s) 6%, #fff) 8px 16px); }} .sc .ps {{ position: relative; padding: 6px 7px 7px; }} .sc .wm {{ color: var(--s); width: 130px; height: 130px; }}
h2 {{ position: relative; display: flex; align-items: center; gap: 6px; font-size: 15px; font-weight: 900; color: #fff; background: var(--s); padding: 3px 9px 4px; }} h2 .hi {{ width: 17px; height: 17px; }} h2 .hi svg {{ width: 17px; height: 17px; display: block; }} h2 small {{ font-size: 11px; color: #fff; opacity: .85; margin-left: 6px; }}
.ps {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 5px; }}
.p {{ display: flex; gap: 6px; align-items: flex-start; background: #fff; border-radius: 9px; padding: 5px 6px; box-shadow: 0 1px 2px rgba(0,0,0,.10); }} .p > div {{ min-width: 0; }}
.p .bu {{ flex: none; width: 46px; height: 46px; border-radius: 9px; background: radial-gradient(circle at 50% 35%, #fff 0, color-mix(in srgb, var(--c) 30%, #fff) 75%); border: 2px solid var(--c); object-fit: contain; object-position: bottom; }}
.p b {{ display: block; font-size: 13px; font-weight: 900; line-height: 1.3; }} .p span {{ display: inline-block; font-size: 10px; font-weight: 900; color: var(--f); background: var(--c); border-radius: 4px; padding: 0 5px 1px; margin-top: 2px; }}
.p small {{ display: block; font-size: 9.5px; font-weight: 700; color: #4F5C5A; line-height: 1.4; margin-top: 1px; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 7px; }} .two .ps {{ grid-template-columns: 1fr; }}
.sch {{ background: #fff; border-radius: 10px; padding: 6px 10px; margin-top: 7px; font-size: 11px; font-weight: 700; line-height: 1.6; }} .sch b {{ color: #177083; font-weight: 900; margin-right: 6px; }}
.src {{ font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 6px; line-height: 1.5; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 8px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><h1>Mリーガーの「麻雀以外の顔」<small>元医師・元証券マン・将棋のプロ・声優・元アイドル…　2026-27シーズンの選手</small></h1>{logo_html()}</header>
{body}
<p class="sch"><b>大学</b>{SCHOOL}</p>
<p class="src">Wikipedia の各選手の記事をもとに作成（2026年12月11日時点）。名前の札の色は今季のチームの色。</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>2026年12月11日時点</span></footer>
<script>document.fonts.ready.then(() => document.body.dataset.fit = 1);</script>
</body></html>"""


def render():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(html())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(400)
        h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
        over = pg.evaluate("[...document.querySelectorAll('.p b, .p small')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        print("文字の上下のずれ", pg.evaluate(CENTER_JS))
        from catchy import OVERLAP_JS; print("札と文字の重なり", pg.evaluate(OVERLAP_JS))
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mleague-otherface.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over)
    os.remove(hp)


if __name__ == "__main__":
    render()

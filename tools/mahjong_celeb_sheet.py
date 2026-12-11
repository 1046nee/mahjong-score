# -*- coding: utf-8 -*-
"""麻雀プロの資格を持つ芸能人・麻雀好きで知られる芸能人（Xの投稿用の1枚。2026-12-11 ユーザーの依頼）。
プロ資格・団体・合格の時期・麻雀の実績はすべて Wikipedia の各人の記事で確かめた（2026-12-11 に取得）。
顔写真は使わない（本人の写真の権利の問題があるため）。文字と団体の色だけで見せる。
出力: まじゃすこ素材/x/mahjong-celeb/mahjong-celeb.png
実行: python tools/mahjong_celeb_sheet.py
"""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402
from bust import img_tag  # noqa: E402
from catchy import CSS as CY, FONT_LINK, ICON  # noqa: E402



ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mahjong-celeb")
D = {k: v[0] for k, v in MT.DANTAI.items()}

# Mリーガーになった芸能人: (名前, 本業, 団体, Mリーグのチーム, ひとこと)
# 本業を持つ芸能人で、麻雀プロにもなった人（Mリーガー）: (名前, 本業, 団体, Mリーグのチーム, 本業の顔)。本業が主役（2026-12-11 ユーザーの指定）
ML = [("萩原聖人", "俳優・声優", "連盟", "TEAM RAIDEN / 雷電", "1987年『あぶない刑事』でデビュー。アニメ『アカギ』『カイジ』の主人公の声も"),
      ("鈴木大介", "将棋の棋士", "連盟", "BEAST X", "1994年に将棋のプロに。史上初の、将棋と麻雀の両方のプロ"),
      ("岡田紗佳", "モデル・タレント", "連盟", "KADOKAWAサクラナイツ", "元non-no専属モデル。2026年に「国士無双LOVE」で歌手デビュー"),
      ("伊達朱里紗", "声優", "連盟", "KONAMI麻雀格闘倶楽部", "2013年から81プロデュース所属。『咲-Saki- 全国編』の出演で麻雀に本気に"),
      ("中田花奈", "元乃木坂46（1期生）", "連盟", "BEAST X", "麻雀カフェ「chun.」のオーナー。TBSチャンネルで冠番組も"),
      ("佐野ひなこ", "グラビア・女優", "最高位戦", "セガサミーフェニックス", "ドラマ『デスノート』（2015年）の弥海砂役など。ホリプロ所属")]
# プロ資格を持つ芸能人: (名前, 本業, 団体, 合格・入会, ひとこと)
PRO = [("児嶋一哉", "アンジャッシュ", "協会", "2003年入会", "麻雀サイト「こじまーじゃん」。番組MCも"),
       ("熊切あさ美", "タレント", "協会", "第6期", "番組の企画をきっかけに受験して合格"),
       ("篠原冴美", "グラビア", "連盟", "2017年に協会で合格→今は連盟", "麻雀最強戦2023「女たちの殴り合い」優勝"),
       ("山本ひかる", "女優", "RMU", "2018年", "YouTube「山本ひかるの麻雀教室」"),
       ("椿彩奈", "モデル・タレント", "協会", "2021年8月", "SNSで合格を報告"),
       ("兼光タカシ", "プラス・マイナス", "協会", "2021年11月", "合格と結婚を同時に発表"),
       ("田口淳之介", "元KAT-TUN", "協会", "2022年3月", "リーグ戦・放送対局に出場"),
       ("浅香唯", "歌手", "協会", "2022年", "YouTubeの対局でダブル役満をアガったのが話題に")]

GN = {"m": "#1F5FB4", "f": "#D02E6A"}   # 名前の色＝性別（男性・女性）。ぱっと見で分かるように
ML_G = {"萩原聖人": "m", "鈴木大介": "m", "岡田紗佳": "f", "伊達朱里紗": "f", "中田花奈": "f", "佐野ひなこ": "f"}
PRO_G = {"児嶋一哉": "m", "熊切あさ美": "f", "篠原冴美": "f", "山本ひかる": "f", "椿彩奈": "f", "兼光タカシ": "m", "田口淳之介": "m", "浅香唯": "f"}
DATA = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "mahjong_celeb.json"), encoding="utf-8"))
YT = DATA["youtube"] + [["堀江貴文", "m", "実業家", "麻雀最強戦の著名人代表で2016年・2020年に優勝"]]


TSHORT = {"TEAM RAIDEN / 雷電": "雷電", "BEAST X": "BEAST X", "KADOKAWAサクラナイツ": "サクラナイツ", "KONAMI麻雀格闘倶楽部": "KONAMI", "セガサミーフェニックス": "フェニックス"}


def chip(d):  # 和文は上に1px（字が上に寄って見える）。英字（RMU）は上下そろえ
    return f'<i class="dt" style="--d:{D.get(d, "#8A9A97")}{";padding:0 5px" if d.isascii() else ""}">{d}</i>'


def nm(n, g, sub="", win=False):
    """名前を1人分（色＝性別・小さい字＝コンビ名など・王冠＝優勝）"""
    return (f'<span class="n{" w" if win else ""}"><b style="color:{GN[g]}">{n}</b>'
            + (f'<small>{sub}</small>' if sub else "") + (f'<i class="cr">{ICON["crown"]}</i>' if win else "") + '</span>')


def sec(col, icon, title, small, body, src):
    return (f'<div class="sc cy" style="--c:{col}"><span class="wm">{ICON[icon]}</span>'
            f'<div class="hd"><span class="hi">{ICON[icon]}</span>{title}<small>{small}</small></div><div class="bd">{body}</div>'
            + (f'<p class="sr">出典: {src}</p>' if src else "") + '</div>')


def html():
    ml = "".join(f'<div class="m" style="--t:{MT.TCOL[t][0]}">{img_tag(n)}<div><b style="color:{GN[ML_G[n]]}">{n}</b><span class="job">{job}</span><p>{s}</p><span class="tm">麻雀では {chip(d)} <u style="color:{MT.TCOL[t][0] if "雷電" not in t else "#9A7B00"}">Mリーグ・{TSHORT[t]}</u></span></div></div>' for n, job, d, t, s in ML)
    pro = "".join(f'<tr><td>{nm(n, PRO_G[n])}</td><td class="jb">{job}</td><td>{chip(d)}</td><td class="yr">{y}</td><td>{s}</td></tr>' for n, job, d, y, s in PRO)
    yt = "".join(f'<tr><td>{nm(n, g)}</td><td class="jb">{job}</td><td>{s}</td></tr>' for n, g, job, s in YT)
    ab = "".join(f'<div class="yr2"><em>{y}</em><div class="nl">{"".join(nm(x[0], x[1], x[2], len(x) > 3) for x in DATA["abema"][y])}</div></div>' for y in ("2019", "2020"))
    tp = "".join(nm(n, g, sub) for n, g, sub in DATA["topme"])
    wt = "".join(f'<span class="wt"><b>{n}</b><i>{c}回</i></span>' for n, c in DATA["wareme_top"])
    wr = "".join(nm(n, g, sub) for n, g, sub in DATA["wareme"])
    cnt = lambda xs: f'男性{sum(1 for x in xs if x[1] == "m")}人・女性{sum(1 for x in xs if x[1] == "f")}人'
    leg = "".join(f'<span>{chip(k)}{v}</span>' for k, v in [("連盟", "日本プロ麻雀連盟"), ("協会", "日本プロ麻雀協会"), ("最高位戦", "最高位戦日本プロ麻雀協会"), ("RMU", "RMU")])
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
{FONT_LINK}<style>
{CY}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 28px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 9px 12px; }}
header h1 {{ flex: 1; font-size: 25px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.leg {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; background: #fff; border-radius: 10px; padding: 6px 10px; margin-top: 7px; font-size: 10.5px; font-weight: 800; color: #4F5C5A; }}
.leg .gm, .leg .gf {{ font-size: 12px; font-weight: 900; }} .leg .gm {{ color: {GN["m"]}; }} .leg .gf {{ color: {GN["f"]}; }}
.sc {{ margin-top: 8px; }} .sc .wm {{ width: 120px; height: 120px; }}
.sc > .hd {{ font-size: 15px; }} .sc > .hd .hi svg {{ width: 17px; height: 17px; display: block; }} .sc > .hd small {{ margin-left: auto; font-size: 11px; font-weight: 800; opacity: .92; }}
.bd {{ position: relative; padding: 6px 8px 5px; }}
.sr {{ position: relative; font-size: 9px; font-weight: 700; color: #5F6E6B; padding: 0 9px 5px; line-height: 1.4; }}
.dt {{ font-style: normal; display: inline-block; white-space: nowrap; font-size: 9.5px; font-weight: 900; color: #fff; background: var(--d); border-radius: 4px; padding: 1px 5px 0; vertical-align: 1px; }}
.jb {{ font-size: 10px; font-weight: 800; color: #6B7A77; }}
/* Mリーガー: 上半身と名前を1行に6人 */
.mls {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 5px; }}
.m {{ display: flex; gap: 7px; align-items: flex-start; background: #fff; border-radius: 9px; padding: 5px 7px 5px 5px; }} .m > div {{ min-width: 0; flex: 1; }}
.m .bu {{ flex: none; width: 54px; height: 54px; border-radius: 9px; background: color-mix(in srgb, var(--t) 22%, #fff); border: 2px solid var(--t); object-fit: contain; object-position: bottom; }}
.m b {{ font-size: 14px; font-weight: 900; line-height: 1.3; white-space: nowrap; margin-right: 4px; }}
.m .job {{ display: inline-block; font-size: 10.5px; font-weight: 900; color: #fff; background: #C92F42; border-radius: 5px; padding: 0 6px 1px; vertical-align: 1px; white-space: nowrap; }}
.m p {{ font-size: 9.5px; font-weight: 700; color: #33403D; line-height: 1.4; margin-top: 2px; }}
.m .tm {{ display: flex; align-items: center; gap: 3px; margin-top: 2px; font-size: 9px; font-weight: 800; color: #7A8784; }} .m .tm .dt {{ font-size: 8.5px; padding: 0 3px; white-space: nowrap; vertical-align: 0; }}
.m u {{ text-decoration: none; font-size: 9px; font-weight: 900; white-space: nowrap; }}
/* 表（プロ資格・YouTube）: 白い地に罫線だけ */
table {{ width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; }}
td {{ font-size: 10.5px; font-weight: 700; color: #33403D; padding: 1px 7px 2px; border-top: 1px solid #E3ECE9; line-height: 1.4; vertical-align: middle; }}
tr:first-child td {{ border-top: 0; }} td:first-child {{ white-space: nowrap; width: 1%; }} td.jb {{ white-space: nowrap; width: 1%; }} td.yr {{ white-space: nowrap; width: 1%; font-weight: 900; color: #177083; }}
td:nth-child(3):has(.dt) {{ width: 1%; }}
/* 名前の羅列 */
.nl {{ display: flex; flex-wrap: wrap; gap: 0 11px; background: #fff; border-radius: 8px; padding: 5px 7px; }}
.n {{ display: inline-flex; align-items: baseline; font-size: 11px; line-height: 1.4; white-space: nowrap; }}
.n b {{ font-weight: 900; }} .n small {{ font-size: 9px; font-weight: 700; color: #7A8784; margin-left: 1px; }} .n small::before {{ content: "（"; }} .n small::after {{ content: "）"; }}

.n .cr {{ display: inline-block; width: 12px; height: 12px; color: #D4A017; margin-left: 2px; align-self: center; }} .n .cr svg {{ display: block; width: 100%; height: 100%; }}
.yr2 {{ display: flex; gap: 6px; align-items: stretch; }} .yr2 + .yr2 {{ margin-top: 4px; }}
.yr2 em {{ flex: none; width: 46px; display: flex; align-items: center; justify-content: center; font-style: normal; font-family: 'Montserrat', sans-serif; font-size: 15px; font-weight: 900; color: #fff; background: var(--c); border-radius: 8px; padding-bottom: 1px; }}
.yr2 .nl {{ flex: 1; }}
.wts {{ display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 5px; align-items: center; }}
.wts > span:first-child {{ font-size: 10.5px; font-weight: 900; color: #7A2E12; margin-right: 2px; }}
.wt {{ display: inline-flex; align-items: center; border: 2px solid var(--c); border-radius: 6px; overflow: hidden; background: #fff; font-size: 11px; }}
.wt b {{ padding: 0 5px 1px; font-weight: 900; }} .wt i {{ font-style: normal; font-weight: 900; color: #fff; background: var(--c); padding: 0 5px 1px; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 8px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
</style></head><body>
<header><h1>麻雀でつながる芸能人、こんなにいる<small>本業のかたわら麻雀プロになった人から、YouTubeでプロと打った人、麻雀番組に出た人まで</small></h1>{logo_html()}</header>
<div class="leg"><span>名前の色</span><span class="gm">男性</span><span class="gf">女性</span><span style="color:#C9D4D1">|</span>{leg}</div>
{sec("#C92F42", "crown", "本業を持ちながら、麻雀のプロにもなった", f"俳優・棋士・声優・モデル… {len(ML)}人", f'<div class="mls">{ml}</div>', "")}
{sec("#177083", "star", "プロテストに合格した芸能人", f"{len(PRO)}人", f"<table>{pro}</table>", "")}
{sec("#6B46C1", "monitor", "YouTube・大会で、麻雀プロと卓を囲んだ", f"{len(YT)}人", f"<table>{yt}</table>", "木村拓哉公式YouTube「木村さ〜〜ん!」・ライブドアニュース（2024年11月）・各動画のタイトル・東京スポーツ・Wikipedia「麻雀最強戦」")}
{sec("#1E9E5A", "tile", "ABEMA「新春オールスター麻雀大会」に出た著名人", "Mリーガーと組んで24時間の団体戦", ab + '<p class="sr" style="padding:4px 0 0">王冠＝優勝チーム（2019年は佐々木寿人、2020年は3人とも著名人）</p>', "Wikipedia「新春オールスター麻雀大会」")}
{sec("#2B7BB9", "mic", "中田花奈の冠番組で、麻雀を打った芸能人", f"TBSチャンネル「トップ目とれるカナ？」2020〜24年・{cnt(DATA['topme'])}", f'<div class="nl">{tp}</div>', "Wikipedia「トップ目とったんで!」の対戦成績（プロ雀士・番組の人は除いた）")}
{sec("#E07A1F", "heart", "フジテレビ「THEわれめDEポン」に出た芸能人", f"{len(DATA['wareme'])}人・{cnt(DATA['wareme'])}", f'<div class="wts"><span>優勝回数</span>{wt}</div><div class="nl">{wr}</div>', "Wikipedia「THEわれめDEポン」の過去に出場した芸能人・フジテレビの戦績表（地上波時代。プロ雀士は除いた）")}
<p class="sr" style="padding:6px 2px 0">プロの資格・団体・時期は Wikipedia の各人の記事で確かめた（2026年12月11日時点）。番組の出演は、その回に麻雀を打った人（応援・司会だけの人は入れていない）。</p>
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
        from catchy import CENTER_JS; print("文字の上下のずれ", pg.evaluate(CENTER_JS))
        from catchy import OVERLAP_JS; print("札と文字の重なり", pg.evaluate(OVERLAP_JS))
        over = pg.evaluate("[...document.querySelectorAll('.m, td, .bd')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
        pg.set_viewport_size({"width": 794, "height": h})
        pg.screenshot(path=os.path.join(OUT, "mahjong-celeb.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); b.close()
        print("高さ", h, "はみ出し", over)
    os.remove(hp)


if __name__ == "__main__":
    render()

# -*- coding: utf-8 -*-
"""役満一覧の1枚の表（2026-12-25〜・blog-yakuman-rules の目次の下）。12種類の役満を、形の例（3Dの牌）・条件・鳴けるか・出る目安で並べる。
見た目は役満の出やすさランキング（yaku_rate_sheet.py）とそろえる。役と例は hai_sheets.py の YAKU、出る回数は yaku_rate_sheet.py の YAKUMAN から計算する（手で書かない）。
牌は3Dの牌（真正面から撮った tools/machi_sheet/tiles3d_front。裏向きは assets/tiles3d/back）。四槓子の例だけ、横向きの牌を使わずにすむよう4つとも暗槓にする。
出力（assets/hai/）: mahjong-yakuman-ichiran.png / -web.png → python3.13 tools/make_webp.py で -web.webp
実行: python3.13 tools/yakuman_ichiran_sheet.py
"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hai_sheets import CSS, FONT, SHEET2_CSS, YAKU, OUT, ROOT, parse, check  # noqa: E402
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
from yaku_rate_sheet import GAMES, YAKUMAN  # noqa: E402

NAME = "mahjong-yakuman-ichiran"
INFO = {name: (yomi, n, cond, ex) for g, items in YAKU if g == "役満" for name, yomi, m, n, cond, ex in items}
INFO["四槓子"] = INFO["四槓子"][:3] + (dict(hand="5p", win="5p", melds=[("ankan", x) for x in ("1111m", "4444p", "7777s", "2222z")]),)
# よく出る順。小四喜と大四喜は、元の集計が「四喜和」にまとめているので並べる
ORDER = ["四暗刻", "国士無双", "大三元", "小四喜", "大四喜", "字一色", "地和", "清老頭", "緑一色", "九蓮宝燈", "天和", "四槓子"]
assert sorted(ORDER) == sorted(INFO), "役満は12種類"
COND = {"四暗刻": "鳴かずに刻子を4つ", "国士無双": "一・九・字牌の13種＋どれか1枚", "九蓮宝燈": "1種類で1112345678999＋1枚", "天和": "親が、配られた14枚でアガっている",
        "地和": "子が、最初のツモでアガる（それまで鳴きなし）"}


def rate(name): return round(GAMES / YAKUMAN["四喜和" if name in ("小四喜", "大四喜") else name])


def tile(c):
    p = os.path.join(ROOT, "assets", "tiles3d", "back.webp") if c == "back" else os.path.join(ROOT, "tools", "machi_sheet", "tiles3d_front", c + ".webp")
    assert os.path.exists(p), p
    return f'<img src="file://{p}">'


def hand(ex):
    if not ex: return ""
    kan = "".join('<span class="k">' + tile("back") + tile(parse(s)[0]) * 2 + tile("back") + "</span>" for _, s in ex.get("melds", []))
    return f'<div class="h{" kk" if kan else ""}">' + "".join(tile(c) for c in parse(ex["hand"])) + '<span class="w">' + tile(parse(ex["win"])[0]) + "</span>" + kan + "</div>"


SHEET = """
body { background: #FFF4EC !important; padding: 24px 30px 18px; height: auto !important; } html { height: auto !important; }
header { margin-bottom: 10px; padding: 9px 12px 9px 16px; background: #E25A1C; } header h1 small { color: #FFE7D6; }
.pt { display: flex; gap: 8px; margin: 0 0 10px; }
.pt div { flex: 1; border-radius: 8px; padding: 6px 8px; text-align: center; font-size: 11.5px; font-weight: 800; line-height: 1.35; color: #fff; background: #E25A1C; }
.pt div:nth-child(2) { background: #C2410C; } .pt div:nth-child(3) { background: #1F2A28; } .pt b { display: block; font-size: 22px; font-weight: 900; color: #FFE68A; line-height: 1.15; }
.mk { border: 2px solid #1F2A28; background: #fff; } .hd, .rw { display: grid; grid-template-columns: 124px minmax(0, 1fr) 66px 116px; }
.hd { background: #E25A1C; color: #fff; font-size: 11.5px; font-weight: 900; } .hd span { text-align: center; padding: 4px 0; }
.rw { min-height: 71px; border-top: 1px solid #F2C6A0; } .rw:first-of-type { border-top: 0; }
.nm { display: flex; flex-direction: column; justify-content: center; padding: 0 6px 0 10px; background: #FCE6D8; border-left: 5px solid #E25A1C; border-right: 1.5px solid #1F2A28; }
.nm b { font-size: 20px; font-weight: 900; line-height: 1.15; white-space: nowrap; } .nm small { font-size: 9.5px; font-weight: 700; color: #55625F; white-space: nowrap; }
.fm { display: flex; flex-direction: column; justify-content: center; gap: 5px; padding: 6px 10px; } .fm p { font-size: 13px; font-weight: 900; line-height: 1.2; color: #1F2A28; } .fm p.big { font-size: 15px; }
.h { display: flex; align-items: flex-end; gap: 1px; } .h img { width: 25px; height: 33px; display: block; } .h .w { margin-left: 5px; padding: 2px; border-radius: 5px; background: #E75620; }
.h.kk img { width: 19px; height: 25px; } .h .k { display: flex; gap: 1px; margin-left: 4px; }
.nk { display: grid; place-items: center; border-left: 1px solid #F2C6A0; } .nk i { font-style: normal; font-size: 11.5px; font-weight: 900; border-radius: 6px; padding: 4px 5px; line-height: 1.2; text-align: center; background: #1F2A28; color: #fff; } .nk i.ok { background: #D9F0E5; color: #0F5B2A; }
.fq { display: flex; flex-direction: column; justify-content: center; align-items: center; border-left: 1px solid #F2C6A0; } .fq b { font-size: 21px; font-weight: 900; color: #C2410C; line-height: 1.1; } .fq small { font-size: 10px; font-weight: 800; color: #55625F; }
.note { margin-top: 8px; font-size: 10px; font-weight: 700; color: #55625F; line-height: 1.6; } footer { position: static !important; margin-top: 6px; }
"""


def sheet():
    rows = ""
    for nm in ORDER:
        yomi, n, cond, ex = INFO[nm]; h = hand(ex)
        rows += (f'<div class="rw"><div class="nm"><b>{nm}</b><small>{yomi}</small></div><div class="fm">{h}<p{"" if h else " class=big"}>{COND.get(nm, cond)}</p></div>'
                 f'<div class="nk">{"<i class=ok>鳴いて<br>OK</i>" if n else "<i>門前<br>のみ</i>"}</div><div class="fq"><b>{rate(nm):,}</b><small>半荘に1回{"（※）" if "四喜" in nm else ""}</small></div></div>')
    ok = sum(1 for x in INFO.values() if x[1])
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">{FONT}<style>{CSS}{LOGO_CSS}{SHEET2_CSS}{SHEET}</style></head><body>
<header><h1>麻雀 役満一覧<small>12種類の形・条件・鳴けるかどうか（よく出る順）</small></h1>{logo_html()}</header>
<div class="pt"><div>子がアガると<b>32,000点</b>ツモは子8,000・親16,000</div><div>親がアガると<b>48,000点</b>ツモは16,000オール</div><div>鳴いてもよい役満は<b>{ok}種類</b>残り{12 - ok}種類は門前のみ</div></div>
<section class="mk"><div class="hd"><span>役満</span><span>形の例（オレンジの枠＝アガリ牌）と条件</span><span>鳴き</span><span>出る目安</span></div>{rows}</section>
<p class="note">出る目安＝4人の卓で、だれか1人がその役満をアガる割合。※は小四喜と大四喜を合わせた数。四槓子の例は4つとも暗槓。<br>データ: 天鳳 鳳凰卓 2023年 {GAMES:,}半荘の集計（koba::blog）の回数から計算</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>点数・役は一般的なルール</span></footer></body></html>"""


def main():
    from playwright.sync_api import sync_playwright
    from PIL import Image
    bad = [k for k, v in INFO.items() if v[3] and check(v[3])]; assert not bad, bad
    hp = os.path.join(OUT, f"_{NAME}.html"); io.open(hp, "w", encoding="utf-8").write(sheet())
    with sync_playwright() as p:
        try: b = p.chromium.launch()
        except Exception: b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")  # クラウドの環境（入っている版がちがう）
        for suf, sc in (("", 2481 / 794), ("-web", 2)):
            pg = b.new_page(viewport={"width": 794, "height": 1123}, device_scale_factor=sc); pg.goto("file://" + hp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(1200)
            h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)"); f = os.path.join(OUT, NAME + suf + ".png")
            pg.screenshot(path=f, clip={"x": 0, "y": 0, "width": 794, "height": h}, full_page=True); Image.open(f).convert("RGB").save(f, optimize=True); print(f, Image.open(f).size, os.path.getsize(f) // 1024, "KB")
        b.close()
    os.remove(hp)


if __name__ == "__main__": main()

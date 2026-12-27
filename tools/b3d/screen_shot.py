# -*- coding: utf-8 -*-
"""「職場で麻雀大会」の、前のスクリーンとパソコンに映す絵（1600x850 の2倍）。shokuba3d.py に環境変数 SCR_DIR で渡す（2026-12-23 ユーザーの指定）。
  python3 tools/b3d/screen_shot.py <出力フォルダ>
**表の中身は、動画の中で1つにつながる**（別のAIの見直し 2026-12-23）:
  ss_ttl0／1＝大会の題のスライド（集計係 未定 → 新人）→ ss_in0〜5＝4人が同時に打ちこむ（同じ 35,000点が2人）→ ss_tie＝同点で合計がずれる（列をしぼって大きく）
  → ss_err／ss_er2＝その表に、社長が上書き → ss_sm0〜2・ss_same＝2試合目。2行目に、まちがえて若手の人を入れる → mj_qr＝まじゃすこのデザインのQRコード
字は、スクリーンが画面の幅の8割に映る時に、1080幅で40px以上に見える大きさ（ここで 78px 以上）。自作の見た目で、実在の表計算の名前・ロゴは出さない。
qr.svg は daihon_appshot.py が、本物の作り方で書き出す。mj_rank（順位）も daihon_appshot.py が、本物の画面を撮る。
標準のルール（25,000点持ち・30,000点返し・順位点10-30）。同点の計算が入っていないと、2人とも1位の＋55.0になり、合計が＋40.0になる
"""
import base64, os, sys
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); NAME = "【最新版】麻雀大会用_修正バージョン8.0"
def sc(p, r): return (p - 300) / 10 + (50, 10, -10, -30)[r]
TIE = [("小林", "若手", 350), ("吉田", "課長", 350), ("木村", "部長", 200), ("社長", "社長", 100)]; SAME = [("小林", "若手", 412), ("中村", "若手", 287), ("木村", "部長", 193), ("社長", "社長", 108)]
COL = {"小林": "#D0342C", "吉田": "#1F6FD1", "木村": "#1C8A5F", "社長": "#E07A1F", "中村": "#B4322B"}
CSS = """*{margin:0;box-sizing:border-box}body{width:1600px;height:850px;background:#fff;font-family:'Noto Sans JP',sans-serif;color:#1E2E33;overflow:hidden;position:relative}
.t{height:96px;background:#3C5A73;color:#fff;font-size:56px;font-weight:900;padding:6px 26px;letter-spacing:-1px;white-space:nowrap}
table{border-collapse:collapse;width:1600px;table-layout:fixed}td,th{border:3px solid #C3CED1;height:127px;font-size:80px;padding:0 16px;font-weight:800;position:relative;white-space:nowrap;letter-spacing:-1px}th{background:#E4EAEB;color:#6B7D80;font-size:34px;width:58px;padding:0;text-align:center}.c th{height:40px;font-size:28px}.hd td,.hd th{background:#DCE7EE;font-size:46px;height:78px}.hd th{background:#E4EAEB;font-size:34px}.n{text-align:right}
td{line-height:1.1}.big td{font-size:104px}.big .hd td{font-size:52px}
.r{background:#FBD3CC;color:#C1271B;font-weight:900}.e{font-size:60px}.y{background:#FFE9A8}.g{color:#1F7A4D}.s td{background:#F1F4F4}.s .r{background:#FBD3CC}.k{box-shadow:inset 0 0 0 10px var(--c)}.k i{position:absolute;left:-3px;top:-40px;background:var(--c);color:#fff;font:800 34px 'Noto Sans JP',sans-serif;padding:0 12px;height:42px;line-height:40px;border-radius:8px 8px 0 0;z-index:3;white-space:nowrap;letter-spacing:0}.k i+i{left:124px}
.p{position:absolute;right:20px;top:112px;background:#C1271B;color:#fff;font-weight:900;font-size:66px;padding:8px 34px;z-index:9;border-radius:18px;box-shadow:0 8px 22px #0004}
.q{display:inline-block;background:#C1271B;color:#fff;font-size:66px;font-weight:900;border-radius:14px;padding:4px 26px;letter-spacing:0}"""
def cell(tx, cls="", who=()): return f'<td class="{cls}{" k" if who else ""}"{f" style=--c:{COL[who[0]]}" if who else ""}>{tx}' + "".join(f'<i style="background:{COL[w]}">{w}</i>' for w in who) + "</td>"
def table(cols, rows, big=False, msg=""):
    """cols＝[(見出し, 幅)]・rows＝[(行の番号, [cell…], 合計の行か)]"""
    h = "".join(f'<th style="width:{w}px">{chr(65 + i)}</th>' for i, (_, w) in enumerate(cols)); t = "".join(f'<td class="{"n" if c in ("点数", "順位", "スコア") else ""}">{c}</td>' for c, _ in cols); b = "".join(f'<tr class="{"s" if s else ""}"><th>{n}</th>{"".join(c)}</tr>' for n, c, s in rows)
    return f'<style>{CSS}</style><div class="t">{NAME}</div><table class="{"big" if big else ""}"><tr class="c"><th></th>{h}</tr><tr class="hd"><th>3</th>{t}</tr>{b}</table>' + (f'<div class="p">{msg}</div>' if msg else "")
C5 = [("名前", 222), ("チーム", 222), ("点数", 392), ("順位", 262), ("スコア", 444)]
def entry(D, q=None, hot=(), msg=""):
    """点数を打ちこむ表。q＝0〜5（4人が同時に打っていく途中。5＝全員そろって計算が出る）"""
    P = [d[2] for d in D]; o = []; done = q is None or q >= 5; S = 0
    for i, (n, t, p) in enumerate(D):
        rk = sum(x > p for x in P); v = sc(p, rk); S += v; full = f"{p * 100:,}"; m = 9 if done else [q * 2 + 1, q * 2 - 1, q * 2 - 3, q * 2 - 2][i]; dn = m >= len(full); pt = full if dn else full[:max(0, m)] + "｜"; w = () if dn else (n,)
        o.append((i + 4, [cell(n), cell(t, "r" if i in hot else ""), cell(pt, "n", w), cell(str(rk + 1) if done else "", "n"), cell(f"{v:+.1f}" if done else "", "n")], False))
    o.append((8, [cell("合計"), cell(""), cell("100,000" if done else "…", "n"), cell(""), cell((f"{S:+.1f}" if abs(S) > .01 else "0.0") if done else "…", "n" + ("" if not done else " r" if abs(S) > .01 else " g"))], True)); return table(C5, o, msg=msg)
def broken(L, msg="社長が、上書きしました"):
    """計算の式がこわれた表。L＝[(点数の欄の字, そこを触っている人)]"""
    o = [(i + 4, [cell(d[0]), cell(d[1]), cell(tx, "n", w), cell("#REF!", "n r e"), cell("#REF!", "n r")], False) for i, (d, (tx, w)) in enumerate(zip(TIE, L))]
    return table(C5, o + [(8, [cell("合計"), cell(""), cell("#REF!", "n r"), cell("", ""), cell("#REF!", "n r")], True)], msg=msg)
def tie():
    """同点の所を、列をしぼって大きく映す（名前・点数・順位・スコア）"""
    P = [d[2] for d in TIE]; o = [(i + 4, [cell(n), cell(f"{p * 100:,}", "n" + (" y" if P.count(p) > 1 else "")), cell(str(sum(x > p for x in P) + 1), "n" + (" r" if P.count(p) > 1 else "")), cell(f"{sc(p, sum(x > p for x in P)):+.1f}", "n" + (" r" if P.count(p) > 1 else ""))], False) for i, (n, _, p) in enumerate(TIE)]
    o.append((8, [cell("合計"), '<td colspan="2" class="n"><span class="q">0に、ならない！</span></td>', cell("+40.0", "n r")], True)); return table([("名前", 300), ("点数", 510), ("順位", 230), ("スコア", 502)], o, True)
def second(q):
    """2試合目: 名前とチームは前から入っている。2行目（課長の席）へ、まちがえて若手の中村を入れる"""
    D = [("小林", "若手", "41,200"), ("吉田", "課長", ""), ("木村", "部長", ""), ("社長", "社長", "")] if q == 0 else [("小林", "若手", "41,200"), ("中村｜", "若手", ""), ("木村", "部長", "19,｜"), ("社長", "社長", "10｜")] if q == 1 else [("小林", "若手", "41,200"), ("中村", "若手", "28,700"), ("木村", "部長", "19,300"), ("社長", "社長", "10,800")]
    o = [(i + 4, [cell(n, "", ("中村",) if q == 1 and i == 1 else ()), cell(t), cell(p, "n", ("木村",) if q == 1 and i == 2 else ()), cell("", "n"), cell("", "n")], False) for i, (n, t, p) in enumerate(D)]; return table(C5, o + [(8, [cell("合計"), cell(""), cell("…", "n"), cell(""), cell("…", "n")], True)])
def slide(who, new):
    return f'''<style>*{{margin:0;box-sizing:border-box}}body{{width:1600px;height:850px;background:#F6F9FA;font-family:'Noto Sans JP',sans-serif;color:#1E2E33;overflow:hidden;position:relative;text-align:center}}.b{{position:absolute;left:0;right:0;height:46px;background:repeating-linear-gradient(90deg,#D0342C 0 80px,#fff 80px 160px)}}h1{{font-size:170px;font-weight:900;letter-spacing:-6px;padding-top:120px;line-height:1.25}}h2{{font-size:86px;font-weight:900;color:#3C5A73;margin-top:6px}}p{{display:inline-block;margin-top:44px;background:#fff;border:6px solid #C3CED1;border-radius:26px;font-size:86px;font-weight:900;padding:12px 50px;line-height:1.35}}p b{{color:{"#D0342C" if new else "#8A9AA5"};margin-left:36px}}</style><div class="b" style="top:0"></div><div class="b" style="bottom:0"></div><h1>社内麻雀大会</h1><h2>10チーム対抗戦</h2><p>集計係<b>{who}</b></p>'''
PAGES = {"ss_ttl0": slide("未定", False), "ss_ttl1": slide("新人", True), **{f"ss_in{q}": entry(TIE, q) for q in range(6)}, "ss_tie": tie(), "ss_err": broken([("社長だよ", ("社長",)), ("35,000", ()), ("20,000", ("木村",)), ("あれ？", ())]), "ss_er2": broken([("35,000", ("吉田",)), ("社長だよ", ("社長",)), ("20,000", ()), ("あれ？", ("木村",))]),
         **{f"ss_sm{q}": second(q) for q in range(3)}, "ss_same": entry(SAME, None, (0, 1), "若手 対 若手…？")}
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 1600, "height": 850}, device_scale_factor=2)
    for k, h in PAGES.items(): g.set_content(h); g.wait_for_timeout(120); g.screenshot(path=os.path.join(OUT, k + ".png")); w = g.evaluate("() => [...document.querySelectorAll('td, h1, p, .p, .t')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.innerText)"); print(k, "はみ出し " + str(w) if w else "ok")
    logo = "data:image/png;base64," + base64.b64encode(open(os.path.join(HERE, "..", "..", "assets", "favicon.png"), "rb").read()).decode(); svg = open(os.path.join(OUT, "qr.svg"), encoding="utf-8").read(); ic = "data:image/png;base64," + base64.b64encode(open(os.path.join(HERE, "..", "..", "assets", "icon-192.png"), "rb").read()).decode(); assert "/assets/icon-192.png" in svg, "QRコードの真ん中のアイコンが無い"; svg = svg.replace("/assets/icon-192.png", ic)      # 真ん中に、まじゃすこのアイコン（アプリと同じ作り。住所のままだと、この画面では読めず、穴になる）
    g.set_content(f'''<style>*{{margin:0;box-sizing:border-box}}body{{width:1600px;height:850px;background:#177083;font-family:'Noto Sans JP',sans-serif;color:#fff;overflow:hidden;display:flex;align-items:center;gap:70px;padding:0 70px}}.q{{background:#fff;border-radius:40px;padding:34px;width:720px;height:720px;flex:none}}.q svg{{width:100%;height:100%;display:block}}.l{{display:flex;align-items:center;gap:26px}}.l img{{width:128px;height:128px;border-radius:28px}}h1{{font-size:108px;font-weight:900;letter-spacing:-3px;white-space:nowrap}}h2{{font-size:76px;font-weight:900;line-height:1.35;margin:44px 0 40px}}p{{background:#E75620;border-radius:22px;font-size:54px;font-weight:900;padding:18px 32px;width:max-content;line-height:1.35}}</style><div class="q">{svg}</div><div><div class="l"><img src="{logo}"><h1>まじゃすこ</h1></div><h2>今の順位は、<br>ここから</h2><p>ダウンロードなし<br>開くだけで使える</p></div>''')
    g.wait_for_timeout(300); g.screenshot(path=os.path.join(OUT, "mj_qr.png")); b64 = lambda n: "data:image/png;base64," + base64.b64encode(open(os.path.join(OUT, n + ".png"), "rb").read()).decode(); g.set_viewport_size({"width": 400, "height": 779})      # 人が持つスマホの画面（幅76:高さ148）: カメラでQRコードを読む所・開いた所
    g.set_content(f'<style>*{{margin:0;box-sizing:border-box}}body{{background:#EDF1F0;width:400px;height:779px;position:relative;overflow:hidden}}img{{position:absolute;left:-52px;top:232px;width:760px;box-shadow:0 0 0 9px #2B3338}}i{{position:absolute;width:86px;height:86px;border:0 solid #FFC72E}}p{{position:absolute;left:0;right:0;bottom:0;height:120px;background:#1F2A28}}p:after{{content:"";position:absolute;left:158px;top:18px;width:84px;height:84px;border-radius:50%;background:#fff;box-shadow:inset 0 0 0 7px #1F2A28,0 0 0 5px #fff}}</style><img src="{b64("mj_qr")}"><i style="left:20px;top:240px;border-width:12px 0 0 12px"></i><i style="right:20px;top:240px;border-width:12px 12px 0 0"></i><i style="left:20px;top:548px;border-width:0 0 12px 12px"></i><i style="right:20px;top:548px;border-width:0 12px 12px 0"></i><p></p>'); g.wait_for_timeout(200); g.screenshot(path=os.path.join(OUT, "ph_cam.png"))
    g.set_content(f'<style>*{{margin:0}}body{{width:400px;height:779px;overflow:hidden}}img{{width:400px;display:block}}</style><img src="{b64("team")}">'); g.wait_for_timeout(200); g.screenshot(path=os.path.join(OUT, "ph_app.png")); b.close()

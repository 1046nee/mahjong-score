# -*- coding: utf-8 -*-
"""「職場で麻雀大会」の、前のスクリーンとパソコンに映す絵（1600x850）。shokuba3d.py に環境変数 SCR_DIR で渡す（2026-12-23 ユーザーの指定）。
  python3 tools/b3d/screen_shot.py <出力フォルダ>
ss_in＝みんなで同時に入力／ss_tie＝同点で合計がずれる／ss_same＝味方同士が対戦／ss_err＝上書きと数式のこわれ … 自作の見た目で、実在の表計算の名前・ロゴは出さない
mj_qr＝まじゃすこのデザインのQRコード（qr.svg は daihon_appshot.py が、本物の作り方で書き出す）。mj_rank（順位）は daihon_appshot.py が、本物の画面を撮る
標準のルール（25,000点持ち・30,000点返し・順位点10-30）。同点の計算が入っていないと、2人とも1位の＋55.0になり、合計が＋40.0になる
"""
import base64, os, sys
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); NAME = "【最新版】麻雀大会用_修正バージョン8.0"
def sc(p, r): return (p - 300) / 10 + (50, 10, -10, -30)[r]
OK_ = [("小林", "若手", 412), ("吉田", "課長", 287), ("木村", "部長", 193), ("社長", "社長", 108)]; TIE = [("小林", "若手", 350), ("吉田", "課長", 350), ("木村", "部長", 200), ("社長", "社長", 100)]; SAME = [("小林", "若手", 412), ("中村", "若手", 287), ("木村", "部長", 193), ("社長", "社長", 108)]
COL = {"小林": "#D0342C", "吉田": "#1F6FD1", "木村": "#1C8A5F", "社長": "#E07A1F", "森": "#8E44AD"}
CSS = """*{margin:0;box-sizing:border-box}body{width:1600px;height:850px;background:#fff;font-family:'Noto Sans JP',sans-serif;color:#1E2E33;overflow:hidden;position:relative}
.t{height:112px;background:#3C5A73;color:#fff;font-size:58px;font-weight:900;padding:12px 30px;letter-spacing:-1px;white-space:nowrap}
table{border-collapse:collapse;width:1600px;table-layout:fixed}td,th{border:3px solid #C3CED1;height:104px;font-size:62px;padding:0 24px;font-weight:800;position:relative}th{background:#E4EAEB;color:#6B7D80;font-size:38px;width:80px;padding:0;text-align:center}.c th{height:52px}.hd td{background:#DCE7EE;font-size:46px;height:80px}.n{text-align:right}
.r{background:#FBD3CC;color:#C1271B;font-weight:900}.g{color:#1F7A4D}.s td{background:#F1F4F4}.k{box-shadow:inset 0 0 0 9px var(--c)}.k i{position:absolute;left:-3px;top:-44px;background:var(--c);color:#fff;font:800 34px 'Noto Sans JP',sans-serif;padding:0 14px;height:46px;line-height:44px;border-radius:8px 8px 0 0;z-index:3;white-space:nowrap}.k i+i{left:112px}
.p{position:absolute;right:26px;top:128px;background:#C1271B;color:#fff;font-weight:900;font-size:58px;padding:10px 34px;z-index:9;border-radius:18px;box-shadow:0 8px 22px #0004}"""
def cell(tx, cls="", who=()): return f'<td class="{cls}{" k" if who else ""}"{f" style=--c:{COL[who[0]]}" if who else ""}>{tx}' + "".join(f'<i style="background:{COL[w]}">{w}</i>' for w in who) + "</td>"
def page(kind):
    D = {"ss_tie": TIE, "ss_same": SAME}.get(kind, OK_); P = [d[2] for d in D]; o = ""; S = 0
    for i, (n, t, p) in enumerate(D):
        rk = sum(x > p for x in P); v = sc(p, rk); S += v; bad = kind == "ss_tie" and P.count(p) > 1; same = kind == "ss_same" and t == "若手"; pt, a, b, w = f"{p * 100:,}", str(rk + 1), f"{v:+.1f}", ()
        if kind == "ss_in": pt, a, b, w = (("41,200", "1", "+61.2", ("森",)), ("28,7｜", "", "", ("吉田",)), ("｜", "", "", ("木村",)), ("10｜", "", "", ("社長",)))[i]
        if kind.startswith("ss_in") and len(kind) == 6:      # 動画: みんなで打ちこんでいく途中（0〜5）
            q = int(kind[5]); full = f"{p * 100:,}"; m = [q * 2 + 1, q * 2 - 1, q * 2 - 3, q * 2 - 2][i]; dn = m >= len(full); pt = full if dn else full[:max(0, m)] + "｜"; w = () if dn else ((("小林",), ("吉田",), ("木村",), ("社長",))[i]); a, b = (a, b) if dn else ("", "")
        if kind == "ss_er2": pt, a, b, w = (("社長だよ", "#REF!", "#REF!", ("社長",)), ("41,200", "#REF!", "#REF!", ("吉田",)), ("28,700", "#REF!", "#REF!", ("木村", "森")), ("あれ？", "#REF!", "#REF!", ()))[i]
        if kind == "ss_err": pt, a, b, w = (("41,200", "#REF!", "#REF!", ()), ("28,700", "#REF!", "#REF!", ("社長", "吉田")), ("28,700", "#REF!", "#REF!", ()), ("あれ？", "#REF!", "#REF!", ("木村",)))[i]
        e = kind in ("ss_err", "ss_er2"); o += f'<tr><th>{i + 4}</th>{cell(n)}{cell(t, "r" if same else "")}{cell(pt, "n", w)}{cell(a, "n" + (" r" if bad or e else ""))}{cell(b, "n" + (" r" if bad or e else ""))}</tr>'
    tot = {"ss_in": ("…", "…"), "ss_err": ("#REF!", "#REF!")}.get("ss_err" if kind == "ss_er2" else "ss_in" if kind.startswith("ss_in") and kind != "ss_in5" else kind, ("100,000", "0.0" if abs(S) < .01 else f"{S:+.1f}")); o += f'<tr class="s"><th>8</th><td>合計</td><td></td><td class="n">{tot[0]}</td><td></td><td class="n {"g" if tot[1] == "0.0" else "r" if tot[1] != "…" else ""}">{tot[1]}</td></tr>'
    msg = {"ss_tie": "合計が、0にならない！", "ss_same": "若手 対 若手…？", "ss_err": "社長が、上書きしました", "ss_er2": "社長が、上書きしました"}.get(kind); print(kind, tot)
    return f'<style>{CSS}</style><div class="t">{NAME}</div><table><tr class="c"><th></th><th style="width:290px">A</th><th style="width:250px">B</th><th style="width:360px">C</th><th style="width:230px">D</th><th style="width:390px">E</th></tr><tr class="hd"><th>3</th><td>名前</td><td>チーム</td><td class="n">点数</td><td class="n">順位</td><td class="n">スコア</td></tr>{o}</table>' + (f'<div class="p">{msg}</div>' if msg else "")
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 1600, "height": 850})
    for k in ("ss_in", "ss_tie", "ss_same", "ss_err", "ss_er2", *[f"ss_in{q}" for q in range(6)]): g.set_content(page(k)); g.wait_for_timeout(200); g.screenshot(path=os.path.join(OUT, k + ".png"))
    logo = "data:image/png;base64," + base64.b64encode(open(os.path.join(HERE, "..", "..", "assets", "favicon.png"), "rb").read()).decode(); svg = open(os.path.join(OUT, "qr.svg"), encoding="utf-8").read()
    g.set_content(f'''<style>*{{margin:0;box-sizing:border-box}}body{{width:1600px;height:850px;background:#177083;font-family:'Noto Sans JP',sans-serif;color:#fff;overflow:hidden;display:flex;align-items:center;gap:70px;padding:0 70px}}.q{{background:#fff;border-radius:40px;padding:34px;width:720px;height:720px;flex:none}}.q svg{{width:100%;height:100%;display:block}}.l{{display:flex;align-items:center;gap:26px}}.l img{{width:128px;height:128px;border-radius:28px}}h1{{font-size:108px;font-weight:900;letter-spacing:-3px;white-space:nowrap}}h2{{font-size:76px;font-weight:900;line-height:1.35;margin:44px 0 40px}}p{{background:#E75620;border-radius:22px;font-size:54px;font-weight:900;padding:18px 32px;width:max-content;line-height:1.35}}</style><div class="q">{svg}</div><div><div class="l"><img src="{logo}"><h1>まじゃすこ</h1></div><h2>今の順位は、<br>ここから</h2><p>ダウンロードなし<br>開くだけで使える</p></div>''')
    g.wait_for_timeout(300); g.screenshot(path=os.path.join(OUT, "mj_qr.png")); b.close()

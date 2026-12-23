# -*- coding: utf-8 -*-
"""「職場で麻雀大会」の、新人が作った表計算の画面（自作の見た目。実在の表計算の名前・ロゴ・配置に似せない）。
  python3 tools/b3d/sheet_shot.py <出力フォルダ>  → ss_ok・ss_tie・ss_same（540x960 の全面の絵を2倍で）
標準のルール（25,000点持ち・30,000点返し・順位点10-30）。同点の計算が入っていないと、2人とも1位の＋55.0になり、合計が＋40.0になる
"""
import os, sys
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
def sc(p, r): return (p - 300) / 10 + (50, 10, -10, -30)[r]
OK_ = [("小林", "若手", 412), ("吉田", "課長", 287), ("木村", "部長", 193), ("社長", "社長", 108)]; TIE = [("小林", "若手", 350), ("吉田", "課長", 350), ("木村", "部長", 200), ("社長", "社長", 100)]; SAME = [("小林", "若手", 412), ("中村", "若手", 287), ("木村", "部長", 193), ("社長", "社長", 108)]
def rows(D, kind):
    P = [d[2] for d in D]; o = ""; S = 0
    for i, (n, t, p) in enumerate(D):
        rk = sum(x > p for x in P); v = sc(p, rk); S += v; bad = kind == "tie" and P.count(p) > 1; same = kind == "same" and t == "若手"
        o += f'<tr><th>{i + 4}</th><td>{n}</td><td class="{"r" if same else ""}">{t}</td><td class="n">{p * 100:,}</td><td class="n {"r" if bad else ""}">{rk + 1}</td><td class="n {"r" if bad else ""}">{v:+.1f}</td></tr>'
    return o + f'<tr class="s"><th>8</th><td>合計</td><td></td><td class="n">{sum(P) * 100:,}</td><td></td><td class="n {"r" if abs(S) > .01 else "g"}">{S:+.1f}</td></tr>'.replace("+0.0", "0.0"), S
CSS = """*{margin:0;box-sizing:border-box}body{width:540px;height:960px;background:#F4F6F5;font-family:'Noto Sans JP',sans-serif;color:#1E2E33}
.t{height:150px;padding:92px 22px 0;background:#3C5A73;color:#fff;font-size:23px;font-weight:800}.f{height:52px;background:#fff;border-bottom:2px solid #C6D0D2;padding:12px 18px;font-size:19px;color:#51666A}.f b{color:#3C5A73;margin-right:12px}
.w{position:relative;padding-top:24px}.h{font-size:25px;font-weight:800;padding:0 18px 12px}table{border-collapse:collapse;width:540px;background:#fff}td,th{border:1.5px solid #CBD5D7;height:59px;font-size:24px;padding:0 9px;font-weight:700}th{background:#E4EAEB;color:#6B7D80;font-size:18px;width:34px}.c th{height:34px}.hd td{background:#DCE7EE;font-size:20px;height:50px}.n{text-align:right}.r{background:#FBD9D3;color:#C1271B;font-weight:900}.g{color:#1F7A4D}.s td{background:#F1F4F4}
.m{margin:104px auto 0;width:max-content;background:#C1271B;color:#fff;font-weight:900;font-size:30px;padding:13px 26px;border-radius:12px}.m.k{background:#1F7A4D}"""
def page(D, kind, f, msg, ok=False):
    r, S = rows(D, kind); return f'<style>{CSS}</style><div class="t">麻雀大会_最終_本当に最終</div><div class="f"><b>fx</b>{f}</div><div class="w"><div class="h">第1試合　3卓</div><table><tr class="c"><th></th><th style="width:96px">A</th><th style="width:86px">B</th><th style="width:128px">C</th><th style="width:78px">D</th><th>E</th></tr><tr class="hd"><th>3</th><td>名前</td><td>チーム</td><td class="n">点数</td><td class="n">順位</td><td class="n">スコア</td></tr>{r}</table><div class="m {"k" if ok else ""}">{msg}</div></div>', S
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_context(viewport={"width": 540, "height": 960}, device_scale_factor=2).new_page()
    for n, D, k, f, m, ok in (("ss_ok", OK_, "ok", "=(C4-30000)/1000+順位点(D4)", "合計 0　ぴったり！", True), ("ss_tie", TIE, "tie", "=(C5-30000)/1000+順位点(D5)", "合計が、0にならない", False), ("ss_same", SAME, "same", "=チーム(A5)", "若手 対 若手…？", False)):
        h, S = page(D, k, f, m, ok); print(n, round(S, 1)); g.set_content(h); g.wait_for_timeout(200); g.screenshot(path=os.path.join(OUT, n + ".png"))
    b.close()

# -*- coding: utf-8 -*-
"""動画に出すトーク画面（自作。どのアプリのロゴ・色・配置にも似せない）と、写真が並ぶ画面。名前は架空で、daihon_appshot.py と同じ。
  python3 tools/b3d/talk_shot.py <sasou|line> <出力フォルダ> [スコア表の写真,…] [ねこの写真]
sasou → talk.png（「行く！」が続く）／line → talk.png（スコア表の写真と「字、読めない」）・many.png（写真が何十枚も。1枚だけねこ）
"""
import base64, datetime, os, random, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from safe import VW, VH
KIND, OUT = sys.argv[1:3]; PH = sys.argv[3].split(",") if len(sys.argv) > 3 else []; CAT = sys.argv[4] if len(sys.argv) > 4 else ""; os.makedirs(OUT, exist_ok=True)
def uri(p, w=0): return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()      # 写真は先に小さくしておく（幅420くらい。大きいままだと、何十枚も並べる絵が終わらない）
COL = {"そうた": "#177083", "れん": "#C9542E", "ひまり": "#B8860B", "ゆうま": "#4261AA", "さくら": "#A8487A", "だいき": "#3E8E5A", "ほのか": "#7A5BC2", "いつき": "#5E6B78", "ゆうすけ": "#177083", "まなみ": "#A8487A", "こうへい": "#4261AA", "りさ": "#3E8E5A"}
CSS = """*{box-sizing:border-box;margin:0}body{width:%dpx;height:%dpx;font-family:'Noto Sans JP',sans-serif;background:#EEF3EF;color:#18343B;overflow:hidden}
.hd{height:62px;padding:22px 18px 0;background:#fff;border-bottom:2px solid #D7E2DE;font-weight:800;font-size:17px;display:flex;gap:8px;align-items:center}.hd small{font-weight:600;color:#6B7D80;font-size:13px}
.d{margin:14px auto 4px;width:max-content;font-size:11.5px;color:#6B7D80;font-weight:700}.m{display:flex;gap:8px;padding:7px 14px;align-items:flex-start}.av{width:36px;height:36px;border-radius:12px;color:#fff;font-weight:800;font-size:16px;display:grid;place-items:center;flex:none}
.n{font-size:11px;color:#51666A;font-weight:700;margin:0 0 3px 2px}.t{background:#fff;border-radius:6px 16px 16px 16px;padding:9px 13px;font-size:16px;font-weight:700;width:max-content;max-width:228px;line-height:1.45}.tm{font-size:10.5px;color:#7C8E91;align-self:flex-end;font-weight:600;white-space:nowrap}
.me{flex-direction:row-reverse}.me .t{background:#FFE2A8;border-radius:16px 6px 16px 16px}.ph{width:172px;height:214px;object-fit:cover;border-radius:6px 14px 14px 14px;display:block}""" % (VW, VH)
def msg(who, tx, tm, me=False, ph=None):
    b = f'<img class="ph" src="{ph}">' if ph else f'<div class="t">{tx}</div>'; return f'<div class="m me">{b}<div class="tm">{tm}</div></div>' if me else f'<div class="m"><div class="av" style="background:{COL[who]}">{who[0]}</div><div><div class="n">{who}</div>{b}</div><div class="tm">{tm}</div></div>'
def page(title, n, day, L): return f'<style>{CSS}</style><div class="hd">{title}<small>{n}人</small></div><div class="d">{day}</div>' + "".join(L)
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=780 / VW).new_page()
    def cap(html, name): g.set_content(html); g.wait_for_timeout(250); g.screenshot(path=os.path.join(OUT, name + ".png"))
    if KIND == "sasou": cap(page("麻雀なかま", 8, "12月18日（金）", [msg("そうた", "今日、打てる人いる？", "18:02", True), msg("れん", "行く！", "18:02"), msg("ひまり", "行く！", "18:03"), msg("ゆうま", "行けます！", "18:05"), msg("さくら", "私も行く！", "18:06"), msg("だいき", "行く！", "18:06"), msg("いつき", "混ぜて！", "18:07"), msg("ほのか", "8人だ。2卓にしよう", "18:08")]), "talk")
    else:
        cap(page("いつもの麻雀", 4, "12月20日（日）", [msg("こうへい", "今日の結果！", "23:41"), msg("こうへい", "", "23:41", ph=uri(PH[0])), msg("りさ", "字、読めない…", "23:44"), msg("まなみ", "これ、7？ 1？", "23:45"), msg("ゆうすけ", "書いたけど、分からない", "23:52", True)]), "talk")
        day_ = lambda n: (lambda d: f"{d.month}/{d.day}")(datetime.date(2025, 4, 13) + datetime.timedelta(days=14 * n))      # 2週に1回、日曜に1枚（仲間のページのゲームの数と同じ45回）
        R = random.Random(4); U = [uri(x, 360) for x in PH]; c = []; W_, H_, N = 540, 960, 5; k = 0
        for r in range(9):
            for q in range(N):
                cat = CAT and (r, q) == (5, 3); s = uri(CAT, 360) if cat else U[k % len(U)]; k += R.randrange(1, 3); z = 1 if cat else R.uniform(1.02, 1.5); c.append(f'<div class="c"><img src="{s}" style="transform:scale({z}) rotate({0 if cat else R.uniform(-9, 9):.1f}deg);object-position:{R.randrange(30, 70)}% {50 if cat else R.randrange(20, 80)}%;filter:brightness({R.uniform(.82, 1.12):.2f})"><b>{day_(r * N + q)}</b></div>')
        g.set_viewport_size({"width": W_, "height": H_}); cap(f'<style>*{{margin:0;box-sizing:border-box}}body{{width:{W_}px;height:{H_}px;background:#EEF3EF;overflow:hidden;font-family:"Noto Sans JP",sans-serif}}.g{{display:grid;grid-template-columns:repeat({N},1fr);gap:4px;margin-top:-34px}}.c{{height:118px;overflow:hidden;position:relative}}.c img{{width:100%;height:100%;object-fit:cover}}.c b{{position:absolute;left:4px;bottom:3px;color:#fff;font-size:13px;background:#18343B;padding:0 5px;border-radius:3px}}</style><div class="g">{"".join(c)}</div>', "many")
    b.close()
print("ok", sorted(os.listdir(OUT)))

# 本物のアプリをスタブで動かし、動画の最後に出す画面を撮る（架空の4チーム16人）
import os, re, sys
MJ_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))      # 使い方: python tools/b3d/jansoucut_appshot.py <出力フォルダ>
src=open('' + MJ_ + '/tools/shoot_team_demo.py').read()
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
src=src.replace('MJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))',f"MJ = {MJ_!r}").replace('from PIL import Image','')
src=re.sub(r'^OUT = .*$',f"OUT = '{OUT}'",src,flags=re.M); src=re.sub(r'^SHOTS = .*$',f"SHOTS = '{OUT}'",src,flags=re.M); src=re.sub(r'^PORT = .*$','PORT = 8811',src,flags=re.M)
i=src.index('def shot('); j=src.index('def ',i+5); src=src[:i]+'''def shot(pg, name, sel=None, full=False): pass
def cap(pg, name): pg.screenshot(path=os.path.join(OUT, name + ".png"))

'''+src[j:]
i=src.index('        for name, sel in (("team-rank"'); j=src.index('        print("errors"',i)
src=src[:i]+'''        cap(pg, "team"); pg.evaluate("hideAppLine && 0") if False else None
        pg.evaluate("document.querySelector('#chart-card').scrollIntoView({block:'start'}); window.scrollBy(0,-20)"); pg.wait_for_timeout(500); cap(pg, "chart")
        pg.evaluate("document.querySelector('#rank-card').scrollIntoView({block:'start'}); window.scrollBy(0,-20)"); pg.wait_for_timeout(500); cap(pg, "stats")
        pg.evaluate("window.scrollTo(0,0)"); pg.evaluate("openSheet(-1)"); pg.wait_for_timeout(400); pg.evaluate("[1, 6, 10, 15].forEach(i => toggleSheetMember(i))"); pg.wait_for_timeout(400); cap(pg, "in0")
        ids = pg.evaluate('() => [...document.querySelectorAll("[id^=si-]")].filter(e => e.offsetParent).map(e => e.id)'); print(ids)
        for k, v in enumerate(("423", "281", "186")):
            pg.evaluate("([id, v]) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", [ids[k], v]); pg.wait_for_timeout(200); cap(pg, f"in{k+1}")
        pg.evaluate("autoFill()"); pg.wait_for_timeout(350); cap(pg, "in4")
        pg.evaluate("submitRound()"); pg.wait_for_timeout(900); pg.evaluate("window.scrollTo(0,0)"); cap(pg, "done")
'''+src[j:]
exec(compile(src,'x','exec'))

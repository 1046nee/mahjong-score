"""役満の作り方: 3Dのコマ（yakuman.py）に、字幕・役の札・点数を重ねて mp4 にする。

実行: python tools/b3d/yakuman_overlay.py <コマのフォルダ> <出力.mp4>
  - <コマのフォルダ> は yakuman.py の --out（f0000.png … と timeline.json）
  - 文字は Playwright の HTML で1コマずつ透明PNGにして、ffmpeg で重ねる（Blender の中で文字を作らない）
  - 声はまだ無し（字幕だけ）。音を足すときは narration.py / music.py の作りに合わせる
"""
import json
import os
import subprocess
import sys

from playwright.sync_api import sync_playwright

SRC, OUT = sys.argv[1], sys.argv[2]
TL = json.load(open(os.path.join(SRC, "timeline.json"), encoding="utf-8"))
W, H = TL["size"]
FPS = TL["fps"]
NF = int(round(TL["end"] * FPS))
OV = os.path.join(SRC, "ov"); os.makedirs(OV, exist_ok=True)

HTML = """<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@700;900&family=Noto+Serif+JP:wght@900&family=Montserrat:wght@800;900&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0}
html,body{width:@@W@@px;height:@@H@@px;background:transparent;overflow:hidden;font-family:"Noto Sans JP";color:#fff}
.ab{position:absolute;left:0;right:0}
/* 上の帯: 何の回か */
#top{top:22px;display:flex;justify-content:center}
#top div{background:#177083;border:3px solid #fff;border-radius:999px;padding:5px 18px 6px;font-weight:900;font-size:22px;letter-spacing:.04em;box-shadow:0 3px 0 rgba(0,0,0,.35)}
#top b{color:#FFD86B}
/* 点差 */
#gap{top:78px;display:flex;justify-content:center;gap:8px}
#gap span{background:rgba(10,20,24,.78);border:2px solid #C92F42;border-radius:10px;padding:3px 10px 4px;font-weight:700;font-size:14px}
#gap span.me{border-color:#C92F42}#gap span.tp{border-color:#D4A017}
#gap em{font-style:normal;font-family:Montserrat;font-weight:900;font-size:16px}
#gap.big span{font-size:18px;padding:6px 14px}#gap.big em{font-size:22px}
#gaptx{top:126px;text-align:center;font-weight:900;font-size:30px;color:#fff;-webkit-text-stroke:7px #C92F42;paint-order:stroke}
/* 役の札 */
#stamp{top:170px;display:flex;justify-content:center}
#stamp .in{background:#fff;color:#1a1a1a;border:5px solid #E75620;border-radius:16px;padding:8px 22px 10px;text-align:center;box-shadow:0 6px 0 rgba(0,0,0,.35);transform-origin:50% 50%}
#stamp .y{font-family:"Noto Serif JP";font-weight:900;font-size:50px;line-height:1.1;letter-spacing:.06em}
#stamp .r{font-size:14px;font-weight:700;color:#555;margin-top:2px}
#stamp .h{display:inline-block;margin-top:6px;background:#E75620;color:#fff;border-radius:999px;padding:3px 16px 4px;font-weight:900;font-size:18px}
/* 今アガると */
#card{top:600px;display:flex;justify-content:center}
#card .in{position:relative;background:#FFF8E6;color:#1a1a1a;border:4px solid #D4A017;border-radius:14px;padding:6px 20px 8px;text-align:center;box-shadow:0 5px 0 rgba(0,0,0,.35)}
#card .k{font-size:15px;font-weight:900;color:#8a6a00}
#card .v{font-size:28px;font-weight:900;letter-spacing:.02em}
#card .x{position:absolute;inset:-14px -10px;display:none}
#card.no .x{display:block}
#card.no .in{filter:saturate(.4) brightness(.85)}
#card .x:before,#card .x:after{content:"";position:absolute;left:50%;top:50%;width:118%;height:9px;background:#C92F42;border-radius:6px;transform:translate(-50%,-50%) rotate(-14deg);box-shadow:0 2px 0 rgba(0,0,0,.3)}
#card .x:after{transform:translate(-50%,-50%) rotate(14deg)}
#card .nt{position:absolute;right:-18px;bottom:-22px;background:#C92F42;color:#fff;font-weight:900;font-size:16px;border-radius:999px;padding:2px 12px 3px;display:none;transform:rotate(-6deg)}
#card.no .nt{display:block}
/* 待ち */
#wait{top:540px;text-align:center}
#wait span{background:#177083;border:3px solid #fff;border-radius:999px;padding:4px 18px 5px;font-weight:900;font-size:22px}
/* 最後の役名 */
#fin{top:250px;text-align:center}
#fin .y{font-family:"Noto Serif JP";font-weight:900;font-size:58px;line-height:1.1;color:#FFE07A;-webkit-text-stroke:9px #3a1d00;paint-order:stroke;letter-spacing:.04em}
#fin .r{margin-top:6px;font-weight:700;font-size:15px;-webkit-text-stroke:4px #000;paint-order:stroke}
#fin .h{display:inline-block;margin-top:12px;background:#C92F42;border:3px solid #fff;border-radius:999px;padding:4px 24px 6px;font-weight:900;font-size:28px}
/* 点と順位 */
#sc{top:560px;text-align:center}
#sc .p{font-family:Montserrat;font-weight:900;font-size:56px;color:#fff;-webkit-text-stroke:8px #177083;paint-order:stroke}
#sc .rk{display:inline-flex;align-items:center;gap:10px;margin-top:6px;font-weight:900;font-size:26px}
#sc .rk i{font-style:normal;border-radius:12px;padding:4px 16px 6px;border:3px solid #fff}
#sc .rk .a{background:#C92F42}#sc .rk .b{background:#D4A017;font-size:34px}
#sc .rk .ar{font-size:26px;-webkit-text-stroke:5px #000;paint-order:stroke}
#note{bottom:150px;text-align:center;font-size:13px;font-weight:700;-webkit-text-stroke:4px #000;paint-order:stroke}
/* 字幕 */
#say{bottom:62px;padding:0 22px;text-align:center;text-wrap:balance;word-break:keep-all;overflow-wrap:anywhere;font-weight:900;font-size:27px;line-height:1.35;-webkit-text-stroke:7px #0b1a1f;paint-order:stroke}
#brand{bottom:18px;text-align:center;font-family:Montserrat;font-weight:800;font-size:13px;letter-spacing:.12em;opacity:.75}
.hide{display:none!important}
</style></head><body>
<div id="top" class="ab"><div><b>役満</b>の作り方 #@@EP@@</div></div>
<div id="gap" class="ab"><span class="me">あなた <em>1,000</em> ラス</span><span class="tp">トップ <em>67,000</em></span></div>
<div id="gaptx" class="ab hide"></div>
<div id="stamp" class="ab hide"><div class="in"><div class="y"></div><div class="r"></div><div class="h"></div></div></div>
<div id="wait" class="ab hide"><span></span></div>
<div id="card" class="ab hide"><div class="in"><div class="k"></div><div class="v"></div><div class="x"></div><div class="nt">アガらない</div></div></div>
<div id="fin" class="ab hide"><div class="y"></div><div class="r"></div><div class="h"></div></div>
<div id="sc" class="ab hide"><div class="p"></div><div class="rk"><i class="a">ラス</i><span class="ar">→</span><i class="b">1着</i></div></div>
<div id="note" class="ab hide"></div>
<div id="say" class="ab"></div>
<div id="brand" class="ab">majasco.jp</div>
<script>
const TL = @@TL@@;
const $ = id => document.getElementById(id);
const show = (id, on) => $(id).classList.toggle('hide', !on);
const ease = u => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
const pop = u => u < .25 ? .6 + 1.8 * u + (u > .15 ? (.25 - u) : 0) : 1;   // 出るときに少し大きく
// 「今アガると」は次の場面で × を付けて見せる
let last = null;
TL.scenes.forEach(s => { if (s.card) last = s.card; else if (s.xcard) s._x = last; });
function frame(t) {
  const s = TL.scenes.find(x => t >= x.t[0] && t < x.t[1]) || TL.scenes[TL.scenes.length - 1];
  const u = (t - s.t[0]) / (s.t[1] - s.t[0]), lt = t - s.t[0];
  $('say').textContent = s.say || '';
  $('say').style.opacity = Math.min(1, lt / .3);
  show('stamp', !!s.stamp);
  if (s.stamp) {
    const q = $('stamp').querySelector('.in');
    q.querySelector('.y').textContent = s.stamp[0]; q.querySelector('.r').textContent = s.stamp[1]; q.querySelector('.h').textContent = s.stamp[2];
    q.style.transform = `scale(${pop(lt)}) rotate(${-3 + 3 * ease(lt / .4)}deg)`;
  }
  const c = s.card || s._x;
  show('card', !!c);
  if (c) {
    $('card').classList.toggle('no', !s.card);
    $('card').querySelector('.k').textContent = c[0]; $('card').querySelector('.v').textContent = c[1];
    $('card').querySelector('.in').style.transform = `scale(${s.card ? pop(lt) : 1})`;
  }
  show('wait', !!s.wait);
  if (s.wait) $('wait').querySelector('span').textContent = '待ち 一萬〜九萬（' + s.wait.length + '面）';
  $('gap').classList.toggle('big', !!s.gap);
  show('gaptx', !!s.gap);
  if (s.gap) $('gaptx').textContent = 'トップまで ' + TL.gap.toLocaleString() + '点';
  show('gap', !s.final && !s.score);
  show('fin', !!(s.final || s.score));
  const f = s.final || (TL.scenes.find(x => x.final) || {}).final;
  if (f) {
    $('fin').querySelector('.y').textContent = f[0]; $('fin').querySelector('.r').textContent = f[1]; $('fin').querySelector('.h').textContent = f[2];
    $('fin').style.transform = s.final ? `scale(${lt < .6 ? 1.6 - ease(lt / .6) * .6 : 1})` : 'translateY(-120px) scale(.8)';
    $('fin').style.opacity = s.final ? Math.min(1, lt / .4) : 1;
  }
  show('sc', !!s.score);
  if (s.score) {
    const n = Math.round(64000 * ease(lt / 1.6) / 100) * 100;
    $('sc').querySelector('.p').textContent = '+' + n.toLocaleString();
    const flip = lt >= 1.8;
    $('sc').querySelector('.rk').style.opacity = lt >= 1.6 ? 1 : 0;
    $('sc').querySelector('.b').style.transform = `scale(${flip ? pop(lt - 1.8) : 0})`;
  }
  const note = (TL.scenes.find(x => x.score) || {}).score;
  show('note', !!(s.final || s.score) && !!note);
  if (note) $('note').textContent = note[1];
}
</script></body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
    pg.set_content(HTML.replace("@@W@@", str(W)).replace("@@H@@", str(H)).replace("@@EP@@", str(TL["ep"])).replace("@@TL@@", json.dumps(TL, ensure_ascii=False)))
    pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready")
    ONLY = [int(x) for x in os.environ.get("ONLY", "").split(",") if x]   # 確かめるコマだけ（ffmpeg はしない）
    for f in (ONLY or range(NF)):
        pg.evaluate(f"frame({f / FPS})")
        pg.screenshot(path=os.path.join(OV, f"o{f:04d}.png"), omit_background=True)
    b.close()

if ONLY: sys.exit(0)
# 3Dは 540x960 で描いたので 2倍に広げて、文字（2倍で描いた）を重ねる
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(SRC, "f%04d.png"),
                "-framerate", str(FPS), "-i", os.path.join(OV, "o%04d.png"),
                "-filter_complex", f"[0]scale={W * 2}:{H * 2}:flags=lanczos[b];[b][1]overlay=0:0,format=yuv420p",
                "-r", "30", "-c:v", "libx264", "-crf", "20", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT, NF, "frames")

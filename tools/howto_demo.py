# -*- coding: utf-8 -*-
"""LP「30秒でわかるまじゃすこの使い方」の操作デモ（assets/screens/howto-all.mp4）を、**今のアプリの画面**から作る（2026-12-24〜）。
  python3 tools/howto_demo.py            … 撮る → つなぐ → index.html の data-marks・data-tops・?v= を書き直す
  python3 tools/howto_demo.py --stills   … 場面の終わりの絵だけを、出力先に書く（流れの確かめ用）
**1コマずつ撮る**: アプリの時計を止めて、1/30秒ずつ進めては、2倍の細かさ（780×1584）で撮る。パソコンが重くてもカクつかず、字がくっきりする
（前は画面の録画で、390px の絵を2倍に引きのばしていたので、字がぼやけていた）。
ローカル起動＋Firebaseのスタブ（本番に触れない）。LINEの画面だけは見本（LINEは撮れないので）。アプリの操作の流れや見た目を変えたら、撮り直す。
できる物（assets/screens）: howto-all.mp4（LPが流す1本）・howto-poster.jpg（始めの絵）・howto-step-1〜4.jpg（動画を読めない端末と、SNSの画像が使う）
"""
import base64, functools, http.server, io, json, os, re, subprocess, sys, tempfile, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from record_app_demo import find_chromium, ffmpeg_exe  # noqa: E402
from smoke_test import FIREBASE_STUB  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "b3d")); from safe import SHOT_JS  # noqa: E402  数字の欄の矢印（パソコンのブラウザだけに出る）を消す

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(BASE, "assets", "screens")
PORT, W, H, FPS = 8815, 390, 792, 30      # LPのスマホの枠の中と同じ縦横
NIGHT = "2026-12-26T19:30:00+09:00"      # 画面に出る日付（土曜の夜）
HOLD = .4      # ステップの終わりに止める秒
MAX_KB = 1300      # 送る量の上限（weight_test.py の動画の上限は 1,600KB）。これに収まるまで、少しずつ画質を下げる
# 見せる試合（百点の位まで。4人目は「残り1人を自動入力」）。1試合目は tools/majasco_play_posts.py のクイズと同じ点数なので、変える時は両方
ROUNDS = [["483", "267", "182"], ["312", "356", "204"], ["421", "89", "276"]]

LINE_MOCK = r"""
window.demoLine = {
  open() {
    if (document.getElementById('dl')) return;
    const css = `#dl{position:fixed;inset:0;z-index:9000;background:#fff;font-family:inherit;color:#1F2A28;display:flex;flex-direction:column;animation:dlup .32s cubic-bezier(.2,.8,.2,1) both}
      #dl .h{display:flex;align-items:center;justify-content:space-between;height:52px;padding:0 14px;border-bottom:1px solid #E3E9E8;font-size:16px;font-weight:800}
      #dl .h span{color:#8A9694;font-size:14px;font-weight:700} #dl .h b.on{color:#06C755}
      #dl .q{margin:10px 12px;padding:9px 12px;border-radius:10px;background:#F1F3F3;color:#8A9694;font-size:13px}
      #dl .l{padding:8px 14px 4px;font-size:12px;font-weight:800;color:#8A9694}
      #dl .r{display:flex;align-items:center;gap:12px;padding:9px 14px;font-size:15px;font-weight:700}
      #dl .r i{width:44px;height:44px;border-radius:50%;display:grid;place-items:center;color:#fff;font-style:normal;font-weight:800}
      #dl .r em{margin-left:auto;width:24px;height:24px;border-radius:50%;border:2px solid #C3CECB;display:grid;place-items:center;color:#fff;font-style:normal;font-size:14px}
      #dl .r.on em{background:#06C755;border-color:#06C755}
      #dl .t{flex:1;background:#8CABD8;padding:16px 12px;display:flex;flex-direction:column;align-items:flex-end;gap:10px}
      #dl .m{max-width:80%;padding:10px 13px;border-radius:14px;background:#A8E06C;font-size:15px;line-height:1.55;word-break:break-all}
      #dl .y{align-self:flex-start;display:flex;align-items:flex-start;gap:8px;animation:dlin .28s ease both} #dl .y i{flex:none;width:36px;height:36px;border-radius:50%;display:grid;place-items:center;color:#fff;font-style:normal;font-size:14px;font-weight:800}
      #dl .y small{display:block;margin-bottom:2px;font-size:11.5px;color:#fff} #dl .y .m{max-width:none;background:#fff}
      #dl .y img{display:block;width:84px;height:auto} #dl .y em{display:block;margin-top:4px;padding:1px 8px;border-radius:9px;background:#fff;color:#1F2A28;font-style:normal;font-size:14px;font-weight:800;text-align:center}
      @keyframes dlin{from{opacity:0;transform:translateY(10px) scale(.96)}to{opacity:1;transform:none}} @keyframes dlup{from{transform:translateY(100%)}to{transform:none}}`;
    const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    const d = document.createElement('div'); d.id = 'dl';
    d.innerHTML = `<div class="h"><span>キャンセル</span>送信先を選択<b id="dl-send">送信</b></div><div class="q">検索</div><div class="l">グループ</div>
      <div class="r" id="dl-g"><i style="background:#177083">麻</i>麻雀グループ（4）<em>✓</em></div><div class="r"><i style="background:#8A9694">大</i>大学の友だち（6）<em></em></div>
      <div class="l">友だち</div><div class="r"><i style="background:#C07A22">さ</i>さとし<em></em></div><div class="r"><i style="background:#4261AA">ゆ</i>ゆうた<em></em></div><div class="r"><i style="background:#5FA3A6">け</i>けんじ<em></em></div>`;
    document.body.appendChild(d);
    document.getElementById('dl-g').onclick = e => { e.currentTarget.classList.add('on'); document.getElementById('dl-send').classList.add('on'); };
    document.getElementById('dl-send').onclick = () => { d.innerHTML = '<div class="h" style="justify-content:center">麻雀グループ（4）</div><div class="t"><div class="m">今日のスコアはここから見られます<br>https://majasco.jp/#L7Nv5rXUS</div></div>'; };
  },
  reply(name, color, html) { const y = document.createElement('div'); y.className = 'y'; y.innerHTML = `<i style="background:${color}">${name.slice(0, 1)}</i><div><small>${name}</small>${html}</div>`; document.querySelector('#dl .t').appendChild(y); },
  close() { const d = document.getElementById('dl'); if (d) d.remove(); },
};
"""
# 動きを1コマずつ進める: CSSの動きは、全部止めて、決めた分だけ進める。なめらかなスクロールも、アプリの時計で動かす。押した所には、指の代わりのオレンジの丸
STEP_JS = r"""
(() => {
  const reg = new WeakMap(), orig = window.scrollTo.bind(window); let run = 0;
  window.__adv = ms => { for (const a of document.getAnimations()) { let s = reg.get(a); if (!s) { s = { t: 0 }; reg.set(a, s); a.pause(); } else s.t += ms; let e = Infinity; try { e = a.effect.getComputedTiming().endTime; } catch (x) {} if (s.t >= e) { try { a.finish(); } catch (x) {} } else a.currentTime = s.t; } };
  window.scrollTo = function (a, b) {
    if (typeof a !== 'object') { run++; return orig(a, b); }
    if (a.behavior !== 'smooth') { run++; return orig(a.left || 0, a.top === undefined ? scrollY : a.top); }
    const me = ++run, y0 = scrollY, y1 = Math.max(0, Math.min(document.documentElement.scrollHeight - innerHeight, a.top === undefined ? y0 : a.top)), t0 = performance.now(), D = Math.min(760, 380 + Math.abs(y1 - y0) * .35);
    const f = () => { if (me !== run) return; const k = Math.min(1, (performance.now() - t0) / D), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; orig(0, y0 + (y1 - y0) * e); if (k < 1) requestAnimationFrame(f); }; requestAnimationFrame(f);
  };
  window.__dot = (x, y) => { const d = document.createElement('div'); d.style.cssText = `position:fixed;left:${x - 27}px;top:${y - 27}px;width:54px;height:54px;border-radius:50%;background:rgba(231,86,32,.34);border:3px solid rgba(231,86,32,.85);box-sizing:border-box;pointer-events:none;z-index:2147483647`; document.documentElement.appendChild(d);
    d.animate([{ transform: 'scale(1.7)', opacity: 0, offset: 0 }, { transform: 'scale(1)', opacity: 1, offset: .30 }, { transform: 'scale(.78)', opacity: 1, offset: .42 }, { transform: 'scale(1.5)', opacity: 0, offset: 1 }], { duration: 640, fill: 'both' }); setTimeout(() => d.remove(), 700); };
})();
"""


class Roku:
    """1コマずつ進めて撮る"""
    def __init__(s, page, cdp, ff, stills): s.p, s.c, s.ff, s.stills = page, cdp, ff, stills; s.n = 0; s.ms = 0.0; s.tops = []; s.last = None; s.y = 0
    def clip(s): return dict(x=0, y=s.y, width=W, height=H, scale=2)      # 切り取りは、ページの上端から数える（送った分だけ下げる）
    def koma(s):
        s.ms += 1000 / FPS; d = int(s.ms); s.ms -= d; s.p.clock.run_for(d); s.y = s.p.evaluate("(__adv(%s), scrollY)" % (1000 / FPS)); s.n += 1
        if s.stills: return
        b = base64.b64decode(s.c.send("Page.captureScreenshot", {"format": "png", "optimizeForSpeed": True, "clip": s.clip()})["data"]); s.last = b; im = Image.open(io.BytesIO(b)).convert("RGB"); assert im.size == (W * 2, H * 2), im.size
        q = im.crop((W, 0, W + 200, 2)).resize((1, 1), Image.BOX).getpixel((0, 0)); s.tops.append(q); s.ff.stdin.write(im.tobytes())
    def go(s, sec):
        for _ in range(round(sec * FPS)): s.koma()
    def js(s, code): s.p.evaluate(code); s.p.evaluate("__adv(0)")
    def tap(s, sel, after=.3, mae=.27):
        """sel を押す（丸が出て、mae 秒後に押す）"""
        r = s.p.evaluate("q => { const e = [...document.querySelectorAll(q)].find(x => x.offsetParent || getComputedStyle(x).position === 'fixed'), r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, r.top >= 0 && r.bottom <= innerHeight]; }", sel); assert r[2], ("画面の外", sel, r)
        s.js(f"__dot({r[0]}, {r[1]})"); s.go(mae); s.p.evaluate("q => { const e = [...document.querySelectorAll(q)].find(x => x.offsetParent || getComputedStyle(x).position === 'fixed'); if (e.matches('input')) e.focus(); else e.click(); }", sel); s.p.evaluate("__adv(0)"); s.go(after)
    def utsu(s, sel, val, per=.10, after=.16, mae=.27):
        s.tap(sel, .10 if mae > .2 else .034, mae)
        for ch in val: s.p.keyboard.insert_text(ch); s.p.evaluate("__adv(0)"); s.go(per)
        assert s.p.evaluate("q => document.querySelector(q).value", sel) == val, (sel, val); s.go(after)
    def still(s, name):
        b = base64.b64decode(s.c.send("Page.captureScreenshot", {"format": "png", "clip": s.clip()})["data"]); Image.open(io.BytesIO(b)).convert("RGB").save(name, quality=86, optimize=True, progressive=True)
    @property
    def t(s): return s.n / FPS


def nagare(r, mark):
    """操作の流れ。mark(秒の名前) で切れ目を記録する"""
    p = r.p
    # 1 人数を選ぶ
    r.go(.9); r.tap("#view-home .cta-btn", 1.05); r.tap(".qs-4", .2); p.wait_for_selector("#view-game.active", timeout=8000); r.go(1.0); mark(1)
    # 2 URLを送る: 共有 → コピー → LINEで送る → グループを選んで送信 → 返信が届く
    r.go(.15); r.tap("#view-game .title-edit-btn[onclick*='ShareSheet']", .75); p.wait_for_selector("#share-sheet-url", state="visible", timeout=8000)
    r.tap(".sh-url button", .75); r.tap(".sh-btns .line", .75); p.wait_for_selector("#dl-g", timeout=5000)
    r.tap("#dl-g", .30); r.tap("#dl-send", .65)
    r.js("demoLine.reply('ゆうた', '#4261AA', '<div class=\"m\">ありがとう！見れた</div>')"); r.go(.55)
    r.js("demoLine.reply('さとし', '#C07A22', '<img src=\"/assets/tiles3d/z7.webp\" alt=\"\"><em>了解！</em>')"); r.go(.55)
    r.js("demoLine.reply('けんじ', '#5FA3A6', '<div class=\"m\">点数の入力もできるね</div>')"); r.go(.95); mark(2)
    # 閉じるところは映さない
    ff, r.ff, st, r.stills = r.ff, None, r.stills, True; n = r.n; p.evaluate("demoLine.close()"); p.evaluate("document.querySelector('.sheet-close').click()"); r.go(1.0); r.n = n; r.ff, r.stills = ff, st
    # 3 点数を入れる
    def ireru(v, per, after, a2, mae=.27):
        r.tap(".fab.gnav-plus", .45 if mae > .2 else .30, mae); p.wait_for_selector("#si-0", state="visible", timeout=8000)
        for i, x in enumerate(v): r.utsu(f"#si-{i}", x, per, after, mae)
        p.wait_for_selector("#auto-btn:not([disabled])", timeout=5000); r.go(a2); r.tap("#auto-btn", max(.45, a2 + .15), mae); p.wait_for_selector("#confirm-btn:not([disabled])", timeout=3000); r.tap("#confirm-btn", .3, mae); assert p.evaluate("!document.querySelector('#score-sheet.open, #score-overlay.open')"), "入力のシートが閉じていない"; p.wait_for_selector("#score-main-body .score-card", state="visible", timeout=8000)
    r.go(.55); ireru(ROUNDS[0], .085, .10, .35); r.go(1.15); mark(3)
    # 4 結果を見る: あと2試合は速く → 下のボタンで、成績・推移へ飛んで、順位に戻って終わる
    r.go(.1); ireru(ROUNDS[1], .034, .0, .07, .13); r.go(.45); ireru(ROUNDS[2], .034, .0, .07, .13); r.go(.95)
    r.tap("#game-nav-items button:nth-of-type(3)", 1.3); r.tap("#game-nav-items button:nth-of-type(4)", 1.5); r.tap("#game-nav-items button:nth-of-type(1)", 1.7); mark(4)      # 成績 → 推移 → 順位


def main():
    stills = "--stills" in sys.argv; out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else tempfile.mkdtemp(); os.makedirs(out, exist_ok=True)

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=BASE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    exe = ffmpeg_exe(); raw = os.path.join(out, "howto-raw.mkv"); marks, holds = [0.0], []
    ff = None if stills else subprocess.Popen([exe, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W * 2}x{H * 2}", "-r", str(FPS), "-i", "-", "-c:v", "libx264rgb", "-qp", "0", "-preset", "ultrafast", raw], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        ch = find_chromium(); br = p.chromium.launch(executable_path=ch) if ch else p.chromium.launch(); ctx = br.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="ja-JP", timezone_id="Asia/Tokyo"); ctx.grant_permissions(["clipboard-read", "clipboard-write"])
        ctx.add_init_script(STEP_JS); ctx.add_init_script(LINE_MOCK); ctx.add_init_script(SHOT_JS); pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("https://www.gstatic.com/firebasejs/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=FIREBASE_STUB if "firebase-app-compat" in r.request.url else "/* stub */"))
        pg.route(lambda u: not u.startswith(f"http://127.0.0.1:{PORT}") and not u.startswith("https://www.gstatic.com/firebasejs"), lambda r: r.abort())
        pg.clock.install(time=NIGHT); pg.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=30000); pg.wait_for_timeout(1200); pg.evaluate("document.fonts.ready.then(() => 1)")
        pg.evaluate("() => { window.shareUrlOf = id => 'https://majasco.jp/#' + id; window.shareLine = () => setTimeout(() => demoLine.open(), 260); }"); pg.clock.pause_at("2026-12-26T19:30:30+09:00")
        cdp = ctx.new_cdp_session(pg); r = Roku(pg, cdp, ff, stills)

        def mark(i):
            marks.append(r.t); f = os.path.join(out if stills else SITE, f"howto-step-{i}.jpg"); r.still(f); print("ステップ", i, "まで", round(r.t, 2), "秒", flush=True)
            if i < 4 and not stills:      # 終わりの絵で止める
                im = Image.open(io.BytesIO(r.last)).convert("RGB").tobytes(); [ff.stdin.write(im) for _ in range(round(HOLD * FPS))]; r.tops += [r.tops[-1]] * round(HOLD * FPS); r.n += round(HOLD * FPS); marks[-1] = r.t
        if not stills: r.still(os.path.join(SITE, "howto-poster.jpg"))
        nagare(r, mark); br.close()
    srv.shutdown(); assert not errs, errs
    if stills: return
    ff.stdin.close(); assert ff.wait() == 0; mp4 = os.path.join(SITE, "howto-all.mp4")
    for crf in range(24, 32):      # レベルを決めないと、iPhoneが読めないことがある
        subprocess.run([exe, "-y", "-loglevel", "error", "-i", raw, "-an", "-r", str(FPS), "-fps_mode", "cfr", "-c:v", "libx264", "-profile:v", "high", "-level", "4.0", "-preset", "veryslow", "-tune", "animation", "-crf", str(crf), "-pix_fmt", "yuv420p", "-g", "150", "-movflags", "+faststart", mp4], check=True); kb = os.path.getsize(mp4) // 1024; print("画質", crf, kb, "KB", flush=True)
        if kb <= MAX_KB: break
    if "--out" not in sys.argv: os.remove(raw)
    # スマホの枠の上の帯の色: 画面のいちばん上の色に合わせて変える（秒:色）
    T, near = [], lambda a, b: max(abs(x - y) for x, y in zip(a, b)) <= 6
    for i, c in enumerate(r.tops):      # 0.3秒より短い色（送っている途中に通りすぎる字や線）は入れない
        if (not T or not near(c, T[-1][1])) and all(near(c, q) for q in r.tops[i:i + round(.3 * FPS)]): T.append((i / FPS, c))
    tops = ",".join(f"{t:.2f}:{a:02x}{b:02x}{c:02x}" for t, (a, b, c) in T); mk = ",".join(f"{m:g}" for m in (round(m, 2) for m in marks)); idx = os.path.join(BASE, "index.html"); s = open(idx, encoding="utf-8", newline="").read()
    s, n1 = re.subn(r'data-marks="[\d.,]*"( data-tops="[^"]*")?', f'data-marks="{mk}" data-tops="{tops}"', s); s, n2 = re.subn(r"howto-all\.mp4\?v=(\d+)", lambda m: f"howto-all.mp4?v={int(m.group(1)) + 1}", s); assert (n1, n2) == (1, 1), (n1, n2); open(idx, "w", encoding="utf-8", newline="").write(s)
    print("howto-all.mp4", os.path.getsize(mp4) // 1024, "KB・", round(marks[-1], 1), "秒・切れ目", mk, "・帯の色", len(T))


if __name__ == "__main__":
    main()

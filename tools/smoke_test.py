# -*- coding: utf-8 -*-
# デプロイ前スモークテスト: アプリの「主要動線」が壊れていないかを実ブラウザで検証する。
# GitHub Actions（firebase-hosting-merge.yml）がmainへのpushごとに実行し、
# 失敗したらデプロイを中止する。ローカルでも実行可能。
#
# 検証する動線（2026-07-18の「共有URLで開くとLPしか出ない」障害の再発防止が起点）:
#   1. LPが表示される
#   2. LPの「はじめる」→ 人数の2択モーダル →「先に決める」→ セットアップ画面 → グループ作成 →
#      URL共有画面が出て、URLに#セッションIDが含まれる
#   3. 共有URLを開き直す（受け取った人のシミュレーション）→ 試合画面が自動で開く
#   4. 点数入力（自動入力ボタン含む）→ 総合順位にスコアが表示される
#   5. スコア推移グラフのカードが存在する
#   6. クイックスタート: LPの「はじめる」→ 四麻を選ぶ → セットアップも共有画面も挟まず試合画面へ直行し、
#      仮のメンバー名（A・B・C・D）が入っている（2026-08-26のクイックスタート導入で追加）
#
# Firebaseは最小スタブに差し替え（本番に触れない）。ページ再読み込み後も
# データが残るよう、スタブの保存先はlocalStorage。
# 実行: python3 tools/smoke_test.py
#   （ローカルは PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers を付与。CIは不要）
import functools
import glob
import http.server
import os
import sys
import threading

from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8794

# localStorageに永続化するFirebaseスタブ（リロードしても同じデータが見える）
FIREBASE_STUB = """
(() => {
  const KEY = '__smoke_db';
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || { sessions: {} }; } catch (e) { return { sessions: {} }; } };
  const STORE = load();
  const save = () => localStorage.setItem(KEY, JSON.stringify(STORE));
  const listeners = [];
  const get = p => { let c = STORE; for (const k of p.split('/').filter(Boolean)) { if (c == null) return null; c = c[k]; } return c === undefined ? null : c; };
  const snap = p => ({ val: () => get(p), exists: () => get(p) != null });
  const fire = () => listeners.forEach(l => l.cb(snap(l.path)));
  const setPath = (p, v) => {
    const ks = p.split('/').filter(Boolean); let c = STORE;
    ks.slice(0, -1).forEach(k => { if (c[k] == null) c[k] = {}; c = c[k]; });
    if (v === null) delete c[ks[ks.length - 1]]; else c[ks[ks.length - 1]] = v;
    save(); fire();
  };
  const ref = (p = '') => ({ // 引数なし＝ルート（db.ref().update で複数の場所をまとめて書く）
    once: () => Promise.resolve(snap(p)),
    on: (ev, cb) => { listeners.push({ path: p, cb }); setTimeout(() => cb(snap(p)), 0); return cb; },
    off: (ev, cb) => { const i = listeners.findIndex(l => l.cb === cb); if (i >= 0) listeners.splice(i, 1); },
    set: v => { setPath(p, v); return Promise.resolve(); },
    update: o => { Object.keys(o).forEach(k => setPath(p + '/' + k, o[k])); return Promise.resolve(); },
    remove: () => { setPath(p, null); return Promise.resolve(); },
    push: v => { const key = 'L' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7); setPath(p + '/' + key, v); return Promise.resolve({ key }); },
    transaction: (fn, onComplete) => {
      const cur = get(p);
      const nv = fn(cur === null ? null : JSON.parse(JSON.stringify(cur)));
      const committed = nv !== undefined;
      if (committed) setPath(p, nv);
      if (onComplete) setTimeout(() => onComplete(null, committed, snap(p)), 0);
      return Promise.resolve({ committed, snapshot: snap(p) });
    },
  });
  STORE['.info'] = { connected: true }; // 送信キューが見る接続状態
  window.firebase = { initializeApp: () => {}, database: () => ({ ref, goOffline: () => {}, goOnline: () => {} }) };
})();
"""


def find_chromium():
    for pat in ["/opt/pw-browsers/chromium-*/chrome-linux/chrome",
                "/opt/pw-browsers/chromium-*/chrome-linux/headless_shell"]:
        for h in sorted(glob.glob(pat)):
            if os.path.isfile(h) and os.access(h, os.X_OK):
                return h
    return None  # CIではPlaywright標準のChromiumを使う


# 失敗したときの手がかり（2026-11-05）。たまに起きる失敗の場所がわからなかったので、止まった操作・画面の状態・スクリーンショットを残す。
# 手元は tools/smoke-fail/ に保存。CIはこのフォルダを成果物として上げる
FAIL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smoke-fail")
STATE = {"done": "（まだ何も通っていない）"}


def ok(msg):
    print(msg)
    STATE["done"] = msg


def report(page, action, target):
    out = sys.stderr
    print("---- スモークテストの失敗の記録 ----", file=out)
    print(f"最後に通った項目: {STATE['done']}", file=out)
    print(f"止まった操作: {action} {target}", file=out)
    try:
        info = page.evaluate("""(sel) => {
          const open = [...document.querySelectorAll('.open')].map(e => e.id || e.className);
          const view = [...document.querySelectorAll('.view.active')].map(e => e.id);
          let t = null;
          try {
            const e = document.querySelector(sel);
            if (e) {
              const r = e.getBoundingClientRect(), c = getComputedStyle(e);
              const top = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
              t = { rect: [r.left, r.top, r.width, r.height].map(Math.round), display: c.display, visibility: c.visibility, opacity: c.opacity,
                    disabled: !!e.disabled, top: top ? (top.id || top.className || top.tagName) : null };
            } else t = '見つからない';
          } catch (err) { t = '調べられない'; }
          return { url: location.href, view, open, target: t, scrollY: Math.round(scrollY), size: [innerWidth, innerHeight] };
        }""", str(target))
        for k, v in info.items():
            print(f"{k}: {v}", file=out)
        print(f"コンソールのエラー: {page.smoke_console[-5:]}", file=out)
    except Exception as e:
        print(f"画面の状態を読めなかった: {str(e).splitlines()[0]}", file=out)
    try:
        os.makedirs(FAIL_DIR, exist_ok=True)
        path = os.path.join(FAIL_DIR, "fail.png")
        page.screenshot(path=path, timeout=5000)
        print(f"スクリーンショット: {path}", file=out)
    except Exception as e:
        print(f"スクリーンショットを撮れなかった: {str(e).splitlines()[0]}", file=out)
    print("----", file=out)


def watch(page):
    """ページの操作を包んで、失敗した瞬間に report を残す（ブラウザが閉じる前に撮るため）"""
    page.smoke_console = []
    page.on("console", lambda m: page.smoke_console.append(m.text[:160]) if m.type == "error" else None)
    for name in ("click", "fill", "goto", "wait_for_selector", "wait_for_function"):
        def call(*a, _o=getattr(page, name), _n=name, **k):
            try:
                return _o(*a, **k)
            except Exception:
                report(page, _n, a[0] if a else "")
                raise
        setattr(page, name, call)
    return page


def active_view(page):
    return page.evaluate(
        "[...document.querySelectorAll('.view')].filter(v => v.classList.contains('active')).map(v => v.id)")


def main():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=BASE)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    with sync_playwright() as p:
        exe = find_chromium()
        browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page_errors = []

        def route_firebase(route):
            body = FIREBASE_STUB if "firebase-app-compat" in route.request.url else "/* stub */"
            route.fulfill(status=200, content_type="application/javascript", body=body)

        # ルーティングはコンテキストに設定（後で開く「受け取り側」のページにも効く）
        ctx.route("https://www.gstatic.com/firebasejs/**", route_firebase)
        ctx.route(lambda url: not url.startswith(f"http://127.0.0.1:{PORT}")
                  and not url.startswith("https://www.gstatic.com/firebasejs"),
                  lambda route: route.abort())
        page = watch(ctx.new_page())
        page.on("pageerror", lambda e: page_errors.append(str(e)))

        # ---- 1. LP表示 ----
        page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=30000)
        page.wait_for_timeout(400)
        assert active_view(page) == ["view-home"], f"LPが表示されない: {active_view(page)}"
        ok("OK 1/7: LP表示")

        # ---- 2. グループ作成 → 共有URLに#IDがあること ----
        page.click("#view-home .cta-btn")
        # 「はじめる」の行き先は人数の2択モーダル。詳細設定はそこからのリンクで開く
        page.wait_for_selector("#quick-start.open", state="visible", timeout=10000)
        page.click("#quick-start .qs-detail")
        page.wait_for_selector("#s-name", state="visible", timeout=10000)
        page.fill("#s-name", "スモークテスト")
        for name in ["太郎", "次郎", "三郎", "四郎"]:
            page.fill("#member-input", name)
            page.click("#member-add-btn")
        page.click("#setup-submit")
        page.wait_for_selector(".go-game-btn", state="visible", timeout=15000)
        share_url = page.evaluate("document.getElementById('share-url').value")
        assert "#" in share_url, f"共有URLに#がない: {share_url}"
        sid = share_url.split("#")[1]
        assert len(sid) == 10, f"セッションIDが10文字でない: {sid}"
        ok(f"OK 2/7: グループ作成・共有URL発行（#{sid}）")

        # ---- 3. 共有URLを別タブで開く（受け取り側のシミュレーション）→ 試合画面が自動で開く ----
        # 同一URLへのgotoはハッシュ移動扱いで再読み込みされないため、必ず新しいページで開くこと
        page = watch(ctx.new_page())
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        # 共有URLそのもので開く（LINEで押すとLINEの中の画面でそのまま開く形。外のブラウザに出すのは仲間ページの招待リンクだけ）
        assert "openExternalBrowser" not in share_url, f"共有URLに openExternalBrowser が残っている: {share_url}"
        page.goto(share_url, wait_until="load", timeout=30000)
        page.wait_for_function(
            "() => { const v = document.querySelector('#view-game');"
            " const b = document.querySelector('#score-main-body');"
            " return v && v.classList.contains('active') && b && b.innerText.includes('太郎'); }",
            timeout=15000)
        ok("OK 3/7: 共有URLからの自動参加（試合画面表示）")

        # ---- 4. 点数入力（3人分＋残り1人自動入力）→ スコア表示 ----
        page.click(".fab")
        page.wait_for_selector("#si-0", state="visible", timeout=10000)
        try:  # 開いて少しあとに、最初の欄へカーソルが移る。その前に打つと、混んでいる時に、2人目の数字が1人目の欄に入る（2026-12-27）
            page.wait_for_function("document.activeElement && /^si-/.test(document.activeElement.id)", timeout=3000)
        except Exception:
            pass
        for i, val in enumerate(["483", "267", "182"]):
            page.fill(f"#si-{i}", val)
        page.click("#auto-btn")
        page.click("#confirm-btn")
        page.wait_for_function(
            "() => { const c = document.querySelector('#score-main-body .score-card');"
            " return c && c.innerText.includes('太郎') && c.innerText.includes('+'); }",
            timeout=10000)
        ok("OK 4/7: 点数入力→総合順位にスコア表示")

        # ---- 5. グラフカードの存在 ----
        assert page.evaluate("!!document.querySelector('#chart-card')"), "スコア推移カードがない"
        ok("OK 5/7: スコア推移カードあり")

        # ---- 6. クイックスタート（LP → 人数を選ぶ → 試合画面へ直行） ----
        # セットアップ画面も共有画面も挟まないこと・仮名が入っていることまで確認する
        page = watch(ctx.new_page())
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=30000)
        page.wait_for_timeout(400)
        page.click("#view-home .cta-btn")
        page.wait_for_selector("#quick-start.open", state="visible", timeout=10000)
        page.click("#quick-start .qs-4")
        page.wait_for_function(
            "() => { const v = document.querySelector('#view-game');"
            " const b = document.querySelector('#score-main-body');"
            " return v && v.classList.contains('active') && b && b.innerText.includes('A'); }",
            timeout=15000)
        assert active_view(page) == ["view-game"], f"試合画面へ直行しない: {active_view(page)}"
        names = page.evaluate("activeGame.settings.playerNames")
        assert names == ["A", "B", "C", "D"], f"仮のメンバー名が入っていない: {names}"
        assert page.evaluate("activeGame.settings.numPlayers") == 4, "四麻で作られていない"
        assert "#" in page.evaluate("location.href"), "URLに#セッションIDが無い"
        ok("OK 6/7: クイックスタート（人数選択→試合画面へ直行）")

        # ---- 7. 三麻の初期値（35,000点持ち／35,000点返し＝オカなし／ウマ10-0-10） ----
        # 記事・画像もこの数字にそろえてあるので、変わったら両方直す必要がある
        page = watch(ctx.new_page())
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=30000)
        page.wait_for_timeout(400)
        page.click("#view-home .cta-btn")
        page.wait_for_selector("#quick-start.open", state="visible", timeout=10000)
        page.click("#quick-start .qs-3")
        page.wait_for_function(
            "() => { const v = document.querySelector('#view-game');"
            " const b = document.querySelector('#score-main-body');"
            " return v && v.classList.contains('active') && b && b.innerText.includes('A'); }",
            timeout=15000)
        st = page.evaluate("activeGame.settings")
        assert st["numPlayers"] == 3, f"三麻で作られていない: {st['numPlayers']}"
        assert st["startPoints"] == 35000, f"持ち点が35,000でない: {st['startPoints']}"
        assert st["returnPoints"] == 35000, f"返し点が35,000でない: {st['returnPoints']}"
        assert st["uma"] == [10, 0, -10], f"ウマが10-0-10でない: {st['uma']}"
        ok("OK 7/7: 三麻の初期値（35,000/35,000・オカなし・ウマ10-0-10）")

        assert not page_errors, f"ページ内JSエラー: {page_errors}"
        browser.close()
    server.shutdown()
    print("SMOKE TEST: ALL PASS")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"SMOKE TEST FAILED: {e}", file=sys.stderr)
        sys.exit(1)

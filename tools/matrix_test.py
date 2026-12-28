# -*- coding: utf-8 -*-
"""総当たり表の「当たることがない組」の確かめ（python3 tools/matrix_test.py・数秒）。スタブ＝本番DBに書かない。
チーム戦で同じチームの2人は「—」、まだ当たっていないだけの組は 0（回数）・「・」（勝ち-負け）。画面と画像・ゲームと仲間ページ"""
import functools, http.server, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
JS = r"""() => {
const R = [], ok = (n, c, i) => R.push([c ? 'PASS' : 'FAIL', n, i === undefined ? '' : JSON.stringify(i)]);
const mk = (id, team, rounds) => {
  const n = team ? 10 : 4, s = {playerNames: [...'ABCDEFGHIJ'].slice(0, n), numPlayers: 4, startPoints: 25000, returnPoints: 30000, uma: [30,10,-10,-30], rate: 0, chipRate: 1};
  if (team) { s.teamMode = true; s.teams = [0,1,2,3].map(i => ({name: 'T' + i, members: [i, i + 4]})); s.teams[0].members.push(8); s.teams[1].members.push(9); }
  return {id, name: id, settings: s, createdAt: '2026-12-01T00:00:00Z', rounds: rounds.map(m => ({points: [45000,30000,15000,10000], members: m, scores: calcScores([45000,30000,15000,10000], s), date: '2026-12-01T00:00:00Z'}))};
};
const grid = h => { const d = document.createElement('div'); d.innerHTML = h; return [...d.querySelectorAll('tbody tr')].map(r => [...r.children].slice(1).map(c => c.textContent.trim())); };
// A・E・I と B・F・J が同じチーム。A〜H は出場、I・J は出ていない
const g = mk('T', true, [[0,1,2,3],[4,5,6,7],[0,5,2,7]]);
const saved = mxMode;
for (const mode of ['cnt', 'rec']) {
  mxMode = mode; const none = mode === 'cnt' ? '0' : '・';
  for (const [nm, html] of [['画面', h2hMatrixHtml(g)], ['画像', mxTableHtml([0,1,2,3,4,5,6,7], i => g.settings.playerNames[i], ((acc) => (a, b) => acc[a] && acc[a][b])(h2hAdd({}, g, m => m)), null, null, true, null, false, (a, b) => sameTeam(g.settings, a, b))]]) {
    const ks = memberDisplayOrder(g.settings).filter(i => i < 8), ord = nm === '画面' ? ks : [0,1,2,3,4,5,6,7], t = grid(html), at = (a, b) => t[ord.indexOf(a)][ord.indexOf(b)];
    ok(`${mode} ${nm}: 同じチーム（A-E・E-A・D-H）は「—」`, at(0,4) === '—' && at(4,0) === '—' && at(3,7) === '—', [at(0,4), at(4,0), at(3,7)]);
    ok(`${mode} ${nm}: 別のチームでまだ当たっていない組（A-G）は「${none}」`, at(0,6) === none, at(0,6));
    ok(`${mode} ${nm}: 当たった組（A-C）は数`, at(0,2) === (mode === 'cnt' ? '2' : '2-0'), at(0,2));
  }
  const solo = mk('S', false, [[0,1,2,3]]); solo.settings.playerNames.push('E'); solo.rounds.push({...solo.rounds[0], members: [0,1,2,4]});
  const u = grid(h2hMatrixHtml(solo));
  ok(`${mode} 個人戦: 当たっていない組（D-E）は「${none}」`, u[3][4] === none, u[3][4]);
}
// 仲間ページ: チーム戦だけなら「—」。個人戦でもいっしょなら、当たり得るので「—」にしない
const roster = {}, seats = {}; [...'ABCDEFGH'].forEach((c, i) => { roster['m' + i] = {name: c}; seats[i] = {mid: 'm' + i}; });
const c = {name: 'x', roster, games: {T: {seats}}};
const one = circleStats(c, {T: g}, '4', null, 0);
ok('仲間ページ: チーム戦だけの同じチームは当たらない組', one.mateOnly('m0', 'm4') && one.mateOnly('m4', 'm0'));
ok('仲間ページ: 別のチームは当たり得る組', !one.mateOnly('m0', 'm6'));
ok('仲間ページ: いっしょのゲームが無い組は当たり得る組', !one.mateOnly('m0', 'zz'));
const s2 = mk('S', false, [[0,1,2,3]]); s2.settings.playerNames.push('E');
const two = circleStats({...c, games: {...c.games, S: {seats}}}, {T: g, S: s2}, '4', null, 0);
ok('仲間ページ: 個人戦でもいっしょの2人は当たり得る組', !two.mateOnly('m0', 'm4'));
mxMode = saved; return R; }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html"); pg.wait_for_function("typeof h2hMatrixHtml === 'function' && typeof normalizedTeams === 'function'")
    res = pg.evaluate(JS); b.close()
bad = [r for r in res if r[0] == "FAIL"]
for r in res: print(*r)
print("ALL PASS" if not bad else f"FAIL {len(bad)}件"); sys.exit(1 if bad else 0)

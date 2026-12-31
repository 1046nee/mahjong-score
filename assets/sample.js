/* サンプル（/sample/game＝個人戦・/sample/team＝チーム戦・/sample/me＝ログインしたあとのマイページ）。アプリそのものを、架空のデータで動かす。
   端末の保存（localStorage・IndexedDB）もデータベース（Firebase）も、このページの中だけの置き場に差し替えるので、何を入れても残らない・本番には届かない。
   index.html が Firebase を読んだ直後（アプリ本体の前）に、/sample のときだけ読む。設計は docs/app-spec.md「サンプル」 */
(function () {
  const mem = () => { const m = new Map(); return { getItem: k => m.has(String(k)) ? m.get(String(k)) : null, setItem: (k, v) => { m.set(String(k), String(v)); }, removeItem: k => { m.delete(String(k)); }, clear: () => m.clear(), key: i => [...m.keys()][i] ?? null, get length() { return m.size; } }; };
  const LS = mem(), SS = mem(), getLS = LS.getItem;
  LS.getItem = k => k === 'mahjong-collect-seen' && typeof collectAllIds === 'function' ? JSON.stringify(collectAllIds()) : getLS(k); // 開いたとたんに「新しい牌がそろいました」を出さない（全部見たことにする）
  try { Object.defineProperty(window, 'localStorage', { value: LS, configurable: true }); Object.defineProperty(window, 'sessionStorage', { value: SS, configurable: true }); Object.defineProperty(window, 'indexedDB', { value: null, configurable: true }); } catch (e) { /* 下で確かめる */ }
  if (window.localStorage !== LS || window.sessionStorage !== SS || window.indexedDB) { location.replace('/'); throw new Error('sample: storage'); } // 差し替えられないブラウザでは動かさない（本物の記録を守る）

  // ---- 架空のデータ（いつ開いても同じ試合。日付だけ、開いた日から数える） ----
  let sd = 20261230; const rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647;
  const DAY = 864e5, now = Date.now(), ME = 'あなた', NM = [ME, 'たくみ', 'みさき', 'ゆうき', 'けんじ', 'あやか', 'しょう', 'りな'];
  const SK = [.16, .02, .10, -.06, .04, -.10, .08, -.04], UID = 'sampleUser0001', CID = 'SampLeKaKa', LID = 'SampLeMyRecrd2', at = ms => new Date(ms).toISOString(), sess = {};
  function game(id, name, daysAgo, who, N, x = {}) {
    const np = x.np || 4, start = np === 3 ? 35000 : 25000, ret = np === 3 ? 40000 : 30000, uma = np === 3 ? [20, 0, -20] : [20, 10, -10, -20], t0 = now - daysAgo * DAY - 5 * 36e5, cnt = who.map(() => 0);
    const settings = { playerNames: who.map(i => NM[i]), numPlayers: np, startPoints: start, returnPoints: ret, uma, rate: 0, chipRate: 1, bonusEnabled: false, startChips: 20, yakitori: false, chombo: false };
    if (x.teams) { settings.teamMode = true; settings.teams = x.teams; }
    const teamOf = m => x.teams ? x.teams.findIndex(t => t.members.includes(m)) : m, rounds = [];
    for (let r = 0; r < N; r++) {
      const seat = []; [...who.keys()].map(i => [cnt[i] + rnd() * .8, i]).sort((a, b) => a[0] - b[0]).forEach(([, i]) => { if (seat.length < np && !seat.some(m => teamOf(m) === teamOf(i))) seat.push(i); }); seat.sort((a, b) => a - b); seat.forEach(i => cnt[i]++);
      const w = seat.map(i => rnd() + SK[who[i]]), ord = [...seat.keys()].sort((a, b) => w[b] - w[a]), pt = Array(np), top = np === 3 ? 48000 : 38000, p1 = top + Math.round(rnd() * 170) * 100, rest = start * np - p1, last = Math.round((rnd() * 145 - 25) * (np === 3 ? 1.3 : 1)) * 100;
      if (np === 3) { pt[ord[0]] = p1; pt[ord[2]] = Math.min(last, Math.floor(rest / 200) * 100 - 700); pt[ord[1]] = rest - pt[ord[2]]; }
      else { const mid = rest - last, d = 700 + Math.round(rnd() * 60) * 100, p3 = Math.round((mid - d) / 200) * 100; pt[ord[0]] = p1; pt[ord[1]] = mid - p3; pt[ord[2]] = p3; pt[ord[3]] = last; }
      const scores = Array(np); [...pt.keys()].sort((a, b) => pt[b] - pt[a]).forEach((k, j) => { scores[k] = Math.round(((pt[k] - ret) / 1000 + uma[j] + (j ? 0 : (ret - start) * np / 1000)) * 10) / 10; });
      rounds.push({ id: id + 'r' + r, at: at(t0 + r * 40 * 6e4), points: pt, members: seat, scores });
    }
    sess[id] = { id, name, createdAt: at(t0), settings, rounds, lockAt: daysAgo > 1 ? now - (daysAgo - 1) * DAY : now + DAY };
  }
  const T = (...a) => a.map(([name, members]) => ({ name, members }));
  game('SampLeGm22', '金曜の麻雀', 0, [0, 1, 2, 3, 4], 7);
  // チーム戦は、同じ4チームで季節ごとに開いている形（名前の季節は、開いた日から数えた日付に合わせる）
  const TEAMS = () => T(['ツモ軍団', [0, 5]], ['副露キャンセル界隈', [1, 6]], ['ニナキ', [2, 7]], ['萬ジャロ', [3, 4]]), jin = d => 'チーム戦 ' + '冬春夏秋'[Math.floor((new Date(now - d * DAY).getMonth() + 1) % 12 / 3)] + 'の陣';
  const teamGame = (id, d, N) => game(id, jin(d), d, [0, 1, 2, 3, 4, 5, 6, 7], N, { teams: TEAMS() });
  teamGame('SampLeGm23', 1, 12);
  [[27, [0, 1, 2, 3], 6, '金曜の麻雀'], [41, [0, 1, 4], 8, '三麻の日', 3], [62, [0, 2, 3, 5, 6], 8, '定例会'], [90, [0, 1, 2, 4], 5, '金曜の麻雀'], [118, [0, 1, 3, 6, 7], 7, '定例会'], [149, [0, 2, 5, 7], 6, '合宿の夜'], [178, [0, 1, 3], 9, '三麻の日', 3], [205, [0, 1, 2, 3, 4], 7, '定例会'], [238, [0, 4, 5, 6], 5, '金曜の麻雀'], [270, [0, 1, 2, 7], 6, '定例会'], [301, [0, 2, 3, 6], 5, '金曜の麻雀']].forEach((a, i) => game('SampLeGm' + 'ABCDEFGHJKL'[i] + '2', a[3], a[0], a[1], a[2], { np: a[4] }));

  // 昔の3年分（約1年前から4年前まで。35日おきくらいに1ゲーム）。年ごとの成績・推移のグラフが、長く続けた形で見える
  const PLAN = [['金曜の麻雀', [0, 1, 2, 3], 5], ['定例会', [0, 1, 3, 4, 5], 7], ['金曜の麻雀', [0, 2, 4, 6], 5], ['三麻の日', [0, 1, 4], 7, 3], ['定例会', [0, 1, 2, 5, 7], 7], ['合宿の夜', [0, 2, 3, 6], 8], ['金曜の麻雀', [0, 3, 5, 7], 5], ['三麻の日', [0, 2, 6], 8, 3]], AB = 'ABCDEFGHJKLMNPQRSTUVWXYZ', NOW_SK = SK[0];
  for (let i = 0; i < 32; i++) { const d = 336 + i * 35 + (i * 11) % 9, [n, who, N, np] = PLAN[i % 8]; SK[0] = d > 1100 ? -.12 : d > 730 ? .02 : .13; game('SampLeP' + AB[i % 24] + AB[(i * 7) % 24] + (2 + (i / 24 | 0)), n, d, who, N, { np }); } // 自分は、はじめは負けこし → だんだん勝つ
  for (let i = 1; i <= 15; i++) { const d = i * 91 + (i * 5) % 7; SK[0] = d > 1100 ? -.12 : d > 730 ? .02 : .13; teamGame('SampLeTm' + AB[i] + '2', d, 8 + i % 3 * 2); } // 昔のチーム戦（年に4回・約4年分）
  SK[0] = NOW_SK;

  // ---- データベース（このページの中だけ） ----
  const ids = Object.keys(sess), when = at(now - 1460 * DAY), roster = {}, games = {}, groups = {}, idx = n => NM.indexOf(n);
  NM.forEach((name, i) => { roster['SampLeMem' + (i + 2)] = { name, at: when, ...(i ? {} : { uid: UID }) }; });
  ids.forEach(id => { const g = sess[id], seats = {}; g.settings.playerNames.forEach((n, m) => { seats[m] = { mid: 'SampLeMem' + (idx(n) + 2), by: UID, byName: ME, at: g.createdAt }; }); games[id] = { at: g.createdAt, name: g.name, addedBy: UID, addedByName: ME, addedAt: g.createdAt, lockAt: g.lockAt, seats }; groups[id] = { at: g.createdAt, name: g.name, role: 'play', me: 0 }; });
  const STORE = { '.info': { connected: true }, sessions: sess, circles: { [CID]: { id: CID, owner: UID, createdAt: when, name: '金曜麻雀の会', roster, games } }, circleMembers: { [CID]: { [UID]: { role: 'owner', name: ME, mid: 'SampLeMem2', at: when } } }, circleSecrets: { [CID]: { code: 'SAMPLE22' } }, users: { [UID]: { listId: LID, createdAt: when, myName: ME, circles: { [CID]: { name: '金曜麻雀の会', at: when } } } }, mylists: { [LID]: { id: LID, owner: UID, createdAt: when, groups } } };
  const cp = v => v == null ? null : JSON.parse(JSON.stringify(v)), cut = p => String(p).split('/').filter(Boolean), get = p => { let c = STORE; for (const k of cut(p)) { if (c == null) return null; c = c[k]; } return cp(c); };
  const L = [], snap = p => { const v = get(p); return { key: cut(p).pop() || null, val: () => v, exists: () => v != null }; };
  const put = (p, v) => { const ks = cut(p); let c = STORE; ks.slice(0, -1).forEach(k => { if (c[k] == null || typeof c[k] !== 'object') c[k] = {}; c = c[k]; }); if (v == null) delete c[ks[ks.length - 1]]; else c[ks[ks.length - 1]] = cp(v); };
  const fire = () => L.slice().forEach(l => setTimeout(() => { if (L.includes(l)) l.cb(snap(l.p)); }, 0)), ok = v => { fire(); return Promise.resolve(v); };
  const ref = (p = '') => ({ once: () => Promise.resolve(snap(p)), on: (e, cb) => { const l = { p, cb }; L.push(l); setTimeout(() => cb(snap(p)), 0); return cb; }, off: (e, cb) => { for (let i = L.length - 1; i >= 0; i--) if (L[i].p === p && (!cb || L[i].cb === cb)) L.splice(i, 1); },
    set: v => { put(p, v); return ok(); }, update: o => { Object.keys(o).forEach(k => put(p + '/' + k, o[k])); return ok(); }, remove: () => { put(p, null); return ok(); }, push: v => { const key = 'S' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7); put(p + '/' + key, v); return ok({ key }); },
    transaction: (fn, done) => { const nv = fn(get(p)), committed = nv !== undefined; if (committed) { put(p, nv); fire(); } const s = snap(p); if (done) setTimeout(() => done(null, committed, s), 0); return Promise.resolve({ committed, snapshot: s }); } });
  const user = { uid: UID, displayName: ME }, AUTH = { onAuthStateChanged: cb => { setTimeout(() => cb(user), 0); return () => {}; }, getRedirectResult: () => Promise.resolve(null), setPersistence: () => Promise.resolve(), signInWithRedirect: () => Promise.resolve(), signOut: () => { location.href = '/'; return new Promise(() => {}); } }, auth = () => AUTH;
  auth.GoogleAuthProvider = function () { this.setCustomParameters = () => {}; }; auth.Auth = { Persistence: { LOCAL: 'local' } };
  window.firebase = { initializeApp: () => {}, database: () => ({ ref, goOffline: () => {}, goOnline: () => {} }), auth };
  LS.setItem('mahjong-v3', JSON.stringify({ players: [], games: ids.map(id => sess[id]) })); LS.setItem('mahjong-mylist-id', LID); LS.setItem('mahjong-tags-v1', JSON.stringify(Object.fromEntries(ids.map(id => [id, { role: 'play', me: 0 }])))); LS.setItem('mahjong-my-name', ME); LS.setItem('mahjong-mp-period', 'all'); // はじめは全部の年を見せる

  // ---- 開く画面と、上の案内 ----
  const TABS = [['game', 'ゲーム画面', '#SampLeGm22', '個人戦'], ['team', 'ゲーム画面', '#SampLeGm23', 'チーム戦'], ['me', 'マイページ', '#mypage', 'ログイン後']], CIRCLE = ['circle', '', '#c=' + CID], q = /^\/sample\/(\w+)/.exec(location.pathname) || /[?&]sample=(\w+)/.exec(location.search), tab = [...TABS, CIRCLE].find(t => t[0] === (q && q[1])) || TABS[0]; // circle＝前に出した仲間ページの住所（タブには出さない）
  if (location.hash !== tab[2]) history.replaceState(null, '', location.pathname + location.search + tab[2]);
  window.MJ_SAMPLE = tab[0];
  document.addEventListener('DOMContentLoaded', () => {
    const st = document.createElement('style'); st.textContent = `.smp{box-sizing:border-box;padding:10px 12px;background:#FFF6DF;color:#5B4300;border-bottom:1px solid #EBD9A6}.smp-in{max-width:960px;margin:0 auto;display:grid;gap:8px}.smp p{margin:0;font-size:13px;font-weight:700;line-height:1.5;text-align:center}.smp .seg{margin:0;background:#EFE1B8}.smp .seg a{flex:1;display:grid;place-content:center;height:44px;border-radius:8px;color:#5B4300;font-size:14px;font-weight:700;line-height:1.25;text-align:center;text-decoration:none}.smp .seg small{display:block;font-size:11px;font-weight:700}.smp .seg a.on{background:#fff;color:#177083;font-weight:800;box-shadow:0 1px 3px rgba(0,0,0,.14)}.smp .smp-go{justify-self:center;display:inline-flex;align-items:center;min-height:36px;color:#177083;font-size:14px;font-weight:800;text-underline-offset:3px}`; st.textContent += '@media (prefers-reduced-motion:no-preference){.view.smp-fade{animation:smpFade .2s ease-out}}@keyframes smpFade{from{opacity:.25}}'; document.head.appendChild(st);
    const real = /^\/sample/.test(location.pathname), url = k => real ? '/sample/' + k : location.pathname + '?sample=' + k, el = document.createElement('div'); el.className = 'smp';
    el.innerHTML = `<div class="smp-in"><p>サンプルです。点数の入力も、自由に試せます<br>（どこにも保存されません）</p><nav class="seg" aria-label="サンプルの切り替え">${TABS.map(t => `<a href="${url(t[0])}" data-k="${t[0]}">${t[1]}<small>${t[3]}</small></a>`).join('')}</nav><a class="smp-go" href="/">自分のゲームをはじめる ›</a></div>`;
    document.body.insertBefore(el, document.body.firstChild);
    // 今どのタブか（アプリの中のボタンや「戻る」で画面が変わったときも合わせる）
    const mark = () => { const g = sess[sessionId], k = activeViewName() === 'game' ? (g && g.settings.teamMode ? 'team' : 'game') : 'me'; el.querySelectorAll('.seg a').forEach(a => { const on = a.dataset.k === k && activeViewName() !== 'circle'; a.classList.toggle('on', on); if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); }); };
    // タブの切り替え: ページは読み直さず、画面だけを入れかえる（入れた点数もそのまま残る。後始末はアプリの popstate と同じ）
    const go = t => {
      document.querySelectorAll('.sheet.open, .modal-backdrop.open, .img-modal.open').forEach(x => x.classList.remove('open'));
      if (activeGame) saveToLocalHistory();
      stopListening(); activeGame = null; sessionId = null; gameReturnPushed = false; gameReturnTo = null;
      if (t[0] === 'me') window.showView('history', true);
      else { sessionId = t[2].slice(1); startListening(); window.showView('game', true); sessionCallback(snap('sessions/' + sessionId)); } // 中身もその場で描く（前のゲームが一瞬見えないように）
      history.replaceState({ view: activeViewName() }, '', url(t[0]) + t[2]);
      const v = document.querySelector('.view.active'); v.classList.remove('smp-fade'); void v.offsetWidth; v.classList.add('smp-fade');
      if (typeof track === 'function') track('sample_tab', { page: t[0] });
    };
    el.addEventListener('click', e => { const a = e.target.closest('.seg a'); if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); if (!a.classList.contains('on') || activeViewName() !== (a.dataset.k === 'me' ? 'history' : 'game')) go(TABS.find(t => t[0] === a.dataset.k)); });
    const sv = window.showView; window.showView = function (name) { if (name === 'home' || name === 'login') { location.href = '/'; return; } const r = sv.apply(this, arguments); mark(); return r; }; // トップへ戻る＝サンプルを終わる
    mark(); el.querySelectorAll('.seg a').forEach(a => a.classList.toggle('on', a.dataset.k === tab[0])); // 開いた直後（アプリが画面を出す前）は、住所のタブ
    window.shareUrlOf = window.viewUrlOf = () => location.origin + '/sample/game'; // 架空のゲームのURLを人に送っても開けないので、サンプルのURLにする
    if (typeof track === 'function') track('sample_open', { page: tab[0] });
  });
})();

/* 新しい見た目のお試し（2026-12-23）。lab/ui.html でオンにした端末だけが読む（index.html の <head> の小さなスクリプト）。
   決まりは docs/app-spec.md「新しい見た目のお試し」。計算・保存は index.html の関数をそのまま使い、ここでは見せ方だけを足す */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const EASE = 'cubic-bezier(.22,.9,.24,1)';
  const one = v => Math.round(v * 10) / 10;
  const sgn = v => (v > 0 ? '+' : v < 0 ? '−' : '±') + Math.abs(one(v)).toFixed(1);
  const cls = v => v > 0 ? 'pos' : v < 0 ? 'neg' : '';

  // ---- 1人分の数字（その場で開く欄に出す） ----
  function personOf(g, m) {
    const s = g.settings, np = s.numPlayers, o = { n: 0, rk: new Array(np).fill(0), rkSum: 0, raw: 0, rawN: 0, max: null, min: null, sc: 0, games: [] };
    (g.rounds || []).forEach(r => {
      const mem = roundMembers(r, s), k = mem.indexOf(m);
      if (k < 0) { o.games.push(null); return; }
      const src = (r.points || r.scores).slice(0, mem.length), gr = rankGroups(src.map(Number))[k];
      o.n++; o.rk[gr.start]++; o.rkSum += gr.avgRank; o.sc += Number(r.scores[k]) || 0;
      o.games.push({ v: Number(r.scores[k]) || 0, rank: gr.start + 1 });
      if (r.points && r.points[k] != null) { const p = Number(r.points[k]); o.raw += (p - startPtsOf(s)) / 1000; o.rawN++; o.max = o.max == null ? p : Math.max(o.max, p); o.min = o.min == null ? p : Math.min(o.min, p); }
    });
    return o;
  }
  // 1試合＝1本の棒。上がプラス・下がマイナス。出ていない試合は「—」。多いときは新しい12試合だけ
  function barsHtml(list) {
    const L = list.slice(-12), v = L.filter(Boolean).map(x => x.v); if (!v.length) return '';
    const hi = Math.max(0, ...v), lo = Math.min(0, ...v), span = (hi - lo) || 1, H = 74, pad = 14, top = hi > 0 ? pad : 4, bot = lo < 0 ? pad : 4, k = (H - top - bot) / span, z = top + hi * k;
    const lab = L.length <= 8;
    return `<div class="u2-bars" style="--z:${z.toFixed(1)}px" role="img" aria-label="試合ごとのスコア ${L.map(x => x ? sgn(x.v) : '出ていない').join('、')}">${L.map(x => {
      if (!x) return '<span class="off"></span>';
      const h = Math.max(2, Math.abs(x.v) * k), up = x.v >= 0;
      return `<span><i class="${up ? '' : 'n'}" style="top:${(up ? z - h : z).toFixed(1)}px;height:${h.toFixed(1)}px"></i>${lab ? `<em class="${up ? '' : 'n'}" style="top:${(up ? z - h - 13 : z + h + 1).toFixed(1)}px">${sgn(x.v)}</em>` : ''}</span>`;
    }).join('')}</div>`;
  }
  function detailHtml(g, m) {
    const s = g.settings, p = personOf(g, m); if (!p.n) return '';
    const kv = (k, v, c) => `<span><small>${k}</small><b class="${c || ''}">${v}</b></span>`;
    return `<div class="u2-xi">${barsHtml(p.games)}
      <div class="u2-rk">${p.rk.map((n, i) => `<span class="${n ? '' : 'z'}"><i class="rk-tag ${rkCls(i + 1, s.numPlayers)}" style="font-style:normal">${i + 1}</i>${n}回</span>`).join('')}</div>
      <div class="u2-kv">${kv('試合数', p.n)}${kv('平均着順', (p.rkSum / p.n).toFixed(2))}${p.rawN ? kv('最高点数', p.max.toLocaleString()) : ''}
        ${p.rawN ? kv('素点', sgn(p.raw), cls(one(p.raw))) + kv('順位点', sgn(one(p.sc) - one(p.raw)), cls(one(p.sc) - one(p.raw))) + kv('最低点数', p.min.toLocaleString()) : ''}</div></div>`;
  }

  // ---- 総合順位の行: 自分の印・押すとその場で開く ----
  const openRows = new Map(); // ゲームのid → 開いている人（ほかの人の入力で描き直しても開いたまま）
  const chev = '<svg class="u2-chev" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 6 8 10.5 12.5 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  function dressRank(root, g) {
    if (!root || !g || !(g.rounds || []).length) return;
    const me = tagOf(g.id).me, set = openRows.get(g.id) || openRows.set(g.id, new Set()).get(g.id);
    root.querySelectorAll('.score-card[data-m]').forEach(c => {
      if (c.querySelector('.u2-chev')) return;
      const m = Number(c.dataset.m);
      if (m === me) { c.classList.add('me'); const nm = c.querySelector('.score-name'); if (nm) nm.insertAdjacentHTML('beforeend', '<span class="u2-me">あなた</span>'); }
      c.insertAdjacentHTML('beforeend', chev); c.setAttribute('role', 'button'); c.tabIndex = 0;
      const draw = () => { const x = document.createElement('div'); x.className = 'u2-x' + (c.classList.contains('rk-hide') ? ' rk-hide' : ''); x.innerHTML = detailHtml(g, m); c.after(x); return x; };
      const mark = on => { c.classList.toggle('open', on); c.setAttribute('aria-expanded', on); };
      mark(set.has(m)); if (set.has(m)) draw();
      const flip = () => {
        const x = c.nextElementSibling && c.nextElementSibling.classList.contains('u2-x') ? c.nextElementSibling : null;
        if (x && !x.dataset.bye) { set.delete(m); mark(false); if (still()) { x.remove(); return; } x.dataset.bye = 1; const a = x.animate([{ height: x.offsetHeight + 'px', opacity: 1 }, { height: 0, opacity: 0 }], { duration: 220, easing: EASE }); a.onfinish = () => x.remove(); return; }
        if (x) x.remove();
        set.add(m); mark(true); const y = draw(); if (still()) return;
        y.animate([{ height: 0 }, { height: y.offsetHeight + 'px' }], { duration: 340, easing: EASE });
        y.firstElementChild.animate([{ opacity: 0, transform: 'translateY(-8px)' }, { opacity: 1, transform: 'none' }], { duration: 300, delay: 60, easing: EASE, fill: 'backwards' });
        y.querySelectorAll('.u2-bars i').forEach((b, i) => b.animate([{ transform: 'scaleY(0)' }, { transform: 'none' }], { duration: 380, delay: 90 + i * 28, easing: EASE, fill: 'backwards' }));
        y.querySelectorAll('.u2-bars i').forEach(b => { b.style.transformOrigin = b.classList.contains('n') ? '50% 0' : '50% 100%'; });
      };
      c.addEventListener('click', e => { if (e.target.closest('.rank-medal[data-r], button, a')) return; if (typeof hapticOnce === 'function') hapticOnce(); flip(); });
      c.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); flip(); } });
    });
  }

  // ---- 卓の上の大きな数字「今の自分」: 順位・スコア・すぐ上の人との差 ----
  function nowHtml(g) {
    if (!g || !(g.rounds || []).length) return '';
    const s = g.settings, t = gameTotals(g), act = t.map((_, i) => i).filter(i => (g.rounds || []).some(r => roundMembers(r, s).includes(i))), gr = rankGroups(act.map(i => t[i])), me = tagOf(g.id).me, k = act.indexOf(me);
    const at = k >= 0 ? k : gr.findIndex(x => x.start === 0), i = act[at], x = gr[at]; if (x == null) return '';
    const sc = `<b class="nw-v ${cls(t[i])}" data-v="${t[i]}">${sgn(t[i])}<small>pts</small></b>`;
    if (k < 0) return `<div class="nw-r"><span class="nw-l">トップ</span><b style="font-size:30px;line-height:1.25">${esc(s.playerNames[i])}</b></div><div class="nw-s">${sc}</div>`;
    // 上との差: 1位なら2位との差（リード）、ほかは1つ上の順位の人との差
    const up = act.map((m, q) => ({ m, q })).filter(o => x.start === 0 ? gr[o.q].start > 0 : gr[o.q].start < x.start).sort((a, b) => x.start === 0 ? t[b.m] - t[a.m] : t[a.m] - t[b.m])[0];
    const d = up ? Math.abs(one(t[i] - t[up.m])) : 0;
    const diff = !up ? '' : x.start === 0 ? `<span class="nw-d">${gr[up.q].start + 1}位とのリード<em>${d.toFixed(1)}</em></span>` : `<span class="nw-d">${gr[up.q].start + 1}位まで<em>${d.toFixed(1)}</em></span>`;
    let team = ''; if (s.teamMode && s.teams) { const T = normalizedTeams(s), ti = memberTeamIndex(s, me), v = T.map(q => one(q.members.reduce((a, m) => a + (t[m] || 0), 0))); if (ti >= 0) team = `<span class="nw-l">${esc(T[ti].name)} ${rankGroups(v)[ti].start + 1}位</span>`; } // チーム戦は、自分のチームの順位も
    return `<div class="nw-r">${team || '<span class="nw-l">あなた</span>'}<b>${x.start + 1}</b><i>位${x.size > 1 ? 'タイ' : ''}</i><small>/ ${act.length}人</small></div><div class="nw-s">${sc}${diff}</div>`;
  }
  function drawNow(view, g) {
    const row = document.querySelector(`#${view} .page-title-row`); if (!row) return;
    let el = document.querySelector(`#${view} .u2-now`); if (!el) { el = document.createElement('div'); el.className = 'u2-now'; row.after(el); }
    const h = nowHtml(g); if (el.dataset.h !== h) { el.innerHTML = h; el.dataset.h = h; const b = el.querySelector('.nw-v'); if (b) roll(b, view + g.id, sgn); } el.style.display = h ? '' : 'none';
  }

  // index.html の関数のあとに、見せ方だけを足す
  const after = (name, fn) => { const f = window[name]; if (typeof f !== 'function') return; window[name] = function (...a) { const r = f.apply(this, a); try { fn(...a); } catch (e) { console.error('ui2', name, e); } return r; }; };
  after('renderGame', () => { if (!activeGame) return; dressRank($('score-main-body'), activeGame); drawNow('view-game', activeGame); });
  after('renderDetailBody', g => { const P = detailRO ? 'watch' : 'detail'; dressRank($(P + '-body'), g); drawNow('view-' + P, g); });

  // ---- マイページ・仲間ページ ----
  // 選んでいる「自分」の札に鉛筆。もう一度押すと、アイコンと名前を変えるシート（仲間ページの札が一覧を開くのと同じ）
  after('renderCircleSection', () => {
    const c = document.querySelector('#hist-circles .sw-chip.me.on'); if (!c || c.querySelector('.u2-pen')) return;
    c.insertAdjacentHTML('beforeend', `<span class="u2-pen">${ico('pencil', 12)}</span>`); c.setAttribute('aria-label', 'アイコンと名前を変える'); c.setAttribute('onclick', 'openMyAvatarEdit()');
  });
  // 上に残る帯の右に、期間と四麻｜三麻（下の2つ目はやめて、どこまで読んでいてもここで変えられる）
  let ctxF = '';
  after('updateCtxBar', () => {
    const bar = $('ctx-bar'); if (!bar || !bar.classList.contains('on')) return;
    const src = document.querySelector('.view.active :is(#mp-stats, #circle-top) .mp-filters'); if (!src) return;
    const h = src.outerHTML.replace(/<span class="seg-ind[^>]*><\/span>/g, ''); let f = bar.querySelector('.u2-cf');
    if (f && ctxF === h) return; ctxF = h;
    if (!f) { f = document.createElement('div'); f.className = 'u2-cf'; f.addEventListener('click', e => e.stopPropagation()); bar.appendChild(f); }
    f.innerHTML = h; const a = src.querySelector('select'), b = f.querySelector('select'); if (a && b) b.value = a.value;
  });

  // ---- タブを変えたら、中身が押した側から順に滑り込む（右のタブなら右から） ----
  const ROWS = '.card-title, .mc-cond, .cc-cond, .pill-row, .sk-wrap, .hist-viewseg, .rl-row, .pp-cell, .ht, .mo-h, tr, .h2-row, .hg-card, .clx-row, .clx-g, .act-row';
  function slideIn(boxes, dir) {
    if (still() || !dir) return;
    let k = 0; const seen = new Set();
    boxes.forEach(box => { if (!box || !box.offsetParent) return;
      box.querySelectorAll(ROWS).forEach(el => {
        if (k > 22 || seen.has(el) || !el.offsetParent || el.closest('.hidden')) return; const r = el.getBoundingClientRect(); if (r.top > innerHeight || r.bottom < 0) return;
        if ([...seen].some(p => p.contains(el))) return; seen.add(el);
        el.animate([{ opacity: 0, transform: `translateX(${dir * 44}px)` }, { opacity: 1, transform: 'none' }], { duration: 340, delay: Math.min(k, 12) * 24, easing: EASE, fill: 'backwards' }); k++;
      }); });
  }
  let paneNow = null;
  { const f = window.setMpPane; window.setMpPane = k => {
    const bs = [...document.querySelectorAll('#mp-pane-tabs .seg button')], a = bs.findIndex(b => b.classList.contains('on')); f(k);
    const cs = [...document.querySelectorAll('#mp-pane-tabs .seg button')], b = cs.findIndex(x => x.classList.contains('on')); if (a !== b) slideIn([...document.querySelectorAll('.mp-pane-in:not(.low-filt)')], Math.sign(b - a)); }; }
  after('renderCircle', () => {
    const i = CIRCLE_TABS.findIndex(([k]) => k === circleTab), key = circleId + ':' + i, was = paneNow; paneNow = key; if (!was || was === key || was.split(':')[0] !== String(circleId)) return;
    slideIn([...document.querySelectorAll('#circle-body > .card')], Math.sign(i - Number(was.split(':')[1])));
  });

  // ---- カレンダー（月）: 日を押すと、その週だけ残して1週間にたたみ、すぐ下に試合が出る。「月を開く」で戻る ----
  const calMem = {}; // 置き場所のid → { ym: 出している月, open: 自分で開いた }
  function foldCal(rootId) {
    const root = $(rootId), gr = root && root.querySelector('.cal-grid'); if (!root) return; const M = calMem[rootId] || (calMem[rootId] = { ym: null, open: false }); if (!gr || !gr.offsetParent) { M.ym = null; return; }
    const on = gr.querySelector('.cal-c.on'), ym = root.querySelector('.cal-head b').textContent, cells = [...gr.querySelectorAll('.cal-c')], cal = gr.closest('.cal'); if (!on) { M.ym = null; M.open = false; return; }
    const first = M.ym !== ym; M.ym = ym; // この月で初めて日を選んだときだけ、たたむ動きを見せる
    const top0 = cells[0].offsetTop, H = gr.offsetHeight, h1 = top0 - gr.offsetTop + on.offsetHeight + 2, sh = on.offsetTop - top0, list = [...cal.parentElement.children].filter(e => cal.compareDocumentPosition(e) & 4);
    const btn = document.createElement('button'); btn.type = 'button'; btn.className = 'u2-fold'; cal.appendChild(btn);
    const put = (fold, anim) => {
      gr.classList.toggle('fold', fold); gr.style.height = fold ? h1 + 'px' : ''; cells.forEach(c => { c.style.transform = fold && sh ? `translateY(${-sh}px)` : ''; }); btn.innerHTML = `<span></span>${fold ? '月を開く' : '1週間にたたむ'}`;
      if (!anim || still()) return; const o = { duration: 380, easing: EASE }; gr.classList.add('fold'); const [f, t] = fold ? [H, h1] : [h1, H]; gr.animate([{ height: f + 'px' }, { height: t + 'px' }], o).onfinish = () => gr.classList.toggle('fold', fold);
      if (sh) cells.forEach(c => c.animate([{ transform: fold ? 'none' : `translateY(${-sh}px)` }, { transform: fold ? `translateY(${-sh}px)` : 'none' }], o));
    };
    btn.addEventListener('click', () => { M.open = !M.open; put(!M.open, true); }); put(!M.open, first && !M.open);
    if (!still()) list.forEach((e, i) => e.animate([{ opacity: 0, transform: 'translateY(16px)' }, { opacity: 1, transform: 'none' }], { duration: 320, delay: (first ? 120 : 0) + i * 45, easing: EASE, fill: 'backwards' }));
  }
  after('renderHistoryList', () => foldCal('history-body')); after('renderCircle', () => foldCal('circle-body'));

  // ---- 大きな数字は、前の値から転がって変わる（期間・四麻｜三麻を変えた／点数を入れた） ----
  const lastNum = {};
  function roll(el, key, fmt) {
    const v = Number(el.dataset.v), was = lastNum[key]; lastNum[key] = v; if (was == null || was === v || still() || navigator.webdriver && !window.__ui2motion) return;
    const tn = [...el.childNodes].find(n => n.nodeType === 3); if (!tn) return; const t0 = performance.now(), D = 620, id = (roll.id = (roll.id || 0) + 1); el.dataset.roll = id;
    const step = t => { if (el.dataset.roll !== String(id) || !el.isConnected) return; const u = Math.min(1, (t - t0) / D), e = 1 - Math.pow(1 - u, 4); tn.nodeValue = fmt(was + (v - was) * e); if (u < 1) requestAnimationFrame(step); }; requestAnimationFrame(step);
  }
  function heroRoll(sel, key) {
    const b = document.querySelector(`${sel} .mc-grid > span:nth-child(2) b`); if (!b) return; const tn = [...b.childNodes].find(n => n.nodeType === 3), v = tn ? parseFloat(tn.nodeValue.replace(/[^0-9.+-]/g, '')) : NaN; if (Number.isNaN(v)) return;
    b.dataset.v = v; roll(b, key, x => (one(x) >= 0 ? '+' : '') + one(x).toFixed(1));
  }
  after('renderHistory', () => heroRoll('#mp-stats', 'mine')); after('renderCircle', () => heroRoll('#circle-top', 'c' + circleId));

  // ---- 親指の所に、その画面で次にやることを1つ（オレンジはここだけ） ----
  function fab(view, id, label, fn) {
    const v = $(view); if (!v) return; let b = $(id); if (!b) { b = document.createElement('button'); b.type = 'button'; b.id = id; b.className = 'fab u2-fab'; b.addEventListener('click', fn); v.appendChild(b); } b.textContent = label; return b;
  }
  after('renderCircleSection', () => fab('view-history', 'u2-new', '＋ 新しいゲーム', () => openQuickStart()));
  after('renderCircle', () => { const n = Object.keys(rosterOf()).length, b = fab('view-circle', 'u2-with', '＋ この仲間ではじめる', openWith); if (b) b.style.display = circleRole() && n >= 3 ? '' : 'none'; });
  after('renderSendBar', () => { const b = $('u2-new'); if (b) b.style.display = mpSelecting ? 'none' : ''; }); // 送る試合を選んでいるあいだは、下の帯と重ねない

  // 仲間ページから始める: 今日のメンバーを選ぶだけ。ルールはこの仲間ページの新しいゲームと同じ。作ったゲームは、はじめからこの仲間ページに入る
  let pick = [], pickNp = 4;
  const newestOf = np => Object.entries(circleData.games || {}).map(([sid, e]) => ({ g: circleSess[sid], at: Date.parse(e.at) || 0 })).filter(x => x.g && x.g.settings && x.g.settings.numPlayers === np).sort((a, b) => b.at - a.at)[0];
  const lastMids = np => { const x = newestOf(np); if (!x) return []; const ge = circleData.games[x.g.id] || {}; return x.g.settings.playerNames.map((_, i) => ((ge.seats || {})[i] || {}).mid).filter(m => m && rosterOf()[m]); };
  function openWith() {
    pickNp = Number(mpMode) === 3 ? 3 : 4; pick = []; $('form-modal-title').textContent = '今日のメンバー';
    $('form-modal-body').innerHTML = `<div class="sheet-body u2-with"><div class="uw-top"><div class="seg xs mode-seg" role="tablist" aria-label="形式">${[4, 3].map(n => `<button type="button" role="tab" data-np="${n}">${n === 3 ? '三麻' : '四麻'}</button>`).join('')}</div><button type="button" class="btn-tint" id="uw-same">前回と同じ</button></div>
      <div class="uw-list"></div><div class="uw-rule"></div><button type="button" class="cta-btn uw-go"></button></div>`;
    const cnt = {}; Object.values(circleData.games || {}).forEach(e => Object.values(e.seats || {}).forEach(x => { if (x && x.mid) cnt[x.mid] = (cnt[x.mid] || 0) + 1; }));
    const ids = Object.keys(rosterOf()).sort((a, b) => (cnt[b] || 0) - (cnt[a] || 0) || rosterName(a).localeCompare(rosterName(b), 'ja')), me = myCircleMid(); if (me) ids.unshift(ids.splice(ids.indexOf(me), 1)[0]);
    const box = document.querySelector('.u2-with');
    box.querySelector('.uw-list').innerHTML = ids.map(m => `<button type="button" class="uw-p" data-mid="${esc(m)}" aria-pressed="false"><span class="pp-av" style="background:${avColor(m)}">${avInner(m, rosterName(m))}</span><span class="uw-n">${esc(rosterName(m))}</span></button>`).join('');
    const paint = () => {
      box.classList.toggle('sanma', pickNp === 3); box.querySelectorAll('.mode-seg button').forEach(b => { const on = Number(b.dataset.np) === pickNp; b.classList.toggle('on', on); b.setAttribute('aria-selected', on); });
      box.querySelectorAll('.uw-p').forEach(b => { const on = pick.includes(b.dataset.mid); b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
      const x = newestOf(pickNp), r = x ? cleanRule(x.g.settings) : cleanRule(RULE_TEMPLATES[pickNp === 3 ? 1 : 0].r), L = lastMids(pickNp), same = L.length >= pickNp && (L.length !== pick.length || L.some(m => !pick.includes(m)));
      box.querySelector('.uw-rule').textContent = `ルール: ${x ? '前回と同じ ' : ''}${ruleSummary(r)}`; $('uw-same').style.visibility = same ? '' : 'hidden';
      const go = box.querySelector('.uw-go'), left = pickNp - pick.length; go.disabled = left > 0; go.textContent = left > 0 ? `あと${left}人選ぶ` : `この${pick.length}人ではじめる`;
    };
    box.addEventListener('click', e => {
      const p = e.target.closest('.uw-p'), m = e.target.closest('.mode-seg button');
      if (p) { const id = p.dataset.mid; pick = pick.includes(id) ? pick.filter(x => x !== id) : [...pick, id]; hapticOnce(); if (!still()) p.querySelector('.pp-av').animate([{ transform: 'scale(.86)' }, { transform: 'scale(1.08)' }, { transform: 'none' }], { duration: 260, easing: 'ease-out' }); paint(); }
      else if (m) { pickNp = Number(m.dataset.np); paint(); } else if (e.target.closest('#uw-same')) { pick = lastMids(pickNp); paint(); } else if (e.target.closest('.uw-go')) startWith();
    });
    paint(); $('form-modal').classList.add('open'); track('circle_start_open');
  }
  async function startWith() {
    const cid = circleId, names = pick.map(rosterName), x = newestOf(pickNp), r = x ? cleanRule(x.g.settings) : cleanRule(RULE_TEMPLATES[pickNp === 3 ? 1 : 0].r), rate = RATE_FEATURE ? r.rate : 0, meI = pick.indexOf(myCircleMid()); closeFormModal();
    const { name, at, ...rule } = r, ok = await createGame(todayStr(), { ...rule, playerNames: names, rate, chipRate: rate > 0 ? r.chipRate : 1, yakitoriPenalty: r.yakitori ? penNum(r.yakitoriPenalty, 0) : 0, teamMode: false }, { toGame: true }); if (!ok) return;
    const sid = sessionId; if (meI >= 0) setTag(sid, 'play', meI); track('circle_start', { num_players: pickNp, member_count: names.length });
    try { const s = await db.ref('sessions/' + sid).once('value'); await addGameToCircle(cid, normGame(s.val(), sid), false); if (sessionId === sid && activeGame) renderGame(); } catch (e) { showToast('ゲームは作れました。仲間ページには、あとから「仲間ページに追加する」で入れられます'); }
  }

  // ---- 点数入力: 下のボタンを1つに。押す場所は同じまま、することに合わせて字と色が変わる。キーボードの上に残る ----
  let dock = null, dockAt = 0;
  function drawDock() {
    const sh = $('score-sheet'); if (!sh || !sheetCtx) return; const box = sh.querySelector('.sheet-box');
    if (!dock) {
      dock = document.createElement('div'); dock.className = 'u2-dock'; dock.innerHTML = '<div class="dk-t" aria-live="polite"></div><button type="button" class="dk-b"></button>'; box.appendChild(dock); box.classList.add('has-dock');
      const b = dock.querySelector('.dk-b'); b.addEventListener('pointerdown', e => e.preventDefault()); // 押してもキーボードを閉じない
      b.addEventListener('click', () => { if (Date.now() - dockAt < 380) return; if (b.dataset.a === 'auto') { dockAt = Date.now(); autoFill(); if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); } else if (b.dataset.a === 'ok') submitRound(); });
    }
    const s = sheetCtx.settings, n = s.numPlayers, b = dock.querySelector('.dk-b'), t = dock.querySelector('.dk-t'), scM = sheetMode === 'sc'; let txt = '', c = '', a = '', lab = '入力完了';
    if (sheetOrder.length !== n) { const k = n - sheetSelected.length; txt = '対局する人を選ぶ'; lab = `あと${k}人`; }
    else {
      const v = sheetOrder.map((_, i) => { const e = $('si-' + i); return !e || e.value === '' ? null : Number(e.value) * (scM ? 1 : 100); }), left = v.filter(x => x == null).length, sum = v.reduce((p, x) => p + (x || 0), 0), exp = scM ? 0 : s.startPoints * n, d = one(sum - exp), f = x => scM ? sgn(x) : Math.abs(x).toLocaleString();
      const chips = $('chip-check'), chipNg = chips && chips.style.display !== 'none' && chips.classList.contains('ng');
      if (!$('confirm-btn').disabled) { a = 'ok'; txt = scM ? '合計ぴったり' : `合計 ${sum.toLocaleString()}点`; c = 'ok'; }
      else if (left === 1) { a = 'auto'; lab = '残り1人を自動入力'; txt = scM ? `残り ${sgn(-sum)}` : `残り ${(exp - sum).toLocaleString()}点`; }
      else if (left > 1) { txt = left === n ? `${n}人の${scM ? 'スコア' : '点数'}` : scM ? `あと${left}人` : `残り ${(exp - sum).toLocaleString()}点`; lab = left === n ? '入力完了' : `あと${left - 1}人入れる`; }
      else if (d) { txt = `${f(d)}${scM ? '' : '点'}${scM ? ' ずれています' : d > 0 ? '多い' : '少ない'}`; c = 'ng'; } else if (chipNg) { txt = chips.textContent; c = 'ng'; } else { txt = $('total-check').textContent; c = 'ng'; }
    }
    if (t.textContent !== txt) t.textContent = txt; t.className = 'dk-t ' + c;
    if (b.dataset.a !== a || b.textContent !== lab) { const chg = b.dataset.a !== a; b.dataset.a = a; b.textContent = lab; b.disabled = !a; if (chg && a && !still()) b.animate([{ transform: 'scale(.96)' }, { transform: 'scale(1.03)' }, { transform: 'none' }], { duration: 280, easing: 'ease-out' }); }
  }
  ['renderSheetInputs', 'updateTotal', 'updateTotalSc', 'sheetTail', 'onChipEndInput', 'toggleSheetMember'].forEach(f => after(f, drawDock));
  after('openSheetCtx', () => { drawDock(); if (still()) return; const b = document.querySelector('#score-sheet.open .sheet-box'); if (b) { b.animate([{ transform: 'translateY(40px)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 300, easing: EASE }); $('score-sheet').animate([{ backgroundColor: 'rgba(0,0,0,0)' }, { backgroundColor: 'rgba(0,0,0,.5)' }], { duration: 240 }); } });
  // キーボードが出たら、入れている欄を見える所（主ボタンの上）まで送る
  document.addEventListener('focusin', e => { const w = e.target.closest && e.target.closest('#sheet-inputs .sheet-row'); if (w) setTimeout(() => { if (document.documentElement.classList.contains('kb')) w.scrollIntoView({ block: 'center', behavior: still() ? 'auto' : 'smooth' }); }, 320); });
  if (window.visualViewport) { const vv = window.visualViewport, f = () => { const k = Math.max(0, innerHeight - vv.height - vv.offsetTop); document.documentElement.style.setProperty('--kb', (k > 60 ? k : 0) + 'px'); document.documentElement.classList.toggle('kb', k > 60); }; vv.addEventListener('resize', f); vv.addEventListener('scroll', f); }

  // 下へ読んでいるあいだは主ボタンを引っこめ、上へ少し戻したら出す
  { let y = scrollY, acc = 0; addEventListener('scroll', () => { const n = scrollY, d = n - y; y = n; if (Math.sign(d) !== Math.sign(acc)) acc = 0; acc += d; const c = document.documentElement.classList; if (n < 80 || acc < -24) c.remove('u2-down'); else if (acc > 36) c.add('u2-down'); }, { passive: true }); }
  // ゲームを作る: 下に貼り付いたボタンに、あと何人かを出す（そろったら「四麻を開始（メンバー6人）」）
  after('renderMembers', () => { const b = $('setup-submit'), need = numPlayers - setupMembers.length; if (b && b.disabled && need > 0) b.textContent = `あと${need}人で始められます`; });

  // ---- 画面の切り替え: 進むときは右から、戻るときは左から ----
  // 「前の画面が出ていき、次の画面が入ってくる」動きは View Transitions（iOS 18〜・Chrome）。画面の書き替えが1コマおくれて動くしくみなので、
  // showView だけを包むと、すぐ後ろに書いてある処理と順番が入れ替わる。押した操作（onclick）をまるごと中で動かして、順番を変えない
  const root = document.documentElement, NAV = '.sw-chip:not(.on), #header-back, #hdr-acct, .gc-box a'; let passing = false, inVT = false;
  const moving = () => !still() && !document.hidden && (!navigator.webdriver || window.__ui2motion);
  addEventListener('click', e => {
    if (passing || !document.startViewTransition || !moving()) return; const el = e.target.closest && e.target.closest(NAV), cur = activeViewName(); if (!el || el.disabled) return;
    if (el.id === 'hdr-acct' && ['history', 'circle', 'mystats'].includes(cur)) return; // メニューが開くだけ
    if (el.matches(SWITCH_SEL)) uiClick(); // 振動と音は、押したその時でないと鳴らない
    e.stopImmediatePropagation(); e.preventDefault(); root.dataset.vt = el.id === 'header-back' || el.matches('.sw-chip.me') ? 'back' : 'fwd';
    const t = document.startViewTransition(() => { passing = inVT = true; try { el.click(); } finally { passing = inVT = false; } if (activeViewName() === cur) root.dataset.vt = 'none'; }), end = () => { delete root.dataset.vt; }; t.ready.catch(() => {}); t.finished.then(end, end);
  }, true);
  // ほかの所から画面が変わったとき（ゲームを作った・読み込みを待ったあとなど）は、新しい画面だけを軽く滑り込ませる
  const DEPTH = { home: 0, setup: 1, login: 1, share: 2, history: 2, circle: 2, mystats: 3, watch: 3, detail: 4, game: 4 };
  { const f = window.showView; window.showView = function (name, skip, restore) {
    const cur = activeViewName(), r = f.call(this, name, skip, restore), now = activeViewName(); if (inVT || skip || !cur || cur === now || !moving()) return r;
    const d = restore || (DEPTH[now] || 0) < (DEPTH[cur] || 0) ? -1 : 1; [...$('view-' + now).children].forEach(c => { if (c.offsetParent && getComputedStyle(c).position !== 'fixed') c.animate([{ opacity: .15, transform: `translateX(${d * 36}px)` }, { opacity: 1, transform: 'none' }], { duration: 300, easing: EASE }); }); return r; }; }

  // お試しをやめる入り口（マイページのいちばん下）
  after('renderCircleSection', () => { const v = $('view-history'); if (!v || $('u2-exit')) return; const b = document.createElement('button'); b.type = 'button'; b.id = 'u2-exit'; b.textContent = '新しい見た目をお試し中 ・ 元に戻す'; b.addEventListener('click', () => { try { localStorage.removeItem('mahjong-ui2'); } catch (e) {} location.reload(); }); const ft = v.querySelector(':scope > .ft'); if (ft) ft.before(b); else v.appendChild(b); });

  // 読み込みが遅れて先に描かれていたら、もう一度描く
  const v = document.querySelector('.view.active');
  if (v && v.id === 'view-game' && activeGame) renderGame();
  if (v && v.id === 'view-detail' && detailGame) renderDetailBody(detailGame);
  if (v && v.id === 'view-history') renderHistory();
  if (v && v.id === 'view-circle' && circleData) renderCircle();
})();

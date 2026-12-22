/* 結果の画像。設計は docs/share-image.md。index.html の計算・表・字（rankCountHtml・chartData・roundRowHtml と同じ値・imgFont）をそのまま使い、並べ方だけを決める
   MJShare.sns(g, o)  → 共有用（総合順位＋スコア推移＋個人成績の全項目）。o.dir = 'tate' 1080×1440 ／ 'yoko' 1920×1080。Canvas の配列（21人から分ける）
   MJShare.table(g, o) → 共有用の別案（順位と成績の全項目を1人1行の表に＋スコア推移）
   MJShare.tall(g, o) → 縦の案（横と同じ幅・字で、下に試合結果まで積む。o.results=false で試合結果なし）
   MJShare.data(g, o) → 記録用（試合ごとの結果）。人数と試合数に合わせて大きさが変わる1枚
   o = { names: 'full'|'initial'|'hide'|'hideall', initials: {番号:'Y'}, me: 番号|null, title: false で名前を出さない } */
(function () {
  const BG = '#f4f7f6', LINE = '#eeeeee', OR = '#E75620', NAVY = '#1a237e', RED = '#c62828', INK = '#1a1a1a';
  const TAG = { 1: ['#D4A017', '#3B2C00'], 2: ['#6E8CA8', '#fff'], 3: ['#B4C0BD', '#1F2A28'], 4: ['#C92F42', '#fff'] }, MINI = { 1: '#D4A017', 2: '#6E8CA8', 3: '#B4C0BD', 4: '#C92F42' };
  const sg = v => (v > 0 ? '+' : '') + v.toFixed(1), colr = v => v > 0 ? NAVY : v < 0 ? RED : INK;

  function people(g) {      // 総合順位の順に並べた人
    const s = g.settings, tot = gameTotals(g), pl = playedFlags(g), L = memberDisplayOrder(s).map((i, k) => ({ i, k, nm: s.playerNames[i], tot: Math.round(tot[i] * 10) / 10 })).filter(p => pl[p.i]).sort((a, b) => b.tot - a.tot);
    L.forEach((p, j) => { p.rank = j && L[j - 1].tot === p.tot ? L[j - 1].rank : j + 1; }); const d = chartData(g.rounds, s, true); L.forEach(p => { const all = memberDisplayOrder(s).filter(i => pl[i]), l = d.lines[all.indexOf(p.i)]; p.color = l.color; p.values = l.values; }); return { L, d };
  }
  function statRows(g) {      // 個人成績の表を、画面と同じ部品から読む（項目は人数・ルールしだいで変わる）
    const h = document.createElement('div'); h.innerHTML = rankCountHtml(g.rounds, g.settings, true);
    return [...h.querySelectorAll('tbody tr')].map(tr => { const c = [...tr.children]; return { t: c[0].textContent.trim(), brk: tr.classList.contains('cat-break'), v: c.slice(1).map(td => { const st = (td.firstElementChild || td).style; return { t: td.textContent.trim(), c: st.color, best: /background/.test(td.getAttribute('style') || ''), thin: !st.fontWeight }; }) }; });
  }
  // チーム戦: チームも人と同じ形の1件にする。成績は、所属メンバーを1つの番号に置き換えて同じ集計（rankCountHtml）に通す＝計算を二重に持たない
  const isTeam = g => !!(g.settings.teamMode && normalizedTeams(g.settings).length);
  function teams(g, L, R) {
    const s = g.settings, T = normalizedTeams(s), N = s.playerNames.length, of = i => { const t = T.findIndex(t => t.members.includes(i)); return t < 0 ? T.length : t; }, s2 = { ...s, teamMode: false, teams: null, playerNames: [...T.map(t => t.name), '未所属'] };
    const g2 = { settings: s2, rounds: g.rounds.map(r => ({ ...r, members: roundMembers(r, s).map(m => m < N ? of(m) : 99) })) }, R2 = statRows(g2), d = chartData(g.rounds, s, false);
    R.forEach((q, i) => T.forEach((t, ti) => { q.v[1000 + ti] = R2[i].v[ti].best ? { t: R2[i].v[ti].t, c: '' } : R2[i].v[ti]; }));
    const G = T.map((t, ti) => { const mem = L.filter(p => of(p.i) === ti), l = d.lines.find(l => l.label === t.name && l.color === teamColorOf(ti)); return { team: true, i: -1 - ti, k: 1000 + ti, nm: t.name, tot: Math.round(mem.reduce((a, p) => a + p.tot, 0) * 10) / 10, color: teamColorOf(ti), values: l && l.values, mem }; }).filter(t => t.mem.length).sort((a, b) => b.tot - a.tot);
    G.forEach((t, j) => { t.rank = j && G[j - 1].tot === t.tot ? G[j - 1].rank : j + 1; t.mem.forEach(p => { p.tc = t.color; }); }); const rest = L.filter(p => of(p.i) === T.length); rest.forEach(p => { p.tc = '#A9B5B2'; }); if (rest.length) G.push({ team: true, none: true, i: -99, nm: '未所属', color: '#A9B5B2', mem: rest }); return { G, d };
  }
  function kit(W, H, sc, g, o) {
    const c = document.createElement('canvas'); c.width = Math.round(W * sc); c.height = Math.round(H * sc); const x = c.getContext('2d'); x.scale(sc, sc); x.textBaseline = 'middle'; const th = imgThemeColor(g.settings), s = g.settings;
    const box = (a, b, w, h, f) => { x.fillStyle = f; x.fillRect(a, b, w, h); }, rr = (a, b, w, h, r, f) => { x.beginPath(); x.roundRect(a, b, w, h, r); x.fillStyle = f; x.fill(); };
    const T = (t, a, b, z, col, al, bold = true) => { x.font = imgFont(z, bold); x.fillStyle = col; x.textAlign = al || 'left'; x.fillText(t, a, b); x.textAlign = 'left'; }, wid = (t, z, bold = true) => { x.font = imgFont(z, bold); return x.measureText(t).width; };
    const fit = (t, mw, z, min) => { while (z > min && wid(t, z) > mw) z -= .5; if (wid(t, z) > mw) { const a = imgGraphemes(t); while (a.length > 1 && wid(a.join('') + '…', z) > mw) a.pop(); t = a.join('') + '…'; } return [t, z]; };
    const shown = p => p.team ? p.nm : o.names === 'initial' ? (o.initials && o.initials[p.i]) || imgGraphemes(p.nm)[0] : o.names === 'hideall' ? null : o.names === 'hide' ? (p.i === o.me ? p.nm : null) : p.nm;
    const tile = (a, b, h) => { const w = h * .74; rr(a - .7, b - h / 2 - 1.2, w + 1.4, h + 1.9, h * .17, '#fff'); rr(a, b - h / 2, w, h, h * .15, '#F2B700'); return w; };      // 伏せた人＝裏向きの牌
    const who = (p, a, b, mw, z, col, al) => { const t = shown(p); if (t) { const [v, q] = fit(t, mw, z, Math.min(z, 7)); T(v, a, b, q, col, al); return wid(v, q); }
      const h = z * 1.15, w = h * .74 + 3 + wid(p.rank + '位', z * .9), a0 = al === 'center' ? a - w / 2 : a; tile(a0, b, h); T(p.rank + '位', a0 + h * .74 + 3, b, z * .9, col); return w; };
    const card = (a, b, w, h) => { x.save(); x.shadowColor = 'rgba(0,0,0,.10)'; x.shadowBlur = 5 * sc; x.shadowOffsetY = 1.5 * sc; rr(a, b, w, h, 8, '#fff'); x.restore(); };
    const sec = (t, a, b) => { box(a, b + 3, 4, 15, th); T(t, a + 11, b + 11, 14.5, INK); return 25; };
    const tag = (r, a, b, w, h, z) => { const last = s.numPlayers === 3 ? 3 : 4, q = TAG[r === last ? 4 : Math.min(r, 4)]; rr(a, b, w, h, Math.min(3, w * .22), q[0]); T(String(r), a + w / 2, b + h / 2 + .4, z, q[1], 'center'); };
    const head = (HD, part, wide) => { box(0, 0, W, H, BG); box(0, 0, W, HD, th); const sub = `${g.createdAt ? fmtDate(g.createdAt) + ' ・ ' : ''}全${g.rounds.length}試合 ・ ${s.numPlayers === 3 ? '三麻' : '四麻'}・${s.teamMode && s.teams ? 'チーム戦' : '個人戦'}${part || ''}`, X = 18, t = o.title === false ? '' : g.name || ''; T('majasco.jp', W - X, HD / 2 + 1, 15, 'rgba(255,255,255,.92)', 'right'); if (!t) return T(sub, X, HD / 2, 14, '#fff'); const [v, z] = fit(t, W * (wide ? .45 : .7), 21, 13); if (wide) { T(v, X, HD / 2, z, '#fff'); T(sub, X + wid(v, z) + 16, HD / 2 + 2, 12, 'rgba(255,255,255,.9)', 'left', false); } else { T(v, X, HD * .40, z, '#fff'); T(sub, X, HD * .73, 11.5, 'rgba(255,255,255,.9)', 'left', false); } };
    // 見出しの名前: 大きさは真ん中の人にそろえ、長い名前だけ少し縮める。縮めても入らない人がいれば全員を縦書きに（0 を返す）
    const nameZ = (L, mw, z) => { const f = L.map(p => { const t = shown(p); return t ? Math.min(z, z * mw / wid(t, z)) : z; }).sort((a, b) => a - b); return f[0] < 7.4 || f[Math.floor(f.length / 3)] < 9 ? 0 : f[Math.floor(f.length / 2)]; };
    const vname = (p, cx, y, h, z, col) => { const t = shown(p); if (!t) { tile(cx - 5, y + h / 2 - 7, 13); T(String(p.rank), cx, y + h / 2 + 9, 9, col, 'center'); return; } const A = imgGraphemes(t).slice(0, 8), q = Math.min(z, (h - 6) / A.length); A.forEach((ch, j) => { const yy = y + h / 2 + (j - (A.length - 1) / 2) * q; if (/[ーｰ\-〜~]/.test(ch)) { x.save(); x.translate(cx, yy); x.rotate(Math.PI / 2); T(ch, 0, 0, q, col, 'center'); x.restore(); } else T(ch, cx, yy, q, col, 'center'); }); };
    return { c, x, th, box, rr, T, wid, fit, shown, tile, who, card, sec, tag, head, vname, nameZ };
  }

  // 総合順位。名前の前の丸＝推移の線の色（凡例を兼ねる）
  function rankCard(K, L, X, y, w, h, o) {
    K.card(X, y, w, h); const rs = (h - 8) / L.length, z = Math.min(15, rs * .5), sw = Math.max(...L.map(p => K.wid(sg(p.tot), z * 1.08))) + K.wid('pts', z * .8) + 2;
    L.forEach((p, k) => { const t = y + 4 + k * rs, m = t + rs / 2, r = Math.min(15, rs * .42), cx = X + 10 + r, me = o.me === p.i; if (me) { K.box(X, t, w, rs, '#FFF1E6'); K.box(X, t, 3, rs, OR); } if (k) K.box(X + 8, t - .5, w - 16, 1, LINE);
      if (p.rank > 3 || !imgMedal(K.x, p.rank, cx, m, r)) { K.x.beginPath(); K.x.arc(cx, m, r * .94, 0, 7); K.x.fillStyle = '#e4eae8'; K.x.fill(); K.T(String(p.rank), cx, m + .5, Math.min(12, r * .95), '#5F6E6B', 'center'); }
      const dx = cx + r + 9; K.x.beginPath(); K.x.arc(dx, m, 4, 0, 7); K.x.fillStyle = p.color; K.x.fill(); const nx = dx + 9, mw = X + w - 10 - sw - nx - (me ? 34 : 6), nw = K.who(p, nx, m, mw, z, INK); if (me) { K.rr(nx + nw + 4, m - 7, 28, 14, 4, OR); K.T('わたし', nx + nw + 18, m + .3, 8, '#fff', 'center'); }
      const pw = K.wid('pts', z * .8); K.T('pts', X + w - 10, m + .8, z * .8, colr(p.tot), 'right'); K.T(sg(p.tot), X + w - 11 - pw, m, z * 1.08, colr(p.tot), 'right'); });
  }
  function chartCard(K, L, d, X, y, w, h, o, leg = 0) {
    K.card(X, y, w, h); const x = K.x, h0 = h; h -= leg ? leg * 16 + 4 : 0; const l = X + 40, r = X + w - 14, t = y + 14, b = y + h - 24, px = i => l + (r - l) * i / d.R, py = v => t + (b - t) * (d.max - v) / (d.max - d.min);
    d.gridVals.forEach(v => { x.strokeStyle = v ? '#DDE4E2' : '#7F8F8B'; x.lineWidth = v ? 1 : 1.2; x.setLineDash(v ? [] : [4, 4]); x.beginPath(); x.moveTo(l, py(v)); x.lineTo(r, py(v)); x.stroke(); x.setLineDash([]); K.T((v > 0 ? '+' : '') + v, l - 5, py(v), 9.5, '#5F6E6B', 'right'); });
    chartXTicks(d.R, Math.floor(w / 28)).forEach(i => K.T(String(i), px(i), b + 12, 9.5, '#5F6E6B', 'center'));
    [...L].sort((p, q) => (p.i === o.me) - (q.i === o.me)).forEach(p => { x.strokeStyle = p.color; x.lineWidth = p.i === o.me ? 4 : L.length > 10 ? 1.8 : 2.6; x.lineJoin = x.lineCap = 'round'; x.beginPath(); p.values.forEach((v, i) => i ? x.lineTo(px(i), py(v)) : x.moveTo(px(i), py(v))); x.stroke(); });
    if (leg) { const z = 11, R = legRows(K, L, w - 30, z); R.forEach((q, i) => { let u = X + 16; const m = y + h + 4 + i * 16; q.forEach(([p, tw]) => { x.beginPath(); x.arc(u + 4, m, 4, 0, 7); x.fillStyle = p.color; x.fill(); K.who(p, u + 12, m, tw, z, INK); u += tw + 26; }); }); }
  }
  const legRows = (K, L, w, z = 11) => { const R = [[]]; let u = 0; L.forEach(p => { const t = K.shown(p), tw = Math.min(w - 12, t ? K.wid(t, z) : z * 2.9), f = tw + 26; if (u && u + f - 14 > w) { R.push([]); u = 0; } R[R.length - 1].push([p, tw]); u += f; }); return R; };
  // 着順の割合（個人戦で、推移の右に置く）
  function barCard(K, L, R, X, y, w, h, o, np) {
    K.card(X, y, w, h); const q = [...Array(np)].map((_, i) => R.find(r => r.t === i + 1 + '着')), av = R.find(r => r.t === '平均着順'), top = 24, rs = (h - top - 8) / L.length, z = Math.min(13, rs * .62), nw = Math.min(100, Math.max(...L.map(p => K.shown(p) ? K.wid(K.shown(p), z) : z * 2.9))), x0 = X + 14 + nw + 10, x1 = X + w - 52, bh = Math.min(26, rs * .78);
    let u = x0; for (let k = 1; k <= np; k++) { const c = k === np ? 4 : k; K.rr(u, y + 8, 9, 9, 2, MINI[c]); K.T(k + '着', u + 13, y + 13, 10, '#5F6E6B'); u += 42; } K.T('平均着順', X + w - 10, y + 13, 9.5, '#5F6E6B', 'right');
    L.forEach((p, i) => { const m = y + top + (i + .5) * rs, v = q.map(r => parseFloat(r.v[p.k].t) || 0), n = v.reduce((a, b) => a + b, 0) || 1; K.who(p, X + 14, m, nw, z, INK); let a = x0; K.x.save(); K.x.beginPath(); K.x.roundRect(x0, m - bh / 2, x1 - x0, bh, 4); K.x.clip(); v.forEach((c, k) => { if (!c) return; const t = TAG[k + 1 === np ? 4 : k + 1], bw = (x1 - x0) * c / n; K.box(a, m - bh / 2, bw, bh, t[0]); if (a > x0) K.box(a - .75, m - bh / 2, 1.5, bh, '#fff'); if (bw > 14) K.T(String(c), a + bw / 2, m + .4, Math.min(12, bh * .74), t[1], 'center'); a += bw; }); K.x.restore(); K.T(av.v[p.k].t, X + w - 12, m, z, INK, 'right'); });
  }
  // 個人タイトル。Mリーグの今の個人賞4つ＋連対率賞（平均打点賞はアガリの点数の記録がなく出せない）
  function titles(g, L) {
    const C = cellsOf(g), np = g.settings.numPlayers, A = L.map(p => { const q = C.map((c, i) => c[p.i] && { ...c[p.i], g: i + 1 }).filter(Boolean), pt = q.filter(v => v.p != null).map(v => Number(v.p)); return { p, q, n: q.length, pt, top: q.filter(v => v.r === 1).length, avoid: q.filter(v => v.r < np).length / q.length, tot: p.tot }; });
    const min = Math.ceil(Math.max(...A.map(a => a.n)) / 2), ok = A.filter(a => a.n >= min), out = [];      // 規定試合数＝いちばん多く打った人の半分以上（率と平均の賞だけ）
    const add = (t, B, f, tie, fmt, sub) => { if (!B.length) return; const v = Math.max(...B.map(f)); let w = B.filter(a => f(a) === v); if (tie && w.length > 1) { const u = Math.max(...w.map(tie)); w = w.filter(a => tie(a) === u); } out.push({ t, p: w[0].p, all: w.map(a => a.p), more: w.length - 1, v: fmt(v), s: sub ? sub(w[0], v) : '' }); };
    const hasP = A.filter(a => a.pt.length); add('個人スコア賞', A, a => a.tot, a => a.top, sg, a => a.n + '試合');
    if (hasP.length) add('最高スコア賞', hasP, a => Math.max(...a.pt), null, v => v.toLocaleString() + '点', (a, v) => a.q.find(c => Number(c.p) === v).g + '試合目'); else add('最高スコア賞', A, a => Math.max(...a.q.map(c => c.v)), null, sg, (a, v) => a.q.find(c => c.v === v).g + '試合目');
    add(np + '着回避率賞', ok, a => a.avoid, null, v => (v * 100).toFixed(1).replace('.0', '') + '%', a => a.n + '試合'); add('最多トップ賞', A.filter(a => a.top), a => a.top, a => -a.n, v => v + '回', a => a.n + '試合');      // 最多トップが同じ回数なら、試合数が少ない人（Mリーグの決まり）
    if (np > 3) add('連対率賞', ok, a => a.q.filter(v => v.r <= 2).length / a.n, null, v => (v * 100).toFixed(1).replace('.0', '') + '%', a => a.n + '試合');      // 三麻は連対率＝3着回避率なので出さない
    return out;
  }
  function titleCard(K, g, L, X, y, w, h) {
    K.card(X, y, w, h); const A = titles(g, L), rs = Math.min(48, (h - 8) / A.length), y0 = y + (h - rs * A.length) / 2, z = Math.min(14.5, rs * .46), tw = 88, sw = Math.max(...A.map(a => K.wid(a.s, 9.5, false))), vw = Math.max(...A.map(a => K.wid(a.v, z * 1.08)));
    A.forEach((a, i) => { const t = y0 + i * rs, m = t + rs / 2, bh = Math.min(23, rs * .7); if (i) K.box(X + 10, t - .5, w - 20, 1, LINE); K.rr(X + 12, m - bh / 2, tw, bh, 4, '#FBF1D3'); K.T(a.t, X + 12 + tw / 2, m + .3, 11, '#7A5800', 'center'); const nx = X + tw + 24, end = X + w - 14 - vw - 8 - sw - 8, nm = a.all.map(p => K.shown(p)), ln = a.more && nm.every(Boolean) ? nm.join('・') : ''; if (ln && K.wid(ln, 11) <= end - nx) { K.T(ln, nx, m, Math.min(z, z * (end - nx) / K.wid(ln, z)), INK); a.more = -1; } const mo = a.more > 0 ? `ほか${a.more}人` : '', mw = mo ? K.wid(mo, 9, false) + 5 : 0, nw = a.more < 0 ? 0 : K.who(a.p, nx, m, end - nx - mw, z, INK); if (mo) K.T(mo, nx + nw + 5, m + .6, 9, '#8A9794', 'left', false); K.T(a.s, X + w - 22 - vw, m + .6, 9.5, '#8A9794', 'right', false); K.T(a.v, X + w - 14, m, z * 1.08, a.v[0] === '-' ? RED : NAVY, 'right'); });
  }
  // 推移の段: いつも左右に2つ。チーム戦＝チーム｜個人、個人戦＝推移｜個人タイトル（o.side='bar' なら着順の割合）
  const legOf = (K, c, w) => Math.max(...[c.TM ? c.CL : c.L, c.TM ? c.P : null].filter(Boolean).map(l => legRows(K, l, (w - 12) / 2 - 30).length));
  function chartRow(K, g, c, X, y, w, h, o, np) {
    const W2 = (w - 12) / 2, X2 = X + W2 + 12, leg = legOf(K, c, w), b = y + 25, hh = h; K.sec(c.TM ? 'チームスコア推移' : 'スコア推移', X, y); chartCard(K, c.TM ? c.CL : c.L, c.d, X, b, W2, hh, o, leg);
    if (c.TM) { K.sec('個人スコア推移', X2, y); chartCard(K, shades(c.TM.G), c.pd, X2, b, W2, hh, o, leg); } else if (o.side === 'bar') { K.sec('着順の割合', X2, y); barCard(K, c.L, c.R, X2, b, W2, hh, o, np); } else { K.sec('個人タイトル', X2, y); titleCard(K, g, c.L, X2, b, W2, hh); }
  }
  // チーム戦の個人の線: チームの色の濃い・薄いで描く（どのチームの人か、色で分かる）
  const mix = (c, k) => { const v = [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), to = k > 0 ? 255 : 0; return '#' + v.map(q => Math.round(q + (to - q) * Math.abs(k)).toString(16).padStart(2, '0')).join(''); };
  const shades = G => G.flatMap(t => t.mem.map((p, i, a) => ({ ...p, color: mix(t.color, a.length < 2 ? 0 : -.5 + .95 * i / (a.length - 1)) })));
  // 個人成績（列＝人・行＝項目）。今の画像と同じ見た目で、幅いっぱいに
  function statCard(K, L, R, X, y, w, h, o, np, TG) {
    K.card(X, y, w, h); const x = K.x, n = L.length; x.save(); x.beginPath(); x.roundRect(X, y, w, h, 8); x.clip(); const lw = o.lw || (n > 12 ? 62 : 74), cw = (w - lw) / n, nz = K.nameZ(L, cw - 6, 12), vert = !nz, hh = vert ? 62 : Math.min(30, h / (R.length + 1) * 1.1); let rs = (h - hh) / R.length;
    if (TG) { teamBand(K, TG, X, y, w, lw, cw, 'チーム'); y += 20; h -= 20; rs = (h - hh) / R.length; }
    let z = Math.min(12, rs * .56); const mx = z0 => Math.max(...R.flatMap(r => L.map(p => K.wid(r.v[p.k].t, z0)))); while (z > 7 && mx(z) > cw - 4) z -= .25; let lz = Math.min(12.5, rs * .56); while (K.wid('5万点以上', lz) > lw - 13) lz -= .25;
    K.box(X, y, w, hh, K.th); K.T('メンバー', X + 9, y + hh / 2, Math.min(12, lz), '#fff'); K.box(X + lw - 1, y, 1, hh, 'rgba(255,255,255,.85)');
    L.forEach((p, j) => { const cx = X + lw + (j + .5) * cw; if (o.me === p.i) { K.box(X + lw + j * cw, y, cw, hh, OR); K.box(X + lw + j * cw, y + hh, cw, h - hh, '#FFF6EE'); } vert ? K.vname(p, cx, y, hh, 11, '#fff') : K.who(p, cx, y + hh / 2, cw - 6, nz, '#fff', 'center'); });
    R.forEach((r, i) => { const t = y + hh + i * rs, m = t + rs / 2; if (r.big) K.box(X, t, w, rs, '#EEF5F3'); const mini = /^(\d)着$/.exec(r.t); if (mini) { const q = +mini[1] === np ? 4 : +mini[1]; K.rr(X + 9, m - 5.5, 7, 11, 2, MINI[q]); } K.T(r.t, X + (mini ? 20 : 9), m, lz, INK);
      L.forEach((p, j) => { const v = r.v[p.k], cx = X + lw + (j + .5) * cw; if (r.medal && !TG && p.rank < 4 && imgMedal(x, p.rank, cx, m, rs * .43)) return; if (v.best) K.box(X + lw + j * cw, t, cw, rs, '#FBF1D3'); K.T(v.t, cx, m, z, v.best ? '#7A5800' : v.c || INK, 'center', !v.thin || v.best); });
      if (i) K.box(X, t - (r.brk ? 1 : .5), w, r.brk ? 2 : 1, r.brk ? '#ccd8d5' : LINE); }); K.box(X + lw - 1, y + hh, 1, h - hh, '#dfe8e6'); if (TG) { let q = X + lw; TG.forEach((t, i) => { if (i) K.box(q - 1, y, 2, h, '#9FB1AD'); q += cw * t.mem.length; }); } x.restore();
  }
  function sns(g, o = {}) {
    const { L, d } = people(g), R = statRows(g), n = L.length, yk = o.dir === 'yoko', W = yk ? 960 : 540, H = yk ? 540 : 720, HD = yk ? 46 : 64, sc = o.scale || (yk ? 2.5 : 3), M = 16, IW = W - M * 2, B = H - 14, np = g.settings.numPlayers, out = [];
    const MAX = 20, one = n <= MAX, parts = one ? 1 : 1 + Math.ceil(n / MAX), P = i => parts > 1 ? ` ・ ${i}/${parts}枚目` : '';
    const K = kit(W, H, sc, g, o); K.head(HD, P(1), yk); out.push(K.c); let y = HD + 11;
    if (yk) { const w = one ? (n > 10 ? 300 : 340) : 430, full = B - y - 25; if (one) { const rh = Math.min(full - 25 - 12 - 130, Math.max(n * 23, Math.min(n * 44, full * .5))); K.sec('総合順位', M, y); rankCard(K, L, M, y + 25, w, rh, o); const y2 = y + 25 + rh + 12; K.sec('スコア推移', M, y2); chartCard(K, L, d, M, y2 + 25, w, B - y2 - 25, o); const X = M + w + 14; K.sec('個人成績', X, y); statCard(K, L, R, X, y + 25, W - M - X, full, o, np); return out; } K.sec('総合順位', M, y); rankCols(K, L, M, y + 25, w, full, o); K.sec('スコア推移', M + w + 14, y); chartCard(K, L, d, M + w + 14, y + 25, IW - w - 14, full, o); }
    else if (one) { const w = n > 10 ? 214 : 226, rest = B - y - 25 - 12 - 25, rh = Math.max(Math.min(n * 40, 176), Math.min(n * 19, rest - (R.length + 1) * 14.5)); K.sec('総合順位', M, y); rankCard(K, L, M, y + 25, w, rh, o); K.sec('スコア推移', M + w + 12, y); chartCard(K, L, d, M + w + 12, y + 25, IW - w - 12, rh, o); y += 25 + rh + 12; K.sec('個人成績', M, y); statCard(K, L, R, M, y + 25, IW, B - y - 25, o, np); return out; }
    else { const rh = B - y - 25 - 12 - 25 - 190; K.sec('総合順位', M, y); rankCols(K, L, M, y + 25, IW, rh, o); y += 25 + rh + 12; K.sec('スコア推移', M, y); chartCard(K, L, d, M, y + 25, IW, B - y - 25, o); }
    for (let i = 1; i < parts; i++) { const q = kit(W, H, sc, g, o), a = Math.round(n * (i - 1) / (parts - 1)), b = Math.round(n * i / (parts - 1)); q.head(HD, P(i + 1), yk); q.sec(`個人成績（${a + 1}〜${b}位）`, M, HD + 11); statCard(q, L.slice(a, b), R, M, HD + 36, IW, B - HD - 36, o, np); out.push(q.c); } return out;
  }
  // チーム戦の分ける案: 上（横は左）にチーム順位とチームの推移、下（横は右）に個人成績。個人成績はチームごとに帯でまとめ、1行目に個人の順位
  function teamSns(g, o = {}) {
    const { L } = people(g), R0 = statRows(g), { G, d } = teams(g, L, R0), Q = G.filter(t => !t.none), P = G.flatMap(t => t.mem), yk = o.dir === 'yoko', W = yk ? 960 : 540, H = yk ? 540 : 720, HD = yk ? 46 : 64, sc = o.scale || (yk ? 2.5 : 3), M = 16, IW = W - M * 2, B = H - 14, np = g.settings.numPlayers, K = kit(W, H, sc, g, o), rk = { t: '個人順位', v: [] }; P.forEach(p => { rk.v[p.k] = { t: p.rank + '位', c: '', best: p.rank === 1 }; }); const R = [rk, ...R0]; K.head(HD, '', yk); let y = HD + 11;
    const w = yk ? 320 : 236, m = Q.length, full = B - y - 25, rh = yk ? Math.min(full * .55, Math.max(m * 30, Math.min(m * 62, full * .46))) : Math.max(132, Math.min(m * 58, 190));
    K.sec('チーム順位', M, y); teamRank(K, Q, M, y + 25, w, rh); if (yk) { const y2 = y + 25 + rh + 12; K.sec('チームスコア推移', M, y2); chartCard(K, Q, d, M, y2 + 25, w, B - y2 - 25, o); const X = M + w + 14; K.sec('個人成績', X, y); statCard(K, P, R, X, y + 25, W - M - X, full, o, np, G); }
    else { K.sec('チームスコア推移', M + w + 12, y); chartCard(K, Q, d, M + w + 12, y + 25, IW - w - 12, rh, o); y += 25 + rh + 12; K.sec('個人成績', M, y); statCard(K, P, R, M, y + 25, IW, B - y - 25, o, np, G); } return [K.c];
  }
  function teamRank(K, Q, X, y, w, h) {
    K.card(X, y, w, h); const rs = (h - 8) / Q.length, sub = rs >= 34, z = Math.min(15, rs * (sub ? .34 : .5)), sw = Math.max(...Q.map(t => K.wid(sg(t.tot), z * 1.1))) + K.wid('pts', z * .75) + 2;
    Q.forEach((t, k) => { const a = y + 4 + k * rs, m = a + rs / 2, r = Math.min(16, rs * .4), cx = X + 12 + r; K.rr(X + 4, a + 3, 4, rs - 6, 2, t.color); if (k) K.box(X + 10, a - .5, w - 20, 1, LINE); if (t.rank > 3 || !imgMedal(K.x, t.rank, cx, m, r)) { K.x.beginPath(); K.x.arc(cx, m, r * .94, 0, 7); K.x.fillStyle = '#e4eae8'; K.x.fill(); K.T(String(t.rank), cx, m + .5, Math.min(12, r * .95), '#5F6E6B', 'center'); }
      const nx = cx + r + 7, mw = X + w - 10 - sw - nx - 5; K.who(t, nx, sub ? m - 7 : m, mw, z, INK); if (sub) { const f = t.mem.map(p => K.shown(p)).filter(Boolean), rest = t.mem.length - f.length, [v, q] = K.fit(f.join('・') + (rest ? (f.length ? ` ほか${rest}人` : `${rest}人`) : ''), mw, 9.5, 7.5); K.T(v, nx, m + 9, q, '#7E8E8B', 'left', false); }
      const pw = K.wid('pts', z * .75); K.T('pts', X + w - 10, m + .8, z * .75, colr(t.tot), 'right'); K.T(sg(t.tot), X + w - 11 - pw, m, z * 1.1, colr(t.tot), 'right'); });
  }
  function rankCols(K, L, X, y, w, h, o) { const k = Math.min(4, Math.ceil(L.length / Math.floor(h / 19))), m = Math.ceil(L.length / k), cw = (w - (k - 1) * 8) / k; for (let i = 0; i < k; i++) { const q = L.slice(i * m, (i + 1) * m); if (q.length) rankCard(K, q, X + i * (cw + 8), y, cw, (h - 8) * q.length / m + 8, o); } }

  // 順位と成績を1つにまとめた表（行＝人）。横は1段に全項目、縦は1人を2段（上＝着順と率・下＝点数と記録）に
  function allCard(K, L, R, X, y, w, h, o, np, two) {
    const x = K.x, S = R.filter(r => r.t !== 'スコア'), cut = S.findIndex(r => r.t === 'ラス回避') + 1, T1 = two ? [S.slice(0, cut), S.slice(cut)] : [S], C = Math.max(...T1.map(t => t.length)), hh = two ? 36 : 25, rs = (h - hh) / L.length, big = Math.min(10.8, rs * (two ? .34 : .46));
    const tm = L.some(p => p.team), LS = L.filter(p => !p.none); const short = { '5万点以上': '5万点〜' }, md = Math.min(26, rs * (two ? .6 : .86)), sw = Math.max(...LS.map(p => K.wid(sg(p.tot), big))), n0 = X + 8 + md + (tm ? 9 : 13), nw = Math.min(two ? 66 : 96, Math.max(...L.map(p => K.shown(p) ? K.wid(K.shown(p), big) : 40)) + 4), sx = n0 + nw + 6 + sw, gx = sx + 7, cw = (X + w - 3 - gx) / C;
    let z = Math.min(12, rs * (two ? .27 : .46)); while (z > 6.5 && Math.max(...S.flatMap(r => L.map(p => p.none ? 0 : K.wid(r.v[p.k].t, z)))) > cw - 3) z -= .25; let lz = 9.5; while (lz > 6 && Math.max(...S.map(r => K.wid(short[r.t] || r.t, lz))) > cw - 2) lz -= .25;
    K.card(X, y, w, h); x.save(); x.beginPath(); x.roundRect(X, y, w, h, 8); x.clip(); K.box(X, y, w, hh, K.th); if (two) K.box(gx, y + hh / 2, X + w - gx, hh / 2, 'rgba(0,0,0,.16)'); K.T(tm ? 'チーム・メンバー' : 'メンバー', X + 9, y + hh / 2, tm ? 9 : 10, '#fff'); K.T('スコア', sx, y + hh / 2, 10, '#fff', 'right'); const tier = two ? 2 : 1, hy = i => y + (i + .5) * hh / tier;
    T1.forEach((t, i) => t.forEach((q, j) => { const cx = gx + (j + .5) * cw, mm = /^(\d)着$/.exec(q.t); if (mm) { const v = TAG[+mm[1] === np ? 4 : +mm[1]], bw = Math.min(26, cw - 3); K.rr(cx - bw / 2, hy(i) - 7, bw, 14, 3.5, v[0]); K.T(q.t, cx, hy(i) + .3, Math.min(9.5, lz + 1), v[1], 'center'); } else K.T(short[q.t] || q.t, cx, hy(i), lz, '#fff', 'center'); }));
    L.forEach((p, k) => { const t = y + hh + k * rs, m = t + rs / 2, me = o.me === p.i; if (p.team) { K.box(X, t, w, rs, '#fff'); x.globalAlpha = .15; K.box(X, t, w, rs, p.color); x.globalAlpha = 1; K.box(X, t, 5, rs, p.color); } else if (me) { K.box(X, t, w, rs, '#FFF1E6'); K.box(X, t, tm ? 5 : 3, rs, tm ? p.tc : OR); } else if (tm) K.box(X, t, 5, rs, p.tc); else if (k % 2 && !two) K.box(X, t, w, rs, '#FAFCFB'); if (two && !p.team) K.box(gx, t + rs / 2, X + w - gx, rs / 2, me ? '#FFE8D6' : '#EFF5F3'); if (k) K.box(X, t - .5, w, 1, two ? '#DDE6E3' : LINE); const cx = X + 7 + md / 2; if (p.none) return K.T(p.nm, n0, m, big * .85, '#5F6E6B');
      if ((tm && !p.team) || p.rank > 3 || !imgMedal(x, p.rank, cx, m, md / 2)) { x.beginPath(); x.arc(cx, m, md * .46, 0, 7); x.fillStyle = '#e4eae8'; x.fill(); K.T(String(p.rank), cx, m + .4, Math.min(11, md * .48), '#5F6E6B', 'center'); }
      const tag = me && rs > 30, ny = tag ? m - 6.5 : m; if (!tm) { x.beginPath(); x.arc(n0 - 6.5, ny, 3.2, 0, 7); x.fillStyle = p.color; x.fill(); } const nmw = K.who(p, n0, ny, nw, big, INK); if (me && !tag && n0 + nmw + 28 < sx - K.wid(sg(p.tot), big)) { K.rr(n0 + nmw + 3, m - 5.5, 23, 11, 3, OR); K.T('わたし', n0 + nmw + 14.5, m + .2, 6.6, '#fff', 'center'); } if (tag) { K.rr(n0, m + 3, 27, 12.5, 3.5, OR); K.T('わたし', n0 + 13.5, m + 9.4, 7.6, '#fff', 'center'); } K.T(sg(p.tot), sx, m, big, colr(p.tot), 'right');
      T1.forEach((q, i) => q.forEach((v0, j) => { const v = v0.v[p.k], c = gx + (j + .5) * cw, my = two ? t + rs * (i ? .75 : .25) : m, bh = Math.min(two ? rs * .42 : rs * .74, 22); if (v.best) K.rr(c - cw / 2 + 1, my - bh / 2, cw - 2, bh, 3, me ? '#FFE08A' : '#FBF1D3'); K.T(v.t, c, my + .3, z, v.best ? '#7A5800' : v.c || INK, 'center', !v.thin || v.best); })); });
    T1.forEach((q, i) => q.forEach((v, j) => { if (!two && j && v.brk || !two && j === cut) K.box(gx + j * cw - .5, y + hh, 1, h - hh, '#ccd8d5'); })); K.box(gx - .5, y + hh, 1, h - hh, '#ccd8d5'); x.restore();
  }
  // 横: 1920×1080（16:9）。人が多くて入り切らないときは、字を小さくせず下に伸ばす
  function table(g, o = {}) {
    if (o.dir !== 'yoko') return tall(g, { ...o, results: false });
    const A = people(g), R = statRows(g), TM = isTeam(g) ? teams(g, A.L, R) : null, L = TM ? TM.G.flatMap(t => [t, ...t.mem]) : A.L, ctx = { TM, CL: TM ? TM.G.filter(t => t.values) : L, L, P: A.L, R, d: TM ? TM.d : A.d, pd: A.d }, W = 960, HD = 46, M = 14, IW = W - M * 2, np = g.settings.numPlayers, n = L.length, leg = legOf(kit(10, 10, 1, g, o), ctx, IW);
    const cmin = Math.max(130 + leg * 16, !TM && o.side === 'bar' ? 34 + n * 14 : 0), fix = HD + 10 + 25 + 25 + 12 + 25 + 13, rs = Math.max(22, Math.min(46, (540 - fix - Math.max(cmin, 165)) / n)), H = Math.max(540, fix + n * rs + cmin), sc = o.scale || Math.min(2.5, 8000 / H), K = kit(W, H, sc, g, o); K.head(HD, '', true);
    const y = HD + 10, th = 25 + n * rs; K.sec('順位と成績', M, y); allCard(K, L, R, M, y + 25, IW, th, o, np, false); const y2 = y + 25 + th + 12; chartRow(K, g, ctx, M, y2, IW, H - 13 - y2 - 25, o, np); return [K.c];
  }

  // 試合ごとの結果（列＝人・行＝試合）。順位の札を、マスの左の端に縦長で立ててスコアと同じ行に置く＝1試合が1段で済む。TG＝チームごとのまとまり
  function cellsOf(g) { const s = g.settings; return g.rounds.map(r => { const mem = roundMembers(r, s), rk = rankGroups((r.points || r.scores).slice(0, mem.length)), q = {}; mem.forEach((m, k) => { q[m] = { v: r.scores[k], r: Math.floor(rk[k].start) + 1, p: r.points ? r.points[k] : null }; }); return q; }); }
  const IDX = 36, SUM = 26;
  function resultCard(K, g, P, X, y, w, RH, o, TG, IDX = 36, from = 0, to = g.rounds.length) {
    const x = K.x, n = P.length, CA = cellsOf(g), C = CA.slice(from, to), N = C.length, end = to === CA.length, cw = (w - IDX) / n, x0 = X + IDX, all = CA.flatMap(q => Object.values(q)), nz = K.nameZ(P, cw - 6, 12), hh = nz ? 26 : 74, top = TG ? 20 : 0, h = top + hh + N * RH + (end ? SUM : 0); let z = Math.min(12, RH < 20 ? RH * .68 : Math.max(12.5, RH * .58)) + .25, sw, tw, pw, gp;
    do { z -= .25; tw = z * (z < 10 ? .72 : .88); gp = z * .3; sw = Math.max(...all.map(v => K.wid(sg(v.v), z)), ...P.map(p => K.wid(sg(p.tot), z) - tw)); } while (z > 5.5 && tw + gp + sw + 3 > cw); pw = K.wid('-88,888', z * .78, false) + 8; const pts = all.some(v => v.p != null) && tw + gp + sw + pw + 8 <= cw, body = tw + gp + sw + (pts ? pw : 0);
    K.card(X, y, w, h); x.save(); x.beginPath(); x.roundRect(X, y, w, h, 8); x.clip(); if (TG) teamBand(K, TG, X, y, w, IDX, cw, ''); let t0 = y + top; K.box(X, t0, w, hh, K.th); K.T('試合', X + IDX / 2, t0 + hh / 2, Math.min(10.5, IDX * .38), '#fff', 'center');
    P.forEach((p, j) => { const a = x0 + j * cw; nz ? K.who(p, a + cw / 2, t0 + hh / 2, cw - 6, nz, '#fff', 'center') : K.vname(p, a + cw / 2, t0, hh, Math.min(11.5, Math.max(9, z * 1.25)), '#fff'); }); t0 += hh;
    C.forEach((q, i) => { const t = t0 + i * RH, m = t + RH / 2; if (i % 2) K.box(x0, t, w - IDX, RH, '#FAFCFB'); K.T(String(from + i + 1), X + IDX / 2, m, Math.min(12, IDX * .42, RH * (RH < 20 ? .66 : .55)), INK, 'center'); K.box(X, t + RH - .5, w, 1, (from + i + 1) % 5 ? LINE : '#ccd8d5');
      P.forEach((p, j) => { const v = q[p.i]; if (!v) return; const l = x0 + j * cw + (cw - body) / 2, th = Math.min(RH - (RH < 18 ? 2 : 4), 22); K.tag(v.r, l, m - th / 2, tw, th, z * .78); K.T(sg(v.v), l + tw + gp + sw, m + .3, z, colr(v.v), 'right'); if (pts && v.p != null) K.T(Number(v.p).toLocaleString(), l + body, m + .8, z * .78, '#8A9794', 'right', false); }); });
    for (let j = 0; j < n; j++) K.box(x0 + j * cw - .5, t0, 1, N * RH + (end ? SUM : 0), j ? '#EDF2F0' : '#dfe8e6'); const t = t0 + N * RH; if (end) { K.box(X, t, w, SUM, '#EEF5F3'); K.box(X, t - 1, w, 2, '#ccd8d5'); K.T('合計', X + IDX / 2, t + SUM / 2, 10.5, INK, 'center'); P.forEach((p, j) => K.T(sg(p.tot), x0 + (j + .5) * cw, t + SUM / 2, Math.min(z, z * (cw - 3) / K.wid(sg(p.tot), z)), colr(p.tot), 'center')); }
    if (TG) { let q = x0; TG.forEach((v, k) => { if (k) K.box(q - 1, y, 2, h, '#9FB1AD'); q += cw * v.mem.length; }); } x.restore(); return h;
  }
  function teamBand(K, TG, X, y, w, lw, cw, label) { K.box(X, y, w, 20, '#5f6e6b'); if (label) K.T(label, X + 9, y + 10, 10.5, '#fff'); let q = X + lw; TG.forEach(t => { const tw = cw * t.mem.length; K.box(q, y, tw, 20, t.color); K.who({ team: true, nm: t.none ? t.nm : `${t.rank}位 ${t.nm}${label === 'チーム' ? '　' + sg(t.tot) : ''}` }, q + tw / 2, y + 10, tw - 8, 11.5, '#fff', 'center'); q += tw; }); }
  // 縦: 横の画像の幅（960）と字の大きさのまま、下へ 順位と成績 → スコア推移 → 試合結果 と積む。1280（3:4）までは行の高さで埋め、足りなければ下に伸ばす。人が多いときは幅も広げる
  // 試合結果の折り返し方: 横に k 個ならべたときの字の大きさ（画像の幅に対して）を比べ、いちばん大きくなるものを選ぶ。空きマスは詰めない（1行＝1試合のまま。2026-12-22 ユーザーの判断）
  // N=この画像に載せる試合の数、fix(W)=試合の行のほかに要る高さ。返す pt は、スマホの幅（390）で見たときの試合結果の字の大きさ
  function foldOf(N, n, base, fix, maxW = 1440, lw = 74) {
    const idx = 12 + String(N).length * 6, zOf = (c, rh) => Math.min(12, rh < 20 ? rh * .68 : Math.max(12.5, rh * .58), (c - 3) / 4), mk = (W, k, RH, z) => ({ W, k, RH, idx, z, pt: z * 390 / W });
    if (fix(base) + N * 20 <= base * 4 / 3) return mk(base, 1, 0, zOf((base - 28 - lw) / n, 20)); let best = null;
    for (let k = 1; k <= 6; k++) for (let cw = 28; cw <= 60; cw += 2) { const W = Math.max(base > 960 ? 960 : base, 28 + 12 * (k - 1) + k * (idx + n * cw)); if (W > Math.max(maxW, base)) continue; const c = ((W - 28 - 12 * (k - 1)) / k - idx) / n, RH = Math.min(24, (W * 4 / 3 - fix(W)) / Math.ceil(N / k)), ok = RH >= 10.5, rh = Math.max(10.5, RH), z = zOf(c, rh), H = fix(W) + rh * Math.ceil(N / k), sc = (ok ? 100 : 0) + z / Math.max(W, H * .75) * 1000; if (!best || sc > best.sc * 1.0001) best = { sc, ...mk(W, k, rh, z) }; }
    return best;
  }
  function fold(g, n, tm, rowsTop, res) { const base = Math.max(960, 28 + 74 + n * 46); return res ? foldOf(g.rounds.length, n, base, W => 480 + rowsTop * 18 + Math.ceil(n * 70 / (W / 2 - 40)) * 16 + (tm ? 40 : 0)) : { W: base, k: 1 }; }
  function tall(g, o = {}) {
    const A = people(g), R = statRows(g), TM = isTeam(g) ? teams(g, A.L, R) : null, L = TM ? TM.G.flatMap(t => [t, ...t.mem]) : A.L, P = TM ? TM.G.flatMap(t => t.mem) : A.L, CL = TM ? TM.G.filter(t => t.values) : L, d = TM ? TM.d : A.d, M = 14, n = P.length, F = fold(g, n, !!TM, !!o.flip ? 21 : TM ? L.length * 1.3 : L.length * 1.3, o.results !== false), W = F.W, k = F.k, IW = W - M * 2, HD = 52, N = g.rounds.length, np = g.settings.numPlayers, res = o.results !== false;
    // o.flip＝成績の表を、名前＝列・項目＝行に（下の試合結果と、同じ人が同じ列にそろう）
    const flip = !!o.flip, lw = flip ? 74 : IDX, m0 = kit(10, 10, 1, g, o), nm = m0.nameZ(P, (IW - lw) / P.length - 6, 12) ? 26 : 74, band = TM ? 20 : 0, ctx = { TM, CL, L, P, R, d, pd: A.d }, leg = legOf(m0, ctx, IW), S = !flip ? null : [{ t: TM ? '個人順位' : '総合順位', medal: true, big: true, v: P.reduce((a, p) => (a[p.k] = { t: p.rank + '位', c: '' }, a), []) }, { ...R.find(q => q.t === 'スコア'), brk: false, big: true }, ...R.filter(q => q.t !== 'スコア').map((q, i) => ({ ...q, brk: q.brk || i === 0 || q.t === '素点' }))];
    const bw = (IW - 12 * (k - 1)) / k, idx = k > 1 ? F.idx : lw, nmB = m0.nameZ(P, (bw - idx) / n - 6, 12) ? 26 : 74, rows = Math.ceil(N / k), need = t => { const rs = flip ? 18 + 7 * t : 24 + 18 * t, RH = F.RH || 20 + 16 * t, ch = Math.max(160 + 56 * t + leg * 16, !TM && o.side === 'bar' ? 34 + n * 14 : 0), th = flip ? band + nm + S.length * rs : 25 + L.length * rs; return { RH, ch, th, H: HD + 11 + 25 + th + 12 + 25 + ch + (res ? 12 + 25 + band + nmB + rows * RH + SUM : 0) + 14 }; };
    let t = 1; while (t > 0 && need(t).H > W * 4 / 3) t = Math.max(0, t - .02); if (F.RH && t === 0) while (F.RH > 10.5 && need(0).H > W * 4 / 3) F.RH -= .25; const { RH, ch, th, H } = need(t), sc = o.scale || Math.min(2.25, 8000 / Math.max(W, H), Math.sqrt(16e6 / (W * H))), K = kit(W, H, sc, g, o); K.head(HD, '', true); let y = HD + 11;
    K.sec('順位と成績', M, y); flip ? statCard(K, P, S, M, y + 25, IW, th, { ...o, lw }, np, TM && TM.G) : allCard(K, L, R, M, y + 25, IW, th, o, np, false); y += 25 + th + 12;
    chartRow(K, g, ctx, M, y, IW, ch, o, np);
    y += 25 + ch + 12; if (res) { K.sec('試合結果', M, y); for (let i = 0; i < k; i++) if (i * rows < N) resultCard(K, g, P, M + i * (bw + 12), y + 25, bw, RH, o, TM && TM.G, idx, i * rows, Math.min(N, (i + 1) * rows)); } K.c.layout = 'x' + k; return [K.c];
  }
  const sheetFold = (N, n, tm) => foldOf(N, n, Math.max(720, 28 + 40 + n * 44), () => 52 + 11 + 25 + 60 + SUM + 14 + (tm ? 20 : 0), 1300, 36);
  // 試合結果だけの画像。Canvas の配列。pages を渡さなければ、字が読める大きさ（pt 3.4 以上）になるまで枚数を分ける（4枚まで）
  function data(g, o = {}) {
    const { L } = people(g), TM = isTeam(g) ? teams(g, L, statRows(g)) : null, P = TM ? TM.G.flatMap(t => t.mem) : L, n = P.length, N = g.rounds.length, pg = o.pages || advise(g).pages - 1, per = Math.ceil(N / pg), out = [];
    for (let a = 0; a < pg; a++) { const from = a * per, to = Math.min(N, from + per), F = sheetFold(per, n, !!TM), { W, k } = F, idx = k > 1 || F.RH ? Math.max(F.idx, 26) : 36, bw = (W - 28 - 12 * (k - 1)) / k, rows = Math.ceil(per / k), hh = kit(10, 10, 1, g, o).nameZ(P, (bw - idx) / n - 6, 12) ? 26 : 74, top = 52 + 36 + (TM ? 20 : 0) + hh, RH = F.RH || Math.min(34, Math.max(20, (W * .9 - top - SUM - 14) / per)), H = top + rows * RH + SUM + 14, K = kit(W, H, o.scale || Math.min(2.5, 8000 / H), g, o); K.head(52, pg > 1 ? ` ・ ${a + 1}/${pg}枚目` : '', true); K.sec(pg > 1 ? `試合結果（${from + 1}〜${to}試合目）` : '試合結果', 14, 63);
      for (let i = 0; i < k; i++) if (from + i * rows < to) resultCard(K, g, P, 14 + i * (bw + 12), 88, bw, RH, o, TM && TM.G, idx, from + i * rows, Math.min(to, from + (i + 1) * rows)); K.c.pt = F.pt; out.push(K.c); } return out;
  }
  function sheetPages(N, n, tm) { const f = p => sheetFold(Math.ceil(N / p), n, tm).pt; let b = 1; for (let p = 2; p <= 4 && f(b) < 3.4; p++) if (f(p) > f(b) * 1.1) b = p; return b; }
  // おすすめ: 1枚にまとめたとき、試合結果の字が 3.3pt 以上（スマホの幅で）なら「1枚」。小さく、分ければ2割以上大きくなるなら「試合結果は別の画像」。
  // 試合が増えて「分ける」になったら、それより多い試合数では「1枚」に戻さない（10試合ごとに下から見る）
  function advise(g) {
    const n = playedFlags(g).filter(Boolean).length, N = g.rounds.length, tm = isTeam(g), base = Math.max(960, 102 + n * 46), at = M => { const pg = sheetPages(M, n, tm); return { one: foldOf(M, n, base, W => 480 + 21 * 18 + Math.ceil(n * 70 / (W / 2 - 40)) * 16 + (tm ? 40 : 0)).pt, split: sheetFold(Math.ceil(M / pg), n, tm).pt, pg }; };
    let sp = false, pg = 1; for (let M = 10; M < N + 10; M += 10) { const v = at(Math.min(M, N)); if (v.one < 3.3 && v.split >= v.one * 1.2) sp = true; pg = Math.max(pg, v.pg); } const v = at(N); return { rec: sp ? 'split' : 'one', one: v.one, split: sheetFold(Math.ceil(N / pg), n, tm).pt, pages: 1 + pg };
  }
  window.MJShare = { sns, table, tall, teamSns, data, advise };
})();

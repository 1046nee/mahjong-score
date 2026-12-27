/* 結果をまとめた画像。設計は docs/share-image.md。index.html の計算・表・字（rankCountHtml・chartData・imgFont）をそのまま使い、並べ方だけを決める。画像を作るときに読み込む
   MJShare.tall(g, o)  → 縦。順位と成績（1人1行）・推移・個人タイトル・試合結果。1枚か、字が小さくなりすぎるときは2枚（1枚目＝順位と成績・推移／2枚目＝試合結果）。o.results=false で試合結果なし・o.pages で枚数を決める
   返り値は Canvas の配列 */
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
  // 折り返し: 行の頭に置かない字と、字の種類の変わり目（ひらがな→漢字・英字の終わりなど）で折りやすくする点
  const NOHEAD = /^[ーｰ〜～、。・,.!?！？）)」』】ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮ]$/, kind = c => /[ぁ-ん]/.test(c) ? 'h' : /[ァ-ヶーｰ]/.test(c) ? 'k' : /[一-龠々]/.test(c) ? 'j' : /\s/.test(c) ? 's' : 'l';
  const cutOK = (a, b) => { const p = kind(a), q = kind(b); return p === 's' || q === 's' ? .5 : p === q ? (p === 'l' ? -.6 : 0) : p === 'h' || p === 'l' || q === 'l' || q === 'k' ? .35 : .25; };
  function kit(W, H, sc, g, o) {
    const c = document.createElement('canvas'); c.width = Math.round(W * sc); c.height = Math.round(H * sc); const x = c.getContext('2d'); x.scale(sc, sc); x.textBaseline = 'middle'; const th = imgThemeColor(g.settings), s = g.settings;
    const box = (a, b, w, h, f) => { x.fillStyle = f; x.fillRect(a, b, w, h); }, rr = (a, b, w, h, r, f) => { x.beginPath(); x.roundRect(a, b, w, h, r); x.fillStyle = f; x.fill(); };
    const T = (t, a, b, z, col, al, bold = true) => { x.font = imgFont(z, bold); x.fillStyle = col; x.textAlign = al || 'left'; x.fillText(t, a, b); x.textAlign = 'left'; }, wid = (t, z, bold = true) => { x.font = imgFont(z, bold); return x.measureText(t).width; };
    const fit = (t, mw, z, min) => { while (z > min && wid(t, z) > mw) z -= .5; if (wid(t, z) > mw) { const a = imgGraphemes(t); while (a.length > 1 && wid(a.join('') + '…', z) > mw) a.pop(); t = a.join('') + '…'; } return [t, z]; };
    const shown = p => p.nm;
    const who = (p, a, b, mw, z, col, al) => { const [v, q] = fit(p.nm, mw, z, Math.min(z, 4.6)); T(v, a, b, q, col, al); return wid(v, q); };
    // 長い名前は、縮める前に折り返す: 幅 mw・高さ mh に入る形（1〜rows 行）のうち、字がいちばん大きくなるもの。それでも小さすぎる時だけ「…」。a＝左の端（al='center' なら真ん中）・b＝縦の真ん中
    const split = (t, mw, z, rows) => { const R = ['']; for (const ch of imgGraphemes(t)) { const u = R.length - 1; if (R[u] && wid(R[u] + ch, z) > mw && !NOHEAD.test(ch)) R.push(ch.trim()); else R[u] += ch; } return R.length <= rows && R.every(v => wid(v, z) <= mw) ? R : null; };
    const wrap = (nm, a, b, mw, mh, z, col, al, rows = 3) => { const LH = 1.14; for (let q = z; q >= 6; q -= .25) { const R = split(nm, mw, q, Math.min(rows, Math.max(1, Math.floor(mh / (q * LH))))); if (!R) continue; if (R.length === 2) { const A = imgGraphemes(nm); let best = 9; for (let i = 1; i < A.length; i++) { const u = A.slice(0, i).join('').trim(), v = A.slice(i).join('').trim(), a1 = wid(u, q), a2 = wid(v, q); if (!u || !v || a1 > mw || a2 > mw || NOHEAD.test(A[i])) continue; const c = Math.abs(a1 - a2) / (a1 + a2) - cutOK(A[i - 1], A[i]); if (c < best) { best = c; R[0] = u; R[1] = v; } } } R.forEach((v, i) => T(v, a, b + (i - (R.length - 1) / 2) * q * LH, q, col, al)); return Math.max(...R.map(v => wid(v, q))); } return who({ nm }, a, b, mw, 6, col, al); };
    const card = (a, b, w, h) => { x.save(); x.shadowColor = 'rgba(0,0,0,.10)'; x.shadowBlur = 5 * sc; x.shadowOffsetY = 1.5 * sc; rr(a, b, w, h, 8, '#fff'); x.restore(); };
    const sec = (t, a, b) => { box(a, b + 3, 4, 15, th); T(t, a + 11, b + 11, 14.5, INK); return 25; };
    const tag = (r, a, b, w, h, z) => { const last = s.numPlayers === 3 ? 3 : 4, q = TAG[r === last ? 4 : Math.min(r, 4)]; rr(a, b, w, h, Math.min(3, w * .22), q[0]); T(String(r), a + w / 2, b + h / 2 + .4, z, q[1], 'center'); };
    const head = (HD, part, wide) => { box(0, 0, W, H, BG); box(0, 0, W, HD, th); const sub = `${g.createdAt ? fmtDate(g.createdAt) + ' ・ ' : ''}全${g.rounds.length}試合 ・ ${s.numPlayers === 3 ? '三麻' : '四麻'}・${s.teamMode && s.teams ? 'チーム戦' : '個人戦'}${part || ''}`, X = 18, t = o.title === false ? '' : g.name || ''; T('majasco.jp', W - X, HD / 2 + 1, 15, 'rgba(255,255,255,.92)', 'right'); if (!t) return T(sub, X, HD / 2, 14, '#fff'); const [v, z] = fit(t, W * (wide ? .45 : .7), 21, 13); if (wide) { T(v, X, HD / 2, z, '#fff'); T(sub, X + wid(v, z) + 16, HD / 2 + 2, 12, 'rgba(255,255,255,.9)', 'left', false); } else { T(v, X, HD * .40, z, '#fff'); T(sub, X, HD * .73, 11.5, 'rgba(255,255,255,.9)', 'left', false); } };
    // 見出しの名前: 大きさは真ん中の人にそろえ、長い名前だけ縮め、それでも長ければ「…」。3割より多い人が入らないときだけ全員を縦書きに（0 を返す）
    const nameZ = (L, mw, z) => { const f = L.map(p => { const t = shown(p); return Math.min(z, z * mw / wid(t, z)); }).sort((a, b) => a - b); return f[Math.floor(f.length * .3)] < 4.8 ? 0 : f[Math.floor(f.length / 2)]; };
    const vname = (p, cx, y, h, z, col) => { const t = shown(p), A = imgGraphemes(t).slice(0, 8), q = Math.min(z, (h - 6) / A.length); A.forEach((ch, j) => { const yy = y + h / 2 + (j - (A.length - 1) / 2) * q; if (/[ーｰ\-〜~]/.test(ch)) { x.save(); x.translate(cx, yy); x.rotate(Math.PI / 2); T(ch, 0, 0, q, col, 'center'); x.restore(); } else T(ch, cx, yy, q, col, 'center'); }); };
    return { c, x, th, box, rr, T, wid, fit, shown, who, wrap, card, sec, tag, head, vname, nameZ };
  }

  function chartCard(K, L, d, X, y, w, h, o, leg = 0) {
    K.card(X, y, w, h); const x = K.x, h0 = h; h -= leg ? leg * 16 + 4 : 0; const l = X + 40, r = X + w - 14, t = y + 14, b = y + h - 24, px = i => l + (r - l) * i / d.R, py = v => t + (b - t) * (d.max - v) / (d.max - d.min);
    d.gridVals.forEach(v => { x.strokeStyle = v ? '#DDE4E2' : '#7F8F8B'; x.lineWidth = v ? 1 : 1.2; x.setLineDash(v ? [] : [4, 4]); x.beginPath(); x.moveTo(l, py(v)); x.lineTo(r, py(v)); x.stroke(); x.setLineDash([]); K.T((v > 0 ? '+' : '') + v, l - 5, py(v), 9.5, '#5F6E6B', 'right'); });
    chartXTicks(d.R, Math.floor(w / 28)).forEach(i => K.T(String(i), px(i), b + 12, 9.5, '#5F6E6B', 'center'));
    [...L].sort((p, q) => (p.i === o.me) - (q.i === o.me)).forEach(p => { x.strokeStyle = p.color; x.lineWidth = p.i === o.me ? 4 : L.length > 10 ? 1.8 : 2.6; x.lineJoin = x.lineCap = 'round'; x.beginPath(); p.values.forEach((v, i) => i ? x.lineTo(px(i), py(v)) : x.moveTo(px(i), py(v))); x.stroke(); });
    if (leg) { const z = 11, R = legRows(K, L, w - 30, z); R.forEach((q, i) => { let u = X + 16; const m = y + h + 4 + i * 16; q.forEach(([p, tw]) => { x.beginPath(); x.arc(u + 4, m, 4, 0, 7); x.fillStyle = p.color; x.fill(); K.who(p, u + 12, m, tw, z, INK); u += tw + 26; }); }); }
  }
  const legRows = (K, L, w, z = 11) => { const R = [[]]; let u = 0; L.forEach(p => { const t = K.shown(p), tw = Math.min(w - 12, K.wid(t, z)), f = tw + 26; if (u && u + f - 14 > w) { R.push([]); u = 0; } R[R.length - 1].push([p, tw]); u += f; }); return R; };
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
    A.forEach((a, i) => { const t = y0 + i * rs, m = t + rs / 2, bh = Math.min(23, rs * .7); if (i) K.box(X + 10, t - .5, w - 20, 1, LINE); K.rr(X + 12, m - bh / 2, tw, bh, 4, '#FBF1D3'); K.T(a.t, X + 12 + tw / 2, m + .3, 11, '#7A5800', 'center'); const nx = X + tw + 24, end = X + w - 14 - vw - 8 - sw - 8, nm = a.all.map(p => K.shown(p)), ln = a.more ? nm.join('・') : ''; if (ln && K.wid(ln, 11) <= end - nx) { K.T(ln, nx, m, Math.min(z, z * (end - nx) / K.wid(ln, z)), INK); a.more = -1; } const mo = a.more > 0 ? `ほか${a.more}人` : '', mw = mo ? K.wid(mo, 9, false) + 5 : 0, nw = a.more < 0 ? 0 : K.who(a.p, nx, m, end - nx - mw, z, INK); if (mo) K.T(mo, nx + nw + 5, m + .6, 9, '#8A9794', 'left', false); K.T(a.s, X + w - 22 - vw, m + .6, 9.5, '#8A9794', 'right', false); K.T(a.v, X + w - 14, m, z * 1.08, a.v[0] === '-' ? RED : NAVY, 'right'); });
  }
  // 推移の段: いつも左右に2つ。チーム戦＝チーム｜個人、個人戦＝推移｜個人タイトル
  const legOf = (K, c, w) => Math.max(...[c.TM ? c.CL : c.L, c.TM ? c.P : null].filter(Boolean).map(l => legRows(K, l, (w - 12) / 2 - 30).length));
  function chartRow(K, g, c, X, y, w, h, o, np) {
    const W2 = (w - 12) / 2, X2 = X + W2 + 12, leg = legOf(K, c, w), b = y + 25, hh = h; K.sec(c.TM ? 'チームスコア推移' : 'スコア推移', X, y); chartCard(K, c.TM ? c.CL : c.L, c.d, X, b, W2, hh, o, leg);
    if (c.TM) { K.sec('個人スコア推移', X2, y); chartCard(K, shades(c.TM.G), c.pd, X2, b, W2, hh, o, leg); } else { K.sec('個人タイトル', X2, y); titleCard(K, g, c.L, X2, b, W2, hh); }
  }
  // チーム戦の個人の線: チームの色の濃い・薄いで描く（どのチームの人か、色で分かる）
  const mix = (c, k) => { const v = [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), to = k > 0 ? 255 : 0; return '#' + v.map(q => Math.round(q + (to - q) * Math.abs(k)).toString(16).padStart(2, '0')).join(''); };
  const shades = G => G.flatMap(t => t.mem.map((p, i, a) => ({ ...p, color: mix(t.color, a.length < 2 ? 0 : -.5 + .95 * i / (a.length - 1)) })));
  const TNW = 106, unitOf = (K, L) => { const u = L.some(p => p.team && K.wid(p.nm, 11) > TNW) ? L.some(p => p.team && K.wid(p.nm, 9) > TNW * 2) ? 1.6 : 1.4 : 1; return L.map(p => p.team && !p.none ? u : 1); }, sum = a => a.reduce((p, q) => p + q, 0);      // 行の高さの比（チーム名が長い時は、チームの行だけ高い）
  // 順位と成績を1つにまとめた表（行＝人）。横は1段に全項目、縦は1人を2段（上＝着順と率・下＝点数と記録）に
  function allCard(K, L, R, X, y, w, h, o, np, two) {
    const x = K.x, S = R.filter(r => r.t !== 'スコア'), cut = S.findIndex(r => r.t === 'ラス回避') + 1, T1 = two ? [S.slice(0, cut), S.slice(cut)] : [S], C = Math.max(...T1.map(t => t.length)), hh = two ? 36 : 25, U = unitOf(K, L), rs = (h - hh) / sum(U), YS = U.map((_, k) => y + hh + sum(U.slice(0, k)) * rs), HS = U.map(u => u * rs), big = Math.min(10.8, rs * (two ? .34 : .46));
    const tm = L.some(p => p.team), LS = L.filter(p => !p.none); const md = 26, sw = Math.max(...LS.map(p => K.wid(sg(p.tot), big))), n0 = X + 8 + md + (tm ? 9 : 13), nw = Math.min(two ? 66 : tm ? TNW : 96, Math.max(...L.map(p => K.wid(K.shown(p), big))) + 4), sx = n0 + nw + 6 + sw, gx = sx + 7, cw = (X + w - 3 - gx) / C;
    let z = Math.min(12, rs * (two ? .27 : .46)); while (z > 6.5 && Math.max(...S.flatMap(r => L.map(p => p.none ? 0 : K.wid(r.v[p.k].t, z)))) > cw - 3) z -= .25; let lz = 9.5; while (lz > 6 && Math.max(...S.map(r => K.wid(r.t, lz))) > cw - 2) lz -= .25;
    K.card(X, y, w, h); x.save(); x.beginPath(); x.roundRect(X, y, w, h, 8); x.clip(); K.box(X, y, w, hh, K.th); if (two) K.box(gx, y + hh / 2, X + w - gx, hh / 2, 'rgba(0,0,0,.16)'); K.T(tm ? 'チーム・メンバー' : 'メンバー', X + 9, y + hh / 2, tm ? 9 : 10, '#fff'); K.T('スコア', sx, y + hh / 2, 10, '#fff', 'right'); const tier = two ? 2 : 1, hy = i => y + (i + .5) * hh / tier;
    T1.forEach((t, i) => t.forEach((q, j) => { const cx = gx + (j + .5) * cw, mm = /^(\d)着$/.exec(q.t); if (mm) { const v = TAG[+mm[1] === np ? 4 : +mm[1]], bw = Math.min(26, cw - 3); K.rr(cx - bw / 2, hy(i) - 7, bw, 14, 3.5, v[0]); K.T(q.t, cx, hy(i) + .3, Math.min(9.5, lz + 1), v[1], 'center'); } else K.T(q.t, cx, hy(i), lz, '#fff', 'center'); }));
    L.forEach((p, k) => { const rs = HS[k], t = YS[k], m = t + rs / 2 + (p.team && k ? 1.2 : 0), me = o.me === p.i; const ink = p.team ? (p.none ? '#fff' : teamInkOf(-1 - p.i)) : null; if (p.team) K.box(X, t, w, rs, p.color); else if (me) { K.box(X, t, w, rs, '#FFF1E6'); K.box(X, t, tm ? 5 : 3, rs, tm ? p.tc : OR); } else if (tm) K.box(X, t, 5, rs, p.tc); else if (k % 2 && !two) K.box(X, t, w, rs, '#FAFCFB'); if (two && !p.team) K.box(gx, t + rs / 2, X + w - gx, rs / 2, me ? '#FFE8D6' : '#EFF5F3'); if (k && !p.team && !L[k - 1].team) K.box(X + (tm ? 5 : 0), t - .5, w, 1, two ? '#DDE6E3' : LINE); const cx = X + 7 + md / 2; if (p.none) return K.T(p.nm, n0, m, big, ink);
      K.T(p.rank + '位', cx, m + .2, tm && !p.team ? Math.min(10, big) : big, ink || (tm ? '#5F6E6B' : INK), 'center');
      const tag = me && rs > 30, ny = tag ? m - 6.5 : m; if (!tm) { x.beginPath(); x.arc(n0 - 6.5, ny, 3.2, 0, 7); x.fillStyle = p.color; x.fill(); } const nmw = tag ? K.who(p, n0, ny, nw, big, INK) : K.wrap(p.nm, n0, ny, nw, rs - (p.team ? 5 : 2), p.team ? big * 1.2 : big, ink || INK, 'left', p.team ? 3 : 2); if (me && !tag && n0 + nmw + 28 < sx - K.wid(sg(p.tot), big)) { K.rr(n0 + nmw + 3, m - 5.5, 23, 11, 3, OR); K.T('わたし', n0 + nmw + 14.5, m + .2, 6.6, '#fff', 'center'); } if (tag) { K.rr(n0, m + 3, 27, 12.5, 3.5, OR); K.T('わたし', n0 + 13.5, m + 9.4, 7.6, '#fff', 'center'); } K.T(sg(p.tot), sx, m, big, ink || colr(p.tot), 'right');
      T1.forEach((q, i) => q.forEach((v0, j) => { const v = v0.v[p.k], c = gx + (j + .5) * cw, my = two ? t + rs * (i ? .75 : .25) : m, bh = Math.min(two ? rs * .42 : rs * .74, 22); if (v.best && !ink) K.rr(c - cw / 2 + 1, my - bh / 2, cw - 2, bh, 3, me ? '#FFE08A' : '#FBF1D3'); K.T(v.t, c, my + .3, z, ink || (v.best ? '#7A5800' : v.c || INK), 'center', !v.thin || v.best); })); });
    // 列の線: どの列の間にも細い線、数字の種類（着順・率・点数・記録）が変わる所と、名前・スコアの両側は濃い線。見出しとチームの帯の上は、白のうすい線で同じ所に通す
    const vline = (a, s) => { K.box(a, y + 5, 1, hh - 10, s ? 'rgba(255,255,255,.55)' : 'rgba(255,255,255,.22)'); L.forEach((p, k) => K.box(a, YS[k], 1, HS[k], p.none && !s ? p.color : p.team ? s ? 'rgba(255,255,255,.6)' : 'rgba(255,255,255,.25)' : s ? '#A9BBB6' : '#E3EAE8')); };
    if (!two) S.forEach((v, j) => { if (j) vline(gx + j * cw - .5, v.brk || j === cut); }); vline(gx - .5, 1); if (!two) vline(n0 + nw + 1.5, 0);
    if (tm) L.forEach((p, k) => { if (!p.team) return; let e = k + 1; while (e < L.length && !L[e].team) e++; const t = YS[k], b = e < L.length ? YS[e] : y + h; x.strokeStyle = p.color; x.lineWidth = 5; x.strokeRect(X, t, w, b - t); if (k) K.box(X, t - 3, w, 3, '#fff'); });      // チームのまとまりを、その色の太枠で囲む（境目は白いすき間）
    x.restore();
  }
  // 試合ごとの結果（列＝人・行＝試合）。順位の札を、マスの左の端に縦長で立ててスコアと同じ行に置く＝1試合が1段で済む。TG＝チームごとのまとまり
  function cellsOf(g) { const s = g.settings; return g.rounds.map(r => { const mem = roundMembers(r, s), rk = rankGroups((r.points || r.scores).slice(0, mem.length)), q = {}; mem.forEach((m, k) => { q[m] = { v: r.scores[k], r: Math.floor(rk[k].start) + 1, p: r.points ? r.points[k] : null }; }); return q; }); }
  const IDX = 36, SUM = 26;
  // 試合結果の1マスの幅（着順の札＋スコア）が cw に入る、いちばん大きい字（z0 まで）
  const tagW = z => z * (z < 10 ? .72 : .88), resW = (K, g, P, z) => Math.max(...g.rounds.flatMap(r => r.scores.map(v => K.wid(sg(v), z))), ...P.map(p => K.wid(sg(p.tot), z) - tagW(z)));
  function resZ(K, g, P, cw, z0) { let z = z0; while (z > 5.5 && tagW(z) + z * .3 + resW(K, g, P, z) + 3 > cw) z -= .25; return z; }
  function resultCard(K, g, P, X, y, w, RH, o, TG, IDX = 36, from = 0, to = g.rounds.length, BH = 20) {
    const x = K.x, n = P.length, CA = cellsOf(g), C = CA.slice(from, to), N = C.length, end = to === CA.length, cw = (w - IDX) / n, x0 = X + IDX, all = CA.flatMap(q => Object.values(q)), nz = K.nameZ(P, cw - 4, Math.min(10, o.z || 10)), hh = nz ? 26 : 74, top = TG ? BH : 0, h = top + hh + N * RH + (end ? SUM : 0); const z = resZ(K, g, P, cw, o.z || ZMAX), tw = tagW(z), gp = z * .3, sw = resW(K, g, P, z), pw = K.wid('-88,888', z * .78, false) + 8, pts = all.some(v => v.p != null) && tw + gp + sw + pw + 8 <= cw, body = tw + gp + sw + (pts ? pw : 0);
    K.card(X, y, w, h); x.save(); x.beginPath(); x.roundRect(X, y, w, h, 8); x.clip(); if (TG) teamBand(K, TG, X, y, w, IDX, cw, BH); let t0 = y + top; K.box(X, t0, w, hh, K.th); K.T('試合', X + IDX / 2, t0 + hh / 2, Math.min(10.5, IDX * .38), '#fff', 'center');
    P.forEach((p, j) => { const a = x0 + j * cw; nz ? K.wrap(p.nm, a + cw / 2, t0 + hh / 2, cw - 4, hh - 3, nz, '#fff', 'center', 2) : K.vname(p, a + cw / 2, t0, hh, Math.min(11.5, Math.max(9, z * 1.25)), '#fff'); }); t0 += hh;
    C.forEach((q, i) => { const t = t0 + i * RH, m = t + RH / 2; if (i % 2) K.box(x0, t, w - IDX, RH, '#FAFCFB'); K.T(String(from + i + 1), X + IDX / 2, m, Math.min(12, IDX * .42, z), INK, 'center'); K.box(X, t + RH - .5, w, 1, (from + i + 1) % 5 ? LINE : '#ccd8d5');
      P.forEach((p, j) => { const v = q[p.i]; if (!v) return; const l = x0 + j * cw + (cw - body) / 2, th = Math.min(RH - (RH < 18 ? 2 : 4), 22, z * 1.8); K.tag(v.r, l, m - th / 2, tw, th, z * .78); K.T(sg(v.v), l + tw + gp + sw, m + .3, z, colr(v.v), 'right'); if (pts && v.p != null) K.T(Number(v.p).toLocaleString(), l + body, m + .8, z * .78, '#8A9794', 'right', false); }); });
    for (let j = 0; j < n; j++) { K.box(x0 + j * cw - .5, t0 - hh + 4, 1, hh - 8, j ? 'rgba(255,255,255,.3)' : 'rgba(255,255,255,.55)'); K.box(x0 + j * cw - .5, t0, 1, N * RH + (end ? SUM : 0), j ? '#D2DDDA' : '#A9BBB6'); } const t = t0 + N * RH; if (end) { K.box(X, t, w, SUM, '#EEF5F3'); K.box(X, t - 1, w, 2, '#ccd8d5'); for (let j = 0; j < n; j++) K.box(x0 + j * cw - .5, t + 1, 1, SUM - 1, j ? '#C6D3CF' : '#A9BBB6'); K.T('合計', X + IDX / 2, t + SUM / 2, 10.5, INK, 'center'); P.forEach((p, j) => K.T(sg(p.tot), x0 + (j + .5) * cw, t + SUM / 2, Math.min(z, z * (cw - 3) / K.wid(sg(p.tot), z)), colr(p.tot), 'center')); }
    if (TG) { let q = x0; TG.forEach((v, k) => { if (k) K.box(q - 1, y, 2, h, '#8FA39E'); q += cw * v.mem.length; }); } x.restore(); return h;
  }
  // 試合結果の上の、チームの色の帯。名前が1行に入らないチームがある時は、帯を高くして2行に
  const bandName = t => t.none ? t.nm : `${t.rank}位 ${t.nm}`, bandH = (K, TG, cw) => TG.some(t => K.wid(bandName(t), 11) > cw * t.mem.length - 8) ? 31 : 20;
  function teamBand(K, TG, X, y, w, lw, cw, BH) { K.box(X, y, w, BH, '#5f6e6b'); let q = X + lw; TG.forEach(t => { const tw = cw * t.mem.length; K.box(q, y, tw, BH, t.color); K.wrap(bandName(t), q + tw / 2, y + BH / 2 + .3, tw - 8, BH - 2, 11.5, '#fff', 'center', 2); q += tw; }); }
  // 縦: 横の画像の幅（960）と字の大きさのまま、下へ 順位と成績 → スコア推移 → 試合結果 と積む。1280（3:4）までは行の高さで埋め、足りなければ下に伸ばす。人が多いときは幅も広げる
  // 字の大きさ z は、順位と成績と試合結果で同じ（2026-12-22 ユーザーの指定）。画像の幅 W と、試合結果を横に k 個ならべる数を全部試し、W に対して z がいちばん大きくなるものを選ぶ。
  // 空きマスは詰めない（1行＝1試合のまま）。S=成績の行数・fix(W)=表の行のほかに要る高さ。行の高さは、字の 1/ROW 倍まで詰める
  const ROW = .74, ZMIN = 7, ZMAX = 12;
  function fold(N, n, S, fix) {
    const base = Math.max(960, 102 + n * 42), idx = 12 + String(N).length * 6, W1 = Math.max(1440, base); let best = null;
    for (let k = 1; k <= (N ? 6 : 1); k++) for (let W = base; W <= W1; W += 20) { const c = Math.min((W - 102) / n / 1.02, ((W - 28 - 12 * (k - 1)) / k - (k > 1 ? idx : 74)) / n), rows = Math.ceil(N / k), z0 = Math.min(ZMAX, (c - 3) / 4.05, (W * 4 / 3 - fix(W)) * ROW / (S + rows)), z = Math.max(ZMIN, z0), H = fix(W) + (S + rows) * z / ROW, sc = (z0 >= ZMIN - .01 ? 100 : 0) + z / Math.max(W, H * .75) * 1000; if (!best || sc > best.sc * 1.004) best = { sc, W, k, z, idx }; }
    return best;
  }
  // 順位と成績（1人1行）と推移の段。幅 960 で決めた形のまま、画像の幅に合わせて大きくする（人が多くて画像が広くなっても、字の見え方が変わらない）
  function topPart(K, g, c, y, W, rs, ch, o) {
    const q = W / 960, x = K.x, M = 14, IW = 960 - M * 2, np = g.settings.numPlayers; x.save(); x.scale(q, q); y /= q; K.sec('順位と成績', M, y); allCard(K, c.L, c.R, M, y + 25, IW, 25 + sum(unitOf(K, c.L)) * rs, o, np, false); y += 25 + 25 + sum(unitOf(K, c.L)) * rs + 12; chartRow(K, g, c, M, y, IW, ch, o, np); x.restore();
  }
  const HD = 52, R34 = 4 / 3, READ = 3.6;      // READ＝スマホの幅（390）で見たときの試合結果の字の大きさ。これより小さくなるか、3:4 より長くなるなら2枚に分ける
  // 縦。1枚に入るなら1枚（順位と成績・推移・試合結果）、試合結果が長い・人が多いときは2枚（1枚目＝順位と成績・推移／2枚目＝試合結果）。o.pages で 1・2 に決められる
  function tall(g, o = {}) {
    const A = people(g), R = statRows(g), TM = isTeam(g) ? teams(g, A.L, R) : null, L = TM ? TM.G.flatMap(t => [t, ...t.mem]) : A.L, P = TM ? TM.G.flatMap(t => t.mem) : A.L, c = { TM, CL: TM ? TM.G.filter(t => t.values) : L, L, P, R, d: TM ? TM.d : A.d, pd: A.d }, M = 14, n = P.length, N = g.rounds.length, res = o.results !== false && N > 0, m0 = kit(10, 10, 1, g, o), leg = legOf(m0, c, 960 - M * 2), band = TM ? 31 : 0; // band＝幅を決める時の、チームの帯の高さ（2行の時）。本当の高さは resPart の bh
    const units = sum(unitOf(m0, L)), topH = (rs, ch) => 25 + 25 + units * rs + 12 + 25 + ch, lo = topH(23, 150 + leg * 16), mk = (W, H) => { const K = kit(W, H, o.scale || Math.min(2.25, 8000 / Math.max(W, H), Math.sqrt(16e6 / (W * H))), g, o); return K; };
    const resPart = (F, W, withTop) => { const IW = W - M * 2, bw = (IW - 12 * (F.k - 1)) / F.k, idx = F.k > 1 ? F.idx : 40, cw = (bw - idx) / n, nm = m0.nameZ(P, cw - 4, 10) ? 26 : 74, rows = Math.ceil(N / F.k), z = resZ(m0, g, P, cw, F.z), bh = TM ? bandH(m0, TM.G, cw) : 0, h = RH => 25 + bh + nm + rows * RH + SUM; return { h, z, draw(K, y, RH) { K.sec('試合結果', M, y); for (let i = 0; i < F.k; i++) if (i * rows < N) resultCard(K, g, P, M + i * (bw + 12), y + 25, bw, RH, { ...o, z }, TM && TM.G, idx, i * rows, Math.min(N, (i + 1) * rows), bh); } }; };
    const grow = (fixed, min, max, target) => { let t = 1; while (t > 0 && fixed(t) > target) t = Math.max(0, t - .02); return { t, v: min + (max - min) * t }; };
    const first = () => { const W = 960, H0 = t => HD + 11 + topH(23 + 21 * t, 150 + 110 * t + leg * 16) + 14, { t } = grow(H0, 0, 1, W * R34), H = H0(t), K = mk(W, H); K.head(HD, '', true); topPart(K, g, c, HD + 11, W, 23 + 21 * t, 150 + 110 * t + leg * 16, o); K.c.part = '順位と成績'; return K.c; };
    if (!res) return [first()];
    const one = () => { const F = fold(N, n, 0, W => HD + 11 + lo * W / 960 + 12 + 25 + band + 26 + SUM + 14), W = F.W, q = W / 960, Q = resPart(F, W), H0 = t => HD + 11 + topH(23 + 9 * t, 150 + 50 * t + leg * 16) * q + 12 + Q.h(Q.z / ROW + Q.z * 1.35 * t) + 14, { t } = grow(H0, 0, 1, W * R34), H = H0(t); return { fit: Q.z / W * 390, tall: H / W, draw() { const K = mk(W, H); K.head(HD, '', true); topPart(K, g, c, HD + 11, W, 23 + 9 * t, 150 + 50 * t + leg * 16, o); Q.draw(K, H - 14 - Q.h(Q.z / ROW + Q.z * 1.35 * t), Q.z / ROW + Q.z * 1.35 * t); return K.c; } }; };
    const a = one(); if (o.pages === 1 || o.pages !== 2 && a.fit >= READ && a.tall <= R34 * 1.02) return [a.draw()];
    const F = fold(N, n, 0, () => HD + 11 + 25 + band + 26 + SUM + 14), Q = resPart(F, F.W), H0 = t => HD + 11 + Q.h(Q.z / ROW + Q.z * 1.35 * t) + 14, { t } = grow(H0, 0, 1, F.W * R34), H = H0(t), K = mk(F.W, H); K.head(HD, '', true); Q.draw(K, HD + 11, Q.z / ROW + Q.z * 1.35 * t); K.c.part = '試合結果'; return [first(), K.c];
  }
  window.MJShare = { tall };
})();

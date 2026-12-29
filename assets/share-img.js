/* 結果をまとめた画像。設計は docs/share-image.md。index.html の計算・表・字（rankCountHtml・chartData・imgFont）をそのまま使い、並べ方だけを決める。画像を作るときに読み込む
   MJShare.open(g)     → 部品を選んで組む。parts＝選べる部品・def＝まとめ（はじめの選び方）・plan(sel)＝並べ方・sketch(sel, 幅, 高さ)＝選ぶ画面のミニ見本（SVG）・draw(sel)＝画像
   MJShare.tall(g, o)  → まとめ。縦。順位と成績（1人1行）・推移・個人タイトル・試合結果。1枚か、字が小さくなりすぎるときは2枚（1枚目＝順位と成績・推移／2枚目＝試合結果）。o.results=false で試合結果なし・o.pages で枚数を決める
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
  function titleCard(K, g, L, X, y, w, h, cols = 1) {
    K.card(X, y, w, h); const A = titles(g, L), Rn = Math.ceil(A.length / cols), rs = Math.min(48, (h - 8) / Rn), y0 = y + (h - rs * Rn) / 2, z = Math.min(14.5, rs * .46), tw = 88, sw = Math.max(...A.map(a => K.wid(a.s, 9.5, false))), vw = Math.max(...A.map(a => K.wid(a.v, z * 1.08))), X0 = X; w /= cols;
    A.forEach((a, k) => { const i = k % Rn, X = X0 + Math.floor(k / Rn) * w, t = y0 + i * rs, m = t + rs / 2, bh = Math.min(23, rs * .7); if (i) K.box(X + 10, t - .5, w - 20, 1, LINE); K.rr(X + 12, m - bh / 2, tw, bh, 4, '#FBF1D3'); K.T(a.t, X + 12 + tw / 2, m + .3, 11, '#7A5800', 'center'); const nx = X + tw + 24, end = X + w - 14 - vw - 8 - sw - 8, nm = a.all.map(p => K.shown(p)), ln = a.more ? nm.join('・') : ''; if (ln && K.wid(ln, 11) <= end - nx) { K.T(ln, nx, m, Math.min(z, z * (end - nx) / K.wid(ln, z)), INK); a.more = -1; } const mo = a.more > 0 ? `ほか${a.more}人` : '', mw = mo ? K.wid(mo, 9, false) + 5 : 0, nw = a.more < 0 ? 0 : K.who(a.p, nx, m, end - nx - mw, z, INK); if (mo) K.T(mo, nx + nw + 5, m + .6, 9, '#8A9794', 'left', false); K.T(a.s, X + w - 22 - vw, m + .6, 9.5, '#8A9794', 'right', false); K.T(a.v, X + w - 14, m, z * 1.08, a.v[0] === '-' ? RED : NAVY, 'right'); });
    for (let c = 1; c < cols; c++) K.box(X0 + c * w - .5, y + 8, 1, h - 16, '#D2DDDA');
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
  const HD = 52, R34 = 4 / 3, READ = 3.6, M = 14;      // READ＝スマホの幅（390）で見たときの試合結果の字の大きさ。これより小さくなるか、3:4 より長くなるなら2枚に分ける

  // 順位だけの表（1人1行。チーム戦の「チーム順位」は、チームの色の帯に白い字）。行は上から下へ、cols 列に折り返す
  function rankCard(K, RL, X, y, w, h, cols) {
    K.card(X, y, w, h); const R = Math.ceil(RL.length / cols), rs = (h - 8) / R, W = w / cols, z = Math.min(17, rs * .46), sw = Math.max(...RL.map(p => K.wid(sg(p.tot), z))), rw = Math.max(...RL.map(p => K.wid(p.rank + '位', z)));
    RL.forEach((p, i) => { const a = X + Math.floor(i / R) * W, j = i % R, t = y + 4 + j * rs, m = t + rs / 2, ink = p.team ? teamInkOf(-1 - p.i) : null, n0 = a + 16 + rw + (p.team ? 10 : 24);
      if (p.team) K.rr(a + 6, t + 1.5, W - 12, rs - 3, 6, p.color); else { if (j) K.box(a + 10, t - .5, W - 20, 1, LINE); if (p.tc) K.rr(a + 5, t + 3, 5, rs - 6, 2.5, p.tc); }
      K.T(p.rank + '位', a + 16 + rw / 2, m + .3, z, ink || INK, 'center'); if (!p.team) K.rr(n0 - 15, m - 4, 8, 8, 4, p.color); K.T(sg(p.tot), a + W - 16, m + .3, z, ink || colr(p.tot), 'right');
      const g = p.n ? p.n + '試合' : '', gw = g ? K.wid(g, 9.5, false) + 10 : 0, room = a + W - 16 - sw - 10 - n0, show = gw && room - gw > Math.min(K.wid(p.nm, z), W * .3); if (show) K.T(g, a + W - 16 - sw - 10, m + 1, 9.5, '#8A9794', 'right', false); K.wrap(p.nm, n0, m, room - (show ? gw : 0), rs - 3, z, ink || INK, 'left', 2); });
    if (cols > 1) for (let c = 1; c < cols; c++) K.box(X + c * W - .5, y + 8, 1, h - 16, '#D2DDDA');
  }
  // 総当たり表（cnt＝同じ試合に出た回数）。色・「—」の決まりは画面と同じ部品（h2hAdd・mxHeat・sameTeam）から
  const mxLw = (K, V) => Math.min(92, Math.max(46, ...V.map(p => K.wid(p.nm, 10.5))) + 16), mxHd = (K, V, w) => K.nameZ(V, (w - mxLw(K, V)) / V.length - 4, 10.5) ? 28 : 74;
  function mxCard(K, g, V, acc, X, y, w, h, cnt) {
    const x = K.x, s = g.settings, n = V.length, lw = mxLw(K, V), cw = (w - lw) / n, nz = K.nameZ(V, cw - 4, 10.5), hd = mxHd(K, V, w), rs = (h - hd) / n, E = (a, b) => acc[a.i] && acc[a.i][b.i], tx = e => cnt ? String(e.n) : `${e.w}-${e.l}`, all = V.flatMap(a => V.map(b => E(a, b)).filter(Boolean)), ns = all.map(e => e.n), lo = Math.min(...ns), hi = Math.max(...ns);
    let z = Math.min(13, rs * .52); while (z > 5 && Math.max(0, ...all.map(e => K.wid(tx(e), z))) > cw - 7) z -= .25;
    K.card(X, y, w, h); x.save(); x.beginPath(); x.roundRect(X, y, w, h, 8); x.clip(); K.box(X, y, w, hd, K.th); K.T(cnt ? '回数' : '見る人↓ 相手→', X + lw / 2, y + hd / 2, cnt ? 10 : Math.min(9.5, 9.5 * (lw - 6) / K.wid('見る人↓ 相手→', 9.5)), '#fff', 'center');
    V.forEach((p, j) => { const c = X + lw + (j + .5) * cw; nz ? K.wrap(p.nm, c, y + hd / 2, cw - 4, hd - 3, nz, '#fff', 'center', 2) : K.vname(p, c, y, hd, 10.5, '#fff'); });
    V.forEach((a, i) => { const t = y + hd + i * rs, m = t + rs / 2; if (i) K.box(X, t - .5, w, 1, LINE); K.wrap(a.nm, X + 8, m, lw - 12, rs - 2, Math.min(11, rs * .5), INK, 'left', 2);
      V.forEach((b, j) => { const l = X + lw + j * cw, c = l + cw / 2, e = E(a, b); if (a === b || (!e && sameTeam(s, a.i, b.i))) { K.box(l, t, cw, rs, '#F4F7F6'); return K.T('—', c, m, Math.min(10, z), '#B5C0BD', 'center'); } if (!e) return K.T(cnt ? '0' : '・', c, m, Math.min(10, z), '#8A9896', 'center');
        if (cnt) { const [bg, ink] = mxHeat(hi > lo ? (e.n - lo) / (hi - lo) : .4, s.numPlayers === 3); K.box(l, t, cw, rs, bg); return K.T(tx(e), c, m + .3, z, ink, 'center'); }
        const d = e.w - e.l, bh = Math.min(rs - 4, z * 1.75), up = e.d && rs >= 20 ? rs * .13 : 0; if (d) K.rr(l + 2, m - up - bh / 2, cw - 4, bh, 4, d > 0 ? '#E8EAF6' : '#FDECEC'); K.T(tx(e), c, m - up + .3, z, colr(d), 'center'); if (up) K.T(e.d + '分', c, m + rs * .36, Math.min(7.5, z * .7), '#5F6E6B', 'center', false); }); });
    for (let j = 0; j < n; j++) { K.box(X + lw + j * cw - .5, y + 4, 1, hd - 8, 'rgba(255,255,255,.3)'); K.box(X + lw + j * cw - .5, y + hd, 1, h - hd, j ? '#E3EAE8' : '#A9BBB6'); } x.restore();
  }

  // 1つのゲームから、選んだ部品（sel）の画像を組む。並べ方（plan）を先に決め、選ぶ画面のミニ見本（sketch）と本物の画像（draw）が同じ並べ方を使う
  // 部品: rank 順位（チーム戦はチーム順位）・prank 個人順位・stats 順位と成績・trend スコア推移・ptrend 個人スコア推移・titles 個人タイトル・mxr / mxc 総当たり表・results 試合結果
  function open(g, o = {}) {
    const A = people(g), R = statRows(g), TM = isTeam(g) ? teams(g, A.L, R) : null, L = TM ? TM.G.flatMap(t => [t, ...t.mem]) : A.L, P = TM ? TM.G.flatMap(t => t.mem) : A.L, c = { TM, CL: TM ? TM.G.filter(t => t.values) : L, L, P, R, d: TM ? TM.d : A.d, pd: A.d }, n = P.length, N = g.rounds.length, np = g.settings.numPlayers, m0 = kit(10, 10, 1, g, o), band = TM ? 31 : 0; // band＝幅を決める時の、チームの帯の高さ（2行の時）。本当の高さは resPart の bh
    const units = sum(unitOf(m0, L)), pl = playedFlags(g), V = memberDisplayOrder(g.settings).filter(i => pl[i]).map(i => ({ i, nm: g.settings.playerNames[i] })), acc = h2hAdd({}, g, m => (m < g.settings.playerNames.length ? m : null)), CA = cellsOf(g), Tn = titles(g, A.L).length; A.L.forEach(p => { p.n = CA.filter(q => q[p.i]).length; });
    const RK = { rank: TM ? TM.G.filter(t => !t.none) : A.L, prank: A.L }, line = { trend: c.CL, ptrend: TM ? shades(TM.G) : null };
    const parts = [['rank', TM ? 'チーム順位' : '順位', '順位とスコアだけ'], TM && ['prank', '個人順位', '順位とスコアだけ'], ['stats', '順位と成績', '着順・率・最高点など'], ['trend', TM ? 'チームスコア推移' : 'スコア推移', 'グラフ'], TM && ['ptrend', '個人スコア推移', 'グラフ'], ['titles', '個人タイトル', '最多トップ賞など'], V.length > 1 && ['mxr', '総当たり表', '勝ち-負け'], V.length > 1 && ['mxc', '総当たり表', '試合した回数'], ['results', '試合結果', '1試合ごとのスコア']].filter(Boolean).map(([k, t, s]) => ({ k, t, s })), nameOf = k => parts.find(p => p.k === k).t;
    const def = TM ? ['stats', 'trend', 'ptrend', 'results'] : ['stats', 'trend', 'titles', 'results'], secName = k => k === 'mxr' ? '総当たり表（左の人から見た、上の人との勝ち-負け）' : k === 'mxc' ? '総当たり表（同じ試合に出た回数）' : nameOf(k);
    const mk = (W, H, big) => kit(W, H, o.scale || Math.min(big ? 3 : 2.25, 8000 / Math.max(W, H), Math.sqrt(16e6 / (W * H))), g, o), grow = (fixed, target) => { let t = 1; while (t > 0 && fixed(t) > target) t = Math.max(0, t - .02); return t; };
    // 部品の高さ。form＝half（左右に2つ）・full（横いっぱい）・col（部品が少ない時の、幅の狭い画像）。t＝余った高さで広げる割合・G＝広げる幅
    const halfOK = k => k === 'stats' ? false : RK[k] ? RK[k].length <= 12 : k[0] === 'm' ? V.length <= 8 : true, cols = (k, f) => { const q = RK[k].length; return f === 'full' ? q > 24 ? 3 : q > 5 ? 2 : 1 : f === 'col' && q > 14 ? 2 : 1; }, legN = (k, w) => legRows(m0, line[k], w - 30).length;
    const hOf = (k, f, w, leg, t, G) => k === 'stats' ? 25 + units * (23 + G.s * t) : RK[k] ? Math.ceil(RK[k].length / cols(k, f)) * ({ half: 24, full: 30, col: 34 }[f] + G.s * t) + 8 : line[k] ? { half: 150, full: 260, col: 210 }[f] + G.c * t + leg * 16 : k === 'titles' ? f === 'full' ? Math.ceil(Tn / 2) * 40 + 8 : Tn * (f === 'col' ? 38 : 28) + 10 + G.c * .5 * t : mxHd(m0, V, w) + V.length * ((f === 'half' ? 22 : 25) + G.s * .7 * t);
    const layout = (keys, narrow) => { const IW = (narrow ? 640 : 960) - M * 2, W2 = (IW - 12) / 2, rows = []; let wait = null;
      keys.forEach(k => { const q = { k, f: narrow ? 'col' : 'full', x: M, w: IW }; if (narrow || !halfOK(k)) return rows.push([q]); if (!wait) { rows.push(wait = [q]); return; } wait[0].f = q.f = 'half'; wait[0].w = q.w = W2; q.x = M + W2 + 12; wait.push(q); wait = null; });
      return rows.map(ps => { const leg = Math.max(0, ...ps.filter(p => line[p.k]).map(p => legN(p.k, p.w))); return { ps, leg, h: (t, G) => Math.max(...ps.map(p => hOf(p.k, p.f, p.w, leg, t, G))) }; }); };
    const topH = (rows, t, G) => sum(rows.map(r => 25 + r.h(t, G))) + 12 * (rows.length - 1);
    const place = (rows, y, q, t, G) => { y /= q; return rows.flatMap(r => { const h = r.h(t, G), B = r.ps.map(p => ({ ...p, y, h, q, leg: r.leg })); y += 25 + h + 12; return B; }); };
    const drawTop = (K, B) => B.forEach(b => { const { k, x: X, y, w, h } = b, u = y + 25; K.x.save(); K.x.scale(b.q, b.q); K.sec(secName(k), X, y);
      if (k === 'stats') allCard(K, L, R, X, u, w, h, o, np, false); else if (RK[k]) rankCard(K, RK[k], X, u, w, h, cols(k, b.f)); else if (line[k]) chartCard(K, line[k], k === 'trend' ? c.d : c.pd, X, u, w, h, o, b.leg); else if (k === 'titles') titleCard(K, g, A.L, X, u, w, h, b.f === 'full' ? 2 : 1); else mxCard(K, g, V, acc, X, u, w, h, k === 'mxc'); K.x.restore(); });
    const resPart = (F, W) => { const IW = W - M * 2, bw = (IW - 12 * (F.k - 1)) / F.k, idx = F.k > 1 ? F.idx : 40, cw = (bw - idx) / n, nm = m0.nameZ(P, cw - 4, 10) ? 26 : 74, rows = Math.ceil(N / F.k), z = resZ(m0, g, P, cw, F.z), bh = TM ? bandH(m0, TM.G, cw) : 0, h = RH => 25 + bh + nm + rows * RH + SUM; return { h, z, RH: t => z / ROW + z * 1.35 * t, block: (y, RH) => ({ k: 'results', x: M, y, w: IW, h: h(RH) - 25, q: 1, F: F.k, rows }), draw(K, y, RH) { K.sec('試合結果', M, y); for (let i = 0; i < F.k; i++) if (i * rows < N) resultCard(K, g, P, M + i * (bw + 12), y + 25, bw, RH, { ...o, z }, TM && TM.G, idx, i * rows, Math.min(N, (i + 1) * rows), bh); } }; };
    const page = (W, H, B, draw, narrow) => ({ W, H, B, narrow, part: nameOf(B[0].k), draw() { const K = mk(W, H, narrow); K.head(HD, '', !narrow); draw(K); K.c.part = nameOf(B[0].k); return K.c; } });
    const G1 = { s: 9, c: 50 }, G2 = { s: 21, c: 110 };
    const topPage = (rows, narrow) => { const W = narrow ? 640 : 960, H0 = t => HD + 11 + topH(rows, t, G2) + 14, t = grow(H0, W * R34), B = place(rows, HD + 11, 1, t, G2); return page(W, H0(t), B, K => drawTop(K, B), narrow); };
    const topPages = keys => { if (!keys.length) return [];
      if (!keys.includes('stats') && !keys.some(k => k[0] === 'm' && V.length > 8)) { const rows = layout(keys, true); if (HD + 25 + topH(rows, 0, G2) <= 640 * R34 * 1.02) return [topPage(rows, true)]; }      // 部品が少ない時は、幅の狭い画像に縦に積む＝スマホで字が大きく見える
      const rows = layout(keys), out = [[]]; if (keys.every(k => def.includes(k))) return [topPage(rows)]; rows.forEach(r => { const q = out[out.length - 1]; if (q.length && HD + 25 + topH([...q, r], 0, G2) > 960 * R34 * 1.05) out.push([r]); else q.push(r); }); return out.map(r => topPage(r)); };
    // 並べ方: 試合結果まで1枚に入れば1枚、字が小さくなる・長くなる時は、試合結果を別の1枚に（o.pages で 1・2 に決められる）
    function plan(sel) {
      const keys = parts.map(p => p.k).filter(k => sel.includes(k) && (k !== 'results' || N)), top = keys.filter(k => k !== 'results'); if (!keys.length) return []; if (!keys.includes('results')) return topPages(top);
      if (top.length) { const rows = layout(top), lo = topH(rows, 0, G1), F = fold(N, n, 0, W => HD + 11 + lo * W / 960 + 12 + 25 + band + 26 + SUM + 14), W = F.W, q = W / 960, Q = resPart(F, W), H0 = t => HD + 11 + topH(rows, t, G1) * q + 12 + Q.h(Q.RH(t)) + 14, t = grow(H0, W * R34), H = H0(t);
        if (o.pages === 1 || o.pages !== 2 && Q.z / W * 390 >= READ && H / W <= R34 * 1.02) { const B = place(rows, HD + 11, q, t, G1), RH = Q.RH(t), y = H - 14 - Q.h(RH); return [page(W, H, [...B, Q.block(y, RH)], K => { drawTop(K, B); Q.draw(K, y, RH); })]; } }
      const F = fold(N, n, 0, () => HD + 11 + 25 + band + 26 + SUM + 14), Q = resPart(F, F.W), H0 = t => HD + 11 + Q.h(Q.RH(t)) + 14, t = grow(H0, F.W * R34), RH = Q.RH(t); return [...topPages(top), page(F.W, H0(t), [Q.block(HD + 11, RH)], K => Q.draw(K, HD + 11, RH))];
    }

    // ミニ見本: 3枚以上は、小さくしすぎずに横へ動かして見る。本物と同じ位置・大きさの箱に、中身を簡単な形で描く（字は部品の名前だけ）。Canvas を作らないので、選ぶたびにすぐ出せる
    function sketch(sel, maxW, maxH) {
      const pg = plan(sel), gap = 10; if (pg.length > 2) maxW = Math.max(maxW, pg.length * 136); const s = Math.min(...pg.map(p => Math.min((maxW - gap * (pg.length - 1)) / pg.length / p.W, maxH / p.H))), f = v => +v.toFixed(1), rc = (x, y, w, h, c, r = 0) => `<rect x="${f(x)}" y="${f(y)}" width="${f(Math.max(0, w))}" height="${f(Math.max(0, h))}" fill="${c}"${r ? ` rx="${f(r)}"` : ''}/>`, th = m0.th, G = '#C9D5D2', SH = { rank: TM ? 'チーム順位' : '順位', prank: '個人順位', stats: '順位と成績', trend: TM ? 'チーム推移' : 'スコア推移', ptrend: '個人推移', titles: 'タイトル', mxr: '勝ち-負け', mxc: '回数', results: '試合結果' };
      const people = (B, RL, x, y, w, h, tier) => { const rs = h / RL.length, b = Math.min(5, rs * .5); return RL.map((p, i) => { const m = y + (i + .5) * rs; if (p.team) return rc(x + .5, m - rs * .45, w - 1, rs * .9, p.color, 1); return `<circle cx="${f(x + 6)}" cy="${f(m)}" r="${f(Math.min(2.2, rs * .34))}" fill="${p.color}"/>` + rc(x + 11, m - b / 2, w * (tier ? .1 : .3), b, '#93A5A0', b / 2) + (tier ? Array.from({ length: 9 }, (_, j) => rc(x + 14 + w * .1 + j * (w * .86 - 14) / 9, m - b / 2, (w * .86 - 14) / 9 - 3, b, j ? '#E1E9E7' : p.tot < 0 ? '#EBA9AF' : '#A5ACD8', b / 2)).join('') : rc(x + w - 6 - w * .22, m - b / 2, w * .22, b, p.tot < 0 ? '#EBA9AF' : '#A5ACD8', b / 2)); }).join(''); };
      const inner = (b, x, y, w, h) => { const k = b.k; let r = rc(x, y, w, h, '#fff', 2.5);
        if (k === 'stats') r += rc(x, y, w, Math.min(5, h * .14), th, 1.5) + people(b, L.filter(p => !p.none), x, y + Math.min(5, h * .14), w, h - Math.min(5, h * .14), 1);
        else if (RK[k]) { const q = cols(k, b.f), u = Math.ceil(RK[k].length / q); for (let i = 0; i < q; i++) { const S = RK[k].slice(i * u, (i + 1) * u); r += people(b, S, x + i * w / q, y + 1, w / q, (h - 2) * S.length / u); } }
        else if (line[k]) { const d = k === 'trend' ? c.d : c.pd, px = i => x + 4 + (w - 8) * i / d.R, py = v => y + 4 + (h - 8) * (d.max - v) / (d.max - d.min); r += `<path d="M${f(x + 3)} ${f(py(0))}H${f(x + w - 3)}" stroke="${G}" stroke-dasharray="2 2"/>` + line[k].map(p => { const st = Math.max(1, Math.ceil(d.R / 14)), I = Array.from({ length: d.R + 1 }, (_, i) => i).filter(i => i % st === 0 || i === d.R); return `<polyline points="${I.map(i => f(px(i)) + ',' + f(py(p.values[i]))).join(' ')}" fill="none" stroke="${p.color}" stroke-width="1.3" stroke-linejoin="round"/>`; }).join(''); }
        else if (k === 'titles') { const q = b.f === 'full' ? 2 : 1, u = Math.ceil(Tn / q), rs = h / u, bh = Math.min(7, rs * .6); for (let i = 0; i < Tn; i++) { const a = x + Math.floor(i / u) * w / q, m = y + (i % u + .5) * rs; r += rc(a + 4, m - bh / 2, w / q * .28, bh, '#F0D58A', 1.5) + rc(a + 8 + w / q * .28, m - bh * .3, w / q * .26, bh * .6, '#93A5A0', 1) + rc(a + w / q - 4 - w / q * .2, m - bh * .3, w / q * .2, bh * .6, '#A5ACD8', 1); } }
        else if (k[0] === 'm') { const v = V.length, hd = Math.min(5, h * .14), l = w * .14, cw = (w - l) / v, rs = (h - hd) / v, ns = V.flatMap(a => V.map(e => acc[a.i] && acc[a.i][e.i] ? acc[a.i][e.i].n : 0)).filter(Boolean), lo = Math.min(...ns), hi = Math.max(...ns); r += rc(x, y, w, hd, th, 1.5); V.forEach((a, i) => { r += rc(x + 2, y + hd + (i + .5) * rs - Math.min(4, rs * .4) / 2, l - 4, Math.min(4, rs * .4), '#93A5A0', 1); V.forEach((e, j) => { const q = acc[a.i] && acc[a.i][e.i], col = !q ? '#EEF2F1' : k === 'mxc' ? mxHeat(hi > lo ? (q.n - lo) / (hi - lo) : .4, np === 3)[0] : q.w > q.l ? '#C5CAE9' : q.w < q.l ? '#F6C6CA' : '#E1E9E7'; r += rc(x + l + j * cw + .4, y + hd + i * rs + .4, cw - .8, rs - .8, col, Math.min(1, cw * .1)); }); }); }
        else { const q = b.F, bw = (w - 4 * (q - 1)) / q, hd = Math.min(5, h * .1), rows = Math.min(b.rows, Math.max(3, Math.floor((h - hd) / 4.5))), rs = (h - hd) / rows; r = ''; for (let i = 0; i < q; i++) { const a = x + i * (bw + 4), l = bw * .07, cw = (bw - l) / n; r += rc(a, y, bw, h, '#fff', 2.5) + rc(a, y, bw, hd, th, 1.5); for (let j = 0; j < rows; j++) { const cell = CA[i * b.rows + Math.floor(j * b.rows / rows)]; if (!cell) break; P.forEach((p, u) => { const v = cell[p.i]; if (v) { const m = y + hd + (j + .5) * rs, bh = Math.min(4, rs * .62); r += rc(a + l + u * cw + cw * .12, m - bh / 2, Math.min(3.4, cw * .24), bh, MINI[v.r === np ? 4 : v.r], .6) + rc(a + l + u * cw + cw * .44, m - bh * .35, cw * .42, bh * .7, v.v < 0 ? '#EBA9AF' : '#A5ACD8', .6); } }); } } }
        return r; };
      return { pages: pg.length, svg: pg.map((p, i) => { const W = p.W * s, H = p.H * s, label = p.B.map(b => { const q = s * b.q, x = b.x * q, y = b.q === 1 && b.k === 'results' ? (b.y + 25) * s : (b.y + 25) * q, w = b.w * q, h = b.h * q, y0 = y - 16 * q, t = SH[b.k], z = Math.max(7, Math.min(10.5, (w - 10) / t.length)), tw = [...t].reduce((a, ch) => a + (ch === '-' ? .5 : 1), 0) * z + 9; return [inner(b, x, y0, w, h + 16 * q), rc(x + w / 2 - tw / 2, y0 + (h + 16 * q) / 2 - z * .85, tw, z * 1.7, th, z * .85) + `<text x="${f(x + w / 2)}" y="${f(y0 + (h + 16 * q) / 2 + z * .36)}" font-size="${f(z)}" font-weight="800" fill="#fff" text-anchor="middle">${t}</text>`]; });
        return `<svg class="ri-pg" width="${f(W)}" height="${f(H)}" viewBox="0 0 ${f(W)} ${f(H)}" aria-hidden="true">${rc(0, 0, W, H, BG)}${rc(0, 0, W, HD * s, th)}${rc(M * s, HD * s * .32, W * .34, HD * s * .36, 'rgba(255,255,255,.85)', 1.5)}${label.map(v => v[0]).join('')}${label.map(v => v[1]).join('')}</svg>`; }).join('') };
    }
    return { parts, def, plan, sketch, draw: sel => plan(sel).map(p => p.draw()) };
  }
  // 今までの「まとめ」（順位と成績・推移・個人タイトル（チーム戦は個人の推移）・試合結果）。o.results=false で試合結果なし
  function tall(g, o = {}) { const q = open(g, o); return q.draw(q.def.filter(k => k !== 'results' || o.results !== false)); }
  window.MJShare = { tall, open };
})();

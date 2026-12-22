/* 結果をまとめた画像。縦（1080×1440）と横（1920×1080）で配置がちがう。設計は docs/share-image.md
   MJShare.pages(d, o) → Canvas の配列（1枚に入り切らないときだけ2枚以上）／ MJShare.plan(d, 'tate'|'yoko') → 何枚になるか ／ MJShare.best(d) → おすすめの向き
     d = { title, sub, names: ['ゆうき'…], sanma, games: [{ s: [スコア…出ていない人は null], p: [点数… null 可] }] }
     o = { dir: 'tate'|'yoko', names: 'full'|'initial'|'hide'|'hideall', initials: ['Y'…], me: 番号|null, title: false で名前を出さない, scale } */
(function () {
  const M = 36, GAP = 16, INK = '#12343B', SUBC = '#5B6B68', LINE = '#D6E0DD', TEAL = '#0E5B69', OR = '#E75620', NEG = '#C62828', POS = '#1A237E';
  const RC = ['', '#D4A017', '#6E8CA8', '#A9B5B2', '#C92F42'], LC = ['#D9322E', '#1F6FD0', '#0F8A52', '#E08A00', '#7B4BC4', '#0C9BA8', '#C2398B', '#6B7A2E', '#8A5A34', '#4A5568'];
  const JP = '"Noto Sans JP","Hiragino Sans","Yu Gothic UI",sans-serif', NUM = '"MJNum",' + JP; let fontReady;
  const loadFont = () => fontReady || (fontReady = Promise.all([700, 800].map(w => new FontFace('MJNum', `url(/assets/fonts/barlow-condensed-${w}.woff2)`, { weight: String(w) }).load().then(f => document.fonts.add(f)).catch(() => 0))));
  const sgn = v => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(1), pct = v => Math.round(v * 100) + '%';
  function calc(d) {
    const n = d.names.length, last = d.sanma ? 3 : 4;
    const G = d.games.map(g => { const r = g.s.map(v => v == null ? null : 1 + g.s.filter(x => x != null && x > v).length); return { s: g.s, p: g.p || [], r }; });
    const P = d.names.map((nm, i) => {
      const gs = G.filter(g => g.s[i] != null), rk = gs.map(g => g.r[i]), c = [0, 0, 0, 0, 0]; rk.forEach(r => c[r]++); let t = 0;
      return { i, nm, n: gs.length, tot: Math.round(gs.reduce((a, g) => a + g.s[i], 0) * 10) / 10, c, avg: rk.length ? rk.reduce((a, b) => a + b, 0) / rk.length : null, top: c[1] / (rk.length || 1), ren: (c[1] + c[2]) / (rk.length || 1), las: 1 - c[last] / (rk.length || 1),
        max: Math.max(0, ...gs.map(g => g.p[i] || 0)), cum: [0, ...G.map(g => t += g.s[i] || 0)] };
    }).filter(p => p.n).sort((a, b) => b.tot - a.tot);
    P.forEach((p, k) => { p.rank = k && P[k - 1].tot === p.tot ? P[k - 1].rank : k + 1; }); return { G, P, last };
  }
  // ---- 配置を決める（字が小さくなりすぎる前に、枚数を分ける） ----
  const DIM = { tate: { W: 1080, H: 1440, HD: 138, FT: 46 }, yoko: { W: 1920, H: 1080, HD: 104, FT: 44 } };
  const chunk = (n, max) => { const k = Math.ceil(n / max), r = []; for (let i = 0, a = 0; i < k; i++) { const b = Math.round(n * (i + 1) / k); r.push([a, b]); a = b; } return r; };
  function layout(n, g, dir) {
    const D = DIM[dir], free = D.H - D.HD - D.FT - GAP * 2, out = [];
    if (dir === 'tate') {
      const list = n > 8, rest = 42 + (list ? 0 : 44), f = free - GAP * 2;
      for (let t = g < 4 ? 2.4 : 1.4; t >= 0; t -= .02) { const u = Math.max(0, t - .33) * 1.5, rs = 36 + 13 * (g < 4 ? Math.max(1, t) : Math.min(1.1, t * 3)), rg = 23 + 25 * u, hc = f - 40 - n * rs - rest - g * rg; if (hc >= 210 + 70 * u) return [{ k: 'tate', rs, rg, hc, list }]; }
      if (n <= 24) out.push({ k: 'rank', rs: Math.min(60, (free - GAP - 40 - 330) / n), a: 0, b: n, chart: true }); else { chunk(n, 28).forEach(([a, b]) => out.push({ k: 'rank', rs: Math.min(68, (free - 40) / (b - a)), a, b })); out.push({ k: 'chart' }); }
      chunk(g, 40).forEach(([a, b]) => out.push({ k: 'games', rg: Math.min(48, (free - rest) / (b - a)), a, b, list })); return out;
    }
    if (n <= 11 && g <= 28) return [{ k: 'split', rs: Math.min(104, (free - GAP - 80) / 2 / n) }];
    if (n <= 16 && g <= 15) return [{ k: 'uni', rs: Math.min(49, (free - GAP - 40 - 250) / n) }];
    if (n <= 23) out.push({ k: 'side', rs: Math.min(60, (free - 40) / n) }); else { chunk(n, 46).forEach(([a, b]) => out.push({ k: 'rank2', a, b, rs: Math.min(56, (free - 40) / Math.ceil((b - a) / 2)) })); out.push({ k: 'chart' }); }
    if (n <= 11) chunk(g, 28).forEach(([a, b]) => out.push({ k: 'matrix', a, b, rs: Math.min(80, (free - 40) / n) })); else chunk(g, 60).forEach(([a, b]) => out.push({ k: 'list2', a, b, rg: Math.min(46, (free - 42) / Math.ceil((b - a) / 2)) })); return out;
  }
  const size = d => { const u = new Set(); d.games.forEach(g => g.s.forEach((v, i) => v != null && u.add(i))); return [u.size, d.games.length]; };
  const plan = (d, dir) => layout(...size(d), dir), best = d => plan(d, 'yoko').length < plan(d, 'tate').length ? 'yoko' : 'tate';
  async function pages(d, o = {}) {
    await loadFont(); const { G, P, last } = calc(d), dir = o.dir || best(d), { W, H, HD, FT } = DIM[dir], IW = W - M * 2, L = layout(P.length, G.length, dir), sc = o.scale || (dir === 'tate' ? 2 : 1.5), n = P.length, g = G.length;
    const medals = await Promise.all([1, 2, 3].map(k => new Promise(r => { const im = new Image(); im.onload = () => r(im); im.onerror = () => r(null); im.src = `/assets/medal/m${k}.webp`; })));
    return L.map((q, qi) => {
      const c = document.createElement('canvas'); c.width = W * sc; c.height = H * sc; const x = c.getContext('2d'); x.scale(sc, sc); x.textBaseline = 'middle';
      const F = (z, w, fam) => { x.font = `${w || 700} ${z}px ${fam || JP}`; }, rr = (a, b, w, h, r) => { x.beginPath(); x.roundRect(a, b, w, h, r); };
      const T = (s, a, b, z, col, al, w, fam) => { F(z, w, fam); x.fillStyle = col; x.textAlign = al || 'left'; x.fillText(s, a, b); };
      const fit = (s, mw, z, min, w) => { F(z, w); while (z > min && x.measureText(s).width > mw) F(--z, w); if (x.measureText(s).width > mw) { const a = [...s]; while (a.length > 1 && x.measureText(a.join('') + '…').width > mw) a.pop(); s = a.join('') + '…'; } return [s, z]; };
      const shown = p => o.names === 'initial' ? (o.initials && o.initials[p.i]) || [...p.nm][0] : o.names === 'hideall' ? null : o.names === 'hide' ? (p.i === o.me ? p.nm : null) : p.nm;
      const back = (a, b, h) => { const w = h * .74; x.fillStyle = '#fff'; rr(a + 1.5, b - h / 2 - 2, w, h, h * .16); x.fill(); x.strokeStyle = '#C9B58A'; x.lineWidth = 1; x.stroke(); x.fillStyle = '#F2B700'; rr(a, b - h / 2, w, h, h * .16); x.fill(); };      // 伏せた人＝裏向きの牌
      const who = (p, a, b, mw, z, col, al) => {
        const s = shown(p); if (s) { const [t, v] = fit(s, mw, z, Math.min(z, Math.max(13, z * .62)), 900); T(t, a, b, v, col, al || 'left', 900); return x.measureText(t).width; }
        const h = z * 1.2, t = p.rank + '位'; F(z * .86, 900); const w = h * .74 + 6 + x.measureText(t).width, a0 = al === 'center' ? a - w / 2 : a; back(a0, b, h); T(t, a0 + h * .74 + 6, b, z * .86, col, 'left', 900); return w; };
      const card = (X, y, w, h) => { x.fillStyle = '#fff'; rr(X, y, w, h, 10); x.fill(); }, bar = (X, y, w, h, t) => { x.fillStyle = '#DCE9E6'; rr(X, y, w, h, [10, 10, 0, 0]); x.fill(); if (t) T(t, X + 16, y + h / 2 + 1, 21, TEAL, 'left', 900); };
      const rc = r => RC[r === last ? 4 : Math.min(r, 4)], chip = (r, X, m, h) => { x.fillStyle = rc(r); rr(X, m - h / 2, h, h, h * .2); x.fill(); T(r, X + h / 2, m + h * .04, h * .8, '#fff', 'center', 800, NUM); };
      const col = v => v < 0 ? NEG : POS, hl = f => (P.length > 1 ? f : () => false), mx = f => Math.max(...P.map(f)), B = { avg: -mx(p => -p.avg), top: mx(p => p.top), ren: mx(p => p.ren), las: mx(p => p.las) };

      // 人が縦に並ぶ表。cols: medal name score avg cnt rate games。余った幅は、列の間に同じだけ配る
      function table(X, y, w, rs, a, b, cols, title, H0) {
        const R = P.slice(a, b), hh = H0 || 40 + R.length * rs, ga = cols.games, gn = ga ? ga[1] - ga[0] : 0; let z = Math.min(34, rs * .5) + 1, nw, sw, cw, rw, wd, sum;
        do { z--; nw = Math.min(270, z * 5 + 84); sw = z * 4.4; cw = Math.max(44, z * 1.7); rw = Math.max(80, z * 3); wd = cols.k.map(k => ({ medal: 70, name: nw, score: sw, avg: 92, cnt: cw * last, rate: rw * 3 }[k])); sum = wd.reduce((s, v) => s + v, 0) + 24; } while (z > 16 && sum + gn * 48 > w);
        const ex = ga ? 14 : Math.max(0, (w - sum) / wd.length), at = {}; let px = X + 10; cols.k.forEach((k, i) => { at[k] = px + (k === 'medal' || k === 'name' ? 0 : ex / 2); px += wd[i] + ex; });
        const gx0 = px, gw = ga ? (X + w - 8 - px) / gn : 0; card(X, y, w, hh); bar(X, y, w, 40, title); const hm = y + 21;
        if (at.score) T('スコア', at.score + sw - 4, hm, 18, SUBC, 'right'); if (at.avg) T('平均着順', at.avg + 46, hm, 18, SUBC, 'center');
        if (at.cnt) for (let k = 1; k <= last; k++) { const cx = at.cnt + (k - .5) * cw; x.fillStyle = rc(k); rr(cx - 20, hm - 13, 40, 25, 6); x.fill(); T(k + '着', cx, hm + 1, 16, '#fff', 'center', 900); }
        if (at.rate) ['トップ率', '連対率', 'ラス回避'].forEach((s, k) => T(s, at.rate + (k + .5) * rw, hm, 18, SUBC, 'center'));
        for (let k = 0; k < gn; k++) T(ga[0] + k + 1 + (gw > 90 ? '試合目' : ''), gx0 + (k + .5) * gw, hm, 18, SUBC, 'center', 700, gw > 90 ? JP : NUM);
        R.forEach((p, k) => {
          const t = y + 40 + k * rs, m = t + rs / 2, me = o.me === p.i, end = k === R.length - 1; if (me) { x.fillStyle = '#FFE9D6'; rr(X, t, w, rs, end ? [0, 0, 10, 10] : 0); x.fill(); x.fillStyle = OR; x.fillRect(X, t, 7, end ? rs - 8 : rs); } else if (k) { x.fillStyle = LINE; x.fillRect(X + 14, t - .75, w - 28, 1.5); }
          if (at.medal) { const ms = Math.min(62, rs * .76), cx = at.medal + 35; if (p.rank < 4 && medals[p.rank - 1]) x.drawImage(medals[p.rank - 1], cx - ms / 2, m - ms / 2, ms, ms); else { x.fillStyle = '#DFE6E4'; x.beginPath(); x.arc(cx, m, ms * .42, 0, 7); x.fill(); T(p.rank, cx, m + 1, ms * .5, SUBC, 'center', 800, NUM); } }
          const nx = at.name + (at.medal ? 4 : 10), nm = who(p, nx, m, nw - (me ? 78 : 12), z, INK); if (me) { x.fillStyle = OR; rr(nx + nm + 7, m - 13, 60, 26, 6); x.fill(); T('わたし', nx + nm + 37, m + 1, 16, '#fff', 'center', 900); }
          if (at.score) T(sgn(p.tot), at.score + sw - 4, m + 1, z * 1.28, col(p.tot), 'right', 800, NUM);
          const cell = (s, cx, cwid, hi) => { if (hi) { const h = Math.min(50, rs * .66); x.fillStyle = me ? '#FFD36E' : '#FBEFC9'; rr(cx - cwid / 2, m - h / 2, cwid, h, 7); x.fill(); } T(s, cx, m + 1, z, hi ? '#7A5600' : INK, 'center', 700, NUM); };
          if (at.avg) cell(p.avg.toFixed(2), at.avg + 46, 78, n > 1 && p.avg === B.avg); if (at.cnt) for (let j = 1; j <= last; j++) T(p.c[j], at.cnt + (j - .5) * cw, m + 1, z, p.c[j] ? INK : '#BCC8C5', 'center', 700, NUM);
          if (at.rate) ['top', 'ren', 'las'].forEach((f, j) => cell(pct(p[f]), at.rate + (j + .5) * rw, rw - 6, p[f] === B[f] && p[f] > 0));
          for (let j = 0; j < gn; j++) { const e = G[ga[0] + j], v = e.s[p.i], cx = gx0 + (j + .5) * gw; if (v == null) { T('·', cx, m, 20, '#BCC8C5', 'center'); continue; } const r = e.r[p.i], zc = Math.min(z * 1.05, gw * (gw > 84 ? .27 : .4), 34);
            if (gw > 84) { const two = rs > 80 && e.p[p.i] != null, ch = Math.min(30, zc * 1.05), my = two ? m - 13 : m; F(zc, 800, NUM); const tw = x.measureText(sgn(v)).width, s0 = cx - (ch + 7 + tw) / 2; chip(r, s0, my, ch); T(sgn(v), s0 + ch + 7, my + 1, zc, col(v), 'left', 800, NUM); if (two) T(e.p[p.i].toLocaleString() + '点', cx, m + 20, 18, SUBC, 'center'); }
            else if (rs >= 42) { const h = Math.min(22, rs * .36), up = Math.min(17, rs * .24); x.fillStyle = rc(r); rr(cx - 12, m - up - h / 2, 24, h, 5); x.fill(); T(r, cx, m - up + 1, h * .86, '#fff', 'center', 800, NUM); T(sgn(v), cx, m + Math.min(15, rs * .2), zc, col(v), 'center', 800, NUM); }
            else { x.fillStyle = rc(r); rr(cx - gw / 2 + 3, m + rs * .3, gw - 6, 4, 2); x.fill(); T(sgn(v), cx, m - 1, zc, col(v), 'center', 800, NUM); } }
        }); return hh;
      }
      // 試合が縦に並ぶ表。list=false: 列が人（8人まで）／ true: 列が着順（何人でも4列のまま）
      function games(X, y, w, rg, a, b, list, tot) {
        const h = 42 + (b - a) * rg + (tot ? 44 : 0), wl = rg < 32 ? 64 : 116, C = list ? last : n, cw = (w - wl - 10) / C, x0 = X + wl, mt = y + 42; card(X, y, w, h); bar(X, y, w, 42, wl < 100 ? '試合' : '試合結果');
        const pts = !list && cw >= 190 && rg >= 28, zc = Math.min(rg * (rg < 32 ? .82 : .64), list ? 26 : cw * .27, 30), ch = Math.min(28, rg * .78);
        for (let k = 0; k < C; k++) { const cx = x0 + (k + .5) * cw; if (list) { x.fillStyle = rc(k + 1); rr(cx - 30, y + 8, 60, 27, 6); x.fill(); T(k + 1 + '着', cx, y + 22, 18, '#fff', 'center', 900); } else { const me = P[k].i === o.me; if (me) { x.fillStyle = '#FFE9D6'; x.fillRect(x0 + k * cw + 2, y, cw - 4, h); } who(P[k], cx, y + 22, cw - 10, 22, me ? OR : INK, 'center'); } }
        for (let j = a; j < b; j++) { const e = G[j], t = mt + (j - a) * rg, m = t + rg / 2; if (j > a) { x.fillStyle = LINE; x.fillRect(X + 12, t - .5, w - 24, 1); } T(j + 1 + (wl > 100 ? '試合目' : ''), x0 - 14, m + 1, wl > 100 ? 18 : Math.min(19, rg * .72), SUBC, 'right', 700, wl > 100 ? JP : NUM);
          if (list) P.filter(p => e.s[p.i] != null).sort((p, r) => e.r[p.i] - e.r[r.i]).forEach((p, k) => { const cx = x0 + k * cw, me = p.i === o.me; if (me) { x.fillStyle = '#FFE0C6'; rr(cx + 2, t + 2, cw - 4, rg - 4, 6); x.fill(); } who(p, cx + 10, m, cw - 20 - zc * 2.7, Math.min(22, rg * .66), me ? OR : INK); T(sgn(e.s[p.i]), cx + cw - 10, m + 1, zc, col(e.s[p.i]), 'right', 800, NUM); });
          else P.forEach((p, k) => { const v = e.s[p.i], cx = x0 + (k + .5) * cw; if (v == null) { T('·', cx, m, 20, '#BCC8C5', 'center'); return; } F(zc, 800, NUM); const mw = x.measureText('−88.8').width, s0 = cx - (ch + 7 + mw + (pts ? 74 : 0)) / 2; chip(e.r[p.i], s0, m, ch); T(sgn(v), s0 + ch + 7 + mw, m + 1, zc, col(v), 'right', 800, NUM); if (pts && e.p[p.i] != null) T(e.p[p.i].toLocaleString(), s0 + ch + 7 + mw + 72, m + 1, 21, '#6F807D', 'right', 700, NUM); }); }
        if (tot) { const ty = y + h - 44; x.fillStyle = TEAL; x.fillRect(X + 12, ty, w - 24, 2.5); T('合計', x0 - 14, ty + 23, 19, INK, 'right', 900); P.forEach((p, k) => T(sgn(p.tot), x0 + (k + .5) * cw, ty + 24, Math.min(32, cw * .27), col(p.tot), 'center', 800, NUM)); } return h;
      }
      function chart(X, y, w, h) {
        card(X, y, w, h); T('スコアの推移', X + 16, y + 24, 21, TEAL, 'left', 900); const many = n > 10, on = p => !many || p.rank <= 5 || p.i === o.me, Q = P.filter(on); if (many) T('色つきは上位5人' + (o.me != null ? 'と、わたし' : ''), X + 160, y + 25, 16, SUBC);
        const V = P.flatMap(p => p.cum), lo = Math.min(...V), hi = Math.max(...V), nw = Math.min(150, w * .15), gx = k => X + 66 + (w - 66 - nw - 22) * k / g, gy = v => y + 50 + (h - 76) * (hi - v) / ((hi - lo) || 1), st = [10, 20, 50, 100, 200, 500, 1000].find(s => (hi - lo) / s <= Math.max(4, h / 80)) || 2000;
        for (let v = Math.ceil(lo / st) * st; v <= hi; v += st) { x.fillStyle = v ? '#E3EAE8' : '#93A5A1'; x.fillRect(gx(0), gy(v) - 1, gx(g) - gx(0), v ? 1.5 : 2); T((v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v), X + 56, gy(v) + 1, 18, SUBC, 'right', 700, NUM); }
        [...P].sort((p, r) => (p.i === o.me) - (r.i === o.me) || on(p) - on(r)).forEach(p => { const me = p.i === o.me, k0 = P.indexOf(p) % 10; x.strokeStyle = x.fillStyle = on(p) ? LC[k0] : '#D3DBD9'; x.globalAlpha = !on(p) || o.me == null || me ? 1 : .55; x.lineWidth = me ? 7 : on(p) ? 4.5 : 2.5; x.lineJoin = x.lineCap = 'round'; x.beginPath(); p.cum.forEach((v, k) => k ? x.lineTo(gx(k), gy(v)) : x.moveTo(gx(k), gy(v))); x.stroke(); x.globalAlpha = 1; if (on(p)) { x.beginPath(); x.arc(gx(g), gy(p.cum[g]), me ? 8 : 6, 0, 7); x.fill(); } });
        const lh = Math.min(28, (h - 50) / Q.length), E = Q.map(p => ({ p, y: gy(p.cum[g]) })).sort((p, r) => p.y - r.y); E.forEach((e, k) => { if (k) e.y = Math.max(e.y, E[k - 1].y + lh); }); for (let k = E.length - 1; k >= 0; k--) E[k].y = Math.min(E[k].y, k === E.length - 1 ? y + h - 18 : E[k + 1].y - lh);
        E.forEach(e => who(e.p, gx(g) + 14, e.y, nw - 2, Math.min(22, lh * .84), LC[P.indexOf(e.p) % 10]));
      }
      // ---- 見出しと足もと ----
      x.fillStyle = '#F1F5F3'; x.fillRect(0, 0, W, H); x.fillStyle = TEAL; x.fillRect(0, 0, W, HD); const no = L.length > 1 ? `　${qi + 1}/${L.length}枚目` : '', yk = dir === 'yoko', cy = yk ? 52 : 78;
      if (o.title !== false) { const [t, z] = fit(d.title, yk ? 800 : 640, 48, 28, 900); T(t, M, yk ? cy : 72, z, '#fff', 'left', 900); const tw = x.measureText(t).width; T(d.sub + no, yk ? M + tw + 34 : M, yk ? cy + 5 : 113, yk ? 25 : 23, '#CDE9EA'); } else T(d.sub + no, M, cy, 32, '#fff', 'left', 900);
      T('majasco.jp', W - M, cy, 42, '#fff', 'right', 800, NUM); T('麻雀のスコア記録アプリ まじゃすこ', M, H - FT / 2 - 2, 19, SUBC); T('登録なし・無料', W - M, H - FT / 2 - 2, 19, SUBC, 'right');
      // ---- 中身 ----
      const y0 = HD + GAP, fh = H - HD - FT - GAP * 2, ALL = ['medal', 'name', 'score', 'avg', 'cnt', 'rate']; let y = y0;
      if (q.k === 'tate') { y += table(M, y, IW, q.rs, 0, n, { k: ALL }, '順位と成績') + GAP; y += games(M, y, IW, q.rg, 0, g, q.list, !q.list) + GAP; chart(M, y, IW, y0 + fh - y); }
      else if (q.k === 'rank') { y += table(M, y, IW, q.rs, q.a, q.b, { k: ALL }, '順位と成績') + GAP; if (q.chart) chart(M, y, IW, y0 + fh - y); }
      else if (q.k === 'games') games(M, y, IW, q.rg, q.a, q.b, q.list, !q.list);
      else if (q.k === 'chart') chart(M, y, IW, fh);
      else if (q.k === 'split') { y += table(M, y, IW, q.rs, 0, n, { k: ['medal', 'name', 'score'], games: [0, g] }, '試合結果') + GAP; const h = y0 + fh - y, w = 800; table(M, y, w, (h - 40) / n, 0, n, { k: ['name', 'avg', 'cnt', 'rate'] }, '成績', h); chart(M + w + GAP, y, IW - w - GAP, h); }
      else if (q.k === 'uni') { y += table(M, y, IW, q.rs, 0, n, { k: ALL, games: [0, g] }, '順位と成績') + GAP; chart(M, y, IW, y0 + fh - y); }
      else if (q.k === 'side') { const w = 1010; table(M, y, w, q.rs, 0, n, { k: ALL }, '順位と成績'); chart(M + w + GAP, y, IW - w - GAP, fh); }
      else if (q.k === 'rank2') { const w = (IW - GAP) / 2, m = q.a + Math.ceil((q.b - q.a) / 2); table(M, y, w, q.rs, q.a, m, { k: ALL }, '順位と成績'); if (m < q.b) table(M + w + GAP, y, w, q.rs, m, q.b, { k: ALL }, '順位と成績'); }
      else if (q.k === 'matrix') table(M, y, IW, q.rs, 0, n, { k: ['medal', 'name', 'score'], games: [q.a, q.b] }, '試合結果');
      else if (q.k === 'list2') { const w = (IW - GAP) / 2, m = q.a + Math.ceil((q.b - q.a) / 2); games(M, y, w, q.rg, q.a, m, true); if (m < q.b) games(M + w + GAP, y, w, q.rg, m, q.b, true); }
      return c;
    });
  }
  window.MJShare = { pages, plan, best, calc };
})();

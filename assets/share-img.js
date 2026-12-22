/* 結果をまとめた画像。縦（1080×1440）と横（1920×1080）。どちらも 名前＝列・試合＝行 の同じ表。設計は docs/share-image.md
   MJShare.pages(d, o) → Canvas の配列（1枚に入り切らないときだけ2枚以上）／ MJShare.plan(d, 'tate'|'yoko') → 何枚になるか ／ MJShare.best(d) → おすすめの向き
     d = { title, sub, names: ['ゆうき'…], sanma, games: [{ s: [スコア…出ていない人は null], p: [点数… null 可] }] }
     o = { dir: 'tate'|'yoko', names: 'full'|'initial'|'hide'|'hideall', initials: ['Y'…], me: 番号|null, title: false で名前を出さない, scale } */
(function () {
  const M = 36, GAP = 12, INK = '#12343B', SUBC = '#5B6B68', LINE = '#D6E0DD', TEAL = '#0E5B69', OR = '#E75620', NEG = '#C62828', POS = '#1A237E';
  const RC = ['', '#D4A017', '#6E8CA8', '#A9B5B2', '#C92F42'], LC = ['#D9322E', '#1F6FD0', '#0F8A52', '#E08A00', '#7B4BC4', '#0C9BA8', '#C2398B', '#6B7A2E', '#8A5A34', '#4A5568'];
  const JP = '"Noto Sans JP","Hiragino Sans","Yu Gothic UI",sans-serif', NUM = '"MJNum",' + JP; let fontReady;
  const loadFont = () => fontReady || (fontReady = Promise.all([500, 600].map(w => new FontFace('MJNum', `url(/assets/fonts/barlow-condensed-${w}.woff2)`, { weight: String(w) }).load().then(f => document.fonts.add(f)).catch(() => 0))));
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
  // ---- 配置を決める。どの人数・試合数でも「順位と成績」「試合結果（名前＝列・試合＝行）」「推移」の同じ3つ ----
  const DIM = { tate: { W: 1080, H: 1440, HD: 112, FT: 36 }, yoko: { W: 1920, H: 1080, HD: 80, FT: 34 } };
  const RS = 19, RG = 14, CW = 31, WL = 44, HH = 32, TOT = 28, LW = 700;      // 下限: 順位の行・試合の行・人の列の幅。WL=試合番号の列、HH=表の見出し、TOT=合計の行、LW=横のときの左の列
  const nameH = cw => cw < 64 ? 88 : HH, chunk = (n, max) => { const k = Math.ceil(n / max), r = []; for (let i = 0, a = 0; i < k; i++) { const b = Math.round(n * (i + 1) / k); r.push([a, b]); a = b; } return r; };
  function layout(n, g, dir) {
    const D = DIM[dir], IW = D.W - M * 2, free = D.H - D.HD - D.FT - GAP * 2, out = [];
    if (dir === 'tate') {
      const cw = (IW - WL) / n, nh = nameH(cw); if (cw >= CW) for (let t = g < 4 ? 1.8 : 1.2; t >= 0; t -= .02) { const rs = RS + 27 * t, rg = RG + 30 * t, hc = free - GAP * 2 - HH - n * rs - nh - g * rg - TOT; if (hc >= 150 + 210 * t) return [{ k: 'tate', rs, rg, nh, hc }]; }
    } else {
      const w = IW - LW - GAP, cw = (w - WL) / n, nh = nameH(cw); if (cw >= CW) {
        const h1 = Math.max(nh + TOT + g * 42, HH + n * 40, 330); if (h1 <= 620) return [{ k: 'wide', h1, nh }];
        const rg = (free - nh - TOT) / g, rs = Math.min(46, (free - GAP - HH - 230) / n); if (rg >= RG && rs >= RS) return [{ k: 'side', rs, rg, nh }];
      }
    }
    const two = dir === 'yoko' ? 2 : 1, cap = Math.floor((free - HH) / RS) * two; if (dir === 'tate' && n <= 48) out.push({ k: 'rank', a: 0, b: n, rs: Math.min(46, (free - GAP - HH - 220) / n), chart: true }); else if (dir === 'yoko' && n <= 42) out.push({ k: 'rankc', rs: Math.min(46, (free - HH) / n) }); else { chunk(n, cap).forEach(([a, b]) => out.push({ k: 'rank', a, b, two, rs: Math.min(46, (free - HH) / Math.ceil((b - a) / two)) })); out.push({ k: 'chart' }); }
    chunk(n, Math.floor((IW - WL) / CW)).forEach(([p, q]) => { const nh = nameH((IW - WL) / (q - p)); chunk(g, Math.floor((free - nh - TOT) / RG)).forEach(([a, b]) => out.push({ k: 'games', p, q, a, b, nh, rg: Math.min(44, (free - nh - TOT) / (b - a)) })); }); return out;
  }
  const size = d => { const u = new Set(); d.games.forEach(g => g.s.forEach((v, i) => v != null && u.add(i))); return [u.size, d.games.length]; };
  const plan = (d, dir) => layout(...size(d), dir), best = d => plan(d, 'yoko').length < plan(d, 'tate').length ? 'yoko' : 'tate';
  async function pages(d, o = {}) {
    await loadFont(); const { G, P, last } = calc(d), dir = o.dir || best(d), { W, H, HD, FT } = DIM[dir], IW = W - M * 2, L = layout(P.length, G.length, dir), sc = o.scale || (dir === 'tate' ? 2 : 1.5), n = P.length, g = G.length;
    const medals = await Promise.all([1, 2, 3].map(k => new Promise(r => { const im = new Image(); im.onload = () => r(im); im.onerror = () => r(null); im.src = `/assets/medal/m${k}.webp`; })));
    return L.map((q, qi) => {
      const c = document.createElement('canvas'); c.width = W * sc; c.height = H * sc; const x = c.getContext('2d'); x.scale(sc, sc); x.textBaseline = 'middle';
      const F = (z, w, fam) => { x.font = `${w || 500} ${z}px ${fam || JP}`; }, rr = (a, b, w, h, r) => { x.beginPath(); x.roundRect(a, b, w, h, r); }, box = (a, b, w, h, f) => { x.fillStyle = f; x.fillRect(a, b, w, h); };
      const T = (s, a, b, z, col, al, w, fam) => { F(z, w, fam); x.fillStyle = col; x.textAlign = al || 'left'; x.fillText(s, a, b); }, N = (s, a, b, z, col, al, w) => T(s, a, b, z, col, al, w || 500, NUM);
      const wid = (s, z, fam) => { F(z, 500, fam); return x.measureText(s).width; };
      const fit = (s, mw, z, min, w) => { F(z, w); while (z > min && x.measureText(s).width > mw) F(--z, w); if (x.measureText(s).width > mw) { const a = [...s]; while (a.length > 1 && x.measureText(a.join('') + '…').width > mw) a.pop(); s = a.join('') + '…'; } return [s, z]; };
      const shown = p => o.names === 'initial' ? (o.initials && o.initials[p.i]) || [...p.nm][0] : o.names === 'hideall' ? null : o.names === 'hide' ? (p.i === o.me ? p.nm : null) : p.nm;
      const back = (a, b, h) => { const w = h * .74; x.fillStyle = '#fff'; rr(a + 1.5, b - h / 2 - 2, w, h, h * .16); x.fill(); x.strokeStyle = '#C9B58A'; x.lineWidth = 1; x.stroke(); x.fillStyle = '#F2B700'; rr(a, b - h / 2, w, h, h * .16); x.fill(); };      // 伏せた人＝裏向きの牌
      const who = (p, a, b, mw, z, col, al) => {
        const s = shown(p); if (s) { const [t, v] = fit(s, mw, z, Math.min(z, 11)); T(t, a, b, v, col, al); return x.measureText(t).width; }
        const h = z * 1.15, t = p.rank + '位', w = h * .74 + 5 + wid(t, z * .9), a0 = al === 'center' ? a - w / 2 : a; back(a0, b, h); T(t, a0 + h * .74 + 5, b, z * .9, col); return w; };
      const card = (X, y, w, h) => { x.fillStyle = '#fff'; rr(X, y, w, h, 6); x.fill(); }, bar = (X, y, w, h) => { x.fillStyle = '#DCE9E6'; rr(X, y, w, h, [6, 6, 0, 0]); x.fill(); };
      const rc = r => RC[r === last ? 4 : Math.min(r, 4)], tint = r => ['', '#FBECBC', '#E2EAF2', '#EFF2F1', '#FADDDE'][r === last ? 4 : Math.min(r, 4)], col = v => v < 0 ? NEG : POS;

      // 順位と成績（人が行）
      function rank(X, y, w, rs, a, b) {
        const R = P.slice(a, b), h = HH + R.length * rs, mw = Math.max(26, Math.min(50, rs * 1.1)), hm = y + HH / 2 + 1; let z = Math.min(23, Math.max(14, rs * .56)) + .5, hz, wd;
        do { z -= .5; hz = Math.min(15, Math.max(12.5, z * .72)); wd = [mw + 6, z * 5.2 + 58, z * 3.8, hz * 4 + 14, ...Array(last).fill(Math.max(28, z * 1.45)), ...Array(3).fill(Math.max(hz * 4 + 8, z * 2.6))]; } while (z > 13 && wd.reduce((s, v) => s + v, 0) > w - 20);
        const ex = Math.max(0, (w - 20 - wd.reduce((s, v) => s + v, 0)) / (wd.length - 1)), cx = []; let px = X + 8; wd.forEach((v, i) => { cx.push(i < 2 ? px : px + (v + ex) / 2); px += v + (i ? ex : 0); });
        card(X, y, w, h); bar(X, y, w, HH); T('順位と成績', X + 12, hm, 16, TEAL, 'left', 700); T('スコア', cx[2] + z * 1.75, hm, hz, SUBC, 'right'); T('平均着順', cx[3], hm, hz, SUBC, 'center'); for (let k = 1; k <= last; k++) { x.fillStyle = rc(k); rr(cx[3 + k] - 15, hm - 11, 30, 20, 4); x.fill(); T(k + '着', cx[3 + k], hm, 13, '#fff', 'center'); } ['トップ率', '連対率', 'ラス回避'].forEach((s, k) => T(s, cx[4 + last + k], hm, hz, SUBC, 'center'));
        R.forEach((p, k) => { const t = y + HH + k * rs, m = t + rs / 2, me = o.me === p.i; if (me) { box(X, t, w, rs, '#FFE9D6'); box(X, t, 5, rs, OR); } if (k) box(X + 8, t - .5, w - 16, 1, LINE);
          const ms = Math.min(50, rs * .86), mx = X + 10 + mw / 2; if (p.rank < 4 && medals[p.rank - 1]) x.drawImage(medals[p.rank - 1], mx - ms / 2, m - ms / 2, ms, ms); else N(p.rank, mx, m + 1, z, SUBC, 'center');
          const nw = who(p, cx[1], m, wd[1] + ex - (me ? 54 : 8), z, INK); if (me) { x.fillStyle = OR; rr(cx[1] + nw + 5, m - 9, 42, 18, 4); x.fill(); T('わたし', cx[1] + nw + 26, m + .5, 12, '#fff', 'center'); }
          N(sgn(p.tot), cx[2] + z * 1.75, m + 1, z * 1.18, col(p.tot), 'right', 600); N(p.avg.toFixed(2), cx[3], m + 1, z, INK, 'center'); for (let j = 1; j <= last; j++) N(p.c[j], cx[3 + j], m + 1, z, p.c[j] ? INK : '#B4C1BE', 'center'); ['top', 'ren', 'las'].forEach((f, j) => N(pct(p[f]), cx[4 + last + j], m + 1, z, INK, 'center')); });
        return h;
      }
      // 試合結果（名前が列・試合が行）。マスの色＝着順
      const wmax = Math.max(...G.flatMap(e => e.s.filter(v => v != null).map(v => wid(sgn(v), 100, NUM)))) / 100, tmax = Math.max(...P.map(p => wid(sgn(p.tot), 100, NUM))) / 100;
      function games(X, y, w, rg, a, b, p0, p1, nh) {
        const Q = P.slice(p0, p1), C = Q.length, cw = (w - WL) / C, x0 = X + WL, mt = y + nh, h = nh + (b - a) * rg + TOT, nz = Math.min(19, Math.max(14, cw * .17)); card(X, y, w, h); bar(X, y, w, nh); T('試合', X + WL / 2, y + nh / 2 + 1, 14, TEAL, 'center', 700);
        const vert = nh > HH && Q.some(p => { const s = shown(p); return !s || wid(s, 14) > cw - 4; });
        Q.forEach((p, k) => { const cx = x0 + (k + .5) * cw, me = p.i === o.me, cl = me ? OR : INK; if (me) box(x0 + k * cw, y, cw, h, '#FFE9D6'); if (!vert) return who(p, cx, y + nh / 2 + 1, cw - 6, nz, cl, 'center'); const s = shown(p); if (!s) { back(cx - 8, y + nh / 2 - 12, 22); T(p.rank + '位', cx, y + nh / 2 + 16, 13, cl, 'center'); return; }
          const A = [...s].slice(0, 9), z = Math.min(15, cw * .5, (nh - 10) / A.length); A.forEach((ch, j) => { const yy = y + nh / 2 + (j - (A.length - 1) / 2) * z; if (/[ーｰ\-〜~]/.test(ch)) { x.save(); x.translate(cx, yy); x.rotate(Math.PI / 2); T(ch, 0, 0, z, cl, 'center'); x.restore(); } else T(ch, cx, yy, z, cl, 'center'); }); });
        const zc = Math.min(22, rg * .86, (cw - 5) / wmax), chip = cw >= zc * (wmax + 1.1) + 8, pts = cw >= 150 && rg >= 18 && G.some(e => e.p.some(v => v != null)), pz = zc * .82, gapY = rg > 24 ? 1.5 : .5;
        for (let j = a; j < b; j++) { const e = G[j], t = mt + (j - a) * rg, m = t + rg / 2; N(j + 1, X + WL / 2, m + 1, Math.min(18, rg * .84), SUBC, 'center');
          Q.forEach((p, k) => { const v = e.s[p.i], cx = x0 + (k + .5) * cw, r = e.r[p.i]; if (v == null) return; box(x0 + k * cw + 1, t + gapY, cw - 2, rg - gapY * 2, tint(r)); if (!chip) return N(sgn(v), cx, m + 1, zc, col(v), 'center');
            const sw = zc * wmax, tw = zc * .6 + 8 + sw + (pts ? pz * 2.9 : 0), s0 = cx - tw / 2; N(r, s0 + zc * .3, m + 1, zc * .92, rc(r) === RC[3] ? '#7D8B88' : r === 1 ? '#9A6E00' : rc(r), 'center', 600); N(sgn(v), s0 + zc * .6 + 8 + sw, m + 1, zc, col(v), 'right'); if (pts && e.p[p.i] != null) N(e.p[p.i].toLocaleString(), s0 + tw, m + 1.5, pz, '#6F807D', 'right'); });
          if (j > a) box(X + 6, t - .5, w - 12, 1, (j - a) % 5 ? '#E6ECEA' : '#B9C9C5'); }
        for (let k = 0; k <= C; k++) box(x0 + k * cw - .5, y + (k % C ? 6 : 0), 1, h - (k % C ? 6 : 0), LINE); const ty = y + h - TOT; box(X + 4, ty, w - 8, 2, TEAL); T('合計', X + WL / 2, ty + TOT / 2 + 1, 14, INK, 'center'); Q.forEach((p, k) => N(sgn(p.tot), x0 + (k + .5) * cw, ty + TOT / 2 + 2, Math.min(24, (cw - 3) / tmax), col(p.tot), 'center', 600)); return h;
      }
      function chart(X, y, w, h) {
        card(X, y, w, h); T('スコアの推移', X + 12, y + 18, 16, TEAL, 'left', 700); const many = n > 12, on = p => !many || p.rank <= 5 || p.i === o.me, Q = P.filter(on); if (many) T('色つきは上位5人' + (o.me != null ? 'と、わたし' : ''), X + 122, y + 19, 13, SUBC);
        const V = P.flatMap(p => p.cum), lo = Math.min(...V), hi = Math.max(...V), nw = 104, gx = k => X + 50 + (w - 50 - nw - 14) * k / g, gy = v => y + 36 + (h - 54) * (hi - v) / ((hi - lo) || 1), st = [10, 20, 50, 100, 200, 500, 1000].find(s => (hi - lo) / s <= Math.max(4, h / 70)) || 2000;
        for (let v = Math.ceil(lo / st) * st; v <= hi; v += st) { box(gx(0), gy(v) - .5, gx(g) - gx(0), v ? 1 : 1.5, v ? '#E3EAE8' : '#93A5A1'); N((v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v), X + 43, gy(v) + 1, 15, SUBC, 'right'); }
        [...P].sort((p, r) => (p.i === o.me) - (r.i === o.me) || on(p) - on(r)).forEach(p => { const me = p.i === o.me; x.strokeStyle = x.fillStyle = on(p) ? LC[P.indexOf(p) % 10] : '#D3DBD9'; x.globalAlpha = !on(p) || o.me == null || me ? 1 : .6; x.lineWidth = me ? 5 : on(p) ? 3 : 1.5; x.lineJoin = x.lineCap = 'round'; x.beginPath(); p.cum.forEach((v, k) => k ? x.lineTo(gx(k), gy(v)) : x.moveTo(gx(k), gy(v))); x.stroke(); x.globalAlpha = 1; if (on(p)) { x.beginPath(); x.arc(gx(g), gy(p.cum[g]), me ? 6 : 4, 0, 7); x.fill(); } });
        const lh = Math.min(20, (h - 40) / Q.length), E = Q.map(p => ({ p, y: gy(p.cum[g]) })).sort((p, r) => p.y - r.y); E.forEach((e, k) => { if (k) e.y = Math.max(e.y, E[k - 1].y + lh); }); for (let k = E.length - 1; k >= 0; k--) E[k].y = Math.min(E[k].y, k === E.length - 1 ? y + h - 12 : E[k + 1].y - lh);
        E.forEach(e => who(e.p, gx(g) + 10, e.y, nw, Math.min(16, lh * .9), LC[P.indexOf(e.p) % 10]));
      }
      // ---- 見出しと足もと ----
      box(0, 0, W, H, '#EDF3F0'); box(0, 0, W, HD, TEAL); const no = L.length > 1 ? `　${qi + 1}/${L.length}枚目` : '', yk = dir === 'yoko', cy = yk ? 41 : 66;
      if (o.title !== false) { const [t, z] = fit(d.title, yk ? 800 : 660, yk ? 38 : 36, 24, 700); T(t, M, yk ? cy : 58, z, '#fff', 'left', 700); const tw = x.measureText(t).width; T(d.sub + no, yk ? M + tw + 28 : M, yk ? cy + 4 : 92, yk ? 21 : 19, '#CDE9EA'); } else T(d.sub + no, M, cy, 26, '#fff');
      N('majasco.jp', W - M, cy, 34, '#fff', 'right', 600); T('麻雀のスコア記録アプリ まじゃすこ', M, H - FT / 2 - 1, 15, SUBC); T('登録なし・無料', W - M, H - FT / 2 - 1, 15, SUBC, 'right');
      // ---- 中身 ----
      const y0 = HD + GAP, fh = H - HD - FT - GAP * 2; let y = y0;
      if (q.k === 'tate') { y += rank(M, y, IW, q.rs, 0, n) + GAP; y += games(M, y, IW, q.rg, 0, g, 0, n, q.nh) + GAP; chart(M, y, IW, y0 + fh - y); }
      else if (q.k === 'wide') { rank(M, y, LW, (q.h1 - HH) / n, 0, n); games(M + LW + GAP, y, IW - LW - GAP, (q.h1 - q.nh - TOT) / g, 0, g, 0, n, q.nh); y += q.h1 + GAP; chart(M, y, IW, y0 + fh - y); }
      else if (q.k === 'side') { y += rank(M, y, LW, q.rs, 0, n) + GAP; chart(M, y, LW, y0 + fh - y); games(M + LW + GAP, y0, IW - LW - GAP, q.rg, 0, g, 0, n, q.nh); }
      else if (q.k === 'rank') { const w = q.two === 2 ? (IW - GAP) / 2 : IW, m = q.two === 2 ? q.a + Math.ceil((q.b - q.a) / 2) : q.b; y += rank(M, y, w, q.rs, q.a, m) + GAP; if (m < q.b) rank(M + w + GAP, y0, w, q.rs, m, q.b); if (q.chart) chart(M, y, IW, y0 + fh - y); }
      else if (q.k === 'rankc') { rank(M, y, LW + 100, q.rs, 0, n); chart(M + LW + 100 + GAP, y, IW - LW - 100 - GAP, fh); }
      else if (q.k === 'chart') chart(M, y, IW, fh); else games(M, y, IW, q.rg, q.a, q.b, q.p, q.q, q.nh);
      return c;
    });
  }
  window.MJShare = { pages, plan, best, calc };
})();

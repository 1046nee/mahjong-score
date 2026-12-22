/* 「牌の原っぱ」のデザインの部品（画像づくりの HTML で使う）。考え方は docs/design-basics.md
   fukidashi(el): el のうしろに、左右非対称にふくらんだ紙を敷く（角丸の四角・線・影は使わない）
     data-paper=色 / data-seed=形の種 / data-puff=ふくらみ（既定 .06） / data-tail="x,y"（しゃべっている人の方向。el の左上からの画素）
   指定した字は <em>（大事な言葉＝色）・<mark>（蛍光ペンの丸い線）・<ruby>（ふりがな） */
function rnd(s) { return () => (s = (s * 16807) % 2147483647) / 2147483647; }
function fukidashi(el) {
  const w = el.offsetWidth, h = el.offsetHeight, r = rnd((+el.dataset.seed || 3) * 7919), pf = +el.dataset.puff || .06, col = el.dataset.paper || '#FFFBE8', m = 60;
  // 四辺の真ん中をふくらませ、角ごとに丸みを変える（超楕円の点を、なめらかな曲線でつなぐ）
  const N = 44, ph = [r() * 6.28, r() * 6.28], P = [];
  for (let i = 0; i < N; i++) {      // 角の無い四角（超楕円）に、ゆっくりしたゆがみを足す。細かいゆがみは角ばって見えるので入れない
    const a = i / N * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), e = 2 / 3.1, k = 1 + pf * .30 * Math.sin(2 * a + ph[0]) + pf * .28 * Math.sin(3 * a + ph[1]);
    P.push([w / 2 + Math.sign(c) * Math.pow(Math.abs(c), e) * (w / 2) * (1 + (k - 1) * .5), h / 2 + Math.sign(s) * Math.pow(Math.abs(s), e) * (h / 2) * (k + pf * .9)]);
  }
  let d = `M${P[0]}`; for (let i = 0; i < N; i++) { const a = P[(i + N - 1) % N], b = P[i], c = P[(i + 1) % N], e = P[(i + 2) % N]; d += `C${b[0] + (c[0] - a[0]) / 6},${b[1] + (c[1] - a[1]) / 6} ${c[0] - (e[0] - b[0]) / 6},${c[1] - (e[1] - b[1]) / 6} ${c[0]},${c[1]}`; }
  let tail = '';
  if (el.dataset.tail) {      // しっぽ: 短くて太く、少し曲がる
    const [tx, ty] = el.dataset.tail.split(',').map(Number), cx = Math.max(w * .2, Math.min(w * .8, tx)), cy = ty > h / 2 ? h * .82 : h * .18, dx = tx - cx, dy = ty - cy, L = Math.hypot(dx, dy) || 1, nx = -dy / L * 20, ny = dx / L * 20;
    tail = `<path d="M${cx + nx},${cy + ny}Q${cx + dx * .55 + nx * .9},${cy + dy * .6 + ny * .6} ${tx},${ty}Q${cx + dx * .45 - nx * .3},${cy + dy * .55 - ny * .3} ${cx - nx},${cy - ny}Z" fill="${col}"/>`;
  }
  const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('width', w + m * 2); s.setAttribute('height', h + m * 2); s.setAttribute('viewBox', `${-m} ${-m} ${w + m * 2} ${h + m * 2}`);
  s.style.cssText = `position:absolute;left:${-m}px;top:${-m}px;z-index:-1;overflow:visible`; s.innerHTML = tail + `<path d="${d}Z" fill="${col}"/>`; el.style.isolation = 'isolate'; el.prepend(s);
}
addEventListener('load', () => document.fonts.ready.then(() => { document.querySelectorAll('[data-paper]').forEach(fukidashi); document.body.dataset.ok = 1; }));

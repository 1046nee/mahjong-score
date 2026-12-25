/* まじゃすこ / サイコロ（2026-12-24〜）。アプリ（index.html の openDice）が、開いた時に読み込む。見本 /lab/feel.html も同じものを使う。
   - 卓の絵（assets/dice/table.webp）は、tools/b3d/dice3d.py で描いた3Dの絵。4人（男女男女。服は赤・青・黄・緑）が全部入る。サイコロは、その上に同じカメラで描く（WebGL2）
   - 手前の「自分」（A）から、A→B→C→D の順に、合計の目だけ数える
   - 転がり方（assets/dice/roll.json）は、tools/b3d/dice_sim.py の物理の計算。目は乱数で先に決め、面の付け方を変えて出す（転がり方で目はかたよらない）
   - 見た目だけの部品。記録や計算には触らない。振った記録は、ページを開いている間だけ覚える（ゲームごと） */
(function () {
  'use strict';
  const BASE = '/assets/dice/';
  // ---- カメラと卓（tools/b3d/dice3d.py の cam.json と同じ数。高さは、マットの面が0） ----
  const CAM = { lens: 82, sensor: 36, w: 1200, h: 980, loc: [0, -4.024, 3.615], up: [0, 0.68224, 0.73112], back: [0, -0.73112, 0.68224] };
  const LIGHT = [-0.45835, -0.29893, 0.83699], WALL = { y: 0.284, x: 0.1964, d: 0.0327, h: 0.0696 };
  const ZOOM = 2.3, SEAT = ['自分', '右の人', '対面', '左の人'], SHORT = ['自分', '右', '対面', '左'];
  // 席の色（絵の服と同じ色み。緑だけ、白い字が読めるように濃くした）と、その上の字の色
  const COL = ['#D8322C', '#2461D6', '#F7BE1E', '#37852A'], TXT = ['#FFFFFF', '#FFFFFF', '#3A2A00', '#FFFFFF'];
  const FX = 2 * CAM.lens / CAM.sensor, FY = FX * CAM.w / CAM.h;
  // 卓の上の点 → 絵の中の場所（左上が 0,0・右下が 1,1）
  function proj(x, y, z) {
    const a = x - CAM.loc[0], b = y - CAM.loc[1], c = z - CAM.loc[2], w = -(CAM.back[1] * b + CAM.back[2] * c);
    return [0.5 + 0.5 * FX * a / w, 0.5 - 0.5 * FY * (CAM.up[1] * b + CAM.up[2] * c) / w];
  }
  const CTR = proj(0, 0, 0.03);
  const seatOrder = three => (three ? [0, 1, 3] : [0, 1, 2, 3]);
  // 目の合計から、振った人から見た席（反時計回りに 自分→右→対面→左。三麻は 自分→右→左）
  function seatOf(sum, three) { const o = seatOrder(three); return o[(sum - 1) % o.length]; }
  const letter = (s, three) => 'ABCD'[seatOrder(three).indexOf(s)] || '';      // 自分＝A。数える順に B・C・D（三麻は、左の人が C）
  const hue = s => `--c:${COL[s]};--t:${TXT[s]}`, badge = (s, three) => `<b class="dz-lt" style="${hue(s)}">${letter(s, three)}</b>`;

  const CSS = `
.dz { display: flex; flex-direction: column; }
.dz-stage { position: relative; aspect-ratio: 1200 / 980; margin: 0 calc(var(--sx, 16px) * -1); overflow: hidden; background: #DDF7FB; cursor: pointer; touch-action: manipulation; -webkit-tap-highlight-color: transparent; user-select: none; -webkit-user-select: none; }
.dz-cam { position: absolute; inset: 0; transform-origin: ${(CTR[0] * 100).toFixed(2)}% ${(CTR[1] * 100).toFixed(2)}%; will-change: transform; }
.dz-cam img { position: absolute; display: block; pointer-events: none; } .dz-cam img.bg { inset: 0; width: 100%; height: 100%; }
.dz-cam img.joy { opacity: 0; transition: opacity .16s; } .dz-cam img.joy.on { opacity: 1; }
.dz-cam svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }
.dz-wall { fill: var(--c); stroke: #FFFFFF; stroke-width: 6; stroke-linejoin: round; opacity: 0; transition: opacity .07s; } .dz-wall.on { opacity: .8; } .dz-wall.fix { opacity: .86; animation: dzGlow 1s ease-in-out infinite alternate; }
@keyframes dzGlow { to { opacity: .5; } }
.dz-gl, .dz-ov { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }
.dz-lt { flex: none; width: 20px; height: 20px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; background: var(--c); color: var(--t); font-size: 12.5px; font-weight: 900; line-height: 1; }
.dz-lb { position: absolute; height: 24px; padding: 0 8px 0 2px; border-radius: 12px; background: rgba(255,255,255,.96); color: #1F2A28; box-shadow: 0 1px 3px rgba(20,50,50,.24); font-size: 12px; font-weight: 800; line-height: 1; display: flex; align-items: center; gap: 4px; white-space: nowrap; transition: opacity .16s, box-shadow .12s, transform .2s cubic-bezier(.2,1.6,.4,1); font-variant-numeric: tabular-nums; }
.dz-lb.p0 { left: 50%; top: 93.6%; transform: translate(-50%, -50%); } .dz-lb.p1 { right: 2.4%; top: 72%; transform: translateY(-50%); transform-origin: 100% 50%; } .dz-lb.p2 { left: 62%; top: 8.5%; transform: translateY(-50%); transform-origin: 0 50%; } .dz-lb.p3 { left: 2.4%; top: 72%; transform: translateY(-50%); transform-origin: 0 50%; }
.dz-lb::before { content: ''; position: absolute; width: 9px; height: 9px; background: inherit; transform: rotate(45deg); border-radius: 2px; } .dz-lb.p0::before { display: none; } .dz-lb.p1::before { top: -4px; right: 26px; } .dz-lb.p2::before { left: -3px; top: 7px; } .dz-lb.p3::before { top: -4px; left: 26px; }
.dz-lb > * { position: relative; } .dz-lb i { font-style: normal; }
.dz-lb .n { display: flex; gap: 2px; } .dz-lb .n:empty { display: none; } .dz-lb u { text-decoration: none; min-width: 17px; height: 17px; padding: 0 2.5px; border-radius: 9px; display: flex; align-items: center; justify-content: center; background: #E9EFED; color: #4F5C5A; font-size: 11px; font-weight: 800; transform: scale(0); transition: transform .13s ease-out; } .dz-lb u.in { transform: none; } .dz-lb u.now, .dz-lb u.hit { background: var(--c); color: var(--t); } .dz-lb u.now { transform: scale(1.55); z-index: 1; }
.dz-lb.on { box-shadow: 0 0 0 2px var(--c); } .dz-lb.fix { box-shadow: 0 0 0 3px var(--c), 0 4px 12px rgba(20,50,50,.32); } .dz-lb.p0.fix { transform: translate(-50%, -50%) scale(1.14); } .dz-lb.p1.fix, .dz-lb.p2.fix, .dz-lb.p3.fix { transform: translateY(-50%) scale(1.14); }
.dz-stage.go .dz-lb { opacity: 0; }
.dz-kira { position: absolute; width: 14px; height: 14px; margin: -7px 0 0 -7px; pointer-events: none; opacity: 0; } .dz-kira.on { animation: dzKira .8s ease-out both; }
@keyframes dzKira { 0% { opacity: 0; transform: translate(0,0) scale(.2) rotate(0); } 25% { opacity: 1; } 100% { opacity: 0; transform: translate(var(--dx), var(--dy)) scale(1.15) rotate(80deg); } }
.dz-res { height: 62px; display: flex; align-items: center; justify-content: center; gap: 9px; text-align: center; font-size: 13px; font-weight: 700; color: #4F5C5A; line-height: 1.5; }
.dz-res svg { width: 32px; height: 32px; display: block; } .dz-res .eq { font-size: 13px; font-weight: 800; color: #6B7A77; margin-left: 2px; } .dz-res .sum { font-size: 36px; font-weight: 900; color: #1F2A28; font-variant-numeric: tabular-nums; min-width: 42px; line-height: 1; }
.dz-res .to { min-width: 98px; height: 38px; padding: 0 16px 1px; border-radius: 19px; display: inline-flex; align-items: center; justify-content: center; background: #EEF2F1; color: #9AA6A4; font-size: 18px; font-weight: 900; } .dz-res .to { gap: 7px; } .dz-res .to b { font-size: 22px; } .dz-res .to.on { background: var(--c); color: var(--t); animation: dzPop .35s cubic-bezier(.2,1.6,.4,1); } .dz-res .od { display: inline-flex; align-items: center; gap: 4px; margin-top: 3px; } .dz-res .od svg { width: 10px; height: 10px; }
@keyframes dzPop { from { transform: scale(.8); } }
.dz-log { height: 159px; margin: 0 calc(var(--sx, 16px) * -1); border-top: 1px solid var(--ln, #DDE7E4); overflow-y: auto; overscroll-behavior: contain; scrollbar-width: none; } .dz-log::-webkit-scrollbar { display: none; }
.dz-log table { width: 100%; border-collapse: separate; border-spacing: 0; table-layout: fixed; }
.dz-log th { position: sticky; top: 0; z-index: 1; height: 27px; background: #F1F6F4; color: #5C6B68; font-size: 11.5px; font-weight: 700; text-align: center; border-bottom: 1px solid var(--ln, #DDE7E4); } .dz-log td { height: 32px; text-align: center; font-size: 14px; font-weight: 700; color: #1F2A28; border-bottom: 1px solid #EDF3F1; font-variant-numeric: tabular-nums; }
.dz-log td svg { width: 20px; height: 20px; vertical-align: middle; margin: 0 2px; } .dz-log td.s { font-size: 17px; font-weight: 900; } .dz-log td.w { font-weight: 800; } .dz-log td.w span { display: inline-flex; align-items: center; gap: 6px; min-width: 66px; } .dz-log tr.new td { background: #FFF6D6; } .dz-log tr.in td { animation: dzRow .3s ease-out; } .dz-log tr.none td { color: transparent; }
@keyframes dzRow { from { background: #FFE27A; } }
.dz-clr { position: absolute; right: 0; top: 0; height: 27px; padding: 0 9px 0 4px; border: 0; background: none; font: inherit; color: var(--pc, #177083); cursor: pointer; }
:where(.dz-roll) { display: block; width: 100%; height: 48px; border: 0; border-radius: 14px; background: var(--pc, #177083); color: #fff; font: inherit; font-size: 16px; font-weight: 800; cursor: pointer; }
.dz .dz-roll { margin-top: 12px; transition: opacity .15s; } .dz .dz-roll.wait { opacity: .5; }
@media (max-height: 760px) { .dz-log { height: 95px; } .dz-res { height: 54px; } } @media (max-height: 700px) { .dz-stage { aspect-ratio: 1200 / 860; background: #DFFBFF; } .dz-cam, .dz-gl { left: 6.12%; right: auto; width: 87.76%; } .dz-cam img.bg { -webkit-mask-image: linear-gradient(90deg, transparent, #000 5%, #000 95%, transparent); mask-image: linear-gradient(90deg, transparent, #000 5%, #000 95%, transparent); } } @media (max-height: 600px) { .dz-log { height: 63px; } }
@media (max-width: 360px) { .dz-lb { height: 22px; font-size: 11px; gap: 3px; padding-right: 6px; } .dz-lb .dz-lt { width: 18px; height: 18px; font-size: 11.5px; } .dz-lb u { min-width: 15px; height: 15px; padding: 0 2px; font-size: 10px; } .dz-lb .n { gap: 1px; } .dz-res { font-size: 12px; } }
@media (prefers-reduced-motion: reduce) { .dz-lb u { transition: none; } .dz-wall.fix, .dz-kira.on, .dz-res .to.on, .dz-log tr.in td { animation: none; } }
`;
  function css() { if (document.getElementById('dz-css')) return; const st = document.createElement('style'); st.id = 'dz-css'; st.textContent = CSS; document.head.appendChild(st); }

  // ---- 小さいサイコロの絵（結果の行・記録の表） ----
  const PIP = { 1: [[50, 50]], 2: [[29, 29], [71, 71]], 3: [[26, 26], [50, 50], [74, 74]], 4: [[29, 29], [71, 29], [29, 71], [71, 71]], 5: [[27, 27], [73, 27], [50, 50], [27, 73], [73, 73]], 6: [[30, 25], [70, 25], [30, 50], [70, 50], [30, 75], [70, 75]] };
  const face = n => `<svg viewBox="0 0 100 100" aria-hidden="true"><rect x="4" y="4" width="92" height="92" rx="20" fill="#FBF8F0" stroke="#C9C3B2" stroke-width="5"/>${PIP[n].map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="${n === 1 ? 17 : 9.5}" fill="${n === 1 ? '#D02B3C' : '#25302E'}"/>`).join('')}</svg>`;

  // ---- 牌の山（席ごと）の、絵の中の形 ----
  function wallPath(s) {
    const c = [1, 0, -1, 0][s], d = [0, 1, 0, -1][s], P = [];
    for (const x of [-WALL.x, WALL.x]) for (const y of [-WALL.y - WALL.d, -WALL.y + WALL.d]) for (const z of [0, WALL.h]) { const p = proj(x * c - y * d, x * d + y * c, z); P.push([p[0] * CAM.w, p[1] * CAM.h]); }
    P.sort((a, b) => a[0] - b[0] || a[1] - b[1]); const H = [], cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    for (const L of [P, P.slice().reverse()]) { const q = []; for (const p of L) { while (q.length > 1 && cr(q[q.length - 2], q[q.length - 1], p) <= 0) q.pop(); q.push(p); } q.pop(); H.push(...q); }
    return H.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('') + 'Z';
  }
  // きらきらを出す所（その人の頭のあたり。絵の中の割合）と、よろこぶ絵の切り抜き（tools/b3d/dice3d.py の絵から、人のまわりだけ）。場所は assets/dice/ の絵とそろえる。名札の場所は CSS の .p0〜.p3
  const HEAD = [[50, 70], [77, 35], [50, 15], [23, 36]];
  const PATCH = { 0: [0.34278, 0.54014, 0.39, 0.45986], 1: [0.66167, 0.22517, 0.20444, 0.37279], 2: [0.36722, 0.00952, 0.32056, 0.34694], 3: [0.13833, 0.22925, 0.27333, 0.4034], no2: [0.40611, 0.0102, 0.30111, 0.3619] };      // [左, 上, 幅, 高さ]（tools/b3d/dice_patch.py が書きかえる）

  function html(three, hist) {
    css();
    const seats = seatOrder(three), pat = (k, cls, src, joy) => `<img class="${cls}" ${joy ? `data-joy="${k}"` : ''} src="${BASE + src}" alt="" style="left:${PATCH[k][0] * 100}%;top:${PATCH[k][1] * 100}%;width:${PATCH[k][2] * 100}%;height:${PATCH[k][3] * 100}%">`;
    return `<div class="dz" data-three="${three ? 1 : 0}"><div class="dz-stage" aria-hidden="true">
      <div class="dz-cam"><img class="bg" src="${BASE}table.webp" alt="">${three ? pat('no2', 'no2', 'no2.webp') : ''}${seats.map(s => pat(s, 'joy', `j${s}.webp`, true)).join('')}
        <svg viewBox="0 0 ${CAM.w} ${CAM.h}" preserveAspectRatio="none" aria-hidden="true">${seats.map(s => `<path class="dz-wall" data-w="${s}" style="${hue(s)}" d="${wallPath(s)}"/>`).join('')}</svg></div>
      <canvas class="dz-gl" aria-hidden="true"></canvas>
      <div class="dz-ov">${seats.map(s => `<span class="dz-lb p${s}" data-s="${s}" style="${hue(s)}">${badge(s, three)}<i>${SHORT[s]}</i><span class="n"></span></span>`).join('')}${Array.from({ length: 8 }, () => '<svg class="dz-kira" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 0Q11.4 8.6 20 10Q11.4 11.4 10 20Q8.6 11.4 0 10Q8.6 8.6 10 0Z" fill="#FFC93C"/></svg>').join('')}</div></div>
      <div class="dz-res" data-role="res" aria-live="polite"></div>
      <div class="dz-log" data-role="log" tabindex="0" aria-label="振った記録"></div>
      <button type="button" class="confirm-btn dz-roll" data-role="roll">サイコロを振る</button></div>`;
  }

  // ================= 3Dのサイコロ =================
  const VS = `#version 300 es
in vec3 aP; in vec3 aN; uniform mat3 uR, uV; uniform vec3 uT, uC, uZ; uniform float uA; uniform vec2 uF; out vec3 vL, vN, vW;
void main(){ vec3 w = uR * (aP * uA) + uT; vL = aP; vN = aN; vW = w; vec3 c = uV * (w - uC); float k = -c.z; vec2 n = c.xy * uF / k; n = (n - uZ.yz) * uZ.x + uZ.yz; gl_Position = vec4(n * k, k * 1.02 - .2, k); }`;
  const LIB = `#version 300 es
precision highp float; uniform vec3 uC, uL, uTa, uTb; uniform mat3 uRa, uRb; uniform float uA, uRd; in vec3 vL, vN, vW; out vec4 o;
float bx(vec3 p, mat3 R, vec3 T){ vec3 q = abs((p - T) * R) - (uA - uRd); return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - uRd; }
bool wall(vec3 p){ vec3 d = normalize(uC - p), lo = vec3(-${WALL.x}, -${WALL.y + WALL.d}, 0.), hi = vec3(${WALL.x}, -${WALL.y - WALL.d}, ${WALL.h}), a = (lo - p) / d, b = (hi - p) / d, n = min(a, b), f = max(a, b); return max(max(n.x, n.y), max(n.z, 0.)) < min(f.x, min(f.y, f.z)); }
`;
  const FS = LIB + `uniform mat3 uM;
float sh(vec3 p){ vec3 c = p + uL * max(0., dot(uTb - p, uL)); if (length(c - uTb) > uA * 2.6) return 1.; float r = 1., t = .004; for (int i = 0; i < 16; i++) { float h = bx(p + uL * t, uRb, uTb); r = min(r, 11. * h / t); t += clamp(h, .005, .04); if (r < .01 || t > .5) break; } return clamp(r, 0., 1.); }
void main(){
  if (wall(vW)) discard;
  vec3 q = uM * vL, a = abs(q), nl = uM * normalize(vN); float n; vec2 uv; int ax;
  if (a.z >= a.x && a.z >= a.y) { n = q.z > 0. ? 1. : 6.; uv = q.xy; ax = 2; } else if (a.y >= a.x) { n = q.y > 0. ? 2. : 5.; uv = q.xz; ax = 1; } else { n = q.x > 0. ? 3. : 4.; uv = q.yz; ax = 0; }
  float k = .47, r = .165; vec2 e;
  if (n < 1.5) { e = uv; r = .33; }
  else if (n < 3.5) { e = uv - (uv.x + uv.y > 0. ? k : -k); if (n > 2.5 && length(uv) < length(e)) e = uv; }
  else if (n < 5.5) { e = uv - sign(uv) * k; if (n > 4.5 && length(uv) < length(e)) e = uv; }
  else { k = .5; r = .155; e = uv - vec2(sign(uv.x) * .42, sign(uv.y) * k); vec2 e2 = vec2(uv.x - sign(uv.x) * .42, uv.y); if (length(e2) < length(e)) e = e2; }
  float d = length(e), w = clamp(fwidth(d), .004, .06), m = 1. - smoothstep(r - w, r + w, d); vec2 g = e / r * .85 * m;      // m＝くぼみの中
  if (ax == 2) nl.xy -= g; else if (ax == 1) nl.xz -= g; else nl.yz -= g;
  vec3 N = normalize(uRa * (nl * uM)), V = normalize(uC - vW), H = normalize(uL + V), R = reflect(-V, N);
  vec3 alb = mix(vec3(.90, .87, .79), n < 1.5 ? vec3(.62, .012, .025) : vec3(.016, .020, .024), m); alb *= 1. - .13 * smoothstep(r + .08, r, d) * (1. - m);
  float s = sh(vW + N * .003), df = max(dot(N, uL), 0.), z = max(vW.z, 0.) / (2. * uA), ao = mix(mix(.42, 1., smoothstep(0., .55, z)), 1., max(N.z, 0.));
  float near = bx(vW + N * .03, uRb, uTb); ao *= mix(.62, 1., clamp(near / .045, 0., 1.));
  vec3 amb = mix(vec3(.10, .26, .19), vec3(.60, .66, .70), N.z * .5 + .5) * ao; vec3 col = alb * (vec3(1.02, .96, .86) * (df * s * .78 + .05) + amb * .62);
  float nv = max(dot(N, V), 0.), fr = .04 + .96 * pow(1. - nv, 5.); vec3 env = R.z > 0. ? mix(vec3(.72, .84, .88), vec3(1.), R.z) : vec3(.06, .26, .17);
  float win = smoothstep(.10, .02, abs(R.x + .42)) * smoothstep(.22, .10, abs(R.y - .02)) * step(0., R.z);      // 角と、くぼみに映る窓
  float ng = max(dot(N, H), 0.); col += (pow(ng, 130.) * 1.05 + pow(ng, 26.) * .13) * s * vec3(1., .97, .9) + env * fr * .55 * ao + win * .30 * mix(1., .8, m);
  o = vec4(pow(clamp(col, 0., 1.), vec3(1. / 2.2)), 1.);
}`;
  const FP = LIB + `void main(){
  vec3 p = vec3(vW.xy, .0006); if (wall(p)) discard; float s = 1., c = 1.;
  for (int j = 0; j < 2; j++) { vec3 T = j == 0 ? uTa : uTb; mat3 R = j == 0 ? uRa : uRb; vec3 q = p + uL * max(0., dot(T - p, uL)); if (length(q - T) > uA * 2.8) continue;
    float t = .002; for (int i = 0; i < 22; i++) { float h = bx(p + uL * t, R, T); s = min(s, 10. * h / t); t += clamp(h, .004, .05); if (s < .01 || t > .9) break; } }
  c = min(bx(p, uRa, uTa), bx(p, uRb, uTb)); s = clamp(s, 0., 1.); float a = 1. - (1. - .46 * (1. - s)) * (1. - .42 * exp(-max(c, 0.) / (.30 * uA)));
  o = vec4(vec3(.0, .07, .05) * a, a);
}`;
  // 角の丸い立方体（1辺2）。位置と、面の向き
  function cube(rr) {
    const h = 1 - rr, K = 6, g = []; for (let i = K; i >= 0; i--) g.push(-h - rr * Math.tan(i / K * Math.PI / 4)); const c = g.concat(g.slice().reverse().map(v => -v)), n = c.length, P = [], I = [];
    for (let f = 0; f < 6; f++) { const ax = f >> 1, sg = f & 1 ? -1 : 1, b0 = P.length / 6;
      for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const p = [0, 0, 0]; p[ax] = sg; p[(ax + 1) % 3] = c[i] * sg; p[(ax + 2) % 3] = c[j]; const q = p.map(v => Math.max(-h, Math.min(h, v))), d = p.map((v, k) => v - q[k]), l = Math.hypot(...d); P.push(...q.map((v, k) => v + d[k] / l * rr), ...d.map(v => v / l)); }
      for (let j = 0; j < n - 1; j++) for (let i = 0; i < n - 1; i++) { const a = b0 + j * n + i; I.push(a, a + 1, a + n + 1, a, a + n + 1, a + n); } }
    return [new Float32Array(P), new Uint16Array(I)];
  }
  // 立方体の24通りの向き（面の付け方）。行ごとの 3×3
  const ROT = (() => { const o = []; for (const p of [[0, 1, 2], [1, 2, 0], [2, 0, 1], [0, 2, 1], [2, 1, 0], [1, 0, 2]]) for (let s = 0; s < 8; s++) { const m = [0, 0, 0, 0, 0, 0, 0, 0, 0]; p.forEach((c, r) => { m[r * 3 + c] = s >> r & 1 ? -1 : 1; }); const det = m[0] * (m[4] * m[8] - m[5] * m[7]) - m[1] * (m[3] * m[8] - m[5] * m[6]) + m[2] * (m[3] * m[7] - m[4] * m[6]); if (det > 0) o.push(m); } return o; })();
  const LAB = [[3, 4], [2, 5], [1, 6]];      // 名札の向きの +x,-x / +y,-y / +z,-z の目（向かい合う目の合計は7）
  function numAt(m, up) { const ax = up >> 1, sg = up & 1 ? -1 : 1; for (let r = 0; r < 3; r++) { const v = m[r * 3 + ax] * sg; if (v) return LAB[r][v > 0 ? 0 : 1]; } return 0; }      // 面の付け方 m の時、上の面 up に出る目
  const rnd = n => { const lim = 256 - 256 % n, b = new Uint8Array(1); do { crypto.getRandomValues(b); } while (b[0] >= lim); return b[0] % n; };      // かたよりのない乱数

  class GL {
    constructor(cv, roll) {
      const gl = this.gl = cv.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true }); if (!gl) throw new Error('webgl2'); this.cv = cv; this.half = roll.half; this.rd = roll.round;
      const mk = (vs, fs) => { const p = gl.createProgram(); [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]].forEach(([t, s]) => { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }); gl.bindAttribLocation(p, 0, 'aP'); gl.bindAttribLocation(p, 1, 'aN'); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const k = gl.getActiveUniform(p, i).name; u[k] = gl.getUniformLocation(p, k); } return { p, u }; };
      this.die = mk(VS, FS); this.pl = mk(VS, FP);
      const vao = (P, I) => { const a = gl.createVertexArray(); gl.bindVertexArray(a); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, P, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW); return { a, n: I.length }; };
      this.cube = vao(...cube(this.rd / this.half)); const e = .45 / this.half; this.quad = vao(new Float32Array([-e, -e, 0, 0, 0, 1, e, -e, 0, 0, 0, 1, e, e, 0, 0, 0, 1, -e, e, 0, 0, 0, 1]), new Uint16Array([0, 1, 2, 0, 2, 3]));
      this.V = new Float32Array([1, CAM.up[0], CAM.back[0], 0, CAM.up[1], CAM.back[1], 0, CAM.up[2], CAM.back[2]]);      // 列ごと
    }
    // ds＝[{t:[x,y,z], q:[w,x,y,z], m:面の付け方}]×2・zoom＝寄り
    draw(ds, zoom) {
      const gl = this.gl, cv = this.cv, k = Math.min(window.devicePixelRatio || 1, 2.5), W = Math.max(1, Math.round(cv.clientWidth * k)), H = Math.max(1, Math.round(cv.clientHeight * k)); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
      gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); if (!ds) return;
      const M = ds.map(d => { const [w, x, y, z] = d.q; return new Float32Array([1 - 2 * (y * y + z * z), 2 * (x * y + w * z), 2 * (x * z - w * y), 2 * (x * y - w * z), 1 - 2 * (x * x + z * z), 2 * (y * z + w * x), 2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)]); });
      const set = (pr, R, T, A) => { const u = pr.u; gl.useProgram(pr.p); gl.uniformMatrix3fv(u.uR, false, R); gl.uniformMatrix3fv(u.uV, false, this.V); gl.uniform3fv(u.uT, T); gl.uniform3fv(u.uC, CAM.loc); gl.uniform3f(u.uZ, zoom, CTR[0] * 2 - 1, 1 - CTR[1] * 2); gl.uniform1f(u.uA, A); gl.uniform2f(u.uF, FX, FY); gl.uniform3fv(u.uL, LIGHT); gl.uniform1f(u.uRd, this.rd); };
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE);
      set(this.pl, new Float32Array([1, 0, 0, 0, 1, 0, 0, 0, 1]), [0, 0, 0], this.half); gl.uniformMatrix3fv(this.pl.u.uRa, false, M[0]); gl.uniformMatrix3fv(this.pl.u.uRb, false, M[1]); gl.uniform3fv(this.pl.u.uTa, ds[0].t); gl.uniform3fv(this.pl.u.uTb, ds[1].t); gl.bindVertexArray(this.quad.a); gl.drawElements(gl.TRIANGLES, this.quad.n, gl.UNSIGNED_SHORT, 0);
      gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK); gl.bindVertexArray(this.cube.a);
      for (let i = 0; i < 2; i++) { const j = 1 - i; set(this.die, M[i], ds[i].t, this.half); const u = this.die.u; gl.uniformMatrix3fv(u.uRa, false, M[i]); gl.uniformMatrix3fv(u.uRb, false, M[j]); gl.uniform3fv(u.uTb, ds[j].t); gl.uniformMatrix3fv(u.uM, true, new Float32Array(ds[i].m)); gl.drawElements(gl.TRIANGLES, this.cube.n, gl.UNSIGNED_SHORT, 0); }
    }
  }

  // ---- 転がり方（1回だけ読む） ----
  let rollP = null;
  function loadRoll() {
    return rollP || (rollP = fetch(BASE + 'roll.json').then(r => { if (!r.ok) throw new Error('roll'); return r.json(); }).then(J => {
      J.r.forEach(t => { t.f = t.d.map(b => { const s = atob(b), a = new Int16Array(s.length / 2); for (let i = 0; i < a.length; i++) a[i] = s.charCodeAt(2 * i) | s.charCodeAt(2 * i + 1) << 8; return a; }); }); return J;
    }).catch(e => { rollP = null; throw e; }));
  }
  // k本目の転がり方の、t秒の時の2つのサイコロ。mir＝左右を裏返す（転がり方が2倍になる）
  function at(J, k, t, mir) {
    const r = J.r[k], x = Math.max(0, Math.min(r.n - 1, t * J.fps)), i = Math.min(r.n - 2, Math.floor(x)), u = x - i;
    return r.f.map(a => { const g = [], o = i * 7; let dot = 0; for (let c = 3; c < 7; c++) dot += a[o + c] * a[o + 7 + c]; for (let c = 0; c < 7; c++) g.push((a[o + c] * (1 - u) + a[o + 7 + c] * u * (c > 2 && dot < 0 ? -1 : 1)) / J.s); const l = Math.hypot(g[3], g[4], g[5], g[6]); const q = [g[3] / l, g[4] / l, g[5] / l, g[6] / l]; return { t: [mir ? -g[0] : g[0], g[1], g[2]], q: mir ? [q[0], q[1], -q[2], -q[3]] : q }; });
  }

  // 止まった時に上を向く面。左右を裏返すと、体の向きの x も逆になるので、+x と -x が入れかわる
  const upAt = (J, k, mir) => J.r[k].up.map(u => (mir && u >> 1 === 0 ? u ^ 1 : u));

  // ---- 音（牌を打つような、短くて小さい音。マナーモードでは鳴らさない） ----
  let ac = null;
  function sound() { try { if (navigator.audioSession && navigator.audioSession.type !== 'ambient') navigator.audioSession.type = 'ambient'; ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); } catch (e) { ac = null; } }
  function knock(when, v, hi) {
    if (!ac) return; try {
      const t = ac.currentTime + when, n = Math.floor(ac.sampleRate * .045), b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / (ac.sampleRate * (hi ? .004 : .009)));
      const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = b; f.type = 'bandpass'; f.frequency.value = hi ? 3600 : 1500 + 900 * v; f.Q.value = 1.3; g.gain.value = hi ? .05 : .16 * v; s.connect(f).connect(g).connect(ac.destination); s.start(t);
    } catch (e) {}
  }
  const tick = () => { try { (window.hapticOnce || (() => {}))(); } catch (e) {} };

  // ================= 動かす =================
  // opt.three＝三麻・opt.hist＝振った記録（[目1, 目2, 席] の配列。ここへ足していく）
  function bind(root, opt) {
    const box = root.querySelector('.dz'), three = !!opt.three, hist = opt.hist || [], $ = s => box.querySelector(s), $$ = s => [...box.querySelectorAll(s)];
    const stage = $('.dz-stage'), cam = $('.dz-cam'), cv = $('.dz-gl'), res = $('[data-role="res"]'), log = $('[data-role="log"]'), btn = $('[data-role="roll"]'), order = seatOrder(three);
    const calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches; let busy = false, gl = null, J = null, last = null, zoom = 1, raf = 0, tm = [], fin = null;
    const alive = () => document.body.contains(cv), later = (f, ms) => { tm.push(setTimeout(() => { if (alive()) f(); }, ms)); };
    const show = () => { cam.style.transform = zoom === 1 ? '' : `scale(${zoom})`; if (gl) gl.draw(last, zoom); };
    const ARROW = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M3 1.4 7 5 3 8.6" fill="none" stroke="#7C8B88" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    const HINT = `振った人が「自分」。合計の目だけ、順に数えます<br><span class="od">${order.map(s => badge(s, three)).join(ARROW)}</span>`, who = s => `<b>${letter(s, three)}</b>${SEAT[s]}`;
    function drawLog(isNew) {
      const n = hist.length, rows = hist.map(([a, b, s], i) => `<tr class="${i === n - 1 ? 'new' + (isNew ? ' in' : '') : ''}"><td>${i + 1}回目</td><td>${face(a)}${face(b)}</td><td class="s">${a + b}</td><td class="w"><span>${badge(s, three)}${SEAT[s]}</span></td></tr>`).join('');
      log.innerHTML = `<table><colgroup><col style="width:24%"><col style="width:28%"><col style="width:20%"><col style="width:28%"></colgroup><thead><tr><th>回</th><th>目</th><th>合計</th><th>席${n ? '<button type="button" class="dz-clr" data-role="clr">消す</button>' : ''}</th></tr></thead><tbody>${rows}${'<tr class="none"><td colspan="4">-</td></tr>'.repeat(Math.max(0, 4 - n))}</tbody></table>`;
      const c = $('[data-role="clr"]'); if (c) c.addEventListener('click', () => { if (busy) return; hist.length = 0; drawLog(); idle(); }); const e = log.querySelector('tr.new'); log.scrollTop = e ? e.offsetTop + e.offsetHeight - log.clientHeight : 0;
    }
    function idle() { clearSeat(); res.innerHTML = `<span>${HINT}</span>`; }
    const lab = s => $(`.dz-lb[data-s="${s}"]`);
    function clearSeat() { $$('.dz-wall').forEach(e => e.classList.remove('on', 'fix')); $$('.dz-lb').forEach(e => { e.classList.remove('on', 'fix'); e.querySelector('.n').innerHTML = ''; }); $$('.joy').forEach(e => e.classList.remove('on')); $$('.dz-kira').forEach(e => e.classList.remove('on')); }
    // 数えた数を、席ごとの名札に並べる（自分＝1・5・9…）
    function chips(sum) { order.forEach((s, k) => { let h = ''; for (let i = k + 1; i <= sum; i += order.length) h += `<u data-i="${i}">${i}</u>`; lab(s).querySelector('.n').innerHTML = h; }); }
    // s＝光らせる席・i＝そこまで数えた数・fix＝ここで決まり
    function lamp(s, i, fix) {
      $$('.dz-wall').forEach(e => { e.classList.toggle('on', +e.dataset.w === s && !fix); e.classList.toggle('fix', +e.dataset.w === s && !!fix); }); $$('.dz-lb').forEach(e => { const me = +e.dataset.s === s; e.classList.toggle('on', me && !fix); e.classList.toggle('fix', me && !!fix); });
      $$('.dz-lb u').forEach(e => { const n = +e.dataset.i; e.classList.toggle('in', n <= i); e.classList.toggle('now', n === i && !fix); e.classList.toggle('hit', n === i && !!fix); });
    }
    function done(v, seat) {
      tm.forEach(clearTimeout); tm = []; fin = null;
      lamp(seat, v[0] + v[1], true); const j = $(`.joy[data-joy="${seat}"]`); if (j) j.classList.add('on');
      const [lx, ly] = HEAD[seat]; $$('.dz-kira').forEach((e, i) => { const a = Math.PI * 2 * (i + .5) / 8; e.style.left = lx + '%'; e.style.top = ly + '%'; e.style.setProperty('--dx', Math.cos(a) * 62 + 'px'); e.style.setProperty('--dy', Math.sin(a) * 40 - 10 + 'px'); e.classList.remove('on'); void e.getBoundingClientRect(); e.classList.add('on'); });
      const t = $('.dz-res .to'); if (t) { t.innerHTML = who(seat); t.style.cssText = hue(seat); t.classList.add('on'); } hist.push([v[0], v[1], seat]); drawLog(true); tick(); setTimeout(tick, 90); busy = false; btn.classList.remove('wait');
    }
    const STEP = 135;      // 1つ数える間（ミリ秒）
    function count(v) {      // 合計の目だけ、自分から順に、山を光らせて数を並べる
      const sum = v[0] + v[1], seat = seatOf(sum, three); chips(sum); if (calm) return done(v, seat); fin = () => done(v, seat); btn.classList.remove('wait');      // 数えている間に押したら、すぐ結果を出して、次を振る
      for (let i = 1; i <= sum; i++) later(() => { lamp(order[(i - 1) % order.length], i); knock(0, .3, true); }, (i - 1) * STEP);
      later(() => done(v, seat), sum * STEP + 120);
    }
    const result = v => { res.innerHTML = `${face(v[0])}${face(v[1])}<span class="eq">合計</span><b class="sum">${v[0] + v[1]}</b><span class="to">…</span>`; };
    const ready = (v, k, mir) => upAt(J, k, mir).map((u, i) => { const c = ROT.filter(m => numAt(m, u) === v[i]); return c[rnd(c.length)]; });      // 出したい目が上に来る、面の付け方
    function roll() {
      if (fin) fin(); if (busy) return; busy = true; btn.classList.add('wait'); sound(); tick(); clearSeat(); const v = [1 + rnd(6), 1 + rnd(6)]; res.innerHTML = '<span>&nbsp;</span>';
      if (!gl || !J) { stat(v); later(() => { result(v); count(v); }, calm ? 0 : 500); return; }      // 3Dが使えない端末: 絵だけ
      const k = rnd(J.r.length), mir = rnd(2) === 1, m = ready(v, k, mir), R = J.r[k], T = (R.n - 1) / J.fps, pose = t => at(J, k, t, mir).map((d, i) => (d.m = m[i], d));
      if (calm) { last = pose(T); show(); result(v); count(v); return; }
      stage.classList.add('go'); R.hit.forEach(([t, p]) => { knock(t, p); if (p > .35) later(tick, t * 1000); }); const t0 = performance.now(), IN = .22, HOLD = .12, OUT = .32, ez = x => x * x * (3 - 2 * x);
      const step = now => {
        if (!alive()) return; const t = (now - t0) / 1000; last = pose(Math.min(t, T)); zoom = t < IN ? 1 + (ZOOM - 1) * ez(t / IN) : t < T + HOLD ? ZOOM : t < T + HOLD + OUT ? ZOOM + (1 - ZOOM) * ez((t - T - HOLD) / OUT) : 1; show();
        if (t >= T && !step.r) { step.r = 1; result(v); }
        if (t < T + HOLD + OUT) raf = requestAnimationFrame(step); else { zoom = 1; show(); stage.classList.remove('go'); count(v); }
      };
      cancelAnimationFrame(raf); raf = requestAnimationFrame(step);
    }
    function stat(v) {      // 3Dが使えない時の、平らなサイコロ
      let e = $('.dz-flat'); if (!e) { e = document.createElement('div'); e.className = 'dz-flat'; e.style.cssText = `position:absolute;left:${CTR[0] * 100}%;top:${CTR[1] * 100}%;transform:translate(-50%,-50%);display:flex;gap:10px;pointer-events:none`; stage.appendChild(e); }
      e.innerHTML = v.map(n => `<span style="width:44px;height:44px;display:block;filter:drop-shadow(0 4px 4px rgba(0,40,30,.35))">${face(n)}</span>`).join('');
    }
    btn.addEventListener('click', roll); stage.addEventListener('click', roll);
    drawLog(); const h = hist[hist.length - 1]; if (h) { result(h); chips(h[0] + h[1]); lamp(h[2], h[0] + h[1], true); const t = $('.dz-res .to'); t.innerHTML = who(h[2]); t.style.cssText = hue(h[2]); t.classList.add('on'); } else idle();
    const first = h ? [h[0], h[1]] : [1, 5];
    loadRoll().then(j => { if (!alive()) return; J = j; try { gl = new GL(cv, j); } catch (e) { stat(first); return; } if (busy) return; const m = ready(first, 1, false); last = at(J, 1, 99).map((d, i) => (d.m = m[i], d)); show(); }).catch(() => { if (alive() && !busy) stat(first); });
    if (window.ResizeObserver) new ResizeObserver(() => { if (alive() && last && !busy) show(); }).observe(cv);
    return { roll };
  }
  window.Dice = { html, bind, seatOf, _: { ROT, numAt, at, upAt, loadRoll } };      // _＝tools/dice_test.py が確かめるのに使う
})();

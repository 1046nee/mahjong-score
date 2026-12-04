/* まじゃすこ / 楽しくなる部品（2026-12-04〜）: サイコロ・表彰台とトロフィー・チップの山。
   アプリ（index.html）は使うときに読み込む。見本 /lab/feel.html も同じものを使う。
   見た目のための部品だけ。記録や計算には触らない。 */
(function () {
  'use strict';
  const tick = () => { try { (window.hapticOnce || (() => {}))(); } catch (e) {} };
  const ticks = (n, gap) => { for (let k = 0; k < n; k++) setTimeout(tick, k * (gap || 80)); };
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  // 決まった乱数（同じ人・同じ枚数ならいつも同じ山の形）
  const rng = seed => () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };

  const CSS = `
.fx-dice { display: flex; justify-content: center; gap: 26px; padding: 18px 0 26px; }
.fx-scene { position: relative; width: 66px; height: 66px; perspective: 520px; }
.fx-scene::after { content: ""; position: absolute; left: 6px; right: 6px; bottom: -16px; height: 10px; border-radius: 50%; background: radial-gradient(rgba(0,0,0,.28), transparent 70%); transition: transform .3s; }
.fx-scene.up::after { transform: scale(.6); opacity: .6; }
.fx-cube { position: absolute; inset: 0; transform-style: preserve-3d; transition: transform 1.15s cubic-bezier(.2,.75,.25,1); }
.fx-scene.up .fx-cube { animation: fxHop 1.15s cubic-bezier(.3,.6,.4,1); }
@keyframes fxHop { 0% { translate: 0 0; } 25% { translate: 0 -34px; } 55% { translate: 0 0; } 70% { translate: 0 -10px; } 85%, 100% { translate: 0 0; } }
.fx-face { position: absolute; inset: 0; border-radius: 13px; backface-visibility: hidden;
  background: radial-gradient(circle at 28% 22%, #FFFFFF, #F6F3EC 45%, #E4DFD3 100%);
  box-shadow: inset 0 0 0 1px rgba(0,0,0,.07), inset -4px -5px 9px rgba(0,0,0,.09), inset 3px 3px 6px rgba(255,255,255,.9); }
.fx-face svg { width: 100%; height: 100%; display: block; }
.fx-res { text-align: center; }
.fx-sum { font-size: 13px; font-weight: 800; color: #6B7A77; } .fx-sum b { font-size: 34px; color: #1F2A28; margin: 0 4px; font-variant-numeric: tabular-nums; }
.fx-who { display: inline-block; margin-top: 4px; padding: 6px 16px; border-radius: 999px; background: var(--pc, #177083); color: #fff; font-size: 17px; font-weight: 900; }
.fx-who.pop { animation: fxPop .45s cubic-bezier(.2,1.6,.4,1); }
@keyframes fxPop { from { transform: scale(.6); opacity: 0; } }
.fx-table { display: block; width: 150px; height: 150px; margin: 12px auto 4px; }
.fx-hist { display: flex; justify-content: center; gap: 8px; flex-wrap: wrap; margin-top: 10px; font-size: 12px; font-weight: 800; color: #4F5C5A; }
.fx-hist span { padding: 3px 10px; border-radius: 8px; background: #F4F7F6; }
.fx-note { font-size: 11.5px; color: #6B7A77; text-align: center; margin-top: 2px; }
.fx-rollbtn { display: block; width: 100%; height: 50px; margin-top: 14px; border: 0; border-radius: 14px; background: var(--pc, #177083); color: #fff; font: inherit; font-size: 16px; font-weight: 900; cursor: pointer; }
.fx-rollbtn:disabled { opacity: .5; }
.fx-rollbtn.sub { background: #fff; color: var(--pc, #177083); box-shadow: inset 0 0 0 2px var(--pc, #177083); }
/* 表彰台 */
.fx-stage { position: relative; height: 340px; overflow: hidden; border-radius: 16px; background: radial-gradient(ellipse at 50% 100%, #FFF3D1 0%, #FFFDF6 45%, #fff 75%); }
.fx-pod { position: absolute; left: 0; right: 0; bottom: 0; display: flex; justify-content: center; align-items: flex-end; gap: 4px; padding: 0 10px; }
.fx-col { flex: 1; max-width: 112px; display: flex; flex-direction: column; align-items: center; opacity: 0; transform: translateY(30px); }
.fx-col.in { animation: fxRise .6s cubic-bezier(.2,1.3,.4,1) forwards; }
@keyframes fxRise { to { opacity: 1; transform: none; } }
.fx-av { position: relative; width: 46px; height: 46px; border-radius: 50%; display: grid; place-items: center; color: #fff; font-size: 19px; font-weight: 900; border: 3px solid #fff; box-shadow: 0 3px 8px rgba(0,0,0,.18); overflow: hidden; }
.fx-av img { width: 100%; height: 100%; object-fit: cover; }
.fx-p1 .fx-av { width: 56px; height: 56px; font-size: 23px; }
.fx-nm { max-width: 100%; margin-top: 4px; font-size: 12.5px; font-weight: 900; color: #1F2A28; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fx-sc { font-size: 11px; font-weight: 800; color: #1A237E; margin-bottom: 4px; } .fx-sc.neg { color: #C62828; }
.fx-blk { position: relative; width: 100%; border-radius: 6px 6px 0 0; display: grid; place-items: center;
  background: linear-gradient(180deg, #FFFFFF 0 10px, #E9EEEC 10px, #F7F9F8 45%, #DCE3E1 100%); box-shadow: inset 0 -6px 12px rgba(0,0,0,.06), inset 1px 0 0 rgba(255,255,255,.8), 0 1px 0 rgba(0,0,0,.08); }
.fx-blk::before { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 10px; border-radius: 6px 6px 0 0; background: linear-gradient(180deg, #FFFFFF, #EEF2F1); box-shadow: 0 1px 0 rgba(0,0,0,.06); }
.fx-blk b { font-family: Georgia, "Times New Roman", serif; font-size: 30px; font-weight: 700; color: #C3CCCA; text-shadow: 0 1px 0 #fff, 0 -1px 0 rgba(0,0,0,.12); }
.fx-p1 .fx-blk { background: linear-gradient(180deg, #FFF7DA 0 10px, #F3DFA0 10px, #FBEFC6 45%, #E8CF7A 100%); } .fx-p1 .fx-blk::before { background: linear-gradient(180deg, #FFF9E6, #F6E3A6); } .fx-p1 .fx-blk b { color: #B8860B; }
.fx-trophy { display: block; width: 84px; margin-bottom: 2px; opacity: 0; z-index: 2; }
.fx-trophy.in { animation: fxDrop .9s cubic-bezier(.2,1.4,.4,1) forwards; }
@keyframes fxDrop { 0% { opacity: 0; transform: translateY(-140px) scale(.5) rotate(-12deg); } 100% { opacity: 1; transform: none; } }
.fx-trophy .fx-gl { opacity: 0; } .fx-trophy.in .fx-gl { animation: fxGl 1.2s .9s ease-out; }
@keyframes fxGl { 0% { opacity: .95; transform: translateX(-46px); } 100% { opacity: 0; transform: translateX(70px); } }
.fx-cf { position: absolute; top: -14px; width: 8px; height: 13px; border-radius: 2px; animation: fxFall linear forwards; z-index: 3; }
.fx-cf i { position: absolute; inset: 0; border-radius: inherit; background: inherit; animation: fxFlip .5s linear infinite; }
@keyframes fxFall { to { transform: translate(var(--dx), 110vh) rotate(var(--rot)); } }
@keyframes fxFlip { 50% { transform: rotateX(80deg); filter: brightness(.75); } }
/* チップの山 */
.fx-piles { display: flex; justify-content: center; align-items: flex-end; gap: 4px; padding: 4px 0 0; }
.fx-pile { flex: 1; max-width: 120px; min-width: 0; display: flex; flex-direction: column; align-items: center; cursor: pointer; }
.fx-heap { position: relative; width: 100%; max-width: 104px; aspect-ratio: 104 / 84; } /* 列の幅に合わせて山ごと縮む（チップの位置・大きさは％） */
.fx-heap .fx-chip { position: absolute; width: 28.85%; height: auto; }
.fx-heap .fx-chip.new { animation: fxChipIn .32s cubic-bezier(.3,1.5,.5,1); }
@keyframes fxChipIn { from { transform: translateY(-46px); opacity: 0; } }
.fx-heap.shake .fx-chip { animation: fxJ .35s ease-out; }
@keyframes fxJ { 30% { translate: var(--jx, 1px) -3px; } 60% { translate: 0 1px; } }
.fx-pl { max-width: 100%; text-align: center; font-size: 12px; font-weight: 800; color: #4F5C5A; line-height: 1.25; }
.fx-pl span { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fx-pl b { font-size: 16px; color: #1F2A28; font-variant-numeric: tabular-nums; }

/* 表彰式（画面いっぱいの舞台） */
.fx-show { position: fixed; inset: 0; z-index: 2000; display: flex; flex-direction: column; align-items: center; overflow: hidden; color: #fff;
  background: radial-gradient(ellipse at 50% 105%, #3A2A0E 0%, #17130A 35%, #07090C 75%); opacity: 0; transition: opacity .35s; }
.fx-show.on { opacity: 1; }
.fx-beam { position: absolute; top: -10%; width: 46%; height: 110%; pointer-events: none; mix-blend-mode: screen; opacity: .55;
  background: linear-gradient(180deg, rgba(255,240,200,.55), rgba(255,240,200,0) 85%); clip-path: polygon(46% 0, 54% 0, 100% 100%, 0 100%); filter: blur(2px); }
.fx-beam.l { left: -6%; transform-origin: 50% 0; animation: fxSwayL 5s ease-in-out infinite alternate; }
.fx-beam.r { right: -6%; transform-origin: 50% 0; animation: fxSwayR 5.6s ease-in-out infinite alternate; }
@keyframes fxSwayL { from { transform: rotate(-24deg); } to { transform: rotate(-6deg); } }
@keyframes fxSwayR { from { transform: rotate(24deg); } to { transform: rotate(6deg); } }
.fx-star { position: absolute; width: 3px; height: 3px; border-radius: 50%; background: #FFE9A8; animation: fxTw 2.4s ease-in-out infinite; }
@keyframes fxTw { 0%, 100% { opacity: .1; transform: scale(.6); } 50% { opacity: .9; transform: scale(1.2); } }
.fx-head { position: relative; z-index: 2; margin-top: max(26px, env(safe-area-inset-top)); text-align: center; }
.fx-head small { display: block; font-size: 11px; letter-spacing: .5em; color: #C9A646; font-weight: 800; }
.fx-head b { display: block; margin-top: 4px; font-size: 20px; font-weight: 900; letter-spacing: .06em; text-shadow: 0 2px 10px rgba(212,160,23,.5); }
.fx-head span { display: block; margin-top: 2px; font-size: 12px; color: #B9B3A0; max-width: 80vw; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fx-drum { position: relative; z-index: 2; margin-top: 18px; height: 22px; font-size: 13px; font-weight: 800; letter-spacing: .3em; color: #E8D9A8; }
.fx-show .fx-stage { position: relative; z-index: 2; width: min(100%, 460px); flex: 1; min-height: 340px; background: none; border-radius: 0; height: auto; }
.fx-show .fx-pod { bottom: 18px; }
.fx-floor { position: absolute; left: 4%; right: 4%; bottom: 0; height: 36px; border-radius: 50%; background: radial-gradient(ellipse, rgba(255,215,120,.35), transparent 70%); }
.fx-show .fx-nm { color: #fff; } .fx-show .fx-sc { color: #9FB4FF; } .fx-show .fx-sc.neg { color: #FF8A8A; }
/* 台: 大理石の白・上の面・影。数字は金属のプレートに彫る */
.fx-show .fx-blk { border-radius: 3px 3px 0 0; overflow: visible;
  background: repeating-linear-gradient(115deg, rgba(120,120,110,.06) 0 2px, transparent 2px 23px), repeating-linear-gradient(35deg, rgba(150,150,140,.05) 0 1px, transparent 1px 37px), linear-gradient(90deg, #CFCDC6, #F4F2EC 18%, #FFFFFF 50%, #EEECE5 82%, #C4C1B8);
  box-shadow: inset 0 -14px 18px rgba(0,0,0,.18), 0 10px 20px rgba(0,0,0,.45); }
.fx-show .fx-blk::before { top: -9px; height: 10px; border-radius: 3px 3px 0 0; background: linear-gradient(180deg, #FFFFFF, #E2DFD6); transform: perspective(60px) rotateX(38deg); transform-origin: bottom; box-shadow: none; }
.fx-show .fx-p1 .fx-blk { background: repeating-linear-gradient(115deg, rgba(150,110,20,.07) 0 2px, transparent 2px 23px), linear-gradient(90deg, #C9B27A, #F4E7C1 18%, #FFF8E2 50%, #F1E2B5 82%, #BFA463); }
.fx-show .fx-p1 .fx-blk::before { background: linear-gradient(180deg, #FFF9E6, #E9D9A6); }
.fx-plate { width: 56%; max-width: 54px; filter: drop-shadow(0 2px 2px rgba(0,0,0,.35)); }
.fx-tro { position: relative; width: 90px; height: 124px; margin-bottom: 2px; opacity: 0; perspective: 420px; }
.fx-tro.in { animation: fxDrop .9s cubic-bezier(.2,1.4,.4,1) forwards; }
.fx-tro .fx-cup { position: absolute; left: 0; top: 0; width: 90px; animation: fxSpin 4.5s linear infinite; transform-style: preserve-3d; }
@keyframes fxSpin { to { transform: rotateY(360deg); } }
.fx-tro .fx-base { position: absolute; left: 15px; top: 76px; width: 60px; }
.fx-tro::after { content: ""; position: absolute; left: 10px; right: 10px; top: 20px; height: 50px; border-radius: 50%; background: radial-gradient(rgba(255,230,140,.6), transparent 70%); filter: blur(6px); z-index: -1; animation: fxTw 2.2s ease-in-out infinite; }
.fx-go { position: relative; z-index: 2; width: min(88%, 380px); height: 54px; margin: 10px 0 max(22px, env(safe-area-inset-bottom)); border: 0; border-radius: 16px; overflow: hidden; cursor: pointer;
  background: linear-gradient(180deg, #F6D77A, #D4A017 55%, #B8860B); color: #3B2C00; font: inherit; font-size: 17px; font-weight: 900; letter-spacing: .08em; box-shadow: 0 6px 18px rgba(212,160,23,.45), inset 0 1px 0 rgba(255,255,255,.6); opacity: 0; transform: translateY(16px); transition: opacity .4s, transform .4s; }
.fx-go.in { opacity: 1; transform: none; }
.fx-go::after { content: ""; position: absolute; top: 0; bottom: 0; left: -40%; width: 30%; background: linear-gradient(90deg, transparent, rgba(255,255,255,.7), transparent); transform: skewX(-20deg); animation: fxShine 2.6s ease-in-out infinite; }
@keyframes fxShine { 0%, 55% { left: -40%; } 100% { left: 130%; } }
.fx-x { position: absolute; z-index: 3; top: max(14px, env(safe-area-inset-top)); right: 14px; width: 36px; height: 36px; border: 0; border-radius: 50%; background: rgba(255,255,255,.12); color: #fff; font-size: 18px; cursor: pointer; }

/* 実績バッジのケース（額・フェルト・金属の縁とエナメル） */
.fx-case { padding: 10px; border-radius: 6px; background: linear-gradient(145deg, #2E2E2E, #141414); box-shadow: 0 6px 16px rgba(0,0,0,.25), inset 0 1px 0 rgba(255,255,255,.12); }
.fx-mat { padding: 8px; background: #F7F5EF; box-shadow: inset 0 2px 4px rgba(0,0,0,.18); }
.fx-felt { padding: 4px 8px 12px; background: radial-gradient(rgba(255,255,255,.04) 1px, transparent 1px) 0 0 / 4px 4px, radial-gradient(rgba(0,0,0,.25) 1px, transparent 1px) 2px 2px / 5px 5px, linear-gradient(180deg, #3B3D3C, #2C2E2D); box-shadow: inset 0 3px 8px rgba(0,0,0,.55); }
.fx-ctitle { display: flex; align-items: baseline; justify-content: center; gap: 10px; padding: 10px 0 2px; font-family: Georgia, serif; letter-spacing: .35em; font-size: 12px; font-weight: 700; color: #C9A646; text-shadow: 0 1px 0 #000; }
.fx-ctitle small { font-family: -apple-system, sans-serif; letter-spacing: 0; font-size: 11px; color: #B9B3A0; }
.fx-cat { margin-top: 12px; }
.fx-cat h4 { display: flex; align-items: center; gap: 8px; margin: 0 0 8px; font-size: 12px; font-weight: 800; color: #E8DFC4; letter-spacing: .06em; }
.fx-cat h4::before, .fx-cat h4::after { content: ""; flex: 1; height: 1px; background: linear-gradient(90deg, transparent, rgba(201,166,70,.6), transparent); }
.fx-cat h4 small { color: #9A947F; font-weight: 700; letter-spacing: 0; }
.fx-bgrid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px 6px; }
@media (min-width: 560px) { .fx-bgrid { grid-template-columns: repeat(6, 1fr); } }
.fx-bdg { display: flex; flex-direction: column; align-items: center; min-width: 0; padding: 0; border: 0; background: none; cursor: pointer; font: inherit; }
.fx-bdg svg { width: 100%; max-width: 64px; height: auto; filter: drop-shadow(0 3px 2px rgba(0,0,0,.55)); transition: transform .15s; }
.fx-bdg:active svg { transform: scale(.94); }
.fx-bdg small { margin-top: 3px; max-width: 100%; font-size: 9px; font-weight: 800; color: #D8D2C2; line-height: 1.2; text-align: center; overflow-wrap: anywhere; }
.fx-bdg.lock svg { filter: drop-shadow(0 1px 0 rgba(255,255,255,.08)) brightness(.32) saturate(0); opacity: .8; } .fx-bdg.lock small { color: #7E8380; }
.fx-bdg .fx-bsh { opacity: 0; } .fx-bdg.shine .fx-bsh { animation: fxBsh .8s ease-out; }
@keyframes fxBsh { 0% { transform: translateX(-60px); opacity: .9; } 100% { transform: translateX(70px); opacity: 0; } }
.fx-binfo { min-height: 38px; margin: 10px 0 0; padding: 8px 10px; border-radius: 10px; background: #F4F7F6; font-size: 12px; line-height: 1.5; color: #33413E; }
.fx-binfo b { font-size: 13.5px; color: #1F2A28; margin-right: 6px; }
@media (prefers-reduced-motion: reduce) { .fx-cube { transition-duration: .01s; } .fx-col.in, .fx-trophy.in, .fx-cf { animation-duration: .01s; } }
`;
  function css() { if (document.getElementById('fx-css')) return; const st = document.createElement('style'); st.id = 'fx-css'; st.textContent = CSS; document.head.appendChild(st); }

  // ---------- サイコロ ----------
  // 面の並び（向かい合う面の和は7）: 前=1・後=6・上=2・下=5・右=3・左=4。その面を前に向ける回転
  const FACE_POS = { 1: 'rotateY(0deg)', 6: 'rotateY(180deg)', 2: 'rotateX(90deg)', 5: 'rotateX(-90deg)', 3: 'rotateY(90deg)', 4: 'rotateY(-90deg)' };
  const SHOW = { 1: [0, 0], 6: [0, 180], 2: [-90, 0], 5: [90, 0], 3: [0, -90], 4: [0, 90] };
  const PIPS = { 1: [[50, 50]], 2: [[30, 30], [70, 70]], 3: [[27, 27], [50, 50], [73, 73]], 4: [[30, 30], [70, 30], [30, 70], [70, 70]], 5: [[27, 27], [73, 27], [50, 50], [27, 73], [73, 73]], 6: [[30, 26], [70, 26], [30, 50], [70, 50], [30, 74], [70, 74]] };
  let gid = 0;
  function faceSvg(n) {
    const id = 'fxp' + (++gid), red = n === 1;
    return `<svg viewBox="0 0 100 100" aria-hidden="true"><defs><radialGradient id="${id}" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="${red ? '#7A0F1C' : '#000'}"/><stop offset=".75" stop-color="${red ? '#C92F42' : '#2A2F2E'}"/><stop offset="1" stop-color="${red ? '#E0606F' : '#5B6260'}"/></radialGradient></defs>`
      + PIPS[n].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="${red ? 15 : 9}" fill="url(#${id})"/><circle cx="${x + (red ? 3 : 2)}" cy="${y + (red ? 3 : 2)}" r="${red ? 15 : 9}" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1.4" stroke-dasharray="0 ${red ? 30 : 18} ${red ? 26 : 16} 100"/>`).join('') + '</svg>';
  }
  function dieHtml() {
    return `<div class="fx-scene"><div class="fx-cube" style="transform:rotateX(-18deg) rotateY(22deg)">${[1, 2, 3, 4, 5, 6].map(n => `<div class="fx-face" style="transform:${FACE_POS[n]} translateZ(33px)">${faceSvg(n)}</div>`).join('')}</div></div>`;
  }
  // 卓の図（自分が下・右の人・対面・左の人）。sel＝当たった席（0自分 1右 2対面 3左）。三麻は対面なし
  const SEAT = ['自分', '右の人', '対面', '左の人'];
  function tableSvg(sel, three) {
    const P = [[75, 132], [134, 75], [75, 18], [16, 75]];
    return `<svg class="fx-table" viewBox="0 0 150 150" aria-hidden="true"><rect x="30" y="30" width="90" height="90" rx="10" fill="#1E6B5B"/><rect x="34" y="34" width="82" height="82" rx="8" fill="none" stroke="#fff" stroke-opacity=".18"/>`
      + P.map(([x, y], k) => (three && k === 2) ? '' : `<circle cx="${x}" cy="${y}" r="${k === sel ? 15 : 12}" fill="${k === sel ? '#D4A017' : '#fff'}" stroke="${k === sel ? '#fff' : '#C3CCCA'}" stroke-width="2"${k === sel ? ' style="filter:drop-shadow(0 0 6px rgba(212,160,23,.8))"' : ''}/><text x="${x}" y="${y + 3.5}" text-anchor="middle" font-size="9.5" font-weight="800" fill="${k === sel ? '#fff' : '#4F5C5A'}">${SEAT[k].replace('の人', '')}</text>`).join('')
      + '</svg>';
  }
  // 目の合計から、ふった人から見た席（反時計回りに 自分→右→対面→左。三麻は 自分→右→左）
  function seatOf(sum, three) { return three ? [0, 1, 3][(sum - 1) % 3] : (sum - 1) % 4; }
  function diceHtml(three) {
    css();
    return `<div class="fx-box" data-three="${three ? 1 : 0}"><div class="fx-note" data-role="who-rolls">東家の人がふります</div>
      <div class="fx-dice">${dieHtml()}${dieHtml()}</div>
      <div class="fx-res" data-role="res"><div class="fx-sum">サイコロを押すか、下のボタンでふります</div></div>
      <div data-role="tbl">${tableSvg(-1, three)}</div>
      <div class="fx-hist" data-role="hist"></div>
      <button type="button" class="fx-rollbtn" data-role="roll">サイコロをふる</button>
      <button type="button" class="fx-rollbtn sub" data-role="again" hidden>もう一度ふる（2回目）</button></div>`;
  }
  function bindDice(root) {
    const box = root.querySelector('.fx-box'), three = box.dataset.three === '1';
    const cubes = [...box.querySelectorAll('.fx-cube')], scenes = [...box.querySelectorAll('.fx-scene')];
    const hist = []; let busy = false;
    const roll = () => {
      if (busy) return; busy = true;
      const v = [1 + Math.floor(Math.random() * 6), 1 + Math.floor(Math.random() * 6)];
      cubes.forEach((c, k) => {
        const [x, y] = SHOW[v[k]], tx = x + 360 * (2 + k), ty = y + 360 * (3 - k) + (k ? -1 : 1) * 720;
        c.style.transition = 'none'; c.style.transform = 'rotateX(-18deg) rotateY(22deg)'; void c.offsetWidth;
        c.style.transition = ''; c.style.transform = `rotateX(${tx}deg) rotateY(${ty}deg)`;
        scenes[k].classList.remove('up'); void scenes[k].offsetWidth; scenes[k].classList.add('up');
      });
      tick(); [120, 260, 420, 600, 800].forEach(t => setTimeout(tick, t));
      box.querySelector('[data-role="res"]').innerHTML = '<div class="fx-sum">&nbsp;</div>';
      setTimeout(() => {
        const sum = v[0] + v[1], seat = seatOf(sum, three);
        hist.push([sum, seat]);
        box.querySelector('[data-role="res"]').innerHTML = `<div class="fx-sum">${v[0]} と ${v[1]}　合計<b>${sum}</b></div><div class="fx-who pop">${SEAT[seat]}${hist.length === 1 ? '' : ''}</div>`;
        box.querySelector('[data-role="tbl"]').innerHTML = tableSvg(seat, three);
        box.querySelector('[data-role="hist"]').innerHTML = hist.length > 1 ? hist.map(([s, st], k) => `<span>${k + 1}回目 ${s} ・ ${SEAT[st]}</span>`).join('') : '';
        ticks(2, 90);
        box.querySelector('[data-role="again"]').hidden = false;
        box.querySelector('[data-role="roll"]').textContent = 'ふり直す';
        busy = false;
      }, 1200);
    };
    box.querySelector('[data-role="roll"]').addEventListener('click', () => { hist.length = 0; box.querySelector('[data-role="who-rolls"]').textContent = '東家の人がふります（自分＝ふった人）'; roll(); });
    box.querySelector('[data-role="again"]').addEventListener('click', () => { box.querySelector('[data-role="who-rolls"]').textContent = '決まった人がもう一度ふります（自分＝ふった人）'; roll(); });
    scenes.forEach(s => s.addEventListener('click', () => box.querySelector(hist.length ? '[data-role="again"]' : '[data-role="roll"]').click()));
  }

  // ---------- トロフィーと表彰台 ----------
  function trophySvg(name) {
    const id = 'fxt' + (++gid);
    return `<svg class="fx-trophy" viewBox="0 0 120 150" aria-hidden="true"><defs>
      <linearGradient id="${id}a" x1="0" x2="1"><stop offset="0" stop-color="#8A6200"/><stop offset=".18" stop-color="#D9A520"/><stop offset=".4" stop-color="#FFF0B3"/><stop offset=".55" stop-color="#E8B92F"/><stop offset=".85" stop-color="#A97A06"/><stop offset="1" stop-color="#7A5600"/></linearGradient>
      <linearGradient id="${id}b" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#3A3F3E"/><stop offset=".5" stop-color="#1E2221"/><stop offset="1" stop-color="#0E1110"/></linearGradient>
      <clipPath id="${id}c"><path d="M30 14h60v34c0 19-13 33-30 33S30 67 30 48z"/></clipPath></defs>
      <path d="M31 22H17c-2 15 6 26 18 28M89 22h14c2 15-6 26-18 28" fill="none" stroke="url(#${id}a)" stroke-width="6" stroke-linecap="round"/>
      <path d="M30 14h60v34c0 19-13 33-30 33S30 67 30 48z" fill="url(#${id}a)"/>
      <ellipse cx="60" cy="14" rx="30" ry="4" fill="#FFF3C4" opacity=".85"/><ellipse cx="60" cy="14" rx="26" ry="2.6" fill="#B8860B" opacity=".6"/>
      <path d="M60 30l3.5 7 7.7 1.1-5.6 5.4 1.3 7.6L60 47.5l-6.9 3.6 1.3-7.6-5.6-5.4 7.7-1.1z" fill="#FFF7D6" opacity=".75"/>
      <rect class="fx-gl" x="40" y="4" width="9" height="90" fill="#fff" opacity=".85" clip-path="url(#${id}c)" transform="rotate(18 45 45)"/>
      <path d="M53 80h14l-2 14h-10z" fill="url(#${id}a)"/><rect x="44" y="94" width="32" height="7" rx="2" fill="url(#${id}a)"/>
      <rect x="32" y="101" width="56" height="34" rx="4" fill="url(#${id}b)"/><rect x="32" y="101" width="56" height="3" fill="#fff" opacity=".12"/>
      <rect x="40" y="110" width="40" height="16" rx="2" fill="url(#${id}a)"/>
      <text x="60" y="122" text-anchor="middle" font-size="9" font-weight="900" fill="#4A3300" font-family="-apple-system,sans-serif">${esc(String(name).slice(0, 6))}</text></svg>`;
  }
  // top＝[{name, scoreText, neg, avHtml(省略可), rank}]（1〜3人）
  function podiumHtml(top) {
    css();
    const by = r => top.find(t => t.rank === r);
    const H = { 1: 104, 2: 78, 3: 58 };
    const col = r => { const t = by(r); if (!t) return `<div class="fx-col" style="visibility:hidden"></div>`;
      return `<div class="fx-col fx-p${r}" data-r="${r}">${r === 1 ? trophySvg(t.name) : ''}<div class="fx-av" style="background:${t.color || '#8A9896'}">${t.avHtml || esc(String(t.name).slice(0, 1))}</div><div class="fx-nm">${esc(t.name)}</div><div class="fx-sc${t.neg ? ' neg' : ''}">${esc(t.scoreText || '')}</div><div class="fx-blk" style="height:${H[r]}px"><b>${r}</b></div></div>`; };
    return `<div class="fx-stage"><div class="fx-pod">${col(2)}${col(1)}${col(3)}</div></div>`;
  }
  function celebrate(root) {
    const st = root.querySelector('.fx-stage'); if (!st) return;
    const cols = [...st.querySelectorAll('.fx-col[data-r]')];
    [3, 2, 1].forEach((r, k) => { const c = cols.find(x => x.dataset.r == r); if (c) setTimeout(() => { c.classList.add('in'); tick(); }, 200 + k * 320); });
    setTimeout(() => {
      const tr = st.querySelector('.fx-trophy'); if (tr) tr.classList.add('in');
      ticks(3, 90);
      const C = ['#D4A017', '#F3D36B', '#177083', '#4261AA', '#C92F42', '#9AA5AD', '#E4F3EC'];
      for (let i = 0; i < 46; i++) { const c = document.createElement('span'); c.className = 'fx-cf'; c.style.left = (Math.random() * 100) + '%'; c.style.background = C[i % C.length];
        c.style.setProperty('--dx', ((Math.random() - .5) * 90) + 'px'); c.style.setProperty('--rot', (Math.random() * 540) + 'deg'); c.style.animationDuration = (1.8 + Math.random() * 1.2) + 's'; c.style.animationDelay = (Math.random() * .5) + 's';
        c.innerHTML = '<i></i>'; st.appendChild(c); setTimeout(() => c.remove(), 3600); }
    }, 200 + 3 * 320);
  }


  // ---------- 表彰式（画面いっぱい）: 暗い舞台・スポットライト・ドラムロール → 3位・2位・1位 → 回るトロフィー ----------
  const PLATE = { 1: ['#7A5600', '#F3D36B', '#FFF4C2', '#C99512'], 2: ['#4E5A62', '#D3DAE0', '#FFFFFF', '#9AA5AD'], 3: ['#5E3214', '#E9B48A', '#FBD7B4', '#B86A2E'] };
  function plateSvg(r) {
    const [d, m, h, b] = PLATE[r], id = 'fxpl' + (++gid);
    return `<svg class="fx-plate" viewBox="0 0 60 44" aria-hidden="true"><defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${h}"/><stop offset=".35" stop-color="${m}"/><stop offset=".7" stop-color="${b}"/><stop offset="1" stop-color="${d}"/></linearGradient></defs>
      <rect x="1" y="1" width="58" height="42" rx="6" fill="url(#${id})"/><rect x="4" y="4" width="52" height="36" rx="4" fill="none" stroke="${d}" stroke-opacity=".5" stroke-width="1.2"/><rect x="4.8" y="4.8" width="50.4" height="34.4" rx="3.5" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width=".8"/>
      <g font-family="Georgia,'Times New Roman',serif" font-size="30" font-weight="700" text-anchor="middle"><text x="30.8" y="34.2" fill="#fff" fill-opacity=".55">${r}</text><text x="30" y="33" fill="${d}">${r}</text></g>
      <circle cx="9" cy="22" r="1.6" fill="${d}" opacity=".6"/><circle cx="51" cy="22" r="1.6" fill="${d}" opacity=".6"/></svg>`;
  }
  function cupSvg() {
    const id = 'fxcu' + (++gid);
    return `<svg class="fx-cup" viewBox="0 0 120 100" aria-hidden="true"><defs><linearGradient id="${id}" x1="0" x2="1"><stop offset="0" stop-color="#7A5600"/><stop offset=".18" stop-color="#D9A520"/><stop offset=".4" stop-color="#FFF0B3"/><stop offset=".55" stop-color="#E8B92F"/><stop offset=".85" stop-color="#A97A06"/><stop offset="1" stop-color="#6E4D00"/></linearGradient></defs>
      <path d="M31 16H15c-2 17 7 29 20 31M89 16h16c2 17-7 29-20 31" fill="none" stroke="url(#${id})" stroke-width="6.5" stroke-linecap="round"/>
      <path d="M30 8h60v34c0 20-13 34-30 34S30 62 30 42z" fill="url(#${id})"/><ellipse cx="60" cy="8" rx="30" ry="4.2" fill="#FFF3C4"/><ellipse cx="60" cy="8.4" rx="25" ry="2.6" fill="#9A7410" opacity=".55"/>
      <path d="M60 24l3.5 7 7.7 1.1-5.6 5.4 1.3 7.6L60 41.5l-6.9 3.6 1.3-7.6-5.6-5.4 7.7-1.1z" fill="#FFF7D6" opacity=".7"/>
      <path d="M53 75h14l-2 14h-10z" fill="url(#${id})"/></svg>`;
  }
  function baseSvg(name) {
    const id = 'fxba' + (++gid);
    return `<svg class="fx-base" viewBox="0 0 60 46" aria-hidden="true"><defs><linearGradient id="${id}a" x1="0" x2="1"><stop offset="0" stop-color="#8A6200"/><stop offset=".45" stop-color="#FFF0B3"/><stop offset="1" stop-color="#9A7410"/></linearGradient><linearGradient id="${id}b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A3F3E"/><stop offset="1" stop-color="#0E1110"/></linearGradient></defs>
      <rect x="14" y="0" width="32" height="7" rx="2" fill="url(#${id}a)"/><rect x="2" y="7" width="56" height="36" rx="4" fill="url(#${id}b)"/><rect x="2" y="7" width="56" height="3" fill="#fff" opacity=".14"/>
      <rect x="9" y="16" width="42" height="17" rx="2" fill="url(#${id}a)"/><text x="30" y="28.5" text-anchor="middle" font-size="9" font-weight="900" fill="#4A3300" font-family="-apple-system,sans-serif">${esc(String(name).slice(0, 6))}</text></svg>`;
  }
  function showPodium(top, opt) {
    css(); opt = opt || {};
    const old = document.querySelector('.fx-show'); if (old) old.remove();
    const by = r => top.find(t => t.rank === r), H = { 1: 112, 2: 84, 3: 62 };
    const col = r => { const t = by(r); if (!t) return `<div class="fx-col" style="visibility:hidden"></div>`;
      return `<div class="fx-col fx-p${r}" data-r="${r}">${r === 1 ? `<div class="fx-tro">${cupSvg()}${baseSvg(t.name)}</div>` : ''}<div class="fx-av" style="background:${t.color || '#8A9896'}">${t.avHtml || esc(String(t.name).slice(0, 1))}</div><div class="fx-nm">${esc(t.name)}</div><div class="fx-sc${t.neg ? ' neg' : ''}">${esc(t.scoreText || '')}</div><div class="fx-blk" style="height:${H[r]}px">${plateSvg(r)}</div></div>`; };
    const el = document.createElement('div'); el.className = 'fx-show'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', '表彰台');
    el.innerHTML = `<div class="fx-beam l"></div><div class="fx-beam r"></div>${Array.from({ length: 26 }, () => `<i class="fx-star" style="left:${(Math.random() * 100).toFixed(1)}%;top:${(Math.random() * 60).toFixed(1)}%;animation-delay:${(Math.random() * 2.4).toFixed(2)}s"></i>`).join('')}
      <button type="button" class="fx-x" aria-label="閉じる">×</button>
      <div class="fx-head"><small>RESULT</small><b>対局おつかれさまでした</b>${opt.title ? `<span>${esc(opt.title)}</span>` : ''}</div>
      <div class="fx-drum">&nbsp;</div>
      <div class="fx-stage"><div class="fx-floor"></div><div class="fx-pod">${col(2)}${col(1)}${col(3)}</div></div>
      <button type="button" class="fx-go">おつかれさまでした！</button>`;
    document.body.appendChild(el);
    const close = () => { el.classList.remove('on'); setTimeout(() => el.remove(), 350); if (opt.onClose) opt.onClose(); };
    el.querySelector('.fx-x').addEventListener('click', close); el.querySelector('.fx-go').addEventListener('click', close);
    requestAnimationFrame(() => el.classList.add('on'));
    // ドラムロール（だんだん速く）→ 3位・2位・1位
    const drum = el.querySelector('.fx-drum'); let t = 0;
    [0, 260, 480, 660, 800, 910, 1000, 1070, 1120].forEach((ms, k) => setTimeout(() => { drum.textContent = '・'.repeat((k % 3) + 1); tick(); }, 300 + ms));
    t = 1550;
    const cols = [...el.querySelectorAll('.fx-col[data-r]')];
    [3, 2, 1].forEach((r, k) => { const c = cols.find(x => x.dataset.r == r); if (c) setTimeout(() => { c.classList.add('in'); drum.textContent = r === 1 ? '' : ''; ticks(r === 1 ? 1 : 1); }, t + k * 520); });
    setTimeout(() => {
      const tr = el.querySelector('.fx-tro'); if (tr) tr.classList.add('in'); ticks(3, 90);
      const st = el.querySelector('.fx-stage'), C = ['#D4A017', '#F3D36B', '#FFFFFF', '#9FB4FF', '#C92F42', '#9AA5AD'];
      for (let i = 0; i < 70; i++) { const c = document.createElement('span'); c.className = 'fx-cf'; c.style.left = (Math.random() * 100) + '%'; c.style.background = C[i % C.length];
        c.style.setProperty('--dx', ((Math.random() - .5) * 100) + 'px'); c.style.setProperty('--rot', (Math.random() * 540) + 'deg'); c.style.animationDuration = (2.2 + Math.random() * 1.6) + 's'; c.style.animationDelay = (Math.random() * .7) + 's';
        c.innerHTML = '<i></i>'; st.appendChild(c); setTimeout(() => c.remove(), 4800); }
      setTimeout(() => el.querySelector('.fx-go').classList.add('in'), 700);
    }, t + 3 * 520);
    return el;
  }


  // ---------- 実績バッジ ----------
  // 縁の金属（段階が上がるほど 銅→銀→金→プラチナ）と、カテゴリーごとの形・柄・エナメルの色
  const MET = { b: ['#5E3214', '#E9B48A', '#FBD7B4', '#B86A2E'], s: ['#4E5A62', '#D3DAE0', '#FFFFFF', '#9AA5AD'], g: ['#7A5600', '#F3D36B', '#FFF4C2', '#C99512'], p: ['#4A5B7A', '#E8F1FF', '#FFFFFF', '#B7C8E8'] };
  const star = (cx, cy, R, r, n) => Array.from({ length: n * 2 }, (_, i) => { const a = Math.PI * i / n - Math.PI / 2, d = i % 2 ? r : R; return `${(cx + d * Math.cos(a)).toFixed(1)},${(cy + d * Math.sin(a)).toFixed(1)}`; }).join(' ');
  const gear = n => Array.from({ length: n * 2 }, (_, i) => { const a = Math.PI * i / n, d = i % 2 ? 42 : 48; return `${(50 + d * Math.cos(a)).toFixed(1)},${(50 + d * Math.sin(a)).toFixed(1)}`; }).join(' ');
  const SHAPE = {
    round: '<circle cx="50" cy="50" r="47"/>', hex: '<polygon points="50,3 91,26 91,74 50,97 9,74 9,26"/>',
    drop: '<path d="M50 3C62 25 86 42 86 64A36 36 0 0 1 14 64C14 42 38 25 50 3Z"/>', shield: '<path d="M50 4L90 17V47C90 72 72 88 50 97C28 88 10 72 10 47V17Z"/>',
    star: `<polygon points="${star(50, 53, 49, 25, 5)}"/>`, gear: `<polygon points="${gear(10)}"/>`, oct: '<polygon points="30,4 70,4 96,30 96,70 70,96 30,96 4,70 4,30"/>',
    diamond: '<polygon points="50,2 96,50 50,98 4,50"/>', tile: '<rect x="15" y="3" width="70" height="94" rx="12"/>',
    wing: '<path d="M50 14C40 4 18 4 6 14C16 18 20 26 20 34C8 36 4 44 6 52C14 50 20 52 24 58C22 76 34 92 50 97C66 92 78 76 76 58C80 52 86 50 94 52C96 44 92 36 80 34C80 26 84 18 94 14C82 4 60 4 50 14Z"/>'
  };
  const MOTIF = {
    crown: c => `<path d="M28 56L24 32L39 43L50 26L61 43L76 32L72 56Z" fill="${c}"/>`,
    flame: c => `<path d="M50 18C54 30 68 34 66 50A16 16 0 0 1 34 50C34 40 42 37 42 28C48 34 48 38 50 42C52 34 50 26 50 18Z" fill="${c}"/>`,
    tile: c => `<rect x="36" y="22" width="28" height="36" rx="4" fill="none" stroke="${c}" stroke-width="4"/><circle cx="50" cy="40" r="6" fill="none" stroke="${c}" stroke-width="3.5"/>`,
    check: c => `<path d="M34 40L46 52L68 28" fill="none" stroke="${c}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>`,
    stick: c => `<rect x="22" y="34" width="56" height="11" rx="5.5" fill="${c}"/><circle cx="50" cy="39.5" r="3.2" fill="#C92F42"/>`,
    down: c => `<path d="M50 22V50M38 40L50 52L62 40" fill="none" stroke="${c}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>`,
    cal: c => `<rect x="30" y="22" width="40" height="34" rx="5" fill="none" stroke="${c}" stroke-width="4.5"/><rect x="30" y="22" width="40" height="9" fill="${c}"/>`,
    cloud: c => `<path d="M34 44a9 9 0 0 1 3-17 12 12 0 0 1 23-2 9 9 0 0 1 6 19z" fill="${c}"/><path d="M40 50l-3 7M50 50l-3 7M60 50l-3 7" stroke="${c}" stroke-width="3.5" stroke-linecap="round"/>`,
    up: c => `<path d="M30 54L44 40L52 47L70 28M58 28H70V40" fill="none" stroke="${c}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>`
  };
  function badgeSvg(shape, metal, enamel, motif, label) {
    const [d, m, h, b] = MET[metal], id = 'fxb' + (++gid);
    const sc = k => SHAPE[shape].replace(/^<(\w+)/, `<$1 transform="translate(50 50) scale(${k}) translate(-50 -50)"`);
    const fs = String(label).length >= 5 ? 11 : String(label).length >= 4 ? 13 : 15;
    return `<svg viewBox="0 0 100 100" aria-hidden="true"><defs>
      <linearGradient id="${id}m" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${h}"/><stop offset=".3" stop-color="${m}"/><stop offset=".65" stop-color="${b}"/><stop offset="1" stop-color="${d}"/></linearGradient>
      <linearGradient id="${id}e" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${enamel[0]}"/><stop offset="1" stop-color="${enamel[1]}"/></linearGradient>
      <clipPath id="${id}c">${sc(.8)}</clipPath></defs>
      <g fill="url(#${id}m)">${SHAPE[shape]}</g><g fill="${d}" opacity=".55">${sc(.86)}</g><g fill="url(#${id}e)">${sc(.8)}</g>
      <g clip-path="url(#${id}c)"><g transform="translate(1.2 1.6)" opacity=".45">${MOTIF[motif]('#000')}</g>${MOTIF[motif](`url(#${id}m)`)}
        <ellipse cx="34" cy="18" rx="40" ry="15" fill="#fff" opacity=".2" transform="rotate(-20 34 18)"/><rect class="fx-bsh" x="20" y="-10" width="10" height="130" fill="#fff" transform="rotate(25 50 50)"/></g>
      <path d="M18 64h64l-5 8 5 8H18l5-8z" fill="url(#${id}m)"/><path d="M18 64h64l-5 8 5 8H18l5-8z" fill="none" stroke="${d}" stroke-opacity=".6" stroke-width="1"/>
      <text x="50" y="${76.5 - (15 - fs) * 0.25}" text-anchor="middle" font-size="${fs}" font-weight="900" font-family="-apple-system,BlinkMacSystemFont,sans-serif" fill="${d}">${esc(label)}</text></svg>`;
  }
  // cats＝[{name, shape, enamel:[上,下], motif, items:[{short, label, got(日付の文字 or ''), need}]}]
  function badgeCaseHtml(cats, title) {
    css();
    const all = cats.reduce((a, c) => a + c.items.length, 0), got = cats.reduce((a, c) => a + c.items.filter(x => x.got).length, 0);
    const tier = (k, n) => { if (k === n - 1 && n >= 4) return 'p'; const q = n > 1 ? k / (n - 1) : 0; return q < 1 / 3 ? 'b' : q < 2 / 3 ? 's' : 'g'; }; // 銅→銀→金、いちばん上はプラチナ
    return `<div class="fx-case"><div class="fx-mat"><div class="fx-felt"><div class="fx-ctitle">BADGES<small>${esc(title || '')} ${got}/${all}</small></div>`
      + cats.map(c => `<div class="fx-cat"><h4>${esc(c.name)}<small>${c.items.filter(x => x.got).length}/${c.items.length}</small></h4><div class="fx-bgrid">${c.items.map((x, k) =>
        `<button type="button" class="fx-bdg${x.got ? '' : ' lock'}" data-info="${esc(`<b>${esc(x.label)}</b>${x.got ? `${esc(x.got)} に達成` : esc(x.need || 'まだ')}`)}">${badgeSvg(c.shape, tier(k, c.items.length), c.enamel, c.motif, x.short)}<small>${esc(x.cap || x.label)}</small></button>`).join('')}</div></div>`).join('')
      + `</div></div></div><div class="fx-binfo" data-role="binfo">バッジを押すと、条件と達成した日が出ます</div>`;
  }
  function bindBadges(root) {
    root.querySelectorAll('.fx-bdg').forEach(b => b.addEventListener('click', () => {
      const info = root.querySelector('[data-role="binfo"]'); if (info) info.innerHTML = b.dataset.info;
      if (!b.classList.contains('lock')) { b.classList.remove('shine'); void b.offsetWidth; b.classList.add('shine'); }
      tick();
    }));
  }

  // ---------- チップの山 ----------
  const CHIP = [['#C92F42', '#8E1F2E'], ['#2F5DB0', '#1F3F7A'], ['#D4A017', '#9A7410'], ['#177083', '#0F4F5D'], ['#F4F1EA', '#BDB6A6']];
  function chipSvg(c, d, stripe) {
    return `<svg class="fx-chip" viewBox="0 0 30 17" aria-hidden="true"><path d="M1 6.5v4c0 3.3 6.3 6 14 6s14-2.7 14-6v-4z" fill="${d}"/>`
      + `<path d="M1 8.5c0 3.3 6.3 6 14 6s14-2.7 14-6" fill="none" stroke="${stripe}" stroke-width="2" stroke-dasharray="2.4 3.2" opacity=".85"/>`
      + `<ellipse cx="15" cy="6.5" rx="14" ry="6" fill="${c}"/><ellipse cx="15" cy="6.5" rx="14" ry="6" fill="none" stroke="${stripe}" stroke-width="2.2" stroke-dasharray="2.2 3.4" opacity=".9"/>`
      + `<ellipse cx="15" cy="6.5" rx="8.5" ry="3.5" fill="none" stroke="${stripe}" stroke-opacity=".7" stroke-width=".9"/><ellipse cx="11" cy="4.6" rx="5" ry="1.4" fill="#fff" opacity=".28"/></svg>`;
  }
  // count 枚を、下が広い山の形にばらまく（多いときは見た目を40枚までにして数字で見せる）
  function heapChips(count, seed) {
    // 下が広い三角の山（いちばん下の段の数＝枚数が入るだけ。7枚まで）。入りきらない分はふもとに散らばる
    const r = rng(seed * 97 + 13), n = Math.max(0, Math.min(40, count)), out = [];
    let w0 = 1; while (w0 < 7 && w0 * (w0 + 1) / 2 < n) w0++;
    let left = Math.min(n, w0 * (w0 + 1) / 2), extra = n - left;
    for (let layer = 0; left > 0; layer++) {
      const w = Math.min(left, w0 - layer);
      for (let j = 0; j < w; j++) {
        const x = 52 - 15 + (j - (w - 1) / 2) * (11.5 + r() * 2) + (r() - .5) * 5, y = 72 - layer * 7.5 - r() * 2.5 - Math.abs(j - (w - 1) / 2) * 1.2;
        out.push({ x, y, layer, rot: (r() - .5) * 16, k: Math.floor(r() * 5) });
      }
      left -= w;
    }
    for (let e = 0; e < extra; e++) { // ふもとの散らばり（手前）
      const side = e % 2 ? 1 : -1, x = 52 - 15 + side * (20 + r() * 32), y = 74 + r() * 4;
      out.push({ x: Math.max(-6, Math.min(80, x)), y, layer: -1, rot: (r() - .5) * 40, k: Math.floor(r() * 5) });
    }
    return out;
  }
  function pileInner(count, seed, freshLast) {
    const cs = heapChips(count, seed), mono = seed % CHIP.length;
    return cs.map((p, i) => { const [c, d] = CHIP[(p.k < 3 ? mono : p.k) % CHIP.length], stripe = c === '#F4F1EA' ? '#C92F42' : '#FFFFFF';
      return chipSvg(c, d, stripe).replace('class="fx-chip"', `class="fx-chip${freshLast && i === cs.length - 1 ? ' new' : ''}" style="left:${(p.x / 104 * 100).toFixed(2)}%;top:${((p.y - 8) / 84 * 100).toFixed(2)}%;transform:rotate(${p.rot.toFixed(1)}deg);--jx:${((i % 3) - 1)}px;z-index:${p.layer * 50 + Math.round(p.y)}"`); }).join('');
  }
  // piles＝[{name, count, seed}]
  function pilesHtml(piles) {
    css();
    return `<div class="fx-piles">${piles.map((p, i) => `<div class="fx-pile" data-i="${i}" data-seed="${p.seed}" data-count="${p.count}"><div class="fx-heap">${pileInner(p.count, p.seed)}</div><div class="fx-pl"><span>${esc(p.name)}</span><b>${p.count}</b>枚</div></div>`).join('')}</div>`;
  }
  // 押すと「じゃらっ」と揺れる。add＝true なら1枚ふえる（見本用）
  function bindPiles(root, add) {
    root.querySelectorAll('.fx-pile').forEach(el => el.addEventListener('click', () => {
      const h = el.querySelector('.fx-heap');
      if (add) { let c = +el.dataset.count + 1; if (c > 40) c = 1; el.dataset.count = c; h.innerHTML = pileInner(c, +el.dataset.seed, true); el.querySelector('.fx-pl b').textContent = c; tick(); return; }
      h.classList.remove('shake'); void h.offsetWidth; h.classList.add('shake'); ticks(3, 60);
    }));
  }

  window.Fun = { css, diceHtml, bindDice, seatOf, podiumHtml, celebrate, trophySvg, showPodium, pilesHtml, bindPiles, badgeSvg, badgeCaseHtml, bindBadges };
})();

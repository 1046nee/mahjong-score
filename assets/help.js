/* まじゃすこ / お助け（2026-12-24〜）: 役の一覧と、子・親の点数表。アプリ（index.html の openHelp）が、開いた時に読み込む。
   - 見るだけの早見表。記録や計算には触らない（役・符・翻の計算は、このアプリの対象外）
   - 役は tools/hai_sheets.py（記事「麻雀の役一覧」と同じ）から tools/make_help.py が書く。点数は式（符×2の(翻＋2)乗）から出す */
(function () {
  'use strict';
  const YAKU = [["1翻",[["立直","リーチ",1,0,"門前でテンパイして宣言","123m456m789p23s55s","4s",""],["一発","イッパツ",1,0,"リーチから1巡以内にアガる"],["門前清自摸和","メンゼンツモ",1,0,"門前でツモアガリ"],["断么九","タンヤオ",1,1,"二〜八の数牌だけ","234m567m345p66s78s","6s",""],["平和","ピンフ",1,0,"順子4つ・両面待ち","123m456p789p23s99m","4s",""],["一盃口","イーペーコー",1,0,"同じ順子が2つ","112233m456p78s55p","9s",""],["役牌","ヤクハイ",1,1,"三元牌・場風・自風の刻子","123m456p33s45s","6s","pon:777z"],["海底摸月","ハイテイ",1,1,"最後の牌でツモ"],["河底撈魚","ホウテイ",1,1,"最後の捨て牌でロン"],["嶺上開花","リンシャンカイホウ",1,1,"嶺上牌でツモ"],["槍槓","チャンカン",1,1,"加槓の牌でロン"]]],["2翻",[["ダブル立直","ダブルリーチ",2,0,"最初の打牌でリーチ"],["七対子","チートイツ",2,0,"対子が7つ","1199m3355p77s22z6z","6z",""],["三色同順","サンショク",2,1,"萬筒索で同じ数の順子","123m123p123s789m5z","5z",""],["一気通貫","イッツー",2,1,"1種類で123・456・789","123456789p234s5m","5m",""],["混全帯么九","チャンタ",2,1,"全部の面子に一九・字牌","123m789p789s111z9m","9m",""],["対々和","トイトイ",2,2,"刻子が4つ","222m999s3z","3z","pon:555p pon:777s"],["三暗刻","サンアンコー",2,2,"暗刻が3つ","222m555p888s34m66s","5m",""],["三色同刻","サンショクドウコー",2,2,"萬筒索で同じ数の刻子","222m222p222s567m8s","8s",""],["三槓子","サンカンツ",2,2,"カンが3回","456m9p","9p","ankan:3333m kan:5555p kan:7777s"],["小三元","ショウサンゲン",2,2,"三元牌の刻子2つ＋雀頭","555z666z77z123m45p","3p",""],["混老頭","ホンロウトウ",2,2,"一九と字牌だけ","111m999p999s111z2z","2z",""]]],["3翻",[["混一色","ホンイツ",3,2,"1種類の数牌＋字牌","234m567m888m11z22z","2z",""],["純全帯么九","ジュンチャン",3,2,"全部の面子に一九（字牌なし）","123m789m123p789s1p","1p",""],["二盃口","リャンペーコー",3,0,"一盃口が2つ","112233m445566p7s","7s",""]]],["6翻",[["清一色","チンイツ",6,5,"1種類の数牌だけ","2233445566778s","8s",""]]],["役満",[["国士無双","コクシムソウ",13,0,"一九字牌13種＋1枚","119m19p19s123456z","7z",""],["四暗刻","スーアンコー",13,0,"暗刻が4つ","111m333p555s777s9p","9p",""],["大三元","ダイサンゲン",13,13,"三元牌の刻子が3つ","555z666z777z12m33p","3m",""],["字一色","ツーイーソー",13,13,"字牌だけ","111z222z333z555z7z","7z",""],["小四喜","ショウスーシー",13,13,"風牌の刻子3つ＋雀頭","111z222z333z44z23m","1m",""],["大四喜","ダイスーシー",13,13,"風牌の刻子が4つ","111z222z333z444z5m","5m",""],["緑一色","リューイーソー",13,13,"二三四六八索と發だけ","223344s666s888s6z","6z",""],["清老頭","チンロウトウ",13,13,"一と九の数牌だけ","111m999m111p999p1s","1s",""],["四槓子","スーカンツ",13,13,"カンが4回","5p","5p","ankan:1111m kan:4444p kan:7777s ankan:2222z"],["九蓮宝燈","チューレンポウトウ",13,0,"1112345678999＋1枚","1112345678999p","5p",""],["天和","テンホー",13,0,"親が配牌でアガリ"],["地和","チーホー",13,0,"子が最初のツモでアガリ"]]]];
  // 条件の下に添える一言（まちがえやすい所だけ。2026-12-24 ユーザーの指定）。条件そのもの（YAKU）は記事と同じ所から作るので、ここに書く
  const NOTE = {
    '平和': '頭（雀頭）は、役牌以外の牌。白・發・中や、場風・自風が頭だと平和になりません',
    '七対子': '同じ牌4枚を2組の対子として使うのは、基本は不成立です',
    '混全帯么九': '頭（雀頭）にも、一・九・字牌が要ります',
    '純全帯么九': '頭（雀頭）にも、一か九が要ります'
  };
  const FIRST = ['立直', '断么九', '平和', '役牌'];      // まず覚える4つ（記事「麻雀の役一覧」のよくある質問と同じ）
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // ================= 点数 =================
  const up = v => Math.ceil(v / 100) * 100, yen = v => v.toLocaleString('en-US');
  const LIM = [['満貫', '5翻', 2000], ['跳満', '6・7翻', 3000], ['倍満', '8〜10翻', 4000], ['三倍満', '11・12翻', 6000], ['役満', '13翻〜', 8000]];
  // 符・翻 → { ron, tsumo:[子の払い, 親の払い] か [オール], man:満貫か }。出ない組み合わせは null
  function pay(fu, han, oya) {
    const b = fu * Math.pow(2, han + 2), man = b >= 2000; return payBase(man ? 2000 : b, oya, man, fu, han);
  }
  function payBase(b, oya, man, fu, han) {
    const noRon = fu === 20, noTsumo = fu === 25 && han < 3, none = (fu === 20 || fu === 25) && han < 2;      // 20符＝平和のツモだけ・25符＝七対子（ツモは3翻から）
    return none ? null : { man, ron: noRon ? 0 : up(b * (oya ? 6 : 4)), tsumo: noTsumo ? null : oya ? [up(b * 2)] : [up(b), up(b * 2)] };
  }
  const tsumoText = t => !t ? '—' : t.length === 1 ? yen(t[0]) + 'オール' : yen(t[0]) + '・' + yen(t[1]);
  const FU = [20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 110];

  const CSS = `
.hp { --hp-top: var(--sheet-head-h, 62px); margin: 0 calc(var(--sx, 16px) * -1); }
.hp-bar { position: sticky; top: calc(var(--hp-top) - 1px); z-index: 2; background: #fff; padding: 2px var(--sx, 16px) 8px; border-bottom: 1px solid var(--ln, #DDE7E4); }
.hp-bar .seg { margin: 0; } .hp-chips { display: flex; gap: 6px; margin-top: 8px; overflow-x: auto; scrollbar-width: none; } .hp-chips::-webkit-scrollbar { display: none; }
.hp-chips button { flex: none; height: 30px; padding: 0 11px; border: 0; border-radius: 15px; background: var(--pc-tint, #E4F3EC); color: var(--pc, #177083); font: inherit; font-size: 13px; font-weight: 700; cursor: pointer; white-space: nowrap; } .hp-chips button.on { background: var(--pc, #177083); color: #fff; } .hp-chips .nk { margin-left: auto; }
.hp-lg { display: flex; flex-wrap: wrap; gap: 2px 12px; padding: 8px var(--sx, 16px) 6px; font-size: 11.5px; font-weight: 700; color: #5C6B68; line-height: 1.6; } .hp-lg .t { width: 13px; margin: 0 3px -4px 0; }
.hp-g { display: flex; align-items: center; height: 30px; padding: 0 var(--sx, 16px); background: var(--pc-tint, #E4F3EC); color: var(--pc, #177083); font-size: 13px; font-weight: 800; position: sticky; top: calc(var(--hp-top) + var(--hp-bar, 84px) - 2px); z-index: 1; } .hp-g.ym { background: #FBF0CF; color: #7A5600; }
.hp-g span, .hp-r .h { flex: none; width: 46px; text-align: center; } .hp-g b { flex: 1; font-weight: 800; } .hp-g span { font-size: 11px; font-weight: 700; }
.hp-r { padding: 9px var(--sx, 16px) 10px; border-bottom: 1px solid #EDF3F1; } .hp-r .a { display: flex; align-items: center; } .hp-r .n { flex: 1; min-width: 0; display: flex; align-items: baseline; gap: 7px; flex-wrap: wrap; } .hp-r .n b { font-size: 16px; font-weight: 900; color: #1F2A28; white-space: nowrap; } .hp-r .n small { font-size: 11.5px; font-weight: 700; color: var(--pc, #177083); white-space: nowrap; }
.hp-r .n i { align-self: center; font-style: normal; font-size: 10px; font-weight: 800; color: #8A5B00; background: #FFF0C2; border-radius: 5px; padding: 1px 6px 2px; white-space: nowrap; } .hp-r .h { font-size: 15px; font-weight: 900; color: #1F2A28; font-variant-numeric: tabular-nums; } .hp-r .h small { font-size: 10.5px; font-weight: 700; } .hp-r .h.x { color: #A9B5B2; font-weight: 700; } .hp-r .h.dn { color: #C62828; }
.hp-r p { margin: 2px 0 0; font-size: 12.5px; font-weight: 600; color: #4F5C5A; line-height: 1.5; } .hp-r p.nt { position: relative; margin-top: 3px; padding-left: 17px; font-size: 12px; font-weight: 700; color: #A8480F; } .hp-r p.nt::before { content: '!'; position: absolute; left: 0; top: 2.5px; width: 13px; height: 13px; border-radius: 50%; background: #E9A27F; color: #fff; font-size: 10px; font-weight: 900; line-height: 13px; text-align: center; }
.hp-h { display: flex; align-items: flex-end; margin-top: 7px; } .hp-h .t { flex: 0 1 21px; } .hp-h .sp { flex: 0 1 4px; } .hp-h .sp.w { flex: 0 1 8px; }
.hp .t { display: inline-block; aspect-ratio: 154 / 203; background: url(/assets/help/tiles.webp) 0 0 / 900% 400% no-repeat; min-width: 0; } .hp .t.win { border-radius: 3px; box-shadow: 0 0 0 2px var(--pc, #177083); } .hp .t.bk { background: linear-gradient(#F2A93B 78%, #fff 78%); border-radius: 3px; box-shadow: inset 0 0 0 1px rgba(0,0,0,.12); }
.hp-h .yk { position: relative; flex: 0 1 27.7px; aspect-ratio: 203 / 154; } .hp-h .yk .t { position: absolute; left: 50%; top: 50%; width: 75.9%; transform: translate(-50%, -50%) rotate(90deg); }
.hp-none { padding: 28px 0; text-align: center; font-size: 13px; color: #6B7A77; }
.hp-out { position: sticky; top: calc(var(--hp-top) + var(--hp-bar, 50px) - 2px); z-index: 1; display: flex; align-items: center; justify-content: space-between; gap: 10px; min-height: 62px; padding: 8px var(--sx, 16px); background: var(--pc-tint, #E4F3EC); } .hp-out .k { font-size: 12.5px; font-weight: 800; color: var(--pc, #177083); line-height: 1.45; white-space: nowrap; } .hp-out .v { text-align: right; line-height: 1.25; } .hp-out .v b { font-size: 25px; font-weight: 900; color: #1F2A28; font-variant-numeric: tabular-nums; } .hp-out .v small { font-size: 12px; font-weight: 800; color: #4F5C5A; } .hp-out .v div { font-size: 13.5px; font-weight: 800; color: #1F2A28; font-variant-numeric: tabular-nums; } .hp-out em { font-style: normal; font-size: 11px; font-weight: 700; color: #5C6B68; margin-right: 5px; }
.hp-t { padding: 12px var(--sx, 16px) 0; } .hp-t h4 { margin: 0 0 6px; font-size: 14px; font-weight: 800; color: #1F2A28; } .hp-t h4 small { margin-left: 6px; font-size: 11.5px; font-weight: 600; color: #6B7A77; }
.hp-t table { width: 100%; border-collapse: separate; border-spacing: 0; table-layout: fixed; border: 1px solid var(--ln, #DDE7E4); border-radius: 12px; overflow: hidden; font-variant-numeric: tabular-nums; } .hp-t th, .hp-t td { border-bottom: 1px solid #EDF3F1; border-right: 1px solid #EDF3F1; padding: 0; text-align: center; } .hp-t tr > :last-child { border-right: 0; } .hp-t tr:last-child > * { border-bottom: 0; }
.hp-t th { height: 28px; background: #F1F6F4; font-size: 12px; font-weight: 800; color: #4F5C5A; } .hp-t tbody th { font-size: 12.5px; } .hp-t tr.use th { background: #FFF3CC; color: #7A5600; } .hp-t tr.use td { background: #FFFBEE; }
.hp-t td button { display: block; width: 100%; height: 41px; padding: 0 1px; border: 0; background: none; font: inherit; color: #1F2A28; cursor: pointer; line-height: 1.2; } .hp-t td b { display: block; font-size: 14.5px; font-weight: 800; } .hp-t td small { display: block; font-size: 10px; font-weight: 600; color: #6B7A77; white-space: nowrap; letter-spacing: -.02em; } .hp-t td.no { color: #BAC5C2; font-size: 12px; } .hp-t td.man b { font-size: 13px; color: var(--pc, #177083); }
.hp-t td.on, .hp-t tr.use td.on { background: var(--pc, #177083); } .hp-t td.on b, .hp-t td.on small { color: #fff; }
.hp-t .lim th { width: 74px; } .hp-t .lim th small { display: block; font-size: 10px; font-weight: 600; color: #6B7A77; } .hp-t .lim td button { height: 40px; } .hp-t .lim td b { font-size: 16px; } .hp-t .lim td small { font-size: 13px; color: #1F2A28; font-weight: 700; line-height: 1.4; }
.hp-n { margin: 8px 0 0; font-size: 12px; font-weight: 600; color: #5C6B68; line-height: 1.65; } .hp-fu { margin: 14px var(--sx, 16px) 0; border: 1px solid var(--ln, #DDE7E4); border-radius: 12px; overflow: hidden; } .hp-fu summary { display: flex; align-items: center; height: 44px; padding: 0 12px; font-size: 14px; font-weight: 800; color: var(--pc, #177083); cursor: pointer; list-style: none; } .hp-fu summary::-webkit-details-marker { display: none; } .hp-fu summary::after { content: '▾'; margin-left: auto; font-size: 13px; } .hp-fu[open] summary::after { content: '▴'; }
.hp-fu dl { margin: 0; padding: 0 12px 10px; font-size: 12.5px; line-height: 1.6; color: #33403D; } .hp-fu dl div { display: flex; gap: 10px; padding: 5px 0; border-top: 1px solid #EDF3F1; } .hp-fu dt { flex: none; width: 76px; font-weight: 800; } .hp-fu dd { margin: 0; font-weight: 600; } .hp-fu dd b { color: var(--pc, #177083); font-weight: 800; }
.hp-ln { display: flex; flex-direction: column; margin: 14px 0 0; border-top: 6px solid var(--sg, #EDF3F1); border-bottom: 6px solid var(--sg, #EDF3F1); } .hp-ln a { display: flex; align-items: center; min-height: 44px; padding: 4px var(--sx, 16px); font-size: 13.5px; font-weight: 700; color: var(--pc, #177083); text-decoration: none; } .hp-ln a + a { border-top: 1px solid #EDF3F1; } .hp-ln a::after { content: '›'; margin-left: auto; font-size: 18px; color: #B5C3BF; }
@media (max-width: 374px) { .hp-t td small { font-size: 9.5px; letter-spacing: -.05em; } .hp-t td b { font-size: 13.5px; } .hp-chips { gap: 4px; } .hp-chips button { padding: 0 7px; font-size: 12px; } }
`;
  function css() { if (document.getElementById('hp-css')) return; const st = document.createElement('style'); st.id = 'hp-css'; st.textContent = CSS; document.head.appendChild(st); }

  // ================= 牌 =================
  const ROW = { m: 0, p: 1, s: 2, z: 3 };
  const tile = (s, n, cls = '') => s === 'b' ? '<i class="t bk"></i>' : `<i class="t${cls}" style="background-position:${(n - 1) / 8 * 100}% ${ROW[s] / 3 * 100}%"></i>`;
  const groups = str => (str.match(/\d+[mpsz]/g) || []).map(g => [...g.slice(0, -1)].map(d => [g.slice(-1), +d]));
  const NUM = '一二三四五六七八九', Z = '東南西北白發中', say = (s, n) => s === 'z' ? Z[n - 1] : NUM[n - 1] + { m: '萬', p: '筒', s: '索' }[s];
  function hand(h, win, melds) {      // 手の牌｜アガリ牌（枠）｜鳴いた組（横向き。暗槓は両端を裏に）
    const sp = '<i class="sp"></i>', w = groups(win)[0][0]; let o = groups(h).map(g => g.map(t => tile(...t)).join('')).join(sp) + '<i class="sp w"></i>' + tile(w[0], w[1], ' win');
    (melds ? melds.split(' ') : []).forEach(m => { const [k, t] = m.split(':'), g = groups(t)[0]; o += '<i class="sp w"></i>' + (k === 'ankan' ? tile('b') + tile(...g[1]) + tile(...g[2]) + tile('b') : `<i class="yk">${tile(...g[0])}</i>` + g.slice(1).map(x => tile(...x)).join('')); });
    return `<div class="hp-h" role="img" aria-label="例: ${groups(h).map(g => g.map(t => say(...t)).join('')).join(' ')} アガリ牌 ${say(...w)}">${o}</div>`;
  }

  // ================= 役の一覧 =================
  function yakuHtml(st) {
    const han = (v, m) => v >= 13 ? '<small>役満</small>' : `${v}<small>翻</small>`;
    return `<div class="hp-lg"><span>${tile('s', 4, ' win')}枠の牌＝アガリ牌</span><span>横向きの組＝鳴いた牌</span><span>ドラだけではアガれません</span></div>` + YAKU.map(([g, L]) => {
      const rows = L.filter(y => !st.naki || y[3]).map(([nm, yomi, m, n, cond, h, w, md]) => `<div class="hp-r"><div class="a"><div class="n"><b>${esc(nm)}</b><small>${esc(yomi)}</small>${FIRST.includes(nm) ? '<i>まず覚える</i>' : ''}</div><span class="h">${han(m)}</span><span class="h ${n ? (n < m ? 'dn' : '') : 'x'}">${n ? han(n) : '×'}</span></div><p>${esc(cond)}</p>${NOTE[nm] ? `<p class="nt">${esc(NOTE[nm])}</p>` : ''}${h ? hand(h, w, md) : ''}</div>`).join('');
      return rows && `<section data-g="${g}"><div class="hp-g${g === '役満' ? ' ym' : ''}"><b>${g}の役</b><span>門前</span><span>鳴くと</span></div>${rows}</section>`;
    }).join('') + links([['/blog-yaku-ichiran.html', '役を1つずつ、牌の絵でくわしく（記事）'], ['/blog-yaku-list.html', 'はじめての人が、まず覚える役10個（記事）']]);
  }
  const links = L => `<div class="hp-ln">${L.map(([u, t]) => `<a href="${u}" target="_blank" rel="noopener">${t}</a>`).join('')}</div>`;

  // ================= 点数表 =================
  function outHtml(st, oya) {
    const [f, h] = st.sel, lim = f === 'L', p = lim ? payBase(LIM[h][2], oya, true, 30, 5) : pay(f, h, oya), who = oya ? '親' : '子';
    return `<div class="k">${who}の${lim ? LIM[h][0] : `${h}翻 ${f}符`}${lim ? `<br>${LIM[h][1]}` : p.man ? '<br>満貫' : ''}</div><div class="v"><div>${p.ron ? `<em>ロン</em><b>${yen(p.ron)}</b><small>点</small>` : '<em>ロン</em>なし'}</div><div><em>ツモ</em>${tsumoText(p.tsumo)}${p.tsumo && !oya ? '<small>（子・親）</small>' : ''}</div></div>`;
  }
  function scoreHtml(st, oya) {
    const on = (f, h) => st.sel[0] === f && st.sel[1] === h ? ' on' : '', who = oya ? '親' : '子';
    const cell = (f, h) => { const p = pay(f, h, oya); return !p ? '<td class="no">—</td>' : `<td class="${p.man ? 'man' : ''}${on(f, h)}"><button type="button" data-f="${f}" data-h="${h}">${p.man ? `<b>満貫</b><small>${yen(p.ron || up(2000 * (oya ? 6 : 4)))}</small>` : `<b>${p.ron ? yen(p.ron) : '—'}</b><small>${tsumoText(p.tsumo)}</small>`}</button></td>`; };
    return `<div class="hp-out" aria-live="polite">${outHtml(st, oya)}</div>
      <div class="hp-t"><h4>${who}の点数 1〜4翻<small>上＝ロン・下＝ツモ</small></h4><table><colgroup><col style="width:15%"></colgroup><thead><tr><th></th>${[1, 2, 3, 4].map(h => `<th>${h}翻</th>`).join('')}</tr></thead><tbody>${FU.map(f => `<tr class="${f === 30 || f === 40 ? 'use' : ''}"><th>${f}符</th>${[1, 2, 3, 4].map(h => cell(f, h)).join('')}</tr>`).join('')}</tbody></table>
      <p class="hp-n">黄色＝いちばんよく出る30符・40符。20符は平和のツモだけ、25符は七対子だけです。${st.three ? '<br>三麻のツモは、北家がいない2人払い。上は「ツモ損あり」の1人分です。' : ''}</p></div>
      <div class="hp-t"><h4>5翻から上は、符を数えない</h4><table class="lim"><thead><tr><th></th><th style="width:auto">ロン</th><th style="width:auto">ツモ${oya ? '' : '（子・親）'}</th></tr></thead><tbody>${LIM.map(([n, h, b], i) => { const p = payBase(b, oya, true, 30, 5); return `<tr><th>${n}<small>${h}</small></th><td class="${on('L', i)}"><button type="button" data-f="L" data-h="${i}"><b>${yen(p.ron)}</b></button></td><td class="${on('L', i)}"><button type="button" data-f="L" data-h="${i}"><small>${tsumoText(p.tsumo)}</small></button></td></tr>`; }).join('')}</tbody></table>
      <p class="hp-n">本場は1本につき、ロンは＋300点、ツモは1人＋100点。4翻30符・3翻60符を満貫にする（切り上げ満貫）かと、13翻以上を役満にするかは、始める前に決めておきます。</p></div>
      <details class="hp-fu"><summary>符の数え方</summary><dl>
        <div><dt>はじめに</dt><dd><b>20符</b></dd></div><div><dt>アガリ方</dt><dd>鳴かずにロン <b>＋10</b>／ツモ <b>＋2</b></dd></div><div><dt>待ち</dt><dd>嵌張・辺張・単騎 <b>＋2</b>／両面・双碰 0</dd></div><div><dt>雀頭</dt><dd>役牌なら <b>＋2</b></dd></div>
        <div><dt>刻子</dt><dd>ポン <b>＋2</b>／手の中で3枚 <b>＋4</b></dd></div><div><dt>槓子</dt><dd>明槓 <b>＋8</b>／暗槓 <b>＋16</b></dd></div><div><dt>一・九・字牌</dt><dd>の刻子・槓子は、上の<b>2倍</b></dd></div><div><dt>さいごに</dt><dd>合計を<b>10の位に切り上げ</b>（32符→40符）</dd></div>
        <div><dt>決まった形</dt><dd>平和のツモ20符・平和のロン30符・七対子25符。鳴いて20符のままなら30符</dd></div></dl></details>` + links([['/blog-score-table.html', '手を選ぶと、符と点数が出る計算ツール（記事）'], ...(st.three ? [['/blog-sanma-score-table.html', '三麻の点数表（ツモ損あり・なし）（記事）']] : []), ['/score-basics.html', '点数計算のきほん']]);
  }

  // ================= 画面 =================
  const TABS = [['yaku', '役の一覧'], ['ko', '点数表（子）'], ['oya', '点数表（親）']];
  function html() {
    css(); return `<div class="hp"><div class="hp-bar"><div class="seg" role="tablist">${TABS.map(([k, t]) => `<button type="button" role="tab" data-tab="${k}">${t}</button>`).join('')}</div><div class="hp-chips"></div></div><div class="hp-body"></div></div>`;
  }
  // opt.three＝三麻・opt.tab＝はじめに見せる所。最後に見ていた所は、ページを開いている間だけ覚える
  let mem = { tab: 'yaku', naki: false, sel: [30, 1] };
  function bind(root, opt) {
    const box = root.querySelector('.hp'), bar = box.querySelector('.hp-bar'), body = box.querySelector('.hp-body'), chips = box.querySelector('.hp-chips'), st = mem; st.three = !!(opt && opt.three); if (opt && opt.tab) st.tab = opt.tab;
    const sc = box.closest('.form-modal-box') || document.scrollingElement, toTop = () => { sc.scrollTop = 0; };
    const barH = () => box.style.setProperty('--hp-bar', bar.offsetHeight + 'px');
    function draw() {
      box.querySelectorAll('[data-tab]').forEach(b => { const on = b.dataset.tab === st.tab; b.classList.toggle('on', on); b.setAttribute('aria-selected', on); });
      const y = st.tab === 'yaku'; chips.style.display = y ? '' : 'none'; if (y) chips.innerHTML = YAKU.map(([g]) => `<button type="button" data-go="${g}">${g}</button>`).join('') + `<button type="button" class="nk${st.naki ? ' on' : ''}" data-naki aria-pressed="${st.naki}">鳴ける役だけ</button>`;
      body.innerHTML = y ? yakuHtml(st) : scoreHtml(st, st.tab === 'oya'); barH();
    }
    box.addEventListener('click', e => {
      const t = e.target.closest('button'); if (!t) return;
      if (t.dataset.tab) { if (st.tab !== t.dataset.tab) { st.tab = t.dataset.tab; draw(); toTop(); } return; }
      if ('naki' in t.dataset) { st.naki = !st.naki; draw(); toTop(); return; }
      if (t.dataset.go) { const s = body.querySelector(`[data-g="${t.dataset.go}"]`); if (s) sc.scrollTo({ top: sc.scrollTop + s.getBoundingClientRect().top - bar.getBoundingClientRect().bottom + 1, behavior: 'smooth' }); return; }
      if (t.dataset.f) { st.sel = [t.dataset.f === 'L' ? 'L' : +t.dataset.f, +t.dataset.h]; const oya = st.tab === 'oya'; body.querySelector('.hp-out').innerHTML = outHtml(st, oya); body.querySelectorAll('td.on').forEach(x => x.classList.remove('on')); body.querySelectorAll(`button[data-f="${t.dataset.f}"][data-h="${t.dataset.h}"]`).forEach(x => x.parentElement.classList.add('on')); }
    });
    draw(); requestAnimationFrame(barH); setTimeout(barH, 300);
  }
  window.Help = { html, bind, _: { YAKU, pay, payBase, LIM, FU, tsumoText } };      // _＝tools/help_test.py が確かめるのに使う
})();

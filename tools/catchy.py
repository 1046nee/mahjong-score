# -*- coding: utf-8 -*-
"""投稿の1枚を「キャッチー」に見せる共通の部品（2026-12-11 ユーザーの指定・見本＝2026年の誕生日カレンダー）。
- CSS: 太い色の枠＋上の色帯のカード（.cy）・地のしま模様・大きな透かし（.wm）・白い札（.tile）
- ICON: 透かしや見出しに使う小さな絵（SVG。絵文字は使わない）
使い方: from catchy import CSS, ICON  →  <style> に {CSS} を入れ、カードに style="--c:色" を付ける
"""

# --c＝そのカードの色（チームの色・区分の色）。--cl＝薄い地の色（無ければ --c から作る）
CSS = """
.cy { position: relative; border-radius: 12px; overflow: hidden; border: 3px solid var(--c);
  background: repeating-linear-gradient(135deg, color-mix(in srgb, var(--c) 13%, #fff) 0 8px, color-mix(in srgb, var(--c) 6%, #fff) 8px 16px); }
.cy > .hd { position: relative; display: flex; align-items: center; gap: 6px; background: var(--c); color: var(--f, #fff); padding: 3px 9px 4px; font-weight: 900; }
.cy .wm { position: absolute; right: -8px; bottom: -14px; width: 120px; height: 120px; color: var(--c); opacity: .10; pointer-events: none; }
.cy .wm svg, .cy .wm img { width: 100%; height: 100%; display: block; }
.cy .wmt { position: absolute; right: -4px; bottom: -22px; font-family: 'Montserrat', sans-serif; font-size: 110px; font-weight: 900; line-height: 1; color: var(--c); opacity: .10; pointer-events: none; }
.tile { position: relative; background: #fff; border-radius: 9px; box-shadow: 0 1px 2px rgba(0,0,0,.10); }
.pill { display: inline-block; font-weight: 900; color: var(--f, #fff); background: var(--c); border-radius: 5px; padding: 0 6px 1px; }   /* 和文は下に寄って見えるので下を1px多く */
.bu3 { border-radius: 9px; background: radial-gradient(circle at 50% 35%, #fff 0, color-mix(in srgb, var(--c) 30%, #fff) 75%); border: 2px solid var(--c); object-fit: contain; object-position: bottom; }
"""
FONT_LINK = '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&family=Montserrat:wght@800;900&display=swap" rel="stylesheet">'

ICON = {
    "briefcase": '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M9 3h6a2 2 0 0 1 2 2v1h3a2 2 0 0 1 2 2v4H2V8a2 2 0 0 1 2-2h3V5a2 2 0 0 1 2-2zm0 2v1h6V5zM2 13h8v2h4v-2h8v5a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2z"/></svg>',
    "star": '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2l3 6.5 7 .9-5.2 4.8 1.4 7L12 17.6 5.8 21.2l1.4-7L2 9.4l7-.9z"/></svg>',
    "shop": '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M3 4h18l1 5a3 3 0 0 1-5 2.2A3 3 0 0 1 12 11a3 3 0 0 1-5 .2A3 3 0 0 1 2 9zm1 9h16v7H4zm6 2v5h4v-5z"/></svg>',
    "monitor": '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M3 4h18a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1h-7v2h3v2H7v-2h3v-2H3a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1zm1 2v9h16V6z"/></svg>',
    "book": '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M4 3h6a3 3 0 0 1 2 .8A3 3 0 0 1 14 3h6v16h-6a2 2 0 0 0-2 2 2 2 0 0 0-2-2H4zm2 2v12h4a4 4 0 0 1 1 .2V6a1 1 0 0 0-1-1zm12 0h-4a1 1 0 0 0-1 1v11.2a4 4 0 0 1 1-.2h4z"/></svg>',
    "mic": '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2a3 3 0 0 1 3 3v6a3 3 0 0 1-6 0V5a3 3 0 0 1 3-3zM5 10h2a5 5 0 0 0 10 0h2a7 7 0 0 1-6 6.9V20h3v2H8v-2h3v-3.1A7 7 0 0 1 5 10z"/></svg>',
    "heart": '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 21s-8-5.2-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 10c0 5.8-8 11-8 11z"/></svg>',
    "crown": '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M3 7l4.5 4L12 4l4.5 7L21 7l-2 11H5zm2 13h14v2H5z"/></svg>',
    "tile": '<svg viewBox="0 0 24 24"><rect x="5" y="2" width="14" height="20" rx="2.5" fill="currentColor"/><rect x="7.5" y="4.5" width="9" height="15" rx="1.2" fill="#fff" opacity=".5"/></svg>',
    "quote": '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M4 6h6v6c0 3.3-1.8 5.6-5 6.3l-.6-1.6C6.2 16 7 14.6 7 13H4zm10 0h6v6c0 3.3-1.8 5.6-5 6.3l-.6-1.6C16.2 16 17 14.6 17 13h-3z"/></svg>',
}

# 塗った札（背景色のある小さな箱）の中で、文字の見た目の上下の真ん中が箱の真ん中からずれていないかを測る（2026-12-11 ユーザーの指定「文字の位置とカードの位置がアンバランス」をなくす）。
# 文字の見た目の上端・下端は canvas の measureText（actualBoundingBox）で測る。行の箱（getClientRects）ではなく、字の墨の範囲で比べる。
# 使い方: off = page.evaluate(CENTER_JS) → [(文字, ずれpx)]。|ずれ| が 0.6px をこえたら直す（字の形による0.5px前後は残る）（画像は2倍で書き出すので、0.5pxでも目に見える）（下にずれる＝正の値）
CENTER_JS = r"""
(() => {
  const cv = document.createElement('canvas').getContext('2d'); const out = [];
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    const bg = cs.backgroundColor; if (!bg || bg === 'rgba(0, 0, 0, 0)' || bg === 'transparent') continue;
    const r = el.getBoundingClientRect(); if (r.height > 46 || r.height < 8 || r.width < 8) continue;
    if ([...el.childNodes].some(n => n.nodeType === 1 && n.tagName !== 'BR')) continue;      // 文字だけの札
    const t = el.textContent.trim(); if (!t) continue;
    cv.font = `${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    const m = cv.measureText(t);
    const rg = document.createRange(); rg.selectNodeContents(el); const lines = rg.getClientRects(); if (lines.length !== 1) continue;
    const lb = lines[0];
    const fa = m.fontBoundingBoxAscent, fd = m.fontBoundingBoxDescent;
    const base = lb.top + (lb.height - (fa + fd)) / 2 + fa;          // 行の箱の中の文字の基準線
    const inkTop = base - m.actualBoundingBoxAscent, inkBot = base + m.actualBoundingBoxDescent;
    const bt = parseFloat(cs.borderTopWidth), bb = parseFloat(cs.borderBottomWidth);
    const boxMid = (r.top + bt + r.bottom - bb) / 2;
    const off = (inkTop + inkBot) / 2 - boxMid;
    if (Math.abs(off) > .6) out.push([t.slice(0, 14), Math.round(off * 10) / 10]);
  }
  return out;
})()
"""

# 塗った札（ピル）が、近くの文字にかぶっていないかを測る（2026-12-11 ユーザーの指定「カード自体が近くにある文字と被っているときがある」）。
# 札＝背景色があり角が丸い、文字だけの小さな箱。札の外にある文字（行ごとの墨の箱）と重なる・3pxより近いときに返す（[札の数, 一覧]）。
# 使い方: bad = page.evaluate(OVERLAP_JS) → [(札の文字, 重なった文字)]。空でなければ札の上下の余白・行の高さを直す
OVERLAP_JS = r"""
(() => {
  const pills = [...document.querySelectorAll('body *')].filter(el => {
    const cs = getComputedStyle(el), bg = cs.backgroundColor;
    if (!bg || bg === 'rgba(0, 0, 0, 0)' || bg === 'transparent' || parseFloat(cs.borderTopLeftRadius) < 2) return false;
    const r = el.getBoundingClientRect(); if (r.height > 46 || r.height < 8 || r.width < 8) return false;
    return !!el.textContent.trim() && ![...el.children].some(c => !['BR', 'SMALL', 'B', 'EM', 'I', 'SPAN'].includes(c.tagName) || c.getBoundingClientRect().height > 46 || !['rgba(0, 0, 0, 0)', 'transparent'].includes(getComputedStyle(c).backgroundColor));      // 中に色の札を持つ箱（2つの札をつないだもの）は札とみなさない
  });
  const out = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const texts = []; let n; while ((n = w.nextNode())) if (n.textContent.trim()) texts.push(n);
  for (const p of pills) {
    const pr = p.getBoundingClientRect();
    for (const t of texts) {
      if (p.contains(t)) continue;      // 札の外の字はすべて比べる（札を中に持つ親の字も。2026-12-11 役満の「決勝」「セミ」が日付にかぶっていたのを見落とした）
      const pe = t.parentElement; if (getComputedStyle(pe).visibility === 'hidden' || +getComputedStyle(pe).opacity < .3) continue;
      const rg = document.createRange(); rg.selectNodeContents(t);
      for (const r of rg.getClientRects()) {
        const fs = parseFloat(getComputedStyle(pe).fontSize), ink = fs * .78;            // 字の墨の高さ（行の箱ではなく）
        const top = r.top + (r.height - ink) / 2, bot = top + ink;
        const ox = Math.min(pr.right, r.right) - Math.max(pr.left, r.left), oy = Math.min(pr.bottom, bot) - Math.max(pr.top, top);
        if (ox > 1 && oy > -3) { /* 重なる・3px より近い（くっついて見える） */ out.push([p.textContent.trim().slice(0, 10), t.textContent.trim().slice(0, 10), Math.round(oy * 10) / 10]); break; }
      }
    }
  }
  // 札の中の余白が足りない（字が枠のぎりぎり）: 左右は3px・上下は墨から1.5px より狭いと返す
  const cv = document.createElement('canvas').getContext('2d');
  for (const p of pills) {
    const pr = p.getBoundingClientRect(), cs = getComputedStyle(p), rg = document.createRange(); rg.selectNodeContents(p);
    if (rg.getClientRects().length > 1) continue;      // 2行の札（役の名前＋小さな字など）は測らない
    const tr = rg.getBoundingClientRect(); cv.font = `${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    const m = cv.measureText(p.textContent.trim()), inkH = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent;
    const bt = parseFloat(cs.borderTopWidth) || 0, bl = parseFloat(cs.borderLeftWidth) || 0;
    const side = Math.min(tr.left - pr.left - bl, pr.right - bl - tr.right), vert = (pr.height - bt * 2 - inkH) / 2;
    if (side < 3 || vert < 1.5) out.push(['きつい', p.textContent.trim().slice(0, 10), Math.round(side * 10) / 10, Math.round(vert * 10) / 10]);
  }
  return [pills.length, out.slice(0, 30)];
})()
"""

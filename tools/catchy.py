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
.pill { display: inline-block; font-weight: 900; color: var(--f, #fff); background: var(--c); border-radius: 5px; padding: 0 6px; line-height: 1.5; }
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

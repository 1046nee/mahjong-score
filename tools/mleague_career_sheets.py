# -*- coding: utf-8 -*-
"""Mリーガーの「経歴シリーズ」7枚（Xの投稿用。2026-12-16 ユーザーの依頼。職歴の投稿が伸びたので、その続き）。
  1 road      … プロになってから、Mリーガーになるまで何年？（プロ入りの年 → ドラフトの年）
  2 proage    … 何歳でプロになった？（遅咲きも）
  3 hometown  … 出身地マップ
  4 tsunagari … Mリーガー同士のつながり図（同期・同じ雀荘・きっかけ…公に語られたものだけ）
  6 onaidoshi … 同い年のMリーガー（生まれた年ごと）
  7 draft     … ドラフトの歴史（今の40人は、いつ・どのチームに・何番目に指名された？）
  9 youtube   … YouTubeチャンネルの登録者数
データ: tools/data/mleague_career.json（Wikipedia の各選手の記事・各チャンネルのページ。2026-12-16 に確認）。生年月日は mleague_teams_sheet.BIRTH。
顔は tools/bust.py（3D動画の上半身）。チームの色は mleague_teams_sheet.TCOL（ドリブンズは緑）。
出力: まじゃすこ素材/x/mleague-career/<名前>.png
実行: python tools/mleague_career_sheets.py [road proage …]（無ければ全部）
"""
import io, json, os, re, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402
from bust import img_tag  # noqa: E402
from catchy import CSS as CY, FONT_LINK  # noqa: E402
from japan_map import japan_svg, pos as jpos  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-career")
D = json.load(open(os.path.join(ROOT, "tools", "data", "mleague_career.json"), encoding="utf-8"))
P = D["players"]; BY = {p["name"]: p for p in P}
CHECKED = "2026年12月16日"
SHORT = {"EARTH JETS": "JETS", "赤坂ドリブンズ": "ドリブンズ", "EX風林火山": "風林火山", "KADOKAWAサクラナイツ": "サクラナイツ", "KONAMI麻雀格闘倶楽部": "KONAMI",
         "渋谷ABEMAS": "ABEMAS", "セガサミーフェニックス": "フェニックス", "TEAM RAIDEN / 雷電": "雷電", "BEAST X": "BEAST X", "U-NEXT Pirates": "Pirates"}
def tc(team): return MT.TCOL[team][0]
def fg(team): return "#1F1F1F" if team == "TEAM RAIDEN / 雷電" else "#fff"
def by(n): return int(MT.BIRTH[n][:4]) if n in MT.BIRTH else None
def face(n, cls="bu bu3"): return img_tag(n, cls=cls)
def npill(n, team=None):
    t = team or BY[n]["team"]; return f'<span class="pill" style="--c:{tc(t)};--f:{fg(t)}">{n}</span>'


def page(title, sub, body, css="", src=""):
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
{FONT_LINK}<style>
{CY}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 12px 14px 30px; position: relative; font-feature-settings: "palt"; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 10px 12px; }}
header h1 {{ flex: 1; font-size: 27px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 12.5px; font-weight: 700; color: #DDF0EC; margin-top: 2px; }}
{LOGO_CSS}
.num {{ font-family: 'Montserrat', sans-serif; font-weight: 900; }}
.src {{ font-size: 9.5px; font-weight: 700; color: #6B7A77; margin-top: 7px; line-height: 1.55; }}
footer {{ position: absolute; left: 14px; right: 14px; bottom: 9px; display: flex; justify-content: space-between; font-size: 10px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
.pill {{ font-size: 11px; padding: 1px 7px 2px; border-radius: 6px; white-space: nowrap; }}
{css}
</style></head><body>
<header><h1>{title}<small>{sub}</small></h1>{logo_html()}</header>
{body}
<p class="src">{src}</p>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>{CHECKED}時点</span></footer>
<script>document.fonts.ready.then(() => document.body.dataset.fit = 1);</script>
</body></html>"""


# ---------------- 1 プロ入り → Mリーガーまで ----------------
def road():
    rows = sorted([p for p in P if p["pro_year"]], key=lambda p: (-(p["draft_year"] - p["pro_year"]), p["pro_year"]))
    Y0, Y1 = 1994, 2027
    def X(y): return (y - Y0) / (Y1 - Y0) * 100
    ticks = "".join(f'<i style="left:{X(y)}%"><b>{y}</b></i>' for y in range(1995, 2027, 5))
    body = ""
    for k, p in enumerate(rows):
        n = p["name"]; yrs = p["draft_year"] - p["pro_year"]; c = tc(p["team"])
        lab = "同じ年！" if yrs == 0 else f'<b class="num">{yrs}</b>年'
        body += (f'<div class="rw{" top" if k < 3 else ""}{" zero" if yrs == 0 else ""}">{face(n, "bu bu3 f")}<div class="nm">{npill(n)}</div>'
                 f'<div class="tl"><span class="bar" style="left:{X(p["pro_year"])}%;width:{max(.8, X(p["draft_year"]) - X(p["pro_year"]))}%;--c:{c}"></span>'
                 f'<span class="d0" style="left:{X(p["pro_year"])}%">{p["pro_year"]}</span><span class="d1" style="left:{X(p["draft_year"])}%;--c:{c}"></span>'
                 f'<span class="yr" style="left:calc({X(p["draft_year"])}% + 9px)">{lab}</span></div></div>')
    css = """
.ax { position: relative; height: 22px; margin: 8px 0 0 176px; margin-right: 52px; } .ax i { position: absolute; top: 0; height: 22px; border-left: 1px dashed #9DB9B2; } .ax b { position: absolute; left: 3px; top: 2px; font: 900 11px Montserrat; color: #5C7A73; }
.leg { display: flex; gap: 14px; align-items: center; font-size: 11.5px; font-weight: 800; margin: 8px 2px 0; } .leg span { display: inline-flex; align-items: center; gap: 5px; }
.leg .a { width: 10px; height: 10px; border-radius: 50%; background: #fff; border: 3px solid #5C7A73; } .leg .b { width: 12px; height: 12px; background: #E75620; border-radius: 3px; transform: rotate(45deg); }
.list { background: #fff; border: 3px solid #177083; border-radius: 12px; padding: 4px 8px; margin-top: 2px; }
.rw { display: flex; align-items: center; height: 29.5px; border-bottom: 1px solid #EEF3F1; } .rw:last-child { border: 0; }
.rw.top { background: repeating-linear-gradient(135deg, #FFF4D6 0 8px, #FFFBEF 8px 16px); border-radius: 6px; }
.rw.zero { background: repeating-linear-gradient(135deg, #E4F3EC 0 8px, #F3FAF6 8px 16px); border-radius: 6px; }
.rw .f { width: 27px; height: 27px; flex: none; border-width: 1.5px; border-radius: 7px; --c: #177083; }
.nm { width: 136px; flex: none; padding-left: 6px; } .nm .pill { font-size: 11.5px; }
.tl { position: relative; flex: 1; height: 100%; margin-right: 44px; }
.bar { position: absolute; top: 11px; height: 8px; border-radius: 4px; background: var(--c); }
.d0 { position: absolute; top: 3px; transform: translateX(-50%); width: 0; } .d0::before { content: ""; position: absolute; left: -6px; top: 6px; width: 7px; height: 7px; border-radius: 50%; background: #fff; border: 3px solid #5C7A73; }
.d0 { font-size: 0; }
.d1 { position: absolute; top: 9px; width: 12px; height: 12px; margin-left: -6px; background: #E75620; border-radius: 3px; transform: rotate(45deg); }
.yr { position: absolute; top: 5px; font-size: 12px; font-weight: 900; color: #1F2A28; white-space: nowrap; } .yr b { font-size: 16px; color: #E75620; }
.rw.zero .yr { color: #16804A; }
"""
    body = f'<div class="leg"><span><i class="a"></i>プロになった年</span><span><i class="b"></i>Mリーグのドラフトで指名された年</span></div><div class="ax">{ticks}</div><div class="list">{body}</div>'
    return page("プロになってから、Mリーガーになるまで何年？", "今の39人の「プロ入り → ドラフト指名」。いちばん長いのは24年、プロになったその年に指名された人も", body, css,
                "プロになった年・ドラフトの年は Wikipedia の各選手の記事（2026-12-16 に確認）。ほかの団体から移った人は、最初にプロになった年。仲林圭はプロになった年が確かめられないので入れていない。")


# ---------------- 敷きつめ（2026-12-16 ユーザーの指定）: 同じ大きさの札を左から順に。組の頭に色の札（見出し）を置いて、組が変わっても続けて並べる ----------------
FLOW_CSS = """
.fl { display: grid; grid-template-columns: repeat(var(--cols), 1fr); gap: 0; margin-top: 8px; position: relative; }
.fl > * { position: relative; z-index: 1; min-width: 0; }
.fl > svg.blob { position: absolute; left: 0; top: 0; z-index: 0; overflow: visible; pointer-events: none; }
.fb { align-self: start; height: 30px; margin: 3px 3px 0; color: #fff; display: flex; align-items: center; justify-content: center; gap: 2px; white-space: nowrap; z-index: 2; }
.fb b { font: 900 16px Montserrat, 'Noto Sans JP'; } .fb small { font-size: 10.5px; font-weight: 800; } .fb i { font-style: normal; font-size: 11px; font-weight: 900; margin-left: 5px; background: rgba(255,255,255,.25); border-radius: 5px; padding: 0 5px 1px; }
.fb .s, .fm .s { display: none; } .fb.n .l, .fb.n i, .fm.n .l, .fm.n i { display: none; } .fb.n .s, .fm.n .s { display: inline; } .fb.n b { font-size: 14px; }
.fm { align-self: start; height: 19px; margin: 0 7px; border-radius: 6px; background: color-mix(in srgb, var(--c) 16%, #fff); color: var(--c); display: flex; align-items: center; justify-content: center; gap: 2px; white-space: nowrap; z-index: 2; }
.fm b { font: 900 12.5px Montserrat, 'Noto Sans JP'; } .fm small { font-size: 9.5px; font-weight: 800; } .fm i { font-style: normal; font-size: 9.5px; font-weight: 900; margin-left: 4px; }
.ft { align-self: end; margin: 0 4px 7px; background: #fff; border-radius: 9px; display: flex; flex-direction: column; align-items: center; padding: 4px 2px 3px; box-shadow: 0 1.5px 0 rgba(0,0,0,.08); }
.ft .f { width: 46px; height: 46px; --c: var(--c); } .ft .pill { font-size: 9.5px; padding: 0 4px 1px; margin-top: 3px; max-width: 100%; overflow: hidden; }
.ft em { font-style: normal; font: 900 11px Montserrat; color: var(--c); margin-top: 2px; white-space: nowrap; } .ft em small { font-family: 'Noto Sans JP'; font-size: 8.5px; }
.ft .sub { font-size: 8.5px; font-weight: 800; color: #5C6B68; margin-top: 1px; white-space: nowrap; }
.fx { padding: 10px 14px; font-size: 11.5px; font-weight: 700; color: #33403D; line-height: 1.55; display: flex; flex-direction: column; justify-content: center; }
.fx b { color: #177083; font-weight: 900; } .fx h3 { font-size: 12.5px; font-weight: 900; color: #177083; margin-bottom: 2px; display: block; }
"""
# 大きいグループ（上位）: マスをつなげた凸凹の形を太い色の枠で描き、帯はその形に合わせて切り抜く（角は枠に沿う）。
# 中のグループ（中位）: 枠は描かず、うすい名札（.fm）と、となりの中グループとの間の細い点線だけ。
BLOB_JS = r"""() => { for (const g of document.querySelectorAll('.fl')) {
  g.querySelectorAll('svg.blob').forEach(e => e.remove());
  const cs = getComputedStyle(g), cw = cs.gridTemplateColumns.split(' ').map(parseFloat), rh = cs.gridTemplateRows.split(' ').map(parseFloat);
  const X = [0], Y = [0]; cw.forEach(w => X.push(X.at(-1) + w)); rh.forEach(h => Y.push(Y.at(-1) + h));
  const grp = {}, sub = {}, tb = new Set();
  for (const e of g.querySelectorAll('[data-r]')) { const k = e.dataset.g; if (k === undefined) continue; const r = +e.dataset.r, c = +e.dataset.c, w = +(e.dataset.w || 1), h = +(e.dataset.h || 1);
    (grp[k] = grp[k] || { col: e.dataset.col, dash: e.dataset.dash, cells: new Set() });
    if (e.dataset.t) tb.add(r + ',' + c);
    for (let i = 0; i < h; i++) for (let j = 0; j < w; j++) { grp[k].cells.add((r + i) + ',' + (c + j)); if (e.dataset.s !== undefined) sub[(r + i) + ',' + (c + j)] = k + '.' + e.dataset.s; } }
  const ns = 'http://www.w3.org/2000/svg', svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('class', 'blob'); svg.setAttribute('width', X.at(-1)); svg.setAttribute('height', Y.at(-1));
  const defs = document.createElementNS(ns, 'defs'); svg.appendChild(defs);
  defs.innerHTML = '<pattern id="stp" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="12" fill="#fff" fill-opacity=".14"/></pattern>';
  const gr = g.getBoundingClientRect(), D = 3, R = 11; let ci = 0;
  for (const k in grp) { const S = grp[k].cells, has = (r, c) => S.has(r + ',' + c), E = new Map();
    const add = (a, b) => { const key = a.join(','); (E.get(key) || E.set(key, []).get(key)).push(b); };
    for (const s of S) { const [r, c] = s.split(',').map(Number);
      if (!has(r - 1, c)) add([c, r], [c + 1, r]); if (!has(r, c + 1)) add([c + 1, r], [c + 1, r + 1]);
      if (!has(r + 1, c)) add([c + 1, r + 1], [c, r + 1]); if (!has(r, c - 1)) add([c, r + 1], [c, r]); }
    let d = '';
    while (E.size) { const k0 = E.keys().next().value; let cur = k0.split(',').map(Number), pts = [cur], dir = null;
      for (let guard = 0; guard < 999; guard++) { const key = cur.join(','), outs = E.get(key); if (!outs) break;
        let pick = 0; if (outs.length > 1 && dir) { const rt = [-dir[1], dir[0]]; pick = Math.max(0, outs.findIndex(o => (o[0] - cur[0]) === rt[0] && (o[1] - cur[1]) === rt[1])); }
        const nx = outs.splice(pick, 1)[0]; if (!outs.length) E.delete(key);
        dir = [nx[0] - cur[0], nx[1] - cur[1]]; cur = nx; if (cur.join(',') === k0) break; pts.push(cur); }
      const n = pts.length, V = [];
      for (let i = 0; i < n; i++) { const a = pts[(i - 1 + n) % n], b = pts[i], c = pts[(i + 1) % n];
        const d1 = [Math.sign(b[0] - a[0]), Math.sign(b[1] - a[1])], d2 = [Math.sign(c[0] - b[0]), Math.sign(c[1] - b[1])];
        if (d1[0] === d2[0] && d1[1] === d2[1]) continue;
        const n1 = [-d1[1], d1[0]], n2 = [-d2[1], d2[0]];
        V.push([X[b[0]] + D * (n1[0] + n2[0]), Y[b[1]] + D * (n1[1] + n2[1])]); }
      const m = V.length;
      for (let i = 0; i < m; i++) { const a = V[(i - 1 + m) % m], b = V[i], c = V[(i + 1) % m];
        const la = Math.hypot(b[0] - a[0], b[1] - a[1]), lc = Math.hypot(c[0] - b[0], c[1] - b[1]), r = Math.min(R, la / 2, lc / 2);
        const p1 = [b[0] + (a[0] - b[0]) * r / la, b[1] + (a[1] - b[1]) * r / la], p2 = [b[0] + (c[0] - b[0]) * r / lc, b[1] + (c[1] - b[1]) * r / lc];
        d += (i ? 'L' : 'M') + p1.join(' ') + 'Q' + b.join(' ') + ' ' + p2.join(' '); }
      d += 'Z'; }
    const col = grp[k].col, mk = (t, at) => { const e = document.createElementNS(ns, t); for (const a in at) e.setAttribute(a, at[a]); return e; };
    if (grp[k].dash) { svg.appendChild(mk('path', { d, fill: '#F6FBF9', stroke: '#9DB9B2', 'stroke-dasharray': '7 5', 'stroke-width': 3 })); continue; }
    svg.appendChild(mk('path', { d, fill: col, 'fill-opacity': .16 }));
    const cid = 'cp' + (ci++), cp = mk('clipPath', { id: cid }); cp.appendChild(mk('path', { d })); defs.appendChild(cp);
    for (const e of g.querySelectorAll('.fb[data-bg="' + k + '"]')) { const q = e.getBoundingClientRect();     // 帯: 枠の形で切り抜く
      const x0 = q.left - gr.left - 6, y0 = 0, y1 = q.bottom - gr.top;
      const gg = mk('g', { 'clip-path': 'url(#' + cid + ')' });
      gg.appendChild(mk('rect', { x: x0, y: Math.min(y0, q.top - gr.top - 6), width: q.width + 12, height: y1 - Math.min(y0, q.top - gr.top - 6), fill: col }));
      gg.appendChild(mk('rect', { x: x0, y: Math.min(y0, q.top - gr.top - 6), width: q.width + 12, height: y1 - Math.min(y0, q.top - gr.top - 6), fill: 'url(#stp)' }));
      // 帯の上の端は、その段の上のマス目の線まで（上につながったマスがある段には帯を置かないので、はみ出さない）
      const top = Y[+e.dataset.br]; gg.firstChild.setAttribute('y', top); gg.lastChild.setAttribute('y', top);
      gg.firstChild.setAttribute('height', y1 - top); gg.lastChild.setAttribute('height', y1 - top);
      svg.appendChild(gg); }
    for (const s of S) { const [r, c] = s.split(',').map(Number), me = sub[s]; if (me === undefined) continue;     // 中グループの間の細い点線
      const rt = r + ',' + (c + 1), dn = (r + 1) + ',' + c;
      if (S.has(rt) && sub[rt] !== undefined && sub[rt] !== me) svg.appendChild(mk('line', { x1: X[c + 1], x2: X[c + 1], y1: Y[r] + (tb.has(s) ? 38 : 8), y2: Y[r + 1] - 8, stroke: col, 'stroke-width': 2, 'stroke-dasharray': '3 4', 'stroke-linecap': 'round', 'stroke-opacity': .7 }));
      if (S.has(dn) && sub[dn] !== undefined && sub[dn] !== me) svg.appendChild(mk('line', { x1: X[c] + 8, x2: X[c + 1] - 8, y1: Y[r + 1], y2: Y[r + 1], stroke: col, 'stroke-width': 2, 'stroke-dasharray': '3 4', 'stroke-linecap': 'round', 'stroke-opacity': .7 })); }
    svg.appendChild(mk('path', { d, fill: 'none', stroke: col, 'stroke-width': 3.2 })); }
  g.prepend(svg); } }"""
def flow(groups, cols=10, extra=None, block=(), minleft=3):
    """groups: [(色, 見出しのHTML, 中身)]。中身は札のHTMLの列、または [(中見出しのHTML, [札…]), …]（2段の分け方）。
    1つのグループはマスをつなげた凸凹の形（BLOB_JS）。行の残りが minleft マスより少なくて入りきらないときは次の行から（1人だけはみ出さない）。
    extra: 余った所の補足（HTML）。block: 先に埋まっているマス {(行, 列)}（地図など）"""
    occ = set(block); pos = [0]; out = []; holes = []
    def free(p):
        while (p // cols, p % cols) in occ: p += 1
        return p
    def left_in_row(p):
        r = p // cols; return sum(1 for c in range(p % cols, cols) if (r, c) not in occ)
    def newrow():
        p = free(pos[0])
        if p % cols: pos[0] = (p // cols + 1) * cols
    def nxt():
        pos[0] = free(pos[0]); r, c = divmod(pos[0], cols); pos[0] += 1; return r, c
    for gi, (col, head, items) in enumerate(groups):
        subs = items if items and isinstance(items[0], tuple) else [(None, items)]
        total = sum(len(t) for _, t in subs); p = free(pos[0]); lf = left_in_row(p)
        if p % cols and total > lf and (lf < minleft or (total - lf) % cols == 1 or total <= left_in_row((p // cols + 1) * cols)):      # 1行に入るなら分けない      # 次の行に1人だけ、や、前の行に少しだけ、を作らない
            r0 = p // cols; holes.append([(r0, c) for c in range(p % cols, cols) if (r0, c) not in occ]); newrow()
        cell = {}      # (r, c) → 中グループの番号（-1 は 空きマス）
        for si, (sh, tiles) in enumerate(subs):
            p = free(pos[0]); lf = left_in_row(p)
            nxt_cap = left_in_row((p // cols + 1) * cols)
            if sh is not None and si and p % cols and len(tiles) > lf and (lf < 2 or (lf < 3 and len(tiles) <= nxt_cap)):      # 中グループも1人だけはみ出さない（空きマスは上位の形にふくめる）
                while free(pos[0]) % cols: r, c = nxt(); cell[(r, c)] = (si - 1, None)
            for t in tiles: r, c = nxt(); cell[(r, c)] = (si, t)
        # 帯: 上位は、上にこのグループのマスがない段のかたまりごと。中位も同じ
        def runs(keys):
            rs = []
            for (r, c) in sorted(keys):
                if rs and rs[-1][-1] == (r, c - 1): rs[-1].append((r, c))
                else: rs.append([(r, c)])
            return rs
        topb = {}
        rs = [x for x in runs(cell) if not any((r - 1, c) in cell for r, c in x)]
        wide = max(range(len(rs)), key=lambda i: len(rs[i])) if rs else -1
        for i, run in enumerate(rs):
            (r0, c0), n = run[0], len(run)
            for rc in run: topb[rc] = True
            out.append(f'<div class="fb{" n" if n == 1 or (i != wide and n < 3) else ""}" data-bg="{gi}" data-br="{r0}" style="grid-row:{r0 + 1};grid-column:{c0 + 1} / span {n}">{head}</div>')
        midb = {}
        if subs[0][0] is not None:
            for si, (sh, tiles) in enumerate(subs):
                mine = [rc for rc, v in cell.items() if v[0] == si and v[1] is not None]
                rs2 = [x for x in runs(mine) if not any((r - 1, c) in mine for r, c in x)]
                for run in rs2:
                    (r0, c0), n = run[0], len(run)
                    for rc in run: midb[rc] = True
                    mt = 36 if (r0, c0) in topb else 6
                    out.append(f'<div class="fm{" n" if n == 1 else ""}" style="--c:{col};grid-row:{r0 + 1};grid-column:{c0 + 1} / span {n};margin-top:{mt}px">{sh}</div>')
        for (r, c), (si, t) in cell.items():
            attr = f'data-g="{gi}" data-col="{col}" data-r="{r}" data-c="{c}"' + (f' data-s="{si}"' if subs[0][0] is not None else "") + (' data-t="1"' if (r, c) in topb else "")
            mt = (36 if (r, c) in topb else 0) + (23 if (r, c) in midb else 0) + (0 if (r, c) in topb or (r, c) in midb else 7)
            if t is None: out.append(f'<div class="fe" {attr} style="grid-row:{r + 1};grid-column:{c + 1}"></div>'); continue
            out.append(t.replace('class="ft"', f'class="ft" {attr} style="--c:{col};grid-row:{r + 1};grid-column:{c + 1};margin-top:{mt + 4}px"', 1))
    if extra:
        hs = [h for h in holes if len(h) >= 4]
        if hs: (r, c), w = hs[0][0], len(hs[0])      # 空いたままのマスに補足を入れる
        else:
            newrow() if left_in_row(free(pos[0])) < 3 else None
            p = free(pos[0]); r, c = divmod(p, cols); w = left_in_row(p)
        out.append(f'<div class="fx" data-g="x" data-dash="1" data-r="{r}" data-c="{c}" data-w="{w}" style="grid-row:{r + 1};grid-column:{c + 1} / span {w}"><div>{extra}</div></div>')
    return out
def tile(n, em="", sub=""):
    return f'<div class="ft">{face(n, "bu bu3 f")}{npill(n)}{f"<em>{em}</em>" if em else ""}{f"<span class=sub>{sub}</span>" if sub else ""}</div>'


DECCOL = {1970: "#4261AA", 1980: "#E75620", 1990: "#177083"}      # 年代の色


# ---------------- 2 何歳でプロになった？ ----------------
def proage():
    items = []
    for p in P:
        b = by(p["name"])
        if p["pro_year"] and b: items.append((p["pro_year"] - b, p))
    items.sort(key=lambda x: (x[0], x[1]["pro_year"]))
    G = [("10代", 0, 19, "#4261AA"), ("20〜24歳", 20, 24, "#177083"), ("25〜29歳", 25, 29, "#16804A"), ("30代", 30, 39, "#E75620"), ("40代", 40, 49, "#C92F42")]
    groups = []
    for lab, a, b_, c in G:
        g = [x for x in items if a <= x[0] <= b_]
        groups.append((c, f'<b>{lab}</b><i>{len(g)}人</i>', [tile(p["name"], f'{age}<small>歳</small>', f'{p["pro_year"]}年') for age, p in g]))
    avg = sum(a for a, _ in items) / len(items)
    extra = (f'<h3>ひとことメモ</h3>39人の平均は<b>{avg:.1f}歳</b>。いちばん若いのは<b>18歳</b>（二階堂亜樹・勝又健志）、'
             f'いちばん上は<b>49歳</b>（鈴木大介。将棋のプロ棋士と二刀流）。萩原聖人は俳優で、47歳でプロになったその年にドラフト1位')
    body = f'<div class="fl" style="--cols:10">{"".join(flow(groups, 10, extra))}</div>'
    return page("何歳でプロになった？ Mリーガー39人", "いちばん若いのは18歳。40代でプロになって、Mリーガーになった人も", body, FLOW_CSS,
                "年齢は「プロになった年 − 生まれた年」で数えた（誕生日の前後で1歳ずれることがある）。プロになった年・生年月日は Wikipedia の各選手の記事（2026-12-16 に確認）。黒沢咲は生年月日を公表していない・仲林圭はプロになった年が確かめられないので入れていない。")


# ---------------- 3 出身地マップ ----------------
PREF_LL = {"北海道": (141.35, 43.06), "秋田県": (140.10, 39.72), "宮城県": (140.87, 38.27), "茨城県": (140.45, 36.34), "埼玉県": (139.65, 35.86), "千葉県": (140.12, 35.60),
           "東京都": (139.69, 35.69), "神奈川県": (139.64, 35.45), "新潟県": (139.02, 37.90), "富山県": (137.21, 36.70), "長野県": (138.18, 36.65), "愛知県": (136.91, 35.18),
           "福井県": (136.22, 36.07), "滋賀県": (135.87, 35.00), "大阪府": (135.52, 34.69), "兵庫県": (135.18, 34.69), "長崎県": (129.87, 32.75)}
REGIONS_ORDER = ["北海道", "秋田県", "宮城県", "茨城県", "埼玉県", "千葉県", "東京都", "神奈川県", "新潟県", "富山県", "長野県", "福井県", "愛知県", "滋賀県", "大阪府", "兵庫県", "長崎県"]
REGION = [("北海道・東北", "#4261AA", {"北海道", "秋田県", "宮城県"}), ("関東", "#E75620", {"茨城県", "埼玉県", "千葉県", "東京都", "神奈川県"}),
          ("中部", "#177083", {"新潟県", "富山県", "長野県", "福井県", "愛知県"}), ("近畿", "#16804A", {"滋賀県", "大阪府", "兵庫県"}), ("九州", "#7B4BA8", {"長崎県"})]
def hometown():
    G = defaultdict(list)
    for p in P: G[p["pref"]].append(p["name"])
    order = [k for k in REGIONS_ORDER if k in G]      # 北から順に
    svg = japan_svg([]).replace("</svg>", "".join(
        f'<circle cx="{jpos(*PREF_LL[k])[0]:.0f}" cy="{jpos(*PREF_LL[k])[1]:.0f}" r="{12 + 6 * len(G[k])}" fill="{next(c for _, c, ps in REGION if k in ps)}" fill-opacity=".85" stroke="#fff" stroke-width="5"/>'
        f'<text x="{jpos(*PREF_LL[k])[0]:.0f}" y="{jpos(*PREF_LL[k])[1] + 13:.0f}" text-anchor="middle" font-size="{30 + 3 * len(G[k])}" font-weight="900" fill="#fff" font-family="Montserrat">{len(G[k])}</text>'
        for k in G) + "</svg>")
    groups = []
    for reg, col, prefs in REGION:
        ks = [k for k in order if k in prefs]
        if not ks: continue
        subs = [(f'<b style="font-family:Noto Sans JP">{k}</b><i>{len(G[k])}人</i>', [tile(n) for n in G[k]]) for k in ks]
        groups.append((col, f'<b style="font-family:Noto Sans JP;font-size:14px">{reg}</b><i>{sum(len(G[k]) for k in ks)}人</i>', subs))
    COLS, MAPW, MAPH = 10, 4, 3      # 地図は 4×3 マス。置く場所は、全体がいちばん詰まる所を探す
    memo = '<h3>ひとことメモ</h3>関東が<b>22人</b>で半分以上。中国・四国の出身はまだ0人。九州は長崎県の瑞原明奈だけ'
    best = None
    for R in range(0, 6):
        for C in (0, COLS - MAPW):
            blk = {(r, c) for r in range(R, R + MAPH) for c in range(C, C + MAPW)}
            cells = flow(groups, COLS, memo, block=blk)
            rows = max(int(re.search(r"grid-row:(\d+)", x).group(1)) for x in cells if "grid-row:" in x)
            rows = max(rows, R + MAPH)
            if best is None or rows < best[0]: best = (rows, R, C, cells)
    _, R, C, cells = best
    body = (f'<div class="fl" style="--cols:{COLS}"><div class="mapbox" style="grid-column:{C + 1} / span {MAPW};grid-row:{R + 1} / span {MAPH}"><div class="mw">{svg}</div>'
            f'<p>いちばん多いのは<b>東京都の{len(G["東京都"])}人</b>。{len(G)}の都道府県から（北から順に並べた）。</p></div>{"".join(cells)}</div>')
    css = FLOW_CSS + """.mapbox { margin: 3px; background: #fff; border: 3px solid #177083; border-radius: 12px; padding: 4px; display: flex; flex-direction: column; } .mw { flex: 1; position: relative; min-height: 0; } .mw .map { position: absolute; inset: 0; width: 100%; height: 100%; }
.mapbox p { font-size: 11px; font-weight: 800; color: #33403D; padding: 3px 6px 1px; line-height: 1.45; } .mapbox p b { color: #E75620; }"""
    return page("Mリーガー40人の出身地マップ", "あなたの地元のMリーガーは？ 2026-27シーズンの40人", body, css,
                "出身地は Wikipedia の各選手の記事（2026-12-16 に確認）。中田花奈は大阪府生まれ・埼玉県出身。地図の形は Natural Earth（world-atlas・ISC）から作った。")


# ---------------- 4 つながり図 ----------------
# (人A, 人B, ひとこと, 種類) 公に語られたもの（Wikipedia の各選手の記事。2026-12-16 に確認）だけ
LINKS = [
    ("HIRO柴田", "勝又健志", "連盟の同期", "doki"), ("内川幸太郎", "佐々木寿人", "連盟の同期", "doki"),
    ("鈴木たろう", "堀慎吾", "19歳から同じ雀荘で働いた仲", "jan"), ("鈴木優", "茅森早香", "同じ雀荘で働いた", "jan"),
    ("仲林圭", "堀慎吾", "2005年ごろからの仲。愛称「じゃが」の名付け親は堀", "naka"), ("渡辺太", "仲林圭", "仲林の誘いでジム通い", "naka"),
    ("永井孝典", "竹内元太", "「永井軍団」の仲間", "naka"), ("佐々木寿人", "滝沢和典", "2人のYouTube「タキヒサ麻雀ラボ」", "naka"),
    ("萩原聖人", "瀬戸熊直樹", "連盟に入ったきっかけは瀬戸熊の声かけ", "kikke"), ("二階堂亜樹", "黒沢咲", "二階堂姉妹の父にプロ入りを勧められた", "kikke"),
    ("二階堂亜樹", "永井孝典", "監督としてドラフトで指名", "kikke"), ("逢川恵夢", "仲林圭", "新人王戦で仲林らを抑えて優勝", "kikke"),
    ("朝倉康心", "鈴木大介", "アマチュア時代に同じチームで優勝", "naka"), ("滝沢和典", "鈴木たろう", "たろういわく滝沢は「教科書」", "kikke"),
]
KIND = {"doki": ("同期", "#4261AA"), "jan": ("同じ雀荘", "#16804A"), "naka": ("仲間・コンビ", "#E75620"), "kikke": ("きっかけ・縁", "#7B4BA8")}
POS = {   # 図の中の置き場所（x, y）。線が重ならないように手で置く
    "HIRO柴田": (90, 70), "勝又健志": (290, 70),
    "内川幸太郎": (520, 70), "佐々木寿人": (690, 150), "滝沢和典": (560, 340), "鈴木たろう": (300, 300), "堀慎吾": (120, 420),
    "仲林圭": (300, 540), "渡辺太": (110, 640), "逢川恵夢": (520, 700),
    "鈴木優": (680, 430), "茅森早香": (680, 590),
    "永井孝典": (230, 790), "竹内元太": (90, 900), "二階堂亜樹": (430, 870), "黒沢咲": (690, 830),
    "萩原聖人": (90, 1000), "瀬戸熊直樹": (390, 1000), "朝倉康心": (400, 1120), "鈴木大介": (700, 1120),
}
def tsunagari():
    W, H = 766, 1185
    lines = ""; labels = ""
    for a, b, t, k in LINKS:
        (x1, y1), (x2, y2) = POS[a], POS[b]; c = KIND[k][1]
        lines += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="5" stroke-linecap="round"/>'
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        labels += f'<div class="lk" style="left:{mx}px;top:{my}px;--c:{c}">{t}</div>'
    nodes = "".join(f'<div class="nd" style="left:{x}px;top:{y}px;--c:{tc(BY[n]["team"])}">{face(n, "bu bu3 f")}{npill(n)}</div>' for n, (x, y) in POS.items())
    leg = "".join(f'<span><i style="background:{c}"></i>{l}</span>' for l, c in KIND.values())
    css = f"""
.leg {{ display: flex; gap: 14px; font-size: 12px; font-weight: 800; margin: 8px 4px 0; }} .leg span {{ display: inline-flex; align-items: center; gap: 5px; }} .leg i {{ width: 22px; height: 6px; border-radius: 3px; }}
.net {{ position: relative; width: {W}px; height: {H}px; margin-top: 6px; background: #fff; border: 3px solid #177083; border-radius: 12px; overflow: hidden;
  background-image: radial-gradient(#DCEBE7 1.2px, transparent 1.3px); background-size: 18px 18px; }}
.net svg {{ position: absolute; inset: 0; }}
.nd {{ position: absolute; transform: translate(-50%, -50%); display: flex; flex-direction: column; align-items: center; }}
.nd .f {{ width: 64px; height: 64px; border-width: 3px; }} .nd .pill {{ font-size: 11.5px; margin-top: -6px; position: relative; }}
.lk {{ position: absolute; transform: translate(-50%, -50%); max-width: 150px; text-align: center; font-size: 10.5px; font-weight: 900; line-height: 1.3; color: #fff; background: var(--c); border: 2.5px solid #fff; border-radius: 8px; padding: 3px 7px 4px; box-shadow: 0 1px 3px rgba(0,0,0,.15); }}
"""
    body = f'<div class="leg">{leg}</div><div class="net"><svg width="{W}" height="{H}">{lines}</svg>{nodes}{labels}</div>'
    return page("Mリーガー同士の、意外なつながり", "同期・同じ雀荘で働いた仲・プロになったきっかけ…チームをこえた縁", body, css,
                "本人や記事で公に語られたものだけ（Wikipedia の各選手の記事。2026-12-16 に確認）。ほかにもつながりはたくさんある。")


# ---------------- 6 同い年 ----------------
def onaidoshi():
    G = defaultdict(list)
    for p in P:
        b = by(p["name"])
        if b: G[b].append(p["name"])
    groups = []
    for dec in sorted({y // 10 * 10 for y in G}):
        ys = [y for y in sorted(G) if y // 10 * 10 == dec]
        subs = [(f'<b>{y}</b><small class="l">年生まれ</small><small class="s">年</small><i>{len(G[y])}人</i>',
                 [tile(n, f'{int(MT.BIRTH[n][5:7])}/{int(MT.BIRTH[n][8:10])}') for n in sorted(G[y], key=lambda n: MT.BIRTH[n])]) for y in ys]
        groups.append((DECCOL[dec], f'<b>{dec}</b><small class="l">年代生まれ</small><small class="s">年代</small><i>{sum(len(G[y]) for y in ys)}人</i>', subs))
    most = max(G, key=lambda y: len(G[y]))
    extra = f'<h3>ひとことメモ</h3>いちばん多いのは<b>{most}年生まれの{len(G[most])}人</b>。いちばん上は1970年生まれの瀬戸熊直樹、いちばん下は1996年生まれの阿久津翔太で、<b>26歳差</b>'
    body = f'<div class="fl" style="--cols:10">{"".join(flow(groups, 10, extra))}</div>'
    return page("同い年のMリーガーは誰？", f"生まれた年ごとに、誕生日つき。いちばん多いのは{most}年生まれの{len(G[most])}人", body, FLOW_CSS,
                "生年月日は Wikipedia の各選手の記事（2026-11-22 に確認）。黒沢咲は生年月日を公表していないので入れていない。学年ではなく、生まれた年（1〜12月）で分けた。")


# ---------------- 7 ドラフトの歴史 ----------------
def draft():
    G = defaultdict(list)
    for p in P: G[p["draft_year"]].append(p)
    groups = []
    for y in sorted(G):
        ps = sorted(G[y], key=lambda p: (MT.INFO[p["draft_team"]][2] if p["draft_team"] in MT.INFO else "", p["draft_pick"]))
        tl = [f'<div class="ft">{face(p["name"], "bu bu3 f")}{npill(p["name"])}<span class="pill tm" style="--c:{tc(p["draft_team"])};--f:{fg(p["draft_team"])}">{SHORT[p["draft_team"]]}</span><span class="sub">{p["draft_pick"]}</span></div>' for p in ps]
        groups.append(("#E75620" if y == 2018 else "#177083", f'<b>{y}</b><small class="l">年のドラフト</small><small class="s">年</small><i>{len(ps)}人</i>', tl))
    extra = ('<h3>ひとことメモ</h3>2018年の最初のドラフトから、<b>15人</b>が今もMリーガー。'
             'チームを移った人（内川幸太郎・滝沢和典・東城りお）は、最初に指名したチームで書いた')
    body = f'<div class="fl" style="--cols:8">{"".join(flow(groups, 8, extra))}</div>'
    css = FLOW_CSS + ".ft .pill.tm { font-size: 8.5px; margin-top: 2px; } .ft { min-height: 112px; } .fh { min-height: 112px; } .ft .sub { font-size: 8px; }"
    n18 = len(G[2018])
    return page("今のMリーガー、いつ指名された？", f"ドラフトの歴史。2018年の最初のドラフトで指名された人のうち{n18}人が、今もMリーガー", body, css,
                "ドラフトの年・順位・指名したチームは Wikipedia の各選手の記事（2026-12-16 に確認）。順位の書き方は年によってちがう（〇巡目・全体〇番目）。チームを移った人は、最初に指名したチーム。")


# ---------------- 9 YouTube ----------------
def man(v): return f"{v / 10000:.1f}万"      # 細かい数は変わるので、小数1けたの万で（0.8万など。2026-12-16 ユーザーの指定）
def subs(s):
    s = s.replace(",", "")
    return int(float(s[:-1]) * 10000) if s.endswith("万") else int(s)
FIXNAME = {"冥府ちゃん白鳥翔)": "冥府ちゃん（白鳥翔）"}      # ページの題の括弧が欠けていた
def youtube():
    ch = {}
    for p in P:
        for c in p["youtube"]:
            if c["name"] in ch: ch[c["name"]]["who"].append(p["name"]); continue
            ch[c["name"]] = dict(c, who=[p["name"]])
    rows = sorted(ch.values(), key=lambda c: -subs(c["subs"]))
    mx = subs(rows[0]["subs"]); body = ""; small = ""
    for k, c in enumerate(rows):
        n = c["who"][0]; v = subs(c["subs"]); col = tc(BY[n]["team"]); c["name"] = FIXNAME.get(c["name"], c["name"])
        who = "".join(face(w, "bu bu3 f") for w in c["who"])
        tag = '<u>2人のチャンネル</u>' if c.get("joint") else ""
        val = man(v).replace("万", "<small>万</small>")
        if k < 10:
            body += (f'<div class="yr{" t3" if k < 3 else ""}" style="--c:{col}"><span class="rk num">{k + 1}</span><span class="fs">{who}</span>'
                     f'<div class="mid"><div class="tt">{"".join(npill(w) for w in c["who"])}{tag}</div><b class="cn">{c["name"]}</b>'
                     f'<span class="bar"><i style="width:{max(2, v / mx * 100):.1f}%"></i></span></div><b class="v num">{val}<small>人</small></b></div>')
        else:
            small += (f'<div class="ys tile" style="--c:{col}"><span class="rk num">{k + 1}</span><span class="fs">{who}</span><div class="mid">{"".join(npill(w) for w in c["who"])}'
                      f'<b class="cn">{c["name"]}</b></div><b class="v num">{val}</b></div>')
    css = """
.list { background: #fff; border: 3px solid #C92F42; border-radius: 12px; padding: 4px 8px; margin-top: 8px; }
.yr { display: flex; align-items: center; gap: 7px; padding: 4px 2px; border-bottom: 1px solid #F1E9EA; } .yr:last-child { border: 0; }
.yr.t3 { background: repeating-linear-gradient(135deg, #FFF4D6 0 8px, #FFFBEF 8px 16px); border-radius: 8px; }
.rk { width: 26px; text-align: center; font-size: 17px; color: #8A9A97; flex: none; } .t3 .rk { color: #D4A017; font-size: 21px; }
.fs { display: flex; flex: none; } .fs .f { width: 38px; height: 38px; --c: var(--c); } .fs .f + .f { margin-left: -8px; }
.mid { flex: 1; min-width: 0; } .tt { display: flex; gap: 4px; align-items: center; } .tt .pill { font-size: 10px; padding: 0 5px 1px; }
.tt u { text-decoration: none; font-size: 9px; font-weight: 900; color: #7B4BA8; border: 1.5px solid #7B4BA8; border-radius: 5px; padding: 0 4px 1px; }
.cn { display: block; font-size: 11px; font-weight: 800; color: #33403D; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-top: 1px; }
.bar { display: block; height: 7px; background: #F3ECEC; border-radius: 4px; margin-top: 2px; } .bar i { display: block; height: 100%; border-radius: 4px; background: #C92F42; }
.v { width: 96px; text-align: right; font-size: 20px; color: #1F2A28; flex: none; } .v small { font-size: 11px; font-family: 'Noto Sans JP'; }
"""
    css += """
.rest { display: grid; grid-template-columns: repeat(3, 1fr); gap: 5px; margin-top: 7px; }
.ys { display: flex; align-items: center; gap: 4px; padding: 4px 5px; border: 2px solid #F1E0E2; } .ys .rk { width: 20px; font-size: 13px; } .ys .fs .f { width: 30px; height: 30px; }
.ys .mid .pill { font-size: 9px; padding: 0 3px 1px; } .ys .cn { font-size: 8.5px; } .ys .v { width: auto; font-size: 14px; } .ys .v small { font-size: 9px; }
"""
    return page("Mリーガーの YouTube 登録者数ランキング", "麻雀の解説・配信・日常…チャンネルを持つMリーガー", f'<div class="list">{body}</div><div class="rest">{small}</div>', css,
                f"{CHECKED}に各チャンネルのページで確かめた登録者数を、0.1万人の位まで（数は日々変わる）。本人のチャンネル・本人が出ている2人のチャンネル。チャンネルは Wikipedia の各選手の記事に載っているもの。")


SHEETS = {"road": road, "proage": proage, "hometown": hometown, "tsunagari": tsunagari, "onaidoshi": onaidoshi, "draft": draft, "youtube": youtube}


def render(keys):
    from playwright.sync_api import sync_playwright
    from catchy import CENTER_JS, OVERLAP_JS
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for k in keys:
            hp = os.path.join(OUT, f"_{k}.html"); io.open(hp, "w", encoding="utf-8").write(SHEETS[k]())
            pg = b.new_page(viewport={"width": 794, "height": 1200}, device_scale_factor=2)
            pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(400); pg.evaluate(BLOB_JS)
            h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
            over = pg.evaluate("[...document.querySelectorAll('.pill, b, .lk, .cn')].filter(e => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow !== 'visible').map(e => e.textContent.slice(0, 14))")
            print(k, "高さ", h, "ずれ", pg.evaluate(CENTER_JS)[:5], "重なり", pg.evaluate(OVERLAP_JS), "はみ出し", over[:6])
            pg.set_viewport_size({"width": 794, "height": h})
            pg.screenshot(path=os.path.join(OUT, f"mleague-{k}.png"), clip={"x": 0, "y": 0, "width": 794, "height": h}); pg.close()
            os.remove(hp)
        b.close()


if __name__ == "__main__":
    render([a for a in sys.argv[1:] if a in SHEETS] or list(SHEETS))

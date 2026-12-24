# -*- coding: utf-8 -*-
"""動画のテンポ（2026-12-24 ユーザーの指定「すべての動画において、テンポよく説明やシーンが進むように」）。**すべての動画の clip が使う**。
めやす（声の速さは 1.42 のまま。早口にするのではなく、**声のない間をなくす**）:
  - 場面が変わってから声が出るまで LEAD 0.10秒・声が終わってから次の場面まで TAIL 0.16秒・声と声の間 GAP 0.06秒
  - 動きを見せる場面だけ、声のない間を ACT 0.70秒まで（どの場面かを action に書く）。締めは END 0.75秒
  - 1つの場面（同じ絵）は 4.0秒まで。声が長い時は、途中でカメラか絵を変える
使い方: 場面の長さは scene(声の長さの並び, 動きを見せる秒) で決める → 最後に tempo_check(K, SAYS, action) で、間のびしている所を出し、「なし」になるまで詰める。
もう描いた3Dのコマの速さを変える時は Warp（場面ごとに、前の長さ → 新しい長さ。1.6倍まで）。**コマを飛ばして速くしない**: 速さを変えたら、1コマごとの秒（clip の --need）を描き直す（koma.py。飛ばすと、何コマかに1回カクッとなる）
"""
LEAD, TAIL, GAP, ACT, END, LONG = .10, .16, .06, .70, .75, 4.0
def scene(durs, extra=0.0, gaps=None): return LEAD + sum(durs) + (sum(gaps) if gaps else GAP * (len(durs) - 1)) + max(TAIL, extra)
class Warp:
    """[(前の始まり, 前の終わり, 新しい長さ), …]（すき間なく並ぶ）。new(前の秒)・old(新しい秒)。最後の場面のあとは、そのままの速さ。free＝3Dで描かない場面の番号（アプリの画面など。速さの上限を見ない）"""
    def __init__(s, L, free=()):
        s.R = []; t = 0.0
        for a, b, d in L: s.R.append((a, b, t, t + d)); t += d
        s.end = t; f = [(b - a) / (d1 - d0) for q, (a, b, d0, d1) in enumerate(s.R) if q not in free]; print("速さ（3Dのコマ）:", " ".join(f"{x:.2f}" for x in f)); assert max(f) < 1.62, "速くしすぎ（動きがせわしない）"
    def _m(s, t, i, j):
        for r in s.R:
            if t < r[i + 1]: return r[j] + (t - r[i]) / (r[i + 1] - r[i]) * (r[j + 1] - r[j])
        r = s.R[-1]; return r[j + 1] + t - r[i + 1]
    def new(s, t): return s._m(t, 0, 2)
    def old(s, t): return s._m(t, 2, 0)
def tempo_check(K, SAYS, action=(), end="ap_end"):
    """K＝{場面: [始まり, 終わり]}・SAYS＝[(始まり, 長さ, 字, 場面, …)…]。声のない間・長い場面を出す。返すのは、直す所の一覧"""
    bad = []; S = sorted((s[0], s[0] + s[1], s[3]) for s in SAYS); T = max(b for _, b in K.values())
    for (a0, a1, k0), (b0, _, k1) in zip(S, S[1:] + [(T, T, end)]):
        lim = ACT if k0 in action or k1 in action else END if k0 == end else .55 if k0 == k1 == end else .36
        if b0 - a1 > lim + .02: bad.append(f"間 {k0}→{k1} {b0 - a1:.2f}秒")
    for k, (a, b) in K.items():
        if b - a > LONG and k != end and k not in action: bad.append(f"長い {k} {b - a:.1f}秒")
    talk = sum(b - a for a, b, _ in S); print(f"テンポ: 全体 {T:.1f}秒・声のある時間 {talk / T * 100:.0f}%・場面の平均 {T / len(K):.1f}秒", "／ 間のび: " + "・".join(bad) if bad else "／ 間のびなし"); return bad

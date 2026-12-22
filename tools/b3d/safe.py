# -*- coding: utf-8 -*-
"""縦の動画（1080×1920）で、どこに出しても切れない・隠れない範囲（2026-12-22 ユーザーの指定。**すべての動画に共通**）。
  左右 120: 縦長のスマホ（19.5:9）で高さいっぱいに出ると、左右が約97ずつ切れる
  上 250:   YouTube ショート・リールの題名と戻るボタン／Instagram の一覧の 3:4 の切り取り（上下240ずつ）
  下 1500:  投稿文・アカウント名・再生バー（約420）
  右下:     いいね・コメントのボタン（x>930 かつ y>1000）
字・表・ふきだしは SAFE の中に置く。映像は、主役を画面の幅の 10〜90% に入れ、少し広めに撮る（WIDE をレンズに掛ける）。
使い方: check = Guard(); check(名前, 左, 上, 右, 下) を字を描くたびに呼び、最後に check.report()
"""
SAFE = (120, 250, 960, 1500); BTN = (930, 1000); WIDE = .90
class Guard:
    def __init__(s): s.bad = {}
    def __call__(s, name, x0, y0, x1, y1):
        o = max(SAFE[0] - x0, SAFE[1] - y0, x1 - SAFE[2], y1 - SAFE[3], (x1 - BTN[0]) if y1 > BTN[1] else 0)
        if o > 3 and o > s.bad.get(name, 0): s.bad[name] = round(o)
    def report(s):
        print("文字の位置: 全部が安全な範囲の中" if not s.bad else "はみ出し: " + "・".join(f"{k}（{v}px）" for k, v in sorted(s.bad.items(), key=lambda q: -q[1]))); return not s.bad

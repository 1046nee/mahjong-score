# -*- coding: utf-8 -*-
"""縦の動画（1080×1920）で、どこに出しても切れない・隠れない範囲（2026-12-22 ユーザーの指定。**すべての動画に共通**）。
  左右 120: 縦長のスマホ（19.5:9）で高さいっぱいに出ると、左右が約97ずつ切れる
  上 250:   YouTube ショート・リールの題名と戻るボタン／Instagram の一覧の 3:4 の切り取り（上下240ずつ）
  下 1500:  投稿文・アカウント名・再生バー（約420）
  右下:     いいね・コメントのボタン（x>930 かつ y>1000）
字・表・ふきだし・**スマホの絵**は SAFE の中に置く。映像は、主役を画面の幅の 10〜90% に入れ、少し広めに撮る（WIDE をレンズに掛ける。2026-12-22 ユーザーの指定で .90 → .84 に引いた）。
使い方: check = Guard(); check(名前, 左, 上, 右, 下) を字を描くたびに呼び、最後に check.report()
"""
SAFE = (120, 250, 960, 1500); BTN = (930, 1000); WIDE = .84
# スマホの絵: 上の題字（y 262〜390）の下から、安全な範囲の下端までに、まるごと入れる（はみ出させない・字や投稿文と重ねない）。小さくても読めるように、アプリの画面は幅340で撮る
PHONE_W, PHONE_CY = 528, 954; VW, VH = 340, 691
def heads_check(files, name=""):
    """3Dのコマの横の .json（顔の中心 0〜1）を見て、人の顔が安全な範囲に入っているか。場面の終わり（1枚）ごとに呼ぶ。返すのは、はみ出した人"""
    import json
    bad = {}
    for f in files:
        for k, p in json.load(open(f)).items():
            x, y = p[0] * 1080, p[1] * 1920
            if -.2 < p[0] < 1.2 and -.2 < p[1] < 1.2 and not (SAFE[0] + 20 <= x <= SAFE[2] - 20 and SAFE[1] + 40 <= y <= SAFE[3]): bad[k] = (round(x), round(y))
    if bad: print("顔が余白にかかる:", name, bad)
    return bad
def dark_check(fr):
    """3Dのコマ {番号: ファイル} に、真っ黒な絵がないか（カメラが壁や人の頭の中に入ると黒くなる）。返すのは、その番号"""
    import numpy as np
    from PIL import Image
    bad = [k for k, f in sorted(fr.items()) if np.asarray(Image.open(f).convert("L").resize((36, 64))).mean() < 14]
    print("真っ黒なコマ:", bad if bad else "なし"); return bad
class Guard:
    def __init__(s): s.bad = {}
    def __call__(s, name, x0, y0, x1, y1):
        o = max(SAFE[0] - x0, SAFE[1] - y0, x1 - SAFE[2], y1 - SAFE[3], (x1 - BTN[0]) if y1 > BTN[1] else 0)
        if o > 3 and o > s.bad.get(name, 0): s.bad[name] = round(o)
    def report(s):
        print("文字の位置: 全部が安全な範囲の中" if not s.bad else "はみ出し: " + "・".join(f"{k}（{v}px）" for k, v in sorted(s.bad.items(), key=lambda q: -q[1]))); return not s.bad

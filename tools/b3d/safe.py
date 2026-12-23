# -*- coding: utf-8 -*-
"""縦の動画（1080×1920）で、どこに出しても切れない・隠れない範囲（2026-12-22・12-23 ユーザーの指定。**すべての動画に共通**。ふちに別の絵を足して逃げる直し方はしない）。
**CROP＝切れても残る所**（人の頭・手・肩と、場面の中の字・表は、途中で切らずにこの中へ。3Dは framefit.py が画角を決める）
  左右 108: 縦長のスマホ（20:9）で高さいっぱいに広がると、左右が108ずつ切れる（19.5:9 なら97）
  上下 285: Instagram のフィードで 4:5 に切られると上下285ずつ・一覧（3:4）で240ずつ切れる
**SAFE＝さらに、アプリの字やボタンが重ならない所**（題名・字幕・ふきだし・スマホの絵はここへ）
  上 290:   題名と戻るボタン（Meta の案内で上14%＝269）と、上の4:5の切り取り
  下 1500:  投稿文・アカウント名・再生バー（約420）
  右下:     いいね・コメントのボタン（x>930 かつ y>1000）
字・表・ふきだし・**スマホの絵**は SAFE の中に置く。映像は、主役を画面の幅の 10〜90% に入れ、少し広めに撮る（WIDE をレンズに掛ける。2026-12-22 ユーザーの指定で .90 → .84 に引いた）。
使い方: check = Guard(); check(名前, 左, 上, 右, 下) を字を描くたびに呼び、最後に check.report()
"""
CROP = (108, 285, 972, 1635); SAFE = (120, 290, 960, 1500); BTN = (930, 1000); WIDE = .84
# アプリの紹介の画面: 上に題字2行、下にスマホを1台。**2行の間は約22px・字とスマホの間は約40pxあける**（2026-12-24 ユーザーの指定。前は6pxと4pxで、くっついて読みにくかった。行の間より、スマホとの間を広くして、2行が1組に見えるように）
# HEAD_BIG・HEAD_SMALL＝大きい字（72px）・小さい字（36px）の真ん中の高さ・HEAD_ONE＝1行だけの時。スマホは、その下から安全な範囲の下端までに、まるごと入れる。小さくても読めるように、アプリの画面は幅340で撮る
HEAD_BIG, HEAD_SMALL, HEAD_ONE = 326, 400, 360
PHONE_W, PHONE_CY = 506, 977; VW, VH = 340, 691
def heads_check(files, name=""):
    """3Dのコマの横の .json（顔の中心 0〜1）を見て、人の顔が安全な範囲に入っているか。場面の終わり（1枚）ごとに呼ぶ。返すのは、はみ出した人"""
    import json
    bad = {}
    for f in files:
        for k, p in json.load(open(f)).items():
            if k[0] == "_": continue
            x, y = p[0] * 1080, p[1] * 1920
            if -.2 < p[0] < 1.2 and -.2 < p[1] < 1.2 and not (SAFE[0] + 20 <= x <= SAFE[2] - 20 and SAFE[1] + 40 <= y <= SAFE[3]): bad[k] = (round(x), round(y))
    if bad: print("顔が余白にかかる:", name, bad)
    return bad
def cut_check(files):
    """framefit.py が各コマの .json に残した _cut（端を切られた時に、頭や字が途中で切れる物）を集めて、名前ごとに何コマあるかを出す。返すのは、その表"""
    import json
    n = {}
    for f in files:
        j = f[:-4] + ".json"
        try: c = json.load(open(j)).get("_cut") or {}
        except Exception: continue
        for k, v in c.items(): n.setdefault(k, []).append(v)
    print("端で切れる人・字:", "・".join(f"{k} {len(v)}コマ（最大{round(max(v) * 100)}%）" for k, v in sorted(n.items(), key=lambda q: -len(q[1]))) or "なし", f"（{len(files)}コマ中）"); return n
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

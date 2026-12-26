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
**行の間**（2026-12-24 ユーザーの指定。すべての動画に共通）: 縦に重ねる字・板・絵の間は、最低 ROW_MIN。くっついて見える所を Guard が毎コマ探して、report() で出す
使い方: check = Guard(); check(名前, 左, 上, 右, 下) を字を描くたびに呼び、最後に check.report()
"""
CROP = (108, 285, 972, 1635); SAFE = (120, 290, 960, 1500); BTN = (930, 1000); WIDE = .84
# アプリの紹介の画面: 上に題字2行、下にスマホを1台。**2行の間は約22px・字とスマホの間は約40pxあける**（2026-12-24 ユーザーの指定。前は6pxと4pxで、くっついて読みにくかった。行の間より、スマホとの間を広くして、2行が1組に見えるように）
# HEAD_BIG・HEAD_SMALL＝大きい字（72px）・小さい字（36px）の真ん中の高さ・HEAD_ONE＝1行だけの時。スマホは、その下から安全な範囲の下端までに、まるごと入れる。小さくても読めるように、アプリの画面は幅340で撮る
HEAD_BIG, HEAD_SMALL, HEAD_ONE = 326, 400, 360
PHONE_W, PHONE_CY = 506, 977; VW, VH = 340, 691
# アプリの画面を撮る時に、どのページにも入れる: 数字の欄の上下の矢印（パソコンのブラウザだけに出る）を消して、スマホと同じ見た目にする。context.add_init_script(SHOT_JS)
SHOT_JS = "document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = 'input::-webkit-inner-spin-button, input::-webkit-outer-spin-button { -webkit-appearance: none !important; margin: 0 !important; }'; document.head.appendChild(s); });"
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
CUT_SEC = .5      # 端で切れてよい長さ（秒）。歩いて入ってくる・カメラが引く途中の、一瞬だけ
def cut_check(files, fps=30):
    """framefit.py が各コマの .json に残した _cut（端を切られた時に、頭や字が途中で切れる物）を集めて、**何秒続けて切れているか**を出す。CUT_SEC より長いものが「直す」。返すのは、直す物の {名前: 秒}"""
    import json, os
    from koma import num
    F = sorted((num(f, fps), f) for f in files if os.path.basename(f)[1:-4].isdigit()); run, best = {}, {}; step = max(1, min([b - a for (a, _), (b, _) in zip(F, F[1:]) if b > a] or [1]))
    for n, f in F:
        try: c = json.load(open(f[:-4] + ".json")).get("_cut") or {}
        except Exception: c = {}
        for k in c: a, b = run.get(k, (n, n - step)); run[k] = (a if n - b <= step + 1.01 else n, n); best[k] = max(best.get(k, 0), (run[k][1] - run[k][0] + step) / fps)
    bad = {k: round(v, 1) for k, v in best.items() if v >= CUT_SEC}; q = "・".join(f"{k} {v}秒" for k, v in sorted(bad.items(), key=lambda q: -q[1])); r = "・".join(f"{k} {v:.1f}" for k, v in sorted(best.items(), key=lambda q: -q[1]) if k not in bad)
    print("端で切れる人・字:", (q + " ← 直す" if q else "なし") + (f"（{CUT_SEC}秒より短い: {r}）" if r else ""), f"（{len(F)}コマ中）"); return bad
def dark_check(fr):
    """3Dのコマ {番号: ファイル} に、真っ黒な絵がないか（カメラが壁や人の頭の中に入ると黒くなる）。返すのは、その番号"""
    import numpy as np
    from PIL import Image
    bad = [k for k, f in sorted(fr.items()) if np.asarray(Image.open(f).convert("L").resize((36, 64))).mean() < 14]
    print("真っ黒なコマ:", bad if bad else "なし"); return bad
ROW_MIN = 20
class Guard:
    def __init__(s): s.bad = {}; s.tight = {}; s.over = {}; s._im = None; s._b = []
    def watch(s, ctext, plate, tw):
        """字と板を描く関数に、行の間の見張りを付けて返す（どのクリップも、読みこんだあとに1回）"""
        def c(im, x, y, t, z, col, w=900, *a, **k):
            if (len(col) < 4 or col[3] > 200) and z >= 26: q = tw(t, z, w) / 2; s._add(im, "字", t, x - q, y - z * .44, x + q, y + z * .42)
            return ctext(im, x, y, t, z, col, w, *a, **k)
        def p(im, x, y, w, h, col, a=255, r=16):
            if a > 200 and w >= 130 and h >= 44: s._add(im, "板", "", x - w / 2, y - h / 2, x + w / 2, y + h / 2)
            return plate(im, x, y, w, h, col, a, r)
        return c, p
    def _add(s, im, *b):
        if im is not s._im: s._flush(); s._im = im
        s._b.append(b)
    def _flush(s):
        B, s._b = s._b, []; P = [list(b) for b in B if b[0] == "板"]; L = []
        for b in B:      # 板の上の字は、板と1つの物として数える
            if b[0] != "字": continue
            q = next((p for p in reversed(P) if p[2] - 6 <= (b[2] + b[4]) / 2 <= p[4] + 6 and p[3] - 6 <= (b[3] + b[5]) / 2 <= p[5] + 6), None)
            if q is None: L.append(b)
            elif not q[1]: q[1] = b[1]
        L += [tuple(p) for p in P]
        for i, a in enumerate(L):
            for b in L[i + 1:]:
                u, d = (a, b) if a[3] + a[5] < b[3] + b[5] else (b, a); o = min(u[4], d[4]) - max(u[2], d[2]); g = d[3] - u[5]
                if o > 12 and min(a[5], b[5]) - max(a[3], b[3]) > 12 and a[1] != b[1] and a[1] and b[1] and max(len(a[1]), len(b[1])) > 1: s.over[f"「{a[1]}」と「{b[1]}」"] = 1      # 片方が、もう片方の裏にかくれている
                if o > .35 * min(u[4] - u[2], d[4] - d[2]) and -30 < g < ROW_MIN and u[1] != d[1] and max(len(u[1]), len(d[1])) > 1: k = f"「{u[1]}」と「{d[1]}」"; s.tight[k] = min(round(g), s.tight.get(k, 99))
    def __call__(s, name, x0, y0, x1, y1):
        o = max(SAFE[0] - x0, SAFE[1] - y0, x1 - SAFE[2], y1 - SAFE[3], (x1 - BTN[0]) if y1 > BTN[1] else 0)
        if o > 3 and o > s.bad.get(name, 0): s.bad[name] = round(o)
    def report(s):
        s._flush(); s._im = None; print("字と字が重なる: " + ("・".join(s.over) + " ← 直す" if s.over else "なし")); print(f"行の間: 全部 {ROW_MIN}px 以上" if not s.tight else "行の間が詰まっている: " + "・".join(f"{k}（{v}px）" for k, v in sorted(s.tight.items(), key=lambda q: q[1])))
        print("文字の位置: 全部が安全な範囲の中" if not s.bad else "はみ出し: " + "・".join(f"{k}（{v}px）" for k, v in sorted(s.bad.items(), key=lambda q: -q[1]))); return not s.bad

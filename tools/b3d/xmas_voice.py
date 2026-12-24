# -*- coding: utf-8 -*-
"""クリスマスの動画の台本・声・時刻（docs/video-ideas.md「19」）。xmas3d.py（3D）と xmas_clip.py（字と音）の両方が、ここの timeline.json を読む
  python3.13 tools/b3d/xmas_voice.py <出力フォルダ>   （VOICEVOX を 127.0.0.1:50021 で動かしておく）"""
import io, json, os, sys, wave
# (場面, [言葉…], 言い終わってからの間, 言い始めるまで, 小さい添え書き)
SC = [("sora", ["クリスマスの、過ごし方。"], 1.10, .55, ""),
      ("ie", ["ツリーに、リースに、", "イルミネーション。"], .30, .10, ""),
      ("tobira", ["家では、みんなで、"], .45, .30, ""),
      ("heya1", ["ケーキを、囲みます。"], .35, .10, ""),
      ("hako", ["プレゼントを、開けると、", "麻雀牌。"], .75, .10, ""),
      ("wabi", ["そうだ。", "うちには、これしかない。"], .80, .45, ""),
      ("kyuso", ["だったら、牌で、クリスマス。", "九索は、並べるだけで、いい。"], .35, .15, ""),
      ("ki", ["赤い牌で、ツリー。"], .55, .10, "一・五・七・九索と中（紅孔雀＝ローカル役満の牌）"),
      ("lease", ["緑の牌で、リース。"], .55, .10, "二・三・四・六・八索と發（緑一色の牌）"),
      ("illumi", ["筒子をつないで、", "イルミネーション。"], .35, .10, ""),
      ("kurosu", ["九索を敷きつめて、", "テーブルクロス。"], .35, .10, ""),
      ("cake", ["牌を重ねて、", "中は、イチゴ。"], .65, .15, ""),
      ("shichi", ["一索は、皿に乗せるだけ。"], .45, .10, ""),
      ("kansei", ["麻雀クリスマス、", "完成。"], .70, .10, ""),
      ("narabu", ["友達を呼んだら、"], .30, .10, ""),
      ("minna", ["あとは、いつもの麻雀。"], .60, .10, ""),
      ("shiro", ["雀士ならではの、", "クリスマスを。"], 3.60, .60, "")]
FIX = {"過ごし方": "スゴシカタ", "家では": "イエデワ", "囲みます": "カコミマス", "開けると": "アケルト", "麻雀牌": "マージャンパイ", "九索は": "キューソーワ", "九索を": "キューソーヲ", "牌で": "ハイデ", "牌を": "ハイヲ", "赤い": "アカイ", "緑の": "ミドリノ", "筒子を": "ピンズヲ", "一索は": "イーソーワ", "皿に": "サラニ", "乗せる": "ノセル", "中は": "チュンワ", "重ねて": "カサネテ", "完成": "カンセイ", "友達": "トモダチ", "呼んだら": "ヨンダラ", "雀士": "ジャンシ", "敷きつめて": "シキツメテ", "並べる": "ナラベル"}
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import jansou_voice as JV
    JV.YV.FIX.update(FIX); out = sys.argv[1]; vd = os.path.join(out, "voice"); os.makedirs(vd, exist_ok=True); t = 0.0; R = []
    for k, (nm, L, ato, mae, note) in enumerate(SC):
        a = t + mae; W = []
        for j, c in enumerate(L):
            JV.YV.SPEED = 1.12 if c in ("雀士ならではの、", "クリスマスを。", "クリスマスの、過ごし方。") else 1.34      # 山場と締めは、ゆっくり
            w = JV.synth(JV.reading(c)); open(os.path.join(vd, f"s{k:02d}_{j}.wav"), "wb").write(w)
            with wave.open(io.BytesIO(w)) as f: d = f.getnframes() / f.getframerate()
            W.append([round(a, 3), round(d, 3), c, k, j]); print(nm, c, JV.reading(c), round(d, 2)); a += d + .07
        e = round((a - .07 + ato) * 30) / 30; R.append(dict(key=nm, t=[round(t, 4), round(e, 4)], say=W, note=note)); t = e
    json.dump(R, open(os.path.join(out, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("全体", round(t, 2), "秒")

# -*- coding: utf-8 -*-
"""クリスマスの動画の台本・声・時刻（docs/video-ideas.md「19」）。xmas3d.py（3D）と xmas_clip.py（字と音）の両方が、ここの timeline.json を読む
  python3.13 tools/b3d/xmas_voice.py <出力フォルダ>   （VOICEVOX を 127.0.0.1:50021 で動かしておく）"""
import io, json, os, sys, wave
# (場面, [言葉…], 言い終わってからの間, 言い始めるまで, 小さい添え書き)
SC = [("kyuso", ["九索って、", "なんか、クリスマス。"], .45, .35, ""),
      ("atsume", ["一番メリークリスマスな牌は、", "索子と、三元牌。"], .35, .10, ""),
      ("wakeru", ["白は、雪。", "あとは、赤があるか、ないか。"], .45, .10, ""),
      ("tree", ["赤がない牌で、アガると、", "緑一色。", "發がなくても、役満です。"], .55, .10, "發が必須・發なしはダブル役満、の所もあります"),
      ("te", ["残った、赤のある牌も、", "アガれば、役満。"], .40, .10, "ローカル役満。使う前に確認を"),
      ("kujaku", ["その名も、", "紅孔雀。"], 1.90, .10, "ローカル役満。使う前に確認を"),
      ("shichi", ["一索は、七面鳥。"], .45, .25, ""),
      ("cake", ["牌を重ねて、", "中は、イチゴ。"], .80, .25, ""),
      ("owari", ["麻雀牌で、", "メリークリスマス。"], 2.40, .45, "")]
FIX = {"九索": "キューソー", "一番": "イチバン", "牌": "ハイ", "索子": "ソーズ", "三元牌": "サンゲンパイ", "白は": "ハクワ", "雪": "ユキ", "赤が": "アカガ", "赤の": "アカノ", "緑一色": "リューイーソー", "發が": "ハツガ", "役満": "ヤクマン", "残った": "ノコッタ", "その名": "ソノナ", "紅孔雀": "ベニクジャク", "一索": "イーソー", "七面鳥": "シチメンチョー", "中は": "チュンワ", "重ねて": "カサネテ", "麻雀牌": "マージャンパイ"}
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import jansou_voice as JV
    JV.YV.FIX.update(FIX); out = sys.argv[1]; vd = os.path.join(out, "voice"); os.makedirs(vd, exist_ok=True); t = 0.0; R = []
    for k, (nm, L, ato, mae, note) in enumerate(SC):
        a = t + mae; W = []
        for j, c in enumerate(L):
            JV.YV.SPEED = 1.12 if c in ("紅孔雀。", "メリークリスマス。") else 1.36      # 山場と締めは、ゆっくり
            w = JV.synth(JV.reading(c)); open(os.path.join(vd, f"s{k:02d}_{j}.wav"), "wb").write(w)
            with wave.open(io.BytesIO(w)) as f: d = f.getnframes() / f.getframerate()
            W.append([round(a, 3), round(d, 3), c, k, j]); print(nm, c, JV.reading(c), round(d, 2)); a += d + .07
        e = round((a - .07 + ato) * 30) / 30; R.append(dict(key=nm, t=[round(t, 4), round(e, 4)], say=W, note=note)); t = e
    json.dump(R, open(os.path.join(out, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("全体", round(t, 2), "秒")

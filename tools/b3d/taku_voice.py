# -*- coding: utf-8 -*-
"""「全自動卓の中」（taku3d.py）の台本と声（VOICEVOX:青山龍星）。卓の中の説明の声は jansou_voice.py と同じ物を使い、ここでは足した分だけを作る。
  python tools/b3d/taku_voice.py <出力フォルダ>
事実の元と、言ってはいけないことは jansou_voice.py の頭。おわりはシリーズ共通（docs/video-sokode.md）
"""
import io, json, os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jansou_voice as JV
from ending import END_LINE, FIX
import hachinin_voice, jansoucut_voice
JV.YV.FIX.update(FIX); JV.YV.FIX.update({"全自動卓の中": "ゼンジドータクノナカ", "見に行こう": "ミニイコー", "全自動": "ゼンジドー", "自分たち": "ジブンタチ", "汚くて": "キタナクテ", "読めない": "ヨメナイ", "合わない": "アワナイ", "卓に出ている": "タクニデテイル", "最後の点数": "サイゴノテンスー", "卓は": "タクワ"})
CUTS = [("title", "全自動卓の中を、見に行こう。"),      # 卓のまわりを回りこむ間
        ("jibun", "牌は、全自動。でも、スコア計算は、自分たち。"), ("sheet", "字は、汚くて読めない。点数も、合わない。"),
        ("ap_calc", "そこで、まじゃすこ。"), ("ap_in", "卓に出ている、最後の点数を、入れるだけ。"), ("ap_done", "スコア計算も、これで、全自動。"), ("ap_look", "これまでの成績も、全員のスマホに。"), ("ap_end", END_LINE)]
if __name__ == "__main__":
    out = sys.argv[1]; vd = os.path.join(out, "voice"); os.makedirs(vd, exist_ok=True); res = []
    for k, line in CUTS:
        L = []
        for j, c in enumerate(JV.chunks(line)):
            wv = JV.synth(JV.reading(c)); open(os.path.join(vd, f"{k}_{j}.wav"), "wb").write(wv)
            with wave.open(io.BytesIO(wv)) as wf: L.append([JV.disp(c), round(wf.getnframes() / wf.getframerate(), 3)])
            print(k, JV.disp(c), JV.reading(c), L[-1][1])
        res.append([k, L])
    json.dump(res, open(os.path.join(out, "voice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

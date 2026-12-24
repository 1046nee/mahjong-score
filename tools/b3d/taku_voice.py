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
CUTS = [("hook", "全自動卓の内部では、次に使う牌が、もう混ざっている。"), ("title", "さっそく、その中を、見に行こう。"),      # 「雀荘の卓の下では」→「全自動卓の内部では」の方が正確（2026-12-24 ユーザーの指摘）。「卓の下」とは言わない。題字「全自動卓の中」は画面に出る
        ("wait", "できた山は、天板のすぐ下で出番を待つ。"), ("outro", "この卓の内部でも、もう次の牌が、混ざっている。"),
        # 下の5つは、jansou_voice.py の声の代わり（2026-12-24 ユーザーの指摘「そして1局終わるたびに136枚を積み直す。そこで全自動卓、のつながりが分からない」。前後の言葉が、映っている順番どおりにつながるように: 4人が牌を集める → ふたが上がる → 中へ落ちる）
        ("hand", "1局終わったら、136枚の牌を、真ん中に集める。"), ("drop", "ふたが上がると、牌がいっせいに、卓の中へ落ちる。"), ("magnet", "実は牌の中には、磁石が入っている。"), ("stack", "向きがそろった牌は、17枚2段の山になる。"), ("two", "牌は2組あって、1組で打つ間に、もう1組が積み上がる。"),
        # 2026-12-24 ユーザーの指定: 機能の説明のあと、「対局のあとのスコア計算は、まだ紙とペン」を雀荘のスコアシートで見せ、「だったら、デジタル化して自動で記録してもらおう」から、まじゃすこの説明へ
        ("jibun", "牌は、全自動。でも、対局が終わったあとの、スコア計算は、まだアナログ。"), ("kaku", "雀荘のスコアシートに、ペンで書いて、"), ("toki", "足して、引いて、毎回、時間がかかる。"),
        ("ap_calc", "だったら、スコア計算もデジタル化して、自動で記録してもらおう。"), ("ap_in", "まじゃすこなら、最後の点数を、入れるだけ。"), ("ap_done", "スコアも順位も、全自動。"), ("ap_look", "1人が記録すれば、全員の成績が、自動でたまる。"), ("ap_end", END_LINE)]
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

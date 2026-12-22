# -*- coding: utf-8 -*-
"""「雀荘の仕組み」の3D動画（jansou3d.py）の台本と声（VOICEVOX:青山龍星。解説の声）。1文1カット。
  python tools/b3d/jansou_voice.py <出力フォルダ>      … VOICEVOX のエンジンを 127.0.0.1:50021 で動かしておく
事実の元（2026-12-21 に確かめた）:
  ・牌は2組（背の色ちがい）。1組で打つ間に、もう1組を中で積む … Wikipedia「全自動麻雀卓」
  ・中央から落とす → ドラムで混ぜる → 磁石で1枚ずつ取り出す → 積む → 待つ → ボタンで上がる … 大洋技研の解説（AMOSナビ「全自動麻雀卓の仕組みとは？」）
  ・磁石を数ミリずらして向きを見分け、向きがちがう牌は落として混ぜ直す（そういう機種がある）… 同上
  ・ドラムの4か所の吸い込み口から取り、17枚2段の山を4つ … 井手・奥田「全自動麻雀卓における牌の撹拌率に関する分析」
入れないこと: 営業時間・年齢・許可（2026年7月に扱いが変わったという記事があり、古い説明だとまちがいになる）・ゲーム代の数字・お金の話
"""
import io, json, os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yakuman_voice as YV
from yakuman_voice import chunks, disp, reading, synth
YV.SPEAKER = 13; YV.SPEED = 1.22
YV.FIX.update({"雀荘": "ジャンソウ", "136枚": "ヒャクサンジューロクマイ", "17枚": "ジューナナマイ", "2段": "ニダン", "4か所": "ヨンカショ", "4つ": "ヨッツ", "1組": "ヒトクミ", "2組": "フタクミ",
               "1人": "ヒトリ", "4人": "ヨニン", "3人": "サンニン", "全自動卓": "ゼンジドータク", "1枚ずつ": "イチマイズツ", "数ミリ": "スーミリ", "逆さまの牌": "サカサマノパイ", "牌": "パイ", "1つ": "ヒトツ",
               "次の局": "ツギノキョク", "山": "ヤマ", "店員": "テンイン", "混ざっている": "マザッテイル", "対局中": "タイキョクチュー", "卓": "タク"})
CUTS = [("hook", "雀荘の卓の下では、次に使う牌が、もう混ざっている。"),
        ("title", "雀荘の仕組みを、店の中から卓の中まで、見に行こう。"),
        ("free", "1人で来たら、その場の人と打つ。これがフリー。"),
        ("member", "3人しかいなければ、店員が入って4人になる。"),
        ("set", "4人で来たら、卓を1つ借りる。これがセット。"),
        ("hand", "そして1局終わるたびに、136枚を積み直す。"),
        ("drop", "そこで全自動卓。真ん中が開いて、牌が下へ落ちる。"),
        ("drum", "落ちた先はドラム。洗濯機のように、かき混ぜる。"),
        ("magnet", "牌の中には、磁石が入っている。"),
        ("suck", "だから4か所の吸い込み口が、1枚ずつ拾える。"),
        ("flip", "しかも磁石は、真ん中から数ミリずれている。"),
        ("reject", "そのずれで逆さまの牌を見つけて、落として混ぜ直す。"),
        ("stack", "そろった牌は、17枚2段の山になる。"),
        ("wait", "できた山は、卓のすぐ下で出番を待つ。"),
        ("two", "牌は2組。1組で打つ間に、もう1組が積み上がる。"),
        ("rise", "だから、ボタン1つで、次の局。"),
        ("outro", "この下でも、もう次の牌が、混ざっている。")]
if __name__ == "__main__":
    out = sys.argv[1]; vd = os.path.join(out, "voice"); os.makedirs(vd, exist_ok=True); res = []; tot = 0
    for n, (key, line) in enumerate(CUTS):
        lst = []
        for j, c in enumerate(chunks(line)):
            w = synth(reading(c)); open(os.path.join(vd, f"s{n:02d}_{j}.wav"), "wb").write(w)
            with wave.open(io.BytesIO(w)) as wf: d = wf.getnframes() / wf.getframerate()
            lst.append([disp(c), round(d, 3)]); tot += d; print(key, disp(c), reading(c), round(d, 2))
        res.append(lst)
    json.dump(res, open(os.path.join(out, "voice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("ok", len(res), round(tot, 1))

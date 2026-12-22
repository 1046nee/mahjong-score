# -*- coding: utf-8 -*-
"""「雀荘の仕組み」2本目（jansoucut3d.py）の台本と声（VOICEVOX:青山龍星）。1場面1文。困った（でも）→ じゃあ、を続ける。
  python tools/b3d/jansoucut_voice.py <出力フォルダ>   … VOICEVOX のエンジンを 127.0.0.1:50021 で動かしておく。事実の元は jansou_voice.py と同じ
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jansou_voice as JV
LINES = [("night", "麻雀が打ちたい。"), ("alone", "でも、1人しかいない。"), ("free", "じゃあ、その場の人と打とう。"), ("three", "でも、3人しかいない。"), ("clerk", "じゃあ、店員が入ろう。"),
         ("set", "4人で来たら、卓ごと借りる。"), ("tiles", "でも、牌は136枚。"), ("mess", "毎局、手で積むのは面倒。"), ("drop", "じゃあ、卓にやらせよう。"), ("drum", "中で、ぐるぐる混ぜて、"),
         ("suck", "1枚ずつ、拾い上げる。"), ("magnet", "拾えるのは、牌に磁石があるから。"), ("flip", "でも、逆さまの牌も来る。"), ("reject", "磁石のずれで見つけて、落とす。"), ("stack", "そろった牌は、17枚2段。"),
         ("two", "待たせないよう、牌は2組。"), ("button", "だから、ボタン1つで、"), ("rise", "もう、次の局。"), ("home", "でも、点数の計算は手作業。"),
         # ここから、まじゃすこの紹介（アプリの画面。jansoucut_clip.py）
         ("ap_calc", "じゃあ、それもまじゃすこに。"), ("ap_input", "点数を入れたら、計算は不要。"), ("ap_share", "1人が入れたら、全員の成績に残る。"), ("ap_team", "Mリーグみたいな、チーム戦もできる。"),
         ("ap_free", "アプリのダウンロードは不要。"), ("ap_open", "見たい時に、開くだけ。"), ("ap_end", "麻雀のスコア記録は、まじゃすこ。")]
JV.YV.FIX.update({"打ちたい": "ウチタイ", "毎局": "マイキョク", "面倒": "メンドー", "136枚": "ヒャクサンジューロクマイ", "2組": "フタクミ", "1枚の": "イチマイノ", "卓ごと": "タクゴト", "来る": "クル", "4人で": "ヨニンデ", "手作業": "テサギョー", "Mリーグ": "エムリーグ", "全員": "ゼンイン", "1人が": "ヒトリガ", "見たい時": "ミタイトキ", "不要": "フヨー", "開く": "ヒラク"})
if __name__ == "__main__":
    import io, json, wave
    out = sys.argv[1]; vd = os.path.join(out, "voice"); os.makedirs(vd, exist_ok=True); res = []
    for n, (key, line) in enumerate(LINES):
        lst = []
        for j, c in enumerate(JV.chunks(line)):
            w = JV.synth(JV.reading(c)); open(os.path.join(vd, f"s{n:02d}_{j}.wav"), "wb").write(w)
            with wave.open(io.BytesIO(w)) as wf: d = wf.getnframes() / wf.getframerate()
            lst.append([JV.disp(c), round(d, 3)]); print(key, JV.disp(c), JV.reading(c), round(d, 2))
        res.append([key, lst])
    json.dump(res, open(os.path.join(out, "voice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("合計", round(sum(d for _, L in res for _, d in L), 1))

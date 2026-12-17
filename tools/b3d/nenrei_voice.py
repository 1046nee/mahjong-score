# -*- coding: utf-8 -*-
"""Mリーガー40人を生まれた順に並べる3D動画（nenrei3d.py）の声（VOICEVOX:白上虎太郎。学園と同じ声）。
1文1カット（2026-12-17 の決まり「ずっと見ていたくなる作り方」）。CUTS の順に句ごとに声にして、長さを voice.json に書く。
名前は画面の札で出し、声では言わない。今の点数・成績は出さない。
  python tools/b3d/nenrei_voice.py <出力フォルダ>      … VOICEVOX のエンジンを 127.0.0.1:50021 で動かしておく
"""
import io, json, os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yakuman_voice import chunks, reading, disp, synth, FIX

FIX.update({"1人ずつ": "ヒトリズツ", "もう1人": "モウヒトリ", "1人は": "ヒトリワ", "4人": "ヨニン", "3人": "サンニン", "2人": "フタリ", "6人": "ロクニン",
            "最年少": "サイネンショウ", "生まれ年": "ウマレドシ", "40人": "ヨンジューニン", "25歳": "ニジューゴサイ", "昭和": "ショウワ", "平成": "ヘイセイ",
            "72年": "ナナジューニネン", "74年": "ナナジューヨネン", "76年": "ナナジューロクネン", "79年": "ナナジューキューネン", "82年": "ハチジューニネン",
            "84年": "ハチジューヨネン", "90年": "キュージューネン", "92年": "キュージューニネン", "80年代": "ハチジューネンダイ"})
# nenrei3d.py の CUTS と同じ順（キー, 台本）
CUTS = [("intro", "Mリーガー40人を、生まれた順に並べてみた！"),
        ("1970", "いちばん上は、1970年生まれ。"),
        ("1971", "翌年の1971年に、もう1人。"),
        ("1972-1974", "72年から74年まで、毎年1人ずつ。"),
        ("1975", "ところが、1975年はだれもいない。"),
        ("1976-1979", "76年から79年に、4人。"),
        ("1980", "1980年、ここから80年代。"),
        ("1981", "1981年は、いきなり4人。"),
        ("1982-1984", "82年から84年まで、また1人ずつ。"),
        ("1985", "1985年に2人。"),
        ("1986", "そして1986年は、いちばん多い6人！"),
        ("1987", "1987年に3人。"),
        ("1988", "1988年の3人までが、昭和生まれ。"),
        ("gate", "ところが、1989年生まれは、ひとりもいない。"),
        ("1990-1992", "ここから平成。90年から92年に4人。"),
        ("1994", "1994年に3人。"),
        ("1996", "そして最年少は、1996年生まれ。"),
        ("secret", "生まれ年ひみつの1人は、ここ。"),
        ("outro", "いちばん上と下で、25歳ちがう。あなたは、何年生まれ？")]

if __name__ == "__main__":
    out = sys.argv[1]; vd = os.path.join(out, "voice"); os.makedirs(vd, exist_ok=True)
    res = []
    for n, (key, line) in enumerate(CUTS):
        lst = []
        for j, c in enumerate(chunks(line)):
            w = synth(reading(c)); fp = os.path.join(vd, f"s{n:02d}_{j}.wav"); open(fp, "wb").write(w)
            with wave.open(io.BytesIO(w)) as wf: d = wf.getnframes() / wf.getframerate()
            lst.append([disp(c), round(d, 3)]); print(n, j, disp(c), reading(c), round(d, 2))
        res.append(lst)
    json.dump(res, open(os.path.join(out, "voice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok", len(res))

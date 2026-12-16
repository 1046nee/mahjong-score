# -*- coding: utf-8 -*-
"""空想「Mリーグ学園」の声（VOICEVOX:白上虎太郎。役満の動画と同じ声・速さ）。部屋ごとの台本 LINES を句ごとに声にして、長さを voice.json に書く。
gakuen3d.py はこの長さで部屋ごとの秒数を決め、gakuen_clip.py は字幕と声をのせる。
3Dの動画では選手の名前を言わない・出さない（名前は画像の投稿で）。
  python tools/b3d/gakuen_voice.py <出力フォルダ>      … VOICEVOX のエンジンを 127.0.0.1:50021 で動かしておく
"""
import io, json, os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yakuman_voice import chunks, reading, disp, synth, FIX

FIX.update({"最年少": "サイネンショウ", "1996年": "センキューヒャクキュージューロクネン", "4月23日": "シガツニジューサンニチ", "1階": "イッカイ", "2階": "ニカイ", "3階": "サンガイ", "4階": "ヨンカイ", "5階": "ゴカイ", "6階": "ロッカイ",
            "2年生": "ニネンセイ", "3年生": "サンネンセイ", "4年生": "ヨネンセイ", "5年生": "ゴネンセイ", "1年生": "イチネンセイ", "年少": "ネンショウ", "年長": "ネンチョウ",
            "給食": "キュウショク", "居眠り": "イネムリ", "転校生": "テンコウセイ", "棋士": "キシ", "大学院": "ダイガクイン", "博士": "ハクシ", "学園": "ガクエン"})

# 0: はじめ（外から） 1〜13: 部屋（gakuen3d.py の ROOMS の順） 14: おわり
LINES = [
    "もしも、Mリーガーがみんな同じ学校にいたら？最年少が生まれた、1996年4月23日にタイムスリップ！",
    "1階は保育園。この日に生まれたばかりの赤ちゃんが、最年少のMリーガー。",
    "となりのひよこ組は、積み木あそび。",
    "2階は小学校。2年生は、元気に手を挙げる。",
    "3年生は、お絵かきの時間。",
    "4年生は、ノートに書き取り。",
    "5年生は、給食の時間。",
    "3階は中学校。1年生は、おしゃべりに夢中。",
    "2年生は、読書の時間。",
    "3年生は、受験勉強。",
    "4階は高校。年齢ひみつの転校生も、やってきた。",
    "2年生は、居眠り中。",
    "5階は大学。じつはこの日、もう将棋のプロ棋士だった人も。",
    "6階は大学院。俳優や、もう麻雀プロだった人も。",
    "これが、Mリーグ学園。だれが何年生かは、画像の投稿でチェックしてね！",
]

if __name__ == "__main__":
    out = sys.argv[1]; vd = os.path.join(out, "voice"); os.makedirs(vd, exist_ok=True)
    res = []
    for n, line in enumerate(LINES):
        lst = []
        for j, c in enumerate(chunks(line)):
            w = synth(reading(c)); fp = os.path.join(vd, f"s{n:02d}_{j}.wav"); open(fp, "wb").write(w)
            with wave.open(io.BytesIO(w)) as wf: d = wf.getnframes() / wf.getframerate()
            lst.append([disp(c), round(d, 3)]); print(n, j, disp(c), reading(c), round(d, 2))
        res.append(lst)
    json.dump(res, open(os.path.join(out, "voice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok", len(res))

# -*- coding: utf-8 -*-
"""空想「Mリーグ学園」の声（VOICEVOX:白上虎太郎。役満の動画と同じ声・速さ）。部屋ごとの台本 LINES を句ごとに声にして、長さを voice.json に書く。
gakuen3d.py はこの長さで部屋ごとの秒数を決め、gakuen_clip.py は字幕と声をのせる。
選手の名前と年齢は画面の札で出す（この動画だけの例外。2026-12-16 ユーザーの指定）。声では名前を言わない。
  python tools/b3d/gakuen_voice.py <出力フォルダ>      … VOICEVOX のエンジンを 127.0.0.1:50021 で動かしておく
"""
import io, json, os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yakuman_voice import chunks, reading, disp, synth, FIX

FIX.update({"最年少": "サイネンショウ", "1996年": "センキューヒャクキュージューロクネン", "4月23日": "シガツニジューサンニチ", "1階": "イッカイ", "2階": "ニカイ", "3階": "サンガイ", "4階": "ヨンカイ", "5階": "ゴカイ", "6階": "ロッカイ",
            "2年生": "ニネンセイ", "3年生": "サンネンセイ", "4年生": "ヨネンセイ", "5年生": "ゴネンセイ", "1年生": "イチネンセイ", "年少": "ネンショウ", "年長": "ネンチョウ",
            "給食": "キュウショク", "居眠り": "イネムリ", "転校生": "テンコウセイ", "棋士": "キシ", "大学院": "ダイガクイン", "博士": "ハクシ", "学園": "ガクエン"})

FIX.update({"1歳": "イッサイ", "2歳": "ニサイ", "3歳": "サンサイ", "5歳": "ゴサイ", "班で": "ハンデ", "敷地": "シキチ", "校庭": "コウテイ", "図工": "ズコウ", "同級生": "ドウキュウセイ", "研究棟": "ケンキュウトウ", "産院": "サンイン", "音読": "オンドク", "虫取り": "ムシトリ", "理科室": "リカシツ"})
# gakuen3d.py の PLAN と同じ順（空 → 外観 → 中 … → おわり）。23本
LINES = [
    "もしも、Mリーガーがみんな同じ町で育っていたら？最年少が生まれた、1996年4月23日の町をのぞいてみよう！",
    "まずは産院。",
    "この日に生まれたばかりの赤ちゃんが、最年少のMリーガー。",
    "となりは保育園。",
    "1歳と2歳は、積み木あそび。",
    "3歳から5歳は、お庭の砂場で遊ぶ。",
    "小学校と中学校は、同じ敷地。校庭もいっしょ。",
    "小学2年生は、国語の時間に音読。",
    "3年生は、理科室で実験。",
    "4年生は、校庭のすみで虫取り。",
    "5年生は、昼休みにおにごっこ！",
    "となりの中学校へ。",
    "中学1年生は、休み時間でガヤガヤ。",
    "2年生は、図書室で読書。",
    "3年生は、受験勉強。",
    "高校は、少しはなれた丘の上。",
    "高校1年生のクラスに、年齢ひみつの転校生！",
    "2年生は、授業中に居眠り。",
    "大学は、広いキャンパス。",
    "大講義室には、もう将棋のプロ棋士だった人も。",
    "奥の研究棟は、大学院。",
    "研究室には、俳優や、もう麻雀プロだった人も。",
    "これが、Mリーガーたちの1996年。あなたは誰と同級生？",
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

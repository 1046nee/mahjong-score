# -*- coding: utf-8 -*-
"""「8人集まったら」（hachinin3d.py）の台本と声（VOICEVOX:青山龍星）。1場面1文。芯: **2卓で組み替えると、全員で遊べる**（docs/video-sokode.md の3）
  python tools/b3d/hachinin_voice.py <出力フォルダ>   … VOICEVOX のエンジンを 127.0.0.1:50021 で動かしておく
3回で全員が1度は同じ卓になる組み方は ROUNDS（このファイルを動かすと、本当にそうなるかを先に確かめる）。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jansou_voice as JV
TEAMS = {"A": 0, "E": 0, "B": 1, "F": 1, "C": 2, "G": 2, "D": 3, "H": 3}      # 2人ずつの4チーム（アプリの四麻のチーム戦は4チームから・同じチーム同士は対局できない）。3回で全員と当たる組み方とは両立しないので、チーム戦の場面は1回目の席（ABCD・EFGH）で見せる
ROUNDS = (("ABCD", "EFGH"), ("ABEF", "CDGH"), ("ABGH", "CDEF"))
LINES = [("back", "地元に、8人帰ってきた。"), ("four", "4人だけ麻雀。4人は、ひま？"), ("two", "2卓にすれば、8人で遊べる。"), ("swap", "終わったら、組み合わせを変える。"),
         ("three", "3回で、全員と1度は、同じ卓になれる。"), ("fun", "4人の遊びが、みんなの遊びになる。"), ("team", "2人ずつの4チーム戦も、盛り上がる。"), ("pain", "でも、2卓分の集計は、大変。"),
         ("ap_calc", "そこで、まじゃすこ。"), ("ap_pick", "打った4人を選んで、点数を入れるだけ。"), ("ap_rank", "8人の順位も、"), ("ap_team", "チームの順位も、自動。"), ("ap_share", "URLを送れば、みんなのスマホで見られる。"), ("ap_end", "麻雀のスコア記録は、まじゃすこ。")]
JV.YV.FIX.update({"8人": "ハチニン", "4人": "ヨニン", "2卓": "ニタク", "2卓分": "ニタクブン", "3回": "サンカイ", "1度": "イチド", "2人ずつ": "フタリズツ", "4チーム戦": "ヨンチームセン", "打った": "ウッタ", "全員": "ゼンイン", "同じ卓": "オナジタク", "地元": "ジモト", "帰ってきた": "カエッテキタ", "URL": "ユーアールエル", "集計": "シューケー", "大変": "タイヘン", "盛り上がる": "モリアガル", "分ける": "ワケル"})
def check():
    met = {frozenset((a, b)) for r in ROUNDS for t in r for a in t for b in t if a != b}; assert len(met) == 28, len(met); assert all(len({TEAMS[c] for c in t}) == 4 for t in ROUNDS[0]); assert all(sorted("".join(r)) == list("ABCDEFGH") for r in ROUNDS)
if __name__ == "__main__":
    import io, json, wave
    check(); out = sys.argv[1]; vd = os.path.join(out, "voice"); os.makedirs(vd, exist_ok=True); res = []
    for n, (key, line) in enumerate(LINES):
        lst = []
        for j, c in enumerate(JV.chunks(line)):
            w = JV.synth(JV.reading(c)); open(os.path.join(vd, f"s{n:02d}_{j}.wav"), "wb").write(w)
            with wave.open(io.BytesIO(w)) as wf: d = wf.getnframes() / wf.getframerate()
            lst.append([JV.disp(c), round(d, 3)]); print(key, JV.disp(c), JV.reading(c), round(d, 2))
        res.append([key, lst])
    json.dump(res, open(os.path.join(out, "voice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("合計", round(sum(d for _, L in res for _, d in L), 1))

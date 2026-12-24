# -*- coding: utf-8 -*-
"""「8人集まったら」（hachinin3d.py）の台本と声（VOICEVOX:青山龍星）。1場面1文。芯: **2卓で組み替えると、全員で遊べる**（docs/video-sokode.md の3）
  python tools/b3d/hachinin_voice.py <出力フォルダ>   … VOICEVOX のエンジンを 127.0.0.1:50021 で動かしておく
3回で全員が1度は同じ卓になる組み方は ROUNDS（このファイルを動かすと、本当にそうなるかを先に確かめる）。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jansou_voice as JV
from ending import END_LINE, FIX as END_FIX
TEAMS = {"A": 0, "E": 0, "B": 1, "F": 1, "C": 2, "G": 2, "D": 3, "H": 3}      # 2人ずつの4チーム（アプリの四麻のチーム戦は4チームから・同じチーム同士は対局できない）。3回で全員と当たる組み方とは両立しないので、チーム戦の場面は1回目の席（ABCD・EFGH）で見せる
ROUNDS = (("ABCD", "EFGH"), ("ABEF", "CDGH"), ("ABGH", "CDEF"))
LINES = [("home", "地元に、4人帰ってきたら、"), ("play", "もう、麻雀が始まります。"), ("arrive", "そこへ、残りの4人も、帰ってきた。"), ("watch", "後ろで見ていると、"), ("want", "自分たちも、打ちたくなる。"), ("two", "じゃあ、2卓にしよう。"),
         ("swap", "もれなく全員と打ちたければ、"), ("three", "組み合わせを変えて、3回試合しましょう。"), ("team", "2人ずつの4チーム戦も、盛り上がる。"), ("pain", "でも、集計が、終わらない。"),
         ("sheet", "字は、汚くて読めない。点数も、合わない。"),
         ("ap_calc", "そこで、まじゃすこ。"), ("ap_two", "URLを送れば、どちらの卓からでも、記録できる。"), ("ap_pick", "打った4人を選んで、点数を入れると、"), ("ap_rank", "その場で、チームの順位が入れ替わる。"), ("cheer", "逆転優勝のための、順位条件もすぐにわかる。"),
         ("ap_graph", "最後は、グラフと表で、結果発表。"), ("clap", "1位のチームに、みんなで拍手。"), ("ap_keep", "対戦の記録は、仲間ページに、たまっていく。"), ("ap_end", END_LINE)]      # 2026-12-22 ユーザーの修正の指定で組み直し（先に4人 → 遅れて4人 → 2卓 …）
JV.YV.FIX.update(END_FIX); JV.YV.FIX.update({"どちらの卓": "ドチラノタク", "送れば": "オクレバ", "記録できる": "キロクデキル", "残りの": "ノコリノ", "汚くて": "キタナクテ", "読めない": "ヨメナイ", "3回試合": "サンカイシアイ", "始まります": "ハジマリマス", "終わらない": "オワラナイ", "点数": "テンスー", "字は": "ジワ", "逆転": "ギャクテン", "逆転優勝": "ギャクテンユーショー", "順位条件": "ジュンイジョーケン", "すぐに": "スグニ", "わかる": "ワカル", "拍手": "ハクシュ", "合わない": "アワナイ", "もう1回": "モーイッカイ", "入れ替わる": "イレカワル", "打ちたく": "ウチタク", "後ろで": "ウシロデ", "順位": "ジュンイ", "対戦": "タイセン", "記録": "キロク", "仲間ページ": "ナカマページ", "結果発表": "ケッカハッピョー", "管理": "カンリ", "1位の": "イチイノ", "8人": "ハチニン", "4人": "ヨニン", "2卓": "ニタク", "2卓分": "ニタクブン", "3回": "サンカイ", "1度": "イチド", "2人ずつ": "フタリズツ", "4チーム戦": "ヨンチームセン", "打った": "ウッタ", "全員": "ゼンイン", "同じ卓": "オナジタク", "地元": "ジモト", "帰ってきた": "カエッテキタ", "URL": "ユーアールエル", "集計": "シューケー", "大変": "タイヘン", "盛り上がる": "モリアガル", "分ける": "ワケル"})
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

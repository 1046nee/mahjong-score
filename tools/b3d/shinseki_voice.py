# -*- coding: utf-8 -*-
"""「親戚16人でチーム戦」（shinseki3d.py）の台本と声（VOICEVOX:青山龍星）。1場面1文。芯: **チームを分ければ、年の差があっても全員が主役**（docs/video-sokode.md の4）
  python tools/b3d/shinseki_voice.py <出力フォルダ>   … VOICEVOX のエンジンを 127.0.0.1:50021 で動かしておく
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jansou_voice as JV
from ending import END_JII, FIX as END_FIX
from hachinin_voice import LINES as _; import hachinin_voice      # 読み方の決まり（FIX）を共通にする
LINES = [("kazoku", "お正月は、家族麻雀。"), ("new", "日本のお正月は、おじいちゃんの家に、"), ("room", "親戚が、集まってくる。"), ("asobi", "羽根つきや、こま回しをしたり、"), ("game", "ゲームをしたり、"), ("cook", "おせちを作ったり、"), ("talk", "おしゃべりしたり。"),
         ("toshi", "そして、一番の醍醐味、お年玉タイム！"), ("unfair", "でも、高校生は、たくさん。中学生は、これだけ。"), ("gift", "だから、麻雀で勝負。1位のチームに、お年玉と、豪華賞品。"),
         ("line", "4チームに分かれて、"), ("t0", "お父さんチーム。"), ("t1", "お母さんチーム。"), ("t2", "高校生チーム。"), ("t3", "中学生と、祖父母のチーム。"), ("pro", "中学生が有利になるように、元麻雀プロの祖父母と、タッグ。"),
         ("tables", "それぞれの卓で、麻雀スタート。"), ("m2", "1試合ごとに、相手を変えて、"), ("m3", "4試合で、"), ("m4", "ほかのチームの全員と、対戦。"),
         ("pain", "でも、おじいちゃん1人で、16人分のスコア計算。"), ("jikan", "元麻雀プロでも、時間がかかる。"), ("shiranai", "おじいちゃん、まじゃすこ、知らないの？"),
         ("ap_calc", "まじゃすこなら、スコア計算は、全自動。"), ("ap_team", "Mリーグのような、チーム戦も、できます。"), ("ap_many", "家族でも、友人とでも、何チームでも作れます。"), ("ap_pick", "試合後の点数を入力するだけで、中学生・高校生もすぐにスコア計算ができます。"), ("ap_rank", "スコア計算も順位も、あっという間。"), ("raku", "おじいちゃんも、孫と話す時間が、たくさんできて、幸せ。"), ("ochi", "中学生チームの、大逆転。"), ("ap_keep", "ログインしておけば、来年も見返せる。"), ("ap_end", END_JII)]
JV.YV.FIX.update(END_FIX); JV.YV.FIX.update({"全自動": "ゼンジドー", "幸せ": "シアワセ", "試合後の": "シアイゴノ", "点数を": "テンスーオ", "中学生・高校生も": "チューガクセー、コーコーセーも、", "一番の": "イチバンノ", "醍醐味": "ダイゴミ", "相手を変えて": "アイテオカエテ", "1試合ごと": "イチシアイゴト", "4試合": "ヨンシアイ", "全員と": "ゼンイント", "対戦": "タイセン", "1人で": "ヒトリデ", "16人分": "ジューロクニンブン", "時間が": "ジカンガ", "知らないの": "シラナイノ", "入力": "ニューリョク", "羽根つき": "ハネツキ", "こま回し": "コママワシ", "日本": "ニホン", "家族麻雀": "カゾクマージャン", "おせち": "オセチ", "作ったり": "ツクッタリ", "Mリーグ": "エムリーグ", "元麻雀プロ": "モトマージャンプロ", "有利": "ユーリ", "友人": "ユージン", "家族": "カゾク", "何チーム": "ナンチーム", "チーム戦": "チームセン", "16人": "ジューロクニン", "4チーム": "ヨンチーム", "親戚": "シンセキ", "分かれて": "ワカレテ", "高校生": "コーコーセー", "大逆転": "ダイギャクテン", "祖父母": "ソフボ", "お年玉": "オトシダマ", "豪華賞品": "ゴーカショーヒン", "集まってくる": "アツマッテクル", "お正月": "オショーガツ", "1位の": "イチイノ", "勝負": "ショーブ", "料理": "リョーリ", "たくさん": "タクサン", "中学生": "チューガクセー", "各チーム": "カクチーム", "1人ずつ": "ヒトリズツ", "4つ": "ヨッツ", "卓へ": "タクエ", "優勝": "ユーショー", "集計": "シューケー", "誰が": "ダレガ", "分ける": "ワケル", "打った人": "ウッタヒト", "来年": "ライネン", "見返せる": "ミカエセル", "個人": "コジン", "名前": "ナマエ"})
if __name__ == "__main__":
    import io, json, shutil, wave
    out = sys.argv[1]; vd = os.path.join(out, "voice"); os.makedirs(vd, exist_ok=True); res = []
    old = {n: L for n, (_, L) in enumerate(json.load(open(sys.argv[2] + "/voice.json", encoding="utf-8")))} if len(sys.argv) > 2 else {}      # 前の声のフォルダを渡すと、言葉が変わった行だけ作り直す（3Dのコマの時刻を変えないため）
    for n, (key, line) in enumerate(LINES):
        lst = []; C_ = [JV.disp(c) for c in JV.chunks(line)]
        if [c for c, _ in old.get(n, [])] == C_:
            for j in range(len(C_)): shutil.copy(os.path.join(sys.argv[2], "voice", f"s{n:02d}_{j}.wav"), vd)
            res.append([key, old[n]]); continue
        for j, c in enumerate(JV.chunks(line)):
            w = JV.synth(JV.reading(c)); open(os.path.join(vd, f"s{n:02d}_{j}.wav"), "wb").write(w)
            with wave.open(io.BytesIO(w)) as wf: d = wf.getnframes() / wf.getframerate()
            lst.append([JV.disp(c), round(d, 3)]); print(key, JV.disp(c), JV.reading(c), round(d, 2))
        res.append([key, lst])
    json.dump(res, open(os.path.join(out, "voice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("合計", round(sum(d for _, L in res for _, d in L), 1))

# -*- coding: utf-8 -*-
"""「親戚16人でチーム戦」（shinseki3d.py）の台本と声（VOICEVOX:青山龍星）。1場面1文。芯: **チームを分ければ、年の差があっても全員が主役**（docs/video-sokode.md の4）
  python tools/b3d/shinseki_voice.py <出力フォルダ>   … VOICEVOX のエンジンを 127.0.0.1:50021 で動かしておく
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jansou_voice as JV
from ending import END_LINE, FIX as END_FIX
from hachinin_voice import LINES as _; import hachinin_voice      # 読み方の決まり（FIX）を共通にする
LINES = [("kazoku", "お正月は、家族麻雀。"), ("new", "日本のお正月は、おじいちゃんの家に、"), ("room", "親戚が、集まってくる。"), ("asobi", "羽根つきや、こま回しをしたり、"), ("game", "ゲームをしたり、"), ("cook", "おせちを作ったり、"), ("talk", "おしゃべりしたり。"),
         ("toshi", "そして、みんなで、お年玉。"), ("unfair", "でも、高校生は、たくさん。中学生は、これだけ。"), ("gift", "だから、麻雀で勝負。1位のチームに、お年玉と、豪華賞品。"),
         ("line", "4チームに分かれて、"), ("t0", "お父さんチーム。"), ("t1", "お母さんチーム。"), ("t2", "高校生チーム。"), ("t3", "中学生と、祖父母のチーム。"), ("pro", "中学生が有利になるように、元麻雀プロの祖父母と、タッグ。"),
         ("tables", "それぞれの卓で、麻雀スタート。"), ("pain", "でも、16人の集計は、誰がやる？"), ("sheet", "字は、汚くて読めない。点数も、合わない。"),
         ("ap_calc", "そこで、まじゃすこ。"), ("ap_team", "Mリーグのような、チーム戦ができます。"), ("ap_many", "家族でも、友人とでも、何チームでも作れます。"), ("ap_pick", "あとは、打った人を選んで、点数を入れるだけ。"), ("ap_rank", "チームの順位も、個人の成績も、自動。"), ("ochi", "中学生チームの、大逆転。"), ("ap_keep", "ログインしておけば、来年も見返せる。"), ("ap_end", END_LINE)]
JV.YV.FIX.update(END_FIX); JV.YV.FIX.update({"羽根つき": "ハネツキ", "こま回し": "コママワシ", "日本": "ニホン", "家族麻雀": "カゾクマージャン", "おせち": "オセチ", "作ったり": "ツクッタリ", "Mリーグ": "エムリーグ", "元麻雀プロ": "モトマージャンプロ", "有利": "ユーリ", "友人": "ユージン", "家族": "カゾク", "何チーム": "ナンチーム", "チーム戦": "チームセン", "16人": "ジューロクニン", "4チーム": "ヨンチーム", "親戚": "シンセキ", "分かれて": "ワカレテ", "高校生": "コーコーセー", "大逆転": "ダイギャクテン", "祖父母": "ソフボ", "お年玉": "オトシダマ", "豪華賞品": "ゴーカショーヒン", "集まってくる": "アツマッテクル", "お正月": "オショーガツ", "1位の": "イチイノ", "勝負": "ショーブ", "料理": "リョーリ", "たくさん": "タクサン", "中学生": "チューガクセー", "各チーム": "カクチーム", "1人ずつ": "ヒトリズツ", "4つ": "ヨッツ", "卓へ": "タクエ", "優勝": "ユーショー", "集計": "シューケー", "誰が": "ダレガ", "分ける": "ワケル", "打った人": "ウッタヒト", "来年": "ライネン", "見返せる": "ミカエセル", "個人": "コジン", "名前": "ナマエ"})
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

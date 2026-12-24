# -*- coding: utf-8 -*-
"""クリスマスの動画の台本・声・時刻（docs/video-ideas.md「19」）。xmas3d.py（3D）と xmas_clip.py（字と音）の両方が、ここの timeline.json を読む
  python3.13 tools/b3d/xmas_voice.py <出力フォルダ>   （VOICEVOX を 127.0.0.1:50021 で動かしておく）"""
import io, json, os, sys, wave
# 絵の動きは、始めの版の時刻（moto/timeline.json。3D の --timeline）で決まる。声が長くなった場面は、**変わる瞬間の時刻はそのまま、うしろへのばす**（plan.json の nobi＝足りないコマ。xmas_v.py・xheya_v.py の --nobi で描く）
# (場面, [(言葉, 場面の始まりから何秒より前には言わない）…], 言い終わってからの間, 見せ始めるコマ)
SC = [("sora", [("クリスマスの過ごし方。", .20), ("一般的な家庭の、クリスマスは、", 0)], .12, 0),
      ("ie", [("ツリーに、リースに、", .08), ("イルミネーション。", 0)], .34, 0),
      ("tobira", [("家では、みんなで、", .30)], .40, 0),
      ("heya1", [("ケーキを、囲みます。", .10)], .35, 0),
      ("wabi", [("一方、", .12), ("一人暮らしの、麻雀好き。", 0), ("ツリーも、リースもない。", 0), ("あるのは、麻雀牌だけ。", 0), ("でも、麻雀牌さえあれば、", 0), ("大丈夫。", 0)], .30, 0),
      ("kyuso", [("麻雀牌の中でも、九索は、", .15), ("並べるだけで、", 0), ("クリスマス感が出ます。", 0)], .30, 0),
      ("ki", [("ツリーは、", .10), ("紅孔雀に使用する、", .70), ("赤い牌で。", 0)], .55, 0),
      ("lease", [("リースは、", .10), ("緑一色に使う、", .70), ("緑の牌で。", 0)], .55, 0),
      ("illumi", [("イルミネーションは、", .10), ("筒子の牌を、使いましょう。", 1.00)], .50, 0),
      ("kurosu", [("テーブルクロスは、", .10), ("九索を、敷きつめます。", .99)], .50, 0),
      ("cake", [("ホールケーキは、", .10), ("牌を重ねて、", .71), ("スポンジと、クリームに。", 0), ("イチゴの代わりに、", 0), ("中を、載せます。", 0)], .60, 0),
      ("shichi", [("七面鳥は、", .10), ("一索で、代用できます。", .98)], .50, 0),
      ("kansei", [("麻雀クリスマス、", .10), ("完成。", 1.06)], .60, 0),
      ("narabu", [("完成したら、", .10), ("友達を呼びましょう。", 0)], .25, 0),
      ("minna", [("あとは、いつもの麻雀。", .10)], .34, 0),
      ("kiroku", [("結果は、まじゃすこに記録。", .10)], .40, 0),
      ("nen", [("期間を、今年にすると、", .10), ("1年の成績が、一目でわかる。", 1.40)], .54, 0),
      ("ichii", [("今年の1位は、この人。", .10), ("年間成績が、1位になった人には、", 0)], .10, 0),
      ("okuri", [("3人からの、", .06), ("素敵なプレゼント。", 0), ("新しい、全自動卓。", 1.43)], .60, 0),
      ("warai", [("来年も、4人でここに集まって、", .12), ("麻雀しましょう。", 0)], .30, 0),
      ("shiro", [("この1年の成績を、", 1.50), ("まじゃすこで、振り返ろう。", 0)], .75, 36)]      # このあとに、全動画に共通の締め（ending.py）が続く
NOTE = dict(ki="一・五・七・九索と中（紅孔雀はローカル役満）", lease="二・三・四・六・八索と發")
FIX = {"今年": "コトシ", "1年の": "イチネンノ", "1位は": "イチイワ", "3人から": "サンニンカラ", "贈り物": "オクリモノ", "新しい": "アタラシイ", "全自動卓": "ゼンジドータク", "来年も": "ライネンモ", "集まろう": "アツマロー", "振り返ろう": "フリカエロー", "一目で": "ヒトメデ", "期間を": "キカンヲ", "成績": "セイセキ", "結果は": "ケッカワ", "記録": "キロク", "この人": "コノヒト", "七面鳥": "シチメンチョー", "一索で": "イーソーデ", "九索で": "キューソーデ", "筒子で": "ピンズデ", "過ごし方": "スゴシカタ", "家では": "イエデワ", "囲みます": "カコミマス", "開けると": "アケルト", "麻雀牌": "マージャンパイ", "九索は": "キューソーワ", "九索を": "キューソーヲ", "牌で": "ハイデ", "牌を": "ハイヲ", "赤い": "アカイ", "緑の": "ミドリノ", "筒子を": "ピンズヲ", "一索は": "イーソーワ", "皿に": "サラニ", "乗せる": "ノセル", "中は": "チュンワ", "重ねて": "カサネテ", "完成": "カンセイ", "友達": "トモダチ", "呼んだら": "ヨンダラ", "雀士": "ジャンシ", "敷きつめて": "シキツメテ", "並べる": "ナラベル"}
FIX.update({"一般的な": "イッパンテキナ", "麻雀好きなら": "マージャンズキナラ", "作れます": "ツクレマス", "クリスマス感が": "クリスマスカンガ", "出ます": "デマス", "紅孔雀に": "ベニクジャクニ", "使用する": "シヨースル", "緑一色に": "リューイーソーニ", "使う": "ツカウ", "筒子の": "ピンズノ", "使いましょう": "ツカイマショー", "敷きつめます": "シキツメマス", "代わりに": "カワリニ", "中を": "チュンヲ", "載せます": "ノセマス", "代用": "ダイヨー", "年間成績が": "ネンカンセーセキガ", "残りの3人": "ノコリノサンニン", "贈る": "オクル", "集まって": "アツマッテ", "家庭の": "カテーノ", "一方": "イッポー", "一人暮らしの": "ヒトリグラシノ", "麻雀好き": "マージャンズキ", "大丈夫": "ダイジョーブ", "呼びましょう": "ヨビマショー", "3人からの": "サンニンカラノ", "素敵な": "ステキナ", "4人で": "ヨニンデ"})
if __name__ == "__main__":
    """xmas_voice.py <出力フォルダ> <始めの版の timeline.json> → voice/・timeline.json（場面: 時刻・言葉・見せ始めるコマ）・plan.json（描き足すコマ）"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import jansou_voice as JV, math; from ending import END_LINE, FIX as EF, gap
    out, OLD = sys.argv[1], {s["key"]: s for s in json.load(open(sys.argv[2], encoding="utf-8"))}; vd = os.path.join(out, "voice"); os.makedirs(vd, exist_ok=True); T = 0; R, P = [], []; ES = JV.chunks(END_LINE); cake = 0.0
    for k, (nm, L, ato, h) in enumerate(SC):
        W = []; e = 0.0; L = [(c, m, False) for c, m in L] + ([(c, 0, True) for c in ES] if nm == "shiro" else []); D = OLD[nm]["t"][1] - OLD[nm]["t"][0]; kir = D
        for j, (c, m, en) in enumerate(L):
            JV.YV.FIX.update(EF if en else FIX); JV.YV.SPEED = 1.42 if en else 1.16 if nm in ("sora", "shiro") else 1.34
            w = JV.synth(JV.reading(c)); open(os.path.join(vd, f"s{k:02d}_{j}.wav"), "wb").write(w)
            with wave.open(io.BytesIO(w)) as f: d = f.getnframes() / f.getframerate()
            a = max(m, e + (0 if not j else .28 if en and not L[j - 1][2] else gap("ap_end", L[j - 1][0]) if en else .07)); e = a + d; W.append([round(a, 3), round(d, 3), c, k, j]); print(nm, c, JV.reading(c), round(a, 2), round(d, 2))
        n = round((e + ato) * 30); N0 = round(D * 30)
        if nm == "wabi": wabi = [round(W[3][0], 3), round(W[4][0] - .06, 3), round(W[5][0], 3)]      # 牌に目をおとす・ひらめく・「大丈夫」
        if nm == "cake": cake = W[4][0] - .24 - (OLD["cake"]["say"][1][0] - OLD["cake"]["t"][0] - .12 + .42)      # 「中」が着くのを、声に合わせる
        c0 = {"wabi": 0, "cake": math.floor((OLD["cake"]["say"][1][0] - OLD["cake"]["t"][0] - .12 + .42) * 30) - 1, "shiro": math.floor((.55 + (D - 1.2) / 2) * 30) - 1}.get(nm, N0); P += [[nm, q] for q in range(max(h, min(c0, N0)), n)] if nm not in ("kiroku", "nen") else []
        a0 = T / 30 - h / 30; R.append(dict(key=nm, t=[T / 30, (T + n - h) / 30], say=[[round(w[0] + a0, 3), *w[1:]] for w in W], note=NOTE.get(nm, ""), h=h, n=n, n0=c0, moto=OLD[nm]["t"][0])); T += n - h; print(f"  {nm}: {(n - h) / 30:.2f}秒（前 {D:.2f}）")
    json.dump(R, open(os.path.join(out, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); json.dump(dict(noseru=round(cake, 3), wabi=wabi, nobi=P), open(os.path.join(out, "plan.json"), "w")); json.dump({**{q: round(OLD[q]["say"][1][0] - OLD[q]["t"][0], 3) for q in ("ki", "lease", "illumi", "kurosu", "cake", "shichi")}, "naka": round(cake, 3)}, open(os.path.join(out, "moto.json"), "w")); from collections import Counter; print("全体", round(T / 30, 2), "秒・描き足すコマ", len(P), dict(Counter(q[0] for q in P)), "「中」", round(cake, 2))

# -*- coding: utf-8 -*-
"""3D動画「役満の作り方」の台本（2026-12-14 ユーザーの指定で、配牌から1局を進める形に）。
配牌から始めて、4人が順にツモって切る（ほかの人もツモ・打牌・チー・ポン）。自分の手牌を育てながら、
まわりが進んでいる間に役の説明の板（後ろが透けた黒い板に3Dの牌を並べる。奥の人にかぶせる）を出す。
テンパイのたびに「今アガると◯点 → ◯着」の札。最後にツモって、4人の点数と順位が入れかわる。
yakuman3d.py（3Dの動き。scene.py --scene yakuman から読む）と yakuman_clip.py（字幕・札・板・点数をのせて mp4 にする）が両方 build(ep) を読む。
牌は scene.py の書き方（m1・p3・s7・z1〜z7）。席: 0=自分・1=下家・2=対面・3=上家（親）。打つ順は 上家 → 自分 → 下家 → 対面。
Mリーグのルール（飛び無し）。点数: 自分 3,000（ラス）・上家（親）52,000・下家 29,000・対面 16,000（合計100,000）。
自分がツモると: 満貫 8,000＝4着のまま・跳満 12,000＝3着・倍満 16,000＝3着・役満 32,000＝2着（1,000点差）・ダブル役満 64,000＝1着
"""
SEAT_NAME = {0: "自分", 1: "下家", 2: "対面", 3: "上家"}

EPISODES = {
    1: dict(
        title="九蓮宝燈", dealer=3,
        scores={0: 3000, 1: 29000, 2: 16000, 3: 52000},
        win=dict(oya=32000, ko=16000),      # 最後のツモの払い（親・子）。ダブル役満
        final=("純正九蓮宝燈", "ジュンセイチューレンポウトウ", "ダブル役満"),
        note="※ダブル役満ありのルールの場合",
        dora="p2",      # ドラ表示牌（ドラは三筒＝集める色の萬子ではない色。2026-12-15 ユーザーの指定）
        haipai=["m1", "m1", "m2", "m3", "m5", "m7", "m9", "z5", "z5", "z7", "p3", "s7", "s1"],      # 白のトイツ＋中1枚。混一色（二萬・白のシャンポン）→ 白を切ってテンパイを外す → 清一色の八萬カンチャン → 二萬・九萬のシャンポン（高め九蓮宝燈）→ 九萬を見逃して二萬切り → 赤五萬ツモ（2026-12-15 ユーザーの指定）
        # 進め方。("me", ツモ, 切る) / ("o", 席, 切る)＝ほかの人のツモと打牌 / ("pon"|"chi", 席, 鳴かれた席, 牌, [手から出す2枚]) のあとは ("cut", 席, 切る)
        # ("beat", 秒, 中身)＝止めて見せる / ("say", 字幕) / ("board", 板の名前, 秒) は時間を進めない（次の動きと同時に出る）
        seq=[
            ("say", "もしも、あなたが大事な一局で、登板したら？チームのために、なんとしても1着を取らなければなりません。"),
            ("beat", 2.6, dict(cam="venue")),
            ("say", "点数はラスの3,000点。トップの親は5万2千点。その差、4万9千点。"),
            ("beat", 1.6, dict(cam="hand", hook=True)),
            ("say", "この配牌をもらったら、{混一色|ホンイツ}を狙いましょう。{萬子|マンズ}で染めていきます。"),
            ("board", "honitsu", 6.5),
            ("o", 3, "z2"),
            ("say", "{混一色|ホンイツ}は、1種類の数牌と字牌だけで作る役。3翻、鳴くと2翻です。"),
            ("me", "m4", "p3"), ("o", 1, "z4"), ("o", 2, "s9"), ("o", 3, "p9"),
            ("say", "{八萬|パーマン}を引いて、{一索|イーソー}を切る。ドラの{三筒|サンピン}も、もう切りました。"),
            ("me", "m8", "s1"), ("o", 1, "p1"), ("o", 2, "z1"),
            ("say", "{下家|シモチャ}がポン。相手の手は進んでいますが、気にせず染めていきます。"),
            ("pon", 1, 2, "z1", ["z1", "z1"]), ("cut", 1, "s2"), ("o", 2, "s2"), ("o", 3, "z6"),
            ("say", "{二萬|リャンマン}を引いて、{七索|チーソー}を切る。"),
            ("me", "m2", "s7"), ("o", 1, "p8"), ("o", 2, "s8"), ("o", 3, "p2"),
            ("say", "{一萬|イーマン}を引いて、浮いている{中|チュン}を切れば、テンパイ。"),
            ("me", "m1", "z7"),
            ("say", "待ちは{二萬|リャンマン}と{白|ハク}。{白|ハク}をツモれば満貫。でも、満貫ではラスのまま。"),
            ("beat", 2.0, dict(cam="hand", card=("白をツモると", "満貫 8,000点", "4着のまま"))),
            ("say", "{立直|リーチ}してツモれば跳満で、順位が1つアップ。"),
            ("beat", 1.0, dict(cam="hand", card=("リーチして白をツモると", "跳満 12,000点", "3着"))),
            ("o", 1, "z3"), ("o", 2, "p7"), ("o", 3, "s6"),
            ("say", "{七萬|チーマン}を引いて…即リーが定石ですが、{白|ハク}を切って、一旦テンパイを外します。"),
            ("me", "m7", "z5"),
            ("say", "コメント欄では叩かれますが、気にしません。"),
            ("o", 1, "p6"), ("o", 2, "s3"),
            ("say", "{上家|カミチャ}がチー。親もどんどん進めてきます。"),
            ("chi", 3, 2, "s3", ["s4", "s5"]), ("cut", 3, "p4"),
            ("say", "{九萬|キューマン}を引いて、もう1枚の{白|ハク}も切る。{萬子|マンズ}だけになりました。"),
            ("me", "m9", "z5"),
            ("say", "同じ色だけで染めて、字牌も切ったら{清一色|チンイツ}。6翻、鳴くと5翻です。"),
            ("board", "chinitsu", 5.5),
            ("o", 1, "s9"), ("o", 2, "z4"), ("o", 3, "p9"),
            ("say", "ただし待ちは、{八萬|パーマン}のカンチャン。苦しい。"),
            ("beat", 1.4, dict(cam="hand", card=("八萬をツモると", "跳満 12,000点", "3着"))),
            ("o", 1, "s2"), ("o", 2, "p3"), ("o", 3, "z2"),
            ("say", "{六萬|ローマン}を引いて、{七萬|チーマン}を切る。"),
            ("me", "m6", "m7"),
            ("say", "待ちは{二萬|リャンマン}と{九萬|キューマン}のシャンポン。安めは跳満、高めは…役満。"),
            ("beat", 1.6, dict(cam="hand", card=("九萬をツモると", "役満 32,000点", "2着"))),
            ("o", 1, "p1"), ("o", 2, "s7"), ("o", 3, "s1"),
            ("say", "{九萬|キューマン}を引いた。高めの役満。"),
            ("me", "m9", None),
            ("beat", 0.8, dict(cam="hand", card=("ツモると", "役満 32,000点", "2着どまり"))),
            ("say", "でも役満でも、トップに1,000点届かない。"),
            ("beat", 0.8, dict(cam="hand", card=("ツモると", "役満 32,000点", "2着どまり"))),
            ("say", "なので、アガらずに{二萬|リャンマン}を切ります。"),
            ("cut", 0, "m2"),
            ("beat", 0.8, dict(cam="hand", xcard=True)),
            ("say", "{一萬|イーマン}から{九萬|キューマン}、どれが来てもアガリの、9面待ち。"),
            ("beat", 0.8, dict(cam="hand")),
            ("say", "ただし、{七萬|チーマン}と{二萬|リャンマン}を捨てたので、フリテン。ツモるしかない。"),
            ("board", "furiten", 4.0),
            ("o", 1, "s5"), ("o", 2, "p5"), ("o", 3, "z6"),
            ("say", "来た、{赤五萬|アカウーマン}。ツモ！"),
            ("me", "m5r", None),
            ("say", "{純正九蓮宝燈|ジュンセイチューレンポウトウ}。ダブル役満、6万4千点。"),
            ("win", 4.0),
            ("say", "ラスから一気に、1着。おめでとう。あなたは、チームを救ったヒーローになりました。"),
        ],
    ),
}

# 説明の板（後ろが透けた黒い板に、3Dの牌を並べる）。rows＝牌の並び（"|" は少しすき間）
BOARDS = {
    "honitsu": dict(name="混一色", yomi="ホンイツ", han="3翻・鳴くと2翻", lead="1種類の数牌＋字牌だけ",
                    rows=[["m1", "m1", "m1", "|", "m2", "m2", "|", "m3", "m4", "m5", "|", "m7", "m8", "m9", "|", "z5", "z5", "z5"]]),
    "chinitsu": dict(name="清一色", yomi="チンイツ", han="6翻・鳴くと5翻", lead="1種類の数牌だけ",
                     rows=[["m1", "m1", "m1", "|", "m2", "m2", "|", "m3", "m4", "m5", "|", "m7", "m8", "m9", "|", "m7", "m9"]]),
    "furiten": dict(name="フリテン", yomi="", han="ロン×・ツモだけ", lead="自分の河に待ちの牌（七萬・二萬）がある",
                    rows=[["m7", "m2"]], row_labels=["自分の河"]),
}

# 動きの長さ（秒）
D_O = .62        # ほかの人の1回（ツモ＋打牌）
D_ME = 1.05      # 自分の1回（ツモ＋打牌＋理牌）
D_DRAW = .42     # 自分のツモだけ（打牌は次の cut）
D_CALL = .95     # 鳴き


def build(ep, voice=None):
    """台本 → 時刻つきの動き（acts）・止める所（beats）・字幕（says）・板（boards）。3Dと字の両方が同じ時刻で使う。
    voice＝yakuman_voice.py が書いた voice.json（字幕のかたまりごとの声の長さ）。声が言い終わる前に次の字幕が来たら、動きを待たせる（声が主役のテンポ）"""
    E = EPISODES[ep]; t = 0.0; vend = 0.0; n_say = 0
    acts, beats, says, boards = [], [], [], []
    for it in E["seq"]:
        k = it[0]
        if k == "say":
            st = max(t, vend); t = st
            ch = voice[str(n_say)] if voice else [[it[1], len(it[1]) / 9.0]]
            says.append(dict(t=round(st, 3), text=it[1], chunks=[[c, round(d, 3)] for c, d in ch]))
            vend = st + sum(d for c, d in ch) + .08 * (len(ch) - 1); n_say += 1; continue
        if k == "board": boards.append([round(t, 3), round(t + it[2], 3), it[1]]); continue
        if k == "beat": beats.append(dict(t=[round(t, 3), round(t + it[1], 3)], **it[2])); t += it[1]; continue
        if k == "win": beats.append(dict(t=[round(t, 3), round(t + it[1], 3)], cam="win", win=True)); t += it[1]; continue
        if k == "o": acts.append(dict(t=round(t, 3), kind="o", seat=it[1], cut=it[2])); t += D_O; continue
        if k == "me":
            acts.append(dict(t=round(t, 3), kind="me", draw=it[1], cut=it[2]))
            t += D_ME if it[2] else D_DRAW; continue
        if k in ("pon", "chi"): acts.append(dict(t=round(t, 3), kind=k, seat=it[1], frm=it[2], code=it[3], use=it[4])); t += D_CALL; continue
        if k == "cut": acts.append(dict(t=round(t, 3), kind="cut", seat=it[1], cut=it[2])); t += D_O * .7 if it[1] else D_ME * .6; continue
    end = max(t, vend) + 1.2
    for b in beats:      # 最後の beat（アガリ）は、声が言い終わるまでのばす
        if b.get("win"): b["t"][1] = round(end, 3)
    return dict(acts=acts, beats=beats, says=says, boards=boards, end=round(end, 3))


# ---- 待ちの計算（yakuman_clip.py が手牌の帯に「待ち」を出すのに使う） ----
def _key(c): return (c[0], int(c[1]))
def _agari(cnt):
    from collections import Counter
    cnt = +Counter(cnt)
    def sets(c):
        if not c: return True
        k = min(c)
        if c[k] >= 3:
            d = c.copy(); d[k] -= 3
            if sets(+d): return True
        if k[0] in "mps" and all(c.get((k[0], k[1] + i), 0) for i in (1, 2)):
            d = c.copy()
            for i in range(3): d[(k[0], k[1] + i)] -= 1
            if sets(+d): return True
        return False
    for k in list(cnt):
        if cnt[k] >= 2:
            d = cnt.copy(); d[k] -= 2
            if sets(+d): return True
    return False
def waits(hand):
    """13枚の手牌（"m1"… "m5r" は五萬）→ 待ちの牌の一覧"""
    from collections import Counter
    cnt = Counter(_key(c) for c in hand)
    out = []
    for s_ in "mpsz":
        for n in range(1, 10 if s_ != "z" else 8):
            k = (s_, n)
            if cnt[k] < 4 and _agari(cnt + Counter([k])): out.append(f"{s_}{n}")
    return out


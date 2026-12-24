# -*- coding: utf-8 -*-
"""動画の小さな効果音（2026-12-22 ユーザーの指摘「キンという高い金属音が合っていない。ふさわしい音を」で、合成の牌の音 sfx.clack をやめて差し替え）。
合成の clack は音の中心が約8,000Hzで、2,000Hzより上だけでできていた。ここの音は、録音した本物の音だけ（牌は中心 約700Hz）。
  牌・卓に置く: 録音した本物の牌の音（素材リポジトリ 3d/sfx。da1〜4・taosu）
  ほか: Mixkit（無料ライセンス）・Kenney（CC0）。どれもクレジットの表記はいらない。id は tools/data/sound_catalog.json
使い方: cues += foley.cue(秒, "牌", 大きさ)  → SK.mix の cues
"""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soundkit as SK
REC = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "まじゃすこ素材", "3d", "sfx")
# 名前: (音の候補＝順に使って同じ音を続けない, 頭から使う秒数, 最後に消していく秒数, はじめの大きさ dB)
KIND = {"牌": (["da1", "da3", "da2", "da4"], .16, .02, -15),                 # 牌を河に置く
        "倒牌": (["taosu"], .71, .1, -16),                                   # 牌をまとめて倒す・くずす
        "ふすま": (["mixkit-191"], 1.7, .5, -17),                            # 引き戸を開ける
        "置く": (["kenney-rpg-dropleather", "kenney-rpg-cloth3"], .4, .1, -18),      # 荷物・ふとん・座布団に座る（やわらかい「ぽふっ」）
        "布": (["kenney-rpg-cloth4", "kenney-rpg-cloth2", "kenney-rpg-cloth1"], .5, .1, -14),      # 着替える・すばやく動く
        "鉛筆": (["mixkit-3194"], 1.5, .4, -17),                             # スコア表に書く
        "紙": (["mixkit-2996"], .7, .2, -16),                                # 紙をくしゃっとする・計算しなおし
        "タップ": (["kenney-interface-click_001"], .1, .02, -19),            # スマホを押す（低く短い）
        "クリック": (["mixkit-1113"], .30, .05, -8),                         # マウスの「カチッ」（押す・はなす の2つの音。締めの検索で使う）
        "めくる": (["kenney-rpg-bookopen"], .15, .03, -18),                  # 表や画面が切り替わる
        "飛びこむ": (["mixkit-1180"], 2.1, .8, -15),                         # 水に飛びこむ「ざぶん」
        "ひづめ": (["mixkit-77"], 2.6, .9, -21),                             # 馬が土の上をかける
        "拍手": (["mixkit-475"], 3.4, 1.2, -17)}                             # 少人数の拍手
# freesound の音（2026-12-22 ユーザーの指定）: CC0 の音だけを、ユーザーがダウンロードして 素材リポジトリ 3d/sfx に「fs-<名前>.wav（mp3 も可。2つ目からは fs-<名前>-2）」で置く。あれば自動でそちらを使う。
# サイトの検索は、プログラムからの利用を断る（403）。取りに行かない。OPT は、置いてある時だけ鳴る音
OPT = {"キャリー": (1.6, .4, -20), "雪の足音": (1.4, .3, -19), "包丁": (1.0, .1, -18), "鍋": (1.4, .5, -22), "ゲーム機": (1.0, .3, -22), "ざわめき": (3.0, 1.0, -26), "時計": (2.2, .2, -20), "全自動卓": (1.8, .5, -20)}
import glob
def _fs(k): return sorted(f for f in glob.glob(os.path.join(REC, f"fs-{k}*")) if os.path.splitext(os.path.basename(f))[0][3:].split("-")[0] == k)
for _k, (_i, _u, _f, _d) in list(KIND.items()):
    if _fs(_k): KIND[_k] = (_fs(_k), _u, _f, _d)
for _k, (_u, _f, _d) in OPT.items():
    if _fs(_k): KIND[_k] = (_fs(_k), _u, _f, _d)
def opt(t, kind, gain=0): return [cue(t, kind, gain)] if kind in KIND else []
_c = {}; _n = {}
def sound(kind):
    ids, use, fade, db = KIND[kind]; k = ids[_n.get(kind, 0) % len(ids)]; _n[kind] = _n.get(kind, 0) + 1
    if (kind, k) not in _c:
        if os.path.isabs(k): x = SK.decode(k, SK.SR)
        elif "-" in k: x = SK.decode(SK.fetch(k), SK.SR)
        else: x = SK.decode(os.path.join(REC, k + ".wav"), SK.SR)
        i = max(0, int((SK.onset_s(x) - .004) * SK.SR)); x = x[i:i + int(use * SK.SR)].copy(); n = min(len(x), int(fade * SK.SR)); x[-n:] *= np.linspace(1, 0, n); _c[(kind, k)] = x / (np.abs(x).max() + 1e-9) * .9
    return _c[(kind, k)], db
def cue(t, kind, gain=0): x, db = sound(kind); return (t, x, db + gain, "onset")

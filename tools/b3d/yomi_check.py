# -*- coding: utf-8 -*-
"""**声が、実際にどう読まれるかを、かなで書き出す**（2027-01-01 ユーザーの指定「読み方の間違いも確かめる」）。VOICEVOX を 127.0.0.1:50021 で動かしておく。
  python3 tools/b3d/yomi_check.py <動画の名前>…   → 「字 ｜ かな（'＝音が下がる所・/＝区切り）」
読みちがいは daihon*.py の fix=dict("字": "カナ") に足す（長い語を先に）。見る所: 数（1本・1枚・1人・4人・10.0）・音読みと訓読み（牌・河・山・中・白・發・一索）・助詞の「は」「へ」・音の高さ"""
import json, os, re, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv, A = [sys.argv[0]], sys.argv[1:]
import daihon, jansou_voice as JV, hachinin_voice, jansoucut_voice
MUST = (("筒子", "ピンズ"), ("索子", "ソーズ"), ("萬子", "マンズ"), ("一索", "イ"), ("國士", "コクシ"), ("国士", "コクシ"), ("雀荘", "ジャンソ"), ("手牌", "テハイ"), ("配牌", "ハイパイ"), ("暗刻", "アンコ"), ("槓", "カン"))      # かならずこう読む語（2027-01-02「筒子」が「トンズ」になっていたのを、見のがした）
F0 = dict(JV.YV.FIX)
for n in A:
    JV.YV.FIX.clear(); JV.YV.FIX.update(F0); JV.YV.FIX.update(daihon.END_FIX); JV.YV.FIX.update(daihon.D[n]["fix"]); print("■", n, daihon.D[n]["title"])
    for s in daihon.D[n]["scenes"]:
        for c in JV.chunks(s["say"]):
            q = json.load(urllib.request.urlopen(urllib.request.Request(JV.YV.VV + "/audio_query?" + urllib.parse.urlencode(dict(text=JV.reading(c), speaker=JV.YV.SPEAKER)), method="POST"))); r_ = JV.reading(c); o_ = re.sub("['/_、]", "", q["kana"]); w_ = [x for x in set(re.findall("[ァ-ヴ][ャュョ]", r_)) if o_.count(x) < r_.count(x)]; m_ = [f"{a}＝{b}" for a, b in MUST if a in c and b not in o_.replace("オオ", "オー").replace("ソオ", "ソー")]; print(f"  {s['key']:9} {JV.disp(c)} ｜ {q['kana']}" + (f"　← 直す: 「{w_[0]}」が2つの音に割れている（カナでなく漢字で渡す）" if w_ else "") + (f"　← 直す: {m_[0]} と読んでいない" if m_ else ""))

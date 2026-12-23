# -*- coding: utf-8 -*-
"""「役満の作り方」の声（VOICEVOX:白上虎太郎・2026-12-15 ユーザーの指定）。台本（yakuman_eps.py の say）を字幕のかたまり
（「、」「。」「？」「！」で切った短い句＝参考動画と同じ1秒前後）ごとに声にして、長さを voice.json に書く。
3D（yakuman3d.py）と字（yakuman_clip.py）は、この長さで時刻を決める（声が主役のテンポ）。
  python tools/b3d/yakuman_voice.py <出力フォルダ> [--ep 1]      … VOICEVOX のエンジンを 127.0.0.1:50021 で動かしておく
読み: {漢字|よみ} はよみを声に渡す（麻雀の語は VOICEVOX がよく読み違えるので、台本の時点でよみを書く）。数字の点数はそのまま読ませる
"""
import io, json, os, re, sys, urllib.parse, urllib.request, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yakuman_eps import EPISODES

VV = "http://127.0.0.1:50021"
SPEAKER = 12          # 白上虎太郎（ふつう）
SPEED = 1.4           # 参考動画の速さ（1秒に約9文字）に寄せる
PITCH = 0.0
FIX = {"1着": "イッチャク", "2着": "ニチャク", "3着": "サンチャク", "4着": "ヨンチャク", "9面待ち": "キューメンマチ", "1枚": "イチマイ",
       "役満": "ヤクマン", "倍満": "バイマン", "跳満": "ハネマン", "満貫": "マンガン", "ラス": "ラス", "役牌": "ヤクハイ", "配牌": "ハイパイ", "字牌": "ジハイ",
       "1から9": "イチからキュー", "4万9千点": "ヨンマンキューセンテン", "6万4千点": "ロクマンヨンセンテン", "1,000点": "センテン", "ツモ": "ツモ", "ロン": "ロン", "テンパイ": "テンパイ", "3,000点": "サンゼンテン", "5万2千点": "ゴマンニセンテン", "4万9千点": "ヨンマンキューセンテン", "トイツ落とし": "トイツオトシ", "1種類": "イッシュルイ", "3翻": "サンハン", "2翻": "リャンハン", "6翻": "ロクハン", "5翻": "ウーハン", "1つ": "ヒトツ", "初めて": "ハジメテ", "数牌": "シューパイ", "登板": "トウバン", "外します": "ハズシマス", "妄想": "モウソウ", "Mリーグ": "エムリーグ", "即リー": "ソクリー", "定石": "ジョウセキ", "一旦": "イッタン", "安め": "ヤスメ", "高め": "タカメ", "一局": "イッキョク", "1位": "イチイ", "大舞台": "オオブタイ"}

def chunks(text):
    """字幕のかたまり: 「、」「。」「？」「！」の後ろで切る（句読点は字幕に残す）"""
    out = [c for c in re.findall(r"[^、。？！]+[、。？！]?", text) if c.strip()]
    k = 0      # 4文字以下の短い句（「でも、」「えっ、」）は、次の句と1つに（字幕がちらつく）。最後の短い句は前と1つに
    while k < len(out):
        if len(disp(out[k])) <= 4 and len(out) > 1:
            if k + 1 < len(out): out[k:k + 2] = [out[k] + out[k + 1]]; continue
            out[k - 1:k + 1] = [out[k - 1] + out[k]]; break
        k += 1
    return out
WORDS = [("まじゃすこ", "マジャスコ", 0)]      # 読みの辞書（VOICEVOX の user_dict）: 言葉・読み・アクセント（0＝平ら）。商品名は、ひと続きに読む（入れないと「マ・ジャ・スコ」と3つに切れる。2026-12-24）
_eng = {}
def _api(u, post=True): return json.load(urllib.request.urlopen(urllib.request.Request(VV + u, method="POST" if post else "GET"), timeout=30))
def kana(t):
    """VOICEVOX がどう読むか（カタカナ＋アクセントの印）。エンジンが動いていなければ None"""
    if t not in _eng:
        try:
            if "dict" not in _eng:
                have = {v["surface"]: v for v in _api("/user_dict", False).values()}
                for w, r, ac in WORDS:
                    if w not in have: _api("/user_dict_word?" + urllib.parse.urlencode(dict(surface=w, pronunciation=r, accent_type=ac, word_type="PROPER_NOUN", priority=9)))
                _eng["dict"] = True
            _eng[t] = _api("/audio_query?" + urllib.parse.urlencode(dict(text=t, speaker=SPEAKER)))["kana"]
        except (OSError, ValueError): return None
    return _eng[t]
def reading(c):
    """読みまちがう言葉は FIX の読みに置きかえる。**置きかえなくても同じ音で読めるなら、元の漢字のまま渡す**（カタカナにすると、アクセントがくずれるため。2026-12-24）"""
    c = re.sub(r"\{([^|}]+)\|([^}]+)\}", r"\2", c); r = c
    for k in sorted(FIX, key=len, reverse=True): r = r.replace(k, FIX[k])
    if r == c: kana(c); return c
    a, b = kana(c), kana(r); return c if a and b and re.sub(r"['/_、]", "", a) == re.sub(r"['/_、]", "", b) else r
def disp(c): return re.sub(r"\{([^|}]+)\|([^}]+)\}", r"\1", c)

def synth(text):
    q = json.load(urllib.request.urlopen(urllib.request.Request(VV + "/audio_query?" + urllib.parse.urlencode(dict(text=text, speaker=SPEAKER)), method="POST")))
    q["speedScale"] = SPEED; q["pitchScale"] = PITCH; q["prePhonemeLength"] = .03; q["postPhonemeLength"] = .06; q["pauseLengthScale"] = .4; q["intonationScale"] = 1.15
    return urllib.request.urlopen(urllib.request.Request(VV + "/synthesis?speaker=%d" % SPEAKER, data=json.dumps(q).encode(), headers={"Content-Type": "application/json"})).read()

if __name__ == "__main__":
    out = sys.argv[1]; ep = int(sys.argv[sys.argv.index("--ep") + 1]) if "--ep" in sys.argv else 1
    vd = os.path.join(out, "voice"); os.makedirs(vd, exist_ok=True)
    res = {}; n = 0
    for it in EPISODES[ep]["seq"]:
        if it[0] != "say": continue
        lst = []
        for j, c in enumerate(chunks(it[1])):
            w = synth(reading(c)); fp = os.path.join(vd, f"s{n:02d}_{j}.wav"); open(fp, "wb").write(w)
            with wave.open(io.BytesIO(w)) as wf: d = wf.getnframes() / wf.getframerate()
            lst.append([c, round(d, 3)]); print(n, j, disp(c), reading(c), round(d, 2))
        res[str(n)] = lst; n += 1
    json.dump(res, open(os.path.join(out, "voice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok", n)

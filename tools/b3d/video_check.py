# -*- coding: utf-8 -*-
"""**動画の決まり（docs/video-rules.md）を、できあがった mp4 で確かめる**（2026-12-24 ユーザーの指定「決まりを整理して、今後の動画でも適用できるように」）。全部「○」になるまで送らない。
  python3.13 tools/b3d/video_check.py <動画.mp4> [--log クリップの記録] [--voice voice.json] [--kind soko|naru] [--end jii|chip] [--ok "見出し=わけ"]…
・--log   … *_clip.py の書き出しの記録（safe.py・tempo.py・soundkit.py が出した行）を読む。場所・行の間・端・テンポ・声・黒いコマ
・--voice … 台本の字（1つの字の長さ・使わない言葉・共通の締め・まじゃすこの前の困りごと）
・動画だけで分かること（大きさ・コマ数・音の大きさ・2秒以上止まった絵・1コマだけのちらつき・**震え**・始まりの動き）は、いつも見る
・--ok    … 決まりから外す所。わけを必ず書く（docs/video-rules.md の「例外の一覧」にあるものだけ）。表に「△ わけ」と出る
"""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
KATA = 14      # 1つの字の長さ（「、」「。」を除く。daihon.py の OK_LEN と同じ）
# (見出し, 記録の行の頭, 合格の言葉)
LOG = [("字とスマホが、安全な範囲の中", "文字の位置:|はみ出し:", "全部が安全な範囲の中"), ("字と字が重ならない（片方が、もう片方の裏にかくれない）", "字と字が重なる:", "なし"), ("行の間が 20px 以上", "行の間", "全部 "), ("人と字が、端で切れない", "端で切れる人・字:", "端で切れる人・字: なし"),
       ("間のびなし（声のない間・長い場面）", "テンポ:", "間のびなし"), ("声が、はっきり聞こえる", "声:", "全部はっきり聞こえる"), ("真っ黒なコマがない", "真っ黒なコマ:", "なし"), ("刻みがない（1コマごとに、ちょうどの秒を描いた）", "ちょうどの秒のコマ:", "全部そろっている")]
NG = {"いま": "今・現在", "ぜんぶ": "全部", "めんどう": "面倒", "あがり": "アガリ", "どうし": "同士", "賭け": "賭けの話はしない", "清算": "お金のやり取りに見せない", "見逃すな": "中身のない命令", "と検索": "窓に打たれる絵で見せる", "あえて、アプリにしていない": "直接的すぎる", "グループ": "ゲーム（アプリの記録の単位）"}
R = []
def add(name, ok, note=""): R.append([name, bool(ok), note])
def probe(mp4):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4], capture_output=True, text=True, check=True).stdout); v = next(s for s in j["streams"] if s["codec_type"] == "video"); a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None); T = float(j["format"]["duration"]); n, d = map(int, v["r_frame_rate"].split("/"))
    add("1080×1920・毎秒30コマ", (v["width"], v["height"]) == (1080, 1920) and abs(n / d - 30) < .1, f"{v['width']}×{v['height']}・{n / d:.0f}コマ・{T:.1f}秒"); add("音が入っている", a is not None); return T, int(a["channels"]) if a else 0
def loud(mp4, ch):
    """1本の音（モノラル）は、左右の両方から同じ音が出る。片方だけで測ると 3dB 小さく出るので、左右に広げてから測る"""
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-vn", "-af", ("pan=stereo|c0=c0|c1=c0," if ch == 1 else "") + "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); p = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1]); add("音の大きさ（-16〜-13 LUFS・ピーク -1以下）", -16.2 <= i <= -12.8 and p <= -.9, f"{i} LUFS・ピーク {p}")
def frames(mp4, w=90, h=160): r = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"scale={w}:{h}", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True).stdout; return np.frombuffer(r, np.uint8).reshape(-1, h, w).astype(np.int16)
def moves(F, fps=30):
    d = np.abs(np.diff(F, axis=0)); m = d.reshape(len(d), -1).mean(1); cut = m > 14
    still = d.reshape(len(d), -1).max(1) < 10; L = []; a = None      # 2秒以上、何も動かない絵（光の点の小さなゆれは数えない）
    for i, s in enumerate(list(still) + [False]):
        if s and a is None: a = i
        if not s and a is not None:
            if i - a >= 2.0 * fps: L.append(f"{a / fps:.1f}〜{i / fps:.1f}秒")
            a = None
    add("止まったままの絵が、2秒以上つづかない", not L, "・".join(L[:6]))
    e = np.abs(F[2:] - F[:-2]).reshape(len(F) - 2, -1).mean(1); fl = [i + 1 for i in range(len(e)) if m[i] > 9 and m[i + 1] > 9 and e[i] < .30 * min(m[i], m[i + 1])]; add("1コマだけのちらつきがない", not fl, "・".join(f"{i / fps:.2f}秒" for i in fl[:8]))
    n = int(cut[:3 * fps].sum()); sec = [float(m[i * fps:(i + 1) * fps].mean()) for i in range(3)]; hd = float(m[:fps // 2].mean()); add("始まりの3秒が、よく動く（0.0秒から動いている・1秒ごとに変化）", (n >= 1 or m[:3 * fps].mean() > 1.2) and hd > .5 and min(sec) > .7 and F[0].mean() > 12, f"カット {n + 1}・始めの0.5秒 {hd:.1f}・1秒ごと " + "/".join(f"{x:.1f}" for x in sec) + ("" if F[0].mean() > 12 else "・1コマ目が黒い")); c = np.flatnonzero(cut); c = c[np.insert(np.diff(c) > 3, 0, True)] if len(c) else c; return len(c) + 1
def furue(mp4, w=270, h=480, fps=30):
    """**震え**（1コマおきに行ったり来たりする所）: 続く4コマが A・B・A・B と、同じ絵を交互に出す場所。画面を 18×30 の升に分けて見るので、店の奥の小さい人でも分かる。
    静止画では分からない（2026-12-24 雀荘の本番で、奥の人が毎コマ左右へ動いていたのを、静止画の見直しでは見つけられなかった）"""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"scale={w}:{h}:flags=area", "-pix_fmt", "gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, bufsize=w * h * 8); L, on = [], []
    while len(b := p.stdout.read(w * h)) == w * h:
        L.append(np.frombuffer(b, np.uint8).reshape(h, w).astype(np.float32))
        if len(L) == 4: x, y, z, v = L; m = lambda a, b: np.abs(a - b).reshape(30, h // 30, 18, w // 18).mean((1, 3)); near, far = np.minimum(np.minimum(m(x, y), m(y, z)), m(z, v)), np.maximum(m(x, z), m(y, v)); on.append((near > 1.5) & (far < .55 * near)); L.pop(0)      # となりのコマとはちがい、1つおきのコマとは似ている升
    on = np.array(on).reshape(-1, 540); n = 8; c = np.cumsum(np.vstack([np.zeros((1, 540), int), on]), 0); r = (c[n:] - c[:-n]).max(1) if len(on) > n else np.zeros(1, int); bad = np.flatnonzero(r >= 6); sec = sorted({int(i / fps) for i in bad})      # 同じ升が、8コマの中で6回以上
    add("震え（1コマおきに行ったり来たり）がない", len(bad) < 12, ("・".join(f"{x}秒" for x in sec[:12]) + f"（{len(bad)}コマ分）") if len(bad) >= 12 else f"しま模様が速く流れる所だけ {len(bad)}コマ" if len(bad) else ""); return on
def log(fp, ok):
    t = open(fp, encoding="utf-8", errors="ignore").read().split("\n")
    for name, head, good in LOG:
        L = [x for x in t if re.match(head, x)]; add(name, bool(L) and all(good in x for x in L), "" if L and all(good in x for x in L) else (L[-1].split(":", 1)[-1].strip()[:150] if L else "記録に行が無い（クリップが、この検査を呼んでいない）"))
    add("人の顔が、余白にかからない", not any("顔が余白にかかる" in x for x in t), "・".join(x.split(":", 1)[-1].strip()[:80] for x in t if "顔が余白にかかる" in x)[:160])
def script(fp, kind, end):
    from ending import END_LINE, END_JII, END_CHIP
    V = json.load(open(fp, encoding="utf-8")); V = [(k, L) for k, L in V] if isinstance(V[0][0], str) else V; J = {k: "".join(c for c, _ in L) for k, L in V}; K = [k for k, _ in V]; want = dict(jii=END_JII, chip=END_CHIP).get(end, END_LINE)
    add("共通の締め（言葉）", J[K[-1]] == want, "" if J[K[-1]] == want else J[K[-1]][:60]); long_ = [f"「{c.strip('、。')}」{len(re.sub('[、。？！]', '', c))}字" for k, L in V[:-1] for c, _ in L if len(re.sub("[、。？！]", "", c)) > KATA]; add(f"1つの字が {KATA}字まで", not long_, "・".join(long_[:5]))
    bad = [f"「{w}」→ {r}" for w, r in NG.items() if any(w in __import__("re").sub("います|いました|いません|できあがり", "", x) for x in J.values())]; add("使わない言葉がない", not bad, "・".join(bad))
    q = [c for k, L in V for c, d in L if d > 0 and len(re.sub("[、。？！]", "", c)) / d > 13]; add("早口になっていない（1秒13字まで）", not q, "・".join(q[:4]))
    if kind == "soko":      # 直前＝困りごと（読めない・合わない・時間がかかる…）
        i = next((n for n, k in enumerate(K) if k == "ap_calc" or "まじゃすこ" in J[k]), None); w = J[K[i - 1]] if i else ""; add("「そこで、まじゃすこ」の直前が、困りごと", re.search("読めない|合わない|時間がかかる|大変|終わらない|分からない|戦ったことに|料金は進む|試合を、忘れる", w), f"直前は「{w[:24]}」" if i else "まじゃすこの場面が見つからない")
def main():
    a = sys.argv[1:]; opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d; mp4 = a[0]; allow = dict(x.split("=", 1) for i, x in enumerate(a) if i and a[i - 1] == "--ok"); (T, ch) = probe(mp4); ch and loud(mp4, ch); n = moves(frames(mp4)); furue(mp4)
    if opt("--log"): log(opt("--log"), allow)
    if opt("--voice"): script(opt("--voice"), opt("--kind", "soko"), opt("--end"))
    bad = 0
    print(f"■ {os.path.basename(mp4)}　{T:.1f}秒・カット {n}（平均 {T / n:.1f}秒）")
    for name, ok, note in R:
        w = next((v for k, v in allow.items() if k in name), None); m = "○" if ok else "△" if w else "×"; bad += m == "×"; print(f"  {m} {name}" + (f"　…{note}" if note else "") + (f"　【{w}】" if w and not ok else ""))
    print("  → 全部そろっている" if not bad else f"  → 直す所 {bad}つ"); json.dump(dict(file=os.path.basename(mp4), sec=round(T, 1), rows=R, bad=bad), open(mp4 + ".check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); sys.exit(1 if bad else 0)
if __name__ == "__main__": main()

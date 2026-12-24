# -*- coding: utf-8 -*-
"""**描くコマの名前と、描く秒**（2026-12-24。雀荘の本番の「刻み」から）。
テンポを詰めた動画（tempo.Warp）は、前の秒 → 今の秒の速さが 1.1倍などになる。整数のコマを描いておいて、いちばん近い物を使うと、**12コマに1回だけ2コマ分進んで、カクッとなる**。
そこで、動画の1コマごとに、**ちょうどその瞬間の秒**を描く。コマの名前は、秒×10000 の t0123456.png（整数のコマの f0123.png も、今までどおり読める）
  1. クリップの側:  <動画>_clip.py … --need times.json   → 使う秒を全部書き出す（絵は作らない）
  2. 3Dの側:       scene.py … --times times.json --part 0/4   → その秒を描く
  3. クリップの側:  いつもどおり mp4 に。ちょうどの秒のコマが無い所があると、数を出して知らせる
手分けは part() で、**続いたコマのかたまり**を配る（1コマおきに配ると、機械や順番のちがいが、そのまま1コマごとのゆれになる）
"""
import glob, json, os, sys, time
def name(t): return f"t{round(t * 10000):07d}"
def num(fp, fps=30):
    """ファイルの名前 → コマの番号（小数になる）"""
    b = os.path.splitext(os.path.basename(fp))[0]; return int(b[1:]) / 10000 * fps if b[0] == "t" else int(b[1:])
def files(d, ext=".png"): return [f for f in glob.glob(os.path.join(d, "[ft][0-9]*" + ext)) if os.path.splitext(os.path.basename(f))[0][1:].isdigit()]
def load(dirs, fps=30): return {num(f, fps): f for d in ([dirs] if isinstance(dirs, str) else dirs) for f in files(d)}
def chikai(FR, t, a, b, fps=30):
    """場面 [a, b) の中で、秒 t にいちばん近いコマの番号（無ければ None）。ちょうど真ん中の時は、いつも前のコマ（計算の細かい誤差で、前と後ろを行き来させない）"""
    c = [k for k in FR if a * fps - .01 <= k < b * fps]; return min(c, key=lambda q: (round(abs(q - t * fps), 3), q)) if c else None
def part(n, i, m):
    """n コマを m こに分けた i 番の分（続いたかたまりで。かたまりの大きさは、いちばん多い人の分が少なくなるように 5〜24 から選ぶ）"""
    def load(s): q = [0] * m; [q.__setitem__(c % m, q[c % m] + min(s, n - c * s)) for c in range(-(-n // s))]; return max(q)
    s = min(range(5, 25), key=lambda s: (load(s), -s)); return [k for k in range(n) if (k // s) % m == i]
def nokori(d, i, m, times="times.json"):
    """その分の中で、まだ描いていない秒"""
    T = json.load(open(os.path.join(d, times))); return [T[k] for k in part(len(T), i, m) if not os.path.exists(os.path.join(d, name(T[k]) + ".png"))]
def sim_koma(P, Q, x):
    """物理計算の結果（1コマごとの 場所 P[コマ,個,3]・向き Q[コマ,個,4]）を、コマの間もなめらかにつないで取り出す。x＝コマの番号（小数でよい）。
    いちばん近いコマを取ると、速さが1倍でない動画では、ときどき2コマ分進んで、物だけカクッと動く"""
    import numpy as np
    a = max(0, min(len(P) - 1, int(x))); b = min(len(P) - 1, a + 1); k = min(1., max(0., x - a)); q0, q1 = np.asarray(Q[a], float), np.asarray(Q[b], float); s = np.sign((q0 * q1).sum(-1, keepdims=True)); s[s == 0] = 1; q = q0 + (q1 * s - q0) * k
    return np.asarray(P[a], float) * (1 - k) + np.asarray(P[b], float) * k, q / np.linalg.norm(q, axis=-1, keepdims=True)
class Need:
    """クリップが使う秒を集める。miss＝ちょうどのコマが無かった数"""
    def __init__(s): s.T = set(); s.miss = {}; s.n = 0
    def ask(s, t, a, b): t = min(max(t, a), b - 2e-4); s.T.add(round(t, 4)); return t
    def got(s, t, k, fps=30):
        s.n += 1
        if abs(k / fps - t) > 6e-4: s.miss[round(t, 4)] = round(abs(k / fps - t) * 1000, 1)
    def save(s, fp): json.dump(sorted(s.T), open(fp, "w")); print("描く秒", len(s.T), "→", fp)
    def report(s): print("ちょうどの秒のコマ:", f"全部そろっている（{s.n}回使った）" if not s.miss else f"無い所が {len(s.miss)}（最大 {max(s.miss.values())}ミリ秒ずれ）← 直す"); return s.miss
def kaku(T, out, pose, info, render, check=None, part_="", fps=30):
    """3Dの側: 秒の一覧 T を描く。pose(t)＝形を作る・info()＝.json に残す物"""
    i, m = (int(v) for v in (part_ or "0/1").split("/")); T = [T[k] for k in part(len(T), i, m)]
    for t in T:
        fp = os.path.join(out, name(t) + ".png")
        if os.path.exists(fp): continue
        t0 = time.time(); nm = pose(t); json.dump(info(), open(fp[:-4] + ".json", "w")); check and check(); render(fp[:-4] + "_"); os.replace(fp[:-4] + "_.png", fp); print("FRAME", name(t), nm, round(time.time() - t0, 1), flush=True)      # 描き終わってから名前を付ける（途中で止まった絵を、できた物とまちがえない）
    print("DONE", flush=True)
def sig():
    """今のプログラム（tools/b3d の *.py。字・声・音を重ねるだけの物は除く）の印。確かめた時と、本番を描く時で、同じプログラムかを見る"""
    import hashlib, re; h = hashlib.sha1(); d = os.path.dirname(os.path.abspath(__file__)); no = re.compile(r"(_clip|_appshot|_voice|_sheet)\.py$|^(clip_|video_|make_|sfx|foley|soundkit|sheet_hook|kasane)"); [h.update(open(f, "rb").read()) for f in sorted(glob.glob(os.path.join(d, "*.py"))) if not no.search(os.path.basename(f))]; return h.hexdigest()[:12]
SIG = sig()      # 読みこんだ時の印（動いている間にファイルを直しても、確かめた物の印は変わらない）
def mark(d, what, ok, **kw):
    """確かめの結果を、d/check.json に残す"""
    fp = os.path.join(d, "check.json"); c = json.load(open(fp)) if os.path.exists(fp) else {}; c[what] = dict(ok=bool(ok), sig=SIG, **kw); json.dump(c, open(fp, "w"), ensure_ascii=False, indent=1)
def ready(d):
    """本番を描いてよいか: 「どの順に描いても同じ絵」（onaji）と「震え・刻みなし」（yure）を、**今のプログラムで**通してあること"""
    fp = os.path.join(d, "check.json"); c = json.load(open(fp)) if os.path.exists(fp) else {}; now = SIG; return [f"{n}（{w}）" + ("をまだ通していない" if k not in c else "が、通っていない" if not c[k]["ok"] else "を通したあとで、プログラムが変わった") for k, n, w in (("onaji", "どの順に描いても同じ絵", "--onaji 60"), ("yure", "震え・刻みなし", "--yure 0/4 → python3.13 yure.py")) if k not in c or not c[k]["ok"] or c[k]["sig"] != now]
def hon(arg, OUT, fps, todo, pose, info, check=None, T=None):
    """3Dの場面のファイルの終わりに1行で置く（どの動画も同じ使い方）。pose(t)＝形を作って画角まで決め、場面の名前を返す。何も頼まれていなければ、何もしないで戻る
      --onaji 60 [--onaji_ref 別の onaji.pkl]  … 描く順・機械で絵が変わらないか（onaji.py）
      --yure 0/4                              … 全部のコマの動きを記録する（yure.py で調べる）
      --times times.json --part 0/4           … 本番。動画の1コマごとの、ちょうどの秒を描く。（T＝秒の一覧を、場面のファイルが自分で持っている時）
    **本番の大きさ（540×960）は、上の2つを今のプログラムで通していないと、描かずに止まる**（2026-12-24 の震えの事故を、くり返さないため）"""
    import bpy
    T = json.load(open(arg("--times", ""))) if arg("--times", "") else T or [f / fps for f in ([todo] if isinstance(todo, int) else todo)]
    D = os.path.dirname(os.path.abspath(arg("--times", ""))) if arg("--times", "") else OUT      # 確かめの結果（check.json）は、times.json と同じ場所（無い時は出力の場所）に置く
    if arg("--prof", ""):      # 1コマの形を作るのに、何に時間がかかっているか
        import cProfile, pstats; pr = cProfile.Profile(); L = T[::max(1, len(T) // int(arg("--prof", "")))]; pr.enable(); [pose(t) for t in L]; pr.disable(); print("1コマ", round(pstats.Stats(pr).total_tt / len(L), 2), "秒"); pstats.Stats(pr).sort_stats("tottime").print_stats(18); sys.exit(0)
    if arg("--onaji", ""): from onaji import onaji; bad = onaji(pose, T, OUT, int(arg("--onaji", "")), ref=arg("--onaji_ref", "")); mark(D, "onaji", not bad, n=len(bad), every=int(arg("--onaji", ""))); sys.exit(1 if bad else 0)
    if arg("--yure", ""): import yure; yure.kiroku(pose, T, OUT, arg("--yure", "")); sys.exit(0)
    import __main__ as M_
    if getattr(M_, "PEOPLE", None) and not getattr(M_, "SHORT", True): print("× 人の体が、今の決まり（短い体。scene.py の HITO）になっていない。描かない", flush=True); sys.exit(2)
    ng = ready(D) if int(arg("--size", "0x0").split("x")[0]) >= 540 and not arg("--nocheck", "") else []
    if ng: print("× 本番の大きさ（540×960）は、まだ描かない: " + "・".join(ng) + "（静止画を数枚だけ見る時は --nocheck 静止画）", flush=True); sys.exit(2)
    if arg("--times", ""):
        def render(p): bpy.context.scene.render.filepath = p; bpy.ops.render.render(write_still=True)
        kaku(T, OUT, pose, info, render, check, arg("--part", ""), fps); sys.exit(0)

# -*- coding: utf-8 -*-
"""動画の音の道具（2026-12-17）。効果音・曲の候補の取り寄せ、拍の格子、山場を小節の頭に合わせる曲の頭出し、
音の立ち上がりをコマに合わせた配置、声・曲・効果音のミックス、仕上がりの確かめ（音量・最後の無音・効果音の多さ）。

決まりは docs/sound-script.md。考え方と候補の一覧（tools/data/sound_catalog.json）は Leonxlnx/cinetic v3
（MIT License, Copyright (c) Leonxlnx）の sound-design.md・sfx-catalogue.json・music-shortlist.json から取り入れた。
使う音はクレジット表記のいらないもの（Mixkit の無料ライセンス・Kenney の CC0）だけ。取ってきた音は公開リポジトリに入れない。

使い方（numpy と ffmpeg が要る）:
  python tools/b3d/soundkit.py list [役割]                 # 例: list click.soft ／ list music
  python tools/b3d/soundkit.py fetch <id> [--cache DIR]      # 効果音・曲を取ってくる（既定は $SOUND_CACHE か ./.sound_cache）
  python tools/b3d/soundkit.py grid --bpm 122 --first .04 --fps 30 [--start 12.4]
  python tools/b3d/soundkit.py fit <曲のid> --hit 18.5 --len 40 [--enter 1.0]   # 山場（動画の秒）が小節の頭に来る曲の頭出し
  python tools/b3d/soundkit.py check <mix.wav> [--cues cues.json] [--fps 30]   # 仕上がりの確かめ
  python tools/b3d/soundkit.py words <台本.json>             # 字幕を読む時間が足りるか（1秒4文字）
"""
import json, math, os, subprocess, sys, zipfile, hashlib, urllib.request
import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG = os.path.join(HERE, "..", "data", "sound_catalog.json")


def db(x): return 10 ** (x / 20)


def catalog():
    return json.load(open(CATALOG, encoding="utf-8"))


def item(id_):
    c = catalog()
    for x in c["sounds"] + c["music"]:
        if x["id"] == id_: return x
    raise KeyError(id_)


def _cache(cache=None):
    d = cache or os.environ.get("SOUND_CACHE") or os.path.join(os.getcwd(), ".sound_cache")
    os.makedirs(d, exist_ok=True); return d


def _get(url, fp):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(fp + ".part", "wb") as f: f.write(r.read())
    os.replace(fp + ".part", fp)


def fetch(id_, cache=None):
    """カタログの音を取ってきて、手元のファイルの場所を返す（2回目からは取ってきた物を使う）"""
    x = item(id_); d = _cache(cache)
    if x.get("file_url"):
        fp = os.path.join(d, id_ + os.path.splitext(x["file_url"])[1])
        if not os.path.exists(fp): _get(x["file_url"], fp)
        return fp
    zp = os.path.join(d, hashlib.sha1(x["archive_url"].encode()).hexdigest()[:12] + ".zip")
    if not os.path.exists(zp): _get(x["archive_url"], zp)
    fp = os.path.join(d, id_ + os.path.splitext(x["member"])[1])
    if not os.path.exists(fp):
        with zipfile.ZipFile(zp) as z:
            name = next(n for n in z.namelist() if n.endswith(x["member"]))
            open(fp, "wb").write(z.read(name))
    return fp


def decode(path, sr=SR):
    """音のファイル → モノラルの float（ffmpeg で読む）"""
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.float32).astype(float)


def voice_check(mp4, L, low=.85, sr=24000):
    """できた動画の中で、声がはっきり聞こえるか。L＝[(始まり, 長さ, 字, 声のファイル), …]。元の声の波と、その時刻の音を重ねて似ている度合い（1＝声だけ）を測る。
    low より低い＝曲や効果音が、声と同じくらい大きい（下げる）。時刻が 0.06秒 をこえてずれている・声が途中で切れている時も出す。返すのは、直す所の一覧"""
    y = decode(mp4, sr); m = int(.12 * sr); bad = []
    for a, d, c, f in L:
        x = decode(f, sr); w = y[max(0, int(a * sr) - m):int(a * sr) + len(x) + m]
        if len(w) < len(x): bad.append(f"{a:.1f}秒「{c}」途中で切れる"); continue
        n = len(w) + len(x); r = np.fft.irfft(np.fft.rfft(w, n) * np.conj(np.fft.rfft(x, n)), n)[:len(w) - len(x) + 1]; k = int(np.argmax(r)); s = w[k:k + len(x)]; q = float((s * x).sum() / math.sqrt((s * s).sum() * (x * x).sum() + 1e-12)); off = (k - min(m, int(a * sr))) / sr
        if q < low or abs(off) > .06: bad.append(f"{a:.1f}秒「{c}」声{q:.2f}・ずれ{off * 1000:+.0f}ms")
    pk = float(np.abs(y).max()); print("声: ", "・".join(bad) if bad else f"全部はっきり聞こえる（{len(L)}個）", "／ 最大の音", round(pk, 2), "（音割れ）" if pk >= .999 else ""); return bad


def onset_s(x, sr=SR, frac=.1):
    """音の立ち上がり＝ピークの1割を初めて超える所（秒）。これを絵の出来事のコマに合わせる"""
    a = np.abs(x); return float(np.argmax(a >= a.max() * frac)) / sr


def peak_s(x, sr=SR, win=.05):
    """一番大きい所（秒）。シュッ・ふわっと立ち上がる音は、ここを合わせる"""
    n = max(1, int(win * sr)); e = np.convolve(x * x, np.ones(n) / n, mode="same"); return float(np.argmax(e)) / sr


def measure_beat(x, sr=SR, lo=80, hi=170):
    """曲の拍（BPM, 最初の拍の秒）をざっと計る（音の立ち上がりの並びの自己相関）。カタログに値があればそちらを使う"""
    hop = 256; fr = sr / hop; n = len(x) // hop
    sp = np.abs(np.fft.rfft(x[:n * hop].reshape(n, hop) * np.hanning(hop), axis=1)); sp = np.log1p(sp * 10)
    o = np.maximum(0, np.diff(sp, axis=0)).sum(1); o -= np.convolve(o, np.ones(16) / 16, mode="same"); o = np.maximum(o, 0)
    ac = np.correlate(o, o, mode="full")[len(o) - 1:]
    lags = np.arange(int(fr * 60 / hi), int(fr * 60 / lo) + 1)
    sc = [(ac[l] + .5 * ac[2 * l] + .25 * ac[4 * l] if 4 * l < len(ac) else ac[l]) * math.exp(-math.log2(60 * fr / l / 120) ** 2 / (2 * .5 ** 2)) for l in lags]      # 120前後を少しえこひいき（3対2の取りちがえを防ぐ）
    l = lags[int(np.argmax(sc))]
    lf = l + (.5 * (ac[l - 1] - ac[l + 1]) / (ac[l - 1] - 2 * ac[l] + ac[l + 1] + 1e-9))      # 1つ前後とで山の頂上を細かく
    bpm = 60 * fr / lf
    ph = max(np.linspace(0, lf, 32, endpoint=False), key=lambda q: o[(np.arange(0, len(o) - 1, lf) + q).astype(int).clip(0, len(o) - 1)].mean())
    return round(float(bpm), 1), float(ph / fr)


class Grid:
    """拍の格子（動画のコマ）。曲を start 秒から鳴らし、動画の enter 秒で入れたとき"""
    def __init__(self, bpm, first_beat_s, fps=30, start=0.0, enter=0.0, per_bar=4):
        self.bpm, self.first, self.fps, self.start, self.enter, self.bar = bpm, first_beat_s, fps, start, enter, per_bar

    def beat_t(self, k):      # k 拍目の動画の秒（丸めを重ねない: 毎回 float から出す）
        return self.enter + self.first + k * 60 / self.bpm - self.start

    def frames(self, until_s):
        out = []; k = math.ceil((self.start - self.first) * self.bpm / 60)
        while True:
            t = self.beat_t(k)
            if t > until_s: return out
            if t >= self.enter: out.append((round(t * self.fps), k % self.bar == 0))
            k += 1

    def snap(self, t, bar=False):      # いちばん近い拍（bar=True なら小節の頭）の秒
        step = 60 / self.bpm * (self.bar if bar else 1); base = self.enter + self.first - self.start
        return base + round((t - base) / step) * step


def fit(track, hit_s, length_s, enter_s=0.0, n=5):
    """山場（動画の hit_s 秒）が曲の小節の頭に来る、曲の頭出し（曲の秒）の候補。曲の長さが足りるものだけ"""
    bpm, first = track["bpm_measured"], track.get("first_beat_s", 0.0); bar = 4 * 60 / bpm
    dur, good = track.get("duration_s", 1e9), track.get("good_from_s", 0.0)
    out = []
    for m in range(0, 200):
        src_at_hit = first + m * bar; start = src_at_hit - (hit_s - enter_s)
        if start < 0: continue
        if start + (length_s - enter_s) > dur: break
        out.append(dict(start=round(start, 3), bar=m + 1, settled=start >= good))
    out.sort(key=lambda d: (not d["settled"], d["start"])); return out[:n]


def place(buf, x, t_event, gain_db=-14.0, align="onset", sr=SR):
    """効果音 x を、立ち上がり（align=peak なら一番大きい所）が t_event 秒に来るように buf に足す"""
    lead = onset_s(x, sr) if align == "onset" else peak_s(x, sr)
    i = int(round((t_event - lead) * sr)); j = max(0, -i); i = max(0, i)
    y = x[j:j + len(buf) - i] * db(gain_db); buf[i:i + len(y)] += y; return buf


def box(x, w):
    """移動平均（np.convolve(x, ones(w)/w, "same") と同じ。足し上げで計算するので、長い動画でも一瞬）"""
    c = np.concatenate(([0.0], np.cumsum(x))); i = np.arange(len(x)) + (w - 1) // 2 + 1; return (c[np.clip(i, 0, len(x))] - c[np.clip(i - w, 0, len(x))]) / w


def mix(length_s, voice=None, bed=None, cues=(), breaths=(), fade_in=.5, fade_out=1.5, bed_db=-20.0, duck_db=-9.0, sr=SR):
    """声・曲・効果音を混ぜる（モノラル）。
    voice: 声の配列（動画の0秒から）／bed: (曲の配列, 曲の頭出しの秒, 動画で入れる秒)
    cues: [(秒, 効果音の配列, dB, "onset"|"peak")]／breaths: [(山場の秒, 間の秒)] 山場の直前だけ曲を落とし、山場で戻す"""
    N = int(length_s * sr); out = np.zeros(N)
    if bed is not None:
        x, start, enter = bed; b = np.zeros(N); i = int(enter * sr); seg = x[int(start * sr):int(start * sr) + N - i]; b[i:i + len(seg)] = seg
        g = np.ones(N); fi = int(fade_in * sr); g[i:i + fi] = np.linspace(0, 1, fi)[:len(g[i:i + fi])]
        fo = int(fade_out * sr); g[N - fo:] *= np.linspace(1, 0, fo); g[N - int(.4 * sr):] = 0      # 最後の0.4秒は無音
        for t, ln in breaths:      # 1〜2コマで落とし、山場で戻す（フェードではなく落とす）
            a, z = int((t - ln) * sr), int(t * sr); r = int(.04 * sr); g[a:z] *= 0; g[a - r:a] *= np.linspace(1, 0, r)
        if voice is not None:      # 声の下では曲を下げる
            v = np.zeros(N); v[:min(N, len(voice))] = voice[:N]; w = int(.25 * sr)
            env = np.sqrt(np.maximum(box(v * v, w), 0)); k = np.clip(env / (env.max() + 1e-9) * 6, 0, 1)
            g *= 1 - (1 - db(duck_db)) * box(k, w)
        out += b * g * db(bed_db) / (np.abs(x).max() + 1e-9)
    if voice is not None: out[:min(N, len(voice))] += voice[:N]
    for t, x, gdb, al in cues: place(out, x, t, gdb, al, sr)
    return out


def nagasu(x, need, sr=SR):
    """曲を need 秒までのばす。曲より長い動画で、終わりの方が無音にならないように（2027-01-02 ユーザーの指摘「音楽が途中で止まっている」）。
    終わりの静かな所を除き、音の感じがいちばん似た2か所をさがして、0.5秒でつなぐ。終わり方は、もとの曲のまま"""
    h = sr // 20; n = len(x) // h; e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); end = int(np.nonzero(e > .25 * np.median(e))[0][-1] + 1) * h; x = x[:end]
    while len(x) < need * sr:
        win = np.hanning(2048); S = np.array([np.log1p(np.abs(np.fft.rfft(x[i * h:i * h + 2048] * win))[:400].reshape(40, 10).mean(1) * 20) for i in range((len(x) - 2048) // h)]); w = 100; L = len(S); T1 = range(int(L * .72), int(L * .90), 2); T0 = range(int(L * .12), int(L * .34), 2)
        best = min((float(np.abs(S[a:a + w] - S[b:b + w]).mean()), a, b) for a in T1 if a + w <= L for b in T0); a, b = best[1] * h, best[2] * h
        q = x[a:a + sr]; c = [float(np.dot(q, x[b + d:b + d + sr])) for d in range(-h, h, 4)]; b += int(np.argmax(c)) * 4 - h; f = sr // 2; u = np.linspace(0, 1, f)
        x = np.concatenate([x[:a], x[a:a + f] * np.cos(u * np.pi / 2) + x[b:b + f] * np.sin(u * np.pi / 2), x[b + f:]])
    return x


def write_wav(path, x, sr=SR):
    import wave
    y = np.clip(x, -1, 1)
    with wave.open(path, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((y * 32767).astype(np.int16).tobytes())


def loudness(path):
    """(全体の音量 LUFS, いちばん高い所 dBTP)"""
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = r[r.rfind("Summary:"):]
    I = float(tail.split("I:")[1].split("LUFS")[0]); P = float(tail.split("Peak:")[1].split("dBFS")[0]); return I, P


def check(path, cues=(), fps=30):
    """仕上がりの確かめ。cues＝[{"frame": 123, "action": "牌が当たる"}]（効果音を置いたコマ）"""
    x = decode(path); dur = len(x) / SR; I, P = loudness(path); msg = []
    msg.append(f"長さ {dur:.2f}秒・音量 {I:.1f} LUFS（ねらい -14〜-16）・ピーク {P:.1f} dBTP（-1 以下）")
    if not -17 <= I <= -13: msg.append("× 音量がねらいから外れている")
    if P > -1: msg.append("× ピークが -1 dBTP を超えている")
    last = x[-int(.5 * SR):]; ld = 20 * math.log10(np.sqrt(np.mean(last ** 2)) + 1e-9); avg = 20 * math.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    msg.append(f"最後の0.5秒 {ld - avg:+.1f} dB（平均より6dB以上小さく）" + ("" if ld - avg <= -6 else " ×"))
    if cues:
        ts = sorted(c["frame"] / fps for c in cues); rate = len(ts) / dur
        msg.append(f"効果音 {len(ts)}個・1秒あたり {rate:.2f}（1前後まで）" + ("" if rate <= 1.3 else " ×"))
        late = [c for c in cues if c["frame"] / fps > dur - 1.5]
        if late: msg.append("× 締め（最後の1.5秒）に効果音: " + ", ".join(c.get("action", str(c["frame"])) for c in late))
        w = int(.4 * SR)
        for c in cues:      # 効果音の立ち上がりが、その前の0.4秒より何dB大きいか（+3〜+9・山場でも+12まで）
            i = int(c["frame"] / fps * SR); a = x[max(0, i - w):i]; b = x[i:i + int(.06 * SR)]
            if len(a) and len(b):
                if np.sqrt(np.mean(a ** 2)) < db(-45): msg.append(f"  {c.get('action', '')} {c['frame']}コマ: 無音（間）のあと"); continue
                d = 20 * math.log10((np.abs(b).max() + 1e-9) / (np.sqrt(np.mean(a ** 2)) * 1.414 + 1e-9))
                if d > 14 or d < 1: msg.append(f"  {c.get('action', '')} {c['frame']}コマ: 前より {d:+.1f} dB" + (" × 大きすぎ" if d > 14 else " △ 埋もれている"))
    return msg


def words(lines, cps=4.0):
    """字幕を読む時間が足りるか。lines＝[{"text": "...", "from": 秒, "to": 秒}]。日本語の字幕は1秒4文字が目安"""
    out = []
    for L in lines:
        n = len([c for c in L["text"] if not c.isspace() and c not in "、。・「」！？"]); need = n / cps; have = L["to"] - L["from"]
        out.append(f"{'OK' if have >= need else '×短い'} {have:.1f}秒 / 要る {need:.1f}秒  {L['text']}")
    return out


def _cli():
    a = sys.argv[1:]
    def opt(k, d=None):
        return type(d)(a[a.index(k) + 1]) if k in a and d is not None else (a[a.index(k) + 1] if k in a else d)
    if not a: print(__doc__); return
    if a[0] == "list":
        c = catalog(); role = a[1] if len(a) > 1 else None
        if role == "music":
            for t in c["music"]: print(f"{t['id']:42} {t.get('bpm_measured', '-'):>6} BPM  {t.get('duration_s', 0):5.1f}秒  E{t.get('energy', '-')}  {','.join(t.get('mood', []))}")
            return
        for s in c["sounds"]:
            if role in (None, s["role"]): print(f"{s['id']:34} {s['role']:13} {s.get('dur_s', 0):.2f}秒 立ち上がり{s.get('onset_ms', 0):6.1f}ms  {s['title']}")
    elif a[0] == "fetch": print(fetch(a[1], opt("--cache")))
    elif a[0] == "grid":
        g = Grid(opt("--bpm", 120.0), opt("--first", 0.0), opt("--fps", 30), opt("--start", 0.0), opt("--enter", 0.0))
        print(f"1拍 = {g.fps * 60 / g.bpm:.2f}コマ・1小節 = {g.fps * 240 / g.bpm:.2f}コマ")
        print(" ".join(f"[{f}]" if bar else str(f) for f, bar in g.frames(opt("--until", 20.0))))
    elif a[0] == "fit":
        for d in fit(item(a[1]), opt("--hit", 10.0), opt("--len", 30.0), opt("--enter", 0.0)):
            print(f"曲の {d['start']:.3f}秒から鳴らす → 山場が {d['bar']}小節目の頭" + ("" if d["settled"] else "（曲の入りの途中）"))
    elif a[0] == "check":
        cues = json.load(open(opt("--cues"), encoding="utf-8")) if opt("--cues") else ()
        print("\n".join(check(a[1], cues, opt("--fps", 30))))
    elif a[0] == "words": print("\n".join(words(json.load(open(a[1], encoding="utf-8")))))


if __name__ == "__main__": _cli()

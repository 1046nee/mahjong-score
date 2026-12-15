# -*- coding: utf-8 -*-
"""「役満の作り方」のBGMの候補（2026-12-15 ユーザーの指定「派手すぎず、耳に残るおかしなメロディ」）。
参考動画の曲はクレジットが無く使えないので、雰囲気だけ寄せて、ここで一から作る（自作なので使う条件は無い）。
  - 声の下で鳴り続ける（音量は控えめ・リズムは軽い）・短いフレーズをくり返して耳に残す・とぼけた（少しずれた）音の動き
  python tools/b3d/bgm_quirky.py <出力フォルダ> [秒]  → bgm_a.wav（とぼけた行進）・bgm_b.wav（忍び足のピチカート）・bgm_c.wav（マリンバのくすぐり）
"""
import os, sys, wave
import numpy as np

SR = 44100
def t_(sec): return np.arange(int(sec * SR)) / SR
def hz(n):      # "D4" "F#3" "Bb2" → 周波数
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    k = names[n[0]]; i = 1
    while i < len(n) and n[i] in "#b": k += 1 if n[i] == "#" else -1; i += 1
    return 440.0 * 2 ** ((k + 12 * (int(n[i:]) + 1) - 69) / 12)
def env(n, a=.005, d=.2, s=.0, r=.05, hold=None):
    x = np.zeros(n); A = max(1, int(a * SR)); x[:A] = np.linspace(0, 1, A)
    rest = n - A
    if rest > 0: x[A:] = s + (1 - s) * np.exp(-np.arange(rest) / max(1, d * SR))
    R = min(n, int(r * SR)); x[-R:] *= np.linspace(1, 0, R)
    return x
def lp(x, cut):
    a = np.exp(-2 * np.pi * cut / SR); y = np.empty_like(x); z = 0.0
    for i, v in enumerate(x): z = (1 - a) * v + a * z; y[i] = z
    return y

# ---- 楽器（すべて合成） ----
def pizz(f, dur, v=.6):
    """ピチカート（弦をはじく）: Karplus-Strong"""
    n = int(dur * SR); p = max(2, int(SR / f)); buf = np.random.default_rng(int(f)).uniform(-1, 1, p)
    out = np.empty(n); idx = 0
    for i in range(n):
        out[i] = buf[idx]; nxt = (idx + 1) % p; buf[idx] = .996 * .5 * (buf[idx] + buf[nxt]); idx = nxt
    return v * out * env(n, .002, .25, 0, .03)
def bassoon(f, dur, v=.5):
    """ファゴットっぽいリード（とぼけた音）: のこぎり波を少しこもらせて、ゆれを付ける"""
    tt = t_(dur); vib = 1 + .006 * np.sin(2 * np.pi * 5.2 * tt) * np.clip(tt / .15, 0, 1)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    x = sum((1 / k) * np.sin(k * ph) * (1.0 if k % 2 else .55) for k in range(1, 9))
    return v * .35 * x * env(len(tt), .02, 9, .85, .05)
def clar(f, dur, v=.5):
    """クラリネット（奇数の倍音）"""
    tt = t_(dur); ph = 2 * np.pi * f * tt
    x = sum((1 / k) * np.sin(k * ph) for k in (1, 3, 5, 7, 9))
    return v * .4 * x * env(len(tt), .015, 9, .8, .04)
def marimba(f, dur, v=.6):
    tt = t_(dur); x = np.sin(2 * np.pi * f * tt) + .25 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt * 30)
    return v * x * env(len(tt), .001, .22, 0, .02)
def tuba(f, dur, v=.6):
    tt = t_(dur); ph = 2 * np.pi * f * tt
    x = np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(3 * ph)
    return v * .5 * x * env(len(tt), .01, .18, .3, .03)
def whistle(f, dur, v=.4):
    tt = t_(dur); vib = 1 + .01 * np.sin(2 * np.pi * 6 * tt)
    return v * np.sin(2 * np.pi * f * np.cumsum(vib) / SR) * env(len(tt), .03, 9, .9, .05)
def block(v=.5):
    """ウッドブロック（コッ）"""
    tt = t_(.06); return v * np.sin(2 * np.pi * 1700 * tt) * np.exp(-tt * 90)
def shaker(v=.15):
    tt = t_(.07); return v * np.random.default_rng(3).uniform(-1, 1, len(tt)) * np.exp(-tt * 60)
def boing(v=.3):
    """ときどき入る「ぼよん」（下がる音）"""
    tt = t_(.35); f = 330 * np.exp(-tt * 3)
    return v * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(tt), .005, .2, 0, .05)

def put(buf, x, at):
    i = int(at * SR); j = min(len(buf), i + len(x))
    if i < len(buf): buf[i:j] += x[:j - i]

def seq(buf, inst, notes, bpm, t0=0.0, v=.5, gate=.8):
    """notes: [(音名 or None, 拍数), …]"""
    b = 60 / bpm; t = t0
    for n, beats in notes:
        if n: put(buf, inst(hz(n), beats * b * gate, v), t)
        t += beats * b
    return t

def song_a(sec):
    """A: とぼけた行進（ファゴット＋チューバのブンチャッ・ピチカートの合いの手）。D minor・104"""
    bpm = 104; b = 60 / bpm; buf = np.zeros(int(sec * SR))
    mel = [("D4", .5), ("E4", .5), ("F4", .5), ("E4", .5), ("D4", .5), ("C#4", .5), ("D4", 1),
           ("A3", .5), (None, .5), ("A3", .5), ("Bb3", .5), ("A3", .5), ("G#3", .5), ("A3", 1),
           ("D4", .5), ("F4", .5), ("A4", .5), ("G#4", .5), ("A4", .5), ("F4", .5), ("D4", .5), (None, .5),
           ("E4", .5), ("C#4", .5), ("A3", .5), ("C#4", .25), ("D4", .75), (None, 1)]
    bar = 4 * b; t = 0.0
    while t < sec:
        seq(buf, bassoon, mel, bpm, t, .55, .7)
        for k in range(16):      # ブンチャッ
            r = ["D2", "A2"][k % 2] if (k // 4) % 2 == 0 else ["A1", "E2"][k % 2]
            if k % 2 == 0: put(buf, tuba(hz(r), b * .45, .55), t + k * b)
            else: put(buf, pizz(hz(["F3", "A3"][(k // 4) % 2]), b * .4, .35), t + k * b)
        for k in range(32): put(buf, shaker(.08 if k % 2 else .12), t + k * b / 2)
        put(buf, boing(.22), t + 4 * bar - b)
        t += 4 * bar
    return buf

def song_b(sec):
    """B: 忍び足のピチカート（ぬき足さし足の低音＋クラリネットの返事＋ウッドブロック）。C minor・96"""
    bpm = 96; b = 60 / bpm; buf = np.zeros(int(sec * SR))
    walk = ["C3", "Eb3", "G3", "F#3", "G3", None, "C3", None, "Ab2", "C3", "Eb3", "D3", "Eb3", None, "G2", None]
    ans = [(None, 4), ("G4", .5), ("Ab4", .5), ("G4", .5), ("F#4", .5), ("G4", 1), (None, 1),
           (None, 4), ("Eb4", .5), ("D4", .5), ("Eb4", .5), ("F4", .5), ("G4", .25), ("C5", .75), (None, 1)]
    t = 0.0
    while t < sec:
        tt = t
        for k, n in enumerate(walk * 2):
            if n: put(buf, pizz(hz(n), b * .9, .55), tt + k * b)
        seq(buf, clar, ans, bpm, t, .45, .75)
        for k in range(16):
            if k % 4 == 3: put(buf, block(.35), t + k * b + b / 2)
        t += 16 * b
    return buf

def song_c(sec):
    """C: マリンバのくすぐり（3連のマリンバ＋口笛のメロディ・ときどき半音ずれる）。F major・112"""
    bpm = 112; b = 60 / bpm; buf = np.zeros(int(sec * SR))
    arp = [["F4", "A4", "C5"], ["E4", "G4", "Bb4"], ["D4", "F4", "A4"], ["Db4", "F4", "Ab4"]]
    mel = [("C5", 1), ("A4", .5), ("F4", .5), ("G4", .5), ("Ab4", .5), ("A4", 1),
           ("Bb4", .5), ("A4", .5), ("G4", .5), ("E4", .5), ("F4", 1.5), (None, .5),
           ("C5", .5), ("Db5", .5), ("C5", .5), ("A4", .5), ("Bb4", .5), ("G4", .5), ("A4", 1),
           ("F4", .5), ("E4", .5), ("Eb4", .5), ("D4", .5), ("C4", 1), (None, 1)]
    t = 0.0
    while t < sec:
        for bar, ch in enumerate(arp):
            for k in range(12): put(buf, marimba(hz(ch[k % 3]), b / 3 * .9, .32 if k % 3 else .42), t + bar * 4 * b + k * b / 3)
            put(buf, pizz(hz(ch[0].replace("4", "2")), b * 1.5, .6), t + bar * 4 * b)
            put(buf, pizz(hz(ch[2].replace("4", "2").replace("5", "3")), b * 1.5, .5), t + bar * 4 * b + 2 * b)
        seq(buf, whistle, mel, bpm, t, .3, .85)
        t += 16 * b
    return buf

def master(x, peak=.8):
    x = lp(x, 9000) if len(x) < SR * 2 else x
    x = x / (np.abs(x).max() + 1e-9) * peak
    f = int(.02 * SR); x[:f] *= np.linspace(0, 1, f); x[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))
    return x

def save(path, x):
    y = (np.clip(x, -1, 1) * 32000).astype(np.int16)
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())

if __name__ == "__main__":
    out = sys.argv[1]; sec = float(sys.argv[2]) if len(sys.argv) > 2 else 24
    os.makedirs(out, exist_ok=True)
    for k, f in (("a", song_a), ("b", song_b), ("c", song_c)):
        save(os.path.join(out, f"bgm_{k}.wav"), master(f(sec))); print("ok", k)

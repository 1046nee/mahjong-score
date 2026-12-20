# -*- coding: utf-8 -*-
"""出身地マップ v3 の町のカットを全部書き出す（chizu_v3_clip.py がつなぐ）。1つの町を1回ずつ scene.py で組んで写す。
  python tools/b3d/towns_render.py <出力> [--size 1080x1920] [--samples 64] [--fps 30] [--every 1] [--towns sumida,kamakura] [--roster <名簿>]
  --every 6 → 6コマに1枚（30コマ毎秒の5コマ毎秒。試しの書き出し。つなぐときは手前のコマをくり返す）
  すでにある絵は描き直さない（とちゅうで止めても、もう一度動かせば続きから）。町の組み立てに1〜2分かかる
Poly Haven の素材は PH_CACHE（既定は ./.polyhaven）に取ってくる（公開リポジトリには入れない）。名簿は素材リポジトリ（非公開）の 3d/roster.json
"""
import argparse, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TOWNS = ["tomakomai", "katagami", "sendai", "joso", "hitachi", "toride", "tokorozawa", "saitama", "kawagoe", "matsudo", "katsuura", "adachi", "sumida", "setagaya",
         "katsushika", "nerima", "suginami", "machida", "musashino", "kawasaki", "kamakura", "yokohama", "chigasaki", "shibata", "nagaoka", "takaoka", "matsumoto",
         "chino", "nagano", "obama", "komaki", "tahara", "toyohashi", "omihachiman", "toyonaka", "kobe", "sanda", "sasebo"]
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--size", default="1080x1920"); ap.add_argument("--samples", default="64"); ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--sec", type=float, default=2.4); ap.add_argument("--every", type=int, default=1); ap.add_argument("--towns", default=""); ap.add_argument("--roster", default=os.path.join(HERE, "..", "..", "..", "majasco-assets", "3d", "roster.json"))
ap.add_argument("--gktex", default=""); ap.add_argument("--python", default=sys.executable)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
for t in (a.towns.split(",") if a.towns else TOWNS):
    fr = [f for f in range(0, int(a.sec * a.fps), a.every) if not os.path.exists(os.path.join(a.out, f"{t}_c0_f{f:04d}.png"))]
    if not fr: print("済み", t); continue
    env = dict(os.environ, CZ_TOWNTEST=t, CZ_CAM="0"); env.setdefault("PH_CACHE", os.path.join(os.getcwd(), ".polyhaven"))
    cmd = [a.python, os.path.join(HERE, "scene.py"), "--scene", "chizu", "--roster", a.roster, "--seats", "p05,p13,p26,p37", "--size", a.size, "--samples", a.samples,
           "--fps", str(a.fps), "--out", a.out, "--frames", ",".join(map(str, fr))] + (["--gktex", a.gktex] if a.gktex else [])
    print("町", t, len(fr), "コマ", flush=True)
    r = subprocess.run(cmd, env=env, cwd=HERE, capture_output=True, text=True)
    if r.returncode or "FRAME" not in r.stdout: print("失敗", t, (r.stdout + r.stderr)[-1500:])

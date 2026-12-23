# -*- coding: utf-8 -*-
"""3Dの人が手に持つスマホの、正面の絵を作る。形は docs/image-tools.md「スマホの枠」（jansoucut_clip.py の phone() をそのまま使う＝2Dのスマホと同じ形になる）。
  python3.13 tools/b3d/sumaho_tex.py <出力.png> <画面.png>[:左,上,右,下] [上の帯の色]
できた絵は、素材リポジトリの 3d/sumaho/ に置く（sumaho3d.py が、--roster と同じ所の sumaho/ から読む）"""
import ast, os, sys
from PIL import Image, ImageDraw
SC = {}
_t = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jansoucut_clip.py"), encoding="utf-8").read()); _t.body = [x for x in _t.body if isinstance(x, ast.FunctionDef) and x.name == "phone"]; exec(compile(_t, "jansoucut_clip.py", "exec"))
def make(out, png, box=None, bc=None, w=480):
    im = Image.open(png).convert("RGB"); im = im.crop(box) if box else im; p = phone(im, w, bc=bc); bg = Image.new("RGB", p.size, (31, 42, 40)); bg.paste(p, (0, 0), p); bg.save(out, optimize=True); print(out, bg.size, os.path.getsize(out) // 1024, "KB")
if __name__ == "__main__":
    f, _, b = sys.argv[2].partition(":"); make(sys.argv[1], f, tuple(int(v) for v in b.split(",")) if b else None, tuple(int(sys.argv[3][k:k + 2], 16) for k in (1, 3, 5)) if len(sys.argv) > 3 else None)

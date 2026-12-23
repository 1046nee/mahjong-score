# -*- coding: utf-8 -*-
"""3Dの文字に使う書体を作り直す: 線の重なりを消し、使う字だけにする。重なったままだと、Blender で「第」「麻」「集」などの細かい所が黒くつぶれる（2026-12-23）。
  pip install fonttools skia-pathops → python tools/b3d/font_clean.py <元の書体.ttf> <出力.ttf>      （出力を CZ_FONT に渡す）
字は、tools/b3d の .py と docs の .md に出てくる物＋ひらがな・カタカナ・英数字。台本に新しい漢字を足したら、作り直す
"""
import glob, os, sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
MJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); src, out = sys.argv[1:3]
txt = "".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(MJ, "tools", "b3d", "*.py")) + glob.glob(os.path.join(MJ, "docs", "*.md"))) + "".join(chr(c) for c in [*range(0x20, 0x7f), *range(0x3041, 0x30ff)]) + "、。・「」『』（）！？ー〜％＋−×"
f = TTFont(src, recalcBBoxes=False); f["glyf"]; BB = {t: {k: getattr(f[t], k) for k in ks} for t, ks in (("head", ("xMin", "yMin", "xMax", "yMax")), ("hhea", ("ascent", "descent", "lineGap")), ("OS/2", ("sTypoAscender", "sTypoDescender", "usWinAscent", "usWinDescent")))}      # Blender は、字の大きさを書体全体の寸法から決める。字を減らして寸法が変わると、看板の字がはみ出すので、元の値を保つ
o = subset.Options(); o.layout_features = []; o.notdef_outline = True; s = subset.Subsetter(o); s.populate(text="".join(sorted(set(txt)))); s.subset(f); removeOverlaps(f, removeHinting=True, ignoreErrors=True); [setattr(f[t], k, v) for t, d in BB.items() for k, v in d.items()]; f.save(out); print("ok", len(f.getGlyphOrder()), "字")

# -*- coding: utf-8 -*-
"""**同じ形が並んだ物（ベルトのしま・歯車の歯・円盤のふち）が速く流れる時の、ちらつきを消す**
1コマに半分ずつずれると、1コマおきに明るい・暗いが入れかわって見える（video_check.py の「震え」が見つける）。
1つ前と1つ後のコマは似ているのに、今のコマだけちがう所だけを、前後のコマと半分ずつ混ぜる。ほかの所は、さわらない。描き直しはいらない。
"""
import numpy as np
from PIL import Image, ImageFilter
def keshi(im, mae, ato, z=1.):
    """im＝今のコマ・mae／ato＝1つ前と1つ後のコマ（同じ大きさ）・z＝効かせる割合（場面の端で0にすると、急に変わらない）"""
    if z <= 0: return im
    W, H = im.size; q = lambda x: np.asarray(x.convert("RGB")).astype(np.float32); X, Y, Z = q(mae), q(im), q(ato)
    def bl(D): return np.asarray(Image.fromarray(np.clip(D.max(2) * 2, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BOX).filter(ImageFilter.GaussianBlur(4))).astype(np.float32) / 2
    n_, f_ = np.minimum(bl(abs(Y - X)), bl(abs(Y - Z))), bl(abs(Z - X)); w = np.clip((n_ - 1.2) / 2.0, 0, 1) * np.clip((1.05 - f_ / (n_ + 1e-3)) / .35, 0, 1); w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)).astype(np.float32)[..., None] / 255 * z
    return Image.fromarray(np.clip(Y * (1 - w) + (Y * .5 + (X + Z) * .25) * w + .5, 0, 255).astype(np.uint8)).convert("RGBA")

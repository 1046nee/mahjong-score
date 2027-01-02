# -*- coding: utf-8 -*-
"""動画の表紙（サムネ）と、始めの題の案を、実際の3Dの絵にのせて作る（2027-01-02 ユーザーの指定「サムネと最初のタイトルがキーになる」）。
形: 2段の題。上＝小さい1行（何の話か・だれの話か）、下＝大きい1行（強い言葉）。数字か、いちばん大事な言葉だけ黄色。題の板は1枚（上の3割か、下の3割。顔や大事な物をかくさない方）
  python3.13 tools/b3d/samune.py <案.json> <出すフォルダ>      # 案.json = [{"id","s","b","k","src","pos","zoom":[cx,cy,倍率]}]"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920; GR, YL = (13, 66, 78), (255, 222, 92); F = os.environ["CZ_FONT"]
font = lambda z: ImageFont.truetype(F, int(z)); tw = lambda s, z: font(z).getlength(s)
def make(c, out):
    im = Image.open(c["src"]).convert("RGB"); cx, cy, k = c.get("zoom") or (.5, .5, 1); w, h = im.size; h2 = min(h, w * 16 / 9); w2 = h2 * 9 / 16; w2, h2 = w2 / k, h2 / k; x0 = min(max(0, cx * w - w2 / 2), w - w2); y0 = min(max(0, cy * h - h2 / 2), h - h2); im = im.crop((int(x0), int(y0), int(x0 + w2), int(y0 + h2))).resize((W, H), Image.LANCZOS)
    s, b, key = c["s"], c["b"], c.get("k", ""); zb = 148
    while tw(b, zb) > 800: zb -= 2
    zs = min(74, zb * .62)
    while tw(s, zs) > 780: zs -= 2
    pw = max(tw(b, zb), tw(s, zs)) + 96; ph = zs * 1.25 + zb * 1.22 + 62; y = c["y"] if "y" in c else dict(up=330, down=1330)[c.get("pos", "up")]; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(ov); x = (W - pw) / 2
    g.rounded_rectangle((x + 4, y + 12, x + pw + 4, y + ph + 12), 34, fill=(0, 0, 0, 90)); g.rounded_rectangle((x, y, x + pw, y + ph), 34, fill=(*GR, 255), outline=(255, 255, 255, 255), width=7); im = Image.alpha_composite(im.convert("RGBA"), ov); d = ImageDraw.Draw(im)
    d.text((W / 2, y + 30 + zs * .62), s, font=font(zs), fill=(255, 255, 255), anchor="mm"); yb = y + 32 + zs * 1.25 + zb * .58; xx = (W - tw(b, zb)) / 2; parts = [b] if not key or key not in b else [b[:b.index(key)], key, b[b.index(key) + len(key):]]
    for p in parts: d.text((xx, yb), p, font=font(zb), fill=YL if p == key and key else (255, 255, 255), anchor="lm"); xx += tw(p, zb)
    if c.get("ita"):      # 題の板だけの、すき通った絵（できた動画の始めに、あとからのせる用。ffmpeg の overlay）
        o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((x - 3, y - 3, x + pw + 3, y + ph + 3), 37, fill=255); o.paste(im, (0, 0), m); o.save(os.path.join(out, c["id"] + "_ita.png"))
    im = im.convert("RGB"); (im if c.get("big") else im.resize((540, 960), Image.LANCZOS)).save(os.path.join(out, c["id"] + ".jpg"), quality=90 if c.get("big") else 84)
if __name__ == "__main__":
    L = json.load(open(sys.argv[1], encoding="utf-8")); os.makedirs(sys.argv[2], exist_ok=True); [make(c, sys.argv[2]) for c in L]; print(len(L), "枚")

# -*- coding: utf-8 -*-
"""「麻雀牌の、変遷150年」の、この動画だけの所（daihon_clip.py が読む）。絵は paihen3d.py（物）と paihen_hito.py（人）。
画面の上の表と札は出さない（2027-01-01 ユーザーの指定）。何番目の困りごとか・年は、声と字幕。進み具合は、一萬の材料そのもの"""
borrow("hen_kit.py", {"kawaru_yori", "nendai", "temae"})
NEN = ((0, "もとは、紙の札"), (.55, "骨と竹"), (1.10, "樹脂"), (1.65, "磁石入り")); DT0, DT1 = 1.35, 2.40; NK = 1.93
OKU = {"骨": (150, -60), "竹": (-170, 120), "節が、2本": (250, -150), "同じ、2本": (190, -190), "真珠と、同じ材料": (270, -60), "一萬は、どれ？": (0, -230), "赤と赤": (330, 0), "青と赤": (330, 0), "表向き": (0, -250), "逆さま": (70, -110), "まん中": (70, -150), "2ミリ（絵は大きく）": (-20, -380), "磁石が、上にある": (0, -420)}; HYOUJI = {"真珠と、同じ材料": "真珠の材料", "磁石が、上にある": "磁石が、反対側にある"}      # 名札の置き場（指す所からの、横と縦のずれ）
def gamen(u): n = META["in_n"]; j = int((u - DT0) / .12); return "in_pick4" if j < 0 else f"in_t{j:02d}" if j < n else "in_filled" if u < DT1 else "rank"
def nafuda2(im, A):
    """物の名札。指す所に小さい点、そこから短い線で、物の外に置いた札へ"""
    for tx, (x, y, a) in (A.get("fuda3d") or {}).items():
        a = min(1, max(0, a)); tx = tx.split("\u200b")[0]
        if a <= .02: continue
        px, py = x * W, y * H; dx, dy = OKU.get(tx, (0, -150)); tx = HYOUJI.get(tx, tx); e = tw(tx, 50) / 2 + 24; cx = min(max(px + dx, SAFE[0] + e), SAFE[2] - e); cy = py + dy; L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); al = int(255 * a); d.line((px, py, cx, cy), fill=(16, 22, 34, al), width=11); d.line((px, py, cx, cy), fill=(255, 255, 255, al), width=6); d.ellipse((px - 12, py - 12, px + 12, py + 12), fill=(255, 255, 255, al), outline=(16, 22, 34, al), width=4); im.alpha_composite(L); plate(im, cx, cy, 2 * e, 80, INK, int(245 * a), 16); ctext(im, cx, cy - 2, tx, 50, (*WHITE, al))
def OVER(im, k, u, d, A, s):
    if k == "hensen": kawaru_yori(im, u, NEN, .07); nendai(im, u, d, "麻雀牌の、変遷150年", NEN); return True
    if k == "deji": temae(im, gamen(u), u, .10, 452, None, 842)
    if k == "nokoru" and u > NK + .15: title(im, "合計は、合ってる？", u - NK - .15, OR, 84, 430)
    nafuda2(im, A); return False
def CUES():
    a = at_; c = [FO.cue(0.0, "紙", -14)] + [FO.cue(a("hensen") + x, "牌", -3) for x, _ in NEN[1:]] + [FO.cue(a("op") + .20, "牌", 2), FO.cue(a("kami") + .15, "紙", 1), FO.cue(a("kami") + 1.55, "牌", 1)]
    c += [FO.cue(a("kami_ng") + .98 + .23 * i, "紙", -4) for i in range(4)] + [FO.cue(a("kami_ng") + 2.52, "紙", 1), FO.cue(a("hone") + 2.78, "牌", 4)] + [FO.cue(a("hone") + 3.0 + .26 * i, "鉛筆", -6) for i in range(3)] + [FO.cue(a("hone") + 4.30, "牌", 4)] + [FO.cue(a("hone_ng") + x, "牌", -4) for x in (.48, 1.34, 3.40)]
    c += [FO.cue(a("jushi") + 2.56, "ドン", -2), FO.cue(a("jushi") + 3.86, "牌", 2), FO.cue(a("jushi_gi") + .88, "牌", 0), FO.cue(a("ura_ng") + 1.0, "牌", -2), FO.cue(a("ura_ng") + 2.04, "倒牌", -4)]
    c += [FO.cue(a("jishaku") + 1.96, "牌", -4), FO.cue(a("jishaku") + 2.57, "牌", 6), FO.cue(a("jishaku_gi") + 2.62, "牌", 5)] + [FO.cue(a("jishaku_gi") + 2.80 + x, "牌", -3) for x in (.46, .72, 1.10)] + [FO.cue(a("ue_ng") + x, "牌", -3) for x in (2.05, 2.35, 2.65)]
    c += [FO.cue(a("ue") + .9, "牌", -4), FO.cue(a("ue") + 2.5, "ピッ", -6), FO.cue(a("ue_gi") + 1.05, "ピッ", -6), FO.cue(a("ue_gi") + 2.36, "牌", 0), FO.cue(a("ue_gi") + 3.2, "ピッ", -4)] + [FO.cue(a("matome") + .55 + .42 * i, "牌", -5) for i in range(3)] + [FO.cue(a("matome") + 1.97, "牌", 5), FO.cue(a("matome") + 2.30, "牌", 3)]
    c += [FO.cue(a("nokoru") + NK + .15, "紙", -3)] + [FO.cue(a("deji") + DT0 + .12 * j, "タップ", -4) for j in range(META["in_n"] + 1)] + [FO.cue(a("deji") + DT1, "ピッ", 3)]
    return c
SUBY = {"matome": "上"}      # 手前の牌（骨と竹・青い背）をかくさない
ACTION = ("hensen", "op", "kami", "kami_ng", "hone", "hone_ng", "jushi", "jushi_gi", "ura_ng", "jishaku", "jishaku_gi", "ue_ng", "ue", "ue_gi", "matome", "deji")

# -*- coding: utf-8 -*-
"""「世界の麻雀を、1周」の、この動画だけの所（daihon_clip.py が読む）。絵は sekai_hito.py。
**上に、7か所の何番目かを、いつも1行で出す**（2027-01-02 ユーザーの指定。「3/7・旗・名前・7つの丸」）。世界麻雀の所は、第何回・年・町・優勝した国の札
牌の横の名札（日本 26mm など）は、3Dの場所を .json の _fd から読んで出す（sekai_hito.py の FD）"""
TEXD = os.environ.get("SEKAI_TEX") or os.path.join(os.path.dirname(os.environ.get("PH_CACHE", "/tmp/x")), "sekai", "tex"); _HT = {}
BASHO = dict(hk=("hk", "香港", .96), tw=("tw", "台湾", .50), sc=("cn", "四川", .45), vn=("vn", "ベトナム", .45), us=("us", "アメリカ", .60), cn=("cn", "中国公式", .60), jp=("jp", "日本", .45)); JUN = tuple(BASHO)      # 旗・名前・着く秒
def hata_(c, h):
    if (c, h) not in _HT: f = os.path.join(TEXD, f"hata_{c}.png"); p = Image.open(f if os.path.exists(f) else os.path.join(TEXD, f"wrc_{c}.png")).convert("RGBA"); _HT[c, h] = p.resize((int(h * p.width / p.height), h), Image.LANCZOS)
    return _HT[c, h]
def basho(im, k, u):
    """**7か所の何番目か**を、香港〜日本の間、いつも同じ所に出す（2027-01-02 ユーザーの指定）: 「3/7」・旗・名前・7つの丸（通った所に色）。移動の間は、着くまで前の番号"""
    n = JUN.index(k[:2]); t0 = BASHO[k][2] if k in BASHO else -9
    if u < t0 and n: n -= 1; q = 1.0; h = 0.0
    else: q = ease(u / .25) if k == "hk" else 1.0; h = max(0, 1 - (u - t0) / .30) if u >= t0 else 0
    if q <= .02: return
    c, na, _ = BASHO[JUN[n]]; A = lambda v: int(v * q); y = 340 - 30 * (1 - q); x0 = SAFE[0] + 8; W_ = SAFE[2] - SAFE[0] - 16; plate(im, x0 + W_ / 2, y, W_, 90, INK, A(236), 20); z = 54 + 14 * h; ctext(im, x0 + 72, y - 2, f"{n + 1}/7", int(z), (255, 222, 92, A(255))); p = hata_(c, 52).copy(); p.putalpha(p.getchannel("A").point(lambda v: int(v * q))); xf = x0 + 142; im.alpha_composite(p, (int(xf), int(y - 26))); d = ImageDraw.Draw(im); d.rectangle((xf - 1, y - 27, xf + p.width, y + 26), outline=(255, 255, 255, A(200)), width=2); z = 46; ctext(im, xf + p.width + 20 + tw(na, z) / 2, y - 2, na, z, (*WHITE, A(255)))
    for i in range(7): x = x0 + W_ - 38 - (6 - i) * 37; r = 12 + (4 + 6 * h if i == n else 0); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 222, 92, A(255)) if i == n else (86, 196, 150, A(255)) if i < n else None, outline=None if i <= n else (255, 255, 255, A(150)), width=3)
IRO = {"〇": (20, 128, 86), "×": RED, "d": INK, "k": (214, 112, 20)}
def nafuda_(im, A):
    """3Dの物の、すぐ下・すぐ上の名札。_fd＝[字, x, y, 大きさ, 色, 濃さ, 上下のずらし(px)]"""
    for tx, x, y, z, c, a, dy in A.get("_fd") or []:
        if a <= .03: continue
        w = tw(tx, z) + 34; px = max(SAFE[0] + w / 2, min((SAFE[2] if y * H + dy < 1000 else BTN[0]) - w / 2, x * W)); py = y * H + dy; plate(im, px, py, w, z + 26, IRO[c], int(238 * a), 14); ctext(im, px, py - 2, tx, z, (*WHITE, int(255 * a)))
def tou_(im, A):
    """塔の名前（下。となりとつながらないように、2段に互いちがい）と枚数（旗の上）"""
    for g, (na, n, x, y0, y1, a) in enumerate(A.get("_tou") or []):
        px = x * W; yy = y0 * H + 5 + 35 * (g % 2); z = 29; ctext(im, px, yy, na, z, (*WHITE, 255)) if a > .5 else None
        if a > .03: q = min(1, a); ctext(im, px, y1 * H - 30, str(int(n * min(1, a))), 47, (255, 226, 122, int(255 * q)))
borrow("hen_kit.py", {"temae"})
KAI = (("第1回", "2014年 パリ", (("優勝", "jp", "日本"),), "23の国と地域・120人"), ("第2回", "2017年 ラスベガス", (("優勝", "jp", "日本"),), "25の国と地域・224人"), ("第3回", "2022年 ウィーン", (("優勝", "jp", "日本"),), "33の国と地域・152人"), ("第4回", "2025年 東京", (("個人戦の優勝", "jp", "日本"), ("国別チーム戦の優勝", "pt/es", "ポルトガル／スペイン")), None))      # 優勝＝その回の優勝した人の国（元は docs/video-ideas.md「9」。4回とも日本・2025年の国別チーム戦はポルトガルとスペインの合同）
def retsu(im, x, y, L, q):
    """左から、字と旗をならべる。L＝[(字, 大きさ, 色) か (旗の国の字, 高さ, None)]。x＝まん中"""
    G = [(a, z, c, tw(a, z) if c else hata_(a, z).width) for a, z, c in L]; x -= (sum(g[3] for g in G) + 18 * (len(G) - 1)) / 2
    for a, z, c, w in G:
        if c: ctext(im, x + w / 2, y, a, z, (*c, int(255 * q)))
        else: p = hata_(a, z).copy(); p.putalpha(p.getchannel("A").point(lambda v: int(v * q))); im.alpha_composite(p, (int(x), int(y - z / 2 + 3)))
        x += w + 18
def kaisai(im, kai, na, Y, mo, u, d):
    """世界麻雀の、第何回・年・町・優勝した国・参加した国と人"""
    q = ease(u / .18) * (1 - ease((u - d) / .12)); KI = (255, 222, 92)
    if q <= .02: return
    R = [[(kai, 62, KI), (na, 66, WHITE)]]
    for m, c, n in Y: R += [[(m, 50, KI), (c, 52, None), (n, 62, WHITE)]] if len(Y) == 1 else [[(m, 42, KI)] + [(x, 40, None) for x in c.split("/")] + [(n, 46, WHITE)]] if "/" not in c else [[(m, 42, KI)] + [(x, 40, None) for x in c.split("/")], [(n, 52, WHITE)]]
    if mo: R.append([(mo, 42, (214, 226, 236))])
    R = [[(a, int(z * min(1, 740 / sum((tw(a, z) if c else hata_(a, z).width) + 18 for a, z, c in r))), c) for a, z, c in r] for r in R]; h = 82 * len(R) + 30; c = SAFE[1] + 6 + h / 2; w = max(sum(tw(a, z) if k else hata_(a, z).width for a, z, k in r) + 18 * (len(r) - 1) for r in R) + 76; plate(im, W / 2, c, min(w, SAFE[2] - SAFE[0] - 12), h, INK, int(240 * q), 26)
    for i, r in enumerate(R): retsu(im, W / 2, c - h / 2 + 15 + 41 + 82 * i - 2, r, q)
def OVER(im, k, u, d, A, s):
    if k == "op": daimei(im, "世界の麻雀", "ルールの違い7か所", "7か所", u, z=104, y=290, till=2.40)      # 動画の題は、1コマ目から
    if k[:2] in BASHO: basho(im, k, u)
    if k == "vn2": SUBY[k] = 474 if u < SAYT(k, "皇帝") - .02 else 1330      # 16枚が全部見えるように、はじめの字幕だけ上
    if k == "vn3":      # ジョーカーの「なれる牌」のちがい（2027-01-02 ユーザーの指定）
        a, b, c = SAYT(k, "なれる牌"), SAYT(k, "筒は") - .10, SAYT(k, "總は") - .10; title(im, "ジョーカー＝ほかの牌の代わり" if u < b else "筒（とう）＝筒子だけ" if u < c else "總（そう）＝何でも", u - (.25 if u < b else b if u < c else c), GR, 60 if u < b else 72, 464 if u < b else 474)
    if k == "vn3": A = {**A, "_fd": [[q[0].replace("だけ", "") if q[0].endswith("だけ") else q[0], *q[1:6], q[6] - 1, *q[7:]] for q in A.get("_fd") or []]}      # 札は短く（近づくと、となりの札と重なるため）
    if k == "wrc": title(im, "世界麻雀", u - SAYT(k, "世界麻雀"), (214, 112, 20), 120, 380)
    if k == "wrc2":      # 開催の年・町・参加した国と人（元は docs/video-ideas.md「9」）
        T = [0.0] + [SAYT(k, x) - .22 for x in ("2017年", "2022年", "2025年")]; n = max(j for j in range(4) if u >= T[j]); kaisai(im, *KAI[n], u - T[n] - (.14 if n else .20), T[n + 1] - T[n] + .02 if n < 3 else 99)
    if k == "wrc3": n_ = int(37 * min(1, max(0, (u - .25) / 1.45))); plate(im, W / 2, 1236, 560, 124, INK, 240, 24); ctext(im, W / 2, 1232, f"{n_} の国と地域", 76, (255, 222, 92))
    if k == "wrc4": kaisai(im, "第5回", "2028年 ニューヨーク", (), None, u - .95, 99)
    if k == "share": temae(im, "rank", u, .15, 330, None, 1000)
    if k == "us3": A = {**A, "_fd": [[*q[:6], q[6] + (95 if q[0].startswith("全部で") else 0)] for q in A.get("_fd") or []]}      # 人の口にかからない高さ
    nafuda_(im, A); tou_(im, A) if k == "tou" else None
    return False
SAYT = lambda k, tx: next(x[0] for x in K[k]["say"] if tx in x[2]) - K[k]["t"][0]      # その言葉が始まる秒
def CUES():
    F = lambda k, x, n, g=0: FO.cue(at_(k) + x, n, g); c = [F("op", .03, "ドン", -6)] + [F("op", x + .12, "ドン", -9) for x in (.66, 1.28, 1.90)] + [F("op", 2.54, "シュー", -3)] + [F("op", 2.62 + .15 * i, "ポン", -8) for i in range(0, 6, 2)] + [F("op", 4.02, "ポン", -3)]
    for k, t1, t2 in (("hk", .90, 1.18), ("tw", .42, .70), ("sc", .38, .62), ("vn", .38, .62), ("us", .50, .82), ("cn", .50, .82), ("jp", .38, .62)): c += [F(k, .02, "シュー", -7), F(k, t1, "ポン", -4), F(k, t2, "ブーン", -8)]
    c += [F("hk", .12, "ポン", -3), F("hk", 2.15, "置く", -3), F("hk", 2.35, "置く", -1)] + [F("hk2", .38 + .31 * i, "牌", -5) for i in range(6)] + [F("tw", 1.55 + .18 * i, "牌", -7) for i in range(4)] + [F("tw", 2.95, "牌", 1), F("tw2", .55, "シュー", -6), F("tw2", 1.05, "倒牌", 1), F("tw2", 1.30, "牌", 2)]
    c += [F("sc", 1.90 + .21 * i, "牌", -2) for i in range(4)] + [F("sc2", .30, "倒牌", 2), F("sc2", .50, "拍手", -9)] + [F("sc2", 1.28 + .34 * i, "牌", -4) for i in range(4)] + [F("vn", 1.58, "倒牌", -3), F("vn", 2.0, "牌", -5), F("vn", 2.35, "牌", -5)] + [F("vn2", .10 + .14 * i, "牌", -6) for i in range(5)] + [F("vn2", SAYT("vn2", "皇帝") + .05 + .12 * i, "牌", -7) for i in range(4)] + [F("vn3", .05 + .08 * i, "牌", -6) for i in range(4)] + [F("vn3", SAYT("vn3", "なれる牌") + .18 * i, "タップ", -5) for i in range(4)] + [F("vn3", SAYT("vn3", "筒は") + .25, "牌", 0), F("vn3", SAYT("vn3", "筒は") + .54, "牌", 0), F("vn3", SAYT("vn3", "筒は") + .95, "倒牌", -5), F("vn3", SAYT("vn3", "總は") + .25, "牌", 1), F("vn3", SAYT("vn3", "總は") + .52, "牌", 2)]
    c += [F("us", 1.72 + .2 * i, "牌", -6) for i in range(3)] + [F("us", 2.85, "牌", 0), F("us", 2.98, "牌", 0), F("us", 3.72, "倒牌", -5), F("us2", 1.16, "シュー", -5), F("us2", 1.72, "牌", 1), F("us3", .10, "めくる", 2), F("us3", SAYT("us3", "のっている"), "めくる", 4)] + [F("us3", SAYT("us3", "アガれます") - .28 + .07 * i, "牌", -5) for i in range(7)] + [F("us4", SAYT("us4", "毎年"), "めくる", 2), F("us4", SAYT("us4", "毎年") + .42, "シュー", -6), F("us4", SAYT("us4", "毎年") + .74, "めくる", 3), F("us4", SAYT("us4", "去年の形") + .48, "倒牌", -3)] + [F("cn", 1.78 + .19 * i, "めくる", -4) for i in range(7)] + [F("cn2", .10 + .15 * i, "タップ", 0) for i in range(4)] + [F("cn2", .84, "倒牌", -7)]
    c += [F("jp", 1.52 + .13 * i, "牌", -6) for i in range(6)] + [F("jp", 2.24, "牌", 2), F("jp2", 1.02, "牌", 2), F("jp2", 1.20, "ドン", -7), F("tou", .05, "倒牌", -4)] + [F("tou", SAYT("tou", "108枚") + .10 + .22 * i, "牌", 0) for i in range(5)] + [F("tou", SAYT("tou", "160枚") + .12, "ドン", -4)] + [F("ochi", .10 + .19 * i, "置く", -7) for i in range(4)] + [F("ochi", 1.68, "ポン", -4)]
    w = lambda x: SAYT("wrc2", x) - .30
    c += [F("wrc", .05, "シュー", -4)] + [F("wrc", .95 + .35 * i, "キラ", -6) for i in range(4)] + [F("wrc", SAYT("wrc", "世界麻雀"), "ドン", -4)] + [F("wrc2", x + y, n, g) for x in (0, w("2017年"), w("2022年"), w("2025年")) for y, n, g in ((.02, "シュー", -5), (.44, "ポン", 0))]
    c += [F("wrc3", .25 + .14 * i, "ポン", -6) for i in range(10)] + [F("wrc4", .05, "シュー", -3), F("wrc4", 1.02, "ポン", 2), F("share", .20, "めくる", 0), F("share", SAYT("share", "みんなで"), "拍手", -4)]
    return c
BUB = {("ochi", 0): (.46, -112, 66)}      # 台湾の人（物差しを出している）の頭の上
ACTION = tuple(k for k in K if k != "ap_end")
SUBY = {"vn2": 1330, "vn3": 1330, "tou": 1330}; RUBI = {"皇帝": "こうてい", "后": "きさき", "筒は": "とうは", "筒子": "ぴんず", "總は": "そうは"}      # 牌の名札・国の名前と、字幕の間をあける
NOTEAT["vn"] = 2.2      # 補足は「160枚」と同時に

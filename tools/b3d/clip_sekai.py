# -*- coding: utf-8 -*-
"""「世界の麻雀を、1周」の、この動画だけの所（daihon_clip.py が読む）。絵は sekai_hito.py。
**上に、ならぶ札の表は出さない**（2027-01-01 ユーザーの指定）。進み具合は、地球に立った旗が残っていくことで分かる。上に出すのは、今いる場所の旗と名前の小さい札だけ（主役の上の、あいた所）
牌の横の名札（日本 26mm など）は、3Dの場所を .json の _fd から読んで出す（sekai_hito.py の FD）"""
TEXD = os.environ.get("SEKAI_TEX") or os.path.join(os.path.dirname(os.environ.get("PH_CACHE", "/tmp/x")), "sekai", "tex"); _HT = {}
BASHO = dict(hk=("hk", "香港", .50), tw=("tw", "台湾", .50), sc=("cn", "四川", .45), vn=("vn", "ベトナム", .45), us=("us", "アメリカ", .60), cn=("cn", "中国公式ルール", .60), jp=("jp", "日本", .45))      # 旗・名前・出る秒（場所に着いた場面だけ）
def hata_(c, h):
    if (c, h) not in _HT: p = Image.open(os.path.join(TEXD, f"hata_{c}.png")).convert("RGBA"); _HT[c, h] = p.resize((int(h * p.width / p.height), h), Image.LANCZOS)
    return _HT[c, h]
def basho(im, c, na, u):
    """今いる場所の、旗と名前"""
    q = ease(u / .22)
    if q <= .02: return
    p = hata_(c, 62); z = 50; w = p.width + 26 + tw(na, z) + 56; x0 = SAFE[0] + 6; y = 362 - 40 * (1 - q); plate(im, x0 + w / 2, y, w, 94, INK, int(232 * q), 20); a = p.copy(); a.putalpha(a.getchannel("A").point(lambda v: int(v * q))); d = ImageDraw.Draw(im); im.alpha_composite(a, (int(x0 + 26), int(y - 31))); d.rectangle((x0 + 25, y - 32, x0 + 26 + p.width, y + 31), outline=(255, 255, 255, int(200 * q)), width=2); ctext(im, x0 + 26 + p.width + 24 + tw(na, z) / 2, y - 2, na, z, (*WHITE, int(255 * q)))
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
KAI = (("2014年", "パリ", "23の国と地域・120人"), ("2017年", "ラスベガス", "25の国と地域・224人"), ("2022年", "ウィーン", "33の国と地域・152人"), ("2025年", "東京", "37の国と地域・250人超"))
def kaisai(im, y, na, mo, u, d):
    """世界麻雀の、年・町・参加した国と人"""
    q = ease(u / .18) * (1 - ease((u - d) / .12))
    if q <= .02: return
    w = max(tw(y, 62) + tw(na, 92) + 30, tw(mo, 48)) + 80; h = 220 if mo else 150; c = 385 if mo else 365; plate(im, W / 2, c, w, h, INK, int(240 * q), 26); x = W / 2 - (tw(y, 62) + tw(na, 92) + 30) / 2; yy = c - 38 if mo else c - 2
    ctext(im, x + tw(y, 62) / 2, yy + 8, y, 62, (255, 222, 92, int(255 * q))); ctext(im, x + tw(y, 62) + 30 + tw(na, 92) / 2, yy, na, 92, (*WHITE, int(255 * q))); mo and ctext(im, W / 2, c + 62, mo, 48, (*WHITE, int(255 * q)))
def OVER(im, k, u, d, A, s):
    if k == "op": daimei(im, "世界の麻雀", "ルールの違い7か所", "7か所", u, z=104, y=290, till=2.40)      # 動画の題は、1コマ目から
    if k in BASHO: c, na, t0 = BASHO[k]; basho(im, c, na, u - t0)
    if k == "vn2": SUBY[k] = "上" if u < SAYT(k, "皇帝") - .02 else 1330      # 16枚が全部見えるように、はじめの字幕だけ上
    if k == "vn3":      # ジョーカーの「なれる牌」のちがい（2027-01-02 ユーザーの指定）
        a, b, c = SAYT(k, "なれる牌"), SAYT(k, "筒は") - .10, SAYT(k, "總は") - .10; title(im, "ジョーカー＝ほかの牌の代わり" if u < b else "筒（とう）＝筒子だけ" if u < c else "總（そう）＝何でも", u - (.25 if u < b else b if u < c else c), GR, 60 if u < b else 72, 366)
    if k == "vn3": A = {**A, "_fd": [[q[0].replace("だけ", "") if q[0].endswith("だけ") else q[0], *q[1:6], q[6] - 1, *q[7:]] for q in A.get("_fd") or []]}      # 札は短く（近づくと、となりの札と重なるため）
    if k == "wrc": title(im, "世界麻雀", u - SAYT(k, "世界麻雀"), (214, 112, 20), 120, 380)
    if k == "wrc2":      # 開催の年・町・参加した国と人（元は docs/video-ideas.md「9」）
        T = [0.0] + [SAYT(k, x) - .30 for x in ("2017年", "2022年", "2025年")]; n = max(j for j in range(4) if u >= T[j]); kaisai(im, *KAI[n], u - T[n] - (.30 if n else .35), T[n + 1] - T[n] - .30 if n < 3 else 99)
    if k == "wrc3": n_ = int(37 * min(1, max(0, (u - .25) / 1.45))); plate(im, W / 2, 1236, 560, 124, INK, 240, 24); ctext(im, W / 2, 1232, f"{n_} の国と地域", 76, (255, 222, 92))
    if k == "wrc4": kaisai(im, "次は", "ニューヨーク", "2028年", u - .95, 99)
    if k == "share": temae(im, "rank", u, .15, 330, None, 1000)
    if k == "jp2": A = {**A, "_fd": [[q[0], q[1], q[2], q[3], q[4], q[5], q[6] + (104 if q[0] == "×" else 0)] for q in A.get("_fd") or []]}      # ×は、牌の下（牌をかくさない）
    nafuda_(im, A); tou_(im, A) if k == "tou" else None
    return False
SAYT = lambda k, tx: next(x[0] for x in K[k]["say"] if tx in x[2]) - K[k]["t"][0]      # その言葉が始まる秒
def CUES():
    F = lambda k, x, n, g=0: FO.cue(at_(k) + x, n, g); c = [F("op", .03, "ドン", -6)] + [F("op", x + .12, "ドン", -9) for x in (.66, 1.28, 1.90)] + [F("op", 2.54, "シュー", -3)] + [F("op", 2.62 + .15 * i, "ポン", -8) for i in range(0, 6, 2)] + [F("op", 4.02, "ポン", -3)]
    for k, t1, t2 in (("hk", .44, .74), ("tw", .42, .70), ("sc", .38, .62), ("vn", .38, .62), ("us", .50, .82), ("cn", .50, .82), ("jp", .38, .62)): c += [F(k, .02, "シュー", -7), F(k, t1, "ポン", -4), F(k, t2, "ブーン", -8)]
    c += [F("hk", 2.15, "置く", -3), F("hk", 2.35, "置く", -1)] + [F("hk2", .38 + .31 * i, "牌", -5) for i in range(6)] + [F("tw", 1.55 + .18 * i, "牌", -7) for i in range(4)] + [F("tw", 2.95, "牌", 1), F("tw2", .55, "シュー", -6), F("tw2", 1.05, "倒牌", 1), F("tw2", 1.30, "牌", 2)]
    c += [F("sc", 1.90 + .21 * i, "牌", -2) for i in range(4)] + [F("sc2", .30, "倒牌", 2), F("sc2", .50, "拍手", -9)] + [F("sc2", 1.28 + .34 * i, "牌", -4) for i in range(4)] + [F("vn", 1.58, "倒牌", -3), F("vn", 2.0, "牌", -5), F("vn", 2.35, "牌", -5)] + [F("vn2", .10 + .14 * i, "牌", -6) for i in range(5)] + [F("vn2", SAYT("vn2", "皇帝") + .05 + .12 * i, "牌", -7) for i in range(4)] + [F("vn3", .05 + .08 * i, "牌", -6) for i in range(4)] + [F("vn3", SAYT("vn3", "なれる牌") + .18 * i, "タップ", -5) for i in range(4)] + [F("vn3", SAYT("vn3", "筒は") + .25, "牌", 0), F("vn3", SAYT("vn3", "筒は") + .54, "牌", 0), F("vn3", SAYT("vn3", "筒は") + .95, "倒牌", -5), F("vn3", SAYT("vn3", "總は") + .25, "牌", 1), F("vn3", SAYT("vn3", "總は") + .52, "牌", 2)]
    c += [F("us", 1.72 + .2 * i, "牌", -6) for i in range(3)] + [F("us", 2.85, "牌", 0), F("us", 2.98, "牌", 0), F("us", 3.72, "倒牌", -5), F("us2", 1.16, "シュー", -5), F("us2", 1.72, "牌", 1), F("us3", .10, "めくる", 2), F("us3", SAYT("us3", "のっている"), "めくる", 4)] + [F("us3", SAYT("us3", "アガれます") - .28 + .07 * i, "牌", -5) for i in range(7)] + [F("us4", SAYT("us4", "毎年"), "めくる", 2), F("us4", SAYT("us4", "毎年") + .42, "シュー", -6), F("us4", SAYT("us4", "毎年") + .74, "めくる", 3), F("us4", SAYT("us4", "去年の形") + .48, "倒牌", -3)] + [F("cn", 1.78 + .19 * i, "めくる", -4) for i in range(7)] + [F("cn2", .10 + .15 * i, "タップ", 0) for i in range(4)] + [F("cn2", .84, "倒牌", -7)]
    c += [F("jp", 1.52 + .13 * i, "牌", -6) for i in range(6)] + [F("jp", 2.24, "牌", 2), F("jp2", 1.02, "牌", 2), F("jp2", 1.20, "ドン", -7), F("tou", .05, "倒牌", -4)] + [F("tou", SAYT("tou", "108枚") + .10 + .22 * i, "牌", 0) for i in range(5)] + [F("tou", SAYT("tou", "160枚") + .12, "ドン", -4)] + [F("ochi", .10 + .19 * i, "置く", -7) for i in range(4)] + [F("ochi", 1.68, "ポン", -4)]
    w = lambda x: SAYT("wrc2", x) - .30
    c += [F("wrc", .05, "シュー", -4)] + [F("wrc", .95 + .35 * i, "キラ", -6) for i in range(4)] + [F("wrc", SAYT("wrc", "世界麻雀"), "ドン", -4)] + [F("wrc2", x + y, n, g) for x in (0, w("2017年"), w("2022年"), w("2025年")) for y, n, g in ((.02, "シュー", -5), (.34, "ポン", 0))]
    c += [F("wrc3", .25 + .14 * i, "ポン", -6) for i in range(10)] + [F("wrc4", .05, "シュー", -3), F("wrc4", 1.02, "ポン", 2), F("share", .20, "めくる", 0), F("share", SAYT("share", "みんなで"), "拍手", -4)]
    return c
BUB = {("ochi", 0): (.46, -112, 66)}      # 台湾の人（物差しを出している）の頭の上
ACTION = tuple(k for k in K if k != "ap_end")
SUBY = {"vn2": 1330, "vn3": 1330, "tou": 1330}; RUBI = {"皇帝": "こうてい", "后": "きさき", "筒は": "とうは", "筒子": "ぴんず", "總は": "そうは"}      # 牌の名札・国の名前と、字幕の間をあける
NOTEAT["vn"] = 2.2      # 補足は「160枚」と同時に

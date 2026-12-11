# -*- coding: utf-8 -*-
"""数字で読むMリーグ（Xの連載・1つの数字で1投稿。2026-12-08 ユーザーの依頼「それぞれで投稿を作りたい」）。
人と記録の8枚（09〜16）と、個人タイトルの3枚（t1 移り変わり・t2 4着回避率賞の歴代・t3 2つ以上取った選手）。しくみ・試合の1〜8はユーザーの判断で作らない。
1枚に1つの数字。大きな数字・何の数字か・経緯（年ごと）・図・見どころの順。人とチームはロゴとチームの色の字で。
見た目は全10チームの1枚（mleague_teams_sheet.py）と同じ系統: 薄い緑の地・緑の見出しの左にMリーグのロゴ・右にまじゃすこのロゴ。
数字は記事 blog-mleague-history・blog-mleague-2026（Mリーグ公式・公式X・Wikipedia で確かめたもの）と同じ。2026年12月時点。
ロゴは非公開の素材リポジトリ まじゃすこ素材/x/mleague-teams/src/ から読む。公開サイトには載せない。
出力: まじゃすこ素材/x/mleague-numbers/posts/09.png 〜 16.png・t1〜t3.png（1588×1986・縦4:5）
実行: python tools/mleague_numbers_posts.py [番号…]
"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402
from bust import bust  # noqa: E402


def fc(n, px):      # 3D動画の顔（2026-12-11 ユーザーの希望: Mリーガーの名前には顔を）。名簿にいない人は空
    u = bust(n, face=True)
    if u: return f'<img class="fc" src="{u}" style="width:{px}px;height:{px}px">'
    # 名簿にいない（今季のMリーガーでない）人は、同じ大きさの灰色の人の形（高さをそろえる）
    return f'<svg class="fc" viewBox="0 0 24 24" style="width:{px}px;height:{px}px;background:#E3E9E8"><circle cx="12" cy="9.5" r="4.2" fill="#B4C0BD"/><path d="M4.5 21a7.5 6.5 0 0 1 15 0z" fill="#B4C0BD"/></svg>'
from mleague_numbers_sheet import DR, PI, FU, SA, KO, AB, PH, RA, BX, EJ, SHORT, logo, tc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-numbers", "posts")
SEC = {"しくみ": "#177083", "試合": "#4261AA", "人": "#16804A", "記録": "#A8283A", "タイトル": "#8A6A00", "もしも": "#7B4BA8"}
ORGC = {"連盟": "#16804A", "最高位戦": "#2F5DA8", "協会": "#E07A1F", "RMU": "#7B4BA8"}
ORGN = {"連盟": "日本プロ麻雀連盟", "最高位戦": "最高位戦日本プロ麻雀協会", "協会": "日本プロ麻雀協会", "RMU": "RMU"}
PLAYERS = dict(MT.TEAMS)      # チーム → [(選手, 団体)]（2026-27）
ORDER = [EJ, DR, FU, SA, KO, AB, PH, RA, BX, PI]      # 公式サイトのチーム一覧の並び


def tm(team, h=22):
    return f'<span class="tm">{logo(team, h)}<b style="color:{tc(team)}">{SHORT[team]}</b></span>'


def bars(rows, top, unit="", hi=None, h=150, lab=True):
    """縦の棒。rows = [(下の字, 値, 上の字)]"""
    mx = max(r[1] for r in rows)
    out = []
    for k, r in enumerate(rows):
        x, v, t = r[:3]; nm = r[3] if len(r) > 3 else ""
        on = (hi == k)
        out.append(f'<span class="bc{" on" if on else ""}"><em>{t}</em><i style="height:calc({v / mx * h:.0f}px * var(--k, 1))"></i><small>{x}</small>{f"<u>{nm}</u>" if nm else ""}</span>')
    named = any(len(r) > 3 for r in rows)      # 名前（縦書き）がある棒は、その分だけ下を空ける（上の数字が切れた）
    return f'<div class="bar" style="--bh0:{112 if named else 44}px;--bhh:{h}px">{"".join(out)}</div>'


def logos(teams, h=40):
    return '<div class="lg">' + "".join(f'<span>{logo(t, h)}<b style="color:{tc(t)}">{SHORT[t]}</b></span>' for t in teams) + "</div>"


# ---- 16の投稿 ----
# (区分, 数字, 単位, 見出し, リード, 経緯 [(年, 文)], 図の見出し, 図, 見どころ)
P = []

P.append(("人", "40", "人", "選手（1チーム4人）",
          "1チーム4人×10チーム。全員がどこかのプロ団体に所属するプロ雀士。",
          [("2018-19", "1チーム3人で開幕"), ("2019-20", "男女混成のチームが必須に（3〜4人）"), ("2022-23", "1チーム4人に固定"), ("2026-27", "10チーム・40人")],
          "2026-27の40人", "__roster__",
          "選手は毎年夏の<b>ドラフト会議</b>で、チームがプロ団体の選手を指名して決まる"))

P.append(("人", "20", "人", "日本プロ麻雀連盟の選手",
          "40人のうち半分の20人が日本プロ麻雀連盟。最高位戦日本プロ麻雀協会の14人が続く。",
          [("連盟", "日本プロ麻雀連盟 20人"), ("最高位戦", "最高位戦日本プロ麻雀協会 14人"), ("協会", "日本プロ麻雀協会 5人"), ("RMU", "RMU 1人")],
          "チームごとの所属団体", "__orgs__",
          f"{tm(KO)}と{tm(RA)}は4人とも連盟、{tm(DR)}と{tm(PH)}は4人とも最高位戦"))

P.append(("人", "13", "人", "開幕から同じチームの選手",
          "2018-19の開幕から、移籍せずに同じチームで戦い続けている選手（2026-27）。",
          [("2020-21", "同じ顔ぶれで上位に入れないチームに、選手の入れ替えを義務づける決まり"),
           ("2021-22", f"初めてのチーム間の移籍（滝沢和典 {tm(FU)} → {tm(KO)}）"), ("2026-27", f"朝倉康心が、最初のシーズンにいた{tm(PI)}へ復帰")],
          "13人とチーム", "__orig__",
          f"開幕メンバーが<b>3人</b>残るのは{tm(AB)}と{tm(RA)}"))

P.append(("人", "3", "人", "2026年のドラフトで加入",
          "2026年6月25日のドラフト会議で、3チームが1人ずつ指名。前のシーズンの順位が下のチームから順に指名し、抽選はない。",
          [("10月16日", "尻無濱航が、2026-27シーズン最初の役満（国士無双）"), ("2018-19", f"朝倉康心は最初のシーズンに{tm(PI)}で戦った選手。古巣への復帰")],
          "指名の順番と、入れ替わった選手", "__draft__",
          "先に指名された選手は指名できず、<b>他チームとの抽選もない</b>（公式Xの発表）"))

P.append(("記録", "112,800", "点", "1試合の最高スコア",
          f"2023-24に{tm(DR)}の鈴木たろうが出した。前のシーズンに黒沢咲（{tm(RA)}）が出した112,700点を、100点だけ上回った。",
          [("2021-22", "伊達朱里紗が105,500点。シーズンの最高が初めて10万点をこえた"), ("2022-23", "黒沢咲が112,700点"), ("2023-24", "鈴木たろうが112,800点")],
          "シーズンごとの1試合の最高", bars([("2018-19", 81700, "81,700", "佐々木寿人"), ("2019-20", 94400, "94,400", "魚谷侑未"), ("2020-21", 94000, "94,000", "佐々木寿人"), ("2021-22", 105500, "105,500", "伊達朱里紗"), ("2022-23", 112700, "112,700", "黒沢咲"), ("2023-24", 112800, "112,800", "鈴木たろう"), ("2024-25", 91300, "91,300", "鈴木大介"), ("2025-26", 104700, "104,700", "内川幸太郎")], 0, hi=5, h=110),
          "記録の差は<b>100点棒1本ぶん</b>。25,000点持ちから、1試合で8万点以上ふやした計算"))

P.append(("記録", "+1115.5", "", "チームのレギュラー最高",
          f"レギュラーシーズンのチームの最高ポイント。2024-25に{tm(DR)}が出した。それまでの記録は{tm(PI)}の+887.6（2023-24）。",
          [("2023-24", f"{tm(PI)}が+887.6。そのまま全部1位の完全優勝"), ("2024-25", f"{tm(DR)}が+1115.5でレギュラー1位"), ("2024-25", f"ファイナルは{tm(DR)}3位。優勝は{tm(PH)}")],
          "レギュラーの最高ポイント", "__rec__",
          "ポイントは半分ずつ持ち越すので、<b>大きなリードでも優勝は約束されない</b>"))

P.append(("記録", "−1256.1", "", "チームのレギュラー最低",
          f"レギュラーシーズンのチームの最低ポイント。2021-22の{tm(RA)}。",
          [("2018-19", "萩原聖人・瀬戸熊直樹・黒沢咲で開幕から参戦"), ("2021-22", "レギュラーで−1256.1"), ("2022-23", "翌シーズンにファイナル3位"),
           ("2024-25", "ファイナル4位"), ("2025-26", "ファイナル3位")],
          "雷電のファイナルの成績", "__raiden__",
          "開幕メンバーの3人がそろって残るチーム。<b>初優勝</b>を目指している"))

P.append(("記録", "+614.0", "", "歴代でいちばん高い個人スコア賞",
          f"個人スコア賞（シーズンの個人ポイント1位）の歴代最高。2025-26に{tm(BX)}の下石戟が出した。",
          [("2023-24", f"BEAST Japanext（現 {tm(BX)}）が加入"), ("2025-26", f"下石戟が+614.0で個人スコア賞。{tm(BX)}はファイナル4位")],
          "シーズンごとの個人スコア賞", bars([("2018-19", 476.3, "+476.3", "多井隆晴"), ("2019-20", 451.4, "+451.4", "魚谷侑未"), ("2020-21", 494.1, "+494.1", "佐々木寿人"), ("2021-22", 440.6, "+440.6", "瑞原明奈"), ("2022-23", 320.2, "+320.2", "伊達朱里紗"), ("2023-24", 437.7, "+437.7", "鈴木優"), ("2024-25", 438.6, "+438.6", "醍醐大"), ("2025-26", 614.0, "+614.0", "下石戟")], 0, hi=7, h=110),
          "それまでの最高（佐々木寿人 +494.1・2020-21）を<b>100以上</b>上回った"))


AW = {      # 個人タイトル（Wikipedia「Mリーグ」の個人タイトルの表・公式Xの発表。2026-12-08 に確認）。(選手, その年のチーム, 数字)
    "個人スコア賞": {"18-19": ("多井隆晴", AB, "+476.3"), "19-20": ("魚谷侑未", PH, "+451.4"), "20-21": ("佐々木寿人", KO, "+494.1"), "21-22": ("瑞原明奈", PI, "+440.6"),
                 "22-23": ("伊達朱里紗", KO, "+320.2"), "23-24": ("鈴木優", PI, "+437.7"), "24-25": ("醍醐大", PH, "+438.6"), "25-26": ("下石戟", BX, "+614.0")},
    "4着回避率賞": {"18-19": ("滝沢和典", FU, "90.00%"), "19-20": ("近藤誠一", PH, "95.45%"), "20-21": ("小林剛", PI, "96.77%"), "21-22": ("多井隆晴", AB, "96.00%"),
                 "22-23": ("勝又健志", FU, "91.30%"), "23-24": ("伊達朱里紗", KO, "90.00%"), "24-25": ("日向藍子", AB, "95.00%"), "25-26": ("白鳥翔", AB, "85.71%")},
    "最高スコア賞": {"19-20": ("魚谷侑未", PH, "94,400"), "20-21": ("佐々木寿人", KO, "94,000"), "21-22": ("伊達朱里紗", KO, "105,500"), "22-23": ("黒沢咲", RA, "112,700"),
                 "23-24": ("鈴木たろう", DR, "112,800"), "24-25": ("鈴木大介", BX, "91,300"), "25-26": ("内川幸太郎", FU, "104,700")},
    "平均打点賞": {"18-19": ("茅森早香", PH, "7,873点")},
    "最多トップ賞": {"25-26": ("滝沢和典", KO, "14回")},
}
# もしも、その賞がずっとあったら（2026-12-08 ユーザーの依頼）。Wikipedia の各シーズンのページのレギュラーシーズン個人成績の表（出典は公式の成績）から出した。
# 最多トップは同じ回数なら試合数の少ない人が上（公式の決め方）。平均打点は公式の表と同じく試合数の決まりなしの1位。(選手, チーム, 数字, 補足)
HYP = {
    "最多トップ賞": {"18-19": ("多井隆晴", AB, "11回", "27試合。園田賢・佐々木寿人も11回"), "19-20": ("沢崎誠", SA, "12回", "41試合。2位は白鳥翔の11回"),
                 "20-21": ("佐々木寿人", KO, "13回", "30試合。2位は内川幸太郎の12回"), "21-22": ("勝又健志", FU, "9回", "23試合。5人が9回で並んだ"),
                 "22-23": ("本田朋広", RA, "13回", "28試合。2位は園田賢の12回"), "23-24": ("勝又健志", FU, "12回", "29試合。2位は鈴木優の11回"),
                 "24-25": ("白鳥翔", AB, "13回", "35試合。2位は10回の3人")},
    "平均打点賞": {"19-20": ("魚谷侑未", PH, "8,334点", "27試合"), "20-21": ("近藤誠一", PH, "8,067点", "22試合"), "21-22": ("茅森早香", PH, "8,084点", "26試合"),
                "22-23": ("岡田紗佳", SA, "7,905点", "18試合。20試合以上なら日向藍子"), "23-24": ("瀬戸熊直樹", RA, "7,968点", "24試合"),
                "24-25": ("浅見真紀", DR, "8,258点", "18試合。20試合以上なら萩原聖人"), "25-26": ("HIRO柴田", EJ, "7,380点", "28試合。2位の園田賢と約7点差")},
    "最高スコア賞": {"18-19": ("佐々木寿人", KO, "81,700点", "2019年1月7日")},
}

P.append(("もしも", "15", "回分", "もしも個人タイトルがずっとあったら",
          "途中でなくなった平均打点賞（2019-20〜の7回）、途中からできた最高スコア賞（2018-19の1回）と最多トップ賞（〜2024-25の7回）。15回分の「もしもの受賞者」を、レギュラーシーズンの個人成績から出した。",
          [("平均打点賞", "2018-19だけの賞。2019-20〜2025-26の7回分がもしも"), ("最高スコア賞", "2019-20からの賞。2018-19の1回分がもしも"), ("最多トップ賞", "2025-26からの賞。2018-19〜2024-25の7回分がもしも")],
          "実際の受賞者と、もしもの受賞者", "__ifmatrix__",
          "もしもを入れると、<b>佐々木寿人は2020-21に3冠</b>（個人スコア・最高スコア・最多トップ）"))

# 1枚ごとの追加（縦の長さ・見どころの一覧）。見どころは AW と HYP から確かめたことだけ
EXTRA = {"t1": {"h": 1200}, "m1": {"h": 1400}}

SEASONS = ["18-19", "19-20", "20-21", "21-22", "22-23", "23-24", "24-25", "25-26"]

P.append(("タイトル", "4", "部門", "Mリーグの個人タイトル",
          "2025-26は4部門。最初のシーズンは3部門で、そのうち1つは翌年になくなり、いちばん新しい賞は2025-26に加わった。",
          [("2018-19", "MVP（個人スコア）・平均打点・4着回避率の3部門"), ("2019-20", "平均打点がなくなり、1試合の最高スコアの賞に"), ("2025-26", "最多トップ賞（トップの回数）が加わり4部門に")],
          "シーズンごとの受賞者", "__titles__",
          "開幕からずっとある賞は<b>2つだけ</b>。個人スコア賞（MVP）と4着回避率賞"))

P.append(("タイトル", "8", "人", "4着回避率賞の歴代",
          "開幕からずっとある賞の1つ。4着（ラス）を避けた率がいちばん高い選手に贈られる。8シーズンで8人、2度取った選手はまだいない。",
          [("決め方", "4着にならなかった試合の割合。同じ率なら試合数の多い選手が上"), ("いちばん高い", "小林剛 96.77%（2020-21）"), ("いちばん新しい", "白鳥翔 85.71%（2025-26）")],
          "シーズンごとの受賞者", "__avoid__",
          f"{tm(AB)}の選手が<b>3回</b>（多井隆晴・日向藍子・白鳥翔）"))

P.append(("タイトル", "3", "部門", "伊達朱里紗が取った賞",
          f"個人タイトルを2つ以上取った選手は5人。{tm(KO)}の伊達朱里紗は、3シーズン続けて毎年ちがう賞を受けた。",
          [("2021-22", "最高スコア賞（105,500点）"), ("2022-23", "個人スコア賞（+320.2）"), ("2023-24", "4着回避率賞（90.00%）")],
          "2つ以上の賞を取った5人", "__multi__",
          f"滝沢和典は{tm(FU)}で4着回避率賞、{tm(KO)}に移って最多トップ賞。<b>ちがうチームで2つ</b>"))

# ---- 図 ----
def fig(key):
    if key == "__teams__":
        rows = "".join(f'<div class="tr">{logo(t, 30)}<b style="color:{tc(t)}">{t}</b><small>{MT.INFO[t][1]}</small><em>{MT.INFO[t][2]}</em></div>' for t in sorted(ORDER, key=lambda t: (MT.INFO[t][2], ORDER.index(t))))
        return f'<div class="tl">{rows}</div>'
    if key == "__half__":
        st = [("10", "レギュラーシーズン"), ("6", "セミファイナル"), ("4", "ファイナル"), ("1", "優勝")]
        f = "".join(f'<span class="fs"><b>{n}</b><small>{l}</small></span>' + ('<span class="fa">½</span>' if k < 3 else "") for k, (n, l) in enumerate(st))
        ex = '<div class="ex"><div><small>レギュラーの終わり</small><p>Aチーム <b>+400</b></p><p>Bチーム <b>+100</b></p><em>差 300</em></div><span class="ar">半分に →</span><div><small>セミファイナルの始まり</small><p>Aチーム <b>+200</b></p><p>Bチーム <b>+50</b></p><em>差 150</em></div></div>'
        return f'<div class="flow">{f}</div>{ex}<div class="note">数字は説明のための例</div>'
    if key == "__calc__":
        r = [("1位", "45,000", "+15.0", "+50", "+65.0"), ("2位", "30,000", "±0.0", "+10", "+10.0"), ("3位", "16,000", "−14.0", "−10", "−24.0"), ("4位", "9,000", "−21.0", "−30", "−51.0")]
        body = "".join(f'<tr><th>{a}</th><td>{b}点</td><td>{c}</td><td>{d}</td><td class="t">{e}</td></tr>' for a, b, c, d, e in r)
        return f'<table class="ct"><tr><th></th><th>終わりの点</th><th>30,000点との差</th><th>順位点</th><th>ポイント</th></tr>{body}</table><div class="note">4人のポイントの合計は0になる</div>'
    if key == "__tables__":
        def tb(n): return f'<div class="tb"><b>{n}</b><span>第1試合</span><span>第2試合</span></div>'
        return f'<div class="tbs">{tb("A卓")}{tb("B卓")}<div class="eq">＝ 1日 <b>4</b> 試合</div></div>'
    if key == "__split__":
        p = "".join(f'<div class="pp"><span class="pl"><i style="width:{w}%"></i><u style="left:{20 / 45 * 100:.1f}%"></u></span><small>選手{k + 1}</small></div>' for k, w in enumerate((66.7, 66.7, 66.7, 66.7)))
        return f'<div class="sp"><div class="eq2">120試合 ÷ 4人 ＝ <b>平均30試合</b></div>{p}<div class="note">線の位置が下限の20試合。どの選手も20試合以上に出る（平均は計算の例）</div></div>'
    if key == "__week__":
        d = [("月", 1), ("火", 1), ("水", 0), ("木", 1), ("金", 1), ("土", 0), ("日", 0)]
        return '<div class="wk">' + "".join(f'<span class="{"on" if o else ""}"><b>{w}</b><small>{"19:00" if o else "—"}</small></span>' for w, o in d) + '</div><div class="note">1日2試合。2卓を同時に行う日は1日4試合</div>'
    if key == "__roster__":
        return '<div class="ro">' + "".join(f'<div>{logo(t, 24)}<p><b style="color:{tc(t)}">{SHORT[t]}</b>{"・".join(n for n, _ in PLAYERS[t])}</p></div>' for t in ORDER) + "</div>"
    if key == "__orgs__":
        cnt = {}
        for t in ORDER:
            for _, o in PLAYERS[t]: cnt[o] = cnt.get(o, 0) + 1
        bar = "".join(f'<i style="flex:{cnt[o]};background:{ORGC[o]}">{cnt[o]}</i>' for o in ORGC)
        leg = "".join(f'<span><i style="background:{c}"></i>{o}</span>' for o, c in ORGC.items())
        rows = "".join(f'<div>{logo(t, 22)}<b style="color:{tc(t)}">{SHORT[t]}</b><span>{"".join(f"<i style=background:{ORGC[o]} title={n}></i>" for n, o in PLAYERS[t])}</span></div>' for t in ORDER)
        return f'<div class="ob">{bar}</div><div class="ol">{leg}</div><div class="og">{rows}</div>'
    if key == "__orig__":
        g = [(AB, "多井隆晴・白鳥翔・松本吉弘"), (RA, "萩原聖人・瀬戸熊直樹・黒沢咲"), (DR, "園田賢・鈴木たろう"), (KO, "佐々木寿人・高宮まり"), (FU, "二階堂亜樹・勝又健志"), (PH, "茅森早香")]
        return '<div class="ro one">' + "".join(f'<div>{logo(t, 26)}<p><b style="color:{tc(t)}">{SHORT[t]}</b>{n}<em>{n.count("・") + 1}人</em></p></div>' for t, n in g) + "</div>"
    if key == "__draft__":
        r = [(1, SA, "尻無濱航", "日本プロ麻雀協会", "渋川難波（契約解除）"), (2, PI, "朝倉康心", "最高位戦日本プロ麻雀協会", "小林剛（契約満了）"), (3, PH, "佐野ひなこ", "最高位戦日本プロ麻雀協会", "浅井堂岐（契約満了）")]
        return '<div class="dr">' + "".join(f'<div><span class="no">{k}</span>{logo(t, 30)}<p><b style="color:{tc(t)}">{SHORT[t]}</b><strong>{n}</strong><small>{o}</small></p><p class="out"><small>チームを離れた選手</small>{x}</p></div>' for k, t, n, o, x in r) + "</div>"
    if key == "__rec__":
        return bars([("Pirates 2023-24", 887.6, "+887.6"), ("ドリブンズ 2024-25", 1115.5, "+1115.5")], 0, hi=1, h=110)
    if key == "__raiden__":
        fin = {"2022-23": 3, "2024-25": 4, "2025-26": 3}
        se = ["2018-19", "2019-20", "2020-21", "2021-22", "2022-23", "2023-24", "2024-25", "2025-26"]
        return '<div class="rk">' + "".join(f'<span class="{"on" if s in fin else ""}"><b>{f"{fin[s]}位" if s in fin else "—"}</b><small>{s}</small></span>' for s in se) + '</div><div class="note">「—」はファイナルに進めなかったシーズン（2021-22がチームの最低の記録）</div>'
    if key == "__ifmatrix__":
        AWS = ("個人スコア賞", "4着回避率賞", "最高スコア賞", "平均打点賞", "最多トップ賞")
        head = "".join(f'<th class="an">{a}{"<small>（MVP）</small>" if a == "個人スコア賞" else ""}</th>' for a in AWS)
        def cell(a, se):
            if se in AW[a]: n, t, v = AW[a][se]; c = ""
            else: n, t, v, _ = HYP[a][se]; c = ' class="hy"'
            return f'<td{c}><span class="tl">{fc(n, 22)}{logo(t, 18)}</span><b>{n}</b><small>{v}</small></td>'
        rows = "".join(f'<tr><th class="se">20{se}</th>{"".join(cell(a, se) for a in AWS)}</tr>' for se in SEASONS)
        return f'<table class="aw"><tr><th></th>{head}</tr>{rows}</table><div class="lgd"><span class="re">実際の受賞</span><span class="hy">もしも（その年は賞がなかった）</span></div><div class="note">もしもはレギュラーシーズンの個人成績（Wikipedia の各シーズンのページ・出典は公式の成績）から。最多トップは同じ回数なら試合数の少ない選手、平均打点は試合数の決まりなしの1位</div>'
    if key == "__titles__":
        AWS = ("個人スコア賞", "4着回避率賞", "最高スコア賞", "平均打点賞", "最多トップ賞")      # 縦にシーズン・横に賞（横に8シーズン並べると字が小さすぎた）
        head = "".join(f'<th class="an">{a}{"<small>（MVP）</small>" if a == "個人スコア賞" else ""}</th>' for a in AWS)
        def cell(a, se):
            if se not in AW[a]: return '<td class="no"></td>'
            n, t, v = AW[a][se]; return f'<td><span class="tl">{fc(n, 22)}{logo(t, 18)}</span><b>{n}</b><small>{v}</small></td>'
        rows = "".join(f'<tr><th class="se">20{se}</th>{"".join(cell(a, se) for a in AWS)}</tr>' for se in SEASONS)
        return f'<table class="aw"><tr><th></th>{head}</tr>{rows}</table><div class="note">空いている所は、その賞がなかったシーズン。数字は受賞したときの記録。ロゴはその年のチーム</div>'
    if key in ("__iftop__", "__ifavg__"):
        a = "最多トップ賞" if key == "__iftop__" else "平均打点賞"
        rows = [(se, *HYP[a][se], True) for se in SEASONS if se in HYP[a]] + [(se, *AW[a][se], "", False) for se in SEASONS if se in AW[a]]
        rows.sort(key=lambda r: r[0])
        body = "".join(f'<div class="{"hy" if h else "re"}"><em>20{se}</em>{logo(t, 26)}<p><b>{n}</b><small>{x if h else "実際の受賞"}</small></p><u>{v}</u><i>{"もしも" if h else "実際"}</i></div>' for se, n, t, v, x, h in rows)
        return f'<div class="ifl">{body}</div><div class="note">もしもの受賞者はレギュラーシーズンの個人成績（Wikipedia の各シーズンのページ・出典は公式の成績）から出したもの</div>'
    if key == "__avoid__":
        r = AW["4着回避率賞"]; pc = lambda v: float(v.rstrip('%')) / 100; mx = max(pc(v) for _, _, v in r.values())
        return '<div class="av">' + "".join(f'<div><em>20{se}</em>{logo(t, 24)}<b>{n}</b><span class="pl"><i style="width:{(pc(v) - .8) / (mx - .8) * 100:.0f}%"></i></span><u>{v}</u></div>' for se, (n, t, v) in r.items()) + '</div><div class="note">棒は 80% からの長さ（差が見やすいように）</div>'
    if key == "__multi__":
        who = {}
        for a, d in AW.items():
            for se, (n, t, v) in d.items(): who.setdefault(n, []).append((se, a, t, v))
        rows = ""
        for n, lst in sorted(((n, l) for n, l in who.items() if len(l) > 1), key=lambda x: (-len(x[1]), x[1][0][0])):
            chips = "".join(f'<span class="ch">{logo(t, 20)}<em>20{se}</em><b>{a}</b></span>' for se, a, t, v in sorted(lst))
            rows += f'<div class="mr{" on" if n == "伊達朱里紗" else ""}"><b class="nm">{n}</b><div>{chips}</div></div>'
        return f'<div class="mu">{rows}</div><div class="note">同じシーズンに2つ取ったのは、2019-20の魚谷侑未と2020-21の佐々木寿人</div>'
    return key


# いつもの投稿の背景（tools/make_sns_v3.py と同じ: 淡い緑の地・濃いめの淡い緑の光の円・✨。2026-12-08 ユーザーの指定）
SPARK = '<svg class="spk" style="{st}" viewBox="0 0 20 20"><path d="M10 0 Q11.8 8.2 20 10 Q11.8 11.8 10 20 Q8.2 11.8 0 10 Q8.2 8.2 10 0Z" fill="{c}"/></svg>'
def BG_DECOR(h):
    return (f'<div class="glow" style="left:-160px;top:{int(h * .18)}px;width:520px;height:520px"></div>'
            f'<div class="glow" style="left:420px;top:{int(h * .55)}px;width:600px;height:600px"></div>'
            + SPARK.format(st="left:760px;top:150px;width:22px", c="#E75620")
            + SPARK.format(st=f"left:8px;top:{int(h * .5)}px;width:16px", c="#177083")
            + SPARK.format(st=f"left:768px;top:{int(h * .8)}px;width:14px", c="#9FC3BD"))


def chip(se, aw, real):
    """賞の札。実際＝金・もしも＝紫の点線"""
    return f'<span class="cp {"re" if real else "hy"}"><em>{se}</em>{aw}<i>{"実際" if real else "もしも"}</i></span>'


def m1_highlights():
    """もしもの見どころ（2026-12-08 ユーザーの指定「文章が単調。読みたくなる感じで、いろいろ織り交ぜて。カラフルに」）。
    数字はすべて AW（実際）と HYP（もしも）から数えたもの"""
    def who(n, t, se, chips, big=""):
        return f'<div class="pp3">{logo(t, 40)}<div><b>{n}</b><small>{se}・{SHORT[t]}</small></div>{f"<strong>{big}</strong>" if big else ""}<p>{chips}</p></div>'
    c1 = (f'<div class="hc span" style="--k:#7B4BA8"><span class="kick">衝撃のもしも</span><h4>1シーズンで<em>3冠</em>が、2人も</h4>'
          f'<div class="two">{who("魚谷侑未", PH, "2019-20", chip("", "個人スコア賞", 1) + chip("", "最高スコア賞", 1) + chip("", "平均打点賞", 0))}'
          f'{who("佐々木寿人", KO, "2020-21", chip("", "個人スコア賞", 1) + chip("", "最高スコア賞", 1) + chip("", "最多トップ賞", 0))}</div>'
          '<p class="lead">どちらも、実際に2冠を取ったシーズン。もしもの賞がもう1つ重なって3冠に</p></div>')
    c2 = (f'<div class="hc" style="--k:#C2185B"><span class="kick">ランキング</span><h4>もしも込みの受賞回数</h4>'
          f'<div class="rk1"><span class="no">1</span>{logo(KO, 34)}<b>佐々木寿人</b><strong>4<small>回</small></strong></div>'
          '<div class="rk2"><span class="no">2</span><b>多井隆晴・魚谷侑未<br>伊達朱里紗・勝又健志</b><strong>3<small>回</small></strong></div>'
          '<p class="lead">佐々木寿人は2018-19の「もしもの最高スコア」も持っている</p></div>')
    c3 = (f'<div class="hc" style="--k:#B7791F"><span class="kick">年表で見る</span><h4>勝又健志は<em>3年で3回</em></h4>'
          f'<div class="tl3">{chip("21-22", "最多トップ", 0)}{chip("22-23", "4着回避率", 1)}{chip("23-24", "最多トップ", 0)}</div>'
          f'<p class="lead">実際の賞は真ん中の1つだけ。{tm(FU)}の「もしもの常連」</p></div>')
    c4 = (f'<div class="hc" style="--k:#16804A"><span class="kick">チームの強み</span><h4>{tm(PH, 26)}は平均打点<em>4年連続</em></h4>'
          '<div class="st4">' + "".join(f'<span class="{"re" if k == 0 else "hy"}"><em>{se}</em><b>{n}</b></span>' for k, (se, n) in enumerate((("18-19", "茅森"), ("19-20", "魚谷"), ("20-21", "近藤"), ("21-22", "茅森")))) + '</div>'
          '<p class="lead">アガるなら大きく。茅森早香は2回目の受賞に</p></div>')
    c5 = ('<div class="hc qa" style="--k:#4261AA"><span class="kick">クイズ</span><h4>Q. もしもの最多トップ、<br>いちばん少ない回数は？</h4>'
          '<p class="ans"><b>A. 9回</b>。2021-22は9回で<em>5人</em>が並ぶ大混戦。試合数のいちばん少ない勝又健志に</p></div>')
    c6 = ('<div class="hc" style="--k:#0E7C86"><span class="kick">実は…</span><h4>伊達朱里紗は、もしもでも<em>3回のまま</em></h4>'
          '<p class="lead">3つとも本物。2021-22から3年続けて、毎年ちがう賞（最高スコア→個人スコア→4着回避率）</p></div>')
    c7 = ('<div class="hc" style="--k:#A8283A"><span class="kick">数字でくらべる</span><h4>いちばん低い「最高スコア」</h4>'
          '<div class="cmp">' + "".join(f'<div><small>{l}</small><span><i style="width:{v / 112800 * 100:.0f}%"></i></span><b>{v:,}</b></div>' for l, v in (("2018-19 もしも 佐々木寿人", 81700), ("ほかの年でいちばん低い 2024-25", 91300), ("歴代最高 2023-24", 112800))) + '</div>'
          '<p class="lead">開幕の年は、10万点どころか9万点にも届かなかった</p></div>')
    c8 = (f'<div class="hc" style="--k:#E07A1F"><span class="kick">2年続けて、ちがう賞</span><h4>近藤誠一と白鳥翔</h4>'
          f'<div class="pair"><p><b>近藤誠一</b>{chip("19-20", "4着回避率", 1)}{chip("20-21", "平均打点", 0)}</p><p><b>白鳥翔</b>{chip("24-25", "最多トップ", 0)}{chip("25-26", "4着回避率", 1)}</p></div></div>')
    c9 = (f'<div class="hc" style="--k:#6A4C93"><span class="kick">開幕の年</span><h4>多井隆晴は2018-19に<em>2冠</em></h4>'
          f'<div class="tl3">{chip("18-19", "個人スコア", 1)}{chip("18-19", "最多トップ", 0)}</div>'
          '<p class="lead">最多トップは11回で3人が並び、試合数のいちばん少ない多井隆晴に</p></div>')
    return f'<div class="hlw"><h3 class="hlh">もしもの見どころ</h3><div class="hlg">{c1}{c2}{c3}{c4}{c5}{c6}{c7}{c8}{c9}</div></div>'


def page_m1():
    """もしも、個人タイトルがずっとあったら（2026-12-08 ユーザーの指定で作り直し）:
    カードの上や左の色の帯はやめる／見せたいところ（受賞者と数字）を大きく／4着回避率は%／見出しは自然な文／下は記事のように詰める"""
    AWS = ("個人スコア賞", "4着回避率賞", "最高スコア賞", "平均打点賞", "最多トップ賞")
    def cell(a, se):
        if se in AW[a]:      # 実際の受賞はチームのいつもの色（全10チームの1枚と同じ: 2色のしまの枠＋薄い地）
            n, t, v = AW[a][se]; c1, c2 = MT.TCOL[t]
            return f'<td class="re" style="--t1:{c1};--t2:{c2};--tg:{MT.TGRAD.get(t, c1)}"><span class="fl">{fc(n, 34)}{logo(t, 22)}</span><b>{n}</b><u>{v}</u></td>'
        n, t, v, _ = HYP[a][se]
        return f'<td class="hy"><span class="fl">{fc(n, 34)}{logo(t, 22)}</span><b>{n}</b><u>{v}</u></td>'
    head = "".join(f"<th>{a.replace('賞', '')}</th>" for a in AWS)
    rows = "".join(f'<tr><th class="se">20{se}<small>シーズン</small></th>{"".join(cell(a, se) for a in AWS)}</tr>' for se in SEASONS)
    def it(c, h, body): return f'<div class="it" style="--k:{c}"><h4>{h}</h4><p>{body}</p></div>'
    B = lambda x: f'<b class="bn">{x}</b>'
    items = [
        it("#7B4BA8", f"1シーズンで3冠が{B('2人')}", "実際の個人スコア・最高スコアに、2019-20の魚谷侑未は<em>平均打点</em>、2020-21の佐々木寿人は<em>最多トップ</em>が加わる。"),
        it("#C2185B", f"いちばん多いのは佐々木寿人の{B('4回')}", "2018-19の最高スコア（81,700点）もついてくる。3回で並ぶのは多井隆晴・魚谷侑未・伊達朱里紗・勝又健志。"),
        it("#B7791F", f"勝又健志は{B('3年続けて')}受賞", "2021-22と2023-24に<em>最多トップ</em>。間の2022-23は実際の4着回避率賞。"),
        it("#16804A", f"平均打点はフェニックスが{B('4年連続')}", "茅森→魚谷→近藤→茅森。茅森早香は2回目の受賞になる。"),
        it("#4261AA", f"2021-22は最多トップ{B('9回')}で5人", "勝又健志・滝沢和典・沢崎誠・松ヶ瀬隆弥・鈴木たろう。試合数のいちばん少ない勝又が取る。"),
        it("#0E7C86", f"伊達朱里紗は{B('3回')}のまま", "もしもを入れても増えない。2021-22から3年続けて、毎年ちがう賞を実際に取った。"),
        it("#A8283A", f"開幕の年の最高スコアは{B('81,700点')}", "ほかの年はどれも91,300点以上。歴代最高は鈴木たろうの112,800点（2023-24）。"),
        it("#E07A1F", f"2年続けて別の賞を取った{B('2人')}", "近藤誠一は4着回避率→平均打点。白鳥翔は最多トップ→4着回避率。"),
        it("#6A4C93", f"多井隆晴は開幕の年に{B('2冠')}", "個人スコア賞に最多トップが加わる。11回の3人から、試合数の差で多井に。"),
        it("#177083", f"2025-26の最多トップも{B('14回で3人')}", "実際の初代は滝沢和典。永井孝典・下石戟と並び、試合数で決まった。"),
    ]
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=block" rel="stylesheet">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 14px 18px 30px; position: relative; font-feature-settings: "palt"; }}
.glow {{ position: absolute; border-radius: 50%; background: #D8EEE3; z-index: 0; }} .spk {{ position: absolute; z-index: 0; }}
body > *:not(.glow):not(.spk):not(footer) {{ position: relative; z-index: 1; }}
header {{ display: flex; align-items: center; background: #177083; color: #fff; border-radius: 8px; padding: 8px 14px; }}
header .ml {{ flex: none; background: #fff; border-radius: 8px; width: 62px; height: 52px; display: flex; align-items: center; justify-content: center; margin-right: 12px; }} header .ml img {{ max-height: 44px; max-width: 54px; display: block; }}
header h1 {{ flex: 1; font-size: 26px; font-weight: 900; line-height: 1.2; }} header h1 small {{ display: block; font-size: 13px; font-weight: 700; color: #DDF0EC; }}
{LOGO_CSS}
.mi {{ display: inline-flex; align-items: center; justify-content: center; flex: none; }} .mi img {{ max-height: 100%; max-width: 100%; display: block; }}
.lead {{ font-size: 14px; font-weight: 700; color: #33403D; line-height: 1.6; margin: 10px 4px 8px; }} .lead b {{ color: #7B4BA8; }}
table {{ width: 100%; border-collapse: separate; border-spacing: 4px; table-layout: fixed; background: #fff; border-radius: 12px; padding: 6px; }}
th {{ font-size: 14px; font-weight: 900; color: #33403D; padding: 4px 0; }} th.se {{ width: 66px; font-size: 16px; color: #177083; text-align: left; padding-left: 4px; line-height: 1.2; }} th.se small {{ display: block; font-size: 11px; color: #4F5C5A; }}
td {{ text-align: center; border-radius: 8px; padding: 6px 2px 5px; }} td.re {{ border: 4px solid transparent; background: linear-gradient(135deg, color-mix(in srgb, var(--tg) 16%, #fff) 0%, #fff 60%) padding-box, repeating-linear-gradient(135deg, var(--t1) 0 9px, var(--t2) 9px 18px) border-box; padding: 4px 1px 3px; }} td.hy {{ background: #F1EAFA; border: 2px dashed #8E63C2; }}
td .mi {{ margin: 0 auto 2px; }} td b {{ display: block; font-size: 16.5px; font-weight: 900; white-space: nowrap; letter-spacing: -.03em; line-height: 1.25; }}
td u {{ display: block; text-decoration: none; font-size: 16px; font-weight: 900; color: #33403D; line-height: 1.2; }} td.re b {{ color: color-mix(in srgb, var(--t1) 55%, #1F2A28); }} td.hy b {{ color: #4A2A7A; }} td.hy u {{ color: #7B4BA8; }}
.lgd {{ display: flex; gap: 16px; justify-content: center; margin: 6px 0 2px; font-size: 12.5px; font-weight: 800; }} .lgd span::before {{ content: ""; display: inline-block; width: 18px; height: 13px; border-radius: 3px; margin-right: 4px; vertical-align: -2px; }} .lgd .re::before {{ border: 3px solid transparent; background: linear-gradient(#fff, #fff) padding-box, repeating-linear-gradient(135deg, #D7262E 0 4px, #1F1F1F 4px 8px) border-box; }} .lgd .hy::before {{ background: #F1EAFA; border: 1.5px dashed #8E63C2; }}
.art {{ background: #fff; border-radius: 12px; padding: 12px 16px 10px; margin-top: 10px; }}
.art h3 {{ font-size: 19px; font-weight: 900; margin-bottom: 6px; }}
.its {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0 18px; }}
.it {{ padding: 7px 0 8px; border-top: 1px solid #E3ECEA; }} .it:nth-child(-n+2) {{ border-top: 0; }}
/* キャッチーな見た目（2026-12-11）: 表は太い紫の枠＋しま模様、表から見えることは塗った見出しの帯＋1つずつ色の札 */
table {{ border: 4px solid #7B4BA8; background: repeating-linear-gradient(135deg, #F6F1FB 0 9px, #FFFFFF 9px 18px); }}
.art {{ border: 4px solid #177083; padding: 0 12px 10px; overflow: hidden; background: repeating-linear-gradient(135deg, #EAF4F1 0 9px, #F7FBFA 9px 18px); }}
.art h3 {{ margin: 0 -12px 8px; padding: 5px 14px 6px; background: #177083; color: #fff; }}
.its {{ gap: 7px; }} .it {{ border: 2.5px solid var(--k) !important; border-radius: 10px; background: #fff; padding: 6px 10px 7px; }}
.it h4 {{ font-size: 16px; font-weight: 900; line-height: 1.35; }} .it .bn {{ color: var(--k); font-size: 22px; }}
.it p {{ font-size: 12.5px; font-weight: 700; color: #4F5C5A; line-height: 1.55; margin-top: 2px; text-wrap: pretty; }} .lead, .src {{ text-wrap: pretty; }}      /* 最後の1〜2字だけ次の行に落ちないように */ .it p em {{ font-style: normal; font-weight: 900; color: #7B4BA8; }}
.src {{ font-size: 10.5px; font-weight: 700; color: #6B7A77; margin-top: 6px; line-height: 1.5; }}
footer {{ position: absolute; left: 18px; right: 18px; bottom: 9px; display: flex; justify-content: space-between; font-size: 10.5px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
img.fc, svg.fc {{ border-radius: 50%; background: #fff; object-fit: cover; display: block; flex: none; box-shadow: 0 0 0 1.5px rgba(0,0,0,.08); }} .fl {{ display: flex; align-items: center; justify-content: center; gap: 3px; margin-bottom: 2px; }} .tl {{ gap: 2px; align-items: center; }}
</style></head><body>
{BG_DECOR(1400)}
<header><span class="ml">{MT.logo("mleague", "M")}</span><h1>もしも、個人タイトルがずっとあったら<small>Mリーグ 2018-19〜2025-26 の受賞者</small></h1>{logo_html()}</header>
<p class="lead">平均打点賞は2018-19だけ、最高スコア賞は2019-20から、最多トップ賞は2025-26から。<b>もし全部の賞が毎年あったら</b>、だれが取っていたのか。</p>
<table><tr><th></th>{head}</tr>{rows}</table>
<div class="lgd"><span class="re">実際の受賞（チームの色）</span><span class="hy">もしも（その年は賞がなかった）</span></div>
<div class="art"><h3>表から見えること</h3><div class="its">{"".join(items)}</div>
<p class="src">もしもは、レギュラーシーズンの個人成績（Wikipedia の各シーズンのページ・出典は公式の成績）から出した。最多トップは同じ回数なら試合数の少ない選手、平均打点は試合数の決まりなしの1位。2026年12月時点。</p></div>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>Mリーグ公式の発表などをもとに作成</span></footer>
<script>document.fonts.ready.then(() => {{ document.body.dataset.fit = 1; document.body.dataset.zoom = "1"; }});</script>
</body></html>"""


def page(i):
    ex = EXTRA.get(NAMES[i], {}); PH_ = ex.get("h", 993)
    pts = "".join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in ex.get("pts", []))
    sec, num, unit, head, lead, story, fh, fg, point = P[i]
    col = SEC[sec]
    st = "".join(f'<li><em>{y}</em><span>{t}</span></li>' for y, t in story)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=block" rel="stylesheet">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }} html {{ overflow: hidden; }}      /* 背景の光の円が横にはみ出して、画像の幅が広がった */
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #E6F1EC; padding: 14px 22px 34px; height: {PH_}px; overflow: hidden; position: relative; font-feature-settings: "palt"; display: flex; flex-direction: column; gap: 10px; --c: {col}; }}
.glow {{ position: absolute; border-radius: 50%; background: #D8EEE3; z-index: 0; }} .spk {{ position: absolute; z-index: 0; }}
body > *:not(.glow):not(.spk) {{ position: relative; z-index: 1; }} footer {{ position: absolute !important; }}
header {{ display: flex; align-items: center; justify-content: space-between; background: #177083; color: #fff; border-radius: 8px; padding: 8px 14px; }}
header .ml {{ flex: none; background: #fff; border-radius: 8px; width: 62px; height: 52px; display: flex; align-items: center; justify-content: center; margin-right: 12px; }} header .ml img {{ max-height: 44px; max-width: 54px; display: block; }}
header h1 {{ flex: 1; font-size: 22px; font-weight: 900; line-height: 1.15; }} header h1 small {{ display: block; font-size: 12px; font-weight: 700; color: #DDF0EC; margin-top: 3px; }}
header h1 i {{ font-style: normal; display: inline-block; background: #fff; color: #177083; border-radius: 12px; font-size: 13px; padding: 1px 10px; margin-left: 8px; vertical-align: 3px; }}
{LOGO_CSS}
.mi {{ display: inline-flex; align-items: center; justify-content: center; flex: none; }} .mi img {{ max-height: 100%; max-width: 100%; display: block; }}
.tm {{ display: inline-flex; align-items: center; gap: 2px; vertical-align: -5px; white-space: nowrap; }} .tm b {{ font-weight: 900; }}
.hero {{ background: #fff; border-radius: 12px; border-left: 10px solid var(--c); padding: 14px 18px; display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 18px; align-items: center; box-shadow: 0 1px 2px rgba(0,0,0,.06); }}
.num {{ white-space: nowrap; color: var(--c); line-height: 1; text-align: center; min-width: 150px; }}
.num b {{ font-size: 84px; font-weight: 900; letter-spacing: -.04em; }} .num small {{ font-size: 26px; font-weight: 900; margin-left: 2px; }}
.chip {{ display: inline-block; background: var(--c); color: #fff; font-size: 12px; font-weight: 900; border-radius: 10px; padding: 1px 10px; }}
.hero h2 {{ font-size: 28px; font-weight: 900; line-height: 1.3; margin-top: 4px; }}
.hero p {{ font-size: 16px; font-weight: 700; color: #33403D; line-height: 1.65; margin-top: 6px; }}
.box {{ background: #fff; border-radius: 12px; padding: 12px 16px; box-shadow: 0 1px 2px rgba(0,0,0,.06); }}
.box h3 {{ font-size: 17px; font-weight: 900; color: var(--c); margin-bottom: 8px; display: flex; align-items: center; gap: 8px; }}
.box h3::after {{ content: ""; flex: 1; height: 2px; background: var(--c); opacity: .25; }}
ul.st {{ list-style: none; position: relative; }}
ul.st li {{ display: grid; grid-template-columns: 100px minmax(0, 1fr); gap: 10px; align-items: baseline; padding: 5px 0; font-size: 16px; font-weight: 700; line-height: 1.6; border-top: 1px dashed #DCE7E4; }} ul.st li:first-child {{ border-top: 0; }}
ul.st em {{ font-style: normal; font-weight: 900; color: var(--c); font-size: 15px; white-space: nowrap; }}
.fig {{ flex: 1; min-height: 0; display: flex; flex-direction: column; }} .fig .in {{ flex: 1; min-height: 0; display: flex; flex-direction: column; justify-content: center; align-items: center; overflow: hidden; }} .fz {{ width: 100%; }}
.note {{ font-size: 11px; font-weight: 700; color: #6B7A77; margin-top: 6px; text-align: center; }}
.pt {{ border: 2px solid #E25A1C; border-radius: 10px; padding: 10px 14px; font-size: 17px; font-weight: 700; line-height: 1.6; background: #FFF5EF; }} .pt b {{ color: #E25A1C; }} .pt .lb {{ font-weight: 900; color: #E25A1C; margin-right: 6px; }}
footer {{ position: absolute; left: 22px; right: 22px; bottom: 10px; display: flex; justify-content: space-between; font-size: 10.5px; color: #8A9A97; }} footer b {{ color: #177083; font-weight: 900; }}
/* 図 */
.bar {{ display: flex; align-items: flex-end; justify-content: center; gap: 10px; height: calc(var(--bh0) + var(--bhh) * var(--k, 1)); }}
.fz * {{ flex-shrink: 0; }} .tb span, .tb b, .wk b, .wk small, .rk b, .rk small, .eq, .eq2, .fs small, .bc small, .bc em {{ white-space: nowrap; }}
.bc {{ display: flex; flex-direction: column; align-items: center; justify-content: flex-end; min-width: 58px; height: 100%; }}
.bc i {{ display: block; width: 34px; background: color-mix(in srgb, var(--c) 35%, #fff); border-radius: 4px 4px 0 0; }} .bc.on i {{ background: var(--c); }}
.bc em {{ font-style: normal; font-size: 12px; font-weight: 900; color: #33403D; margin-bottom: 2px; white-space: nowrap; }} .bc.on em {{ color: var(--c); font-size: 14px; }}
.bc small {{ font-size: 11px; font-weight: 700; color: #6B7A77; margin-top: 3px; white-space: nowrap; }} .bc u {{ text-decoration: none; font-size: 10.5px; font-weight: 900; color: #33403D; writing-mode: vertical-rl; margin-top: 3px; letter-spacing: .05em; height: 62px; }} .bc.on u {{ color: var(--c); }}
.lg {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 10px 18px; }} .lg span {{ display: flex; flex-direction: column; align-items: center; gap: 3px; width: 112px; }} .lg b {{ font-size: 13px; font-weight: 900; }}
.tl {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4px 16px; }}
.tr {{ display: grid; grid-template-columns: 40px minmax(0, 1fr) auto; grid-template-rows: auto auto; column-gap: 6px; align-items: center; padding: 3px 0; border-top: 1px solid #E3ECEA; }}
.tr .mi {{ grid-row: span 2; }} .tr b {{ font-size: 13px; font-weight: 900; white-space: nowrap; }} .tr small {{ font-size: 11px; font-weight: 700; color: #6B7A77; grid-column: 2; }} .tr em {{ font-style: normal; font-size: 11.5px; font-weight: 900; color: #177083; grid-row: 1 / span 2; grid-column: 3; }}
.flow {{ display: flex; align-items: center; justify-content: center; gap: 6px; }}
.fs {{ display: flex; flex-direction: column; align-items: center; background: #E4F3EC; border-radius: 8px; padding: 4px 12px; }} .fs b {{ font-size: 28px; font-weight: 900; color: #177083; line-height: 1.1; }} .fs small {{ font-size: 11px; font-weight: 800; color: #4F5C5A; white-space: nowrap; }}
.fa {{ font-size: 20px; font-weight: 900; color: #E25A1C; }}
.ex {{ display: flex; align-items: center; justify-content: center; gap: 14px; margin-top: 12px; }} .ex > div {{ border: 1.5px solid #CFDDDA; border-radius: 8px; padding: 6px 14px; font-size: 13px; font-weight: 700; }}
.ex small {{ display: block; font-size: 11px; color: #6B7A77; font-weight: 800; }} .ex b {{ font-weight: 900; }} .ex em {{ display: block; font-style: normal; font-weight: 900; color: #E25A1C; }} .ar {{ font-weight: 900; color: #177083; font-size: 14px; }}
table.aw {{ width: 100%; border-collapse: separate; border-spacing: 3px; table-layout: fixed; }} .aw th {{ font-size: 11px; font-weight: 900; color: #4F5C5A; }} .aw th.an {{ font-size: 12px; color: var(--c); line-height: 1.2; vertical-align: bottom; }} .aw th.an small {{ display: block; font-size: 10px; color: #6B7A77; }} .aw th.se {{ width: 62px; font-size: 12px; color: var(--c); text-align: left; }}
.aw td {{ background: #FBF6E6; border: 1.5px solid #E8DDB8; border-radius: 6px; padding: 4px 3px; text-align: center; }} .aw td .tl {{ display: flex; justify-content: center; margin-bottom: 1px; }} .aw td b {{ display: block; font-size: 12.5px; font-weight: 900; white-space: nowrap; letter-spacing: -.03em; }} .aw td small {{ display: block; font-size: 10px; font-weight: 800; color: #6B7A77; }} .aw td.no {{ background: repeating-linear-gradient(135deg, #F1F4F3 0 6px, #E6ECEA 6px 12px); border-color: transparent; }}
.aw td.hy {{ background: #F3EEFA; border: 2px dashed #9B7BC4; }} .aw td.hy b {{ color: #5B3A8A; }}
.lgd {{ display: flex; justify-content: center; gap: 16px; margin-top: 6px; font-size: 11.5px; font-weight: 800; }} .lgd span::before {{ content: ""; display: inline-block; width: 16px; height: 12px; border-radius: 3px; margin-right: 4px; vertical-align: -1px; }} .lgd .re::before {{ background: #FBF6E6; border: 1.5px solid #D9C88E; }} .lgd .hy::before {{ background: #F3EEFA; border: 1.5px dashed #9B7BC4; }}
.ifl > div {{ display: grid; grid-template-columns: 62px 36px minmax(0, 1fr) 76px 46px; align-items: center; gap: 6px; padding: 5px 6px; border-radius: 8px; margin-bottom: 4px; }}
.ifl .hy {{ background: #F3EEFA; border: 1.5px dashed #9B7BC4; }} .ifl .re {{ background: #FBF6E6; border: 1.5px solid #D9C88E; }}
.ifl em {{ font-style: normal; font-size: 12px; font-weight: 900; color: var(--c); white-space: nowrap; }} .ifl p b {{ display: block; font-size: 15px; font-weight: 900; white-space: nowrap; }} .ifl p small {{ display: block; font-size: 10.5px; font-weight: 700; color: #6B7A77; white-space: nowrap; }}
.ifl u {{ text-decoration: none; font-size: 15px; font-weight: 900; text-align: right; white-space: nowrap; }} .ifl i {{ font-style: normal; font-size: 10.5px; font-weight: 900; text-align: center; border-radius: 9px; padding: 1px 0; color: #fff; background: #7B4BA8; }} .ifl .re i {{ background: #B7791F; }}
.av > div {{ display: grid; grid-template-columns: 52px 34px 92px minmax(0, 1fr) 52px; align-items: center; gap: 6px; border-top: 1px solid #E3ECEA; padding: 4px 0; }} .av em {{ font-style: normal; font-size: 12px; font-weight: 900; color: var(--c); }} .av b {{ font-size: 14px; font-weight: 900; white-space: nowrap; }} .av u {{ text-decoration: none; font-size: 14px; font-weight: 900; text-align: right; }}
.mu {{ display: flex; flex-direction: column; gap: 6px; }} .mr {{ display: grid; grid-template-columns: 100px minmax(0, 1fr); align-items: center; gap: 8px; border-top: 1px solid #E3ECEA; padding: 5px 0; }} .mr.on {{ background: #FBF6E6; border-radius: 8px; padding: 6px; }} .mr .nm {{ font-size: 15px; font-weight: 900; white-space: nowrap; }} .mr > div {{ display: flex; flex-wrap: wrap; gap: 4px 6px; }}
.ch {{ display: inline-flex; align-items: center; gap: 4px; border: 1.5px solid #E3D3A0; border-radius: 14px; padding: 1px 9px 1px 4px; background: #fff; white-space: nowrap; }} .ch em {{ font-style: normal; font-size: 11px; font-weight: 900; color: var(--c); }} .ch b {{ font-size: 12px; font-weight: 900; }}
/* もしもの見どころ（いろいろな形・カードごとに色） */
.hlh {{ font-size: 20px; font-weight: 900; color: #7B4BA8; margin: 2px 0 8px; display: flex; align-items: center; gap: 8px; }} .hlh::after {{ content: ""; flex: 1; height: 3px; border-radius: 2px; background: linear-gradient(90deg, #7B4BA8, #C2185B, #B7791F, #16804A, #4261AA); }}
.hlg {{ display: grid; grid-template-columns: 1fr 1fr; gap: 9px; }}
.hc {{ background: #fff; border-radius: 14px; padding: 10px 13px 11px; border: 3px solid var(--k); box-shadow: 0 1px 3px rgba(0,0,0,.07); background-image: repeating-linear-gradient(135deg, color-mix(in srgb, var(--k) 10%, #fff) 0 8px, color-mix(in srgb, var(--k) 4%, #fff) 8px 16px); }} .hc.span {{ grid-column: span 2; }}
.hc .kick {{ display: inline-block; background: var(--k); color: #fff; font-size: 11px; font-weight: 900; border-radius: 10px; padding: 1px 10px; }}
.hc h4 {{ font-size: 18px; font-weight: 900; line-height: 1.35; margin: 4px 0 6px; }} .hc h4 em {{ font-style: normal; color: var(--k); font-size: 1.25em; }}
.hc .lead {{ font-size: 12.5px; font-weight: 700; color: #33403D; line-height: 1.55; margin-top: 6px; }}
.cp {{ display: inline-flex; align-items: center; gap: 4px; border-radius: 14px; padding: 2px 9px; font-size: 12px; font-weight: 900; margin: 2px 3px 2px 0; white-space: nowrap; }}
.cp.re {{ background: #FBF1D3; border: 1.5px solid #D4A017; color: #6B4E00; }} .cp.hy {{ background: #F3EEFA; border: 1.5px dashed #7B4BA8; color: #5B3A8A; }}
.cp em {{ font-style: normal; font-size: 11px; opacity: .8; }} .cp em:empty {{ display: none; }} .cp i {{ font-style: normal; font-size: 10px; color: #fff; border-radius: 8px; padding: 0 6px; }} .cp.re i {{ background: #B7791F; }} .cp.hy i {{ background: #7B4BA8; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }} .pp3 {{ display: grid; grid-template-columns: 50px minmax(0, 1fr); align-items: center; gap: 4px 8px; background: #FAF7FD; border-radius: 10px; padding: 7px 9px; }}
.pp3 b {{ display: block; font-size: 18px; font-weight: 900; }} .pp3 small {{ font-size: 11.5px; font-weight: 800; color: #6B7A77; }} .pp3 p {{ grid-column: span 2; }}
.rk1, .rk2 {{ display: grid; grid-template-columns: 28px auto minmax(0, 1fr) auto; align-items: center; gap: 8px; padding: 5px 0; }} .rk2 {{ grid-template-columns: 28px minmax(0, 1fr) auto; border-top: 1px dashed #E6D3E0; }}
.rk1 .no, .rk2 .no {{ width: 26px; height: 26px; border-radius: 50%; color: #fff; font-weight: 900; display: flex; align-items: center; justify-content: center; }} .rk1 .no {{ background: #D4A017; }} .rk2 .no {{ background: #8A9AA6; }}
.rk1 b {{ font-size: 19px; font-weight: 900; }} .rk2 b {{ font-size: 12.5px; font-weight: 900; line-height: 1.4; }} .rk1 strong, .rk2 strong {{ font-size: 30px; font-weight: 900; color: var(--k); line-height: 1; }} .rk2 strong {{ font-size: 22px; color: #6B7A77; }} .rk1 small, .rk2 small {{ font-size: 13px; }}
.tl3 {{ display: flex; flex-wrap: wrap; align-items: center; gap: 2px; }} .tl3 .cp + .cp::before {{ content: none; }}
.st4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; }} .st4 span {{ border-radius: 8px; padding: 4px 0; text-align: center; }} .st4 .re {{ background: #FBF1D3; border: 1.5px solid #D4A017; }} .st4 .hy {{ background: #F3EEFA; border: 1.5px dashed #7B4BA8; }}
.st4 em {{ display: block; font-style: normal; font-size: 10.5px; font-weight: 900; color: #6B7A77; }} .st4 b {{ font-size: 15px; font-weight: 900; }}
.qa .ans {{ font-size: 13.5px; font-weight: 700; line-height: 1.6; background: color-mix(in srgb, var(--k) 10%, #fff); border-radius: 8px; padding: 6px 10px; }} .qa .ans b {{ color: var(--k); font-size: 18px; }} .qa .ans em {{ font-style: normal; font-weight: 900; color: var(--k); }}
.cmp div {{ display: grid; grid-template-columns: minmax(0, 1fr); gap: 1px; margin-bottom: 4px; }} .cmp small {{ font-size: 11px; font-weight: 800; color: #4F5C5A; }} .cmp span {{ display: block; height: 12px; background: #F4E9EB; border-radius: 6px; overflow: hidden; }} .cmp i {{ display: block; height: 100%; background: var(--k); border-radius: 6px; }} .cmp div:not(:first-child) i {{ opacity: .45; }}
.cmp b {{ font-size: 13px; font-weight: 900; justify-self: end; margin-top: -30px; }}
.pair p {{ display: flex; flex-wrap: wrap; align-items: center; gap: 2px; margin-bottom: 5px; }} .pair p b {{ font-size: 15px; font-weight: 900; width: 76px; }}
.ps ul {{ list-style: none; display: grid; grid-template-columns: 1fr 1fr; gap: 6px 14px; }} .ps li {{ border-left: 4px solid var(--c); padding: 1px 0 1px 8px; }} .ps li b {{ display: block; font-size: 14px; font-weight: 900; color: var(--c); }} .ps li > span {{ display: block; font-size: 12.5px; font-weight: 700; line-height: 1.5; color: #33403D; }}
table.ct {{ width: 100%; border-collapse: collapse; font-size: 14px; font-weight: 700; text-align: center; }} .ct th {{ font-size: 12px; color: #4F5C5A; font-weight: 900; padding: 4px; }} .ct td {{ padding: 6px 4px; border-top: 1px solid #E3ECEA; }} .ct tr th:first-child {{ color: var(--c); font-size: 14px; }} .ct td.t {{ font-weight: 900; color: var(--c); font-size: 16px; }}
.tbs {{ display: flex; align-items: center; justify-content: center; gap: 14px; }} .tb {{ border: 2px solid var(--c); border-radius: 10px; padding: 8px 18px; display: flex; flex-direction: column; align-items: center; gap: 4px; }} .tb b {{ font-size: 18px; font-weight: 900; color: var(--c); }} .tb span {{ font-size: 13px; font-weight: 800; background: color-mix(in srgb, var(--c) 12%, #fff); border-radius: 6px; padding: 2px 12px; }}
.eq {{ font-size: 18px; font-weight: 900; }} .eq b {{ font-size: 34px; color: var(--c); }}
.sp {{ display: flex; flex-direction: column; gap: 6px; }} .eq2 {{ text-align: center; font-size: 18px; font-weight: 900; }} .eq2 b {{ color: var(--c); }}
.pp {{ display: grid; grid-template-columns: minmax(0, 1fr) 52px; align-items: center; gap: 8px; }} .pp small {{ font-size: 12px; font-weight: 800; color: #4F5C5A; }}
.pl {{ position: relative; height: 14px; background: #EDF2F1; border-radius: 7px; }} .pl i {{ position: absolute; left: 0; top: 0; bottom: 0; background: color-mix(in srgb, var(--c) 45%, #fff); border-radius: 7px; }} .pl u {{ position: absolute; top: -4px; bottom: -4px; width: 3px; background: #E25A1C; }}
.wk {{ display: flex; justify-content: center; gap: 8px; }} .wk span {{ width: 58px; border-radius: 10px; border: 2px solid #DCE7E4; padding: 16px 0 12px; display: flex; flex-direction: column; align-items: center; }} .wk span.on {{ border-color: var(--c); background: color-mix(in srgb, var(--c) 10%, #fff); }}
.wk b {{ font-size: 26px; font-weight: 900; color: #8A9A97; }} .wk .on b {{ color: var(--c); }} .wk small {{ font-size: 12px; font-weight: 800; color: #8A9A97; }} .wk .on small {{ color: #1F2A28; }}
.ro {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4px 14px; }} .ro.one {{ grid-template-columns: 1fr 1fr; }}
.ro div {{ display: flex; align-items: center; gap: 6px; padding: 3px 0; border-top: 1px solid #E3ECEA; }} .ro p {{ font-size: 12px; font-weight: 700; line-height: 1.45; }} .ro p b {{ display: block; font-size: 12.5px; font-weight: 900; }} .ro p em {{ font-style: normal; font-weight: 900; color: var(--c); margin-left: 6px; }}
.ob {{ display: flex; height: 26px; border-radius: 13px; overflow: hidden; gap: 2px; }} .ob i {{ font-style: normal; color: #fff; font-size: 13px; font-weight: 900; display: flex; align-items: center; justify-content: center; }}
.ol {{ display: flex; justify-content: center; flex-wrap: wrap; gap: 0 14px; margin: 5px 0 6px; font-size: 12px; font-weight: 800; }} .ol i {{ display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 3px; }}
.og {{ display: grid; grid-template-columns: 1fr 1fr; gap: 3px 16px; }} .og div {{ display: flex; align-items: center; gap: 6px; border-top: 1px solid #E3ECEA; padding: 3px 0; }} .og b {{ flex: 1; font-size: 12.5px; font-weight: 900; }} .og span {{ display: flex; gap: 3px; }} .og span i {{ width: 16px; height: 16px; border-radius: 4px; }}
.dr {{ display: flex; flex-direction: column; gap: 6px; }} .dr > div {{ display: grid; grid-template-columns: 30px 44px minmax(0, 1fr) 150px; align-items: center; gap: 8px; border-top: 1px solid #E3ECEA; padding: 5px 0; }}
.dr .no {{ width: 26px; height: 26px; border-radius: 50%; background: var(--c); color: #fff; font-weight: 900; display: flex; align-items: center; justify-content: center; }}
.dr p b {{ display: block; font-size: 12px; font-weight: 900; }} .dr p strong {{ display: block; font-size: 17px; font-weight: 900; white-space: nowrap; }} .dr p small {{ display: block; font-size: 11px; font-weight: 700; color: #6B7A77; white-space: nowrap; }} .dr p.out {{ white-space: nowrap; }}
.dr p.out {{ font-size: 12.5px; font-weight: 700; color: #4F5C5A; }} .dr p.out small {{ display: block; }}
.rk {{ display: flex; justify-content: center; gap: 6px; }} .rk span {{ width: 62px; border-radius: 8px; border: 2px solid #DCE7E4; padding: 18px 0 12px; display: flex; flex-direction: column; align-items: center; }} .rk span.on {{ border-color: var(--c); background: color-mix(in srgb, var(--c) 8%, #fff); }}
.rk b {{ font-size: 22px; font-weight: 900; color: #A9B6B3; }} .rk .on b {{ color: var(--c); }} .rk small {{ font-size: 11px; font-weight: 800; color: #6B7A77; }}
/* キャッチーな見た目（2026-12-11 ユーザーの指定「これから投稿する画像はすべてキャッチーに」）: 太い色枠・塗った見出しの帯・しま模様・大きな数字の透かし */
.hero {{ border: 4px solid var(--c); overflow: hidden; background: repeating-linear-gradient(135deg, color-mix(in srgb, var(--c) 12%, #fff) 0 9px, color-mix(in srgb, var(--c) 5%, #fff) 9px 18px); position: relative; }}
.hero::after {{ content: attr(data-n); position: absolute; right: -6px; bottom: -40px; font-size: 170px; font-weight: 900; letter-spacing: -.05em; color: var(--c); opacity: .08; line-height: 1; pointer-events: none; }}
.hero .num {{ background: #fff; border-radius: 12px; padding: 10px 12px; box-shadow: 0 3px 0 color-mix(in srgb, var(--c) 40%, #fff); }}
.box {{ border: 3px solid var(--c); padding: 0 14px 10px; overflow: hidden; }}
.box h3 {{ margin: 0 -14px 9px; padding: 5px 14px 6px; background: var(--c); color: #fff; font-size: 16px; }} .box h3::after {{ content: none; }}
.box.fig {{ background: repeating-linear-gradient(135deg, color-mix(in srgb, var(--c) 7%, #fff) 0 9px, #fff 9px 18px); }}
.pt {{ border-width: 3px; background: repeating-linear-gradient(135deg, #FFF1E8 0 9px, #FFF8F3 9px 18px); }} .pt .lb {{ display: inline-block; color: #fff; background: #E25A1C; border-radius: 6px; padding: 0 8px 1px; font-size: 15px; }}
img.fc, svg.fc {{ border-radius: 50%; background: #fff; object-fit: cover; display: block; flex: none; box-shadow: 0 0 0 1.5px rgba(0,0,0,.08); }} .fl {{ display: flex; align-items: center; justify-content: center; gap: 3px; margin-bottom: 2px; }} .tl {{ gap: 2px; align-items: center; }}
</style></head><body>
{BG_DECOR(PH_)}
<header><span class="ml">{MT.logo("mleague", "M")}</span><h1>{"Mリーグの個人タイトル" if sec in ("タイトル", "もしも") else "数字で読むMリーグ"}<small>{"もしも、その賞がずっとあったら" if sec == "もしも" else "歴代の受賞者と、賞の移り変わり" if sec == "タイトル" else sec + "の数字"}</small></h1>{logo_html()}</header>
<div class="hero" data-n="{num}"><div class="num"><b>{num}</b><small>{unit}</small></div><div><span class="chip">{sec}</span><h2>{head}</h2><p>{lead}</p></div></div>
{"" if ex.get("nostory") else f'''<div class="box"><h3>{"内訳" if num == "20" and sec == "人" else "この賞について" if head == "4着回避率賞の歴代" else "受けた賞" if sec == "タイトル" and num == "3" else "もしもの数え方" if num == "15" else "この賞について" if sec == "もしも" else "経緯"}</h3><ul class="st">{st}</ul></div>'''}
<div class="box fig"><h3>{fh}</h3><div class="in"><div class="fz">{fig(fg)}</div></div></div>
{f'<div class="box ps"><h3>見どころ</h3><ul>{pts}</ul></div>' if pts else ""}
{m1_highlights() if ex.get("hl") == "m1" else ""}
{"" if ex.get("nopt") else f'<div class="pt"><span class="lb">見どころ</span>{point}</div>'}
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>2026年12月時点・Mリーグ公式の発表などをもとに作成</span></footer>
<script>
document.fonts.ready.then(() => {{
  const e = document.querySelector('.num b'); let f = 84; while (e.parentElement.scrollWidth > 250 && f > 40) {{ f -= 2; e.style.fontSize = f + 'px'; }}
  // 図は、残りの場所いっぱいまで拡大する（はじめは中身が小さく、枠に空きが多かった。2026-12-08）。横は枠の幅、縦は枠の高さまで
  const box = document.querySelector('.fig .in'), fz = document.querySelector('.fz');
  const fits = () => fz.scrollWidth <= fz.clientWidth + 1 && fz.getBoundingClientRect().height <= box.clientHeight - 6 && [...fz.querySelectorAll('b, small, p, em, span')].every(x => x.scrollWidth <= x.clientWidth + 1 || getComputedStyle(x).display === 'inline');
  let z = 1;
  while (!fits() && z > .6) {{ z -= .05; fz.style.zoom = z.toFixed(2); fz.style.width = '100%'; }}      // 入りきらないときは縮める（上が切れた）
  if (z < 1) z = 9;      // 縮めたときは、横幅を枠の内側のまま（そのあと広げない）
  while (z < 2.2 && fits()) {{ fz.style.zoom = (z + .05).toFixed(2); fz.style.width = (100 / (z + .05)) + '%'; if (!fits()) {{ fz.style.zoom = z.toFixed(2); fz.style.width = (100 / z) + '%'; break; }} z += .05; }}
  if (fz.querySelector('.bar')) {{      // 棒グラフは、拡大のあと棒を高くして縦の空きを埋める
    let k = 1; while (k < 3) {{ fz.style.setProperty('--k', (k + .05).toFixed(2)); if (!fits()) {{ fz.style.setProperty('--k', k.toFixed(2)); break; }} k += .05; }}
  }}
  if (z === 9) z = parseFloat(fz.style.zoom);
  document.body.dataset.zoom = z.toFixed(2); document.body.dataset.fit = 1; }});
</script>
</body></html>"""


NAMES = [f"{n:02d}" for n in range(9, 17)] + ["m1", "t1", "t2", "t3"]      # P に足した順。もしもは m1 だけ（2026-12-08 ユーザーの判断）      # 1〜8（しくみ・試合）は作らない（2026-12-08 ユーザーの判断）


def render(which):
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 993}, device_scale_factor=2)
        for i in which:
            hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(page_m1() if NAMES[i] == "m1" else page(i))
            pg.set_viewport_size({"width": 794, "height": EXTRA.get(NAMES[i], {}).get("h", 993)})
            pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(300)
            h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")      # m1 は中身の高さのまま
            from catchy import OVERLAP_JS; print("札と文字の重なり", pg.evaluate(OVERLAP_JS))
            zm = pg.evaluate("document.body.dataset.zoom"); clip = pg.evaluate("Math.max(...[...document.body.children].filter(e => !e.matches('.glow, .spk, script, footer')).map(e => e.getBoundingClientRect().bottom)) > document.body.clientHeight - 30")      # 背景の飾りは数えない
            if NAMES[i] == "m1": clip = False      # m1 は中身の高さで撮るので切れない
            over = pg.evaluate("[...document.querySelectorAll('.hero h2, .tr b, .bc em, .bc small, .ro p, .og b, .dr p, .rk span, .wk span, header h1, .lg b')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
            pg.set_viewport_size({"width": 794, "height": h})
            pg.screenshot(path=os.path.join(OUT, NAMES[i] + ".png"), clip={"x": 0, "y": 0, "width": 794, "height": h})      # 背景の飾りの分まで撮らない
            print(NAMES[i], "高さ", h, "図の拡大", zm, "下が切れる" if clip else "", "はみ出し", over)
            assert not over and not clip, (i + 1, over, clip)
            os.remove(hp)
        b.close()


if __name__ == "__main__":
    render([NAMES.index(x) for x in sys.argv[1:]] or range(len(P)))

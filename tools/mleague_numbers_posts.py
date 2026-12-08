# -*- coding: utf-8 -*-
"""数字で読むMリーグ（Xの連載・1つの数字で1投稿。全16枚。2026-12-08 ユーザーの依頼「それぞれで投稿を作りたい」）。
1枚に1つの数字。大きな数字・何の数字か・経緯（年ごと）・図・見どころの順。人とチームはロゴとチームの色の字で。
見た目は全10チームの1枚（mleague_teams_sheet.py）と同じ系統: 薄い緑の地・緑の見出しの左にMリーグのロゴ・右にまじゃすこのロゴ。
数字は記事 blog-mleague-history・blog-mleague-2026（Mリーグ公式・公式X・Wikipedia で確かめたもの）と同じ。2026年12月時点。
ロゴは非公開の素材リポジトリ まじゃすこ素材/x/mleague-teams/src/ から読む。公開サイトには載せない。
出力: まじゃすこ素材/x/mleague-numbers/posts/01.png 〜 16.png（1588×1986・縦4:5）
実行: python tools/mleague_numbers_posts.py [番号…]
"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet_logo import LOGO_CSS, logo_html  # noqa: E402
import mleague_teams_sheet as MT  # noqa: E402
from mleague_numbers_sheet import DR, PI, FU, SA, KO, AB, PH, RA, BX, EJ, SHORT, logo, tc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "まじゃすこ素材", "x", "mleague-numbers", "posts")
SEC = {"しくみ": "#177083", "試合": "#4261AA", "人": "#16804A", "記録": "#A8283A"}
ORGC = {"連盟": "#16804A", "最高位戦": "#2F5DA8", "協会": "#E07A1F", "RMU": "#7B4BA8"}
ORGN = {"連盟": "日本プロ麻雀連盟", "最高位戦": "最高位戦日本プロ麻雀協会", "協会": "日本プロ麻雀協会", "RMU": "RMU"}
PLAYERS = dict(MT.TEAMS)      # チーム → [(選手, 団体)]（2026-27）
ORDER = [EJ, DR, FU, SA, KO, AB, PH, RA, BX, PI]      # 公式サイトのチーム一覧の並び


def tm(team, h=22):
    return f'<span class="tm">{logo(team, h)}<b style="color:{tc(team)}">{SHORT[team]}</b></span>'


def bars(rows, top, unit="", hi=None, h=150, lab=True):
    """縦の棒。rows = [(下の字, 値, 上の字)]"""
    mx = max(v for _, v, _ in rows)
    out = []
    for k, (x, v, t) in enumerate(rows):
        on = (hi == k)
        out.append(f'<span class="bc{" on" if on else ""}"><em>{t}</em><i style="height:calc({v / mx * h:.0f}px * var(--k, 1))"></i><small>{x}</small></span>')
    return f'<div class="bar" style="--bh0:44px;--bhh:{h}px">{"".join(out)}</div>'


def logos(teams, h=40):
    return '<div class="lg">' + "".join(f'<span>{logo(t, h)}<b style="color:{tc(t)}">{SHORT[t]}</b></span>' for t in teams) + "</div>"


# ---- 16の投稿 ----
# (区分, 数字, 単位, 見出し, リード, 経緯 [(年, 文)], 図の見出し, 図, 見どころ)
P = []

P.append(("しくみ", "2018", "年", "Mリーグが始まった年",
          "プロ団体の垣根をこえて選ばれた選手が、企業がオーナーのチームに入って戦う。全試合をABEMAで生配信するリーグとして始まった。",
          [("2018-19", "7チーム・1チーム3人で開幕。月・火・木・金に1日2試合"), ("2018-19", f"最初の優勝は{tm(DR)}"),
           ("2019-20", "8チームに。セミファイナルができ、男女混成のチームが必須に"), ("2026-27", "10チーム・40人で9シーズン目")],
          "開幕の7チーム", logos([DR, PI, FU, KO, AB, PH, RA]),
          "開幕の7チームは、9シーズン目の今も<b>全チームが戦っている</b>"))

P.append(("しくみ", "7→10", "チーム", "チームの数",
          "7チームで始まり、3回の加入で10チームに。チームが加わるたびに、試合数やシーズンのしくみも変わってきた。",
          [("2018-19", "7チームで開幕"), ("2019-20", f"{tm(SA)}（KADOKAWA）が加わり8チーム"),
           ("2023-24", f"BEAST Japanext（現 {tm(BX)}・ジャパネット）が加わり9チーム"), ("2025-26", f"{tm(EJ)}（アース製薬）が加わり10チーム")],
          "10チームと、オーナーの企業", "__teams__",
          f"あとから加わったチームでは、{tm(SA)}が2021-22に<b>優勝</b>。{tm(BX)}は2025-26に<b>ファイナル4位</b>"))

P.append(("しくみ", "½", "", "ポイントは半分で持ち越し",
          "セミファイナル、ファイナルと進むたびに、それまでのポイントは半分になる。チームの差も半分になるので、終盤に逆転が起きやすい。",
          [("2018-19", "上位4チームがファイナルへ（セミファイナルなし）"), ("2019-20", "セミファイナルを新設。半分ずつ持ち越す形に"),
           ("2019-20", f"レギュラーシーズン6位の{tm(PI)}が優勝"), ("2025-26", "10チームに。レギュラーで下位4チームが敗退")],
          "10チームから1チームへ", "__half__",
          "レギュラー1位からそのまま優勝したのは、8シーズンで<b>2回だけ</b>（2023-24 Pirates・2025-26 風林火山）"))

P.append(("しくみ", "+50", "", "1位の順位点",
          "1位はウマ（+30）にオカ（+20）を足して+50。25,000点持ち・30,000点返しなので、4人の足りない5,000点ずつが1位に入る。",
          [("持ち点", "25,000点（30,000点を基準に数える）"), ("順位点", "1位 +50・2位 +10・3位 −10・4位 −30"), ("ポイント", "1,000点＝1ポイント"),
           ("ルール", "一発・裏ドラ・赤ドラあり。途中流局なし。持ち点がなくなっても最後の局まで")],
          "計算の例（素点＋順位点）", "__calc__",
          "まじゃすこの四麻の初期設定も<b>25,000点持ち・30,000点返し・ウマ10-30</b>。点数を入れると同じ形で計算できる"))

P.append(("試合", "120", "試合", "1チームのレギュラーシーズン",
          "1チームがレギュラーシーズンで打つ試合数。チームが増えるたびに増え、最初の80試合の1.5倍になった。",
          [("2018-19", "7チーム・80試合"), ("2019-20", "8チーム・90試合"), ("2022-23", "8チーム・94試合（セミファイナル20試合・ファイナル16試合に）"),
           ("2023-24", "9チーム・96試合"), ("2025-26", "10チーム・120試合")],
          "1チームの試合数", bars([("18-19", 80, "80"), ("19-20", 90, "90"), ("20-21", 90, "90"), ("21-22", 90, "90"), ("22-23", 94, "94"), ("23-24", 96, "96"), ("24-25", 96, "96"), ("25-26", 120, "120")], 120, hi=7, h=110),
          "試合が増えても放送の日を増やしすぎないように、2025-26からは<b>2卓を同時に</b>行う日ができた"))

P.append(("試合", "2", "卓", "同時に対局する日",
          "同じ時間に2つの卓で対局する日。試合が増えても、放送の日を増やしすぎないためのしくみ。",
          [("2018-19", "月・火・木・金に1日2試合（1つの卓）"), ("2025-26", "木・金曜日は2卓を同時に行い、1日4試合の日も"),
           ("2026-27", "9月21日〜12月25日の全試合日で2卓同時（公式Xの発表）")],
          "2卓の日のイメージ", "__tables__",
          "同じ時間に2つの対戦が進むので、見たい卓は<b>ABEMAの番組表</b>で確かめておくと迷わない"))

P.append(("試合", "20", "試合", "選手1人が出る試合数の下限",
          "選手1人が、レギュラーシーズンで出なければならない試合数の下限。2025-26から20試合になった。",
          [("2018-19", "1チーム3人で開幕"), ("2022-23", "1チーム4人に固定"), ("2025-26", "1チーム120試合に。選手1人の下限を20試合に")],
          "120試合を4人で", "__split__",
          "仲間内の通算成績も、<b>決めた試合数に届いた人だけ</b>で順位を出すと不公平感が出にくい"))

P.append(("試合", "週4", "日", "月・火・木・金の夜7時",
          "試合は月・火・木・金の夜7時から。全試合をABEMAで無料で生配信している。",
          [("ABEMA", "全試合を無料で生配信"), ("YouTube", "毎試合のハイライトが翌日に公式チャンネルで公開"),
           ("公式X", "その日の出場選手と実況・解説が、放送の前に発表される"), ("会場", "開幕日・最終日などにパブリックビューイング")],
          "試合がある曜日", "__week__",
          "シーズン最終日は、試合のあとに<b>そのまま表彰式</b>。公式YouTubeにノーカット版もある"))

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
          "シーズンごとの1試合の最高", bars([("18-19", 81700, "81,700"), ("19-20", 94400, "94,400"), ("20-21", 94000, "94,000"), ("21-22", 105500, "105,500"), ("22-23", 112700, "112,700"), ("23-24", 112800, "112,800"), ("24-25", 91300, "91,300"), ("25-26", 104700, "104,700")], 0, hi=5, h=110),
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
          "シーズンごとの個人スコア賞", bars([("18-19", 476.3, "+476.3"), ("19-20", 451.4, "+451.4"), ("20-21", 494.1, "+494.1"), ("21-22", 440.6, "+440.6"), ("22-23", 320.2, "+320.2"), ("23-24", 437.7, "+437.7"), ("24-25", 438.6, "+438.6"), ("25-26", 614.0, "+614.0")], 0, hi=7, h=110),
          "それまでの最高（佐々木寿人 +494.1・2020-21）を<b>100以上</b>上回った"))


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
    return key


def page(i):
    sec, num, unit, head, lead, story, fh, fg, point = P[i]
    col = SEC[sec]
    st = "".join(f'<li><em>{y}</em><span>{t}</span></li>' for y, t in story)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=block" rel="stylesheet">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 794px; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1F2A28; background: #EEF6F3; padding: 14px 22px 34px; height: 993px; overflow: hidden; position: relative; font-feature-settings: "palt"; display: flex; flex-direction: column; gap: 10px; --c: {col}; }}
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
.bc small {{ font-size: 11px; font-weight: 700; color: #6B7A77; margin-top: 3px; white-space: nowrap; }}
.lg {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 10px 18px; }} .lg span {{ display: flex; flex-direction: column; align-items: center; gap: 3px; width: 112px; }} .lg b {{ font-size: 13px; font-weight: 900; }}
.tl {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4px 16px; }}
.tr {{ display: grid; grid-template-columns: 40px minmax(0, 1fr) auto; grid-template-rows: auto auto; column-gap: 6px; align-items: center; padding: 3px 0; border-top: 1px solid #E3ECEA; }}
.tr .mi {{ grid-row: span 2; }} .tr b {{ font-size: 13px; font-weight: 900; white-space: nowrap; }} .tr small {{ font-size: 11px; font-weight: 700; color: #6B7A77; grid-column: 2; }} .tr em {{ font-style: normal; font-size: 11.5px; font-weight: 900; color: #177083; grid-row: 1 / span 2; grid-column: 3; }}
.flow {{ display: flex; align-items: center; justify-content: center; gap: 6px; }}
.fs {{ display: flex; flex-direction: column; align-items: center; background: #E4F3EC; border-radius: 8px; padding: 4px 12px; }} .fs b {{ font-size: 28px; font-weight: 900; color: #177083; line-height: 1.1; }} .fs small {{ font-size: 11px; font-weight: 800; color: #4F5C5A; white-space: nowrap; }}
.fa {{ font-size: 20px; font-weight: 900; color: #E25A1C; }}
.ex {{ display: flex; align-items: center; justify-content: center; gap: 14px; margin-top: 12px; }} .ex > div {{ border: 1.5px solid #CFDDDA; border-radius: 8px; padding: 6px 14px; font-size: 13px; font-weight: 700; }}
.ex small {{ display: block; font-size: 11px; color: #6B7A77; font-weight: 800; }} .ex b {{ font-weight: 900; }} .ex em {{ display: block; font-style: normal; font-weight: 900; color: #E25A1C; }} .ar {{ font-weight: 900; color: #177083; font-size: 14px; }}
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
</style></head><body>
<header><span class="ml">{MT.logo("mleague", "M")}</span><h1>数字で読むMリーグ<i>{i + 1} / {len(P)}</i><small>{sec}の数字</small></h1>{logo_html()}</header>
<div class="hero"><div class="num"><b>{num}</b><small>{unit}</small></div><div><span class="chip">{sec}</span><h2>{head}</h2><p>{lead}</p></div></div>
<div class="box"><h3>{"ルール" if sec == "しくみ" and num == "+50" else "内訳" if num == "20" and sec == "人" else "見る方法" if num == "週4" else "経緯"}</h3><ul class="st">{st}</ul></div>
<div class="box fig"><h3>{fh}</h3><div class="in"><div class="fz">{fig(fg)}</div></div></div>
<div class="pt"><span class="lb">見どころ</span>{point}</div>
<footer><span>麻雀スコア記録アプリ <b>まじゃすこ</b>　majasco.jp</span><span>2026年12月時点・Mリーグ公式の発表などをもとに作成</span></footer>
<script>
document.fonts.ready.then(() => {{
  const e = document.querySelector('.num b'); let f = 84; while (e.parentElement.scrollWidth > 250 && f > 40) {{ f -= 2; e.style.fontSize = f + 'px'; }}
  // 図は、残りの場所いっぱいまで拡大する（はじめは中身が小さく、枠に空きが多かった。2026-12-08）。横は枠の幅、縦は枠の高さまで
  const box = document.querySelector('.fig .in'), fz = document.querySelector('.fz');
  const fits = () => fz.scrollWidth <= fz.clientWidth + 1 && fz.getBoundingClientRect().height <= box.clientHeight - 6 && [...fz.querySelectorAll('b, small, p, em, span')].every(x => x.scrollWidth <= x.clientWidth + 1 || getComputedStyle(x).display === 'inline');
  let z = 1; while (z < 2.2) {{ fz.style.zoom = (z + .05).toFixed(2); fz.style.width = (100 / (z + .05)) + '%'; if (!fits()) {{ fz.style.zoom = z.toFixed(2); fz.style.width = (100 / z) + '%'; break; }} z += .05; }}
  if (fz.querySelector('.bar')) {{      // 棒グラフは、拡大のあと棒を高くして縦の空きを埋める
    let k = 1; while (k < 3) {{ fz.style.setProperty('--k', (k + .05).toFixed(2)); if (!fits()) {{ fz.style.setProperty('--k', k.toFixed(2)); break; }} k += .05; }}
  }}
  document.body.dataset.zoom = z.toFixed(2); document.body.dataset.fit = 1; }});
</script>
</body></html>"""


def render(which):
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 993}, device_scale_factor=2)
        for i in which:
            hp = os.path.join(OUT, "_p.html"); io.open(hp, "w", encoding="utf-8").write(page(i))
            pg.set_viewport_size({"width": 794, "height": 993})
            pg.goto("file:///" + hp.replace("\\", "/").lstrip("/")); pg.evaluate("document.fonts.ready"); pg.wait_for_function("document.body.dataset.fit"); pg.wait_for_timeout(300)
            h = pg.evaluate("Math.ceil(document.body.getBoundingClientRect().height)")
            zm = pg.evaluate("document.body.dataset.zoom"); clip = pg.evaluate("document.body.scrollHeight > 994")
            over = pg.evaluate("[...document.querySelectorAll('.hero h2, .tr b, .bc em, .bc small, .ro p, .og b, .dr p, .rk span, .wk span, header h1, .lg b')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 16))")
            pg.set_viewport_size({"width": 794, "height": h})
            pg.screenshot(path=os.path.join(OUT, f"{i + 1:02d}.png"), full_page=True)
            print(f"{i + 1:02d}", "高さ", h, "図の拡大", zm, "下が切れる" if clip else "", "はみ出し", over)
            assert not over and not clip, (i + 1, over, clip)
            os.remove(hp)
        b.close()


if __name__ == "__main__":
    render([int(x) - 1 for x in sys.argv[1:]] or range(len(P)))

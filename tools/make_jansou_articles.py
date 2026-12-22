# -*- coding: utf-8 -*-
"""雀荘まわりの記事を、動画と同じ調べ物から作る（2026-12-22 ユーザーの依頼「作った画像や投稿から、記事にまとめられるものは全部記事に」）。
  jansou → blog-jansou.html           雀荘ってどんな所？（tools/b3d/jansoucut_voice.py の事実）
  takushi → blog-zenjidou-rekishi.html 全自動卓の歴史（docs/video-sokode.md の7）。手積み → 半自動卓（磁石入りの牌はここから） → 全自動卓 の順（2026-12-22 ユーザーの指摘）
店の絵は3D（assets/jansou/*.webp。jansoucut3d.py のコマを切り出したもの）。HTMLは手で直さず、python3.13 tools/make_jansou_articles.py [名前] で作り直す。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_mleaguer_articles as MA
MA.NOTE = '<p class="cap">お店の絵は、まじゃすこが作った3Dの見本です。実際のお店・卓・メーカーのものではありません。</p>'
MA.CSS = """
.j3 { margin: 0 0 20px; } .j3 img { display: block; width: 100%; height: auto; }
.j2 { display: grid; grid-template-columns: 1fr 1fr; gap: 0 14px; margin: 0 0 20px; } .j2 > div { border-top: 4px solid var(--c); padding: 10px 0 0; } .j2 h3 { margin: 0 0 6px !important; padding: 0 !important; border: 0 !important; font-size: 17px !important; color: var(--c) !important; } .j2 h3::before { display: none !important; } .j2 img { display: block; width: 100%; height: auto; margin: 0 0 8px; } .j2 p { margin: 0 0 6px !important; font-size: 14px !important; line-height: 1.7 !important; }
.say { margin: 0 0 20px; } .say > div { display: grid; grid-template-columns: 132px 1fr; gap: 16px; align-items: center; padding: 11px 0; border-bottom: 1px solid #E6EEEB; } .say q { quotes: none; position: relative; display: block; background: #177083; color: #fff; font-weight: 900; font-size: 16px; line-height: 1.35; padding: 11px 10px; border-radius: 12px; text-align: center; } .say q::after { content: ""; position: absolute; right: -9px; top: 50%; margin-top: -6px; border-left: 10px solid #177083; border-top: 6px solid transparent; border-bottom: 6px solid transparent; } .say p { margin: 0 !important; font-size: 14px !important; line-height: 1.7 !important; }
.evo { margin: 0 0 20px; } .evo > div { margin: 0 0 18px; } .evo .q, .evo .a { display: grid; grid-template-columns: 74px 1fr; align-items: center; font-size: 14.5px; line-height: 1.65; } .evo .q > b, .evo .a > b { align-self: stretch; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 13px; font-weight: 900; } .evo .q > b { background: #E75620; } .evo .a > b { background: #177083; } .evo span { padding: 10px 14px; } .evo .q span { background: #FDF0EA; font-weight: 800; } .evo .a span { background: #EAF5F1; } .evo .yr { font-size: 12.5px; font-weight: 800; color: #5F6E6B; margin: 0 0 4px; }
 @media (max-width: 480px) { .say > div { grid-template-columns: 112px 1fr; } .say q { font-size: 14.5px; } }
"""
T = MA.table; img = lambda n, alt, w=720, h=540: f'<img src="/assets/jansou/{n}.webp" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async">'
CTA = '<p>まじゃすこなら、対局のあとに点数を入れるだけで、ウマ・オカ込みのスコアと順位が出ます。結果はURLで全員に送れて、写真に撮った紙の表を探すことも、電卓をたたくこともありません。</p>'
NJ, NZ = ("blog-jansou", "雀荘ってどんな所？"), ("blog-zenjidou-rekishi", "全自動卓の歴史")
def jansou():
    body = f'''  <figure class="j3">{img("outside", "夜の雀荘の入り口。のれんと灯り")}</figure>

  <h2 id="two">打ち方は2つ。1人なら「フリー」、友達となら「セット」</h2>
  <p>雀荘は、麻雀卓を時間や試合の単位で借りて打つお店です。最初に分かれるのは、<strong>だれと打つか</strong>です。</p>
  <div class="j2">
    <div style="--c:#177083"><h3>フリー</h3>{img("free", "1人で雀荘に入る人")}<p>1人で行って、その場にいる人と打つ。人数が足りなければ、店員が入ることもある。</p><p>ルールは<strong>お店が決めている</strong>。</p></div>
    <div style="--c:#C2471A"><h3>セット</h3>{img("set", "友達4人で囲む卓")}<p>友達4人で行って、卓を1つ借りる。仲間だけなので、しゃべりながら打てる。</p><p>ルールは<strong>自分たちで決める</strong>。</p></div>
  </div>
  {T(["", "フリー", "セット"], [["行く人数", "1人から", "4人（三麻なら3人）"], ["相手", "知らない人", "友達・家族・同僚"], ["料金の数え方", "1試合（半荘）ごと", "1卓の時間ごとが多い"], ["点数計算", "自分で申告する", "分かる人が1人いれば進む"], ["成績の記録", "お店のアプリで見られる店もある", "自分たちで残す"]])}
  <p>初めてなら<strong>セット</strong>がおすすめです。まちがえても、ゆっくりでも、困るのは友達だけ。フリーは、役と点数の申告が自分でできるようになってからで遅くありません。</p>

  <h2 id="price">料金は、フリーが試合ごと・セットが時間ごと</h2>
  <p>金額はお店・地域・時間帯で変わります。下は、料金を紹介しているサイトで見られる目安です。</p>
  {T(["打ち方", "目安", "3時間いたら（1人分）"], [["フリー", "1半荘 300〜600円", "1半荘 約50分として3〜4回。900〜2,400円"], ["セット", "1卓 1時間 1,000〜2,000円", "4人で割って 750〜1,500円"]])}
  <p>セットには、昼のパックや「何時間でも同じ料金」のお店もあります。注意したいのは、<strong>点数の計算でもめている間も、時間の料金は進む</strong>こと。計算に毎回5分かかると、6試合で30分です。</p>

  <h2 id="words">知っておくと困らない、雀荘のことば</h2>
  <div class="say">
    <div><q>ラス半で！</q><p>次の試合で帰ります、の合図。<strong>次の試合が始まる前</strong>に、店員に聞こえるように言う。</p></div>
    <div><q>もしラスで</q><p>次で帰るかもしれない、の合図。迷っているときに言っておくと、お店が次の人を探せる。関西では「かもラス」とも。</p></div>
    <div><q>場代</q><p>お店に払う料金のこと。ゲーム代とも言う。</p></div>
    <div><q>メンバー</q><p>お店の店員のこと。人が足りない卓に入って、いっしょに打つこともある。</p></div>
    <div><q>代走</q><p>電話などで席を外す間、店員や仲間が代わりに打つこと。</p></div>
    <div><q>ノーレート</q><p>お金を賭けないお店。最初に行くなら、ここを探すと入りやすい。</p></div>
  </div>

  <h2 id="auto">手積みとのちがいは、牌を積まなくていいこと</h2>
  <figure class="j3">{img("table", "全自動卓を真上から見たところ。4つの山がせり上がっている")}<figcaption>ボタンを押すと、積み終わった山が下から出てくる。</figcaption></figure>
  <p>家で打つと、1局ごとに136枚を混ぜて、4つの山に積みます。雀荘の全自動卓は、これを機械がやります。打っている間に、もう1組の牌を卓の中で積んでいるので、待ち時間がほとんどありません。配られた牌やドラ表示牌まで、自動で出てくる卓もあります。くわしくは<a href="/blog-zenjidou-rekishi.html">全自動卓の歴史</a>にまとめました。</p>

  <h2 id="first">初めて行く日の流れ（セット）</h2>
  <ol class="steps flow">
    <li><b>電話かサイトで、空きを聞く</b><small>「4人、セットで、何時から」と言えば伝わる。</small></li>
    <li><b>打つ前に、ルールを決める</b><small>持ち点、ウマ、赤ドラの枚数、喰いタンの有無など。<a href="/blog-house-rules.html">決めておく10項目</a>を見ながら。</small></li>
    <li><b>席に着いて、ボタンを押す</b><small>卓の操作が分からないときは、店員に聞いてよい。牌が詰まったときも、自分で開けずに呼ぶ。</small></li>
    <li><b>1試合ごとに、結果を記録する</b><small>あとでまとめて書こうとすると、だれかの点数を忘れる。</small></li>
    <li class="goal"><b>帰る前に、合計と順位を見る</b><small>料金は時間ごとなので、最後の計算を短くするとその分も打てる。</small></li>
  </ol>

  <h2 id="score">雀荘でも、スコアの計算は自分たち</h2>
  <figure class="j3">{img("sheet", "卓のわきに置かれた、手書きのスコア表")}</figure>
  <p>全自動卓は牌を積んでくれますが、セットの成績までは残してくれません。紙のスコア表は、字が読めない、合計が合わない、次に集まったときには見つからない、が起きます。点数が合わないときの探し方は<a href="/blog-score-mismatch.html">点数が合わないときのチェックリスト</a>に。</p>
  {CTA}'''
    MA.page("blog-jansou", "雀荘ってどんな所？", "【初めての雀荘】フリーとセットの違い・料金の目安・ラス半の意味を図解", "雀荘とはどんな所？1人で行くフリーと、友達と行くセットの違い、料金の数え方と目安、「ラス半」などのことば、初めて行く日の流れを、3Dの絵でやさしくまとめました。",
         ["1人で行って知らない人と打つのが<strong>フリー</strong>、友達と卓を借りるのが<strong>セット</strong>", "料金は、フリーが<strong>1試合ごと</strong>、セットは<strong>時間ごと</strong>が多い", "初めてなら<strong>友達とセット</strong>。帰る合図は「<strong>ラス半</strong>」"],
         [("two", "フリーとセットの違い"), ("price", "料金の目安"), ("words", "雀荘のことば"), ("auto", "手積みとの違い"), ("first", "初めて行く日の流れ"), ("score", "スコアの記録"), ("faq", "よくある質問")],
         "麻雀を覚えたけれど、雀荘にはまだ行ったことがない。そんな人に向けて、お店の中で何が起きているのかを、入り口から順番に説明します。", body,
         [("雀荘は1人でも行けますか？", "行けます。1人で行ってその場の人と打つのがフリーです。ルールや点数の申告に不安があるうちは、ノーレートのお店や麻雀教室から始めると安心です。"),
          ("雀荘は何歳から入れますか？", "許可を受けた雀荘は、18歳未満の人は入れません。2026年7月に扱いがはっきりしたのは、条件を満たした麻雀教室です。子どもが習うなら、雀荘ではなく教室を探してください。"),
          ("点数計算ができなくても行けますか？", "セットなら、分かる人が1人いれば行けます。フリーでは自分で点数を申告するので、<a href=\"/blog-score-table.html\">点数早見表</a>で少しずつ覚えておくと困りません。"),
          ("三人でも打てますか？", "三麻（3人麻雀）ができる卓を置いているお店なら打てます。予約のときに「三麻で」と伝えてください。")],
         [NZ, ("blog-manner", "麻雀の準備とマナー"), ("blog-house-rules", "打つ前に決める10項目"), ("blog-mahjong-yougoshu", "麻雀用語集")],
         '料金と用語は、麻雀グッズ研究所・雀荘ナビなどの紹介記事（2026年12月22日）で確かめた目安です。18歳未満の扱いは<a href="https://www.bengo4.com/c_18/n_20684/" target="_blank" rel="noopener">弁護士ドットコムの解説</a>を参考にしました。お店ごとの決まりは、行く前にそのお店で確かめてください。', "雀荘でのセットの結果も、点数を入れるだけ。計算はまじゃすこに。")
def takushi():
    E = [("裏返す（1970年代のはじめごろ）", "表の牌を見ながら、ほしい牌を山に仕込む「積み込み」ができてしまう。全部裏返してから混ぜれば防げるけれど、手でやると時間がかかる", "<b>半自動卓</b>が登場。牌に磁石を埋め込み、スイッチを入れると、卓の下で磁石が回り、牌が時計回りに動きながら次々と裏返って混ざる。磁石の届かない外の牌は、手で真ん中へ寄せる。「マグジャン」「オートジャン」など。<b>山は、まだ手で積んだ</b>"),
         ("積む（1970年代の後半）", "混ざっても、山に積むのは自分たち", "牌を卓の中へ落として、混ぜて、山に積むところまで機械がやる卓が登場。だから「<b>全</b>」自動。1977年に「パイセッター」が発売された"),
         ("向きをそろえる", "上下が逆の牌がまざる", "半自動卓のころからあった、磁石入りの牌を生かす。磁石を真ん中から少しだけずらし、逆さまの牌を入り口で見つけて、落としてやり直す"),
         ("サイコロ", "卓に穴が開くので、サイコロが中へ落ちてしまう", "真ん中の透明なケースに閉じこめて、ボタンで回す。数字で出る卓もある"),
         ("混ぜ方", "前の局の並びが残って、よく混ざらない", "牌を吸い上げる口を、1つから4つに増やす。4か所からばらばらに取るので、並びがくずれる"),
         ("点数の表示", "「今、何点？」を毎回聞く", "点棒の箱に点棒を入れると、点数が出る。重さや、電気の通りやすさで本数を数えた"),
         ("点棒の中身", "点棒の汚れやサビで、点数を読みまちがえる", "点棒にICチップを入れた。汚れていても読み取れる"),
         ("点棒をなくす", "点棒が足りない・機械に落ちて詰まる", "点棒を使わず、ボタンで点数をやり取りする卓も出た"),
         ("始まるまで", "取り出しとドラめくりで、始まるまでが長い", "4人の配牌とドラ表示牌まで、自動で出てくる卓が2000年代に広まった")]
    evo = '<div class="evo">' + "".join(f'<div><p class="yr">{i + 1}．{y}</p><div class="q"><b>困った</b><span>{q}</span></div><div class="a"><b>そこで</b><span>{a}</span></div></div>' for i, (y, q, a) in enumerate(E)) + "</div>"
    body = f'''  <figure class="j3">{img("table", "全自動卓を真上から見たところ。4つの山がせり上がっている")}</figure>

  <h2 id="evo">最初に自動になったのは「積む」ではなく「裏返す」</h2>
  <p>手積みから、いきなり全自動になったわけではありません。先に生まれたのは、<strong>牌を裏返して混ぜるところだけを機械がやる半自動卓</strong>です。牌を全部裏向きにしてから混ぜると、ほしい牌を山に仕込むイカサマ（積み込み）ができなくなります。そのあとに出た、山まで積む卓を「<strong>全</strong>」自動と呼んでいます。ここからは、打っている人の困りごとの順に見ていきます。</p>
  {evo}

  <p>半自動卓で牌が回りながら裏返っていく様子は、<a href="https://www.youtube.com/watch?v=FpnvVRa_2_c" target="_blank" rel="noopener">麻雀卓ささきチャンネルの動画「半自動麻雀卓 マグジャンの動き」</a>で見られます。</p>

  <h2 id="how">牌を積む仕組み。洗濯機のように混ぜて、磁石で拾う</h2>
  <ol class="steps flow">
    <li><b>真ん中から、牌を落とす</b><small>打ち終わった牌を、開いた穴へ押し込む。</small></li>
    <li><b>ドラムの中で混ぜる</b><small>洗濯機のように回って、牌がばらばらになる。</small></li>
    <li><b>磁石で、1枚ずつ拾う</b><small>牌の中にも磁石が入っているので、吸い込み口にくっつく。向きもここで見分ける。</small></li>
    <li><b>17枚を2段に積む</b><small>これを4人分。山は卓のすぐ下で待つ。</small></li>
    <li class="goal"><b>ボタンで、せり上がる</b><small>牌は2組ある。1組で打っている間に、もう1組が積み上がっている。</small></li>
  </ol>
  <p>だから、全自動卓の牌には<strong>背の色が2種類</strong>あります。色がまざっていたら、前の局の牌が残っている合図です。</p>

  <h2 id="tenbou">点棒の数え方だけで、4つの方法がある</h2>
  {T(["方法", "しくみ", "弱いところ"], [["重さ", "箱に入れた点棒の重さで計算する", "ほかの物が入ると、ずれる"], ["電気", "点棒ごとに電気の通りやすさを変えて、見分ける", "汚れやサビで読みまちがえる"], ["ICチップ", "点棒の中のチップを読み取る", "その卓に合う点棒がいる"], ["点棒なし", "ボタンで点数をやり取りする", "慣れるまで、少し時間がかかる"]])}
  <p>点棒を使う卓も、使わない卓も、どちらも現在使われています。点棒の種類と本数は<a href="/blog-mahjong-dougu.html">麻雀の道具図鑑</a>にまとめています。</p>

  <h2 id="stuck">牌が詰まったら、まず電源を切る</h2>
  <p>詰まる原因で多いのは、点棒や小さなごみなど、<strong>牌ではない物</strong>が中に落ちることです。無理に回し続けると、牌や部品をいためます。雀荘なら店員を呼ぶ。自分の卓なら、電源を切ってから説明書のとおりに。飲み物は、卓の上ではなくわきの台に置きます。</p>

  <h2 id="left">それでも残った困りごとは、対局のあとの計算</h2>
  <p>牌を積む、点数を表示する、ドラをめくる。1つずつ機械がやってくれるようになりました。残ったのは、試合が終わったあとの<strong>ウマ・オカの計算と、順位の記録</strong>です。卓に出ている最後の点数を、そのまま入れてみてください。</p>
  {CTA}'''
    MA.page("blog-zenjidou-rekishi", "全自動卓の歴史", "【図解】全自動麻雀卓の歴史と仕組み｜半自動卓から、9つの「困った」で進化", "手積みと全自動の間にあった半自動卓（マグジャン）、磁石で牌を積むしくみ、サイコロがケースに入っている理由、点数表示の移り変わり（重さ・電気・ICチップ・点棒なし）、配牌まで自動になるまでを、困りごとと解決で図解しました。",
         ["先に<strong>裏返すだけの半自動卓</strong>、あとから<strong>山まで積む全自動卓</strong>。どちらも1970年代", "点数の表示は、<strong>重さ・電気・ICチップ・点棒なし</strong>の4つの方法がある", "牌は<strong>2組</strong>。打っている間に、次の山ができている"],
         [("evo", "裏返すのが先だった"), ("how", "牌を積む仕組み"), ("tenbou", "点棒の数え方"), ("stuck", "牌が詰まったら"), ("left", "残った困りごと"), ("faq", "よくある質問")],
         "ボタンを押すと、積み終わった山が出てくる。当たり前に見えるこの動きは、いくつもの困りごとを1つずつ直してきた結果です。", body,
         [("全自動麻雀卓はいつからありますか？", "東和製作所の「パイセッター」が1976年に開発され、1977年に発売されました。その前に、裏返して混ぜるところだけが自動の「半自動卓」がありました。"),
          ("半自動麻雀卓とは何ですか？", "スイッチを入れると、磁石の力で牌が回りながら次々と裏返り、混ざる卓です。山は手で積みます。牌が裏向きのまま混ざるので、積み込みを防ぐのにも役立ちます。1970年代のはじめから半ばに、「マグジャン」「オートジャン」が発売されました。発売の年は資料によって違います（1972年とするものと、1974〜75年とするものがあります）。"),
          ("全自動卓のサイコロは、なぜケースに入っているのですか？", "卓の中へ落ちるのを防ぐためです。全自動卓は牌を落とす穴が開くので、サイコロを卓の上で転がすと、牌といっしょに中へ入ってしまいます。"),
          ("全自動卓の牌には、なぜ磁石が入っているのですか？", "機械が1枚ずつ拾うためと、向きを見分けるためです。このため、手積み用の牌は全自動卓では使えません。磁石入りの牌そのものは、全自動卓より前の半自動卓のころからありました。"),
          ("全自動卓の牌は、なぜ2色あるのですか？", "1組で打っている間に、もう1組を卓の中で積むためです。背の色が違うので、まざってもすぐ分かります。")],
         [NJ, ("blog-mahjong-dougu", "麻雀の道具図鑑"), ("blog-rule-basics", "半荘・東風戦と牌の種類"), ("blog-score-mismatch", "点数が合わないときのチェックリスト")],
         '参考: <a href="https://ja.wikipedia.org/wiki/全自動麻雀卓" target="_blank" rel="noopener">Wikipedia「全自動麻雀卓」</a>・<a href="https://times.abema.tv/articles/-/8629397?page=1" target="_blank" rel="noopener">ABEMA TIMES のメーカー取材</a>・<a href="https://shop.taiyo-chemicals.co.jp/blog/?p=519" target="_blank" rel="noopener">大洋技研のブログ</a>・<a href="https://x.com/matsuokamori/status/1540505384669982720" target="_blank" rel="noopener">麻雀用具のマツオカ・もり主任の投稿（マグジャン）</a>・<a href="https://mahjong-item.jp/post-3716/" target="_blank" rel="noopener">麻雀グッズ研究所「全自動麻雀卓な歴史の話」</a>・<a href="https://mj-news.net/quiz/20190527124946" target="_blank" rel="noopener">麻雀ウォッチの歴史クイズ</a>（2026年12月22日に確認）。仕組みは機種で違います。', "牌は機械が積む。スコアの計算は、まじゃすこに。")
if __name__ == "__main__":
    F = dict(jansou=jansou, takushi=takushi)
    for k in sys.argv[1:] or F: F[k]()

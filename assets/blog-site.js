/* ==========================================================
   まじゃすこ ブログ共通スクリプト（/assets/blog-site.js）
   記事のメタ情報（カテゴリ・公開日・おすすめフラグ）はこのファイルの
   BLOG_POSTS だけで管理する。新しい記事を公開したら、
   ここに1件追加するだけで一覧・カテゴリページ・サイドバーに反映される。
   （お知らせ記事の場合は /news/feed.xml にも <item> を1件追加すること）

   使い方（HTML側）:
   - 一覧を出す場所:      <div class="post-list" data-post-list="all|mahjong|news|blog"></div>
   - カテゴリナビ:        <nav class="cat-nav" data-cat-nav="現在のカテゴリkey"></nav>
   - サイドバー:          <aside class="side" data-sidebar></aside>
   ========================================================== */

// カテゴリー（2026-10-28 作り直し・ユーザーの依頼「体系的に分けて見やすく」）。group: 'mahjong' の6つが麻雀の記事のテーマ。
// /mahjong/ は6テーマの記事をまとめた入口として残す（タブには出さない）。テーマの一覧ページ・記事のパンくずは tools/blog_cats.py が作る
const BLOG_CATS = {
  beginner: { name: 'はじめての麻雀',   url: '/beginner/', group: 'mahjong' },
  rules:    { name: 'ルールの深掘り',   url: '/rules/',    group: 'mahjong' },
  score:    { name: 'スコア・集計',     url: '/score/',    group: 'mahjong' },
  pro:      { name: 'Mリーグ・プロ',    url: '/pro/',      group: 'mahjong' },
  ai:       { name: 'AI・ゲーム',       url: '/ai/',       group: 'mahjong' },
  culture:  { name: '作品・カルチャー', url: '/culture/',  group: 'mahjong' },
  news:     { name: 'お知らせ', url: '/news/' },
  blog:     { name: '雑記',     url: '/blog/' }
};
const inCat = (p, cat) => cat === 'all' || p.cat === cat || (cat === 'mahjong' && BLOG_CATS[p.cat] && BLOG_CATS[p.cat].group === 'mahjong');

// 新しい順に並べる。recommended: true の記事が「今月のおすすめ記事」に出る（3〜4件を目安に手動で付け替える）
// 読みものの組（2026-11-06 ユーザーの指定）: LPの記事の案内とブログの横の列に同じ組を出す。正はここだけ（build_post_lists.js もここから読む）
// ic＝組の名前の左の丸いアイコン（色・絵）。more＝記事の一覧に無いページ（題名は各ページの h1 と同じ）
const READ_GROUPS = [
  { name: '初心者向け', ic: 'sprout', c: '#16A34A', urls: ['/blog-rule-basics.html', '/blog-yaku-ichiran.html', '/blog-score-table.html', '/blog-mleague-kansen.html'] },
  { name: 'Mリーグ・プロ情報', ic: 'trophy', c: '#7C3AED', urls: ['/blog-mleague-2026.html', '/blog-mleague-history.html', '/blog-dantai-rekishi.html', '/blog-mahjong-titles.html'] },
  { name: 'もっと上手くなりたい人向け', ic: 'up', c: '#E75620', urls: ['/blog-naga-guide.html', '/blog-pao.html', '/blog-mahjong-books.html', '/blog-pro-dantai-rules.html'] },
  { name: 'その他', ic: 'more', c: '#177083', urls: [], more: [
    { url: '/score-basics.html', cat: 'score', label: 'スコア・集計', title: '【初心者必見】麻雀のスコア計算の基本｜素点・ウマ・オカを実例で', thumb: '/assets/thumbs/score-basics.webp' },
    { url: '/faq.html', cat: 'rules', label: 'よくある質問', title: '【FAQ】まじゃすこのよくある質問｜使い方・ルール設定・データの保存', thumb: '/assets/thumbs/faq.webp' },
  ] },
];
const READ_ICON = {
  sprout: '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 21v-8" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M12 13C12 8.5 8.8 6 4.5 6c0 4.4 3 7 7.5 7Z" fill="currentColor"/><path d="M12 11.5C12 7.5 14.8 4.5 19.5 4.5c0 4.6-3 7-7.5 7Z" fill="currentColor"/></svg>',
  trophy: '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M7 4h10v5a5 5 0 0 1-10 0Z" fill="currentColor"/><path d="M7 6H4.5a3 3 0 0 0 3 4M17 6h2.5a3 3 0 0 1-3 4" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 14v3.5M8.5 20h7" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
  up: '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M4 17l5.5-5.5 3.5 3.5L20 8" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M14.5 8H20v5.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  more: '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><rect x="4" y="4" width="7" height="7" rx="1.6" fill="currentColor"/><rect x="13" y="4" width="7" height="7" rx="1.6" fill="currentColor"/><rect x="4" y="13" width="7" height="7" rx="1.6" fill="currentColor"/><rect x="13" y="13" width="7" height="7" rx="1.6" fill="currentColor" opacity=".55"/></svg>',
};
const BLOG_POSTS = [
  { url: '/blog-hanchan.html', cat: 'beginner', date: '2026.12.25', tag: '図解',
    title: '【図解】半荘と東風戦の違いとは？｜局数・時間・一荘戦を1枚のすごろくで',
    desc: '半荘は東場と南場の8局、東風戦は東場だけの4局。局数・時間・一荘戦との違いと、「東2局1本場」の読み方。' },
  { url: '/blog-naga-mizuchi.html', cat: 'ai', date: '2026.12.24', tag: 'NAGA',
    title: '【NAGA】新タイプ「ミズチ」とは？競技ルール専門のAIはトップ目でもリーチする｜解析のNPも値下げ',
    desc: '順位点と素点で競うルールの新タイプ。成績の差、トップ目でもリーチする理由、NPの値下げを要点だけ。' },
  { url: '/blog-jantama-tenjou.html', cat: 'ai', date: '2026.12.23', tag: '雀魂',
    title: '【雀魂】天上の戦とは？参加できるのは444人に1人｜魂天だけのレート戦を数字で読む',
    desc: '期間・ごほうび・設定と、参加できる人数の見積もり、新しいレーティングMRの読み方。' },
  { url: '/blog-jansou.html', cat: 'beginner', date: '2026.12.22', tag: '図解',
    title: '【初めての雀荘】フリーとセットの違い・料金の目安・ラス半の意味を図解',
    desc: '1人で行くフリーと友達と行くセット、料金の数え方、雀荘のことば、初めて行く日の流れ。' },
  { url: '/blog-zenjidou-rekishi.html', cat: 'beginner', date: '2026.12.22', tag: '図解',
    title: '【図解】全自動麻雀卓の歴史と仕組み｜半自動卓から、9つの「困った」で進化',
    desc: '手積みと全自動の間にあった半自動卓、磁石の役目、サイコロがケースに入っている理由。' },
  { url: '/blog-mleaguer-nenrei.html', cat: 'pro', date: '2026.12.22', tag: 'Mリーグ',
    title: '【2026-27】Mリーガー40人の年齢・誕生日一覧｜最年長と最年少は26歳差',
    desc: '最年長・最年少・平均年齢、チームの平均年齢、月ごとの誕生日カレンダー、同い年の選手。' },
  { url: '/blog-mleaguer-imyou.html', cat: 'pro', date: '2026.12.22', tag: 'Mリーグ',
    title: '【40人全員】Mリーガーの異名一覧｜「卓上の魔術師」は誰？二つ名をチーム別に',
    desc: '40人全員の異名をチーム別に。よく使われる言葉と、変わった異名も。' },
  { url: '/blog-mleague-yakuman.html', cat: 'pro', date: '2026.12.22', tag: 'Mリーグ',
    title: '【全34回】Mリーグで出た役満一覧｜誰が・いつ・何の役満をアガった？',
    desc: '開幕から出た役満を全部一覧に。役ごとの回数、多くアガった選手、その試合の着順。' },
  { url: '/blog-mleaguer-keireki.html', cat: 'pro', date: '2026.12.22', tag: 'Mリーグ',
    title: '【40選手】Mリーガーの前職・出身地・大学まとめ｜元医師・元証券マン・乃木坂46',
    desc: '前の仕事・芸能・お店・ネット麻雀、出身地、出身大学、プロ入りからMリーガーまでの年数。' },
  { url: '/blog-furiten.html', cat: 'rules', date: '2026.11.24', tag: '図解',
    title: '【図解】フリテンの3種類｜ロンできないのはいつまで？捨て牌・同巡内・リーチ後',
    desc: '捨て牌・同巡内・リーチ後の3種類を卓の図で。ロンできない期間、鳴かれた牌の見落とし、解き方と練習問題5問。' },
  { url: '/blog-ryukyoku.html', cat: 'rules', date: '2026.11.24', tag: '図解',
    title: '【一覧表】流局の種類6つ｜荒牌流局（荒牌平局）と九種九牌など途中流局の違い',
    desc: '荒牌平局と途中流局5つの条件、ノーテン罰符・親・本場の扱い、Mリーグと雀魂の違いを1枚の表に。' },
  { url: '/blog-machi-katachi.html', cat: 'rules', date: '2026.11.16', tag: '図解',
    title: '【保存版】麻雀の待ちの形一覧｜両面8枚から最大17枚待ちまで32形を図解',
    desc: '1面子1雀頭（4枚形）と2面子1雀頭（7枚形）に分けた32形を1枚の表に。初心者が覚える8形から中級者の形まで、待ちの牌と枚数を図で。' },
  { url: '/blog-mahjong-dougu.html', cat: 'beginner', date: '2026.11.14', tag: '図鑑',
    title: '【保存版】【図鑑】麻雀の道具図鑑｜牌・点棒・焼き鳥マークまで名前と読み方を1枚に',
    desc: '牌34種と赤牌・花牌・白ポッチ・金牌、白とカラーの点棒と黒棒、サイコロ・起家マーク・焼き鳥マーク・チップ・点箱・牌寄せを名前と読み方つきで。' },
  { url: '/blog-yaku-ranking.html', cat: 'rules', date: '2026.11.13', tag: 'ルール',
    title: '【データで見る】麻雀の役の出やすさランキング｜リーチは41.5%・四暗刻は2,720回に1回',
    desc: '天鳳の鳳凰卓のアガリ151万回から、全37役の出やすさを有効数字3桁で。役満が何半荘に1回出るかも。' },
  { url: '/blog-naki-tejun.html', cat: 'rules', date: '2026.11.11', tag: 'ルール',
    title: '【図解】ポン・チーの手順｜発声から打牌までの順番とMリーグ・プロ団体の決まりの違い',
    desc: '鳴きの5つの手順を上から見た卓の図で。Mリーグ・協会・最高位戦・RMUの決まりの違いと、雀荘での気をつけ方。' },
  { url: '/blog-sanma-score-table.html', cat: 'rules', date: '2026.11.11', tag: '三麻',
    title: '【早見表】三麻（三人麻雀）の点数表｜ツモ損あり・なしの2枚で子・親のツモがわかる',
    desc: '三麻の点数表をツモ損あり・なしの2枚で。ロンは四麻と同じ、違うのはツモの払いだけ。同じアガリを四麻と比べる表と、ツモ損なしの計算のしかたも。' },
  { url: '/blog-rule-joukyu.html', cat: 'rules', date: '2026.11.11', tag: 'ルール',
    title: '【保存版】打つ前に確認したい上級ルール22項目｜ダブル役満・国士の暗槓ロン・トビ寸前のリーチ・北抜き',
    desc: 'ダブル役満・国士の暗槓ロン・カンドラ・パオ・リーチ後のカン・アガリやめ、ローカル役、三麻の北抜き・花牌・赤・嶺上牌・ツモり切り・ツモ損を選択肢つきで。' },
  { url: '/blog-team-league.html', cat: 'score', date: '2026.11.06', tag: 'チーム戦',
    title: '【実例】麻雀をMリーグのようなチーム戦で楽しむ方法｜16人4チームの作り方と結果の共有',
    desc: '16人・4チームのチーム戦を、Excelなしで記録して共有する手順を実際の画面で。' },
  { url: '/blog-naga-guide.html', cat: 'ai', date: '2026.11.04', tag: '麻雀AI',
title: '【実演】麻雀AI「NAGA（ナーガ）」の使い方｜料金と雀魂の牌譜解析のやり方',
desc: 'NAGAの使い方を実際の解析レポートで実演。雀魂の牌譜の読み込み、プランとNP、解析画面の見方、7タイプとモデルの人。' },
{ url: '/blog-ai-haifu.html', cat: 'ai', date: '2026.10.28', tag: '麻雀AI',
    title: '【2026年】【10分でわかる】麻雀AIで牌譜を分析する方法｜雀魂MAKA・Mortal・NAGAの使い方と無料・有料',
    desc: '雀魂・天鳳・麻雀一番街の牌譜をAIで分析する手順。無料のMAKA・Mortal、有料のNAGAの違いと、AIの答えの読み方。' },
  { url: '/blog-mahjong-suuji.html', cat: 'rules', date: '2026.10.27', tag: 'ルール解説',
    title: '【マニアック】【図解】麻雀の「なぜこの数字？」に全部答える｜136枚・王牌14枚・満貫8,000点の理由',
    desc: '牌136枚、王牌14枚、翻＋2の場ゾロ、親1.5倍、満貫8,000点、積み棒300点、30,000点返し。数字の理由を計算で確かめます。' },
  { url: '/blog-sekai-mahjong.html', cat: 'culture', date: '2026.10.27', tag: '楽しむ',
    title: '【マニアック】【世界一周】麻雀は国でこんなに違う｜手牌16枚の台湾・ジョーカーのアメリカ・中国の公式ルール',
    desc: '中国の公式ルール（役81種類・8点縛り）、手牌16枚の台湾、ジョーカーと毎年変わるカードのアメリカなどを比較表で紹介。' },
  { url: '/blog-nichijougo.html', cat: 'culture', date: '2026.10.27', tag: '楽しむ',
    title: '【5分でわかる】日常で使う麻雀用語8選｜テンパる・安パイ・連チャンの元の意味',
    desc: 'テンパる、安パイ、連チャン、メンツ、リーチ、オーラス、チョンボ。麻雀での意味と日常での意味を国語辞典で確かめて紹介。' },
  { url: '/blog-ronjutsu.html', cat: 'rules', date: '2026.10.27', tag: 'ルール',
    title: '【プロ試験】麻雀ルールの論述問題8問｜解答例と採点のポイントつき',
    desc: 'ルールの考え方を説明する論述の練習問題8問。解答の例と採点のポイントつき。' },
  { url: '/blog-mleague-points.html', cat: 'pro', date: '2026.10.27', tag: 'Mリーグ',
    title: '【Mリーグ】【図解】ポイントは2回半分になる｜大逆転が起きる持ち越しの計算',
    desc: '半分持ち越しで逆転が起きる仕組みを、架空の6チームで最後まで計算。' },
  { url: '/blog-league-taikai.html', cat: 'score', date: '2026.10.27', tag: '運営',
    title: '【幹事必見】仲間内の麻雀大会・リーグ戦の作り方｜持ち越し方式で優勝者が変わる！全部・半分・リセットを計算',
    desc: '予選のポイントの持ち越し方で優勝者が変わる。同じ結果で計算して比べます。' },
  { url: '/blog-sanma-rules.html', cat: 'rules', date: '2026.10.27', tag: '三麻',
    title: '【図解】三麻のルールの分かれ目｜北抜き・花牌・白ぽっち・焼き鳥・ツモ損を牌の絵で',
    desc: '三麻の北抜き・ツモ損・抜く牌・チーの決め方。ツモの払い方を点数表で比べます。' },
  { url: '/blog-haitei.html', cat: 'rules', date: '2026.10.27', tag: 'ルール',
    title: '【知らないとチョンボ】海底・河底の決まり｜最後の1枚でカン・リーチ・鳴きはできる？',
    desc: '最後の1枚でカン・リーチ・鳴きができない理由と、海底が誰に回るかの計算。' },
  { url: '/blog-keishiki-tenpai.html', cat: 'rules', date: '2026.10.27', tag: 'ルール',
    title: '【図解】形式テンパイ・空テンはテンパイになる？｜ノーテン罰符3,000点の分け方',
    desc: '役なしのテンパイ・待ちを使い切ったテンパイの扱いと、ノーテン罰符の分け方。' },
  { url: '/blog-kuikae.html', cat: 'rules', date: '2026.10.27', tag: 'ルール',
    title: '【知らないとアガリ放棄】喰い替えとは｜鳴いたあとに切れない牌を図でひと目で',
    desc: '鳴いた直後に切れない牌。現物とスジの喰い替えを牌の図と練習問題で。' },
  { url: '/blog-riichi-ankan.html', cat: 'rules', date: '2026.10.27', tag: 'ルール',
    title: '【判定チャート】リーチ後の暗槓、していい？だめ？｜3つの質問と手牌の例でわかる',
    desc: 'リーチ後の暗槓は、待ちと組み方が変わらないときだけ。できる例・できない例を手牌で。' },
  { url: '/blog-pao.html', cat: 'rules', date: '2026.10.27', tag: 'ルール',
    title: '【図解】責任払い（パオ）とは？｜大三元・大四喜で誰がいくら払う？雀魂のルールも',
    desc: '大三元・大四喜・四槓子のパオが成り立つ条件と、ツモ・ロン・積み棒・ダブル役満の払い方を計算問題6問で。' },
  { url: '/blog-yakuman-rules.html', cat: 'rules', date: '2026.10.27', tag: 'ルール',
    title: '【一覧表】麻雀の役満一覧 全12種｜形・点数・出やすさとダブル役満の違い',
    desc: '四暗刻単騎・国士無双13面待ちはダブル役満か、国士無双で暗槓をロンできるか。Mリーグ・雀魂・天鳳の違いを表で比べます。' },
  { url: '/blog-mahjong-anime.html', cat: 'culture', date: '2026.10.27', tag: '楽しむ',
    title: '【2026年】麻雀アニメおすすめ7選｜咲・アカギ・ぽんのみちはどこで見られる？配信一覧',
    desc: '麻雀アニメ7作品と、U-NEXT・dアニメストア・Huluのどこで見られるかを表で整理。' },
  { url: '/blog-mahjong-manga.html', cat: 'culture', date: '2026.10.27', tag: '楽しむ',
    title: '【2026年】麻雀漫画おすすめ10選｜咲・アカギ・天・哲也…好みで選ぶ最初の1冊',
    desc: '有名な麻雀漫画10作品の紹介と、アニメ化・実写化の一覧、紙・電子書籍で読む方法。' },
  { url: '/blog-rule-wakareme.html', cat: 'rules', date: '2026.10.27', tag: 'ルール',
    title: '【どっち派？】麻雀ルールの分かれ目6選｜ダブ東は2符か4符か・ダブロンか頭ハネか',
    desc: 'ダブ東の雀頭は2符か4符か、ダブロンか頭ハネか、喰いタン・途中流局・同点・トビ。両方の考え方の良さと点数の例で比べます。' },
  { url: '/blog-local-yaku.html', cat: 'rules', date: '2026.10.26', tag: '役',
    title: '【マニアック】ローカル役満・ローカル役一覧｜八連荘・大車輪・紅孔雀を牌の絵で（中国・台湾の役も）',
    desc: '八連荘・大車輪・紅孔雀などのローカル役満と、中国・台湾の麻雀の特別な役。牌の並びの例つき。' },
  { url: '/blog-mahjong-kanji.html', cat: 'beginner', date: '2026.10.23', tag: '用語',
    title: '【5分でわかる】麻雀用語の漢字の意味｜「混」と「清」がわかると役の名前が一気に覚えられる',
    desc: '混と清、么九と断么九、七対子のチー＝7。同じ字でつながる役や言葉を、漢字の意味で整理。' },
  { url: '/blog-machi-dojo.html', cat: 'rules', date: '2026.10.23', tag: '練習問題',
    title: '【上達】【練習問題14問】麻雀の待ち当て道場｜三面張・ノベタン・エントツを見抜く',
    desc: '多面張の練習問題14問と、三面張・ノベタン・エントツなど強い形。待ちの牌ごとの分け方つき。' },
  { url: '/blog-mahjong-yougoshu.html', cat: 'beginner', date: '2026.10.23', tag: '用語集',
    title: '【完全版】麻雀用語集137語｜読み方つき・五十音順で正式名称・通称・俗語がひと目でわかる',
    desc: '137語を五十音順に。すべて読み方つきで、正式名称・一般的な言い方・俗語を色分け。正式名称とふだんの言い方の対応も。' },
  { url: '/blog-dantai-rekishi.html', cat: 'pro', date: '2026.10.23', tag: 'プロ団体',
    title: '【年表】麻雀プロ団体の歴史｜連盟・最高位戦・協会・RMU・麻将連合の成り立ちと代表',
    desc: '5団体の系譜を年表で。各団体の年表・代表の移り変わり（小島武夫→灘麻太郎→森山茂和など）と、公式サイト・X・YouTube。' },
  { url: '/blog-mahjong-yougo.html', cat: 'beginner', date: '2026.10.23', tag: '正式名称',
    title: '【プロ試験】麻雀の正式名称80語を図で覚える｜漢字と読み方・暗記モードつき',
    desc: '洗牌・開門・荘家・副露など80語を漢字・読み方・意味と図で。読み方を隠せる暗記モードつき（プロテスト対策にも）。' },
  { url: '/blog-mleague-kansen.html', cat: 'pro', date: '2026.10.23', tag: 'Mリーグ',
    title: '【初心者向け】Mリーグ観戦ガイド｜卓の見方7つ・実況の言葉・ポイントのしくみ',
    desc: '卓を上から見た図で、見るところを7つにしぼって説明。実況でよく聞く言葉16個と、Mリーグのポイントのしくみも。' },
  { url: '/blog-yaku-ichiran.html', cat: 'beginner', date: '2026.10.23', tag: '役一覧',
    title: '【保存版】麻雀の役一覧 全38役｜翻数・鳴いたときの翻数を牌の絵でひと目で',
    desc: '1翻〜役満の全38役を、翻数と鳴いたときの翻数、牌の並びの例つきで。1枚の一覧表（画像・印刷用PDF）つき。' },
  { url: '/blog-mahjong-game-apps.html', cat: 'ai', date: '2026.10.21', tag: 'ゲームアプリ',
    title: '【2026年】麻雀ゲームアプリおすすめ7選｜雀魂・天鳳・MJ・麻雀格闘倶楽部を目的別に比較',
    desc: '雀魂・天鳳・MJ・麻雀格闘倶楽部など7つを、App Storeの評価と特徴で比較。目的別の選び方も。' },
  { url: '/blog-mahjong-youtube.html', cat: 'culture', date: '2026.10.21', tag: 'YouTube',
    title: '【上達】【レベル別】麻雀が強くなるYouTube｜未経験〜上級者の勉強動画とMリーグ公式チャンネル',
    desc: '未経験〜上級者のレベル別に、勉強に使える動画を埋め込みで紹介。Mリーグ・団体の公式とMリーガーのチャンネルも一覧に。' },
  { url: '/blog-mahjong-books.html', cat: 'culture', date: '2026.10.21', tag: '麻雀の本',
    title: '【2026年】【レベル別】麻雀のおすすめ本19冊｜最初の1冊から上級者の理論書まで',
    desc: '未経験・初心者・中級者・上級者の4段階で19冊。入門書から何切る、押し引き、データの戦術書、2026年の新刊まで。' },
  { url: '/blog-meet-mleaguer.html', cat: 'pro', date: '2026.10.21', tag: 'Mリーグ',
    title: '【Mリーグ】Mリーガーに会える場所まとめ【2026-27】｜パブリックビューイング・撮影会・一緒に打てるイベント',
    desc: 'PVツアーと撮影会、全40選手が登場するプレミアムナイト、一緒に打てるイベント、雀荘のゲスト来店。情報の集め方とマナーも。' },
  { url: '/blog-mahjong-pro.html', cat: 'pro', date: '2026.10.21', tag: '麻雀プロ',
    title: '【2027年】麻雀プロ試験の日程・受験料・内容｜プロになるには？団体別に比較',
    desc: '5団体の入り方と試験の実施例、必要な知識と例題（点数計算・何切る）、プロになってからリーグを上がる道まで。' },
  { url: '/blog-mahjong-titles.html', cat: 'pro', date: '2026.10.21', tag: 'タイトル戦',
    title: '【2026年】麻雀のタイトル戦と今のタイトル保持者｜鳳凰位・最高位・雀王・最強位',
    desc: '各団体の最高峰から団体をこえる大会まで、主なタイトル戦と2026年10月時点の保持者を表でまとめました。' },
  { url: '/blog-mleague-2026.html', cat: 'pro', date: '2026.10.21', tag: 'Mリーグ',
    title: '【完全版】Mリーグ2026-27ガイド｜全10チーム40選手・ルール・試合の流れを1ページで',
    desc: '今季の全10チーム・40選手、ドラフトでの入れ替わり、ルール、シーズンの流れと見方。各チームの公式ページへのリンクつき。' },
  { url: '/blog-mleague-history.html', cat: 'pro', date: '2026.10.21', tag: 'Mリーグ',
    title: '【年表】Mリーグ歴代優勝チーム一覧｜初代優勝からMVP・全シーズンの順位まで',
    desc: '歴代優勝チームとMVP、各シーズンのファイナル順位、チーム数・試合数・勝ち上がりの仕組みの変化を表で振り返ります。' },
  { url: '/blog-pro-dantai-rules.html', cat: 'pro', date: '2026.10.21', tag: 'プロ団体',
    title: '【プロ・上級者必見】麻雀プロ団体のルールの違い｜連盟・最高位戦・協会・RMU・麻将連合とMリーグを比較',
    desc: '5つのプロ団体の特徴と、一発・裏ドラ・順位点・持ち点の違いを比較表で。友人同士で試すときの設定まで。' },
  { url: '/blog-mahjong-ai.html', cat: 'ai', date: '2026.10.21', tag: '麻雀AI',
    title: '【5分でわかる】麻雀AIの違い｜NAGA・Mortal・MAKA・Suphx・LuckyJ、使えるのはどれ？',
    desc: '使えるAIと記録を残したAIの違い、対応する牌譜と料金の形、遊んでいる場所ごとの使い分け、牌譜が残らない対面のセット麻雀の振り返り方まで。' },
  { url: '/news/nakama-page.html', cat: 'news', date: '2026.10.13', tag: '新機能',
    title: '仲間ページを追加しました｜定例会の通算順位・成績表・総当たり表をみんなで見る',
    desc: 'いつものメンバーで打った複数のゲームを1つのページにまとめ、通算順位・成績表・総当たり表・2人の対戦をメンバー全員で見られる「仲間ページ」を追加しました。作り方、名簿と連携の考え方、権限の違いまで説明します。' },
  { url: '/news/mypage-stats.html', cat: 'news', date: '2026.10.13', tag: '新機能',
    title: 'マイページを追加しました｜Googleログインで記録を残し、自分の成績とスコアの推移を見る',
    desc: 'Googleでログインすると、参加したゲームが機種変更しても消えずに残り、平均着順・通算スコア・トップ率などの成績と、年・月・日ごとのスコアの推移、相手ごとの対戦成績が見られるようになりました。' },
  { url: '/news/kiroku-kakutei.html', cat: 'news', date: '2026.10.13', tag: '新機能',
    title: '記録の確定を追加しました｜対局の終了から12時間で、試合の結果は誰も書き換えられなくなります',
    desc: '共有URLを知っている人なら誰でも入力できる仕組みのまま、終わった試合の結果を守るため、対局の終了から12時間（終了しなくても最後の入力から24時間）で記録が確定し、誰も書き換えられなくなるようにしました。' },
  { url: '/blog-season-ranking.html', cat: 'score', date: '2026.09.25', tag: '遊び方ガイド', tagStyle: 'orange', recommended: true,
    title: '【集計係必見】麻雀仲間の通算成績と相性のつけ方｜「あの人に勝てない」を数字で確かめる',
    desc: '何日分かの成績を1年分・大会の2日間分としてまとめるときの決め方と、相手ごとの成績（相性）の読み方を計算例つきで解説。三麻・四麻の分け方、ルールが違う日の扱い、規定試合数、直接対決とスコア差の違いまで。' },
  { url: '/blog-score-examples.html', cat: 'score', date: '2026.08.25', tag: 'スコア計算入門', recommended: true,
    title: '【完全版】麻雀のスコア計算 実例12パターン｜同点・トビ・三麻・チョンボまで全部計算',
    desc: 'ウマ・オカ込みのスコア計算を、実際の持ち点から途中式ごと12パターン計算しました。同点の山分け、トビ、三麻、チョンボ罰符、複数試合の累計まで。数字はすべてアプリの計算ロジックと突き合わせて検証済みです。' },
  { url: '/blog-house-rules.html', cat: 'rules', date: '2026.08.25', tag: '遊び方ガイド', tagStyle: 'orange', recommended: true,
    title: '【揉めない】セット麻雀のルールの決め方｜打つ前に決める10項目チェックリスト',
    desc: '仲間内の麻雀で揉めるのは、始まる前に決めていなかったことが原因です。持ち点・返し点・ウマ・同点の扱い・終了時の供託など、打ち始める前に決めるべき10項目を判断材料つきでまとめました。' },
  { url: '/blog-score-mismatch.html', cat: 'score', date: '2026.08.25', tag: 'スコア計算入門',
    title: '【チェックリスト】麻雀の点数が合わない！原因はズレ幅でわかる｜集計係の確認手順',
    desc: '半荘の点棒の合計が合わない、スコアの合計が0にならない。そんなときに上から順に潰していける実践チェックリストです。ズレ幅から原因を特定する方法と、二度と起こさないための予防策をまとめました。' },
  { url: '/blog-mawashi-uchi.html', cat: 'score', date: '2026.08.25', tag: '遊び方ガイド', tagStyle: 'orange',
    title: '【5人以上】麻雀の抜け番とは？｜5人・6人・7人の回し方と公平な成績の見方',
    desc: '5人・6人・7人と卓が1つのときの抜け番の回し方を、人数別の一巡表つきで解説します。試合数が違う人同士の成績をどう比べるか（合計・平均・平均着順の使い分け）まで扱います。' },
  { url: '/news/hikitsugi-url.html', cat: 'news', date: '2026.08.07', tag: '新機能',
    title: '機種変更しても履歴が引き継げる「引き継ぎURL」を追加しました',
    desc: '「引き継ぎURL」を作っておけば、機種変更やブラウザの変更をしてもURLを開くだけで履歴がまるごと戻ります。会員登録は不要。あわせて、うっかり削除を「元に戻す」機能も追加しました。' },
  { url: '/blog-shukei-gakari.html', cat: 'blog', date: '2026.07.13', tag: '体験談', tagStyle: 'orange', recommended: true,
    title: '【体験談】麻雀の集計係を10年やってわかった、手書きスコア記録の限界',
    desc: '暗算が得意な私でも、10年間で何度も集計を間違えました。合計が合わない・犯人さがし・読めない字・ぐちゃぐちゃの修正跡……手書きスコア記録の失敗談と解決策を実体験で語ります。' },
  { url: '/blog-team-tournament.html', cat: 'score', date: '2026.07.13', tag: '遊び方ガイド', tagStyle: 'orange',
    title: '【幹事必見】麻雀を10人以上で楽しむ方法｜チーム対抗戦・トーナメントの開き方と蛇行ドラフト',
    desc: 'お盆や年末年始に10人以上で麻雀を楽しむには？チーム対抗戦・トーナメント・回し打ちランキングの3つの遊び方と、卓割り・抜け番・集計など運営のコツを実体験から紹介します。' },
  { url: '/news/csv-export.html', cat: 'news', date: '2026.07.14', tag: '新機能',
    title: '試合結果をCSVで書き出せるようになりました',
    desc: '試合結果をワンタップでCSVファイルとしてダウンロードできるようになりました。Excelやスプレッドシートに取り込んで、オリジナルの集計表や年間ランキングづくりに使えます。' },
  { url: '/news/update-2026-07.html', cat: 'news', date: '2026.07.10', tag: 'アップデート',
    title: '大型アップデートのお知らせ｜チーム戦・チップ記録・最大40人の回し打ちに対応しました',
    desc: 'チーム戦モード、チップの記録、メンバー3〜40人の回し打ち対応など、まじゃすこの大型アップデート内容を紹介します。' },
  { url: '/blog-manner.html', cat: 'beginner', date: '2026.07.08', tag: 'ルール解説',
    title: '【初心者必見】麻雀の準備とマナー｜持ち物リスト・チョンボ・揉めやすいNG所作',
    desc: '友人と麻雀を始めるときの持ち物リストと幹事の段取り、打つときのマナー、チョンボと途中流局の扱いを1ページにまとめました。' },
  { url: '/blog-rule-basics.html', cat: 'beginner', date: '2026.07.08', tag: 'ルール解説',
    title: '【初心者向け】麻雀のルールの基本｜対局の流れ・親と子・牌の種類と読み方を図解',
    desc: '半荘・東風戦の違い、局・親・本場・流局といった対局の流れと、萬子・索子・筒子・字牌の種類と読み方、136枚そろっているかの確かめ方まで。' },
  { url: '/blog-app-guide.html', cat: 'score', date: '2026.07.07', tag: 'アプリの選び方', tagStyle: 'orange',
    title: '【2026年】麻雀のスコア記録アプリの選び方｜5つのポイントと主要アプリの比較',
    desc: '比較すべき5つの軸と、主なスコア記録アプリ7つを実際に比べた表（2026年10月時点）。目的別の選び方まで。' },
  { url: '/blog-sanma-yonma.html', cat: 'beginner', date: '2026.07.07', tag: 'ルール解説',
    title: '【早見表】三麻と四麻の違い｜持ち点35,000点・ウマオカ・牌の数・ツモ損を図解',
    desc: '牌の構成、持ち点・返し点、ウマの設定まで、3人麻雀ならではの違いを4人麻雀と比較しながら解説します。' },
  { url: '/blog-yaku-list.html', cat: 'beginner', date: '2026.07.07', tag: '役一覧',
    title: '【初心者がまず覚える】麻雀の役10個・リーチ・ドラ・鳴き｜全部牌の絵で解説',
    desc: '麻雀を始めたらまず覚えたい、役・リーチ・ドラ・鳴きの4つを1ページにまとめました。基本の役10選、リーチのかけ方とフリテン、ドラの種類と数え方、ポン・チー・カンの違いまで。' },
  { url: '/blog-score-table.html', cat: 'beginner', date: '2026.07.07', tag: '点数表',
    title: '【完全保存版】麻雀の点数早見表｜子・親のロン・ツモ（オール）と符計算・満貫以上を1枚で',
    desc: '子・親のロン・ツモを20〜110符で一覧。親のツモ（○○オール）、符計算のやり方と計算ツール、満貫以上も1ページで。' },
  { url: '/blog-uma-oka.html', cat: 'score', date: '2026.07.06', tag: 'スコア計算入門',
    title: '【図解】麻雀のウマ・オカ・素点とは？｜意味と計算のしかたを例でひと目で',
    desc: 'ウマ・オカ・返し点・素点とは何かを、具体的な数字の例つきで初心者向けに解説します。' },
  { url: '/blog-why-majasco.html', cat: 'blog', date: '2026.07.06', tag: '開発ストーリー', tagStyle: 'orange',
    title: '【開発秘話】麻雀のスコア計算が面倒で『まじゃすこ』を作った話',
    desc: '対局後の計算が面倒、紙のスコアシートは読みにくい……。そんな不満から無料の麻雀スコア記録アプリを作りました。' }
];

(function () {
  const escHtml = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const byDateDesc = (a, b) => b.date.localeCompare(a.date);

  // 題名は「｜」の前を太字の見出し、後ろを次の行に細く小さく（2026-10-31 一覧は題名と絵だけ・引き算）
  const titleHtml = t => { const [m, ...r] = t.split('｜'); return escHtml(m) + (r.length ? `<span class="pc-sub">${escHtml(r.join('｜'))}</span>` : ''); };
  function cardHtml(p) {
    // 左の絵＝記事ごとの絵（assets/thumbs/・tools/make_thumbs.py）。カテゴリの色は名前の色で見せる
    const th = p.thumb || '/assets/thumbs/' + p.url.split('/').pop().replace('.html', '') + '.webp';
    return `<a class="post-card has-thumb cat-${p.cat}" href="${p.url}">
      <span class="pc-thumb"><img src="${th}" alt="" width="320" height="240" loading="lazy" decoding="async"></span>
      <div class="pc-body"><span class="pc-meta"><span class="pc-cat">${p.label || BLOG_CATS[p.cat].name}</span>${p.date ? `<span class="date">${p.date}</span>` : ''}</span>
      <h2>${titleHtml(p.title)}</h2></div>
    </a>`;
  }
  // カテゴリのカード（絵・名前・記事の数）。tools/build_post_lists.js と同じマークアップ
  function catNavHtml(active) {
    const items = [['all', 'すべて', '/blog.html']].concat(Object.keys(BLOG_CATS).map(k => [k, BLOG_CATS[k].name, BLOG_CATS[k].url]));
    const count = k => BLOG_POSTS.filter(p => k === 'all' || p.cat === k).length;
    const tab = ([k, label, url], i) => `<a class="cat-tab cat-${k}${k === active ? ' on' : ''}" href="${url}"${k === active ? ' aria-current="page"' : ''}>${i ? `<i class="ct-no">${String(i).padStart(2, '0')}</i>` : ''}<span class="ct-n">${label}</span><span class="cnt">${count(k)}</span></a>`;
  // 目次の形（2026-12-02 ユーザーの指定）: 見出し「テーマ」の右に「すべて」、下に番号つきのテーマを2列（PCは4列）
  return '<div class="cat-nav-inner cat-toc"><div class="toc-h"><span>テーマ</span>' + tab(items[0], 0) + '</div><div class="toc-g">' + items.slice(1).map((it, i) => tab(it, i + 1)).join('') + '</div></div>';
  }
  // サイドバーの1行（2026-10-27 作り直し）: 記事の絵・題名（｜の前を太く、後ろを小さく）・カテゴリの色の札・日付。
  // rank＝おすすめの順番（絵の角に番号）、isNew＝30日以内の記事に「新着」
  function sideItem(p, rank = 0) {
    const th = '/assets/thumbs/' + p.url.split('/').pop().replace('.html', '') + '.webp';
    const main = p.title.split('｜')[0]; // 横の列は題名の前半だけ（後半の補足は出さない＝引き算。2026-10-31）
    const ms = Date.parse(p.date.replace(/\./g, '-'));
    const isNew = ms && Date.now() - ms < 30 * 864e5;
    return `<li><a class="sb-it cat-${p.cat}" href="${p.url}">
      <span class="sb-th"><img src="${th}" alt="" width="320" height="240" loading="lazy" decoding="async">${rank ? `<b class="sb-rk">${rank}</b>` : ''}</span>
      <span class="sb-tx"><span class="sb-meta"><i class="sb-cat">${BLOG_CATS[p.cat].name}</i>${isNew ? '<i class="sb-new">新着</i>' : ''}<time>${p.date}</time></span>
        <b class="sb-tt">${escHtml(main)}</b></span></a></li>`;
  }
  const SB_ICON = {
    star: '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="m12 3.2 2.6 5.4 5.9.8-4.3 4.1 1 5.9-5.2-2.8-5.2 2.8 1-5.9-4.3-4.1 5.9-.8Z" fill="currentColor"/></svg>',
    bell: '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 3a6 6 0 0 0-6 6v3.6L4.4 15.4A1 1 0 0 0 5.3 17h13.4a1 1 0 0 0 .9-1.6L18 12.6V9a6 6 0 0 0-6-6Zm-2.4 15.5a2.5 2.5 0 0 0 4.8 0Z" fill="currentColor"/></svg>',
    share: '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="6" cy="12" r="2.6" fill="currentColor"/><circle cx="17.5" cy="6" r="2.6" fill="currentColor"/><circle cx="17.5" cy="18" r="2.6" fill="currentColor"/><path d="m8 11 7.5-4M8 13l7.5 4" stroke="currentColor" stroke-width="1.8"/></svg>',
  };
  // 読みものの組の見出し（丸い色のアイコン＋名前）。LP（build_post_lists.js）も同じマークアップ
  const readHead = (g, tag) => `<div class="sb-head rd-head" style="--rc:${g.c}"><span class="sb-ic">${READ_ICON[g.ic]}</span><${tag}>${g.name}</${tag}></div>`;
  function sideItemMore(m) {
    return `<li><a class="sb-it cat-${m.cat}" href="${m.url}">
      <span class="sb-th"><img src="${m.thumb}" alt="" width="320" height="240" loading="lazy" decoding="async"></span>
      <span class="sb-tx"><span class="sb-meta"><i class="sb-cat">${m.label}</i></span>
        <b class="sb-tt">${escHtml(m.title.split('｜')[0])}</b></span></a></li>`;
  }
  const sbHead = (ic, title, sub) => `<div class="sb-head sb-${ic}"><span class="sb-ic">${SB_ICON[ic]}</span><h2>${title}</h2>${sub ? `<small>${sub}</small>` : ''}</div>`;

  // 全ブログ/固定ページ共通: LP（トップ）と同じ見た目のヘッダー・フッターに差し替える。
  // 各HTMLに書かれた静的なヘッダー/フッターはJS無効時のフォールバック。
  // デザインを変えるときはこの関数だけ直せば全ページに反映される
  // ---- SNSアカウント（2026-10-22）: 記事で紹介する公式アカウント。URLは公式サイト・記事で確かめたものだけ足す ----
  // アイコンは App Store の公式のアプリのアイコン（Apple の Search API の画像。2026-10-22 ユーザーの依頼）
  const SNS_ICON = {
    x: '<img src="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/21/99/a9/2199a9db-0dc2-305f-7b8f-a5bc80258dbf/ProductionAppIcon-0-0-1x_U007emarketing-0-8-0-0-0-85-220.png/128x128bb.jpg" alt="X" width="40" height="40" loading="lazy">',
    ig: '<img src="https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/01/2d/b1/012db1a7-249a-86e8-f025-72491c2a6475/Prod-0-0-1x_U007epad-0-0-0-1-0-0-sRGB-85-220.png/128x128bb.jpg" alt="Instagram" width="40" height="40" loading="lazy">',
    yt: '<img src="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/cf/ba/d3/cfbad38b-4063-8c53-7905-955799cb51fa/logo_youtube_2024_q4_color-0-0-1x_U007emarketing-0-0-0-7-0-0-0-85-220.png/128x128bb.jpg" alt="YouTube" width="40" height="40" loading="lazy">',
    tt: '<img src="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/f5/0b/1e/f50b1ee7-b1a4-14f0-e9cf-3aaaa816c11b/TikTok_AppIcon26-0-0-1x_U007epad-0-1-0-85-220.png/128x128bb.jpg" alt="TikTok" width="40" height="40" loading="lazy">',
  };
  const SNS_ACCOUNTS = {
    majasco_x: { pf: 'x', name: 'まじゃすこ', tag: 'このサイトの公式', handle: '@majasco_jp', url: 'https://x.com/majasco_jp',
      desc: '新しい機能のお知らせ、集計を楽にする使い方のコツ、ブログの新しい記事', go: 'Xでフォローする' },
    majasco_ig: { pf: 'ig', name: 'まじゃすこ', tag: 'このサイトの公式', handle: '@majasco_jp', url: 'https://www.instagram.com/majasco_jp/',
      desc: '画面の画像で見る使い方（入力・共有・成績）、ウマ・オカなどの用語の図解', go: 'Instagramでフォローする' },
    mleague_x: { pf: 'x', name: 'Mリーグ', tag: 'リーグ公式', handle: '@m_league_', url: 'https://x.com/m_league_',
      desc: '試合の予定と結果、イベント・チケットの発表。会場の解説者など直前のお知らせもここに出る', go: 'Xでアカウントを見る' },
  };
  function snsCardHtml(key) {
    const a = SNS_ACCOUNTS[key];
    if (!a) return '';
    const host = a.url.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '');
    return `<div class="sns-card"><span class="sns-ic ${a.pf}">${SNS_ICON[a.pf]}</span><div class="sns-body">`
      + `<div class="sns-top"><b>${a.name}</b><span class="sns-tag">${a.tag}</span></div>`
      + `<span class="sns-handle">${a.pf === 'x' ? 'X' : 'Instagram'}・${a.handle}</span>`
      + `<p class="sns-desc">${a.desc}</p>`
      + `<a class="sns-url" href="${a.url}" target="_blank" rel="noopener"><small>${a.go}</small>${host}</a></div></div>`;
  }
  // フッターの中身（2026-10-27〜）。tools/site_footer.py の FOOT と1文字も違わないこと（あちらが assert で確かめる）。見た目は /assets/site-foot.css
  const FOOT_HTML = '<div class="ft"><a class="ft-brand" href="/"><img src="/assets/favicon.png" alt="" width="40" height="40"><span><b>まじゃすこ</b><small>麻雀のスコア記録を、スマホでかんたんに</small></span></a><div class="ft-sns"><a href="https://x.com/majasco_jp" target="_blank" rel="noopener" aria-label="まじゃすこ公式X（@majasco_jp）"><img src="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/21/99/a9/2199a9db-0dc2-305f-7b8f-a5bc80258dbf/ProductionAppIcon-0-0-1x_U007emarketing-0-8-0-0-0-85-220.png/128x128bb.jpg" alt="X" width="40" height="40" loading="lazy"></a><a href="https://www.instagram.com/majasco_jp/" target="_blank" rel="noopener" aria-label="まじゃすこ公式Instagram（@majasco_jp）"><img src="https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/01/2d/b1/012db1a7-249a-86e8-f025-72491c2a6475/Prod-0-0-1x_U007epad-0-0-0-1-0-0-sRGB-85-220.png/128x128bb.jpg" alt="Instagram" width="40" height="40" loading="lazy"></a><a href="https://www.youtube.com/channel/UCtKx9P9s2Yo1hjTs0c6ytlQ" target="_blank" rel="noopener" aria-label="まじゃすこ公式YouTubeチャンネル"><img src="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/cf/ba/d3/cfbad38b-4063-8c53-7905-955799cb51fa/logo_youtube_2024_q4_color-0-0-1x_U007emarketing-0-0-0-7-0-0-0-85-220.png/128x128bb.jpg" alt="YouTube" width="40" height="40" loading="lazy"></a><a href="https://www.tiktok.com/@majasco_jp" target="_blank" rel="noopener" aria-label="まじゃすこ公式TikTok（@majasco_jp）"><img src="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/f5/0b/1e/f50b1ee7-b1a4-14f0-e9cf-3aaaa816c11b/TikTok_AppIcon26-0-0-1x_U007epad-0-1-0-85-220.png/128x128bb.jpg" alt="TikTok" width="40" height="40" loading="lazy"></a></div><nav class="ft-cols" aria-label="サイトのリンク"><div><b>使う</b><a href="/">トップ</a><a href="/score-basics.html">スコア計算の基本</a><a href="/faq.html">よくある質問</a></div><div><b>読む</b><a href="/blog.html">麻雀のひろば</a><a href="/mleague/">今季のMリーグ</a><a href="/news/">お知らせ</a><a href="/news/feed.xml">お知らせRSS</a></div><div><b>このサイトについて</b><a href="/about.html">運営者について</a><a href="/contact.html">お問い合わせ</a><a href="/terms.html">利用規約</a><a href="/privacy.html">プライバシーポリシー</a></div></nav><div class="ft-copy">© 2026 まじゃすこ</div></div>';
  // 公式SNS（記事の最後・右の列）: アイコンだけ（2026-10-27 ユーザーの依頼「説明文はいらない」）
  const SNS_ICONS_HTML = (size) => `<div class="sns-icons">`
    + `<a href="https://x.com/majasco_jp" target="_blank" rel="noopener" aria-label="まじゃすこ公式X（@majasco_jp）">${SNS_ICON.x.replace(/40/g, size)}</a>`
    + `<a href="https://www.instagram.com/majasco_jp/" target="_blank" rel="noopener" aria-label="まじゃすこ公式Instagram（@majasco_jp）">${SNS_ICON.ig.replace(/40/g, size)}</a>`
    + `<a href="https://www.youtube.com/channel/UCtKx9P9s2Yo1hjTs0c6ytlQ" target="_blank" rel="noopener" aria-label="まじゃすこ公式YouTubeチャンネル">${SNS_ICON.yt.replace(/width="40" height="40"/, `width="${size}" height="${size}"`)}</a>`
    + `<a href="https://www.tiktok.com/@majasco_jp" target="_blank" rel="noopener" aria-label="まじゃすこ公式TikTok（@majasco_jp）">${SNS_ICON.tt.replace(/width="40" height="40"/, `width="${size}" height="${size}"`)}</a></div>`;
  function renderChrome() {
    if (!document.querySelector('link[href="/assets/site-foot.css"]')) {
      const ln = document.createElement('link'); ln.rel = 'stylesheet'; ln.href = '/assets/site-foot.css'; document.head.appendChild(ln);
    }
    const st = document.createElement('style');
    st.textContent = `
      .site-head { background: #fff; border-bottom: 1px solid #eef3f2; position: relative; z-index: 50; } /* LPのヘッダーと同じ：上に残らない・細くならない（2026-11-06 ユーザーの指定） */
      .site-head .site-head-inner { position: relative; max-width: 960px; margin: 0 auto; padding: 8px 56px; display: flex; align-items: center; justify-content: center; transition: padding .2s; }
      .site-head .brand img { height: 48px; vertical-align: middle; transition: height .2s; }
      .site-head .head-lp-link { position: absolute; left: 10px; top: 50%; transform: translateY(-50%); display: flex; align-items: center; gap: 3px; height: 30px; box-sizing: border-box; font-size: 11px; font-weight: 800; line-height: 1; color: #177083; background: #EEF7F4; border: 1px solid #B7DCCD; border-radius: 999px; padding: 0 8px 0 10px; text-decoration: none; white-space: nowrap; }
      @media (max-width: 429px) { .site-head .brand img { height: 42px; } } @media (max-width: 359px) { .site-head .brand img { height: 38px; } .site-head:has(.head-lp-link) .brand { transform: translateX(8px); } } /* ロゴの大きさはどのページもLPと同じ（2026-11-10） */ .site-head .head-lp-link:hover { filter: brightness(.97); } .site-head .head-lp-link .go { flex-shrink: 0; } .site-head .head-lp-link .r { display: flex; align-items: center; gap: 2px; order: 2; } .site-head .head-lp-link .go { width: 10px; height: 10px; } .site-head .head-lp-link .ic { width: 16px; height: 16px; } @media (max-width: 360px) { body .site-head .head-lp-link { left: 6px; padding: 0 6px 0 8px; font-size: 10px; } }
      /* 左上のLPへの導線＝「行き先＋矢印」を1つのかたまりに（2026-11-06 ユーザーの指定。名前だけだと今いるページの名前に見える） */ @media (max-width: 360px) { body .site-head .head-app-link { padding: 6px 9px; font-size: 11px; } }
      .site-head .hdr-acct { position: absolute; right: 12px; top: 50%; transform: translateY(-50%); display: inline-flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 700; color: #177083; background: #fff; border: 1.5px solid #177083; border-radius: 999px; padding: 6px 13px; line-height: 16px; white-space: nowrap; text-decoration: none; }
      .site-head .hdr-acct.in { background: #EEF7F4; border-color: #B7DCCD; padding: 3px 11px 3px 3px; }
      .site-head .hdr-av { width: 26px; height: 26px; border-radius: 50%; background: #177083; color: #fff; display: inline-flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 800; overflow: hidden; flex-shrink: 0; }
      .site-head .hdr-av img:not(.av-ill) { width: 100%; height: 100%; object-fit: cover; display: block; }
      .site-head .hdr-av .av-ill { width: 76%; height: auto; aspect-ratio: 1 / 1; object-fit: contain; display: block; } .site-head .hdr-av .av-ill.w { width: 86%; } .site-head .hdr-av .av-ill.ml { width: 88%; } .site-head .hdr-av .av-ill.h { transform: rotate(-7deg); }
      @media (max-width: 380px) { .site-head .hdr-acct.in .hdr-label { display: none; } .site-head .hdr-acct.in { padding: 3px; } }
      .site-head .head-app-link { position: absolute; right: 12px; top: 50%; transform: translateY(-50%); font-size: 12px; font-weight: 700; color: #177083; background: #E4F3EC; border-radius: 20px; padding: 7px 14px; text-decoration: none; }
      .cat-nav { top: var(--hh, 0px) !important; }
      .sns-icons { display: flex; gap: 12px; }
      .sns-icons a { display: block; border-radius: 12px; overflow: hidden; line-height: 0; box-shadow: 0 0 0 1px #E2E8E6; transition: transform .15s; }
      .sns-icons a:hover { transform: translateY(-2px); }
      .sns-follow.mini { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
      .sns-follow.mini .sns-follow-title { margin: 0; }
      .author-box { display: flex; gap: 14px; margin: 36px 0 0; padding: 18px; background: #f4faf7; border: 1px solid #e2ece7; border-radius: 12px; }
      .author-box .a-icon { width: 60px; height: 60px; flex-shrink: 0; border-radius: 50%; background: #E4F3EC; display: flex; align-items: center; justify-content: center; overflow: hidden; }
      .author-box .a-icon img { width: 100%; height: 100%; display: block; }
      .author-box .a-body { min-width: 0; }
      .author-box .a-name { font-weight: 800; font-size: 14px; color: #177083; margin-bottom: 6px; }
      .author-box p { font-size: 13px; color: #444; margin: 0 0 8px; line-height: 1.8; }
      .author-box a { font-size: 13px; color: #177083; font-weight: 700; }`;
    document.head.appendChild(st);
    // 右上はLPと同じボタン（2026-11-06 ユーザーの依頼）: ログイン中＝アイコン＋「マイページ」（薄緑）、未ログイン＝緑の枠の「ログイン」。
    // ログイン状態は LP が localStorage に残した控え（mj-hdr-acct・index.html の saveHdrAcctCache）で決める
    const hdrAcctHtml = () => {
      let a = null;
      try { a = JSON.parse(localStorage.getItem('mj-hdr-acct') || 'null'); } catch (e) {}
      const okBg = c => /^#[0-9A-Fa-f]{6}$/.test(c || '') ? c : '';
      let av = '';
      const avHai = k => /^([mps][1-9]|[mps]5r|z[1-7]|z5p|back)$/.test(k), avMl = k => /^ml\d\d-[mfp]\d\d$/.test(k), avSrc = k => avMl(k) ? `/assets/ml/${k}.webp` : avHai(k) ? `/assets/tiles3d/${k}.webp` : /^f[1-8]$/.test(k) ? `/assets/tiles/${k}.svg` : `/assets/av/${k}.webp`; // index.html の avSrc と同じ決まり
      if (a && a.t === 'ill' && /^[a-z0-9-]+$/.test(a.v || '')) av = `<img class="av-ill${avMl(a.v) ? ' ml' : avHai(a.v) ? ' h' : a.w ? ' w' : ''}" src="${avSrc(a.v)}" alt="">`;
      else if (a && a.t === 'photo' && /^https:\/\//.test(a.v || '')) av = `<img src="${escHtml(a.v)}" alt="" referrerpolicy="no-referrer" onerror="this.replaceWith(document.createTextNode('${escHtml(String(a.ini || 'M').slice(0, 2)).replace(/'/g, '')}'))">`;
      else if (a && a.t === 'ini') av = escHtml(String(a.v || 'M').slice(0, 2));
      if (!a || !av) return '<a class="hdr-acct" href="/#mypage" aria-label="ログイン">ログイン</a>';
      const bg = okBg(a.bg);
      return `<a class="hdr-acct in" href="/#mypage" aria-label="マイページ（ログイン中）"><span class="hdr-av"${bg ? ` style="background:${bg}"` : ''}>${av}</span><span class="hdr-label">マイページ</span></a>`;
    };
    const head = document.querySelector('.site-head');
    if (head) {
      // 右上はマイページ。ロゴは真ん中。一覧ページだけ左上にLP（スコア記録アプリのトップ）へのボタン（2026-11-06 ユーザーの依頼）
      const lpLink = document.body.classList.contains('bs-list') ? '<a class="head-lp-link" href="/" aria-label="スコア記録アプリへ移動"><span class="r"><svg class="go" width="12" height="12" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 12h15M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg><svg class="ic" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="5" y="2.5" width="14" height="19" rx="2.6" fill="none" stroke="currentColor" stroke-width="2"/><rect x="8" y="5.5" width="8" height="3.6" rx=".8" fill="currentColor"/><g fill="currentColor"><circle cx="9" cy="12.6" r="1.15"/><circle cx="12" cy="12.6" r="1.15"/><circle cx="15" cy="12.6" r="1.15"/><circle cx="9" cy="16.4" r="1.15"/><circle cx="12" cy="16.4" r="1.15"/><circle cx="15" cy="16.4" r="1.15"/></g></svg></span><span>スコア記録</span></a>' : '';
      head.innerHTML = `<div class="site-head-inner">${lpLink}
        <a href="/" class="brand"><img src="/assets/logo.png" alt="まじゃすこ / majasco"></a>
        ${hdrAcctHtml()}
      </div>`;
      // 記事の読んだところまでのオレンジの線（画面の上に固定）はやめた（2026-11-10 ユーザーの指定。ヘッダーを上に残さないのと同じく、読んでいる間は何も出さない）
      let ticking = false;
      const onScroll = () => {
        ticking = false;
        // 細くするのは64pxより下、戻すのは8pxより上に来たとき（2026-10-28）。同じしきい値（40px）だと、細くなる→ページが
        // 上にずれてしきい値を下回る→戻る…を繰り返し、しきい値の近くで画面が小刻みに揺れた（ブログのタブを移るときに目立った）
        if (window.scrollY > 64) head.classList.add('compact');
        else if (window.scrollY < 8) head.classList.remove('compact');
        // 一覧ページのカテゴリのタブ（これも上に残る）は、ヘッダーのすぐ下に止める（2026-10-28）
        document.documentElement.style.setProperty('--hh', head.offsetHeight + 'px');
      };
      window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
      onScroll();
    }
    const foot = document.querySelector('.site-foot');
    if (foot) foot.innerHTML = FOOT_HTML;   // 静的HTMLのフッターも同じ中身（tools/site_footer.py）
  }

  // ---- 記事の表を読みやすく（2026-10-27 ユーザーの指摘: 列の幅が文字数に合わず変な所で折り返す・セルが縦に長い・横スクロールが多い）----
  // 1. 列ごとに一番長い文字数を数え、短い列（7字以内）は折り返さない・長い文の列（16字以上）は左寄せ。各セルに見出しの名前（data-label）を控える
  // 2. 画面に収まり、どのセルも5行半より低ければそのまま。収まらなければ文字を小さく（tb-compact）→ もっと小さく（tb-tight）
  // 3. それでも収まらなければ、左の列を固定して横にずらす（tb-sticky）。表は表のまま見せる（2026-10-27〜 「1行＝1枚」のカードの形はやめた）
  const TB_NUM = /^[\s\d０-９,.+\-−–—%％:：\/／〜~()（）×位着点符翻本場pts枚回人試合年月日期第万千百]*$/;
  function prepTable(tb) {
    if (tb._tb) return tb._tb;
    const rows = [...tb.rows];
    const spans = !!tb.querySelector('[rowspan],[colspan]');
    const head = tb.tHead && tb.tHead.rows[0] ? tb.tHead.rows[0] : (rows[0] && rows[0].cells.length > 1 && [...rows[0].cells].every(c => c.tagName === 'TH') ? rows[0] : null);
    const body = rows.filter(r => r !== head && (!r.parentElement || r.parentElement.tagName !== 'THEAD'));
    const ncol = Math.max(0, ...rows.map(r => r.cells.length));
    const len = Array(ncol).fill(0);
    let num = 0, cells = 0;
    // 文字数は本体だけで数える（改行して小さく出す補足 .tp・ふりがな rt は数えない）
    const mainText = c => { const k = c.cloneNode(true); k.querySelectorAll('.tp, rt').forEach(e => e.remove()); return k.textContent.replace(/\s+/g, ' ').trim(); };
    body.forEach(r => [...r.cells].forEach((c, i) => { const t = mainText(c); len[i] = Math.max(len[i], [...t].length); if (t) { cells++; if (TB_NUM.test(t)) num++; } }));
    const hlen = head ? [...head.cells].map(c => [...c.textContent.trim()].length) : [];
    if (head && head.parentElement && head.parentElement.tagName !== 'THEAD') head.classList.add('tb-headrow');
    if (!spans) rows.forEach(r => [...r.cells].forEach((c, i) => {
      if ([...mainText(c)].length <= 5) c.classList.add('tb-nw5'); // 5字以内のセル（名前・「基本無料」など）は、どれだけ小さくしても折り返さない
      if (len[i] <= 7 && (hlen[i] || 0) <= 8) c.classList.add('tb-nw'); // 短い列は折り返さない
      else if ([...mainText(c)].length <= 8) c.classList.add('tb-nw2'); // 8字以内のセルも、表が入りきるなら折り返さない（入らなければ tb-loose で折り返す）
      else if (len[i] >= 16) c.classList.add('tb-tl');
      if (head && r !== head && head.cells[i]) c.setAttribute('data-label', head.cells[i].textContent.replace(/\s+/g, ' ').trim());
    }));
    tb._tb = { spans, head: !!head, ncol, numeric: cells > 0 && num / cells >= 0.6 };
    return tb._tb;
  }
  function fitTables() {
    document.querySelectorAll('.blog-post .table-scroll > table').forEach(tb => {
      const m = prepTable(tb), wrap = tb.parentElement;
      tb.classList.remove('tb-cards', 'tb-compact', 'tb-tight', 'tb-sticky', 'tb-loose');
      tb.style.width = '';
      wrap.classList.remove('tb-scrolls');
      const fits = () => tb.scrollWidth <= wrap.clientWidth + 1;
      const narrow = window.innerWidth < 700; // 縦に長いとみなす行数: スマホ5行半・パソコン8行
      const tall = () => [...tb.querySelectorAll('td')].some(td => { const lh = parseFloat(getComputedStyle(td).lineHeight) || 22; return td.getBoundingClientRect().height > lh * (narrow ? 5.5 : 8) + 16; });
      const lines = td => { const c = getComputedStyle(td); return (td.getBoundingClientRect().height - parseFloat(c.paddingTop) - parseFloat(c.paddingBottom)) / (parseFloat(c.lineHeight) || 15); };
      const thin = td => [...td.textContent.trim()].length >= 14 && td.clientWidth < parseFloat(getComputedStyle(td).fontSize) * 6.5 && lines(td) > 4.5; // 長い文が、6字ほどの細い列で縦に伸びている
      const ok = () => fits() && !(m.ncol >= 2 && tall()) && !(narrow && m.ncol >= 4 && [...tb.querySelectorAll('td')].some(thin));
      // 表は表のまま（2026-10-27〜 カードの形はやめた）: 折り返しを許す → 小さく → もっと小さく → それでも入らなければ左の列を固定して横にずらす
      if (ok()) return;
      tb.classList.add('tb-loose');
      if (ok()) return;
      tb.classList.add('tb-compact');
      if (ok()) return;
      tb.classList.add('tb-tight');
      // 画面には入っていても、列が細くつぶれて7行をこえる（6字より細い列なら5行をこえる）セルがある表は、横にずらす形にする（選手名の列が4字の幅で縦に伸びていた。2026-12-25）
      const squash = fits() && narrow && m.ncol >= 4 && [...tb.querySelectorAll('td')].some(td => lines(td) > 7.2 || thin(td));
      if (squash) tb.classList.remove('tb-tight');
      if (!fits() || squash) {
        // 横にずらす表の幅: 列ごとに「中身を1行にした幅（16字ぶんまで）」を足したもの。長い文の列が細く押しつぶされて縦に伸びないように
        tb.classList.add('tb-sticky'); wrap.classList.add('tb-scrolls');
        const em = parseFloat(getComputedStyle(tb).fontSize) || 11;
        tb.style.width = 'max-content';
        const row = [...tb.rows].find(r => r.cells.length === m.ncol);
        const full = row ? [...row.cells].map(c => c.getBoundingClientRect().width) : [];
        const want = full.reduce((a, w) => a + Math.min(w, em * 16 + 12), 0);
        tb.style.width = Math.max(wrap.clientWidth, Math.round(want)) + 'px';
      }
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    renderChrome();

    // 記事内の表: 入れ物（.table-scroll）に包み、画面の幅に合わせて読みやすい形にする（fitTables）
    document.querySelectorAll('.blog-post table').forEach(tb => {
      if (tb.parentElement.classList.contains('table-scroll')) return;
      const wrap = document.createElement('div');
      wrap.className = 'table-scroll';
      tb.parentNode.insertBefore(wrap, tb);
      wrap.appendChild(tb);
    });
    fitTables();
    window.addEventListener('load', fitTables);
    let tbW = window.innerWidth, tbT = null;
    window.addEventListener('resize', () => { if (window.innerWidth === tbW) return; tbW = window.innerWidth; clearTimeout(tbT); tbT = setTimeout(fitTables, 150); });

    // 記事の中の <div class="sns-list" data-sns="mleague_x,majasco_x"></div> をアカウントのカードにする
    document.querySelectorAll('.blog-post [data-sns]').forEach(el => {
      if (el.children.length) return; // 静的に書いてあるカードはそのまま
      el.innerHTML = el.getAttribute('data-sns').split(',').map(k => snsCardHtml(k.trim())).join('');
    });

    // 記事の最後の「まじゃすこの公式SNS」（全記事共通。著者ブロックの前）
    const ctaBox = document.querySelector('.blog-post .cta-wrap');
    if (ctaBox && !document.querySelector('.sns-follow')) {
      const f = document.createElement('div');
      f.className = 'sns-follow mini';
      f.innerHTML = `<p class="sns-follow-title">まじゃすこの公式SNS</p>${SNS_ICONS_HTML(44)}`;
      ctaBox.parentNode.insertBefore(f, ctaBox);
    }

    // Xのポストの埋め込み: 公式の埋め込みコード（blockquote.twitter-tweet）があるページだけ、画面に近づいたら widgets.js を読む
    // （読めない環境では blockquote が引用の形のまま残る。読み込みはポストのあるページだけ＝ほかの記事には X のスクリプトを入れない）
    const tweets = document.querySelectorAll('.blog-post blockquote.twitter-tweet');
    if (tweets.length) {
      let loaded = false;
      const load = () => {
        if (loaded) return; loaded = true;
        const sc = document.createElement('script');
        sc.src = 'https://platform.twitter.com/widgets.js'; sc.async = true; sc.charset = 'utf-8';
        document.body.appendChild(sc);
      };
      if ('IntersectionObserver' in window) {
        const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); load(); } }, { rootMargin: '600px 0px' });
        tweets.forEach(t => io.observe(t));
      } else load();
    }

    // 記事末尾の著者ブロック（E-E-A-T対策: 全記事共通でCTAの直前に自動挿入）
    const cta = document.querySelector('.blog-post .cta-wrap');
    if (cta && !document.querySelector('.author-box')) {
      const box = document.createElement('div');
      box.className = 'author-box';
      box.innerHTML = `<div class="a-icon" aria-hidden="true"><img src="/assets/munii.svg" alt="" width="60" height="60"></div>
        <div class="a-body">
          <div class="a-name">この記事を書いた人：むにぃ</div>
          <p>麻雀スコア記録アプリ「まじゃすこ」の開発・運営者。仲間内のセット麻雀で長らく「集計係」を担当してきた経験から、点数を打つだけで集計が終わる無料アプリを個人開発しました。当ブログでは、初心者向けのルール解説とスコア計算の話を書いています。</p>
          <a href="/about.html">運営者について詳しく ›</a>
        </div>`;
      cta.parentNode.insertBefore(box, cta);
    }

    // 正式名称のページの暗記モード: 隠した読み方を押すと、その1つだけ見える
    document.addEventListener('click', e => {
      const y = e.target.closest('.yg-hide .ym');
      if (y) y.classList.toggle('show');
    });

    // 記事一覧（カテゴリ別・新しい順）
    document.querySelectorAll('[data-post-list]').forEach(el => {
      const cat = el.getAttribute('data-post-list');
      const posts = BLOG_POSTS.filter(p => inCat(p, cat)).sort(byDateDesc);
      el.innerHTML = posts.map(cardHtml).join('') || '<p class="bs-empty">このカテゴリの記事はまだありません。</p>';
    });

    // カテゴリナビ（すべて / 麻雀攻略 / お知らせ / 雑記）
    // 一覧ページはHTMLに書いてある（tools/build_post_lists.js）。空のときだけここで描く
    document.querySelectorAll('[data-cat-nav]').forEach(el => {
      if (!el.children.length) el.innerHTML = catNavHtml(el.getAttribute('data-cat-nav'));
    });

    // 記事の中: 日付の横にカテゴリの色の札（押すとそのカテゴリの一覧へ。2026-11-06 ユーザーの指定）
    {
      const cur = BLOG_POSTS.find(p => p.url === location.pathname);
      const meta = document.querySelector('.blog-post .post-meta');
      if (cur && meta && BLOG_CATS[cur.cat] && !meta.querySelector('.post-cat')) {
        meta.insertAdjacentHTML('afterbegin', `<a class="post-cat cat-${cur.cat}" href="${BLOG_CATS[cur.cat].url}">${BLOG_CATS[cur.cat].name}</a>`);
      }
    }
    // サイドバー: LPと同じ読みものの組（初心者向け・Mリーグ・プロ情報・もっと上手くなりたい人向け・その他。2026-11-06 ユーザーの指定。
    // 旧「今月のおすすめ記事」「最新のアップデート」はやめた）
    document.querySelectorAll('[data-sidebar]').forEach(el => {
      const here = location.pathname;
      let html = '<p class="side-more-h">ほかにも、こんな記事があります</p>';
      READ_GROUPS.forEach(g => {
        const ps = g.urls.map(u => BLOG_POSTS.find(p => p.url === u)).filter(p => p && p.url !== here);
        const ms = (g.more || []).filter(m => m.url !== here);
        if (!ps.length && !ms.length) return;
        // PCの細い列＝小さな絵の行（rd-pc）／スマホ（1列）＝LPと同じ絵と題名のカード（rd-sp。2026-11-06 ユーザーの指定）
        const pcRows = ps.map(p => sideItem(p)).concat(ms.map(m => sideItemMore(m))).join('');
        const spCards = ps.map(p => cardHtml(p)).concat(ms.map(m => cardHtml({ url: m.url, cat: m.cat, date: '', title: m.title, thumb: m.thumb, label: m.label }))).join('');
        html += `<div class="side-box sb-box rd-box">${readHead(g, 'h2')}<ul class="sb-list rd-pc">${pcRows}</ul><div class="post-list rd-sp">${spCards}</div></div>`;
      });
      // 公式SNSの箱はやめた（フッターにもあり、スマホでは下に2つ並んでいた・2026-11-10 ユーザーの指定）
      el.innerHTML = html;
    });

    // 左の列（PCの広い画面＝1,200px以上だけ見える。2026-10-26〜・記事を画面の真ん中に置くため）:
    // 記事ページ＝この記事の目次（読んでいる所に色）＋あわせて読みたい（絵つき3本）＋広告枠／一覧ページ＝人気の記事＋広告枠
    document.querySelectorAll('.post-layout').forEach(lay => {
      if (lay.querySelector('.side-l')) return;
      const art = lay.querySelector('.blog-post, .post-list');
      if (!art) return;
      const isList = art.classList.contains('post-list');
      const here = location.pathname;
      const cur = BLOG_POSTS.find(p => p.url === here);
      const thumbOf = p => '/assets/thumbs/' + p.url.split('/').pop().replace('.html', '') + '.webp';
      let html = '';
      let heads = [];
      if (!isList) {
        heads = [...art.querySelectorAll('h2')].filter(h => h.textContent.trim());
        heads.forEach((h, i) => { if (!h.id) h.id = 'sec' + (i + 1); });
        const label = h => { const c = h.cloneNode(true); c.querySelectorAll('rt').forEach(r => r.remove()); return escHtml(c.textContent.trim()); };
        if (heads.length >= 3) html += `<div class="side-box sl-toc"><h2>この記事の目次</h2><ol>${heads.map(h => `<li><a href="#${h.id}">${label(h)}</a></li>`).join('')}</ol></div>`;
      }
      let rel;
      if (isList) rel = BLOG_POSTS.filter(p => p.recommended).sort(byDateDesc).slice(0, 4);
      else {
        const pool = BLOG_POSTS.filter(p => p.url !== here && (!cur || p.cat === cur.cat));
        const same = cur ? pool.filter(p => p.tag && p.tag === cur.tag) : [];
        rel = same.concat(pool.filter(p => !same.includes(p)).sort(byDateDesc)).slice(0, 3);
      }
      if (rel.length) html += `<div class="side-box sl-rel"><h2>${isList ? '人気の記事' : 'あわせて読みたい'}</h2><ul>`
        + rel.map(p => `<li><a href="${p.url}"><img src="${thumbOf(p)}" alt="" width="320" height="240" loading="lazy" decoding="async"><span>${escHtml(p.title.split('｜')[0])}</span></a></li>`).join('') + '</ul></div>';
      html += '<div class="ad-slot" data-ad="side_left"></div>';
      const aside = document.createElement('aside');
      aside.className = 'side side-l';
      aside.setAttribute('aria-label', isList ? '人気の記事' : 'この記事の目次とあわせて読みたい記事');
      aside.innerHTML = `<div class="sl-in">${html}</div>`;
      lay.insertBefore(aside, lay.firstChild);
      // 読んでいる所の目次に色を付ける（画面の上から3割の位置を過ぎた見出し）
      const links = [...aside.querySelectorAll('.sl-toc a')];
      if (links.length && 'IntersectionObserver' in window) {
        const mark = () => {
          let on = 0;
          heads.forEach((h, i) => { if (h.getBoundingClientRect().top < window.innerHeight * 0.3) on = i; });
          links.forEach((a, i) => a.classList.toggle('on', i === on));
        };
        window.addEventListener('scroll', mark, { passive: true });
        mark();
      }
    });
  });
})();

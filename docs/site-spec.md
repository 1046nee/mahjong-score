# サイト共通仕様（ファイル構成・SEO・広告・計測・固定ページ）

> **見た目の設計は、先に docs/design-basics.md（牌の原っぱ）と docs/design-techniques.md（細部の技法）を読む**（2026-12-22 ユーザーの指定。カードを貼る・角丸で囲うだけの作りにしない）

## ファイル構成
- `index.html` — アプリ本体（SPA・全画面が1ファイル → docs/app-spec.md / docs/lp-spec.md）
- `blog.html` / `blog-*.html` / `mahjong/` `news/` `blog/` — ブログ（→ docs/blog-spec.md）
- `about.html` — 運営者情報（むにぃ名義・ProfilePage JSON-LD。著者ブロック/フッターからリンク。広告枠は置かない）
- `score-basics.html` — スコア計算の基本（Article JSON-LD・関連記事への内部リンク・lp_bottom枠）。
  式の帯（素点＋ウマ＋オカ＝スコア）と、素点・ウマ・オカ・チップ・同点の図（インラインSVG）・実例の計算表（合計0の行つき）・三麻と四麻のくらべ・よくあるミス3つ・まとめ（2026-10-27〜）
- `faq.html` — よくある質問**22問**（**FAQPage JSON-LDはここ。問数・文言・順番とも本文と一致させる**。増やしたら両方直す）。
  5つの分類（はじめに・ルール・スコアの計算・記録・入力・共有・書き出し・成績・データの保存）に分け、質問は開閉式（details。`#q番号` で来たらその質問を開く）。
  冒頭に使い方3ステップの絵と分類へのリンク、共有の分類に「共有URLと見るだけのリンク」の絵（2026-10-27〜）
- `contact.html` — お問い合わせ（Googleフォームをiframeでサイト内に埋め込み＋受付内容・返信目安・運営者情報。広告枠は置かない）
- `terms.html` / `privacy.html` — 規約・PP（AdSense必須文言含む。広告枠は置かない）
- `lab/feel.html` — 手ざわり（振動・音・動き）を試すだけの見本（2026-12-04〜。noindex・どこからもリンクしない・sitemapに入れない）。iPhone は毎回 `<label>` の中に `<input type="checkbox" switch>` を作って label を押し、すぐ外す方法で振動させる（iOS 18〜の Safari。押した操作の中でしか振動しない。最初の版の「置きっぱなしの見えないスイッチ」では振動しなかった）。本物のスイッチも置き、端末の「システムの触覚」がオンかを確かめられる（2026-12-04 ユーザーの iPhone で振動を確認）。メダルは面をアプリと同じ平らな絵のまま、回すと厚みが見えるようにする（金属の質感・リボンは「ガチすぎる」のでやめた）、Android は navigator.vibrate。気に入ったものだけ index.html に入れる。6（サイコロ）は `/assets/dice.js`、8・9（表彰台・チップの山）は `/assets/fun.js` をアプリと共用。7（実績バッジのケース）は項目とデザインを相談中の案で、アプリには入れていない
- `404.html` — カスタム404（noindex。blog-site.jsは読み込む）
- `tests.html` — 計算ロジックの単体テスト（noindex・**本番には配信しない**＝firebase.json の ignore。手元のサーバーで開く → docs/app-spec.md）
- `sitemap.xml` / `robots.txt` — **新ページを追加したらsitemap.xmlに`<url>`を1件追加**（`<lastmod>`付き。既存ページも大きく更新したらlastmodを更新）
- robots.txt は `Disallow: /__/`（2026-10-30〜）。`/__/auth/iframe?apiKey=…` は Firebase がログイン用に自動で出す部品で、検索に載ってしまったため。このパスは Firebase が直接返すので firebase.json の headers（noindex など）は効かない。中の apiKey は公開してよい値（index.html にも書いてある。守りはDBのルールと App Check）
- `assets/` — favicon.png(512) / logo.png(800×250透過) / ogp2.png(現行OGP) / ogp.png(旧・残置) / blog.css / blog-site.js / ads.js
- `favicon.ico` — ルート直下16/32/48px（→ docs/image-tools.md）
- `manifest.json` — PWA最小構成
- `docs/` `tools/` `CLAUDE.md` — 開発用。**firebase.jsonのignoreで配信除外済み**
- `まじゃすこ素材/` — 画像素材の元データ（本体リポジトリには含めない=.gitignore。
  **privateリポジトリ 1046nee/majasco-assets で管理**（→ docs/image-tools.md）。firebase.jsonのignoreでも配信除外）

## デプロイ
- mainへpush → GitHub Actions（.github/workflows/firebase-hosting-merge.yml）→ **スモークテスト → 合格時のみ**Firebase Hosting自動デプロイ
- スモークテスト = tools/smoke_test.py（LP表示→グループ作成→URL共有→別タブで自動参加→点数入力→結果表示の主要動線を実ブラウザで検証。
  2026-07-18の「共有URLで開くとLPしか出ない」障害の再発防止。落ちたらActionsのログで原因を確認して修正後に再push）
- Firebase設定は firebase.json / .firebaserc にコミット済み
- **デプロイは同時に1つだけ**（ワークフローの `concurrency`・新しいpushが来たら古い方を止める）。続けてpushしたとき、前のデプロイが後から終わって古い版で上書きするのを防ぐ
- **版の印**（2026-10-08）: デプロイの直前に、index.html の `'__APP_VERSION__'` をコミットのSHAに置き換え、同じSHAを `/version.txt` に書く（リポジトリには入れない・.gitignore）。
  アプリは戻ってきたとき（と30分ごと）に `/version.txt` を見て、違えば読み込み直す（index.html の `checkAppVersion`。詳しくは docs/app-spec.md「新しい版の読み込み直し」）。
  **`'__APP_VERSION__'` の文字は index.html に1か所だけ**にする（ワークフローが数を確かめ、違えばデプロイを止める）

## RTDBセキュリティルール（database.rules.json）
- **正はリポジトリの database.rules.json**。ただしGitHub ActionsはHostingしかデプロイしないので、
  変更したら**Firebaseコンソール（Realtime Database → ルール）に手動で貼り付けて「公開」**が必要（ユーザー作業）
- 内容: ルート読み書き禁止／`sessions/$id`のみ読み書き可／IDは10桁または**22桁**（初期のIDは22桁だった。10桁だけにすると旧グループが書き込み不能になる）／
  新規作成は id・name・settings 必須（updateによる部分書き込みでの新規作成も`.write`側で拒否）／
  name≤120字・playerNames≤60字・rounds/logは最大10,000件（インデックス4桁まで）／**未知のトップレベルキーは拒否（$other: false）**
- **セッションに新しいトップレベルキーを追加するときは、必ずdatabase.rules.jsonにも追加してコンソールに再適用する**（忘れると保存が全部失敗する）
- **2026-11-28: マイルール（users/$uid/rulePresets/$pid）に umaCond {rank, min, uma{$i}}・tobi・tobiPts・tobiTo（'hitter'|'top'）・tobiZero を追加。コンソールへの再適用が必要**（貼るまでは、その項目を入れたマイルールはアカウントに上がらず端末の控えだけで使える）
- **2026-10-30: 仲間ページの履歴（circles/$cid/log）の `kind` と `undo` を、アプリが書く形だけに。コンソールへの再適用が必要**
  （それまで undo は「中身がある」ことしか見ておらず、メンバーなら何でも詰め込めた）
  - kind は create・join・add_game・remove_game・bind・claim・confirm・undo・rename・merge・rename_circle・role・code・leave のどれか。**履歴の種類を増やすときはルールにも足す**（足し忘れると、その履歴だけ黙って残らない）
  - undo に入れられるのは ref（プッシュID）・sid（試合ID）・mid（名簿のID）・before/after（60字以内。bind の after は席→mid）・seats（席→{mid}）・entry（外した試合の控え: at・name・addedByName・addedAt・open・seats）だけ
  - 貼る順番は気にしなくてよい（アプリはもとからこの形しか書かない）。確認: `python tools/circle_rules_test.py`
- **2026-10-27（2回目）: マイページの名前（users/$uid/myName・1〜16字・本人だけ）と、アイコンの絵をすべての牌に（avatars/$uid/k＝ini・[mps]1〜9・[mps]5r・z1〜7・z5p・f1〜8・道具4つ）。コンソールへの再適用が必要**
  （未適用の間は、名前と新しい絵は「この端末では変えました」になり、その端末にだけ残る）。確認: `node tools/mylist_rules_test.js`（エミュレーター・55項目）
- **2026-10-24: アカウントの試合一覧（mylists）を「持ち主だけが書ける・項目は消せない」に。コンソールへの再適用が必要（アプリの公開のあとに貼る）**
  - mylists/$lid/owner（uid）を足した。作るのは「ログインしていて owner＝自分」のときだけ。もうある一覧は作り直せない（丸ごと上書き・削除不可）
  - groups/$gid を書けるのは owner 本人だけで、**消すことはできない**（削除は deleted:true の印だけ。印を外すのは本人）。groups ごと・一覧ごとの削除・置き換えも不可
  - owner の無い古い一覧（引き継ぎURLの時代）は、users/{自分}/listId がその一覧のときだけ本人が owner になれる。アプリはログインのたびに `ensureListOwner` で付ける。owner は変えられない
  - 読むのはこれまでどおりIDを知っていれば誰でも（引き継ぎURLの取り込み・アカウントへの移し替えで使う）
  - **貼る順番: アプリの公開（owner を付ける版）→ルールの貼り付け**。貼り付けまでの間は owner が「知らない項目」として拒否されるので、アプリは owner なしで作り直し、ログイン時の owner 付けは黙って次回に回す
  - 貼った直後は、まだ新しいアプリを開いていない人の一覧に owner が無い→その人の試合の追加は、次にアプリを開いてログインが確認されるまで書けない（端末に残り、開いたときに送り直す＝失わない）
  - 確認: `node tools/mylist_rules_test.js`（**エミュレーター・本番DBに触らない**・33項目。手順はファイルの先頭）
- 2026-08-08: mylists/groups/$gidに`deleted`（boolean・削除印）を追加。**コンソールへの再適用が必要**
  （未適用でもアプリはremoveへフォールバックして動くが、別端末への削除の伝播が効かない）
- **2026-10-09: circles/$cid/games/$sid の削除を、作成者・管理者は確定（lockAt）後もできるように。コンソールへの再適用が必要**
- **2026-10-09: users/$uid に circleHidden・circleOrder（仲間ページの「外す」と並び）を追加。コンソールへの再適用が必要**
- **2026-09-25: users と仲間ページ（circles / circleMembers / circleSecrets / circleInvites）を追加。コンソールへの再適用が必要**
  （未適用の間は「まとめ」の欄が出ない・ログイン後の同期が失敗する。グループの記録・共有は影響なし）
  - users/$uid: 本人（auth.uid）だけが読み書き。listId（14文字）・createdAt のみ（listId は自分で書けるので、一覧の持ち主の確かめには mylists 側の owner を使う）
  - circles/$cid: 誰でも読める（IDを知っていれば）。作成は owner=自分 のときだけ、削除は作成者だけ。
    name・roster・games・log はメンバー（circleMembers にいる人）だけが書ける。
    roster の uid 付き（本人登録）の人は、本人・作成者・管理者しか書き換えられない。uid は自分のものしか入れられない（空いているときだけ）。
    games の追加はメンバー、外すのは追加した人・作成者・管理者。seats の self:true は、本人・作成者・管理者しか書き換えられない。
    seats の by は必ず自分、self:true は名簿でその人が自分に本人登録されているときだけ。log は追記のみで by は自分
  - circleMembers/$cid/$uid: メンバーだけが一覧を読める。参加は circleInvites のコードが正しいときだけ・役割は editor 固定。
    自分の表示名などは変えられるが役割は変えられない。作成者は誰の役割も変更・削除できる。自分で抜けられる
  - circleSecrets/$cid（参加コード）: メンバーだけ読める・作成者だけ書ける。circleInvites/$code: コードを知っていれば読める・作成者だけ作成/削除
  - **sessions と mylists の部分は変えていない**（点数入力・引き継ぎURLはこれまでどおり）
- **2026-09-26: 見るだけのリンク（sessionViews / views）を追加。コンソールへの再適用が必要**
  （未適用の間は共有シートに「見るだけのリンク」の欄が出ないだけ。点数入力・共有・仲間ページは影響なし）
  - sessionViews/$sid: IDを知っていれば読める。書けるのは「まだ無くて、その試合がある」ときだけ（作り直し・上書き不可）。試合が消えたら消せる
  - views/$vid: 読めるのは s（写し）だけ。書き込みは p＝「試合ID_n」・n を毎回変えることが条件で、p から取り出した試合IDの試合が存在し、
    前回と同じ試合IDであること（リンクだけ知っている人・別の試合の人は書けない）。削除は元の試合が消えたあとだけ。s・p・n 以外のキーは不可
  - 確認: `python tools/view_rules_test.py`（本番DB・ログイン不要・20項目）
- **2026-09-26: 試合の記録の確定（sessions/$id の lockAt・endedAt）を追加。コンソールへの再適用が必要**（**2026-09-29に適用済み**・lock_rules_test 14項目ALL PASS。アプリ側も同日公開）。
  **アプリ（lockAt を書く版）より先に貼ること**（先にアプリを出すと、未知のキーとして保存が全部拒否される）
  - `.write` に「lockAt が無い、またはサーバー時刻 now が lockAt より前」を足した＝**締め切りを過ぎた試合は誰も書き換えられない・消せない**（読むのはできる）
  - lockAt: 数値。変えるときは「今から11〜25時間後」の範囲だけ（即確定させるいたずら・いつまでも確定しない抜け道を防ぐ）。一度付いたら消せない
  - endedAt（対局を終了した時刻）: 数値。変えるときは「今±10分」だけ。endedAt があるときは lockAt ≦ endedAt＋13時間（終了後に締め切りを延ばせない）。
    endedAt を消す（再開）のは締め切り前なら誰でもできる
  - 確認: `python tools/lock_rules_test.py`（本番DB・ログイン不要・14項目）。「締め切り後は書けない」は即確定を禁じているのでその場では試せない →
    `--canary` で確認用の試合を置き、12時間後に `--check-canary`（確定した確認用の試合は消せないので名前「ロック確認用」のまま残る）
- **2026-10-02: 古い試合の確定と、仲間ページの試合の確定（外せる期限）を追加。コンソールへの再適用が必要**（**2026-10-02に適用済み**・lock_rules_test 19項目・lock_app_test ALL PASS。circle_rules_test 45項目 ALL PASS）
  （未適用の間も動く: 古い試合は画面の上だけで確定扱い・仲間ページへの追加は期限なし＝すぐに外せなくなる形で入る）
  - sessions/$id/lockAt: **まだ lockAt が無い試合（古い試合）には「25時間後まで」のどの時刻でも付けられる**（過去の時刻＝その場で確定）。
    アプリは「最後の編集から24時間」を書く（`stampLockAt`）。付いている lockAt を変えるときはこれまでどおり「今から11〜25時間後」だけ
  - circles/$cid/games/$sid/lockAt（数値・追加から24時間＝今から22〜26時間後だけ・変えられない）。
    **外す（削除）のは lockAt があって now がそれより前のときだけ**（追加した人・作成者・管理者）。lockAt の無い古い試合は外せない
  - 確認: `python tools/lock_rules_test.py`（19項目。古い試合に過去の締め切りを付けて「確定したら書けない」をその場で確かめる）・
    `python tools/circle_rules_test.py`（匿名ログインが必要。期限つきの追加と外す・期限の無い試合は外せない）
- **2026-10-02（2回目）: sessions/$id/name に `.write`（試合があり、消さないこと）。記録の確定後もゲーム名だけは変えられる。コンソールへの再適用が必要**
  （未適用の間は、確定した試合のゲーム名の変更が「変えられませんでした」になるだけ）。確認: lock_rules_test の [17b]〜[17f]
- **2026-10-02（3回目）: circles/$cid/roster/$mid/color（#RRGGBB・作成者だけ変えられる）。コンソールへの再適用が必要**（未適用の間は色を選ぶと「変えられませんでした」）。確認: circle_rules_test（**2026-10-02に適用済み**・circle_rules_test 48項目・lock_rules_test ALL PASS。ゲーム名の .write も同日適用済み）
- **2026-12-28: avatars/$uid/k に「Mリーグ風」（ml18-m02 の形）を追加。コンソールへの再適用が必要**（**2026-12-28にユーザーが適用済み**。未適用の間は、選んでも自分の端末にしか出ない。適用すると、次のログインで送り直される）
- **2027-01-02: avatars/$uid/k に Mリーグの選手（ml26-p17 の形・p01〜p56）を追加。コンソールへの再適用が必要**（まだ。未適用の間は、選手を選んでも自分の端末にしか出ない。適用すると、次のログインで送り直される）
- 認証なし運用のため完全な防御ではない（本命はApp Check）。目的は「sessions外への書き込み禁止」「ゴミデータの容量攻撃の抑止」

## バックアップ（2026-10-24〜）
- `.github/workflows/db-backup.yml` が毎日3:17（UTC 18:17。実際は混み具合で数時間遅れる）に `tools/db_backup.py` で mylists・users・circles・circleMembers を書き出し、
  gzip → **公開鍵 `tools/backup-cert.pem` で暗号化（openssl cms・AES-256）**して Actions の成果物（`db-backup-YYYYMMDD`）に**90日**残す。手動実行は Actions の画面の「Run workflow」
- **開く秘密鍵は非公開の majasco-assets の `バックアップの鍵/backup-key.pem` だけ**（Secrets の登録は不要。2026-10-27 に合言葉方式から変えた＝登録待ちで毎日失敗していたため）。秘密鍵は公開リポジトリに絶対に入れない
- sessions（試合の中身）は入れない（ルールで誰にも消せない・大きい）
- **公開リポジトリの成果物はGitHubにログインした人なら誰でもダウンロードできる**ので、暗号化は外さない。ログには中身も件数も出さない
- 読み出しはデプロイ用のサービスアカウント（`FIREBASE_SERVICE_ACCOUNT_MAHJONG_SCORE_2E8AA`）。読めずに失敗したら Google Cloud の IAM でそのアカウントに「Firebase Realtime Database 閲覧者」を付ける
- 失敗（読めない・一覧が空）はジョブが赤くなり、GitHub からメールが来る
- 戻し方: 成果物をダウンロード→ `openssl cms -decrypt -binary -inform DER -in backup.json.gz.cms -inkey backup-key.pem | gunzip > backup.json`
  →必要な一覧（`nodes.mylists.{リストID}`）だけを取り出し、Firebaseコンソールの Realtime Database でその場所を選んで「JSONをインポート」（その場所だけが置き換わる。ルート全体にはインポートしない）

## App Check（2026-10-15〜）
- サイトの画面からの読み書きだけを通す仕組み。プロバイダーは **Fraud Defense（旧 reCAPTCHA Enterprise）**（Firebaseで reCAPTCHA v3 の Classic は非推奨と出たため。キーは Google Cloud の mahjong-score プロジェクト。無料枠は月1万回の判定→トークンの有効期間を長めにして回数を抑える）。サイトキーは index.html の `APP_CHECK_SITE_KEY`（公開してよい値）。秘密鍵はFirebaseコンソールにだけ置く
- 確認が取れなかった端末は GA4 のイベント `appcheck_fail`（reason に理由。2026-10-26 にカスタムディメンション `reason` を登録したので、それ以降は理由ごとに見られる）で数える
- **2026-10-26 に Realtime Database を強制した**。判断の材料: 10/19〜10/27 の確認済み86%（未確認のうち「無効」12%は10/22の1日だけに集中＝利用者でない自動のアクセスと判断、「古いクライアント」2%は App Check を入れる前のページを開いたままの端末）、GA4 の appcheck_fail は7日で1回。
  強制後: トークンなしの REST は 401「Missing appcheck token」、デバッグ用トークン付きは通る。本番のテスト（view_rules・lock_rules・sync・lock_app）は ALL PASS、majasco.jp の画面からの読み込みも通る。
  **戻し方**: Firebaseコンソール → App Check → API →「Realtime Database」で強制を解除（すぐ元に戻る）。強制のあと「保存できない」という声が出たら、まず GA4 の appcheck_fail の reason を見る
- 強制（通さない）は Firebaseコンソール → App Check → API →「Realtime Database」で切り替える。**入れてから数日は強制せず、指標で「確認済み」の割合を見てから強制する**（古い版を開いたままの端末が弾かれないように）
- reCAPTCHA のバッジは CSS で隠し、privacy.html に利用を書いてある（Googleが認める書き方）
- 手元（localhost・127.0.0.1）では動かさない。本番DBのテスト（circle/lock/view/session_delete_rules・lock_app・sync）は、
  コンソールで作ったデバッグ用トークンを `tools/.appcheck-debug-token`（.gitignore 済み）か環境変数 `APPCHECK_DEBUG_TOKEN` に置くと通る（tools/appcheck.py）
- スタブのテスト（smoke・account・fit・xss・storage）は App Check の読み込みを止めているので影響なし

## ログイン（Firebase Authentication・Google）
- アプリ側は index.html の **`LOGIN_ENABLED`**。**2026-09-25にコンソール設定が済み true にした**（設定が壊れたら false に戻すとログインの入り口だけが消える）
  （true にすると過去の試合に「Googleでログイン」が出る。設定前に押されるとGoogleのエラー画面になる）
- コンソール設定（ユーザー作業）:
  1. Firebaseコンソール → Authentication →「始める」→ Sign-in method → Google を有効化（サポートメールを選んで保存）
  2. Authentication → 設定 → 承認済みドメイン に `majasco.jp` があることを確認（無ければ追加）
  3. Google Cloud コンソール → APIとサービス → 認証情報 → OAuth 2.0 クライアントID「Web client (auto created by Google Service)」→
     承認済みのリダイレクトURI に `https://majasco.jp/__/auth/handler`、承認済みのJavaScript生成元に `https://majasco.jp` を追加
  4. Googleの同意画面に出るアプリ名: Firebaseのプロジェクトの設定 → 全般 →「一般公開名」を「まじゃすこ」に
  5. Realtime Database → ルール に database.rules.json を貼り付けて公開
- 設定できたかの確認: `https://www.googleapis.com/identitytoolkit/v3/relyingparty/getProjectConfig?key=（index.htmlのapiKey）` が
  CONFIGURATION_NOT_FOUND ではなく authorizedDomains に majasco.jp を含むJSONを返せば1・2は済んでいる
- 開発PC（社内ネットワーク）からは majasco.jp が見られない＝**ログインの実機確認はユーザーのスマホで**（Safari・ホーム画面アプリ・LINEから開いた場合の3つ）

## 新ページのheadチェックリスト（blog記事のheadを参照）
1. GTMスクリプト（viewport直後・titleより上）+ body直後にGTM noscript
2. AdSenseメタタグ＋adsbygoogle.js（GTM直後）
3. title / meta description / canonical
4. favicon（/favicon.ico + /assets/favicon.png）+ apple-touch-icon（**/assets/apple-touch-icon.png**＝角まで塗った180px。透明の角があるとiPhoneのホーム画面で角が黒くなる）+ manifest
5. OGP（og:title/description/url/type/site_name/locale/image+width+height）
6. twitter:card(summary_large_image) + twitter:site(@majasco_jp) + twitter:image + **twitter:title + twitter:description**
7. sitemap.xmlに追加

## 構造化データ
- 全記事: Article JSON-LD（headline/description/datePublished/mainEntityOfPage）
- faq.html: FAQPage（7問・本文一致）／ index: WebSite + Organization（検索のサイト名・ロゴ向け）

## 広告（AdSense）
- **広告の置き場所と入れる順番（2026-11-04 決めた案・まだ入れていない）**: 判断に使う数字は GA4 の月間ページビュー。
  - 段階0（今・AdSense審査中）: 広告は出さない（ADS_APPROVED=false）。記事の中のアフィリエイトだけ
  - 段階1（AdSense承認したらすぐ・ページビューを問わない）: 今ある4枠＝記事の上下（article_top/bottom）・一覧の下（list_bottom）・LPの下（lp_bottom）
  - 段階2（目安 月3万PV）: 記事の中ほど（見出し6つ以上の長い記事だけ・真ん中の見出しの前）・PCの左の列（side_left）・**終わった試合の結果の「個人成績の下」**（終了・確定した試合だけ）・マイページ／仲間ページの過去の試合の下
  - 段階3（目安 月10万PV）: 終わった試合の結果のいちばん下（ボタンから離す）・仲間ページの通算順位の下・ブログだけ AdSense の自動広告を試す（画面の下に貼り付く広告と全画面の広告は切る）
  - 段階4（目安 月50万PV〜）: Google Ad Manager＋ヘッダー入札（Geniee・fluct・Ad Generation など。walica.jp と同じ形）を検討。申し込みの条件は各社で確かめる
  - **置かない**: 対局中のゲーム画面・点数入力のシート・設定・共有の画面（作った直後）・ログイン／引き継ぎ・運営者／規約／お問い合わせ。画面の下に貼り付く広告と全画面の広告は使わない
  - **戻す基準**: 枠を足した週に、ゲーム作成（group_create）か点数入力（round_submit）の数が前の週より1割以上減ったら、その枠を外す
- パブリッシャーID `ca-pub-9998035509478799`。ads.txt設置済み
- **サイト審査: 2026-07-10申請 → 2026-07-17不合格 → 対策後に再申請 → 2026-08-25に再び「有用性の低いコンテンツ」**。
  実施済み: 記事増強（全14記事を2,300〜3,000字）・運営者ページ/著者ブロック（E-E-A-T）・新規記事追加。
  **Phase 1（技術・構造対策）は2026-07-13完了**: 一覧4ページの静的HTML化+カテゴリ説明文（tools/build_post_lists.js）／
  全ページのフッター12リンク統一（運営者について含む）／faq 13問化・score-basics増補（計算実例・チップ収支・よくあるミス）／
  news記事2本をnoindex+sitemap除外／ads.jsの可視ビュー限定初期化。
  **Phase 2（記事の独自性注入）2026-07-13完了 → 再申請可能な状態**:
  (a)体験記2本を公開（blog-shukei-gakari=集計係10年の実話・blog-team-tournament=大人数チーム戦の開き方。開発者の一次情報）
  (b)blog-why-majascoに開発タイムライン実数（Manus2日→Claude Code1週間×10h/日・セッション100・目標1日1,000アクセス）
  (c)実写真4枚を5記事に掲載（名前は黒塗り。→ docs/image-tools.md）
  (d)ワースト3記事に牌姿図を注入（リーチ=テンパイ例／役一覧=タンヤオ・役牌／ドラ=表示牌→ドラ対応図。tools/make_tile_svg.py）
  ＋リーチ記事の出典なし確率表現を修正、リーチ棒の集計実体験をFAQに追記。
  **次のアクション（ユーザー操作）**: Search Consoleで主要ページのインデックス確認→AdSense「問題を修正しました」に
  チェック→「審査をリクエスト」。審査は数日〜2週間。
  **再申請に「2週間空ける」公式ルールはない**（修正の質が全て）。全対策完了後に1回で申請する（ユーザー操作）。承認されたらこの行を「承認済み」に更新
  **Phase 3（2026-08-25・2度目の指摘への対応）**: 前回は「記事の量＋E-E-A-T」で対応して通らなかったため、
  今回は**独自性**と**サイト内で完結する問い合わせ導線**の2点に絞った。
  (a) `contact.html` を新設。**フッターの「お問い合わせ」を外部Googleフォーム直リンクから /contact.html に変更**
      （全30ページ＋blog-site.jsのrenderChrome）。審査でサイト内に問い合わせ手段が見つからない状態を解消
  (b) 新規4記事。麻雀ルールの一般解説ではなく「セット麻雀の運営・集計」というまじゃすこ固有の領域に寄せた
      （blog-score-examples / blog-house-rules / blog-score-mismatch / blog-mawashi-uchi）
  (c) 既存16記事に、記事ごとに**別々の切り口**で一次情報セクションを追記（本文平均2,570字→4,515字）。
      切り口を割り当てたうえで、書き上がり後に**記事をまたいだ言い回しの重複を検出して修正**した
      （同じ文が複数記事に出ると「量産された薄い記事」に見えて逆効果）
  (d) faq.html を13問→19問、score-basics.html に「合計が0にならないときは」を新設してハブ化
  (e) LPのクロージング直後（.home-content）に読みものセクションを追加。
      トップから記事へ1クリックで届くようにし、lp_bottom広告枠の隣にコンテンツがある状態にした
  **Phase 4（2026-09-25・4回目＝9/20の「有用性の低いコンテンツ」への対応）**: 審査履歴は 7/17・8/3・9/5・9/20 の4回すべて不合格。
  管理画面には「ポリシー違反が見つかりました → 有用性の低いコンテンツ」と出る（ギャンブルの指摘ではない）。今回は「量と体裁」ではなく
  **ツールとしての独自の価値**と**どこにでもある内容の削減**に振った:
  (a) アプリ: 倍率・換算を機能ごと廃止／相手ごとの対戦成績／「あなたはどれ？」／まとめて選ぶ／まとめ（複数ゲームの通算順位）／
      Googleログイン（LOGIN_ENABLED=falseで準備中）／LINEから外のブラウザで開く共有URL
  (b) 審査中は空の広告枠を出さない（ADS_APPROVED=false）
  (c) 記事: 新記事 blog-season-ranking（日をまたいだ通算と相性）。重なる2本（符と翻・牌の種類）を統合して301
  (d) LP特徴カード・FAQ（21問）・運営者情報（実際の運営の記録＝2026年8月の13人・2日間チーム戦）
  **再申請は、ログイン・まとめをユーザーのスマホで確認して公開し、Search Consoleで新記事のインデックスを確認してから**。
  審査の結果が6〜15日で機械的に返ってきていたので、急いで出し直さない（リクエスト回数の上限表示も出ていた）
  **Phase 5（2026-10-05・再申請前の点検）**: 内部リンク切れ0・サイトマップ30件すべて実在・全ページに審査タグ（noindex以外）を確認。
  生HTMLから「倍率」「換算」を消した（JSのコメント・記事の「1,000点を1ポイントに換算」も「数えた」に）。古くなった説明（同じ人としてまとめる・
  試合ごとのチップ・持ち点の入れ直し方）を今の機能に合わせた。検証用の tests.html を本番から外した（firebase.json の ignore）。
  前回からの大きな変化はアプリ側（仲間ページ・記録の確定・結果のシート・マイページの成績）
  **Phase 6（2026-10-13・5回目の「有用性の低いコンテンツ」への対応）**: 通知の文面が「独自の価値・継続的なキュレーションと構造のメンテナンス・ユーザーの関心を集め維持」に変わった。
  量ではなく**更新が続いていること**と**ツールの価値が外から見えること**に振った: (a) 9〜10月の大きな機能（仲間ページ・マイページ・記録の確定）を、検索に載せるお知らせ3本に（実画面つき）
  (b) 更新履歴 /changelog.html (c) LPに実画面の段とお知らせの入口 (d) 古いお知らせに現状の追記・RSSの「収支」を除去。
  (e) 一般的なルール解説の統合: 19記事→15記事（リーチ・ドラ・鳴き→役、持ち物→マナー。301で転送）。**訪問者の少なさ（プレゼンス）はページの修正だけでは満たせない**ので、Search Console・アナリティクスの数字を見てから再申請する
- **競合の状況（2026-10-18 調査）**: 同じ「仲間内の成績記録・集計」のWebサービスで、**AdSenseの広告を表示しているところは無かった**。
  JanScore（janscore.com・1ページのLP＋アプリ）は `google-adsense-account` のメタタグ（pub-2267679746571982）と ads.txt はあるが、広告を出すコードが無い＝申請中か未承認と見られる。
  LPに「点数レート 点1〜点200（10G／千点）」「チップ収支」を出している（まじゃすこが消した表現）。
  雀記（janki.jp・2015年ごろからの会員制。符計算機・役一覧・点数計算機・FAQ）は adsbygoogle のコード（pub-7772832676502943）が**コメントアウトされて止まっている**・ads.txt なし＝今は出していない。
  MMC（mahjong-manage.com）は接続できず未確認。**ツール型のサイトは本文が少なく「有用性の低いコンテンツ」になりやすい**＝競合も同じ壁と見ている。
  まじゃすこは記事15本・FAQ・運営者情報・問い合わせ・更新履歴があり、中身の量では競合より多い
- **次の方針（2026-10-18）**: ページの修正より**訪問者（検索の表示・記事への流入）を増やしてから**出し直す（5回目の通知の「ユーザーの関心を集め維持」）。
  申請は Search Console・アナリティクスで数字が伸びたのを確かめてから（6〜15日で機械的に返ってくるので急がない）。
  並行して AdSense 以外（アフィリエイト：楽天は持ち物の記事で表示中・A8／審査の軽い広告）も検討する
- 枠は `/assets/ads.js` の AD_SLOTS で管理: article_top / article_bottom / list_bottom / lp_bottom
- **審査に通るまでは `ADS_APPROVED = false` で枠を一切描かない**（2026-09-25〜）。承認前は広告が配信されず、
  「高さ280pxの空白＋スポンサーリンク」が記事ごとに2つ並んで未完成のページに見えていた。
  審査に必要なのは<head>のadsbygoogle.jsだけ。**承認されたら ads.js の ADS_APPROVED を true にしてpush**
- スロットID空欄=非表示。追加時はAdSenseでディスプレイ広告ユニット作成→IDをAD_SLOTSへ（min-height:280px自動でCLS対策）
- **置かない場所**: スコア入力・ゲーム画面・まとめ画面・設定モーダル・privacy/terms・404（誤クリック防止）

## アフィリエイト（2026-10-15〜）
- AdSense と同じサイトに置いてよい（広告と見分けがつかない形・禁止商材でなければ可）。記事の中の `<div class="aff-box" data-aff="キー">` に /assets/affiliate.js がカードを描く
- **Amazonアソシエイト（トラッキングID `majasco-22`・2026-10-21登録）と楽天アフィリエイト**の両方を使う。審査中のAmazonは**申し込みから180日以内に一定の売上**が要る（届かなければ否認・再申請は可）。
  Kindle Unlimited の無料体験の紹介（`https://www.amazon.co.jp/kindle-dbs/hz/signup?tag=majasco-22`）は1人の登録につき定額の紹介料（紹介料率表の「特別プログラム」）。本の記事の #ku に置いた。読み放題の対象の本は月ごとに変わるので、特定の本を「読み放題」と書かない
- `AMAZON_TAG`（Amazonアソシエイトのトラッキングid）と `RAKUTEN_ID`（楽天アフィリエイトID）を入れた店のボタンだけ出る。両方空なら枠ごと非表示。リンクは各店の検索結果（商品の手入れ不要）
- 枠には必ず「PR」（ステマ規制）。Amazonを使うときは決められた一文を枠の下に出す（affiliate.js が自動で出す）。privacy.html の「4. アフィリエイトについて」
- 置く所: 記事の中の道具の話の直後だけ（今は blog-manner の持ち物）。アプリ画面・LPには置かない。値段・金額は書かない。賭けを連想させる道具は載せない

## 計測
- GTM `GTM-KMRMGKKV` 全ページ設置済み。index.htmlの`track()`がdataLayerへ送信
  （group_create / group_join / round_submit / share_copy）
- GA4はGTM経由で配信する構成を推奨（GTM管理画面でGA4タグを追加。コード変更不要）

## ブログ系ページの共通ヘッダー/フッター
- `/assets/blog-site.js` の `renderChrome()` が一元描画（中央ロゴ48px・右上「マイページ」＝`/#mypage`・**左上は戻るボタン用に空ける**（padding 56px））。ブログはログイン状態を知らないので、文言は「マイページ」で固定（開くとログイン中はマイページ、未ログインはログイン画面）
- **ヘッダーは上に残さない**（LPと同じ・2026-11-06）。記事の読んだところまでのオレンジの線（`.read-bar`）も**やめた**（2026-11-10 ユーザーの指定）
- **ヘッダーの大きさは全ページでLPと同じ**（2026-11-10 ユーザーの指定）: PC＝高さ64px・ロゴ48px／429px以下＝高さ58px・ロゴ42px／359px以下＝ロゴ38px。アプリ（index.html の `.global-header .global-logo img`）もブログ（blog-site.js の `.site-head .brand img`）も**画面の種類で変えない**（以前はLP・ブログの一覧だけ小さく、マイページ・記事などは48pxのままだった）。古い緑の見出しの帯だけだったページ（faq・privacy・terms・score-basics）にも共通ヘッダーを付け、blog-site.js を読む（帯はページの題名として残し、←はやめた）
- 各HTMLの静的.site-head/.site-footはJS無効時のフォールバック。デザイン変更はrenderChromeを直す
- **フッター（2026-10-27〜）**: ロゴと一言 → **「ブログ」は「麻雀のひろば」と呼ぶ**（2026-12-31 ユーザーの指定。アドレスは /blog.html のまま）。公式SNSはアイコンだけ（X・Instagram・YouTube・TikTok。2026-12-30 ユーザーの依頼で4つに）→ リンクを3つのまとまりに分ける（**使う**＝トップ・スコア計算の基本・よくある質問／**読む**＝ブログ・お知らせ・お知らせRSS／**このサイトについて**＝運営者について・お問い合わせ・利用規約・プライバシーポリシー）→ ©。
  見た目は `/assets/site-foot.css`（全ページ共通・スマホは2列＋「このサイトについて」を下に）。中身は **`python tools/site_footer.py`** が静的HTML（`<footer class="site-foot">`・LPの `<footer class="site-footer">`）を全部同じに書きかえ、`<head>` に site-foot.css を入れる。blog-site.js の `FOOT_HTML` と1文字も違わないこと（違えばスクリプトが止まる）。
  マイページ（個人・自分の成績・仲間ページ）はLPのフッターを写して置く＝`mountMpFooters`。404は © だけの簡単なフッターのまま
  （静的側はAdSense/クローラー対策の本体。リンクを増減するときは FOOT と FOOT_HTML を直してスクリプトを実行）
- **一覧4ページ（blog.html・/mahjong/・/news/・/blog/）の記事カードは静的HTML**。
  新記事公開時は BLOG_POSTS 追加後に `node tools/build_post_lists.js` を実行して再生成（→ docs/blog-spec.md）。
  各一覧の冒頭には200字以上のカテゴリ説明文（.cat-intro）を置く（空のJSシェルに戻さない）

## 検索まわりの注意
- **サイト内リンクは `/`（トップ）表記で統一。`index.html` と書かない**（重複URLがクロールされ
  Search Consoleの未登録一覧に出続ける。2026-07-28に96箇所を一括修正済み。canonicalは`/`）
- 検索結果のfavicon・サイトリンクはGoogle側依存。新ページはSearch Consoleでインデックス登録リクエスト推奨
- XのOGPカードはURL単位で約1週間キャッシュ（→ docs/image-tools.md）

## ギャンブル判定を避けるための線引き（2026-08-26〜）
- AdSense不合格が3回続き、表示は「有用性の低いコンテンツ」のままだったが、
  **賭博（賭け麻雀）を助長するツールと読まれている可能性**を疑って金銭を想起させる面を削った。
  日本では金銭を賭けた麻雀は刑法185条の賭博罪（最高裁昭28.10.7＝金額の多少を問わない）で、
  Googleパブリッシャーポリシーは「違法行為を助長するコンテンツ」を禁止している
- **いちばん危なかったのはトップページの生HTMLに出ていた換算例**:
  「例：スコア倍率が×100の場合、+123.0pts → +12,300bonus」「例：チップ倍率が×500の場合、+5枚 → +2,500bonus」。
  単位を円からbonusに置き換えても、換算式そのものを見せていては意味がない
- 実施した対策（案B）: ①スコア倍率の既定を「なし」に ②倍率をルール設定カードからオプションカードへ移動
  ③換算例を全ページから削除 ④LPの機能カード・イラストから収支/倍率/チップを削除
  ⑤FAQ・お知らせ・記事・規約の表現を「記録」ベースに統一
- **追加対応（2026-08-26）**: 機能は残したまま、画面に出る語を中立化した。
  「収支」→「換算」（スコア換算／チップ換算／換算合計）、表示単位の「bonus」は出さない。
  これで **index.html の生HTMLから「収支」と表示単位の bonus が0件**になった
- **2026-09-25に案C（倍率・換算の機能ごと廃止）を実施**。スコア倍率（×10〜×2000）とチップ倍率（既定×500）は、
  1pts=1,000点なので賭け麻雀のレート表・チップ1枚の相場と同じ数字に見えていた。残したのはチップの枚数の記録だけ
- 規約の「賭博行為との関係について」に、**金銭授受を前提にした一文を置かない**。
  「ユーザー間で金銭のやり取りを行う場合は…法令を遵守の上行ってください」は前段の
  「金銭のやり取りを仲介・助長する機能は含みません」と矛盾し、承知のうえで免責していると読める（2026-08-26に削除）

## 送る量をおさえる（Hosting の転送量）
Firebase は Blaze（使った分だけ払う。2026-11-14〜）。Hosting は月10GBまで無料で、こえた分は1GBごとに費用がかかる。**広まったページの重さ×見た人数**がそのまま費用になるので、作るときに軽くしておく。
- **上限（tools/weight_test.py。CI がデプロイ前に実行）**: 1ページ 1200KB・1ファイル 600KB・動画 1600KB。数えるのは HTML（gzip）＋そのページが読みこむ自分のサイトの画像・動画・JS・CSS。lazy の画像も数える（広まったときの最悪の量）。押した先の PNG・PDF は数えない
- 上限をこえてよいページは weight_test.py の `ALLOW` に理由つきで書く（今は index.html＝アプリ本体＋使い方の動画、blog.html と mahjong/index.html＝記事の一覧）。増やす前に軽くできないかを先に考える
- **画像の決まり**: 記事の中で見せる画像は WebP。表は make_webp.py（ロスレス・幅1588）、画面の写真は WebP の quality 80（JPEG の半分以下になる）、サムネは make_thumbs.py。大きな PNG・PDF は「押した先」にだけ置く。画面の最初に見えない画像は `loading="lazy"`
- **動画の決まり**: ページに埋めるのは短く・CRF 28 前後・`preload="metadata"` か `none`。SNS 用の動画（3D・ショート）はサイトに置かない（素材リポジトリと各 SNS に置く）
- **アプリ（index.html）**: 外から読むライブラリは CDN のまま（自分のサイトから配らない）。画像を足すときはスプライトか SVG
- SNS で広める予定の記事は、公開前に `python tools/weight_test.py --top 20` でそのページの重さを見る（めやす 700KB 以下）
- **ユーザーがコンソールでやること**: Hosting の「リリースの保存数」を10前後にする（古い版がストレージにたまる。10GB をこえると費用）／Google Cloud の「予算とアラート」で月の予算と通知メールを設定する

## 落とし穴
- **サイトの中のリンクには `.html` を必ず付ける**（`/blog-xxx` では本番で「ページが見つかりません」。2026-12-24 ヘルプの記事へのリンク5つ）。テストが `.html` を補って確かめていて気づけなかった → 書いてある形のまま調べる `python tools/link_test.py`（CIがpushごとに実行し、切れているとデプロイが止まる）
- 2026-10-22 自動デプロイが「Permission denied to get service [firebasehosting.googleapis.com]」(403) で失敗。firebase-tools 15.34.1 から、サービスアカウントに serviceusage.services.get（ロール「Service Usage ユーザー」）が要るようになったため。デプロイに使うサービスアカウント firebase-adminsdk-fbsvc@mahjong-score-2e8aa.iam.gserviceaccount.com に、Google Cloud の IAM で「Service Usage ユーザー」のロールを足して解決（同日。github-action-… という名前のアカウントは無い）。デプロイ失敗の原因はジョブのログ（GitHub Actions）で確かめる
- **firebase.json の ignore は `**/.*` だけでは隠しフォルダの中身（.git/config 等）が公開された**。`**/.*/**` も必須。CIの checkout は `persist-credentials: false`（トークンを .git/config に残さない）。セキュリティのヘッダー（nosniff・frame-ancestors・Permissions-Policy 等）は firebase.json の headers（2026-10-15）
- 続けてpushすると、前のデプロイ（スモークテストが長い）が後から終わり、新しい版を古い版で上書きした（2026-10-08、「回」の変更が本番に出ていなかった）。デプロイのワークフローに `concurrency`（`cancel-in-progress: true`）を入れて、新しいpushが来たら古い方を止める
- **AdSense審査は「形式要件OK」でも通らない**（2026-07-17・2026-08-25と2度「有用性の低いコンテンツ」）。
  1度目は「2,500字級＋E-E-A-T」で対応したが通らなかった。**字数を足すだけでは効かない**。
  効くと考えているのは「他サイトの焼き直しでないこと」で、麻雀のルール解説（役・リーチ・ドラ・符と翻）は
  どこにでもあるため、いくら厚くしても独自性にならない。**まじゃすこが一次情報を持つのは
  「セット麻雀の運営・集計」の領域**（ハウスルールの決め方・点数が合わないときの切り分け・回し打ちの成績の見方・
  アプリの計算ロジックから出した検算済みの計算例）なので、そこへ重心を移す方針にした
- **記事をまとめて増補するときは、記事をまたいだ言い回しの重複を必ず検査する**。
  同じ書き出しや同じ表が複数記事に出ると、量産コンテンツに見えて逆効果になる
  （2026-08で「集計係をしていると必ず出くわすのが」が5記事に出ていたのを検出して個別に書き直した）
- **記事に本文を追記する位置は「締めのCTA節の直前」**。末尾に足すと、締めのあとに本編が続く不自然な流れになる
- **サイト内に問い合わせページを置く**（外部フォームへのリンクだけにしない）。審査で導線が見つからない状態を避ける
- 全記事のArticle JSON-LDのauthorは Person（むにぃ・/about.htmlへリンク）で統一。著者ブロックはblog-site.jsが自動挿入（HTML個別編集不要）
- firebase.jsonのpublicは「.」= リポジトリ全部配信。**開発用ファイルを増やしたらignoreに追加すること**
- アセット（blog.css/blog-site.js）はブラウザキャッシュが強い。検証時は fetch(url, {cache:'reload'}) やクエリ付きで確認
- **Hostingのキャッシュヘッダー未設定だとデフォルトmax-age=3600**で、不具合修正が最大1時間ユーザーに届かない
- SPAのビュー切替は非同期なので、広告の可視判定はDOMContentLoaded時点のactiveクラスだけでは不十分
  → ads.jsは「共有URL起動（location.hashが9文字以上）」も見て先回りでスキップする
- news/のお知らせ記事は本文が短いためnoindex+sitemap非掲載で運用（一覧経由でユーザーには届く。増補して記事化するならnoindexを外す）
  → firebase.jsonのheadersで全ファイルCache-Control: no-cacheに設定済み（ETag再検証・304なら転送なし。2026-07-18）
- **アプリのUI名・文言を変えたら faq / score-basics / news記事などの外部ページの言及も同時に更新する**
  （2026.07: 「変更」ボタン→設定の編集、対局形式→試合形式、レート、旧倍率例示、個人成績→その他成績 が外部ページに残っていた。
  2026.08にカード名を **総合成績→総合順位／チーム成績→チーム順位／その他成績→個人成績** に変更。
  faq.htmlはFAQPage JSON-LDも本文とセットで直す）
- **会社PC（社内ネットワーク）からの本番確認**: 以前は majasco.jp 自体がZscalerでブロックされていたが（新規登録ドメインカテゴリ）、
  **2026-09-25時点では取得できる**（HTTP 200）。ただしPlaywright・ブラウザペインで本番を開くと**Firebaseにつながらない**ことがある
  （Local Network Access。対処は docs/app-spec.md の落とし穴）。開発検証はlocalhostプレビューが基本で、
  本番で実データの動きを見たいときはユーザーのスマホ回線に依頼する
- **公開リポジトリに一度pushしたファイルは履歴に残る**（2026.07に素材画像で発生→履歴書き換え+force pushで除去した）。
  非公開にしたいものは最初から majasco-assets（private）へ。force pushはユーザーの明示承認が必要

## 今季のMリーグ（/mleague/。2026-12-31〜 ユーザーの依頼）
- `python3 tools/mleague_now.py` が、データを取り直して /mleague/ と、麻雀のひろば（blog.html）の一番上の「今季のMリーグ」を書き直す（`--page`＝取り直さずページだけ）。HTMLは手で直さない
- もと: 成績＝公式サイトが自分のページで使っているデータ（m-league.jp/api/mleague/data?kind=games・stats。公に約束された口ではないので、ある日変わることがある）。動画＝YouTubeのチャンネルごとの新着（RSS・キーはいらない）。チャンネルは tools/data/mleague_career.json、番号は mleague_yt.json に控える
- **少ない場所に、ぎゅっと詰める**（2026-12-31 ユーザーの指定）: 最新の結果＝1試合を1段・4人の全身を横に並べる／チーム順位＝2列×5段（`standing`・見た目は blog.css の `.stg`。麻雀のひろばの一番上と同じ物）／チームと選手＝1チーム1段／個人成績＝はじめは10人・「40人全部を見る」で残り／動画＝横に動かす1列。せまい所のチーム名は、切れないように短い呼び名（`SHORT`）
- **毎日 1:12（日本時間）に自動で更新する**（`.github/workflows/mleague.yml`・2026-12-31 ユーザーの指定。AIは使わない）。変わりがなければ何もしない。コミットは github-actions[bot]、公開はいつもの firebase-hosting-merge.yml（点検つき）。手で動かす・止めるのは GitHub の Actions の画面。このファイルか mleague_now.py を直して push すると、その場で1回動く
- おかしい時は書かずに止まる（試合が減った・合計が合わない・10チームそろわない）。**セミファイナルからは出るチームが減り、ポイントも持ち越しになるので、`check` と並べ方を直す**（2027年3月ごろ）
- **チームロゴ・選手の絵**（2026-12-31 ユーザーの判断。Mリーグ画報のやり方にならう）: ロゴは assets/mleague/t、選手は自作のデフォルメの絵 assets/mleague/p（写真は使わない・似せて描き込まない・いつも全身）。ページの下に、非公式であること・権利の持ち主・修正や削除に応じることの一文を必ず出す。依頼が来たらすぐ外す。アプリの画面・広告・売り物には使わない

# 別PCセットアップ手順（どのPCでも同じ品質で動かすための構成）

> 設計思想: **正の情報はすべてクラウドにある**。コード・ルール・仕様＝GitHub（このリポジトリ）、
> 運用・タスク・投稿文＝Notion運用ハブ、画像素材＝privateリポジトリ majasco-assets。
> PCには「道具」を入れてcloneするだけで、どの端末でも同じ状態になる。

## 1. 道具のインストール（最初の1回だけ）
- **Git**（git-scm.com）
- **Node.js**（LTS）— プレビュー用 http-server に使用
- **Python 3** ＋ Pillow（`pip install pillow`）— 画像生成に使用
- **Playwright**（Python版＋Chromium）— tools/ の検証テスト `smoke_test.py` / `sync_test.py` / `account_test.py` に使用
  （実画面スクショ `shoot_app_screens.py`・操作デモ録画 `record_app_demo.py` も使う）。
  **CLAUDE.mdのルール3b〜3dで該当する変更のたびに実行が必須**（CIがpushごとに自動で回すのはsmoke_testだけ。
  sync_test・account_testは手元で回すしかないので、入っていないPCでは保存処理・ログイン・共有URLまわりの変更を検証しきれない）
  ```
  pip install playwright imageio-ffmpeg
  python -m playwright install chromium
  ```
  （imageio-ffmpegは操作デモ録画だけで使う。CIはLinuxなので `--with-deps` 付き、Windowsでは不要。
  ブラウザは `%LOCALAPPDATA%\ms-playwright` に入る＝Chromium本体とヘッドレス版で約310MB）。
  `circle_rules_test.py` / `view_rules_test.py` は標準ライブラリだけで動く（Playwright不要）。
  **動作確認済み**: Windows 11・Python 3.14・Playwright 1.63 で smoke / account / sync の3本がALL PASS（2026-09-25・会社PC）
- **Claude Code**（デスクトップアプリ / CLI / VS Code拡張のいずれか）→ **同じAnthropicアカウントでログイン**（プランはアカウントに紐づく）

## 1b. ショート動画を作るPC（2026-11-09）
- 追加の道具: `pip install numpy edge-tts truststore imageio-ffmpeg pillow playwright` と `python -m playwright install chromium`（make_narrated.py は起動時にこれらを読む）
- 字: `C:/Windows/Fonts/NotoSansJP-VF.ttf`（Noto Sans JP の可変フォント）が入っていること（tools/make_sns_v3.py の FONT）
- 声: VOICEVOX を起動しておく（http://127.0.0.1:50021）。`python tools/make_narrated.py [名前] --vv 3 ずんだもん zundamon`
- 素材: 素材リポジトリ（まじゃすこ素材/）の `video/clips/`（操作の録画14本）と `video/pages/`（記事の画面）を使う。pull が `invalid index-pack` で止まるPCは `git -c http.version=HTTP/1.1 pull`
- 声なしで見た目だけ確かめる: `python tools/make_narrated.py [名前] --draft`

## 1c. 3Dの対局の動画を作るPC（2026-11-11）
- Blender の中身（bpy）を Python に入れる: `pip install bpy`（約430MB）。**bpy は Python の版が決まっている**（bpy 5.3 は Python 3.13 用）。
  PCの Python が別の版（会社PCは 3.14）なら、3.13 を別に入れて専用の環境を作る: `py -3.13 -m venv .venv-b3d` → `.venv-b3d\Scripts\pip install bpy pillow`
  - pip で入らないPCは、Blender 本体（blender.org）を入れて `blender -b -P tools/b3d/scene.py -- --tex … --out …` でも同じ台本が動く（引数は `--` のあと）
- 手順（どれも本体のフォルダで）:
  1. 牌の絵: `python tools/b3d/make_tile_tex.py out/b3d/tex`（Playwright を使う。ふだんの Python でよい）
  2. コマ: `.venv-b3d\Scripts\python tools/b3d/scene.py --tex out/b3d/tex --out out/b3d/an1 --theme dark --anim --size 540x960 --samples 32`（止まっても同じ命令で続きから）
  3. 動画: `python tools/b3d/make_clip.py out/b3d/an1 out/b3d/chi-test.mp4`（手順の字をのせて mp4 に）
- 速さ: GPU の無いPCは Cycles の CPU で1コマ20〜30秒（8秒ぶん96コマで約40分）。GPU があるPCは scene.py の `sc.cycles.device = "CPU"` を `"GPU"` に変えると速い（Blender の設定でGPUを有効にしてあること）
- `out/` と `.venv-b3d/` は .gitignore 済み。できた動画は素材リポジトリの `3d/` に置く
- くわしい決まり・落とし穴は docs/video-3d.md

## 2. リポジトリの取得
任意の場所で:
```
git clone https://github.com/1046nee/mahjong-score.git mahjong
cd mahjong
git clone https://github.com/1046nee/majasco-assets.git "まじゃすこ素材"
```
- GitHubのログインを求められたらブラウザ認証（majasco-assetsはprivateのため必須）
- `まじゃすこ素材/` は本体の.gitignore対象なので、この入れ子構成で正しい

## 3. Claude Codeで開く
- **mahjongフォルダをプロジェクトルートとして開く**（CLAUDE.mdが自動で読み込まれ、ルール・ルーティングが効く）
- Notion連携（notion-*ツール）はClaudeアカウントに紐づく。使えない場合はコネクタ設定からNotionを再認証
- プレビューは `.claude/launch.json` の "mahjong" 設定（http-server・port 8081）を使う

## 4. 初回の動作確認（Claudeに順に頼む）
1. 「git pull して、CLAUDE.md と docs の構成を確認して」
2. 「プレビューを起動してトップページを表示して」
3. 「python tools/make_ig1.py を実行して画像が生成できるか確認して」
4. 「python tools/smoke_test.py を実行して通るか確認して」（Playwrightが入っているかの確認を兼ねる）

## 5. 自動pull（リモートセッションの成果物を手元に自動反映・推奨）
Claude Code on the Webなどリモート環境からpushされた変更（画像素材・コード）を、手元PCが自動で取り込む仕組み。
mahjongフォルダでPowerShellを開いて1回だけ実行:
```
powershell -ExecutionPolicy Bypass -File tools\install_auto_pull.ps1
```
- タスクスケジューラに「majasco-auto-pull」を登録（ログオン時＋30分ごと。管理者権限不要）。
  会社PCなどでタスク登録が「アクセス拒否」される場合は、**スタートアップフォルダの常駐スクリプト方式へ自動フォールバック**する
  （majasco-auto-pull.vbs がログオン時に隠しウィンドウで起動し30分ごとにpull。多重起動は防止済み）
- 本体と「まじゃすこ素材」など入れ子cloneをまとめて **fast-forwardのみ** でpull。
  mainブランチ以外・未pushのローカルコミット・衝突があるときは**何もせずスキップ**するので手元の作業は壊れない
- ログ: `%LOCALAPPDATA%\majasco\auto-pull.log`（更新・スキップがあったときだけ記録）
- 解除: 同じコマンドに `-Uninstall` を付けて実行
- **注意: 「作業前に必ずpull」の絶対ルールはこれがあっても維持する**（自動pullは30分間隔なので直前の変更は拾えていないことがある）

## 6. 運用ルール（2台で安全に使うために）
- **同期はCLAUDE.mdの絶対ルールで担保**: 作業前に必ずpull・変更ごとにpush。これを守る限り、どちらのPCで作業しても常に最新が正になる
- **同時に2台で作業しない**（交互に使う。万一衝突したらpull時にClaudeが検知して報告する）
- 素材を生成・変更したら `まじゃすこ素材/` の中でも add→commit→push（Claudeが実施）
- 会話履歴とClaudeのローカルメモリは**端末ごとに別**。引き継ぐべき知識は docs/ とNotionに書くのが前提
  （だから「トラブルは落とし穴へ追記」ルールが重要）

## 7. 環境差の注意
- 画像生成ツールはWindowsフォント前提（`C:\Windows\Fonts\NotoSansJP-VF.ttf` / `seguiemj.ttf`。Windows 11なら標準搭載）。
  **Macで使う場合は tools/ 内のFONT/EMOJIパスの変更が必要**
- **gitのコミッターは repo-local で設定する（必須）**: 本体と素材リポジトリのそれぞれで `git config --local user.name 1046nee` と `git config --local user.email <1046nee のアドレス>`。会社PCは global が未設定で、そのままだと会社のアドレスが入って公開される。global は会社の作業と食い違うので変えない（CLAUDE.md 4b）
- 会社PCでは `firebase login` が失敗する（社内のセキュリティソフトが止めているとみられる。2026-08-05）。Firebase CLI の操作は個人PCで
- 会社PC（社内ネットワーク）: majasco.jp は以前Zscalerでブロックされていたが、2026-09-25時点では取得できる。
  ただしPlaywright・ブラウザペインで**本番**を開くとFirebaseにつながらないことがある（docs/app-spec.md 落とし穴）。
  localhostから開くテスト（smoke / sync / account）は影響なし。本番DBへのREST（circle_rules / view_rules）も届く（2026-09-25確認）

## 落とし穴
- タスクスケジューラの繰り返し期間に `[TimeSpan]::MaxValue` は使えない（XML値 P99999999DT... が「範囲外」で登録失敗）
  → `New-TimeSpan -Days 3650` など有効な有限値を指定する（install_auto_pull.ps1で対応済み）
- 会社PC（社内ポリシー）では Register-ScheduledTask 自体が「アクセス拒否」(0x80070005) になることがある
  → スタートアップフォルダ＋常駐スクリプト方式なら管理者権限・タスク登録権限なしで動く（install_auto_pull.ps1が自動フォールバック）
- pipがユーザー領域に入れた場合（「normal site-packages is not writeable」と出る）、`playwright.exe` はPATHの通らない場所に入る
  → コマンドは必ず `python -m playwright ...` の形で実行する（`playwright install` と直接打つと「見つからない」になる）
- .ps1に日本語コメントを書くならUTF-8 **BOM付き**で保存（Windows PowerShell 5.1はBOM無しをANSIと解釈して文字化け・パースエラーの危険）。
  スタートアップ用.vbsはUTF-16（-Encoding Unicode）で書けば日本語パスも安全

## 秘密のファイル（GitHubに上がらない・必要なときだけ各PCで作る）
- `tools/.rakuten-access-key` — 楽天ウェブサービスの accessKey（1行）。**本の記事に本を足す・表紙を取り直すとき（`python tools/fetch_book_covers.py`）だけ必要**。値は楽天ウェブサービスのアプリ管理画面で見られる。applicationId は公開してよい値でスクリプトに書いてある
- `tools/.youtube-api-key` — YouTube Data API のキー（1行）。**毎月のチャンネル情報の取り直し（`python tools/fetch_yt_channels.py`）に必要**。Google Cloud（mahjong-score-2e8aa）の「認証情報」で見られる。YouTube Data API v3 だけに制限済み
- `tools/.appcheck-debug-token` — App Check のデバッグ用トークン（1行）。App Check を強制したあと、本番DBのテスト（circle/lock/view_rules・lock_app・sync）を流すときだけ必要。Firebaseコンソール → App Check → アプリ →「デバッグトークンを管理」

## 投稿用の素材を Google ドライブに置く（2026-11-06〜・個人PC）
1. 「Google ドライブ パソコン版」を入れて、Googleアカウントでログインする（エクスプローラーに「Google Drive (G:)」が出る）
2. 本体のフォルダで `tools\copy_to_drive.bat` をダブルクリック
   - 先に「まじゃすこ素材」を git pull し、`G:\マイドライブ\まじゃすこ 投稿素材\` の下に「ショート動画（声入り）」「SNS画像（v3）」「Instagram画像（ig）」をコピーする
   - コピー先は元と同じ中身にそろえる（素材リポジトリから消した物はドライブからも消える）。録画のコマ（clips）などは入れない
   - ドライブの場所が違うときは `tools\copy_to_drive.bat "D:\マイドライブ"` のように渡す
3. 新しい動画・画像ができたら、もう一度 2 を実行するだけ

# Muse活用ログ（AI活用ブログ）

Xアカウント @muse_katsuyo の記事版。Cloudflare Workers（静的アセット）で無料公開。
**公開中（2026-12-02）：https://muse-katsuyo-blog.mujindo-shop.workers.dev**

## 構成
- `DESIGN.md` — サイト設計案（名前候補・カテゴリ・記事の型）
- `ARTICLE-CANDIDATES.md` — 初期記事候補リスト
- `build.py` — 依存ゼロの静的生成（`python3 build.py` → `public/`）
- `content/articles/` — 記事原稿（Front matter に `draft: true` で下書き）
- `content/pages/` — 運営者情報 / プライバシーポリシー / 免責事項
- `templates/` — 全記事共通でタイトル直下に PR 表記が入る

## Cloudflare 設定（公開中）
- 現行UIでは Pages 単独作成がなく Workers に統合。プロジェクト名 `muse-katsuyo-blog`、GitHubリポジトリ連携で自動デプロイ
- `wrangler.toml` は Workers 静的アセット形式（`[assets] directory = "./public"`、`workers_dev = true`）
- 完成済み `public/` をリポジトリに収録しているため、ビルド工程に依存せずデプロイできる（記事更新時は build.py で再生成してから public/ ごとpushする）
- 独自ドメインは初収益が見えてから

## 運営フロー
- 詳細は `OPERATIONS.md`（週1・記録型、2026-12-18改訂。旧フルオート／週2本前提は置き換え）
- 週1本くらい、その週の動画やXのまとめを記録として残す（AIっぽさ・自分語りは避け、世界観ごとに分ける）→ 執筆 → Geminiレビュー＋ChatGPT反証チェック → 合格した記事のみ公開 → 公開後の振り返り・改善を `reviews/RETROSPECTIVE-LOG.md` に記録し、次回着手前に参照 → 計測・月次報告。X告知は下書きまで
- 月次報告は収益の発生・確定を必ず含め、初収益を確認した月は勤務先への副業申請のタイミングをあわせて知らせる（ユーザー方針：申請は収益が出始めてから。2026-12-02決定）
- ASP登録は、公開段階で広告リンク挿入が必要になった時点でユーザーへ知らせる。それまでは促さない

## 公開前チェック
- [x] サイト名の確定：「Muse活用ログ」（2026-12-02決定）
- [x] 運営者情報の記入（2026-12-02：運営者名は「Muse活用ログ 運営者」、連絡先はX @muse_katsuyo とし、実名・個人メールは公開しない形にした）
- [x] ユーザーの公開指示（2026-12-02「実行して」）／記事4本を公開状態にし、公開ビルド検証済み
- [x] GitHubリポジトリ作成・push（2026-12-02：専用アカウント muse-katsuyo に `muse-katsuyo-blog` を作成し、17ファイルを初回push済み。commit daa66f8e）
- [ ] ASP登録（A8.net / もしも / afb / Impact.com）— リンク挿入が必要になった時点で知らせる
- [x] Cloudflare アカウント作成・デプロイ（2026-12-02：公開URL https://muse-katsuyo-blog.mujindo-shop.workers.dev を Muse が実際に開いて、トップの記事一覧4本と記事ページのPR表記を確認済み）

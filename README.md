# Muse活用ログ（AI活用ブログ）

Xアカウント @muse_katsuyo の記事版。Cloudflare Pages で無料公開する想定の静的サイト雛形。
**現在は未公開。** 公開・リポジトリ作成・デプロイはユーザーの承認後に行う。

## 構成
- `DESIGN.md` — サイト設計案（名前候補・カテゴリ・記事の型）
- `ARTICLE-CANDIDATES.md` — 初期記事候補リスト
- `build.py` — 依存ゼロの静的生成（`python3 build.py` → `public/`）
- `content/articles/` — 記事原稿（Front matter に `draft: true` で下書き）
- `content/pages/` — 運営者情報 / プライバシーポリシー / 免責事項
- `templates/` — 全記事共通でタイトル直下に PR 表記が入る

## Cloudflare Pages 設定（デプロイ時）
- Build command: `python3 build.py`
- Build output directory: `public`
- 独自ドメインは初収益が見えてから。開始時は `*.pages.dev`

## 運営フロー
- 詳細は `OPERATIONS.md`（フルオート設計）
- 企画の自動選定 → 執筆 → Geminiレビュー＋ChatGPT反証チェック → 合格した記事のみ自動公開 → 計測・月次報告。X告知は下書きまで
- 月次報告は収益の発生・確定を必ず含め、初収益を確認した月は勤務先への副業申請のタイミングをあわせて知らせる（ユーザー方針：申請は収益が出始めてから。2026-12-02決定）
- ASP登録は、公開段階で広告リンク挿入が必要になった時点でユーザーへ知らせる。それまでは促さない

## 公開前チェック
- [x] サイト名の確定：「Muse活用ログ」（2026-12-02決定）
- [x] 運営者情報の記入（2026-12-02：運営者名は「Muse活用ログ 運営者」、連絡先はX @muse_katsuyo とし、実名・個人メールは公開しない形にした）
- [x] ユーザーの公開指示（2026-12-02「実行して」）／記事4本を公開状態にし、公開ビルド検証済み
- [ ] GitHubリポジトリ作成（方針決定 2026-12-02：ブログ専用GitHubアカウントを新規作成し、そこに空リポジトリ `muse-katsuyo-blog` を作る。Muse GitHub Appには作成権限がなく403だった）
- [ ] ASP登録（A8.net / もしも / afb / Impact.com）— リンク挿入が必要になった時点で知らせる
- [ ] Cloudflare アカウント作成 — リポジトリへpush後に案内

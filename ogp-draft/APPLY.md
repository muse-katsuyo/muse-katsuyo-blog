# OGP適用手順（承認後に実施する内容。まだ何も公開していない）

## 1. 画像を配置
`ogp-draft/ogp.png` を `affiliate-blog/static/ogp.png` にコピーする。
build.py は static/ のファイルを public/ へそのままコピーするので、次回ビルドで公開される。

## 2. メタタグを templates/base.html の <head> に追加
（`<meta name="description" ...>` の直後）

<meta property="og:type" content="website">
<meta property="og:site_name" content="Muse活用ログ">
<meta property="og:title" content="{{title}} | Muse活用ログ">
<meta property="og:description" content="{{description}}">
<meta property="og:image" content="https://muse-katsuyo-blog.mujindo-shop.workers.dev/ogp.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@muse_katsuyo">

## 3. ビルド＋再公開＋確認
- `python3 build.py` を実行し、public/ogp.png が生成されることを確認
- 既存の公開フロー（Cloudflare Workers、prebuilt public/ を push）で再公開
- 公開後 https://muse-katsuyo-blog.mujindo-shop.workers.dev/ogp.png が開けることを確認
- Xのカード表示は、Phase 2告知を投稿する前にカードバリデータ等で確認するのが望ましい

## 備考
- ヘッダー画像・ファビコンは今回の対象外。OGPが決まった後の次の検討候補。
- 画像はコード描画（PIL）のため再生成が容易。修正点があれば make_ogp.py を直して再実行する。

# AGENTS.md

AIエージェント(Claude Code、Codex など)がこのリポジトリで作業するときの指示です。詳しいルールは [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) にあり、食い違う場合はそちらを優先してください。

## このリポジトリについて

有名Webサービスのインフラ構成を、公開されている技術記事をもとにサービス別・年度別に整理した辞書です。読者はインフラ初学者で、将来は静的サイトとして公開します。説明文は日本語で書きます。

## ディレクトリ構成

```
services/<service-id>/          # service-id は小文字英数字とハイフン(例: discord)
  service.yaml                  # 基本情報と年表(schema/service.schema.json)
  snapshots/<as_of>.md          # その時点の構成(フロントマターは schema/snapshot.schema.json)
schema/                         # JSON Schema
taxonomy/                       # 検索用の語彙(製品・部品・ジャンル・定番パターン)
docs/CONTRIBUTING.md            # 書き方のルール
site/build.py                   # 簡易サイトの生成(dist/ に出力。手順は docs/site-infra.md)
site/search_index.py            # 検索用タグの検査、docs/patterns.md と検索用 JSON の生成
terraform/                      # サイトの S3 + CloudFront(バージョンは完全一致で固定。勝手に上げない)
```

新しいサービスを足すときは、既存の `services/discord/` を見本にしてください。追加したら README.md の「収録サービス」表も更新します。

## 必ず守ること

1. **出典のない情報は書かない。** スナップショットごとに `sources` を最低1件入れ、可能な限り公式ブログ・公式登壇資料などの一次情報(`kind: official`)を使う。二次情報だけなら `confidence: low`。
2. **出典は実際に開いて確認する。** URL・公開日・著者・数値は記事本文で確かめてから書く。記憶や推測で埋めない。`accessed` には確認した日付を書く。
3. **元記事の図・画像は転載しない。** ロゴやスクリーンショットも入れない。構成図は記事の文章から Mermaid で描き直す。例外として、AWS・Google Cloud が構成図用に配っている公式アイコン(`site/diagram/icons/`)だけはサイト用の図(`.d2`)で使ってよい。
4. **記事に書かれていない部分は推測で埋めない。** 図では点線 `-.->` と「(記事に記載なし)」で示し、本文でもそう断る。
5. **本文を長く引用しない。** 要約と、数値などの事実だけを書く。
6. **`as_of` は記事の公開日ではなく、構成がその状態だった年。** ファイル名も `as_of`(同じ年に複数あれば `2022-05.md`)。

## スナップショットの書き方

- フロントマター: `service`, `as_of`, `title`, `summary`, `scale`(任意), `technologies`, `changes`, `sources`, `cloud_providers`, `ci_cd`, `patterns`, `confidence`。
- 本文: 「構成のポイント」→「構成図」(Mermaid、基本は `flowchart LR`)→ 前のスナップショットとの比較表(2つ目以降)→「初学者向けメモ」。
- `cloud_providers` には、その時点でアプリやデータを主に動かしている基盤を付ける(値と判定基準は docs/CONTRIBUTING.md の「クラウドタグ」)。出典に書かれていなければ推測せず `[unknown]`。
- `ci_cd` には、出典に書かれた CI/CD・デプロイの仕組み(ビルド・テスト・デプロイ方法・IaC など)を書く。書かれていなければ `summary: 不明`(docs/CONTRIBUTING.md の「CI/CD・デプロイ」)。
- `logging` には、出典に書かれたログの集め方・貯め方・使い方(収集・転送・保存先・保存期間・分析や監視)を書く。書かれていなければ `summary: 不明`(docs/CONTRIBUTING.md の「ログの集め方・貯め方」)。
- 検索用のタグを付ける(docs/CONTRIBUTING.md の「検索用のタグ」): `technologies` の各行に `products`(taxonomy/products.yaml の id。製品名がなければ `components`)、スナップショットに `patterns`(taxonomy/patterns.yaml の id、なければ `[]`)、新しいサービスの `service.yaml` に `genres`(と分かれば `platforms`)。辞書にない製品は taxonomy/products.yaml に足す。
- その年に変わった要素には `:::changed`(または `class ... changed`)で色を付ける。
- 新しいスナップショットを足したら、`service.yaml` の `timeline` にも対応する項目(`snapshot: "<as_of>"`)を足す。

## 確認方法

変更後、メタデータがスキーマに合うか確認してください(要 `pyyaml` と `jsonschema`)。

```sh
python3 - <<'PY'
import glob, json, yaml, jsonschema
sv = json.load(open("schema/service.schema.json"))
ss = json.load(open("schema/snapshot.schema.json"))
for f in glob.glob("services/*/service.yaml"):
    jsonschema.validate(yaml.safe_load(open(f)), sv)
for f in glob.glob("services/*/snapshots/*.md"):
    fm = open(f, encoding="utf-8").read().split("---")[1]
    jsonschema.validate(json.loads(json.dumps(yaml.safe_load(fm), default=str)), ss)
print("ok")
PY
```

検索用のタグは次で検査し、定番パターンの一覧(docs/patterns.md)を作り直します(要 `pyyaml`)。

```sh
python3 site/search_index.py --write-docs
```

Mermaid 図は GitHub のプレビューか https://mermaid.live で表示できることを確認します。

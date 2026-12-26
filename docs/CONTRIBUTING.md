# 書き方のルール

## 1. 出典

- 1スナップショットにつき最低1件、できればサービス自身の一次情報(公式エンジニアリングブログ、公式登壇資料、AWS等の公式事例)を入れます。
- `sources[].kind` で一次情報(`official`)と二次情報(`third-party`: 解説記事・ニュース)を区別します。二次情報のみの場合は `confidence: low` にします。
- `accessed` には確認した日を書きます。リンク切れに備え、可能なら Internet Archive の URL を `archive` に入れます。

## 2. 図(Mermaid)

- 元記事の図をトレース・転載しません。記事の文章から読み取れる要素だけで描き直します。
- 基本は `flowchart LR`(左がユーザー、右がデータストア)。
- 記事に書かれていない部分は点線 `-.->` と「(記事に記載なし)」で示します。
- その年に変わった部分には `:::changed` クラスを付けて色を変えます。
- ラベルに `()` `[]` `{}` などの記号を含むときは、`node["ラベル(補足)"]` のようにダブルクォートで囲みます(囲まないと構文エラーになり GitHub で表示されません)。

### サイト表示用の図(D2・試行中)

- `snapshots/<as_of>.md` と同じフォルダに `<as_of>.d2` を置くと、サイトではその図(ビルド時に SVG 化)を表示し、md の Mermaid 図は「Mermaid 版」として折りたたみます。`.d2` がなければ従来どおり Mermaid を表示します。
- md の Mermaid 図は消さずに残します(GitHub 上で読む人向け)。中身は2つで食い違わないようにします。
- 先頭で `...@../../../site/diagram/style` を読み込み、共通のクラス(`ext` `cloud` `group` `svc` `node` `changed` `unknown` `flow` `unknown-edge`)で描きます。色の決まりは Mermaid と同じ(変わった部分=黄色、記事に記載なし=点線)。
- 基本は `direction: down`(サイトの幅に収まり、文字が小さくならない)。要素が少なければ `right` でもよい。
- 出典に AWS・Google Cloud のサービス名が書かれていれば、`svc` クラスと公式アイコン(`site/diagram/icons/`)で描き、`cloud` クラスの枠(「AWS クラウド」など)で囲みます。書かれていないサービス名やクラウドは足しません。
- クライアント・サーバー・データベースなど公式アイコンのない部品は、汎用アイコン(`site/diagram/icons/generic/`)で描きます。
- 新しいスナップショットでは、Mermaid 図を書いたあと `python3 site/mermaid_to_d2.py services/<id>/snapshots/<as_of>.md` で `.d2` の下書きを作り、サイトで表示を確かめます。アイコンはラベルに書かれた名前から自動で付きます(規則はスクリプトの `ICON_RULES`)。クラウドの枠は自動では付かないので、付けるときは記事で確かめてから手で足します。
- 見本: クラウドの枠あり `services/new-world/snapshots/2021.d2`(AWS)・`services/pokemon-go/snapshots/2021.d2`(Google Cloud)、自動生成 `services/discord/snapshots/2023.d2`。
- 手元で確認するには D2 CLI(`.github/scripts/install-d2.sh` と同じ版)を入れて `d2 --watch services/<id>/snapshots/<as_of>.d2` か `python3 site/build.py`。

## 3. 年度(as_of)の決め方

- 記事の公開日ではなく、**記事が説明している構成がその状態だった年**を `as_of` にします。
- 例: 2017年1月の記事が「2015年末にCassandraへ移行した」と書いていれば、移行前の構成は `2015`、記事時点の構成は `2017`。
- ファイル名は `as_of` の年(同年に複数あれば `2022-05.md` のように月まで)。

## 4. 確度(confidence)

| 値 | 意味 |
|---|---|
| high | 一次情報に構成要素と規模が明記されている |
| medium | 一次情報はあるが、一部を複数記事から組み合わせている |
| low | 二次情報のみ、または推測を含む |

## 5. クラウドタグ(cloud_providers)

大手クラウドを使っているかどうかで絞り込めるよう、スナップショットごとに基盤のタグを付けます。年によって変わるので(例: Netflix は 2008 年 `on-premises` → 2016 年 `aws`)、サービス単位ではなくスナップショット単位で持ちます。

| 値 | 意味 |
|---|---|
| aws | Amazon Web Services |
| gcp | Google Cloud |
| azure | Microsoft Azure |
| oci | Oracle Cloud Infrastructure |
| alibaba-cloud | Alibaba Cloud |
| ibm-cloud | IBM Cloud |
| other-cloud | 上記以外のクラウド(本文に名前を書く) |
| on-premises | 自社または親会社のデータセンター、自社で運用する物理サーバー(コロケーション含む。例: Facebook のデータセンター) |
| unknown | 出典に基盤が書かれていない |

- **そのスナップショットの `sources` に挙げた出典に書かれていることだけで判定します。** 一般に知られている情報や記憶で埋めず、根拠にした記事は `sources` に入れます。分からなければ `[unknown]`(他の値と併用不可)。
- 移行の途中や併用(ハイブリッド)なら複数並べます。例: `[aws, on-premises]`。
- CDN や SaaS(監視ツールなど)は含めず、アプリとデータを主に動かしている場所を書きます。
- 書式: `cloud_providers: [aws]`

## 6. 書いてよいこと・いけないこと

- 記事本文の長い引用はしません。要約し、数値など事実のみを書きます。
- ロゴ・スクリーンショット・元図の画像はリポジトリに入れません。

## 7. CI/CD・デプロイ(ci_cd)

インフラの構成図と合わせて、コードがどうビルド・テストされ、本番にどう出ていくかも記録します。別ファイルにはせず、スナップショットのフロントマターに書きます。

```yaml
ci_cd:
  summary: Lambda が GitLab(EC2)に待ちのビルドがないかを定期的に問い合わせ、あれば Launch Template からビルド用の EC2 を起動する。成果物は S3 に置く。
  tools: [GitLab, AWS Lambda, Amazon EC2, Amazon S3]
```

- **新しいスナップショットでは必ず書きます。** 出典に書かれていなければ `summary: 不明` とし、`tools` は省きます。推測で埋めません。
- 判定は `cloud_providers` と同じく、そのスナップショットの `sources` に書かれていることだけで行います。
- 対象: ビルド・テストの自動化、デプロイの方法(ブルー/グリーン、カナリアなど)、IaC(Terraform、AWS CDK など)、コンテナイメージの作り方、リリースの頻度など。
- 記事が CI/CD そのものの話で、構成図に描く価値があるときは、構成図に含めても構いません。
- `tools` には出典に名前が出てくるものだけを書きます。
- 既存のスナップショットには、まだ `ci_cd` がないものもあります(任意項目として扱い、追記は歓迎)。見本: `services/deadhaus-sonata/snapshots/2020.md`。

## 7.5 ログの集め方・貯め方(logging)

アプリやサーバーのログ・イベントを、どう集めて、どこに貯め、何に使っているかを記録します。CI/CD と同じく、スナップショットのフロントマターに書きます。

```yaml
logging:
  summary: バックエンドのイベントを Kinesis Data Firehose で S3 に貯め、Glue・Lambda・Athena で変換して Redshift で分析する。
  tools: [Amazon Kinesis Data Firehose, Amazon S3, AWS Glue, Amazon Redshift]
```

- **新しいスナップショットでは必ず書きます。** 出典に書かれていなければ `summary: 不明` とし、`tools` は省きます。推測で埋めません。
- 判定は `sources` に書かれていることだけで行います。
- 対象: ログ・イベント・メトリクスの収集(エージェント、SDK)、転送(キュー・ストリーム)、保存先(オブジェクトストレージ、DWH、検索エンジン)、保存期間、分析・監視・アラートへの使い方。
- 構成図にすでに描かれている分析基盤も、ここに要約して構いません(検索や比較のため)。
- 既存のスナップショットには、まだ `logging` がないものもあります(任意項目)。見本: `services/dead-by-daylight/snapshots/2019.md`。

## 8. 検索用のタグ(products・components・patterns・genres)

将来のサイトで「DynamoDB を使っているサービス」「Google Cloud のゲーム」「マッチメイキングの型」のように横断して探せるよう、検索用のタグを付けます。簡易サイトの「検索・絞り込み」ページ(`/search/`)もこのタグで絞り込みます。語彙は `taxonomy/` にまとめ、データからは id で参照します。

| 検索の軸 | 書く場所 | 語彙 |
|---|---|---|
| クラウド | スナップショットの `cloud_providers`(5章) | このファイルの表 |
| 使用サービス・製品 | `technologies[].products` | [taxonomy/products.yaml](../taxonomy/products.yaml) |
| 部品の種類(CDN・リレーショナルDB など) | 製品から自動で決まる。製品名がない行だけ `technologies[].components` | [taxonomy/components.yaml](../taxonomy/components.yaml) |
| 定番パターン | スナップショットの `patterns` | [taxonomy/patterns.yaml](../taxonomy/patterns.yaml)(一覧と解説: [patterns.md](patterns.md)) |
| ジャンル・端末 | `service.yaml` の `genres`・`platforms` | [taxonomy/genres.yaml](../taxonomy/genres.yaml) |

```yaml
# service.yaml
category: game
genres: [game, fighting]      # 下位ジャンルを付けるときは親(game)も付ける
platforms: [pc, console]      # 任意。出典や公式の説明で分かるものだけ

# snapshots/<as_of>.md のフロントマター
technologies:
  - { name: Amazon RDS for PostgreSQL, category: database, role: メタデータ, products: [amazon-rds, postgresql] }
  - { name: CloudFormation / Terraform, category: other, role: IaC, products: [aws-cloudformation, terraform] }
  - { name: キャッシュ層, category: cache, role: 読み取りを受ける(製品名は記事に記載なし), components: [cache] }
patterns: [primary-read-replicas, container-platform]
```

- **新しいスナップショット・サービスでは必ず付けます。** `technologies` の各行には `products` か `components` のどちらかが必要です(スキーマで検査)。
- `products`: 1行に複数の製品を書いたとき(`Amazon SNS / Amazon SQS` など)は全部並べます。マネージドDBはサービスとエンジンの両方を付けます(`[amazon-rds, mysql]`)。辞書にない製品は `taxonomy/products.yaml` に足します(id は小文字英数字とハイフン、自社製は `<会社>-<名前>`)。表記ゆれ(`Memcache` と `memcached` など)は同じ id にまとめます。
- `components`: 製品名が記事に書かれていない部品(「キャッシュ層」「データベースサーバー」など)だけに付けます。種類も分からなければ `database` のような「種類不明」の id を使い、推測で細かくしません。
- `patterns`: そのスナップショットの出典に書かれた構成から、当てはまる型をすべて付けます。当てはまるものがなければ `[]`。「記事に記載なし」の部分から推測して付けません。どのパターンにも当てはまらない構成が2つ以上のサービスで見つかったら、`taxonomy/patterns.yaml` に新しいパターンを足して構いません(1つだけなら足さない)。
- `genres`: サービス自体の分類です。ゲームはまず `game`、分かれば下位ジャンル(`shooter` など)を足します。ゲームの基盤やプラットフォーム(NPLN・PSN など)は `game-platform`。
- 確認: `python3 site/search_index.py --write-docs` で、辞書にない id がないかを検査し、[patterns.md](patterns.md)(パターンごとの例の一覧)を作り直します。patterns.md は手で編集しません。`python3 site/search_index.py` は検索用の JSON(`dist/search-index.json`)も書き出します。

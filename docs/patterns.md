# 定番パターン一覧

収録済みの構成から、複数のサービスに共通する型を抜き出したものです。各スナップショットのフロントマター `patterns` に id を付けておくと、
将来のサイトでパターンから構成を探せます。定義は [taxonomy/patterns.yaml](../taxonomy/patterns.yaml)、付け方は [CONTRIBUTING](CONTRIBUTING.md) の「8. 検索用のタグ」。

> このファイルは `python3 site/search_index.py --write-docs` で生成します。直接編集せず、taxonomy/patterns.yaml とスナップショットを直してください。

| パターン | 概要 | 例の数 |
|---|---|---|
| [専用ゲームサーバー型](#dedicated-game-server) | 試合や部屋ごとにサーバー側でゲームを動かし、プレイヤーはそこにつなぐ。 | 28 |
| [マッチメイキング+セッション割り当て型](#matchmaking-session) | マッチメイカーがプレイヤーを組み合わせ、空いているゲームサーバー(またはP2Pの部屋)へ振り分ける。 | 13 |
| [P2P+中継サーバー型](#p2p-relay) | プレイヤー同士を直接(P2P)つなぎ、つながらないときだけ中継サーバーを通す。 | 2 |
| [サーバーレス・PaaS の API 型](#managed-api-backend) | 常駐サーバーを自分で管理せず、API Gateway+Lambda や App Engine などのマネージドサービスで API を作る。 | 14 |
| [CDN+静的配信型](#cdn-static-delivery) | 画像・動画・ゲームのアセットなどの静的ファイルをストレージに置き、CDN でユーザーの近くから配る。 | 10 |
| [DB の水平シャーディング型](#db-horizontal-sharding) | ユーザーやチームなどの ID で行を分け、同じ形のテーブルを持つ複数のDBに振り分ける。 | 13 |
| [DB の機能別分割(垂直分割)型](#db-vertical-partitioning) | 関係の強いテーブル群ごとに別のDB(クラスタ)へ移し、1台への集中を減らす。 | 4 |
| [分散SQL(NewSQL)一本化型](#distributed-sql) | Spanner などの分散SQL DB を使い、アプリ側でシャーディングせずに書き込みを伸ばす。 | 8 |
| [NoSQL で水平に伸ばす型](#nosql-scale-out) | Cassandra や ScyllaDB などの NoSQL にデータを分散させ、ノードを足して容量を増やす。 | 7 |
| [書き込み1台+読み取りレプリカ型](#primary-read-replicas) | 書き込みはプライマリ1台に集め、読み取りは複製(リードレプリカ)に分散する。 | 8 |
| [DB の自動フェイルオーバー型](#db-failover) | DB の障害を検知して、待機系に自動で切り替える。 | 3 |
| [キュー・イベント駆動の非同期処理型](#async-messaging) | 重い処理や他サービスへの通知をキューに積み、ワーカーや購読側のサービスが後で処理する。 | 11 |
| [ログ・イベントの分析パイプライン型](#analytics-pipeline) | アプリやゲームのログ・イベントをストリームで集め、データウェアハウスで分析する。 | 20 |
| [コンテナ基盤集約型](#container-platform) | サービスをコンテナにし、Kubernetes などのオーケストレーターの上にまとめて動かす。 | 34 |
| [マイクロサービス型](#microservices) | 機能ごとに小さなサービスに分け、API や RPC でつなぐ。 | 14 |
| [モノリス型](#monolith) | 1つの大きなアプリケーションが、ほぼすべての機能を受け持つ。 | 7 |
| [セル(Pod)分割型](#cell-architecture) | サーバー群を独立した小さな単位(セル・Pod)に分け、障害の影響をその単位に閉じ込める。 | 5 |
| [複数リージョン(複数拠点)で提供する型](#multi-region) | 同じ構成を複数のリージョンやデータセンターに置き、ユーザーの近くから提供したり負荷を分けたりする。 | 13 |
| [待機系データセンター(DR)型](#active-standby-dr) | 本番とは別の拠点に待機系を置き、災害や大障害のときに切り替える。 | 3 |
| [少数の高性能サーバー(スケールアップ)型](#scale-up) | 台数を増やすより、1台のサーバーを大きく速くして処理を受け止める。 | 7 |
| [常時接続のリアルタイム配信型](#realtime-push) | クライアントと WebSocket などでつなぎっぱなしにし、サーバーから変化をすぐに送る。 | 13 |
| [状態をメモリに持つサービス型](#stateful-service) | ドキュメントやチャンネルなどの単位を特定のサーバー(プロセス・アクター)に専属させ、状態をメモリに持って処理する。 | 5 |
| [メタデータとファイル本体の分離型](#metadata-blob-split) | ファイルの中身はオブジェクトストレージなどに、名前・場所などのメタデータはDBに分けて持つ。 | 4 |
| [入口のゲートウェイ・振り分け層型](#gateway-layer) | クライアントと後段のサービスの間に層を置き、認証・レート制限・振り分けをまとめて行う。 | 9 |

<a id="dedicated-game-server"></a>
## 専用ゲームサーバー型(`dedicated-game-server`)

試合や部屋ごとにサーバー側でゲームを動かし、プレイヤーはそこにつなぐ。

ゲームの進行(位置・当たり判定・勝敗など)をサーバーで計算する作り。チート対策や公平さに強い反面、試合の数だけサーバーが要るので、需要に合わせて台数を増減する仕組み(Amazon GameLift・PlayFab Multiplayer Servers・Agones や自前の管理層)と組み合わせることが多い。

**見分け方**: GameLift / PlayFab Multiplayer Servers / Agones、「ゲームサーバー」「1試合1プロセス」「権威サーバー」

**収録済みの例**:

- [Apex Legends 2025](../services/apex-legends/snapshots/2025.md): ゲームサーバーを Amazon GameLift Servers へ
- [Chaos Agents 2025](../services/chaos-agents/snapshots/2025.md): ゲームの計算をすべてサーバーで行い、Azure へ移行
- [Crossfar 2023](../services/crossfar/snapshots/2023.md): EC2 から GameLift のゲームサーバーと Lambda の API へ
- [Crucible 2020](../services/crucible/snapshots/2020.md): サーバーレスのバックエンドと GameLift のゲームサーバー
- [Dead by Daylight 2019](../services/dead-by-daylight/snapshots/2019.md): Amazon GameLift の専用サーバーと、自前のバックエンド・データ基盤へ
- [Dead by Daylight 2020](../services/dead-by-daylight/snapshots/2020.md): クロスプレイ。GameLift を中立の中継にし、DynamoDB で友達と進み具合をまとめる
- [Evil Dead: The Game 2022](../services/evil-dead-the-game/snapshots/2022.md): 地域ごとの AKS のゲームサーバーと、バックエンドの AKS
- [Fortnite 2018](../services/fortnite/snapshots/2018.md): 同時接続340万人のときのバックエンド
- [Forza Horizon 5 2021](../services/forza-horizon-5/snapshots/2021.md): 17のマイクロサービスを Windows コンテナにして AKS へ
- [Ghostbusters: Rise of the Ghost Lord 2024](../services/ghostbusters-rise-of-the-ghost-lord/snapshots/2024.md): GameLift と Lambda のバックエンドを Fargate のヘッドレスクライアントで負荷試験
- [Guild Wars 2 2017](../services/guild-wars-2/snapshots/2017.md): 自社データセンターと AWS のハイブリッド(マップから先に移す)
- [Guild Wars 2 2020](../services/guild-wars-2/snapshots/2020.md): すべてのサービスを AWS へ(止めずに移行)
- [Hot Wheels Unleashed 2023](../services/hot-wheels-unleashed/snapshots/2023.md): Amazon GameLift のゲームサーバーと FlexMatch のマッチメイキング
- [Marauders 2022](../services/marauders/snapshots/2022.md): GameLift の専用サーバーと、AppSync・DynamoDB で装備を持ち越す
- [Minecraft Realms 2014](../services/minecraft-realms/snapshots/2014.md): AWS 上のフロントエンド・マネージャー・コントローラー
- [Minecraft Realms 2020](../services/minecraft-realms/snapshots/2020.md): ゲームサーバーを PlayFab へ、データとサービスを Azure へ
- [New World 2021](../services/new-world/snapshots/2021.md): 格子に分けた世界を EC2 のハブでシミュレーション
- [Palia 2023](../services/palia/snapshots/2023.md): 3リージョンの EKS でゲームサーバーとマイクロサービス、Karpenter でノードを選ぶ
- [Predecessor 2024](../services/predecessor/snapshots/2024.md): Pragma のバックエンドと Amazon GameLift の4リージョン
- [Roblox 2025](../services/roblox/snapshots/2025.md): エッジ24か所のゲームサーバーとコア2か所、週末はクラウドで仮想のエッジ
- [RuneScape / Old School RuneScape 2025](../services/runescape/snapshots/2025.md): 商用データセンターの仮想マシンのワールドと、AWS の世界共通のサービス
- [Shadowverse: Worlds Beyond 2025](../services/shadowverse-worlds-beyond/snapshots/2025.md): パークとバトルを MagicOnion のリアルタイムサーバーで、永続データは TiDB Cloud に
- [Sky: Children of the Light 2023](../services/sky-children-of-the-light/snapshots/2023.md): 8人ずつの部屋を共有させて、1台のサーバーに1万人のコンサート
- [Super Mega Baseball 3 2020](../services/super-mega-baseball-3/snapshots/2020.md): GameLift の専用サーバーとマッチング、DynamoDB のランキング、Kinesis からの分析
- [Super Mega Baseball 4 2023](../services/super-mega-baseball-4/snapshots/2023.md): 6つのプラットフォームを1つのプロトコルでつなぐ GameLift と FlexMatch
- [The Texas Chain Saw Massacre 2023](../services/texas-chain-saw-massacre/snapshots/2023.md): PlayFab の専用サーバーとゲームのサービスで作った非対称マルチプレイ
- [Tribes of Midgard 2023](../services/tribes-of-midgard/snapshots/2023.md): API Gateway・Lambda と GameLift の専用サーバー(オンデマンドとスポット)
- [VALORANT 2020](../services/valorant/snapshots/2020.md): 1台のホストに108試合を目標に128ティックの試合を詰め込む

<a id="matchmaking-session"></a>
## マッチメイキング+セッション割り当て型(`matchmaking-session`)

マッチメイカーがプレイヤーを組み合わせ、空いているゲームサーバー(またはP2Pの部屋)へ振り分ける。

ロビーでプレイヤーを待たせ、腕前・地域・人数などの条件で組を作り、組ができたらゲームサーバーを確保して接続先を返す流れ。マッチメイキングは FlexMatch・PlayFab・Pragma などのサービスに任せる例と、自社で作る例がある。

**見分け方**: FlexMatch / PlayFab / Pragma、「マッチメイカー」「パーティー」「セッション管理」

**収録済みの例**:

- [Crucible 2020](../services/crucible/snapshots/2020.md): サーバーレスのバックエンドと GameLift のゲームサーバー
- [Fortnite 2018](../services/fortnite/snapshots/2018.md): 同時接続340万人のときのバックエンド
- [Ghostbusters: Rise of the Ghost Lord 2024](../services/ghostbusters-rise-of-the-ghost-lord/snapshots/2024.md): GameLift と Lambda のバックエンドを Fargate のヘッドレスクライアントで負荷試験
- [Hot Wheels Unleashed 2023](../services/hot-wheels-unleashed/snapshots/2023.md): Amazon GameLift のゲームサーバーと FlexMatch のマッチメイキング
- [モンスターハンターワイルズ 2025](../services/monster-hunter-wilds/snapshots/2025.md): Azure PlayFab で4人のパーティーを作り、P2P でつなぐ
- [NPLN(任天堂 Nintendo Switch 向け汎用ゲームサーバー) 2021](../services/nintendo-npln/snapshots/2021.md): マイクロサービスとマルチテナントの汎用ゲームサーバー
- [Predecessor 2024](../services/predecessor/snapshots/2024.md): Pragma のバックエンドと Amazon GameLift の4リージョン
- [Sky: Children of the Light 2023](../services/sky-children-of-the-light/snapshots/2023.md): 8人ずつの部屋を共有させて、1台のサーバーに1万人のコンサート
- [ストリートファイター6 2025](../services/street-fighter-6/snapshots/2025.md): プレイヤーをつなぐ Azure PlayFab、P2P とリレー
- [Super Mega Baseball 3 2020](../services/super-mega-baseball-3/snapshots/2020.md): GameLift の専用サーバーとマッチング、DynamoDB のランキング、Kinesis からの分析
- [Super Mega Baseball 4 2023](../services/super-mega-baseball-4/snapshots/2023.md): 6つのプラットフォームを1つのプロトコルでつなぐ GameLift と FlexMatch
- [鉄拳8 2024](../services/tekken-8/snapshots/2024.md): GKE と Spanner を自動でスケールさせ、マッチングは Diarkis
- [The Texas Chain Saw Massacre 2023](../services/texas-chain-saw-massacre/snapshots/2023.md): PlayFab の専用サーバーとゲームのサービスで作った非対称マルチプレイ

<a id="p2p-relay"></a>
## P2P+中継サーバー型(`p2p-relay`)

プレイヤー同士を直接(P2P)つなぎ、つながらないときだけ中継サーバーを通す。

サーバーの費用と遅延を抑えるため、対戦の通信はまずプレイヤーの端末同士で直接やりとりする。家庭のルーターなどで直接つながらない場合に備えて、STUN/TURN(coturn など)の中継や再試行を用意する。

**見分け方**: 「P2P」、coturn・TURN、接続成功率の話

**収録済みの例**:

- [ドラゴンボール レジェンズ 2018](../services/dragon-ball-legends/snapshots/2018.md): Spanner と P2P/中継の対戦、リアルタイム分析
- [モンスターハンターワイルズ 2025](../services/monster-hunter-wilds/snapshots/2025.md): Azure PlayFab で4人のパーティーを作り、P2P でつなぐ

<a id="managed-api-backend"></a>
## サーバーレス・PaaS の API 型(`managed-api-backend`)

常駐サーバーを自分で管理せず、API Gateway+Lambda や App Engine などのマネージドサービスで API を作る。

アクセスに応じて自動で増減し、使った分だけ払う。少人数のチームや、発売直後に急に負荷が増えるゲームで使われやすい。データは DynamoDB や Cloud Datastore などのマネージドDBに置くことが多い。

**見分け方**: API Gateway・Lambda・Elastic Beanstalk・App Engine、「サーバーレス」

**収録済みの例**:

- [CrazyGames 2024](../services/crazygames/snapshots/2024.md): AppSync でフレンドの状態をほぼリアルタイムに、長く残すデータは Aurora、すぐ変わるデータは Redis
- [Crossfar 2023](../services/crossfar/snapshots/2023.md): EC2 から GameLift のゲームサーバーと Lambda の API へ
- [Crucible 2020](../services/crucible/snapshots/2020.md): サーバーレスのバックエンドと GameLift のゲームサーバー
- [Domino Adventures 2024](../services/domino-adventures/snapshots/2024.md): Game Backend Framework を CDK でデプロイしたサーバーレスのバックエンド
- [Ghostbusters: Rise of the Ghost Lord 2024](../services/ghostbusters-rise-of-the-ghost-lord/snapshots/2024.md): GameLift と Lambda のバックエンドを Fargate のヘッドレスクライアントで負荷試験
- [Hypermonk Games の分析基盤 Orange 2025](../services/hypermonk-games/snapshots/2025.md): Kinesis で受けて DynamoDB と S3、Athena で調べる分析基盤 Orange
- [LoL Esports の放送用統計 2024](../services/lol-esports-stats/snapshots/2024.md): 試合の終わりに Lambda が動き、Databricks のモデルでランキングを計算して RDS に保存する
- [Marauders 2022](../services/marauders/snapshots/2022.md): GameLift の専用サーバーと、AppSync・DynamoDB で装備を持ち越す
- [Monster Train 2 2025](../services/monster-train-2/snapshots/2025.md): 少人数のスタジオが AWS のマネージドサービスを組み合わせたバックエンド
- [New World 2021](../services/new-world/snapshots/2021.md): 格子に分けた世界を EC2 のハブでシミュレーション
- [ストリートファイター6 2025](../services/street-fighter-6/snapshots/2025.md): プレイヤーをつなぐ Azure PlayFab、P2P とリレー
- [スーパーマリオ ラン 2016](../services/super-mario-run/snapshots/2016.md): Google App Engine で一から作り直したバックエンド
- [The Texas Chain Saw Massacre 2023](../services/texas-chain-saw-massacre/snapshots/2023.md): PlayFab の専用サーバーとゲームのサービスで作った非対称マルチプレイ
- [Tribes of Midgard 2023](../services/tribes-of-midgard/snapshots/2023.md): API Gateway・Lambda と GameLift の専用サーバー(オンデマンドとスポット)

<a id="cdn-static-delivery"></a>
## CDN+静的配信型(`cdn-static-delivery`)

画像・動画・ゲームのアセットなどの静的ファイルをストレージに置き、CDN でユーザーの近くから配る。

変わらないファイルは、オブジェクトストレージ(S3・Cloud Storage)を元にして CDN のキャッシュから配ると、アプリのサーバーを通さずに速く安く配れる。動画のように量が多い場合は自社の CDN を持つ例もある(Netflix の Open Connect)。

**見分け方**: CloudFront・Cloud CDN・Akamai・Open Connect と、配るものの説明(写真・アセット・動画)

**収録済みの例**:

- [24/7 Games 2025](../services/247-games/snapshots/2025.md): S3 に置いたゲームを Route 53 と CloudFront で配る
- [Evil Dead: The Game 2022](../services/evil-dead-the-game/snapshots/2022.md): 地域ごとの AKS のゲームサーバーと、バックエンドの AKS
- [Fate/Grand Order 2019](../services/fate-grand-order/snapshots/2019.md): AWS 上の C# のゲームサーバー約70台と、分割した Aurora・RDS for MySQL
- [グランブルーファンタジー 2017](../services/granblue-fantasy/snapshots/2017.md): オンプレミスのゲーム本体と、S3 に集めるログ基盤
- [ヘブンバーンズレッド 2022](../services/heaven-burns-red/snapshots/2022.md): GKE と Cloud Spanner で無停止でスケールする、東京リージョンだけの構成
- [Instagram 2011](../services/instagram/snapshots/2011.md): AWS 上の Django とシャーディングした PostgreSQL
- [魔法少女まどか☆マギカ Magia Exedra 2025](../services/magia-exedra/snapshots/2025.md): GKE のゲーム API と Cloud Spanner、Fluentd で BigQuery へ送るゲームログ
- [Netflix 2016](../services/netflix/snapshots/2016.md): AWS 複数リージョン上のマイクロサービスと Open Connect CDN
- [Pokémon GO 2021](../services/pokemon-go/snapshots/2021.md): DB を Spanner に、ログと分析のパイプライン
- [うたわれるもの ロストフラグ 2020](../services/utawarerumono-lost-flag/snapshots/2020.md): GKE のゲームサーバーと管理サーバー、Cloud CDN のアセット配信

<a id="db-horizontal-sharding"></a>
## DB の水平シャーディング型(`db-horizontal-sharding`)

ユーザーやチームなどの ID で行を分け、同じ形のテーブルを持つ複数のDBに振り分ける。

1台のDBに収まらなくなったときの定番。アプリやプロキシ(Vitess・自社製の DBProxy など)が、キーからどのシャードに行くかを決める。シャードをまたぐ検索や、偏り(ホットシャード)への対応が課題になる。

**見分け方**: 「シャーディング」「シャード」、Vitess・DBProxy・ID ベースの分割

**収録済みの例**:

- [Dropbox 2022](../services/dropbox/snapshots/2022.md): メタデータ層に KV ストア Panda を追加
- [Fate/Grand Order 2019](../services/fate-grand-order/snapshots/2019.md): AWS 上の C# のゲームサーバー約70台と、分割した Aurora・RDS for MySQL
- [Figma 2023](../services/figma/snapshots/2023.md): DBProxy による水平シャーディング
- [Fortnite 2018](../services/fortnite/snapshots/2018.md): 同時接続340万人のときのバックエンド
- [グランブルーファンタジー 2017](../services/granblue-fantasy/snapshots/2017.md): オンプレミスのゲーム本体と、S3 に集めるログ基盤
- [Instagram 2011](../services/instagram/snapshots/2011.md): AWS 上の Django とシャーディングした PostgreSQL
- [モンスターストライク 2026](../services/monster-strike/snapshots/2026.md): オンプレミスの Ruby モノリスと、進行中の AWS 移行
- [Pinterest 2012](../services/pinterest/snapshots/2012.md): MySQL の ID シャーディングに単純化
- [Shopify 2015](../services/shopify/snapshots/2015.md): シャーディングした DB とバックアップデータセンター
- [Shopify 2016](../services/shopify/snapshots/2016.md): ショップ群ごとに隔離した Pod と Sorting Hat
- [Slack 2016](../services/slack/snapshots/2016.md): PHP モノリスとチーム単位でシャーディングした MySQL
- [Slack 2020](../services/slack/snapshots/2020.md): MySQL をほぼすべて Vitess 経由に
- [Uber 2016](../services/uber/snapshots/2016.md): 500超のマイクロサービスと MySQL 上の Schemaless

<a id="db-vertical-partitioning"></a>
## DB の機能別分割(垂直分割)型(`db-vertical-partitioning`)

関係の強いテーブル群ごとに別のDB(クラスタ)へ移し、1台への集中を減らす。

水平シャーディングより手前の段階でよく行う。テーブル群をまたぐ JOIN やトランザクションを先になくしておく必要がある。

**見分け方**: 「垂直分割」「スキーマドメイン」「テーブル群ごと」

**収録済みの例**:

- [Fate/Grand Order 2019](../services/fate-grand-order/snapshots/2019.md): AWS 上の C# のゲームサーバー約70台と、分割した Aurora・RDS for MySQL
- [Figma 2022](../services/figma/snapshots/2022.md): テーブル群ごとの垂直分割
- [GitHub 2021](../services/github/snapshots/2021.md): mysql1 をスキーマドメインごとに分割
- [モンスターストライク 2026](../services/monster-strike/snapshots/2026.md): オンプレミスの Ruby モノリスと、進行中の AWS 移行

<a id="distributed-sql"></a>
## 分散SQL(NewSQL)一本化型(`distributed-sql`)

Spanner などの分散SQL DB を使い、アプリ側でシャーディングせずに書き込みを伸ばす。

SQL とトランザクションを保ったまま、ノードを足すだけで容量を増やせる。MySQL のシャーディングの運用をやめるために選ばれることが多く、国内外のスマホゲームでよく見られる。

**見分け方**: Cloud Spanner、「シャーディングをやめた」「無停止でスケール」

**収録済みの例**:

- [Character.AI 2024](../services/character-ai/snapshots/2024.md): Django の一枚岩と Go のチャット、AlloyDB・Spanner・Redis Cluster
- [DeNA のゲームサーバー基盤(Takasho) 2022](../services/dena-takasho/snapshots/2022.md): Takasho の Go・gRPC の API を GKE で、データは Cloud Spanner
- [ドラゴンボール レジェンズ 2018](../services/dragon-ball-legends/snapshots/2018.md): Spanner と P2P/中継の対戦、リアルタイム分析
- [ヘブンバーンズレッド 2022](../services/heaven-burns-red/snapshots/2022.md): GKE と Cloud Spanner で無停止でスケールする、東京リージョンだけの構成
- [初音ミク -TAP WONDER- 2020](../services/miku-tap-wonder/snapshots/2020.md): GKE のゲームサーバーと Cloud Spanner、全世界で同じビルド
- [NPLN(任天堂 Nintendo Switch 向け汎用ゲームサーバー) 2021](../services/nintendo-npln/snapshots/2021.md): マイクロサービスとマルチテナントの汎用ゲームサーバー
- [Pokémon GO 2021](../services/pokemon-go/snapshots/2021.md): DB を Spanner に、ログと分析のパイプライン
- [ストリートファイター6 2023](../services/street-fighter-6/snapshots/2023.md): 4リージョンの GKE をメッシュでつなぎ、DB は Spanner 1か所

<a id="nosql-scale-out"></a>
## NoSQL で水平に伸ばす型(`nosql-scale-out`)

Cassandra や ScyllaDB などの NoSQL にデータを分散させ、ノードを足して容量を増やす。

書き込みの多いデータ(メッセージ・フィードなど)を、パーティションキーで多数のノードに分ける。結合やトランザクションが弱い代わりに、台数を増やせば伸びる。データの持ち方(非正規化・キー設計)が重要になる。

**見分け方**: Cassandra・ScyllaDB・「非正規化」「パーティションキー」

**収録済みの例**:

- [Discord 2017](../services/discord/snapshots/2017.md): Cassandra へ移行し、チャンネル×期間でパーティション分割
- [Discord 2023](../services/discord/snapshots/2023.md): ScyllaDB と Rust 製データサービスで兆単位のメッセージを保存
- [Instagram 2015](../services/instagram/snapshots/2015.md): 1か所から3か所のデータセンターへ
- [Instagram 2016](../services/instagram/snapshots/2016.md): Django+PostgreSQL / Cassandra のマルチリージョン構成
- [MONOPOLY GO! 2023](../services/monopoly-go/snapshots/2023.md): プレイヤーの状態を DynamoDB に置き、同じ1秒への書き込み集中に備える
- [Netflix 2016](../services/netflix/snapshots/2016.md): AWS 複数リージョン上のマイクロサービスと Open Connect CDN
- [Palia 2023](../services/palia/snapshots/2023.md): 3リージョンの EKS でゲームサーバーとマイクロサービス、Karpenter でノードを選ぶ

<a id="primary-read-replicas"></a>
## 書き込み1台+読み取りレプリカ型(`primary-read-replicas`)

書き込みはプライマリ1台に集め、読み取りは複製(リードレプリカ)に分散する。

読み取りが多いサービスで、シャーディングせずに伸ばす最初の手。レプリカの遅れ(古いデータが読める)や、書き込みは1台のままという限界がある。接続数を抑えるため PgBouncer などの接続プールを前に置くことが多い。

**見分け方**: 「リードレプリカ」「read pool」「primary」、PgBouncer

**収録済みの例**:

- [Character.AI 2024](../services/character-ai/snapshots/2024.md): Django の一枚岩と Go のチャット、AlloyDB・Spanner・Redis Cluster
- [ChatGPT 2026](../services/chatgpt/snapshots/2026.md): primary 1台と読み取りレプリカ約50台の PostgreSQL
- [ドラゴンクエストタクト 2021](../services/dragon-quest-tact/snapshots/2021.md): リクエストは GKE、MySQL と Redis は Compute Engine
- [Fate/Grand Order 2019](../services/fate-grand-order/snapshots/2019.md): AWS 上の C# のゲームサーバー約70台と、分割した Aurora・RDS for MySQL
- [Figma 2020](../services/figma/snapshots/2020.md): 1台の大きな RDS Postgres が限界に
- [Instagram 2015](../services/instagram/snapshots/2015.md): 1か所から3か所のデータセンターへ
- [モンスターストライク 2026](../services/monster-strike/snapshots/2026.md): オンプレミスの Ruby モノリスと、進行中の AWS 移行
- [Pinterest 2011](../services/pinterest/snapshots/2011.md): AWS へ移り、NoSQL を含む多数の技術を併用

<a id="db-failover"></a>
## DB の自動フェイルオーバー型(`db-failover`)

DB の障害を検知して、待機系に自動で切り替える。

マネージドDB の Multi-AZ や、orchestrator などのツールで、プライマリが落ちたときに待機系を昇格させ、アプリの接続先も切り替える。

**見分け方**: Multi-AZ・orchestrator・「フェイルオーバー」

**収録済みの例**:

- [Airbnb 2010](../services/airbnb/snapshots/2010.md): EC2 上の1台の MySQL を Amazon RDS へ
- [GitHub 2018](../services/github/snapshots/2018.md): MySQL の高可用化(orchestrator+Consul+GLB)
- [グランブルーファンタジー 2017](../services/granblue-fantasy/snapshots/2017.md): オンプレミスのゲーム本体と、S3 に集めるログ基盤

<a id="async-messaging"></a>
## キュー・イベント駆動の非同期処理型(`async-messaging`)

重い処理や他サービスへの通知をキューに積み、ワーカーや購読側のサービスが後で処理する。

リクエストの応答を速くし、処理の急増をキューで吸収する。ジョブキュー(Gearman・Celery・Redis)型と、イベントを複数のサービスが購読するイベント駆動(SNS/SQS・Kafka)型がある。

**見分け方**: SQS・SNS・Kafka・RabbitMQ・Celery・Gearman、「タスクキュー」「イベント駆動」

**収録済みの例**:

- [EA app のパッチ配信(Known Version Patching) 2024](../services/ea-app-patching/snapshots/2024.md): MSK の通知で EKS のジョブを並列に動かし、EFS にビルドを置いて差分パッチを作る
- [グランブルーファンタジー 2017](../services/granblue-fantasy/snapshots/2017.md): オンプレミスのゲーム本体と、S3 に集めるログ基盤
- [SMITE・Rogue Company(Hi-Rez Studios) 2023](../services/hi-rez-studios/snapshots/2023.md): AKS と Azure SQL の Gen-2、HashiCorp のツールと Functions の ETL
- [Instagram 2011](../services/instagram/snapshots/2011.md): AWS 上の Django とシャーディングした PostgreSQL
- [Instagram 2016](../services/instagram/snapshots/2016.md): Django+PostgreSQL / Cassandra のマルチリージョン構成
- [WordSurge・KnockOut(Live Tech Games) 2022](../services/live-tech-games/snapshots/2022.md): AKS と Orleans、SignalR Service のライブ大会の基盤
- [Pinterest 2011](../services/pinterest/snapshots/2011.md): AWS へ移り、NoSQL を含む多数の技術を併用
- [Pinterest 2012](../services/pinterest/snapshots/2012.md): MySQL の ID シャーディングに単純化
- [PlayStation Network 2021](../services/playstation-network/snapshots/2021.md): PS5 のアクティビティ機能をイベント駆動の約40サービスで
- [Shadowverse 2017](../services/shadowverse/snapshots/2017.md): 対戦は Nginx と Lua でルームごとに振り分け、ログは自作エージェントで S3 へ
- [Slack 2017](../services/slack/snapshots/2017.md): エッジキャッシュ Flannel と Kafka を前段に置いたジョブキュー

<a id="analytics-pipeline"></a>
## ログ・イベントの分析パイプライン型(`analytics-pipeline`)

アプリやゲームのログ・イベントをストリームで集め、データウェアハウスで分析する。

本番のDBとは別の流れで、Pub/Sub・Kinesis などで集め、Dataflow・Firehose などで加工し、BigQuery・Redshift・Athena などで集計する。運営の判断やダッシュボードに使う。

**見分け方**: Pub/Sub→Dataflow→BigQuery、Kinesis→Firehose→S3/Redshift

**収録済みの例**:

- [Ankama のゲーム分析基盤(DOFUS ほか) 2021](../services/ankama-analytics/snapshots/2021.md): Vertica から Amazon Redshift へ。新しいデータは Redshift、古いデータは S3
- [Azur Games のゲーム分析基盤 2023](../services/azur-games-analytics/snapshots/2023.md): 物理サーバー20台超の ClickHouse と、Airflow の ETL
- [Azur Games のゲーム分析基盤 2024](../services/azur-games-analytics/snapshots/2024.md): ClickHouse Cloud on AWS へ約120TB を止めずに移す
- [Call of Duty League 2021](../services/call-of-duty-league/snapshots/2021.md): 試合の統計を BigQuery で集計し、実況者のダッシュボードへ(ActivStat)
- [Dead by Daylight 2019](../services/dead-by-daylight/snapshots/2019.md): Amazon GameLift の専用サーバーと、自前のバックエンド・データ基盤へ
- [ドラゴンボール レジェンズ 2018](../services/dragon-ball-legends/snapshots/2018.md): Spanner と P2P/中継の対戦、リアルタイム分析
- [ドラゴンクエストタクト 2021](../services/dragon-quest-tact/snapshots/2021.md): リクエストは GKE、MySQL と Redis は Compute Engine
- [グランブルーファンタジー 2017](../services/granblue-fantasy/snapshots/2017.md): オンプレミスのゲーム本体と、S3 に集めるログ基盤
- [SMITE・Rogue Company(Hi-Rez Studios) 2023](../services/hi-rez-studios/snapshots/2023.md): AKS と Azure SQL の Gen-2、HashiCorp のツールと Functions の ETL
- [Hypermonk Games の分析基盤 Orange 2025](../services/hypermonk-games/snapshots/2025.md): Kinesis で受けて DynamoDB と S3、Athena で調べる分析基盤 Orange
- [Idle Candy(Lazy Koala) 2021](../services/idle-candy/snapshots/2021.md): Game Analytics Pipeline のデータレイクと推薦エンジンの個別のオファー
- [IDOLY PRIDE 2022](../services/idoly-pride/snapshots/2022.md): GKE の Go・gRPC API と Spanner、Pub/Sub と Dataflow で BigQuery へ
- [魔法少女まどか☆マギカ Magia Exedra 2025](../services/magia-exedra/snapshots/2025.md): GKE のゲーム API と Cloud Spanner、Fluentd で BigQuery へ送るゲームログ
- [初音ミク -TAP WONDER- 2020](../services/miku-tap-wonder/snapshots/2020.md): GKE のゲームサーバーと Cloud Spanner、全世界で同じビルド
- [Monster Train 2 2025](../services/monster-train-2/snapshots/2025.md): 少人数のスタジオが AWS のマネージドサービスを組み合わせたバックエンド
- [New World 2021](../services/new-world/snapshots/2021.md): 格子に分けた世界を EC2 のハブでシミュレーション
- [Pokémon GO 2021](../services/pokemon-go/snapshots/2021.md): DB を Spanner に、ログと分析のパイプライン
- [Shadowverse 2017](../services/shadowverse/snapshots/2017.md): 対戦は Nginx と Lua でルームごとに振り分け、ログは自作エージェントで S3 へ
- [スーパーマリオ ラン 2016](../services/super-mario-run/snapshots/2016.md): Google App Engine で一から作り直したバックエンド
- [Super Mega Baseball 3 2020](../services/super-mega-baseball-3/snapshots/2020.md): GameLift の専用サーバーとマッチング、DynamoDB のランキング、Kinesis からの分析

<a id="container-platform"></a>
## コンテナ基盤集約型(`container-platform`)

サービスをコンテナにし、Kubernetes などのオーケストレーターの上にまとめて動かす。

台数の増減、配置、デプロイを共通の基盤に任せる。マネージド(GKE・AKS・ECS)を使う例と、自社データセンターで自前の基盤を作る例がある。

**見分け方**: Kubernetes・GKE・AKS・ECS・Docker・Mesos

**収録済みの例**:

- [AFTERLOST - 消滅都市 2019](../services/afterlost/snapshots/2019.md): GKE と東京リージョンだけで全世界をまかなう
- [Airbnb 2022](../services/airbnb/snapshots/2022.md): ほぼすべてのオンラインサービスを Kubernetes へ
- [Dawn of Titans 2021](../services/dawn-of-titans/snapshots/2021.md): EC2 のコンテナから Amazon EKS へ、本番の通信を8週間で移す
- [DeNA のゲームサーバー基盤(Takasho) 2022](../services/dena-takasho/snapshots/2022.md): Takasho の Go・gRPC の API を GKE で、データは Cloud Spanner
- [ドラゴンクエストタクト 2021](../services/dragon-quest-tact/snapshots/2021.md): リクエストは GKE、MySQL と Redis は Compute Engine
- [Dream11 2023](../services/dream11/snapshots/2023.md): Kong から EKS の認証サービスへ。テナントの設定は Aurora、トークンは RDS と ElastiCache
- [EA app のパッチ配信(Known Version Patching) 2024](../services/ea-app-patching/snapshots/2024.md): MSK の通知で EKS のジョブを並列に動かし、EFS にビルドを置いて差分パッチを作る
- [Evil Dead: The Game 2022](../services/evil-dead-the-game/snapshots/2022.md): 地域ごとの AKS のゲームサーバーと、バックエンドの AKS
- [Fall Guys 2020](../services/fall-guys/snapshots/2020.md): AKS と Cosmos DB で急成長を受け止める
- [Forza Horizon 5 2021](../services/forza-horizon-5/snapshots/2021.md): 17のマイクロサービスを Windows コンテナにして AKS へ
- [GitHub 2017](../services/github/snapshots/2017.md): Rails アプリを Kubernetes へ
- [ヘブンバーンズレッド 2022](../services/heaven-burns-red/snapshots/2022.md): GKE と Cloud Spanner で無停止でスケールする、東京リージョンだけの構成
- [SMITE・Rogue Company(Hi-Rez Studios) 2023](../services/hi-rez-studios/snapshots/2023.md): AKS と Azure SQL の Gen-2、HashiCorp のツールと Functions の ETL
- [IDOLY PRIDE 2022](../services/idoly-pride/snapshots/2022.md): GKE の Go・gRPC API と Spanner、Pub/Sub と Dataflow で BigQuery へ
- [Instagram 2014](../services/instagram/snapshots/2014.md): AWS から Facebook のデータセンターへ移設
- [League of Legends 2016](../services/league-of-legends/snapshots/2016.md): Docker と SDN の社内コンテナ基盤 rCluster
- [WordSurge・KnockOut(Live Tech Games) 2022](../services/live-tech-games/snapshots/2022.md): AKS と Orleans、SignalR Service のライブ大会の基盤
- [魔法少女まどか☆マギカ Magia Exedra 2025](../services/magia-exedra/snapshots/2025.md): GKE のゲーム API と Cloud Spanner、Fluentd で BigQuery へ送るゲームログ
- [初音ミク -TAP WONDER- 2020](../services/miku-tap-wonder/snapshots/2020.md): GKE のゲームサーバーと Cloud Spanner、全世界で同じビルド
- [モンスターハンターワイルズ 2025-07](../services/monster-hunter-wilds/snapshots/2025-07.md): AWS のバックエンド(EKS・Fargate・DynamoDB・TiDB、4地域のロビー)
- [NPLN(任天堂 Nintendo Switch 向け汎用ゲームサーバー) 2021](../services/nintendo-npln/snapshots/2021.md): マイクロサービスとマルチテナントの汎用ゲームサーバー
- [Palia 2023](../services/palia/snapshots/2023.md): 3リージョンの EKS でゲームサーバーとマイクロサービス、Karpenter でノードを選ぶ
- [Pinterest 2019](../services/pinterest/snapshots/2019.md): 独自 CRD を持つ Kubernetes 基盤
- [PlayStation Network 2021](../services/playstation-network/snapshots/2021.md): PS5 のアクティビティ機能をイベント駆動の約40サービスで
- [Pokémon GO 2016](../services/pokemon-go/snapshots/2016.md): 配信直後、想定の50倍を GKE と Cloud Datastore で受ける
- [Pokémon GO 2021](../services/pokemon-go/snapshots/2021.md): DB を Spanner に、ログと分析のパイプライン
- [プロジェクトセカイ カラフルステージ！ feat. 初音ミク 2020](../services/project-sekai/snapshots/2020.md): バーチャルライブのリアルタイム通信を GKE 上の Diarkis へ
- [Roblox 2023](../services/roblox/snapshots/2023.md): 2つのデータセンターと約1,400台ずつのセル
- [Shadowverse: Worlds Beyond 2025](../services/shadowverse-worlds-beyond/snapshots/2025.md): パークとバトルを MagicOnion のリアルタイムサーバーで、永続データは TiDB Cloud に
- [Shopify 2018](../services/shopify/snapshots/2018.md): Google Cloud と Kubernetes へ
- [Stack Overflow 2025](../services/stack-overflow/snapshots/2025.md): 公開サイトを Google Cloud の Kubernetes へ
- [ストリートファイター6 2023](../services/street-fighter-6/snapshots/2023.md): 4リージョンの GKE をメッシュでつなぎ、DB は Spanner 1か所
- [鉄拳8 2024](../services/tekken-8/snapshots/2024.md): GKE と Spanner を自動でスケールさせ、マッチングは Diarkis
- [うたわれるもの ロストフラグ 2020](../services/utawarerumono-lost-flag/snapshots/2020.md): GKE のゲームサーバーと管理サーバー、Cloud CDN のアセット配信

<a id="microservices"></a>
## マイクロサービス型(`microservices`)

機能ごとに小さなサービスに分け、API や RPC でつなぐ。

チームごとに独立して開発・デプロイできる反面、サービス間の通信・監視・障害の切り分けが難しくなる。数が増えるとドメイン単位で束ねる(Uber の DOMA)などの整理が必要になる。

**見分け方**: 「マイクロサービス」「SOA」、Thrift・gRPC・サービスメッシュ

**収録済みの例**:

- [Airbnb 2017](../services/airbnb/snapshots/2017.md): Rails のモノリスから Java サービスへの SOA 化
- [Character.AI 2024](../services/character-ai/snapshots/2024.md): Django の一枚岩と Go のチャット、AlloyDB・Spanner・Redis Cluster
- [Dawn of Titans 2021](../services/dawn-of-titans/snapshots/2021.md): EC2 のコンテナから Amazon EKS へ、本番の通信を8週間で移す
- [Forza Horizon 5 2021](../services/forza-horizon-5/snapshots/2021.md): 17のマイクロサービスを Windows コンテナにして AKS へ
- [WordSurge・KnockOut(Live Tech Games) 2022](../services/live-tech-games/snapshots/2022.md): AKS と Orleans、SignalR Service のライブ大会の基盤
- [Netflix 2016](../services/netflix/snapshots/2016.md): AWS 複数リージョン上のマイクロサービスと Open Connect CDN
- [NPLN(任天堂 Nintendo Switch 向け汎用ゲームサーバー) 2021](../services/nintendo-npln/snapshots/2021.md): マイクロサービスとマルチテナントの汎用ゲームサーバー
- [Palia 2023](../services/palia/snapshots/2023.md): 3リージョンの EKS でゲームサーバーとマイクロサービス、Karpenter でノードを選ぶ
- [PlayStation Network 2021](../services/playstation-network/snapshots/2021.md): PS5 のアクティビティ機能をイベント駆動の約40サービスで
- [Roblox 2024](../services/roblox/snapshots/2024.md): コアのデータセンター2つと多数のエッジ、ベアメタルからコンテナへ
- [Roblox 2025](../services/roblox/snapshots/2025.md): エッジ24か所のゲームサーバーとコア2か所、週末はクラウドで仮想のエッジ
- [ストリートファイター6 2023](../services/street-fighter-6/snapshots/2023.md): 4リージョンの GKE をメッシュでつなぎ、DB は Spanner 1か所
- [Uber 2016](../services/uber/snapshots/2016.md): 500超のマイクロサービスと MySQL 上の Schemaless
- [Uber 2020](../services/uber/snapshots/2020.md): マイクロサービスをドメイン単位で束ねる DOMA

<a id="monolith"></a>
## モノリス型(`monolith`)

1つの大きなアプリケーションが、ほぼすべての機能を受け持つ。

初期の素早い開発に向き、多くのサービスの出発点。大きくなっても分割せずにモジュール化して続ける例(Shopify)もある。

**見分け方**: 「モノリス」「一枚岩」、Rails・Django・PHP の単一アプリ

**収録済みの例**:

- [Character.AI 2024](../services/character-ai/snapshots/2024.md): Django の一枚岩と Go のチャット、AlloyDB・Spanner・Redis Cluster
- [Discord 2023](../services/discord/snapshots/2023.md): ScyllaDB と Rust 製データサービスで兆単位のメッセージを保存
- [モンスターストライク 2026](../services/monster-strike/snapshots/2026.md): オンプレミスの Ruby モノリスと、進行中の AWS 移行
- [Netflix 2008](../services/netflix/snapshots/2008.md): 自社データセンター上のモノリスとリレーショナルDB
- [Shopify 2018](../services/shopify/snapshots/2018.md): Google Cloud と Kubernetes へ
- [Slack 2016](../services/slack/snapshots/2016.md): PHP モノリスとチーム単位でシャーディングした MySQL
- [Uber 2014](../services/uber/snapshots/2014.md): Python のモノリスと1台の Postgres

<a id="cell-architecture"></a>
## セル(Pod)分割型(`cell-architecture`)

サーバー群を独立した小さな単位(セル・Pod)に分け、障害の影響をその単位に閉じ込める。

各セルはアプリとデータを一式持ち、入口の振り分け層がリクエストを担当のセルへ送る。1つのセルが壊れても全体は止まらず、セル単位で増やしたり切り離したりできる。

**見分け方**: 「セル」「Pod」、セルごとの振り分け・AZ 単位で抜く

**収録済みの例**:

- [Roblox 2023](../services/roblox/snapshots/2023.md): 2つのデータセンターと約1,400台ずつのセル
- [Roblox 2024](../services/roblox/snapshots/2024.md): コアのデータセンター2つと多数のエッジ、ベアメタルからコンテナへ
- [Roblox 2025](../services/roblox/snapshots/2025.md): エッジ24か所のゲームサーバーとコア2か所、週末はクラウドで仮想のエッジ
- [Shopify 2016](../services/shopify/snapshots/2016.md): ショップ群ごとに隔離した Pod と Sorting Hat
- [Slack 2023](../services/slack/snapshots/2023.md): Channel Server 群のリアルタイム層と AZ 単位のセル構成

<a id="multi-region"></a>
## 複数リージョン(複数拠点)で提供する型(`multi-region`)

同じ構成を複数のリージョンやデータセンターに置き、ユーザーの近くから提供したり負荷を分けたりする。

遅延を減らし、1つの地域の障害に備えられる。データをリージョン間でどう複製するか(どこに書き込むか)が設計の中心になる。

**見分け方**: 「複数リージョン」「〇つのデータセンター」「サービス地域」

**収録済みの例**:

- [Crucible 2020](../services/crucible/snapshots/2020.md): サーバーレスのバックエンドと GameLift のゲームサーバー
- [原神 2020](../services/genshin-impact/snapshots/2020.md): 5つのサービス地域に同じ構成、地域ごとに1つのサーバー群
- [Instagram 2015](../services/instagram/snapshots/2015.md): 1か所から3か所のデータセンターへ
- [Instagram 2016](../services/instagram/snapshots/2016.md): Django+PostgreSQL / Cassandra のマルチリージョン構成
- [WordSurge・KnockOut(Live Tech Games) 2022](../services/live-tech-games/snapshots/2022.md): AKS と Orleans、SignalR Service のライブ大会の基盤
- [Minecraft Earth 2019](../services/minecraft-earth/snapshots/2019.md): Cosmos DB に行動を追記するイベントソーシングと、地域ごとの複数リージョンの書き込み
- [Minecraft Realms 2014](../services/minecraft-realms/snapshots/2014.md): AWS 上のフロントエンド・マネージャー・コントローラー
- [モンスターハンターワイルズ 2025-07](../services/monster-hunter-wilds/snapshots/2025-07.md): AWS のバックエンド(EKS・Fargate・DynamoDB・TiDB、4地域のロビー)
- [Netflix 2016](../services/netflix/snapshots/2016.md): AWS 複数リージョン上のマイクロサービスと Open Connect CDN
- [Palia 2023](../services/palia/snapshots/2023.md): 3リージョンの EKS でゲームサーバーとマイクロサービス、Karpenter でノードを選ぶ
- [Predecessor 2024](../services/predecessor/snapshots/2024.md): Pragma のバックエンドと Amazon GameLift の4リージョン
- [Shopify 2016](../services/shopify/snapshots/2016.md): ショップ群ごとに隔離した Pod と Sorting Hat
- [ストリートファイター6 2023](../services/street-fighter-6/snapshots/2023.md): 4リージョンの GKE をメッシュでつなぎ、DB は Spanner 1か所

<a id="active-standby-dr"></a>
## 待機系データセンター(DR)型(`active-standby-dr`)

本番とは別の拠点に待機系を置き、災害や大障害のときに切り替える。

待機系には本番のデータを複製しておく。平常時は待機系が処理しない(または読み取りだけ)ので費用がかかるが、拠点ごと失ったときに戻せる。

**見分け方**: 「DR」「バックアップデータセンター」「アクティブ/パッシブ」

**収録済みの例**:

- [Roblox 2023](../services/roblox/snapshots/2023.md): 2つのデータセンターと約1,400台ずつのセル
- [Shopify 2015](../services/shopify/snapshots/2015.md): シャーディングした DB とバックアップデータセンター
- [Stack Overflow 2016](../services/stack-overflow/snapshots/2016.md): ニューヨーク+コロラド(DR)の2拠点

<a id="scale-up"></a>
## 少数の高性能サーバー(スケールアップ)型(`scale-up`)

台数を増やすより、1台のサーバーを大きく速くして処理を受け止める。

構成が単純で、DB を分けずに済む。限界が来たら機器ごと入れ替える。Stack Overflow や EVE Online のように、意図して少数の物理サーバーで動かす例がある。

**見分け方**: 物理サーバーの台数・RAM・ストレージ装置の更新、「縦方向にスケール」

**収録済みの例**:

- [EVE Online 2005](../services/eve-online/snapshots/2005.md): RAM にデータを持つストレージで DB を速くする
- [EVE Online 2011](../services/eve-online/snapshots/2011.md): DB サーバーの RAM を4倍、ストレージを 11.5TB に
- [EVE Online 2015](../services/eve-online/snapshots/2015.md): フレックスノードの DB サーバーと SAN への集約(TQ Tech III)
- [EVE Online 2020](../services/eve-online/snapshots/2020.md): 4TB RAM の 2U サーバー2台と NVMe のストレージ
- [Netflix 2008](../services/netflix/snapshots/2008.md): 自社データセンター上のモノリスとリレーショナルDB
- [Stack Overflow 2013](../services/stack-overflow/snapshots/2013.md): 物理サーバー十数台の構成
- [Stack Overflow 2016](../services/stack-overflow/snapshots/2016.md): ニューヨーク+コロラド(DR)の2拠点

<a id="realtime-push"></a>
## 常時接続のリアルタイム配信型(`realtime-push`)

クライアントと WebSocket などでつなぎっぱなしにし、サーバーから変化をすぐに送る。

チャット、共同編集、ゲームの通知などで使う。接続を持つサーバーは状態を持つので、台数の増減や再接続の扱いが難しい。

**見分け方**: WebSocket・XMPP、「リアルタイム」「プッシュ」

**収録済みの例**:

- [CrazyGames 2024](../services/crazygames/snapshots/2024.md): AppSync でフレンドの状態をほぼリアルタイムに、長く残すデータは Aurora、すぐ変わるデータは Redis
- [Crucible 2020](../services/crucible/snapshots/2020.md): サーバーレスのバックエンドと GameLift のゲームサーバー
- [Figma 2016](../services/figma/snapshots/2016.md): TypeScript 製のマルチプレイヤーサーバー
- [Figma 2018](../services/figma/snapshots/2018.md): 性能が必要な部分を Rust の子プロセスへ
- [Fortnite 2018](../services/fortnite/snapshots/2018.md): 同時接続340万人のときのバックエンド
- [グランブルーファンタジー 2017](../services/granblue-fantasy/snapshots/2017.md): オンプレミスのゲーム本体と、S3 に集めるログ基盤
- [WordSurge・KnockOut(Live Tech Games) 2022](../services/live-tech-games/snapshots/2022.md): AKS と Orleans、SignalR Service のライブ大会の基盤
- [プロジェクトセカイ カラフルステージ！ feat. 初音ミク 2020](../services/project-sekai/snapshots/2020.md): バーチャルライブのリアルタイム通信を GKE 上の Diarkis へ
- [Rival Peak 2022](../services/rival-peak/snapshots/2022.md): G4 でシミュレーションを描画・エンコードし、イベントは WebSocket で視聴者へ
- [Shadowverse 2017](../services/shadowverse/snapshots/2017.md): 対戦は Nginx と Lua でルームごとに振り分け、ログは自作エージェントで S3 へ
- [Shadowverse: Worlds Beyond 2025](../services/shadowverse-worlds-beyond/snapshots/2025.md): パークとバトルを MagicOnion のリアルタイムサーバーで、永続データは TiDB Cloud に
- [Slack 2016](../services/slack/snapshots/2016.md): PHP モノリスとチーム単位でシャーディングした MySQL
- [Slack 2023](../services/slack/snapshots/2023.md): Channel Server 群のリアルタイム層と AZ 単位のセル構成

<a id="stateful-service"></a>
## 状態をメモリに持つサービス型(`stateful-service`)

ドキュメントやチャンネルなどの単位を特定のサーバー(プロセス・アクター)に専属させ、状態をメモリに持って処理する。

毎回DBに読み書きするより速く、同時編集などの整合も取りやすい。担当の割り当てと、サーバーが落ちたときの引き継ぎが課題になる。Orleans の仮想アクターはこの型を支える仕組み。

**見分け方**: 「ドキュメントごとに1プロセス」「チャンネルを担当するサーバー」、Orleans

**収録済みの例**:

- [Figma 2016](../services/figma/snapshots/2016.md): TypeScript 製のマルチプレイヤーサーバー
- [Figma 2018](../services/figma/snapshots/2018.md): 性能が必要な部分を Rust の子プロセスへ
- [Halo 4 2012](../services/halo-4/snapshots/2012.md): Windows Azure と Orleans で作ったゲームのバックエンド
- [RuneScape / Old School RuneScape 2025](../services/runescape/snapshots/2025.md): 商用データセンターの仮想マシンのワールドと、AWS の世界共通のサービス
- [Slack 2023](../services/slack/snapshots/2023.md): Channel Server 群のリアルタイム層と AZ 単位のセル構成

<a id="metadata-blob-split"></a>
## メタデータとファイル本体の分離型(`metadata-blob-split`)

ファイルの中身はオブジェクトストレージなどに、名前・場所などのメタデータはDBに分けて持つ。

大きなデータを安いストレージに、検索や更新の多い小さなデータを DB に置く。写真・ファイル共有・ゲームのワールドデータなどでよく見られる。

**見分け方**: S3 などに中身、MySQL・RDS などにメタデータ

**収録済みの例**:

- [Dropbox 2012](../services/dropbox/snapshots/2012.md): メタデータは自社データセンターの MySQL、ブロックは S3
- [Dropbox 2016](../services/dropbox/snapshots/2016.md): 自社ブロックストレージ Magic Pocket と Edgestore
- [Instagram 2011](../services/instagram/snapshots/2011.md): AWS 上の Django とシャーディングした PostgreSQL
- [Minecraft Realms 2014](../services/minecraft-realms/snapshots/2014.md): AWS 上のフロントエンド・マネージャー・コントローラー

<a id="gateway-layer"></a>
## 入口のゲートウェイ・振り分け層型(`gateway-layer`)

クライアントと後段のサービスの間に層を置き、認証・レート制限・振り分けをまとめて行う。

後段の構成を変えてもクライアントに影響させずに済む。移行のときに旧基盤と新基盤へ少しずつ振り分ける用途にも使われる(Apex Legends の Portal)。

**見分け方**: 「プロキシ」「ゲートウェイ」「振り分ける層」

**収録済みの例**:

- [Amazon Game Studios の共通認証(Federated Token Service) 2025](../services/amazon-games-auth/snapshots/2025.md): CloudFront・WAF の入口から EC2 の FTS へ、プラットフォームのトークンを共通の JWT に替える
- [Apex Legends 2025](../services/apex-legends/snapshots/2025.md): ゲームサーバーを Amazon GameLift Servers へ
- [Dream11 2023](../services/dream11/snapshots/2023.md): Kong から EKS の認証サービスへ。テナントの設定は Aurora、トークンは RDS と ElastiCache
- [Forza Horizon 5 2021](../services/forza-horizon-5/snapshots/2021.md): 17のマイクロサービスを Windows コンテナにして AKS へ
- [GitHub Copilot 2025](../services/github-copilot/snapshots/2025.md): Copilot Chat のプロンプトの流れ(拡張 → プロキシ → LLM)
- [グランブルーファンタジー 2017](../services/granblue-fantasy/snapshots/2017.md): オンプレミスのゲーム本体と、S3 に集めるログ基盤
- [Shadowverse 2017](../services/shadowverse/snapshots/2017.md): 対戦は Nginx と Lua でルームごとに振り分け、ログは自作エージェントで S3 へ
- [Shopify 2016](../services/shopify/snapshots/2016.md): ショップ群ごとに隔離した Pod と Sorting Hat
- [Uber 2020](../services/uber/snapshots/2020.md): マイクロサービスをドメイン単位で束ねる DOMA

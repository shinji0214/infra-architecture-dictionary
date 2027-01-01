# インフラ構成図辞書 (infra-architecture-dictionary)

有名Webサービスのインフラ構成を、**公開されている技術記事をもとに** サービス別・年度別に整理した辞書です。
インフラ初学者が「実際のサービスはどう組まれているのか」「規模が大きくなるとどう変わるのか」を学べることを目的にしています。

## 方針

- **出典必須**: すべての構成は公式ブログ・登壇資料など公開情報にもとづき、URLを明記します。
- **図は自前で描く**: 元記事の図は転載せず、Mermaid でテキストから描き直します(著作権への配慮と、差分レビューしやすくするため)。
- **年度ごとのスナップショット**: 「その時点の構成」を1ファイルにし、並べると推移が見えるようにします。
- **書かれていないことは書かない**: 記事にない部分は推測で埋めず、図では点線・「不明」と表記します。

## ディレクトリ構成

```
.
├── README.md
├── docs/
│   ├── CONTRIBUTING.md        # 書き方のルール(出典・図・確度・検索用タグ)
│   └── patterns.md            # 定番パターンの一覧と解説(生成)
├── schema/
│   ├── service.schema.json    # service.yaml の形式
│   └── snapshot.schema.json   # スナップショットのフロントマター形式
├── taxonomy/                  # 検索用の語彙(製品・部品・ジャンル・定番パターン)
└── services/
    └── <service-id>/          # 例: discord, netflix(小文字・ハイフン区切り)
        ├── service.yaml       # サービスの基本情報と年表
        └── snapshots/
            ├── 2015.md        # その年の構成(フロントマター + 解説 + Mermaid図)
            └── 2017.md
```

## サイト化を見据えた設計

- スナップショットは「YAMLフロントマター付きMarkdown」なので、Astro の Content Collections / Next.js / Hugo などでそのまま読み込めます。
- `service.yaml` の `timeline` から年表ページを、スナップショットの `technologies` から「この技術を使っているサービス一覧」ページを生成できます。
- **横断検索の準備**: クラウド(`cloud_providers`)、使用サービス(`technologies[].products`)、部品の種類、ジャンル(`genres`)、定番パターン(`patterns`)を id で付けています。`python3 site/search_index.py` で `dist/search-index.json` にまとめられ、簡易サイトの「検索・絞り込み」ページ(`/search/`)はこれを読んで絞り込みます。「年代別の傾向」ページ(`/trends/`)では、年代ごとのパターン・クラウド・部品の割合を並べています。定番パターンの一覧は [docs/patterns.md](docs/patterns.md)。
- Mermaid は GitHub 上でもそのまま図として表示されるので、サイト公開前からリポジトリ単体で読めます。

## 簡易サイト

調査結果を見るための簡易サイト(トップ → サービスごとの詳細ページ)を `site/build.py` で生成し、S3 + CloudFront で公開します。
インフラは Terraform、公開は GitHub Actions です。手順は [docs/site-infra.md](docs/site-infra.md)。

## 収録サービス

| サービス | カテゴリ | スナップショット | クラウド(推移) |
|---|---|---|---|
| [Discord](services/discord/service.yaml) | チャット | 2015 / 2017 / 2023 | 不明 |
| [Netflix](services/netflix/service.yaml) | 動画配信 | 2008 / 2016 | 自社DC → AWS |
| [Slack](services/slack/service.yaml) | チャット | 2016 / 2017 / 2020 / 2023 | 不明 → AWS |
| [Figma](services/figma/service.yaml) | デザインツール | 2016 / 2018 / 2020 / 2022 / 2023 | 不明 → AWS |
| [Instagram](services/instagram/service.yaml) | SNS | 2011 / 2014 / 2015 / 2016 | AWS → 自社DC(Facebook) |
| [Shopify](services/shopify/service.yaml) | EC | 2015 / 2016 / 2018 | 自社DC → Google Cloud |
| [Pinterest](services/pinterest/service.yaml) | SNS | 2010 / 2011 / 2012 / 2019 | Rackspace → AWS |
| [Dropbox](services/dropbox/service.yaml) | ストレージ | 2012 / 2016 / 2022 | AWS+自社DC |
| [Uber](services/uber/service.yaml) | 配車 | 2014 / 2016 / 2020 | 不明 |
| [Airbnb](services/airbnb/service.yaml) | 旅行・宿泊 | 2010 / 2017 / 2022 | AWS |
| [Stack Overflow](services/stack-overflow/service.yaml) | Q&A | 2013 / 2016 / 2025 | 自社DC → Google Cloud |
| [GitHub](services/github/service.yaml) | 開発ツール | 2016 / 2017 / 2018 / 2021 | 自社DC |
| [ストリートファイター6](services/street-fighter-6/service.yaml) | ゲーム(カプコン) | 2023 / 2025 | Google Cloud → Azure |
| [ドラゴンボール レジェンズ](services/dragon-ball-legends/service.yaml) | ゲーム(バンダイナムコ) | 2018 | Google Cloud |
| [NPLN(任天堂)](services/nintendo-npln/service.yaml) | ゲーム基盤(任天堂 Switch) | 2021 | Google Cloud |
| [Pokémon GO](services/pokemon-go/service.yaml) | ゲーム(スマホ・Niantic) | 2016 / 2021 | Google Cloud |
| [PlayStation Network](services/playstation-network/service.yaml) | ゲーム基盤(PlayStation) | 2021 | AWS |
| [Fortnite](services/fortnite/service.yaml) | ゲーム(Epic Games) | 2018 / 2025 | AWS |
| [Roblox](services/roblox/service.yaml) | ゲーム(Roblox) | 2023 / 2024 / 2025 | 自社DC → 自社DC+クラウド |
| [League of Legends](services/league-of-legends/service.yaml) | ゲーム(Riot Games) | 2016 / 2023 | 自社DC+AWS → AWS+自社DC |
| [New World](services/new-world/service.yaml) | ゲーム(Amazon Games) | 2021 | AWS |
| [Apex Legends](services/apex-legends/service.yaml) | ゲーム(Respawn / EA) | 2025 | AWS |
| [VALORANT](services/valorant/service.yaml) | ゲーム(Riot Games) | 2020 | AWS |
| [Halo 4](services/halo-4/service.yaml) | ゲーム(343 Industries) | 2012 | Azure |
| [EVE Online](services/eve-online/service.yaml) | ゲーム(CCP Games) | 2005 / 2011 / 2015 / 2020 | 自社DC |
| [ヘブンバーンズレッド](services/heaven-burns-red/service.yaml) | ゲーム(WFS) | 2022 | Google Cloud |
| [初音ミク -TAP WONDER-](services/miku-tap-wonder/service.yaml) | ゲーム(エイチーム) | 2020 | Google Cloud |
| [Fall Guys](services/fall-guys/service.yaml) | ゲーム(Mediatonic) | 2020 | Azure |
| [Monster Train 2](services/monster-train-2/service.yaml) | ゲーム(Shiny Shoe) | 2025 | AWS |
| [Hot Wheels Unleashed](services/hot-wheels-unleashed/service.yaml) | ゲーム(Milestone) | 2023 | AWS |
| [Ghostbusters: Rise of the Ghost Lord](services/ghostbusters-rise-of-the-ghost-lord/service.yaml) | ゲーム(nDreams) | 2024 | AWS |
| [Predecessor](services/predecessor/service.yaml) | ゲーム(Omeda Studios) | 2024 | AWS |
| [Sky: Children of the Light](services/sky-children-of-the-light/service.yaml) | ゲーム(thatgamecompany) | 2023 | AWS |
| [Crucible](services/crucible/service.yaml) | ゲーム(Amazon Games) | 2020 | AWS |
| [Chaos Agents](services/chaos-agents/service.yaml) | ゲーム(Popularium) | 2025 | Azure |
| [Domino Adventures](services/domino-adventures/service.yaml) | ゲーム(Harmony Games) | 2024 | AWS |
| [Deadhaus Sonata](services/deadhaus-sonata/service.yaml) | ゲーム(Apocalypse Studios) | 2020 | AWS |
| [原神(Genshin Impact)](services/genshin-impact/service.yaml) | ゲーム(miHoYo) | 2020 | Alibaba Cloud |
| [モンスターハンターワイルズ](services/monster-hunter-wilds/service.yaml) | ゲーム(カプコン) | 2025 / 2025-07 | Azure + AWS |
| [Call of Duty League](services/call-of-duty-league/service.yaml) | ゲーム(Activision Blizzard) | 2021 | Google Cloud |
| [Minecraft Realms](services/minecraft-realms/service.yaml) | ゲーム(Mojang / Microsoft) | 2014 / 2020 | AWS → Azure |
| [スーパーマリオラン](services/super-mario-run/service.yaml) | ゲーム(任天堂 / DeNA) | 2016 | Google Cloud |
| [ChatGPT](services/chatgpt/service.yaml) | 生成AI(OpenAI) | 2026 | Azure |
| [GitHub Copilot](services/github-copilot/service.yaml) | 生成AI(GitHub) | 2025 | 不明 |
| [Character.AI](services/character-ai/service.yaml) | 生成AI(Character.AI) | 2024 | Google Cloud |
| [Dead by Daylight](services/dead-by-daylight/service.yaml) | ゲーム(Behaviour Interactive) | 2016 / 2019 / 2020 | 不明 → AWS |
| [Microsoft Flight Simulator](services/microsoft-flight-simulator/service.yaml) | ゲーム(Asobo Studio / Xbox Game Studios) | 2020 | Azure |
| [Forza Horizon 5](services/forza-horizon-5/service.yaml) | ゲーム(Playground Games / Xbox Game Studios) | 2021 | Azure |
| [Guild Wars 2](services/guild-wars-2/service.yaml) | ゲーム(ArenaNet) | 2017 / 2020 | 自社DC + AWS → AWS |
| [信長の野望 出陣](services/nobunaga-shutsujin/service.yaml) | ゲーム(コーエーテクモゲームス) | 2026 | AWS |
| [Shadowverse: Worlds Beyond](services/shadowverse-worlds-beyond/service.yaml) | ゲーム(Cygames) | 2025 | AWS |
| [Shadowverse](services/shadowverse/service.yaml) | ゲーム(Cygames) | 2017 | AWS + Google Cloud |
| [プロジェクトセカイ カラフルステージ！ feat. 初音ミク](services/project-sekai/service.yaml) | ゲーム(Colorful Palette) | 2020 | Google Cloud |
| [ドラゴンクエストタクト](services/dragon-quest-tact/service.yaml) | ゲーム(スクウェア・エニックス / Aiming) | 2021 | Google Cloud |
| [グランブルーファンタジー](services/granblue-fantasy/service.yaml) | ゲーム(Cygames) | 2017 | 自社DC + AWS + Google Cloud |
| [モンスターストライク](services/monster-strike/service.yaml) | ゲーム(MIXI) | 2026 | 自社DC + AWS(移行中) |
| [Fate/Grand Order](services/fate-grand-order/service.yaml) | ゲーム(ディライトワークス) | 2019 | AWS |
| [鉄拳8](services/tekken-8/service.yaml) | ゲーム(バンダイナムコ) | 2024 | Google Cloud |
| [魔法少女まどか☆マギカ Magia Exedra](services/magia-exedra/service.yaml) | ゲーム(WFS) | 2025 | Google Cloud |
| [MONOPOLY GO!](services/monopoly-go/service.yaml) | ゲーム(Scopely) | 2023 | AWS |
| [Palia](services/palia/service.yaml) | ゲーム(Singularity 6) | 2023 | AWS |
| [Goose Goose Duck](services/goose-goose-duck/service.yaml) | ゲーム(Gaggle Studios) | 2024 | AWS |
| [Tribes of Midgard](services/tribes-of-midgard/service.yaml) | ゲーム(Norsfell) | 2023 | AWS |
| [IDOLY PRIDE](services/idoly-pride/service.yaml) | ゲーム(QualiArts) | 2022 | Google Cloud |
| [Dawn of Titans](services/dawn-of-titans/service.yaml) | ゲーム(NaturalMotion) | 2021 | AWS |
| [EA app のパッチ配信](services/ea-app-patching/service.yaml) | ゲーム基盤(Electronic Arts) | 2024 | AWS |
| [LoL Esports の放送用統計](services/lol-esports-stats/service.yaml) | eスポーツ(Riot Games) | 2023 / 2024 | AWS |
| [Marauders](services/marauders/service.yaml) | ゲーム(Small Impact Games) | 2022 | AWS |
| [Amazon Game Studios の共通認証](services/amazon-games-auth/service.yaml) | ゲーム基盤(Amazon Game Studios) | 2025 | AWS |
| [Super Mega Baseball 3](services/super-mega-baseball-3/service.yaml) | ゲーム(Metalhead Software) | 2020 | AWS |
| [Ankama のゲーム分析基盤(DOFUS ほか)](services/ankama-analytics/service.yaml) | ゲーム(Ankama) | 2021 | AWS |
| [Azur Games のゲーム分析基盤](services/azur-games-analytics/service.yaml) | ゲーム(Azur Games) | 2023 / 2024 | 自社DC → AWS |
| [CrazyGames](services/crazygames/service.yaml) | ゲーム基盤(CrazyGames) | 2024 | AWS |
| [Dream11](services/dream11/service.yaml) | ゲーム(Dream11) | 2023 | AWS |
| [Gearbox の開発環境(Perforce)](services/gearbox-perforce/service.yaml) | ゲーム開発(Gearbox Entertainment) | 2020 | AWS |
| [Games24x7 のプッシュ通知](services/games24x7/service.yaml) | ゲーム(Games24x7) | 2024 | AWS |
| [Minecraft Earth](services/minecraft-earth/service.yaml) | ゲーム(Mojang / Microsoft) | 2019 | Azure |
| [Super Mega Baseball 4](services/super-mega-baseball-4/service.yaml) | ゲーム(EA / Metalhead) | 2023 | AWS |
| [うたわれるもの ロストフラグ](services/utawarerumono-lost-flag/service.yaml) | ゲーム(アクアプラス / トーセ) | 2020 | Google Cloud |
| [AFTERLOST - 消滅都市](services/afterlost/service.yaml) | ゲーム(グリー) | 2019 | Google Cloud |
| [Rival Peak](services/rival-peak/service.yaml) | ゲーム(Genvid) | 2022 | AWS |
| [DeNA のゲームサーバー基盤(Takasho)](services/dena-takasho/service.yaml) | ゲーム基盤(DeNA) | 2022 | Google Cloud |
| [GREE の共通基盤 GameLib](services/gree-gamelib/service.yaml) | ゲーム基盤(グリー) | 2016 / 2020 | AWS |
| [24/7 Games](services/247-games/service.yaml) | ゲーム(24/7 Games) | 2025 | AWS |
| [Jackbox Games](services/jackbox-games/service.yaml) | ゲーム(Jackbox Games) | 2025 | AWS |
| [Crossfar](services/crossfar/service.yaml) | ゲーム(個人開発) | 2023 | AWS |
| [RuneScape / Old School RuneScape](services/runescape/service.yaml) | ゲーム(Jagex) | 2025 | 自社DC+AWS |
| [Evil Dead: The Game](services/evil-dead-the-game/service.yaml) | ゲーム(Saber Interactive) | 2022 | Azure |
| [The Texas Chain Saw Massacre](services/texas-chain-saw-massacre/service.yaml) | ゲーム(Gun Interactive) | 2023 | Azure |
| [SMITE / Rogue Company](services/hi-rez-studios/service.yaml) | ゲーム(Hi-Rez Studios) | 2023 | Azure |
| [Live Tech Games(WordSurge・KnockOut)](services/live-tech-games/service.yaml) | ゲーム(Live Tech Games) | 2022 | Azure |
| [Hypermonk Games の分析基盤](services/hypermonk-games/service.yaml) | ゲーム(Hypermonk Games) | 2025 | AWS |
| [War Commander ほか(KIXEYE)](services/kixeye/service.yaml) | ゲーム(KIXEYE) | 2021 | AWS |
| [Idle Candy](services/idle-candy/service.yaml) | ゲーム(Lazy Koala) | 2021 | AWS |

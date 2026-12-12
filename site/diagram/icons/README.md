# 構成図用のクラウド公式アイコン

構成図(`services/*/snapshots/*.d2`)で使う分だけを公式の配布物から取り出して置いています。使うアイコンを増やすときは、同じ配布物から SVG をコピーしてここに足し、下の表にも書きます。

| フォルダ | 配布元 | 版 | 利用条件 |
|---|---|---|---|
| `aws/` | [AWS Architecture Icons](https://aws.amazon.com/architecture/icons)(Icon package) | 2026-01-30 版(`Icon-package_01302026`) | 顧客・パートナーが構成図を作るために使うことを AWS が許可している |
| `generic/` | AWS Architecture Icons の Resource Icons > General Icons(Light) | 2026-01-30 版 | 同上 |
| `gcp/` | [Google Cloud プロダクト アイコン](https://cloud.google.com/icons)(Core product icons) | 2026-12-12 にユーザーがダウンロードしたもの | 構成図・技術文書に使うための公式アイコンとして配布されている |

- アイコンの色や形は変えずに使います。
- 使ってよいのは、クラウド事業者が構成図用に配っているこのアイコンだけです。各サービス(Discord など)のロゴや、元記事の図・画像は入れません。
- ファイル名は配布物の名前から `Arch_Amazon-` などを外して短くしています(例: `Arch_Amazon-EC2_48.svg` → `ec2.svg`)。グループの枠用は `group-` を付けています。

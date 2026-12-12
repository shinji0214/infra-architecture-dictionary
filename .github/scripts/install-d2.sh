#!/usr/bin/env bash
# 構成図(services/*/snapshots/*.d2)を SVG にする D2 CLI を入れる。バージョンと SHA256 はここで固定する。
# 上げるときは: 新しい版の GitHub リリースと changelog を確認 → D2_VERSION / D2_SHA256 を書き換え →
# 手元で site/build.py を実行して図の崩れがないか見る。
set -euo pipefail

D2_VERSION="0.7.1"
# d2-v0.7.1-linux-amd64.tar.gz の SHA256(2026-12-12 に取得して計算。v0.7.2 はタグのみで配布物がなかった)
D2_SHA256="eb172adf59f38d1e5a70ab177591356754ffaf9bebb84e0ca8b767dfb421dad7"

TGZ="d2-v${D2_VERSION}-linux-amd64.tar.gz"
TMP="$(mktemp -d)"
curl -sSfL -o "${TMP}/${TGZ}" "https://github.com/terrastruct/d2/releases/download/v${D2_VERSION}/${TGZ}"
echo "${D2_SHA256}  ${TMP}/${TGZ}" | sha256sum -c -
tar -xzf "${TMP}/${TGZ}" -C "${TMP}" 2>/dev/null
sudo install -m 0755 "${TMP}/d2-v${D2_VERSION}/bin/d2" /usr/local/bin/d2
d2 --version

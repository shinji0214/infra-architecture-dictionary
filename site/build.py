"""調査結果を見るための簡易静的サイトを dist/ に生成する。

    pip install -r site/requirements.txt
    python3 site/build.py            # → dist/index.html, dist/services/<id>/index.html, dist/search/

Astro で本格的なサイトにするまでのつなぎ。読み込むのは services/ 以下だけで、
リポジトリのファイル形式(service.yaml / snapshots/*.md)はそのまま使う。
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import markdown
import yaml

import search_index  # 同じ site/ にある検索用データの生成

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"
REPO_URL = "https://github.com/shinji0214/infra-architecture-dictionary"

CLOUD_LABELS = {
    "aws": "AWS",
    "gcp": "Google Cloud",
    "azure": "Azure",
    "oci": "OCI",
    "alibaba-cloud": "Alibaba Cloud",
    "ibm-cloud": "IBM Cloud",
    "other-cloud": "その他クラウド",
    "on-premises": "自社DC",
    "unknown": "不明",
}
CONFIDENCE_LABELS = {"high": "高", "medium": "中", "low": "低"}

e = html.escape


def load_snapshot(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        sys.exit(f"フロントマターが読めません: {path}")
    return yaml.safe_load(m.group(1)), m.group(2)


def render_markdown(body: str) -> str:
    out = markdown.markdown(body, extensions=["tables", "fenced_code"])
    # ```mermaid はブラウザ側の mermaid.js で図にする(<pre class="mermaid"> を探して描画する)
    return re.sub(
        r'<pre><code class="language-mermaid">(.*?)</code></pre>',
        r'<pre class="mermaid">\1</pre>',
        out,
        flags=re.S,
    )


def compile_d2(src: Path, out: Path) -> bool:
    """snapshots/<as_of>.d2 を SVG にする。d2 が入っていなければ Mermaid の図のまま表示する。"""
    if not shutil.which("d2"):
        print(f"注意: d2 が見つからないため Mermaid 図で表示します: {src.relative_to(ROOT)}", file=sys.stderr)
        return False
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["d2", "--pad", "16", "--elk-nodeNodeBetweenLayers", "40", "--elk-edgeNodeBetweenLayers", "15", str(src), str(out)], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"d2 の変換に失敗しました: {src.relative_to(ROOT)}\n{r.stderr}")
    return True


def with_diagram(body_html: str, svg_name: str, alt: str) -> str:
    """最初の Mermaid 図を D2 の SVG に差し替え、Mermaid 版は折りたたんで残す。"""
    figure = (
        f'<figure class="diagram"><a href="{e(svg_name)}" title="図を別のタブで大きく開く"><img src="{e(svg_name)}" alt="{e(alt)}" loading="lazy"></a>'
        '<figcaption><span class="lg changed"></span>この年に変わった部分'
        '<span class="lg unknown"></span>記事に記載なし(点線)'
        '<span class="lg svc-changed">名前</span>アイコンの名前がオレンジ=この年に変わった部分'
        ' · 図をクリックすると大きく開きます</figcaption></figure>'
        r'<details class="mermaid-alt"><summary>Mermaid 版の図(GitHub と同じ表示)</summary>\g<0></details>'
    )
    return re.sub(r'<pre class="mermaid">.*?</pre>', figure, body_html, count=1, flags=re.S)


def clouds(snap: dict) -> str:
    return " + ".join(CLOUD_LABELS.get(c, c) for c in snap.get("cloud_providers", []))


def load_services() -> list[dict]:
    services = []
    for svc_file in sorted(ROOT.glob("services/*/service.yaml")):
        svc = yaml.safe_load(svc_file.read_text(encoding="utf-8"))
        snaps = []
        for p in svc_file.parent.glob("snapshots/*.md"):
            fm, body = load_snapshot(p)
            d2 = p.with_suffix(".d2")
            snaps.append({"id": p.stem, "fm": fm, "body": body, "d2": d2 if d2.exists() else None})
        snaps.sort(key=lambda s: s["id"])
        svc["snapshots"] = snaps
        services.append(svc)
    return services


def page(title: str, body: str, *, depth: int) -> str:
    base = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<link rel="stylesheet" href="{base}style.css">
</head>
<body>
<header class="site"><a href="{base}">インフラ構成図辞書</a> <nav><a href="{base}search/">検索・絞り込み</a></nav></header>
<main>
{body}
</main>
<footer class="site">公開されている技術記事をもとに整理しています。図は記事の文章から描き直したもので、元記事の図ではありません。
<a href="{REPO_URL}">GitHub</a> · 生成 {dt.date.today().isoformat()}</footer>
<script type="module">
import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
mermaid.initialize({{ startOnLoad: true, securityLevel: "strict" }});
</script>
</body>
</html>
"""


def index_page(services: list[dict]) -> str:
    rows = []
    for s in services:
        years = " / ".join(e(x["id"]) for x in s["snapshots"])
        trend = " → ".join(dict.fromkeys(clouds(x["fm"]) for x in s["snapshots"]))
        rows.append(
            f'<tr><td><a href="services/{e(s["id"])}/">{e(s["name"])}</a></td>'
            f'<td>{e(s["category"])}</td><td>{years}</td><td>{e(trend)}</td>'
            f'<td class="summary">{e(s["summary"].strip())}</td></tr>'
        )
    body = f"""<h1>インフラ構成図辞書</h1>
<p>有名Webサービスのインフラ構成を、公開されている技術記事をもとにサービス別・年度別に整理しています。インフラ初学者向けです。</p>
<p>{len(services)} サービス / {sum(len(s["snapshots"]) for s in services)} スナップショット · <a href="search/">クラウド・使っている製品・定番パターンなどで探す</a></p>
<table class="services">
<thead><tr><th>サービス</th><th>カテゴリ</th><th>スナップショット</th><th>クラウド(推移)</th><th>概要</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody>
</table>"""
    return page("インフラ構成図辞書", body, depth=0)


def snapshot_section(snap: dict, patterns: dict) -> str:
    fm = snap["fm"]
    pattern_links = "".join(
        f'<a class="tag pattern" href="../../search/?pattern={e(p)}">{e(patterns[p]["name"])}</a>'
        for p in fm.get("patterns", [])
        if p in patterns
    )
    parts = [
        f'<section class="snapshot" id="{e(snap["id"])}">',
        f'<h2><span class="year">{e(str(fm["as_of"]))}</span> {e(fm["title"])}</h2>',
        f'<p class="meta">クラウド: {e(clouds(fm))} · 確度: {e(CONFIDENCE_LABELS.get(fm["confidence"], fm["confidence"]))}</p>',
        f'<p>{e(fm["summary"].strip())}</p>',
    ]
    if pattern_links:
        parts.append(f'<p class="tags">定番パターン: {pattern_links}</p>')
    if fm.get("scale"):
        rows = "".join(f"<tr><th>{e(str(k))}</th><td>{e(str(v))}</td></tr>" for k, v in fm["scale"].items())
        parts.append(f'<details open><summary>規模</summary><table class="kv">{rows}</table></details>')
    if fm.get("technologies"):
        rows = "".join(
            f'<tr><td>{e(t["name"])}</td><td>{e(t["category"])}</td><td>{e(t.get("role", ""))}</td></tr>'
            for t in fm["technologies"]
        )
        parts.append(
            "<details open><summary>使われている技術</summary>"
            f"<table><thead><tr><th>名前</th><th>分類</th><th>役割</th></tr></thead><tbody>{rows}</tbody></table></details>"
        )
    if fm.get("changes"):
        items = "".join(f"<li>{e(c)}</li>" for c in fm["changes"])
        parts.append(f"<details open><summary>前のスナップショットからの変更</summary><ul>{items}</ul></details>")
    if fm.get("ci_cd"):
        ci = fm["ci_cd"]
        tools = ""
        if ci.get("tools"):
            tools = "<p>ツール: " + "、".join(e(t) for t in ci["tools"]) + "</p>"
        parts.append(f'<details open><summary>CI/CD・デプロイ</summary><p>{e(ci["summary"].strip())}</p>{tools}</details>')
    body_html = render_markdown(snap["body"])
    if snap.get("svg"):
        body_html = with_diagram(body_html, snap["svg"], f'{fm["as_of"]}年の構成図: {fm["title"]}')
    parts.append(f'<div class="body">{body_html}</div>')
    items = []
    for src in fm["sources"]:
        kind = "公式" if src["kind"] == "official" else "第三者"
        author = f' / {e(src["author"])}' if src.get("author") else ""
        items.append(
            f'<li><a href="{e(src["url"])}" rel="noopener">{e(src["title"])}</a> '
            f'({e(src["publisher"])}{author}, {e(str(src["published"]))}, {kind}, 確認日 {e(str(src["accessed"]))})</li>'
        )
    parts.append(f'<h3>出典</h3><ul class="sources">{"".join(items)}</ul>')
    parts.append("</section>")
    return "\n".join(parts)


def service_page(svc: dict, patterns: dict) -> str:
    snap_ids = {s["id"] for s in svc["snapshots"]}
    tl_rows = []
    for t in svc.get("timeline", []):
        when = f'{t["year"]}年' + (f'{t["month"]}月' if t.get("month") else "")
        link = ""
        if t.get("snapshot") in snap_ids:
            link = f'<a href="#{e(t["snapshot"])}">構成を見る</a>'
        tl_rows.append(f"<tr><td>{when}</td><td>{e(t['event'])}</td><td>{link}</td></tr>")
    links = []
    if svc.get("website"):
        links.append(f'<a href="{e(svc["website"])}" rel="noopener">公式サイト</a>')
    if svc.get("engineering_blog"):
        links.append(f'<a href="{e(svc["engineering_blog"])}" rel="noopener">技術ブログ</a>')
    links.append(f'<a href="{REPO_URL}/tree/main/services/{e(svc["id"])}">GitHub のデータ</a>')
    nav = " ".join(f'<a href="#{e(s["id"])}">{e(s["id"])}</a>' for s in svc["snapshots"])
    body = f"""<p class="crumb"><a href="../../">トップ</a> › {e(svc["name"])}</p>
<h1>{e(svc["name"])}</h1>
<p class="meta">カテゴリ: {e(svc["category"])} · {" · ".join(links)}</p>
<p>{e(svc["summary"].strip())}</p>
<h2>年表</h2>
<table class="timeline"><tbody>{"".join(tl_rows)}</tbody></table>
<nav class="years">スナップショット: {nav}</nav>
{chr(10).join(snapshot_section(s, patterns) for s in svc["snapshots"])}"""
    return page(f'{svc["name"]} - インフラ構成図辞書', body, depth=2)


def search_page() -> str:
    selects = "".join(
        f'<label>{label}<select id="{fid}"><option value="">すべて</option></select></label>'
        for fid, label in [("cloud", "クラウド"), ("genre", "ジャンル"), ("pattern", "定番パターン"),
                           ("component", "部品の種類"), ("product", "使っている製品")]
    )
    body = f"""<p class="crumb"><a href="../">トップ</a> › 検索・絞り込み</p>
<h1>検索・絞り込み</h1>
<p>クラウド・ジャンル・定番パターン・部品の種類・使っている製品で、収録しているスナップショット(その年の構成)を絞り込めます。条件は組み合わせられます。結果のタグを押すと、その条件で絞り込みます。</p>
<form class="search" onsubmit="return false">
<label class="q">キーワード<input id="q" type="search" placeholder="サービス名・タイトル・製品名など"></label>
{selects}
<button type="button" id="reset">条件をクリア</button>
</form>
<p id="pattern-note" class="note" hidden></p>
<p id="count" class="meta">読み込み中…</p>
<ul id="results" class="results"></ul>
<noscript>この検索には JavaScript が必要です。<a href="../">トップの一覧</a>からも見られます。</noscript>
<p class="meta">定番パターンの解説の一覧は <a href="{REPO_URL}/blob/main/docs/patterns.md">docs/patterns.md</a> にもあります。</p>
<script type="module" src="search.js"></script>"""
    return page("検索・絞り込み - インフラ構成図辞書", body, depth=1)


def main() -> None:
    services = load_services()
    tax = search_index.load_taxonomy()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copy(Path(__file__).parent / "style.css", OUT / "style.css")
    (OUT / "index.html").write_text(index_page(services), encoding="utf-8")
    for svc in services:
        d = OUT / "services" / svc["id"]
        d.mkdir(parents=True)
        for snap in svc["snapshots"]:
            if snap["d2"] and compile_d2(snap["d2"], d / f'{snap["id"]}.svg'):
                snap["svg"] = f'{snap["id"]}.svg'
        (d / "index.html").write_text(service_page(svc, tax["patterns"]), encoding="utf-8")
    # 検索ページ: search-index.json をブラウザで読んで絞り込む
    svcs, snaps = search_index.load_data()
    errors = search_index.validate(tax, svcs, snaps)
    if errors:
        sys.exit("検索用タグにエラーがあります:\n" + "\n".join(errors))
    (OUT / "search-index.json").write_text(
        json.dumps(search_index.build_index(tax, svcs, snaps), ensure_ascii=False, separators=(",", ":"), default=str),
        encoding="utf-8",
    )
    (OUT / "search").mkdir()
    shutil.copy(Path(__file__).parent / "search.js", OUT / "search" / "search.js")
    (OUT / "search" / "index.html").write_text(search_page(), encoding="utf-8")
    (OUT / "404.html").write_text(
        page("ページが見つかりません", '<h1>ページが見つかりません</h1><p><a href="/">トップへ</a></p>', depth=0)
        .replace('href="style.css"', 'href="/style.css"')
        .replace('<a href="">', '<a href="/">')
        .replace('href="search/"', 'href="/search/"'),
        encoding="utf-8",
    )
    print(f"{len(services)} services → {OUT}")


if __name__ == "__main__":
    main()

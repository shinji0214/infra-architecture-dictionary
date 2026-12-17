"""横断検索用のデータを検証し、検索インデックス(JSON)と定番パターンの一覧を作る。

    python3 site/search_index.py                # 検証して dist/search-index.json を書く
    python3 site/search_index.py --write-docs   # 上に加えて docs/patterns.md を作り直す
    python3 site/search_index.py --check        # 検証だけ(docs/patterns.md が古ければ失敗)

検証すること:
- technologies[].products / components、patterns、genres が taxonomy/ の辞書にある id か
- 下位ジャンル(shooter など)を付けたサービスに親(game)も付いているか
- 辞書の products の components が components.yaml にあるか

簡易サイトの検索ページ(site/build.py → dist/search/)はこの JSON を読む。将来のサイト(Astro など)も、この JSON か、
同じ規則で services/ と taxonomy/ を直接読めばよい。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TAX = ROOT / "taxonomy"
DOCS = ROOT / "docs" / "patterns.md"
OUT = ROOT / "dist" / "search-index.json"

# 年代の区切り(as_of の年)。トレンドのページと検索ページの「年代」で使う
ERAS = [
    {"id": "to2012", "name": "〜2012年", "short": "〜'12", "from": 0, "to": 2012},
    {"id": "2013-2016", "name": "2013〜2016年", "short": "'13〜'16", "from": 2013, "to": 2016},
    {"id": "2017-2020", "name": "2017〜2020年", "short": "'17〜'20", "from": 2017, "to": 2020},
    {"id": "2021-", "name": "2021年〜", "short": "'21〜", "from": 2021, "to": 9999},
]

CLOUDS = {
    "aws": "AWS", "gcp": "Google Cloud", "azure": "Microsoft Azure", "oci": "Oracle Cloud",
    "alibaba-cloud": "Alibaba Cloud", "ibm-cloud": "IBM Cloud", "other-cloud": "その他のクラウド",
    "on-premises": "自社データセンター", "unknown": "不明",
}


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_taxonomy() -> dict:
    comp = load_yaml(TAX / "components.yaml")
    prod = load_yaml(TAX / "products.yaml")
    gen = load_yaml(TAX / "genres.yaml")
    pat = load_yaml(TAX / "patterns.yaml")
    return {
        "component_groups": comp["groups"],
        "components": comp["components"],
        "providers": prod["providers"],
        "products": prod["products"],
        "genres": gen["genres"],
        "platforms": gen["platforms"],
        "patterns": pat["patterns"],
        "clouds": CLOUDS,
    }


def load_data() -> tuple[list[dict], list[dict]]:
    services, snapshots = [], []
    for svc_file in sorted(ROOT.glob("services/*/service.yaml")):
        services.append(load_yaml(svc_file))
        for md in sorted(svc_file.parent.glob("snapshots/*.md")):
            fm = yaml.safe_load(md.read_text(encoding="utf-8").split("---")[1])
            fm["_path"] = md.relative_to(ROOT).as_posix()
            snapshots.append(fm)
    return services, snapshots


def validate(tax: dict, services: list[dict], snapshots: list[dict]) -> list[str]:
    errors = []
    comps, prods = tax["components"], tax["products"]
    for pid, p in prods.items():
        if p["provider"] not in tax["providers"]:
            errors.append(f"taxonomy/products.yaml: {pid} の provider {p['provider']} がない")
        for c in p["components"]:
            if c not in comps:
                errors.append(f"taxonomy/products.yaml: {pid} の部品 {c} が components.yaml にない")
    for cid, c in comps.items():
        if c["group"] not in tax["component_groups"]:
            errors.append(f"taxonomy/components.yaml: {cid} の group {c['group']} がない")
    for gid, g in tax["genres"].items():
        if g.get("parent") and g["parent"] not in tax["genres"]:
            errors.append(f"taxonomy/genres.yaml: {gid} の parent {g['parent']} がない")

    for s in services:
        where = f"services/{s['id']}/service.yaml"
        for g in s.get("genres", []):
            if g not in tax["genres"]:
                errors.append(f"{where}: ジャンル {g} が genres.yaml にない")
                continue
            parent = tax["genres"][g].get("parent")
            if parent and parent not in s["genres"]:
                errors.append(f"{where}: {g} を付けるなら親の {parent} も付ける")
        for p in s.get("platforms", []):
            if p not in tax["platforms"]:
                errors.append(f"{where}: プラットフォーム {p} が genres.yaml にない")

    for snap in snapshots:
        where = snap["_path"]
        for t in snap.get("technologies", []):
            if not t.get("products") and not t.get("components"):
                errors.append(f"{where}: {t['name']} に products か components がない")
            for p in t.get("products", []):
                if p not in prods:
                    errors.append(f"{where}: {t['name']} の製品 {p} が products.yaml にない")
            for c in t.get("components", []):
                if c not in comps:
                    errors.append(f"{where}: {t['name']} の部品 {c} が components.yaml にない")
        for p in snap.get("patterns", []):
            if p not in tax["patterns"]:
                errors.append(f"{where}: パターン {p} が patterns.yaml にない")
    return errors


def build_index(tax: dict, services: list[dict], snapshots: list[dict]) -> dict:
    by_id = {s["id"]: s for s in services}
    entries = []
    for snap in snapshots:
        svc = by_id[snap["service"]]
        products, components = [], []
        for t in snap.get("technologies", []):
            for p in t.get("products", []):
                if p not in products:
                    products.append(p)
                for c in tax["products"][p]["components"]:
                    if c not in components:
                        components.append(c)
            for c in t.get("components", []):
                if c not in components:
                    components.append(c)
        entries.append({
            "service": snap["service"],
            "service_name": svc["name"],
            "as_of": str(snap["as_of"]),
            "title": snap["title"],
            "path": snap["_path"],
            "url": f"services/{snap['service']}/#{Path(snap['_path']).stem}",
            "genres": svc.get("genres", []),
            "platforms": svc.get("platforms", []),
            "cloud_providers": snap["cloud_providers"],
            "products": products,
            "components": components,
            "patterns": snap.get("patterns", []),
            "confidence": snap["confidence"],
        })
    return {
        "taxonomy": tax,
        "services": [
            {k: s.get(k) for k in ("id", "name", "category", "genres", "platforms") if s.get(k) is not None}
            for s in services
        ],
        "eras": ERAS,
        "snapshots": entries,
    }


def patterns_doc(tax: dict, services: list[dict], snapshots: list[dict]) -> str:
    names = {s["id"]: s["name"] for s in services}
    lines = [
        "# 定番パターン一覧",
        "",
        "収録済みの構成から、複数のサービスに共通する型を抜き出したものです。各スナップショットのフロントマター `patterns` に id を付けておくと、",
        "将来のサイトでパターンから構成を探せます。定義は [taxonomy/patterns.yaml](../taxonomy/patterns.yaml)、付け方は [CONTRIBUTING](CONTRIBUTING.md) の「8. 検索用のタグ」。",
        "",
        "> このファイルは `python3 site/search_index.py --write-docs` で生成します。直接編集せず、taxonomy/patterns.yaml とスナップショットを直してください。",
        "",
        "| パターン | 概要 | 例の数 |",
        "|---|---|---|",
    ]
    examples = {pid: [] for pid in tax["patterns"]}
    for snap in snapshots:
        for p in snap.get("patterns", []):
            examples[p].append(snap)
    for pid, p in tax["patterns"].items():
        lines.append(f"| [{p['name']}](#{pid}) | {p['summary']} | {len(examples[pid])} |")
    for pid, p in tax["patterns"].items():
        lines += [
            "",
            f'<a id="{pid}"></a>',
            f"## {p['name']}(`{pid}`)",
            "",
            p["summary"],
            "",
            p["description"],
            "",
            f"**見分け方**: {p['signs']}",
            "",
            "**収録済みの例**:",
            "",
        ]
        if not examples[pid]:
            lines.append("- (まだなし)")
        for snap in examples[pid]:
            rel = "../" + snap["_path"]
            lines.append(f"- [{names[snap['service']]} {snap['as_of']}]({rel}): {snap['title']}")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="検証だけ。docs/patterns.md が古ければ失敗")
    ap.add_argument("--write-docs", action="store_true", help="docs/patterns.md を作り直す")
    args = ap.parse_args()

    tax = load_taxonomy()
    services, snapshots = load_data()
    errors = validate(tax, services, snapshots)
    doc = patterns_doc(tax, services, snapshots)
    if args.check and (not DOCS.exists() or DOCS.read_text(encoding="utf-8") != doc):
        errors.append("docs/patterns.md が古い。python3 site/search_index.py --write-docs で作り直す")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    if args.write_docs:
        DOCS.write_text(doc, encoding="utf-8")
        print(f"wrote {DOCS.relative_to(ROOT)}")
    if not args.check:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(build_index(tax, services, snapshots), ensure_ascii=False, indent=1, default=str), encoding="utf-8")
        print(f"wrote {OUT.relative_to(ROOT)} ({len(snapshots)} snapshots)")
    else:
        print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())

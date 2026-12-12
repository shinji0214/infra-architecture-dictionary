"""スナップショットの Mermaid 図から、サイト表示用の D2 図(<as_of>.d2)の下書きを作る。

    python3 site/mermaid_to_d2.py services/discord/snapshots/2017.md   # → 2017.d2
    python3 site/mermaid_to_d2.py --all                               # .d2 がないものをすべて

- 要素・つながり・ラベルは Mermaid 図のまま写す(内容は変えない)。
- ラベルに AWS / Google Cloud のサービス名があれば公式アイコン、クライアントやサーバーなどは汎用アイコンを付ける。
  どのアイコンを付けるかは下の ICON_RULES。ラベルに書かれた名前だけで決め、推測では付けない。
- クラウドの枠(「AWS クラウド」など)は付けない。どの要素がクラウドの中にあるかは記事ごとに確かめる必要があるので、
  付けるときは生成後に手で足す(見本: services/new-world/snapshots/2021.d2)。
- 生成後は必ずサイトで表示を確かめる。Mermaid の書き方によっては読めない行があり、そのときは警告を出す。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICON_DIR = "../../../site/diagram/icons"

# (ラベルに当てはまる正規表現, アイコン)。上から順に最初に当たったものを使う
ICON_RULES: list[tuple[str, str]] = [
    # AWS(ラベルにサービス名がある場合だけ)
    (r"API Gateway", "aws/api-gateway.svg"),
    (r"DynamoDB", "aws/dynamodb.svg"),
    (r"Kinesis Data Streams", "aws/kinesis-data-streams.svg"),
    (r"(Kinesis )?Data Firehose", "aws/data-firehose.svg"),
    (r"Athena", "aws/athena.svg"),
    (r"Redshift", "aws/redshift.svg"),
    (r"OpenSearch", "aws/opensearch.svg"),
    (r"Lambda", "aws/lambda.svg"),
    (r"ElastiCache", "aws/elasticache.svg"),
    (r"\bRDS\b|Aurora", "aws/rds.svg"),
    (r"\bSQS\b", "aws/sqs.svg"),
    (r"\bSNS\b", "aws/sns.svg"),
    (r"Route ?53", "aws/route53.svg"),
    (r"CloudFront", "aws/cloudfront.svg"),
    (r"\bELB\b|Elastic Load Balancing", "aws/elb.svg"),
    (r"\bECS\b", "aws/ecs.svg"),
    (r"GameLift", "aws/gamelift.svg"),
    (r"Amazon S3|\bS3\b", "aws/s3.svg"),
    (r"\bEC2\b", "aws/ec2.svg"),
    # Google Cloud(公式アイコンがあるものだけ)
    (r"Spanner", "gcp/spanner.svg"),
    (r"BigQuery", "gcp/bigquery.svg"),
    (r"\bGKE\b|Google Kubernetes Engine", "gcp/gke.svg"),
    (r"Cloud Storage", "gcp/cloud-storage.svg"),
    (r"Compute Engine", "gcp/compute-engine.svg"),
    # 汎用(AWS 配布物の一般アイコン)
    (r"スマートフォン|スマホ|モバイル|iPhone|Android", "generic/mobile-client.svg"),
    (r"ユーザー|利用者|プレイヤー|クライアント|ブラウザ|\bPC\b|端末|Web ?アプリ|デスクトップ", "generic/client.svg"),
    (r"インターネット", "generic/internet.svg"),
    (r"サーバー群|サーバ群|クラスタ|フリート|サーバー ?×|ノード", "generic/servers.svg"),
    (r"マイクロサービス|サービス群|ワーカー群", "generic/servers.svg"),
    (r"サーバー|サーバ|Server|ホスト|インスタンス|instance|モノリス|バックエンド|Webapp|Web ?アプリ|API|ワーカー", "generic/server.svg"),
]
DB_ICON = "generic/database.svg"  # [( ... )] の形で、上の規則に当たらないもの

EDGE_RE = re.compile(
    r"""\s*(?:
        (?P<lab1><--|--|-\.|==)\s*(?:"(?P<q1>[^"]*)"|(?P<t1>[^-.=>"|].*?))\s*(?P<op1>-->|---|\.->|\.-|==>)
      | (?P<op2><-->|-->|---|-\.->|-\.-|==>|~~~)(?:\|"?(?P<q2>[^|"]*)"?\|)?
    )\s*""",
    re.X,
)
NODE_RE = re.compile(
    r"""(?P<id>[A-Za-z_][\w-]*)
        (?P<shape>\[\(|\(\[|\[\[|\(\(|\[|\(|\{)?
        """,
    re.X,
)
CLOSE = {"[(": ")]", "([": "])", "[[": "]]", "((": "))", "[": "]", "(": ")", "{": "}"}


# D2 の予約語と同じ ID は使えないので、後ろに _ を付ける
RESERVED = {
    "layers", "scenarios", "steps", "vars", "classes", "class", "label", "style", "shape", "icon", "width",
    "height", "near", "direction", "tooltip", "link", "constraint", "top", "left", "grid-rows", "grid-columns",
    "grid-gap", "vertical-gap", "horizontal-gap", "source-arrowhead", "target-arrowhead", "filled", "opacity",
    "stroke", "fill", "font", "bold", "italic", "underline", "multiple", "shadow", "animated", "root",
}


def sid(nid: str) -> str:
    return nid + "_" if nid.lower() in RESERVED else nid


def clean(label: str) -> str:
    label = label.strip()
    if len(label) >= 2 and label[0] == label[-1] == '"':
        label = label[1:-1]
    label = re.sub(r"<br\s*/?>", "\n", label)
    return label.strip()


def q(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


class Graph:
    def __init__(self) -> None:
        self.nodes: dict[str, dict] = {}  # id -> {label, shape, parent}
        self.groups: dict[str, dict] = {}  # id -> {label, parent}
        self.edges: list[dict] = []
        self.changed: set[str] = set()
        self.warnings: list[str] = []

    def node(self, nid: str, label: str | None, shape: str | None, parent: str | None) -> None:
        if nid in self.groups:
            return
        n = self.nodes.setdefault(nid, {"label": nid, "shape": None, "parent": parent})
        if label is not None:
            n["label"] = label
            n["shape"] = shape
            n["parent"] = parent

    def path(self, nid: str) -> str:
        parts = [nid]
        parent = self.groups[nid]["parent"] if nid in self.groups else self.nodes.get(nid, {}).get("parent")
        while parent:
            parts.append(parent)
            parent = self.groups[parent]["parent"]
        return ".".join(sid(p) for p in reversed(parts))


def parse_node(text: str, pos: int) -> tuple[str, str | None, str | None, bool, int]:
    m = NODE_RE.match(text, pos)
    if not m:
        raise ValueError(text[pos:])
    nid, shape = m.group("id"), m.group("shape")
    pos = m.end()
    label = None
    if shape:
        close = CLOSE[shape]
        if text[pos:pos + 1] == '"':
            end = text.index('"', pos + 1)
            end = text.index(close, end)
        else:
            end = text.index(close, pos)
        label = clean(text[pos:end])
        pos = end + len(close)
    changed = False
    if text.startswith(":::changed", pos):
        changed, pos = True, pos + len(":::changed")
    return nid, label, shape, changed, pos


def parse(src: str) -> Graph:
    g = Graph()
    stack: list[str] = []
    for raw in src.splitlines():
        line = raw.strip()
        if not line or line.startswith(("%%", "flowchart", "graph", "classDef", "direction", "style ", "linkStyle")):
            continue
        if line == "end":
            stack.pop()
            continue
        m = re.match(r"subgraph\s+([\w-]+)\s*(?:\[(.*)\])?\s*$", line)
        if m:
            gid = m.group(1)
            g.groups[gid] = {"label": clean(m.group(2)) if m.group(2) else gid, "parent": stack[-1] if stack else None}
            stack.append(gid)
            continue
        m = re.match(r"class\s+([\w,\s-]+?)\s+changed\s*$", line)
        if m:
            g.changed.update(x.strip() for x in m.group(1).split(","))
            continue
        try:
            pos = 0
            prev = None
            while pos < len(line):
                nid, label, shape, changed, pos = parse_node(line, pos)
                g.node(nid, label, shape, stack[-1] if stack else None)
                if changed:
                    g.changed.add(nid)
                if prev is not None:
                    edge["dst"] = nid
                    g.edges.append(edge)
                if pos >= len(line):
                    break
                m = EDGE_RE.match(line, pos)
                if not m:
                    raise ValueError(line[pos:])
                op = m.group("op1") or m.group("op2")
                start = m.group("lab1") or ""
                lab = m.group("q1") if m.group("q1") is not None else (m.group("t1") or m.group("q2"))
                edge = {
                    "src": nid,
                    "label": clean(lab) if lab else "",
                    "dotted": "." in op or start == "-.",
                    "both": start == "<--" or op == "<-->",
                    "arrow": op.endswith(">"),
                    "hidden": op == "~~~",
                }
                prev = nid
                pos = m.end()
        except (ValueError, IndexError) as ex:
            g.warnings.append(f"読めない行: {raw.strip()} ({ex})")
    return g


def icon_for(label: str, shape: str | None) -> str | None:
    if "記事に記載なし" in label:
        return None
    for pat, icon in ICON_RULES:
        # 円柱(データストア)は、クラウドのサービス名に当たらなければ汎用のデータベースにする
        if shape == "[(" and icon.startswith("generic/"):
            break
        if re.search(pat, label):
            return icon
    if shape == "[(":
        return DB_ICON
    return None


def label_width(label: str) -> int:
    """アイコンの下に出る名前のおおよその幅(px)。全角は13px、半角は7px で数える"""
    longest = max(sum(13 if ord(c) > 0x2E7F else 7 for c in line) for line in label.split("\n"))
    return min(longest + 12, 220)


def to_d2(g: Graph, header: str, direction: str) -> str:
    out = [header, "...@../../../site/diagram/style", f"direction: {direction}", ""]

    def emit(parent: str | None, indent: str) -> None:
        for gid, grp in g.groups.items():
            if grp["parent"] != parent:
                continue
            cls = "changed-group" if gid in g.changed else "group"
            out.append(f"{indent}{sid(gid)}: {q(grp['label'])} {{")
            out.append(f"{indent}  class: {cls}")
            icon = icon_for(grp["label"], None)
            if icon and not icon.startswith("generic/"):
                out.append(f"{indent}  icon: {ICON_DIR}/{icon}")
            emit(gid, indent + "  ")
            out.append(f"{indent}}}")
        for nid, n in g.nodes.items():
            if n["parent"] != parent or nid in g.groups:
                continue
            label, shape = n["label"], n["shape"]
            icon = icon_for(label, shape)
            if "記事に記載なし" in label:
                attrs = ["class: unknown"]
            elif icon:
                attrs = ["class: svc-changed" if nid in g.changed else "class: svc", f"icon: {ICON_DIR}/{icon}"]
                # 名前がアイコンより横に長いと隣の名前と重なるので、名前の幅だけ場所を取る
                w = label_width(label)
                if w > 56:
                    attrs.append(f"width: {w}")
            else:
                attrs = ["class: changed" if nid in g.changed else "class: node"]
                if shape == "[(":
                    attrs.append("shape: cylinder")
                elif shape == "((":
                    attrs.append("shape: circle")
                elif shape == "{":
                    attrs.append("shape: diamond")
            out.append(f"{indent}{sid(nid)}: {q(label)} {{{'; '.join(attrs)}}}")

    emit(None, "")
    out.append("")
    for e in g.edges:
        if e["hidden"]:
            continue
        op = "<->" if e["both"] else ("->" if e["arrow"] else "--")
        cls = "unknown-edge" if e["dotted"] else "flow"
        lab = f": {q(e['label'])}" if e["label"] else ":"
        out.append(f"{g.path(e['src'])} {op} {g.path(e['dst'])}{lab} {{class: {cls}}}")
    return "\n".join(out) + "\n"


def convert(md: Path) -> list[str]:
    text = md.read_text(encoding="utf-8")
    m = re.search(r"## 構成図\n.*?```mermaid\n(.*?)```", text, re.S)
    if not m:
        return [f"{md}: 構成図の Mermaid が見つかりません"]
    g = parse(m.group(1))
    header = (
        f"# {md.parent.parent.name} {md.stem} の構成図(サイト表示用)。中身は同じフォルダの {md.name} の「構成図」と同じにする。\n"
        "# site/mermaid_to_d2.py で Mermaid から生成し、表示を確認したもの"
    )
    # 横向きで幅が広すぎる図はサイトで文字が小さくなるので縦向きにする(目安はノード数)
    direction = "down" if len(g.nodes) + len(g.groups) > 6 else "right"
    md.with_suffix(".d2").write_text(to_d2(g, header, direction), encoding="utf-8")
    return [f"{md}: {w}" for w in g.warnings]


def main() -> None:
    args = sys.argv[1:]
    if args == ["--all"]:
        targets = [p for p in sorted(ROOT.glob("services/*/snapshots/*.md")) if not p.with_suffix(".d2").exists()]
    else:
        targets = [Path(a) for a in args]
    warnings = []
    for md in targets:
        warnings += convert(md)
        print(f"生成: {md.with_suffix('.d2').relative_to(ROOT) if md.is_absolute() else md.with_suffix('.d2')}")
    for w in warnings:
        print("警告:", w, file=sys.stderr)


if __name__ == "__main__":
    main()

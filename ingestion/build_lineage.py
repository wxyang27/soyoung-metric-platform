"""Build first-pass metric lineage from normalized metrics."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SQL_KEYWORDS = {
    "select",
    "from",
    "where",
    "and",
    "or",
    "case",
    "when",
    "then",
    "else",
    "end",
    "as",
    "sum",
    "count",
    "distinct",
    "round",
    "nullif",
    "date_sub",
    "current_date",
    "left",
    "join",
    "on",
    "group",
    "by",
    "order",
    "regexp",
    "if",
}


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def read_json(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(rows)} rows -> {path.relative_to(ROOT)}")


def extract_tables(sql: str) -> list[str]:
    matches = re.findall(r"(?:from|join)\s+([a-zA-Z0-9_\.]+)", sql, flags=re.IGNORECASE)
    tables = [item.replace("soyoung_dw.", "") for item in matches]
    return sorted(set(tables))


def extract_fields(sql: str) -> list[str]:
    candidates = re.findall(r"\b[a-zA-Z_][a-zA-Z0-9_]*\b", sql)
    fields = []
    for item in candidates:
        lower = item.lower()
        if lower in SQL_KEYWORDS:
            continue
        if lower == "soyoung_dw":
            continue
        if item.isupper():
            continue
        fields.append(item)
    return sorted(set(fields))


def build_lineage(metrics: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output = []
    for metric in metrics:
        metric_id = metric.get("metric_id")
        if not metric_id:
            continue

        sql = metric.get("raw_sql") or ""
        source_tables = set(metric.get("source_tables") or [])
        source_tables.update(extract_tables(sql))
        source_tables = {table.replace("soyoung_dw.", "") for table in source_tables if table}
        if not source_tables:
            continue

        fields = extract_fields(sql)
        lineage_type = "sql_parsed" if sql else "doc_inferred"
        confidence = "high" if sql else "medium"

        for table in sorted(source_tables):
            output.append(
                {
                    "metric_id": metric_id,
                    "source_table": table,
                    "source_fields": fields,
                    "sql_template_id": metric.get("sql_template_id"),
                    "dashboard_ids": metric.get("dashboards") or [],
                    "lineage_type": lineage_type,
                    "confidence": confidence,
                    "updated_at": now_iso(),
                }
            )
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--metrics", default="metadata/metrics/metrics.normalized.json")
    parser.add_argument("--output", default="metadata/lineage/metric_lineage.lineage.json")
    args = parser.parse_args()

    metrics = read_json(ROOT / args.metrics)
    lineage = build_lineage(metrics)
    write_json(ROOT / args.output, lineage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


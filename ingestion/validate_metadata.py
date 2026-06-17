"""Validate normalized metadata and write a governance quality report."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
METADATA_DIR = ROOT / "metadata"


def read_json(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote JSON report -> {path.relative_to(ROOT)}")


def write_markdown(path: Path, payload: dict[str, Any]) -> None:
    lines = [
        "# 元数据质量校验报告",
        "",
        f"生成时间：{payload['generated_at']}",
        "",
        "## 总览",
        "",
        "| 对象 | 数量 |",
        "| --- | ---: |",
        f"| 指标/画像字段 | {payload['summary']['metrics']} |",
        f"| 数据源表 | {payload['summary']['data_sources']} |",
        f"| 看板指标 | {payload['summary']['dashboard_metrics']} |",
        f"| 血缘关系 | {payload['summary']['lineage']} |",
        "",
        "## 问题统计",
        "",
        "| 问题类型 | 数量 |",
        "| --- | ---: |",
    ]
    for key, value in payload["issue_counts"].items():
        lines.append(f"| {key} | {value} |")
    lines.extend(["", "## 样例问题", ""])
    for issue in payload["issues"][:80]:
        lines.append(f"- `{issue['severity']}` {issue['type']}：{issue['message']}")
    if len(payload["issues"]) > 80:
        lines.append(f"- 仅展示前 80 条，完整问题见 JSON 报告。")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote Markdown report -> {path.relative_to(ROOT)}")


def add_issue(issues: list[dict[str, Any]], issue_type: str, message: str, severity: str = "warning") -> None:
    issues.append({"type": issue_type, "message": message, "severity": severity})


def validate_metrics(metrics: list[dict[str, Any]], source_tables: set[str], lineage_metric_ids: set[str]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    ids = [row.get("metric_id") for row in metrics if row.get("metric_id")]
    duplicate_ids = [metric_id for metric_id, count in Counter(ids).items() if count > 1]
    for metric_id in duplicate_ids:
        add_issue(issues, "duplicate_metric_id", f"指标 ID 重复：{metric_id}", "error")

    for metric in metrics:
        metric_id = metric.get("metric_id")
        metric_name = metric.get("metric_name")
        if not metric_id:
            add_issue(issues, "missing_metric_id", f"指标缺少 metric_id：{metric_name}", "error")
            continue
        if not metric_name:
            add_issue(issues, "missing_metric_name", f"{metric_id} 缺少指标名称", "error")
        if not metric.get("definition"):
            add_issue(issues, "missing_definition", f"{metric_id} {metric_name} 缺少指标定义")
        if not metric.get("source_tables"):
            add_issue(issues, "missing_source_table", f"{metric_id} {metric_name} 缺少来源表")
        for table in metric.get("source_tables") or []:
            if table and table not in source_tables:
                add_issue(issues, "source_table_not_found", f"{metric_id} 来源表未出现在数据源地图：{table}")
        if metric.get("metric_type") in {"atomic", "derived", "composite"} and not metric.get("raw_sql"):
            add_issue(issues, "missing_sql", f"{metric_id} {metric_name} 缺少 SQL")
        if metric_id not in lineage_metric_ids:
            add_issue(issues, "missing_lineage", f"{metric_id} {metric_name} 未生成血缘")
    return issues


def validate_dashboard_metrics(dashboard_metrics: list[dict[str, Any]]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    for row in dashboard_metrics:
        metric_name = row.get("metric_name")
        dashboard_name = row.get("dashboard_name")
        if not row.get("matched_metric_id"):
            add_issue(issues, "unmapped_dashboard_metric", f"{dashboard_name} / {metric_name} 未绑定标准指标")
        if not row.get("owner"):
            add_issue(issues, "missing_dashboard_owner", f"{dashboard_name} / {metric_name} 缺少看板负责人")
    return issues


def validate_data_sources(data_sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    for source in data_sources:
        table_name = source.get("table_name")
        if source.get("is_certified") and not source.get("owner"):
            add_issue(issues, "missing_core_table_owner", f"核心认证表缺少 Owner：{table_name}")
        if source.get("usage_source") == "name_inference" and source.get("recommendation_level") == "preferred":
            add_issue(issues, "preferred_table_inferred_usage", f"推荐表用途来自命名推断，需人工确认：{table_name}")
    return issues


def build_report() -> dict[str, Any]:
    metrics = read_json(METADATA_DIR / "metrics" / "metrics.normalized.json")
    data_sources = read_json(METADATA_DIR / "data_sources" / "data_sources.normalized.json")
    dashboard_metrics = read_json(METADATA_DIR / "dashboards" / "dashboard_metrics.normalized.json")
    lineage = read_json(METADATA_DIR / "lineage" / "metric_lineage.lineage.json")

    source_tables = {row.get("table_name") for row in data_sources if row.get("table_name")}
    lineage_metric_ids = {row.get("metric_id") for row in lineage if row.get("metric_id")}

    issues: list[dict[str, Any]] = []
    issues.extend(validate_metrics(metrics, source_tables, lineage_metric_ids))
    issues.extend(validate_data_sources(data_sources))
    issues.extend(validate_dashboard_metrics(dashboard_metrics))

    return {
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "summary": {
            "metrics": len(metrics),
            "data_sources": len(data_sources),
            "dashboard_metrics": len(dashboard_metrics),
            "lineage": len(lineage),
        },
        "issue_counts": dict(Counter(issue["type"] for issue in issues)),
        "issues": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json-output", default="metadata/reports/metadata_quality_report.json")
    parser.add_argument("--md-output", default="docs/operations/metadata_quality_report.md")
    args = parser.parse_args()

    report = build_report()
    write_json(ROOT / args.json_output, report)
    write_markdown(ROOT / args.md_output, report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


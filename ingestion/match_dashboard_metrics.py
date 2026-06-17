"""Suggest standard metric mappings for dashboard metrics."""

from __future__ import annotations

import argparse
import json
import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
METADATA_DIR = ROOT / "metadata"


STOP_WORDS = {
    "整体",
    "总",
    "连锁业务",
    "连锁",
    "目标",
    "时间进度",
    "达成率",
    "占比",
    "环比",
    "同比",
    "本月",
    "当日",
}


def read_json(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(rows)} rows -> {path.relative_to(ROOT)}")


def normalize_name(value: Any) -> str:
    text = str(value or "").lower()
    text = re.sub(r"[\s_\-/（）()【】\[\]×x]+", "", text)
    for word in STOP_WORDS:
        text = text.replace(word.lower(), "")
    return text


def score_pair(dashboard: dict[str, Any], metric: dict[str, Any]) -> float:
    dash_name = normalize_name(dashboard.get("metric_name"))
    metric_name = normalize_name(metric.get("metric_name"))
    if not dash_name or not metric_name:
        return 0.0
    if dash_name == metric_name:
        return 1.0
    if dash_name in metric_name or metric_name in dash_name:
        return 0.9

    name_score = SequenceMatcher(None, dash_name, metric_name).ratio()
    dash_def = normalize_name(dashboard.get("metric_definition"))
    metric_def = normalize_name(metric.get("definition"))
    def_score = SequenceMatcher(None, dash_def, metric_def).ratio() if dash_def and metric_def else 0.0
    return max(name_score, def_score * 0.85)


def confidence(score: float) -> str:
    if score >= 0.98:
        return "exact"
    if score >= 0.86:
        return "high"
    if score >= 0.72:
        return "medium"
    if score >= 0.58:
        return "low"
    return "none"


def governance_status(match_confidence: str, matched_metric_id: str | None) -> str:
    if matched_metric_id and match_confidence in {"exact", "high"}:
        return "mapped"
    if match_confidence in {"medium", "low"}:
        return "pending"
    return "needs_new_metric"


def match_dashboards(limit_candidates: int = 3) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    metrics = [
        row
        for row in read_json(METADATA_DIR / "metrics" / "metrics.normalized.json")
        if row.get("metric_type") in {"atomic", "derived", "composite"}
    ]
    dashboards = read_json(METADATA_DIR / "dashboards" / "dashboard_metrics.normalized.json")

    enriched = []
    suggestions = []
    for dashboard in dashboards:
        ranked = sorted(
            (
                {
                    "metric_id": metric.get("metric_id"),
                    "metric_name": metric.get("metric_name"),
                    "score": round(score_pair(dashboard, metric), 4),
                }
                for metric in metrics
            ),
            key=lambda item: item["score"],
            reverse=True,
        )
        candidates = [item for item in ranked[:limit_candidates] if item["score"] >= 0.58]
        top = candidates[0] if candidates else None
        match_confidence = confidence(top["score"]) if top else "none"
        matched_metric_id = dashboard.get("matched_metric_id")
        if not matched_metric_id and top and match_confidence in {"exact", "high"}:
            matched_metric_id = top["metric_id"]

        enriched_row = {
            **dashboard,
            "matched_metric_id": matched_metric_id,
            "match_confidence": confidence(top["score"]) if top else "none",
            "governance_status": governance_status(match_confidence, matched_metric_id),
            "match_candidates": candidates,
        }
        enriched.append(enriched_row)
        if candidates:
            suggestions.append(
                {
                    "dashboard_name": dashboard.get("dashboard_name"),
                    "dashboard_module": dashboard.get("dashboard_module"),
                    "dashboard_metric_name": dashboard.get("metric_name"),
                    "candidates": candidates,
                }
            )
    return enriched, suggestions


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="metadata/dashboards/dashboard_metrics.matched.json")
    parser.add_argument("--suggestions-output", default="metadata/dashboards/dashboard_metric_match_suggestions.json")
    args = parser.parse_args()

    enriched, suggestions = match_dashboards()
    write_json(ROOT / args.output, enriched)
    write_json(ROOT / args.suggestions_output, suggestions)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


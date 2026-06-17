"""Normalize raw Feishu metadata into platform-friendly JSON files."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]


CORE_TABLES = {
    "dm_opt_qy_user_execution_record_all_d",
    "dm_opt_qy_order_info_all_d",
    "dwd_ord_order_qzy_fact_all_d",
    "dwd_ord_order_qy_execution_record_all_d",
    "dwd_ord_order_qy_execution_record_detail_all_d",
    "dws_opt_qy_ord_execution_topic_all_d",
    "dws_opt_qy_ord_order_topic_all_d",
    "dws_opt_qy_core_summary_all_d",
    "dws_opt_qy_tenant_topic_d",
    "dim_qy_tenant_info_all_d",
    "dim_qy_sku_market_temp_all",
    "dim_opt_qy_item_product_all_d",
    "dim_product_info",
    "dws_inp_private_user_union_id_topic_d",
    "dwd_inp_private_user_fact_all_d",
    "dws_qy_sc_ware_stock_stats_all_d",
    "dm_ware_tenant_stock_stats_all_d",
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


def split_tables(value: Any) -> list[str]:
    if not value:
        return []
    text = str(value).strip()
    if not text:
        return []
    parts = re.split(r"[,，\n/]+", text)
    cleaned = []
    for part in parts:
        table = part.strip().replace("soyoung_dw.", "")
        if table:
            cleaned.append(table)
    return sorted(set(cleaned))


def normalize_metric_type(metric_id: str, raw_type: str | None = None) -> str:
    if metric_id.startswith("A"):
        return "atomic"
    if metric_id.startswith("D"):
        if raw_type and "复合" in raw_type:
            return "composite"
        return "derived"
    if metric_id.startswith("U"):
        return "profile_field"
    return "derived"


def normalize_atomic_metrics(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output = []
    for row in rows:
        metric_id = str(row.get("指标ID") or "").strip()
        if not metric_id:
            continue
        output.append(
            {
                "metric_id": metric_id,
                "metric_name": row.get("指标名称"),
                "metric_name_en": row.get("指标英文名"),
                "metric_type": "atomic",
                "business_domain": row.get("业务域"),
                "definition": row.get("指标定义") or "",
                "calculation_logic": row.get("计算逻辑"),
                "unit": row.get("单位"),
                "data_type": row.get("数据类型"),
                "source_tables": split_tables(row.get("数据源表")),
                "dimensions": [],
                "sql_template_id": None,
                "raw_sql": row.get("SQL代码"),
                "dashboards": [],
                "owner": None,
                "status": "published",
                "version": "0.1.0",
                "updated_at": now_iso(),
                "notes": row.get("备注"),
            }
        )
    return output


def normalize_derived_metrics(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output = []
    for row in rows:
        metric_id = str(row.get("指标ID") or "").strip()
        if not metric_id:
            continue
        dashboards = [
            item.strip()
            for item in re.split(r"[,，]", str(row.get("所属看板") or ""))
            if item.strip()
        ]
        output.append(
            {
                "metric_id": metric_id,
                "metric_name": row.get("指标名称"),
                "metric_name_en": None,
                "metric_type": normalize_metric_type(metric_id, row.get("指标类型")),
                "business_domain": row.get("对应原子指标"),
                "definition": row.get("指标定义") or "",
                "calculation_logic": row.get("计算公式/逻辑"),
                "unit": None,
                "data_type": None,
                "source_tables": split_tables(row.get("数据源表")),
                "dimensions": [row.get("维度切片")] if row.get("维度切片") else [],
                "sql_template_id": None,
                "raw_sql": row.get("SQL代码"),
                "dashboards": dashboards,
                "owner": None,
                "status": "published",
                "version": "0.1.0",
                "updated_at": now_iso(),
                "notes": row.get("备注"),
            }
        )
    return output


def normalize_profile_fields(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output = []
    for row in rows:
        field_id = str(row.get("字段ID") or "").strip()
        if not field_id:
            continue
        output.append(
            {
                "metric_id": field_id,
                "metric_name": row.get("字段名称"),
                "metric_name_en": None,
                "metric_type": "profile_field",
                "business_domain": row.get("业务板块"),
                "definition": row.get("字段定义") or "",
                "calculation_logic": row.get("子分类"),
                "unit": None,
                "data_type": row.get("数据类型"),
                "source_tables": split_tables(row.get("数据源表")),
                "dimensions": [row.get("数据粒度")] if row.get("数据粒度") else [],
                "sql_template_id": None,
                "raw_sql": row.get("SQL代码"),
                "dashboards": [],
                "owner": None,
                "status": "published",
                "version": "0.1.0",
                "updated_at": now_iso(),
                "notes": row.get("备注"),
            }
        )
    return output


def normalize_dimensions(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output = []
    for row in rows:
        dimension_id = str(row.get("维度ID") or "").strip()
        if not dimension_id:
            continue
        output.append(
            {
                "dimension_id": dimension_id,
                "dimension_name": row.get("维度名称"),
                "dimension_name_en": row.get("维度英文名"),
                "description": row.get("维度说明"),
                "value_range": row.get("取值范围"),
                "field_name": row.get("对应字段") or "",
                "source_table": row.get("所属数据源"),
                "affected_metrics": row.get("影响指标范围"),
                "owner": None,
                "status": "published",
            }
        )
    return output


def recommendation_level(layer_code: str, table_name: str) -> str:
    table = table_name.replace("soyoung_dw.", "")
    if table in CORE_TABLES:
        return "preferred"
    if layer_code in {"DM", "DWS", "DIM"}:
        return "normal"
    if layer_code in {"ODS", "DB", "TMP"}:
        return "cautious"
    return "normal"


def normalize_data_sources(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output = []
    for row in rows:
        table_name = str(row.get("表名") or "").strip()
        if not table_name:
            continue
        short_table = table_name.replace("soyoung_dw.", "")
        layer_code = str(row.get("层级代码") or "").strip()
        usage_source = row.get("用途来源")
        if usage_source == "表注释":
            usage_source_code = "table_comment"
        elif usage_source == "命名推断":
            usage_source_code = "name_inference"
        else:
            usage_source_code = None
        is_certified = short_table in CORE_TABLES
        output.append(
            {
                "project": row.get("项目") or "soyoung_dw",
                "table_name": short_table,
                "layer_code": layer_code,
                "layer_name": row.get("层级名称"),
                "subject": row.get("主题") or "其他/待识别",
                "sub_prefix": row.get("二级前缀"),
                "grain": row.get("粒度"),
                "usage": row.get("用途"),
                "usage_source": usage_source_code,
                "table_comment": row.get("表注释"),
                "table_type": row.get("表类型"),
                "owner": row.get("Owner"),
                "created_at": row.get("创建时间"),
                "last_modified_at": row.get("最近数据修改时间"),
                "is_certified": is_certified,
                "recommendation_level": recommendation_level(layer_code, short_table),
                "trust_level": "certified" if is_certified else ("documented" if usage_source_code == "table_comment" else "inferred"),
                "notes": None,
            }
        )
    return output


def normalize_dashboard_metrics(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output = []
    for row in rows:
        metric_name = str(row.get("指标名称") or "").strip()
        if not metric_name:
            continue
        matched_metric_id = row.get("匹配指标ID")
        is_in_dictionary = row.get("是否在指标字典")
        output.append(
            {
                "dashboard_name": row.get("所属看板") or "",
                "dashboard_module": row.get("看板模块"),
                "dashboard_url": row.get("看板链接"),
                "metric_name": metric_name,
                "metric_definition": row.get("指标定义"),
                "owner": row.get("看板问题负责人"),
                "is_in_dictionary": True if is_in_dictionary == "是" else False if is_in_dictionary == "否" else None,
                "matched_metric_id": matched_metric_id,
                "match_confidence": "exact" if matched_metric_id else "none",
                "governance_status": "mapped" if matched_metric_id else "pending",
                "updated_at": now_iso(),
            }
        )
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", default="metadata", help="Directory containing *.raw.json files.")
    args = parser.parse_args()

    metadata_dir = ROOT / args.raw_dir
    atomic = normalize_atomic_metrics(read_json(metadata_dir / "metrics" / "atomic_metrics.raw.json"))
    derived = normalize_derived_metrics(read_json(metadata_dir / "metrics" / "derived_metrics.raw.json"))
    profile = normalize_profile_fields(read_json(metadata_dir / "metrics" / "profile_fields.raw.json"))
    dimensions = normalize_dimensions(read_json(metadata_dir / "dimensions" / "dimensions.raw.json"))
    core_sources = normalize_data_sources(read_json(metadata_dir / "data_sources" / "core_sources.raw.json"))
    warehouse_sources = normalize_data_sources(read_json(metadata_dir / "data_sources" / "warehouse_tables.raw.json"))
    dashboards = normalize_dashboard_metrics(read_json(metadata_dir / "dashboards" / "dashboard_metrics.raw.json"))

    all_metrics = atomic + derived + profile
    sources_by_table = {row["table_name"]: row for row in warehouse_sources}
    for row in core_sources:
        sources_by_table[row["table_name"]] = {**sources_by_table.get(row["table_name"], {}), **row, "is_certified": True, "recommendation_level": "preferred", "trust_level": "certified"}

    write_json(metadata_dir / "metrics" / "metrics.normalized.json", all_metrics)
    write_json(metadata_dir / "dimensions" / "dimensions.normalized.json", dimensions)
    write_json(metadata_dir / "data_sources" / "data_sources.normalized.json", list(sources_by_table.values()))
    write_json(metadata_dir / "dashboards" / "dashboard_metrics.normalized.json", dashboards)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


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
    "dm_opt_qy_area_tenant_resource_stats_all_d",
    "dm_opt_qy_device_exe_stat_all_d",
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


SUPPLEMENTAL_METRICS: list[dict[str, Any]] = [
    {
        "metric_id": "D133",
        "metric_name": "床位饱和度",
        "metric_name_en": "bed_saturation_rate",
        "metric_type": "composite",
        "business_domain": "资源饱和度",
        "definition": "统计周期内，实际核销服务点占床位理论最大产能的比例；床位最大产能按 1 张床 1 天最多承接 10 个服务点计算。",
        "calculation_logic": "实际核销服务点 ÷ 床位最大产能；床位最大产能 = 床位数 × 10 × 统计天数。例：10 张床、实际核销 80 个服务点，床位饱和度 = 80 ÷ (10 × 10) = 80%。",
        "unit": "%",
        "data_type": "DECIMAL",
        "source_tables": [
            "dm_opt_qy_area_tenant_resource_stats_all_d",
            "dm_opt_qy_user_execution_record_all_d",
            "dws_opt_qy_tenant_topic_d",
            "dim_qy_tenant_info_all_d",
        ],
        "dimensions": ["统计日期", "门店", "大区", "城市"],
        "sql_template_id": None,
        "raw_sql": """SELECT
    tenant_id,
    SUM(verify_service_points) / NULLIF(SUM(bed_cnt * 10), 0) AS bed_saturation_rate
FROM soyoung_dw.dm_opt_qy_area_tenant_resource_stats_all_d
WHERE biz_date BETWEEN '${start_date}' AND '${end_date}'
GROUP BY tenant_id;""",
        "dashboards": [],
        "owner": "@蕉太狼（曾令红）",
        "status": "published",
        "version": "0.1.0",
        "updated_at": None,
        "notes": "参考 SQL 中 verify_service_points、bed_cnt、biz_date 为标准语义字段名；落库前需按真实数仓字段名确认映射。",
    },
    {
        "metric_id": "D134",
        "metric_name": "医生饱和度",
        "metric_name_en": "doctor_saturation_rate",
        "metric_type": "composite",
        "business_domain": "资源饱和度",
        "definition": "统计周期内，实际核销服务点占医生理论最大服务能力的比例；1 名出勤医生 1 天满负荷按 12 个服务点计算。",
        "calculation_logic": "实际核销服务点 ÷ (出勤医生总人次 × 12)。例：5 月实际核销 1500 个服务点，5 月出勤医生合计 150 人次，医生饱和度 = 1500 ÷ (150 × 12) = 83.33%。",
        "unit": "%",
        "data_type": "DECIMAL",
        "source_tables": [
            "dm_opt_qy_area_tenant_resource_stats_all_d",
            "dm_opt_qy_user_execution_record_all_d",
            "dws_inp_qy_staff_topic_all_d",
            "dwd_opt_qy_crm_admin_schedule_all_d",
        ],
        "dimensions": ["统计日期", "门店", "大区", "城市", "医生"],
        "sql_template_id": None,
        "raw_sql": """SELECT
    tenant_id,
    SUM(verify_service_points) / NULLIF(SUM(attendance_doctor_cnt * 12), 0) AS doctor_saturation_rate
FROM soyoung_dw.dm_opt_qy_area_tenant_resource_stats_all_d
WHERE biz_date BETWEEN '${start_date}' AND '${end_date}'
GROUP BY tenant_id;""",
        "dashboards": [],
        "owner": "@蕉太狼（曾令红）",
        "status": "published",
        "version": "0.1.0",
        "updated_at": None,
        "notes": "出勤医生总人次按门店-日期医生出勤人数累加；参考 SQL 字段需与真实排班/资源统计表字段确认。",
    },
    {
        "metric_id": "D135",
        "metric_name": "设备利用率",
        "metric_name_en": "device_utilization_rate",
        "metric_type": "composite",
        "business_domain": "资源饱和度",
        "definition": "统计周期内，设备理论使用时长占设备理论在店可用时长的比例。",
        "calculation_logic": "设备理论使用时长 ÷ 设备理论在店时长；分子 = 设备核销服务点数 × 每个服务点理论耗时；分母 = 营业总时长 - 调拨空档 - 固定预留时间。例：10 个服务点 × 0.5 小时 ÷ 8 小时 = 62.5%。",
        "unit": "%",
        "data_type": "DECIMAL",
        "source_tables": [
            "dm_opt_qy_device_exe_stat_all_d",
            "dim_opt_qy_store_device_all_d",
            "dim_opt_qy_sku_device_mapping_temp",
            "dim_opt_qy_execution_device_mapping_temp",
        ],
        "dimensions": ["统计日期", "门店", "设备", "品项"],
        "sql_template_id": None,
        "raw_sql": """SELECT
    tenant_id,
    device_id,
    SUM(device_verify_service_points * theoretical_hours_per_point)
        / NULLIF(SUM(business_hours - transfer_gap_hours - fixed_buffer_hours), 0) AS device_utilization_rate
FROM soyoung_dw.dm_opt_qy_device_exe_stat_all_d
WHERE biz_date BETWEEN '${start_date}' AND '${end_date}'
GROUP BY tenant_id, device_id;""",
        "dashboards": [],
        "owner": "@蕉太狼（曾令红）",
        "status": "published",
        "version": "0.1.0",
        "updated_at": None,
        "notes": "单服务点理论耗时、调拨空档、固定预留时间建议沉淀为设备配置；参考 SQL 字段需按真实数仓字段名确认。",
    },
]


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


def supplemental_metrics() -> list[dict[str, Any]]:
    updated_at = now_iso()
    return [{**row, "updated_at": updated_at} for row in SUPPLEMENTAL_METRICS]


def merge_metrics(base_metrics: list[dict[str, Any]], override_metrics: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_id = {row["metric_id"]: row for row in base_metrics if row.get("metric_id")}
    ordered_ids = [row["metric_id"] for row in base_metrics if row.get("metric_id")]
    for row in override_metrics:
        metric_id = row["metric_id"]
        if metric_id not in by_id:
            ordered_ids.append(metric_id)
        by_id[metric_id] = {**by_id.get(metric_id, {}), **row}
    return [by_id[metric_id] for metric_id in ordered_ids]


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

    all_metrics = merge_metrics(atomic + derived + profile, supplemental_metrics())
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

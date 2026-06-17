from __future__ import annotations

import json
from functools import cached_property
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
METADATA_DIR = ROOT / "metadata"


BUSINESS_CHAINS = [
    {
        "chain_id": "payment",
        "chain_name": "支付链路",
        "description": "支付订单从 DWD 明细到 DWS 主题汇总，再到 DM 支付宽表。",
        "tables": [
            "dwd_ord_order_qzy_fact_all_d",
            "dws_opt_qy_ord_order_topic_all_d",
            "dm_opt_qy_order_info_all_d",
        ],
    },
    {
        "chain_id": "verify",
        "chain_name": "核销链路",
        "description": "核销主记录、核销明细、核销主题表和核销主题宽表构成经营分析主链路。",
        "tables": [
            "dwd_ord_order_qy_execution_record_all_d",
            "dwd_ord_order_qy_execution_record_detail_all_d",
            "dws_opt_qy_ord_execution_topic_all_d",
            "dm_opt_qy_user_execution_record_all_d",
        ],
    },
    {
        "chain_id": "product",
        "chain_name": "品项链路",
        "description": "商分线下维护品项/赛道，结合商品基础信息解决品项口径统一。",
        "tables": [
            "dim_qy_sku_market_temp_all",
            "dim_opt_qy_item_product_all_d",
            "dim_product_info",
        ],
    },
    {
        "chain_id": "store",
        "chain_name": "门店链路",
        "description": "门店维表和门店主题宽表支撑门店、城市、大区下钻。",
        "tables": [
            "dim_qy_tenant_info_all_d",
            "dws_opt_qy_tenant_topic_d",
        ],
    },
    {
        "chain_id": "private",
        "chain_name": "私域链路",
        "description": "私域加 C/加群明细与 union_id 粒度主题汇总支撑私域转化分析。",
        "tables": [
            "dwd_inp_private_user_fact_all_d",
            "dws_inp_private_user_union_id_topic_d",
            "dm_inp_private_user_addc_fact_all_d",
            "dm_inp_private_user_interact_summary_all_d",
        ],
    },
    {
        "chain_id": "supply_chain",
        "chain_name": "供应链链路",
        "description": "资产库产品、出入库、进销存、高价值资产和门店 x 产品分析。",
        "tables": [
            "dim_qy_sc_warehouse_product_info_all_d",
            "dwd_qy_sc_product_entry_exit_detail_all_d",
            "dws_qy_sc_financial_pss_stats_all_d",
            "dws_qy_sc_ware_stock_stats_all_d",
            "dm_ware_tenant_stock_stats_all_d",
        ],
    },
]


def read_json(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def match_text(row: dict[str, Any], q: str | None, fields: list[str]) -> bool:
    if not q:
        return True
    query = q.lower()
    return any(query in str(row.get(field, "")).lower() for field in fields)


class MetadataRepository:
    @cached_property
    def metrics(self) -> list[dict[str, Any]]:
        return read_json(METADATA_DIR / "metrics" / "metrics.normalized.json")

    @cached_property
    def data_sources(self) -> list[dict[str, Any]]:
        return read_json(METADATA_DIR / "data_sources" / "data_sources.normalized.json")

    @cached_property
    def dashboard_metrics(self) -> list[dict[str, Any]]:
        matched_path = METADATA_DIR / "dashboards" / "dashboard_metrics.matched.json"
        if matched_path.exists():
            return read_json(matched_path)
        return read_json(METADATA_DIR / "dashboards" / "dashboard_metrics.normalized.json")

    @cached_property
    def lineage(self) -> list[dict[str, Any]]:
        return read_json(METADATA_DIR / "lineage" / "metric_lineage.lineage.json")

    @cached_property
    def quality_report(self) -> dict[str, Any]:
        path = METADATA_DIR / "reports" / "metadata_quality_report.json"
        if not path.exists():
            return {}
        return json.loads(path.read_text(encoding="utf-8"))

    def search_metrics(self, q: str | None, metric_type: str | None, limit: int) -> list[dict[str, Any]]:
        rows = [
            row
            for row in self.metrics
            if (not metric_type or row.get("metric_type") == metric_type)
            and match_text(row, q, ["metric_id", "metric_name", "business_domain", "definition"])
        ]
        return rows[:limit]

    def get_metric(self, metric_id: str) -> dict[str, Any] | None:
        return next((row for row in self.metrics if row.get("metric_id") == metric_id), None)

    def search_data_sources(
        self,
        q: str | None,
        subject: str | None,
        certified: bool | None,
        limit: int,
    ) -> list[dict[str, Any]]:
        rows = [
            row
            for row in self.data_sources
            if (subject is None or row.get("subject") == subject)
            and (certified is None or bool(row.get("is_certified")) == certified)
            and match_text(row, q, ["table_name", "subject", "usage", "owner"])
        ]
        preferred = sorted(rows, key=lambda item: (not item.get("is_certified"), item.get("table_name", "")))
        return preferred[:limit]

    def get_data_source(self, table_name: str) -> dict[str, Any] | None:
        short_name = table_name.replace("soyoung_dw.", "")
        return next((row for row in self.data_sources if row.get("table_name") == short_name), None)

    def search_dashboard_metrics(self, q: str | None, status: str | None, limit: int) -> list[dict[str, Any]]:
        rows = [
            row
            for row in self.dashboard_metrics
            if (not status or row.get("governance_status") == status)
            and match_text(row, q, ["dashboard_name", "dashboard_module", "metric_name", "metric_definition"])
        ]
        return rows[:limit]

    def get_metric_lineage(self, metric_id: str) -> list[dict[str, Any]]:
        return [row for row in self.lineage if row.get("metric_id") == metric_id]

    def get_metrics_by_table(self, table_name: str) -> list[dict[str, Any]]:
        short_name = table_name.replace("soyoung_dw.", "")
        metric_ids = {
            row.get("metric_id")
            for row in self.lineage
            if row.get("source_table") == short_name
        }
        return [row for row in self.metrics if row.get("metric_id") in metric_ids]

    def get_metric_dashboards(self, metric: dict[str, Any]) -> list[dict[str, Any]]:
        metric_id = metric.get("metric_id")
        dashboard_names = set(metric.get("dashboards") or [])
        return [
            row
            for row in self.dashboard_metrics
            if row.get("matched_metric_id") == metric_id or row.get("dashboard_name") in dashboard_names
        ]

    def get_related_metrics(self, metric: dict[str, Any], limit: int = 12) -> list[dict[str, Any]]:
        metric_id = metric.get("metric_id")
        source_tables = set(metric.get("source_tables") or [])
        dimensions = set(metric.get("dimensions") or [])
        business_domain = metric.get("business_domain")
        related = []
        for row in self.metrics:
            if row.get("metric_id") == metric_id:
                continue
            score = 0
            if business_domain and row.get("business_domain") == business_domain:
                score += 2
            if source_tables.intersection(set(row.get("source_tables") or [])):
                score += 2
            if dimensions.intersection(set(row.get("dimensions") or [])):
                score += 1
            if score:
                related.append((score, row))
        related.sort(key=lambda item: (-item[0], item[1].get("metric_id", "")))
        return [row for _, row in related[:limit]]

    def list_business_chains(self) -> list[dict[str, Any]]:
        return [
            {
                **chain,
                "table_count": len(chain["tables"]),
                "certified_count": sum(1 for table in chain["tables"] if self.get_data_source(table) and self.get_data_source(table).get("is_certified")),
            }
            for chain in BUSINESS_CHAINS
        ]

    def get_business_chain(self, chain_id: str) -> dict[str, Any] | None:
        chain = next((item for item in BUSINESS_CHAINS if item["chain_id"] == chain_id), None)
        if not chain:
            return None
        tables = []
        for table in chain["tables"]:
            source = self.get_data_source(table)
            metrics = self.get_metrics_by_table(table)
            tables.append(
                {
                    "table_name": table,
                    "data_source": source,
                    "metrics": metrics[:20],
                    "metric_count": len(metrics),
                }
            )
        return {**chain, "tables_detail": tables}

    def data_source_summary(self) -> dict[str, Any]:
        subjects: dict[str, int] = {}
        layers: dict[str, int] = {}
        for row in self.data_sources:
            subjects[row.get("subject") or "其他/待识别"] = subjects.get(row.get("subject") or "其他/待识别", 0) + 1
            layers[row.get("layer_code") or "OTHER"] = layers.get(row.get("layer_code") or "OTHER", 0) + 1
        return {
            "total": len(self.data_sources),
            "certified": sum(1 for row in self.data_sources if row.get("is_certified")),
            "subjects": dict(sorted(subjects.items(), key=lambda item: item[1], reverse=True)[:30]),
            "layers": dict(sorted(layers.items(), key=lambda item: item[0])),
        }

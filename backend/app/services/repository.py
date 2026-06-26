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


METRIC_DICTIONARY_DOCS = {
    "atomic": {
        "name": "【经管中心】一文掌握连锁指标字典！- 原子指标字典",
        "url": "https://soyoung.feishu.cn/sheets/AxgVsItPmhqjwatTKjLctxeAnsp?sheet=2GzqSC",
        "type": "metric_dictionary",
    },
    "derived": {
        "name": "【经管中心】一文掌握连锁指标字典！- 衍生指标字典",
        "url": "https://soyoung.feishu.cn/sheets/AxgVsItPmhqjwatTKjLctxeAnsp?sheet=3ZQiZu",
        "type": "metric_dictionary",
    },
    "profile_field": {
        "name": "【经管中心】一文掌握连锁指标字典！- 用户画像字段",
        "url": "https://soyoung.feishu.cn/sheets/AxgVsItPmhqjwatTKjLctxeAnsp?sheet=4ZpTbF",
        "type": "metric_dictionary",
    },
}

DASHBOARD_MAPPING_DOC = {
    "name": "【经管中心】一文掌握连锁指标字典！- 看板指标映射",
    "url": "https://soyoung.feishu.cn/sheets/AxgVsItPmhqjwatTKjLctxeAnsp?sheet=7CFNcc",
    "type": "dashboard_mapping",
}

TAG_DEFINITION_DOC = {
    "name": "氧气标签-内部沟通 - 标签汇总",
    "url": "https://soyoung.feishu.cn/sheets/shtcnoY0pwyXn6cTyNVjPbEUutD?sheet=THGqDP",
    "type": "tag_definition",
}

TABLE_RECOMMENDATION_RULES = [
    {
        "keywords": ["核销", "履约", "服务点", "客单价"],
        "tables": ["dm_opt_qy_user_execution_record_all_d", "dws_opt_qy_ord_execution_topic_all_d"],
        "reason": "核销分析优先使用 DM 核销主题宽表；需要主题汇总时再看 DWS，追单条明细时下钻 DWD。",
    },
    {
        "keywords": ["支付", "gmv", "订单", "开单"],
        "tables": ["dm_opt_qy_order_info_all_d", "dws_opt_qy_ord_order_topic_all_d"],
        "reason": "支付和订单专题优先使用 DM 支付主题宽表；缺状态或追明细时回到订单事实表。",
    },
    {
        "keywords": ["门店", "大区", "城市", "经营", "达成"],
        "tables": ["dws_opt_qy_core_summary_all_d", "dws_opt_qy_tenant_topic_d", "dim_qy_tenant_info_all_d"],
        "reason": "门店经营分析优先使用核心经营汇总和门店主题宽表，门店属性用 DIM 维表补充。",
    },
    {
        "keywords": ["用户", "新客", "老客", "复购", "生命周期"],
        "tables": ["dm_opt_qy_user_summary_info_all_d", "dim_user_qy_crm_customer_info_all_d"],
        "reason": "用户分层、新老客和复购分析优先使用用户主题宽表，客户基础属性用客户维表补充。",
    },
    {
        "keywords": ["品项", "产品", "赛道", "商品"],
        "tables": ["dim_opt_qy_item_product_all_d", "dim_product_info", "dim_qy_sku_market_temp_all"],
        "reason": "品项和赛道分析优先使用标准品项/商品维表，解决产品口径和分类统一。",
    },
    {
        "keywords": ["预约", "到访", "咨询", "治疗", "等待", "等待时长", "接诊时长", "治疗时长"],
        "tables": ["dwd_opt_qy_reserve_all_d", "dm_opt_qy_visit_record_all_d", "dws_opt_qy_tenant_topic_d"],
        "reason": "履约效率优先使用到访时长宽表和门店主题表；预约链路按需下钻预约明细。",
    },
    {
        "keywords": ["员工", "咨询师", "医生", "护士", "产能", "排班"],
        "tables": ["dws_inp_qy_staff_topic_all_d", "dwd_inp_qy_crm_admin_user_all_d"],
        "reason": "员工绩效和产能看板优先使用员工主题表，角色和组织归属回到员工信息表统一。",
    },
    {
        "keywords": ["床位", "床位饱和度", "医生饱和度", "出勤医生", "医生理论最大产能"],
        "tables": [
            "dm_opt_qy_area_tenant_resource_stats_all_d",
            "dws_inp_qy_staff_topic_all_d",
            "dwd_opt_qy_crm_admin_schedule_all_d",
            "dm_opt_qy_user_execution_record_all_d",
            "dws_opt_qy_tenant_topic_d",
        ],
        "reason": "床位/医生饱和度优先使用门店/大区资源饱和度 DM 表；医生出勤用员工主题/排班表复核，核销明细只用于分子下钻。",
    },
    {
        "keywords": ["设备利用率", "设备", "理论时长", "调拨空档", "固定预留时间"],
        "tables": [
            "dm_opt_qy_device_exe_stat_all_d",
            "dim_opt_qy_store_device_all_d",
            "dim_opt_qy_sku_device_mapping_temp",
            "dim_opt_qy_execution_device_mapping_temp",
            "dm_opt_qy_area_tenant_resource_stats_all_d",
        ],
        "reason": "设备利用率优先使用设备执行统计 DM 表；设备在店、品项映射和理论耗时配置用设备维表/映射表复核。",
    },
    {
        "keywords": ["私域", "加c", "加 C", "企微", "社群", "渠道"],
        "tables": ["dws_inp_private_user_union_id_topic_d", "dm_inp_private_user_addc_fact_all_d", "dm_inp_private_user_interact_summary_all_d"],
        "reason": "私域转化优先使用 union_id 粒度主题汇总，加 C 后转化和互动效率用 DM 宽表补充。",
    },
    {
        "keywords": ["库存", "供应链", "耗材", "进销存", "划扣", "毛利"],
        "tables": ["dm_ware_tenant_stock_stats_all_d", "dws_qy_sc_financial_pss_stats_all_d", "dwd_qy_sc_product_entry_exit_detail_all_d"],
        "reason": "库存看板优先使用门店库存 DM 和进销存 DWS，追单据原因再下钻出入库明细。",
    },
    {
        "keywords": ["评价", "口碑", "差评"],
        "tables": ["dws_content_qy_evaluate_summary_all_d"],
        "reason": "门店口碑和评价盘点优先使用评价汇总表，文本内容分析再下钻明细。",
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


def unique_values(values: list[Any]) -> list[Any]:
    seen = set()
    result = []
    for value in values:
        if value in (None, ""):
            continue
        key = json.dumps(value, ensure_ascii=False, sort_keys=True) if isinstance(value, dict) else str(value)
        if key in seen:
            continue
        seen.add(key)
        result.append(value)
    return result


def keyword_blob(row: dict[str, Any], fields: list[str]) -> str:
    return " ".join(str(row.get(field, "")) for field in fields).lower()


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

    def search_dashboard_metrics(
        self,
        q: str | None,
        status: str | None,
        limit: int,
        dashboard_module: str | None = None,
        definition: str | None = None,
    ) -> list[dict[str, Any]]:
        rows = [
            row
            for row in self.dashboard_metrics
            if (not status or row.get("governance_status") == status)
            and (not dashboard_module or row.get("dashboard_module") == dashboard_module)
            and match_text(row, definition, ["metric_definition"])
            and match_text(row, q, ["dashboard_name", "dashboard_module", "metric_name", "metric_definition"])
        ]
        return rows[:limit]

    def global_search(self, q: str, limit: int) -> dict[str, list[dict[str, Any]]]:
        if not q:
            return {"metrics": [], "data_sources": [], "dashboards": []}
        item_limit = max(1, min(limit, 20))
        return {
            "metrics": self.search_metrics(q=q, metric_type=None, limit=item_limit),
            "data_sources": self.search_data_sources(q=q, subject=None, certified=None, limit=item_limit),
            "dashboards": self.search_dashboard_metrics(q=q, status=None, limit=item_limit),
        }

    def dashboard_modules(self) -> list[str]:
        modules = unique_values([row.get("dashboard_module") for row in self.dashboard_metrics])
        return sorted(str(module) for module in modules)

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

    def get_metric_detail(self, metric: dict[str, Any]) -> dict[str, Any]:
        lineage = self.get_metric_lineage(metric.get("metric_id", ""))
        dashboards = self.get_metric_dashboards(metric)

        table_names = unique_values(
            [row.get("source_table") for row in lineage] + list(metric.get("source_tables") or [])
        )
        upstream_tables = []
        dependent_fields = []
        for table_name in table_names:
            source = self.get_data_source(str(table_name))
            table_lineage = [row for row in lineage if row.get("source_table") == table_name]
            fields = unique_values(
                [
                    field.split(".")[-1]
                    for row in table_lineage
                    for field in (row.get("source_fields") or [])
                    if field and field != table_name and field.split(".")[-1] != table_name
                ]
            )
            dependent_fields.extend(fields)
            upstream_tables.append(
                {
                    "table_name": table_name,
                    "layer_code": source.get("layer_code") if source else None,
                    "subject": source.get("subject") if source else None,
                    "owner": source.get("owner") if source else None,
                    "trust_level": source.get("trust_level") if source else None,
                    "is_certified": bool(source.get("is_certified")) if source else False,
                    "fields": fields,
                    "lineage_type": table_lineage[0].get("lineage_type") if table_lineage else None,
                    "confidence": table_lineage[0].get("confidence") if table_lineage else None,
                }
            )

        downstream_dashboards = [
            {
                "dashboard_name": row.get("dashboard_name"),
                "dashboard_module": row.get("dashboard_module"),
                "dashboard_url": row.get("dashboard_url"),
                "metric_name": row.get("metric_name"),
                "owner": row.get("owner"),
                "governance_status": row.get("governance_status"),
                "match_confidence": row.get("match_confidence"),
            }
            for row in dashboards
        ]

        source_documents = []
        metric_doc = METRIC_DICTIONARY_DOCS.get(metric.get("metric_type"))
        if metric_doc:
            source_documents.append(metric_doc)
        if metric.get("metric_type") == "profile_field":
            source_documents.append(TAG_DEFINITION_DOC)
        if dashboards:
            source_documents.append(DASHBOARD_MAPPING_DOC)

        owners = unique_values(
            [metric.get("owner")]
            + [row.get("owner") for row in dashboards]
            + [table.get("owner") for table in upstream_tables]
        )

        return {
            "upstream_tables": upstream_tables,
            "dependent_fields": unique_values(dependent_fields),
            "recommended_tables": self.recommend_tables_for_metric(metric, upstream_tables),
            "standard_sql": metric.get("raw_sql"),
            "downstream_dashboards": downstream_dashboards,
            "source_documents": source_documents,
            "owners": owners,
        }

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

    def recommend_tables_for_metric(
        self,
        metric: dict[str, Any],
        upstream_tables: list[dict[str, Any]] | None = None,
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        text_blob = " ".join(
            str(value or "")
            for value in [
                metric.get("metric_name"),
                metric.get("metric_name_en"),
                metric.get("business_domain"),
                metric.get("definition"),
                metric.get("calculation_logic"),
                metric.get("notes"),
            ]
        ).lower()
        candidates: dict[str, dict[str, Any]] = {}

        def add_candidate(table_name: str, score: int, reason: str, source_type: str) -> None:
            source = self.get_data_source(table_name)
            if not source and table_name not in {row.get("table_name") for row in self.data_sources}:
                return
            row = candidates.get(table_name, {})
            row.update(
                {
                    "table_name": table_name,
                    "layer_code": source.get("layer_code") if source else None,
                    "subject": source.get("subject") if source else None,
                    "usage": source.get("usage") if source else None,
                    "owner": source.get("owner") if source else None,
                    "is_certified": bool(source.get("is_certified")) if source else False,
                    "recommendation_level": source.get("recommendation_level") if source else None,
                    "reason": reason,
                    "source_type": source_type,
                    "score": max(score, int(row.get("score") or 0)),
                }
            )
            candidates[table_name] = row

        for table in upstream_tables or []:
            table_name = table.get("table_name")
            if table_name:
                add_candidate(
                    table_name,
                    85,
                    "该表已出现在当前指标血缘中，可作为口径复核和 SQL 生成的首选来源。",
                    "lineage",
                )

        for rule in TABLE_RECOMMENDATION_RULES:
            if any(keyword.lower() in text_blob for keyword in rule["keywords"]):
                for index, table_name in enumerate(rule["tables"]):
                    add_candidate(table_name, 90 - index * 8, rule["reason"], "business_rule")

        for source in self.data_sources:
            source_blob = keyword_blob(source, ["table_name", "subject", "usage", "grain"])
            if metric.get("business_domain") and str(metric.get("business_domain")).lower() in source_blob:
                add_candidate(
                    source["table_name"],
                    68,
                    "表主题或用途与当前指标业务域匹配，可作为候选补充表。",
                    "domain_match",
                )

        def sort_key(item: dict[str, Any]) -> tuple[int, int, str]:
            layer_rank = {"DM": 4, "DWS": 3, "DIM": 2, "DWD": 1}.get(str(item.get("layer_code") or "").upper(), 0)
            certified = 1 if item.get("is_certified") else 0
            return (int(item.get("score") or 0), layer_rank + certified, item.get("table_name") or "")

        return sorted(candidates.values(), key=sort_key, reverse=True)[:limit]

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

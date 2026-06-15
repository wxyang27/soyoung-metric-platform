# Metadata Model

This document defines the first version of the metric platform metadata model.

## 1. Core Objects

```text
metric_definition
metric_dimension
metric_sql_template
data_source_table
dashboard_metric_map
metric_lineage
metric_version
```

## 2. Object Relationships

```text
metric_definition 1:N metric_sql_template
metric_definition N:N metric_dimension
metric_definition N:N data_source_table
metric_definition N:N dashboard_metric_map
metric_definition 1:N metric_version
metric_definition 1:N metric_lineage
data_source_table 1:N metric_lineage
dashboard_metric_map N:1 metric_definition
```

## 3. Metric Definition

Metric types:

- `atomic`: base metric such as verify income or pay GMV.
- `derived`: atomic metric with a business dimension slice.
- `composite`: ratio or efficiency metric, such as penetration rate or add-on rate.
- `profile_field`: user profile field used for analysis and segmentation.

Recommended fields:

| Field | Description |
| --- | --- |
| metric_id | Stable metric identifier, e.g. A002, D010 |
| metric_name | Chinese metric name |
| metric_name_en | Optional English name |
| metric_type | atomic, derived, composite, profile_field |
| business_domain | verify, payment, product, store, private, supply_chain |
| definition | Business definition |
| calculation_logic | Formula or logic |
| unit | yuan, count, user, order, ratio |
| data_type | decimal, integer, string, date |
| source_tables | Source table names |
| dimensions | Supported dimension IDs |
| owner | Business or data owner |
| status | draft, reviewing, published, changing, deprecated |
| version | Semantic version |
| updated_at | Last update time |

## 4. Data Source Table

Data source table metadata has two tiers:

1. Certified core tables for management-center analysis.
2. Searchable warehouse table catalog from `soyoung_dw`.

Recommended fields:

| Field | Description |
| --- | --- |
| project | Warehouse project, e.g. soyoung_dw |
| table_name | Table name |
| layer_code | ODS, DWD, DWS, DM, DIM, MID, DB, TMP |
| layer_name | Human-readable layer name |
| subject | Business subject |
| sub_prefix | Naming prefix |
| grain | Data grain |
| usage | Suggested usage |
| usage_source | table_comment or name_inference |
| table_comment | Warehouse table comment |
| owner | Table owner |
| created_at | Table creation time |
| last_modified_at | Latest data modification time |
| is_certified | Whether certified by management center |
| recommendation_level | preferred, normal, cautious, avoid |

## 5. Dashboard Metric Map

Dashboard metrics are governed by mapping them to standard metric IDs.

Recommended fields:

| Field | Description |
| --- | --- |
| dashboard_name | BI dashboard name |
| dashboard_module | people, product, store, finance, summary |
| metric_name | Metric name shown on dashboard |
| metric_definition | Dashboard-side definition |
| owner | Dashboard owner |
| is_in_dictionary | Whether it already exists in metric dictionary |
| matched_metric_id | Standard metric ID |
| match_confidence | exact, high, medium, low, none |
| governance_status | pending, mapped, needs_new_metric, conflict, deprecated |
| dashboard_url | Dashboard link |

## 6. Metric Lineage

The first version of lineage uses a practical grain:

```text
metric -> sql -> fields -> source tables -> subject -> dashboards
```

Recommended fields:

| Field | Description |
| --- | --- |
| metric_id | Metric ID |
| source_table | Source table |
| source_fields | Field list |
| sql_template_id | Linked SQL template |
| dashboard_ids | Downstream dashboards |
| lineage_type | sql_parsed, manual_confirmed, doc_inferred |
| confidence | high, medium, low |
| updated_at | Last update time |

## 7. Trust Levels

Data assets should carry trust levels to avoid accidental misuse:

| Trust Level | Meaning |
| --- | --- |
| certified | Confirmed by data warehouse and business owner |
| documented | Exists in official Feishu document or sheet |
| inferred | Inferred from table name, prefix, or SQL |
| unknown | Not enough context |

## 8. MVP Modeling Decision

For MVP, use JSON files as metadata seeds and keep the schema stable. The backend can load these files into SQLite or PostgreSQL later.


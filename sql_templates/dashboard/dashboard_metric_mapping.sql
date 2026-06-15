-- Template: dashboard_metric_mapping
-- Purpose: 看板指标治理分析，识别未绑定标准指标的看板指标
-- Source: dashboard_metric_map metadata table

SELECT
  dashboard_name,
  dashboard_module,
  metric_name,
  metric_definition,
  owner,
  is_in_dictionary,
  matched_metric_id,
  governance_status
FROM dashboard_metric_map
WHERE governance_status IN ('pending', 'needs_new_metric', 'conflict')
ORDER BY dashboard_name, dashboard_module, metric_name
;


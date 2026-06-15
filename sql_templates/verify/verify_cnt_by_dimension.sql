-- Template: verify_cnt_by_dimension
-- Purpose: 核销服务点按指定维度聚合
-- Source: soyoung_dw.dm_opt_qy_user_execution_record_all_d

SELECT
  ${dimensions},
  SUM(exe_cnt) AS verify_service_cnt
FROM soyoung_dw.dm_opt_qy_user_execution_record_all_d
WHERE dp = ${biz_date}
  AND is_valid = 1
  ${filters}
GROUP BY ${dimensions}
;


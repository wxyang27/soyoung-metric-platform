-- Template: verify_income_by_dimension
-- Purpose: 核销收入按指定维度聚合
-- Source: soyoung_dw.dm_opt_qy_user_execution_record_all_d

SELECT
  ${dimensions},
  SUM(exe_income) AS verify_income
FROM soyoung_dw.dm_opt_qy_user_execution_record_all_d
WHERE dp = ${biz_date}
  AND is_valid = 1
  ${filters}
GROUP BY ${dimensions}
;


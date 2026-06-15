-- Template: pay_gmv_by_dimension
-- Purpose: 支付 GMV 按指定维度聚合
-- Source: soyoung_dw.dm_opt_qy_order_info_all_d

SELECT
  ${dimensions},
  SUM(pay_gmv) AS pay_gmv
FROM soyoung_dw.dm_opt_qy_order_info_all_d
WHERE dp = ${biz_date}
  AND is_paydate_cash = 0
  ${filters}
GROUP BY ${dimensions}
;


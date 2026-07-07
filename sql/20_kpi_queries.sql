-- Bookings, invoice, AR, and marketing KPI examples.

SELECT
    DATE_TRUNC('month', close_date) AS close_month,
    owner_team,
    SUM(CASE WHEN stage = 'Closed Won' THEN amount ELSE 0 END) AS won_bookings,
    SUM(amount * probability) AS weighted_pipeline,
    COUNT_IF(stage = 'Closed Won') / NULLIF(COUNT_IF(stage IN ('Closed Won', 'Closed Lost')), 0) AS win_rate
FROM MARTS.FCT_PIPELINE
GROUP BY 1, 2
ORDER BY 1, 2;

SELECT
    DATE_TRUNC('month', invoice_date) AS invoice_month,
    region,
    SUM(invoice_amount) AS invoice_revenue,
    SUM(invoice_amount - amount_paid) AS open_ar,
    AVG(DATEDIFF('day', invoice_date, due_date)) AS avg_payment_terms_days
FROM MARTS.FCT_CUSTOMER_PROFITABILITY
GROUP BY 1, 2
ORDER BY 1, 2;

SELECT
    campaign_id,
    channel,
    SUM(marketing_cost) AS marketing_cost,
    SUM(sourced_pipeline_amount) AS sourced_pipeline_amount,
    SUM(won_bookings_amount) AS won_bookings_amount,
    SUM(won_bookings_amount) / NULLIF(SUM(marketing_cost), 0) AS campaign_roi
FROM MARTS.MART_MARKETING_ROI
GROUP BY 1, 2
HAVING SUM(marketing_cost) > 0
ORDER BY campaign_roi DESC;

{{ config(unique_key='campaign_id || channel') }}

WITH attributed AS (
    SELECT * FROM {{ ref('int_customer_revenue_attribution') }}
),
touch_cost AS (
    SELECT
        CAST(campaign_id AS VARCHAR) AS campaign_id,
        TRIM(channel) AS channel,
        SUM(CAST(cost AS NUMBER(18, 2))) AS marketing_cost,
        COUNT(*) AS touches
    FROM {{ source('raw', 'marketing_touches') }}
    GROUP BY 1, 2
)

SELECT
    COALESCE(a.sourced_campaign_id, 'UNATTRIBUTED') AS campaign_id,
    COALESCE(a.sourced_channel, 'Unknown') AS channel,
    COUNT(DISTINCT a.opportunity_id) AS sourced_opportunities,
    SUM(a.amount) AS sourced_pipeline_amount,
    SUM(CASE WHEN a.stage = 'Closed Won' THEN a.amount ELSE 0 END) AS won_bookings_amount,
    COALESCE(MAX(t.marketing_cost), 0) AS marketing_cost,
    COALESCE(MAX(t.touches), 0) AS touches
FROM attributed a
LEFT JOIN touch_cost t
    ON a.sourced_campaign_id = t.campaign_id
    AND a.sourced_channel = t.channel
GROUP BY 1, 2

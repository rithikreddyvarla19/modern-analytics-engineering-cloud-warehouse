WITH opportunities AS (
    SELECT
        CAST(opportunity_id AS VARCHAR) AS opportunity_id,
        CAST(account_id AS VARCHAR) AS account_id,
        CAST(created_at AS DATE) AS opportunity_created_date,
        CAST(close_date AS DATE) AS close_date,
        TRIM(stage) AS stage,
        CAST(amount AS NUMBER(18, 2)) AS amount,
        CAST(probability AS FLOAT) AS probability,
        TRIM(lead_source) AS lead_source,
        TRIM(owner_team) AS owner_team
    FROM {{ source('raw', 'crm_opportunities') }}
),
touches AS (
    SELECT
        CAST(touch_id AS VARCHAR) AS touch_id,
        CAST(account_id AS VARCHAR) AS account_id,
        CAST(campaign_id AS VARCHAR) AS campaign_id,
        CAST(touch_date AS DATE) AS touch_date,
        TRIM(channel) AS channel,
        CAST(cost AS NUMBER(18, 2)) AS cost
    FROM {{ source('raw', 'marketing_touches') }}
),
first_touch AS (
    SELECT
        o.opportunity_id,
        t.campaign_id,
        t.channel,
        t.touch_date,
        ROW_NUMBER() OVER (PARTITION BY o.opportunity_id ORDER BY t.touch_date ASC) AS touch_rank
    FROM opportunities o
    LEFT JOIN touches t
        ON o.account_id = t.account_id
        AND t.touch_date BETWEEN DATEADD(day, -90, o.opportunity_created_date) AND o.opportunity_created_date
)

SELECT
    o.*,
    ft.campaign_id AS sourced_campaign_id,
    ft.channel AS sourced_channel
FROM opportunities o
LEFT JOIN first_touch ft
    ON o.opportunity_id = ft.opportunity_id
    AND ft.touch_rank = 1

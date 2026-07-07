SELECT
    CAST(account_id AS VARCHAR) AS account_id,
    TRIM(account_name) AS account_name,
    TRIM(industry) AS industry,
    TRIM(region) AS region,
    TRIM(employee_band) AS employee_band,
    CAST(created_at AS TIMESTAMP_NTZ) AS created_at,
    TRIM(account_status) AS account_status,
    CAST(_loaded_at_utc AS TIMESTAMP_NTZ) AS _loaded_at_utc
FROM {{ source('raw', 'crm_accounts') }}

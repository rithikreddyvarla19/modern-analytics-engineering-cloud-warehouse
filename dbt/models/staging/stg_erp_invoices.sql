SELECT
    CAST(invoice_id AS VARCHAR) AS invoice_id,
    CAST(account_id AS VARCHAR) AS account_id,
    CAST(opportunity_id AS VARCHAR) AS opportunity_id,
    CAST(invoice_date AS DATE) AS invoice_date,
    CAST(due_date AS DATE) AS due_date,
    CAST(invoice_amount AS NUMBER(18, 2)) AS invoice_amount,
    CAST(cost_amount AS NUMBER(18, 2)) AS cost_amount,
    TRIM(payment_status) AS payment_status,
    CAST(amount_paid AS NUMBER(18, 2)) AS amount_paid,
    CAST(_loaded_at_utc AS TIMESTAMP_NTZ) AS _loaded_at_utc
FROM {{ source('raw', 'erp_invoices') }}

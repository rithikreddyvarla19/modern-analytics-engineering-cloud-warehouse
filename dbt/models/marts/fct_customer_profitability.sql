{{ config(unique_key='invoice_id') }}

WITH invoices AS (
    SELECT * FROM {{ ref('stg_erp_invoices') }}
),
accounts AS (
    SELECT * FROM {{ ref('stg_crm_accounts') }}
)

SELECT
    i.invoice_id,
    i.account_id,
    i.opportunity_id,
    a.account_name,
    a.industry,
    a.region,
    a.employee_band,
    i.invoice_date,
    i.due_date,
    i.invoice_amount,
    i.cost_amount,
    i.invoice_amount - i.cost_amount AS gross_margin,
    i.amount_paid,
    i.invoice_amount - i.amount_paid AS open_ar,
    i.payment_status,
    CASE
        WHEN i.invoice_amount = 0 THEN NULL
        ELSE (i.invoice_amount - i.cost_amount) / i.invoice_amount
    END AS gross_margin_pct
FROM invoices i
LEFT JOIN accounts a
    ON i.account_id = a.account_id

{% if is_incremental() %}
WHERE i.invoice_date >= (SELECT DATEADD(day, -7, MAX(invoice_date)) FROM {{ this }})
{% endif %}

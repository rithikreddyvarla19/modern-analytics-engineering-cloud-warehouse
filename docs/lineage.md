# Data Lineage

## Source to Model Mapping

| Source file | Raw table | dbt staging | Intermediate | Mart |
| --- | --- | --- | --- | --- |
| `crm_accounts.csv` | `RAW.CRM_ACCOUNTS` | `stg_crm_accounts` | `int_customer_revenue_attribution` | `fct_customer_profitability` |
| `crm_opportunities.csv` | `RAW.CRM_OPPORTUNITIES` | inline staging in intermediate model | `int_customer_revenue_attribution` | `mart_marketing_roi`, `fct_pipeline` |
| `erp_invoices.csv` | `RAW.ERP_INVOICES` | `stg_erp_invoices` | none | `fct_customer_profitability` |
| `finance_gl_summary.csv` | `RAW.FINANCE_GL_SUMMARY` | future `stg_finance_gl_summary` | reconciliation model | finance variance report |
| `marketing_touches.csv` | `RAW.MARKETING_TOUCHES` | inline staging in intermediate model | `int_customer_revenue_attribution` | `mart_marketing_roi` |

## Incremental Strategy

- Source extracts include `_loaded_at_utc`.
- Spark uses table-specific business watermarks for local parquet refreshes.
- dbt incremental marts reprocess a seven-day lookback to catch late-arriving invoices and corrected CRM stages.

## Known Gaps

- Finance GL is currently used in SQL and Power Query reconciliation examples, but not modeled as a dbt mart yet.
- No slowly changing dimension logic is implemented for account industry or employee band changes.
- TODO: add dbt exposures for Power BI once the workspace/report names are final.

# Architecture

```mermaid
flowchart LR
    A["CRM accounts and opportunities"] --> R["Raw stage"]
    B["ERP invoices"] --> R
    C["Finance GL summary"] --> R
    D["Marketing touches"] --> R
    R --> S["PySpark incremental ELT"]
    S --> W["Snowflake RAW schema"]
    W --> DBT["dbt staging and intermediate models"]
    DBT --> M["MARTS schema"]
    M --> P["Power BI semantic model"]
    Q["Great Expectations checks"] --> W
    Q --> M
    T["Terraform"] --> W
```

## Screenshot Placeholder

Add exported screenshots here after the report is built:

```text
docs/screenshots/
├── 01_revenue_overview.png
├── 02_marketing_roi.png
├── 03_customer_profitability.png
└── 04_dbt_lineage.png
```

## Design Notes

- Terraform owns durable Snowflake objects.
- dbt owns transformations and tests.
- Airflow owns ordering, retries, and source freshness gates.
- Great Expectations catches source-level shape issues before dbt mart logic runs.

Tradeoff: this repo keeps only first-touch attribution because it is easy for Sales and Marketing to audit. Multi-touch attribution would be better for budget planning but harder to explain in a first version.

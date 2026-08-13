# modern-analytics-engineering-cloud-warehouse

Reference implementation for customer revenue attribution and profitability marts. The locally tested path covers synthetic source generation, validation, and attribution logic. Snowflake, dbt, Spark, Airflow, and Terraform files define deployment boundaries but require their own environments.

## Business Problem

Revenue leaders need one trusted view of pipeline, bookings, invoices, cash collection, marketing influence, and customer profitability. The source systems disagree on names, dates, and lifecycle status, so the platform needs a defensible transformation layer rather than ad hoc dashboard SQL.

## Architecture

See [docs/architecture.md](docs/architecture.md) and [docs/lineage.md](docs/lineage.md).

```text
CRM/ERP/Finance/Marketing extracts
  -> raw stage
  -> PySpark ELT normalization
  -> Snowflake raw/analytics schemas
  -> dbt staging/intermediate/marts
  -> Great Expectations + dbt tests
  -> Power BI semantic model
```

## Tools

- Snowflake-style SQL and warehouse design
- dbt staging, intermediate, and mart models
- Terraform infrastructure-as-code for database, warehouse, schemas, stage, and file format
- Airflow orchestration
- PySpark ELT with watermark-based incremental loads
- Great Expectations-style validation suite
- Source freshness checks in dbt
- Power BI DAX and Power Query/M documentation

## Dataset Size

Local synthetic defaults:

- 3,000 CRM accounts
- 18,000 opportunities
- 22,000 ERP invoices
- 50,000 marketing touches
- 36 months of finance GL summary rows

The row counts are intentionally modest for laptop runs. The ELT code uses watermarks and partitioned parquet so it can be lifted into a managed Spark job with larger files.

## Design choices and constraints

- Pandas is used for local fixtures because they fit in memory and make reconciliation failures easy to inspect. Spark is an optional execution path for larger extracts.
- No live Snowflake account or Airflow environment is provisioned by this repository. Those assets require credentials and integration testing in the target environment.
- Incremental Spark loads use source watermarks and overwrite local targets; they are not a transactional CDC implementation.
- Attribution uses a closed 90-day window with deterministic earliest-touch tie breaking.
- Local generated data and warehouse output are disposable and excluded from version control.

## Repository Layout

```text
.
├── dags/                         Airflow orchestration
├── data_quality/                 validation and freshness checks
├── dbt/                          dbt project for Snowflake
├── docs/                         architecture, lineage, Power BI, and GitHub notes
├── great_expectations/           expectation suite examples
├── sample_data/                  data generation instructions
├── sql/                          Snowflake DDL and KPI SQL
├── src/                          synthetic data and PySpark ELT
├── terraform/                    Snowflake infrastructure-as-code
└── tests/                        focused unit tests
```

## Run Locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

Generate synthetic source extracts:

```bash
python src/generate_synthetic_data.py --accounts 3000 --opportunities 18000 --invoices 22000 --touches 50000
```

Run local PySpark ELT:

```bash
spark-submit src/etl/pyspark_incremental_elt.py
```

Run local data checks:

```bash
python data_quality/run_quality_checks.py
```

Run dbt:

```bash
cd dbt
dbt deps
dbt source freshness
dbt build
```

Terraform is included as documentation-grade IaC. Use real Snowflake account values before applying:

```bash
cd terraform
terraform init
terraform plan
```

## KPIs Covered

- Pipeline amount, weighted pipeline, won bookings, win rate
- Invoice revenue, outstanding AR, days sales outstanding
- Customer gross margin and profitability tiers
- Marketing sourced and influenced pipeline
- Campaign ROI and cost per opportunity
- Source freshness and load completeness

## Assumptions and Tradeoffs

- Opportunities are attributed to the first marketing touch within 90 days before opportunity creation. This is simple and explainable, not perfect.
- Invoice revenue is treated as recognized revenue for the local demo. A production finance model would separate invoice, revenue schedule, and cash receipt events.
- Terraform resources are scoped to Snowflake basics so the repo stays portable across personal trial accounts.
- The PySpark job writes parquet locally instead of loading Snowflake directly. `src/etl/load_to_snowflake.py` documents the copy pattern but does not require credentials to run.

## Debugging Notes

- If `dbt source freshness` fails, check the `loaded_at_field` in `dbt/models/sources.yml` and confirm the raw tables include `_loaded_at_utc`.
- If incremental rows are skipped unexpectedly, delete `sample_data/generated/_watermarks/` and rerun the Spark job.
- If Snowflake COPY statements load zero rows, confirm the file format delimiter and stage path. I left comments in the SQL where this usually breaks.

## Screenshots Placeholder

Add Power BI screenshots under `docs/screenshots/`:

- Executive revenue overview
- Marketing ROI and attribution page
- Finance AR and customer profitability page
- dbt lineage graph export

## Resume Bullets

- Built a Snowflake-style analytics engineering platform using Terraform, dbt, Airflow, PySpark, and Great Expectations.
- Modeled CRM, ERP, finance, and marketing data into governed marts with source freshness checks and incremental loading.
- Documented Power BI semantic model logic for revenue, AR, customer profitability, and marketing attribution.

## GitHub Push

Full commands are in [docs/github_push.md](docs/github_push.md).

```bash
cd modern-analytics-engineering-cloud-warehouse
git init -b main
git add .
git commit -m "Initial cloud warehouse analytics engineering project"
git remote add origin https://github.com/<your-user>/modern-analytics-engineering-cloud-warehouse.git
git push -u origin main
```

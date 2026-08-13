"""
Snowflake load helper.

This file is intentionally not executed by the local quickstart because it needs real account
credentials. It documents the load pattern used after PySpark writes curated parquet files.
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CURATED_DIR = PROJECT_ROOT / "warehouse" / "curated"


COPY_TEMPLATE = """
COPY INTO RAW.{table_name}
FROM @RAW.LOCAL_STAGE/{table_name}/
FILE_FORMAT = (TYPE = PARQUET)
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
ON_ERROR = 'ABORT_STATEMENT';
"""


def render_copy_statements() -> str:
    tables = [
        "crm_accounts",
        "crm_opportunities",
        "erp_invoices",
        "finance_gl_summary",
        "marketing_touches",
    ]
    return "\n".join(COPY_TEMPLATE.format(table_name=table.upper()) for table in tables)


if __name__ == "__main__":
    print(
        "-- Run these statements after uploading parquet files to the configured Snowflake stage."
    )
    print(render_copy_statements())

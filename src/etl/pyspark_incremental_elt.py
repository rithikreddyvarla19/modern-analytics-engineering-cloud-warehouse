import json
from pathlib import Path

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.functions import col, current_timestamp, lit, to_timestamp

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "sample_data" / "generated" / "raw"
WAREHOUSE_DIR = PROJECT_ROOT / "warehouse"
CURATED_DIR = WAREHOUSE_DIR / "curated"
WATERMARK_DIR = PROJECT_ROOT / "sample_data" / "generated" / "_watermarks"

TABLES = {
    "crm_accounts": "created_at",
    "crm_opportunities": "created_at",
    "erp_invoices": "invoice_date",
    "finance_gl_summary": "fiscal_month",
    "marketing_touches": "touch_date",
}


def load_watermark(table_name: str) -> str | None:
    path = WATERMARK_DIR / f"{table_name}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text()).get("max_watermark")


def save_watermark(table_name: str, value: str) -> None:
    WATERMARK_DIR.mkdir(parents=True, exist_ok=True)
    path = WATERMARK_DIR / f"{table_name}.json"
    path.write_text(json.dumps({"max_watermark": value}, indent=2))


def apply_incremental_filter(
    df: DataFrame, watermark_column: str, previous_watermark: str | None
) -> DataFrame:
    parsed = df.withColumn("_watermark_ts", to_timestamp(col(watermark_column)))
    if previous_watermark is None:
        return parsed
    return parsed.where(col("_watermark_ts") > to_timestamp(lit(previous_watermark)))


def main() -> None:
    spark = (
        SparkSession.builder.appName("modern-warehouse-incremental-elt")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )

    for table_name, watermark_column in TABLES.items():
        source_path = RAW_DIR / f"{table_name}.csv"
        if not source_path.exists():
            raise FileNotFoundError(f"missing source file: {source_path}")

        previous_watermark = load_watermark(table_name)
        df = spark.read.option("header", True).option("inferSchema", True).csv(str(source_path))
        df = df.withColumn("_loaded_to_curated_at_utc", current_timestamp())
        df = apply_incremental_filter(df, watermark_column, previous_watermark)

        target = CURATED_DIR / table_name
        df.write.mode("overwrite").parquet(str(target))

        max_row = df.selectExpr(f"max({watermark_column}) as max_watermark").collect()[0]
        if max_row["max_watermark"] is not None:
            save_watermark(table_name, str(max_row["max_watermark"]))

        print(f"{table_name}: wrote {df.count():,} rows to {target}")

    spark.stop()


if __name__ == "__main__":
    main()

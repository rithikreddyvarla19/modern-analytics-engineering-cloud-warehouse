import json
import math
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "sample_data" / "generated" / "raw"
EXPECTATION_PATH = (
    PROJECT_ROOT / "great_expectations" / "expectations" / "crm_sources_expectations.json"
)


def assert_between(series: pd.Series, min_value: float, max_value: float, column_name: str) -> None:
    numeric = pd.to_numeric(series, errors="coerce")
    bad_count = (~numeric.between(min_value, max_value) | ~numeric.map(math.isfinite)).sum()
    if bad_count:
        raise AssertionError(
            f"{column_name} has {bad_count} values outside [{min_value}, {max_value}]"
        )


def assert_unique(df: pd.DataFrame, column_name: str) -> None:
    if column_name not in df:
        raise AssertionError(f"missing required column: {column_name}")
    duplicates = df[column_name].duplicated().sum()
    if duplicates:
        raise AssertionError(f"{column_name} is not unique; duplicate rows={duplicates}")


def run_checks() -> None:
    expectations = json.loads(EXPECTATION_PATH.read_text())
    accounts = pd.read_csv(RAW_DIR / "crm_accounts.csv")
    opportunities = pd.read_csv(RAW_DIR / "crm_opportunities.csv")
    invoices = pd.read_csv(RAW_DIR / "erp_invoices.csv")
    touches = pd.read_csv(RAW_DIR / "marketing_touches.csv")

    assert_unique(accounts, "account_id")
    assert_unique(opportunities, "opportunity_id")
    assert_unique(invoices, "invoice_id")
    assert_unique(touches, "touch_id")

    assert_between(opportunities["probability"], 0, 1, "crm_opportunities.probability")
    assert_between(
        invoices["amount_paid"], 0, invoices["invoice_amount"].max(), "erp_invoices.amount_paid"
    )

    invalid_invoice_accounts = set(invoices["account_id"]) - set(accounts["account_id"])
    if invalid_invoice_accounts:
        raise AssertionError(
            f"invoices reference unknown accounts: {list(invalid_invoice_accounts)[:5]}"
        )

    loaded_at = pd.to_datetime(accounts["_loaded_at_utc"], utc=True, errors="coerce")
    if loaded_at.isna().any():
        raise AssertionError("crm_accounts._loaded_at_utc contains invalid timestamps")
    recent_loaded_at = loaded_at.max()
    now_utc = pd.Timestamp.now(tz="UTC")
    if now_utc - recent_loaded_at > pd.Timedelta(hours=48):
        raise AssertionError(
            "crm_accounts freshness check failed; latest _loaded_at_utc is older than 48 hours"
        )

    print("Great Expectations-style checks passed")
    print(f"expectation suite: {expectations['expectation_suite_name']}")
    print(
        f"accounts={len(accounts):,}, opportunities={len(opportunities):,}, invoices={len(invoices):,}, touches={len(touches):,}"
    )


if __name__ == "__main__":
    run_checks()

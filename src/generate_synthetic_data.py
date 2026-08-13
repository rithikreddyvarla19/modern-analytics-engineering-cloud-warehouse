import argparse
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "sample_data" / "generated" / "raw"

INDUSTRIES = [
    "Software",
    "Healthcare",
    "Manufacturing",
    "Retail",
    "Financial Services",
    "Education",
]
REGIONS = ["NA", "EMEA", "APAC", "LATAM"]
CHANNELS = ["Paid Search", "Organic", "Partner", "Webinar", "Outbound", "Field Event"]
STAGES = ["Prospecting", "Qualification", "Proposal", "Negotiation", "Closed Won", "Closed Lost"]


def weighted_choice(
    rng: np.random.Generator, values: list[str], weights: list[float], size: int
) -> np.ndarray:
    return rng.choice(values, size=size, p=np.array(weights) / np.sum(weights))


def build_accounts(rng: np.random.Generator, count: int) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "account_id": [f"A{idx:07d}" for idx in range(1, count + 1)],
            "account_name": [f"Account {idx:07d}" for idx in range(1, count + 1)],
            "industry": weighted_choice(
                rng, INDUSTRIES, [0.24, 0.18, 0.17, 0.14, 0.16, 0.11], count
            ),
            "region": weighted_choice(rng, REGIONS, [0.55, 0.22, 0.18, 0.05], count),
            "employee_band": rng.choice(
                ["1-50", "51-250", "251-1000", "1001-5000", "5000+"],
                p=[0.3, 0.28, 0.22, 0.14, 0.06],
                size=count,
            ),
            "created_at": rng.choice(
                pd.date_range("2020-01-01", "2026-06-15", freq="D"), size=count
            ),
            "account_status": rng.choice(
                ["Active", "Prospect", "Churned"], p=[0.63, 0.29, 0.08], size=count
            ),
            "_loaded_at_utc": pd.Timestamp.utcnow().floor("s"),
        }
    )


def build_opportunities(
    rng: np.random.Generator, accounts: pd.DataFrame, count: int
) -> pd.DataFrame:
    created_dates = pd.date_range("2023-01-01", "2026-06-30", freq="D")
    account_ids = rng.choice(accounts["account_id"].to_numpy(), size=count)
    created_at = rng.choice(created_dates, size=count)
    close_offsets = rng.integers(15, 180, size=count)
    stage = weighted_choice(rng, STAGES, [0.18, 0.2, 0.17, 0.13, 0.19, 0.13], count)
    amount = np.maximum(2500, rng.lognormal(mean=9.4, sigma=0.85, size=count)).round(2)
    probability_map = {
        "Prospecting": 0.1,
        "Qualification": 0.25,
        "Proposal": 0.45,
        "Negotiation": 0.7,
        "Closed Won": 1.0,
        "Closed Lost": 0.0,
    }
    return pd.DataFrame(
        {
            "opportunity_id": [f"O{idx:08d}" for idx in range(1, count + 1)],
            "account_id": account_ids,
            "created_at": created_at,
            "close_date": pd.to_datetime(created_at) + pd.to_timedelta(close_offsets, unit="D"),
            "stage": stage,
            "amount": amount,
            "probability": [probability_map[s] for s in stage],
            "lead_source": weighted_choice(
                rng, CHANNELS, [0.22, 0.28, 0.14, 0.12, 0.17, 0.07], count
            ),
            "owner_team": rng.choice(
                ["Enterprise", "Commercial", "SMB"], p=[0.23, 0.39, 0.38], size=count
            ),
            "_loaded_at_utc": pd.Timestamp.utcnow().floor("s"),
        }
    )


def build_invoices(
    rng: np.random.Generator, opportunities: pd.DataFrame, count: int
) -> pd.DataFrame:
    won = opportunities.loc[opportunities["stage"] == "Closed Won"].copy()
    if won.empty:
        won = opportunities.sample(min(len(opportunities), 100), random_state=7)
    sampled = won.sample(n=count, replace=True, random_state=11).reset_index(drop=True)
    invoice_offsets = rng.integers(0, 80, size=count)
    due_offsets = rng.choice([30, 45, 60], p=[0.62, 0.28, 0.1], size=count)
    invoice_amount = (sampled["amount"].to_numpy() * rng.uniform(0.15, 0.55, size=count)).round(2)
    paid_status = rng.choice(
        ["Paid", "Open", "Partially Paid", "Written Off"], p=[0.72, 0.18, 0.08, 0.02], size=count
    )
    return pd.DataFrame(
        {
            "invoice_id": [f"INV{idx:09d}" for idx in range(1, count + 1)],
            "account_id": sampled["account_id"],
            "opportunity_id": sampled["opportunity_id"],
            "invoice_date": pd.to_datetime(sampled["close_date"])
            + pd.to_timedelta(invoice_offsets, unit="D"),
            "due_date": pd.to_datetime(sampled["close_date"])
            + pd.to_timedelta(invoice_offsets + due_offsets, unit="D"),
            "invoice_amount": invoice_amount,
            "cost_amount": (invoice_amount * rng.uniform(0.38, 0.72, size=count)).round(2),
            "payment_status": paid_status,
            "amount_paid": np.where(
                paid_status == "Paid",
                invoice_amount,
                np.where(paid_status == "Partially Paid", invoice_amount * 0.45, 0),
            ).round(2),
            "_loaded_at_utc": pd.Timestamp.utcnow().floor("s"),
        }
    )


def build_marketing_touches(
    rng: np.random.Generator, accounts: pd.DataFrame, count: int
) -> pd.DataFrame:
    campaign_ids = [f"CMP{idx:04d}" for idx in range(1, 121)]
    touch_dates = pd.date_range("2022-10-01", "2026-06-30", freq="D")
    channel = weighted_choice(rng, CHANNELS, [0.28, 0.24, 0.12, 0.16, 0.12, 0.08], count)
    return pd.DataFrame(
        {
            "touch_id": [f"T{idx:010d}" for idx in range(1, count + 1)],
            "account_id": rng.choice(accounts["account_id"].to_numpy(), size=count),
            "campaign_id": rng.choice(campaign_ids, size=count),
            "touch_date": rng.choice(touch_dates, size=count),
            "channel": channel,
            "touch_type": rng.choice(
                ["click", "form_fill", "event_attended", "email_open", "demo_request"],
                p=[0.38, 0.12, 0.1, 0.32, 0.08],
                size=count,
            ),
            "cost": np.where(channel == "Organic", 0, rng.uniform(4, 240, size=count)).round(2),
            "_loaded_at_utc": pd.Timestamp.utcnow().floor("s"),
        }
    )


def build_finance_gl(rng: np.random.Generator) -> pd.DataFrame:
    months = pd.date_range("2023-01-01", "2026-06-01", freq="MS")
    rows = []
    for month in months:
        for region in REGIONS:
            revenue = rng.uniform(650_000, 3_200_000)
            rows.append(
                {
                    "fiscal_month": month,
                    "region": region,
                    "gl_revenue": round(revenue, 2),
                    "gl_cogs": round(revenue * rng.uniform(0.42, 0.66), 2),
                    "gl_sales_marketing_expense": round(revenue * rng.uniform(0.08, 0.22), 2),
                    "_loaded_at_utc": pd.Timestamp.utcnow().floor("s"),
                }
            )
    return pd.DataFrame(rows)


def write_csv(df: pd.DataFrame, path: Path) -> None:
    df.to_csv(path, index=False)
    print(f"wrote {len(df):,} rows -> {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic warehouse source extracts.")
    parser.add_argument("--accounts", type=int, default=3000)
    parser.add_argument("--opportunities", type=int, default=18000)
    parser.add_argument("--invoices", type=int, default=22000)
    parser.add_argument("--touches", type=int, default=50000)
    parser.add_argument("--seed", type=int, default=20260707)
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)

    accounts = build_accounts(rng, args.accounts)
    opportunities = build_opportunities(rng, accounts, args.opportunities)
    invoices = build_invoices(rng, opportunities, args.invoices)
    touches = build_marketing_touches(rng, accounts, args.touches)
    gl = build_finance_gl(rng)

    write_csv(accounts, RAW_DIR / "crm_accounts.csv")
    write_csv(opportunities, RAW_DIR / "crm_opportunities.csv")
    write_csv(invoices, RAW_DIR / "erp_invoices.csv")
    write_csv(gl, RAW_DIR / "finance_gl_summary.csv")
    write_csv(touches, RAW_DIR / "marketing_touches.csv")


if __name__ == "__main__":
    main()

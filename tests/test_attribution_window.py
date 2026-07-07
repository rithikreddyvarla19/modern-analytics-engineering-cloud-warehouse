import pandas as pd


def test_first_touch_window_uses_90_days_before_opportunity_creation():
    opportunity_created = pd.Timestamp("2026-04-15")
    touches = pd.DataFrame(
        {
            "campaign_id": ["OLD", "VALID_FIRST", "VALID_SECOND"],
            "touch_date": pd.to_datetime(["2025-12-31", "2026-02-01", "2026-03-20"]),
        }
    )

    eligible = touches.loc[
        (touches["touch_date"] >= opportunity_created - pd.Timedelta(days=90))
        & (touches["touch_date"] <= opportunity_created)
    ].sort_values("touch_date")

    assert eligible.iloc[0]["campaign_id"] == "VALID_FIRST"
    assert "OLD" not in set(eligible["campaign_id"])

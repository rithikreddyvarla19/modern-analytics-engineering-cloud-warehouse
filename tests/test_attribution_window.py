import pandas as pd

from analytics.attribution import eligible_first_touch


def test_first_touch_window_uses_90_days_before_opportunity_creation():
    opportunity_created = pd.Timestamp("2026-04-15")
    touches = pd.DataFrame(
        {
            "campaign_id": ["OLD", "VALID_FIRST", "VALID_SECOND"],
            "touch_date": pd.to_datetime(["2025-12-31", "2026-02-01", "2026-03-20"]),
        }
    )

    first = eligible_first_touch(touches, opportunity_created)

    assert first is not None
    assert first["campaign_id"] == "VALID_FIRST"


def test_first_touch_returns_none_without_eligible_rows():
    touches = pd.DataFrame({"campaign_id": ["OLD"], "touch_date": ["2025-01-01"]})
    assert eligible_first_touch(touches, pd.Timestamp("2026-04-15")) is None

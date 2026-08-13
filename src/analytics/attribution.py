from __future__ import annotations

import pandas as pd


def eligible_first_touch(
    touches: pd.DataFrame, opportunity_created: pd.Timestamp, window_days: int = 90
) -> pd.Series | None:
    """Return the earliest touch in the closed attribution window."""
    missing = sorted({"touch_date", "campaign_id"} - set(touches.columns))
    if missing:
        raise ValueError(f"touch data is missing columns: {', '.join(missing)}")
    if window_days < 1:
        raise ValueError("window_days must be positive")
    dates = pd.to_datetime(touches["touch_date"], errors="coerce")
    if dates.isna().any():
        raise ValueError("touch_date contains invalid timestamps")
    eligible = touches.loc[
        dates.between(opportunity_created - pd.Timedelta(days=window_days), opportunity_created)
    ].copy()
    if eligible.empty:
        return None
    eligible["touch_date"] = dates.loc[eligible.index]
    return eligible.sort_values(["touch_date", "campaign_id"], kind="stable").iloc[0]

import sys
import pandas as pd
sys.path.insert(0, "src")
from features import build, seconds


def sample():
    return pd.DataFrame({
        "creator": "CR-1", "video_id": range(8), "title": "Top 5 tips?",
        "published": pd.date_range("2025-01-01", periods=8, freq="7D").astype(str),
        "duration": "PT2M", "views": [100, 110, 120, 130, 140, 150, 160, 170],
        "subscribers_now": 1000, "collected_at": "2026-01-01"})


def test_duration():
    assert seconds("PT1H2M3S") == 3723


def test_no_leakage():
    changed = sample()
    changed.loc[7, "views"] = 10**9  # changing a result must not change its inputs
    assert build(sample()).iloc[-1]["log_base"] == build(changed).iloc[-1]["log_base"]

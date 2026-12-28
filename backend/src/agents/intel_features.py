"""Influencer Intel features, shared by evaluation and the live app.

Only the creator's history is used: the next post's title and tags
do not exist yet when a plan is made.
"""
from datetime import datetime
from typing import List, Tuple

import numpy as np

CAT_MAP = {
    "entertainment": 0, "gaming": 1, "music": 2, "people & blogs": 3,
    "howto & style": 4, "education": 5, "science & technology": 6,
    "news & politics": 7, "sports": 8, "comedy": 9,
    "film and animation": 10, "nonprofits & activism": 11,
}

NUMERIC_FEATURES = [
    "log_median_views_10",
    "log_mean_views_10",
    "cv_views_10",
    "std_log_views_10",
    "iqr_log_views_10",
    "p25_minus_med_log_10",
    "p75_minus_med_log_10",
    "mean_rev_10_vs_30",
    "mean_rev_10_vs_60",
    "median_engagement_10",
    "log_days_since_last",
    "posts_last_28d",
    "log_recent_growth",
    "category_enc",
    "last_vs_usual",
    "last3_vs_usual",
    "log_views_slope",
    "recent_hit_rate",
    "usual_vs_long",
    "long_std_log",
    "engagement_change",
    "log_span_10",
]

def make_numeric_row(
    target_dt: datetime,
    hist_10: List[Tuple[datetime, int, float]],
    hist_30_vals: np.ndarray,
    hist_60_vals: np.ndarray,
    recent_28d_count: int,
    category: str,
) -> np.ndarray:
    """Strictly leak-free mean-reversion + cadence + volatility features (zero follower/price leakage)."""
    views = np.array([h[1] for h in hist_10], dtype=float)
    engs = np.array([h[2] for h in hist_10], dtype=float)
    med10 = float(np.median(views))
    mean10 = float(np.mean(views))
    std10 = float(np.std(views)) if len(views) > 1 else 0.0
    log10 = np.log1p(np.maximum(0.0, views))
    std_log = float(np.std(log10)) if len(log10) > 1 else 0.0
    q25, q75 = np.percentile(log10, [25, 75]) if len(log10) >= 2 else (float(log10[0]), float(log10[0]))
    med30 = float(np.median(hist_30_vals)) if len(hist_30_vals) > 0 else med10
    med60 = float(np.median(hist_60_vals)) if len(hist_60_vals) > 0 else med30
    days_since_last = max(0, (target_dt - hist_10[-1][0]).days)

    r4 = [h[1] for h in hist_10 if (target_dt - h[0]).days <= 28]
    p4 = [h[1] for h in hist_10 if 28 < (target_dt - h[0]).days <= 56]
    growth = (float(np.mean(r4)) + 1.0) / (float(np.mean(p4)) + 1.0) if (r4 and p4) else 1.0
    growth = float(np.clip(growth, 0.05, 20.0))

    usual_log = np.median(log10)
    long_log = np.log1p(np.asarray(hist_60_vals, dtype=float)) if len(hist_60_vals) else log10
    slope = np.polyfit(np.arange(len(log10)), log10, 1)[0] if len(log10) > 1 else 0.0

    return np.array([
        np.log1p(med10),
        np.log1p(mean10),
        std10 / (mean10 + 1.0),
        std_log,
        float(q75 - q25),
        float(q25 - np.log1p(med10)),
        float(q75 - np.log1p(med10)),
        float(np.log((med10 + 1.0) / (med30 + 1.0))),
        float(np.log((med10 + 1.0) / (med60 + 1.0))),
        float(np.median(engs)),
        np.log1p(days_since_last),
        float(recent_28d_count),
        float(np.log(growth)),
        float(CAT_MAP.get((category or "").lower(), 12)),
        log10[-1] - usual_log,
        np.median(log10[-3:]) - usual_log,
        slope,
        np.mean(log10 > np.median(long_log)),
        usual_log - np.median(long_log),
        np.std(long_log),
        engs[-3:].mean() - engs.mean(),
        np.log1p(max(0, (hist_10[-1][0] - hist_10[0][0]).days)),
    ], dtype=float)

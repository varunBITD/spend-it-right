"""Test the saved Influencer Intel model on 2024 videos. No retraining.

Run from backend/:  python -m src.test_newer ../zenodo_videos.xlsx
"""
import pickle
import re
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from src.agents.intel_features import make_numeric_row

HORIZON = timedelta(days=7)  # compare every video at the same age
POINT = re.compile(r"\((\d+), datetime\.datetime\(([\d, ]+), tzinfo")
CATEGORY = {1: "film and animation", 10: "music", 17: "sports", 20: "gaming",
            22: "people & blogs", 23: "comedy", 24: "entertainment", 25: "news & politics",
            26: "howto & style", 27: "education", 28: "science & technology",
            29: "nonprofits & activism"}


def day7(series):
    """(first seen, views 7 days later), or None if not tracked that long."""
    points = [(datetime(*map(int, t.split(","))), int(v)) for v, t in POINT.findall(str(series))]
    if not points:
        return None
    points.sort()
    start = points[0][0]
    ages = [(t - start).total_seconds() for t, _ in points]
    if ages[-1] < HORIZON.total_seconds():
        return None
    return start, int(np.interp(HORIZON.total_seconds(), ages, [v for _, v in points]))


def typical_engagement():
    """The sheet has no likes, so use the training data's median."""
    db = Path("data/spend_it_right_youniverse.db")
    if not db.exists():
        return 0.03
    with sqlite3.connect(db) as con:
        return float(pd.read_sql("select engagement_rate from posts", con).iloc[:, 0].median())


def main(path):
    df = pd.read_excel(path)
    df = df[df.blacklisted.isna()].drop_duplicates("video_id")
    parsed = df.view_timeseries.map(day7)
    df = df[parsed.notna()].copy()
    df["posted"] = [p[0] for p in parsed.dropna()]
    df["views"] = [p[1] for p in parsed.dropna()]
    engagement = typical_engagement()

    X, y, creators = [], [], []
    for creator, group in df.groupby("channel_title"):
        posts = sorted(zip(group.posted, group.views))
        category = CATEGORY.get(group.category.iloc[0], "")
        for posted, views in posts:
            # only videos whose 7-day result was already known
            past = [p for p in posts if p[0] <= posted - HORIZON]
            if len(past) < 10:
                continue
            hist = [(t, v, engagement) for t, v in past[-10:]]
            v30 = np.array([v for _, v in past[-30:]], dtype=float)
            v60 = np.array([v for _, v in past[-60:]], dtype=float)
            recent = sum(posted - timedelta(days=28) <= t < posted for t, _ in posts)
            X.append(make_numeric_row(posted, hist, v30, v60, recent, category))
            y.append(np.log((views + 1) / (np.median([v for _, v, _ in hist]) + 1)))
            creators.append(creator)
    if not y:
        sys.exit("No video has 10 earlier videos from the same channel.")

    with open("models/influencer_intel.pkl", "rb") as f:
        model = pickle.load(f)
    X, y = np.array(X), np.array(y)
    if len(model["feature_names"]) != X.shape[1]:
        sys.exit("Saved model is out of date: run reproduce.py first.")
    mid = model["model_median"].predict(X)
    low, high = model["model_lower"].predict(X), model["model_upper"].predict(X)
    low, high = (np.minimum(low, high) - model["conformal_q"],
                 np.maximum(low, high) + model["conformal_q"])

    gain = pd.DataFrame({"c": creators, "g": np.abs(y) - np.abs(y - mid)})
    groups = gain.groupby("c").g.agg(["sum", "count"]).to_numpy()
    rng = np.random.default_rng(42)
    boot = [s[:, 0].sum() / s[:, 1].sum()
            for s in (groups[rng.integers(0, len(groups), len(groups))] for _ in range(1000))]

    print(f"Test videos: {len(y):,}   creators: {len(groups)}")
    print(f"Model MAE:    {np.mean(np.abs(y - mid)):.4f}")
    print(f"Baseline MAE: {np.mean(np.abs(y)):.4f}")
    print(f"Improvement:  {gain.g.mean():+.4f}  (95% range {np.percentile(boot, 2.5):+.4f} "
          f"to {np.percentile(boot, 97.5):+.4f})")
    print(f"80% range coverage: {np.mean((y >= low) & (y <= high)):.1%}")


if __name__ == "__main__":
    main(sys.argv[1])

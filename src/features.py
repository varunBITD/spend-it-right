"""Features known BEFORE a video is posted."""
import re
import numpy as np
import pandas as pd

FEATURES = ["log_base", "past_std", "trend", "n_past", "gap_days", "duration_s",
            "is_short", "title_len", "has_number", "has_question", "hour", "weekday"]


def seconds(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", str(iso))
    if not m:
        return np.nan
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def build(df):
    df = df.copy()
    df["published"] = pd.to_datetime(df["published"], utc=True)
    collected = pd.to_datetime(df["collected_at"], utc=True)
    # drop very new videos: their views are still climbing
    df = df[(collected - df["published"]).dt.days >= 30]
    df = df.dropna(subset=["views"]).sort_values(["creator", "published"]).reset_index(drop=True)
    df["log_views"] = np.log1p(df["views"].astype(float))
    g = df.groupby("creator")["log_views"]
    # shift(1) means a video never sees its own result
    past = lambda n, f: g.transform(lambda x: getattr(x.shift(1).rolling(n, min_periods=3), f)())
    df["log_base"] = past(10, "median")   # creator's recent usual
    df["past_std"] = past(10, "std")
    df["trend"] = past(3, "mean") - df["log_base"]
    df["n_past"] = df.groupby("creator").cumcount()
    df["gap_days"] = df.groupby("creator")["published"].diff().dt.total_seconds() / 86400
    df["duration_s"] = df["duration"].map(seconds)
    df["is_short"] = (df["duration_s"] <= 180).astype(int)
    title = df["title"].fillna("").astype(str)
    df["title_len"] = title.str.len()
    df["has_number"] = title.str.contains(r"\d").astype(int)
    df["has_question"] = title.str.contains(r"\?").astype(int)
    df["hour"] = df["published"].dt.hour
    df["weekday"] = df["published"].dt.weekday
    df["target"] = df["log_views"] - df["log_base"]  # better or worse than usual
    return df.dropna(subset=["log_base"]).reset_index(drop=True)

"""Train Influencer Intel and run the four checks. Run: python src/train.py"""
import os
import joblib
import numpy as np
import pandas as pd
import lightgbm as lgb
from features import FEATURES, build

BUDGET = 1_000_000


def split_by_time(df):
    a, b = df["published"].quantile([0.6, 0.8])
    return (df[df.published <= a], df[(df.published > a) & (df.published <= b)],
            df[df.published > b])


def predict(bundle, df):
    """Add low / mid / high predicted views."""
    out = df.copy()
    raw = np.sort(np.column_stack([m.predict(df[FEATURES]) for m in bundle["models"]]), axis=1)
    raw[:, 0] -= bundle["widen"]
    raw[:, 2] += bundle["widen"]
    raw.sort(axis=1)
    for i, name in enumerate(["low", "mid", "high"]):
        out[name] = np.expm1(raw[:, i] + df["log_base"].to_numpy()).clip(0)
    return out


def fit(train, calib):
    models = [lgb.LGBMRegressor(objective="quantile", alpha=q, n_estimators=300,
                                learning_rate=0.02, num_leaves=15, min_child_samples=40,
                                random_state=42, verbose=-1).fit(train[FEATURES], train["target"])
              for q in (0.1, 0.5, 0.9)]
    # calibrate the 80% range on data the models have not seen
    lo, hi = models[0].predict(calib[FEATURES]), models[2].predict(calib[FEATURES])
    err = np.maximum(lo - calib["target"], calib["target"] - hi)
    level = min(1, np.ceil((len(err) + 1) * 0.8) / len(err))
    return {"models": models, "widen": float(np.quantile(err, level))}


def median_ape(real, guess):
    return float(np.median(np.abs(guess - real) / np.maximum(real, 1)) * 100)


def pick(table, order):
    spent, chosen = 0, []
    for i, row in table.sort_values(order, ascending=False).iterrows():
        if spent + row["price"] <= BUDGET:
            spent += row["price"]
            chosen.append(i)
    picks = table.loc[chosen]
    return len(picks), spent, picks["views"].sum()


def main():
    df = build(pd.read_csv("data/videos.csv"))
    train, calib, test = split_by_time(df)
    print(f"Rows: train {len(train)}, calibration {len(calib)}, test {len(test)}")
    bundle = fit(train, calib)
    p = predict(bundle, test)

    print("\n1-2. Median % error on later posts (lower is better)")
    print(f"   Our model:              {median_ape(p.views, p.mid):.1f}%")
    print(f"   Creator recent median:  {median_ape(p.views, np.expm1(p.log_base)):.1f}%")
    if os.path.exists("data/llm_guesses.csv"):
        both = p.merge(pd.read_csv("data/llm_guesses.csv"), on="video_id")
        print(f"   On {len(both)} LLM rows: model {median_ape(both.views, both.mid):.1f}%, "
              f"LLM {median_ape(both.views, both.guess):.1f}%")
    sample = p.sample(min(50, len(p)), random_state=42).copy()
    sample["usual_views"] = np.expm1(sample.log_base).round()
    sample[["video_id", "title", "usual_views", "duration_s", "published"]].to_csv(
        "data/llm_prompts.csv", index=False)

    covered = ((p.views >= p.low) & (p.views <= p.high)).mean()
    print(f"\n3. Real results inside the 80% range: {covered:.1%}")

    # one "next post" per creator. Prices are SIMULATED.
    one = p.sort_values("published").groupby("creator").head(1).copy()
    one["price"] = (one["subscribers_now"].fillna(0) * 0.25).clip(lower=25000)
    one["value"] = one["mid"] / one["price"]
    print("\n4. Plan test with SIMULATED prices (creators, spend, real views)")
    for name, col in [("Our picks", "value"), ("Most followed", "subscribers_now")]:
        n, spent, views = pick(one, col)
        print(f"   {name:14s} {n:3d}  Rs {spent:,.0f}  {views:,.0f}")

    joblib.dump(bundle, "data/model.joblib")
    print("\nSaved data/model.joblib")


if __name__ == "__main__":
    main()

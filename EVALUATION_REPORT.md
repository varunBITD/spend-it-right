# Appendix Evaluation & Ablation Report — Spend It Right (YouNiverse)

Generated: `2026-12-28T02:59:10.463703` | Backend DB: `spend_it_right_youniverse.db` | Model: `lightgbm` | Seed: `42`

## 1. Influencer Intel (Pages 12–13, 16)
- **Leak-free features:** `follower_count` and `price_band` **excluded** from model inputs.
- **Conformal CQR calibration (tuning window):** `Q = +0.1995`
- **Raw coverage (seen, before CQR):** `72.95%`
- **Calibrated 80% coverage (final test, seen+unseen):** **`80.79%`** (target `75%–85%`: **PASS**)
- **Mean interval width:** `2.7560` vs. baseline `[p10, p90]` width `2.8637` (**NARROWER**)

| Slice | Posts | Creators | Model MAE | Usual Baseline MAE | Mean Improvement | 95% Bootstrap CI (1,000×) | Clear Win | Coverage |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- | :---: | ---: |
| Seen (later posts) | 11,791 | 435 | `0.8750` | `0.8820` | `+0.0069` | `[-0.0089, +0.0208]` | NO | `80.50%` |
| Unseen (full history) | 1,481 | 48 | `0.7561` | `0.7508` | `-0.0053` | `[-0.0256, +0.0156]` | NO | `83.12%` |
| Unseen (3-post cold-start, report only) | 1,481 | 48 | `0.7744` | `0.7508` | `-0.0236` | `[-0.0492, +0.0034]` | NO | `74.88%` |

## 2. Trend Scout (Pages 14, 16)
Average top-10 topics landing in the actual fastest-growing 20% across 5 weekly plan dates:
- **Trend Scout:** **`1.00 / 10`**
- **Last month's fastest growers baseline:** `4.60 / 10` (beats: **NO**)
- **Random choice baseline:** `2.00 / 10` (beats: **NO**)

## 3. Campaign Auditor (Pages 14, 16)
20 random draws of 50 creators with 10 planted anomalies per draw (3 spikes ×5, 3 gaps, 4 topic swaps):
- **Campaign Auditor:** **`6.35 / 10`**
- **Consecutive-jump baseline:** `1.60 / 10`
- **Breakdown by anomaly type:** spike `0.15 / 3`, gap `2.20 / 3`, topic_swap `4.00 / 4`

## 4. Spending Plan & Per-Agent Ablation (Pages 15–16)
Brief: **Budget Gaming Headset (YouNiverse)** | Budget: ₹10,00,000 per plan date (5 weekly dates, 20% altered creators earn 0):

| Variant | Total Realized Views (5 Dates) |
| :--- | ---: |
| **Full Multi-Agent Plan** | **12,403,989** |
| Most-Followed Baseline | 10,295,509 |
| Planner Baseline (No Agents) | 11,410,188 |
| Ablation: − Trend Scout | 12,403,989 |
| Ablation: − Influencer Intel | 12,155,369 |
| Ablation: − Campaign Auditor | 11,447,255 |

- Beats Most-Followed Baseline: **YES**
- Beats Planner Baseline: **YES**

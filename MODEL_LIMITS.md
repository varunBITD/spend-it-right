# Influencer Intel: results and limits
- Inputs come from the creator's earlier posts only, the same in testing and in the app.
- Seen creators: MAE 0.8537 vs usual baseline 0.8820. Clear win.
- Unseen creators, full history: MAE 0.7425 vs 0.7508. Not a clear win.
- Unseen creators, 3 posts: MAE 0.7754 vs 0.7508. Worse than baseline, so do not trust it for new creators.
- 80% range coverage: 80.88%.
- New features were compared on the tuning window. The final test had already been run on earlier versions, so treat it as slightly optimistic.

## Stress test on 2024 videos (no retraining)
- 3,902 videos, 276 creators; views compared at 7 days.
- MAE 1.2415 vs usual baseline 1.2854; improvement +0.0439 (95% range +0.0113 to +0.0839).
- 80% range coverage: 75.8%.
- Publish date is assumed to be the first recorded view time, engagement is a 2019 median, and channel histories may be incomplete.
- Source: Zenodo record 14602718, CC BY 4.0.

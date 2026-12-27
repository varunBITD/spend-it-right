"""The live app must build the same inputs the model was trained on."""
from datetime import datetime, timedelta

import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from src.agents.influencer_intel import InfluencerIntel
from src.agents.intel_features import NUMERIC_FEATURES, make_numeric_row
from src.data.schema import Base, Creator, Post


def test_live_features_match_training(tmp_path):
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    now = datetime(2019, 9, 1)
    with Session(engine) as session:
        creator = Creator(platform_id="x", follower_count_date=now, username="c1", platform="youtube", category="gaming",
                          follower_count=50000)
        session.add(creator)
        session.flush()
        hist = []
        for i in range(70):
            posted = now - timedelta(days=8 + 5 * (69 - i))
            views, eng = 1000 + 37 * i, 0.01 + i / 10000
            hist.append((posted, views, eng))
            session.add(Post(creator_id=creator.id, platform_post_id=str(i), posted_at=posted,
                             result_metric=views, engagement_rate=eng))
        session.commit()

        intel = InfluencerIntel(session, model_path=str(tmp_path / "m.pkl"))
        features = intel._extract_features(creator.id, now, [])
        live = intel._build_extended_vector(creator.id, now, features, len(NUMERIC_FEATURES))[0]

        views = np.array([h[1] for h in hist], dtype=float)
        recent = sum(h[0] >= now - timedelta(days=28) for h in hist)
        train = make_numeric_row(now, hist[-10:], views[-30:], views[-60:], recent, "gaming")
        assert np.allclose(live, train)

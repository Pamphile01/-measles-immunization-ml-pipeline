"""
tests/test_features.py
Phase 22 - Automated Testing

Tests for build_features() in features.py - verifies the feature
engineering logic that feeds every ML model in this project.
"""

import sys
import os
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from features import build_features


def make_sample_df():
    """
    Build a small, controlled DataFrame by hand - 5 years of data
    for one country - so at least the later rows have enough
    history for lag_1, lag_2, and rolling_mean_3 to be computed.
    """
    return pd.DataFrame({
        "country_code": ["RWA", "RWA", "RWA", "RWA", "RWA"],
        "year": [2016, 2017, 2018, 2019, 2020],
        "coverage_percent": [85.0, 88.0, 90.0, 92.0, 88.0]
    })


def test_build_features_creates_expected_columns():
    df = make_sample_df()
    result = build_features(df)

    for col in ["lag_1", "lag_2", "rolling_mean_3", "year_index"]:
        assert col in result.columns


def test_build_features_drops_incomplete_rows():
    df = make_sample_df()
    result = build_features(df)

    # With 5 years of input, only rows with 3 full years of prior
    # history survive - confirmed: 2019 and 2020 remain, 2016-2018
    # get dropped.
    assert len(result) == 2
    assert set(result["year"]) == {2019, 2020}


def test_lag_1_matches_prior_year_value():
    df = make_sample_df()
    result = build_features(df)

    # lag_1 for the most recent surviving row (2020) should be
    # 2019's coverage_percent (92.0)
    last_row = result[result["year"] == 2020].iloc[0]
    assert last_row["lag_1"] == 92.0
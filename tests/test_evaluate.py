"""
tests/test_evaluate.py
Phase 22 - Automated Testing

Tests for compute_metrics() in evaluate.py - verifies the MAE,
RMSE, and R2 calculations that produced the reported model
comparison numbers in Phase 18.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from evaluate import compute_metrics


def test_perfect_predictions_give_zero_error():
    # If predictions exactly match actual values, MAE and RMSE
    # should both be 0, and R2 should be 1 (perfect fit)
    y_true = [10, 20, 30]
    y_pred = [10, 20, 30]

    metrics = compute_metrics(y_true, y_pred)

    assert metrics["MAE"] == 0
    assert metrics["RMSE"] == 0
    assert metrics["R2"] == 1


def test_mae_matches_hand_calculation():
    # actual: 10, 20, 30 | predicted: 12, 18, 33
    # errors: 2, 2, 3 -> MAE = (2 + 2 + 3) / 3 = 2.333...
    y_true = [10, 20, 30]
    y_pred = [12, 18, 33]

    metrics = compute_metrics(y_true, y_pred)

    assert round(metrics["MAE"], 3) == 2.333


def test_rmse_is_never_smaller_than_mae():
    # Mathematically, RMSE >= MAE always holds, for any set of
    # errors - a useful general sanity check, not just a specific
    # hand-calculated case
    y_true = [10, 20, 30, 40]
    y_pred = [12, 18, 33, 35]

    metrics = compute_metrics(y_true, y_pred)

    assert metrics["RMSE"] >= metrics["MAE"]
"""
evaluate.py
Phase 18 - Model Evaluation

Computes MAE, RMSE, and R2 for both the Linear Regression and
Random Forest models on the identical held-out test set, and
prints a side-by-side comparison.
"""

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from features import load_clean_data, build_features

FEATURE_COLS = ["lag_1", "lag_2", "rolling_mean_3", "year_index"]
TARGET_COL = "coverage_percent"


def load_and_split():
    """Identical split logic to model_linear.py / model_forest.py."""
    df = load_clean_data()
    df = build_features(df)

    train_df = df[df["year"] <= 2019].copy()
    test_df = df[df["year"] > 2019].copy()

    X_train = train_df[FEATURE_COLS]
    y_train = train_df[TARGET_COL]
    X_test = test_df[FEATURE_COLS]
    y_test = test_df[TARGET_COL]

    return X_train, X_test, y_train, y_test


def compute_metrics(y_true, y_pred):
    """Return MAE, RMSE, R2 as a dict."""
    mae = mean_absolute_error(y_true, y_pred)
    mse = mean_squared_error(y_true, y_pred)
    rmse = mse ** 0.5  # manual sqrt, avoids sklearn version issues with `squared=False`
    r2 = r2_score(y_true, y_pred)
    return {"MAE": mae, "RMSE": rmse, "R2": r2}


def main():
    X_train, X_test, y_train, y_test = load_and_split()

    # Linear Regression
    linear_model = LinearRegression()
    linear_model.fit(X_train, y_train)
    linear_preds = linear_model.predict(X_test)
    linear_metrics = compute_metrics(y_test, linear_preds)

    # Random Forest
    forest_model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    forest_model.fit(X_train, y_train)
    forest_preds = forest_model.predict(X_test)
    forest_metrics = compute_metrics(y_test, forest_preds)

    # Side-by-side comparison
    comparison = pd.DataFrame({
        "Linear Regression": linear_metrics,
        "Random Forest": forest_metrics
    })

    print("\n=== Model Comparison (test set, n =", len(y_test), ") ===")
    print(comparison.round(3))

    # Plain-language verdict
    better_r2 = comparison.loc["R2"].idxmax()
    better_mae = comparison.loc["MAE"].idxmin()
    print(f"\nHigher R2 (explains more variance): {better_r2}")
    print(f"Lower MAE (smaller typical error):   {better_mae}")


if __name__ == "__main__":
    main() 
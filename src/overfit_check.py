"""
overfit_check.py
Phase 19 - Overfitting Check

Compares TRAIN vs TEST performance for both models. A large gap
(train much better than test) signals overfitting; a small gap
signals the model generalizes well.
"""

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from features import load_clean_data, build_features

FEATURE_COLS = ["lag_1", "lag_2", "rolling_mean_3", "year_index"]
TARGET_COL = "coverage_percent"


def load_and_split():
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
    mae = mean_absolute_error(y_true, y_pred)
    rmse = mean_squared_error(y_true, y_pred) ** 0.5
    r2 = r2_score(y_true, y_pred)
    return {"MAE": mae, "RMSE": rmse, "R2": r2}


def train_vs_test_report(name, model, X_train, y_train, X_test, y_test):
    train_metrics = compute_metrics(y_train, model.predict(X_train))
    test_metrics = compute_metrics(y_test, model.predict(X_test))

    report = pd.DataFrame({"Train": train_metrics, "Test": test_metrics})
    report["Gap (Train - Test)"] = report["Train"] - report["Test"]

    print(f"\n=== {name}: Train vs Test ===")
    print(report.round(3))

    return report


def main():
    X_train, X_test, y_train, y_test = load_and_split()

    linear_model = LinearRegression()
    linear_model.fit(X_train, y_train)
    linear_report = train_vs_test_report(
        "Linear Regression", linear_model, X_train, y_train, X_test, y_test
    )

    forest_model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    forest_model.fit(X_train, y_train)
    forest_report = train_vs_test_report(
        "Random Forest", forest_model, X_train, y_train, X_test, y_test
    )

    # Compare R2 gaps directly, since R2 is the most intuitive "how much worse on unseen data"
    print("\n=== Overfitting Summary (R2 gap = Train R2 - Test R2) ===")
    print(f"Linear Regression R2 gap: {linear_report.loc['R2', 'Gap (Train - Test)']:.3f}")
    print(f"Random Forest R2 gap:     {forest_report.loc['R2', 'Gap (Train - Test)']:.3f}")


if __name__ == "__main__":
    main() 
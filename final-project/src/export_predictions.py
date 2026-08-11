"""
export_predictions.py
Supports Phase 20 Dashboard - Worksheet 4 (Actual vs Predicted)

Trains the Linear Regression model on the same train split used in
Phase 18/19, predicts on the held-out test set, and exports
country_code, year, actual, and predicted coverage to a CSV for
Tableau to visualize.
"""

import os
import pandas as pd
from sklearn.linear_model import LinearRegression

from features import load_clean_data, build_features

FEATURE_COLS = ["lag_1", "lag_2", "rolling_mean_3", "year_index"]
TARGET_COL = "coverage_percent"

OUTPUT_DIR = "data"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "actual_vs_predicted.csv")


def load_and_split():
    """Identical split logic to model_linear.py / evaluate.py."""
    df = load_clean_data()
    df = build_features(df)

    train_df = df[df["year"] <= 2019].copy()
    test_df = df[df["year"] > 2019].copy()

    X_train = train_df[FEATURE_COLS]
    y_train = train_df[TARGET_COL]
    X_test = test_df[FEATURE_COLS]
    y_test = test_df[TARGET_COL]

    return X_train, X_test, y_train, y_test, test_df


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    X_train, X_test, y_train, y_test, test_df = load_and_split()

    model = LinearRegression()
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    output = test_df[["country_code", "year"]].copy()
    output["actual"] = y_test.values
    output["predicted"] = predictions.round(2)

    output.to_csv(OUTPUT_PATH, index=False)

    print(f"Exported {len(output)} rows to {OUTPUT_PATH}")
    print("\nPreview:")
    print(output.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
"""
model_forest.py
Phase 17 - Random Forest Regressor (Model 2)

Trains a Random Forest on the same feature set and time-based split
used by the Linear Regression baseline (model_linear.py), so the two
models can be fairly compared in Phase 18.
"""

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from features import load_clean_data, build_features

FEATURE_COLS = ["lag_1", "lag_2", "rolling_mean_3", "year_index"]
TARGET_COL = "coverage_percent"


def load_and_split():
    """Load clean data, build features, and split exactly like model_linear.py."""
    df = load_clean_data()
    df = build_features(df)

    train_df = df[df["year"] <= 2019].copy()
    test_df = df[df["year"] > 2019].copy()

    X_train = train_df[FEATURE_COLS]
    y_train = train_df[TARGET_COL]
    X_test = test_df[FEATURE_COLS]
    y_test = test_df[TARGET_COL]

    return X_train, X_test, y_train, y_test, train_df, test_df


def train_random_forest(X_train, y_train):
    """Train a Random Forest with fixed, reproducible settings."""
    model = RandomForestRegressor(
        n_estimators=100,   # 100 trees, sklearn's sensible default
        random_state=42,    # reproducible results across runs
        n_jobs=-1           # use all available CPU cores
    )
    model.fit(X_train, y_train)
    return model


def show_feature_importances(model, feature_cols):
    """Print features ranked by how much the forest relied on them."""
    importances = pd.Series(model.feature_importances_, index=feature_cols)
    importances = importances.sort_values(ascending=False)

    print("\nFeature importances (Random Forest):")
    for feature, importance in importances.items():
        print(f"  {feature:<20} {importance:.4f}")

    return importances


def show_sample_predictions(model, X_test, y_test, test_df, n=10):
    """Print a handful of predictions vs. actual values for a sanity check."""
    preds = model.predict(X_test)

    sample = test_df[["country_code", "year"]].copy()
    sample["actual"] = y_test.values
    sample["predicted"] = preds
    sample["error"] = sample["predicted"] - sample["actual"]

    print(f"\nSample predictions (first {n} test rows):")
    print(sample.head(n).to_string(index=False))

    return preds


def main():
    X_train, X_test, y_train, y_test, train_df, test_df = load_and_split()

    print(f"Training rows: {len(X_train)}  |  Test rows: {len(X_test)}")

    model = train_random_forest(X_train, y_train)

    show_feature_importances(model, FEATURE_COLS)
    show_sample_predictions(model, X_test, y_test, test_df)

    print("\nRandom Forest trained. Formal metrics (R2 / MAE / RMSE) come in Phase 18.")


if __name__ == "__main__":
    main() 
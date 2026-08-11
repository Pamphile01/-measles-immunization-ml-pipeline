import pandas as pd
from sklearn.linear_model import LinearRegression

from features import load_clean_data, build_features


FEATURE_COLS = ["lag_1", "lag_2", "rolling_mean_3", "year_index"]
TARGET_COL = "coverage_percent"

TRAIN_MAX_YEAR = 2019   # train on years up to and including 2019
# test set is everything from 2020 onward (includes the COVID years)


def split_by_year(df):
    """
    Time-based split: train on older years, test on newer years.
    This mirrors reality (predict the future from the past) and
    avoids the leakage of a random split using future to predict past.
    """
    train = df[df["year"] <= TRAIN_MAX_YEAR]
    test = df[df["year"] > TRAIN_MAX_YEAR]

    X_train = train[FEATURE_COLS]
    y_train = train[TARGET_COL]
    X_test = test[FEATURE_COLS]
    y_test = test[TARGET_COL]

    print(f"Train rows: {len(train)} (years <= {TRAIN_MAX_YEAR})")
    print(f"Test rows:  {len(test)} (years > {TRAIN_MAX_YEAR})")
    return X_train, y_train, X_test, y_test, train, test


def train_linear_model(X_train, y_train):
    model = LinearRegression()
    model.fit(X_train, y_train)
    return model


if __name__ == "__main__":
    df = load_clean_data()
    features = build_features(df)

    X_train, y_train, X_test, y_test, train, test = split_by_year(features)

    model = train_linear_model(X_train, y_train)

    # Learned weights - one per feature - show how each input drives
    # the prediction. Positive = pushes prediction up, negative = down.
    print("\n=== Learned coefficients ===")
    for col, weight in zip(FEATURE_COLS, model.coef_):
        print(f"{col:>15}: {weight:.4f}")
    print(f"{'intercept':>15}: {model.intercept_:.4f}")

    # Predict on the unseen test set.
    predictions = model.predict(X_test)

    # Attach predictions next to reality for a first eyeball check.
    results = test[["country_code", "year", "coverage_percent"]].copy()
    results["predicted"] = predictions.round(1)
    results["error"] = (results["coverage_percent"] - results["predicted"]).round(1)

    print("\n=== Sample predictions vs reality (test set) ===")
    print(results.head(15).to_string(index=False))

    print(f"\nTest set size: {len(results)} predictions")
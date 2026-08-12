import pandas as pd

from db import get_connection


def load_clean_data():
    conn = get_connection()
    try:
        df = pd.read_sql("SELECT * FROM clean_measles_data", conn)
        return df
    finally:
        conn.close()


def build_features(df):
    # Sort is essential: lags only make sense on data ordered by
    # country first, then chronologically within each country.
    df = df.sort_values(["country_code", "year"]).reset_index(drop=True)

    grouped = df.groupby("country_code")["coverage_percent"]

    # lag_1: coverage the previous year (within the same country).
    # groupby(...).shift(1) moves each country's values down by one
    # row, so each row sees its own country's prior-year value and
    # never borrows from a different country.
    df["lag_1"] = grouped.shift(1)

    # lag_2: coverage two years prior.
    df["lag_2"] = grouped.shift(2)

    # rolling_mean_3: average of the previous 3 years (NOT including
    # the current year - shift(1) first, then roll, so we never leak
    # the value we are trying to predict into its own feature).
    df["rolling_mean_3"] = (
        grouped.shift(1).rolling(window=3).mean().reset_index(drop=True)
    )

    # year_index: years since 2000, a simple numeric time trend the
    # model can use (0 for 2000, 25 for 2025).
    df["year_index"] = df["year"] - 2000

    # Drop rows with missing engineered features. These are the
    # unavoidable early years of each country (no prior data to lag
    # from) - e.g. every country's year 2000-2001, and South Sudan's
    # first years. Keeping them would feed NaNs into the model.
    before = len(df)
    df = df.dropna(subset=["lag_1", "lag_2", "rolling_mean_3"]).reset_index(drop=True)
    after = len(df)
    print(f"Dropped {before - after} rows with incomplete history "
          f"({before} -> {after})")

    return df


if __name__ == "__main__":
    df = load_clean_data()
    features = build_features(df)

    print("\n=== Feature table sample ===")
    print(features[[
        "country_code", "year", "coverage_percent",
        "lag_1", "lag_2", "rolling_mean_3", "year_index"
    ]].head(10))

    print(f"\nFinal feature table shape: {features.shape}")
    print(f"Columns: {list(features.columns)}")

    # Sanity check: confirm no missing values remain in features
    print("\n=== Missing values per feature column ===")
    print(features[["lag_1", "lag_2", "rolling_mean_3", "year_index"]].isna().sum()) 
"""
save_model.py
Phase 20 - Finalize & Save the Model

Retrains the winning model (Linear Regression, per Phase 18-19
results) on the FULL dataset and saves it to disk, so downstream
consumers (dashboard, AI assistant, etc.) can load it without
retraining.
"""

import os
import json
import joblib
from sklearn.linear_model import LinearRegression

from features import load_clean_data, build_features

FEATURE_COLS = ["lag_1", "lag_2", "rolling_mean_3", "year_index"]
TARGET_COL = "coverage_percent"

MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "linear_model.joblib")
METADATA_PATH = os.path.join(MODEL_DIR, "model_metadata.json")


def main():
    os.makedirs(MODEL_DIR, exist_ok=True)

    # Load and prep the FULL dataset - no train/test split this time.
    # Evaluation already happened (Phase 18-19); this is the final,
    # deployed version, trained on everything available.
    df = load_clean_data()
    df = build_features(df)

    X_full = df[FEATURE_COLS]
    y_full = df[TARGET_COL]

    model = LinearRegression()
    model.fit(X_full, y_full)

    joblib.dump(model, MODEL_PATH)

    metadata = {
        "feature_cols": FEATURE_COLS,
        "target_col": TARGET_COL,
        "model_type": "LinearRegression",
        "trained_on_rows": len(X_full),
        "coefficients": dict(zip(FEATURE_COLS, model.coef_.tolist())),
        "intercept": model.intercept_
    }
    with open(METADATA_PATH, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"Model saved to: {MODEL_PATH}")
    print(f"Metadata saved to: {METADATA_PATH}")
    print(f"Trained on {len(X_full)} rows (full dataset, no holdout).")
    print("\nMetadata preview:")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main() 
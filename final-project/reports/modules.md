# Module Reference

Quick reference for every script in src/. For the full data flow between
these modules, see architecture.md.

## Data Pipeline

### features.py
Core data-loading and feature engineering module, imported by nearly
every other script.
- `load_clean_data()` - connects to PostgreSQL, loads clean_measles_data
- `build_features(df)` - adds lag_1, lag_2, rolling_mean_3, year_index;
  drops rows without 3 full years of prior history

### load_clean.py
Rebuilds clean_measles_data from raw_measles_data. Run once during
initial setup (Phase 12); not part of the regular pipeline afterward.

## Machine Learning

### model_linear.py
Trains the Linear Regression baseline model (Phase 16). Prints learned
coefficients and sample predictions.

### model_forest.py
Trains the Random Forest model (Phase 17). Prints feature importances
and sample predictions. Uses the same train/test split as model_linear.py.

### evaluate.py
Computes MAE, RMSE, R2 for both models on the same test set and prints
a side-by-side comparison (Phase 18). Contains `compute_metrics()`,
covered by tests/test_evaluate.py.

### overfit_check.py
Compares train vs. test performance for both models to check for
overfitting (Phase 19). Confirmed Random Forest overfits more than
Linear Regression (R2 gap of 0.147 vs 0.044).

### save_model.py
Retrains the winning model (Linear Regression) on the full dataset and
saves it to models/linear_model.joblib, with metadata in
models/model_metadata.json (Phase 20 prep).

### export_predictions.py
Generates data/actual_vs_predicted.csv from the test-set predictions,
used by the Tableau "Actual vs Predicted" worksheet.

## AI Assistant

### ai_assistant.py
Natural-language-to-SQL assistant (Phase 21), built on the Groq API.
Key functions:
- `generate_sql(question)` - sends the question + schema to Groq, returns SQL
- `is_safe_select(sql)` - rejects any non-SELECT or chained/destructive
  SQL, independent of the LLM's own compliance. Covered by
  tests/test_ai_assistant.py.
- `run_query(sql)` - executes validated SQL against PostgreSQL
- `ask(question)` - orchestrates the full pipeline
- `main()` - interactive command-line loop

Requires GROQ_API_KEY and POSTGRES_PASSWORD in a local .env file
(not committed to git - see .gitignore).

## Tests (tests/)

- test_ai_assistant.py - 6 tests covering is_safe_select() safety logic
- test_features.py - 3 tests covering build_features() correctness
- test_evaluate.py - 3 tests covering compute_metrics() correctness

Run the full suite with: `pytest tests/ -v`

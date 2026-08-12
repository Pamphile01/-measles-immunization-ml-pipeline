# Architecture Overview

## Project
Measles Immunization Coverage Analysis (WHO Indicator WHS4_100)

## Business Question
How has measles immunization coverage among one-year-old children changed
across countries and over time, and can machine learning be used to predict
future immunization coverage based on historical WHO data?

## Data Flow

```
WHO API
   |
   v
Python extraction (extract.py)
   |
   v
Raw JSON
   |
   v
Validation
   |
   v
Raw PostgreSQL (raw_measles_data)
   |
   v
Cleaning (load_clean.py)
   |
   v
Clean PostgreSQL (clean_measles_data, 5051 rows)
   |
   +---------------------------+
   |                           |
   v                           v
Feature Engineering      region_lookup (WHO region mapping)
(features.py)                   |
   |                            v
   v                    CSV exports (data/)
Machine Learning                |
(model_linear.py,               v
 model_forest.py)         Tableau Dashboard
   |                      (published to Tableau Public)
   v
Evaluation (evaluate.py,
 overfit_check.py)
   |
   v
Final model saved
(models/linear_model.joblib)
   |
   v
AI Assistant (ai_assistant.py)
-- reads clean_measles_data + region_lookup directly via SQL,
   independent of the ML/Tableau branches above
```

## Key Design Decisions (see docs/decisions.md for full reasoning)
- **Model chosen:** Linear Regression (R2 = 0.845 on test set), over Random
  Forest (R2 = 0.829), which showed clear overfitting.
- **Tableau connection:** CSV-based, not live PostgreSQL, due to an ODBC
  driver installation issue. See decisions.md for details.
- **AI Assistant LLM provider:** Groq (Llama 3.3 70B), chosen for its free
  tier requiring no credit card.

## Database Tables
See docs/data_dictionary.md for full column-level detail.
- `clean_measles_data` - core cleaned dataset, 5051 rows
- `region_lookup` - WHO region mapping, 195 countries

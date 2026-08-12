# Measles Immunization Coverage Analysis

A Big Data final project analyzing global measles immunization coverage
among 1-year-olds, using WHO indicator **WHS4_100**. Covers a full
pipeline: PostgreSQL data engineering, exploratory data analysis, two
machine learning models with formal evaluation, a Tableau dashboard, and
an AI assistant that answers natural-language questions about the data.

**Business question:** How has measles immunization coverage among
one-year-old children changed across countries and over time, and can
machine learning be used to predict future immunization coverage based
on historical WHO data?

## Live Deliverables

- **Tableau Dashboard (published):** https://public.tableau.com/app/profile/mpuhwezimana.pamphile/viz/MeaslesImmunizationCoverageAnalysis-WHODataWHS4_100/MeaslesDashboard
- **AI Assistant:** run locally, see instructions below

## Project Structure

```
final-project/
  src/              All Python scripts (pipeline, ML, AI assistant)
  tests/            Automated tests (pytest)
  docs/             Architecture, data dictionary, module reference, design decisions
  data/             Exported CSVs (for Tableau)
  models/           Saved trained model + metadata
  requirements.txt  Python dependencies
  .env              Local secrets (NOT committed - see Setup below)
```

See `docs/architecture.md` for the full data flow diagram, and
`docs/modules.md` for what each script does.

## Setup

### 1. Clone the repo and create a virtual environment

```powershell
git clone <repo-url>
cd final-project
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set up PostgreSQL

Requires a local PostgreSQL instance with a database named
`who_immunization`, containing the `clean_measles_data` and
`region_lookup` tables. See `docs/data_dictionary.md` for the full
schema.

### 3. Create your `.env` file

Create a file named `.env` in the project root (this file is
git-ignored and must be created locally - it is never committed):

```
GROQ_API_KEY=your_groq_api_key_here
POSTGRES_PASSWORD=your_postgres_password_here
```

- Get a free Groq API key (no credit card required) at
  https://console.groq.com
- Use the same PostgreSQL password you use to connect via `psql -U postgres`

## Running the Project

### Train and evaluate the ML models

```powershell
python src/model_linear.py
python src/model_forest.py
python src/evaluate.py
python src/overfit_check.py
```

### Save the final model

```powershell
python src/save_model.py
```

### Export data for Tableau

```powershell
python src/export_predictions.py
```

(CSV exports for the dashboard are also generated via `psql \copy` -
see `docs/decisions.md` for details.)

### Run the AI Assistant

```powershell
python src/ai_assistant.py
```

Then type a question, for example:

```
Your question: What was Rwanda's coverage in 2020?
```

Type `quit` to exit.

### Run the automated test suite

```powershell
pytest tests/ -v
```

Expected: 12 tests passing, covering SQL safety validation, feature
engineering correctness, and evaluation metric accuracy.

## Key Results

| Model              | MAE   | RMSE  | R2    |
|---------------------|-------|-------|-------|
| Linear Regression    | 3.185 | 5.257 | 0.845 |
| Random Forest        | 3.288 | 5.521 | 0.829 |

**Linear Regression was selected** as the final model - it performed
marginally better on all three test metrics, and the overfitting check
(Phase 19) showed Random Forest's train-test performance gap was over
3x larger, indicating it was fitting noise rather than real structure.
Full reasoning in `docs/decisions.md`.

## Known Limitations

- Both models struggle to predict 2020-2021 coverage accurately, since
  no feature encodes external shocks like the COVID-19 pandemic.
- The Tableau dashboard uses CSV exports rather than a live PostgreSQL
  connection (see `docs/decisions.md` for why).

## Author

Pamphile Mpuhwezimana

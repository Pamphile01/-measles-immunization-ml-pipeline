\# Measles Immunization Coverage Analysis \& Prediction Pipeline



An end-to-end big data pipeline that ingests WHO measles immunization coverage data, cleans and models it to forecast future coverage rates, and surfaces the results through an interactive Tableau dashboard and a natural-language SQL assistant.



\## Overview



Measles immunization coverage is a key global health indicator, and understanding how it evolves and where it's at risk of dropping matters for public health planning. This project builds a full pipeline around WHO coverage data: from raw extraction and cleaning in PostgreSQL, through feature engineering and machine learning, to a dashboard and an AI assistant that lets anyone query the data in plain English.



\## Tech Stack



\- Database: PostgreSQL

\- Pipeline \& ML: Python (pandas, scikit-learn, joblib)

\- Visualization: Tableau

\- AI Assistant: Anthropic API (Claude) for natural-language-to-SQL querying

\- Testing: pytest



\## Pipeline Architecture



Raw WHO data (JSON) -> Extract \& Load -> PostgreSQL (clean\_measles\_data, region\_lookup) -> Clean \& Feature Engineering (lag features, regional joins) -> Model Training (Random Forest vs Linear Regression) -> Evaluation \& Overfit Check -> Export predictions -> Tableau Dashboard, and separately -> Natural Language Assistant (Claude API + SQL)



See reports/architecture.md for the full breakdown and reports/decisions.md for the reasoning behind key design choices.



\## Key Results



Two models were trained and compared to predict immunization coverage:



| Model | Test R2 | Notes |

|---|---|---|

| Linear Regression (selected) | 0.845 | Selected as final model - smaller train/test gap, more reliable |

| Random Forest | 0.829 | Higher variance; overfitting confirmed via train/test R2 comparison |



Key finding: lag\_1 (the prior year's coverage rate) is by far the strongest predictor in both models, indicating that immunization coverage is highly path-dependent - a country's recent trend is the best signal for where it's headed next.



Known limitation: both models struggle on 2020-2021 (COVID-era) data, since the pipeline doesn't yet include features that capture pandemic-related disruption. Addressing this is a natural next step.



The final model is saved to models/linear\_model.joblib, with full metadata in models/model\_metadata.json.



\## Dashboard



Four Tableau worksheets combine into a single dashboard: global trend over time, regional comparison, top 10 countries, and actual-vs-predicted coverage.



The full interactive workbook is in Tableau dashboard.twb. Screenshots are in reports/figures/.



\## Repository Structure



\- data/ - Cleaned CSV exports and raw pulls

\- models/ - Trained model + metadata

\- reports/ - Architecture, decisions, data dictionary, figures

\- src/ - Pipeline scripts (extract, clean, model, evaluate, AI assistant)

\- tests/ - Unit tests

\- Tableau dashboard.twb - Tableau workbook

\- requirements.txt

\- README.md



\## Running It Locally



python -m venv venv

venv\\Scripts\\activate

pip install -r requirements.txt

python src/run\_pipeline.py



Create a .env file with your PostgreSQL credentials and API keys (ANTHROPIC\_API\_KEY, GROQ\_API\_KEY, DB connection details) before running.



\## What's Next



\- Add shock-signal features to handle pandemic-era disruption

\- Wire up a live PostgreSQL to Tableau connection (currently CSV-based)

\- Expand the natural-language assistant's query coverage



\## Author



Pamphile Mpuhwezimana - @Pamphile01 on GitHub


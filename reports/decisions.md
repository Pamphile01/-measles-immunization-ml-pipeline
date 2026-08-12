# Design Decisions

Key choices made during this project, and the reasoning behind each -
useful reference for writing the PDF report and preparing for defense
questions.

## 1. Linear Regression over Random Forest (Phase 16-19)

**Decision:** Linear Regression is the model of record, saved and
deployed (models/linear_model.joblib).

**Why:** Linear Regression outperformed Random Forest on all three test
metrics (MAE 3.185 vs 3.288, RMSE 5.257 vs 5.521, R2 0.845 vs 0.829).
The overfitting check (Phase 19) confirmed why: Random Forest's train-test
R2 gap (0.147) was over 3x larger than Linear Regression's (0.044),
meaning its extra flexibility was fitting training noise rather than
real structure. The feature set is small (4 features) and dominated by
one strongly linear signal (lag_1), leaving little non-linear structure
for a more complex model to exploit.

**Trade-off accepted:** Random Forest's flexibility could theoretically
help if more/richer features were added later (e.g. a COVID shock
indicator) - this was a data limitation, not a permanent verdict against
ensemble methods for this problem.

## 2. CSV-based Tableau connection instead of live PostgreSQL (Phase 20)

**Decision:** Tableau connects to CSV exports (data/*.csv) rather than
a live PostgreSQL connection.

**Why:** Attempting a live connection required installing the PostgreSQL
ODBC driver, which failed to download through Tableau's in-app prompt
and through the Tableau support site. Rather than block the whole
dashboard phase on a driver installation issue, the project switched to
`\copy` CSV exports, which Tableau's built-in Text File connector can
read with no additional driver.

**Trade-off accepted:** The dashboard reflects a snapshot at export time,
not a live view. If the pipeline is rerun with new data, the CSVs must
be manually re-exported and Tableau's data source refreshed.

## 3. region_lookup as a separate table, not a column on clean_measles_data

**Decision:** WHO region is stored in a separate `region_lookup` table,
joined by country_code, rather than added as a column directly on
clean_measles_data.

**Why:** A country's region does not change year to year, while
clean_measles_data has one row per country per year. Storing region
directly would duplicate the same value up to 26 times per country
(once per year). A separate lookup table follows standard relational
database normalization: store each fact once, join when needed.

## 4. Groq instead of the Anthropic API for the AI Assistant (Phase 21)

**Decision:** The AI Assistant (Phase 21) is built on Groq's API
(Llama 3.3 70B), not the Anthropic API originally planned.

**Why:** The project specification allows free, no-credit-card LLM
options: Google AI Studio/Gemini, Groq, or Ollama. Groq was chosen
because its Python package was already installed in the project
environment, it requires no credit card, and it offers fast response
times suitable for a live demo.

## 5. Two-layer SQL safety validation

**Decision:** The AI Assistant enforces SELECT-only queries at two
independent levels: (1) the system prompt instructs the LLM to only
generate SELECT statements, and (2) `is_safe_select()` independently
validates the generated SQL in code before execution, rejecting any
non-SELECT statement, chained statements, or destructive keywords.

**Why:** An LLM's compliance with prompt instructions is not a
guaranteed safety mechanism - it is a second, independent, code-level
check that protects the database even if the model ever generated
unsafe SQL despite instructions. This was verified directly with unit
tests (tests/test_ai_assistant.py) that bypass the LLM entirely and
test the validator function on crafted destructive SQL strings.

## 6. Tableau Public link instead of Tableau Server

**Decision:** The dashboard is published to Tableau Public (a free
public-sharing product) rather than Tableau Server/Cloud.

**Why:** Tableau Desktop Free Edition (used throughout this project)
cannot publish to a shareable link at all - that requires either a paid
Tableau Server/Cloud license or the separate free Tableau Public Desktop
application. Since the dataset (public WHO health statistics) contains
no sensitive or private information, Tableau Public was an appropriate,
free choice for producing a shareable link.

## Known Limitations (documented, not hidden)

- **COVID-era prediction accuracy:** Both ML models struggle to predict
  2020-2021 coverage accurately, because none of the four features
  (lag_1, lag_2, rolling_mean_3, year_index) encode any signal for
  external shocks like a pandemic. This is a feature-set limitation,
  not a model-selection issue - confirmed by both Linear Regression and
  Random Forest failing in the same years for the same underlying reason.
- **Top 10 Countries dashboard anomaly:** During Tableau development,
  the Top 10 Countries worksheet initially showed suspiciously uniform
  values (~78-80%) across all countries, traced to a Top-N filter being
  calculated across all years instead of the year-filtered dataset
  (fixed by adding the Year filter to Tableau's "Context"). Verify
  final tooltip values show genuine spread before final submission.

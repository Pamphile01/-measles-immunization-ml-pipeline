# Data Dictionary

## Table: clean_measles_data

The core cleaned dataset. One row per country per year.
Row count: 5051 (after cleaning; see docs/decisions.md for cleaning rules).

| Column            | Type    | Description                                                        | Example |
|-------------------|---------|----------------------------------------------------------------------|---------|
| id                | integer | Original WHO record ID, preserved from raw data (not regenerated)    | 8978657 |
| country_code      | text    | 3-letter ISO country code                                            | RWA     |
| year              | integer | Calendar year of the observation, range 2000-2025                    | 2020    |
| coverage_percent  | numeric | Measles immunization coverage among 1-year-olds, as a percentage (0-100). Source: WHO indicator WHS4_100 | 91.0    |
| parent_location   | text    | WHO's own broad geographic grouping, inherited from the raw API data (UNVERIFIED - confirm before final submission) | Africa  |

## Table: region_lookup

Maps each country to its official WHO region. Built manually in Phase 20
to support regional comparison in the Tableau dashboard. 195 rows, one
per country present in clean_measles_data - verified with a LEFT JOIN
check to confirm zero unmatched countries.

| Column        | Type | Description                                  | Example |
|---------------|------|-----------------------------------------------|---------|
| country_code  | text | 3-letter ISO country code (primary key)       | RWA     |
| who_region    | text | One of: AFRO, AMRO, EMRO, EURO, SEARO, WPRO   | AFRO    |

### WHO Region Codes Reference
| Code  | Region                        |
|-------|--------------------------------|
| AFRO  | African Region                 |
| AMRO  | Region of the Americas         |
| EMRO  | Eastern Mediterranean Region    |
| EURO  | European Region                |
| SEARO | South-East Asia Region          |
| WPRO  | Western Pacific Region          |

## Derived Feature Columns (created by features.py, not stored in DB)

These columns exist only in-memory, computed by `build_features()` for
ML training - they are not persisted to PostgreSQL.

| Column          | Description                                                            |
|-----------------|--------------------------------------------------------------------------|
| lag_1           | coverage_percent from 1 year prior, same country                        |
| lag_2           | coverage_percent from 2 years prior, same country                       |
| rolling_mean_3  | 3-year rolling average of coverage_percent, same country                |
| year_index      | Numeric representation of year, used as a raw time trend feature        |

Note: rows without 3 full years of prior history are dropped when these
features are computed (verified in tests/test_features.py).

## Exported CSV Files (data/)

| File                              | Contents                                                        | Source                          |
|------------------------------------|--------------------------------------------------------------------|-----------------------------------|
| clean_measles_data.csv             | Direct export of clean_measles_data                                | `\copy` from psql                |
| clean_measles_with_region.csv      | clean_measles_data JOINed with region_lookup on country_code       | `\copy` with SELECT ... JOIN     |
| actual_vs_predicted.csv            | Test-set predictions from the final Linear Regression model, 1170 rows | export_predictions.py       |

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

from db import get_connection

FIGURES_DIR = Path("reports/figures")
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def load_clean_data():
    conn = get_connection()
    try:
        df = pd.read_sql("SELECT * FROM clean_measles_data", conn)
        return df
    finally:
        conn.close()


def summarize(df):
    print("=== Overall summary ===")
    print(df.describe())

    print("\n=== Countries and years covered ===")
    print(f"Unique countries: {df['country_code'].nunique()}")
    print(f"Year range: {df['year'].min()} - {df['year'].max()}")

    print("\n=== Rows per country (completeness check) ===")
    rows_per_country = df.groupby("country_code").size()
    print(rows_per_country.describe())
    print(f"\nCountries with fewer than 20 years of data: "
          f"{(rows_per_country < 20).sum()}")


def find_outliers(df):
    print("\n=== Country with fewest years of data ===")
    rows_per_country = df.groupby("country_code").size()
    min_country = rows_per_country.idxmin()
    print(f"{min_country}: {rows_per_country.min()} years")
    print(df[df["country_code"] == min_country][["country_code", "year", "coverage_percent"]]
          .sort_values("year"))

    print("\n=== Lowest single coverage_percent value ===")
    min_row = df.loc[df["coverage_percent"].idxmin()]
    print(min_row[["country_code", "year", "coverage_percent", "parent_location"]])


def plot_distribution(df):
    plt.figure(figsize=(8, 5))
    sns.histplot(df["coverage_percent"], bins=20, kde=True)
    plt.title("Distribution of Measles Immunization Coverage (2000-2025)")
    plt.xlabel("Coverage (%)")
    plt.ylabel("Number of country-year records")
    plt.tight_layout()
    out_path = FIGURES_DIR / "coverage_distribution.png"
    plt.savefig(out_path)
    plt.close()
    print(f"\nSaved: {out_path}")


def plot_global_trend(df):
    yearly_avg = df.groupby("year")["coverage_percent"].mean()

    plt.figure(figsize=(10, 5))
    yearly_avg.plot(marker="o")
    plt.title("Global Average Measles Immunization Coverage Over Time")
    plt.xlabel("Year")
    plt.ylabel("Average Coverage (%)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    out_path = FIGURES_DIR / "global_trend.png"
    plt.savefig(out_path)
    plt.close()
    print(f"\nSaved: {out_path}")


def plot_regional_comparison(df):
    yearly_avg = df.groupby("year")["coverage_percent"].mean()
    print("\n=== Global average coverage by year ===")
    print(yearly_avg.round(2))

    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x="parent_location", y="coverage_percent")
    plt.title("Measles Coverage Distribution by WHO Region")
    plt.xlabel("WHO Region")
    plt.ylabel("Coverage (%)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    out_path = FIGURES_DIR / "regional_comparison.png"
    plt.savefig(out_path)
    plt.close()
    print(f"\nSaved: {out_path}")


def plot_top_bottom_countries(df, year=None):
    if year is None:
        year = df["year"].max()

    latest = df[df["year"] == year].sort_values("coverage_percent", ascending=False)
    top10 = latest.head(10)
    bottom10 = latest.tail(10)
    combined = pd.concat([top10, bottom10])

    plt.figure(figsize=(9, 8))
    colors = ["#2a9d8f"] * len(top10) + ["#e76f51"] * len(bottom10)
    plt.barh(combined["country_code"], combined["coverage_percent"], color=colors)
    plt.title(f"Top 10 and Bottom 10 Countries by Coverage ({year})")
    plt.xlabel("Coverage (%)")
    plt.ylabel("Country")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    out_path = FIGURES_DIR / "top_bottom_countries.png"
    plt.savefig(out_path)
    plt.close()
    print(f"\nSaved: {out_path}")


if __name__ == "__main__":
    df = load_clean_data()
    print(df.head())
    print(f"\nShape: {df.shape}")

    summarize(df)
    find_outliers(df)
    plot_distribution(df)
    plot_global_trend(df)
    plot_regional_comparison(df)
    plot_top_bottom_countries(df)
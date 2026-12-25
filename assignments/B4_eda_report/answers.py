"""Assignment B4, Part A: the numbers behind your EDA report.

data/air_quality.csv: daily PM2.5 (µg/m³) and temperature (°C) for four cities, 2024-2025.
Some pm25 values are missing (sensor gaps): ignore them, don't count them as zero.

    uv run pytest -v
"""

import pandas as pd


def load_air(path: str = "data/air_quality.csv") -> pd.DataFrame:  # keep
    """Given to you: the data with a real datetime `date` column."""
    return pd.read_csv(path, parse_dates=["date"])


def city_averages(air: pd.DataFrame, year: int) -> pd.Series:
    """Average PM2.5 per city in the given year, rounded to 1, highest first."""
    one_year = air[air["date"].dt.year == year]
    return one_year.groupby("city")["pm25"].mean().round(1).sort_values(ascending=False)


def worst_calendar_month(air: pd.DataFrame) -> str:
    """The calendar month name ("January"...) with the highest average PM2.5 across all cities and
    both years. Hint: group by air["date"].dt.month_name()."""
    monthly = air.groupby(air["date"].dt.month_name())["pm25"].mean()
    return monthly.idxmax()


def days_above(air: pd.DataFrame, threshold: float = 100.0) -> pd.Series:
    """For each city, the % of days WITH a reading whose PM2.5 is above threshold, rounded to 1,
    highest first."""
    readings = air.dropna(subset=["pm25"])
    share = (readings["pm25"] > threshold).groupby(readings["city"]).mean() * 100
    return share.round(1).sort_values(ascending=False)


def temperature_correlation(air: pd.DataFrame) -> pd.Series:
    """For each city, the Pearson correlation between temperature_c and pm25, rounded to 2,
    in city name order."""
    corr = air.groupby("city")[["temperature_c", "pm25"]].corr()
    return corr.xs("temperature_c", level=1)["pm25"].round(2).sort_index()


def year_over_year_change(air: pd.DataFrame, city: str, month: int) -> float:
    """% change in a city's average PM2.5 for one calendar month, from 2024 to 2025, rounded to 1.

    (avg_2025 - avg_2024) / avg_2024 * 100
    """
    rows = air[(air["city"] == city) & (air["date"].dt.month == month)]
    yearly = rows.groupby(rows["date"].dt.year)["pm25"].mean()
    return round(float((yearly[2025] - yearly[2024]) / yearly[2024] * 100), 1)

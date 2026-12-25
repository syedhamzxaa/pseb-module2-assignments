"""Validate: return a list of problems; an empty list means the data can go on."""

import pandas as pd

NUMERIC_COLUMNS = ["trip_distance", "fare_amount", "tip_amount", "payment_type", "passenger_count"]
TIME_COLUMNS = ["tpep_pickup_datetime", "tpep_dropoff_datetime"]
ZONE_COLUMNS = ["pickup_borough", "dropoff_borough", "pickup_service_zone", "dropoff_service_zone"]
REQUIRED_COLUMNS = NUMERIC_COLUMNS + TIME_COLUMNS + ZONE_COLUMNS
MIN_ROWS = 10_000


def check(df: pd.DataFrame) -> list[str]:
    """Check that the input has the right shape and types. Dirty values are left to `clean`."""
    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        return [f"missing columns: {', '.join(missing)}"]
    problems = []
    if len(df) < MIN_ROWS:
        problems.append(f"only {len(df)} rows, need at least {MIN_ROWS}")
    for column in NUMERIC_COLUMNS:
        if not pd.api.types.is_numeric_dtype(df[column]):
            problems.append(f"{column} is not numeric")
    for column in TIME_COLUMNS:
        if not pd.api.types.is_datetime64_any_dtype(df[column]):
            problems.append(f"{column} is not a datetime")
    unmatched = int(df[ZONE_COLUMNS].isna().any(axis=1).sum())
    if unmatched:
        problems.append(f"{unmatched} trips have a location id that is not in the zone table")
    return problems

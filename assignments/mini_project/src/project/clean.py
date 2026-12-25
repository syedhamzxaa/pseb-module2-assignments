"""Clean: one small function per problem, chained in clean_all. Each step logs what it removed."""

import logging

import pandas as pd

logger = logging.getLogger(__name__)

CARD = 1
MONTH_START = "2024-01-01"
MONTH_END = "2024-02-01"


def _keep(df: pd.DataFrame, mask: pd.Series, reason: str) -> pd.DataFrame:
    logger.info("removed %d rows: %s", int((~mask).sum()), reason)
    return df[mask]


def drop_duplicate_trips(df: pd.DataFrame) -> pd.DataFrame:
    return _keep(df, ~df.duplicated(), "exact duplicate")


def keep_month(df: pd.DataFrame) -> pd.DataFrame:
    pickup = df["tpep_pickup_datetime"]
    return _keep(df, (pickup >= MONTH_START) & (pickup < MONTH_END), "pickup outside January 2024")


def keep_card_payments(df: pd.DataFrame) -> pd.DataFrame:
    """Tips are only recorded for card payments."""
    return _keep(df, df["payment_type"] == CARD, "not paid by card")


def add_duration(df: pd.DataFrame) -> pd.DataFrame:
    seconds = (df["tpep_dropoff_datetime"] - df["tpep_pickup_datetime"]).dt.total_seconds()
    return df.assign(trip_duration_min=seconds / 60)


def keep_valid_durations(df: pd.DataFrame) -> pd.DataFrame:
    return _keep(df, df["trip_duration_min"].between(1, 180), "duration not 1-180 minutes")


def keep_valid_distances(df: pd.DataFrame) -> pd.DataFrame:
    mask = (df["trip_distance"] > 0) & (df["trip_distance"] <= 100)
    return _keep(df, mask, "distance not in 0-100 miles")


def keep_valid_fares(df: pd.DataFrame) -> pd.DataFrame:
    return _keep(df, df["fare_amount"].between(3, 500), "fare not $3-$500")


def keep_valid_tips(df: pd.DataFrame) -> pd.DataFrame:
    mask = (df["tip_amount"] >= 0) & (df["tip_amount"] <= df["fare_amount"])
    return _keep(df, mask, "tip negative or larger than the fare")


def fix_passenger_count(df: pd.DataFrame) -> pd.DataFrame:
    """Zero passengers is impossible: keep the trip but mark the count as missing."""
    count = df["passenger_count"]
    logger.info("set %d passenger counts of 0 to missing", int((count == 0).sum()))
    return df.assign(passenger_count=count.where(count > 0))


STEPS = [
    drop_duplicate_trips,
    keep_month,
    keep_card_payments,
    add_duration,
    keep_valid_durations,
    keep_valid_distances,
    keep_valid_fares,
    keep_valid_tips,
    fix_passenger_count,
]


def clean_all(df: pd.DataFrame) -> pd.DataFrame:
    for step in STEPS:
        df = step(df)
    logger.info("%d clean rows", len(df))
    return df.reset_index(drop=True)

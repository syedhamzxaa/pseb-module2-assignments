"""Features: build the model-ready table. Split before fitting anything."""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TARGET = "tip_pct"
SEED = 42
TEST_SIZE = 0.2
NUMERIC_FEATURES = [
    "trip_distance",
    "trip_duration_min",
    "fare_amount",
    "passenger_count",
    "pickup_hour",
    "pickup_weekday",
    "is_weekend",
    "is_rush_hour",
    "is_night",
    "avg_speed_mph",
    "fare_per_mile",
    "is_airport",
    "same_borough",
]
CATEGORICAL_FEATURES = ["pickup_borough", "dropoff_borough"]


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    pickup = df["tpep_pickup_datetime"]
    hour = pickup.dt.hour
    weekday = pickup.dt.day_of_week
    weekend = weekday >= 5
    return df.assign(
        pickup_hour=hour,
        pickup_weekday=weekday,
        is_weekend=weekend.astype(int),
        is_rush_hour=(~weekend & (hour.between(7, 9) | hour.between(16, 18))).astype(int),
        is_night=((hour >= 22) | (hour < 5)).astype(int),
    )


def add_trip_features(df: pd.DataFrame) -> pd.DataFrame:
    airport_zones = ["Airports", "EWR"]
    airport = df["pickup_service_zone"].isin(airport_zones) | df["dropoff_service_zone"].isin(
        airport_zones
    )
    speed = df["trip_distance"] / (df["trip_duration_min"] / 60)
    return df.assign(
        avg_speed_mph=speed.replace(np.inf, np.nan),
        fare_per_mile=df["fare_amount"] / df["trip_distance"],
        is_airport=airport.astype(int),
        same_borough=(df["pickup_borough"] == df["dropoff_borough"]).astype(int),
    )


def build_feature_table(df: pd.DataFrame) -> pd.DataFrame:
    """Features, the target and a train/test label. Columns that reveal the tip are left out."""
    enriched = add_trip_features(add_time_features(df))
    table = enriched[NUMERIC_FEATURES + CATEGORICAL_FEATURES].copy()
    table[TARGET] = df["tip_amount"] / df["fare_amount"] * 100
    _, test_index = train_test_split(table.index, test_size=TEST_SIZE, random_state=SEED)
    table["split"] = np.where(table.index.isin(test_index), "test", "train")
    return table


def build_preprocessor() -> ColumnTransformer:
    numeric = Pipeline(
        [("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]
    )
    categorical = Pipeline(
        [
            ("impute", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        [("num", numeric, NUMERIC_FEATURES), ("cat", categorical, CATEGORICAL_FEATURES)]
    )


def fit_preprocessor(table: pd.DataFrame) -> ColumnTransformer:
    """Fit on the training rows only."""
    return build_preprocessor().fit(table[table["split"] == "train"])

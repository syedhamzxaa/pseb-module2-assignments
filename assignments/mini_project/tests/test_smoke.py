"""Tests for extract, validate, clean, features and load. No internet or raw files needed."""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from project import clean, extract, features, load, validate


@pytest.fixture
def zones():
    return pd.DataFrame(
        {
            "LocationID": [1, 2],
            "Borough": ["Manhattan", "Queens"],
            "Zone": ["Midtown", "JFK Airport"],
            "service_zone": ["Yellow Zone", "Airports"],
        }
    )


@pytest.fixture
def trips():
    n = 10
    return pd.DataFrame(
        {
            "tpep_pickup_datetime": pd.date_range("2024-01-06 08:00", periods=n, freq="D"),
            "tpep_dropoff_datetime": pd.date_range("2024-01-06 08:20", periods=n, freq="D"),
            "trip_distance": [2.0] * n,
            "fare_amount": [20.0] * n,
            "tip_amount": [4.0] * n,
            "payment_type": [1] * n,
            "passenger_count": [1.0] * n,
            "PULocationID": [1] * n,
            "DOLocationID": [2] * n,
        }
    )


@pytest.fixture
def joined(trips, zones):
    return extract.join_zones(trips, zones)


def test_join_keeps_every_trip(trips, joined):
    assert len(joined) == len(trips)
    assert joined["dropoff_borough"].eq("Queens").all()


def test_missing_raw_file_gives_clear_message(tmp_path):
    config = {"raw_dir": str(tmp_path), "trips_file": "a.parquet", "zones_file": "b.csv"}
    with pytest.raises(FileNotFoundError, match="download_data.py"):
        extract.read_all(config)


def test_validate_reports_missing_columns(joined):
    problems = validate.check(joined.drop(columns="fare_amount"))
    assert problems == ["missing columns: fare_amount"]


def test_validate_reports_unknown_location(trips, zones, monkeypatch):
    monkeypatch.setattr(validate, "MIN_ROWS", 1)
    trips.loc[0, "PULocationID"] = 999
    problems = validate.check(extract.join_zones(trips, zones))
    assert problems == ["1 trips have a location id that is not in the zone table"]


def test_validate_reports_too_few_rows(joined):
    assert "need at least" in validate.check(joined)[0]


def test_clean_removes_bad_rows(joined):
    joined.loc[0, "payment_type"] = 2
    joined.loc[1, "fare_amount"] = -5
    joined.loc[2, "trip_distance"] = 0
    joined.loc[3, "tip_amount"] = 50
    joined.loc[4, "tpep_dropoff_datetime"] = joined.loc[4, "tpep_pickup_datetime"]
    assert len(clean.clean_all(joined)) == 5


def test_zero_passengers_becomes_missing(joined):
    joined.loc[0, "passenger_count"] = 0
    assert clean.fix_passenger_count(joined)["passenger_count"].isna().sum() == 1


def test_features_have_no_leaky_columns(joined):
    table = features.build_feature_table(clean.clean_all(joined))
    assert not {"tip_amount", "total_amount", "payment_type"} & set(table.columns)
    assert table["tip_pct"].eq(20).all()
    assert table["split"].value_counts().to_dict() == {"train": 8, "test": 2}
    assert table["is_airport"].eq(1).all()


def test_preprocessor_is_fitted_on_train_only(joined):
    table = features.build_feature_table(clean.clean_all(joined))
    table.loc[table["split"] == "test", "fare_amount"] = 1000
    fitted = features.fit_preprocessor(table)
    mean = fitted.named_transformers_["num"].named_steps["scale"].mean_
    assert mean[features.NUMERIC_FEATURES.index("fare_amount")] == 20


def test_save_round_trip(tmp_path):
    path = load.save(pd.DataFrame({"a": [1, 2]}), tmp_path / "x.parquet")
    assert pd.read_parquet(path)["a"].tolist() == [1, 2]

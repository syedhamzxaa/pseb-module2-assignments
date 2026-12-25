"""Extract: read the raw trips and zone files and join them."""

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def _require(path: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(f"missing raw file {path}: run `uv run python download_data.py`")
    return path


def join_zones(trips: pd.DataFrame, zones: pd.DataFrame) -> pd.DataFrame:
    """Add pickup and dropoff borough and service zone to every trip."""
    out = trips
    for prefix, key in [("pickup", "PULocationID"), ("dropoff", "DOLocationID")]:
        lookup = zones.rename(
            columns={
                "LocationID": key,
                "Borough": f"{prefix}_borough",
                "Zone": f"{prefix}_zone",
                "service_zone": f"{prefix}_service_zone",
            }
        )
        out = out.merge(lookup, on=key, how="left", validate="many_to_one")
    return out


def read_all(config: dict) -> pd.DataFrame:
    """Read the files named in the config, take a seeded sample of trips and join the zones."""
    raw_dir = Path(config["raw_dir"])
    trips = pd.read_parquet(_require(raw_dir / config["trips_file"]))
    zones = pd.read_csv(_require(raw_dir / config["zones_file"]), keep_default_na=False)
    logger.info("read %d trips and %d zones", len(trips), len(zones))
    sample_rows = config.get("sample_rows")
    if sample_rows and sample_rows < len(trips):
        trips = trips.sample(sample_rows, random_state=config["seed"])
        logger.info("sampled %d trips", len(trips))
    return join_zones(trips, zones)

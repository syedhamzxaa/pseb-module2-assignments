"""Download the raw files into data/raw/: uv run python download_data.py"""

from pathlib import Path
from urllib.request import urlretrieve

BASE = "https://d37ci6vzurychx.cloudfront.net"
FILES = {
    "yellow_tripdata_2024-01.parquet": f"{BASE}/trip-data/yellow_tripdata_2024-01.parquet",
    "taxi_zone_lookup.csv": f"{BASE}/misc/taxi_zone_lookup.csv",
}


def main() -> None:
    raw_dir = Path(__file__).parent / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        target = raw_dir / name
        if target.exists():
            print(f"{name}: already downloaded")
            continue
        print(f"{name}: downloading...")
        urlretrieve(url, target)


if __name__ == "__main__":
    main()

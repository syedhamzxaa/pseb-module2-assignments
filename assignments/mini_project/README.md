# What drives taxi tips in New York?

A small data pipeline and report on tip percentages for New York yellow taxi trips in January 2024.

## Data

| Source | Rows | Licence |
| --- | --- | --- |
| [NYC TLC yellow taxi trip records, January 2024](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) | 2,964,624 | NYC open data, NYC.gov terms of use |
| Taxi zone lookup table (same page) | 265 | NYC open data, NYC.gov terms of use |

The two are joined on the pickup and drop-off location ids. The pipeline takes a seeded sample of
300,000 trips (change `sample_rows` in `config.json`) and keeps 231,548 clean card-paid trips.

## How to run

```bash
uv sync
uv run python download_data.py            # about 50 MB
uv run python run_pipeline.py config.json # writes output/clean.parquet and output/features.parquet
uv run pytest -v
```

Then open `notebooks/eda.ipynb` and run all cells.

## Pipeline

`extract` (read, sample, join) → `validate` (stops on wrong input) → `clean` → `features` → `load`

## Key findings

- The median card tip is 26.3% of the fare.
- Trips up to 1 mile average 30.9%, compared with 17.7% for trips over 20 miles.
- Tips are highest at 18:00 (27.2%) and lowest at 05:00 (21.8%).
- Manhattan pickups average 25.9%, against 20.8% in Queens.
- Airport trips average 21.5%, against 25.7% for other trips.

Cleaning rules and counts are in [DECISIONS.md](DECISIONS.md), features in [FEATURES.md](FEATURES.md).

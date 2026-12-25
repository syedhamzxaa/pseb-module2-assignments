# Project proposal

**Team:** Syed Hamza (TRN-2026-005646)
**Question (one sentence):** What drives the tip percentage on New York yellow taxi trips?
**Why it matters (one sentence):** Tips are a large part of drivers' income, so knowing when and where they are higher is useful to them.

| Source | Link | Licence | Rows | How it joins to the others |
| --- | --- | --- | --- | --- |
| Yellow taxi trips, January 2024 | https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page | NYC open data, NYC.gov terms of use | 2,964,624 | PULocationID and DOLocationID |
| Taxi zone lookup | same page | NYC open data, NYC.gov terms of use | 265 | LocationID |

**Target for Module 3** (what a model could predict, and why that's useful): the tip as a percentage of the fare, to estimate which trips are likely to tip well.

**Risks** (missing data, size, licence, anything you're unsure about): cash tips are not recorded; the raw file is about 50 MB, so it is downloaded by a script and not committed; the pipeline works on a 300,000-trip sample.

**Who builds what:** Syed Hamza builds the pipeline, tests, analysis and documentation.

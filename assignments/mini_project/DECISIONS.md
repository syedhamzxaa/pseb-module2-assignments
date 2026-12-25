# Cleaning decisions

Counts are for the sample of 300,000 trips drawn with seed 42 from 2,964,624 trips in
`yellow_tripdata_2024-01.parquet`. The pipeline logs the same numbers. Steps run in this order, so a
row is counted only by the first rule that removes it. 231,548 rows remain.

| Table.column | What was wrong | What we did | Rows affected | Why |
| --- | --- | --- | --- | --- |
| trips (all) | exact duplicates | checked, none found | 0 | duplicates would count a trip twice |
| trips.tpep_pickup_datetime | pickups outside January 2024 | removed | 2 | the file is meant to cover one month |
| trips.payment_type | not paid by card | removed | 65,642 | cash tips are not recorded, so they would look like zero |
| trips duration | under 1 or over 180 minutes | removed | 1,447 | meter errors or forgotten meters |
| trips.trip_distance | 0 or over 100 miles | removed | 1,030 | impossible or not a normal city trip |
| trips.fare_amount | under $3 or over $500 | removed | 2 | refunds, disputes and entry errors |
| trips.tip_amount | negative or larger than the fare | removed | 329 | likely entry errors that would distort the tip percentage |
| trips.passenger_count | 0 passengers | set to missing, row kept | 2,545 | the rest of the trip is still valid; imputed later from training data |

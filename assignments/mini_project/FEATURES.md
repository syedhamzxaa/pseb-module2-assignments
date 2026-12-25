# Features

Target: `tip_pct` = tip_amount / fare_amount x 100. The table has a `split` column (80% train, 20%
test, seed 42). The preprocessor (imputing, scaling, one-hot encoding) is fitted on the training rows
only. `tip_amount`, `total_amount` and `payment_type` are left out. All features are known by the end
of the trip, when the passenger chooses the tip.

| Feature | How it's built | Why a model might use it | Leak check |
| --- | --- | --- | --- |
| trip_distance | from the meter | longer trips have lower tip percentages | known at drop-off |
| trip_duration_min | drop-off minus pickup | long trips have lower tip percentages | known at drop-off |
| fare_amount | from the meter | a high fare goes with a lower percentage | excludes the tip |
| passenger_count | from the trip record, 0 treated as missing | group size may affect tipping | known at pickup |
| pickup_hour | hour of pickup | tips vary through the day | known at pickup |
| pickup_weekday | day of week, Monday = 0 | weekly patterns | known at pickup |
| is_weekend | Saturday or Sunday | leisure and work trips may differ | known at pickup |
| is_rush_hour | weekday 07-09 or 16-18 | commuters may tip differently | known at pickup |
| is_night | 22:00-04:59 | late-night riders may tip differently | known at pickup |
| avg_speed_mph | distance / duration | proxy for traffic | known at drop-off |
| fare_per_mile | fare / distance | expensive per mile often means slow traffic | excludes the tip |
| is_airport | either end is an airport zone | airport trips have lower tip percentages | known from zones |
| same_borough | pickup and drop-off borough match | separates local from cross-borough trips | known at drop-off |
| pickup_borough | joined from the zone table | tips differ by area | known at pickup |
| dropoff_borough | joined from the zone table | tips differ by area | known at drop-off |

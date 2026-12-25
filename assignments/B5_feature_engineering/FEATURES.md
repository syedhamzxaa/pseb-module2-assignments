# Feature engineering notes

## 1. Which column leaks?

`price_per_sqft` leaks. It is the price divided by the area: multiplying it by `area_sqft` gives back
`price_pkr` to within 225 rupees on every row. A new listing has no price yet, so this value could not
be known. If it were kept, the test error would look better than it really is. In a check with the
same linear model, the mean absolute error fell from about Rs 3.16 million to about Rs 2.33 million
with the leak, a result that could not be repeated on real new listings.

## 2. Why predict log(price) instead of price?

![Histograms of price and log price](price_histogram.png)

The histogram of `price_pkr` has a long tail to the right: the median house is Rs 12.3 million, the
mean is Rs 14.5 million and the most expensive is Rs 98.5 million. A model trained on the raw price
would be pulled towards the few very expensive houses. After taking the log, the distribution is much
more symmetric (skew falls from 2.50 to 0.13), and errors are treated more as percentages, so cheap
and expensive houses are weighted more fairly.

## 3. Two favourite engineered features

- **total_rooms**: it has a correlation of 0.70 with price, so it is a strong, simple signal of how big
  a house is. It probably overlaps with area.
- **distance_band**: the median price per square foot is about Rs 8,247 for houses near the centre and
  Rs 6,804 for houses far from it. Bands let a linear model treat near, mid and far differently
  instead of forcing one straight line.

## 4. Stretch: how much better than the baseline?

| Model | Mean absolute error |
| --- | --- |
| Baseline (same prediction for every house) | Rs 6,709,000 |
| Linear regression | Rs 3,161,000 |

The linear model's error is Rs 3,548,000 lower, about 53% better than the baseline.

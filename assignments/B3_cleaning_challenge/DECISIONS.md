# Cleaning decisions

The raw file has 452 rows and the clean table has 416. Counts for single columns are measured on the
raw 452 rows, before duplicates are removed.

| Column | What was wrong | What I did | Rows affected | Why |
| --- | --- | --- | --- | --- |
| (whole table) | exact duplicate rows | dropped the extra copies | 12 | a repeated row adds no information and would count one answer twice |
| email | upper-case addresses | trimmed spaces and lower-cased | 40 | the same address must look the same to find repeat submissions |
| (whole table) | the same person answered twice | kept the latest response for each email | 24 | the latest answer is the person's current one |
| timestamp | two formats, one of them day-first with AM/PM | parsed both formats into real dates | 151 in the second format, 0 unreadable | dates must be comparable to find the latest response |
| age | blanks, words, impossible values, and formats such as "19 years" and "21.0" | kept the leading number; blank or outside 16-60 became missing | 9 missing, 2 reformatted | a wrong age is worse than an unknown one |
| city | nicknames, mixed case and extra spaces | mapped every spelling to one city name | 107 | otherwise one city is counted as several |
| monthly_spend | "Rs 5,000" and "3.5k" styles | removed "Rs" and commas; "k" means thousands | 237 (163 with "Rs", 74 with "k") | the column must be numeric; the result ranges from 2,000 to 29,750 |
| satisfaction | "4 stars" text and invalid values | kept whole numbers 1-5; everything else became missing | 138 with "star(s)", 8 missing | the scale only allows 1 to 5 |
| would_recommend | several spellings of yes and no, and blanks | standardised to "Yes" or "No"; blanks stay missing | 160 reworded, 10 missing | the column should have only two answers |

## Questions

1. Why did you clean `email` and `timestamp` **before** removing repeat submissions?

   Without lower-casing, `NOOR921@UNI.EDU.PK` and `noor921@uni.edu.pk` would look like two people.
   Without parsing, timestamps would be sorted as text in two different formats, so the row kept as
   "latest" could be the wrong one.

2. You set some ages to missing instead of dropping those rows. What would dropping them have cost?

   The clean table has 8 rows with a missing age. Dropping them would also throw away their valid
   city, spend, satisfaction and recommendation answers, and could bias the results if the people who
   typed a bad age differ from the others.

3. One respondent wrote satisfaction "3.5". Is treating it as missing the only reasonable choice?

   No. It could be rounded to 4 (or down to 3). The downside is that this invents an answer the
   respondent did not give and can push the average up or down.

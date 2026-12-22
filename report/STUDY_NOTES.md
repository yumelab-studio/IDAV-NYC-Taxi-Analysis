# NYC Yellow Taxi | Study notes

Can a similar-distance ride take twice as long at a different hour? And does the busiest pickup zone stay the same when we change how we count possible fare adjustments?

## Population and verification

We reconstructed the two [NYC TLC](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) Yellow Taxi files from the public source with the cleaning logic in this repository. Of 8,914,805 rows, the sequential screen removed 132,855 for nonpositive duration. Financial and quality summaries use both source months (8,781,950 retained records). For the temporal and geographic questions, 21 pickup timestamps outside the period leave **8,781,929** observations from May 1 through June 30, NYC local time. Motion checks leave 8,504,206.

The local replay uses source hashes and a fresh processing manifest. All nine notebooks executed and all 26 published tables matched within 1e−8 absolute numerical tolerance. This validates reported aggregates. Parquet encodings can differ from the original Drive release.

## RQ1 and RQ3 | Timing matters more than the daily total

At 18:00, recorded pickups averaged 10,805 per weekday and 8,834 per weekend day. Daily totals differed by 2,513 on average, with a Welch 95% interval from −6,974 to +12,001. The night, morning and evening contrasts all survive Bonferroni adjustment over seven comparisons. Daytime median speed was 2.05 mph lower on weekdays, averaged over daily medians. Use [the full table](tables/10_welch.csv) for intervals and adjusted p-values. Inference treats days as independent. Weekly dependence and the short observation period limit generalization.

The time series has 1,464 hour slots. The Pearson correlation between motion-eligible count and median speed was −0.858. Subtracting each weekday × hour mean from both variables reduced it to −0.474. This removes the usual weekly pattern but leaves route mix, weather and other common influences unresolved. In all 67 qualifying pickup zones, midday speed fell relative to nighttime. For the narrower 1–3 mile check the median decline was 44.1% in 46 qualifying zones.

## RQ2 | Geographic concentration and a fragile first place

The 263 polygons cover 8,763,761 pickups and 8,724,168 drop-offs. We count a mapped endpoint even if the opposite endpoint is missing. Of 8,781,929 records, 66,025 lack at least one mapped endpoint and 387,597 are mapped within-zone trips. That leaves **8,328,307** directed cross-zone records. Upper East Side South leads mapped drop-offs (344,853). The busiest directed cross-zone pair runs from Upper East Side South to Upper East Side North (52,832), versus 45,094 in reverse.

JFK to Manhattan accounts for 190,169 records versus 58,539 in reverse. LaGuardia to Manhattan accounts for 168,767 versus 73,885. Directional counts do not identify round trips, airport passengers or other transport modes. Zone totals also depend on zone size. Compare colors only within a view because each map rescales.

Of 136,169 repeated keys, 136,162 pairs net to less than one cent in absolute fare and 135,195 have both this property and opposite signs. A key matches vendor, pickup and drop-off timestamps, both zones and distance. The second row of each pair represents 1.55% of records. With no unique ride ID, this is evidence of possible adjustments only.

| Pickup zone | All records | One per key | Omit negative entry in opposite-sign offset pairs |
|---|---:|---:|---:|
| JFK Airport | 379,165 | 356,763 | 356,780 |
| Upper East Side South | 378,147 | 373,195 | 373,226 |

The leading zone changes under both checks. The RQ1 peak stays at 18:00 under the one-per-key check. Preserve the baseline and show both conclusions.

## RQ4 and RQ5 | Compare like records

For standard-rate weekday card pickups with positive fares and totals, motion eligibility and 2 ≤ miles < 3, median duration rises from 9.72 minutes at 05:00 to 19.92 at 11:00. Median meter fare rises from $13.50 to $18.40. Median distance is slightly shorter at 11:00 (2.38 versus 2.44 miles). These are separate groups of 2,147 and 26,624 records. The cash comparison also rises (9.43 to 19.94 minutes and $12.80 to $18.40). Different routes remain possible.

Legacy RQ4 uses (2,3] while RQ3, RQ5 and the joint view use [2,3). Among in-period positive card/cash fares, switching from the former to the latter changes n from 908,409 to 931,273 but leaves the median at $16.30 for each payment type. The first cost-per-mile point is exactly 0.5 mi. In the original fare chart the final bin is above 40 mi, while RQ5 includes 40 in that bin. Use consistent intervals for new comparisons.

Of 5,283,623 eligible card records, 4,943,107 have positive tips (93.56%). The median recorded tip rate is near 20% in most distance groups after limiting rates to 0–100% of pre-tip total. Cash tips are unobserved. Avoid comparing card and cash tip prevalence.

1,133,742 retained records have one or more review flags. Of 5,763,400 per-mile references, 447 cash records in the ≥40 mile stratum lack a 1,000-observation reference. Among 5,762,953 classified records the 1.5 IQR rule flags 307,723 (5.34%), including 87,258 beyond 3 IQR (1.51%). May and June rates were 5.70% and 4.94%. The monthly flag bar chart uses all retained records, so those percentages differ.

## Matched comparison

Of 2,147 early and 26,624 later weekday standard-rate card trips in [2,3) miles, 619 and 1,752 remain in 73 qualifying groups across 52 directed zone pairs. We calculated later minus earlier medians per pair and quarter-mile band, then took the unweighted median across groups. The time gap is +10.82 minutes and the fare gap is +$6.30. Coverage is selective. All [five matching rules](tables/11_matching_checks.csv) give positive median differences. The groups share zones and times, so these counts are descriptive.

## How to verify

Follow the [replay instructions](../README.md#reproduce-the-study). The default integrated notebook uses published summaries. The independent replay uses the four TLC inputs and re-creates the tables before running the integrated notebook. For original Drive handoff details see [the v1 notes](TEAM_DATASET_HANDOFF_v1.md).

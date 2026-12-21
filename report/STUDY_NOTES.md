# NYC Yellow Taxi | Study notes

Can a similar-distance ride take twice as long at a different hour? And does the busiest pickup zone stay the same when we change how we count possible fare adjustments?

## Population and verification

We reconstructed the two [NYC TLC](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) Yellow Taxi files from the public source with the cleaning logic in this repository. Of 8,914,805 rows, the sequential screen removed 132,855 for nonpositive duration. Financial and quality summaries use both source months (8,781,950 retained records). For the temporal and geographic questions, 21 pickup timestamps outside the period leave **8,781,929** observations from May 1 through June 30, NYC local time. Motion checks leave 8,504,206.

Verification against main at 240b662 used a separate reconstruction. The 14 committed CSVs from notebooks 04, 05, 07 and 08 were compared with regenerated tables. All values agreed to absolute tolerance 1e-9. Only Shapiro–Wilk diagnostics showed tiny numerical differences. The original Drive Parquet files were unavailable for byte comparison. For this replay only, 04 and 05 used the newly built fingerprints in an isolated working copy. The original checks in Git are unchanged. Notebook 06 remains a Drive publishing step. The local reconstruction is not a new team release.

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

## How to verify

Use the root README for setup. The local builder verifies raw hashes and counts. Run geography/study.py, then src/robustness.py and src/zone_sensitivity.py, then src/story_figure.py. The integrated notebook can run these in order. The review scripts write only aggregate outputs into the project. For the original financial notebooks use the exact 03 candidates. For the original time notebooks use data/v1. Review changes before publishing a new release.

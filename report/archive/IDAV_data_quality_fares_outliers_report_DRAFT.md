# NYC Yellow Taxi Trip Data — Data Quality, Fares, Tips & Outliers

**IDAV · University of Sarajevo · Report sections (DRAFT)**  
**Data period:** May–June 2025 · **Dataset status:** v1.0 source-month analysis. The original pre-release analysis used the same retained cohort.

## 1. Introduction

This study investigates data reliability and monetary characteristics of New York City yellow taxi trips using the public records published by the NYC Taxi & Limousine Commission (TLC). These sections establish the common dataset and address **RQ4:** fares, recorded tips and cost per mile by distance/time/payment type; and **RQ5:** invalid trips and statistical outliers under explicit rules.

## 2. Data and reproducibility

Two consecutive Yellow Taxi Parquet files (`yellow_tripdata_2025-05.parquet`, `yellow_tripdata_2025-06.parquet`) were obtained from the official TLC source. Trip-level timestamps, meter distance, rate types, payment codes, pickup/dropoff zones and monetary fields were used. Notebook 01 logs data provenance and quality; notebook 02 develops a draft policy; notebook 03 applies it to the full input. Notebooks 04 and 05 verify candidate Parquet checksums before analysis. Raw and full candidate trip-level data are omitted from Git, with instructions and lightweight aggregate outputs retained instead.

| Coverage | May 2025 | June 2025 | Both months |
|---|---:|---:|---:|
| Source records | 4,591,845 | 4,322,960 | **8,914,805** |
| Structurally excluded | 64,272 | 68,583 | **132,855** |
| Retained in v1.0 | 4,527,573 | 4,254,377 | **8,781,950** |

## 3. Structural validity and review flags

The v1.0 common-cleaning policy checks timestamps, strictly positive duration, recorded distance presence and negative distance, with a sequential, auditable exclusion log. All 132,855 excluded records in this run were associated with nonpositive duration (1.49% of source records). This is **not** a claim that no other possible errors exist. The candidate retained 98.51% of original trips.

Retained review flags include 600,802 negative metered fares, 272,480 zero-distance records, 2,793 trips exceeding the 80 mph review threshold, 528 trips exceeding 150 miles, and 2,488 trips exceeding 360 minutes. Flags overlap; their sums are not unique record counts. Including IQR screens, **1,133,742 distinct candidate trips (12.91%)** have at least one review flag. These are not deleted by notebook 05. Flex Fare and disputed/no-charge records are retained for general data review but excluded from ordinary card/cash metered-fare reference groups.

## 4. RQ4 — Metered fares and cost per mile

The conventional fare cohort includes positive, recorded metered fares and totals for card/cash transactions. **6,018,643 records** contribute to positive-distance fare comparisons, while **5,763,400** meet the more restrictive distance >= 0.5 miles and motion-quality requirements for fare per mile. Median metered fares increase with distance; among trips above 2 and up to 3 miles, the median is **$16.30** for both card and cash records. Median fare per mile generally falls through 40 miles and rises in the small group above 40 miles and should be interpreted by stratum rather than as one undifferentiated average. Figures RQ4.1 and RQ4.2 and their CSV tables provide exact breakdowns.

## 5. RQ4 — Recorded credit-card tipping

TLC records automatic card tips in `tip_amount`, **not cash tips**. The relevant card sample consists of **5,283,623** trips with eligible distance/hour observations; **4,943,107 (93.56%)** have a positive recorded card tip. This does not establish the true tipping prevalence. Most distance bins have a median recorded tip rate near **20% of the recorded pre-tip total** under the notebook's valid-denominator rule. Figures RQ4.3 and its companion tables document hour-by-distance differences and all denominators.

## 6. RQ5 — Invalid trips and IQR outliers

For conventional card/cash metered-fare records, fare per mile was evaluated within each payment type × distance stratum, using Q1, Q3 and IQR = Q3 - Q1. Review thresholds were defined using **1.5 × IQR** and **3 × IQR** fences, with nonnegative lower bounds. The shared reference includes 5,763,400 observations, but only **5,762,953** have established thresholds; **447** in a small subgroup remain unclassified. The 1.5 × IQR screen flagged **307,723 (5.34%)** of covered trips, and the 3 × IQR screen flagged **87,258 (1.51%)** (a subset, not additional deletions).

By month, the 1.5 × IQR outlier rate was **5.70% in May** (171,869 / 3,014,327) versus **4.94% in June** (135,854 / 2,748,626). These are descriptive differences, not causal explanations. Figures RQ5.1 and RQ5.2 detail review flags and hour–distance patterns.

## 7. Limitations

Two months and one service do not represent all New York City mobility; TLC vendor-submitted records may contain omissions and corrections. Researcher-defined speed, distance, time and IQR screens identify observations for review rather than confirmed recording mistakes. Apparent payment-method effects are sensitive to billing and recorded-tip rules. The v1.0 handoff preserves this policy. Any future change requires a separate release and new estimates.

## References and reproducibility

1. [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).
2. [Yellow Taxi Trip Records Data Dictionary](https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf).
3. Project notebooks `01_data_collection_and_quality_audit.ipynb` through `05_invalid_trips_and_outlier_analysis.ipynb`, plus `03_`, `04_`, `05_` provenance manifests, subgroup tables and audit logs.

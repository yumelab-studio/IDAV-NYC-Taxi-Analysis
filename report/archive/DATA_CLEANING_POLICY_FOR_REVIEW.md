# NYC Yellow Taxi | Data Cleaning Policy for Team Review

**Project:** Large-Scale Urban Mobility Analysis Using NYC Taxi Trip Data  
**Course:** Introduction to Data Analysis and Visualization (IDAV)  
**Dataset:** TLC Yellow Taxi, May and June 2025  
**Policy status:** **DRAFT — NOT APPROVED**  
**Data release status when this review was written:** **CANDIDATE — NOT FROZEN AS v1**

> **Historical review note (added after the release):** This records the proposed cleaning rules and quality checks *before* release. A version-pinned **v1.0** was subsequently published by the data-preparation owner for downstream analyses. This document does **not** establish independent approval by every team member. For current file paths, manifests and version rules, consult [TEAM_DATASET_HANDOFF_v1.md](../TEAM_DATASET_HANDOFF_v1.md) and the Drive `docs/release_manifest_v1.json`.

## 1. Purpose

This document explains the proposed, reproducible quality-control policy applied in the project's preprocessing notebooks. It is intended for team review before the cleaned data is frozen for all research questions. It summarizes *observed results*, not a claim that every flagged record is erroneous. The raw data remain unchanged.

**Source:** [NYC Taxi & Limousine Commission trip record data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). The two selected months still require explicit confirmation by the entire team.

## 2. Actual full-dataset counts

| Source month | Raw trip records | Core candidates retained | Structurally excluded | Retained |
|:--|--:|--:|--:|--:|
| 2025-05 | 4,591,845 | 4,527,573 | 64,272 | 98.60% |
| 2025-06 | 4,322,960 | 4,254,377 | 68,583 | 98.41% |
| **Total** | **8,914,805** | **8,781,950** | **132,855** | **98.51%** |

The exclusion rate is **1.49% of the source data**. These are full-data counts, not estimates extrapolated from the earlier 25,000-row diagnostic sample.

## 3. Proposed hard-exclusion policy (in sequence)

| Rule | Decision | Reason | May exclusions | June exclusions |
|:--|:--|:--|--:|--:|
| `R01_missing_timestamps` | Exclude if pickup or drop-off cannot be parsed | Both endpoints are necessary to establish time order | 0 | 0 |
| `R02_nonpositive_duration` | Exclude if drop-off is at or before pickup | Cannot define positive elapsed trip time | 64,272 | 68,583 |
| `R03_missing_distance` | Exclude if meter distance is missing / nonnumeric | Cannot verify the recorded distance | 0 | 0 |
| `R04_negative_distance` | Exclude if meter distance is negative | Physically inconsistent distance | 0 | 0 |

**Only `R02` actually removed records in these two months.** The first-exclusion counts are sequential; they must not be confused with overlapping diagnostic flags. A zero recorded distance is **not** a hard exclusion at the core-dataset level.

## 4. Unusual records retained and flagged

| Review flag | Retained records affected | Proposed interpretation |
|:--|--:|:--|
| `flag_zero_distance` | 272,480 | Retain for time/demand or spatial counts; do not divide by zero when computing fare per mile. |
| `flag_negative_fare` | 600,802 | Retain with an explicit flag; exclude from positive-fare summaries. May reflect non-standard financial transactions. |
| `flag_negative_total` | 186,795 | Retain for review; not a conventional positive payment amount. |
| `flag_speed_over_80mph` | 2,793 | Plausibility review only; not sufficient evidence for deleting a trip. |
| `flag_distance_over_150mi` | 528 | Investigate unusually long distances, do not silently delete. |
| `flag_duration_over_6h` | 2,488 | Investigate unusually long durations, do not silently delete. |
| `flag_flex_fare` | 2,408,586 | Keep `payment_type = 0` separate from ordinary card/cash categories. |
| `flag_pickup_outside_source_month` | 44 | Keep marked for audit; confirm correct handling in monthly grouping. |

**Important:** flags overlap. Do not add these numbers to calculate a unique total of suspicious trips. The proportion of records with **any** flag must be calculated as the union of flags, as done in notebook 05.

## 5. Analytical cohorts are not the same as core cleaning

Different research questions require different eligibility masks. A record can remain in the core candidate yet be unsuitable for a particular metric. Current aggregate cohort counts are:

| Cohort | Eligible records | Use |
|:--|--:|:--|
| Core candidate / demand / spatial | 8,781,950 | General trip counts and origin/destination analyses |
| Motion analysis | 8,504,226 | Speed and duration analyses with additional plausibility criteria |
| Positive charge | 8,032,209 | Positive-charge analyses |
| Card/cash fare | 6,073,738 | Comparable conventional metered-fare observations |
| Eligible card tip | 5,324,192 | Observed card-tip analyses |
| Fare per mile | 7,828,115 | Positive-distance fare-per-mile analysis |

The downstream RQ4 and RQ5 notebooks apply *additional metric-specific filters*, so the denominator for an individual figure can be smaller than the count above. Every reported percentage needs its explicit denominator. Cash tips are not captured as observed `tip_amount` values in the TLC records; do not interpret missing cash-tip information as zero tipping.

## 6. Statistical outliers: separate from removal

Notebook 05 applies subgroup-based IQR screening to eligible fare-per-mile records, with **1.5 × IQR** and **3 × IQR** fences. A statistical outlier is an observation worth inspecting, **not automatically an invalid trip**. The full-data analysis uses 5,762,953 eligible rows with defined subgroup fences, of which 307,723 are flagged at 1.5 × IQR and 87,258 at 3 × IQR. The RQ5 review report documents additional flags and overlapping conditions.

**Do not retroactively remove IQR outliers from the shared core dataset** without a documented team decision and a new version of the downstream results.

## 7. Reproducibility and audit trail

1. Run `notebooks/01_data_collection_and_quality_audit.ipynb` to establish the data source and initial audit.
2. Review `notebooks/02_data_cleaning_and_validation.ipynb`, which tests the proposed policy on 25,000 diagnostic rows.
3. Run `notebooks/03_full_dataset_cleaning_and_release_prep.ipynb` for the complete two-month candidate dataset, month-level accounting and report tables.
4. Use the same verified candidate Parquet inputs for `04_fares_costs_and_tipping_analysis.ipynb` and `05_invalid_trips_and_outlier_analysis.ipynb`.
5. Preserve `03_full_monthly_cleaning_summary.csv`, `03_sequential_exclusion_log.csv` and `03_team_review_register_DRAFT.csv` as the principal review evidence.
6. **Do not commit large raw or processed Parquet files to GitHub** (`data/` and `*.parquet` are excluded by `.gitignore`). Share data by an agreed external mechanism, and document the exact file versions/hashes.

## 8. Decisions required before a v1 release

- [ ] Confirm May and June 2025 as the official study period.
- [ ] Approve or revise the four sequential hard-exclusion rules, especially whether to exclude *all* nonpositive-duration trips for every shared analysis.
- [ ] Confirm how to handle zero-distance, negative-price, Flex Fare, and unusual-location/time observations in each research question.
- [ ] Confirm the analysis-specific masks, units, and definitions used by all team members.
- [ ] Confirm that the outputs, source records, month totals, and hashes have been independently checked.
- [ ] Record the approval date and names of reviewers, then publish a **frozen v1** with an explicit change log.

**Reviewers:** _________________________  
**Decision / revisions:** _________________________  
**Approval date:** _________________________

---

*This is a review draft generated from the full-data notebook 03 audit tables, cross-checked against the verified RQ4 and RQ5 summaries. No team approval or dataset freeze is implied by the presence of this file in the repository.*

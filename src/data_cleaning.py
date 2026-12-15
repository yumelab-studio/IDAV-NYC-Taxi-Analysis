"""Transparent data-quality checks and conservative cleaning for NYC Yellow Taxi.

Course: Introduction to Data Analysis and Visualization (IDAV)
Dataset: TLC Yellow Taxi trips, provisional months 2025-05 and 2025-06.

Design principles
-----------------
1. Keep the source records unchanged; work on copies.
2. Distinguish hard-invalid trip structure from unusual but possible values.
3. Never interpret absent cash tips as zero cash tips.
4. Preserve Flex Fare (payment_type=0) records for demand/spatial research.
5. Give different research questions explicitly named eligibility masks.
6. Log exclusive, sequential hard-exclusion counts for reproducibility.

This is a proposed cleaning policy. Freeze a shared dataset only after team review.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = (
    "tpep_pickup_datetime", "tpep_dropoff_datetime", "trip_distance",
    "fare_amount", "tip_amount", "total_amount", "payment_type",
    "PULocationID", "DOLocationID",
)

PAYMENT_LABELS = {
    0: "Flex Fare", 1: "Credit card", 2: "Cash",
    3: "No charge", 4: "Dispute", 5: "Unknown", 6: "Voided trip",
}

# Review thresholds, not absolute statements about whether an NYC taxi ride
# could physically occur. Their values must be justified in the final report.
REVIEW_DURATION_MINUTES = 360.0
REVIEW_DISTANCE_MILES = 150.0
REVIEW_SPEED_MPH = 80.0

CORE_RULES = (
    ("R01_missing_timestamps", "flag_missing_timestamps",
     "Pickup and drop-off timestamps are required to order the trip and compute elapsed time."),
    ("R02_nonpositive_duration", "flag_nonpositive_duration",
     "A trip with zero or negative recorded duration cannot support reliable temporal features."),
    ("R03_missing_distance", "flag_missing_distance",
     "Missing meter distance prevents even a basic structural distance check."),
    ("R04_negative_distance", "flag_negative_distance",
     "A negative elapsed meter distance has no physical interpretation as a trip length."),
)

FLAG_DESCRIPTIONS = {
    "flag_missing_timestamps": "Either pickup or drop-off timestamp is missing/unparseable.",
    "flag_nonpositive_duration": "Recorded drop-off is not later than pickup.",
    "flag_missing_distance": "Trip distance is missing or cannot be interpreted numerically.",
    "flag_negative_distance": "Recorded trip distance is below zero miles.",
    "flag_zero_distance": "Recorded distance is zero; retain for demand but exclude from cost/mile.",
    "flag_duration_over_6h": "Duration exceeds six hours; manual review, not a hard deletion.",
    "flag_distance_over_150mi": "Distance exceeds 150 miles; review threshold, not proof of error.",
    "flag_speed_over_80mph": "Derived average speed exceeds 80 mph; review threshold.",
    "flag_negative_fare": "Fare is negative; transaction conventions require investigation.",
    "flag_zero_fare": "Fare is zero; do not include in positive-price summaries.",
    "flag_negative_total": "Recorded total charged amount is negative.",
    "flag_negative_tip": "Recorded card-tip field is negative; investigate adjustments.",
    "flag_missing_zone": "Pickup or drop-off zone ID is missing.",
    "flag_unknown_pickup_zone": "Pickup zone ID is not in the provided official lookup.",
    "flag_unknown_dropoff_zone": "Drop-off zone ID is not in the provided official lookup.",
    "flag_pickup_outside_source_month": "Pickup timestamp differs from the source file month.",
    "flag_flex_fare": "TLC payment_type=0; not a conventional card/cash payment label.",
    "flag_missing_passenger_count": "Driver-reported passenger count is missing; descriptive check.",
    "flag_missing_ratecode": "Rate code is missing; descriptive check, not automatically invalid.",
}


@dataclass
class CleaningResult:
    """All flagged records, conservative core-cleaned records, and rule audit."""

    audited: pd.DataFrame
    cleaned: pd.DataFrame
    rule_audit: pd.DataFrame
    zone_lookup_checked: bool


def _series(frame: pd.DataFrame, name: str) -> pd.Series:
    """Optional columns become all-null series, without modifying the input."""
    return frame[name] if name in frame else pd.Series(np.nan, index=frame.index)


def _numeric(frame: pd.DataFrame, name: str) -> pd.Series:
    return pd.to_numeric(_series(frame, name), errors="coerce")


def audit_trips(frame: pd.DataFrame, valid_zone_ids: Iterable[int] | None = None) -> pd.DataFrame:
    """Add derived variables, exact quality flags and research-specific masks.

    Parameters
    ----------
    frame: DataFrame with the required TLC field names.
    valid_zone_ids: optional official Taxi Zone Lookup LocationID values.
      If omitted, unknown-zone flags are False but `zone_lookup_checked=False`,
      so the notebook must not claim those checks were performed.

    Returns
    -------
    A new dataframe containing the original columns, derived variables,
    boolean diagnostic flags, and separate analysis eligibility indicators.
    """
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("frame must be a pandas DataFrame")
    missing = sorted(set(REQUIRED_COLUMNS) - set(frame.columns))
    if missing:
        raise ValueError(f"Required TLC columns are missing: {missing}")

    a = frame.copy(deep=True)
    a["tpep_pickup_datetime"] = pd.to_datetime(a["tpep_pickup_datetime"], errors="coerce")
    a["tpep_dropoff_datetime"] = pd.to_datetime(a["tpep_dropoff_datetime"], errors="coerce")
    for column in ("trip_distance", "fare_amount", "tip_amount", "total_amount",
                   "payment_type", "PULocationID", "DOLocationID"):
        a[column] = _numeric(a, column)

    a["duration_minutes"] = (
        a["tpep_dropoff_datetime"] - a["tpep_pickup_datetime"]
    ).dt.total_seconds() / 60.0
    positive_distance = a["trip_distance"].gt(0)
    positive_duration = a["duration_minutes"].gt(0)
    with np.errstate(divide="ignore", invalid="ignore"):
        a["speed_mph"] = (a["trip_distance"] / a["duration_minutes"] * 60.0).where(
            positive_distance & positive_duration
        )
        a["fare_per_mile_usd"] = (a["fare_amount"] / a["trip_distance"]).where(
            positive_distance & a["fare_amount"].gt(0)
        )

    a["pickup_date"] = a["tpep_pickup_datetime"].dt.date
    a["pickup_hour"] = a["tpep_pickup_datetime"].dt.hour
    a["pickup_weekday"] = a["tpep_pickup_datetime"].dt.day_name()
    a["is_weekend"] = a["tpep_pickup_datetime"].dt.dayofweek.ge(5)
    a["payment_label"] = (
        a["payment_type"].map(PAYMENT_LABELS).fillna("Missing / other")
    )

    a["flag_missing_timestamps"] = (
        a["tpep_pickup_datetime"].isna() | a["tpep_dropoff_datetime"].isna()
    )
    a["flag_nonpositive_duration"] = a["duration_minutes"].notna() & a["duration_minutes"].le(0)
    a["flag_missing_distance"] = a["trip_distance"].isna()
    a["flag_negative_distance"] = a["trip_distance"].lt(0)
    a["flag_zero_distance"] = a["trip_distance"].eq(0)
    a["flag_duration_over_6h"] = a["duration_minutes"].gt(REVIEW_DURATION_MINUTES)
    a["flag_distance_over_150mi"] = a["trip_distance"].gt(REVIEW_DISTANCE_MILES)
    a["flag_speed_over_80mph"] = a["speed_mph"].gt(REVIEW_SPEED_MPH)
    a["flag_negative_fare"] = a["fare_amount"].lt(0)
    a["flag_zero_fare"] = a["fare_amount"].eq(0)
    a["flag_negative_total"] = a["total_amount"].lt(0)
    a["flag_negative_tip"] = a["tip_amount"].lt(0)
    a["flag_missing_zone"] = a["PULocationID"].isna() | a["DOLocationID"].isna()
    a["flag_flex_fare"] = a["payment_type"].eq(0)
    a["flag_missing_passenger_count"] = _numeric(a, "passenger_count").isna()
    a["flag_missing_ratecode"] = _numeric(a, "RatecodeID").isna()

    known = set(valid_zone_ids) if valid_zone_ids is not None else None
    a["zone_lookup_checked"] = known is not None
    if known is None:
        a["flag_unknown_pickup_zone"] = False
        a["flag_unknown_dropoff_zone"] = False
    else:
        a["flag_unknown_pickup_zone"] = a["PULocationID"].notna() & ~a["PULocationID"].isin(known)
        a["flag_unknown_dropoff_zone"] = a["DOLocationID"].notna() & ~a["DOLocationID"].isin(known)

    if "source_month" in a:
        source_month = a["source_month"].astype("string")
        pickup_month = a["tpep_pickup_datetime"].dt.strftime("%Y-%m").astype("string")
        a["flag_pickup_outside_source_month"] = (
            source_month.notna() & pickup_month.notna() & source_month.ne(pickup_month)
        ).fillna(False)
    else:
        a["flag_pickup_outside_source_month"] = False

    core_invalid = (
        a["flag_missing_timestamps"] | a["flag_nonpositive_duration"]
        | a["flag_missing_distance"] | a["flag_negative_distance"]
    )
    a["eligible_core"] = ~core_invalid
    a["eligible_demand"] = a["eligible_core"]
    a["eligible_spatial"] = (
        a["eligible_core"] & ~a["flag_missing_zone"]
        & ~a["flag_unknown_pickup_zone"] & ~a["flag_unknown_dropoff_zone"]
    )
    a["eligible_motion"] = (
        a["eligible_core"] & positive_distance
        & ~a["flag_duration_over_6h"] & ~a["flag_distance_over_150mi"]
        & ~a["flag_speed_over_80mph"] & a["speed_mph"].notna()
    )
    # Flex Fare is permitted in positive-charge summaries, but MUST be analyzed
    # separately from card/cash fares because the pricing semantics can differ.
    a["eligible_positive_charge"] = (
        a["eligible_core"] & a["fare_amount"].gt(0)
        & a["total_amount"].gt(0) & a["payment_type"].isin([0, 1, 2])
    )
    a["eligible_card_cash_fare"] = (
        a["eligible_positive_charge"] & a["payment_type"].isin([1, 2])
    )
    a["eligible_card_tip"] = (
        a["eligible_positive_charge"] & a["payment_type"].eq(1)
        & a["tip_amount"].ge(0) & a["tip_amount"].notna()
    )
    a["eligible_fare_per_mile"] = (
        a["eligible_positive_charge"] & a["eligible_motion"]
    )
    return a


def clean_trips(frame: pd.DataFrame, valid_zone_ids: Iterable[int] | None = None) -> CleaningResult:
    """Apply only hard structural exclusions, logging mutually exclusive removals.

    Extreme values and potentially special transactions remain in the shared
    core dataset with explicit flags. Their downstream eligibility is controlled
    by `eligible_*` indicators, rather than permanent deletion.
    """
    audited = audit_trips(frame, valid_zone_ids=valid_zone_ids)
    keep = pd.Series(True, index=audited.index, dtype=bool)
    audit_rows = []
    before = len(audited)
    for code, column, rationale in CORE_RULES:
        mask = audited[column].fillna(False).astype(bool)
        newly_excluded = keep & mask
        count = int(newly_excluded.sum())
        keep &= ~mask
        audit_rows.append({
            "rule": code,
            "flagged_rows_before_cleaning": int(mask.sum()),
            "newly_excluded_rows": count,
            "remaining_rows": int(keep.sum()),
            "exclusion_rationale": rationale,
        })
    cleaned = audited.loc[keep].copy().reset_index(drop=True)
    rule_audit = pd.DataFrame(audit_rows)
    assert int(rule_audit["newly_excluded_rows"].sum()) == before - len(cleaned)
    assert bool(cleaned["eligible_core"].all())
    return CleaningResult(
        audited=audited, cleaned=cleaned, rule_audit=rule_audit,
        zone_lookup_checked=valid_zone_ids is not None,
    )


def flag_summary(audited: pd.DataFrame, group_column: str = "source_month") -> pd.DataFrame:
    """Count each flag separately; counts overlap and must not be added."""
    columns = [col for col in FLAG_DESCRIPTIONS if col in audited]
    groups = ([(str(label), group) for label, group in audited.groupby(group_column, dropna=False)]
              if group_column in audited else [])
    groups.append(("ALL_SAMPLED", audited))
    out = []
    for name, subset in groups:
        for column in columns:
            n = int(subset[column].fillna(False).sum())
            out.append({
                "source_group": name,
                "quality_flag": column,
                "flagged_rows": n,
                "group_rows": len(subset),
                "flagged_pct": round(100*n / len(subset), 4) if len(subset) else 0.0,
                "interpretation": FLAG_DESCRIPTIONS[column],
                "overlaps_with_other_flags": True,
            })
    return pd.DataFrame(out)


def eligibility_summary(audited: pd.DataFrame) -> pd.DataFrame:
    """Summarize row eligibility with explicit sample denominators."""
    masks = {
        "Core / time-based demand": "eligible_core",
        "Spatial flows": "eligible_spatial",
        "Speed and duration": "eligible_motion",
        "Positive-charge comparisons": "eligible_positive_charge",
        "Credit card vs cash fares": "eligible_card_cash_fare",
        "Credit-card recorded tips": "eligible_card_tip",
        "Fare per mile": "eligible_fare_per_mile",
    }
    return pd.DataFrame([{
        "analytical_cohort": human,
        "mask_column": col,
        "eligible_rows_in_sample": int(audited[col].sum()),
        "sample_rows": len(audited),
        "eligible_share_pct": round(100 * audited[col].mean(), 3) if len(audited) else 0.0,
    } for human, col in masks.items()])

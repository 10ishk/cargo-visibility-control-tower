"""Clean and validate synthetic cargo visibility shipment data."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from project_config import (
    CLEAN_SHIPMENTS_PATH,
    CURRENT_STATUSES,
    CUSTOMER_SEGMENTS,
    DELAY_REASONS,
    PACKAGE_TYPES,
    RAW_SHIPMENTS_PATH,
    REQUIRED_SHIPMENT_COLUMNS,
    SAMPLE_SHIPMENTS_PATH,
    SERVICE_WINDOWS,
    SHIPMENT_MODES,
)


DATE_COLUMNS = [
    "booking_date",
    "pickup_date",
    "promised_delivery_date",
    "actual_delivery_date",
]

DATETIME_COLUMNS = ["last_scan_time", "predicted_eta"]
BOOLEAN_COLUMNS = ["exception_flag", "sla_breached", "otif_flag"]
NUMERIC_COLUMNS = [
    "weight_kg",
    "volume_cbm",
    "delivery_attempts",
    "revenue",
    "cost",
    "revenue_at_risk",
    "eta_variance_hours",
    "delay_hours",
]


def parse_bool_series(series: pd.Series) -> pd.Series:
    """Normalize booleans from Python, CSV, or SQLite style values."""
    if pd.api.types.is_bool_dtype(series):
        return series.fillna(False)

    normalized = series.astype(str).str.strip().str.lower()
    truthy = {"true", "1", "yes", "y", "t"}
    falsy = {"false", "0", "no", "n", "f", "", "nan", "none"}
    return normalized.map(
        lambda value: True if value in truthy else False if value in falsy else False
    )


def required_column_check(df: pd.DataFrame) -> None:
    missing = [column for column in REQUIRED_SHIPMENT_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Missing required shipment columns: {', '.join(missing)}")


def normalize_shipments(df: pd.DataFrame) -> pd.DataFrame:
    required_column_check(df)
    df = df[REQUIRED_SHIPMENT_COLUMNS].copy()

    for column in DATE_COLUMNS + DATETIME_COLUMNS:
        df[column] = pd.to_datetime(df[column], errors="coerce")

    for column in BOOLEAN_COLUMNS:
        df[column] = parse_bool_series(df[column])

    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)

    text_columns = [
        column
        for column in REQUIRED_SHIPMENT_COLUMNS
        if column not in DATE_COLUMNS + DATETIME_COLUMNS + BOOLEAN_COLUMNS + NUMERIC_COLUMNS
    ]
    for column in text_columns:
        df[column] = df[column].astype(str).str.strip()

    df["current_status"] = df["current_status"].replace({"Failed": "Failed Delivery"})
    df["delay_reason"] = df["delay_reason"].replace({"": "None", "nan": "None"})

    promised_due = df["promised_delivery_date"] + pd.to_timedelta(18, unit="h")
    eta_source = df["predicted_eta"].copy()
    actual_as_eta = df["actual_delivery_date"] + pd.to_timedelta(18, unit="h")
    eta_source = eta_source.fillna(actual_as_eta)
    df["eta_variance_hours"] = (
        (eta_source - promised_due).dt.total_seconds().div(3600).fillna(0).round(2)
    )
    df["delay_hours"] = df["eta_variance_hours"].clip(lower=0).round(2)

    actual_exists = df["actual_delivery_date"].notna()
    active_status = df["current_status"].isin(["In Transit", "Delayed"])
    computed_sla = pd.Series(False, index=df.index)
    computed_sla.loc[actual_exists] = (
        df.loc[actual_exists, "actual_delivery_date"].dt.normalize()
        > df.loc[actual_exists, "promised_delivery_date"].dt.normalize()
    )
    active_without_actual = ~actual_exists & active_status & df["predicted_eta"].notna()
    computed_sla.loc[active_without_actual] = (
        df.loc[active_without_actual, "predicted_eta"].dt.normalize()
        > df.loc[active_without_actual, "promised_delivery_date"].dt.normalize()
    )
    df["sla_breached"] = computed_sla

    df["otif_flag"] = (
        (df["current_status"] == "Delivered")
        & df["actual_delivery_date"].notna()
        & (
            df["actual_delivery_date"].dt.normalize()
            <= df["promised_delivery_date"].dt.normalize()
        )
        & (~df["exception_flag"])
    )

    df["weight_kg"] = df["weight_kg"].clip(lower=0.01).round(2)
    df["volume_cbm"] = df["volume_cbm"].clip(lower=0.001).round(3)
    df["delivery_attempts"] = df["delivery_attempts"].clip(lower=0).round().astype(int)
    df["revenue"] = df["revenue"].clip(lower=0).round(2)
    df["cost"] = df["cost"].clip(lower=0).round(2)
    df["revenue_at_risk"] = df["revenue_at_risk"].clip(lower=0).round(2)

    return df


def validate_shipments(df: pd.DataFrame, min_rows: int = 1) -> None:
    required_column_check(df)

    if len(df) < min_rows:
        raise ValueError(f"Expected at least {min_rows:,} rows, found {len(df):,}.")

    if df["shipment_id"].duplicated().any():
        raise ValueError("shipment_id must be unique.")

    invalid_statuses = sorted(set(df["current_status"]) - set(CURRENT_STATUSES))
    if invalid_statuses:
        raise ValueError(f"Invalid current_status values: {invalid_statuses}")

    invalid_segments = sorted(set(df["customer_segment"]) - set(CUSTOMER_SEGMENTS))
    if invalid_segments:
        raise ValueError(f"Invalid customer_segment values: {invalid_segments}")

    invalid_services = sorted(set(df["service_type"]) - set(SERVICE_WINDOWS))
    if invalid_services:
        raise ValueError(f"Invalid service_type values: {invalid_services}")

    invalid_modes = sorted(set(df["shipment_mode"]) - set(SHIPMENT_MODES))
    if invalid_modes:
        raise ValueError(f"Invalid shipment_mode values: {invalid_modes}")

    invalid_packages = sorted(set(df["package_type"]) - set(PACKAGE_TYPES))
    if invalid_packages:
        raise ValueError(f"Invalid package_type values: {invalid_packages}")

    invalid_reasons = sorted(set(df["delay_reason"]) - set(DELAY_REASONS + ["None"]))
    if invalid_reasons:
        raise ValueError(f"Invalid delay_reason values: {invalid_reasons}")

    critical_columns = [
        "shipment_id",
        "waybill_number",
        "booking_date",
        "pickup_date",
        "promised_delivery_date",
        "current_status",
        "origin_city",
        "destination_city",
        "origin_hub",
        "destination_hub",
        "branch_id",
        "route_id",
        "customer_id",
    ]
    null_counts = df[critical_columns].isna().sum()
    null_counts = null_counts[null_counts > 0]
    if not null_counts.empty:
        raise ValueError(f"Critical fields contain nulls: {null_counts.to_dict()}")

    if (df["booking_date"] > df["pickup_date"]).any():
        raise ValueError("booking_date cannot be after pickup_date.")

    if (df["pickup_date"] > df["promised_delivery_date"]).any():
        raise ValueError("pickup_date cannot be after promised_delivery_date.")

    delivered_without_actual = (df["current_status"] == "Delivered") & df[
        "actual_delivery_date"
    ].isna()
    if delivered_without_actual.any():
        raise ValueError("Delivered shipments must have actual_delivery_date.")

    delivered_with_bad_otif = df["otif_flag"] & (df["current_status"] != "Delivered")
    if delivered_with_bad_otif.any():
        raise ValueError("otif_flag can only be true for delivered shipments.")

    if (df["cost"] > df["revenue"] * 1.1).any():
        raise ValueError("Cost values are unexpectedly higher than revenue.")

    risk_ratio = np.divide(
        df["revenue_at_risk"],
        df["revenue"],
        out=np.zeros(len(df), dtype=float),
        where=df["revenue"].to_numpy() > 0,
    )
    risk_bounds = {
        "Delayed": (0.25, 0.50),
        "Failed Delivery": (0.50, 0.80),
        "Returned": (0.70, 1.00),
        "Cancelled": (1.00, 1.00),
    }
    for status, (lower, upper) in risk_bounds.items():
        mask = df["current_status"].eq(status)
        if mask.any() and (
            (risk_ratio[mask] < lower - 0.01) | (risk_ratio[mask] > upper + 0.01)
        ).any():
            raise ValueError(f"revenue_at_risk ratio is outside expected range for {status}.")


def format_for_csv(df: pd.DataFrame) -> pd.DataFrame:
    output = df.copy()
    for column in ["booking_date", "pickup_date", "promised_delivery_date", "actual_delivery_date"]:
        output[column] = output[column].dt.strftime("%Y-%m-%d").fillna("")
    for column in DATETIME_COLUMNS:
        output[column] = output[column].dt.strftime("%Y-%m-%d %H:%M:%S").fillna("")
    return output


def clean_shipments(
    input_path: Path = RAW_SHIPMENTS_PATH,
    output_path: Path = CLEAN_SHIPMENTS_PATH,
    sample_path: Path = SAMPLE_SHIPMENTS_PATH,
    min_rows: int = 1,
) -> pd.DataFrame:
    df = pd.read_csv(input_path)
    cleaned = normalize_shipments(df)
    validate_shipments(cleaned, min_rows=min_rows)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    sample_path.parent.mkdir(parents=True, exist_ok=True)

    csv_ready = format_for_csv(cleaned)
    csv_ready.to_csv(output_path, index=False)
    csv_ready.head(min(1_000, len(csv_ready))).to_csv(sample_path, index=False)

    return cleaned


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Clean and validate shipment CSV data.")
    parser.add_argument("--input", type=Path, default=RAW_SHIPMENTS_PATH)
    parser.add_argument("--output", type=Path, default=CLEAN_SHIPMENTS_PATH)
    parser.add_argument("--sample", type=Path, default=SAMPLE_SHIPMENTS_PATH)
    parser.add_argument("--min-rows", type=int, default=1)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cleaned = clean_shipments(args.input, args.output, args.sample, args.min_rows)
    print(f"Cleaned {len(cleaned):,} shipment rows.")
    print(f"Saved processed data to {args.output}")
    print(f"Saved sample data to {args.sample}")


if __name__ == "__main__":
    main()

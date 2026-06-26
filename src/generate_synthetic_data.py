"""Generate fully synthetic shipment data for the cargo visibility dashboard."""

from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

from clean_data import clean_shipments
from project_config import (
    CITY_BRANCHES,
    CITY_CODES,
    CITY_HUBS,
    CITY_METADATA,
    CLEAN_SHIPMENTS_PATH,
    CUSTOMER_SEGMENTS,
    CUSTOMER_SEGMENT_WEIGHTS,
    DELAY_REASONS,
    PACKAGE_TYPE_WEIGHTS,
    PACKAGE_TYPES,
    RAW_SHIPMENTS_PATH,
    REQUIRED_SHIPMENT_COLUMNS,
    SAMPLE_SHIPMENTS_PATH,
    SERVICE_WEIGHTS,
    SERVICE_WINDOWS,
    SHIPMENT_MODE_WEIGHTS,
    SHIPMENT_MODES,
    STATUS_WEIGHTS,
)


fake = Faker()


def parse_iso_date(value: str | None) -> date:
    if not value:
        return date.today()
    return datetime.strptime(value, "%Y-%m-%d").date()


def exact_weighted_choices(weights: dict[str, float], rows: int, rng: np.random.Generator) -> np.ndarray:
    labels = list(weights)
    base_counts = {label: int(rows * weights[label]) for label in labels}
    remaining = rows - sum(base_counts.values())
    for label in labels[:remaining]:
        base_counts[label] += 1

    values: list[str] = []
    for label in labels:
        values.extend([label] * base_counts[label])
    rng.shuffle(values)
    return np.array(values, dtype=object)


def random_dates(
    start_date: date,
    end_date: date,
    size: int,
    rng: np.random.Generator,
) -> pd.Series:
    days = max((end_date - start_date).days, 1)
    offsets = rng.integers(0, days + 1, size=size)
    return pd.Series(pd.to_datetime(start_date) + pd.to_timedelta(offsets, unit="D"))


def generate_customer_pool(rng: np.random.Generator, customer_count: int = 600) -> pd.DataFrame:
    customer_ids = [f"CUST{number:05d}" for number in range(1, customer_count + 1)]
    segments = rng.choice(
        CUSTOMER_SEGMENTS,
        size=customer_count,
        p=CUSTOMER_SEGMENT_WEIGHTS,
    )
    names = [fake.company().replace(",", "") for _ in customer_ids]
    return pd.DataFrame(
        {
            "customer_id": customer_ids,
            "customer_name": names,
            "customer_segment": segments,
        }
    )


def package_weights_and_volume(
    package_types: np.ndarray,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    rows = len(package_types)
    weight = np.zeros(rows)
    volume = np.zeros(rows)

    ranges = {
        "Document": ((0.05, 1.5), (0.001, 0.015)),
        "Parcel": ((0.5, 25), (0.01, 0.18)),
        "Pallet": ((80, 850), (0.35, 3.2)),
        "Fragile": ((1, 80), (0.03, 0.75)),
        "Heavy": ((120, 2_500), (0.75, 8.5)),
    }

    for package_type, ((min_weight, max_weight), (min_volume, max_volume)) in ranges.items():
        mask = package_types == package_type
        count = int(mask.sum())
        weight[mask] = rng.uniform(min_weight, max_weight, count)
        volume[mask] = rng.uniform(min_volume, max_volume, count)

    return weight.round(2), volume.round(3)


def build_route_ids(
    origins: np.ndarray,
    destinations: np.ndarray,
    modes: np.ndarray,
) -> np.ndarray:
    mode_codes = {"Road": "RD", "Air": "AIR", "Sea": "SEA", "Rail": "RL"}
    return np.array(
        [
            f"RTE-{CITY_CODES[origin]}-{CITY_CODES[destination]}-{mode_codes[mode]}"
            for origin, destination, mode in zip(origins, destinations, modes)
        ],
        dtype=object,
    )


def generate_shipments(rows: int, seed: int, as_of_date: date) -> pd.DataFrame:
    if rows < 1:
        raise ValueError("--rows must be greater than zero.")

    rng = np.random.default_rng(seed)
    Faker.seed(seed)

    city_names = np.array([item["city"] for item in CITY_METADATA], dtype=object)
    statuses = exact_weighted_choices(STATUS_WEIGHTS, rows, rng)

    service_types = rng.choice(
        list(SERVICE_WINDOWS),
        size=rows,
        p=[SERVICE_WEIGHTS[service] for service in SERVICE_WINDOWS],
    )
    shipment_modes = rng.choice(SHIPMENT_MODES, size=rows, p=SHIPMENT_MODE_WEIGHTS)
    package_types = rng.choice(PACKAGE_TYPES, size=rows, p=PACKAGE_TYPE_WEIGHTS)

    start_date = as_of_date - timedelta(days=548)
    recent_active_start = as_of_date - timedelta(days=45)
    recent_failed_start = as_of_date - timedelta(days=90)
    booking_dates = random_dates(start_date, as_of_date, rows, rng)

    active_mask = np.isin(statuses, ["In Transit", "Delayed"])
    failed_mask = statuses == "Failed Delivery"
    if active_mask.any():
        booking_dates.loc[active_mask] = random_dates(
            recent_active_start, as_of_date, int(active_mask.sum()), rng
        ).to_numpy()
    if failed_mask.any():
        booking_dates.loc[failed_mask] = random_dates(
            recent_failed_start, as_of_date, int(failed_mask.sum()), rng
        ).to_numpy()

    pickup_dates = booking_dates + pd.to_timedelta(rng.integers(0, 3, size=rows), unit="D")

    promise_days = np.array(
        [
            rng.integers(SERVICE_WINDOWS[service][0], SERVICE_WINDOWS[service][1] + 1)
            for service in service_types
        ],
        dtype=int,
    )
    promised_dates = pickup_dates + pd.to_timedelta(promise_days, unit="D")

    origins = rng.choice(city_names, size=rows)
    destinations = rng.choice(city_names, size=rows)
    same_lane = origins == destinations
    while same_lane.any():
        destinations[same_lane] = rng.choice(city_names, size=int(same_lane.sum()))
        same_lane = origins == destinations

    origin_hubs = np.array([CITY_HUBS[city] for city in origins], dtype=object)
    destination_hubs = np.array([CITY_HUBS[city] for city in destinations], dtype=object)
    branch_ids = np.array([CITY_BRANCHES[city] for city in destinations], dtype=object)
    route_ids = build_route_ids(origins, destinations, shipment_modes)

    customer_pool = generate_customer_pool(rng)
    sampled_customer_index = rng.integers(0, len(customer_pool), size=rows)
    customer_ids = customer_pool.loc[sampled_customer_index, "customer_id"].to_numpy()
    customer_segments = customer_pool.loc[sampled_customer_index, "customer_segment"].to_numpy()

    weight_kg, volume_cbm = package_weights_and_volume(package_types, rng)

    actual_delivery = pd.Series(pd.NaT, index=range(rows), dtype="datetime64[ns]")
    predicted_eta = pd.Series(pd.NaT, index=range(rows), dtype="datetime64[ns]")

    delivered_mask = statuses == "Delivered"
    delivered_count = int(delivered_mask.sum())
    delivered_delta_days = rng.choice(
        np.array([-2, -1, 0, 1, 2, 3, 5]),
        size=delivered_count,
        p=np.array([0.10, 0.20, 0.42, 0.14, 0.08, 0.04, 0.02]),
    )
    actual_delivery.loc[delivered_mask] = (
        pickup_dates.loc[delivered_mask].to_numpy()
        + pd.to_timedelta(
            np.maximum(promise_days[delivered_mask] + delivered_delta_days, 0),
            unit="D",
        )
        + pd.to_timedelta(rng.integers(9, 20, size=delivered_count), unit="h")
    )
    predicted_eta.loc[delivered_mask] = actual_delivery.loc[delivered_mask]

    in_transit_mask = statuses == "In Transit"
    in_transit_count = int(in_transit_mask.sum())
    in_transit_variance_hours = rng.choice(
        np.array([-36, -24, -12, 0, 12, 24, 48]),
        size=in_transit_count,
        p=np.array([0.08, 0.16, 0.22, 0.24, 0.16, 0.10, 0.04]),
    )
    predicted_eta.loc[in_transit_mask] = (
        promised_dates.loc[in_transit_mask].to_numpy()
        + pd.to_timedelta(18 + in_transit_variance_hours, unit="h")
    )

    delayed_mask = statuses == "Delayed"
    delayed_count = int(delayed_mask.sum())
    predicted_eta.loc[delayed_mask] = (
        promised_dates.loc[delayed_mask].to_numpy()
        + pd.to_timedelta(rng.integers(36, 144, size=delayed_count), unit="h")
    )

    failed_mask = statuses == "Failed Delivery"
    failed_count = int(failed_mask.sum())
    actual_delivery.loc[failed_mask] = (
        promised_dates.loc[failed_mask].to_numpy()
        + pd.to_timedelta(rng.integers(0, 5, size=failed_count), unit="D")
        + pd.to_timedelta(rng.integers(10, 22, size=failed_count), unit="h")
    )
    predicted_eta.loc[failed_mask] = (
        actual_delivery.loc[failed_mask].to_numpy()
        + pd.to_timedelta(rng.integers(24, 72, size=failed_count), unit="h")
    )

    returned_mask = statuses == "Returned"
    returned_count = int(returned_mask.sum())
    actual_delivery.loc[returned_mask] = (
        promised_dates.loc[returned_mask].to_numpy()
        + pd.to_timedelta(rng.integers(1, 9, size=returned_count), unit="D")
        + pd.to_timedelta(rng.integers(9, 19, size=returned_count), unit="h")
    )
    predicted_eta.loc[returned_mask] = actual_delivery.loc[returned_mask]

    current_hubs = np.where(
        delivered_mask | returned_mask,
        destination_hubs,
        np.where(rng.random(rows) < 0.62, origin_hubs, destination_hubs),
    )
    current_hubs = np.where(statuses == "Cancelled", origin_hubs, current_hubs)

    promised_due = promised_dates + pd.to_timedelta(18, unit="h")
    eta_source = predicted_eta.fillna(actual_delivery)
    eta_variance_hours = (
        (eta_source - promised_due).dt.total_seconds().div(3600).fillna(0).round(2)
    )
    delay_hours = eta_variance_hours.clip(lower=0).round(2)

    actual_exists = actual_delivery.notna()
    sla_breached = pd.Series(False, index=range(rows))
    sla_breached.loc[actual_exists] = (
        actual_delivery.loc[actual_exists].dt.normalize()
        > promised_dates.loc[actual_exists].dt.normalize()
    )
    active_without_actual = (~actual_exists) & np.isin(statuses, ["In Transit", "Delayed"])
    sla_breached.loc[active_without_actual] = (
        predicted_eta.loc[active_without_actual].dt.normalize()
        > promised_dates.loc[active_without_actual].dt.normalize()
    )

    exception_flag = pd.Series(False, index=range(rows))
    exception_flag.loc[np.isin(statuses, ["Delayed", "Failed Delivery", "Returned", "Cancelled"])] = True
    delivered_exception = delivered_mask & ((sla_breached.to_numpy()) | (rng.random(rows) < 0.035))
    exception_flag.loc[delivered_exception] = True
    active_exception = np.isin(statuses, ["In Transit", "Delayed"]) & (
        delay_hours.to_numpy() > 0
    )
    exception_flag.loc[active_exception] = True

    otif_flag = pd.Series(
        delivered_mask & (~sla_breached.to_numpy()) & (~exception_flag.to_numpy()),
        index=range(rows),
    )

    delay_reason = np.array(["None"] * rows, dtype=object)
    reason_mask = exception_flag.to_numpy() | (delay_hours.to_numpy() > 0)
    delay_reason[reason_mask] = rng.choice(
        DELAY_REASONS,
        size=int(reason_mask.sum()),
        p=np.array([0.22, 0.14, 0.10, 0.11, 0.13, 0.08, 0.08, 0.10, 0.04]),
    )

    service_base = {
        "Same Day": 80,
        "Express": 62,
        "Standard": 42,
        "Economy": 30,
        "Heavy Cargo": 140,
    }
    mode_multiplier = {"Road": 1.0, "Air": 2.4, "Sea": 0.85, "Rail": 0.95}
    segment_multiplier = {
        "Retail": 0.95,
        "SME": 1.00,
        "Enterprise": 1.18,
        "E-commerce": 1.08,
        "Government": 1.12,
    }
    revenue = np.array([service_base[service] for service in service_types], dtype=float)
    revenue += weight_kg * np.where(package_types == "Heavy", 0.42, 0.95)
    revenue += volume_cbm * 52
    revenue *= np.array([mode_multiplier[mode] for mode in shipment_modes])
    revenue *= np.array([segment_multiplier[segment] for segment in customer_segments])
    revenue *= rng.uniform(0.86, 1.22, size=rows)
    revenue = np.maximum(revenue, 15).round(2)
    cost = (revenue * rng.uniform(0.56, 0.84, size=rows)).round(2)

    risk_factor = np.zeros(rows)
    risk_factor[statuses == "Delayed"] = rng.uniform(0.25, 0.50, size=int((statuses == "Delayed").sum()))
    risk_factor[statuses == "Failed Delivery"] = rng.uniform(
        0.50, 0.80, size=int((statuses == "Failed Delivery").sum())
    )
    risk_factor[statuses == "Returned"] = rng.uniform(0.70, 1.00, size=int((statuses == "Returned").sum()))
    risk_factor[statuses == "Cancelled"] = 1.0
    revenue_at_risk = (revenue * risk_factor).round(2)

    delivery_attempts = np.zeros(rows, dtype=int)
    delivery_attempts[delivered_mask] = rng.choice(
        [1, 2, 3], size=delivered_count, p=[0.86, 0.11, 0.03]
    )
    delivery_attempts[delayed_mask] = rng.choice(
        [0, 1, 2], size=delayed_count, p=[0.50, 0.42, 0.08]
    )
    delivery_attempts[failed_mask] = rng.choice(
        [1, 2, 3], size=failed_count, p=[0.28, 0.54, 0.18]
    )
    delivery_attempts[returned_mask] = rng.choice(
        [1, 2, 3, 4], size=returned_count, p=[0.10, 0.46, 0.33, 0.11]
    )

    last_scan_time = pd.Series(pd.NaT, index=range(rows), dtype="datetime64[ns]")
    now = pd.Timestamp(as_of_date) + pd.to_timedelta(18, unit="h")
    last_scan_time.loc[delivered_mask | returned_mask | failed_mask] = (
        actual_delivery.loc[delivered_mask | returned_mask | failed_mask].to_numpy()
        - pd.to_timedelta(
            rng.integers(1, 36, size=int((delivered_mask | returned_mask | failed_mask).sum())),
            unit="h",
        )
    )
    last_scan_time.loc[in_transit_mask] = now - pd.to_timedelta(
        rng.integers(2, 96, size=in_transit_count), unit="h"
    )
    last_scan_time.loc[delayed_mask] = now - pd.to_timedelta(
        rng.integers(24, 192, size=delayed_count), unit="h"
    )
    cancelled_mask = statuses == "Cancelled"
    last_scan_time.loc[cancelled_mask] = (
        booking_dates.loc[cancelled_mask].to_numpy()
        + pd.to_timedelta(rng.integers(2, 36, size=int(cancelled_mask.sum())), unit="h")
    )

    shipment_mode_prefix = {"Road": "TRK", "Air": "AIR", "Sea": "VSL", "Rail": "RAL"}
    vehicle_ids = np.array(
        [
            f"{shipment_mode_prefix[mode]}-{rng.integers(1000, 9999)}"
            for mode in shipment_modes
        ],
        dtype=object,
    )
    driver_ids = np.array([f"DRV{rng.integers(1, 4500):05d}" for _ in range(rows)], dtype=object)

    output = pd.DataFrame(
        {
            "shipment_id": [f"SHP{number:09d}" for number in range(1, rows + 1)],
            "waybill_number": [f"WB{as_of_date:%y}{number:010d}" for number in range(1, rows + 1)],
            "booking_date": booking_dates.dt.strftime("%Y-%m-%d"),
            "pickup_date": pickup_dates.dt.strftime("%Y-%m-%d"),
            "promised_delivery_date": promised_dates.dt.strftime("%Y-%m-%d"),
            "actual_delivery_date": actual_delivery.dt.strftime("%Y-%m-%d"),
            "current_status": statuses,
            "origin_city": origins,
            "destination_city": destinations,
            "origin_hub": origin_hubs,
            "destination_hub": destination_hubs,
            "current_hub": current_hubs,
            "branch_id": branch_ids,
            "route_id": route_ids,
            "customer_id": customer_ids,
            "customer_segment": customer_segments,
            "service_type": service_types,
            "shipment_mode": shipment_modes,
            "package_type": package_types,
            "weight_kg": weight_kg,
            "volume_cbm": volume_cbm,
            "delivery_attempts": delivery_attempts,
            "delay_reason": delay_reason,
            "exception_flag": exception_flag,
            "sla_breached": sla_breached,
            "otif_flag": otif_flag,
            "revenue": revenue,
            "cost": cost,
            "revenue_at_risk": revenue_at_risk,
            "driver_id": driver_ids,
            "vehicle_id": vehicle_ids,
            "last_scan_time": last_scan_time.dt.strftime("%Y-%m-%d %H:%M:%S"),
            "last_scan_location": current_hubs,
            "predicted_eta": predicted_eta.dt.strftime("%Y-%m-%d %H:%M:%S"),
            "eta_variance_hours": eta_variance_hours,
            "delay_hours": delay_hours,
        }
    )

    return output[REQUIRED_SHIPMENT_COLUMNS]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate synthetic logistics shipment data.")
    parser.add_argument("--rows", type=int, default=100_000, help="Number of shipment rows to generate.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducible output.")
    parser.add_argument(
        "--as-of-date",
        type=str,
        default=None,
        help="Optional YYYY-MM-DD date used as the data generation anchor.",
    )
    parser.add_argument("--raw-output", type=Path, default=RAW_SHIPMENTS_PATH)
    parser.add_argument("--clean-output", type=Path, default=CLEAN_SHIPMENTS_PATH)
    parser.add_argument("--sample-output", type=Path, default=SAMPLE_SHIPMENTS_PATH)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    as_of_date = parse_iso_date(args.as_of_date)

    args.raw_output.parent.mkdir(parents=True, exist_ok=True)
    shipments = generate_shipments(args.rows, args.seed, as_of_date)
    shipments.to_csv(args.raw_output, index=False)

    cleaned = clean_shipments(
        input_path=args.raw_output,
        output_path=args.clean_output,
        sample_path=args.sample_output,
        min_rows=args.rows,
    )
    print(f"Generated {len(cleaned):,} synthetic shipment rows.")
    print(f"Raw data: {args.raw_output}")
    print(f"Clean data: {args.clean_output}")
    print(f"Sample data: {args.sample_output}")


if __name__ == "__main__":
    main()


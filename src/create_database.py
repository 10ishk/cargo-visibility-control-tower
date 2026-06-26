"""Create the SQLite database for the cargo visibility control tower."""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

import pandas as pd

from project_config import (
    CITY_METADATA,
    CLEAN_SHIPMENTS_PATH,
    DATABASE_PATH,
    PROJECT_ROOT,
)


SQL_DIR = PROJECT_ROOT / "sql"
SCHEMA_PATH = SQL_DIR / "schema.sql"
VIEWS_PATH = SQL_DIR / "create_views.sql"


def read_sql(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def bool_to_int(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    converted = df.copy()
    for column in columns:
        converted[column] = converted[column].astype(bool).astype(int)
    return converted


def build_dim_city() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "city_name": item["city"],
                "city_code": item["code"],
                "country": item["country"],
                "region": item["region"],
                "primary_hub": item["hub"],
                "branch_id": item["branch_id"],
            }
            for item in CITY_METADATA
        ]
    )


def build_dim_hub() -> pd.DataFrame:
    rows = []
    for item in CITY_METADATA:
        hub_type = "Port Gateway" if "Port" in item["hub"] or item["city"] == "Jebel Ali" else "Regional Hub"
        rows.append(
            {
                "hub_id": f"HUB-{item['code']}",
                "hub_name": item["hub"],
                "city_name": item["city"],
                "country": item["country"],
                "region": item["region"],
                "branch_id": item["branch_id"],
                "hub_type": hub_type,
            }
        )
    return pd.DataFrame(rows)


def build_dim_customer(shipments: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        shipments.groupby(["customer_id", "customer_segment"], as_index=False)
        .agg(
            total_shipments=("shipment_id", "count"),
            total_revenue=("revenue", "sum"),
            revenue_at_risk=("revenue_at_risk", "sum"),
            exception_count=("exception_flag", "sum"),
        )
        .sort_values("customer_id")
    )
    grouped["customer_name"] = grouped["customer_id"].str.replace("CUST", "Customer ", regex=False)
    grouped["total_revenue"] = grouped["total_revenue"].round(2)
    grouped["revenue_at_risk"] = grouped["revenue_at_risk"].round(2)
    return grouped[
        [
            "customer_id",
            "customer_name",
            "customer_segment",
            "total_shipments",
            "total_revenue",
            "revenue_at_risk",
            "exception_count",
        ]
    ]


def build_dim_route(shipments: pd.DataFrame) -> pd.DataFrame:
    delivery_days = (
        pd.to_datetime(shipments["actual_delivery_date"], errors="coerce")
        - pd.to_datetime(shipments["pickup_date"], errors="coerce")
    ).dt.days
    working = shipments.copy()
    working["delivery_days"] = delivery_days
    grouped = (
        working.groupby(
            [
                "route_id",
                "origin_city",
                "destination_city",
                "shipment_mode",
                "origin_hub",
                "destination_hub",
            ],
            as_index=False,
        )
        .agg(
            total_shipments=("shipment_id", "count"),
            avg_delivery_days=("delivery_days", "mean"),
            sla_breach_pct=("sla_breached", "mean"),
        )
        .sort_values("route_id")
    )
    grouped["avg_delivery_days"] = grouped["avg_delivery_days"].round(2)
    grouped["sla_breach_pct"] = (grouped["sla_breach_pct"] * 100).round(2)
    return grouped


def build_dim_date(shipments: pd.DataFrame) -> pd.DataFrame:
    date_values = pd.concat(
        [
            pd.to_datetime(shipments["booking_date"], errors="coerce"),
            pd.to_datetime(shipments["pickup_date"], errors="coerce"),
            pd.to_datetime(shipments["promised_delivery_date"], errors="coerce"),
            pd.to_datetime(shipments["actual_delivery_date"], errors="coerce"),
        ],
        ignore_index=True,
    ).dropna()
    calendar = pd.DataFrame({"full_date": pd.date_range(date_values.min(), date_values.max(), freq="D")})
    calendar["date_key"] = calendar["full_date"].dt.strftime("%Y%m%d")
    calendar["year"] = calendar["full_date"].dt.year
    calendar["quarter"] = calendar["full_date"].dt.quarter
    calendar["month"] = calendar["full_date"].dt.month
    calendar["month_name"] = calendar["full_date"].dt.strftime("%B")
    calendar["week_of_year"] = calendar["full_date"].dt.isocalendar().week.astype(int)
    calendar["day_of_month"] = calendar["full_date"].dt.day
    calendar["day_name"] = calendar["full_date"].dt.strftime("%A")
    calendar["full_date"] = calendar["full_date"].dt.strftime("%Y-%m-%d")
    return calendar[
        [
            "date_key",
            "full_date",
            "year",
            "quarter",
            "month",
            "month_name",
            "week_of_year",
            "day_of_month",
            "day_name",
        ]
    ]


def create_database(
    shipments_path: Path = CLEAN_SHIPMENTS_PATH,
    database_path: Path = DATABASE_PATH,
) -> None:
    if not shipments_path.exists():
        raise FileNotFoundError(f"Processed shipments file not found: {shipments_path}")

    database_path.parent.mkdir(parents=True, exist_ok=True)
    shipments = pd.read_csv(shipments_path, keep_default_na=False)
    shipments = bool_to_int(shipments, ["exception_flag", "sla_breached", "otif_flag"])

    with sqlite3.connect(database_path) as conn:
        conn.executescript(read_sql(SCHEMA_PATH))

        shipments.to_sql("shipments", conn, if_exists="append", index=False)
        build_dim_city().to_sql("dim_city", conn, if_exists="append", index=False)
        build_dim_hub().to_sql("dim_hub", conn, if_exists="append", index=False)
        build_dim_customer(shipments).to_sql("dim_customer", conn, if_exists="append", index=False)
        build_dim_route(shipments).to_sql("dim_route", conn, if_exists="append", index=False)
        build_dim_date(shipments).to_sql("dim_date", conn, if_exists="append", index=False)

        conn.executescript(read_sql(VIEWS_PATH))
        conn.commit()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create the SQLite analytics database.")
    parser.add_argument("--shipments", type=Path, default=CLEAN_SHIPMENTS_PATH)
    parser.add_argument("--database", type=Path, default=DATABASE_PATH)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    create_database(args.shipments, args.database)
    print(f"Created SQLite database: {args.database}")


if __name__ == "__main__":
    main()

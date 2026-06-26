"""Export executive KPI summaries from the SQLite analytics database."""

from __future__ import annotations

import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from project_config import DATABASE_PATH, KPI_CSV_PATH, KPI_JSON_PATH


def scalar(conn: sqlite3.Connection, query: str) -> float | int | str | None:
    return conn.execute(query).fetchone()[0]


def export_kpis(
    database_path: Path = DATABASE_PATH,
    json_path: Path = KPI_JSON_PATH,
    csv_path: Path = KPI_CSV_PATH,
) -> dict[str, float | int | str]:
    if not database_path.exists():
        raise FileNotFoundError(f"Database not found: {database_path}")

    with sqlite3.connect(database_path) as conn:
        kpis = {
            "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "total_shipments": scalar(conn, "SELECT COUNT(*) FROM shipments"),
            "delivered_shipments": scalar(
                conn,
                "SELECT COUNT(*) FROM shipments WHERE current_status = 'Delivered'",
            ),
            "in_transit_shipments": scalar(
                conn,
                "SELECT COUNT(*) FROM shipments WHERE current_status = 'In Transit'",
            ),
            "delayed_shipments": scalar(
                conn,
                "SELECT COUNT(*) FROM shipments WHERE current_status = 'Delayed'",
            ),
            "failed_deliveries": scalar(
                conn,
                "SELECT COUNT(*) FROM shipments WHERE current_status = 'Failed Delivery'",
            ),
            "return_rate_pct": scalar(
                conn,
                """
                SELECT ROUND(100.0 * SUM(CASE WHEN current_status = 'Returned' THEN 1 ELSE 0 END) / COUNT(*), 2)
                FROM shipments
                """,
            ),
            "sla_breach_pct": scalar(
                conn,
                "SELECT ROUND(100.0 * SUM(sla_breached) / COUNT(*), 2) FROM shipments",
            ),
            "otif_pct": scalar(
                conn,
                """
                SELECT ROUND(100.0 * SUM(otif_flag) / NULLIF(SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END), 0), 2)
                FROM shipments
                """,
            ),
            "avg_delivery_days": scalar(
                conn,
                """
                SELECT ROUND(AVG(julianday(actual_delivery_date) - julianday(pickup_date)), 2)
                FROM shipments
                WHERE actual_delivery_date IS NOT NULL
                """,
            ),
            "avg_delay_hours": scalar(conn, "SELECT ROUND(AVG(delay_hours), 2) FROM shipments"),
            "total_revenue": scalar(conn, "SELECT ROUND(SUM(revenue), 2) FROM shipments"),
            "revenue_at_risk": scalar(conn, "SELECT ROUND(SUM(revenue_at_risk), 2) FROM shipments"),
            "exception_rate_pct": scalar(
                conn,
                "SELECT ROUND(100.0 * SUM(exception_flag) / COUNT(*), 2) FROM shipments",
            ),
            "first_attempt_delivery_pct": scalar(
                conn,
                """
                SELECT ROUND(
                    100.0 * SUM(CASE WHEN current_status = 'Delivered' AND delivery_attempts = 1 THEN 1 ELSE 0 END)
                    / NULLIF(SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END), 0),
                    2
                )
                FROM shipments
                """,
            ),
            "route_delay_rate_pct": scalar(
                conn,
                "SELECT ROUND(100.0 * SUM(CASE WHEN current_status = 'Delayed' THEN 1 ELSE 0 END) / COUNT(*), 2) FROM shipments",
            ),
            "avg_last_scan_aging_hours": scalar(
                conn,
                "SELECT ROUND(AVG((julianday('now') - julianday(last_scan_time)) * 24), 2) FROM shipments",
            ),
            "high_risk_shipments": scalar(conn, "SELECT COUNT(*) FROM vw_high_risk_shipments"),
        }

        status_summary = pd.read_sql_query(
            """
            SELECT current_status, COUNT(*) AS shipment_count
            FROM shipments
            GROUP BY current_status
            ORDER BY shipment_count DESC
            """,
            conn,
        )
        top_delay_reasons = pd.read_sql_query(
            """
            SELECT delay_reason, COUNT(*) AS shipment_count, ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk
            FROM shipments
            WHERE delay_reason <> 'None'
            GROUP BY delay_reason
            ORDER BY shipment_count DESC
            LIMIT 5
            """,
            conn,
        )
        top_risk_customers = pd.read_sql_query(
            """
            SELECT customer_id, customer_segment, total_shipments, ROUND(revenue_at_risk, 2) AS revenue_at_risk
            FROM dim_customer
            ORDER BY revenue_at_risk DESC
            LIMIT 5
            """,
            conn,
        )

    json_path.parent.mkdir(parents=True, exist_ok=True)
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "summary": kpis,
        "status_summary": status_summary.to_dict(orient="records"),
        "top_delay_reasons": top_delay_reasons.to_dict(orient="records"),
        "top_risk_customers": top_risk_customers.to_dict(orient="records"),
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    pd.DataFrame(
        [{"metric": key, "value": value} for key, value in kpis.items()]
    ).to_csv(csv_path, index=False)

    return kpis


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export KPI summary files.")
    parser.add_argument("--database", type=Path, default=DATABASE_PATH)
    parser.add_argument("--json-output", type=Path, default=KPI_JSON_PATH)
    parser.add_argument("--csv-output", type=Path, default=KPI_CSV_PATH)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    kpis = export_kpis(args.database, args.json_output, args.csv_output)
    print(f"Exported {len(kpis)} KPI values.")
    print(f"JSON: {args.json_output}")
    print(f"CSV: {args.csv_output}")


if __name__ == "__main__":
    main()


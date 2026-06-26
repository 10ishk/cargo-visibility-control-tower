"""Streamlit dashboard mirror for the cargo visibility control tower."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "logistics_control_tower.db"


st.set_page_config(
    page_title="Cargo Visibility Control Tower",
    page_icon="",
    layout="wide",
)


@st.cache_data(show_spinner=False)
def load_shipments(database_path: Path) -> pd.DataFrame:
    if not database_path.exists():
        return pd.DataFrame()

    with sqlite3.connect(database_path) as conn:
        df = pd.read_sql_query("SELECT * FROM shipments", conn)

    for column in [
        "booking_date",
        "pickup_date",
        "promised_delivery_date",
        "actual_delivery_date",
        "last_scan_time",
        "predicted_eta",
    ]:
        df[column] = pd.to_datetime(df[column], errors="coerce")

    for column in ["exception_flag", "sla_breached", "otif_flag"]:
        df[column] = df[column].astype(bool)

    df["booking_month"] = df["booking_date"].dt.to_period("M").astype(str)
    df["last_scan_age_hours"] = (
        (pd.Timestamp.now() - df["last_scan_time"]).dt.total_seconds() / 3600
    ).round(1)
    return df


def currency(value: float) -> str:
    if value >= 1_000_000:
        return f"${value / 1_000_000:,.2f}M"
    if value >= 1_000:
        return f"${value / 1_000:,.1f}K"
    return f"${value:,.0f}"


def pct(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return 0.0
    return round(100 * numerator / denominator, 2)


def filter_shipments(df: pd.DataFrame) -> pd.DataFrame:
    with st.sidebar:
        st.header("Filters")
        min_date = df["booking_date"].min().date()
        max_date = df["booking_date"].max().date()
        date_range = st.date_input(
            "Booking date",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )

        selected_statuses = st.multiselect(
            "Status",
            sorted(df["current_status"].unique()),
            default=sorted(df["current_status"].unique()),
        )
        selected_branches = st.multiselect(
            "Branch",
            sorted(df["branch_id"].unique()),
            default=sorted(df["branch_id"].unique()),
        )
        selected_segments = st.multiselect(
            "Customer segment",
            sorted(df["customer_segment"].unique()),
            default=sorted(df["customer_segment"].unique()),
        )
        selected_services = st.multiselect(
            "Service type",
            sorted(df["service_type"].unique()),
            default=sorted(df["service_type"].unique()),
        )
        selected_modes = st.multiselect(
            "Shipment mode",
            sorted(df["shipment_mode"].unique()),
            default=sorted(df["shipment_mode"].unique()),
        )

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    else:
        start_date, end_date = pd.to_datetime(min_date), pd.to_datetime(max_date)

    return df[
        df["booking_date"].between(start_date, end_date)
        & df["current_status"].isin(selected_statuses)
        & df["branch_id"].isin(selected_branches)
        & df["customer_segment"].isin(selected_segments)
        & df["service_type"].isin(selected_services)
        & df["shipment_mode"].isin(selected_modes)
    ].copy()


def metric_row(df: pd.DataFrame) -> None:
    total = len(df)
    delivered = int((df["current_status"] == "Delivered").sum())
    delivered_pct = pct(delivered, total)
    sla_breach_pct = pct(int(df["sla_breached"].sum()), total)
    otif_pct = pct(int(df["otif_flag"].sum()), delivered)
    revenue_at_risk = df["revenue_at_risk"].sum()
    exception_rate = pct(int(df["exception_flag"].sum()), total)
    high_risk = len(high_risk_shipments(df))

    columns = st.columns(3)
    columns[0].metric("Total shipments", f"{total:,}")
    columns[1].metric("Delivered", f"{delivered_pct:.1f}%")
    columns[2].metric("SLA breach", f"{sla_breach_pct:.1f}%")

    columns = st.columns(3)
    columns[0].metric("OTIF", f"{otif_pct:.1f}%")
    columns[1].metric("Revenue at risk", currency(revenue_at_risk))
    columns[2].metric("High risk", f"{high_risk:,}")

    st.caption(f"Exception rate: {exception_rate:.1f}%")


def high_risk_shipments(df: pd.DataFrame) -> pd.DataFrame:
    mask = (
        df["current_status"].isin(["Delayed", "Failed Delivery", "Returned", "Cancelled"])
        | (df["eta_variance_hours"] >= 24)
        | (df["revenue_at_risk"] >= 250)
        | (df["exception_flag"])
    )
    return df.loc[mask].sort_values(
        ["revenue_at_risk", "eta_variance_hours"],
        ascending=[False, False],
    )


def render_executive(df: pd.DataFrame) -> None:
    st.subheader("Executive Overview")
    metric_row(df)

    monthly = (
        df.groupby("booking_month", as_index=False)
        .agg(
            shipments=("shipment_id", "count"),
            sla_breaches=("sla_breached", "sum"),
            revenue_at_risk=("revenue_at_risk", "sum"),
        )
        .sort_values("booking_month")
    )
    monthly["sla_breach_pct"] = (100 * monthly["sla_breaches"] / monthly["shipments"]).round(2)

    left, right = st.columns([1.35, 1])
    with left:
        st.plotly_chart(
            px.line(
                monthly,
                x="booking_month",
                y="shipments",
                markers=True,
                title="Monthly shipment trend",
            ),
            use_container_width=True,
        )
    with right:
        status_summary = df["current_status"].value_counts().reset_index()
        status_summary.columns = ["current_status", "shipments"]
        st.plotly_chart(
            px.bar(
                status_summary,
                x="shipments",
                y="current_status",
                orientation="h",
                title="Shipments by status",
                color="current_status",
            ),
            use_container_width=True,
        )

    left, middle, right = st.columns(3)
    with left:
        delay = (
            df[df["delay_reason"] != "None"]["delay_reason"]
            .value_counts()
            .head(9)
            .reset_index()
        )
        delay.columns = ["delay_reason", "shipments"]
        st.plotly_chart(
            px.bar(delay, x="shipments", y="delay_reason", orientation="h", title="Top delay reasons"),
            use_container_width=True,
        )
    with middle:
        st.plotly_chart(
            px.line(
                monthly,
                x="booking_month",
                y="sla_breach_pct",
                markers=True,
                title="SLA breach trend",
            ),
            use_container_width=True,
        )
    with right:
        st.plotly_chart(
            px.area(
                monthly,
                x="booking_month",
                y="revenue_at_risk",
                title="Revenue at risk trend",
            ),
            use_container_width=True,
        )


def render_visibility(df: pd.DataFrame) -> None:
    st.subheader("Cargo Visibility")
    left, right = st.columns(2)
    with left:
        hub_status = (
            df.groupby(["current_hub", "current_status"], as_index=False)
            .agg(shipments=("shipment_id", "count"))
            .sort_values("shipments", ascending=False)
        )
        st.plotly_chart(
            px.bar(
                hub_status,
                x="current_hub",
                y="shipments",
                color="current_status",
                title="Current shipment status by hub",
            ),
            use_container_width=True,
        )
    with right:
        aging = df.copy()
        aging["aging_bucket"] = pd.cut(
            aging["last_scan_age_hours"],
            bins=[-1, 24, 48, 72, 10_000],
            labels=["<24 hours", "24-48 hours", "48-72 hours", "72+ hours"],
        )
        aging_summary = aging["aging_bucket"].value_counts().sort_index().reset_index()
        aging_summary.columns = ["aging_bucket", "shipments"]
        st.plotly_chart(
            px.bar(aging_summary, x="aging_bucket", y="shipments", title="Last scan aging"),
            use_container_width=True,
        )

    left, right = st.columns([1.2, 1])
    with left:
        routes = (
            df.groupby("route_id", as_index=False)
            .agg(avg_eta_variance_hours=("eta_variance_hours", "mean"), shipments=("shipment_id", "count"))
            .query("shipments >= 20")
            .sort_values("avg_eta_variance_hours", ascending=False)
            .head(15)
        )
        st.plotly_chart(
            px.bar(
                routes,
                x="avg_eta_variance_hours",
                y="route_id",
                orientation="h",
                title="ETA variance by route",
            ),
            use_container_width=True,
        )
    with right:
        mode_summary = df["shipment_mode"].value_counts().reset_index()
        mode_summary.columns = ["shipment_mode", "shipments"]
        st.plotly_chart(
            px.pie(mode_summary, values="shipments", names="shipment_mode", title="Shipment mode distribution"),
            use_container_width=True,
        )

    st.dataframe(
        high_risk_shipments(df)[
            [
                "shipment_id",
                "waybill_number",
                "customer_id",
                "current_status",
                "current_hub",
                "route_id",
                "predicted_eta",
                "eta_variance_hours",
                "delay_reason",
                "revenue_at_risk",
            ]
        ].head(100),
        use_container_width=True,
        hide_index=True,
    )


def render_sla_delay(df: pd.DataFrame) -> None:
    st.subheader("SLA and Delay Analysis")
    branch = (
        df.groupby("branch_id", as_index=False)
        .agg(shipments=("shipment_id", "count"), sla_breaches=("sla_breached", "sum"))
    )
    branch["sla_breach_pct"] = (100 * branch["sla_breaches"] / branch["shipments"]).round(2)

    route = (
        df.groupby("route_id", as_index=False)
        .agg(shipments=("shipment_id", "count"), delayed=("current_status", lambda x: (x == "Delayed").sum()))
        .query("shipments >= 20")
    )
    route["delay_rate_pct"] = (100 * route["delayed"] / route["shipments"]).round(2)
    route = route.sort_values("delay_rate_pct", ascending=False).head(20)

    left, right = st.columns(2)
    with left:
        st.plotly_chart(
            px.bar(
                branch.sort_values("sla_breach_pct", ascending=False),
                x="branch_id",
                y="sla_breach_pct",
                title="SLA breach % by branch",
            ),
            use_container_width=True,
        )
    with right:
        st.plotly_chart(
            px.bar(
                route,
                x="delay_rate_pct",
                y="route_id",
                orientation="h",
                title="Top delayed routes",
            ),
            use_container_width=True,
        )

    left, right = st.columns(2)
    with left:
        reason = (
            df[df["delay_reason"] != "None"]["delay_reason"]
            .value_counts()
            .reset_index()
        )
        reason.columns = ["delay_reason", "shipments"]
        st.plotly_chart(
            px.bar(reason, x="delay_reason", y="shipments", title="Delay reason Pareto"),
            use_container_width=True,
        )
    with right:
        st.plotly_chart(
            px.histogram(
                df[df["delay_hours"] > 0],
                x="delay_hours",
                nbins=40,
                title="Delay hours distribution",
            ),
            use_container_width=True,
        )


def render_hub_branch(df: pd.DataFrame) -> None:
    st.subheader("Hub and Branch Performance")
    branch = (
        df.groupby("branch_id", as_index=False)
        .agg(
            shipments=("shipment_id", "count"),
            sla_breaches=("sla_breached", "sum"),
            exceptions=("exception_flag", "sum"),
            first_attempt=("delivery_attempts", lambda x: (x == 1).sum()),
            delivered=("current_status", lambda x: (x == "Delivered").sum()),
        )
        .sort_values("shipments", ascending=False)
    )
    branch["sla_breach_pct"] = (100 * branch["sla_breaches"] / branch["shipments"]).round(2)
    branch["exception_rate_pct"] = (100 * branch["exceptions"] / branch["shipments"]).round(2)
    branch["first_attempt_delivery_pct"] = (
        100 * branch["first_attempt"] / branch["delivered"].replace(0, pd.NA)
    ).round(2)

    left, right = st.columns(2)
    with left:
        st.plotly_chart(
            px.bar(
                branch.head(15),
                x="shipments",
                y="branch_id",
                color="sla_breach_pct",
                orientation="h",
                title="Branch ranking",
            ),
            use_container_width=True,
        )
    with right:
        hub = (
            df.groupby("current_hub", as_index=False)
            .agg(delayed=("current_status", lambda x: (x == "Delayed").sum()), avg_delay_hours=("delay_hours", "mean"))
            .sort_values("delayed", ascending=False)
        )
        st.plotly_chart(
            px.bar(hub, x="current_hub", y="delayed", color="avg_delay_hours", title="Hub congestion"),
            use_container_width=True,
        )

    st.dataframe(
        branch[
            [
                "branch_id",
                "shipments",
                "sla_breach_pct",
                "exception_rate_pct",
                "first_attempt_delivery_pct",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )


def render_customer_risk(df: pd.DataFrame) -> None:
    st.subheader("Customer and Revenue Risk")
    customer = (
        df.groupby(["customer_id", "customer_segment"], as_index=False)
        .agg(
            shipments=("shipment_id", "count"),
            revenue=("revenue", "sum"),
            revenue_at_risk=("revenue_at_risk", "sum"),
            exceptions=("exception_flag", "sum"),
            otif=("otif_flag", "sum"),
            delivered=("current_status", lambda x: (x == "Delivered").sum()),
        )
        .sort_values("revenue_at_risk", ascending=False)
    )
    customer["otif_pct"] = (100 * customer["otif"] / customer["delivered"].replace(0, pd.NA)).round(2)
    customer["exception_rate_pct"] = (100 * customer["exceptions"] / customer["shipments"]).round(2)

    left, right = st.columns(2)
    with left:
        st.plotly_chart(
            px.bar(
                customer.head(15),
                x="revenue_at_risk",
                y="customer_id",
                color="customer_segment",
                orientation="h",
                title="Revenue at risk by customer",
            ),
            use_container_width=True,
        )
    with right:
        segment = (
            df.groupby("customer_segment", as_index=False)
            .agg(shipments=("shipment_id", "count"), delayed=("current_status", lambda x: (x == "Delayed").sum()))
        )
        segment["delay_rate_pct"] = (100 * segment["delayed"] / segment["shipments"]).round(2)
        st.plotly_chart(
            px.bar(segment, x="customer_segment", y="delay_rate_pct", title="Delay rate by customer segment"),
            use_container_width=True,
        )

    st.dataframe(
        customer[
            [
                "customer_id",
                "customer_segment",
                "shipments",
                "revenue",
                "revenue_at_risk",
                "exception_rate_pct",
                "otif_pct",
            ]
        ].head(100),
        use_container_width=True,
        hide_index=True,
    )


def main() -> None:
    st.title("Cargo Visibility Control Tower")
    st.caption("Synthetic logistics BI dashboard for shipment visibility, SLA risk, exceptions, and revenue exposure.")

    df = load_shipments(DATABASE_PATH)
    if df.empty:
        st.error("Database not found. Run the generator and database scripts first.")
        st.code(
            "python src/generate_synthetic_data.py --rows 100000\n"
            "python src/create_database.py\n"
            "streamlit run app/streamlit_app.py",
            language="bash",
        )
        return

    filtered = filter_shipments(df)
    if filtered.empty:
        st.warning("No shipments match the selected filters.")
        return

    tabs = st.tabs(
        [
            "Executive Overview",
            "Cargo Visibility",
            "SLA and Delay Analysis",
            "Hub and Branch Performance",
            "Customer and Revenue Risk",
        ]
    )
    with tabs[0]:
        render_executive(filtered)
    with tabs[1]:
        render_visibility(filtered)
    with tabs[2]:
        render_sla_delay(filtered)
    with tabs[3]:
        render_hub_branch(filtered)
    with tabs[4]:
        render_customer_risk(filtered)


if __name__ == "__main__":
    main()

# Cargo Visibility Control Tower Dashboard

## Business Problem

Logistics teams need a single control tower to monitor shipment visibility, SLA breaches, exceptions, hub and branch performance, and revenue at risk. This project turns synthetic cargo operations data into SQL analysis, KPI exports, Power BI-ready documentation, and a Streamlit dashboard mirror.

## Solution Overview

The project builds a local BI workflow:

```text
Synthetic shipments -> Cleaning and validation -> SQLite model -> SQL views and KPI exports -> Power BI docs + Streamlit dashboard
```

The current development dataset is intentionally small at 2,000 rows. The generator supports larger synthetic runs later when deeper volume testing is needed.

## Tech Stack

- Python: data generation, cleaning, validation, KPI exports
- SQLite: analytics database and dashboard views
- SQL: analysis queries and reusable views
- Power BI: DAX measures, Power Query steps, dashboard wireframe
- Streamlit and Plotly: interactive dashboard mirror

## Dataset

The dataset is fully synthetic and contains shipment-level logistics records with:

- Shipment status, origin, destination, hub, branch, route, customer, service, mode, package type
- SLA breach, OTIF, exception, delay reason, ETA variance, delay hours
- Revenue, cost, and revenue at risk
- Last scan time/location and predicted ETA

Main fact table:

- `shipments`

Dimension tables:

- `dim_city`
- `dim_hub`
- `dim_customer`
- `dim_route`
- `dim_date`

## KPIs Tracked

- Total shipments
- Delivered shipments
- In-transit shipments
- Delayed shipments
- Failed deliveries
- Return rate
- SLA breach %
- OTIF %
- Average delivery time
- Average delay hours
- Revenue
- Revenue at risk
- Exception rate
- First-attempt delivery %
- Branch SLA breach %
- Route delay rate
- Last scan aging
- High-risk shipments

## Dashboard Pages

1. Executive Overview
2. Cargo Visibility
3. SLA and Delay Analysis
4. Hub and Branch Performance
5. Customer and Revenue Risk

## Repository Structure

```text
cargo-visibility-control-tower/
|-- README.md
|-- PROJECT_PLAYBOOK.md
|-- requirements.txt
|-- .env.example
|-- data/
|   |-- raw/
|   |-- processed/
|   `-- sample/
|-- src/
|   |-- generate_synthetic_data.py
|   |-- clean_data.py
|   |-- create_database.py
|   |-- kpi_calculations.py
|   `-- project_config.py
|-- sql/
|   |-- schema.sql
|   |-- analysis_queries.sql
|   `-- create_views.sql
|-- powerbi/
|   |-- dax_measures.md
|   |-- power_query_steps.md
|   |-- dashboard_wireframe.md
|   `-- screenshots/
|-- app/
|   `-- streamlit_app.py
|-- docs/
|   |-- business_problem.md
|   |-- kpi_definitions.md
|   |-- data_dictionary.md
|   |-- setup.md
|   |-- database.md
|   |-- architecture.md
|   |-- changelog.md
|   `-- project_walkthrough.md
`-- outputs/
    |-- charts/
    `-- reports/
```

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate the current development dataset:

```bash
python src/generate_synthetic_data.py --rows 2000
```

Build the SQLite database:

```bash
python src/create_database.py
```

Export KPI summaries:

```bash
python src/kpi_calculations.py
```

Run the dashboard:

```bash
streamlit run app/streamlit_app.py
```

For a larger synthetic dataset later:

```bash
python src/generate_synthetic_data.py --rows 100000
```

## SQL Examples

SLA breach by branch:

```sql
SELECT
  branch_id,
  COUNT(*) AS total_shipments,
  SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) AS sla_breaches,
  ROUND(100.0 * SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_breach_pct
FROM shipments
GROUP BY branch_id
ORDER BY sla_breach_pct DESC;
```

High-risk shipments:

```sql
SELECT *
FROM vw_high_risk_shipments
ORDER BY revenue_at_risk DESC, eta_variance_hours DESC
LIMIT 100;
```

## Power BI Measures

Power BI DAX measures are documented in `powerbi/dax_measures.md`. The model and refresh steps are documented in `powerbi/power_query_steps.md`.

## Screenshots

![Streamlit Executive Overview](powerbi/screenshots/streamlit_executive_overview.png)

Screenshot path:

```text
powerbi/screenshots/streamlit_executive_overview.png
```

## Business Impact

The dashboard helps operations and leadership identify shipment exceptions, isolate underperforming routes and branches, monitor SLA risk, and prioritize escalations based on financial exposure.

## Future Improvements

- Replace or augment synthetic data with approved real/open logistics data.
- Add predictive ETA modeling.
- Add anomaly detection for delayed shipments.
- Add customer risk scoring.
- Add automated daily report exports.
- Add Slack/email alert simulation.
- Add Power BI row-level security examples.

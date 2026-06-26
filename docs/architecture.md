# Architecture

## Overview

This project is a local BI pipeline for a cargo visibility control tower.

```text
Synthetic data generation -> Cleaning/validation -> SQLite model -> SQL/KPI exports -> Power BI + Streamlit dashboards
```

## Main Modules

- `src/generate_synthetic_data.py`: creates realistic synthetic logistics records.
- `src/clean_data.py`: normalizes fields and validates business rules.
- `src/create_database.py`: creates SQLite fact and dimension tables.
- `src/kpi_calculations.py`: exports executive KPI summaries.
- `app/streamlit_app.py`: interactive dashboard mirror.
- `sql/`: schema, analysis queries, and reusable views.
- `powerbi/`: DAX, Power Query, and dashboard wireframe documentation.

## Data Model

The model centers on `shipments` as the fact table. Dimensions support filtering and grouping by date, city, hub, customer, and route.

## Design Decisions

- SQLite is used for portability.
- Data is synthetic to avoid confidentiality risk.
- Streamlit is included so the dashboard can be viewed without Power BI Desktop.
- Power BI instructions are documented so the project can still be recreated as a `.pbix` file.


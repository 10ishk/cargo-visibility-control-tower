# Project Walkthrough

## Workflow

1. Generate synthetic logistics shipment records.
2. Clean and validate the generated data.
3. Load the fact and dimension tables into SQLite.
4. Run reusable SQL queries and views for analysis.
5. Export executive KPIs to JSON and CSV.
6. Build Power BI pages from the documented model and DAX measures.
7. Use Streamlit as an interactive dashboard mirror.

## What This Demonstrates

- Translating a logistics business problem into measurable KPIs.
- Building a repeatable data pipeline with Python.
- Modeling a star-schema-style analytics database.
- Writing SQL for operational and executive analysis.
- Creating DAX measures for Power BI reporting.
- Presenting results through an interactive dashboard.

## Design Notes

- SLA logic differs for delivered and active shipments.
- OTIF requires both on-time delivery and no exception.
- Revenue at risk changes by exception severity.
- High-risk shipments combine status, ETA variance, exception status, and financial exposure.
- SQLite makes the project easy to run locally while keeping the design close to a BI database workflow.

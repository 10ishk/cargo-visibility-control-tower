# Cargo Visibility Control Tower Dashboard

## Purpose
Build a DP World/logistics-focused BI project that translates logistics operations into KPIs, dashboards, SQL, and business recommendations. The project should look like a real control tower used by leadership, operations, branch managers, and customer teams to monitor shipment visibility, SLA breaches, exceptions, hub/branch performance, and revenue-at-risk.

## Business Problem
A logistics company needs one dashboard to answer:
- Which shipments are delayed, failed, returned, delivered, or in transit?
- Which hubs/branches/routes are causing SLA breaches?
- What are the biggest delay reasons?
- Which customers create high exception volume?
- How much revenue is at risk due to delays or failed deliveries?
- Which shipments require immediate escalation?

## Target Users
- Operations Manager: wants delays, exception counts, and branch ranking.
- Control Tower Team: wants high-risk shipment visibility.
- Sales/Customer Success: wants customer-specific risk and SLA performance.
- Leadership: wants executive KPIs and revenue-at-risk.
- BI/Data Analyst: wants clean schema, SQL views, DAX measures, and repeatable reporting.

## Tech Stack
- Python: synthetic data generation and cleaning
- SQL: SQLite or PostgreSQL database, schema, views, and analysis queries
- Power BI: final dashboard, DAX, Power Query, data model
- Streamlit: optional interactive dashboard mirror
- Plotly: charts for Streamlit
- GitHub: professional documentation and screenshots

## Dataset Requirements
Generate fully synthetic logistics data. Do not use any confidential or company data.

Create at least 100,000 shipment records.

### Main table: `shipments`
Required columns:
- shipment_id
- waybill_number
- booking_date
- pickup_date
- promised_delivery_date
- actual_delivery_date
- current_status: Delivered, In Transit, Delayed, Failed Delivery, Returned, Cancelled
- origin_city
- destination_city
- origin_hub
- destination_hub
- current_hub
- branch_id
- route_id
- customer_id
- customer_segment: Retail, SME, Enterprise, E-commerce, Government
- service_type: Same Day, Express, Standard, Economy, Heavy Cargo
- shipment_mode: Road, Air, Sea, Rail
- package_type: Document, Parcel, Pallet, Fragile, Heavy
- weight_kg
- volume_cbm
- delivery_attempts
- delay_reason
- exception_flag
- sla_breached
- otif_flag
- revenue
- cost
- revenue_at_risk
- driver_id
- vehicle_id
- last_scan_time
- last_scan_location
- predicted_eta
- eta_variance_hours
- delay_hours

### Dimension tables
Create:
- dim_city
- dim_hub
- dim_customer
- dim_route
- dim_date

## Synthetic Data Logic
Use realistic logistics rules:
- Booking dates should span the last 18 months.
- Same Day service: 0-1 day promised delivery.
- Express: 1-3 days.
- Standard: 3-6 days.
- Economy: 5-10 days.
- Heavy Cargo: 7-18 days.

Status distribution:
- Delivered: 68-75%
- In Transit: 10-15%
- Delayed: 6-10%
- Failed Delivery: 3-5%
- Returned: 2-4%
- Cancelled: 1-2%

Delay reasons:
- Hub Congestion
- Address Issue
- Vehicle Breakdown
- Weather
- Customer Unavailable
- Documentation Issue
- Customs Delay
- Capacity Constraint
- Other

SLA logic:
```text
sla_breached = actual_delivery_date > promised_delivery_date
```
For in-transit shipments, use `predicted_eta > promised_delivery_date` to flag expected breach.

OTIF logic:
```text
otif_flag = Delivered AND actual_delivery_date <= promised_delivery_date AND exception_flag == False
```

Revenue-at-risk logic:
- Delayed: 25-50% of revenue
- Failed Delivery: 50-80% of revenue
- Returned: 70-100% of revenue
- Cancelled: 100% of revenue

## Required KPIs
Implement in SQL and DAX:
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

## DAX Measures
Create `powerbi/dax_measures.md` with at least:
```DAX
Total Shipments = COUNTROWS(shipments)
Delivered Shipments = CALCULATE([Total Shipments], shipments[current_status] = "Delivered")
Delayed Shipments = CALCULATE([Total Shipments], shipments[current_status] = "Delayed")
SLA Breach Count = CALCULATE([Total Shipments], shipments[sla_breached] = TRUE())
SLA Breach % = DIVIDE([SLA Breach Count], [Total Shipments])
OTIF Count = CALCULATE([Total Shipments], shipments[otif_flag] = TRUE())
OTIF % = DIVIDE([OTIF Count], [Delivered Shipments])
Total Revenue = SUM(shipments[revenue])
Revenue at Risk = SUM(shipments[revenue_at_risk])
Exception Rate = DIVIDE(CALCULATE([Total Shipments], shipments[exception_flag] = TRUE()), [Total Shipments])
Average Delay Hours = AVERAGE(shipments[delay_hours])
First Attempt Delivery % = DIVIDE(CALCULATE([Delivered Shipments], shipments[delivery_attempts] = 1), [Delivered Shipments])
```

## SQL Queries
Create `sql/analysis_queries.sql` with queries for:
1. Shipment status summary
2. SLA breach by branch
3. SLA breach by route
4. Top delay reasons
5. Revenue at risk by customer
6. Delayed shipments by hub
7. OTIF by service type
8. First attempt delivery by city
9. High-risk shipments based on ETA
10. Last scan aging report

Example:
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

## Power BI Dashboard Pages

### Page 1: Executive Overview
Cards:
- Total shipments
- Delivered %
- SLA breach %
- OTIF %
- Revenue at risk
- Exception rate

Charts:
- Monthly shipment trend
- Shipments by status
- Top delay reasons
- SLA breach trend
- Revenue at risk trend

### Page 2: Cargo Visibility
Show:
- Current shipment status by hub
- Last scan aging
- High-risk shipment table
- ETA variance by route
- Shipment mode distribution

### Page 3: SLA and Delay Analysis
Show:
- SLA breach % by branch
- SLA breach % by route
- Delay reason Pareto
- Delay hours distribution
- Top delayed routes

### Page 4: Hub and Branch Performance
Show:
- Branch ranking
- Hub congestion
- Average delivery time by hub
- Exception rate by branch
- First-attempt delivery %

### Page 5: Customer and Revenue Risk
Show:
- Revenue at risk by customer
- Delay rate by customer segment
- OTIF by customer
- Top customers with repeated exceptions

## Optional Streamlit App
Create `app/streamlit_app.py` so the dashboard can be viewed without Power BI.
Features:
- KPI cards
- date filters
- region filters
- status charts
- SLA breach chart
- delay reason chart
- revenue-at-risk table
- high-risk shipments table

Run:
```bash
streamlit run app/streamlit_app.py
```

## Repository Structure
```text
cargo-visibility-control-tower/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/
│   ├── processed/
│   └── sample/
├── src/
│   ├── generate_synthetic_data.py
│   ├── clean_data.py
│   ├── create_database.py
│   └── kpi_calculations.py
├── sql/
│   ├── schema.sql
│   ├── analysis_queries.sql
│   └── create_views.sql
├── powerbi/
│   ├── dashboard_wireframe.md
│   ├── dax_measures.md
│   ├── power_query_steps.md
│   └── screenshots/
├── app/
│   └── streamlit_app.py
├── docs/
│   ├── business_problem.md
│   ├── kpi_definitions.md
│   ├── data_dictionary.md
│   └── project_walkthrough.md
└── outputs/
    ├── charts/
    └── reports/
```

## Codex Build Instructions
1. Create the repository structure.
2. Build `src/generate_synthetic_data.py` with CLI argument `--rows`, default 100000.
3. Save generated data to `data/raw/shipments_raw.csv` and `data/processed/shipments_clean.csv`.
4. Build `src/create_database.py` to create SQLite database `data/processed/logistics_control_tower.db`.
5. Create `sql/schema.sql`, `sql/analysis_queries.sql`, and `sql/create_views.sql`.
6. Build `src/kpi_calculations.py` to export `outputs/reports/kpi_summary.json` and `.csv`.
7. Create Power BI docs: DAX measures, Power Query steps, and dashboard wireframe.
8. Build optional Streamlit app.
9. Create a professional README with screenshots, business problem, KPIs, and run instructions.

## Acceptance Criteria
Project is complete only when:
- 100k+ synthetic shipment records exist.
- SQL database works.
- 10+ analysis queries exist.
- DAX measures are documented.
- Streamlit dashboard runs.
- README is polished.
- Screenshots are added.
- KPI definitions and data dictionary exist.

## README Template
```markdown
# Cargo Visibility Control Tower Dashboard
## Business Problem
## Solution Overview
## Tech Stack
## Dataset
## KPIs Tracked
## Dashboard Pages
## Repository Structure
## How to Run
## SQL Examples
## Power BI Measures
## Screenshots
## Business Impact
## Future Improvements
```

## Future Enhancements
- Predictive ETA model
- anomaly detection for delayed shipments
- customer risk score
- automated daily report export
- Slack/email alert simulation
- role-based dashboard pages
- data quality scorecard
- Power BI row-level security example

# Power Query Steps

## Data Sources

Use either source depending on your Power BI setup:

1. CSV source: `data/processed/shipments_clean.csv`
2. SQLite source: `data/processed/logistics_control_tower.db`

The CSV path is the simplest import path in Power BI Desktop. The SQLite database is better when using the prepared dimension tables and views.

## CSV Import Steps

1. Open Power BI Desktop.
2. Select **Get Data > Text/CSV**.
3. Choose `data/processed/shipments_clean.csv`.
4. Select **Transform Data**.
5. Confirm data types:
   - Date: `booking_date`, `pickup_date`, `promised_delivery_date`, `actual_delivery_date`
   - Date/Time: `last_scan_time`, `predicted_eta`
   - True/False: `exception_flag`, `sla_breached`, `otif_flag`
   - Decimal number: `weight_kg`, `volume_cbm`, `revenue`, `cost`, `revenue_at_risk`, `eta_variance_hours`, `delay_hours`
   - Whole number: `delivery_attempts`
   - Text: IDs, status, hub, route, city, customer, segment, service, mode, package, reason
6. Replace blank `actual_delivery_date` and `predicted_eta` values with null.
7. Add a date table or import `dim_date` from SQLite.
8. Close and apply.

## SQLite Import Steps

1. Install an SQLite ODBC driver if Power BI Desktop does not show SQLite as a native connector.
2. Connect to `data/processed/logistics_control_tower.db`.
3. Import these tables:
   - `shipments`
   - `dim_city`
   - `dim_hub`
   - `dim_customer`
   - `dim_route`
   - `dim_date`
4. Optionally import views:
   - `vw_executive_kpis`
   - `vw_monthly_trends`
   - `vw_branch_performance`
   - `vw_route_performance`
   - `vw_customer_risk`
   - `vw_hub_visibility`
   - `vw_high_risk_shipments`
   - `vw_last_scan_aging`

## Model Relationships

- `shipments[booking_date]` to `dim_date[full_date]`
- `shipments[destination_city]` to `dim_city[city_name]`
- `shipments[current_hub]` to `dim_hub[hub_name]`
- `shipments[customer_id]` to `dim_customer[customer_id]`
- `shipments[route_id]` to `dim_route[route_id]`

Recommended relationship direction: single direction from dimension to fact.

## Report Filters

Use slicers for:

- Booking date
- Current status
- Customer segment
- Branch
- Route
- Service type
- Shipment mode
- Current hub

## Refresh Notes

When data is regenerated:

1. Run `python src/generate_synthetic_data.py --rows 100000`.
2. Run `python src/create_database.py`.
3. Refresh Power BI.


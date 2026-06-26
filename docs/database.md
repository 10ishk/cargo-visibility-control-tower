# Database Documentation

The project uses SQLite for a portable local analytics database.

Database path:

```text
data/processed/logistics_control_tower.db
```

## Tables

- `shipments`: shipment-level fact table.
- `dim_city`: city metadata.
- `dim_hub`: hub metadata.
- `dim_customer`: customer-level dimension and rollup.
- `dim_route`: route-level dimension and rollup.
- `dim_date`: calendar dimension.

## Views

- `vw_executive_kpis`
- `vw_monthly_trends`
- `vw_branch_performance`
- `vw_route_performance`
- `vw_customer_risk`
- `vw_hub_visibility`
- `vw_high_risk_shipments`
- `vw_last_scan_aging`

## Indexes

Indexes are added for dashboard filter and grouping fields:

- booking date
- status
- branch
- route
- customer
- hub
- SLA flag
- OTIF flag
- exception flag
- delay reason


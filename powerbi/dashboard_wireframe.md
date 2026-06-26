# Dashboard Wireframe

## Page 1: Executive Overview

Primary users: leadership, operations manager, customer success.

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

Recommended filters:

- Booking date
- Region/city
- Customer segment
- Service type
- Shipment mode

## Page 2: Cargo Visibility

Primary users: control tower team, operations team.

Visuals:

- Current shipment status by hub
- Last scan aging by bucket
- High-risk shipment table
- ETA variance by route
- Shipment mode distribution

High-risk shipment table columns:

- shipment_id
- waybill_number
- customer_id
- current_status
- current_hub
- route_id
- promised_delivery_date
- predicted_eta
- eta_variance_hours
- delay_reason
- revenue_at_risk

## Page 3: SLA and Delay Analysis

Primary users: operations manager, branch manager.

Visuals:

- SLA breach % by branch
- SLA breach % by route
- Delay reason Pareto
- Delay hours distribution
- Top delayed routes

## Page 4: Hub and Branch Performance

Primary users: branch managers, logistics leadership.

Visuals:

- Branch ranking
- Hub congestion
- Average delivery time by hub
- Exception rate by branch
- First-attempt delivery %

## Page 5: Customer and Revenue Risk

Primary users: sales, customer success, leadership.

Visuals:

- Revenue at risk by customer
- Delay rate by customer segment
- OTIF by customer
- Top customers with repeated exceptions

## Design Notes

- Use a dense operational layout rather than a marketing-style page.
- Keep KPI cards on the first row.
- Use status colors consistently across pages.
- Keep high-risk tables sortable and filterable.
- Use drill-through from customer/branch/route charts to shipment detail where possible.


# KPI Definitions

## Total Shipments

Count of all shipment records.

## Delivered Shipments

Count of shipments where `current_status = Delivered`.

## In-Transit Shipments

Count of shipments where `current_status = In Transit`.

## Delayed Shipments

Count of shipments where `current_status = Delayed`.

## Failed Deliveries

Count of shipments where `current_status = Failed Delivery`.

## Return Rate %

Returned shipments divided by total shipments.

## SLA Breach %

Shipments with `sla_breached = True` divided by total shipments.

For completed shipments:

```text
sla_breached = actual_delivery_date > promised_delivery_date
```

For active shipments:

```text
sla_breached = predicted_eta > promised_delivery_date
```

## OTIF %

On-time in-full shipments divided by delivered shipments.

```text
otif_flag = Delivered AND actual_delivery_date <= promised_delivery_date AND exception_flag = False
```

## Average Delivery Time

Average days between `pickup_date` and `actual_delivery_date` for shipments with an actual delivery date.

## Average Delay Hours

Average value of `delay_hours`.

## Revenue

Sum of `revenue`.

## Revenue At Risk

Sum of `revenue_at_risk`.

Risk rules:

- Delayed: 25-50% of revenue
- Failed Delivery: 50-80% of revenue
- Returned: 70-100% of revenue
- Cancelled: 100% of revenue

## Exception Rate

Shipments with `exception_flag = True` divided by total shipments.

## First-Attempt Delivery %

Delivered shipments with `delivery_attempts = 1` divided by delivered shipments.

## Branch SLA Breach %

SLA breaches divided by total shipments for each branch.

## Route Delay Rate

Delayed shipments divided by total shipments for each route.

## Last Scan Aging

Hours since `last_scan_time`.

## High-Risk Shipments

Shipments that meet at least one condition:

- Status is Delayed, Failed Delivery, Returned, or Cancelled
- ETA variance is 24 hours or more
- Revenue at risk is at least 250
- Exception flag is true


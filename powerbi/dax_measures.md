# Power BI DAX Measures

These measures assume the imported fact table is named `shipments` and boolean columns are loaded as True/False values.

```DAX
Total Shipments = COUNTROWS(shipments)

Delivered Shipments =
CALCULATE([Total Shipments], shipments[current_status] = "Delivered")

In Transit Shipments =
CALCULATE([Total Shipments], shipments[current_status] = "In Transit")

Delayed Shipments =
CALCULATE([Total Shipments], shipments[current_status] = "Delayed")

Failed Deliveries =
CALCULATE([Total Shipments], shipments[current_status] = "Failed Delivery")

Returned Shipments =
CALCULATE([Total Shipments], shipments[current_status] = "Returned")

Return Rate % =
DIVIDE([Returned Shipments], [Total Shipments])

SLA Breach Count =
CALCULATE([Total Shipments], shipments[sla_breached] = TRUE())

SLA Breach % =
DIVIDE([SLA Breach Count], [Total Shipments])

OTIF Count =
CALCULATE([Total Shipments], shipments[otif_flag] = TRUE())

OTIF % =
DIVIDE([OTIF Count], [Delivered Shipments])

Total Revenue =
SUM(shipments[revenue])

Total Cost =
SUM(shipments[cost])

Gross Margin =
[Total Revenue] - [Total Cost]

Gross Margin % =
DIVIDE([Gross Margin], [Total Revenue])

Revenue at Risk =
SUM(shipments[revenue_at_risk])

Revenue at Risk % =
DIVIDE([Revenue at Risk], [Total Revenue])

Exception Count =
CALCULATE([Total Shipments], shipments[exception_flag] = TRUE())

Exception Rate =
DIVIDE([Exception Count], [Total Shipments])

Average Delivery Time =
AVERAGEX(
    FILTER(shipments, NOT ISBLANK(shipments[actual_delivery_date])),
    DATEDIFF(shipments[pickup_date], shipments[actual_delivery_date], DAY)
)

Average Delay Hours =
AVERAGE(shipments[delay_hours])

First Attempt Deliveries =
CALCULATE(
    [Delivered Shipments],
    shipments[delivery_attempts] = 1
)

First Attempt Delivery % =
DIVIDE([First Attempt Deliveries], [Delivered Shipments])

Branch SLA Breach % =
DIVIDE([SLA Breach Count], [Total Shipments])

Route Delay Count =
CALCULATE([Total Shipments], shipments[current_status] = "Delayed")

Route Delay Rate =
DIVIDE([Route Delay Count], [Total Shipments])

Last Scan Aging Hours =
AVERAGEX(
    shipments,
    DATEDIFF(shipments[last_scan_time], NOW(), HOUR)
)

High-Risk Shipments =
CALCULATE(
    [Total Shipments],
    FILTER(
        shipments,
        shipments[current_status] IN {"Delayed", "Failed Delivery", "Returned", "Cancelled"}
            || shipments[eta_variance_hours] >= 24
            || shipments[revenue_at_risk] >= 250
            || shipments[exception_flag] = TRUE()
    )
)

High-Risk Shipment % =
DIVIDE([High-Risk Shipments], [Total Shipments])
```

## Recommended Formatting

- Percentage measures: percentage with one or two decimals.
- Revenue measures: currency with thousands separator.
- Average delivery time: decimal number with two decimals.
- Count measures: whole number with thousands separator.


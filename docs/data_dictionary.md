# Data Dictionary

## shipments

| Column | Description |
|---|---|
| shipment_id | Unique synthetic shipment ID. |
| waybill_number | Unique synthetic waybill number. |
| booking_date | Date shipment was booked. |
| pickup_date | Date shipment was picked up. |
| promised_delivery_date | SLA promised delivery date. |
| actual_delivery_date | Actual completion/failure/return date when applicable. |
| current_status | Delivered, In Transit, Delayed, Failed Delivery, Returned, or Cancelled. |
| origin_city | Origin city. |
| destination_city | Destination city. |
| origin_hub | Hub associated with origin city. |
| destination_hub | Hub associated with destination city. |
| current_hub | Current or last known hub. |
| branch_id | Destination branch ID. |
| route_id | Route identifier built from origin, destination, and shipment mode. |
| customer_id | Synthetic customer ID. |
| customer_segment | Retail, SME, Enterprise, E-commerce, or Government. |
| service_type | Same Day, Express, Standard, Economy, or Heavy Cargo. |
| shipment_mode | Road, Air, Sea, or Rail. |
| package_type | Document, Parcel, Pallet, Fragile, or Heavy. |
| weight_kg | Shipment weight in kilograms. |
| volume_cbm | Shipment volume in cubic meters. |
| delivery_attempts | Number of delivery attempts. |
| delay_reason | Delay or exception reason; `None` when not applicable. |
| exception_flag | True when shipment has an operational exception. |
| sla_breached | True when actual delivery or predicted ETA breaches the SLA date. |
| otif_flag | True when delivered on time with no exception. |
| revenue | Synthetic shipment revenue. |
| cost | Synthetic shipment cost. |
| revenue_at_risk | Revenue exposure from delay, failed delivery, return, or cancellation. |
| driver_id | Synthetic driver ID. |
| vehicle_id | Synthetic vehicle ID. |
| last_scan_time | Timestamp of last scan. |
| last_scan_location | Last scan hub/location. |
| predicted_eta | Predicted ETA for active or exception shipments. |
| eta_variance_hours | Difference between predicted/actual ETA and promised delivery deadline. |
| delay_hours | Positive ETA variance in hours. |

## Dimension Tables

### dim_city

City metadata including country, region, primary hub, and branch.

### dim_hub

Hub metadata including hub ID, hub name, city, region, country, branch, and hub type.

### dim_customer

Customer-level aggregation with segment, shipment count, revenue, revenue at risk, and exception count.

### dim_route

Route-level aggregation with origin, destination, mode, hubs, shipment count, average delivery days, and SLA breach percentage.

### dim_date

Calendar table for date filtering and trend analysis.


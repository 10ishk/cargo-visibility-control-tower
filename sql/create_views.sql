DROP VIEW IF EXISTS vw_executive_kpis;
DROP VIEW IF EXISTS vw_monthly_trends;
DROP VIEW IF EXISTS vw_branch_performance;
DROP VIEW IF EXISTS vw_route_performance;
DROP VIEW IF EXISTS vw_customer_risk;
DROP VIEW IF EXISTS vw_hub_visibility;
DROP VIEW IF EXISTS vw_high_risk_shipments;
DROP VIEW IF EXISTS vw_last_scan_aging;

CREATE VIEW vw_executive_kpis AS
SELECT
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_shipments,
    ROUND(100.0 * SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END) / COUNT(*), 2) AS delivered_pct,
    SUM(CASE WHEN current_status = 'In Transit' THEN 1 ELSE 0 END) AS in_transit_shipments,
    SUM(CASE WHEN current_status = 'Delayed' THEN 1 ELSE 0 END) AS delayed_shipments,
    SUM(CASE WHEN current_status = 'Failed Delivery' THEN 1 ELSE 0 END) AS failed_deliveries,
    ROUND(100.0 * SUM(CASE WHEN current_status = 'Returned' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_breach_pct,
    ROUND(100.0 * SUM(CASE WHEN otif_flag = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END), 0), 2) AS otif_pct,
    ROUND(AVG(CASE WHEN actual_delivery_date IS NOT NULL THEN julianday(actual_delivery_date) - julianday(pickup_date) END), 2) AS avg_delivery_days,
    ROUND(AVG(delay_hours), 2) AS avg_delay_hours,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk,
    ROUND(100.0 * SUM(CASE WHEN exception_flag = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS exception_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN current_status = 'Delivered' AND delivery_attempts = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END), 0), 2) AS first_attempt_delivery_pct,
    SUM(CASE WHEN current_status IN ('Delayed', 'Failed Delivery', 'Returned') OR eta_variance_hours > 24 OR revenue_at_risk > 500 THEN 1 ELSE 0 END) AS high_risk_shipments
FROM shipments;

CREATE VIEW vw_monthly_trends AS
SELECT
    strftime('%Y-%m', booking_date) AS booking_month,
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_shipments,
    SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) AS sla_breaches,
    ROUND(100.0 * SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_breach_pct,
    SUM(CASE WHEN exception_flag = 1 THEN 1 ELSE 0 END) AS exceptions,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk
FROM shipments
GROUP BY strftime('%Y-%m', booking_date);

CREATE VIEW vw_branch_performance AS
SELECT
    branch_id,
    destination_city,
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_shipments,
    SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) AS sla_breaches,
    ROUND(100.0 * SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_breach_pct,
    ROUND(AVG(delay_hours), 2) AS avg_delay_hours,
    ROUND(100.0 * SUM(CASE WHEN exception_flag = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS exception_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN current_status = 'Delivered' AND delivery_attempts = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END), 0), 2) AS first_attempt_delivery_pct,
    ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk
FROM shipments
GROUP BY branch_id, destination_city;

CREATE VIEW vw_route_performance AS
SELECT
    route_id,
    origin_city,
    destination_city,
    shipment_mode,
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN current_status = 'Delayed' THEN 1 ELSE 0 END) AS delayed_shipments,
    ROUND(100.0 * SUM(CASE WHEN current_status = 'Delayed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS delay_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_breach_pct,
    ROUND(AVG(delay_hours), 2) AS avg_delay_hours,
    ROUND(AVG(eta_variance_hours), 2) AS avg_eta_variance_hours,
    ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk
FROM shipments
GROUP BY route_id, origin_city, destination_city, shipment_mode;

CREATE VIEW vw_customer_risk AS
SELECT
    customer_id,
    customer_segment,
    COUNT(*) AS total_shipments,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk,
    SUM(CASE WHEN exception_flag = 1 THEN 1 ELSE 0 END) AS exception_count,
    ROUND(100.0 * SUM(CASE WHEN exception_flag = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS exception_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN otif_flag = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END), 0), 2) AS otif_pct
FROM shipments
GROUP BY customer_id, customer_segment;

CREATE VIEW vw_hub_visibility AS
SELECT
    current_hub,
    last_scan_location,
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN current_status = 'In Transit' THEN 1 ELSE 0 END) AS in_transit_shipments,
    SUM(CASE WHEN current_status = 'Delayed' THEN 1 ELSE 0 END) AS delayed_shipments,
    SUM(CASE WHEN exception_flag = 1 THEN 1 ELSE 0 END) AS exceptions,
    ROUND(AVG(delay_hours), 2) AS avg_delay_hours,
    ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk
FROM shipments
GROUP BY current_hub, last_scan_location;

CREATE VIEW vw_high_risk_shipments AS
SELECT
    shipment_id,
    waybill_number,
    customer_id,
    customer_segment,
    current_status,
    origin_city,
    destination_city,
    current_hub,
    branch_id,
    route_id,
    promised_delivery_date,
    predicted_eta,
    eta_variance_hours,
    delay_hours,
    delay_reason,
    revenue,
    revenue_at_risk,
    last_scan_time,
    CAST((julianday('now') - julianday(last_scan_time)) * 24 AS INTEGER) AS last_scan_age_hours,
    CASE
        WHEN current_status IN ('Failed Delivery', 'Returned', 'Cancelled') THEN 'Critical'
        WHEN revenue_at_risk >= 500 OR eta_variance_hours >= 48 THEN 'High'
        WHEN eta_variance_hours >= 24 OR delay_hours >= 24 OR exception_flag = 1 THEN 'Medium'
        ELSE 'Monitor'
    END AS risk_level
FROM shipments
WHERE current_status IN ('Delayed', 'Failed Delivery', 'Returned', 'Cancelled')
   OR eta_variance_hours >= 24
   OR revenue_at_risk >= 250
   OR exception_flag = 1;

CREATE VIEW vw_last_scan_aging AS
SELECT
    shipment_id,
    waybill_number,
    current_status,
    current_hub,
    route_id,
    customer_id,
    last_scan_time,
    CAST((julianday('now') - julianday(last_scan_time)) * 24 AS INTEGER) AS last_scan_age_hours,
    CASE
        WHEN (julianday('now') - julianday(last_scan_time)) * 24 >= 72 THEN '72+ hours'
        WHEN (julianday('now') - julianday(last_scan_time)) * 24 >= 48 THEN '48-72 hours'
        WHEN (julianday('now') - julianday(last_scan_time)) * 24 >= 24 THEN '24-48 hours'
        ELSE '<24 hours'
    END AS aging_bucket
FROM shipments
WHERE current_status IN ('In Transit', 'Delayed', 'Failed Delivery', 'Returned');

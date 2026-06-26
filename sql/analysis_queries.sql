-- 1. Shipment status summary
SELECT
    current_status,
    COUNT(*) AS shipment_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS shipment_pct,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk
FROM shipments
GROUP BY current_status
ORDER BY shipment_count DESC;

-- 2. SLA breach by branch
SELECT
    branch_id,
    destination_city,
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) AS sla_breaches,
    ROUND(100.0 * SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_breach_pct
FROM shipments
GROUP BY branch_id, destination_city
ORDER BY sla_breach_pct DESC, total_shipments DESC;

-- 3. SLA breach by route
SELECT
    route_id,
    origin_city,
    destination_city,
    shipment_mode,
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) AS sla_breaches,
    ROUND(100.0 * SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_breach_pct
FROM shipments
GROUP BY route_id, origin_city, destination_city, shipment_mode
HAVING total_shipments >= 2
ORDER BY sla_breach_pct DESC, total_shipments DESC
LIMIT 25;

-- 4. Top delay reasons
SELECT
    delay_reason,
    COUNT(*) AS shipment_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_of_exceptions_pct,
    ROUND(AVG(delay_hours), 2) AS avg_delay_hours,
    ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk
FROM shipments
WHERE delay_reason <> 'None'
GROUP BY delay_reason
ORDER BY shipment_count DESC;

-- 5. Revenue at risk by customer
SELECT
    customer_id,
    customer_segment,
    COUNT(*) AS total_shipments,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk,
    ROUND(100.0 * SUM(revenue_at_risk) / NULLIF(SUM(revenue), 0), 2) AS risk_to_revenue_pct
FROM shipments
GROUP BY customer_id, customer_segment
ORDER BY revenue_at_risk DESC
LIMIT 25;

-- 6. Delayed shipments by hub
SELECT
    current_hub,
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN current_status = 'Delayed' THEN 1 ELSE 0 END) AS delayed_shipments,
    ROUND(100.0 * SUM(CASE WHEN current_status = 'Delayed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS delay_rate_pct,
    ROUND(AVG(delay_hours), 2) AS avg_delay_hours
FROM shipments
GROUP BY current_hub
ORDER BY delayed_shipments DESC;

-- 7. OTIF by service type
SELECT
    service_type,
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_shipments,
    SUM(CASE WHEN otif_flag = 1 THEN 1 ELSE 0 END) AS otif_shipments,
    ROUND(100.0 * SUM(CASE WHEN otif_flag = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END), 0), 2) AS otif_pct
FROM shipments
GROUP BY service_type
ORDER BY otif_pct DESC;

-- 8. First-attempt delivery by city
SELECT
    destination_city,
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_shipments,
    SUM(CASE WHEN current_status = 'Delivered' AND delivery_attempts = 1 THEN 1 ELSE 0 END) AS first_attempt_deliveries,
    ROUND(100.0 * SUM(CASE WHEN current_status = 'Delivered' AND delivery_attempts = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN current_status = 'Delivered' THEN 1 ELSE 0 END), 0), 2) AS first_attempt_delivery_pct
FROM shipments
GROUP BY destination_city
ORDER BY first_attempt_delivery_pct DESC;

-- 9. High-risk shipments based on ETA
SELECT
    shipment_id,
    waybill_number,
    customer_id,
    current_status,
    current_hub,
    route_id,
    promised_delivery_date,
    predicted_eta,
    eta_variance_hours,
    delay_hours,
    delay_reason,
    revenue_at_risk
FROM shipments
WHERE current_status IN ('Delayed', 'Failed Delivery', 'Returned', 'Cancelled')
   OR eta_variance_hours >= 24
   OR revenue_at_risk >= 250
ORDER BY revenue_at_risk DESC, eta_variance_hours DESC
LIMIT 100;

-- 10. Last scan aging report
SELECT
    current_status,
    current_hub,
    CASE
        WHEN (julianday('now') - julianday(last_scan_time)) * 24 >= 72 THEN '72+ hours'
        WHEN (julianday('now') - julianday(last_scan_time)) * 24 >= 48 THEN '48-72 hours'
        WHEN (julianday('now') - julianday(last_scan_time)) * 24 >= 24 THEN '24-48 hours'
        ELSE '<24 hours'
    END AS aging_bucket,
    COUNT(*) AS shipment_count,
    ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk
FROM shipments
WHERE current_status IN ('In Transit', 'Delayed', 'Failed Delivery', 'Returned')
GROUP BY current_status, current_hub, aging_bucket
ORDER BY current_status, shipment_count DESC;

-- 11. Monthly SLA breach trend
SELECT
    strftime('%Y-%m', booking_date) AS booking_month,
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) AS sla_breaches,
    ROUND(100.0 * SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_breach_pct
FROM shipments
GROUP BY strftime('%Y-%m', booking_date)
ORDER BY booking_month;

-- 12. Customer segments with repeated exceptions
SELECT
    customer_segment,
    customer_id,
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN exception_flag = 1 THEN 1 ELSE 0 END) AS exception_count,
    ROUND(100.0 * SUM(CASE WHEN exception_flag = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS exception_rate_pct,
    ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk
FROM shipments
GROUP BY customer_segment, customer_id
HAVING exception_count >= 5
ORDER BY exception_count DESC, revenue_at_risk DESC
LIMIT 25;

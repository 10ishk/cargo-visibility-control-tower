PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS shipments;
DROP TABLE IF EXISTS dim_city;
DROP TABLE IF EXISTS dim_hub;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_route;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE shipments (
    shipment_id TEXT PRIMARY KEY,
    waybill_number TEXT NOT NULL UNIQUE,
    booking_date TEXT NOT NULL,
    pickup_date TEXT NOT NULL,
    promised_delivery_date TEXT NOT NULL,
    actual_delivery_date TEXT,
    current_status TEXT NOT NULL,
    origin_city TEXT NOT NULL,
    destination_city TEXT NOT NULL,
    origin_hub TEXT NOT NULL,
    destination_hub TEXT NOT NULL,
    current_hub TEXT NOT NULL,
    branch_id TEXT NOT NULL,
    route_id TEXT NOT NULL,
    customer_id TEXT NOT NULL,
    customer_segment TEXT NOT NULL,
    service_type TEXT NOT NULL,
    shipment_mode TEXT NOT NULL,
    package_type TEXT NOT NULL,
    weight_kg REAL NOT NULL,
    volume_cbm REAL NOT NULL,
    delivery_attempts INTEGER NOT NULL,
    delay_reason TEXT NOT NULL,
    exception_flag INTEGER NOT NULL,
    sla_breached INTEGER NOT NULL,
    otif_flag INTEGER NOT NULL,
    revenue REAL NOT NULL,
    cost REAL NOT NULL,
    revenue_at_risk REAL NOT NULL,
    driver_id TEXT NOT NULL,
    vehicle_id TEXT NOT NULL,
    last_scan_time TEXT NOT NULL,
    last_scan_location TEXT NOT NULL,
    predicted_eta TEXT,
    eta_variance_hours REAL NOT NULL,
    delay_hours REAL NOT NULL
);

CREATE TABLE dim_city (
    city_name TEXT PRIMARY KEY,
    city_code TEXT NOT NULL UNIQUE,
    country TEXT NOT NULL,
    region TEXT NOT NULL,
    primary_hub TEXT NOT NULL,
    branch_id TEXT NOT NULL
);

CREATE TABLE dim_hub (
    hub_id TEXT PRIMARY KEY,
    hub_name TEXT NOT NULL UNIQUE,
    city_name TEXT NOT NULL,
    country TEXT NOT NULL,
    region TEXT NOT NULL,
    branch_id TEXT NOT NULL,
    hub_type TEXT NOT NULL
);

CREATE TABLE dim_customer (
    customer_id TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    customer_segment TEXT NOT NULL,
    total_shipments INTEGER NOT NULL,
    total_revenue REAL NOT NULL,
    revenue_at_risk REAL NOT NULL,
    exception_count INTEGER NOT NULL
);

CREATE TABLE dim_route (
    route_id TEXT PRIMARY KEY,
    origin_city TEXT NOT NULL,
    destination_city TEXT NOT NULL,
    shipment_mode TEXT NOT NULL,
    origin_hub TEXT NOT NULL,
    destination_hub TEXT NOT NULL,
    total_shipments INTEGER NOT NULL,
    avg_delivery_days REAL,
    sla_breach_pct REAL NOT NULL
);

CREATE TABLE dim_date (
    date_key TEXT PRIMARY KEY,
    full_date TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month INTEGER NOT NULL,
    month_name TEXT NOT NULL,
    week_of_year INTEGER NOT NULL,
    day_of_month INTEGER NOT NULL,
    day_name TEXT NOT NULL
);

CREATE INDEX idx_shipments_booking_date ON shipments (booking_date);
CREATE INDEX idx_shipments_status ON shipments (current_status);
CREATE INDEX idx_shipments_branch ON shipments (branch_id);
CREATE INDEX idx_shipments_route ON shipments (route_id);
CREATE INDEX idx_shipments_customer ON shipments (customer_id);
CREATE INDEX idx_shipments_current_hub ON shipments (current_hub);
CREATE INDEX idx_shipments_sla ON shipments (sla_breached);
CREATE INDEX idx_shipments_otif ON shipments (otif_flag);
CREATE INDEX idx_shipments_exception ON shipments (exception_flag);
CREATE INDEX idx_shipments_delay_reason ON shipments (delay_reason);

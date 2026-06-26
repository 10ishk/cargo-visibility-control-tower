"""Shared configuration for the cargo visibility control tower project."""

from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_SHIPMENTS_PATH = PROJECT_ROOT / "data" / "raw" / "shipments_raw.csv"
CLEAN_SHIPMENTS_PATH = PROJECT_ROOT / "data" / "processed" / "shipments_clean.csv"
SAMPLE_SHIPMENTS_PATH = PROJECT_ROOT / "data" / "sample" / "shipments_sample.csv"
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "logistics_control_tower.db"
KPI_JSON_PATH = PROJECT_ROOT / "outputs" / "reports" / "kpi_summary.json"
KPI_CSV_PATH = PROJECT_ROOT / "outputs" / "reports" / "kpi_summary.csv"


CURRENT_STATUSES = [
    "Delivered",
    "In Transit",
    "Delayed",
    "Failed Delivery",
    "Returned",
    "Cancelled",
]

STATUS_WEIGHTS = {
    "Delivered": 0.72,
    "In Transit": 0.12,
    "Delayed": 0.08,
    "Failed Delivery": 0.04,
    "Returned": 0.03,
    "Cancelled": 0.01,
}

SERVICE_WINDOWS = {
    "Same Day": (0, 1),
    "Express": (1, 3),
    "Standard": (3, 6),
    "Economy": (5, 10),
    "Heavy Cargo": (7, 18),
}

SERVICE_WEIGHTS = {
    "Same Day": 0.08,
    "Express": 0.22,
    "Standard": 0.38,
    "Economy": 0.23,
    "Heavy Cargo": 0.09,
}

CUSTOMER_SEGMENTS = ["Retail", "SME", "Enterprise", "E-commerce", "Government"]
CUSTOMER_SEGMENT_WEIGHTS = [0.22, 0.25, 0.24, 0.23, 0.06]

SHIPMENT_MODES = ["Road", "Air", "Sea", "Rail"]
SHIPMENT_MODE_WEIGHTS = [0.56, 0.18, 0.16, 0.10]

PACKAGE_TYPES = ["Document", "Parcel", "Pallet", "Fragile", "Heavy"]
PACKAGE_TYPE_WEIGHTS = [0.13, 0.47, 0.19, 0.12, 0.09]

DELAY_REASONS = [
    "Hub Congestion",
    "Address Issue",
    "Vehicle Breakdown",
    "Weather",
    "Customer Unavailable",
    "Documentation Issue",
    "Customs Delay",
    "Capacity Constraint",
    "Other",
]

REQUIRED_SHIPMENT_COLUMNS = [
    "shipment_id",
    "waybill_number",
    "booking_date",
    "pickup_date",
    "promised_delivery_date",
    "actual_delivery_date",
    "current_status",
    "origin_city",
    "destination_city",
    "origin_hub",
    "destination_hub",
    "current_hub",
    "branch_id",
    "route_id",
    "customer_id",
    "customer_segment",
    "service_type",
    "shipment_mode",
    "package_type",
    "weight_kg",
    "volume_cbm",
    "delivery_attempts",
    "delay_reason",
    "exception_flag",
    "sla_breached",
    "otif_flag",
    "revenue",
    "cost",
    "revenue_at_risk",
    "driver_id",
    "vehicle_id",
    "last_scan_time",
    "last_scan_location",
    "predicted_eta",
    "eta_variance_hours",
    "delay_hours",
]


CITY_METADATA = [
    {
        "city": "Dubai",
        "code": "DXB",
        "country": "United Arab Emirates",
        "region": "Middle East",
        "hub": "DXB Gateway Hub",
        "branch_id": "BR-DXB-01",
    },
    {
        "city": "Jebel Ali",
        "code": "JEA",
        "country": "United Arab Emirates",
        "region": "Middle East",
        "hub": "Jebel Ali Port Hub",
        "branch_id": "BR-JEA-01",
    },
    {
        "city": "Abu Dhabi",
        "code": "AUH",
        "country": "United Arab Emirates",
        "region": "Middle East",
        "hub": "AUH Distribution Hub",
        "branch_id": "BR-AUH-01",
    },
    {
        "city": "Sharjah",
        "code": "SHJ",
        "country": "United Arab Emirates",
        "region": "Middle East",
        "hub": "SHJ Crossdock Hub",
        "branch_id": "BR-SHJ-01",
    },
    {
        "city": "Riyadh",
        "code": "RUH",
        "country": "Saudi Arabia",
        "region": "Middle East",
        "hub": "RUH Inland Hub",
        "branch_id": "BR-RUH-01",
    },
    {
        "city": "Jeddah",
        "code": "JED",
        "country": "Saudi Arabia",
        "region": "Middle East",
        "hub": "JED Sea-Air Hub",
        "branch_id": "BR-JED-01",
    },
    {
        "city": "Doha",
        "code": "DOH",
        "country": "Qatar",
        "region": "Middle East",
        "hub": "DOH Cargo Hub",
        "branch_id": "BR-DOH-01",
    },
    {
        "city": "Muscat",
        "code": "MCT",
        "country": "Oman",
        "region": "Middle East",
        "hub": "MCT Gateway Hub",
        "branch_id": "BR-MCT-01",
    },
    {
        "city": "Kuwait City",
        "code": "KWI",
        "country": "Kuwait",
        "region": "Middle East",
        "hub": "KWI Logistics Hub",
        "branch_id": "BR-KWI-01",
    },
    {
        "city": "Mumbai",
        "code": "BOM",
        "country": "India",
        "region": "South Asia",
        "hub": "BOM West India Hub",
        "branch_id": "BR-BOM-01",
    },
    {
        "city": "Delhi",
        "code": "DEL",
        "country": "India",
        "region": "South Asia",
        "hub": "DEL North India Hub",
        "branch_id": "BR-DEL-01",
    },
    {
        "city": "Bengaluru",
        "code": "BLR",
        "country": "India",
        "region": "South Asia",
        "hub": "BLR Tech Corridor Hub",
        "branch_id": "BR-BLR-01",
    },
    {
        "city": "Chennai",
        "code": "MAA",
        "country": "India",
        "region": "South Asia",
        "hub": "MAA Port Hub",
        "branch_id": "BR-MAA-01",
    },
    {
        "city": "Hyderabad",
        "code": "HYD",
        "country": "India",
        "region": "South Asia",
        "hub": "HYD Pharma Hub",
        "branch_id": "BR-HYD-01",
    },
    {
        "city": "Kolkata",
        "code": "CCU",
        "country": "India",
        "region": "South Asia",
        "hub": "CCU East India Hub",
        "branch_id": "BR-CCU-01",
    },
    {
        "city": "Pune",
        "code": "PNQ",
        "country": "India",
        "region": "South Asia",
        "hub": "PNQ Auto Hub",
        "branch_id": "BR-PNQ-01",
    },
    {
        "city": "Ahmedabad",
        "code": "AMD",
        "country": "India",
        "region": "South Asia",
        "hub": "AMD Industrial Hub",
        "branch_id": "BR-AMD-01",
    },
    {
        "city": "Kochi",
        "code": "COK",
        "country": "India",
        "region": "South Asia",
        "hub": "COK Coastal Hub",
        "branch_id": "BR-COK-01",
    },
    {
        "city": "Singapore",
        "code": "SIN",
        "country": "Singapore",
        "region": "Southeast Asia",
        "hub": "SIN Regional Hub",
        "branch_id": "BR-SIN-01",
    },
    {
        "city": "Rotterdam",
        "code": "RTM",
        "country": "Netherlands",
        "region": "Europe",
        "hub": "RTM Europe Gateway Hub",
        "branch_id": "BR-RTM-01",
    },
]


CITY_LOOKUP = {item["city"]: item for item in CITY_METADATA}
CITY_CODES = {item["city"]: item["code"] for item in CITY_METADATA}
CITY_HUBS = {item["city"]: item["hub"] for item in CITY_METADATA}
CITY_BRANCHES = {item["city"]: item["branch_id"] for item in CITY_METADATA}


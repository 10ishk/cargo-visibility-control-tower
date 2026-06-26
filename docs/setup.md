# Setup

## Prerequisites

- Python 3.10 or newer
- Power BI Desktop for the Power BI build

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Generate Development Data

```bash
python src/generate_synthetic_data.py --rows 2000
```

This creates:

- `data/raw/shipments_raw.csv`
- `data/processed/shipments_clean.csv`
- `data/sample/shipments_sample.csv`

## Generate Larger Data Later

When larger-volume testing is needed, run:

```bash
python src/generate_synthetic_data.py --rows 100000
```

## Build Database

```bash
python src/create_database.py
```

This creates:

- `data/processed/logistics_control_tower.db`

## Export KPIs

```bash
python src/kpi_calculations.py
```

This creates:

- `outputs/reports/kpi_summary.json`
- `outputs/reports/kpi_summary.csv`

## Run Dashboard

```bash
streamlit run app/streamlit_app.py
```

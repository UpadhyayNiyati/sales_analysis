# Superstore Sales Dashboard

An end-to-end data analytics project on the Sample Superstore dataset.  
Cleans raw data → loads a SQLite database → runs analysis → generates charts → serves an interactive Dash dashboard.

---

## Project Structure

```
new_practice/
├── config.py                  # Central config & logging (reads .env)
├── run_pipeline.py            # One-command pipeline runner
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example               # Copy to .env and edit
├── .gitignore
│
├── data/
│   ├── raw/                   # Place raw CSV here (not committed)
│   │   └── Sample - Superstore.csv
│   ├── processed/             # Cleaned CSV output (not committed)
│   ├── visuals/               # Generated PNG charts (not committed)
│   ├── dashboard/             # Power BI file
│   ├── notebooks/             # Jupyter notebooks
│   ├── sql/                   # SQL query files
│   └── scripts/
│       ├── data_cleaning.py
│       ├── data_connection.py
│       ├── analysis.py
│       ├── generate_visuals.py
│       └── dashboard.py
│
├── tests/
│   ├── test_config.py
│   ├── test_cleaning.py
│   └── test_database.py
│
└── logs/                      # Auto-created, not committed
```

---

## Quick Start

### 1 — Prerequisites

- Python 3.11+
- The raw data file placed at `data/raw/Sample - Superstore.csv`

### 2 — Install dependencies

```bash
pip install -r requirements.txt
```

### 3 — Configure (optional)

```bash
cp .env.example .env
# edit .env if you want to change host, port, log level, etc.
```

### 4 — Run the full pipeline

```bash
python run_pipeline.py
```

This runs all 4 steps in order:

| Step | Script | What it does |
|------|--------|-------------|
| 1 | `data_cleaning.py` | Cleans raw CSV, engineers features |
| 2 | `data_connection.py` | Loads cleaned data into SQLite |
| 3 | `analysis.py` | Logs 10 analytical sections |
| 4 | `generate_visuals.py` | Saves 10 PNG charts to `data/visuals/` |

**Flags:**

```bash
python run_pipeline.py --skip-analysis   # skip step 3
python run_pipeline.py --skip-vis        # skip step 4
```

### 5 — Start the dashboard

```bash
python data/scripts/dashboard.py
```

Open **http://127.0.0.1:8050** in your browser.

---

## Running Individual Scripts

```bash
python data/scripts/data_cleaning.py
python data/scripts/data_connection.py
python data/scripts/analysis.py
python data/scripts/generate_visuals.py
```

---

## Running Tests

```bash
pip install pytest
python -m pytest tests/ -v
```

---

## Production Deployment

### With Gunicorn (recommended)

```bash
gunicorn "data.scripts.dashboard:server" \
  --bind 0.0.0.0:8050 \
  --workers 2 \
  --timeout 120
```

### With Docker

```bash
# Build and start
docker-compose up --build

# Run in background
docker-compose up -d

# Stop
docker-compose down
```

The dashboard will be available at **http://localhost:8050**.

---

## Configuration Reference

All settings can be set in `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `DASH_HOST` | `127.0.0.1` | Dashboard bind address |
| `DASH_PORT` | `8050` | Dashboard port |
| `DASH_DEBUG` | `false` | Enable Dash debug mode |
| `LOG_LEVEL` | `INFO` | Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `LOG_FILE` | `logs/pipeline.log` | Log file path |
| `DB_PATH` | `superstore.db` | SQLite database path |
| `RAW_DATA_PATH` | `data/raw/Sample - Superstore.csv` | Raw CSV path |
| `PROCESSED_DATA_PATH` | `data/processed/Cleaned_Superstore.csv` | Cleaned CSV path |
| `VISUALS_DIR` | `data/visuals/` | Chart output directory |

---

## Dashboard Features

- **4 live KPI cards** — Revenue, Profit, Margin, Customers
- **3 filters** — Year, Region, Category (all charts update instantly)
- **8 interactive charts:**
  - Sales & Profit by Category
  - Monthly Revenue Trend
  - Regional Performance
  - Customer Segment Share (donut)
  - Discount Impact on Profit
  - Top 10 Products by Profit
  - Yearly Sales Growth
  - Profit Margin by Sub-Category

---

## Dataset

[Sample Superstore](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) — fictional US retail orders, 2014–2017, ~10k rows.

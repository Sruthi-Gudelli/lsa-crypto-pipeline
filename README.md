# Crypto Market Data Pipeline

![ETL](https://github.com/Sruthi-Gudelli/lsa-crypto-pipeline/actions/workflows/etl.yml/badge.svg)

## Project Overview

This project is an automated ETL (Extract, Transform, Load) pipeline that collects cryptocurrency market data using the CoinGecko API.

The pipeline extracts cryptocurrency market data from the API, transforms and cleans the data using Python and Pandas, validates the data, and loads the processed records into an SQLite database.

GitHub Actions automates the pipeline execution on a scheduled basis, reducing the need for manual execution.

## Architecture

```text
┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ CoinGecko API│ -> │  extract.py  │ -> │ transform.py │ -> │   load.py    │ -> │ Streamlit    │
│  (free, JSON)│    │ raw JSON     │    │ pandas clean │    │ SQLite DB    │    │ dashboard    │
└──────────────┘    │ data/raw/    │    │ + validate   │    │ data/*.db    │    │ (public URL) │
                    └──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
                             ▲                                                          ▲
                             └──────── GitHub Actions runs pipeline.py on a schedule ───┘
```

### ETL Process

1. **Extract:** Retrieves cryptocurrency market data from the CoinGecko API and saves the raw JSON files.
2. **Transform:** Reads the raw JSON data, cleans the data using Pandas, and handles missing or invalid values.
3. **Validate:** Checks the transformed data to ensure it meets the required data quality rules.
4. **Load:** Loads the validated data into an SQLite database using an idempotent, append-only approach.

## Technologies Used

- Python
- CoinGecko API
- Pandas
- SQLite
- Git and GitHub
- GitHub Actions
- YAML

## Project Structure

```text
lsa-crypto-pipeline/
│
├── .github/
│   └── workflows/
│       └── etl.yml
│
├── data/
│   ├── raw/
│   └── crypto.db
│
├── src/
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── pipeline.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/Sruthi-Gudelli/lsa-crypto-pipeline.git
```

Navigate to the project directory:

```bash
cd lsa-crypto-pipeline
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Mac/Linux:**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root directory and add your CoinGecko API key:

```text
COINGECKO_API_KEY=your_api_key
```

Keep your API key private. Never commit your `.env` file to GitHub.

### 5. Run the ETL pipeline

Run the complete pipeline:

```bash
python src/pipeline.py
```

This executes the following stages:

**Extract → Transform → Validate → Load**

### 6. Run the pipeline with additional options

Process a new API snapshot and reprocess all available raw JSON files:

```bash
python src/pipeline.py --backfill
```

Reprocess existing raw JSON files without making another API request:

```bash
python src/pipeline.py --skip-extract --backfill
```

## Database Schema

The processed cryptocurrency market data is stored in an SQLite database named `crypto.db`, inside the `data/` directory.

### Table: `crypto_prices`

| Column | Data Type | Description |
|---|---|---|
| coin_id | TEXT | Unique cryptocurrency identifier |
| symbol | TEXT | Cryptocurrency symbol |
| name | TEXT | Cryptocurrency name |
| price_usd | REAL | Current price in USD |
| market_cap_usd | REAL | Market capitalisation in USD |
| market_cap_rank | INTEGER | Market capitalisation ranking |
| volume_24h_usd | REAL | Trading volume over 24 hours in USD |
| high_24h_usd | REAL | Highest price over 24 hours |
| low_24h_usd | REAL | Lowest price over 24 hours |
| pct_change_24h | REAL | Percentage price change over 24 hours |
| circulating_supply | REAL | Circulating cryptocurrency supply |
| price_range_24h_pct | REAL | Percentage price range over 24 hours |
| volume_to_mcap | REAL | 24-hour volume-to-market-cap ratio |
| last_updated | TEXT | Last update timestamp from the API |
| extracted_at | TEXT | Timestamp when the data was extracted |

**Primary Key:** `(coin_id, extracted_at)`

The composite primary key allows the database to retain multiple snapshots for each cryptocurrency while preventing duplicate records for the same coin and extraction timestamp.

An index is also created on `extracted_at` to support timestamp-based queries.

## GitHub Actions Automation

The ETL pipeline is automated using GitHub Actions.

The workflow is defined in:

```text
.github/workflows/etl.yml
```

The workflow supports:

- **Scheduled execution:** Automatically runs the pipeline based on the configured cron schedule.
- **Manual execution:** Can be triggered manually using `workflow_dispatch` from the GitHub Actions tab.
- **Automated execution:** Checks out the repository, sets up Python, installs dependencies, and executes the ETL pipeline.

The CoinGecko API key is configured using GitHub Actions Secrets rather than hardcoding it in the workflow or Python source code.

## Data Storage

The project uses SQLite to store processed cryptocurrency market data.

The database follows an append-only approach, retaining historical snapshots and using `INSERT OR IGNORE` to avoid inserting records that conflict with existing constraints.



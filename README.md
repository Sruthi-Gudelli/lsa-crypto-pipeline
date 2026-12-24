# Crypto Market Data Pipeline

![ETL Status](https://github.com/Sruthi-Gudelli/lsa-crypto-pipeline/actions/workflows/etl.yml/badge.svg)

An automated cryptocurrency market data pipeline that extracts, transforms, validates and loads market data from the CoinGecko API into an SQLite database. The project also includes an interactive Streamlit dashboard for exploring cryptocurrency market trends and historical performance.

## 🚀 Live Dashboard

**Explore the dashboard:** [Crypto Market Data Dashboard](https://lsa-crypto-pipeline-sruthi-gudelli.streamlit.app)

The dashboard provides insights into cryptocurrency market capitalisation, trading activity, price movements and historical performance.

## 📊 Dashboard Preview

### Market Overview

![Dashboard Overview](screenshots/dashboard-overview.png)

### Market Analysis

![Dashboard Analysis](screenshots/dashboard-analysis.png)

## 📌 Project Overview

### Problem Statement

Cryptocurrency markets generate large amounts of frequently changing data. Manually collecting and analysing this information can be time-consuming and makes it difficult to track historical market movements consistently.

This project addresses that problem by automating the collection and processing of cryptocurrency market data. It maintains historical snapshots in a structured SQLite database and provides an interactive dashboard to explore market trends and performance.

### Project Objectives

- Automate cryptocurrency market data extraction using the CoinGecko API.
- Clean, transform and validate raw data using Python and Pandas.
- Store processed data and historical snapshots in an SQLite database.
- Automate ETL execution using GitHub Actions.
- Analyse cryptocurrency market trends and generate meaningful insights.
- Visualise market data through an interactive Streamlit dashboard.

## 🏗️ Architecture

┌────────────────┐    ┌────────────────┐    ┌────────────────┐
│  CoinGecko API │ -> │  extract.py    │ -> │ transform.py   │
│   (JSON Data)  │    │  Raw JSON      │    │ Pandas Clean   │
└────────────────┘    │  data/raw/     │    │ + Validate     │
                      └────────────────┘    └───────┬────────┘
                                                    │
                                                    ▼
┌────────────────┐    ┌────────────────┐    ┌────────────────┐
│   Streamlit    │ <- │   SQLite DB    │ <- │    load.py     │
│   Dashboard    │    │   crypto.db    │    │  Load Data     │
└────────────────┘    └────────────────┘    └────────────────┘

       GitHub Actions – Scheduled ETL Pipeline Automation
       
GitHub Actions automatically executes the ETL pipeline on a schedule. The updated SQLite database is committed to the GitHub repository, allowing the deployed dashboard to access updated data when it retrieves the latest repository version.

## ⚙️ ETL Process

The pipeline consists of four main stages:

1. **Extract:** Retrieves cryptocurrency market data from the CoinGecko API and saves raw JSON snapshots.
2. **Transform:** Reads raw JSON files and cleans and transforms the data using Python and Pandas.
3. **Validate:** Applies data quality checks to identify missing or invalid values and ensure data consistency.
4. **Load:** Loads validated records into SQLite using an idempotent, append-only approach.

**Extract → Transform → Validate → Load**

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| CoinGecko API | Cryptocurrency market data source |
| Pandas | Data cleaning, transformation and analysis |
| SQLite | Storage of processed and historical market data |
| SQL | Data querying and analysis |
| Streamlit | Interactive data dashboard |
| Git | Version control |
| GitHub | Source code hosting and repository management |
| GitHub Actions | ETL workflow automation |
| YAML | Workflow configuration |

## 📁 Project Structure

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
├── screenshots/
│   ├── dashboard-overview.png
│   └── dashboard-analysis.png
│
├── reports/
│   └── insights.md
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## 💻 Setup and Installation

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

For automated GitHub Actions execution, configure the API key in your repository's GitHub Actions Secrets.

### 5. Run the ETL pipeline

Execute the complete pipeline:

```bash
python src/pipeline.py
```

This executes the following stages:

**Extract → Transform → Validate → Load**

### 6. Run the Streamlit dashboard

Execute the following command, replacing the example path with your actual Streamlit application filename:

```bash
streamlit run path/to/your_dashboard.py
```

The dashboard will open in your local browser.

## 🗄️ Database Schema

Processed cryptocurrency market data is stored in an SQLite database named `crypto.db`, inside the `data/` directory.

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

The composite primary key allows the database to retain multiple historical snapshots for each cryptocurrency while preventing duplicate records for the same coin and extraction timestamp.

An index is also created on `extracted_at` to support timestamp-based queries.

## 📈 Key Insights

The following findings are based on the latest available historical dataset of **59 cryptocurrency market snapshots** at the time of this analysis.

### 1. Overall Cryptocurrency Market Capitalisation Trend

**Question:** Did total cryptocurrency market capitalisation increase or decrease across the observation window?

**Method:**
- Used SQL `GROUP BY extracted_at` to calculate total market capitalisation for each snapshot.
- Compared the first and last snapshots to identify the overall direction.

**Finding:**

Total market capitalisation fluctuated throughout the observation window, with periods of both increases and decreases. However, the overall movement was **upward**.

**So what?**

This highlights changes in the overall market value of the cryptocurrencies in the dataset. The fluctuations demonstrate how cryptocurrency market capitalisation can change over relatively short periods.

### 2. Trading Activity Relative to Market Capitalisation

**Question:** Which cryptocurrencies recorded the highest trading volume relative to their market capitalisation?

**Method:**
- Used the `volume_to_mcap` metric to measure trading volume relative to market capitalisation.
- Grouped observations by cryptocurrency.
- Calculated the average ratio across all observations.
- Ranked cryptocurrencies in descending order.

**Finding:**

**Starknet** recorded the highest average volume-to-market-cap ratio of **0.47**, followed by **Ethena** at **0.29**.

**So what?**

A higher ratio indicates greater trading activity relative to a cryptocurrency's market capitalisation. This could suggest stronger trading interest, increased speculation or higher market activity. However, a higher ratio does not necessarily indicate better liquidity or a safer investment.

### 3. Cryptocurrency Price Volatility

**Question:** Which cryptocurrencies recorded the highest average 24-hour price ranges?

**Method:**
- Used the `price_range_24h_pct` metric to examine the difference between 24-hour high and low prices relative to the low price.
- Grouped observations by cryptocurrency.
- Calculated the average 24-hour price range for each coin.
- Sorted the results to identify cryptocurrencies with the highest average price ranges.

**Finding:**

**Bitway** recorded the highest average 24-hour price range of **34.16%**, indicating larger intraday price movements compared with the other cryptocurrencies analysed.

**So what?**

Larger price ranges indicate greater intraday price fluctuations. This helps identify cryptocurrencies that experience more pronounced price movements. However, price range is a proxy for volatility rather than a complete statistical measure of it.

### 4. Price Performance Across the Observation Window

**Question:** Which cryptocurrencies experienced the largest price increases and decreases across the observation window?

**Method:**
- Identified the first and last recorded prices for each cryptocurrency.
- Calculated the percentage change between the first and last observations.
- Ranked cryptocurrencies based on their percentage price changes.

**Finding:**

**Venice Token** recorded the highest price increase of **45.03%**, while **Bitway** experienced the largest decrease of **44.67%** during the observation window.

**So what?**

This comparison highlights differences in cryptocurrency price performance over the observation period. It helps identify the largest price movements within the dataset, although past movements do not predict future performance.

### Overall Conclusion

The analysis demonstrates how SQL and Python can transform raw cryptocurrency market data into meaningful insights. By examining market capitalisation, trading activity, price ranges and historical price performance, the project provides a structured approach to exploring cryptocurrency market behaviour through data analysis and visualisation.

*Note: These findings represent the historical observation window analysed and may change as new snapshots are collected.*

## 🔄 GitHub Actions Automation

The ETL pipeline is automated using GitHub Actions.

The workflow is defined in:

```text
.github/workflows/etl.yml
```

The workflow supports:

- **Scheduled execution:** Automatically runs the pipeline based on the configured cron schedule.
- **Manual execution:** Can be triggered manually using `workflow_dispatch` from the GitHub Actions tab.
- **Automated execution:** Checks out the repository, sets up Python, installs dependencies and executes the ETL pipeline.
- **Database updates:** Commits the updated SQLite database to the repository when there are changes.

The CoinGecko API key is configured using GitHub Actions Secrets rather than hardcoding it in the workflow or Python source code.

## 💾 Data Storage

The project uses SQLite to store processed cryptocurrency market data.

The database follows an append-only approach, retaining historical snapshots and using `INSERT OR IGNORE` to avoid inserting duplicate records that conflict with existing constraints.

This allows historical market data to be analysed across multiple extraction timestamps.

## 🚧 Limitations and Future Improvements

Although the project provides an automated ETL workflow and an interactive dashboard, there are several opportunities for further development:

- **DuckDB:** Introduce DuckDB for more advanced analytical queries over larger datasets.
- **dbt:** Use dbt to organise, document and test data transformations.
- **Workflow orchestration:** Explore Apache Airflow or Prefect for more advanced pipeline scheduling, monitoring and dependency management.
- **Cloud data warehouse:** Integrate a cloud data warehouse such as Google BigQuery or Snowflake for scalable analytical storage.
- **Data quality monitoring:** Expand validation checks and introduce automated data quality reporting.
- **Alerting:** Add notifications when extraction fails, data quality checks fail or the pipeline becomes outdated.

## 🙏 Acknowledgements

Inspired by [clamytoe/de_capstone](https://github.com/clamytoe/de_capstone).

Cryptocurrency market data provided by the [CoinGecko API](https://www.coingecko.com/en/api).



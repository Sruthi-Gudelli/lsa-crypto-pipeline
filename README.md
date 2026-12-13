# Crpto Market Data Pipeline
### This project is an automated ETL (Extract, Transform, Load) data pipeline that collects cryptocurrency market data using the CoinGecko API. The pipeline is designed to extract data from the API, clean and validate the data, and load the processed information into an SQLite database for storage and further analysis. Python is used to automate the workflow.

---

## How to run
1. Clone or download this repository.
2. Install the required Python dependencies:
    pip install -r requirements.txt
3. Create a .env file in the project directory and add your CoinGecko API key:
    COINGECKO_API_KEY=your_api_key
4. Run the pipeline using Python:
    python main.py

_Note: Keep your .env file private and never commit it to GitHub._
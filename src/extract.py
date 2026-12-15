#importing neccesary libraries
from __future__ import annotations
import requests
import json
import os
import time 
import logging
import argparse
from datetime import datetime, timezone
from pathlib import Path

# Loading environment variable(API key)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Creating required paths
BASE_URL = "https://api.coingecko.com/api/v3"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Defining logging
logging.basicConfig(
    level=logging.INFO, 
    format=" %(asctime)s | %(levelname)s | %(message)s", 
    handlers=[
        logging.StreamHandler(), 
        logging.FileHandler(LOG_DIR/"extract.log", mode="a")
    ]
)
log = logging.getLogger("extract")

# Creating one reusable HTTP Session
def get_session() -> requests.Session:
    session = requests.Session()
    session.headers.update({'accept':'application/json'})
    api_key = os.getenv("COINGECKO_API_KEY")
    if api_key:
        session.headers["x-cg-demo-api-key"] = api_key
    return session 

# Checking if API is responding
def ping(session: requests.Session) -> None:
    response = session.get(f"{BASE_URL}/ping", timeout=15)
    response.raise_for_status()
    log.info("CoinGecko API is reachable")

# Fetching one page of market data
def fetch_markets(
        session: requests.Session, 
        vs_currency: str = 'usd',
        per_page: int = 100,
        page: int = 1,
        max_retries: int = 3
) -> list[dict]:
    params = {
        "vs_currency":vs_currency, 
        "order":"market_cap_desc", 
        "per_page":per_page, 
        "page":page,
        "price_change_percentage":"24h",
    }
    for attempt in range(1, max_retries+1):
        response = session.get(f"{BASE_URL}/coins/markets", params=params, timeout=30)
        if response.status_code == 429:
            wait = 30*attempt 
            log.warning("Rate limited (429). Waiting %ss (attempt %s/%s)", wait, attempt, max_retries)
            time.sleep(wait)
            continue
        response.raise_for_status()
        data = response.json()
        log.info("Fetched %s records", len(data))
        return data 
    raise RuntimeError(f"Gave up after {max_retries} attempts (rate limited)")

# Saving the response exactly as received
def save_raw(data: list[dict], raw_dir: Path = RAW_DIR) -> Path:
    raw_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    path = raw_dir/f"markets_{now.strftime('%Y%m%dT%H%M%SZ')}.json"
    payload = {
        "extracted_at" : now.strftime('%Y-%m-%dT%H:%M:%SZ'),
        "source" : f"{BASE_URL}/coins/markets",
        "record_count" : len(data),
        "data" : data
    }
    path.write_text(json.dumps(payload, indent=2), encoding='utf-8')
    log.info("Saved raw snapshot -> %s", path.relative_to(PROJECT_ROOT))
    return path 

# Running extraction
def run_extraction(vs_currency: str = 'usd', per_page: int = 100, page: int = 1) -> Path:
    session = get_session()
    ping(session)
    data = fetch_markets(session, vs_currency=vs_currency, per_page=per_page, page=page)
    if len(data) < per_page*0.9:
        log.warning("Only %s records returned (expected ~%s)", len(data), per_page)
    return save_raw(data)


if __name__ == "__main__":
    # Creating argument parser
    parser = argparse.ArgumentParser(description="Extract cryptocurrency market data")
    parser.add_argument(
        "--currency",
        default="usd",
        help="Currency for market prices"
    )
    parser.add_argument(
        "--per-page",
        type=int,
        default=100,
        help="Number of records per page"
    )
    parser.add_argument(
        "--page",
        type=int,
        default=1,
        help="Page number to fetch"
    )
    args = parser.parse_args()
    run_extraction(
        vs_currency=args.currency,
        per_page=args.per_page,
        page=args.page
    )
# StocksApp

A Python-based project for fetching, storing, and analyzing stock price data using Parquet files. Includes scripts to build year-to-date data, update with daily data, and find top movers in a given window.

---

## Project Structure

StocksApp/
├── app/ # (reserved for web app code if needed later)
├── data/ # Main data storage
│ ├── prices_2025.parquet # Latest full dataset
│ ├── sample_prices.parquet # Small test dataset
│ └── tmp/ # Temporary parquet batches during builds
├── scripts/ # Standalone scripts to fetch/update data
│ ├── build_prices_ytd.py # Build year-to-date dataset from API
│ ├── update_daily.py # Append the latest daily data
│ ├── movers_by_window.py # Find biggest stock movers in a date range
│ ├── make_sample_parquet.py # Generate a small sample dataset
│ ├── tickers.csv # List of tickers to track
│ └── init.py
├── stocks/ # Core library code
│ ├── analytics.py # Analytics and calculations
│ ├── parquet_adapter.py # Read/write parquet data
│ ├── storage.py # Common storage helpers
│ ├── supabase_adapter.py # Placeholder for future Supabase integration
│ └── init.py
├── .gitignore # Files to ignore in version control
├── README.md # Project documentation
├── requirements.txt # Python dependencies
└── init.py # Marks repo as a Python package



Create and activate a virtual environment:

python -m venv venv
source venv/bin/activate    # Mac/Linux
venv\Scripts\activate       # Windows

Install dependencies:

pip install -r requirements.txt

Usage
1. Build Year-to-Date Prices
Fetches historical prices for all tickers in tickers.csv and saves them to data/prices_2025.parquet.

python scripts/build_prices_ytd.py

outputs prices_2025 into the data folder

2. Update Daily Data
Appends the latest daily stock prices to the existing parquet file.

python scripts/update_daily.py

3. Movers by Window
Finds the top price movers between two dates. Example: March 1 → March 7, 2025.

python scripts/movers_by_window.py --start 2025-03-01 --end 2025-03-07

Output looks like:

Window: 2025-03-01 → 2025-03-07 | rows: 5
symbol  name   start_date  start_price  end_price  pct_change ...
AAPL    Apple  2025-03-01        187.2      192.3       2.73
MSFT    Microsoft ...

4. Make Sample Parquet
Generates a small test parquet file with just a few tickers (useful for testing without fetching everything).

Use sample tickers file with 3 tickers. update file name in script before running. output goes into data folder.

OR

python scripts/make_sample_parquet.py
Notes
By default, data is stored in data/prices_2025.parquet.

You can change the path by setting the environment variable STOCKS_PARQUET:

set STOCKS_PARQUET=data/sample_prices.parquet   # Windows
export STOCKS_PARQUET=data/sample_prices.parquet # Mac/Linux
.gitignore excludes local data, caches, and environments from version control.



What goes in the repo

stocks/

analytics.py — movers logic (date snap, % change, filters, ADDV use)

storage.py — tiny router that picks backend via env var

parquet_adapter.py — read/query/upsert to Parquet (local dev)

supabase_adapter.py — read/query/upsert to Supabase (prod-ready)

scripts/

movers_from_window.py — console CLI to print/export movers (your smoke test)

update_daily.py — daily ETL (fetch latest OHLCV, recompute trailing ADDV, upsert via storage)

(optional) make_sample_parquet.py — creates the tiny 3-ticker test file

data/

sample_prices.parquet — tiny test dataset (3 tickers from 2025-01-01)

(gitignored in prod; sample file is small enough to keep if you want)

Config

.env.example — STORAGE_BACKEND=parquet, STOCKS_PARQUET=./data/sample_prices.parquet, and Supabase vars commented

requirements.txt — pandas, pyarrow, python-dotenv, supabase (+ yfinance if your ETL fetches)

.gitignore — ignore data/*.parquet except sample_prices.parquet (or keep all data ignored)




StocksApp/
│
├─ data/
│  └─ sample_prices.parquet        # tiny 3-ticker test file (kept small so OK for GitHub)
│
├─ scripts/
│  ├─ make_sample_parquet.py       # builds the tiny parquet (subset or fresh fetch)
│  ├─ movers_from_window.py        # console CLI: prints/export movers for a date range
│  └─ update_daily.py              # daily ETL: fetch new day, recompute ADDV tail, upsert via storage
│
├─ stocks/                         # reusable library (imported by scripts/app)
│  ├─ analytics.py                 # movers logic (snap dates, % change, ADDV/$vol filters)
│  ├─ loader.py                    # trading calendar helpers (date snapping, caching)
│  ├─ storage.py                   # router: picks backend by env (parquet vs supabase)
│  ├─ parquet_adapter.py           # implements latest_date/query_prices/upsert_prices for parquet
│  └─ supabase_adapter.py          # same API, but reads/writes Supabase (used later)
│
├─ app/                            # (optional) UI that uses the same library
│  └─ app.py                       # Streamlit or your dashboard page
│
├─ .env.example                    # shows env vars to flip backends and set paths
├─ requirements.txt                # pandas, pyarrow, python-dotenv, (yfinance if ETL), supabase
├─ .gitignore                      # ignore large data (except sample file) and venv
└─ README.md                       # how to run locally + how to switch to Supabase


set path: $env:STOCKS_PARQUET="C:\path\to\StocksApp\data\prices_2025.parquet"

# optional: point to a custom path
# $env:STOCKS_PARQUET="C:\path\to\StocksApp\data\prices_2025.parquet"

py -3 scripts\build_prices_ytd.py

Output: data/prices_2025.parquet with columns
symbol, name, date, adj_close, close, volume, dollar_volume, addv_20d.

Appends the latest trading day(s) and refreshes trailing ADDV.

py -3 scripts\update_daily.py


If already current: prints “Already up to date.”

Find movers in a date window
# Replace filename if you kept your custom name
py -3 -m scripts.movers_by_window 2025-03-03 2025-03-07 --min-pct 5

Optional flags:

--min-price <float>

--min-addv <float>

--min-dollar-vol-end <float>

--use-raw (use Close instead of Adj Close)

--out movers.csv (export)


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
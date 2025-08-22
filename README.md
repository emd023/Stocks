# StocksApp

## Local quickstart (parquet)
1) python -m venv .venv && .\.venv\Scripts\activate
2) pip install -r requirements.txt
3) copy .env.example to .env (uses sample_prices.parquet)
4) python scripts\make_sample_parquet.py
5) python scripts\movers_from_window.py 2025-03-03 2025-03-07 --min-pct 5

## Switch to Supabase
- Set STORAGE_BACKEND=supabase and supply SUPABASE_* envs.
- App/CLI code doesn’t change; storage router switches backends.

## Daily updates
- Run scripts\update_daily.py via Task Scheduler / cron / Actions.

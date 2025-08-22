"""
Storage router: selects parquet or supabase adapters based on STORAGE_BACKEND env.
"""
import os
BACKEND = os.getenv("STORAGE_BACKEND", "parquet").lower()

if BACKEND == "supabase":
    from .supabase_adapter import latest_date, query_prices, upsert_prices
else:
    from .parquet_adapter import latest_date, query_prices, upsert_prices

# Usage:
# from stocks import storage
# df = storage.query_prices(start, end, ["symbol","name","date","adj_close","close","volume","dollar_volume","addv_20d"])
# storage.upsert_prices(df_new)
# dmax = storage.latest_date()

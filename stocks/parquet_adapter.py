"""
Parquet adapter: local development / testing.
"""
import os, pandas as pd
PARQUET_PATH = os.getenv("STOCKS_PARQUET", "data/prices_2025.parquet")

def latest_date():
    if not os.path.exists(PARQUET_PATH): return None
    df = pd.read_parquet(PARQUET_PATH, columns=["date"])
    return pd.to_datetime(df["date"]).max() if not df.empty else None

def query_prices(start, end, columns=None) -> pd.DataFrame:
    if not os.path.exists(PARQUET_PATH): return pd.DataFrame(columns=columns or [])
    df = pd.read_parquet(PARQUET_PATH)
    df["date"] = pd.to_datetime(df["date"])
    out = df[(df["date"]>=pd.to_datetime(start)) & (df["date"]<=pd.to_datetime(end))].copy()
    if columns: out = out[columns]
    return out.sort_values(["symbol","date"]).reset_index(drop=True)

def upsert_prices(rows: pd.DataFrame, key=("symbol","date")):
    rows = rows.copy(); rows["date"] = pd.to_datetime(rows["date"])
    if os.path.exists(PARQUET_PATH):
        base = pd.read_parquet(PARQUET_PATH); base["date"]=pd.to_datetime(base["date"])
        # drop overlaps by key
        base_key = base[list(key)].astype(str).agg("|".join, axis=1)
        rows_key = rows[list(key)].astype(str).agg("|".join, axis=1)
        base = base[~base_key.isin(set(rows_key))]
        merged = pd.concat([base, rows], ignore_index=True)
    else:
        os.makedirs(os.path.dirname(PARQUET_PATH) or ".", exist_ok=True)
        merged = rows
    merged = merged.sort_values(["symbol","date"]).reset_index(drop=True)
    tmp = PARQUET_PATH + ".tmp"; merged.to_parquet(tmp, index=False); os.replace(tmp, PARQUET_PATH)

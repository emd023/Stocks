"""
Builds a tiny test parquet with 3 tickers from your existing big parquet, adding dollar_volume/addv_20d if missing.
"""
import pandas as pd, os
SRC = "data/prices_2025.parquet"     # change if needed
DST = "data/sample_prices.parquet"
TICKERS = ["AAPL","MSFT","AMD"]

df = pd.read_parquet(SRC)
df = df[df["symbol"].isin(TICKERS)].sort_values(["symbol","date"]).reset_index(drop=True)
if "dollar_volume" not in df.columns: df["dollar_volume"] = df["close"]*df["volume"]
if "addv_20d" not in df.columns:
    df["addv_20d"] = df.groupby("symbol")["dollar_volume"].transform(lambda s: s.rolling(20, min_periods=1).mean())
os.makedirs(os.path.dirname(DST) or ".", exist_ok=True)
df.to_parquet(DST, index=False)
print(f"Saved {len(df):,} rows -> {DST}")

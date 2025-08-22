# scripts/update_daily.py
# Incrementally append latest OHLCV for all symbols in the parquet at
# StocksApp/data/prices_2025.parquet (root-level), recompute ADDV (20d) on the tail,
# and write atomically. Idempotent: safe to run multiple times.

import os
from pathlib import Path
from datetime import date, timedelta
import pandas as pd
import yfinance as yf

# ---------- Paths (root-level data dir) ----------
SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR   = SCRIPT_DIR.parent
DEFAULT_PARQUET = ROOT_DIR / "data" / "prices_2025.parquet"

# Allow env overrides, but default to root data/
PARQUET_PATH = Path(
    os.getenv("STOCKS_PARQUET")
    or os.getenv("PRICES_PARQUET")
    or str(DEFAULT_PARQUET)
)

ROLL_WINDOW = int(os.getenv("ADDV_ROLL_WINDOW", "20"))  # days
TAIL_DAYS   = int(os.getenv("ADDV_TAIL_DAYS", "40"))    # recompute tail cushion (>= roll + buffer)

pd.set_option("display.float_format", "{:,.2f}".format)

def latest_date(df: pd.DataFrame) -> pd.Timestamp | None:
    return pd.to_datetime(df["date"]).max() if not df.empty else None

def fetch_range(symbols, start_dt, end_dt) -> pd.DataFrame:
    if start_dt > end_dt:
        return pd.DataFrame(columns=["symbol","name","date","adj_close","close","volume"])
    tickers_str = " ".join(symbols)
    data = yf.download(
        tickers_str,
        start=start_dt,
        end=end_dt + timedelta(days=1),  # inclusive end
        auto_adjust=False,
        group_by="ticker",
        progress=False,
        threads=True,
    )
    frames = []
    for sym in symbols:
        try:
            sub = data[sym]
        except Exception:
            continue
        if sub is None or sub.empty:
            continue
        sub = sub.reset_index().rename(columns=str.lower)
        sub = sub.rename(columns={"adj close": "adj_close"})
        sub["symbol"] = sym
        # keep existing name from base parquet after merge; fallback here if needed
        sub["name"] = sym
        frames.append(sub[["symbol","name","date","adj_close","close","volume"]])

    if not frames:
        return pd.DataFrame(columns=["symbol","name","date","adj_close","close","volume"])

    out = pd.concat(frames, ignore_index=True)
    out["date"] = pd.to_datetime(out["date"])
    out = out.dropna(subset=["adj_close","close","volume"])
    return out

def recompute_tail(g: pd.DataFrame) -> pd.DataFrame:
    g = g.sort_values("date").copy()
    g["dollar_volume"] = g["close"] * g["volume"]
    if len(g) <= TAIL_DAYS + ROLL_WINDOW:
        g["addv_20d"] = g["dollar_volume"].rolling(ROLL_WINDOW, min_periods=1).mean()
        return g
    head = g.iloc[:-TAIL_DAYS].copy()
    tail = g.iloc[-TAIL_DAYS:].copy()
    seed = head[["dollar_volume"]].iloc[-(ROLL_WINDOW-1):] if len(head) else head[["dollar_volume"]]
    dv = pd.concat([seed, tail[["dollar_volume"]]]).copy()
    rv = dv["dollar_volume"].rolling(ROLL_WINDOW, min_periods=1).mean()
    tail["addv_20d"] = rv.iloc[len(seed):].values
    if "addv_20d" not in head.columns or head["addv_20d"].isna().any():
        head["addv_20d"] = head["dollar_volume"].rolling(ROLL_WINDOW, min_periods=1).mean()
    return pd.concat([head, tail], ignore_index=True)

def main():
    if not PARQUET_PATH.exists():
        raise SystemExit(f"[FATAL] Parquet not found: {PARQUET_PATH}")

    df = pd.read_parquet(PARQUET_PATH)
    if df.empty:
        raise SystemExit("[FATAL] Parquet is empty; run the builder first.")

    # Normalize / prepare
    df["date"] = pd.to_datetime(df["date"])
    df = df.drop_duplicates(subset=["symbol","date"]).sort_values(["symbol","date"]).reset_index(drop=True)

    dmax = latest_date(df)
    if dmax is None:
        raise SystemExit("[FATAL] No dates in parquet.")
    today = pd.to_datetime(date.today())

    start_dt = (dmax + pd.Timedelta(days=1)).date()
    end_dt   = today.date()

    if pd.to_datetime(start_dt) > pd.to_datetime(end_dt):
        print(f"[OK] Already up to date. Max date = {dmax.date()}  | File: {PARQUET_PATH}")
        return

    symbols = sorted(df["symbol"].unique())
    print(f"[INFO] Updating {len(symbols)} symbols: {start_dt} → {end_dt}\n[INFO] File: {PARQUET_PATH}")

    new_rows = fetch_range(symbols, start_dt, end_dt)
    if new_rows.empty:
        print("[OK] No new rows fetched (holiday or no updates).")
        return

    # Preserve existing 'name' values on merge; only fill if absent
    base = df.copy()
    base_key = base[["symbol","date"]].astype(str).agg("|".join, axis=1)
    new_key  = new_rows[["symbol","date"]].astype(str).agg("|".join, axis=1)
    base = base[~base_key.isin(set(new_key))]
    df = pd.concat([base, new_rows], ignore_index=True)

    # Recompute ADDV on trailing window per symbol
    df = (
        df.groupby("symbol", group_keys=False)
          .apply(recompute_tail)
          .reset_index(drop=True)
    )

    # Atomic write
    tmp = str(PARQUET_PATH) + ".tmp"
    df.to_parquet(tmp, index=False)
    os.replace(tmp, PARQUET_PATH)
    print(f"[DONE] Appended {len(new_rows):,} new rows. New max date = {df['date'].max().date()}")

if __name__ == "__main__":
    main()

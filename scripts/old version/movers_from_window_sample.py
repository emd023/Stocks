# movers_from_window.py
import argparse
import pandas as pd
from datetime import date

PARQUET_PATH = "prices_2025.parquet"  # change path if needed

def load_prices(path: str) -> pd.DataFrame:
    # Load only needed columns; ensure expected dtypes
    df = pd.read_parquet(path, columns=["symbol","name","date","adj_close","close","volume"])
    if not pd.api.types.is_datetime64_any_dtype(df["date"]):
        df["date"] = pd.to_datetime(df["date"])
    return df

def get_trading_calendar(df: pd.DataFrame) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(sorted(df["date"].unique()))

def snap_dates(cal: pd.DatetimeIndex, start_str: str, end_str: str):
    s = pd.to_datetime(start_str)
    e = pd.to_datetime(end_str)
    if s not in cal:
        # snap start forward to next trading day
        s = cal[cal.searchsorted(s, side="left")]
    if e not in cal:
        # snap end backward to prior trading day
        idx = cal.searchsorted(e, side="right") - 1
        idx = max(0, idx)
        e = cal[idx]
    if s > e:
        raise ValueError(f"Snapped start {s.date()} is after snapped end {e.date()}.")
    return s, e

def movers_from_window(
    df: pd.DataFrame,
    start_date: pd.Timestamp,
    end_date: pd.Timestamp,
    min_pct: float = 30.0,
    min_price: float | None = None,
    min_volume: int | None = None
) -> pd.DataFrame:
    # Slice to the two dates only (fast, memory-friendly)
    start_df = df.loc[df["date"] == start_date, ["symbol","name","adj_close"]].rename(columns={"adj_close":"start_price"})
    end_df   = df.loc[df["date"] == end_date,   ["symbol","name","adj_close","volume"]].rename(columns={"adj_close":"end_price","volume":"volume_end"})

    # Inner-join keeps symbols present on BOTH dates (avoids IPOs/new listings missing history)
    joined = end_df.merge(start_df[["symbol","start_price"]], on="symbol", how="inner")

    # Compute % change using adjusted prices
    joined = joined[joined["start_price"] > 0].copy()
    joined["pct_change"] = (joined["end_price"] / joined["start_price"] - 1.0) * 100.0

    # Basic filters
    out = joined
    out = out[out["pct_change"] >= min_pct]
    if min_price is not None:
        out = out[out["end_price"] >= float(min_price)]
    if min_volume is not None:
        out = out[out["volume_end"] >= int(min_volume)]

    # Add date/window context columns
    out = out.assign(
        start_date=start_date.date(),
        end_date=end_date.date(),
    )

    # Order and sort
    cols = ["symbol","name","start_date","end_date","start_price","end_price","pct_change","volume_end"]
    out = out[cols].sort_values("pct_change", ascending=False).reset_index(drop=True)
    return out

def main():
    ap = argparse.ArgumentParser(description="Show price movers between two trading dates.")
    ap.add_argument("start_date", help="Start date (YYYY-MM-DD)")
    ap.add_argument("end_date", help="End date (YYYY-MM-DD)")
    ap.add_argument("--min-pct", type=float, default=30.0, help="Minimum percent change to include (default 30)")
    ap.add_argument("--min-price", type=float, default=None, help="Minimum end price filter (e.g., 1.0)")
    ap.add_argument("--min-volume", type=int, default=None, help="Minimum end-day volume (e.g., 200000)")
    ap.add_argument("--out", default=None, help="Optional CSV output path")
    args = ap.parse_args()

    df = load_prices(PARQUET_PATH)
    cal = get_trading_calendar(df)
    s, e = snap_dates(cal, args.start_date, args.end_date)

    res = movers_from_window(
        df, s, e,
        min_pct=args.min_pct,
        min_price=args.min_price,
        min_volume=args.min_volume
    )

    # Pretty print a preview
    if res.empty:
        print(f"No movers found for {s.date()} → {e.date()} with filters.")
    else:
        pd.set_option("display.max_rows", 50)
        pd.set_option("display.width", 160)
        pd.set_option("display.float_format", lambda v: f"{v:,.2f}")
        print(res.head(50))  # show top 50

    if args.out:
        res.to_csv(args.out, index=False)
        print(f"\nSaved {len(res):,} rows to {args.out}")

if __name__ == "__main__":
    main()

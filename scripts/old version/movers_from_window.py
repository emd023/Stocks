"""
Console: print movers for a date range using current storage backend (parquet by default).
Usage: python scripts/movers_from_window.py 2025-03-03 2025-03-07 --min-pct 5
"""
import argparse, pandas as pd
from stocks import storage
from stocks.analytics import movers_by_range, trading_calendar, snap_range

ap = argparse.ArgumentParser()
ap.add_argument("start_date"); ap.add_argument("end_date")
ap.add_argument("--min-pct", type=float, default=30.0)
ap.add_argument("--min-price", type=float, default=None)
ap.add_argument("--min-addv", type=float, default=None)
ap.add_argument("--min-dollar-vol-end", type=float, default=None)
ap.add_argument("--use-raw", action="store_true")
ap.add_argument("--out", default=None)
args = ap.parse_args()

cols = ["symbol","name","date","adj_close","close","volume","dollar_volume","addv_20d"]
df = storage.query_prices(args.start_date, args.end_date, columns=cols)
if df.empty:
    print("No data in range."); raise SystemExit(0)
df["date"] = pd.to_datetime(df["date"])
cal = trading_calendar(df)
s, e = snap_range(cal, pd.to_datetime(args.start_date), pd.to_datetime(args.end_date))

res = movers_by_range(df, s, e,
    min_pct=args.min_pct, use_raw=args.use_raw,
    min_price=args.min_price, min_addv=args.min_addv,
    min_dollar_vol_end=args.min_dollar_vol_end)

print(f"Window: {s.date()} → {e.date()} | rows: {len(res):,}")
if not res.empty:
    pd.set_option("display.float_format", "{:,.2f}".format)
    print(res.head(50))
    if args.out:
        res.to_csv(args.out, index=False); print(f"Saved -> {args.out}")

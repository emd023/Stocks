"""
Analytics: movers/filters using a DataFrame with columns:
[symbol, name, date, adj_close, close, volume, dollar_volume, addv_20d]
"""
import pandas as pd

def snap_range(cal: pd.DatetimeIndex, s: pd.Timestamp, e: pd.Timestamp):
    s2 = cal[cal.searchsorted(s, side="left")]
    e2 = cal[max(cal.searchsorted(e, side="right") - 1, 0)]
    if s2 > e2: raise ValueError("start > end after snapping")
    return s2, e2

def movers_by_range(df: pd.DataFrame, s: pd.Timestamp, e: pd.Timestamp,
                    *, min_pct=30.0, use_raw=False,
                    min_price=None, min_addv=None,
                    min_dollar_vol_end=None) -> pd.DataFrame:
    price_col = "close" if use_raw else "adj_close"
    w = df[(df["date"] >= s) & (df["date"] <= e)].sort_values(["symbol","date"]).copy()
    if w.empty: return pd.DataFrame()
    firsts = w.groupby("symbol", as_index=False).first()[["symbol","name","date",price_col]]
    lasts  = w.groupby("symbol", as_index=False).last()[["symbol","name","date",price_col,"volume","dollar_volume","addv_20d"]]
    firsts = firsts.rename(columns={"date":"start_date", price_col:"start_price"})
    lasts  = lasts.rename(columns={"date":"end_date",   price_col:"end_price",
                                   "volume":"volume_end",
                                   "dollar_volume":"dollar_vol_end",
                                   "addv_20d":"addv_20d_end"})
    out = lasts.merge(firsts[["symbol","name","start_date","start_price"]], on="symbol", how="inner")
    if "name" not in out.columns:
        out["name"] = out["symbol"]
    out = out[(out["start_price"] > 0) & (out["end_price"].notna())].copy()
    out["pct_change"] = (out["end_price"]/out["start_price"] - 1.0)*100.0
    if min_price is not None: out = out[out["end_price"] >= float(min_price)]
    if min_addv is not None: out = out[out["addv_20d_end"] >= float(min_addv)]
    if min_dollar_vol_end is not None: out = out[out["dollar_vol_end"] >= float(min_dollar_vol_end)]
    cols = ["symbol","name","start_date","start_price","end_date","end_price","pct_change","volume_end","dollar_vol_end","addv_20d_end"]
    return out[cols].sort_values("pct_change", ascending=False).reset_index(drop=True)

def trading_calendar(df: pd.DataFrame) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(sorted(df["date"].unique()))

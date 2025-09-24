import polars as pl


def book_imbalance(bid_size: float, ask_size: float) -> float:
    total = bid_size + ask_size
    if total <= 0:
        return 0.0
    return (bid_size - ask_size) / total


def spread(bid: float, ask: float) -> float:
    return max(0.0, ask - bid)


def rolling_vol(df: pl.DataFrame, window: int = 10) -> float:
    if df.height < 2:
        return 0.0
    px = df.select((pl.col("bid") + pl.col("ask")) / 2.0).to_series()
    returns = (px.diff() / px.shift(1)).fill_null(0.0)
    w = min(window, len(returns))
    if w <= 1:
        return 0.0
    return float(returns.tail(w).std())

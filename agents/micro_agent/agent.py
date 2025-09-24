from datetime import datetime

import polars as pl

from agents.common.schema import Side, Signal

from .features import book_imbalance, rolling_vol, spread


class MicroAgent:
    def __init__(self, l2_parquet_path: str):
        self._l2 = pl.read_parquet(l2_parquet_path)

    def run(self, symbol: str, as_of: datetime | None = None) -> Signal:
        df = self._l2.filter(pl.col("ticker") == symbol).sort("timestamp")
        if df.is_empty():
            return Signal(
                symbol=symbol, direction=Side.BUY, confidence=0.5, rationale="no l2"
            )
        tail = df.tail(20)
        row = tail.row(-1, named=True)
        imb = book_imbalance(row["bid_size"], row["ask_size"])  # [-1..1]
        spr = spread(row["bid"], row["ask"])  # >= 0
        vol = rolling_vol(tail, 10)  # >= 0
        score = 0.5 + 0.4 * imb - 0.1 * spr
        conf = max(0.1, min(1.0, score))
        direction = Side.BUY if score >= 0.5 else Side.SELL
        return Signal(
            symbol=symbol,
            direction=direction,
            confidence=float(conf),
            rationale="microstructure",
        )

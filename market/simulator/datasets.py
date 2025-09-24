import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path

import duckdb
import polars as pl

BASE = Path(__file__).resolve().parents[2]
DATA_RAW = BASE / "data" / "raw"
DATA_PROC = BASE / "data" / "processed"
REGISTRY = BASE / "data" / "registry"


def _ensure_dirs() -> None:
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    DATA_PROC.mkdir(parents=True, exist_ok=True)
    REGISTRY.mkdir(parents=True, exist_ok=True)


def generate_toy_news() -> Path:
    _ensure_dirs()
    path = DATA_RAW / "news.csv"
    start = datetime(2024, 1, 1, 9, 30, tzinfo=timezone.utc)
    rows = []
    for d in range(5):
        day = start + timedelta(days=d)
        for i, ticker in enumerate(["AAPL", "MSFT", "GOOG"]):
            ts = day + timedelta(minutes=30 * (i + 1))
            headline = f"{ticker} beats expectations in Q{1+i%4}"
            body = f"Analysts are optimistic on {ticker}."
            rows.append((ts.isoformat(), ticker, headline, body))
    df = pl.DataFrame(rows, schema=["timestamp", "ticker", "headline", "body"])
    df.write_csv(path)
    df.write_parquet(DATA_PROC / "news.parquet")
    return path


def generate_toy_l2() -> Path:
    _ensure_dirs()
    path = DATA_RAW / "l2.csv"
    start = datetime(2024, 1, 1, 9, 30, tzinfo=timezone.utc)
    rows = []
    for d in range(5):
        day = start + timedelta(days=d)
        price = 100.0 + d
        for t in range(60):  # 60 ticks per day
            ts = day + timedelta(minutes=t)
            for ticker in ["AAPL", "MSFT", "GOOG"]:
                bid = price - 0.01
                ask = price + 0.01
                bid_size = 100 + t
                ask_size = 100 + (59 - t)
                rows.append(
                    (ts.isoformat(), ticker, bid, ask, bid_size, ask_size, price)
                )
            price += 0.1
    df = pl.DataFrame(
        rows,
        schema=[
            "timestamp",
            "ticker",
            "bid",
            "ask",
            "bid_size",
            "ask_size",
            "last_price",
        ],
    )
    df.write_csv(path)
    df.write_parquet(DATA_PROC / "l2.parquet")
    return path


def build_temporal_index() -> Path:
    _ensure_dirs()
    db_path = REGISTRY / "index.duckdb"
    con = duckdb.connect(db_path.as_posix())
    con.execute("CREATE SCHEMA IF NOT EXISTS mc;")
    con.execute(
        "CREATE TABLE IF NOT EXISTS mc.news AS SELECT * FROM read_parquet(?);",
        [str(DATA_PROC / "news.parquet")],
    )
    con.execute(
        "CREATE TABLE IF NOT EXISTS mc.l2 AS SELECT * FROM read_parquet(?);",
        [str(DATA_PROC / "l2.parquet")],
    )
    con.close()
    return db_path


def seed_all() -> tuple[Path, Path, Path]:
    news = generate_toy_news()
    l2 = generate_toy_l2()
    idx = build_temporal_index()
    return news, l2, idx


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--seed", action="store_true", help="Generate toy data and index"
    )
    args = parser.parse_args()
    if args.seed:
        seed_all()
        print("Seed complete")


if __name__ == "__main__":
    main()

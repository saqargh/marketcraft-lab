from pathlib import Path

import polars as pl
import streamlit as st

BASE = Path(__file__).resolve().parents[2]
RESULTS = BASE / "evals" / "results"

st.set_page_config(page_title="MarketCraft Lab Dashboard", layout="wide")
st.title("MarketCraft Lab - Evaluation Dashboard")

st.sidebar.header("Controls")
symbol = st.sidebar.selectbox("Symbol", ["AAPL", "MSFT", "GOOG"], index=0)

pnl_file = RESULTS / f"{symbol}_pnl.csv"
trades_file = RESULTS / "trades.csv"

col1, col2 = st.columns(2)

with col1:
    st.subheader(f"PnL - {symbol}")
    if pnl_file.exists():
        pnl = pl.read_csv(pnl_file)
        st.line_chart(pnl.select(["pnl"]))
    else:
        st.info("Run a backtest to generate PnL.")

with col2:
    st.subheader("Trades")
    if trades_file.exists():
        trades = pl.read_csv(trades_file)
        if "symbol" in trades.columns:
            trades = trades.filter(pl.col("symbol") == symbol)
        st.dataframe(trades.to_pandas())
    else:
        st.info("No trades yet. Run a backtest.")

st.markdown("---")
st.subheader("Notes")
st.write(
    "This dashboard shows simple PnL and trade tables from evals/results. Debate transcripts can be added as JSONL logs in a future enhancement."
)

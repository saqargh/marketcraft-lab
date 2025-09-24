# MarketCraft Lab

A research-grade multi-agent trading workbench. Multiple strategy agents (Macro RAG over news/filings, Microstructure from L2 order book, Risk, Compliance) debate to produce TradeIntents. An Executor agent runs deep-RL policies in a Gymnasium simulator and supports paper trading via CCXT testnets (IBKR stub). Includes logging (MLflow), deterministic backtests, and a Streamlit evaluation dashboard.

Safety & Compliance: Paper trading only by default. Uses toy datasets and testnet endpoints. Backtests are deterministic given the seed/config. Slippage and latency assumptions are explicitly noted below.

## Quickstart

All commands are executed from this directory:
/Users/saqar/Documents/py/proj/proj 2/marketcraft-lab

```bash path=null start=null
# 1) Setup
python3 -m venv .venv && source .venv/bin/activate
pip install -U pip
pip install -e .[dev]

# 2) Seed data & build indexes (toy L2 + news, Parquet + DuckDB temporal index)
make seed

# 3) Run a short deterministic backtest
make backtest
# outputs to evals/results/

# 4) Train a tiny RL run (short episodes, fallback to rule-based if RLlib unavailable)
make train

# 5) Launch the Streamlit dashboard (PnL, attribution, trades, debate transcript)
make ui
```

## Project Structure
- agents/
  - macro_agent: temporal RAG over toy news (duckdb filter, optional transformers sentiment)
  - micro_agent: microstructure features from L2 (imbalance, spread, volatility) 
  - risk_agent: uncertainty-aware gating, VaR-like cap, exposure limits
  - compliance_agent: symbol whitelist, leverage caps, restricted terms
  - debate: consensus aggregator producing TradeIntent
  - executor: bridges RL policy ↔ simulator ↔ paper broker
- market/simulator: Gymnasium env with slippage/latency, partial fills, tx costs
- evals/: deterministic backtests and episode eval runner
- ui/dashboard: Streamlit evaluation UI

## Slippage & Latency (Simulator)
- Slippage model: slip = k * |size| / liquidity, applied around mid price
- Latency: actions materialize after L ticks; partial fills possible
- Transaction costs: fee_bps applied to notional

## Safety
- Paper trading only by default (CCXT testnet if configured). IBKR is a stub.
- No external orders are executed without explicit opt-in and credentials loaded via environment variables (see .env.example). Do not commit secrets.

## Logging
- MLflow server provided in docker-compose for local dev (sqlite backend + local artifacts). Use at your discretion.

## Configuration
- configs/data_sources.yaml: paths to toy datasets
- configs/backtest.yaml: backtest parameters (seed, symbols, fee/slippage/latency)
- configs/paper_trading.yaml: paper broker and symbol universe

## Tests & CI
- pytest (smoke tests), ruff lint, minimal CI workflow provided under .github/workflows/ci.yaml

## License
MIT

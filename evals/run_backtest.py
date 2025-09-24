import argparse
from datetime import datetime
from pathlib import Path

import polars as pl
import yaml

from agents.common.schema import Side
from agents.compliance_agent.agent import ComplianceAgent
from agents.debate.node import DebateNode
from agents.macro_agent.agent import MacroAgent
from agents.micro_agent.agent import MicroAgent
from agents.risk_agent.agent import RiskAgent, RiskConfig

BASE = Path(__file__).resolve().parents[1]


def backtest(config_path: str) -> None:
    with open(config_path) as f:
        cfg = yaml.safe_load(f)
    symbols = cfg.get("symbols", ["AAPL"])  # type: ignore
    fee_bps = float(cfg.get("fee_bps", 1.0))
    slippage_k = float(cfg.get("slippage_k", 5.0))
    size = float(cfg.get("size", 10))

    news_db = str(BASE / "data/registry/index.duckdb")
    l2_parquet = str(BASE / "data/processed/l2.parquet")

    macro = MacroAgent(news_db)
    micro = MicroAgent(l2_parquet)
    debate = DebateNode(default_size=size)
    risk = RiskAgent(RiskConfig(max_pos=200.0))
    comp = ComplianceAgent(whitelist=symbols, restricted_words=["ban", "halt"])

    # Load price data
    l2 = pl.read_parquet(l2_parquet)
    results_dir = BASE / "evals" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    trades_out = []

    # Deterministic walk
    for sym in symbols:
        sym_df = l2.filter(pl.col("ticker") == sym).sort("timestamp")
        cash = 0.0
        qty = 0.0
        pnl_curve = []
        for row in sym_df.iter_rows(named=True):
            ts = datetime.fromisoformat(row["timestamp"])
            mid = (row["bid"] + row["ask"]) / 2.0
            s1 = macro.run(sym, ts)
            s2 = micro.run(sym, ts)
            intent = debate.aggregate([s1, s2])
            if intent is None:
                pnl_curve.append(
                    {"timestamp": row["timestamp"], "pnl": cash + qty * mid}
                )
                continue
            # Risk
            ri, alert = risk.assess(sym, intent.side, intent.size, price=mid)
            if ri is None:
                pnl_curve.append(
                    {"timestamp": row["timestamp"], "pnl": cash + qty * mid}
                )
                continue
            # Compliance
            block = comp.check(ri)
            if block is not None and block.level == "BLOCK":
                pnl_curve.append(
                    {"timestamp": row["timestamp"], "pnl": cash + qty * mid}
                )
                continue
            # Execute in backtest: fill at slippage around mid
            side = 1 if ri.side == Side.BUY else -1
            # Simple slippage in bps
            slip_bps = slippage_k * abs(ri.size) / max(row["ask_size"], 1.0)
            px = mid * (1 + side * (slip_bps / 1e4))
            cash -= px * (side * ri.size)
            qty += side * ri.size
            notional = abs(px * (side * ri.size))
            cash -= notional * fee_bps / 1e4
            trades_out.append(
                {
                    "timestamp": row["timestamp"],
                    "symbol": sym,
                    "side": ri.side.value,
                    "size": float(ri.size),
                    "price": float(px),
                }
            )
            pnl_curve.append({"timestamp": row["timestamp"], "pnl": cash + qty * mid})
        # write pnl curve per symbol
        pl.DataFrame(pnl_curve).write_csv(results_dir / f"{sym}_pnl.csv")

    pl.DataFrame(trades_out).write_csv(results_dir / "trades.csv")
    print(f"Backtest complete. Results in {results_dir}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(BASE / "configs" / "backtest.yaml"))
    args = ap.parse_args()
    backtest(args.config)

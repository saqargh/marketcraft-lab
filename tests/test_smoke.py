from pathlib import Path

from agents.debate.node import DebateNode
from agents.macro_agent.agent import MacroAgent
from agents.micro_agent.agent import MicroAgent
from market.simulator.datasets import seed_all
from market.simulator.env import MarketEnv

BASE = Path(__file__).resolve().parents[1]


def test_smoke_pipeline():
    # Ensure data exists
    seed_all()
    env = MarketEnv()
    obs, _ = env.reset(seed=42)
    assert obs.shape == (5,)

    news_db = str(BASE / "data/registry/index.duckdb")
    l2p = str(BASE / "data/processed/l2.parquet")
    macro = MacroAgent(news_db)
    micro = MicroAgent(l2p)
    s1 = macro.run("AAPL")
    s2 = micro.run("AAPL")
    intent = DebateNode().aggregate([s1, s2])
    assert intent is not None

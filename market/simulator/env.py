from __future__ import annotations

from pathlib import Path
from typing import Any

import gymnasium as gym
import numpy as np
import polars as pl
from gymnasium import spaces

from .exchange_sim import simulate_market_order


class MarketEnv(gym.Env):
    metadata = {"render.modes": ["human"]}

    def __init__(
        self,
        data_path: str | None = None,
        fee_bps: float = 1.0,
        slippage_k: float = 5.0,
        latency_ticks: int = 1,
    ):
        super().__init__()
        self.fee_bps = fee_bps
        self.slippage_k = slippage_k
        self.latency_ticks = latency_ticks
        self.action_space = spaces.Discrete(3)  # 0 hold, 1 buy, 2 sell
        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf, shape=(5,), dtype=np.float32
        )
        base = Path(__file__).resolve().parents[2]
        self._l2 = (
            pl.read_parquet(str(base / "data/processed/l2.parquet"))
            if data_path is None
            else pl.read_parquet(data_path)
        )
        self._sym = "AAPL"
        self._df = self._l2.filter(pl.col("ticker") == self._sym).sort("timestamp")
        self._t = 0
        self._cash = 0.0
        self._qty = 0.0
        self._pend = []  # pending actions (due to latency)

    def reset(self, *, seed: int | None = None, options: dict[str, Any] | None = None):
        super().reset(seed=seed)
        self._t = 0
        self._cash = 0.0
        self._qty = 0.0
        self._pend = []
        return self._obs(), {}

    def step(self, action: int):
        # Schedule action subject to latency
        if action in (1, 2):
            self._pend.append((self._t + self.latency_ticks, action))

        # Execute any due actions
        for due_t, act in list(self._pend):
            if due_t <= self._t:
                self._execute(act)
                self._pend.remove((due_t, act))

        self._t += 1
        done = self._t >= len(self._df) - 1
        reward = self._pnl()
        info = {"cash": self._cash, "qty": self._qty}
        return self._obs(), reward, done, False, info

    def _row(self, t: int) -> dict[str, Any]:
        row = self._df.row(t, named=True)
        return row

    def _mid(self, t: int) -> float:
        row = self._row(t)
        return float((row["bid"] + row["ask"]) / 2.0)

    def _execute(self, action: int) -> None:
        row = self._row(self._t)
        mid = float((row["bid"] + row["ask"]) / 2.0)
        bid_liq = float(row["bid_size"]) or 1.0
        ask_liq = float(row["ask_size"]) or 1.0
        size = 10.0 if action == 1 else -10.0
        fill = simulate_market_order(mid, size, bid_liq, ask_liq, self.slippage_k)
        self._cash -= fill.avg_price * fill.filled
        self._qty += fill.filled
        # tx costs
        notional = abs(fill.avg_price * fill.filled)
        self._cash -= notional * self.fee_bps / 1e4

    def _pnl(self) -> float:
        mid = self._mid(self._t)
        return self._cash + self._qty * mid

    def _obs(self):
        row = self._row(self._t)
        price = (
            float(row["last_price"])
            if row["last_price"] is not None
            else self._mid(self._t)
        )
        spread = float(row["ask"] - row["bid"])
        inventory = float(self._qty)
        cash = float(self._cash)
        tfrac = float(self._t) / float(len(self._df))
        return np.array([price, spread, inventory, cash, tfrac], dtype=np.float32)

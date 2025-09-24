from dataclasses import dataclass

from agents.common.schema import TradeIntent
from market.simulator.exec_policy import train_short

from .broker_ccxt import PaperBrokerCCXT
from .broker_ibkr_stub import IBKRBrokerStub


@dataclass
class ExecutorConfig:
    mode: str = "sim"  # sim | paper
    exchange: str = "binanceusdm"
    testnet: bool = True


class ExecutorAgent:
    def __init__(self, cfg: ExecutorConfig | None = None):
        self.cfg = cfg or ExecutorConfig()
        self.paper = PaperBrokerCCXT(self.cfg.exchange, self.cfg.testnet)
        self.ibkr = IBKRBrokerStub()

    def execute(self, intent: TradeIntent) -> dict:
        if self.cfg.mode == "paper":
            side = "buy" if intent.side.value == "BUY" else "sell"
            # CCXT symbols differ; for demo use Spot symbols like AAPL/USDT if supported.
            sym = intent.symbol
            return self.paper.place_order(sym, side, intent.size)
        else:
            # sim mode: can be integrated with policy/env; here we just no-op
            return {"status": "sim", "intent": intent.dict()}

    def train(
        self, episodes: int = 5, steps_per_episode: int = 128, seed: int = 42
    ) -> None:
        train_short(episodes=episodes, steps_per_episode=steps_per_episode, seed=seed)

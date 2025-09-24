from dataclasses import dataclass

from agents.common.schema import Side, TradeIntent


@dataclass
class RiskConfig:
    max_pos: float = 10.0
    var_cap: float = 0.02


class RiskAgent:
    def __init__(self, config: RiskConfig | None = None):
        self.config = config or RiskConfig()

    def assess(
        self, symbol: str, side: Side, base_size: float, price: float
    ) -> tuple[TradeIntent, object | None]:
        factor = self.config.var_cap / 0.02 if self.config.var_cap is not None else 1.0
        factor = max(0.0, min(1.0, factor))
        size = base_size * factor
        size = max(min(size, self.config.max_pos), -self.config.max_pos)
        intent = TradeIntent(symbol=symbol, side=side, size=float(size))
        return intent, None

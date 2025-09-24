from agents.common.schema import Side, Signal, TradeIntent


class DebateNode:
    """Aggregates macro/micro signals into a consensus TradeIntent.
    Simple weighted average by confidence followed by sign to side.
    """

    def __init__(self, default_size: float = 10.0, ttl: int = 60):
        self.default_size = default_size
        self.ttl = ttl

    def aggregate(self, signals: list[Signal]) -> TradeIntent | None:
        if not signals:
            return None
        sym = signals[0].symbol
        # Weighted vote: BUY=+1, SELL=-1
        score = 0.0
        wsum = 0.0
        for s in signals:
            sign = 1.0 if s.direction == Side.BUY else -1.0
            w = max(0.0, min(1.0, s.confidence))
            score += sign * w
            wsum += w
        if wsum == 0:
            return None
        side = Side.BUY if score >= 0 else Side.SELL
        size = self.default_size * (abs(score) / wsum)
        return TradeIntent(
            symbol=sym, side=side, size=size, ttl=self.ttl, notes="debate consensus"
        )

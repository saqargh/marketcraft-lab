from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from agents.common.schema import TradeIntent


@dataclass
class ComplianceAlert:
    level: str
    reason: str
    details: dict[str, Any] = None

    def __post_init__(self):
        if self.details is None:
            self.details = {}


class ComplianceAgent:
    def __init__(
        self,
        whitelist: Iterable[str] | None = None,
        restricted_words: Iterable[str] | None = None,
    ):
        self.whitelist = set(whitelist or [])
        self.restricted_words = set((w or "").lower() for w in (restricted_words or []))

    def is_trade_allowed(self, ticker: str, text: str = "") -> bool:
        if self.whitelist and ticker not in self.whitelist:
            return False
        low = (text or "").lower()
        return not any(w and (w in low) for w in self.restricted_words)

    def check(self, intent: TradeIntent) -> ComplianceAlert:
        allowed = self.is_trade_allowed(intent.symbol, getattr(intent, "notes", ""))
        if not allowed:
            return ComplianceAlert(
                level="BLOCK", reason="restricted", details={"symbol": intent.symbol}
            )
        return ComplianceAlert(level="INFO", reason="ok", details={})

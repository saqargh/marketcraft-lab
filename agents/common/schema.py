from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class Quote(BaseModel):
    timestamp: datetime
    ticker: str
    bid: float
    ask: float
    bid_size: float = 0.0
    ask_size: float = 0.0
    last_price: float | None = None


class Signal(BaseModel):
    symbol: str
    direction: Side
    confidence: float = Field(ge=0.0, le=1.0, default=0.5)
    rationale: str = ""
    meta: dict[str, Any] = {}


class TradeIntent(BaseModel):
    symbol: str
    side: Side
    size: float
    ttl: int = 60
    created_at: datetime = Field(default_factory=datetime.utcnow)
    notes: str = ""


class Position(BaseModel):
    symbol: str
    qty: float
    avg_price: float


class RiskAlert(BaseModel):
    level: str  # INFO/WARN/BLOCK
    reason: str
    details: dict[str, Any] = {}

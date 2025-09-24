from dataclasses import dataclass


def compute_slippage(
    price: float, size: float, liquidity: float, k: float = 5.0
) -> float:
    if liquidity <= 0:
        return 0.0
    return k * abs(size) / liquidity


@dataclass
class FillResult:
    filled: float
    avg_price: float
    remaining: float


def simulate_market_order(
    price: float, size: float, bid_liq: float, ask_liq: float, k: float = 5.0
) -> FillResult:
    """Simple partial fill model on a top-of-book with symmetric slippage.
    price: mid price
    size: positive buy, negative sell
    bid_liq/ask_liq: available sizes at each side
    """
    if size == 0:
        return FillResult(0.0, price, 0.0)

    buy = size > 0
    avail = ask_liq if buy else bid_liq
    filled = min(abs(size), avail)
    slip_bps = compute_slippage(price, filled, avail if avail > 0 else 1.0, k)
    fill_px = price * (1 + (slip_bps / 1e4) * (1 if buy else -1))
    remaining = abs(size) - filled
    return FillResult(filled if buy else -filled, fill_px, remaining)

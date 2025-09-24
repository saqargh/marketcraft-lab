class IBKRBrokerStub:
    """IBKR placeholder broker - does not execute real orders."""

    def place_order(self, symbol: str, side: str, amount: float) -> dict:
        return {"status": "stub", "symbol": symbol, "side": side, "amount": amount}

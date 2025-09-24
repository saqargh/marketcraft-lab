import os

try:
    import ccxt
except Exception:  # pragma: no cover
    ccxt = None


class PaperBrokerCCXT:
    """CCXT paper broker adapter (testnet). Defaults to dry-run if not configured."""

    def __init__(self, exchange: str = "binanceusdm", testnet: bool = True):
        self.exchange_name = exchange
        self.testnet = testnet
        self.client = None
        if ccxt is not None:
            try:
                cls = getattr(ccxt, exchange)
                self.client = cls(
                    {
                        "apiKey": os.environ.get("CCXT_API_KEY", ""),
                        "secret": os.environ.get("CCXT_API_SECRET", ""),
                        "enableRateLimit": True,
                        "options": {"defaultType": "future"},
                    }
                )
                if testnet and hasattr(self.client, "set_sandbox_mode"):
                    self.client.set_sandbox_mode(True)
            except Exception:
                self.client = None

    def place_order(self, symbol: str, side: str, amount: float) -> dict:
        if (
            self.client is None
            or not os.environ.get("PAPER_TRADING", "true").lower() == "true"
        ):
            return {
                "status": "dry-run",
                "symbol": symbol,
                "side": side,
                "amount": amount,
            }
        try:
            order = self.client.create_order(
                symbol=symbol, type="market", side=side.lower(), amount=abs(amount)
            )
            return {"status": "ok", "order": order}
        except Exception as e:
            return {"status": "error", "error": str(e)}

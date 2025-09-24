from datetime import datetime, timezone

from agents.common.schema import Side, Signal

from .retriever import TemporalRetriever


class MacroAgent:
    def __init__(self, duckdb_path: str):
        self.retriever = TemporalRetriever(duckdb_path)
        # Optional transformers pipeline
        self._pipe = None
        try:
            from transformers import pipeline  # type: ignore

            self._pipe = pipeline("sentiment-analysis")
        except Exception:
            self._pipe = None

    def _sentiment(self, text: str) -> float:
        if self._pipe is None:
            # lexicon fallback
            pos = (
                sum(
                    w in text.lower()
                    for w in ["beat", "optimistic", "growth", "strong"]
                )
                / 4.0
            )
            neg = (
                sum(w in text.lower() for w in ["miss", "weak", "slow", "lawsuit"])
                / 4.0
            )
            return max(0.0, min(1.0, 0.5 + pos - neg))
        try:
            out = self._pipe(text[:512])[0]
            score = float(out.get("score", 0.5))
            if out.get("label", "POSITIVE").upper().startswith("NEG"):
                score = 1.0 - score
            return score
        except Exception:
            return 0.5

    def run(self, symbol: str, as_of: datetime | None = None) -> Signal:
        as_of = as_of or datetime.now(timezone.utc)
        items = self.retriever.retrieve(symbol, as_of, window_minutes=240, limit=5)
        if not items:
            return Signal(
                symbol=symbol, direction=Side.BUY, confidence=0.5, rationale="no news"
            )
        confs = []
        for it in items:
            text = f"{it.get('headline','')} {it.get('body','')}"
            s = self._sentiment(text)
            b = self.retriever.score(it)
            confs.append(0.5 * s + 0.5 * b)
        avg = sum(confs) / len(confs)
        direction = Side.BUY if avg >= 0.5 else Side.SELL
        return Signal(
            symbol=symbol,
            direction=direction,
            confidence=float(avg),
            rationale="macro sentiment",
        )

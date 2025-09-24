from datetime import datetime, timedelta
from typing import Any

import duckdb


class TemporalRetriever:
    """Temporal retriever using DuckDB to filter by symbol and time window.
    Scoring is a simple keyword-based heuristic to avoid heavyweight dependencies.
    """

    def __init__(self, duckdb_path: str):
        self.db_path = duckdb_path

    def retrieve(
        self, symbol: str, as_of: datetime, window_minutes: int = 120, limit: int = 5
    ) -> list[dict[str, Any]]:
        start = (as_of - timedelta(minutes=window_minutes)).isoformat()
        end = as_of.isoformat()
        con = duckdb.connect(self.db_path)
        q = """
        SELECT * FROM mc.news
        WHERE ticker = ? AND timestamp BETWEEN ? AND ?
        ORDER BY timestamp DESC
        LIMIT ?
        """
        df = con.execute(q, [symbol, start, end, limit]).fetch_df()
        con.close()
        # convert to list of dict
        return df.to_dict(orient="records")

    @staticmethod
    def score(item: dict[str, Any]) -> float:
        text = f"{item.get('headline','')} {item.get('body','')}".lower()
        pos = sum(w in text for w in ["beat", "optimistic", "growth", "strong"])
        neg = sum(w in text for w in ["miss", "weak", "slow", "lawsuit"])
        score = (pos - neg) / 4.0
        return max(0.0, min(1.0, 0.5 + score))

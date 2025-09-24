import os
import random
import time
from datetime import datetime, timezone
from functools import lru_cache


def now_ts() -> datetime:
    return datetime.now(timezone.utc)


def set_seed(seed: int) -> None:
    random.seed(seed)
    try:
        import numpy as np

        np.random.seed(seed)
    except Exception:
        pass
    try:
        import torch

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except Exception:
        pass


@lru_cache(maxsize=1024)
def tz() -> str:
    return os.environ.get("TZ", "UTC")


def cost_calc(price: float, size: float, fee_bps: float, slippage_bps: float) -> float:
    notional = price * abs(size)
    fees = notional * fee_bps / 1e4
    slip = notional * slippage_bps / 1e4
    return fees + slip


def sleep_ticks(ticks: int, dt_seconds: float = 0.0) -> None:
    if dt_seconds > 0:
        time.sleep(dt_seconds * ticks)

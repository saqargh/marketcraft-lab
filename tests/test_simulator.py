from market.simulator.exchange_sim import compute_slippage, simulate_market_order


def test_slippage_math():
    s = compute_slippage(price=100.0, size=10, liquidity=1000, k=5.0)
    assert abs(s - 0.05) < 1e-9


def test_partial_fill():
    res = simulate_market_order(
        price=100.0, size=200.0, bid_liq=50.0, ask_liq=150.0, k=5.0
    )
    assert abs(res.filled - 150.0) < 1e-9
    assert res.remaining == 50.0

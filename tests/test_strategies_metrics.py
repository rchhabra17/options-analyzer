from options_analyzer import strategies, metrics


def test_bull_call_spread_shape():
    spot = 100.0
    k_long = 90.0
    k_short = 110.0
    time = 0.5
    rate = 0.0
    dividend = 0.0
    vol = 0.25
    grid = [float(s) for s in range(50, 151, 5)]
    port = strategies.bull_call_spread(spot, k_long, k_short, time, rate, dividend, vol)
    pnls = metrics.pnl_curve_at_expiry(port, grid)
    low = [p for s, p in zip(grid, pnls) if s < k_long]
    mid = [p for s, p in zip(grid, pnls) if k_long <= s <= k_short]
    high = [p for s, p in zip(grid, pnls) if s > k_short]
    assert max(low) - min(low) < 1e-9
    assert max(mid) > max(low)
    cap = (k_short - k_long) - port.initial_cost()
    assert abs(high[-1] - cap) < 1e-2


def test_long_call_breakeven():
    spot = 100.0
    strike = 105.0
    time = 0.5
    rate = 0.0
    dividend = 0.0
    vol = 0.3
    grid = [float(s) for s in range(50, 151, 2)]
    port = strategies.long_call(spot, strike, time, rate, dividend, vol)
    bes = metrics.breakevens_at_expiry(port, grid)
    assert len(bes) == 1
    expected = strike + port.initial_cost()
    assert abs(bes[0] - expected) < 0.6

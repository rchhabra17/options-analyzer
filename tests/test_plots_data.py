from options_analyzer import strategies, metrics, plots


def test_make_spot_grid_and_shapes():
    spot = 100.0
    grid = plots.make_spot_grid(spot, pct_low=0.8, pct_high=1.2, step=2.0)
    assert len(grid) > 2
    assert all(grid[i] < grid[i + 1] for i in range(len(grid) - 1))
    assert min(abs(x - spot) for x in grid) <= 2.0 + 1e-9


def test_long_call_curves_lengths_and_sign():
    spot = 100.0
    strike = 100.0
    time = 0.5
    rate = 0.0
    dividend = 0.0
    vol = 0.2
    grid = plots.make_spot_grid(spot, pct_low=0.5, pct_high=1.5, step=5.0)
    port = strategies.long_call(spot, strike, time, rate, dividend, vol)
    payoff = metrics.payoff_curve(port, grid)
    pnl = metrics.pnl_curve_at_expiry(port, grid)
    assert len(payoff) == len(grid)
    assert len(pnl) == len(grid)
    assert min(payoff) >= 0.0

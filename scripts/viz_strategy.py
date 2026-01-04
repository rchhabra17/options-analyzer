#!/usr/bin/env python
from options_analyzer import strategies, metrics, plots

# Choose a strategy key below
STRATEGY = "iron_condor"


def build_portfolio():
    spot = 100.0
    time = 30 / 365
    rate = 0.05
    dividend = 0.0
    vol = 0.2
    if STRATEGY == "long_call":
        return strategies.long_call(spot, 100.0, time, rate, dividend, vol)
    if STRATEGY == "long_put":
        return strategies.long_put(spot, 100.0, time, rate, dividend, vol)
    if STRATEGY == "covered_call":
        return strategies.covered_call(spot, 105.0, time, rate, dividend, vol)
    if STRATEGY == "protective_put":
        return strategies.protective_put(spot, 95.0, time, rate, dividend, vol)
    if STRATEGY == "bull_call_spread":
        return strategies.bull_call_spread(spot, 95.0, 105.0, time, rate, dividend, vol)
    if STRATEGY == "bear_put_spread":
        return strategies.bear_put_spread(spot, 95.0, 105.0, time, rate, dividend, vol)
    if STRATEGY == "long_straddle":
        return strategies.long_straddle(spot, 100.0, time, rate, dividend, vol)
    if STRATEGY == "short_straddle":
        return strategies.short_straddle(spot, 100.0, time, rate, dividend, vol)
    if STRATEGY == "long_strangle":
        return strategies.long_strangle(spot, 95.0, 105.0, time, rate, dividend, vol)
    if STRATEGY == "short_strangle":
        return strategies.short_strangle(spot, 95.0, 105.0, time, rate, dividend, vol)
    if STRATEGY == "long_butterfly":
        return strategies.long_butterfly(spot, 90.0, 100.0, 110.0, time, rate, dividend, vol)
    if STRATEGY == "iron_condor":
        return strategies.iron_condor(spot, 90.0, 95.0, 105.0, 110.0, time, rate, dividend, vol)
    raise ValueError(f"unknown strategy {STRATEGY}")


def main():
    port = build_portfolio()
    grid = plots.make_spot_grid(spot=port.legs[0].params.spot, pct_low=0.5, pct_high=1.5, step=2.0)
    payoff = metrics.payoff_curve(port, grid)
    pnl = metrics.pnl_curve_at_expiry(port, grid)
    bes = metrics.breakevens_at_expiry(port, grid)
    max_profit, max_loss = metrics.max_profit_loss_at_expiry(port, grid)
    print(f"Strategy: {STRATEGY}")
    print(f"Breakevens: {bes}")
    print(f"Max profit: {max_profit}, Max loss: {max_loss}")
    fig_payoff = plots.plot_payoff_at_expiry(grid, payoff, f"{STRATEGY} payoff at expiry")
    fig_pnl = plots.plot_pnl_at_expiry(grid, pnl, f"{STRATEGY} PnL at expiry")
    fig_payoff.show()
    fig_pnl.show()


if __name__ == "__main__":
    main()

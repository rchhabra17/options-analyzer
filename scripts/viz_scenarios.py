#!/usr/bin/env python
from options_analyzer import strategies, metrics, plots, scenarios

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
    base_port = build_portfolio()
    scenario_defs = {
        "spot_down_5": {"spot_mult": 0.95},
        "spot_up_5": {"spot_mult": 1.05},
        "vol_up_5v": {"vol_add": 0.05},
        "time_fwd_7d": {"days_forward": 7},
    }
    results = scenarios.run_scenarios(base_port, scenario_defs)
    print("Scenario\tPrice\tDelta\tGamma\tVega\tTheta")
    for name, res in results.items():
        g = res["greeks"]
        print(f"{name}\t{res['price']:.4f}\t{g.delta:.4f}\t{g.gamma:.6f}\t{g.vega:.4f}\t{g.theta:.4f}")
    spot_up_port = scenarios.shift_portfolio(base_port, **scenario_defs["spot_up_5"])
    base_grid = plots.make_spot_grid(base_port.legs[0].params.spot, pct_low=0.5, pct_high=1.5, step=2.0)
    base_pnl = metrics.pnl_curve_at_expiry(base_port, base_grid)
    spot_up_pnl = metrics.pnl_curve_at_expiry(spot_up_port, base_grid)
    fig = plots.plot_two_curves(base_grid, base_pnl, "base", spot_up_pnl, "spot_up_5", f"{STRATEGY} PnL comparison")
    fig.show()


if __name__ == "__main__":
    main()

import math
import numpy as np

from .conventions import OptionParams
from .portfolio import OptionLeg, Portfolio


def shift_portfolio_state(port: Portfolio, spot: float, time_remaining: float) -> Portfolio:
    legs = []
    for leg in port.legs:
        p = leg.params
        new_p = OptionParams(spot=spot, strike=p.strike, time=max(0.0, time_remaining), rate=p.rate, dividend=p.dividend, option_type=p.option_type)
        legs.append(OptionLeg(params=new_p, vol=leg.vol, qty=leg.qty))
    return Portfolio(legs=legs, cash=port.cash)


def simulate_delta_hedge(port: Portfolio, sigma_real: float, n_paths: int = 2000, steps: int = 60, mu: float | None = None, seed: int | None = 0) -> dict:
    base_params = port.legs[0].params
    r = base_params.rate
    q = base_params.dividend
    T = max(l.params.time for l in port.legs)
    if T <= 0 or steps <= 0:
        payoff = port.payoff_at_expiry(base_params.spot)
        return {"pnls": np.array([payoff]), "mean": payoff, "std": 0.0, "p5": payoff, "p95": payoff, "sample_path": np.array([base_params.spot])}
    dt = T / steps
    mu_eff = (r - q) if mu is None else mu
    rng = np.random.default_rng(seed)
    pnls = np.empty(n_paths)
    sample_path = None
    drift = (mu_eff - 0.5 * sigma_real * sigma_real) * dt
    vol_step = sigma_real * math.sqrt(dt)
    for path in range(n_paths):
        S = base_params.spot
        time_remaining = T
        initial_cost = port.price()
        cash = -initial_cost
        delta = port.greeks().delta
        stock_pos = -delta
        cash -= stock_pos * S
        path_values = [S]
        for _ in range(steps):
            S_prev = S
            z = rng.standard_normal()
            S = S_prev * math.exp(drift + vol_step * z)
            time_remaining = max(0.0, time_remaining - dt)
            cash *= math.exp(r * dt)
            cash += stock_pos * S_prev * q * dt
            shifted = shift_portfolio_state(port, S, time_remaining)
            delta = shifted.greeks().delta
            target_pos = -delta
            trade = target_pos - stock_pos
            cash -= trade * S
            stock_pos = target_pos
            path_values.append(S)
        cash += stock_pos * S
        payoff = port.payoff_at_expiry(S)
        final_wealth = cash + payoff
        pnls[path] = final_wealth
        if path == 0:
            sample_path = np.array(path_values)
    return {"pnls": pnls, "mean": float(np.mean(pnls)), "std": float(np.std(pnls, ddof=1) if len(pnls) > 1 else 0.0), "p5": float(np.percentile(pnls, 5)), "p95": float(np.percentile(pnls, 95)), "sample_path": sample_path}
